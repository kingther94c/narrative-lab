"""EXP-0001, the revenue ranges: parser v2, its check, and the sheet on which the owner confirms them.

The registry entry EXP-0001 (approved 2026-12-08) has a rule-based parser propose one range a company
and the owner confirm it before any forecast. ``exp0001_pool_count.py``'s parser (v1) took an old range
beside a new one, part of revenue, "adjusted" revenue and finished quarters, and missed ranges in tables
and in bullets whose period stands in the line above. Version 2, built on training companies' pre-cutoff
releases only:

* every line or sentence with a revenue label and a range ("a to b", "a - b", "a plus or minus b") in a
  forward-looking context (the line itself, or an outlook heading or lead-in at most 14 lines above);
* period and unit come from magnitude: a range is for the next quarter, or for the fiscal year that the
  next quarter closes, if it lies within 0.6 to 1.7 times that period's first-filed revenue a year
  earlier, in the printed unit or, where none is printed, in thousands, millions or billions;
* dropped: "adjusted", organic or partial revenue, finished periods, later fiscal years, and a range
  introduced as the old one ("from", "prior", "previously", "compared to");
* every range left is a candidate; the default is the first for the next quarter, failing that the
  first for the year;
* a candidate with an unknown word before "revenue", a period that does not fit its size, or the column of
  the prior guidance is listed but is never the default.

  check      constructed lines
  history    training companies, releases filed 2019 to 2026-06-30: defaults, outcomes, base rates
  show       defaults on training companies' releases of past October and November seasons, to read by hand
  pool       the sampled season, all split sides: candidates to the drive, counts to the screen
  sheet      a self-contained page for the owner (on the drive, never in git); --demo: constructed rows
  ingest     the owner's exported decisions: checks them, writes the confirmed ranges, prints counts

Test companies' text is read by this program and by the owner, and is never printed.

    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py history
    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py show --n 40 --seed 1
    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py pool
    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py sheet
    conda run --no-capture-output -n nlab python research/experiments/exp0001_ranges.py ingest --file <export> --sides test
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import random
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import exp0001_pool_count as P  # noqa: E402  (frozen; series look-ups, outcomes, paths)

e3, e20, OUT = P.e3, P.e20, P.OUT
SANE = P.SANE
ORDER_SALT = "exp0001 sheet order"

U = r"\s*(thousand|million|billion|mm|bn|m|b)?\b"
N = r"\$?\s?(\d[\d,]*(?:\.\d+)?)"
RANGE = re.compile(N + U + r"\s*(?:to|and|-|–|—|‑|−)\s*(?:approximately |about )?" + N + U + r"(?!\s?(?:%|percent|basis|bps))", re.I)
PLUSMINUS = re.compile(N + U + r",?\s*(?:plus or minus|plus/minus|\+/-|\+/–|±)\s*" + N + r"(\s*%|\s*percent|" + U + r")", re.I)
REV = re.compile(r"\b(?:revenues?|net sales|sales)\b", re.I)
OTHER = re.compile(r"\b(?:ebitda|ebit|income|earnings|eps|profit|margins?|expenses?|expenditures?|capex|cash flow|ffo|affo|bookings|"
                   r"billings|backlog|arr|loss|tax|depreciation|amortization|interest|costs?|sg&a|synergies|shares?|units|homes|"
                   r"price|inventory|originations|volume|gmv|gtv)\b", re.I)
PARTIAL = re.compile(r"\b(?:adjusted|attributable|ex-tac|organic|constant currency|segment|subscription|recurring|product|services?|license|licensing|royalt\w+|"
                     r"collaboration|rental|same[- ]store|comparable|division|acquisitions?|acquired|contribut\w+|impact|headwind|"
                     r"tailwind|cloud|hardware|software|grant|international|domestic|other|intersegment|cost of|costs of|per|"
                     r"average|percent of|% of|pro forma|non-gaap|core|excluding|incremental|digital|e-?commerce|wholesale|retail|"
                     r"home ?building|land|consumer|commercial|industrial|specialt\w+)\b", re.I)
OLD = re.compile(r"\b(?:prior|previous(?:ly)?|original(?:ly)?|from|former|versus|vs\.?|compared (?:to|with)|up from|down from|earlier)\W+(?:\w+\W+){0,6}$", re.I)
FROM = re.compile(r"(?:(\w+)\s+)?from\s+(?:approximately |about |between |a range of )?$", re.I)  # "from" right before the range
THEN = re.compile(r"^[\s,]*(?:to|and is now)\s+(?:approximately |about |between |a (?:new )?range of )?\$?\s?\d", re.I)
ENDED = re.compile(r"\b(?:ended|was|were|increased by|decreased by|increased \$|decreased \$|grew|reported|totaled)\b", re.I)
CONTEXT = re.compile(r"\b(?:outlook|guidance|forecast|expects?|expected|expectations|anticipates?|anticipated|estimates?|projects|"
                     r"projected|targeting|reaffirm\w*|reiterat\w*|updat\w+ (?:its|our|full))\b", re.I)
PRIOR = re.compile(r"\b(?:prior|previous(?:ly)?|original|old|initial)\b(?! (?:year|quarter|period))", re.I)
NEW = re.compile(r"\b(?:current|updated|new|revised|latest|raised|increased|narrowed)\b", re.I)
HALF = re.compile(r"\b(?:first|second) half\b|\b[12]h ?'?\d\d|\bnine months\b|\bsix months\b", re.I)
QCUE = re.compile(r"\b(?:quarter(?:ly)?|q[1-4]|[1-4]q\d*|three months)\b", re.I)
YCUE = re.compile(r"\b(?:full[- ]?(?:fiscal[- ])?year|fiscal year|fiscal 20\d\d|annual|year ending|twelve months|for the year|fy ?'?\d*)\b", re.I)
BARE = re.compile(r"(?<!\d, )(?<!\d,)(?<!ary )(?<!arch )(?<!pril )(?<!may )(?<!une )(?<!uly )(?<!gust )(?<!ber )\b20\d\d\b", re.I)  # a year, not a date
PLAIN = set("""anticipating estimate guiding forecasting unaudited preliminary reflect reflects revising total net consolidated gaap operating company our its the of expects expect expected anticipates anticipate estimates projects
 forecasts forecast year quarter annual fiscal guidance outlook and for with in that full quarterly overall worldwide global estimated
 projected raises raising raised raise increases increasing lowers lowering lowered narrows narrowing narrowed narrow updates updating updated reaffirms reaffirming
 reaffirmed reiterates reiterating reiterated maintains maintaining increased a an new current reported s generate generating generates achieve deliver report see
 issues provides providing sets initiates initiating as following on to targeting company's including first second third fourth q fy be
 combined enterprise companywide company-wide corporate firmwide group are is both now expecting anticipated projecting range targets
 forecasted revised between record by all have at continue continues still financial improved higher metric million millions""".split())
YEARS = re.compile(r"\b(?:fy ?'?|fiscal (?:year )?'?)?(20\d\d)\b|\bfy ?'?(\d\d)\b", re.I)
SCALE = {"thousand": 1e3, "million": 1e6, "mm": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "b": 1e9}


def num(s: str) -> float:
    return float(s.replace(",", "").rstrip(".") or 0)


def units(u1: str | None, u2: str | None) -> list[tuple[float, float]]:
    """Scales of the two ends: printed ones, one end lending its unit to the other, or every common unit."""
    a, b = (SCALE[u.lower()] if u else None for u in (u1, u2))
    if a or b:
        return [(a or b, b or a)]
    return [(s, s) for s in (1e6, 1e3, 1e9, 1.0)]


def pieces(text: str):
    """Sentences of every line outside the safe harbor, with blank lines kept as breaks."""
    for para in e3.paragraphs(text):
        for line in para.split("\n"):
            line = " ".join(line.split())
            if line:
                yield from (s for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z(•“])", line) if s)


def old(s: str, prev: int, a: int, b: int) -> bool:
    """Whether the range at s[a:b] is introduced as the earlier one ("up from a to b", "from a to b to c to d").
    ``prev`` is the end of the range before it: words ahead of that belong to that range."""
    f = FROM.search(s[prev:a])
    if f:
        return (f[1] or "").lower() in ("up", "down", "raised", "increased", "lowered", "reduced", "narrowed") or bool(THEN.search(s[b:]))
    return bool(OLD.search(s[prev:a]))


def old_first(head: list[str]) -> bool:
    """Whether the short lines above a table row put the prior guidance in the column before the new one."""
    h = " ".join(x for x in head if len(x.split()) <= 14 and not RANGE.search(x))
    p = list(PRIOR.finditer(h))
    n = [m for m in NEW.finditer(h) if m.start() > p[-1].start()] if p else []
    return bool(p) and (bool(n) or (not NEW.search(h) and bool(YEARS.search(h[p[-1].end():]))
                                    and len(YEARS.findall(h[p[-1].end():])) > 1))


def cue(s: str) -> set[str]:
    """The periods a line names; a bare year counts as the year unless the line names a quarter."""
    q, y = QCUE.search(s), YCUE.search(s)
    return {k for k, v in (("quarter", q), ("year", y or (not q and BARE.search(s)))) if v}


def doubt(s: str, label: re.Match, kind: str, above: list[str]) -> str | None:
    """Why a candidate may not be the default: an unknown word before "revenue", or a period that does not fit
    (named by the line itself, else by the nearest line above that names one and holds no figures)."""
    w = re.search(r"([A-Za-z&'’]+)[\s(]*$", s[:label.start()])
    if w and s[w.end(1):label.start()].strip() == "" and w[1].lower() not in PLAIN and not re.search(r"['’]s$", w[1]):
        return "label"
    if HALF.search(s):
        return "period"
    named = cue(s) or next((cue(x) for x in reversed(above) if cue(x) and "$" not in x), set())
    return "period" if named and kind not in named else None


def later_year(s: str, last_year: int) -> bool:
    ys = [int(m[1]) if m[1] else 2000 + int(m[2]) for m in YEARS.finditer(s)]
    return bool(ys) and min(ys) > last_year


def candidates(text: str, bases: dict, last_year: int) -> list[dict]:
    """``bases``: {"quarter": year-ago revenue, "year": last fiscal year's or None}; ``last_year``: the year the
    target period ends in. Returns candidates in text order, each {kind, lo, hi, line, context}."""
    out, seen = [], {}
    ls = list(pieces(text))
    lead, lead_at, years_line = "", -99, ""
    for i, s in enumerate(ls):
        if CONTEXT.search(s):
            lead, lead_at = s, i
        if len(s.split()) <= 14 and YEARS.search(s) and not RANGE.search(s):
            years_line = s
        rev = list(REV.finditer(s))
        if not rev or i - lead_at > 14 or len(s) > 900:
            continue
        if later_year(s, last_year) or (not YEARS.search(s) and lead and later_year(lead, last_year)):
            continue
        spans = [(m, "pm") for m in PLUSMINUS.finditer(s)]
        spans += [(m, "range") for m in RANGE.finditer(s) if not any(m.start() < p.end() and p.start() < m.end() for p, _ in spans)]
        prev, here = 0, []
        for m, how in sorted(spans, key=lambda x: x[0].start()):
            since, prev = prev, m.end()
            before = [r for r in rev if r.end() <= m.start() + 1]
            if not before:
                continue
            label = before[-1]
            between = s[label.end():m.start()]
            if OTHER.search(between) or PARTIAL.search(s[max(0, label.start() - 32):label.end()]) or PARTIAL.search(between[:40]):
                continue
            if ENDED.search(s[max(0, label.start() - 60):m.start()]):
                continue
            if how == "range" and re.fullmatch(r"(?:19|20)\d\d\W{1,3}(?:19|20)\d\d", m[0].strip()):  # years, not dollars
                continue
            if old(s, since, m.start(), m.end()):
                continue
            for su, sv in units(m[2], m[4] if how == "range" else None):
                if how == "range":
                    lo, hi = num(m[1]) * su, num(m[3]) * sv
                else:
                    mid = num(m[1]) * su
                    pct = m[4] and ("%" in m[4] or "percent" in m[4].lower())
                    d = mid * num(m[3]) / 100 if pct else num(m[3]) * (SCALE.get((m[5] or "").lower()) or su)
                    lo, hi = mid - d, mid + d
                if not 0 < lo < hi or hi / lo > 1.5:
                    continue
                kind = next((k for k in ("quarter", "year") if bases.get(k) and SANE[0] <= lo / bases[k] and hi / bases[k] <= SANE[1]), None)
                if not kind:
                    continue
                here.append({"kind": kind, "lo": lo, "hi": hi, "doubt": doubt(s, label, kind, ls[max(0, i - 14):i]), "match": m[0].strip(), "line": s, "context": ls[max(0, i - 6):i + 3]})
                break
        for k in ("quarter", "year"):
            same = [c for c in here if c["kind"] == k]
            if len(same) > 1 and old_first(ls[max(0, i - 8):i]):
                same[0]["doubt"] = "old"
        for c in here:
            key = (c["kind"], round(c["lo"]), round(c["hi"]))
            if key not in seen or (seen[key]["doubt"] and not c["doubt"]):
                if key in seen:
                    out.remove(seen[key])
                seen[key] = c
                out.append(c)
    return out


def default(c: list[dict]) -> dict | None:
    return next((x for k in ("quarter", "year") for x in c if x["kind"] == k and not x["doubt"]), None)


def bases(series: list[dict], end: str, closes: bool | None) -> dict:
    return {"quarter": P.base_for(series, end, "quarter"), "year": P.base_for(series, end, "year") if closes else None}


def next_end(end: str) -> str:
    return (dt.date.fromisoformat(end) + dt.timedelta(days=91)).isoformat()


# ------------------------------------------------------------------ training history


def history(_: argparse.Namespace) -> None:
    tg = json.loads(P.TRAIN_TARGETS.read_text(encoding="utf-8"))
    by = {k: sorted(v, key=lambda r: r["end"]) for k, v in e20.load_series().items()}
    rows = []
    for t in tg:
        cik = str(t["cik"]).zfill(10)
        if cik not in by or t["filing_date"] > "2026-06-30":
            continue
        ser = by[cik]
        k = P.locate(ser, t["filing_date"])
        path = P.TRAIN_TEXTS / f"{cik}_{t['accession']}.txt"
        if k is None or not path.exists():
            continue
        end = ser[k]["end"]
        closes = P.closes_year(ser[:k + 1], end)
        c = candidates(path.read_text(encoding="utf-8"), bases(ser[:k + 1], end, closes), int(next_end(end)[:4]))
        g = default(c)
        row = {"cik": cik, "accession": t["accession"], "filed": t["filing_date"], "end": end, "closes": closes, "n": len(c)}
        row["doubtful"] = [[x["doubt"], x["line"][:300]] for x in c] if c and not g else []
        if g:
            v = P.outcome(ser, k, g["kind"])
            row.update(kind=g["kind"], lo=g["lo"], hi=g["hi"], line=g["line"], context=g["context"], actual=v, label=P.side(v, g) if v else None)
        rows.append(row)
    with open(OUT / "history_v2.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    lab = [r for r in rows if r.get("label")]
    last = [r for r in lab if r["closes"]]
    rep = {"releases read": len(rows), "with a candidate": sum(r["n"] > 0 for r in rows), "with a default": sum(bool(r.get("kind")) for r in rows), "with more than one": sum(r["n"] > 1 for r in rows),
           "with an outcome": len(lab), "closing quarter": {k: P.shares([r for r in last if r["kind"] == k]) for k in ("quarter", "year")},
           "closing quarter by year of filing": {y: P.shares([r for r in last if r["filed"][:4] == y]) for y in sorted({r["filed"][:4] for r in last})},
           "outcome outside 0.8 to 1.25 of the range": sum(not (0.8 <= r["actual"] / r["lo"] and r["actual"] / r["hi"] <= 1.25) for r in lab)}
    (OUT / "history_v2.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    """Training companies, October and November seasons before the cutoff."""
    rows = [r for r in map(json.loads, open(OUT / "history_v2.jsonl", encoding="utf-8")) if r.get("kind") and r["filed"][5:7] in ("10", "11")]
    for r in random.Random(a.seed).sample(rows, a.n):
        act = f"{r['actual'] / 1e6:,.1f} {r['label']}" if r.get("actual") else "no outcome"
        print(f"== {r['filed']} {r['kind']} to {next_end(r['end'])} [{r['lo'] / 1e6:,.1f}, {r['hi'] / 1e6:,.1f}] of {r['n']}; actual {act}")
        ctx = [c for c in r["context"] if c != r["line"]][:6]
        print("   ", " / ".join(c[:90] for c in ctx))
        i = r["line"].lower().find("revenue")
        print("   >", r["line"][:420] if len(r["line"]) < 420 else "..." + r["line"][max(0, i - 100):i + 320])


# ------------------------------------------------------------------ the season to seal


def pool(_: argparse.Namespace) -> None:
    sides = {r["cik"]: r["side"] for r in map(json.loads, open(P.SPLIT, encoding="utf-8"))}
    last: dict[str, dict] = {}
    for r in map(json.loads, open(e3.OUT / "flags_v2.jsonl", encoding="utf-8")):
        if r["cik"] not in last or r["acceptance"] > last[r["cik"]]["acceptance"]:
            last[r["cik"]] = r
    zf = zipfile.ZipFile(e20.FACTS_ZIP)
    names = set(zf.namelist())
    rows = []
    for cik, r in sorted(last.items()):
        path = e3.TEXTS / f"{cik}_{r['accession']}.txt"
        if not P.FIRST <= r["filing_date"] <= P.LAST or f"CIK{cik}.json" not in names or not path.exists():
            continue
        ser = e20.company_series(json.loads(zf.read(f"CIK{cik}.json")).get("facts", {}).get("us-gaap", {}))
        end = P.reported_end(ser, r["filing_date"])
        if not end:
            continue
        closes = P.closes_year(ser, end)
        b = bases([s for s in ser if s["end"] <= end], end, closes)
        c = candidates(path.read_text(encoding="utf-8"), b, int(next_end(end)[:4]))
        if default(c):
            rows.append({"cik": cik, "name": r["name"], "side": sides.get(cik), "size_band": r["size_band"], "accession": r["accession"],
                         "filed": r["filing_date"], "reported_end": end, "target_end": next_end(end), "closes": closes, "bases": b,
                         "candidates": c, "default": c.index(default(c)), "text_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    rank = {"test": 0, "dev": 1, "train": 2}
    rows = [r for r in rows if r["side"] in rank]
    rows.sort(key=lambda r: (rank[r["side"]], hashlib.sha256(f"{ORDER_SALT}:{r['cik']}".encode()).hexdigest()))
    with open(OUT / "pool_v2.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    v1 = {r["cik"]: r for r in map(json.loads, open(OUT / "pool.jsonl", encoding="utf-8")) if r.get("kind")}
    rep = {}
    for s in rank:
        x = [r for r in rows if r["side"] == s]
        d = [r["candidates"][r["default"]] for r in x]
        rep[s] = {"companies": len(x), "by period": dict(collections.Counter(c["kind"] for c in d)),
                  "with more than one candidate": sum(len(r["candidates"]) > 1 for r in x),
                  "by size": dict(collections.Counter(r["size_band"] for r in x)),
                  "also found by v1": sum(r["cik"] in v1 for r in x),
                  "of those, same range": sum(r["cik"] in v1 and abs(v1[r["cik"]]["lo"] - c["lo"]) < 1 and abs(v1[r["cik"]]["hi"] - c["hi"]) < 1 for r, c in zip(x, d)),
                  "found by v1 only": sum(v["side"] == s and k not in {r["cik"] for r in x} for k, v in v1.items())}
    (OUT / "pool_v2.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def demo_rows() -> list[dict]:
    """Constructed companies, so that the page can be tested without showing a sampled release."""
    b = {"quarter": 100e6, "year": 400e6}
    texts = ["Outlook for the fourth quarter and full year\n\nRevenue of $104 to $108 million\n\nFull year revenue of $410 to $420 million",
             "Guidance\n\nPrevious Guidance Updated Guidance\n\nNet revenue $400 to $420 $405 to $415\n\nEPS <b>$1</b> </script> to $2",
             "We expect revenue of $100 million, plus or minus $5 million."]
    out = []
    for i, t in enumerate(texts):
        c = candidates(t, b, 2026)
        out.append({"cik": f"{i + 1:010d}", "name": f"Constructed Company {i + 1}", "side": ("test", "test", "dev")[i], "accession": "0000000000-26-000001",
                    "filed": "2026-11-01", "target_end": "2026-12-30", "bases": b, "candidates": c, "default": c.index(default(c))})
    return out


def sheet(a: argparse.Namespace) -> None:
    if a.demo:
        rows, sha, out = demo_rows(), "demo", OUT / "range_sheet_demo.html"
    else:
        raw = (OUT / "pool_v2.jsonl").read_bytes()
        rows, sha, out = [json.loads(x) for x in raw.decode("utf-8").splitlines()], hashlib.sha256(raw).hexdigest(), OUT / "range_sheet.html"
    keep = ("cik", "name", "side", "filed", "target_end", "bases", "default")
    data = [{**{k: r[k] for k in keep},
             "url": f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['accession'].replace('-', '')}/{r['accession']}-index.htm",
             "candidates": [{k: c[k] for k in ("kind", "lo", "hi", "doubt", "match", "line", "context")} for c in r["candidates"]]} for r in rows]
    blob = json.dumps({"pool_sha256": sha, "rows": data}, ensure_ascii=False).replace("<", "\\u003c")
    html = Path(__file__).with_name("exp0001_range_sheet.html").read_text(encoding="utf-8")
    if html.count("__DATA__") != 1:
        sys.exit("template without its one __DATA__ mark")
    out.write_text(html.replace("__DATA__", blob), encoding="utf-8")
    print(json.dumps({"companies": len(rows), "bytes": out.stat().st_size, "pool_sha256": sha, "file": str(out)}))


def ingest(a: argparse.Namespace) -> None:
    """Every company of the named sides needs a decision; a kept range must be positive, ordered and have a period."""
    raw = (OUT / "pool_v2.jsonl").read_bytes()
    got = json.loads(Path(a.file).read_text(encoding="utf-8"))
    if got["pool_sha256"] != hashlib.sha256(raw).hexdigest():
        sys.exit("the decisions were made on another pool")
    rows = [r for r in map(json.loads, raw.decode("utf-8").splitlines()) if r["side"] in a.sides]
    missing = [r["cik"] for r in rows if r["cik"] not in got["decisions"]]
    if missing:
        sys.exit(f"{len(missing)} of {len(rows)} companies without a decision")
    out, n, far = [], collections.Counter(), 0
    for r in rows:
        d = got["decisions"][r["cik"]]
        n[d["action"]] += 1
        if d["action"] == "drop":
            continue
        if d["action"] not in ("right", "other", "typed") or d["kind"] not in ("quarter", "year") or not 0 < d["lo"] < d["hi"]:
            sys.exit(f"bad decision for CIK {r['cik']}")
        b = r["bases"].get(d["kind"])
        far += not b or not (SANE[0] <= d["lo"] / b and d["hi"] / b <= SANE[1])
        out.append({k: r[k] for k in ("cik", "name", "side", "size_band", "accession", "filed", "reported_end", "target_end", "text_sha256")}
                   | {k: d[k] for k in ("kind", "lo", "hi", "action")})
    with open(OUT / "ranges_confirmed.jsonl", "w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r) + "\n")
    ids = "\n".join(sorted(f"{r['cik']}:{r['accession']}" for r in out))
    rep = {"sides": a.sides, "companies": len(rows), "decisions": dict(n), "confirmed": len(out), "outside the sane band": far,
           "by period": dict(collections.Counter(r["kind"] for r in out)), "ids_sha256": hashlib.sha256(ids.encode()).hexdigest()}
    (OUT / "ranges_confirmed.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


# ------------------------------------------------------------------ check


def check(_: argparse.Namespace) -> None:
    b = {"quarter": 100e6, "year": 400e6}

    def got(text, last_year=2026):
        d = default(candidates(text, b, last_year))
        return d and (d["kind"], round(d["lo"] / 1e6, 2), round(d["hi"] / 1e6, 2))

    assert got("For the fourth quarter we expect revenue of $100 million to $110 million.") == ("quarter", 100, 110)
    assert got("Full-Year Outlook\n\nRevenue $410 - $420") == ("year", 410, 420)
    assert got("Guidance\n\n• Revenue of $410 to $420 million\n\n• Revenue of $104 to $108 million") == ("quarter", 104, 108)
    assert got("We now expect revenue of $410 million to $420 million, up from $400 million to $412 million.") == ("year", 410, 420)
    assert got("We are raising revenue guidance from $400 million to $412 million to $410 million to $420 million.") == ("year", 410, 420)
    assert got("We expect revenue ranging from $100 million to $110 million.") == ("quarter", 100, 110)
    assert got("We expect adjusted revenue of $100 million to $110 million.") is None
    assert got("We expect subscription revenue of $100 million to $110 million.") is None
    assert got("For the quarter ended September 30, we expect total revenue of $100 million to $110 million.") is None
    assert got("We expect 2027 revenue of $410 million to $420 million.") is None
    assert got("We expect revenue of $100 million, plus or minus $5 million.") == ("quarter", 95, 105)
    assert got("We expect revenue of $100 million, plus or minus 3%.") == ("quarter", 97, 103)
    assert got("We expect revenue growth of 5% to 7%.") is None
    assert got("Outlook\n\nSales are expected to be $0.41–$0.42 billion") == ("year", 410, 420)
    assert got("We expect revenue and adjusted EBITDA of $100 million to $110 million.") is None
    assert got("Guidance\n\nPrevious Guidance Updated Guidance\n\nNet revenue $400 to $420 $405 to $415") == ("year", 405, 415)
    assert got("Guidance\n\nMeasure Current Prior\n\nRevenue $405 - $415 $400 - $420") == ("year", 405, 415)
    assert got("Raising 2026 innovation revenue target to $100 to $110 million") is None
    assert got("We expect full year revenue of $100 million to $110 million.") is None
    assert got("Based on expected revenues, magazine 1996-2020.", 2026) is None
    assert got("Full Year 2026 Guidance\n\nRevenue of $100 to $110 million") is None
    assert got("As of October 30, 2026, we provide guidance:\n\nRevenue of $100 to $110 million") == ("quarter", 100, 110)
    assert got("Fourth Quarter 2026 Outlook\n\nRevenue of $410 to $420 million") is None
    print(json.dumps({"checks": "pass"}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    for name, fn in (("check", check), ("history", history), ("pool", pool)):
        sub.add_parser(name).set_defaults(fn=fn)
    s = sub.add_parser("show")
    s.add_argument("--n", type=int, default=40)
    s.add_argument("--seed", type=int, default=1)
    s.set_defaults(fn=show)
    s = sub.add_parser("sheet")
    s.add_argument("--demo", action="store_true")
    s.set_defaults(fn=sheet)
    s = sub.add_parser("ingest")
    s.add_argument("--file", required=True)
    s.add_argument("--sides", nargs="+", choices=("test", "dev", "train"), required=True)
    s.set_defaults(fn=ingest)
    a = ap.parse_args()
    if not P.ROOT.is_dir():
        sys.exit("external drive not mounted")
    a.fn(a)


if __name__ == "__main__":
    main()
