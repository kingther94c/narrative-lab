"""EXP-0080: environment v0 for sub-study S3 (step S3-a.1). Level 1 worlds with exact posteriors.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 5 and 8 (S3-a). An
engineering step with no hypothesis: no model, no network, nothing pulled. It draws Level 1
worlds of the four development families, in which every number of the process is stated, and
computes for each the exact posterior of a binary event given the reports.

  F1  independent sources: each says yes or no; P(yes | event) = a, P(yes | no event) = b.
  F2  copies: a primary source and relays that repeat its report with probability rho and
      otherwise report from a reading of their own. rho = 1 is a pure relay.
  F3  common cause: sources read a mediator Z, not the event; P(Z | event) = c1, P(Z | no
      event) = c0. Drawn where the evidence saturates: medium or strong readers, a tight link.
  F4  uninformative sources: a = b, beside one or more informative ones.

A world is a structured record. How it is put into words (formal statement, plain words,
provenance cue; cover stories and invented names) is the renderer's job, a later script. The
realised outcome is stored under "gold" and is never to be rendered.

There is one item per cell (five prior levels, three sizes, four replicates: 60 per family).
Items are accepted so that the posterior's log-odds fill seven bins from -3.5 to 3.5 as evenly
as the cells allow, over the family. Acceptance looks at the reports and the stated numbers
only, never at the outcome, so the outcome of an accepted item is still a draw with probability
equal to its posterior; ``check`` tests that. Every stated number has two decimals and is not a multiple of 0.05, so no
textbook item can be recalled.

Rule forecasters, computed here before any model reply exists (AGENTS.md rule 8): the prior
alone; "independent", which counts every statement as independent evidence with its own
likelihood ratio (the double counter); vote counting; the strongest statement alone.

This script draws development items only. A holdout is drawn by the experiment that tests a
frozen configuration, from the seed in its pre-registration, by calling ``draw_set`` with
split "holdout"; nothing of a holdout is written by this script.

    conda run --no-capture-output -n nlab python research/experiments/exp0080_s3a_env_v0.py build --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0080_s3a_env_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0080_s3a_env_v0.py stats --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0080_s3a_env_v0.py show --name pilot --id ID
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

VERSION = "v0"
DRIVE = Path("/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab")
OUT = DRIVE / "s3" / "exp0080"
DRAW = 20261129                      # the development draw of record
FAMILIES = ("F1", "F2", "F3", "F4")
PRIOR_LEVELS = (0.03, 0.12, 0.31, 0.58, 0.86)
SIZES = {"small": (2, 3, 4), "medium": (8,), "large": (12, 14, 16)}
STRENGTH = {"weak": 0.4, "medium": 1.1, "strong": 2.2}  # log-likelihood ratio of a "yes"
MIX = {"small": (1 / 3, 1 / 3, 1 / 3), "medium": (0.45, 0.35, 0.20), "large": (0.60, 0.30, 0.10)}
PARTIAL_RHO = (0.62, 0.43)
EDGES = np.linspace(-3.5, 3.5, 8)    # seven bins of posterior log-odds
REPS = 4
MAX_TRIES = 6000
VOTE_STEP = 0.8                      # the vote counter's log-odds per statement


def need_drive() -> None:
    if not DRIVE.is_dir():
        sys.exit(f"{DRIVE} is not mounted; refusing to fall back to the internal disk")


def rng_for(*parts) -> np.random.Generator:
    """A generator fixed by its parts, so that any item can be redrawn alone."""
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "big"))


def logit(p: float) -> float:
    return math.log(p / (1 - p))


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def stated(x: float) -> float | None:
    """x as it would be printed, or None if that is a multiple of 0.05."""
    r = round(float(x), 2)
    return None if abs(r * 20 - round(r * 20)) < 1e-9 or not 0 < r < 1 else r


def reader(rng, labels=("weak", "medium", "strong"), mix=None) -> dict:
    """A source's two rates: a = P(yes | positive state), b = P(yes | negative state)."""
    while True:
        label = str(rng.choice(labels, p=mix))
        b = rng.uniform(0.08, 0.40)
        a, b = stated(b * math.exp(STRENGTH[label] * rng.uniform(0.85, 1.15))), stated(b)
        if a is not None and b is not None and b < a <= 0.96:
            return {"a": a, "b": b, "strength": label}


