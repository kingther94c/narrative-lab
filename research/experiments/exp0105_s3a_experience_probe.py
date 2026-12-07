"""EXP-0105: can the model learn the two types of source from experience? A probe for Experiment 03 (sub-study S3).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, Experiment 03 (arm
E and its yoked control) and "Experiment 03's benchmark is redrawn around the one gap that can
be learned". Owner, 2026-12-03 and 2026-12-06: all of S3 goes ahead together. An engineering
probe with no hypothesis and no verdict, on development items. It is run only if EXP-0102 finds
headroom: that the model left to itself is short of the reference in EXP-0101's universe, and
that told the universe it reaches it.

EXP-0101 shows by code what experience is worth there: a reader who has seen 5 past worlds
removes 89% of the default reader's loss, and one who has seen 20 removes 97%; with the types
dealt again over the same worlds it removes nothing. This probe puts the same worlds before
the model. The item is EXP-0102's, in its unstated form with the same ledger, so EXP-0102's arm
without experience is the paired baseline and its stated arm the ceiling. Before the item
stands a block of past worlds (EXP-0101's ``render_experience``: each world's record, the
reports on its own new case, how it ended).

  e05, e20   5 or 20 past worlds of the universe, the 5 being the first five of the 20.
  x05, x20   the same worlds with the types dealt again over their sources (EXP-0101's
             ``relabelled`` placebo): the same text but for the bracket after each source's
             name, and nothing left to learn about a type.

Six pools of 20 worlds, the 54 items dealt over them in turn, so that no result rests on one
pool's luck. One sample, ``--effort medium``, 216 calls.

What a reply gives is EXP-0102's: F-self, F-code, the four open lines (for each type the dud
prior and the Beta prior of a rate) and the forecast those lines lead to. Beside every answer
stand, by code and on the same item: the reference, the default reader, and E-code given the
same worlds the model was given (the true pool, or the dealt-again one).

Rules, in the registry before the first call. A reply whose probability cannot be read scores
0.5 and is counted; EXP-0102's conditions say when a ledger is well formed. The model is said to
**learn from experience at K worlds** when both paired differences in absolute log-odds error
against the reference have a 95% bootstrap interval over items below zero: the arm with the
true pool less EXP-0102's arm without experience, and the arm with the true pool less the arm
with the dealt-again pool. Reported without a rule: the share of the default reader's excess
Brier loss that each arm removes, beside E-code's on the same items and pools; each arm's
distance from E-code; the dealt-again arm less the arm without experience (does a pool that
teaches nothing do harm); the open numbers named after experience, beside the universe's; the
classes of EXP-0087 with the reply's own reading as the target; by pool, by record length;
tokens and seconds.

The first 12 calls (each arm on the first item of three pools) are read for form only; the form
stands if at least 10 parse.

    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0105_s3a_experience_probe.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0102_s3a_probe_l2c as p2  # noqa: E402  (the items, the ledger with its open lines, the reading of a reply)

c2, x, e83 = p2.c2, p2.x, p2.e83
env, sc, e23 = e83.env, e83.sc, e83.e23
VERSION = "experience-probe-v0"
OUT = env.DRIVE / "s3" / "exp0105"
RUN = "exp0105_experience"
POOL_DRAW = 20261206
N_POOLS = 6
ARMS = {"e05": ("true", 5), "e20": ("true", 20), "x05": ("relabelled", 5), "x20": ("relabelled", 20)}
BASELINE = "ulm"            # EXP-0102's arm on the same items: unstated, ledger, no experience
CEILING = "slm"             # EXP-0102's stated arm
TOL = x.TOL
CHECK_MIN = 10


# ---------------------------------------------------------------- pools and calls

def pool_of(index: int, arm: str) -> list[dict]:
    """The past worlds an arm shows with pool ``index``: a prefix of its 20, true or with the types dealt again."""
    how, k = ARMS[arm]
    pool = c2.draw_pool("dev", POOL_DRAW, index, 20)[:k]
    return c2.placebo(pool, how, env.rng_for("exp0105", "placebo", index, k))


def plan() -> list[dict]:
    out = []
    for j, it in enumerate(p2.items()):
        index = j % N_POOLS
        domain = c2.domain_of(it)
        body = c2.render(p2.blind(it), "unstated") + p2.ask("ledger_first", domain)
        for arm in ARMS:
            out.append({"id": f"{it['id']}.p{index}.{arm}.s1", "arm": arm, "item": it, "pool": index, "agent": p2.AGENT,
                        "prompt": c2.render_experience(pool_of(index, arm)) + "\n\n" + body})
    return out


def check_ids() -> list[str]:
    first: dict = {}
    for c in plan():
        if c["pool"] < 3:
            first.setdefault((c["arm"], c["pool"]), c["id"])
    return sorted(first.values())


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in plan()]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0105", "version": VERSION, "calls": len(calls), "items": len(p2.items()), "pools": N_POOLS, "pool_draw": POOL_DRAW,
              "effort": p2.EFFORT, "prompt_characters": {arm: int(np.mean([len(c["prompt"]) for c in plan() if c["arm"] == arm])) for arm in ARMS},
              "form_check": check_ids(),
              "sha256_experience_text": hashlib.sha256(c2.EXPERIENCE.encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0088's call (effort named on the command line) in EXP-0083's loop."""
    import exp0088_s3p_ledger_dev as e88  # noqa: PLC0415
    assert e88.EFFORT == p2.EFFORT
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


