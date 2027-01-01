"""S4-E005: the exam's reference labels, from Claude Opus 5.6 (owner, 2027-01-01: "use the latest Opus").

Fresh headless processes through the subscription, no tools, no settings, ten texts a call. Opus gets the
rules of `s4_e005_screen.py` and no answer of any other model. Two passes in different orders; a rule on
which they differ, or on which either says "cannot say", is left out of the exam.

    conda run --no-capture-output -n py313 python research/experiments/s4_e005_judge.py
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import s4_e005_answer_judge as j
import s4_e005_screen as scr

MODEL, EFFORT = "claude-opus-5-6", "high"
CMD = ["claude", "-p", "--model", MODEL, "--effort", EFFORT, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands",
       "--no-session-persistence", "--output-format", "json", "--system-prompt", "你按给定的规则给短句打标签，只输出要求的 JSON。"]


def prompt(field, rows):
    rules = j.SAYR if field == "say" else ("change",)
    what = "每句是一个人写下的市场判断。" if field == "say" else "每句是一个人写的「出现什么情况，我会改变判断」。"
    txt = [what + "只看写得清不清楚、全不全，不看观点对不对。逐句按下面的规则判断。", ""]
    for r in rules:
        q, ex = scr.RULES[r]
        txt += [f"规则 {r}：{q}", "例子：" + "；".join(f"「{t}」→ {y}" for t, y in ex), ""]
    txt += ["句子："] + [f"{r['id']}：{r['text']}" for r in rows]
    txt += ["", "每句每条规则给 1（是）或 0（否）；真的说不准才给 null。只输出一个 JSON 对象，键是句子编号，值是 " + json.dumps({r: 1 for r in rules}) + " 这样的对象。"]
    return "\n".join(txt)


def call(job):
    name, field, rows = job
    path = j.OUT / "judge" / f"{name}.json"
    if not path.exists():
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run(CMD, input=prompt(field, rows), capture_output=True, text=True, timeout=900, cwd=d)
        out = json.loads(p.stdout[p.stdout.index('{"'):])
        assert not out["is_error"] and list(out["modelUsage"]) == [MODEL], out
        path.write_text(json.dumps({"command": CMD, "prompt": prompt(field, rows), "response": out}, ensure_ascii=False, indent=1))
    res = json.loads(path.read_text())["response"]["result"]
    ans = json.loads(re.search(r"\{.*\}", res, re.S).group(0))
    assert set(ans) == {r["id"] for r in rows}, name
    return ans


def main():
    (j.OUT / "judge").mkdir(exist_ok=True)
    jobs = []
    for k in (1, 2):
        for field in ("say", "change"):
            rows = [r for r in j.exam() if r["field"] == field]
            random.Random(k).shuffle(rows)
            jobs += [(f"pass{k}_{field}_{s // 10}", field, rows[s:s + 10]) for s in range(0, len(rows), 10)]
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(call, jobs))
    P = {k: {i: v for (n, *_), a in zip(jobs, res) if n.startswith(f"pass{k}") for i, v in a.items()} for k in (1, 2)}
    labels, out = {}, []
    for r in j.exam():
        a, b = P[1][r["id"]], P[2][r["id"]]
        labels[r["id"]] = {q: a[q] for q in a if a[q] == b[q] and a[q] is not None}
        out += [(r["id"], r["text"], q, a[q], b[q]) for q in a if q not in labels[r["id"]]]
    (j.OUT / "judge_labels.json").write_text(json.dumps(labels, indent=1))
    n = sum(map(len, labels.values()))
    print("judgements kept", n, "left out", len(out), out)
    for q in j.RULES:
        v = [x[q] for x in labels.values() if q in x]
        print(q, len(v), "yes", sum(v))


if __name__ == "__main__":
    main()
