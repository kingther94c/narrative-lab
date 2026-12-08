"""EXP-0123: how coarse must the code facts be before the numbers stop naming the company? S2 blinding wave 3, M5

Registry: research/registry/experiment_registry.md, Reserved, EXP-0123 (2026-12-07). The figures of EXP-0036's
code facts that EXP-0020's series holds (revenue growth of the quarter and of the four before; operating
margin of the quarter, of its year-ago quarter, of the quarter three back and of that one's year-ago quarter), rounded
to a step, against every company-quarter of the series. EXP-0022's distance (mean absolute difference in points over
the figures both sides have, a company counts by its best quarter). Two attackers: one compares with exact
figures (EXP-0022's), one rounds the library to the same step; the better one counts. Ties share their
ranks. No model.

    conda run --no-capture-output -n nlab python research/experiments/exp0123_s2_coarse_numbers.py run
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0123"
STEPS = (0.1, 0.5, 1.0, 2.0, 5.0)
TOP = (1, 10, 25)
FIELDS = {"growth and margins": list(range(9)), "growth alone": list(range(5))}


def vectors(rows: list[dict]) -> tuple[list[str], np.ndarray]:
    """One line of nine figures, in points, per quarter of a company."""
    by = {}
    for r in rows:
        by[int(r["end"][:4]) * 4 + (int(r["end"][5:7]) - 1) // 3] = r
    pct = lambda a, b: 100 * a / b if a is not None and b and b > 0 else np.nan  # noqa: E731

    def om(r, ya):
        return np.nan if r is None else pct(r.get("operating_income_prior"), r.get("rev_prior")) if ya else pct(r.get("operating_income"), r.get("rev"))
    ends, out = [], []
    for q, r in by.items():
        g = [by.get(q - k, {}).get("g") for k in range(5)]
        out.append([np.nan if x is None else 100 * x for x in g] + [om(r, False), om(r, True), om(by.get(q - 3), False), om(by.get(q - 3), True)])
        ends.append(r["end"])
    return ends, np.array(out, dtype=float)


def chance_in_top(d: np.ndarray, t: int, k: int) -> float:
    """Probability that company t is among the k nearest when ties are broken at random."""
    if not np.isfinite(d[t]):
        return 0.0
    closer, same = int((d < d[t] - 1e-9).sum()), int((np.abs(d - d[t]) <= 1e-9).sum())
    return float(min(1.0, max(0.0, (k - closer) / same)))


def run(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    series = e22.load_series()
    ciks, cid, ends, xs = sorted(series), [], [], []
    for i, c in enumerate(ciks):
        e, x = vectors(series[c])
        cid += [i] * len(e)
        ends += e
        xs.append(x)
    X, cid = np.vstack(xs), np.array(cid)
    quarter = np.array([int(e[:4]) * 4 + (int(e[5:7]) - 1) // 3 for e in ends])
    eps = [k for k in e26.load(e26.OUT / "key.jsonl") if k["group"] == "old"]
    rows, skipped = [], []
    for ep in eps:
        i = ciks.index(ep["cik"]) if ep["cik"] in series else None
        me = None if i is None else next((j for j in np.where(cid == i)[0] if ends[j] == ep["quarter_end"]), None)
        if me is None or np.isnan(X[me][0]):
            skipped.append(ep["ticker"])
            continue
        for fields, cols in FIELDS.items():
            full = X[me][cols]
            have = ~np.isnan(full)
            for step in STEPS:
                q = np.round(full[have] / step) * step
                res = {}
                for dated in (False, True):
                    use = np.ones(len(cid), bool) if not dated else quarter == quarter[me]
                    for lib in ("exact", "rounded"):
                        L = X[use][:, cols][:, have]
                        diff = np.abs((np.round(L / step) * step if lib == "rounded" else L) - q)
                        ok = ~np.isnan(diff)
                        n = ok.sum(1)
                        dist = np.where(n >= max(3, (have.sum() + 1) // 2), np.where(ok, diff, 0).sum(1) / np.maximum(n, 1), np.inf)
                        d = np.full(len(ciks), np.inf)
                        np.minimum.at(d, cid[use], dist)
                        for k in TOP:
                            res[(dated, k)] = max(res.get((dated, k), 0.0), chance_in_top(d, i, k))
                a, b = full[0], full[4]
                lost = None if np.isnan(b) or a == b else bool(round(a / step) == round(b / step))
                rows.append({"episode": ep["episode"], "ticker": ep["ticker"], "fields": fields, "figures": int(have.sum()), "step": step, "sign_lost": lost,
                             **{f"top{k}{'_dated' if dt else ''}": v for (dt, k), v in res.items()}})
    table = []
    for fields in FIELDS:
        for step in STEPS:
            rs = [r for r in rows if r["fields"] == fields and r["step"] == step]
            s = [r["sign_lost"] for r in rs if r["sign_lost"] is not None]
            table.append({"fields": fields, "step": step, "n": len(rs), **{f"top{k}{x}": round(float(np.mean([r[f"top{k}{x}"] for r in rs])), 3) for x in ("", "_dated") for k in TOP}, "sign_lost": round(float(np.mean(s)), 3), "n_sign": len(s)})
    out = {"companies": len(ciks), "company_quarters": len(cid), "episodes": len({r["episode"] for r in rows}), "skipped": skipped, "table": table}
    for fields in FIELDS:
        ts = [t for t in table if t["fields"] == fields]
        out[fields] = {"coarsest_step_with_sign_lost_under_5pct": max((t["step"] for t in ts if t["sign_lost"] < 0.05), default=None),
                       "finest_step_out_of_top10_in_90pct": min((t["step"] for t in ts if t["top10"] <= 0.10), default=None),
                       "the_same_with_the_quarter_known": min((t["step"] for t in ts if t["top10_dated"] <= 0.10), default=None)}
    (OUT / "result.json").write_text(json.dumps({**out, "rows": rows}, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "table"}, indent=1))
    for t in table:
        print(t)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run").set_defaults(fn=run)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
