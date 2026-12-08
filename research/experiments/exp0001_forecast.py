"""EXP-0001, the forecasts: inputs, two baselines, three local models, Claude Opus 5.5, the seal and the score.

Pre-registration: research/registry/experiment_registry.md, EXP-0001 (approved and amended 2026-12-08).
``--set dev`` is 20 training-company releases from before the cutoff, for the prompt, the reply parser,
speed and memory; it carries no outcomes and nothing here scores it. ``--set main`` is the test companies
whose ranges the owner confirmed (``exp0001_ranges.py ingest``); it runs only from code that is on origin.

Items of the main set are read by programs only: nothing here prints a release or a reply of it.

  nlab    check                 reply parser, score, Holm and the prompt on constructed cases
  nlab    prepare --set S       items with their features (and, with dev, the training history's features)
  py313   cut --set S           one cut of each release, the same for every model
  py313   baselines [--cv]      B0 and B1 for the main set; --cv: both on the training history, by company
  py313   local --set S --model KEY    one MLX process; resumable
  nlab    opus --set S [-n N]   headless calls, EXP-0027's transport with --effort medium; resumable
  nlab    report --set S        readable replies, tokens, time, memory: no outcome, no probabilities
  nlab    seal                  EDGAR check for later earnings 8-Ks, forecasts file, manifest and index
  nlab    score --facts ZIP     once, about March 2027
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

DATA = Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab")
OUT = DATA / "wp5" / "exp0001"
SEALS = REPO / "research" / "registry" / "seals"
SEED = 20261207
DEADLINE = "2027-01-10"
CUTOFF = "2026-07-01"
LOCAL = ("qwen3.5-4b", "qwen3.5-9b", "gemma4-12b")  # DianJin-R1-7B dropped after development (owner, 2026-12-08)
OPUS, AGENT, EFFORT, WORKERS, TIMEOUT = "claude-opus-5-5", "roster-claude-opus-5-5", "medium", 3, 900
RELEASE_TOKENS = 31_500  # "at most 32,000"
NEW_TOKENS = 1_500  # 600 until the development run of 2026-12-08
CLASSES = ("below", "inside", "above")
FEATURES = ("width", "implied", "so_far", "last")
BANDS = ("large accelerated", "accelerated", "non-accelerated or smaller")
CONTRASTS = {"HW1": ("B1", OPUS), "HW2": ("B1", "qwen3.5-9b"), "HW3": ("qwen3.5-9b", OPUS)}  # first minus second, above 0
RESAMPLES = 10_000

PROMPT = """The text above is a company's earnings release, filed on {date}. In it the company gives a range for its total revenue for {period}: {low} to {high}. Using only the release, estimate where the revenue the company later reports for that period will land. Give three probabilities that sum to 1: below the range, inside it (ends included), above it. Reason briefly, then end with one line of JSON: {{"below": p, "inside": p, "above": p}}"""


def sha(b: bytes | str) -> str:
    return hashlib.sha256(b.encode("utf-8") if isinstance(b, str) else b).hexdigest()


def jl(path: Path) -> list[dict]:
    return [json.loads(x) for x in open(path, encoding="utf-8")] if path.exists() else []


