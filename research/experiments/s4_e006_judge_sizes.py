"""S4-E006: how small can the judge of S4-E005 be, and can the recipe be made reliable?

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E006. Changes from S4-E005: about three times
the practice sentences, with bare fragments and many more names; one rule reworded for the teacher; a new
exam of 600 texts written by Claude Opus 5.5 and labelled by Opus 5.6; five sizes, judged at one byte a
weight, on the mean of three seeds, by balanced accuracy.

    PY="conda run --no-capture-output -n py313 python research/experiments/s4_e006_judge_sizes.py"
    $PY exam ; $PY dev ; $PY gen ; $PY label ; $PY train ; $PY score
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import s4_e005_answer_judge as j
import s4_e005_judge as opus
import s4_e005_screen as scr

OLD, OUT = scr.OUT, scr.OUT.parent / "e006"
RULES, SEEDS = j.RULES, (0, 1, 2)
WIDTHS = {"gru": (12, 24, 48, 96, 192), "transformer": (48, 96)}        # the ladder is the GRU's; the Transformer is reported

scr.RULES["dir"] = (
    "只看结果：这句话有没有说以后会怎样？\n"
    "这些话都是对以后的判断，所以没写「会」「将」也一样：说某个数据是多少、某件事发生、某个机构或公司做了什么，都算说了结果。\n"
    "算有：会涨、会跌、变强、变弱、高于或低于某个数、落在某个区间、跑赢、不变、某件事发生或不发生。说得含糊、带「可能」、东西笼统，也照样算有。\n"
    "不算：只说值得关注、有风险、不确定、要看数据、很重要、便宜或贵，或者只描述现在的情况，没有说以后会怎样。",
    scr.RULES["dir"][1] + [("丰田下调全年销量目标", 1), ("法国三季度GDP环比为零", 1), ("挪威央行维持利率", 1), ("大家现在都很悲观", 0)])

NAMES = ("美国10年期国债 美国2年期国债 美国30年期国债 日本10年期国债 德国国债 英国国债 意大利国债 法国国债 中国国债 澳洲国债 投资级信用债 高收益债 新兴市场主权债 按揭贷款证券 可转债 "
         "美元指数 欧元兑美元 美元兑日元 英镑 瑞郎 加元 澳元 纽元 挪威克朗 瑞典克朗 人民币 港币 台币 韩元 新加坡元 印度卢比 印尼盾 泰铢 马来西亚林吉特 菲律宾比索 墨西哥比索 巴西雷亚尔 智利比索 南非兰特 土耳其里拉 波兰兹罗提 "
         "黄金 白银 铂金 钯金 布伦特原油 WTI原油 天然气 汽油 铜 铝 镍 锌 锂 铁矿石 螺纹钢 煤炭 大豆 玉米 小麦 咖啡 可可 糖 棉花 生猪 集装箱运价 比特币 以太坊 "
         "标普500 纳斯达克100 道琼斯 罗素2000 沪深300 中证1000 科创50 恒生指数 恒生科技 日经225 东证指数 KOSPI 台湾加权 印度Nifty 欧洲斯托克50 DAX 富时100 CAC40 巴西股指 VIX MOVE指数 "
         "美联储 欧洲央行 日本央行 英国央行 中国人民银行 瑞士央行 加拿大央行 澳洲联储 新西兰联储 韩国央行 印度央行 巴西央行 墨西哥央行 土耳其央行 鲍威尔 拉加德 植田和男 耶伦 贝森特 特朗普 "
         "核心CPI 核心PCE PPI 非农就业 失业率 初请失业金 职位空缺 平均时薪 GDP 零售销售 工业产出 ISM制造业 ISM服务业 PMI 消费者信心 新屋开工 成屋销售 房价 进出口 社融 贷款 财政赤字 外汇储备 "
         "英伟达 苹果 微软 谷歌 亚马逊 Meta 特斯拉 台积电 三星电子 ASML 英特尔 AMD 博通 高盛 摩根大通 花旗 美国银行 伯克希尔 沃尔玛 好市多 可口可乐 麦当劳 耐克 迪士尼 奈飞 波音 空客 卡特彼勒 联合包裹 埃克森美孚 雪佛龙 辉瑞 礼来 强生 联合健康 "
         "腾讯 阿里巴巴 美团 京东 小米 比亚迪 宁德时代 贵州茅台 招商银行 中国平安 中芯国际 丰田 索尼 软银 任天堂 LVMH 爱马仕 雀巢 西门子 汇丰 壳牌 力拓 必和必拓 淡水河谷 马士基 "
         "OPEC 沙特 俄罗斯 乌克兰 伊朗 以色列 美国国会 最高法院 美国财政部 欧盟 中国商务部 日本财务省 英国议会 德国议会 法国政府 韩国总统 世贸组织 国际货币基金组织 评级机构 穆迪 桥水 巴菲特 中期选举 大选 关税 出口管制 停火协议 政府关门 债务上限").split()
VAGUES = "市场 行情 大盘 风险资产 科技股 消费股 周期股 成长股 小票 新兴市场 经济 基本面 流动性 情绪 资金面 政策 通胀 地缘 长端 短端 信用 估值 波动 AI主题 大宗".split()
KINDS = [
    "点名具体的东西，直接说涨、跌、升、降，不用程度词，也不写「会」「将」",
    "点名具体的东西，写出具体的数字门槛或区间，像一个结果：例如某个数收在多少以上、不到多少",
    "像新闻标题一样，说某家公司、某个人或某个机构做了一件具体的事，不写「会」「将」",
    "说某个机构、公司或国家不会做某件事，或者某个数不变",
    "两样具体的东西相比，谁更强，或差距扩大、缩小",
    "点名具体的东西，结果用没有数的程度词，比如大涨、承压、偏弱、不错、有点、看好",
    "点名具体的东西，但只评价现在：重要、值得关注、贵、便宜、拥挤、有风险，不说以后怎样",
    "不点名具体东西，只笼统地说以后会怎样",
    "不点名具体东西，也不说以后怎样，只是感想、提醒或描述现状",
    "带「可能」「大概率」「我觉得」，结果说得清楚，后面可以跟半句理由",
    "带半句理由，但结果说得含糊",
    "点名某个经济数据，说它比上次或比去年高、低，或连续几个月怎样",
]
CKINDS = [
    "某个数据到了某个具体的数", "某个价位被突破、跌破或站上", "某个央行、政府或机构做了某个决定", "某家公司做了一件具体的事", "某个国家或某个人做了一件具体的事、辞职或表态",
    "一件具体的突发事件发生", "笼统地说情况变了、逻辑错了、自己看错了", "笼统地说数据不好、情绪变差、有利空、趋势变了", "笼统地说供需、流动性、估值或环境的变化",
]
STYLES = ["像手机备忘录，4到10个字", "不超过12个字的半句话", "口语，像语音输入，不超过20个字", "交易员之间说话，不超过15个字", "一句完整的短句，不超过20个字", "15到25个字"]


# =============================== the exam ===============================

WRITERS = ["一位管宏观基金的投资经理，写得很快，常常省字", "一位做利率和外汇的交易员", "一位研究股票和公司财报的分析师", "一位刚开始学着记录判断的业余投资者", "一位做量化、偶尔写主观看法的研究员",
           "一位关注大宗商品和新兴市场的投资经理", "一位习惯用语音输入的基金经理", "一位写东西很严谨的宏观策略师", "一位关注中国和亚洲市场的投资经理", "一位什么都看、想到什么写什么的投资者"]


def ask(model, effort, system, text, path):
    if not path.exists():
        cmd = list(opus.CMD)
        cmd[cmd.index("--model") + 1], cmd[cmd.index("--effort") + 1], cmd[-1] = model, effort, system
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=900, cwd=d)
        out = json.loads(p.stdout[p.stdout.index('{"'):])
        assert not out["is_error"] and list(out["modelUsage"]) == [model], out
        path.write_text(json.dumps({"command": cmd, "prompt": text, "response": out}, ensure_ascii=False, indent=1))
    return json.loads(path.read_text())["response"]["result"]


def exam():
    (OUT / "judge").mkdir(parents=True, exist_ok=True)

    def write(k):
        k, loose = k % 10, k >= 10
        how = ("这个人记得很随便：大约一半的条目写得不清楚，比如没说是什么东西、没说结果、用了没有数的程度词，或者只写了一句感想；框B也有一半只是笼统的话。自己以为写清楚了，其实别人看不明白。" if loose else
               "要像真人写的：长短不一，有的清楚，有的含糊，有的只是感想；")
        t = (f"设想你是{WRITERS[k]}。你在一个小工具里记录自己的判断，有两个框：\n框A「我的判断」；框B「出现什么情况，我会改变判断」。成真的概率和揭晓日期另外填，所以不必写。\n\n"
             f"请写出你在不同日子里真实会填的内容：框A 24条，框B 11条，互不相干。{how}资产、数据、公司、政策、事件都有。"
             "不要刻意整齐，不要解释。\n只输出一个 JSON 对象：{\"A\": [24个字符串], \"B\": [11个字符串]}。")
        return json.loads(re.search(r"\{.*\}", ask("claude-opus-5-5", "medium", "你按要求写短句，只输出要求的 JSON。", t, OUT / "judge" / f"write_{k + 10 * loose}.json"), re.S).group(0))
    with ThreadPoolExecutor(3) as ex:
        W = list(ex.map(write, range(2 * len(WRITERS))))
    held = {j.norm(r["text"]) for r in j.jl(OLD / "exam.jsonl")} | {t[0] for t in scr.SAY + scr.SAY2 + scr.CHANGE + scr.CHANGE2}
    rows, seen = [], set()
    for field, key, each in (("say", "A", 21), ("change", "B", 9)):
        for k, w in enumerate(W):
            keep = [t for t in dict.fromkeys(map(j.norm, w[key])) if t not in held and t not in seen and len(t) <= j.MAXLEN][:each]
            assert len(keep) == each, (k, key, len(keep))
            seen |= set(keep)
            rows += [{"id": f"{field[0]}{k:02d}{i:02d}", "field": field, "text": t, "writer": k} for i, t in enumerate(keep)]
    (OUT / "exam.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    jobs = []
    for p in (1, 2):
        for field in ("say", "change"):
            part = [r for r in rows if r["field"] == field]
            random.Random(p).shuffle(part)
            jobs += [(p, part[s:s + 15], OUT / "judge" / f"pass{p}_{field}_{s // 15}_of{len(part)}.json", field) for s in range(0, len(part), 15)]

    def label_(job):
        p, part, path, field = job
        a = json.loads(re.search(r"\{.*\}", ask(opus.MODEL, opus.EFFORT, opus.CMD[-1], opus.prompt(field, part), path), re.S).group(0))
        assert set(a) == {r["id"] for r in part}, path
        return p, a
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(label_, jobs))
    P = {p: {i: v for q, a in res if q == p for i, v in a.items()} for p in (1, 2)}
    lab = {r["id"]: {q: v for q, v in P[1][r["id"]].items() if v is not None and v == P[2][r["id"]][q]} for r in rows}
    (OUT / "judge_labels.json").write_text(json.dumps(lab, indent=1))
    for q in RULES:
        v = [x[q] for x in lab.values() if q in x]
        print(q, "kept", len(v), "of", sum(q in P[1][r["id"]] for r in rows), "yes", round(np.mean(v), 3))


# =============================== teacher: check of the reworded rule, practice, labels ===============================

def dev():
    """The reworded rule on texts already read: the screen's (assistant's labels) and S4-E005's exam (Opus 5.6's)."""
    T = scr.Teacher("gemma12")
    own = json.loads((OLD / "judge_labels.json").read_text())
    sets = {"screen": [(t, a[1]) for t, *a in scr.SAY + scr.SAY2], "exam of S4-E005": [(r["text"], own[r["id"]]["dir"]) for r in j.jl(OLD / "exam.jsonl") if "dir" in own[r["id"]]]}
    for n, s in sets.items():
        p = j.label_all(T, "dir", [t for t, _ in s])
        print(n, sum((q > .5) == bool(y) for q, (_, y) in zip(p, s)), "of", len(s), [(t, y) for q, (t, y) in zip(p, s) if (q > .5) != bool(y)], flush=True)


def gen(n_say=2016, n_change=792, batch=16):
    import mlx.core as mx
    from mlx_lm import batch_generate
    from mlx_lm.sample_utils import make_sampler
    T = scr.Teacher("gemma12")
    rng, jobs = random.Random(6), []
    for i in range(n_say + n_change):
        say = i < n_say
        kinds = KINDS if say else CKINDS
        kind = kinds[i % len(kinds)]
        loose = "不点名" in kind or "笼统" in kind
        tp = rng.sample(VAGUES if loose else NAMES, 5)
        what = "一个做投资的人记下的判断" if say else "一个做投资的人写的「出现什么情况，我会改变判断」。只写那个情况本身，不写「如果」「若」「一旦」，也不写之后怎么做"
        jobs.append(("say" if say else "change", f"写8条不同的中文短句，每条是{what}。\n要求：{kind}。\n长短：{rng.choice(STYLES)}。\n每条换一个话题，优先用：{'、'.join(tp)}。"
                     "\n每条一行，不编号，不加引号，句末不加句号，不解释。8条的句式尽量不一样。"))
    path = OUT / "practice.jsonl"
    done = len(j.jl(path)) if path.exists() else 0
    mx.random.seed(6 + done)
    with open(path, "a", encoding="utf-8") as f:
        for s in range(done, len(jobs), batch):
            t0 = time.time()
            r = batch_generate(T.model, T.tok, [T.encode(x[1]) for x in jobs[s:s + batch]], max_tokens=320, sampler=make_sampler(temp=1.0, top_p=0.95))
            f.writelines(json.dumps({"field": a, "prompt": b, "raw": c}, ensure_ascii=False) + "\n" for (a, b), c in zip(jobs[s:s + batch], r.texts))
            f.flush()
            mx.clear_cache()
            print("gen", s + batch, "of", len(jobs), round(time.time() - t0, 1), "s", flush=True)


def label():
    T = scr.Teacher("gemma12")
    ex = j.jl(OUT / "exam.jsonl")
    held = {j.norm(r["text"]) for r in ex + j.jl(OLD / "exam.jsonl")} | {t[0] for t in scr.SAY + scr.SAY2 + scr.CHANGE + scr.CHANGE2}
    old = [r for r in j.jl(OLD / "teacher_practice.jsonl") if r["text"] not in held]
    seen, new = {(r["field"], r["text"]) for r in old}, []
    for r in j.jl(OUT / "practice.jsonl"):
        for ln in r["raw"].splitlines():
            ln = j.norm(re.sub(r"^\s*(\d+[.、)]|[-*•])\s*", "", ln)).strip("「」“”\"")
            if 3 <= len(ln) <= j.MAXLEN and "<" not in ln and re.search(r"[一-鿿]", ln) and ln not in held and (r["field"], ln) not in seen:
                seen.add((r["field"], ln))
                new.append({"field": r["field"], "text": ln})

    def go(name, rows, rule):
        t0 = time.time()
        for r, p in zip(rows, j.label_all(T, rule, [r["text"] for r in rows])):
            r[rule] = round(p, 5)
        print("label", name, rule, len(rows), "yes", round(np.mean([r[rule] > .5 for r in rows]), 3), round(time.time() - t0), "s", flush=True)
    for name, rows in (("exam", ex), ("new", new)):
        for rule in RULES:
            go(name, [r for r in rows if r["field"] == ("change" if rule == "change" else "say")], rule)
    go("old", [r for r in old if r["field"] == "say"], "dir")
    for name, rows in (("exam", ex), ("practice", old + new)):
        (OUT / f"teacher_{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


# =============================== students ===============================

def to_bytes(net):
    """One byte a weight, one scale per row; returns the size in bytes and leaves the rounded weights in the net."""
    import torch
    n = 0
    with torch.no_grad():
        for p in net.parameters():
            q = p.reshape(p.shape[0], -1) if p.dim() > 1 else p.reshape(1, -1)
            s = q.abs().amax(1, keepdim=True).clamp_min(1e-8) / 127
            p.copy_(((q / s).round() * s).reshape(p.shape))
            n += q.numel() + 4 * q.shape[0]
    return n


def prereg_sha():
    t = j.REGISTRY.read_text()
    s = t.index("## S4-E006 ")
    return j.sha(t[s:t.index("### VERDICT", s)])


def train():
    import torch
    torch.set_num_threads(6)
    rec = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prereg_sha256": prereg_sha(), "script_sha256": j.sha(pathlib.Path(__file__).read_text()),
           "exam_sha256": j.sha((OUT / "exam.jsonl").read_text()), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)
    tr, va = j.split(j.jl(OUT / "teacher_practice.jsonl"))
    cnt = {}
    for r in tr:
        for c in r["text"]:
            cnt[c] = cnt.get(c, 0) + 1
    vocab = {c: i + 4 for i, c in enumerate(sorted(c for c, n in cnt.items() if n >= 2))}
    ex = j.jl(OUT / "teacher_exam.jsonl")
    acc = lambda P: float(np.mean([np.mean([(P[i, k] > .5) == (r[q] > .5) for i, r in enumerate(va) if q in r]) for k, q in enumerate(RULES)]))
    rep, pred = {"n_train": len(tr), "n_val": len(va), "vocab": len(vocab), "models": {}}, {}

    def add(name, f, extra):
        rep["models"][name] = {**extra, "val": acc(f(va))}
        pred[name] = f(ex).tolist()
        print(name, rep["models"][name], flush=True)
        (OUT / "train_report.json").write_text(json.dumps(rep, indent=1))
        (OUT / "exam_predictions.json").write_text(json.dumps(pred))

    def runner(net, voc):
        def f(rows):
            with torch.no_grad():
                return torch.sigmoid(net(torch.tensor(j.encode(rows, voc)))).numpy()
        return f
    add("keyword", lambda rows: np.array([[float(j.keyword(q, r["text"])) for q in RULES] for r in rows]), {})
    add("ngram", lambda rows: np.stack([j.ngram([r for r in tr if q in r], rows, q) for q in RULES], 1), {})
    for s in SEEDS:                                                                         # S4-E005's larger GRU, as it was
        d = torch.load(OLD / f"student_gru_large_{s}.pt")
        net = j.make("gru", j.SIZES["large"], len(d["vocab"]) + 4)
        net.load_state_dict(d["state"])
        add(f"old_{s}", runner(net.eval(), d["vocab"]), {})
    for arch, widths in WIDTHS.items():
        for w in widths:
            j.SIZES["now"] = w
            for s in SEEDS:
                t0 = time.time()
                net, best = j.fit(arch, "now", s, tr, va, vocab, epochs=20)
                full = acc(runner(net, vocab)(va))
                size = to_bytes(net)
                torch.save({"state": net.state_dict(), "vocab": vocab, "width": w, "arch": arch}, OUT / f"student_{arch}_{w}_{s}.pt")
                add(f"{arch}_{w}_{s}", runner(net, vocab), {"val_loss": best, "val_before_rounding": full, "params": sum(p.numel() for p in net.parameters()), "bytes": size, "seconds": round(time.time() - t0)})


def score():
    own, ex = json.loads((OUT / "judge_labels.json").read_text()), j.jl(OUT / "teacher_exam.jsonl")
    pred, rep = json.loads((OUT / "exam_predictions.json").read_text()), json.loads((OUT / "train_report.json").read_text())
    pred["teacher"] = [[r.get(q, 0.0) for q in RULES] for r in ex]
    Y = np.array([[own[r["id"]].get(q, np.nan) for q in RULES] for r in ex], float)
    hit = {n: np.where(np.isnan(Y), np.nan, (np.array(p) > .5) == (Y > .5)) for n, p in pred.items()}
    groups = {f"{a}_{w}": [f"{a}_{w}_{s}" for s in SEEDS] for a, ws in WIDTHS.items() for w in ws} | {"old": [f"old_{s}" for s in SEEDS]}
    for g, m in groups.items():
        hit[g] = np.mean([hit[k] for k in m], 0)                                            # mean of the seeds' accuracies, not of their answers

    def rules(h, i=slice(None)):
        """Balanced accuracy of each rule: the mean of the share right among yes and among no."""
        return np.array([np.mean([h[i][Y[i][:, k] == v, k].mean() for v in (0, 1)]) for k in range(4)])
    acc = lambda h, i=slice(None): float(rules(h, i).mean())
    ladder = [f"gru_{w}" for w in WIDTHS["gru"]]
    val = {g: float(np.mean([rep["models"][k]["val"] for k in groups[g]])) for g in groups}
    pick = next(g for g in ladder if val[g] >= max(val[x] for x in ladder) - 0.01)
    by = {f: np.array([i for i, r in enumerate(ex) if r["field"] == f]) for f in ("say", "change")}
    rng = np.random.default_rng(0)
    bs = [np.concatenate([rng.choice(v, len(v)) for v in by.values()]) for _ in range(5000)]
    diff = lambda a, b: [acc(hit[a]) - acc(hit[b]), *np.quantile([acc(hit[a], i) - acc(hit[b], i) for i in bs], [.025, .975]).tolist()]
    simple = max(("keyword", "ngram"), key=lambda n: acc(hit[n]))
    me, rule, seeds = acc(hit[pick]), rules(hit[pick]), [acc(hit[k]) for k in groups[pick]]
    ds, do = diff(pick, simple), diff(pick, "old")
    size = max(rep["models"][k]["bytes"] for k in groups[pick])
    c = {"1_teacher": {"value": acc(hit["teacher"]), "pass": acc(hit["teacher"]) >= .90},
         "2_reliable": {"value": [me, seeds, rule.tolist()], "pass": me >= .85 and min(seeds) >= .82 and rule.min() >= .75, "refuted": me < .80},
         "3_beats_simple": {"value": [simple, *ds], "pass": ds[0] >= .03 and ds[1] > 0, "refuted": ds[0] <= 0},
         "4_recipe_helps": {"value": do, "pass": do[0] >= .02 and do[1] > 0, "refuted": do[0] <= 0},
         "5_small": {"value": size, "pass": size <= 1_000_000}}
    p = [x["pass"] for x in c.values()]
    v = "VOID" if not p[0] else "ACCEPT" if all(p) else "REJECT" if c["2_reliable"]["refuted"] or c["3_beats_simple"]["refuted"] else "MONITOR"
    table = {g: {"kb": round(np.mean([rep["models"][k].get("bytes", 0) for k in groups.get(g, [])] or [0]) / 1000), "val": val.get(g), "mean": acc(h), "ci": np.quantile([acc(h, i) for i in bs], [.025, .975]).tolist(),
                 "rules": rules(h).tolist(), "plain": float(np.mean(np.nanmean(h, 0))), "seeds": [acc(hit[k]) for k in groups.get(g, [])]}
             for g, h in hit.items() if g in groups or g in ("keyword", "ngram", "teacher")}
    out = {"verdict": v, "chosen": pick, "criteria": c, "table": table}
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ("verdict", "chosen", "criteria")}, indent=1, default=float))
    for g, t in table.items():
        print(g, t["kb"], "KB", "val", t["val"] and round(t["val"], 3), "exam", round(t["mean"], 3), "plain", round(t["plain"], 3), [round(x, 3) for x in t["ci"]], "rules", [round(x, 3) for x in t["rules"]], "seeds", [round(x, 3) for x in t["seeds"]])


if __name__ == "__main__":
    {f.__name__: f for f in (exam, dev, gen, label, train, score)}[sys.argv[1]]()
