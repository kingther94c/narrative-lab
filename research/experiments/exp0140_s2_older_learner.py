"""EXP-0140: an older model learns a playbook on quarters it cannot remember; does it help Opus 5.5? S2 option D

Registry: research/registry/experiment_registry.md, EXP-0140 (approved by the owner 2026-12-22, "嗯，好的，都批准", with the
pull). EXP-0139: Claude Opus 4.8 shows no knowledge of outcomes of releases filed from February 2026. Here Opus 4.8 learns
a playbook from such releases, with true outcomes and with shuffled ones, and the playbooks are judged on Opus 4.8's
held-out clean episodes and on Opus 5.5's 197 clean episodes (EXP-0036's A1 prompts word for word).

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0140_s2_older_learner.py pull        # EXP-0021's fetch for the releases filed Feb to Jun 2026 not on the drive
    $P/exp0140_s2_older_learner.py prepare     # curriculum and held-out set
    $P/exp0140_s2_older_learner.py learn       # the two chains, in batches (resumable; rerun after a limit)
    $P/exp0140_s2_older_learner.py judge       # then emit (this script), EXP-0027's run and EXP-0023's ingest, run exp0140j
    $P/exp0140_s2_older_learner.py score
"""

from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0021_s2a_pull as e21  # noqa: E402
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0135_s2_brief_ladder as e135  # noqa: E402
import exp0137_s2_replay_playbook as e137  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0140"
RUN, JRUN = "exp0140", "exp0140j"
SEED = 20261223
LEARNER = "roster-claude-opus-4-8"
FROM, TO = "2026-02-01", "2026-06-30"  # releases filed after Opus 4.8's cutoff whose outcome is labelled (EXP-0139)
TOP = 500
BATCH = 15
WORDS = 400
HERE = Path(__file__).resolve().parent

REFLECT = """You keep a playbook of general lessons for one task: reading a company's quarterly earnings release, with facts computed by code, and judging whether next quarter its year-on-year revenue growth will be higher than this quarter's, and whether its gross margin, operating margin and net income will be higher than in the same quarter a year earlier.

Below are the current playbook and {n} cases. For each case: the facts computed by code from the release and earlier filings, the forecast made from the release with the current playbook, and what then happened. Revise the playbook: keep lessons that held, change or drop lessons that failed, and add a lesson only if several cases support it and it is likely to hold for other companies.

Rules for the playbook: at most {words} words; general lessons only; no names of companies, products or people, and no dates.

Reply in exactly this format:
CHANGES: <at most two sentences>
PLAYBOOK:
<the full revised playbook>

The current playbook:
{playbook}

{cases}"""


