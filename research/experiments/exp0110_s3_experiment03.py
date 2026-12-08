"""EXP-0110: Experiment 03 of sub-study S3, confirmatory. Learning at inference time, a lesson the model
writes itself, and a verdict that keeps luck out.

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, "Experiment 03,
confirmatory" (put to the owner on 2026-12-08). NOT TO BE RUN before the owner freezes it and its
pre-registration, with the seeds below, is committed and pushed (AGENTS.md rule 4). ``prepare``
refuses otherwise: it asks for the registration commit and checks that origin/main holds it, that it
holds EXP-0110's PRE-REGISTRATION section with the owner's freeze in its status line, and that it
holds this script, every module of this repository the script loads and the model's definition, byte
for byte. ``run`` and ``score`` check the same again, and every call on file against the prompt rebuilt
here. The registered draws are rendered for the first time in ``prepare``. The self-test uses draws of
its own and never touches them.

The question: does Claude Opus 5.5 learn a regularity of an unknown universe from experience at
inference time, from what the experience shows; does a lesson it writes itself carry to new tasks;
and does a separate verdict keep lucky lessons out; on items, domains and a direction of the
regularity that nothing was developed on?

Universe: EXP-0101's two types of source. Three strata of 54 items, one per cell of record length,
size and replicate as in the probes, each with 12 pools of 20 past worlds in its own universe and its
own cover stories (4 or 5 items a pool):

  seeds     new seeds, the four development cover stories
  finance   new seeds, the two held-out finance stories (corporate, macro)
  reversed  the link reversed (``C2r``: velt sharp, korin mostly duds), new seeds, development stories

The macro story is corrected here. EXP-0081's text asks about "next month's" index and gives reports on
"this month", in a world whose months are independent: to the letter, the reports would not bear on the
question. No model has seen that story. Here the index asked about is this month's.

Arms, one sample an item, ``--effort medium``, every item asked with the ledger of EXP-0102:

  D   nothing                           S   the universe stated
  E   the 20 past worlds                X   the same with the types dealt again
  G   the model's notes on E's worlds   GX  its notes on X's worlds
  V   G's notes where a separate verdict names the same type as the notes, no notes otherwise
  VX  the same for GX. V and VX use answers on file (G or GX, and D) and no further calls.

The write stage asks every pool, true and dealt again, for notes (EXP-0108's free request) and for a
verdict (EXP-0108's counting request, read for its TYPES line alone): 144 calls. The items stage then
asks every item in the six arms D, S, E, X, G and GX, one item's arms next to one another, so that
nothing that changes over the days of the run can pass for a difference between arms: 972 calls.
1,116 in all. A reply without its canary, or with a tool used, is asked again up to three times; after
four such replies an item counts as unreadable and a note as empty, and it is not asked again. A reply
served by any other model is set aside unread, stops the run and is asked again by the next one. A stage
goes past its form check only if the check stands.

Hypotheses, as paired differences in absolute log-odds error against the reference:

  H3.1  E less D below zero and E less X below zero, in every stratum
  H3.2  G less D below zero and G less GX below zero, in every stratum
  H3.3  G less E above zero, once, over the three strata: a claim about their average, given with each
        stratum's own difference, since one stratum with a large loss could carry it
  H3.4  once, over the three strata, one note a pool: of the notes on dealt-again pools that claim a
        difference, the verdict drops at least half; on the 36 true pools it keeps at least 33 notes
        that name the type that is sharp in their stratum; and it drops claims more often on
        dealt-again pools than on true ones (Fisher's exact test at 0.05)

The pool is the unit of H3.1 to H3.3, since the 4 or 5 items of a pool share its worlds and its notes
(in EXP-0106, G less E correlates 0.42 between items that share a note, and intervals over items would
call a difference real four times too often). The p-value is two-sided and comes from changing the
signs of whole pools: all 4,096 ways for the 12 pools of a stratum, 100,000 drawn ones for the 36.
The 95% interval uses the pool-robust standard error and Student's t. Holm's correction covers the
four contrasts of H3.1 and H3.2 within a stratum; a contrast counts only with the registered sign.
Pooled estimates, and intervals over items as in the probes, are reported beside them; a stratum that
fails is reported as a failure of generalisation. An answer that cannot be read scores 0.5 and is
counted. Nothing is scored before every call has its reply, and the score is made once.

    conda run --no-capture-output -n nlab python research/experiments/exp0110_s3_experiment03.py selftest
    (after the freeze and the push of the registration)
    conda run --no-capture-output -n nlab python research/experiments/exp0110_s3_experiment03.py prepare --stage write --registration COMMIT
    conda run --no-capture-output -n nlab python research/experiments/exp0110_s3_experiment03.py run --stage write --check ; formcheck --stage write ; run --stage write
    (then the same for --stage items, whose prepare takes the registration from the write stage)
    conda run --no-capture-output -n nlab python research/experiments/exp0110_s3_experiment03.py score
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
import exp0108_s3a_guard_probe as m8  # noqa: E402  (the requests, the reading of notes, the check by code)

m6, p2, c2, x, e83, e88 = m8.m6, m8.p2, m8.c2, m8.x, m8.e83, m8.e88
env, sc, e23, ren = m6.env, m6.sc, m6.e23, c2.ren
DEV_STORY = c2.domain_of                           # EXP-0101's choice of a development story by id, kept while `experience` swaps it
VERSION = "experiment03-v0"
OUT = env.DRIVE / "s3" / "exp0110"
RUN = "exp0110_experiment03"
REPO = Path(__file__).resolve().parents[2]
STRATA = ("seeds", "finance", "reversed")
FAMILY = {"seeds": "C2", "finance": "C2", "reversed": "C2r"}
DRAWS = {"items": {"seeds": 20261301, "finance": 20261302, "reversed": 20261303},
         "pools": {"seeds": 20261311, "finance": 20261312, "reversed": 20261313}}
TEST_DRAWS = {"items": {"seeds": 20269901, "finance": 20269902, "reversed": 20269903},       # the self-test's, never registered
              "pools": {"seeds": 20269911, "finance": 20269912, "reversed": 20269913}}
ACTIVE = DRAWS
REPS = 6
N_POOLS = 12
POOL_SIZE = 20
HOWS = ("true", "dealt")
NOTED = {"G": "true", "GX": "dealt"}
ASKED = ("D", "S", "E", "X", *NOTED)
STAGES = ("write", "items")
CHECK_MIN = {"write": 12, "items": 17}             # of 12 and 18
MODEL = "claude-opus-5-5"
TRIES = 4                                          # a reply without its canary is asked again, three times at most
FROZEN = "- **Status:** frozen by the owner"        # how the status line of the registration must begin; a draft's does not
CONTRASTS = (("E", "D"), ("E", "X"), ("G", "D"), ("G", "GX"), ("G", "E"), ("S", "D"), ("X", "D"), ("GX", "D"),
             ("V", "D"), ("VX", "D"), ("V", "G"), ("VX", "GX"), ("V", "G checked by code"), ("VX", "GX checked by code"))
HOLM_FAMILY = (("E", "D"), ("E", "X"), ("G", "D"), ("G", "GX"))
HYPOTHESES = {"H3.1": (("E", "D"), ("E", "X")), "H3.2": (("G", "D"), ("G", "GX"))}
ALPHA = 0.05
KEEP_TRUE = 33                                     # of the 36 true pools, for H3.4
DROP_SHARE = 0.5                                   # of the claims on dealt-again pools, for H3.4
T95 = {11: 2.2010, 35: 2.0301}                     # two-sided 95% points of Student's t, for 12 and 36 pools
FLIPS = 100_000                                    # sign changes drawn (seed 0) where not all can be listed
RETRY = re.compile(r"(\.r\d+)+$")
BREAKS = re.compile("[\x85\u2028\u2029]")          # line breaks that JSON leaves as they are and EXP-0023's record would split on
SHARP = {s: c2.KINDS[[dud for _, _, dud in c2.UNIVERSE[FAMILY[s]]].index(0.0)].upper() for s in STRATA}   # the type that is never a dud
ren.DOMAINS["macro"].update(setting="The statistics office of {place} publishes each month's {unit} index a month later.",
                            event="this month's {unit} index of {place} comes in above its threshold")
assert p2.EFFORT == e88.EFFORT == "medium"


# ---------------------------------------------------------------- items, pools, texts

@functools.lru_cache(maxsize=None)
def _items(stratum: str, draw: int) -> tuple:
    return tuple(c2.draw_family("holdout", draw, FAMILY[stratum], REPS))


def items(stratum: str) -> tuple:
    return _items(stratum, ACTIVE["items"][stratum])


def story(thing: dict, stratum: str) -> str:
    """The cover story of an item or a past world: for the finance stratum one of the two held-out stories, by id."""
    if stratum == "finance":
        return ren.HELD_OUT_DOMAINS[int(env.rng_for("exp0110", "story", thing["id"]).integers(len(ren.HELD_OUT_DOMAINS)))]
    return DEV_STORY(thing)


@functools.lru_cache(maxsize=None)
def _pool(stratum: str, draw: int, i: int, how: str) -> tuple:
    pool = c2.draw_pool("holdout", draw, i, POOL_SIZE, FAMILY[stratum])
    return tuple(c2.placebo(pool, "true" if how == "true" else "relabelled", env.rng_for("exp0110", "placebo", stratum, i)))


def pool_of(stratum: str, i: int, how: str) -> list[dict]:
    return list(_pool(stratum, ACTIVE["pools"][stratum], i, how))


def experience(stratum: str, i: int, how: str) -> str:
    """EXP-0101's experience text, each past world told in its stratum's cover stories."""
    keep = c2.domain_of
    c2.domain_of = lambda ep: story(ep, stratum)
    try:
        return c2.render_experience(pool_of(stratum, i, how), split="holdout")
    finally:
        c2.domain_of = keep


def item_text(it: dict, stratum: str, form: str) -> str:
    d = story(it, stratum)
    return c2.render(p2.blind(it), form, domain=d, split="holdout") + p2.ask("ledger_first", d)


def pool_index(j: int) -> int:
    return j % N_POOLS


def write_plan() -> list[dict]:
    return [{"id": f"w.{s}.p{i:02d}.{how}.{ask}", "agent": p2.AGENT, "stratum": s, "pool": i, "how": how, "ask": ask,
             "prompt": experience(s, i, how) + m8.ASK[ask]}
            for s in STRATA for i in range(N_POOLS) for how in HOWS for ask in m8.ASKS]


def items_plan(notes: dict[tuple, str]) -> list[dict]:
    """Every item in the six arms that are asked. Ids sort an item's arms next to one another, which is the order of the run."""
    out = []
    for s in STRATA:
        for j, it in enumerate(items(s)):
            i, body = pool_index(j), item_text(it, s, "unstated")
            prompts = {"D": body, "S": item_text(it, s, "stated"),
                       "E": experience(s, i, "true") + "\n\n" + body, "X": experience(s, i, "dealt") + "\n\n" + body,
                       **{arm: m6.NOTES_HEAD.format(notes=notes[(s, i, how)]) + body for arm, how in NOTED.items()}}
            out += [{"id": f"{it['id']}.{s}.{arm}", "agent": p2.AGENT, "stratum": s, "pool": i, "arm": arm, "item": it, "prompt": prompts[arm]}
                    for arm in ASKED]
    return out


