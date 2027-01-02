"""S4-E008: a small network that says which changes to a character are worth trying, before any fight is fought.

Pre-registration: `research/registry/experiment_registry.md`, entry S4-E008. The game side is `s4_e008_game.mjs`.

    PY="conda run --no-capture-output -n py313 python research/experiments/s4_e008_advice.py"
    node research/experiments/s4_e008_game.mjs bundle <copy of the game at 514dc2ce> ; node research/experiments/s4_e008_game.mjs names
    $PY fights 1 40000                 # round 1: made-up characters, random changes
    $PY train r1b 1 h=64               # a first network
    $PY fights 2 60000 r1b             # round 2: about two thirds of the set-ups are ones the first network likes
    $PY fix ; $PY exam ; $PY score     # the registered run
"""
from __future__ import annotations

import base64
import hashlib
import json
import pathlib
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/s4/e008")
JS, WORKERS = HERE / "s4_e008_game.mjs", 9


def node(*a, **k):
    return subprocess.Popen(["node", "--no-warnings", str(JS), *map(str, a)], stdout=subprocess.PIPE, text=True, **k)


def wait(ps):
    r = [p.communicate()[0].strip() for p in ps]
    assert all(p.returncode == 0 for p in ps), r
    return r


def fights(rnd, groups, model=None):
    t = time.time()
    r = wait([node("fights", OUT / f"fights_{rnd}_{i}.bin", int(rnd) * 100 + i, groups // WORKERS, *([OUT / f"{model}.json"] if model else [])) for i in range(WORKERS)])
    print("\n".join(r), f"\n{time.time() - t:.0f} s")


def read(rounds):
    """Padded places and values, group, mean margin."""
    I, X, G, Y, K = [], [], [], [], 130
    for r in rounds:
        for p in sorted(OUT.glob(f"fights_{r}_*.bin")):
            b, o = p.read_bytes(), 0
            while o < len(b):
                g, m, _, n = np.frombuffer(b, "<u4", 1, o)[0], np.frombuffer(b, "<f4", 1, o + 4)[0], 0, np.frombuffer(b, "<u2", 1, o + 10)[0]
                a = np.frombuffer(b, np.dtype([("i", "<u2"), ("v", "<f4")]), n, o + 12)
                i, v = np.zeros(K, np.int32), np.zeros(K, np.float32)
                i[:n], v[:n] = a["i"][:K], a["v"][:K]
                I.append(i), X.append(v), G.append(g), Y.append(m)
                o += 12 + 6 * int(n)
    return np.stack(I), np.stack(X), np.array(G), np.array(Y, np.float32)


def net(h, h2, width):
    import torch
    from torch import nn

    class Net(nn.Module):
        def __init__(s):
            super().__init__()
            s.E = nn.Embedding(width, h)
            nn.init.normal_(s.E.weight, std=0.05 if h2 else 0.0)
            s.b0 = nn.Parameter(torch.zeros(h))
            if h2:
                s.W, s.W3 = nn.Linear(h, h2), nn.Linear(h2, 1)

        def forward(s, i, v):
            z = (s.E(i) * v[..., None]).sum(1) + s.b0
            if not h2:
                return torch.tanh(z[:, 0])
            a = lambda q: torch.nn.functional.leaky_relu(q, 0.05)
            return torch.tanh(s.W3(a(s.W(a(z))))[:, 0])
    return Net()


def within(p, y, g):
    """Of the differences between set-ups of one character against one opponent, how much is explained; and the true margin given up by taking the network's favourite."""
    o = np.argsort(g, kind="stable")
    p, y, g = p[o], y[o], g[o]
    cut = np.flatnonzero(np.diff(g)) + 1
    dp, dy, lose, gain = [], [], [], []
    for a, b in zip(np.split(p, cut), np.split(y, cut)):
        if len(a) < 4:
            continue
        dp.append(a - a.mean()), dy.append(b - b.mean()), lose.append(b.max() - b[a.argmax()]), gain.append(b.max() - b.mean())
    dp, dy = np.concatenate(dp), np.concatenate(dy)
    return {"r": float(np.corrcoef(dp, dy)[0, 1]), "lost": float(np.mean(lose)), "random_lost": float(np.mean(gain))}


def train(name, rounds, h=128, h2=32, epochs=14, seed=0, limit=None):
    import torch
    torch.manual_seed(seed)
    t, (I, X, G, Y) = time.time(), read(rounds)
    names = json.loads((OUT / "names.json").read_text())
    va = (G.astype(np.int64) // 40) % 20 == 0                               # whole runs of characters are held out
    tr = np.flatnonzero(~va)
    if limit:
        tr = tr[np.isin(G[tr], np.unique(G[tr])[:limit])]
    dev = "mps" if torch.backends.mps.is_available() and h2 else "cpu"
    I_, X_, Y_ = (torch.tensor(a).to(dev) for a in (I, X, Y))
    _, gi = np.unique(G, return_inverse=True)
    m = net(h, h2, len(names)).to(dev)
    # batches keep a group together, so that differences within a group can be fitted directly
    order, B = np.argsort(gi[tr], kind="stable"), 1
    groups = np.split(tr[order], np.flatnonzero(np.diff(gi[tr][order])) + 1)
    steps = epochs * (len(groups) // 128)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3, weight_decay=0.02)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3 if h2 else 1e-2, total_steps=steps, pct_start=0.1)
    rng = np.random.default_rng(seed)
    for e in range(epochs):
        p, tot = rng.permutation(len(groups)), 0.0
        for k in range(len(groups) // 128):
            l = [groups[j] for j in p[k * 128:(k + 1) * 128]]
            b, n = torch.tensor(np.concatenate(l)).to(dev), len(l)
            gid = torch.tensor(np.repeat(np.arange(n), [len(x) for x in l])).to(dev)
            d = m(I_[b], X_[b]) - Y_[b]
            c = torch.zeros(n, device=dev).index_add(0, gid, torch.ones_like(d))
            mean = torch.zeros(n, device=dev).index_add(0, gid, d) / c
            loss = (d ** 2).mean() + 2 * ((d - mean[gid]) ** 2).mean()
            opt.zero_grad(), loss.backward(), opt.step(), sch.step()
            tot += loss.item()
    m.eval()
    with torch.no_grad():
        P = torch.cat([m(I_[a], X_[a]) for a in torch.tensor(np.flatnonzero(va)).to(dev).split(8192)]).cpu().numpy()
    rep = {"name": name, "rounds": rounds, "h": h, "h2": h2, "rows": len(tr), "groups": len(groups), **within(P, Y[va], G[va]), "rmse": float(np.sqrt(((P - Y[va]) ** 2).mean())), "sd": float(Y[va].std()), "secs": round(time.time() - t)}
    rep["bytes"] = export(m.cpu(), name, names, h, h2)
    print(json.dumps(rep), flush=True)
    return rep


def export(m, name, names, h, h2):
    def q(w):
        w = w.detach().numpy().astype(np.float64)
        s = np.maximum(np.abs(w).max(1), 1e-8) / 127
        return {"scale": [float(f"{x:.6g}") for x in s], "data": base64.b64encode(np.round(w / s[:, None]).astype(np.int8).tobytes()).decode()}
    f = lambda b: [float(f"{x:.6g}") for x in b.detach().numpy()]
    o = {"h": h, "h2": h2, "names": names, "E": q(m.E.weight), "b0": f(m.b0)}
    o |= {"W": q(m.W.weight), "b1": f(m.W.bias), "W3": f(m.W3.weight[0]), "b3": f(m.W3.bias)} if h2 else {"linear": True}
    if h2:
        o["W3"] = {"scale": [1.0], "data": ""} | {"raw": o["W3"]}
    (OUT / f"{name}.json").write_text(json.dumps(o, separators=(",", ":")))
    return len(names) * h + h * h2 + h2 + 4 * (len(names) + 2 * h + 2 * h2)       # one byte a weight, four a scale or bias


# =============================== the registered run ===============================

NETS, UNSEEN = ("net0", "net1", "net2"), ("午休老周", "听雨客", "拳拳到肉", "看戏的阿蘅", "算账的", "老戏骨", "莽一把")
SETS = ("saves", "made")
RUNS = {"game": ("game",), "cut": ("cut", "fights=300"), "blind": ("blind",), "linear": ("model", OUT / "linear.json"), **{n: ("model", OUT / f"{n}.json") for n in NETS}}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def fix():
    """Trains the three networks and the linear model, writes the exam's cases, and records every hash."""
    rep = {n: train(n, ["1", "2"], h=64, h2=32, seed=i) for i, n in enumerate(NETS)} | {"linear": train("linear", ["1", "2"], h=1, h2=0)}
    c = wait([node("cases", "saves:" + ",".join(UNSEEN), OUT / "exam_saves.jsonl", 801, 14), node("cases", "made", OUT / "exam_made.jsonl", 802, 120)])
    t = (HERE.parent / "registry/experiment_registry.md").read_text()
    a = t[t.index("## S4-E008 "):]
    a = a[:a.index("### VERDICT")]
    rec = {"when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "preregistration": hashlib.sha256(a.encode()).hexdigest(), "scripts": {p.name: sha(p) for p in (JS, pathlib.Path(__file__))},
           "files": {p: sha(OUT / p) for p in ("game.mjs", "saves.json", "exam_saves.jsonl", "exam_made.jsonl", *(f"{n}.json" for n in (*NETS, "linear")))}, "training": rep, "cases": [json.loads(x) for x in c]}
    (OUT / "record.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print(json.dumps({k: rec[k] for k in ("when", "preregistration", "cases")}, ensure_ascii=False))


def exam():
    """Every method once, one at a time so that the times can be compared; then every set-up found is fought 200 times with new seeds."""
    rec = json.loads((OUT / "record.json").read_text())
    assert all(sha(OUT / p) == h for p, h in rec["files"].items()) and all(sha(HERE / p) == h for p, h in rec["scripts"].items())
    for s in SETS:
        assert not (OUT / f"exam_{s}_truth.jsonl").exists(), "the exam is opened once"
        for n, (m, *a) in RUNS.items():
            wait([node("search", OUT / f"exam_{s}.jsonl", OUT / f"exam_{s}_{n}.jsonl", m, *a, "warm=1")])
    wait([node("truth", OUT / f"exam_{s}.jsonl", OUT / f"exam_{s}_truth.jsonl", *(OUT / f"exam_{s}_{n}.jsonl" for n in RUNS)) for s in SETS])


def jl(p):
    return [json.loads(x) for x in open(p)]


def table(s, pre="exam", runs=RUNS):
    """One row a case: who, and for each method the true win rate, what it would have shown, fights, time, changes."""
    C, T = jl(OUT / f"{pre}_{s}.jsonl"), jl(OUT / f"{pre}_{s}_truth.jsonl")
    n = len(C)
    out = {"none": {"win": np.zeros(n)}}
    for k in runs:
        R = {r["i"]: r for r in jl(OUT / f"{pre}_{s}_{k}.jsonl")}
        assert len(R) == n
        out[k] = {"win": np.zeros(n), "said": np.array([R[i]["w"][1] for i in range(n)]), "fights": np.array([R[i]["fights"] for i in range(n)], float), "ms": np.array([R[i]["ms"] for i in range(n)]), "changes": np.array([len(R[i]["list"]) for i in range(n)], float), "coin": np.array([R[i]["coin"] for i in range(n)], float)}
    for r in T:
        k = r["from"].removeprefix(f"{pre}_{s}_").removesuffix(".jsonl")
        out[k]["win"][r["i"]] = r["win"]
    return np.array([c["name"] for c in C]), out


def boot(who, d, B=10000, seed=0):
    """95% interval of a mean, resampling characters."""
    rng, ids = np.random.default_rng(seed), np.unique(who)
    S, N = np.array([d[who == i].sum() for i in ids]), np.array([(who == i).sum() for i in ids])
    k = rng.integers(0, len(ids), (B, len(ids)))
    return [round(float(x), 4) for x in np.percentile(S[k].sum(1) / N[k].sum(1), [2.5, 97.5])]


def score(pre="exam"):
    rep = {}
    for s in SETS:
        who, t = table(s, pre)
        t["net"] = {k: np.mean([t[n][k] for n in NETS], axis=0) for k in t["game"]}
        q = {"cases": len(who), "characters": len(np.unique(who)), "none": round(float(t["none"]["win"].mean()), 4)}
        for k in (*RUNS, "net"):
            x = t[k]
            q[k] = {**{m: round(float(x[m].mean()), 4) for m in ("win", "said", "fights", "ms", "changes", "coin")}, "ms_median": round(float(np.median(x["ms"])), 1), "ms_p95": round(float(np.percentile(x["ms"], 95)), 1), "won_half": round(float((x["win"] >= .5).mean()), 4)}
        q["net_minus"] = {k: [round(float((t["net"]["win"] - t[k]["win"]).mean()), 4), boot(who, t["net"]["win"] - t[k]["win"])] for k in ("game", "cut", "blind", "linear")}
        q["each_net_minus_game"] = [round(float((t[n]["win"] - t["game"]["win"]).mean()), 4) for n in NETS]
        q["fights_ratio"], q["ms_ratio"] = (round(float(t["net"][m].sum() / t["game"][m].sum()), 4) for m in ("fights", "ms"))
        q["worse_by_10"] = {n: round(float((t[n]["win"] < t["game"]["win"] - .1).mean()), 4) for n in NETS}
        q["better_by_10"] = {n: round(float((t[n]["win"] > t["game"]["win"] + .1).mean()), 4) for n in NETS}
        q["by_character"] = {str(i): [int((who == i).sum()), *(round(float(t[k]["win"][who == i].mean()), 3) for k in ("none", "game", "net"))] for i in np.unique(who)} if s == "saves" else None
        rep[s] = q
    (OUT / f"{pre}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "fights":
        fights(a[0], int(a[1]), *a[2:])
    elif c == "train":
        train(a[0], a[1].split(","), **{x.split("=")[0]: int(x.split("=")[1]) for x in a[2:]})
    else:
        {"fix": fix, "exam": exam, "score": score}[c]()
