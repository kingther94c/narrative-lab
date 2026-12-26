"""EXP-0141: do lessons that code draws from raw replay carry to clean episodes? S2, no model call

Registry: research/registry/experiment_registry.md, EXP-0141. The PM does not learn from replayed history (EXP-0136, 0137,
0140). Here code does the learning: a calibration map, and a stack with the code baseline, are fitted on the PM's stored
forecasts for OLD releases and applied to its stored forecasts for CLEAN ones. Two sets of stored replies:

- M: EXP-0138 (2026-12-22), open text, two samples; 169 old and 114 clean episodes of the same 111 companies;
- S: EXP-0036 (2026-11-22), arm A1, one sample; 60 old and 197 clean episodes.

    conda run --no-capture-output -n nlab python research/experiments/exp0141_s2_code_lessons.py score
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0034_s2a_base_effect as e34  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0138_s2_matched_yardstick as e138  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0141"
SEED = 20261226
DRAWS = 10_000
CLIP = 0.02
EARN = e36.LABELS[1:]


def logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, CLIP, 1 - CLIP)
    return np.log(p / (1 - p))


def sig(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def rows_m(code: dict) -> list[dict]:
    """One row per episode and label of EXP-0138's open-text arm: the mean of the two samples."""
    key = e26.load(e138.OUT / "key.jsonl")
    b = e138.got(e138.RUN_B)
    samples: dict = collections.defaultdict(list)
    for it in e26.load(e138.OUT / "items_b.jsonl"):
        arm, n = it["id"].split("-")[1][0], int(it["id"].split("-")[1][1:])
        if arm == "c" and it["id"] in b:
            samples[n].append(b[it["id"]])
    out = []
    for k in key:
        for lab in e36.LABELS:
            ps = [p for p in (e129.prob_in(t, lab) for t in samples.get(k["n"], [])) if not np.isnan(p)]
            if ps and k["labels"][lab] is not None:
                out.append({"cik": k["cik"], "group": k["group"], "lab": lab, "p": float(np.mean(ps)), "y": float(k["labels"][lab]),
                            "code": code[lab].get((k["cik"], k["quarter_end"])), "e36": k["e36"]})
    return out


def rows_s(code: dict) -> list[dict]:
    """One row per episode and label of EXP-0036's A1 arm."""
    got = e36.replies()
    out = []
    for k in e26.load(e36.OUT / "key.jsonl"):
        for lab in e36.LABELS:
            p = e129.prob_in(got.get(f"c{k['i']:03d}", ""), lab)
            if not np.isnan(p) and k["labels"][lab] is not None:
                out.append({"cik": k["cik"], "group": k["group"], "lab": lab, "p": p, "y": float(k["labels"][lab]),
                            "code": code[lab].get((k["cik"], k["quarter_end"])), "e36": k["i"]})
    return out


def fit_map(rs: list[dict], stack: bool = False) -> np.ndarray:
    X = [[1.0, float(logit(np.array(r["p"])))] + ([float(logit(np.array(r["code"])))] if stack else []) for r in rs]
    return e34.fit(np.array(X), np.array([r["y"] for r in rs]))


def apply(w: np.ndarray, r: dict) -> float:
    x = [1.0, float(logit(np.array(r["p"])))] + ([float(logit(np.array(r["code"])))] if len(w) == 3 else [])
    return float(sig(np.array(x) @ w))


def cluster_ci(ciks: list[str], d: np.ndarray, rng: np.random.Generator) -> dict:
    """Mean of d over rows and its 90% interval, companies resampled (sum over sum)."""
    names = sorted(set(ciks))
    ix = {c: j for j, c in enumerate(names)}
    s, n = np.zeros(len(names)), np.zeros(len(names))
    for c, v in zip(ciks, d):
        s[ix[c]] += v
        n[ix[c]] += 1
    draw = rng.integers(0, len(names), size=(DRAWS, len(names)))
    m = s[draw].sum(1) / n[draw].sum(1)
    return {"est": round(float(d.mean()), 5), "ci90": [round(float(np.quantile(m, 0.05)), 5), round(float(np.quantile(m, 0.95)), 5)],
            "rows": int(len(d)), "companies": len(names)}


def verdict(c: dict, good: str) -> str:
    return good if c["ci90"][1] < 0 else "hurts" if c["ci90"][0] > 0 else "no gain shown"


def acc(p: np.ndarray, y: np.ndarray) -> float | None:
    m = p != 0.5
    return round(float(((p[m] > 0.5) == (y[m] > 0.5)).mean()), 4) if m.any() else None


