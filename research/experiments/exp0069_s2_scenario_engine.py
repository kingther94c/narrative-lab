"""EXP-0069: the scenario engine for M1, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0069 (2026-12-06, amended 2026-12-07);
design research/design/s2_blinding_wave3.md §3.2 and §5.2. Four scenarios per episode: S0, the true
numbers with M0's noise (EXP-0065); S1 to S3, every flow of the current quarter scaled by one factor so
that revenue growth moves by a random distance (one draw each from a small, a medium and a large
band) in a random direction, with stated revenue guidance moved as well in half the draws. Version T:
the full release and EXP-0036's code facts, both moved. Version N: one release with its numbers
masked, and the moved code facts and key figures per scenario. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0069_s2_scenario_engine.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0069_s2_scenario_engine.py show --i 60
"""

from __future__ import annotations

import argparse
import collections
import copy
import json
import math
import random
import re
import statistics
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0065_s2_noise_engine_v2 as e65  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0069"
SEED = 20261206
BANDS = {"small": (0.5, 2.0), "medium": (2.0, 4.0), "large": (4.0, 8.0)}  # points of revenue growth

DUR = re.compile(r"\b(three|six|nine|twelve|3|6|9|12)[\s-]+months?\b|\b(?:thirteen|fourteen|13|14|12|16|17)[\s-]+weeks?\b|\b(?:twenty-six|26|thirty-nine|39|fifty-two|fifty-three|52|53)[\s-]+weeks?\b"
                 r"|\b(quarters?|(?:fiscal\s+|full\s+)?years?)\s+ended\b|\b((?:first|second|third|fourth)\s+quarter|Q[1-4]|[1-4]Q)\b|\b(full[\s-]year|year[\s-]to[\s-]date|YTD|fiscal\s+year)\b", re.I)
BALANCE = re.compile(r"balance sheets?|total assets|total liabilities|stockholders.? equity|shareholders.? equity|accounts receivable|\bas of\b", re.I)
UPW = {"increased": "decreased", "increase": "decrease", "increases": "decreases", "increasing": "decreasing", "up": "down", "grew": "declined", "growth": "decline",
       "grow": "decline", "growing": "declining", "rose": "fell", "higher": "lower", "gain": "loss", "expanded": "contracted", "improved": "declined"}
FLIP = {**UPW, **{"decreased": "increased", "decrease": "increase", "decreases": "increases", "decreasing": "increasing", "down": "up", "declined": "increased",
                  "decline": "increase", "declines": "increases", "declining": "increasing", "fell": "rose", "lower": "higher", "dropped": "rose", "reduction": "increase"}}
MOVE = re.compile(r"\b(" + "|".join(sorted(FLIP, key=len, reverse=True)) + r")\b", re.I)
DOWN = {w for w in FLIP if w not in UPW}
NOT_GROWTH = re.compile(r"margin|tax rate|percent(?:age)? of|% of|as a percent|ratio|yield|interest rate|coupon|notes due|occupancy|utili[sz]ation|retention|combined ratio|return on|basis points|ownership|stake|discount", re.I)
FORWARD = re.compile(r"\b(?:expects?|expected|outlook|guidance|anticipates?|forecasts?|projects?|projected|targets?|will be|range of|between|full[- ]year 20|for fiscal)\b", re.I)
PRIOR = re.compile(r"(?:compared\s+(?:to|with)|versus|vs\.?|from|against|year[- ]ago|prior[- ]year|last year|a year earlier|same (?:quarter|period))[^.;]{0,50}$", re.I)
LONGER = re.compile(r"year[- ]to[- ]date|first (?:six|nine) months|(?:six|nine|twelve) months|first half|full[- ]year|fiscal year|for the year|twelve-month|annual", re.I)
SEQ = re.compile(r"sequential|prior quarter|previous quarter|quarter[- ]over[- ]quarter", re.I)
SHEET = re.compile(r"total (?:current )?(?:assets|liabilities)|total (?:stockholders|shareholders).{0,3} equity|total equity|total debt|net debt|capitali[sz]ation|invested capital|working capital|total deposits", re.I)
SHEET_TOP = re.compile(r"^(?:cash\b|current assets|assets\b|total current assets)", re.I)
STOCK = re.compile(r"dividend|repurchas|buyback|cash,? cash equivalents|cash and cash|\bdebt\b|\bnotes\b|credit facility|\bas of\b|backlog|balance|liquidity|authori[sz]ation|book value|net asset value|acquisition|purchase price|principal", re.I)
COUNT = re.compile(r"subscribers?|customers? (?:count|accounts|base)|employees|headcount|\bstores?\b|\bunits\b|\bhomes\b|deliveries|\bvolumes?\b|\bmembers\b|\busers\b|shares outstanding|diluted shares|share count|\brooms?\b|aircraft|passengers", re.I)
REV = re.compile(r"\b(?:revenues?|net sales|total sales)\b", re.I)


# ---------------------------------------------------------------------------------------------
# Draws


