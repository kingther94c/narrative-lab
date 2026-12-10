"""EXP-0114: the model in the universe whose lesson is in the outcomes, before any experience (sub-study S3).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("The loop, once round") and
section 16, decision 13 (the owner, 2026-12-10: "好的"). An engineering probe with no hypothesis, on
EXP-0113's 54 development items, which no model has seen. Transport, model and call are EXP-0110's:
Claude Opus 5.5 through the subscription, headless, one fresh process a call, no tool, ``--effort medium``.

EXP-0113 built a universe ("O2") in which what a source's listing is worth depends on its type, and only
how past cases ended can show it: a zelk source's real rates are twice as far apart as listed, a morv
source's are not apart at all. A reader who takes the listings at face value is 1.60 off in log-odds on
average, and no single correction repairs it. Before the brief's loop is tried there, a probe must show
two things only a model can show: what the model does with no experience, and whether it can use the rule
when it is told.

  ul   the rule unstated, ledger then probability   the default, and the number it says it took for each type
  sl   the rule stated, ledger then probability     the ceiling any lesson could reach
  up   the rule unstated, probability alone         whether asking for the ledger moves the default

One sample each: 162 calls. The ledger is EXP-0087's for Level 1 (the prior; for each source or group of
sources, the probability of their reports if the event happens and if it does not; the probability), with
one line more for each type: the number taken for it, that is how many times as far apart as listed its
two real rates are.

The gate for the loop, in the registry before the first call. The loop is built on this universe only if
both hold; otherwise the probe is reported, and nothing more is built before the owner has seen it.

  ceiling   sl's mean absolute log-odds error against the reference below 0.10, its 95th percentile below
            0.30 (EXP-0082's rule);
  headroom  ul's excess Brier loss against the reference at least half the face reader's on the same items,
            and ul less sl in absolute log-odds error with a 95% bootstrap interval over items above zero.

An answer without a readable probability scores 0.5 and is counted. Reported without a rule: which reader
each answer is nearest (the reference; face; half; mid, both types at 1.1, the middle of the range the text
gives; in_item; the base rate; the reader the reply names); the numbers named, and those implied by every
ledger line that covers one source, by type, with whether the line keeps the source's share of yes as
listed; whether a ledger computes to its answer, and EXP-0087's classes; the weights of the answers'
log-odds on each type's evidence read at face value, beside the reference's by the same fit; ul against up.

A reply without its canary or with a tool used is asked again, three times at most; a reply that any other
model served is set aside and asked again. Form check: for every arm the first item of each size, 9 calls,
read for form only; it stands if at least 8 parse. Otherwise the form's text may be changed once, recorded,
and every call asked again under new ids.

    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py prepare [--dry]
    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0114_s3a_outcomes_probe.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import math
import re
import subprocess
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0087_s3a_explain as x  # noqa: E402  (the ledger, its parser and checks)
import exp0088_s3p_ledger_dev as e88  # noqa: E402  (the call, with the effort named on the command line)
import exp0113_s3a_env_outcomes_v0 as o2  # noqa: E402  (the universe, its items and readers)

e83, e23, sc = x.e83, x.e23, x.sc
env, ren = o2.env, o2.ren
VERSION = "outcomes-probe-v0"
OUT = env.DRIVE / "s3" / "exp0114"
RUN = "exp0114_outcomes"
BUILD = "pilot"                                      # EXP-0113's build of record
ITEMS_SHA = "a1d6d804dafffb46"                       # the first 16 hex digits of its items' SHA-256
ARMS = {"ul": ("unstated", "ledger"), "sl": ("stated", "ledger"), "up": ("unstated", "answer")}
AGENT = e83.AGENT["high"]                            # the roster definition; the effort is on the command line
MODEL = "claude-opus-5-5"
TRIES = 4
CHECK_MIN = 8                                        # of the 9 form-check replies
TOL = x.TOL                                          # two numbers agree within 0.02 in log-odds
CEILING = (0.10, 0.30)                               # EXP-0082's rule: mean and 95th percentile of the absolute log-odds error
HEADROOM = 0.5                                       # of the face reader's excess Brier loss
RETRY = re.compile(r"(\.r\d+)+$")
BREAKS = re.compile("[\x85  ]")
MID = (1.1, 1.1)
FIXED = {"reference": o2.UNIVERSE["O2"], "face": o2.FACE, "half": o2.HALF, "mid": MID}     # readers that give every source a number
assert e88.EFFORT == "medium" and o2.KINDS == ("zelk", "morv")

NUMBER_LINE = ("NUMBER {K}: <the number you took for {k} sources: their two real rates are this many times as far apart as "
               "listed; NONE if you took no single number>")
KINDS_RE = "|".join(o2.KINDS)
NUMBER = re.compile(rf"^NUMBER ({KINDS_RE}):\s*(?:{x.NUM}|(NONE))\.?$", re.IGNORECASE)
LEDGER = x.HEAD + "\n" + "\n".join([x.L1_PRIOR] + [NUMBER_LINE.format(K=k.upper(), k=k) for k in o2.KINDS] + [x.L1_EVID, x.LINE_P])
TEXTS = {"ledger": LEDGER, "answer": e83.ASK_P, "known": o2.KNOWN, "rule": o2.RULE, "kinds_line": o2.KINDS_LINE, "chance": o2.CHANCE}


# ---------------------------------------------------------------- items, prompts, the plan

def items() -> list[dict]:
    its = o2.load(BUILD)
    meta = json.loads((o2.OUT / BUILD / "meta.json").read_text(encoding="utf-8"))
    if not meta["sha256_items"].startswith(ITEMS_SHA) or len(its) != 54:
        sys.exit("EXP-0113's build of record is not the one this probe was written for")
    return its


def blind(it: dict) -> dict:
    """What a prompt may be built from: never the outcome, the reference or the readers."""
    return {"id": it["id"], "world": {k: v for k, v in it["world"].items()}}


def prompt(it: dict, arm: str) -> str:
    form, what = ARMS[arm]
    return o2.render(blind(it), form) + (LEDGER if what == "ledger" else e83.ASK_P)


def plan() -> list[dict]:
    return [{"id": f"{it['id']}.{arm}.s1", "arm": arm, "item": it, "agent": AGENT, "prompt": prompt(it, arm)}
            for it in items() for arm in ARMS]


def check_ids(p: list[dict] | None = None) -> list[str]:
    """The form check: for every arm, the first item of each size."""
    first: dict = {}
    for c in p or plan():
        first.setdefault((c["arm"], c["item"]["cell"]["k"]), c["id"])
    return sorted(first.values())


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def calls_text(p: list[dict]) -> str:
    return "".join(json.dumps({k: c[k] for k in ("id", "agent", "prompt")}, ensure_ascii=False) + "\n" for c in p)


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    p = plan()
    path = OUT / "calls.jsonl"
    path.write_text(calls_text(p), encoding="utf-8")
    record = {"experiment": "EXP-0114", "version": VERSION, "calls": len(p), "calls_by_arm": dict(Counter(c["arm"] for c in p)),
              "items": f"EXP-0113 build {BUILD}", "effort": e88.EFFORT, "agent": AGENT, "form_check": check_ids(p),
              "prompt_characters_mean": {arm: int(np.mean([len(c["prompt"]) for c in p if c["arm"] == arm])) for arm in ARMS},
              "sha256_texts": sha(json.dumps(TEXTS, sort_keys=True)), "sha256_calls": sha(calls_text(p)),
              "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "definition": sha((e83.e27.e25.REPO / ".claude" / "agents" / f"{AGENT}.md").read_text(encoding="utf-8"))}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(p)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


# ---------------------------------------------------------------- run (EXP-0111's loop, one stage)

def root_of(call_id: str) -> str:
    return RETRY.sub("", call_id)


def tries_before(call_id: str) -> int:
    return (RETRY.search(call_id) or [""])[0].count(".r")


def set_aside(d: Path, call_id: str) -> str | None:
    """A reply that any other model served leaves the inbox unread, so that the next run asks again (EXP-0111)."""
    served = e83.cli_usage(d, call_id)["models"]
    if served == [MODEL]:
        return None
    for end in (".txt", ".usage.json"):
        (d / "inbox" / f"{call_id}{end}").unlink(missing_ok=True)
    k = len(list((d / "cli").glob(f"{call_id}.other-*.json")))
    (d / "cli" / f"{call_id}.json").rename(d / "cli" / f"{call_id}.other-{k}.json")
    return f"{call_id} error: served by {served}; set aside, the next run asks again"


def take_in(d: Path) -> dict[str, dict]:
    done = {r["id"] for r in e23.records(d)}
    for path in sorted((d / "inbox").glob("*.txt")):
        if path.stem not in done and not set_aside(d, path.stem):
            reply = path.read_text(encoding="utf-8")
            if BREAKS.search(reply):
                path.write_text(BREAKS.sub("\n", reply), encoding="utf-8")
    e23.ingest(argparse.Namespace(run=RUN))
    return {r["id"]: r for r in e23.records(d)}


def reply_of(recs: dict, call_id: str) -> tuple[bool, dict | None]:
    for k in range(TRIES):
        r = recs.get(call_id + ".r1" * k)
        if r is None:
            return False, None
        if r["canary_ok"]:
            return True, r
    return True, None


def cli_version() -> str:
    return subprocess.run([str(e83.e27.e25.CLAUDE), "--version"], capture_output=True, text=True).stdout.strip()


def run(a: argparse.Namespace) -> None:
    env.need_drive()
    only = set(json.loads((OUT / "prepared.json").read_text(encoding="utf-8"))["form_check"])
    d = e23.run_dir(RUN)
    take_in(d)
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists() and tries_before(c["id"]) < TRIES
            and (not a.check or root_of(c["id"]) in only)][: a.n]
    version = cli_version()
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "check": a.check,
                             "to_make": len(todo), "cli": version}) + "\n")
    print(f"[run] {len(todo)} calls to make, {version}", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = e88.one(d, c)
        if "error" in msg and e83.LIMIT.search(msg):
            stop.set()
        return set_aside(d, c["id"]) or msg if " ok " in msg else msg

    done = errors = 0
    with cf.ThreadPoolExecutor(e83.WORKERS) as ex:
        for i, msg in enumerate(ex.map(guarded, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    take_in(d)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


# ---------------------------------------------------------------- reading a reply

def pair(world: dict, j: int, g: tuple) -> tuple[float, float]:
    """The probability of source j's report if the event happens and if it does not, for a reader who gives the types the numbers g."""
    p1, p0 = o2.real(world["prior"], world["a"][j], world["b"][j], g[world["kinds"][j]])
    return (p1, p0) if world["new"][j] else (1 - p1, 1 - p0)


