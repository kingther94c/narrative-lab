"""S4-E002: a small Transformer taught to smaller students of other architectures.

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E002.

Two tasks with known best answers: `regime` (track a hidden state; S4-E001's process) and `recall`
(look a key up in the context). Students are a Transformer, a GRU and a Mamba-style selective
linear recurrence, matched in parameters at three sizes, trained alone or taught by the
Transformer teacher, on a small and a full training set.

  teachers   train the recall teachers (the regime teachers are S4-E001's three models)
  tune       choose each student's learning rate on validation data (model seed 99)
  students   train and score every student
  report     check the criteria

Synthetic data only; PyTorch on the CPU. Outputs go to `s4/e002/` on the data drive.

    conda run -n py313 python research/experiments/s4_e002_cross_arch_distill.py all
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from multiprocessing import get_context

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import s4_e001_regime_probe as e1

OUT = e1.OUT.parent / "e002"
TASKS = ("regime", "recall")
ARCHS = ("transformer", "gru", "ssm")
BUDGETS = (50000, 12500, 3000)        # about 1/4, 1/16 and 1/67 of the teacher
DATA = {"small": 512, "full": 16384}
SEEDS = (0, 1, 2)
LRS = (1e-3, 3e-3, 1e-2)
STEPS, BATCH, WD, EVAL_EVERY = 2560, 128, 0.01, 128
ALPHA, TEMP = 0.5, 2.0                # weight on the teacher; softmax temperature (recall only)
SEED_OF = {"train": 11, "val": 12, "test": 14}
N_OF = {"train": 16384, "val": 1024, "test": 2048}
NKEY, NVAL, PAIRS = 32, 16, 16        # recall: 16 distinct keys of 32, values of 16
QPOS = np.arange(2 * PAIRS, 4 * PAIRS, 2)


# =============================== data ===============================

def gen_recall(n, seed):
    """k v k v ... then q a q a ...: each stored key is asked once, in a new order."""
    rng = np.random.default_rng(seed)
    keys = np.argsort(rng.random((n, NKEY)), 1)[:, :PAIRS]
    vals = rng.integers(0, NVAL, (n, PAIRS))
    order = np.argsort(rng.random((n, PAIRS)), 1)
    row = np.arange(n)[:, None]
    tok = np.empty((n, 4 * PAIRS), dtype=np.int64)
    tok[:, 0:2 * PAIRS:2], tok[:, 1:2 * PAIRS:2] = keys, NKEY + vals
    tok[:, 2 * PAIRS::2], tok[:, 2 * PAIRS + 1::2] = keys[row, order], NKEY + vals[row, order]
    return tok


@lru_cache(None)
def data(task, split):
    n, s = N_OF[split], SEED_OF[split]
    if task == "regime":
        return torch.tensor(e1.generate(n, s)[0], dtype=torch.float32)
    return torch.tensor(gen_recall(n, s + 100))


@lru_cache(None)
def refs():
    """Pooled AR(1) fitted on train, and the oracle's moment-matched Gaussian, both on test."""
    xtr, _ = e1.generate(N_OF["train"], SEED_OF["train"])
    x, _ = e1.generate(N_OF["test"], SEED_OF["test"])
    c = np.polyfit(xtr[:, :-1].ravel(), xtr[:, 1:].ravel(), 1)
    sd = (xtr[:, 1:] - np.polyval(c, xtr[:, :-1])).std()
    ar = float(-e1._lognorm(x[:, 1:], np.polyval(c, x[:, :-1]), sd).mean())
    return ar, float(e1.oracle_forecast(x, e1.forward_filter(x))[3].mean())


# =============================== models ===============================

def sinusoid(t, d):
    p = torch.arange(t)[:, None] * torch.exp(-math.log(10000.0) * torch.arange(0, d, 2) / d)
    return torch.stack([p.sin(), p.cos()], -1).reshape(t, -1)[:, :d]