def draws(ep: dict, g: float, has_guidance: bool) -> list[dict]:
    rng = random.Random(SEED + zlib.crc32(ep["accession"].encode()))
    bands = list(BANDS)
    rng.shuffle(bands)
    out = [{"s": 0, "band": "true", "shift": 0.0, "d": 0.0, "guidance_shift": 0.0}]
    for k, b in enumerate(bands, 1):
        shift = rng.uniform(*BANDS[b]) * rng.choice((-1, 1))
        guide = has_guidance and rng.random() < 0.5
        out.append({"s": k, "band": b, "shift": shift, "d": shift / 100 / (1 + g),
                    "guidance_shift": (rng.uniform(*BANDS[b]) * rng.choice((-1, 1))) if guide else 0.0})
    return out


# ---------------------------------------------------------------------------------------------
# Code facts and key figures of a scenario


def moved_facts(ep: dict, series: list[dict], lines: dict, eps: list[dict], form: dict | None, release: str, dr: dict) -> str:
    """EXP-0036's facts with this quarter's flows scaled by 1 + d and guidance growth shifted."""
    f = 1 + dr["d"]
    ser = copy.deepcopy(series)
    for r in ser:
        if r["end"] == ep["quarter_end"]:
            for k in ("rev", "operating_income", "net_income"):
                if r.get(k) is not None:
                    r[k] *= f
            r["g"] = r["rev"] / r["rev_prior"] - 1 if r.get("rev_prior") else r.get("g")
    key = (ep["cik"], ep["quarter_end"])
    ln = dict(lines)
    if key in ln:
        x = dict(ln[key])
        for k in ("gp", "oi", "ni"):  # margins do not move
            if x.get(k) is not None:
                x[k] *= f
        ln[key] = x
    fm = copy.deepcopy(form)
    if fm and dr["guidance_shift"]:
        for tag in ("next_quarter", "full_year"):
            for end in ("low", "high"):
                k = f"{tag}_guidance_growth_{end}"
                if fm.get(k) is not None:
                    fm[k] += dr["guidance_shift"]
    orig = e36.shown
    e36.shown = lambda v, text: v is not None and (orig(v, text) or orig(v / f, text))  # printed in the true release
    try:
        return e36.facts(ep, ser, ln, eps, fm, release)[0]
    finally:
        e36.shown = orig


def key_figures(ep: dict, series: list[dict], lines: dict, dr: dict) -> str:
    """Version N's table: the quarter's main figures, scaled."""
    f = 1 + dr["d"]
    r = next((x for x in series if x["end"] == ep["quarter_end"]), None)
    x = lines.get((ep["cik"], ep["quarter_end"]), {})
    if not r:
        return ""
    rng = random.Random(SEED + 7 * dr["s"] + zlib.crc32(ep["accession"].encode()))
    m = lambda v: f"{v * (1 + rng.uniform(-e65.BP, e65.BP)) / 1e6:,.1f}"  # noqa: E731
    out = ["Figure (millions) | this quarter | a year earlier"]
    out.append(f"Revenue | {m(r['rev'] * f)} | {m(r['rev_prior'])}" if r.get("rev_prior") else f"Revenue | {m(r['rev'] * f)} | n/a")
    for name, a, b in (("Operating income", r.get("operating_income"), r.get("operating_income_prior")), ("Net income", r.get("net_income"), r.get("net_income_prior"))):
        if a is not None and b is not None:
            out.append(f"{name} | {m(a * f)} | {m(b)}")
    for name, k in (("Gross margin", "gm"), ("Operating margin", "om")):
        if x.get(k) is not None and x.get(k + "_ya") is not None:
            out.append(f"{name} | {100 * x[k]:.2f}% | {100 * x[k + '_ya']:.2f}%")
    return "\n".join(out)


def masked(text: str) -> str:
    """Version N's shared release: every number that is not a year or an identifier becomes [n]."""
    doc = e22.Doc(text, 2000)
    parts, pos = [], 0
    for t in doc.toks:
        if e22.is_year(t) or e65.is_identifier(t, text):
            continue
        parts += [text[pos:t.start], "[n]"]
        pos = t.end
    out = "".join(parts) + text[pos:]
    return re.sub(r"(?:\[n\][ \t]*){2,}", "[n] ", out)


# ---------------------------------------------------------------------------------------------
# Version T: the release itself


class Doc(e22.Doc):
    """EXP-0022's reader, which also takes long rows, rows with single spaces and totals without a label."""

    def _rows(self):
        super()._rows()
        for i, l in enumerate(self.lines):
            if i in self.rows or len(l) > 1500 or not self.by_line.get(i):
                continue
            s = re.sub(r"\s+", " ", l).strip()
            m = re.match(r"(?P<label>[A-Za-z][A-Za-z ,&/()'’.*\-]{2,110}?)?[ :]*(?P<rest>\(?[$(]?\s?\(?\d[\d,. $%()—–\-+]*)$", s)
            if not m or (m["label"] and (re.match(rf"({e22.MONTHS})\s*$", m["label"].strip()) or len(m["label"].split()) > 14)):
                continue
            cells = [t for t in self.by_line[i] if not e22.is_year(t)]
            if m["label"]:
                at = self.starts[i] + re.search(r"\s+".join(map(re.escape, m["label"].split())), l).end()
                cells = [t for t in cells if t.start >= at]
            if len(cells) < 2 or max(t.digits for t in cells) < 3:
                continue
            self.rows[i] = ((m["label"] or "(total)").strip(), cells)
            for c, t in enumerate(cells):
                t.row, t.col = i, c

    def _type(self):
        super()._type()
        for label, cells in self.rows.values():
            for t in cells:  # a percentage of 1,000 and more without a sign is an amount under a '% change' heading
                if t.kind == "pct" and not (t.m["pct"] or t.m["pct_after"]) and abs(t.value) >= 1000:
                    t.kind = "level"


