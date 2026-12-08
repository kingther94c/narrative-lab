"""EXP-0125: base blinding v2.3, S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0125 (2026-12-08). EXP-0124's view with
(1) common words taken off the list of first names ("The", "Per", "Price"), (2) boilerplate dropped from the
prose: forward-looking statement notices, "About ...", contacts, webcast details, definitions of non-GAAP
measures; (3)-(9) holes that EXP-0122's attacker named or that reading found: telephone numbers, words of the
company's name, names beside a post, years of statutes, "26 vs. 25", addresses, "may" read as a month. A paragraph with a figure and a word of result or outlook is
never dropped, a table line never. Writes s2/exp0125/views/{episode}.txt. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0125_s2_base_blinding_v23.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0125_s2_base_blinding_v23.py dropped --numbers
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0066_s2_base_blinding_v2 as e66  # noqa: E402
import exp0069_s2_scenario_engine as e69  # noqa: E402
import exp0124_s2_base_blinding_v22 as e124  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0125"
NOT_FIRST = {"The", "Per", "Price", "Real", "Page", "Major", "Space", "Vice", "Chip", "Pilot", "Old", "Mac", "Rand", "Sri", "Patrick"}
KEEP_WHOLE = re.compile(r"\b(?:Henry Hub|Bill Ratio|may)\b")  # "may" in small letters is never the month
PHONE = re.compile(r"(?<![\d$,.])(?:\+?1[\s.\-]{0,2})?(?:\(\d{3}\)\s?|\d{3}[.\-\s])\d{3}[.\-]\d{4}(?![\d,])")
WORD = r"(?:[A-Z][\w.’'\-]*|\[(?:Name|Person) \d+\])"
POST = r"(?:(?:[Cc]o-)?(?:[Ff]ounder|[Cc]hair\w*|[Pp]resident|CEO|CFO|COO)\b|(?:[Ee]xecutive|[Ss]enior) [Vv]ice|(?:[Ii]nterim )?[Cc]hief \w+ [Oo]fficer)"
BESIDE_POST = re.compile(rf"(?<![\w\]] )(?<![\w\]])({WORD}(?: {WORD}){{0,3}})(?=,? (?:(?:our|the|its|Company [A-Z](?:[’']s)?|\[Name \d+\](?:[’']s)?) )?{POST})")
SAID = re.compile(rf"(?:(?<=\bsaid )|(?<=\bstated )|(?<=\bcommented ))({WORD}(?: {WORD}){{0,3}})")
NO_PERSON = re.compile(rf"^(?:Company\b|The\b|Our\b|Its\b|In\b|As\b|Year\b|Vice\b|Executive\b|Senior\b|Chief\b|Chair|President\b|Board\b|Former\b|Interim\b|{POST})")
STREET = re.compile(r"^\W*(?:Company [A-Z]\s+)?(?:\d[\d.,]*|One|Two|Three|Four|Five|Ten)\s(?:[\w.\[\]]+\s){1,5}(?:Street|St\.|Avenue|Ave\.?|Boulevard|Blvd\.?|Road|Drive|Plaza|Parkway|Pkwy|Way|Lane|Center|Place|Square)\b.{0,60}$")

HEADS = {
    "forward": re.compile(r"forward[- ]looking|safe harbou?r|cautionary|risk factors", re.I),
    "about": re.compile(r"^\W*about\s+(?!\d)", re.I),
    "contact": re.compile(r"^\W*(?:(?:investors?|media|press|analysts?|company|financial|corporate|news|public|shareholders?)\b[\w\s&/,]*)?(?:contacts?|relations|inquiries|enquiries)\b(?: information)?\W*$|^\W*(?:investors?|media|for (?:more|further|additional) information)\W*$", re.I),
    "call": re.compile(r"conference call|webcast|earnings call|investor call", re.I),
    "nongaap": re.compile(r"^(?!.*reconcil).*(?:non-gaap (?:financial )?(?:measures?|information|disclosures?)|definitions?\b|use of non-gaap)", re.I),
}
BODY = {
    "forward": re.compile(r"forward[- ]looking (?:statements?|information)|Private Securities Litigation Reform Act|(?:actual )?results (?:to|could|may|might) (?:\w+ )?differ|(?:undertakes?|assumes?|disclaims?)\s+(?:no|any)\s+(?:obligation|duty|intention)|no obligation to (?:publicly )?update|risks? and uncertainties", re.I),
    "call": re.compile(r"(?=.*\b(?:conference call|webcast|replay|teleconference|live broadcast|dial-in|slide presentation)\b)(?=.*(?:\b(?:host|hold|access|listen|dial|available|discuss|register|passcode|join|conduct|begin)|\b[ap]\.?m\b|\[(?:website|phone|email|url)\]))", re.I),
    "nongaap": re.compile(r"(?=.*(?:non-gaap|not (?:defined|calculated|prepared|determined)[^.]*(?:gaap|generally accepted)|adjusted))(?=.*(?:should not be (?:considered|construed|viewed|used)|substitutes? for|in isolation|management (?:believes|uses)|(?:company|we) (?:believes?|uses?|defines?|calculates?)[^.]*(?:useful|helpful|investors|measure|exclud|as )|is defined as|are defined as|useful to investors|similarly titled|comparable to (?:similar|other)))", re.I),
    "contact": re.compile(r"^(?=.{0,160}$)(?=.*\[(?:phone|email)\])", re.I),
    "about": re.compile(r"^(?:\[City\]-based )?(?:The )?(?:Company [A-Z]|\[(?:Name|Person|Product) \d+\])[^a-z]{0,60}(?:\([^)]*\) ?)?(?:,? is|owns and operates|, a publicly listed|,? an?) (?:an? |one of |the )?(?:[\w’'\-]+ ){0,5}(?:leading|leader|largest|global|publicly|holding|headquartered|premier|provider)\b"),
}
CONTACT_LINE = re.compile(r"\[(?:phone|email|website|Person \d+)\]|relations|media|investor|contact|communications|vice president|director|manager|treasurer", re.I)
CALL_LINE = re.compile(r"\[(?:phone|website|email)\]|\b(?:dial|call|webcast|replay|passcode|access code|conference id|participants?|toll|slides?|presentation|live|listen)\b|\b[ap]\.?m\b", re.I)
FIGURE = re.compile(r"[$€£]\s?\d|\d\s?(?:%|percent\b|basis points?\b|million\b|billion\b)", re.I)
RESULT = re.compile(r"\b(?:increas|decreas|grew|grow|rose|risen|fell|declin|improv|lower|higher|compared|versus|expect|anticipat|guid|outlook|forecast|project|target|repurchas|dividend|record|deliver|generat|total(?:ed|led)|was|were)\w*", re.I)


def is_table(line: str) -> bool:  # as EXP-0122
    s = line.strip()
    return bool(e22.row_label(line)) or bool(re.fullmatch(r"[─━=_\-—\s|]+", s)) or bool(re.search(r"\S\s{3,}\S", s)) or len(re.findall(r"\d", s)) > 0.35 * max(1, len(s))


def is_head(s: str) -> bool:
    words = s.split()
    return 0 < len(words) <= 14 and len(s) < 110 and not re.search(r"[.;,]$", s) and not re.match(r"[•·▪●*\-–(]", s) and (s[0].isupper() or s[0] == "[") and not FIGURE.search(s)


def drop_boilerplate(view: str) -> tuple[str, list[dict]]:
    lines, out, gone, section = view.split("\n"), [], [], None
    tab = [is_table(x) for x in lines]

    def titles_a_table(i: int) -> bool:
        nxt = [j for j in range(i + 1, min(len(lines), i + 6)) if lines[j].strip()][:2]
        return any(tab[j] for j in nxt) and not re.search(r"[.;]$", lines[i].strip()) and len(lines[i].split()) <= 40
    for i, line in enumerate(lines):
        s = line.strip()
        if not s or tab[i]:
            section = section if not s or section == "contact" else None
            out.append(line)
            continue
        if is_head(s) and not (section == "contact" and CONTACT_LINE.search(s)):
            section = next((k for k, rx in HEADS.items() if rx.search(s)), None)
            if section and not (section == "nongaap" and titles_a_table(i)):
                gone.append({"kind": section, "head": True, "text": s})
            else:
                out.append(line)
            continue
        if (section == "contact" and (len(s.split()) > 25 or not CONTACT_LINE.search(s))) or (section == "call" and not CALL_LINE.search(s)):
            section = None  # these two sections hold only lines of their own kind
        kind = section or next((k for k, rx in BODY.items() if rx.search(s)), None)
        if kind and kind not in ("about", "call") and FIGURE.search(s) or kind == "call" and FIGURE.search(s) and RESULT.search(s) or kind == "nongaap" and titles_a_table(i):
            kind = None
        if kind:
            gone.append({"kind": kind, "head": False, "text": s})
        else:
            out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)), gone


RANGE = re.compile(r"\s*(?:per\s+(?:diluted\s+)?share\s*)?(?:to|and|or|-|–|—|through|from|versus|vs\.?|compared\s+(?:to|with))\s*(?:a\s+(?:loss|range)\s+of\s*)?[($]*\s*", re.I)


class Doc(e69.Doc):
    """Also reads a percentage column that prints its sign in the first row only, and a margin row without a sign."""

    def _type(self):
        super()._type()
        cols = collections.defaultdict(list)
        for r, (_, cells) in self.rows.items():
            for t in cells:
                cols[(self.block_of.get(r), (t.end - self.starts[t.line]) // 5)].append(t)
        self.retyped = 0
        for r, (label, cells) in self.rows.items():
            amounts = [u for u in cells if u.kind in e22.LEVELISH and u.digits >= 3]
            plain = [t for t in cells if t.kind in ("level", "other") and not (t.m["cur"] or t.m["cur0"]) and t.value]
            margin = re.search(r"\bmargin\b|\bRO(?:TC|A|I|IC)?E?\b", label) and plain and len(plain) == len([t for t in cells if t.value and t.kind != "pct"]) and all(abs(t.value) < 100 and t.dec == plain[0].dec and t.dec for t in plain)
            for t in plain:
                at = (t.end - self.starts[t.line]) // 5
                signed = any(x.m["pct"] or x.m["pct_after"] for d in (-1, 0, 1) for x in cols[(self.block_of.get(r), at + d)])
                fits = abs(t.value) < 1000 and any(abs(100 * (u.value / v.value - 1) - t.value) <= max(e22.tol(t), 0.06) * 1.02 for u in amounts for v in amounts if u is not v and t is not u and t is not v and v.value)
                if margin or (signed and fits):
                    t.kind, t.why = "pct", "column"
                    self.retyped += 1
        prose = [t for t in self.toks if t.row is None]
        self.ranges = 0
        for a, b in reversed(list(zip(prose, prose[1:]))):  # "$1.45 to $1.49 per share": both ends are per share
            gap = self.text[a.end: b.start]
            if b.kind == "per_share" and a.kind == "level" and not a.m["unit"] and abs(a.value) < 1000 and RANGE.fullmatch(gap):
                a.kind, a.why = "per_share", "range"
                self.ranges += 1


def text_mark(text: str, t: e22.Tok, _old=e124.text_mark) -> bool:
    return _old(text, t) or (t.row is None and t.dec == 0 and bool(re.search(r"\bpages?\s+(?:\d+\s*(?:,|and|to|through|-|–)\s*)*$", text[max(0, t.start - 40): t.start], re.I)))


def close_holes(view: str, ident: dict, pseudo: str, year: int) -> tuple[str, dict]:
    n: collections.Counter = collections.Counter()

    def sub(rx, new, s, key, flags=0):
        s, k = re.subn(rx, new, s, flags=flags)
        n[key] += k
        return s
    for w in {w for name in ident["names"][:1] for w in re.findall(r"[A-Za-z][A-Za-z’'\-]{3,}", name) if not e22.is_common(w)}:
        view = sub(rf"(?<![A-Za-z\[]){re.escape(w)}(?![a-z])", pseudo, view, "name_words", re.I)
    view = sub(rf"{re.escape(pseudo)}(?:\s+{re.escape(pseudo)})+", pseudo, view, "doubled")
    view = sub(r"(\[Name \d+\])&[A-Z]{1,2}\b", r"\1", view, "ampersand_names")
    known: dict[str, str] = {}
    last = max((int(x) for x in re.findall(r"\[Person (\d+)\]", view)), default=0)

    def person(m):
        who = next(g for g in m.groups() if g)
        if NO_PERSON.match(who) or re.fullmatch(r"\[Person \d+\]", who) or e124.accounting(who):
            return m.group(0)
        n["beside_post"] += 1
        return known.setdefault(who, f"[Person {last + len(known) + 1}]")
    view = "\n".join(x if is_table(x) else SAID.sub(person, BESIDE_POST.sub(person, x)) for x in view.split("\n"))
    for who in known:  # the first name alone, with Mr. or Ms., or a name that stands elsewhere
        view = view.replace(who, known[who]) if len(who.split()) > 1 else view
    view = sub(r"\bAct\s+of\s*(?:Year T(?:-\d+)?|1[89]\d\d|20\d\d)", "Act", view, "acts")
    view = "\n".join(x if is_table(x) else sub(r"(?:(?:[Ff]iscal|[Yy]ear) )?Year T-(?:[6-9]|\d\d+)\b", "an earlier year", x, "old_years") for x in view.split("\n"))

    def heads(m):
        a, b = round(float(m.group(1))), round(float(m.group(2)))
        if (a - year % 100, b - year % 100) not in ((0, -1), (-1, -2), (1, 0)):
            return m.group(0)
        n["column_heads"] += 1
        return " vs. ".join("Year T" + (f"{x - year % 100:+d}" if x != year % 100 else "") for x in (a, b))
    view = re.sub(r"(?<![\d.$,])['’]?(\d\d(?:\.\d+)?)\s+vs?\.?\s+['’]?(\d\d(?:\.\d+)?)(?![\d%])(?!\.\d)", heads, view)
    view = sub(r"(\[State\],?) {1,2}\d{5}(?:-\d{4})?(?![\d,.])", r"\1", view, "postcodes")
    kept = [x for x in view.split("\n") if not STREET.match(x.strip())]
    n["addresses"] = view.count("\n") + 1 - len(kept)
    return "\n".join(kept), {**n, "people": known}


def make_view(raw: str, ep: dict, ident: dict, series: list[dict], rare: dict) -> tuple[str, list[dict], dict]:
    """EXP-0124's view with the shorter list of first names, then without boilerplate."""
    keep = e66.FIRSTNAMES, e124.text_mark, e22.PERSON, e69.Doc
    e66.FIRSTNAMES, e124.text_mark, e22.PERSON, e69.Doc = e66.FIRSTNAMES - NOT_FIRST, text_mark, f"(?-i:{e22.PERSON})", Doc
    raw = re.sub(r"https?://[^\s)\]>]+", "[website]", PHONE.sub("[phone]", raw))
    try:
        full, rec = e124.make_view(KEEP_WHOLE.sub(lambda m: m.group(0)[0] + "" + m.group(0)[1:], raw), ep, ident, series, rare)
    finally:
        e66.FIRSTNAMES, e124.text_mark, e22.PERSON, e69.Doc = keep
    view, gone = drop_boilerplate(full)
    d = Doc(e22.clean(raw), int(ep["quarter_end"][:4]))
    rec["retyped"], rec["ranges"] = d.retyped, d.ranges
    view, rec["holes"] = close_holes(view, ident, rec["pseudonym"], int(ep["quarter_end"][:4]))
    return view, gone, rec


