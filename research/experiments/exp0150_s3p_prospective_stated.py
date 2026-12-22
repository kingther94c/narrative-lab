"""EXP-0150: S3 prospective v1. A stated calibration, sealed on EXP-0089's October and November 2026 releases.

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("Real releases: a stated calibration") and
section 16, decision 16. Owner, 2026-12-22: "好的", in answer to whether to draft this arm (no model call) and show it first.

EXP-0119 found, on S2's clean quarter, that the model uses its calibration a little when code states it: told how often what
it gave a probability to then happened, it moved its answers +0.070 [+0.044, +0.095] in log-odds along code's recalibration
(8.5% of code's move), upward only, and its stated base rates a point nearer the record; S less N -0.005 Brier [-0.010,
-0.001]. That record and its outcomes came from the same season as the releases asked. Here the record is an earlier season's
and the outcomes asked about do not yet exist.

Sample: EXP-0089's, the 172 releases whose A1 forecast S2 sealed (EXP-0048; the release after each clean one, filed 2026-10-06
to 2026-11-10). Labels: the first filings of the December 2026 quarter, about March 2027, as for EXP-0089.

Record: all 172 releases of the clean quarter (July and August 2026): A1's four probabilities (EXP-0047) and the outcomes, counted
by code in EXP-0119's form (per question, the releases scored, the mean probability given and how often the event happened, over
all and by five bands). EXP-0089's recalibration maps were fitted on the same pairs, so code and model have the same information.

Arms, on every release, one sample, ``--effort medium``, EXP-0088's account format (``la``), a release's two arms side by side:

  N   EXP-0089's ``la`` prompt unchanged, asked again the same day (as in EXP-0119: the served model's level can move from day
      to day, EXP-0131 and EXP-0135).
  S   the record counted by code, then N's prompt unchanged.

Read at sealing, with no outcome (``atseal``), as EXP-0119's readings on a new season: (1) S's move from N in log-odds, signed by
the way EXP-0089's sealed recalibration map moves N and averaged over a release's questions, has a 95% bootstrap interval over
releases above zero; (2) S's stated base rate is nearer the record's share of yes than N's (points, interval above zero).
Reported: the move apart where the map lowers N's answer and where it raises it; S against EXP-0089's ``la`` of 2026-12-06 and 07.

Scored once, when the labels exist (``score``): predictions fixed in the registry before any call.

    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py prepare --registration <commit>
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py atseal      (no outcome needed)
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py seal        (EDGAR check, forecasts file, manifest)
    conda run --no-capture-output -n nlab python research/experiments/exp0150_s3p_prospective_stated.py score --labels <file>   (about March 2027, once)
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0089_s3p_prospective_v0 as e89  # noqa: E402  (the sample, its la prompts, the sealed maps, the EDGAR rule)
import exp0118_s3p_track_record as e118  # noqa: E402  (the clean quarter's A1 and labels, the scoring pieces)
import exp0119_s3p_stated_calibration as e119  # noqa: E402  (the summary of a record, the move by the map's direction)

e88, env, e23, e83, e26 = e118.e88, e118.env, e118.e23, e118.e83, e118.e26
VERSION = "prospective-stated-v1"
OUT = env.DRIVE / "s3" / "exp0150"
RUN = "exp0150_prospective_stated"
REPO = Path(__file__).resolve().parents[2]
SEALS = REPO / "research" / "registry" / "seals"
DEADLINE = "2027-01-10"
LABELS = e88.LABELS
ARMS = ("N", "S")
SUFFIX = {"N": "n", "S": "s"}
MODEL, AGENT, TRIES = "claude-opus-5-5", e26.PM, 4
CHECK, CHECK_MIN = 6, 10
RETRY = re.compile(r"(\.r\d+)+$")
APPROVED = "  - **Status:** approved by the owner"
HEAD = ("Your track record, summarised. In the previous reporting season you answered the same four questions about the earnings "
        "releases of {n} companies. For each question below, code counted from your answers and what then happened how often the "
        "event occurred: first over every release that was scored, then by the probability you gave (0 to 100). A release is not "
        "scored on a question where the question did not apply or you gave no probability.\n\n")
TEXTS = {"head": HEAD, "tail": e119.TAIL, "bands": e119.BANDS, "format": e88.FORMAT["la"]}
assert e88.EFFORT == "medium" and AGENT == "roster-claude-opus-5-5" and e119.AGENT == AGENT


# ---------------------------------------------------------------- the record and the calls

def record_rows() -> list[dict]:
    """All 172 releases of the clean quarter: A1's probabilities and the outcomes, scored where both exist."""
    probs = e118.a1_probs()
    return [{"i": k["i"], "p": probs[k["i"]],
             "y": {lab: (None if k["labels"][lab] is None or probs[k["i"]][lab] is None else bool(k["labels"][lab])) for lab in LABELS}}
            for k in e118.key()]