def unit_after(t: e22.Tok, text: str) -> float:
    """EXP-0065's unit, and also one written with a capital (a headline's 'Million')."""
    m = re.match(r"\s?(thousand|million|billion|trillion)", text[t.end: t.end + 12], re.I)
    return e22.UNITS[m.group(1).lower()] if m and not t.m["unit"] else e65.unit_of(t)


def is_id(t: e22.Tok, text: str) -> bool:
    return not (t.m["cur"] or t.m["cur0"] or t.m["unit"] or t.m["pct"]) and e65.is_identifier(t, text)


def segments(doc: e22.Doc) -> list[dict]:
    """Table rows cut where a new heading (a duration, or two years) stands between them."""
    out: list[dict] = []
    last = None
    for r in sorted(doc.rows):
        gap = doc.lines[max(0, r - 10) if last is None else max(last + 1, r - 10): r]
        new = last is None or doc.block_of[r] != doc.block_of[last] or any(DUR.search(x) or len(re.findall(r"\b20[12]\d\b", x)) >= 2 for x in gap)
        if new:
            years = next(([int(y) for y in re.findall(r"\b20[12]\d\b", x)] for x in reversed(gap) if len(re.findall(r"\b20[12]\d\b", x)) >= 2), [])
            out.append({"rows": [], "head": " ".join(gap), "years": years})
        out[-1]["rows"].append(r)
        last = r
    return out


def cells_of(doc: e22.Doc, r: int) -> list[e22.Tok]:
    return [t for t in doc.rows[r][1] if t.kind in e22.LEVELISH and id(t) not in doc.change_ids]


def near(t: e22.Tok, s: float, x: float | None) -> bool:
    return bool(x) and t.digits >= 3 and abs(abs(t.value) * s - abs(x)) <= max(e22.tol(t) * s, 1e-9)


