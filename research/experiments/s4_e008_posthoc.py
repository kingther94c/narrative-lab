"""S4-E008, post hoc (exploratory): is the gain only a matter of when the game stops, what do the picks cost, and what does an old network do after a balance patch?

    conda run --no-capture-output -n py313 python research/experiments/s4_e008_posthoc.py
"""
import json
import os

import numpy as np

import s4_e008_advice as m

rep, runs = {}, {k: m.RUNS[k] for k in ("game", "blind", "linear", "net0")}
for s in m.SETS:
    who, t = m.table(s)
    net = np.mean([t[n]["win"] for n in m.NETS], axis=0)
    d, q = net - t["game"]["win"], {}
    for k, z in {"game stopped with at least half": t["game"]["said"] >= .5, "game searched to the end, still under half": t["game"]["said"] < .5}.items():
        q[k] = {"cases": int(z.sum()), "game": round(float(t["game"]["win"][z].mean()), 3), "net": round(float(net[z].mean()), 3), "gain": [round(float(d[z].mean()), 3), m.boot(who[z], d[z])]}
    q["median coins"] = {k: float(np.median(t[k]["coin"])) for k in ("game", "net0")}
    q["coins nothing"] = {k: round(float((t[k]["coin"] <= 0).mean()), 3) for k in ("game", "net0")}
    # the same cases after a balance patch (BALANCE=1 in the game script): the networks were trained before it
    env = {**os.environ, "BALANCE": "1"}
    src, pre = m.OUT / f"exam_{s}.jsonl", f"patch_{s}"
    (m.OUT / f"{pre}.jsonl").write_bytes(src.read_bytes())
    if not (m.OUT / f"{pre}_truth.jsonl").exists():
        m.wait([m.node("search", src, m.OUT / f"{pre}_{n}.jsonl", r[0], *r[1:], "warm=1", env=env) for n, r in runs.items()])
        m.wait([m.node("truth", src, m.OUT / f"{pre}_truth.jsonl", *(m.OUT / f"{pre}_{n}.jsonl" for n in runs), env=env)])
    who, p = m.table(s, "patch", runs)
    q["after the patch"] = {"none": round(float(p["none"]["win"].mean()), 3), **{k: round(float(p[k]["win"].mean()), 3) for k in runs}, "net0 minus game": [round(float((p["net0"]["win"] - p["game"]["win"]).mean()), 3), m.boot(who, p["net0"]["win"] - p["game"]["win"])],
                            "said minus true": round(float((p["net0"]["said"] - p["net0"]["win"]).mean()), 3)}
    rep[s] = q
(m.OUT / "posthoc.json").write_text(json.dumps(rep, indent=1))
print(json.dumps(rep, indent=1))