def record_text() -> str:
    rows = record_rows()
    body = e119.summary_text(e119.summary(rows), len(rows))
    head119 = e119.HEAD.format(n=len(rows))
    assert body.startswith(head119)
    return HEAD.format(n=len(rows)) + body[len(head119):]


def sample() -> list[dict]:
    return e89.sample()


def n_prompts() -> dict[int, str]:
    return {r["n"]: e88.prompt_for(r["a1_prompt"], "la") for r in sample()}


def plan() -> list[dict]:
    text, base = record_text(), n_prompts()
    return [{"id": f"{r['n']:03d}{SUFFIX[arm]}", "agent": AGENT, "prompt": (text if arm == "S" else "") + base[r["n"]]}
            for r in sample() for arm in ARMS]


def check_ids() -> set[str]:
    return {f"{r['n']:03d}{SUFFIX[arm]}" for r in sample()[:CHECK] for arm in ARMS}


def root_of(call_id: str) -> str:
    return RETRY.sub("", call_id)


def tries_before(call_id: str) -> int:
    return (RETRY.search(call_id) or [""])[0].count(".r")


def sealed_maps() -> dict[str, dict]:
    """EXP-0089's recalibration maps, as sealed in its manifest (fitted on the clean quarter's A1 and labels)."""
    return json.loads((SEALS / "exp0089_manifest.json").read_text(encoding="utf-8"))["maps"]["recalibration"]


# ---------------------------------------------------------------- the registration (EXP-0119's rule)

def sources() -> list[Path]:
    loaded = {Path(f).resolve() for f in (getattr(mod, "__file__", None) for mod in list(sys.modules.values())) if f}
    return sorted({Path(__file__).resolve(), REPO / ".claude" / "agents" / f"{AGENT}.md", SEALS / "exp0089_manifest.json",
                   *(f for f in loaded if REPO in f.parents)})


def entry_of(registry: str) -> str:
    tail = (registry.split("\n- **EXP-0150** — ", 1) + [""])[1]
    return re.split(r"\n- \*\*EXP-\d{4}", tail, maxsplit=1)[0].split("\n## ", 1)[0]


def approved_in(entry: str) -> bool:
    return next((ln for ln in entry.splitlines() if ln.startswith("  - **Status:**")), "").startswith(APPROVED)


def given_sha(entry: str) -> str:
    tail = entry.split(f"Script `{Path(__file__).name}`, SHA-256 ", 1)
    return tail[1][:16] if len(tail) == 2 and re.fullmatch(r"[0-9a-f]{16}", tail[1][:16]) else ""


