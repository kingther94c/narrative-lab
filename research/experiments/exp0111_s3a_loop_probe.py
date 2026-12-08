"""EXP-0111: does the loop teach more than the same careful look? (sub-study S3, towards Experiment 03)

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, Experiment 03 (wave 2:
the loop, its arm F and the control F-swap). An engineering probe with no hypothesis and no verdict,
on development items.

In EXP-0101's universe (korin sources sharp, velt sources mostly duds, never explained to the model)
20 solved past worlds in the context remove 91% of what the model's defaults cost it. Five worlds removed
38% where code given the same five removes 89% (EXP-0105), a shortfall that its six pools leave open
(EXP-0112). A note the model writes to itself after 20 worlds carries about 80% (EXP-0106, EXP-0108). The
owner's brief (docs/proposal/s3_v0.1.md) puts one loop at the centre: Forecast, Outcome, Evaluation,
Reflection, Update, New forecast. Here it is run once round where cases are few and most is left to gain.
Does forecasting first, seeing the outcome and reflecting teach the model more than looking as carefully at
the same solved cases? And how far do the outcomes move the lesson? The first is the brief's question on
reflection (RQ3, 4): is it worth new knowledge, the correction of errors, or only more computation?

Twenty-seven fresh pools of five worlds, three stages, 675 calls.

  forecast  Each of the 135 past worlds asked as an ordinary item with no experience and without its
            outcome, in the form of EXP-0102's arm ulm. The probability in the reply is the model's own
            forecast of that world; an unreadable one is shown as 0.50 and counted. 135 calls.
  write     On every pool, notes under four requests, two of them in two samples. 162 calls.
            study     the five solved worlds and the free request, both as in EXP-0108.
            careful   two samples, careful1 and careful2: study's text, and before the free request one
                      passage: go through the worlds one at a time, judge each new case by what its
                      record could tell at the time and not by how one case happened to end, work out
                      how you would weigh such a record; nothing to change is a possible answer.
            reflect   two samples, reflect1 and reflect2: the same worlds, where each also gives the
                      model's own forecast between the reports on its new case and how that case
                      ended, and after it the squared error of that forecast; and careful's passage
                      about those forecasts: judge each by what its record could tell at the time and
                      not by how one case happened to end, work out what you would weigh differently.
            swap      the reflect request with the outcome of every new case turned into its opposite
                      and the scores recomputed. Nothing else changes.
  apply     EXP-0102's 54 items dealt over the 27 pools, two a pool, of different record length and size.
            Each in seven arms: ``cases``, the pool's five worlds in the context (EXP-0105's e05 form),
            and the pool's six notes with no case, all under EXP-0106's head with five in place of 20,
            so that only the notes differ. 378 calls.

Every item is paired with itself under no experience (D: EXP-0102, ulm) and with the universe stated
(the ceiling: EXP-0102, slm), both on file. ``--effort medium``, one fresh process a call, no tool.

Rules, in the registry before the first call. An error is the absolute log-odds error against the
reference; an unreadable probability scores 0.5 and is counted. The pool is the unit, since its two items
share its worlds and its notes (EXP-0112): a difference is taken item by item, its 95% interval comes from
the pool-robust standard error and Student's t with 26 degrees of freedom, and its two-sided p-value from
changing the signs of whole pools, 100,000 drawn ways. A rule is met when p is at most 0.05 and the mean
has the sign given here. **The loop teaches more than the same careful look** (R1): the mean error of
reflect1 and reflect2 less that of careful1 and careful2, below zero. **Outcomes move the lesson** (R2): the
mean distance in log-odds between swap's answer and the two reflect answers, less the distance between the
two reflect answers, above zero. An ideal learner moves on the same change too: code (EXP-0101's ``ecode``)
given the pool with its true and with its turned outcomes. So that outcomes move the lesson more than they
should is said only if the model's move in code's direction, less code's, is above zero by the same test.
That difference is signed, and noise in the answers leaves it unbiased, as it does not R2's distances.

Reported without a rule, every contrast by the same function: careful less study, what a closer look adds;
reflect less study, the two together; study, careful and reflect each less D, less cases and less code given
the same five worlds; cases less code, which EXP-0105's six pools left open; the share of the default gap
each arm removes; how extreme each arm's answers are beside the reference's, since a drift towards one half
is the cheap way to look better; the TYPES claims by request and pool beside the pools' log Bayes factors;
how good the model's own forecasts of the past worlds were; words and tokens of the notes. The bootstrap
over items stands beside each contrast for comparison with the earlier probes, and is not a test.

A reply without its canary or with a tool used is asked again, three times at most, and a reply that
another model served is set aside and asked again. Form checks, each read for form only. Forecast: the
first world of pools 0 to 5 stands if at least 5 of 6 parse. Write: the six notes on pools 0 and 1
stand if all 12 have both lines. Apply: the seven arms on the first item of pools 0 and 1 stand if at
least 13 of 14 parse.

    conda run --no-capture-output -n nlab python research/experiments/exp0111_s3a_loop_probe.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0111_s3a_loop_probe.py prepare --stage forecast
    conda run --no-capture-output -n nlab python research/experiments/exp0111_s3a_loop_probe.py run --stage forecast [--check]
    conda run --no-capture-output -n nlab python research/experiments/exp0111_s3a_loop_probe.py formcheck --stage forecast
    (then the same three with --stage write and with --stage apply, and)
    conda run --no-capture-output -n nlab python research/experiments/exp0111_s3a_loop_probe.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import functools
import hashlib
import json
import re
import subprocess
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0108_s3a_guard_probe as m8  # noqa: E402  (the free request, the reading of notes, the log Bayes factor)

m6, x5, p2, c2, x, e83, e88 = m8.m6, m8.x5, m8.p2, m8.c2, m8.x, m8.e83, m8.e88
env, sc, e23, ren = m8.env, m8.sc, m8.e23, c2.ren
VERSION = "loop-probe-v0"
OUT = env.DRIVE / "s3" / "exp0111"
RUN = "exp0111_loop"
POOL_DRAW = 20261211
N_POOLS = 27
POOL_SIZE = 5
STAGES = ("forecast", "write", "apply")
# request -> (how the new cases of its pool ended, which text asks)
REQUESTS = {"study": ("true", "study"), "careful1": ("true", "careful"), "careful2": ("true", "careful"),
            "reflect1": ("true", "reflect"), "reflect2": ("true", "reflect"), "swap": ("turned", "reflect")}
TWICE = {"careful": ("careful1", "careful2"), "reflect": ("reflect1", "reflect2")}       # an error of these is the mean of two samples
ARMS = ("cases", *REQUESTS)
CHECK_MIN = {"forecast": 5, "write": 12, "apply": 13}             # of 6, 12 and 14
MODEL = "claude-opus-5-5"
TRIES = 4                                            # a reply without its canary is asked again, three times at most
ALPHA = 0.05
T95 = {26: 2.0555}                                   # two-sided 95% point of Student's t, for 27 pools
FLIPS = 100_000                                      # sign changes of whole pools drawn (seed 0)
RETRY = re.compile(r"(\.r\d+)+$")
BREAKS = re.compile("[\x85\u2028\u2029]")            # line breaks that JSON leaves as they are and EXP-0023's files would split on
assert e88.EFFORT == p2.EFFORT == "medium"

PASSAGE = ("Each earlier world also shows the forecast you made for its new case before you knew how it would end, and the score of "
           "that forecast. Go through them one at a time first: judge each forecast by what its record could tell you at the time, not "
           "by how one case happened to end, and work out what you would weigh differently. Nothing to change is a possible answer.")
CAREFUL = ("Go through the earlier worlds one at a time first: judge each new case by what its record could tell you at the time, not "
           "by how one case happened to end, and work out how you would weigh such a record. Nothing to change is a possible answer.")
ASK = {"study": m8.ASK["free"], "careful": "\n\n" + CAREFUL + m8.ASK["free"], "reflect": "\n\n" + PASSAGE + m8.ASK["free"]}
ENDED = "  How it ended: "                           # the line of EXP-0101's experience text that the two added lines stand around
OWN = "  Your forecast before you knew how it would end: a probability of {p} that {event}."
SCORE = "  Score of that forecast: {s} (squared error: 0 is best, 1 is worst)."
NOTES_HEAD = m6.NOTES_HEAD.replace("after studying 20 earlier worlds", "after studying five earlier worlds")
TEXTS = {"ask": ASK, "own": OWN, "score": SCORE, "notes_head": NOTES_HEAD}


# ---------------------------------------------------------------- items, pools, texts

@functools.lru_cache(maxsize=None)
def items() -> tuple:
    return tuple(p2.items())


@functools.lru_cache(maxsize=None)
def pool_of(i: int) -> tuple:
    """Pool i: five fresh worlds, each with its reference and tallies beside it, as an item has them (EXP-0102's reader of replies needs them)."""
    return tuple({**ep, **c2.describe(ep["world"])} for ep in c2.draw_pool("dev", POOL_DRAW, i, POOL_SIZE))


def pool_index(j: int) -> int:
    """The pool of item j. The two items of a pool stand 27 apart in EXP-0102's order: another record length and another size."""
    return j % N_POOLS


def turned(pool) -> tuple:
    """The same worlds with the outcome of every new case turned into its opposite."""
    return tuple({**ep, "gold": {**ep["gold"], "outcome": 1 - ep["gold"]["outcome"]}} for ep in pool)


def event_of(ep: dict) -> str:
    """The event of a world's new case, in the words of its cover story."""
    domain = c2.domain_of(ep)
    t = c2.name_table(ep, domain)
    return ren.DOMAINS[domain]["event"].format(place=t["place"], unit=t["unit"])


def two(v: float) -> str:
    """A forecast or a score as the texts show it."""
    return f"{v:.2f}"


def shown_score(p: float, outcome: int) -> str:
    """The squared error of the forecast as it is shown, so that a reader of the text can check it."""
    return two((float(two(p)) - outcome) ** 2)


def loop_text(pool, own: list[float]) -> str:
    """The pool's experience text, and in each world the model's own forecast before how its case ended and the score of it after."""
    out, worlds = [], iter(zip(pool, own, strict=True))
    for ln in c2.render_experience(pool).split("\n"):
        if ln.startswith(ENDED):
            ep, p = next(worlds)
            out += [OWN.format(p=two(p), event=event_of(ep)), ln, SCORE.format(s=shown_score(p, ep["gold"]["outcome"]))]
        else:
            out.append(ln)
    assert next(worlds, None) is None
    return "\n".join(out)


def cases_prompt(pool, it: dict) -> str:
    """EXP-0105's form: the pool's solved worlds, then the item."""
    return c2.render_experience(pool) + "\n\n" + m6.item_body(it)


# ---------------------------------------------------------------- the three plans

def forecast_plan() -> list[dict]:
    """Every past world asked as an ordinary unstated item (EXP-0102's arm ulm)."""
    return [{"id": f"f.p{i:02d}.w{k}.s1", "agent": p2.AGENT, "pool": i, "world": k, "item": ep, "prompt": m6.item_body(ep)}
            for i in range(N_POOLS) for k, ep in enumerate(pool_of(i), 1)]


def write_plan(own: dict[tuple, dict]) -> list[dict]:
    """The six notes of every pool. ``own``: the model's forecast of every past world, by pool and world."""
    out = []
    for i in range(N_POOLS):
        ps = [own[(i, k)]["p"] for k in range(1, POOL_SIZE + 1)]
        for request, (how, ask) in REQUESTS.items():
            pool = pool_of(i) if how == "true" else turned(pool_of(i))
            text = loop_text(pool, ps) if ask == "reflect" else c2.render_experience(pool)
            out.append({"id": f"w.p{i:02d}.{request}.s1", "agent": p2.AGENT, "pool": i, "request": request, "prompt": text + ASK[ask]})
    return out


def apply_plan(notes: dict[tuple, dict]) -> list[dict]:
    """Every item in seven arms: its pool's worlds in the context, and the six notes of its pool with no case."""
    out = []
    for j, it in enumerate(items()):
        i = pool_index(j)
        for arm in ARMS:
            prompt = cases_prompt(pool_of(i), it) if arm == "cases" else NOTES_HEAD.format(notes=notes[(i, arm)]["text"]) + m6.item_body(it)
            out.append({"id": f"{it['id']}.p{i:02d}.{arm}.s1", "agent": p2.AGENT, "pool": i, "arm": arm, "item": it, "prompt": prompt})
    return out


def check_ids(stage: str, plan: list[dict]) -> list[str]:
    if stage == "forecast":
        return sorted(c["id"] for c in plan if c["pool"] < 6 and c["world"] == 1)
    if stage == "write":
        return sorted(c["id"] for c in plan if c["pool"] < 2)
    first: dict = {}
    for c in plan:
        if c["pool"] < 2:
            first.setdefault((c["arm"], c["pool"]), c["id"])
    return sorted(first.values())


def stage_of(call_id: str) -> str:
    return {"f.": "forecast", "w.": "write"}.get(call_id[:2], "apply")


def root_of(call_id: str) -> str:
    """The call a retry goes back to."""
    return RETRY.sub("", call_id)


def tries_before(call_id: str) -> int:
    """How many replies failed before this call: 0 for a planned one."""
    return (RETRY.search(call_id) or [""])[0].count(".r")


# ---------------------------------------------------------------- the replies of record

def set_aside(d: Path, call_id: str) -> str | None:
    """A reply that any other model served, alone or in part, leaves the inbox unread, so that the next run asks again."""
    served = e83.cli_usage(d, call_id)["models"]
    if served == [MODEL]:
        return None
    for end in (".txt", ".usage.json"):              # the reply first: a run killed in between only asks again
        (d / "inbox" / f"{call_id}{end}").unlink(missing_ok=True)
    k = len(list((d / "cli").glob(f"{call_id}.other-*.json")))
    (d / "cli" / f"{call_id}.json").rename(d / "cli" / f"{call_id}.other-{k}.json")
    return f"{call_id} error: served by {served}; set aside, the next run asks again"


def take_in(d: Path) -> dict[str, dict]:
    """Every reply in the inbox into the record, and the record by id. A failed reply is emitted again here (EXP-0023).
    First any reply of another model that a killed run left in the inbox is set aside, and rare line breaks are written as plain ones
    (the raw reply stays in cli/)."""
    done = {r["id"] for r in e23.records(d)}
    for path in sorted((d / "inbox").glob("*.txt")):
        if path.stem not in done and not set_aside(d, path.stem):
            reply = path.read_text(encoding="utf-8")
            if BREAKS.search(reply):
                path.write_text(BREAKS.sub("\n", reply), encoding="utf-8")
    e23.ingest(argparse.Namespace(run=RUN))
    return {r["id"]: r for r in e23.records(d)}


def reply_of(recs: dict, call_id: str) -> tuple[bool, dict | None]:
    """Whether a call is settled, and its reply of record: the first with its canary and no tool used along EXP-0023's chain of
    retries (X, X.r1, X.r1.r1, ...). Settled without a reply means that TRIES replies all failed."""
    for k in range(TRIES):
        r = recs.get(call_id + ".r1" * k)
        if r is None:
            return False, None
        if r["canary_ok"]:
            return True, r
    return True, None


def gather(stage: str, plan: list[dict]) -> dict[str, dict | None]:
    """The reply of record of every call of a stage. Stops the script while one is missing."""
    recs = take_in(e23.run_dir(RUN))
    found = {c["id"]: reply_of(recs, c["id"]) for c in plan}
    waiting = [cid for cid, (settled, _) in found.items() if not settled]
    if waiting:
        sys.exit(f"the {stage} stage is incomplete: {len(waiting)} of {len(plan)} calls have no valid reply yet (the first: {waiting[0]}); "
                 f"run --stage {stage} first")
    return {cid: r for cid, (_, r) in found.items()}


def read_answer(r: dict | None, it: dict) -> dict:
    """A forecast with its ledger, read as in EXP-0102. ``p`` is the probability used: 0.5 where none can be read."""
    row = {"parsed": False, "why": f"no valid reply in {TRIES}", "f_self": None} if r is None else p2.read(r["reply"], it, x5.BASELINE)
    return {"record_id": r["id"] if r else None, **row, "p": sc.UNPARSED if row["f_self"] is None else row["f_self"]}


def own_forecasts(replies: dict[str, dict | None]) -> dict[tuple, dict]:
    """The model's own forecast of every past world, by pool and world."""
    return {(c["pool"], c["world"]): {"id": c["id"], **read_answer(replies[c["id"]], c["item"])} for c in forecast_plan()}


def read_notes(plan: list[dict], replies: dict[str, dict | None]) -> dict[tuple, dict]:
    """Every note, by pool and request, read as in EXP-0108."""
    lost = [cid for cid, r in replies.items() if r is None]
    if lost:
        sys.exit(f"{TRIES} replies in a row failed for {', '.join(lost)}; an arm without its notes cannot be asked")
    return {(c["pool"], c["request"]): {"id": c["id"], "record_id": replies[c["id"]]["id"], **m8.read_notes(replies[c["id"]]["reply"])} for c in plan}


def build(stage: str) -> dict:
    """The plans up to a stage, each built from the replies of record of the stage before it, and what those replies gave."""
    b: dict = {"forecast": forecast_plan()}
    if stage in ("write", "apply"):
        b["own"] = own_forecasts(gather("forecast", b["forecast"]))
        b["write"] = write_plan(b["own"])
    if stage == "apply":
        b["notes"] = read_notes(b["write"], gather("write", b["write"]))
        b["apply"] = apply_plan(b["notes"])
    return b


# ---------------------------------------------------------------- prepare, run, form check

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def calls_text(plan: list[dict]) -> str:
    """A plan as the file EXP-0023 emits from: nothing but id, agent and prompt."""
    return "".join(json.dumps({k: c[k] for k in ("id", "agent", "prompt")}, ensure_ascii=False) + "\n" for c in plan)


def save(name: str, by_key: dict[tuple, dict]) -> str:
    text = json.dumps({"|".join(map(str, k)): v for k, v in by_key.items()}, indent=1, ensure_ascii=False)
    (OUT / name).write_text(text, encoding="utf-8")
    return sha(text)


def prepared(stage: str) -> dict:
    path = OUT / f"prepared_{stage}.json"
    if not path.exists():
        sys.exit(f"the {stage} stage is not prepared; run prepare --stage {stage} first")
    return json.loads(path.read_text(encoding="utf-8"))


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    b = build(a.stage)
    plan = b[a.stage]
    path = OUT / f"calls_{a.stage}.jsonl"
    path.write_text(calls_text(plan), encoding="utf-8")
    record = {"experiment": "EXP-0111", "version": VERSION, "stage": a.stage, "calls": len(plan), "effort": p2.EFFORT, "pool_draw": POOL_DRAW,
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in plan])), "form_check": check_ids(a.stage, plan),
              "sha256_texts": sha(json.dumps(TEXTS, sort_keys=True)), "sha256_calls": sha(calls_text(plan))}
    if a.stage == "write":
        record.update(forecasts_unreadable=sum(v["f_self"] is None for v in b["own"].values()), sha256_forecasts=save("forecasts.json", b["own"]))
    if a.stage == "apply":
        record.update(notes_without_notes_line=sum(not v["has_line"] for v in b["notes"].values()),
                      notes_without_types_line=sum(v["claim"] is None for v in b["notes"].values()), sha256_notes=save("notes.json", b["notes"]))
    (OUT / f"prepared_{a.stage}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {a.stage}: {len(plan)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def cli_version() -> str:
    return subprocess.run([str(e83.e27.e25.CLAUDE), "--version"], capture_output=True, text=True).stdout.strip()


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop on EXP-0088's call, limited to one stage. Every start is logged with the version of the CLI."""
    env.need_drive()
    only = set(prepared(a.stage)["form_check"])
    d = e23.run_dir(RUN)
    take_in(d)
    todo = [c for c in e23.calls(d) if stage_of(c["id"]) == a.stage and not (d / "inbox" / f"{c['id']}.txt").exists()
            and tries_before(c["id"]) < TRIES and (not a.check or root_of(c["id"]) in only)][: a.n]
    version = cli_version()
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "stage": a.stage, "check": a.check,
                             "to_make": len(todo), "cli": version}) + "\n")
    print(f"[run] {a.stage}: {len(todo)} calls to make, {version}", flush=True)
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
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


