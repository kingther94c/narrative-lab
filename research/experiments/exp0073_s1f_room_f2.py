"""EXP-0073: room for on-policy distillation in the F2-8k student (S1; development items only).

EXP-0051's rule 2, applied to EXP-0059's F2-8k as EXP-0051's consequences require before F3
starts: F2-8k answers each of EXP-0059's 446 development R v1 base items 8 times, sampled exactly
as EXP-0051 sampled the released 0.8B (EXP-0050's standard instruction, no tool, 512 tokens and
the forced answer, temperature 0.7, top-p 0.95, seed 20261126 + item index, one batch of 8 an
item). Greedy is F2-8k's own development run in EXP-0059 (``s1/exp0059/runs/rdev/F2-8k.jsonl``).

Rule: room = pass@8 - greedy on the open templates (R1.7, R1.8, R1.9), R score as EXP-0050; F3
stays if room >= 10 points. Descriptive: greedy, mean@8, maj@8 and pass@8 by template and overall,
forced share, tokens, seconds a batch. Every item is a development item; Claude may read them.

  check   one batch on the first item (speed, memory), the same seed twice, greedy rows present
  sample  the 8 samples per item, resumable
  score   the rule and the descriptive slices, to scores.json
  queue   sample, then score

    conda run --no-capture-output -n py313 python research/experiments/exp0073_s1f_room_f2.py check
    conda run --no-capture-output -n py313 python research/experiments/exp0073_s1f_room_f2.py queue
"""

from __future__ import annotations

import argparse
import collections
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0051_s1f_diagnostics as D51  # noqa: E402  (frozen; sampling and EXP-0051's rule 2)
import exp0059_s1f_main as M  # noqa: E402  (frozen; development items, F2-8k's weights and greedy run)

R, S = M.R, M.S
ARM = "F2-8k"
OUT = M.OUT.parent / "exp0073"
K, SEED0, ROOM, OPEN = D51.K, D51.SEED0, D51.ROOM, D51.OPEN_TEMPLATES


def items() -> list[dict]:
    return M.eval_set("rdev")


