"""EXP-0124: base blinding v2.2, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0124 (2026-12-07). EXP-0068 coded
core line items and common words as segments and amounts as products. This rebuilds the base views
from the raw releases with EXP-0120's noise, EXP-0066's scaling, periods and names, and a code map
that takes neither accounting words nor amounts. Writes s2/exp0124/views/{episode}.txt. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0124_s2_base_blinding_v22.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0124_s2_base_blinding_v22.py show --episode 33
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import random
import re
import string
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0065_s2_noise_engine_v2 as e65  # noqa: E402
import exp0066_s2_base_blinding_v2 as e66  # noqa: E402
import exp0068_s2_base_blinding_v21 as e68  # noqa: E402
import exp0069_s2_scenario_engine as e69  # noqa: E402
import exp0120_s2_noise_engine_v3 as e120  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0124"
SEED = 20261210

ACCOUNT = re.compile(r"\b(?:adjusted|ebit\w*|oibda|income|revenues?|sales|profits?|margins?|expenses?|tax(?:es)?|amorti[sz]ation|depreciation|depletion|charges?|costs?|ratio|loss(?:es)?|earnings|eps|"
                     r"shares?|compensation|adjustments?|totals?|tables?|years?|impact|cash|interest|expenditures?|gains?|provision|benefits?|eliminations?|items?|currency|activities|affiliates?|"
                     r"reportable|segments?|net|gaap|company|name|person|product|nm|diluted|weighted|long-lived|stock|stock-based|transactions?|acquisitions?|acquisition-related|unrealized|effective|"
                     r"organic|growth|change|other|corporate|investments?|facilities|environmental|composite|quarters?|months?|reported|consolidated|operating|operations|average|number|percent(?:age)?|"
                     r"assets?|liabilities|equity|debt|volumes?|prices?|backlog|orders?|bookings|crude|distillates|oils?|reconciliation|results|summary|highlights|data|metrics?|guidance|outlook)\b", re.I)
COMMON = {w.lower() for w in e68.STOP_BEFORE} | {"key", "business", "businesses", "services", "service", "technologies", "technology", "sales", "more", "irr", "reportable", "both", "two", "three", "four", "five",
                                                 "new", "each", "core", "primary", "main", "same", "such", "certain", "for", "in", "by", "within", "and", "as", "while", "with", "from", "on", "at", "excluding", "including", "americas'"}
NOT_PRODUCT = re.compile(r"^(?:\$?\d+(?:\.\d+)?(?:MM|M|B|K|BN|T)\d*|\d+-(?:Year|Month|Day|Week|Way|Special|K|Q)\w*|[T\d]+(?:-\d+)*-Year|20\d\d[EFAP]|A-\d|AT1|CET1|T1C|T[12]|EPS\d|EBITDA?\d|NM\d|[A-Z]{5,}\d|45[QXZ]|EX-\d+|"
                         r"T-\d+-\d+|COVID-19\S*|SARS-CoV-2|CO2e?|NH3|24-\w+|F-20\d\d|\d+Q\d*|\d+X|H[12]-\d+)$")
PERIOD_CODE = re.compile(r"(?<![\w\[-])(?:F?Q[1-4]-\d\d|[1-4]Q(?:FY)?['’]?\d\d|FY['’]?\d\d|20\d\d[EFAP])(?![\w\]-])")
NOT_PAIR = {"Announces", "Closed", "Grows", "Results", "Other", "Two", "Codification", "Permit", "Tranche", "Version", "Decision", "Topic", "Subtopic", "Earned", "Opened", "Reports", "Added", "Delivered", "Returned",
            "Fortune", "Russell", "Act", "Title", "Regulation", "Non", "Adjusted", "Ended", "Ending", "May", "Basel", "Fiscal", "Remaining", "Between", "Between", "Within", "Around", "Through", "Since", "From", "Only"}


FIN_WORDS = set("""attributable continuing discontinued noncontrolling redeemable interests shareholders stockholders shareowners common before after per basic cost goods sold selling general administrative
research development free flow capital return ended months three six nine twelve first second third fourth quarter full fiscal comparable same store constant dollar dollars basis points point less plus
of to from in for the and on by or with a an as at non total measures measure financial statements statement balance sheet sheets condensed unaudited comprehensive accumulated retained paid-in treasury
current long-term short-term receivable receivables payable inventories inventory property plant equipment goodwill intangible intangibles deferred accrued lease leases right-of-use restricted provided used
financing investing supplemental disclosure dividends declared dilution assuming weighted-average outstanding gross attributed excluding including special significant pre-tax after-tax pretax rate margin
profitability performance key underlying core information schedule notes amounts millions thousands billions except percentages favorable unfavorable increase decrease versus prior""".split())


ACRONYMS = set("EPS GAAP NON-GAAP EBITDA EBIT OIBDA ROE ROA ROIC ROTCE NIM NII FFO AFFO NOI SG&A G&A R&D D&A PP&E FCF AUM ARR RPO DSO TSR CET MCR MLR NOTE NOTES TOTAL LESS PLUS ADD".split())


def accounting(phrase: str) -> bool:
    """A phrase made of accounting and common words only ("Net Revenue", "Operating Profit"): no name, whoever prints it in capitals."""
    return all(ACCOUNT.fullmatch(w) or w.lower() in FIN_WORDS or w.lower() in COMMON for w in re.findall(r"[A-Za-z][A-Za-z\-]*", phrase))


def code_map(text: str) -> tuple[str, dict]:
    """EXP-0068's map with its candidates filtered."""
    rare = set(json.loads((e68.OUT / "rare_label_pairs.json").read_text(encoding="utf-8")))
    rec: collections.Counter = collections.Counter()
    segs: list[str] = []

    def add(name: str) -> None:
        name = re.sub(r"\s*\(?\d?\(\w\)$|\d$", "", name.split("\n")[-1].strip()).strip(" :*")
        words = re.findall(r"[\w&’'\-]+", name)
        if (not 3 <= len(name) <= 60 or not name[0].isupper() or "[" in name or ACCOUNT.search(name) or e68.PLACES.match(name) or re.match(r"Company [A-Z]\b", name)
                or all(w.lower().strip("’'-s") in COMMON or w.lower() in COMMON for w in words) or re.search(r"[’']s?$", name)):
            rec["segment_candidates_refused"] += 1
        elif name not in segs:
            segs.append(name)

    for m in e68.SEG_PROSE.finditer(text):
        name = re.sub(r"^(?:The|Our|Its|Each|Both|All|Two|Three|Four|Five|In|For|Within|By)\s+", "", m.group(1).split("\n")[-1].strip())
        for part in re.split(r",\s*|\s+and\s+", name):
            add(part)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if e68.SEG_HEAD.search(line) and len(line) < 200:
            for j in range(i + 1, min(len(lines), i + 30)):
                rl = e22.row_label(lines[j])
                if rl:
                    add(rl[0])
                elif lines[j].strip() and not re.search(r"\d", lines[j]) and j > i + 3:
                    break
    mp = {name: f"Segment {string.ascii_uppercase[k % 26]}{'' if k < 26 else k // 26}" for k, name in enumerate(segs)}
    rec["segments"] = len(segs)
    prods: list[str] = []
    for m in e68.MODEL.finditer(text):
        tok, before = m.group(0), text[max(0, m.start() - 12): m.start()]
        if (e68.NOT_MODEL.match(tok) or NOT_PRODUCT.match(tok) or PERIOD_CODE.fullmatch(tok) or tok.isdigit() or len(tok) < 3 or re.search(r"[\[$.,\d]$", before)
                or re.search(r"\b(?:Section|Rule|Form|Item|Note|Exhibit|Topic|ASC|ASU)\s+$", before)):
            rec["product_candidates_refused"] += 1
        elif tok not in prods:
            prods.append(tok)
    for m in re.finditer(r"(?<!\[)\b([A-Z][a-z]{2,})\s(\d{1,4})\b(?![.,]\d)(?!\])(?!\s?(?:%|percent|million|billion|thousand|basis|months?|years?|days?))", text):
        w, num = m.groups()
        if w in e66.GENERIC_BEFORE or w in e68.STOP_BEFORE or w in NOT_PAIR or re.fullmatch(e22.MONTHS.replace("\\.", ""), w) or 1900 <= int(num) <= 2100 or int(num) < 100:
            continue
        if f"{w} {num}" not in prods:
            prods.append(f"{w} {num}")
    for k, p in enumerate(prods):
        mp.setdefault(p, f"Product {k + 1}")
    rec["products"] = len(prods)
    used: collections.Counter = collections.Counter()
    for line in lines:  # line items with a word pair that one or two companies use, as EXP-0068
        rl = e22.row_label(line)
        if not rl:
            continue
        label = rl[0].strip()
        if label in mp or label.startswith("[") or e68.CORE.search(label) or not (e68.bigrams(label) & rare):
            continue
        low = label.lower()
        classes = {g for key, g in e68.GENERIC if key in low}
        mixed = re.search(r"\b(?:advance|deferred|unearned|allowance|prepaid|accrued)\b", low)
        new = ("Other item" if classes or mixed else None) if len(classes) > 1 or mixed else next(iter(classes), None)
        if new:
            used[new] += 1
            mp[label] = new if used[new] == 1 else f"{new} ({used[new]})"
            rec["line_items_renamed"] += 1
    s = text
    for name in sorted(mp, key=len, reverse=True):
        s, n = re.subn(rf"(?<![\w\[]){re.escape(name)}(?![\w\]])", mp[name], s)
        rec["replaced"] += n
    s, n = PERIOD_CODE.subn("[period]", s)
    rec["period_codes"] = n
    return s, {"counts": dict(rec), "map": mp}


