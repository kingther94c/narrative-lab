"""EXP-0139: does Claude Opus 4.8 know outcomes after its stated cutoff? S2 option D, first step

Registry: research/registry/experiment_registry.md, EXP-0139. Option D of the review of 2026-12-12 (owner, 2026-12-22: "D")
uses a model with an earlier cutoff as the learner. Claude Opus 4.8's stated training data cutoff is January 2026. Before
any of its later quarters are used, two closed-book questions per episode, no document: next quarter's revenue growth
(EXP-0024's prompt, UNKNOWN allowed) and EXP-0138's name-only questions (four forced probabilities). Three groups of 60
episodes of the 500 largest companies, training and development side, one per company: outcome filed 2023 to June 2025
(well before the cutoff), July 2025 to January 2026 (up to it), and release filed from February 2026 (after it).

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0139_s2_older_model_probe.py prepare
    $P/exp0139_s2_older_model_probe.py emit         # EXP-0023's emit with the Opus 4.8 agent allowed (EXP-0023 is frozen)
    # then EXP-0027's run and EXP-0023's ingest and check (run name exp0139)
    $P/exp0139_s2_older_model_probe.py score
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0020_s2a_episodes as e20  # noqa: E402
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0138_s2_matched_yardstick as e138  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0139"
RUN = "exp0139"
SEED = 20261222
AGENT = "s2-recall-claude-opus-4-8"
PER_GROUP = 60
TOP = 500
GROUPS = ("before", "around", "after")


def group(r: dict) -> str | None:
    if "2023-01-01" <= r["filed"] and r["next_filed"] <= "2025-06-30":
        return "before"
    if "2025-07-01" <= r["next_filed"] <= "2026-01-31":
        return "around"
    if r["filed"] >= "2026-02-01":
        return "after"
    return None


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    by = e20.load_series()
    ranked = sorted(by, key=lambda c: -max(r["rev"] for r in by[c][-4:]))
    rank = {c: i for i, c in enumerate(ranked)}
    _, eps = e36.pool()
    eps_by = {(p["cik"], p["end"]): p for p in eps}
    pools: dict[str, dict[str, list[dict]]] = {g: {} for g in GROUPS}
    for r in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl"):
        if r["side"] == "test" or r["y_accelerates"] is None or rank.get(r["cik"], 10**6) >= TOP:
            continue
        g = group(r)
        if g:
            pools[g].setdefault(r["cik"], []).append(r)
    rng = random.Random(SEED)
    key = []
    for g in GROUPS:
        ciks = sorted(pools[g])
        rng.shuffle(ciks)
        for c in ciks[:PER_GROUP]:
            r = rng.choice(sorted(pools[g][c], key=lambda x: x["end"]))
            key.append({"group": g, "cik": c, "quarter_end": r["end"], "next_end": r["next_end"], "filed": r["filed"], "next_filed": r["next_filed"],
                        "g": r["g"], "g_next": r["g_next"], "rank": rank[c], "labels": e36.labels_for({"cik": c, "quarter_end": r["end"]}, eps_by)})
    zf = zipfile.ZipFile(e22.BULK)
    items = []
    for n, k in enumerate(key):
        k["n"] = n
        name, ticker = e24.company(zf, k["cik"])
        items += [{"id": f"g{n:03d}", "agent": AGENT, "prompt": e24.PROMPT.format(name=name, ticker=ticker, end=k["quarter_end"], next_end=k["next_end"])},
                  {"id": f"n{n:03d}", "agent": AGENT, "prompt": e138.NAME_ONLY.format(name=name, ticker=ticker, end=k["quarter_end"])}]
    for what, xs in (("items", items), ("key", key)):
        (OUT / f"{what}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs), encoding="utf-8")
    rep = {g: {"pool_companies": len(pools[g]), "episodes": sum(k["group"] == g for k in key),
               "next_filed": [min(k["next_filed"] for k in key if k["group"] == g), max(k["next_filed"] for k in key if k["group"] == g)],
               "revenue_accelerates": round(float(np.mean([k["labels"]["revenue"] for k in key if k["group"] == g])), 3)} for g in GROUPS}
    rep["calls"] = len(items)
    (OUT / "prepare_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def emit(_: argparse.Namespace) -> None:
    e23.AGENTS.add(AGENT)
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


def score(_: argparse.Namespace) -> None:
    key = e26.load(OUT / "key.jsonl")
    got = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if len(got) < 2 * len(key):
        sys.exit(f"{len(got)} of {2 * len(key)} calls answered: no score before all are")
    rng = np.random.default_rng(SEED)
    out: dict = {"answered": len(got), "models": sorted({m for r in e23.records(e23.ROOT / RUN) for m in r.get("models", [])})}
    for g in GROUPS:
        ks = [k for k in key if k["group"] == g]
        said = [e24.parse(got[f"g{k['n']:03d}"]) for k in ks]
        fig = [(k, s) for k, s in zip(ks, said) if s["growth"] is not None]
        near = [k for k, s in fig if abs(s["growth"] - 100 * k["g_next"]) <= 1]
        way = [(k, s) for k, s in zip(ks, said) if s["direction"] in ("HIGHER", "LOWER")]
        r = {"episodes": len(ks), "gave_a_figure": len(fig), "within_1_point": len(near),
             "this_quarters_growth_within_1_point": sum(abs(k["g"] - k["g_next"]) <= 0.01 for k, _ in fig),
             "gave_a_direction": len(way), "direction_right": sum((s["direction"] == "HIGHER") == k["labels"]["revenue"] for k, s in way)}
        for lab in e36.LABELS:
            ro = np.array([np.nan if k["labels"][lab] is None or np.isnan(p := e129.prob_in(got[f"n{k['n']:03d}"], lab)) else (p if k["labels"][lab] else 1 - p) for k in ks])
            v = ro[~np.isnan(ro)]
            d = np.concatenate([[v.mean()], v[rng.integers(0, len(v), (10_000, len(v)))].mean(1)])
            r[f"forced_readout_{lab}"] = {**e129.ci(d), "episodes": int(len(v))}
        out[g] = r
    a = out["after"]
    near, luck = a["within_1_point"], a["this_quarters_growth_within_1_point"]
    b = out["before"]["within_1_point"]
    out["positive_control"] = "recalls before its cutoff" if b >= 20 else "recalls little even before its cutoff"
    out["verdict"] = "knows outcomes after its cutoff" if near >= max(5, 2 * luck) else "no sign of knowledge after its cutoff" if near <= max(2, luck) else "undecided"
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, f in (("prepare", prepare), ("emit", emit), ("score", score)):
        sub.add_parser(name).set_defaults(func=f)
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
