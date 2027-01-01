"""S4-E006, post hoc (exploratory, read after the result; changes no criterion): where the teacher falls short, what size buys, and what a user would see.

    conda run -n py313 python research/experiments/s4_e006_posthoc.py
"""
import json

import numpy as np

import s4_e005_answer_judge as j
import s4_e006_judge_sizes as m

ex, own = j.jl(m.OUT / "teacher_exam.jsonl"), json.loads((m.OUT / "judge_labels.json").read_text())
pred = {k: np.array(v) for k, v in json.loads((m.OUT / "exam_predictions.json").read_text()).items()}
pred["teacher"] = np.array([[r.get(q, 0.0) for q in j.RULES] for r in ex])
Y = np.array([[own[r["id"]].get(q, np.nan) for q in j.RULES] for r in ex], float)
groups = {n: [n] for n in ("keyword", "ngram", "teacher")} | {"old": [f"old_{s}" for s in m.SEEDS]} | {f"{a}_{w}": [f"{a}_{w}_{s}" for s in m.SEEDS] for a, ws in m.WIDTHS.items() for w in ws}
hit = {g: np.mean([(pred[k] > .5) == (Y > .5) for k in ks], 0) for g, ks in groups.items()}


def bal(h, i=slice(None), ks=range(4)):
    return float(np.mean([h[i][Y[i][:, k] == v, k].mean() for k in ks for v in (0, 1)]))


by = [np.array([i for i, r in enumerate(ex) if r["field"] == f]) for f in ("say", "change")]
rng = np.random.default_rng(0)
bs = [np.concatenate([rng.choice(v, len(v)) for v in by]) for _ in range(5000)]
ci = lambda f: np.quantile([f(i) for i in bs], [.025, .975]).round(4).tolist()
diff = lambda a, b: [round(bal(hit[a]) - bal(hit[b]), 4), *ci(lambda i: bal(hit[a], i) - bal(hit[b], i))]


def sure(g, c):
    """Share of judgements at least c sure, and the share right among the confident yes and the confident no (mean of seeds)."""
    o = []
    for k in groups[g]:
        p, ok = pred[k], ~np.isnan(Y)
        yes, no = ok & (p >= c), ok & (p <= 1 - c)
        o.append([(yes | no).sum() / ok.sum(), (Y[yes] == 1).mean(), (Y[no] == 0).mean()])
    return np.mean(o, 0).round(3).tolist()


show = ("ngram", "gru_12", "gru_24", "gru_48", "gru_192", "teacher", "old")
out = {"label": "exploratory, post hoc",
       "counts_no_yes": {q: [int((Y[:, k] == v).sum()) for v in (0, 1)] for k, q in enumerate(j.RULES)},
       "right_among_no_and_yes": {g: {q: [round(float(hit[g][Y[:, k] == v, k].mean()), 3) for v in (0, 1)] for k, q in enumerate(j.RULES)} for g in show},
       "without_dir": {g: round(bal(hit[g], ks=(0, 2, 3)), 4) for g in hit},
       "teacher_minus": {g: diff("teacher", g) for g in ("ngram", "gru_12", "gru_48")},
       "gru_12_minus": {g: diff("gru_12", g) for g in ("ngram", "gru_48", "gru_192", "old")},
       "sure": {g: {c: sure(g, c) for c in (.8, .9)} for g in show},
       "teacher_misses": {q: [[r["text"], int(Y[i, k])] for i, r in enumerate(ex) if Y[i, k] == Y[i, k] and (r[q] > .5) != (Y[i, k] > .5)] for k, q in enumerate(j.RULES)}}
(m.OUT / "posthoc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
