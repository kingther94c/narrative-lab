"""EXP-0104: the ledger on items whose rates are words: the judged test of the explanation probe (sub-study S3, S3-a).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("The explanation
probe", the second of its three further tests; decision 10). An engineering measurement with no
hypothesis. Transport, model and definitions are EXP-0087's: Claude Opus 5.5 through the
subscription, headless, one fresh process per item, no tool, ``--effort medium`` on the command
line.

EXP-0087 found that the model's ledger always computes to its answer, and is right whenever the
answer is right. Every item there stated its likelihoods or let them be counted, so a line could
be wrong in arithmetic only. Here the rates of a source are words of frequency (EXP-0103), and
a line can be wrong in judgement: the reader must decide what number "usually" stands for.

Each of 48 fresh development items (F1 and F2, two sizes) is asked in the three forms of
EXP-0103 with the ledger of EXP-0087, and in the open form also for the probability alone.

  numbers  the drawn rates printed (the control, EXP-0087's Level 1 ask word for word)
  keyed    the words with their key: the judgement is given, the computation is the reader's
  words    the words alone: the judgement is the reader's

In the two word forms the ledger has one more line, WORDS, for what the item leaves open or
leaves to be worked out: the one rate the reply took each word to stand for. A reply then gives
four things: F-self, the probability written; F-code, what its own ledger computes to; its
table of words; and, by code, the reference of the item under that table (the item's structure
with the reply's own numbers). The item has two references of its own (EXP-0103): the posterior
of the drawn rates, and that of a reader who knows our lexicon and not the drawn rates.

What is asked of them.

  Does the ledger account for the answer?    F-code against F-self, in every form.
  Is the ledger right?                       ``numbers``: against the reference of the drawn
                                             rates. ``keyed``: against the lexicon reference.
                                             ``words``: against the reference under the reply's
                                             own table, which holds the structure and the
                                             arithmetic to account and leaves the judgement free.
  What is the judgement?                     The reply's number for each word, over items: its
                                             middle and spread, and where it lies against our
                                             ranges. How far the answers lie from the lexicon
                                             reference and from the reference of the drawn rates.
  Does asking for the ledger change it?      The open form with the ledger against the same
                                             items asked for the probability alone, and whether
                                             the table named in one call gives the answer of the
                                             other.

The rules, to be in the registry before the first call. A reply whose probability cannot be read
scores 0.5 and is counted; a reply that is not a ledger, or in a word form has no usable WORDS
line, is counted as not well formed and its probability is still scored. Two probabilities agree
when they are within 0.02 in log-odds; 0.10 is reported beside it. A form's ledgers account for
its answers when at least 95% of replies are well formed and F-code agrees with F-self in at
least 95% of those; they are right when F-code agrees with the form's target in at least 95% of
them. Asking changes the answer in the open form when the paired difference in absolute
log-odds distance from the lexicon reference, ledger less probability alone, has a 95% bootstrap
interval over items that excludes zero. The judgement itself is reported and not judged: our
lexicon is a convention, and a reader who takes other numbers is not thereby wrong.

The first 16 calls (``run --check``: for every form, arm and family, the first small and the
first medium item) are read for form only (``formcheck``). If fewer than 14 parse, the form's
text may be changed once; the change is recorded, every ledger call is asked again under a new
id, and the first replies are kept and reported.

    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0104_s3a_probe_words.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import re
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0087_s3a_explain as x  # noqa: E402  (the ledger: its ask, parser, F-code, line check, call)
import exp0103_s3a_env_words_v0 as w  # noqa: E402

e83, env, ren, sc, e23 = x.e83, x.env, x.ren, x.sc, x.e23
VERSION = "words-probe-v0"
OUT = env.DRIVE / "s3" / "exp0104"
RUN = "exp0104_probe"
DRAW = 20261205
REPS = 3                                             # 4 prior levels, 2 sizes, 2 families: 48 items
# form -> arms, named as EXP-0087 names them: lpm is the ledger then the probability, pm the
# probability alone, both at effort medium (EXP-0087's ``one`` reads the effort from the name)
ARMS = {"numbers": ("lpm",), "keyed": ("lpm",), "words": ("lpm", "pm")}
TARGET = {"numbers": "numbers", "keyed": "lexicon", "words": "own"}     # the reading a form's ledgers are held to
TOL, WIDE, SHARE = x.TOL, x.WIDE, x.SHARE
L1_WORDS = ("WORDS: <every word of frequency used above with the one rate you took it to stand for, written word = rate "
            "and joined by semicolons>")
WORDS_LINE = re.compile(r"^WORDS:\s*(.+?)\.?$", re.IGNORECASE)
ENTRY = re.compile(rf"^(.+?)\s*=\s*{x.NUM}$")


# ---------------------------------------------------------------- items, asks, calls

def items() -> list[dict]:
    return w.draw_set("dev", DRAW, REPS)


def ask(form: str, arm: str) -> str:
    """EXP-0087's asks; in the two word forms the ledger has the WORDS line after the prior."""
    if x.ARMS[arm][0] == "answer":
        return e83.ASK_P
    if form == "numbers":
        return x.ask("ledger_first", 1)
    return x.HEAD + "\n" + "\n".join([x.L1_PRIOR, L1_WORDS, x.L1_EVID, x.LINE_P])


