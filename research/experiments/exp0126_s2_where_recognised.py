"""EXP-0126: does the attacker know the company from the tables or from the prose? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, Reserved, EXP-0126 (2026-12-08). Ten clean episodes of
EXP-0026 that neither the gate nor EXP-0122's development uses, EXP-0125's base, four texts each: whole
view, tables alone, prose alone, prose alone in EXP-0122's m2b rewrite. EXP-0028's attacker, one call each.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0122_s2_prose_rewrites.py prepare --set diag --stage m2b      # rewrites first, run name exp0122
    $P/exp0126_s2_where_recognised.py prepare                           # then emit, run, ingest (run name exp0126)
    $P/exp0126_s2_where_recognised.py score
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0028_s2b_attacker as e28  # noqa: E402
import exp0122_s2_prose_rewrites as e122  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0126"
TEXTS = ("whole", "tables", "prose", "prose_m2b")


def texts(ep: int, got: dict[str, str]) -> dict[str, str]:
    parts, _, table = e122.source(ep)
    out = e122.stage_output(ep, "m2b", got)[1]
    join = lambda xs: re.sub(r"\n{3,}", "\n\n", "\n".join(xs)).strip()  # noqa: E731
    return {"whole": join(p["text"] for p in parts), "tables": join(p["text"] for p in parts if p["kind"] == "t"),
            "prose": "\n\n".join(p["text"].strip() for p in parts if p["kind"] == "p"),
            "prose_m2b": "\n\n".join(e122.MARK.sub(lambda m: table[m.group(0)], out[p["n"]]) for p in parts if p["kind"] == "p" and p["n"] in out)}


def prepare(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    got, n = e122.replies(), 0
    prompt = e28.PROMPT.replace("ratios from earlier filings and an earnings release", "an earnings release")
    with open(OUT / "items.jsonl", "w", encoding="utf-8") as fh:
        for ep in e122.episodes("diag"):
            t = texts(ep, got)
            assert t["prose_m2b"], f"no rewrite for episode {ep}"
            for k in TEXTS:
                fh.write(json.dumps({"id": f"w-{k}-{ep:03d}", "agent": e28.AGENT, "prompt": prompt + t[k]}, ensure_ascii=False) + "\n")
                n += 1
    print(f"[prepare] {n} items -> {OUT / 'items.jsonl'}")


def score(_: argparse.Namespace) -> None:
    key = {k["episode"]: k for k in e26.load(e26.OUT / "key.jsonl")}
    rows = []
    for r in e23.records(e23.ROOT / "exp0126"):
        if not r["canary_ok"]:
            continue
        _, name, ep = r["id"].split("-")
        k = key[int(ep)]
        g = dict(re.findall(r"COMPANY_([123]):\s*(.*)", r["reply"]))
        q = re.search(r"QUARTER_END:\s*(\d{4})-(\d{2})", r["reply"])
        c = re.search(r"CONFIDENCE:\s*(\d{1,3})", r["reply"])
        clue = re.search(r"CLUES:\s*(.*?)(?:\n\s*ITEM|\Z)", r["reply"], re.S)
        rows.append({"episode": int(ep), "ticker": k["ticker"], "text": name, "top1": e28.hit(g.get("1", ""), k), "top3": any(e28.hit(x, k) for x in g.values()),
                     "quarter": bool(q) and f"{q.group(1)}-{q.group(2)}" == k["quarter_end"][:7], "confidence": int(c.group(1)) if c else None, "guess": g.get("1"), "clues": clue.group(1).strip() if clue else ""})
    out = {}
    for t in TEXTS:
        rs = [r for r in rows if r["text"] == t]
        out[t] = {"n": len(rs), **{f: sum(r[f] for r in rs) for f in ("top1", "top3", "quarter")}, "both": sum(r["top1"] and r["quarter"] for r in rs), "confidence": sorted(r["confidence"] or 0 for r in rs)}
    (OUT / "score.json").write_text(json.dumps({"summary": out, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1))
    for r in sorted(rows, key=lambda r: (TEXTS.index(r["text"]), r["episode"])):
        print(r["text"], r["ticker"], "|", r["guess"], "|", r["confidence"], "|", r["clues"][:420])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (prepare, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