def roles_of(doc: e22.Doc, rev: float, prior: float) -> tuple[dict[int, str], float]:
    """Per table cell: Q (this quarter), Y (current year to date), P (any other period); and the quarter's share of the year to date."""
    segs = segments(doc)
    groups: dict[tuple[int, int], list[int]] = collections.defaultdict(list)
    for k, sg in enumerate(segs):
        for r in sg["rows"]:
            n = len(cells_of(doc, r))
            if n:
                groups[(k, n)].append(r)
    roles: dict[tuple[int, int], list[str]] = {}
    shares = []
    for (k, n), rows in groups.items():  # 1. a row that prints this quarter's and the year-ago quarter's revenue
        head = segs[k]["head"]
        longer = re.search(r"\b(?:six|nine|twelve|6|9|12)[\s-]+months|twenty-six|thirty-nine|fifty-|\b(?:26|39|52|53)[\s-]+weeks|year[s]?[\s-]+(?:ended|to[\s-]date)|full[\s-]year|fiscal year|YTD", head, re.I)
        for r in rows:
            v = cells_of(doc, r)
            hit = next(((q, p) for s in (1e6, 1e3, 1.0, 1e9) for q, t in enumerate(v) if near(t, s, rev) for p, u in enumerate(v) if p != q and near(u, s, prior)), None)
            if not hit:
                continue
            q, p = hit
            ro = ["P"] * n
            same = [c for c, t in enumerate(v) if any(near(t, s, rev) for s in (1e6, 1e3, 1.0, 1e9))]
            for c in (range(min(same), max(same) + 1) if p > max(same) or p < min(same) else same):
                ro[c] = "Q"  # reported, adjustments and adjusted figures of the quarter side by side
            rest = [c for c in range(n) if c not in hit and ro[c] == "P"]
            step = 1 if p > q else -1
            for c in rest:
                if (longer or n == 4) and c + step in rest and c > max(q, p) - (step < 0) and v[c].value > 1.2 * v[q].value:
                    ro[c] = "Y"
                    shares.append(v[q].value / v[c].value)
                    break
            roles[(k, n)] = ro
            break
    for (k, n), rows in groups.items():  # 2. the heading: durations and years
        ys, head = segs[k]["years"], segs[k]["head"]
        if (k, n) in roles or len(ys) != n or BALANCE.search(" ".join(doc.rows[r][0] for r in segs[k]["rows"][:12]) + head):
            continue
        short = re.search(r"\b(?:three|3)[\s-]+months|thirteen|fourteen|\b1[2-7][\s-]+weeks|quarter|\bQ[1-4]\b|\b[1-4]Q\b", head, re.I)
        long_ = re.search(r"\b(?:six|nine|twelve|6|9|12)[\s-]+months|\b(?:26|39|52|53)[\s-]+weeks|years?[\s-]+ended|full[\s-]year|year[\s-]to[\s-]date|YTD", head, re.I)
        cur = [c for c, y in enumerate(ys) if y == max(ys)]
        ro = ["P"] * n
        if short and long_ and len(cur) == 2:
            ro[cur[0]], ro[cur[1]] = "Q", "Y"
        elif short and not long_ and len(cur) == 1:
            ro[cur[0]] = "Q"
        elif long_ and not short and len(cur) == 1:
            ro[cur[0]] = "Y"
        else:
            continue
        roles[(k, n)] = ro
    for _ in range(4):  # 3. columns whose values are known from tables already read
        known: dict[float, set[str]] = collections.defaultdict(set)
        for (k, n), ro in roles.items():
            for r in groups[(k, n)]:
                for t, x in zip(cells_of(doc, r), ro):
                    if t.digits >= 4 and t.kind == "level":
                        known[abs(t.value)].add(x)
        known = {v: next(iter(x)) for v, x in known.items() if len(x) == 1}
        done = len(roles)
        for (k, n), rows in groups.items():
            if (k, n) in roles:
                continue
            votes = [collections.Counter() for _ in range(n)]
            for r in rows:
                v = cells_of(doc, r)
                for c, t in enumerate(v):
                    x = "Q" if t.digits >= 4 and any(near(t, s, rev) for s in (1e6, 1e3, 1.0)) else known.get(abs(t.value)) if t.digits >= 4 else None
                    if x:
                        votes[c][x] += 1
                        if x == "Q" and c >= 2:  # parts printed side by side: the cells before it that sum to it
                            for a0 in range(c - 1):
                                if abs(sum(u.value for u in v[a0:c]) - t.value) <= e22.tol(t) * (c - a0 + 1):
                                    for d in range(a0, c):
                                        votes[d]["Q"] += 1
                                    break
            ro = [(v.most_common(1)[0][0] if v and v.most_common(1)[0][1] * 3 >= 2 * sum(v.values()) else "?") for v in votes]
            if "Q" in ro or "Y" in ro:
                roles[(k, n)] = [x if x != "?" else "P" for x in ro]
        if len(roles) == done:
            break
    out = {}
    for (k, n), ro in roles.items():
        for r in groups[(k, n)]:
            for t, x in zip(cells_of(doc, r), ro):
                out[id(t)] = x
    edge = lambda t: t.end - doc.starts[t.line] - (1 if t.m["close"] else 0)  # noqa: E731
    for k, sg in enumerate(segs):
        ends = [(edge(t), out[id(t)]) for r in sg["rows"] for t in doc.rows[r][1] if id(t) in out]
        for r in sg["rows"] if ends else []:
            for t in doc.rows[r][1]:
                if id(t) in out or t.m["pct"] or t.m["pct_after"] or id(t) in doc.change_ids:
                    continue
                close = collections.Counter(x for e, x in ends if abs(e - edge(t)) <= 2)
                if close and (len(close) == 1 or close.most_common(1)[0][1] >= 3 * close.most_common(2)[1][1]):
                    out[id(t)] = close.most_common(1)[0][0]
        sheet = [r for r in sg["rows"] if SHEET.search(doc.rows[r][0])]
        if sheet:
            has_rev = [r for r in sg["rows"] if r < sheet[0] and REV.search(doc.rows[r][0])]
            top = next((r for r in sg["rows"] if r > (has_rev[-1] if has_rev else -1) and SHEET_TOP.search(doc.rows[r][0])), sheet[0]) if has_rev else sg["rows"][0]
            for r in sg["rows"]:
                if min(top, sheet[0]) <= r <= (sheet[-1] if has_rev else sg["rows"][-1]):
                    out.update({id(t): "P" for t in doc.rows[r][1] if id(t) in out})
    return out, statistics.median(shares) if shares else 0.33


