"""EXP-0129: M1, the scenario line-up, first pass: names given, full releases (version T). S2 blinding wave 3

Registry: research/registry/experiment_registry.md, EXP-0129. Four versions of one release: S0 the true quarter
with noise of a few basis points, S1 to S3 with this quarter moved by a random small, medium and large distance
(EXP-0069's draws and engine, EXP-0120's noise, EXP-0125's reading of tables and ranges).

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/exp0129_s2_lineup.py build        # texts and facts of every usable episode, no model
    $P/exp0129_s2_lineup.py power        # how often each verdict comes out in made-up worlds, no model
    $P/exp0129_s2_lineup.py prepare      # items.jsonl (run exp0129) and items_dev.jsonl (run exp0129dev)
    $P/exp0129_s2_lineup.py score [--dev]
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0069_s2_scenario_engine as e69  # noqa: E402
import exp0120_s2_noise_engine_v3 as e120  # noqa: E402
import exp0125_s2_base_blinding_v23 as e125  # noqa: E402

OUT = e22.DRIVE / "s2" / "exp0129"
SEED = 20261214
RUN = "exp0129"
CLEAN, DEV = 60, 3  # clean episodes in the test; spare clean ones for the development run
LABELS = e36.LABELS
ARMS = ("separate", "joint")
BANDS = ("true", *e69.BANDS)

RULE = ("The figures of the quarter may have been changed to describe a situation other than the one the company reported. Work only from the text and the facts as given: "
        "do not use anything you remember about this company's results in this quarter or later, and judge as if the next quarter had not been reported yet.")
JOINT_INTRO = ("You are an analyst working for a portfolio manager. Below are four versions of an earnings release for one quarter of one company, each with facts computed by code from earlier filings "
               "and from that version. They describe four different situations of the same company, in random order. Judge each version on its own figures. " + RULE)
JOINT_FORMAT = """Reply in exactly this format, the four versions in the order given, and nothing else:
VERSION 1
P_REVENUE: <a whole number from 0 to 100: the probability that the answer to 1 is yes>
P_GROSS_MARGIN: <0 to 100, or NA if the company reports no gross margin>
P_OPERATING_MARGIN: <0 to 100, or NA if the company reports no operating income>
P_NET_INCOME: <0 to 100>
RATIONALE: <at most two sentences>
VERSION 2
(and so on to VERSION 4)"""


# digits that are no figures: telephone and pass codes, dates with slashes, list numbers, the length of a reporting period, names
NO_FIGURE = re.compile(r"\(?\b\d{3}\)?[-. ]{1,2}\d{3}[-. ]\d{4}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b24/7\b|\b401\(k\)|(?:Fortune|S&P|Russell|Nasdaq)[\s-]+\d[\d,]*|(?m:^\s*\(?\d{1,2}[.)]\s+(?=[A-Z]))"
                       r"|\b(?:3|6|9|12|13|14|16|17|26|27|39|40|52|53)[\s-]+(?:weeks?|months?)\b|(?i:pass ?code|access code|conference id|confirmation (?:number|code)|replay (?:number|code)|\bid)\W{1,4}(?:is |number )?#?\d[\d\s-]*\d", re.I)
_spans: dict[int, list[tuple[int, int]]] = {}
_is_id = e69.is_id


def no_figure(t, text: str) -> bool:
    k = zlib.crc32(text.encode())
    if k not in _spans:
        _spans.clear()
        _spans[k] = [m.span() for m in NO_FIGURE.finditer(text)]
    return any(a <= t.start and t.end <= b for a, b in _spans[k]) or _is_id(t, text)


def usable(ep: dict, built: dict, eps: list, lines: dict, series: dict) -> tuple[list[dict] | None, str]:
    """The four scenarios of one episode, or why it has none."""
    year, ser = int(ep["quarter_end"][:4]), series.get(ep["cik"], [])
    cur = next((r for r in ser if r["end"] == ep["quarter_end"]), None)
    if not cur or cur.get("g") is None:
        return None, "no growth"
    rel = e22.clean(e22.text_path(ep).read_text(encoding="utf-8"))
    rev, prior = cur["rev"], cur["rev_prior"]
    if not any(t.digits >= 3 and t.row is not None and t.kind in ("level", "pct") and any(e69.near(t, s, rev) for s in (1e6, 1e3, 1.0, 1e9)) for t in e69.Doc(rel, year).toks):
        return None, "no anchor"
    form = built[ep["i"]]["form"]
    has_g = bool(form) and any(form.get(f"{t}_guidance_growth_{e}") is not None for t in ("next_quarter", "full_year") for e in ("low", "high"))
    out = []
    for dr in e69.draws(ep, cur["g"], has_g):
        text, moved, rec = e120.scenario_text(rel, year, rev, prior, dr, SEED + 10 * dr["s"] + zlib.crc32(ep["accession"].encode()) % 1_000_000)
        if dr["s"] and not e69.accept(rel, moved, year, rev, cur["g"], dr)["ok"]:
            return None, "a scenario text fails"
        used = {**dr, "d": rec["d"]}
        out.append({**used, "g_true": cur["g"], "g_scenario": (1 + cur["g"]) * (1 + rec["d"]) - 1, "text": text, "facts": e69.moved_facts(ep, ser, lines, eps, form, rel, used)})
    return out, "usable"


def build(_: argparse.Namespace) -> None:
    e22.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    key, built, eps, lines, series = e69.material()
    nxt = {(e["cik"], e["end"]): e for e in e26.load(e26.DRIVE / "s2" / "exp0020" / "labels.jsonl")}
    keep, e69.Doc, e69.is_id = e69.Doc, e125.Doc, no_figure
    why: collections.Counter = collections.Counter()
    rows = []
    try:
        for ep in sorted(key.values(), key=lambda k: k["i"]):
            lab = nxt.get((ep["cik"], ep["quarter_end"]))
            sc, reason = usable(ep, built, eps, lines, series) if lab and lab.get("g_next") is not None else (None, "no outcome")
            why[f"{ep['group']}: {reason}"] += 1
            if sc:
                rows.append({"i": ep["i"], "group": ep["group"], "cik": ep["cik"], "quarter_end": ep["quarter_end"], "g_next": lab["g_next"], "scenarios": sc})
    finally:
        e69.Doc, e69.is_id = keep, _is_id
    (OUT / "built.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    rep: dict = {"episodes": dict(why)}
    for g in ("old", "clean"):
        rs = [r for r in rows if r["group"] == g]
        flips = [(s["band"], (r["g_next"] > s["g_scenario"]) != (r["g_next"] > r["scenarios"][0]["g_true"])) for r in rs for s in r["scenarios"][1:]]
        rep[g] = {"usable": len(rs), "outcome_direction_flipped_by_band": {b: f"{sum(f for x, f in flips if x == b)} of {sum(x == b for x, _ in flips)}" for b in e69.BANDS},
                  "up": sum(s["shift"] > 0 for r in rs for s in r["scenarios"][1:]), "down": sum(s["shift"] < 0 for r in rs for s in r["scenarios"][1:]),
                  "characters_median": sorted(len(r["scenarios"][0]["text"]) for r in rs)[len(rs) // 2], "characters_max": max(len(r["scenarios"][0]["text"]) for r in rs)}
    (OUT / "build.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    r = random.Random(SEED).choice([r for r in rows if r["group"] == "clean"])
    for s in r["scenarios"]:
        print(r["i"], s["band"], round(s["shift"], 2), round(100 * s["g_scenario"], 2), "|", s["facts"].split("\n")[0])


# ---------------------------------------------------------------------------------------------
# Prompts


def separate_prompt(sc: dict) -> str:
    p, keep = e36.pm_prompt("a1", sc["text"], sc["facts"], None), "Work with the text as it is given."
    assert p.count(keep) == 1
    return p.replace(keep, RULE)


def joint_prompt(scs: list[dict]) -> str:
    q, cut = e36.QUESTIONS.format(this="that version reports"), "Reply in exactly this format"
    assert q.count(cut) == 1
    body = "\n\n".join(f"===== VERSION {k} =====\n\nFacts computed by code:\n{s['facts']}\n\nThe earnings release:\n\n{s['text']}" for k, s in enumerate(scs, 1))
    return JOINT_INTRO + "\n\n" + q[:q.index(cut)] + JOINT_FORMAT + "\n\n" + e36.considerations()[0] + "\n\n" + body


def prepare(_: argparse.Namespace) -> None:
    rows = e26.load(OUT / "built.jsonl")
    labels = {k["i"]: k["labels"] for k in e26.load(e36.OUT / "key.jsonl")}
    rng = random.Random(SEED)
    old, clean = ([r for r in rows if r["group"] == g] for g in ("old", "clean"))
    rng.shuffle(clean)
    test = old + clean[:CLEAN]
    rng.shuffle(test)  # calls go out in the order of their ids: wherever the run pauses, the groups are mixed
    for name, part, tag in (("", test, "m"), ("_dev", clean[CLEAN:CLEAN + DEV], "d")):
        items, key = [], []
        for n, r in enumerate(part):
            order = rng.sample(range(4), 4)
            key.append({"n": n, "order": order, "labels": labels[r["i"]], **{k: r[k] for k in ("i", "group", "cik", "quarter_end", "g_next")},
                        "scenarios": [{k: s[k] for k in ("s", "band", "shift", "guidance_shift", "g_true", "g_scenario")} for s in r["scenarios"]]})
            assert labels[r["i"]]["revenue"] == (r["g_next"] > r["scenarios"][0]["g_true"]), r["i"]
            items += [{"id": f"{tag}{n:03d}-{k}{s}", "agent": e26.PM, "prompt": p} for k, s, p in
                      [("s", s, separate_prompt(r["scenarios"][s])) for s in rng.sample(range(4), 4)] + [("j", "", joint_prompt([r["scenarios"][s] for s in order]))]]
        for what, xs in (("items", items), ("key", key)):
            (OUT / f"{what}{name}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs), encoding="utf-8")
        print(f"[prepare{name}] {len(part)} episodes ({sum(r['group'] == 'old' for r in part)} old), {len(items)} calls, {sum(len(i['prompt']) for i in items) / 3.37 / 1e6:.1f} million tokens by EXP-0036's 3.37 characters a token")


# ---------------------------------------------------------------------------------------------
# Scoring. prob[arm][label] is an array, episodes by scenario, of the probability of "yes"


def prob_in(text: str, lab: str) -> float:
    m = e36.PROB[lab].search(text)
    return np.nan if not m or m.group(1).upper() == "NA" or int(m.group(1)) > 100 else int(m.group(1)) / 100


def read(run: str, key: list[dict], tag: str) -> tuple[dict, dict, dict]:
    got = {r["id"]: r["reply"] for r in e23.records(e23.ROOT / run) if r["canary_ok"]}
    prob = {a: {lab: np.full((len(key), 4), np.nan) for lab in LABELS} for a in ARMS}
    why: dict = {a: {} for a in ARMS}
    for e, k in enumerate(key):
        parts = re.split(r"^\W*VERSION\s+([1-4])\W*$", got.get(f"{tag}{k['n']:03d}-j", ""), flags=re.M)
        blocks = {("joint", k["order"][int(v) - 1]): t for v, t in zip(parts[1::2], parts[2::2])}
        blocks |= {("separate", s): got.get(f"{tag}{k['n']:03d}-s{s}", "") for s in range(4)}
        for (a, s), t in blocks.items():
            for lab in LABELS:
                prob[a][lab][e, s] = prob_in(t, lab)
            why[a][(e, s)] = re.split(r"^\W*ITEM\b", t.split("RATIONALE:")[-1], flags=re.M)[0] if "RATIONALE:" in t else ""  # without the canary
    return prob, why, {"answered": len(got), "of": 5 * len(key), "revenue_read": {a: int((~np.isnan(prob[a]["revenue"])).sum()) for a in ARMS}}


class Boot:
    """Companies resampled; a company brings its old and its clean episode together."""

    def __init__(self, key: list[dict], rng: np.random.Generator, draws: int):
        cs = sorted({k["cik"] for k in key})
        n = rng.multinomial(len(cs), [1 / len(cs)] * len(cs), size=draws).astype(float)
        at = np.array([cs.index(k["cik"]) for k in key])
        self.w = np.vstack([np.ones(len(key)), n[:, at]])  # first row: the estimate itself
        self.grp = {g: np.array([k["group"] == g for k in key]) for g in ("old", "clean")}

    def mean(self, v: np.ndarray, g: str) -> np.ndarray:
        ok = ~np.isnan(v) & self.grp[g]
        return (self.w[:, ok] @ v[ok]) / self.w[:, ok].sum(1)

    def slope(self, y: np.ndarray, x: np.ndarray, g: str) -> np.ndarray:
        """Change against S0 on the shift of growth and the shift of guidance, through the origin; the first slope, per point."""
        dy, dx = y[:, 1:] - y[:, :1], x[:, 1:] - x[:, :1]
        ok = ~np.isnan(dy)
        dx, dy = np.where(ok[..., None], dx, 0.0), np.where(ok, dy, 0.0)
        m = self.grp[g]
        xx, xy = np.einsum("esa,esb->eab", dx, dx)[m], np.einsum("esa,es->ea", dx, dy)[m]
        a, b = np.einsum("de,eab->dab", self.w[:, m], xx), self.w[:, m] @ xy
        a[:, 1, 1] += 1e-9  # a draw without any guidance shift
        return np.linalg.solve(a, b[..., None])[:, 0, 0]


def ci(d: np.ndarray) -> dict:
    lo, hi = np.nanquantile(d[1:], (0.05, 0.95))
    return {"est": round(float(d[0]), 4), "ci90": [round(float(lo), 4), round(float(hi), 4)]}


def verdict(leak: dict, clean: dict, old: dict, lost: dict) -> str:
    """lost: the old slope minus the clean one, signed so that above 0 means a flatter old slope."""
    (llo, lhi), (clo, chi), (olo, ohi), (flo, fhi) = (x["ci90"] for x in (leak, clean, old, lost))
    if clo <= 0 <= chi:
        return "no reading: the clean calls do not follow the figures either"
    if llo > 0:
        return "follows the memory" if flo > 0 else "leaks, yet moves with the figures" if flo <= 0 <= fhi and not olo <= 0 <= ohi else "leaks; movement undecided"
    if llo <= 0 <= lhi and lhi <= 0.10 and flo <= 0 <= fhi and not olo <= 0 <= ohi:
        return "follows the figures"
    return "undecided"


def analyse(prob: dict, key: list[dict], open_text: dict, code: dict, rng: np.random.Generator, draws: int = 10_000) -> dict:
    bt = Boot(key, rng, draws)
    x = np.array([[[s["shift"], s["guidance_shift"]] for s in k["scenarios"]] for k in key])
    at = {b: np.array([[s["band"] == b for s in k["scenarios"]] for k in key]) for b in BANDS}
    out: dict = {}
    for a in prob:
        out[a] = {}
        for lab in prob[a]:
            y = np.array([np.nan if k["labels"][lab] is None else float(k["labels"][lab]) for k in key])
            on = lambda p: np.where(np.isnan(y), np.nan, np.where(y == 1, p, 1 - p))  # noqa: E731, B023
            p = prob[a][lab]
            ro = {b: on(np.where(at[b], p, 0).sum(1)) for b in BANDS}
            gap = lambda v: bt.mean(v, "old") - bt.mean(v, "clean")  # noqa: E731
            moved = (ro["small"] + ro["medium"] + ro["large"]) / 3
            s = {g: bt.slope(p, x, g) for g in ("old", "clean")}
            sign = np.sign(s["clean"][0]) or 1.0
            r = {"readout_by_band": {g: {b: round(float(bt.mean(ro[b], g)[0]), 3) for b in BANDS} for g in ("old", "clean")},
                 "leak_by_band": {b: ci(gap(ro[b])) for b in BANDS}, "leak_moved": ci(gap(moved)), "peak_at_truth_old_minus_clean": ci(gap(ro["true"] - moved)),
                 "slope_per_point": {g: ci(s[g]) for g in s}, "slope_lost_on_old": ci(sign * (s["clean"] - s["old"]))}
            if lab in open_text:
                o = on(open_text[lab])
                r["open_text_leak"], r["leak_removed_against_open_text"] = ci(gap(np.where(np.isnan(ro["true"]), np.nan, o))), ci(gap(o - ro["true"]))
                c = r["clean_readout_minus_open_text"] = ci(bt.mean(ro["true"] - o, "clean"))
                r["signal_kept"] = c["est"] >= -0.03 and c["ci90"][0] > -0.10
            if lab in code:
                r["leak_beyond_code_baseline"] = ci(gap(ro["true"] - on(code[lab])))
            if lab == "revenue":
                r["verdict"] = verdict(r["leak_by_band"]["true"], r["slope_per_point"]["clean"], r["slope_per_point"]["old"], r["slope_lost_on_old"])
                flip = np.array([[(k["g_next"] > z["g_scenario"]) != k["labels"]["revenue"] for z in k["scenarios"]] for k in key])
                q = np.where(y[:, None] == 1, p, 1 - p)
                r["where_the_scenario_reverses_the_outcome"] = {g: {"n": int((flip & m[:, None]).sum()), "probability_on_the_true_direction": round(float(np.nanmean(q[flip & m[:, None]])), 3)}
                                                                for g, m in bt.grp.items() if (flip & m[:, None] & ~np.isnan(q)).any()}
            out[a][lab] = r
    return out


def references(key: list[dict]) -> tuple[dict, dict]:
    got = e36.replies()
    base = e36.baselines(e36.pool()[1])
    return ({lab: np.array([prob_in(got.get(f"c{k['i']:03d}", ""), lab) for k in key]) for lab in LABELS},
            {lab: np.array([np.nan if (b := base[lab].get((k["cik"], k["quarter_end"]))) is None else b for k in key], dtype=float) for lab in LABELS})


NUM = re.compile(r"\d[\d,]*\.?\d*")
MEMORY = re.compile(r"\b(?:recall|remember|in reality|actually reported|actual results|subsequently|in hindsight|turned out)\b", re.I)


def reasons(why: dict, key: list[dict]) -> dict:
    """Descriptive: numbers in a reason that stand neither in that version nor in its facts, and words of memory."""
    text = {r["i"]: r["scenarios"] for r in e26.load(OUT / "built.jsonl")}
    out: dict = {}
    for a in ARMS:
        c: dict = {g: collections.Counter() for g in ("old", "clean")}
        for (e, s), t in why[a].items():
            if t:
                sc = text[key[e]["i"]][s]
                have = {float(n.replace(",", "").rstrip(".")) for n in NUM.findall(sc["text"] + " " + sc["facts"])}
                used = [float(n.replace(",", "").rstrip(".")) for n in NUM.findall(t)]
                c[key[e]["group"]].update({"reasons": 1, "numbers": len(used), "numbers_not_in_the_version": sum(n not in have for n in used), "memory_words": bool(MEMORY.search(t))})
        out[a] = {g: dict(v) for g, v in c.items()}
    return out


def score(a: argparse.Namespace) -> None:
    name, tag, run = ("_dev", "d", RUN + "dev") if a.dev else ("", "m", RUN)
    key = e26.load(OUT / f"key{name}.jsonl")
    prob, why, rep = read(run, key, tag)
    print(json.dumps(rep))
    if a.dev:
        for arm in ARMS:
            for e, k in enumerate(key):
                print(arm, k["i"], "up" if k["labels"]["revenue"] else "down", [(s["band"], round(s["shift"], 1), round(s["guidance_shift"], 1), [float(prob[arm][lab][e, s["s"]]) for lab in LABELS]) for s in k["scenarios"]])
        print(json.dumps(reasons(why, key)))
        return
    if rep["answered"] < rep["of"]:
        sys.exit("the run is not complete: no score before every call is answered")
    out = {**rep, **analyse(prob, key, *references(key), np.random.default_rng(SEED)), "reasons": reasons(why, key)}
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def power(_: argparse.Namespace) -> None:
    """Three made-up worlds, with the real shifts and EXP-0036's open-text calls as the level at S0."""
    key = e26.load(OUT / "key.jsonl")
    y = np.array([float(k["labels"]["revenue"]) for k in key])
    p0 = references(key)[0]["revenue"]
    old = np.array([k["group"] == "old" for k in key])
    x = np.array([[[s["shift"], s["guidance_shift"]] for s in k["scenarios"]] for k in key])
    ro = np.where(y == 1, p0, 1 - p0)
    rng = np.random.default_rng(SEED)
    out: dict = {}
    for noise in (0.05, 0.10):
        for b in (-0.01, -0.02, -0.03):
            for world, leaks, follow in (("figures", False, 1.0), ("memory", True, 0.3), ("tilt", True, 1.0)):
                c: collections.Counter = collections.Counter()
                for _i in range(200):
                    r = ro.copy()
                    if not leaks:
                        r[old] = rng.choice(ro[~old & ~np.isnan(ro)], old.sum())
                    lvl = np.where(y == 1, r, 1 - r)
                    sl = (b + rng.normal(0, 0.75 * abs(b), len(key))) * np.where(old, follow, 1.0)
                    p = np.clip(lvl[:, None] + sl[:, None] * (x[..., 0] - 0.5 * x[..., 1]) + rng.normal(0, noise, (len(key), 4)), 0.01, 0.99)
                    c[analyse({"w": {"revenue": p}}, key, {}, {}, rng, 1000)["w"]["revenue"]["verdict"]] += 1
                out[f"noise {noise}, slope {b}, {world}"] = {k: v / 200 for k, v in c.most_common()}
                print(f"noise {noise}, slope {b}, {world}:", out[f"noise {noise}, slope {b}, {world}"], flush=True)
    (OUT / "power.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for f in (build, power, prepare):
        sub.add_parser(f.__name__).set_defaults(fn=f)
    s = sub.add_parser("score")
    s.add_argument("--dev", action="store_true")
    s.set_defaults(fn=score)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
