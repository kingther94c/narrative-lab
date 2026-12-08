"""EXP-0113: a universe whose lesson is in how past cases ended, for a fair test of the brief's loop.

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8, "The loop, once round".
An engineering step with no hypothesis: no model, no network, nothing pulled.

EXP-0111 ran the loop (forecast, outcome, score, reflection, note, new forecast) in EXP-0101's
universe, where the lesson sits in the records and the outcomes add almost nothing. Here there are
no records. Every source is listed with two rates, and is of one of two types, named by invented
words. Over all cases a source says yes as often as its listing implies. How far apart its two
rates really are depends on its type alone, and no item says how:

  zelk   twice as far apart as listed.
  morv   not apart at all: its report says nothing about the event.

So a reader who takes listings at face value trusts zelk too little and morv too much, and no
single correction of its forecasts repairs that. One item cannot show it. Past cases can, and only
by how they ended. Every past case has one source of each type. A source's share of yes is as
listed whatever its type is worth, and the agreement of the two depends on the product of the
types' two numbers, so without the outcomes the evidence is the same with the types exchanged:
nobody, code or model, can tell which type to trust. (A first construction, on the scale of
log-odds and with up to three sources a case, let up to 69% of the lesson through without any
outcome, to a reader who takes it that listings point the right way; see the registry.)

Forecasts computed here, all before any model reply exists (AGENTS.md rule 8).

  reference   the posterior under the real rates. Exact.
  face        the reader who takes every listing as true; how far a model is from it is not yet known.
  half        both types at half their listed distance: a blanket doubt.
  in_item     indifferent over each type's number (a grid from 0 to 2.2 times the listed distance,
              the range the texts give), learning from the item's own reports alone.
  E-code      the same reader given K past cases: the bar for any arm that learns. Its four
              controls: the outcomes masked, exchanged between cases, turned round, and the types
              dealt again over the sources.
  prior       the base rate alone.

Renderings: ``unstated`` says that the distance may be anything from none to 2.2 times the listed
one and depends on the type; ``stated`` gives the rule. ``render_experience`` puts past cases into words. ``parse`` and
``parse_experience`` recover every number. The rule with the types exchanged ("O2r") is defined
here and refused outside a holdout, as are the finance stories.

    conda run --no-capture-output -n nlab python research/experiments/exp0113_s3a_env_outcomes_v0.py build --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0113_s3a_env_outcomes_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0113_s3a_env_outcomes_v0.py show --name pilot --id ID --form unstated
    conda run --no-capture-output -n nlab python research/experiments/exp0113_s3a_env_outcomes_v0.py show --pool 0 --k 5
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0080_s3a_env_v0 as env  # noqa: E402
import exp0081_s3a_render_v0 as ren  # noqa: E402
import exp0084_s3a_env_l2_v0 as l2  # noqa: E402

VERSION = "l1o-v0"
OUT = env.DRIVE / "s3" / "exp0113"
DRAW = 20261213                      # the development draw of record
CHECK_DRAW = 20261214                # worlds for the checks of level, slope and separation
KINDS = ("zelk", "morv")
UNIVERSE = {"O2": (2.0, 0.0), "O2r": (0.0, 2.0)}    # each type's number: the real distance between the two rates over the listed one
HELD_OUT_FAMILIES = ("O2r",)
FACE = (1.0, 1.0)
HALF = (0.5, 0.5)
PRIOR = (0.30, 0.70)                 # base rates: near one half, where an outcome says most about the reports
DISTANCE = (0.25, 0.40)              # between a source's two listed rates
G_MAX = 2.2                          # the largest number the texts allow; a listing is one whose real rates would stay in EDGE there
EDGE = (0.03, 0.97)
SIZES = (4, 5, 6)                    # sources of an item
CASE_SIZE = 2                        # sources of a past case, one of each type: without its outcome it cannot tell the types apart
REPS = 18
MAX_TRIES = 20000
FORMS = ("stated", "unstated")
G = np.linspace(0.0, G_MAX, 45)      # E-code's grid over a type's number, equal weights; it holds 0, 1 and 2
POOL_SIZES = (5, 10, 20, 40)
POOLS = 40
HOW = ("true", "masked", "exchanged", "turned", "relabelled")

CHANCE = ("How reports arise: each report is right or wrong by chance. Given the outcome, the sources report independently of one "
          "another. The outcome is a single draw and no source knows it.")
KINDS_LINE = "Sources are of two types, {k0} and {k1}. The type is given in brackets after each source's name."
LISTED = ("Every source is listed with two rates at which it {says_yes}: one for {yes_cases} and one for {no_cases}. The base rate "
          "above is exact. ")
KNOWN = {
    "unstated": LISTED + ("Over all {cases} together a source does so as often as its listed rates imply. But the distance "
                          "between its two real rates need not be the listed one. It depends on the type of the source and on nothing else: "
                          "it is the listed distance times one number, the same for every source of a type, anywhere from 0 (the same rate for "
                          "both kinds of {case}) to 2.2. Neither type's number is stated."),
    "stated": LISTED + ("Over all {cases} together a source does so as often as its listed rates imply. But the distance "
                        "between its two real rates is not the listed one. {first} {second}"),
}
RULE = {"live": "The two real rates of a {kind} source are {g} times as far apart as listed.",
        "void": "The two real rates of a {kind} source are the same, so its report says nothing about the event."}
EXPERIENCE = ("Experience: {k} earlier cases from the same universe, where the two types of source mean what they mean everywhere in it. "
              "Each is given with its base rate, its sources, their reports and how it ended. \"Listed at 62% and 31%\" means: listed as "
              "reporting yes in 62% of the cases that end in the event and in 31% of those that do not.")
MASKED = "How it ended: not known."


# ---------------------------------------------------------------- the process

def logit(p):
    return np.log(p) - np.log1p(-np.asarray(p, dtype=float))


def sig(x):
    return 1 / (1 + np.exp(-np.asarray(x, dtype=float)))


def real(prior, a, b, g) -> tuple:
    """The real rates of a source listed at (a, b) whose type has the number g: the share of yes over all cases as listed, g times the distance."""
    share = prior * a + (1 - prior) * b
    return share + g * (1 - prior) * (a - b), share - g * prior * (a - b)


def listing(prior: float, rng) -> tuple[float, float]:
    """Two listed rates, as printed, whose real rates stay clear of 0 and 1 for every number the texts allow."""
    while True:
        d, mid = rng.uniform(*DISTANCE), rng.uniform(0.25, 0.75)
        a, b = env.stated(mid + d / 2), env.stated(mid - d / 2)
        if a is not None and b is not None and EDGE[0] <= real(prior, a, b, G_MAX)[1] and real(prior, a, b, G_MAX)[0] <= EDGE[1]:
            return a, b


def draw_world(family: str, k: int, rng) -> dict:
    """One case: base rate, types, listings and reports, and under "gold" the outcome."""
    first = int(rng.integers(2))
    kinds = [int(v) for v in rng.permutation([(first + i) % 2 for i in range(k)])]     # the types in equal number, or one apart
    prior = env.rate(rng, *PRIOR)
    listed = [listing(prior, rng) for _ in range(k)]
    y = int(rng.random() < prior)
    new = []
    for c, (a, b) in zip(kinds, listed):
        p1, p0 = real(prior, a, b, UNIVERSE[family][c])
        new.append(int(rng.random() < (p1 if y else p0)))
    return {"family": family, "prior": prior, "kinds": kinds, "a": [a for a, _ in listed], "b": [b for _, b in listed],
            "new": new, "gold": {"outcome": y}}


# ---------------------------------------------------------------- the reference and the readers

def llr_by_kind(world: dict, g: tuple) -> list[float]:
    """The evidence of each type's reports for the event, under a reader who gives the types the numbers g."""
    out = [0.0, 0.0]
    for c, a, b, s in zip(world["kinds"], world["a"], world["b"], world["new"]):
        p1, p0 = real(world["prior"], a, b, g[c])
        out[c] += float(np.log(p1 / p0) if s else np.log((1 - p1) / (1 - p0)))
    return out


