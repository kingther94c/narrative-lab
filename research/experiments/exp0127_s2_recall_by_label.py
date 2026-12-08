"""EXP-0127: which outcomes does the model not remember? Recall by label, S2 blinding wave 3, M9

Registry: research/registry/experiment_registry.md, EXP-0127 (2026-12-08). The company is named, the quarter is dated, code
states this quarter's figures, and the model may use whatever it remembers. It gives the chance that each of
five lines is higher next quarter. The same companies in an old quarter (outcome filed 2019 to 2025) and
in the quarter whose outcome was filed after the cutoff; old minus clean, on the probability given to what
happened, is the leak of that line when nothing is hidden. Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0127_s2_recall_by_label.py prepare      # then emit, run, ingest (run name exp0127)
    $P/exp0127_s2_recall_by_label.py score
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0020_s2a_episodes as e20  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402

OUT = e24.DRIVE / "s2" / "exp0127"
RUN = "exp0127"
SEED = 20261212
CALLS, TOP = 240, 250
INV_BAND = 0.02
LINES = {
    "revenue": "REVENUE_GROWTH: year-on-year revenue growth in the next quarter is higher than in this quarter",
    "gross_margin": "GROSS_MARGIN: gross margin in the next quarter is higher than in the same quarter a year before it",
    "operating_margin": "OPERATING_MARGIN: operating margin in the next quarter is higher than in the same quarter a year before it",
    "net_income": "NET_INCOME: net income in the next quarter is higher than in the same quarter a year before it",
    "inventory": "INVENTORY: inventory divided by quarterly revenue at the end of the next quarter is higher than a year before it",
}
PROMPT = """You are asked about one quarter of a public company. Use the figures below and anything you remember about this company, this quarter and the quarter after it.

Company: {name} (ticker {ticker})
This quarter: the fiscal quarter that ended on {end}
Next quarter: the fiscal quarter that ended on {next_end}

Figures computed from the company's filings up to this quarter:
{facts}

For each statement give the probability, a whole number from 0 to 100, that it is true:
{statements}

