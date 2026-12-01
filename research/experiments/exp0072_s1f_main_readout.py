"""EXP-0072: a post-hoc, count-only reading of EXP-0059's saved responses (S1; descriptive).

Written after EXP-0059's scores were in, to say where its results come from. No model runs and
no decision rule. The program reads EXP-0059's test items and responses; it prints aggregates
only (no item text, no response text, no figure an answer holds).

1. Twins by template, P0 and F2-8k: on flip twins whose base the arm answered right, the share
   answered right, the share given the base's answer, the share without a valid answer; on hold
   twins, the share given the base's answer.
2. Valid boxes by template (P0, F1, F2-8k), and HF1's comparison on the in-family items where
   F1's box holds a valid answer.
3. On templates whose gold takes at most six values, how often each arm gives each gold value,
   no valid answer ("None") or "cannot be determined"; any other answer is counted, not shown.

    conda run --no-capture-output -n py313 python research/experiments/exp0072_s1f_main_readout.py
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0059_s1f_main as M  # noqa: E402  (frozen; items, grading, saved responses)

R = M.R
OUT = M.OUT.parent / "exp0072"


def main() -> None:
    M.S.need_drive()
    base = M.eval_set("rtest")
    twins = M.eval_set("twins")
    by = {i["id"]: i for i in base}
    G = {a: M.graded("rtest", a, base) for a in M.ARMS_TEST}
    out: dict = {}

    tw = {}
    for a in M.ARMS_TWINS:
        gt = M.graded("twins", a, twins)
        cnt = collections.defaultdict(collections.Counter)
        for t in twins:
            b = by[t["twin_of"]]
            rb, rt = G[a][b["id"]], gt[t["id"]]
            c = cnt[(b["template"], t["twin"])]
            c["n"] += 1
            if t["twin"] == "flip" and rb["correct"]:
                c["base_right"] += 1
                c["follows"] += rt["correct"]
                c["same_as_base"] += R.same_answer(b, rb["answer"], rt["answer"])
                c["twin_invalid"] += not rt["valid"]
            if t["twin"] == "hold":
                c["same"] += R.same_answer(b, rb["answer"], rt["answer"])
        rows = {}
        for (tpl, k), c in sorted(cnt.items()):
            pct = lambda x, n: round(100 * x / max(1, n), 1)
            if k == "flip":
                rows[f"{tpl} flip"] = {"n": c["n"], "base right": c["base_right"],
                                       "right %": pct(c["follows"], c["base_right"]),
                                       "base's answer %": pct(c["same_as_base"], c["base_right"]),
                                       "no valid answer %": pct(c["twin_invalid"], c["base_right"])}
            elif k == "hold":
                rows[f"{tpl} hold"] = {"n": c["n"], "base's answer %": pct(c["same"], c["n"])}
        tw[a] = rows
    out["twins by template"] = tw

    fam = [i for i in base if i["template"] in M.IN_FAMILY]
    out["valid box % by template"] = {
        t: {a: round(100 * sum(G[a][i["id"]]["valid"] for i in base if i["template"] == t)
                     / sum(1 for i in base if i["template"] == t), 1) for a in ("P0", "F1", "F2-8k")}
        for t in R.TEMPLATES}
    sub = [i for i in fam if G["F1"][i["id"]]["valid"]]
    acc = lambda a: round(100 * sum(G[a][i["id"]]["correct"] for i in sub) / len(sub), 1)
    out["in-family items where F1's box is valid"] = {
        "n": len(sub), "of": len(fam), "accuracy": {a: acc(a) for a in ("P0", "F1", "F2-8k")},
        "R score": {a: round(R.macro(sub, [G[a][i["id"]]["correct"] for i in sub]), 1) for a in ("F1", "F2-8k")}}

    lab = {}
    for t in R.TEMPLATES:
        its = [i for i in base if i["template"] == t]
        gold = collections.Counter(str(i["gold"]) for i in its)
        if len(gold) > 6:
            continue
        row = {"gold": dict(gold)}
        for a in ("P0", "P2B", "T", "F2-8k"):
            cc = collections.Counter(str(G[a][i["id"]]["answer"]) for i in its)
            row[a] = {k: v for k, v in cc.most_common() if k in gold or k in ("None", "cannot be determined")}
            row[a]["any other answer"] = sum(v for k, v in cc.items() if k not in row[a])
        lab[t] = row
    out["answers given, templates with at most six gold values"] = lab

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "readout.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"twins by template": tw, "F1 valid subset": out["in-family items where F1's box is valid"]}, indent=1))


if __name__ == "__main__":
    main()