def forecast(world: dict, g: tuple) -> float:
    return float(sig(logit(world["prior"]) + sum(llr_by_kind(world, g))))


def reference(world: dict) -> float:
    return forecast(world, UNIVERSE[world["family"]])


def joint(world: dict) -> np.ndarray:
    """log P(outcome y and the reports | the two types' numbers), on the grid: y by zelk's number by morv's."""
    by = np.zeros((2, 2, len(G)))
    for c, a, b, s in zip(world["kinds"], world["a"], world["b"], world["new"]):
        p1, p0 = real(world["prior"], a, b, G)
        by[1, c] += np.log(p1 if s else 1 - p1)
        by[0, c] += np.log(p0 if s else 1 - p0)
    base = (math.log(1 - world["prior"]), math.log(world["prior"]))
    return np.stack([base[y] + by[y, 0][:, None] + by[y, 1][None, :] for y in (0, 1)])


def lse(x: np.ndarray) -> float:
    m = float(x.max())
    return m + math.log(float(np.exp(x - m).sum()))


def pool_evidence(pool: list[dict]) -> np.ndarray:
    """What past cases say about the two numbers, together: a case whose outcome is masked still says what its reports' agreement says."""
    ll = np.zeros((len(G), len(G)))
    for ep in pool:
        j = joint(ep["world"])
        y = ep["gold"]["outcome"]
        ll = ll + (np.logaddexp(j[0], j[1]) if y is None else j[y])
    return ll