def dump(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(path)


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def on_origin() -> None:
    """The main set runs only from committed code that origin has (rule 4)."""
    files = [str(Path(__file__).resolve()), str(HERE / "exp0001_ranges.py"), str(REPO / ".claude" / "agents" / f"{AGENT}.md")]
    subprocess.run(["git", "fetch", "-q", "origin"], cwd=REPO, check=True)
    if subprocess.run(["git", "diff", "--quiet", "origin/main", "--", *files], cwd=REPO).returncode or \
            subprocess.run(["git", "ls-files", "--error-unmatch", *files], cwd=REPO, capture_output=True).returncode:
        sys.exit("the main set waits until this script, the parser and the definition are on origin/main")


# ------------------------------------------------------------------ items


def day(s: str) -> str:
    d = dt.date.fromisoformat(s)
    return f"{d:%B} {d.day}, {d.year}"


def money(v: float) -> str:
    return f"${v / 1e6:,.3f}".rstrip("0").rstrip(".") + " million"


def question(it: dict) -> str:
    period = ("the quarter" if it["kind"] == "quarter" else "the fiscal year") + f" ending about {day(it['target_end'])}"
    return PROMPT.format(date=day(it["filed"]), period=period, low=money(it["lo"]), high=money(it["hi"]))


def message(it: dict) -> str:
    return it["release"] + "\n\n" + question(it)


def features(series: list[dict], end: str, kind: str, lo: float, hi: float) -> dict:
    """What code sees: the range and figures first filed up to the reported quarter. None where a figure is missing."""
    import exp0001_pool_count as P
    ser = [r for r in series if r["end"] <= end]
    f = dict.fromkeys(FEATURES)
    f["width"] = (hi - lo) / ((hi + lo) / 2)
    ago = P.base_for(ser, end, "quarter")
    here = bool(ser) and ser[-1]["end"] == end
    run = len(ser) >= 7 and here and 620 - 80 <= P.days(ser[-7]["end"], end) <= 620 - 60
    done = sum(r["rev"] for r in ser[-3:]) if run else None
    before = sum(r["rev"] for r in ser[-7:-4]) if run else None
    if kind == "quarter" and ago and ago > 0:
        f["implied"] = (lo + hi) / 2 / ago - 1
    if kind == "year" and ago and ago > 0 and done is not None:
        f["implied"] = ((lo + hi) / 2 - done) / ago - 1
    if run and before > 0:
        f["so_far"] = done / before - 1
    if here and len(ser) >= 5 and 355 <= P.days(ser[-5]["end"], end) <= 375 and ser[-5]["rev"] > 0:
        f["last"] = ser[-1]["rev"] / ser[-5]["rev"] - 1
    return f


def prepare(a: argparse.Namespace) -> None:
    import exp0001_ranges as R
    P, e20, e3 = R.P, R.e20, R.e3
    if a.set == "main":
        zf = zipfile.ZipFile(e20.FACTS_ZIP)
        items = []
        for r in jl(OUT / "ranges_confirmed.jsonl"):
            if r["side"] != "test":
                sys.exit("a company outside the test side")
            raw = (e3.TEXTS / f"{r['cik']}_{r['accession']}.txt").read_bytes()
            if sha(raw) != r["text_sha256"]:
                sys.exit(f"release of CIK {r['cik']} changed since the sheet")
            ser = e20.company_series(json.loads(zf.read(f"CIK{r['cik']}.json")).get("facts", {}).get("us-gaap", {}))
            items.append({"id": f"{r['cik']}:{r['accession']}", **{k: r[k] for k in ("cik", "filed", "reported_end", "target_end", "kind", "lo", "hi", "size_band")},
                          "x": features(ser, r["reported_end"], r["kind"], r["lo"], r["hi"]), "full": raw.decode("utf-8")})
        random.Random(SEED).shuffle(items)
    else:
        by = {k: sorted(v, key=lambda r: r["end"]) for k, v in e20.load_series().items()}
        hist = [r for r in jl(OUT / "history_v2.jsonl") if r.get("label") and r["closes"]]
        rows = []
        for r in hist:
            ser = by[r["cik"]]
            k = P.locate(ser, r["filed"])
            rows.append({"cik": r["cik"], "filed": r["filed"], "kind": r["kind"], "size_band": ser[k].get("size_band"), "label": r["label"],
                         "outcome_filed": ser[k + 1]["filed"], "x": features(ser, r["end"], r["kind"], r["lo"], r["hi"])})
        dump(OUT / "history_x.jsonl", rows)
        one = {}
        for r in random.Random(SEED).sample(hist, len(hist)):
            if r["filed"][5:7] in ("10", "11"):
                one.setdefault(r["cik"], r)
        pick = list(one.values())
        size = lambda r: (P.TRAIN_TEXTS / f"{r['cik']}_{r['accession']}.txt").stat().st_size  # noqa: E731
        longest = sorted(pick, key=size)[-3:]  # full length, for memory
        chosen = longest + [r for r in pick if r not in longest][:17]
        items = [{"id": f"{r['cik']}:{r['accession']}", "cik": r["cik"], "filed": r["filed"], "reported_end": r["end"], "target_end": R.next_end(r["end"]),
                  "kind": r["kind"], "lo": r["lo"], "hi": r["hi"],
                  "full": (P.TRAIN_TEXTS / f"{r['cik']}_{r['accession']}.txt").read_text(encoding="utf-8")} for r in chosen]
    dump(OUT / a.set / "items_full.jsonl", items)
    print(json.dumps({"set": a.set, "items": len(items), "by period": dict(collections.Counter(i["kind"] for i in items)),
                      "missing features": dict(collections.Counter(f for i in items for f, v in i.get("x", {}).items() if v is None))}))


def cut(a: argparse.Namespace) -> None:
    """The longest text that is at most RELEASE_TOKENS for each of the three tokenizers, so that all models read the same."""
    from exp0000_feasibility_probes import snapshot
    from transformers import AutoTokenizer
    toks = {k: AutoTokenizer.from_pretrained(str(snapshot(k)[1])) for k in LOCAL}
    items, n_cut, most = jl(OUT / a.set / "items_full.jsonl"), 0, collections.Counter()
    for it in items:
        text, ends = it.pop("full").rstrip(), []
        for k, t in toks.items():
            off = t(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
            most[k] = max(most[k], len(off))
            ends.append(off[RELEASE_TOKENS - 1][1] if len(off) > RELEASE_TOKENS else len(text))
        it["release"], it["cut"] = text[: min(ends)], min(ends) < len(text)
        n_cut += it["cut"]
    dump(OUT / a.set / "items.jsonl", items)
    print(json.dumps({"set": a.set, "items": len(items), "cut": n_cut, "longest release in tokens": dict(most)}))


# ------------------------------------------------------------------ replies


def read_reply(text: str) -> list[float] | None:
    """Three probabilities from the last JSON object that names the three classes; rescaled to sum to 1."""
    if "<think>" in text and "</think>" not in text:
        return None  # cut off while still weighing: no answer yet
    for m in reversed(list(re.finditer(r"\{[^{}]*\}", re.sub(r'\\+"', '"', text.split("</think>")[-1])))):
        try:
            j = json.loads(m[0])
            p = [float(j[c]) for c in CLASSES]
        except (ValueError, KeyError, TypeError):
            continue
        if all(0 <= x < 1e6 for x in p) and sum(p) > 0:  # also refuses NaN
            return [x / sum(p) for x in p]
    return None


def local(a: argparse.Namespace) -> None:
    from exp0000_feasibility_probes import GIB, set_limits, snapshot, versions
    import learnai.openweights as ow
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler
    if a.set == "main":
        on_origin()
    path = OUT / a.set / "replies" / f"{a.model}.jsonl"
    items, got = jl(OUT / a.set / "items.jsonl"), collections.defaultdict(dict)
    for r in jl(path):
        got[r["id"]][r["ask"]] = r
    repo, snap = snapshot(a.model)
    mx = set_limits()
    model, tok = load(str(snap))
    for n, it in enumerate(items):
        for ask in (1, 2):
            if ask in got[it["id"]]:
                continue
            if ask == 2 and got[it["id"]][1]["p"]:
                break
            prompt = ow.chat_prompt(tok, [{"role": "user", "content": message(it)}], think=False)
            mx.random.seed(SEED + n + 1_000 * (ask - 1))
            temp = 0.0 if ask == 1 else 0.7
            mx.reset_peak_memory()
            t0, out, last = time.time(), [], None  # the first ask is greedy; a greedy second one would repeat it
            for last in stream_generate(model, tok, prompt, max_tokens=NEW_TOKENS, prefill_step_size=512, sampler=make_sampler(temp=temp)):
                out.append(last.text)
            reply = "".join(out)
            row = {"id": it["id"], "ask": ask, "model": f"{repo}@{snap.name}", "input_sha256": sha(prompt), "reply": reply, "p": read_reply(reply),
                   "prompt_tokens": last.prompt_tokens, "new_tokens": last.generation_tokens, "finish": last.finish_reason, "cap": NEW_TOKENS, "temperature": temp,
                   "seconds": round(time.time() - t0, 1), "peak_gib": round(mx.get_peak_memory() / GIB, 2), "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   **versions()}
            append(path, row)
            got[it["id"]][ask] = row
            mx.clear_cache()
        if (n + 1) % 20 == 0 or n + 1 == len(items):
            print(time.strftime("%H:%M:%S"), a.model, n + 1, "of", len(items), flush=True)


def ask_opus(it: dict, ask: int) -> dict | str:
    import exp0027_s2a_cli_dispatch_v2 as e27
    e27.CWD.mkdir(parents=True, exist_ok=True)
    msg = message(it)
    cmd = [str(e27.e25.CLAUDE), "-p", "--agents", e27.definition(AGENT), "--agent", AGENT, *e27.FLAGS, "--effort", EFFORT]
    try:
        p = subprocess.run(cmd, input=msg, capture_output=True, text=True, timeout=TIMEOUT, cwd=e27.CWD, env=e27.ENV)
        j = json.loads(p.stdout)
    except Exception as err:  # stays unanswered, asked again by the next run
        return f"{type(err).__name__}"
    if j.get("is_error") or not isinstance(j.get("result"), str):
        return f"error: {str(j.get('result'))[:100]}"
    served = sorted((j.get("modelUsage") or {}))
    if not any(m.startswith(OPUS) for m in served):
        return f"served by {served}"
    u = j.get("usage") or {}
    return {"id": it["id"], "ask": ask, "model": OPUS, "served": served, "effort": EFFORT, "input_sha256": sha(msg), "reply": j["result"], "p": read_reply(j["result"]),
            "prompt_tokens": sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
            "new_tokens": u.get("output_tokens"), "seconds": round((j.get("duration_ms") or 0) / 1000, 1), "turns": j.get("num_turns"),
            "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "raw": j}


def opus(a: argparse.Namespace) -> None:
    if a.set == "main":
        on_origin()
    path = OUT / a.set / "replies" / f"{OPUS}.jsonl"
    items = jl(OUT / a.set / "items.jsonl")[: a.n]
    for ask in (1, 2):
        got = collections.defaultdict(dict)
        for r in jl(path):
            got[r["id"]][r["ask"]] = r
        todo = [i for i in items if ask not in got[i["id"]] and (ask == 1 or (1 in got[i["id"]] and not got[i["id"]][1]["p"]))]
        bad = 0
        with cf.ThreadPoolExecutor(WORKERS) as ex:
            for n, r in enumerate(ex.map(lambda i: ask_opus(i, ask), todo), 1):
                if isinstance(r, str):
                    bad += 1
                    print("unanswered:", r, flush=True)
                    if bad >= 10:  # a usage limit or an outage: stop asking
                        ex.shutdown(cancel_futures=True)
                        sys.exit("ten unanswered calls; run again later")
                else:
                    append(path, r)
                if n % 20 == 0 or n == len(todo):
                    print(time.strftime("%H:%M:%S"), f"ask {ask}:", n, "of", len(todo), flush=True)


def report(a: argparse.Namespace) -> None:
    items, rep = jl(OUT / a.set / "items.jsonl"), {}
    for m in (*LOCAL, OPUS):
        rs = jl(OUT / a.set / "replies" / f"{m}.jsonl")
        if not rs:
            continue
        one = [r for r in rs if r["ask"] == 1]
        rep[m] = {"asked": len(one), "of": len(items), "readable at once": sum(bool(r["p"]) for r in one), "asked again": sum(r["ask"] == 2 for r in rs),
                  "readable in the end": len({r["id"] for r in rs if r["p"]}), "stopped by the cap": sum(r.get("finish") == "length" for r in one),
                  "prompt tokens, most": max(r["prompt_tokens"] for r in rs), "new tokens, median": sorted(r["new_tokens"] for r in one)[len(one) // 2],
                  "seconds, mean": round(sum(r["seconds"] for r in rs) / len(one), 1), "peak GiB": max((r.get("peak_gib") or 0) for r in rs)}
    print(json.dumps(rep, indent=1))


# ------------------------------------------------------------------ baselines


def base_rates(hist: list[dict]) -> dict:
    out = {}
    for k in ("quarter", "year"):
        n = collections.Counter(r["label"] for r in hist if r["kind"] == k)
        out[k] = [n[c] / sum(n.values()) for c in CLASSES]
    return out


def matrix(rows: list[dict], med: dict):
    """Growth rates clipped to [-0.5, 1], the width to 0.5; a missing figure takes the training median and a flag."""
    import numpy as np
    X = []
    for r in rows:
        v, y = [], float(r["kind"] == "year")
        for f in FEATURES:
            x = r["x"][f]
            v += [min(max(med[f] if x is None else x, -0.5), 0.5 if f == "width" else 1.0)]
        v += [y, v[1] * y, v[0] * y, float(any(r["x"][f] is None for f in FEATURES))]
        X.append(v + [float(r["size_band"] == b) for b in BANDS[1:]])
    return np.array(X)


def fit_b1(hist: list[dict]):
    import statistics
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    med = {f: statistics.median(r["x"][f] for r in hist if r["x"][f] is not None) for f in FEATURES}
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=5000))
    m.fit(matrix(hist, med), [CLASSES.index(r["label"]) for r in hist])
    return lambda rows: [[float(x) for x in p] for p in m.predict_proba(matrix(rows, med))]


def rps(p: list[float], label: str) -> float:
    """Ranked probability score over the ordered classes, divided by 2 so that it runs from 0 to 1."""
    o = CLASSES.index(label)
    return ((p[0] - (o <= 0)) ** 2 + (p[0] + p[1] - (o <= 1)) ** 2) / 2


def baselines(a: argparse.Namespace) -> None:
    every = jl(OUT / "history_x.jsonl")
    hist = [r for r in every if r["outcome_filed"] < CUTOFF]
    if a.cv:
        ciks = sorted({r["cik"] for r in hist})
        random.Random(SEED).shuffle(ciks)
        fold = {c: n % 10 for n, c in enumerate(ciks)}
        s = {"B0": [], "B1": []}
        for k in range(10):
            tr, te = [r for r in hist if fold[r["cik"]] != k], [r for r in hist if fold[r["cik"]] == k]
            b0 = base_rates(tr)
            for r, p in zip(te, fit_b1(tr)(te)):
                s["B0"].append(rps(b0[r["kind"]], r["label"]))
                s["B1"].append(rps(p, r["label"]))
        print(json.dumps({"history": len(every), "outcome filed before the cutoff": len(hist), "companies": len(ciks),
                          "RPS, ten folds by company": {k: round(sum(v) / len(v), 4) for k, v in s.items()}}))
        return
    on_origin()
    items = jl(OUT / "main" / "items.jsonl")
    b0 = base_rates(hist)
    for name, ps in (("B0", [b0[i["kind"]] for i in items]), ("B1", fit_b1(hist)(items))):
        dump(OUT / "main" / "replies" / f"{name}.jsonl",
             [{"id": i["id"], "ask": 1, "model": name, "input_sha256": sha(json.dumps([i["kind"], i["lo"], i["hi"], i["size_band"], i["x"]])), "p": p} for i, p in zip(items, ps)])
    print(json.dumps({"items": len(items), "fitted on": len(hist), "B0": b0}))


# ------------------------------------------------------------------ seal


def final(items: list[dict]) -> list[dict]:
    """One forecast per item and arm; an unreadable reply (twice) becomes B0's forecast and is marked."""
    b0 = {r["id"]: r["p"] for r in jl(OUT / "main" / "replies" / "B0.jsonl")}
    rows = []
    for m in ("B0", "B1", *LOCAL, OPUS):
        got = collections.defaultdict(dict)
        for r in jl(OUT / "main" / "replies" / f"{m}.jsonl"):
            got[r["id"]][r["ask"]] = r
        for i in items:
            asks = got[i["id"]]
            if 1 not in asks or (not asks[1]["p"] and 2 not in asks):
                sys.exit(f"{m}: an item without its replies")
            r = asks[1] if asks[1]["p"] else asks[2]
            rows.append({"item_id": i["id"], "arm": m, "model": r["model"], "input_sha256": r["input_sha256"], "p": r["p"] or b0[i["id"]],
                         "fallback": not r["p"], "ask": r["ask"], "reply": r.get("reply")})
    return rows


def seal(_: argparse.Namespace) -> None:
    on_origin()
    if not os.environ.get("EDGAR_IDENTITY"):
        sys.exit("EDGAR_IDENTITY is not set")
    if dt.date.today().isoformat() >= DEADLINE:
        sys.exit(f"past the sealing deadline {DEADLINE}")
    from exp0048_s2_prospective import later_earnings_8k
    items, dropped, keep = jl(OUT / "main" / "items.jsonl"), [], []
    final(items)  # every reply is there before EDGAR is asked
    for i in items:
        later = later_earnings_8k(i["cik"], i["filed"])
        (dropped if later else keep).append({"item_id": i["id"], "later_8k": later} if later else i)
        time.sleep(0.15)
    rows = final(keep)
    path = OUT / "main" / "forecasts.jsonl"
    dump(path, rows)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = path.read_text(encoding="utf-8").splitlines()
    man = {"experiment": "EXP-0001", "sealed_at": now, "companies": len(keep), "forecasts": len(rows),
           "by_arm": dict(collections.Counter(r["arm"] for r in rows)), "fallback_to_B0": dict(collections.Counter(r["arm"] for r in rows if r["fallback"])),
           "dropped_for_later_release": dropped, "prompt_sha256": sha(PROMPT), "script_sha256": sha(Path(__file__).read_bytes()),
           "parser_sha256": sha((HERE / "exp0001_ranges.py").read_bytes()), "confirmed_ranges_sha256": sha((OUT / "ranges_confirmed.jsonl").read_bytes()),
           "items_sha256": sha((OUT / "main" / "items.jsonl").read_bytes()), "baselines_sha256": {b: sha((OUT / "main" / "replies" / f"{b}.jsonl").read_bytes()) for b in ("B0", "B1")},
           "history_sha256": sha((OUT / "history_x.jsonl").read_bytes()), "forecasts_file_sha256": sha(path.read_bytes()),
           "per_forecast": [{"experiment": "EXP-0001", "item_id": r["item_id"], "model": r["model"], "input_sha256": r["input_sha256"],
                             "forecast_sha256": sha(x), "sealed_at": now} for r, x in zip(rows, lines)]}
    (SEALS / "exp0001_manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    names = ("exp0001_manifest.json", "exp0048_manifest.json", "exp0089_manifest.json")
    (SEALS / "prospective_index.json").write_text(json.dumps({"made": now, "sha256": {n: sha((SEALS / n).read_bytes()) for n in names}}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in man.items() if k not in ("per_forecast", "dropped_for_later_release")} | {"dropped": len(dropped)}, indent=1))


# ------------------------------------------------------------------ score


def resolve(series: list[dict], it: dict) -> tuple[str | None, str]:
    """The class, or why there is none. ``series``: first-filed quarters from the new snapshot."""
    import exp0001_pool_count as P
    ks = [k for k, r in enumerate(series) if abs(P.days(r["end"], it["reported_end"])) <= 14]
    if not ks:
        return None, "reported quarter missing"
    k = ks[-1]
    v = P.outcome(series, k, it["kind"])
    if v is None:
        return None, "outcome missing"
    nxt, ago = series[k + 1], P.base_for(series[: k + 1], series[k]["end"], "quarter")
    if ago and nxt.get("rev_prior") and abs(nxt["rev_prior"] / ago - 1) > 0.05:  # last year's quarter was restated
        return None, "revenue definition changed"
    return P.side(v, it), "ok"


def holm(p: dict[str, float], alpha: float = 0.05) -> dict[str, bool]:
    out, go = {}, True
    for n, (k, v) in enumerate(sorted(p.items(), key=lambda x: x[1])):
        go = go and v <= alpha / (len(p) - n)
        out[k] = go
    return out


def contrasts(s: dict[str, list[float]]) -> dict:
    """Paired differences, resampled by company (one item each); two-sided bootstrap p-values, Holm at 5%."""
    import numpy as np
    n = len(next(iter(s.values())))
    ix = np.random.default_rng(SEED).integers(0, n, (RESAMPLES, n))
    out, ps = {}, {}
    for h, (a, b) in CONTRASTS.items():
        d = np.array(s[a]) - np.array(s[b])
        bs = d[ix].mean(axis=1)
        ps[h] = min(1.0, 2 * (1 + min((bs <= 0).sum(), (bs >= 0).sum())) / (RESAMPLES + 1))
        lo, hi = np.percentile(bs, [2.5, 97.5])
        out[h] = {"contrast": f"{a} minus {b}", "difference": float(d.mean()), "interval": [float(lo), float(hi)], "p": ps[h]}
    ok = holm(ps)
    for h, r in out.items():
        r["verdict"] = "supported" if ok[h] and r["difference"] > 0 else "refuted" if r["interval"][1] < 0 else "not supported"
    return out


def score(a: argparse.Namespace) -> None:
    import exp0020_s2a_episodes as e20
    man = json.loads(subprocess.run(["git", "show", "origin/main:research/registry/seals/exp0001_manifest.json"], cwd=REPO, capture_output=True, check=True).stdout)
    path = OUT / "main" / "forecasts.jsonl"
    if sha(path.read_bytes()) != man["forecasts_file_sha256"] or sha(Path(__file__).read_bytes()) != man["script_sha256"] \
            or sha((OUT / "main" / "items.jsonl").read_bytes()) != man["items_sha256"]:
        sys.exit("the forecasts, the items or this script differ from the sealed ones")
    rows = jl(path)
    items = {i["id"]: i for i in jl(OUT / "main" / "items.jsonl")}
    zf, lab, why = zipfile.ZipFile(a.facts), {}, {}
    for k in dict.fromkeys(r["item_id"] for r in rows):
        ser = e20.company_series(json.loads(zf.read(f"CIK{items[k]['cik']}.json")).get("facts", {}).get("us-gaap", {}))
        lab[k], why[k] = resolve(ser, items[k])
    ids = [k for k in lab if lab[k]]
    p = collections.defaultdict(dict)
    for r in rows:
        p[r["arm"]][r["item_id"]] = r["p"]
    s = {m: [rps(q[k], lab[k]) for k in ids] for m, q in p.items()}
    mean = lambda v: round(sum(v) / len(v), 4) if v else None  # noqa: E731
    rep = {"facts": str(a.facts), "resolved": len(ids), "unresolved": {k: w for k, w in why.items() if w != "ok"},
           "classes": dict(collections.Counter(lab[k] for k in ids)), "hypotheses": contrasts(s),
           "arms": {m: {"rps": mean(s[m]), "accuracy": mean([float(max(range(3), key=q[k].__getitem__) == CLASSES.index(lab[k])) for k in ids]),
                        "brier": mean([sum((q[k][j] - (CLASSES[j] == lab[k])) ** 2 for j in range(3)) for k in ids]),
                        "mean forecast": [mean([q[k][j] for k in ids]) for j in range(3)],
                        "rps by period": {x: mean([v for v, k in zip(s[m], ids) if items[k]["kind"] == x]) for x in ("quarter", "year")},
                        "rps by size": {x: mean([v for v, k in zip(s[m], ids) if items[k]["size_band"] == x]) for x in (*BANDS, "unknown")}} for m, q in p.items()}}
    (OUT / "main" / "score.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


# ------------------------------------------------------------------ check


def check(_: argparse.Namespace) -> None:
    near = lambda a, b: a is not None and all(abs(x - y) < 1e-9 for x, y in zip(a, b))  # noqa: E731
    assert near(read_reply('Because.\n{"below": 0.1, "inside": 0.4, "above": 0.5}'), [0.1, 0.4, 0.5])
    assert near(read_reply('```json\n{"below": 10, "inside": 40, "above": 50}\n```'), [0.1, 0.4, 0.5])
    assert near(read_reply('{"below": 1, "inside": 0, "above": 0} no: {"below": 0, "inside": 1, "above": 0}'), [0, 1, 0])
    assert read_reply('{"below": p, "inside": p, "above": p}') is None
    assert read_reply('{"below": 0, "inside": 0, "above": 0}') is None
    assert read_reply('{"below": NaN, "inside": 0.5, "above": 0.5}') is None
    assert read_reply('{"below": -0.1, "inside": 0.6, "above": 0.5}') is None
    assert read_reply('<think>{"below": 1, "inside": 0, "above": 0}</think> none') is None
    assert read_reply('<think> so {"below": 1, "inside": 0, "above": 0}') is None
    assert near(read_reply('<answer>{\\"below\\": 0, \\"inside\\": 100, \\"above\\": 0}</answer>'), [0, 1, 0])
    assert near(read_reply(r'{\\"below\\": 0, \\"inside\\": 100, \\"above\\": 0}'), [0, 1, 0])
    assert rps([1, 0, 0], "below") == 0 and rps([1, 0, 0], "above") == 1 and rps([1, 0, 0], "inside") == 0.5
    assert holm({"a": 0.01, "b": 0.02, "c": 0.2}) == {"a": True, "b": True, "c": False}
    assert holm({"a": 0.02, "b": 0.001, "c": 0.04}) == {"b": True, "a": True, "c": True}
    assert holm({"a": 0.02, "b": 0.02, "c": 0.02}) == {"a": False, "b": False, "c": False}
    rng = random.Random(1)
    good = [rng.random() * 0.1 for _ in range(300)]
    r = contrasts({"B1": [g + 0.1 + rng.random() * 0.05 for g in good], "qwen3.5-9b": [g + 0.2 + rng.random() * 0.05 for g in good], OPUS: good})
    assert [r[h]["verdict"] for h in ("HW1", "HW2", "HW3")] == ["supported", "refuted", "supported"]
    it = {"release": "TEXT", "kind": "year", "filed": "2026-11-04", "target_end": "2026-12-30", "lo": 1234.5e6, "hi": 1300e6}
    q = message(it)
    assert q.startswith("TEXT\n\nThe text above is") and "filed on November 4, 2026" in q and q.endswith('{"below": p, "inside": p, "above": p}')
    assert "for the fiscal year ending about December 30, 2026: $1,234.5 million to $1,300 million." in q
    qs = ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]
    ser = [{"end": e, "rev": v, "form": "10-K" if e[5:7] == "12" else "10-Q"} for e, v in zip(qs, (90, 95, 100, 115, 99, 104.5, 110))]
    f = features(ser, "2026-09-30", "year", 430, 450)
    assert abs(f["so_far"] - 0.1) < 1e-9 and abs(f["last"] - 0.1) < 1e-9 and abs(f["implied"] - ((440 - 313.5) / 115 - 1)) < 1e-9, f
    f = features(ser[:-1], "2026-09-30", "quarter", 120, 130)
    assert f["last"] is None and f["so_far"] is None and abs(f["implied"] - (125 / 115 - 1)) < 1e-9, f
    new = ser + [{"end": "2026-12-31", "rev": 130, "rev_prior": 115, "form": "10-K"}]
    row = {"reported_end": "2026-09-30", "kind": "year", "lo": 430, "hi": 443.5}
    assert resolve(new, row) == ("inside", "ok") and resolve(new, {**row, "kind": "quarter", "lo": 110, "hi": 129}) == ("above", "ok")
    assert resolve(ser, row)[0] is None and resolve([*ser, {**new[-1], "rev_prior": 100}], row)[1] == "revenue definition changed"
    print(json.dumps({"checks": "pass"}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    for name, fn in (("check", check), ("prepare", prepare), ("cut", cut), ("baselines", baselines), ("local", local), ("opus", opus),
                     ("report", report), ("seal", seal), ("score", score)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name in ("prepare", "cut", "local", "opus", "report"):
            s.add_argument("--set", choices=("dev", "main"), required=True)
        if name == "local":
            s.add_argument("--model", choices=LOCAL, required=True)
        if name == "opus":
            s.add_argument("-n", type=int, default=10**9)
        if name == "baselines":
            s.add_argument("--cv", action="store_true")
        if name == "score":
            s.add_argument("--facts", type=Path, required=True)
    a = ap.parse_args()
    if not DATA.is_dir():
        sys.exit("external drive not mounted")
    a.fn(a)


if __name__ == "__main__":
    main()
