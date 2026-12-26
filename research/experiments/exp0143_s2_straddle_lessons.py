"""EXP-0143: a calibration lesson learnt on quarters the model cannot remember, judged on the clean quarter. S2, no model call

Registry: research/registry/experiment_registry.md, EXP-0143. EXP-0141 fitted a calibration map on forecasts for old releases,
whose outcomes the PM remembers. EXP-0142's run holds forecasts whose outcomes it cannot remember: Opus 5.5 on W1 (releases of
April to June 2026, outcome filed after its cutoff) and Opus 4.8 on W0 and W1 (February to June 2026). Maps are fitted there
and applied to the same model's forecasts on W2 (EXP-0036's 197 clean episodes) from the same run; and Opus 4.8's map is tried
on Opus 5.5's forecasts.

    conda run --no-capture-output -n nlab python research/experiments/exp0143_s2_straddle_lessons.py score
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
import exp0034_s2a_base_effect as e34  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0141_s2_code_lessons as e141  # noqa: E402
import exp0142_s2_vintage_ground as e142  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0143"
SEED = 20261228
EARN = e36.LABELS[1:]
# lesson: (the model whose forecasts teach, the windows they come from, the model whose W2 forecasts are mapped)
LESSONS = {"pm_W1": ("5.5", ("W1",), "5.5"), "pm_W0W1": ("5.5", ("W0", "W1"), "5.5"), "pm_W0": ("5.5", ("W0",), "5.5"),
           "older_W0W1": ("4.8", ("W0", "W1"), "4.8"), "older_on_pm": ("4.8", ("W0", "W1"), "5.5")}


def rows() -> dict:
    """(model, window) -> rows of cik, label, probability, outcome, from EXP-0142's run."""
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    win = e26.load(e142.OUT / "windows.jsonl")
    items = e26.load(e142.OUT / "items.jsonl")
    new = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / e142.RUN) if r["canary_ok"]}
    if any(it["id"] not in new for it in items):
        sys.exit(f"{sum(it['id'] not in new for it in items)} of {len(items)} calls of {e142.RUN} unanswered: no score before all are")
    new = {i.split("-")[1]: t for i, t in new.items()}
    out: dict = {}
    for model, tag2, tagw in (("5.5", "p", "u"), ("4.8", "c", "v")):
        for w in ("W0", "W1", "W2"):
            rs = []
            for x in (clean if w == "W2" else [x for x in win if x["window"] == w]):
                t = new.get(f"{tag2}{x['i']:03d}" if w == "W2" else f"{tagw}{x['w']:03d}", "")
                for lab in e36.LABELS:
                    p = e129.prob_in(t, lab)
                    if not np.isnan(p) and x["labels"][lab] is not None:
                        rs.append({"cik": x["cik"], "lab": lab, "p": p, "y": float(x["labels"][lab])})
            out[(model, w)] = rs
    return out


def slope_only(rs: list[dict]) -> np.ndarray:
    """A map with no intercept: the outcome on the logit of the probability alone."""
    x = np.array([[float(e141.logit(np.array(r["p"])))] for r in rs])
    b = e34.fit(x, np.array([r["y"] for r in rs]))
    return np.array([0.0, float(b[0])])


def score(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    data = rows()
    out: dict = {}
    for name, (teacher, wins, pupil) in LESSONS.items():
        o: dict = {}
        pooled: dict = {k: [] for k in ("map", "slope", "cv")}
        for lab in e36.LABELS:
            tr = [r for w in wins for r in data[(teacher, w)] if r["lab"] == lab]
            te = [r for r in data[(pupil, "W2")] if r["lab"] == lab]
            y, raw, ciks = np.array([r["y"] for r in te]), np.array([r["p"] for r in te]), [r["cik"] for r in te]
            w2, w1 = e141.fit_map(tr), slope_only(tr)
            m2, m1 = np.array([e141.apply(w2, r) for r in te]), np.array([e141.apply(w1, r) for r in te])
            cv = np.array([e141.apply(e141.fit_map([q for q in te if q["cik"] != r["cik"]]), r) for r in te])
            d = {"map": (m2 - y) ** 2 - (raw - y) ** 2, "slope": (m1 - y) ** 2 - (raw - y) ** 2, "cv": (cv - y) ** 2 - (raw - y) ** 2}
            r_: dict = {"rows_fit": len(tr), "rows_W2": len(te), "map": [round(float(v), 4) for v in w2], "slope_only": round(float(w1[1]), 4),
                        "map_W2_all": [round(float(v), 4) for v in e141.fit_map(te)],
                        "share_yes": {"fit": round(float(np.mean([r["y"] for r in tr])), 4), "W2": round(float(y.mean()), 4)},
                        "mean_p": {"fit": round(float(np.mean([r["p"] for r in tr])), 4), "W2": round(float(raw.mean()), 4)},
                        "brier_W2": {"raw": round(float(((raw - y) ** 2).mean()), 5), "map": round(float(((m2 - y) ** 2).mean()), 5),
                                     "slope_only": round(float(((m1 - y) ** 2).mean()), 5), "cv_map": round(float(((cv - y) ** 2).mean()), 5)},
                        "accuracy_W2": {"raw": e141.acc(raw, y), "map": e141.acc(m2, y)}}
            for k, v in d.items():
                c = e141.cluster_ci(ciks, v, rng)
                c["verdict"] = e141.verdict(c, "carries")
                r_[f"{k}_minus_raw"] = c
                if lab in EARN:
                    pooled[k] += list(zip(ciks, v))
            r_["map_minus_cv"] = e141.cluster_ci(ciks, d["map"] - d["cv"], rng)
            o[lab] = r_
        o["earnings_side_pooled"] = {}
        for k, v in pooled.items():
            c = e141.cluster_ci([a for a, _ in v], np.array([b for _, b in v]), rng)
            c["verdict"] = e141.verdict(c, "carries")
            o["earnings_side_pooled"][f"{k}_minus_raw"] = c
        out[name] = o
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
