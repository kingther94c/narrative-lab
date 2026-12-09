"""EXP-0137: does replay on raw old releases teach a playbook that helps on clean episodes? (S2 strategy F, earnings-side labels)

Registry: research/registry/experiment_registry.md, EXP-0137. Two learning chains over the same 40 old releases in filing
order, raw text: forecast with the current playbook, then see what happened and revise the playbook. The real chain sees
the true directions; the placebo chain sees the directions of another episode of the curriculum. Then EXP-0036's 197 clean
episodes, each in three arms: no playbook (EXP-0036's A0 prompt, word for word), the real playbook, the placebo playbook.
Gross margin, operating margin and net income are the labels judged; revenue is reported only. Claude Opus 5.5 throughout.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0137_s2_replay_playbook.py prepare   # curriculum and order, no model
    $P/exp0137_s2_replay_playbook.py learn     # both chains, step by step (run name exp0137); resumable
    $P/exp0137_s2_replay_playbook.py judge     # the 591 clean calls' items; then emit, run, ingest (run name exp0137j)
    $P/exp0137_s2_replay_playbook.py score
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
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0135_s2_brief_ladder as e135  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0137"
RUN, JRUN = "exp0137", "exp0137j"
SEED = 20261222
N = 40
TOP = 500
JUDGED = ("gross_margin", "operating_margin", "net_income")
HERE = Path(__file__).resolve().parent
ANCHOR = "\n\nThe earnings release:\n\n"
WORDS = 400
NAMES = {"revenue": "revenue growth against this quarter's growth", "gross_margin": "gross margin against a year earlier",
         "operating_margin": "operating margin against a year earlier", "net_income": "net income against a year earlier"}

REFLECT = """You keep a playbook of general lessons for one task: reading a company's quarterly earnings release and judging whether, next quarter, its gross margin, operating margin and net income will be higher than in the same quarter a year earlier, and whether its year-on-year revenue growth will be higher than this quarter's.

Below are the current playbook, an earnings release, the forecast that was made from that release with the current playbook, and what then happened. Revise the playbook: keep lessons that held, change or drop lessons that failed, and add a lesson only if this case teaches something likely to hold for other companies. One case is weak evidence; do not rewrite the playbook around it.

Rules for the playbook: at most {words} words; general lessons only; no names of companies, products or people, and no dates.

Reply in exactly this format:
CHANGES: <at most two sentences>
PLAYBOOK:
<the full revised playbook>

The current playbook:
{playbook}

The forecast made from the release:
{forecast}

What happened next quarter:
{outcome}

The earnings release:

