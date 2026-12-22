"""EXP-0119: does the model use its calibration when code states it? Development probe on S2's clean quarter (sub-study S3).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("Real releases: a stated calibration"). Owner,
2026-12-22: "都做", in answer to whether to draft this probe (no model call) or write S3's stage summary first.

EXP-0118 gave the model its own track record on 86 real releases, row by row: each probability it gave and what happened.
It did not move its answers the way the record says (T's move along code's recalibration -0.024 [-0.050, +0.001], code's
0.83), though a record with every outcome turned pulled them down. Two accounts fit that: it cannot read a calibration out of
344 raw rows, or it reads one and will not let it outweigh its reading of the company. This probe tells them apart. It gives
the same record summarised by code: per question, the mean probability it gave beside how often the event happened, over all
and by bands of its probability. The figures are facts counted from the same rows; no instruction to adjust is given.

Items: EXP-0118's. The 172 releases of July and August 2026 that S2's EXP-0047 asked, split by EXP-0118's draw into halves of
86. A release's record is the other half's: A1's four probabilities (EXP-0047's run) and the outcomes. No release sees its
own outcome.

Arms, on every release, one sample, ``--effort medium``, EXP-0088's account format (``la``), a release's two arms side by side:

  N   no record: EXP-0088's ``la`` prompt unchanged, asked again the same day. EXP-0131 and EXP-0135 found the served
      model's level moving from day to day under one name; S is read against N, asked beside it, not against D.
  S   the record summarised, then the prompt of N unchanged.

On file and not asked: D, EXP-0088's ``la`` replies (2026-12-03 and 06), and T, EXP-0118's (2026-12-14). Code given the same
record (no call): N recalibrated by EXP-0118's logistic map fitted per question on the 86 pairs; the level alone; the share
of yes.

What is read is fixed in the registry before the first call. Two readings, 95% bootstrap intervals over releases
(EXP-0082's): (1) it moves the way its calibration says, if S's move from N in log-odds, signed by the way code's
recalibration moves N and averaged over a release's questions (EXP-0115's measure), is above zero; (2) its account carries
it, if the ledger's stated base rate is nearer the record's share of yes under S than under N (release by release, the mean
over its questions of |base N - share| - |base S - share|, in points), above zero. Reported without a reading: S's move
apart where code lowers N's answer and where it raises it (a learner of the level alone moves up in both); S less N and
S less code in Brier (EXP-0118's self-test showed 172 releases cannot show a gain of the size there is to have); S's move
as a share of code's; S against T along code; the calibration of every arm; how many ledgers compute to within 5 points of
their answer; N against D, the drift since 2026-12-03.

Limits, said before any call. The record comes from the same reporting season as the test release (as in EXP-0118); code
given it carries the same. One quarter, 172 releases, outcomes known to the experimenter: development evidence, not a test
of skill. If reading (1) is met, what follows is an S arm sealed on EXP-0089's releases of October and November 2026 with
all 172 of these releases as its record, which would need the owner's word; if it is not, a level correction on real
releases is code's to make, and EXP-0089 has sealed one.

    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py prepare --registration <commit>
    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0119_s3p_stated_calibration.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0118_s3p_track_record as e118  # noqa: E402  (items, halves, records, code's maps, the scoring pieces)

e88, env, e23, e83, e26 = e118.e88, e118.env, e118.e23, e118.e83, e118.e26
VERSION = "stated-calibration-v0"
OUT = env.DRIVE / "s3" / "exp0119"
RUN = "exp0119_stated"
REPO = Path(__file__).resolve().parents[2]
LABELS = e88.LABELS
ARMS = ("N", "S")                                    # asked here; D (EXP-0088) and T (EXP-0118) are on file
SUFFIX = {"N": "n", "S": "s"}                         # ids 000n, 000s, 001n ...: a release's two arms run side by side
MODEL, AGENT, TRIES = "claude-opus-5-5", e26.PM, 4
CHECK, CHECK_MIN = 6, 10                              # form check: six releases, 12 calls, at least 10 well formed
NEAR = e88.NEAR
BANDS = ((0, 19), (20, 39), (40, 59), (60, 79), (80, 100))   # bands of the probability given, in whole points
RETRY = re.compile(r"(\.r\d+)+$")
APPROVED = "  - **Status:** approved by the owner"
NAME = e118.NAME
HEAD = ("Your track record, summarised. Before this task you answered the same four questions about the earnings releases of "
        "{n} other companies from the same reporting season. For each question below, code counted from your answers and what "
        "then happened how often the event occurred: first over every release that was scored, then by the probability you "
        "gave (0 to 100). A release is not scored on a question where the question did not apply or you gave no probability.\n\n")
TAIL = "\n\nThe task follows.\n\n"
TEXTS = {"head": HEAD, "tail": TAIL, "bands": BANDS, "format": e88.FORMAT["la"]}
assert e88.EFFORT == "medium" and AGENT == "roster-claude-opus-5-5" and e118.AGENT == AGENT


# ---------------------------------------------------------------- the summary

def summary(rows: list[dict]) -> dict[str, dict]:
    """Per question, from a track record (EXP-0118's rows): the scored releases, the mean probability given, how many happened,
    and the same by band of the probability given (whole points, as shown in EXP-0118's rows)."""
    out = {}
    for lab in LABELS:
        pairs = [(round(100 * r["p"][lab]), bool(r["y"][lab])) for r in rows if r["y"][lab] is not None]
        bands = []
        for lo, hi in BANDS:
            sel = [y for q, y in pairs if lo <= q <= hi]
            if sel:
                bands.append({"lo": lo, "hi": hi, "n": len(sel), "yes": int(sum(sel))})
        out[lab] = {"n": len(pairs), "mean_given": float(np.mean([q for q, _ in pairs])), "yes": int(sum(y for _, y in pairs)),
                    "bands": bands}
    return out


def pct(k: int, n: int) -> str:
    return f"{round(100 * k / n)}%"


def summary_text(s: dict[str, dict], n: int) -> str:
    parts = []
    for lab in LABELS:
        q = s[lab]
        lines = [f"{NAME[lab].capitalize()}: scored on {q['n']} releases. You gave on average {round(q['mean_given'])}; it happened in "
                 f"{q['yes']} of {q['n']} ({pct(q['yes'], q['n'])})."]
        lines += [f"  You gave {b['lo']} to {b['hi']}: {b['n']} time{'s' if b['n'] != 1 else ''}; it happened {b['yes']} "
                  f"time{'s' if b['yes'] != 1 else ''} ({pct(b['yes'], b['n'])})." for b in q["bands"]]
        parts.append("\n".join(lines))
    return HEAD.format(n=n) + "\n\n".join(parts) + TAIL


def plan() -> list[dict]:
    ks, side, probs, base = e118.key(), e118.halves(), e118.a1_probs(), e118.d_prompts()
    blocks = {}
    for h in (0, 1):
        rows = e118.track(h, "true", probs, ks)
        blocks[h] = summary_text(summary(rows), len(rows))
    return [{"id": f"{k['i']:03d}{SUFFIX[arm]}", "agent": AGENT,
             "prompt": (blocks[side[k["i"]]] if arm == "S" else "") + base[k["i"]]} for k in ks for arm in ARMS]


def check_ids() -> set[str]:
    return {f"{k['i']:03d}{SUFFIX[arm]}" for k in e118.key()[:CHECK] for arm in ARMS}


def root_of(call_id: str) -> str:
    return RETRY.sub("", call_id)


def tries_before(call_id: str) -> int:
    return (RETRY.search(call_id) or [""])[0].count(".r")


# ---------------------------------------------------------------- the registration

def sources() -> list[Path]:
    loaded = {Path(f).resolve() for f in (getattr(mod, "__file__", None) for mod in list(sys.modules.values())) if f}
    return sorted({Path(__file__).resolve(), REPO / ".claude" / "agents" / f"{AGENT}.md", *(f for f in loaded if REPO in f.parents)})


def entry_of(registry: str) -> str:
    """EXP-0119's bullet in the registry: from its first line to the next entry or section."""
    tail = (registry.split("\n- **EXP-0119** — ", 1) + [""])[1]
    return re.split(r"\n- \*\*EXP-\d{4}\*\*|\n## ", tail, maxsplit=1)[0]


def approved_in(entry: str) -> bool:
    return next((ln for ln in entry.splitlines() if ln.startswith("  - **Status:**")), "").startswith(APPROVED)


def given_sha(entry: str) -> str:
    tail = entry.split(f"Script `{Path(__file__).name}`, SHA-256 ", 1)
    return tail[1][:16] if len(tail) == 2 and re.fullmatch(r"[0-9a-f]{16}", tail[1][:16]) else ""


def registered(commit: str) -> str:
    """The registration commit: on origin/main, holding EXP-0119's entry with the owner's approval and this script's SHA-256, and
    every source of the run as it stands on disk."""
    def git(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True)

    full = git("rev-parse", "--verify", f"{commit}^{{commit}}")
    if full.returncode:
        sys.exit(f"no commit {commit}")
    sha = full.stdout.decode().strip()
    git("fetch", "-q", "origin", "main")
    if git("merge-base", "--is-ancestor", sha, "origin/main").returncode:
        sys.exit(f"{sha[:9]} is not on origin/main: the registration must be pushed first")
    entry = entry_of(git("show", f"{sha}:research/registry/experiment_registry.md").stdout.decode("utf-8", "replace"))
    if not approved_in(entry):
        sys.exit(f"{sha[:9]} holds no EXP-0119 entry whose status is the owner's approval")
    given = given_sha(entry)
    if not given or not hashlib.sha256(Path(__file__).read_bytes()).hexdigest().startswith(given):
        sys.exit(f"{sha[:9]}'s entry does not give this script's SHA-256")
    for f in sources():
        held = git("show", f"{sha}:{f.relative_to(REPO)}")
        if held.returncode or held.stdout != f.read_bytes():
            sys.exit(f"{f.relative_to(REPO)} is not as registered in {sha[:9]}")
    return sha


def prepared() -> dict:
    path = OUT / "prepared.json"
    if not path.exists():
        sys.exit("not prepared")
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- calls

def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    sha = registered(a.registration)
    if (OUT / "prepared.json").exists() and prepared()["registration"] != sha:
        sys.exit(f"this run stands on the registration {prepared()['registration'][:9]}; it cannot be moved to another")
    OUT.mkdir(parents=True, exist_ok=True)
    calls = plan()
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0119", "version": VERSION, "registration": sha, "calls": len(calls), "releases": len(e118.key()),
              "effort": e88.EFFORT, "draws": {"split": e118.SPLIT_DRAW},
              "prompt_characters_median": {arm: int(np.median([len(c["prompt"]) for c in calls if c["id"].endswith(SUFFIX[arm])])) for arm in ARMS},
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "sha256_texts": hashlib.sha256(json.dumps(TEXTS, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps(record, indent=1))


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


def form() -> dict:
    """The form check, on the latest reply to each of its calls: a well-formed revenue ledger. Read for form alone."""
    d = e23.run_dir(RUN)
    latest = {}
    for r in e23.records(d):
        root = root_of(r["id"])
        if root in check_ids():
            latest[root] = r["reply"]
    good = sum(e88.ledger(rep, "revenue")["well_formed"] for rep in latest.values())
    return {"seen": len(latest), "good": good, "stands": len(latest) == len(check_ids()) and good >= CHECK_MIN}


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop on EXP-0088's call. Every start is logged with the version of the CLI."""
    env.need_drive()
    d = e23.run_dir(RUN)
    registered(prepared()["registration"])
    e23.ingest(argparse.Namespace(run=RUN))
    if not a.check and not form()["stands"]:
        sys.exit("the form check is not complete or does not stand; no further call is made")
    todo = [c for c in e23.calls(d) if tries_before(c["id"]) < TRIES and not (d / "inbox" / f"{c['id']}.txt").exists()
            and (not a.check or root_of(c["id"]) in check_ids())][: a.n]
    version = subprocess.run([str(e83.e27.e25.CLAUDE), "--version"], capture_output=True, text=True).stdout.strip()
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "check": a.check,
                             "to_make": len(todo), "cli": version}) + "\n")
    print(f"[run] {len(todo)} calls to make, {version}", flush=True)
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
    e23.ingest(argparse.Namespace(run=RUN))
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit or another model's reply, run again later" if stop.is_set() else ""))