def move_release(text: str, year: int, rev: float, prior: float, dr: dict) -> tuple[str, dict]:
    """The release with the current quarter's flows scaled and its growth rates moved."""
    f = 1 + dr["d"]
    rec: collections.Counter = collections.Counter()
    if not dr["d"]:
        return text, {}
    doc = Doc(text, year)
    role, w = roles_of(doc, rev, prior)
    fy = 1 + dr["d"] * w
    factor = {"Q": f, "Y": fy, "P": 1.0}
    grow = lambda g, k: ((1 + g / 100) * k - 1) * 100  # noqa: E731
    fac: dict[int, float] = {}
    of_shares = {x for r, (_, parts) in doc.derived.items() if e22.SHARES.search(doc.rows[r][0]) for x in parts}
    for r, (label, cells) in doc.rows.items():
        still = r in of_shares or re.search(r"\bshares\b|employees|\bstores\b|margin\s*%|tax rate|\bratio\b", label, re.I) or BALANCE.search(label) or re.search(r"dividends? (?:declared|paid)? ?per|\bcash and\b", label, re.I)
        for t in cells:
            x = role.get(id(t))
            if x:
                fac[id(t)] = 1.0 if still or t.kind == "shares" else factor[x]
                if fac[id(t)] != 1.0:
                    t.new = t.value * fac[id(t)]
                    rec[f"table_{x}"] += 1
            elif t.kind == "level" and t.digits >= 4 and any(near(t, s, rev) for s in (1e6, 1e3, 1.0)):
                fac[id(t)], t.new = f, t.value * f
                rec["table_revenue_alone"] += 1
    now = lambda t: t.new if t.new is not None else t.value  # noqa: E731
    linked_cols = set()
    seg_of = {r: k for k, sg in enumerate(segments(doc)) for r in sg["rows"]}
    for t, r, a, b in doc.growth:  # growth printed in tables, with its two cells
        ca, cb = doc.rows[r][1][a], doc.rows[r][1][b]
        linked_cols.add((seg_of[r], len(doc.rows[r][1]), t.col, fac.get(id(ca), 1.0)))
        if (ca.new is not None or cb.new is not None) and cb.value:
            t.new = (now(ca) / now(cb) - 1) * 100 * (1 if cb.value > 0 else -1)
            rec["table_growth"] += 1
    for t, r, a, b in doc.change:
        ca, cb = doc.rows[r][1][a], doc.rows[r][1][b]
        if ca.new is not None or cb.new is not None:
            t.new = now(ca) - now(cb)
            rec["table_change"] += 1
    rel_growth = [(t, doc.rows[r][1][a], doc.rows[r][1][b]) for t, r, a, b in doc.growth]
    linked = {id(x[0]) for x in rel_growth}
    cols = {(k, n, c): x for k, n, c, x in linked_cols}
    for r, (label, cells) in doc.rows.items():  # EXP-0022 links the first pair only: test each rate against each pair
        for t in cells:
            if id(t) in linked or t.kind != "pct" or not t.value:
                continue
            left = [u for u in cells if u.col < t.col and id(u) in fac]
            for ca, cb in sorted(((u, v) for u in left for v in left if u is not v and v.value and role.get(id(v)) == "P" and role.get(id(u)) in ("Q", "Y")), key=lambda x: -x[0].col - x[1].col):
                if abs(abs((ca.value / cb.value - 1) * 100) - abs(t.value)) <= e22.tol(t) * 1.02 + 100 * e22.tol(ca) / abs(cb.value) + 100 * abs(ca.value) * e22.tol(cb) / cb.value ** 2:
                    x = (now(ca) / now(cb) - 1) * 100 * (1 if cb.value > 0 else -1)
                    t.new = x if t.value * (ca.value / cb.value - 1) * (1 if cb.value > 0 else -1) > 0 else -x
                    cols[(seg_of[r], len(cells), t.col)] = fac[id(ca)]
                    rel_growth.append((t, ca, cb))
                    linked.add(id(t))
                    rec["table_growth_pairs"] += 1
                    break
    of_total = {(seg_of[r], len(cells), t.col) for r, (label, cells) in doc.rows.items() for t in cells if t.kind == "pct" and t.value == 100}
    g100 = 100 * (rev / prior - 1)
    for r, (label, cells) in doc.rows.items():  # other rates in, or right after, a column of growth rates (constant currency, organic)
        is_rev = any(near(t, s, rev) for t in cells for s in (1e6, 1e3, 1.0) if t.digits >= 4)
        for t in cells:
            if t.new is not None or id(t) in fac or id(t) in linked or NOT_GROWTH.search(label) or COUNT.search(label) or not t.value:
                continue
            key = (seg_of[r], len(cells), t.col)
            x = cols.get(key) or (cols.get((key[0], key[1], t.col - 1)) if t.col else None)
            if x and x != 1.0 and t.kind == "pct" and key not in of_total:
                t.new = grow(t.value, x)
                rec["table_growth_unlinked"] += 1
            elif is_rev and t.kind != "pct" and abs(t.value) < 100 and abs(abs(t.value) - abs(g100)) <= e22.tol(t) * 1.01:
                y = grow(g100, f)
                t.new = y if t.value * g100 > 0 else abs(y)
                rec["table_growth_by_value"] += 1
    rates: dict[tuple[float, int], set[float]] = collections.defaultdict(set)  # a rate in prose that stands in a table takes the table's new value
    for t, ca, cb in rel_growth:
        rates[(abs(t.value), t.dec)].add(round(now(t) if t.value > 0 else -now(t), t.dec))
    index = []  # table values at absolute scale with their factor
    for r, (label, cells) in doc.rows.items():
        s = e22.table_scale(doc, r)
        for t in cells:
            if t.kind in ("level", "per_share") and id(t) in fac and t.value:
                index.append((t.kind, abs(t.value) * (s if t.kind == "level" else 1), e22.tol(t) * (s if t.kind == "level" else 1), fac[id(t)]))
    verbs: list[tuple[int, int, str]] = []
    bounds = e65.boundaries(text)[1] + [len(text)]
    import bisect
    for t in doc.toks:  # prose
        if t.row is not None or t.new is not None or t.kind == "year" or is_id(t, text):
            continue
        k = bisect.bisect_right(bounds, t.start)
        lo, hi = bounds[k - 1] if k else 0, bounds[min(k, len(bounds) - 1)]
        sent, before = text[lo:hi], text[lo:t.start]
        if t.kind in ("level", "per_share"):
            unit = unit_after(t, text)
            a, tl = abs(t.value) * unit, e22.tol(t) * unit
            fs = {round(x[3], 9) for x in index if x[0] == t.kind and abs(x[1] - a) <= tl + x[2]} if t.digits >= 2 else set()
            if len(fs) == 1:
                k1 = fs.pop()
                rec["prose_matched"] += 1
            elif abs(a - abs(rev)) <= max(tl, 0.0006 * abs(rev)):
                k1 = f
                rec["prose_is_revenue"] += 1
            elif FORWARD.search(sent):
                k1 = 1 + dr["guidance_shift"] / 100 if dr["guidance_shift"] and REV.search(sent) and t.kind == "level" else 1.0
                rec["prose_guidance"] += k1 != 1.0
            elif PRIOR.search(before[-70:]) or not re.search(r"quarter", sent, re.I) or STOCK.search(sent):
                k1 = 1.0
            else:
                k1 = fy if LONGER.search(sent) else f
                rec["prose_by_context"] += 1
            if k1 != 1.0:
                t.new = t.value * k1
        elif t.kind == "pct" and t.value and not NOT_GROWTH.search(text[max(lo, t.start - 45): min(hi, t.end + 30)]) and not COUNT.search(text[max(lo, t.start - 70): min(hi, t.end + 25)]) and not SEQ.search(sent):
            if FORWARD.search(sent):
                if dr["guidance_shift"] and REV.search(sent):
                    t.new = t.value + dr["guidance_shift"]
                    rec["prose_guidance_pct"] += 1
                continue
            ms = [(m.start() + lo, m.end() + lo, m.group(1)) for m in MOVE.finditer(sent)]
            if not ms:
                continue
            verb = min(ms, key=lambda m: min(abs(m[0] - t.end), abs(t.start - m[1])))
            if min(abs(verb[0] - t.end), abs(t.start - verb[1])) > 200:
                continue
            sign = -1 if verb[2].lower() in DOWN and t.value > 0 else 1
            known = rates.get((abs(t.value), t.dec), set())
            g1 = sign * next(iter(known)) if len(known) == 1 else grow(sign * t.value, fy if LONGER.search(sent) and not re.search(r"quarter", before[-80:], re.I) else f)
            if g1 * sign < 0:
                verbs.append(verb)
                rec["verbs_flipped"] += 1
            t.new = abs(g1) if t.value > 0 else g1
            rec["prose_growth"] += 1
    # numbers and verbs, both on the original offsets
    edits = []
    for t in doc.toks:
        if t.new is not None:
            s = e22.render_number(t)
            if s != t.raw:
                edits.append((t.start, t.end, s))
    for a, b, word in set(verbs):
        new = FLIP[word.lower()]
        edits.append((a, b, new.capitalize() if word[0].isupper() else new))
    edits.sort()
    parts, pos = [], 0
    for a, b, s in edits:
        if a < pos:
            continue
        parts += [text[pos:a], s]
        pos = b
    return "".join(parts) + text[pos:], dict(rec)


