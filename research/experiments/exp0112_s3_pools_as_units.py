"""EXP-0112: the S3 probes of learning again, with the pool as the unit, and the size of EXP-0110. No model call.

EXP-0105, EXP-0106 and EXP-0108 took their intervals from a bootstrap over 54 items. The 4 to 9 items that
share a pool of past worlds share those worlds, and in the last two also the note written on them, so their
answers are not independent draws of "what experience does". An independent review of EXP-0110's script
(2026-12-08) pointed this out before that test was registered. Here, from the answers on file:

  probes   the contrasts those three entries rest on, again with the pool as the unit: the pool-robust
           standard error with Student's t, and a p-value from changing the signs of whole pools. In EXP-0106
           six pools have two notes each; both units are given. Added: the model less code (EXP-0101's
           E-code) given the same worlds.
  tests    how often four ways of testing call a difference real when there is none, and when it has the
           probes' size, for 12 pools and 54 items with the probes' spreads between and within pools.
  exp0110  the chance that each verdict of EXP-0110 comes out supported, with that script's own functions:
           units (a pool and its note) drawn again from EXP-0106 and from EXP-0108, at their effects and with
           the arms' means made equal; the difference a stratum can detect; and H3.4 at given rates.

A re-analysis: no hypothesis, no verdict, and the probes' registered rules stand as they were written.

    conda run --no-capture-output -n nlab python research/experiments/exp0112_s3_pools_as_units.py
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0110_s3_experiment03 as t  # noqa: E402  (its tests, whose size is asked here; nothing of it is run)

S3 = t.env.DRIVE / "s3"
OUT = S3 / "exp0112"
SOURCES = ("exp0105", "exp0106", "exp0108")
T95 = {5: 2.5706, 11: 2.2010, 35: 2.0301}          # two-sided 95% points of Student's t
COL = {"D": 0, "E": 1, "X": 2, "G": 3, "GX": 4}
SIMS = 4000


def load() -> dict[str, dict]:
    """Experiment -> (item, arm) -> the reply as its script read it. Errors are recomputed from the probabilities and must agree."""
    out = {}
    for e in SOURCES:
        rows = [json.loads(line) for line in (S3 / e / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
        for r in rows:
            r["e"] = t.x.gap(t.sc.UNPARSED if r["p"] is None else r["p"], r["reference"])
            assert abs(r["e"] - r["err"]) < 1e-9
        out[e] = {(r["item"], r["arm"]): r for r in rows}
    return out


def by_unit(d, unit: list) -> dict:
    """Written apart from EXP-0110's by_pool, and compared with it wherever there are 12 units."""
    d, keys = np.asarray(d, dtype=float), sorted(set(unit))
    k, n, mean = len(keys), len(d), float(np.mean(d))
    groups = [d[[u == key for u in unit]] for key in keys]
    se = math.sqrt(k / (k - 1) * sum(float(np.sum(g - mean)) ** 2 for g in groups)) / n
    sums = np.array([g.sum() for g in groups])
    signs = np.array(list(itertools.product((1, -1), repeat=k)))
    p = float(np.mean(np.abs(signs @ sums) >= abs(sums.sum()) - 1e-9))
    sizes = np.array([len(g) for g in groups])
    between = sum(len(g) * (g.mean() - mean) ** 2 for g in groups) / (k - 1)
    within = sum(float(np.sum((g - g.mean()) ** 2)) for g in groups) / (n - k)
    n0 = (n - (sizes ** 2).sum() / n) / (k - 1)
    if k == 12:
        q = t.by_pool(d, unit)
        assert abs(q["p"] - p) < 1e-5 and abs(q["low"] - (mean - T95[11] * se)) < 1e-3 and abs(q["high"] - (mean + T95[11] * se)) < 1e-3
    return {"units": k, "low": round(mean - T95[k - 1] * se, 3), "high": round(mean + T95[k - 1] * se, 3), "p_signs": round(p, 4), "least_p": round(2 / 2 ** k, 4),
            "correlation_within": round(float((between - within) / (between + (n0 - 1) * within)), 2),
            "sd_between": round(math.sqrt(max((between - within) / n0, 0)), 3), "sd_within": round(math.sqrt(within), 3)}


