"""EXP-0136: the model writes rules, code applies them to all of history (S2 strategy E), revenue acceleration

Registry: research/registry/experiment_registry.md, EXP-0136. Claude Opus 5.5 never sees an episode. It writes a rule over
a closed vocabulary of as-filed features; code scores the rule on every pre-cutoff episode of the training companies and
returns aggregates only; the model sees the ledger of all its versions and writes the next. Development companies'
pre-cutoff episodes, hidden from the model, pick the version and stop the chain. The judge is the clean window: episodes
whose next quarter was filed after the cutoff, scored by code against EXP-0036's logistic baseline.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0136_s2_rules_by_code.py build      # features and sets, no model
    $P/exp0136_s2_rules_by_code.py loop       # the chains, through EXP-0023 and EXP-0027 (run name exp0136)
    $P/exp0136_s2_rules_by_code.py score      # chosen versions on the clean window
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0034_s2a_base_effect as e34  # noqa: E402
import exp0035_s2a_accounting_screen as e35  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0136"
RUN = "exp0136"
SEED = 20261221
CUTOFF = "2026-06-30"
CHAINS = 3
MAX_ROUNDS = 12
PATIENCE = 4  # a chain stops when its hidden Brier has not improved for this many rounds
CLIP = 0.02
HERE = Path(__file__).resolve().parent
TIERS = {"top 50": 1, "51 to 250": 2, "the rest": 3}

VOCAB = {
    "g0": "year-on-year revenue growth of the quarter just reported (a fraction: 0.05 is 5%; clipped to -1..2)",
    "g1": "the same for the quarter before it", "g2": "two quarters before", "g3": "three quarters before: the year-ago quarter that NEXT quarter is compared with",
    "g4": "four quarters before: the year-ago quarter that THIS quarter was compared with",
    "inv_gap": "inventory growth year on year minus g0 (-1..1)", "ar_gap": "receivables growth year on year minus g0 (-1..1)",
    "cl_gap": "contract liabilities (deferred revenue) growth year on year minus g0 (-1..1)", "rpo_gap": "remaining performance obligations growth minus g0 (-1..1)",
    "sga_gap": "SG&A growth year on year minus g0 (-1..1)", "gm_chg": "gross margin change year on year (-0.5..0.5)",
    "om_chg": "operating margin change year on year (-0.5..0.5)", "nonop_chg": "non-operating result over revenue, change year on year (-0.5..0.5)",
    "sec_g0": "median g0 of at least five companies of the same two-digit SIC sector in the same calendar quarter, filed before this release",
    "rel_g0": "g0 minus sec_g0 (-1..1)", "tier": "size: 1 = 50 largest by revenue, 2 = next 200, 3 = the rest", "cq": "calendar quarter of the quarter end, 1 to 4",
    "sic2": "two-digit SIC code (0 if unknown)",
}
OPTIONAL = ("inv_gap", "ar_gap", "cl_gap", "rpo_gap", "sga_gap", "gm_chg", "om_chg", "nonop_chg", "sec_g0", "rel_g0")
NAMES = list(VOCAB) + [f"has_{f}" for f in OPTIONAL]
FUNCS = {"min": np.minimum, "max": np.maximum, "abs": np.abs, "exp": lambda x: np.exp(np.clip(x, -50, 50)),
         "log": lambda x: np.log(np.maximum(x, 1e-9)), "logistic": lambda x: 1 / (1 + np.exp(-np.clip(x, -50, 50))),
         "clip": lambda x, lo, hi: np.clip(x, lo, hi)}

PROMPT = """You are building a forecasting rule. Code will apply your rule to thousands of past company-quarters of US listed companies; you will never see a single company-quarter, only aggregate results.

The question for each company-quarter: will NEXT quarter's year-on-year revenue growth be HIGHER than the year-on-year growth of the quarter just reported? Your rule returns the probability that it will.

Features (all as first filed, known on the day of the release):
{vocab}
For each of {optional}: if the company does not report it, the value is 0 and has_<name> is 0; otherwise has_<name> is 1.

The rule is ONE expression in Python syntax over these names, numbers, + - * /, comparisons, and/or/not, "a if condition else b", and the functions min, max, abs, exp, log, logistic(x) = 1/(1+exp(-x)), clip(x, lo, hi). No other names, no statements, no loops. Its value is clipped to {clip}..{clip_hi}.

Scored on the training set: {n} company-quarters, of which {rate:.1%} had next-quarter growth higher. For reference on the same set: always {rate:.2f} gives Brier {b0:.4f}; a logistic regression on the growth history and the accounting features gives Brier {bl:.4f}, accuracy {al:.1%}.