def noised_scaled(rel: str, year: int, rev: float | None, prior: float | None, seed: int) -> tuple[str, dict]:
    """EXP-0120's noise and EXP-0066's hidden scale in one rendering."""
    rng = random.Random(seed)
    f, g = e22.away_from_ten(rng, 0.2, 5.0), e22.away_from_ten(rng, 0.3, 3.0)
    d = rng.uniform(e120.LOW, e120.HIGH) * rng.choice((-1, 1)) if rev and prior else 0.0
    moved = e69.move_release(rel, year, rev, prior, {"d": d, "guidance_shift": 0.0})[0] if d else rel
    small = 1 + rng.uniform(e120.LOW, e120.HIGH) * rng.choice((-1, 1))
    factor = {"level": f, "per_share": g, "shares": f / g, "other": small}
    doc = e69.Doc(moved, year)
    fixed = e120.implied(doc)
    free: dict[tuple[float, int], float] = {}
    n: collections.Counter = collections.Counter()
    for t in doc.toks:
        mark = text_mark(moved, t)
        if mark or t.kind == "year" or e22.is_year(t) or not t.value or e69.is_id(t, moved) or (t.kind == "other" and t.row is None and not e65.noisable_other(t, moved)):
            n["left"] += 1
            continue
        if t.kind == "pct":
            if id(t) in fixed:
                n["pct_implied"] += 1
                continue
            x = abs(t.value) + free.setdefault((abs(t.value), t.dec), rng.uniform(-e65.PCT_BOUND, e65.PCT_BOUND))
            if x > 0:
                t.new = math.copysign(x, t.value)
                while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < 2:
                    t.dec += 1
            n["pct_free"] += 1
            continue
        k = factor[t.kind]
        t.new = t.value * k
        if t.kind == "other":
            dec0 = t.dec
            while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < min(dec0 + 3, 4):
                t.dec += 1
        elif k < 1:
            t.dec += 1  # the release's relative precision, the same for every figure of the kind
        n[t.kind] += 1
    return e22.apply_numbers(doc)[0], {"f": f, "g": g, "d": d, "numbers": dict(n)}


