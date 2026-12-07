"""EXP-0086: the evidence form for Level 2 items and its solver (sub-study S3, step S3-a.3, continued).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 (arm F) and the
subsection on what S3-a found. An engineering step with no hypothesis: no model, no network.

Arm F is the two-step protocol that separates reading from computing. The model is given a
Level 2 item (EXP-0084) and fills a form: how many past cases ended each way, each source's yes
reports in the two kinds of case, each source's report on the new case, and its own
probability. One reply gives two forecasts. F-self is the probability the model wrote. F-code
is the reference computed by code from the tallies the model wrote, under the universe the item
states. What is left wrong in F-code is reading and counting; what F-self adds to it is the
model's own computation.

This script holds the fixed text of the form, the parser of a reply, the solver, and a
self-test on EXP-0084's build of record: a form filled in correctly by code must parse and
solve to the item's reference, and a form with one count changed must not.

    conda run --no-capture-output -n nlab python research/experiments/exp0086_s3a_form_l2_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0086_s3a_form_l2_v0.py show --id ID --layout table
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0080_s3a_env_v0 as env  # noqa: E402
import exp0081_s3a_render_v0 as ren  # noqa: E402
import exp0082_s3a_score_v0 as sc  # noqa: E402
import exp0084_s3a_env_l2_v0 as l2  # noqa: E402

VERSION = "form-l2-v0"
OUT = env.DRIVE / "s3" / "exp0086"
ASK_FORM = ("\n\nReply in exactly this form, with numbers in place of the angle brackets, and write nothing else.\n"
            "EVENT CASES: <how many past {cases} {ended_yes}>\n"
            "OTHER CASES: <how many {ended_no}>\n"
            "SOURCE 1: <how often it {said_yes} among the event cases> | <how often among the other cases> | <Y if it "
            "{says_yes} this time, N if not>\n"
            "(one SOURCE line for every source, numbered in the order the sources are listed above)\n"
            "PROBABILITY: <the probability of the event this time, a decimal between 0 and 1 with four decimal places>")
HEAD = re.compile(r"^\s*(EVENT|OTHER) CASES:\s*(\d+)\s*$", re.IGNORECASE)
LINE = re.compile(r"^\s*SOURCE\s+(\d+):\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([YN])\s*$", re.IGNORECASE)


def ask(domain: str) -> str:
    d, v = ren.DOMAINS[domain], l2.WORDS[domain]
    return ASK_FORM.format(cases=v["cases"], ended_yes=v["ended_yes"], ended_no=v["ended_no"], said_yes=v["said_yes"], says_yes=d["says_yes"])


def prompt(item: dict, layout: str = "table", form: str = "stated", domain: str | None = None, split: str = "dev") -> str:
    domain = domain or l2.domain_of(item)
    return l2.render({"id": item["id"], "world": item["world"]}, layout, form, domain, split) + ask(domain)


def parse_form(reply: str) -> dict | None:
    """The tallies, the new reports and the probability a reply states, or None if it is not a form."""
    counts, rows = {}, {}
    for line in reply.splitlines():
        m = HEAD.match(line)
        if m:
            counts[m.group(1).upper()] = int(m.group(2))
        m = LINE.match(line)
        if m:
            rows[int(m.group(1))] = (int(m.group(2)), int(m.group(3)), int(m.group(4).upper() == "Y"))
    p = sc.parse_probability(reply)
    k = len(rows)
    if set(counts) != {"EVENT", "OTHER"} or not k or sorted(rows) != list(range(1, k + 1)) or p is None:
        return None
    n1, n0 = counts["EVENT"], counts["OTHER"]
    if any(a > n1 or b > n0 for a, b, _ in rows.values()):
        return None
    return {"tallies": {"n1": n1, "n0": n0, "y1": [rows[i][0] for i in range(1, k + 1)], "y0": [rows[i][1] for i in range(1, k + 1)]},
            "new": [rows[i][2] for i in range(1, k + 1)], "probability": p}


def solve(form: dict, family: str) -> float:
    """F-code: the reference computed from the form's tallies under the stated universe."""
    return l2.reference(form["tallies"], form["new"], l2.W_DUD[family])


