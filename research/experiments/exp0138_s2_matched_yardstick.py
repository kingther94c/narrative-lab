"""EXP-0138: the leak measured on old and clean episodes of the same companies. S2, after the review of 2026-12-12

Registry: research/registry/experiment_registry.md, EXP-0138. Every earlier leak compared 60 old episodes of the 250
largest companies with clean episodes of the 500 largest, two samples that differ in size and base rates (review §1.1).
Here the old episodes come from the same companies as EXP-0036's clean ones, drawn as the clean ones were (no dead band,
no balancing), up to two per company. Arms: the open text (EXP-0036's A1 prompt) and the brief (EXP-0036's B), two
samples each, run in company blocks so that a company's old and clean calls are close in time; and a closed-book,
name-only probability for every episode as the dose of memory. Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0138_s2_matched_yardstick.py prepare     # reader and name-only calls: emit, run, ingest (run exp0138a)
    $P/exp0138_s2_matched_yardstick.py build       # A1 and B prompts; checks the rebuilt clean prompts against EXP-0036's
    #                                                then emit, run, ingest (run exp0138b)
    $P/exp0138_s2_matched_yardstick.py score
"""

from __future__ import annotations

import argparse
import collections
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
import exp0135_s2_brief_ladder as e135  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0138"
RUN_A, RUN_B = "exp0138a", "exp0138b"
SEED = 20261221
CUTOFF = "2026-06-30"
OLD_PER_COMPANY = 2
SAMPLES = 2
ARMS = ("c", "b")  # open text (EXP-0036's A1) and the brief (EXP-0036's B)
NAME_ONLY = """You are an analyst working for a portfolio manager. No document is attached.

Company: {name} (ticker {ticker})
Quarter: the fiscal quarter that ended on {end}

""" + e36.QUESTIONS.format(this="named above")


