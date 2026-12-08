"""EXP-0131: EXP-0036's open-text calls again, word for word, two weeks later. S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0131. EXP-0129's calls on clean episodes came out better than
EXP-0036's on the same episodes. The prompt differs by one sentence and a few basis points of noise, the date by 16
days. This run holds the prompt and changes the date. Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0131_s2_open_text_again.py prepare      # then emit, run, ingest (run name exp0131)
    $P/exp0131_s2_open_text_again.py score
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0131"
KEY = e23.DRIVE / "s2" / "exp0130" / "key.jsonl"  # 60 old and 60 clean episodes; EXP-0129's 106 are among them
RUN = "exp0131"
SEED = 20261216


def prepare(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for k in e26.load(KEY):
        call = json.loads((e23.ROOT / e36.RUN / "outbox" / f"c{k['i']:03d}.json").read_text(encoding="utf-8"))
        tail = e23.CANARY.format(code=call["canary"])
        assert call["prompt"].endswith(tail) and call["agent"] == e26.PM
        items.append({"id": f"o{k['i']:03d}", "agent": e26.PM, "prompt": call["prompt"][: -len(tail)]})
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    print(f"[prepare] {len(items)} calls, {sum(len(i['prompt']) for i in items) / 3.37 / 1e6:.1f} million tokens")


def again(key: list[dict]) -> dict[str, np.ndarray]:
    """The probability of "yes" per label, in the order of key."""
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    miss = [k["i"] for k in key if f"o{k['i']:03d}" not in got]
    if miss:
        sys.exit(f"{len(miss)} open-text calls are not answered yet")
    return {lab: np.array([e129.prob_in(got[f"o{k['i']:03d}"], lab) for k in key]) for lab in e36.LABELS}


def score(_: argparse.Namespace) -> None:
    out: dict = {}
    key = e26.load(KEY)
    test = e26.load(e129.OUT / "key.jsonl")
    m1 = e129.read(e129.RUN, test, "m")[0]
    for name, ks in (("all_120", key), ("EXP-0129", test)):
        bt = e129.Boot(ks, np.random.default_rng(SEED), 10_000)
        first, now = e129.references(ks)[0], again(ks)
        gap = lambda v: bt.mean(v, "old") - bt.mean(v, "clean")  # noqa: E731, B023
        for lab in e36.LABELS:
            y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in ks])
            on = lambda p: np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p))  # noqa: E731, B023
            a, b = on(first[lab]), on(now[lab])
            r = out.setdefault(name, {})[lab] = {"readout": {g: [round(float(bt.mean(x, g)[0]), 3) for x in (a, b)] for g in bt.grp}, "later_minus_first": {g: e129.ci(bt.mean(b - a, g)) for g in bt.grp},
                                                 "absolute_change_of_the_probability": round(float(np.nanmean(abs(first[lab] - now[lab]))), 3), "leak": {"first": e129.ci(gap(a)), "later": e129.ci(gap(b))}}
            if name == "EXP-0129":
                for arm in e129.ARMS:
                    s0 = on(m1[arm][lab][:, 0])
                    c = e129.ci(bt.mean(s0 - b, "clean"))
                    r[arm] = {"clean_readout_minus_open_text_again": c, "signal_kept": c["est"] >= -0.03 and c["ci90"][0] > -0.10, "leak_removed_against_open_text_again": e129.ci(gap(b - s0))}
    lo, hi = out["all_120"]["revenue"]["later_minus_first"]["clean"]["ci90"]
    out["verdict"] = "the two dates differ" if lo > 0 or hi < 0 else "no difference between the dates found" if max(-lo, hi) <= 0.05 else "undecided"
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
