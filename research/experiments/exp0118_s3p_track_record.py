"""EXP-0118: does the model learn from its own track record on real releases? Development probe on S2's clean quarter (sub-study S3).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("Real releases: learning from a track
record"). Owner, 2026-12-12: "好的，都做吧", in answer to whether to draft this probe (no model call) and pull ForecastBench.

EXP-0116 showed, in generated worlds, that the model learns from how past cases ended. On real releases EXP-0088 found its
probabilities too low and too near one half (the outcome's log-odds on A1's have slopes of 1.4 to 1.8 and positive levels),
and its stated base rate below the share of yes on every question. The facts computed by code in every prompt already give
the base rates of thousands of past episodes; what the model has never seen is how its own forecasts turned out. This probe
gives it that, and nothing else.

Items: the 172 releases of July and August 2026 that S2's EXP-0047 asked (training and development companies; the model's
knowledge ends in June 2026; labels from the September quarter's first filings). They are split once, by a fixed draw, into
two halves of 86 releases. A release's track record is the other half: for each of those 86 releases, the four probabilities
that A1 (EXP-0047's run, the same model and definition, effort medium) gave and what happened. So no release sees its own
outcome, and every release is a test item.

Arms, on every release, one sample, ``--effort medium``, EXP-0088's account format (``la``: the four probabilities, then a
ledger for each):

  D   no track record: EXP-0088's ``la`` replies, already on file (asked 2026-12-03 and 06). Not asked again.
  T   the track record, then the prompt of D unchanged.
  TX  the same track record with every outcome turned (yes for no and no for yes), then the prompt of D unchanged.

Code given the same track record (no call): a logistic recalibration of D's probabilities, fitted per question on the 86
pairs of A1's probability and the outcome; and the share of yes in the track record as a forecast.

What is read is fixed in the registry before the first call. Brier and readout per question and pooled over the four
questions of a release, paired by release, 95% bootstrap intervals over releases (EXP-0082's). Two readings: the model
moves its answers the way its record says, if T's move from D in log-odds, signed by the way code's recalibration of D
moves, is above zero (EXP-0115's measure); and it follows the outcomes, if TX less T in pooled Brier is above zero. Whether
the record helps (T less D in Brier) and T against code are reported with their intervals and no reading: the self-test's
learner, which recalibrates exactly as code does, gains 0.010 [-0.021, +0.001], so 172 releases cannot show a gain of the
size there is to have. The account: under each arm, the stated base rate beside the share of yes in the track record, and
how often the ledger computes to within 5 points of the answer (EXP-0088's rule).

Limits, said before any call. The track record comes from the same reporting season as the test release, so it carries
that season's common state (how many companies beat), which a track record from an earlier season would not; code given the
same record carries it too, and the comparison with code is on equal information. One quarter, 172 releases, outcomes known
to the experimenter: development evidence for an arm to be sealed on the next quarter, not a test of skill.

    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py prepare --registration <commit>
    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0118_s3p_track_record.py score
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
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0088_s3p_ledger_dev as e88  # noqa: E402  (the releases, the account format, the call and the reading of a ledger)

env, sc, e23, e83, e47, e26 = e88.env, e88.sc, e88.e23, e88.e83, e88.e47, e88.e26
VERSION = "track-record-v0"
OUT = env.DRIVE / "s3" / "exp0118"
RUN = "exp0118_track"
REPO = Path(__file__).resolve().parents[2]
LABELS = e88.LABELS
SPLIT_DRAW, ORDER_DRAW = 20261801, 20261802
ARMS = ("T", "TX")                                   # asked here; D is EXP-0088's la, on file
SUFFIX = {"T": "t", "TX": "x"}                        # ids 000t, 000x, 001t ...: a release's two arms run side by side
MODEL, AGENT, TRIES = "claude-opus-5-5", e26.PM, 4
CHECK = 6                                            # releases in the form check: 12 calls
CHECK_MIN = 10                                       # of the 12, with a well-formed revenue ledger
NEAR = e88.NEAR
RETRY = re.compile(r"(\.r\d+)+$")
APPROVED = "  - **Status:** approved by the owner"     # how the entry's status line must begin before any call
NAME = {"revenue": "revenue", "gross_margin": "gross margin", "operating_margin": "operating margin", "net_income": "net income"}
HEAD = ("Your track record. Before this task you answered the same four questions about the earnings releases of {n} other "
        "companies from the same reporting season. Below is each probability you gave (0 to 100) and what then happened: yes or "
        "no, or not scored where the question did not apply or you gave no probability. The companies are not named and appear "
        "in no particular order.\n\n")
TAIL = "\n\nThe task follows.\n\n"
TEXTS = {"head": HEAD, "tail": TAIL, "format": e88.FORMAT["la"]}
assert e88.EFFORT == "medium" and AGENT == "roster-claude-opus-5-5"


# ---------------------------------------------------------------- items, halves and track records

def key() -> list[dict]:
    return e88.key()


def halves() -> dict[int, int]:
    """Release index -> half (0 or 1), 86 each, by a fixed draw."""
    ids = [k["i"] for k in key()]
    perm = np.random.default_rng(SPLIT_DRAW).permutation(len(ids))
    return {ids[j]: int(r >= len(ids) // 2) for r, j in enumerate(perm)}


def a1_probs() -> dict[int, dict]:
    """A1's four probabilities on every release, from EXP-0047's replies of record (S2's files, read only)."""
    recs = {r["id"]: r for r in e23.records(e88.S2_ROOT / e47.RUN) if r["canary_ok"]}
    out = {}
    for k in key():
        r = recs.get(f"a{k['i']:03d}")
        out[k["i"]] = {lab: (e88.prob(r["reply"], lab) if r else None) for lab in LABELS}
    return out


def track(half: int, how: str, probs: dict | None = None, ks: list[dict] | None = None) -> list[dict]:
    """The track record shown to the releases of a half: the other half's releases, in a fixed order, with A1's probability and
    the outcome (turned if how is "turned") for each question."""
    probs, ks = probs or a1_probs(), ks or key()
    side = halves()
    rows = [k for k in ks if side[k["i"]] != half]
    order = np.random.default_rng(ORDER_DRAW + half).permutation(len(rows))
    out = []
    for j in order:
        k = rows[j]
        ys = {}
        for lab in LABELS:
            y, p = k["labels"][lab], probs[k["i"]][lab]
            ys[lab] = None if (y is None or p is None) else (bool(y) if how == "true" else not bool(y))
        out.append({"i": k["i"], "p": probs[k["i"]], "y": ys})
    return out


def word(p: float | None, y) -> str:
    return "no probability, not scored" if p is None else f"{round(100 * p)}, " + ("not scored" if y is None else "yes" if y else "no")


def track_text(rows: list[dict]) -> str:
    lines = [f"Company {n}: " + "; ".join(f"{NAME[lab]} {word(r['p'][lab], r['y'][lab])}" for lab in LABELS) + "."
             for n, r in enumerate(rows, 1)]
    return HEAD.format(n=len(rows)) + "\n".join(lines) + TAIL


def d_prompts() -> dict[int, str]:
    """D's prompts, rebuilt as EXP-0088 built them: A1's prompt with the account format."""
    a1 = e88.a1_prompts()
    return {k["i"]: e88.prompt_for(a1[k["i"]], "la") for k in key()}


def plan() -> list[dict]:
    ks, side, probs, base = key(), halves(), a1_probs(), d_prompts()
    blocks = {(h, how): track_text(track(h, how, probs, ks)) for h in (0, 1) for how in ("true", "turned")}
    return [{"id": f"{k['i']:03d}{SUFFIX[arm]}", "agent": AGENT,
             "prompt": blocks[(side[k["i"]], "true" if arm == "T" else "turned")] + base[k["i"]]} for k in ks for arm in ARMS]


def check_ids() -> set[str]:
    return {f"{k['i']:03d}{SUFFIX[arm]}" for k in key()[:CHECK] for arm in ARMS}


def root_of(call_id: str) -> str:
    return RETRY.sub("", call_id)


def tries_before(call_id: str) -> int:
    return (RETRY.search(call_id) or [""])[0].count(".r")


# ---------------------------------------------------------------- the registration

def sources() -> list[Path]:
    loaded = {Path(f).resolve() for f in (getattr(mod, "__file__", None) for mod in list(sys.modules.values())) if f}
    return sorted({Path(__file__).resolve(), REPO / ".claude" / "agents" / f"{AGENT}.md", *(f for f in loaded if REPO in f.parents)})


def entry_of(registry: str) -> str:
    """EXP-0118's bullet in the registry: from its first line to the next entry or section."""
    tail = (registry.split("\n- **EXP-0118** — ", 1) + [""])[1]
    return re.split(r"\n- \*\*EXP-\d{4}\*\*|\n## ", tail, maxsplit=1)[0]


def approved_in(entry: str) -> bool:
    return next((ln for ln in entry.splitlines() if ln.startswith("  - **Status:**")), "").startswith(APPROVED)


def given_sha(entry: str) -> str:
    tail = entry.split(f"Script `{Path(__file__).name}`, SHA-256 ", 1)
    return tail[1][:16] if len(tail) == 2 and re.fullmatch(r"[0-9a-f]{16}", tail[1][:16]) else ""


def registered(commit: str) -> str:
    """The registration commit: on origin/main, holding EXP-0118's entry with the owner's approval and this script's SHA-256, and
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
        sys.exit(f"{sha[:9]} holds no EXP-0118 entry whose status is the owner's approval")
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
    record = {"experiment": "EXP-0118", "version": VERSION, "registration": sha, "calls": len(calls), "releases": len(key()),
              "effort": e88.EFFORT, "draws": {"split": SPLIT_DRAW, "order": ORDER_DRAW},
              "prompt_characters_median": int(np.median([len(c["prompt"]) for c in calls])),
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


# ---------------------------------------------------------------- code given the same track record

def fit_logistic(x: np.ndarray, y: np.ndarray, slope: bool = True, ridge: float = 1e-3) -> tuple[float, float]:
    """Maximum likelihood of y on a + b x (b fixed at 1 if not slope), with a small ridge for stability; Newton's method."""
    a, b = 0.0, 1.0
    for _ in range(100):
        z = a + b * x
        p = 1 / (1 + np.exp(-np.clip(z, -30, 30)))
        w = p * (1 - p)
        if slope:
            g = np.array([np.sum(y - p) - ridge * a, np.sum((y - p) * x) - ridge * (b - 1)])
            h = np.array([[np.sum(w) + ridge, np.sum(w * x)], [np.sum(w * x), np.sum(w * x * x) + ridge]])
            step = np.linalg.solve(h, g)
            a, b = a + step[0], b + step[1]
        else:
            step = (np.sum(y - p) - ridge * a) / (np.sum(w) + ridge)
            a += step
            step = np.array([step])
        if np.max(np.abs(step)) < 1e-10:
            break
    return float(a), float(b)


def maps(rows: list[dict]) -> dict[str, dict]:
    """Per question, from a track record: the recalibration (level and slope), the level alone, and the share of yes."""
    out = {}
    for lab in LABELS:
        pairs = [(e88.logit(r["p"][lab]), float(r["y"][lab])) for r in rows if r["y"][lab] is not None]
        x, y = np.array([p for p, _ in pairs]), np.array([v for _, v in pairs])
        out[lab] = {"n": len(pairs), "recal": fit_logistic(x, y), "level": fit_logistic(x, y, slope=False),
                    "share": float(y.mean()), "mean_p": float(np.mean(1 / (1 + np.exp(-x))))}
    return out


def apply(m: tuple[float, float], p: float | None) -> float | None:
    return None if p is None else float(env.sigmoid(m[0] + m[1] * e88.logit(p)))


# ---------------------------------------------------------------- scoring

def brier(p: float | None, y) -> float | None:
    return None if p is None or y is None else (p - float(bool(y))) ** 2


def pooled(arm_a: dict, arm_b: dict, ys: dict, ids: list[int]) -> dict | None:
    """Release by release, the mean Brier over the questions scored in both arms, a less b; bootstrap over releases."""
    d = []
    for i in ids:
        both = [(brier(arm_a[lab][i], ys[lab][i]), brier(arm_b[lab][i], ys[lab][i])) for lab in LABELS]
        both = [(u, v) for u, v in both if u is not None and v is not None]
        if both:
            d.append(float(np.mean([u - v for u, v in both])))
    return e88.interval(d)


def per_question(arm_a: dict, arm_b: dict, ys: dict, ids: list[int], lab: str) -> dict | None:
    return e88.interval([brier(arm_a[lab][i], ys[lab][i]) - brier(arm_b[lab][i], ys[lab][i]) for i in ids
                         if None not in (brier(arm_a[lab][i], ys[lab][i]), brier(arm_b[lab][i], ys[lab][i]))])


def calibration(p: dict, ys: dict, ids: list[int], lab: str) -> dict:
    pairs = [(e88.logit(p[lab][i]), float(bool(ys[lab][i]))) for i in ids if p[lab][i] is not None and ys[lab][i] is not None]
    if len(pairs) < 20:
        return {"n": len(pairs)}
    a, b = fit_logistic(np.array([x for x, _ in pairs]), np.array([y for _, y in pairs]), ridge=1e-6)
    return {"n": len(pairs), "level": round(a, 3), "slope": round(b, 3), "mean_p": round(float(np.mean([env.sigmoid(x) for x, _ in pairs])), 4),
            "share_yes": round(float(np.mean([y for _, y in pairs])), 4)}


def moves(arm: dict, d: dict, code: dict, ids: list[int]) -> dict:
    """How far an arm moves from D in log-odds, signed by the way code's recalibration of D moves (EXP-0115's measure): release
    by release, the mean over its questions of sign(code's move) times the arm's move. Beside it, code's own mean move."""
    along, size = [], []
    for i in ids:
        v = [(np.sign(e88.logit(code[lab][i]) - e88.logit(d[lab][i])) * (e88.logit(arm[lab][i]) - e88.logit(d[lab][i])),
              abs(e88.logit(code[lab][i]) - e88.logit(d[lab][i]))) for lab in LABELS if None not in (arm[lab][i], d[lab][i], code[lab][i])]
        if v:
            along.append(float(np.mean([a for a, _ in v])))
            size.append(float(np.mean([s for _, s in v])))
    return {"along_code": e88.interval(along), "code_moves": round(float(np.mean(size)), 4) if size else None,
            "share_of_code_move": round(float(np.mean(along) / np.mean(size)), 3) if size and np.mean(size) else None}


def analyse(replies: dict[str, dict[int, str | None]], probs: dict, ks: list[dict]) -> dict:
    """replies: arm (D, T, TX) -> release -> reply text or None. Everything the probe reports, from replies and labels."""
    ids, side = [k["i"] for k in ks], halves()
    ys = {lab: {k["i"]: k["labels"][lab] for k in ks} for lab in LABELS}
    m = {h: maps(track(h, "true", probs, ks)) for h in (0, 1)}
    led = {arm: {lab: {i: (e88.ledger(replies[arm][i], lab) if replies[arm].get(i) else None) for i in ids} for lab in LABELS} for arm in replies}
    p = {arm: {lab: {i: (led[arm][lab][i]["p"] if led[arm][lab][i] else None) for i in ids} for lab in LABELS} for arm in replies}
    p["code: D recalibrated"] = {lab: {i: apply(m[side[i]][lab]["recal"], p["D"][lab][i]) for i in ids} for lab in LABELS}
    p["code: D, level only"] = {lab: {i: apply(m[side[i]][lab]["level"], p["D"][lab][i]) for i in ids} for lab in LABELS}
    p["code: share of yes"] = {lab: {i: (m[side[i]][lab]["share"] if p["D"][lab][i] is not None else None) for i in ids} for lab in LABELS}
    out: dict = {"releases": len(ids), "answered": {arm: sum(v is not None for v in replies[arm].values()) for arm in replies},
                 "track_records": {str(h): {lab: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m[h][lab].items() if k in ("n", "share", "mean_p")}
                                            for lab in LABELS} for h in (0, 1)}}
    names = list(p)
    out["brier"] = {name: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [b for i in ids if (b := brier(p[name][lab][i], ys[lab][i])) is not None]) for lab in LABELS} for name in names}
    pairs = [("T", "D"), ("TX", "D"), ("TX", "T"), ("T", "code: D recalibrated"), ("code: D recalibrated", "D"),
             ("code: D, level only", "D"), ("T", "code: share of yes")]
    out["contrasts"] = {f"{u} less {v}": {"pooled": pooled(p[u], p[v], ys, ids), **{lab: per_question(p[u], p[v], ys, ids, lab) for lab in LABELS}}
                        for u, v in pairs if u in p and v in p}
    c = out["contrasts"]
    out["moves"] = {arm: moves(p[arm], p["D"], p["code: D recalibrated"], ids) for arm in replies if arm != "D"}
    out["readings"] = {
        "it moves the way its record says (T's move along code's, above zero)": bool(out["moves"]["T"]["along_code"] and out["moves"]["T"]["along_code"]["low"] > 0),
        "it follows the outcomes (TX less T, pooled Brier, above zero)": bool(c["TX less T"]["pooled"] and c["TX less T"]["pooled"]["low"] > 0)}
    out["reported_without_a_reading"] = {"T less D, pooled Brier": c["T less D"]["pooled"], "T less code: D recalibrated, pooled Brier": c["T less code: D recalibrated"]["pooled"]}
    out["calibration"] = {name: {lab: calibration(p[name], ys, ids, lab) for lab in LABELS} for name in names}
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
    out["mean_abs_move_from_D"] = {arm: {lab: (lambda v: round(float(np.mean(v)), 4) if v else None)(
        [abs(p[arm][lab][i] - p["D"][lab][i]) for i in ids if p[arm][lab][i] is not None and p["D"][lab][i] is not None]) for lab in LABELS}
        for arm in replies if arm != "D"}
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    registered(prepared()["registration"])
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    d88 = {r["id"]: r for r in e23.records(e23.run_dir(e88.RUN))}
    ks = key()
    replies = {"D": {k["i"]: (r["reply"] if (r := e88.pick(d88, f"la{k['i']:03d}")) and r["canary_ok"] else None) for k in ks}}
    for arm in ARMS:
        replies[arm] = {k["i"]: (r["reply"] if (r := e88.pick(recs, f"{k['i']:03d}{SUFFIX[arm]}")) and r["canary_ok"] else None) for k in ks}
    out = {"experiment": "EXP-0118", "version": VERSION, "registration": prepared()["registration"], **analyse(replies, a1_probs(), ks)}
    use = [e83.cli_usage(d, r["id"]) for r in recs.values()]
    out["transport"] = {"calls_on_file": len(recs), "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                        "served_by": sorted({m for u in use for m in u["models"]}),
                        "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2)}
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- self-test (no model)

def planted(p: float | None, lab: str, base: float = 0.5) -> str:
    return "" if p is None else f"P_{e88.NAMES[lab]}: {round(100 * p)}\nBASE_{e88.NAMES[lab]}: {round(100 * base)}\nEVIDENCE_{e88.NAMES[lab]}: a fact | {(p / (1 - p)) / (base / (1 - base)):.4f}\n"


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    ks, probs, side = key(), a1_probs(), halves()
    calls, base = plan(), d_prompts()
    by = {c["id"]: c["prompt"] for c in calls}
    t0, t1 = track(0, "true", probs, ks), track(1, "true", probs, ks)
    x0 = track(0, "turned", probs, ks)
    checks = {
        "172 releases, two halves of 86": len(ks) == 172 and sorted(side.values()).count(0) == 86,
        "a half's track record is the other half, each release once": sorted(r["i"] for r in t0) == sorted(k["i"] for k in ks if side[k["i"]] == 1)
        and sorted(r["i"] for r in t1) == sorted(k["i"] for k in ks if side[k["i"]] == 0),
        "no release sees its own outcome": all(k["i"] not in {r["i"] for r in (t0 if side[k["i"]] == 0 else t1)} for k in ks),
        "the probabilities shown are A1's of EXP-0047": all(r["p"] == probs[r["i"]] for r in t0 + t1)
        and sum(v is not None for r in t0 for v in r["p"].values()) > 300,
        "turned: every scored outcome turned, nothing else": all(r["p"] == s["p"] and all((r["y"][lab] is None) == (s["y"][lab] is None)
                                                                  and (r["y"][lab] is None or r["y"][lab] != s["y"][lab]) for lab in LABELS)
                                                             for r, s in zip(t0, x0)),
        "calls: two a release, ids unique, arms side by side": len(calls) == 344 and len(set(by)) == 344
        and [c["id"] for c in e23_sorted(calls)][:4] == [f"{ks[0]['i']:03d}t", f"{ks[0]['i']:03d}x", f"{ks[1]['i']:03d}t", f"{ks[1]['i']:03d}x"],
        "each prompt is a track record and then D's prompt unchanged": all(by[f"{k['i']:03d}{SUFFIX[arm]}"].endswith(base[k["i"]])
                                                                           and by[f"{k['i']:03d}{SUFFIX[arm]}"].startswith(HEAD.format(n=86))
                                                                           for k in ks for arm in ARMS),
        "T and TX differ only in what happened": all(re.sub(r"\b(yes|no)\b", "_", by[f"{k['i']:03d}t"]) == re.sub(r"\b(yes|no)\b", "_", by[f"{k['i']:03d}x"])
                                                     and by[f"{k['i']:03d}t"] != by[f"{k['i']:03d}x"] for k in ks),
        "D's prompts are EXP-0088's calls": d_matches_0088(base),
        "no company is named in a track record": not any(k.get("cik", "#") in track_text(t0) for k in ks),
        "recalibration recovers a known map": recovers(),
    }
    # replies written by code: T recalibrates D with the true track record, TX with the turned one; D is A1 itself
    m = {(h, how): maps(track(h, how, probs, ks)) for h in (0, 1) for how in ("true", "turned")}
    rep = {"D": {}, "T": {}, "TX": {}}
    for k in ks:
        i = k["i"]
        for arm, how in (("D", None), ("T", "true"), ("TX", "turned")):
            text = "".join(planted(probs[i][lab] if how is None else apply(m[(side[i], how)][lab]["recal"], probs[i][lab]), lab) for lab in LABELS)
            rep[arm][i] = text + "ITEM 0000ABCD"
    res = analyse(rep, probs, ks)
    checks["a learner from the true record meets both readings"] = all(res["readings"].values())
    up = {i: "".join(planted(None if probs[i][lab] is None else float(env.sigmoid(e88.logit(probs[i][lab]) + 0.3)), lab) for lab in LABELS)
          + "ITEM 0000ABCD" for i in rep["D"]}
    lazy = analyse({"D": rep["D"], "T": up, "TX": up}, probs, ks)["readings"]
    checks["one that raises every answer whatever the outcomes fails the second reading"] = not lazy["it follows the outcomes (TX less T, pooled Brier, above zero)"]
    same = {"D": rep["D"], "T": rep["D"], "TX": rep["D"]}
    res0 = analyse(same, probs, ks)
    checks["a reader who ignores the record meets neither reading"] = not any(res0["readings"].values())
    checks["the learner's ledgers are well formed and compute to their answers"] = all(
        res["accounts"]["T"][lab]["well_formed"] == res["accounts"]["T"][lab][f"f_code_within_{NEAR:g}_points"] > 100 for lab in LABELS)
    out = {"checks": checks, "all_pass": all(checks.values()),
           "planted_learner": {"T less D pooled": res["contrasts"]["T less D"]["pooled"], "TX less T pooled": res["contrasts"]["TX less T"]["pooled"],
                               "moves": res["moves"]},
           "track_records": res["track_records"], "D_as_A1_calibration": {lab: res["calibration"]["D"][lab] for lab in LABELS},
           "prompt_characters_median": int(np.median([len(c["prompt"]) for c in calls])),
           "track_record_characters": [len(track_text(t0)), len(track_text(t1))]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(json.dumps({k: v for k, v in out.items() if k != "checks"}, indent=1))
    print("[selftest] ALL PASS" if out["all_pass"] else "[selftest] FAILED")


def e23_sorted(calls: list[dict]) -> list[dict]:
    return sorted(calls, key=lambda c: c["id"])          # the dispatcher's order (e23.calls)


def d_matches_0088(base: dict[int, str]) -> bool:
    path = env.DRIVE / "s3" / "exp0088" / "calls.jsonl"
    held = {c["id"]: c["prompt"] for c in map(json.loads, open(path, encoding="utf-8"))}
    return all(held.get(f"la{i:03d}") == p for i, p in base.items())


def recovers() -> bool:
    rng = np.random.default_rng(7)
    x = rng.normal(0, 1.2, 4000)
    y = (rng.random(4000) < 1 / (1 + np.exp(-(0.4 + 1.6 * x)))).astype(float)
    a, b = fit_logistic(x, y)
    a1, _ = fit_logistic(x, y, slope=False)
    return abs(a - 0.4) < 0.15 and abs(b - 1.6) < 0.2 and a1 > 0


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
