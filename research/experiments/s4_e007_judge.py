"""S4-E007: the very small judge taught by Claude Opus 5.6 (labels from `s4_e007_labels.py`).

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E007. Students are trained on Gemma's
labels first and then on Opus's. `dev` tries the recipe on S4-E006's exam, which is spent; `exam` has a new
one written and labelled; `train` and `score` are the registered run.

    PY="conda run --no-capture-output -n py313 python research/experiments/s4_e007_judge.py"
    $PY dev ; $PY exam ; $PY train ; $PY score
"""
from __future__ import annotations

import copy
import json
import math
import pathlib
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import s4_e005_answer_judge as j
import s4_e005_judge as opus
import s4_e005_screen as scr
import s4_e006_judge_sizes as e6

OUT, RULES = e6.OUT.parent / "e007", j.RULES
WIDTHS, SEEDS = (6, 12, 24, 48, 96), (0, 1, 2, 3, 4)


# =============================== data and students ===============================

def data():
    """Gemma's labels on everything Opus did not read, Opus's labels split by hash into training and validation, the characters."""
    op = j.jl(OUT / "opus_practice.jsonl")
    mine = {(r["field"], r["text"]) for r in op}
    gem = [r for r in j.jl(e6.OUT / "teacher_practice.jsonl") if (r["field"], r["text"]) not in mine]
    tr, va = j.split(op)
    cnt = {}
    for r in gem + tr:
        for c in r["text"]:
            cnt[c] = cnt.get(c, 0) + 1
    return gem, tr, va, {c: i + 4 for i, c in enumerate(sorted(c for c, n in cnt.items() if n >= 2))}


def fit(w, seed, stages, va, vocab, even=True):
    """even: yes and no weigh the same within each rule. stages: (rows, epochs, top learning rate); the best epoch on validation, at the end of every stage, goes on to the next."""
    import torch
    import torch.nn.functional as F
    torch.manual_seed(seed)
    net = j.make("gru", w, len(vocab) + 4)
    Y = lambda rows: torch.tensor([[r.get(k, -1.0) for k in RULES] for r in rows], dtype=torch.float32)
    xv, yv, g = torch.tensor(j.encode(va, vocab)), Y(va), torch.Generator().manual_seed(seed)

    def weights(y):
        """One weight for each rule and answer: half the judgements of the rule over the number with that answer."""
        n = torch.stack([((y >= 0) & (y <= .5)).sum(0), (y > .5).sum(0)]).float()
        return n.sum(0) / (2 * n) if even else torch.ones(2, 4)

    def loss(x, y, W):
        m = y >= 0
        return F.binary_cross_entropy_with_logits(net(x)[m], y[m], weight=torch.where(y > .5, W[1], W[0])[m])
    Wv = weights(yv)
    for rows, epochs, lr in stages:
        x_, y_, best, keep = torch.tensor(j.encode(rows, vocab)), Y(rows), 9.0, None
        W = weights(y_)
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=0.05)
        sch = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=epochs * math.ceil(len(x_) / 64), pct_start=0.1)
        for _ in range(epochs):
            net.train()
            for b in torch.randperm(len(x_), generator=g).split(64):
                x = x_[b]
                x = torch.where((torch.rand(x.shape, generator=g) < 0.05) & (x > 3), 3, x)
                opt.zero_grad()
                loss(x, y_[b], W).backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step()
                sch.step()
            net.eval()
            with torch.no_grad():
                v = loss(xv, yv, Wv).item()
            if v < best:
                best, keep = v, copy.deepcopy(net.state_dict())
        net.load_state_dict(keep)
    return net.eval()


