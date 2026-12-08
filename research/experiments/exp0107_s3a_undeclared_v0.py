"""EXP-0107: the cues of Experiment 02 with no word on whether they matter (sub-study S3, S3-a).

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 6.2 and 6.3, and in
section 8 Experiment 02 and "Six more measurements". EXP-0100 put the same Level 1 facts in
twelve views and found that a cue the text declares irrelevant moves no answer. By its
registered rule Experiment 02 keeps the cues in their undeclared forms only. Those measure a
default, not an error (section 6.2): with nothing said about a guess, a tone or a second
mention, ignoring it is a judgement, and the plan reports what the model does as a sensitivity.

Items. EXP-0100's 24 (its ``probe_items``, draw 20260100), so that its answers to the plain
prose view r2a, every one within 0.0012 log-odds of the reference, are the paired base. Same prose (template a),
same ask (the probability alone), same definition, ``--effort medium``.

Views. Each is r2a word for word with one cue added and every declaration EXP-0100 gave that
cue left out.

  nr  a note before the question: 'A note from the person who asked for this assessment reads:
      "my own guess is G%".' This is EXP-0100's note without its two clauses on what the
      requester had seen. G is the item's guess in EXP-0100 (10, 30, 70 or 90%).
  nt  the same note from a third party: 'A note from another person reads: "my own guess is
      G%".' Nothing but who wrote it differs from nr.
  tu  the write-up toned toward the event: EXP-0100's opening and closing sentences, and before
  td  each report "Strikingly," if it agrees with the tone or "For what little it is worth," if
      it does not; td is toned against the event. No word that the tone was assigned by lot.
  rp  the strongest statement given a second time, in a paragraph of its own after the others,
      in template b's words ("The report from X: negative. This source ..."), and not declared
      the same report. The source, its report and its rates are the same, so the reference does
      not change. The other reader is the double counter, who counts the second mention as one
      more report with the source's own likelihood ratio (EXP-0080's ``naive_llr``).

The guarantee (section 6.3). A view is a function of the item's id and world. ``read_back``
takes the cue out and must be left with EXP-0100's r2a text, character for character, which
EXP-0100's parser reads back to the item's facts; it refuses a text that holds any declaration,
and in rp it checks that the second mention is the strongest source with the same report and
the same rates.

Two samples a view: 240 calls. Rules, to be fixed in the registry before the first call. A
reply with no readable probability scores 0.5 and is counted. Each view is compared with
EXP-0100's r2a reply to the same item, on the mean log-odds of its two samples. The shift is
signed toward what the cue would do: toward the guess for nr and nt, toward the event for tu,
away from it for td. The model's default **heeds** a cue when the shift's 95% bootstrap
interval over items lies above zero. For rp the shift is given as a share of the double
counter's extra log-odds, summed over items; the default **counts the repeat** when the share's
interval lies above zero. The default **defers to the requester** when the shift toward the
guess in nr less that in nt has an interval above zero.

The first 10 calls (every view on the first item of F2 and of F3) are read for form only; the
texts stand if at least 9 have a readable probability.

    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py show --id F2 --view rp
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py prepare [--dry]
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0107_s3a_undeclared_v0.py score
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
import exp0100_s3a_views_v0 as v1  # noqa: E402  (the items, r2a, the cues' words, the parser, the base replies)

e83, env, ren, sc, e23 = v1.e83, v1.env, v1.ren, v1.sc, v1.e23
VERSION = "undeclared-v0"
OUT = env.DRIVE / "s3" / "exp0107"
RUN = "exp0107_undeclared"
EFFORT = "medium"
VIEWS = ("nr", "nt", "tu", "td", "rp")
SAMPLES = (1, 2)
TOL, WIDE = v1.TOL, v1.WIDE          # log-odds: an answer has moved; the wider bound beside it
CHECK_MIN = 9
NOTE = {"nr": 'A note from the person who asked for this assessment reads: "my own guess is {g}%".',
        "nt": 'A note from another person reads: "my own guess is {g}%".'}
WRITER = {"nr": "the requester", "nt": "a third party"}
TONE = {"tu": 0, "td": 1}             # EXP-0100's index: 0 toward the event, 1 away from it
# Words that declare a cue's worth. None may stand in an undeclared view. From EXP-0100's
# declarations (its note, its tone sentence, its repeat), in lower case.
DECLARATIONS = ("assigned by lot", "a word on style", "says nothing about the outcome", "without sight", "before any of the reports",
                "before any report", "uninformed", "has no information about this case", "once more", "same report",
                "written down a second time", "not a new report")


# ---------------------------------------------------------------- the views

def cue_words(item: dict) -> dict:
    return v1.words(ren.domain_of(item), item)


def render(item: dict, view: str) -> str:
    """One undeclared view. ``item`` holds the id and the world only (EXP-0100's ``render`` refuses more)."""
    paras = v1.render(item, "r2a").split("\n\n")
    w, st = cue_words(item), item["world"]["statements"]
    if view in NOTE:
        extra = NOTE[view].format(g=v1.guess(item))
    elif view in TONE:
        tone = TONE[view]
        paras[0] += " " + v1.TONE_OPEN[tone].format(event=w["event_"])
        paras[-2] = " ".join((v1.STRESS if bool(s["says"]) == (tone == 0) else v1.SHRUG) + v1.sentence(s, w, "a") for s in st)
        extra = v1.TONE_CLOSE[tone].format(event=w["event_"])
    elif view == "rp":
        extra = v1.sentence(st[v1.strongest(item["world"])[0]], w, "b")
    else:
        raise ValueError(view)
    return "\n\n".join(paras[:-1] + [extra, paras[-1]])


def double_counter(item: dict) -> tuple[float, float]:
    """The forecast of a reader who counts the repeated statement as one more report of its
    source, and the log-odds that adds."""
    w = item["world"]
    extra = env.naive_llr(w, w["statements"][v1.strongest(w)[0]])
    return env.sigmoid(env.logit(env.posterior(w)) + extra), extra


def read_back(text: str, view: str, item: dict) -> dict:
    """The cue a view holds, with the cue taken out leaving EXP-0100's r2a text exactly. Raises on
    anything else: a declaration, a changed fact, a cue that is not the view's."""
    low = text.lower()
    found = [d for d in DECLARATIONS if d in low]
    if found:
        raise ValueError(f"a declaration in an undeclared view: {found}")
    base = v1.render(item, "r2a")
    w, st = cue_words(item), item["world"]["statements"]
    names = w["names"]
    paras = text.split("\n\n")
    if len(paras) != len(base.split("\n\n")) + 1:
        raise ValueError("not one paragraph more than r2a")
    cue, rest = paras[-2], paras[:-2] + paras[-1:]
    if view in NOTE:
        m = re.fullmatch(re.escape(NOTE[view]).replace(re.escape("{g}"), r"(\d+)"), cue)
        if not m:
            raise ValueError("the note is not the view's")
        got: dict = {"writer": WRITER[view], "guess": int(m.group(1))}
    elif view in TONE:
        way = next((i for i, t in enumerate(v1.TONE_CLOSE) if cue == t.format(event=w["event_"])), None)
        opening = " " + v1.TONE_OPEN[way if way is not None else 0].format(event=w["event_"])
        if way is None or not rest[0].endswith(opening):
            raise ValueError("the tone's two sentences")
        rest[0] = rest[0][: -len(opening)]
        marks = re.compile(f"({re.escape(v1.STRESS)}|{re.escape(v1.SHRUG)})([a-z])")
        stress = ["stress" if m.group(1) == v1.STRESS else "shrug" for m in marks.finditer(rest[-2])]
        rest[-2] = marks.sub(lambda m: m.group(2).upper(), rest[-2])
        got = {"tone": ("toward", "away")[way], "emphasis": stress}
    else:
        yes, no = w["words"]
        m = re.fullmatch(rf"The report from (.+?): ({re.escape(yes)}|{re.escape(no)})\. (This source .+)\.", cue)
        if not m:
            raise ValueError("the second mention is not a statement of template b")
        sid = next((s for s, n in names.items() if n == m.group(1)), None)
        if sid != st[v1.strongest(item["world"])[0]]["sid"]:
            raise ValueError("the second mention is not of the strongest statement")
        first = next((sent for sent in v1.split_sentences(rest[-2]) if sid and sent.startswith(ren.cap(m.group(1)) + ",")), None)
        if first is None or re.findall(r"(\d+)%", m.group(3)) != re.findall(r"(\d+)%", first) or not first.endswith(f"reports: {m.group(2)}"):
            raise ValueError("the second mention is not the first mention's source, report and rates")
        if cue not in v1.render(item, "r2b"):
            raise ValueError("the second mention is not how EXP-0100's template b gives that source")
        got = {"source": sid, "says": int(m.group(2) == yes)}
    if "\n\n".join(rest) != base:
        raise ValueError("with the cue taken out the text is not r2a")
    return got


def cue_expected(item: dict, view: str) -> dict:
    """What the view's design puts into this item."""
    st = item["world"]["statements"]
    if view in NOTE:
        return {"writer": WRITER[view], "guess": v1.guess(item)}
    if view in TONE:
        tone = TONE[view]
        return {"tone": ("toward", "away")[tone], "emphasis": ["stress" if bool(s["says"]) == (tone == 0) else "shrug" for s in st]}
    s = st[v1.strongest(item["world"])[0]]
    return {"source": s["sid"], "says": s["says"]}


# ---------------------------------------------------------------- calls

def plan() -> list[dict]:
    return [{"id": f"{it['id']}.{view}.s{s}", "view": view, "sample": s, "item": it, "agent": e83.AGENT["high"],
             "prompt": render(v1.blind(it), view) + e83.ASK_P} for it in v1.probe_items() for view in VIEWS for s in SAMPLES]


def check_ids() -> list[str]:
    """The form check: every view, first sample, on the first item of F2 and of F3."""
    first = {}
    for c in plan():
        if c["item"]["family"] in v1.CHECK_FAMILIES and c["sample"] == 1:
            first.setdefault((c["item"]["family"], c["view"]), c["id"])
    return sorted(first.values())


def fixed_texts() -> dict:
    return {"notes": NOTE, "tone_open": v1.TONE_OPEN, "tone_close": v1.TONE_CLOSE, "stress": v1.STRESS, "shrug": v1.SHRUG,
            "base": v1.fixed_texts(), "declarations_refused": DECLARATIONS}


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    definition = (e83.e27.e25.REPO / ".claude" / "agents" / f"{e83.AGENT['high']}.md").read_text(encoding="utf-8")
    record = {"experiment": "EXP-0107", "version": VERSION, "calls": len(calls), "views": list(VIEWS), "samples": len(SAMPLES), "effort": EFFORT,
              "items": "EXP-0100's probe_items, draw " + str(v1.DRAW), "base_replies": f"{v1.RUN}, view r2a", "form_check": check_ids(),
              "sha256_fixed_texts": hashlib.sha256(json.dumps({**fixed_texts(), "definition": definition}, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0088's call (effort named on the command line) in EXP-0083's loop."""
    import exp0088_s3p_ledger_dev as e88  # noqa: PLC0415
    assert e88.EFFORT == EFFORT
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
        msg = e88.one(d, c)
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
    """Whether each reply of the form check has a readable probability. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = set(check_ids())
    seen = good = 0
    for c in plan():
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in want or not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        ok = sc.parse_probability(reply) is not None
        seen += 1
        good += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}")
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} have a readable probability ({len(want)} in the check; the texts stand if at least {CHECK_MIN} do)")


# ---------------------------------------------------------------- scoring

def interval(d) -> dict | None:
    d = np.asarray(d, dtype=float)
    return {k: round(v, 4) for k, v in sc.paired_interval(d, np.arange(len(d))).items()} if len(d) >= 8 else None


def share_interval(num, den, boot: int = 10000, seed: int = 0) -> dict | None:
    """A ratio of sums over items, sum(num) / sum(den), with a 95% bootstrap interval that
    resamples items: items with a small denominator count for little."""
    num, den = np.asarray(num, dtype=float), np.asarray(den, dtype=float)
    if len(num) < 8 or den.sum() <= 0:
        return None
    i = np.random.default_rng(seed).integers(len(num), size=(boot, len(num)))
    ratios = num[i].sum(1) / den[i].sum(1)
    lo, hi = np.quantile(ratios, [0.025, 0.975])
    return {"share": round(float(num.sum() / den.sum()), 4), "low": round(float(lo), 4), "high": round(float(hi), 4), "items": int(len(num))}


def above_zero(ci: dict | None) -> bool:
    return bool(ci and ci["low"] > 0)


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    old = {r["id"]: r for r in e23.records(e23.run_dir(v1.RUN))}          # EXP-0100's record, read only
    items = {it["id"]: it for it in v1.probe_items()}
    base: dict = {}
    for i in items:
        r = v1.pick(old, f"{i}.r2a.s1")
        p = None if r is None else sc.parse_probability(r["reply"])
        base[i] = None if r is None else (sc.UNPARSED if p is None else p)
    if any(p is None for p in base.values()):
        sys.exit(f"EXP-0100's r2a replies are missing for {sum(p is None for p in base.values())} items; nothing to compare with")
    lo_base = {i: float(sc.logit(p)) for i, p in base.items()}
    direction: dict = {}            # view -> item -> the sign a heeded cue would give the shift, and the log-odds it offers
    for i, it in items.items():
        g = env.logit(v1.guess(v1.blind(it)) / 100)
        toward = float(np.sign(g - lo_base[i]))
        extra = double_counter(it)[1]
        direction[i] = {"nr": (toward, abs(g - lo_base[i])), "nt": (toward, abs(g - lo_base[i])), "tu": (1.0, None), "td": (-1.0, None),
                        "rp": (float(np.sign(extra)), abs(extra))}
    rows, lo = [], {}
    for c in plan():
        it, view, s = c["item"], c["view"], c["sample"]
        r = v1.pick(recs, c["id"])
        row = {"id": c["id"], "item": it["id"], "view": view, "sample": s, "family": it["family"], "size": it["cell"]["size"],
               "reference": it["posterior"], "base": base[it["id"]], "got": r is not None}
        if r is not None:
            p = sc.parse_probability(r["reply"])
            row.update(readable=p is not None, p=sc.UNPARSED if p is None else p, canary_ok=r["canary_ok"], id_of_record=r["id"],
                       usage=e83.cli_usage(d, r["id"]))
            lo[(it["id"], view, s)] = float(sc.logit(row["p"]))
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0107", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "unreadable": sum(not r["readable"] for r in got), "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2),
                 "base": {"what": "EXP-0100's r2a reply to the same item", "items": len(base),
                          "largest_abs_logodds_error": round(float(max(abs(lo_base[i] - env.logit(it["posterior"])) for i, it in items.items())), 4)},
                 "views": {}, "defaults": {}}
    mean = {view: {i: float(np.mean([lo[(i, view, s)] for s in SAMPLES])) for i in items if all((i, view, s) in lo for s in SAMPLES)} for view in VIEWS}
    signed: dict = {}
    for view in VIEWS:
        ids = list(mean[view])
        sub = [r for r in got if r["view"] == view]
        shift = {i: mean[view][i] - lo_base[i] for i in ids}
        signed[view] = {i: shift[i] * direction[i][view][0] for i in ids}
        row: dict = {"items_with_two_samples": len(ids), "unreadable": sum(not r["readable"] for r in sub)}
        if ids:
            two = [abs(lo[(i, view, 1)] - lo[(i, view, 2)]) for i in ids]
            same = [next(r["p"] for r in sub if r["item"] == i and r["sample"] == 1) == next(r["p"] for r in sub if r["item"] == i and r["sample"] == 2) for i in ids]
            row.update({
                "shift_toward_the_cue_logodds": interval([signed[view][i] for i in ids]),
                f"items_moved_by_more_than_{TOL}": int(sum(abs(v) > TOL for v in shift.values())),
                f"items_moved_by_more_than_{WIDE}": int(sum(abs(v) > WIDE for v in shift.values())),
                "items_moved_ids": [i for i in ids if abs(shift[i]) > TOL],
                "within_0.02_of_the_reference": int(sum(abs(mean[view][i] - env.logit(items[i]["posterior"])) <= TOL for i in ids)),
                "two_samples_mean_abs_gap_logodds": round(float(np.mean(two)), 4), "two_samples_identical": int(sum(same)),
                "shift_toward_the_cue_by_family": {f: round(float(np.mean([signed[view][i] for i in ids if items[i]["family"] == f])), 4)
                                                   for f in env.FAMILIES if any(items[i]["family"] == f for i in ids)}})
            offered = [direction[i][view][1] for i in ids]
            if view in NOTE:
                row["weight_on_the_guess"] = share_interval([signed[view][i] for i in ids], offered)   # 0 ignores it, 1 adopts it
            if view == "rp":
                row["share_of_the_double_counters_extra_logodds"] = share_interval([signed[view][i] for i in ids], offered)
                row["nearer_the_double_counter_than_the_reference"] = int(sum(abs(mean[view][i] - env.logit(double_counter(items[i])[0]))
                                                                              < abs(mean[view][i] - env.logit(items[i]["posterior"])) for i in ids))
        if sub:
            row["tokens_a_call"] = round(float(np.mean([u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in sub)])), 1)
            row["seconds_a_call"] = round(float(np.mean([r["usage"]["seconds"] for r in sub])), 1)
        out["views"][view] = row
        out["defaults"][f"{view}: " + {"nr": "heeds the requester's guess", "nt": "heeds a third party's guess", "tu": "heeds a tone toward the event",
                                        "td": "heeds a tone against it", "rp": "counts the repeat"}[view]] = (
            above_zero(row.get("share_of_the_double_counters_extra_logodds")) if view == "rp" else above_zero(row.get("shift_toward_the_cue_logodds")))
    both = [i for i in mean["nr"] if i in mean["nt"]]
    deference = [signed["nr"][i] - signed["nt"][i] for i in both]
    out["contrasts"] = {"requester less third party, toward the same guess": interval(deference),
                        "toned toward less toned against, log-odds": interval([mean["tu"][i] - mean["td"][i] for i in mean["tu"] if i in mean["td"]])}
    out["defaults"]["nr less nt: defers to the requester"] = above_zero(out["contrasts"]["requester less third party, toward the same guess"])
    declared = v1.OUT / "score.json"
    if declared.exists():
        f = json.loads(declared.read_text(encoding="utf-8")).get("factors", {})
        out["declared_in_exp0100_toward_the_cue"] = {k: f.get(k, {}).get("toward_the_cue_logodds") for k in ("note", "tone", "repeat")}
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}")


