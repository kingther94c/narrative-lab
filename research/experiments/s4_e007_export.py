"""S4-E007, export: the chosen size's best seed on validation, as one JSON file for a browser, checked against the original.

    conda run --no-capture-output -n py313 python research/experiments/s4_e007_export.py

Writes `judge48.json`, `judge.mjs` and `cases.json` (texts of S4-E005's screen with the answers of the original) to
`s4/e007/export/` on the drive, then runs the JavaScript on every exam text and on the cases and compares.
"""
import base64
import json
import pathlib
import shutil
import subprocess

import numpy as np
import torch

import s4_e007_judge as m

OUT, HERE = m.OUT / "export", pathlib.Path(__file__).parent
OUT.mkdir(exist_ok=True)
val = {s: json.loads((m.OUT / "train_report.json").read_text())["models"][f"new_48_{s}"]["val"] for s in m.SEEDS}
seed = max(val, key=val.get)
d = torch.load(m.OUT / f"student_48_{seed}.pt")
w = {}
for k, p in d["state"].items():
    q = p.reshape(p.shape[0], -1) if p.dim() > 1 else p.reshape(1, -1)
    s = q.abs().amax(1, keepdim=True).clamp_min(1e-8) / 127
    n = (q / s).round()
    assert torch.allclose(n * s, q, atol=1e-6), k                            # the stored weights are already on the one-byte grid
    w[k] = {"shape": list(p.shape), "scale": [float(f"{x:.8g}") for x in s[:, 0]], "data": base64.b64encode(n.to(torch.int8).numpy().tobytes()).decode()}
chars = [c for c, _ in sorted(d["vocab"].items(), key=lambda x: x[1])]
assert list(d["vocab"].values()) and [d["vocab"][c] for c in chars] == list(range(4, len(chars) + 4))
(OUT / "judge48.json").write_text(json.dumps({"from": f"narrative-lab S4-E007, GRU 48, seed {seed}", "width": 48, "maxlen": m.j.MAXLEN, "rules": list(m.RULES), "chars": chars, "weights": w}, ensure_ascii=False, separators=(",", ":")))
shutil.copy(HERE / "s4_e007_judge.mjs", OUT / "judge.mjs")

net = m.j.make("gru", 48, len(d["vocab"]) + 4)
net.load_state_dict(d["state"])
f = m.run(net.eval(), d["vocab"])
scr = m.scr
cases = [{"field": "say", "text": t[0]} for t in scr.SAY + scr.SAY2] + [{"field": "change", "text": t[0]} for t in scr.CHANGE + scr.CHANGE2]


def want(rows):
    P = f([{**r, "text": m.j.norm(r["text"])} for r in rows])
    return [{q: round(float(P[i, k]), 5) for k, q in enumerate(m.RULES) if (q == "change") == (r["field"] == "change")} for i, r in enumerate(rows)]


for r, a in zip(cases, want(cases)):
    r["want"] = a
(OUT / "cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=1))
ex = m.j.jl(m.OUT / "exam.jsonl")
rows = [{"field": r["field"], "text": r["text"]} for r in ex] + cases
js = ("import fs from 'fs'; import { load } from './judge.mjs'; const g = load(JSON.parse(fs.readFileSync('judge48.json', 'utf8'))); const r = JSON.parse(fs.readFileSync(0, 'utf8'));"
      "const t = performance.now(); const o = r.map((x) => g(x.field, x.text)); console.log(JSON.stringify({ o, ms: (performance.now() - t) / r.length }));")
got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], input=json.dumps(rows), capture_output=True, text=True, cwd=OUT, check=True).stdout)
gap = max(abs(a[q] - b[q]) for a, b in zip(want(rows), got["o"]) for q in a)
print("seed", seed, "validation", val, "texts", len(rows), "largest gap", gap, "ms a text", round(got["ms"], 2), "json bytes", (OUT / "judge48.json").stat().st_size)
assert gap < 1e-3

Y = m.target(ex, json.loads((m.OUT / "judge_labels.json").read_text()))
P = np.array([[o.get(q, np.nan) for q in m.RULES] for o in got["o"][:len(ex)]])
for c in (.9, .95):
    no = P <= 1 - c
    print("sure no at", c, {q: [int((no[:, k] & ~np.isnan(Y[:, k])).sum()), round(float((Y[no[:, k] & ~np.isnan(Y[:, k]), k] == 0).mean()), 3)] for k, q in enumerate(m.RULES)},
          "say texts with any sure no", round(float(no[:600, :3].any(1).mean()), 3))