{ledger}
Write version {v}. Learn from the results above; aim for a lower Brier score on new company-quarters, not only on these. Reply in exactly this format:
NOTE: <at most three sentences: what you change and why>
RULE:
```
<the expression>
```"""


def build(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lab = {(r["cik"], r["end"]): r for r in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    sic = {}
    for line in open(e35.e20.SPLIT, encoding="utf-8"):
        r = json.loads(line)
        sic[r["cik"]] = int((r.get("sic") or "0")[:2] or 0)
    rows = []
    for r in e35.build():
        m = lab.get((r["cik"], r["end"]))
        if m is None or m["side"] == "test":
            continue
        s = ("history" if m["side"] == "train" else "hidden") if m["next_filed"] <= CUTOFF else "clean"
        x = {f"g{k}": float(r["g"][k]) for k in range(5)}
        for f in OPTIONAL:
            x[f], x[f"has_{f}"] = (0.0, 0.0) if r[f] is None else (float(r[f]), 1.0)
        x.update(tier=float(TIERS[r["tier"]]), cq=float((int(r["end"][5:7]) - 1) // 3 + 1), sic2=float(sic.get(r["cik"], 0)))
        rows.append({"cik": r["cik"], "end": r["end"], "set": s, "y": int(r["y"]), "x": x, "x35": r})
    (OUT / "rows.jsonl").write_text("".join(json.dumps({k: v for k, v in r.items() if k != "x35"}) + "\n" for r in rows), encoding="utf-8")
    # EXP-0036's L1 design, fitted on the training companies' history only
    def x1(r):
        ex = []
        for name in e35.FEATURES:
            v = r[name]
            ex += [0.0 if v is None else v, float(v is None)]
        return [1.0] + list(np.clip(np.array(r["g"], dtype=float), -1, 2)) + ex
    tr = [r for r in rows if r["set"] == "history"]
    w = e34.fit(np.array([x1(r["x35"]) for r in tr]), np.array([float(r["y"]) for r in tr]))
    base = {f"{r['cik']}|{r['end']}": float(1 / (1 + np.exp(-np.array(x1(r["x35"])) @ w))) for r in rows}
    (OUT / "baseline.json").write_text(json.dumps(base), encoding="utf-8")
    rep = {s: {"episodes": sum(r["set"] == s for r in rows), "companies": len({r["cik"] for r in rows if r["set"] == s}),
               "rate": round(float(np.mean([r["y"] for r in rows if r["set"] == s])), 3)} for s in ("history", "hidden", "clean")}
    (OUT / "build.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep))


def data() -> tuple[list[dict], dict[str, np.ndarray], np.ndarray, np.ndarray, np.ndarray]:
    rows = e26.load(OUT / "rows.jsonl")
    X = {n: np.array([r["x"][n] for r in rows]) for n in NAMES}
    base = json.loads((OUT / "baseline.json").read_text(encoding="utf-8"))
    return rows, X, np.array([r["y"] for r in rows], dtype=float), np.array([r["set"] for r in rows]), np.array([base[f"{r['cik']}|{r['end']}"] for r in rows])


def evaluate(expr: str, X: dict[str, np.ndarray]) -> np.ndarray:
    """The rule on every row, or ValueError; only the grammar the prompt allows."""
    tree = ast.parse(expr.strip(), mode="eval")
    n = len(next(iter(X.values())))

    def ev(t):
        if isinstance(t, ast.Expression):
            return ev(t.body)
        if isinstance(t, ast.Constant) and isinstance(t.value, (int, float)) and not isinstance(t.value, bool):
            return np.full(n, float(t.value))
        if isinstance(t, ast.Name):
            if t.id not in X:
                raise ValueError(f"unknown name {t.id}")
            return X[t.id]
        if isinstance(t, ast.BinOp) and isinstance(t.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(t.left), ev(t.right)
            if isinstance(t.op, ast.Div):
                return np.divide(a, b, out=np.zeros(n), where=b != 0)
            return {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply}[type(t.op)](a, b)
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, (ast.USub, ast.UAdd, ast.Not)):
            v = ev(t.operand)
            return -v if isinstance(t.op, ast.USub) else v if isinstance(t.op, ast.UAdd) else (v == 0).astype(float)
        if isinstance(t, ast.BoolOp):
            vs = [ev(v) != 0 for v in t.values]
            f = np.logical_and if isinstance(t.op, ast.And) else np.logical_or
            out = vs[0]
            for v in vs[1:]:
                out = f(out, v)
            return out.astype(float)
        if isinstance(t, ast.Compare):
            ops = {ast.Lt: np.less, ast.Gt: np.greater, ast.LtE: np.less_equal, ast.GtE: np.greater_equal, ast.Eq: np.equal, ast.NotEq: np.not_equal}
            left, out = ev(t.left), np.ones(n, dtype=bool)
            for op, c in zip(t.ops, t.comparators):
                if type(op) not in ops:
                    raise ValueError("comparison not allowed")
                right = ev(c)
                out &= ops[type(op)](left, right)
                left = right
            return out.astype(float)
        if isinstance(t, ast.IfExp):
            return np.where(ev(t.test) != 0, ev(t.body), ev(t.orelse))
        if isinstance(t, ast.Call) and isinstance(t.func, ast.Name) and t.func.id in FUNCS and not t.keywords:
            args = [ev(a) for a in t.args]
            if t.func.id in ("min", "max") and len(args) > 2:
                out = args[0]
                for a in args[1:]:
                    out = FUNCS[t.func.id](out, a)
                return out
            return FUNCS[t.func.id](*args)
        raise ValueError(f"not allowed: {type(t).__name__}")

    with np.errstate(all="ignore"):
        p = ev(tree)
    if p.shape != (n,):
        raise ValueError("the rule does not give one value per company-quarter")
    return np.clip(np.nan_to_num(p, nan=0.5), CLIP, 1 - CLIP)


def brier(p: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean((p - y) ** 2))


def feedback(p: np.ndarray, y: np.ndarray, rows: list[dict], m: np.ndarray) -> str:
    """Aggregates on the training set only."""
    p, y = p[m], y[m]
    yrs = np.array([int(r["end"][:4]) for r in rows])[m]
    tier = np.array([r["x"]["tier"] for r in rows])[m]
    L = [f"Brier {brier(p, y):.4f}, accuracy {np.mean((p > 0.5) == (y == 1)):.1%}, mean probability {p.mean():.3f}"]
    edges = np.quantile(p, np.linspace(0, 1, 11))
    cells = []
    for k in range(10):
        s = (p >= edges[k]) & ((p < edges[k + 1]) if k < 9 else (p <= edges[k + 1]))
        if s.sum():
            cells.append(f"{p[s].mean():.2f}->{y[s].mean():.2f} (n {int(s.sum())})")
    L.append("Calibration by tenth of your probability (mean probability -> share higher): " + "; ".join(cells))
    L.append("By size tier (Brier, accuracy): " + "; ".join(f"{t}: {brier(p[tier == t], y[tier == t]):.4f}, {np.mean((p[tier == t] > 0.5) == (y[tier == t] == 1)):.1%}" for t in (1, 2, 3) if (tier == t).any()))
    L.append("By year of the quarter end (Brier, share higher): " + "; ".join(f"{a}: {brier(p[yrs == a], y[yrs == a]):.4f}, {y[yrs == a].mean():.2f}" for a in sorted(set(yrs))))
    return "\n".join(L)


RULE_RE = re.compile(r"RULE:\s*```(?:python)?\s*(.+?)```", re.S)
NOTE_RE = re.compile(r"NOTE:\s*(.+?)(?:\nRULE:|$)", re.S)


def loop(_: argparse.Namespace) -> None:
    rows, X, y, sets, bl = data()
    hist, hid = sets == "history", sets == "hidden"
    rate = float(y[hist].mean())
    led_path = OUT / "ledger.json"
    led = json.loads(led_path.read_text(encoding="utf-8")) if led_path.exists() else {str(c): [] for c in range(CHAINS)}
    vocab = "\n".join(f"- {k}: {v}" for k, v in VOCAB.items())
    py = [sys.executable, "-u"]
    for v in range(1, MAX_ROUNDS + 1):
        items = []
        for c, vs in led.items():
            if len(vs) >= v or stopped(vs):
                continue
            ledger = "No earlier version." if not vs else "Your earlier versions, with their results on the training set:\n\n" + "\n\n".join(
                f"Version {i + 1}:\nNOTE: {x['note']}\nRULE: {x['rule']}\nRESULT: {x['feedback']}" for i, x in enumerate(vs))
            prompt = PROMPT.format(vocab=vocab, optional=", ".join(OPTIONAL), clip=CLIP, clip_hi=1 - CLIP, n=int(hist.sum()), rate=rate, b0=brier(np.full(hist.sum(), rate), y[hist]),
                                   bl=brier(bl[hist], y[hist]), al=float(np.mean((bl[hist] > 0.5) == (y[hist] == 1))), ledger=ledger, v=v)
            items.append({"id": f"c{c}-v{v:02d}", "agent": e26.PM, "prompt": prompt})
        if not items:
            break
        f = OUT / f"items_v{v:02d}.jsonl"
        f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
        for cmd in (["exp0023_s2a_dispatch.py", "emit", "--run", RUN, "--items", str(f)], ["exp0027_s2a_cli_dispatch_v2.py", "run", "--run", RUN],
                    ["exp0023_s2a_dispatch.py", "ingest", "--run", RUN]):
            subprocess.run(py + [str(HERE / cmd[0])] + cmd[1:], check=True)
        got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
        missing = [x["id"] for x in items if x["id"] not in got]
        if missing:
            sys.exit(f"unanswered {missing}: run loop again after the limit resets")
        for x in items:
            c = x["id"].split("-")[0][1:]
            reply = got[x["id"]]
            m, nm = RULE_RE.search(reply), NOTE_RE.search(reply)
            rec = {"version": v, "note": nm.group(1).strip() if nm else "", "rule": m.group(1).strip() if m else ""}
            try:
                p = evaluate(rec["rule"], X)
                rec.update(feedback=feedback(p, y, rows, hist), history_brier=brier(p[hist], y[hist]), hidden_brier=brier(p[hid], y[hid]))
            except (ValueError, SyntaxError, TypeError) as err:
                rec.update(feedback=f"The rule could not be applied: {err}", history_brier=None, hidden_brier=None)
            led[c].append(rec)
        led_path.write_text(json.dumps(led, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[loop] version {v}: " + "; ".join(f"chain {c} hidden {vs[-1]['hidden_brier']}" for c, vs in led.items() if len(vs) == v), flush=True)


def stopped(vs: list[dict]) -> bool:
    h = [x["hidden_brier"] if x["hidden_brier"] is not None else np.inf for x in vs]
    return len(h) >= PATIENCE + 1 and min(h[-PATIENCE:]) >= min(h[:-PATIENCE])


def ci(d: np.ndarray, ciks: list[str], rng: np.random.Generator, draws: int = 10_000) -> dict:
    cs = sorted(set(ciks))
    at = np.array([cs.index(c) for c in ciks])
    w = rng.multinomial(len(cs), [1 / len(cs)] * len(cs), size=draws)[:, at].astype(float)
    b = (w @ d) / w.sum(1)
    lo, hi = np.quantile(b, (0.05, 0.95))
    return {"est": round(float(d.mean()), 5), "ci90": [round(float(lo), 5), round(float(hi), 5)]}


def score(_: argparse.Namespace) -> None:
    rows, X, y, sets, bl = data()
    led = json.loads((OUT / "ledger.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(SEED)
    out: dict = {"chains": {}}
    ps = []
    for c, vs in led.items():
        ok = [x for x in vs if x["hidden_brier"] is not None]
        best = min(ok, key=lambda x: x["hidden_brier"])
        p = evaluate(best["rule"], X)
        ps.append(p)
        out["chains"][c] = {"versions": len(vs), "valid": len(ok), "chosen": best["version"], "rule": best["rule"],
                            **{s: {"brier": round(brier(p[sets == s], y[sets == s]), 4), "baseline_brier": round(brier(bl[sets == s], y[sets == s]), 4),
                                   "accuracy": round(float(np.mean((p[sets == s] > 0.5) == (y[sets == s] == 1))), 3)} for s in ("history", "hidden", "clean")}}
    pm = np.mean(ps, axis=0)
    for s in ("hidden", "clean"):
        m = sets == s
        ciks = [r["cik"] for r, k in zip(rows, m) if k]
        d = np.mean([(p[m] - y[m]) ** 2 for p in ps], axis=0) - (bl[m] - y[m]) ** 2
        out[s] = {"episodes": int(m.sum()), "rate": round(float(y[m].mean()), 3), "brier_rules_minus_baseline": ci(d, ciks, rng),
                  "accuracy_rules_mean": round(float(np.mean([np.mean((p[m] > 0.5) == (y[m] == 1)) for p in ps])), 3),
                  "accuracy_baseline": round(float(np.mean((bl[m] > 0.5) == (y[m] == 1))), 3),
                  "brier_constant": round(brier(np.full(m.sum(), y[sets == "history"].mean()), y[m]), 4),
                  "brier_averaged_rule": round(brier(pm[m], y[m]), 4)}
    lo, hi = out["clean"]["brier_rules_minus_baseline"]["ci90"]
    out["verdict"] = "beats the code baseline" if hi < 0 else "loses to the code baseline" if lo > 0 else "no difference shown"
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (build, loop, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
