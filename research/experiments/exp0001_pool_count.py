"""EXP-0001, design counts: which target can WP5's sealed forecasts have? (No model, no network.)

The roadmap's primary target is "the direction of next quarter's guidance". The releases of October
and November 2026 mostly report a third fiscal quarter, so the next release closes the fiscal year,
and codebook v1 (§5, rule 2) says guidance for a new year is not a revision. This script counts how
often that is so, and sizes a target that code can resolve: where revenue lands against the revenue
range the company itself gave (below, inside, above).

  history    training companies, releases filed 2019 to 2026-06-30 (EXP-0052): parse the revenue
             range, take the first-filed outcome from EXP-0020's series, print base rates by period
             kind and year. Pre-cutoff outcomes, training companies only.
  show       parsed sentences of training companies' pre-cutoff releases, for a hand check
  pool       every company whose last release was filed 2026-10-01 to 2026-11-10: counts only, by
             split side. Test companies' text is read by this program and never printed.

The parser takes a dollar range ("$410 million to $420 million") from a forward-looking sentence or
outlook line whose nearest metric before the range is total revenue or net sales, with a stated
period (the full fiscal year, or a quarter). A range is kept only if it lies within 0.6 to 1.7 times
the same period's revenue a year earlier as first filed, which rejects segment and product lines.

    conda run --no-capture-output -n nlab python research/experiments/exp0001_pool_count.py history
    conda run --no-capture-output -n nlab python research/experiments/exp0001_pool_count.py show --n 40
    conda run --no-capture-output -n nlab python research/experiments/exp0001_pool_count.py pool
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import random
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import exp0003_guidance_pairs as e3  # noqa: E402  (frozen; paragraphs, sentence rules, flags)
import exp0020_s2a_episodes as e20  # noqa: E402  (frozen; first-filed quarterly series)

ROOT = e3.e2.ROOT
OUT = ROOT.parent / "wp5" / "exp0001"
TRAIN_TEXTS = ROOT / "releases_train"
TRAIN_TARGETS = ROOT.parent / "s1" / "exp0052" / "targets.json"
SPLIT = ROOT.parent / "splits" / "split_v1_exp0003_companies.jsonl"
FIRST, LAST = "2026-10-01", "2026-11-10"
SANE = (0.6, 1.7)
SEED = 20261207

NUMBER = r"\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|mm|m|b|bn)?"
RANGE = re.compile(NUMBER + r"\s*(?:to|-|–|—|and)\s*" + NUMBER + r"(?![\d%])", re.I)
METRICS = re.compile(
    r"\b(?P<rev>(?:total |net |consolidated |company )*(?:revenues?|net sales|sales))\b|"
    r"\b(?P<other>ebitda|income|earnings|eps|profit|margin|expenses?|expenditures?|capex|cash flow|ffo|affo|"
    r"bookings|billings|backlog|arr|loss|tax|depreciation|interest|costs?|synerg\w+|shares?)\b", re.I)
PARTIAL = re.compile(r"\b(segment|subscription|product|services?|license|royalty|recurring|collaboration|rental|organic|"
                     r"same[- ]store|comparable|subsidiary|division|acquisition|acquired|contribut\w+|impact|headwind|"
                     r"tailwind|synerg\w+|increase of|decrease of|growth of|cloud|hardware|software|grant)\b", re.I)
YEARLY = re.compile(r"\b(full[- ](?:fiscal )?year|fiscal (?:year )?(?:20)?\d\d|fy ?(?:20)?\d\d|for the year|year ending|annual|"
                    r"for 20\d\d|in 20\d\d|20\d\d (?:revenue|net sales|sales|total|outlook|guidance))\b", re.I)
QUARTERLY = re.compile(r"\b((?:first|second|third|fourth|next|current) (?:fiscal )?quarter|q[1-4]|quarter ending)\b", re.I)
MULT = {"million": 1e6, "mm": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "b": 1e9}


def value(num: str, unit: str | None) -> float | None:
    try:
        return float(num.replace(",", "")) * MULT[unit.lower()] if unit else None
    except (ValueError, KeyError):
        return None


def lines(text: str, filed: str):
    """(line, heading of its section): forward-looking sentences and the lines of outlook sections (EXP-0003's rules)."""
    fy, head, inside, n = int(filed[:4]), "", False, 0
    for para in e3.paragraphs(text):
        if e3.is_heading(para):
            head, n = " ".join(para.split()), 0
            inside = bool(e3.OUTLOOK_HEAD.search(para))
            continue
        n += 1
        for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z(•])|\n", para):
            s = " ".join(s.split())
            if not s or len(s) > 700 or e3.finished(s, fy) or e3.backward_looking(s):
                continue
            if (inside and n <= 15) or e3.GUIDE.search(s):
                yield s, head if inside else ""