def turned(view: str) -> int:
    """Per-share ranges whose ends do not go up, or lie further apart than a range of guidance does."""
    return sum(not 1 <= float(b) / max(float(a), 1e-9) <= 1.45 for a, b in re.findall(r"range of \$(\d+\.\d+) (?:to|and) \$(\d+\.\d+) (?:per|a) ", view))


def prose_chars(view: str) -> int:
    return sum(len(x.strip()) for x in view.split("\n") if x.strip() and not is_table(x))


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    (OUT / "views").mkdir(parents=True, exist_ok=True)
    rare, series, clues = {k: v for k, v in e66.load_rare().items() if not e124.accounting(k)}, e22.load_series(), e66.clue_terms()
    zf = zipfile.ZipFile(e22.BULK)
    rows, dropped = [], []
    for ep in e66.episodes():
        raw = e22.text_path(ep).read_text(encoding="utf-8")
        ident = e22.identity(ep["cik"], zf)
        view, gone, rec = make_view(raw, ep, ident, series.get(ep["cik"], []), rare)
        (OUT / "views" / f"{ep['episode']:03d}.txt").write_text(view, encoding="utf-8")
        old = (e124.OUT / "views" / f"{ep['episode']:03d}.txt").read_text(encoding="utf-8")
        a, b = e124.core_lines(e22.clean(raw)), e124.core_lines(view)
        terms = [t.lower() for t in clues.get(ep["episode"], ())]
        dropped += [{"episode": ep["episode"], **g} for g in gone]
        rows.append({"episode": ep["episode"], "group": ep["group"], "ticker": ep["ticker"], "prose_before": prose_chars(old), "prose": prose_chars(view), "dropped": dict(collections.Counter(g["kind"] for g in gone)),
                     "core_raw": sum(a.values()), "core_lost": sum((a - b).values()), "clues_before": sum(t in old.lower() for t in terms), "clues": sum(t in view.lower() for t in terms),
                     "persons_before": len(re.findall(r"\[Person \d+\]", old)), "persons": len(re.findall(r"\[Person \d+\]", view)), "person_as_word": len(re.findall(r"\[Person \d+\] (?:Share|Diluted|Common|Basic|Partnership|Year)\b", view)),
                     "holes": rec["holes"], "retyped": rec["retyped"], "ranges": rec["ranges"], "reversed_before": turned(old), "reversed": turned(view), "name_left": e22.residual_identity(view, ident)[:5], "relations": rec.get("relations")})
    (OUT / "dropped.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in dropped), encoding="utf-8")
    tot = lambda k: sum(r[k] for r in rows)  # noqa: E731
    rep = {"views": len(rows), "prose_characters": [tot("prose_before"), tot("prose")], "paragraphs_dropped": dict(collections.Counter(d["kind"] for d in dropped if not d["head"])),
           "dropped_with_a_figure": sum(bool(FIGURE.search(d["text"])) for d in dropped), "views_without_any_drop": [r["ticker"] for r in rows if not r["dropped"]],
           "core_line_items": [tot("core_raw"), tot("core_lost")], "clue_terms_left": [tot("clues_before"), tot("clues")], "person_codes": [tot("persons_before"), tot("persons")], "person_for_a_common_word": tot("person_as_word"),
           "views_with_a_hidden_name_left": [(r["ticker"], r["name_left"]) for r in rows if r["name_left"]], "relations_hold": [sum(r["relations"][k] for r in rows if r["relations"]) for k in ("hold", "of")],
           "holes_closed": dict(sum((collections.Counter({k: v for k, v in r["holes"].items() if k != "people"}) for r in rows), collections.Counter())),
           "percentages_read_as_amounts_before": [tot("retyped"), sum(r["retyped"] > 0 for r in rows)],
           "range_ends_read_as_amounts_before": [tot("ranges"), sum(r["ranges"] > 0 for r in rows)], "per_share_ranges_far_apart": [tot("reversed_before"), tot("reversed")], "least_prose": sorted((r["prose"], r["ticker"]) for r in rows)[:6]}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


def dropped(a: argparse.Namespace) -> None:
    for d in map(json.loads, (OUT / "dropped.jsonl").read_text(encoding="utf-8").splitlines()):
        if (a.kind in (None, d["kind"])) and not d["head"] and (not a.numbers or re.search(r"\d", re.sub(r"\[[^\]]*\]|Year T(?:[+-]\d+)?", "", d["text"]))):
            print(d["episode"], d["kind"], "|", d["text"][: a.chars])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    sub.add_parser("people").set_defaults(fn=lambda a: [print(r["ticker"], r["holes"]["people"]) for r in json.loads((OUT / "check.json").read_text(encoding="utf-8"))["rows"] if r["holes"]["people"]])
    s = sub.add_parser("dropped")
    s.add_argument("--numbers", action="store_true")
    s.add_argument("--kind")
    s.add_argument("--chars", type=int, default=400)
    s.set_defaults(fn=dropped)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
