"""EXP-0074: why the F2-8k student keeps its answer on flip twins (S1; two diagnostics, descriptive).

`research/design/s1_heading_reading_fix.md` §3 (owner, 2026-12-01: run D1 and D2, then pre-register
a fix). No decision rule; nothing here changes a frozen result.

D1, counts only (no model). For every flip twin of EXP-0059's test draw (and, for comparison, of
its development draw) the base item is put in parts three ways, and P0's and F2-8k's saved test
responses are counted in each part (base right, twin right, base's answer kept):

  words    the base excerpt has a line outside the table, of at least 8 words, that names a needed
           line item and a direction or a percentage (text that ``swap_years`` leaves unswapped);
  below    the twin excerpt has a line below the first needed row that carries both years (a second
           table whose headings were not swapped). Needed rows are found by their row labels:
           ``need_lines`` number the release's lines, not the excerpt's (the first d1 run, 2026-12-01,
           used them as excerpt lines, so its "below" split was empty; fixed before any use);
  order    the base's column order: current year first, prior year first, or no heading line with
           both years above the first needed row.

The program prints counts and shares only: no item text, no response, no figure.

D2, development only (MLX). F2-8k and the 4B (T) answer the flip twins of EXP-0059's 446 development
base items, exactly as EXP-0059 ran its twins (EXP-0050's standard instruction, 512 tokens and the
forced answer, greedy). ``d2score`` gives F2-8k's flip rates against its saved development base
answers, T's accuracy on the twins, and their cross-tabulation; ``show`` prints F2-8k's responses on
twins where it kept the base's answer, for Claude to read (development items only).

    conda run --no-capture-output -n py313 python research/experiments/exp0074_s1f_heading_diag.py d1
    conda run --no-capture-output -n py313 python research/experiments/exp0074_s1f_heading_diag.py d2 --arm F2-8k
    conda run --no-capture-output -n py313 python research/experiments/exp0074_s1f_heading_diag.py d2 --arm T
    conda run --no-capture-output -n py313 python research/experiments/exp0074_s1f_heading_diag.py d2score
    conda run --no-capture-output -n py313 python research/experiments/exp0074_s1f_heading_diag.py show --n 30
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0059_s1f_main as M  # noqa: E402  (frozen; items, draws, arms, saved responses, grading)

R, S = M.R, M.S
OUT = M.OUT.parent / "exp0074"
D2_ARMS = ["F2-8k", "T"]

TERMS = {"revenue": r"revenues?|sales",
         "operating_income": r"operating (?:income|earnings|profit|loss)|(?:income|loss) from operations",
         "net_income": r"net (?:income|earnings|loss|profit)",
         "gross_profit": r"gross (?:profit|margin)",
         "pretax": r"pre-?tax|before (?:income )?taxes",
         "opex": r"operating expenses|opex",
         "eps_diluted": r"per (?:diluted )?share|\bEPS\b|earnings per",
         "costs_expenses": r"costs and expenses|total expenses"}
DIRECTION = re.compile(r"\b(?:increase[ds]?|decrease[ds]?|rose|rise|rising|fell|fall|falling|grew|grow(?:th|ing)?|"
                       r"decline[ds]?|declining|up|down|higher|lower|improve[ds]?|improvement|expand(?:ed|s)?|"
                       r"expansion|contract(?:ed|ion)|record|flat)\b|\d+(?:\.\d+)?\s?(?:%|percent)", re.I)
WORD = re.compile(r"[A-Za-z]{2,}")
FIGURE_ROW = re.compile(r"\d[\d,]*\.\d|\$\s*\d")


def need_rows(it: dict) -> list[int]:
    """Excerpt line of each needed figure: the first line starting with its row label.

    ``need_lines`` number the lines of the whole release, not of the excerpt."""
    lines = [re.sub(r"\s+", " ", line).strip().lower() for line in it["excerpt"].split("\n")]
    out = []
    for f in it["steps"].get("figures", []):
        lab = re.sub(r"\s+", " ", f.get("label", "")).strip().lower()
        k = next((k for k, line in enumerate(lines) if lab and line.startswith(lab)), None)
        if k is not None:
            out.append(k)
    return out


def words(it: dict) -> bool:
    """A line outside the table, of at least 8 words, naming a needed line item and a direction or a percentage."""
    pats = []
    for f in it["steps"].get("figures", []):
        if f["metric"] in TERMS:
            pats.append(TERMS[f["metric"]])
        lab = re.sub(r"[^A-Za-z ]", " ", f.get("label", "")).strip().lower()
        if len(lab) >= 4:
            pats.append(re.escape(lab))
    if not pats:
        return False
    name = re.compile("|".join(f"(?:{p})" for p in pats), re.I)
    need = set(need_rows(it))
    return any(k not in need and len(WORD.findall(line)) >= 8 and name.search(line) and DIRECTION.search(line)
               for k, line in enumerate(it["excerpt"].split("\n")))


def both_years(line: str, year: int) -> bool:
    return bool(re.search(rf"(?<!\d){year}(?!\d)", line) and re.search(rf"(?<!\d){year - 1}(?!\d)", line))


def below(twin: dict) -> bool:
    """A line below the first needed row of the twin carrying both years (headings left unswapped)."""
    lines = twin["excerpt"].split("\n")
    need = need_rows(twin)
    if not need:
        return False
    year = int(twin["period"]["end"][:4])
    return any(both_years(line, year) for line in lines[min(need) + 1:])


def order(it: dict) -> str:
    year = int(it["period"]["end"][:4])
    for line in it["excerpt"].split("\n"):
        if FIGURE_ROW.search(line):  # headings sit above the first figure row
            break
        iy = [m.start() for m in re.finditer(rf"(?<!\d){year}(?!\d)", line)]
        ip = [m.start() for m in re.finditer(rf"(?<!\d){year - 1}(?!\d)", line)]
        if iy and ip:
            return "current first" if iy[0] < ip[0] else "prior first"
    return "no heading line with both years"


def items_by_id(path: Path, ids: set[str]) -> dict:
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r["id"] in ids:
            out[r["id"]] = r
    return out


def dev_twins() -> list[dict]:
    """Flip twins of EXP-0059's development base items, in draw order."""
    base = M.eval_set("rdev")
    pos = {i["id"]: n for n, i in enumerate(base)}
    tw = [r for r in map(json.loads, open(M.ITEMS_DEV, encoding="utf-8"))
          if r.get("twin") == "flip" and r.get("twin_of") in pos]
    return sorted(tw, key=lambda r: pos[r["twin_of"]])


