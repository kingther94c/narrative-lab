"""EXP-0130: hidden time (M4) and wrong dates (M6) judged by the PM's leak, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0130. Three arms on the same episodes: EXP-0125's blinded
base, the same with every quarter name relative (EXP-0121's m4), the same with the release's own dates, all years
moved by one false shift (m6; EXP-0121's version wrote this quarter's end for every date after "ended" or "ending").
EXP-0036's A1 prompt with code facts; Claude Opus 5.5, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0130_s2_time_by_leak.py build        # views and what is left in them, no model
    $P/exp0130_s2_time_by_leak.py prepare      # then emit, run, ingest (run name exp0130)
    $P/exp0130_s2_time_by_leak.py score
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

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0066_s2_base_blinding_v2 as e66  # noqa: E402
import exp0069_s2_scenario_engine as e69  # noqa: E402
import exp0121_s2_time_views as e121  # noqa: E402
import exp0124_s2_base_blinding_v22 as e124  # noqa: E402
import exp0125_s2_base_blinding_v23 as e125  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0131_s2_open_text_again as e131  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0130"
RUN = "exp0130"
SEED = 20261215
ARMS = ("base", "m4", "m6")
RULE = ("Names, dates and figures may have been replaced or rescaled. Work only from the text and the facts as given: do not try to work out which company or period this is, "
        "do not use anything you remember about any company's results, and judge as if the next quarter had not been reported yet.")


def episodes() -> list[dict]:
    """EXP-0036's 60 old episodes and the 60 clean ones of EXP-0129's test."""
    test = {k["i"] for k in e26.load(e129.OUT / "key.jsonl") if k["group"] == "clean"}
    return [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "old" or k["i"] in test]


def timeless(facts: str) -> str:
    """The number of past episodes grows with the date, so it goes."""
    return re.sub(r"\bIn [\d,]+ past episodes\b", "In past episodes", facts)


def fiscal_quarter(end: str, fye: str) -> int:
    """The quarter's number from the company's fiscal year end (MMDD), give or take the days of a 52-week year."""
    e, m, d = dt.date.fromisoformat(end), int(fye[:2]), min(int(fye[2:]), 28)
    last = max(x for y in (e.year - 1, e.year) if (x := dt.date(y, m, d)) <= e + dt.timedelta(days=20))
    return round((e - last).days / 91.3) % 4 or 4


MONTH = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
DATED = re.compile(rf"\b(?:{e22.MONTHS})(?:\s+\d{{1,2}}(?:st|nd|rd|th)?\b(?:,?\s+(?:19|20)\d\d\b)?|(?![a-z]))", re.I)
MARK = re.compile("[\U000F0000-\U000FFFFD]")


def written_out(raw: str, year: int) -> tuple[str, int]:
    """6/30/26 and 6/30/2026 as June 30, 2026, so that the base step sees a date."""
    n = 0

    def sub(m):
        nonlocal n
        mo, d, y = int(m[1]), int(m[2]), int(m[3]) + (2000 if len(m[3]) == 2 else 0)
        if not (1 <= mo <= 12 and 1 <= d <= 31 and abs(y - year) <= 12):
            return m[0]
        n += 1
        return f"{MONTH[mo - 1]} {d}, {y}"
    return re.sub(r"(?<![\d/.])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\d/])", sub, raw), n


CODE = re.compile(r"\b(?:[1-4]Q|Q[1-4]|FY|F|[1-4]H|H[1-4])[ ]?['’]?\d{2}\b(?![.,]?\d|%)|(?<![\w)])['’][0-3]\d\b(?![.,]?\d|%)")
_codes: dict[int, list[tuple[int, int]]] = {}


def no_figure(t, text: str) -> bool:
    """EXP-0129's list, and the year in codes such as 2Q24, FY24 and '24."""
    k = hash(text)
    if k not in _codes:
        _codes.clear()
        _codes[k] = [m.span() for m in CODE.finditer(text)]
    return any(a <= t.start and t.end <= b for a, b in _codes[k]) or e129.no_figure(t, text)


def marked_view(raw: str, ep: dict, ident: dict, series: list[dict], rare: dict) -> tuple[str, list[str], dict]:
    """EXP-0125's view; every date keeps an invisible mark that says which one it was."""
    dates: list[str] = []
    plain_periods, is_id = e66.periods_v2, e69.is_id

    def periods(text, year):
        def sub(m):
            dates.append(m[0])
            return m[0] + chr(0xF0000 + len(dates) - 1)
        return plain_periods(DATED.sub(sub, text), year)
    e66.periods_v2, e69.is_id = periods, no_figure  # no noise on list numbers, "13 weeks", "S&P 500"
    try:
        view, _, rec = e125.make_view(raw, ep, ident, series, rare)
    finally:
        e66.periods_v2, e69.is_id = plain_periods, is_id
    return view, dates, rec


