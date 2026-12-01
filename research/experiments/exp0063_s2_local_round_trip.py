"""EXP-0063: round-trip translation by a local model, small feasibility test (S2 blinding wave 3, M3)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0063 (2026-12-01). Three old episodes
of EXP-0026 (seed 20261201); the opening paragraphs of each release's fully blinded view (EXP-0026/0028;
about 6,000 characters);
numbers replaced by placeholders, then English -> Chinese -> German -> English with Qwen3.5-9B
(MLX 4-bit, on the drive), thinking off, greedy; placeholders restored. `attack` writes six items
for EXP-0028's attacker (original and round-trip excerpt per episode).

    conda run --no-capture-output -n py313 python research/experiments/exp0063_s2_local_round_trip.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0063_s2_local_round_trip.py attack
    (exp0023 emit --run exp0063 --items s2/exp0063/items_attack.jsonl; exp0027 run; exp0023 ingest)
    conda run --no-capture-output -n nlab python research/experiments/exp0063_s2_local_round_trip.py report
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

DRIVE = Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab")
OUT = DRIVE / "s2" / "exp0063"
HF = Path("/Volumes/Seagate Backup Plus Drive/DATA/huggingface")
MODEL = HF / "models--mlx-community--Qwen3.5-9B-MLX-4bit" / "snapshots" / "938d8919941c6e7efd3c7150eff7fe9d12afa631"
SEED = 20261201
N_EPISODES = 3
EXCERPT_CHARS = 6000
CHUNK_CHARS = 1500
HOPS = (("English", "Chinese"), ("Chinese", "German"), ("German", "English"))
NUM = re.compile(r"(?:US)?\$\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:million|billion|thousand|trillion))?"
                 r"|\d[\d,]*(?:\.\d+)?\s?(?:%|percent|basis points|million|billion|thousand)"
                 r"|\b\d[\d,]*(?:\.\d+)?\b")
TOKEN = "⟦N{}⟧"


def episodes() -> list[dict]:
    key = [json.loads(line) for line in open(DRIVE / "s2" / "exp0026" / "key.jsonl", encoding="utf-8")]
    old = [k for k in key if k["group"] == "old"]
    return sorted(random.Random(SEED).sample(old, N_EPISODES), key=lambda k: k["episode"])


def blinded_text(k: dict) -> str:
    """EXP-0026's fully blinded view of the release (names, dates, scaling, noise), as EXP-0028's attacker saw it."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import exp0028_s2b_attacker as e28
    for line in open(DRIVE / "s2" / "exp0028" / "items.jsonl", encoding="utf-8"):
        it = json.loads(line)
        if it["id"] == f"a{k['episode']:03d}":
            doc = it["prompt"][len(e28.PROMPT):]
            return doc.split("The earnings release:\n\n", 1)[1]
    raise SystemExit(f"no blinded view for episode {k['episode']}")


def excerpt(text: str) -> str:
    out, n = [], 0
    for para in re.split(r"\n\s*\n", text):
        if n + len(para) > EXCERPT_CHARS and out:
            break
        out.append(para.strip())
        n += len(para)
    return "\n\n".join(p for p in out if p)


def protect(text: str) -> tuple[str, dict]:
    table = {}

    def sub(m):
        t = TOKEN.format(len(table))
        table[t] = m.group(0)
        return t
    return NUM.sub(sub, text), table


def restore(text: str, table: dict) -> str:
    for t, v in table.items():
        text = text.replace(t, v)
    return text


def chunks(text: str) -> list[str]:
    out, cur = [], ""
    for para in text.split("\n\n"):
        if cur and len(cur) + len(para) > CHUNK_CHARS:
            out.append(cur)
            cur = ""
        cur = (cur + "\n\n" + para) if cur else para
    if cur:
        out.append(cur)
    return out


def translate(model, tok, text: str, src: str, tgt: str) -> str:
    from mlx_lm import generate
    parts = []
    for c in chunks(text):
        msg = [{"role": "user", "content": f"Translate the following text from {src} into {tgt}. Keep every token of the form ⟦N12⟧ exactly as it is, in the right place. Output only the translation.\n\n{c}"}]
        prompt = tok.apply_chat_template(msg, add_generation_prompt=True, tokenize=False, enable_thinking=False)
        parts.append(generate(model, tok, prompt, max_tokens=4 * len(c) // 3 + 200).strip())
    return "\n\n".join(parts)


def run(_: argparse.Namespace) -> None:
    from mlx_lm import load
    OUT.mkdir(parents=True, exist_ok=True)
    model, tok = load(str(MODEL))
    rows = []
    for k in episodes():
        ex = excerpt(blinded_text(k))
        prot, table = protect(ex)
        hops, cur, t0 = [], prot, time.time()
        for src, tgt in HOPS:
            t1 = time.time()
            cur = translate(model, tok, cur, src, tgt)
            hops.append({"to": tgt, "text": cur, "seconds": round(time.time() - t1, 1),
                         "placeholders_kept": sum(cur.count(t) == 1 for t in table), "placeholders": len(table)})
            print(k["episode"], k["ticker"], tgt, hops[-1]["placeholders_kept"], "/", len(table), hops[-1]["seconds"], "s", flush=True)
        final = restore(cur, table)
        rows.append({"episode": k["episode"], "ticker": k["ticker"], "name": k["name"], "quarter_end": k["quarter_end"],
                     "original": ex, "protected": prot, "hops": hops, "final": final, "seconds": round(time.time() - t0, 1)})
    (OUT / "round_trip.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


def attack(_: argparse.Namespace) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import exp0026_s2b_views as e26
    import exp0028_s2b_attacker as e28
    rows = json.loads((OUT / "round_trip.json").read_text(encoding="utf-8"))
    with open(OUT / "items_attack.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            for tag, text in (("o", r["original"]), ("t", r["final"])):
                fh.write(json.dumps({"id": f"{tag}{r['episode']:03d}", "agent": e26.RECALL, "prompt": e28.PROMPT + text}, ensure_ascii=False) + "\n")
    print(f"{2 * len(rows)} items")


def report(_: argparse.Namespace) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import exp0023_s2a_dispatch as e23
    rows = json.loads((OUT / "round_trip.json").read_text(encoding="utf-8"))
    got = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / "exp0063") if r["canary_ok"]} if (e23.ROOT / "exp0063").exists() else {}
    terms = {}
    for rnd in (1, 2, 3):
        for line in open(DRIVE / "s2" / "exp0030" / f"redaction_r{rnd}.jsonl", encoding="utf-8"):
            x = json.loads(line)
            terms.setdefault(x["episode"], set()).update(t["term"] for t in x["terms"])
    rep = []
    for r in rows:
        low_o, low_f = r["original"].lower(), r["final"].lower()
        present = [t for t in terms.get(r["episode"], ()) if t.lower() in low_o]
        kept = [t for t in present if t.lower() in low_f]
        first = lambda s: (re.search(r"COMPANY_1:\s*(.*)", s or "") or [None, None])[1]  # noqa: E731
        rep.append({"episode": r["episode"], "ticker": r["ticker"], "chars_original": len(r["original"]), "chars_final": len(r["final"]),
                    "placeholders": [(h["to"], h["placeholders_kept"], h["placeholders"]) for h in r["hops"]],
                    "seconds": r["seconds"], "clue_phrases_in_original": len(present), "kept_verbatim": len(kept), "kept": kept[:10],
                    "attacker_original": first(got.get(f"o{r['episode']:03d}")), "attacker_round_trip": first(got.get(f"t{r['episode']:03d}"))})
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("run", run), ("attack", attack), ("report", report)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