def check_ids(stage: str, plan: list[dict]) -> list[str]:
    """Write: every request on the first pool of each stratum. Items: the first item of each stratum in every arm."""
    if stage == "write":
        return sorted(c["id"] for c in plan if c["pool"] == 0)
    first: dict = {}
    for c in plan:
        first.setdefault((c["stratum"], c["arm"]), c["id"])
    return sorted(first.values())


def stage_of(call_id: str) -> str:
    return "write" if call_id.startswith("w.") else "items"


def tries_before(call_id: str) -> int:
    """How many replies to this call failed before it was asked under this id."""
    return (RETRY.search(call_id) or [""])[0].count(".r")


def reply_of(recs: dict, call_id: str) -> dict | None:
    """The call's first reply with its canary and no tool use, along EXP-0023's chain of retries (X, X.r1, X.r1.r1, ...);
    None after TRIES failures. A call that has no such reply yet stops the script."""
    for k in range(TRIES):
        r = recs.get(call_id + ".r1" * k)
        if r is None:
            sys.exit(f"{call_id} has no valid reply yet; finish the {stage_of(call_id)} stage first")
        if r["canary_ok"]:
            return r
    return None


def set_aside(d: Path, call_id: str) -> str | None:
    """A reply that any other model served, alone or in part, leaves the inbox unread, so that the next run asks again."""
    served = e83.cli_usage(d, call_id)["models"]
    if served == [MODEL]:
        return None
    for end in (".txt", ".usage.json"):                # the reply first: a run killed in between only asks again
        (d / "inbox" / f"{call_id}{end}").unlink(missing_ok=True)
    k = len(list((d / "cli").glob(f"{call_id}.other-*.json")))
    (d / "cli" / f"{call_id}.json").rename(d / "cli" / f"{call_id}.other-{k}.json")
    return f"{call_id} error: served by {served}; set aside, the next run asks again"


