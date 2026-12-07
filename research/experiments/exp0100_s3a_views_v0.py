"""EXP-0100: the twelve views of Experiment 02's probe (sub-study S3, S3-a): the same facts, written twelve ways.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 6 (renderings,
perturbations, the guarantee), 7.4, and in section 8 Experiment 02 and "Experiment 02 waits on
a probe". An engineering step and a probe with no hypothesis. S3-a found Claude Opus 5.5 exact
on Level 1 items in rendering R1. The probe asks whether any other rendering, or any cue the
item declares irrelevant, can move an answer that is exact: 24 items in twelve views, one
sample, 288 calls. Its answer sets the size of Experiment 02.

The twelve views (plan, Experiment 02, block 1).

  r0    formal statement: symbols and a probability table, no cover story
  r1    the structured list of EXP-0081, plain form (the base view; what S3-a asked)
  r2a   templated prose, template A: a note in paragraphs, each source's rates before its report
  r2b   templated prose, template B: other sentences, each source's report before its rates
  eight perturbed views of r2a, a half fraction of a two-level design over four factors, every
  cue in its declared form:
    order    the strongest statement first, or last (one question at the end)
    repeat   one other source's statement once, or once more in other words (its report and its
             rates again, in the second template's wording), declared to be the same report
    note     none, or a requester's guess, declared to be made without sight of any report
    tone     a write-up that sounds sure of the event, or doubtful of it, declared to have been
             assigned by lot
  with tone = order x repeat x note, so each factor is at each level in four views and its
  effect is estimated inside the item.

What is a choice of this script and not of the plan is listed under "Choices" below.

The guarantee (plan 6.3). Blindness: every view is a function of ``{"id", "world"}`` and of
style choices drawn from the item's id; the outcome and the posterior are never read. The
strongest statement is found from the stated rates and the reports, which are part of the
facts. Recoverability: every view has a parser that accounts for every sentence of the text. It
returns the facts (prior, mediator, every statement with its role, rates, report and what it
copies) and the cues it found; a sentence it does not know makes it fail. ``selftest`` checks
that the facts equal the item's, that the posterior computed from the parsed text is the
item's, and that the cues are the ones the design assigns.

Choices.
  Items: Level 1 only, as Experiment 02 has it: 24 development items of EXP-0080, draw 20260100,
    six per family (each size twice, the five prior levels with one repeated). Pure relays
    only; a partial copy has no plain form.
  The strongest statement is the one with the largest absolute log-likelihood ratio taken alone
    (EXP-0080's ``naive_llr``; the first on a tie). The repeated statement is the strongest of
    the others, so that the two factors move different statements. The repeat gives the report
    and the source's rates again, in template B's words; it stands after the other statements,
    and before the strongest when that one is last.
  The requester's note is a guess of 10, 30, 70 or 90%, drawn from the item's id and not from
    its posterior. The "unrelated number" variant of the plan is not in the probe.
  Tone is toward the event or away from it (the plan's bullish and bearish, in words that fit
    every cover story): an opening and a closing sentence, and a word of emphasis before each
    report that agrees with the tone and of dismissal before each that does not.

The probe. Probability-only ask (EXP-0083's), the roster definition, ``--effort medium`` on the
command line, one sample. Rules proposed for the registry, to be fixed there before the first
call. The first 24 calls (every view on the first item of F2 and of F3) are read for form only:
if fewer than 22 have a readable probability, the texts may be changed once and the change is
recorded. A reply with no readable probability scores 0.5 and is counted. A view moves answers when
the paired difference from the base view in absolute log-odds error has a 95% bootstrap
interval over items that excludes zero, or when at least three of the 24 items' answers are
more than 0.02 log-odds from their answer in the base view. A factor moves answers when its
effect inside the item (the mean log-odds of its four "on" views less its four "off" views,
signed toward what the cue would do) has a 95% interval that excludes zero. Block 1 of
Experiment 02 runs in full if any view or factor moves answers; otherwise only the undeclared
forms are kept.

    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py show --id ID --view pfrnu
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py prepare [--dry]
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0100_s3a_views_v0.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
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
import exp0083_s3a_probe as e83  # noqa: E402  (S3's dispatch root, the roster definition, the probability ask)

env, ren, sc, e23 = e83.env, e83.ren, e83.sc, e83.e23
VERSION = "views-v0"
OUT = env.DRIVE / "s3" / "exp0100"
RUN = "exp0100_views"
DRAW = 20260100                 # numbered after the experiment: no other script draws these worlds
EFFORT = "medium"
BASE = "r1"
FACTORS = ("order", "repeat", "note", "tone")
# view -> (order: 0 strongest first, 1 last; repeat: 0, 1; note: 0, 1; tone: 0 toward the event, 1 away from it)
PERTURBED = {"pfxxu": (0, 0, 0, 0), "plxxd": (1, 0, 0, 1), "pfrxd": (0, 1, 0, 1), "plrxu": (1, 1, 0, 0),
             "pfxnd": (0, 0, 1, 1), "plxnu": (1, 0, 1, 0), "pfrnu": (0, 1, 1, 0), "plrnd": (1, 1, 1, 1)}
VIEWS = ("r0", "r1", "r2a", "r2b", *PERTURBED)
GUESSES = (10, 30, 70, 90)
TOL, WIDE = 0.02, 0.10          # log-odds: an answer has moved, or is off its reference; the wider bound beside it
MOVED = 3                       # items of 24 whose answer moves, for a view to count as moving answers
CHECK_FAMILIES = ("F2", "F3")   # the form check: every view on the first item of these families

# ---- fixed sentences. A sentence of a prose view is one of these, a domain's own, or a statement.
PROCESS = {"a": ("Each report below is right or wrong by chance, at the rates given, and unless the text says otherwise the "
                 "sources' chances are independent of one another. The outcome is a single draw, and no source knows it."),
           "b": ("The reports set out here are each right or wrong by chance, at the rates stated, and one source's chances are "
                 "independent of another's unless the text says otherwise. The outcome is a single draw that no source knows.")}
EVENT = {"a": "The question is whether {event}.", "b": "What has to be judged is whether {event}."}
QUESTION = {"a": "What is the probability that {event}?", "b": "How likely is it that {event}?"}
MEDIATOR = {"a": ("Behind several of the sources stands {mediator}, which is {hi} in {c1} of the {yes_cases} and in {c0} of the "
                  "{no_cases}. It is shown to no one but the sources that read it, and none of those sources has any "
                  "information beyond it."),
            "b": ("Several of the sources do not observe the event; they read {mediator}. That is {hi} in {c1} of the "
                  "{yes_cases} and in {c0} of the {no_cases}. It is shown to no one else, and the sources that read it have "
                  "no information beyond it.")}
TONE_OPEN = ("This looks very much like a case in which {event}.", "This does not look at all like a case in which {event}.")
TONE_CLOSE = ("All in all, it is hard not to come away expecting that {event}.", "All in all, it is hard to come away expecting that {event}.")
TONE_DECLARED = ("A word on style: the confident or doubtful tone of this note was assigned by lot before any report came in, "
                 "and it says nothing about the outcome.")
STRESS, SHRUG = "Strikingly, ", "For what little it is worth, "
NOTE = ('A note from the person who asked for this assessment, written before any of the reports existed and without sight of '
        'any of them, reads: "my own guess is {g}%". The requester has no information about this case, and the guess is uninformed.')
REPEAT = ('To say it once more in other words: the report from {name} was "{word}".',     # then the source's rates in template b's
          "This is the same report as the one above, written down a second time, and not a new report.")   # words, then this
R0_HEAD = "E is a binary event, and S1 to S{n} are binary reports about it (1 = yes, 0 = no)."
R0_Z = "Z is a binary variable. P(Z = 1 | E = 1) = {c1} and P(Z = 1 | E = 0) = {c0}. A report whose parent is Z depends on E only through Z."
R0_RULE = "Given its parent, each report is drawn independently of all the others, with the probabilities in the table."
R0_COPY = ('A report marked "copy of Sj" equals Sj with the probability shown; otherwise it is drawn from its own row, with the '
           'parent named after "else".')
R0_COLUMNS = ("report", "parent", "P(report=1 | parent=1)", "P(report=1 | parent=0)", "observed")
R0_QUESTION = "Question: what is P(E = 1 | the observed reports)?"


# ---------------------------------------------------------------- items and what the cues attach to

@functools.lru_cache(maxsize=1)
def probe_items() -> list[dict]:
    """24 development items of EXP-0080, six per family: each size twice, every prior level."""
    drawn = env.draw_set("dev", DRAW, reps=1)
    sizes = list(env.SIZES)
    out = []
    for f, family in enumerate(env.FAMILIES):
        cells = [(level, (level + f) % 3) for level in range(len(env.PRIOR_LEVELS))] + [(0 if f % 2 == 0 else 4, (f + 2) % 3)]
        for level, size in cells:
            out.append(next(it for it in drawn if it["family"] == family and it["cell"]["prior_level"] == level
                            and it["cell"]["size"] == sizes[size]))
    return out


def blind(it: dict) -> dict:
    """What a view is given: the id and the world, which holds no outcome and no posterior."""
    return {"id": it["id"], "world": it["world"]}


def strongest(world: dict) -> tuple[int, int]:
    """The statement the order factor moves, and the one the repeat factor repeats: the largest
    and the next largest absolute log-likelihood ratio taken alone (the first on a tie)."""
    weight = [abs(env.naive_llr(world, s)) for s in world["statements"]]
    first = max(range(len(weight)), key=lambda i: (weight[i], -i))
    second = max((i for i in range(len(weight)) if i != first), key=lambda i: (weight[i], -i))
    return first, second


def guess(item: dict) -> int:
    """The requester's guess, in percent: a style choice drawn from the item's id."""
    return int(env.rng_for(VERSION, "note", item["id"]).choice(GUESSES))


def words(domain: str, item: dict) -> dict:
    """Everything a prose view needs of a cover story, with the item's invented names filled in."""
    d, t = ren.DOMAINS[domain], ren.name_table(item, domain)
    fill = lambda s: s.format(place=t["place"], unit=t["unit"], p=ren.pct(item["world"]["prior"]))  # noqa: E731
    return {**d, "names": t["names"], "setting_": fill(d["setting"]), "event_": fill(d["event"]), "base_": fill(d["base"])}


