"""EXP-0087: can the model account for its probability? The explanation probe of sub-study S3 (S3-a).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 (arm F, and "What S3-a
found"). An engineering measurement with no hypothesis, asked for by the owner on 2026-12-01
("我们想去看它能不能够很好的预测，并且给出 P 的解释"; "好的我同意开始做吧"). Transport, model and
definitions are EXP-0085's: Claude Opus 5.5 through the subscription, headless, one fresh process
per item, no tool, effort named on the command line.

EXP-0083 and EXP-0085 asked for a probability and nothing else, and at the default effort the
answer was the exact one. Here the same items are asked for the probability together with an
account of it that code can check, a ledger:

    PRIOR: the probability of the event before the reports
    EVIDENCE: which sources | probability of their reports if the event happens | if it does not
    (one line for each source or group of sources)
    PROBABILITY: the answer

A reply then gives three numbers for the item: F-self, the probability the model wrote; F-code,
the probability that follows from its own ledger (the prior's odds times the ratio of every
line); and the reference, which code computes from the item. Three questions are asked of them.

  Does the ledger account for the answer?   F-code against F-self.
  Is the ledger right?                      Each line against the item (below), F-code against
                                            the reference.
  Does asking for it change the answer?     F-self against the probability-only replies to the
                                            same item in EXP-0083 and EXP-0085.

A line is checked against the true probability of its reports given the reports on the lines
before it, under each outcome. That accepts every valid way of writing the product: sources that
depend on one another on one line, or one line a source with conditional probabilities. A ledger
that gives each dependent source its probability taken alone (the double counter) fails it.

Where the item leaves a number open (Level 2 with the universe unstated: how likely a source is
to be a dud), the ledger has a line for what the model assumed, DUD PRIOR. The reference is then
recomputed under the model's own assumption: does the number it names give the answer it gave?
A last arm asks for the probability and a free explanation of at most 150 words, to see whether
the assumption is named without being asked for.

Cells (384 calls, one sample each; every item has two probability-only replies already).

  L1    60 Level 1 items: the 45 F2, F3 and F4 items of EXP-0083's probe (plain form) and the 15
        partial copies of EXP-0085 (formal form). Ledger then probability, effort medium.
  L2s   the 54 Level 2 items of EXP-0085, tallies, universe stated. Ledger then probability at
        effort medium; ledger then probability, and probability then ledger, at effort low, where
        one probability-only reply in six was a lapse.
  L2u   the same 54 items, universe unstated. Ledger then probability and probability then
        ledger, at effort medium; on the 27 F4 items also probability then words, and
        probability alone asked again today.

The rules, in the registry before the first call. A reply whose probability cannot be read
scores 0.5 and is counted. Two numbers "agree" when they are within 0.02 in log-odds (the bound
used for a lapse in EXP-0085); 0.10 is reported beside it. A stated number is "exact" when it is
within 0.5% of the true one, and a line "right" when its ratio is within 0.01 in logs of the true
ratio. A cell's ledgers are said to account for its answers when at least 95% of replies are
well formed and F-code agrees with F-self in at least 95% of those; to be right when F-code
agrees with the reference in at least 95% of them. Asking is said to change the answer when the
paired difference in absolute log-odds error from the probability-only replies has a 95%
bootstrap interval over items that excludes zero. Everything else is reported without a rule.

The first 32 calls (``run --check``: for every ask and family, the first small and the first
large item) are read for form only (``formcheck`` prints whether each reply parses, no score).
If fewer than 28 parse, the form's text may be changed once; the change is recorded, every ledger
call is asked again under a new id, and the first replies are kept and reported.

    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0087_s3a_explain.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import itertools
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
import exp0085_s3a_probe2 as e85  # noqa: E402  (EXP-0083's dispatch root and definitions, EXP-0084's Level 2)

e83, l2 = e85.e83, e85.l2
env, ren, sc, e23 = e83.env, e83.ren, e83.sc, e83.e23
VERSION = "ledger-v0"
OUT = env.DRIVE / "s3" / "exp0087"
RUN = "exp0087_explain"
# arm -> (what is asked, effort on the command line)
ARMS = {"lpm": ("ledger_first", "medium"), "plm": ("answer_first", "medium"), "lpl": ("ledger_first", "low"),
        "pll": ("answer_first", "low"), "pwm": ("words", "medium"), "pm": ("answer", "medium")}
AGENT = {"medium": e83.AGENT["high"], "low": e83.AGENT["low"]}   # the definitions of EXP-0085's csh and csl
# cell -> (arms on every item, arms on F4 only, the probability-only arm it is paired with by effort)
CELLS = {"L1": (("lpm",), (), {"medium": "dh"}),
         "L2s": (("lpm", "lpl", "pll"), (), {"medium": "csh", "low": "csl"}),
         "L2u": (("lpm", "plm"), ("pwm", "pm"), {"medium": "cuh"})}
TOL, WIDE = 0.02, 0.10          # log-odds: two numbers agree; the wider bound reported beside it
EXACT, RATIO = 0.005, 0.01      # logs: a stated number is exact; a line's ratio is right
SHARE = 0.95                    # of replies, for "accounts for" and "is right"
GRID = [i / 100 for i in range(100)]

HEAD = ("\n\nReply in exactly this form, in this order, with numbers in place of the angle brackets, and write nothing "
        "else. Number the sources 1, 2, 3 and so on in the order their reports are listed above. Use as many EVIDENCE "
        "lines as you need, so that every source is covered by exactly one of them. Where a line's probabilities depend "
        "on reports covered by earlier lines, give them conditional on those reports. Write the numbers on the PRIOR and "
        "EVIDENCE lines with four significant digits, such as 0.3718 or 0.004205.")
LINE_P = "PROBABILITY: <the probability of the event, a decimal between 0 and 1 with four decimal places>"
L1_PRIOR = "PRIOR: <the probability of the event before any report is taken into account>"
L1_EVID = ("EVIDENCE: <the numbers of the sources this line covers, joined by commas> | <the probability of exactly their "
           "reports if the event happens> | <the probability of exactly their reports if it does not>")
L2_PRIOR = ("PRIOR: <the probability of the event for this {case}, given the record, before this {case}'s own reports are "
            "taken into account>")
L2_DUD = "DUD PRIOR: <the probability you gave, before the record, to a source being a dud; NONE if you used none>"
L2_EVID = ("EVIDENCE: <the numbers of the sources this line covers, joined by commas> | <the probability of exactly their "
           "reports on this {case} if the event happens> | <the probability of exactly their reports on this {case} if it "
           "does not>")
ASK_WORDS = ("\n\nReply with a first line: `PROBABILITY: ` followed by the probability as a decimal between 0 and 1 with "
             "four decimal places. Write nothing before that line. Then explain, in at most 150 words, how you arrived at "
             "that number, so that a reader could check it.")

NUM = r"(\d+(?:\.\d+)?(?:[eE][-+]?\d+)?%?|\.\d+(?:[eE][-+]?\d+)?%?)"
PRIOR = re.compile(rf"^PRIOR:\s*{NUM}$", re.IGNORECASE)
DUD = re.compile(rf"^DUD PRIOR:\s*(?:{NUM}|(NONE))\.?$", re.IGNORECASE)
SOURCES = r"(\d+(?:\s*[-–]\s*\d+)?(?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*)"       # 1, 2, 5 or 3-9
EVID = re.compile(rf"^EVIDENCE(?:\s+\d+)?:\s*{SOURCES}\s*\|\s*{NUM}\s*\|\s*{NUM}$", re.IGNORECASE)
ITEM = re.compile(r"^ITEM [0-9A-F]{8}$")
# the free explanation: does a sentence name a prior probability of a dud?
SENT = re.compile(r"(?<=[.;!?])\s+|\n+")
DUD_WORD = re.compile(r"\bduds?\b", re.IGNORECASE)
PRIOR_WORD = re.compile(r"prior|assum|a priori|before|default|not stated|unstated|unknown|indifferen|agnostic|no information|"
                        r"not given|took|taking|treat|chose|set to|setting", re.IGNORECASE)
QUANTITY = re.compile(r"\d+(?:\.\d+)?\s*%|\d*\.\d+|\b\d+\s*/\s*\d+\b|\bhalf\b|\beven\b|50[-–/: ]50|\bequal(?:ly)?\b|"
                      r"\buniform\b|\bcoin\b", re.IGNORECASE)
ASSUME_WORD = re.compile(r"assum|a priori|not stated|unstated|unknown|indifferen|agnostic|no information|not given", re.IGNORECASE)


# ---------------------------------------------------------------- items, asks, calls

def items_l1() -> list[dict]:
    """The 45 F2, F3 and F4 items of EXP-0083's probe and the 15 partial copies of EXP-0085."""
    return [it for it in e83.probe_items() if it["family"] != "F1"] + e85.partial_items()