def plan() -> list[dict]:
    """Every call of the experiment: its id, form, arm, item and prompt."""
    return [{"id": f"{it['id']}.{form}.{arm}.s1", "form": form, "arm": arm, "item": it, "agent": x.AGENT[x.ARMS[arm][1]],
             "prompt": w.render(w.blind(it, form), form) + ask(form, arm)}
            for it in items() for form, arms in ARMS.items() for arm in arms]


def check_ids() -> list[str]:
    """The form check: for every form, arm and family, the first small and the first medium item."""
    first: dict = {}
    for c in plan():
        first.setdefault((c["form"], c["arm"], c["item"]["family"], c["item"]["cell"]["size"]), c["id"])
    return sorted(first.values())


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    fixed = {"head": x.HEAD, "line_p": x.LINE_P, "l1": [x.L1_PRIOR, x.L1_EVID], "words": L1_WORDS, "ask_probability": e83.ASK_P,
             "chance": w.CHANCE, "in_words": w.IN_WORDS, "open": w.OPEN, "key": w.KEY, "lexicon": [list(v) for v in w.LEXICON],
             "definition": (e83.e27.e25.REPO / ".claude" / "agents" / f"{x.AGENT['medium']}.md").read_text(encoding="utf-8")}
    record = {"experiment": "EXP-0104", "version": VERSION, "calls": len(calls), "items": len(items()), "draw": DRAW,
              "calls_by_form_and_arm": dict(sorted(Counter(f"{c['form']}.{c['arm']}" for c in plan()).items())),
              "form_check": check_ids(), "environment": w.VERSION, "ledger": x.VERSION,
              "sha256_fixed_texts": hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check; longest prompt {max(len(c['prompt']) for c in calls)} characters"
          + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0087's loop and call: three at a time, in id order, stopping at the first usage-limit error."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = set(check_ids()) if a.check else None
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"] in only or c.get("retry_of") in only)][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = x.one(d, c)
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

def used(it: dict) -> list[str]:
    """The words of frequency an item uses, in the lexicon's order."""
    seen = {s[p] for s in it["world"]["statements"] if s["role"] == "direct" for p in ("pa", "pb")}
    return [v for v in w.WORDS if v in seen]


def parse_table(reply: str, words: list[str]) -> tuple[dict | None, str | None]:
    """The WORDS line of a reply: the rate it took each word of the item to stand for, or why not."""
    line = next((m for ln in x.tidy(reply) if (m := WORDS_LINE.match(ln))), None)
    if line is None:
        return None, "no words line"
    table: dict = {}
    for part in line.group(1).split(";"):
        m = ENTRY.match(part.strip())
        if not m:
            return None, "a words entry that is not word = rate"
        word, value = m.group(1).strip().strip("\"'").lower(), x.num(m.group(2))
        if word not in w.WORDS:
            continue                               # a word that is not one of the lexicon's is left aside
        if table.get(word, value) != value:
            return None, "a word with two rates"
        table[word] = value
    if any(v not in table for v in words):
        return None, "a word of the item without a rate"
    if any(not 0 < table[v] < 1 for v in words):
        return None, "a number outside its range"
    return {v: table[v] for v in words}, None


def reading(world: dict, posterior: float | None = None) -> tuple:
    """A world as EXP-0087 reads one: its prior, the true pair of any ledger line, and its posterior."""
    return x.readings({"world": world, "posterior": env.posterior(world) if posterior is None else posterior}, "L1")["stated"]


def readings(it: dict, table: dict | None = None) -> dict:
    """The item under the drawn rates, under our lexicon, and under a reply's own table of words."""
    out = {"numbers": reading(it["world"], it["posterior"]),
           "lexicon": reading(w.read_world(it["world"], w.MEANS), it["lexicon"]["posterior"])}
    if table is not None:
        out["own"] = reading(w.read_world(it["world"], {**w.MEANS, **table}))
    return out


def read(reply: str, it: dict, form: str, arm: str) -> dict:
    """Everything one reply gives."""
    if x.ARMS[arm][0] == "answer":
        probs = x.answers(reply)
        return {"f_self": probs[-1] if probs else None, "revised": len(set(probs)) > 1}
    led = x.parse_ledger(reply, len(it["world"]["statements"]), False, False)
    row = {key: led[key] for key in ("parsed", "why", "f_self", "revised", "slack")}
    row["other_lines"] = sum(1 for ln in x.tidy(reply) if ln and not (x.PRIOR.match(ln) or x.EVID.match(ln) or sc.ANSWER.match(ln)
                                                                       or x.ITEM.match(ln) or WORDS_LINE.match(ln)))
    table = None
    if form != "numbers":
        table, why = parse_table(reply, used(it))
        row["table"] = table
        if row["parsed"] and table is None:
            row["parsed"], row["why"] = False, why
    if not row["parsed"]:
        return row
    rd = readings(it, table)
    code = x.f_code(led)
    row.update(prior=led["prior"], lines=len(led["evidence"]), grouped=any(len(g) > 1 for g, _, _ in led["evidence"]), f_code=code,
               self_code=x.gap(led["f_self"], code), checks={name: x.check_lines(led, r) for name, r in rd.items()},
               code_to={name: x.gap(code, r[2]) for name, r in rd.items()}, self_to={name: x.gap(led["f_self"], r[2]) for name, r in rd.items()})
    row["matches"] = [name for name, c in row["checks"].items() if c["all"]]
    t = TARGET[form]
    s_r, s_c, c_r = row["self_to"][t] <= TOL, row["self_code"] <= TOL, row["code_to"][t] <= TOL
    row["target"] = t
    row["class"] = ("sound" if s_r and s_c else "right answer, ledger gives another" if s_r
                    else "wrong answer, ledger gives it" if s_c else "wrong answer, ledger gives the right one" if c_r
                    else "wrong answer, ledger gives a third")
    return row


# ---------------------------------------------------------------- scoring

def interval(d: list[float]) -> dict | None:
    return {k: round(v, 4) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


def block(rows: list[dict]) -> dict:
    """One form and arm, or one family or size of it."""
    got = [r for r in rows if r["got"]]
    out: dict = {"calls": len(rows), "answered": len(got), "unreadable_probability": sum(r["f_self"] is None for r in got)}
    if not got:
        return out
    out["answer"] = {}
    for name in ("reference", "lexicon", "numbers"):       # "reference" is the form's own: the drawn rates for numbers, else the lexicon's
        d = [r["to"][name] for r in got]
        out["answer"][name] = {"mean_abs_logodds_distance": round(float(np.mean(d)), 4), "median": round(float(np.median(d)), 4),
                               "largest": round(float(np.max(d)), 4), f"beyond_{TOL}": int(sum(v > TOL for v in d)),
                               f"beyond_{WIDE}": int(sum(v > WIDE for v in d))}
    out["answer"]["revised_in_the_reply"] = sum(bool(r.get("revised")) for r in got)
    if "parsed" in got[0]:
        ok = [r for r in got if r["parsed"]]
        out["ledger"] = {"well_formed": len(ok), "not_well_formed": dict(Counter(r["why"] for r in got if not r["parsed"])),
                         "replies_with_other_lines": sum(r["other_lines"] > 0 for r in got)}
        if ok:
            sg = [r["self_code"] for r in ok]
            lines = sum(r["lines"] for r in ok)
            led = out["ledger"]
            led.update({
                "f_code_agrees_with_f_self": int(sum(g <= TOL for g in sg)), f"within_{WIDE}": int(sum(g <= WIDE for g in sg)),
                "agrees_within_the_digits_printed": int(sum(r["self_code"] <= TOL + r["slack"] for r in ok)),
                "self_code_gap_median": round(float(np.median(sg)), 4), "self_code_gap_largest": round(float(np.max(sg)), 4),
                "target": ok[0]["target"], "f_code_agrees_with_the_target": int(sum(r["code_to"][r["target"]] <= TOL for r in ok)),
                "prior_exact": int(sum(r["checks"][r["target"]]["prior"] for r in ok)),
                "lines": lines, "lines_exact": int(sum(r["checks"][r["target"]]["exact"] for r in ok)),
                "lines_right": int(sum(r["checks"][r["target"]]["right"] for r in ok)),
                "ledgers_all_right": int(sum(r["checks"][r["target"]]["all"] for r in ok)),
                "ledgers_with_a_group_line": sum(r["grouped"] for r in ok), "mean_lines_per_source": round(lines / sum(r["k"] for r in ok), 3),
                "classes": dict(Counter(r["class"] for r in ok)),
                "matches": dict(Counter(m for r in ok for m in r["matches"])), "matches_none": sum(not r["matches"] for r in ok)})
            led["accounts_for_the_answer"] = bool(len(ok) >= SHARE * len(got) and led["f_code_agrees_with_f_self"] >= SHARE * len(ok))
            led["is_right"] = bool(len(ok) >= SHARE * len(got) and led["f_code_agrees_with_the_target"] >= SHARE * len(ok))
    use = [r["usage"] for r in got]
    out["usage"] = {k: round(float(np.mean([u[k] for u in use])), 1) for k in ("cache_write", "output", "seconds")}
    out["usage"]["tokens"] = int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use))
    out["usage"]["cost_usd"] = round(float(sum(u["cost_usd"] or 0 for u in use)), 2)
    return out


