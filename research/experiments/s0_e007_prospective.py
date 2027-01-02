"""S0-E007: S0-E006's two main comparisons on releases whose outcomes do not exist yet; answers sealed now, scored about March 2027.

Registry: research/registry/experiment_registry.md, entry S0-E007. The releases are the ones EXP-0048 sealed (October and November 2026).
Cutting, prompts and scoring are S0-E006's, imported and not repeated here.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/s0_e007_prospective.py prepare
    $P/exp0027_s2a_cli_dispatch_v2.py run --run s0e007
    $P/exp0023_s2a_dispatch.py ingest --run s0e007
    $P/s0_e007_prospective.py seal                       # EDGAR check, forecasts on the drive, manifest of hashes for git
    $P/s0_e007_prospective.py score --labels FILE        # once, when the December quarter is filed
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import os
import random
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import s0_e006_numbers_or_words as m  # noqa: E402

OUT, RUN, DEADLINE = e23.DRIVE / "s0" / "e007", "s0e007", "2027-01-10"
S2 = e23.DRIVE / "s2" / "exp0048"
SEALS = Path(__file__).resolve().parents[1] / "registry" / "seals"
ARMS = ("tables", "figures", "full")
STEPS = {"sentences with figures": ("tables", "figures"), "wording without figures": ("figures", "full")}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sample() -> list[dict]:
    """EXP-0048's releases with a sealed A1 forecast, in its order."""
    done = {json.loads(l)["episode"] for l in open(S2 / "forecasts.jsonl", encoding="utf-8")}
    return [k for k in e26.load(S2 / "key.jsonl") if k["episode"] in done]


def prepare(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    zf, rng, per, out = zipfile.ZipFile(e22.BULK), random.Random(m.SEED + 1), collections.defaultdict(list), []
    for k in sample():
        a, info = m.arms(m.cut(e36.release_text(k)), random.Random(f"{m.SEED}-{k['accession']}"))
        if info["table_chars"] < 1000 or info["prose_words"] - info["legal_words"] < 150:
            continue
        name, ticker = e24.company(zf, k["cik"])
        head = m.HEAD.format(name=name, ticker=ticker, end=k["quarter_end"], filed=k["filing_date"])
        per[k["cik"]] += [{"id": f"{x}-{k['n']:03d}", "prompt": m.prompt(head, a[x])} for x in ARMS]
    order = sorted(per)
    rng.shuffle(order)
    for b, c in enumerate(order):
        rng.shuffle(per[c])
        out += [{"id": f"q{b:03d}-{it['id']}", "agent": e26.PM, "prompt": it["prompt"]} for it in per[c]]
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
    reg = (Path(__file__).resolve().parents[1] / "registry" / "experiment_registry.md").read_text(encoding="utf-8")
    entry = reg[reg.index("## S0-E007 "):]
    rec = {"when": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "preregistration": sha(entry[: entry.index("### VERDICT")].encode()), "script": sha(Path(__file__).read_bytes()),
           "s0_e006_script": sha(Path(m.__file__).read_bytes()), "items": sha((OUT / "items.jsonl").read_bytes()), "calls": len(out), "companies": len(order)}
    (OUT / "record.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


def replies() -> dict[str, str]:
    return {r["id"].split(".")[0].split("-", 1)[1]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}


def seal(_: argparse.Namespace) -> None:
    """EXP-0048's rule: a company that has filed an earnings 8-K since the release used is dropped and listed."""
    import exp0048_s2_prospective as e48  # noqa: PLC0415
    if not os.environ.get("EDGAR_IDENTITY"):
        sys.exit("EDGAR_IDENTITY is not set")
    now = dt.datetime.now(dt.timezone.utc)
    if now.date().isoformat() >= DEADLINE:
        sys.exit(f"past the sealing deadline {DEADLINE}")
    ids, got = {json.loads(l)["id"].split("-", 1)[1] for l in open(OUT / "items.jsonl", encoding="utf-8")}, replies()
    if ids - set(got):
        sys.exit(f"{len(ids - set(got))} of {len(ids)} calls unanswered: not sealed")
    dropped, out = [], []
    for k in sample():
        mine = [x for x in ARMS if f"{x}-{k['n']:03d}" in ids]
        if not mine:
            continue
        later = e48.later_earnings_8k(k["cik"], k["filing_date"])
        if later:
            dropped.append({"episode": k["episode"], "later_8k": later})
            continue
        out += [{"id": f"{x}-{k['n']:03d}", "episode": k["episode"], "cik": k["cik"], "release_date": k["filing_date"], "reply_sha256": sha(got[f"{x}-{k['n']:03d}"].encode()), "reply": got[f"{x}-{k['n']:03d}"]} for x in mine]
    f = OUT / "forecasts.jsonl"
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    man = {"experiment": "S0-E007", "sealed_utc": now.isoformat(timespec="seconds"), "forecasts": len(out), "releases": len({r["episode"] for r in out}), "dropped_for_later_release": dropped,
           "forecasts_file_sha256": sha(f.read_bytes()), "items_file_sha256": sha((OUT / "items.jsonl").read_bytes()), "script_sha256": sha(Path(__file__).read_bytes()), "s0_e006_script_sha256": sha(Path(m.__file__).read_bytes()),
           "per_forecast": [{"id": r["id"], "episode": r["episode"], "reply_sha256": r["reply_sha256"]} for r in out]}
    (SEALS / "s0_e007_manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in man.items() if k != "per_forecast"}, indent=1))


def score(a: argparse.Namespace) -> None:
    """--labels: {episode: {revenue, gross_margin, operating_margin, net_income}}, true, false or null, as S2 builds them for EXP-0048."""
    man = json.loads((SEALS / "s0_e007_manifest.json").read_text(encoding="utf-8"))
    assert sha((OUT / "forecasts.jsonl").read_bytes()) == man["forecasts_file_sha256"], "the forecasts file is not the sealed one"
    lab, rows = json.loads(Path(a.labels).read_text(encoding="utf-8")), e26.load(OUT / "forecasts.jsonl")
    seen = {r["episode"] for r in rows}
    eps = [{"i": k["n"], "cik": k["cik"], "labels": {x: lab.get(k["episode"], {}).get(x) for x in e36.LABELS}} for k in sample() if k["episode"] in seen]
    m.episodes = lambda: eps  # S0-E006's scorer, on these episodes
    P = m.table({r["id"]: r["reply"] for r in rows})
    res = {n: m.compare(P, *s, e36.LABELS, m.brier) for n, s in STEPS.items()}
    m.verdicts(res)
    out = {"labels_sha256": sha(Path(a.labels).read_bytes()), "registered": res, "all running text over tables": m.compare(P, "tables", "full", e36.LABELS, m.brier),
           "by_label": {n: {x: m.compare(P, *s, (x,), m.brier) for x in e36.LABELS} for n, s in STEPS.items()}}
    (OUT / "score.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("prepare", prepare), ("seal", seal), ("score", score)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        if name == "score":
            p.add_argument("--labels", required=True)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
