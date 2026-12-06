"""EXP-0077: S1 F3, on-policy distillation from the 4B, and a majority of 8 samples at test (pre-registered).

The registry entry EXP-0077 (approved by the owner on 2026-12-03, with EXP-0076) is the plan; this
script runs it after EXP-0076. The start S is the higher development R score of F2-8k and EXP-0076's
H (ties to F2-8k). Each round the current student samples one response to each of 2,500 prompts
(2,000 factory prompts from pool items neither F2-8k's nor H's set used, in balanced order, round 2
taking the next 2,000; 250 GSM8K problems and 250 B training items neither set used), at temperature
1.0 and top-p 1.0 within the factory's room cap, and trains on them: the per-token reverse KL from the
student's distribution to the 4B's over the full vocabulary, at every response position (the end
token included when the student stopped), the 4B scoring the student's own prompt and sample.
AdamW 5e-6, 20 warm-up steps, cosine to the round's last step, batch 1, embeddings frozen, one pass,
seed 1, gradient checkpointing as EXP-0014.

  check      no model: the KL against a numpy reference, the 4B's and the 0.8B's tokenizers, prompt
             counts; ``--models``: one 640-token step with both models (memory, seconds a step)
  start      S from development (EXP-0059's F2-8k run and EXP-0076's H run)
  prompts    the round's 2,500 prompts
  sample     the current student's samples (sampling seed EXP-0070's SEED0 + 1,000 x round + batch start)
  train      one round of on-policy distillation
  run        an arm on rdev, bdev, rtest, twins, btest or seca (EXP-0059's inference)
  gate       round 1 more than 3 points below S on development R: no round 2
  maj        8 samples an item as EXP-0073 (EXP-0051's sampling, seed 20261126 + item index)
  devscore   development; maj@8's student M
  score      HF4a, HF4b, HM and the descriptive outputs, to scores.json (aggregates only)
  queue      every step in the registered order

Test items are read by the program only; nothing here prints their text.

    conda run --no-capture-output -n py313 python research/experiments/exp0077_s1f_f3_onpolicy.py check
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0051_s1f_diagnostics as D51  # noqa: E402  (frozen; sampling for maj@8)
import exp0059_s1f_main as M  # noqa: E402  (frozen; draws, grading, statistics, F2-8k)
import exp0071_s1f_factory_v21 as F71  # noqa: E402  (frozen; the math prompt)
import exp0073_s1f_room_f2 as D73  # noqa: E402  (frozen; F2-8k's development samples)
import exp0076_s1f_heading_fix as X76  # noqa: E402  (frozen once run; H, its runs, twin statistics)

R, C, E, S, F, X56 = M.R, M.C, M.E, M.S, M.F, M.X56
OUT = M.OUT.parent / "exp0077"
SEED = 1
ROUNDS = 2
N_FAC, N_MATH, N_B = 2_000, 250, 250
LR, WARMUP = 5e-6, 20
TEMP, TOP_P = 1.0, 1.0
SAMPLE_BATCH = 16
DEV_GATE = 3.0
HF4B_MARGIN = 2.0
BUDGET = S.BUDGET_GIB * S.GIB


def jl(path: Path) -> list[dict]:
    return M.jl(path)


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1), encoding="utf-8")


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ arms


def s_arm() -> str:
    return load(OUT / "start.json")["S"]


def f3_arm() -> str:
    return "F3-r2" if load(OUT / "gate.json")["round 2"] else "F3-r1"


def resolve(arm: str) -> str:
    if arm == "S":
        return s_arm()
    if arm == "F3":
        return f3_arm()
    if arm == "M":
        return load(OUT / "dev.json")["M"]
    return arm


def weights(arm: str) -> Path:
    if arm == "F2-8k":
        return M.weights("F2-8k")
    if arm == "H":
        return X76.weights()
    return OUT / "checkpoints" / arm / "final.safetensors"


def load_arm(arm: str):
    return E.load_model(E.STUDENT, weights(arm))


def rpath(set_name: str, arm: str) -> Path:
    if arm.startswith("F3"):
        return OUT / "runs" / set_name / f"{arm}.jsonl"
    return X76.runs_path(set_name, arm)


def mpath(set_name: str, arm: str) -> Path:
    """maj@8 samples; F2-8k's development samples are EXP-0073's, drawn the same way."""
    if arm == "F2-8k" and set_name == "rdev":
        return D73.OUT / "samples" / "F2-8k.jsonl"
    return OUT / "maj" / set_name / f"{arm}.jsonl"


# ------------------------------------------------------------------ start and prompts


def dev_r(arm: str) -> float:
    dev = M.eval_set("rdev")
    g = X76.graded("rdev", arm, dev) if not arm.startswith("F3") else graded("rdev", arm, dev)
    return round(R.macro(dev, [g[i["id"]]["correct"] for i in dev]), 1)


def start(_: argparse.Namespace) -> None:
    S.need_drive()
    r = {a: dev_r(a) for a in ["F2-8k", "H"]}
    s = "H" if r["H"] > r["F2-8k"] else "F2-8k"  # ties to F2-8k
    save(OUT / "start.json", {"development R": r, "S": s})
    print(json.dumps({"development R": r, "S": s}))


def used_ids() -> dict:
    out = collections.defaultdict(set)
    for p in (M.OUT / "sets" / "F2-8k.jsonl", X76.OUT / "sets" / f"{X76.ARM}.jsonl"):
        if not p.exists():
            sys.exit(f"missing {p}")
        for r in jl(p):
            out[r["src"]].add(r["id"])
    return out


def prompt_lists(tok) -> dict:
    """Both rounds' prompts in order: {"factory": [...], "math": [...], "B": [...]}, each row {id, src, text}."""
    used = used_ids()
    items = [it for it in X56.pool() if it["id"] not in used["factory"]]
    fac = []
    for it in M.balanced(items):
        text = F.chat(tok, it["prompt"])
        if F.room(len(tok.encode(text))) >= F.MIN_ROOM:
            fac.append({"id": it["id"], "src": "factory", "text": text})
        if len(fac) == ROUNDS * N_FAC:
            break
    math = [{"id": p["id"], "src": "math", "text": F.chat(tok, f"{p['question']}\n\n{F71.MATH_BRIEF}")}
            for p in F.math_problems(M.MATH_FILES) if p["id"] not in used["math"]][:ROUNDS * N_MATH]
    border = [it["id"] for it in jl(E.TRAIN)]
    random.Random(F.SEED0).shuffle(border)  # EXP-0059's B order
    btrain = {it["id"]: it for it in jl(E.TRAIN)}
    b = [{"id": i, "src": "B", "text": E.prompt_for(tok, btrain[i], E.STANDARD)}
         for i in border if i not in used["B"]][:ROUNDS * N_B]
    return {"factory": fac, "math": math, "B": b}