def candidates(clean_ciks: set[str]) -> dict[str, list[dict]]:
    """Old episodes of these companies on the drive, filtered as EXP-0036 filtered its clean ones, with the outcome
    filed before the cutoff."""
    lab = {(e["cik"], e["end"]): e for e in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    out: dict[str, list[dict]] = collections.defaultdict(list)
    for r in e26.load(e22.LIST):
        if r["cik"] not in clean_ciks or r["post_cutoff"]:
            continue
        e = lab.get((r["cik"], r["quarter_end"]))
        if not e or e["y_accelerates"] is None or e["next_filed"] > CUTOFF or e22.text_path(r) is None:
            continue
        t = e22.text_path(r).read_text(encoding="utf-8")
        if len(t) > e26.MAX_CHARS or not e26.EARNINGS.search(t):
            continue
        out[r["cik"]].append({"cik": r["cik"], "accession": r["accession"], "filing_date": r["filing_date"], "quarter_end": r["quarter_end"]})
    return out


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    k36 = e26.load(e36.OUT / "key.jsonl")
    clean = [k for k in k36 if k["group"] == "clean"]
    old36 = {k["accession"]: k for k in k36 if k["group"] == "old"}
    cand = candidates({k["cik"] for k in clean})
    rng = random.Random(SEED)
    _, eps = e36.pool()
    eps_by = {(p["cik"], p["end"]): p for p in eps}
    key: list[dict] = []
    for cik in sorted(cand):
        xs = sorted(cand[cik], key=lambda r: r["accession"])
        rng.shuffle(xs)
        for r in sorted(xs[:OLD_PER_COMPANY], key=lambda r: r["accession"]):
            same = old36.get(r["accession"])
            key.append({**r, "group": "old", "e36": same["i"] if same else None})
        for k in clean:
            if k["cik"] == cik:
                key.append({"cik": cik, "accession": k["accession"], "filing_date": k["filing_date"], "quarter_end": k["quarter_end"], "group": "clean", "e36": k["i"]})
    rank = {k["cik"]: k["rank"] for k in clean}
    for n, k in enumerate(key):
        k["n"], k["rank"] = n, rank[k["cik"]]
        k["labels"] = e36.labels_for(k, eps_by)
        assert k["labels"]["revenue"] is not None, k
    zf = zipfile.ZipFile(e22.BULK)
    items = []
    for k in key:
        if k["e36"] is None:  # a reader reply for EXP-0036's episodes exists already
            items.append({"id": f"r{k['n']:03d}", "agent": e26.PM, "prompt": e36.R_PROMPT + e36.release_text(k)})
        name, ticker = e24.company(zf, k["cik"])
        items.append({"id": f"n{k['n']:03d}", "agent": e26.RECALL, "prompt": NAME_ONLY.format(name=name, ticker=ticker, end=k["quarter_end"])})
    for what, xs in (("items_a", items), ("key", key)):
        (OUT / f"{what}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs), encoding="utf-8")
    g = collections.Counter(k["group"] for k in key)
    rep = {"companies": len({k["cik"] for k in key}), "episodes": dict(g), "old_reused_from_exp0036": sum(k["group"] == "old" and k["e36"] is not None for k in key),
           "old_filing_years": dict(sorted(collections.Counter(k["filing_date"][:4] for k in key if k["group"] == "old").items())),
           "median_rank": int(np.median([k["rank"] for k in key])),
           "revenue_accelerates": {gr: round(float(np.mean([k["labels"]["revenue"] for k in key if k["group"] == gr])), 3) for gr in g},
           "calls_run_a": len(items), "calls_run_b_at_most": len(key) * len(ARMS) * SAMPLES}
    (OUT / "prepare_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def got(run: str) -> dict[str, str]:
    return {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / run) if r["canary_ok"]}


def one(k: dict, reply: str, series: dict, lines: dict, eps: list[dict]) -> dict:
    """EXP-0036's build for one episode, unchanged."""
    rel = e36.release_text(k)
    j = e36.e31.as_json(reply)
    form, log = None, collections.Counter()
    if j is not None:
        v, log = e36.e31.verify(j, rel)
        b = e36.e32.bases(series.get(k["cik"], []), k["quarter_end"])
        for tag, f in (("next_quarter", "next_quarter_revenue_guidance_amount"), ("full_year", "full_year_revenue_guidance_amount")):
            if v[f"{tag}_guidance_growth_low"] is not None or v[f"{tag}_guidance_growth_high"] is not None:
                v[f"{tag}_guidance_source"] = "stated"
                continue
            lo, hi = e36.e32.amount(j, f, rel, log)
            glo, ghi = e36.e32.implied(lo, hi, b[tag], log, tag)
            if glo is not None:
                v[f"{tag}_guidance_growth_low"], v[f"{tag}_guidance_growth_high"] = glo, ghi
                v[f"{tag}_guidance_source"] = "implied"
        v.update(e36.verify_extra(j, rel, log))
        form = v
    ftext, _ = e36.facts(k, series.get(k["cik"], []), lines, eps, form, rel)
    return {"c": e36.pm_prompt("a1", rel, ftext, None), "b": e36.pm_prompt("b", None, ftext, e36.render_b(form)) if form else None}


def build(_: argparse.Namespace) -> None:
    e23.need_drive()
    key = e26.load(OUT / "key.jsonl")
    a, then = got(RUN_A), got(e36.RUN)
    need = [f"r{k['n']:03d}" for k in key if k["e36"] is None] + [f"n{k['n']:03d}" for k in key]
    if any(x not in a for x in need):
        sys.exit(f"{sum(x not in a for x in need)} of {len(need)} calls of {RUN_A} unanswered: no build before all are")
    lines, eps = e36.pool()
    series = e22.load_series()
    prompts, check = {}, collections.Counter()
    for k in key:
        if k["e36"] is not None:
            i = k["e36"]
            prompts[k["n"]] = {arm: e135.stored(e36.RUN, f"{arm}{i:03d}") if (e23.ROOT / e36.RUN / "outbox" / f"{arm}{i:03d}.json").exists() else None for arm in ARMS}
            if check["rebuilt"] < 12:  # the pipeline, rebuilt from EXP-0036's reader reply, must give EXP-0036's prompts
                re_ = one(k, then[f"r{i:03d}"], series, lines, eps)
                check["rebuilt"] += 1
                check["same"] += all(re_[arm] == prompts[k["n"]][arm] for arm in ARMS)
        else:
            prompts[k["n"]] = one(k, a[f"r{k['n']:03d}"], series, lines, eps)
    if check["same"] != check["rebuilt"]:
        sys.exit(f"rebuilt prompts differ from EXP-0036's in {check['rebuilt'] - check['same']} of {check['rebuilt']} episodes: stop")
    rng = random.Random(SEED + 1)
    order = sorted({k["cik"] for k in key})
    rng.shuffle(order)
    blk = {c: b for b, c in enumerate(order)}
    items = []
    for k in sorted(key, key=lambda k: (blk[k["cik"]], k["n"])):
        for arm in ARMS:
            p = prompts[k["n"]][arm]
            if p is None:
                continue
            for s in range(SAMPLES):
                items.append({"id": f"q{blk[k['cik']]:03d}-{arm}{k['n']:03d}-{s}", "agent": e26.PM, "prompt": p})
    (OUT / "items_b.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    rep = {"calls_run_b": len(items), "no_brief": [k["n"] for k in key if prompts[k["n"]]["b"] is None], "pipeline_check": dict(check), "blocks": len(order)}
    (OUT / "build_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def boot_ci(per_company: np.ndarray, rng: np.random.Generator, draws: int = 10_000) -> dict:
    """Mean over companies and its 90% interval, companies resampled; NaN companies left out."""
    v = per_company[~np.isnan(per_company)]
    idx = rng.integers(0, len(v), size=(draws, len(v)))
    d = np.concatenate([[v.mean()], v[idx].mean(1)])
    return {**e129.ci(d), "companies": int(len(v))}


def dose_ci(key: list[dict], ro: dict, arm: str, rng: np.random.Generator, draws: int = 2_000) -> dict:
    """Slope of the arm's readout on the name-only readout, old minus clean, companies resampled."""
    v = {n: ro["c"][n] - ro["b"][n] for n in ro["c"]} if arm == "c-b" else ro[arm]
    ciks = sorted({k["cik"] for k in key})
    rows = {c: [(k["group"], ro["name"][k["n"]], v[k["n"]]) for k in key if k["cik"] == c and not np.isnan(ro["name"][k["n"]]) and not np.isnan(v[k["n"]])] for c in ciks}

    def slope(cs) -> float:
        res = []
        for g in ("old", "clean"):
            xy = np.array([(x, y) for c in cs for gg, x, y in rows[c] if gg == g])
            if len(xy) < 10 or np.ptp(xy[:, 0]) == 0:
                return np.nan
            res.append(np.polyfit(xy[:, 0], xy[:, 1], 1)[0])
        return res[0] - res[1]
    d = np.array([slope(ciks)] + [slope([ciks[i] for i in rng.integers(0, len(ciks), len(ciks))]) for _ in range(draws)])
    return e129.ci(d)


def verdict(c: dict) -> str:
    lo, hi = c["ci90"]
    return "leaks" if lo > 0 else "no leak found" if lo <= 0 <= hi and hi <= 0.06 else "undecided"


def score(_: argparse.Namespace) -> None:
    key = e26.load(OUT / "key.jsonl")
    a, b = got(RUN_A), got(RUN_B)
    items = e26.load(OUT / "items_b.jsonl")
    if any(it["id"] not in b for it in items):
        sys.exit(f"{sum(it['id'] not in b for it in items)} of {len(items)} calls of {RUN_B} unanswered: no score before all are")
    rng = np.random.default_rng(SEED)
    samples: dict = collections.defaultdict(list)
    for it in items:
        arm, n = it["id"].split("-")[1][0], int(it["id"].split("-")[1][1:])
        samples[(arm, n)].append(b[it["id"]])
    ciks = sorted({k["cik"] for k in key})
    out: dict = {"answered": len(b)}
    for lab in e36.LABELS:
        y = {k["n"]: k["labels"][lab] for k in key}
        on = lambda p, n: np.nan if y[n] is None or np.isnan(p) else (p if y[n] else 1 - p)  # noqa: E731, B023
        ro, sd = {}, {}
        for arm in ARMS:
            ro[arm] = {}
            ds = []
            for k in key:
                ps = [on(e129.prob_in(t, lab), k["n"]) for t in samples.get((arm, k["n"]), [])]
                ps = [p for p in ps if not np.isnan(p)]
                ro[arm][k["n"]] = float(np.mean(ps)) if ps else np.nan
                if len(ps) == 2:
                    ds.append(abs(ps[0] - ps[1]))
            sd[arm] = round(float(np.mean(ds)), 3) if ds else None
        ro["name"] = {k["n"]: on(e129.prob_in(a[f"n{k['n']:03d}"], lab), k["n"]) for k in key}

        def per_company(v: dict, f=lambda o, c: o - c) -> np.ndarray:
            res = []
            for c in ciks:
                o = [v[k["n"]] for k in key if k["cik"] == c and k["group"] == "old" and not np.isnan(v[k["n"]])]
                cl = [v[k["n"]] for k in key if k["cik"] == c and k["group"] == "clean" and not np.isnan(v[k["n"]])]
                res.append(f(np.mean(o), np.mean(cl)) if o and cl else np.nan)
            return np.array(res)

        r: dict = {"episodes_with_label": {g: sum(k["group"] == g and y[k["n"]] is not None for k in key) for g in ("old", "clean")},
                   "readout": {arm: {g: round(float(np.nanmean([ro[arm][k["n"]] for k in key if k["group"] == g])), 3) for g in ("old", "clean")} for arm in (*ARMS, "name")},
                   "between_sample_abs_diff": sd}
        for arm in (*ARMS, "name"):
            r[f"leak_{arm}"] = boot_ci(per_company(ro[arm]), rng)
        r["leak_c_minus_b"] = boot_ci(per_company({n: ro["c"][n] - ro["b"][n] for n in ro["c"]}), rng)
        r["verdict_open_text"] = verdict(r["leak_c"])
        r["verdict_brief"] = verdict(r["leak_b"])
        # dose: does the open text's readout rise with what the model knows from the name alone, more on old episodes than on clean ones?
        r["dose"] = {f"slope_{arm}_on_name_old_minus_clean": dose_ci(key, ro, arm, rng) for arm in (*ARMS, "c-b")}
        out[lab] = r
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, f in (("prepare", prepare), ("build", build), ("score", score)):
        sub.add_parser(name).set_defaults(func=f)
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