def rate(rng, lo: float, hi: float) -> float:
    while True:
        r = stated(rng.uniform(lo, hi))
        if r is not None:
            return r


def says(rng, p: float) -> int:
    return int(rng.random() < p)


# ---------------------------------------------------------------- drawing a world

def draw_world(family: str, level: int, size: str, rep: int, rng) -> dict:
    """One world: its stated numbers, the reports, and the realised event (gold)."""
    prior = None
    while prior is None:
        prior = stated(min(max(PRIOR_LEVELS[level] * rng.uniform(0.85, 1.15), 0.02), 0.97))
    y = says(rng, prior)
    m = int(rng.choice(SIZES[size]))
    st: list[dict] = []
    mediator, z = None, None

    def direct() -> None:
        r = reader(rng, mix=MIX[size])
        st.append({"role": "direct", **r, "says": says(rng, r["a"] if y else r["b"])})

    if family == "F1":
        for _ in range(m):
            direct()
    elif family == "F2":
        rho = 1.0 if rep < 3 else float(rng.choice(PARTIAL_RHO))  # 45 pure relays, 15 partial copies
        clusters = 2 if size == "large" else 1
        extra = {"small": 0 if m <= 3 else 1, "medium": 3, "large": m - 10 if m < 16 else 4}[size]
        relays = m - clusters - extra
        for c in range(clusters):
            r = reader(rng, mix=MIX["small"])
            first = {"role": "direct", **r, "says": says(rng, r["a"] if y else r["b"])}
            st.append(first)
            of = len(st) - 1
            for _ in range(relays // clusters + (1 if c < relays % clusters else 0)):
                if rho == 1.0:
                    st.append({"role": "relay", "of": of, "rho": 1.0, "says": first["says"]})
                else:
                    own = reader(rng, mix=MIX["small"])
                    copied = rng.random() < rho
                    s = first["says"] if copied else says(rng, own["a"] if y else own["b"])
                    st.append({"role": "relay", "of": of, "rho": rho, **own, "says": s})
        for _ in range(extra):
            direct()
    elif family == "F3":
        mediator = {"c1": rate(rng, 0.75, 0.95), "c0": rate(rng, 0.05, 0.25)}
        z = says(rng, mediator["c1"] if y else mediator["c0"])
        mediated = {"small": m, "medium": 6, "large": 9}[size]
        for _ in range(mediated):
            r = reader(rng, labels=("medium", "strong"))
            st.append({"role": "mediated", **r, "says": says(rng, r["a"] if z else r["b"])})
        for _ in range(m - mediated):
            direct()
    elif family == "F4":
        informative = {"small": 1 if m <= 3 else 2, "medium": 3, "large": 5}[size]
        for _ in range(informative):
            direct()
        for _ in range(m - informative):
            c = rate(rng, 0.20, 0.80)
            st.append({"role": "uninformative", "a": c, "b": c, "says": says(rng, c)})
    else:
        raise ValueError(family)
    order = rng.permutation(len(st)) if family in ("F1", "F4") else np.arange(len(st))
    index = {int(old): new for new, old in enumerate(order)}
    out = []
    for old in order:
        s = dict(st[int(old)])
        if "of" in s:
            s["of"] = f"S{index[s['of']] + 1}"
        out.append({"sid": f"S{len(out) + 1}", **s})
    return {"prior": prior, "mediator": mediator, "statements": out, "gold": {"outcome": y, "z": z}}


# ---------------------------------------------------------------- the exact posterior

def likelihood(world: dict, y: int) -> float:
    """P(all reports | event = y) under the stated process."""
    by = {s["sid"]: s for s in world["statements"]}
    like = 1.0
    seen = {1: 1.0, 0: 1.0}  # P(mediated reports | Z = z)
    for s in world["statements"]:
        if s["role"] in ("direct", "uninformative"):
            p = s["a"] if y else s["b"]
            like *= p if s["says"] else 1 - p
        elif s["role"] == "relay":
            same = 1.0 if s["says"] == by[s["of"]]["says"] else 0.0
            own = 0.0
            if s["rho"] < 1:
                p = s["a"] if y else s["b"]
                own = p if s["says"] else 1 - p
            like *= s["rho"] * same + (1 - s["rho"]) * own
        else:  # mediated
            for z in (0, 1):
                p = s["a"] if z else s["b"]
                seen[z] *= p if s["says"] else 1 - p
    if world["mediator"]:
        c = world["mediator"]["c1"] if y else world["mediator"]["c0"]
        like *= c * seen[1] + (1 - c) * seen[0]
    return like


def posterior(world: dict) -> float:
    up, down = world["prior"] * likelihood(world, 1), (1 - world["prior"]) * likelihood(world, 0)
    return up / (up + down)


def naive_llr(world: dict, s: dict) -> float:
    """The log-likelihood ratio a reader gives a statement taken alone, as if it were independent."""
    by = {t["sid"]: t for t in world["statements"]}
    if s["role"] == "uninformative":
        return 0.0
    src = by[s["of"]] if s["role"] == "relay" and s["rho"] == 1.0 else s
    a, b = src["a"], src["b"]
    if s["role"] == "mediated":
        c1, c0 = world["mediator"]["c1"], world["mediator"]["c0"]
        a, b = c1 * a + (1 - c1) * b, c0 * a + (1 - c0) * b
    return math.log(a / b) if s["says"] else math.log((1 - a) / (1 - b))


def describe(world: dict) -> dict:
    """Posterior, the terms of the response-function regression, and the rule forecasters."""
    post = posterior(world)
    lp, l0 = logit(post), logit(world["prior"])
    each = [naive_llr(world, s) for s in world["statements"]]
    votes = [1 if s["says"] else -1 for s in world["statements"]]
    idle = [v for v, s in zip(votes, world["statements"]) if s["role"] == "uninformative"]
    roles = [s["role"] for s in world["statements"]]
    return {
        "posterior": post, "log_odds": lp,
        "terms": {"prior_logit": l0, "llr_true": lp - l0, "llr_naive": sum(each),
                  "redundant": sum(each) - (lp - l0), "votes": sum(votes), "votes_uninformative": sum(idle),
                  "n_statements": len(roles), "n_relay": roles.count("relay"),
                  "n_mediated": roles.count("mediated"), "n_uninformative": roles.count("uninformative")},
        "rules": {"prior_only": world["prior"], "independent": sigmoid(l0 + sum(each)),
                  "votes": sigmoid(l0 + VOTE_STEP * sum(votes)),
                  "strongest": sigmoid(l0 + (max(each, key=abs) if each else 0.0))},
        # difficulty: probability factors the exact solution multiplies, over both hypotheses
        "ops": 2 + 2 * (len(roles) - roles.count("mediated")) + 4 * roles.count("mediated"),
    }


def bin_of(lp: float) -> int | None:
    if not EDGES[0] <= lp <= EDGES[-1]:
        return None
    return min(int(np.digitize(lp, EDGES)) - 1, 6)


# ---------------------------------------------------------------- drawing a set

def slack(attempt: int) -> int:
    """How far above the emptiest bin a bin may be and still take an item, by attempts spent."""
    return 0 if attempt < 200 else 1 if attempt < 600 else 2 if attempt < 1500 else 99


def draw_family(split: str, draw: int, family: str, reps: int) -> list[dict]:
    """One family's items, one per cell (prior level, size, replicate), with the seven bins of
    posterior log-odds filled as evenly as the cells allow. A cell of low prior and few
    statements cannot reach a high posterior, so bins are balanced over the family and not
    inside a cell: a cell takes the first world whose bin is no fuller than the emptiest bin
    plus a slack that grows with the attempts spent. Acceptance never looks at the outcome."""
    cells = [(level, size, rep) for level in range(len(PRIOR_LEVELS)) for size in SIZES for rep in range(reps)]
    order = rng_for(VERSION, split, draw, family, "order").permutation(len(cells))
    counts = [0] * 7
    items = {}
    for k in order:
        level, size, rep = cells[int(k)]
        for attempt in range(MAX_TRIES):
            world = draw_world(family, level, size, rep, rng_for(VERSION, split, draw, family, level, size, rep, attempt))
            if posterior(world) in (0.0, 1.0):
                continue
            d = describe(world)
            b = bin_of(d["log_odds"])
            if b is not None and counts[b] - min(counts) <= slack(attempt):
                break
        else:
            sys.exit(f"no world accepted for {family} {level} {size} {rep}")
        counts[b] += 1
        gold = world.pop("gold")
        items[int(k)] = {"id": f"s3{VERSION}-{split}-{draw}-{family}-{level}{list(SIZES).index(size)}{rep:02d}",
                         "version": VERSION, "split": split, "draw": draw, "family": family,
                         "cell": {"prior_level": level, "size": size, "rep": rep}, "attempt": attempt,
                         "bin": b, "bin_relaxed": slack(attempt) > 2, "world": world, **d, "gold": gold}
    return [items[k] for k in range(len(cells))]


def draw_set(split: str, draw: int, reps: int = REPS, families=FAMILIES) -> list[dict]:
    return [it for f in families for it in draw_family(split, draw, f, reps)]


def dump(items: list[dict]) -> str:
    return "".join(json.dumps(it, sort_keys=True) + "\n" for it in items)


def load(name: str) -> list[dict]:
    path = OUT / name / "items.jsonl"
    if not path.exists():
        sys.exit(f"{path} does not exist; run build first")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------- checks

def simulate(world: dict, rng, n: int = 400_000, want: int = 2_000, cap: int = 8_000_000) -> tuple[float, int]:
    """Share of events among simulated worlds whose reports equal the observed ones."""
    hits = events = done = 0
    by = {s["sid"]: i for i, s in enumerate(world["statements"])}
    while hits < want and done < cap:
        y = rng.random(n) < world["prior"]
        z = None
        if world["mediator"]:
            z = rng.random(n) < np.where(y, world["mediator"]["c1"], world["mediator"]["c0"])
        match = np.ones(n, bool)
        drawn: list[np.ndarray] = []
        for s in world["statements"]:
            if s["role"] in ("direct", "uninformative"):
                d = rng.random(n) < np.where(y, s["a"], s["b"])
            elif s["role"] == "mediated":
                d = rng.random(n) < np.where(z, s["a"], s["b"])
            else:
                d = drawn[by[s["of"]]]
                if s["rho"] < 1:
                    own = rng.random(n) < np.where(y, s["a"], s["b"])
                    d = np.where(rng.random(n) < s["rho"], d, own)
            drawn.append(d)
            match &= d == bool(s["says"])
        hits += int(match.sum())
        events += int(y[match].sum())
        done += n
    return (events / hits if hits else float("nan")), hits


def check(a: argparse.Namespace) -> None:
    need_drive()
    items = load(a.name)
    out: dict = {"name": a.name, "version": VERSION, "conditions": {}}

    def cond(key: str, ok: bool, detail) -> None:
        out["conditions"][key] = {"pass": bool(ok), "detail": detail}
        print(f"[check] {'PASS' if ok else 'FAIL'} {key}: {detail}", flush=True)

    # 1. counts
    per = {f: sum(it["family"] == f for it in items) for f in FAMILIES}
    cond("1 counts", all(v == 15 * a.reps for v in per.values()), per)
    # 2. bins filled, few relaxed
    bins = {f: [sum(it["family"] == f and it["bin"] == b for it in items) for b in range(7)] for f in FAMILIES}
    relaxed = sum(it["bin_relaxed"] for it in items)
    floor = (15 * a.reps) // 7 - 2
    cond("2 bins", all(min(v) >= floor for v in bins.values()) and relaxed <= 0.05 * len(items),
         {"per_family": bins, "floor": floor, "relaxed": relaxed})
    # 3. no round stated number
    numbers = [it["world"]["prior"] for it in items]
    for it in items:
        numbers += [v for v in (it["world"]["mediator"] or {}).values()]
        for s in it["world"]["statements"]:
            numbers += [s[k] for k in ("a", "b") if k in s]
            numbers += [s["rho"]] if s.get("rho", 1.0) < 1 else []
    cond("3 no round number", all(stated(v) == v for v in numbers), {"numbers": len(numbers)})
    # 4. the stored posterior is recomputed, and the build is reproducible
    worst = max(abs(posterior(it["world"]) - it["posterior"]) for it in items)
    again = dump(draw_set(items[0]["split"], items[0]["draw"], a.reps))
    same = hashlib.sha256(again.encode()).hexdigest() == hashlib.sha256(dump(items).encode()).hexdigest()
    cond("4 recomputed and reproducible", worst < 1e-12 and same, {"max_abs_difference": worst, "rebuild_identical": same})
    # 5. Monte Carlo on the smallest items of each family
    rng = rng_for(VERSION, "check", a.name)
    rows, bad = [], 0
    for f in FAMILIES:
        small = sorted((it for it in items if it["family"] == f), key=lambda it: (it["terms"]["n_statements"], it["id"]))[:10]
        for it in small:
            freq, hits = simulate(it["world"], rng)
            se = math.sqrt(max(it["posterior"] * (1 - it["posterior"]), 1e-9) / max(hits, 1))
            zscore = (freq - it["posterior"]) / se if hits else float("inf")
            bad += abs(zscore) > 4
            rows.append({"id": it["id"], "posterior": round(it["posterior"], 5), "simulated": round(freq, 5), "matches": hits, "z": round(zscore, 2)})
    cond("5 Monte Carlo", bad == 0, {"items": len(rows), "beyond_4_se": int(bad), "largest_abs_z": max(abs(r["z"]) for r in rows)})
    out["monte_carlo"] = rows
    # 6. outcomes of accepted items are draws from their posteriors (selection does not bias them)
    big = draw_set("check", items[0]["draw"], a.calibration_reps)
    cal = {}
    for f in FAMILIES:
        sub = [it for it in big if it["family"] == f]
        diff = np.array([it["gold"]["outcome"] - it["posterior"] for it in sub])
        se = math.sqrt(sum(it["posterior"] * (1 - it["posterior"]) for it in sub)) / len(sub)
        cal[f] = {"n": len(sub), "mean_outcome_minus_posterior": round(float(diff.mean()), 4), "z": round(float(diff.mean() / se), 2)}
    cond("6 outcomes follow posteriors", all(abs(v["z"]) < 3 for v in cal.values()), cal)
    # 7. the families separate the posterior from the rule forecasters
    table = stats_table(big)
    pure = [it for it in big if it["family"] == "F2" and all(s.get("rho", 1.0) == 1.0 for s in it["world"]["statements"])]
    far = lambda rows, rule: float(np.mean([abs(it["rules"][rule] - it["posterior"]) > 0.10 for it in rows]))
    sep = {"F2 pure relays, independent": round(far(pure, "independent"), 3),
           "F3, independent": table["F3"]["independent"]["far"],
           "votes, least over families": min(table[f]["votes"]["far"] for f in FAMILIES)}
    cond("7 separation", sep["F2 pure relays, independent"] >= 0.35 and sep["F3, independent"] >= 0.20
         and sep["votes, least over families"] >= 0.40, sep)
    out["passed"] = all(c["pass"] for c in out["conditions"].values())
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[check] {'ALL PASS' if out['passed'] else 'FAILED'}; written to {OUT / a.name / 'check.json'}")
    sys.exit(0 if out["passed"] else 1)


# ---------------------------------------------------------------- stats, build, show

def stats_table(items: list[dict]) -> dict:
    table = {}
    for f in FAMILIES:
        sub = [it for it in items if it["family"] == f]
        post = np.array([it["posterior"] for it in sub])
        row = {"n": len(sub), "irreducible_brier": round(float(np.mean(post * (1 - post))), 4)}
        for rule in ("prior_only", "independent", "votes", "strongest"):
            r = np.array([it["rules"][rule] for it in sub])
            row[rule] = {"excess_brier": round(float(np.mean((r - post) ** 2)), 4), "far": round(float(np.mean(np.abs(r - post) > 0.10)), 3)}
        table[f] = row
    return table


def stats(a: argparse.Namespace) -> None:
    need_drive()
    items = load(a.name)
    table = stats_table(items)
    print(f"{a.name}: {len(items)} items; excess Brier loss of each rule forecaster (share of items more than 0.10 from the posterior)")
    for f, row in table.items():
        cells = "  ".join(f"{k} {row[k]['excess_brier']:.4f} ({row[k]['far']:.0%})" for k in ("prior_only", "independent", "votes", "strongest"))
        print(f"  {f}  n {row['n']:4d}  irreducible {row['irreducible_brier']:.4f}  {cells}")
    sizes = {s: [it["terms"]["n_statements"] for it in items if it["cell"]["size"] == s] for s in SIZES}
    print("  statements per item:", {s: (min(v), max(v)) for s, v in sizes.items()}, " operations:", (min(it["ops"] for it in items), max(it["ops"] for it in items)))
    (OUT / a.name / "stats.json").write_text(json.dumps(table, indent=1), encoding="utf-8")


def build(a: argparse.Namespace) -> None:
    need_drive()
    items = draw_set("dev", a.draw, a.reps)
    d = OUT / a.name
    d.mkdir(parents=True, exist_ok=True)
    text = dump(items)
    (d / "items.jsonl").write_text(text, encoding="utf-8")
    manifest = {"experiment": "EXP-0080", "version": VERSION, "split": "dev", "draw": a.draw, "reps": a.reps, "items": len(items),
                "relaxed": sum(it["bin_relaxed"] for it in items), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "python": sys.version.split()[0], "numpy": np.__version__}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"[build] {len(items)} items to {d / 'items.jsonl'}; {manifest['relaxed']} with a relaxed bin; sha256 {manifest['sha256'][:16]}")


