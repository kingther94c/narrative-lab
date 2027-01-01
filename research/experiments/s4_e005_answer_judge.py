"""S4-E005: can a model small enough for a web page judge whether a written market judgement is complete?

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E005. Rules and teacher prompt:
`s4_e005_screen.py`. The teacher (Gemma 4 12B, local) writes practice sentences and labels them with
probabilities; character-level students learn those probabilities. The exam is a separate set of texts
labelled by Claude Opus 5.6 (`s4_e005_judge.py`), which sees no other model's answer.

    PY="conda run --no-capture-output -n py313 python research/experiments/s4_e005_answer_judge.py"
    $PY gen ; $PY label ; $PY train ; $PY score
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import re
import sys
import time

import numpy as np

import s4_e005_screen as scr

OUT = scr.OUT
REGISTRY = pathlib.Path(__file__).resolve().parents[1] / "registry/experiment_registry.md"
RULES = ("obj", "dir", "settle", "change")
SAYR = RULES[:3]
SEEDS = (0, 1, 2)
SIZES = {"small": 64, "large": 160}           # hidden widths; parameter counts are reported
ARCHS = ("gru", "transformer")
MAXLEN = 64

TOPICS = ("美国国债收益率 日本国债 德国国债 收益率曲线 信用利差 美元指数 欧元 日元 英镑 人民币 巴西雷亚尔 墨西哥比索 印度卢比 韩元 澳元 瑞郎 黄金 白银 原油 天然气 铜 铁矿石 大豆 比特币 "
          "标普500 纳斯达克 罗素2000 沪深300 恒生指数 日经225 欧洲股市 印度股市 VIX波动率 美联储 欧洲央行 日本央行 英国央行 中国央行 CPI通胀 非农就业 失业率 GDP 零售销售 PMI 进出口 房价 "
          "英伟达 苹果 特斯拉 微软 银行股 半导体 医药公司 能源公司 消费公司 公司财报 公司指引 并购 选举 关税 财政预算 地缘冲突 OPEC 发债计划").split()
KINDS = [
    "点名具体的东西，并说清楚会涨还是会跌，不用任何程度词",
    "点名具体的东西，并写出具体的数字门槛或区间",
    "点名具体的东西，说某件具体的事会发生或不会发生",
    "点名具体的东西，但结果用没有数的程度词，比如大涨、承压、偏弱、不错、有点、看好",
    "点名具体的东西，但只说它重要、值得关注、贵或便宜、有风险，不说以后会怎样",
    "不点名任何具体东西，只笼统地说市场、行情、板块或经济以后会怎样",
    "不点名任何具体东西，也不说结果，只是感想或提醒",
    "两样具体的东西相比，谁会更强，或者差距会变大还是变小",
    "带「可能」「大概率」「我觉得」，再加一句简短的理由，结果说得清楚",
    "带一句简短的理由，但结果说得含糊",
]
CKINDS = [
    "写出某个数据到了某个具体的数", "写出某个价位被突破或跌破", "写出某个央行、政府或机构做了某个决定", "写出某家公司或某个国家做了某件事",
    "只笼统地说情况变了、逻辑错了、基本面恶化", "只笼统地说数据不好、情绪变差、有利空",
]
KINDS += [KINDS[0], KINDS[1], KINDS[2], KINDS[7]]          # the settleable kinds twice: a trial run had only a fifth of them
STYLES = ["像随手记在手机上的，不超过12个字", "口语，像语音输入，可以有「呃」「就是」或者少个标点，不超过20个字", "交易员之间说话的写法，不超过15个字", "一句完整的短句，不超过20个字，不写理由",
          "最多25个字", "省略主语，很随意，不超过12个字"]


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def jl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")]


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


# =============================== practice sentences ===============================

def gen(n_say=896, n_change=240, batch=16):
    import mlx.core as mx
    from mlx_lm import batch_generate
    from mlx_lm.sample_utils import make_sampler
    T = scr.Teacher("gemma12")
    rng = random.Random(5)
    mx.random.seed(5)
    jobs = []
    for i in range(n_say + n_change):
        say = i < n_say
        kind = (KINDS if say else CKINDS)[i % len(KINDS if say else CKINDS)]
        tp, st = rng.sample(TOPICS, 3), rng.choice(STYLES)
        what = "一个做宏观投资的人写下的市场判断" if say else "一个做宏观投资的人写的「出现什么情况，我会改变判断」"
        jobs.append(("say" if say else "change", f"写8条不同的中文短句，每条是{what}。\n要求：{kind}。\n写法：{st}。\n可以参考的话题：{'、'.join(tp)}，也可以换别的。"
                     "\n每条一行，不编号，不加引号，不解释。8条的句式要尽量不一样。"))
    path = OUT / "practice.jsonl"
    done = len(jl(path)) if path.exists() else 0
    with open(path, "a", encoding="utf-8") as f:
        for s in range(done, len(jobs), batch):
            t0 = time.time()
            r = batch_generate(T.model, T.tok, [T.encode(j[1]) for j in jobs[s:s + batch]], max_tokens=400, sampler=make_sampler(temp=1.0, top_p=0.95))
            for (field, pr), txt in zip(jobs[s:s + batch], r.texts):
                f.write(json.dumps({"field": field, "prompt": pr, "raw": txt}, ensure_ascii=False) + "\n")
            f.flush()
            mx.clear_cache()
            print("gen", s + batch, "of", len(jobs), round(time.time() - t0, 1), "s", flush=True)


def practice():
    """Unique lines, without any text of the screen sets or the exam."""
    held = {norm(t[0]) for t in scr.SAY + scr.SAY2 + scr.CHANGE + scr.CHANGE2} | {norm(r["text"]) for r in exam()}
    seen, rows = set(), []
    for r in jl(OUT / "practice.jsonl"):
        for ln in r["raw"].splitlines():
            ln = norm(re.sub(r"^\s*(\d+[.、)]|[-*•])\s*", "", ln)).strip("「」“”\"")
            if 3 <= len(ln) <= MAXLEN and "<" not in ln and re.search(r"[一-鿿]", ln) and ln not in held and (r["field"], ln) not in seen:
                seen.add((r["field"], ln))
                rows.append({"field": r["field"], "text": ln})
    return rows


# =============================== teacher labels ===============================

def label_all(T, rule, texts, batch=32):
    """scr.Teacher.p_yes with the shared start of the prompt computed once."""
    from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
    mx = T.mx
    enc = [T.encode(scr.prompt(rule, t)) for t in texts]
    k = 0
    while all(len(e) > k + 1 and e[k] == enc[0][k] for e in enc):
        k += 1
    cache = make_prompt_cache(T.model)
    mx.eval(T.model(mx.array([enc[0][:k]] * batch), cache=cache))
    order, res = sorted(range(len(enc)), key=lambda i: len(enc[i])), [None] * len(enc)
    for s in range(0, len(order), batch):
        idx = order[s:s + batch]
        full = idx + [idx[-1]] * (batch - len(idx))
        n = max(len(enc[i]) for i in full) - k
        lg = T.model(mx.array([enc[i][k:] + [0] * (n - len(enc[i]) + k) for i in full]), cache=cache)
        last = mx.stack([lg[q, len(enc[i]) - k - 1] for q, i in enumerate(full)]).astype(mx.float32)
        d = (last[:, T.yes[0]] - last[:, T.no[0]]).tolist()
        assert trim_prompt_cache(cache, n) == n
        for q, i in enumerate(idx):
            res[i] = 1 / (1 + math.exp(-d[q]))
    return res


def label():
    T = scr.Teacher("gemma12")
    old = json.loads((OUT / "screen_gemma12.json").read_text())["check"]["rows"]
    for r in RULES:                                                         # the cached path agrees with the plain one
        a = [x for x in old if x["rule"] == r]
        b = label_all(T, r, [x["text"] for x in a])
        flips = sum((x["p"] > .5) != (p > .5) for x, p in zip(a, b))
        print("cache check", r, "flips", flips, "max gap", round(max(abs(x["p"] - p) for x, p in zip(a, b)), 3), flush=True)
        assert flips <= 1
    sets = {"practice": practice(), "exam": exam()}
    for name, rows in sets.items():
        for field, rules in (("say", SAYR), ("change", ("change",))):
            part = [r for r in rows if r["field"] == field]
            for rule in rules:
                t0 = time.time()
                for r, p in zip(part, label_all(T, rule, [r["text"] for r in part])):
                    r[rule] = round(p, 5)
                print("label", name, rule, len(part), "yes", round(np.mean([r[rule] > .5 for r in part]), 3), round(time.time() - t0), "s", flush=True)
        with open(OUT / f"teacher_{name}.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


# =============================== baselines without a network ===============================

NAMES = (r"收益率|国债|美债|德债|日债|利差|曲线|美元|欧元|日元|英镑|人民币|雷亚尔|比索|卢比|韩元|澳元|加元|瑞郎|里拉|兰特|黄金|白银|金价|原油|油价|布油|WTI|天然气|铜|铝|铁矿|大豆|玉米|比特币|以太坊|BTC|"
         r"标普|纳指|纳斯达克|道指|罗素|沪深|上证|恒生|恒指|日经|DAX|KOSPI|Nifty|VIX|联储|央行|ECB|BOJ|OPEC|CPI|PCE|PPI|GDP|PMI|ISM|非农|失业|初请|零售销售|出口|进口|房价|"
         r"英伟达|苹果|特斯拉|微软|亚马逊|谷歌|Meta|台积电|高盛|摩根|[A-Z]{2,5}|\d+年期|大选|选举|议会|国会|财政部|法案|协议|关税")
MOVES = (r"涨|跌|升|降|高于|低于|超过|不到|突破|跌破|站上|站稳|回到|守住|收在|之间|以上|以下|跑赢|跑输|走强|走弱|变强|变弱|变陡|走平|走阔|收窄|会|将|不会|转正|转负|反弹|回落|看好|看空|看多|承压|偏|强势|疲软")
VAGUE = (r"大涨|大跌|暴|大幅|明显|显著|不错|承压|偏强|偏弱|偏鹰|偏鸽|看好|看空|看多|有点|一点|一些|强势|疲软|走强|走弱|较大|不少|很多|很高|很低|撑不住|稳得住|可观|难看|好起来|温和|略|稍")
FIRM = (r"\d|降息|加息|突破|跌破|升破|宣布|通过|否决|签|提前|推迟|上调|下调|辞职|停火|干预|增产|减产|违约|召回|发布|投票")


def keyword(rule, t):
    f = lambda p: bool(re.search(p, t))
    if rule == "obj":
        return f(NAMES)
    if rule == "dir":
        return f(MOVES)
    if rule == "settle":
        return f(NAMES) and f(MOVES) and not f(VAGUE)
    return f(FIRM)


def ngram(tr, te, rule):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    v = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True)
    m = LogisticRegression(C=10, max_iter=2000).fit(v.fit_transform([r["text"] for r in tr]), [r[rule] > .5 for r in tr])
    return m.predict_proba(v.transform([r["text"] for r in te]))[:, 1]


# =============================== students ===============================

def split(rows):
    """By hash of the text: 10% validation."""
    va = [r for r in rows if int(sha(r["text"])[:8], 16) % 10 == 0]
    return [r for r in rows if int(sha(r["text"])[:8], 16) % 10 != 0], va


def make(arch, d, vocab):
    import torch
    import torch.nn as nn

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.emb, self.drop = nn.Embedding(vocab, d, padding_idx=0), nn.Dropout(0.2)
            if arch == "gru":
                self.body = nn.GRU(d, d, 1, batch_first=True, bidirectional=True)
            else:
                self.pos = nn.Parameter(torch.randn(MAXLEN + 1, d) * 0.02)
                self.body = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 2 * d, 0.2, "gelu", batch_first=True, norm_first=True), 2, enable_nested_tensor=False)
            self.head = nn.Linear(2 * d if arch == "gru" else d, 4)

        def forward(self, x):
            m = x != 0
            h = self.drop(self.emb(x))
            if arch == "gru":
                n = nn.utils.rnn.pack_padded_sequence(h, m.sum(1).cpu(), batch_first=True, enforce_sorted=False)
                h = nn.utils.rnn.pad_packed_sequence(self.body(n)[0], batch_first=True, total_length=x.shape[1])[0]
            else:
                h = self.body(h + self.pos[:x.shape[1]], src_key_padding_mask=~m)
            h = h.masked_fill(~m[..., None], -1e4).max(1).values
            return self.head(self.drop(h))
    return Net()


def encode(rows, vocab):
    """First position says which box the text came from; unknown characters share one id."""
    x = np.zeros((len(rows), MAXLEN + 1), np.int64)
    for i, r in enumerate(rows):
        ids = [1 if r["field"] == "say" else 2] + [vocab.get(c, 3) for c in r["text"][:MAXLEN]]
        x[i, :len(ids)] = ids
    return x


def fit(arch, size, seed, tr, va, vocab, epochs=40):
    import torch
    import torch.nn.functional as F
    torch.manual_seed(seed)
    net = make(arch, SIZES[size], len(vocab) + 4)
    Y = lambda rows: torch.tensor([[r.get(k, -1.0) for k in RULES] for r in rows], dtype=torch.float32)
    xt, yt, xv, yv = torch.tensor(encode(tr, vocab)), Y(tr), torch.tensor(encode(va, vocab)), Y(va)

    def loss(x, y):
        m = y >= 0
        return F.binary_cross_entropy_with_logits(net(x)[m], y[m])
    opt = torch.optim.AdamW(net.parameters(), lr=2e-3, weight_decay=0.05)
    steps = epochs * math.ceil(len(xt) / 64)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps, pct_start=0.1)
    g, best, keep = torch.Generator().manual_seed(seed), 9.0, None
    for _ in range(epochs):
        net.train()
        for b in torch.randperm(len(xt), generator=g).split(64):
            x = xt[b]
            x = torch.where((torch.rand(x.shape, generator=g) < 0.05) & (x > 3), 3, x)          # some characters become unknown
            opt.zero_grad()
            loss(x, yt[b]).backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            sch.step()
        net.eval()
        with torch.no_grad():
            v = loss(xv, yv).item()
        if v < best:
            best, keep = v, {k: t.clone() for k, t in net.state_dict().items()}
    net.load_state_dict(keep)
    return net.eval(), best


def prereg_sha():
    t = REGISTRY.read_text()
    s = t.index("## S4-E005 ")
    return sha(t[s:t.index("### VERDICT", s)])


def train():
    import torch
    torch.set_num_threads(6)
    rec = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prereg_sha256": prereg_sha(), "script_sha256": sha(pathlib.Path(__file__).read_text()),
           "exam_sha256": sha((OUT / "exam.jsonl").read_text()), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)
    tr, va = split(jl(OUT / "teacher_practice.jsonl"))
    chars = {}
    for r in tr:
        for c in r["text"]:
            chars[c] = chars.get(c, 0) + 1
    vocab = {c: i + 4 for i, c in enumerate(sorted(c for c, n in chars.items() if n >= 2))}
    ex = jl(OUT / "teacher_exam.jsonl")
    mine = [{"field": "say" if r != "change" else "change", "text": t, "rule": r, "y": y}
            for r, t, y in scr.dev_rows() + scr.dev_rows(scr.SAY2, scr.CHANGE2)]
    rep, pred = {"n_train": len(tr), "n_val": len(va), "vocab": len(vocab), "models": {}}, {}
    va_acc = lambda P, rows: {k: float(np.mean([(P[i, j] > .5) == (r[k] > .5) for i, r in enumerate(rows) if k in r])) for j, k in enumerate(RULES)}
    my_acc = lambda P: {k: float(np.mean([(P[i, j] > .5) == bool(r["y"]) for i, r in enumerate(mine) if r["rule"] == k])) for j, k in enumerate(RULES)}

    def add(name, f, extra):
        pv, pm, pe = f(va), f(mine), f(ex)
        rep["models"][name] = {**extra, "val_vs_teacher": va_acc(pv, va), "screen_vs_mine": my_acc(pm)}
        pred[name] = pe.tolist()
        m = rep["models"][name]
        print(name, extra, "val", round(np.mean(list(m["val_vs_teacher"].values())), 3), "screen", {k: round(v, 3) for k, v in m["screen_vs_mine"].items()}, flush=True)
    add("keyword", lambda rows: np.array([[float(keyword(k, r["text"])) for k in RULES] for r in rows]), {})
    add("ngram", lambda rows: np.stack([ngram([r for r in tr if k in r], rows, k) for k in RULES], 1), {})
    for arch in ARCHS:
        for size in SIZES:
            for seed in SEEDS:
                net, best = fit(arch, size, seed, tr, va, vocab)

                def f(rows):
                    with torch.no_grad():
                        return torch.sigmoid(net(torch.tensor(encode(rows, vocab)))).numpy()
                add(f"{arch}_{size}_{seed}", f, {"val_loss": best, "params": sum(p.numel() for p in net.parameters())})
                torch.save({"state": net.state_dict(), "vocab": vocab}, OUT / f"student_{arch}_{size}_{seed}.pt")
    (OUT / "train_report.json").write_text(json.dumps(rep, indent=1))
    (OUT / "exam_predictions.json").write_text(json.dumps(pred))


# =============================== the exam ===============================

def exam():
    return jl(OUT / "exam.jsonl")


def score():
    """Reference labels: judge_labels.json, {id: {rule: 0 or 1}}; a rule left out was unsettled."""
    own = json.loads((OUT / "judge_labels.json").read_text())
    ex, pred = jl(OUT / "teacher_exam.jsonl"), json.loads((OUT / "exam_predictions.json").read_text())
    rep = json.loads((OUT / "train_report.json").read_text())
    pred["teacher"] = [[r.get(k, 0.0) for k in RULES] for r in ex]
    groups = {f"{a}_{s}": [f"{a}_{s}_{i}" for i in SEEDS] for a in ARCHS for s in SIZES}
    for g, m in groups.items():
        pred[g] = np.mean([pred[k] for k in m], 0).tolist()                 # one model ships; the mean is not used for judging
    loss = {g: np.mean([rep["models"][k]["val_loss"] for k in m]) for g, m in groups.items()}
    pick = min(groups, key=loss.get)
    ship = min(groups[pick], key=lambda k: rep["models"][k]["val_loss"])
    ok = lambda name: {k: np.array([np.nan if own[r["id"]].get(k) is None else float((pred[name][i][j] > .5) == bool(own[r["id"]][k])) for i, r in enumerate(ex)])
                       for j, k in enumerate(RULES)}
    acc = lambda o, idx=slice(None): float(np.mean([np.nanmean(o[k][idx]) for k in RULES]))
    res = {n: {"mean": acc(ok(n)), **{k: float(np.nanmean(v)) for k, v in ok(n).items()}} for n in pred if n not in groups}
    S, K, T = ok(ship), ok("keyword"), ok("teacher")
    rng = np.random.default_rng(0)
    say = np.array([i for i, r in enumerate(ex) if r["field"] == "say"])
    chg = np.array([i for i, r in enumerate(ex) if r["field"] == "change"])
    bs = [np.concatenate([rng.choice(say, len(say)), rng.choice(chg, len(chg))]) for _ in range(5000)]
    diff = lambda a, b: [acc(a) - acc(b), *np.quantile([acc(a, i) - acc(b, i) for i in bs], [.025, .975]).tolist()]
    dk, dt = diff(S, K), diff(T, S)
    c = {"1_teacher": {"value": res["teacher"]["mean"], "pass": res["teacher"]["mean"] >= .90},
         "2_student": {"value": res[ship], "pass": res[ship]["mean"] >= .85 and min(res[ship][k] for k in RULES) >= .75, "refuted": res[ship]["mean"] < .75},
         "3_beats_keywords": {"value": dk, "pass": dk[0] >= .03 and dk[1] > 0, "refuted": dk[0] <= 0},
         "4_near_teacher": {"value": dt, "pass": dt[0] <= .05, "refuted": dt[0] > .15},
         "5_small": {"value": rep["models"][ship]["params"], "pass": rep["models"][ship]["params"] <= 2_000_000}}
    p = [c[k]["pass"] for k in c]
    v = "VOID" if not p[0] else "ACCEPT" if all(p) else "REJECT" if c["2_student"]["refuted"] or c["3_beats_keywords"]["refuted"] else "MONITOR"
    out = {"verdict": v, "shipped": ship, "criteria": c, "accuracy": res}
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    {"gen": gen, "label": label, "train": train, "score": score}[sys.argv[1]]()
