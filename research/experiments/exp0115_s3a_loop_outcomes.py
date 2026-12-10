"""EXP-0115: does the loop teach more than the same careful look, where only outcomes teach? (sub-study S3)

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("The loop, once round") and section 16,
decision 13 (the owner, 2026-12-10: "好的", to EXP-0114 first and then this). An engineering probe with no hypothesis
and no verdict, on development items: EXP-0111 again, with 20 past cases in place of five, in EXP-0113's universe,
where the lesson lies in how past cases ended and nowhere else. Run because EXP-0114's gate held (2026-12-10): told the
rule, the model is exact; not told, it leaves each type's number open over the range given, as code does with no past case.

EXP-0111 ran the brief's loop (Forecast, Outcome, Evaluation, Reflection, Update, New forecast) once round in
EXP-0101's universe and found that it taught nothing beyond an equally careful look at the same solved cases; but
there the records held the lesson and the outcomes almost none. In EXP-0113's universe ("O2") a zelk source's real
rates are twice as far apart as listed and a morv source's not apart at all; no item says so, and without the
outcomes past cases cannot tell the types apart. Code given 20 past cases removes 74% of the face reader's loss in
EXP-0113's check, and 69% on the pools and items here.

Twenty-seven fresh pools of 20 past cases (draw 20261215), three stages, 1,080 calls.

  forecast  Each of the 540 past cases asked as an ordinary item with no experience and without its outcome, in
            the form of EXP-0114's arm ul. The probability in the reply is the model's own forecast of that case;
            an unreadable one is shown as 0.50 and counted.
  write     On every pool, notes under four requests, two of them in two samples. 162 calls.
            study     the pool's 20 solved cases and the free request (EXP-0108's, in the words of this universe).
            careful   two samples: study's text, and before the request one passage: go through the earlier cases
                      one at a time, see what each one's sources reported and how it ended, and work out what that
                      says about how to weigh such sources; nothing to change is a possible answer.
            reflect   two samples: the same cases, where each also shows the model's own forecast before the line
                      that says how it ended and the squared error of that forecast after it; and careful's passage
                      with the forecasts in it.
            swap      the reflect request with the outcome of every case turned into its opposite and the scores
                      recomputed. Nothing else changes.
  apply     EXP-0114's 54 items dealt over the 27 pools, two a pool, of different sizes. Each in seven arms:
            ``cases``, the pool's 20 cases in the context, and the pool's six notes with no case. 378 calls.

Every item is paired with itself under no experience (D: EXP-0114's ul) and with the rule stated (EXP-0114's sl),
both on file. ``--effort medium``, one fresh process a call, no tool.

Changed from EXP-0111 before any call, and why. EXP-0111's careful and reflect passages told the model to judge each
case "by what its record could tell you at the time, not by how one case happened to end". Here there is no record,
and how cases ended is the only teacher, so that line would tell the model to set aside what it is there to learn.
The two passages here ask it instead to see, case by case, what was reported (and what it forecast) and how the case
ended, and to work out what that says; they differ only by the forecasts and scores, as before. The texts say
"cases" where EXP-0111's said "worlds", and the TYPES line names this universe's types.

Rules, as EXP-0111's (in the registry before the first call). An error is the absolute log-odds error against the
reference; an unreadable probability scores 0.5 and is counted. The pool is the unit: a difference is taken item by
item, its 95% interval comes from the pool-robust standard error and Student's t with 26 degrees of freedom, and its
two-sided p-value from changing the signs of whole pools, 100,000 drawn ways. A rule is met when p is at most 0.05 and
the mean has the sign given. R1, the loop teaches more than the same careful look: the mean error of reflect1 and
reflect2 less that of careful1 and careful2, below zero. R2, outcomes move the lesson: swap's mean distance in log-odds
to the two reflect answers, less the distance between the two reflect answers, above zero. "More than they should" is
said only if the model's move in code's direction, less code's own move, is above zero by the same test.

    conda run --no-capture-output -n nlab python research/experiments/exp0115_s3a_loop_outcomes.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0115_s3a_loop_outcomes.py prepare --stage forecast
    conda run --no-capture-output -n nlab python research/experiments/exp0115_s3a_loop_outcomes.py run --stage forecast [--check]
    conda run --no-capture-output -n nlab python research/experiments/exp0115_s3a_loop_outcomes.py formcheck --stage forecast
    (then the same three with --stage write and with --stage apply, and)
    conda run --no-capture-output -n nlab python research/experiments/exp0115_s3a_loop_outcomes.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import functools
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
import exp0111_s3a_loop_probe as m11  # noqa: E402  (the test by pools, R1's and R2's differences, the reading of a retry chain)
import exp0114_s3a_outcomes_probe as p14  # noqa: E402  (the items, the ledger, the reading of a reply, D and the ceiling)

o2, x, e88 = p14.o2, p14.x, p14.e88
e83, e23, sc, env, ren = p14.e83, p14.e23, p14.sc, p14.env, p14.ren
VERSION = "loop-outcomes-v0"
OUT = env.DRIVE / "s3" / "exp0115"
RUN = "exp0115_loop"
POOL_DRAW = 20261215
N_POOLS = 27
POOL_SIZE = 20
STAGES = ("forecast", "write", "apply")
REQUESTS = m11.REQUESTS                              # request -> (how the cases of its pool ended, which text asks)
TWICE = m11.TWICE
ARMS = ("cases", *REQUESTS)
CHECK_MIN = {"forecast": 5, "write": 12, "apply": 13}
MODEL, TRIES = p14.MODEL, p14.TRIES
RIGHT = "ZELK"                                       # the type that deserves more trust in this universe
assert REQUESTS == {"study": ("true", "study"), "careful1": ("true", "careful"), "careful2": ("true", "careful"),
                    "reflect1": ("true", "reflect"), "reflect2": ("true", "reflect"), "swap": ("turned", "reflect")}
assert e88.EFFORT == "medium" and m11.T95 == {26: 2.0555} and m11.FLIPS == 100_000 and TRIES == m11.TRIES == 4

FREE = ("\n\nYou will later be asked to forecast new cases of this same universe, one at a time, and you will not see these earlier "
        "cases again. Write notes to yourself for then: what you have learned about this universe that would help you forecast better. "
        "Do not mention any particular case, place or source by name; the two types of source may be named. Use at most 120 words.\n"
        "Reply with one paragraph that begins with `NOTES: `, then a last line `TYPES: ` followed by ZELK, MORV or SAME: which type of "
        "source deserves more trust in this universe, or SAME if neither does. Write nothing else.")
CAREFUL = ("Go through the earlier cases one at a time first: for each, see what its sources reported and how it ended, and work out "
           "what that says about how to weigh such sources. Nothing to change is a possible answer.")
PASSAGE = ("Each earlier case also shows the forecast you made for it before you knew how it would end, and the score of that forecast. "
           "Go through them one at a time first: for each, see what its sources reported, what you forecast and how it ended, and work "
           "out what you would weigh differently. Nothing to change is a possible answer.")
ASK = {"study": FREE, "careful": "\n\n" + CAREFUL + FREE, "reflect": "\n\n" + PASSAGE + FREE}
ENDED = "  How it ended: "
OWN = m11.OWN
SCORE = m11.SCORE
NOTES_HEAD = "Notes written earlier, after studying 20 earlier cases of the same universe as the one below:\n{notes}\n\n"
TYPES = re.compile(r"^TYPES:\s*\**\s*(ZELK|MORV|SAME)\b", re.IGNORECASE)
NOTES_LINE = re.compile(r"^NOTES:\s*(.*)$", re.IGNORECASE)
COUNTS = re.compile(r"\b\d+\s*(?:of|/|out of|vs\.?|against|to)\s*\d+\b", re.IGNORECASE)
TEXTS = {"ask": ASK, "own": OWN, "score": SCORE, "notes_head": NOTES_HEAD, "ledger": p14.LEDGER}
assert OWN == "  Your forecast before you knew how it would end: a probability of {p} that {event}."


# ---------------------------------------------------------------- items, pools, texts

@functools.lru_cache(maxsize=None)
def items() -> tuple:
    return tuple(p14.items())


def item_body(it: dict) -> str:
    """EXP-0114's arm ul: the rule unstated, the ledger asked."""
    return p14.prompt(it, "ul")