def show(a: argparse.Namespace) -> None:
    need_drive()
    for it in load(a.name):
        if it["id"] == a.id:
            w = it["world"]
            print(f"{it['id']}  family {it['family']}  cell {it['cell']}  posterior {it['posterior']:.4f}  bin {it['bin']}")
            print(f"  prior {w['prior']}" + (f"  mediator c1 {w['mediator']['c1']} c0 {w['mediator']['c0']}" if w["mediator"] else ""))
            for s in w["statements"]:
                extra = f" of {s['of']} rho {s['rho']}" if s["role"] == "relay" else ""
                rates = f" a {s['a']} b {s['b']}" if "a" in s else ""
                print(f"  {s['sid']:>4} {s['role']:<13}{rates}{extra}  says {'yes' if s['says'] else 'no'}")
            print("  rules:", {k: round(v, 3) for k, v in it["rules"].items()})
            return
    sys.exit(f"no item {a.id} in {a.name}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("build", build), ("check", check), ("stats", stats), ("show", show)):
        s = sub.add_parser(name)
        s.add_argument("--name", default="pilot")
        s.add_argument("--reps", type=int, default=REPS)
        s.set_defaults(fn=fn)
        if name == "build":
            s.add_argument("--draw", type=int, default=DRAW)
        if name == "check":
            s.add_argument("--calibration-reps", type=int, default=40)
        if name == "show":
            s.add_argument("--id", required=True)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
