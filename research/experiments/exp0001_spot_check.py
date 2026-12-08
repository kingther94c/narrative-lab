"""EXP-0001, the owner's spot check of the parsed ranges (third amendment, owner, 2026-12-08, "a").

The owner checks 60 of the 319 test companies instead of all. They are the first 60 of the test side in
the order ``exp0001_ranges.py`` fixed (a salted hash of the CIK, on origin since db07a84), so nobody chose
them. A default range that the owner replaces or drops counts as wrong. With at most 3 wrong, the 60 enter
as the owner decided and the other 259 with the parser's default; with more, nothing is written and the
owner decides how to go on.

  sheet    the owner's page with the 60 companies (on the drive, never in git); --demo: constructed rows
  ingest   the owner's export: the rule above, then ranges_confirmed.jsonl for exp0001_forecast.py
  check    the rule, on made-up decisions in a temporary folder

    conda run --no-capture-output -n nlab python research/experiments/exp0001_spot_check.py sheet
    conda run --no-capture-output -n nlab python research/experiments/exp0001_spot_check.py ingest --file <export>
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp0001_ranges as R  # noqa: E402  (frozen; parser, pool, page rows)

N, MOST_WRONG = 60, 3
POOL_SHA = "231a9c7b81ffea7744f9bc1435677996d289b0fd3a5e58fa6187533135a9e307"
KEEP = ("cik", "name", "side", "size_band", "accession", "filed", "reported_end", "target_end", "text_sha256")


def test_side() -> list[dict]:
    raw = (R.OUT / "pool_v2.jsonl").read_bytes()
    if hashlib.sha256(raw).hexdigest() != POOL_SHA:
        sys.exit("the pool is not the registered one")
    return [r for r in map(json.loads, raw.decode("utf-8").splitlines()) if r["side"] == "test"]


def sheet(a: argparse.Namespace) -> None:
    rows, sha, out = (R.demo_rows(), "demo", R.OUT / "range_sheet_demo.html") if a.demo else (test_side()[:N], POOL_SHA, R.OUT / "range_sheet_60.html")
    data = [{**{k: r[k] for k in ("cik", "name", "side", "filed", "target_end", "bases", "default")},
             "url": f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['accession'].replace('-', '')}/{r['accession']}-index.htm",
             "candidates": [{k: c[k] for k in ("kind", "lo", "hi", "doubt", "match", "line", "context")} for c in r["candidates"]]} for r in rows]
    blob = json.dumps({"pool_sha256": sha, "rows": data}, ensure_ascii=False).replace("<", "\\u003c")
    out.write_text((HERE / "exp0001_range_sheet.html").read_text(encoding="utf-8").replace("__DATA__", blob), encoding="utf-8")
    print(json.dumps({"companies": len(rows), "bytes": out.stat().st_size, "file": str(out)}))


def on_origin() -> None:
    """The rule is applied only once it is public (rule 4)."""
    subprocess.run(["git", "fetch", "-q", "origin"], cwd=HERE, check=True)
    if subprocess.run(["git", "cat-file", "-e", "origin/main:research/experiments/exp0001_spot_check.py"], cwd=HERE, capture_output=True).returncode or \
            subprocess.run(["git", "diff", "--quiet", "origin/main", "--", __file__], cwd=HERE).returncode:
        sys.exit("the spot check's rule is not on origin/main yet")


def ingest(a: argparse.Namespace) -> None:
    on_origin()
    got, rows, out, n = json.loads(Path(a.file).read_text(encoding="utf-8")), test_side(), [], collections.Counter()
    if got["pool_sha256"] != POOL_SHA:
        sys.exit("the decisions were made on another pool")
    missing = sum(r["cik"] not in got["decisions"] for r in rows[:N])
    if missing:
        sys.exit(f"{missing} of the {N} companies without a decision")
    for k, r in enumerate(rows):
        c = r["candidates"][r["default"]]
        d = got["decisions"][r["cik"]] if k < N else {"action": "parser", "kind": c["kind"], "lo": c["lo"], "hi": c["hi"]}
        n[d["action"]] += 1
        if d["action"] == "drop":
            continue
        if d["action"] not in ("right", "other", "typed", "parser") or d["kind"] not in ("quarter", "year") or not 0 < d["lo"] < d["hi"]:
            sys.exit(f"bad decision for CIK {r['cik']}")
        out.append({k2: r[k2] for k2 in KEEP} | {k2: d[k2] for k2 in ("kind", "lo", "hi", "action")})
    wrong = n["other"] + n["typed"] + n["drop"]
    ids = "\n".join(sorted(f"{r['cik']}:{r['accession']}" for r in out))
    rep = {"checked": N, "wrong": wrong, "most allowed": MOST_WRONG, "decisions": dict(n), "passed": wrong <= MOST_WRONG}
    if rep["passed"]:
        (R.OUT / "ranges_confirmed.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out), encoding="utf-8")
        rep |= {"companies": len(out), "by period": dict(collections.Counter(r["kind"] for r in out)), "ids_sha256": hashlib.sha256(ids.encode()).hexdigest()}
    (R.OUT / "spot_check.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def check(_: argparse.Namespace) -> None:
    global on_origin
    on_origin = lambda: None  # noqa: E731  (made-up decisions only, in a temporary folder)
    rows, raw = test_side(), (R.OUT / "pool_v2.jsonl").read_bytes()
    with tempfile.TemporaryDirectory() as t:
        R.OUT = Path(t)
        (R.OUT / "pool_v2.jsonl").write_bytes(raw)
        conf = R.OUT / "ranges_confirmed.jsonl"

        def go(wrong: int, n: int = N) -> str:
            conf.unlink(missing_ok=True)
            dec = {}
            for k, r in enumerate(rows[:n]):
                c = r["candidates"][r["default"]]
                dec[r["cik"]] = {"action": "drop"} if k < wrong - 1 else {"action": "typed" if k < wrong else "right", "kind": c["kind"], "lo": c["lo"], "hi": c["hi"]}
            f = R.OUT / "export.json"
            f.write_text(json.dumps({"pool_sha256": POOL_SHA, "decisions": dec}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    ingest(argparse.Namespace(file=f))
                except SystemExit as err:
                    return str(err)
            return f"{len(conf.read_text(encoding='utf-8').splitlines())} companies" if conf.exists() else "stopped"

        got = [go(0), go(3), go(4), go(0, N - 1)]
    assert got == [f"{len(rows)} companies", f"{len(rows) - 2} companies", "stopped", f"1 of the {N} companies without a decision"], got
    print(json.dumps({"checks": "pass", "test companies": len(rows)}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(required=True)
    s = sub.add_parser("sheet")
    s.add_argument("--demo", action="store_true")
    s.set_defaults(fn=sheet)
    s = sub.add_parser("ingest")
    s.add_argument("--file", required=True)
    s.set_defaults(fn=ingest)
    sub.add_parser("check").set_defaults(fn=check)
    a = ap.parse_args()
    if not R.P.ROOT.is_dir():
        sys.exit("external drive not mounted")
    a.fn(a)


if __name__ == "__main__":
    main()
