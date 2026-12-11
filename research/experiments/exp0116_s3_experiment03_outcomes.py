"""EXP-0116: Experiment 03 of sub-study S3, a second confirmatory test. Where only how past cases ended can teach: does
the model learn, does a note it writes carry the lesson, and does the ledger of each answer name what it learned?

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, "Experiment 03, second confirmatory test"
(drafted 2026-12-11 for the owner; section 16, decision 14). NOT TO BE RUN before the owner freezes it and its
pre-registration, with the draws below, is committed and pushed (AGENTS.md rule 4). ``prepare`` refuses otherwise: it
asks for the registration commit and checks that origin/main holds it, that it holds EXP-0116's PRE-REGISTRATION
section with the owner's freeze in the first status line of that section, that the section gives this script's
SHA-256, and that the commit holds this script, every module of this repository the script loads and the model's
definition, byte for byte. ``run`` and ``score`` check the same again, and every call on file against the prompt rebuilt
here. The registered draws are rendered for the first time in ``prepare``. The
self-test uses draws of its own, and the size simulation only answers on file from EXP-0114 and EXP-0115.

The question: in EXP-0113's universe, where what a source's listing is worth depends on its type and only the outcomes
of past cases show how, does Claude Opus 5.5 learn from 20 solved cases at inference time, and from how they ended;
does a note it writes itself carry the lesson to a fresh call; does the ledger of each answer name the lesson the
answer used; and does the note keep most of what the cases teach, but not all? On items, stories and a direction of
the lesson that nothing was developed on.

Universe (EXP-0113): every source is listed with two rates and is of one of two types, zelk or morv. Over all cases a
source says yes as often as its listing implies; its two real rates are the listed distance apart times its type's
number, which no item states: zelk 2 and morv 0 in ``O2``, the other way round in ``O2r``. Every past case has one
source of each type, so a case without its outcome cannot tell the types apart.

Three strata of 54 items, one per cell of size (4, 5 or 6 sources) and replicate (18), and each item with a pool of
20 past cases of its own, from its stratum's universe and told in its stratum's stories:

  seeds     O2, new draws, the four development stories
  finance   O2, new draws, the two finance stories (corporate, and macro as EXP-0110 corrected it)
  reversed  O2r, new draws, the development stories

Arms, one sample an item, ``--effort medium``, every item asked for EXP-0114's ledger, which names a number for each type:

  D   nothing                               S   the universe stated
  E   the item's 20 past cases              X   the same cases with every outcome turned
  G   the model's note on E's cases         GX  its note on X's cases

The write stage asks every pool, true and turned, for notes (EXP-0115's plain request, "study"): 324 calls. The items
stage then asks every item in the six arms, an item's arms next to one another and the strata in turn, so that nothing
that changes over the days of the run can pass for a difference between arms or strata: 972 calls. 1,296 in all. The
run takes the calls in the order of the plan (the dispatcher lists them by id, which would put the strata one after
another). A
reply without its canary, or with a tool used, is asked again up to three times; after four such replies an item
counts as unreadable and a note as empty, and it is not asked again. A reply served by any other model is set aside
unread, stops the run and is asked again by the next one. A stage goes past its form check only if the check stands:
the write stage's if all 12 notes have both lines; the items stage's if at least 17 of its 18 replies give a probability
that can be read and at least 11 of the 12 under D, S, E and G give the ledger in full. The ledgers under X and GX are
read for no criterion, and after turned outcomes may name a number below zero, which the reader does not take.

Hypotheses. The measure is the absolute log-odds error against the reference, as paired differences between arms on
the same items. Every item has a pool and notes of its own, so the item is the unit: p-values are two-sided, from
100,000 drawn sign changes (seed 0); intervals are 95%, from Student's t.

  H3.5  E less D and E less X below zero, in every stratum
  H3.6  G less D and G less GX below zero, in every stratum
        (Holm's correction covers the four contrasts of H3.5 and H3.6 within a stratum)
  H3.7  in every stratum: under E and under G, at least 41 of the 54 ledgers are sound and name the stratum's
        informative type (zelk; morv when reversed) with a larger number than the void one. Sound: the answer is
        what the numbers it names give, and what its ledger gives. A past case without its outcome cannot tell the
        types apart, and with no case the model names no number (EXP-0114): an order named the right way round in all
        three strata can only have come from how the cases ended.
  H3.8  once, over the 162 items: G less E above zero, and G less the mean of D and E below zero (the note keeps more
        than half of what the cases teach, and not all of it); each stratum's own difference reported beside it

An answer that cannot be read scores 0.5 and is counted. Nothing is scored before every call has its reply, and the
score is made once.

    conda run --no-capture-output -n nlab python research/experiments/exp0116_s3_experiment03_outcomes.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0116_s3_experiment03_outcomes.py size
    (after the freeze and the push of the registration)
    conda run --no-capture-output -n nlab python research/experiments/exp0116_s3_experiment03_outcomes.py prepare --stage write --registration COMMIT
    conda run --no-capture-output -n nlab python research/experiments/exp0116_s3_experiment03_outcomes.py run --stage write --check ; formcheck --stage write ; run --stage write
    (then the same for --stage items, whose prepare takes the registration from the write stage)
    conda run --no-capture-output -n nlab python research/experiments/exp0116_s3_experiment03_outcomes.py score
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
import exp0115_s3a_loop_outcomes as m15  # noqa: E402  (the request for notes and their reading, the evidence of a pool)

m11, p14 = m15.m11, m15.p14
o2, x, e88, e83, e23, sc, env, ren = p14.o2, p14.x, p14.e88, p14.e83, p14.e23, p14.sc, p14.env, p14.ren
DEV_STORY = o2.domain_of                           # EXP-0113's development story of an item or case by id, kept while `experience` swaps it
VERSION = "experiment03-outcomes-v0"
OUT = env.DRIVE / "s3" / "exp0116"
RUN = "exp0116_outcomes"
REPO = Path(__file__).resolve().parents[2]
STRATA = ("seeds", "finance", "reversed")
FAMILY = {"seeds": "O2", "finance": "O2", "reversed": "O2r"}
DRAWS = {"items": {"seeds": 20261601, "finance": 20261602, "reversed": 20261603},
         "pools": {"seeds": 20261611, "finance": 20261612, "reversed": 20261613}}
TEST_DRAWS = {"items": {"seeds": 20269931, "finance": 20269932, "reversed": 20269933},       # the self-test's, never registered
              "pools": {"seeds": 20269941, "finance": 20269942, "reversed": 20269943}}
ACTIVE = DRAWS
REPS = 18
N_ITEMS = 54                                       # a stratum's items, and its pools: pool j is item j's own
POOL_SIZE = 20
HOWS = ("true", "turned")
CASES = {"E": "true", "X": "turned"}
NOTED = {"G": "true", "GX": "turned"}
ASKED = ("D", "S", "E", "X", "G", "GX")
STAGES = ("write", "items")
CHECK_MIN = {"write": 12, "items": 17}             # of 12 notes with both lines; of 18 replies with a probability that can be read
CHECK_FULL = 11                                    # items: of the 12 replies under D, S, E and G, those that give the ledger in full
FULL_FORM = ("D", "S", "E", "G")                   # X and GX, after turned outcomes, may name a number below zero
MODEL, TRIES, AGENT = p14.MODEL, p14.TRIES, p14.AGENT
FROZEN = "- **Status:** frozen by the owner"        # how the first status line of the registration must begin; a draft's does not
HOLM_FAMILY = (("E", "D"), ("E", "X"), ("G", "D"), ("G", "GX"))
HYPOTHESES = {"H3.5": (("E", "D"), ("E", "X")), "H3.6": (("G", "D"), ("G", "GX"))}
MID = "mean of D and E"
CONTRASTS = (*HOLM_FAMILY, ("G", "E"), ("G", MID), ("S", "D"), ("X", "D"), ("GX", "D"), ("E", "code"), ("X", "code on turned"), ("G", "code"))
ACCOUNTS_MIN = 41                                  # of 54, three in four: H3.7 under E and under G
ALPHA = 0.05
T95 = {11: 2.2010, 35: 2.0301, 53: 2.0057, 161: 1.9748}   # two-sided 95% points of Student's t: 54 and 162 units; 12 and 36 for EXP-0110's check
FLIPS = 100_000                                    # sign changes drawn (seed 0) where not all can be listed
CHUNK = 10_000
NUMBER = {s: dict(zip(o2.KINDS, o2.UNIVERSE[FAMILY[s]])) for s in STRATA}
INFORMATIVE = {s: max(NUMBER[s], key=NUMBER[s].get) for s in STRATA}
VOID = {s: min(NUMBER[s], key=NUMBER[s].get) for s in STRATA}
MACRO = {"setting": "The statistics office of {place} publishes each month's {unit} index a month later.",
         "event": "this month's {unit} index of {place} comes in above its threshold"}     # EXP-0110's correction, word for word
ren.DOMAINS["macro"].update(MACRO)
TEXTS = {"ask": m15.ASK["study"], "notes_head": m15.NOTES_HEAD, "ledger": p14.LEDGER, "macro": MACRO}
EMPTY = {"text": "", "has_line": False, "claim": None, "words": 0, "gives_counts": False}
assert e88.EFFORT == "medium" and TRIES == m11.TRIES == 4 and MODEL == m11.MODEL == "claude-opus-5-5"
dist, root_of, tries_before, reply_of, set_aside = m11.dist, m11.root_of, m11.tries_before, m11.reply_of, m11.set_aside


# ---------------------------------------------------------------- items, pools, texts

@functools.lru_cache(maxsize=None)
def _items(stratum: str, draw: int) -> tuple:
    return tuple(o2.draw_set("holdout", draw, REPS, FAMILY[stratum]))


def items(stratum: str) -> tuple:
    return _items(stratum, ACTIVE["items"][stratum])


def story(thing: dict, stratum: str) -> str:
    """The cover story of an item or a past case: in the finance stratum one of the two finance stories, by id."""
    if stratum == "finance":
        return ren.HELD_OUT_DOMAINS[int(env.rng_for("exp0116", "story", thing["id"]).integers(len(ren.HELD_OUT_DOMAINS)))]
    return DEV_STORY(thing)


@functools.lru_cache(maxsize=None)
def _pool(stratum: str, draw: int, j: int, how: str) -> tuple:
    return tuple(o2.control(o2.draw_pool("holdout", draw, j, POOL_SIZE, FAMILY[stratum]), how))


def pool_of(stratum: str, j: int, how: str) -> list[dict]:
    """Item j's own 20 past cases, with how they ended ("true") or with every outcome turned ("turned")."""
    return list(_pool(stratum, ACTIVE["pools"][stratum], j, how))


