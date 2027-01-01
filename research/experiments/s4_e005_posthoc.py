"""S4-E005, post hoc (exploratory, read after the result; changes no criterion): how solid is the pass, and what is missed?

    conda run -n py313 python research/experiments/s4_e005_posthoc.py
"""
import json

import numpy as np

import s4_e005_answer_judge as j

ex, own = j.jl(j.OUT / "teacher_exam.jsonl"), json.loads((j.OUT / "judge_labels.json").read_text())
pred = json.loads((j.OUT / "exam_predictions.json").read_text())


def acc(P):
    a = [np.mean([(P[i][k] > .5) == bool(own[r["id"]][q]) for i, r in enumerate(ex) if q in own[r["id"]]]) for k, q in enumerate(j.RULES)]
    return float(np.mean(a))


groups = [f"{a}_{s}" for a in j.ARCHS for s in j.SIZES]
one = {k: acc(pred[k]) for k in pred if k.rsplit("_", 1)[0] in groups}
share = [np.mean([v[q] for v in own.values() if q in v]) for q in j.RULES]
P = np.array(pred[max(one, key=one.get)])
pairs = [(max(P[i, k], 1 - P[i, k]), (P[i, k] > .5) == bool(own[r["id"]][q])) for i, r in enumerate(ex) for k, q in enumerate(j.RULES) if q in own[r["id"]]]
E = np.mean([pred[k] for k in one], 0)
out = {"label": "exploratory, post hoc", "students_mean": float(np.mean(list(one.values()))), "students_min": min(one.values()), "students_max": max(one.values()),
       "students_at_85": sum(v >= .85 for v in one.values()), "mean_by_group": {g: float(np.mean([one[f"{g}_{s}"] for s in j.SEEDS])) for g in groups},
       "always_the_commoner_answer": {q: float(max(s, 1 - s)) for q, s in zip(j.RULES, share)}, "always_mean": float(np.mean([max(s, 1 - s) for s in share])),
       "shipped_when_confident": {str(c): [float(np.mean([p >= c for p, _ in pairs])), float(np.mean([o for p, o in pairs if p >= c]))] for c in (.7, .8, .9)},
       "missed_by_the_mean_student": {q: [r["text"] for i, r in enumerate(ex) if q in own[r["id"]] and (E[i, k] > .5) != bool(own[r["id"]][q])] for k, q in enumerate(j.RULES)},
       "missed_by_the_teacher": {q: [r["text"] for r in ex if q in own[r["id"]] and (r[q] > .5) != bool(own[r["id"]][q])] for q in j.RULES}}
(j.OUT / "posthoc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
