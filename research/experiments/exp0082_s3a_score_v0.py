"""EXP-0082: scoring v0 for sub-study S3 (step S3-a.3). The measures of the design's section 7.

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 7. An engineering step
with no hypothesis: no model, no network. It holds the functions every S3 experiment scores
with, a self-test against hand-worked and simulated cases, and the sizing simulation of section
7.8 as a script (it replaces the ad hoc simulation of 2026-11-27).

  reply      ``parse_probability``: the last line "PROBABILITY: 0.1234" of a reply, or None.
             Fractions and percentages are not accepted. An unparsable reply is scored 0.5 and
             counted (fixed here, before any reply exists).
  loss       excess Brier loss (p - q)^2 and excess log loss KL(q || p) against the known
             posterior q, with p clipped to [0.001, 0.999]; signed error in log-odds.
  parts      noise (variance of repeated samples within an item), miscalibration and lost
             information (by an isotonic map of the posterior on the mean forecast, fitted on
             development items); the product of two samples' errors estimates the part of the
             loss that is not noise.
  weights    the response function: the model's log-odds regressed on the prior's log-odds,
             the true log-likelihood ratio, the redundant mass and the uninformative votes.
  outcomes   calibration slope and intercept on realised outcomes.
  movement   belief movement against uncertainty reduction for a stream of probabilities.
  intervals  a bootstrap of paired differences, clustered on the item.

    conda run --no-capture-output -n nlab python research/experiments/exp0082_s3a_score_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0082_s3a_score_v0.py sizing
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0080_s3a_env_v0 as env  # noqa: E402

OUT = env.DRIVE / "s3" / "exp0082"
EPS = 0.001          # clip of a forecast before the log score and before log-odds
UNPARSED = 0.5       # the score given to a reply with no probability line
CEILING = (0.10, 0.30)  # mean and 95th percentile of absolute log-odds error (design, S3-a)
Z80 = 1.959964 + 0.841621
ANSWER = re.compile(r"^\s*PROBABILITY:\s*(0(?:\.\d+)?|1(?:\.0+)?|\.\d+)\s*$", re.IGNORECASE)


# ---------------------------------------------------------------- replies and losses

def parse_probability(reply: str) -> float | None:
    """The probability on the last line of the form "PROBABILITY: 0.1234", or None."""
    for line in reversed(reply.strip().splitlines()):
        m = ANSWER.match(line)
        if m:
            return float(m.group(1))
    return None


def clip(p):
    return np.clip(np.asarray(p, dtype=float), EPS, 1 - EPS)


def logit(p):
    p = clip(p)
    return np.log(p / (1 - p))


def excess_brier(p, q):
    return (np.asarray(p, dtype=float) - np.asarray(q, dtype=float)) ** 2


def excess_log(p, q):
    p, q = clip(p), np.asarray(q, dtype=float)
    return q * np.log(q / p) + (1 - q) * np.log((1 - q) / (1 - p))


def logodds_error(p, q):
    return logit(p) - np.log(np.asarray(q, dtype=float) / (1 - np.asarray(q, dtype=float)))


def at_ceiling(p, q) -> bool:
    e = np.abs(logodds_error(p, q))
    return bool(e.mean() < CEILING[0] and np.quantile(e, 0.95) < CEILING[1])


# ---------------------------------------------------------------- isotonic map, parts of the loss

def pava(x, y) -> tuple[np.ndarray, np.ndarray]:
    """Isotonic regression of y on x (pool adjacent violators): sorted x and fitted values."""
    order = np.argsort(x, kind="stable")
    xs, ys = np.asarray(x, dtype=float)[order], np.asarray(y, dtype=float)[order]
    level, weight, start = [], [], []
    for i, v in enumerate(ys):
        level.append(v); weight.append(1.0); start.append(i)
        while len(level) > 1 and level[-2] > level[-1]:
            w = weight[-2] + weight[-1]
            level[-2] = (level[-2] * weight[-2] + level[-1] * weight[-1]) / w
            weight[-2] = w
            level.pop(); weight.pop(); start.pop()
    fit = np.empty(len(ys))
    for j, s in enumerate(start):
        fit[s:(start[j + 1] if j + 1 < len(start) else len(ys))] = level[j]
    return xs, fit


def step(xs: np.ndarray, fit: np.ndarray, x) -> np.ndarray:
    """The fitted map at new points (constant beyond the ends, linear between knots)."""
    return np.interp(np.asarray(x, dtype=float), xs, fit)


def parts(samples, q, fit_on=None) -> dict:
    """Noise, miscalibration and lost information of forecasts against the posterior q.

    samples: items by repeats. fit_on: (mean forecasts, posteriors) of development items for
    the isotonic map; without it the map is fitted on these items (in sample)."""
    s, q = np.asarray(samples, dtype=float), np.asarray(q, dtype=float)
    k = s.shape[1]
    m = s.mean(1)
    noise = float(s.var(1, ddof=1).mean()) if k > 1 else float("nan")
    xs, fit = pava(*(fit_on if fit_on is not None else (m, q)))
    c = step(xs, fit, m)
    out = {"single_sample_excess": float(((s - q[:, None]) ** 2).mean()), "mean_forecast_excess": float(((m - q) ** 2).mean()),
           "noise": noise, "miscalibration": float(((m - c) ** 2).mean()), "lost_information": float(((c - q) ** 2).mean())}
    if k > 1:  # the loss that is not noise, from products of two different samples' errors
        e = s - q[:, None]
        cross = (e.sum(1) ** 2 - (e ** 2).sum(1)) / (k * (k - 1))
        out["not_noise"] = float(cross.mean())
    return out


# ---------------------------------------------------------------- weights on evidence

TERMS = ("prior_logit", "llr_true", "redundant", "votes_uninformative")


def response_function(p, items: list[dict], boot: int = 2000, seed: int = 0) -> dict:
    """Ordinary least squares of the model's log-odds on the terms of the true log-odds, with
    intervals from a bootstrap over items. p: one forecast per item (the mean of its samples)."""
    y = logit(p)
    x = np.column_stack([np.ones(len(items))] + [[it["terms"][t] for it in items] for t in TERMS])
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    rng = np.random.default_rng(seed)
    draws = np.empty((boot, x.shape[1]))
    for b in range(boot):
        i = rng.integers(len(items), size=len(items))
        draws[b] = np.linalg.lstsq(x[i], y[i], rcond=None)[0]
    lo, hi = np.quantile(draws, [0.025, 0.975], axis=0)
    return {name: {"estimate": float(beta[j]), "low": float(lo[j]), "high": float(hi[j])}
            for j, name in enumerate(("intercept",) + TERMS)}


# ---------------------------------------------------------------- realised outcomes

def calibration(p, y, iters: int = 50) -> dict:
    """Slope of the outcome's log-odds on the forecast's log-odds, and the intercept with the
    slope held at 1 (targets 1 and 0)."""
    x, y = logit(p), np.asarray(y, dtype=float)
    a = b = 0.0
    b = 1.0
    for _ in range(iters):  # Newton steps for (a, b)
        mu = 1 / (1 + np.exp(-(a + b * x)))
        w = mu * (1 - mu)
        g = np.array([np.sum(y - mu), np.sum((y - mu) * x)])
        h = np.array([[w.sum(), (w * x).sum()], [(w * x).sum(), (w * x * x).sum()]])
        da, db = np.linalg.solve(h, g)
        a, b = a + da, b + db
    c = 0.0
    for _ in range(iters):  # intercept alone, slope fixed at 1
        mu = 1 / (1 + np.exp(-(c + x)))
        c += np.sum(y - mu) / np.sum(mu * (1 - mu))
    return {"slope": float(b), "intercept_at_slope_1": float(c)}


def movement(streams: list[list[float]]) -> dict:
    """Belief movement against uncertainty reduction, pooled over one-step observations."""
    m, r = [], []
    for s in streams:
        s = np.asarray(s, dtype=float)
        m.extend((s[1:] - s[:-1]) ** 2)
        r.extend(s[:-1] * (1 - s[:-1]) - s[1:] * (1 - s[1:]))
    m, r = np.asarray(m), np.asarray(r)
    d = m - r
    return {"steps": len(m), "total_movement": float(m.sum()), "excess": float(d.mean()),
            "ratio": float(m.mean() / r.mean()), "z": float(math.sqrt(len(d)) * d.mean() / d.std(ddof=1))}


def paired_interval(d, clusters, boot: int = 10000, seed: int = 0, level: float = 0.95) -> dict:
    """Mean of paired differences with a bootstrap interval that resamples whole clusters."""
    d, clusters = np.asarray(d, dtype=float), np.asarray(clusters)
    ids = np.unique(clusters)
    sums = np.array([d[clusters == c].sum() for c in ids])
    counts = np.array([(clusters == c).sum() for c in ids])
    rng = np.random.default_rng(seed)
    i = rng.integers(len(ids), size=(boot, len(ids)))
    means = sums[i].sum(1) / counts[i].sum(1)
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return {"mean": float(d.mean()), "low": float(lo), "high": float(hi), "clusters": int(len(ids))}


def items_needed(d) -> float:
    """Items for 80% power at 5% two-sided to detect the mean of the paired differences d."""
    d = np.asarray(d, dtype=float)
    return float((Z80 * d.std(ddof=1) / d.mean()) ** 2) if d.mean() else float("inf")


# ---------------------------------------------------------------- a simulated forecaster

def simulated(items: list[dict], rng, k: int, b0: float, b1: float, g: float, tau: float, sigma: float, shift=None):
    """Forecasts of a forecaster that distorts the posterior on the log-odds scale: weight b0 on
    the prior, b1 on the true evidence, g on the redundant mass, an item effect and sampling noise."""
    t = {name: np.array([it["terms"][name] for it in items]) for name in TERMS}
    shift = rng.normal(0, tau, len(items)) if shift is None else shift
    lp = b0 * t["prior_logit"] + b1 * t["llr_true"] + g * t["redundant"] + shift
    return 1 / (1 + np.exp(-(lp[:, None] + rng.normal(0, sigma, (len(items), k))))), shift


# ---------------------------------------------------------------- self-test and sizing

def selftest(a: argparse.Namespace) -> None:
    rng = np.random.default_rng(20261129)
    ok = True

    def test(name: str, cond: bool, detail="") -> None:
        nonlocal ok
        ok &= bool(cond)
        print(f"[selftest] {'PASS' if cond else 'FAIL'} {name} {detail}")

    # replies
    cases = {"PROBABILITY: 0.4139": 0.4139, "text\nProbability: .25\nITEM AB12": 0.25, "PROBABILITY: 3/4": None,
             "PROBABILITY: 41%": None, "about 0.4": None, "PROBABILITY: 0.2\nPROBABILITY: 0.3": 0.3, "PROBABILITY: 1.0": 1.0}
    test("parse_probability", all(parse_probability(k) == v for k, v in cases.items()))
    # hand-worked losses: p 0.7 against q 0.6
    kl = 0.6 * math.log(0.6 / 0.7) + 0.4 * math.log(0.4 / 0.3)
    test("excess losses", abs(float(excess_brier(0.7, 0.6)) - 0.01) < 1e-12 and abs(float(excess_log(0.7, 0.6)) - kl) < 1e-12, f"KL {kl:.5f}")
    test("clip", float(excess_log(0.0, 0.5)) == float(excess_log(EPS, 0.5)))
    # isotonic regression by hand
    _, fit = pava([1, 2, 3, 4], [0.1, 0.3, 0.2, 0.4])
    test("pava", np.allclose(fit, [0.1, 0.25, 0.25, 0.4]), str(fit.round(3)))
    # the parts add up, and the cross product removes the noise
    items = env.draw_set("check", 7, 60)
    q = np.array([it["posterior"] for it in items])
    s, _ = simulated(items, rng, 4, 0.7, 0.8, 0.5, 0.30, 0.35)
    pt = parts(s, q)
    gap = abs(pt["noise"] + pt["miscalibration"] + pt["lost_information"] - pt["single_sample_excess"])
    test("parts add up (in-sample map)", gap < 0.004, f"gap {gap:.4f}")
    test("cross product is the loss without noise", abs(pt["not_noise"] - (pt["single_sample_excess"] - pt["noise"])) < 1e-9)
    # the response function recovers planted weights
    rf = response_function(s.mean(1), items, boot=300)
    est = {k: round(v["estimate"], 2) for k, v in rf.items()}
    test("response function", abs(est["prior_logit"] - 0.7) < 0.05 and abs(est["llr_true"] - 0.8) < 0.05 and abs(est["redundant"] - 0.5) < 0.05, str(est))
    # calibration slope: outcomes drawn from forecasts made twice as extreme
    p = rng.uniform(0.05, 0.95, 40000)
    y = rng.random(40000) < 1 / (1 + np.exp(-2 * logit(p)))
    cal = calibration(p, y)
    test("calibration slope", abs(cal["slope"] - 2) < 0.08 and abs(cal["intercept_at_slope_1"]) < 0.05, str({k: round(v, 3) for k, v in cal.items()}))
    # belief movement: a Bayesian's streams have ratio 1; reporting noise raises it
    streams, noisy = [], []
    for _ in range(3000):
        truth = rng.random() < 0.3
        lo = math.log(0.3 / 0.7)
        path = [0.3]
        for _ in range(6):
            yes = rng.random() < (0.7 if truth else 0.4)
            lo += math.log(0.7 / 0.4) if yes else math.log(0.3 / 0.6)
            path.append(1 / (1 + math.exp(-lo)))
        streams.append(path)
        noisy.append(list(np.clip(np.array(path) + rng.normal(0, 0.05, 7), 0.01, 0.99)))
    mv, mn = movement(streams), movement(noisy)
    test("belief movement", abs(mv["ratio"] - 1) < 0.05 and mn["ratio"] > 1.1, f"Bayesian {mv['ratio']:.3f}, with reporting noise {mn['ratio']:.3f}")
    # ceiling rule and the clustered interval
    test("ceiling rule", at_ceiling(q, q) and not at_ceiling(s[:, 0], q))
    d = excess_brier(s[:, 0], q) - excess_brier(q, q)
    ci = paired_interval(d, np.arange(len(d)), boot=2000)
    test("paired interval", ci["low"] < ci["mean"] < ci["high"] and ci["low"] > 0, str({k: round(v, 4) for k, v in ci.items()}))
    print(f"[selftest] {'ALL PASS' if ok else 'FAILED'}")
    sys.exit(0 if ok else 1)


def sizing(a: argparse.Namespace) -> None:
    """Items needed for a paired contrast, scored against the posterior and against outcomes."""
    env.need_drive()
    rng = np.random.default_rng(a.seed)
    items = env.draw_set("check", a.seed, a.reps)
    q = np.array([it["posterior"] for it in items])
    y = np.array([it["gold"]["outcome"] for it in items], dtype=float)
    base = dict(b0=0.7, b1=0.8, g=0.5, tau=0.30, sigma=0.35)
    arms = {"every distortion halved": dict(b0=0.85, b1=0.9, g=0.25, tau=0.30, sigma=0.35),
            "double counting 0.5 to 0.4": dict(b0=0.7, b1=0.8, g=0.4, tau=0.30, sigma=0.35),
            "sampling noise halved": dict(b0=0.7, b1=0.8, g=0.5, tau=0.30, sigma=0.175)}
    near = dict(b0=0.95, b1=0.95, g=0.15, tau=0.10, sigma=0.12)
    rows = {}
    for k in (1, 2):
        pa, shift = simulated(items, rng, k, **base)
        for name, arm in arms.items():
            pb, _ = simulated(items, rng, k, shift=shift, **arm)
            ma, mb = pa.mean(1), pb.mean(1)
            rows[f"{name}, {k} sample(s)"] = {
                "baseline_excess": float(excess_brier(ma, q).mean()), "difference": float((excess_brier(ma, q) - excess_brier(mb, q)).mean()),
                "items_posterior": items_needed(excess_brier(ma, q) - excess_brier(mb, q)), "items_outcome": items_needed((ma - y) ** 2 - (mb - y) ** 2)}
        pa, shift = simulated(items, rng, k, **near)
        pb, _ = simulated(items, rng, k, shift=shift, **{**near, "g": 0.05})
        ma, mb = pa.mean(1), pb.mean(1)
        rows[f"near the ceiling, {k} sample(s)"] = {
            "baseline_excess": float(excess_brier(ma, q).mean()), "difference": float((excess_brier(ma, q) - excess_brier(mb, q)).mean()),
            "items_posterior": items_needed(excess_brier(ma, q) - excess_brier(mb, q)), "items_outcome": items_needed((ma - y) ** 2 - (mb - y) ** 2)}
    prior_only = float(excess_brier([it["world"]["prior"] for it in items], q).mean())
    print(f"[sizing] {len(items)} worlds of EXP-0080 (split check, draw {a.seed}); prior-only excess Brier {prior_only:.4f}; irreducible {float((q * (1 - q)).mean()):.4f}")
    for name, r in rows.items():
        print(f"  {name:38s} baseline {r['baseline_excess']:.4f}  difference {r['difference']:.4f}  items: posterior {r['items_posterior']:7.0f}  outcome {r['items_outcome']:7.0f}"
              f"  ratio {r['items_outcome'] / r['items_posterior']:.1f}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sizing.json").write_text(json.dumps({"seed": a.seed, "reps": a.reps, "items": len(items), "prior_only_excess": prior_only, "rows": rows}, indent=1), encoding="utf-8")
    print(f"[sizing] written to {OUT / 'sizing.json'}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest").set_defaults(fn=selftest)
    s = sub.add_parser("sizing")
    s.add_argument("--seed", type=int, default=20261129)
    s.add_argument("--reps", type=int, default=400)
    s.set_defaults(fn=sizing)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