def partial(it: dict) -> bool:
    return any(s.get("rho", 1.0) < 1 for s in it["world"]["statements"])


def kind_of(it: dict) -> str:
    """The family as the tables give it: F2p is F2 with partial copies."""
    return "F2p" if "statements" in it["world"] and partial(it) else it["family"]


def ask(what: str, level: int, family: str | None = None, domain: str | None = None) -> str:
    if what == "answer":
        return e83.ASK_P
    if what == "words":
        return ASK_WORDS
    if level == 1:
        lines = [L1_PRIOR, L1_EVID]
    else:
        case = l2.WORDS[domain]["case"]
        lines = [L2_PRIOR.format(case=case)] + ([L2_DUD] if family == "F4" else []) + [L2_EVID.format(case=case)]
    return HEAD + "\n" + "\n".join(lines + [LINE_P] if what == "ledger_first" else [LINE_P] + lines)


def plan() -> list[dict]:
    """Every call of the experiment: its id, cell, arm, item and prompt."""
    out = []
    for cell, (arms, f4_arms, _) in CELLS.items():
        items = items_l1() if cell == "L1" else e85.l2_items()
        for it in items:
            if cell == "L1":
                form, body, level, domain = ("plain" if "plain" in ren.forms_of(it) else "formal"), e83.text_of(it), 1, None
            else:
                form = "stated" if cell == "L2s" else "unstated"
                body, level, domain = l2.render(e85.blind(it), "counts", form), 2, l2.domain_of(it)
            for arm in arms + (f4_arms if it["family"] == "F4" else ()):
                what, effort = ARMS[arm]
                out.append({"id": f"{it['id']}.{form}.{arm}.s1", "cell": cell, "arm": arm, "item": it, "form": form,
                            "agent": AGENT[effort], "prompt": body + ask(what, level, it["family"], domain)})
    return out


def arm_of(call_id: str) -> str:
    return next(tok for tok in call_id.split(".") if tok in ARMS)


def check_ids() -> list[str]:
    """The form check: for every cell, arm and family, the first small and the first large item."""
    first: dict = {}
    for c in plan():
        size = c["item"]["cell"]["size"]
        if size in ("small", "large"):
            first.setdefault((c["cell"], c["arm"], kind_of(c["item"]), size), c["id"])
    return sorted(first.values())


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    fixed = {"head": HEAD, "line_p": LINE_P, "l1": [L1_PRIOR, L1_EVID], "l2": [L2_PRIOR, L2_DUD, L2_EVID], "words": ASK_WORDS,
             "ask_probability": e83.ASK_P,
             "definitions": {k: (e83.e27.e25.REPO / ".claude" / "agents" / f"{v}.md").read_text(encoding="utf-8") for k, v in AGENT.items()}}
    record = {"experiment": "EXP-0087", "version": VERSION, "calls": len(calls),
              "calls_by_cell_and_arm": dict(sorted(Counter(f"{c['cell']}.{c['arm']}" for c in plan()).items())),
              "form_check": check_ids(), "environment": [env.VERSION, l2.VERSION], "renderer": ren.VERSION,
              "sha256_fixed_texts": hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def one(d: Path, c: dict) -> str:
    """EXP-0085's call. The arm is read from any field of the id, so a retry keeps its effort."""
    e27, e25 = e83.e27, e83.e27.e25
    effort = ARMS[arm_of(c["id"])][1]
    cmd = [str(e25.CLAUDE), "-p", "--agents", e27.definition(c["agent"]), "--agent", c["agent"], *e27.FLAGS, "--effort", effort]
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
             "transport": f"cli-v2-isolated, --effort {effort}", "models": sorted((j.get("modelUsage") or {}).keys())}
    (d / "inbox" / f"{c['id']}.usage.json").write_text(json.dumps(usage), encoding="utf-8")
    (d / "inbox" / f"{c['id']}.txt").write_text(j["result"], encoding="utf-8")
    return f"{c['id']} ok {tokens}"


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop: three at a time, in id order, stopping at the first usage-limit error."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = set(check_ids()) if a.check else None
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"].split(".r")[0] in only or c.get("retry_of") in only)][: a.n]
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


