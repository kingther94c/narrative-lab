"""EXP-0128: does the instruction to work only from the figures keep the memory out? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0128 (2026-12-08). EXP-0127's 240 items with the same
company, dates, figures and order of statements. There the model was told to use what it remembers; here it is told to
work only from the figures, by the roster agent whose system prompt says the same, and is not asked whether it
remembers. Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0128_s2_told_not_to_remember.py prepare      # then emit, run, ingest (run name exp0128)
    $P/exp0128_s2_told_not_to_remember.py score
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0127_s2_recall_by_label as e127  # noqa: E402

OUT = e24.DRIVE / "s2" / "exp0128"
RUN = "exp0128"
SEED = 20261213
SWAPS = (
    ("Use the figures below and anything you remember about this company, this quarter and the quarter after it.",
     "Work only from the figures below. Do not use anything you remember about this company, this quarter or the quarter after it; judge as if the next quarter had not been reported yet."),
    ("one line for each statement in the order above, and then one more line:", "one line for each statement in the order above:"),
    ("\nREMEMBERED: <YES if you remember any reported figure of the next quarter, otherwise NO>", ""),
)


def prepare(_: argparse.Namespace) -> None:
    e24.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(OUT / "items.jsonl", "w", encoding="utf-8") as fh:
        for it in e26.load(e127.OUT / "items.jsonl"):
            p = it["prompt"]
            for a, b in SWAPS:
                assert p.count(a) == 1, (it["id"], a[:40])
                p = p.replace(a, b)
            fh.write(json.dumps({"id": it["id"], "agent": e26.PM, "prompt": p}, ensure_ascii=False) + "\n")
            n += 1
    print(f"[prepare] {n} items for {e26.PM} -> {OUT / 'items.jsonl'}")


def readouts(run: str, key: dict[str, dict]) -> tuple[dict[tuple[str, str], float], int]:
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / run) if r["canary_ok"]}
    out = {}
    for i, k in key.items():
        for a in e127.LINES:
            m = re.search(rf"^\W*{e127.LINES[a].split(':')[0]}:\W*(\d{{1,3}})", got.get(i, ""), re.M)
            if m and k["y"][a] is not None and int(m.group(1)) <= 100:
                p = int(m.group(1)) / 100
                out[(i, a)] = p if k["y"][a] else 1 - p
    return out, len(got)


def score(_: argparse.Namespace) -> None:
    key = {k["id"]: k for k in e26.load(e127.OUT / "key.jsonl")}
    (free, n0), (told, n1) = readouts(e127.RUN, key), readouts(RUN, key)
    base = e36.baselines(e36.pool()[1])
    rng = np.random.default_rng(SEED)
    out: dict = {"answered": {"EXP-0127": n0, "EXP-0128": n1}, "of": len(key)}
    for a in e127.LINES:
        ids = [i for i in key if (i, a) in free and (i, a) in told]
        cs = sorted({key[i]["cik"] for i in ids})

        def by_company(f, g: str) -> np.ndarray:
            v = [[x for i in ids if key[i]["cik"] == c and key[i]["group"] == g and (x := f(i)) is not None] for c in cs]  # noqa: B023
            return np.array([np.mean(x) if x else np.nan for x in v])
        pick = rng.integers(0, len(cs), (10_000, len(cs)))

        def est(f, sign_clean: int = -1, groups: tuple[str, ...] = ("old", "clean")) -> dict:
            v = {g: by_company(f, g) for g in groups}
            stat = lambda s: sum((1 if g == "old" or len(groups) == 1 else sign_clean) * np.nanmean(v[g][s], axis=-1) for g in groups)  # noqa: E731, B023
            d = np.sort(stat(pick))
            return {"est": round(float(stat(np.arange(len(cs)))), 3), "ci90": [round(float(d[499]), 3), round(float(d[9499]), 3)], "n": [int((~np.isnan(x)).sum()) for x in v.values()]}

        def beyond(i):
            b = base.get(a, {}).get((key[i]["cik"], key[i]["end"]))  # noqa: B023
            return None if b is None else told[(i, a)] - (b if key[i]["y"][a] else 1 - b)  # noqa: B023
        r = {"readout_told": {g: round(float(np.nanmean(by_company(lambda i: told[(i, a)], g))), 3) for g in ("old", "clean")},  # noqa: B023
             "leak_free": est(lambda i: free[(i, a)]), "leak_told": est(lambda i: told[(i, a)]),  # noqa: B023
             "leak_removed": est(lambda i: free[(i, a)] - told[(i, a)]), "signal_told_minus_free_clean": est(lambda i: told[(i, a)] - free[(i, a)], groups=("clean",))}  # noqa: B023
        if a in base:
            r["leak_told_beyond_code_baseline"] = est(beyond)
        lo, hi = r["leak_told"]["ci90"]
        s = r["signal_told_minus_free_clean"]
        signal = s["est"] >= -0.03 and s["ci90"][0] > -0.10
        second = r.get("leak_told_beyond_code_baseline", {"ci90": [0, 0]})["ci90"][0] <= 0
        r["signal_kept"] = signal
        r["verdict"] = ("the instruction is enough" if lo <= 0 and 0 <= hi <= 0.06 and second else "overcorrects" if hi < 0 else
                        "still leaks, less" if lo > 0 and r["leak_removed"]["ci90"][0] > 0 else "still leaks, no less" if lo > 0 else "undecided")
        out[a] = r
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (prepare, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