def ngram(tr, te, rule):
    """S4-E005's n-gram regression with yes and no weighing the same."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    v = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True)
    m = LogisticRegression(C=10, max_iter=2000, class_weight="balanced").fit(v.fit_transform([r["text"] for r in tr]), [r[rule] > .5 for r in tr])
    return m.predict_proba(v.transform([r["text"] for r in te]))[:, 1]


def stages(gem, tr):
    return [(gem + tr, 15, 2e-3), (tr, 20, 1e-3)]


def run(net, vocab):
    import torch

    def f(rows):
        with torch.no_grad():
            return torch.sigmoid(net(torch.tensor(j.encode(rows, vocab)))).numpy()
    return f


def old_student(w, s):
    import torch
    d = torch.load(e6.OUT / f"student_gru_{w}_{s}.pt")
    net = j.make("gru", w, len(d["vocab"]) + 4)
    net.load_state_dict(d["state"])
    return run(net.eval(), d["vocab"])


def rules(H, Y, i=slice(None)):
    """Balanced accuracy of each rule: the mean of the share right among yes and among no."""
    return np.array([np.mean([H[i][Y[i][:, k] == v, k].mean() for v in (0, 1)]) for k in range(4)])


def target(rows, lab):
    return np.array([[lab[r["id"]].get(q, np.nan) for q in RULES] for r in rows], float)


# =============================== trying the recipe on spent texts ===============================

def dev():
    import torch
    torch.set_num_threads(6)
    gem, tr, va, vocab = data()
    ex = j.jl(e6.OUT / "exam.jsonl")
    Y, Yv = target(ex, json.loads((e6.OUT / "judge_labels.json").read_text())), np.array([[r.get(q, np.nan) for q in RULES] for r in va])
    print("gemma", len(gem), "opus", len(tr), "validation", len(va), "characters", len(vocab), flush=True)

    def show(name, fs):
        a, v = [np.array([rules((f(rows) > .5) == (y > .5), y) for f in fs]) for rows, y in ((ex, Y), (va, Yv))]
        print(name.ljust(26), "spent exam", a.mean().round(4), a.mean(1).round(3), "rules", a.mean(0).round(3), "| validation", v.mean().round(4), flush=True)
    show("keyword", [lambda rows: np.array([[float(j.keyword(q, r["text"])) for q in RULES] for r in rows])])
    for n, d in (("ngram opus", tr), ("ngram gemma+opus", gem + tr), ("ngram gemma+3 opus", gem + 3 * tr)):
        show(n, [lambda rows, d=d: np.stack([j.ngram([r for r in d if q in r], rows, q) for q in RULES], 1)])
    for w in (12, 48):
        show(f"S4-E006 gru {w}", [old_student(w, s) for s in range(3)])
    for n, d in (("ngram opus, even", tr), ("ngram both, even", gem + tr), ("ngram gemma+3 opus, even", gem + 3 * tr)):
        show(n, [lambda rows, d=d: np.stack([ngram([r for r in d if q in r], rows, q) for q in RULES], 1)])
    for w in (6, 12, 24, 48, 96):                       # a first round without even weights also tried Opus's labels alone and Gemma's before them: see the registry
        for even in ((True, False) if w > 48 else (True,)):
            show(f"gru {w} both, then opus" + ", even" * even, [run(fit(w, s, stages(gem, tr), va, vocab, even), vocab) for s in range(3)])


# =============================== the new exam ===============================

WRITERS = ["一位刚入行的股票研究员", "一位管养老金的资产配置经理", "一位做期权波动率的交易员", "一位在银行做外汇销售的人", "一位炒股多年的退休老师", "一位经营工厂、也买一些股票和期货的老板", "一位做信用债的投资经理",
           "一位关注半导体的科技投资人", "一位研究各国央行的经济学家", "一位白天上班、晚上看美股的程序员"]
MODES = {"plain": "要像真人写的：长短不一，有的清楚，有的含糊，有的只是感想；",
         "loose": "这个人记得很随便：大约一半的条目写得不清楚，比如没说是什么东西、没说结果、用了没有数的程度词，或者只写了一句感想；框B也有一半只是笼统的话。自己以为写清楚了，其实别人看不明白。",
         "musing": "这个人常把这里当随手记：框A大约三分之二不是判断，而是当下的感想、对现状的描述、提醒自己的话、打算怎么操作，没有说以后会怎样；其余三分之一才是判断。框B大约一半只是笼统的话。"}


def exam():
    """30 sheets by Opus 5.5 and Sonnet 5.5 in turn; labels by Opus 5.6, two passes, as in S4-E006."""
    d = OUT / "judge"
    d.mkdir(parents=True, exist_ok=True)

    def write(job):
        k, mode = job
        t = (f"设想你是{WRITERS[k]}。你在一个小工具里记录自己的判断，有两个框：\n框A「我的判断」；框B「出现什么情况，我会改变判断」。成真的概率和揭晓日期另外填，所以不必写。\n\n"
             f"请写出你在不同日子里真实会填的内容：框A 24条，框B 9条，互不相干。{MODES[mode]}资产、数据、公司、政策、事件都有。"
             "不要刻意整齐，不要解释。\n只输出一个 JSON 对象：{\"A\": [24个字符串], \"B\": [9个字符串]}。")
        model = ("claude-opus-5-5", "claude-sonnet-5-5")[k % 2]
        return json.loads(re.search(r"\{.*\}", e6.ask(model, "medium", "你按要求写短句，只输出要求的 JSON。", t, d / f"write_{mode}_{k}.json"), re.S).group(0))
    jobs = [(k, m) for m in MODES for k in range(len(WRITERS))]
    with ThreadPoolExecutor(3) as ex:
        W = list(ex.map(write, jobs))
    used = {j.norm(r["text"]) for p in (e6.OLD / "exam.jsonl", e6.OUT / "exam.jsonl", OUT / "picked.jsonl", e6.OUT / "teacher_practice.jsonl") for r in j.jl(p)}
    used |= {t[0] for t in scr.SAY + scr.SAY2 + scr.CHANGE + scr.CHANGE2}
    rows = []
    for field, key, each in (("say", "A", 20), ("change", "B", 6)):
        for s, ((k, mode), w) in enumerate(zip(jobs, W)):
            keep = [t for t in dict.fromkeys(map(j.norm, w[key])) if t not in used and len(t) <= j.MAXLEN][:each]
            assert len(keep) == each, (k, mode, key, len(keep))
            used |= set(keep)
            rows += [{"id": f"{field[0]}{s:02d}{i:02d}", "field": field, "text": t, "writer": k, "mode": mode} for i, t in enumerate(keep)]
    (OUT / "exam.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    todo = []
    for p in (1, 2):
        for field in ("say", "change"):
            part = [r for r in rows if r["field"] == field]
            random.Random(p).shuffle(part)
            todo += [(p, part[s:s + 15], d / f"pass{p}_{field}_{s // 15:02d}.json", field) for s in range(0, len(part), 15)]

    def label(job):
        p, part, path, field = job
        a = json.loads(re.search(r"\{.*\}", e6.ask(opus.MODEL, opus.EFFORT, opus.CMD[-1], opus.prompt(field, part), path), re.S).group(0))
        assert set(a) == {r["id"] for r in part}, path
        return p, a
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(label, todo))
    P = {p: {i: v for q, a in res if q == p for i, v in a.items()} for p in (1, 2)}
    lab = {r["id"]: {q: v for q, v in P[1][r["id"]].items() if v is not None and v == P[2][r["id"]][q]} for r in rows}
    (OUT / "judge_labels.json").write_text(json.dumps(lab, indent=1))
    print("exam", len(rows), j.sha((OUT / "exam.jsonl").read_text()))
    for q in RULES:
        v = [x[q] for x in lab.values() if q in x]
        print(q, "kept", len(v), "of", sum(q in P[1][r["id"]] for r in rows), "yes", sum(v), "no", len(v) - sum(v))



# =============================== the registered run ===============================

def prereg_sha():
    t = j.REGISTRY.read_text()
    s = t.index("## S4-E007 ")
    return j.sha(t[s:t.index("### VERDICT", s)])


def train():
    """Gemma's answers on the new exam, for reference; baselines; students, rounded to one byte a weight."""
    import torch
    torch.set_num_threads(6)
    rec = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prereg_sha256": prereg_sha(), "script_sha256": j.sha(pathlib.Path(__file__).read_text()),
           "labels_script_sha256": j.sha((pathlib.Path(__file__).parent / "s4_e007_labels.py").read_text()), "exam_sha256": j.sha((OUT / "exam.jsonl").read_text()),
           "practice_sha256": j.sha((OUT / "opus_practice.jsonl").read_text()), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)
    gem, tr, va, vocab = data()
    ex, Yv = j.jl(OUT / "exam.jsonl"), np.array([[r.get(q, np.nan) for q in RULES] for r in va])
    rep, pred = {"n_gemma": len(gem), "n_opus": len(tr), "n_val": len(va), "vocab": len(vocab), "models": {}}, {}

    def add(name, f, extra=None):
        pv = f(va)
        rep["models"][name] = {**(extra or {}), "val": float(rules((pv > .5) == (Yv > .5), Yv).mean())}
        pred[name] = f(ex).tolist()
        print(name, rep["models"][name], flush=True)
        (OUT / "train_report.json").write_text(json.dumps(rep, indent=1))
        (OUT / "exam_predictions.json").write_text(json.dumps(pred))

    T = scr.Teacher("gemma12")
    G = np.zeros((len(ex), 4))
    for k, q in enumerate(RULES):
        at = [i for i, r in enumerate(ex) if r["field"] == ("change" if q == "change" else "say")]
        G[at, k] = j.label_all(T, q, [ex[i]["text"] for i in at])
    pred["gemma12"] = G.tolist()
    del T
    add("keyword", lambda rows: np.array([[float(j.keyword(q, r["text"])) for q in RULES] for r in rows]))
    for n, d in (("ngram_opus", tr), ("ngram_both", gem + tr), ("ngram_both3", gem + 3 * tr)):
        add(n, lambda rows, d=d: np.stack([ngram([r for r in d if q in r], rows, q) for q in RULES], 1))
    for w in e6.WIDTHS["gru"]:
        for s in e6.SEEDS:
            add(f"old_{w}_{s}", old_student(w, s))
    for w in WIDTHS:
        for s in SEEDS:
            t0 = time.time()
            net = fit(w, s, stages(gem, tr), va, vocab)
            size = e6.to_bytes(net)
            torch.save({"state": net.state_dict(), "vocab": vocab, "width": w}, OUT / f"student_{w}_{s}.pt")
            add(f"new_{w}_{s}", run(net, vocab), {"params": sum(p.numel() for p in net.parameters()), "bytes": size, "seconds": round(time.time() - t0)})


