"""EXP-0001, the ranges checked by a model that is not on the roster (fourth amendment, owner, 2026-12-09).

The owner asked that Claude Fable 5.2 check the parsed ranges in his place. Fable is not on EXP-0001's
roster and its knowledge ends in June 2026, before the sampled releases. One headless call a company on
EXP-0027's isolated transport, no tools: the whole release, the parser's candidates, and the registered
definition of the target. Code then decides from the reply:

* a candidate the model picks enters as it is;
* a range the model gives itself enters only if its period is eligible, 0 < low < high <= 1.5 x low, the
  quote it copied stands in the release, and the range lies within 0.6 to 1.7 times the year-ago figure
  where there is one;
* anything else (no range, a reply unreadable twice, a failed test) drops the company, with the reason counted.

There is no threshold: the counts are reported and the sample is what comes out.

  check     reading and deciding, on constructed replies
  dev       30 training-company releases of past seasons, printed for a hand comparison
  run       the 319 test companies; only from code on origin; resumable; prints progress only
  ingest    the decisions: ranges_confirmed.jsonl for exp0001_forecast.py, counts to the screen

Test companies' releases and the replies about them are read by programs only and are never printed.

    conda run --no-capture-output -n nlab python research/experiments/exp0001_range_check.py dev
    conda run --no-capture-output -n nlab python research/experiments/exp0001_range_check.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0001_range_check.py ingest
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp0001_ranges as R  # noqa: E402  (frozen; parser, pool)

P, e3, e20 = R.P, R.e3, R.e20
OUT = R.OUT / "range_check"
MODEL, EFFORT, WORKERS, TIMEOUT = "claude-fable-5-2", "medium", 3, 600
POOL_SHA = "231a9c7b81ffea7744f9bc1435677996d289b0fd3a5e58fa6187533135a9e307"
KEEP = ("cik", "name", "side", "size_band", "accession", "filed", "reported_end", "target_end", "text_sha256")
AGENT = "range-checker"
DEFINITION = json.dumps({AGENT: {
    "description": "Checks one revenue range that a program extracted from an earnings release.",
    "prompt": "You check one extraction from a company's earnings release. Answer only from the text in the message. "
              "You have no tools and no internet access. Follow the output format the message asks for exactly.",
    "model": MODEL}})

TASK = """The text above is a company's earnings release, filed on {filed}. It reports the quarter that ended about {reported}. The next quarter ends about {target}; {closes}

Find the company's own guidance range, in dollars, for its total revenue as it will be reported (GAAP revenue or net sales of the whole company), for:
(1) the next quarter; or, only if the release gives no such range for the next quarter,
(2) {year_rule}

Rules:
- It must have a low and a high end in dollars ("a to b", "between a and b", "a plus or minus b"). A single figure, "at least", a growth rate alone, or a range for something else does not count.
- It must be the newest range in this release, not an earlier one quoted beside it.
- It does not count if it is for part of the company (a segment, a product, a region), or for adjusted, non-GAAP, organic, pro forma or constant-currency revenue, or for any other period.

A program proposed these candidates; number 0 is its choice:
{candidates}

Give a short reason, then end with one line of JSON, one of these three:
{{"verdict": "candidate", "n": <the number of the right candidate>}}
{{"verdict": "other", "period": "quarter" or "year", "low": <millions of dollars>, "high": <millions of dollars>, "quote": "<the sentence or table line that gives it, copied exactly from the release>"}}
{{"verdict": "none"}}
Use "other" only when the right range is not among the candidates, and "none" when the release has no range that counts."""


def sha(b: bytes | str) -> str:
    return hashlib.sha256(b.encode("utf-8") if isinstance(b, str) else b).hexdigest()


def jl(path: Path) -> list[dict]:
    return [json.loads(x) for x in open(path, encoding="utf-8")] if path.exists() else []


def day(s: str) -> str:
    d = dt.date.fromisoformat(s)
    return f"{d:%B} {d.day}, {d.year}"


def money(v: float) -> str:
    return f"${v / 1e6:,.3f}".rstrip("0").rstrip(".") + " million"


def listed(r: dict) -> list[int]:
    """Candidates in the order shown: the parser's choice first."""
    return [r["default"]] + [k for k in range(len(r["candidates"])) if k != r["default"]]