def ecode(world: dict, pool_ll=0.0, j: np.ndarray | None = None) -> float:
    """The exact forecast of a reader indifferent over the two numbers (the grid) who has seen a pool, or none."""
    j = joint(world) if j is None else j
    return float(sig(lse(pool_ll + j[1]) - lse(pool_ll + j[0])))


def fitted(pool_ll: np.ndarray) -> list[float]:
    """The posterior mean of each type's number after a pool: what a lesson written from it could say."""
    w = np.exp(pool_ll - pool_ll.max())
    w = w / w.sum()
    return [float((w.sum(1) * G).sum()), float((w.sum(0) * G).sum())]


def describe(world: dict) -> dict:
    true, face = llr_by_kind(world, UNIVERSE[world["family"]]), llr_by_kind(world, FACE)
    return {"posterior": reference(world),
            "terms": {"base_logit": float(logit(world["prior"])), "llr_true_by_kind": true, "llr_face_by_kind": face},
            "rules": {"face": forecast(world, FACE), "half": forecast(world, HALF), "in_item": ecode(world), "prior": world["prior"]}}


# ---------------------------------------------------------------- drawing a set, and pools

def allowed(family: str, split: str) -> None:
    if family in HELD_OUT_FAMILIES and split != "holdout":
        sys.exit(f"family {family} is held out; only a confirmatory run may draw it")


def draw_set(split: str, draw: int, reps: int = REPS, family: str = "O2") -> list[dict]:
    """One item per cell (number of sources, replicate), accepted so that the reference's log-odds fill seven bins evenly, looking
    at the base rate, the listings and the reports only."""
    allowed(family, split)
    cells = [(k, rep) for k in SIZES for rep in range(reps)]
    order = env.rng_for(VERSION, split, draw, family, "order").permutation(len(cells))
    counts, items = [0] * 7, {}
    for c in order:
        k, rep = cells[int(c)]
        for attempt in range(MAX_TRIES):
            world = draw_world(family, k, env.rng_for(VERSION, split, draw, family, k, rep, attempt))
            b = env.bin_of(float(logit(reference(world))))
            if b is not None and counts[b] - min(counts) <= env.slack(attempt):
                break
        else:
            sys.exit(f"no world accepted for {family} {k} {rep}")
        counts[b] += 1
        gold = world.pop("gold")
        items[int(c)] = {"id": f"s3{VERSION}-{split}-{draw}-{family}-k{k}r{rep:02d}", "version": VERSION, "level": 1, "split": split, "draw": draw,
                         "family": family, "cell": {"k": k, "rep": rep}, "attempt": attempt, "bin": b, "bin_relaxed": env.slack(attempt) > 2,
                         "world": world, **describe(world), "gold": gold}
    return [items[c] for c in range(len(cells))]


def draw_pool(split: str, draw: int, index: int, k: int, family: str = "O2") -> list[dict]:
    """Pool ``index``: k past cases, plain draws of the universe with no condition on them. A smaller k is a prefix of a larger."""
    allowed(family, split)
    out = []
    for i in range(k):
        rng = env.rng_for(VERSION, split, draw, family, "pool", index, i)
        world = draw_world(family, CASE_SIZE, rng)
        gold = world.pop("gold")
        out.append({"id": f"s3{VERSION}-{split}-{draw}-{family}-p{index:02d}e{i:03d}", "world": world, "gold": gold})
    return out