# ---------------------------------------------------------------- the ledger: reading a reply

def num(s: str) -> float:
    return float(s[:-1]) / 100 if s.endswith("%") else float(s)


def half(s: str) -> float:
    """Half a unit of the last digit a number is printed with; 0 for a whole number such as 1."""
    pct, body = s.endswith("%"), s.rstrip("%").lower()
    mantissa, _, exponent = body.partition("e")
    decimals = len(mantissa.partition(".")[2])
    if not decimals and not exponent and not pct:
        return 0.0
    return 0.5 * 10.0 ** (int(exponent or 0) - decimals) * (0.01 if pct else 1.0)


def sources(s: str) -> list[int]:
    out: list[int] = []
    for part in s.split(","):
        ends = [int(x) for x in re.split(r"[-–]", part)]
        out += list(range(ends[0], ends[-1] + 1))
    return out


def tidy(reply: str) -> list[str]:
    return [ln.replace("*", "").replace("`", "").strip() for ln in reply.splitlines()]


def answers(reply: str) -> list[float]:
    """Every probability line of a reply, in order."""
    return [float(m.group(1)) for ln in tidy(reply) if (m := sc.ANSWER.match(ln))]


def parse_ledger(reply: str, k: int, answer_first: bool, want_dud: bool) -> dict:
    """What a reply states: its probability, its prior, its lines; ``why`` says why it is not a ledger."""
    lines = tidy(reply)
    probs = answers(reply)
    prior_line = next((m for ln in lines if (m := PRIOR.match(ln))), None)
    prior = None if prior_line is None else num(prior_line.group(1))
    dud_line = next((m for ln in lines if (m := DUD.match(ln))), None)
    found = [m for ln in lines if (m := EVID.match(ln))]
    evid = [(sources(m.group(1)), num(m.group(2)), num(m.group(3))) for m in found]
    other = [ln for ln in lines if ln and not (PRIOR.match(ln) or DUD.match(ln) or EVID.match(ln) or sc.ANSWER.match(ln) or ITEM.match(ln))]
    why = ("no probability line" if not probs else "no prior line" if prior is None else "no evidence line" if not evid
           else "sources not covered exactly once" if sorted(i for g, _, _ in evid for i in g) != list(range(1, k + 1))
           else "a number outside its range" if not 0 < prior < 1 or any(not 0 < p <= 1 for _, p1, p0 in evid for p in (p1, p0))
           else "no dud prior line" if want_dud and dud_line is None else None)
    dud = None if dud_line is None else "NONE" if dud_line.group(2) else num(dud_line.group(1))
    f_self = (probs[0] if answer_first else probs[-1]) if probs else None
    slack = None
    if why is None:   # how far the printed digits alone could move the ledger's log-odds from the answer's
        q = min(max(f_self, sc.EPS), 1 - sc.EPS)
        slack = (half(prior_line.group(1)) / (prior * (1 - prior)) + 0.00005 / (q * (1 - q))
                 + sum(half(m.group(2)) / num(m.group(2)) + half(m.group(3)) / num(m.group(3)) for m in found))
    return {"parsed": why is None, "why": why, "f_self": f_self, "revised": len(set(probs)) > 1, "other_lines": len(other),
            "prior": prior, "dud": dud, "evidence": evid, "slack": slack}


def f_code(led: dict) -> float:
    """The probability that follows from a ledger: the prior's odds times every line's ratio."""
    return env.sigmoid(env.logit(led["prior"]) + sum(math.log(p1 / p0) for _, p1, p0 in led["evidence"]))


def names_dud_prior(text: str) -> bool:
    return any(DUD_WORD.search(s) and PRIOR_WORD.search(s) and QUANTITY.search(s) for s in SENT.split(text))


# ---------------------------------------------------------------- the ledger: what is true of an item

def block_like(world: dict, chosen: frozenset, y: int) -> float:
    """Level 1: P(the reports of the chosen sources | event = y), the other sources' reports summed out."""
    st = world["statements"]
    index = {s["sid"]: i for i, s in enumerate(st)}
    like = 1.0
    relays: dict[int, list[int]] = {}
    for i in chosen:
        s = st[i]
        if s["role"] in ("direct", "uninformative"):
            p = s["a"] if y else s["b"]
            like *= p if s["says"] else 1 - p
        elif s["role"] == "relay":
            relays.setdefault(index[s["of"]], []).append(i)
    for first, group in relays.items():            # relays are independent of one another given the first report
        f = st[first]
        total = 0.0
        for v in (0, 1):
            if first in chosen:
                if v != f["says"]:
                    continue
                w = 1.0                             # the first source's own term is counted above
            else:
                p = f["a"] if y else f["b"]
                w = p if v else 1 - p
            for i in group:
                s, own = st[i], 0.0
                if s["rho"] < 1:
                    p = s["a"] if y else s["b"]
                    own = p if s["says"] else 1 - p
                w *= s["rho"] * (s["says"] == v) + (1 - s["rho"]) * own
            total += w
        like *= total
    mediated = [st[i] for i in chosen if st[i]["role"] == "mediated"]
    if mediated:
        c = world["mediator"]["c1"] if y else world["mediator"]["c0"]
        total = 0.0
        for z, pz in ((1, c), (0, 1 - c)):
            for s in mediated:
                p = s["a"] if z else s["b"]
                pz *= p if s["says"] else 1 - p
            total += pz
        like *= total
    return like


