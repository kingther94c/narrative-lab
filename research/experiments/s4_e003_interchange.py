"""S4-E003: does S4-E001's forecaster use the regime it holds? Activation swaps between matched pairs.

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E003.

Base and source are two sequences read at the same position with nearly the same last value and a
clear regime each. At one layer and that position only, part of the base's activation is replaced by
the source's. If the part carries the regime the forecast uses, the base's forecast becomes the
source's. Pairs of the same regime are the control: a real difference with no regime in it.

    conda run -n py313 python research/experiments/s4_e003_interchange.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import time

import numpy as np
import torch

import s4_e001_regime_probe as e1

OUT = e1.OUT.parent / "e003"
SEEDS = (0, 1, 2)
N_SEQ, SEQ_SEED = 8192, 24          # fresh sequences, used for pairs only
N_PAIR, TOL, CONF = 1000, 0.02, 0.95
DIM, BINS, DRAWS = 4, 12, 10
LAYS = ("L1", "L2", "L3", "L4")
K = e1.K


def subspaces(X, y, x):
    """U: span of the class means (2). V: span of class-mean differences at equal x_t (4)."""
    m = X.mean(0)
    U = e1.orth(np.stack([X[y == k].mean(0) for k in range(K)]) - m, 2)
    q = np.digitize(x, np.quantile(x, np.linspace(0, 1, BINS + 1)[1:-1]))
    rows = []
    for b in range(BINS):
        cells = [X[(q == b) & (y == k)] for k in range(K)]
        if min(map(len, cells)) < 20:
            continue
        mid = np.mean([c.mean(0) for c in cells], 0)
        rows += [(c.mean(0) - mid) * len(c) ** 0.5 for c in cells]
    V = e1.orth(np.stack(rows), DIM)
    R = (X - m) - (X - m) @ V @ V.T
    T = np.linalg.svd(R, full_matrices=False)[2][:DIM].T        # largest variance outside V
    return U, V, T


def make_pairs(x, z, post, rng):
    """(base, source, position, a, b): same position, |x gap| <= TOL, both regimes clear."""
    clear = np.take_along_axis(post, z[..., None], 2)[..., 0] >= CONF
    out = []
    for a in range(K):
        for b in range(K):
            got = []
            while len(got) < N_PAIR:
                i = int(rng.choice(e1.ROWS))
                A, B = np.flatnonzero(clear[:, i] & (z[:, i] == a)), np.flatnonzero(clear[:, i] & (z[:, i] == b))
                s = int(rng.choice(A))
                B = B[B != s]
                t = int(B[np.argmin(np.abs(x[B, i] - x[s, i]))])
                if abs(x[t, i] - x[s, i]) <= TOL:
                    got.append((s, t, i, a, b))
            out += got
    return np.array(out)


def forecast(model, x, pos, hook=None):
    with torch.no_grad():
        m, l, _ = model(x[:, :-1], hook=hook)
    r = torch.arange(len(x))
    return np.stack([m[r, pos].numpy(), l[r, pos].numpy()], 1).astype(np.float64)


def kl(p, q):
    """KL(p || q) between Gaussians given as (mean, log sd)."""
    return q[:, 1] - p[:, 1] + (np.exp(2 * p[:, 1]) + (p[:, 0] - q[:, 0]) ** 2) / (2 * np.exp(2 * q[:, 1])) - 0.5


def measure(patched, base, src, cross):
    """Shares of the base-to-source difference closed on cross pairs; size of effect on same pairs."""
    c = cross
    closed = 1 - kl(src[c], patched[c]).mean() / kl(src[c], base[c]).mean()
    part = [1 - ((patched[c, j] - src[c, j]) ** 2).sum() / ((base[c, j] - src[c, j]) ** 2).sum() for j in (0, 1)]
    return {"closed": float(closed), "closed_mean": float(part[0]), "closed_logsd": float(part[1]),
            "same_over_cross": float(kl(base[~c], patched[~c]).mean() / kl(base[c], patched[c]).mean())}


def run(seed, xp, zp, x, pairs):
    model, rng = e1.load_model(seed), np.random.default_rng(0)
    idx = e1.probe_rows(len(xp))
    y = e1.take(zp[:, e1.ROWS, None], idx)[0].ravel()
    xl = e1.take(xp[:, e1.ROWS, None], idx)[0].ravel()
    ap = e1.activations(model, xp)
    xt = torch.tensor(x, dtype=torch.float32)
    s, t, i, a, b = pairs.T
    xb, xs, pos, r = xt[s], xt[t], torch.tensor(i), torch.arange(len(s))
    cross = a != b
    base, src = forecast(model, xb, pos), forecast(model, xs, pos)
    with torch.no_grad():
        acts = model(xs[:, :-1], collect=True)[2]
    xi = x[s, i]
    res = {"kl_base_source_cross": float(kl(src[cross], base[cross]).mean()),
           "kl_base_source_same": float(kl(src[~cross], base[~cross]).mean()), "layers": {}}
    for lay in LAYS:
        X = e1.take(ap[lay], idx)[0].astype(np.float64)
        U, V, T = subspaces(X, y, xl)
        h_src = acts[lay][r, pos]

        def patch(P):
            P = torch.tensor(P, dtype=torch.float32)

            def hook(n, h):
                if n != lay:
                    return h
                h = h.clone()
                h[r, pos] = h[r, pos] + (h_src - h[r, pos]) @ P
                return h
            return forecast(model, xb, pos, hook)
        eye = np.eye(e1.D)
        out = {k: patch(P) for k, P in {"full": eye, "U": U @ U.T, "V": V @ V.T, "outside_V": eye - V @ V.T,
                                        "top_variance_outside_V": T @ T.T}.items()}
        d = {k: measure(v, base, src, cross) for k, v in out.items()}
        rs = []
        for _ in range(DRAWS):
            Q = e1.orth(rng.standard_normal((DIM, e1.D)), DIM)
            rs.append(measure(patch(Q @ Q.T), base, src, cross))
        d["random"] = {k: float(np.mean([q[k] for q in rs])) for k in rs[0]}
        d["random"]["closed_each"] = [q["closed"] for q in rs]
        d["slope"] = {k: {int(g): float(np.polyfit(xi[cross & (b == g)], v[cross & (b == g), 0], 1)[0]) for g in range(K)}
                      for k, v in {"source": src, "base": base, "U": out["U"], "V": out["V"]}.items()}
        d["variance_share_V"] = float(((X - X.mean(0)) @ V).var(0).sum() / X.var(0).sum())
        d["variance_share_control"] = float(((X - X.mean(0)) @ T).var(0).sum() / X.var(0).sum())
        res["layers"][lay] = d
        print(seed, lay, {k: round(d[k]["closed"], 3) for k in ("full", "U", "V", "outside_V", "top_variance_outside_V", "random")},
              "mean/logsd V", round(d["V"]["closed_mean"], 2), round(d["V"]["closed_logsd"], 2), "same/cross V",
              round(d["V"]["same_over_cross"], 3), "slopes V", {k: round(v, 2) for k, v in d["slope"]["V"].items()},
              "src", {k: round(v, 2) for k, v in d["slope"]["source"].items()}, flush=True)
    return res


def criteria(r):
    l4, l3 = r["layers"]["L4"], r["layers"]["L3"]
    v, sl = l4["V"]["closed"], l4["slope"]["V"]
    return {
        "1_sufficient": {"value": v, "pass": v >= 0.70, "refuted": v < 0.30},
        "2_specific": {"random": l4["random"]["closed"], "top_variance": l4["top_variance_outside_V"]["closed"],
                       "pass": l4["random"]["closed"] <= 0.10 and l4["top_variance_outside_V"]["closed"] <= 0.25,
                       "refuted": max(l4["random"]["closed"], l4["top_variance_outside_V"]["closed"]) >= v},
        "3_rest_not_enough": {"value": l4["outside_V"]["closed"], "pass": l4["outside_V"]["closed"] <= 0.30,
                              "refuted": l4["outside_V"]["closed"] >= v},
        "4_same_regime_inert": {"value": l4["V"]["same_over_cross"], "pass": l4["V"]["same_over_cross"] <= 0.10,
                                "refuted": l4["V"]["same_over_cross"] > 0.50},
        "5_dynamics_follow": {"R0": sl[0], "R1": sl[1], "pass": sl[0] >= 0.6 and sl[1] <= -0.3, "refuted": sl[0] < 0.3 and sl[1] > 0},
        "6_one_block_earlier": {"value": l3["V"]["closed"], "pass": l3["V"]["closed"] >= 0.50, "refuted": l3["V"]["closed"] < 0.20}}


def prereg_sha():
    t = e1.REGISTRY.read_text()
    s = t.index("## S4-E003 ")
    return hashlib.sha256(t[s:t.index("### VERDICT", s)].encode()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prereg_sha256": prereg_sha(),
           "script_sha256": e1.sha256_file(pathlib.Path(__file__)), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    xp, zp, _ = e1.load("probe")
    x, z = e1.generate(N_SEQ, SEQ_SEED)
    pairs = make_pairs(x, z, e1.forward_filter(x), np.random.default_rng(0))
    res = {s: run(s, xp, zp, x, pairs) for s in SEEDS}
    crit = {s: criteria(r) for s, r in res.items()}
    ok = {k: sum(crit[s][k]["pass"] for s in SEEDS) for k in crit[0]}
    bad = {k: sum(crit[s][k]["refuted"] for s in SEEDS) for k in crit[0]}
    core = ["1_sufficient", "2_specific", "3_rest_not_enough", "4_same_regime_inert"]
    v = ("ACCEPT" if all(n == 3 for n in ok.values()) else "ACCEPT WITH SCOPE LIMIT" if all(ok[k] == 3 for k in core)
         else "REJECT" if bad["1_sufficient"] >= 2 or bad["2_specific"] >= 2 else "MONITOR")
    (OUT / "report.json").write_text(json.dumps({"verdict": v, "passes": ok, "refuted": bad, "criteria": crit, "results": res}, indent=1, default=float))
    print(json.dumps({"verdict": v, "passes": ok, "refuted": bad, "criteria": crit}, indent=1, default=float))


if __name__ == "__main__":
    main()
