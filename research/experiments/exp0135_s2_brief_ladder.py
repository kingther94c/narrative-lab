"""EXP-0135: from the brief back towards the release: which part brings the leak back? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0135. Five arms on EXP-0130's 60 old and 60 clean episodes, one
call each: the open text (EXP-0036's A1, word for word), the brief (EXP-0036's B, word for word), and the brief with the
tables, the prose, or the whole of EXP-0130's blinded base view (EXP-0125's base blinding, names coded, every figure
noised). Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0135_s2_brief_ladder.py prepare      # then emit, run, ingest (run name exp0135)
    $P/exp0135_s2_brief_ladder.py score
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0122_s2_prose_rewrites as e122  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0130_s2_time_by_leak as e130  # noqa: E402
import exp0131_s2_open_text_again as e131  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0135"
RUN = "exp0135"
SEED = 20261220
ARMS = ("open", "b", "bt", "bp", "btp")
WHAT = {"bt": "the tables", "bp": "the text outside the tables", "btp": "the whole text"}
OLD_TAIL = "Names, dates and the release's own wording have been removed; work with what is given."
assert e36.B_INTRO.endswith(OLD_TAIL)


def stored(run: str, cid: str) -> str:
    """A prompt as it was sent, without its canary line."""
    call = json.loads((e23.ROOT / run / "outbox" / f"{cid}.json").read_text(encoding="utf-8"))
    tail = e23.CANARY.format(code=call["canary"])
    assert call["prompt"].endswith(tail) and call["agent"] == e26.PM
    return call["prompt"][: -len(tail)]


def parts(i: int) -> dict[str, str]:
    """EXP-0130's blinded base view of an episode, whole and split as EXP-0126 split it."""
    view = (e130.OUT / "views" / "base" / f"{i:03d}.txt").read_text(encoding="utf-8")
    sp = e122.split(view)
    join = lambda xs: re.sub(r"\n{3,}", "\n\n", "\n".join(xs)).strip()  # noqa: E731
    return {"bt": join(p["text"] for p in sp if p["kind"] == "t"), "bp": "\n\n".join(p["text"].strip() for p in sp if p["kind"] == "p"), "btp": view.strip()}


def ladder(b: str, arm: str, text: str) -> str:
    """The brief's prompt with one part of the blinded release added after the summary."""
    new = (f"The summary is followed by {WHAT[arm]} of the release itself, with names replaced by codes and every figure slightly altered; "
           "the summary and the facts were computed from the release before that. Work with what is given.")
    assert b.count(OLD_TAIL) == 1
    return b.replace(OLD_TAIL, new) + f"\n\n{WHAT[arm][0].upper() + WHAT[arm][1:]} of the release:\n\n" + text


def prepare(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    built = json.loads((e36.OUT / "built.json").read_text(encoding="utf-8"))
    key = e26.load(e131.KEY)
    rng = random.Random(SEED)
    items, size = [], {a: [] for a in ARMS}
    for k in key:
        i = k["i"]
        b = stored(e36.RUN, f"b{i:03d}")
        assert b == e36.pm_prompt("b", None, built[str(i)]["facts"], built[str(i)]["brief"])
        prompts = {"open": stored(e36.RUN, f"c{i:03d}"), "b": b, **{a: ladder(b, a, t) for a, t in parts(i).items()}}
        for a in rng.sample(ARMS, len(ARMS)):
            items.append({"id": f"z{k['n']:03d}-{a}", "agent": e26.PM, "prompt": prompts[a]})
            size[a].append(len(prompts[a]))
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    rep = {"episodes": len(key), "calls": len(items), "median_characters": {a: int(np.median(v)) for a, v in size.items()},
           "million_tokens_of_prompt": round(sum(map(sum, size.values())) / 3.37 / 1e6, 1)}
    (OUT / "prepare.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep))


def score(_: argparse.Namespace) -> None:
    key = e26.load(e131.KEY)
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if len(got) < len(ARMS) * len(key):
        sys.exit(f"{len(got)} of {len(ARMS) * len(key)} calls answered: no score before all are")
    code = e129.references(key)[1]
    then = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / e36.RUN) if r["canary_ok"]}
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    gap = lambda v: bt.mean(v, "old") - bt.mean(v, "clean")  # noqa: E731
    out: dict = {"answered": len(got)}
    for lab in e36.LABELS:
        y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in key])
        on = lambda p: np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p))  # noqa: E731, B023
        ro = {a: on(np.array([e129.prob_in(got[f"z{k['n']:03d}-{a}"], lab) for k in key])) for a in ARMS}
        cb = on(code[lab])
        r0 = {"readout": {g: round(float(bt.mean(ro["open"], g)[0]), 3) for g in ("old", "clean")}, "leak": e129.ci(gap(ro["open"]))}
        r0["clean_readout_minus_exp0131"] = e129.ci(bt.mean(ro["open"] - on(e131.again(key)[lab]), "clean"))
        out[lab] = {"open": r0}
        for a in ARMS[1:]:
            lost = e129.ci(bt.mean(ro[a] - ro["open"], "clean"))
            kept = lost["est"] >= -0.03 and lost["ci90"][0] > -0.10
            r = {"readout": {g: round(float(bt.mean(ro[a], g)[0]), 3) for g in ("old", "clean")}, "leak": e129.ci(gap(ro[a])),
                 "leak_beyond_code_baseline": e129.ci(gap(ro[a] - cb)), "leak_removed_against_open_text": e129.ci(gap(ro["open"] - ro[a])),
                 "clean_readout_minus_open_text": lost, "signal_kept": kept}
            if a != "b":
                r["leak_added_to_the_brief"] = e129.ci(gap(ro[a] - ro["b"]))
                r["clean_readout_minus_brief"] = e129.ci(bt.mean(ro[a] - ro["b"], "clean"))
            else:
                r["clean_readout_minus_exp0036"] = e129.ci(bt.mean(ro["b"] - on(np.array([e129.prob_in(then[f"b{k['i']:03d}"], lab) for k in key])), "clean"))
            r["verdict"] = e130.verdict(r["leak"], r["leak_beyond_code_baseline"], kept)
            out[lab][a] = r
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
