"""EXP-0088: a forecast with its ledger on real releases. Development probe on S2's clean quarter (sub-study S3).

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 8 ("The explanation
probe") and 10. Owner, 2026-12-03: the prospective seal goes ahead, with the rest of S3 beside
it. Before forecasts with a ledger are sealed on quarters whose outcome does not exist, the
form is tried where outcomes do exist and the model cannot have seen them: the 172 releases of
July and August 2026 that S2's EXP-0047 asked (training and development companies; the model's
knowledge ends in June 2026; labels from the September quarter's first filings). An engineering
measurement with no hypothesis. It reads S2's files and writes none of them.

On generated items (EXP-0087) every line of a ledger could be checked against the item. Here no
line can: the base rate and every weight are the model's own judgement. What can be checked now
is whether the account computes to the answer, and whether asking for it changes the forecast
or its accuracy. What can be checked against outcomes is the forecast, what its ledger computes
to, its base rate alone, and which way its lines pointed.

The call is S2's A1 (EXP-0036's prompt: the release, facts computed by code, four questions
about the next quarter, a probability from 0 to 100 for each) with the reply format changed and
nothing else. Two arms on every release, one sample, ``--effort medium``:

  la  account  the four probabilities first, as in A1, then a ledger for each: BASE (the
               probability before reading the release) and two to five EVIDENCE lines (a fact;
               how many times as likely it is if the answer is yes as if it is no). In place of
               A1's rationale. The reply is not told that the lines must multiply out.
  lm  method   the ledger first, and each probability computed from it: the base rate's odds
               times the ratios.

For a question with a ledger, F-self is the probability written and F-code the probability
the ledger computes to. A1 itself is on file twice for every release (EXP-0036 and EXP-0047),
which gives the run-to-run difference that an arm's difference from A1 is set against.

Rules, in the registry before the first call. A reply with no readable probability for a
question is left out of that question, as in EXP-0047, and counted. A ledger is well formed
when it has a base rate strictly between 0 and 100 and at least one evidence line with a
positive ratio. Readout is the probability given to what happened; accuracy leaves out 50.
Intervals are 95%, bootstrap over releases. An arm's account is said to compute to its answer
when F-code is within 5 points of F-self in at least 95% of well-formed ledgers. Asking is said
to change the forecast when the readout of the arm less A1's (EXP-0047's run), on revenue, has
an interval that excludes zero. Everything else is reported without a rule: the same for the
other three questions; F-code less F-self; method less account; the base rate alone; the mean
absolute difference in probability from A1 beside A1's own run-to-run difference; the model's
base rates beside the share of yes; lines per ledger and the share whose direction matched the
outcome; tokens and seconds.

The first 12 calls (six releases, both arms) are read for form only. If fewer than 10 are well
formed on revenue, the format's text may be changed once, recorded with both hashes, and every
call asked again under a new id.

    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0088_s3p_ledger_dev.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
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
import exp0083_s3a_probe as e83  # noqa: E402  (S3's dispatch root and transport)
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0047_s2b_call_pilot as e47  # noqa: E402

env, sc, e23 = e83.env, e83.sc, e83.e23
e26 = e47.e26
VERSION = "real-ledger-v0"
OUT = env.DRIVE / "s3" / "exp0088"
RUN = "exp0088_ledger"
S2_ROOT = env.DRIVE / "s2" / "dispatch"        # read only
LABELS = e36.LABELS
NAMES = {lab: lab.upper() for lab in LABELS}
ARMS = ("la", "lm")
EFFORT = "medium"
NEAR, WIDE = 5.0, 10.0      # points: F-code and F-self agree; the wider bound reported beside it
SHARE = 0.95
CHECK = 6                   # releases in the form check

OLD_FORMAT = e36.QUESTIONS[e36.QUESTIONS.index("Reply in exactly this format"):]
P_LINES = ("P_REVENUE: <a whole number from 0 to 100: the probability that the answer to 1 is yes>\n"
           "P_GROSS_MARGIN: <0 to 100, or NA if the company reports no gross margin>\n"
           "P_OPERATING_MARGIN: <0 to 100, or NA if the company reports no operating income>\n"
           "P_NET_INCOME: <0 to 100>")
assert OLD_FORMAT == "Reply in exactly this format, the probabilities first:\n" + P_LINES + "\nRATIONALE: <at most four sentences>"
BLOCK = ("BASE_REVENUE: <a whole number from 0 to 100: the probability of yes you would give before reading this release, "
         "for a company and a quarter of this kind>\n"
         "EVIDENCE_REVENUE: <one fact from the text, in at most twelve words> | <how many times as likely that fact is if the "
         "answer is yes as if it is no, as a decimal: above 1 speaks for yes, below 1 against>\n"
         "(two to five EVIDENCE lines for a question: the facts that moved you most, each a separate piece of information)")
FORMAT = {
    "la": ("Reply in exactly this format, the probabilities first:\n" + P_LINES + "\n"
           "Then account for each probability you gave with a ledger, one block for each question, in this form for question 1:\n"
           + BLOCK + "\n"
           "and the same for the other questions, with GROSS_MARGIN, OPERATING_MARGIN and NET_INCOME in place of REVENUE. "
           "Leave out the block of a question you answered NA. Write no other text."),
    "lm": ("Work each probability out from a ledger, and reply in exactly this format, one block for each question, in this form "
           "for question 1:\n" + BLOCK + "\n"
           "P_REVENUE: <a whole number from 0 to 100: the odds of the base rate times the ratios above, turned back into a "
           "probability>\n"
           "and the same for the other questions, with GROSS_MARGIN, OPERATING_MARGIN and NET_INCOME in place of REVENUE. "
           "For a question the company reports nothing for (no gross margin, no operating income), write only its P line, "
           "with NA. Write no other text."),
}
NUM = r"(\d+(?:\.\d+)?|\.\d+)"
BASE = {lab: re.compile(rf"^BASE_{NAMES[lab]}:\s*{NUM}\s*%?$", re.IGNORECASE) for lab in LABELS}
EVID = {lab: re.compile(rf"^EVIDENCE_{NAMES[lab]}:\s*(.+?)\s*\|\s*{NUM}\s*(?:x|×|times)?\.?$", re.IGNORECASE) for lab in LABELS}
ITEM = re.compile(r"^ITEM [0-9A-F]{8}$")


# ---------------------------------------------------------------- calls

def key() -> list[dict]:
    """EXP-0047's 172 releases, with their labels (never put in a prompt)."""
    return sorted(e26.load(e47.OUT / "key.jsonl"), key=lambda k: k["i"])


