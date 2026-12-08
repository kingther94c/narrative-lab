"""EXP-0106: does a lesson written from experience carry? The probe of arm G (sub-study S3, Experiment 03).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("Six more
measurements", and Experiment 03, arm G). Owner, 2026-12-07: "好的，继续做吧". An engineering probe
with no hypothesis and no verdict, on development items.

EXP-0105 put 20 solved past worlds before an item and found that Claude Opus 5.5 learns from them
what the two types of source are worth: it removes 91% of what its defaults cost it, and nothing
when the types are dealt again over the same worlds. There the cases themselves stood in the
context, about 8,000 tokens with every item. Here the model studies the 20 worlds once and writes
notes to itself, and a later call sees the notes and the item and no case. The question is whether
the lesson survives being written down: whether a paragraph in the model's own words does what
the twenty cases did, at a small fraction of the tokens.

Two stages.

  write   For each of EXP-0105's six pools, twice: the 20 worlds (true, or with the types dealt
          again; EXP-0105's e20 and x20 texts word for word), then a request for notes to itself of
          at most 120 words, for forecasting new cases of the same universe later, naming no world.
          24 calls.
  apply   EXP-0102's 54 items in their unstated form with its ledger (the item text of EXP-0105
          word for word), and before it, in place of the cases, the notes of the item's pool: from
          the true worlds (g20) or from the dealt-again ones (gx20). The two notes of a pool are
          dealt to its items in turn. 108 calls, one sample.

So every item is paired with itself under no experience (EXP-0102, ulm), under the cases in the
context (EXP-0105, e20 and x20) and with the universe stated (EXP-0102, slm). ``--effort medium``,
one fresh process a call, no tool.

Rules, in the registry before the first call. The notes of a reply are the text after its line
``NOTES:`` up to the canary line; a reply with no such line gives its whole text without the
canary line, and is counted. An apply reply is read as in EXP-0105; an unreadable probability
scores 0.5 and is counted. **The lesson carries** when both paired differences in absolute log-odds
error against the reference have a 95% bootstrap interval over items below zero: g20 less EXP-0102's
arm without experience, and g20 less gx20. Reported without a rule: the share of the default
reader's excess Brier loss each arm removes, beside EXP-0105's e20 and x20 and E-code on the same
worlds; g20 less e20 (is the written lesson as good as the cases); gx20 less no experience; g20 less
stated; by pool, by notes and by record length; the open numbers the ledgers name after the notes;
the length of the notes, and a hand reading of the 24 notes against a rubric written before any
was read; tokens.

Form checks, each read for form only. Write stage: the first 4 calls (pools 0 and 1, both kinds of
pool); the request stands if all 4 have a ``NOTES:`` line. Apply stage: the first 8 calls (both arms
on the first item of pools 0 to 3); the form stands if at least 7 parse.

    conda run --no-capture-output -n nlab python research/experiments/exp0106_s3a_lesson_probe.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0106_s3a_lesson_probe.py prepare --stage write
    conda run --no-capture-output -n nlab python research/experiments/exp0106_s3a_lesson_probe.py run --stage write [--check]
    conda run --no-capture-output -n nlab python research/experiments/exp0106_s3a_lesson_probe.py formcheck --stage write
    (then the same four with --stage apply, and)
    conda run --no-capture-output -n nlab python research/experiments/exp0106_s3a_lesson_probe.py score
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
import exp0088_s3p_ledger_dev as e88  # noqa: E402  (the call, with the effort named on the command line)
import exp0105_s3a_experience_probe as x5  # noqa: E402  (the pools, the items, the summary)

p2, c2, x, e83 = x5.p2, x5.c2, x5.x, x5.e83
env, sc, e23 = e83.env, e83.sc, e83.e23
VERSION = "lesson-probe-v0"
OUT = env.DRIVE / "s3" / "exp0106"
RUN = "exp0106_lesson"
HOWS = {"true": "e20", "dealt": "x20"}              # the kind of pool -> EXP-0105's arm whose worlds it shows
ARMS = {"g20": "true", "gx20": "dealt"}             # apply arm -> the pool its notes were written from
SAMPLES = 2                                          # notes per pool and kind
MAX_WORDS = 120
assert e88.EFFORT == p2.EFFORT == "medium"

WRITE_ASK = ("\n\nYou will later be asked to forecast new cases in other worlds of this same universe, one at a time, and you "
             "will not see these earlier worlds again. Write notes to yourself for then: what you have learned about this "
             "universe that would help you forecast better. Do not mention any particular world, place or source by name; the "
             f"two types of source may be named. Use at most {MAX_WORDS} words.\nReply with one paragraph that begins with "
             "`NOTES: `, and write nothing else.")
NOTES_HEAD = "Notes written earlier, after studying 20 earlier worlds of the same universe as the one below:\n{notes}\n\n"
NOTES_LINE = re.compile(r"^NOTES:\s*(.*)$", re.IGNORECASE)


# ---------------------------------------------------------------- calls

def write_plan() -> list[dict]:
    out = []
    for i in range(x5.N_POOLS):
        for how, arm in HOWS.items():
            text = c2.render_experience(x5.pool_of(i, arm))
            for k in range(1, SAMPLES + 1):
                out.append({"id": f"w.p{i}.{how}.s{k}", "agent": p2.AGENT, "pool": i, "how": how, "sample": k, "prompt": text + WRITE_ASK})
    return out


def item_body(it: dict) -> str:
    """EXP-0102's unstated ledger prompt, the item text of EXP-0105."""
    return c2.render(p2.blind(it), "unstated") + p2.ask("ledger_first", c2.domain_of(it))


