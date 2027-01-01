"""S4-E003, post hoc (exploratory, decided after the result was seen; it changes no criterion and no verdict).

Random 4-dimensional swaps at L4 closed 9 to 19% of the forecast gap against a limit of 10%. Is that a sign
that the regime sits outside V, or only what any random 4 of D dimensions must carry? Three readings:
  any:        random 4-dimensional subspaces of the whole space (100 draws instead of 10);
  outside_V:  random 4-dimensional subspaces that avoid V;
  small_step: the whole difference, scaled by 4/D, the average linear movement a random 4-d swap gives.

    conda run -n py313 python research/experiments/s4_e003_posthoc.py
"""
from __future__ import annotations

import json

import numpy as np
import torch

import s4_e001_regime_probe as e1
import s4_e003_interchange as e3

DRAWS = 100


def run(seed, xp, zp, x, pairs):
    model, rng = e1.load_model(seed), np.random.default_rng(1)
    idx = e1.probe_rows(len(xp))
    y = e1.take(zp[:, e1.ROWS, None], idx)[0].ravel()
    xl = e1.take(xp[:, e1.ROWS, None], idx)[0].ravel()
    X = e1.take(e1.activations(model, xp)["L4"], idx)[0].astype(np.float64)
    V = e3.subspaces(X, y, xl)[1]
    pairs = pairs[pairs[:, 3] != pairs[:, 4]]
    s, t, i, a, b = pairs.T
    xt, pos, r = torch.tensor(x, dtype=torch.float32), torch.tensor(i), torch.arange(len(s))
    base, src = e3.forecast(model, xt[s], pos), e3.forecast(model, xt[t], pos)
    with torch.no_grad():
        h_src = model(xt[t][:, :-1], collect=True)[2]["L4"][r, pos]
        h_base = model(xt[s][:, :-1], collect=True)[2]["L4"][r, pos]

    def closed(P):
        P = torch.tensor(P, dtype=torch.float32)

        def hook(n, h):
            if n != "L4":
                return h
            h = h.clone()
            h[r, pos] = h_base + (h_src - h_base) @ P
            return h
        out = e3.forecast(model, xt[s], pos, hook)
        return float(1 - e3.kl(src, out).mean() / e3.kl(src, base).mean())
    eye, res = np.eye(e1.D), {"any": [], "outside_V": []}
    for _ in range(DRAWS):
        G = rng.standard_normal((e1.D, e3.DIM))
        for k, M in (("any", G), ("outside_V", G - V @ (V.T @ G))):
            Q = np.linalg.qr(M)[0]
            res[k].append(closed(Q @ Q.T))
    out = {k: {"mean": float(np.mean(v)), "p5": float(np.quantile(v, .05)), "p95": float(np.quantile(v, .95)), "max": float(np.max(v))}
           for k, v in res.items()}
    out["small_step"] = closed(eye * e3.DIM / e1.D)
    out["V"], out["D"] = closed(V @ V.T), e1.D
    print(seed, json.dumps(out), flush=True)
    return out


if __name__ == "__main__":
    xp, zp, _ = e1.load("probe")
    x, z = e1.generate(e3.N_SEQ, e3.SEQ_SEED)
    pairs = e3.make_pairs(x, z, e1.forward_filter(x), np.random.default_rng(0))
    res = {s: run(s, xp, zp, x, pairs) for s in e3.SEEDS}
    (e3.OUT / "posthoc.json").write_text(json.dumps({"label": "exploratory, post hoc", "results": res}, indent=1))