@functools.lru_cache(maxsize=None)
def pool_of(i: int) -> tuple:
    """Pool i: 20 fresh past cases, each with its reference and readers beside it, as an item has them."""
    return tuple({**ep, **o2.describe(ep["world"])} for ep in o2.draw_pool("dev", POOL_DRAW, i, POOL_SIZE))


def pool_index(j: int) -> int:
    """The pool of item j. The two items of a pool stand 27 apart in EXP-0113's order, which runs by size: so they differ in size."""
    return j % N_POOLS


def turned(pool) -> tuple:
    return tuple({**ep, "gold": {**ep["gold"], "outcome": 1 - ep["gold"]["outcome"]}} for ep in pool)


def event_of(ep: dict) -> str:
    """The event of a past case, in the words of its story, as its experience text gives it."""
    d, _, _, fill = o2.story(ep, o2.domain_of(ep), "dev")
    return fill(d["event"])


def loop_text(pool, own: list[float]) -> str:
    """The pool's experience text, and in each case the model's own forecast before how it ended and the score of it after."""
    out, cases = [], iter(zip(pool, own, strict=True))
    for ln in o2.render_experience(pool).split("\n"):
        if ln.startswith(ENDED):
            ep, p = next(cases)
            out += [OWN.format(p=m11.two(p), event=event_of(ep)), ln, SCORE.format(s=m11.shown_score(p, ep["gold"]["outcome"]))]
        else:
            out.append(ln)
    assert next(cases, None) is None
    return "\n".join(out)


def cases_prompt(pool, it: dict) -> str:
    return o2.render_experience(pool) + "\n\n" + item_body(it)


# ---------------------------------------------------------------- the three plans

def forecast_plan() -> list[dict]:
    return [{"id": f"f.p{i:02d}.w{k:02d}.s1", "agent": p14.AGENT, "pool": i, "world": k, "item": ep, "prompt": item_body(ep)}
            for i in range(N_POOLS) for k, ep in enumerate(pool_of(i), 1)]


def write_plan(own: dict[tuple, dict]) -> list[dict]:
    out = []
    for i in range(N_POOLS):
        ps = [own[(i, k)]["p"] for k in range(1, POOL_SIZE + 1)]
        for request, (how, ask) in REQUESTS.items():
            pool = pool_of(i) if how == "true" else turned(pool_of(i))
            text = loop_text(pool, ps) if ask == "reflect" else o2.render_experience(pool)
            out.append({"id": f"w.p{i:02d}.{request}.s1", "agent": p14.AGENT, "pool": i, "request": request, "prompt": text + ASK[ask]})
    return out