def reading(world: dict, g: tuple) -> tuple:
    """A fixed reader in the shape EXP-0087's ``check_lines`` takes: the prior, the true pair of a line, the forecast."""
    def line(grp, before):
        out = [1.0, 1.0]
        for j in grp:
            q = pair(world, j, g)
            out = [out[0] * q[0], out[1] * q[1]]
        return tuple(out)
    return world["prior"], line, o2.forecast(world, g)


def parse_numbers(reply: str) -> dict:
    out: dict = {}
    for ln in x.tidy(reply):
        m = NUMBER.match(ln)
        if m:
            out.setdefault(m.group(1).lower(), "NONE" if m.group(3) else x.num(m.group(2)))
    return out


def own_of(named: dict) -> tuple | None:
    """The reader a reply names, if it names a number in the range the texts allow for both types."""
    g = [named.get(k) for k in o2.KINDS]
    return tuple(g) if all(isinstance(v, float) and 0 <= v <= o2.G_MAX for v in g) else None


def implied(world: dict, led: dict) -> list[dict]:
    """For every ledger line that covers one source: the number it implies for the source's type, and the share of yes it implies."""
    out = []
    for grp, l1, l0 in led["evidence"]:
        if len(grp) != 1 or not 1 <= grp[0] <= len(world["new"]):
            continue
        j = grp[0] - 1
        p1, p0 = (l1, l0) if world["new"][j] else (1 - l1, 1 - l0)
        share = world["prior"] * world["a"][j] + (1 - world["prior"]) * world["b"][j]
        out.append({"kind": o2.KINDS[world["kinds"][j]], "number": (p1 - p0) / (world["a"][j] - world["b"][j]),
                    "share_off": world["prior"] * p1 + (1 - world["prior"]) * p0 - share})
    return out