class TBlock(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.h = heads
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv, self.proj = nn.Linear(d, 3 * d), nn.Linear(d, d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x):
        b, t, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).view(b, t, 3, self.h, d // self.h).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(a.transpose(1, 2).reshape(b, t, d))
        return x + self.mlp(self.ln2(x))


class SBlock(nn.Module):
    """Mamba-style: gated, short causal convolution, diagonal recurrence with an input-set decay."""
    N = 4

    def __init__(self, d):
        super().__init__()
        e, r = 2 * d, max(1, d // 4)
        self.ln, self.inp, self.out = nn.LayerNorm(d), nn.Linear(d, 2 * e), nn.Linear(e, d)
        self.conv = nn.Conv1d(e, e, 4, groups=e, padding=3)
        self.dt = nn.Sequential(nn.Linear(e, r, bias=False), nn.Linear(r, e))
        self.logA = nn.Parameter(torch.log(torch.arange(1, self.N + 1).float()).repeat(e, 1))
        self.C = nn.Parameter(torch.randn(e, self.N) / self.N ** 0.5)
        with torch.no_grad():         # decay times spread from about 1 to 100 steps
            dt = torch.exp(torch.rand(e) * math.log(100) - math.log(100))
            self.dt[1].bias.copy_(torch.log(torch.expm1(dt)))

    def forward(self, x):
        u, g = self.inp(self.ln(x)).chunk(2, -1)
        u = F.silu(self.conv(u.transpose(1, 2))[..., :x.shape[1]].transpose(1, 2))
        a = torch.exp(-F.softplus(self.dt(u))[..., None] * self.logA.exp())
        b = (1 - a) * u[..., None]
        h, hs = torch.zeros_like(b[:, 0]), []
        for at, bt in zip(a.unbind(1), b.unbind(1)):
            h = torch.addcmul(bt, at, h)
            hs.append(h)
        y = (torch.stack(hs, 1) * self.C).sum(-1)
        return x + self.out(y * F.silu(g))


class Net(nn.Module):
    def __init__(self, task, arch, d, layers=2, heads=2):
        super().__init__()
        self.task, self.arch = task, arch
        self.inp = nn.Linear(1, d) if task == "regime" else nn.Embedding(NKEY + NVAL, d)
        if arch == "gru":
            self.body = nn.GRU(d, d, layers, batch_first=True)
        else:
            self.body = nn.ModuleList([TBlock(d, heads) if arch == "transformer" else SBlock(d) for _ in range(layers)])
        self.lnf = nn.LayerNorm(d)
        self.head = nn.Linear(d, 2 if task == "regime" else NVAL)
        self.register_buffer("pos", sinusoid(e1.T, d), persistent=False)

    def forward(self, x):
        h = self.inp(x[..., None] if self.task == "regime" else x)
        if self.arch == "gru":
            h = h + self.body(h)[0]
        else:
            if self.arch == "transformer":
                h = h + self.pos[:x.shape[1]]
            for b in self.body:
                h = b(h)
        return self.head(self.lnf(h))


def nparams(m):
    return sum(p.numel() for p in m.parameters())


@lru_cache(None)
def width(task, arch, budget):
    """The width whose parameter count is closest to the budget (even for two attention heads)."""
    return min(range(4, 130, 2 if arch == "transformer" else 1), key=lambda d: abs(nparams(Net(task, arch, d)) - budget))


def state_floats(task, arch, d, layers=2):
    """Numbers carried from step to step at the end of a sequence."""
    t = e1.T if task == "regime" else 4 * PAIRS
    return {"transformer": 2 * layers * d * t, "gru": layers * d, "ssm": layers * 2 * d * (SBlock.N + 3)}[arch]


# =============================== training ===============================

def split_xy(task, xb):
    if task == "regime":
        return xb[:, :-1], xb[:, 1:]
    return xb[:, :-1], xb[:, QPOS + 1] - NKEY


def hard_loss(task, out, y):
    if task == "regime":
        return e1.gauss_nll(out[..., 0], out[..., 1], y).mean()
    return F.cross_entropy(out[:, QPOS].flatten(0, 1), y.flatten())


def soft_loss(task, out, t):
    if task == "regime":
        ms, ls, mt, lt = out[..., 0], out[..., 1], t[..., 0], t[..., 1]
        return (ls - lt + ((2 * lt).exp() + (mt - ms) ** 2) / (2 * (2 * ls).exp()) - 0.5).mean()
    s, t = out[:, QPOS].flatten(0, 1) / TEMP, t[:, QPOS].flatten(0, 1) / TEMP
    return F.kl_div(s.log_softmax(-1), t.log_softmax(-1), reduction="batchmean", log_target=True) * TEMP ** 2


def evaluate(task, model, x):
    """Mean hard loss, and accuracy for recall."""
    loss, hit, n = 0.0, 0.0, 0
    with torch.no_grad():
        for s in range(0, len(x), 512):
            i, y = split_xy(task, x[s:s + 512])
            o = model(i)
            loss += hard_loss(task, o, y).item() * len(i)
            if task == "recall":
                hit += (o[:, QPOS].argmax(-1) == y).float().mean().item() * len(i)
            n += len(i)
    return loss / n, hit / n


def teacher(task, seed):
    if task == "regime":
        m = e1.load_model(seed)
        return lambda x: torch.stack(m(x)[:2], -1)
    m = Net("recall", "transformer", 64, layers=4, heads=4)
    m.load_state_dict(torch.load(OUT / f"teacher_recall_{seed}.pt"))
    return m.eval().requires_grad_(False)


def fit(task, model, x, lr, seed, teach=None):
    xv = data(task, "val")
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=WD)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=STEPS, pct_start=0.05)
    g = torch.Generator().manual_seed(seed)
    soft = None
    if teach is not None:
        with torch.no_grad():
            soft = torch.cat([teach(split_xy(task, b)[0]) for b in x.split(512)])
    best, state, perm = (math.inf, 0), None, torch.empty(0, dtype=torch.long)
    for step in range(1, STEPS + 1):
        if len(perm) < BATCH:
            perm = torch.randperm(len(x), generator=g)
        idx, perm = perm[:BATCH], perm[BATCH:]
        i, y = split_xy(task, x[idx])
        o = model(i)
        loss = hard_loss(task, o, y)
        if soft is not None:
            loss = (1 - ALPHA) * loss + ALPHA * soft_loss(task, o, soft[idx])
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        if step % EVAL_EVERY == 0:
            v = evaluate(task, model, xv)[0]
            if v < best[0]:
                best, state = (v, step), {k: t.clone() for k, t in model.state_dict().items()}
    if state is not None:
        model.load_state_dict(state)
    return best


