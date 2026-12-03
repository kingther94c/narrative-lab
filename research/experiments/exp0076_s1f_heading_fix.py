"""EXP-0076: S1 heading fix, a student trained on chains that name each figure's period (pre-registered).

The registry entry EXP-0076 (approved by the owner on 2026-12-03) is the plan; this script runs it.
Arm H is EXP-0059's F2-8k recipe with EXP-0075's chains (the teacher writes each figure as
"YEAR: value" with the year from its column heading; check 5 keeps a chain only if every quoted
needed figure carries its own column's year) and every prior-first pool item with a kept chain.

One script, each step resumable, one MLX process at a time (``queue``):

  chains     the 4B with EXP-0075's teacher text on EXP-0059's first N pool items in balanced order
             plus every prior-first pool item (N = 11,000, then blocks of 1,000 until 8,000 items
             have a kept chain), 4 samples an item
  verify     EXP-0071's checks 1 to 4, EXP-0075's check 5 and the 640-token fit
  sets       arm H: the prior-first items with a kept chain, then the other kept items in balanced
             order, 8,000 in all; F2-8k's own 1,000 math and 1,000 B rows, copied
  train      EXP-0059's F2-8k training, unchanged (EXP-0014's setup, 640 tokens, one epoch, seed 1)
  run        one arm on one set: rdev, bdev, dtwins (EXP-0074's 233 development flip twins), rtest,
             twins, pf (the 291 prior-first R v1 test base items), btest, seca
  devscore   development: H beside F2-8k (nothing is selected on it)
  score      HH1 to HH3 and the descriptive outputs, to scores.json (aggregates only)
  queue      every step in the registered order

P0's, F2-8k's and T's saved EXP-0059 runs are used where they exist; they run again only on pf.
Test items are read by the program only; nothing here prints their text.

    conda run --no-capture-output -n py313 python research/experiments/exp0076_s1f_heading_fix.py check
    nohup conda run --no-capture-output -n py313 python research/experiments/exp0076_s1f_heading_fix.py queue > .../queue.log 2>&1 &
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0059_s1f_main as M  # noqa: E402  (frozen; draws, arms, grading, statistics)
import exp0074_s1f_heading_diag as D74  # noqa: E402  (frozen; column order, development flip twins)
import exp0075_s1f_factory_v22 as V  # noqa: E402  (frozen; teacher text, check 5, item selection)

R, C, E, S, F, X56 = M.R, M.C, M.E, M.S, M.F, M.X56
D14 = M.D14
OUT = M.OUT.parent / "exp0076"
SEED = M.SEED
ARM = "H"
CHAINS_DIR = "main"
GEN_ITEMS, GEN_STEP, GEN_K, GEN_BATCH = 11_000, 1_000, 4, 16
N_FACTORY = 8_000
PRIOR_ALL = 10 ** 6  # every prior-first pool item
ARMS_PF = ["P0", "F2-8k", "H", "T"]
SETS = ["rdev", "bdev", "dtwins", "rtest", "twins", "pf", "btest", "seca"]
HH2_MARGIN, HH3_MARGIN = 5.0, 3.0
YEAR_FIG = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)\D{0,12}?\(?-?\$?\s?\d[\d,]*(?:\.\d+)?")


def jl(path: Path) -> list[dict]:
    return M.jl(path)


# ------------------------------------------------------------------ data


def n_items_kept() -> int:
    return len({r["id"] for r in jl(OUT / "chains" / CHAINS_DIR / "kept.jsonl")})


def chains(a: argparse.Namespace) -> None:
    V.OUT = OUT  # EXP-0075's chains write OUT/chains/<dir>/samples.jsonl and skip items already sampled
    V.chains(argparse.Namespace(items=a.items, prior_first=PRIOR_ALL, k=GEN_K, batch=GEN_BATCH, dir=CHAINS_DIR))


def verify(_: argparse.Namespace) -> None:
    V.OUT = OUT  # EXP-0075's verify sets F.OUT and writes verified.jsonl, kept.jsonl, periods_report.json
    V.verify(argparse.Namespace(dir=CHAINS_DIR))


def factory(_: argparse.Namespace) -> None:
    """Chains and verify, adding blocks of GEN_STEP balanced items until N_FACTORY items have a kept chain."""
    S.need_drive()
    n = GEN_ITEMS
    pool = len(X56.pool())
    while True:
        step("chains", "--items", str(n))
        step("verify")
        got = n_items_kept()
        log = {"balanced items asked": n, "items with a kept chain": got, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        with open(OUT / "chains" / CHAINS_DIR / "rounds.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(log) + "\n")
        print(json.dumps(log), flush=True)
        if got >= N_FACTORY:
            return
        if n >= pool:
            sys.exit(f"pool exhausted: {got} items with a kept chain")
        n = min(pool, n + GEN_STEP)


def sets(_: argparse.Namespace) -> None:
    from transformers import AutoTokenizer

    S.need_drive()
    tok = AutoTokenizer.from_pretrained(str(S.model_path(E.STUDENT)))
    items = {it["id"]: it for it in X56.pool()}
    kept = collections.defaultdict(list)
    for r in jl(OUT / "chains" / CHAINS_DIR / "kept.jsonl"):
        kept[r["id"]].append(r)
    first = {i: min(rs, key=lambda r: r["sample"]) for i, rs in kept.items()}
    pf = sorted((i for i in first if V.prior_first(items[i])), key=lambda i: items[i]["rank"])
    pfs = set(pf)
    rest = [it["id"] for it in M.balanced([items[i] for i in first if i not in pfs])]
    order = (pf + rest)[:N_FACTORY]
    if len(order) < N_FACTORY:
        sys.exit(f"{len(order)} items with a kept chain; need {N_FACTORY}")
    rows, drop = [], 0
    for i in order:
        pt = tok.encode(F.chat(tok, items[i]["prompt"]))
        ct = tok.encode(first[i]["response"]) + [tok.eos_token_id]
        if len(pt) + len(ct) > F.SEQ:
            drop += 1
            continue
        rows.append({"tokens": pt + ct, "offset": len(pt), "src": "factory", "id": i})
    if drop:
        sys.exit(f"{drop} factory sequences over {F.SEQ} tokens")
    general = [r for r in jl(M.OUT / "sets" / "F2-8k.jsonl") if r["src"] != "factory"]  # F2-8k's own rows
    rows += general
    random.Random(SEED).shuffle(rows)
    (OUT / "sets").mkdir(parents=True, exist_ok=True)
    with open(OUT / "sets" / f"{ARM}.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    lens = sorted(len(r["tokens"]) for r in rows)
    fac = [r for r in rows if r["src"] == "factory"]
    summary = {ARM: {"examples": len(rows), "by source": dict(collections.Counter(r["src"] for r in rows)),
                     "prior-first items": len(pf), "prior-first items in the set": len(pfs & set(order)),
                     "kinds": dict(collections.Counter(items[r["id"]]["kind"] for r in fac)),
                     "factory items shared with F2-8k": len({r["id"] for r in fac} & {
                         r["id"] for r in jl(M.OUT / "sets" / "F2-8k.jsonl") if r["src"] == "factory"}),
                     "tokens median / p90 / max": [lens[len(lens) // 2], lens[9 * len(lens) // 10], lens[-1]],
                     "sha256_ids": M.sha("".join(r["id"] for r in rows))}}
    (OUT / "sets" / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def train(_: argparse.Namespace) -> None:
    S.need_drive()
    if (OUT / "checkpoints" / f"{ARM}-s{SEED}" / "train_log.json").exists():
        return
    D14.OUT = OUT  # EXP-0014's run_training reads OUT/sets/H.jsonl and writes OUT/checkpoints/H-s1
    assert D14.SEQ == F.SEQ == 640
    info = D14.run_training(ARM, SEED, 1)
    print(json.dumps({k: v for k, v in info.items() if k != "log"}))


def weights() -> Path:
    return OUT / "checkpoints" / f"{ARM}-s{SEED}" / "final.safetensors"


# ------------------------------------------------------------------ evaluation sets


def pf_items() -> list[dict]:
    """Every R v1 test base item (post cut-off) whose heading line puts the prior year first, in file order."""
    return [i for i in map(json.loads, open(M.ITEMS_TEST, encoding="utf-8"))
            if not i.get("twin_of") and i["post_cutoff"] and D74.order(i) == "prior first"]


def eval_set(name: str) -> list[dict]:
    if name == "dtwins":
        return D74.dev_twins()
    if name == "pf":
        return pf_items()
    return M.eval_set(name)


def runs_path(set_name: str, arm: str) -> Path:
    """H's runs and every pf run here; the other arms' saved runs in EXP-0059 (dtwins: EXP-0074)."""
    if arm == ARM or set_name == "pf":
        return OUT / "runs" / set_name / f"{arm}.jsonl"
    if set_name == "dtwins":
        return D74.OUT / "runs" / f"{arm}.jsonl"
    return M.OUT / "runs" / set_name / f"{arm}.jsonl"


def load_arm(arm: str):
    if arm == ARM:
        return E.load_model(E.STUDENT, weights())
    return M.load_arm(arm)


def run(a: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    if a.arm != ARM and a.set != "pf":
        sys.exit("only H runs outside pf; the other arms' runs are saved")
    path = runs_path(a.set, a.arm)
    path.parent.mkdir(parents=True, exist_ok=True)
    if a.set == "seca":
        from learnai.finbench import load_problems

        done = {r["uid"] for r in jl(path)}
        probs = [p for p in load_problems(E.SECA_N, seed=E.BOOT_SEED) if p.uid not in done]
        if not probs:
            return
        model, tok = load_arm(a.arm)
        for p in probs:
            t0 = time.time()
            out, n, reason = E.gen(model, tok, F.chat(tok, p.prompt), 512)
            E.append(path, {"uid": p.uid, "generated_tokens": n, "finish": reason, "response": out,
                            "seconds": round(time.time() - t0, 2), "peak_gib": round(mx.get_peak_memory() / S.GIB, 2)})
        return
    items = eval_set(a.set)
    done = {r["id"] for r in jl(path)}
    todo = [i for i in items if i["id"] not in done]
    if not todo:
        return
    model, tok = load_arm(a.arm)
    for it in todo:
        if a.set in ("bdev", "btest"):
            row = E.answer(model, tok, it, E.STANDARD, 512)
        else:
            row = C.answer(model, tok, it, M.STD_R, M.CAP, False)
        row["peak_gib"] = round(mx.get_peak_memory() / S.GIB, 2)
        E.append(path, row)


# ------------------------------------------------------------------ queue


def step(*args: str) -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *args, flush=True)
    if subprocess.run([sys.executable, __file__] + list(args)).returncode != 0:
        sys.exit(f"step failed: {args}")


def queue(_: argparse.Namespace) -> None:
    S.need_drive()
    if not (OUT / "sets" / "summary.json").exists():
        factory(argparse.Namespace())
        step("sets")
    step("train")
    for s in ["rdev", "bdev", "dtwins"]:
        step("run", "--arm", ARM, "--set", s)
    step("devscore")
    for s in ["rtest", "twins"]:
        step("run", "--arm", ARM, "--set", s)
    for arm in ARMS_PF:
        step("run", "--arm", arm, "--set", "pf")
    for s in ["btest", "seca"]:
        step("run", "--arm", ARM, "--set", s)
    step("score")


# ------------------------------------------------------------------ scoring


def graded(set_name: str, arm: str, items: list[dict]) -> dict:
    rows = {r["id"]: r for r in jl(runs_path(set_name, arm))}
    if len(rows) != len(items) or any(i["id"] not in rows for i in items):
        sys.exit(f"{set_name} {arm}: {len(rows)} of {len(items)} responses")
    return {i["id"]: {**rows[i["id"]], **R.grade_r(i, rows[i["id"]]["response"])} for i in items}


def twin_counts(base_g: dict, twin_g: dict, base_by: dict, twins: list[dict], W=None):
    """Flip rate and hold stability, as EXP-0059. With W (resamples x twins), vectors over resamples."""
    import numpy as np

    fr_num, fr_den, hs_num, hs_den = (np.zeros(len(twins)) for _ in range(4))
    for k, t in enumerate(twins):
        b = base_by[t["twin_of"]]
        rb, rt = base_g[b["id"]], twin_g[t["id"]]
        if t["twin"] == "flip" and rb["correct"]:
            fr_den[k] = 1
            fr_num[k] = bool(rt["correct"])
        if t["twin"] == "hold":
            hs_den[k] = 1
            hs_num[k] = bool(R.same_answer(b, rb["answer"], rt["answer"]))
    W = np.ones((1, len(twins))) if W is None else W
    with np.errstate(invalid="ignore", divide="ignore"):
        fr = 100 * (W @ fr_num) / (W @ fr_den)
        hs = 100 * (W @ hs_num) / (W @ hs_den)
    return fr, hs


def by_template_flip(base_g: dict, twin_g: dict, base_by: dict, twins: list[dict]) -> dict:
    out = {}
    for t in R.TEMPLATES:
        tw = [x for x in twins if x["template"] == t]
        if tw:
            fr, _ = twin_counts(base_g, twin_g, base_by, tw)
            out[t] = round(float(fr[0]), 1)
    return out


def year_share(g: dict) -> float:
    """Share of responses with a line that writes a year and then, within 12 characters, a figure."""
    import numpy as np

    return round(100 * float(np.mean([bool(YEAR_FIG.search(r["response"])) for r in g.values()])), 1)


def development() -> dict:
    import numpy as np

    dev, bdev, dtw = M.eval_set("rdev"), M.eval_set("bdev"), D74.dev_twins()
    by = {i["id"]: i for i in dev}
    out = {}
    for arm in ["F2-8k", ARM]:
        g = graded("rdev", arm, dev)
        brows = {r["id"]: r for r in jl(runs_path("bdev", arm))}
        gt = graded("dtwins", arm, dtw)
        fr, _ = twin_counts(g, gt, by, dtw)
        out[arm] = {"R": round(R.macro(dev, [g[i["id"]]["correct"] for i in dev]), 1),
                    "B": round(100 * np.mean([E.V.grade(i, brows[i["id"]]["response"], "off")["correct"] for i in bdev]), 1),
                    "flip twins right %": round(100 * np.mean([gt[t["id"]]["correct"] for t in dtw]), 1),
                    "flip rate": round(float(fr[0]), 1),
                    "flip rate by template": by_template_flip(g, gt, by, dtw),
                    "writes a year beside a figure %": year_share(g)}
    return out


def devscore(_: argparse.Namespace) -> None:
    S.need_drive()
    res = development()
    (OUT / "dev.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def score(_: argparse.Namespace) -> None:
    import numpy as np
    from learnai.finbench import grade as fgrade, problem_for

    S.need_drive()
    res: dict = {"development": development()}
    base, twins = M.eval_set("rtest"), M.eval_set("twins")
    by = {i["id"]: i for i in base}
    arms = ["P0", "F2-8k", ARM, "T"]
    G = {a: graded("rtest", a, base) for a in arms}
    GT = {a: graded("twins", a, twins) for a in ["P0", "F2-8k", ARM]}
    boot = R.Boot([i["cik"] for i in base + twins])  # EXP-0059's resamples
    W = boot.weights([i["cik"] for i in base])
    Wt = boot.weights([t["cik"] for t in twins])

    def corr(a, its):
        return np.array([G[a][i["id"]]["correct"] for i in its], float)

    def part(templates):
        its = [i for i in base if i["template"] in templates]
        return its, boot.weights([i["cik"] for i in its])

    def diff(x, y, its, Wx):
        d = R.macro(its, corr(x, its), Wx) - R.macro(its, corr(y, its), Wx)
        return round(R.macro(its, corr(x, its)) - R.macro(its, corr(y, its)), 1), R.ci(d)

    tab = {}
    for a in arms:
        tab[a] = {"R": round(R.macro(base, corr(a, base)), 1), "R_ci": R.ci(R.macro(base, corr(a, base), W)),
                  "by_template": {t: round(R.macro([i for i in base if i["template"] == t],
                                                   corr(a, [i for i in base if i["template"] == t])), 1) for t in R.TEMPLATES},
                  "forced": round(100 * np.mean([G[a][i["id"]]["forced"] for i in base]), 1),
                  "generated_tokens_mean": round(float(np.mean([G[a][i["id"]]["generated_tokens"] for i in base])), 1),
                  "writes a year beside a figure %": year_share(G[a])}
    tw = {}
    boots = {}
    for a in ["P0", "F2-8k", ARM]:
        fr, hs = twin_counts(G[a], GT[a], by, twins)
        boots[a] = twin_counts(G[a], GT[a], by, twins, Wt)
        tw[a] = {"flip_rate": round(float(fr[0]), 1), "hold_stability": round(float(hs[0]), 1),
                 "flip_rate_by_template": by_template_flip(G[a], GT[a], by, twins)}
    res["test"] = {"n": {"base": len(base), "companies": len({i["cik"] for i in base}),
                         "twins": dict(collections.Counter(t["twin"] for t in twins))},
                   "scores": tab, "twins": tw}

    hh = {}
    d1 = boots[ARM][0] - boots["F2-8k"][0]
    c1 = R.ci(d1)
    hh["HH1"] = {"H - F2-8k, flip rate": round(tw[ARM]["flip_rate"] - tw["F2-8k"]["flip_rate"], 1), "ci95": c1,
                 "supported": bool(c1[0] > 0)}
    ok_f = tw[ARM]["flip_rate"] >= tw["P0"]["flip_rate"] - HH2_MARGIN
    ok_h = tw[ARM]["hold_stability"] >= tw["P0"]["hold_stability"] - HH2_MARGIN
    hh["HH2"] = {"H flip rate": tw[ARM]["flip_rate"], "P0 flip rate": tw["P0"]["flip_rate"],
                 "H hold stability": tw[ARM]["hold_stability"], "P0 hold stability": tw["P0"]["hold_stability"],
                 "supported": bool(ok_f and ok_h)}
    d3, c3 = diff(ARM, "F2-8k", base, W)
    hh["HH3"] = {"H - F2-8k, R": d3, "ci95": c3, "supported": bool(c3[0] > -HH3_MARGIN)}
    res["hypotheses"] = hh

    fam, Wf = part(M.IN_FAMILY)
    hel, Wh = part(M.HELD_OUT)
    dh, ch = diff(ARM, "P0", hel, Wh)
    df, cf = diff(ARM, "P0", fam, Wf)
    desc = {"HF2 for H": {"H - P0, held-out": dh, "ci95": ch, "H - P0, in-family": df, "in_family_ci95": cf,
                          "(a) held-out lower bound above 0": bool(ch[0] > 0),
                          "(b) held-out gain at least half the in-family gain": bool(dh >= 0.5 * df)},
            "hold stability, H - F2-8k": dict(zip(["point", "ci95"], [
                round(tw[ARM]["hold_stability"] - tw["F2-8k"]["hold_stability"], 1), R.ci(boots[ARM][1] - boots["F2-8k"][1])]))}

    pf = pf_items()
    GP = {a: graded("pf", a, pf) for a in ARMS_PF}
    pboot = R.Boot([i["cik"] for i in pf])
    Wp = pboot.weights([i["cik"] for i in pf])
    cp = {a: np.array([GP[a][i["id"]]["correct"] for i in pf], float) for a in ARMS_PF}
    desc["prior-first items"] = {
        "n": {"items": len(pf), "companies": len({i["cik"] for i in pf}),
              "by template": dict(sorted(collections.Counter(i["template"] for i in pf).items()))},
        "R": {a: round(R.macro(pf, cp[a]), 1) for a in ARMS_PF},
        "R_ci": {a: R.ci(R.macro(pf, cp[a], Wp)) for a in ARMS_PF},
        "H - F2-8k": dict(zip(["R", "ci95"], [round(R.macro(pf, cp[ARM]) - R.macro(pf, cp["F2-8k"]), 1),
                                             R.ci(R.macro(pf, cp[ARM], Wp) - R.macro(pf, cp["F2-8k"], Wp))]))}
    res["descriptive"] = desc

    bt = M.eval_set("btest")
    ret = {}
    for a in ["P0", "F2-8k", ARM]:
        rows = {r["id"]: r for r in jl(runs_path("btest", a))}
        sa = collections.defaultdict(list)
        for r in jl(runs_path("seca", a)):
            p = problem_for(r["uid"])
            sa[p.source].append(fgrade(p, r["response"], thinking=False)["correct"])
        ret[a] = {"B_test": round(100 * np.mean([E.V.grade(i, rows[i["id"]]["response"], "off")["correct"] for i in bt]), 1),
                  "section_A": {s: round(100 * sum(v) / len(v), 1) for s, v in sa.items()}}
    res["retention"] = ret
    res["sets"] = json.loads((OUT / "sets" / "summary.json").read_text())
    res["chains"] = json.loads((OUT / "chains" / CHAINS_DIR / "periods_report.json").read_text())
    res["training"] = {k: v for k, v in json.loads(
        (OUT / "checkpoints" / f"{ARM}-s{SEED}" / "train_log.json").read_text()).items() if k != "log"}
    (OUT / "scores.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("hypotheses", "retention")}, indent=1))


# ------------------------------------------------------------------ check


def check(_: argparse.Namespace) -> None:
    """No model and no item text: wiring, the selection counts, the statistics on toy data."""
    import numpy as np

    assert D14.SEQ == F.SEQ == 640 and SEED == 1
    assert X56.verify_one is V.verify_one  # check 5 installed
    toy_base = {"b1": {"correct": True, "answer": "up"}, "b2": {"correct": False, "answer": "up"},
                "b3": {"correct": True, "answer": "up"}}
    by = {k: {"id": k, "kind": "label", "options": ["up", "down"], "gold": "up"} for k in toy_base}
    twins = [{"id": "t1", "twin_of": "b1", "twin": "flip"}, {"id": "t2", "twin_of": "b2", "twin": "flip"},
             {"id": "t3", "twin_of": "b3", "twin": "flip"}, {"id": "t4", "twin_of": "b1", "twin": "hold"}]
    tg = {"t1": {"correct": True, "answer": "down"}, "t2": {"correct": True, "answer": "down"},
          "t3": {"correct": False, "answer": "up"}, "t4": {"correct": True, "answer": "up"}}
    fr, hs = twin_counts(toy_base, tg, by, twins)
    assert fr[0] == 50.0 and hs[0] == 100.0, (fr, hs)
    Wt = np.array([[1, 1, 0, 1], [0, 0, 2, 0]], float)
    fr, _ = twin_counts(toy_base, tg, by, twins, Wt)
    assert fr[0] == 100.0 and fr[1] == 0.0
    assert YEAR_FIG.search("Revenue: 2025: 78,388; 2024: 59,202")
    assert not YEAR_FIG.search("Revenue rose from 59,202 to 78,388.")
    rep: dict = {"checks": "pass"}
    if F.E.DRIVE.exists():
        pool = X56.pool()
        sel = V.select(GEN_ITEMS, PRIOR_ALL)
        n_pf = sum(V.prior_first(it) for it in pool)
        rep["pool items"] = len(pool)
        rep["items selected (11,000 balanced plus prior-first)"] = len(sel)
        rep["prior-first pool items"] = n_pf
        rep["prior-first among the first 11,000"] = n_pf - (len(sel) - GEN_ITEMS)
        pf = pf_items()
        rep["prior-first test base items, companies"] = [len(pf), len({i["cik"] for i in pf})]
        rep["development flip twins"] = len(D74.dev_twins())
        gen = [r for r in jl(M.OUT / "sets" / "F2-8k.jsonl") if r["src"] != "factory"]
        rep["F2-8k general rows"] = dict(collections.Counter(r["src"] for r in gen))
        for a in ["P0", "F2-8k", "T"]:
            assert runs_path("rtest", a).exists(), a
        for a in ["P0", "F2-8k"]:
            assert runs_path("twins", a).exists() and runs_path("btest", a).exists() and runs_path("seca", a).exists(), a
        for a in ["F2-8k", "T"]:
            assert runs_path("dtwins", a).exists(), a
        assert runs_path("rdev", "F2-8k").exists() and runs_path("bdev", "F2-8k").exists()
    print(json.dumps(rep, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    sub.add_parser("check").set_defaults(fn=check)
    c = sub.add_parser("chains")
    c.add_argument("--items", type=int, default=GEN_ITEMS)
    c.set_defaults(fn=chains)
    sub.add_parser("verify").set_defaults(fn=verify)
    sub.add_parser("factory").set_defaults(fn=factory)
    sub.add_parser("sets").set_defaults(fn=sets)
    sub.add_parser("train").set_defaults(fn=train)
    r = sub.add_parser("run")
    r.add_argument("--arm", required=True, choices=ARMS_PF)
    r.add_argument("--set", required=True, choices=SETS)
    r.set_defaults(fn=run)
    sub.add_parser("devscore").set_defaults(fn=devscore)
    sub.add_parser("queue").set_defaults(fn=queue)
    sub.add_parser("score").set_defaults(fn=score)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
