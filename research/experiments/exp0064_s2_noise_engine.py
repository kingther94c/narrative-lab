"""EXP-0064: the default noise engine of S2 blinding wave 3 (M0)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0064 (2026-12-01); design
research/design/s2_blinding_wave3.md §5.1. Every number is classified by EXP-0022's parser and
noised by its type: levels, share counts and per-share amounts by a relative ±5 basis points,
free percentages by at most 0.05 points, linked totals, growth rates and margins re-derived. The
printed precision changes where it would hide the noise (one decimal more), and sometimes drops a
decimal where nothing is lost. Years and dates are left to M4 and M6. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0064_s2_noise_engine.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0064_s2_noise_engine.py show --episode 0
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import random
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0064"
BP = 0.0005  # relative bound on levels, counts and per-share amounts
PCT_BOUND = 100 * BP  # points (0.05), EXP-0022's bound on percentages that link to nothing
DROP = 0.2  # chance of one decimal fewer where nothing is lost
SEED = 20261202


def _bp_last_digit(rng: random.Random, t, v: float) -> float:
    return v * (1 + rng.uniform(-BP, BP))  # replaces EXP-0022's redraw of the last digit


def noise_view(raw: str, year: int, seed: int) -> tuple[str, dict]:
    """The release with M0's noise; returns the text and a record."""
    rng = random.Random(seed)
    doc = e22.Doc(e22.clean(raw), year)
    saved = e22.redraw_last_digit
    e22.redraw_last_digit = _bp_last_digit
    try:
        rec = e22.noise(doc, rng, BP)
    finally:
        e22.redraw_last_digit = saved
    guard = collections.Counter()  # after EXP-0022's links: no flips, no outsized changes, small counts left
    for t in doc.toks:
        if t.new is None or t.kind == "year":
            continue
        if t.kind in ("level", "shares", "per_share", "other") and t.dec == 0 and abs(t.value) < 100:
            t.new = None  # a small whole number (units, stores, aircraft): 5 bp cannot show
            guard["small_whole_kept"] += 1
            continue
        if t.value and t.new * t.value < 0:
            t.new = t.value
            guard["sign_flip_reverted"] += 1
            continue
        if t.kind != "pct" and abs(t.new - t.value) > 3 * BP * abs(t.value) + e22.tol(t):
            t.new = t.value * (1 + rng.uniform(-BP, BP))  # a link that amplified the noise: own noise only
            guard["outsized_capped"] += 1
        elif t.kind == "pct" and abs(t.new - t.value) > e22.tol(t) + PCT_BOUND:
            t.new = t.value + rng.uniform(-PCT_BOUND, PCT_BOUND) if t.value else t.value
            guard["pct_capped"] += 1
    prec = collections.Counter()
    dec0 = {id(t): t.dec for t in doc.toks}  # printed precision before any change
    for t in doc.toks:
        if t.new is None or t.kind == "year":
            continue
        shown_same = round(t.new, t.dec) == round(t.value, t.dec)
        if shown_same:  # add decimals until the noise shows: at most three more, four in all
            while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < min(dec0[id(t)] + 3, 4):
                t.dec += 1
            prec[f"plus_{t.dec - dec0[id(t)]}"] += 1
        elif t.dec > 0 and t.row is None and t.kind in ("level", "pct") and rng.random() < DROP:  # prose only
            d = t.dec - 1
            if round(t.new, d) != 0 and math.copysign(1, round(t.new, d)) == math.copysign(1, t.value or 1):
                t.dec = d
                prec["one_fewer"] += 1
    text, edits = e22.apply_numbers(doc)
    kinds = collections.Counter(t.kind for t in doc.toks)
    changed = collections.Counter(t.kind for t in doc.toks if t.new is not None)
    tol0 = lambda t: 0.5 * 10 ** (-dec0[id(t)]) + 1e-9  # noqa: E731
    lv = [max(0.0, abs(t.new - t.value) - tol0(t)) / abs(t.value) for t in doc.toks
          if t.new is not None and t.kind in ("level", "shares", "per_share") and t.value]  # beyond the printed precision
    pc = [max(0.0, abs(t.new - t.value) - tol0(t)) for t in doc.toks if t.new is not None and t.kind == "pct"]
    flips = sum(1 for t in doc.toks if t.new is not None and t.value and t.new * t.value < 0)
    return text, {"noise": rec, "guard": dict(guard), "precision": dict(prec), "numbers": dict(kinds), "changed": dict(changed),
                  "unchanged": {k: kinds[k] - changed.get(k, 0) for k in kinds},
                  "max_rel_level": max(lv, default=0.0), "max_abs_pct": max(pc, default=0.0), "sign_flips": flips,
                  "edits": len(edits)}


def sample() -> list[dict]:
    key26 = [json.loads(line) for line in open(e22.DRIVE / "s2" / "exp0026" / "key.jsonl", encoding="utf-8")]
    old = [k for k in key26 if k["group"] == "old"]
    key36 = [json.loads(line) for line in open(e22.DRIVE / "s2" / "exp0036" / "key.jsonl", encoding="utf-8")]
    clean = [k for k in key36 if k["group"] == "clean"]
    rng = random.Random(SEED)
    return [dict(k, group="old") for k in rng.sample(old, 30)] + [dict(k, group="clean") for k in rng.sample(clean, 30)]


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, tot = [], collections.Counter()
    for k in sample():
        p = e22.text_path(k)
        if p is None:
            continue
        text, rec = noise_view(p.read_text(encoding="utf-8"), int(k["quarter_end"][:4]), SEED + zlib.crc32(k["accession"].encode()) % 10_000)
        rows.append({"group": k["group"], "accession": k["accession"], **{x: rec[x] for x in ("max_rel_level", "max_abs_pct", "sign_flips", "edits")},
                     "numbers": rec["numbers"], "unchanged": rec["unchanged"], "precision": rec["precision"]})
        for x in ("numbers", "changed"):
            for kind, n in rec[x].items():
                tot[f"{x}:{kind}"] += n
        for kind, n in rec["precision"].items():
            tot[f"precision:{kind}"] += n
        for kind, n in rec["guard"].items():
            tot[f"guard:{kind}"] += n
    rep = {"episodes": len(rows), "totals": dict(sorted(tot.items())),
           "max_rel_level": max(r["max_rel_level"] for r in rows), "max_abs_pct": max(r["max_abs_pct"] for r in rows),
           "sign_flips": sum(r["sign_flips"] for r in rows), "edits_median": sorted(r["edits"] for r in rows)[len(rows) // 2]}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    k = sample()[a.episode]
    raw = e22.text_path(k).read_text(encoding="utf-8")
    text, rec = noise_view(raw, int(k["quarter_end"][:4]), SEED + zlib.crc32(k["accession"].encode()) % 10_000)
    base = e22.clean(raw)
    print(json.dumps({x: rec[x] for x in ("numbers", "changed", "precision", "max_rel_level", "max_abs_pct", "sign_flips")}, indent=1))
    import difflib
    for line in list(difflib.unified_diff(base.splitlines(), text.splitlines(), lineterm="", n=0))[:a.lines]:
        print(line[:200])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, default=0)
    s.add_argument("--lines", type=int, default=40)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