def parse(text: str, filed: str) -> list[dict]:
    """Revenue ranges with their period kind, in the order of the text."""
    out = []
    for s, head in lines(text, filed):
        for m in RANGE.finditer(s):
            before = list(METRICS.finditer(s[:m.start()]))
            if not before or before[-1].lastgroup != "rev":
                continue
            near = s[max(0, before[-1].start() - 40):m.start()]
            if PARTIAL.search(near) or m.start() - before[-1].end() > 120:
                continue
            hi = value(m[3], m[4])
            lo = value(m[1], m[2] or m[4])
            if not lo or not hi or not lo < hi or hi / lo > 1.5:
                continue
            q = list(QUARTERLY.finditer(s[:m.start()])) or list(QUARTERLY.finditer(s))
            y = list(YEARLY.finditer(s[:m.start()])) or list(YEARLY.finditer(s))
            if q and (not y or q[-1].start() > y[-1].start()):
                kind = "quarter"
            elif y:
                kind = "year"
            elif QUARTERLY.search(head):
                kind = "quarter"
            elif YEARLY.search(head):
                kind = "year"
            else:
                continue
            out.append({"kind": kind, "lo": lo, "hi": hi, "sentence": s})
    return out


def days(a: str, b: str) -> int:
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def locate(series: list[dict], filed: str) -> int | None:
    """Index of the quarter a release reports: the last one that ended 5 to 80 days before the filing."""
    ix = [k for k, r in enumerate(series) if 5 <= days(r["end"], filed) <= 80]
    return ix[-1] if ix else None


def year_end(series: list[dict]) -> str | None:
    """Month and day of the last fiscal year end seen (the quarter first filed in a 10-K)."""
    k = [r["end"] for r in series if r["form"].startswith("10-K")]
    return k[-1][5:] if k else None


def reported_end(series: list[dict], filed: str) -> str | None:
    """Quarter end a release reports, projected from the series where the 10-Q is not in the snapshot yet."""
    k = locate(series, filed)
    if k is not None:
        return series[k]["end"]
    if not series:
        return None
    end = dt.date.fromisoformat(series[-1]["end"]) + dt.timedelta(days=91)
    return end.isoformat() if 5 <= days(end.isoformat(), filed) <= 80 else None


def closes_year(series: list[dict], end: str) -> bool | None:
    """Whether the quarter after ``end`` is the last of the fiscal year."""
    fye = year_end(series)
    if fye is None:
        return None
    nxt = dt.date.fromisoformat(end) + dt.timedelta(days=91)
    gap = min(abs((nxt - dt.date(y, int(fye[:2]), min(int(fye[3:]), 28))).days) for y in (nxt.year - 1, nxt.year, nxt.year + 1))
    return gap <= 20


def base_for(series: list[dict], end: str, kind: str) -> float | None:
    """Revenue of the same period a year earlier: the next quarter's, or the fiscal year before the current one."""
    if kind == "quarter":
        got = [r for r in series if abs(days(r["end"], end) - 274) <= 14]
        return got[-1]["rev"] if got else None
    ks = [k for k, r in enumerate(series) if r["form"].startswith("10-K") and 0 <= days(r["end"], end) <= 300]
    if not ks or ks[-1] < 3 or not 260 <= days(series[ks[-1] - 3]["end"], series[ks[-1]]["end"]) <= 285:
        return None
    return sum(r["rev"] for r in series[ks[-1] - 3:ks[-1] + 1])


