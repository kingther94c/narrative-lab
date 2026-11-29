"""EXP-0062: hand-checked years for Alpha Vantage replies, and EXP-0045's call texts on them (S2-a)

Registry: research/registry/experiment_registry.md, Reserved, EXP-0062 (2026-11-29). A full transcript
that passes the name and quarter tests and fails only the year test is read by hand; if its text
names the quarter and year, it is listed in s2/exp0062/year_hand_checked.json with the sentence
quoted, and counts as usable. Runs EXP-0061's check first.

    conda run --no-capture-output -n nlab python research/experiments/exp0062_s2a_hand_checked_years.py check
    conda run --no-capture-output -n nlab python research/experiments/exp0062_s2a_hand_checked_years.py calls
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0040_s2a_av_transcripts as e40  # noqa: E402
import exp0045_s2a_call_texts as e45  # noqa: E402
import exp0061_s2a_year_test_v2 as e61  # noqa: E402

OUT = e40.DRIVE / "s2" / "exp0062"
LIST = OUT / "year_hand_checked.json"
CHECKED = e40.OUT / "checked_v6.jsonl"


def check(_: argparse.Namespace) -> None:
    e40.need_drive()
    e61.check(argparse.Namespace())
    hand = json.loads(LIST.read_text(encoding="utf-8"))
    rows, applied, refused = [], [], []
    for line in open(e61.CHECKED, encoding="utf-8"):
        x = json.loads(line)
        k = f"{x['symbol']} {x['av_quarter']}"
        if k in hand and not x["year_ok"]:
            if x["full"] and x["name_seen"] and x["quarter_ok"]:  # only the year test may be overridden
                x["year_ok"], x["year_by_hand"] = True, hand[k]["evidence"]
                x["usable"] = True
                applied.append(k)
            else:
                refused.append(k)
        rows.append(x)
    CHECKED.write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
    rep = {"rows": len(rows), "usable": sum(x["usable"] for x in rows), "applied": applied, "refused": refused,
           "full_not_usable": [(x["symbol"], x["av_quarter"], x["name_seen"], x["quarter_ok"], x["year_ok"]) for x in rows if x["full"] and not x["usable"]]}
    (OUT / "check_summary.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(json.dumps(rep, indent=2))


def calls(_: argparse.Namespace) -> None:
    e45.CHECKED = CHECKED  # EXP-0045's build, reading this check
    e45.build(argparse.Namespace())
    e45.check(argparse.Namespace())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=check)
    sub.add_parser("calls").set_defaults(fn=calls)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