def control(pool: list[dict], how: str, rng=None) -> list[dict]:
    """A pool with its lesson changed. "masked": no outcome is shown. "exchanged": every case shows another's outcome, in one cycle.
    "turned": every outcome is its opposite. "relabelled": the types are dealt again over all the pool's sources."""
    if how == "true":
        return pool
    out = [{"id": ep["id"], "world": {**ep["world"], "kinds": list(ep["world"]["kinds"])}, "gold": dict(ep["gold"])} for ep in pool]
    if how == "masked":
        for ep in out:
            ep["gold"]["outcome"] = None
    elif how == "turned":
        for ep in out:
            ep["gold"]["outcome"] = 1 - ep["gold"]["outcome"]
    elif how == "exchanged":
        order = [int(i) for i in rng.permutation(len(out))]
        for i, j in zip(order, order[1:] + order[:1]):
            out[i]["gold"]["outcome"] = pool[j]["gold"]["outcome"]
    elif how == "relabelled":
        dealt = iter(int(c) for c in rng.permutation([c for ep in pool for c in ep["world"]["kinds"]]))
        for ep in out:
            ep["world"]["kinds"] = [next(dealt) for _ in ep["world"]["kinds"]]
    else:
        raise ValueError(how)
    return out


def dump(items: list[dict]) -> str:
    return "".join(json.dumps(it, sort_keys=True) + "\n" for it in items)


def load(name: str) -> list[dict]:
    path = OUT / name / "items.jsonl"
    if not path.exists():
        sys.exit(f"{path} does not exist; run build first")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------- rendering and parsing

def domain_of(item: dict) -> str:
    """The development cover story of an item or a past case: fixed by its id."""
    return ren.DEV_DOMAINS[int(env.rng_for(VERSION, "domain", item["id"]).integers(len(ren.DEV_DOMAINS)))]


def name_table(item: dict, domain: str) -> dict:
    d = ren.DOMAINS[domain]
    rng = env.rng_for(VERSION, "names", item["id"], domain)
    names = [f"the {n}" for n in rng.choice(d["sources"], size=len(item["world"]["new"]), replace=False)]
    unit = (f"P-{int(rng.integers(2, 40))}" if domain == "sensors" else
            str(rng.choice(ren.UNITS[domain])) if domain in ren.UNITS else ren.invented(rng, 2))
    return {"place": ren.invented(rng, 2), "unit": unit, "names": names}


def story(item: dict, domain: str, split: str) -> tuple:
    if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    t = name_table(item, domain)
    return ren.DOMAINS[domain], l2.WORDS[domain], t, lambda s: s.format(place=t["place"], unit=t["unit"], p=ren.pct(item["world"]["prior"]))


def rule(kind: str, g: float) -> str:
    return RULE["void"].format(kind=kind) if g == 0 else RULE["live"].format(kind=kind, g=f"{g:g}")


def render(item: dict, form: str = "unstated", domain: str | None = None, split: str = "dev") -> str:
    """An item in words. The outcome, the real rates and the reference are never read here."""
    domain = domain or domain_of(item)
    d, v, t, fill = story(item, domain, split)
    w, g = item["world"], UNIVERSE[item["world"]["family"]]
    known = KNOWN[form].format(says_yes=d["says_yes"], yes_cases=d["yes_cases"], no_cases=d["no_cases"], case=v["case"], cases=v["cases"],
                               **({"first": rule(KINDS[0], g[0]), "second": rule(KINDS[1], g[1])} if form == "stated" else {}))
    lines = [fill(d["setting"]), f"- Event: {fill(d['event'])}. {fill(d['base'])}", "- " + CHANCE,
             "- " + KINDS_LINE.format(k0=KINDS[0], k1=KINDS[1]), "- " + known]
    for name, c, a, b, s in zip(t["names"], w["kinds"], w["a"], w["b"], w["new"]):
        lines.append(f"- {ren.cap(name)} ({KINDS[c]}): listed as one that {d['says_yes']} in {ren.pct(a)} of the {d['yes_cases']} and in "
                     f"{ren.pct(b)} of the {d['no_cases']}. Report: {d['words'][0] if s else d['words'][1]}.")
    lines.append(f"- Question: what is the probability that {fill(d['event'])}?")
    return "\n".join(lines)


SOURCE = re.compile(r"^- .+? \((\w+)\): listed as one that .+? in (\d+)% of the .+ and in (\d+)% of the .+\. Report: (.+)\.$")
CASE_SOURCE = re.compile(r"^  .+? \((\w+)\), listed at (\d+)% and (\d+)%: (.+)\.$")