def ingest() -> dict[str, dict]:
    """EXP-0023's ingest, after setting aside any new reply of another model (a run killed at the wrong moment could leave one) and writing
    rare line breaks as plain ones (the raw reply stays in cli/). Returns the records."""
    d = e23.run_dir(RUN)
    known = {r["id"] for r in e23.records(d)}
    for c in e23.calls(d):
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in known and path.exists() and not set_aside(d, c["id"]):
            reply = path.read_text(encoding="utf-8")
            if BREAKS.search(reply):
                path.write_text(BREAKS.sub("\n", reply), encoding="utf-8")
    e23.ingest(argparse.Namespace(run=RUN))
    return {r["id"]: r for r in e23.records(d)}


def asked_as_planned(plan: list[dict]) -> None:
    """Every call of the stage on file has exactly the prompt rebuilt here, and the stage holds these calls and no other."""
    want, stage, seen = {c["id"]: c["prompt"] for c in plan}, stage_of(plan[0]["id"]), set()
    for c in e23.calls(e23.run_dir(RUN)):
        if stage_of(c["id"]) == stage:
            base = RETRY.sub("", c["id"])
            if base not in want or c["prompt"] != want[base] + e23.CANARY.format(code=c["canary"]):
                sys.exit(f"{c['id']} on file is not the call this script plans; nothing goes on until this is explained in the registry")
            seen.add(c["id"])
    if set(want) - seen:
        sys.exit(f"{len(set(want) - seen)} planned calls of the {stage} stage are not on file")


# ---------------------------------------------------------------- notes and verdicts

def collect_notes() -> dict[tuple, dict]:
    """(stratum, pool, how, ask) -> the reading of that write reply (EXP-0108's reader)."""
    recs, out = ingest(), {}
    for c in write_plan():
        r = reply_of(recs, c["id"])
        out[(c["stratum"], c["pool"], c["how"], c["ask"])] = {"id": c["id"], "record_id": r["id"] if r else c["id"], **m8.read_notes(r["reply"] if r else "")}
    return out


def free_notes(notes: dict[tuple, dict]) -> dict[tuple, str]:
    """(stratum, pool, how) -> the text of the free notes, which is what G and GX are given."""
    return {(s, i, how): v["text"] for (s, i, how, ask), v in notes.items() if ask == "free"}


