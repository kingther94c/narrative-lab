"""EXP-0065: noise engine v2 of S2 blinding wave 3 (fix forward of EXP-0064)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0065 (2026-12-01). As EXP-0064, plus:
whole numbers below 100 are noised; a percentage in prose takes the new value of the table growth
rate or margin it repeats, or is recomputed from the two amounts in its paragraph whose ratio or
growth it states; three numbers of one kind in a sentence with a + b = c keep the sum. Every link
found is re-tested on the output at its new printed precision. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0065_s2_noise_engine_v2.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0065_s2_noise_engine_v2.py show --episode 31
"""

from __future__ import annotations

import argparse
import bisect
import collections
import itertools
import json
import math
import random
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0064_s2_noise_engine as e64  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0065"
BP, PCT_BOUND, DROP, SEED = e64.BP, e64.PCT_BOUND, e64.DROP, e64.SEED
AMOUNT = ("level", "shares", "per_share", "other")
ID_BEFORE = re.compile(r"(?:\b(?:table|note|notes|no|nos|item|exhibit|schedule|appendix|page|form|series|section|part|figure|chapter|"
                       r"phase|tier|class|model|version|step|line|route|flight|level|covid|q[1-4]|fy|h[12]|rule|article|code)\.?\s*[-–#]?\s*"
                       r"|[+#]\s*|\b(?:January|February|March|April|May|June|July|August|September|October|November|December|"
                       r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.?\s+)$", re.I)
ID_AFTER = re.compile(r"^(?:\s*(?:a\.m\.|p\.m\.|am\b|pm\b)|:\d|-\d{3,}|\)\s*\d{3}-|\s*(?:st|nd|rd|th)\b)", re.I)
COUNTED = re.compile(r"^\s+(?:[A-Za-z-]+\s+){0,2}(?:employees|people|persons|associates|team members|stores|restaurants|locations|"
                     r"units|airplanes|aircraft|planes|vehicles|cars|trucks|customers|clients|members|subscribers|accounts|users|"
                     r"countries|markets|hotels|rooms|properties|beds|sites|plants|facilities|mills|wells|rigs|vessels|ships|"
                     r"branches|offices|patients|deliveries|orders|homes|transactions|products|brands|acquisitions|"
                     r"days|weeks|months|quarters|years|hours|miles|tons|barrels|megawatts)\b", re.I)


def is_identifier(t, text: str) -> bool:
    """Numbers that name rather than measure: table and note numbers, dates, times, phones, codes, footnote marks."""
    before, after = text[max(0, t.start - 24): t.start], text[t.end: t.end + 12]
    if ID_BEFORE.search(before) or ID_AFTER.match(after):
        return True
    if t.m["open"] and t.m["close"] and not t.m["cur0"] and not t.m["cur"] and not t.m["unit"] and t.dec == 0 and abs(t.value) < 30 and t.row is None:
        return True  # a footnote mark such as (1)
    if t.dec == 0 and abs(t.value) < 1000 and re.search(r"\|\s*$", before) and re.match(r"^\s*\|", after):
        return True  # a page number between table rules
    if not t.m["cur0"] and not t.m["cur"] and not t.m["pct"] and not t.m["unit"]:
        if re.search(r"\b(?:[A-Z]{2,}[A-Za-z]*|[a-z]+[A-Z][A-Za-z]*|Boeing|Airbus|Model|Gen|Galaxy|Pixel|Windows|Xbox|Surface|PlayStation)\s?$", before):
            return True  # a product or model name such as AMONDYS 45, iPhone 15, Boeing 787
        if re.match(r"^\s?[A-Z]{2,}\b", after) and t.row is None:
            return True  # 737 MAX
    return False


def noisable_other(t, text: str) -> bool:
    """Owner, 2026-12-01: every number is noised; only identifiers (is_identifier) are left."""
    return True


def unit_of(t) -> float:
    return e22.UNITS.get(t.m["unit"].strip().rstrip("s").lower(), 1.0) if t.m["unit"] else 1.0


def val(t, new: bool = True) -> float:
    return t.new if (new and t.new is not None) else t.value


