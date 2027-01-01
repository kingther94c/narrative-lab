"""S4-E005, step 0 (engineering, no hypothesis): which local model can label short Chinese judgements?

A small judge for the "true ledger" form of a learning game: the player writes a market judgement and,
optionally, what would change their mind. The judge only says whether the text is complete enough to be
settled, never whether the view is right. The rules are in RULES. SAY/CHANGE (60 texts) and
SAY2/CHANGE2 (42) were written and labelled by the assistant that wrote this script; the owner has not checked
them. The rules were reworded once after the first 60 were read; the other 42 check the rewording. Each candidate
teacher answers each rule with a yes/no probability, read from its next-token distribution.

    conda run --no-capture-output -n py313 python research/experiments/s4_e005_screen.py qwen9|gemma12
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

OUT = pathlib.Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/s4/e005")
MODELS = {"qwen9": "mlx-community/Qwen3.5-9B-MLX-4bit", "gemma12": "mlx-community/gemma-4-12B-it-4bit"}
HUB = pathlib.Path("/Volumes/Seagate Backup Plus Drive/DATA/huggingface")

RULES = {
    "obj": ("只看这句话提到的东西：有没有一个叫得出名字的、能查到数值或结果的东西？\n"
            "算有：某个资产、利率、利差、汇率、商品、指数、公司、经济数据、央行决定、选举。\n"
            "不算：市场、行情、经济、政策、风险资产、某类股票这种笼统的说法，或者没说是什么。\n"
            "只问有没有点名。后面的结果说得含糊，或者根本没说结果，也照样算有。",
            [("下周五，美国10年期收益率收得比今天高", 1), ("市场接下来会比较难做", 0), ("欧元有点麻烦", 1), ("风险资产还有上涨空间", 0),
             ("特斯拉的交付量值得盯着", 1), ("消费股会跑输", 0), ("白银长期看好", 1), ("油价大幅走高", 1)]),
    "dir": ("只看结果：这句话有没有说以后会怎样？\n"
            "算有：会涨、会跌、变强、变弱、高于或低于某个数、落在某个区间、跑赢、某件事会发生或不会发生。说得含糊、带「可能」、东西笼统，也照样算有。\n"
            "不算：只说值得关注、有风险、不确定、要看数据、很重要、便宜或贵，没有说以后会怎样。",
            [("黄金月底前会跌破4000", 1), ("美元指数值得重点关注", 0), ("日本央行大概率不加息", 1), ("油价走势要看OPEC怎么说", 0),
             ("欧元表现会不错", 1), ("消费股跑输大盘", 1), ("白银长期看好", 1), ("港股估值不贵", 0)]),
    "settle": ("到了揭晓那天，两个不认识的人去查，能不能得出同样的「成真」或「没成真」？\n"
               "能，要同时满足：点名了具体的东西；说了结果；结果不带没有数的程度词。\n"
               "只说涨、跌、高、低、变陡、走阔、跑赢，不带程度词，就当作和写下那天比，算能。某件事发生或不发生，算能。\n"
               "不能：东西笼统（市场、某类股票）；没有说结果；带了大涨、大幅、明显、不错、承压、偏强、看好、走弱一些、有点这种没有数的程度词。\n"
               "「可能」「大概率」不影响，因为概率另外填。没写日期也不影响，因为揭晓日期另外填。",
               [("标普500到月底比今天高", 1), ("英伟达会大涨", 0), ("美联储9月降息25个基点", 1), ("人民币短期承压", 0), ("铝价会跌，需求不行", 1),
                ("消费股跑输大盘", 0), ("德债收益率会往下走", 1), ("央行这次不动", 1), ("5年和30年利差走平", 1), ("白银长期看好", 0)]),
    "change": ("这段话写的是「出现什么情况，我会改变判断」。里面有没有写出一个具体的、到时候看得出有没有发生的情况？\n"
               "算有：某个数据到了某个数、某个价位被突破、某个机构做了某个决定、某家公司或某个国家做了某件事。\n"
               "不算：情况变了、逻辑不成立、基本面恶化、看错了、有新信息、数据不好这种笼统的说法。",
               [("核心CPI环比超过0.4%", 1), ("基本面发生变化", 0), ("美联储突然降息", 1), ("走势和我想的不一样", 0), ("央行扩大买债规模", 1), ("通胀升到3.5%", 1), ("流动性变差", 0)]),
}
# text, (obj, dir, settle)
SAY = [
    ("下周五美国2年期收益率会低于今天", 1, 1, 1), ("美债收益率会往上走", 1, 1, 1), ("联储这次会议按兵不动", 1, 1, 1),
    ("特斯拉下个季度交付量超过48万辆", 1, 1, 1), ("感觉最近行情不太好", 0, 0, 0), ("布油月底在70到80之间", 1, 1, 1),
    ("日元有点危险", 1, 0, 0), ("AI板块会继续强势", 0, 1, 0), ("沪深300年底前站上5000点", 1, 1, 1),
    ("市场低估了通胀的风险", 0, 0, 0), ("苹果财报很关键", 1, 0, 0), ("苹果财报后股价明显走强", 1, 1, 0),
    ("欧洲央行6月会降息", 1, 1, 1), ("英镑兑美元收在1.30上方", 1, 1, 1), ("美元可能会弱一点", 1, 1, 0),
    ("核心PCE同比不高于2.8%", 1, 1, 1), ("要看下周非农的数据", 1, 0, 0), ("银行股跑赢大盘", 0, 1, 0),
    ("KBW银行指数这个月跑赢标普500", 1, 1, 1), ("铜会涨，中国补库存", 1, 1, 1), ("经济软着陆", 0, 1, 0),
    ("美国二季度GDP环比年化为负", 1, 1, 1), ("VIX月底前至少有一天收在30以上", 1, 1, 1), ("波动会上来", 0, 1, 0),
    ("巴西雷亚尔表现不错", 1, 1, 0), ("比特币这周收盘比上周低", 1, 1, 1), ("仓位要控制好", 0, 0, 0),
    ("信用利差大幅走阔", 1, 1, 0), ("美国高收益债利差年底前超过400个基点", 1, 1, 1), ("英伟达营收指引低于市场预期", 1, 1, 1),
    ("黄金还是长期看好", 1, 1, 0), ("中国7月出口同比转负", 1, 1, 1), ("政策这块还有很大不确定性", 0, 0, 0),
    ("10年期和2年期利差会变陡", 1, 1, 1), ("韩国央行今年不会再降息", 1, 1, 1), ("恒生科技估值便宜", 1, 0, 0),
    ("澳洲联储下次开会偏鹰", 1, 1, 0), ("天然气价格下周五高于3美元", 1, 1, 1), ("高盛会上调标普的目标价", 1, 1, 1),
    ("大选之后市场会有一波反弹", 0, 1, 0),
]
# written after the rules were reworded and before either model saw them: the check on the rewording
SAY2 = [
    ("加拿大央行下周降息", 1, 1, 1), ("瑞郎会升值", 1, 1, 1), ("高盛二季度每股收益高过去年同期", 1, 1, 1), ("整体偏谨慎", 0, 0, 0),
    ("周期股下半年会好起来", 0, 1, 0), ("大豆明显走低", 1, 1, 0), ("日经225月底收在42000以上", 1, 1, 1), ("台积电不便宜", 1, 0, 0),
    ("印度卢比还得再跌一点", 1, 1, 0), ("ISM制造业回到50以上", 1, 1, 1), ("利率这边得小心", 0, 0, 0), ("甲骨文下周五收盘比今天低", 1, 1, 1),
    ("新兴市场会有资金流入", 0, 1, 0), ("法国政府信任投票过不了", 1, 1, 1), ("墨西哥比索稳得住", 1, 1, 0), ("初请失业金人数升破25万", 1, 1, 1),
    ("以太坊跑输比特币", 1, 1, 1), ("长端利率的供给压力需要关注", 0, 0, 0), ("微软大概率会涨，云业务加速", 1, 1, 1), ("英国通胀数据周三公布", 1, 0, 0),
    ("意大利和德国10年期利差收窄", 1, 1, 1), ("铁矿石可能撑不住", 1, 1, 0), ("机构都在减仓", 0, 0, 0), ("联储主席下次讲话会提到资产负债表", 1, 1, 1),
    ("小盘股这波会补涨", 0, 1, 0), ("罗素2000这个月跑赢标普500", 1, 1, 1), ("亚马逊基本面很扎实", 1, 0, 0), ("土耳其里拉年底前跌破45", 1, 1, 1),
    ("美国零售销售环比增长不到0.2%", 1, 1, 1), ("油价会冲得很高", 1, 1, 0),
]
CHANGE2 = [
    ("初请连续三周超过26万", 1), ("大环境变了", 0), ("日本央行提前加息", 1), ("我低估了风险", 0), ("英伟达推迟新品发布", 1), ("成交量不配合", 0),
    ("10年期收在4.8%以上", 1), ("通胀重新抬头", 0), ("众议院否决预算案", 1), ("行情走得太快", 0), ("中国公布新的刺激方案", 1), ("市场不认这个逻辑", 0),
]
CHANGE = [
    ("收益率跌破4%", 1), ("如果逻辑被证伪", 0), ("非农连续两个月低于5万", 1), ("宏观环境恶化", 0), ("OPEC宣布增产", 1),
    ("市场情绪逆转的话", 0), ("公司下调全年指引", 1), ("有重大利空", 0), ("美元兑日元跌到145以下", 1), ("数据不及预期", 0),
    ("失业率升到4.6%", 1), ("我的假设不对了", 0), ("鲍威尔在记者会上说考虑加息", 1), ("出现黑天鹅", 0), ("标普收盘跌破200日均线", 1),
    ("资金面收紧", 0), ("财政部把长债发行量提高", 1), ("技术形态走坏", 0), ("俄乌签停火协议", 1), ("再观察一下", 0),
]


def prompt(rule: str, text: str) -> str:
    q, ex = RULES[rule]
    shots = "\n".join(f"「{t}」→ {'是' if y else '否'}" for t, y in ex)
    return f"{q}\n\n例子：\n{shots}\n\n现在判断这一句，只回答「是」或「否」。\n「{text}」→"


class Teacher:
    def __init__(self, name):
        sys.path.insert(0, str(pathlib.Path.home() / "git_projects/learning_ai"))
        import mlx.core as mx
        from mlx_lm import load
        self.mx = mx
        snap = next((HUB / f"models--{MODELS[name].replace('/', '--')}" / "snapshots").iterdir())
        self.rev = snap.name
        self.model, self.tok = load(str(snap))
        ids = lambda c: self.tok.encode(c, add_special_tokens=False)
        self.yes, self.no = ids("是"), ids("否")
        assert len(self.yes) == len(self.no) == 1

    def encode(self, text):
        kw = {"add_generation_prompt": True, "tokenize": True, "enable_thinking": False}
        return list(self.tok.apply_chat_template([{"role": "user", "content": text}], **kw))

    def p_yes(self, prompts, batch=16):
        """P(是) / (P(是) + P(否)) for each prompt; also the mass the two answers hold together."""
        mx, out = self.mx, []
        enc = [self.encode(p) for p in prompts]
        order = sorted(range(len(enc)), key=lambda i: len(enc[i]))
        res = [None] * len(enc)
        for s in range(0, len(order), batch):
            idx = order[s:s + batch]
            n = max(len(enc[i]) for i in idx)
            x = mx.array([enc[i] + [0] * (n - len(enc[i])) for i in idx])          # right padding: causal, so harmless
            lg = self.model(x)
            last = mx.stack([lg[k, len(enc[i]) - 1] for k, i in enumerate(idx)]).astype(mx.float32)
            lp = last - mx.logsumexp(last, axis=-1, keepdims=True)
            a, b = lp[:, self.yes[0]].tolist(), lp[:, self.no[0]].tolist()
            for k, i in enumerate(idx):
                res[i] = (1 / (1 + math.exp(b[k] - a[k])), math.exp(a[k]) + math.exp(b[k]))
        return res


def dev_rows(say=None, change=None):
    rows = [(r, t, y) for t, *ys in (say or SAY) for r, y in zip(("obj", "dir", "settle"), ys)]
    return rows + [("change", t, y) for t, y in (change or CHANGE)]


def main():
    name = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    T = Teacher(name)
    out = {"model": MODELS[name], "revision": T.rev}
    for part, rows in (("dev", dev_rows()), ("check", dev_rows(SAY2, CHANGE2))):
        t1 = time.time()
        ps = T.p_yes([prompt(r, t) for r, t, _ in rows])
        rec = [{"rule": r, "text": t, "y": y, "p": p, "mass": m} for (r, t, y), (p, m) in zip(rows, ps)]
        acc = {r: [sum((x["p"] > .5) == bool(x["y"]) for x in rec if x["rule"] == r), sum(x["rule"] == r for x in rec)] for r in RULES}
        out[part] = {"accuracy": acc, "seconds": time.time() - t1, "rows": rec}
        print(name, part, acc, round(time.time() - t1, 1), "s", "min mass", round(min(x["mass"] for x in rec), 3))
        for x in rec:
            if (x["p"] > .5) != bool(x["y"]):
                print("  miss", x["rule"], x["text"], "mine", x["y"], "model", round(x["p"], 2))
    (OUT / f"screen_{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
