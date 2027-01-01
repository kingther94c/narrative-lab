"""S4-E001, post hoc and exploratory: why control (a) failed and why the mean follows the swap poorly.

Written after the pre-registered results were read. It changes no criterion and no verdict.

  slopes      slope and intercept of the predicted mean on x_t after a swap to regime b, beside
              phi_b and mu_b (1 - phi_b): does the swap change how the model uses x_t?
  directions  log-sd closure of each of 10 random directions, and of random directions kept
              orthogonal to U, all with the swap's norm
  ablation    NLL after mean-ablating U, beside ablating the two directions of largest variance
              outside U (a harder control than random subspaces, which hold little variance)
  x_in_U      R^2 of x_t from the two coordinates in U: does U carry the input as well?

    conda run -n py313 python research/experiments/s4_e001_posthoc.py
"""
from __future__ import annotations

import json

import numpy as np
import torch

import s4_e001_regime_probe as e


def tt(a):
    return torch.tensor(a, dtype=torch.float32)


def main():
    xp, zp, _ = e.load("probe")
    xs, zs, posts = e.load("test")
    idx = e.probe_rows(len(xp))
    ytr = e.take(zp[:, e.ROWS, None], idx)[0].ravel()
    xtr = e.take(xp[:, e.ROWS, None], idx)[0].ravel()
    i = e.INT_ROWS
    a = zs[:, i]
    conf = np.take_along_axis(posts[:, i], a[..., None], 2)[..., 0] >= 0.9
    xt = xs[:, i]
    out = {"implied": {b: {"slope": float(e.PHI[b]), "intercept": float(e.MU[b] * (1 - e.PHI[b]))} for b in range(3)}}
    for seed in (0, 1, 2):
        model = e.load_model(seed)
        ap = e.activations(model, xp)
        nll0, mu0, ls0 = e.eval_nll(model, xs)
        res = {"native": {k: np.polyfit(xt[conf & (a == k)], mu0[:, i][conf & (a == k)], 1).tolist() for k in range(3)}}
        for lay in ("L3", "L4"):
            rng = np.random.default_rng(1)
            X, _ = e.take(ap[lay], idx)
            mus = np.stack([X[ytr == k].mean(0) for k in range(3)])
            m = X.mean(0)
            U = e.orth(mus - m, 2)
            P = U @ U.T
            r = {"swap": {}, "random": [], "random_orthogonal_to_U": []}
            co = np.c_[(X - m) @ U, np.ones(len(X))]
            fit = co @ np.linalg.lstsq(co, xtr, rcond=None)[0]
            r["x_t_r2_from_U"] = float(1 - ((xtr - fit) ** 2).sum() / ((xtr - xtr.mean()) ** 2).sum())
            r["variance_share_of_U"] = float(((X - m) @ U).var(0).sum() / X.var(0).sum())
            for b in range(3):
                el = conf & (a != b)
                _, mu1, ls1 = e.eval_nll(model, xs, hook=lambda n, h: h + (tt(mus[b]) - h) @ tt(P) if n == lay else h)
                s, c = np.polyfit(xt[el], mu1[:, i][el], 1)
                r["swap"][b] = {"slope": float(s), "intercept": float(c)}
            dirs = rng.standard_normal((10, e.D))
            for key, V in (("random", dirs), ("random_orthogonal_to_U", dirs - dirs @ P)):
                for v in V / np.linalg.norm(V, axis=1, keepdims=True):
                    cl = []
                    for b in range(3):
                        el = conf & (a != b)

                        def add(n, h):
                            if n != lay:
                                return h
                            return h + ((tt(mus[b]) - h) @ tt(P)).norm(dim=-1, keepdim=True) * tt(v)
                        ls1 = e.eval_nll(model, xs, hook=add)[2]
                        cl.append(((ls1 - ls0)[:, i] / (np.log(e.SIG[b]) - ls0[:, i]))[el])
                    cl = np.concatenate(cl)
                    r[key].append([float(np.median(cl)), float(np.median(np.abs(cl)))])
            R = (X - m) - (X - m) @ P
            Q = np.linalg.svd(R, full_matrices=False)[2][:2].T
            r["ablate"] = {}
            for key, A in (("U", U), ("top_variance_outside_U", Q)):
                n1 = e.eval_nll(model, xs, hook=lambda n, h: h + (tt(m) - h) @ tt(A @ A.T) if n == lay else h)[0]
                r["ablate"][key] = float(n1.mean() - nll0.mean())
            r["variance_share_of_control"] = float(((X - m) @ Q).var(0).sum() / X.var(0).sum())
            res[lay] = r
        out[seed] = res
    (e.OUT / "posthoc.json").write_text(json.dumps(out, indent=1))
    print("implied", out["implied"])
    for seed in (0, 1, 2):
        print("seed", seed, "native (slope, intercept)", {k: np.round(v, 2).tolist() for k, v in out[seed]["native"].items()})
        for lay in ("L3", "L4"):
            r = out[seed][lay]
            print(lay, "swap", {b: (round(v["slope"], 2), round(v["intercept"], 2)) for b, v in r["swap"].items()},
                  "| x R2 in U", round(r["x_t_r2_from_U"], 2), "| var share", round(r["variance_share_of_U"], 2),
                  round(r["variance_share_of_control"], 2), "| ablate", {k: round(v, 3) for k, v in r["ablate"].items()})
            for key in ("random", "random_orthogonal_to_U"):
                print("  ", key, "signed", np.round([v[0] for v in r[key]], 2).tolist(), "abs", np.round([v[1] for v in r[key]], 2).tolist())


if __name__ == "__main__":
    main()
