"""EXP-0085: headroom probe, second part, for sub-study S3 (steps S3-a.5 and S3-a.6, continued).

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 5.2, 5.3, 8 and 17.
An engineering measurement with no hypothesis, on the transport and the two definitions of
EXP-0083 (Claude Opus 5.5 through the subscription, headless, one fresh process per item, no
tool). EXP-0083 asked Level 1 items in the plain form, where the dependence is said in so many
words. This probe asks the cells it left out, to find where headroom is.

  Effort (20 calls). In EXP-0083 the two definitions, which differ in their effort line only,
    billed the same output tokens. EXP-0027's call passes that line inside the inline
    definition; the CLI also has a session flag, ``--effort``. The ten F2 and F3 items of 12 to
    16 statements of EXP-0083's probe are asked once with ``--effort low`` and once with
    ``--effort max`` on the command line, to see whether effort can be set on this transport
    at all. This script's ``one`` is EXP-0027's call with that flag added where an arm names it.
    Result, 2026-11-29: the flag sets effort (2,928 output tokens a call at max against 457 at
    low) and the definition's line does not (593 and 615 with the two definitions and no
    flag). Two changes followed, made before any other call: the Level 1 arm ``dl`` below also
    passes ``--effort low``, since without the flag it would be the same arm as ``dh``; and 20
    more calls (``prepare2``) ask the same ten items with ``--effort medium`` and ``--effort
    high``, to place the default that every call without the flag runs at.

  Level 1, the forms not yet asked (180 calls)
    provenance  the 30 F2 and F3 items of EXP-0083's probe, with the dependence left to an
                attribution ("as reported by V"); paired with their plain form in EXP-0083
    partial     15 fresh F2 items whose relays copy with probability 0.62 or 0.43 (formal form)
    each at effort low (``--effort low``) and at the default (no flag), two samples

  Level 2, where the rates are learned from a record (EXP-0084; 54 fresh items; 432 calls)
    csh   tallies, universe stated, effort high     the inference alone
    csl   tallies, universe stated, effort low      the same with the least deliberation: the
                                                    low definition and ``--effort low`` as well
    tsh   table, universe stated, effort high       the same with the counting to do
    cuh   tallies, universe unstated, effort high   what a newcomer does by default
    two samples each

The rules below were fixed in the registry before the first call. An unparsable reply scores
0.5 and is counted. A family is at the ceiling for an arm when the mean absolute error in
log-odds of its answers is below 0.10 and their 95th percentile below 0.30 (EXP-0082's
``at_ceiling``). Three paired contrasts on the same Level 2 items are reported with a bootstrap
interval over items and no threshold: table less tallies, effort low less high, universe
unstated less stated. For the unstated arm the distance is given to three forecasts (the
reference, the smoothed naive Bayes, the naive Bayes on raw frequencies), because part of its
distance from the reference is what no newcomer can know.

    conda run --no-capture-output -n nlab python research/experiments/exp0085_s3a_probe2.py prepare
    conda run --no-capture-output -n nlab python research/experiments/exp0085_s3a_probe2.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0085_s3a_probe2.py score
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0083_s3a_probe as e83  # noqa: E402  (sets the dispatch root and the two definitions)
import exp0084_s3a_env_l2_v0 as l2  # noqa: E402

env, ren, sc, e23 = e83.env, e83.ren, e83.sc, e83.e23
OUT = env.DRIVE / "s3" / "exp0085"
RUN = "exp0085_probe2"
e83.RUN["probe2"] = RUN
DRAW_PARTIAL = 20261202
DRAW_L2 = 20261203
L2_REPS = 3
ARMS_L1 = {"dl": "low", "dh": "high"}
ARMS_L2 = {"csh": ("counts", "stated", "high"), "csl": ("counts", "stated", "low"),
           "tsh": ("table", "stated", "high"), "cuh": ("counts", "unstated", "high")}
CONTRASTS = {"table less tallies": ("tsh", "csh"), "effort low less high": ("csl", "csh"), "unstated less stated": ("cuh", "csh")}
FLAG = {"fl": "low", "fx": "max", "csl": "low", "dl": "low", "fm": "medium", "fh": "high"}   # arms that set effort on the command line
FLAG_ARMS = {"fl": "low", "fx": "high"}             # the effort check: arm -> definition
FLAG_ARMS_2 = {"fm": "high", "fh": "high"}          # added after the check: where is the default?


def effort_items() -> list[dict]:
    return [it for it in e83.probe_items() if it["family"] in ("F2", "F3") and it["cell"]["size"] == "large"]


def one(d: Path, c: dict) -> str:
    """EXP-0027's call, with ``--effort`` on the command line for the arms in FLAG."""
    e27, e25 = e83.e27, e83.e27.e25
    arm = c["id"].rsplit(".", 2)[1]
    cmd = [str(e25.CLAUDE), "-p", "--agents", e27.definition(c["agent"]), "--agent", c["agent"], *e27.FLAGS]
    cmd += ["--effort", FLAG[arm]] if arm in FLAG else []
    try:
        e27.CWD.mkdir(parents=True, exist_ok=True)
        p = subprocess.run(cmd, input=c["prompt"], capture_output=True, text=True, timeout=e25.TIMEOUT, cwd=e27.CWD, env=e27.ENV)
        j = json.loads(p.stdout)
    except Exception as err:  # the call stays unanswered and is tried again on the next run
        return f"{c['id']} error: {type(err).__name__}: {str(err)[:100]}"
    (d / "cli").mkdir(exist_ok=True)
    (d / "cli" / f"{c['id']}.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    if j.get("is_error") or not isinstance(j.get("result"), str):
        return f"{c['id']} error: {str(j.get('result'))[:100]}"
    u = j.get("usage") or {}
    tokens = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    usage = {"subagent_tokens": tokens, "tool_uses": (j.get("num_turns") or 1) - 1, "duration_ms": j.get("duration_ms"),
             "transport": "cli-v2-isolated" + (f", --effort {FLAG[arm]}" if arm in FLAG else ""), "models": sorted((j.get("modelUsage") or {}).keys())}
    (d / "inbox" / f"{c['id']}.usage.json").write_text(json.dumps(usage), encoding="utf-8")
    (d / "inbox" / f"{c['id']}.txt").write_text(j["result"], encoding="utf-8")
    return f"{c['id']} ok {tokens}"


def provenance_items() -> list[dict]:
    return [it for it in e83.probe_items() if "provenance" in ren.forms_of(it)]


def partial_items() -> list[dict]:
    items = [it for it in env.draw_family("dev", DRAW_PARTIAL, "F2", 4) if it["cell"]["rep"] == 3]
    assert all(ren.forms_of(it) == ("formal",) for it in items)
    return items


def l2_items() -> list[dict]:
    return l2.draw_set("dev", DRAW_L2, L2_REPS)


def blind(it: dict) -> dict:
    return {"id": it["id"], "world": it["world"]}


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = []
    for it in effort_items():
        body = e83.text_of(it)
        calls += [{"id": f"{it['id']}.plain.{arm}.s1", "agent": e83.AGENT[definition], "prompt": body + e83.ASK_P}
                  for arm, definition in FLAG_ARMS.items()]
    for form, items in (("provenance", provenance_items()), ("formal", partial_items())):
        for it in items:
            body = ren.render(blind(it), form)
            calls += [{"id": f"{it['id']}.{form}.{arm}.s{s}", "agent": e83.AGENT[effort], "prompt": body + e83.ASK_P}
                      for s in (1, 2) for arm, effort in ARMS_L1.items()]
    for it in l2_items():
        for s in (1, 2):
            for arm, (layout, form, effort) in ARMS_L2.items():
                calls.append({"id": f"{it['id']}.{arm}.s{s}", "agent": e83.AGENT[effort],
                              "prompt": l2.render(blind(it), layout, form) + e83.ASK_P})
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    fixed = {"ask_probability": e83.ASK_P, "process": l2.PROCESS, "known": {"|".join(k): v for k, v in l2.KNOWN.items()},
             "definitions": {k: (e83.e27.e25.REPO / ".claude" / "agents" / f"{v}.md").read_text(encoding="utf-8") for k, v in e83.AGENT.items()}}
    record = {"experiment": "EXP-0085", "calls": len(calls), "draw_partial": DRAW_PARTIAL, "draw_l2": DRAW_L2,
              "environment": [env.VERSION, l2.VERSION], "renderer": ren.VERSION,
              "sha256_fixed_texts": hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(f"[prepare] {len(calls)} calls; fixed texts {record['sha256_fixed_texts'][:16]}; calls {record['sha256_calls'][:16]}")


def prepare2(a: argparse.Namespace) -> None:
    """The 20 calls added after the effort check: the same ten items at medium and at high."""
    env.need_drive()
    calls = [{"id": f"{it['id']}.plain.{arm}.s1", "agent": e83.AGENT[definition], "prompt": e83.text_of(it) + e83.ASK_P}
             for it in effort_items() for arm, definition in FLAG_ARMS_2.items()]
    path = OUT / "calls_effort2.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(f"[prepare2] {len(calls)} calls; {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")


def run(a: argparse.Namespace) -> None:
    e83.e27.one = one       # EXP-0083's loop, this script's call
    e83.run(argparse.Namespace(which="probe2", n=a.n))


# ---------------------------------------------------------------- scoring

def collect(d: Path, recs: dict, items: list[dict], tag: str) -> tuple[np.ndarray, int, list[dict]]:
    """Two samples per item for one arm: probabilities (0.5 where unparsable), their count, usage."""
    p = np.full((len(items), 2), np.nan)
    unparsed, use = 0, []
    for i, it in enumerate(items):
        for s in (1, 2):
            r = recs.get(f"{it['id']}.{tag}.s{s}")
            if r is None:
                continue
            v = sc.parse_probability(r["reply"])
            p[i, s - 1] = sc.UNPARSED if v is None else v
            unparsed += v is None
            use.append(e83.cli_usage(d, r["id"]))
    return p, unparsed, use


def measures(p: np.ndarray, q: np.ndarray) -> dict:
    err = np.abs(sc.logodds_error(p, q[:, None]))
    return {"n": int(len(q)), "mean_abs_logodds_error": round(float(err.mean()), 4), "p95": round(float(np.quantile(err, 0.95)), 4),
            "largest": round(float(err.max()), 4), "excess_brier": round(float(sc.excess_brier(p, q[:, None]).mean()), 5),
            "at_ceiling": sc.at_ceiling(p, q[:, None]),
            "sample_gap_logodds": round(float(np.abs(sc.logit(p[:, 0]) - sc.logit(p[:, 1])).mean()), 4),
            "identical_samples": round(float((p[:, 0] == p[:, 1]).mean()), 3)}


def by_group(p: np.ndarray, q: np.ndarray, keys: list) -> dict:
    return {str(k): measures(p[[kk == k for kk in keys]], q[[kk == k for kk in keys]]) for k in dict.fromkeys(keys)}


def regression(y: np.ndarray, columns: dict, boot: int = 2000, seed: int = 0) -> dict:
    """Least squares of y on the columns with an intercept; intervals from a bootstrap over items."""
    x = np.column_stack([np.ones(len(y))] + list(columns.values()))
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    rng = np.random.default_rng(seed)
    draws = np.array([np.linalg.lstsq(x[i], y[i], rcond=None)[0] for i in rng.integers(len(y), size=(boot, len(y)))])
    lo, hi = np.quantile(draws, [0.025, 0.975], axis=0)
    return {name: {"estimate": round(float(beta[j]), 3), "low": round(float(lo[j]), 3), "high": round(float(hi[j]), 3)}
            for j, name in enumerate(("intercept", *columns))}


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    out: dict = {"experiment": "EXP-0085", "recorded": len(recs), "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "effort": {}, "level_1": {}, "level_2": {}}

    # the effort check: the flag on the command line, against the definitions alone in EXP-0083
    old_dir = e23.run_dir(e83.RUN["probe"])
    for arm, where, tag in (("fl", d, "plain.fl.s1"), ("fm", d, "plain.fm.s1"), ("fh", d, "plain.fh.s1"), ("fx", d, "plain.fx.s1"),
                            ("definition_low_no_flag", old_dir, "dl.s1"), ("definition_high_no_flag", old_dir, "dh.s1")):
        rows = []
        for it in effort_items():
            f = where / "cli" / f"{it['id']}.{tag}.json"
            if f.exists():
                u = json.loads(f.read_text(encoding="utf-8")).get("usage") or {}
                reply = (where / "inbox" / f"{it['id']}.{tag}.txt").read_text(encoding="utf-8")
                v = sc.parse_probability(reply)
                rows.append((u.get("output_tokens") or 0, (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0,
                             v is not None and abs(v - it["posterior"]) <= 0.00005 + 1e-12))
        if rows:
            out["effort"][arm] = {"calls": len(rows), "mean_output_tokens": round(float(np.mean([r[0] for r in rows])), 1),
                                  "mean_thinking_tokens": round(float(np.mean([r[1] for r in rows])), 1), "exact": int(sum(r[2] for r in rows))}
    if "fl" in out["effort"] and "fx" in out["effort"]:
        out["effort"]["max_over_low"] = round(out["effort"]["fx"]["mean_output_tokens"] / out["effort"]["fl"]["mean_output_tokens"], 2)
        out["effort"]["flag_sets_effort"] = out["effort"]["max_over_low"] >= 1.5

    # Level 1: provenance form (paired with EXP-0083's plain form) and partial copies
    plain = {r["id"]: r for r in e23.records(e23.run_dir(e83.RUN["probe"]))}
    for form, items in (("provenance", provenance_items()), ("formal", partial_items())):
        q = np.array([it["posterior"] for it in items])
        naive = np.array([it["rules"]["independent"] for it in items])
        for arm in ARMS_L1:
            p, unparsed, use = collect(d, recs, items, f"{form}.{arm}")
            have = ~np.isnan(p).any(1)
            row: dict = {"items_with_two_samples": int(have.sum()), "unparsed": int(unparsed), "usage": e83.mean_usage(use) if use else None}
            if have.sum() >= 8:
                kept = [it for it, h in zip(items, have) if h]
                pp, qq = p[have], q[have]
                row.update(measures(pp, qq))
                row["by_family"] = by_group(pp, qq, [it["family"] for it in kept])
                m = sc.logit(pp.mean(1))
                row["nearer_the_double_counter"] = round(float(np.mean(np.abs(m - sc.logit(naive[have])) < np.abs(m - sc.logit(qq)))), 3)
                row["response_function"] = {k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in sc.response_function(pp.mean(1), kept, boot=1000).items()}
                if form == "provenance":  # the same items in the plain form, from EXP-0083
                    was = np.full((len(items), 2), np.nan)
                    for i, it in enumerate(items):
                        for s in (1, 2):
                            r = plain.get(f"{it['id']}.{arm}.s{s}")
                            if r is not None:
                                v = sc.parse_probability(r["reply"])
                                was[i, s - 1] = sc.UNPARSED if v is None else v
                    both = have & ~np.isnan(was).any(1)
                    gap = (np.abs(sc.logodds_error(p[both], q[both][:, None])).mean(1) - np.abs(sc.logodds_error(was[both], q[both][:, None])).mean(1))
                    row["provenance_less_plain_abs_logodds_error"] = {k: round(v, 4) for k, v in sc.paired_interval(gap, np.arange(both.sum())).items()}
            out["level_1"][f"{form}.{arm}"] = row

    # Level 2
    items = l2_items()
    q = np.array([it["posterior"] for it in items])
    rules = {"reference": q, **{k: np.array([it["rules"][k] for it in items]) for k in ("laplace", "plugin", "logistic", "base_rate")},
             "oracle": np.array([it["gold"]["oracle"] for it in items])}
    err_of: dict = {}
    for arm in ARMS_L2:
        p, unparsed, use = collect(d, recs, items, arm)
        have = ~np.isnan(p).any(1)
        row = {"items_with_two_samples": int(have.sum()), "unparsed": int(unparsed), "usage": e83.mean_usage(use) if use else None}
        if have.sum() >= 8:
            kept = [it for it, h in zip(items, have) if h]
            pp, qq = p[have], q[have]
            m = sc.logit(pp.mean(1))
            row.update(measures(pp, qq))
            row["parts"] = {k: round(v, 5) for k, v in sc.parts(pp, qq).items()}
            row["by_family"] = by_group(pp, qq, [it["family"] for it in kept])
            row["by_family_and_length"] = by_group(pp, qq, [f"{it['family']} N={it['cell']['n']}" for it in kept])
            row["by_size"] = by_group(pp, qq, [it["cell"]["size"] for it in kept])
            dist = {k: np.abs(m - sc.logit(v[have])) for k, v in rules.items()}
            row["mean_abs_logodds_distance_to"] = {k: round(float(v.mean()), 4) for k, v in dist.items()}
            names = ("reference", "laplace", "plugin", "logistic", "base_rate")
            nearest = [min(names, key=lambda k: (dist[k][i], names.index(k))) for i in range(len(kept))]
            row["nearest"] = {k: nearest.count(k) for k in names}
            row["slope_on_reference"] = regression(m, {"reference_logit": sc.logit(qq)}, boot=1000)
            row["response_function"] = regression(m, {k: np.array([it["terms"][k] for it in kept]) for k in ("base_logit", "llr_true", "dud_mass", "unshrunk_mass")}, boot=1000)
            row["outcome_brier"] = {"model": round(float(((pp.mean(1) - np.array([it["gold"]["outcome"] for it in kept])) ** 2).mean()), 4),
                                    "reference": round(float(((qq - np.array([it["gold"]["outcome"] for it in kept])) ** 2).mean()), 4)}
            err_of[arm] = (have, np.abs(sc.logodds_error(p, q[:, None])).mean(1), sc.excess_brier(p, q[:, None]).mean(1))
        out["level_2"][arm] = row
    out["level_2"]["contrasts"] = {}
    for name, (x, y) in CONTRASTS.items():
        if x in err_of and y in err_of:
            both = err_of[x][0] & err_of[y][0]
            if both.sum() >= 8:
                idx = np.arange(both.sum())
                out["level_2"]["contrasts"][name] = {
                    "items": int(both.sum()),
                    "abs_logodds_error": {k: round(v, 4) for k, v in sc.paired_interval(err_of[x][1][both] - err_of[y][1][both], idx).items()},
                    "excess_brier": {k: round(v, 5) for k, v in sc.paired_interval(err_of[x][2][both] - err_of[y][2][both], idx).items()}}
    print(json.dumps(out, indent=1))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("prepare", prepare), ("prepare2", prepare2), ("run", run), ("score", score)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