WITH_FISCAL = re.compile(r"(?P<fis>\b(?:the\s+)?fiscal\s+)?" + e121.QUARTER.pattern.replace(r"last\s+year|a\s+year\s+(?:ago|earlier)", r"last\s+year|a\s+year\s+(?:ago|earlier)|(?P<this>of\s+(?:this|the\s+current|our\s+current)\s+(?:fiscal\s+)?year)"), re.I)
assert "(?P<this>" in WITH_FISCAL.pattern


def number(m) -> int:
    return e121.ORD[m["o"].lower()] if m["o"] else int(m["a"] or m["b"])


def dated(m) -> bool:
    return re.search(r"\bT(?:[+\-]\d+)?$", m.group(0)[: m.start("post") - m.start()] if m["post"] else m.group(0)) is not None


def fiscal_offset(base: str, quarter: int, end: str, fye: str) -> int:
    """The label of the reported fiscal year against the calendar year T. A fiscal year is named after the year it ends in; one that ends in January or February may be named after
    the year it began in, and then the text decides: the later label if it stands repeatedly beside the reported quarter's name."""
    e = dt.date.fromisoformat(end)
    closes = e + dt.timedelta(days=round((4 - quarter) * 91.3) - 10)  # ten days early: a 52-week year may end a few days into the next month
    off = closes.year - e.year
    if not "0115" <= fye <= "0307":  # a 52-week year to the first days of January is a calendar year
        return off
    c = collections.Counter(int(m["y1"] or 0) for m in WITH_FISCAL.finditer(base) if number(m) == quarter and dated(m))
    return off if c[off] >= max(2, 0.3 * max(c.values(), default=0)) else off - 1


def m4(base: str, quarter: int, off: int) -> tuple[str, dict]:
    """EXP-0121's m4 with the reported quarter from the fiscal year end and years counted from the company's own label."""
    text, ev = e121.neutral_events(base)
    rec: collections.Counter = collections.Counter({"events": ev})

    def sub(m):
        o, has_year = number(m), dated(m)
        if (m["pre"] or (m["post"] and not m["this"])) and not has_year:
            k = o - quarter - 4
        elif has_year:
            k = o - quarter + 4 * (int(m["y1"] or 0) - off)
        elif m["this"]:
            k = o - quarter
        else:  # no year: the nearest quarter of that name, the next one ahead of the one before
            k = min((o - quarter + 4 * j for j in (-1, 0, 1)), key=lambda x: abs(x - 0.1))
        rec["quarters"] += 1
        rec["far"] += abs(k) > 8
        w = e121.relative(k) + ("s" if m["pl"] else "")
        before = m.string[max(0, m.start() - 6): m.start()]
        if re.search(r"\b(?:the|our|its|their|a|this)\s$", before, re.I):
            w = w[4:]
        first = m.group(0).lstrip()[0].isupper() and not re.search(r"\w[,]?\s$", before)
        return (w[0].upper() + w[1:] if first else w) + ("" if has_year or m["post"] else m["gap"])

    text = WITH_FISCAL.sub(sub, text)
    text = re.sub(r"\b(the (?:current|next|previous|year-ago) quarter)\s+(?:results?)\b", r"results of \1", text)
    for y, w in ((off, "current"), (off + 1, "next"), (off - 1, "prior")):
        lab = "T" + (f"{y:+d}" if y else "")
        text, n = re.subn(rf"(?P<b>\b(?:the|our|its|their)\s+)?(?P<full>\bfull[\s-]year\s+)?\bfiscal\s+(?:year\s+)?Year {re.escape(lab)}(?![+\-]?\d)",
                          lambda m, w=w: (m["b"] or "the ") + ("full " if m["full"] else "") + w + " fiscal year", text, flags=re.I)  # noqa: B023
        rec["fiscal_years"] += n
    return re.sub(r"\b([Tt]he) the\b", r"\1", text), {**rec, "offset": off}