def forecasts(it: dict, own: tuple | None = None) -> dict:
    w = it["world"]
    out = {name: o2.forecast(w, g) for name, g in FIXED.items()}
    out.update(in_item=o2.ecode(w), prior=w["prior"])
    if own is not None:
        out["own"] = o2.forecast(w, own)
    return out


def read(reply: str | None, it: dict, arm: str) -> dict:
    """Everything one reply gives. ``p`` is the probability scored: 0.5 where none can be read."""
    form, what = ARMS[arm]
    if reply is None:
        return {"parsed": False, "why": f"no valid reply in {TRIES}", "f_self": None, "p": sc.UNPARSED}
    if what == "answer":
        probs = x.answers(reply)
        f = probs[-1] if probs else None
        return {"parsed": f is not None, "why": None if probs else "no probability line", "f_self": f,
                "p": sc.UNPARSED if f is None else f, "revised": len(set(probs)) > 1}
    w = it["world"]
    led = x.parse_ledger(reply, len(w["new"]), False, False)
    named = parse_numbers(reply)
    missing = [k for k in o2.KINDS if k not in named]
    why = led["why"] or (f"no number line for {missing[0]}" if missing else None)
    row = {"parsed": why is None, "why": why, "f_self": led["f_self"], "p": sc.UNPARSED if led["f_self"] is None else led["f_self"],
           "revised": led["revised"], "named": named, "other_lines": max(led["other_lines"] - len(named), 0)}
    if led["why"] is not None:
        return row
    own = own_of(named)
    code = x.f_code(led)
    checks = {name: x.check_lines(led, reading(w, g)) for name, g in FIXED.items()}
    if own is not None:
        checks["own"] = x.check_lines(led, reading(w, own))
    row.update(prior=led["prior"], lines=len(led["evidence"]), grouped=any(len(g) > 1 for g, _, _ in led["evidence"]), f_code=code,
               self_code=x.gap(led["f_self"], code), implied=implied(w, led), checks=checks,
               lines_match=[name for name, c in checks.items() if c["all"]])
    target = "reference" if form == "stated" else "own" if own is not None else None
    if target is not None:
        ref = forecasts(it, own)[target]
        s_r, s_c, c_r = x.gap(led["f_self"], ref) <= TOL, row["self_code"] <= TOL, x.gap(code, ref) <= TOL
        row["target"] = target
        row["class"] = ("sound" if s_r and s_c else "right answer, ledger gives another" if s_r else "wrong answer, ledger gives it" if s_c
                        else "wrong answer, ledger gives the right one" if c_r else "wrong answer, ledger gives a third")
    return row