def a1_prompts() -> dict[int, str]:
    out = {}
    for line in open(e47.OUT / "items.jsonl", encoding="utf-8"):
        x = json.loads(line)
        if x["id"][0] == "a":
            out[int(x["id"][1:])] = x["prompt"]
    return out


def prompt_for(a1: str, arm: str) -> str:
    assert a1.count(OLD_FORMAT) == 1
    return a1.replace(OLD_FORMAT, FORMAT[arm])


def plan() -> list[dict]:
    prompts = a1_prompts()
    return [{"id": f"{arm}{k['i']:03d}", "agent": e26.PM, "prompt": prompt_for(prompts[k["i"]], arm)} for k in key() for arm in ARMS]


def check_ids() -> set[str]:
    return {f"{arm}{k['i']:03d}" for k in key()[:CHECK] for arm in ARMS}


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = plan()
    labels = {str(k["labels"][lab]) for k in key() for lab in LABELS}
    assert not any(k["cik"] in c["prompt"][:400] for k, c in zip(key(), calls[::2])) and labels <= {"True", "False", "None"}
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0088", "version": VERSION, "calls": len(calls), "releases": len(key()), "effort": EFFORT,
              "approx_prompt_tokens_median": int(np.median([len(c["prompt"]) // 4 for c in calls])),
              "skill_block_sha256_16": e36.considerations()[1],
              "sha256_formats": hashlib.sha256(json.dumps(FORMAT, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps(record, indent=1))
    print(f"[prepare] {len(calls)} calls" + ("; dry, nothing emitted" if a.dry else ""))


def one(d: Path, c: dict) -> str:
    """EXP-0087's call: EXP-0027's isolated headless call with the effort named on the command line."""
    e27, e25 = e83.e27, e83.e27.e25
    cmd = [str(e25.CLAUDE), "-p", "--agents", e27.definition(c["agent"]), "--agent", c["agent"], *e27.FLAGS, "--effort", EFFORT]
    try:
        e27.CWD.mkdir(parents=True, exist_ok=True)
        p = subprocess.run(cmd, input=c["prompt"], capture_output=True, text=True, timeout=e25.TIMEOUT, cwd=e27.CWD, env=e27.ENV)
        j = json.loads(p.stdout)
    except Exception as err:  # the call stays unanswered and is tried again on the next run
        return f"{c['id']} error: {type(err).__name__}: {str(err)[:100]}"
    (d / "cli").mkdir(exist_ok=True)
    (d / "cli" / f"{c['id']}.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    if j.get("is_error") or not isinstance(j.get("result"), str):
        return f"{c['id']} error: {str(j.get('result'))[:100]}"
    u = j.get("usage") or {}
    tokens = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    usage = {"subagent_tokens": tokens, "tool_uses": (j.get("num_turns") or 1) - 1, "duration_ms": j.get("duration_ms"),
             "transport": f"cli-v2-isolated, --effort {EFFORT}", "models": sorted((j.get("modelUsage") or {}).keys())}
    (d / "inbox" / f"{c['id']}.usage.json").write_text(json.dumps(usage), encoding="utf-8")
    (d / "inbox" / f"{c['id']}.txt").write_text(j["result"], encoding="utf-8")
    return f"{c['id']} ok {tokens}"


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop: three at a time, stopping at the first usage-limit error."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = check_ids() if a.check else None
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"].split(".")[0] in only)][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = one(d, c)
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

def tidy(reply: str) -> list[str]:
    return [ln.replace("*", "").replace("`", "").strip() for ln in reply.splitlines()]


def prob(reply: str | None, lab: str) -> float | None:
    """EXP-0047's reading of a probability: a whole number from 0 to 100, as a share; NA or absent is None."""
    m = e36.PROB[lab].search(reply or "")
    if not m or m.group(1).upper() == "NA" or int(m.group(1)) > 100:
        return None
    return int(m.group(1)) / 100


def logit(p: float) -> float:
    p = min(max(p, 0.005), 0.995)        # a probability written as 0 or 100 is half a point from the end
    return math.log(p / (1 - p))


def ledger(reply: str, lab: str) -> dict:
    """One question's ledger in a reply: the probability, the base rate, the lines, and what they compute to."""
    lines = tidy(reply)
    base = next((float(m.group(1)) for ln in lines if (m := BASE[lab].match(ln))), None)
    evid = [(m.group(1), float(m.group(2))) for ln in lines if (m := EVID[lab].match(ln))]
    p = prob(reply, lab)
    ok = p is not None and base is not None and 0 < base < 100 and bool(evid) and all(r > 0 for _, r in evid)
    out = {"p": p, "base": None if base is None else base / 100, "lines": len(evid), "well_formed": ok}
    if ok:
        logs = [math.log(r) for _, r in evid]
        code = env.sigmoid(logit(base / 100) + sum(logs))
        out.update(f_code=code, gap_points=abs(code - p) * 100, gap_logodds=abs(logit(code) - logit(p)), logs=logs,
                   evidence_only=env.sigmoid(sum(logs)))
    return out


def other_lines(reply: str) -> int:
    known = [e36.PROB[lab] for lab in LABELS] + list(BASE.values()) + list(EVID.values())
    return sum(1 for ln in tidy(reply) if ln and not ITEM.match(ln) and not any(rx.match(ln) for rx in known))


# ---------------------------------------------------------------- scoring

def readout(p: float | None, y) -> float | None:
    return None if p is None or y is None else (p if y else 1 - p)


def interval(d: list[float]) -> dict | None:
    return {k: round(v, 4) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


def level(ro: list[float | None]) -> dict:
    v = [x for x in ro if x is not None]
    if not v:
        return {"n": 0}
    side = [float(x > 0.5) for x in v if x != 0.5]
    return {"n": len(v), "readout": round(float(np.mean(v)), 4), "accuracy": round(float(np.mean(side)), 4) if side else None,
            "brier": round(float(np.mean([(1 - x) ** 2 for x in v])), 4)}


def paired(a: dict, b: dict, ids: list[int]) -> dict | None:
    return interval([a[i] - b[i] for i in ids if a[i] is not None and b[i] is not None])


def pick(recs: dict, call_id: str) -> dict | None:
    for suffix in ("", ".r1", ".r2", ".r3"):
        r = recs.get(call_id + suffix)
        if r is not None and r["canary_ok"]:
            return r
    return recs.get(call_id)


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    a1_new = {r["id"]: r["reply"] for r in e23.records(S2_ROOT / e47.RUN) if r["canary_ok"]}
    a1_old = {r["id"]: r["reply"] for r in e23.records(S2_ROOT / e36.RUN) if r["canary_ok"]}
    ks = key()
    ids = [k["i"] for k in ks]
    got = {arm: {k["i"]: pick(recs, f"{arm}{k['i']:03d}") for k in ks} for arm in ARMS}
    out: dict = {"experiment": "EXP-0088", "version": VERSION, "releases": len(ks),
                 "answered": {arm: sum(r is not None for r in got[arm].values()) for arm in ARMS},
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "replies_with_other_lines": {arm: sum(other_lines(r["reply"]) > 0 for r in got[arm].values() if r) for arm in ARMS}}
    use = [e83.cli_usage(d, r["id"]) for arm in ARMS for r in got[arm].values() if r]
    if use:
        out["usage"] = {"calls": len(use), "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2), "models": sorted({m for u in use for m in u["models"]}),
                        "by_arm": {arm: e83.mean_usage([e83.cli_usage(d, r["id"]) for r in got[arm].values() if r]) for arm in ARMS if any(got[arm].values())}}
    rows = []
    for lab in LABELS:
        y = {k["i"]: k["labels"][lab] for k in ks}
        p = {"A1": {i: prob(a1_new.get(f"a{i:03d}"), lab) for i in ids}, "A1 of EXP-0036": {i: prob(a1_old.get(f"c{i:03d}"), lab) for i in ids}}
        led = {arm: {i: (ledger(got[arm][i]["reply"], lab) if got[arm][i] else None) for i in ids} for arm in ARMS}
        for arm in ARMS:
            p[arm] = {i: (led[arm][i]["p"] if led[arm][i] else None) for i in ids}
            p[f"{arm} F-code"] = {i: (led[arm][i].get("f_code") if led[arm][i] else None) for i in ids}
            p[f"{arm} base rate"] = {i: (led[arm][i]["base"] if led[arm][i] and led[arm][i]["well_formed"] else None) for i in ids}
            p[f"{arm} evidence alone"] = {i: (led[arm][i].get("evidence_only") if led[arm][i] else None) for i in ids}
        ro = {name: {i: readout(v[i], y[i]) for i in ids} for name, v in p.items()}
        o: dict = {"yes": sum(v is True for v in y.values()), "no": sum(v is False for v in y.values()),
                   "level": {name: level(list(v.values())) for name, v in ro.items()},
                   "A1_run_to_run": {"mean_abs_prob_diff": round(float(np.mean([abs(p["A1"][i] - p["A1 of EXP-0036"][i]) for i in ids
                                                                              if p["A1"][i] is not None and p["A1 of EXP-0036"][i] is not None])), 4),
                                     "readout_diff": paired(ro["A1"], ro["A1 of EXP-0036"], ids)}}
        for arm in ARMS:
            ok = [led[arm][i] for i in ids if led[arm][i] and led[arm][i]["well_formed"]]
            asked = [led[arm][i] for i in ids if led[arm][i] and led[arm][i]["p"] is not None]
            block: dict = {"probabilities_read": len(asked), "well_formed": len(ok)}
            if ok:
                gp = [x["gap_points"] for x in ok]
                xs, ys = np.array([logit(x["f_code"]) for x in ok]), np.array([logit(x["p"]) for x in ok])
                slope = float(np.polyfit(xs, ys, 1)[0]) if xs.std() > 0 else None
                block.update({
                    f"f_code_within_{NEAR:g}_points": int(sum(g <= NEAR for g in gp)), f"within_{WIDE:g}_points": int(sum(g <= WIDE for g in gp)),
                    "gap_points_median": round(float(np.median(gp)), 2), "gap_points_p90": round(float(np.quantile(gp, 0.9)), 2),
                    "gap_logodds_median": round(float(np.median([x["gap_logodds"] for x in ok])), 3),
                    "computes_to_its_answer": bool(sum(g <= NEAR for g in gp) >= SHARE * len(ok)),
                    "logit_f_self_on_logit_f_code": {"slope": None if slope is None else round(slope, 3),
                                                     "correlation": round(float(np.corrcoef(xs, ys)[0, 1]), 3) if xs.std() > 0 and ys.std() > 0 else None},
                    "lines_per_ledger": round(float(np.mean([x["lines"] for x in ok])), 2),
                    "base_rate_mean": round(float(np.mean([x["base"] for x in ok])), 4),
                    "base_rate_distinct_values": len({x["base"] for x in ok})})
                pairs = [(s, y[i]) for i in ids if led[arm][i] and led[arm][i]["well_formed"] and y[i] is not None for s in led[arm][i]["logs"]]
                moved = [(s, yy) for s, yy in pairs if s != 0]
                block["lines"] = {"scored": len(pairs), "speak_for_yes": int(sum(s > 0 for s, _ in pairs)), "neutral": len(pairs) - len(moved),
                                  "direction_matched_outcome": round(float(np.mean([(s > 0) == bool(yy) for s, yy in moved])), 4) if moved else None,
                                  "mean_log_ratio_when_yes": round(float(np.mean([s for s, yy in pairs if yy])), 4) if any(yy for _, yy in pairs) else None,
                                  "mean_log_ratio_when_no": round(float(np.mean([s for s, yy in pairs if not yy])), 4) if any(not yy for _, yy in pairs) else None}
            block["mean_abs_prob_diff_from_A1"] = (lambda v: round(float(np.mean(v)), 4) if v else None)(
                [abs(p[arm][i] - p["A1"][i]) for i in ids if p[arm][i] is not None and p["A1"][i] is not None])
            block["readout_less_A1"] = paired(ro[arm], ro["A1"], ids)
            block["f_code_less_f_self"] = paired(ro[f"{arm} F-code"], ro[arm], ids)
            block["base_rate_less_A1"] = paired(ro[f"{arm} base rate"], ro["A1"], ids)
            if lab == "revenue" and block["readout_less_A1"]:
                block["asking_changes_the_forecast"] = bool(block["readout_less_A1"]["low"] > 0 or block["readout_less_A1"]["high"] < 0)
            o[arm] = block
        o["method_less_account"] = paired(ro["lm"], ro["la"], ids)
        out[lab] = o
        for i in ids:
            rows.append({"i": i, "label": lab, "y": y[i], **{name: v[i] for name, v in p.items()},
                         **{f"{arm}_lines": (led[arm][i]["lines"] if led[arm][i] else None) for arm in ARMS}})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rows.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[score] written to {OUT / 'score.json'}; one line a release and question in {OUT / 'rows.jsonl'}")


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check holds a well-formed revenue ledger. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    seen = good = 0
    for cid in sorted(check_ids()):
        path = d / "inbox" / f"{cid}.txt"
        if not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        forms = {lab: ledger(reply, lab) for lab in LABELS}
        ok = forms["revenue"]["well_formed"]
        seen += 1
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  " + "  ".join(f"{lab}: {'NA' if f['p'] is None else 'ledger of ' + str(f['lines']) if f['well_formed'] else 'no ledger'}"
                                                             for lab, f in forms.items()) + f"  other lines {other_lines(reply)}")
        if not ok or a.show:
            print("    | " + "\n".join(ln for ln in reply.splitlines() if a.show or not ln.startswith("EVIDENCE")).replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} well formed on revenue ({2 * CHECK} in the check; the format stands if at least 10 are)")


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    ks, prompts = key(), a1_prompts()
    calls = plan()
    good = ("P_REVENUE: 35\nP_GROSS_MARGIN: NA\nP_OPERATING_MARGIN: 20\nP_NET_INCOME: 55\n"
            "BASE_REVENUE: 45\nEVIDENCE_REVENUE: **harder comparison next quarter** | 0.5\nEVIDENCE_REVENUE: backlog up 12% | 1.3x\n"
            "BASE_OPERATING_MARGIN: 50\nEVIDENCE_OPERATING_MARGIN: R&D up 32% | 0.25\n"
            "BASE_NET_INCOME: 60\nEVIDENCE_NET_INCOME: buybacks cut the share count | 0.8148\nITEM 0000ABCD")
    led = {lab: ledger(good, lab) for lab in LABELS}
    code = 0.45 / 0.55 * 0.5 * 1.3
    checks = {
        "releases": len(ks) == 172 and len(prompts) >= 172,
        "calls: two a release, ids unique": len(calls) == 2 * len(ks) and len({c["id"] for c in calls}) == len(calls),
        "A1's format is in every prompt once and gone from both arms": all(prompts[k["i"]].count(OLD_FORMAT) == 1 for k in ks)
        and not any(OLD_FORMAT in c["prompt"] or "RATIONALE" in c["prompt"] for c in calls),
        "nothing but the format differs from A1": all(prompt_for(prompts[k["i"]], arm).replace(FORMAT[arm], OLD_FORMAT) == prompts[k["i"]] for k in ks for arm in ARMS),
        "no label and no outcome word is added": not any(w in FORMAT[arm] for arm in ARMS for w in ("True", "False", "outcome", "label")),
        "a ledger is read": led["revenue"]["well_formed"] and led["revenue"]["lines"] == 2 and math.isclose(led["revenue"]["f_code"], code / (1 + code))
        and led["operating_margin"]["well_formed"] and led["net_income"]["well_formed"] and round(led["net_income"]["gap_points"], 1) == 0.0,
        "NA has no ledger": led["gross_margin"]["p"] is None and not led["gross_margin"]["well_formed"],
        "a base rate of 0 or 100, or a ratio of 0, is not a ledger": not ledger("P_REVENUE: 35\nBASE_REVENUE: 100\nEVIDENCE_REVENUE: x | 2", "revenue")["well_formed"]
        and not ledger("P_REVENUE: 35\nBASE_REVENUE: 40\nEVIDENCE_REVENUE: x | 0", "revenue")["well_formed"],
        "no other line in a clean reply": other_lines(good) == 0 and other_lines(good + "\nRATIONALE: because") == 1,
        "readout": readout(0.3, False) == 0.7 and readout(0.3, None) is None and level([0.7, 0.4, None])["accuracy"] == 0.5,
    }
    out = {"version": VERSION, "releases": len(ks), "calls": len(calls), "form_check_calls": len(check_ids()), "checks": checks,
           "approx_prompt_tokens_median": int(np.median([len(c["prompt"]) // 4 for c in calls])),
           "sha256_formats": hashlib.sha256(json.dumps(FORMAT, sort_keys=True).encode()).hexdigest()}
    passed = all(checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    for c in plan():
        if c["id"] == a.id:
            print(c["prompt"][: a.chars])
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
            s.add_argument("--chars", type=int, default=3500)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