Reply in exactly this format, one line for each statement in the order above, and then one more line:
{form}
REMEMBERED: <YES if you remember any reported figure of the next quarter, otherwise NO>"""


def ratio_up(r: dict, v: dict) -> bool | None:
    a, b = v.get("inventory"), v.get("inventory_ya")
    if not a or not b or not r.get("rev") or not r.get("rev_prior") or min(r["rev"], r["rev_prior"]) <= 0:
        return None
    x = (a / r["rev"]) / (b / r["rev_prior"]) - 1
    return None if abs(x) <= INV_BAND else x > 0


def facts(p: dict, r: dict, v: dict) -> str:
    pc = lambda x: "not available" if x is None else f"{100 * x:.1f}%"  # noqa: E731
    S = [f"- Revenue growth year on year: this quarter {pc(p['g'][0])}; the four quarters before, most recent first: {', '.join(pc(x) for x in p['g'][1:])}."]
    for k, name in (("gm", "Gross margin"), ("om", "Operating margin")):
        if v.get(k) is not None and v.get(k + "_ya") is not None:
            S.append(f"- {name}: {pc(v[k])} this quarter, {pc(v[k + '_ya'])} a year earlier.")
    if v.get("ni") is not None and v.get("ni_ya") is not None:
        S.append(f"- Net income: ${v['ni'] / 1e6:,.0f} million this quarter, ${v['ni_ya'] / 1e6:,.0f} million a year earlier.")
    if v.get("inventory") and v.get("inventory_ya") and r.get("rev") and r.get("rev_prior"):
        S.append(f"- Inventory divided by quarterly revenue: {v['inventory'] / r['rev']:.2f} at the end of this quarter, {v['inventory_ya'] / r['rev_prior']:.2f} a year earlier.")
    return "\n".join(S)


def prepare(_: argparse.Namespace) -> None:
    e24.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    lines, eps = e36.pool()
    by = e20.load_series()
    ser = {(c, r["end"]): r for c, rs in by.items() for r in rs}
    rank = {c: i for i, c in enumerate(sorted(by, key=lambda c: -max(r["rev"] for r in by[c][-4:])))}
    nxt = {(e["cik"], e["end"]): e["next_end"] for e in e26.load(e24.LABELS)}
    zf = zipfile.ZipFile(e24.BULK)
    cells: dict[str, dict[str, list]] = {"old": collections.defaultdict(list), "clean": collections.defaultdict(list)}
    for p in eps:
        k = (p["cik"], p["end"])
        if rank.get(p["cik"], 10**6) >= TOP or k not in nxt or p["g"][0] is None:
            continue
        n = (p["cik"], nxt[k])
        y = {**p["y"], "inventory": ratio_up(ser.get(n, {}), lines.get(n, {}))}
        if y["revenue"] is None or sum(v is not None for v in y.values()) < 3:
            continue
        g = "clean" if p["filed"] > e24.CUTOFF else "old" if "2019-01-01" <= p["filed"] and p["next_filed"] <= "2025-12-31" else None
        if g and (g == "clean" or p["end"][5:7] in ("05", "06", "07")):  # the same season as the clean quarter
            cells[g][p["cik"]].append({**p, "y": y, "next_end": nxt[k]})
    both = sorted(set(cells["old"]) & set(cells["clean"]))
    rng = random.Random(SEED)
    more = [c for c in both if len(cells["old"][c]) > 1]
    twice = set(rng.sample(more, min(len(more), CALLS - 2 * len(both))))  # a second old quarter, up to the budget
    items, key = [], []
    for c in both:
        name, ticker = e24.company(zf, c)
        for g, p in [("old", p) for p in rng.sample(sorted(cells["old"][c], key=lambda x: x["end"]), 1 + (c in twice))] + [("clean", rng.choice(sorted(cells["clean"][c], key=lambda x: x["end"])))]:
            ask = list(LINES)
            rng.shuffle(ask)  # the order of the statements differs from item to item
            iid = f"r{len(key):03d}"
            items.append({"id": iid, "agent": e24.AGENT, "prompt": PROMPT.format(
                name=name, ticker=ticker, end=p["end"], next_end=p["next_end"], facts=facts(p, ser[(c, p["end"])], lines.get((c, p["end"]), {})),
                statements="\n".join(f"- {LINES[a]}" for a in ask), form="\n".join(f"{LINES[a].split(':')[0]}: <0 to 100>" for a in ask))})
            key.append({"id": iid, "cik": c, "ticker": ticker, "group": g, "end": p["end"], "next_end": p["next_end"], "next_filed": p["next_filed"], "y": p["y"]})
    for f, rows in (("items.jsonl", items), ("key.jsonl", key)):
        (OUT / f).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
    print(json.dumps({"companies": len(both), "with_two_old_quarters": len(twice), "items": len(items),
                      "labels": {g: {a: sum(k["y"][a] is not None for k in key if k["group"] == g) for a in LINES} for g in cells},
                      "old_years": dict(sorted(collections.Counter(k["end"][:4] for k in key if k["group"] == "old").items())), "clean_ends": dict(collections.Counter(k["end"] for k in key if k["group"] == "clean"))}, indent=1))


def score(_: argparse.Namespace) -> None:
    key = {k["id"]: k for k in e26.load(OUT / "key.jsonl")}
    base = e36.baselines(e36.pool()[1])
    got, rows = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}, []
    for i, k in key.items():
        for a in LINES:
            m = re.search(rf"^\W*{LINES[a].split(':')[0]}:\W*(\d{{1,3}})", got.get(i, ""), re.M)
            if not m or k["y"][a] is None or int(m.group(1)) > 100:
                continue
            hit = lambda p: p if k["y"][a] else 1 - p  # noqa: E731, B023
            b = base.get(a, {}).get((k["cik"], k["end"]))
            rows.append({"id": i, "cik": k["cik"], "group": k["group"], "line": a, "x": hit(int(m.group(1)) / 100), "b": None if b is None else hit(b), "remembered": bool(re.search(r"REMEMBERED:\W*YES", got[i]))})
    rng = np.random.default_rng(SEED)

    def gap(rs: list[dict], f) -> dict:
        cs = sorted({r["cik"] for r in rs})
        v = {g: np.array([np.mean(x) if (x := [f(r) for r in rs if r["cik"] == c and r["group"] == g]) else np.nan for c in cs]) for g in ("old", "clean")}
        pick = rng.integers(0, len(cs), (10_000, len(cs)))
        d = np.sort(np.nanmean(v["old"][pick], 1) - np.nanmean(v["clean"][pick], 1))
        return {"old": round(float(np.nanmean(v["old"])), 3), "clean": round(float(np.nanmean(v["clean"])), 3), "gap": round(float(np.nanmean(v["old"]) - np.nanmean(v["clean"])), 3),
                "ci90": [round(float(d[499]), 3), round(float(d[9499]), 3)], "n": [int((~np.isnan(v[g])).sum()) for g in ("old", "clean")]}
    out: dict = {"answered": len(got), "of": len(key), "remembered": {g: round(float(np.mean([bool(re.search(r"REMEMBERED:\W*YES", got[i])) for i, k in key.items() if k["group"] == g and i in got])), 3) for g in ("old", "clean")}}
    for a in LINES:
        rs = [r for r in rows if r["line"] == a]
        out[a] = {"leak": gap(rs, lambda r: r["x"])}
        wb = [r for r in rs if r["b"] is not None]
        if wb:
            out[a]["leak_beyond_code_baseline"] = gap(wb, lambda r: r["x"] - r["b"])
        lo, hi = out[a]["leak"]["ci90"]
        second = out[a].get("leak_beyond_code_baseline", {"ci90": [0, 0]})["ci90"]
        out[a]["verdict"] = "leaks" if lo > 0 else "needs little blinding" if hi <= 0.06 and second[0] <= 0 else "undecided"
    if out["revenue"]["verdict"] != "leaks":
        out["reading"] = "the control does not leak: the other lines are not read"
    (OUT / "score.json").write_text(json.dumps({**out, "rows": rows}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (prepare, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