def experience(stratum: str, j: int, how: str) -> str:
    """EXP-0113's experience text, each past case told in its stratum's stories."""
    keep = o2.domain_of
    o2.domain_of = lambda ep: story(ep, stratum)
    try:
        return o2.render_experience(pool_of(stratum, j, how), split="holdout")
    finally:
        o2.domain_of = keep


def item_text(it: dict, stratum: str, form: str) -> str:
    """EXP-0114's prompt: the item in words, then the ledger asked for."""
    return o2.render(p14.blind(it), form, domain=story(it, stratum), split="holdout") + p14.LEDGER


def order() -> list[tuple[str, int]]:
    """The order of the run: item j of each stratum in turn, then item j + 1."""
    return [(s, j) for j in range(N_ITEMS) for s in STRATA]


def write_plan() -> list[dict]:
    return [{"id": f"w.{s}.p{j:02d}.{how}", "agent": AGENT, "stratum": s, "pool": j, "how": how, "prompt": experience(s, j, how) + m15.ASK["study"]}
            for s, j in order() for how in HOWS]


def items_plan(notes: dict[tuple, str]) -> list[dict]:
    """Every item in the six arms. An item's arms are asked one after another."""
    out = []
    for s, j in order():
        it = items(s)[j]
        body = item_text(it, s, "unstated")
        prompts = {"D": body, "S": item_text(it, s, "stated"),
                   **{arm: experience(s, j, how) + "\n\n" + body for arm, how in CASES.items()},
                   **{arm: m15.NOTES_HEAD.format(notes=notes[(s, j, how)]) + body for arm, how in NOTED.items()}}
        out += [{"id": f"{it['id']}.{arm}", "agent": AGENT, "stratum": s, "pool": j, "arm": arm, "item": it, "prompt": prompts[arm]} for arm in ASKED]
    return out


def check_ids(stage: str, plan: list[dict]) -> list[str]:
    """Write: the first two pools of each stratum, true and turned. Items: the first item of each stratum in every arm."""
    if stage == "write":
        return sorted(c["id"] for c in plan if c["pool"] < 2)
    first: dict = {}
    for c in plan:
        first.setdefault((c["stratum"], c["arm"]), c["id"])
    return sorted(first.values())


def stage_of(call_id: str) -> str:
    return "write" if call_id.startswith("w.") else "items"


def in_plan_order(calls: list[dict], plan_ids: list[str]) -> list[dict]:
    """The calls in the order of their stage's plan, a retry in its call's place. The dispatcher lists calls by id, and ids begin
    with the draw, so by id the strata would run one after another."""
    rank = {cid: i for i, cid in enumerate(plan_ids)}
    stray = [c["id"] for c in calls if root_of(c["id"]) not in rank]
    if stray:
        sys.exit(f"{stray[0]} is not in the plan of its stage; nothing goes on until this is explained in the registry")
    return sorted(calls, key=lambda c: (rank[root_of(c["id"])], c["id"]))


# ---------------------------------------------------------------- the replies of record

def take_in(d: Path) -> dict[str, dict]:
    """EXP-0111's: every reply in the inbox into the record, a reply of another model set aside first, rare line breaks written as plain ones."""
    done = {r["id"] for r in e23.records(d)}
    for path in sorted((d / "inbox").glob("*.txt")):
        if path.stem not in done and not set_aside(d, path.stem):
            reply = path.read_text(encoding="utf-8")
            if m11.BREAKS.search(reply):
                path.write_text(m11.BREAKS.sub("\n", reply), encoding="utf-8")
    e23.ingest(argparse.Namespace(run=RUN))
    return {r["id"]: r for r in e23.records(d)}


def asked_as_planned(plan: list[dict]) -> None:
    """Every call of the stage on file has exactly the prompt rebuilt here, and the stage holds these calls and no other."""
    want, stage, seen = {c["id"]: c["prompt"] for c in plan}, stage_of(plan[0]["id"]), set()
    for c in e23.calls(e23.run_dir(RUN)):
        if stage_of(c["id"]) == stage:
            base = root_of(c["id"])
            if base not in want or c["prompt"] != want[base] + e23.CANARY.format(code=c["canary"]):
                sys.exit(f"{c['id']} on file is not the call this script plans; nothing goes on until this is explained in the registry")
            seen.add(base)
    if set(want) - seen:
        sys.exit(f"{len(set(want) - seen)} planned calls of the {stage} stage are not on file")


def collect_notes() -> dict[tuple, dict]:
    """(stratum, pool, how) -> the reading of that write reply (EXP-0115's reader); empty after four failed replies."""
    recs, out = take_in(e23.run_dir(RUN)), {}
    for c in write_plan():
        settled, r = reply_of(recs, c["id"])
        if not settled:
            sys.exit(f"{c['id']} has no valid reply yet; finish the write stage first")
        out[(c["stratum"], c["pool"], c["how"])] = {"id": c["id"], "record_id": r["id"] if r else None, **(m15.read_note(r["reply"]) if r else EMPTY)}
    return out


def note_texts(notes: dict[tuple, dict]) -> dict[tuple, str]:
    return {k: v["text"] for k, v in notes.items()}


# ---------------------------------------------------------------- prepare, run, form check

def sources() -> list[Path]:
    """What the run depends on in this repository: this script, every module of it that is loaded, and the model's definition."""
    loaded = {Path(f).resolve() for f in (getattr(mod, "__file__", None) for mod in list(sys.modules.values())) if f}
    return sorted({Path(__file__).resolve(), REPO / ".claude" / "agents" / f"{AGENT}.md", *(f for f in loaded if REPO in f.parents)})


def frozen_in(section: str) -> bool:
    """Whether the first status line of the section's PRE-REGISTRATION block is the owner's freeze. The words anywhere else do not count."""
    block = section.split("### PRE-REGISTRATION", 1)[1] if "### PRE-REGISTRATION" in section else ""
    return next((ln for ln in block.splitlines() if ln.startswith("- **Status:**")), "").startswith(FROZEN)