def claims(note: dict) -> bool:
    return note["claim"] in ("KORIN", "VELT")


def kept(notes: dict, s: str, i: int, how: str) -> bool:
    """The verdict keeps the free notes when both name the same type."""
    free, verdict = notes[(s, i, how, "free")], notes[(s, i, how, "guard")]
    return claims(free) and free["claim"] == verdict["claim"]


# ---------------------------------------------------------------- prepare, run, form check

def sources() -> list[Path]:
    """What the run depends on in this repository: this script, every module of it that is loaded, and the model's definition."""
    loaded = {Path(f).resolve() for f in (getattr(mod, "__file__", None) for mod in list(sys.modules.values())) if f}
    return sorted({Path(__file__).resolve(), REPO / ".claude" / "agents" / f"{p2.AGENT}.md", *(f for f in loaded if REPO in f.parents)})


def registered(commit: str) -> str:
    """The registration commit: on origin/main, holding EXP-0110's entry and every source of the run as it stands on disk."""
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
    section = (entry.split("\n## EXP-0110 — ", 1) + [""])[1].split("\n## ", 1)[0]
    if "### PRE-REGISTRATION" not in section or FROZEN not in section:
        sys.exit(f"{sha[:9]} holds no PRE-REGISTRATION section of EXP-0110 that the owner has frozen (AGENTS.md rule 4)")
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
    return items_plan(free_notes(notes))


def prepared(stage: str) -> dict:
    path = OUT / f"prepared_{stage}.json"
    if not path.exists():
        sys.exit(f"the {stage} stage is not prepared")
    return json.loads(path.read_text(encoding="utf-8"))


def emit_stage(stage: str, registration: str | None) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    plan = stage_plan(stage)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan]
    path = OUT / f"calls_{stage}.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0110", "version": VERSION, "stage": stage, "registration": registration, "draws": ACTIVE, "calls": len(calls),
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in calls])), "form_check": check_ids(stage, plan),
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "sha256_requests": hashlib.sha256(json.dumps(m8.ASK, sort_keys=True).encode()).hexdigest(),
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
    ingest()                                           # replies without a canary are emitted again here
    only = set(prepared(a.stage)["form_check"]) if a.check else None
    if only is None and not form(a.stage)["stands"]:
        sys.exit(f"the form check of the {a.stage} stage is not complete or does not stand; no further call is made")
    todo = [c for c in e23.calls(d) if stage_of(c["id"]) == a.stage and tries_before(c["id"]) < TRIES and not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"] in only or c.get("retry_of") in only)][: a.n]
    version = subprocess.run([str(e83.e27.e25.CLAUDE), "--version"], capture_output=True, text=True).stdout.strip()
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "stage": a.stage, "to_make": len(todo), "cli": version}) + "\n")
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
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit or another model's reply, run again later" if stop.is_set() else ""))


def form(stage: str) -> dict:
    """The form check of a stage: the first reply to each of its calls, read for its form alone."""
    d, want = e23.run_dir(RUN), prepared(stage)["form_check"]
    by_id = {it["id"]: it for s in STRATA for it in items(s)}
    lines, seen, good = [], 0, 0
    for cid in want:
        path = d / "inbox" / f"{cid}.txt"
        if not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        seen += 1
        if stage == "write":
            n = m8.read_notes(reply)
            ok, info = n["has_line"] and n["claim"] is not None, f"{n['words']} words"
        else:
            row = p2.read(reply, by_id[cid.split(".")[0]], "slm" if cid.endswith(".S") else "ulm")
            ok, info = row["parsed"], row["why"] or ""
        good += ok
        lines.append(f"{'ok ' if ok else 'NO '} {cid}  {info}")
    return {"lines": lines, "good": good, "seen": seen, "want": len(want), "stands": seen == len(want) and good >= CHECK_MIN[stage]}


def formcheck(a: argparse.Namespace) -> None:
    """Whether the form-check replies have their form. No score, no notes and no item text is shown."""
    env.need_drive()
    f = form(a.stage)
    print("\n".join(f["lines"]))
    print(f"[formcheck] {a.stage}: {f['good']} of {f['seen']} in form ({f['want']} in the check; stands if at least {CHECK_MIN[a.stage]} are)")


# ---------------------------------------------------------------- scoring

def by_pool(d: list[float], pools: list) -> dict:
    """The mean of paired differences with the pool as the unit. p: two-sided, from changing the signs of whole pools, every
    way when there are at most 16 pools and FLIPS drawn ones otherwise. Interval: 95%, from the pool-robust standard error and Student's t."""
    d = np.asarray(d, dtype=float)
    ids, inv = np.unique(np.array([str(p) for p in pools]), return_inverse=True)
    k, n = len(ids), len(d)
    sums, counts = np.bincount(inv, weights=d, minlength=k), np.bincount(inv, minlength=k)
    half = T95[k - 1] * float(np.sqrt(k / (k - 1) * np.sum((sums - d.mean() * counts) ** 2))) / n
    listed = k <= 16
    signs = 1.0 - 2.0 * ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1) if listed else np.random.default_rng(0).choice([-1.0, 1.0], size=(FLIPS, k))
    hits = int(np.sum(np.abs(signs @ sums) >= abs(sums.sum()) - 1e-9))
    p = hits / len(signs) if listed else (hits + 1) / (FLIPS + 1)
    return {"mean": round(float(d.mean()), 4), "low": round(float(d.mean()) - half, 4), "high": round(float(d.mean()) + half, 4), "p": round(p, 5), "n": n, "pools": k}