def probes(L: dict) -> list[dict]:
    items = sorted({i for i, _ in L["exp0105"]})
    e = lambda x, arm: np.array([L[x][(i, arm)]["e"] for i in items])  # noqa: E731
    none = np.array([t.x.gap(L["exp0105"][(i, "e20")]["ulm"], L["exp0105"][(i, "e20")]["reference"]) for i in items])
    pool5 = [L["exp0105"][(i, "e20")]["pool"] for i in items]
    note6 = [(L["exp0106"][(i, "g20")]["pool"], L["exp0106"][(i, "g20")]["notes"]) for i in items]
    pool8 = [L["exp0108"][(i, "tf")]["pool"] for i in items]
    move = lambda arm: np.array([t.x.gap(L["exp0108"][(i, arm)]["p"], L["exp0108"][(i, arm)]["ulm"]) for i in items])  # noqa: E731
    code = lambda arm: np.array([t.x.gap(L["exp0105"][(i, arm)]["e_code"], L["exp0105"][(i, arm)]["reference"]) for i in items])  # noqa: E731
    e05, e20, x05, x20 = (e("exp0105", a) for a in ("e05", "e20", "x05", "x20"))
    g, gx = e("exp0106", "g20"), e("exp0106", "gx20")
    tf, tg, df = (e("exp0108", a) for a in ("tf", "tg", "df"))
    rows = [("EXP-0105", "5 worlds less none", True, e05 - none, {"pool": pool5}), ("EXP-0105", "5 worlds less dealt again", True, e05 - x05, {"pool": pool5}),
            ("EXP-0105", "20 worlds less none", True, e20 - none, {"pool": pool5}), ("EXP-0105", "20 worlds less dealt again", True, e20 - x20, {"pool": pool5}),
            ("EXP-0105", "5 dealt again less none", False, x05 - none, {"pool": pool5}), ("EXP-0105", "20 dealt again less none", False, x20 - none, {"pool": pool5}),
            ("EXP-0105", "20 worlds less 5", False, e20 - e05, {"pool": pool5}),
            ("EXP-0105", "5 worlds less code given the same 5", False, e05 - code("e05"), {"pool": pool5}),
            ("EXP-0105", "20 worlds less code given the same 20", False, e20 - code("e20"), {"pool": pool5}),
            ("EXP-0106", "notes less none", True, g - none, {"note": note6, "pool": pool5}), ("EXP-0106", "notes less dealt-again notes", True, g - gx, {"note": note6, "pool": pool5}),
            ("EXP-0106", "notes less the cases", False, g - e20, {"note": note6, "pool": pool5}), ("EXP-0106", "dealt-again notes less none", False, gx - none, {"note": note6, "pool": pool5}),
            ("EXP-0108", "free notes less none", False, tf - none, {"pool": pool8}), ("EXP-0108", "free notes less dealt-again notes", False, tf - df, {"pool": pool8}),
            ("EXP-0108", "guarded less free notes, true pools", True, tg - tf, {"pool": pool8}), ("EXP-0108", "guarded notes less none", False, tg - none, {"pool": pool8}),
            ("EXP-0108", "move from none, guarded less free, dealt-again pools", False, move("dg") - move("df"), {"pool": pool8})]
    return [{"experiment": x, "contrast": name, "in_a_registered_rule": rule, "mean": round(float(d.mean()), 3), "over_items": [round(v, 3) for v in t.over_items(d)],
             **{f"by_{u}": by_unit(d, unit) for u, unit in units.items()}} for x, name, rule, d, units in rows]


def units_of(L: dict, source: str) -> list[np.ndarray]:
    """The errors in D, E, X, G, GX of the items of each note, E and X from EXP-0105."""
    out: dict = {}
    for i in sorted({i for i, _ in L["exp0105"]}):
        a = L["exp0105"][(i, "e20")]
        g, gx = (L[source][(i, n)] for n in (("g20", "gx20") if source == "exp0106" else ("tf", "df")))
        out.setdefault((g["pool"], g.get("notes")), []).append([t.x.gap(a["ulm"], a["reference"]), a["e"], L["exp0105"][(i, "x20")]["e"], g["e"], gx["e"]])
    return [np.array(v) for v in out.values()]


def tail(x: np.ndarray, df: int) -> np.ndarray:
    """Upper tail of Student's t by the trapezium rule (no scipy in this environment)."""
    g = np.linspace(0, 60, 600001)
    pdf = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi) * (1 + g * g / df) ** (-(df + 1) / 2)
    return 0.5 - np.interp(x, g, np.concatenate([[0], np.cumsum((pdf[1:] + pdf[:-1]) / 2 * np.diff(g))]))


def simulated(shape: np.ndarray, mean: float, tau: float, sigma: float, pools: int, n: int, sims: int, rng) -> tuple:
    """Simulated item differences: a normal draw a pool, and the probe's own residuals within. Returns them with their pool sums."""
    idx = np.arange(n) % pools
    d = mean + rng.normal(0, tau, (sims, pools))[:, idx] + sigma * rng.choice(shape, (sims, n))
    return d, np.stack([np.bincount(idx, row, pools) for row in d]), np.bincount(idx)