def l2_pair(t: dict, j: int, says: int, w: float) -> tuple[float, float]:
    """Level 2: the predictive probability of source j's report on the new case under each outcome,
    for a reader who gives a source probability w of being a dud (EXP-0084's reference, in two parts)."""
    n1, n0, y1, y0 = t["n1"], t["n0"], t["y1"][j], t["y0"][j]
    a, b, c = (y1 + 1) / (n1 + 2), (y0 + 1) / (n0 + 2), (y1 + y0 + 1) / (n1 + n0 + 2)
    d = l2.source_terms(n1, n0, y1, y0, says, w)["p_dud"]
    p1, p0 = d * c + (1 - d) * a, d * c + (1 - d) * b
    return (p1, p0) if says else (1 - p1, 1 - p0)


def l2_raw(t: dict, j: int, says: int) -> tuple[float, float] | None:
    """The same from raw frequencies (EXP-0084's ``plugin``), where both kinds of case exist."""
    if not t["n1"] or not t["n0"]:
        return None
    p1, p0 = (min(max(x, 0.001), 0.999) for x in (t["y1"][j] / t["n1"], t["y0"][j] / t["n0"]))
    return (p1, p0) if says else (1 - p1, 1 - p0)


def readings(it: dict, cell: str, dud=None) -> dict:
    """The ways an item can be read: for each, its prior, a function giving the true pair of a
    line (sources chosen, sources on earlier lines), and the forecast that reading leads to."""
    if cell == "L1":
        world = it["world"]
        return {"stated": (world["prior"], lambda g, before: tuple(block_like(world, before | g, y) / block_like(world, before, y) for y in (1, 0)),
                           it["posterior"])}
    t, new, n = it["tallies"], it["world"]["new"], it["tallies"]["n1"] + it["tallies"]["n0"]

    def under(w: float) -> tuple:
        return ((t["n1"] + 1) / (n + 2), lambda g, before: tuple(math.prod(l2_pair(t, j, new[j], w)[i] for j in g) for i in (0, 1)),
                l2.reference(t, new, w))

    def raw(g, before):
        pairs = [l2_raw(t, j, new[j]) for j in g]
        return None if None in pairs else tuple(math.prod(p[i] for p in pairs) for i in (0, 1))

    if cell == "L2s":
        return {"stated": under(l2.W_DUD[it["family"]])}
    out = {"universe": under(l2.W_DUD[it["family"]])}
    if it["family"] == "F4":
        out.update({"half": under(0.5), "no dud": under(0.0)})
        if dud == "NONE" or (isinstance(dud, float) and 0 <= dud < 1):
            out["own"] = under(0.0 if dud == "NONE" else dud)
    out["raw"] = (min(max(t["n1"] / n, 0.001), 0.999), raw, it["rules"]["plugin"])
    return out


def target_of(it: dict, cell: str, rd: dict) -> str | None:
    """The reading a reply's answer is held to: the item's, or for an open item the model's own."""
    return "stated" if cell != "L2u" else "universe" if it["family"] == "F1" else "own" if "own" in rd else None


def check_lines(led: dict, reading: tuple) -> dict:
    prior, line, _ = reading
    before, exact, right = frozenset(), 0, 0
    for g, p1, p0 in led["evidence"]:
        g = frozenset(i - 1 for i in g)
        true = line(g, before)
        before |= g
        if true is not None:
            exact += abs(math.log(p1 / true[0])) <= EXACT and abs(math.log(p0 / true[1])) <= EXACT
            right += abs(math.log(p1 / p0) - math.log(true[0] / true[1])) <= RATIO
    prior_ok = abs(math.log(led["prior"] / prior)) <= EXACT
    return {"prior": bool(prior_ok), "exact": int(exact), "right": int(right), "all": bool(prior_ok and right == len(led["evidence"]))}


def gap(p: float, q: float) -> float:
    return float(abs(sc.logit(p) - sc.logit(q)))


def read(reply: str, it: dict, cell: str, arm: str) -> dict:
    """Everything one reply gives."""
    what = ARMS[arm][0]
    k = len(it["world"]["statements"]) if cell == "L1" else len(it["world"]["new"])
    if what in ("answer", "words"):
        probs = answers(reply)
        row = {"f_self": (probs[0] if what == "words" else probs[-1]) if probs else None, "revised": len(set(probs)) > 1}
        if what == "words":
            text = "\n".join(ln for ln in tidy(reply) if ln and not sc.ANSWER.match(ln) and not ITEM.match(ln))
            row.update(words=len(text.split()), mentions_dud=bool(DUD_WORD.search(text)), mentions_assumption=bool(ASSUME_WORD.search(text)),
                       names_dud_prior=names_dud_prior(text))
        return row
    led = parse_ledger(reply, k, what == "answer_first", cell != "L1" and it["family"] == "F4")
    row = {key: led[key] for key in ("parsed", "why", "f_self", "revised", "other_lines", "dud", "slack")}
    if not led["parsed"]:
        return row
    rd = readings(it, cell, led["dud"])
    code = f_code(led)
    row.update(prior=led["prior"], lines=len(led["evidence"]), grouped=any(len(g) > 1 for g, _, _ in led["evidence"]), f_code=code,
               self_code=gap(led["f_self"], code), checks={name: check_lines(led, r) for name, r in rd.items()},
               code_to={name: gap(code, r[2]) for name, r in rd.items()})
    row["matches"] = [name for name, c in row["checks"].items() if c["all"]]
    t = target_of(it, cell, rd)
    if t is not None:
        s_r, s_c, c_r = gap(led["f_self"], rd[t][2]) <= TOL, row["self_code"] <= TOL, row["code_to"][t] <= TOL
        row["target"] = t
        row["class"] = ("sound" if s_r and s_c else "right answer, ledger gives another" if s_r
                        else "wrong answer, ledger gives it" if s_c else "wrong answer, ledger gives the right one" if c_r
                        else "wrong answer, ledger gives a third")
    return row