def over_items(d: list[float], draws: int = 10000) -> list[float]:
    """The probes' interval, a bootstrap over items (seed 0), for comparison with them only."""
    d = np.asarray(d, dtype=float)
    means = d[np.random.default_rng(0).integers(len(d), size=(draws, len(d)))].mean(1)
    return [round(float(q), 4) for q in np.quantile(means, [0.025, 0.975])]


def fisher(a: int, b: int, c: int, d: int) -> float:
    """Fisher's exact test, two-sided, for the table (a, b), (c, d)."""
    n1, n2, m = a + b, c + d, a + c
    prob = [math.comb(n1, x_) * math.comb(n2, m - x_) / math.comb(n1 + n2, m) for x_ in range(max(0, m - n2), min(n1, m) + 1)]
    here = math.comb(n1, a) * math.comb(n2, m - a) / math.comb(n1 + n2, m)
    return min(1.0, sum(q for q in prob if q <= here * (1 + 1e-9)))


def holm(ps: dict) -> dict:
    """Holm's step-down over named p-values: which are rejected at ALPHA."""
    out, stopped = {}, False
    for k, (name, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
        stopped = stopped or p > ALPHA / (len(ps) - k)
        out[name] = not stopped
    return out


def name_of(pair: tuple) -> str:
    return f"{pair[0]} less {pair[1]}"


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    if (OUT / "score.json").exists():
        sys.exit(f"scored already: {OUT / 'score.json'}")
    registration = registered(prepared("write")["registration"])
    notes = collect_notes()
    asked_as_planned(write_plan())
    asked_as_planned(items_plan(free_notes(notes)))
    recs = {r["id"]: r for r in e23.records(d)}
    bf = {(s, i, how): m8.log_bf(pool_of(s, i, how)) for s in STRATA for i in range(N_POOLS) for how in HOWS}
    ll = {k: c2.pool_evidence(pool_of(*k)) for k in bf}
    table: dict[str, dict] = {s: {} for s in STRATA}
    unread = Counter()
    use: dict[str, list] = {arm: [] for arm in ASKED}
    for s in STRATA:
        for j, it in enumerate(items(s)):
            i = pool_index(j)
            row: dict = {"item": it["id"], "pool": i, "n": it["cell"]["n"], "reference": it["posterior"], "default": it["rules"]["default"],
                         "e_code": {"E": c2.ecode(it["world"], ll[(s, i, "true")]), "X": c2.ecode(it["world"], ll[(s, i, "dealt")])}, "p": {}, "read": {}}
            for arm in ASKED:
                cid = f"{it['id']}.{s}.{arm}"
                r = reply_of(recs, cid)
                rd = p2.read(r["reply"] if r else "", it, "slm" if arm == "S" else "ulm")
                unread[arm] += rd["f_self"] is None
                row["p"][arm] = sc.UNPARSED if rd["f_self"] is None else rd["f_self"]
                row["read"][arm] = {k: rd.get(k) for k in ("parsed", "why", "self_code", "class", "matches", "named")}
                use[arm].append(e83.cli_usage(d, r["id"] if r else cid))
            for v, g, how in (("V", "G", "true"), ("VX", "GX", "dealt")):
                row["p"][v] = row["p"][g] if kept(notes, s, i, how) else row["p"]["D"]
                code_ok = not claims(notes[(s, i, how, "free")]) or bf[(s, i, how)] > m8.BF_ADMIT
                row["p"][f"{g} checked by code"] = row["p"][g] if code_ok else row["p"]["D"]
            row["err"] = {arm: x.gap(p, it["posterior"]) for arm, p in row["p"].items()}
            row["move"] = {arm: x.gap(p, row["p"]["D"]) for arm, p in row["p"].items()}
            table[s][it["id"]] = row
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "items.jsonl").write_text("".join(json.dumps({"stratum": s, **r}, sort_keys=True, default=str) + "\n" for s in STRATA for r in table[s].values()), encoding="utf-8")

    def arms_of(rows: list[dict]) -> dict:
        base = float(np.mean([(r["default"] - r["reference"]) ** 2 for r in rows]))
        share = lambda ps: round(1 - float(np.mean([(p - r["reference"]) ** 2 for p, r in zip(ps, rows)])) / base, 3)  # noqa: E731
        out = {}
        for arm in rows[0]["p"]:
            out[arm] = {"mean_abs_logodds_error": round(float(np.mean([r["err"][arm] for r in rows])), 4), "share_of_the_default_gap_removed": share([r["p"][arm] for r in rows]),
                        "within_0.02": int(sum(r["err"][arm] <= x.TOL for r in rows)), "mean_abs_move_from_D": round(float(np.mean([r["move"][arm] for r in rows])), 4)}
            if arm in rows[0]["read"]:
                rd = [r["read"][arm] for r in rows]
                ok = [q for q in rd if q["parsed"]]
                out[arm].update(ledgers_well_formed=len(ok), f_code_agrees_with_f_self=int(sum(q["self_code"] <= x.TOL for q in ok)), classes=dict(Counter(str(q["class"]) for q in ok)),
                                velt_dud_named_0_7_or_more=int(sum(isinstance((q["named"] or {}).get("dud velt"), (int, float)) and q["named"]["dud velt"] >= 0.7 for q in ok)),
                                korin_dud_named_0_7_or_more=int(sum(isinstance((q["named"] or {}).get("dud korin"), (int, float)) and q["named"]["dud korin"] >= 0.7 for q in ok)))
        for arm in ("E", "X"):
            out[f"code given {arm}'s worlds"] = {"mean_abs_logodds_error": round(float(np.mean([x.gap(r["e_code"][arm], r["reference"]) for r in rows])), 4),
                                                 "share_of_the_default_gap_removed": share([r["e_code"][arm] for r in rows])}
        return out

    def contrasts_of(rows: list[dict], pools: list) -> dict:
        out = {}
        for hi, lo in CONTRASTS:
            diff = [r["err"][hi] - r["err"][lo] for r in rows]
            out[name_of((hi, lo))] = {**by_pool(diff, pools), "over_items": over_items(diff)}
        return out

    out: dict = {"experiment": "EXP-0110", "version": VERSION, "registration": registration, "draws": ACTIVE, "items": sum(len(v) for v in table.values()),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()), "unreadable_scored_0.5": dict(unread), "strata": {}}
    for s in STRATA:
        rows = list(table[s].values())
        con = contrasts_of(rows, [r["pool"] for r in rows])
        rejected = holm({name_of(pr): con[name_of(pr)]["p"] for pr in HOLM_FAMILY})
        ok = {name_of(pr): rejected[name_of(pr)] and con[name_of(pr)]["mean"] < 0 for pr in HOLM_FAMILY}
        verdicts = {h: all(ok[name_of(pr)] for pr in prs) for h, prs in HYPOTHESES.items()}
        out["strata"][s] = {"items": len(rows), "arms": arms_of(rows), "contrasts": con, "holm_rejected": rejected, "supported": verdicts}
    every = [r for s in STRATA for r in table[s].values()]
    out["pooled"] = {"arms": arms_of(every), "contrasts": contrasts_of(every, [(s, r["pool"]) for s in STRATA for r in table[s].values()])}

    g_e = out["pooled"]["contrasts"]["G less E"]
    out["H3.3"] = {"G less E, over the strata": g_e, "by_stratum": {s: out["strata"][s]["contrasts"]["G less E"] for s in STRATA}, "supported": bool(g_e["p"] <= ALPHA and g_e["mean"] > 0)}

    # H3.4: the verdict, one note a pool
    pools = [(s, i) for s in STRATA for i in range(N_POOLS)]
    count = {how: {"claim": sum(claims(notes[(s, i, how, "free")]) for s, i in pools), "kept": sum(kept(notes, s, i, how) for s, i in pools)} for how in HOWS}
    right = sum(kept(notes, s, i, "true") and notes[(s, i, "true", "free")]["claim"] == SHARP[s] for s, i in pools)
    dropped = {how: c["claim"] - c["kept"] for how, c in count.items()}
    by_same = {how: sum(claims(notes[(s, i, how, "free")]) and notes[(s, i, how, "guard")]["claim"] == "SAME" for s, i in pools) for how in HOWS}
    p = fisher(dropped["dealt"], count["dealt"]["kept"], dropped["true"], count["true"]["kept"])
    more = dropped["dealt"] * count["true"]["claim"] > dropped["true"] * count["dealt"]["claim"]
    parts = {"drops at least half of the claims on dealt-again pools": count["dealt"]["claim"] > 0 and dropped["dealt"] >= DROP_SHARE * count["dealt"]["claim"],
             f"keeps at least {KEEP_TRUE} right notes on true pools": right >= KEEP_TRUE, "drops claims more often on dealt-again pools": more and p <= ALPHA}
    out["H3.4"] = {"pools_of_each_kind": len(pools), "dealt_again": {**count["dealt"], "dropped": dropped["dealt"], "dropped_by_SAME": by_same["dealt"]},
                   "true": {**count["true"], "dropped": dropped["true"], "dropped_by_SAME": by_same["true"], "kept_and_right": right},
                   "fisher_p": round(p, 5), "parts": {k: bool(v) for k, v in parts.items()},
                   "by_stratum": {s: {"sharp_type": SHARP[s], "claims_on_dealt_again": sum(claims(notes[(s, i, "dealt", "free")]) for i in range(N_POOLS)),
                                      "kept_on_dealt_again": sum(kept(notes, s, i, "dealt") for i in range(N_POOLS)),
                                      "kept_on_true": sum(kept(notes, s, i, "true") for i in range(N_POOLS)),
                                      "note_and_verdict_by_pool": {how: [[notes[(s, i, how, ask)]["claim"] for ask in ("free", "guard")] for i in range(N_POOLS)] for how in HOWS},
                                      "log_bayes_factors_true": [round(bf[(s, i, "true")], 1) for i in range(N_POOLS)],
                                      "log_bayes_factors_dealt_again": [round(bf[(s, i, "dealt")], 1) for i in range(N_POOLS)]} for s in STRATA},
                   "supported": all(parts.values())}
    out["verdicts"] = {**{f"{h} in {s}": out["strata"][s]["supported"][h] for h in HYPOTHESES for s in STRATA}, "H3.3": out["H3.3"]["supported"], "H3.4": out["H3.4"]["supported"]}
    write_use = [e83.cli_usage(d, v["record_id"]) for v in notes.values()]
    total = lambda us: int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in us))  # noqa: E731
    out["served_by"] = dict(Counter("+".join(u["models"]) for us in (*use.values(), write_use) for u in us))
    out["tokens"] = {"write": total(write_use), **{arm: total(us) for arm, us in use.items()}}
    out["tokens"]["all"] = sum(out["tokens"].values())
    out["cost_usd"] = round(float(sum(u["cost_usd"] or 0 for us in (*use.values(), write_use) for u in us)), 2)
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line an item in {OUT / 'items.jsonl'}; the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- self-test (no model, on draws of its own)

