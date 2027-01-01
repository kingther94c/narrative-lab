"""S4-E001: does a small Transformer trained only to forecast hold the hidden regime, and use it?

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E001. This script:

  data       generate the four sequence sets (train, validation, probe-train, test) and the oracle
  train      train the forecaster for one model seed (PyTorch, CPU), keep the best checkpoint
  probe      freeze it, extract activations of every layer, fit linear probes and all baselines
  intervene  swap and ablate the regime subspace, with random controls
  report     check the six criteria and write the verdict summary
  all        every step, for the seeds given

Outputs go to `s4/e001/` on the data drive. Synthetic data only: clean by construction.

    conda run -n py313 python research/experiments/s4_e001_regime_probe.py all --seeds 0 1 2
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import platform
import sys
import time

import numpy as np
import sklearn
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

REPO = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/s4/e001")
REGISTRY = REPO / "research/registry/experiment_registry.md"

# ---- the process (fixed by the pre-registration) ----
K = 3
MU = np.array([0.0, 0.0, 0.8])
PHI = np.array([0.9, -0.6, 0.2])
SIG = np.array([0.3, 0.6, 1.2])
STAY = 0.97
T = 128
W = 32                      # probe window; probe rows are 0-based positions 31..126 (1-based 32..127)
ROWS = np.arange(W - 1, T - 1)
INT_ROWS = np.arange(W - 1, T - 2)   # intervention rows, 1-based 32..126
SETS = {"train": (16384, 1), "val": (1024, 2), "probe": (1024, 3), "test": (2048, 4)}
TRANS = np.full((K, K), (1 - STAY) / (K - 1))
np.fill_diagonal(TRANS, STAY)
SD0 = SIG / np.sqrt(1 - PHI ** 2)

# ---- the model ----
D, H, L, DFF = 64, 4, 4, 256
EPOCHS, BATCH, LR, WD = 20, 128, 1e-3, 0.01
CS = [0.01, 0.1, 1.0, 10.0]
LAYERS = ["L0", "L1", "L2", "L3", "L4", "Lf"]


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prereg_sha() -> str:
    """SHA-256 of the S4-E001 entry from its heading to the 'Result: not yet run.' line."""
    lines = REGISTRY.read_text().splitlines(keepends=True)
    start = next(i for i, s in enumerate(lines) if s.startswith("## S4-E001"))
    out = []
    for s in lines[start:]:
        out.append(s)
        if s.startswith("- **Result:**"):
            break
    return hashlib.sha256("".join(out).encode()).hexdigest()


# =============================== data and oracle ===============================

def generate(n: int, seed: int):
    rng = np.random.default_rng(seed)
    z = np.empty((n, T), dtype=np.int64)
    x = np.empty((n, T))
    z[:, 0] = rng.integers(0, K, n)
    x[:, 0] = MU[z[:, 0]] + SD0[z[:, 0]] * rng.standard_normal(n)
    for i in range(1, T):
        switch = rng.random(n) > STAY
        step = rng.integers(1, K, n)
        z[:, i] = np.where(switch, (z[:, i - 1] + step) % K, z[:, i - 1])
        k = z[:, i]
        x[:, i] = MU[k] + PHI[k] * (x[:, i - 1] - MU[k]) + SIG[k] * rng.standard_normal(n)
    return x, z


def _lognorm(v, m, s):
    return -0.5 * np.log(2 * np.pi) - np.log(s) - 0.5 * ((v - m) / s) ** 2


def _lse(a, axis):
    mx = a.max(axis=axis, keepdims=True)
    return (mx + np.log(np.exp(a - mx).sum(axis=axis, keepdims=True))).squeeze(axis)


def forward_filter(x):
    """Exact P(z_i | x_0..i), shape (n, T, K)."""
    n = x.shape[0]
    logP = np.log(TRANS)
    post = np.empty((n, T, K))
    lp = np.log(1.0 / K) + _lognorm(x[:, :1], MU, SD0)
    lp -= _lse(lp, 1)[:, None]
    post[:, 0] = np.exp(lp)
    for i in range(1, T):
        prior = _lse(lp[:, :, None] + logP[None], 1)
        mean = MU + PHI * (x[:, i - 1, None] - MU)
        lp = prior + _lognorm(x[:, i, None], mean, SIG)
        lp -= _lse(lp, 1)[:, None]
        post[:, i] = np.exp(lp)
    return post


def oracle_forecast(x, post):
    """Oracle predictive for x_{i+1}, i = 0..T-2: mixture NLL, moment-matched mean and sd, NLL."""
    pz = post[:, :-1] @ TRANS                           # P(z_{i+1} | x_0..i)
    m = MU + PHI * (x[:, :-1, None] - MU)               # component means
    y = x[:, 1:]
    mix_nll = -_lse(np.log(pz + 1e-300) + _lognorm(y[..., None], m, SIG), 2)
    mean = (pz * m).sum(-1)
    var = (pz * (SIG ** 2 + m ** 2)).sum(-1) - mean ** 2
    mm_nll = -_lognorm(y, mean, np.sqrt(var))
    return mix_nll, mean, np.sqrt(var), mm_nll


def cmd_data(_args):
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, (n, seed) in SETS.items():
        x, z = generate(n, seed)
        post = forward_filter(x)
        np.savez_compressed(OUT / f"data_{name}.npz", x=x.astype(np.float32), z=z,
                            post=post.astype(np.float32))
        summary[name] = {"n": n, "seed": seed, "regime_share": np.bincount(z.ravel(), minlength=K).tolist(),
                         "switches_per_seq": float((np.diff(z, axis=1) != 0).sum(1).mean())}
    (OUT / "data_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def load(name):
    d = np.load(OUT / f"data_{name}.npz")
    return d["x"].astype(np.float64), d["z"], d["post"].astype(np.float64)


# =============================== model ===============================

class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(D), nn.LayerNorm(D)
        self.qkv, self.proj = nn.Linear(D, 3 * D), nn.Linear(D, D)
        self.mlp = nn.Sequential(nn.Linear(D, DFF), nn.GELU(), nn.Linear(DFF, D))

    def forward(self, h):
        b, t, _ = h.shape
        q, k, v = self.qkv(self.ln1(h)).view(b, t, 3, H, D // H).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        h = h + self.proj(a.transpose(1, 2).reshape(b, t, D))
        return h + self.mlp(self.ln2(h))


class Forecaster(nn.Module):
    def __init__(self):
        super().__init__()
        self.inp = nn.Linear(1, D)
        self.pos = nn.Parameter(torch.randn(T, D) * 0.02)
        self.blocks = nn.ModuleList([Block() for _ in range(L)])
        self.lnf = nn.LayerNorm(D)
        self.head = nn.Linear(D, 2)

    def forward(self, x, hook=None, collect=False):
        """x: (b, t). hook(name, h) -> h replaces the residual at that layer. Returns mean, log sd."""
        acts = {}
        h = self.inp(x[..., None]) + self.pos[: x.shape[1]]
        names = ["L0"] + [f"L{j + 1}" for j in range(L)]
        for j in range(L + 1):
            if j > 0:
                h = self.blocks[j - 1](h)
            if hook is not None:
                h = hook(names[j], h)
            if collect:
                acts[names[j]] = h
        hf = self.lnf(h)
        if hook is not None:
            hf = hook("Lf", hf)
        if collect:
            acts["Lf"] = hf
        out = self.head(hf)
        return out[..., 0], out[..., 1], acts


def gauss_nll(mean, logsd, y):
    return 0.5 * math.log(2 * math.pi) + logsd + 0.5 * ((y - mean) * torch.exp(-logsd)) ** 2


def make_model(seed):
    torch.manual_seed(seed)
    return Forecaster()


def eval_nll(model, x, hook=None, bs=512):
    """Per-position NLL of x_{i+1}, i = 0..T-2, shape (n, T-1); plus predicted mean and log sd."""
    model.eval()
    nll, mu, ls = [], [], []
    with torch.no_grad():
        for s in range(0, len(x), bs):
            xb = torch.tensor(x[s:s + bs], dtype=torch.float32)
            m, l, _ = model(xb[:, :-1], hook=hook)
            nll.append(gauss_nll(m, l, xb[:, 1:]).numpy())
            mu.append(m.numpy())
            ls.append(l.numpy())
    return np.concatenate(nll), np.concatenate(mu), np.concatenate(ls)


def cmd_train(args):
    torch.set_num_threads(args.threads)
    xtr, _, _ = load("train")
    xva, _, _ = load("val")
    for seed in args.seeds:
        d = OUT / f"seed{seed}"
        d.mkdir(parents=True, exist_ok=True)
        model = make_model(seed)
        torch.save(model.state_dict(), d / "init.pt")
        opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD)
        steps = EPOCHS * (len(xtr) // BATCH)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
        g = torch.Generator().manual_seed(seed)
        xt = torch.tensor(xtr, dtype=torch.float32)
        best, log = float("inf"), []
        t0 = time.time()
        for ep in range(EPOCHS):
            model.train()
            perm = torch.randperm(len(xt), generator=g)
            tot = 0.0
            for s in range(0, len(xt) - BATCH + 1, BATCH):
                xb = xt[perm[s:s + BATCH]]
                m, l, _ = model(xb[:, :-1])
                loss = gauss_nll(m, l, xb[:, 1:]).mean()
                opt.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
                sched.step()
                tot += loss.item()
            vn = float(eval_nll(model, xva)[0].mean())
            log.append({"epoch": ep + 1, "train_nll": tot / (len(xt) // BATCH), "val_nll": vn,
                        "seconds": round(time.time() - t0, 1)})
            print(f"seed {seed} epoch {ep + 1}: train {log[-1]['train_nll']:.4f} val {vn:.4f} "
                  f"({log[-1]['seconds']}s)", flush=True)
            if vn < best:
                best = vn
                torch.save(model.state_dict(), d / "model.pt")
        (d / "train_log.json").write_text(json.dumps({"best_val_nll": best, "epochs": log,
                                                       "n_params": sum(p.numel() for p in model.parameters())},
                                                      indent=1))


def load_model(seed, which="model.pt"):
    m = make_model(seed)
    m.load_state_dict(torch.load(OUT / f"seed{seed}" / which))
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    return m


def activations(model, x, bs=256):
    """Activations of every layer at the probe rows: dict name -> (n, len(ROWS), D)."""
    out = {n: [] for n in LAYERS}
    with torch.no_grad():
        for s in range(0, len(x), bs):
            xb = torch.tensor(x[s:s + bs, :-1], dtype=torch.float32)
            _, _, acts = model(xb, collect=True)
            for n in LAYERS:
                out[n].append(acts[n][:, ROWS].numpy())
    return {n: np.concatenate(v) for n, v in out.items()}


# =============================== probes ===============================

def raw_features(x):
    """Per probe row: x_t; the window; the window plus squares and lag-1 products."""
    win = np.stack([x[:, i - W + 1:i + 1] for i in ROWS], 1)          # (n, rows, W)
    quad = np.concatenate([win, win ** 2, win[..., 1:] * win[..., :-1]], -1)
    return {"raw_x_t": win[..., -1:], "raw_window": win, "raw_quadratic": quad}


def probe_rows(n, seed=0, per=40):
    rng = np.random.default_rng(seed)
    return np.stack([rng.choice(len(ROWS), per, replace=False) for _ in range(n)])


def take(feat, idx):
    """feat (n, rows, f) at idx (n, per) -> (n*per, f), with the sequence id of each row."""
    n, per = idx.shape
    return feat[np.arange(n)[:, None], idx].reshape(n * per, -1), np.repeat(np.arange(n), per)


def flat(feat):
    n, r, f = feat.shape
    return feat.reshape(n * r, f), np.repeat(np.arange(n), r)


def fit_probe(Xtr, ytr, gtr, seed=0):
    """Choose C on an 80/20 split by sequence, refit on all. Returns model, chosen C, val CE."""
    rng = np.random.default_rng(seed)
    seqs = np.unique(gtr)
    val = set(rng.choice(seqs, len(seqs) // 5, replace=False).tolist())
    vm = np.array([g in val for g in gtr])
    best = None
    for C in CS:
        p = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=3000))
        p.fit(Xtr[~vm], ytr[~vm])
        ce = log_loss(ytr[vm], p.predict_proba(Xtr[vm]), labels=list(range(K)))
        if best is None or ce < best[1]:
            best = (C, ce)
    p = make_pipeline(StandardScaler(), LogisticRegression(C=best[0], max_iter=3000)).fit(Xtr, ytr)
    return p, best[0], best[1]


def score(proba, y, g):
    pred = proba.argmax(1)
    correct = pred == y
    per_seq = np.bincount(g, weights=correct) / np.bincount(g)
    return {"acc": float(correct.mean()), "bal_acc": float(balanced_accuracy_score(y, pred)),
            "ce": float(log_loss(y, np.clip(proba, 1e-12, 1), labels=list(range(K)))),
            "_per_seq": per_seq}


def boot_diff(a, b, n=2000, seed=0):
    """95% interval of mean(a - b) over test sequences, resampling sequences."""
    rng = np.random.default_rng(seed)
    d = a - b
    idx = rng.integers(0, len(d), (n, len(d)))
    m = d[idx].mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def cmd_probe(args):
    xp, zp, _ = load("probe")
    xs, zs, posts = load("test")
    idx = probe_rows(len(xp))
    ytr, gtr = take(zp[:, ROWS, None], idx)
    ytr = ytr.ravel()
    yte, gte = flat(zs[:, ROWS, None])
    yte = yte.ravel()
    res_common = {}
    # oracle on the test rows
    po, _ = flat(posts[:, ROWS])
    res_common["oracle"] = score(po, yte, gte)
    res_common["majority_rate"] = float(np.bincount(yte, minlength=K).max() / len(yte))
    # raw baselines and their PCA
    rp, rs = raw_features(xp), raw_features(xs)
    for name in rp:
        Xtr, _ = take(rp[name], idx)
        Xte, _ = flat(rs[name])
        p, C, vce = fit_probe(Xtr, ytr, gtr)
        res_common[name] = score(p.predict_proba(Xte), yte, gte) | {"C": C, "val_ce": vce}
        if name != "raw_x_t":
            pca = PCA(8, random_state=0).fit(Xtr)
            p, C, vce = fit_probe(pca.transform(Xtr), ytr, gtr)
            res_common[f"pca8_{name}"] = score(p.predict_proba(pca.transform(Xte)), yte, gte) | {"C": C, "val_ce": vce}
    for seed in args.seeds:
        d = OUT / f"seed{seed}"
        res = {"common": res_common}
        for tag, which in [("trained", "model.pt"), ("untrained", "init.pt")]:
            model = load_model(seed, which)
            ap, as_ = activations(model, xp), activations(model, xs)
            res[tag] = {}
            for n in LAYERS:
                Xtr, _ = take(ap[n], idx)
                Xte, _ = flat(as_[n])
                p, C, vce = fit_probe(Xtr, ytr, gtr)
                r = score(p.predict_proba(Xte), yte, gte) | {"C": C, "val_ce": vce}
                pca = PCA(8, random_state=0).fit(Xtr)
                pp, C8, vce8 = fit_probe(pca.transform(Xtr), ytr, gtr)
                r8 = score(pp.predict_proba(pca.transform(Xte)), yte, gte)
                r["pca8"] = {k: v for k, v in r8.items() if not k.startswith("_")} | {
                    "C": C8, "val_ce": vce8, "explained_var": float(pca.explained_variance_ratio_.sum())}
                res[tag][n] = r
                print(f"seed {seed} {tag} {n}: acc {r['acc']:.4f} ce {r['ce']:.4f} pca8 {r8['acc']:.4f}", flush=True)
        # layer for interventions: lowest probe-train split CE among L1..L4
        lstar = min(["L1", "L2", "L3", "L4"], key=lambda n: res["trained"][n]["val_ce"])
        best = max(["L1", "L2", "L3", "L4", "Lf"], key=lambda n: res["trained"][n]["acc"])
        res["L_star"], res["best_layer"] = lstar, best
        bps = res["trained"][best]["_per_seq"]
        ub = max(LAYERS, key=lambda n: res["untrained"][n]["acc"])
        res["boot"] = {
            "best_minus_oracle": boot_diff(bps, res_common["oracle"]["_per_seq"]),
            "best_minus_raw_window": boot_diff(bps, res_common["raw_window"]["_per_seq"]),
            "best_minus_raw_quadratic": boot_diff(bps, res_common["raw_quadratic"]["_per_seq"]),
            "best_minus_untrained_best": boot_diff(bps, res["untrained"][ub]["_per_seq"]),
        }
        res["untrained_best_layer"] = ub
        (d / "probe.json").write_text(json.dumps(strip(res), indent=1))
        print(f"seed {seed}: best layer {best}, L* {lstar}", flush=True)


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not k.startswith("_")}
    return o


# =============================== interventions ===============================

def orth(M, r):
    u, _, _ = np.linalg.svd(M.T, full_matrices=False)
    return u[:, :r]


def cmd_intervene(args):
    xp, zp, _ = load("probe")
    xs, zs, posts = load("test")
    idx = probe_rows(len(xp))
    rng = np.random.default_rng(0)
    for seed in args.seeds:
        d = OUT / f"seed{seed}"
        pr = json.loads((d / "probe.json").read_text())
        lstar = pr["L_star"]
        model = load_model(seed)
        ap = activations(model, xp)
        base_nll, base_mu, base_ls = eval_nll(model, xs)
        res = {"L_star": lstar, "base_nll_all": float(base_nll.mean()),
               "base_nll_rows": float(base_nll[:, ROWS].mean()), "layers": {}}
        for lay in ["L1", "L2", "L3", "L4"]:
            Xtr, _ = take(ap[lay], idx)
            ytr = take(zp[:, ROWS, None], idx)[0].ravel()
            mus = np.stack([Xtr[ytr == k].mean(0) for k in range(K)])
            m = Xtr.mean(0)
            U = orth(mus - m, 2)
            rl = {"subspace_norms": np.linalg.norm(mus - m, axis=1).tolist(), "swap": {}, "random_dir": {},
                  "random_subspace": {}}
            R2 = orth(rng.standard_normal((2, D)), 2)
            dirs = [v / np.linalg.norm(v) for v in rng.standard_normal((10, D))]
            for b in range(K):
                mub = torch.tensor(mus[b], dtype=torch.float32)
                Ut = torch.tensor(U @ U.T, dtype=torch.float32)
                Rt = torch.tensor(R2 @ R2.T, dtype=torch.float32)

                def swap(n, h, P=Ut):
                    return h + (mub - h) @ P if n == lay else h

                def swap_rand_sub(n, h):
                    return h + (mub - h) @ Rt if n == lay else h

                _, mu_s, ls_s = eval_nll(model, xs, hook=swap)
                _, mu_r, ls_r = eval_nll(model, xs, hook=swap_rand_sub)
                # matched-norm random directions
                mu_d, ls_d = [], []
                for v in dirs:
                    vt = torch.tensor(v, dtype=torch.float32)

                    def add_rand(n, h, vt=vt):
                        if n != lay:
                            return h
                        disp = ((mub - h) @ Ut).norm(dim=-1, keepdim=True)
                        return h + disp * vt
                    _, a, c = eval_nll(model, xs, hook=add_rand)
                    mu_d.append(a)
                    ls_d.append(c)
                rl["swap"][b] = closure(b, xs, zs, posts, base_mu, base_ls, [mu_s], [ls_s])
                rl["random_subspace"][b] = closure(b, xs, zs, posts, base_mu, base_ls, [mu_r], [ls_r])
                rl["random_dir"][b] = closure(b, xs, zs, posts, base_mu, base_ls, mu_d, ls_d)
            rl["swap_pooled"] = pool(rl["swap"])
            rl["random_dir_pooled"] = pool(rl["random_dir"])
            rl["random_subspace_pooled"] = pool(rl["random_subspace"])
            # necessity: mean-ablate U against 10 random 2-d subspaces
            mt = torch.tensor(m, dtype=torch.float32)

            def ablate(P):
                return lambda n, h: h + (mt - h) @ P if n == lay else h
            nll_u = eval_nll(model, xs, hook=ablate(torch.tensor(U @ U.T, dtype=torch.float32)))[0]
            rises = []
            for _ in range(10):
                Q = orth(rng.standard_normal((2, D)), 2)
                rises.append(float(eval_nll(model, xs, hook=ablate(torch.tensor(Q @ Q.T, dtype=torch.float32)))[0].mean()
                                   - base_nll.mean()))
            rise_u = float(nll_u.mean() - base_nll.mean())
            rl["ablation"] = {"rise_U": rise_u, "rise_random": rises, "rise_random_mean": float(np.mean(rises)),
                              "ratio": rise_u / np.mean(rises) if np.mean(rises) > 0 else None}
            res["layers"][lay] = rl
            print(f"seed {seed} {lay}: swap logsd closure {rl['swap_pooled']['logsd_median']:.3f} "
                  f"rand-dir {rl['random_dir_pooled']['logsd_median_abs']:.3f} "
                  f"ablation rise {rise_u:.4f} vs random {np.mean(rises):.4f}", flush=True)
        (d / "intervene.json").write_text(json.dumps(res, indent=1))


_POOL = {}


def closure(b, xs, zs, posts, mu0, ls0, mus, lss):
    """Share of the gap to regime b's counterfactual forecast closed at eligible rows."""
    i = INT_ROWS
    a = zs[:, i]
    conf = np.take_along_axis(posts[:, i], a[..., None], 2)[..., 0]
    el = (a != b) & (conf >= 0.9)
    x_t = xs[:, i]
    tgt_mu = MU[b] + PHI[b] * (x_t - MU[b])
    tgt_ls = np.log(SIG[b])
    cl_ls, cl_mu, by_from = [], [], {}
    for mu1, ls1 in zip(mus, lss):
        gap_ls = tgt_ls - ls0[:, i]
        c = (ls1[:, i] - ls0[:, i]) / gap_ls
        gap_mu = tgt_mu - mu0[:, i]
        cm = (mu1[:, i] - mu0[:, i]) / np.where(np.abs(gap_mu) > 0.2, gap_mu, np.nan)
        cl_ls.append(c[el])
        cl_mu.append(cm[el & (np.abs(gap_mu) > 0.2)])
        for k in range(K):
            if k != b:
                by_from.setdefault(k, []).append(c[el & (a == k)])
    cl_ls, cl_mu = np.concatenate(cl_ls), np.concatenate(cl_mu)
    out = {"n": int(el.sum()), "logsd_median": float(np.median(cl_ls)),
           "logsd_median_abs": float(np.median(np.abs(cl_ls))),
           "mean_median": float(np.median(cl_mu)) if len(cl_mu) else None, "n_mean": int(len(cl_mu)),
           "logsd_median_from": {int(k): float(np.median(np.concatenate(v))) for k, v in by_from.items()}}
    _POOL[id(out)] = (cl_ls, cl_mu)
    return out


