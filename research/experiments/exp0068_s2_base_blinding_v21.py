"""EXP-0068: base blinding v2.1 of S2 wave 3 — one map for prose and tables (products, segments, line items)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0068 (2026-12-06). After EXP-0066:
products and models become "Product N", segments "Segment A", rare table line items a generic
name of their class (or stay), the same map applied to prose and tables before any rewrite. No model;
test companies are not opened.

    conda run --no-capture-output -n nlab python research/experiments/exp0068_s2_base_blinding_v21.py labels
    conda run --no-capture-output -n nlab python research/experiments/exp0068_s2_base_blinding_v21.py check
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import string
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0066_s2_base_blinding_v2 as e66  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0068"
RARE = 3
MODEL = re.compile(r"(?<![\w\[-])(?=[A-Za-z0-9-]*\d)(?=[A-Za-z0-9-]*[A-Z])[A-Z0-9][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*(?![\w\]-])")
NOT_MODEL = re.compile(r"^(?:10-K|10-Q|8-K|S-\d+|Q[1-4]|[1-4]Q|FY\d*|H[12]|COVID-19|19|T|T[-+]\d+|N\d+|CO2|G\d|5G|4G|3D|2D|K-12|401K|401\(k\)|S&P|P\d|EBITDA\w*"
                       r"|\d+[A-Z][a-z]+.*|[A-Z][a-z]+\d{1,2}|[A-Z]\d)$")  # footnote marks glued to words (1Adjusted, Total1); section numbers are caught by context
STOP_BEFORE = {"The", "A", "An", "This", "That", "These", "Those", "Our", "Its", "Their", "Each", "All", "Some", "Any", "No", "Section", "Sections",
               "Rule", "Rules", "Note", "Notes", "Item", "Items", "Exhibit", "Exhibits", "Table", "Tables", "Page", "Pages", "Form", "Forms",
               "Schedule", "Appendix", "Part", "Chapter", "Article", "Year", "Years", "Total", "Phase", "Level", "Tier", "Class", "Name",
               "Person", "Product", "Segment", "Company", "City", "State", "Step", "Stage", "Line", "Route", "Flight", "Gate", "Suite",
               "Room", "Unit", "Units", "Number", "Group", "Fund", "Funds", "Plan", "Program", "Option", "Box", "Day", "Days", "Week",
               "Weeks", "Month", "Months", "Quarter", "Quarters", "Over", "Under", "About", "Approximately", "Nearly", "Than", "Top"}
SEG_WORD = r"(?:segments?|business segments?|reportable segments?|operating segments?|divisions?|industry groups?|business units?)"
SEG_PROSE = re.compile(r"((?:[A-Z][\w&’'\-]*(?:\s+(?:&|and|of)\s+|\s+)){0,4}[A-Z][\w&’'\-]*)\s+" + SEG_WORD + r"\b")
SEG_HEAD = re.compile(r"\b(?:by\s+)?(?:segment|industry group|division|business unit|reportable segment)s?\b", re.I)
PLACES = re.compile(r"^(?:North|South|Latin|Central|Greater|Western|Eastern|Northern|Southern|Rest of)?\s*(?:America|Americas|Europe|EMEA|Asia(?:\s+Pacific)?|APAC|APJ|LATAM|Africa|Middle East|International|China|Japan|"
                    r"United States|U\.S\.|US|Canada|Mexico|China|Japan|India|Brazil|Germany|France|United Kingdom|UK|Australia|"
                    r"Growth Markets|Rest of World|Other|Corporate.*|Eliminations?.*|Total.*|Consolidated.*|Unallocated.*|All other.*|Intersegment.*)$", re.I)
GENERIC = (("impairment", "Other charges"), ("restructuring", "Other charges"), ("expense", "Other expenses"), ("cost", "Other expenses"),
           ("charge", "Other charges"), ("receivable", "Other receivables"), ("payable", "Other payables"), ("deposit", "Deposits"),
           ("tax", "Other taxes"), ("reserve", "Other reserves"), ("liabilit", "Other liabilities"), ("gain", "Other gains and losses"),
           ("loss", "Other gains and losses"), ("revenue", "Other revenue"), ("sales", "Other revenue"), ("debt", "Other debt"),
           ("investment", "Other investments"), ("asset", "Other assets"))
CORE = re.compile(r"\b(?:total|revenues?|net sales|operating (?:income|loss|profit)|income from operations|(?:earnings|loss|income)\s*/?\s*\(?(?:loss|earnings)?\)?\s*from operations|"
                  r"net (?:income|earnings|loss)|gross (?:profit|margin)|earnings per share|per share|eps|ebitda|cash and cash equivalents|"
                  r"capital expenditures|free cash flow)\b", re.I)


def norm_label(label: str) -> str:
    s = label.lower().translate(str.maketrans(string.punctuation.replace("&", ""), " " * len(string.punctuation.replace("&", ""))))
    return re.sub(r"\s+", " ", re.sub(r"\d+", "", s)).strip()


STRICT = 2  # a label is identifying if one of its word pairs is used in the labels of this many companies or fewer


def bigrams(label: str) -> set[str]:
    w = [x for x in norm_label(label).split() if x not in ("and", "of", "the", "for", "in", "on", "to", "from", "net", "a", "an")]
    return {f"{a} {b}" for a, b in zip(w, w[1:])}


def labels(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    keep = e66.train_dev_ciks()
    by: dict[str, set] = collections.defaultdict(set)
    n = 0
    for d in e22.TEXT_DIRS:
        for p in d.glob("*.txt"):
            cik = p.name.split("_")[0].zfill(10)
            if cik not in keep:
                continue  # test companies are not opened
            n += 1
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                rl = e22.row_label(line)
                if rl:
                    for bg in bigrams(rl[0]):
                        if len(by[bg]) <= STRICT:
                            by[bg].add(cik)
    rare = sorted(k for k, c in by.items() if len(c) <= STRICT)
    (OUT / "rare_label_pairs.json").write_text(json.dumps(rare), encoding="utf-8")
    print(json.dumps({"files": n, "pairs": len(by), "rare": len(rare)}, indent=1))


RARE_LABELS: set = set()


def code_map(text: str) -> tuple[str, dict]:
    """Products, segments and rare line items, one map for the whole text."""
    if not RARE_LABELS:
        RARE_LABELS.update(json.loads((OUT / "rare_label_pairs.json").read_text(encoding="utf-8")))
    rec = collections.Counter()
    mp: dict[str, str] = {}
    # (2) segments: prose before a segment word, and row labels under a segment heading
    segs = []
    for m in SEG_PROSE.finditer(text):
        name = m.group(1).strip()
        name = re.sub(r"^(?:The|Our|Its|Each|Both|All|Two|Three|Four|Five)\s+", "", name)
        for part in re.split(r",\s*|\s+and\s+", name):
            part = part.strip()
            if len(part) >= 3 and not PLACES.match(part) and not part.startswith("[") and part not in segs:
                segs.append(part)
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if SEG_HEAD.search(line) and len(line) < 200:
            for j in range(i + 1, min(len(lines), i + 30)):
                rl = e22.row_label(lines[j])
                if rl:
                    name = rl[0].strip()
                    if 3 <= len(name) <= 60 and name[0].isupper() and not PLACES.match(name) and not name.startswith("[") and name not in segs:
                        segs.append(name)
                elif lines[j].strip() and not re.search(r"\d", lines[j]) and j > i + 3:
                    break  # the table has ended
    for k, name in enumerate(segs):
        mp[name] = f"Segment {string.ascii_uppercase[k % 26]}{'' if k < 26 else k // 26}"
    rec["segments"] = len(segs)
    # (1) products and models
    prods = []
    for m in MODEL.finditer(text):
        tok = m.group(0)
        if NOT_MODEL.match(tok) or tok.isdigit() or len(tok) < 3 or text[max(0, m.start() - 1): m.start()] == "[":
            continue
        if re.search(r"\b(?:Section|Rule|Form|Item|Note|Exhibit)\s+$", text[max(0, m.start() - 12): m.start()]):
            continue
        if tok not in prods:
            prods.append(tok)
    for m in re.finditer(r"(?<!\[)\b([A-Z][a-z]{2,})\s(\d{1,4})\b(?![.,]\d)(?!\])", text):
        w, num = m.group(1), m.group(2)
        if w in e66.GENERIC_BEFORE or w in STOP_BEFORE or re.fullmatch(e22.MONTHS.replace("\\.", ""), w):
            continue
        if 1900 <= int(num) <= 2100:
            continue  # a year, left to the period switch
        full = f"{w} {num}"
        if full not in prods:
            prods.append(full)
    for k, p in enumerate(prods):
        mp.setdefault(p, f"Product {k + 1}")
    rec["products"] = len(prods)
    # (3) line items with a word pair that one or two companies' labels use
    used_names = collections.Counter()
    for line in lines:
        rl = e22.row_label(line)
        if not rl:
            continue
        label = rl[0].strip()
        if label in mp or label.startswith("[") or CORE.search(label) or not (bigrams(label) & RARE_LABELS):
            continue  # core lines are never renamed
        low = label.lower()
        classes = {g for key, g in GENERIC if key in low}
        if len(classes) > 1 or re.search(r"\b(?:advance|deferred|unearned|allowance|prepaid|accrued)\b", low):
            new = "Other item" if classes or re.search(r"\b(?:advance|deferred|unearned|allowance|prepaid|accrued)\b", low) else None
        else:
            new = next(iter(classes), None)
        if new:
            used_names[new] += 1
            mp[label] = new if used_names[new] == 1 else f"{new} ({used_names[new]})"
            rec["line_items_renamed"] += 1
        else:
            rec["line_items_kept"] += 1
    s = text
    for name in sorted(mp, key=len, reverse=True):
        s, n = re.subn(rf"(?<![\w\[]){re.escape(name)}(?![\w\]])", mp[name], s)
        rec["replaced"] += n
    return s, {"counts": dict(rec), "map": mp}


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    clues = e66.clue_terms()
    rows, tot = [], collections.Counter()
    (OUT / "views").mkdir(parents=True, exist_ok=True)

    def is_table(line):
        return e22.row_label(line) is not None or (len(re.findall(r"\d", line)) >= 6 and re.search(r"\s{3,}", line) is not None)

    for ep in e66.episodes():
        v2 = (e66.OUT / "views" / f"{ep['episode']:03d}.txt").read_text(encoding="utf-8")
        v21, rec = code_map(v2)
        (OUT / "views" / f"{ep['episode']:03d}.txt").write_text(v21, encoding="utf-8")
        terms = [t for t in clues.get(ep["episode"], ()) if len(t) >= 3]
        def count(text, tables_only=False):
            if tables_only:
                text = "\n".join(l for l in text.splitlines() if is_table(l))
            low = text.lower()
            return sum(t.lower() in low for t in terms)
        rows.append({"episode": ep["episode"], "ticker": ep.get("ticker"), "clues_v2": count(v2), "clues_v21": count(v21),
                     "clues_v2_tables": count(v2, True), "clues_v21_tables": count(v21, True), "counts": rec["counts"],
                     "map": rec["map"]})
        for k, v in rec["counts"].items():
            tot[k] += v
    rep = {"episodes": len(rows), "clues_v2": sum(r["clues_v2"] for r in rows), "clues_v21": sum(r["clues_v21"] for r in rows),
           "clues_v2_tables": sum(r["clues_v2_tables"] for r in rows), "clues_v21_tables": sum(r["clues_v21_tables"] for r in rows),
           "counts": dict(tot)}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    for r in [x for x in rows if x["ticker"] in ("ACN", "MSFT", "BA", "UAL", "AAPL")][:5]:
        print(r["ticker"], json.dumps(r["map"], ensure_ascii=False)[:900])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("labels").set_defaults(fn=labels)
    sub.add_parser("check").set_defaults(fn=check)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