def registered(commit: str) -> str:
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
        sys.exit(f"{sha[:9]} holds no EXP-0150 entry whose status is the owner's approval")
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
    if dt.date.today().isoformat() >= DEADLINE:
        sys.exit(f"past the sealing deadline {DEADLINE}")
    sha = registered(a.registration)
    if (OUT / "prepared.json").exists() and prepared()["registration"] != sha:
        sys.exit(f"this run stands on the registration {prepared()['registration'][:9]}; it cannot be moved to another")
    OUT.mkdir(parents=True, exist_ok=True)
    calls = plan()
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0150", "version": VERSION, "registration": sha, "calls": len(calls), "releases": len(sample()),
              "effort": e88.EFFORT, "record_text_sha256": hashlib.sha256(record_text().encode()).hexdigest(),
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "sha256_texts": hashlib.sha256(json.dumps(TEXTS, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps(record, indent=1))


def set_aside(d: Path, call_id: str) -> str | None:
    served = e83.cli_usage(d, call_id)["models"]
    if served == [MODEL]:
        return None
    for end in (".txt", ".usage.json"):
        (d / "inbox" / f"{call_id}{end}").unlink(missing_ok=True)
    k = len(list((d / "cli").glob(f"{call_id}.other-*.json")))
    (d / "cli" / f"{call_id}.json").rename(d / "cli" / f"{call_id}.other-{k}.json")
    return f"{call_id} error: served by {served}; set aside, the next run asks again"


def form() -> dict:
    d = e23.run_dir(RUN)
    latest = {}
    for r in e23.records(d):
        root = root_of(r["id"])
        if root in check_ids():
            latest[root] = r["reply"]
    good = sum(e88.ledger(rep, "revenue")["well_formed"] for rep in latest.values())
    return {"seen": len(latest), "good": good, "stands": len(latest) == len(check_ids()) and good >= CHECK_MIN}


def run(a: argparse.Namespace) -> None:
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


def replies() -> dict[str, dict[int, str | None]]:
    """Arm -> release -> the reply of record (the first with its canary), for N and S, and EXP-0089's la beside them."""
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    rows = sample()
    out = {arm: {r["n"]: (x["reply"] if (x := e88.pick(recs, f"{r['n']:03d}{SUFFIX[arm]}")) and x["canary_ok"] else None) for r in rows}
           for arm in ARMS}
    old = {r["id"]: r for r in e23.records(e23.run_dir(e89.RUN))}
    out["la (EXP-0089)"] = {r["n"]: (x["reply"] if (x := e88.pick(old, f"la{r['n']:03d}")) and x["canary_ok"] else None) for r in rows}
    return out


# ---------------------------------------------------------------- what can be read with no outcome

def probabilities(reps: dict[str, dict[int, str | None]], ids: list[int]) -> tuple[dict, dict]:
    led = {arm: {lab: {i: (e88.ledger(reps[arm][i], lab) if reps[arm].get(i) else None) for i in ids} for lab in LABELS} for arm in reps}
    p = {arm: {lab: {i: (led[arm][lab][i]["p"] if led[arm][lab][i] else None) for i in ids} for lab in LABELS} for arm in reps}
    m = sealed_maps()
    p["code: N recalibrated (EXP-0089's map)"] = {lab: {i: (None if p["N"][lab][i] is None else e89.apply_map(p["N"][lab][i], m[lab])) for i in ids}
                                                 for lab in LABELS}
    return led, p


def base_toward(led: dict, arm: str, share: dict[str, float], ids: list[int]) -> dict | None:
    d = []
    for i in ids:
        v = [100 * (abs(u["base"] - share[lab]) - abs(w["base"] - share[lab])) for lab in LABELS
             if (u := led["N"][lab][i]) and (w := led[arm][lab][i]) and u["well_formed"] and w["well_formed"]]
        if v:
            d.append(float(np.mean(v)))
    return e88.interval(d)


def at_seal(reps: dict[str, dict[int, str | None]], ids: list[int]) -> dict:
    led, p = probabilities(reps, ids)
    s = e119.summary(record_rows())
    share = {lab: s[lab]["yes"] / s[lab]["n"] for lab in LABELS}
    code = p["code: N recalibrated (EXP-0089's map)"]
    out: dict = {"releases": len(ids), "answered": {arm: sum(v is not None for v in reps[arm].values()) for arm in reps},
                 "record_share_of_yes": {lab: round(v, 4) for lab, v in share.items()}}
    out["moves_from_N_along_the_map"] = {arm: e118.moves(p[arm], p["N"], code, ids) for arm in reps if arm != "N"}
    out["moves_from_N_by_the_map_direction"] = {arm: e119.split_moves(p[arm], p["N"], code, ids) for arm in reps if arm != "N"}
    out["base_rate_toward_record"] = {arm: base_toward(led, arm, share, ids) for arm in reps if arm != "N"}
    mv, bt = out["moves_from_N_along_the_map"]["S"]["along_code"], out["base_rate_toward_record"]["S"]
    out["readings"] = {"(1) S moves the way the stated calibration says (along EXP-0089's map, above zero)": bool(mv and mv["low"] > 0),
                       "(2) its account carries it (base rate nearer the record's share of yes, above zero)": bool(bt and bt["low"] > 0)}
    out["accounts"] = {arm: {lab: {"well_formed": len(ok := [x for i in ids if (x := led[arm][lab][i]) and x["well_formed"]]),
                                   "base_rate_mean": round(float(np.mean([x["base"] for x in ok])), 4) if ok else None,
                                   "probability_mean": round(float(np.mean([x["p"] for x in ok])), 4) if ok else None,
                                   f"f_code_within_{e88.NEAR:g}_points": int(sum(x["gap_points"] <= e88.NEAR for x in ok))}
                             for lab in LABELS} for arm in reps}
    out["mean_abs_move_from_N"] = {arm: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [abs(p[arm][lab][i] - p["N"][lab][i]) for i in ids if p[arm][lab][i] is not None and p["N"][lab][i] is not None]) for lab in LABELS}
        for arm in reps if arm != "N"}
    return out