def accept(orig: str, text: str, year: int, rev: float, g: float, dr: dict) -> dict:
    """Does the scenario text still print the true quarter, at a precision that tells it from the scenario's?"""
    f = 1 + dr["d"]
    doc = Doc(text, year)
    kept = printed = 0
    for t in doc.toks:
        if t.kind not in ("level", "other") or t.digits < 2:
            continue
        for s in {1e6, 1e3, 1.0} if t.row is not None else {unit_after(t, text), 1e6 if t.digits >= 4 else 1.0}:
            tl = e22.tol(t) * s
            old, new = abs(abs(t.value) * s - rev) <= tl, abs(abs(t.value) * s - rev * f) <= tl * 1.01
            if t.digits >= 3 and new:  # a rounding to two digits does not show the quarter
                printed += 1
            if old and not new and (t.digits >= 4 or t.m["unit"] or t.m["cur"] or t.m["cur0"]):
                kept += 1
    g1 = 100 * ((1 + g) * f - 1)
    split = lambda x: re.split(r"(?<=[.;:])\s+|\n", x)  # noqa: E731
    letters = lambda x: re.sub(r"[^A-Za-z]", "", x)  # noqa: E731
    was = collections.defaultdict(str)
    for s in split(orig):
        was[letters(s)] += " " + s
    stale = 0
    for s in split(text):
        if REV.search(s) and not FORWARD.search(s) and MOVE.search(s) and not SEQ.search(s) and not LONGER.search(s):
            for d in (0, 1):
                x, y = f"{abs(100 * g):.{d}f}", f"{abs(g1):.{d}f}"
                rx = rf"(?<!cost of )(?<!costs of )\b(?:revenues?|sales)\b[^,;%]{{0,80}}(?<![\d.]){re.escape(x)}\s?(?:%|percent)"
                stale += x != y and bool(re.search(rx, s, re.I)) and bool(re.search(rx, was[letters(s)], re.I))  # unmoved, not moved onto it
    return {"true_revenue_printed": kept, "scenario_revenue_printed": printed, "sentences_with_true_growth": stale, "ok": not kept and printed > 0 and stale == 0}