def parse(text: str, domain: str) -> dict:
    """What an item's text states: the base rate, the types, the listings, the reports, and the rule if it is given."""
    yes = ren.DOMAINS[domain]["words"][0]
    lines = text.split("\n")
    rows = [SOURCE.match(ln).groups() for ln in lines[5:-1]]
    out = {"form": "stated" if "real rates is not the listed one" in lines[4] else "unstated", "universe": None,
           "prior": int(re.search(r"(\d+)%", lines[1]).group(1)) / 100, "kinds": [KINDS.index(r[0]) for r in rows],
           "a": [int(r[1]) / 100 for r in rows], "b": [int(r[2]) / 100 for r in rows], "new": [int(r[3] == yes) for r in rows]}
    if out["form"] == "stated":
        g = []
        for kind in KINDS:
            m = re.search(rf"The two real rates of a {kind} source are (the same|([\d.]+) times)", lines[4])
            g.append(0.0 if m.group(1) == "the same" else float(m.group(2)))
        out["universe"] = tuple(g)
    return out


def render_case(ep: dict, title: str, split: str = "dev") -> str:
    """One past case: its story and base rate, a line for each source, and how it ended."""
    d, v, t, fill = story(ep, domain_of(ep), split)
    w, y = ep["world"], ep["gold"]["outcome"]
    lines = [f"{title} {fill(d['setting'])} Event: {fill(d['event'])}. {fill(d['base'])}"]
    lines += [f"  {ren.cap(name)} ({KINDS[c]}), listed at {ren.pct(a)} and {ren.pct(b)}: {d['words'][0] if s else d['words'][1]}."
              for name, c, a, b, s in zip(t["names"], w["kinds"], w["a"], w["b"], w["new"])]
    lines.append("  " + (MASKED if y is None else f"How it ended: {v['out'][0] if y else v['out'][1]}."))
    return "\n".join(lines)


def render_experience(pool: list[dict], split: str = "dev") -> str:
    """Past cases as text to stand before an item."""
    return "\n".join([EXPERIENCE.format(k=len(pool))] + [render_case(ep, f"Earlier case {i}.", split) for i, ep in enumerate(pool, 1)])


def parse_experience(text: str, domains: list[str]) -> list[dict]:
    """What an experience text states, case by case (the cover story of each is given, as its id gives it)."""
    out = []
    for body, domain in zip(re.split(r"\nEarlier case \d+\. ", text)[1:], domains):
        lines = body.split("\n")
        rows = [CASE_SOURCE.match(ln).groups() for ln in lines[1:-1]]
        ended = lines[-1].strip()
        out.append({"prior": int(re.search(r"(\d+)%", lines[0]).group(1)) / 100, "kinds": [KINDS.index(r[0]) for r in rows],
                    "a": [int(r[1]) / 100 for r in rows], "b": [int(r[2]) / 100 for r in rows],
                    "new": [int(r[3] == ren.DOMAINS[domain]["words"][0]) for r in rows],
                    "outcome": None if ended == MASKED else int(ended == f"How it ended: {l2.WORDS[domain]['out'][0]}.")})
    return out


# ---------------------------------------------------------------- checks

def excess(p, q) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(q)) ** 2))


def lo_gap(p, q) -> float:
    return float(np.mean(np.abs(logit(np.clip(p, 0.001, 0.999)) - logit(np.asarray(q)))))


def slopes(items: list[dict]) -> dict:
    """The most that a correction of the face reader could remove, fitted on the items it is scored on."""
    q, base = np.array([it["posterior"] for it in items]), np.array([it["terms"]["base_logit"] for it in items])
    ev = np.array([it["terms"]["llr_face_by_kind"] for it in items])
    gap = excess(sig(base + ev.sum(1)), q)
    one = min((excess(sig(base + b * ev.sum(1)), q), float(b)) for b in np.linspace(-1, 2, 151))
    level = min((excess(sig(a + b * (base + ev.sum(1))), q), float(b), float(a)) for b in np.linspace(0, 2, 81) for a in np.linspace(-0.5, 0.5, 21))
    two = min((excess(sig(base + b0 * ev[:, 0] + b1 * ev[:, 1]), q), float(b0), float(b1)) for b0 in np.linspace(0, 3, 61) for b1 in np.linspace(-1, 2, 61))
    return {"one_slope": {"removes": 1 - one[0] / gap, "slope": one[1]}, "slope_and_level": {"removes": 1 - level[0] / gap, "slope": level[1], "level": level[2]},
            "a_slope_for_each_type": {"removes": 1 - two[0] / gap, KINDS[0]: two[1], KINDS[1]: two[2]}}