def pick(text: str, filed: str, series: list[dict], end: str) -> dict | None:
    """The first sane range for the next quarter; failing that, the first sane one for the current fiscal year."""
    got = parse(text, filed)
    for kind in ("quarter", "year"):
        base = base_for(series, end, kind)
        for g in got:
            if g["kind"] == kind and base and SANE[0] <= g["lo"] / base and g["hi"] / base <= SANE[1]:
                return {**g, "base": base}
    return None


def outcome(series: list[dict], k: int, kind: str) -> float | None:
    """First-filed revenue of the next quarter, or of the fiscal year that the next quarter closes."""
    if k + 1 >= len(series) or not 80 <= days(series[k]["end"], series[k + 1]["end"]) <= 100:
        return None
    if kind == "quarter":
        return series[k + 1]["rev"]
    if not series[k + 1]["form"].startswith("10-K") or k < 2 or not 260 <= days(series[k - 2]["end"], series[k + 1]["end"]) <= 285:
        return None
    return sum(r["rev"] for r in series[k - 2:k + 2])


def side(v: float, g: dict) -> str:
    return "below" if v < g["lo"] else "above" if v > g["hi"] else "inside"


def train_rows() -> list[dict]:
    tg = json.loads(TRAIN_TARGETS.read_text(encoding="utf-8"))
    by = {k: sorted(v, key=lambda r: r["end"]) for k, v in e20.load_series().items()}
    rows = []
    for t in tg:
        cik = str(t["cik"]).zfill(10)
        if cik not in by or t["filing_date"] > "2026-06-30":
            continue
        k = locate(by[cik], t["filing_date"])
        path = TRAIN_TEXTS / f"{cik}_{t['accession']}.txt"
        if k is None or not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        hist = [r for r in by[cik][:k + 1]]  # nothing after the reported quarter
        g = pick(text, t["filing_date"], hist, by[cik][k]["end"])
        if not g:
            rows.append({"cik": cik, "filed": t["filing_date"], "range": False})
            continue
        closes = k + 1 < len(by[cik]) and by[cik][k + 1]["form"].startswith("10-K")
        v = outcome(by[cik], k, g["kind"])
        done = sum(r["rev"] for r in by[cik][k - 2:k + 1]) if k >= 2 else None
        rows.append({"cik": cik, "filed": t["filing_date"], "range": True, "kind": g["kind"], "closes": closes,
                     "lo": g["lo"], "hi": g["hi"], "actual": v, "label": side(v, g) if v else None, "nine_months": done,
                     "sentence": g["sentence"]})
    return rows


def shares(rows: list[dict]) -> dict:
    c = collections.Counter(r["label"] for r in rows)
    n = sum(c.values())
    return {"n": n, "companies": len({r["cik"] for r in rows}), **{k: round(100 * c[k] / max(1, n), 1) for k in ("below", "inside", "above")}}