def apply_plan(notes: dict[tuple, dict]) -> list[dict]:
    out = []
    for j, it in enumerate(items()):
        i = pool_index(j)
        for arm in ARMS:
            prompt = cases_prompt(pool_of(i), it) if arm == "cases" else NOTES_HEAD.format(notes=notes[(i, arm)]["text"]) + item_body(it)
            out.append({"id": f"{it['id']}.p{i:02d}.{arm}.s1", "agent": p14.AGENT, "pool": i, "arm": arm, "item": it, "prompt": prompt})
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


root_of, tries_before, reply_of, set_aside = m11.root_of, m11.tries_before, m11.reply_of, m11.set_aside


# ---------------------------------------------------------------- the replies of record

def take_in(d: Path) -> dict[str, dict]:
    """EXP-0111's: every reply in the inbox into the record, a reply of another model set aside first."""
    done = {r["id"] for r in e23.records(d)}
    for path in sorted((d / "inbox").glob("*.txt")):
        if path.stem not in done and not set_aside(d, path.stem):
            reply = path.read_text(encoding="utf-8")
            if m11.BREAKS.search(reply):
                path.write_text(m11.BREAKS.sub("\n", reply), encoding="utf-8")
    e23.ingest(argparse.Namespace(run=RUN))
    return {r["id"]: r for r in e23.records(d)}


def gather(stage: str, plan: list[dict]) -> dict[str, dict | None]:
    recs = take_in(e23.run_dir(RUN))
    found = {c["id"]: reply_of(recs, c["id"]) for c in plan}
    waiting = [cid for cid, (settled, _) in found.items() if not settled]
    if waiting:
        sys.exit(f"the {stage} stage is incomplete: {len(waiting)} of {len(plan)} calls have no valid reply yet (the first: {waiting[0]}); "
                 f"run --stage {stage} first")
    return {cid: r for cid, (_, r) in found.items()}


def read_answer(r: dict | None, it: dict) -> dict:
    return {"record_id": r["id"] if r else None, **p14.read(r["reply"] if r else None, it, "ul")}


def own_forecasts(replies: dict[str, dict | None]) -> dict[tuple, dict]:
    return {(c["pool"], c["world"]): {"id": c["id"], **read_answer(replies[c["id"]], c["item"])} for c in forecast_plan()}


def read_note(reply: str) -> dict:
    """EXP-0108's reading of a note, with this universe's types."""
    lines = [ln.strip() for ln in reply.splitlines()]
    while lines and x.ITEM.match(lines[-1].replace("*", "").replace("`", "")):
        lines.pop()
    claim, body = None, []
    for ln in lines:
        t = TYPES.match(ln.replace("**", "").replace("`", ""))
        if t:
            claim = t.group(1).upper()
        else:
            body.append(ln)
    start = next((n for n, ln in enumerate(body) if NOTES_LINE.match(ln.replace("**", "").replace("`", ""))), None)
    if start is not None:
        text = "\n".join([NOTES_LINE.match(body[start].replace("**", "").replace("`", "")).group(1)] + body[start + 1:]).strip()
    else:
        text = "\n".join(body).strip()
    return {"text": text, "has_line": start is not None, "claim": claim, "words": len(text.split()), "gives_counts": bool(COUNTS.search(text))}


def read_notes(plan: list[dict], replies: dict[str, dict | None]) -> dict[tuple, dict]:
    lost = [cid for cid, r in replies.items() if r is None]
    if lost:
        sys.exit(f"{TRIES} replies in a row failed for {', '.join(lost)}; an arm without its notes cannot be asked")
    return {(c["pool"], c["request"]): {"id": c["id"], "record_id": replies[c["id"]]["id"], **read_note(replies[c["id"]]["reply"])} for c in plan}


def build(stage: str) -> dict:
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
    return "".join(json.dumps({k: c[k] for k in ("id", "agent", "prompt")}, ensure_ascii=False) + "\n" for c in plan)


def save(name: str, by_key: dict[tuple, dict]) -> str:
    text = json.dumps({"|".join(map(str, k)): v for k, v in by_key.items()}, indent=1, ensure_ascii=False, default=str)
    (OUT / name).write_text(text, encoding="utf-8")
    return sha(text)


def prepared(stage: str) -> dict:
    path = OUT / f"prepared_{stage}.json"
    if not path.exists():
        sys.exit(f"the {stage} stage is not prepared; run prepare --stage {stage} first")
    return json.loads(path.read_text(encoding="utf-8"))


def gate_held() -> None:
    """EXP-0114's gate, read from its score: the loop is tried here only if it held."""
    path = p14.OUT / "score.json"
    if not path.exists() or not json.loads(path.read_text(encoding="utf-8"))["gate"]["the loop is built here"]:
        sys.exit("EXP-0114's gate has not held; nothing is asked")


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    gate_held()
    OUT.mkdir(parents=True, exist_ok=True)
    b = build(a.stage)
    plan = b[a.stage]
    path = OUT / f"calls_{a.stage}.jsonl"
    path.write_text(calls_text(plan), encoding="utf-8")
    record = {"experiment": "EXP-0115", "version": VERSION, "stage": a.stage, "calls": len(plan), "effort": e88.EFFORT, "pool_draw": POOL_DRAW,
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in plan])), "form_check": check_ids(a.stage, plan),
              "sha256_texts": sha(json.dumps(TEXTS, sort_keys=True)), "sha256_calls": sha(calls_text(plan)),
              "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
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
    take_in(d)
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
            n = read_note(reply)
            ok, info = n["has_line"] and n["claim"] is not None, f"{n['words']} words, NOTES line {n['has_line']}, TYPES line {n['claim'] is not None}"
        else:
            row = p14.read(reply, asked[cid if a.stage == "forecast" else cid.split(".")[0]], "ul")
            ok, info = row["parsed"], row["why"] or ""
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  {info}" + (f"  (reply {len(tries)})" if len(tries) > 1 else ""))
    print(f"[formcheck] {a.stage}: {good} of {seen} in form ({len(want)} in the check; stands if at least {CHECK_MIN[a.stage]} are)")