# ---------------------------------------------------------------- scoring

def err(p, q) -> np.ndarray:
    return np.abs(sc.logit(np.asarray(p, float)) - sc.logit(np.asarray(q, float)))


def excess(p, q) -> float:
    return float(np.mean((np.asarray(p, float) - np.asarray(q, float)) ** 2))


def weights(p, its: list[dict], boot: int = 2000) -> dict:
    """Least squares of an answer's log-odds less the base rate's on each type's evidence read at face value, no intercept, with
    95% intervals from a bootstrap over items (seed 0)."""
    y = sc.logit(np.asarray(p, float)) - np.array([it["terms"]["base_logit"] for it in its])
    X = np.array([it["terms"]["llr_face_by_kind"] for it in its])
    fit = lambda idx: np.linalg.lstsq(X[idx], y[idx], rcond=None)[0]  # noqa: E731
    b = fit(np.arange(len(y)))
    rng = np.random.default_rng(0)
    bs = np.array([fit(rng.integers(0, len(y), len(y))) for _ in range(boot)])
    return {k: {"weight": float(b[i]), "low": float(np.quantile(bs[:, i], 0.025)), "high": float(np.quantile(bs[:, i], 0.975))}
            for i, k in enumerate(o2.KINDS)}


def interval(d) -> dict:
    d = np.asarray(d, float)
    r = sc.paired_interval(d, np.arange(len(d)))
    return {"mean": float(d.mean()), "low": float(r["low"]), "high": float(r["high"])}