# ---------------------------------------------------------------- scoring

def pick(recs: dict, call_id: str) -> dict | None:
    for suffix in ("", ".r1", ".r2", ".r3"):
        r = recs.get(call_id + suffix)
        if r is not None and r["canary_ok"]:
            return r
    return recs.get(call_id)


def interval(d: list[float]) -> dict | None:
    return {k: round(v, 4) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


def brier(p: float, q: float) -> float:
    return (p - q) ** 2


def summary(rows: list[dict]) -> dict:
    got = [r for r in rows if r["got"]]
    out: dict = {"calls": len(rows), "answered": len(got)}
    if not got:
        return out
    eb = lambda key: float(np.mean([brier(r[key], r["reference"]) for r in got]))  # noqa: E731
    base = eb("default")
    out.update({
        "unreadable_probability": sum(r["f_self"] is None for r in got),
        "mean_abs_logodds_error": round(float(np.mean([r["err"] for r in got])), 4),
        f"within_{TOL}_of_the_reference": int(sum(r["err"] <= TOL for r in got)),
        "excess_brier": round(eb("p"), 5), "default_reader_excess_brier": round(base, 5),
        "share_of_the_default_gap_removed": round(1 - eb("p") / base, 3),
        "e_code_share_removed_same_worlds": round(1 - eb("e_code") / base, 3),
        "mean_abs_logodds_distance_to_e_code": round(float(np.mean([x.gap(r["p"], r["e_code"]) for r in got])), 4),
        "mean_abs_logodds_distance_to_the_default_reader": round(float(np.mean([x.gap(r["p"], r["default"]) for r in got])), 4)})
    ok = [r for r in got if r.get("parsed")]
    out["ledger"] = {"well_formed": len(ok), "not_well_formed": dict(Counter(r["why"] for r in got if not r.get("parsed"))),
                     "f_code_agrees_with_f_self": int(sum(r["self_code"] <= TOL for r in ok)),
                     "classes": dict(Counter(r.get("class", "no reading of its own") for r in ok)),
                     "matches": dict(Counter(m for r in ok for m in r["matches"]))}
    named: dict = {}
    for key in ("dud korin", "dud velt", "rate korin", "rate velt"):
        vals = [json.dumps(r["named"].get(key)) for r in got if "named" in r]
        named[key] = dict(Counter(vals).most_common(6))
    out["open_numbers_named"] = named
    use = [r["usage"] for r in got]
    out["usage"] = {k: round(float(np.mean([u[k] for u in use])), 1) for k in ("cache_write", "output", "seconds")}
    out["usage"]["tokens"] = int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use))
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    old = {r["id"]: r for r in e23.records(e23.run_dir(p2.RUN)) if r["canary_ok"]}
    ll: dict = {}
    rows = []
    for c in plan():
        it, arm, index = c["item"], c["arm"], c["pool"]
        if (index, arm) not in ll:
            ll[(index, arm)] = c2.pool_evidence(pool_of(index, arm))
        r = pick(recs, c["id"])
        row = {"id": c["id"], "arm": arm, "pool": index, "item": it["id"], "n": it["cell"]["n"], "size": it["cell"]["size"], "got": r is not None,
               "reference": it["posterior"], "default": it["rules"]["default"], "in_item": it["rules"]["in_item"],
               "e_code": c2.ecode(it["world"], ll[(index, arm)])}
        if r is not None:
            row.update(p2.read(r["reply"], it, BASELINE))
            row["p"] = sc.UNPARSED if row["f_self"] is None else row["f_self"]
            row["err"] = x.gap(row["p"], it["posterior"])
            row["usage"] = e83.cli_usage(d, r["id"])
        for tag in (BASELINE, CEILING, "upm"):       # EXP-0102's answers to the same item
            form = "stated" if tag == CEILING else "unstated"
            o = old.get(f"{it['id']}.{form}.{tag}.s1")
            v = None if o is None else (x.answers(o["reply"]) or [None])[-1]
            row[tag] = None if o is None else (sc.UNPARSED if v is None else v)
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows), encoding="utf-8")
    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0105", "version": VERSION, "calls": len(rows), "answered": len(got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2), "arms": {}, "contrasts": {}, "learns_from_experience": {}}
    for arm in ARMS:
        sub = [r for r in rows if r["arm"] == arm]
        out["arms"][arm] = {"all": summary(sub), **{f"{n} past cases": summary([r for r in sub if r["n"] == n]) for n in c2.LENGTHS},
                            **{f"pool {i}": {k: v for k, v in summary([r for r in sub if r["pool"] == i]).items()
                                             if k in ("answered", "excess_brier", "share_of_the_default_gap_removed", "e_code_share_removed_same_worlds")}
                               for i in range(N_POOLS)}}
    by = {(r["arm"], r["item"]): r for r in got}
    items = list(dict.fromkeys(r["item"] for r in rows))
    base_rows = [by[("e05", i)] for i in items if ("e05", i) in by and by[("e05", i)][BASELINE] is not None]
    if base_rows:   # EXP-0102's two arms on these items, for the scale
        eb = lambda key: float(np.mean([brier(r[key], r["reference"]) for r in base_rows]))  # noqa: E731
        out["exp0102_same_items"] = {"items": len(base_rows), "no_experience_excess_brier": round(eb(BASELINE), 5),
                                     "no_experience_share_removed": round(1 - eb(BASELINE) / eb("default"), 3),
                                     "stated_excess_brier": round(eb(CEILING), 5) if all(r[CEILING] is not None for r in base_rows) else None,
                                     "no_experience_mean_abs_logodds_error": round(float(np.mean([x.gap(r[BASELINE], r["reference"]) for r in base_rows])), 4)}

    def less(arm: str, other: str) -> dict | None:
        """Absolute log-odds error against the reference, arm less other, on the items both answered."""
        d_ = []
        for i in items:
            r = by.get((arm, i))
            if r is None:
                continue
            if other in ARMS:
                o = by.get((other, i))
                if o is not None:
                    d_.append(r["err"] - o["err"])
            elif r[other] is not None:
                d_.append(r["err"] - x.gap(r[other], r["reference"]))
        return interval(d_)

    for k in ("05", "20"):
        e, xx = f"e{k}", f"x{k}"
        c = {f"{e} less no experience": less(e, BASELINE), f"{e} less {xx}": less(e, xx), f"{xx} less no experience": less(xx, BASELINE),
             f"{e} less stated": less(e, CEILING)}
        out["contrasts"].update(c)
        a_, b_ = c[f"{e} less no experience"], c[f"{e} less {xx}"]
        out["learns_from_experience"][f"{int(k)} worlds"] = bool(a_ and b_ and a_["high"] < 0 and b_["high"] < 0)
    out["contrasts"]["e20 less e05"] = less("e20", "e05")
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}")


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check parses. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = set(check_ids())
    seen = good = 0
    for c in plan():
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in want or not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        row = p2.read(reply, c["item"], BASELINE)
        seen += 1
        good += row["parsed"]
        print(f"{'ok ' if row['parsed'] else 'NO '} {c['id']}" + ("" if row["parsed"] else f"  <- {row['why']}"))
        if not row["parsed"] or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} parse ({len(want)} in the check; the form stands if at least {CHECK_MIN} parse)")


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    its, calls = p2.items(), plan()
    by = {c["id"]: c for c in calls}
    pools = {i: c2.draw_pool("dev", POOL_DRAW, i, 20) for i in range(N_POOLS)}
    item_worlds = {json.dumps(it["world"], sort_keys=True) for it in its}
    base = float(np.mean([brier(it["rules"]["default"], it["posterior"]) for it in its]))
    removed: dict = {}
    for arm in ARMS:
        ll = {i: c2.pool_evidence(pool_of(i, arm)) for i in range(N_POOLS)}
        removed[arm] = round(1 - float(np.mean([brier(c2.ecode(it["world"], ll[j % N_POOLS]), it["posterior"]) for j, it in enumerate(its)])) / base, 3)
    it0 = its[0]
    true5, dealt5 = pool_of(0, "e05"), pool_of(0, "x05")
    text_e, text_x = c2.render_experience(true5), c2.render_experience(dealt5)
    strip = lambda t: t.replace("(korin)", "()").replace("(velt)", "()")  # noqa: E731
    reply = p2.write_reply(it0, c2.DEFAULT)
    checks = {
        "216 calls, ids unique, every arm on every item": len(calls) == 4 * len(its) == 216 and len(by) == len(calls),
        "an item's four arms share its pool and its item text": all(
            len({by[f"{it['id']}.p{j % N_POOLS}.{arm}.s1"]["prompt"].split("\n\n", 1)[1] for arm in ARMS}) == 1 for j, it in enumerate(its)),
        "the item text is EXP-0102's unstated ledger prompt": all(
            c["prompt"].endswith(c2.render(p2.blind(c["item"]), "unstated") + p2.ask("ledger_first", c2.domain_of(c["item"]))) for c in calls),
        "five worlds are the first five of the twenty": all(pool_of(i, "e05") == pool_of(i, "e20")[:5] for i in range(N_POOLS)),
        "the dealt-again pool differs from the true one in the brackets only": strip(text_e) == strip(text_x) and text_e != text_x
        and Counter(k for ep in true5 for k in ep["world"]["kinds"]) == Counter(k for ep in dealt5 for k in ep["world"]["kinds"]),
        "the experience text parses back": [(w["kinds"], w["new"], w["outcome"]) for w in c2.parse_experience(text_e, [c2.domain_of(ep) for ep in true5])]
        == [(ep["world"]["kinds"], ep["world"]["new"], ep["gold"]["outcome"]) for ep in true5],
        "no pool world is an item": not any(json.dumps(ep["world"], sort_keys=True) in item_worlds for p in pools.values() for ep in p),
        "pools are disjoint": len({ep["id"] for p in pools.values() for ep in p}) == 20 * N_POOLS,
        "no reference, outcome of the item or true number in a prompt": not any(f"{c['item']['posterior']:.4f}" in c["prompt"] for c in calls),
        "E-code learns from the true pools and not from the dealt-again ones": removed["e20"] > 0.8 and removed["e05"] > 0.5 and removed["x20"] < 0.25 and removed["x05"] < 0.25,
        "a ledger reply is read by EXP-0102's reader": p2.read(reply, it0, BASELINE)["parsed"],
    }
    out = {"version": VERSION, "items": len(its), "calls": len(calls), "form_check_calls": len(check_ids()),
           "prompt_characters": {arm: int(np.mean([len(c["prompt"]) for c in calls if c["arm"] == arm])) for arm in ARMS},
           "default_reader_excess_brier_on_these_items": round(base, 5), "e_code_share_removed_on_these_items_and_pools": removed, "checks": checks}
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
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
        if name == "formcheck":
            s.add_argument("--show", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