def score():
    ex, rep = j.jl(OUT / "exam.jsonl"), json.loads((OUT / "train_report.json").read_text())
    pred = {n: np.array(p) for n, p in json.loads((OUT / "exam_predictions.json").read_text()).items()}
    Y = target(ex, json.loads((OUT / "judge_labels.json").read_text()))
    groups = {n: [n] for n in pred if not n.startswith(("old_", "new_"))} | {f"{a}_{w}": [f"{a}_{w}_{s}" for s in ss] for a, ws, ss in (("old", e6.WIDTHS["gru"], e6.SEEDS), ("new", WIDTHS, SEEDS)) for w in ws}
    hit = {g: np.mean([(pred[k] > .5) == (Y > .5) for k in ks], 0) for g, ks in groups.items()}       # mean of the seeds' accuracies, not of their answers
    acc = lambda h, i=slice(None): float(rules(h, Y, i).mean())
    by = [np.array([i for i, r in enumerate(ex) if r["field"] == f]) for f in ("say", "change")]
    rng = np.random.default_rng(0)
    bs = [np.concatenate([rng.choice(v, len(v)) for v in by]) for _ in range(5000)]
    diff = lambda a, b: [acc(hit[a]) - acc(hit[b]), *np.quantile([acc(hit[a], i) - acc(hit[b], i) for i in bs], [.025, .975]).tolist()]
    val = {g: float(np.mean([rep["models"][k]["val"] for k in ks])) for g, ks in groups.items() if g != "gemma12"}
    pick = next(w for w in WIDTHS if val[f"new_{w}"] >= max(val[f"new_{x}"] for x in WIDTHS) - 0.01)
    me, old = f"new_{pick}", f"old_{max(pick, 12)}"

    def sure(g, c):
        """Share of judgements with at least c for one answer; share right among those yes, and among those no; mean of the seeds."""
        o, ok = [], ~np.isnan(Y)
        for k in groups[g]:
            yes, no = ok & (pred[k] >= c), ok & (pred[k] <= 1 - c)
            o.append([(yes | no).sum() / ok.sum(), (Y[yes] == 1).mean(), (Y[no] == 0).mean()])
        return np.mean(o, 0).tolist()
    simple = max((n for n in groups if n.startswith(("keyword", "ngram"))), key=lambda n: acc(hit[n]))
    a, r, seeds, do, ds, s9 = acc(hit[me]), rules(hit[me], Y), [acc((pred[k] > .5) == (Y > .5)) for k in groups[me]], diff(me, old), diff(me, simple), sure(me, .9)
    size = max(rep["models"][k]["bytes"] for k in groups[me])
    c = {"1_reliable": {"value": [a, seeds, r.tolist()], "pass": a >= .90 and min(seeds) >= .88 and r.min() >= .82, "refuted": a < .87},
         "2_better_teacher": {"value": [old, *do], "pass": do[0] >= .02 and do[1] > 0, "refuted": do[0] <= 0},
         "3_beats_simple": {"value": [simple, *ds], "pass": ds[0] >= .01 and ds[1] > 0, "refuted": ds[0] <= 0},
         "4_sure_no": {"value": s9, "pass": s9[2] >= .90 and s9[0] >= .60},
         "5_small": {"value": size, "pass": size <= 1_000_000}}
    v = "ACCEPT" if all(x["pass"] for x in c.values()) else "REJECT" if c["1_reliable"]["refuted"] or c["2_better_teacher"]["refuted"] else "MONITOR"
    table = {g: {"kb": round(np.mean([rep["models"].get(k, {}).get("bytes", 0) for k in ks]) / 1000), "val": val.get(g), "mean": acc(hit[g]), "ci": np.quantile([acc(hit[g], i) for i in bs], [.025, .975]).tolist(), "rules": rules(hit[g], Y).tolist(),
                 "plain": float(np.mean(np.nanmean(np.where(np.isnan(Y), np.nan, hit[g]), 0))), "seeds": [acc((pred[k] > .5) == (Y > .5)) for k in ks], "sure_90": sure(g, .9)} for g, ks in groups.items()}
    slices = {f"{key}={x}": {g: acc(hit[g], np.array([i for i, r in enumerate(ex) if f(r) == x])) for g in (me, simple, "gemma12")}
              for key, f, xs in (("mode", lambda r: r["mode"], MODES), ("writer", lambda r: ("opus", "sonnet")[r["writer"] % 2], ("opus", "sonnet"))) for x in xs}
    out = {"verdict": v, "chosen": me, "criteria": c, "table": table, "slices": slices}
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ("verdict", "chosen", "criteria", "slices")}, indent=1, default=float))
    for g, x in table.items():
        print(g, x["kb"], "KB", "val", x["val"] and round(x["val"], 3), "exam", round(x["mean"], 4), np.round(x["ci"], 3), "rules", np.round(x["rules"], 3), "seeds", np.round(x["seeds"], 3), "sure", np.round(x["sure_90"], 3))


if __name__ == "__main__":
    {"dev": dev, "exam": exam, "train": train, "score": score}[sys.argv[1]]()