def given_sha(section: str) -> str:
    """The first 16 hex digits of this script's SHA-256 as the entry gives them; empty if it gives none."""
    tail = section.split(f"Script `{Path(__file__).name}`, SHA-256 ", 1)
    return tail[1][:16] if len(tail) == 2 and re.fullmatch(r"[0-9a-f]{16}", tail[1][:16]) else ""


def registered(commit: str) -> str:
    """The registration commit: on origin/main, holding EXP-0116's frozen entry and every source of the run as it stands on disk."""
    def git(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True)

    full = git("rev-parse", "--verify", f"{commit}^{{commit}}")
    if full.returncode:
        sys.exit(f"no commit {commit}")
    sha = full.stdout.decode().strip()
    git("fetch", "-q", "origin", "main")
    if git("merge-base", "--is-ancestor", sha, "origin/main").returncode:
        sys.exit(f"{sha[:9]} is not on origin/main: the registration must be pushed first")
    entry = git("show", f"{sha}:research/registry/experiment_registry.md").stdout.decode("utf-8", "replace")
    section = (entry.split("\n## EXP-0116 — ", 1) + [""])[1].split("\n## ", 1)[0]
    if not frozen_in(section):
        sys.exit(f"{sha[:9]} holds no PRE-REGISTRATION section of EXP-0116 that the owner has frozen (AGENTS.md rule 4)")
    given = given_sha(section)
    if not given or not hashlib.sha256(Path(__file__).read_bytes()).hexdigest().startswith(given):
        sys.exit(f"{sha[:9]}'s entry does not give this script's SHA-256: a change after the freeze is written into the entry first")
    for f in sources():
        held = git("show", f"{sha}:{f.relative_to(REPO)}")
        if held.returncode or held.stdout != f.read_bytes():
            sys.exit(f"{f.relative_to(REPO)} is not as registered in {sha[:9]}")
    return sha


def stage_plan(stage: str) -> list[dict]:
    if stage == "write":
        return write_plan()
    notes = collect_notes()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "notes.json").write_text(json.dumps({"|".join(map(str, k)): v for k, v in notes.items()}, indent=1, ensure_ascii=False), encoding="utf-8")
    return items_plan(note_texts(notes))


def prepared(stage: str) -> dict:
    path = OUT / f"prepared_{stage}.json"
    if not path.exists():
        sys.exit(f"the {stage} stage is not prepared")
    return json.loads(path.read_text(encoding="utf-8"))


