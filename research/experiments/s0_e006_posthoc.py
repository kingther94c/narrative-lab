"""S0-E006, post hoc (exploratory): the scores again by separate code, the parts as shares of the release, and where the text's gain sits. No model call.

    conda run --no-capture-output -n nlab python research/experiments/s0_e006_posthoc.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import s0_e006_numbers_or_words as m  # noqa: E402

LAB = ("revenue", "gross_margin", "operating_margin", "net_income")
key = {k["i"]: k for k in m.episodes()}
info = {r["i"]: r for r in json.loads((m.OUT / "check.json").read_text())["rows"]}
P: dict = {}
for line in open(e23.ROOT / m.RUN / "record.jsonl", encoding="utf-8"):
    r = json.loads(line)
    _, arm, i = r["id"].split(".")[0].split("-")
    for lab in LAB:
        g = re.search(rf"^P_{lab.upper()}:\s*(\d+)", r["reply"], re.M)
        P[arm, int(i), lab] = int(g.group(1)) / 100 if g else None
rng = np.random.default_rng(5)


def gain(lo, hi, eps=None, labels=LAB, f=lambda p, y: (p - y) ** 2):
    per: dict = {}
    for i, k in key.items():
        if eps is not None and i not in eps:
            continue
        v = [f(P[lo, i, x], k["labels"][x]) - f(P[hi, i, x], k["labels"][x]) for x in labels if k["labels"][x] is not None and P.get((lo, i, x)) is not None and P.get((hi, i, x)) is not None]
        if v:
            per.setdefault(k["cik"], []).append(np.mean(v))
    d = np.array([np.mean(v) for v in per.values()])
    b = d[rng.integers(0, len(d), (10000, len(d)))].mean(1)
    return [round(float(d.mean()), 4), [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])], len(d)]


out: dict = {"again": {n: gain(*a) for n, a in m.STEPS.items()}}
# the same companies for every part, so that the parts are shares of one whole
S = {i for i in key if ("name", i, "revenue") in P}
whole = gain("name", "full", S)[0]
out["share of what the release is worth"] = {a: round(gain("name", a, S)[0] / whole, 2) for a in ("tables", "prose", "figures", "nolook", "placebo")}
ahead = {i for i in S if info[i]["ahead_words"] + info[i]["ahead_table_chars"] / 6 >= np.median([info[j]["ahead_words"] + info[j]["ahead_table_chars"] / 6 for j in S])}
out["all text over tables"] = {"more outlook than the median release": gain("tables", "full", ahead), "less": gain("tables", "full", S - ahead)}
out["outlook, beyond other text"] = {"more outlook than the median release": gain("nolook", "placebo", ahead), "less": gain("nolook", "placebo", S - ahead)}
out["earnings-side answers only"] = {n: gain(*a, labels=LAB[1:]) for n, a in {**m.STEPS, "all text over tables": ("tables", "full")}.items()}
log = lambda p, y: -np.log(np.clip(p if y else 1 - p, 0.02, 1))  # noqa: E731
out["log loss instead of Brier"] = {n: gain(*a, f=log) for n, a in {**m.STEPS, "all text over tables": ("tables", "full")}.items()}
out["yes, mean forecast against what happened"] = {a: [round(float(np.mean([P[a, i, x] for i in S for x in LAB if key[i]["labels"][x] is not None and P.get((a, i, x)) is not None])), 3), round(float(np.mean([bool(key[i]["labels"][x]) for i in S for x in LAB if key[i]["labels"][x] is not None and P.get((a, i, x)) is not None])), 3)] for a in ("name", "tables", "figures", "full")}
out["mean distance from one half"] = {a: round(float(np.mean([abs(P[a, i, x] - .5) for i in S for x in LAB if P.get((a, i, x)) is not None])), 3) for a in m.ARMS}
out["answers left out (NA), by arm"] = {a: sum(P.get((a, i, x)) is None for i in S for x in LAB if key[i]["labels"][x] is not None and (a, i, x) in P) for a in m.ARMS}
(m.OUT / "posthoc.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