def message(r: dict, text: str) -> str:
    name = {"quarter": "next quarter", "year": "fiscal year"}
    cands = "\n".join(f"{n}. {name[c['kind']]}: {money(c['lo'])} to {money(c['hi'])}, from the line: {c['line'][:400]}"
                      for n, c in ((n, r["candidates"][k]) for n, k in enumerate(listed(r))))
    closes = "it is the last quarter of the company's fiscal year." if r["closes"] else "it is not the last quarter of the company's fiscal year."
    year_rule = "the fiscal year that ends with the next quarter." if r["closes"] else "nothing: a range for the fiscal year does not count here."
    return text.rstrip() + "\n\n" + TASK.format(filed=day(r["filed"]), reported=day(r["reported_end"]), target=day(r["target_end"]),
                                              closes=closes, year_rule=year_rule, candidates=cands)


def read(reply: str) -> dict | None:
    for m in reversed(list(re.finditer(r"\{[^{}]*\}", reply))):
        try:
            j = json.loads(m[0])
        except ValueError:
            continue
        if isinstance(j, dict) and j.get("verdict") in ("candidate", "other", "none"):
            return j
    return None


def norm(s: str) -> str:
    s = re.sub("[‘’]", "'", re.sub("[“”]", '"', re.sub("[‐-―−]", "-", s.replace(" ", " "))))
    return " ".join(s.split()).lower()


def decide(r: dict, text: str, j: dict | None) -> dict:
    drop = lambda why: {"action": "drop", "why": why}  # noqa: E731
    if j is None:
        return drop("unreadable")
    if j["verdict"] == "none":
        return drop("no range")
    if j["verdict"] == "candidate":
        n, order = j.get("n"), listed(r)
        if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n < len(order):
            return drop("bad candidate number")
        c = r["candidates"][order[n]]
        return {"action": "right" if n == 0 else "other", "kind": c["kind"], "lo": c["lo"], "hi": c["hi"]}
    try:
        kind, lo, hi, quote = j["period"], float(j["low"]) * 1e6, float(j["high"]) * 1e6, str(j["quote"])
    except (KeyError, TypeError, ValueError):
        return drop("bad fields")
    if kind not in ("quarter", "year") or (kind == "year" and not r["closes"]):
        return drop("period not eligible")
    if not 0 < lo < hi <= 1.5 * lo:
        return drop("bad numbers")
    if len(norm(quote)) < 8 or norm(quote) not in norm(text):
        return drop("quote not in the release")
    b = r["bases"].get(kind)
    if b and not (R.SANE[0] <= lo / b and hi / b <= R.SANE[1]):
        return drop("far from the year-ago figure")
    return {"action": "typed", "kind": kind, "lo": lo, "hi": hi}