def pool(per_b):
    ls = np.concatenate([_POOL[id(v)][0] for v in per_b.values()])
    mu = np.concatenate([_POOL[id(v)][1] for v in per_b.values()])
    return {"logsd_median": float(np.median(ls)), "logsd_median_abs": float(np.median(np.abs(ls))),
            "mean_median": float(np.median(mu)), "n": int(len(ls))}


# =============================== report ===============================

def cmd_report(args):
    xtr, _, _ = load("train")
    xs, zs, posts = load("test")
    # forecast references
    a = np.polyfit(xtr[:, :-1].ravel(), xtr[:, 1:].ravel(), 1)
    resid = xtr[:, 1:] - np.polyval(a, xtr[:, :-1])
    sd = resid.std()
    ar_nll = float(-_lognorm(xs[:, 1:], np.polyval(a, xs[:, :-1]), sd).mean())
    mix_nll, _, _, mm_nll = oracle_forecast(xs, posts)
    refs = {"ar1_nll": ar_nll, "oracle_mixture_nll": float(mix_nll.mean()), "oracle_gauss_nll": float(mm_nll.mean()),
            "ar1_coef": a.tolist(), "ar1_sd": float(sd)}
    out = {"prereg_sha256": prereg_sha(), "references": refs, "seeds": {}}
    for seed in args.seeds:
        d = OUT / f"seed{seed}"
        pr = json.loads((d / "probe.json").read_text())
        iv = json.loads((d / "intervene.json").read_text())
        model = load_model(seed)
        nll = float(eval_nll(model, xs)[0].mean())
        closed = (ar_nll - nll) / (ar_nll - refs["oracle_gauss_nll"])
        tr, cm = pr["trained"], pr["common"]
        best = pr["best_layer"]
        acc = tr[best]["acc"]
        ub = pr["untrained_best_layer"]
        ls = pr["L_star"]
        maj = cm["majority_rate"]
        pca_keep = (tr[ls]["pca8"]["acc"] - maj) / (tr[ls]["acc"] - maj)
        sw, rd = iv["layers"][ls]["swap_pooled"], iv["layers"][ls]["random_dir_pooled"]
        ab = iv["layers"][ls]["ablation"]
        c = {
            "1_learned": {"value": closed, "pass": closed >= 0.8, "refuted": closed < 0.5, "model_nll": nll},
            "2_decodable": {"value": acc - cm["oracle"]["acc"], "pass": acc >= cm["oracle"]["acc"] - 0.05,
                            "refuted": acc < cm["oracle"]["acc"] - 0.15},
            "3_beyond_input": {"vs_raw_window": acc - cm["raw_window"]["acc"],
                               "vs_untrained": acc - pr["untrained"][ub]["acc"],
                               "vs_raw_quadratic": acc - cm["raw_quadratic"]["acc"],
                               "pass": acc - cm["raw_window"]["acc"] >= 0.10 and acc - pr["untrained"][ub]["acc"] >= 0.05,
                               "refuted": min(acc - cm["raw_window"]["acc"], acc - pr["untrained"][ub]["acc"]) < 0.02},
            "4_pca": {"value": pca_keep, "pass": pca_keep >= 0.8, "refuted": pca_keep < 0.5},
            "5_sufficiency": {"swap": sw["logsd_median"], "random_dir_abs": rd["logsd_median_abs"],
                              "pass": sw["logsd_median"] >= 0.5 and rd["logsd_median_abs"] <= 0.10,
                              "refuted": sw["logsd_median"] < 0.2},
            "6_necessity": {"value": ab["ratio"], "pass": ab["ratio"] is not None and ab["ratio"] >= 5,
                            "refuted": ab["ratio"] is not None and ab["ratio"] < 2},
        }
        out["seeds"][seed] = {"best_layer": best, "L_star": ls, "criteria": c}
    s0 = out["seeds"].get(0)
    if s0:
        cr = s0["criteria"]
        rep = [s for s in out["seeds"] if s != 0]
        rep_ok = any(all(out["seeds"][s]["criteria"][k]["pass"] for k in ["2_decodable", "3_beyond_input", "5_sufficiency"])
                     for s in rep)
        if cr["2_decodable"]["refuted"] or cr["3_beyond_input"]["refuted"]:
            v = "REJECT"
        elif all(cr[k]["pass"] for k in cr) and rep_ok:
            v = "ACCEPT"
        elif all(cr[k]["pass"] for k in ["1_learned", "2_decodable", "3_beyond_input"]):
            v = "ACCEPT WITH SCOPE LIMIT"
        else:
            v = "MONITOR"
        out["verdict"] = v
        out["replication_ok"] = rep_ok
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else o))
    print(json.dumps(out, indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else o))


def run_record(args):
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"command": " ".join(sys.argv), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": prereg_sha(), "script_sha256": sha256_file(pathlib.Path(__file__)),
           "python": platform.python_version(), "torch": torch.__version__, "numpy": np.__version__,
           "sklearn": sklearn.__version__, "machine": platform.machine(), "threads": args.threads}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["data", "train", "probe", "intervene", "report", "all"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--threads", type=int, default=8)
    args = ap.parse_args()
    run_record(args)
    steps = {"data": [cmd_data], "train": [cmd_train], "probe": [cmd_probe], "intervene": [cmd_intervene],
             "report": [cmd_report], "all": [cmd_data, cmd_train, cmd_probe, cmd_intervene, cmd_report]}
    for f in steps[args.cmd]:
        f(args)


if __name__ == "__main__":
    main()