def emit_stage(stage: str, registration: str) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    plan = stage_plan(stage)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan]
    path = OUT / f"calls_{stage}.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0116", "version": VERSION, "stage": stage, "registration": registration, "draws": ACTIVE, "calls": len(calls),
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in calls])), "form_check": check_ids(stage, plan),
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "sha256_texts": hashlib.sha256(json.dumps(TEXTS, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / f"prepared_{stage}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    asked_as_planned(plan)
    return record


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    if (a.registration is None) == (a.stage == "write"):
        sys.exit("--registration goes with the write stage; the items stage takes it from there")
    sha = registered(a.registration or prepared("write")["registration"])
    if (OUT / "prepared_write.json").exists() and prepared("write")["registration"] != sha:
        sys.exit(f"this run stands on the registration {prepared('write')['registration'][:9]}; it cannot be moved to another")
    record = emit_stage(a.stage, sha)
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {a.stage}: {record['calls']} calls, {len(record['form_check'])} in the form check")


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop on EXP-0088's call, limited to one stage. Every start is logged with the version of the CLI."""
    env.need_drive()
    d = e23.run_dir(RUN)
    registered(prepared("write")["registration"])
    only = set(prepared(a.stage)["form_check"]) if a.check else None
    take_in(d)                                         # replies without a canary are emitted again here
    if only is None and not form(a.stage)["stands"]:
        sys.exit(f"the form check of the {a.stage} stage is not complete or does not stand; no further call is made")
    plan_ids = [json.loads(ln)["id"] for ln in (OUT / f"calls_{a.stage}.jsonl").read_text(encoding="utf-8").splitlines()]
    todo = [c for c in in_plan_order([c for c in e23.calls(d) if stage_of(c["id"]) == a.stage], plan_ids)
            if tries_before(c["id"]) < TRIES and not (d / "inbox" / f"{c['id']}.txt").exists() and (only is None or root_of(c["id"]) in only)][: a.n]
    version = subprocess.run([str(e83.e27.e25.CLAUDE), "--version"], capture_output=True, text=True).stdout.strip()
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "stage": a.stage, "check": a.check,
                             "to_make": len(todo), "cli": version}) + "\n")
    print(f"[run] {a.stage}: {len(todo)} calls to make, {version}", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = e88.one(d, c)
        other = set_aside(d, c["id"]) if " ok " in msg else None
        if other or ("error" in msg and e83.LIMIT.search(msg)):
            stop.set()
        return other or msg

    done = errors = 0
    with cf.ThreadPoolExecutor(e83.WORKERS) as ex:
        for i, msg in enumerate(ex.map(guarded, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    take_in(d)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit or another model's reply, run again later" if stop.is_set() else ""))


def form_of(stage: str, want: list[str], latest: dict[str, tuple[str, int]]) -> dict:
    """The form check on the latest reply to each of its calls (call id -> the reply and how many replies there were), read for
    its form alone. Write: both lines of the notes. Items: a probability that can be read, and under D, S, E and G the ledger in
    full; the ledgers under X and GX are read for no criterion, and after turned outcomes may name a number below zero."""
    by_id = {it["id"]: it for s in STRATA for it in items(s)} if stage == "items" else {}
    lines, seen, good, full = [], 0, 0, 0
    for cid in want:
        if cid not in latest:
            continue
        reply, n = latest[cid]
        seen += 1
        if stage == "write":
            nt = m15.read_note(reply)
            ok, info = nt["has_line"] and nt["claim"] is not None, f"{nt['words']} words, NOTES line {nt['has_line']}, TYPES line {nt['claim'] is not None}"
        else:
            base, arm = cid.rsplit(".", 1)
            row = read(reply, by_id[base], arm)
            ok = row["f_self"] is not None
            full += arm in FULL_FORM and row["parsed"]
            info = ("a probability" if ok else "no probability") + ("; the ledger in full" if row["parsed"] else f"; {row['why']}")
        good += ok
        lines.append(f"{'ok ' if ok else 'NO '} {cid}  {info}" + (f"  (reply {n})" if n > 1 else ""))
    stands = seen == len(want) and good >= CHECK_MIN[stage] and (stage == "write" or full >= CHECK_FULL)
    return {"lines": lines, "good": good, "full": full, "seen": seen, "want": len(want), "stands": stands}


def form(stage: str) -> dict:
    """The form check of a stage, on the replies on file."""
    d, want = e23.run_dir(RUN), prepared(stage)["form_check"]
    latest = {}
    for cid in want:
        tries = [path for k in range(TRIES) if (path := d / "inbox" / f"{cid}{'.r1' * k}.txt").exists()]
        if tries:
            latest[cid] = (tries[-1].read_text(encoding="utf-8"), len(tries))
    return form_of(stage, want, latest)


def formcheck(a: argparse.Namespace) -> None:
    """Whether the form-check replies have their form. No probability, no score and no note is shown."""
    env.need_drive()
    f = form(a.stage)
    print("\n".join(f["lines"]))
    print(f"[formcheck] {a.stage}: {f['good']} of {f['seen']} in form ({f['want']} in the check; stands if at least {CHECK_MIN[a.stage]} are"
          + (f", and if at least {CHECK_FULL} of the 12 under {', '.join(FULL_FORM)} give the ledger in full: {f['full']} do)" if a.stage == "items" else ")"))


# ---------------------------------------------------------------- reading

def read(reply: str | None, it: dict, arm: str) -> dict:
    """EXP-0114's reading of a reply (its arm ul; sl for S), with its reference reader set to the item's own universe."""
    keep = p14.FIXED["reference"]
    p14.FIXED["reference"] = o2.UNIVERSE[it["world"]["family"]]
    try:
        return p14.read(reply, it, "sl" if arm == "S" else "ul")
    finally:
        p14.FIXED["reference"] = keep


def numeric(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def order_named(rd: dict, s: str) -> tuple[bool, bool]:
    """Whether a ledger names the stratum's informative type with a larger number than its void one; and whether it does and is sound."""
    named = rd.get("named") or {}
    inf, void = named.get(INFORMATIVE[s]), named.get(VOID[s])
    names = bool(numeric(inf) and numeric(void) and inf > void)
    return names, names and rd.get("class") == "sound"


def evidence(pool: list[dict], s: str) -> dict:
    """What a pool says about the types on E-code's grid: EXP-0115's log Bayes factor that their numbers differ, and the probability
    that the stratum's informative type has the larger number."""
    ll = o2.pool_evidence(pool)
    w = np.exp(ll - ll.max())
    w /= w.sum()
    zi, mi = np.meshgrid(np.arange(len(o2.G)), np.arange(len(o2.G)), indexing="ij")       # ll is indexed [zelk's number, morv's]
    above = {"zelk": float(w[zi > mi].sum()), "morv": float(w[mi > zi].sum())}
    return {"log_bf": m15.evidence(pool)["log_bf"], "p_informative_above_void": above[INFORMATIVE[s]]}


def rows_of(reply_to) -> dict[str, list[dict]]:
    """Every item of every stratum read in its six arms. ``reply_to`` gives the reply of record of a call id, or None."""
    rows: dict[str, list[dict]] = {s: [] for s in STRATA}
    for s in STRATA:
        for j, it in enumerate(items(s)):
            pools = {how: pool_of(s, j, how) for how in HOWS}
            row = {"item": it["id"], "pool": j, "k": it["cell"]["k"], "reference": it["posterior"], "face": it["rules"]["face"],
                   "code": {how: o2.ecode(it["world"], o2.pool_evidence(pools[how])) for how in HOWS},
                   "evidence": {how: evidence(pools[how], s) for how in HOWS}, "p": {}, "read": {}}
            for arm in ASKED:
                rd = read(reply_to(f"{it['id']}.{arm}"), it, arm)
                names, accounts = order_named(rd, s)
                row["p"][arm] = rd["p"]
                row["read"][arm] = {**{k: rd.get(k) for k in ("parsed", "why", "f_self", "class", "target", "named", "self_code")},
                                    "names": names, "accounts": accounts}
            rows[s].append(row)
    return rows


# ---------------------------------------------------------------- statistics

def by_pool(d, pools) -> dict:
    """EXP-0110's test: the mean of paired differences with the pool as the unit. p: two-sided, from changing the signs of whole pools,
    every way when there are at most 16 pools and FLIPS drawn ones otherwise (seed 0, in chunks). Interval: 95%, from the pool-robust
    standard error and Student's t. With one item a pool, as here, the pool is the item."""
    d = np.asarray(d, dtype=float)
    ids, inv = np.unique(np.array([str(p) for p in pools]), return_inverse=True)
    k, n = len(ids), len(d)
    sums, counts = np.bincount(inv, weights=d, minlength=k), np.bincount(inv, minlength=k)
    half = T95[k - 1] * float(np.sqrt(k / (k - 1) * np.sum((sums - d.mean() * counts) ** 2))) / n
    target = abs(sums.sum()) - 1e-9
    if k <= 16:
        signs = 1.0 - 2.0 * ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1)
        p = int(np.sum(np.abs(signs @ sums) >= target)) / len(signs)
    else:
        rng, hits = np.random.default_rng(0), 0
        for _ in range(FLIPS // CHUNK):
            hits += int(np.sum(np.abs(rng.choice([-1.0, 1.0], size=(CHUNK, k)) @ sums) >= target))
        p = (hits + 1) / (FLIPS + 1)
    return {"mean": round(float(d.mean()), 4), "low": round(float(d.mean()) - half, 4), "high": round(float(d.mean()) + half, 4),
            "p": round(p, 5), "n": n, "pools": k}


def holm(ps: dict) -> dict:
    """Holm's step-down over named p-values: which are rejected at ALPHA."""
    out, stopped = {}, False
    for k, (name, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
        stopped = stopped or p > ALPHA / (len(ps) - k)
        out[name] = not stopped
    return out


def met(test: dict, sign: int) -> bool:
    """A part of a hypothesis tested alone: p at most ALPHA, and the mean on the registered side of zero."""
    return bool(test["p"] <= ALPHA and sign * test["mean"] > 0)


def name_of(pair: tuple) -> str:
    return f"{pair[0]} less {pair[1]}"


def errors(row: dict) -> dict[str, float]:
    q = row["reference"]
    e = {arm: float(dist(p, q)) for arm, p in row["p"].items()}
    e[MID] = (e["D"] + e["E"]) / 2
    e["code"], e["code on turned"] = float(dist(row["code"]["true"], q)), float(dist(row["code"]["turned"], q))
    return e


def contrasts_of(rows: list[dict], pools: list) -> dict:
    errs = [errors(r) for r in rows]
    return {name_of(pr): by_pool([e[pr[0]] - e[pr[1]] for e in errs], pools) for pr in CONTRASTS}


def arms_of(rows: list[dict]) -> dict:
    """For each arm: its error, the share of the face reader's loss it removes, how far it moves the answers from D's, and its ledgers."""
    q = np.array([r["reference"] for r in rows])
    base = float(np.mean((np.array([r["face"] for r in rows]) - q) ** 2))
    share = lambda ps: round(1 - float(np.mean((np.asarray(ps, float) - q) ** 2)) / base, 3)  # noqa: E731
    D = np.array([r["p"]["D"] for r in rows])
    out = {}
    for arm in ASKED:
        ps, rd = np.array([r["p"][arm] for r in rows]), [r["read"][arm] for r in rows]
        named = {k: [v["named"][k] for v in rd if isinstance(v["named"], dict) and numeric(v["named"].get(k))] for k in o2.KINDS}
        out[arm] = {"mean_abs_logodds_error": round(float(np.mean(dist(ps, q))), 4), "share_of_the_face_readers_loss_removed": share(ps),
                    "within_0.02": int(np.sum(dist(ps, q) <= x.TOL)), "mean_abs_move_from_D": round(float(np.mean(dist(ps, D))), 4),
                    "unreadable_scored_0.5": sum(v["f_self"] is None for v in rd), "ledgers_parsed": sum(bool(v["parsed"]) for v in rd),
                    "sound": sum(v["class"] == "sound" for v in rd), "classes": dict(Counter(str(v["class"]) for v in rd)),
                    "name_the_informative_type_above_the_void": sum(v["names"] for v in rd), "and_are_sound": sum(v["accounts"] for v in rd),
                    "median_number_named": {k: (round(float(np.median(v)), 3) if v else None) for k, v in named.items()},
                    "NONE_named": {k: sum(isinstance(v["named"], dict) and v["named"].get(k) == "NONE" for v in rd) for k in o2.KINDS}}
    for how in HOWS:
        out[f"code on the cases, {how}"] = {"mean_abs_logodds_error": round(float(np.mean(dist([r["code"][how] for r in rows], q))), 4),
                                            "share_of_the_face_readers_loss_removed": share([r["code"][how] for r in rows])}
    out["face"] = {"mean_abs_logodds_error": round(float(np.mean(dist([r["face"] for r in rows], q))), 4)}
    return out


def notes_of(notes: dict[tuple, dict], s: str) -> dict:
    out = {}
    for how in HOWS:
        ns = [notes[(s, j, how)] for j in range(N_ITEMS)]
        out[how] = {"types_line": dict(Counter(str(n["claim"]) for n in ns)), "name_the_informative_type": sum(n["claim"] == INFORMATIVE[s].upper() for n in ns),
                    "without_a_notes_line": sum(not n["has_line"] for n in ns), "empty": sum(not n["text"] for n in ns),
                    "mean_words": round(float(np.mean([n["words"] for n in ns])), 1), "give_counts": sum(bool(n["gives_counts"]) for n in ns)}
    return out


def analyse(rows: dict[str, list[dict]], notes: dict[tuple, dict]) -> dict:
    """The verdicts and everything reported beside them, from the items read in their arms and the notes. No input or output here."""
    out: dict = {"strata": {}}
    for s in STRATA:
        rs = rows[s]
        con = contrasts_of(rs, [r["pool"] for r in rs])
        rejected = holm({name_of(pr): con[name_of(pr)]["p"] for pr in HOLM_FAMILY})
        ok = {name_of(pr): rejected[name_of(pr)] and con[name_of(pr)]["mean"] < 0 for pr in HOLM_FAMILY}
        supported = {h: all(ok[name_of(pr)] for pr in prs) for h, prs in HYPOTHESES.items()}
        arms = arms_of(rs)
        inf, void = INFORMATIVE[s], VOID[s]
        parts = {f"under {arm}, at least {ACCOUNTS_MIN} sound ledgers name {inf} above {void}": arms[arm]["and_are_sound"] >= ACCOUNTS_MIN for arm in ("E", "G")}
        supported["H3.7"] = all(parts.values())
        ev = {how: [r["evidence"][how] for r in rs] for how in HOWS}
        out["strata"][s] = {"items": len(rs), "informative_type": inf, "arms": arms, "contrasts": con, "holm_rejected": rejected,
                            "H3.7_parts": parts, "notes": notes_of(notes, s), "supported": supported,
                            "pools": {how: {"median_log_bayes_factor": round(float(np.median([v["log_bf"] for v in ev[how]])), 2),
                                            "informative_above_void_with_probability_0.9_or_more": sum(v["p_informative_above_void"] >= 0.9 for v in ev[how])}
                                      for how in HOWS}}
    every = [r for s in STRATA for r in rows[s]]
    pooled = contrasts_of(every, [(s, r["pool"]) for s in STRATA for r in rows[s]])
    out["pooled"] = {"arms": arms_of(every), "contrasts": pooled}
    parts = {"G less E above zero": met(pooled["G less E"], +1), f"G less the {MID} below zero": met(pooled[f"G less {MID}"], -1)}
    out["H3.8"] = {"G less E": pooled["G less E"], f"G less the {MID}": pooled[f"G less {MID}"],
                   "by_stratum": {s: {k: out["strata"][s]["contrasts"][k] for k in ("G less E", f"G less {MID}")} for s in STRATA},
                   "parts": parts, "supported": all(parts.values())}
    out["verdicts"] = {**{f"{h} in {s}": out["strata"][s]["supported"][h] for h in ("H3.5", "H3.6", "H3.7") for s in STRATA}, "H3.8": out["H3.8"]["supported"]}
    return out


# ---------------------------------------------------------------- scoring, once

def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    if (OUT / "score.json").exists():
        sys.exit(f"scored already: {OUT / 'score.json'}")
    registration = registered(prepared("write")["registration"])
    notes = collect_notes()
    asked_as_planned(write_plan())
    plan = items_plan(note_texts(notes))
    asked_as_planned(plan)
    recs = {r["id"]: r for r in e23.records(d)}
    record: dict[str, dict | None] = {}
    for c in plan:
        settled, r = reply_of(recs, c["id"])
        if not settled:
            sys.exit(f"{c['id']} has no valid reply yet; finish the items stage first")
        record[c["id"]] = r
    rows = rows_of(lambda cid: record[cid]["reply"] if record[cid] else None)
    out = {"experiment": "EXP-0116", "version": VERSION, "registration": registration, "draws": ACTIVE, **analyse(rows, notes)}
    use = {arm: [e83.cli_usage(d, record[c["id"]]["id"] if record[c["id"]] else c["id"]) for c in plan if c["arm"] == arm] for arm in ASKED}
    use["write"] = [e83.cli_usage(d, v["record_id"] or v["id"]) for v in notes.values()]
    total = lambda us: int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in us))  # noqa: E731
    out["transport"] = {"canary_failures": sum(not r["canary_ok"] for r in recs.values()), "calls_without_a_valid_reply": sum(r is None for r in record.values()),
                        "notes_lost": sum(v["record_id"] is None for v in notes.values()),
                        "served_by": dict(Counter("+".join(u["models"]) for us in use.values() for u in us)),
                        "tokens": {**{k: total(us) for k, us in use.items()}, "all": sum(total(us) for us in use.values())},
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for us in use.values() for u in us)), 2),
                        "cli": sorted({json.loads(line)["cli"] for line in (OUT / "runs.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()})}
    out["spent"] = "the reversed universe O2r, held out until this run; the finance stories were spent by EXP-0110; families F5 to F7 stay held out"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "items.jsonl").write_text("".join(json.dumps({"stratum": s, **r}, sort_keys=True, default=str) + "\n" for s in STRATA for r in rows[s]), encoding="utf-8")
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out["verdicts"], indent=1))
    print(f"[score] written to {OUT / 'score.json'}; one line an item in {OUT / 'items.jsonl'}; the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- the size of the test, from answers on file (no model call)

def size(a: argparse.Namespace) -> None:
    """How likely each hypothesis is to be supported, from EXP-0115's answers (20 cases in the context; a note after a plain read; a
    note after turned outcomes) and EXP-0114's (no experience) on the same 54 development items. Here every item has a pool of its
    own, so an item's difference in the probes, which carries both its pool's share and its own, is what one unit here would carry.
    A stratum is 54 items drawn from those 54 with replacement, H3.8's 162. X and GX two ways: no worse than D, so that E less X and G
    less GX are drawn like E less D and G less D, from other items; and as bad as the probe's note after turned outcomes, on the same
    items.
    Effects are shrunk to 0.85 of the probe's (about what EXP-0110's held-out strata kept of its probes'), two thirds, a half and zero
    by moving each difference's mean. p-values come from 4,000 fixed sign changes.
    H3.7's counts are binomial, at the probe's rates and at lower ones; what the ledgers name under X and GX has no criterion."""
    env.need_drive()
    its = m15.items()
    prior = m15.on_file()
    q = np.array([it["posterior"] for it in its])
    idx = {it["id"]: j for j, it in enumerate(its)}
    probe = [json.loads(line) for line in (m15.OUT / "replies.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    p = {arm: np.full(len(its), np.nan) for arm in ("cases", "study", "swap")}
    for r in probe:
        if r["arm"] in p:
            p[r["arm"]][idx[r["item"]]] = r["p"]
    err = {arm: dist(v, q) for arm, v in p.items()}
    err["D"] = dist(np.array([prior[(it["id"], "ul")] for it in its]), q)
    diff = {"E less D": err["cases"] - err["D"], "G less D": err["study"] - err["D"], "G less E": err["study"] - err["cases"],
            f"G less {MID}": err["study"] - (err["D"] + err["cases"]) / 2}
    rates = {arm: sum(r["arm"] == arm and r["class"] == "sound" and numeric(r["named"].get("zelk")) and numeric(r["named"].get("morv"))
                      and r["named"]["zelk"] > r["named"]["morv"] for r in probe) for arm in ("cases", "study")}
    rates["swap names"] = sum(r["arm"] == "swap" and numeric(r["named"].get("zelk")) and numeric(r["named"].get("morv")) and r["named"]["zelk"] > r["named"]["morv"] for r in probe)
    rng, sims = np.random.default_rng(20261611), 3000
    signs = {k: np.random.default_rng(1).choice([-1.0, 1.0], size=(4000, k)) for k in (N_ITEMS, 3 * N_ITEMS)}

    def pvals(v: np.ndarray) -> np.ndarray:                  # v: units by simulations
        s = signs[v.shape[0]]
        return (np.sum(np.abs(s @ v) >= np.abs(v.sum(0)) - 1e-9, axis=0) + 1) / (len(s) + 1)

    def shrunk(name: str, f: float) -> np.ndarray:
        return diff[name] - (1 - f) * diff[name].mean()

    diff["E less X, X as the probe's note after turned outcomes"] = err["cases"] - err["swap"]
    diff["G less GX, GX as the probe's note after turned outcomes"] = err["study"] - err["swap"]
    out: dict = {"probe": {k: round(float(v.mean()), 3) for k, v in diff.items()}, "probe_counts_of_54": rates, "simulations": sims, "by_effect": {}}
    for f, as_probe in [(f, False) for f in (1.0, 0.85, 2 / 3, 0.5, 0.0)] + [(f, True) for f in (1.0, 0.85, 2 / 3, 0.5)]:
        i1, i2 = rng.integers(len(its), size=(2, N_ITEMS, sims))
        if as_probe:
            v = {"E less D": shrunk("E less D", f)[i1], "E less X": shrunk("E less X, X as the probe's note after turned outcomes", f)[i1],
                 "G less D": shrunk("G less D", f)[i1], "G less GX": shrunk("G less GX, GX as the probe's note after turned outcomes", f)[i1]}
        else:
            v = {"E less D": shrunk("E less D", f)[i1], "E less X": shrunk("E less D", f)[i2], "G less D": shrunk("G less D", f)[i1], "G less GX": shrunk("G less D", f)[i2]}
        ps = {k: pvals(m) for k, m in v.items()}
        order_ = np.argsort(np.stack([ps[k] for k in v]), axis=0)
        sorted_p = np.take_along_axis(np.stack([ps[k] for k in v]), order_, axis=0)
        alive = np.cumprod(sorted_p <= ALPHA / (4 - np.arange(4))[:, None], axis=0).astype(bool)
        rejected = np.zeros_like(alive)
        np.put_along_axis(rejected, order_, alive, axis=0)
        rej = dict(zip(v, rejected))
        ok = {k: rej[k] & (v[k].mean(0) < 0) for k in v}
        h35, h36 = ok["E less D"] & ok["E less X"], ok["G less D"] & ok["G less GX"]
        i3 = rng.integers(len(its), size=(3 * N_ITEMS, sims))
        ge, gm = shrunk("G less E", f)[i3], shrunk(f"G less {MID}", f)[i3]
        h38 = (pvals(ge) <= ALPHA) & (ge.mean(0) > 0) & (pvals(gm) <= ALPHA) & (gm.mean(0) < 0)
        triple = lambda h: float(np.mean(h.reshape(3, -1).all(0)))  # noqa: E731
        out["by_effect"][f"{f:.2f} of the probe's" + (", X and GX as the probe's turned note" if as_probe else ", X and GX no worse than D")] = {"H3.5 in a stratum": round(float(h35.mean()), 3), "H3.6 in a stratum": round(float(h36.mean()), 3),
                                                        "H3.5 in all three": round(triple(h35), 3), "H3.6 in all three": round(triple(h36), 3),
                                                        "H3.8": round(float(h38.mean()), 3)}
    for part, name in (("G less E only at zero", "G less E"), (f"G less the {MID} only at zero", f"G less {MID}")):
        i3 = rng.integers(len(its), size=(3 * N_ITEMS, sims))
        ge = shrunk("G less E", 0.0 if name == "G less E" else 1.0)[i3]
        gm = shrunk(f"G less {MID}", 0.0 if name != "G less E" else 1.0)[i3]
        out["by_effect"][f"H3.8 with {part}"] = round(float(np.mean((pvals(ge) <= ALPHA) & (ge.mean(0) > 0) & (pvals(gm) <= ALPHA) & (gm.mean(0) < 0))), 3)

    def at_least(n: int, r: float) -> float:
        return float(sum(math.comb(N_ITEMS, k) * r ** k * (1 - r) ** (N_ITEMS - k) for k in range(n, N_ITEMS + 1)))

    h37 = {}
    for label, re_, rg in (("the probe's rates", rates["cases"] / 54, rates["study"] / 54), ("0.85", 0.85, 0.85), ("0.80", 0.80, 0.80),
                           ("0.75", 0.75, 0.75), ("half: an order named at random", 0.5, 0.5)):
        one = at_least(ACCOUNTS_MIN, re_) * at_least(ACCOUNTS_MIN, rg)
        h37[f"sound and the right way round, {label}"] = {"in a stratum": round(one, 4), "in all three": round(one ** 3, 4)}
    out["H3.7"] = h37
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "size.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[size] written to {OUT / 'size.json'}")


# ---------------------------------------------------------------- self-test (no model, on draws of its own)

def mix(g: tuple, w: float) -> tuple:
    """Numbers moved a share 1 - w of the way back to face value: a lesson kept in part."""
    return tuple(float(w * v + (1 - w) * 1.0) for v in g)


def plant(scenario: str) -> dict[str, str | None]:
    """Replies written by code, for every call of the items stage. "learns": E names the numbers its pool shows (their posterior means
    on E-code's grid); X names the void type above the informative, as the probe's notes after turned outcomes did; G and GX keep four
    fifths of E's and X's; S names the universe; D names nothing and reads at face value. The other scenarios change that."""
    out: dict[str, str | None] = {}
    for s in STRATA:
        inf, void = o2.KINDS.index(INFORMATIVE[s]), o2.KINDS.index(VOID[s])
        wrong = [0.0, 0.0]
        wrong[void] = 0.6
        for j, it in enumerate(items(s)):
            learned = tuple(o2.fitted(o2.pool_evidence(pool_of(s, j, "true"))))
            g: dict = {"D": None, "S": o2.UNIVERSE[FAMILY[s]], "E": learned, "X": tuple(wrong), "G": mix(learned, 0.8), "GX": mix(tuple(wrong), 0.8)}
            if scenario == "nothing lost":
                g.update(G=learned, GX=tuple(wrong))
            if scenario == "one fixed lesson":
                g.update(E=(1.8, 0.1), X=(1.8, 0.1), G=(1.8, 0.1), GX=(1.8, 0.1))
            if scenario == "zelk, unless the outcomes are turned":     # no lesson from the outcomes, but cases that go against zelk read as D
                g.update(E=(1.8, 0.1), G=(1.8, 0.1), X=None, GX=None)
            if scenario == "nothing learned" or (scenario == "nothing learned when reversed" and s == "reversed"):
                g.update(E=None, X=None, G=None, GX=None)
            for arm, v in g.items():
                out[f"{it['id']}.{arm}"] = p14.write_reply(it, o2.FACE, ("NONE", "NONE")) if v is None else p14.write_reply(it, tuple(v))
    if scenario == "learns":
        first = items("seeds")[0]["id"]
        out[f"{first}.G"] = None                       # a call whose four replies all failed: scored 0.5 and counted
        out[f"{first}.X"] = "PROBABILITY: 0.5000"      # an answer with no ledger
    return out


def t_cover(df: int, c: float) -> float:
    """The probability that Student's t with df degrees of freedom lies within plus or minus c, by numerical integration."""
    t = np.linspace(-c, c, 400_001)
    f = np.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi) - (df + 1) / 2 * np.log1p(t * t / df))
    return float(np.sum((f[1:] + f[:-1]) / 2 * np.diff(t)))


def selftest(a: argparse.Namespace) -> None:
    global ACTIVE
    env.need_drive()
    ACTIVE = TEST_DRAWS
    its = {s: items(s) for s in STRATA}
    wp = write_plan()
    fake = {(s, j, how): f"The {'true' if how == 'true' else 'turned'} notes of {s} {j}." for s in STRATA for j in range(N_ITEMS) for how in HOWS}
    ip = items_plan(fake)
    by = {c["id"]: c["prompt"] for c in ip}
    gate = {f.name for f in sources()}                 # before EXP-0110's script is loaded below
    stories = {s: {story(it, s) for it in its[s]} | {story(ep, s) for j in range(N_ITEMS) for ep in pool_of(s, j, "true")} for s in STRATA}
    refs = sum(abs(o2.reference(it["world"]) - it["posterior"]) < 1e-12 and it["world"]["family"] == FAMILY[s] for s in STRATA for it in its[s])
    parses = states = 0
    for s in STRATA:
        for it in its[s]:
            for f in ("unstated", "stated"):
                back = o2.parse(o2.render(p14.blind(it), f, domain=story(it, s), split="holdout"), story(it, s))
                w = it["world"]
                parses += (back["kinds"], back["new"]) == (w["kinds"], w["new"]) and np.allclose(back["a"] + back["b"] + [back["prior"]], w["a"] + w["b"] + [w["prior"]], rtol=0, atol=1e-9)
                states += f == "stated" and back["universe"] == o2.UNIVERSE[FAMILY[s]]
    exp_ok = all([(c["kinds"], c["new"], c["outcome"]) for c in o2.parse_experience(experience(s, j, how), [story(ep, s) for ep in pool_of(s, j, how)])]
                 == [(ep["world"]["kinds"], ep["world"]["new"], ep["gold"]["outcome"]) for ep in pool_of(s, j, how)] for s in STRATA for j in range(N_ITEMS) for how in HOWS)
    turned_ok = all([ep["gold"]["outcome"] for ep in pool_of(s, j, "turned")] == [1 - ep["gold"]["outcome"] for ep in pool_of(s, j, "true")]
                    for s in STRATA for j in range(N_ITEMS))
    removed = {}
    for s in STRATA:
        q = np.array([it["posterior"] for it in its[s]])
        base = np.mean((np.array([it["rules"]["face"] for it in its[s]]) - q) ** 2)
        for how in HOWS:
            code = np.array([o2.ecode(it["world"], o2.pool_evidence(pool_of(s, j, how))) for j, it in enumerate(its[s])])
            removed[f"{s} {how}"] = round(float(1 - np.mean((code - q) ** 2) / base), 3)
    worlds = {s: [json.dumps(ep["world"], sort_keys=True) for j in range(N_ITEMS) for ep in pool_of(s, j, "true")] for s in STRATA}
    in_order = [(c["stratum"], c["pool"]) for c in ip]
    it_r = its["reversed"][0]
    read_r = read(p14.write_reply(it_r, o2.UNIVERSE["O2r"]), it_r, "S")
    it_s = its["seeds"][0]
    sound_r = read(p14.write_reply(it_r, (0.1, 1.8)), it_r, "E")
    one_off = [1.0 if j == 0 else 0.0 for j in range(54)]
    ps = {"a": 0.001, "b": 0.02, "c": 0.012, "d": 0.3}
    bad, ok_ = {"canary_ok": False}, {"canary_ok": True}
    finance_prompts = [c["prompt"] for c in wp + ip if c["stratum"] == "finance"]
    ip_ids, wp_ids = [c["id"] for c in ip], [c["id"] for c in wp]
    listed = sorted(ip, key=lambda c: c["id"])                         # the dispatcher's order
    retried = [c["id"] for c in in_plan_order([{"id": ip_ids[7] + ".r1"}, {"id": ip_ids[3]}, {"id": ip_ids[7]}], ip_ids)]
    want_i, want_w = check_ids("items", ip), check_ids("write", wp)
    first = {c["id"]: c for c in ip if c["id"] in want_i}

    def in_form(cid: str) -> str:
        c = first[cid]
        g, named = (o2.FACE, ("NONE", "NONE")) if c["arm"] == "D" else (o2.UNIVERSE[FAMILY[c["stratum"]]], None)
        text = p14.write_reply(c["item"], g, named)
        return re.sub(r"^NUMBER ZELK: .*$", "NUMBER ZELK: -1.6", text, flags=re.M) if c["arm"] == "X" else text

    good_i = {cid: (in_form(cid), 1) for cid in want_i}

    def likelier(it: dict) -> bool:
        """Whether an item's own reports, with no case, are likelier under its universe than with the two types' numbers exchanged."""
        w, g = it["world"], o2.UNIVERSE[it["world"]["family"]]

        def lik(nums: tuple) -> float:
            ll = [math.log(1 - w["prior"]), math.log(w["prior"])]
            for c, a_, b_, s_ in zip(w["kinds"], w["a"], w["b"], w["new"]):
                p1, p0 = o2.real(w["prior"], a_, b_, nums[c])
                ll[1] += math.log(p1 if s_ else 1 - p1)
                ll[0] += math.log(p0 if s_ else 1 - p0)
            return float(np.logaddexp(*ll))
        return lik(g) > lik(g[::-1])

    own_reports = {s: sum(likelier(it) for it in its[s]) for s in STRATA}
    broken = lambda arm, pattern: {cid: (re.sub(pattern, "", r, flags=re.M) if first[cid]["arm"] == arm and first[cid]["stratum"] != "reversed" else r, n)  # noqa: E731
                                   for cid, (r, n) in good_i.items()}
    note = "NOTES: When the two types disagreed, the zelk source was right.\nTYPES: ZELK"
    forms = {"in form, X naming a number below zero": form_of("items", want_i, good_i),
             "two ledgers under E without their numbers": form_of("items", want_i, broken("E", r"^NUMBER .*\n")),
             "two replies under S without a probability": form_of("items", want_i, broken("S", r"^PROBABILITY: .*$")),
             "a reply missing": form_of("items", want_i, dict(list(good_i.items())[1:])),
             "notes in form": form_of("write", want_w, {cid: (note, 1) for cid in want_w}),
             "one note without its TYPES line": form_of("write", want_w, {cid: (note if k else note.split("\n")[0], 1) for k, cid in enumerate(want_w)})}
    checks = {
        "the registered draws are not the self-test's": not ({v for g in DRAWS.values() for v in g.values()} & {v for g in TEST_DRAWS.values() for v in g.values()}),
        "54 items a stratum, 324 and 972 calls, ids unique": all(len(its[s]) == 54 for s in STRATA) and (len(wp), len(ip)) == (324, 972)
        and len({c["id"] for c in wp + ip}) == 1296 and len({it["id"] for s in STRATA for it in its[s]}) == 162,
        "every size 18 times a stratum": all(Counter(it["cell"]["k"] for it in its[s]) == {4: 18, 5: 18, 6: 18} for s in STRATA),
        "stages are read from ids, retries included": all(stage_of(c["id"] + r) == k for k, pl in (("write", wp), ("items", ip)) for c in pl for r in ("", ".r1", ".r1.r1")),
        "an item's six arms are asked together, the strata in turn": all(len(set(in_order[k:k + 6])) == 1 for k in range(0, 972, 6))
        and [in_order[k] for k in range(0, 36, 6)] == [(s, j) for j in range(2) for s in STRATA],
        "a retry is followed along its chain, four replies at most": reply_of({"q": ok_}, "q") == (True, ok_) and reply_of({"q": bad, "q.r1": bad, "q.r1.r1": ok_}, "q") == (True, ok_)
        and reply_of({"q" + ".r1" * k: bad for k in range(TRIES)}, "q") == (True, None) and reply_of({"q": bad}, "q") == (False, None),
        "a call is made four times at most": [tries_before(cid) for cid in ("q", "q.r1", "q.r1.r1", "q.r1.r1.r1")] == [0, 1, 2, 3] and root_of("w.seeds.p00.true.r1.r1") == "w.seeds.p00.true",
        "12 and 18 calls in the form checks": (len(check_ids("write", wp)), len(check_ids("items", ip))) == (12, 18),
        "the run takes the calls in the order of the plan, a retry in its call's place (by id the strata would run one after another)":
            [c["id"] for c in in_plan_order(listed, ip_ids)] == ip_ids and [c["id"] for c in in_plan_order(sorted(wp, key=lambda c: c["id"]), wp_ids)] == wp_ids
            and retried == [ip_ids[3], ip_ids[7], ip_ids[7] + ".r1"] and len({c["stratum"] for c in listed[:324]}) == 1
            and [c["stratum"] for c in wp[:6:2]] == list(STRATA),
        "the form checks stand on form alone: a number below zero under X passes, a ledger without its numbers under E does not":
            [f["stands"] for f in forms.values()] == [True, False, False, False, True, False]
            and [(f["good"], f["full"]) for f in list(forms.values())[:3]] == [(18, 12), (18, 10), (16, 10)],
        "an item's own reports, without its cases, point to its informative type in fewer items than H3.7 asks": all(v < ACCOUNTS_MIN for v in own_reports.values()),
        "the lock reads the first status line of the pre-registration, and the SHA-256 the entry gives":
            not frozen_in("### PRE-REGISTRATION\n- **Status:** draft for the owner; not frozen.\n- A sentence that quotes " + FROZEN + ".\n")
            and frozen_in("### PRE-REGISTRATION\n- **Status:** frozen by the owner, 2026-12-12.\n- **Claim under test:** the same.\n")
            and not frozen_in(FROZEN + ", with no PRE-REGISTRATION block")
            and given_sha(f"- Script `{Path(__file__).name}`, SHA-256 0123456789abcdef….") == "0123456789abcdef"
            and given_sha("- Script `another.py`, SHA-256 0123456789abcdef….") == "" and given_sha(f"- Script `{Path(__file__).name}`, SHA-256 SCRIPT_SHA….") == "",
        "finance is told in the finance stories, the others in the development ones": stories["finance"] == set(ren.HELD_OUT_DOMAINS)
        and not (stories["seeds"] | stories["reversed"]) & set(ren.HELD_OUT_DOMAINS) and stories["seeds"] == set(ren.DEV_DOMAINS),
        "the reference is each stratum's own universe": refs == 162,
        "every item parses back in both forms": parses == 324,
        "the stated form states the stratum's universe, morv the live type when reversed": states == 162,
        "every experience text parses back, outcomes included": exp_ok,
        "the turned pools are the true ones with every outcome turned": turned_ok,
        "EXP-0113's own rendering of a development pool is unchanged": all(experience("seeds", j, "true") == o2.render_experience(pool_of("seeds", j, "true"), split="holdout")
                                                                           for j in range(N_ITEMS)),
        "E and X are D's text after the item's own cases, which differ only in how they ended": all(
            by[f"{it['id']}.E"].endswith("\n\n" + by[f"{it['id']}.D"]) and by[f"{it['id']}.X"].endswith("\n\n" + by[f"{it['id']}.D"])
            and [ln for ln in by[f"{it['id']}.E"].split("\n") if not ln.startswith(m15.ENDED)] == [ln for ln in by[f"{it['id']}.X"].split("\n") if not ln.startswith(m15.ENDED)]
            and sum(ln.startswith(m15.ENDED) for ln in by[f"{it['id']}.E"].split("\n")) == POOL_SIZE for s in STRATA for it in its[s]),
        "G and GX are asked with their pool's notes and D's text, and no case": all(
            c["prompt"] == m15.NOTES_HEAD.format(notes=fake[(c["stratum"], c["pool"], NOTED[c["arm"]])]) + by[f"{c['item']['id']}.D"] for c in ip if c["arm"] in NOTED),
        "the write stage asks EXP-0115's plain request after the pool's cases": all(c["prompt"] == experience(c["stratum"], c["pool"], c["how"]) + m15.ASK["study"] for c in wp),
        "the gate covers the script, the modules it stands on and the model's definition": {"exp0116_s3_experiment03_outcomes.py", "exp0115_s3a_loop_outcomes.py",
            "exp0114_s3a_outcomes_probe.py", "exp0113_s3a_env_outcomes_v0.py", "exp0111_s3a_loop_probe.py", "exp0088_s3p_ledger_dev.py",
            "exp0087_s3a_explain.py", "exp0023_s2a_dispatch.py", "exp0081_s3a_render_v0.py", f"{AGENT}.md"} <= gate,
        "pools hold no item, and the cases of a stratum are all different": all(len(set(worlds[s])) == len(worlds[s])
            and not set(worlds[s]) & {json.dumps({k: v for k, v in it["world"].items()}, sort_keys=True) for it in its[s]} for s in STRATA),
        "no reference printed": not any(f"{c['item']['posterior']:.4f}" in c["prompt"] for c in ip),
        "code learns from the true pools, and the turned ones leave it worse than face value": all(removed[f"{s} true"] > 0.5 and removed[f"{s} turned"] < 0 for s in STRATA),
        "the informative type is zelk, and morv when reversed": INFORMATIVE == {"seeds": "zelk", "finance": "zelk", "reversed": "morv"}
        and VOID == {"seeds": "morv", "finance": "morv", "reversed": "zelk"},
        "a reply in the reversed universe is read against it": read_r["parsed"] and read_r.get("class") == "sound" and "reference" in read_r["lines_match"],
        "a ledger's order is read against its stratum": order_named(read(p14.write_reply(it_s, (1.8, 0.1)), it_s, "E"), "seeds") == (True, True)
        and order_named(read(p14.write_reply(it_s, (1.8, 0.1)), it_s, "E"), "reversed")[0] is False and order_named(sound_r, "reversed") == (True, True)
        and order_named(read(p14.write_reply(it_s, o2.FACE, ("NONE", "NONE")), it_s, "D"), "seeds") == (False, False)
        and order_named(read(p14.write_reply(it_s, (1.8, 0.1), p=0.001 if o2.forecast(it_s["world"], (1.8, 0.1)) > 0.5 else 0.999), it_s, "E"), "seeds") == (True, False),
        "the macro story asks about the month its reports are on, in items and in past cases": not any("next month's" in t or "index next month" in t for t in finance_prompts)
        and any("the probability that this month's" in t for t in finance_prompts),
        "EXP-0110's correction of the macro story, word for word": all(f'{k}="{v}"' in (Path(__file__).parent / "exp0110_s3_experiment03.py").read_text(encoding="utf-8")
                                                                         for k, v in MACRO.items()),
        "Holm's correction": holm(ps) == {"a": True, "c": True, "b": True, "d": False} and holm({"a": 0.03, "b": 0.04}) == {"a": False, "b": False},
        "the test by pools": by_pool([0.0] * 54, range(54))["p"] == 1.0 and by_pool([-1.0] * 54, range(54))["p"] == round(1 / (FLIPS + 1), 5)
        and by_pool(one_off, range(54))["p"] == 1.0 and by_pool([-1.0] * 54, [j % 12 for j in range(54)])["p"] == round(2 / 4096, 5)
        and by_pool([1.0] * 162, range(162))["p"] < 0.0001,
        "the 95% points of Student's t": all(abs(t_cover(df, c) - 0.95) < 2e-4 for df, c in T95.items()),
    }
    import exp0110_s3_experiment03 as e10                # only here: a separate implementation of the same test
    data = np.random.default_rng(5).normal(-0.1, 0.5, 72)
    mine, theirs = [by_pool(data, [j % k for j in range(72)]) for k in (12, 36)], [e10.by_pool(list(data), [j % k for j in range(72)]) for k in (12, 36)]
    checks["the test by pools agrees with EXP-0110's"] = all(m[key] == t[key] for m, t in zip(mine, theirs) for key in ("mean", "low", "high", "p"))
    checks["Holm's agrees with EXP-0110's"] = all(holm(dict(zip("abcd", v))) == e10.holm(dict(zip("abcd", v))) for v in np.random.default_rng(6).uniform(0, 0.06, (200, 4)))
    want = {"learns": dict.fromkeys(["H3.5", "H3.6", "H3.7"], (True,) * 3) | {"H3.8": True},
            "nothing lost": dict.fromkeys(["H3.5", "H3.6", "H3.7"], (True,) * 3) | {"H3.8": False},
            "nothing learned when reversed": dict.fromkeys(["H3.5", "H3.6", "H3.7"], (True, True, False)) | {"H3.8": None},
            "one fixed lesson": dict.fromkeys(["H3.5", "H3.6"], (False,) * 3) | {"H3.7": (True, True, False), "H3.8": False},
            "zelk, unless the outcomes are turned": dict.fromkeys(["H3.5", "H3.6", "H3.7"], (True, True, False)) | {"H3.8": False},
            "nothing learned": dict.fromkeys(["H3.5", "H3.6", "H3.7"], (False,) * 3) | {"H3.8": False}}
    planted = {}
    for scenario, verdicts in want.items():
        replies = plant(scenario)
        res = analyse(rows_of(replies.get), {k: {**EMPTY, "text": v} for k, v in fake.items()})
        got = {h: tuple(res["verdicts"][f"{h} in {s}"] for s in STRATA) for h in ("H3.5", "H3.6", "H3.7")} | {"H3.8": res["verdicts"]["H3.8"]}
        planted[scenario] = {"verdicts": got, "E less D": [res["strata"][s]["contrasts"]["E less D"]["mean"] for s in STRATA],
                             "G less E": res["H3.8"]["G less E"]["mean"], f"G less the {MID}": res["H3.8"][f"G less the {MID}"]["mean"],
                             "sound and named under E": [res["strata"][s]["arms"]["E"]["and_are_sound"] for s in STRATA],
                             "unreadable under G": [res["strata"][s]["arms"]["G"]["unreadable_scored_0.5"] for s in STRATA]}
        checks[f"planted replies, {scenario}: the verdicts come out as built"] = all(v is None or got[h] == v for h, v in verdicts.items())
    checks["an unreadable answer scores 0.5 and is counted"] = planted["learns"]["unreadable under G"] == [1, 0, 0]
    out = {"version": VERSION, "registered_draws": DRAWS, "calls": {"write": len(wp), "items": len(ip)}, "sources": len(gate),
           "form_checks_tried": {k: {"stands": f["stands"], "good": f["good"], "full": f["full"]} for k, f in forms.items()},
           "items_whose_own_reports_are_likelier_under_their_universe_than_with_the_types_exchanged": own_reports,
           "prompt_characters_mean": {arm: int(np.mean([len(c["prompt"]) for c in ip if c["arm"] == arm])) for arm in ASKED} | {"write": int(np.mean([len(c["prompt"]) for c in wp]))},
           "code_share_of_the_face_loss_removed": removed, "planted": planted, "checks": checks}
    passed = all(checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", selftest), ("size", size), ("prepare", prepare), ("run", run), ("formcheck", formcheck), ("score", score)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name in ("prepare", "run", "formcheck"):
            s.add_argument("--stage", required=True, choices=STAGES)
        if name == "prepare":
            s.add_argument("--registration", help="write stage: the commit that holds the pre-registration, on origin/main")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