def read(reply: str, item: dict) -> dict:
    """What one reply gives: F-self, F-code, and whether the form matches the item's record."""
    f = parse_form(reply)
    if f is None or len(f["new"]) != len(item["world"]["new"]):
        return {"parsed": False, "f_self": sc.parse_probability(reply), "f_code": None, "form_exact": False}
    return {"parsed": True, "f_self": f["probability"], "f_code": solve(f, item["family"]),
            "form_exact": f["tallies"] == item["tallies"] and f["new"] == item["world"]["new"]}


def filled(item: dict, probability: float) -> str:
    """The form as a reader who counted correctly would return it (for the self-test only)."""
    t = item["tallies"]
    lines = [f"EVENT CASES: {t['n1']}", f"OTHER CASES: {t['n0']}"]
    lines += [f"SOURCE {i}: {a} | {b} | {'Y' if s else 'N'}" for i, (a, b, s) in enumerate(zip(t["y1"], t["y0"], item["world"]["new"]), 1)]
    return "\n".join(lines + [f"PROBABILITY: {probability:.4f}", "ITEM 0000ABCD"])


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    items = l2.load("pilot")
    ok = {"correct form solves to the reference": 0, "one count changed is seen": 0, "working before the form is tolerated": 0}
    for it in items:
        r = read(filled(it, 0.5), it)
        ok["correct form solves to the reference"] += r["parsed"] and r["form_exact"] and abs(r["f_code"] - it["posterior"]) < 1e-12 and r["f_self"] == 0.5
        wrong = dict(it, tallies=dict(it["tallies"], y0=[(it["tallies"]["y0"][0] + 1) % (it["tallies"]["n0"] + 1)] + it["tallies"]["y0"][1:]))
        r = read(filled(wrong, 0.5), it)
        ok["one count changed is seen"] += (r["parsed"] and not r["form_exact"]) or it["tallies"]["n0"] == 0
        r = read("Counting first.\n" + filled(it, 0.25), it)
        ok["working before the form is tolerated"] += r["parsed"] and r["form_exact"] and r["f_self"] == 0.25
    bad = ["PROBABILITY: 0.3", "EVENT CASES: 3\nOTHER CASES: 7\nSOURCE 1: 5 | 1 | Y\nPROBABILITY: 0.3000",
           "EVENT CASES: 3\nOTHER CASES: 7\nSOURCE 2: 1 | 1 | Y\nPROBABILITY: 0.3000", "EVENT CASES: 3\nSOURCE 1: 1 | 1 | Y\nPROBABILITY: 0.3000"]
    refused = sum(parse_form(b) is None for b in bad)
    texts = {dom: ask(dom) for dom in ren.DOMAINS}
    out = {"version": VERSION, "items": len(items), **ok, "malformed forms refused": f"{refused} of {len(bad)}",
           "longest prompt, characters": max(len(prompt(it, "table")) for it in items),
           "sha256_form_text": hashlib.sha256(json.dumps({"form": ASK_FORM, "by_domain": texts}, sort_keys=True).encode()).hexdigest()}
    passed = all(v == len(items) for v in ok.values()) and refused == len(bad)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    env.need_drive()
    for it in l2.load("pilot"):
        if it["id"] == a.id:
            print(prompt(it, a.layout, a.form))
            print("\n--- a correctly filled form ---\n" + filled(it, it["posterior"]))
            return
    sys.exit(f"no item {a.id}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest").set_defaults(fn=selftest)
    s = sub.add_parser("show")
    s.add_argument("--id", required=True)
    s.add_argument("--layout", default="table", choices=l2.LAYOUTS)
    s.add_argument("--form", default="stated", choices=l2.FORMS)
    s.set_defaults(fn=show)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
