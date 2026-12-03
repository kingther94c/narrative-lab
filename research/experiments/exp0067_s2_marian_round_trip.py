"""EXP-0067: round-trip translation with small dedicated translation models (S2 wave 3, M3)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0067 (2026-12-03). Helsinki-NLP
MarianMT en-zh, zh-de, de-en (on the drive), sentence by sentence, greedy, on EXP-0063's three
excerpts with numbers as plain placeholders (N1, N2: the only form that survived a probe of six
forms on one sentence; brackets, angle brackets, letters and hashes were lost or looped). No
Claude call unless the decision rule passes.

    HF_HUB_CACHE=<drive>/huggingface HF_HUB_OFFLINE=1 conda run --no-capture-output -n py313 python research/experiments/exp0067_s2_marian_round_trip.py run
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0063_s2_local_round_trip as e63  # noqa: E402

OUT = e63.DRIVE / "s2" / "exp0067"
NAMES = ("Helsinki-NLP/opus-mt-en-zh", "Helsinki-NLP/opus-mt-zh-de", "Helsinki-NLP/opus-mt-de-en")


def sentences(text: str) -> list[str]:
    out = []
    for para in text.split("\n\n"):
        out += [s for s in re.split(r"(?<=[.!?;:])\s+", para.replace("\n", " ")) if s.strip()]
        out.append("\n\n")
    return out


def run() -> None:
    import torch
    from transformers import MarianMTModel, MarianTokenizer
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    mods = [(MarianTokenizer.from_pretrained(n), MarianMTModel.from_pretrained(n).to(dev).eval()) for n in NAMES]

    def tr(sents, tok, mod):
        out = []
        for i in range(0, len(sents), 16):
            b = tok(sents[i:i + 16], return_tensors="pt", padding=True, truncation=True).to(dev)
            with torch.no_grad():
                g = mod.generate(**b, max_new_tokens=400, num_beams=1)
            out += tok.batch_decode(g, skip_special_tokens=True)
        return out

    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in e63.episodes():
        ex = e63.excerpt(e63.blinded_text(k))
        table = {}

        def sub(m):
            t = f"N{len(table) + 1}"
            table[t] = m.group(0)
            return t
        prot = e63.NUM.sub(sub, ex)
        parts = sentences(prot)
        idx = [i for i, p in enumerate(parts) if p != "\n\n"]
        t0, cur, kept = time.time(), [parts[i] for i in idx], []
        for tok, mod in mods:
            cur = tr(cur, tok, mod)
            joined = " ".join(cur)
            kept.append(sum(len(re.findall(rf"\b{t}\b", joined)) == 1 for t in table))
        secs = round(time.time() - t0, 1)
        out_parts = list(parts)
        for i, s in zip(idx, cur):
            out_parts[i] = s
        final = " ".join(out_parts).replace(" \n\n ", "\n\n")
        for t in sorted(table, key=lambda x: -int(x[1:])):
            final = re.sub(rf"\b{t}\b", table[t], final)
        rows.append({"episode": k["episode"], "ticker": k["ticker"], "chars": len(ex), "placeholders": len(table),
                     "kept_per_hop": kept, "seconds": secs, "original": ex, "final": final})
        print(k["ticker"], len(ex), "chars", secs, "s", "kept", kept, "/", len(table), flush=True)
    (OUT / "round_trip.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    run()