def read(rows: list[dict], rng: np.random.Generator, maps_from: dict | None = None) -> dict:
    """Fit on the set's old rows (or take maps_from), apply to its clean rows; Brier differences on clean rows."""
    out: dict = {}
    scored: dict = collections.defaultdict(list)
    for lab in e36.LABELS:
        old = [r for r in rows if r["lab"] == lab and r["group"] == "old"]
        clean = [r for r in rows if r["lab"] == lab and r["group"] == "clean"]
        w_old = np.array(maps_from[lab]["map_old"]) if maps_from else fit_map(old)
        y = np.array([r["y"] for r in clean])
        raw = np.array([r["p"] for r in clean])
        m_old = np.array([apply(w_old, r) for r in clean])
        # the reference: a map fitted on the clean episodes of the other companies
        m_cv = np.array([apply(fit_map([q for q in clean if q["cik"] != r["cik"]]), r) for r in clean])
        ciks = [r["cik"] for r in clean]
        o: dict = {"rows_old": len(old), "rows_clean": len(clean),
                   "map_old": [round(float(v), 4) for v in w_old], "map_clean_all": [round(float(v), 4) for v in fit_map(clean)],
                   "brier": {"raw": round(float(((raw - y) ** 2).mean()), 5), "old_map": round(float(((m_old - y) ** 2).mean()), 5),
                             "cv_map": round(float(((m_cv - y) ** 2).mean()), 5)},
                   "accuracy": {"raw": acc(raw, y), "old_map": acc(m_old, y), "cv_map": acc(m_cv, y)},
                   "mean_p_clean": round(float(raw.mean()), 4), "share_yes_clean": round(float(y.mean()), 4),
                   "mean_p_old": round(float(np.mean([r["p"] for r in old])), 4) if old else None,
                   "share_yes_old": round(float(np.mean([r["y"] for r in old])), 4) if old else None,
                   "old_map_minus_raw": cluster_ci(ciks, (m_old - y) ** 2 - (raw - y) ** 2, rng),
                   "cv_map_minus_raw": cluster_ci(ciks, (m_cv - y) ** 2 - (raw - y) ** 2, rng),
                   "old_map_minus_cv_map": cluster_ci(ciks, (m_old - y) ** 2 - (m_cv - y) ** 2, rng)}
        o["old_map_minus_raw"]["verdict"] = verdict(o["old_map_minus_raw"], "carries")
        for name, v in (("raw", raw), ("old_map", m_old), ("cv_map", m_cv)):
            scored[name] += [(c, lab, (a - b) ** 2) for c, a, b in zip(ciks, v, y)]
        if not maps_from:  # the stack with the code baseline, on rows that have one
            so, sc = [r for r in old if r["code"] is not None], [r for r in clean if r["code"] is not None]
            if len(so) >= 20 and sc:
                w2, w1 = fit_map(so, stack=True), fit_map(so)
                ys = np.array([r["y"] for r in sc])
                st, mp = np.array([apply(w2, r) for r in sc]), np.array([apply(w1, r) for r in sc])
                o["stack"] = {"rows_old": len(so), "rows_clean": len(sc), "weights": [round(float(v), 4) for v in w2],
                              "brier": {"old_map": round(float(((mp - ys) ** 2).mean()), 5), "old_stack": round(float(((st - ys) ** 2).mean()), 5)},
                              "accuracy": {"old_map": acc(mp, ys), "old_stack": acc(st, ys)},
                              "old_stack_minus_old_map": cluster_ci([r["cik"] for r in sc], (st - ys) ** 2 - (mp - ys) ** 2, rng)}
                o["stack"]["old_stack_minus_old_map"]["verdict"] = verdict(o["stack"]["old_stack_minus_old_map"], "code adds")
                scored["stack"] += [(r["cik"], lab, (a - b) ** 2) for r, a, b in zip(sc, st, ys)]
                scored["stack_ref"] += [(r["cik"], lab, (a - b) ** 2) for r, a, b in zip(sc, mp, ys)]
        out[lab] = o
    pooled: dict = {}
    for a, b, good in (("old_map", "raw", "carries"), ("cv_map", "raw", "carries"), ("old_map", "cv_map", "carries"), ("stack", "stack_ref", "code adds")):
        if a not in scored:
            continue
        xa = [t for t in scored[a] if t[1] in EARN]
        xb = [t for t in scored[b] if t[1] in EARN]
        c = cluster_ci([t[0] for t in xa], np.array([t[2] for t in xa]) - np.array([t[2] for t in xb]), rng)
        c["verdict"] = verdict(c, good)
        pooled[f"{a}_minus_{b}"] = c
    out["earnings_side_pooled"] = pooled
    return out


def score(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    _, eps = e36.pool()
    code = e36.baselines(eps)
    m, s = rows_m(code), rows_s(code)
    out = {"M_exp0138_open_text": read(m, rng), "S_exp0036_A1": read(s, rng)}
    # a lesson learnt on one day, used on another: M's old-fitted maps on S's clean forecasts
    out["cross_day_M_maps_on_S_clean"] = read(s, rng, maps_from=out["M_exp0138_open_text"])
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("score").set_defaults(fn=score)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