def text_mark(text: str, t: e22.Tok) -> bool:
    return t.row is None and bool(re.fullmatch(r"\(\d{1,2}\)", text[t.start - (text[t.start - 1: t.start] == "("): t.end + (text[t.end: t.end + 1] == ")")].strip()))


def make_view(raw: str, ep: dict, ident: dict, series: list[dict], rare: dict) -> tuple[str, dict]:
    year = int(ep["quarter_end"][:4])
    seed = SEED + zlib.crc32(ep["accession"].encode()) % 1_000_000
    rel = e22.clean(raw)
    cur = next((r for r in series if r["end"] == ep["quarter_end"]), None)
    anchored = bool(cur) and cur.get("g") is not None and any(t.digits >= 3 and t.row is not None and any(e69.near(t, s, cur["rev"]) for s in (1e6, 1e3, 1.0)) for t in e69.Doc(rel, year).toks)
    body, rec = noised_scaled(rel, year, cur["rev"] if anchored else None, cur["rev_prior"] if anchored else None, seed)
    text, rec["periods"] = e66.periods_v2(body, year)
    text, n = re.subn(r"(?m)^(\s*)([A-Z][A-Z&.\- ]{2,}?)(?=\s*[,–—-])", lambda m: f"{m.group(1)}\ue000{m.group(2)}" if m.group(2).strip() in ACRONYMS or accounting(m.group(2)) else m.group(0), text)
    rec["caps_kept"] = n  # EXP-0066 reads capitals before a dash as a dateline's city ("EPS - Diluted")
    own = {x for x in e66.specific_to(ep["cik"]) if not accounting(x)}
    text, nm = e66.names_v2(text, ident, random.Random(seed + 1), rare, own)
    text = text.replace("\ue000", "")
    k = max((int(x) for x in re.findall(r"\[Name (\d+)\]", text)), default=0)
    brands = sorted({x for x in re.findall(r"(?<![\w\[.@/])[a-z]{1,3}[A-Z][A-Za-z]{2,}(?!\w)", text) if not re.match(r"(?:e(?:Commerce|Business|SIM)|mRNA|kWh?|[kMGT]Wh|siRNA|dB|pH|vs)", x)}, key=len, reverse=True)
    for j, b in enumerate(brands, 1):  # eOne, iPhone: a brand written with a small first letter
        text = re.sub(rf"(?<![\w\[]){re.escape(b)}(?!\w)", f"[Name {k + j}]", text)
    rec["brands"] = brands
    text, cm = code_map(text)
    if anchored:  # relations of the true release, at its own rounding (not widened by the scale, so a strict count)
        rec["relations"] = e120.holds(body, year, e69.relations(rel, year, cur["rev"], cur["rev_prior"]), [], e22.Doc(rel, year).toks)
    return text, {**rec, "anchored": anchored, "pseudonym": nm["pseudonym"], "codes": cm["counts"], "map": cm["map"]}