def atseal(a: argparse.Namespace) -> None:
    env.need_drive()
    registered(prepared()["registration"])
    reps, ids = replies(), [r["n"] for r in sample()]
    out = {"experiment": "EXP-0150", "version": VERSION, "registration": prepared()["registration"], **at_seal(reps, ids)}
    d = e23.run_dir(RUN)
    use = [e83.cli_usage(d, r["id"]) for r in e23.records(d)]
    out["transport"] = {"calls_on_file": len(use), "canary_failures": sum(not r["canary_ok"] for r in e23.records(d)),
                        "served_by": sorted({m for u in use for m in u["models"]}),
                        "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2)}
    (OUT / "atseal.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- sealing (EXP-0089's rule)

def seal(a: argparse.Namespace) -> None:
    env.need_drive()
    import exp0048_s2_prospective as e48  # noqa: PLC0415  (its EDGAR check; needs EDGAR_IDENTITY)
    if not os.environ.get("EDGAR_IDENTITY"):
        sys.exit("EDGAR_IDENTITY is not set")
    now = dt.datetime.now(dt.timezone.utc)
    if now.date().isoformat() >= DEADLINE:
        sys.exit(f"past the sealing deadline {DEADLINE}")
    registered(prepared()["registration"])
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    dropped, out = [], []
    for r in sample():
        later = e48.later_earnings_8k(r["cik"], r["release_date"])
        if later:
            dropped.append({"episode": r["episode"], "symbol": r["symbol"], "later_8k": later})
            continue
        for arm in ARMS:
            x = e88.pick(recs, f"{r['n']:03d}{SUFFIX[arm]}")
            if x is not None and x["canary_ok"]:
                out.append({"id": f"{r['n']:03d}{SUFFIX[arm]}", "arm": arm, "n": r["n"], "episode": r["episode"], "cik": r["cik"],
                            "symbol": r["symbol"], "release_date": r["release_date"], "record_id": x["id"],
                            "reply_sha256": hashlib.sha256(x["reply"].encode()).hexdigest(), "reply": x["reply"]})
    fpath = OUT / "forecasts.jsonl"
    fpath.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    manifest = {"experiment": "EXP-0150", "version": VERSION, "registration": prepared()["registration"],
                "sealed_utc": now.isoformat(timespec="seconds"), "forecasts": len(out),
                "by_arm": {arm: sum(r["arm"] == arm for r in out) for arm in ARMS}, "releases": len({r["episode"] for r in out}),
                "dropped_for_later_release": dropped,
                "forecasts_file_sha256": hashlib.sha256(fpath.read_bytes()).hexdigest(),
                "calls_file_sha256": hashlib.sha256((OUT / "calls.jsonl").read_bytes()).hexdigest(),
                "record_text_sha256": hashlib.sha256(record_text().encode()).hexdigest(),
                "record_counts": e119.summary(record_rows()),
                "exp0089_manifest_sha256": hashlib.sha256((SEALS / "exp0089_manifest.json").read_bytes()).hexdigest(),
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "per_forecast": [{"id": r["id"], "episode": r["episode"], "reply_sha256": r["reply_sha256"]} for r in out]}
    (SEALS / "exp0150_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in manifest.items() if k not in ("per_forecast", "record_counts")}, indent=2))
    print(f"commit and push {SEALS / 'exp0150_manifest.json'} before {DEADLINE} and before any of these companies reports again (the owner's word)")


# ---------------------------------------------------------------- scoring, once, when the labels exist

def scored(reps: dict[str, dict[int, str | None]], ids: list[int], episodes: dict[int, str], labels: dict) -> dict:
    _, p = probabilities(reps, ids)
    ys = {lab: {i: labels.get(episodes[i], {}).get(lab) for i in ids} for lab in LABELS}
    out: dict = {"releases": len(ids), "yes_share": {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [float(bool(y)) for y in ys[lab].values() if y is not None]) for lab in LABELS}}
    out["brier"] = {name: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [b for i in ids if (b := e118.brier(p[name][lab][i], ys[lab][i])) is not None]) for lab in LABELS} for name in p}
    pairs = [("S", "N"), ("S", "code: N recalibrated (EXP-0089's map)"), ("code: N recalibrated (EXP-0089's map)", "N"), ("S", "la (EXP-0089)"),
             ("N", "la (EXP-0089)")]
    out["contrasts"] = {f"{u} less {v}": {"pooled": e118.pooled(p[u], p[v], ys, ids), **{lab: e118.per_question(p[u], p[v], ys, ids, lab) for lab in LABELS}}
                        for u, v in pairs if u in p and v in p}
    c = out["contrasts"]
    out["predictions"] = {
        "1. S lowers Brier against N, pooled (interval below zero)": bool(c["S less N"]["pooled"] and c["S less N"]["pooled"]["high"] < 0),
        "2. code's map does at least as well as S, pooled (S less code: mean at or above zero)": bool(
            c["S less code: N recalibrated (EXP-0089's map)"]["pooled"] and c["S less code: N recalibrated (EXP-0089's map)"]["pooled"]["mean"] >= 0)}
    out["calibration"] = {name: {lab: e118.calibration(p[name], ys, ids, lab) for lab in LABELS} for name in p}
    return out