def ask(r: dict, text: str, n: int) -> dict | str:
    import exp0027_s2a_cli_dispatch_v2 as e27
    e27.CWD.mkdir(parents=True, exist_ok=True)
    msg = message(r, text)
    cmd = [str(e27.e25.CLAUDE), "-p", "--agents", DEFINITION, "--agent", AGENT, *e27.FLAGS, "--effort", EFFORT]
    try:
        p = subprocess.run(cmd, input=msg, capture_output=True, text=True, timeout=TIMEOUT, cwd=e27.CWD, env=e27.ENV)
        j = json.loads(p.stdout)
    except Exception as err:  # stays unanswered, asked again by the next run
        return type(err).__name__
    if j.get("is_error") or not isinstance(j.get("result"), str):
        return f"error: {str(j.get('result'))[:100]}"
    served = sorted(j.get("modelUsage") or {})
    if not any(m.startswith(MODEL) for m in served):
        return f"served by {served}"
    u = j.get("usage") or {}
    return {"cik": r["cik"], "ask": n, "model": MODEL, "served": served, "effort": EFFORT, "input_sha256": sha(msg), "reply": j["result"],
            "tokens": sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")),
            "turns": j.get("num_turns"), "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "raw": j}


def collect(rows: list[dict], texts: dict[str, str], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    for n in (1, 2):
        got = collections.defaultdict(dict)
        for x in jl(path):
            got[x["cik"]][x["ask"]] = x
        todo = [r for r in rows if n not in got[r["cik"]] and (n == 1 or (1 in got[r["cik"]] and read(got[r["cik"]][1]["reply"]) is None))]
        bad = 0
        with cf.ThreadPoolExecutor(WORKERS) as ex:
            for k, x in enumerate(ex.map(lambda r: ask(r, texts[r["cik"]], n), todo), 1):
                if isinstance(x, str):
                    bad += 1
                    print("unanswered:", x, flush=True)
                    if bad >= 10:
                        ex.shutdown(cancel_futures=True)
                        sys.exit("ten unanswered calls; run again later")
                else:
                    with open(path, "a", encoding="utf-8") as fh:
                        fh.write(json.dumps(x, ensure_ascii=False) + "\n")
                if k % 20 == 0 or k == len(todo):
                    print(time.strftime("%H:%M:%S"), f"ask {n}:", k, "of", len(todo), flush=True)


def decisions(rows: list[dict], texts: dict[str, str], path: Path) -> dict[str, dict]:
    got = collections.defaultdict(dict)
    for x in jl(path):
        got[x["cik"]][x["ask"]] = x
    out = {}
    for r in rows:
        a = got[r["cik"]]
        if 1 not in a or (read(a[1]["reply"]) is None and 2 not in a):
            sys.exit("a company without its replies; run again")
        j = read(a[1]["reply"]) or read(a[2]["reply"])
        out[r["cik"]] = decide(r, texts[r["cik"]], j) | {"verdict": j["verdict"] if j else None}
    return out


# ------------------------------------------------------------------ training companies, past seasons


def dev_rows() -> tuple[list[dict], dict[str, str]]:
    """The first 30 of the 40 defaults that were read by hand on 2026-12-08 (``exp0001_ranges.py show --seed 20261208``)."""
    hist = [r for r in jl(R.OUT / "history_v2.jsonl") if r.get("kind") and r["filed"][5:7] in ("10", "11")]
    by = {k: sorted(v, key=lambda r: r["end"]) for k, v in e20.load_series().items()}
    rows, texts = [], {}
    for h in random.Random(20261208).sample(hist, 40)[:30]:
        ser = by[h["cik"]]
        k = P.locate(ser, h["filed"])
        end = ser[k]["end"]
        closes = P.closes_year(ser[:k + 1], end)
        b = R.bases(ser[:k + 1], end, closes)
        text = (P.TRAIN_TEXTS / f"{h['cik']}_{h['accession']}.txt").read_text(encoding="utf-8")
        c = R.candidates(text, b, int(R.next_end(end)[:4]))
        key = f"{h['cik']}_{h['accession']}"
        rows.append({"cik": key, "filed": h["filed"], "reported_end": end, "target_end": R.next_end(end), "closes": bool(closes), "bases": b,
                     "candidates": c, "default": c.index(R.default(c))})
        texts[key] = text
    return rows, texts


def dev(_: argparse.Namespace) -> None:
    rows, texts = dev_rows()
    path = OUT / "dev" / "replies.jsonl"
    collect(rows, texts, path)
    dec, reply = decisions(rows, texts, path), {x["cik"]: x for x in jl(path)}
    print(json.dumps({"companies": len(rows), "decisions": dict(collections.Counter(d["action"] for d in dec.values())),
                      "tokens a call": round(sum(x["tokens"] for x in jl(path)) / len(jl(path)))}))
    for n, r in enumerate(rows, 1):
        d, c = dec[r["cik"]], r["candidates"][r["default"]]
        print(f"{n:2d} {r['filed']} default {c['kind']} [{c['lo'] / 1e6:,.1f}, {c['hi'] / 1e6:,.1f}] of {len(r['candidates'])} -> {d['action']}",
              d.get("why") or (f"{d['kind']} [{d['lo'] / 1e6:,.1f}, {d['hi'] / 1e6:,.1f}]" if d["action"] != "right" else ""))
        if d["action"] != "right":
            print("     default line:", c["line"][:300])
            print("     reply:", reply[r["cik"]]["reply"][-700:].replace("\n", " / "))


# ------------------------------------------------------------------ the test companies


def on_origin() -> None:
    files = [str(Path(__file__).resolve()), str(HERE / "exp0001_ranges.py")]
    subprocess.run(["git", "fetch", "-q", "origin"], cwd=HERE, check=True)
    if subprocess.run(["git", "ls-files", "--error-unmatch", *files], cwd=HERE, capture_output=True).returncode or \
            subprocess.run(["git", "diff", "--quiet", "origin/main", "--", *files], cwd=HERE).returncode:
        sys.exit("the test companies wait until this script is on origin/main")


def test_side() -> tuple[list[dict], dict[str, str]]:
    raw = (R.OUT / "pool_v2.jsonl").read_bytes()
    if sha(raw) != POOL_SHA:
        sys.exit("the pool is not the registered one")
    rows, texts = [r for r in map(json.loads, raw.decode("utf-8").splitlines()) if r["side"] == "test"], {}
    for r in rows:
        b = (e3.TEXTS / f"{r['cik']}_{r['accession']}.txt").read_bytes()
        if sha(b) != r["text_sha256"]:
            sys.exit(f"release of CIK {r['cik']} changed since the pool was made")
        texts[r["cik"]] = b.decode("utf-8")
        r["closes"] = bool(r["closes"])
    return rows, texts


def run(_: argparse.Namespace) -> None:
    on_origin()
    rows, texts = test_side()
    collect(rows, texts, OUT / "main" / "replies.jsonl")


def ingest(_: argparse.Namespace) -> None:
    on_origin()
    rows, texts = test_side()
    path = OUT / "main" / "replies.jsonl"
    dec = decisions(rows, texts, path)
    out = [{k: r[k] for k in KEEP} | {k: dec[r["cik"]][k] for k in ("kind", "lo", "hi", "action")} for r in rows if dec[r["cik"]]["action"] != "drop"]
    (R.OUT / "ranges_confirmed.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out), encoding="utf-8")
    ids = "\n".join(sorted(f"{r['cik']}:{r['accession']}" for r in out))
    was = {r["cik"]: r["candidates"][r["default"]]["kind"] for r in rows}
    rep = {"companies": len(rows), "calls": len(jl(path)), "tokens": sum(x["tokens"] for x in jl(path)),
           "verdicts": dict(collections.Counter(str(d["verdict"]) for d in dec.values())),
           "decisions": dict(collections.Counter(d["action"] for d in dec.values())),
           "dropped, by reason": dict(collections.Counter(d["why"] for d in dec.values() if d["action"] == "drop")),
           "period changed": sum(r["kind"] != was[r["cik"]] for r in out),
           "confirmed": len(out), "by period": dict(collections.Counter(r["kind"] for r in out)),
           "by size": dict(collections.Counter(r["size_band"] for r in out)),
           "replies_sha256": sha(path.read_bytes()), "confirmed_ranges_sha256": sha((R.OUT / "ranges_confirmed.jsonl").read_bytes()),
           "ids_sha256": sha(ids)}
    (OUT / "main" / "summary.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def check(_: argparse.Namespace) -> None:
    text = "Outlook\n\nRevenue of $104 to $108 million for the fourth quarter\n\nFull year revenue of $410 to $420 million\n\nNet sales between $101–$109 million"
    c = [{"kind": "year", "lo": 410e6, "hi": 420e6, "line": "Full year revenue of $410 to $420 million"},
         {"kind": "quarter", "lo": 104e6, "hi": 108e6, "line": "Revenue of $104 to $108 million for the fourth quarter"}]
    r = {"cik": "1", "filed": "2026-11-01", "reported_end": "2026-09-30", "target_end": "2026-12-30", "closes": True,
         "bases": {"quarter": 100e6, "year": 400e6}, "candidates": c, "default": 1}
    m = message(r, text)
    assert "0. next quarter: $104 million to $108 million" in m and "1. fiscal year: $410 million to $420 million" in m and "filed on November 1, 2026" in m
    assert "(2) the fiscal year that ends with the next quarter." in m and "does not count here" in message({**r, "closes": False}, text)
    go = lambda s, row=r: decide(row, text, read(s))  # noqa: E731
    assert go('ok {"verdict": "candidate", "n": 0}') == {"action": "right", "kind": "quarter", "lo": 104e6, "hi": 108e6}
    assert go('{"verdict": "none"} no: {"verdict": "candidate", "n": 1}') == {"action": "other", "kind": "year", "lo": 410e6, "hi": 420e6}
    assert go('{"verdict": "candidate", "n": 2}')["why"] == "bad candidate number" and go('{"verdict": "candidate", "n": true}')["action"] == "drop"
    assert go('{"verdict": "none"}')["why"] == "no range" and go("no JSON here")["why"] == "unreadable" and go('{"verdict": "maybe"}')["why"] == "unreadable"
    typed = '{"verdict": "other", "period": "quarter", "low": 101, "high": 109, "quote": "Net sales between $101-$109 million"}'
    assert go(typed) == {"action": "typed", "kind": "quarter", "lo": 101e6, "hi": 109e6}
    assert go(typed.replace("Net sales between", "Sales of"))["why"] == "quote not in the release"
    assert go(typed.replace("101,", "10.1,"))["why"] == "bad numbers" and go(typed.replace("101,", "150,").replace("109,", "180,"))["why"] == "far from the year-ago figure"
    assert go(typed.replace('"quarter"', '"year"'))["why"] == "far from the year-ago figure"
    assert go(typed.replace('"quarter"', '"year"'), {**r, "closes": False})["why"] == "period not eligible"
    assert go(typed.replace('"low": 101, ', ""))["why"] == "bad fields"
    print(json.dumps({"checks": "pass"}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    for name, fn in (("check", check), ("dev", dev), ("run", run), ("ingest", ingest)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = ap.parse_args()
    if not P.ROOT.is_dir():
        sys.exit("external drive not mounted")
    a.fn(a)


if __name__ == "__main__":
    main()