def formcheck(a: argparse.Namespace) -> None:
    """Whether the form-check replies have their form. No probability, no score and no note is shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = prepared(a.stage)["form_check"]
    asked = {c["id"]: c["item"] for c in forecast_plan()} | {it["id"]: it for it in items()}
    seen = good = 0
    for cid in want:
        tries = [path for k in range(TRIES) if (path := d / "inbox" / f"{cid}{'.r1' * k}.txt").exists()]
        if not tries:
            continue
        reply = tries[-1].read_text(encoding="utf-8")
        seen += 1
        if a.stage == "write":
            n = m8.read_notes(reply)
            ok, info = n["has_line"] and n["claim"] is not None, f"{n['words']} words, NOTES line {n['has_line']}, TYPES line {n['claim'] is not None}"
        else:
            row = p2.read(reply, asked[cid if a.stage == "forecast" else cid.split(".")[0]], x5.BASELINE)
            ok, info = row["parsed"], row["why"] or ""
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  {info}" + (f"  (reply {len(tries)})" if len(tries) > 1 else ""))
    print(f"[formcheck] {a.stage}: {good} of {seen} in form ({len(want)} in the check; stands if at least {CHECK_MIN[a.stage]} are)")


# ---------------------------------------------------------------- scoring

def dist(p, q) -> np.ndarray:
    """The distance of two forecasts in log-odds, item by item (clipped as everywhere in S3, at 0.001 and 0.999)."""
    return np.abs(sc.logit(np.asarray(p, float)) - sc.logit(np.asarray(q, float)))


def by_pool(d, pools) -> dict:
    """The mean of paired differences with the pool as the unit (copied from EXP-0110). p: two-sided, from changing the signs of whole pools,
    FLIPS drawn ways. Interval: 95%, from the pool-robust standard error and Student's t. Beside them the earlier probes' bootstrap over
    items, which takes the items of a pool as independent: for comparison with them only."""
    d = np.asarray(d, dtype=float)
    ids, inv = np.unique(np.array([str(p) for p in pools]), return_inverse=True)
    k, n, mean = len(ids), len(d), float(d.mean())
    sums, counts = np.bincount(inv, weights=d, minlength=k), np.bincount(inv, minlength=k)
    half = T95[k - 1] * float(np.sqrt(k / (k - 1) * np.sum((sums - mean * counts) ** 2))) / n
    signs = np.random.default_rng(0).choice([-1.0, 1.0], size=(FLIPS, k))
    hits = int(np.sum(np.abs(signs @ sums) >= abs(sums.sum()) - 1e-9))
    old = sc.paired_interval(d, np.arange(n))
    return {"mean": mean, "low": mean - half, "high": mean + half, "p": (hits + 1) / (FLIPS + 1), "items": n, "pools": k,
            "the earlier probes' interval over items, not a test": [old["low"], old["high"]]}


def met(test: dict, sign: int) -> bool:
    """Whether a rule is met: p at most ALPHA, and the mean on the registered side of zero."""
    return test["p"] <= ALPHA and sign * test["mean"] > 0


def two_samples(v: dict) -> dict:
    """A value of every arm, with the mean of two samples for careful and for reflect."""
    return {**v, **{name: (v[a] + v[b]) / 2 for name, (a, b) in TWICE.items()}}


def loop_less_look(err: dict) -> np.ndarray:
    """R1's difference, item by item: the mean error of the two reflect answers less that of the two careful ones."""
    return two_samples(err)["reflect"] - two_samples(err)["careful"]


