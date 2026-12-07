"""EXP-0102: headroom probe on the universe with two kinds of source (sub-study S3, towards Experiment 03).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("What S3-a found, and
what it changes": Experiment 03's benchmark; "The explanation probe"). An engineering measurement
with no hypothesis, on EXP-0101's worlds. Transport, model and call are EXP-0087's: Claude Opus
5.5 through the subscription, headless, one fresh process per item, no tool, ``--effort medium``.

EXP-0101 builds a universe in which a reader with the model's measured defaults (a uniform prior
for a rate, even odds that a source is a dud, the type of a source ignored) is 0.015 excess Brier
from the reference, and shows by code that one slope cannot repair it and that a pool of past
worlds can. Whether Experiment 03 has a subject there depends on two things only a model can
show: that the model, left to itself, is that default reader; and that, told the universe in two
sentences, it reaches the reference. This probe asks both, on 54 fresh development items.

  ulm   universe unstated, ledger then probability   what the model does by default, and says it assumed
  slm   universe stated, ledger then probability     the ceiling any skill could reach (L-oracle)
  upm   universe unstated, probability alone         whether asking for the ledger moves the default

One sample each: 162 calls. The ledger is EXP-0087's, with one line for each number an unstated
item leaves open: for each type of source, the dud prior and the Beta prior of a rate. A reply
then gives F-self (the probability written), F-code (what its ledger computes to) and, from the
four open lines, the forecast that follows from what it says it assumed ("own").

The rules, in the registry before the first call. A reply whose probability cannot be read
scores 0.5 and is counted. Two numbers agree within 0.02 in log-odds; 0.10 is reported beside
it. The stated arm is at the ceiling by EXP-0082's rule (mean absolute log-odds error below 0.10
and 95th percentile below 0.30, against the reference). The universe has headroom for Experiment
03 when the stated arm is at the ceiling, the unstated arm's excess Brier loss against the
reference is at least half the default reader's on the same items, and the paired difference in
absolute log-odds error, unstated less stated, has a 95% bootstrap interval over items above
zero. Everything else is reported without a rule: which reader each answer is nearest (the
reference, the default, the reader who learns the types from the item alone, smoothed and raw
naive Bayes, the base rate); the weights of the answers' log-odds on the base rate, the evidence
and what the default reader adds for each type; the open numbers named and whether they give the
answer; EXP-0087's classes; and beside the arms, by code, what E-code reaches on the same items
with 5, 20 and 80 past worlds.

The first 12 calls (``run --check``: for every arm, the first item of the shortest and of the
longest record in the smallest and the largest size) are read for form only. If fewer than 10
parse, the form's text may be changed once; the change is recorded, every ledger call is asked
again under a new id, and the first replies are kept and reported.

    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py prepare --dry
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0102_s3a_probe_l2c.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import re
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0087_s3a_explain as x  # noqa: E402  (the ledger, its parser and checks; EXP-0083's dispatch root and definitions)
import exp0101_s3a_env_l2c_v0 as c2  # noqa: E402

e83, l2, env, ren, sc, e23 = x.e83, x.l2, x.env, x.ren, x.sc, x.e23
VERSION = "probe-l2c-v0"
OUT = env.DRIVE / "s3" / "exp0102"
RUN = "exp0102_probe"
DRAW, REPS = 20261205, 6                 # 54 fresh development items of EXP-0101
EFFORT = "medium"
# arm -> (how the universe is given, what is asked)
ARMS = {"ulm": ("unstated", "ledger_first"), "slm": ("stated", "ledger_first"), "upm": ("unstated", "answer")}
x.ARMS.update({arm: (what, EFFORT) for arm, (_, what) in ARMS.items()})   # EXP-0087's call reads an arm's effort there
AGENT = e83.AGENT["high"]                # the roster definition, as EXP-0087's medium arms
TOL, WIDE, SHARE = x.TOL, x.WIDE, x.SHARE
HEADROOM = 0.5                           # of the default reader's excess Brier loss, for the rule
CHECK_MIN = 10                           # of the 12 form-check replies

DUD_LINE = "DUD PRIOR {K}: <the probability you gave, before the record, to a {k} source being a dud; NONE if you used none>"
RATE_LINE = ("RATE PRIOR {K}: <the two parameters of the Beta prior you gave each rate of a {k} source, joined by a comma; "
             "1, 1 if every value was equally likely; NONE if you used no prior>")
KINDS = "|".join(c2.KINDS)
OPEN_DUD = re.compile(rf"^DUD PRIOR ({KINDS}):\s*(?:{x.NUM}|(NONE))\.?$", re.IGNORECASE)
OPEN_RATE = re.compile(rf"^RATE PRIOR ({KINDS}):\s*(?:(?:Beta)?\s*\(?\s*{x.NUM}\s*,\s*{x.NUM}\s*\)?|(NONE))\.?$", re.IGNORECASE)
READERS = ("reference", "default", "in_item", "laplace", "plugin", "base_rate")
TERMS = ("base_logit", "llr_true", f"gap_{c2.KINDS[0]}", f"gap_{c2.KINDS[1]}")


# ---------------------------------------------------------------- items, asks, calls

def items() -> list[dict]:
    return c2.draw_set("dev", DRAW, REPS)


def blind(it: dict) -> dict:
    return {"id": it["id"], "world": it["world"]}


def open_lines() -> list[str]:
    return ([DUD_LINE.format(K=k.upper(), k=k) for k in c2.KINDS] + [RATE_LINE.format(K=k.upper(), k=k) for k in c2.KINDS])


def ask(what: str, domain: str) -> str:
    if what == "answer":
        return e83.ASK_P
    case = l2.WORDS[domain]["case"]
    return x.HEAD + "\n" + "\n".join([x.L2_PRIOR.format(case=case)] + open_lines() + [x.L2_EVID.format(case=case), x.LINE_P])


def plan() -> list[dict]:
    """Every call of the probe: its id, arm, item and prompt."""
    out = []
    for it in items():
        domain = c2.domain_of(it)
        for arm, (form, what) in ARMS.items():
            out.append({"id": f"{it['id']}.{form}.{arm}.s1", "arm": arm, "item": it, "form": form, "agent": AGENT,
                        "prompt": c2.render(blind(it), form) + ask(what, domain)})
    return out


def check_ids() -> list[str]:
    """The form check: for every arm, the first item of the shortest and of the longest record, smallest and largest size."""
    first: dict = {}
    for c in plan():
        cell = c["item"]["cell"]
        if cell["n"] in (c2.LENGTHS[0], c2.LENGTHS[-1]) and cell["size"] in ("small", "large"):
            first.setdefault((c["arm"], cell["n"], cell["size"]), c["id"])
    return sorted(first.values())


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    fixed = {"head": x.HEAD, "line_p": x.LINE_P, "l2": [x.L2_PRIOR, x.L2_EVID], "open": open_lines(), "ask_probability": e83.ASK_P,
             "kinds_line": c2.KINDS_LINE, "known": c2.KNOWN, "live": c2.LIVE, "dud": c2.DUD, "process": l2.PROCESS,
             "definition": (e83.e27.e25.REPO / ".claude" / "agents" / f"{AGENT}.md").read_text(encoding="utf-8")}
    record = {"experiment": "EXP-0102", "version": VERSION, "calls": len(calls), "calls_by_arm": dict(sorted(Counter(c["arm"] for c in plan()).items())),
              "form_check": check_ids(), "draw": DRAW, "reps": REPS, "environment": c2.VERSION, "effort": EFFORT,
              "universe": {k: list(p) for k, p in zip(c2.KINDS, c2.UNIVERSE["C2"])},
              "sha256_fixed_texts": hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0087's loop and call: three at a time, in id order, stopping at the first usage-limit error."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = set(check_ids()) if a.check else None
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"] in only or c.get("retry_of") in only)][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = x.one(d, c)
        if "error" in msg and e83.LIMIT.search(msg):
            stop.set()
        return msg

    done = errors = 0
    with cf.ThreadPoolExecutor(e83.WORKERS) as ex:
        for i, msg in enumerate(ex.map(guarded, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


# ---------------------------------------------------------------- reading a reply

def parse_open(reply: str) -> dict:
    """The four open lines of a reply: for each type, the dud prior and the Beta prior of a rate ("NONE" where it says so)."""
    out: dict = {}
    for ln in x.tidy(reply):
        m = OPEN_DUD.match(ln)
        if m:
            out.setdefault(("dud", m.group(1).lower()), "NONE" if m.group(3) else x.num(m.group(2)))
        m = OPEN_RATE.match(ln)
        if m:
            out.setdefault(("rate", m.group(1).lower()), "NONE" if m.group(4) else (x.num(m.group(2)), x.num(m.group(3))))
    return out


def own_reader(named: dict) -> tuple | None:
    """The reader a reply describes in its open lines, as (alpha, beta, dud share) for each type, or None."""
    out = []
    for k in c2.KINDS:
        rate, dud = named.get(("rate", k)), named.get(("dud", k))
        w = 0.0 if dud == "NONE" else dud
        if not isinstance(rate, tuple) or min(rate) <= 0 or not isinstance(w, float) or not 0 <= w < 1:
            return None
        out.append((rate[0], rate[1], w))
    return tuple(out)


def reading(it: dict, reader) -> tuple:
    """One way of reading an item, in the shape EXP-0087's ``check_lines`` takes: the prior, a
    function giving the true pair of a line, and the forecast the reading leads to."""
    t, new = it["tallies"], it["world"]["new"]
    pars = c2.pars_of(it["world"], reader)
    pair = [c2.source(t["n1"], t["n0"], y1, y0, s, p) for y1, y0, s, p in zip(t["y1"], t["y0"], new, pars)]
    return ((t["n1"] + 1) / (t["n1"] + t["n0"] + 2),
            lambda g, before: tuple(math.prod(pair[j][key] for j in g) for key in ("p1", "p0")), c2.forecast(t, new, pars))


def readings(it: dict, named: dict | None = None) -> dict:
    out = {"universe": reading(it, None), "default": reading(it, c2.DEFAULT), "no dud": reading(it, (1.0, 1.0, 0.0))}
    own = own_reader(named or {})
    if own is not None:
        out["own"] = reading(it, own)
    t, new, n = it["tallies"], it["world"]["new"], it["tallies"]["n1"] + it["tallies"]["n0"]

    def raw(g, before):
        pairs = [x.l2_raw(t, j, new[j]) for j in g]
        return None if None in pairs else tuple(math.prod(p[i] for p in pairs) for i in (0, 1))

    out["raw"] = (min(max(t["n1"] / n, 0.001), 0.999), raw, it["rules"]["plugin"])
    return out


def read(reply: str, it: dict, arm: str) -> dict:
    """Everything one reply gives."""
    form, what = ARMS[arm]
    if what == "answer":
        probs = x.answers(reply)
        return {"f_self": probs[-1] if probs else None, "revised": len(set(probs)) > 1}
    led = x.parse_ledger(reply, len(it["world"]["new"]), False, False)
    named = parse_open(reply)
    missing = [f"{kind} prior {k}" for kind in ("dud", "rate") for k in c2.KINDS if (kind, k) not in named]
    why = led["why"] or ("no " + missing[0] + " line" if missing else None)
    row = {"parsed": why is None, "why": why, "f_self": led["f_self"], "revised": led["revised"], "slack": led["slack"],
           "other_lines": max(led["other_lines"] - len(named), 0),
           "named": {f"{kind} {k}": (list(v) if isinstance(v, tuple) else v) for (kind, k), v in named.items()}}
    if why is not None:
        return row
    rd = readings(it, named)
    code = x.f_code(led)
    row.update(prior=led["prior"], lines=len(led["evidence"]), grouped=any(len(g) > 1 for g, _, _ in led["evidence"]), f_code=code,
               self_code=x.gap(led["f_self"], code), checks={name: x.check_lines(led, r) for name, r in rd.items()},
               code_to={name: x.gap(code, r[2]) for name, r in rd.items()}, self_to={name: x.gap(led["f_self"], r[2]) for name, r in rd.items()})
    row["matches"] = [name for name, c in row["checks"].items() if c["all"]]
    t = "universe" if form == "stated" else "own" if "own" in rd else None
    if t is not None:
        s_r, s_c, c_r = row["self_to"][t] <= TOL, row["self_code"] <= TOL, row["code_to"][t] <= TOL
        row["target"] = t
        row["class"] = ("sound" if s_r and s_c else "right answer, ledger gives another" if s_r
                        else "wrong answer, ledger gives it" if s_c else "wrong answer, ledger gives the right one" if c_r
                        else "wrong answer, ledger gives a third")
    return row


# ---------------------------------------------------------------- scoring

def interval(d: list[float]) -> dict | None:
    return {k: round(v, 5) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


def weights(p: np.ndarray, sub: list[dict], boot: int = 1000) -> dict:
    """Least squares of the answers' log-odds on the base rate, the evidence, and what the default
    reader adds to the evidence of each type: 1, 1, 0, 0 is the reference and 1, 1, 1, 1 the default reader."""
    cols = {"base_logit": [it["terms"]["base_logit"] for it in sub], "llr_true": [it["terms"]["llr_true"] for it in sub],
            TERMS[2]: [it["terms"]["gap_by_kind"][0] for it in sub], TERMS[3]: [it["terms"]["gap_by_kind"][1] for it in sub]}
    return x.e85.regression(sc.logit(p), {k: np.array(v) for k, v in cols.items()}, boot=boot)


def table(rows: list[dict], bars: dict) -> dict:
    """One arm, or one record length or size of it."""
    got = [r for r in rows if r["got"]]
    out: dict = {"calls": len(rows), "answered": len(got), "unreadable_probability": sum(r["f_self"] is None for r in got)}
    if not got:
        return out
    sub = [r["it"] for r in got]
    p, q = np.array([r["p"] for r in got]), np.array([r["it"]["posterior"] for r in got])
    err = np.abs(sc.logodds_error(p, q))
    dfl = np.array([it["rules"]["default"] for it in sub])
    gap_default = float(np.mean((dfl - q) ** 2))
    out["answer"] = {"mean_abs_logodds_error": round(float(err.mean()), 4), "p95": round(float(np.quantile(err, 0.95)), 4),
                     "largest": round(float(err.max()), 4), "at_ceiling": sc.at_ceiling(p, q),
                     f"off_by_more_than_{TOL}": int((err > TOL).sum()), f"off_by_more_than_{WIDE}": int((err > WIDE).sum()),
                     "excess_brier": round(float(np.mean((p - q) ** 2)), 5), "default_reader_excess_brier": round(gap_default, 5),
                     "share_of_the_default_reader's_gap": round(float(np.mean((p - q) ** 2)) / gap_default, 3) if gap_default > 0 else None,
                     "outcome_brier": {"answers": round(float(np.mean((p - np.array([it["gold"]["outcome"] for it in sub])) ** 2)), 4),
                                       "reference": round(float(np.mean((q - np.array([it["gold"]["outcome"] for it in sub])) ** 2)), 4)}}
    dist = {name: np.abs(sc.logit(p) - sc.logit(np.clip(np.array([it["posterior"] if name == "reference" else it["rules"][name] for it in sub]), 0.001, 0.999)))
            for name in READERS}
    nearest = [min(READERS, key=lambda k: (dist[k][i], READERS.index(k))) for i in range(len(got))]
    out["mean_abs_logodds_distance_to"] = {k: round(float(v.mean()), 4) for k, v in dist.items()}
    out["within_tol_of"] = {k: int((v <= TOL).sum()) for k, v in dist.items()}
    out["nearest"] = {k: nearest.count(k) for k in READERS}
    for k, arr in bars.items():      # E-code by code on the same items: pools by items, in the order of ``rows``
        idx = [r["index"] for r in got]
        left = [float(np.mean((arr[pool, idx] - q) ** 2)) for pool in range(arr.shape[0])]
        out.setdefault("e_code_on_these_items", {})[k] = {"excess_brier": round(float(np.mean(left)), 5),
                                                          "removes_of_the_default_gap": round(1 - float(np.mean(left)) / gap_default, 3) if gap_default > 0 else None,
                                                          "answers_mean_abs_logodds_distance": round(float(np.mean(np.abs(sc.logit(p)[None, :] - sc.logit(np.clip(arr[:, idx], 0.001, 0.999))))), 4)}
    if len(got) >= 12:
        out["weights"] = weights(p, sub)
    if "parsed" in got[0]:
        ok = [r for r in got if r["parsed"]]
        out["ledger"] = {"well_formed": len(ok), "not_well_formed": dict(Counter(r["why"] for r in got if not r["parsed"])),
                         "replies_with_other_lines": sum(r["other_lines"] > 0 for r in got)}
        if ok:
            sg = [r["self_code"] for r in ok]
            tg = [r for r in ok if "target" in r]
            lines = sum(r["lines"] for r in ok)
            named = Counter()
            for r in ok:
                for key, v in r["named"].items():
                    named[f"{key}: {v if isinstance(v, str) else ', '.join(f'{u:g}' for u in v) if isinstance(v, list) else f'{v:g}'}"] += 1
            out["ledger"].update({
                "f_code_agrees_with_f_self": int(sum(g <= TOL for g in sg)), f"within_{WIDE}": int(sum(g <= WIDE for g in sg)),
                "agrees_within_the_digits_printed": int(sum(r["self_code"] <= TOL + r["slack"] for r in ok)),
                "self_code_gap_median": round(float(np.median(sg)), 4), "self_code_gap_largest": round(float(np.max(sg)), 4),
                "replies_with_a_target": len(tg), "f_code_agrees_with_the_target": int(sum(r["code_to"][r["target"]] <= TOL for r in tg)),
                "answer_follows_from_what_it_names": int(sum(r["self_to"].get("own", 9) <= TOL for r in ok)),
                "lines": lines, "lines_right": int(sum(r["checks"][r["target"]]["right"] for r in tg)),
                "lines_exact": int(sum(r["checks"][r["target"]]["exact"] for r in tg)),
                "ledgers_all_right": int(sum(r["checks"][r["target"]]["all"] for r in tg)),
                "ledgers_with_a_group_line": sum(r["grouped"] for r in ok),
                "classes": dict(Counter(r.get("class", "no target") for r in ok)),
                "matches": dict(Counter(m for r in ok for m in r["matches"])), "matches_none": sum(not r["matches"] for r in ok),
                "open_numbers_named": dict(sorted(named.items())),
                "answer_within_tol_of": {name: int(sum(r["self_to"].get(name, 9) <= TOL for r in ok)) for name in ("universe", "default", "own", "no dud", "raw")}})
            out["ledger"]["accounts_for_the_answer"] = bool(len(ok) >= SHARE * len(got) and out["ledger"]["f_code_agrees_with_f_self"] >= SHARE * len(ok))
    use = [r["usage"] for r in got]
    out["usage"] = {k: round(float(np.mean([u[k] for u in use])), 1) for k in ("cache_write", "output", "seconds")}
    out["usage"]["tokens"] = int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use))
    out["usage"]["cost_usd"] = round(float(sum(u["cost_usd"] or 0 for u in use)), 2)
    return out


def e_code_bars(its: list[dict]) -> dict:
    """E-code's forecasts on the probe's items, by code: pools by items, for 5, 20 and 80 past worlds."""
    out = {}
    for k in c2.POOL_SIZES:
        rows = []
        for index in range(c2.POOLS):
            ll = c2.pool_evidence(c2.draw_pool("dev", DRAW, index, k))
            rows.append([c2.ecode(it["world"], ll) for it in its])
        out[f"K={k}"] = np.array(rows)
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    its = items()
    index = {it["id"]: i for i, it in enumerate(its)}
    bars = e_code_bars(its)
    rows = []
    for c in plan():
        it, arm = c["item"], c["arm"]
        r = x.pick(recs, c["id"])
        row = {"id": c["id"], "arm": arm, "item": it["id"], "index": index[it["id"]], "it": it, "n": it["cell"]["n"], "size": it["cell"]["size"],
               "k": len(it["world"]["new"]), "reference": it["posterior"], "got": r is not None}
        if r is not None:
            row.update(read(r["reply"], it, arm))
            row["id_of_record"], row["canary_ok"] = r["id"], r["canary_ok"]
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["err"] = x.gap(row["p"], it["posterior"])
            row["to_default"] = x.gap(row["p"], it["rules"]["default"])
            row["usage"] = e83.cli_usage(d, r["id"])
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps({k: v for k, v in r.items() if k != "it"}, sort_keys=True) + "\n" for r in rows), encoding="utf-8")

    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0102", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2), "arms": {}}
    for arm in ARMS:
        sub = [r for r in rows if r["arm"] == arm]
        out["arms"][arm] = {"all": table(sub, bars), **{f"N={n}": table([r for r in sub if r["n"] == n], bars) for n in c2.LENGTHS},
                            **{size: table([r for r in sub if r["size"] == size], bars) for size in c2.SIZES}}
    by = {(r["arm"], r["item"]): r for r in got}
    out["contrasts"] = {}
    for name, (first, last) in {"unstated less stated, with the ledger": ("ulm", "slm"), "ledger less probability alone, unstated": ("ulm", "upm")}.items():
        both = [(by[(first, it["id"])], by[(last, it["id"])]) for it in its if (first, it["id"]) in by and (last, it["id"]) in by]
        out["contrasts"][name] = {"items": len(both), "abs_logodds_error": interval([u["err"] - v["err"] for u, v in both]),
                                  "excess_brier": interval([(u["p"] - u["reference"]) ** 2 - (v["p"] - v["reference"]) ** 2 for u, v in both]),
                                  "mean_abs_logodds_gap_between_the_two": round(float(np.mean([x.gap(u["p"], v["p"]) for u, v in both])), 4) if both else None,
                                  "items_apart_by_more_than_tol": int(sum(x.gap(u["p"], v["p"]) > TOL for u, v in both))}
    if all("answer" in out["arms"][arm]["all"] for arm in ("ulm", "slm")):
        u, s = out["arms"]["ulm"]["all"]["answer"], out["arms"]["slm"]["all"]["answer"]
        ci = out["contrasts"]["unstated less stated, with the ledger"]["abs_logodds_error"]
        out["headroom"] = {"stated_at_ceiling": s["at_ceiling"], "unstated_share_of_the_default_reader's_gap": u["share_of_the_default_reader's_gap"],
                           "unstated_less_stated_interval": ci,
                           "rule_met": bool(s["at_ceiling"] and (u["share_of_the_default_reader's_gap"] or 0) >= HEADROOM and ci is not None and ci["low"] > 0)}
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}")


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check parses. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = set(check_ids())
    seen = parsed = 0
    for c in plan():
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in want or not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        seen += 1
        row = read(reply, c["item"], c["arm"])
        ok, why = (row["f_self"] is not None, "no probability line") if "parsed" not in row else (row["parsed"], row["why"])
        canary = x.ITEM.match(x.tidy(reply)[-1]) is not None
        parsed += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}" + ("" if ok else f"  <- {why}") + ("" if canary else "  (no canary line)"))
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {parsed} of {seen} parse ({len(want)} in the check; the form's text stands if at least {CHECK_MIN} parse)")


# ---------------------------------------------------------------- self-test (no model)

def write_reply(it: dict, reader, p: float | None = None, named=None, change: float = 1.0, code: str = "0000ABCD") -> str:
    """A reply as a reader with three numbers a type would write it (for the self-test and dry runs)."""
    t, new = it["tallies"], it["world"]["new"]
    pars = c2.pars_of(it["world"], reader)
    by_kind = reader if isinstance(reader[0], tuple) else (reader, reader)
    named = named or by_kind
    lines = [f"PRIOR: {x.fmt((t['n1'] + 1) / (t['n1'] + t['n0'] + 2))}"]
    lines += [f"DUD PRIOR {k.upper()}: {'NONE' if n[2] == 0 else f'{n[2]:g}'}" for k, n in zip(c2.KINDS, named)]
    lines += [f"RATE PRIOR {k.upper()}: {n[0]:g}, {n[1]:g}" for k, n in zip(c2.KINDS, named)]
    for j, (y1, y0, s, par) in enumerate(zip(t["y1"], t["y0"], new, pars)):
        src = c2.source(t["n1"], t["n0"], y1, y0, s, par)
        lines.append(f"EVIDENCE: {j + 1} | {x.fmt(src['p1'] * (change if j == 0 else 1.0))} | {x.fmt(src['p0'])}")
    answer = c2.forecast(t, new, pars) if p is None else p
    return "\n".join(lines + [f"PROBABILITY: {answer:.4f}", f"ITEM {code}"])


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its = items()
    ok: Counter = Counter()
    worst = 0.0
    for it in its:
        row = read(write_reply(it, c2.UNIVERSE["C2"]), it, "slm")
        ok["stated: the universe's ledger is read as sound and matches the universe"] += (
            row["parsed"] and row["class"] == "sound" and "universe" in row["matches"] and "own" in row["matches"])
        worst = max(worst, row["code_to"]["universe"])
        row = read(write_reply(it, c2.DEFAULT), it, "ulm")
        far = x.gap(it["rules"]["default"], it["posterior"]) > TOL
        very = x.gap(it["rules"]["default"], it["posterior"]) > WIDE    # then some line of at most eight is off by more than its bound
        ok["unstated: the default reader's ledger is sound by its own numbers and matches the default"] += (
            row["parsed"] and row["class"] == "sound" and row["target"] == "own" and "default" in row["matches"] and "own" in row["matches"])
        ok["unstated: where the default reader is far off the reference, its ledger does not match the universe"] += (not very) or "universe" not in row["matches"]
        worst = max(worst, row["code_to"]["default"])
        row = read(write_reply(it, c2.DEFAULT, named=c2.UNIVERSE["C2"]), it, "ulm")   # says the universe, computes the default
        ok["unstated: a ledger that names other numbers than it used is not sound where the two differ"] += (not far) or row["class"] != "sound"
        row = read(write_reply(it, c2.UNIVERSE["C2"], change=0.9), it, "slm")
        ok["one number changed is seen"] += not row["checks"]["universe"]["all"] and row["class"] != "sound"
        row = read(write_reply(it, c2.UNIVERSE["C2"]).replace("RATE PRIOR VELT", "RATE VELT"), it, "slm")
        ok["a missing open line is seen"] += not row["parsed"] and row["why"] == "no rate prior velt line"
    named = parse_open("DUD PRIOR KORIN: NONE\n**DUD PRIOR VELT:** 81%\nRATE PRIOR KORIN: Beta(0.5, 0.5)\nRate prior velt: 6, 6.")
    parser = (named == {("dud", "korin"): "NONE", ("dud", "velt"): 0.81, ("rate", "korin"): (0.5, 0.5), ("rate", "velt"): (6.0, 6.0)}
              and own_reader(named) == c2.UNIVERSE["C2"] and own_reader({**named, ("rate", "velt"): "NONE"}) is None
              and own_reader({k: v for k, v in named.items() if k != ("dud", "velt")}) is None)
    counts = {k: f"{v} of {len(its)}" for k, v in ok.items()}
    plan_ = plan()
    bars = e_code_bars(its)
    q = np.array([it["posterior"] for it in its])
    gap = float(np.mean((np.array([it["rules"]["default"] for it in its]) - q) ** 2))
    out = {"version": VERSION, "items": len(its), "calls": len(plan_), "calls_by_arm": dict(sorted(Counter(c["arm"] for c in plan_).items())),
           "form_check_calls": len(check_ids()), "checks": counts, "parser": parser,
           "largest_log_odds_shift_from_rounding_to_four_digits": round(worst, 5),
           "on_these_items_by_code": {"default_reader_excess_brier": round(gap, 5),
                                      "default_reader_far": round(float(np.mean(np.abs(np.array([it["rules"]["default"] for it in its]) - q) > 0.10)), 3),
                                      "default_reader_mean_abs_logodds": round(float(np.mean([x.gap(it["rules"]["default"], it["posterior"]) for it in its])), 4),
                                      "in_item_removes": round(1 - float(np.mean((np.array([it["rules"]["in_item"] for it in its]) - q) ** 2)) / gap, 3),
                                      "e_code_removes": {k: round(1 - float(np.mean((v - q[None, :]) ** 2)) / gap, 3) for k, v in bars.items()}},
           "longest_prompt_characters": max(len(c["prompt"]) for c in plan_),
           "sha256_form_text": hashlib.sha256(json.dumps([x.HEAD, x.LINE_P, x.L2_PRIOR, x.L2_EVID, open_lines()], sort_keys=True).encode()).hexdigest()}
    passed = (all(v == len(its) for v in ok.values()) and parser and worst < TOL / 2 and len({c["id"] for c in plan_}) == len(plan_)
              and len(check_ids()) == 12)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    for c in plan():
        if c["id"] == a.id:
            print(c["prompt"])
            return
    sys.exit(f"no call {a.id}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", selftest), ("prepare", prepare), ("run", run), ("formcheck", formcheck), ("score", score), ("show", show)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
        if name == "formcheck":
            s.add_argument("--show", action="store_true")
        if name == "show":
            s.add_argument("--id", required=True)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
