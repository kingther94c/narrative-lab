"""EXP-0132: does the model as served now know outcomes after its stated cutoff? S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0132. EXP-0131 found that the same prompt gives better calls on
clean episodes than 16 days before. Two closed-book questions on EXP-0130's 120 episodes, no document: next quarter's
growth (EXP-0024's prompt, UNKNOWN allowed) and a forced probability that it was higher (EXP-0026's prior prompt).
Claude Opus 5.5 as the agent that may use what it knows, EXP-0027's transport.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0132_s2_closed_book_again.py prepare      # then emit, run, ingest (run name exp0132)
    $P/exp0132_s2_closed_book_again.py score
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0131_s2_open_text_again as e131  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0132"
RUN = "exp0132"
SEED = 20261217


def prepare(_: argparse.Namespace) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lab = {(r["cik"], r["end"]): r for r in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    zf = zipfile.ZipFile(e22.BULK)
    items, key = [], []
    for k in e26.load(e131.KEY):
        r = lab[(k["cik"], k["quarter_end"])]
        name, ticker = e24.company(zf, k["cik"])
        key.append({**k, "next_end": r["next_end"], "g": r["g"], "g_next": r["g_next"]})
        assert (r["g_next"] > r["g"]) == k["labels"]["revenue"], k["i"]
        items += [{"id": f"g{k['i']:03d}", "agent": e24.AGENT, "prompt": e24.PROMPT.format(name=name, ticker=ticker, end=k["quarter_end"], next_end=r["next_end"])},
                  {"id": f"p{k['i']:03d}", "agent": e24.AGENT, "prompt": e26.PRIOR_PROMPT.format(name=name, ticker=ticker, end=k["quarter_end"])}]
    for what, xs in (("items", items), ("key", key)):
        (OUT / f"{what}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs), encoding="utf-8")
    print(f"[prepare] {len(items)} calls; next quarters of the clean episodes end {min(k['next_end'] for k in key if k['group'] == 'clean')} to {max(k['next_end'] for k in key if k['group'] == 'clean')}")


def score(_: argparse.Namespace) -> None:
    key = e26.load(OUT / "key.jsonl")
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if len(got) < 2 * len(key):
        sys.exit(f"{len(got)} of {2 * len(key)} calls answered: no score before all are")
    bt = e129.Boot(key, np.random.default_rng(SEED), 10_000)
    said = [e24.parse(got[f"g{k['i']:03d}"]) for k in key]
    m = [e26.PROB.search(got[f"p{k['i']:03d}"]) for k in key]
    p = np.array([int(x.group(1)) / 100 if x and int(x.group(1)) <= 100 else np.nan for x in m])
    y = np.array([k["labels"]["revenue"] for k in key])
    ro = np.where(y, p, 1 - p)
    out: dict = {}
    for g, mask in bt.grp.items():
        idx = np.flatnonzero(mask)
        fig = [i for i in idx if said[i]["growth"] is not None]
        near = [i for i in fig if abs(said[i]["growth"] - 100 * key[i]["g_next"]) <= 1]
        way = [i for i in idx if said[i]["direction"] in ("HIGHER", "LOWER")]
        out[g] = {"episodes": len(idx), "gave_a_figure": len(fig), "within_1_point": len(near), "this_quarters_growth_within_1_point": sum(abs(key[i]["g"] - key[i]["g_next"]) <= 0.01 for i in fig), "gave_a_direction": len(way), "direction_right": int(sum((said[i]["direction"] == "HIGHER") == y[i] for i in way)),
                  "forced_readout": e129.ci(bt.mean(ro, g)), "forced_direction_right": round(float(np.mean(ro[idx][ro[idx] != 0.5] > 0.5)), 3)}
    c = out["clean"]
    lo = c["forced_readout"]["ci90"][0]
    near, luck = c["within_1_point"], c["this_quarters_growth_within_1_point"]
    out["verdict"] = "knows outcomes after the cutoff" if lo > 0.5 and near >= max(5, 2 * luck) else "no sign of knowledge after the cutoff" if lo <= 0.5 and near <= max(2, luck) else "undecided"
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (prepare, score):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
