"""EXP-0144: the clean control with one prompt build on all three windows. Claude Opus 4.8 beside Claude Opus 5.5, S2

Registry: research/registry/experiment_registry.md, EXP-0144. EXP-0142's Part 2 set the gap between the two models on W0 and W1,
asked with A1 without the reader form (EXP-0140's build), against the gap on W2, asked with A1 as EXP-0036 stored it, form
included: its first registered limit. For 132 of W2's 197 episodes the two builds give the same prompt word for word, and EXP-0142's
replies stand. For the other 65 both models answer A1 without the form here, so the three windows share one build. W0's and W1's
replies are EXP-0142's.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0144_s2_matched_control.py prepare     # items, then emit (run exp0144)
    $P/exp0027_s2a_cli_dispatch_v2.py run --run exp0144
    $P/exp0023_s2a_dispatch.py ingest --run exp0144
    $P/exp0144_s2_matched_control.py score
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0138_s2_matched_yardstick as e138  # noqa: E402
import exp0140_s2_older_learner as e140  # noqa: E402
import exp0142_s2_vintage_ground as e142  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0144"
RUN = "exp0144"
SEED = 20261229
DRAWS = 10_000
CHECK = 12  # rebuilt W0 and W1 prompts that must equal the ones EXP-0142 sent


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    sent = {it["id"].split("-")[1]: it["prompt"] for it in e26.load(e142.OUT / "items.jsonl")}
    win = e26.load(e142.OUT / "windows.jsonl")
    rng = random.Random(SEED)
    for x in rng.sample(win, CHECK):
        if e140.a1(x)[0] != sent[f"v{x['w']:03d}"]:
            sys.exit(f"the rebuilt prompt of window episode {x['w']} differs from the one EXP-0142 sent: stop")
    order = sorted({k["cik"] for k in clean})
    rng.shuffle(order)
    blk = {c: b for b, c in enumerate(order)}
    per: dict = collections.defaultdict(list)
    same = []
    for k in clean:
        p = e140.a1(k)[0]
        if p == sent[f"c{k['i']:03d}"]:  # the reader form changed nothing: EXP-0142's replies are replies to this prompt
            same.append(k["i"])
            continue
        q = f"q{blk[k['cik']]:03d}"
        per[k["cik"]] += [{"id": f"{q}-w{k['i']:03d}", "agent": e142.OLDER, "prompt": p}, {"id": f"{q}-x{k['i']:03d}", "agent": e26.PM, "prompt": p}]
    items = []
    for c in order:
        rng.shuffle(per[c])
        items += per[c]
    (OUT / "same.json").write_text(json.dumps(sorted(same)), encoding="utf-8")
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    rep = {"calls": len(items), "by_agent": dict(collections.Counter(it["agent"] for it in items)), "W2_episodes": len(clean), "companies": len(order),
           "prompts_equal_to_the_one_with_the_form": len(same), "prompts_that_differ": len(clean) - len(same), "rebuilt_window_prompts_checked": CHECK}
    (OUT / "prepare_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    e23.AGENTS.add(e142.OLDER)
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


def score(_: argparse.Namespace) -> None:
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    win = e26.load(e142.OUT / "windows.jsonl")
    items = e26.load(OUT / "items.jsonl")
    new = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if any(it["id"] not in new for it in items):
        sys.exit(f"{sum(it['id'] not in new for it in items)} of {len(items)} calls of {RUN} unanswered: no score before all are")
    new = {i.split("-")[1]: t for i, t in new.items()}
    old = {r["id"].split(".")[0].split("-")[1]: r["reply"] for r in e23.records(e23.ROOT / e142.RUN) if r["canary_ok"]}
    same = set(json.loads((OUT / "same.json").read_text(encoding="utf-8")))
    # W2 on the build without the form: this run's replies where the prompt differs, EXP-0142's where it is the same prompt
    w2 = {f"w{k['i']:03d}": old.get(f"c{k['i']:03d}", "") if k["i"] in same else new.get(f"w{k['i']:03d}", "") for k in clean}
    w2 |= {f"x{k['i']:03d}": old.get(f"p{k['i']:03d}", "") if k["i"] in same else new.get(f"x{k['i']:03d}", "") for k in clean}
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

    # window: (episodes, where the replies are, Opus 4.8's tag, Opus 5.5's tag, the field that numbers the episode)
    cells = {"W0": ([x for x in win if x["window"] == "W0"], old, "v", "u", "w"), "W1": ([x for x in win if x["window"] == "W1"], old, "v", "u", "w"),
             "W0W1": (win, old, "v", "u", "w"), "W2": (clean, w2, "w", "x", "i"), "W2_with_form": (clean, old, "c", "p", "i")}
    out: dict = {"answered": len(items), "W2_episodes_with_the_same_prompt": len(same)}
    for lab in e36.LABELS:
        gap, level = {}, {}
        for w, (eps, src, ta, tb, f) in cells.items():
            rows = []
            for x in eps:
                y = x["labels"][lab]
                pa, pb = e129.prob_in(src.get(f"{ta}{x[f]:03d}", ""), lab), e129.prob_in(src.get(f"{tb}{x[f]:03d}", ""), lab)
                if y is None or np.isnan(pa) or np.isnan(pb):
                    continue
                rows.append((x["cik"], e142.on(pa, y), e142.on(pb, y)))
            gap[w] = means([(c, b - a) for c, a, b in rows])
            level[w] = {"episodes": len(rows), "companies": len({r[0] for r in rows}), "opus_4_8": round(float(np.mean([r[1] for r in rows])), 4),
                        "opus_5_5": round(float(np.mean([r[2] for r in rows])), 4), "pm_minus_older": ci(gap[w])}
        o: dict = {"by_window": level}
        for w in ("W0", "W1", "W0W1"):
            o[f"{w}_minus_W2"] = ci(gap[w] - gap["W2"])
            o[f"{w}_minus_W2"]["verdict"] = e138.verdict(o[f"{w}_minus_W2"])
        o["W0_minus_W1"] = ci(gap["W0"] - gap["W1"])
        # what the reader form adds, by model, on the episodes where it changes the prompt: A1 with it (EXP-0142's replies) minus A1 without it
        fa, fb = [], []
        for k in clean:
            if k["i"] in same:
                continue
            y = k["labels"][lab]
            v = [e129.prob_in(old.get(f"c{k['i']:03d}", ""), lab), e129.prob_in(new.get(f"w{k['i']:03d}", ""), lab),
                 e129.prob_in(old.get(f"p{k['i']:03d}", ""), lab), e129.prob_in(new.get(f"x{k['i']:03d}", ""), lab)]
            if y is None or any(np.isnan(p) for p in v):
                continue
            fa.append((k["cik"], e142.on(v[0], y) - e142.on(v[1], y)))
            fb.append((k["cik"], e142.on(v[2], y) - e142.on(v[3], y)))
        a, b = means(fa), means(fb)
        o["form_effect_where_it_differs"] = {"episodes": len(fa), "opus_4_8": ci(a), "opus_5_5": ci(b), "older_minus_pm": ci(a - b)}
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
