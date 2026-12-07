"""EXP-0089: S3 prospective v0. Forecasts with their ledgers, sealed on S2's October and November 2026 releases.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 8 ("The explanation
probe") and 10 (v0), and decisions 5 and 10 of section 16. Owner, 2026-12-03: the prospective
seal goes ahead. Pre-registration: research/registry/experiment_registry.md, EXP-0089.

The sample is S2's: the 172 releases whose A1 forecast EXP-0048 sealed on 2026-11-24 (training
and development companies; the release after each clean one, filed 2026-10-01 to 2026-11-11).
Their four labels come from the first filing of the December 2026 quarter, about March 2027.
Nothing of S2's is changed: its prompts, sealed replies and key are read, and S3's calls go to
S3's dispatch root. Every arm is S2's A1 prompt for the release with one thing changed.

  v   A1 again, verbatim: a second sample of the forecast S2 sealed (172 calls).
  la  account: the probabilities, then a ledger for each (EXP-0088's format) (172 calls).
  cq  complement: A1 with the four questions turned round (lower in place of higher), on 60
      releases drawn by a fixed seed (60 calls).

EXP-0088's other arm, the ledger as the method the probability is computed from, is not
sealed: on the clean quarter it did not differ from the account on revenue (+0.003 [-0.008,
+0.014] in readout) and went both ways on the other questions, and it would cost a third more.

What can be read at sealing, with no outcome: the run-to-run difference of A1 on these releases
and the gain it predicts for the mean of two samples; whether yes and its complement sum to one;
whether an account computes to its answer. What waits for the outcomes: everything in ``score``,
which is written now and run once, when S2's labels for the quarter exist.

Stages.

    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py maps      (fits the maps on the clean quarter)
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py run --check ; ... formcheck ; ... run
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py atseal    (no outcome needed)
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py seal      (EDGAR check, forecasts file, manifest of hashes)
    conda run --no-capture-output -n nlab python research/experiments/exp0089_s3p_prospective_v0.py score --labels <file>   (about March 2027, once)
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import math
import os
import sys
import threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0088_s3p_ledger_dev as e88  # noqa: E402  (the formats, the reading of a ledger, S3's transport)

e83, e36, e47, e26 = e88.e83, e88.e36, e88.e47, e88.e26
env, sc, e23 = e88.env, e88.sc, e88.e23
VERSION = "prospective-v0"
OUT = env.DRIVE / "s3" / "exp0089"
RUN = "exp0089_prospective"
S2_OUT = env.DRIVE / "s2" / "exp0048"            # read only
SEALS = Path(__file__).resolve().parents[1] / "registry" / "seals"
DEADLINE = "2027-01-10"
LABELS = e88.LABELS
ARMS = ("v", "la", "cq")
LEDGER_ARMS = ("la",)
HISTORY = ("2023-10-01", "2026-10-01")          # quarter ends from, and outcomes filed before: the base rates by code
N_COMPLEMENT = 60
CHECK = 4                                          # releases in the form check
TURNED = (("be HIGHER than the year-on-year revenue growth", "be LOWER than the year-on-year revenue growth"),
          ("gross margin be higher than", "gross margin be lower than"),
          ("operating margin be higher than", "operating margin be lower than"),
          ("net income be higher than", "net income be lower than"))


# ---------------------------------------------------------------- the sample and the calls

def sample() -> list[dict]:
    """The releases whose A1 forecast S2 sealed, in S2's order, with S2's reply and prompt."""
    prompts = {}
    for line in open(S2_OUT / "items_ax.jsonl", encoding="utf-8"):
        x = json.loads(line)
        prompts[x["id"]] = x["prompt"]
    out = []
    for line in open(S2_OUT / "forecasts.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r["arm"] == "A1":
            out.append({"n": int(r["id"][1:]), "episode": r["episode"], "cik": r["cik"], "symbol": r["symbol"],
                        "release_date": r["release_date"], "a1_reply": r["reply"], "a1_prompt": prompts[r["id"]]})
    return sorted(out, key=lambda r: r["n"])


def complement_set(rows: list[dict]) -> set[int]:
    pick = env.rng_for("exp0089", "complement").choice(len(rows), size=N_COMPLEMENT, replace=False)
    return {rows[int(i)]["n"] for i in pick}


def turned(a1: str) -> str:
    for old, new in TURNED:
        assert a1.count(old) == 1, old
        a1 = a1.replace(old, new)
    return a1


def plan() -> list[dict]:
    rows = sample()
    cq = complement_set(rows)
    out = []
    for r in rows:
        out.append({"id": f"v{r['n']:03d}", "agent": e26.PM, "prompt": r["a1_prompt"]})
        out.append({"id": f"la{r['n']:03d}", "agent": e26.PM, "prompt": e88.prompt_for(r["a1_prompt"], "la")})
        if r["n"] in cq:
            out.append({"id": f"cq{r['n']:03d}", "agent": e26.PM, "prompt": turned(r["a1_prompt"])})
    return out


def arm_of(call_id: str) -> str:
    head = call_id.split(".")[0]
    return head[:2] if head[:2] in ARMS else head[:1]


def check_ids() -> set[str]:
    rows = sample()
    cq = sorted(complement_set(rows))
    return ({f"{arm}{r['n']:03d}" for r in rows[:CHECK] for arm in ("v", "la")} | {f"cq{n:03d}" for n in cq[:CHECK]})


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = plan()
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    record = {"experiment": "EXP-0089", "version": VERSION, "calls": len(calls), "releases": len(sample()),
              "calls_by_arm": {arm: sum(arm_of(c["id"]) == arm for c in calls) for arm in ARMS}, "effort": e88.EFFORT,
              "s2_forecasts_file_sha256": hashlib.sha256((S2_OUT / "forecasts.jsonl").read_bytes()).hexdigest(),
              "skill_block_sha256_16": e36.considerations()[1],
              "sha256_formats": hashlib.sha256(json.dumps(e88.FORMAT, sort_keys=True).encode()).hexdigest(),
              "sha256_turned": hashlib.sha256(json.dumps(TURNED).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps(record, indent=1))
    print(f"[prepare] {len(calls)} calls" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0088's call and loop. ``--arms`` limits a run to some arms."""
    env.need_drive()
    d = e23.run_dir(RUN)
    only = check_ids() if a.check else None
    arms = set(a.arms.split(",")) if a.arms else set(ARMS)
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists() and arm_of(c["id"]) in arms
            and (only is None or c["id"].split(".")[0] in only)][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = e88.one(d, c)
        if "error" in msg and e83.LIMIT.search(msg):
            stop.set()
        return msg

    done = errors = 0
    with cf.ThreadPoolExecutor(e83.WORKERS) as ex:
        for i, msg in enumerate(ex.map(guarded, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


def replies() -> dict[str, dict]:
    """The reply of record of each call: the first with its canary, a retry if the first came without."""
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    out = {}
    for c in plan():
        r = e88.pick(recs, c["id"])
        if r is not None:
            out[c["id"]] = r
    return out


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check can be read. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    seen = good = 0
    for cid in sorted(check_ids()):
        path = d / "inbox" / f"{cid}.txt"
        if not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        arm = arm_of(cid)
        ok = (e88.ledger(reply, "revenue")["well_formed"] if arm in LEDGER_ARMS else e88.prob(reply, "revenue") is not None)
        seen += 1
        good += ok
        print(f"{'ok ' if ok else 'NO '} {cid}  " + ("ledgers: " + ", ".join(lab for lab in LABELS if e88.ledger(reply, lab)["well_formed"]) if arm in LEDGER_ARMS
                                                    else "probabilities: " + ", ".join(lab for lab in LABELS if e88.prob(reply, lab) is not None)))
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} readable ({len(check_ids())} in the check; the texts stand if at least {len(check_ids()) - 2} are)")


# ---------------------------------------------------------------- maps fitted on the clean quarter

def fit_logistic(p: list[float], y: list[bool], iters: int = 50) -> tuple[float, float]:
    """Intercept and slope of the outcome's log-odds on the forecast's log-odds (Newton steps)."""
    x, t = np.array([e88.logit(v) for v in p]), np.array(y, float)
    a, b = 0.0, 1.0
    for _ in range(iters):
        mu = 1 / (1 + np.exp(-(a + b * x)))
        w = mu * (1 - mu)
        g = np.array([np.sum(t - mu), np.sum((t - mu) * x)])
        h = np.array([[w.sum(), (w * x).sum()], [(w * x).sum(), (w * x * x).sum()]])
        da, db = np.linalg.solve(h, g)
        a, b = a + float(da), b + float(db)
    return a, b


def fit_slope(p: list[float], y: list[bool], iters: int = 50) -> float:
    """The slope alone, the level held at zero: how far the forecasts should be stretched from one half."""
    x, t = np.array([e88.logit(v) for v in p]), np.array(y, float)
    b = 1.0
    for _ in range(iters):
        mu = 1 / (1 + np.exp(-b * x))
        b += float(np.sum((t - mu) * x) / np.sum(mu * (1 - mu) * x * x))
    return b


def apply_map(p: float, m: dict) -> float:
    return env.sigmoid(m.get("intercept", 0.0) + m["slope"] * e88.logit(p))


def history() -> dict:
    """The share of yes for each question among S2's pool of past quarters (EXP-0036's ``pool``),
    over the three years of quarter ends before the sample and outcomes filed before its first release."""
    _, eps = e36.pool()
    lo, cut = HISTORY
    out = {}
    for lab in LABELS:
        ys = [e["y"][lab] for e in eps if e.get("next_filed") and e["next_filed"] < cut and e["end"] >= lo and e["y"][lab] is not None]
        out[lab] = {"n": len(ys), "share_yes": round(float(np.mean(ys)), 4)}
    return out


def maps(a: argparse.Namespace) -> None:
    """Post-processing maps, fitted on the clean quarter (EXP-0047's A1 and its labels) and fixed
    here: a recalibration of A1 for each question, with its gain by leave-one-out; and what the
    mean of two samples gained there over one sample, beside what the run-to-run difference predicts."""
    env.need_drive()
    ks = e88.key()
    new = {r["id"]: r["reply"] for r in e23.records(e88.S2_ROOT / e47.RUN) if r["canary_ok"]}
    old = {r["id"]: r["reply"] for r in e23.records(e88.S2_ROOT / e36.RUN) if r["canary_ok"]}
    out: dict = {"fitted_on": "EXP-0047's A1 on the clean quarter", "releases": len(ks), "recalibration": {}, "stretch": {}, "mean_of_two": {},
                 "base_rates_by_code": {"quarter_ends_from": HISTORY[0], "outcomes_filed_before": HISTORY[1], **history()}}
    for lab in LABELS:
        rows = [(e88.prob(new.get(f"a{k['i']:03d}"), lab), e88.prob(old.get(f"c{k['i']:03d}"), lab), k["labels"][lab]) for k in ks]
        one = [(p, y) for p, _, y in rows if p is not None and y is not None]
        ia, ib = fit_logistic([p for p, _ in one], [y for _, y in one])
        m = {"intercept": round(ia, 4), "slope": round(ib, 4), "n": len(one)}
        raw = float(np.mean([(p - y) ** 2 for p, y in one]))
        fit = float(np.mean([(apply_map(p, m) - y) ** 2 for p, y in one]))
        loo = []
        for j, (p, y) in enumerate(one):
            rest = one[:j] + one[j + 1:]
            ja, jb = fit_logistic([q for q, _ in rest], [t for _, t in rest])
            loo.append((apply_map(p, {"intercept": ja, "slope": jb}) - y) ** 2)
        m.update(brier_raw=round(raw, 4), brier_mapped_in_sample=round(fit, 4), brier_mapped_leave_one_out=round(float(np.mean(loo)), 4))
        m["predicted_sign_on_the_next_quarter"] = "lower Brier" if float(np.mean(loo)) < raw else "no gain"
        out["recalibration"][lab] = m
        b = fit_slope([p for p, _ in one], [y for _, y in one])
        loo_s = []
        for j, (p, y) in enumerate(one):
            rest = one[:j] + one[j + 1:]
            loo_s.append((apply_map(p, {"slope": fit_slope([q for q, _ in rest], [t for _, t in rest])}) - y) ** 2)
        gain = raw - float(np.mean(loo_s))
        out["stretch"][lab] = {"slope": round(b, 4), "n": len(one), "brier_raw": round(raw, 4), "brier_mapped_leave_one_out": round(float(np.mean(loo_s)), 4),
                               "predicted_sign_on_the_next_quarter": "lower Brier" if gain > 0.002 else "no gain"}
        two = [(p, q, y) for p, q, y in rows if p is not None and q is not None and y is not None]
        d2 = float(np.mean([(p - q) ** 2 for p, q, _ in two]))
        single = float(np.mean([((p - y) ** 2 + (q - y) ** 2) / 2 for p, q, y in two]))
        mean2 = float(np.mean([((p + q) / 2 - y) ** 2 for p, q, y in two]))
        out["mean_of_two"][lab] = {"n": len(two), "mean_squared_difference_of_two_runs": round(d2, 5), "predicted_gain": round(d2 / 4, 5),
                                   "brier_one_sample": round(single, 4), "brier_mean_of_two": round(mean2, 4), "gain": round(single - mean2, 5)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "maps.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[maps] written to {OUT / 'maps.json'}, sha256 {hashlib.sha256((OUT / 'maps.json').read_bytes()).hexdigest()[:16]}")


# ---------------------------------------------------------------- what can be read with no outcome

def table(rows: list[dict], got: dict[str, dict]) -> dict:
    """Probabilities and ledgers by release and question, from the replies of record."""
    out = {}
    for r in rows:
        n = r["n"]
        rep = {arm: (got[f"{arm}{n:03d}"]["reply"] if f"{arm}{n:03d}" in got else None) for arm in ARMS}
        out[n] = {lab: {"a1": e88.prob(r["a1_reply"], lab), "v": e88.prob(rep["v"], lab), "cq": e88.prob(rep["cq"], lab),
                        "la": e88.ledger(rep["la"], lab) if rep["la"] else None}
                  for lab in LABELS}
    return out


def atseal(a: argparse.Namespace) -> None:
    env.need_drive()
    rows, got = sample(), replies()
    t = table(rows, got)
    out: dict = {"experiment": "EXP-0089", "releases": len(rows), "answered": {arm: sum(arm_of(i) == arm for i in got) for arm in ARMS},
                 "canary_failures": sum(not r["canary_ok"] for r in got.values())}
    use = [e83.cli_usage(e23.run_dir(RUN), r["id"]) for r in got.values()]
    if use:
        out["usage"] = {"calls": len(use), "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in use)),
                        "cost_usd": round(float(sum(u["cost_usd"] or 0 for u in use)), 2), "models": sorted({m for u in use for m in u["models"]})}
    for lab in LABELS:
        o: dict = {}
        two = [(x[lab]["a1"], x[lab]["v"]) for x in t.values() if x[lab]["a1"] is not None and x[lab]["v"] is not None]
        if two:
            d2 = float(np.mean([(p - q) ** 2 for p, q in two]))
            o["a1_and_its_second_sample"] = {"n": len(two), "mean_abs_difference": round(float(np.mean([abs(p - q) for p, q in two])), 4),
                                             "same_side": round(float(np.mean([(p > 0.5) == (q > 0.5) for p, q in two])), 4),
                                             "mean_squared_difference": round(d2, 5), "predicted_gain_of_the_mean_of_two": round(d2 / 4, 5)}
        comp = [(x[lab]["a1"], x[lab]["v"], x[lab]["cq"]) for x in t.values() if x[lab]["cq"] is not None and x[lab]["a1"] is not None]
        if comp:
            s = [p + c - 1 for p, _, c in comp]
            o["yes_and_complement"] = {"n": len(comp), "mean_sum_less_one": interval_of(s), "mean_abs_sum_less_one": round(float(np.mean(np.abs(s))), 4),
                                       "within_5_points": int(sum(abs(v) <= 0.05 for v in s))}
        for arm in LEDGER_ARMS:
            ok = [x[lab][arm] for x in t.values() if x[lab][arm] and x[lab][arm]["well_formed"]]
            asked = [x[lab][arm] for x in t.values() if x[lab][arm] and x[lab][arm]["p"] is not None]
            b: dict = {"probabilities_read": len(asked), "well_formed": len(ok)}
            if ok:
                gp = [v["gap_points"] for v in ok]
                b.update({f"f_code_within_{e88.NEAR:g}_points": int(sum(g <= e88.NEAR for g in gp)), f"within_{e88.WIDE:g}_points": int(sum(g <= e88.WIDE for g in gp)),
                          "gap_points_median": round(float(np.median(gp)), 2), "computes_to_its_answer": bool(sum(g <= e88.NEAR for g in gp) >= e88.SHARE * len(ok)),
                          "lines_per_ledger": round(float(np.mean([v["lines"] for v in ok])), 2), "base_rate_mean": round(float(np.mean([v["base"] for v in ok])), 4)})
            both = [(x[lab][arm]["p"], x[lab]["a1"]) for x in t.values() if x[lab][arm] and x[lab][arm]["p"] is not None and x[lab]["a1"] is not None]
            if both:
                b["mean_abs_difference_from_a1"] = round(float(np.mean([abs(p - q) for p, q in both])), 4)
            o[arm] = b
        out[lab] = o
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "atseal.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def interval_of(d: list[float]) -> dict | None:
    return {k: round(v, 4) for k, v in sc.paired_interval(np.array(d), np.arange(len(d))).items()} if len(d) >= 8 else None


# ---------------------------------------------------------------- sealing

def seal(a: argparse.Namespace) -> None:
    """EXP-0048's rule: a company that has filed an earnings 8-K after the release used is dropped
    and listed. Forecasts stay on the drive; the manifest holds hashes and the fixed maps only."""
    env.need_drive()
    import exp0048_s2_prospective as e48  # noqa: PLC0415  (its EDGAR check; needs EDGAR_IDENTITY)
    if not os.environ.get("EDGAR_IDENTITY"):
        sys.exit("EDGAR_IDENTITY is not set")
    now = dt.datetime.now(dt.timezone.utc)
    if now.date().isoformat() >= DEADLINE:
        sys.exit(f"past the sealing deadline {DEADLINE}")
    rows, got = sample(), replies()
    dropped, out = [], []
    for r in rows:
        later = e48.later_earnings_8k(r["cik"], r["release_date"])
        if later:
            dropped.append({"episode": r["episode"], "symbol": r["symbol"], "later_8k": later})
            continue
        for arm in ARMS:
            cid = f"{arm}{r['n']:03d}"
            if cid in got:
                reply = got[cid]["reply"]
                out.append({"id": cid, "arm": arm, "episode": r["episode"], "cik": r["cik"], "symbol": r["symbol"], "release_date": r["release_date"],
                            "record_id": got[cid]["id"], "canary_ok": got[cid]["canary_ok"],
                            "reply_sha256": hashlib.sha256(reply.encode()).hexdigest(), "reply": reply})
    fpath = OUT / "forecasts.jsonl"
    fpath.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    maps_path = OUT / "maps.json"
    manifest = {"experiment": "EXP-0089", "version": VERSION, "sealed_utc": now.isoformat(timespec="seconds"), "forecasts": len(out),
                "by_arm": {arm: sum(r["arm"] == arm for r in out) for arm in ARMS}, "releases": len({r["episode"] for r in out}),
                "dropped_for_later_release": dropped,
                "forecasts_file_sha256": hashlib.sha256(fpath.read_bytes()).hexdigest(),
                "calls_file_sha256": hashlib.sha256((OUT / "calls.jsonl").read_bytes()).hexdigest(),
                "s2_forecasts_file_sha256": hashlib.sha256((S2_OUT / "forecasts.jsonl").read_bytes()).hexdigest(),
                "formats_sha256": hashlib.sha256(json.dumps(e88.FORMAT, sort_keys=True).encode()).hexdigest(),
                "turned_questions_sha256": hashlib.sha256(json.dumps(TURNED).encode()).hexdigest(),
                "skill_block_sha256_16": e36.considerations()[1],
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "ledger_script_sha256": hashlib.sha256(Path(e88.__file__).read_bytes()).hexdigest(),
                "maps_sha256": hashlib.sha256(maps_path.read_bytes()).hexdigest() if maps_path.exists() else None,
                "maps": json.loads(maps_path.read_text(encoding="utf-8")) if maps_path.exists() else None,
                "per_forecast": [{"id": r["id"], "episode": r["episode"], "reply_sha256": r["reply_sha256"]} for r in out]}
    SEALS.mkdir(parents=True, exist_ok=True)
    (SEALS / "exp0089_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in manifest.items() if k not in ("per_forecast", "maps")}, indent=2))
    print(f"commit and push {SEALS / 'exp0089_manifest.json'} before {DEADLINE} and before any of these companies reports again")


# ---------------------------------------------------------------- scoring, once, when the labels exist

def score(a: argparse.Namespace) -> None:
    """``--labels``: a JSON file {episode: {revenue, gross_margin, operating_margin, net_income}} with
    true, false or null, built by S2 for EXP-0048 from the December quarter's first filings. Only
    sealed forecasts are scored: the file written by ``seal`` is read, not the dispatch record."""
    env.need_drive()
    labels = json.loads(Path(a.labels).read_text(encoding="utf-8"))
    sealed = [json.loads(line) for line in open(OUT / "forecasts.jsonl", encoding="utf-8")]
    manifest = json.loads((SEALS / "exp0089_manifest.json").read_text(encoding="utf-8"))
    assert hashlib.sha256((OUT / "forecasts.jsonl").read_bytes()).hexdigest() == manifest["forecasts_file_sha256"], "the forecasts file is not the sealed one"
    rows = [r for r in sample() if any(s["episode"] == r["episode"] for s in sealed)]
    got = {s["id"]: {"reply": s["reply"]} for s in sealed}
    t = table(rows, got)
    maps_, stretch, base = manifest["maps"]["recalibration"], manifest["maps"]["stretch"], manifest["maps"]["base_rates_by_code"]
    out: dict = {"experiment": "EXP-0089", "releases": len(rows), "labels_file_sha256": hashlib.sha256(Path(a.labels).read_bytes()).hexdigest()}
    for lab in LABELS:
        y = {r["n"]: labels.get(r["episode"], {}).get(lab) for r in rows}
        p = {"A1 (S2's sealed)": {n: x[lab]["a1"] for n, x in t.items()}, "A1 second sample": {n: x[lab]["v"] for n, x in t.items()}}
        p["mean of the two"] = {n: (None if x[lab]["a1"] is None or x[lab]["v"] is None else (x[lab]["a1"] + x[lab]["v"]) / 2) for n, x in t.items()}
        p["A1 recalibrated"] = {n: (None if x[lab]["a1"] is None else apply_map(x[lab]["a1"], maps_[lab])) for n, x in t.items()}
        p["A1 stretched"] = {n: (None if x[lab]["a1"] is None else apply_map(x[lab]["a1"], stretch[lab])) for n, x in t.items()}
        for arm in LEDGER_ARMS:
            p[arm] = {n: (x[lab][arm]["p"] if x[lab][arm] else None) for n, x in t.items()}
            p[f"{arm} F-code"] = {n: (x[lab][arm].get("f_code") if x[lab][arm] else None) for n, x in t.items()}
            p[f"{arm} base rate"] = {n: (x[lab][arm]["base"] if x[lab][arm] and x[lab][arm]["well_formed"] else None) for n, x in t.items()}
            p[f"{arm} evidence, base rate by code"] = {n: (env.sigmoid(e88.logit(base[lab]["share_yes"]) + sum(x[lab][arm]["logs"]))
                                                           if x[lab][arm] and x[lab][arm]["well_formed"] else None) for n, x in t.items()}
        p["always 0.5"] = {n: 0.5 for n in t}
        # added at sealing, before any outcome (registry, EXP-0089): yes and its complement made to sum to one
        p["A1 made coherent"] = {n: (None if x[lab]["a1"] is None or x[lab]["cq"] is None else (x[lab]["a1"] + 1 - x[lab]["cq"]) / 2) for n, x in t.items()}
        ids = list(t)
        ro = {name: {n: e88.readout(v[n], y[n]) for n in ids} for name, v in p.items()}
        o: dict = {"yes": sum(v is True for v in y.values()), "no": sum(v is False for v in y.values()),
                   "level": {name: e88.level(list(v.values())) for name, v in ro.items()}}
        brier = lambda name: {n: (None if ro[name][n] is None else -(1 - ro[name][n]) ** 2) for n in ids}  # noqa: E731  (negative, so that more is better)
        o["paired_readout"] = {f"{x} less {z}": e88.paired(ro[x], ro[z], ids) for x, z in (
            ("la", "A1 (S2's sealed)"), ("la F-code", "la"), ("la base rate", "A1 (S2's sealed)"), ("la base rate", "always 0.5"),
            ("A1 second sample", "A1 (S2's sealed)"))}
        o["paired_brier_gain"] = {f"{x} over {z}": e88.paired(brier(x), brier(z), ids) for x, z in (
            ("mean of the two", "A1 (S2's sealed)"), ("A1 recalibrated", "A1 (S2's sealed)"), ("A1 stretched", "A1 (S2's sealed)"),
            ("la", "A1 (S2's sealed)"), ("la evidence, base rate by code", "A1 (S2's sealed)"), ("A1 made coherent", "A1 (S2's sealed)"))}
        for arm in LEDGER_ARMS:
            pairs = [(s, y[n]) for n, x in t.items() if x[lab][arm] and x[lab][arm]["well_formed"] and y[n] is not None for s in x[lab][arm]["logs"]]
            moved = [(s, yy) for s, yy in pairs if s != 0]
            o[f"{arm} lines"] = {"scored": len(pairs), "direction_matched_outcome": round(float(np.mean([(s > 0) == bool(yy) for s, yy in moved])), 4) if moved else None}
        out[lab] = o
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- self-test (no model)

def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    rows, calls = sample(), plan()
    cq = complement_set(rows)
    by = {c["id"]: c["prompt"] for c in calls}
    r0 = rows[0]
    back = turned(r0["a1_prompt"])
    for old, new in TURNED:
        back = back.replace(new, old)
    xs, ys = [0.2, 0.4, 0.6, 0.8, 0.3, 0.7, 0.55, 0.45], [False, False, True, True, False, True, True, False]
    ia, ib = fit_logistic(xs, ys)
    checks = {
        "172 releases, S2's sealed A1 replies readable on revenue": len(rows) == 172 and all(e88.prob(r["a1_reply"], "revenue") is not None for r in rows),
        "calls: two a release and 60 complements, ids unique": len(calls) == 2 * 172 + 60 and len({c["id"] for c in calls}) == len(calls) and len(cq) == 60,
        "v is S2's A1 prompt verbatim": all(by[f"v{r['n']:03d}"] == r["a1_prompt"] for r in rows),
        "the ledger arm differs from A1 in the format only": all(by[f"{arm}{r['n']:03d}"].replace(e88.FORMAT[arm], e88.OLD_FORMAT) == r["a1_prompt"] for r in rows for arm in LEDGER_ARMS),
        "the complement differs from A1 in the four questions only": back == r0["a1_prompt"] and turned(r0["a1_prompt"]) != r0["a1_prompt"]
        and all(by[f"cq{n:03d}"].count("LOWER") == 1 for n in cq),
        "arms are read from ids": [arm_of(i) for i in ("v012", "la012", "la012.r1", "cq012")] == ["v", "la", "la", "cq"],
        "the form check has every arm": {arm_of(i) for i in check_ids()} == set(ARMS) and len(check_ids()) == 3 * CHECK,
        "a logistic fit separates and maps": ib > 0 and apply_map(0.8, {"intercept": ia, "slope": ib}) > apply_map(0.2, {"intercept": ia, "slope": ib}),
        "a slope alone leaves one half where it is": fit_slope(xs, ys) > 0 and apply_map(0.5, {"slope": 1.7}) == 0.5,
        "no release of the sample is in the clean quarter's key": not ({r["cik"] + r["release_date"] for r in rows} & {k["cik"] + k["quarter_end"] for k in e88.key()}),
    }
    out = {"version": VERSION, "releases": len(rows), "calls": len(calls), "calls_by_arm": {arm: sum(arm_of(c["id"]) == arm for c in calls) for arm in ARMS},
           "release_dates": [min(r["release_date"] for r in rows), max(r["release_date"] for r in rows)], "checks": checks,
           "approx_prompt_tokens_median": int(np.median([len(c["prompt"]) // 4 for c in calls]))}
    passed = all(checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", selftest), ("maps", maps), ("prepare", prepare), ("run", run), ("formcheck", formcheck),
                     ("atseal", atseal), ("seal", seal), ("score", score)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
            s.add_argument("--arms", default="")
        if name == "formcheck":
            s.add_argument("--show", action="store_true")
        if name == "score":
            s.add_argument("--labels", required=True)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