def parts(base: dict, twin: dict) -> dict:
    return {"words": "words" if words(base) else "no words",
            "below": "unswapped years below" if below(twin) else "none below",
            "order": order(base)}


def d1(_: argparse.Namespace) -> None:
    S.need_drive()
    res: dict = {}
    # development: shares only (responses come in D2)
    dt = dev_twins()
    dbase = {i["id"]: i for i in M.eval_set("rdev")}
    res["development flip twins"] = {
        k: dict(collections.Counter(parts(dbase[t["twin_of"]], t)[k] for t in dt)) for k in ("words", "below", "order")}
    res["development flip twins"]["n"] = len(dt)
    # test: counts with P0's and F2-8k's saved responses
    base = M.eval_set("rtest")
    by = {i["id"]: i for i in base}
    twins = [t for t in M.eval_set("twins") if t["twin"] == "flip"]
    part = {t["id"]: parts(by[t["twin_of"]], t) for t in twins}
    out = {"n flip twins": len(twins)}
    for arm in M.ARMS_TWINS:
        gb = M.graded("rtest", arm, base)
        gt = M.graded("twins", arm, M.eval_set("twins"))
        tab = {}
        for k in ("words", "below", "order"):
            c = collections.defaultdict(collections.Counter)
            for t in twins:
                b = by[t["twin_of"]]
                cc = c[part[t["id"]][k]]
                cc["n"] += 1
                if gb[b["id"]]["correct"]:
                    cc["base right"] += 1
                    cc["twin right"] += gt[t["id"]]["correct"]
                    cc["base's answer"] += R.same_answer(b, gb[b["id"]]["answer"], gt[t["id"]]["answer"])
            tab[k] = {p: {"n": v["n"], "base right": v["base right"],
                          "twin right %": round(100 * v["twin right"] / max(1, v["base right"]), 1),
                          "base's answer %": round(100 * v["base's answer"] / max(1, v["base right"]), 1)}
                      for p, v in sorted(c.items())}
        out[arm] = tab
    res["test flip twins"] = out
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "d1.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