# ---------------------------------------------------------------- scoring

dist, by_pool, met, two_samples, rounded = m11.dist, m11.by_pool, m11.met, m11.two_samples, m11.rounded
loop_less_look, outcomes_move = m11.loop_less_look, m11.outcomes_move


def beyond(p: dict, code: dict) -> np.ndarray:
    """EXP-0111's: how much further than code the model moves when the outcomes are turned, in the direction code moves."""
    step = sc.logit(code["turned"]) - sc.logit(code["true"])
    return np.sign(step) * (sc.logit(p["swap"]) - (sc.logit(p["reflect1"]) + sc.logit(p["reflect2"])) / 2) - np.abs(step)


def by_code() -> dict[str, np.ndarray]:
    out = {}
    for name, change in (("true", tuple), ("turned", turned)):
        ll = [o2.pool_evidence(change(pool_of(i))) for i in range(N_POOLS)]
        out[name] = np.array([o2.ecode(it["world"], ll[pool_index(j)]) for j, it in enumerate(items())])
    return out


def evidence(pool) -> dict:
    """What a pool says about the types (E-code's grid, equal weights): the log Bayes factor of a number for each type against one
    number for both, and the probability that zelk's number is above morv's."""
    ll = o2.pool_evidence(pool)
    n = len(o2.G)
    w = np.exp(ll - ll.max())
    w /= w.sum()
    zi, mi = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")          # ll is indexed [zelk's number, morv's]
    return {"log_bf": float(o2.lse(ll) - 2 * math.log(n) - (o2.lse(np.diag(ll).copy()) - math.log(n))),
            "p_zelk_above_morv": float(w[zi > mi].sum())}


def on_file() -> dict[tuple, float]:
    """EXP-0114's answers of record without experience (ul) and with the rule stated (sl)."""
    d = e23.run_dir(p14.RUN)
    recs = {r["id"]: r for r in e23.records(d)}
    out = {}
    for it in items():
        for arm in ("ul", "sl"):
            settled, r = reply_of(recs, f"{it['id']}.{arm}.s1")
            if not settled:
                sys.exit(f"EXP-0114 has no settled reply for {it['id']} {arm}")
            out[(it["id"], arm)] = p14.read(r["reply"] if r else None, it, arm)["p"]
    return out


TOKENS = lambda u: u["input"] + u["cache_write"] + u["cache_read"] + u["output"]  # noqa: E731