def relations(text: str, year: int, rev: float, prior: float) -> list[tuple]:
    """Relations that hold in the true release, as token numbers: sums and differences of rows, and growth rates with their two amounts."""
    doc = Doc(text, year)
    role, _ = roles_of(doc, rev, prior)
    n = {id(t): k for k, t in enumerate(doc.toks)}
    out = []
    for r, (kind, parts) in doc.derived.items():
        vs = [doc.vec(x) for x in (r, *parts)]
        for c in range(min(map(len, vs))):
            whole, *rest = [v[c] for v in vs]
            y = sum(t.value for t in rest) if kind == "sum" else rest[0].value - sum(t.value for t in rest[1:])
            if abs(y - whole.value) <= e22.tol(whole) * (len(rest) + 1):
                out.append((kind, n[id(whole)], [n[id(t)] for t in rest]))
    for r, (label, cells) in doc.rows.items():
        for t in cells:
            if t.kind != "pct" or not t.value or not (t.m["pct"] or t.m["pct_after"]):
                continue
            left = [u for u in cells if u.col < t.col and role.get(id(u))]
            for u, v in ((u, v) for u in reversed(left) for v in left if role[id(u)] in ("Q", "Y") and role[id(v)] == "P" and v.value > 0):
                if abs(abs((u.value / v.value - 1) * 100) - abs(t.value)) <= e22.tol(t) * 1.02:
                    out.append(("growth", n[id(t)], [n[id(u)], n[id(v)]]))
                    break
    return out


def echoes(text: str, year: int, rev: float, prior: float) -> list[tuple[int, float, list[tuple[int, float]]]]:
    """Amounts in prose that stand in a table of the true release: token, unit, and the table tokens with their scale."""
    doc = Doc(text, year)
    role, _ = roles_of(doc, rev, prior)
    n = {id(t): k for k, t in enumerate(doc.toks)}
    cells = [(t, e22.table_scale(doc, r) if t.kind == "level" else 1.0) for r, (_, cs) in doc.rows.items() for t in cs if role.get(id(t)) and t.digits >= 3 and t.kind in ("level", "per_share")]
    out = []
    for t in doc.toks:
        if t.row is None and t.digits >= 3 and t.kind in ("level", "per_share"):
            u = unit_after(t, text)
            hit = [(n[id(c)], s) for c, s in cells if c.kind == t.kind and abs(abs(t.value) * u - abs(c.value) * s) <= e22.tol(t) * u + e22.tol(c) * s]
            if hit:
                out.append((n[id(t)], u, hit))
    return out


def echo_holds(text: str, year: int, ech: list[tuple], n_true: int) -> tuple[int, int] | None:
    toks = e22.Doc(text, year).toks
    if len(toks) != n_true:
        return None
    ok = sum(any(abs(abs(toks[w].value) * u - abs(toks[c].value) * s) <= 1.5 * (e22.tol(toks[w]) * u + e22.tol(toks[c]) * s) for c, s in hit) for w, u, hit in ech)
    return ok, len(ech)


def holds(text: str, year: int, rels: list[tuple], n_true: int) -> tuple[int, int] | None:
    """How many of them hold in a scenario's final text (None when its numbers do not line up with the true release)."""
    toks = e22.Doc(text, year).toks
    if len(toks) != n_true:
        return None
    ok = 0
    for kind, w, rest in rels:
        t, rs = toks[w], [toks[k] for k in rest]
        if kind == "growth":
            y = abs((rs[0].value / rs[1].value - 1) * 100) if rs[1].value else 0.0
            slack = e22.tol(t) * 1.1 + 100 * (e22.tol(rs[0]) + e22.tol(rs[1]) * abs(rs[0].value / (rs[1].value or 1))) / abs(rs[1].value or 1)
            ok += abs(y - abs(t.value)) <= slack
        else:
            y = sum(x.value for x in rs) if kind == "sum" else rs[0].value - sum(x.value for x in rs[1:])
            ok += abs(y - t.value) <= e22.tol(t) + sum(map(e22.tol, rs))
    return ok, len(rels)


# ---------------------------------------------------------------------------------------------


def material() -> tuple[dict, dict, list, dict, dict]:
    key = {k["i"]: k for k in e26.load(e36.OUT / "key.jsonl")}
    built = {int(i): b for i, b in json.loads((e36.OUT / "built.json").read_text(encoding="utf-8")).items()}
    lines, eps = e36.pool()
    return key, built, eps, lines, e22.load_series()


def scenarios(ep: dict, built: dict, eps: list, lines: dict, series: dict) -> list[dict] | None:
    ser = series.get(ep["cik"], [])
    cur = next((r for r in ser if r["end"] == ep["quarter_end"]), None)
    raw = e22.text_path(ep).read_text(encoding="utf-8")
    rel = e22.clean(raw)
    if not cur or cur.get("g") is None or not any(t.digits >= 3 and t.kind in ("level", "pct") and any(near(t, s, cur["rev"]) for s in (1e6, 1e3, 1.0, 1e9)) for t in Doc(rel, int(ep["quarter_end"][:4])).toks if t.row is not None):
        return None  # the quarter's revenue as filed stands in no table: no anchor
    form = built[ep["i"]]["form"]
    has_g = bool(form) and any(form.get(f"{t}_guidance_growth_{e}") is not None for t in ("next_quarter", "full_year") for e in ("low", "high"))
    out = []
    year = int(ep["quarter_end"][:4])
    rels, n_true = relations(rel, year, cur["rev"], cur["rev_prior"]), len(e22.Doc(rel, year).toks)
    ech = echoes(rel, year, cur["rev"], cur["rev_prior"])
    for dr in draws(ep, cur["g"], has_g):
        moved, rec = move_release(rel, year, cur["rev"], cur["rev_prior"], dr)
        text, _ = e65.noise_view(moved, year, SEED + dr["s"] + zlib.crc32(ep["accession"].encode()) % 100_000)
        out.append({**dr, "g_true": cur["g"], "g_scenario": (1 + cur["g"]) * (1 + dr["d"]) - 1, "text": text, "facts": moved_facts(ep, ser, lines, eps, form, rel, dr),
                    "figures": key_figures(ep, ser, lines, dr), "moves": rec, "holds": holds(text, year, rels, n_true), "holds_before_noise": holds(moved, year, rels, n_true),
                    "echo": echo_holds(text, year, ech, n_true), "echo_before_noise": echo_holds(moved, year, ech, n_true),
                    "accept": accept(rel, moved, year, cur["rev"], cur["g"], dr) if dr["s"] else {"ok": True}})
    return out


