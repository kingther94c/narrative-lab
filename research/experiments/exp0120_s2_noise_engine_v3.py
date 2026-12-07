"""EXP-0120: noise engine v3, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0120 (2026-12-07, amended the same
day before any code). EXP-0065 kept only the arithmetic relations it found by value. Here noise is a
few factors per release instead of one draw per number: the current quarter shifted through
EXP-0069's engine (the true scenario by at most 5 basis points), then one factor for money, one for
share counts, their ratio for per-share amounts. Percentages that no amount on the page implies get
EXP-0065's small noise, the same wherever the figure is printed. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0120_s2_noise_engine_v3.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0120_s2_noise_engine_v3.py show --i 41
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0065_s2_noise_engine_v2 as e65  # noqa: E402
import exp0069_s2_scenario_engine as e69  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0120"
SEED = 20261207
LOW, HIGH = 2e-4, 5e-4  # a factor is off 1 by 2 to 5 basis points, either way


def implied(doc: e22.Doc) -> set[int]:
    """Percentages that follow from amounts on the page: growth or ratio within a table row, margins, and prose that repeats them or its paragraph's amounts."""
    out = {id(t) for t, *_ in doc.growth} | {id(c) for pr, _, _ in doc.margins for c in doc.rows[pr][1]}
    fits = lambda t, a, b: b and min(abs(100 * abs(a / b) - abs(t.value)), abs(abs(100 * (a / b - 1)) - abs(t.value))) <= e22.tol(t) * 1.02  # noqa: E731
    for _, cells in doc.rows.values():
        amounts = [u for u in cells if u.kind != "pct"]
        for t in cells:
            if t.kind == "pct" and id(t) not in out and any(fits(t, u.value, v.value) for u in amounts for v in amounts if u is not v):
                out.add(id(t))
    known = {(abs(t.value), t.dec) for t in doc.toks if id(t) in out}
    paras, _ = e65.boundaries(doc.text)
    import bisect
    by = collections.defaultdict(list)
    for t in doc.toks:
        if t.row is None and t.kind in ("level", "per_share") and t.value:
            by[bisect.bisect_right(paras, t.start)].append(t)
    for t in doc.toks:
        if t.row is None and t.kind == "pct" and t.value:
            near = [u for u in by[bisect.bisect_right(paras, t.start)] if abs(u.start - t.start) < 400]
            if (abs(t.value), t.dec) in known or any(fits(t, u.value * e69.unit_after(u, doc.text), v.value * e69.unit_after(v, doc.text)) for u in near for v in near if u is not v and u.kind == v.kind):
                out.add(id(t))
    return out


def level_noise(text: str, year: int, seed: int) -> tuple[str, dict]:
    """One factor for money, one for shares, their ratio per share; free percentages moved by at most EXP-0065's bound."""
    rng = random.Random(seed)
    draw = lambda: 1 + rng.uniform(LOW, HIGH) * rng.choice((-1, 1))  # noqa: E731
    money, shares = draw(), draw()
    factor = {"level": money, "other": money, "shares": shares, "per_share": money / shares}
    doc = e69.Doc(text, year)
    fixed = implied(doc)
    free: dict[tuple[float, int], float] = {}
    rec: collections.Counter = collections.Counter()
    for t in doc.toks:
        if t.row is None and re.fullmatch(r"\(\d{1,2}\)", text[t.start - (text[t.start - 1: t.start] == "("): t.end + (text[t.end: t.end + 1] == ")")].strip()):
            rec["footnote_mark_left"] += 1
            continue
        if t.kind == "year" or e22.is_year(t) or not t.value or e69.is_id(t, text) or (t.kind == "other" and t.row is None and not e65.noisable_other(t, text)):
            rec["left"] += 1
            continue
        if t.kind == "pct":
            if id(t) in fixed:
                rec["pct_implied"] += 1
                continue
            key = (abs(t.value), t.dec)
            if key not in free:
                free[key] = rng.uniform(-e65.PCT_BOUND, e65.PCT_BOUND)
            x = abs(t.value) + free[key]
            if x <= 0:
                continue
            t.new = x if t.value > 0 else -x
            rec["pct_free"] += 1
            while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < 2:
                t.dec += 1
            continue
        t.new = t.value * factor.get(t.kind, money)
        dec0, big = t.dec, t.digits >= 4
        while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < min(dec0 + 3, 4):
            t.dec += 1  # EXP-0065's rule: a small number shows its noise in more decimals
        same = round(t.new, t.dec) == round(t.value, t.dec)
        rec["amount_with_more_decimals"] += t.dec > dec0
        rec[f"amount_{'4+' if big else 'under_4'}_digits"] += 1
        rec[f"amount_{'4+' if big else 'under_4'}_digits_changed"] += not same
    out, _ = e22.apply_numbers(doc)
    return out, dict(rec)


def scenario_text(rel: str, year: int, rev: float, prior: float, dr: dict, seed: int) -> tuple[str, str, dict]:
    """One scenario's text; the true one (shift 0) goes through the same engine with a shift of at most 5 basis points."""
    rng = random.Random(seed)
    if not dr["d"]:
        dr = {**dr, "d": rng.uniform(LOW, HIGH) * rng.choice((-1, 1))}
    moved, rec = e69.move_release(rel, year, rev, prior, dr)
    text, n = level_noise(moved, year, seed + 1)
    return text, moved, {"d": dr["d"], "moves": rec, "noise": n}


