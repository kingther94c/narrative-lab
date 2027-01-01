"""S4-E007, practice labels: Claude Opus 5.6 in place of Gemma 4 12B as the teacher of the very small judge.

S4-E006 found the labels and not the size to be the limit. Here 1,000 more sentences of the kinds its teacher
got wrong are written by Gemma 4 12B, 6,000 practice sentences are picked, spread over the answers Gemma gave,
and Opus 5.6 labels them once by the rules of S4-E006, 15 a call, through the subscription. No exam text is among them.

    PY="conda run --no-capture-output -n py313 python research/experiments/s4_e007_labels.py"
    $PY more ; $PY pick ; $PY teach          # teach can be stopped and run again
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import s4_e005_answer_judge as j
import s4_e005_judge as opus
import s4_e005_screen as scr
import s4_e006_judge_sizes as e6

OUT = e6.OUT.parent / "e007"
MORE = [
    "只说自己要怎么操作（加仓、减仓、观望、止损），不说市场以后会怎样", "只描述今天或最近已经发生的事，不说以后", "说某个东西贵、便宜、拥挤、被高估或被低估，不说以后会怎样",
    "说自己拿不准、说不清、没把握，也不给结果", "说现在这段行情是什么性质，比如是反弹、是假突破、是情绪，不说以后", "说某件事已经结束或已经到顶到底，不说接下来怎样",
    "点名具体东西，用现在时说一件以后才会揭晓的事，不写「会」", "很短，只有几个字，但说了以后会怎样", "抱怨、自嘲或提醒自己，跟行情有关", "没点名是哪家公司、哪个品种，只说「那家公司」「这票」「那边」，但说了以后会怎样",
]
N_SAY, N_CHANGE = 3600, 1400


def more(n=130, batch=16):
    import mlx.core as mx
    from mlx_lm import batch_generate
    from mlx_lm.sample_utils import make_sampler
    OUT.mkdir(parents=True, exist_ok=True)
    T, rng, jobs = scr.Teacher("gemma12"), random.Random(7), []
    for i in range(n):
        tp = rng.sample(e6.NAMES if i % 3 else e6.VAGUES, 5)
        jobs.append(f"写8条不同的中文短句，每条是一个做投资的人随手记下的话。\n要求：{MORE[i % len(MORE)]}。\n长短：{rng.choice(e6.STYLES)}。\n每条换一个话题，优先用：{'、'.join(tp)}。"
                    "\n每条一行，不编号，不加引号，句末不加句号，不解释。8条的句式尽量不一样。")
    mx.random.seed(7)
    with open(OUT / "more.jsonl", "w", encoding="utf-8") as f:
        for s in range(0, n, batch):
            r = batch_generate(T.model, T.tok, [T.encode(x) for x in jobs[s:s + batch]], max_tokens=320, sampler=make_sampler(temp=1.0, top_p=0.95))
            f.writelines(json.dumps({"field": "say", "prompt": b, "raw": c}, ensure_ascii=False) + "\n" for b, c in zip(jobs[s:s + batch], r.texts))
            print("more", s + batch, "of", n, flush=True)


def pick():
    held = {j.norm(r["text"]) for d in (e6.OLD, e6.OUT) for r in j.jl(d / "exam.jsonl")} | {t[0] for t in scr.SAY + scr.SAY2 + scr.CHANGE + scr.CHANGE2}
    old = [r for r in j.jl(e6.OUT / "teacher_practice.jsonl") if r["text"] not in held]
    seen, new = {(r["field"], r["text"]) for r in old}, []
    for r in j.jl(OUT / "more.jsonl"):
        for ln in r["raw"].splitlines():
            ln = j.norm(re.sub(r"^\s*(\d+[.、)]|[-*•])\s*", "", ln)).strip("「」“”\"")
            if 3 <= len(ln) <= j.MAXLEN and "<" not in ln and re.search(r"[一-鿿]", ln) and ln not in held and ("say", ln) not in seen:
                seen.add(("say", ln))
                new.append({"field": "say", "text": ln})
    rng, out = random.Random(7), []
    for field, n in (("say", N_SAY), ("change", N_CHANGE)):                 # the same number from each pattern of Gemma's answers, while it lasts
        box = collections.defaultdict(list)
        for r in old:
            if r["field"] == field:
                box[tuple(r[q] > .5 for q in (j.SAYR if field == "say" else ("change",)))].append(r)
        for v in box.values():
            rng.shuffle(v)
        took = 0
        while took < n:
            for v in box.values():
                if v and took < n:
                    out.append({"field": field, "text": v.pop()["text"]})
                    took += 1
        print(field, {str(k): len(v) for k, v in box.items()}, "left over")
    out += new[:1000]
    for k, r in enumerate(out):
        r["id"] = f"p{k:04d}"
    (OUT / "picked.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
    print("picked", len(out), "of them new", len(new[:1000]))


def teach():
    (OUT / "teach").mkdir(exist_ok=True)
    rows, jobs = j.jl(OUT / "picked.jsonl"), []
    for field in ("say", "change"):
        part = [r for r in rows if r["field"] == field]
        random.Random(7).shuffle(part)
        jobs += [(field, part[s:s + 15], OUT / "teach" / f"{field}_{s // 15:03d}.json") for s in range(0, len(part), 15)]
    left = [x for x in jobs if not x[2].exists()]
    print("calls", len(jobs), "left", len(left), flush=True)

    def one(job):
        field, part, path = job
        for last in (False, True):                                          # one more try if the answer does not parse
            try:
                a = json.loads(re.search(r"\{.*\}", e6.ask(opus.MODEL, opus.EFFORT, opus.CMD[-1], opus.prompt(field, part), path), re.S).group(0))
                assert set(a) == {r["id"] for r in part}, path
                return a
            except (AttributeError, AssertionError, ValueError):
                if last or not path.exists():                               # no file: the call itself failed (a limit, say), so stop
                    raise
                path.rename(path.with_suffix(".bad"))
    lab = {}
    with ThreadPoolExecutor(3) as ex:
        for k, a in enumerate(ex.map(one, jobs)):
            lab |= a
            if k % 20 == 19:
                print("teach", k + 1, "of", len(jobs), flush=True)
    for r in rows:
        r |= {q: float(v) for q, v in lab[r["id"]].items() if v is not None}
    (OUT / "opus_practice.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    for q in j.RULES:
        v = [r[q] for r in rows if q in r]
        print(q, len(v), "yes", round(sum(v) / len(v), 3))


if __name__ == "__main__":
    {"more": more, "pick": pick, "teach": teach}[sys.argv[1]]()