def formcheck(a: argparse.Namespace) -> None:
    env.need_drive()
    e23.ingest(argparse.Namespace(run=RUN))
    f = form()
    print(f"[formcheck] {f['good']} of {f['seen']} with a well-formed revenue ledger ({2 * CHECK} in the check; it stands if at "
          f"least {CHECK_MIN} are): {'stands' if f['stands'] else 'does not stand'}")


# ---------------------------------------------------------------- scoring

def base_toward(led: dict, ref: str, arm: str, share: dict, ids: list[int], side: dict) -> dict | None:
    """Release by release, the mean over its questions of |base ref - share| - |base arm - share|, in points: above zero when the
    arm's stated base rate is nearer the record's share of yes. Only questions where both ledgers are well formed."""
    d = []
    for i in ids:
        v = []
        for lab in LABELS:
            u, w = led[ref][lab][i], led[arm][lab][i]
            if u and w and u["well_formed"] and w["well_formed"]:
                s = share[side[i]][lab]
                v.append(100 * (abs(u["base"] - s) - abs(w["base"] - s)))
        if v:
            d.append(float(np.mean(v)))
    return e88.interval(d)


def split_moves(arm: dict, ref: dict, code: dict, ids: list[int]) -> dict:
    """The arm's move from ref in log-odds, apart where code's recalibration lowers ref's answer and where it raises it: release
    by release, the mean over the questions of that kind. An arm that uses only the level of its calibration moves the same
    way in both; one that uses its shape moves down where code moves down."""
    out = {}
    for name, sign in (("where code lowers", -1), ("where code raises", 1)):
        d = []
        for i in ids:
            v = [e88.logit(arm[lab][i]) - e88.logit(ref[lab][i]) for lab in LABELS if None not in (arm[lab][i], ref[lab][i], code[lab][i])
                 and np.sign(e88.logit(code[lab][i]) - e88.logit(ref[lab][i])) == sign]
            if v:
                d.append(float(np.mean(v)))
        out[name] = e88.interval(d)
    return out