def holds(text: str, year: int, rels: list[tuple], ech: list[tuple], base: list[e22.Tok]) -> dict | None:
    """EXP-0069's two tests with the true release's rounding as the tolerance (more decimals do not make its own rounding gaps failures)."""
    toks = e22.Doc(text, year).toks
    if len(toks) != len(base):
        return None
    tl = [max(e22.tol(t), e22.tol(b)) for t, b in zip(toks, base)]
    out: collections.Counter = collections.Counter()
    for kind, w, rest in rels:
        x = [toks[k].value for k in rest]
        if kind == "growth":
            y = abs((x[0] / x[1] - 1) * 100) if x[1] else 0.0
            good = abs(y - abs(toks[w].value)) <= tl[w] * 1.1 + 100 * (tl[rest[0]] + tl[rest[1]] * abs(x[0] / (x[1] or 1))) / abs(x[1] or 1)
        else:
            y = sum(x) if kind == "sum" else x[0] - sum(x[1:])
            good = abs(y - toks[w].value) <= tl[w] + sum(tl[k] for k in rest)
        out[f"{kind}_hold"] += good
        out[f"{kind}_of"] += 1
        out["hold"] += good
        out["of"] += 1
        if not good:
            FAILS.append((kind, base[w].raw, toks[w].raw, [(base[k].raw, toks[k].raw) for k in rest[:5]]))
    for w, u, hit in ech:
        out["echo"] += any(abs(abs(toks[w].value) * u - abs(toks[c].value) * s) <= 1.5 * (tl[w] * u + tl[c] * s) for c, s in hit)
        out["echo_of"] += 1
    return dict(out)


FAILS: list[tuple] = []


def check(a: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    key, built, eps, lines, series = e69.material()
    rng = random.Random(e69.SEED)
    dev = {k["i"] for g in ("old", "clean") for k in rng.sample([x for x in key.values() if x["group"] == g], 12)}
    pick = [k for k in key.values() if (k["i"] in dev) == bool(a.dev)]
    cons = {"S0": collections.Counter(), "S1-S3": collections.Counter()}
    noise: collections.Counter = collections.Counter()
    ok = n_texts = 0
    worst = 0.0
    for ep in pick:
        year, ser = int(ep["quarter_end"][:4]), series.get(ep["cik"], [])
        cur = next((r for r in ser if r["end"] == ep["quarter_end"]), None)
        if not cur or cur.get("g") is None:
            continue
        rel = e22.clean(e22.text_path(ep).read_text(encoding="utf-8"))
        rev, prior = cur["rev"], cur["rev_prior"]
        base = e69.Doc(rel, year)
        if not any(t.digits >= 3 and t.row is not None and t.kind in ("level", "pct") and any(e69.near(t, s, rev) for s in (1e6, 1e3, 1.0, 1e9)) for t in base.toks):
            continue
        rels, ech = e69.relations(rel, year, rev, prior), e69.echoes(rel, year, rev, prior)
        base_toks = e22.Doc(rel, year).toks
        form = built[ep["i"]]["form"]
        has_g = bool(form) and any(form.get(f"{t}_guidance_growth_{e}") is not None for t in ("next_quarter", "full_year") for e in ("low", "high"))
        for dr in e69.draws(ep, cur["g"], has_g):
            text, moved, rec = scenario_text(rel, year, rev, prior, dr, SEED + 10 * dr["s"] + zlib.crc32(ep["accession"].encode()) % 1_000_000)
            side = cons["S0" if dr["s"] == 0 else "S1-S3"]
            h = holds(text, year, rels, ech, base_toks)
            if h is None:
                side["not_aligned"] += 1
                continue
            side.update({**h, "texts": 1})
            noise.update(rec["noise"])
            if dr["s"]:
                n_texts += 1
                ok += e69.accept(rel, moved, year, rev, cur["g"], dr)["ok"]
            else:
                toks = e22.Doc(text, year).toks
                worst = max([worst] + [(abs(u.value - t.value) - e22.tol(t)) / abs(t.value) for t, u in zip(base.toks, toks) if t.kind in ("level", "shares", "per_share") and t.value and t.digits >= 4 and t.row is not None and id(t) not in base.change_ids])
    rep = {"episodes": len(pick), "consistency": {k: {**v, "share": round(v["hold"] / max(1, v["of"]), 4), "echo_share": round(v["echo"] / max(1, v["echo_of"]), 4)} for k, v in cons.items()},
           "accepted": [ok, n_texts], "numbers": dict(noise), "largest_relative_change_S0": worst}
    (OUT / ("check_dev.json" if a.dev else "check.json")).write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    if a.dev:
        for x in random.Random(1).sample(FAILS, min(14, len(FAILS))):
            print(x)


def show(a: argparse.Namespace) -> None:
    import difflib
    key, _, _, _, series = e69.material()
    ep = key[a.i]
    cur = next(r for r in series[ep["cik"]] if r["end"] == ep["quarter_end"])
    rel = e22.clean(e22.text_path(ep).read_text(encoding="utf-8"))
    text, _, rec = scenario_text(rel, int(ep["quarter_end"][:4]), cur["rev"], cur["rev_prior"], {"s": 0, "d": 0.0, "guidance_shift": 0.0}, SEED)
    print(rec)
    for line in [x for x in difflib.unified_diff(rel.splitlines(), text.splitlines(), lineterm="", n=0) if x[:1] in "+-" and x[1:].strip() and x[:3] not in ("+++", "---")][:a.lines]:
        print(re.sub(r"\s{3,}", "   ", line)[:200])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--dev", action="store_true", help="the 24 episodes EXP-0069 was written on")
    c.set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--i", type=int, required=True)
    s.add_argument("--lines", type=int, default=30)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