def candidates() -> list[dict]:
    """Labelled releases of the 500 largest companies, training and development side, filed FROM to TO."""
    by = e36.e20.load_series()
    ranked = sorted(by, key=lambda c: -max(r["rev"] for r in by[c][-4:]))
    rank = {c: i for i, c in enumerate(ranked)}
    lab = {(e["cik"], e["end"]): e for e in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    out = []
    for r in e26.load(e22.LIST):
        e = lab.get((r["cik"], r["quarter_end"]))
        if not e or e["y_accelerates"] is None or e["side"] == "test" or rank.get(r["cik"], 10**6) >= TOP or not FROM <= r["filing_date"] <= TO:
            continue
        out.append({**r, "rank": rank[r["cik"]]})
    return out


def pull(_: argparse.Namespace) -> None:
    """EXP-0021's fetch, unchanged, on the releases of this window that are not on the drive; texts go to EXP-0021's folder."""
    e23.need_drive()
    e21.OUT = OUT / "pull"
    e21.OUT.mkdir(parents=True, exist_ok=True)
    todo = [r for r in candidates() if e22.text_path(r) is None]
    (e21.OUT / "draw.jsonl").write_text("".join(json.dumps(r) + "\n" for r in sorted(todo, key=lambda r: r["accession"])), encoding="utf-8")
    print(f"[pull] {len(todo)} releases to fetch", flush=True)
    e21.fetch(argparse.Namespace())


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    judge_ciks = {k["cik"] for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"}
    eps_by = {(p["cik"], p["end"]): p for p in e36.pool()[1]}
    usable = []
    for r in candidates():
        p = e22.text_path(r)
        if p is None:
            continue
        t = p.read_text(encoding="utf-8")
        if len(t) > e26.MAX_CHARS or not e26.EARNINGS.search(t):
            continue
        usable.append({"cik": r["cik"], "accession": r["accession"], "filing_date": r["filing_date"], "quarter_end": r["quarter_end"],
                       "y": eps_by[(r["cik"], r["quarter_end"])]["y"]})
    rng = random.Random(SEED)
    cur = sorted([u for u in usable if u["cik"] not in judge_ciks], key=lambda u: (u["filing_date"], u["accession"]))
    perm = list(range(len(cur)))
    while any(i == j for i, j in enumerate(perm)):
        rng.shuffle(perm)
    for i, p in enumerate(cur):
        p["n"], p["placebo_y"] = i, cur[perm[i]]["y"]
    held: dict[str, dict] = {}
    for u in sorted([u for u in usable if u["cik"] in judge_ciks], key=lambda u: u["filing_date"]):
        held[u["cik"]] = u  # the latest release per company
    held_l = sorted(held.values(), key=lambda u: u["accession"])
    for i, h in enumerate(held_l):
        h["h"] = i
    for what, xs in (("curriculum", cur), ("held_out", held_l)):
        (OUT / f"{what}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in xs), encoding="utf-8")
    rep = {"usable": len(usable), "curriculum": len(cur), "curriculum_companies": len({c["cik"] for c in cur}), "batches": -(-len(cur) // BATCH),
           "held_out": len(held_l), "curriculum_months": sorted({c["filing_date"][:7] for c in cur}),
           "share_higher": {lab: round(float(np.mean([c["y"][lab] for c in cur if c["y"][lab] is not None])), 3) for lab in e137.NAMES}}
    (OUT / "prepare.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


_cache: dict = {}


def a1(p: dict) -> tuple[str, str]:
    """EXP-0036's A1 prompt for an episode, its code facts built without a reader form; and the facts text."""
    if not _cache:
        _cache["lines"], _cache["eps"] = e36.pool()
        _cache["series"] = e22.load_series()
    rel = e36.release_text(p)
    ftext, _ = e36.facts(p, _cache["series"].get(p["cik"], []), _cache["lines"], _cache["eps"], None, rel)
    return e36.pm_prompt("a1", rel, ftext, None), ftext


def dispatch(run: str, items: list[dict], tag: str) -> dict[str, str]:
    f = OUT / f"items_{tag}.jsonl"
    f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    e23.AGENTS.add(LEARNER)
    e23.emit(argparse.Namespace(run=run, items=str(f)))
    py = [sys.executable, "-u"]
    for cmd in (["exp0027_s2a_cli_dispatch_v2.py", "run", "--run", run], ["exp0023_s2a_dispatch.py", "ingest", "--run", run]):
        subprocess.run(py + [str(HERE / cmd[0])] + cmd[1:], check=True, stdout=subprocess.DEVNULL)
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / run) if r["canary_ok"]}
    if any(x["id"] not in got for x in items):
        sys.exit(f"unanswered at {tag}: run learn again after the limit resets")
    return got


def learn(_: argparse.Namespace) -> None:
    cur = e26.load(OUT / "curriculum.jsonl")
    state_path = OUT / "chains.json"
    st = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {c: {"playbook": "(empty: no lessons yet)", "batches": []} for c in ("real", "placebo")}
    for b0 in range(0, len(cur), BATCH):
        bi = b0 // BATCH
        if all(len(st[c]["batches"]) > bi for c in st):
            continue
        batch = cur[b0:b0 + BATCH]
        built = {p["n"]: a1(p) for p in batch}
        items = [{"id": f"{c[0]}{bi:02d}-f{p['n']:03d}", "agent": LEARNER,
                  "prompt": built[p["n"]][0] if bi == 0 else e137.with_playbook(built[p["n"]][0], st[c]["playbook"])} for c in st for p in batch]
        got = dispatch(RUN, items, f"{bi:02d}f")
        items = []
        for c in st:
            cases = []
            for j, p in enumerate(batch, 1):
                y = p["y"] if c == "real" else p["placebo_y"]
                cases.append(f"Case {j}.\nFacts computed by code:\n{built[p['n']][1]}\n\nThe forecast:\n{got[f'{c[0]}{bi:02d}-f{p['n']:03d}'].strip()}\n\nWhat happened next quarter:\n{e137.outcome(y)}")
            items.append({"id": f"{c[0]}{bi:02d}-r", "agent": LEARNER, "prompt": REFLECT.format(n=len(batch), words=WORDS, playbook=st[c]["playbook"], cases="\n\n".join(cases))})
        got = dispatch(RUN, items, f"{bi:02d}r") | got
        for c in st:
            m = e137.PB.search(got[f"{c[0]}{bi:02d}-r"])
            if m and m.group(1).strip():
                st[c]["playbook"] = m.group(1).strip()
            st[c]["batches"].append({"batch": bi, "forecast": {str(p["n"]): {lab: e129.prob_in(got[f"{c[0]}{bi:02d}-f{p['n']:03d}"], lab) for lab in e137.NAMES} for p in batch},
                                     "playbook_words": len(st[c]["playbook"].split()), "parsed": bool(m)})
        state_path.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[learn] batch {bi}: words " + ", ".join(f"{c} {st[c]['batches'][-1]['playbook_words']}" for c in st), flush=True)


def judge(_: argparse.Namespace) -> None:
    st = json.loads((OUT / "chains.json").read_text(encoding="utf-8"))
    n_b = -(-len(e26.load(OUT / "curriculum.jsonl")) // BATCH)
    assert all(len(st[c]["batches"]) == n_b for c in st), "the chains are not finished"
    rng = random.Random(SEED + 1)
    items = []
    for c in st:
        (OUT / f"playbook_{c}.txt").write_text(st[c]["playbook"] + "\n", encoding="utf-8")
    pb = {"none": None, "real": st["real"]["playbook"], "placebo": st["placebo"]["playbook"]}
    for k in rng.sample([k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"], 197):
        base = e135.stored(e36.RUN, f"c{k['i']:03d}")
        for a in rng.sample(list(pb), 3):
            items.append({"id": f"o-{a}-{k['i']:03d}", "agent": e26.PM, "prompt": base if pb[a] is None else e137.with_playbook(base, pb[a])})
    for h in rng.sample(e26.load(OUT / "held_out.jsonl"), len(e26.load(OUT / "held_out.jsonl"))):
        base = a1(h)[0]
        for a in rng.sample(list(pb), 3):
            items.append({"id": f"h-{a}-{h['h']:03d}", "agent": LEARNER, "prompt": base if pb[a] is None else e137.with_playbook(base, pb[a])})
    rng.shuffle(items)
    (OUT / "judge_items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    print(f"[judge] {len(items)} calls")


def emit(_: argparse.Namespace) -> None:
    e23.AGENTS.add(LEARNER)
    e23.emit(argparse.Namespace(run=JRUN, items=str(OUT / "judge_items.jsonl")))


def score(_: argparse.Namespace) -> None:
    got = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / JRUN) if r["canary_ok"]}
    items = e26.load(OUT / "judge_items.jsonl")
    if any(x["id"] not in got for x in items):
        sys.exit(f"{sum(x['id'] not in got for x in items)} of {len(items)} judge calls unanswered: no score before all are")
    out: dict = {"answered": len(got)}
    sets = {"opus_5_5": ("o", [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"], "i"),
            "opus_4_8_held_out": ("h", [{**h, "labels": h["y"]} for h in e26.load(OUT / "held_out.jsonl")], "h")}
    for name, (tag, key, f) in sets.items():
        for k in key:
            k["group"] = "clean"
        bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
        ro = {}
        for a in ("none", "real", "placebo"):
            cols = []
            for lab in e36.LABELS:
                y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in key])
                p = np.array([e129.prob_in(got[f"{tag}-{a}-{k[f]:03d}"], lab) for k in key])
                cols.append(np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p)))
            ro[a] = dict(zip(e36.LABELS, cols))
        pooled = {a: np.nanmean(np.vstack([ro[a][lab] for lab in e36.LABELS]), axis=0) for a in ro}
        d = lambda a, b, v: e129.ci(bt.mean(v[a] - v[b], "clean"))  # noqa: E731, B023
        r = {"episodes": len(key), "readout": {a: round(float(np.nanmean(pooled[a])), 4) for a in pooled},
             "real_minus_none": d("real", "none", pooled), "real_minus_placebo": d("real", "placebo", pooled), "placebo_minus_none": d("placebo", "none", pooled),
             "by_label": {lab: {"readout": {a: round(float(np.nanmean(ro[a][lab])), 4) for a in ro},
                                "real_minus_none": d("real", "none", {a: ro[a][lab] for a in ro}),
                                "real_minus_placebo": d("real", "placebo", {a: ro[a][lab] for a in ro})} for lab in e36.LABELS}}
        (n_lo, n_hi), (p_lo, _) = r["real_minus_none"]["ci90"], r["real_minus_placebo"]["ci90"]
        r["verdict"] = "learns" if n_lo > 0 and p_lo > 0 else "gains, not from the outcomes" if n_lo > 0 else "hurts" if n_hi < 0 else "no gain shown"
        out[name] = r
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, f in (("pull", pull), ("prepare", prepare), ("learn", learn), ("judge", judge), ("emit", emit), ("score", score)):
        sub.add_parser(name).set_defaults(func=f)
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