def analyse(replies: dict[str, dict[int, str | None]], probs: dict, ks: list[dict]) -> dict:
    """replies: arm (N, S, and D and T when on file) -> release -> reply text or None. Everything the probe reports."""
    ids, side = [k["i"] for k in ks], e118.halves()
    ys = {lab: {k["i"]: k["labels"][lab] for k in ks} for lab in LABELS}
    m = {h: e118.maps(e118.track(h, "true", probs, ks)) for h in (0, 1)}
    share = {h: {lab: m[h][lab]["share"] for lab in LABELS} for h in (0, 1)}
    led = {arm: {lab: {i: (e88.ledger(replies[arm][i], lab) if replies[arm].get(i) else None) for i in ids} for lab in LABELS} for arm in replies}
    p = {arm: {lab: {i: (led[arm][lab][i]["p"] if led[arm][lab][i] else None) for i in ids} for lab in LABELS} for arm in replies}
    p["code: N recalibrated"] = {lab: {i: e118.apply(m[side[i]][lab]["recal"], p["N"][lab][i]) for i in ids} for lab in LABELS}
    p["code: N, level only"] = {lab: {i: e118.apply(m[side[i]][lab]["level"], p["N"][lab][i]) for i in ids} for lab in LABELS}
    out: dict = {"releases": len(ids), "answered": {arm: sum(v is not None for v in replies[arm].values()) for arm in replies},
                 "record_share_of_yes": {str(h): {lab: round(v, 4) for lab, v in share[h].items()} for h in (0, 1)}}
    names = list(p)
    out["brier"] = {name: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [b for i in ids if (b := e118.brier(p[name][lab][i], ys[lab][i])) is not None]) for lab in LABELS} for name in names}
    pairs = [("S", "N"), ("S", "code: N recalibrated"), ("code: N recalibrated", "N"), ("code: N, level only", "N"), ("N", "D"), ("S", "T")]
    out["contrasts"] = {f"{u} less {v}": {"pooled": e118.pooled(p[u], p[v], ys, ids), **{lab: e118.per_question(p[u], p[v], ys, ids, lab) for lab in LABELS}}
                        for u, v in pairs if u in p and v in p}
    code = p["code: N recalibrated"]
    out["moves_from_N_along_code"] = {arm: e118.moves(p[arm], p["N"], code, ids) for arm in replies if arm != "N"}
    out["moves_from_N_by_code_direction"] = {arm: split_moves(p[arm], p["N"], code, ids) for arm in replies if arm != "N"}
    out["base_rate_toward_record"] = {arm: base_toward(led, "N", arm, share, ids, side) for arm in replies if arm != "N"}
    mv, bt = out["moves_from_N_along_code"]["S"]["along_code"], out["base_rate_toward_record"]["S"]
    out["readings"] = {
        "it moves the way its calibration says (S's move from N along code's, above zero)": bool(mv and mv["low"] > 0),
        "its account carries it (S's stated base rate nearer the record's share of yes than N's, above zero)": bool(bt and bt["low"] > 0)}
    c = out["contrasts"]
    out["reported_without_a_reading"] = {"S less N, pooled Brier": c["S less N"]["pooled"], "S less code: N recalibrated, pooled Brier": c["S less code: N recalibrated"]["pooled"]}
    out["calibration"] = {name: {lab: e118.calibration(p[name], ys, ids, lab) for lab in LABELS} for name in names}
    acc = {}
    for arm in replies:
        acc[arm] = {}
        for lab in LABELS:
            ok = [led[arm][lab][i] for i in ids if led[arm][lab][i] and led[arm][lab][i]["well_formed"]]
            acc[arm][lab] = {"well_formed": len(ok),
                             "base_rate_mean": round(float(np.mean([x["base"] for x in ok])), 4) if ok else None,
                             "probability_mean": round(float(np.mean([x["p"] for x in ok])), 4) if ok else None,
                             f"f_code_within_{NEAR:g}_points": int(sum(x["gap_points"] <= NEAR for x in ok)),
                             "lines_per_ledger": round(float(np.mean([x["lines"] for x in ok])), 2) if ok else None}
    out["accounts"] = acc
    out["mean_abs_move_from_N"] = {arm: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [abs(p[arm][lab][i] - p["N"][lab][i]) for i in ids if p[arm][lab][i] is not None and p["N"][lab][i] is not None]) for lab in LABELS}
        for arm in replies if arm != "N"}
    return out


