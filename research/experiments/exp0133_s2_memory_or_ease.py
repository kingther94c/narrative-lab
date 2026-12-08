"""EXP-0133: is the old-minus-clean gap memory, or are the old quarters easier? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0133. No model call: revenue-growth readouts of EXP-0130 and
EXP-0131 on 120 episodes, with EXP-0132's closed-book figures as the measure of memory, the size of the change in growth
and EXP-0036's code baseline as measures of ease.

    conda run --no-capture-output -n nlab python research/experiments/exp0133_s2_memory_or_ease.py score
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0130_s2_time_by_leak as e130  # noqa: E402
import exp0131_s2_open_text_again as e131  # noqa: E402
import exp0132_s2_closed_book_again as e132  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0133"
SEED = 20261218


def fit(w: np.ndarray, x: np.ndarray, y: np.ndarray, col: int) -> np.ndarray:
    """Least squares under each row of weights; one coefficient."""
    a = np.einsum("de,ei,ej->dij", w, x, x) + 1e-9 * np.eye(x.shape[1])
    return np.linalg.solve(a, np.einsum("de,ei,e->di", w, x, y)[..., None])[:, col, 0]


def score(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    key = e26.load(e132.OUT / "key.jsonl")
    y = np.array([k["labels"]["revenue"] for k in key])
    on = lambda p: np.where(y, p, 1 - p)  # noqa: E731
    r130 = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / e130.RUN) if r["canary_ok"]}
    r132 = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / e132.RUN) if r["canary_ok"]}
    n = {k["i"]: k["n"] for k in e26.load(e130.OUT / "key.jsonl")}
    ro = {"open": on(e131.again(key)["revenue"]), **{a: on(np.array([e129.prob_in(r130[f"t{n[k['i']]:03d}-{a}"], "revenue") for k in key])) for a in e130.ARMS}}
    code = on(e129.references(key)[1]["revenue"])
    step = np.log(np.array([abs(k["g_next"] - k["g"]) * 100 for k in key]))  # points of growth, at least 2 by the dead band
    said = [e24.parse(r132[f"g{k['i']:03d}"])["growth"] for k in key]
    hit = np.array([s is not None and abs(s - 100 * k["g_next"]) <= 1 for s, k in zip(said, key)], dtype=float)
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    old = bt.grp["old"]
    has = ~np.isnan(code)
    z = np.where(has, code, np.nanmean(code))
    out: dict = {"median_change_in_points": {g: round(float(np.exp(np.median(step[m]))), 2) for g, m in bt.grp.items()}, "recalled_within_1_point": {g: f"{int(hit[m].sum())} of {int(m.sum())}" for g, m in bt.grp.items()}}
    one = np.ones(len(key))
    for a, v in ro.items():
        ok = ~np.isnan(v)
        o = ok & old
        r = out[a] = {"gap": e129.ci(fit(bt.w[:, ok], np.c_[one, old][ok].astype(float), v[ok], 1)),
                      "gap_at_equal_ease": e129.ci(fit(bt.w[:, ok], np.c_[one, old, step, z, ~has][ok].astype(float), v[ok], 1)),
                      "recall_within_old": e129.ci(fit(bt.w[:, o], np.c_[one, hit, step, z, ~has][o].astype(float), v[o], 1)),
                      "readout_old": {"recalled": round(float(v[o & (hit == 1)].mean()), 3), "not": round(float(v[o & (hit == 0)].mean()), 3)}}
        g, m = r["gap_at_equal_ease"]["ci90"], r["recall_within_old"]["ci90"]
        r["verdict"] = "memory" if g[0] > 0 and m[0] > 0 else "ease" if g[0] <= 0 <= g[1] and m[0] <= 0 <= m[1] else "undecided"
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["score"])
    score(ap.parse_args())
