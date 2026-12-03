"""EXP-0066: base blinding v2 of S2 wave 3 (phase 0)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0066 (2026-12-01); design
research/design/s2_blinding_wave3.md §5.3. The base every text design starts from: EXP-0065's noise,
EXP-0022's scaling, periods and names, with EXP-0022's gaps closed (years before a comma or full
stop; the first word of the company's name alone; people with initials; states after [City]) and
rare proper names replaced by data: a capitalised word or phrase that the releases of three
companies or fewer use. The view is the release text only (no ratio sheet: numbers are M5's). No
model; test companies are not opened.

    conda run --no-capture-output -n nlab python research/experiments/exp0066_s2_base_blinding_v2.py df
    conda run --no-capture-output -n nlab python research/experiments/exp0066_s2_base_blinding_v2.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0066_s2_base_blinding_v2.py show --episode 15
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0065_s2_noise_engine_v2 as e65  # noqa: E402

DRIVE = e22.DRIVE
OUT = DRIVE / "s2" / "exp0066"
SPLIT = DRIVE / "splits" / "split_v1_exp0003_companies.jsonl"
RARE = 3  # a phrase used by this many companies or fewer is identifying
GENERIC_BEFORE = {"Revenue", "Revenues", "Total", "Approximately", "About", "Over", "Nearly", "Around", "Than", "Of", "To", "From",
                  "Sales", "Income", "Earnings", "Margin", "Growth", "Up", "Down", "Increased", "Decreased", "Were", "Was", "Is",
                  "Are", "And", "With", "For", "By", "At", "In", "On", "Fiscal", "Quarter", "Year", "Week", "Weeks", "Days"}
SEED = 20261203
GENERIC_NEXT = r"(?:States|Kingdom|Nations|Arab|Way)"
STATES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|"
          "Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|"
          "Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|"
          "Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|"
          "West Virginia|Wisconsin|Wyoming|Ontario|Quebec|Alberta|British Columbia|"
          "Ala\\.|Ariz\\.|Ark\\.|Calif\\.|Colo\\.|Conn\\.|Del\\.|Fla\\.|Ga\\.|Ill\\.|Ind\\.|Kan\\.|Ky\\.|La\\.|Md\\.|Mass\\.|"
          "Mich\\.|Minn\\.|Miss\\.|Mo\\.|Mont\\.|Neb\\.|Nev\\.|N\\.H\\.|N\\.J\\.|N\\.M\\.|N\\.Y\\.|N\\.C\\.|N\\.D\\.|Okla\\.|"
          "Ore\\.|Pa\\.|R\\.I\\.|S\\.C\\.|S\\.D\\.|Tenn\\.|Tex\\.|Va\\.|Vt\\.|Wash\\.|W\\.Va\\.|Wis\\.|Wyo\\.|[A-Z]{2}(?![a-z])")
PHRASE = re.compile(r"(?<=[a-z0-9,;:)’'\"] )((?:[A-Z][A-Za-z&’'\-]*[a-z][A-Za-z&’'\-]*|[A-Z]{2,}[a-z]?)(?:\s(?:[A-Z][A-Za-z&’'\-]+|of|and|&)){0,2})\b")
ANYPOS = re.compile(r"(?<![A-Za-z])((?:[A-Z][A-Za-z&’'\-]*[a-z][A-Za-z&’'\-]*|[A-Z]{2,}[a-z]?)(?:\s(?:[A-Z][A-Za-z&’'\-]+|of|and|&)){0,2})\b")
PLACEHOLDER = re.compile(r"^(?:Name|Person|Product|City|State|Company|Year|FY|Q[1-4]|T)$")


def train_dev_ciks() -> set[str]:
    return {json.loads(line)["cik"] for line in open(SPLIT, encoding="utf-8") if json.loads(line)["side"] in ("train", "dev")}


def phrases(text: str, anywhere: bool = False) -> set[str]:
    """Capitalised words and phrases of one to three words that stand mid-sentence (or anywhere)."""
    out = set()
    for m in (ANYPOS if anywhere else PHRASE).finditer(text):
        words = m.group(1).split()
        while words and words[-1] in ("of", "and", "&"):
            words.pop()
        for n in range(1, len(words) + 1):  # the phrase and its leading sub-phrases
            p = " ".join(words[:n])
            if words[n - 1] not in ("of", "and", "&"):
                out.add(p)
    return out


TOP_SHARE = 0.7  # or: this share of the releases that use the phrase come from one company
SPECIFIC_OWN, SPECIFIC_OTHER = 0.5, 0.02  # in half the company's own releases, in at most 2% of the others'


def df(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    keep = train_dev_ciks()
    by: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    n = 0
    for d in e22.TEXT_DIRS:
        for p in d.glob("*.txt"):
            cik = p.name.split("_")[0].zfill(10)
            if cik not in keep:
                continue  # test companies are not opened
            n += 1
            for ph in phrases(p.read_text(encoding="utf-8", errors="ignore")):
                by[ph][cik] += 1  # releases of this company that use the phrase
            if n % 2000 == 0:
                print(f"[df] {n} files, {len(by)} phrases", flush=True)
    n_rel = collections.Counter()
    for c in by.values():
        pass
    for d in e22.TEXT_DIRS:  # releases per company, for the company-specific rule
        for p in d.glob("*.txt"):
            cik = p.name.split("_")[0].zfill(10)
            if cik in keep:
                n_rel[cik] += 1
    limit = SPECIFIC_OTHER * n
    specific = {ph: dict(c) for ph, c in by.items() if sum(c.values()) <= limit + max(c.values())}
    (OUT / "specific_phrases.json").write_text(json.dumps({"n_releases": n, "per_company": dict(n_rel), "phrases": specific}), encoding="utf-8")
    rare, stats = {}, collections.Counter()
    for ph, c in by.items():
        tot, top = sum(c.values()), c.most_common(1)[0][1]
        if len(c) <= RARE:
            rare[ph] = {"companies": len(c), "top_share": round(top / tot, 3), "why": "few companies"}
            stats["few_companies"] += 1
        elif top / tot >= TOP_SHARE:
            rare[ph] = {"companies": len(c), "top_share": round(top / tot, 3), "why": "one company's"}
            stats["one_company_share"] += 1
        else:
            stats["common"] += 1
    (OUT / "rare_phrases.json").write_text(json.dumps(rare), encoding="utf-8")
    print(json.dumps({"files": n, "phrases": len(by), **stats}, indent=1))


def load_rare() -> dict[str, dict]:
    return json.loads((OUT / "rare_phrases.json").read_text(encoding="utf-8"))


SPEC: dict = {}


def specific_to(cik: str) -> set[str]:
    """Phrases in at least half of this company's releases and at most 2% of other companies' releases."""
    if not SPEC:
        SPEC.update(json.loads((OUT / "specific_phrases.json").read_text(encoding="utf-8")))
    n_all, own_n = SPEC["n_releases"], SPEC["per_company"].get(cik, 0)
    if own_n < 2:
        return set()
    out = set()
    for ph, c in SPEC["phrases"].items():
        own = c.get(cik, 0)
        if own / own_n >= SPECIFIC_OWN and (sum(c.values()) - own) / max(1, n_all - own_n) <= SPECIFIC_OTHER:
            out.add(ph)
    return out


FIRSTNAMES = {w.strip() for w in open("/usr/share/dict/propernames", encoding="utf-8") if w.strip()}


def periods_v2(text: str, year: int) -> tuple[str, dict]:
    text, rec = e22.periods(text, year)
    # EXP-0022 skipped a year before a comma or full stop ("fiscal year 2021."): replace those here
    s, n = re.subn(r"(?<![\d,.$])\b((?:199|20[0-3])\d)\b(?=[,.](?!\d))", lambda m: e22.rel(int(m.group(1)), year), text)
    rec["years_before_punctuation"] = n
    return s, rec


def names_v2(text: str, ident: dict, rng: random.Random, rare: dict, own: set[str] = frozenset()) -> tuple[str, dict]:
    s, rec = e22.names(text, ident, rng)
    pseudo = rec["pseudonym"]
    extra = collections.Counter()
    # (2) the first word of the company's name, standing alone
    for core in ident["names"][:1]:
        w = core.split()[0]
        if len(w) >= 3 and w.lower() not in ("the", "inc", "corp", "group", "company"):
            s, n = re.subn(rf"\b{re.escape(w)}\b(?!\s+{GENERIC_NEXT})(?![a-z])", pseudo, s)
            extra["company_first_word"] += n
    # (3) a first name (and initial) left before a replaced surname or person
    s, n = re.subn(r"\b([A-Z][a-z]+)\s+(?:[A-Z]\.\s+)?(\[(?:Name|Person) \d+\])",
                   lambda m: m.group(2) if m.group(1) in FIRSTNAMES else m.group(0), s)
    extra["first_names_joined"] += n
    # (3b) a person anywhere: a known first name, an optional initial, a capitalised surname, an optional suffix
    people = {}
    for m in re.finditer(r"\b([A-Z][a-z]+)\s+(?:[A-Z]\.\s+)?([A-Z][a-z'’\-]{2,})(?:,?\s+(?:Jr|Sr|III|II)\.?)?", s):
        if m.group(1) in FIRSTNAMES and m.group(2) not in FIRSTNAMES | {"Company", "Inc", "Corporation"}:
            people.setdefault(m.group(0), None)
    k0 = max([int(x) for x in re.findall(r"\[Person (\d+)\]", s)], default=0)
    for i, name in enumerate(sorted(people, key=len, reverse=True)):
        s, n = re.subn(re.escape(name), f"[Person {k0 + i + 1}]", s)
        extra["people_anywhere"] += n
        last = re.split(r"\s+", name.split(",")[0])[-1]
        s, n = re.subn(rf"\b(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+{re.escape(last)}\b", f"[Person {k0 + i + 1}]", s)
        extra["people_anywhere"] += n
    # (3c) an all-capitals place opening a line, before a comma or a dash
    s, n = re.subn(r"(?m)^(\s*)([A-Z][A-Z .'\-]{2,})(?=\s*[,–—-])", r"\1[City]", s)
    extra["datelines_caps"] += n
    # (4) a state or province after [City]
    s, n = re.subn(rf"\[City\],?\s*(?:{STATES})", "[City], [State]", s)
    extra["states"] += n
    # (5) rare proper names, by data
    used = [int(x) for x in re.findall(r"\[Name (\d+)\]", s)]
    k = max(used, default=0)
    mp: dict[str, str] = {}
    for ph in sorted(phrases(s, anywhere=True), key=lambda x: -len(x)):
        if (ph in rare or ph in own) and not PLACEHOLDER.match(ph.split()[0]) and ph not in e22.KEEP:
            k += 1
            mp[ph] = f"[Name {k}]"
    for ph in sorted(mp, key=lambda x: -len(x)):
        s, n = re.subn(rf"(?<![A-Za-z]){re.escape(ph)}(?![A-Za-z])", mp[ph], s)
        extra["rare_names"] += n
    rec["v2"] = dict(extra)
    rec["rare_map"] = mp
    return s, rec


def make_view(raw: str, ep: dict, ident: dict, seed: int, rare: dict) -> tuple[str, dict]:
    rng = random.Random(seed)
    year = int(ep["quarter_end"][:4])
    f, g = e22.away_from_ten(rng, 0.2, 5.0), e22.away_from_ten(rng, 0.3, 3.0)
    orig = e22.apply_numbers
    orig_year = e22.is_year

    def is_year(t):  # EXP-0022 skips a year after "(" ("(2024 — $40.2 million)"); here it is a year
        return (not t.m["cur0"] and not t.m["cur"] and not t.m["pct"] and not t.m["unit"] and t.dec == 0
                and "," not in t.m["num"] and 1990 <= abs(t.value) <= 2035)

    def scaled(doc):  # EXP-0022's scaling, applied after EXP-0065's noise and precision
        e22.scale_all(doc, f, g)
        return orig(doc)
    orig_id = e65.is_identifier

    def is_identifier(t, text):  # also a product number after a capitalised word: Office 365, Dynamics 365
        if orig_id(t, text):
            return True
        if t.row is None and t.dec == 0 and not t.m["cur0"] and not t.m["cur"] and not t.m["pct"] and not t.m["unit"]:
            m = re.search(r"\b([A-Z][a-z]{2,})\s$", text[max(0, t.start - 20): t.start])
            if m and m.group(1) not in GENERIC_BEFORE and not re.fullmatch(e22.MONTHS.replace("\\.", ""), m.group(1)):
                return True
        return False

    e22.apply_numbers = scaled
    e22.is_year = is_year
    e65.is_identifier = is_identifier
    try:
        body, nrec = e65.noise_view(raw, year, seed)
    finally:
        e22.apply_numbers = orig
        e22.is_year = orig_year
        e65.is_identifier = orig_id
    text, prec = periods_v2(body, year)
    text, nm = names_v2(text, ident, rng, rare, specific_to(ep["cik"]))
    return text, {"f": f, "g": g, "noise_links": nrec["links"], "periods": prec, "names": nm["counts"], "v2": nm["v2"],
                  "pseudonym": nm["pseudonym"]}


def episodes() -> list[dict]:
    return [json.loads(line) for line in open(DRIVE / "s2" / "exp0026" / "key.jsonl", encoding="utf-8")]


def v1_view(ep: dict) -> str:
    import exp0028_s2b_attacker as e28
    for line in open(DRIVE / "s2" / "exp0028" / "items.jsonl", encoding="utf-8"):
        it = json.loads(line)
        if it["id"] == f"a{ep['episode']:03d}":
            return it["prompt"][len(e28.PROMPT):].split("The earnings release:\n\n", 1)[1]
    return ""


def clue_terms() -> dict[int, set[str]]:
    out: dict[int, set[str]] = collections.defaultdict(set)
    for rnd in (1, 2, 3):
        for line in open(DRIVE / "s2" / "exp0030" / f"redaction_r{rnd}.jsonl", encoding="utf-8"):
            x = json.loads(line)
            out[x["episode"]].update(t["term"] for t in x["terms"] if len(t["term"]) >= 3)
    return out


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    rare = load_rare()
    zf = zipfile.ZipFile(e22.BULK)
    clues = clue_terms()
    rows, tot = [], collections.Counter()
    (OUT / "views").mkdir(parents=True, exist_ok=True)
    for ep in episodes():
        raw = e22.text_path(ep).read_text(encoding="utf-8")
        ident = e22.identity(ep["cik"], zf)
        text, rec = make_view(raw, ep, ident, SEED + zlib.crc32(ep["accession"].encode()) % 100_000, rare)
        (OUT / "views" / f"{ep['episode']:03d}.txt").write_text(text, encoding="utf-8")
        v1 = v1_view(ep)
        low1, low2 = v1.lower(), text.lower()
        in_v1 = [t for t in clues.get(ep["episode"], ()) if t.lower() in low1]
        in_v2 = [t for t in in_v1 if t.lower() in low2]
        resid = e22.residual_identity(text, ident)
        years = len(re.findall(r"(?<![\d$])\b(?:199|20[0-3])\d\b(?![\d%])", text))
        rows.append({"episode": ep["episode"], "group": ep["group"], "ticker": ep.get("ticker"), "clues_in_v1": len(in_v1), "clues_in_v2": len(in_v2),
                     "residual_identity": resid[:10], "four_digit_years": years, "v2": rec["v2"], "kept_examples": in_v2[:8]})
        for k, v in rec["v2"].items():
            tot[k] += v
    rep = {"episodes": len(rows), "clue_terms_in_v1": sum(r["clues_in_v1"] for r in rows), "clue_terms_in_v2": sum(r["clues_in_v2"] for r in rows),
           "episodes_with_residual_identity": sum(bool(r["residual_identity"]) for r in rows),
           "four_digit_years_left": sum(r["four_digit_years"] for r in rows), "replacements_v2": dict(tot)}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    ep = next(e for e in episodes() if e["episode"] == a.episode)
    text = (OUT / "views" / f"{a.episode:03d}.txt").read_text(encoding="utf-8")
    print(text[:a.chars])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("df").set_defaults(fn=df)
    sub.add_parser("check").set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, default=0)
    s.add_argument("--chars", type=int, default=2500)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
