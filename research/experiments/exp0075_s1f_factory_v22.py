"""EXP-0075: data factory v2.2, chains that name each figure's period (S1; the heading fix's factory).

`research/design/s1_heading_reading_fix.md` (owner, 2026-12-01: D1 and D2, then pre-register the
fix, H2 with H1). EXP-0059's student reads the period from column position: in the training pool the
current year comes first in 98% of heading lines that carry both years, and the teacher's kept
chains name both years in only 18% of co-movement and 15% of faster-or-slower chains (EXP-0074),
although EXP-0070's BRIEF already asks for "each figure you use with its period".

Everything is EXP-0071's factory (pool, BRIEF, the derived-period method, sampling, checks 1 to 4,
the 640-token fit), except:

* **The teacher's note (H2).** Before BRIEF the teacher reads NOTE: begin with one line per table
  row used, its name and each figure with the year printed in the column heading above it
  ("Revenue: 2025: 78,388; 2024: 59,202"); BRIEF follows, so its "give the final answer exactly as
  the question asks" comes last.
  Derived items keep EXP-0071's text (their three-month and year-to-date columns share years).
  The student never sees it. Pilot 1 (2026-12-01) used NOTE_V1, without the row's name or the
  reminder, for every kind: it lowered the teacher's accuracy from 60.9% to 53.5% on the same 200
  items and dropped the final format and the line names. Pilot 2 used NOTE_V2 (the row's name and
  a reminder, after BRIEF): 125 of 200 items kept against EXP-0059's 150, check 5 removing 8, but
  the teacher still ended in plain text where JSON was asked. Pilot 3 puts NOTE before BRIEF.
* **Check 5, periods.** Where the excerpt's last heading line above the first needed row gives a
  year over both the current and the prior column, every needed figure the chain quotes must have
  its column's year as the last year written before it on the same line at least once, and never
  the other column's year ("2025: 78,388" and "2025 gross margin = 1,976 / 3,095" both pass).
  Items without such a heading line are not checked (counted). Undetermined items are not checked.
* **Prior-first items (H1).** ``--prior-first N`` adds the first N pool items, in rank order, whose
  heading line puts the prior year first (EXP-0074's ``order``), to the items asked for.

Outputs in ``s1/exp0075/``. Training items only (the pool is training companies' releases).

    conda run --no-capture-output -n py313 python research/experiments/exp0075_s1f_factory_v22.py check
    conda run --no-capture-output -n py313 python research/experiments/exp0075_s1f_factory_v22.py chains --items 200 --prior-first 40 --k 4 --dir pilot3
    conda run --no-capture-output -n py313 python research/experiments/exp0075_s1f_factory_v22.py verify --dir pilot3
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0059_s1f_main as M  # noqa: E402  (frozen; balanced order of the pool)
import exp0071_s1f_factory_v21 as F71  # noqa: E402  (frozen; v2.1 arithmetic check installed on import)
import exp0074_s1f_heading_diag as D74  # noqa: E402  (column order of a heading line)

F, X56, D14 = F71.F, F71.X56, F71.D14
OUT = F.E.DRIVE / "s1" / "exp0075"
NOTE_V1 = ("Write each table figure you use as YEAR: value, with the year printed in the column heading above "
           "that figure (for example \"2025: 78,388\" and \"2024: 59,202\"). Take the year from the heading, "
           "not from the column's position.")  # pilot 1 only
NOTE_V2 = ("Begin with one line for each table row you use: the row's name, then each figure with the year printed "
           "in the column heading above it, for example \"Revenue: 2025: 78,388; 2024: 59,202\". Take each year "
           "from the heading, not from the column's position. Then work through the calculation and give the final "
           "answer exactly as the question asks.")  # pilot 2 only, after BRIEF
NOTE = ("Begin with one line for each table row you use: the row's name, then each figure with the year printed "
        "in the column heading above it, for example \"Revenue: 2025: 78,388; 2024: 59,202\". Take each year "
        "from the heading, not from the column's position.")
YEAR = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)")


def teacher_text(it: dict) -> str:
    if it["kind"] == "derived":  # the three-month and year-to-date columns share their years; EXP-0071's text
        return F71.teacher_text(it)
    return NOTE + " " + F.BRIEF + "\n\n" + it["prompt"]  # BRIEF's "give the final answer exactly as the question asks" last


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def column_years(item: dict, figs: list[dict]) -> list[str] | None:
    """Year tokens of the last heading line, above the first needed row, that holds at least two years."""
    lines = item["prompt"].split("\n")
    low = [_norm(line) for line in lines]
    rows = [next((k for k, line in enumerate(low) if f.get("label") and line.startswith(_norm(f["label"]))), None)
            for f in figs]
    rows = [k for k in rows if k is not None]
    if not rows:
        return None
    heads = [YEAR.findall(line) for line in lines[:min(rows)]]
    heads = [h for h in heads if len(h) >= 2]
    return heads[-1] if heads else None


def periods(item: dict, sheet: dict, text: str) -> bool | None:
    """Check 5: None when not applicable; else whether every quoted needed figure carries its own column's year."""
    by_line = {f["line"]: f for f in sheet["figures"].values()}
    figs = [by_line[l] for l in item["need"] if l in by_line]
    toks = column_years(item, figs)
    if not figs or toks is None:
        return None
    for f in figs:
        pc = f.get("prior_col")
        if pc is None or max(f["col"], pc) >= len(toks) or toks[f["col"]] == toks[pc]:
            return None
        cur = X56.shown_forms(f["shown"], f["dec"])
        pri = X56.shown_forms(f["vals"][pc][0], f["prior_dec"])
        if cur & pri:
            continue
        for forms, right in ((cur, toks[f["col"]]), (pri, toks[pc])):
            tags = [year_before(text, m.start()) for x in forms
                    for m in re.finditer(rf"(?<![\d.,]){re.escape(x)}(?![\d]|\.\d)", text)]
            if not tags:
                continue  # not quoted
            if right not in tags or any(t not in (None, right) for t in tags):
                return False
    return True