def outcomes_move(p: dict) -> np.ndarray:
    """R2's difference, item by item: swap's mean distance to the two reflect answers, less their distance to each other."""
    return (dist(p["swap"], p["reflect1"]) + dist(p["swap"], p["reflect2"])) / 2 - dist(p["reflect1"], p["reflect2"])


def beyond(p: dict, code: dict) -> np.ndarray:
    """How much further than code the model moves when the outcomes are turned, item by item, in the direction code moves. Signed, so that
    noise in the answers averages out; in R2's distances noise hides part of a small move."""
    step = sc.logit(code["turned"]) - sc.logit(code["true"])
    return np.sign(step) * (sc.logit(p["swap"]) - (sc.logit(p["reflect1"]) + sc.logit(p["reflect2"])) / 2) - np.abs(step)


def by_code() -> dict[str, np.ndarray]:
    """Code's forecasts of the items, given each item's pool with its true and with its turned outcomes."""
    out = {}
    for name, change in (("true", tuple), ("turned", turned)):
        ll = [c2.pool_evidence(change(pool_of(i))) for i in range(N_POOLS)]
        out[name] = np.array([c2.ecode(it["world"], ll[pool_index(j)]) for j, it in enumerate(items())])
    return out


def rounded(v):
    if isinstance(v, dict):
        return {k: rounded(u) for k, u in v.items()}
    if isinstance(v, (list, tuple)):
        return [rounded(u) for u in v]
    return round(float(v), 5) if isinstance(v, (float, np.floating)) else v


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    b = build("apply")
    replies = gather("apply", b["apply"])
    sent = {c["id"]: c["prompt"] for c in e23.calls(d)}
    for stage in STAGES:      # what is scored is what was asked: the prompts built from the replies of record are the ones sent
        if any(sent[c["id"]] != c["prompt"] + e23.CANARY.format(code=e23.code_for(c["id"])) for c in b[stage]):
            sys.exit(f"the {stage} prompts built from the record are not the ones that were sent")
    its, own, notes = items(), b["own"], b["notes"]
    recs = {r["id"]: r for r in e23.records(d)}
    tokens = lambda u: u["input"] + u["cache_write"] + u["cache_read"] + u["output"]  # noqa: E731

    prior = m6.old_answers(p2.RUN, {"ulm": "ulm", "slm": "slm"})
    code = by_code()
    q, pools = np.array([it["posterior"] for it in its]), np.array([pool_index(j) for j in range(len(its))])
    rows = []
    for c in b["apply"]:
        it, r = c["item"], replies[c["id"]]
        row = {"id": c["id"], "arm": c["arm"], "pool": c["pool"], "item": it["id"], "n": it["cell"]["n"], "reference": it["posterior"],
               "default": it["rules"]["default"], **read_answer(r, it), "usage": e83.cli_usage(d, r["id"]) if r else None}
        rows.append({**row, "err": x.gap(row["p"], it["posterior"])})
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows), encoding="utf-8")

    p = {arm: np.array([r["p"] for r in rows if r["arm"] == arm]) for arm in ARMS}       # in the order of the items
    p |= {"no experience": np.array([prior[(it["id"], "ulm")] for it in its]), "stated": np.array([prior[(it["id"], "slm")] for it in its]),
          "default reader": np.array([it["rules"]["default"] for it in its]), "code, the same five worlds": code["true"],
          "code, outcomes turned": code["turned"], "reference": q}
    err = two_samples({name: dist(v, q) for name, v in p.items()})

    r1, r2, ideal = loop_less_look(err), outcomes_move(p), dist(code["true"], code["turned"])
    rule1, rule2, more = by_pool(r1, pools), by_pool(r2, pools), by_pool(beyond(p, code), pools)
    out: dict = {"experiment": "EXP-0111", "version": VERSION, "calls": {stage: len(b[stage]) for stage in STAGES}, "rules": {
        "R1, the loop teaches more than the same careful look": {"met": met(rule1, -1), "error, reflect less careful": rule1},
        "R2, outcomes move the lesson": {
            "met": met(rule2, +1), "swap to reflect, less reflect to reflect": rule2,
            "mean_distance": {"swap to reflect": float((r2 + dist(p["reflect1"], p["reflect2"])).mean()), "reflect1 to reflect2": float(dist(p["reflect1"], p["reflect2"]).mean())},
            "an ideal learner: code's move from true to turned outcomes (a distance: its p says nothing)": by_pool(ideal, pools),
            "the model's move in code's direction, less code's": more, "more than they should": met(more, +1)}}}

    # the arms, and what stands beside them on the same items
    base = (p["default reader"] - q) ** 2
    samples = {**TWICE, **{name: [name] for name in p}}
    removed = lambda name: 1 - float(np.mean([(p[s] - q) ** 2 for s in samples[name]]) / np.mean(base))  # noqa: E731
    out["arms"] = {}
    for name, parts in samples.items():
        out["arms"][name] = {"mean_abs_logodds_error": float(np.mean(err[name])), "share_of_the_default_gap_removed": removed(name),
                             "how_extreme_mean_abs_logodds": float(np.mean([np.abs(sc.logit(p[s])) for s in parts]))}
        if name in ARMS:
            rs = [r for r in rows if r["arm"] == name]
            out["arms"][name].update(unreadable_probability=sum(r["f_self"] is None for r in rs), well_formed=sum(r["parsed"] for r in rs),
                                     f_code_agrees_with_f_self=sum(r["parsed"] and r["self_code"] <= x.TOL for r in rs))
    less = lambda u, v: by_pool(err[u] - err[v], pools)  # noqa: E731
    given = "code, the same five worlds"
    out["contrasts, abs log-odds error"] = {
        "careful less study: what a closer look adds": less("careful", "study"), "reflect less study: the loop and the closer look": less("reflect", "study"),
        **{f"{arm} less no experience": less(arm, "no experience") for arm in (*ARMS, *TWICE, given)},
        **{f"{arm} less cases": less(arm, "cases") for arm in ("study", *TWICE)},
        **{f"{arm} less {given}": less(arm, given) for arm in ("cases", "study", *TWICE)}, "swap less reflect": less("swap", "reflect")}

    # the model's own forecasts of the past worlds
    worlds = [c["item"] for c in b["forecast"]]
    mine = np.array([own[(c["pool"], c["world"])]["p"] for c in b["forecast"]])
    wq, wd, wy = (np.array([f(ep) for ep in worlds]) for f in (lambda ep: ep["posterior"], lambda ep: ep["rules"]["default"], lambda ep: ep["gold"]["outcome"]))
    out["own_forecasts"] = {
        "worlds": len(worlds), "unreadable_probability": sum(v["f_self"] is None for v in own.values()), "well_formed": sum(v["parsed"] for v in own.values()),
        "mean_abs_logodds_error": {"own": float(dist(mine, wq).mean()), "default reader": float(dist(wd, wq).mean())},
        "share_of_the_default_gap_removed": 1 - float(np.mean((mine - wq) ** 2) / np.mean((wd - wq) ** 2)),
        "brier_on_how_the_cases_ended": {name: float(np.mean((v - wy) ** 2)) for name, v in (("own", mine), ("default reader", wd), ("reference", wq))},
        "brier_on_the_turned_outcomes": float(np.mean((mine - 1 + wy) ** 2)), "shown_as_0.00_or_1.00": sum(two(v) in ("0.00", "1.00") for v in mine)}

    # the notes
    use = {k: e83.cli_usage(d, v["record_id"]) for k, v in notes.items()}
    out["notes"] = {"without_notes_line": sum(not v["has_line"] for v in notes.values()), "without_types_line": sum(v["claim"] is None for v in notes.values()),
                    "by_request": {req: {"claims": dict(Counter(str(notes[(i, req)]["claim"]) for i in range(N_POOLS))),
                                         "words_least_mean_most": [f([notes[(i, req)]["words"] for i in range(N_POOLS)]) for f in (min, lambda w: float(np.mean(w)), max)],
                                         "output_tokens_mean": float(np.mean([use[(i, req)]["output"] for i in range(N_POOLS)])),
                                         "tokens_mean": float(np.mean([tokens(use[(i, req)]) for i in range(N_POOLS)]))} for req in REQUESTS}}
    out["by_pool"] = {str(i): {"claims": {req: notes[(i, req)]["claim"] for req in REQUESTS},
                               "log_bf": {"true": m8.log_bf(pool_of(i)), "turned": m8.log_bf(turned(pool_of(i)))},
                               "mean_abs_logodds_error": {name: err[name][pools == i].mean() for name in (*ARMS, "no experience", "code, the same five worlds")}}
                      for i in range(N_POOLS)}

    # the transport: every call made, the failed and the set-aside ones included
    spent: dict = {stage: Counter() for stage in STAGES}
    for path in (d / "cli").glob("*.json"):
        u = e83.cli_usage(d, path.stem)
        spent[stage_of(path.stem)].update(calls=1, tokens=tokens(u), output=u["output"], cost_usd=u["cost_usd"] or 0)
    out["spent"] = {**{stage: dict(v) for stage, v in spent.items()}, "tokens": sum(v["tokens"] for v in spent.values()),
                    "cost_usd": float(sum(v["cost_usd"] for v in spent.values()))}
    out["transport"] = {"replies_without_a_valid_canary": sum(not r["canary_ok"] for r in recs.values()),
                        "served_by_another_model_and_asked_again": len(list((d / "cli").glob("*.other-*.json"))),
                        "calls_without_a_valid_reply": sum(v["record_id"] is None for v in (*own.values(), *rows)),
                        "cli": sorted({json.loads(ln)["cli"] for ln in (OUT / "runs.jsonl").read_text(encoding="utf-8").splitlines()})}
    out = rounded(out)
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}; the forecasts in {OUT / 'forecasts.json'}, the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- self-test (no model)