def score(task, loss, acc):
    """Share of the best possible improvement: regime, of AR(1) to oracle; recall, accuracy."""
    if task == "recall":
        return acc
    ar, orc = refs()
    return (ar - loss) / (ar - orc)


def job(kind, task, arch, budget, dat, mode, lr, seed):
    torch.set_num_threads(1)
    t0 = time.time()
    d = 64 if kind == "teacher" else width(task, arch, budget)
    torch.manual_seed(1000 + seed)
    m = Net(task, arch, d, layers=4, heads=4) if kind == "teacher" else Net(task, arch, d)
    best, step = fit(task, m, data(task, "train")[:DATA[dat]], lr, seed,
                     teacher(task, seed) if mode == "distilled" else None)
    r = dict(kind=kind, task=task, arch=arch, budget=budget, data=dat, mode=mode, lr=lr, seed=seed, width=d,
             params=nparams(m), state=state_floats(task, arch, d, 4 if kind == "teacher" else 2), val_loss=best, best_step=step)
    if kind != "tune":                # test data is never scored while tuning
        r["test_loss"], r["test_acc"] = evaluate(task, m, data(task, "test"))
        r["score"] = score(task, r["test_loss"], r["test_acc"])
    if kind == "teacher":
        torch.save(m.state_dict(), OUT / f"teacher_recall_{seed}.pt")
    r["seconds"] = round(time.time() - t0, 1)
    return r


def run_jobs(jobs, path, workers):
    """Run jobs not yet in the file, appending each result as it lands."""
    key = lambda r: (r["kind"], r["task"], r["arch"], r["budget"], r["data"], r["mode"], r["lr"], r["seed"])
    done = {key(r) for r in read(path)}
    todo = [j for j in jobs if j not in done]
    print(f"{path.name}: {len(todo)} of {len(jobs)} to run", flush=True)
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as ex, open(path, "a") as f:
        for k, fu in enumerate(as_completed([ex.submit(job, *j) for j in todo]), 1):
            r = fu.result()
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(k, r["kind"], r["task"], r["arch"], r["budget"], r["data"], r["mode"], r["lr"], r["seed"],
                  f"val {r['val_loss']:.4f} score {r.get('score', float('nan')):.4f} step {r['best_step']} {r['seconds']}s", flush=True)
    return read(path)


def read(path):
    return [json.loads(s) for s in path.read_text().splitlines()] if path.exists() else []


def best_lr(tune):
    out = {}
    for t in TASKS:
        for a in ARCHS:
            for b in BUDGETS:
                rs = [r for r in tune if (r["task"], r["arch"], r["budget"]) == (t, a, b)]
                out[t, a, b] = min(rs, key=lambda r: r["val_loss"])["lr"]
    return out


# =============================== report ===============================