def lexicon_of(rows: list[dict]) -> dict:
    """The number the replies of one form gave each word: one value per reply that used the word."""
    out = {}
    for word, lo, hi in w.LEXICON:
        v = np.array([r["table"][word] for r in rows if r.get("parsed") and word in (r.get("table") or {})])
        if not len(v):
            continue
        common, n = Counter(np.round(v, 4)).most_common(1)[0]
        out[word] = {"replies": int(len(v)), "ours": [lo / 100, hi / 100, w.MEANS[word]], "median": round(float(np.median(v)), 4),
                     "quartiles": [round(float(q), 4) for q in np.quantile(v, [0.25, 0.75])], "least": round(float(v.min()), 4),
                     "most": round(float(v.max()), 4), "inside_our_range": int(((v >= lo / 100 - 1e-9) & (v <= hi / 100 + 1e-9)).sum()),
                     "at_our_middle": int((np.abs(v - w.MEANS[word]) <= 0.0005).sum()),
                     "mean_abs_points_from_our_middle": round(float(np.abs(v - w.MEANS[word]).mean() * 100), 2),
                     "commonest": float(common), "commonest_share": round(n / len(v), 3)}
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    rows = []
    for c in plan():
        it, form, arm = c["item"], c["form"], c["arm"]
        r = x.pick(recs, c["id"])
        row = {"id": c["id"], "form": form, "arm": arm, "family": it["family"], "size": it["cell"]["size"], "item": it["id"],
               "k": len(it["world"]["statements"]), "numbers_reference": it["posterior"], "lexicon_reference": it["lexicon"]["posterior"],
               "got": r is not None}
        if r is not None:
            row.update(read(r["reply"], it, form, arm))
            row["id_of_record"], row["canary_ok"] = r["id"], r["canary_ok"]
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["to"] = {"numbers": x.gap(row["p"], it["posterior"]), "lexicon": x.gap(row["p"], it["lexicon"]["posterior"])}
            row["to"]["reference"] = row["to"]["numbers" if form == "numbers" else "lexicon"]
            row["usage"] = e83.cli_usage(d, r["id"])
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")

    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0104", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2), "cells": {}}
    for form, arms in ARMS.items():
        for arm in arms:
            sub = [r for r in rows if r["form"] == form and r["arm"] == arm]
            out["cells"][f"{form}.{arm}"] = {"all": block(sub), **{f: block([r for r in sub if r["family"] == f]) for f in w.FAMILIES},
                                             **{s: block([r for r in sub if r["size"] == s]) for s in w.SIZES}}

    # the judgement: the replies' numbers for the words, by form
    by = {(r["form"], r["arm"], r["item"]): r for r in got}
    ids = [it["id"] for it in items()]
    its = {it["id"]: it for it in items()}
    out["words"] = {}
    for form in ("keyed", "words"):
        ok = [r for r in got if r["form"] == form and r.get("parsed")]
        tables = [r["table"] for r in ok]
        out["words"][form] = {"replies_with_a_table": len(ok), "by_word": lexicon_of(ok),
                              "tables_wholly_inside_our_ranges": int(sum(all(w.RANGE[k][0] / 100 - 1e-9 <= v <= w.RANGE[k][1] / 100 + 1e-9 for k, v in t.items()) for t in tables)),
                              "tables_out_of_order": int(sum(any(t[p] >= t[q] for p, q in zip(list(t), list(t)[1:])) for t in tables))}
    # the weights the answers give the lexicon's terms (1 on the prior and on the evidence, 0 on the redundant mass, is our reader)
    out["weights"] = {}
    for form, arm in (("numbers", "lpm"), ("keyed", "lpm"), ("words", "lpm"), ("words", "pm")):
        sub = [by[(form, arm, i)] for i in ids if (form, arm, i) in by]
        if len(sub) >= 16:
            terms = [{"terms": its[r["item"]]["terms"] if form == "numbers" else its[r["item"]]["lexicon"]["terms"]} for r in sub]
            out["weights"][f"{form}.{arm}"] = {k: {kk: round(vv, 3) for kk, vv in v.items()}
                                               for k, v in sc.response_function(np.array([r["p"] for r in sub]), terms, boot=1000).items()}
    # contrasts on the same items
    def paired(first: tuple, second: tuple, key: str) -> dict:
        both = [(by[(*first, i)], by[(*second, i)]) for i in ids if (*first, i) in by and (*second, i) in by]
        return {"items": len(both), "abs_logodds_distance": interval([p["to"][key] - q["to"][key] for p, q in both]),
                "mean_abs_logodds_gap_between_the_two_answers": round(float(np.mean([x.gap(p["p"], q["p"]) for p, q in both])), 4) if both else None,
                f"items_more_than_{TOL}_apart": int(sum(x.gap(p["p"], q["p"]) > TOL for p, q in both)),
                f"items_more_than_{WIDE}_apart": int(sum(x.gap(p["p"], q["p"]) > WIDE for p, q in both))}
    out["contrasts"] = {
        "keyed less numbers, each against its own reference": paired(("keyed", "lpm"), ("numbers", "lpm"), "reference"),
        "words less keyed, against the lexicon reference": paired(("words", "lpm"), ("keyed", "lpm"), "lexicon"),
        "words: ledger less probability alone, against the lexicon reference": paired(("words", "lpm"), ("words", "pm"), "lexicon"),
        "words: ledger less probability alone, against the reference of the drawn rates": paired(("words", "lpm"), ("words", "pm"), "numbers")}
    out["contrasts"]["asking_changes_the_answer"] = None
    ci = out["contrasts"]["words: ledger less probability alone, against the lexicon reference"]["abs_logodds_distance"]
    if ci is not None:
        out["contrasts"]["asking_changes_the_answer"] = bool(ci["low"] > 0 or ci["high"] < 0)
    # does the table named in the ledger call give the answer of the call that was not asked for it?
    named = {r["item"]: r["table"] for r in got if r["form"] == "words" and r["arm"] == "lpm" and r.get("parsed")}
    pooled = {word: v["median"] for word, v in out["words"]["words"]["by_word"].items()}
    across = {}
    for label, table_of in (("the table of the same item's ledger call", lambda i: named.get(i)),
                            ("the median table over all ledger calls", lambda i: pooled if all(v in pooled for v in used(its[i])) else None)):
        for other in ("pm", "lpm"):
            d_ = [x.gap(by[("words", other, i)]["p"], env.posterior(w.read_world(its[i]["world"], {**w.MEANS, **table_of(i)})))
                  for i in ids if ("words", other, i) in by and table_of(i) is not None]
            across[f"{label}, against the answers of words.{other}"] = {
                "replies": len(d_), "agree": int(sum(v <= TOL for v in d_)), f"within_{WIDE}": int(sum(v <= WIDE for v in d_)),
                "median_abs_logodds_distance": round(float(np.median(d_)), 4) if d_ else None}
    out["named_table_gives_the_answer"] = across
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
        reply, it = path.read_text(encoding="utf-8"), c["item"]
        seen += 1
        if x.ARMS[c["arm"]][0] == "answer":
            ok, why = bool(x.answers(reply)), "no probability line"
        else:
            led = x.parse_ledger(reply, len(it["world"]["statements"]), False, False)
            ok, why = led["parsed"], led["why"]
            if ok and c["form"] != "numbers":
                table, why = parse_table(reply, used(it))
                ok = table is not None
        canary = x.ITEM.match(x.tidy(reply)[-1]) is not None
        parsed += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}" + ("" if ok else f"  <- {why}") + ("" if canary else "  (no canary line)"))
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {parsed} of {seen} parse ({len(want)} in the check; the form's text stands if at least 14 parse)")


# ---------------------------------------------------------------- self-test (no model)

def write(it: dict, form: str, world: dict, table: dict | None, p: float, groups: list | None = None, alone: bool = False, digits: bool = True) -> str:
    """A ledger as a reader would return it who takes the item to be ``world``: grouped as given
    (default: the independent blocks), or with every source's probability taken alone."""
    rd = reading(world)
    before, lines = frozenset(), []
    for g in groups or x.blocks(world):
        lines.append((g, *(rd[1](g, frozenset()) if alone else rd[1](g, before))))
        before |= g
    text = x.write_ledger(world["prior"], lines, p, digits=digits).split("\n")
    if form != "numbers" and table is not None:
        text.insert(1, "WORDS: " + "; ".join(f"{k} = {x.fmt(v) if digits else repr(v)}" for k, v in table.items()))
    return "\n".join(text)


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its = items()
    ok: Counter = Counter()
    worst = 0.0
    for it in its:
        world, k = it["world"], len(it["world"]["statements"])
        lex, cautious = w.read_world(world, w.MEANS), w.read_world(world, w.READERS["cautious"])
        words = used(it)
        singles = [frozenset({i}) for i in range(k)]
        for groups in (None, singles):
            tag = "grouped" if groups is None else "one line a source"
            row = read(write(it, "numbers", world, None, it["posterior"], groups), it, "numbers", "lpm")
            ok[f"numbers, {tag}: the true ledger is sound and matches the drawn rates"] += row["parsed"] and row["class"] == "sound" and "numbers" in row["matches"]
            worst = max(worst, row["code_to"]["numbers"])
            row = read(write(it, "keyed", lex, {v: w.MEANS[v] for v in words}, it["lexicon"]["posterior"], groups), it, "keyed", "lpm")
            ok[f"keyed, {tag}: the ledger at the middles of the ranges is sound and matches the lexicon"] += (
                row["parsed"] and row["class"] == "sound" and "lexicon" in row["matches"] and "own" in row["matches"])
            worst = max(worst, row["code_to"]["lexicon"])
            table = {v: w.READERS["cautious"][v] for v in words}
            row = read(write(it, "words", cautious, table, it["readers"]["cautious"], groups), it, "words", "lpm")
            ok[f"words, {tag}: a ledger under another table is sound under that table"] += (
                row["parsed"] and row["class"] == "sound" and "own" in row["matches"] and row["table"] == {v: float(x.fmt(table[v])) for v in words})
            ok[f"words, {tag}: and is not taken for the lexicon's, where the two differ"] += (
                "lexicon" not in row["matches"] or all(abs(table[v] - w.MEANS[v]) < 1e-9 for v in words))
            worst = max(worst, row["code_to"]["own"])
        # the double counter under its own table: every source's probability taken alone
        table = {v: w.READERS["cautious"][v] for v in words}
        double = env.describe(cautious)["rules"]["independent"]
        row = read(write(it, "words", cautious, table, double, singles, alone=True), it, "words", "lpm")
        redundant = it["family"] == "F2" and x.gap(double, it["readers"]["cautious"]) > TOL
        ok["words: the double counter's ledger is seen as a wrong answer that its ledger gives"] += (
            (row["class"] == "wrong answer, ledger gives it" and not row["checks"]["own"]["all"]) if redundant else row["class"] == "sound")
        # a judgement off ours is not an error: the answer of the cautious reader is far from the lexicon reference and still sound
        row = read(write(it, "words", cautious, table, it["readers"]["cautious"]), it, "words", "lpm")
        ok["words: distance from the lexicon reference is kept beside the class"] += abs(row["self_to"]["lexicon"] - x.gap(it["readers"]["cautious"], it["lexicon"]["posterior"])) < 2e-3
        # an answer that leaves its ledger; a table that leaves its lines
        moved = env.sigmoid(env.logit(it["readers"]["cautious"]) + (0.5 if it["readers"]["cautious"] < 0.5 else -0.5))
        row = read(write(it, "words", cautious, table, moved), it, "words", "lpm")
        ok["words: an answer that leaves its ledger is seen"] += row["class"] == "wrong answer, ledger gives the right one"
        other = {v: w.READERS["bold"][v] for v in words}
        row = read(write(it, "words", cautious, other, it["readers"]["cautious"]), it, "words", "lpm")
        same = x.gap(it["readers"]["bold"], it["readers"]["cautious"]) <= TOL
        ok["words: lines that leave the table named are seen"] += same or (row["class"] != "sound" and not row["checks"]["own"]["all"])
        # replies that are not usable
        text = write(it, "words", cautious, table, it["readers"]["cautious"])
        no_line = "\n".join(ln for ln in text.split("\n") if not ln.startswith("WORDS:"))
        short = text.replace(f"{words[0]} = {x.fmt(table[words[0]])}", "", 1).replace("WORDS: ; ", "WORDS: ").replace("; ;", ";")
        r1, r2 = read(no_line, it, "words", "lpm"), read(short, it, "words", "lpm")
        ok["words: a reply without the words line, or with a word left out, is not well formed"] += (
            (not r1["parsed"] and r1["why"] == "no words line") and (not r2["parsed"] or len(words) == 0) and r1["f_self"] is not None)
        ok["the probability-only reply is read"] += read(f"PROBABILITY: {it['lexicon']['posterior']:.4f}\nITEM 0000ABCD", it, "words", "pm")["f_self"] is not None
    table, why = parse_table('WORDS: "Usually" = 85%; rarely = .1; often = 0.7000.', ["rarely", "often", "usually"])
    parser = (table == {"rarely": 0.1, "often": 0.7, "usually": 0.85} and why is None
              and parse_table("WORDS: usually = 0.85; usually = 0.8", ["usually"])[1] == "a word with two rates"
              and parse_table("WORDS: usually 0.85", ["usually"])[1] == "a words entry that is not word = rate"
              and parse_table("WORDS: usually = 1.2", ["usually"])[1] == "a number outside its range"
              and parse_table("PRIOR: 0.2", ["usually"])[1] == "no words line")
    plan_ = plan()
    counts = {k: f"{v} of {len(its)}" for k, v in ok.items()}
    full = all(v == len(its) for v in ok.values())
    out = {"version": VERSION, "items": len(its), "items_by_family_and_size": dict(sorted(Counter(f"{it['family']} {it['cell']['size']}" for it in its).items())),
           "calls": len(plan_), "calls_by_form_and_arm": dict(sorted(Counter(f"{c['form']}.{c['arm']}" for c in plan_).items())),
           "form_check_calls": len(check_ids()), "checks": counts, "words_line_parser": parser,
           "largest_log_odds_shift_from_rounding_to_four_digits": round(worst, 5),
           "longest_prompt_characters": {f: max(len(c["prompt"]) for c in plan_ if c["form"] == f) for f in ARMS},
           "words_used_by_the_items": {v: sum(v in used(it) for it in its) for v in w.WORDS},
           "sha256_form_text": hashlib.sha256(json.dumps([x.HEAD, x.LINE_P, x.L1_PRIOR, x.L1_EVID, L1_WORDS, e83.ASK_P], sort_keys=True).encode()).hexdigest()}
    passed = full and parser and worst < TOL / 2 and len({c["id"] for c in plan_}) == len(plan_)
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