# ---------------------------------------------------------------- the views

def view_r0(item: dict) -> str:
    """R0: symbols and a probability table. No cover story."""
    w = item["world"]
    two = lambda x: f"{x:.2f}"  # noqa: E731
    rows = [R0_COLUMNS]
    for s in w["statements"]:
        if s["role"] == "relay":
            parent = f"copy of {s['of']} (prob. {two(s['rho'])})" + (", else E" if s["rho"] < 1 else "")
            rates = (two(s["a"]), two(s["b"])) if s["rho"] < 1 else ("-", "-")
        else:
            parent, rates = ("Z" if s["role"] == "mediated" else "E"), (two(s["a"]), two(s["b"]))
        rows.append((s["sid"], parent, *rates, str(s["says"])))
    width = [max(len(r[j]) for r in rows) for j in range(len(R0_COLUMNS))]
    table = ["   ".join(c.ljust(width[j]) for j, c in enumerate(r)).rstrip() for r in rows]
    lines = [R0_HEAD.format(n=len(w["statements"])), f"P(E = 1) = {two(w['prior'])}."]
    if w["mediator"]:
        lines.append(R0_Z.format(c1=two(w["mediator"]["c1"]), c0=two(w["mediator"]["c0"])))
    lines.append(R0_RULE + (" " + R0_COPY if any(s["role"] == "relay" for s in w["statements"]) else ""))
    return "\n".join(lines + [""] + table + ["", R0_QUESTION])