def tol(t) -> float:
    return e22.tol(t)


def boundaries(text: str) -> tuple[list[int], list[int]]:
    paras = [0] + [m.end() for m in re.finditer(r"\n\s*\n", text)]
    sents = sorted(set(paras + [m.end() for m in re.finditer(r"(?<=[.;:])\s+(?=[A-Z(•\-])", text)]))
    return paras, sents


def noise_view(raw: str, year: int, seed: int) -> tuple[str, dict]:
    rng = random.Random(seed)
    doc = e22.Doc(e22.clean(raw), year)
    saved = e22.redraw_last_digit
    e22.redraw_last_digit = e64._bp_last_digit
    try:
        rec = e22.noise(doc, rng, BP)
    finally:
        e22.redraw_last_digit = saved
    # (1) every number that EXP-0022 left without noise, small whole numbers included (not years)
    extra = collections.Counter()
    for t in doc.toks:  # identifiers are never noised, whoever set them
        if t.kind != "year" and is_identifier(t, doc.text):
            t.new = None
            extra["identifier_left"] += 1
    for t in doc.toks:
        if t.new is None and t.kind == "other" and not is_identifier(t, doc.text) and not e22.is_year(t) and not noisable_other(t, doc.text):
            extra["other_left"] += 1
            continue
        if t.new is None and t.kind in AMOUNT and t.value and not e22.is_year(t) and not is_identifier(t, doc.text):
            t.new = t.value * (1 + rng.uniform(-BP, BP))
            extra["noised_here"] += 1
        elif t.new is None and t.kind == "pct" and t.value and not is_identifier(t, doc.text):
            t.new = t.value + rng.uniform(-PCT_BOUND, PCT_BOUND)
            if t.new * t.value < 0:
                t.new = t.value
            extra["pct_noised_here"] += 1
    # EXP-0064's guard
    guard = collections.Counter()
    for t in doc.toks:
        if t.new is None or t.kind == "year":
            continue
        if t.value and t.new * t.value < 0:
            t.new = t.value * (1 + rng.uniform(-BP, BP)) if t.kind != "pct" else t.value
            guard["sign_flip_reverted"] += 1
        elif t.kind != "pct" and abs(t.new - t.value) > 3 * BP * abs(t.value) + tol(t):
            t.new = t.value * (1 + rng.uniform(-BP, BP))
            guard["outsized_capped"] += 1
        elif t.kind == "pct" and abs(t.new - t.value) > tol(t) + PCT_BOUND:
            t.new = t.value + rng.uniform(-PCT_BOUND, PCT_BOUND) if t.value else t.value
            guard["pct_capped"] += 1
    links = []  # (kind, target, sources) for re-testing
    paras, sents = boundaries(doc.text)
    para_of = lambda t: bisect.bisect_right(paras, t.start)  # noqa: E731
    sent_of = lambda t: bisect.bisect_right(sents, t.start)  # noqa: E731
    growth_ids = {id(g) for g, *_ in doc.growth}
    margin_ids = {id(c) for pr, a, d in doc.margins for c in doc.rows[pr][1]}
    table_pct = [c for c in doc.toks if c.row is not None and c.kind == "pct" and (id(c) in growth_ids or id(c) in margin_ids)]
    by_para = collections.defaultdict(list)
    for t in doc.toks:
        if t.row is None and t.kind in ("level", "per_share", "shares") and t.value:
            by_para[para_of(t)].append(t)
    done = set()
    for t in doc.toks:  # (2) and (3): percentages in prose
        if t.row is not None or t.kind != "pct" or not t.value:
            continue
        hits = {round(abs(c.new), 9): c for c in table_pct if c.new is not None and abs(abs(c.value) - abs(t.value)) <= tol(t)}
        if len(hits) == 1:
            c = next(iter(hits.values()))
            t.new = math.copysign(abs(c.new), t.value)
            links.append(("pct=table", t, [c]))
            done.add(id(t))
            continue
        cands = []
        amounts = by_para.get(para_of(t), [])
        for a, b in itertools.permutations(amounts, 2):
            av, bv = a.value * unit_of(a), b.value * unit_of(b)
            if not bv or a.kind != b.kind:
                continue
            for how, x in (("ratio", 100 * av / bv), ("growth", 100 * (av / bv - 1))):
                if abs(x - t.value) <= tol(t) and (how == "ratio" or abs(t.value) >= 0.5):
                    cands.append((how, a, b))
        if len(cands) == 1:
            how, a, b = cands[0]
            if a.new is None or b.new is None:
                continue
            av, bv = val(a) * unit_of(a), val(b) * unit_of(b)
            x = 100 * av / bv if how == "ratio" else 100 * (av / bv - 1)
            if abs(x - t.value) > tol(t) + PCT_BOUND:
                extra["pct_link_rejected"] += 1
                continue
            t.new = x
            links.append((f"pct={how}", t, [a, b]))
            done.add(id(t))
    by_sent = collections.defaultdict(list)  # (4): sums within a sentence
    for t in doc.toks:
        if t.row is None and t.value and t.kind in ("level", "pct", "per_share", "shares"):
            by_sent[sent_of(t)].append(t)
    for sid, toks in by_sent.items():
        lo = sents[sid - 1] if sid >= 1 else 0
        hi = sents[sid] if sid < len(sents) else len(doc.text)
        span = doc.text[lo:hi]
        if len(span) > 500 or len(toks) > 0.3 * max(1, len(re.findall(r"[A-Za-z]{3,}", span))):
            continue  # a table flattened into one line, not a sentence
        for c in toks:
            if id(c) in done:
                continue
            if c.new is None:
                continue
            pairs = []
            for a, b in itertools.combinations([x for x in toks if x is not c and x.kind == c.kind and x.new is not None], 2):
                sa, sb, sc = a.value * unit_of(a), b.value * unit_of(b), c.value * unit_of(c)
                fine = min(tol(a) * unit_of(a), tol(b) * unit_of(b), tol(c) * unit_of(c))
                if abs(sc) > max(abs(sa), abs(sb)) and abs(sa + sb - sc) <= fine * 1e-6 + 1e-9 * max(1.0, abs(sc)):
                    pairs.append((a, b))  # exact at the printed precision
            if len(pairs) == 1:
                a, b = pairs[0]
                x = (val(a) * unit_of(a) + val(b) * unit_of(b)) / unit_of(c)
                if abs(x - c.value) > 3 * BP * abs(c.value) + tol(c) + (PCT_BOUND if c.kind == "pct" else 0):
                    extra["sum_link_rejected"] += 1
                    continue
                c.new = x
                links.append(("sum", c, [a, b]))
                done.add(id(c))
    in_link = {id(x) for _, tt, src in links for x in [tt, *src]}  # no decimal dropped inside a kept relation
    # precision, as EXP-0064
    prec = collections.Counter()
    dec0 = {id(t): t.dec for t in doc.toks}
    for t in doc.toks:
        if t.new is None or t.kind == "year":
            continue
        if round(t.new, t.dec) == round(t.value, t.dec):
            while round(t.new, t.dec) == round(t.value, t.dec) and t.dec < min(dec0[id(t)] + 3, 4):
                t.dec += 1
            prec[f"plus_{t.dec - dec0[id(t)]}"] += 1
        elif t.dec > 0 and t.row is None and t.kind in ("level", "pct") and id(t) not in in_link and rng.random() < DROP:
            d = t.dec - 1
            if round(t.new, d) != 0 and math.copysign(1, round(t.new, d)) == math.copysign(1, t.value or 1):
                t.dec = d
                prec["one_fewer"] += 1
    # re-test every link on the printed values
    shown = lambda t: round(val(t), t.dec) * unit_of(t)  # noqa: E731
    stol = lambda t: 0.5 * 10 ** (-t.dec) * unit_of(t) + 1e-9  # noqa: E731
    ok = collections.Counter()
    fails = []
    for kind, t, src in links:
        if kind == "pct=table":
            good = abs(round(val(t), t.dec) - round(abs(val(src[0])), t.dec) * math.copysign(1, t.value)) <= 0.5 * 10 ** (-t.dec) + 1e-9
        elif kind == "sum":
            good = abs(shown(src[0]) + shown(src[1]) - shown(t)) <= stol(src[0]) + stol(src[1]) + stol(t)
        else:
            a, b = shown(src[0]), shown(src[1])
            x = 100 * a / b if kind == "pct=ratio" else 100 * (a / b - 1)
            rel_t = 100 * (stol(src[0]) / abs(a) + stol(src[1]) / abs(b)) * (abs(a / b) if kind == "pct=ratio" else abs(a / b))
            good = abs(round(val(t), t.dec) - x) <= 0.5 * 10 ** (-t.dec) + rel_t + 1e-9
        ok[(kind, good)] += 1
        if not good:
            fails.append({"kind": kind, "target": [t.raw, round(val(t), t.dec)], "sources": [[x.raw, round(val(x), x.dec)] for x in src],
                          "context": doc.text[max(0, t.start - 120): t.end + 20].replace("\n", " | ")})
    text, edits = e22.apply_numbers(doc)
    tol0 = lambda t: 0.5 * 10 ** (-dec0[id(t)]) + 1e-9  # noqa: E731
    lv = [max(0.0, abs(t.new - t.value) - tol0(t)) / abs(t.value) for t in doc.toks
          if t.new is not None and t.kind in ("level", "shares", "per_share", "other") and t.value]
    pc = [max(0.0, abs(t.new - t.value) - tol0(t)) for t in doc.toks if t.new is not None and t.kind == "pct" and id(t) not in done]
    flips = sum(1 for t in doc.toks if t.new is not None and t.value and t.new * t.value < 0)
    kinds = collections.Counter(t.kind for t in doc.toks)
    unchanged = collections.Counter(t.kind for t in doc.toks if t.new is None)
    return text, {"noise": rec, "extra": dict(extra), "guard": dict(guard), "precision": dict(prec),
                  "links": {f"{k}:{'ok' if g else 'fails'}": n for (k, g), n in ok.items()},
                  "numbers": dict(kinds), "unchanged": dict(unchanged),
                  "link_failures": fails, "max_rel_level": max(lv, default=0.0), "max_abs_pct_free": max(pc, default=0.0), "sign_flips": flips, "edits": len(edits)}


