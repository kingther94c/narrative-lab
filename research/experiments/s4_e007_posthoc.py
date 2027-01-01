"""S4-E007, post hoc (exploratory, read after the result; changes no criterion): what is missed, do two small models together help, would more labels help.

    conda run --no-capture-output -n py313 python research/experiments/s4_e007_posthoc.py
"""
import json

import numpy as np
import torch

import s4_e007_judge as m

torch.set_num_threads(6)
ex, rep = m.j.jl(m.OUT / "exam.jsonl"), json.loads((m.OUT / "report.json").read_text())
pred = {k: np.array(v) for k, v in json.loads((m.OUT / "exam_predictions.json").read_text()).items()}
Y = m.target(ex, json.loads((m.OUT / "judge_labels.json").read_text()))
ok, me = ~np.isnan(Y), [f"new_48_{s}" for s in m.SEEDS]
acc = lambda h, i=slice(None): float(m.rules(h, Y, i).mean())
H = lambda p: (p > .5) == (Y > .5)
by = [np.array([i for i, r in enumerate(ex) if r["field"] == f]) for f in ("say", "change")]
rng = np.random.default_rng(0)
bs = [np.concatenate([rng.choice(v, len(v)) for v in by]) for _ in range(5000)]
gap = lambda a, b: [round(acc(a) - acc(b), 4), *np.quantile([acc(a, i) - acc(b, i) for i in bs], [.025, .975]).round(4).tolist()]


def sure(p, c):
    yes, no = ok & (p >= c), ok & (p <= 1 - c)
    return [round(float(x), 3) for x in ((yes | no).sum() / ok.sum(), (Y[yes] == 1).mean(), (Y[no] == 0).mean())]


one, ng = np.mean([H(pred[k]) for k in me], 0), pred["ngram_both"]
mix = [(pred[k] + ng) / 2 for k in me]
mh = np.mean([H(p) for p in mix], 0)
five = np.mean([pred[k] for k in me], 0)
gem, tr, va, vocab = m.data()
curve = {}
for n in (0, 1350, 2700, len(tr)):
    some = [tr[i] for i in np.random.default_rng(7).permutation(len(tr))[:n]]
    st = m.stages(gem, some) if n else [(gem, 15, 2e-3)]
    curve[n] = [round(acc(H(m.run(m.fit(48, s, st, va, vocab), vocab)(ex))), 4) for s in range(3)]
    print(n, curve[n], flush=True)
maj = np.mean([pred[k] > .5 for k in me], 0) > .5
out = {"label": "exploratory, post hoc",
       "right_among_no_and_yes": {g: {q: [round(float(h[Y[:, k] == v, k].mean()), 3) for v in (0, 1)] for k, q in enumerate(m.RULES)} for g, h in (("gru_48", one), ("ngram_both", H(ng)), ("gemma12", H(pred["gemma12"])))},
       "gru_48_minus_gemma12": gap(one, H(pred["gemma12"])), "gru_48_minus_gru_6": gap(one, np.mean([H(pred[f"new_6_{s}"]) for s in m.SEEDS], 0)),
       "gru_48_and_ngram_averaged": {"mean": acc(mh), "rules": m.rules(mh, Y).round(3).tolist(), "minus_gru_48": gap(mh, one), "minus_ngram": gap(mh, H(ng)), "sure_90": np.mean([sure(p, .9) for p in mix], 0).round(3).tolist()},
       "five_seeds_averaged": {"mean": acc(H(five)), "sure_90": sure(five, .9)}, "opus_labels_used_to_score": curve,
       "missed_by_most_seeds": {q: [[r["text"], int(Y[i, k])] for i, r in enumerate(ex) if ok[i, k] and maj[i, k] != (Y[i, k] > .5)] for k, q in enumerate(m.RULES)}}
(m.OUT / "posthoc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