def sign_p(sums: np.ndarray) -> np.ndarray:
    k = sums.shape[1]
    signs = 1.0 - 2.0 * ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1) if k <= 12 else np.random.default_rng(0).choice([-1.0, 1.0], size=(4000, k))
    return np.concatenate([(np.abs(signs @ part.T) >= np.abs(part.sum(1)) - 1e-9).mean(0) for part in np.array_split(sums, max(1, len(sums) // 500))])


def tests(L: dict) -> dict:
    """Share of simulated strata called real with the registered sign, at a two-sided 0.05: nominal 0.025 when there is no difference."""
    rng, out = np.random.default_rng(20261208), {}
    six, eight = (np.concatenate(units_of(L, s)) for s in ("exp0106", "exp0108"))
    sizes = {"notes less the cases (EXP-0106)": (six, "G", "E", "exp0106"), "notes less dealt-again notes (EXP-0106)": (six, "G", "GX", "exp0106"),
             "notes less none (EXP-0108)": (eight, "G", "D", "exp0108"), "notes less dealt-again notes (EXP-0108)": (eight, "G", "GX", "exp0108")}
    for name, (rows, a, b, source) in sizes.items():
        d = rows[:, COL[a]] - rows[:, COL[b]]
        units = [k for k, u in enumerate(units_of(L, source)) for _ in u]
        c, shape, sign = by_unit(d, units), (d - d.mean()) / d.std(), np.sign(d.mean())
        out[name] = {"mean": round(float(d.mean()), 3), "sd_between": c["sd_between"], "sd_within": c["sd_within"]}
        for label, mean in (("no difference", 0.0), ("the probe's difference", float(d.mean()))):
            x, sums, cnt = simulated(shape, mean, c["sd_between"], c["sd_within"], 12, 54, SIMS, rng)
            m = x.mean(1)
            se = np.sqrt(12 / 11 * ((sums - m[:, None] * cnt) ** 2).sum(1)) / 54
            over_i, over_p = rng.integers(54, size=(1000, 54)), rng.integers(12, size=(1000, 12))
            boot = lambda draws: 2 * np.minimum((draws >= 0).mean(1), (draws <= 0).mean(1))  # noqa: E731
            p = {"bootstrap over items": np.concatenate([boot(row[:, over_i].mean(2)) for row in np.array_split(x, SIMS // 50)]),
                 "bootstrap over pools": np.concatenate([boot(row[:, over_p].sum(2) / cnt[over_p].sum(1)) for row in np.array_split(sums, SIMS // 50)]),
                 "pool-robust t": 2 * tail(np.abs(m / se), 11), "signs of whole pools": sign_p(sums)}
            out[name][label] = {k: round(float(np.mean((v <= 0.05) & (np.sign(m) == sign))), 3) for k, v in p.items()}
    return out


def detectable(L: dict) -> dict:
    """The smallest difference a stratum (12 pools, 54 items), or the three together, finds with 80% power by the signs of whole pools."""
    rng, out = np.random.default_rng(11), {}
    for source in ("exp0106", "exp0108"):
        units = units_of(L, source)
        rows, idx = np.concatenate(units), [k for k, u in enumerate(units) for _ in u]
        for a, b in (*t.HOLM_FAMILY, ("G", "E")):
            d = rows[:, COL[a]] - rows[:, COL[b]]
            c, shape = by_unit(d, idx), (d - d.mean()) / d.std() * np.sign(d.mean())
            found = {}
            for label, pools, alpha in (("a stratum at 0.05", 12, 0.05), ("a stratum at 0.0125", 12, 0.0125), ("the three strata at 0.05", 36, 0.05)):
                low, high = 0.02, 0.8
                for _ in range(10):
                    mid = (low + high) / 2
                    x, sums, _cnt = simulated(shape, mid, c["sd_between"], c["sd_within"], pools, 54 * pools // 12, 1500, rng)
                    power = float(np.mean((sign_p(sums) <= alpha) & (x.mean(1) > 0)))
                    low, high = (low, mid) if power >= 0.8 else (mid, high)
                found[label] = round(high, 2)
            out[f"{a} less {b}, notes of {source}"] = found
    return out


def verdicts(L: dict, sims: int = 1500) -> dict:
    """EXP-0110's verdicts by its own by_pool and holm, on strata of 12 units drawn again from a probe's 12."""
    out, flips = {}, t.FLIPS
    t.FLIPS = 4000                                  # enough for a simulation; the registered test draws 100,000
    for k, source in enumerate(("exp0106", "exp0108")):
        units = units_of(L, source)
        every = np.concatenate(units)
        for label, shift in (("at the probe's effects", 0.0), ("with every arm's mean the same", every.mean(0) - every.mean())):
            rng, use = np.random.default_rng([20261208, k, int(np.ndim(shift))]), [u - shift for u in units]

            def stratum() -> tuple:
                pick = [use[j] for j in rng.integers(len(use), size=12)]
                return np.concatenate(pick), np.repeat(np.arange(12), [len(u) for u in pick])

            n = {"H3.1 in a stratum": 0, "H3.2 in a stratum": 0, "H3.3": 0}
            for _ in range(sims):
                rows, pools = stratum()
                con = {t.name_of(pr): t.by_pool(rows[:, COL[pr[0]]] - rows[:, COL[pr[1]]], pools) for pr in t.HOLM_FAMILY}
                rejected = t.holm({name: c["p"] for name, c in con.items()})
                for h, prs in t.HYPOTHESES.items():
                    n[f"{h} in a stratum"] += all(rejected[t.name_of(pr)] and con[t.name_of(pr)]["mean"] < 0 for pr in prs)
                three = [stratum() for _ in range(3)]
                c = t.by_pool(np.concatenate([r[:, COL["G"]] - r[:, COL["E"]] for r, _ in three]), [(s, p) for s, (_, pp) in enumerate(three) for p in pp])
                n["H3.3"] += c["p"] <= t.ALPHA and c["mean"] > 0
            out[f"notes of {source}, {label}"] = {h: round(v / sims, 3) for h, v in n.items()}
    t.FLIPS = flips
    return out


def h34(claim: float, drop: float, keep: float, n: int = 36) -> float:
    """The chance that H3.4 is supported when a dealt-again note claims a difference with chance `claim`, the verdict drops such a claim with
    chance `drop`, and a true pool's note is right and kept with chance `keep` (otherwise it claims and is dropped)."""
    pmf = lambda m, p: [math.comb(m, j) * p ** j * (1 - p) ** (m - j) for j in range(m + 1)]  # noqa: E731
    claims, right, total = pmf(n, claim), pmf(n, keep), 0.0
    for c in range(1, n + 1):
        for k, q in enumerate(pmf(c, drop)):
            if k >= t.DROP_SHARE * c:
                total += sum(claims[c] * q * right[r] for r in range(t.KEEP_TRUE, n + 1) if k * n > (n - r) * c and t.fisher(k, c - k, n - r, r) <= t.ALPHA)
    return round(total, 3)


def main() -> None:
    t.env.need_drive()
    L = load()
    rates = [(16 / 24, 0.75, 1.0), (16 / 24, 0.75, 0.97), (16 / 24, 0.75, 0.95), (16 / 24, 0.75, 0.9), (16 / 24, 0.6, 0.97), (16 / 24, 0.5, 0.97), (16 / 24, 0.3, 0.97),
             (16 / 24, 0.1, 0.97), (0.3, 0.75, 0.97), (0.1, 0.75, 0.97), (16 / 24, 0.3, 1.0), (1 / 3, 0.3, 1.0), (0.2, 0.3, 1.0)]
    out = {"experiment": "EXP-0112", "inputs_sha256": {e: hashlib.sha256((S3 / e / "replies.jsonl").read_bytes()).hexdigest()[:16] for e in SOURCES},
           "exp0110_script_sha256": hashlib.sha256(Path(t.__file__).read_bytes()).hexdigest()[:16],
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16],
           "probes": probes(L), "tests": tests(L),
           "exp0110": {"supported": verdicts(L), "detectable_at_80_percent": detectable(L),
                       "H3.4": [{"dealt-again notes that claim": round(c, 2), "of them dropped": d, "true notes kept and right": k, "supported": h34(c, d, k)} for c, d, k in rates]}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in out["probes"]:
        for u in ("by_pool", "by_note"):
            if u in r:
                c = r[u]
                print(f"{r['experiment']} {'R' if r['in_a_registered_rule'] else ' '} {r['contrast']:52s} {r['mean']:+.3f}  items [{r['over_items'][0]:+.3f}, {r['over_items'][1]:+.3f}]  "
                      f"{u[3:]} ({c['units']:2d}) [{c['low']:+.3f}, {c['high']:+.3f}]  signs p {c['p_signs']:.4f} (least {c['least_p']:.4f})  correlation {c['correlation_within']:+.2f}")
    print(json.dumps({k: out[k] for k in ("tests", "exp0110")}, indent=1))
    print(f"[exp0112] written to {OUT / 'summary.json'}")


if __name__ == "__main__":
    main()
