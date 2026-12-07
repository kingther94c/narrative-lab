"""EXP-0122: prose of the base views rewritten (M2) and translated there and back (M3), S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0122 (2026-12-07); design
research/design/s2_blinding_wave3.md §3.3, §3.4, §5.5. Claude Sonnet 5.5 without tools, through
EXP-0027's transport. Tables stay as they are. Numbers, names, codes and years in prose are marks
that code puts back. Stages: m2; m3zh, m3de, m3en (each takes the one before). A paragraph whose
marks do not all come back is sent once more (stage + "r"), and left out if it fails again.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0122_s2_prose_rewrites.py prepare --set dev --stage m2      # then emit, run, ingest (run name exp0122)
    $P/exp0122_s2_prose_rewrites.py prepare --set dev --stage m2 --retry
    $P/exp0122_s2_prose_rewrites.py assemble --set dev --design m2
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0124_s2_base_blinding_v22 as e124  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0122"
RUN = "exp0122"
SEED = 20261208
AGENT = "roster-claude-sonnet-5-5"
CHAIN = {"m2": None, "m3zh": None, "m3de": "m3zh", "m3en": "m3de"}

RULES = """Copy every mark such as ⟦N12⟧, ⟦Y3⟧ or ⟦E5⟧ unchanged, each exactly as often as it occurs in its paragraph and attached to the same thing. N marks stand for numbers with their units, Y marks for years, E marks for names and codes. Do not merge, split, reorder or leave out paragraphs.

Reply with every paragraph under its number, as [P1] followed by its text, and nothing else.
"""
PROMPT = {
    "m2": """Below are numbered paragraphs from a company's earnings release. Rewrite every paragraph in plain, neutral English, so that nobody could tell from the wording which company wrote it.

Keep every fact and every statement about demand, prices, costs, margins, guidance and one-off items, with its direction, its strength and its hedging, and who says it.
Change slogans, taglines, strategy names and set phrases; branded names of programmes, products, segments and measures (use a plain description of what they are); characteristic sentence patterns and headings; customary legal and closing formulas (say the same in ordinary words).
Add nothing: no fact, no opinion, no guess about the company. Drop no fact.