def prompts(a: argparse.Namespace) -> None:
    from transformers import AutoTokenizer

    S.need_drive()
    path = OUT / "rounds" / str(a.round) / "prompts.jsonl"
    if path.exists():
        return
    tok = AutoTokenizer.from_pretrained(str(S.model_path(E.STUDENT)))
    L = prompt_lists(tok)
    need = {"factory": N_FAC, "math": N_MATH, "B": N_B}
    rows = []
    for k, n in need.items():
        if len(L[k]) < ROUNDS * n:
            sys.exit(f"{k}: {len(L[k])} unused prompts; need {ROUNDS * n}")
        rows += L[k][(a.round - 1) * n:a.round * n]
    random.Random(SEED + a.round).shuffle(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(json.dumps({"round": a.round, "prompts": dict(collections.Counter(r["src"] for r in rows))}))


# ------------------------------------------------------------------ sampling and training


def student_for_round(r: int) -> str:
    return s_arm() if r == 1 else f"F3-r{r - 1}"


def sample(a: argparse.Namespace) -> None:
    import mlx.core as mx
    from mlx_lm.generate import batch_generate
    from mlx_lm.sample_utils import make_sampler

    S.need_drive()
    base = OUT / "rounds" / str(a.round)
    path = base / "samples.jsonl"
    done = {r["id"] for r in jl(path)}
    todo = [r for r in jl(base / "prompts.jsonl") if r["id"] not in done]
    if not todo:
        return
    model, tok = load_arm(student_for_round(a.round))
    eos = tok.eos_token_id
    ends = set(getattr(tok, "eos_token_ids", None) or [eos])
    with open(path, "a", encoding="utf-8") as fh:
        for b in range(0, len(todo), SAMPLE_BATCH):
            chunk = todo[b:b + SAMPLE_BATCH]
            ids = [tok.encode(r["text"]) for r in chunk]
            caps = [F.room(len(x)) for x in ids]
            seed = F.SEED0 + 1000 * a.round + b
            mx.random.seed(seed)
            t0 = time.time()
            res = batch_generate(model, tok, ids, max_tokens=caps, sampler=make_sampler(temp=TEMP, top_p=TOP_P),
                                 return_token_ids=True)
            secs = time.time() - t0
            for r, p, cap, toks in zip(chunk, ids, caps, res.token_ids):
                toks = list(toks)
                stop = len(toks) < cap
                resp = toks + ([eos] if stop and (not toks or toks[-1] not in ends) else [])
                fh.write(json.dumps({"id": r["id"], "src": r["src"], "seed": seed, "cap": cap,
                                     "finish": "stop" if stop else "length", "tokens": p + resp, "offset": len(p),
                                     "batch_seconds": round(secs, 2)}) + "\n")
            fh.flush()


def kl_terms(logits_s, logp_t):
    """Mean over positions of sum_v p_s(v) (log p_s(v) - log p_t(v)); logits_s and logp_t are (positions, vocab)."""
    import mlx.core as mx

    logp_s = logits_s - mx.logsumexp(logits_s, axis=-1, keepdims=True)
    return (mx.exp(logp_s) * (logp_s - logp_t)).sum(axis=-1).mean()


def setup_training(student: str):
    import mlx.core as mx
    from mlx_lm.tuner.trainer import grad_checkpoint

    mx.set_memory_limit(int(BUDGET))
    mx.set_cache_limit(S.GIB)
    model, tok = load_arm(student)
    model.freeze()
    for layer in model.layers:  # every block; embeddings frozen (EXP-0014)
        layer.unfreeze()
    grad_checkpoint(model.layers[0])
    model.train()  # as mlx_lm's trainer: the gated-delta layers use differentiable ops, not the Metal kernel
    teacher, ttok = E.load_model(E.TEACHER)
    teacher.freeze()
    return model, tok, teacher, ttok


def vocab(model, teacher) -> tuple[int, int, int]:
    """Output widths of the student and the 4B, and the width the KL uses (the smaller)."""
    import mlx.core as mx

    x = mx.array([[1, 2, 3]])
    vs, vt = model(x).shape[-1], teacher(x).shape[-1]
    return vs, vt, min(vs, vt)


def step_fn(model, teacher, opt):
    import mlx.core as mx
    import mlx.nn as nn

    V = vocab(model, teacher)[2]

    def loss_fn(m, x, off, logp_t):
        logits = m(x[None, :-1])[0, off - 1:, :V].astype(mx.float32)
        return kl_terms(logits, logp_t)

    vg = nn.value_and_grad(model, loss_fn)

    def one(tokens: list[int], off: int) -> float:
        x = mx.array(tokens)
        lt = teacher(x[None, :-1])[0, off - 1:, :V].astype(mx.float32)
        logp_t = mx.stop_gradient(lt - mx.logsumexp(lt, axis=-1, keepdims=True))
        mx.eval(logp_t)
        loss, grads = vg(model, x, off, logp_t)
        opt.update(model, grads)
        mx.eval(model.parameters(), opt.state, loss)
        return float(loss)

    return one


def schedule(total: int):
    import mlx.optimizers as optim

    return optim.join_schedules([optim.linear_schedule(1e-8, LR, WARMUP),
                                 optim.cosine_decay(LR, max(1, total - WARMUP))], [WARMUP])


def optimizer(total: int):
    import mlx.optimizers as optim

    return optim.AdamW(learning_rate=schedule(total))


def train(a: argparse.Namespace) -> None:
    import mlx.core as mx
    import numpy as np
    from mlx.utils import tree_flatten

    S.need_drive()
    arm = f"F3-r{a.round}"
    ck = OUT / "checkpoints" / arm
    if (ck / "train_log.json").exists():
        return
    rows = jl(OUT / "rounds" / str(a.round) / "samples.jsonl")
    n_prompts = len(jl(OUT / "rounds" / str(a.round) / "prompts.jsonl"))
    if len(rows) != n_prompts:
        sys.exit(f"round {a.round}: {len(rows)} samples of {n_prompts}")
    random.Random(SEED).shuffle(rows)
    np.random.seed(SEED)
    mx.random.seed(SEED)
    model, tok, teacher, _ = setup_training(student_for_round(a.round))
    opt = optimizer(len(rows))
    one = step_fn(model, teacher, opt)
    log, acc, t0, tl = [], [], time.time(), time.time()
    for k, r in enumerate(rows, 1):
        acc.append(one(r["tokens"], r["offset"]))
        if mx.get_peak_memory() > BUDGET:
            raise RuntimeError(f"peak memory passed {S.BUDGET_GIB} GiB")
        if k % 10 == 0 or k == len(rows):
            log.append({"iteration": k, "kl": round(float(np.mean(acc)), 5), "seconds_per_step": round((time.time() - tl) / len(acc), 2),
                        "peak_memory": round(mx.get_peak_memory() / S.GIB, 2)})
            print(json.dumps(log[-1]), flush=True)
            acc, tl = [], time.time()
    ck.mkdir(parents=True, exist_ok=True)
    mx.save_safetensors(str(ck / "final.safetensors"), dict(tree_flatten(model.trainable_parameters())))
    info = {"arm": arm, "start": student_for_round(a.round), "steps": len(rows), "wall_s": round(time.time() - t0, 1),
            "peak_gib": round(mx.get_peak_memory() / S.GIB, 2),
            "kl first 100 / last 100": [round(float(np.mean([x["kl"] for x in log[:10]])), 5),
                                        round(float(np.mean([x["kl"] for x in log[-10:]])), 5)],
            "by source": dict(collections.Counter(r["src"] for r in rows)),
            "finish": dict(collections.Counter(r["finish"] for r in rows)), "log": log}
    save(ck / "train_log.json", info)


# ------------------------------------------------------------------ running and voting


def eval_set(name: str) -> list[dict]:
    return M.eval_set(name)


def run(a: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    arm = resolve(a.arm)
    if not arm.startswith("F3"):
        sys.exit("only F3 arms run here; the other arms' runs are saved")
    path = rpath(a.set, arm)
    path.parent.mkdir(parents=True, exist_ok=True)
    if a.set == "seca":
        from learnai.finbench import load_problems

        done = {r["uid"] for r in jl(path)}
        probs = [p for p in load_problems(E.SECA_N, seed=E.BOOT_SEED) if p.uid not in done]
        if not probs:
            return
        model, tok = load_arm(arm)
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
    model, tok = load_arm(arm)
    for it in todo:
        if a.set in ("bdev", "btest"):
            row = E.answer(model, tok, it, E.STANDARD, 512)
        else:
            row = C.answer(model, tok, it, M.STD_R, M.CAP, False)
        row["peak_gib"] = round(mx.get_peak_memory() / S.GIB, 2)
        E.append(path, row)


def maj(a: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    arm = resolve(a.arm)
    path = mpath(a.set, arm)
    path.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in jl(path)}
    its = eval_set(a.set)
    if all(i["id"] in done for i in its):
        return
    model, tok = load_arm(arm)
    for n, it in enumerate(its):
        if it["id"] in done:
            continue
        for row in D51.sample_batch(model, tok, it, D51.SEED0 + n):
            row["peak_gib"] = round(mx.get_peak_memory() / S.GIB, 2)
            E.append(path, row)


def vote_vector(set_name: str, arm: str, its: list[dict]):
    """EXP-0051's majority vote over 8 samples, ties to the earliest sample (as EXP-0073)."""
    import numpy as np

    by = {i["id"]: i for i in its}
    samp = collections.defaultdict(list)
    for r in jl(mpath(set_name, arm)):
        if r["id"] in by:
            samp[r["id"]].append({**r, **R.grade_r(by[r["id"]], r["response"])})
    if len(samp) != len(its) or any(len(v) != D51.K for v in samp.values()):
        sys.exit(f"maj {set_name} {arm}: {len(samp)} of {len(its)} items")

    def vote(i):
        ss = sorted(samp[i["id"]], key=lambda s: s["sample"])
        counts = collections.Counter(R.norm(str(s["answer"])) for s in ss if s["answer"] is not None)
        if not counts:
            return 0.0
        top = max(counts.values())
        for s in ss:
            if s["answer"] is not None and counts[R.norm(str(s["answer"]))] == top:
                return float(s["correct"])
        return 0.0

    return np.array([vote(i) for i in its])


# ------------------------------------------------------------------ development and scoring


def graded(set_name: str, arm: str, items: list[dict]) -> dict:
    if not arm.startswith("F3"):
        return X76.graded(set_name, arm, items)
    rows = {r["id"]: r for r in jl(rpath(set_name, arm))}
    if len(rows) != len(items) or any(i["id"] not in rows for i in items):
        sys.exit(f"{set_name} {arm}: {len(rows)} of {len(items)} responses")
    return {i["id"]: {**rows[i["id"]], **R.grade_r(i, rows[i["id"]]["response"])} for i in items}


def b_correct(set_name: str, arm: str, its: list[dict]):
    import numpy as np

    rows = {r["id"]: r for r in jl(rpath(set_name, arm))}
    if len(rows) != len(its):
        sys.exit(f"{set_name} {arm}: {len(rows)} of {len(its)} responses")
    return np.array([E.V.grade(i, rows[i["id"]]["response"], "off")["correct"] for i in its], float)


def gate(_: argparse.Namespace) -> None:
    S.need_drive()
    s, r1 = dev_r(s_arm()), dev_r("F3-r1")
    res = {"S": s_arm(), "S development R": s, "F3-r1 development R": r1, "round 2": bool(r1 >= s - DEV_GATE)}
    save(OUT / "gate.json", res)
    print(json.dumps(res))


def devscore(_: argparse.Namespace) -> None:
    import numpy as np

    S.need_drive()
    dev, bdev = eval_set("rdev"), eval_set("bdev")
    arms = [s_arm(), "F3-r1"] + (["F3-r2"] if load(OUT / "gate.json")["round 2"] else [])
    res = {a: {"R": dev_r(a), "B": round(100 * float(np.mean(b_correct("bdev", a, bdev))), 1)} for a in arms}
    mj = {a: round(R.macro(dev, vote_vector("rdev", a, dev)), 1) for a in [s_arm(), f3_arm()]}
    m = f3_arm() if mj[f3_arm()] > mj[s_arm()] else s_arm()  # ties to S
    out = {"greedy": res, "maj@8": mj, "S": s_arm(), "F3": f3_arm(), "M": m}
    save(OUT / "dev.json", out)
    print(json.dumps(out, indent=1))


def score(_: argparse.Namespace) -> None:
    import numpy as np
    from learnai.finbench import grade as fgrade, problem_for

    S.need_drive()
    s, f3, m = s_arm(), f3_arm(), load(OUT / "dev.json")["M"]
    res: dict = {"start": load(OUT / "start.json"), "gate": load(OUT / "gate.json"), "development": load(OUT / "dev.json")}
    base, twins = eval_set("rtest"), eval_set("twins")
    by = {i["id"]: i for i in base}
    arms = sorted({s, f3, m, "T", "P0"})
    G = {a: graded("rtest", a, base) for a in arms}
    boot = R.Boot([i["cik"] for i in base + twins])  # EXP-0059's resamples
    W = boot.weights([i["cik"] for i in base])

    def corr(a):
        return np.array([G[a][i["id"]]["correct"] for i in base], float)

    def diff(x, y):
        return round(R.macro(base, x) - R.macro(base, y), 1), R.ci(R.macro(base, x, W) - R.macro(base, y, W))

    tab = {a: {"R": round(R.macro(base, corr(a)), 1), "R_ci": R.ci(R.macro(base, corr(a), W)),
               "by_template": {t: round(R.macro([i for i in base if i["template"] == t],
                                                corr(a)[[k for k, i in enumerate(base) if i["template"] == t]]), 1)
                               for t in R.TEMPLATES},
               "forced": round(100 * np.mean([G[a][i["id"]]["forced"] for i in base]), 1),
               "generated_tokens_mean": round(float(np.mean([G[a][i["id"]]["generated_tokens"] for i in base])), 1)}
           for a in arms}
    mv = vote_vector("rtest", m, base)
    tab[f"maj@8 {m}"] = {"R": round(R.macro(base, mv), 1), "R_ci": R.ci(R.macro(base, mv, W))}

    hyp = {}
    d, c = diff(corr(f3), corr(s))
    hyp["HF4a"] = {f"{f3} - {s}, R": d, "ci95": c, "supported": bool(c[0] > 0)}
    bt = eval_set("btest")
    bw = R.Boot([i["cik"] for i in bt])
    Wb = bw.weights([i["cik"] for i in bt])
    cb = {a: b_correct("btest", a, bt) for a in (s, f3)}
    db = 100 * (Wb @ (cb[f3] - cb[s])) / Wb.sum(axis=1)
    hyp["HF4b"] = {f"{f3} - {s}, B test": round(100 * float(cb[f3].mean() - cb[s].mean()), 1), "ci95": R.ci(db),
                   "supported": bool(R.ci(db)[0] > -HF4B_MARGIN)}
    d, c = diff(mv, corr(m))
    hyp["HM"] = {f"maj@8 - greedy, {m}, R": d, "ci95": c, "supported": bool(c[0] > 0)}
    res["hypotheses"] = hyp

    tw = {}
    for a in (s, f3):
        gt = graded("twins", a, twins)
        fr, hs = X76.twin_counts(G[a], gt, by, twins)
        tw[a] = {"flip_rate": round(float(fr[0]), 1), "hold_stability": round(float(hs[0]), 1),
                 "flip_rate_by_template": X76.by_template_flip(G[a], gt, by, twins)}
    ret = {}
    for a in (s, f3):
        sa = collections.defaultdict(list)
        for r in jl(rpath("seca", a)):
            p = problem_for(r["uid"])
            sa[p.source].append(fgrade(p, r["response"], thinking=False)["correct"])
        ret[a] = {"B_test": round(100 * float(cb[a].mean()), 1),
                  "section_A": {k: round(100 * sum(v) / len(v), 1) for k, v in sa.items()}}
    mrows = [r for r in jl(mpath("rtest", m))]
    res["test"] = {"n": {"base": len(base), "companies": len({i["cik"] for i in base}), "twins": len(twins), "B": len(bt)},
                   "scores": tab, "twins": tw, "retention": ret,
                   "maj@8 vs T": dict(zip(["R", "ci95"], diff(mv, corr("T")))),
                   "maj@8 generated tokens per item": round(float(np.mean([r["generated_tokens"] for r in mrows])) * D51.K, 1)}
    res["training"] = {f"F3-r{r}": {k: v for k, v in load(OUT / "checkpoints" / f"F3-r{r}" / "train_log.json").items() if k != "log"}
                       for r in (1, 2) if (OUT / "checkpoints" / f"F3-r{r}" / "train_log.json").exists()}
    save(OUT / "scores.json", res)
    print(json.dumps({k: res[k] for k in ("hypotheses",)}, indent=1))


# ------------------------------------------------------------------ queue


def step(*args: str) -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *args, flush=True)
    if subprocess.run([sys.executable, __file__] + list(args)).returncode != 0:
        sys.exit(f"step failed: {args}")


def queue(_: argparse.Namespace) -> None:
    S.need_drive()
    if not (X76.OUT / "dev.json").exists():
        sys.exit("EXP-0076's development step has not run")
    if not (OUT / "model_check.json").exists():
        step("check", "--models")
    if not load(OUT / "model_check.json")["within budget"]:
        sys.exit("one step with both models passes the memory budget: stop for the owner")
    step("start")
    for r in range(1, ROUNDS + 1):
        if r == 2:
            step("gate")
            if not load(OUT / "gate.json")["round 2"]:
                break
        step("prompts", "--round", str(r))
        step("sample", "--round", str(r))
        step("train", "--round", str(r))
        for s in ("rdev", "bdev"):
            step("run", "--arm", f"F3-r{r}", "--set", s)
    step("maj", "--arm", "S", "--set", "rdev")
    step("maj", "--arm", "F3", "--set", "rdev")
    step("devscore")
    for s in ("rtest", "twins", "btest", "seca"):
        step("run", "--arm", "F3", "--set", s)
    step("maj", "--arm", "M", "--set", "rtest")
    step("score")


# ------------------------------------------------------------------ check


def check(a: argparse.Namespace) -> None:
    import mlx.core as mx
    import numpy as np

    rep: dict = {}
    rng = np.random.default_rng(0)
    ls, lt = rng.normal(size=(7, 50)) * 3, rng.normal(size=(7, 50)) * 3
    ps = np.exp(ls - ls.max(1, keepdims=True)); ps /= ps.sum(1, keepdims=True)
    pt = np.exp(lt - lt.max(1, keepdims=True)); pt /= pt.sum(1, keepdims=True)
    ref = float(np.mean(np.sum(ps * (np.log(ps) - np.log(pt)), axis=1)))
    ltm = mx.array(lt, dtype=mx.float32)
    got = float(kl_terms(mx.array(ls, dtype=mx.float32), ltm - mx.logsumexp(ltm, axis=-1, keepdims=True)))
    assert abs(got - ref) < 1e-4, (got, ref)
    assert abs(float(kl_terms(ltm, ltm - mx.logsumexp(ltm, axis=-1, keepdims=True)))) < 1e-5
    rep["KL against numpy"] = [round(got, 6), round(ref, 6)]
    sched = schedule(100)
    lrs = [float(sched(mx.array(k))) for k in (0, WARMUP, 60, 100)]
    assert abs(lrs[1] - LR) < 1e-9 and lrs[0] < lrs[1] and lrs[3] < lrs[2] < lrs[1] and lrs[3] < 1e-8, lrs
    rep["learning rate at steps 0, 20, 60, 100"] = lrs
    if F.E.DRIVE.exists():
        from transformers import AutoTokenizer

        ts = AutoTokenizer.from_pretrained(str(S.model_path(E.STUDENT)))
        tt = AutoTokenizer.from_pretrained(str(S.model_path(E.TEACHER)))
        assert ts.get_vocab() == tt.get_vocab() and ts.eos_token_id == tt.eos_token_id
        probe = F.chat(ts, "Revenue: 2025: 78,388; 2024: 59,202. Growth = (78,388 - 59,202) / 59,202 = 32.4%. \\boxed{up}")
        assert ts.encode(probe) == tt.encode(probe)
        rep["tokenizers"] = {"same vocabulary": True, "vocabulary size": len(ts.get_vocab()), "same ids on a probe": True}
        if (X76.OUT / "sets" / f"{X76.ARM}.jsonl").exists():
            L = prompt_lists(ts)
            rep["unused prompts available"] = {k: len(v) for k, v in L.items()}
            for k, n in (("factory", N_FAC), ("math", N_MATH), ("B", N_B)):
                assert len(L[k]) >= ROUNDS * n, (k, len(L[k]))
        else:
            rep["unused prompts available"] = "after EXP-0076's set exists"
        if a.models:
            rep["models"] = model_check()
            save(OUT / "model_check.json", rep["models"])
    print(json.dumps({"checks": "pass", **rep}, indent=1))


def model_check() -> dict:
    """One-step timing and memory with both models at 640 tokens (F2-8k's weights; nothing saved)."""
    import mlx.core as mx

    rows = sorted(jl(M.OUT / "sets" / "F2-8k.jsonl"), key=lambda r: -len(r["tokens"]))[:4]
    model, tok, teacher, _ = setup_training("F2-8k")
    vs, vt, _ = vocab(model, teacher)
    opt = optimizer(100)
    one = step_fn(model, teacher, opt)
    secs, kls = [], []
    for r in rows:
        t0 = time.time()
        kls.append(one(r["tokens"], r["offset"]))
        secs.append(time.time() - t0)
    peak = mx.get_peak_memory()
    return {"sequence tokens": [len(r["tokens"]) for r in rows], "student vocab": vs, "teacher vocab": vt,
            "kl": [round(k, 4) for k in kls], "seconds per step after the first": round(sum(secs[1:]) / len(secs[1:]), 2),
            "peak_gib": round(peak / S.GIB, 2), "within budget": bool(peak <= BUDGET)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    c = sub.add_parser("check")
    c.add_argument("--models", action="store_true")
    c.set_defaults(fn=check)
    sub.add_parser("start").set_defaults(fn=start)
    for name, fn in (("prompts", prompts), ("sample", sample), ("train", train)):
        p = sub.add_parser(name)
        p.add_argument("--round", type=int, required=True, choices=range(1, ROUNDS + 1))
        p.set_defaults(fn=fn)
    r = sub.add_parser("run")
    r.add_argument("--arm", required=True, choices=["F3", "F3-r1", "F3-r2"])
    r.add_argument("--set", required=True, choices=["rdev", "bdev", "rtest", "twins", "btest", "seca"])
    r.set_defaults(fn=run)
    m = sub.add_parser("maj")
    m.add_argument("--arm", required=True, choices=["S", "F3", "M"])
    m.add_argument("--set", required=True, choices=["rdev", "rtest"])
    m.set_defaults(fn=maj)
    sub.add_parser("gate").set_defaults(fn=gate)
    sub.add_parser("devscore").set_defaults(fn=devscore)
    sub.add_parser("queue").set_defaults(fn=queue)
    sub.add_parser("score").set_defaults(fn=score)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
