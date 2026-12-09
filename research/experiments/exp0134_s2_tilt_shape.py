"""EXP-0134: is the old episodes' tilt towards the truth a constant shift? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0134. No model call. Revenue-growth readouts of EXP-0131's open
text and EXP-0130's three arms on 60 old and 60 clean episodes, averaged per episode on the log-odds scale. A constant
shift could be subtracted; a tilt that acts on some episodes and not others could not.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0134_s2_tilt_shape.py power     # clean episodes only, before the old ones are looked at
    $P/exp0134_s2_tilt_shape.py score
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
import exp0129_s2_lineup as e129  # noqa: E402
import exp0130_s2_time_by_leak as e130  # noqa: E402
import exp0131_s2_open_text_again as e131  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0134"
SEED = 20261219
CLIP = 0.02  # probabilities are whole percentages; 0 and 100 would be infinite log-odds
GAP = 0.10  # the gap of readouts that the power worlds are built to reproduce
RECALLED = 0.95  # the readout of an episode the mixture world says is remembered


def lg(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, CLIP, 1 - CLIP)
    return np.log(p / (1 - p))


def per_episode() -> tuple[list[dict], np.ndarray]:
    """Mean log-odds of the readout per episode over the four arms answered."""
    key = e26.load(e131.KEY)
    y = np.array([k["labels"]["revenue"] for k in key])
    on = lambda p: np.where(y, p, 1 - p)  # noqa: E731
    r130 = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / e130.RUN) if r["canary_ok"]}
    n = {k["i"]: k["n"] for k in e26.load(e130.OUT / "key.jsonl")}
    arms = [on(e131.again(key)["revenue"])] + [on(np.array([e129.prob_in(r130[f"t{n[k['i']]:03d}-{a}"], "revenue") for k in key])) for a in e130.ARMS]
    return key, np.nanmean(lg(np.vstack(arms)), axis=0)


def stats(o: np.ndarray, c: np.ndarray, wo: np.ndarray, wc: np.ndarray) -> np.ndarray:
    """Rows of draws: shift, change of the interquartile spread, wrong calls on old beyond those the shift predicts.

    o, c: values; wo, wc: integer weights per draw (draws x episodes)."""
    out = np.empty((len(wo), 3))
    for d in range(len(wo)):
        a, b = np.repeat(o, wo[d].astype(int)), np.repeat(c, wc[d].astype(int))
        s = a.mean() - b.mean()
        qa, qb = np.quantile(a, (0.25, 0.75)), np.quantile(b, (0.25, 0.75))
        out[d] = s, (qa[1] - qa[0]) - (qb[1] - qb[0]), (a < 0).mean() - (b + s < 0).mean()
    return out


def verdict(draws: np.ndarray) -> str:
    """Not constant if the spread change or the wrong-call excess has a 95% interval that leaves out 0."""
    lo, hi = np.quantile(draws[1:, 1:], (0.025, 0.975), axis=0)
    return "not constant" if ((lo > 0) | (hi < 0)).any() else "constant shift"


def power(_: argparse.Namespace) -> None:
    """Made-up worlds from the clean episodes alone: 60 clean and 60 old drawn apart, smoothed bootstrap."""
    OUT.mkdir(parents=True, exist_ok=True)
    key, m = per_episode()
    c = m[np.array([k["group"] == "clean" for k in key])]
    rng = np.random.default_rng(SEED)
    bw = 1.06 * c.std() * len(c) ** -0.2
    p = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
    base = p(c).mean()
    grid = np.linspace(0, 3, 3001)
    shift = grid[np.argmin(np.abs([p(c + s).mean() - base - GAP for s in grid]))]
    scale = 1 + grid[np.argmin(np.abs([p(c * (1 + s)).mean() - base - GAP for s in grid]))]
    share = GAP / (RECALLED - base)
    worlds = {"constant shift": lambda x, r: x + shift,
              f"a share of {share:.2f} remembered at {RECALLED}": lambda x, r: np.where(r.random(len(x)) < share, lg(np.array(RECALLED)), x),
              f"log-odds stretched by {scale:.2f}": lambda x, r: x * scale}
    res = {"clean_episodes": int(len(c)), "clean_mean_readout": round(float(base), 3), "shift_in_log_odds": round(float(shift), 3), "worlds": {}}
    for name, f in worlds.items():
        hits = 0
        for _ in range(300):
            cc = rng.choice(c, 60) + rng.normal(0, bw, 60)
            oo = f(rng.choice(c, 60) + rng.normal(0, bw, 60), rng)
            w = np.vstack([np.ones((1, 120)), rng.multinomial(60, [1 / 60] * 60, size=(1000, 2)).reshape(1000, 120)])
            hits += verdict(stats(oo, cc, w[:, :60], w[:, 60:])) == "not constant"
        res["worlds"][name] = round(hits / 300, 3)
    (OUT / "power.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


def score(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    key, m = per_episode()
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    o, c = bt.grp["old"], bt.grp["clean"]
    d = stats(m[o], m[c], bt.w[:, o], bt.w[:, c])
    names = ("shift_in_log_odds", "spread_change", "wrong_calls_beyond_shift")
    out = {n: {"est": round(float(d[0, j]), 4), "ci95": [round(float(x), 4) for x in np.quantile(d[1:, j], (0.025, 0.975))]} for j, n in enumerate(names)}
    q = (0.1, 0.25, 0.5, 0.75, 0.9)
    out["quantiles_of_readout"] = {"at": q, "old": [round(float(x), 3) for x in 1 / (1 + np.exp(-np.quantile(m[o], q)))],
                                   "clean": [round(float(x), 3) for x in 1 / (1 + np.exp(-np.quantile(m[c], q)))]}
    out["wrong_calls"] = {"old": round(float((m[o] < 0).mean()), 3), "clean": round(float((m[c] < 0).mean()), 3),
                          "clean_shifted": round(float((m[c] + d[0, 0] < 0).mean()), 3)}
    out["verdict"] = verdict(d)
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["power", "score"])
    a = ap.parse_args()
    {"power": power, "score": score}[a.cmd](a)


if __name__ == "__main__":
    main()
