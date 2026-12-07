"""EXP-0121: time blinding (M4) and wrong dates (M6) as code, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0121 (2026-12-07); design
research/design/s2_blinding_wave3.md §3.5 and §3.7. Both work on any text built from the base views
(EXP-0124, which replaced EXP-0068), whose years are relative already ("Year T"). No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0121_s2_time_views.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0121_s2_time_views.py show --episode 0 --design m6
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0124_s2_base_blinding_v22 as e124  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0121"
SEED = 20261209

# Events and terms that date a quarter, with a neutral wording. Longest patterns first.
EVENTS = [(re.compile(p, re.I), w) for p, w in (
    (r"\b(?:the\s+)?(?:global\s+|ongoing\s+)?(?:novel\s+)?(?:COVID(?:-?\s?19)?|coronavirus|SARS-CoV-2)(?:\s+(?:global\s+)?(?:pandemic|outbreak|virus|crisis))?", "the external disruption"),
    (r"\b(?:the\s+)?(?:global\s+|ongoing\s+)?(?:pandemic|global health crisis|health crisis)\b", "the external disruption"),
    (r"\b(?:omicron|delta)\s+variants?\b|\bomicron\b", "the external disruption"),
    (r"\b(?:lockdowns?|shelter[- ]in[- ]place(?:\s+orders?)?|stay[- ]at[- ]home(?:\s+orders?)?|social distancing)\b", "restrictions"),
    (r"\b(?:vaccines?|vaccinations?)\b", "medical products"),
    (r"\b(?:[Ww]inter\s+[Ss]torm|[Hh]urricanes?|[Tt]ropical\s+[Ss]torm|[Tt]yphoon)\s+(?-i:[A-Z][a-z]+)(?:(?:,|\s+and|,\s+and)\s+(?-i:[A-Z][a-z]+))*", "severe weather"),
    (r"\b(?:the\s+)?(?:war|conflict|invasion|hostilities)\s+(?:in|of|between|involving)\s+(?:Russia|Ukraine|Israel|the Middle East|Iran|Gaza)(?:\s+(?:and|by)\s+(?:Russia|Ukraine|Hamas|Iran|Israel))?", "a geopolitical conflict"),
    (r"\b(?:Russia(?:n)?(?:[-/–]|\s+and\s+)Ukrain(?:e|ian)|Ukrain(?:e|ian)|Israel[-–]Hamas|Middle East(?:ern)?)(?:\s+(?:war|conflict|crisis))\b", "a geopolitical conflict"),
    (r"\b(?:Russian?|Ukrain(?:e|ian)|Belarus)\b", "[Country]"),
    (r"\bBrexit\b", "a political event"),
    (r"\b(?:IEEPA|Section\s+(?:232|301))\b", "trade"),
    (r"\b(?:reciprocal\s+)?tariffs?\b", "trade costs"),
    (r"\b(?:generative\s+(?:AI|artificial intelligence)|gen\s?AI|agentic\s+AI|agentic|artificial intelligence|large language models?)\b", "new technology"),
    (r"(?-i:\bAI\b)", "new technology"),
    (r"\b(?:the\s+)?(?:Tax Cuts and Jobs Act|TCJA|U\.?S\.? tax reform|Tax Reform(?:\s+Act)?|One Big Beautiful Bill(?:\s+Act)?|OBBBA?|Coronavirus Aid,? Relief,? and Economic Security Act|CARES Act|Inflation Reduction Act|CHIPS(?:\s+and Science)?\s+Act|Infrastructure Investment and Jobs Act|American Rescue Plan(?:\s+Act)?|Paycheck Protection Program|Pillar (?:Two|2))", "new legislation"),
    (r"\b(?:ASC|ASU|Topic|ASU No\.|Accounting Standards Update)\s*(?:No\.\s*)?(?:Topic\s*)?\d[\d\-]*", "an accounting standard"),
    (r"\b(?:CECL|LDTI)\b", "an accounting standard"),
    (r"\b(?:U\.?S\.?\s+|federal\s+)?government shutdown\b", "a public-sector disruption"),
    (r"\bsupply[- ]chain\s+(?:disruptions?|challenges|constraints|shortages|crisis)\b|\b(?:semiconductor|chip)\s+shortages?\b", "operating constraints"),
    (r"\b(?:Silicon Valley Bank|regional bank(?:ing)? (?:crisis|failures?))\b", "a banking event"),
)]
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
YEAR = r"(?:(?:of\s+|in\s+|for\s+)?(?:the\s+)?(?:fiscal\s+(?:year\s+)?)?(?:Year\s+)T(?P<y%s>[+\-]\d+)?)"
AGO = r"(?:prior|previous|last|preceding)[\s-]year(?:[’']s)?|year[\s-](?:ago|earlier)|last\s+year[’']s"
QUARTER = re.compile(r"(?P<pre>\b(?:the\s+)?(?:" + AGO + r")\s+)?\b(?:(?P<o>first|second|third|fourth)(?P<dash>[\s-])(?:fiscal\s+)?quarter(?P<pl>s)?|Q(?P<a>[1-4])|(?P<b>[1-4])Q)(?P<gap>\s*[,'’]?\s*)" + (YEAR % "1") + r"?(?![A-Za-z0-9])(?!:)(?P<post>\s+(?:of\s+(?:the\s+)?(?:prior|previous|last|preceding)\s+(?:fiscal\s+)?year|last\s+year|a\s+year\s+(?:ago|earlier)))?", re.I)


def neutral_events(text: str) -> tuple[str, int]:
    n = 0
    for rx, word in EVENTS:
        text, k = rx.subn(lambda m, w=word: w[0].upper() + w[1:] if m.group(0)[0].isupper() and re.search(r"(?:^|[.!?•\-–]\s+|\n\s*)$", m.string[max(0, m.start() - 4): m.start()]) else w, text)
        n += k
    return re.sub(r"\b(the|The)\s+(?:the|a|an)\s+(external|geopolitical|political|public-sector|banking|accounting)", r"\1 \2", text), n


def reported_quarter(text: str) -> int | None:
    """The quarter the release reports: the one named most in its first part, with no other year attached."""
    c: collections.Counter = collections.Counter()
    for m in QUARTER.finditer(text[: max(6000, len(text) // 4)]):
        o = ORD[m["o"].lower()] if m["o"] else int(m["a"] or m["b"])
        c[o] += 0 if m["y1"] else 1
    return c.most_common(1)[0][0] if c and c.most_common(1)[0][1] else None


def relative(k: int) -> str:
    return {0: "the current quarter", 1: "the next quarter", -1: "the previous quarter", -4: "the year-ago quarter"}.get(k, f"the quarter {abs(k)} quarters {'later' if k > 0 else 'earlier'}")


def m4(text: str) -> tuple[str, dict]:
    """Quarter names relative to the reported quarter, dating events neutral."""
    q0 = reported_quarter(text)
    text, ev = neutral_events(text)
    rec: collections.Counter = collections.Counter({"events": ev})

    def sub(m):
        o = ORD[m["o"].lower()] if m["o"] else int(m["a"] or m["b"])
        core = m.group(0)[: m.start("post") - m.start()] if m["post"] else m.group(0)
        has_year = re.search(r"\bT(?:[+\-]\d+)?$", core) is not None
        if (m["pre"] or m["post"]) and not has_year:  # "the prior-year third quarter", "the third quarter of last year"
            k = -4 + (o - q0 if q0 else 0)
        elif q0 is None:
            k = 4 * int(m["y1"] or 0) if has_year else 0
        elif has_year:
            k = o - q0 + 4 * int(m["y1"] or 0)
        else:  # no year: the nearest quarter of that name, the next one ahead of the one before
            k = min(((o - q0) + 4 * j for j in (-1, 0, 1)), key=lambda x: (abs(x - 0.1)))
        rec["quarters"] += 1
        w = relative(k)
        before = m.string[max(0, m.start() - 5): m.start()]
        if m["pl"]:  # "the first and second quarters"
            w += "s"
        if re.search(r"\b[Tt]he\s$", before) or re.search(r"\b(?:our|its|a|this)\s$", before):
            w = w[4:]
        tail = "" if has_year or m["post"] else m["gap"]
        return (w[0].upper() + w[1:] if m.group(0)[0].isupper() and not re.search(r"\w\s$", before) else w) + tail

    text = QUARTER.sub(sub, text)
    text = re.sub(r"\b(the (?:current|next|previous|year-ago) quarter)\s+(?:results?)\b", r"results of \1", text)
    for pat, w in ((r"\b[Ff]iscal\s+(?:[Yy]ear\s+)?Year T(?![+\-]\d)", "the current fiscal year"), (r"\b[Ff]iscal\s+(?:[Yy]ear\s+)?Year T\+1(?!\d)", "the next fiscal year"),
                   (r"\b[Ff]iscal\s+(?:[Yy]ear\s+)?Year T-1(?!\d)", "the prior fiscal year")):
        text, n = re.subn(pat, w, text)
        rec["fiscal_years"] += n
    return re.sub(r"\b([Tt]he) the\b", r"\1", text), {**rec, "reported_quarter": q0}


def false_shift(ep: dict) -> int:
    """2 to 5 years, either way, the false year inside 2016 to 2025."""
    y = int(ep["quarter_end"][:4])
    return random.Random(SEED + ep["episode"]).choice([d for d in (-5, -4, -3, -2, 2, 3, 4, 5) if 2016 <= y + d <= 2025])


def m6(text: str, ep: dict) -> tuple[str, dict]:
    """One false year throughout; dating events neutral; quarter names kept."""
    d = false_shift(ep)
    y = int(ep["quarter_end"][:4]) + d
    text, ev = neutral_events(text)
    rec: collections.Counter = collections.Counter({"events": ev})
    day = lambda iso: dt.date.fromisoformat(iso)  # noqa: E731
    fmt = lambda x, yy: f"{x:%B} {min(x.day, 28) if x.month == 2 else x.day}, {yy}"  # noqa: E731
    qe, fd = day(ep["quarter_end"]), day(ep["filing_date"])
    end, filed = fmt(qe, y), fmt(fd, fd.year + d)
    text, n = re.subn(r"(?i)(\b(?:ended|ending)\s+)\[date\]", lambda m: m.group(1) + end, text)
    rec["period_ends"] += n
    text, n = re.subn(r"(?i)(\bas of\s+)\[date\]", lambda m: m.group(1) + end, text)
    rec["period_ends"] += n
    head, tail = text[:2500], text[2500:]
    head, n = re.subn(r"\[date\]", filed, head)
    rec["dateline"] += n
    text = head + tail
    text, n = re.subn(r"\b(?:([Ff]iscal)\s+)?(?:[Yy]ear\s+)?Year T([+\-]\d+)?(?!\d)", lambda m: (m.group(1) + " " if m.group(1) else "") + str(y + int(m.group(2) or 0)), text)
    rec["years"] += n
    return text, {**rec, "shift": d, "false_year": y}


def left(text: str) -> dict:
    return {"quarter_names": len(QUARTER.findall(text)), "event_terms": sum(len(rx.findall(text)) for rx, _ in EVENTS),
            "absolute_years_2010_2029": len(re.findall(r"(?<![\d,.$])\b20[12]\d\b(?![,.]?\d)", text))}


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    tot = {k: collections.Counter() for k in ("base", "m4", "m6")}
    moved: collections.Counter = collections.Counter()
    no_q = []
    for ep in e26.load(e26.OUT / "key.jsonl"):
        base = (e124.OUT / "views" / f"{ep['episode']:03d}.txt").read_text(encoding="utf-8")
        a, ra = m4(base)
        b, rb = m6(base, ep)
        for name, t in (("base", base), ("m4", a), ("m6", b)):
            tot[name].update(left(t))
        for name, t in (("m4", a), ("m6", b)):
            (OUT / name).mkdir(parents=True, exist_ok=True)
            (OUT / name / f"{ep['episode']:03d}.txt").write_text(t, encoding="utf-8")
        moved[rb["shift"]] += 1
        if ra["reported_quarter"] is None:
            no_q.append(ep["episode"])
        tot["m4"].update({f"changed_{k}": v for k, v in ra.items() if k != "reported_quarter"})
        tot["m6"].update({f"changed_{k}": v for k, v in rb.items() if k not in ("shift", "false_year")})
        years = collections.Counter(int(x) for x in re.findall(r"\b(20[12]\d)\b", b))
        tot["m6"]["views_whose_commonest_year_is_false_year_or_the_one_before"] += bool(years) and years.most_common(1)[0][0] in (rb["false_year"], rb["false_year"] - 1)
    rep = {"views": sum(moved.values()), "left": {k: dict(v) for k, v in tot.items()}, "shifts": dict(sorted(moved.items())), "no_reported_quarter": no_q}
    (OUT / "check.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    import difflib
    ep = next(k for k in e26.load(e26.OUT / "key.jsonl") if k["episode"] == a.episode)
    base = (e124.OUT / "views" / f"{a.episode:03d}.txt").read_text(encoding="utf-8")
    t, rec = m4(base) if a.design == "m4" else m6(base, ep)
    print(rec)
    for line in [x for x in difflib.unified_diff(base.splitlines(), t.splitlines(), lineterm="", n=0) if x[:1] == "+" and x[:3] != "+++"][:a.lines]:
        print(re.sub(r"\s{3,}", "   ", line)[:260])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, required=True)
    s.add_argument("--design", choices=("m4", "m6"), default="m4")
    s.add_argument("--lines", type=int, default=25)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
