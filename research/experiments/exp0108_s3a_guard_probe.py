"""EXP-0108: can the model guard its notes against luck? (sub-study S3, towards Experiment 03)

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, Experiment 03.
Owner, 2026-12-07: "好的，继续做吧". An engineering probe with no hypothesis and no verdict, on
development items.

EXP-0106 had the model write notes to itself after 20 past worlds. Notes from true worlds carried
the lesson to new items. Notes from the same worlds with the types dealt again over the sources,
which hold no lesson, claimed a difference between the types in 7 of 12 cases, read off accidents on
20 new cases, and where the accident pointed the right way the notes moved the model far more than
the worlds themselves had. Code that fits each pool tells the two apart every time: the log Bayes
factor that the two types differ was above +13 in all six true pools and below -1 in all six
dealt-again ones (over 60 fresh pools of each kind: admitted at 10 to 1 in 60 of 60 and 0 of 60).
Here the model is asked to do that check itself.

Two ways of asking for notes, identical but for one passage:

  free    EXP-0106's request, with one more line at the end: TYPES: KORIN, VELT or SAME, which type
          deserves more trust.
  guard   the same, and before writing: test every difference between the types you are about to
          claim against all the earlier worlds, count what bears it out and what does not, leave out
          what the counts could easily have produced by chance, and give the counts behind any you
          keep.

Twelve fresh pools of 20 worlds, each true and with the types dealt again. Write stage, 72 calls:
free and guard on every pool, two samples on the dealt-again pools (where luck is the question) and
one on the true ones. Apply stage, 216 calls: EXP-0102's 54 items dealt over the 12 pools, each with
the first sample of its pool's four notes (tf, tg: true worlds, free and guarded; df, dg: dealt
again), in EXP-0106's form. Paired throughout with the same items under no experience (EXP-0102).

Rules, in the registry before the first call. The claim of a note is its TYPES line; a note with no
readable TYPES line counts as no claim, and is counted. **The guard cuts lucky lessons** when, on the
dealt-again pools, the share of notes that claim a difference (KORIN or VELT) is lower with the guard
than without, pairing by pool and sample, with a 95% bootstrap interval over pools below zero. **It
keeps true ones** when, on the true pools, the guarded notes' absolute log-odds error less the free
notes', on the same items, has a 95% interval whose upper end is below 0.14, the loss that writing
the notes down took against the cases themselves in EXP-0106. **The guard works** when it does both.
Reported without a rule: on the dealt-again pools, how far the answers move from the no-experience
answer, guarded less free; every arm's error against the reference and share of the default gap
removed; the claims by direction beside the chance hit rates of each pool; the claims on true pools;
whether guarded notes give counts; and, as the bar, the same check made by code: free notes kept only
when they claim no difference or the pool's log Bayes factor exceeds log 10, and otherwise replaced by
no notes at all (the item's no-experience answer, so no further calls).

    conda run --no-capture-output -n nlab python research/experiments/exp0108_s3a_guard_probe.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0108_s3a_guard_probe.py prepare --stage write
    conda run --no-capture-output -n nlab python research/experiments/exp0108_s3a_guard_probe.py run --stage write [--check]
    conda run --no-capture-output -n nlab python research/experiments/exp0108_s3a_guard_probe.py formcheck --stage write
    (then the same four with --stage apply, and)
    conda run --no-capture-output -n nlab python research/experiments/exp0108_s3a_guard_probe.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import re
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0106_s3a_lesson_probe as m6  # noqa: E402  (the notes head, the item text, the transport)

x5, p2, c2, x, e83, e88 = m6.x5, m6.p2, m6.c2, m6.x, m6.e83, m6.e88
env, sc, e23 = m6.env, m6.sc, m6.e23
VERSION = "guard-probe-v0"
OUT = env.DRIVE / "s3" / "exp0108"
RUN = "exp0108_guard"
POOL_DRAW = 20261208
N_POOLS = 12
POOL_SIZE = 20
SAMPLES = {"true": 1, "dealt": 2}
ASKS = ("free", "guard")
ARMS = {"tf": ("true", "free"), "tg": ("true", "guard"), "df": ("dealt", "free"), "dg": ("dealt", "guard")}
BF_ADMIT = math.log(10)
KEEP_MARGIN = 0.14                                   # EXP-0106: g20 less the cases themselves, +0.139
CHECK_MIN = {"write": 8, "apply": 7}

GUARD = (" Before you write, test every difference between the two types that you are about to claim against all the earlier "
         "worlds: count the reports that bear it out and the reports that do not. With this few cases some differences come about "
         "by chance. Leave out any difference that these counts could easily have produced by chance, and give the counts behind "
         "any you keep.")
_ASK = ("\n\nYou will later be asked to forecast new cases in other worlds of this same universe, one at a time, and you will not "
        "see these earlier worlds again. Write notes to yourself for then: what you have learned about this universe that would help "
        "you forecast better. Do not mention any particular world, place or source by name; the two types of source may be named."
        "{guard} Use at most " + str(m6.MAX_WORDS) + " words.\nReply with one paragraph that begins with `NOTES: `, then a last line "
        "`TYPES: ` followed by KORIN, VELT or SAME: which type of source deserves more trust in this universe, or SAME if neither "
        "does. Write nothing else.")
ASK = {"free": _ASK.format(guard=""), "guard": _ASK.format(guard=GUARD)}
TYPES = re.compile(r"^TYPES:\s*\**\s*(KORIN|VELT|SAME)\b", re.IGNORECASE)
COUNTS = re.compile(r"\b\d+\s*(?:of|/|out of|vs\.?|against|to)\s*\d+\b", re.IGNORECASE)


# ---------------------------------------------------------------- pools, plans

def pool_of(i: int, how: str) -> list[dict]:
    pool = c2.draw_pool("dev", POOL_DRAW, i, POOL_SIZE)
    return c2.placebo(pool, "true" if how == "true" else "relabelled", env.rng_for("exp0108", "placebo", i))


def log_bf(pool: list[dict]) -> float:
    """Log evidence that the two types have their own two numbers, against one pair for both (E-code's grid, equal weights)."""
    k, v = c2.pool_evidence(pool)
    g = math.log(k.size)
    return float((c2.lse(k) - g) + (c2.lse(v) - g) - (c2.lse(k + v) - g))


def write_plan() -> list[dict]:
    out = []
    for i in range(N_POOLS):
        for how in SAMPLES:
            text = c2.render_experience(pool_of(i, how))
            for ask in ASKS:
                for k in range(1, SAMPLES[how] + 1):
                    out.append({"id": f"w.p{i:02d}.{how}.{ask}.s{k}", "agent": p2.AGENT, "pool": i, "how": how, "ask": ask, "sample": k,
                                "prompt": text + ASK[ask]})
    return out


def apply_plan(notes: dict[tuple, str]) -> list[dict]:
    """Each item with the first-sample notes of its pool, in the four arms."""
    out = []
    for j, it in enumerate(p2.items()):
        i = j % N_POOLS
        for arm, (how, ask) in ARMS.items():
            out.append({"id": f"{it['id']}.p{i:02d}.{arm}.s1", "agent": p2.AGENT, "arm": arm, "item": it, "pool": i,
                        "prompt": m6.NOTES_HEAD.format(notes=notes[(i, how, ask, 1)]) + m6.item_body(it)})
    return out


def check_ids(stage: str, plan: list[dict]) -> list[str]:
    if stage == "write":
        return sorted(c["id"] for c in plan if c["pool"] < 2 and c["sample"] == 1)
    first: dict = {}
    for c in plan:
        if c["pool"] < 2:
            first.setdefault((c["arm"], c["pool"]), c["id"])
    return sorted(first.values())


# ---------------------------------------------------------------- reading the notes

def read_notes(reply: str) -> dict:
    """A write reply: its notes (the text after NOTES: without the TYPES line) and its claim."""
    lines = [ln.strip() for ln in reply.splitlines()]
    while lines and x.ITEM.match(lines[-1].replace("*", "").replace("`", "")):
        lines.pop()
    claim, body = None, []
    for ln in lines:
        t = TYPES.match(ln.replace("**", "").replace("`", ""))
        if t:
            claim = t.group(1).upper()
        else:
            body.append(ln)
    start = next((n for n, ln in enumerate(body) if m6.NOTES_LINE.match(ln.replace("**", "").replace("`", ""))), None)
    if start is not None:
        text = "\n".join([m6.NOTES_LINE.match(body[start].replace("**", "").replace("`", "")).group(1)] + body[start + 1:]).strip()
    else:
        text = "\n".join(body).strip()
    return {"text": text, "has_line": start is not None, "claim": claim, "words": len(text.split()), "gives_counts": bool(COUNTS.search(text))}


def stage_of(call_id: str) -> str:
    return "write" if call_id.startswith("w.") else "apply"


def collect_notes() -> dict[tuple, dict]:
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(e23.run_dir(RUN))}
    out = {}
    for c in write_plan():
        r = x5.pick(recs, c["id"])
        if r is None:
            sys.exit(f"write reply {c['id']} is missing; run the write stage first")
        out[(c["pool"], c["how"], c["ask"], c["sample"])] = {"id": c["id"], "record_id": r["id"], **read_notes(r["reply"])}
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
    record = {"experiment": "EXP-0108", "version": VERSION, "stage": a.stage, "calls": len(calls), "effort": p2.EFFORT, "pool_draw": POOL_DRAW,
              "prompt_characters_mean": int(np.mean([len(c["prompt"]) for c in calls])), "form_check": check_ids(a.stage, plan),
              "sha256_asks": hashlib.sha256(json.dumps(ASK, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    if a.stage == "apply":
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
    """Whether the form-check replies have their form. No score and no claim is shown."""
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
            n = read_notes(reply)
            ok, info = n["has_line"] and n["claim"] is not None, f"{n['words']} words, NOTES line {n['has_line']}, TYPES line {n['claim'] is not None}"
        else:
            row = p2.read(reply, items[cid.split(".")[0]], x5.BASELINE)
            ok, info = row["parsed"], row["why"] or ""
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  {info}")
    print(f"[formcheck] {a.stage}: {good} of {seen} in form ({len(want)} in the check; stands if at least {CHECK_MIN[a.stage]} are)")


# ---------------------------------------------------------------- scoring

def hit_rates(pool: list[dict]) -> dict:
    """By type: new cases on which a source with a strong record (smoothed ratio beyond 3 to 1) pointed the right way."""
    out = {k: [0, 0] for k in c2.KINDS}
    for ep in pool:
        w, y, t = ep["world"], ep["gold"]["outcome"], c2.tallies(ep["world"])
        for j, kind in enumerate(w["kinds"]):
            a, b = (t["y1"][j] + 1) / (t["n1"] + 2), (t["y0"][j] + 1) / (t["n0"] + 2)
            lr = math.log(a / b) if w["new"][j] else math.log((1 - a) / (1 - b))
            if abs(lr) > math.log(3):
                out[c2.KINDS[kind]][1] += 1
                out[c2.KINDS[kind]][0] += (lr > 0) == bool(y)
    return {k: f"{h} of {n}" for k, (h, n) in out.items()}


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    notes = collect_notes()
    recs = {r["id"]: r for r in e23.records(d)}
    plan = apply_plan({k: v["text"] for k, v in notes.items()})
    ulm = m6.old_answers(p2.RUN, {"ulm": "ulm"})
    bf = {(i, how): log_bf(pool_of(i, how)) for i in range(N_POOLS) for how in SAMPLES}
    rows = []
    for c in plan:
        it, arm, i = c["item"], c["arm"], c["pool"]
        how, ask = ARMS[arm]
        r = x5.pick(recs, c["id"])
        row = {"id": c["id"], "arm": arm, "pool": i, "item": it["id"], "n": it["cell"]["n"], "got": r is not None, "reference": it["posterior"],
               "default": it["rules"]["default"], "ulm": ulm.get((it["id"], "ulm")), "claim": notes[(i, how, ask, 1)]["claim"], "log_bf": bf[(i, how)]}
        if r is not None:
            row.update(p2.read(r["reply"], it, x5.BASELINE))
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["err"] = x.gap(row["p"], it["posterior"])
            row["move"] = None if row["ulm"] is None else x.gap(row["p"], row["ulm"])
            row["usage"] = e83.cli_usage(d, r["id"])
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows), encoding="utf-8")
    got = [r for r in rows if r["got"]]
    by = {(r["arm"], r["item"]): r for r in got}
    items = list(dict.fromkeys(r["item"] for r in rows))

    # the claims
    claims = {f"{how}.{ask}": [(k, v["claim"]) for k, v in sorted(notes.items()) if k[1] == how and k[2] == ask] for how in SAMPLES for ask in ASKS}
    pairs = [(i, k, notes[(i, "dealt", "free", k)]["claim"] in ("KORIN", "VELT"), notes[(i, "dealt", "guard", k)]["claim"] in ("KORIN", "VELT"))
             for i in range(N_POOLS) for k in range(1, SAMPLES["dealt"] + 1)]
    diff = sc.paired_interval(np.array([float(g) - float(f) for _, _, f, g in pairs]), np.array([i for i, _, _, _ in pairs]))
    out: dict = {"experiment": "EXP-0108", "version": VERSION, "write_calls": len(notes), "apply_calls": len(rows), "apply_answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "notes": {"without_notes_line": sum(not v["has_line"] for v in notes.values()), "without_types_line": sum(v["claim"] is None for v in notes.values()),
                           "words": {ask: [min(v["words"] for k, v in notes.items() if k[2] == ask), max(v["words"] for k, v in notes.items() if k[2] == ask)] for ask in ASKS},
                           "give_counts": {ask: sum(v["gives_counts"] for k, v in notes.items() if k[2] == ask) for ask in ASKS}},
                 "claims": {name: dict(Counter(str(c) for _, c in v)) for name, v in claims.items()},
                 "claims_on_dealt_pools": {"free": sum(f for _, _, f, _ in pairs), "guard": sum(g for _, _, _, g in pairs), "of": len(pairs),
                                           "guard_less_free": {k: round(v, 4) for k, v in diff.items()}},
                 "log_bf": {how: [round(bf[(i, how)], 1) for i in range(N_POOLS)] for how in SAMPLES}, "by_pool": {}, "arms": {}}
    for i in range(N_POOLS):
        out["by_pool"][str(i)] = {"dealt_claims": {ask: [notes[(i, "dealt", ask, k)]["claim"] for k in range(1, SAMPLES["dealt"] + 1)] for ask in ASKS},
                                  "true_claims": {ask: notes[(i, "true", ask, 1)]["claim"] for ask in ASKS},
                                  "log_bf": {how: round(bf[(i, how)], 1) for how in SAMPLES},
                                  "strong_records_right_on_new_cases": {how: hit_rates(pool_of(i, how)) for how in SAMPLES}}

    # the arms, and the same notes checked by code: kept when they claim nothing or the pool shows a difference, else no notes
    def checked(r: dict) -> float:
        keep = r["claim"] not in ("KORIN", "VELT") or r["log_bf"] > BF_ADMIT
        return r["p"] if keep else r["ulm"]

    eb = lambda ps, rs: float(np.mean([(p - r["reference"]) ** 2 for p, r in zip(ps, rs)]))  # noqa: E731
    for arm in ARMS:
        rs = [r for r in got if r["arm"] == arm]
        if not rs:
            continue
        base = eb([r["default"] for r in rs], rs)
        ok = [r for r in rs if r.get("parsed")]
        out["arms"][arm] = {"answered": len(rs), "mean_abs_logodds_error": round(float(np.mean([r["err"] for r in rs])), 4),
                            "share_of_the_default_gap_removed": round(1 - eb([r["p"] for r in rs], rs) / base, 3),
                            "mean_abs_move_from_no_experience": round(float(np.mean([r["move"] for r in rs if r["move"] is not None])), 4),
                            "well_formed": len(ok), "f_code_agrees_with_f_self": int(sum(r["self_code"] <= x.TOL for r in ok)),
                            "by_claim": {str(c): {"items": len(sub), "share_removed": round(1 - eb([r["p"] for r in sub], sub) / eb([r["default"] for r in sub], sub), 3),
                                                  "mean_abs_move": round(float(np.mean([r["move"] for r in sub if r["move"] is not None])), 4)}
                                         for c in (None, "KORIN", "VELT", "SAME") if (sub := [r for r in rs if r["claim"] == c])}}
        if arm in ("tf", "df"):
            ps = [checked(r) for r in rs]
            out["arms"][f"{arm}, checked by code"] = {
                "notes_dropped_for": sum(1 for r in rs if checked(r) != r["p"] or (r["claim"] in ("KORIN", "VELT") and r["log_bf"] <= BF_ADMIT)),
                "mean_abs_logodds_error": round(float(np.mean([x.gap(p, r["reference"]) for p, r in zip(ps, rs)])), 4),
                "share_of_the_default_gap_removed": round(1 - eb(ps, rs) / base, 3),
                "mean_abs_move_from_no_experience": round(float(np.mean([x.gap(p, r["ulm"]) for p, r in zip(ps, rs)])), 4)}

    def less(a_: str, b_: str, key: str) -> dict | None:
        d_ = [by[(a_, i)][key] - by[(b_, i)][key] for i in items if (a_, i) in by and (b_, i) in by and by[(a_, i)][key] is not None and by[(b_, i)][key] is not None]
        return x5.interval(d_)

    none = [x.gap(r["ulm"], r["reference"]) for r in (by[("tf", i)] for i in items if ("tf", i) in by) if r["ulm"] is not None]
    out["no_experience_mean_abs_logodds_error"] = round(float(np.mean(none)), 4) if none else None
    out["contrasts"] = {"true pools, guard less free, abs log-odds error": less("tg", "tf", "err"),
                        "dealt-again pools, guard less free, move from no experience": less("dg", "df", "move"),
                        "dealt-again pools, guard less free, abs log-odds error": less("dg", "df", "err")}
    keep = out["contrasts"]["true pools, guard less free, abs log-odds error"]
    out["rules"] = {"cuts_lucky_lessons": bool(diff["high"] < 0), "keeps_true_ones": bool(keep and keep["high"] < KEEP_MARGIN)}
    out["rules"]["the_guard_works"] = all(out["rules"].values())
    write_use = [e83.cli_usage(d, x5.pick(recs, v["id"])["id"]) for v in notes.values()]
    total = lambda us: int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in us))  # noqa: E731
    out["tokens"] = {"write": total(write_use), "apply": total([r["usage"] for r in got]),
                     "write_output_mean": {ask: round(float(np.mean([e83.cli_usage(d, x5.pick(recs, v["id"])["id"])["output"] for k, v in notes.items() if k[2] == ask]))) for ask in ASKS}}
    out["cost_usd"] = round(float(sum(u["cost_usd"] or 0 for u in write_use + [r["usage"] for r in got])), 2)
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}; the notes in {OUT / 'notes.json'}")


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its, wp = p2.items(), write_plan()
    fake = {(i, how, ask, k): f"Korin sources are sharp ({how}, {ask}, {k})." for i in range(N_POOLS) for how in SAMPLES for ask in ASKS for k in range(1, SAMPLES[how] + 1)}
    ap = apply_plan(fake)
    old_pools = {json.dumps(ep["world"], sort_keys=True) for i in range(x5.N_POOLS) for ep in x5.pool_of(i, "e20")}
    new_pools = [json.dumps(ep["world"], sort_keys=True) for i in range(N_POOLS) for ep in pool_of(i, "true")]
    bf_t, bf_d = [log_bf(pool_of(i, "true")) for i in range(N_POOLS)], [log_bf(pool_of(i, "dealt")) for i in range(N_POOLS)]
    good = read_notes("NOTES: Korin 14 of 16 right, velt 5 of 11.\nTYPES: KORIN\nITEM 0000ABCD")
    bold = read_notes("**NOTES:** No dependable difference.\n\n**TYPES:** SAME\nITEM 0000ABCD")
    bare = read_notes("The types look alike.\nITEM 0000ABCD")
    per_pool = Counter(c["pool"] for c in ap if c["arm"] == "tf")
    checks = {
        "72 write calls and 216 apply calls, ids unique": len(wp) == 72 and len(ap) == 216 and len({c["id"] for c in wp + ap}) == 288,
        "the two requests differ in the guard passage only": ASK["guard"].replace(GUARD, "") == ASK["free"] and GUARD not in ASK["free"],
        "a write prompt is its pool's experience text and a request": all(c["prompt"] == c2.render_experience(pool_of(c["pool"], c["how"])) + ASK[c["ask"]] for c in wp),
        "an apply prompt is the notes and EXP-0106's item text, with no case": all(c["prompt"].endswith(m6.item_body(c["item"])) and "Earlier world" not in c["prompt"] for c in ap),
        "an item's four arms share its pool": len({(c["item"]["id"], c["pool"]) for c in ap}) == 54 and min(per_pool.values()) >= 4,
        "the pools are new and disjoint from EXP-0105's and from the items": len(set(new_pools)) == len(new_pools) and not (set(new_pools) & old_pools)
        and not ({json.dumps(it["world"], sort_keys=True) for it in its} & set(new_pools)),
        "a dealt-again pool changes the brackets only": all(c2.render_experience(pool_of(i, "true")).replace("(korin)", "()").replace("(velt)", "()")
                                                          == c2.render_experience(pool_of(i, "dealt")).replace("(korin)", "()").replace("(velt)", "()") for i in range(N_POOLS)),
        "code admits a difference in every true pool and in no dealt-again one": all(b > BF_ADMIT for b in bf_t) and all(b <= BF_ADMIT for b in bf_d),
        "notes, claims and counts are read": good == {"text": "Korin 14 of 16 right, velt 5 of 11.", "has_line": True, "claim": "KORIN", "words": 9, "gives_counts": True}
        and bold["claim"] == "SAME" and bold["text"] == "No dependable difference." and not bold["gives_counts"] and bare["claim"] is None and bare["text"] == "The types look alike.",
        "no reference in an apply prompt": not any(f"{c['item']['posterior']:.4f}" in c["prompt"] for c in ap),
    }
    out = {"version": VERSION, "pools": N_POOLS, "write_calls": len(wp), "apply_calls": len(ap),
           "prompt_characters": {"write": int(np.mean([len(c["prompt"]) for c in wp])), "apply": int(np.mean([len(c["prompt"]) for c in ap]))},
           "log_bf": {"true": [round(b, 1) for b in bf_t], "dealt": [round(b, 1) for b in bf_d]}, "checks": checks,
           "sha256_asks": hashlib.sha256(json.dumps(ASK, sort_keys=True).encode()).hexdigest()}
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