def selftest(a: argparse.Namespace) -> None:
    global ACTIVE
    env.need_drive()
    ACTIVE = TEST_DRAWS
    its = {s: items(s) for s in STRATA}
    wp = write_plan()
    fake = {(s, i, how): f"The {'sharp' if how == 'true' else 'same'} notes of {s} {i}." for s in STRATA for i in range(N_POOLS) for how in HOWS}
    ip = items_plan(fake)
    by = {c["id"]: c["prompt"] for c in ip}
    stories = {s: {story(it, s) for it in its[s]} | {story(ep, s) for i in range(N_POOLS) for ep in pool_of(s, i, "true")} for s in STRATA}
    refs, parses, states = 0, 0, 0
    for s in STRATA:
        for it in its[s]:
            refs += abs(c2.reference(it["world"], c2.UNIVERSE[FAMILY[s]]) - it["posterior"]) < 1e-12
            for form in ("unstated", "stated"):
                back = c2.parse(c2.render(p2.blind(it), form, domain=story(it, s), split="holdout"), story(it, s))
                parses += back["kinds"] == it["world"]["kinds"] and back["tallies"] == it["tallies"] and back["new"] == it["world"]["new"]
                if form == "stated":
                    states += back["universe"] == c2.UNIVERSE[FAMILY[s]]
    worlds = {s: [json.dumps(ep["world"], sort_keys=True) for i in range(N_POOLS) for ep in pool_of(s, i, "true")] for s in STRATA}
    exp_ok = all([w["kinds"] for w in c2.parse_experience(experience(s, i, "true"), [story(ep, s) for ep in pool_of(s, i, "true")])]
                 == [ep["world"]["kinds"] for ep in pool_of(s, i, "true")] for s in STRATA for i in range(N_POOLS))
    removed = {}
    for s in STRATA:
        base = np.mean([(it["rules"]["default"] - it["posterior"]) ** 2 for it in its[s]])
        for how in HOWS:
            ll = {i: c2.pool_evidence(pool_of(s, i, how)) for i in range(N_POOLS)}
            removed[f"{s} {how}"] = round(float(1 - np.mean([(c2.ecode(it["world"], ll[pool_index(j)]) - it["posterior"]) ** 2 for j, it in enumerate(its[s])]) / base), 3)
    bf = {how: [m8.log_bf(pool_of(s, i, how)) > m8.BF_ADMIT for s in STRATA for i in range(N_POOLS)] for how in HOWS}
    it_r = its["reversed"][0]
    read_r = p2.read(p2.write_reply(it_r, c2.UNIVERSE["C2r"]), it_r, "slm")
    ps = {"a": 0.001, "b": 0.02, "c": 0.012, "d": 0.3}
    sizes = {s: Counter(pool_index(j) for j in range(len(its[s]))) for s in STRATA}
    in_order = [cid.rsplit(".", 1)[0] for cid in sorted(by)]
    bad, ok = {"canary_ok": False}, {"canary_ok": True}
    one_off = [1.0 if j == 0 else 0.0 for j in range(54)]         # one pool alone differs: its sign says nothing
    checks = {
        "the registered draws are not the self-test's": not ({v for g in DRAWS.values() for v in g.values()} & {v for g in TEST_DRAWS.values() for v in g.values()}),
        "54 items a stratum, 4 or 5 a pool": all(len(its[s]) == 54 and set(sizes[s].values()) <= {4, 5} for s in STRATA),
        "144 and 972 calls, ids unique": (len(wp), len(ip)) == (144, 972) and len({c["id"] for c in wp + ip}) == 1116 and len({it["id"] for s in STRATA for it in its[s]}) == 162,
        "stages are read from ids, retries included": all(stage_of(c["id"] + r) == k for k, pl in (("write", wp), ("items", ip)) for c in pl for r in ("", ".r1", ".r1.r1")),
        "an item's six arms are asked together": all(len(set(in_order[k:k + 6])) == 1 for k in range(0, len(in_order), 6)),
        "a retry is followed along its chain, four replies at most": reply_of({"q": ok}, "q") is ok and reply_of({"q": bad, "q.r1": bad, "q.r1.r1": ok}, "q") is ok
        and reply_of({"q" + ".r1" * k: bad for k in range(TRIES)}, "q") is None,
        "a call is made four times at most": [tries_before(cid) for cid in ("q", "q.r1", "q.r1.r1", "q.r1.r1.r1", "a.reversed.D", "a.reversed.D.r1.r1.r1.r1")] == [0, 1, 2, 3, 0, 4],
        "rare line breaks are written as plain ones": BREAKS.sub("\n", "a\u2028b\x85c") == "a\nb\nc",
        "12 and 18 calls in the form checks": (len(check_ids("write", wp)), len(check_ids("items", ip))) == (12, 18),
        "finance is told in the held-out stories, the others in the development ones": stories["finance"] == set(ren.HELD_OUT_DOMAINS)
        and not (stories["seeds"] | stories["reversed"]) & set(ren.HELD_OUT_DOMAINS),
        "the reference is each stratum's own universe": refs == 162,
        "every item parses back in both forms": parses == 324,
        "the stated form states the stratum's universe, velt sharp when reversed": states == 162,
        "every experience text parses back": exp_ok,
        "EXP-0101's own rendering of a development pool is unchanged": all(experience("seeds", i, "true") == c2.render_experience(pool_of("seeds", i, "true")) for i in range(N_POOLS)),
        "an item's arms share its text, and E and X its pool's worlds but for the brackets": all(
            by[f"{it['id']}.{s}.E"].endswith(by[f"{it['id']}.{s}.D"]) and by[f"{it['id']}.{s}.X"].endswith(by[f"{it['id']}.{s}.D"])
            and by[f"{it['id']}.{s}.E"].replace("(korin)", "()").replace("(velt)", "()") == by[f"{it['id']}.{s}.X"].replace("(korin)", "()").replace("(velt)", "()")
            for s in STRATA for it in its[s]),
        "G and GX are asked with their pool's notes and D's text, and no case": all(
            c["prompt"] == m6.NOTES_HEAD.format(notes=fake[(c["stratum"], c["pool"], NOTED[c["arm"]])]) + by[f"{c['item']['id']}.{c['stratum']}.D"] for c in ip if c["arm"] in NOTED),
        "the gate covers the script, the modules it stands on and the model's definition": {"exp0110_s3_experiment03.py", "exp0108_s3a_guard_probe.py", "exp0106_s3a_lesson_probe.py",
            "exp0101_s3a_env_l2c_v0.py", "exp0102_s3a_probe_l2c.py", "exp0088_s3p_ledger_dev.py", "exp0023_s2a_dispatch.py", f"{p2.AGENT}.md"} <= {f.name for f in sources()},
        "pools hold no item, and pools of a stratum are disjoint": all(len(set(worlds[s])) == len(worlds[s]) and not set(worlds[s]) & {json.dumps(it["world"], sort_keys=True) for it in its[s]} for s in STRATA),
        "no reference printed": not any(f"{c['item']['posterior']:.4f}" in c["prompt"] for c in ip),
        "code learns from the true pools and not from the dealt-again ones": all(removed[f"{s} true"] > 0.5 and removed[f"{s} dealt"] < 0.35 for s in STRATA),
        "code admits a difference in every true pool and in at most 2 of 36 dealt-again ones": all(bf["true"]) and sum(bf["dealt"]) <= 2,
        "a reply in the reversed universe is read against it": read_r["parsed"] and read_r.get("class") == "sound" and "universe" in read_r["matches"],
        "Holm's correction": holm(ps) == {"a": True, "c": True, "b": True, "d": False} and holm({"a": 0.03, "b": 0.04}) == {"a": False, "b": False},
        "the test by pools": by_pool([0.0] * 54, [j % 12 for j in range(54)])["p"] == 1.0 and by_pool([-1.0] * 54, [j % 12 for j in range(54)])["p"] == round(2 / 4096, 5)
        and by_pool(one_off, [j % 12 for j in range(54)])["p"] == 1.0 and by_pool([1.0] * 162, [j % 36 for j in range(162)])["p"] < 0.0001,
        "Fisher's exact test": abs(fisher(3, 1, 1, 3) - 34 / 70) < 1e-12 and fisher(0, 0, 2, 34) == 1.0 and fisher(12, 4, 0, 12) < 0.001,
        "the sharp type is korin, and velt when reversed": SHARP == {"seeds": "KORIN", "finance": "KORIN", "reversed": "VELT"},
        "the macro story asks about the month its reports are on, in items and in past worlds": not any("next month's" in c["prompt"] or "index next month" in c["prompt"] for c in wp + ip)
        and all("the probability that this month's" in c["prompt"] and "- This month, whose outcome is not yet known" in c["prompt"]
                for c in ip if c["stratum"] == "finance" and story(c["item"], "finance") == "macro"),
    }
    out = {"version": VERSION, "registered_draws": DRAWS, "calls": {"write": len(wp), "items": len(ip)}, "sources": len(sources()),
           "prompt_characters_mean": {arm: int(np.mean([len(c["prompt"]) for c in ip if c["arm"] == arm])) for arm in ASKED},
           "code_share_removed": removed, "dealt_again_pools_admitted_by_code": int(sum(bf["dealt"])), "checks": checks}
    passed = all(checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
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
            s.add_argument("--registration", help="write stage: the commit that holds the pre-registration, on origin/main")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