""" + RULES,
    "m3zh": "Translate the numbered English paragraphs below, from a company's earnings release, into Chinese. Translate the whole meaning into natural Chinese; add nothing and drop nothing.\n\n" + RULES,
    "m3de": "Translate the numbered Chinese paragraphs below, from a company's earnings release, into German. Translate the whole meaning into natural German; add nothing and drop nothing.\n\n" + RULES,
    "m3en": "Translate the numbered German paragraphs below, from a company's earnings release, into English. Translate the whole meaning into natural English; add nothing and drop nothing.\n\n" + RULES,
}
YEAR_MARK = r"(?:(?:[Ff]iscal\s+)?(?:[Yy]ear\s+)?Year T(?:[+\-]\d+)?)"
ENTITY = r"(?:\[[A-Za-z]+(?: \d+)?\]|Company [A-Z]\b|Segment [A-Z]\d*\b|Product \d+\b)"
NUMBER = r"(?:(?:\((?=[$€£\d]))?(?:(?<![\w\]])[+\-−](?=[$€£\d]))?(?:[$€£]\s?)?(?:\((?=\d))?\d[\d,]*(?:\.\d+)?\)?(?:\s?(?:%|percent\b|basis points?\b|bps\b|million\b|billion\b|thousand\b|trillion\b|[MBK]\b|x\b))?)"
MARKED = re.compile(f"(?P<y>{YEAR_MARK})|(?P<e>{ENTITY})|(?P<n>{NUMBER})")
MARK = re.compile(r"⟦[NYE]\d+⟧")


def is_table(line: str) -> bool:
    s = line.strip()
    return bool(e22.row_label(line)) or bool(re.fullmatch(r"[─━=_\-—\s|]+", s)) or (len(re.findall(r"\S\s{3,}\S", s)) >= 1) or (len(re.findall(r"\d", s)) > 0.35 * max(1, len(s)))


def split(view: str) -> list[dict]:
    """Lines of the view in order: 't' kept as they are, 'p' prose (three words and more, outside tables)."""
    lines = view.split("\n")
    tab = [is_table(x) for x in lines]
    out = []
    for i, line in enumerate(lines):
        near = any(tab[j] for j in range(max(0, i - 2), min(len(lines), i + 3)) if j != i)
        words = len(re.findall(r"[A-Za-z]{2,}", line))
        prose = not tab[i] and (words >= 12 or (words >= 3 and not near))
        out.append({"kind": "p" if prose else "t", "text": line})
    return out


def protect(text: str, table: dict[str, str]) -> str:
    def sub(m):
        if not m["n"]:  # the same name, code or year keeps its mark throughout
            old = next((k for k, v in table.items() if v == m.group(0) and k[1] != "N"), None)
            if old:
                return old
        k = f"⟦{'Y' if m['y'] else 'E' if m['e'] else 'N'}{len(table) + 1}⟧"
        table[k] = m.group(0)
        return k
    return MARKED.sub(sub, text)


def source(ep: int) -> tuple[list[dict], dict[int, str], dict[str, str]]:
    parts = split((e124.OUT / "views" / f"{ep:03d}.txt").read_text(encoding="utf-8"))
    table: dict[str, str] = {}
    paras, n = {}, 0
    for p in parts:
        if p["kind"] == "p":
            n += 1
            p["n"] = n
            paras[n] = protect(p["text"].strip(), table)
    return parts, paras, table


def episodes(which: str) -> list[int]:
    key = e26.load(e26.OUT / "key.jsonl")
    if which == "gate":
        return [k["episode"] for k in key if k["group"] == "old"]
    return sorted(random.Random(SEED).sample([k["episode"] for k in key if k["group"] == "clean"], 3))


def replies() -> dict[str, str]:
    return {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]} if (e23.ROOT / RUN / "record.jsonl").exists() else {}


def parse(reply: str) -> dict[int, str]:
    return {int(m.group(1)): re.sub(r"\s+", " ", m.group(2)).strip() for m in re.finditer(r"\[P(\d+)\]\s*(.*?)(?=\n\s*\[P\d+\]|\Z)", reply, re.S)}


def good(src: str, got: str | None) -> bool:
    return bool(got) and collections.Counter(MARK.findall(src)) == collections.Counter(MARK.findall(got)) and "⟦" not in MARK.sub("", got)


def stage_output(ep: int, stage: str, got: dict[str, str]) -> tuple[dict[int, str], dict[int, str], dict]:
    """Paragraphs going into a stage, the good ones coming out (first try, then retry), and counts."""
    before = CHAIN[stage]
    src = source(ep)[1] if before is None else stage_output(ep, before, got)[1]
    first, again = parse(strip_canary(got.get(f"{stage}-{ep:03d}", ""))), parse(strip_canary(got.get(f"{stage}r-{ep:03d}", "")))
    out = {n: (first[n] if good(t, first.get(n)) else again[n]) for n, t in src.items() if good(t, first.get(n)) or good(t, again.get(n))}
    return src, out, {"in": len(src), "ok_first": sum(good(t, first.get(n)) for n, t in src.items()), "ok": len(out)}


def strip_canary(reply: str) -> str:
    return re.sub(r"\n+\s*ITEM \S+\s*\Z", "", reply.strip())


def prepare(a: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    got, n, chars = replies(), 0, 0
    path = OUT / f"items_{a.set}_{a.stage}{'r' if a.retry else ''}.jsonl"
    with open(path, "w", encoding="utf-8") as fh:
        for ep in episodes(a.set):
            src, ok, _ = stage_output(ep, a.stage, got)
            todo = {k: t for k, t in src.items() if k not in ok} if a.retry else src
            if not todo:
                continue
            body = "\n\n".join(f"[P{k}] {t}" for k, t in todo.items())
            fh.write(json.dumps({"id": f"{a.stage}{'r' if a.retry else ''}-{ep:03d}", "agent": AGENT, "prompt": PROMPT[a.stage] + "\n" + body}, ensure_ascii=False) + "\n")
            n, chars = n + 1, chars + len(body)
    print(f"[prepare] {n} items, {chars:,} characters -> {path}")


def assemble(a: argparse.Namespace) -> None:
    e22.need_drive()
    got, last = replies(), {"m2": "m2", "m3": "m3en"}[a.design]
    (OUT / a.design).mkdir(parents=True, exist_ok=True)
    rows = []
    for ep in episodes(a.set):
        parts, paras, table = source(ep)
        _, out, _ = stage_output(ep, last, got)
        lines, left = [], 0
        for p in parts:
            if p["kind"] == "t":
                lines.append(p["text"])
            elif p["n"] in out:
                lines.append(MARK.sub(lambda m: table[m.group(0)], out[p["n"]]))
            else:
                left += 1
        view = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
        (OUT / a.design / f"{ep:03d}.txt").write_text(view, encoding="utf-8")
        stages = [last] if a.design == "m2" else ["m3zh", "m3de", "m3en"]
        src_words, new_words = (sum(len(x.split()) for x in d.values()) for d in (paras, out))
        shared = [len(grams(paras[k]) & grams(v)) / max(1, len(grams(paras[k]))) for k, v in out.items() if len(paras[k].split()) >= 12]
        rows.append({"episode": ep, "paragraphs": len(paras), "left_out": left, "marks": len(table), "words": [src_words, new_words],
                     "five_word_runs_kept": round(sum(shared) / max(1, len(shared)), 3), "stages": {s: stage_output(ep, s, got)[2] for s in stages}})
    rep = {"design": a.design, "views": len(rows), "paragraphs": sum(r["paragraphs"] for r in rows), "left_out": sum(r["left_out"] for r in rows),
           "length_ratio": round(sum(r["words"][1] for r in rows) / sum(r["words"][0] for r in rows), 3),
           "five_word_runs_kept": round(sum(r["five_word_runs_kept"] for r in rows) / len(rows), 3), "rows": rows}
    (OUT / f"assemble_{a.set}_{a.design}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "rows"}, indent=1))
    for r in rows[:4]:
        print(r)


def grams(t: str) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z]+", MARK.sub(" ", t).lower())
    return {tuple(w[i: i + 5]) for i in range(len(w) - 4)}


def show(a: argparse.Namespace) -> None:
    got = replies()
    _, paras, table = source(a.episode)
    back = lambda s: MARK.sub(lambda m: table[m.group(0)], s)  # noqa: E731
    out = {d: stage_output(a.episode, s, got)[1] for d, s in (("m2", "m2"), ("m3", "m3en"))}
    for k in list(paras)[a.start: a.start + a.n]:
        print(f"\n[P{k}] {back(paras[k])}")
        for d in ("m2", "m3"):
            print(f"  {d}: {back(out[d][k]) if k in out[d] else '-'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--set", choices=("dev", "gate"), required=True)
    p.add_argument("--stage", choices=tuple(CHAIN), required=True)
    p.add_argument("--retry", action="store_true")
    p.set_defaults(fn=prepare)
    q = sub.add_parser("assemble")
    q.add_argument("--set", choices=("dev", "gate"), required=True)
    q.add_argument("--design", choices=("m2", "m3"), required=True)
    q.set_defaults(fn=assemble)
    s = sub.add_parser("show")
    s.add_argument("--episode", type=int, required=True)
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--n", type=int, default=8)
    s.set_defaults(fn=show)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