def report():
    st, te = read(OUT / "students.jsonl"), read(OUT / "teachers.jsonl")
    S = {(r["task"], r["arch"], r["budget"], r["data"], r["mode"], r["seed"]): r["score"] for r in st}
    teach = {"recall": [r["score"] for r in te], "regime": []}
    x = data("regime", "test").numpy().astype(np.float64)
    for s in SEEDS:
        teach["regime"].append(score("regime", float(e1.eval_nll(e1.load_model(s), x)[0].mean()), 0))
    m = lambda *k: float(np.mean([S[(*k, s)] for s in SEEDS]))
    gain = {t: {d: {a: [float(np.mean([S[t, a, b, d, "distilled", s] - S[t, a, b, d, "alone", s] for b in BUDGETS]))
                        for s in SEEDS] for a in ARCHS} for d in DATA} for t in TASKS}
    b3, b16 = BUDGETS[2], BUDGETS[1]
    c2 = max(m("regime", a, b3, "full", "alone") for a in ARCHS[1:]) - m("regime", "transformer", b3, "full", "alone")
    avg = {a: np.mean([m("recall", a, b, "full", "alone") for b in BUDGETS]) for a in ARCHS}
    c3 = float(avg["transformer"] - max(avg["gru"], avg["ssm"]))
    g = gain["regime"]["small"]
    c5 = float(np.mean(teach["regime"]) - max(m("regime", a, b16, "full", "distilled") for a in ARCHS[1:]))
    crit = {
        "1_teachers": {"regime": teach["regime"], "recall": teach["recall"], "pass": min(teach["regime"] + teach["recall"]) >= 0.95},
        "2_tracking": {"value": c2, "pass": c2 >= 0.02, "refuted": c2 <= -0.02},
        "3_recall": {"value": c3, "pass": c3 >= 0.10, "refuted": c3 < 0.02},
        "4_distillation": {"gru": g["gru"], "ssm": g["ssm"], "transformer": g["transformer"],
                           "pass": all(np.mean(g[a]) >= 0.02 and min(g[a]) > 0 for a in ("gru", "ssm")),
                           "refuted": all(np.mean(g[a]) <= 0 for a in ("gru", "ssm"))},
        "5_small_and_close": {"value": c5, "pass": c5 <= 0.03, "refuted": c5 > 0.10}}
    others = [c for k, c in crit.items() if k != "1_teachers"]
    n = sum(c["pass"] for c in others)
    v = ("VOID" if not crit["1_teachers"]["pass"] else "ACCEPT" if n == 4 else "ACCEPT WITH SCOPE LIMIT" if n == 3
         else "REJECT" if sum(c["refuted"] for c in others) >= 2 else "MONITOR")
    table = [dict(task=t, arch=a, budget=b, data=d, mode=o, mean=m(t, a, b, d, o), seeds=[S[t, a, b, d, o, s] for s in SEEDS])
             for t in TASKS for d in DATA for b in BUDGETS for a in ARCHS for o in ("alone", "distilled")]
    size = {f"{r['task']} {r['arch']} {r['budget']}": [r["width"], r["params"], r["state"]] for r in st}
    out = {"refs": refs(), "criteria": crit, "verdict": v, "gain": gain, "table": table, "width_params_state": size}
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({"refs": refs(), "criteria": crit, "verdict": v, "gain": gain, "size": size}, indent=1, default=float))
    for t in TASKS:
        for d in DATA:
            for b in BUDGETS:
                print(t, d, b, {a: (round(100 * m(t, a, b, d, "alone"), 1), round(100 * m(t, a, b, d, "distilled"), 1)) for a in ARCHS})


def prereg_sha():
    t = e1.REGISTRY.read_text()
    s = t.index("## S4-E002 ")
    return hashlib.sha256(t[s:t.index("### VERDICT", s)].encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["teachers", "tune", "students", "report", "all"])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"command": " ".join(sys.argv), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": prereg_sha(), "script_sha256": e1.sha256_file(pathlib.Path(__file__)), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    if a.cmd in ("teachers", "all"):
        run_jobs([("teacher", "recall", "transformer", 0, "full", "alone", 1e-3, s) for s in SEEDS], OUT / "teachers.jsonl", a.workers)
    if a.cmd in ("tune", "all"):
        run_jobs([("tune", t, r, b, "full", "alone", lr, 99) for t in TASKS for r in ARCHS for b in BUDGETS for lr in LRS],
                 OUT / "tune.jsonl", a.workers)
    if a.cmd in ("students", "all"):
        lr = best_lr(read(OUT / "tune.jsonl"))
        print({" ".join(map(str, k)): v for k, v in lr.items()}, flush=True)
        run_jobs([("student", t, r, b, d, o, lr[t, r, b], s) for s in SEEDS for t in TASKS for d in DATA for b in BUDGETS
                  for r in ARCHS for o in ("alone", "distilled")], OUT / "students.jsonl", a.workers)
    if a.cmd in ("report", "all"):
        report()


if __name__ == "__main__":
    main()