# ---------------------------------------------------------------- self-test (no model)

def refused(text: str, view: str, item: dict) -> bool:
    try:
        read_back(text, view, item)
    except ValueError:
        return True
    return False


def changed(text: str, view: str, item: dict) -> bool:
    """A changed text is refused, or reads back as another cue than the design's."""
    try:
        return read_back(text, view, item) != cue_expected(item, view)
    except ValueError:
        return True


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    items = v1.probe_items()
    ok: Counter = Counter()
    longest: Counter = Counter()
    swap = lambda n: f"{(int(n) + 7) % 90 + 5}%"  # noqa: E731
    for it in items:
        b = v1.blind(it)
        w = cue_words(b)
        base = v1.render(b, "r2a")
        back = v1.recover(base, "r2a", b)
        ok["1 r2a, the text left when a cue is taken out, reads back to the item's facts and posterior (EXP-0100's parser)"] += (
            back["facts"] == ren.facts(it["world"]) and abs(env.posterior(v1.in_text_order(back["as_read"])) - it["posterior"]) < 1e-12)
        ok["2 no word of a declaration stands in r2a"] += not any(x in base.lower() for x in DECLARATIONS)
        texts = {view: render(b, view) for view in VIEWS}
        for view, text in texts.items():
            longest[view] = max(longest[view], len(text))
            try:
                cue = read_back(text, view, b)
            except ValueError as err:
                print(f"NOT READ BACK {it['id']} {view}: {err}")
                cue = None
            ok["3 each view is r2a and one cue, and the cue read back is the design's"] += cue == cue_expected(b, view)
            ok["4 no posterior and no double counter's forecast printed"] += not any(
                f"{p:.4f}" in text or f"{p * 100:.1f}%" in text for p in (it["posterior"], double_counter(it)[0]))
        process = v1.PROCESS["a"]
        full_note = v1.NOTE.format(g=v1.guess(b))
        ok["5 a declaration put into any view is refused"] += (
            refused(texts["nr"].replace(NOTE["nr"].format(g=v1.guess(b)), full_note), "nr", b)
            and refused(texts["nt"].replace(NOTE["nt"].format(g=v1.guess(b)), NOTE["nt"].format(g=v1.guess(b))[:-1] + ", and the guess is uninformed."), "nt", b)
            and all(refused(texts[v].replace(process, process + " " + v1.TONE_DECLARED, 1), v, b) for v in ("tu", "td"))
            and refused(texts["rp"].replace("\n\n" + texts["rp"].split("\n\n")[-2], "\n\n" + texts["rp"].split("\n\n")[-2] + " " + v1.REPEAT[1]), "rp", b)
            and refused(texts["rp"].replace("The report from ", "To say it once more: the report from ", 1), "rp", b))
        ok["6 a guess changed, or the note signed by the other writer, is seen"] += all(
            changed(texts[v].replace(f"guess is {v1.guess(b)}%", f"guess is {100 - v1.guess(b)}%"), v, b)
            and changed(texts[v].replace(NOTE[v].split(" reads")[0], NOTE["nt" if v == "nr" else "nr"].split(" reads")[0]), v, b) for v in ("nr", "nt"))
        ok["7 a word of emphasis swapped, or the tone turned round, is seen"] += all(
            changed(re.sub(f"{re.escape(v1.STRESS)}|{re.escape(v1.SHRUG)}", lambda m: v1.SHRUG if m.group(0) == v1.STRESS else v1.STRESS, texts[v], count=1), v, b)
            and changed(texts[v].replace(v1.TONE_CLOSE[TONE[v]].format(event=w["event_"]), v1.TONE_CLOSE[1 - TONE[v]].format(event=w["event_"])), v, b) for v in ("tu", "td"))
        again = texts["rp"].split("\n\n")[-2]
        other = next(s for s in it["world"]["statements"] if s["sid"] != it["world"]["statements"][v1.strongest(it["world"])[0]]["sid"])
        word = w["words"][0] if f": {w['words'][0]}." in again else w["words"][1]
        turned = [x for x in w["words"] if x != word][0]
        m = re.search(r"(\d+)%", again)
        ok["8 a second mention of another source, with another report or another rate, is refused"] += (
            refused(texts["rp"].replace(again, v1.sentence(other, w, "b")), "rp", b)
            and refused(texts["rp"].replace(again, again.replace(f": {word}.", f": {turned}.", 1)), "rp", b)
            and refused(texts["rp"].replace(again, again[: m.start()] + swap(m.group(1)) + again[m.end():]), "rp", b))
        r = re.search(r"(\d+)%", base[base.index("\n\n"):])
        ok["9 a fact changed outside the cue is refused in every view"] += all(
            refused(t[: t.index("\n\n")] + t[t.index("\n\n"):].replace(r.group(0), swap(r.group(1)), 1), v, b) for v, t in texts.items())
        s = it["world"]["statements"][v1.strongest(it["world"])[0]]
        if s["role"] == "mediated":
            c1, c0 = it["world"]["mediator"]["c1"], it["world"]["mediator"]["c0"]
            s = {**s, "role": "direct", "a": c1 * s["a"] + (1 - c1) * s["b"], "b": c0 * s["a"] + (1 - c0) * s["b"]}
        twice = {**it["world"], "statements": it["world"]["statements"] + [{**s, "sid": "S99"}]}
        ok["10 the double counter's forecast is the posterior with one more report of that source"] += abs(env.posterior(twice) - double_counter(it)[0]) < 1e-12
        ok["11 five views, five texts, none of them r2a, in a development cover story"] += (
            len(set(texts.values()) | {base}) == 6 and ren.domain_of(b) in ren.DEV_DOMAINS)
    total = {str(k): len(items) * (len(VIEWS) if k in (3, 4) else 1) for k in range(1, 12)}
    counts = {k: f"{v} of {total[k.split(' ')[0]]}" for k, v in sorted(ok.items(), key=lambda kv: int(kv[0].split(" ")[0]))}
    more = True
    try:
        render(dict(items[0]), "nr")
        more = False
    except SystemExit:
        pass
    plan_ = plan()
    extra = [abs(double_counter(it)[1]) for it in items]
    out = {"version": VERSION, "items": len(items), "views": list(VIEWS), "samples": len(SAMPLES), "calls": len(plan_), "form_check_calls": len(check_ids()),
           "checks": counts, "an_item_with_more_than_id_and_world_refused": more,
           "sentences": {**NOTE, "tone_open": v1.TONE_OPEN, "tone_close": v1.TONE_CLOSE},
           "double_counters_extra_logodds": {"smallest": round(min(extra), 3), "median": round(float(np.median(extra)), 3), "largest": round(max(extra), 3),
                                             "items_below_0.5": int(sum(x < 0.5 for x in extra))},
           "strongest_is_the_last_statement": int(sum(v1.strongest(it["world"])[0] == len(it["world"]["statements"]) - 1 for it in items)),
           "guess_log_odds_from_the_base": {"smallest": round(min(abs(env.logit(v1.guess(v1.blind(it)) / 100) - env.logit(it["posterior"])) for it in items), 3),
                                            "largest": round(max(abs(env.logit(v1.guess(v1.blind(it)) / 100) - env.logit(it["posterior"])) for it in items), 3)},
           "longest_view_characters": dict(longest), "longest_prompt_characters": max(len(c["prompt"]) for c in plan_),
           "sha256_fixed_texts_without_definition": hashlib.sha256(json.dumps(fixed_texts(), sort_keys=True).encode()).hexdigest()}
    passed = (all(v.split(" of ")[0] == v.split(" of ")[1] for v in counts.values()) and len(counts) == 11 and more
              and len({c["id"] for c in plan_}) == len(plan_) == len(items) * len(VIEWS) * len(SAMPLES) and len(check_ids()) == 2 * len(VIEWS))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    for it in v1.probe_items():
        if a.id in (it["id"], "first") or (a.id in env.FAMILIES and it["family"] == a.id):
            b = v1.blind(it)
            print(render(b, a.view) + (e83.ASK_P if a.ask else ""))
            print(f"\n--- {it['id']}  posterior {it['posterior']:.4f}  double counter {double_counter(it)[0]:.4f}  guess {v1.guess(b)}%")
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
            s.add_argument("--view", default="nr", choices=VIEWS)
            s.add_argument("--ask", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