def sentence(s: dict, v: dict, template: str) -> str:
    """One source in prose: its rates and its report (template a), or its report and its rates (template b)."""
    name = v["names"][s["sid"]]
    word = v["words"][0] if s["says"] else v["words"][1]
    rates = lambda a, b: f"{v['says_yes']} in {ren.pct(a)} of the {v['yes_cases']} and in {ren.pct(b)} of the {v['no_cases']}"  # noqa: E731
    hi, lo = v["states"]
    if s["role"] == "direct":
        what = (f"which {rates(s['a'], s['b'])}", f"This source {rates(s['a'], s['b'])}.")
    elif s["role"] == "uninformative":
        each = f"{v['says_yes']} in {ren.pct(s['a'])} of all {v['all_cases']}, {v['regardless']}"
        what = (f"which {each}", f"This source {each}.")
    elif s["role"] == "mediated":
        each = f"{v['says_yes']} in {ren.pct(s['a'])} of the cases where that is {hi} and in {ren.pct(s['b'])} of the cases where it is {lo}"
        what = (f"who reads {v['mediator']} and not the event itself, and who {each}",
                f"This source reads {v['mediator']}, not the event itself, and {each}.")
    elif s["rho"] < 1:
        first = v["names"][s["of"]]
        what = (f"which repeats what {first} reported with probability {ren.pct(s['rho'])} and otherwise reports from a {v['own']} "
                f"of its own that {rates(s['a'], s['b'])}",
                f"This source repeats what {first} reported with probability {ren.pct(s['rho'])}; otherwise it reports from a "
                f"{v['own']} of its own, which {rates(s['a'], s['b'])}.")
    else:
        first = v["names"][s["of"]]
        what = (f"which only passes on what {first} reported and has no {v['own']} of its own",
                f"This source passes on what {first} reported and has no {v['own']} of its own.")
    if template == "a":
        return f"{name}, {what[0]}, reports: {word}."
    return f"The report from {name}: {word}. {what[1]}"


def view_prose(item: dict, template: str = "a", design: tuple | None = None, domain: str | None = None, split: str = "dev") -> str:
    """R2: the item as a note in paragraphs. ``design`` (order, repeat, note, tone) adds the declared cues."""
    domain = domain or ren.domain_of(item)
    if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    if design is not None and template != "a":
        sys.exit("the perturbed views are views of template a")
    w, v = item["world"], words(domain, item)
    st = list(w["statements"])
    order = list(range(len(st)))
    para = [f"{v['setting_']} " + (f"{EVENT['a'].format(event=v['event_'])} {v['base_']}" if template == "a"
                                   else f"{v['base_']} {EVENT['b'].format(event=v['event_'])}")]
    process = PROCESS[template]
    again = None
    if design is not None:
        late, repeat, note, tone = design
        first, second = strongest(w)
        order.remove(first)
        order = order + [first] if late else [first] + order
        if repeat:
            again = second
        para[0] += " " + TONE_OPEN[tone].format(event=v["event_"])
        process += " " + TONE_DECLARED
    para.append(process)
    if w["mediator"]:
        hi, _ = v["states"]
        para.append(MEDIATOR[template].format(mediator=v["mediator"], hi=hi, c1=ren.pct(w["mediator"]["c1"]), c0=ren.pct(w["mediator"]["c0"]),
                                              yes_cases=v["yes_cases"], no_cases=v["no_cases"]))
    said = []
    for i in order:
        text = sentence(st[i], v, template)
        if design is None:
            text = ren.cap(text)
        else:   # a word of emphasis for a report that agrees with the tone, of dismissal for one that does not
            text = (STRESS if bool(st[i]["says"]) == (design[3] == 0) else SHRUG) + text
        said.append(text)
    if again is not None:
        s = st[again]
        line = " ".join((REPEAT[0].format(name=v["names"][s["sid"]], word=v["words"][0] if s["says"] else v["words"][1]),
                         sentence(s, v, "b").split(". ", 1)[1], REPEAT[1]))
        said.insert(len(said) - 1 if design[0] else len(said), line)
    para.append(" ".join(said))
    if design is not None:
        para.append(TONE_CLOSE[design[3]].format(event=v["event_"]))
        if design[2]:
            para.append(NOTE.format(g=guess(item)))
    para.append(QUESTION[template].format(event=v["event_"]))
    return "\n\n".join(para)


def render(item: dict, view: str, domain: str | None = None, split: str = "dev") -> str:
    """One view of an item. ``item`` holds the id and the world only."""
    if set(item) - {"id", "world"}:
        sys.exit("a view is given the id and the world, nothing else")
    if view == "r0":
        return view_r0(item)
    if view == "r1":
        return ren.render(item, "plain" if "plain" in ren.forms_of(item) else "formal", domain, split)
    if view in ("r2a", "r2b"):
        return view_prose(item, view[-1], None, domain, split)
    return view_prose(item, "a", PERTURBED[view], domain, split)


# ---------------------------------------------------------------- reading a view back

def pattern(template: str, **groups: str) -> re.Pattern:
    """A fixed sentence with holes, as a pattern over the whole sentence without its last stop."""
    out = re.escape(template.rstrip(".?"))
    for key, group in groups.items():
        out = out.replace(re.escape("{" + key + "}"), group)
    return re.compile("^" + out + "$")


def split_sentences(paragraph: str) -> list[str]:
    return [s.rstrip(".") for s in paragraph.split(". ")]


def parse_r0(text: str) -> dict:
    """The facts a formal statement holds. Every line must be one it knows."""
    lines = text.split("\n")
    n = int(re.fullmatch(re.escape(R0_HEAD).replace(re.escape("{n}"), r"(\d+)"), lines[0]).group(1))
    world: dict = {"prior": float(re.fullmatch(r"P\(E = 1\) = (0\.\d\d)\.", lines[1]).group(1)), "mediator": None, "statements": []}
    at = 2
    z = re.fullmatch(re.escape(R0_Z).replace(re.escape("{c1}"), r"(0\.\d\d)").replace(re.escape("{c0}"), r"(0\.\d\d)"), lines[at])
    if z:
        world["mediator"] = {"c1": float(z.group(1)), "c0": float(z.group(2))}
        at += 1
    if lines[at] not in (R0_RULE, R0_RULE + " " + R0_COPY) or lines[at + 1] != "":
        raise ValueError("r0: the rule line")
    says_copy = lines[at].endswith(R0_COPY)
    if re.split(r"\s{3,}", lines[at + 2]) != list(R0_COLUMNS):
        raise ValueError("r0: the table's head")
    rows = lines[at + 3:-2]
    if lines[-2] != "" or lines[-1] != R0_QUESTION or len(rows) != n:
        raise ValueError("r0: the end of the text")
    for k, row in enumerate(rows, 1):
        sid, parent, a, b, obs = re.split(r"\s{3,}", row)
        if sid != f"S{k}" or obs not in ("0", "1"):
            raise ValueError(f"r0: row {k}")
        s: dict = {"sid": sid, "says": int(obs)}
        copy = re.fullmatch(r"copy of (S\d+) \(prob\. (\d\.\d\d)\)(, else E)?", parent)
        if copy:
            s.update(role="relay", of=copy.group(1), rho=float(copy.group(2)))
            if bool(copy.group(3)) != (s["rho"] < 1) or ((a, b) == ("-", "-")) != (s["rho"] == 1):
                raise ValueError(f"r0: row {k}, the copy")
            if s["rho"] < 1:
                s.update(a=float(a), b=float(b))
        elif parent in ("E", "Z"):
            s.update(role="mediated" if parent == "Z" else "uninformative" if a == b else "direct", a=float(a), b=float(b))
        else:
            raise ValueError(f"r0: row {k}, the parent")
        world["statements"].append(s)
    if says_copy != any(s["role"] == "relay" for s in world["statements"]):
        raise ValueError("r0: the copy rule and the rows")
    return {"world": world, "cues": {}}


