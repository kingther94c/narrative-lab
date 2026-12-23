"""S2's report: copy the aggregate results into reports/, write the input manifests, check the README.

Sub-study S2 (replaying history to a commercial-model PM without look-ahead) is reported in
``reports/2026-12_s2-replay/README.md`` under AGENTS.md rule 13 and ``reports/README.md``.
This script is the bridge between the experiments' outputs on the drive and that folder.

  build   copy each experiment's aggregate file (``score.json`` and the like) to ``results/``,
          leaving out per-episode rows (any key named ``rows`` and any list longer than 20 items);
          write ``results/sources.json`` with the SHA-256 of every source file and
          ``results/exp0048_sealed.json`` (counts of the sealed prospective forecasts); write
          ``manifests/``: the episodes of the main panels by company CIK, EDGAR accession and the
          SHA-256 of the release text as stored on the drive (no text, no label), and the model
          calls of every S2 dispatch run by agent, model and date
  values  print every number the README quotes, as stored, for writing the README
  check   every number the README quotes, against ``results/`` (exits non-zero on a miss)

Release texts are read by the program only, to hash them; it prints counts and hashes.

    conda run --no-capture-output -n nlab python research/experiments/s2_report.py build
    conda run --no-capture-output -n nlab python research/experiments/s2_report.py check
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402  (frozen; drive path and dispatch root)

S2 = e23.DRIVE / "s2"
DEST = REPO / "reports" / "2026-12_s2-replay"

# (experiment, source file under s2/, results file name)
SOURCES = [
    ("EXP-0024", "exp0024/score_exp0024_opus.json", "exp0024_recall_probe.json"),
    ("EXP-0026", "exp0026/score.json", "exp0026_blinded_views.json"),
    ("EXP-0028", "exp0028/score.json", "exp0028_attacker.json"),
    ("EXP-0030", "exp0030/score.json", "exp0030_clue_removal.json"),
    ("EXP-0031", "exp0031/score.json", "exp0031_template_v1.json"),
    ("EXP-0032", "exp0032/score.json", "exp0032_template_v2.json"),
    ("EXP-0034", "exp0034/result.json", "exp0034_code_baseline.json"),
    ("EXP-0036", "exp0036/score.json", "exp0036_skill_v1.json"),
    ("EXP-0047", "exp0047/score.json", "exp0047_call_text.json"),
    ("EXP-0127", "exp0127/score.json", "exp0127_recall_given_name.json"),
    ("EXP-0128", "exp0128/score.json", "exp0128_told_not_to_remember.json"),
    ("EXP-0129", "exp0129/score.json", "exp0129_altered_figures.json"),
    ("EXP-0130", "exp0130/score.json", "exp0130_hidden_time.json"),
    ("EXP-0131", "exp0131/score.json", "exp0131_rerun.json"),
    ("EXP-0132", "exp0132/score.json", "exp0132_closed_book.json"),
    ("EXP-0135", "exp0135/score.json", "exp0135_brief_ladder.json"),
    ("EXP-0136", "exp0136/score.json", "exp0136_rules_by_code.json"),
    ("EXP-0137", "exp0137/score.json", "exp0137_replay_playbook.json"),
    ("EXP-0138", "exp0138/score.json", "exp0138_matched_yardstick.json"),
    ("EXP-0139", "exp0139/score.json", "exp0139_older_model_probe.json"),
    ("EXP-0140", "exp0140/score.json", "exp0140_older_learner.json"),
]
# episode panels: (manifest name, key file under s2/, the fields kept besides the hash)
PANELS = [
    ("exp0036_episodes", "exp0036/key.jsonl", ("group", "cik", "accession", "filing_date", "quarter_end")),
    ("exp0138_episodes", "exp0138/key.jsonl", ("group", "cik", "accession", "filing_date", "quarter_end")),
    ("exp0140_curriculum", "exp0140/curriculum.jsonl", ("cik", "accession", "filing_date", "quarter_end")),
    ("exp0140_held_out", "exp0140/held_out.jsonl", ("cik", "accession", "filing_date", "quarter_end")),
    ("exp0048_sealed", "exp0048/key.jsonl", ("cik", "accession", "filing_date", "quarter_end")),
]
RUN = re.compile(r"^exp0(0[2-4]\d|1[2-4]\d)")  # S2's numbers: EXP-0020 to 0049 and 0120 to 0149


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def clean(x):
    if isinstance(x, float) and math.isnan(x):
        return None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items() if k != "rows" and not (isinstance(v, list) and len(v) > 20)}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def agent_model(agent: str) -> str:
    t = (REPO / ".claude" / "agents" / f"{agent}.md").read_text(encoding="utf-8")
    return re.search(r"^model:\s*(\S+)", t, re.M).group(1)


def build(_: argparse.Namespace) -> None:
    (DEST / "results").mkdir(parents=True, exist_ok=True)
    (DEST / "manifests").mkdir(parents=True, exist_ok=True)
    sources, flagged = {}, []
    for exp, src, name in SOURCES:
        raw = (S2 / src).read_bytes()
        out = json.dumps(clean(json.loads(raw)), indent=1, ensure_ascii=False) + "\n"
        if re.search(r"\b\d{10}-\d{2}-\d{6}\b|\b000\d{7}\b", out):
            flagged.append(name)  # an accession or a CIK left in an aggregate file
        (DEST / "results" / name).write_text(out, encoding="utf-8")
        sources[name] = {"experiment": exp, "source": f"narrative_lab/s2/{src}", "source_sha256": sha(raw)}
    fc = load(S2 / "exp0048" / "forecasts.jsonl")
    sealed = {"episodes": len(load(S2 / "exp0048" / "key.jsonl")), "forecasts": len(fc),
              "forecasts_by_arm": dict(sorted(collections.Counter(f["arm"] for f in fc).items())),
              "interim_seal_2026_11_24": len(load(S2 / "exp0048" / "forecasts_interim_2026-11-24.jsonl")),
              "forecasts_sha256": sha((S2 / "exp0048" / "forecasts.jsonl").read_bytes())}
    (DEST / "results" / "exp0048_sealed.json").write_text(json.dumps(sealed, indent=1) + "\n", encoding="utf-8")
    sources["exp0048_sealed.json"] = {"experiment": "EXP-0048", "source": "narrative_lab/s2/exp0048/forecasts.jsonl (counted)",
                                      "source_sha256": sealed["forecasts_sha256"]}
    (DEST / "results" / "sources.json").write_text(json.dumps(sources, indent=1) + "\n", encoding="utf-8")

    counts = {}
    for name, src, keep in PANELS:
        rows, missing = [], 0
        for r in load(S2 / src):
            p = e22.text_path(r)
            missing += p is None
            rows.append([r.get(k, "") for k in keep] + [sha(p.read_bytes()) if p else ""])
        with open(DEST / "manifests" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(list(keep) + ["text_sha256"])
            w.writerows(rows)
        acc = sorted(r[keep.index("accession")] for r in rows)
        counts[name] = {"episodes": len(rows), "companies": len({r[keep.index("cik")] for r in rows}),
                        "text_missing": missing, "accessions_sha256": sha("\n".join(acc).encode())}
        if "group" in keep:
            counts[name]["by_group"] = dict(collections.Counter(r[0] for r in rows))
    (DEST / "manifests" / "panels.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")

    calls: dict = {}
    for d in sorted(e23.ROOT.iterdir()):
        if not (d.is_dir() and RUN.match(d.name)):
            continue
        by: dict = {}
        for r in e23.records(d):
            if not r.get("canary_ok"):
                continue
            models = (r.get("usage") or {}).get("models") or [agent_model(r["agent"]) + " (from the agent definition)"]
            k = f"{r['agent']} | {', '.join(models)}"
            x = by.setdefault(k, {"calls": 0, "first": "9999", "last": ""})
            x["calls"] += 1
            day = (r.get("ingested") or "")[:10]
            if day:
                x["first"], x["last"] = min(x["first"], day), max(x["last"], day)
        calls[d.name] = by
    (DEST / "manifests" / "model_calls.json").write_text(json.dumps(calls, indent=1) + "\n", encoding="utf-8")
    total = sum(x["calls"] for by in calls.values() for x in by.values())
    print(json.dumps({"results": len(sources), "flagged_ids_in_results": flagged, "panels": counts,
                      "dispatch_runs": len(calls), "answered_calls": total}, indent=1))


def _p(s: str) -> tuple:
    return tuple(s.split(" > "))


# every number in the README: (results file, key path)
R = {
    "0024": "exp0024_recall_probe.json", "0026": "exp0026_blinded_views.json", "0028": "exp0028_attacker.json",
    "0030": "exp0030_clue_removal.json", "0031": "exp0031_template_v1.json", "0032": "exp0032_template_v2.json",
    "0034": "exp0034_code_baseline.json", "0036": "exp0036_skill_v1.json", "0047": "exp0047_call_text.json",
    "0127": "exp0127_recall_given_name.json", "0128": "exp0128_told_not_to_remember.json", "0129": "exp0129_altered_figures.json",
    "0130": "exp0130_hidden_time.json", "0131": "exp0131_rerun.json", "0132": "exp0132_closed_book.json",
    "0135": "exp0135_brief_ladder.json", "0136": "exp0136_rules_by_code.json", "0137": "exp0137_replay_playbook.json",
    "0138": "exp0138_matched_yardstick.json", "0139": "exp0139_older_model_probe.json", "0140": "exp0140_older_learner.json",
    "0048": "exp0048_sealed.json",
}
LABELS = ("revenue", "gross_margin", "operating_margin", "net_income")
BINS = ("2019-2021", "2022-2023", "2024", "2025H1", "2025H2", "2026H1", "after cutoff")
CHECKS: list[tuple[str, str]] = [
    # Table 1: memory
    *[("0024", f"by_bin > {b} > {k}") for b in BINS for k in ("growth_answer_rate", "median_err", "dir_acc_all")],
    *[("0132", f"{g} > {k}") for g in ("old", "clean") for k in ("gave_a_figure", "within_1_point", "forced_readout > est")],
    *[("0127", f"{lab} > leak > {k}") for lab in LABELS for k in ("old", "clean", "gap")],
    *[("0139", f"{g} > {k}") for g in ("before", "around", "after") for k in ("gave_a_figure", "within_1_point", "forced_readout_revenue > est")],
    # Table 2: recognition
    ("0028", "old > top1 > rate"), ("0028", "clean > top1 > rate"), ("0030", "round_2 > all > top1 > rate"),
    ("0031", "full > c1_attacker > all > top1 > est"), ("0032", "s2 > c1_attacker > all > top1 > est"),
    # Table 3: the revenue leak and blinding
    ("0026", "criterion_1_raw_old_minus_clean > est"), ("0026", "criterion_3_blinded_old_minus_clean > est"), ("0026", "criterion_4_transplant > est"),
    ("0031", "full > c2_leak_old_minus_clean > est"), ("0031", "full > c4_clean_readout_brief_minus_raw_paired > est"),
    ("0032", "s2 > c2_leak_old_minus_clean > est"), ("0032", "s2 > c3_clean_readout_minus_raw_paired > est"),
    ("0036", "revenue > c4_gap_old_minus_clean > A0 > est"), ("0036", "revenue > c4_gap_old_minus_clean > A1 > est"),
    ("0036", "revenue > c4_gap_old_minus_clean > B > est"), ("0036", "revenue > c2_B_minus_A1_clean > est"),
    ("0129", "separate > revenue > open_text_leak > est"), ("0129", "separate > revenue > leak_by_band > true > est"),
    ("0129", "separate > revenue > leak_by_band > large > est"),
    ("0130", "revenue > base > leak > est"), ("0130", "revenue > m4 > leak > est"), ("0130", "revenue > m6 > leak > est"),
    ("0135", "revenue > open > leak > est"), *[("0135", f"revenue > {a} > leak > est") for a in ("b", "bt", "bp", "btp")],
    *[("0135", f"revenue > {a} > clean_readout_minus_open_text > est") for a in ("b", "bt", "bp", "btp")],
    ("0138", "revenue > leak_name > est"), ("0138", "revenue > leak_c > est"), ("0138", "revenue > leak_b > est"),
    ("0138", "revenue > leak_c_minus_b > est"),
    ("0128", "revenue > leak_free > est"), ("0128", "revenue > leak_told > est"), ("0128", "revenue > signal_told_minus_free_clean > est"),
    ("0128", "gross_margin > leak_free > est"), ("0128", "gross_margin > leak_told > est"),
    # Table 4: the earnings-side labels
    *[("0036", f"{lab} > c4_gap_old_minus_clean > A1 > est") for lab in LABELS[1:]],
    *[("0138", f"{lab} > {k} > est") for lab in LABELS[1:] for k in ("leak_name", "leak_c", "leak_b")],
    # Table 5: skill on clean episodes
    ("0034", "all > n"), ("0034", "all > base_rate"), ("0034", "all > r1 > acc"), ("0034", "all > r2 > acc"), ("0034", "all > r3 > acc"),
    *[("0036", f"revenue > c5_clean > {a} > {k} > est") for a in ("A0", "A1", "B", "code") for k in ("accuracy", "readout")],
    *[("0036", f"{lab} > c1_A1_minus_A0_clean > est") for lab in LABELS],
    ("0047", "revenue > c1_A1C_minus_A1_full > est"), ("0047", "revenue > c3_full > A1 > accuracy > est"),
    ("0047", "revenue > c3_full > A1C > accuracy > est"),
    # Table 6: learning from history
    ("0136", "clean > episodes"), ("0136", "clean > brier_rules_minus_baseline > est"),
    ("0136", "clean > accuracy_rules_mean"), ("0136", "clean > accuracy_baseline"),
    *[("0137", f"readout > {a}") for a in ("none", "real", "placebo")],
    *[("0137", f"{c} > est") for c in ("real_minus_none", "real_minus_placebo", "placebo_minus_none")],
    *[("0140", f"{s} > readout > {a}") for s in ("opus_5_5", "opus_4_8_held_out") for a in ("none", "real", "placebo")],
    *[("0140", f"{s} > {c} > est") for s in ("opus_5_5", "opus_4_8_held_out") for c in ("real_minus_none", "real_minus_placebo", "placebo_minus_none")],
    # Table 7: the served model moves
    ("0131", "all_120 > revenue > later_minus_first > clean > est"), ("0131", "all_120 > revenue > later_minus_first > old > est"),
    ("0131", "all_120 > revenue > leak > first > est"), ("0131", "all_120 > revenue > leak > later > est"),
    # pending: EXP-0048
    ("0048", "episodes"), ("0048", "forecasts"), ("0048", "interim_seal_2026_11_24"),
]
# intervals quoted in the README: the est paths above whose ci90 sits beside them
INTERVALS = [(f, p.rsplit(" > ", 1)[0] + " > ci90") for f, p in CHECKS if p.endswith("> est") and f not in ("0132",)] + [
    ("0132", "old > forced_readout > ci90"), ("0132", "clean > forced_readout > ci90")]


def get(f: str, path: str):
    d = json.loads((DEST / "results" / R[f]).read_text(encoding="utf-8"))
    for k in _p(path):
        d = d[k]
    return d


def fmt(v) -> str:
    return ("−" if v < 0 else "") + repr(abs(v)) if isinstance(v, float) else str(v)


def values(_: argparse.Namespace) -> None:
    for f, p in CHECKS:
        v = get(f, p)
        ci = ""
        if p.endswith("> est"):
            try:
                lo, hi = get(f, p.rsplit(" > ", 1)[0] + " > ci90")
                ci = f"  [{fmt(lo)}, {fmt(hi)}]"
            except KeyError:
                pass
        print(f"EXP-{f}  {p} = {fmt(v)}{ci}")


def check(_: argparse.Namespace) -> None:
    readme = (DEST / "README.md").read_text(encoding="utf-8")
    bad = []
    for f, p in CHECKS:
        try:
            v = get(f, p)
        except KeyError:
            bad.append((f, p, "missing in results"))
            continue
        if fmt(v) not in readme:
            bad.append((f, p, fmt(v), "not quoted"))
    for f, p in INTERVALS:
        try:
            lo, hi = get(f, p)
        except KeyError:
            continue  # no interval stored beside this estimate
        if f"[{fmt(lo)}, {fmt(hi)}]" not in readme:
            bad.append((f, p, f"[{fmt(lo)}, {fmt(hi)}]", "not quoted"))
    print(json.dumps({"checked": len(CHECKS) + len(INTERVALS), "mismatches": bad}, indent=1, ensure_ascii=False))
    if bad:
        sys.exit(1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("build", build), ("values", values), ("check", check)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
