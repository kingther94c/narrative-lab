"""S4-E004: does the small forecaster use the regime it holds? Confirmation of S4-E003 on new models.

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E004.

S4-E003's swaps, repeated on five newly trained models and new data, with the random control registered
as random subspaces that avoid V, and a second one that moves the activation as far as V's swap does.
`calibrate` runs the same measures on S4-E001's three models, which S4-E003 had already read; the limits
were set from it. `run` makes the data, trains the models and judges them.

    conda run -n py313 python research/experiments/s4_e004_confirm_swaps.py calibrate|run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

import s4_e001_regime_probe as e1
import s4_e003_interchange as e3

OLD, OUT = e1.OUT, e1.OUT.parent / "e004"
SEEDS = (10, 11, 12, 13, 14)
SETS = {"train": (16384, 31), "val": (1024, 32), "probe": (1024, 33), "test": (2048, 34)}
N_SEQ, SEQ_SEED = 8192, 35
DRAWS = {"L4": 100, "L3": 10}
K, D, DIM = e1.K, e1.D, e3.DIM


def train(seed):
    e1.OUT = OUT
    e1.cmd_train(argparse.Namespace(threads=2, seeds=[seed]))
    return seed


def gap_closed(model):
    """Share of the NLL gap from a pooled AR(1) to the oracle Gaussian closed on the test set."""
    xtr, _, _ = e1.load("train")
    x, _, post = e1.load("test")
    a, b = xtr[:, :-1].ravel(), xtr[:, 1:].ravel()
    p = np.polyfit(a, b, 1)
    sd = (b - np.polyval(p, a)).std()
    r = e1.ROWS
    ar = -e1._lognorm(x[:, 1:], np.polyval(p, x[:, :-1]), sd)[:, r].mean()
    return float((ar - e1.eval_nll(model, x)[0][:, r].mean()) / (ar - e1.oracle_forecast(x, post)[3][:, r].mean()))


def run(seed, n_seq=N_SEQ, seq_seed=SEQ_SEED):
    torch.set_num_threads(2)
    model, rng = e1.load_model(seed), np.random.default_rng(100 + seed)
    xp, zp, _ = e1.load("probe")
    x, z = e1.generate(n_seq, seq_seed)
    pairs = e3.make_pairs(x, z, e1.forward_filter(x), np.random.default_rng(0))
    idx = e1.probe_rows(len(xp))
    y = e1.take(zp[:, e1.ROWS, None], idx)[0].ravel()
    xl = e1.take(xp[:, e1.ROWS, None], idx)[0].ravel()
    ap = e1.activations(model, xp)
    s, t, i, a, b = pairs.T
    xt, pos, r = torch.tensor(x, dtype=torch.float32), torch.tensor(i), torch.arange(len(s))
    xb, cross, xi = xt[s], a != b, x[s, i]
    with torch.no_grad():
        mb, lb, hb = model(xb[:, :-1], collect=True)
        ms, ls, hs = model(xt[t][:, :-1], collect=True)
    base = np.stack([mb[r, pos].numpy(), lb[r, pos].numpy()], 1).astype(np.float64)
    src = np.stack([ms[r, pos].numpy(), ls[r, pos].numpy()], 1).astype(np.float64)
    res = {"gap_closed": gap_closed(model), "layers": {}}
    for lay in ("L4", "L3"):
        X = e1.take(ap[lay], idx)[0].astype(np.float64)
        U, V, T = e3.subspaces(X, y, xl)
        h0, dh = hb[lay][r, pos], hs[lay][r, pos] - hb[lay][r, pos]

        def go(step):
            """Forecast after adding `step` to the read position at this layer."""
            if lay == "L4":                                   # only the final norm and the head follow
                with torch.no_grad():
                    return model.head(model.lnf(h0 + step)).numpy().astype(np.float64)

            def hook(n, h):
                if n != lay:
                    return h
                h = h.clone()
                h[r, pos] = h0 + step
                return h
            return e3.forecast(model, xb, pos, hook)

        def part(Q):
            Q = torch.tensor(Q, dtype=torch.float32)
            return dh @ Q @ Q.T
        v_step = part(V)
        size = v_step.norm(dim=1, keepdim=True)
        eye = torch.eye(D)
        VV = torch.tensor(V @ V.T, dtype=torch.float32)
        out = {"full": go(dh), "V": go(v_step), "U": go(part(U)), "outside_V": go(dh @ (eye - VV)), "top_variance_outside_V": go(part(T))}
        if lay == "L4":                                       # the short cut equals the full forward pass
            chk = e3.forecast(model, xb[:200], pos[:200], lambda n, h: h if n != "L4" else h.index_put((r[:200], pos[:200]), (h0 + v_step)[:200]))
            assert np.abs(chk - out["V"][:200]).max() < 1e-4
        assert np.abs(go(torch.zeros_like(dh)) - base).max() < 1e-4
        moved = e3.kl(base[cross], out["V"][cross]).mean()
        d = {k: e3.measure(v, base, src, cross) for k, v in out.items()}
        kinds = {"random_outside_V": [], "random_outside_V_sized": [], "random_any": []}
        effect = {k: [] for k in kinds}
        for _ in range(DRAWS[lay]):
            G = rng.standard_normal((D, DIM))
            Qo, Qa = np.linalg.qr(G - V @ (V.T @ G))[0], np.linalg.qr(G)[0]
            o = part(Qo)
            for k, step in (("random_outside_V", o), ("random_outside_V_sized", o / o.norm(dim=1, keepdim=True) * size), ("random_any", part(Qa))):
                f = go(step)
                kinds[k].append(e3.measure(f, base, src, cross)["closed"])
                effect[k].append(float(e3.kl(base[cross], f[cross]).mean() / moved))
        for k in kinds:
            d[k] = {"closed": float(np.mean(kinds[k])), "closed_p95": float(np.quantile(kinds[k], .95)), "closed_max": float(np.max(kinds[k])),
                    "effect": float(np.mean(effect[k])), "effect_p95": float(np.quantile(effect[k], .95))}
        d["slope"] = {k: {g: float(np.polyfit(xi[cross & (b == g)], v[cross & (b == g), 0], 1)[0]) for g in range(K)}
                      for k, v in {"source": src, "base": base, "V": out["V"], "U": out["U"]}.items()}
        d["variance_share_V"] = float(((X - X.mean(0)) @ V).var(0).sum() / X.var(0).sum())
        res["layers"][lay] = d
    print(seed, json.dumps(res), flush=True)
    return res


def criteria(r):
    l4, l3 = r["layers"]["L4"], r["layers"]["L3"]
    v, sl, c = l4["V"]["closed"], l4["slope"]["V"], {}
    rn, rs = l4["random_outside_V"], l4["random_outside_V_sized"]
    rest = max(l4["outside_V"]["closed"], l4["top_variance_outside_V"]["closed"])
    c["1_sufficient"] = (v, v >= 0.70, v < 0.30)
    c["2_random_outside_V"] = ((rn["closed"], rn["closed_p95"]), rn["closed"] <= 0.05 and rn["closed_p95"] <= 0.10, rn["closed"] >= v)
    c["3_random_same_size"] = ((rs["closed"], rs["effect"]), max(rs["closed"] / v, rs["effect"]) <= 0.50, rs["closed"] >= v or rs["effect"] >= 1)
    c["4_rest_not_enough"] = (rest, rest <= 0.25, rest >= v)
    c["5_same_regime_inert"] = (l4["V"]["same_over_cross"], l4["V"]["same_over_cross"] <= 0.10, l4["V"]["same_over_cross"] > 0.50)
    c["6_dynamics_follow"] = ((sl[0], sl[1]), sl[0] >= 0.6 and sl[1] <= -0.3, sl[0] < 0.3 and sl[1] > 0)
    c["7_one_block_earlier"] = (l3["V"]["closed"], l3["V"]["closed"] >= 0.50, l3["V"]["closed"] < 0.20)
    return {k: {"value": a, "pass": bool(p), "refuted": bool(q)} for k, (a, p, q) in c.items()}


def prereg_sha():
    t = e1.REGISTRY.read_text()
    s = t.index("## S4-E004 ")
    return hashlib.sha256(t[s:t.index("### VERDICT", s)].encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["calibrate", "run"])
    cmd = ap.parse_args().cmd
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd == "calibrate":
        res = {s: run(s, e3.N_SEQ, e3.SEQ_SEED) for s in e3.SEEDS}
        crit = {s: criteria(r) for s, r in res.items()}
        (OUT / "calibration.json").write_text(json.dumps({"label": "S4-E001's models, already read by S4-E003", "criteria": crit, "results": res}, indent=1))
        print(json.dumps(crit, indent=1))
        return
    rec = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prereg_sha256": prereg_sha(),
           "script_sha256": e1.sha256_file(pathlib.Path(__file__)), "torch": torch.__version__}
    with open(OUT / "run_records.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)
    e1.OUT, e1.SETS = OUT, SETS
    e1.cmd_data(None)
    with ProcessPoolExecutor(5) as ex:
        list(ex.map(train, SEEDS))
    res = {s: run(s) for s in SEEDS}
    crit = {s: criteria(r) for s, r in res.items()}
    n = len(SEEDS)
    ok = {k: sum(crit[s][k]["pass"] for s in SEEDS) for k in crit[SEEDS[0]]}
    bad = {k: sum(crit[s][k]["refuted"] for s in SEEDS) for k in ok}
    core = [k for k in ok if k[0] in "123456"]
    good = all(r["gap_closed"] >= 0.80 for r in res.values())
    v = ("VOID" if not good else "ACCEPT" if all(c == n for c in ok.values()) else "ACCEPT WITH SCOPE LIMIT" if all(ok[k] == n for k in core)
         else "REJECT" if any(bad[k] >= 3 for k in core) else "MONITOR")
    rep = {"verdict": v, "passes": ok, "refuted": bad, "criteria": crit}
    (OUT / "report.json").write_text(json.dumps({**rep, "results": res}, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