def check(a: argparse.Namespace) -> None:
    """The 24 episodes the engine was written on (registered draw), or with --rest every other episode of EXP-0036: the result for the record."""
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    key, built, eps, lines, series = material()
    rng = random.Random(SEED)
    pick = rng.sample([k for k in key.values() if k["group"] == "old"], 12) + rng.sample([k for k in key.values() if k["group"] == "clean"], 12)
    if a.rest:
        dev = {k["i"] for k in pick}
        pick = [k for k in key.values() if k["i"] not in dev]
    rows, none = [], 0
    tot: collections.Counter = collections.Counter()
    cons = {"S0": collections.Counter(), "S1-S3": collections.Counter()}
    for ep in pick:
        sc = scenarios(ep, built, eps, lines, series)
        if sc is None:
            none += 1
            continue
        for s in sc:
            side = "S0" if s["s"] == 0 else "S1-S3"
            if s["holds"] is None:
                cons[side]["not_aligned"] += 1
            else:
                cons[side]["hold"] += s["holds"][0]
                cons[side]["of"] += s["holds"][1]
                cons[side]["hold_before_noise"] += s["holds_before_noise"][0]
                cons[side]["echo"] += s["echo"][0]
                cons[side]["echo_before_noise"] += s["echo_before_noise"][0]
                cons[side]["echo_of"] += s["echo"][1]
        for s in sc[1:]:
            tot.update(s["moves"])
            rows.append({"i": ep["i"], "group": ep["group"], "s": s["s"], "band": s["band"], "shift": round(s["shift"], 2), "realised": round(100 * (s["g_scenario"] - s["g_true"]), 2),
                         "guidance_shift": round(s["guidance_shift"], 2), "holds": s["holds"], **s["accept"]})
    rep = {"episodes": len(pick), "no_anchor": none, "scenario_texts": len(rows), "accepted": sum(r["ok"] for r in rows), "accepted_by_group": {g: [sum(r["ok"] for r in rows if r["group"] == g), sum(r["group"] == g for r in rows)] for g in ("old", "clean")},
           "episodes_all_accepted": sum(all(r["ok"] for r in rows if r["i"] == i) for i in {r["i"] for r in rows}),
           "true_revenue_still_printed": sum(r["true_revenue_printed"] > 0 for r in rows), "scenario_revenue_missing": sum(not r["scenario_revenue_printed"] for r in rows),
           "texts_with_true_growth": sum(r["sentences_with_true_growth"] > 0 for r in rows),
           "max_shift_error": max(abs(r["shift"] - r["realised"]) for r in rows), "up": sum(r["shift"] > 0 for r in rows), "down": sum(r["shift"] < 0 for r in rows),
           "with_guidance_move": sum(r["guidance_shift"] != 0 for r in rows), "relations_that_hold": {k: {**v, "share": round(v["hold"] / max(1, v["of"]), 4), "echo_share": round(v["echo"] / max(1, v["echo_of"]), 4)} for k, v in cons.items()}, "moves": dict(tot)}
    (OUT / ("check_rest.json" if a.rest else "check.json")).write_text(json.dumps({"summary": rep, "rows": rows}, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    import difflib
    key, built, eps, lines, series = material()
    sc = scenarios(key[a.i], built, eps, lines, series)
    if sc is None:
        sys.exit("no anchor for this episode")
    rel = e36.release_text(key[a.i])
    for s in sc[1:a.n + 1]:
        print(f"\n=== S{s['s']} {s['band']} shift {s['shift']:+.2f} points, guidance {s['guidance_shift']:+.2f}; growth {100 * s['g_true']:.1f}% -> {100 * s['g_scenario']:.1f}% {s['accept']}")
        print(s["facts"].splitlines()[0], "\n" + s["figures"])
        moved, _ = move_release(rel, int(key[a.i]["quarter_end"][:4]), next(r["rev"] for r in series[key[a.i]["cik"]] if r["end"] == key[a.i]["quarter_end"]),
                                next(r["rev_prior"] for r in series[key[a.i]["cik"]] if r["end"] == key[a.i]["quarter_end"]), s)
        for line in [x for x in difflib.unified_diff(rel.splitlines(), moved.splitlines(), lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---")][:a.lines]:
            print(re.sub(r"\s{3,}", "   ", line)[:230])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--rest", action="store_true")
    c.set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--i", type=int, required=True)
    s.add_argument("--n", type=int, default=1)
    s.add_argument("--lines", type=int, default=30)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