CORE_LINE = re.compile(r"^(?:total )?(?:net )?(?:revenues?|sales)$|^(?:gross (?:profit|margin)|operating (?:income|profit|loss)|income from operations|net (?:income|earnings|loss)|interest expense|income before (?:income )?taxes|"
                       r"cost of (?:sales|revenues?|goods sold)|selling, general and administrative(?: expenses)?|research and development)\b", re.I)


def core_lines(text: str) -> collections.Counter:
    return collections.Counter(re.sub(r"\W+", " ", m.group(0).lower()).strip() for line in text.splitlines() if (r := e22.row_label(line)) and (m := CORE_LINE.match(r[0].strip())))


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    (OUT / "views").mkdir(parents=True, exist_ok=True)
    rare, series, clues = {k: v for k, v in e66.load_rare().items() if not accounting(k)}, e22.load_series(), e66.clue_terms()
    zf = zipfile.ZipFile(e22.BULK)
    rows = []
    for ep in e66.episodes():
        raw = e22.text_path(ep).read_text(encoding="utf-8")
        ident = e22.identity(ep["cik"], zf)
        view, rec = make_view(raw, ep, ident, series.get(ep["cik"], []), rare)
        (OUT / "views" / f"{ep['episode']:03d}.txt").write_text(view, encoding="utf-8")
        rel = e22.clean(raw)
        a, b = core_lines(rel), core_lines(view)
        old = core_lines((e68.OUT / "views" / f"{ep['episode']:03d}.txt").read_text(encoding="utf-8"))
        terms = [t.lower() for t in clues.get(ep["episode"], ())]
        num = lambda s: len(re.findall(r"\d[\d,]*\.?\d*", s))  # noqa: E731
        rows.append({"episode": ep["episode"], "group": ep["group"], "ticker": ep["ticker"], "core_raw": sum(a.values()), "core_lost": sum((a - b).values()), "core_lost_v21": sum((a - old).values()),
                     "lost": dict(a - b), "clues": sum(t in view.lower() for t in terms), "name_left": e22.residual_identity(view, ident)[:5], "years_left": len(re.findall(r"(?<![\d$,.])\b20[12]\d\b(?![\d%,.])", view)),
                     "numbers_raw": num(rel), "numbers_view": num(view), **{k: rec[k] for k in ("anchored", "codes", "map", "brands")}, "relations": rec.get("relations")})
    rep = {"views": len(rows), "anchored": sum(r["anchored"] for r in rows), "core_line_items_raw": sum(r["core_raw"] for r in rows), "lost": sum(r["core_lost"] for r in rows),
           "lost_in_EXP-0068": sum(r["core_lost_v21"] for r in rows), "views_with_loss": [sum(r["core_lost"] > 0 for r in rows), sum(r["core_lost_v21"] > 0 for r in rows)],
           "years_2010_2029_left": sum(r["years_left"] for r in rows), "clue_terms_left": sum(r["clues"] for r in rows), "views_with_a_hidden_name_left": [(r["ticker"], r["name_left"]) for r in rows if r["name_left"]],
           "relations_hold": [sum(r["relations"][k] for r in rows if r["relations"]) for k in ("hold", "of")], "codes": dict(sum((collections.Counter(r["codes"]) for r in rows), collections.Counter()))}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


def show(a: argparse.Namespace) -> None:
    print((OUT / "views" / f"{a.episode:03d}.txt").read_text(encoding="utf-8")[a.start: a.start + a.chars])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, required=True)
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--chars", type=int, default=3000)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