def year_before(text: str, pos: int) -> str | None:
    """The last year written before ``pos`` on the same line."""
    years = YEAR.findall(text[text.rfind("\n", 0, pos) + 1:pos])
    return years[-1] if years else None


_verify_one = X56.verify_one


def verify_one(item: dict, sheet: dict, row: dict) -> dict:
    v = _verify_one(item, sheet, row)
    p = periods(item, sheet, row["response"]) if item["atype"] != "undetermined" else None
    v["checks"]["periods"] = p is not False
    v["periods_checked"] = p is not None
    v["keep"] = all(v["checks"].values())
    return v


X56.verify_one = verify_one  # EXP-0070's verify looks it up at call time


def prior_first(it: dict) -> bool:
    return D74.order({"excerpt": it["prompt"], "period": it["period"]}) == "prior first"


def select(n: int, n_prior: int) -> list[dict]:
    pool = X56.pool()
    first = M.balanced(pool)[:n]
    have = {it["id"] for it in first}
    extra = [it for it in sorted(pool, key=lambda r: r["rank"]) if it["id"] not in have and prior_first(it)][:n_prior]
    return first + extra


def chains(a):
    F.need_drive()
    model, tok = D14.load_model(D14.TEACHER)
    base = OUT / "chains" / a.dir
    base.mkdir(parents=True, exist_ok=True)
    path = base / "samples.jsonl"
    done = {r["id"] for r in F.jl(path)}
    jobs, skipped = [], 0
    for it in select(a.items, a.prior_first):
        if it["id"] in done:
            continue
        cap = F.room(len(tok.encode(F.chat(tok, it["prompt"]))))
        if cap < F.MIN_ROOM:
            skipped += 1
            continue
        jobs += [{"key": {"id": it["id"]}, "prompt": F.chat(tok, teacher_text(it)), "cap": cap, "sample": s}
                 for s in range(a.k)]
    st = F.generate(model, tok, jobs, a.batch, path, F.sampled)
    print(json.dumps({**st, "items skipped, prompt too long": skipped}), flush=True)


def verify(a):
    F.OUT = OUT
    F.verify(a)
    base = OUT / "chains" / a.dir
    items = {it["id"]: it for it in X56.pool()}
    res = F.jl(base / "verified.jsonl")
    c = collections.defaultdict(collections.Counter)
    for v in res:
        it = items[v["id"]]
        for key in (it["kind"], "prior first" if prior_first(it) else "other order"):
            c[key]["samples"] += 1
            c[key]["periods checked"] += v["periods_checked"]
            c[key]["fail periods"] += not v["checks"]["periods"]
            c[key]["kept"] += v["keep"]
    rep = {k: dict(v) for k, v in sorted(c.items())}
    (base / "periods_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def check(_):
    item = {"need": [10, 11], "atype": "label",
            "prompt": "Rev table\n            Three months ended\n            2025      2024\nRevenue   $ 78,388  $ 59,202\n"
                      "Operating income  1,005  (1,464)\n"}
    sheet = {"figures": {"revenue": {"line": 10, "label": "Revenue", "shown": 78388.0, "dec": 0, "col": 0, "prior_col": 1,
                                     "prior_dec": 0, "vals": [[78388.0, 0, 5], [59202.0, 0, 5]]},
                         "operating_income": {"line": 11, "label": "Operating income", "shown": 1005.0, "dec": 0, "col": 0,
                                              "prior_col": 1, "prior_dec": 0, "vals": [[1005.0, 0, 4], [-1464.0, 0, 4]]}}}
    good = "Revenue 2025: 78,388; 2024: 59,202. Operating income 2025: 1,005; 2024: (1,464). Both rose."
    assert periods(item, sheet, good) is True
    assert periods(item, sheet, "Revenue rose from 59,202 to 78,388.") is False  # quoted, no year
    assert periods(item, sheet, "Revenue 2024: 78,388; 2025: 59,202.") is False  # wrong years
    assert periods(item, sheet, "Revenue 2025: 78,388; 2024: 59,202. Operating income 2025: 1,005.") is True
    assert periods(item, sheet, "2025 revenue = 78,388\n2024 revenue = 59,202") is True
    assert periods(item, sheet, "Revenue was 78,388 in 2025 against 59,202 in 2024.") is False  # 59,202 follows "2025"
    swapped = dict(item, prompt=item["prompt"].replace("2025      2024", "2024      2025"))
    assert periods(swapped, sheet, good) is False  # the heading, not the position, decides
    assert periods(dict(item, prompt="Revenue   $ 78,388  $ 59,202\n"), sheet, good) is None
    assert teacher_text({"kind": "growth", "prompt": "P"}) == NOTE + " " + F.BRIEF + "\n\nP"
    assert periods(item, sheet, "Revenue: 2025: 78,388; 2024: 59,202\nOperating income: 2025: 1,005; 2024: (1,464)") is True
    assert X56.verify_one is verify_one
    print(json.dumps({"checks": "pass"}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    sub.add_parser("check").set_defaults(fn=check)
    c = sub.add_parser("chains")
    c.add_argument("--items", type=int, required=True)
    c.add_argument("--prior-first", type=int, default=0)
    c.add_argument("--k", type=int, default=4)
    c.add_argument("--batch", type=int, default=16)
    c.add_argument("--dir", required=True)
    c.set_defaults(fn=chains)
    v = sub.add_parser("verify")
    v.add_argument("--dir", required=True)
    v.set_defaults(fn=verify)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