{release}"""


def with_playbook(prompt: str, playbook: str) -> str:
    assert prompt.count(ANCHOR) == 1
    return prompt.replace(ANCHOR, "\n\nA playbook of lessons drawn from earlier cases (use what fits this case):\n\n" + playbook.strip() + ANCHOR)


def prepare(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    judge = e26.load(e36.OUT / "key.jsonl")
    shut = {k["cik"] for k in judge}
    eps_by = {(p["cik"], p["end"]): p for p in e36.pool()[1]}
    by = e36.e20.load_series()
    ranked = sorted(by, key=lambda c: -max(r["rev"] for r in by[c][-4:]))
    rank = {c: i for i, c in enumerate(ranked)}
    pool = []
    for r in e26.load(e23.DRIVE / "s2" / "exp0021" / "draw.jsonl"):
        p = eps_by.get((r["cik"], r["quarter_end"]))
        if r["cik"] in shut or rank.get(r["cik"], 10**6) >= TOP or p is None or p["next_filed"] > e36.CUTOFF:
            continue
        if sum(p["y"][lab] is not None for lab in JUDGED) < 2 or p["y"]["revenue"] is None or e22.text_path(r) is None:
            continue
        t = e22.text_path(r).read_text(encoding="utf-8")
        if len(t) > e26.MAX_CHARS or not e26.EARNINGS.search(t):
            continue
        pool.append({"cik": r["cik"], "accession": r["accession"], "filing_date": r["filing_date"], "quarter_end": r["quarter_end"], "y": p["y"]})
    rng = random.Random(SEED)
    one = {}
    for p in rng.sample(pool, len(pool)):  # one episode per company
        one.setdefault(p["cik"], p)
    cur = sorted(rng.sample(sorted(one.values(), key=lambda p: p["accession"]), N), key=lambda p: p["filing_date"])
    perm = list(range(N))
    while any(i == j for i, j in enumerate(perm)):
        rng.shuffle(perm)
    for i, p in enumerate(cur):
        p["n"], p["placebo_y"] = i, cur[perm[i]]["y"]
    (OUT / "curriculum.jsonl").write_text("".join(json.dumps(p) + "\n" for p in cur), encoding="utf-8")
    rep = {"pool": len(pool), "companies": len(one), "curriculum": N, "years": sorted({p["filing_date"][:4] for p in cur}),
           "share_higher": {lab: round(float(np.mean([p["y"][lab] for p in cur if p["y"][lab] is not None])), 2) for lab in NAMES}}
    (OUT / "prepare.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep))


def outcome(y: dict) -> str:
    return "\n".join(f"- {NAMES[lab]}: " + ("not defined" if y[lab] is None else "higher" if y[lab] else "not higher") for lab in NAMES)


def dispatch(run: str, items: list[dict], tag: str) -> dict[str, str]:
    f = OUT / f"items_{tag}.jsonl"
    f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    py = [sys.executable, "-u"]
    for cmd in (["exp0023_s2a_dispatch.py", "emit", "--run", run, "--items", str(f)], ["exp0027_s2a_cli_dispatch_v2.py", "run", "--run", run],
                ["exp0023_s2a_dispatch.py", "ingest", "--run", run]):
        subprocess.run(py + [str(HERE / cmd[0])] + cmd[1:], check=True, stdout=subprocess.DEVNULL)
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / run) if r["canary_ok"]}
    if any(x["id"] not in got for x in items):
        sys.exit(f"unanswered at {tag}: run learn again after the limit resets")
    return got


PB = re.compile(r"PLAYBOOK:\s*(.+)", re.S)


def learn(_: argparse.Namespace) -> None:
    cur = e26.load(OUT / "curriculum.jsonl")
    state_path = OUT / "chains.json"
    st = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {c: {"playbook": "(empty: no lessons yet)", "steps": []} for c in ("real", "placebo")}
    for p in cur:
        n = p["n"]
        if all(len(st[c]["steps"]) > n for c in st):
            continue
        rel = e36.release_text(p)
        a0 = e36.pm_prompt("a0", rel, None, None)
        items = [{"id": f"{c[0]}{n:02d}-f", "agent": e26.PM, "prompt": a0 if n == 0 else with_playbook(a0, st[c]["playbook"])} for c in st]
        got = dispatch(RUN, items, f"{n:02d}f")
        items = []
        for c in st:
            fc = got[f"{c[0]}{n:02d}-f"]
            y = p["y"] if c == "real" else p["placebo_y"]
            items.append({"id": f"{c[0]}{n:02d}-r", "agent": e26.PM, "prompt": REFLECT.format(words=WORDS, playbook=st[c]["playbook"], forecast=fc.strip(), outcome=outcome(y), release=rel)})
        got = dispatch(RUN, items, f"{n:02d}r")
        for c in st:
            fc, rr = got[f"{c[0]}{n:02d}-f"], got[f"{c[0]}{n:02d}-r"]
            m = PB.search(rr)
            if m and m.group(1).strip():
                st[c]["playbook"] = m.group(1).strip()
            st[c]["steps"].append({"n": n, "forecast": {lab: e129.prob_in(fc, lab) for lab in NAMES}, "playbook_words": len(st[c]["playbook"].split()), "parsed": bool(m)})
        state_path.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[learn] step {n}: words " + ", ".join(f"{c} {st[c]['steps'][-1]['playbook_words']}" for c in st), flush=True)


def judge(_: argparse.Namespace) -> None:
    st = json.loads((OUT / "chains.json").read_text(encoding="utf-8"))
    assert all(len(st[c]["steps"]) == N for c in st), "the chains are not finished"
    key = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    rng = random.Random(SEED + 1)
    items = []
    for n, k in enumerate(rng.sample(key, len(key))):
        a0 = e135.stored(e36.RUN, f"a{k['i']:03d}")
        prompts = {"none": a0, "real": with_playbook(a0, st["real"]["playbook"]), "placebo": with_playbook(a0, st["placebo"]["playbook"])}
        for a in rng.sample(list(prompts), 3):
            items.append({"id": f"j{n:03d}-{a}-{k['i']:03d}", "agent": e26.PM, "prompt": prompts[a]})
    (OUT / "judge_items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    for c in st:
        (OUT / f"playbook_{c}.txt").write_text(st[c]["playbook"] + "\n", encoding="utf-8")
    print(f"[judge] {len(key)} clean episodes, {len(items)} calls, {sum(len(x['prompt']) for x in items) / 3.37 / 1e6:.1f} million tokens of prompt")


def score(_: argparse.Namespace) -> None:
    key = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    got = {r["id"].split("-", 1)[1]: r["reply"] for r in e23.records(e23.ROOT / JRUN) if r["canary_ok"]}
    if len(got) < 3 * len(key):
        sys.exit(f"{len(got)} of {3 * len(key)} calls answered: no score before all are")
    for k in key:
        k["group"] = "clean"
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    ro = {}
    for a in ("none", "real", "placebo"):
        cols = []
        for lab in e36.LABELS:
            y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in key])
            p = np.array([e129.prob_in(got[f"{a}-{k['i']:03d}"], lab) for k in key])
            cols.append(np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p)))
        ro[a] = dict(zip(e36.LABELS, cols))
    pooled = {a: np.nanmean(np.vstack([ro[a][lab] for lab in JUDGED]), axis=0) for a in ro}
    d = lambda a, b, v: e129.ci(bt.mean(v[a] - v[b], "clean"))  # noqa: E731
    out: dict = {"episodes": len(key), "readout": {a: round(float(np.nanmean(pooled[a])), 4) for a in pooled},
                 "real_minus_none": d("real", "none", pooled), "real_minus_placebo": d("real", "placebo", pooled), "placebo_minus_none": d("placebo", "none", pooled),
                 "by_label": {lab: {"readout": {a: round(float(np.nanmean(ro[a][lab])), 4) for a in ro},
                                    "real_minus_none": d("real", "none", {a: ro[a][lab] for a in ro}),
                                    "real_minus_placebo": d("real", "placebo", {a: ro[a][lab] for a in ro})} for lab in e36.LABELS}}
    (n_lo, n_hi), (p_lo, _) = out["real_minus_none"]["ci90"], out["real_minus_placebo"]["ci90"]
    out["verdict"] = ("learns" if n_lo > 0 and p_lo > 0 else "gains, not from the outcomes" if n_lo > 0 else "hurts" if n_hi < 0 else "no gain shown")
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (prepare, learn, judge, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