def check(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    tot = collections.Counter()
    worst = {"max_rel_level": 0.0, "max_abs_pct_free": 0.0, "sign_flips": 0}
    n = 0
    for k in e64.sample():
        p = e22.text_path(k)
        if p is None:
            continue
        n += 1
        _, rec = noise_view(p.read_text(encoding="utf-8"), int(k["quarter_end"][:4]), SEED + zlib.crc32(k["accession"].encode()) % 10_000)
        for x in ("numbers", "unchanged", "extra", "guard", "precision", "links"):
            for kind, v in rec[x].items():
                tot[f"{x}:{kind}"] += v
        worst["max_rel_level"] = max(worst["max_rel_level"], rec["max_rel_level"])
        worst["max_abs_pct_free"] = max(worst["max_abs_pct_free"], rec["max_abs_pct_free"])
        worst["sign_flips"] += rec["sign_flips"]
    rep = {"episodes": n, "totals": dict(sorted(tot.items())), **worst}
    (OUT / "check.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def show(a: argparse.Namespace) -> None:
    import difflib
    k = e64.sample()[a.episode]
    raw = e22.text_path(k).read_text(encoding="utf-8")
    text, rec = noise_view(raw, int(k["quarter_end"][:4]), SEED + zlib.crc32(k["accession"].encode()) % 10_000)
    print(json.dumps({x: rec[x] for x in ("links", "max_rel_level", "max_abs_pct_free", "sign_flips")}, indent=1))
    for line in list(difflib.unified_diff(e22.clean(raw).splitlines(), text.splitlines(), lineterm="", n=0))[:a.lines]:
        print(line[:200])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, default=0)
    s.add_argument("--lines", type=int, default=40)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