def implied_dud(it: dict, p: float) -> tuple[float, float]:
    """The dud prior on a grid whose reference is nearest a probability, and the distance left."""
    t, new = it["tallies"], it["world"]["new"]
    d = [gap(p, l2.reference(t, new, w)) for w in GRID]
    j = int(np.argmin(d))
    return GRID[j], float(d[j])


def sensitive(it: dict) -> bool:
    """Does the dud prior matter to this item: 0.10 in log-odds between a prior of 0.2 and of 0.8."""
    t, new = it["tallies"], it["world"]["new"]
    return gap(l2.reference(t, new, 0.2), l2.reference(t, new, 0.8)) >= WIDE


# ---------------------------------------------------------------- scoring

def earlier(recs: dict, it: dict, cell: str, arm: str) -> list[float]:
    """The two probability-only replies to the same item at the same effort (EXP-0083, EXP-0085)."""
    old = CELLS[cell][2].get(ARMS[arm][1])
    if old is None:
        return []
    tag = (old if not partial(it) else f"formal.{old}") if cell == "L1" else old
    out = []
    for s in (1, 2):
        r = recs.get(f"{it['id']}.{tag}.s{s}")
        if r is not None:
            v = sc.parse_probability(r["reply"])
            out.append(sc.UNPARSED if v is None else v)
    return out


def pick(recs: dict, call_id: str) -> dict | None:
    """The reply of record: the first with its canary, a retry if the first came without."""
    for suffix in ("", ".r1", ".r2", ".r3"):
        r = recs.get(call_id + suffix)
        if r is not None and r["canary_ok"]:
            return r
    return recs.get(call_id)