def analyse(b: dict, replies: dict[str, dict | None], prior: dict[tuple, float], usage) -> tuple[dict, list[dict]]:
    """Everything scored from the plans, the replies of record, EXP-0114's answers on file and the usage of a record (``usage(id)``).
    Reads nothing from disk, so that the self-test scores planted answers through the same lines."""
    its, own, notes = items(), b["own"], b["notes"]
    code = by_code()
    q, pools = np.array([it["posterior"] for it in its]), np.array([pool_index(j) for j in range(len(its))])
    rows = []
    for c in b["apply"]:
        it, r = c["item"], replies[c["id"]]
        row = {"id": c["id"], "arm": c["arm"], "pool": c["pool"], "item": it["id"], "k": it["cell"]["k"], "reference": it["posterior"],
               **read_answer(r, it), "usage": usage(r["id"]) if r else None}
        rows.append({**row, "err": x.gap(row["p"], it["posterior"])})

    p = {arm: np.array([r["p"] for r in rows if r["arm"] == arm]) for arm in ARMS}       # in the order of the items
    p |= {"no experience": np.array([prior[(it["id"], "ul")] for it in its]), "stated": np.array([prior[(it["id"], "sl")] for it in its]),
          "face reader": np.array([o2.forecast(it["world"], o2.FACE) for it in its]), "code, the same 20 cases": code["true"],
          "code, outcomes turned": code["turned"], "reference": q}
    err = two_samples({name: dist(v, q) for name, v in p.items()})

    r1, r2, ideal = loop_less_look(err), outcomes_move(p), dist(code["true"], code["turned"])
    rule1, rule2, more = by_pool(r1, pools), by_pool(r2, pools), by_pool(beyond(p, code), pools)
    out: dict = {"experiment": "EXP-0115", "version": VERSION, "calls": {stage: len(b[stage]) for stage in STAGES}, "rules": {
        "R1, the loop teaches more than the same careful look": {"met": met(rule1, -1), "error, reflect less careful": rule1},
        "R2, outcomes move the lesson": {
            "met": met(rule2, +1), "swap to reflect, less reflect to reflect": rule2,
            "mean_distance": {"swap to reflect": float((r2 + dist(p["reflect1"], p["reflect2"])).mean()), "reflect1 to reflect2": float(dist(p["reflect1"], p["reflect2"]).mean())},
            "an ideal learner: code's move from true to turned outcomes (a distance: its p says nothing)": by_pool(ideal, pools),
            "the model's move in code's direction, less code's": more, "more than they should": met(more, +1)}}}

    samples = {**TWICE, **{name: [name] for name in p}}
    removed = lambda name, base: 1 - float(np.mean([(p[s] - q) ** 2 for s in samples[name]]) / np.mean((p[base] - q) ** 2))  # noqa: E731
    out["arms"] = {}
    for name, parts in samples.items():
        out["arms"][name] = {"mean_abs_logodds_error": float(np.mean(err[name])), "share_of_the_face_gap_removed": removed(name, "face reader"),
                             "share_of_the_no_experience_gap_removed": removed(name, "no experience"),
                             "how_extreme_mean_abs_logodds": float(np.mean([np.abs(sc.logit(p[s])) for s in parts]))}
        if name in ARMS:
            rs = [r for r in rows if r["arm"] == name]
            named = [r.get("named") or {} for r in rs]
            numbers = {k: [n[k] for n in named if isinstance(n.get(k), float)] for k in o2.KINDS}
            out["arms"][name].update(unreadable_probability=sum(r["f_self"] is None for r in rs), well_formed=sum(r["parsed"] for r in rs),
                                     f_code_agrees_with_f_self=sum(r["parsed"] and r["self_code"] <= x.TOL for r in rs),
                                     numbers_named_median={k: float(np.median(v)) if v else None for k, v in numbers.items()},
                                     zelk_named_above_morv=sum(all(isinstance(n.get(k), float) for k in o2.KINDS) and n["zelk"] > n["morv"] for n in named))
    less = lambda u, v: by_pool(err[u] - err[v], pools)  # noqa: E731
    given = "code, the same 20 cases"
    out["contrasts, abs log-odds error"] = {
        "careful less study: what a closer look adds": less("careful", "study"), "reflect less study: the loop and the closer look": less("reflect", "study"),
        **{f"{arm} less no experience": less(arm, "no experience") for arm in (*ARMS, *TWICE, given)},
        **{f"{arm} less cases": less(arm, "cases") for arm in ("study", *TWICE)},
        **{f"{arm} less {given}": less(arm, given) for arm in ("cases", "study", *TWICE)}, "swap less reflect": less("swap", "reflect")}

    cases = [c["item"] for c in b["forecast"]]                    # the model's own forecasts of the past cases
    mine = np.array([own[(c["pool"], c["world"])]["p"] for c in b["forecast"]])
    wq, wf, wy = (np.array([f(ep) for ep in cases]) for f in (lambda ep: ep["posterior"], lambda ep: ep["rules"]["face"], lambda ep: ep["gold"]["outcome"]))
    out["own_forecasts"] = {
        "cases": len(cases), "unreadable_probability": sum(v["f_self"] is None for v in own.values()), "well_formed": sum(v["parsed"] for v in own.values()),
        "mean_abs_logodds_error": {"own": float(dist(mine, wq).mean()), "face reader": float(dist(wf, wq).mean())},
        "mean_distance_from_the_face_reader": float(dist(mine, wf).mean()),
        "brier_on_how_the_cases_ended": {name: float(np.mean((v - wy) ** 2)) for name, v in (("own", mine), ("face reader", wf), ("reference", wq))},
        "brier_on_the_turned_outcomes": float(np.mean((mine - 1 + wy) ** 2)), "shown_as_0.00_or_1.00": sum(m11.two(v) in ("0.00", "1.00") for v in mine)}

    use = {k: usage(v["record_id"]) for k, v in notes.items()}
    out["notes"] = {"without_notes_line": sum(not v["has_line"] for v in notes.values()), "without_types_line": sum(v["claim"] is None for v in notes.values()),
                    "giving_counts": sum(v["gives_counts"] for v in notes.values()),
                    "by_request": {req: {"claims": dict(Counter(str(notes[(i, req)]["claim"]) for i in range(N_POOLS))),
                                         "words_least_mean_most": [f([notes[(i, req)]["words"] for i in range(N_POOLS)]) for f in (min, lambda w: float(np.mean(w)), max)],
                                         "output_tokens_mean": float(np.mean([use[(i, req)]["output"] for i in range(N_POOLS)])),
                                         "tokens_mean": float(np.mean([TOKENS(use[(i, req)]) for i in range(N_POOLS)]))} for req in REQUESTS}}
    out["by_pool"] = {str(i): {"claims": {req: notes[(i, req)]["claim"] for req in REQUESTS},
                               "evidence": {"true": evidence(pool_of(i)), "turned": evidence(turned(pool_of(i)))},
                               "mean_abs_logodds_error": {name: err[name][pools == i].mean() for name in (*ARMS, "no experience", given)}}
                      for i in range(N_POOLS)}
    return out, rows


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    b = build("apply")
    replies = gather("apply", b["apply"])
    sent = {c["id"]: c["prompt"] for c in e23.calls(d)}
    for stage in STAGES:      # what is scored is what was asked: the prompts built from the replies of record are the ones sent
        if any(sent[c["id"]] != c["prompt"] + e23.CANARY.format(code=e23.code_for(c["id"])) for c in b[stage]):
            sys.exit(f"the {stage} prompts built from the record are not the ones that were sent")
    out, rows = analyse(b, replies, on_file(), lambda rid: e83.cli_usage(d, rid))
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows), encoding="utf-8")

    recs = {r["id"]: r for r in e23.records(d)}
    spent: dict = {stage: Counter() for stage in STAGES}
    for path in (d / "cli").glob("*.json"):            # every call made, the failed and the set-aside ones included
        u = e83.cli_usage(d, path.stem)
        spent[stage_of(path.stem)].update(calls=1, tokens=TOKENS(u), output=u["output"], cost_usd=u["cost_usd"] or 0)
    out["spent"] = {**{stage: dict(v) for stage, v in spent.items()}, "tokens": sum(v["tokens"] for v in spent.values()),
                    "cost_usd": float(sum(v["cost_usd"] for v in spent.values()))}
    out["transport"] = {"replies_without_a_valid_canary": sum(not r["canary_ok"] for r in recs.values()),
                        "served_by_another_model_and_asked_again": len(list((d / "cli").glob("*.other-*.json"))),
                        "calls_without_a_valid_reply": sum(v["record_id"] is None for v in (*b["own"].values(), *rows)),
                        "cli": sorted({json.loads(ln)["cli"] for ln in (OUT / "runs.jsonl").read_text(encoding="utf-8").splitlines()})}
    out = rounded(out)
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}; the forecasts in {OUT / 'forecasts.json'}, "
          f"the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- self-test (no model)