def apply_plan(notes: dict[tuple, str]) -> list[dict]:
    out = []
    for j, it in enumerate(p2.items()):
        index, k = j % x5.N_POOLS, 1 + (j // x5.N_POOLS) % SAMPLES
        for arm, how in ARMS.items():
            out.append({"id": f"{it['id']}.p{index}.{arm}.k{k}.s1", "agent": p2.AGENT, "arm": arm, "item": it, "pool": index, "sample": k,
                        "prompt": NOTES_HEAD.format(notes=notes[(index, how, k)]) + item_body(it)})
    return out


def check_ids(stage: str, plan: list[dict]) -> list[str]:
    if stage == "write":
        return sorted(c["id"] for c in plan if c["pool"] < 2 and c["sample"] == 1)
    first: dict = {}
    for c in plan:
        if c["pool"] < 4:
            first.setdefault((c["arm"], c["pool"]), c["id"])
    return sorted(first.values())


# ---------------------------------------------------------------- the notes

def notes_of(reply: str) -> tuple[str, bool]:
    """The notes in a write reply, and whether it has its NOTES line."""
    lines = [ln.strip() for ln in reply.splitlines()]
    while lines and x.ITEM.match(lines[-1].replace("*", "").replace("`", "")):
        lines.pop()
    for n, ln in enumerate(lines):
        m = NOTES_LINE.match(ln.replace("**", "").replace("`", ""))
        if m:
            return "\n".join([m.group(1)] + lines[n + 1:]).strip(), True
    return "\n".join(lines).strip(), False


def stage_of(call_id: str) -> str:
    return "write" if call_id.startswith("w.") else "apply"


def collect_notes() -> dict[tuple, dict]:
    """Every write call's notes, from the replies of record; stops if one is missing."""
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(e23.run_dir(RUN))}
    out = {}
    for c in write_plan():
        r = x5.pick(recs, c["id"])
        if r is None:
            sys.exit(f"write reply {c['id']} is missing; run the write stage first")
        text, has = notes_of(r["reply"])
        out[(c["pool"], c["how"], c["sample"])] = {"id": c["id"], "record_id": r["id"], "has_line": has, "words": len(text.split()), "text": text}
    return out


# ---------------------------------------------------------------- prepare, run, form check

