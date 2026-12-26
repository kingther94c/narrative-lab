"""EXP-0145: what the PM holds of February to June 2026 without the release. The name-only question by window, two models. S2

Registry: research/registry/experiment_registry.md, EXP-0145. EXP-0144 found no leak in the PM's forecasts on releases filed
February to June 2026, though the outcomes of the first two months (W0) were filed before its cutoff. Either Claude Opus 5.5 holds
little of those outcomes, or it holds them and does not use them with the release in front of it. EXP-0138's name-only question
(company, ticker and quarter; no document; the agent that may use what it knows) is asked of Opus 5.5 and of Opus 4.8, which
cannot remember any of these quarters, on W0, W1 and W2. On W2, 114 episodes have both models' answers already (EXP-0138, EXP-0142).

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0145_s2_memory_dose.py prepare     # items, then emit (run exp0145)
    $P/exp0027_s2a_cli_dispatch_v2.py run --run exp0145
    $P/exp0023_s2a_dispatch.py ingest --run exp0145
    $P/exp0145_s2_memory_dose.py score
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0138_s2_matched_yardstick as e138  # noqa: E402
import exp0142_s2_vintage_ground as e142  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0145"
RUN = "exp0145"
SEED = 20261230
DRAWS = 10_000
CHECK = 12  # rebuilt name-only prompts that must equal the ones EXP-0138 sent


def verdict(c: dict) -> str:
    lo, hi = c["ci90"]
    return "remembers" if lo > 0 else "no memory found" if lo <= 0 <= hi and hi <= 0.06 else "undecided"


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    k138 = {k["e36"]: k for k in e26.load(e138.OUT / "key.jsonl") if k["group"] == "clean"}
    win = e26.load(e142.OUT / "windows.jsonl")
    zf = zipfile.ZipFile(e22.BULK)

    def ask(x: dict) -> str:
        name, ticker = e138.e24.company(zf, x["cik"])
        return e138.NAME_ONLY.format(name=name, ticker=ticker, end=x["quarter_end"])

    rng = random.Random(SEED)
    for k in rng.sample([k for k in clean if k["i"] in k138], CHECK):
        if ask(k) != e142.stored(e138.RUN_A, f"n{k138[k['i']]['n']:03d}"):
            sys.exit(f"the rebuilt name-only prompt of clean episode {k['i']} differs from the one EXP-0138 sent: stop")
    order = sorted({k["cik"] for k in clean})
    rng.shuffle(order)
    blk = {c: b for b, c in enumerate(order)}
    per: dict = collections.defaultdict(list)
    for x in win:  # g, h: Opus 4.8 and Opus 5.5 on a window episode
        q, p = f"q{blk[x['cik']]:03d}", ask(x)
        per[x["cik"]] += [{"id": f"{q}-g{x['w']:03d}", "agent": e142.OLDER_RECALL, "prompt": p}, {"id": f"{q}-h{x['w']:03d}", "agent": e26.RECALL, "prompt": p}]
    for k in clean:  # j, k: the same on the W2 episodes EXP-0138 did not cover
        if k["i"] in k138:
            continue
        q, p = f"q{blk[k['cik']]:03d}", ask(k)
        per[k["cik"]] += [{"id": f"{q}-j{k['i']:03d}", "agent": e142.OLDER_RECALL, "prompt": p}, {"id": f"{q}-k{k['i']:03d}", "agent": e26.RECALL, "prompt": p}]
    items = []
    for c in order:
        rng.shuffle(per[c])
        items += per[c]
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    rep = {"calls": len(items), "by_kind": dict(sorted(collections.Counter(it["id"].split("-")[1][0] for it in items).items())),
           "by_agent": dict(collections.Counter(it["agent"] for it in items)), "W2_episodes_answered_before": len(k138), "rebuilt_prompts_checked": CHECK}
    (OUT / "prepare_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    e23.AGENTS.update({e142.OLDER_RECALL, e26.RECALL})
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


def score(_: argparse.Namespace) -> None:
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    k138 = {k["e36"]: k for k in e26.load(e138.OUT / "key.jsonl") if k["group"] == "clean"}
    win = e26.load(e142.OUT / "windows.jsonl")
    items = e26.load(OUT / "items.jsonl")
    new = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if any(it["id"] not in new for it in items):
        sys.exit(f"{sum(it['id'] not in new for it in items)} of {len(items)} calls of {RUN} unanswered: no score before all are")
    new = {i.split("-")[1]: t for i, t in new.items()}
    old = {r["id"].split(".")[0].split("-")[1]: r["reply"] for r in e23.records(e23.ROOT / e142.RUN) if r["canary_ok"]}
    a138 = e138.got(e138.RUN_A)
    # W2: both models' name-only replies, from this run or from the earlier ones
    w2a = {k["i"]: old.get(f"n{k['i']:03d}", "") if k["i"] in k138 else new.get(f"j{k['i']:03d}", "") for k in clean}
    w2b = {k["i"]: a138.get(f"n{k138[k['i']]['n']:03d}", "") if k["i"] in k138 else new.get(f"k{k['i']:03d}", "") for k in clean}
    rng = np.random.default_rng(SEED)
    ciks = sorted({k["cik"] for k in clean})
    ix = {c: j for j, c in enumerate(ciks)}
    draw = np.vstack([np.arange(len(ciks)), rng.integers(0, len(ciks), size=(DRAWS, len(ciks)))])  # row 0 is the sample itself

    def ci(v: np.ndarray) -> dict:
        return {"est": round(float(v[0]), 4), "ci90": [round(float(np.quantile(v[1:], 0.05)), 4), round(float(np.quantile(v[1:], 0.95)), 4)]}

    def means(rows: list[tuple[str, float]]) -> np.ndarray:
        s, n = np.zeros(len(ciks)), np.zeros(len(ciks))
        for c, v in rows:
            s[ix[c]] += v
            n[ix[c]] += 1
        return s[draw].sum(1) / n[draw].sum(1)

    def pair(x: dict, w: str) -> tuple[str, str]:
        return (w2a[x["i"]], w2b[x["i"]]) if w == "W2" else (new.get(f"g{x['w']:03d}", ""), new.get(f"h{x['w']:03d}", ""))

    cells = {"W0": [x for x in win if x["window"] == "W0"], "W1": [x for x in win if x["window"] == "W1"], "W0W1": win, "W2": clean}
    out: dict = {"answered": len(items)}
    for lab in e36.LABELS:
        gap, level = {}, {}
        for w, eps in cells.items():
            rows = []
            for x in eps:
                y = x["labels"][lab]
                ta, tb = pair(x, w)
                pa, pb = e129.prob_in(ta, lab), e129.prob_in(tb, lab)
                if y is None or np.isnan(pa) or np.isnan(pb):
                    continue
                rows.append((x["cik"], e142.on(pa, y), e142.on(pb, y)))
            gap[w] = means([(c, b - a) for c, a, b in rows])
            level[w] = {"episodes": len(rows), "companies": len({r[0] for r in rows}), "opus_4_8": ci(means([(c, a) for c, a, _ in rows])),
                        "opus_5_5": ci(means([(c, b) for c, _, b in rows])), "pm_minus_older": ci(gap[w])}
        o: dict = {"by_window": level}
        for w in ("W0", "W1", "W0W1"):
            o[f"{w}_minus_W2"] = ci(gap[w] - gap["W2"])
            o[f"{w}_minus_W2"]["verdict"] = verdict(o[f"{w}_minus_W2"])
        o["W0_minus_W1"] = ci(gap["W0"] - gap["W1"])
        out[lab] = o
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("prepare", prepare), ("score", score)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
