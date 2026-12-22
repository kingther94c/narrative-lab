"""S1's report: copy the aggregate results into reports/, write the input manifests, check the README.

Sub-study S1 (compressing small models for an earnings exam) is reported in
``reports/2026-12_s1-compression/README.md`` under AGENTS.md rule 13 and ``reports/README.md``.
This script is the bridge between the experiments' outputs on the drive and that folder.

  build   copy each experiment's aggregate file (``scores.json`` and the like) to ``results/``,
          dropping the few keys that list item ids or answer counts; write ``results/sources.json``
          with the SHA-256 of every source file; write ``manifests/``: the models with their
          revisions, and the test items of each test draw by item id, company CIK, EDGAR accession
          and the SHA-256 of the excerpt the item shows (no question, excerpt or gold)
  check   every number the README's tables quote, against ``results/`` (exits non-zero on a miss)

Test items are read by the program only; it prints counts and hashes, never item text.

    conda run --no-capture-output -n py313 python research/experiments/s1_report.py build
    conda run --no-capture-output -n py313 python research/experiments/s1_report.py check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import exp0007_s1b_headroom as S  # noqa: E402  (frozen; drive path and the model revisions)

S1 = S.DRIVE / "narrative_lab" / "s1"
DEST = REPO / "reports" / "2026-12_s1-compression"

# (experiment, source file under s1/, results file name)
SOURCES = [
    ("EXP-0011", "exp0011/scores.json", "exp0011_headroom.json"),
    ("EXP-0014", "exp0014/scores.json", "exp0014_distillation.json"),
    ("EXP-0016", "exp0016/scores.json", "exp0016_calculator.json"),
    ("EXP-0017", "exp0017/scores.json", "exp0017_calculator_distillation.json"),
    ("EXP-0018", "exp0018/scores.json", "exp0018_calculator_inline.json"),
    ("EXP-0050", "exp0050/scores.json", "exp0050_r_headroom.json"),
    ("EXP-0059", "exp0059/scores.json", "exp0059_main.json"),
    ("EXP-0072", "exp0072/readout.json", "exp0072_readout.json"),
    ("EXP-0073", "exp0073/scores.json", "exp0073_room.json"),
    ("EXP-0074", "exp0074/d1.json", "exp0074_d1.json"),
    ("EXP-0074", "exp0074/d2.json", "exp0074_d2.json"),
    ("EXP-0076", "exp0076/scores.json", "exp0076_heading_fix.json"),
    ("EXP-0077", "exp0077/scores.json", "exp0077_f3_maj8.json"),
]
# keys left out of results/: development item ids (EXP-0050) and answer counts per label next to
# the gold's (EXP-0072); neither is needed for a table, and the second carries gold shares
DROP = {("exp0050/scores.json", ("validity", "R1.7", "ids_all_wrong")),
        ("exp0072/readout.json", ("answers given, templates with at most six gold values",))}

# test draws: (name, draw file, items file)
DRAWS = [
    ("test_B_exp0014", "exp0014/test_draw.jsonl", "exam_v0_2/items_test.jsonl"),
    ("test_B_exp0016", "exp0016/test_draw.jsonl", "exam_v0_2/items_test.jsonl"),
    ("test_R_exp0059", "exp0059/test_draw.jsonl", "exam_r_v1/items_test.jsonl"),
]
STUDENT = ("qwen3.5-0.8b",)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def clean(x):
    if isinstance(x, float) and math.isnan(x):
        return None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def drop(d: dict, path: tuple) -> None:
    for k in path[:-1]:
        d = d[k]
    del d[path[-1]]


def build(_: argparse.Namespace) -> None:
    (DEST / "results").mkdir(parents=True, exist_ok=True)
    (DEST / "manifests").mkdir(parents=True, exist_ok=True)
    sources = {}
    for exp, src, name in SOURCES:
        raw = (S1 / src).read_bytes()
        d = json.loads(raw)
        for s, path in DROP:
            if s == src:
                drop(d, path)
        (DEST / "results" / name).write_text(json.dumps(clean(d), indent=1) + "\n", encoding="utf-8")
        sources[name] = {"experiment": exp, "source": f"narrative_lab/s1/{src}", "source_sha256": sha(raw)}
    (DEST / "results" / "sources.json").write_text(json.dumps(sources, indent=1) + "\n", encoding="utf-8")

    models = {k: {"repository": v[0].removeprefix("models--").replace("--", "/"), "revision": v[1]}
              for k, v in S.MODELS.items() if k in ("qwen3.5-0.8b", "qwen3.5-2b", "qwen3.5-4b", "qwen3.5-9b")}
    models["qwen3.5-0.8b"]["role"] = "student, trained in full precision (bf16)"
    models["qwen3.5-4b"]["role"] = "teacher, 4-bit MLX"
    models["qwen3.5-2b"]["role"] = "size reference, 4-bit MLX"
    models["qwen3.5-9b"]["role"] = "headroom ladder only (EXP-0011)"
    (DEST / "manifests" / "models.json").write_text(json.dumps(models, indent=1) + "\n", encoding="utf-8")

    counts = {}
    for name, draw, items in DRAWS:
        ids = [json.loads(l)["id"] for l in (S1 / draw).read_text(encoding="utf-8").splitlines() if l.strip()]
        want, rows = set(ids), {}
        with open(S1 / items, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["id"] in want:
                    rows[r["id"]] = (r["id"], r["cik"], r["accession"], sha(r["excerpt"].encode("utf-8")))
        assert len(rows) == len(want), (name, len(rows), len(want))
        with open(DEST / "manifests" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["item_id", "cik", "accession", "excerpt_sha256"])
            for i in sorted(want):
                w.writerow(rows[i])
        counts[name] = {"items": len(rows), "companies": len({r[1] for r in rows.values()}),
                        "releases": len({r[2] for r in rows.values()}),
                        "ids_sha256": sha("\n".join(sorted(want)).encode())}
    (DEST / "manifests" / "test_draws.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"results": len(sources), "draws": counts}, indent=1))


# every number in the README's tables: (results file, key path, value)
def _p(s: str) -> tuple:
    return tuple(s.split(" > "))


CHECKS = [
    # Table 1, EXP-0011 gates
    ("exp0011_headroom.json", "gates > qwen3.5-9b -> qwen3.5-4b > B1 > gap", 2.5),
    ("exp0011_headroom.json", "gates > qwen3.5-9b -> qwen3.5-4b > B2 > gap", -1.7),
    ("exp0011_headroom.json", "gates > qwen3.5-4b -> qwen3.5-0.8b > B1 > gap", 33.6),
    ("exp0011_headroom.json", "gates > qwen3.5-4b -> qwen3.5-0.8b > B2 > gap", 34.6),
    ("exp0011_headroom.json", "gates > qwen3.5-9b -> qwen3.5-0.8b > B1 > gap", 36.1),
    ("exp0011_headroom.json", "gates > qwen3.5-9b -> qwen3.5-0.8b > B2 > gap", 32.9),
    # Table 2, EXP-0014
    *[("exp0014_distillation.json", f"accuracy > {a} > {s}", v) for a, vals in {
        "D0-0.8b": (60.3, 59.5, 61.5), "D0-4b": (92.7, 92.9, 92.5), "D1": (58.9, 87.5, 19.4),
        "D2": (68.1, 86.4, 42.7), "D3": (74.6, 93.8, 48.1)}.items() for s, v in zip(("all", "B1", "B2"), vals)],
    ("exp0014_distillation.json", "H1 > value", 6.52),
    ("exp0014_distillation.json", "H2 > value", -18.15),
    # Table 3, EXP-0016 / 0017 / 0018 (two-seed means are checked from the seeds below)
    *[("exp0018_calculator_inline.json", f"accuracy > {a} > {s}", v) for a, vals in {
        "4B": (91.3, 91.9, 90.7), "4C": (89.4, 90.6, 87.9), "4I": (90.7, 90.6, 90.8)}.items()
        for s, v in zip(("all", "B1", "B2"), vals)],
    ("exp0016_calculator.json", "HC1 > value", 33.44),
    ("exp0016_calculator.json", "HC2 > value", -2.63),
    ("exp0016_calculator.json", "HC3 > value", 17.1),
    ("exp0017_calculator_distillation.json", "HD1 > value", 1.37),
    ("exp0017_calculator_distillation.json", "HD2 > value", 1.74),
    ("exp0017_calculator_distillation.json", "HD3 > value", -1.97),
    ("exp0018_calculator_inline.json", "HE1 > value", 2.96),
    ("exp0018_calculator_inline.json", "HE2 > value", 0.15),
    ("exp0018_calculator_inline.json", "reanalysis > K2-4I B2 > value", -8.63),
    ("exp0018_calculator_inline.json", "reanalysis > EXP-0017 HD3 with 4I: K2-4I all > value", -3.3),
    # Table 4, section R
    *[("exp0059_main.json", f"test > scores > {a} > R", v) for a, v in {
        "P0": 51.8, "P2B": 63.4, "T": 82.6, "F1": 30.3, "F2-2k": 59.8, "F2-8k": 72.5}.items()],
    ("exp0076_heading_fix.json", "test > scores > H > R", 78.1),
    ("exp0077_f3_maj8.json", "test > scores > F3-r1 > R", 42.7),
    ("exp0077_f3_maj8.json", "test > scores > maj@8 H > R", 83.3),
    *[("exp0059_main.json", f"test > scores > {a} > generated_tokens_mean", v) for a, v in {
        "P0": 366.5, "P2B": 358.2, "T": 362.8, "F1": 252.8, "F2-2k": 106.6, "F2-8k": 104.0}.items()],
    ("exp0076_heading_fix.json", "test > scores > H > generated_tokens_mean", 171.6),
    ("exp0077_f3_maj8.json", "test > scores > F3-r1 > generated_tokens_mean", 350.7),
    ("exp0077_f3_maj8.json", "test > maj@8 generated tokens per item", 1460.2),
    ("exp0059_main.json", "twins > P0 > flip_rate", 49.3),
    ("exp0059_main.json", "twins > F2-8k > flip_rate", 37.6),
    ("exp0076_heading_fix.json", "test > twins > H > flip_rate", 82.5),
    ("exp0077_f3_maj8.json", "test > twins > F3-r1 > flip_rate", 37.6),
    ("exp0059_main.json", "twins > P0 > hold_stability", 67.9),
    ("exp0059_main.json", "twins > F2-8k > hold_stability", 92.3),
    ("exp0076_heading_fix.json", "test > twins > H > hold_stability", 90.0),
    ("exp0077_f3_maj8.json", "test > twins > F3-r1 > hold_stability", 81.6),
    *[("exp0059_main.json", f"retention > {a} > B_test", v) for a, v in {"P0": 60.3, "F1": 79.2, "F2-2k": 75.0, "F2-8k": 82.4}.items()],
    ("exp0076_heading_fix.json", "retention > H > B_test", 81.6),
    ("exp0077_f3_maj8.json", "test > retention > F3-r1 > B_test", 59.8),
    # Table 5, section R contrasts
    ("exp0059_main.json", "hypotheses > HF1 > F2-8k - F1, in-family", 42.3),
    ("exp0059_main.json", "hypotheses > HF2 > F2-8k - P0, held-out", 15.0),
    ("exp0059_main.json", "hypotheses > HF3 > F2-8k - P2B, all templates", 9.1),
    ("exp0076_heading_fix.json", "hypotheses > HH1 > H - F2-8k, flip rate", 44.9),
    ("exp0076_heading_fix.json", "hypotheses > HH3 > H - F2-8k, R", 5.6),
    ("exp0076_heading_fix.json", "descriptive > HF2 for H > H - P0, held-out", 14.9),
    ("exp0077_f3_maj8.json", "hypotheses > HF4a > F3-r1 - H, R", -35.4),
    ("exp0077_f3_maj8.json", "hypotheses > HF4b > F3-r1 - H, B test", -21.8),
    ("exp0077_f3_maj8.json", "hypotheses > HM > maj@8 - greedy, H, R", 5.2),
    ("exp0077_f3_maj8.json", "test > maj@8 vs T > R", 0.7),
    ("exp0059_main.json", "descriptive > F2-8k - F2-2k > R", 12.7),
    ("exp0059_main.json", "descriptive > T - F2-8k > R", 10.2),
    # Table 6, section A
    *[("exp0059_main.json", f"retention > {a} > section_A > {s}", v) for a, vals in {
        "P0": (38.0, 36.0, 27.0), "F2-8k": (29.0, 21.0, 30.0)}.items() for s, v in zip(("finqa", "cfa-easy", "financeiq"), vals)],
    *[("exp0076_heading_fix.json", f"retention > H > section_A > {s}", v) for s, v in zip(("finqa", "cfa-easy", "financeiq"), (23.0, 31.0, 24.0))],
]
# two-seed means quoted in Table 3: (results file, arm, section, value)
MEANS = [
    ("exp0016_calculator.json", "D3", "all", 71.6), ("exp0016_calculator.json", "D3", "B1", 92.8), ("exp0016_calculator.json", "D3", "B2", 45.6),
    ("exp0016_calculator.json", "C", "all", 86.7), ("exp0016_calculator.json", "C", "B1", 93.0), ("exp0016_calculator.json", "C", "B2", 79.1),
    ("exp0017_calculator_distillation.json", "K2", "all", 87.4), ("exp0017_calculator_distillation.json", "K2", "B1", 91.7),
    ("exp0017_calculator_distillation.json", "K2", "B2", 82.2),
]
# intervals quoted in the README: (results file, key path, [lo, hi])
INTERVALS = [
    ("exp0014_distillation.json", "H1 > ci97_5", [5.04, 8.02]),
    ("exp0014_distillation.json", "H2 > ci97_5", [-20.02, -16.27]),
    ("exp0016_calculator.json", "HC1 > ci97_5", [30.78, 36.23]),
    ("exp0016_calculator.json", "HC2 > ci97_5", [-4.4, -0.91]),
    ("exp0016_calculator.json", "HC3 > ci97_5", [15.52, 18.72]),
    ("exp0017_calculator_distillation.json", "HD1 > ci97_5", [-0.71, 3.49]),
    ("exp0017_calculator_distillation.json", "HD2 > ci97_5", [-0.37, 3.86]),
    ("exp0017_calculator_distillation.json", "HD3 > ci97_5", [-3.66, -0.22]),
    ("exp0018_calculator_inline.json", "HE1 > ci97_5", [1.9, 4.07]),
    ("exp0018_calculator_inline.json", "HE2 > ci97_5", [-0.23, 0.58]),
    ("exp0018_calculator_inline.json", "reanalysis > K2-4I B2 > ci97_5", [-11.14, -6.16]),
    ("exp0059_main.json", "hypotheses > HF1 > ci95", [39.6, 45.0]),
    ("exp0059_main.json", "hypotheses > HF2 > ci95", [8.4, 21.7]),
    ("exp0059_main.json", "hypotheses > HF3 > ci95", [6.5, 11.6]),
    ("exp0076_heading_fix.json", "hypotheses > HH1 > ci95", [40.1, 49.6]),
    ("exp0076_heading_fix.json", "hypotheses > HH3 > ci95", [3.1, 8.2]),
    ("exp0076_heading_fix.json", "descriptive > HF2 for H > ci95", [8.3, 21.3]),
    ("exp0077_f3_maj8.json", "hypotheses > HF4a > ci95", [-38.2, -32.6]),
    ("exp0077_f3_maj8.json", "hypotheses > HF4b > ci95", [-23.7, -19.9]),
    ("exp0077_f3_maj8.json", "hypotheses > HM > ci95", [3.0, 7.3]),
    ("exp0077_f3_maj8.json", "test > maj@8 vs T > ci95", [-1.6, 2.9]),
    ("exp0059_main.json", "descriptive > F2-8k - F2-2k > ci95", [10.2, 15.2]),
    ("exp0059_main.json", "descriptive > T - F2-8k > ci95", [7.7, 12.5]),
    *[("exp0059_main.json", f"test > scores > {a} > R_ci", v) for a, v in {
        "P0": [49.5, 54.2], "P2B": [61.4, 65.4], "T": [81.2, 84.0], "F1": [28.4, 32.2], "F2-2k": [57.9, 61.7], "F2-8k": [70.6, 74.4]}.items()],
    ("exp0076_heading_fix.json", "test > scores > H > R_ci", [76.1, 80.1]),
    ("exp0077_f3_maj8.json", "test > scores > F3-r1 > R_ci", [40.6, 44.8]),
    ("exp0077_f3_maj8.json", "test > scores > maj@8 H > R_ci", [81.4, 85.1]),
]


def get(name: str, path: str):
    d = json.loads((DEST / "results" / name).read_text(encoding="utf-8"))
    for k in _p(path):
        d = d[k]
    return d


def check(_: argparse.Namespace) -> None:
    bad = []
    for name, path, v in CHECKS:
        got = get(name, path)
        if round(got, 2) != round(v, 2):
            bad.append((name, path, v, got))
    for name, arm, sec, v in MEANS:
        acc = get(name, "accuracy")
        got = (acc[f"{arm}-s1"][sec] + acc[f"{arm}-s2"][sec]) / 2  # the registry rounds x.x5 either way
        if abs(got - v) > 0.051:
            bad.append((name, f"mean {arm} {sec}", v, got))
    for name, path, v in INTERVALS:
        got = get(name, path)
        if [round(x, 2) for x in got] != [round(x, 2) for x in v]:
            bad.append((name, path, v, got))
    readme = (DEST / "README.md").read_text(encoding="utf-8") if (DEST / "README.md").exists() else ""
    for name, path, v in CHECKS:
        s = f"{v:.1f}" if abs(v - round(v, 1)) < 1e-9 else f"{v:.2f}"
        s = s.replace("-", "−")
        if readme and s.lstrip("−") not in readme.replace("−", ""):
            bad.append(("README", path, v, "not quoted"))
    print(json.dumps({"checked": len(CHECKS) + len(MEANS) + len(INTERVALS), "mismatches": bad}, indent=1, ensure_ascii=False))
    if bad:
        sys.exit(1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build").set_defaults(fn=build)
    sub.add_parser("check").set_defaults(fn=check)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
