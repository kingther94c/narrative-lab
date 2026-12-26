"""EXP-0142: the older model as stand-in and as clean control. Claude Opus 4.8 beside Claude Opus 5.5 on three windows

Registry: research/registry/experiment_registry.md, EXP-0142. Opus 4.8 knows nothing of releases filed from February 2026
(EXP-0139). Two questions, one run, every call on the companies of EXP-0036's clean set:

1. Stand-in. Does Opus 4.8 respond to what it is shown as Opus 5.5 does? On Opus 5.5's clean quarter (W2, clean for both
   models) Opus 4.8 answers prompts Opus 5.5 has answered, word for word: EXP-0036's arms A0 (raw release), A1 (release with
   code facts) and B (the brief) on its 197 clean episodes, and EXP-0138's name-only question on its 114.
2. Clean control (difference in differences across model and window). Both models answer A1 on the releases of February to
   June 2026: W0, whose outcome was filed before Opus 5.5's cutoff, and W1, whose outcome was filed after it. Opus 5.5
   answers A1 on W2 again, the same day. The gap between the models on W2 is what the gap should be with no memory.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0142_s2_vintage_ground.py prepare     # items, then emit (run exp0142)
    $P/exp0027_s2a_cli_dispatch_v2.py run --run exp0142
    $P/exp0023_s2a_dispatch.py ingest --run exp0142
    $P/exp0142_s2_vintage_ground.py score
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
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402
import exp0138_s2_matched_yardstick as e138  # noqa: E402
import exp0140_s2_older_learner as e140  # noqa: E402

OUT = e23.DRIVE / "s2" / "exp0142"
RUN = "exp0142"
SEED = 20261227
DRAWS = 10_000
CUTOFF = "2026-06-30"
OLDER, OLDER_RECALL = "roster-claude-opus-4-8", "s2-recall-claude-opus-4-8"
ARMS = ("a", "c", "b")  # EXP-0036's A0, A1 and B
# contrast: (arm, minus arm, where the Opus 5.5 reference comes from)
CONTRASTS = {"text_over_name": ("c", "n", "exp0138"), "code_facts": ("c", "a", "exp0036"), "brief_for_release": ("b", "c", "exp0036")}


def stored(run: str, cid: str) -> str | None:
    """A prompt as it was sent, without its canary line; None if that call was never made."""
    f = e23.ROOT / run / "outbox" / f"{cid}.json"
    if not f.exists():
        return None
    call = json.loads(f.read_text(encoding="utf-8"))
    tail = e23.CANARY.format(code=call["canary"])
    assert call["prompt"].endswith(tail)
    return call["prompt"][: -len(tail)]


def windows(judge: set[str]) -> list[dict]:
    """Usable releases of the judge companies filed February to June 2026 (EXP-0140's filter), by where the outcome falls."""
    lab = {(e["cik"], e["end"]): e for e in e26.load(e23.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    eps_by = {(p["cik"], p["end"]): p for p in e36.pool()[1]}
    out = []
    for r in sorted(e140.candidates(), key=lambda r: r["accession"]):
        p = e22.text_path(r)
        if r["cik"] not in judge or p is None:
            continue
        t = p.read_text(encoding="utf-8")
        if len(t) > e26.MAX_CHARS or not e26.EARNINGS.search(t):
            continue
        nf = lab[(r["cik"], r["quarter_end"])]["next_filed"]
        out.append({"w": len(out), "cik": r["cik"], "accession": r["accession"], "filing_date": r["filing_date"], "quarter_end": r["quarter_end"],
                    "next_filed": nf, "window": "W0" if nf <= CUTOFF else "W1", "labels": eps_by[(r["cik"], r["quarter_end"])]["y"]})
    return out


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    k138 = {k["e36"]: k for k in e26.load(e138.OUT / "key.jsonl") if k["group"] == "clean"}
    win = windows({k["cik"] for k in clean})
    (OUT / "windows.jsonl").write_text("".join(json.dumps(x) + "\n" for x in win), encoding="utf-8")
    rng = random.Random(SEED)
    order = sorted({k["cik"] for k in clean})
    rng.shuffle(order)
    blk = {c: b for b, c in enumerate(order)}
    per: dict = collections.defaultdict(list)
    miss: collections.Counter = collections.Counter()
    for k in clean:
        q = f"q{blk[k['cik']]:03d}"
        for arm in ARMS:
            p = stored(e36.RUN, f"{arm}{k['i']:03d}")
            if p is None:
                miss[arm] += 1
                continue
            per[k["cik"]].append({"id": f"{q}-{arm}{k['i']:03d}", "agent": OLDER, "prompt": p})
            if arm == "c":  # Opus 5.5 again, the same day
                per[k["cik"]].append({"id": f"{q}-p{k['i']:03d}", "agent": e26.PM, "prompt": p})
        if k["i"] in k138:
            p = stored(e138.RUN_A, f"n{k138[k['i']]['n']:03d}")
            assert p is not None
            per[k["cik"]].append({"id": f"{q}-n{k['i']:03d}", "agent": OLDER_RECALL, "prompt": p})
    for x in win:
        q, p = f"q{blk[x['cik']]:03d}", e140.a1(x)[0]
        per[x["cik"]].append({"id": f"{q}-v{x['w']:03d}", "agent": OLDER, "prompt": p})
        per[x["cik"]].append({"id": f"{q}-u{x['w']:03d}", "agent": e26.PM, "prompt": p})
    items = []
    for c in order:
        rng.shuffle(per[c])
        items += per[c]
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    rep = {"calls": len(items), "by_kind": dict(sorted(collections.Counter(it["id"].split("-")[1][0] for it in items).items())),
           "by_agent": dict(collections.Counter(it["agent"] for it in items)), "no_stored_prompt": dict(miss), "W2_episodes": len(clean), "companies": len(order),
           "window_episodes": dict(collections.Counter(x["window"] for x in win)),
           "window_companies": {w: len({x["cik"] for x in win if x["window"] == w}) for w in ("W0", "W1")}}
    (OUT / "prepare_summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    e23.AGENTS.update({OLDER, OLDER_RECALL})
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def on(p: float, y: bool) -> float:
    return p if y else 1 - p


def score(_: argparse.Namespace) -> None:
    clean = [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]
    k138 = {k["e36"]: k for k in e26.load(e138.OUT / "key.jsonl") if k["group"] == "clean"}
    win = e26.load(OUT / "windows.jsonl")
    items = e26.load(OUT / "items.jsonl")
    new = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    if any(it["id"] not in new for it in items):
        sys.exit(f"{sum(it['id'] not in new for it in items)} of {len(items)} calls of {RUN} unanswered: no score before all are")
    new = {i.split("-")[1]: t for i, t in new.items()}  # 'c012' -> reply
    r36, a138, b138 = e36.replies(), e138.got(e138.RUN_A), e138.got(e138.RUN_B)
    two: dict = collections.defaultdict(list)
    for it in e26.load(e138.OUT / "items_b.jsonl"):
        if it["id"] in b138:
            two[it["id"].split("-")[1]].append(b138[it["id"]])

    def p48(arm: str, k: dict, lab: str) -> float:
        return e129.prob_in(new.get(f"{arm}{k['i']:03d}", ""), lab)

    def p55(arm: str, k: dict, lab: str, src: str) -> float:
        if src == "exp0036":
            return e129.prob_in(r36.get(f"{arm}{k['i']:03d}", ""), lab)
        m = k138.get(k["i"])
        if m is None:
            return np.nan
        if arm == "n":
            return e129.prob_in(a138.get(f"n{m['n']:03d}", ""), lab)
        ps = [p for p in (e129.prob_in(t, lab) for t in two.get(f"{arm}{m['n']:03d}", [])) if not np.isnan(p)]
        return float(np.mean(ps)) if ps else np.nan

    rng = np.random.default_rng(SEED)
    ciks = sorted({k["cik"] for k in clean})
    ix = {c: j for j, c in enumerate(ciks)}
    draw = np.vstack([np.arange(len(ciks)), rng.integers(0, len(ciks), size=(DRAWS, len(ciks)))])  # row 0 is the sample itself

    def ci(v: np.ndarray) -> dict:
        return {"est": round(float(v[0]), 4), "ci90": [round(float(np.quantile(v[1:], 0.05)), 4), round(float(np.quantile(v[1:], 0.95)), 4)]}

    def means(rows: list[tuple[str, float]]) -> np.ndarray:
        """Mean of the values over rows, for the sample and each draw of companies."""
        s, n = np.zeros(len(ciks)), np.zeros(len(ciks))
        for c, v in rows:
            s[ix[c]] += v
            n[ix[c]] += 1
        return s[draw].sum(1) / n[draw].sum(1)

    out: dict = {"answered": len(items)}

    # 1. stand-in: the three contrasts on W2, Opus 4.8 today against Opus 5.5's stored replies
    cells = [(c, lab) for c in CONTRASTS for lab in e36.LABELS]
    d48, d55, cont = [], [], {}
    opposite, decided, same_sign = [], 0, 0
    for c, lab in cells:
        hi, lo, src = CONTRASTS[c]
        r48, r55 = [], []
        for k in clean:
            y = k["labels"][lab]
            v = [p48(hi, k, lab), p48(lo, k, lab), p55(hi, k, lab, src), p55(lo, k, lab, src)]
            if y is None or any(np.isnan(x) for x in v):
                continue
            r48.append((k["cik"], on(v[0], y) - on(v[1], y)))
            r55.append((k["cik"], on(v[2], y) - on(v[3], y)))
        a, b = means(r48), means(r55)
        d48.append(a)
        d55.append(b)
        o = {"episodes": len(r48), "opus_4_8": ci(a), "opus_5_5": ci(b), "older_minus_pm": ci(a - b)}
        ca, cb = o["opus_4_8"]["ci90"], o["opus_5_5"]["ci90"]
        if (ca[0] > 0 and cb[1] < 0) or (ca[1] < 0 and cb[0] > 0):
            opposite.append(f"{c}/{lab}")
        if cb[0] > 0 or cb[1] < 0:
            decided += 1
            same_sign += int(np.sign(o["opus_4_8"]["est"]) == np.sign(o["opus_5_5"]["est"]))
        cont.setdefault(c, {})[lab] = o
    A, B = np.array(d48).T, np.array(d55).T  # draws x 12
    rho = np.array([spearman(A[i], B[i]) for i in range(A.shape[0])])
    slope = (A * B).sum(1) / (B ** 2).sum(1)
    out["stand_in"] = {"contrasts": cont, "across_the_12": {"rank_correlation": ci(rho), "slope_through_origin": ci(slope), "decided_on_the_pm": decided,
                                                             "same_sign_among_decided": same_sign, "opposite_and_both_decided": opposite},
                       "verdict": "does not carry" if opposite or rho[0] < 0.2 else "carries" if same_sign == decided and rho[0] >= 0.6 else "partly"}

    # levels on W2, arm A1, both models today (and Opus 5.5's stored reply beside)
    lev: dict = {}
    for lab in e36.LABELS:
        rows = [(k["cik"], p48("c", k, lab), e129.prob_in(new.get(f"p{k['i']:03d}", ""), lab), p55("c", k, lab, "exp0036"), float(k["labels"][lab]))
                for k in clean if k["labels"][lab] is not None]
        rows = [r for r in rows if not any(np.isnan(x) for x in r[1:4])]
        a, b, b0, y = (np.array([r[i] for r in rows]) for i in (1, 2, 3, 4))
        ro = lambda p: p * y + (1 - p) * (1 - y)  # noqa: E731, B023
        acc = lambda p: round(float(((p[p != 0.5] > 0.5) == (y[p != 0.5] > 0.5)).mean()), 4)  # noqa: E731, B023
        lev[lab] = {"episodes": len(rows),
                    "readout": {"opus_4_8": round(float(ro(a).mean()), 4), "opus_5_5": round(float(ro(b).mean()), 4), "opus_5_5_stored_2026-11-22": round(float(ro(b0).mean()), 4)},
                    "accuracy": {"opus_4_8": acc(a), "opus_5_5": acc(b), "opus_5_5_stored_2026-11-22": acc(b0)},
                    "brier": {"opus_4_8": round(float(((a - y) ** 2).mean()), 4), "opus_5_5": round(float(((b - y) ** 2).mean()), 4)},
                    "mean_distance_from_half": {"opus_4_8": round(float(np.abs(a - 0.5).mean()), 4), "opus_5_5": round(float(np.abs(b - 0.5).mean()), 4)},
                    "correlation_of_probabilities": round(float(np.corrcoef(a, b)[0, 1]), 4),
                    "same_side_of_half": round(float(((a > 0.5) == (b > 0.5)).mean()), 4),
                    "pm_today_minus_stored": ci(means([(r[0], v) for r, v in zip(rows, ro(b) - ro(b0))]))}
    out["levels_W2_A1"] = lev

    # 2. clean control: the gap between the models by window, and its difference from W2's
    did: dict = {}
    for lab in e36.LABELS:
        gap, level = {}, {}
        for w in ("W0", "W1", "W2"):
            rows = []
            for x in (clean if w == "W2" else [x for x in win if x["window"] == w]):
                y = x["labels"][lab]
                pa = p48("c", x, lab) if w == "W2" else e129.prob_in(new.get(f"v{x['w']:03d}", ""), lab)
                pb = e129.prob_in(new.get(f"p{x['i']:03d}" if w == "W2" else f"u{x['w']:03d}", ""), lab)
                if y is None or np.isnan(pa) or np.isnan(pb):
                    continue
                rows.append((x["cik"], on(pa, y), on(pb, y)))
            gap[w] = means([(c, b - a) for c, a, b in rows])
            level[w] = {"episodes": len(rows), "companies": len({r[0] for r in rows}), "opus_4_8": round(float(np.mean([r[1] for r in rows])), 4),
                        "opus_5_5": round(float(np.mean([r[2] for r in rows])), 4), "pm_minus_older": ci(gap[w])}
        o = {"by_window": level, "W0_minus_W2": ci(gap["W0"] - gap["W2"]), "W1_minus_W2": ci(gap["W1"] - gap["W2"]), "W0_minus_W1": ci(gap["W0"] - gap["W1"])}
        for kx in ("W0_minus_W2", "W1_minus_W2"):
            o[kx]["verdict"] = e138.verdict(o[kx])
        did[lab] = o
    out["clean_control"] = did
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
