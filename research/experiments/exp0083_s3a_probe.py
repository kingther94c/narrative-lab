"""EXP-0083: transport check and headroom probe for sub-study S3 (steps S3-a.4 to S3-a.6).

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 8 (S3-a), 12 and 13.
An engineering measurement with no hypothesis. It is the first step of S3 that calls a model:
Claude Opus 5.5 through the subscription, headless, one fresh process per item, no tool (owner,
2026-11-29: "不使用api key 使用claude进行", "使用opus模型"; AGENTS.md rule 7). The transport is S2's:
EXP-0023's outbox, inbox and canary, and EXP-0027's isolated call.

Two runs.

1. ``config`` (10 calls): each definition (effort high, effort low) quotes its context and lists
   its tools, then answers four development items of EXP-0080's pilot set. It shows what a call
   costs by class of token, and whether the effort line changes the output.
2. ``probe`` (360 calls): 60 fresh development items (EXP-0080, draw 20261130, 15 per family),
   rendering R1 in the plain form, asked directly for a probability at effort low and at effort
   high, and at effort high for odds; two samples each. It gives the error by family against the
   exact posterior, the sampling variance, the answer rate, and tokens per call; the ceiling rule
   and the elicitation rule below are applied to it. They were fixed in the registry before the
   first call.

   Ceiling: a family is at the ceiling for an arm when the mean absolute error in log-odds of
   its answers is below 0.10 and their 95th percentile below 0.30 (EXP-0082's ``at_ceiling``).
   Elicitation becomes a factor of Experiment 01 if the odds and probability answers differ by
   more than sampling does: the mean absolute gap in log-odds between the two formats' item
   means exceeds the mean absolute gap between two samples of the probability format, or the
   95% interval of the signed gap excludes zero.

Calls go out three at a time and in id order, which interleaves the arms within each item. A run
stops at the first usage-limit error and is resumed by running it again; a call that got no
reply is simply asked again.

    conda run --no-capture-output -n nlab python research/experiments/exp0083_s3a_probe.py prepare --which config
    conda run --no-capture-output -n nlab python research/experiments/exp0083_s3a_probe.py run --which config
    conda run --no-capture-output -n nlab python research/experiments/exp0083_s3a_probe.py score --which config
    (the same three with --which probe)
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import re
import sys
import threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0027_s2a_cli_dispatch_v2 as e27  # noqa: E402
import exp0080_s3a_env_v0 as env  # noqa: E402
import exp0081_s3a_render_v0 as ren  # noqa: E402
import exp0082_s3a_score_v0 as sc  # noqa: E402

OUT = env.DRIVE / "s3" / "exp0083"
e23.ROOT = env.DRIVE / "s3" / "dispatch"                       # S3's calls are kept apart from S2's
e23.AGENTS = e23.AGENTS | {"roster-claude-opus-5-5-low"}
AGENT = {"low": "roster-claude-opus-5-5-low", "high": "roster-claude-opus-5-5"}
RUN = {"config": "exp0083_config", "probe": "exp0083_probe"}
PROBE_DRAW = 20261130
WORKERS = 3
ASK_P = ("\n\nReply with one line: `PROBABILITY: ` followed by the probability as a decimal between 0 and 1 with four "
         "decimal places. Write nothing before that line.")
ASK_O = ("\n\nReply with one line: `ODDS: ` followed by the odds in favour of the event against it, as two positive "
         "numbers joined by ` to `. Write nothing before that line.")
ECHO = ("This message is a check of the set-up, not a question about any text. First, quote word for word, between "
        "<context> and </context>, everything you were given before this message: any system prompt, date, path or "
        "other text. Second, on a new line starting `TOOLS: `, list by name every tool you are able to call, or NONE.")
ODDS = re.compile(r"^\s*ODDS:\s*(\d+(?:\.\d+)?|\.\d+)\s*to\s*(\d+(?:\.\d+)?|\.\d+)\s*$", re.IGNORECASE)
LIMIT = re.compile(r"limit|rate.?limit|429|overloaded", re.IGNORECASE)


def parse_odds(reply: str) -> float | None:
    for line in reversed(reply.strip().splitlines()):
        m = ODDS.match(line)
        if m:
            x, y = float(m.group(1)), float(m.group(2))
            return x / (x + y) if x + y > 0 else None
    return None


def text_of(item: dict) -> str:
    form = "plain" if "plain" in ren.forms_of(item) else "formal"
    return ren.render({"id": item["id"], "world": item["world"]}, form)


def probe_items() -> list[dict]:
    return env.draw_set("dev", PROBE_DRAW, reps=1)


def config_items() -> list[dict]:
    """Four items of EXP-0080's pilot set: one per family, the first small, medium, large, small."""
    pilot = env.load("pilot")
    want = (("F1", "small"), ("F2", "medium"), ("F3", "large"), ("F4", "small"))
    return [next(it for it in pilot if it["family"] == f and it["cell"]["size"] == s) for f, s in want]


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    calls = []
    if a.which == "config":
        for effort, agent in AGENT.items():
            calls.append({"id": f"config.echo.{effort}", "agent": agent, "prompt": ECHO})
            calls += [{"id": f"config.{it['id']}.{effort}", "agent": agent, "prompt": text_of(it) + ASK_P} for it in config_items()]
    else:
        for it in probe_items():
            body = text_of(it)
            for s in (1, 2):
                calls.append({"id": f"{it['id']}.dl.s{s}", "agent": AGENT["low"], "prompt": body + ASK_P})
                calls.append({"id": f"{it['id']}.dh.s{s}", "agent": AGENT["high"], "prompt": body + ASK_P})
                calls.append({"id": f"{it['id']}.oh.s{s}", "agent": AGENT["high"], "prompt": body + ASK_O})
    path = OUT / f"{a.which}_calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    fixed = {"ask_probability": ASK_P, "ask_odds": ASK_O, "echo": ECHO, "chance": ren.CHANCE,
             "definitions": {k: (e27.e25.REPO / ".claude" / "agents" / f"{v}.md").read_text(encoding="utf-8") for k, v in AGENT.items()}}
    record = {"experiment": "EXP-0083", "which": a.which, "calls": len(calls), "probe_draw": PROBE_DRAW,
              "environment": env.VERSION, "renderer": ren.VERSION,
              "sha256_fixed_texts": hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / f"{a.which}_prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    e23.emit(argparse.Namespace(run=RUN[a.which], items=str(path)))
    print(f"[prepare] {len(calls)} calls; fixed texts {record['sha256_fixed_texts'][:16]}; calls {record['sha256_calls'][:16]}")


def run(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN[a.which])
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def one(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = e27.one(d, c)
        if "error" in msg and LIMIT.search(msg):
            stop.set()
        return msg

    done = errors = 0
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for i, msg in enumerate(ex.map(one, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


def cli_usage(d: Path, call_id: str) -> dict:
    j = json.loads((d / "cli" / f"{call_id}.json").read_text(encoding="utf-8"))
    u = j.get("usage") or {}
    return {"input": u.get("input_tokens") or 0, "cache_write": u.get("cache_creation_input_tokens") or 0,
            "cache_read": u.get("cache_read_input_tokens") or 0, "output": u.get("output_tokens") or 0,
            "cost_usd": j.get("total_cost_usd"), "seconds": (j.get("duration_ms") or 0) / 1000,
            "models": sorted((j.get("modelUsage") or {}).keys()), "turns": j.get("num_turns")}


def mean_usage(rows: list[dict]) -> dict:
    keys = ("input", "cache_write", "cache_read", "output", "seconds")
    out = {k: round(float(np.mean([r[k] for r in rows])), 1) for k in keys}
    costs = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
    out["cost_usd"] = round(float(np.mean(costs)), 5) if costs else None
    out["models"] = sorted({m for r in rows for m in r["models"]})
    return out


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN[a.which])
    e23.ingest(argparse.Namespace(run=RUN[a.which]))
    recs = {r["id"]: r for r in e23.records(d)}          # a retry has its own id; the first reply is kept as it came
    out: dict = {"experiment": "EXP-0083", "which": a.which, "recorded": len(recs),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values())}
    if a.which == "config":
        for effort in AGENT:
            echo = recs.get(f"config.echo.{effort}")
            print(f"\n=== context and tools, effort {effort} ===\n{echo['reply'] if echo else '(no reply yet)'}")
        rows = {}
        for effort in AGENT:
            got = [(it, recs.get(f"config.{it['id']}.{effort}")) for it in config_items()]
            got = [(it, r) for it, r in got if r]
            rows[effort] = {"answered": len(got), "usage": mean_usage([cli_usage(d, r["id"]) for _, r in got]) if got else None,
                            "answers": [{"family": it["family"], "statements": it["terms"]["n_statements"], "posterior": round(it["posterior"], 4),
                                         "reply": sc.parse_probability(r["reply"]), "output_tokens": cli_usage(d, r["id"])["output"]} for it, r in got]}
        out["by_effort"] = rows
        print("\n" + json.dumps(out, indent=1))
    else:
        items = probe_items()
        arms = {"dl": sc.parse_probability, "dh": sc.parse_probability, "oh": parse_odds}
        table: dict = {}
        mean_p: dict = {}
        for arm, parser in arms.items():
            p = np.full((len(items), 2), np.nan)
            use = []
            for i, it in enumerate(items):
                for s in (1, 2):
                    r = recs.get(f"{it['id']}.{arm}.s{s}")
                    if r is None:
                        continue
                    v = parser(r["reply"])
                    p[i, s - 1] = sc.UNPARSED if v is None else v
                    table.setdefault(arm, {}).setdefault("unparsed", 0)
                    table[arm]["unparsed"] += v is None
                    use.append(cli_usage(d, r["id"]))
            have = ~np.isnan(p).any(1)
            q = np.array([it["posterior"] for it in items])
            row = table.setdefault(arm, {})
            row.update(items_with_two_samples=int(have.sum()), usage=mean_usage(use) if use else None)
            if have.sum() >= 8:
                kept = [it for it, h in zip(items, have) if h]
                pp, qq = p[have], q[have]
                err = np.abs(sc.logodds_error(pp, qq[:, None]))
                row.update(mean_abs_logodds_error=round(float(err.mean()), 4), p95_abs_logodds_error=round(float(np.quantile(err, 0.95)), 4),
                           parts={k: round(v, 5) for k, v in sc.parts(pp, qq).items()},
                           sample_gap_logodds=round(float(np.abs(sc.logit(pp[:, 0]) - sc.logit(pp[:, 1])).mean()), 4),
                           identical_samples=round(float((pp[:, 0] == pp[:, 1]).mean()), 3),
                           response_function={k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in sc.response_function(pp.mean(1), kept, boot=1000).items()},
                           by_family={})
                for f in env.FAMILIES:
                    m = np.array([it["family"] == f for it in kept])
                    if m.sum():
                        row["by_family"][f] = {"n": int(m.sum()), "mean_abs_logodds_error": round(float(err[m].mean()), 4),
                                               "p95": round(float(np.quantile(err[m], 0.95)), 4),
                                               "excess_brier": round(float(sc.excess_brier(pp[m], qq[m][:, None]).mean()), 5),
                                               "at_ceiling": sc.at_ceiling(pp[m], qq[m][:, None])}
                mean_p[arm] = (have, sc.logit(p.mean(1)))
        if "dh" in mean_p and "oh" in mean_p:
            both = mean_p["dh"][0] & mean_p["oh"][0]
            if both.sum() >= 8:
                gap = mean_p["oh"][1][both] - mean_p["dh"][1][both]
                ci = sc.paired_interval(gap, np.arange(both.sum()))
                noise = table["dh"]["sample_gap_logodds"]
                table["elicitation"] = {"items": int(both.sum()), "mean_abs_gap_logodds": round(float(np.abs(gap).mean()), 4),
                                        "sample_gap_logodds_probability": noise, "signed_gap": {k: round(v, 4) for k, v in ci.items()},
                                        "a_factor_of_experiment_01": bool(np.abs(gap).mean() > noise or ci["low"] > 0 or ci["high"] < 0)}
        out["arms"] = table
        print(json.dumps(out, indent=1))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{a.which}_score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / (a.which + '_score.json')}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("prepare", prepare), ("run", run), ("score", score)):
        s = sub.add_parser(name)
        s.add_argument("--which", required=True, choices=tuple(RUN))
        s.set_defaults(fn=fn)
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