def separation(items: list[dict], split: str, draw: int, pools: int = POOLS) -> dict:
    """How far the readers are from the reference, and how much of the face reader's loss code removes with K past cases and with each control."""
    q = np.array([it["posterior"] for it in items])
    rules = {r: np.array([it["rules"][r] for it in items]) for r in items[0]["rules"]}
    gap = excess(rules["face"], q)
    out: dict = {"items": len(items), "irreducible_brier": float(np.mean(q * (1 - q))), "face_far": float(np.mean(np.abs(rules["face"] - q) > 0.10)),
                 "readers": {r: {"excess_brier": excess(p, q), "mean_abs_logodds": lo_gap(p, q), "removes": 1 - excess(p, q) / gap} for r, p in rules.items()},
                 "corrections": slopes(items), "ecode": {}}
    js = [joint(it["world"]) for it in items]
    for k in POOL_SIZES:
        for how in HOW:
            gone, lo, right = [], [], 0
            for i in range(pools):
                ll = pool_evidence(control(draw_pool(split, draw, i, k), how, env.rng_for(VERSION, split, draw, "control", how, i, k)))
                p = np.array([ecode(it["world"], ll, j) for it, j in zip(items, js)])
                gone.append(1 - excess(p, q) / gap)
                lo.append(lo_gap(p, q))
                f = fitted(ll)
                right += f[0] > f[1] + 1e-6
            out["ecode"][f"{how}|{k}"] = {"removes_mean": float(np.mean(gone)), "removes_median": float(np.median(gone)), "removes_worst_tenth": float(np.quantile(gone, 0.1)),
                                          "mean_abs_logodds": float(np.mean(lo)), "pools_that_rank_the_types_right": right, "pools": pools}
    return out


def simulated(world: dict, rng, want: int = 4000, batch: int = 200_000, cap: int = 200) -> tuple[float, int]:
    """P(event | these reports) by playing the process and keeping the runs that give exactly these reports. It shares with
    ``reference`` only the description: the real rates are solved here from the two conditions (share of yes, distance)."""
    up, n = 0, 0
    new, p, pr = np.array(world["new"], bool), world["prior"], []
    for c, a, b in zip(world["kinds"], world["a"], world["b"]):
        pr.append(np.linalg.solve([[p, 1 - p], [1, -1]], [p * a + (1 - p) * b, UNIVERSE[world["family"]][c] * (a - b)]))
    pa, pb = np.array(pr).T
    for _ in range(cap):
        y = rng.random(batch) < world["prior"]
        keep = ((rng.random((batch, len(new))) < np.where(y[:, None], pa, pb)) == new).all(1)
        up, n = up + int(y[keep].sum()), n + int(keep.sum())
        if n >= want:
            break
    return up / max(n, 1), n


def calibration(p: np.ndarray, y: np.ndarray) -> dict:
    """z of the level, and of the slope of the residuals on the forecast's log-odds, if p is the truth."""
    v, x = p * (1 - p), logit(p)
    x = x - np.sum(v * x) / np.sum(v)
    return {"level_z": float(np.sum(y - p) / math.sqrt(np.sum(v))), "slope_z": float(np.sum(x * (y - p)) / math.sqrt(np.sum(v * x * x)))}


def plain_worlds(split: str, draw: int, n: int) -> list[dict]:
    """Plain draws of item-sized cases, no balancing of bins, described as items are."""
    out = []
    for i in range(n):
        rng = env.rng_for(VERSION, split, draw, "plain", i)
        w = draw_world("O2", int(rng.choice(SIZES)), rng)
        gold = w.pop("gold")
        out.append({"id": f"plain{i}", "world": w, "gold": gold, **describe(w)})
    return out