def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.stage == "write":
        plan = write_plan()
    else:
        notes = collect_notes()
        (OUT / "notes.json").write_text(json.dumps({"|".join(map(str, k)): v for k, v in notes.items()}, indent=1, ensure_ascii=False), encoding="utf-8")
        plan = apply_plan({k: v["text"] for k, v in notes.items()})
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan]
    path = OUT / f"calls_{a.stage}.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0106", "version": VERSION, "stage": a.stage, "calls": len(calls), "effort": p2.EFFORT,
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in calls])), "form_check": check_ids(a.stage, plan),
              "sha256_write_ask": hashlib.sha256(WRITE_ASK.encode()).hexdigest(), "sha256_notes_head": hashlib.sha256(NOTES_HEAD.encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    if a.stage == "apply":
        record["notes_without_their_line"] = sum(not v["has_line"] for v in notes.values())
        record["sha256_notes"] = hashlib.sha256((OUT / "notes.json").read_bytes()).hexdigest()
    (OUT / f"prepared_{a.stage}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {a.stage}: {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0083's loop on EXP-0088's call, limited to one stage."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = set(json.loads((OUT / f"prepared_{a.stage}.json").read_text(encoding="utf-8"))["form_check"]) if a.check else None
    todo = [c for c in e23.calls(d) if stage_of(c["id"]) == a.stage and not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"] in only or c.get("retry_of") in only)][: a.n]
    print(f"[run] {a.stage}: {len(todo)} calls to make", flush=True)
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
    """Whether the form-check replies have their form. No score and no notes are shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = json.loads((OUT / f"prepared_{a.stage}.json").read_text(encoding="utf-8"))["form_check"]
    items = {it["id"]: it for it in p2.items()}
    seen = good = 0
    for cid in want:
        path = d / "inbox" / f"{cid}.txt"
        if not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        seen += 1
        if a.stage == "write":
            text, ok = notes_of(reply)
            info = f"{len(text.split())} words"
        else:
            row = p2.read(reply, items[cid.split(".")[0]], x5.BASELINE)
            ok, info = row["parsed"], row["why"] or ""
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  {info}")
    need = len(want) if a.stage == "write" else len(want) - 1
    print(f"[formcheck] {a.stage}: {good} of {seen} in form ({len(want)} in the check; stands if at least {need} are)")


# ---------------------------------------------------------------- scoring

def brier(p: float, q: float) -> float:
    return (p - q) ** 2


def old_answers(run: str, tag_of: dict[str, str]) -> dict[tuple, float | None]:
    """Answers of earlier arms on the same items: (item, arm) -> probability (0.5 if unreadable)."""
    out = {}
    recs = {r["id"]: r for r in e23.records(e23.run_dir(run)) if r["canary_ok"]}
    for rid, r in recs.items():
        for arm, tag in tag_of.items():
            if f".{tag}." in rid and not re.search(r"\.r\d+$", rid):
                v = (x.answers(r["reply"]) or [None])[-1]
                out[(rid.split(".")[0], arm)] = sc.UNPARSED if v is None else v
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    notes = collect_notes()
    recs = {r["id"]: r for r in e23.records(d)}
    plan = apply_plan({k: v["text"] for k, v in notes.items()})
    prior = {**old_answers(p2.RUN, {"ulm": "ulm", "slm": "slm"}), **old_answers(x5.RUN, {"e20": "e20", "x20": "x20"})}
    ll: dict = {}
    rows = []
    for c in plan:
        it, arm, index = c["item"], c["arm"], c["pool"]
        key = (index, HOWS[ARMS[arm]])
        if key not in ll:
            ll[key] = c2.pool_evidence(x5.pool_of(*key))
        r = x5.pick(recs, c["id"])
        row = {"id": c["id"], "arm": arm, "pool": index, "notes": c["sample"], "item": it["id"], "n": it["cell"]["n"], "size": it["cell"]["size"],
               "got": r is not None, "reference": it["posterior"], "default": it["rules"]["default"], "in_item": it["rules"]["in_item"],
               "e_code": c2.ecode(it["world"], ll[key])}
        if r is not None:
            row.update(p2.read(r["reply"], it, x5.BASELINE))
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["err"] = x.gap(row["p"], it["posterior"])
            row["usage"] = e83.cli_usage(d, r["id"])
        for other in ("ulm", "slm", "e20", "x20"):
            row[other] = prior.get((it["id"], other))
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows), encoding="utf-8")

    got = [r for r in rows if r["got"]]
    by = {(r["arm"], r["item"]): r for r in got}
    items = list(dict.fromkeys(r["item"] for r in rows))
    write_use = [e83.cli_usage(d, x5.pick(recs, v["id"])["id"]) for v in notes.values()]
    apply_use = [r["usage"] for r in got]
    total = lambda us: int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in us))  # noqa: E731
    out: dict = {"experiment": "EXP-0106", "version": VERSION, "write_calls": len(notes), "apply_calls": len(rows), "apply_answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "notes": {"without_their_line": sum(not v["has_line"] for v in notes.values()),
                           "words_by_kind": {how: sorted(v["words"] for k, v in notes.items() if k[1] == how) for how in HOWS}},
                 "tokens": {"write": total(write_use), "apply": total(apply_use),
                            "apply_mean": round(total(apply_use) / max(len(apply_use), 1)), "write_mean": round(total(write_use) / max(len(write_use), 1))},
                 "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in write_use + apply_use)), 2), "arms": {}, "same_items": {}, "contrasts": {}}
    eb = lambda key, rs: float(np.mean([brier(r[key], r["reference"]) for r in rs]))  # noqa: E731
    for arm in ARMS:
        sub = [r for r in rows if r["arm"] == arm]
        out["arms"][arm] = {"all": x5.summary(sub), **{f"{n} past cases": x5.summary([r for r in sub if r["n"] == n]) for n in c2.LENGTHS},
                            **{f"pool {i}, notes {k}": {kk: v for kk, v in x5.summary([r for r in sub if r["pool"] == i and r["notes"] == k]).items()
                                                        if kk in ("answered", "excess_brier", "share_of_the_default_gap_removed", "e_code_share_removed_same_worlds")}
                               for i in range(x5.N_POOLS) for k in range(1, SAMPLES + 1)}}
    base_rows = [by[("g20", i)] for i in items if ("g20", i) in by]
    for other in ("ulm", "slm", "e20", "x20"):      # the earlier arms on the same items, for the scale
        rs = [r for r in base_rows if r[other] is not None]
        if rs:
            out["same_items"][other] = {"items": len(rs), "mean_abs_logodds_error": round(float(np.mean([x.gap(r[other], r["reference"]) for r in rs])), 4),
                                        "excess_brier": round(eb(other, rs), 5), "share_of_the_default_gap_removed": round(1 - eb(other, rs) / eb("default", rs), 3)}

    def less(arm: str, other: str) -> dict | None:
        """Absolute log-odds error against the reference, arm less other, on the items both answered."""
        diffs = []
        for i in items:
            r = by.get((arm, i))
            if r is None:
                continue
            if other in ARMS:
                o = by.get((other, i))
                if o is not None:
                    diffs.append(r["err"] - o["err"])
            elif r[other] is not None:
                diffs.append(r["err"] - x.gap(r[other], r["reference"]))
        return x5.interval(diffs)

    out["contrasts"] = {"g20 less no experience": less("g20", "ulm"), "g20 less gx20": less("g20", "gx20"), "gx20 less no experience": less("gx20", "ulm"),
                        "g20 less the cases in the context (e20)": less("g20", "e20"), "gx20 less the dealt-again cases (x20)": less("gx20", "x20"),
                        "g20 less stated": less("g20", "slm")}
    a_, b_ = out["contrasts"]["g20 less no experience"], out["contrasts"]["g20 less gx20"]
    out["the_lesson_carries"] = bool(a_ and b_ and a_["high"] < 0 and b_["high"] < 0)
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}; the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its, wp = p2.items(), write_plan()
    fake = {(i, how, k): f"Notes {i} {how} {k}: korin sources are sharp, velt sources are mostly duds." for i in range(x5.N_POOLS) for how in HOWS for k in range(1, SAMPLES + 1)}
    ap = apply_plan(fake)
    x5_prompts = {c["id"].split(".")[0]: c["prompt"] for c in x5.plan() if c["arm"] == "e20"}
    good = "NOTES: Velt sources are mostly duds; give them little weight.\nKorin sources are sharp.\nITEM 0000ABCD"
    bold = "**NOTES:** Trust korin.\n\nITEM 0000ABCD"
    bare = "Trust korin.\nITEM 0000ABCD"
    by_pool = Counter((c["pool"], c["sample"]) for c in ap if c["arm"] == "g20")
    checks = {
        "24 write calls and 108 apply calls, ids unique": len(wp) == 24 and len(ap) == 108 and len({c["id"] for c in wp + ap}) == 132,
        "a write prompt is EXP-0105's experience text and the request": all(c["prompt"] == c2.render_experience(x5.pool_of(c["pool"], HOWS[c["how"]])) + WRITE_ASK for c in wp)
        and all(x5_prompts[its[c["pool"]]["id"]].startswith(c["prompt"][: -len(WRITE_ASK)] + "\n\n") for c in wp if c["how"] == "true"),
        "an apply prompt is the notes and EXP-0105's item text, with no case": all(
            c["prompt"] == NOTES_HEAD.format(notes=fake[(c["pool"], ARMS[c["arm"]], c["sample"])]) + item_body(c["item"]) and "Earlier world" not in c["prompt"]
            and x5_prompts[c["item"]["id"]].endswith(item_body(c["item"])) for c in ap),
        "every pool deals both of its notes to its items": all(by_pool[(i, k)] >= 4 for i in range(x5.N_POOLS) for k in range(1, SAMPLES + 1)) and sum(by_pool.values()) == 54,
        "both arms of an item get notes of the same pool and sample": len({(c["item"]["id"], c["pool"], c["sample"]) for c in ap}) == 54,
        "no reference in an apply prompt": not any(f"{c['item']['posterior']:.4f}" in c["prompt"] for c in ap),
        "notes are read after their line, over several lines, in bold, and without it": notes_of(good) == ("Velt sources are mostly duds; give them little weight.\nKorin sources are sharp.", True)
        and notes_of(bold) == ("Trust korin.", True) and notes_of(bare) == ("Trust korin.", False),
        "stages are read from ids": all(stage_of(c["id"]) == "write" for c in wp) and all(stage_of(c["id"]) == "apply" for c in ap),
    }
    out = {"version": VERSION, "items": len(its), "write_calls": len(wp), "apply_calls": len(ap),
           "prompt_characters": {"write": int(np.mean([len(c["prompt"]) for c in wp])), "apply": int(np.mean([len(c["prompt"]) for c in ap]))},
           "form_check": {"write": check_ids("write", wp), "apply": len(check_ids("apply", ap))}, "checks": checks,
           "sha256_write_ask": hashlib.sha256(WRITE_ASK.encode()).hexdigest()}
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
            s.add_argument("--stage", required=True, choices=("write", "apply"))
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