def history(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = train_rows()
    with open(OUT / "history.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    lab = [r for r in rows if r.get("label")]
    near = [r for r in lab if 0.8 <= r["actual"] / r["lo"] and r["actual"] / r["hi"] <= 1.25]
    rep = {"releases read": len(rows), "with a sane revenue range": sum(r["range"] for r in rows), "with an outcome": len(lab),
           "outcome within 0.8 to 1.25 of the range": len(near),
           "all": shares(lab), "next quarter": shares([r for r in lab if r["kind"] == "quarter"]),
           "fiscal year, one quarter left": shares([r for r in lab if r["kind"] == "year"]),
           "closing quarter only (the WP5 season)": {k: shares([r for r in lab if r["closes"] and r["kind"] == k]) for k in ("quarter", "year")},
           "closing quarter by year of filing": {y: shares([r for r in lab if r["closes"] and r["filed"][:4] == y]) for y in sorted({r["filed"][:4] for r in lab})}}
    by = collections.defaultdict(list)
    for r in sorted(lab, key=lambda r: r["filed"]):
        by[r["cik"]].append(r)
    prev = [(a["label"], b["label"]) for v in by.values() for a, b in zip(v, v[1:])]
    rep["last outcome repeats, %"] = round(100 * sum(a == b for a, b in prev) / max(1, len(prev)), 1)
    (OUT / "history.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    """Training companies, pre-cutoff: parsed sentences, for a hand check of the parser."""
    rows = [r for r in map(json.loads, open(OUT / "history.jsonl", encoding="utf-8")) if r.get("label")]
    for r in random.Random(a.seed).sample(rows, a.n):
        print(f"{r['filed']} {r['kind']:7} [{r['lo'] / 1e6:,.1f}, {r['hi'] / 1e6:,.1f}] actual {r['actual'] / 1e6:,.1f} {r['label']} | {r['sentence'][:420]}")


def pool(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sides = {r["cik"]: r["side"] for r in map(json.loads, open(SPLIT, encoding="utf-8"))}
    last: dict[str, dict] = {}
    for r in map(json.loads, open(e3.OUT / "flags_v2.jsonl", encoding="utf-8")):
        r.pop("evidence", None)
        if r["cik"] not in last or r["acceptance"] > last[r["cik"]]["acceptance"]:
            last[r["cik"]] = r
    last = {k: r for k, r in last.items() if FIRST <= r["filing_date"] <= LAST and r["kind"] in e3.KINDS}
    zf = zipfile.ZipFile(e20.FACTS_ZIP)
    names = set(zf.namelist())
    rows = []
    for cik, r in sorted(last.items()):
        row = {"cik": cik, "side": sides.get(cik), "accession": r["accession"], "filed": r["filing_date"], "flag": r["kind"],
               "size_band": r["size_band"], "listed": r["listed_today"]}
        name = f"CIK{cik}.json"
        ser = e20.company_series(json.loads(zf.read(name)).get("facts", {}).get("us-gaap", {})) if name in names else []
        end = reported_end(ser, r["filing_date"])
        row["series"] = bool(ser)
        if end:
            row["closes_year"] = closes_year(ser, end)
            path = e3.TEXTS / f"{cik}_{r['accession']}.txt"
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            row["chars"] = len(text)
            g = pick(text, r["filing_date"], [s for s in ser if s["end"] <= end], end)
            if g and not (g["kind"] == "year" and not row["closes_year"]):
                row.update(kind=g["kind"], lo=g["lo"], hi=g["hi"])
        rows.append(row)
    with open(OUT / "pool.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    rep = {}
    for s in ("test", "dev", "train"):
        x = [r for r in rows if r["side"] == s]
        num = [r for r in x if r["flag"] == "numeric"]
        known = [r for r in num if r.get("closes_year") is not None]
        ok = [r for r in x if r.get("kind")]
        ch = sorted(r["chars"] for r in ok)
        rep[s] = {"companies, last release in the window": len(x), "flagged numeric": len(num),
                  "numeric, fiscal calendar known": len(known), "of those, next release closes the fiscal year": sum(r["closes_year"] for r in known),
                  "with a sane revenue range": len(ok), "by period": dict(collections.Counter(r["kind"] for r in ok)),
                  "by size": dict(collections.Counter(r["size_band"] for r in ok)), "listed today": sum(r["listed"] for r in ok),
                  "by filing month": dict(sorted(collections.Counter(r["filed"][:7] for r in ok).items())),
                  "characters median / p90 / max": [ch[len(ch) // 2], ch[9 * len(ch) // 10], ch[-1]] if ch else None}
    (OUT / "pool.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    sub.add_parser("history").set_defaults(fn=history)
    s = sub.add_parser("show")
    s.add_argument("--n", type=int, default=40)
    s.add_argument("--seed", type=int, default=SEED)
    s.set_defaults(fn=show)
    sub.add_parser("pool").set_defaults(fn=pool)
    a = ap.parse_args()
    if not ROOT.is_dir():
        sys.exit("external drive not mounted")
    a.fn(a)


if __name__ == "__main__":
    main()