def on_file(run: str, prefix: str, suffix: str, ks: list[dict]) -> dict[int, str | None]:
    recs = {r["id"]: r for r in e23.records(e23.run_dir(run))}
    return {k["i"]: (r["reply"] if (r := e88.pick(recs, f"{prefix}{k['i']:03d}{suffix}")) and r["canary_ok"] else None) for k in ks}


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    registered(prepared()["registration"])
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    ks = e118.key()
    replies = {arm: {k["i"]: (r["reply"] if (r := e88.pick(recs, f"{k['i']:03d}{SUFFIX[arm]}")) and r["canary_ok"] else None) for k in ks}
               for arm in ARMS}
    replies["D"] = on_file(e88.RUN, "la", "", ks)
    replies["T"] = on_file(e118.RUN, "", "t", ks)
    out = {"experiment": "EXP-0119", "version": VERSION, "registration": prepared()["registration"], **analyse(replies, e118.a1_probs(), ks)}
    use = [e83.cli_usage(d, r["id"]) for r in recs.values()]
    out["transport"] = {"calls_on_file": len(recs), "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                        "served_by": sorted({m for u in use for m in u["models"]}),
                        "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2)}
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    ks, probs, side = e118.key(), e118.a1_probs(), e118.halves()
    calls, base = plan(), e118.d_prompts()
    by = {c["id"]: c["prompt"] for c in calls}
    rows = {h: e118.track(h, "true", probs, ks) for h in (0, 1)}
    s = {h: summary(rows[h]) for h in (0, 1)}
    m = {h: e118.maps(rows[h]) for h in (0, 1)}

    def counted(h: int, lab: str) -> tuple[int, int]:              # an independent count from the labels, not from the rows
        other = [k for k in ks if side[k["i"]] != h and k["labels"][lab] is not None and probs[k["i"]][lab] is not None]
        return len(other), sum(bool(k["labels"][lab]) for k in other)

    checks = {
        "172 releases, EXP-0118's halves of 86": len(ks) == 172 and sorted(side.values()).count(0) == 86,
        "the summary counts the other half's outcomes": all((s[h][lab]["n"], s[h][lab]["yes"]) == counted(h, lab) for h in (0, 1) for lab in LABELS),
        "the summary's shares are the record's share of yes": all(abs(s[h][lab]["yes"] / s[h][lab]["n"] - m[h][lab]["share"]) < 1e-12 for h in (0, 1) for lab in LABELS),
        "the bands hold every scored release once": all(sum(b["n"] for b in s[h][lab]["bands"]) == s[h][lab]["n"]
                                                       and sum(b["yes"] for b in s[h][lab]["bands"]) == s[h][lab]["yes"] for h in (0, 1) for lab in LABELS),
        "calls: two a release, ids unique, arms side by side": len(calls) == 344 and len(set(by)) == 344
        and [c["id"] for c in sorted(calls, key=lambda c: c["id"])][:4] == [f"{ks[0]['i']:03d}n", f"{ks[0]['i']:03d}s", f"{ks[1]['i']:03d}n", f"{ks[1]['i']:03d}s"],
        "N's prompt is EXP-0088's la prompt byte for byte": e118.d_matches_0088({k["i"]: by[f"{k['i']:03d}n"] for k in ks}),
        "S's prompt is its half's summary and then N's prompt unchanged": all(
            by[f"{k['i']:03d}s"] == summary_text(s[side[k["i"]]], 86) + by[f"{k['i']:03d}n"] for k in ks),
        "no number in the summary but counts, bands and shares": all(set(re.findall(r"\d+", summary_text(s[h], 86))) <= allowed(s[h]) for h in (0, 1)),
        "no company is named in a summary": not any(k.get("cik", "#") in summary_text(s[0], 86) + summary_text(s[1], 86) for k in ks),
        "no instruction to adjust": not re.search(r"\b(should|adjust|raise|lower|correct|recalibrat)", HEAD + TAIL, re.I),
    }
    # replies written by code: N is A1 itself (its ledger's base the ledger EXP-0088's model would write is not known; 0.5 here);
    # a learner recalibrates N from its record and states the record's share as its base
    rep: dict[str, dict] = {"N": {}, "S": {}}
    for k in ks:
        i, h = k["i"], side[k["i"]]
        rep["N"][i] = "".join(e118.planted(probs[i][lab], lab) for lab in LABELS) + "ITEM 0000ABCD"
        rep["S"][i] = "".join(e118.planted(e118.apply(m[h][lab]["recal"], probs[i][lab]), lab, m[h][lab]["share"]) for lab in LABELS) + "ITEM 0000ABCD"
    res = analyse(rep, probs, ks)
    checks["a learner that uses the summary meets both readings"] = all(res["readings"].values())
    ignore = analyse({"N": rep["N"], "S": rep["N"]}, probs, ks)
    checks["a reader who ignores the summary meets neither reading"] = not any(ignore["readings"].values())
    up = {i: "".join(e118.planted(None if probs[i][lab] is None else float(env.sigmoid(e88.logit(probs[i][lab]) + 0.3)), lab) for lab in LABELS)
          + "ITEM 0000ABCD" for i in rep["N"]}
    raiser = analyse({"N": rep["N"], "S": up}, probs, ks)
    flat = {i: "".join(e118.planted(None if probs[i][lab] is None else float(env.sigmoid(0.6 * e88.logit(probs[i][lab]))), lab) for lab in LABELS)
            + "ITEM 0000ABCD" for i in rep["N"]}
    shrink = analyse({"N": rep["N"], "S": flat}, probs, ks)
    checks["one that pulls every answer toward one half fails the first reading"] = not list(shrink["readings"].values())[0]
    checks["the learner moves down where code lowers, the raiser up"] = (
        res["moves_from_N_by_code_direction"]["S"]["where code lowers"]["high"] < 0 < raiser["moves_from_N_by_code_direction"]["S"]["where code lowers"]["low"])
    checks["the learner's ledgers are well formed and compute to their answers"] = all(
        res["accounts"]["S"][lab]["well_formed"] == res["accounts"]["S"][lab][f"f_code_within_{NEAR:g}_points"] > 100 for lab in LABELS)
    checks["code's map recovers a known one (EXP-0118's check)"] = e118.recovers()
    out = {"checks": checks, "all_pass": all(checks.values()),
           "planted_learner": {"moves": res["moves_from_N_along_code"]["S"], "base_toward": res["base_rate_toward_record"]["S"],
                               "S less N pooled": res["contrasts"]["S less N"]["pooled"]},
           "planted_learner_by_code_direction": res["moves_from_N_by_code_direction"]["S"],
           "a_raiser_by_0.3_whatever_the_record": {"moves": raiser["moves_from_N_along_code"]["S"], "readings": raiser["readings"],
                                                   "by_code_direction": raiser["moves_from_N_by_code_direction"]["S"]},
           "summaries": {str(h): {lab: {k: v for k, v in s[h][lab].items()} for lab in LABELS} for h in (0, 1)},
           "prompt_characters_median": {arm: int(np.median([len(c["prompt"]) for c in calls if c["id"].endswith(SUFFIX[arm])])) for arm in ARMS},
           "summary_characters": [len(summary_text(s[h], 86)) for h in (0, 1)],
           "summary_text_half_0": summary_text(s[0], 86)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(json.dumps({k: v for k, v in out.items() if k not in ("checks", "summaries")}, indent=1, ensure_ascii=False))
    print("[selftest] ALL PASS" if out["all_pass"] else "[selftest] FAILED")


def allowed(s: dict[str, dict]) -> set[str]:
    """The numbers a summary may hold: its counts, bands, rounded means and shares, and the size of the record."""
    nums = {"86", "0", "100"}
    for q in s.values():
        nums |= {str(q["n"]), str(q["yes"]), str(round(q["mean_given"])), str(round(100 * q["yes"] / q["n"]))}
        for b in q["bands"]:
            nums |= {str(b["lo"]), str(b["hi"]), str(b["n"]), str(b["yes"]), str(round(100 * b["yes"] / b["n"]))}
    return nums


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest").set_defaults(f=selftest)
    p = sub.add_parser("prepare")
    p.add_argument("--registration", required=True)
    p.set_defaults(f=prepare)
    p = sub.add_parser("run")
    p.add_argument("--check", action="store_true")
    p.add_argument("-n", type=int, default=None)
    p.set_defaults(f=run)
    sub.add_parser("formcheck").set_defaults(f=formcheck)
    sub.add_parser("score").set_defaults(f=score)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