def taken_apart(text: str) -> tuple[str, list[tuple]]:
    """A loop text without the line before and the line after each "How it ended", and what those lines show: forecast, event, score."""
    own = re.compile(r"^  Your forecast before you knew how it would end: a probability of (\d\.\d\d) that (.+)\.$")
    scored = re.compile(r"^  Score of that forecast: (\d\.\d\d) \(squared error: 0 is best, 1 is worst\)\.$")
    lines = text.split("\n")
    at = [n for n, ln in enumerate(lines) if ln.startswith(ENDED)]
    assert all(o2.CASE_SOURCE.match(lines[n - 2]) for n in at)
    shown = [(*own.match(lines[n - 1]).groups(), scored.match(lines[n + 1]).group(1)) for n in at]
    return "\n".join(ln for n, ln in enumerate(lines) if n - 1 not in at and n + 1 not in at), shown


def selftest(a: argparse.Namespace) -> None:
    """On the registered pools and items, with the face reader's answers in place of the model's. Writes to OUT only."""
    env.need_drive()
    its, fp = items(), forecast_plan()
    reply = {c["id"]: {"id": c["id"], "reply": p14.write_reply(c["item"], o2.FACE)} for c in fp}
    unread = fp[7]
    reply[unread["id"]]["reply"] = "\n".join(ln for ln in reply[unread["id"]]["reply"].split("\n") if not ln.startswith("PROBABILITY"))
    own = own_forecasts(reply)
    wp = write_plan(own)
    prompt = {(c["pool"], c["request"]): c["prompt"] for c in wp}
    notes = {(i, req): {"id": f"w.p{i:02d}.{req}.s1", "record_id": f"w.p{i:02d}.{req}.s1",
                        **read_note(f"NOTES: Zelk sources are sharp ({i}, {req}).\nTYPES: ZELK\nITEM 0000ABCD")} for i in range(N_POOLS) for req in REQUESTS}
    ap = apply_plan(notes)
    arm_of = {(c["item"]["id"], c["arm"]): c for c in ap}

    parsed = []
    for c in fp:
        domain, w = o2.domain_of(c["item"]), c["item"]["world"]
        text = c["prompt"].removesuffix(p14.LEDGER)
        back = o2.parse(text, domain)
        parsed.append(text != c["prompt"] and back["form"] == "unstated" and o2.keys(back) == o2.keys(w) and "How it ended" not in c["prompt"])

    apart = {k: taken_apart(v.removesuffix(ASK["reflect"])) for k, v in prompt.items() if REQUESTS[k[1]][1] == "reflect"}
    right, asked = True, {(c["pool"], c["world"]): c["prompt"] for c in fp}
    whole = lambda s: int(s.replace(".", ""))        # noqa: E731
    squared = lambda h, y: ((100 * y - h) ** 2 + 50) // 100  # noqa: E731
    for (i, req), (text, shown) in apart.items():
        told = [w["outcome"] for w in o2.parse_experience(text, [o2.domain_of(ep) for ep in pool_of(i)])]
        for k, (ep, y, (f, event, s)) in enumerate(zip(pool_of(i), told, shown, strict=True), 1):
            right &= f == m11.two(own[(i, k)]["p"]) and f"- Question: what is the probability that {event}?" in asked[(i, k)]
            right &= y == (1 - ep["gold"]["outcome"] if req == "swap" else ep["gold"]["outcome"]) and whole(s) == squared(whole(f), y)
    only_outcomes = True
    for i in range(N_POOLS):
        pairs = list(zip(prompt[(i, "reflect1")].split("\n"), prompt[(i, "swap")].split("\n"), strict=True))
        ends = [(u, v) for u, v in pairs if u.startswith(ENDED)]
        words = [o2.l2.WORDS[o2.domain_of(ep)]["out"] for ep in pool_of(i)]
        only_outcomes &= all(u == v for u, v in pairs if not u.startswith((ENDED, SCORE.split("{")[0])))
        only_outcomes &= [{u.removeprefix(ENDED).rstrip("."), v.removeprefix(ENDED).rstrip(".")} for u, v in ends] == [set(w) for w in words]

    key = lambda w: json.dumps({k: w[k] for k in ("prior", "kinds", "a", "b", "new")}, sort_keys=True)  # noqa: E731
    new = [key(ep["world"]) for i in range(N_POOLS) for ep in pool_of(i)]
    code = by_code()
    q, pools = np.array([it["posterior"] for it in its]), np.array([pool_index(j) for j in range(len(its))])
    face = np.array([o2.forecast(it["world"], o2.FACE) for it in its])
    removes = lambda v: 1 - float(np.mean((v - q) ** 2) / np.mean((face - q) ** 2))  # noqa: E731
    sent14 = {json.loads(ln)["id"]: json.loads(ln)["prompt"] for ln in (p14.OUT / "calls.jsonl").read_text(encoding="utf-8").splitlines()}
    try:
        prior = on_file()
    except SystemExit:
        prior = {}

    bad, ok = {"canary_ok": False}, {"canary_ok": True}
    chain = (reply_of({"X": ok}, "X") == (True, ok) and reply_of({"X": bad, "X.r1": ok}, "X") == (True, ok)
             and reply_of({}, "X") == (False, None) and reply_of({"X" + ".r1" * k: bad for k in range(TRIES)}, "X") == (True, None))
    sizes_of = [[its[j]["cell"]["k"] for j in np.flatnonzero(pools == i)] for i in range(N_POOLS)]
    rng = np.random.default_rng(1)
    noise = 0.2 * rng.normal(size=N_POOLS)[pools] + 0.3 * rng.normal(size=len(its))
    noise -= noise.mean()
    flat, there = by_pool(noise, pools), by_pool(noise - 0.3, pools)
    tested = met(there, -1) and not met(there, +1) and not met(flat, -1) and not met(flat, +1)
    ideal = {"swap": code["turned"], "reflect1": code["true"], "reflect2": code["true"]}

    # scoring, through the same lines as score, on planted answers: a face ledger whose probability line is the answer planted
    j_of = {it["id"]: j for j, it in enumerate(its)}
    b = {"forecast": fp, "own": own, "write": wp, "notes": notes, "apply": ap}
    learns = lambda arm, j: code["turned"][j] if arm == "swap" else code["true"][j] if arm.startswith("reflect") else face[j]  # noqa: E731
    planted = lambda answer: {c["id"]: {"id": c["id"], "reply": p14.write_reply(c["item"], o2.FACE, p=answer(c["arm"], j_of[c["item"]["id"]]))}  # noqa: E731
                              for c in ap}
    on = {(it["id"], arm): v for j, it in enumerate(its) for arm, v in (("ul", face[j]), ("sl", q[j]))}
    usage = lambda rid: {"input": 10, "cache_write": 0, "cache_read": 0, "output": 5, "cost_usd": 0.0}  # noqa: E731
    (lo, lrows), (fl, _) = (analyse(b, planted(f), on, usage) for f in (learns, lambda arm, j: face[j]))
    R1, R2 = "R1, the loop teaches more than the same careful look", "R2, outcomes move the lesson"
    scored = (lo["rules"][R1]["met"] and lo["rules"][R2]["met"] and not lo["rules"][R2]["more than they should"]
              and not fl["rules"][R1]["met"] and not fl["rules"][R2]["met"] and fl["rules"][R1]["error, reflect less careful"]["mean"] == 0
              and len(lrows) == 378 and all(r["parsed"] for r in lrows) and lo["own_forecasts"]["unreadable_probability"] == 1
              and lo["notes"]["by_request"]["swap"]["claims"] == {"ZELK": N_POOLS} and abs(lo["arms"]["careful"]["share_of_the_face_gap_removed"]) < 0.001
              and abs(lo["arms"]["reflect"]["share_of_the_face_gap_removed"] - removes(code["true"])) < 0.01)
    everything = [c["id"] for c in fp + wp + ap]
    refs = [(c["prompt"], [c["item"]["posterior"]]) for c in fp] + [(c["prompt"], [ep["posterior"] for ep in pool_of(c["pool"])]) for c in wp]
    refs += [(c["prompt"], [c["item"]["posterior"]] + [ep["posterior"] for ep in pool_of(c["pool"])]) for c in ap]

    checks = {
        "540, 162 and 378 calls, ids unique": (len(fp), len(wp), len(ap)) == (540, 162, 378) and len(set(everything)) == 1080,
        "6, 12 and 14 calls in the form checks, every request and arm among them": [len(set(check_ids(s, pl))) for s, pl in zip(STAGES, (fp, wp, ap))] == [6, 12, 14]
        and all({cid.split(".")[2] for cid in check_ids(s, pl)} == set(names) for s, pl, names in (("write", wp, REQUESTS), ("apply", ap, ARMS))),
        "stages and calls are read from ids, retries included": all(
            stage_of(cid + r) == s and root_of(cid + r) == cid for s, pl in zip(STAGES, (fp, wp, ap)) for cid in (c["id"] for c in pl) for r in ("", ".r1", ".r1.r1")),
        "pools are development draws of O2 in development stories, two types a case": all(
            ep["world"]["family"] == "O2" and "-dev-" in ep["id"] and o2.domain_of(ep) in ren.DEV_DOMAINS and sorted(ep["world"]["kinds"]) == [0, 1]
            for i in range(N_POOLS) for ep in pool_of(i)),
        "no past case is repeated or is an item": len(set(new)) == 540 and not set(new) & {key(it["world"]) for it in its},
        "every item's prompt is the one EXP-0114 sent in its arm ul": all(item_body(it) == sent14[f"{it['id']}.ul.s1"] for it in its),
        "stage 1 asks in that form, and every stage 1 text parses back and holds no outcome": all(parsed) and all(c["prompt"] == item_body(c["item"]) for c in fp),
        "an unreadable forecast is shown as 0.50 and counted": own[(unread["pool"], unread["world"])]["p"] == 0.5 and sum(v["f_self"] is None for v in own.values()) == 1
        and apart[(unread["pool"], "reflect1")][1][unread["world"] - 1][0] == "0.50",
        "study is the pool's experience text and the free request": all(prompt[(i, "study")] == o2.render_experience(pool_of(i)) + FREE for i in range(N_POOLS)),
        "careful is study's text and request with one passage before the request, asked twice alike": all(
            prompt[(i, "careful1")] == prompt[(i, "careful2")] == o2.render_experience(pool_of(i)) + "\n\n" + CAREFUL + FREE for i in range(N_POOLS)),
        "careful shows no forecast and no score": not any(w in prompt[(i, "careful1")] for i in range(N_POOLS) for w in (OWN.split("{")[0], SCORE.split("{")[0], "forecast you made")),
        "careful's passage is reflect's but for the forecasts": all(s in PASSAGE and s in CAREFUL for s in (
            " one at a time first: for each, see what its sources reported", "how it ended, and work out what ", " Nothing to change is a possible answer.")),
        "the reflect text without its added lines is the study text": all(apart[(i, req)][0] + FREE == prompt[(i, "study")] for i in range(N_POOLS) for req in ("reflect1", "reflect2")),
        "the added lines give each case's own forecast, of the event it was asked about, and its squared error": right,
        "reflect1 and reflect2 are asked alike": all(prompt[(i, "reflect1")] == prompt[(i, "reflect2")] for i in range(N_POOLS)),
        "swap differs from reflect1 in outcomes and scores only, and in every outcome": only_outcomes,
        "cases is the pool's experience text before the item's prompt": all(arm_of[(it["id"], "cases")]["prompt"] == cases_prompt(pool_of(pool_index(j)), it) for j, it in enumerate(its)),
        "the note arms of an item differ in the notes only, with no case": all(
            (c := arm_of[(it["id"], req)])["prompt"].replace(notes[(c["pool"], req)]["text"], "{notes}") == NOTES_HEAD + item_body(it)
            and "Earlier case" not in c["prompt"] for it in its for req in REQUESTS),
        "two items a pool, of different sizes, sharing its pool in every arm": all(len(s) == 2 and s[0] != s[1] for s in sizes_of)
        and len({(c["item"]["id"], c["pool"]) for c in ap}) == 54,
        "no reference value in a prompt": not any(f"{v:.4f}" in text for text, vs in refs for v in vs),
        "a note's TYPES line names this universe's types": read_note("NOTES: z.\nTYPES: ZELK\nITEM 0000ABCD")["claim"] == "ZELK"
        and read_note("**NOTES:** a\n**TYPES:** morv")["claim"] == "MORV" and read_note("NOTES: a\nTYPES: KORIN")["claim"] is None,
        "EXP-0114's answers without experience and stated are on file": len(prior) == 108,
        "scored on planted answers: a loop that learns as code does meets R1 and R2 and moves no further than code; answers that never move meet neither": scored,
        "code learns from the 20-case pools, and turned outcomes mislead it": removes(code["true"]) > 0.5 and removes(code["turned"]) < 0,
        "a retry is followed along its chain, four replies at most": chain,
        "R1's and R2's differences on worked examples": bool(np.isclose(loop_less_look({"study": 9.0, "careful1": 0.5, "careful2": 0.3, "reflect1": 0.2, "reflect2": 0.1, "swap": 7.0}), 0.15 - 0.4)
                                                             and np.isclose(outcomes_move({"swap": o2.sig(2.0), "reflect1": o2.sig(0.0), "reflect2": o2.sig(1.0)}), (2 + 1) / 2 - 1)),
        "a model that moves as code does moves no further than code": bool(np.allclose(beyond(ideal, code), 0)),
        "the test by pools on planted differences: a real one is met with its sign only, and none without one": tested,
    }
    ev = [evidence(pool_of(i)) for i in range(N_POOLS)]
    out = {"version": VERSION, "pools": N_POOLS, "calls": {s: len(pl) for s, pl in zip(STAGES, (fp, wp, ap))},
           "prompt_characters": {"forecast": int(np.mean([len(c["prompt"]) for c in fp])),
                                 **{f"write {r}": int(np.mean([len(c["prompt"]) for c in wp if c["request"] == r])) for r in REQUESTS},
                                 **{f"apply {arm}": int(np.mean([len(c["prompt"]) for c in ap if c["arm"] == arm])) for arm in ARMS}},
           "code_removes_of_the_face_gap": {"true outcomes": removes(code["true"]), "turned outcomes": removes(code["turned"])},
           "code_abs_logodds_error": {k: float(dist(v, q).mean()) for k, v in code.items()},
           "code_moves_when_the_outcomes_are_turned": by_pool(dist(code["true"], code["turned"]), pools),
           "pools": {"log_bf_median": float(np.median([e["log_bf"] for e in ev])), "p_zelk_above_morv_median": float(np.median([e["p_zelk_above_morv"] for e in ev])),
                     "pools_where_zelk_is_above_morv_with_p_0.9": sum(e["p_zelk_above_morv"] >= 0.9 for e in ev)},
           "planted_learner": {"R1": lo["rules"][R1]["error, reflect less careful"], "beyond code": lo["rules"][R2]["the model's move in code's direction, less code's"]},
           "checks": {k: bool(v) for k, v in checks.items()}, "sha256_texts": sha(json.dumps(TEXTS, sort_keys=True)),
           "sha256_forecast_calls": sha(calls_text(fp))}
    passed = all(out["checks"].values())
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