def m6(view: str, dates: list[str], ep: dict) -> tuple[str, dict]:
    """The release's own dates back in their places, every year moved by the same false shift."""
    d = e121.false_shift(ep)
    y = int(ep["quarter_end"][:4]) + d
    n: collections.Counter = collections.Counter()

    def back(m):
        t = dates[ord(m[2]) - 0xF0000]
        n["dates"] += 1
        if m[1] == "[month]":
            return t
        return re.sub(r"(?i)^(Feb\w*\.?\s+)29\b", r"\g<1>28", re.sub(r"\b(?:19|20)\d\d$", lambda z: str(int(z[0]) + d), t))
    view = re.sub("(\\[date\\]|\\[month\\])([\U000F0000-\U000FFFFD])", back, view)
    view, n["weekdays"] = re.subn(r"\[day\],?[ ]?", "", view)
    view, n["events"] = e121.neutral_events(view)
    view, n["years"] = re.subn(r"(?:\b([Ff]iscal)\s+(?:[Yy]ear\s+)?)?\bYear T([+\-]\d+)?(?!\d)", lambda m: (m[1] + " " if m[1] else "") + str(y + int(m[2] or 0)), view)
    return MARK.sub("", view), {**n, "shift": d, "false_year": y}


def true_dates_left(view: str) -> int:
    return len(re.findall(rf"(?:{e22.MONTHS})\s+\d{{1,2}}\b|(?<![\d/.])\d{{1,2}}/\d{{1,2}}/\d{{2,4}}", view))