def score(a: argparse.Namespace) -> None:
    """``--labels``: EXP-0089's labels file {episode: {revenue, gross_margin, operating_margin, net_income}}. Only sealed forecasts
    are scored: the file written by ``seal`` is read and checked against the manifest."""
    env.need_drive()
    labels = json.loads(Path(a.labels).read_text(encoding="utf-8"))
    manifest = json.loads((SEALS / "exp0150_manifest.json").read_text(encoding="utf-8"))
    assert hashlib.sha256((OUT / "forecasts.jsonl").read_bytes()).hexdigest() == manifest["forecasts_file_sha256"], "the forecasts file is not the sealed one"
    sealed = [json.loads(line) for line in open(OUT / "forecasts.jsonl", encoding="utf-8")]
    rows = [r for r in sample() if any(s["episode"] == r["episode"] for s in sealed)]
    ids = [r["n"] for r in rows]
    reps = {arm: {i: next((s["reply"] for s in sealed if s["n"] == i and s["arm"] == arm), None) for i in ids} for arm in ARMS}
    la89 = {x["episode"]: x["reply"] for x in map(json.loads, open(e89.OUT / "forecasts.jsonl", encoding="utf-8")) if x["arm"] == "la"}
    reps["la (EXP-0089)"] = {r["n"]: la89.get(r["episode"]) for r in rows}
    out = {"experiment": "EXP-0150", "labels_file_sha256": hashlib.sha256(Path(a.labels).read_bytes()).hexdigest(),
           **scored(reps, ids, {r["n"]: r["episode"] for r in rows}, labels)}
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    rows, calls, base = sample(), plan(), n_prompts()
    by = {c["id"]: c["prompt"] for c in calls}
    rec, text = record_rows(), record_text()
    s = e119.summary(rec)
    held89 = {c["id"]: c["prompt"] for c in map(json.loads, open(e89.OUT / "calls.jsonl", encoding="utf-8"))}
    m = sealed_maps()
    ks = e118.key()
    checks = {
        "172 releases, EXP-0089's sample": len(rows) == 172 and [r["n"] for r in rows] == sorted(r["n"] for r in rows),
        "the record is the clean quarter's 172 releases": len(rec) == 172 and {r["i"] for r in rec} == {k["i"] for k in ks},
        "the record's counts are the pairs EXP-0089's maps were fitted on": all(s[lab]["n"] == m[lab]["n"] for lab in LABELS),
        "no release of the sample is in the record": not ({r["cik"] + r["release_date"] for r in rows} & {k["cik"] + k["quarter_end"] for k in ks}),
        "calls: two a release, ids unique": len(calls) == 344 and len(set(by)) == 344,
        "N's prompt is EXP-0089's la prompt byte for byte": all(by[f"{r['n']:03d}n"] == held89[f"la{r['n']:03d}"] for r in rows),
        "S's prompt is the record and then N's prompt": all(by[f"{r['n']:03d}s"] == text + base[r["n"]] for r in rows),
        "the record's text is EXP-0119's form with this season's head": text.startswith(HEAD.format(n=172)) and text.endswith(e119.TAIL)
        and "Revenue: scored on 172 releases." in text,
        "no number in the record but counts, bands and shares": set(re.findall(r"\d+", text)) <= e119.allowed(s) | {"172"},
        "no company is named and no instruction given": not any(r["cik"] in text or r["symbol"] in text.split() for r in rows)
        and not re.search(r"\b(should|adjust|raise|lower|correct|recalibrat)", HEAD + e119.TAIL, re.I),
        "the sealed maps are EXP-0089's manifest's": hashlib.sha256((SEALS / "exp0089_manifest.json").read_bytes()).hexdigest()
        == json.loads((SEALS / "prospective_index.json").read_text())["sha256"]["exp0089_manifest.json"],
    }
    # replies written by code: N is S2's sealed A1 under a stated base of 0.5; a learner applies EXP-0089's map and states the share
    ids = [r["n"] for r in rows]
    a1 = {r["n"]: {lab: e88.prob(r["a1_reply"], lab) for lab in LABELS} for r in rows}
    share = {lab: s[lab]["yes"] / s[lab]["n"] for lab in LABELS}
    n_rep = {i: "".join(e118.planted(a1[i][lab], lab) for lab in LABELS) + "ITEM 0000ABCD" for i in ids}
    s_rep = {i: "".join(e118.planted(None if a1[i][lab] is None else e89.apply_map(a1[i][lab], m[lab]), lab, share[lab]) for lab in LABELS)
             + "ITEM 0000ABCD" for i in ids}
    good = at_seal({"N": n_rep, "S": s_rep}, ids)
    none = at_seal({"N": n_rep, "S": n_rep}, ids)
    checks["a learner that uses the record meets both readings at sealing"] = all(good["readings"].values())
    checks["a reader who ignores it meets neither"] = not any(none["readings"].values())
    # scoring on invented labels: outcomes drawn from the learner's own probabilities, so the learner should score better
    rng = np.random.default_rng(1)
    eps = {r["n"]: r["episode"] for r in rows}
    fake = {eps[i]: {lab: (None if a1[i][lab] is None else bool(rng.random() < e89.apply_map(a1[i][lab], m[lab]))) for lab in LABELS} for i in ids}
    sc_ = scored({"N": n_rep, "S": s_rep}, ids, eps, fake)
    checks["scoring on invented labels drawn from the learner favours it"] = list(sc_["predictions"].values())[0]
    checks["the sealing deadline is ahead"] = dt.date.today().isoformat() < DEADLINE
    out = {"checks": checks, "all_pass": all(checks.values()),
           "planted_learner_at_seal": {"moves": good["moves_from_N_along_the_map"]["S"], "base_toward": good["base_rate_toward_record"]["S"]},
           "record_counts": s, "record_text": text,
           "prompt_characters_median": {arm: int(np.median([len(c["prompt"]) for c in calls if c["id"].endswith(SUFFIX[arm])])) for arm in ARMS},
           "release_dates": [min(r["release_date"] for r in rows), max(r["release_date"] for r in rows)]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(json.dumps({k: v for k, v in out.items() if k not in ("checks", "record_counts")}, indent=1, ensure_ascii=False))
    print("[selftest] ALL PASS" if out["all_pass"] else "[selftest] FAILED")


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
    sub.add_parser("atseal").set_defaults(f=atseal)
    sub.add_parser("seal").set_defaults(f=seal)
    p = sub.add_parser("score")
    p.add_argument("--labels", required=True)
    p.set_defaults(f=score)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