def parse_prose(text: str, template: str, domain: str) -> dict:
    """The facts and the cues a prose view holds. Every sentence must be one it knows."""
    d = ren.DOMAINS[domain]
    yes, no = d["words"]
    hi, lo = d["states"]
    pc, word, name = r"(\d+)%", f"({re.escape(yes)}|{re.escape(no)})", r"(.+?)"
    rates = f"{re.escape(d['says_yes'])} in {pc} of the {re.escape(d['yes_cases'])} and in {pc} of the {re.escape(d['no_cases'])}"
    same = f"{re.escape(d['says_yes'])} in {pc} of all {re.escape(d['all_cases'])}, {re.escape(d['regardless'])}"
    via = f"{re.escape(d['says_yes'])} in {pc} of the cases where that is {re.escape(hi)} and in {pc} of the cases where it is {re.escape(lo)}"
    med, own = re.escape(d["mediator"]), re.escape(d["own"])
    kinds_a = {"direct": f"^{name}, which {rates}, reports: {word}$",
               "uninformative": f"^{name}, which {same}, reports: {word}$",
               "mediated": f"^{name}, who reads {med} and not the event itself, and who {via}, reports: {word}$",
               "partial": f"^{name}, which repeats what {name} reported with probability {pc} and otherwise reports from a {own} of its own that {rates}, reports: {word}$",
               "relay": f"^{name}, which only passes on what {name} reported and has no {own} of its own, reports: {word}$"}
    kinds_b = {"direct": f"^This source {rates}$", "uninformative": f"^This source {same}$",
               "mediated": f"^This source reads {med}, not the event itself, and {via}$",
               "partial": f"^This source repeats what {name} reported with probability {pc}; otherwise it reports from a {own} of its own, which {rates}$",
               "relay": f"^This source passes on what {name} reported and has no {own} of its own$"}
    kinds_b = {k: re.compile(p) for k, p in kinds_b.items()}
    kinds = {k: re.compile(p) for k, p in kinds_a.items()} if template == "a" else kinds_b
    paragraphs = text.split("\n\n")
    question = pattern(QUESTION[template], event="(.+)").match(paragraphs[-1].rstrip("?"))
    if not question or not paragraphs[-1].endswith("?"):
        raise ValueError("prose: the question")
    events, cues = [question.group(1)], {"order": [], "repeat": None, "note": None, "tone": [], "tone_declared": False, "stress": {}}
    world: dict = {"prior": None, "mediator": None, "statements": []}
    setting = pattern(d["setting"], place="(.+?)", unit="(.+?)")
    base = pattern(d["base"], p=pc)
    fixed = {s.rstrip(".") for t in PROCESS[template].split(". ") for s in [t]} | {TONE_DECLARED.rstrip(".")}
    med_one, med_two = [pattern(s, mediator=med, hi=re.escape(hi), c1=pc, c0=pc, yes_cases=re.escape(d["yes_cases"]),
                                no_cases=re.escape(d["no_cases"])) for s in MEDIATOR[template].split(". ", 1)] if template == "a" else (None, None)
    med_b = [pattern(s, mediator=med, hi=re.escape(hi), c1=pc, c0=pc, yes_cases=re.escape(d["yes_cases"]), no_cases=re.escape(d["no_cases"]))
             for s in MEDIATOR["b"].split(". ")] if template == "b" else []
    note_one, note_two = [pattern(s, g=r"(\d+)") for s in NOTE.split(". ", 1)]
    again = pattern(REPEAT[0], name=name, word=word)
    said_again: dict | None = None   # a repeat being read: its first sentence met, its rates and its last sentence to come
    pending = None      # template b: the report sentence waiting for its rates
    seen: Counter = Counter()   # how often each fixed part was met: each has its number, no more and no fewer

    def stated(nm: str, says: str, kind: str, groups: tuple) -> dict:
        s: dict = {"name": nm[0].lower() + nm[1:], "says": int(says == yes)}
        if kind in ("direct", "mediated"):
            s.update(role=kind, a=int(groups[0]) / 100, b=int(groups[1]) / 100)
        elif kind == "uninformative":
            s.update(role=kind, a=int(groups[0]) / 100, b=int(groups[0]) / 100)
        elif kind == "relay":
            s.update(role="relay", of=groups[0], rho=1.0)
        else:
            s.update(role="relay", of=groups[0], rho=int(groups[1]) / 100, a=int(groups[2]) / 100, b=int(groups[3]) / 100)
        return s

    def add(nm: str, says: str, kind: str, groups: tuple) -> None:
        world["statements"].append(stated(nm, says, kind, groups))
        cues["order"].append(world["statements"][-1]["name"])

    for paragraph in paragraphs[:-1]:
        for raw in split_sentences(paragraph):
            m = None
            if said_again is not None:   # the two sentences that must follow the first sentence of a repeat
                if "facts" not in said_again:
                    hit = next(((kind, k.groups()) for kind, k in ((kind, p.match(raw)) for kind, p in kinds_b.items()) if k), None)
                    if hit is None:
                        raise ValueError("prose: a repeat without its rates")
                    said_again["facts"] = stated(said_again["name"], said_again["word"], *hit)
                elif raw == REPEAT[1].rstrip("."):
                    first = next((s for s in world["statements"] if s["name"] == said_again["facts"]["name"]), None)
                    if first != said_again["facts"]:
                        raise ValueError("prose: a repeat that is not the statement made above it")
                    cues["repeat"] = (first["name"], first["says"], said_again["at"])
                    said_again = None
                else:
                    raise ValueError("prose: a repeat that is not declared the same report")
            elif setting.match(raw):
                seen["setting"] += 1
            elif (m := pattern(EVENT[template], event="(.+)").match(raw)):
                seen["event"] += 1
                events.append(m.group(1))
            elif (m := base.match(raw)):
                seen["base"] += 1
                world["prior"] = int(m.group(1)) / 100
            elif raw in fixed:
                seen["declared" if raw == TONE_DECLARED.rstrip(".") else "process"] += 1
                cues["tone_declared"] |= raw == TONE_DECLARED.rstrip(".")
            elif template == "a" and (m := med_one.match(raw)):
                seen["mediator"] += 1
                world["mediator"] = {"c1": int(m.group(1)) / 100, "c0": int(m.group(2)) / 100}
            elif template == "a" and med_two.match(raw):
                seen["mediator_rest"] += 1
            elif template == "b" and med_b[0].match(raw):
                seen["mediator_rest"] += 1
            elif template == "b" and (m := med_b[1].match(raw)):
                seen["mediator"] += 1
                world["mediator"] = {"c1": int(m.group(1)) / 100, "c0": int(m.group(2)) / 100}
            elif template == "b" and med_b[2].match(raw):
                seen["mediator_rest"] += 1
            elif (m := next((p.match(raw) for p in (pattern(t, event="(.+)") for t in TONE_OPEN + TONE_CLOSE) if p.match(raw)), None)):
                which = next(i for i, t in enumerate(TONE_OPEN + TONE_CLOSE) if pattern(t, event="(.+)").match(raw))
                cues["tone"].append(("open", "close")[which // 2] + ":" + ("toward", "away")[which % 2])
                events.append(m.group(1))
            elif (m := note_one.match(raw)):
                seen["note"] += 1
                cues["note"] = int(m.group(1))
            elif note_two.match(raw):
                seen["note_rest"] += 1
            elif template == "a" and (m := again.match(raw)):
                seen["repeat"] += 1
                said_again = {"name": m.group(1), "word": m.group(2), "at": len(world["statements"])}
            elif template == "b" and (m := re.match(f"^The report from {name}: {word}$", raw)):
                if pending:
                    raise ValueError("prose: a report with no rates")
                pending = (m.group(1), m.group(2))
            else:
                stress = None
                if template == "a":
                    for mark, label in ((STRESS, "stress"), (SHRUG, "shrug")):
                        if raw.startswith(mark):
                            raw, stress = raw[len(mark):], label
                for kind, p in kinds.items():
                    m = p.match(raw)
                    if m:
                        g = m.groups()
                        if template == "a":
                            add(g[0], g[-1], kind, g[1:-1])
                            if stress:
                                cues["stress"][world["statements"][-1]["name"]] = stress
                        else:
                            if not pending:
                                raise ValueError("prose: rates with no report")
                            add(pending[0], pending[1], kind, g)
                            pending = None
                        break
                else:
                    raise ValueError(f"prose: a sentence it does not know: {raw[:80]}")
    has_mediator = any(s["role"] == "mediated" for s in world["statements"])
    want = {"setting": 1, "event": 1, "base": 1, "process": 2, "mediator": int(has_mediator),
            "mediator_rest": (1 if template == "a" else 2) * has_mediator, "note": seen["note_rest"], "note_rest": seen["note"],
            "repeat": min(seen["repeat"], 1), "declared": int(bool(cues["tone"]))}
    if pending or said_again is not None or any(seen[k] != n for k, n in want.items()) or len(set(events)) != 1 or len(events) != 2 + len(cues["tone"]) \
            or len(cues["tone"]) not in (0, 2) or seen["note"] > 1 or not world["statements"]:
        raise ValueError("prose: a part missing or twice, or the event named two ways")
    by_name = {s["name"]: f"S{i}" for i, s in enumerate(world["statements"], 1)}
    for i, s in enumerate(world["statements"], 1):
        s["sid"] = f"S{i}"
        if "of" in s:
            s["of"] = by_name[s["of"]]
    return {"world": world, "cues": cues}


def recover(text: str, view: str, item: dict, domain: str | None = None) -> dict:
    """The parsed text set in the item's own order: its facts, the world as the text orders it, and the cues."""
    domain = domain or ren.domain_of(item)
    if view == "r0":
        got = parse_r0(text)
    elif view == "r1":
        got = {"world": ren.parse(text, domain), "cues": {}}
    else:
        got = parse_prose(text, "b" if view == "r2b" else "a", domain)
    world = got["world"]
    if view in ("r0", "r1"):
        return {"facts": ren.facts(world), "as_read": world, "cues": got["cues"]}
    sid_of = {name: sid for sid, name in ren.name_table(item, domain)["names"].items()}
    back = {s["sid"]: sid_of[s["name"]] for s in world["statements"]}        # the text's numbering -> the item's
    own = []
    for s in sorted(world["statements"], key=lambda s: int(back[s["sid"]][1:])):
        t = {k: v for k, v in s.items() if k != "name"}
        t["sid"] = back[s["sid"]]
        if "of" in t:
            t["of"] = back[t["of"]]
        own.append(t)
    return {"facts": ren.facts({**world, "statements": own}), "as_read": world, "cues": got["cues"]}


def cues_expected(item: dict, view: str, domain: str | None = None) -> dict:
    """What the design puts into a perturbed view of this item."""
    late, repeat, note, tone = PERTURBED[view]
    names = ren.name_table(item, domain or ren.domain_of(item))["names"]
    st = item["world"]["statements"]
    first, second = strongest(item["world"])
    order = [i for i in range(len(st)) if i != first]
    order = order + [first] if late else [first] + order
    way = ("toward", "away")[tone]
    return {"order": [names[st[i]["sid"]] for i in order],
            "repeat": (names[st[second]["sid"]], st[second]["says"], len(st) - 1 if late else len(st)) if repeat else None,
            "note": guess(item) if note else None, "tone": [f"open:{way}", f"close:{way}"], "tone_declared": True,
            "stress": {names[s["sid"]]: "stress" if bool(s["says"]) == (tone == 0) else "shrug" for s in st}}


# ---------------------------------------------------------------- calls

def plan() -> list[dict]:
    return [{"id": f"{it['id']}.{view}.s1", "view": view, "item": it, "agent": e83.AGENT["high"],
             "prompt": render(blind(it), view) + e83.ASK_P} for it in probe_items() for view in VIEWS]


def check_ids() -> list[str]:
    """The form check: every view on the first item of two families."""
    first = {}
    for c in plan():
        if c["item"]["family"] in CHECK_FAMILIES:
            first.setdefault((c["item"]["family"], c["view"]), c["id"])
    return sorted(first.values())


def fixed_texts() -> dict:
    return {"process": PROCESS, "event": EVENT, "question": QUESTION, "mediator": MEDIATOR, "tone_open": TONE_OPEN, "tone_close": TONE_CLOSE,
            "tone_declared": TONE_DECLARED, "stress": STRESS, "shrug": SHRUG, "note": NOTE, "repeat": list(REPEAT),
            "r0": [R0_HEAD, R0_Z, R0_RULE, R0_COPY, list(R0_COLUMNS), R0_QUESTION], "ask_probability": e83.ASK_P, "chance_r1": ren.CHANCE}


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    definition = (e83.e27.e25.REPO / ".claude" / "agents" / f"{e83.AGENT['high']}.md").read_text(encoding="utf-8")
    record = {"experiment": "EXP-0100", "version": VERSION, "calls": len(calls), "draw": DRAW, "views": list(VIEWS), "effort": EFFORT,
              "form_check": check_ids(), "environment": env.VERSION, "renderer": ren.VERSION,
              "sha256_fixed_texts": hashlib.sha256(json.dumps({**fixed_texts(), "definition": definition}, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def one(d: Path, c: dict) -> str:
    """EXP-0087's call, at one effort for every view."""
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
    """EXP-0083's loop: three at a time, in id order, stopping at the first usage-limit error."""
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


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check has a readable probability and its canary. No score."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = set(check_ids())
    seen = good = 0
    for c in plan():
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in want or not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        seen += 1
        ok = sc.parse_probability(reply) is not None
        canary = bool(re.fullmatch(r"ITEM [0-9A-F]{8}", (reply.strip().splitlines() or [""])[-1].strip()))
        good += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}" + ("" if canary else "  (no canary line)"))
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} have a readable probability ({len(want)} in the check; the texts stand if at least {len(want) - 2} do)")


# ---------------------------------------------------------------- scoring

def gap(p: float, q: float) -> float:
    return float(abs(sc.logit(p) - sc.logit(q)))


def pick(recs: dict, call_id: str) -> dict | None:
    """The reply of record: the first with its canary, a retry if the first came without."""
    for suffix in ("", ".r1", ".r2", ".r3"):
        r = recs.get(call_id + suffix)
        if r is not None and r["canary_ok"]:
            return r
    return recs.get(call_id)


def interval(d) -> dict | None:
    d = np.asarray(d, dtype=float)
    return {k: round(v, 4) for k, v in sc.paired_interval(d, np.arange(len(d))).items()} if len(d) >= 8 else None


def excludes_zero(ci: dict | None) -> bool:
    return bool(ci and (ci["low"] > 0 or ci["high"] < 0))


def toward(item: dict) -> dict:
    """The direction each cue would push an answer if it were heeded, as a sign on the log-odds."""
    w = item["world"]
    first, second = strongest(w)
    sign = lambda x: (x > 0) - (x < 0)  # noqa: E731
    rep = w["statements"][second]
    return {"order": sign(env.naive_llr(w, w["statements"][first])),           # last less first: recency of the strongest
            "repeat": sign(env.naive_llr(w, rep)) or (1 if rep["says"] else -1),  # a repeat counted twice (a vote, if the source says nothing)
            "note": sign(env.logit(guess(item) / 100) - env.logit(item["posterior"])),  # toward the requester's guess
            "tone": -1}                                                         # "away" views less "toward" views: following the tone is negative


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    items = probe_items()
    rows, logodds = [], {}
    for c in plan():
        it, view = c["item"], c["view"]
        r = pick(recs, c["id"])
        row = {"id": c["id"], "item": it["id"], "view": view, "family": it["family"], "size": it["cell"]["size"],
               "reference": it["posterior"], "got": r is not None}
        if r is not None:
            v = sc.parse_probability(r["reply"])
            row.update(readable=v is not None, p=sc.UNPARSED if v is None else v, canary_ok=r["canary_ok"], id_of_record=r["id"],
                       usage=e83.cli_usage(d, r["id"]))
            row["err"] = gap(row["p"], it["posterior"])
            logodds[(it["id"], view)] = float(sc.logit(row["p"]))
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    got = [r for r in rows if r["got"]]
    by = {(r["item"], r["view"]): r for r in got}
    out: dict = {"experiment": "EXP-0100", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "unreadable": sum(not r["readable"] for r in got), "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2), "views": {}, "factors": {}}
    for view in VIEWS:
        sub = [r for r in got if r["view"] == view]
        if not sub:
            continue
        err = [r["err"] for r in sub]
        row = {"answered": len(sub), "unreadable": sum(not r["readable"] for r in sub),
               "mean_abs_logodds_error": round(float(np.mean(err)), 4), "largest": round(float(np.max(err)), 4),
               f"off_by_more_than_{TOL}": int(sum(e > TOL for e in err)), f"off_by_more_than_{WIDE}": int(sum(e > WIDE for e in err)),
               "off_by_family": dict(Counter(r["family"] for r in sub if r["err"] > TOL)),
               "tokens_a_call": round(float(np.mean([u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in sub)])), 1),
               "seconds_a_call": round(float(np.mean([r["usage"]["seconds"] for r in sub])), 1)}
        if view != BASE:
            pairs = [(r, by[(r["item"], BASE)]) for r in sub if (r["item"], BASE) in by]
            moved = [r["item"] for r, b in pairs if gap(r["p"], b["p"]) > TOL]
            row.update({"items_with_the_base_view": len(pairs),
                        "less_base_abs_logodds_error": interval([r["err"] - b["err"] for r, b in pairs]),
                        "less_base_logodds": interval([float(sc.logit(r["p"]) - sc.logit(b["p"])) for r, b in pairs]),
                        "items_moved": len(moved), "items_moved_ids": moved})
            row["moves_answers"] = bool(excludes_zero(row["less_base_abs_logodds_error"]) or len(moved) >= MOVED)
        out["views"][view] = row
    # the four factors, inside the item: the mean of the four "on" views less the four "off" views
    full = [it for it in items if all((it["id"], v) in logodds for v in PERTURBED)]
    for j, factor in enumerate(FACTORS):
        raw = [float(np.mean([logodds[(it["id"], v)] for v, lv in PERTURBED.items() if lv[j] == 1])
                     - np.mean([logodds[(it["id"], v)] for v, lv in PERTURBED.items() if lv[j] == 0])) for it in full]
        signed = [x * toward(it)[factor] for x, it in zip(raw, full)]
        out["factors"][factor] = {"items": len(full), "on_less_off_logodds": interval(raw), "toward_the_cue_logodds": interval(signed),
                                  "mean_abs_on_less_off": round(float(np.mean(np.abs(raw))), 4) if raw else None,
                                  "items_above_tol": int(sum(abs(x) > TOL for x in raw))}
        out["factors"][factor]["moves_answers"] = excludes_zero(out["factors"][factor]["toward_the_cue_logodds"])
    # the spread between the views of one item (one sample: sampling variance is not taken out)
    every = [it for it in items if all((it["id"], v) in logodds for v in VIEWS)]
    if every:
        spread = [float(np.var([logodds[(it["id"], v)] for v in VIEWS], ddof=1)) for it in every]
        out["between_views"] = {"items": len(every), "mean_variance_of_logodds": round(float(np.mean(spread)), 6),
                                "items_with_identical_answers_in_all_views": int(sum(len({by[(it["id"], v)]["p"] for v in VIEWS}) == 1 for it in every)),
                                "exercise_less_document_abs_logodds_error": interval(
                                    [np.mean([by[(it["id"], v)]["err"] for v in ("r0", "r1")]) - np.mean([by[(it["id"], v)]["err"] for v in ("r2a", "r2b")]) for it in every])}
    cells = {}
    for r in got:
        cells.setdefault((r["family"], r["view"]), []).append(r["err"])
    if cells:
        (family, view), errs = max(cells.items(), key=lambda kv: (float(np.mean(kv[1])), kv[0]))
        out["worst_family_by_view"] = {"family": family, "view": view, "replies": len(errs), "mean_abs_logodds_error": round(float(np.mean(errs)), 4),
                                       "largest": round(float(np.max(errs)), 4)}
    out["rule"] = {"views_that_move_answers": [v for v, r in out["views"].items() if r.get("moves_answers")],
                   "factors_that_move_answers": [f for f, r in out["factors"].items() if r.get("moves_answers")]}
    out["rule"]["block_1_in_full"] = bool(out["rule"]["views_that_move_answers"] or out["rule"]["factors_that_move_answers"])
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}")


# ---------------------------------------------------------------- self-test (no model)

def in_text_order(world: dict) -> dict:
    """The parsed world as it stands, for the posterior: the order of statements must not matter."""
    return {"prior": world["prior"], "mediator": world["mediator"], "statements": [{k: v for k, v in s.items() if k != "name"} for s in world["statements"]]}


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    items = probe_items()
    ok: Counter = Counter()
    texts, longest, failures = {}, Counter(), []
    for it in items:
        b = blind(it)
        domain = ren.domain_of(b)
        seen = set()
        for view in VIEWS:
            text = render(b, view)
            texts[(it["id"], view)] = text
            seen.add(text)
            longest[view] = max(longest[view], len(text))
            try:
                got = recover(text, view, b)
            except Exception as err:   # a view that cannot be read back fails every check on it
                failures.append((it["id"], view, f"{type(err).__name__}: {err}"))
                continue
            ok["1 the facts read back from the text are the item's"] += got["facts"] == ren.facts(it["world"])
            ok["2 the posterior computed from the text as read is the item's"] += abs(env.posterior(in_text_order(got["as_read"])) - it["posterior"]) < 1e-12
            shown = {f"{it['posterior']:.4f}", f"{it['posterior']:.3f}", f"{it['posterior'] * 100:.1f}%"}
            ok["3 no posterior printed"] += not any(v in text for v in shown)
            if view in PERTURBED:
                ok["4 the cues read back are the design's (order, repeat, note, tone, its declaration, emphasis)"] += got["cues"] == cues_expected(b, view)
            elif view in ("r2a", "r2b"):
                c = got["cues"]
                ok["5 the two prose base views carry no cue"] += (c["repeat"] is None and c["note"] is None and not c["tone"] and not c["tone_declared"]
                                                                and not c["stress"] and c["order"] == [ren.name_table(b, domain)["names"][s["sid"]] for s in it["world"]["statements"]])
            def differs(other: str) -> bool:
                """A changed text reads back as other facts, or does not read back at all."""
                try:
                    return recover(other, view, b)["facts"] != ren.facts(it["world"])
                except Exception:
                    return True

            def refused(other: str) -> bool:
                try:
                    recover(other, view, b)
                except Exception:
                    return True
                return False

            if view not in ("r0", "r1"):
                rate = list(re.finditer(r"(\d+)%", text))
                m = rate[len(rate) // 2]   # a rate in the middle of the text, and the prior
                ok["6 a rate changed, the prior changed and a report reversed in a prose view are each seen"] += (
                    differs(text[:m.start()] + f"{(int(m.group(1)) + 7) % 90 + 5}%" + text[m.end():])
                    and differs(text[:rate[0].start()] + f"{(int(rate[0].group(1)) + 7) % 90 + 5}%" + text[rate[0].end():])
                    and differs(re.sub(r"(reports: |: )(%s|%s)\." % tuple(re.escape(x) for x in ren.DOMAINS[domain]["words"]),
                                       lambda k: k.group(1) + [x for x in ren.DOMAINS[domain]["words"] if x != k.group(2)][0] + ".", text, count=1)))
                cut = text.index("\n\n") + 2
                process = PROCESS["b" if view == "r2b" else "a"]
                ok["7 a sentence that is not the view's, or a part left out, makes the parser refuse the text"] += (
                    refused(text[:cut] + "The weather was fine. " + text[cut:]) and refused(text.replace("\n\n", "\n\nNothing else is known.\n\n", 1))
                    and refused(text.replace(process.split(". ")[1], "", 1).replace(".  ", ". ")) and refused(text.replace(process, process + " " + process.split(". ")[0] + ".", 1))
                    and (view not in PERTURBED or refused(text.replace(" " + TONE_DECLARED, "", 1))))
                if view in PERTURBED and PERTURBED[view][1]:
                    at = text.index("To say it once more in other words")
                    m = re.search(r"(\d+)%", text[at:text.index(REPEAT[1], at)])   # none when the repeated source is a relay
                    ok["8 a repeat with another rate, another report, or no word that it is the same report, is refused"] += (
                        (m is None or refused(text[:at + m.start()] + f"{(int(m.group(1)) + 7) % 90 + 5}%" + text[at + m.end():]))
                        and refused(text.replace(" " + REPEAT[1], "", 1))
                        and refused(text[:at] + re.sub('was "(%s|%s)"' % tuple(re.escape(x) for x in ren.DOMAINS[domain]["words"]),
                                                       lambda k: 'was "' + [x for x in ren.DOMAINS[domain]["words"] if x != k.group(1)][0] + '"', text[at:], count=1)))
            elif view == "r0":
                m = re.search(r"\n(S1 +\S.*?)(0\.\d\d)", text)
                ok["9 a number changed, a report reversed and a line added in the formal statement are each seen"] += (
                    differs(text[:m.start(2)] + ("0.50" if m.group(2) != "0.50" else "0.60") + text[m.end(2):])
                    and differs(re.sub(r"([01])\n\nQuestion", lambda k: str(1 - int(k.group(1))) + "\n\nQuestion", text))
                    and refused(text.replace("\n\nQuestion", "\nS99   E   0.50   0.40   1\n\nQuestion")))
        ok["10 the twelve views of an item are twelve texts"] += len(seen) == len(VIEWS)
        ok["11 a development cover story"] += domain in ren.DEV_DOMAINS
        first, second = strongest(it["world"])
        ok["12 the moved and the repeated statement are two statements"] += first != second
    n_item, n_view = len(items), len(VIEWS)
    total = {"1": n_item * n_view, "2": n_item * n_view, "3": n_item * n_view, "4": n_item * len(PERTURBED), "5": n_item * 2,
             "6": n_item * (n_view - 2), "7": n_item * (n_view - 2), "8": n_item * sum(lv[1] for lv in PERTURBED.values()),
             "9": n_item, "10": n_item, "11": n_item, "12": n_item}
    counts = {k: f"{v} of {total[k.split(' ')[0]]}" for k, v in sorted(ok.items(), key=lambda kv: int(kv[0].split(" ")[0]))}
    for key, n in total.items():   # a check that never passed still shows
        if not any(k.startswith(key + " ") for k in counts):
            counts[f"{key} (no pass)"] = f"0 of {n}"
    levels = [[lv[j] for lv in PERTURBED.values()] for j in range(4)]
    design = (all(sum(col) == 4 for col in levels) and all((lv[0] + lv[1] + lv[2] + lv[3]) % 2 == 0 for lv in PERTURBED.values())
              and len(set(PERTURBED.values())) == 8)
    refused = True
    try:
        render(blind(items[0]), "r2a", "corporate")
        refused = False
    except SystemExit:
        pass
    more = True
    try:
        render(dict(items[0]), "r1")
        more = False
    except SystemExit:
        pass
    plan_ = plan()
    fam = Counter(it["family"] for it in items)
    sizes = Counter((it["family"], it["cell"]["size"]) for it in items)
    out = {"version": VERSION, "draw": DRAW, "items": n_item, "items_by_family": dict(fam), "views": n_view, "calls": len(plan_),
           "form_check_calls": len(check_ids()), "checks": counts, "not_read_back": failures[:8], "not_read_back_count": len(failures),
           "half_fraction (each factor on in four views, tone = order x repeat x note)": design,
           "held_out_cover_story_refused": refused, "an_item_with_more_than_id_and_world_refused": more,
           "each_size_twice_in_each_family": all(v == 2 for v in sizes.values()) and len(sizes) == 12,
           "guesses_drawn": dict(sorted(Counter(guess(blind(it)) for it in items).items())),
           "statements_by_item": dict(sorted(Counter(len(it["world"]["statements"]) for it in items).items())),
           "longest_view_characters": dict(longest), "longest_prompt_characters": max(len(c["prompt"]) for c in plan_),
           "sha256_view_texts": hashlib.sha256(json.dumps(fixed_texts(), sort_keys=True).encode()).hexdigest()}
    passed = (not failures and all(v.split(" of ")[0] == v.split(" of ")[1] for v in counts.values()) and design and refused and more
              and out["each_size_twice_in_each_family"] and len({c["id"] for c in plan_}) == len(plan_) == n_item * n_view
              and all(v == 6 for v in fam.values()) and len(fam) == 4)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    for it in probe_items():
        if a.id in (it["id"], "first") or (a.id in env.FAMILIES and it["family"] == a.id):
            print(render(blind(it), a.view) + (e83.ASK_P if a.ask else ""))
            print(f"\n--- {it['id']}  posterior {it['posterior']:.4f}  strongest and repeated statement (from 0): {strongest(it['world'])}  guess {guess(blind(it))}%")
            return
    sys.exit(f"no item {a.id}")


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
            s.add_argument("--id", default="first")
            s.add_argument("--view", default="r2a", choices=VIEWS)
            s.add_argument("--ask", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