def build(_: argparse.Namespace) -> None:
    e22.need_drive()
    rare, series = {k: v for k, v in e66.load_rare().items() if not e124.accounting(k)}, e22.load_series()
    zf = zipfile.ZipFile(e22.BULK)
    left = {a: collections.Counter() for a in ARMS}
    rows, shifts, done = [], collections.Counter(), collections.Counter()
    for a in ARMS:
        (OUT / "views" / a).mkdir(parents=True, exist_ok=True)
    for k in episodes():
        ep = {**k, "episode": k["e26"] if k["e26"] is not None else 1000 + k["i"]}  # the seed of the false year
        year = int(ep["quarter_end"][:4])
        raw, slashes = written_out(e22.text_path(ep).read_text(encoding="utf-8"), year)
        ident = e22.identity(ep["cik"], zf)
        view, dates, rec = marked_view(raw, ep, ident, series.get(ep["cik"], []), rare)
        base = MARK.sub("", view)
        fye = json.loads(zf.read(f"CIK{ep['cik']}.json"))["fiscalYearEnd"]
        quarter = fiscal_quarter(ep["quarter_end"], fye)
        t4, r4 = m4(base, quarter, fiscal_offset(base, quarter, ep["quarter_end"], fye))
        t6, r6 = m6(view, dates, ep)
        for a, t in zip(ARMS, (base, t4, t6)):
            (OUT / "views" / a / f"{k['i']:03d}.txt").write_text(t, encoding="utf-8")
            left[a].update({**e121.left(t), "dates": true_dates_left(t), "date_codes": len(re.findall(r"\[(?:date|month)\]", t))})
        ys = collections.Counter(int(x) for x in re.findall(r"(?<![\d,.$])\b(20[0-3]\d)\b(?![\d%]|[,.]\d)", t6))
        done.update({"slash_dates_written_out": slashes, "dates_put_back": r6["dates"], "m6_true_year_is_commonest": bool(ys) and ys.most_common(1)[0][0] == year,
                     "m6_commonest_year_is_false_one_or_the_one_before": bool(ys) and ys.most_common(1)[0][0] in (r6["false_year"], r6["false_year"] - 1)})
        raw_lines, view_lines = e124.core_lines(e22.clean(raw)), e124.core_lines(base)
        shifts[f"{k['group']} {r6['shift']:+d}"] += 1
        rows.append({"i": k["i"], "group": k["group"], "shift": r6["shift"], "quarter": quarter, "quarter_by_text": e121.reported_quarter(base), "offset": r4["offset"], "far": r4.get("far", 0), "core_raw": sum(raw_lines.values()), "core_lost": sum((raw_lines - view_lines).values()),
                     "name_left": e22.residual_identity(base, ident)[:5], "characters": [len(base), len(t4), len(t6)], "relations": rec.get("relations")})
    rep = {"episodes": dict(collections.Counter(r["group"] for r in rows)), "left": {a: dict(v) for a, v in left.items()}, "done": dict(done), "shifts": dict(sorted(shifts.items())),
           "fiscal_label_offset": dict(collections.Counter(r["offset"] for r in rows)), "quarters_more_than_two_years_off": sum(r["far"] for r in rows), "quarter_differs_from_the_text": [(r["i"], r["quarter"], r["quarter_by_text"]) for r in rows if r["quarter"] != r["quarter_by_text"]], "core_line_items": [sum(r["core_raw"] for r in rows), sum(r["core_lost"] for r in rows)],
           "views_with_a_hidden_name_left": [(r["i"], r["name_left"]) for r in rows if r["name_left"]], "relations_hold": [sum(r["relations"][x] for r in rows if r["relations"]) for x in ("hold", "of")],
           "shortest": sorted((min(r["characters"]), r["i"]) for r in rows)[:3]}
    (OUT / "build.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False))


def prepare(_: argparse.Namespace) -> None:
    built = json.loads((e36.OUT / "built.json").read_text(encoding="utf-8"))
    eps = episodes()
    rng = random.Random(SEED)
    rng.shuffle(eps)
    keep = "Work with the text as it is given."
    items = []
    for n, k in enumerate(eps):
        for a in rng.sample(ARMS, 3):
            p = e36.pm_prompt("a1", (OUT / "views" / a / f"{k['i']:03d}.txt").read_text(encoding="utf-8"), timeless(built[str(k["i"])]["facts"]), None)
            assert p.count(keep) == 1
            items.append({"id": f"t{n:03d}-{a}", "agent": e26.PM, "prompt": p.replace(keep, RULE)})
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    (OUT / "key.jsonl").write_text("".join(json.dumps({"n": n, **k}) + "\n" for n, k in enumerate(eps)), encoding="utf-8")
    print(f"[prepare] {len(eps)} episodes, {len(items)} calls, {sum(len(i['prompt']) for i in items) / 3.37 / 1e6:.1f} million tokens")


def verdict(leak: dict, beyond: dict, kept: bool) -> str:
    (lo, hi), (blo, _) = leak["ci90"], beyond["ci90"]
    if lo > 0:
        return "leaks"
    if hi < 0:
        return "overcorrects"
    if hi <= 0.10 and blo <= 0:
        return "no leak found, signal kept" if kept else "no leak found, signal not shown to be kept"
    return "undecided"


def score(_: argparse.Namespace) -> None:
    key = e26.load(OUT / "key.jsonl")
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if len(got) < 3 * len(key):
        sys.exit(f"{len(got)} of {3 * len(key)} calls answered: no score before all are")
    open_text, code = e131.again(key), e129.references(key)[1]  # the open text as answered in the same days as these arms
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    gap = lambda v: bt.mean(v, "old") - bt.mean(v, "clean")  # noqa: E731
    out: dict = {"answered": len(got)}
    for lab in e36.LABELS:
        y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in key])
        on = lambda p: np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p))  # noqa: E731, B023
        ro = {a: on(np.array([e129.prob_in(got[f"t{k['n']:03d}-{a}"], lab) for k in key])) for a in ARMS}
        ro["open"], cb = on(open_text[lab]), on(code[lab])
        out[lab] = {"open_text": {"leak": e129.ci(gap(ro["open"]))}}
        for a in ARMS:
            lost = e129.ci(bt.mean(ro[a] - ro["open"], "clean"))
            kept = lost["est"] >= -0.03 and lost["ci90"][0] > -0.10
            r = {"readout": {g: round(float(bt.mean(ro[a], g)[0]), 3) for g in ("old", "clean")}, "leak": e129.ci(gap(ro[a])), "leak_beyond_code_baseline": e129.ci(gap(ro[a] - cb)),
                 "leak_removed_against_open_text": e129.ci(gap(ro["open"] - ro[a])), "clean_readout_minus_open_text": lost, "signal_kept": kept}
            if a != "base":
                r["leak_removed_against_base"] = e129.ci(gap(ro["base"] - ro[a]))
                r["clean_readout_minus_base"] = e129.ci(bt.mean(ro[a] - ro["base"], "clean"))
            r["verdict"] = verdict(r["leak"], r["leak_beyond_code_baseline"], kept)
            out[lab][a] = r
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (build, prepare, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