def taken_apart(text: str) -> tuple[str, list[tuple]]:
    """A loop text without the line before and the line after each "How it ended", and what those lines show: forecast, event, score."""
    own = re.compile(r"^  Your forecast before you knew how it would end: a probability of (\d\.\d\d) that (.+)\.$")
    scored = re.compile(r"^  Score of that forecast: (\d\.\d\d) \(squared error: 0 is best, 1 is worst\)\.$")
    lines = text.split("\n")
    at = [n for n, ln in enumerate(lines) if ln.startswith(ENDED)]
    assert all(lines[n - 2].startswith("  Its new ") for n in at)
    shown = [(*own.match(lines[n - 1]).groups(), scored.match(lines[n + 1]).group(1)) for n in at]
    return "\n".join(ln for n, ln in enumerate(lines) if n - 1 not in at and n + 1 not in at), shown


def selftest(a: argparse.Namespace) -> None:
    """On the registered pools and items, with the default reader's answers in place of the model's. Writes to OUT only."""
    env.need_drive()
    its, fp = items(), forecast_plan()
    reply = {c["id"]: {"id": c["id"], "reply": p2.write_reply(c["item"], c2.DEFAULT)} for c in fp}
    unread = fp[7]                                   # one past world whose reply holds no probability
    reply[unread["id"]]["reply"] = "\n".join(ln for ln in reply[unread["id"]]["reply"].split("\n") if not ln.startswith("PROBABILITY"))
    own = own_forecasts(reply)
    wp = write_plan(own)
    prompt = {(c["pool"], c["request"]): c["prompt"] for c in wp}
    notes = {(i, req): {"text": f"Korin sources are sharp ({i}, {req})."} for i in range(N_POOLS) for req in REQUESTS}
    ap = apply_plan(notes)
    arm_of = {(c["item"]["id"], c["arm"]): c for c in ap}

    parsed = []                                      # stage 1: the item text alone, parsed back
    for c in fp:
        domain, w = c2.domain_of(c["item"]), c["item"]["world"]
        text = c["prompt"].removesuffix(p2.ask("ledger_first", domain))
        back = c2.parse(text, domain)
        parsed.append(text != c["prompt"] and back["form"] == "unstated" and back["kinds"] == w["kinds"] and back["new"] == w["new"]
                      and back["tallies"] == c2.tallies(w) and "ended:" not in c["prompt"])
    blind = [m6.item_body(ep) for i in range(N_POOLS) for ep in turned(pool_of(i))]

    apart = {k: taken_apart(v.removesuffix(ASK["reflect"])) for k, v in prompt.items() if REQUESTS[k[1]][1] == "reflect"}
    right, asked = True, {(c["pool"], c["world"]): c["prompt"] for c in fp}
    whole = lambda s: int(s.replace(".", ""))        # noqa: E731  (a number with two decimals, in hundredths)
    squared = lambda h, y: ((100 * y - h) ** 2 + 50) // 100  # noqa: E731  (the squared error of h hundredths, in hundredths, by whole numbers)
    for (i, req), (text, shown) in apart.items():    # each score is the squared error of the forecast shown against the outcome the text states
        told = [w["outcome"] for w in c2.parse_experience(text, [c2.domain_of(ep) for ep in pool_of(i)])]
        for k, (ep, y, (f, event, s)) in enumerate(zip(pool_of(i), told, shown, strict=True), 1):
            right &= f == two(own[(i, k)]["p"]) and f"- Question: what is the probability that {event}?" in asked[(i, k)]
            right &= y == (1 - ep["gold"]["outcome"] if req == "swap" else ep["gold"]["outcome"]) and whole(s) == squared(whole(f), y)
    exact = all(whole(shown_score(h / 100, y)) == squared(h, y) for h in range(101) for y in (0, 1))
    only_outcomes = True                             # swap against reflect1, line by line
    for i in range(N_POOLS):
        pairs = list(zip(prompt[(i, "reflect1")].split("\n"), prompt[(i, "swap")].split("\n"), strict=True))
        ends = [(u, v) for u, v in pairs if u.startswith(ENDED)]
        words = [c2.l2.WORDS[c2.domain_of(ep)]["out"] for ep in pool_of(i)]
        only_outcomes &= all(u == v for u, v in pairs if not u.startswith((ENDED, SCORE.split("{")[0])))
        only_outcomes &= [{u.removeprefix(ENDED).rstrip("."), v.removeprefix(ENDED).rstrip(".")} for u, v in ends] == [set(w) for w in words]

    key = lambda ep: json.dumps(ep["world"], sort_keys=True)  # noqa: E731
    new = [key(ep) for i in range(N_POOLS) for ep in pool_of(i)]
    old = {key(ep) for i in range(x5.N_POOLS) for ep in x5.pool_of(i, "e20")} | {key(ep) for i in range(m8.N_POOLS) for ep in m8.pool_of(i, "true")}
    code = by_code()
    q, pools = np.array([it["posterior"] for it in its]), np.array([pool_index(j) for j in range(len(its))])
    default = np.array([it["rules"]["default"] for it in its])
    removes = lambda v: 1 - float(np.mean((v - q) ** 2) / np.mean((default - q) ** 2))  # noqa: E731
    e05 = {c["item"]["id"]: c for c in x5.plan() if c["arm"] == "e05"}
    prior = m6.old_answers(p2.RUN, {"ulm": "ulm", "slm": "slm"})
    ulm = {c["item"]["id"]: c["prompt"] for c in p2.plan() if c["arm"] == "ulm"}

    bad, ok = {"canary_ok": False}, {"canary_ok": True}
    chain = (reply_of({"X": ok}, "X") == (True, ok) and reply_of({"X": bad, "X.r1": ok}, "X") == (True, ok)
             and reply_of({"X": bad, "X.r1": bad, "X.r1.r1": ok}, "X") == (True, ok) and reply_of({}, "X") == (False, None)
             and reply_of({"X": bad, "X.r1": bad}, "X") == (False, None) and reply_of({"X" + ".r1" * k: bad for k in range(TRIES)}, "X") == (True, None))
    pairs_of_items = [[its[j]["cell"] for j in np.flatnonzero(pools == i)] for i in range(N_POOLS)]

    def exact(d: np.ndarray) -> float:               # the p-value over all 2 ** 27 sign changes of whole pools, counted by halves
        halves = [np.zeros(1), np.zeros(1)]
        for i in range(N_POOLS):
            s = d[pools == i].sum()
            halves[i % 2] = np.concatenate([halves[i % 2] + s, halves[i % 2] - s])
        u, v, far = halves[0], np.sort(halves[1]), abs(d.sum()) - 1e-9
        return float(np.mean(len(v) - np.searchsorted(v, far - u, "left") + np.searchsorted(v, -far - u, "right")) / len(v))

    rng = np.random.default_rng(1)                   # planted differences: a spread between pools of 0.2, within of 0.3 (EXP-0112's order of size)
    noise = 0.2 * rng.normal(size=N_POOLS)[pools] + 0.3 * rng.normal(size=len(its))
    noise -= noise.mean()
    means = np.array([noise[pools == i].mean() for i in range(N_POOLS)])
    flat, there, weak = by_pool(noise, pools), by_pool(noise - 0.3, pools), by_pool(noise - 0.1, pools)
    alone = by_pool(np.where(pools == 3, 1.0, 0.0), pools)                         # one pool alone differs: its sign says nothing
    shared = by_pool(np.repeat(means, 2), np.repeat(np.arange(N_POOLS), 2))        # two items that answer alike are one observation
    tested = (met(there, -1) and not met(there, +1) and not met(flat, -1) and not met(flat, +1) and flat["p"] > 0.99 and alone["p"] == 1.0
              and by_pool(np.full(len(its), -1.0), pools)["p"] < 0.0001 and abs(weak["p"] - exact(noise - 0.1)) < 0.005
              and all(np.isclose(t["high"] - t["mean"], 2.0555 * means.std(ddof=1) / np.sqrt(N_POOLS)) for t in (flat, there, weak, shared)))
    ideal = {"swap": code["turned"], "reflect1": code["true"], "reflect2": code["true"]}
    everything = [c["id"] for c in fp + wp + ap]
    refs = [(c["prompt"], [c["item"]["posterior"]]) for c in fp] + [(c["prompt"], [ep["posterior"] for ep in pool_of(c["pool"])]) for c in wp]
    refs += [(c["prompt"], [c["item"]["posterior"]] + [ep["posterior"] for ep in pool_of(c["pool"])]) for c in ap]

    checks = {
        "135, 162 and 378 calls, ids unique": (len(fp), len(wp), len(ap)) == (135, 162, 378) and len(set(everything)) == 675,
        "6, 12 and 14 calls in the form checks, every request and arm among them": [len(set(check_ids(s, pl))) for s, pl in zip(STAGES, (fp, wp, ap))] == [6, 12, 14]
        and all({cid.split(".")[2] for cid in check_ids(s, pl)} == set(names) for s, pl, names in (("write", wp, REQUESTS), ("apply", ap, ARMS))),
        "stages and calls are read from ids, retries included": all(
            stage_of(cid + r) == s and root_of(cid + r) == cid for s, pl in zip(STAGES, (fp, wp, ap)) for cid in (c["id"] for c in pl) for r in ("", ".r1", ".r1.r1", ".r2")),
        "a call is made four times at most": all([tries_before(cid + ".r1" * k) for k in range(5)] == [0, 1, 2, 3, 4] for cid in everything),
        "rare line breaks are written as plain ones": BREAKS.sub("\n", "a\u2028b\x85c\u2029d\ne") == "a\nb\nc\nd\ne",
        "pools are development draws of C2 in development stories": all(
            ep["world"]["family"] == "C2" and "-dev-" in ep["id"] and c2.domain_of(ep) in ren.DEV_DOMAINS for i in range(N_POOLS) for ep in pool_of(i)),
        "no pool world is an item or a world of EXP-0105's or EXP-0108's pools": len(set(new)) == 135 and not set(new) & (old | {key(it) for it in its}),
        "stage 1 asks in the form of EXP-0102's arm ulm": all(m6.item_body(it) == ulm[it["id"]] for it in its) and all(c["prompt"] == m6.item_body(c["item"]) for c in fp),
        "every stage 1 text parses back and holds no outcome": all(parsed) and blind == [c["prompt"] for c in fp],
        "an unreadable forecast is shown as 0.50 and counted": own[(unread["pool"], unread["world"])]["p"] == 0.5 and sum(v["f_self"] is None for v in own.values()) == 1
        and apart[(unread["pool"], "reflect1")][1][unread["world"] - 1][0] == "0.50",
        "study is the pool's experience text and EXP-0108's free request": all(prompt[(i, "study")] == c2.render_experience(pool_of(i)) + m8.ASK["free"] for i in range(N_POOLS)),
        "careful is study's text and request with one passage before the request, asked twice alike": ASK["careful"] == "\n\n" + CAREFUL + ASK["study"] and all(
            prompt[(i, "careful1")] == prompt[(i, "careful2")] == prompt[(i, "study")].removesuffix(ASK["study"]) + ASK["careful"] for i in range(N_POOLS)),
        "careful shows no forecast and no score": not any(w in prompt[(i, "careful1")] for i in range(N_POOLS) for w in (OWN.split("{")[0], SCORE.split("{")[0], "forecast you made")),
        "careful's passage is reflect's but for the forecasts": all(s in PASSAGE and s in CAREFUL for s in (
            " one at a time first: judge each ", " by what its record could tell you at the time, not by how one case happened to end, and work out ", " Nothing to change is a possible answer.")),
        "the reflect text without its added lines is the study text": all(
            apart[(i, req)][0] + ASK["study"] == prompt[(i, "study")] for i in range(N_POOLS) for req in ("reflect1", "reflect2")),
        "the reflect request is its passage and the free request": ASK["reflect"] == "\n\n" + PASSAGE + ASK["study"] and ASK["study"] == m8.ASK["free"],
        "the added lines give each world's own forecast, of the event it was asked about, and its squared error": right and exact,
        "reflect1 and reflect2 are asked alike": all(prompt[(i, "reflect1")] == prompt[(i, "reflect2")] for i in range(N_POOLS)),
        "swap differs from reflect1 in outcomes and scores only, and in every outcome": only_outcomes,
        "cases is EXP-0105's e05 form": all(cases_prompt(x5.pool_of(c["pool"], "e05"), c["item"]) == c["prompt"] for c in e05.values())
        and all(arm_of[(it["id"], "cases")]["prompt"] == cases_prompt(pool_of(pool_index(j)), it) for j, it in enumerate(its)),
        "the notes' head is EXP-0106's with five in place of 20": NOTES_HEAD.replace("five", "20") == m6.NOTES_HEAD and "20" not in NOTES_HEAD,
        "the note arms of an item differ in the notes only, with no case": all(
            (c := arm_of[(it["id"], req)])["prompt"].replace(notes[(c["pool"], req)]["text"], "{notes}") == NOTES_HEAD + m6.item_body(it)
            and "Earlier world" not in c["prompt"] for it in its for req in REQUESTS),
        "an item's seven arms share its pool": len({(c["item"]["id"], c["pool"]) for c in ap}) == 54 and all(c["pool"] == pools[its.index(c["item"])] for c in ap),
        "two items a pool, of different record length and size": all(len(p) == 2 and p[0]["n"] != p[1]["n"] and p[0]["size"] != p[1]["size"] for p in pairs_of_items),
        "no reference value in a prompt": not any(f"{v:.4f}" in text for text, vs in refs for v in vs),
        "EXP-0102's answers without experience and stated are on file": all((it["id"], arm) in prior for it in its for arm in ("ulm", "slm")),
        "code learns from the five-world pools": removes(code["true"]) > 0.5,
        "a retry is followed along its chain, four replies at most": chain,
        "R1's difference on a worked example": np.isclose(loop_less_look({"study": 9.0, "careful1": 0.5, "careful2": 0.3, "reflect1": 0.2, "reflect2": 0.1, "swap": 7.0}), 0.15 - 0.4),
        "R2's difference on a worked example": np.isclose(outcomes_move({"swap": c2.sig(2.0), "reflect1": c2.sig(0.0), "reflect2": c2.sig(1.0)}), (2 + 1) / 2 - 1),
        "a model that moves as code does moves no further than code": np.allclose(beyond(ideal, code), 0),
        "the test by pools on planted differences: a real one is met with its sign only, and none without one": tested,
    }
    mean = lambda plan, k, v: int(np.mean([len(c["prompt"]) for c in plan if c[k] == v]))  # noqa: E731
    moves = by_pool(dist(code["true"], code["turned"]), pools)
    wd, wy = np.array([c["item"]["rules"]["default"] for c in fp]), np.array([c["item"]["gold"]["outcome"] for c in fp])
    out = {"version": VERSION, "pools": N_POOLS, "calls": {s: len(pl) for s, pl in zip(STAGES, (fp, wp, ap))},
           "prompt_characters": {"forecast": int(np.mean([len(c["prompt"]) for c in fp])), **{f"write {r}": mean(wp, "request", r) for r in REQUESTS},
                                 **{f"apply {arm}": mean(ap, "arm", arm) for arm in ARMS}},
           "code_removes_of_the_default_gap": {"true outcomes": removes(code["true"]), "turned outcomes": removes(code["turned"])},
           "pools_where_code_errs_less_than_the_default_reader": int(np.sum(np.bincount(pools, dist(code["true"], q)) < np.bincount(pools, dist(default, q)))),
           "code_abs_logodds_error": {k: float(dist(v, q).mean()) for k, v in code.items()}, "code_moves_when_the_outcomes_are_turned": moves,
           "log_bf": {"true": [m8.log_bf(pool_of(i)) for i in range(N_POOLS)], "turned": [m8.log_bf(turned(pool_of(i))) for i in range(N_POOLS)]},
           "default_reader_on_the_past_worlds": {
               "mean_abs_logodds_error": float(dist(wd, [c["item"]["posterior"] for c in fp]).mean()),
               "mean_score": {"true outcomes": float(np.mean((wd - wy) ** 2)), "turned outcomes": float(np.mean((wd - 1 + wy) ** 2))},
               "shown_as_0.00_or_1.00": sum(two(v) in ("0.00", "1.00") for v in wd)},
           "the_test_on_planted_differences": {"none": flat, "-0.1": {**weak, "p over every sign change": exact(noise - 0.1)}, "-0.3": there},
           "checks": {k: bool(v) for k, v in checks.items()}, "sha256_texts": sha(json.dumps(TEXTS, sort_keys=True)), "sha256_forecast_calls": sha(calls_text(fp))}
    passed = all(checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps(rounded({**out, "passed": passed}), indent=1), encoding="utf-8")
    print(json.dumps(rounded(out), indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", selftest), ("prepare", prepare), ("run", run), ("formcheck", formcheck), ("score", score)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name in ("prepare", "run", "formcheck"):
            s.add_argument("--stage", required=True, choices=STAGES)
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