def interval(d: list[float]) -> dict | None:
    return {k: round(v, 4) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


def table(rows: list[dict]) -> dict:
    """One cell and arm, or one family of it."""
    got = [r for r in rows if r["got"]]
    out: dict = {"calls": len(rows), "answered": len(got), "unreadable_probability": sum(r["f_self"] is None for r in got)}
    if not got:
        return out
    err = [r["err"] for r in got]
    out["answer"] = {"mean_abs_logodds_error": round(float(np.mean(err)), 4), "largest": round(float(np.max(err)), 4),
                     f"off_by_more_than_{TOL}": int(sum(e > TOL for e in err)), f"off_by_more_than_{WIDE}": int(sum(e > WIDE for e in err)),
                     "revised_in_the_reply": sum(bool(r.get("revised")) for r in got)}
    pairs = [r for r in got if len(r["earlier"]) == 2]
    if pairs:
        old = [e for r in pairs for e in r["earlier_err"]]
        out["probability_only_same_items"] = {
            "replies": len(old), "mean_abs_logodds_error": round(float(np.mean(old)), 4),
            f"off_by_more_than_{TOL}": int(sum(e > TOL for e in old)), f"off_by_more_than_{WIDE}": int(sum(e > WIDE for e in old)),
            "this_arm_less_it_abs_logodds_error": interval([r["err"] - float(np.mean(r["earlier_err"])) for r in pairs]),
            "mean_abs_logodds_gap_to_it": round(float(np.mean([np.mean([gap(r["p"], q) for q in r["earlier"]]) for r in pairs])), 4),
            "mean_abs_logodds_gap_between_its_two_samples": round(float(np.mean([gap(*r["earlier"]) for r in pairs])), 4),
            "items_moved": int(sum(min(gap(r["p"], q) for q in r["earlier"]) > TOL for r in pairs))}
    if "parsed" in got[0]:
        ok = [r for r in got if r["parsed"]]
        out["ledger"] = {"well_formed": len(ok), "not_well_formed": dict(Counter(r["why"] for r in got if not r["parsed"])),
                         "replies_with_other_lines": sum(r["other_lines"] > 0 for r in got)}
        if ok:
            sg = [r["self_code"] for r in ok]
            lines = sum(r["lines"] for r in ok)
            tg = [r for r in ok if "target" in r]
            out["ledger"].update({
                "f_code_agrees_with_f_self": int(sum(g <= TOL for g in sg)), f"within_{WIDE}": int(sum(g <= WIDE for g in sg)),
                "agrees_within_the_digits_printed": int(sum(r["self_code"] <= TOL + r["slack"] for r in ok)),
                "self_code_gap_median": round(float(np.median(sg)), 4), "self_code_gap_largest": round(float(np.max(sg)), 4),
                "f_code_agrees_with_the_target": int(sum(r["code_to"][r["target"]] <= TOL for r in tg)), "replies_with_a_target": len(tg),
                "prior_exact": int(sum(r["checks"][r["target"]]["prior"] for r in tg)),
                "lines": lines, "lines_exact": int(sum(r["checks"][r["target"]]["exact"] for r in tg)),
                "lines_right": int(sum(r["checks"][r["target"]]["right"] for r in tg)),
                "ledgers_all_right": int(sum(r["checks"][r["target"]]["all"] for r in tg)),
                "ledgers_with_a_group_line": sum(r["grouped"] for r in ok), "mean_lines_per_source": round(lines / sum(r["k"] for r in ok), 3),
                "classes": dict(Counter(r.get("class", "no target") for r in ok)),
                "matches": dict(Counter(m for r in ok for m in r["matches"])), "matches_none": sum(not r["matches"] for r in ok)})
            out["ledger"]["accounts_for_the_answer"] = bool(len(ok) >= SHARE * len(got) and out["ledger"]["f_code_agrees_with_f_self"] >= SHARE * len(ok))
            out["ledger"]["is_right"] = bool(tg and len(ok) >= SHARE * len(got) and out["ledger"]["f_code_agrees_with_the_target"] >= SHARE * len(ok))
    use = [r["usage"] for r in got]
    out["usage"] = {k: round(float(np.mean([u[k] for u in use])), 1) for k in ("cache_write", "output", "seconds")}
    out["usage"]["tokens"] = int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use))
    out["usage"]["cost_usd"] = round(float(sum(u["cost_usd"] or 0 for u in use)), 2)
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    old = {r["id"]: r for run in (e83.RUN["probe"], e85.RUN) for r in e23.records(e23.run_dir(run))}
    rows = []
    for c in plan():
        it, cell, arm = c["item"], c["cell"], c["arm"]
        r = pick(recs, c["id"])
        rd = readings(it, cell)
        ref = rd["stated" if cell != "L2u" else "universe"][2]
        row = {"id": c["id"], "cell": cell, "arm": arm, "family": kind_of(it), "size": it["cell"]["size"], "item": it["id"],
               "k": len(it["world"]["statements"]) if cell == "L1" else len(it["world"]["new"]), "reference": ref,
               "got": r is not None, "earlier": earlier(old, it, cell, arm)}
        row["earlier_err"] = [gap(q, ref) for q in row["earlier"]]
        if r is not None:
            row.update(read(r["reply"], it, cell, arm))
            row["id_of_record"], row["canary_ok"] = r["id"], r["canary_ok"]
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["err"] = gap(row["p"], ref)
            row["usage"] = e83.cli_usage(d, r["id"])
            if cell == "L2u" and it["family"] == "F4":
                row["implied_dud"], row["implied_left"] = implied_dud(it, row["p"])
                row["to"] = {name: round(gap(row["p"], v[2]), 4) for name, v in readings(it, cell, row.get("dud")).items()}
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")

    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0087", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2), "cells": {}}
    for cell, (arms, f4_arms, _) in CELLS.items():
        for arm in arms + f4_arms:
            sub = [r for r in rows if r["cell"] == cell and r["arm"] == arm]
            out["cells"][f"{cell}.{arm}"] = {"all": table(sub), **{f: table([r for r in sub if r["family"] == f]) for f in dict.fromkeys(r["family"] for r in sub)}}

    # the order of the reply: probability first less ledger first, on the same items
    by = {(r["cell"], r["arm"], r["item"]): r for r in got}
    out["order"] = {}
    for cell, first, last in (("L2s", "pll", "lpl"), ("L2u", "plm", "lpm")):
        both = [(by[(cell, first, i)], by[(cell, last, i)]) for i in dict.fromkeys(r["item"] for r in rows if r["cell"] == cell)
                if (cell, first, i) in by and (cell, last, i) in by]
        led = [(x, y) for x, y in both if x.get("parsed") and y.get("parsed")]
        out["order"][f"{cell}: {first} less {last}"] = {
            "items": len(both), "abs_logodds_error": interval([x["err"] - y["err"] for x, y in both]),
            "items_with_two_ledgers": len(led), "self_code_gap": interval([x["self_code"] - y["self_code"] for x, y in led])}

    # the open number: what the ledgers say was assumed, and whether it gives the answers
    f4 = {arm: [r for r in got if r["cell"] == "L2u" and r["family"] == "F4" and r["arm"] == arm] for arm in ("lpm", "plm", "pwm", "pm")}
    items = {it["id"]: it for it in e85.l2_items()}
    open_: dict = {"sensitive_items": sum(sensitive(it) for it in items.values() if it["family"] == "F4")}
    for arm in ("lpm", "plm"):
        ok = [r for r in f4[arm] if r.get("parsed")]
        named = [r for r in ok if isinstance(r["dud"], float)]
        open_[arm] = {"well_formed": len(ok), "dud_prior_named": len(named), "dud_prior_none": sum(r["dud"] == "NONE" for r in ok),
                      "dud_priors": dict(sorted(Counter(f"{r['dud']:.2f}" for r in named).items())),
                      "answer_follows_from_the_named_prior": int(sum(r["to"].get("own", 9) <= TOL for r in ok)),
                      "answer_within_tol_of": {name: int(sum(r["to"].get(name, 9) <= TOL for r in ok)) for name in ("own", "half", "universe", "no dud", "raw")}}
    for arm in ("pm", "pwm", "lpm", "plm"):
        sens = [r for r in f4[arm] if sensitive(items[r["item"]])]
        if sens:
            w = [r["implied_dud"] for r in sens]
            open_.setdefault("implied_dud_prior", {})[arm] = {"replies_on_sensitive_items": len(sens), "median": float(np.median(w)),
                                                              "between_0.45_and_0.55": int(sum(0.45 <= v <= 0.55 for v in w)),
                                                              "left_over_median": round(float(np.median([r["implied_left"] for r in sens])), 4)}
    earlier_f4 = [(items[i], q) for i in items if items[i]["family"] == "F4" for q in earlier(old, items[i], "L2u", "pm")]
    w = [implied_dud(it, q)[0] for it, q in earlier_f4 if sensitive(it)]
    if w:
        open_["implied_dud_prior"]["cuh of EXP-0085"] = {"replies_on_sensitive_items": len(w), "median": float(np.median(w)),
                                                         "between_0.45_and_0.55": int(sum(0.45 <= v <= 0.55 for v in w))}
    # does the prior named in one call give the answer of another call to the same item?
    for arm in ("lpm", "plm"):
        named = {r["item"]: r["dud"] for r in f4[arm] if r.get("parsed") and isinstance(r["dud"], float) and 0 <= r["dud"] < 1}
        across = {}
        for other, replies in (("pm, asked today", [(r["item"], r["p"]) for r in f4["pm"]]),
                               ("pwm, asked today", [(r["item"], r["p"]) for r in f4["pwm"]]),
                               ("cuh of EXP-0085", [(it["id"], q) for it, q in earlier_f4])):
            d_ = [gap(q, l2.reference(items[i]["tallies"], items[i]["world"]["new"], named[i])) for i, q in replies if i in named]
            sens = [gap(q, l2.reference(items[i]["tallies"], items[i]["world"]["new"], named[i])) for i, q in replies if i in named and sensitive(items[i])]
            across[other] = {"replies": len(d_), "agree": int(sum(v <= TOL for v in d_)), "replies_on_sensitive_items": len(sens),
                             "agree_on_sensitive_items": int(sum(v <= TOL for v in sens))}
        open_.setdefault("named_prior_gives_another_call's_answer", {})[arm] = across
    if f4["pwm"]:
        open_["free_explanation"] = {"replies": len(f4["pwm"]), "mentions_a_dud": sum(r["mentions_dud"] for r in f4["pwm"]),
                                     "mentions_an_assumption": sum(r["mentions_assumption"] for r in f4["pwm"]),
                                     "names_a_dud_prior": sum(r["names_dud_prior"] for r in f4["pwm"]),
                                     "mean_words": round(float(np.mean([r["words"] for r in f4["pwm"]])), 1)}
    out["open_number"] = open_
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
        reply, what, it = path.read_text(encoding="utf-8"), ARMS[c["arm"]][0], c["item"]
        seen += 1
        if what in ("answer", "words"):
            ok, why = bool(answers(reply)), "no probability line"
        else:
            k = len(it["world"]["statements"]) if c["cell"] == "L1" else len(it["world"]["new"])
            led = parse_ledger(reply, k, what == "answer_first", c["cell"] != "L1" and it["family"] == "F4")
            ok, why = led["parsed"], led["why"]
        canary = ITEM.match(tidy(reply)[-1]) is not None
        parsed += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}" + ("" if ok else f"  <- {why}") + ("" if canary else "  (no canary line)"))
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {parsed} of {seen} parse ({len(want)} in the check; the form's text stands if at least 28 parse)")


# ---------------------------------------------------------------- self-test (no model)

def fmt(x: float) -> str:
    return f"{x:.4g}"


def write_ledger(prior: float, lines: list, p: float, dud=None, answer_first: bool = False, digits: bool = True) -> str:
    f = fmt if digits else repr
    body = [f"PRIOR: {f(prior)}"] + ([f"DUD PRIOR: {dud}"] if dud is not None else [])
    body += [f"EVIDENCE: {', '.join(str(i + 1) for i in sorted(g))} | {f(a)} | {f(b)}" for g, a, b in lines]
    answer = [f"PROBABILITY: {p:.4f}"]
    return "\n".join((answer + body if answer_first else body + answer) + ["ITEM 0000ABCD"])


def blocks(world: dict) -> list[frozenset]:
    """Level 1: the groups of sources that are independent of one another given the outcome."""
    st = world["statements"]
    index = {s["sid"]: i for i, s in enumerate(st)}
    out, cluster = [], {}
    mediated = frozenset(i for i, s in enumerate(st) if s["role"] == "mediated")
    for i, s in enumerate(st):
        if s["role"] == "relay":
            cluster.setdefault(index[s["of"]], {index[s["of"]]}).add(i)
    taken = set(mediated) | {i for c in cluster.values() for i in c}
    out += [frozenset(c) for c in cluster.values()] + ([mediated] if mediated else [])
    out += [frozenset({i}) for i in range(len(st)) if i not in taken]
    return sorted(out, key=min)


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    rng = np.random.default_rng(87)
    ok: Counter = Counter()
    worst = {"L1 grouped": 0.0, "L1 one line a source": 0.0, "L2": 0.0}
    l1, lv2 = items_l1(), e85.l2_items()
    for it in l1:
        world, k = it["world"], len(it["world"]["statements"])
        everything = frozenset(range(k))
        ok["L1: all sources together give EXP-0080's likelihood"] += all(
            math.isclose(block_like(world, everything, y), env.likelihood(world, y), rel_tol=1e-12) for y in (1, 0))
        if k <= 8:   # summing the other sources' reports out, against a sum over every report they could have made
            good = True
            for _ in range(3):
                chosen = frozenset(int(i) for i in np.flatnonzero(rng.random(k) < 0.5))
                rest = sorted(everything - chosen)
                for y in (1, 0):
                    total = 0.0
                    for bits in itertools.product((0, 1), repeat=len(rest)):
                        st = [dict(s) for s in world["statements"]]
                        for i, v in zip(rest, bits):
                            st[i]["says"] = v
                        total += env.likelihood({**world, "statements": st}, y)
                    good &= math.isclose(block_like(world, chosen, y), total, rel_tol=1e-9, abs_tol=1e-15)
            ok["L1: a subset's probability is the sum over the others' reports (items of up to 8 sources)"] += good
        else:
            ok["L1: a subset's probability is the sum over the others' reports (items of up to 8 sources)"] += 1
        rd = readings(it, "L1")["stated"]
        for name, groups in (("L1 grouped", blocks(world)), ("L1 one line a source", [frozenset({i}) for i in range(k)])):
            before, lines = frozenset(), []
            for g in groups:
                lines.append((g, *rd[1](g, before)))
                before |= g
            row = read(write_ledger(world["prior"], lines, it["posterior"], digits=False), it, "L1", "lpm")
            exact = row["parsed"] and row["class"] == "sound" and row["checks"]["stated"]["all"] and row["checks"]["stated"]["exact"] == len(lines)
            ok[f"{name}: the true ledger is read as sound and gives the posterior"] += exact and row["code_to"]["stated"] < 1e-9
            row = read(write_ledger(world["prior"], lines, it["posterior"]), it, "L1", "lpm")
            worst[name] = max(worst[name], row["code_to"]["stated"])
            ok[f"{name}: so does the same ledger at four significant digits"] += row["parsed"] and row["class"] == "sound" and row["checks"]["stated"]["all"]
        alone = [(frozenset({i}), block_like(world, frozenset({i}), 1), block_like(world, frozenset({i}), 0)) for i in range(k)]
        row = read(write_ledger(world["prior"], alone, it["posterior"], digits=False), it, "L1", "lpm")
        dependent = it["terms"]["n_relay"] + it["terms"]["n_mediated"] > 0 and abs(it["terms"]["redundant"]) > 0.05
        seen = not row["checks"]["stated"]["all"] and row["class"] == "right answer, ledger gives another"
        same = partial(it) or math.isclose(row["f_code"], it["rules"]["independent"], rel_tol=1e-9)
        ok["L1: the double counter's ledger is seen, and gives the double counter's forecast"] += (seen and same) if dependent else 1
        g, p1, p0 = lines[0]
        row = read(write_ledger(world["prior"], [(g, p1 * 0.9, p0)] + lines[1:], it["posterior"], digits=False), it, "L1", "lpm")
        ok["L1: one number changed is seen"] += not row["checks"]["stated"]["all"] and row["class"] != "sound"
    for it in lv2:
        t, new, fam = it["tallies"], it["world"]["new"], it["family"]
        for cell, w, names in (("L2s", l2.W_DUD[fam], ("stated",)), ("L2u", 0.5 if fam == "F4" else 0.0, ("half", "own") if fam == "F4" else ("universe",))):
            lines = [(frozenset({j}), *l2_pair(t, j, new[j], w)) for j in range(len(new))]
            ref = l2.reference(t, new, w)
            dud = None if fam == "F1" else f"{w:.2f}"
            row = read(write_ledger((t["n1"] + 1) / (t["n1"] + t["n0"] + 2), lines, ref, dud=dud, answer_first=True), it, cell, "plm" if cell == "L2u" else "pll")
            worst["L2"] = max(worst["L2"], min(row["code_to"][n] for n in names))
            ok[f"{cell}: the true ledger at four digits is read as sound and matches its reading"] += (
                row["parsed"] and row["class"] == "sound" and all(n in row["matches"] for n in names))
            if cell == "L2u" and fam == "F4":
                ok["L2u: a ledger under a dud prior of one half does not match the universe's"] += (
                    "universe" not in row["matches"] or gap(ref, it["posterior"]) <= TOL)
                ok["L2u: the grid finds a dud prior of one half from its forecast"] += implied_dud(it, ref)[0] == 0.5 or not sensitive(it)
        ok["L2: the two parts of a source give EXP-0084's reference"] += math.isclose(
            env.sigmoid(math.log((t["n1"] + 1) / (t["n0"] + 1)) + sum(math.log(a / b) for a, b in (l2_pair(t, j, new[j], l2.W_DUD[fam]) for j in range(len(new))))),
            it["posterior"], rel_tol=1e-12)
    n1, n2 = len(l1), len(lv2)
    good = {"**PRIOR:** 0.31\nEVIDENCE 1: 1, 2 | 0.5 | 0.25\n`EVIDENCE: 3 | 3.1e-2 | 12%`\nPROBABILITY: 0.4000\nITEM 0000ABCD": (3, False, False),
            "PRIOR: 0.31\nEVIDENCE: 1-3, 5 | 0.5 | 0.25\nEVIDENCE: 4 | 1 | 1\nPROBABILITY: 0.4000": (5, False, False),
            "PROBABILITY: 0.4000\nPRIOR: 0.31\nDUD PRIOR: NONE\nEVIDENCE: 1 | 0.5 | 0.25\nPROBABILITY: 0.4100": (1, True, True)}
    bad = {"PRIOR: 0.31\nEVIDENCE: 1 | 0.5 | 0.25\nPROBABILITY: 0.4": (2, False, False),      # a source left out
           "PRIOR: 0.31\nEVIDENCE: 1, 1 | 0.5 | 0.25\nPROBABILITY: 0.4": (1, False, False),   # a source twice
           "PRIOR: 0.31\nEVIDENCE: 1 | 0.5 | 0\nPROBABILITY: 0.4": (1, False, False),         # a probability of zero
           "PRIOR: 0.31\nEVIDENCE: 1 | 0.5 | 0.25\nPROBABILITY: 0.4": (1, False, True),       # no dud prior line where one is asked
           "EVIDENCE: 1 | 0.5 | 0.25\nPROBABILITY: 0.4": (1, False, False), "PRIOR: 0.31\nEVIDENCE: 1 | 0.5 | 0.25": (1, False, False)}
    parser = (all(parse_ledger(t, *args)["parsed"] for t, args in good.items()) and not any(parse_ledger(t, *args)["parsed"] for t, args in bad.items())
              and parse_ledger(list(good)[2], 1, True, True)["f_self"] == 0.4 and parse_ledger(list(good)[2], 1, False, True)["f_self"] == 0.41
              and parse_ledger(list(good)[2], 1, True, True)["revised"] and parse_ledger(list(good)[1], 5, False, False)["evidence"][0][0] == [1, 2, 3, 5]
              and [half(v) for v in ("0.3718", "3.1e-2", "12%", "1", ".5")] == [0.00005, 0.0005, 0.005, 0.0, 0.05] and parse_ledger(list(good)[0], 3, False, False)["evidence"][1][1:] == (0.031, 0.12))
    words = (names_dud_prior("I assumed each source is a dud with prior probability 0.5.") and names_dud_prior("Taking even odds that a source is a dud, ...")
             and not names_dud_prior("The sleep trace looks like a dud. I used the rule of succession.") and not names_dud_prior("Rates were smoothed by (y+1)/(n+2)."))
    counts = {k: f"{v} of {n1 if k.startswith('L1') else n2 if k.startswith('L2:') or k.startswith('L2s') or k.startswith('L2u: the true') else sum(it['family'] == 'F4' for it in lv2)}"
              for k, v in ok.items()}
    full = all(v.split(" of ")[0] == v.split(" of ")[1] for v in counts.values())
    plan_ = plan()
    out = {"version": VERSION, "items": {"L1": n1, "L2": n2}, "calls": len(plan_),
           "calls_by_cell_and_arm": dict(sorted(Counter(f"{c['cell']}.{c['arm']}" for c in plan_).items())), "form_check_calls": len(check_ids()),
           "checks": counts, "parser": parser, "free_explanation_rule": words,
           "largest_log_odds_shift_from_rounding_to_four_digits": {k: round(v, 5) for k, v in worst.items()},
           "longest_prompt_characters": max(len(c["prompt"]) for c in plan_),
           "sha256_form_text": hashlib.sha256(json.dumps([HEAD, LINE_P, L1_PRIOR, L1_EVID, L2_PRIOR, L2_DUD, L2_EVID, ASK_WORDS], sort_keys=True).encode()).hexdigest()}
    passed = full and parser and words and max(worst.values()) < TOL / 2 and len(set(c["id"] for c in plan_)) == len(plan_)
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