def summarise(its: list[dict], rows: dict[str, list[dict]]) -> dict:
    """Every number the probe reports, from the rows of each arm (in the order of ``its``)."""
    q = np.array([it["posterior"] for it in its])
    face = np.array([o2.forecast(it["world"], o2.FACE) for it in its])
    face_loss = excess(face, q)
    readers = {name: np.array([forecasts(it)[name] for it in its]) for name in (*FIXED, "in_item", "prior")}
    out: dict = {"items": len(its), "readers": {name: {"mean_abs_logodds_error": float(err(p, q).mean()), "excess_brier": excess(p, q),
                                                       "share_of_face_loss_removed": 1 - excess(p, q) / face_loss} for name, p in readers.items()},
                 "weights_by_the_same_fit": {name: weights(readers[name], its) for name in ("reference", "face")}, "arms": {}}
    for arm, rs in rows.items():
        p = np.array([r["p"] for r in rs])
        e = err(p, q)
        a: dict = {"unreadable_scored_0.5": sum(r["f_self"] is None for r in rs), "not_in_form": sum(not r["parsed"] for r in rs),
                   "mean_abs_logodds_error": float(e.mean()), "p95_abs_logodds_error": float(np.quantile(e, 0.95)),
                   "within_0.02": int(np.sum(e <= TOL)), "excess_brier": excess(p, q), "share_of_face_loss_removed": 1 - excess(p, q) / face_loss,
                   "weights": weights(p, its)}
        near = Counter()
        for it, r in zip(its, rs):
            if r["f_self"] is not None:
                fs = forecasts(it, own_of(r.get("named") or {}))
                d = {name: x.gap(r["f_self"], v) for name, v in fs.items() if name != "own"}
                best = min(d, key=d.get)
                near[best if d[best] <= 0.10 else "none within 0.10"] += 1
        a["nearest_reader_within_0.10"] = dict(near.most_common())
        if ARMS[arm][1] == "ledger":
            led = [r for r in rs if "f_code" in r]
            a["ledgers"] = len(led)
            a["computes_to_its_answer"] = sum(r["self_code"] <= TOL for r in led)
            a["classes"] = dict(Counter(r.get("class") for r in led).most_common())
            a["lines_match"] = dict(Counter(m for r in led for m in r["lines_match"]).most_common())
            a["prior_line_is_the_base_rate"] = sum(r["checks"]["reference"]["prior"] for r in led)
            named = {k: Counter(("NONE" if r["named"][k] == "NONE" else f"{r['named'][k]:g}") if k in r["named"] else "missing" for r in rs)
                     for k in o2.KINDS}
            a["numbers_named"] = {k: dict(v.most_common()) for k, v in named.items()}
            lines = [ln for r in led for ln in r["implied"]]
            a["numbers_implied_by_one_source_lines"] = {
                k: {"lines": len(v), "median": float(np.median(v)), "quartiles": [float(np.quantile(v, 0.25)), float(np.quantile(v, 0.75))]}
                for k in o2.KINDS if (v := [ln["number"] for ln in lines if ln["kind"] == k])}
            a["one_source_lines_that_keep_the_share_of_yes_within_0.01"] = [sum(abs(ln["share_off"]) <= 0.01 for ln in lines), len(lines)]
            own_rows = [(it, r) for it, r in zip(its, rs) if r.get("target") == "own"]
            a["answers_within_0.02_of_the_reader_they_name"] = [sum(x.gap(r["f_self"], forecasts(it, own_of(r["named"]))["own"]) <= TOL
                                                                    for it, r in own_rows), len(own_rows)]
        out["arms"][arm] = a
    e = {arm: err([r["p"] for r in rs], q) for arm, rs in rows.items()}
    out["contrasts"] = {"ul less sl": interval(e["ul"] - e["sl"]), "ul less up": interval(e["ul"] - e["up"]),
                        "distance between ul's and up's answers": interval(err([r["p"] for r in rows["ul"]], [r["p"] for r in rows["up"]]))}
    s, u = out["arms"]["sl"], out["arms"]["ul"]
    ceiling = s["mean_abs_logodds_error"] < CEILING[0] and s["p95_abs_logodds_error"] < CEILING[1]
    headroom = u["excess_brier"] >= HEADROOM * face_loss and out["contrasts"]["ul less sl"]["low"] > 0
    out["gate"] = {"ceiling": bool(ceiling), "headroom": bool(headroom), "the loop is built here": bool(ceiling and headroom),
                   "face_excess_brier": face_loss}
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    recs = take_in(d)
    p = plan()
    found = {c["id"]: reply_of(recs, c["id"]) for c in p}
    waiting = [cid for cid, (settled, _) in found.items() if not settled]
    if waiting:
        sys.exit(f"{len(waiting)} of {len(p)} calls have no valid reply yet (the first: {waiting[0]}); run first")
    its = items()
    rows: dict[str, list[dict]] = {arm: [] for arm in ARMS}
    use, served = [], Counter()
    for c in p:
        r = found[c["id"]][1]
        rows[c["arm"]].append({"id": c["id"], **read(r["reply"] if r else None, c["item"], c["arm"])})
        if r:
            u = e83.cli_usage(d, r["id"])
            use.append({**u, "arm": c["arm"]})
            served.update(u["models"])
    out = {"experiment": "EXP-0114", "version": VERSION, **summarise(its, rows), "served_by": dict(served),
           "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
           "tokens_by_arm": {arm: int(np.mean([u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use if u["arm"] == arm]))
                             for arm in ARMS},
           "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
           "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2)}
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (OUT / "rows.jsonl").write_text("".join(json.dumps({"arm": arm, **r}, default=str) + "\n" for arm, rs in rows.items() for r in rs),
                                    encoding="utf-8")
    print(json.dumps(out, indent=1))


def formcheck(a: argparse.Namespace) -> None:
    """Whether the form-check replies have their form. No probability is shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = json.loads((OUT / "prepared.json").read_text(encoding="utf-8"))["form_check"]
    by_id = {c["id"]: c for c in plan()}
    seen = good = 0
    for cid in want:
        tries = [path for k in range(TRIES) if (path := d / "inbox" / f"{cid}{'.r1' * k}.txt").exists()]
        if not tries:
            continue
        seen += 1
        row = read(tries[-1].read_text(encoding="utf-8"), by_id[cid]["item"], by_id[cid]["arm"])
        good += row["parsed"]
        print(f"{'ok ' if row['parsed'] else 'NO '} {cid}  {row['why'] or ''}" + (f"  (reply {len(tries)})" if len(tries) > 1 else ""))
    print(f"[formcheck] {good} of {seen} in form ({len(want)} in the check; stands if at least {CHECK_MIN} are)")


# ---------------------------------------------------------------- self-test, no model

def write_reply(it: dict, g: tuple, named: tuple | None = None, p: float | None = None) -> str:
    """A ledger reply of a reader who gives the types the numbers g, printed with four significant digits."""
    w = it["world"]
    named = g if named is None else named
    lines = [f"PRIOR: {w['prior']:.4g}"] + [f"NUMBER {k.upper()}: {v:g}" if isinstance(v, float) else f"NUMBER {k.upper()}: NONE"
                                              for k, v in zip(o2.KINDS, named)]
    lines += [f"EVIDENCE: {j + 1} | {pair(w, j, g)[0]:.4g} | {pair(w, j, g)[1]:.4g}" for j in range(len(w["new"]))]
    lines.append(f"PROBABILITY: {(o2.forecast(w, g) if p is None else p):.4f}")
    return "\n".join(lines) + "\nITEM 0000ABCD"


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its, res = items(), {}
    p = plan()
    ok = len(p) == 162 and len(check_ids(p)) == 9 and len({c["id"] for c in p}) == 162
    for c in p:
        text = c["prompt"]
        body = text.split("\n\nReply ")[0]
        got = o2.parse(body, o2.domain_of(c["item"]))
        form = ARMS[c["arm"]][0]
        ok &= o2.keys(got) == o2.keys(c["item"]["world"]) and got["form"] == form
        ok &= got["universe"] == (o2.UNIVERSE["O2"] if form == "stated" else None)
        ok &= "How it ended" not in text and f"{c['item']['posterior']:.2f}" not in text and "ITEM " not in text
        ok &= (NUMBER_LINE.format(K="ZELK", k="zelk") in text) == (ARMS[c["arm"]][1] == "ledger")
    res["1 162 calls; every prompt parses back to its item, in its form, and shows no outcome or reference"] = bool(ok)

    ok = True
    for it in its[:12]:
        for name, g in FIXED.items():
            r = read(write_reply(it, g), it, "ul")
            imp = {k: [ln["number"] for ln in r["implied"] if ln["kind"] == k] for k in o2.KINDS}
            ok &= r["parsed"] and r["self_code"] <= TOL and name in r["lines_match"] and r["class"] == "sound"
            ok &= all(abs(v - gk) < 0.02 for k, gk in zip(o2.KINDS, g) for v in imp[k])
            ok &= all(abs(ln["share_off"]) <= 0.01 for ln in r["implied"])
            ok &= r["named"] == {k: float(v) for k, v in zip(o2.KINDS, g)}
        r = read(write_reply(it, o2.FACE), it, "sl")
        ok &= r["class"] == "wrong answer, ledger gives it" or x.gap(o2.forecast(it["world"], o2.FACE), it["posterior"]) <= TOL
        r = read(write_reply(it, o2.FACE, named=("NONE", "NONE")), it, "ul")
        ok &= r["parsed"] and "target" not in r and r["named"] == {"zelk": "NONE", "morv": "NONE"}
        r = read(write_reply(it, o2.FACE).replace("NUMBER MORV: 1\n", ""), it, "ul")
        ok &= not r["parsed"] and r["why"] == "no number line for morv" and r["f_self"] is not None
        ok &= read("I cannot say.\nITEM 0000ABCD", it, "up")["p"] == sc.UNPARSED and read(None, it, "ul")["p"] == sc.UNPARSED
    res["2 planted ledgers are read back: answer, numbers named and implied, share kept, lines, class"] = bool(ok)

    def planted(sl_g, ul_g, up_g=o2.FACE) -> dict:
        rows = {"ul": [read(write_reply(it, ul_g), it, "ul") for it in its], "sl": [read(write_reply(it, sl_g), it, "sl") for it in its],
                "up": [read(f"PROBABILITY: {o2.forecast(it['world'], up_g):.4f}\nITEM 0000ABCD", it, "up") for it in its]}
        return summarise(its, rows)

    good, at_face, at_ref = planted(o2.UNIVERSE["O2"], o2.FACE), planted(o2.FACE, o2.FACE), planted(o2.UNIVERSE["O2"], o2.UNIVERSE["O2"])
    res["3 the gate: passes with sl at the reference and ul at face; fails with sl at face, and with ul at the reference"] = bool(
        good["gate"]["the loop is built here"] and not at_face["gate"]["ceiling"] and not at_ref["gate"]["headroom"])
    w = good["arms"]["ul"]["weights"]
    res["4 the weights read face as one for each type, and the nearest reader is the one planted"] = bool(
        abs(w["zelk"]["weight"] - 1) < 0.01 and abs(w["morv"]["weight"] - 1) < 0.01 and good["arms"]["ul"]["nearest_reader_within_0.10"].get("face", 0) >= 50
        and good["arms"]["sl"]["nearest_reader_within_0.10"].get("reference", 0) >= 50)
    half = planted(o2.UNIVERSE["O2"], o2.HALF)["arms"]["ul"]
    res["5 a reader planted at half is found at half"] = bool(half["nearest_reader_within_0.10"].get("half", 0) >= 50
                                                             and abs(half["numbers_implied_by_one_source_lines"]["zelk"]["median"] - 0.5) < 0.02)
    out = {"experiment": "EXP-0114", "selftest": res, "all_pass": all(res.values()),
           "readers_on_these_items": good["readers"], "weights_by_the_same_fit": good["weights_by_the_same_fit"]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print("[selftest]", "ALL PASS" if out["all_pass"] else "FAILED: " + "; ".join(k for k, v in res.items() if not v))


def show(a: argparse.Namespace) -> None:
    c = next(c for c in plan() if c["arm"] == a.arm)
    print(c["prompt"])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, f in (("selftest", selftest), ("prepare", prepare), ("run", run), ("formcheck", formcheck), ("score", score), ("show", show)):
        s = sub.add_parser(name)
        s.set_defaults(f=f)
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("--check", action="store_true")
            s.add_argument("-n", type=int, default=None)
        if name == "show":
            s.add_argument("--arm", choices=list(ARMS), default="ul")
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