def d2(a: argparse.Namespace) -> None:
    import mlx.core as mx

    S.need_drive()
    path = OUT / "runs" / f"{a.arm}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in M.jl(path)}
    todo = [t for t in dev_twins() if t["id"] not in done]
    if not todo:
        return
    model, tok = M.load_arm(a.arm)
    for it in todo:
        row = M.C.answer(model, tok, it, M.STD_R, M.CAP, False)
        row["peak_gib"] = round(mx.get_peak_memory() / S.GIB, 2)
        M.E.append(path, row)


def graded_twins(arm: str, tw: list[dict]) -> dict:
    rows = {r["id"]: r for r in M.jl(OUT / "runs" / f"{arm}.jsonl")}
    if len(rows) != len(tw):
        sys.exit(f"{arm}: {len(rows)} of {len(tw)} twin responses")
    return {t["id"]: {**rows[t["id"]], **R.grade_r(t, rows[t["id"]]["response"])} for t in tw}


def d2score(_: argparse.Namespace) -> None:
    S.need_drive()
    tw = dev_twins()
    base = M.eval_set("rdev")
    by = {i["id"]: i for i in base}
    gb = M.graded("rdev", "F2-8k", base)
    g = {a: graded_twins(a, tw) for a in D2_ARMS}
    c = collections.defaultdict(collections.Counter)
    for t in tw:
        b = by[t["twin_of"]]
        cc = c[t["template"]]
        cc["n"] += 1
        cc["T twin right"] += g["T"][t["id"]]["correct"]
        cc["F2-8k twin right"] += g["F2-8k"][t["id"]]["correct"]
        if gb[b["id"]]["correct"]:
            cc["F2-8k base right"] += 1
            kept = R.same_answer(b, gb[b["id"]]["answer"], g["F2-8k"][t["id"]]["answer"])
            cc["F2-8k kept"] += kept
            cc["F2-8k kept, T right"] += kept and g["T"][t["id"]]["correct"]
    tot = collections.Counter()
    for v in c.values():
        tot.update(v)
    c["all"] = tot
    pct = lambda x, n: round(100 * x / max(1, n), 1)  # noqa: E731
    res = {t: {"n": v["n"], "T twin right %": pct(v["T twin right"], v["n"]),
               "F2-8k twin right %": pct(v["F2-8k twin right"], v["n"]),
               "F2-8k base right": v["F2-8k base right"],
               "F2-8k base's answer kept %": pct(v["F2-8k kept"], v["F2-8k base right"]),
               "of those kept, T right %": pct(v["F2-8k kept, T right"], v["F2-8k kept"])}
           for t, v in sorted(c.items())}
    (OUT / "d2.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


def show(a: argparse.Namespace) -> None:
    """Development only: F2-8k's responses on flip twins where it kept the base's answer."""
    S.need_drive()
    tw = dev_twins()
    base = M.eval_set("rdev")
    by = {i["id"]: i for i in base}
    assert all(i["side"] == "dev" for i in base) and all(t["side"] == "dev" for t in tw)
    gb = M.graded("rdev", "F2-8k", base)
    gt = graded_twins("F2-8k", tw)
    gT = graded_twins("T", tw)
    n = 0
    for t in tw:
        b = by[t["twin_of"]]
        if not gb[b["id"]]["correct"] or not R.same_answer(b, gb[b["id"]]["answer"], gt[t["id"]]["answer"]):
            continue
        lines = t["excerpt"].split("\n")
        rows = need_rows(t)
        first = min(rows)
        heads = [l.strip() for l in lines[:first] if re.search(r"(?<!\d)(?:19|20)\d\d(?!\d)", l)][-3:]
        print(f"=== {t['template']} {t['id']}  gold {t['gold']!r}  base gold {b['gold']!r}  T right {gT[t['id']]['correct']}")
        print("  headings:", " | ".join(h[:160] for h in heads))
        print("  rows:", " | ".join(lines[k].strip()[:160] for k in rows))
        print("  question:", t["question"][:300])
        print("  F2-8k:", gt[t["id"]]["response"].strip()[:1200])
        n += 1
        if n >= a.n:
            break


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(required=True)
    sub.add_parser("d1").set_defaults(fn=d1)
    s = sub.add_parser("d2")
    s.add_argument("--arm", choices=D2_ARMS, required=True)
    s.set_defaults(fn=d2)
    sub.add_parser("d2score").set_defaults(fn=d2score)
    s = sub.add_parser("show")
    s.add_argument("--n", type=int, default=30)
    s.set_defaults(fn=show)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