def sample(_: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    path = OUT / "samples" / f"{ARM}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in M.jl(path)}
    its = items()
    if all(i["id"] in done for i in its):
        return
    model, tok = M.load_arm(ARM)
    for n, it in enumerate(its):
        if it["id"] in done:
            continue
        for row in D51.sample_batch(model, tok, it, SEED0 + n):
            row["peak_gib"] = round(mx.get_peak_memory() / S.GIB, 2)
            M.E.append(path, row)


def score(_: argparse.Namespace) -> None:
    import numpy as np

    S.need_drive()
    ri = items()
    g = M.graded("rdev", ARM, ri)
    greedy = np.array([g[i["id"]]["correct"] for i in ri], float)
    by = {i["id"]: i for i in ri}
    samp = collections.defaultdict(list)
    for r in M.jl(OUT / "samples" / f"{ARM}.jsonl"):
        samp[r["id"]].append({**r, **R.grade_r(by[r["id"]], r["response"])})
    if len(samp) != len(ri) or any(len(v) != K for v in samp.values()):
        sys.exit(f"samples: {len(samp)} items")
    share = np.array([np.mean([s["correct"] for s in samp[i["id"]]]) for i in ri])
    anyc = np.array([float(any(s["correct"] for s in samp[i["id"]])) for i in ri])

    def vote(i):  # EXP-0051's majority vote, ties to the earliest sample
        answers = [s["answer"] for s in samp[i["id"]]]
        counts = collections.Counter(R.norm(str(x)) if x is not None else None for x in answers)
        counts.pop(None, None)
        if not counts:
            return 0.0
        top = max(counts.values())
        for s in samp[i["id"]]:
            if s["answer"] is not None and counts[R.norm(str(s["answer"]))] == top:
                return float(s["correct"])
        return 0.0

    maj = np.array([vote(i) for i in ri])
    boot = R.Boot([i["cik"] for i in ri])
    per_t = {}
    for t in R.TEMPLATES:
        ix = [k for k, i in enumerate(ri) if i["template"] == t]
        its = [ri[k] for k in ix]
        m = len(its[0]["options"]) if its[0]["kind"] == "label" else 0
        per_t[t] = {"n": len(its), "greedy": round(R.macro(its, greedy[ix]), 1),
                    "mean_at_8": round(R.macro(its, share[ix]), 1), "maj_at_8": round(R.macro(its, maj[ix]), 1),
                    "pass_at_8": round(R.macro(its, anyc[ix]), 1)}
        if m:
            per_t[t]["chance_pass_at_8"] = round(100 * (1 - (1 - 1 / m) ** K), 1)
    oi = [k for k, i in enumerate(ri) if i["template"] in OPEN]
    op = [ri[k] for k in oi]
    Wo = boot.weights([i["cik"] for i in op])
    summary = {"open_greedy": round(R.macro(op, greedy[oi]), 1),
               "open_pass_at_8": round(R.macro(op, anyc[oi]), 1),
               "open_pass_at_8_ci": R.ci(R.macro(op, anyc[oi], Wo)),
               "open_room_ci": R.ci(R.macro(op, anyc[oi], Wo) - R.macro(op, greedy[oi], Wo)),
               "open_maj_at_8": round(R.macro(op, maj[oi]), 1),
               "all_greedy": round(R.macro(ri, greedy), 1), "all_mean_at_8": round(R.macro(ri, share), 1),
               "all_maj_at_8": round(R.macro(ri, maj), 1)}
    room = summary["open_pass_at_8"] - summary["open_greedy"]
    allrows = [s for v in samp.values() for s in v]
    res = {"n": {"items": len(ri), "companies": len({i["cik"] for i in ri}), "open items": len(op)},
           "per_template": per_t, "summary": summary,
           "forced_pct": round(100 * np.mean([s["forced"] for s in allrows]), 1),
           "mean_generated_tokens": round(float(np.mean([s["generated_tokens"] for s in allrows])), 1),
           "seconds_per_batch": round(float(np.mean([v[0]["batch_seconds"] for v in samp.values()])), 2),
           "rule": {"room_open_points": round(room, 1), "F3_stays": bool(room >= ROOM)}}
    (OUT / "scores.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


def check(_: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    ri = items()
    g = M.graded("rdev", ARM, ri)  # exits unless all 446 greedy rows are there
    print(f"[check] development items {len(ri)}, greedy rows {len(g)}, open items "
          f"{sum(i['template'] in OPEN for i in ri)}")
    model, tok = M.load_arm(ARM)
    mx.reset_peak_memory()
    rows = D51.sample_batch(model, tok, ri[0], SEED0)
    gr = [R.grade_r(ri[0], r["response"]) for r in rows]
    print(f"[check] batch of {K}: {rows[0]['batch_seconds']}s, tokens {[r['generated_tokens'] for r in rows]}, "
          f"distinct responses {len({r['response'] for r in rows})}, correct {sum(x['correct'] for x in gr)}, "
          f"peak {mx.get_peak_memory() / S.GIB:.2f} GiB")
    rows2 = D51.sample_batch(model, tok, ri[0], SEED0)
    same = [r["response"] for r in rows] == [r["response"] for r in rows2]
    print(f"[check] same seed reproduces the batch: {same}")
    assert same


def queue(_: argparse.Namespace) -> None:
    S.need_drive()
    for cmd in ("sample", "score"):
        print(time.strftime("%Y-%m-%d %H:%M:%S"), cmd, flush=True)
        if subprocess.run([sys.executable, __file__, cmd]).returncode != 0:
            sys.exit(f"step failed: {cmd}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(required=True)
    for name, fn in (("check", check), ("sample", sample), ("score", score), ("queue", queue)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