def learner_is_calibrated(draw: int, n: int = 1500, k: int = 10) -> dict:
    """E-code where its assumption is true: both numbers drawn from its own grid, k past cases, one new case. Its forecasts must be calibrated."""
    p, y = [], []
    for i in range(n):
        rng = env.rng_for(VERSION, draw, "learner", i)
        UNIVERSE["_"] = (float(rng.choice(G)), float(rng.choice(G)))
        pool = []
        for _ in range(k):
            w = draw_world("_", CASE_SIZE, rng)
            pool.append({"world": w, "gold": w["gold"]})
        w = draw_world("_", int(rng.choice(SIZES)), rng)
        p.append(ecode(w, pool_evidence(pool)))
        y.append(w["gold"]["outcome"])
    del UNIVERSE["_"]
    return calibration(np.clip(np.array(p), 1e-9, 1 - 1e-9), np.array(y))


def refused(f) -> bool:
    try:
        f()
    except SystemExit:
        return True
    return False


def keys(d: dict) -> dict:
    return {k: d[k] for k in ("prior", "kinds", "a", "b", "new")}


def check(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    draw = items[0]["draw"]
    res: dict = {}

    bins = np.bincount([it["bin"] for it in items], minlength=7)
    res["1 counts, types and listings"] = bool(
        len(items) == len(SIZES) * REPS and len({it["id"] for it in items}) == len(items)
        and all(abs(it["world"]["kinds"].count(0) - it["world"]["kinds"].count(1)) <= 1 and len(it["world"]["new"]) == it["cell"]["k"] for it in items)
        and all(x > z for it in items for x, z in zip(it["world"]["a"], it["world"]["b"]))
        and all(env.stated(x) == x for it in items for x in (*it["world"]["a"], *it["world"]["b"], it["world"]["prior"])))
    res["2 bins of the reference"] = bool(bins.min() >= len(items) // 7 - 2 and np.mean([it["bin_relaxed"] for it in items]) <= 0.05)

    again = draw_set("dev", draw)
    same = dump(again) == (OUT / a.name / "items.jsonl").read_text(encoding="utf-8")
    res["3 the build reproduces byte for byte, the reference to 1e-12"] = bool(same and all(abs(reference(it["world"]) - it["posterior"]) < 1e-12 for it in items))

    zs = []
    for it in items[:: max(1, len(items) // 12)][:12]:
        p, n = simulated(it["world"], env.rng_for(VERSION, "sim", it["id"]))
        zs.append((p - it["posterior"]) / math.sqrt(it["posterior"] * (1 - it["posterior"]) / n))
    res["4 the process, simulated, gives the reference (12 items, |z| < 3.5)"] = bool(max(map(abs, zs)) < 3.5)

    plain = plain_worlds("dev", CHECK_DRAW, 3000)
    cal = calibration(np.array([it["posterior"] for it in plain]), np.array([it["gold"]["outcome"] for it in plain]))
    learner = learner_is_calibrated(CHECK_DRAW)
    res["5 outcomes follow the reference, and E-code where its assumption holds (|z| < 3)"] = bool(max(abs(v) for c in (cal, learner) for v in c.values()) < 3)

    sep = separation(plain[:300], "dev", CHECK_DRAW)
    e = {k: v["removes_mean"] for k, v in sep["ecode"].items()}
    res["6a the face reader is far from the reference"] = bool(sep["readers"]["face"]["excess_brier"] >= 0.04 and sep["face_far"] >= 0.50)
    res["6b no single correction repairs it"] = bool(max(sep["corrections"][c]["removes"] for c in ("one_slope", "slope_and_level")) <= 0.10
                                                     and sep["readers"]["half"]["removes"] <= 0.10 and sep["readers"]["in_item"]["removes"] <= 0.10)
    res["6c past cases with their outcomes do"] = bool(e["true|20"] >= 0.60 and e["true|40"] >= 0.75)
    res["6d the lesson is in the outcomes"] = bool(max(e[f"masked|{k}"] for k in POOL_SIZES) <= 0.08
                                                  and max(e[f"{how}|{k}"] for how in ("exchanged", "turned") for k in (20, 40)) <= 0.0)
    lop = max(float(np.abs(ll - ll.T).max()) for i in range(POOLS) for ll in [pool_evidence(control(draw_pool("dev", CHECK_DRAW, i, 40), "masked"))])
    res["6e without outcomes the evidence is the same with the types exchanged (to 1e-9)"] = bool(lop < 1e-9)

    texts = 0
    ok = True
    for it in items:
        for form in FORMS:
            for dom in ren.DEV_DOMAINS:
                text = render(it, form, dom)
                got = parse(text, dom)
                texts += 1
                ok &= keys(got) == keys(it["world"]) and got["form"] == form and got["universe"] == (UNIVERSE["O2"] if form == "stated" else None)
                ok &= f"{it['posterior']:.2f}" not in text and "How it ended" not in text
    res["7 every item parses back, in both forms and four stories"] = bool(ok)
    ok = True
    for i in range(10):
        pool = draw_pool("dev", draw, i, 20)
        doms = [domain_of(ep) for ep in pool]
        for how in HOW:
            other = control(pool, how, env.rng_for(VERSION, "t", i, how))
            got = parse_experience(render_experience(other), doms)
            ok &= [{**keys(g), "y": g["outcome"]} for g in got] == [{**keys(ep["world"]), "y": ep["gold"]["outcome"]} for ep in other]
            ok &= all({**keys(o["world"]), "kinds": 0} == {**keys(p["world"]), "kinds": 0} for o, p in zip(other, pool))      # only types or outcomes change
            ok &= how == "relabelled" or all(o["world"]["kinds"] == p["world"]["kinds"] for o, p in zip(other, pool))
            ok &= how != "relabelled" or (sorted(c for o in other for c in o["world"]["kinds"]) == sorted(c for p in pool for c in p["world"]["kinds"])
                                          and all(o["gold"] == p["gold"] for o, p in zip(other, pool)))
            ok &= how != "exchanged" or sum(o["gold"]["outcome"] for o in other) == sum(p["gold"]["outcome"] for p in pool)
    res["8 pools parse back, and each control changes what it says and nothing else"] = bool(ok)
    res["9 held-out stories and the exchanged rule are refused"] = bool(
        all(refused(lambda dom=dom: render(items[0], "unstated", dom)) for dom in ren.HELD_OUT_DOMAINS)
        and refused(lambda: draw_set("dev", draw, 1, "O2r")) and refused(lambda: draw_pool("dev", draw, 0, 1, "O2r")))

    out = {"experiment": "EXP-0113", "version": VERSION, "name": a.name, "draw": draw, "pass": res, "all_pass": all(res.values()), "bins": bins.tolist(),
           "simulation_largest_z": float(max(map(abs, zs))), "masked_evidence_asymmetry": lop, "calibration": {"reference": cal, "ecode": learner}, "separation": sep,
           "texts": {"items_parsed": texts, "item_characters_longest": max(len(render(it, f, d)) for it in items for f in FORMS for d in ren.DEV_DOMAINS),
                     "experience_characters": {str(k): len(render_experience(draw_pool("dev", draw, 0, k))) for k in POOL_SIZES}}}
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print("[check]", "ALL PASS" if out["all_pass"] else "FAILED: " + "; ".join(k for k, v in res.items() if not v))


def build(a: argparse.Namespace) -> None:
    env.need_drive()
    text = dump(draw_set("dev", a.draw))
    (OUT / a.name).mkdir(parents=True, exist_ok=True)
    path = OUT / a.name / "items.jsonl"
    if path.exists() and path.read_text(encoding="utf-8") != text:
        sys.exit(f"{path} exists and differs; a build is never overwritten")
    path.write_text(text, encoding="utf-8")
    meta = {"experiment": "EXP-0113", "version": VERSION, "draw": a.draw, "items": text.count("\n"), "sha256_items": hashlib.sha256(text.encode()).hexdigest(),
            "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT / a.name / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))


def show(a: argparse.Namespace) -> None:
    if a.pool is not None:
        print(render_experience(control(draw_pool("dev", DRAW, a.pool, a.k), a.how, env.rng_for(VERSION, "show", a.pool))))
        return
    it = next(i for i in load(a.name) if i["id"] == a.id) if a.id else load(a.name)[0]
    print(render(it, a.form), "\n\n", {"posterior": it["posterior"], **it["rules"]})


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, f in (("build", build), ("check", check), ("show", show)):
        s = sub.add_parser(name)
        s.set_defaults(f=f)
        s.add_argument("--name", default="pilot")
        if name == "build":
            s.add_argument("--draw", type=int, default=DRAW)
        if name == "show":
            s.add_argument("--id")
            s.add_argument("--form", choices=FORMS, default="unstated")
            s.add_argument("--pool", type=int)
            s.add_argument("--k", type=int, default=5)
            s.add_argument("--how", choices=HOW, default="true")
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
