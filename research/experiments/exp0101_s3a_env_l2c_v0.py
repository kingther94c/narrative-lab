"""EXP-0101: a Level 2 universe with two kinds of source, the benchmark of S3's Experiment 03.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 5.3, 5.4 and 8 ("What
S3-a found, and what it changes": Experiment 03's benchmark is redrawn around the one gap that
can be learned). An engineering step with no hypothesis: no model, no network, nothing pulled.

EXP-0084's Level 2 worlds come from a universe of indifference: every rate uniform. That is also
what Claude Opus 5.5 assumes when an item does not say (EXP-0085, EXP-0087), so there the model's
default is the reference and nothing is left to learn. This universe has a regularity that holds
in every world and that no single item states. Sources are of two kinds (the texts say "types",
since "kinds" is taken by the two ways a case can end), and every source's line names its kind
with an invented word, the same word in every cover story.

  korin   never a dud. Each of its two rates is drawn from Beta(0.5, 0.5), which puts rates
          near 0 and near 1: its reports are sharp.
  velt    with probability 0.81 a dud, one rate for both kinds of case. Every rate of a velt
          source is drawn from Beta(6, 6), near one half: even a live one says little.

The share of cases that end in the event is uniform on (0, 1), as in EXP-0084. The process is
EXP-0084's: cases are independent draws, and given how a case ends the sources report
independently of one another.

Forecasts computed here, all before any model reply exists (AGENTS.md rule 8).

  reference   the posterior predictive under the universe above. Exact: Beta priors are conjugate,
              so a rate's predictive is (yes + alpha) / (cases + alpha + beta), mixed over "this
              source is a dud" with the weight its record gives, a ratio of Beta functions.
  default     the reader EXP-0085 and EXP-0087 measured: a uniform prior for every rate, even
              odds that any source is a dud, the kind of a source ignored.
  in_item     a reader who knows that the kinds may differ and not how: the exact forecast under
              an indifferent prior over each kind's two numbers (how concentrated its rates are,
              its share of duds), learned from the item's own sources and nothing else.
  E-code      the same reader given a pool of K past worlds, their records and how their new
              cases ended: an empirical-Bayes fit of each kind's two numbers by code. It is the
              bar an experience arm of Experiment 03 must beat; ``in_item`` is E-code at K = 0.
  oracle      the reader who knows the true numbers (under "gold", never rendered).
  and EXP-0084's rule forecasters: the base rate, naive Bayes on raw frequencies ("plugin"), on
  smoothed ones ("laplace"), vote counting, the strongest source alone, a ridge logistic
  regression.

Renderings (tallies only). ``unstated`` gives the kinds and not what they mean, and says that a
source may be a dud. ``stated`` gives the universe, one passage for each kind: the L-oracle of
Experiment 03. ``render_experience`` puts a pool of past worlds into words, each with its
record, the reports on its new case and how that case ended, to stand before an item. Two
placebos of a pool: the outcomes of the new cases exchanged between worlds (the plan's E-swap),
and the kinds dealt again over the pool's sources. The checks show that only the second takes
out what a pool teaches here: the lesson is in the records, not in how the new cases ended.
``parse`` recovers the record from an item's text and ``parse_experience`` from a pool's.

One item per cell (three record lengths, three sizes, ``reps`` replicates), accepted so that the
reference's log-odds fill seven bins from -3.5 to 3.5 evenly, looking at the record and the new
reports only. Records are short (6, 12 or 24 past cases, 3 to 8 sources), which is where a prior
still decides the forecast, and every record shows past cases that ended each way. Pool worlds
are plain draws of the universe with that one condition and no balancing of bins, so that what
a pool teaches about the kinds is not bent by the selection of items. The link between kind and
behaviour reversed ("C2r") is defined here and refused outside a holdout.

The registered checks (``check``) include the three numbers the universe is built for: how far
the default reader is from the reference, how little of that one slope on its log-odds removes,
and how much E-code removes with 5, 20 and 80 past worlds, against a pool whose kinds were dealt
again.

    conda run --no-capture-output -n nlab python research/experiments/exp0101_s3a_env_l2c_v0.py build --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0101_s3a_env_l2c_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0101_s3a_env_l2c_v0.py stats --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0101_s3a_env_l2c_v0.py show --name pilot --id ID --form unstated
    conda run --no-capture-output -n nlab python research/experiments/exp0101_s3a_env_l2c_v0.py show --pool 0 --k 5
"""

from __future__ import annotations

import argparse
import functools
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

VERSION = "l2c-v0"
OUT = env.DRIVE / "s3" / "exp0101"
DRAW = 20261204                      # the development draw of record
KINDS = ("korin", "velt")            # the descriptor words, the same in every cover story
# family -> for each kind (in the order of KINDS): the Beta(alpha, beta) every rate of such a
# source is drawn from, and the probability that such a source is a dud
UNIVERSE = {"C2": ((0.5, 0.5, 0.0), (6.0, 6.0, 0.81)),
            "C2r": ((6.0, 6.0, 0.81), (0.5, 0.5, 0.0))}   # the link reversed
FAMILIES = ("C2",)
HELD_OUT_FAMILIES = ("C2r",)
DEFAULT = (1.0, 1.0, 0.5)            # the default reader: uniform rates, even odds of a dud
LENGTHS = (6, 12, 24)                # past cases in the record: short, where a prior still matters
SIZES = {"small": (3, 4), "medium": (5, 6), "large": (7, 8)}
REPS = 12
MAX_TRIES = 20000
FORMS = ("stated", "unstated")
MIN_EACH = 1                         # a record holds at least this many past cases of each kind
TINY = 1e-9                          # a drawn rate is kept this far from 0 and 1
POOL_SIZES = (5, 20, 80)             # past worlds given to E-code in the checks
POOLS = 10                           # disjoint pools, as Experiment 03 plans
# E-code's grid over a kind's two numbers: Beta(s, s) for its rates, and its share of duds
S_GRID = np.exp(np.linspace(math.log(0.2), math.log(20.0), 41))
W_GRID = np.linspace(0.0, 0.98, 50)

KINDS_LINE = "Sources are of two types, {k0} and {k1}. The type is given in brackets after each source's name."
KNOWN = {
    "unstated": ("What was known before the record: nothing about the share or the rates, and nothing about what the two "
                 "types of source mean. A source's report may speak for the event or against it, and a source may be a dud, "
                 "with one single rate for both kinds of {case}."),
    "stated": ("What was known before the record: the share could have been any value from 0% to 100%, all equally likely. "
               "{first} {second} A source's report may speak for the event or against it."),
}
LIVE = ("A {kind} source is never a dud: it has two rates, each drawn independently from a Beta({al}, {be}) distribution, "
        "which favours rates {where}.")
DUD = ("A {kind} source is, with probability {w}, a dud: it has one single rate for both kinds of {case}. Otherwise it has "
       "two rates. Every rate of a {kind} source is drawn independently from a Beta({al}, {be}) distribution, which favours "
       "rates {where}. Which {kind} sources are duds is not stated.")
EXPERIENCE = ("Experience: {k} earlier worlds from the same universe, where the two types of source mean what they mean "
              "everywhere in it. Each is given with its record in tallies, the reports on its own new case, and how that "
              "case ended.")


# ---------------------------------------------------------------- drawing a world

def draw_world(family: str, n: int, size: str, rng) -> dict:
    """One world: the kinds, the record, the new reports, and under "gold" the outcome and the true numbers."""
    k = int(rng.choice(SIZES[size]))
    first = int(rng.integers(2))
    kinds = [int(v) for v in rng.permutation([(first + i) % 2 for i in range(k)])]   # the two kinds in equal number, or one apart
    share = float(rng.random())
    a, b, dud = [], [], []
    for c in kinds:
        al, be, w = UNIVERSE[family][c]
        d = bool(rng.random() < w)
        x = float(np.clip(rng.beta(al, be), TINY, 1 - TINY))
        z = float(np.clip(rng.beta(al, be), TINY, 1 - TINY))
        a.append(x)
        b.append(x if d else z)
        dud.append(d)
    outcomes = rng.random(n) < share
    reports = rng.random((n, k)) < np.where(outcomes[:, None], np.array(a), np.array(b))
    y = bool(rng.random() < share)
    new = rng.random(k) < np.array(a if y else b)
    return {"family": family, "kinds": kinds, "outcomes": [int(v) for v in outcomes],
            "reports": [[int(v) for v in row] for row in reports], "new": [int(v) for v in new],
            "gold": {"outcome": int(y), "share": share, "a": a, "b": b, "dud": dud}}


tallies = l2.tallies


# ---------------------------------------------------------------- the reference and the readers

def sig(x: float) -> float:
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))


def lbeta(a: float, b: float) -> float:
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def source(n1: int, n0: int, y1: int, y0: int, says: int, par: tuple) -> dict:
    """One source's new report under a reader who gives its rates Beta(alpha, beta) and its being a
    dud probability w: the weight on "dud" after the record, and the report's probability under each outcome."""
    al, be, w = par
    a, b = (y1 + al) / (n1 + al + be), (y0 + al) / (n0 + al + be)   # predictive of a yes, two free rates
    c = (y1 + y0 + al) / (n1 + n0 + al + be)                        # predictive of a yes, one rate
    p_dud = 0.0
    if w > 0:
        # log Bayes factor of "two rates" against "one rate", from the marginal likelihoods of the record
        log_bf = (lbeta(y1 + al, n1 - y1 + be) + lbeta(y0 + al, n0 - y0 + be)
                  - lbeta(y1 + y0 + al, n1 + n0 - y1 - y0 + be) - lbeta(al, be))
        p_dud = sig(math.log(w / (1 - w)) - log_bf)
    p1, p0 = p_dud * c + (1 - p_dud) * a, p_dud * c + (1 - p_dud) * b
    if not says:
        p1, p0 = 1 - p1, 1 - p0
    return {"p_dud": p_dud, "p1": p1, "p0": p0, "llr": math.log(p1 / p0)}


def pars_of(world: dict, reader=None) -> list[tuple]:
    """Each source's three numbers under a reader: the universe's by kind (None), one triple for
    every source, or a pair of triples by kind."""
    if reader is None:
        reader = UNIVERSE[world["family"]]
    return [reader if len(reader) == 3 and not isinstance(reader[0], tuple) else reader[c] for c in world["kinds"]]


def forecast(t: dict, new: list[int], pars: list[tuple]) -> float:
    """The posterior predictive probability of the event in the new case, each source read with its own three numbers."""
    lo = math.log((t["n1"] + 1) / (t["n0"] + 1))
    lo += sum(source(t["n1"], t["n0"], y1, y0, s, p)["llr"] for y1, y0, s, p in zip(t["y1"], t["y0"], new, pars))
    return sig(lo)


def reference(world: dict, reader=None) -> float:
    return forecast(tallies(world), world["new"], pars_of(world, reader))


def oracle(world: dict) -> float:
    """The forecast of a reader who knows the true numbers (a second reference; uses gold)."""
    g = world["gold"]
    lo = env.logit(g["share"])
    for a, b, s in zip(g["a"], g["b"], world["new"]):
        lo += math.log(a / b) if s else math.log((1 - a) / (1 - b))
    return sig(lo)


# ---------------------------------------------------------------- E-code: a kind's two numbers learned by code

@functools.lru_cache(maxsize=None)
def _lg(k: int, twice: bool) -> np.ndarray:
    """lgamma(k + s), or lgamma(k + 2s), for every s of the grid."""
    return np.array([math.lgamma(k + (2 * s if twice else s)) for s in S_GRID])


with np.errstate(divide="ignore"):
    LOG_W, LOG_1W = np.log(W_GRID)[None, :], np.log(1 - W_GRID)[None, :]


def log_m(y: int, n: int) -> np.ndarray:
    """The log marginal likelihood of y yes in n cases under one Beta(s, s) rate, for every s of the grid."""
    return _lg(y, False) + _lg(n - y, False) - _lg(n, True) - (2 * _lg(0, False) - _lg(0, True))


def evidence(n1: int, n0: int, y1: int, y0: int) -> np.ndarray:
    """log P(a source's tallies | its kind's two numbers), on the grid (s by w)."""
    free, dud = log_m(y1, n1) + log_m(y0, n0), log_m(y1 + y0, n1 + n0)
    return np.logaddexp(LOG_W + dud[:, None], LOG_1W + free[:, None])


def joint(n1: int, n0: int, y1: int, y0: int, says: int, y: int) -> np.ndarray:
    """log P(a source's tallies and its new report | the new case ends y, its kind's two numbers), on the grid."""
    free, dud = log_m(y1, n1) + log_m(y0, n0), log_m(y1 + y0, n1 + n0)
    rate = (y1 + S_GRID) / (n1 + 2 * S_GRID) if y else (y0 + S_GRID) / (n0 + 2 * S_GRID)
    both = (y1 + y0 + S_GRID) / (n1 + n0 + 2 * S_GRID)
    pf, pd = (rate, both) if says else (1 - rate, 1 - both)
    return np.logaddexp(LOG_W + (dud + np.log(pd))[:, None], LOG_1W + (free + np.log(pf))[:, None])


def lse(x: np.ndarray) -> float:
    m = float(x.max())
    return m + math.log(float(np.exp(x - m).sum()))


def pool_evidence(pool: list[dict]) -> list[np.ndarray]:
    """What a pool of past worlds says about each kind's two numbers: the summed log-evidence of
    its sources, each record with the world's own new case added now that its outcome is known."""
    ll = [np.zeros((len(S_GRID), len(W_GRID))), np.zeros((len(S_GRID), len(W_GRID)))]
    for ep in pool:
        w, y = ep["world"], ep["gold"]["outcome"]
        t = tallies(w)
        for y1, y0, s, c in zip(t["y1"], t["y0"], w["new"], w["kinds"]):
            ll[c] = ll[c] + evidence(t["n1"] + y, t["n0"] + 1 - y, y1 + s * y, y0 + s * (1 - y))
    return ll


def ecode(world: dict, pool_ll: list[np.ndarray] | None = None) -> float:
    """The exact forecast of a reader who is indifferent over each kind's two numbers (the grid,
    equal weights), has seen a pool of past worlds (or none), and reads the item's own record."""
    t = tallies(world)
    lo = math.log((t["n1"] + 1) / (t["n0"] + 1))
    for c in (0, 1):
        mine = [(y1, y0, s) for y1, y0, s, k in zip(t["y1"], t["y0"], world["new"], world["kinds"]) if k == c]
        if not mine:
            continue
        up = down = pool_ll[c] if pool_ll is not None else 0.0
        for y1, y0, s in mine:   # the kind's sources share its two numbers, so they are summed over together
            up = up + joint(t["n1"], t["n0"], y1, y0, s, 1)
            down = down + joint(t["n1"], t["n0"], y1, y0, s, 0)
        lo += lse(up) - lse(down)
    return sig(lo)


def fitted(pool_ll: list[np.ndarray]) -> list[dict]:
    """The most likely two numbers of each kind after a pool: what a skill written from it could say."""
    out = []
    for ll in pool_ll:
        i, j = np.unravel_index(int(np.argmax(ll)), ll.shape)
        out.append({"s": round(float(S_GRID[i]), 3), "w": round(float(W_GRID[j]), 3)})
    return out


# ---------------------------------------------------------------- describing a world

def log_odds(world: dict) -> float:
    return env.logit(reference(world))


def describe(world: dict) -> dict:
    """Reference, the terms of the response-function regression, and the rule forecasters."""
    t = tallies(world)
    n, k = t["n1"] + t["n0"], len(world["new"])
    rows = list(zip(t["y1"], t["y0"], world["new"], world["kinds"]))
    ref = [source(t["n1"], t["n0"], y1, y0, s, UNIVERSE[world["family"]][c]) for y1, y0, s, c in rows]
    dfl = [source(t["n1"], t["n0"], y1, y0, s, DEFAULT) for y1, y0, s, c in rows]
    old = [l2.source_terms(t["n1"], t["n0"], y1, y0, s, 0.0) for y1, y0, s, c in rows]   # smoothed and raw naive Bayes
    base = math.log((t["n1"] + 1) / (t["n0"] + 1))
    by = lambda rows_, key: [sum(e[key] for e, c in zip(rows_, world["kinds"]) if c == kind) for kind in (0, 1)]  # noqa: E731
    true_k, dflt_k = by(ref, "llr"), by(dfl, "llr")
    lap, raw = sum(e["llr_laplace"] for e in old), sum(e["llr_plugin"] for e in old)
    raw_base = math.log(min(max(t["n1"] / n, 0.001), 0.999) / min(max(t["n0"] / n, 0.001), 0.999))
    votes = sum((e["llr_laplace"] > 0) - (e["llr_laplace"] < 0) for e in old)
    strongest = max((e["llr_laplace"] for e in old), key=abs)
    post = sig(base + sum(true_k))
    return {
        "posterior": post, "log_odds": base + sum(true_k), "tallies": t,
        "terms": {"base_logit": base, "llr_true": sum(true_k), "llr_default": sum(dflt_k), "llr_laplace": lap, "llr_plugin": raw,
                  "llr_true_by_kind": true_k, "llr_default_by_kind": dflt_k,
                  "gap_by_kind": [d - r for d, r in zip(dflt_k, true_k)],      # what the default reader adds to the reference
                  "votes": votes, "n_cases": n, "n_sources": k, "n_by_kind": [world["kinds"].count(0), world["kinds"].count(1)],
                  "p_dud": [round(e["p_dud"], 6) for e in ref]},
        "rules": {"base_rate": sig(base), "plugin": sig(raw_base + raw), "laplace": sig(base + lap), "default": sig(base + sum(dflt_k)),
                  "in_item": ecode(world), "votes": sig(base + env.VOTE_STEP * votes), "strongest": sig(base + strongest),
                  "logistic": l2.ridge_logistic(world)},
        "ops": 1 + 2 * k,     # difficulty: tallies the exact solution needs from the record
    }


# ---------------------------------------------------------------- drawing a set, and pools

def both_kinds_of_case(world: dict) -> bool:
    """A record must show past cases that ended each way (it is read off the record alone)."""
    n1 = sum(world["outcomes"])
    return min(n1, len(world["outcomes"]) - n1) >= MIN_EACH


def draw_family(split: str, draw: int, family: str, reps: int) -> list[dict]:
    """One family's items, one per cell (record length, size, replicate), bins balanced over the family."""
    if family in HELD_OUT_FAMILIES and split != "holdout":
        sys.exit(f"family {family} is held out; only a confirmatory run may draw it")
    cells = [(n, size, rep) for n in LENGTHS for size in SIZES for rep in range(reps)]
    order = env.rng_for(VERSION, split, draw, family, "order").permutation(len(cells))
    counts = [0] * 7
    items = {}
    for c in order:
        n, size, rep = cells[int(c)]
        for attempt in range(MAX_TRIES):
            world = draw_world(family, n, size, env.rng_for(VERSION, split, draw, family, n, size, rep, attempt))
            b = env.bin_of(log_odds(world)) if both_kinds_of_case(world) else None
            if b is not None and counts[b] - min(counts) <= env.slack(attempt):
                break
        else:
            sys.exit(f"no world accepted for {family} {n} {size} {rep}")
        counts[b] += 1
        d = describe(world)
        gold = world.pop("gold")
        gold["oracle"] = oracle({**world, "gold": gold})
        items[int(c)] = {"id": f"s3{VERSION}-{split}-{draw}-{family}-n{n:03d}{size[0]}{rep:02d}",
                         "version": VERSION, "level": 2, "split": split, "draw": draw, "family": family,
                         "cell": {"n": n, "size": size, "rep": rep}, "attempt": attempt, "bin": b,
                         "bin_relaxed": env.slack(attempt) > 2, "world": world, **d, "gold": gold}
    return [items[c] for c in range(len(cells))]


def draw_set(split: str, draw: int, reps: int = REPS, families=FAMILIES) -> list[dict]:
    return [it for f in families for it in draw_family(split, draw, f, reps)]


def draw_pool(split: str, draw: int, index: int, k: int, family: str = "C2") -> list[dict]:
    """Pool ``index``: k past worlds of the universe, plain draws with no balancing of bins, each
    of a record length and size taken at random from the items' grid; only a record without past
    cases of both kinds is drawn again. A smaller k is a prefix of a larger."""
    if family in HELD_OUT_FAMILIES and split != "holdout":
        sys.exit(f"family {family} is held out; only a confirmatory run may draw it")
    cells = [(n, size) for n in LENGTHS for size in SIZES]
    out = []
    for i in range(k):
        for attempt in range(MAX_TRIES):       # the first draw whose record shows both kinds of past case
            rng = env.rng_for(VERSION, split, draw, family, "pool", index, i, attempt)
            n, size = cells[int(rng.integers(len(cells)))]
            world = draw_world(family, n, size, rng)
            if both_kinds_of_case(world):
                break
        gold = world.pop("gold")
        out.append({"id": f"s3{VERSION}-{split}-{draw}-{family}-p{index:02d}e{i:03d}", "world": world, "gold": gold})
    return out


def placebo(pool: list[dict], how: str, rng) -> list[dict]:
    """A pool with what it could teach taken out. "swapped": every world shows the outcome of
    another world's new case (the records stay). "relabelled": the kinds are dealt again over all
    the pool's sources (records and outcomes stay), so that a kind's name says nothing."""
    if how == "true":
        return pool
    out = [{"id": ep["id"], "world": {**ep["world"], "kinds": list(ep["world"]["kinds"])}, "gold": dict(ep["gold"])} for ep in pool]
    if how == "swapped":
        order = [int(i) for i in rng.permutation(len(out))]
        for i, j in zip(order, order[1:] + order[:1]):     # one cycle through all the worlds
            out[i]["gold"]["outcome"] = pool[j]["gold"]["outcome"]
    elif how == "relabelled":
        kinds = [c for ep in pool for c in ep["world"]["kinds"]]
        dealt = iter(int(c) for c in rng.permutation(kinds))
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

domain_of = l2.domain_of
name_table = l2.name_table


def num(x: float) -> str:
    return f"{x:g}"


def where(al: float, be: float) -> str:
    return "near 0% and near 100%" if max(al, be) < 1 else "near 50%" if min(al, be) > 1 else "anywhere from 0% to 100% alike"


def kind_sentence(kind: str, par: tuple, case: str) -> str:
    al, be, w = par
    text = LIVE if w == 0 else DUD
    return text.format(kind=kind, al=num(al), be=num(be), w=ren.pct(w), case=case, where=where(al, be))


def source_line(name: str, kind: str, y1: int, y0: int, c: dict, v: dict) -> str:
    return (f"  {ren.cap(name)} ({kind}) {v['said_yes']} in {y1} of the {c['n1']} that {v['ended_yes']} and in {y0} of the "
            f"{c['n0']} that {v['ended_no']}.")


def render(item: dict, form: str = "unstated", domain: str | None = None, split: str = "dev") -> str:
    """An item in words, the record in tallies. The outcome, the true numbers and the reference are never read here."""
    domain = domain or domain_of(item)
    if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    d, v, world, t = ren.DOMAINS[domain], l2.WORDS[domain], item["world"], name_table(item, domain)
    fill = lambda s: s.format(place=t["place"], unit=t["unit"])  # noqa: E731
    yes, no = d["words"]
    ended_yes_s = {"ended in a failure": "end in a failure", "were confirmed to have the syndrome": "are confirmed to have the syndrome",
                   "ended in a win": "end in a win", "ended with the charter passed": "end with the charter passed",
                   "ended above the range": "end above the range", "came in above the threshold": "come in above the threshold"}[v["ended_yes"]]
    pars = UNIVERSE[world["family"]]
    known = KNOWN[form].format(case=v["case"], first=kind_sentence(KINDS[0], pars[0], v["case"]), second=kind_sentence(KINDS[1], pars[1], v["case"]))
    c = tallies(world)
    lines = [fill(d["setting"]), f"- Event: {fill(d['event'])}.",
             "- " + l2.PROCESS.format(case=v["case"], cases=v["cases"], ended_yes_s=ended_yes_s, says_yes=d["says_yes"],
                                      yes_cases=d["yes_cases"], no_cases=d["no_cases"]),
             "- " + KINDS_LINE.format(k0=KINDS[0], k1=KINDS[1]), "- " + known,
             f"- Record of {len(world['outcomes'])} past {v['cases']}, in tallies: {c['n1']} {v['ended_yes']} and {c['n0']} {v['ended_no']}."]
    lines += [source_line(name, KINDS[k], y1, y0, c, v) for name, k, y1, y0 in zip(t["names"], world["kinds"], c["y1"], c["y0"])]
    now = "; ".join(f"{name}: {yes if s else no}" for name, s in zip(t["names"], world["new"]))
    lines.append(f"- {v['now']}, whose outcome is not yet known: {now}.")
    lines.append(f"- Question: what is the probability that {fill(d['event'])}?")
    return "\n".join(lines)


SOURCE = re.compile(r"^  (.+) \((\w+)\) .+? in (\d+) of the (\d+) that .+ and in (\d+) of the (\d+) that ")


def parse(text: str, domain: str) -> dict:
    """What an item's text states: the kinds, the tallies, the new reports, and the universe if it is given."""
    yes, _ = ren.DOMAINS[domain]["words"]
    lines = text.split("\n")
    known = lines[4]
    out: dict = {"form": "stated" if "equally likely" in known else "unstated", "universe": None}
    if out["form"] == "stated":
        found = {}
        for kind in KINDS:
            sent = known[known.index(f"A {kind} source is"):]
            w = re.match(rf"A {kind} source is, with probability (\d+)%", sent)
            al, be = re.search(r"Beta\(([\d.]+), ([\d.]+)\)", sent).groups()
            found[kind] = (float(al), float(be), int(w.group(1)) / 100 if w else 0.0)
        out["universe"] = tuple(found[kind] for kind in KINDS)
    n1, n0 = (int(x) for x in re.search(r"in tallies: (\d+) .+ and (\d+) ", lines[5]).groups())
    rows = [SOURCE.match(ln).groups() for ln in lines[6:-2]]
    assert all(int(r[3]) == n1 and int(r[5]) == n0 for r in rows)
    out["kinds"] = [KINDS.index(r[1]) for r in rows]
    out["tallies"] = {"n1": n1, "n0": n0, "y1": [int(r[2]) for r in rows], "y0": [int(r[4]) for r in rows]}
    now = lines[-2].split(": ", 1)[1].rstrip(".")
    out["new"] = [int(part.rsplit(": ", 1)[1] == yes) for part in now.split("; ")]
    return out


def render_experience(pool: list[dict], split: str = "dev") -> str:
    """A pool of past worlds as text to stand before an item: each world's record in tallies, the
    reports on its own new case, and how that case ended. Each world has the cover story its id gives it."""
    blocks = [EXPERIENCE.format(k=len(pool))]
    for i, ep in enumerate(pool, 1):
        domain = domain_of(ep)
        if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
            sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
        d, v, world, t = ren.DOMAINS[domain], l2.WORDS[domain], ep["world"], name_table(ep, domain)
        yes, no = d["words"]
        c = tallies(world)
        lines = [f"Earlier world {i}. {d['setting'].format(place=t['place'], unit=t['unit'])} Record of {len(world['outcomes'])} past "
                 f"{v['cases']}, in tallies: {c['n1']} {v['ended_yes']} and {c['n0']} {v['ended_no']}."]
        lines += [source_line(name, KINDS[k], y1, y0, c, v) for name, k, y1, y0 in zip(t["names"], world["kinds"], c["y1"], c["y0"])]
        lines.append("  Its new " + v["case"] + ": " + "; ".join(f"{name}: {yes if s else no}" for name, s in zip(t["names"], world["new"])) + ".")
        lines.append(f"  How it ended: {v['out'][0] if ep['gold']['outcome'] else v['out'][1]}.")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


def parse_experience(text: str, domains: list[str]) -> list[dict]:
    """What an experience text states, world by world (the cover story of each is given, as its id gives it)."""
    out = []
    worlds = re.split(r"\nEarlier world \d+\. ", text)[1:]
    for body, domain in zip(worlds, domains):
        d, v = ren.DOMAINS[domain], l2.WORDS[domain]
        lines = body.split("\n")
        n1, n0 = (int(x) for x in re.search(r"in tallies: (\d+) .+ and (\d+) ", lines[0]).groups())
        rows = [SOURCE.match(ln).groups() for ln in lines[1:-2]]
        new = [int(part.rsplit(": ", 1)[1] == d["words"][0]) for part in lines[-2].split(": ", 1)[1].rstrip(".").split("; ")]
        out.append({"kinds": [KINDS.index(r[1]) for r in rows], "new": new, "outcome": int(lines[-1].split(": ", 1)[1].rstrip(".") == v["out"][0]),
                    "tallies": {"n1": n1, "n0": n0, "y1": [int(r[2]) for r in rows], "y0": [int(r[4]) for r in rows]}})
    return out


# ---------------------------------------------------------------- checks

def by_grid(world: dict, points: int = 200_000) -> float:
    """P(event | record, new reports) by integrating the likelihood numerically over every unknown
    number, with no Beta function and no posterior mean. With x = sin(u)^2 the integrand of a rate
    stays bounded where its Beta(0.5, 0.5) prior is not; midpoint rule in u, in logs."""
    t, pars = tallies(world), pars_of(world)
    u = (np.arange(points) + 0.5) / points * (math.pi / 2)
    ls, lc = np.log(np.sin(u)), np.log(np.cos(u))

    def area(i: float, j: float) -> float:
        """The log of the integral of x^i (1-x)^j over (0, 1), for i and j above -1."""
        v = (2 * i + 1) * ls + (2 * j + 1) * lc
        return float(v.max() + math.log(np.exp(v - v.max()).mean()) + math.log(math.pi))

    n1, n0 = t["n1"], t["n0"]
    up, down = area(n1 + 1, n0), area(n1, n0 + 1)            # the share, with the new case ending either way
    for y1, y0, s, (al, be, w) in zip(t["y1"], t["y0"], world["new"], pars):
        z = area(al - 1, be - 1)                             # the prior's own normalising integral
        free1 = area(y1 + s + al - 1, n1 - y1 + 1 - s + be - 1) + area(y0 + al - 1, n0 - y0 + be - 1) - 2 * z
        free0 = area(y1 + al - 1, n1 - y1 + be - 1) + area(y0 + s + al - 1, n0 - y0 + 1 - s + be - 1) - 2 * z
        if w > 0:
            dud = math.log(w) + area(y1 + y0 + s + al - 1, n1 + n0 - y1 - y0 + 1 - s + be - 1) - z
            free1, free0 = np.logaddexp(dud, math.log(1 - w) + free1), np.logaddexp(dud, math.log(1 - w) + free0)
        up, down = up + float(free1), down + float(free0)
    return sig(up - down)


def importance(world: dict, rng, draws: int = 200_000, batches: int = 20) -> tuple[float, float]:
    """P(event | record, new reports) by weighting draws of the universe with the likelihood: a
    derivation that shares nothing with ``reference`` but the description of the universe."""
    t, new, pars = tallies(world), np.array(world["new"], bool), pars_of(world)
    y1, y0 = np.array(t["y1"]), np.array(t["y0"])
    al, be, w = (np.array([p[i] for p in pars]) for i in range(3))
    est = []
    for _ in range(batches):
        share = rng.random(draws)
        a = np.clip(rng.beta(al, be, (draws, len(new))), TINY, 1 - TINY)
        b = np.where(rng.random((draws, len(new))) < w, a, np.clip(rng.beta(al, be, (draws, len(new))), TINY, 1 - TINY))
        log_l = (t["n1"] * np.log(share) + t["n0"] * np.log1p(-share)
                 + (y1 * np.log(a) + (t["n1"] - y1) * np.log1p(-a) + y0 * np.log(b) + (t["n0"] - y0) * np.log1p(-b)).sum(1))
        like = np.exp(log_l - log_l.max())
        est.append(((like * share * np.where(new, a, 1 - a).prod(1)).sum(), (like * (1 - share) * np.where(new, b, 1 - b).prod(1)).sum(), log_l.max()))
    top = max(e[2] for e in est)
    ups = np.array([e[0] * math.exp(e[2] - top) for e in est])
    downs = np.array([e[1] * math.exp(e[2] - top) for e in est])
    p = ups.sum() / (ups.sum() + downs.sum())
    jk = np.array([(ups.sum() - u) / (ups.sum() - u + downs.sum() - dn) for u, dn in zip(ups, downs)])   # jackknife over batches
    se = math.sqrt((batches - 1) / batches * float(((jk - jk.mean()) ** 2).sum()))
    return float(p), se


def excess(p, q) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(q)) ** 2))


def lo_gap(p, q) -> float:
    p, q = np.clip(np.asarray(p), 0.001, 0.999), np.asarray(q)
    return float(np.mean(np.abs(np.log(p / (1 - p)) - np.log(q / (1 - q)))))


def one_slope(items: list[dict]) -> dict:
    """The most that a correction of the default reader's log-odds could remove, fitted on the
    same items it is scored on: one slope on its evidence, one slope and a level on its log-odds,
    and for comparison a slope for each kind's evidence."""
    q = np.array([it["posterior"] for it in items])
    base = np.array([it["terms"]["base_logit"] for it in items])
    ev = np.array([it["terms"]["llr_default_by_kind"] for it in items])
    s = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
    slopes = np.linspace(0.0, 2.0, 201)
    on_evidence = min((excess(s(base + b * ev.sum(1)), q), float(b)) for b in slopes)
    whole = min((excess(s(a + b * (base + ev.sum(1))), q), float(b), float(a)) for b in slopes[::4] for a in np.linspace(-0.5, 0.5, 21))
    grid = np.linspace(0.0, 3.0, 61)
    by_kind = min((excess(s(base + b0 * ev[:, 0] + b1 * ev[:, 1]), q), float(b0), float(b1)) for b0 in grid for b1 in grid)
    return {"slope_on_evidence": {"left": round(on_evidence[0], 5), "slope": round(on_evidence[1], 2)},
            "slope_and_level_on_log_odds": {"left": round(whole[0], 5), "slope": round(whole[1], 2), "level": round(whole[2], 2)},
            "a_slope_for_each_kind": {"left": round(by_kind[0], 5), KINDS[0]: round(by_kind[1], 2), KINDS[1]: round(by_kind[2], 2)}}


def separation(items: list[dict], split: str, draw: int, pools: int = POOLS, sizes=POOL_SIZES) -> dict:
    """How far the default reader is from the reference, by record length; how much of that a
    slope removes; and how much E-code removes with pools of past worlds, true and placebo."""
    out: dict = {}
    groups = {"all": items, **{f"N={n}": [it for it in items if it["cell"]["n"] == n] for n in LENGTHS}}
    # every item's E-code forecast, by pool size and pool, for the true pools and the two placebos
    e: dict = {}
    for kind_of_pool in ("true", "swapped", "relabelled"):
        for k in sizes:
            if kind_of_pool != "true" and k != sizes[-1] and k != sizes[1]:
                continue
            rows = []
            for index in range(pools):
                pool = placebo(draw_pool(split, draw, index, k), kind_of_pool, env.rng_for(VERSION, split, draw, "placebo", kind_of_pool, index, k))
                ll = pool_evidence(pool)
                rows.append([ecode({**it["world"]}, ll) for it in items])
            e[(kind_of_pool, k)] = np.array(rows)          # pools by items
    pos = {it["id"]: i for i, it in enumerate(items)}
    for name, sub in groups.items():
        if not sub:
            continue
        idx = [pos[it["id"]] for it in sub]
        q = np.array([it["posterior"] for it in sub])
        rule = lambda r: np.array([it["rules"][r] for it in sub])  # noqa: E731
        gap = excess(rule("default"), q)
        row = {"n": len(sub), "irreducible_brier": round(float(np.mean(q * (1 - q))), 4),
               "default": {"excess_brier": round(gap, 5), "far": round(float(np.mean(np.abs(rule("default") - q) > 0.10)), 3),
                           "mean_abs_logodds": round(lo_gap(rule("default"), q), 4)},
               "laplace": {"excess_brier": round(excess(rule("laplace"), q), 5)},
               "in_item": {"excess_brier": round(excess(rule("in_item"), q), 5), "removes": round(1 - excess(rule("in_item"), q) / gap, 3)}}
        fit = one_slope(sub)
        row["one_slope"] = {**fit, "removes_at_most": round(1 - min(fit["slope_on_evidence"]["left"], fit["slope_and_level_on_log_odds"]["left"]) / gap, 3),
                            "a_slope_for_each_kind_removes": round(1 - fit["a_slope_for_each_kind"]["left"] / gap, 3)}
        row["e_code"] = {}
        for (kind_of_pool, k), arr in e.items():
            left = [excess(arr[p, idx], q) for p in range(arr.shape[0])]
            row["e_code"][f"{kind_of_pool} K={k}"] = {"excess_brier": round(float(np.mean(left)), 5), "removes": round(1 - float(np.mean(left)) / gap, 3),
                                                      "removes_least_and_most_over_pools": [round(1 - max(left) / gap, 3), round(1 - min(left) / gap, 3)]}
        out[name] = row
    out["fitted_by_pool"] = {f"K={k}": [fitted(pool_evidence(draw_pool(split, draw, index, k))) for index in range(pools)] for k in sizes}
    return out


def stats_table(items: list[dict]) -> dict:
    table = {}
    for f in FAMILIES:
        for n in LENGTHS:
            sub = [it for it in items if it["family"] == f and it["cell"]["n"] == n]
            if not sub:
                continue
            post = np.array([it["posterior"] for it in sub])
            row = {"n": len(sub), "irreducible_brier": round(float(np.mean(post * (1 - post))), 4),
                   "oracle_excess": round(excess([it["gold"]["oracle"] for it in sub], post), 4)}
            for rule in ("default", "in_item", "base_rate", "plugin", "laplace", "votes", "strongest", "logistic"):
                r = np.clip(np.array([it["rules"][rule] for it in sub]), 0.001, 0.999)
                row[rule] = {"excess_brier": round(excess(r, post), 4), "far": round(float(np.mean(np.abs(r - post) > 0.10)), 3)}
            table[f"{f} N={n}"] = row
    return table


def check(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    reps = len(items) // (len(FAMILIES) * len(LENGTHS) * len(SIZES))
    out: dict = {"name": a.name, "version": VERSION, "conditions": {}}

    def cond(key: str, ok: bool, detail) -> None:
        out["conditions"][key] = {"pass": bool(ok), "detail": detail}
        print(f"[check] {'PASS' if ok else 'FAIL'} {key}: {detail}", flush=True)

    # 1. counts, and the kinds in equal number or one apart
    per = {f: sum(it["family"] == f for it in items) for f in FAMILIES}
    even = all(abs(it["terms"]["n_by_kind"][0] - it["terms"]["n_by_kind"][1]) <= 1 for it in items)
    both = all(min(it["tallies"]["n1"], it["tallies"]["n0"]) >= MIN_EACH for it in items)
    cond("1 counts", all(v == len(LENGTHS) * len(SIZES) * reps for v in per.values()) and even and both,
         {**per, "kinds_one_apart_at_most": even, "past_cases_of_both_kinds": both})
    # 2. bins filled, few relaxed
    bins = {f: [sum(it["family"] == f and it["bin"] == b for it in items) for b in range(7)] for f in FAMILIES}
    relaxed = sum(it["bin_relaxed"] for it in items)
    floor = (len(LENGTHS) * len(SIZES) * reps) // 7 - 2
    cond("2 bins", all(min(v) >= floor for v in bins.values()) and relaxed <= 0.05 * len(items), {"per_family": bins, "floor": floor, "relaxed": relaxed})
    # 3. the one stated probability is not round
    stated = [p[2] for f in FAMILIES for p in UNIVERSE[f] if p[2] > 0]
    cond("3 no round number", all(env.stated(w) == w for w in stated), {"dud_shares": stated})
    # 4. the stored reference is recomputed, and the build is reproducible
    worst = max(abs(reference(it["world"]) - it["posterior"]) for it in items)
    again = dump(draw_set(items[0]["split"], items[0]["draw"], reps))
    same = hashlib.sha256(again.encode()).hexdigest() == hashlib.sha256(dump(items).encode()).hexdigest()
    # the default reader is EXP-0084's reference at a dud share of one half, which is what EXP-0085 and EXP-0087 measured
    old = max(abs(it["rules"]["default"] - l2.reference(it["tallies"], it["world"]["new"], DEFAULT[2])) for it in items)
    cond("4 recomputed and reproducible", worst < 1e-12 and same and old < 1e-12,
         {"max_abs_difference": worst, "rebuild_identical": same, "default_reader_against_exp0084_at_one_half": old})
    # 5. the reference against two other derivations: numerical integration on every item, and
    #    importance sampling from the universe on the shortest records with few sources
    gap = max(abs(by_grid(it["world"]) - it["posterior"]) for it in items)
    rng = env.rng_for(VERSION, "check", a.name)
    rows, bad = [], 0
    small = sorted((it for it in items if it["cell"]["n"] == LENGTHS[0] and it["cell"]["size"] == "small"), key=lambda it: it["id"])[:12]
    for it in small:
        p, se = importance(it["world"], rng)
        z = (p - it["posterior"]) / se if se > 0 else float("inf")
        bad += (abs(z) > 4 and abs(p - it["posterior"]) > 0.002) or se > 0.02
        rows.append({"id": it["id"], "reference": round(it["posterior"], 5), "sampled": round(p, 5), "se": round(se, 5), "z": round(z, 2)})
    cond("5 two other derivations", gap < 1e-8 and bad == 0 and len(rows) >= 8,
         {"grid_max_abs_difference": gap, "sampled_items": len(rows), "sampled_failed": int(bad),
          "largest_abs_z": max(abs(r["z"]) for r in rows), "largest_se": max(r["se"] for r in rows),
          "largest_abs_difference": round(max(abs(r["sampled"] - r["reference"]) for r in rows), 5)})
    out["importance"] = rows
    # 6. outcomes of accepted items are draws from the reference: level and slope (and the default reader's, for the record)
    big = draw_set("check", items[0]["draw"], a.calibration_reps)
    cal = {}
    for name in ("reference", "default"):
        p = np.clip(np.array([it["posterior"] if name == "reference" else it["rules"]["default"] for it in big]), 0.001, 0.999)
        y = np.array([it["gold"]["outcome"] for it in big])
        lo = np.log(p / (1 - p))
        cal[name] = {"n": len(big), "level_z": round(float((y - p).sum() / math.sqrt((p * (1 - p)).sum())), 2),
                     "slope_z": round(float(((y - p) * lo).sum() / math.sqrt((p * (1 - p) * lo ** 2).sum())), 2)}
    cond("6 outcomes follow the reference", abs(cal["reference"]["level_z"]) < 3 and abs(cal["reference"]["slope_z"]) < 3, cal)
    # 7. the universe leaves the default reader something to learn, which a slope does not repair and a pool of past worlds does
    sep = separation(big, "check", items[0]["draw"])
    short, every = sep[f"N={LENGTHS[0]}"], sep["all"]
    brief = {"default_excess_brier_shortest": short["default"]["excess_brier"], "default_far_shortest": short["default"]["far"],
             "default_excess_brier_all": every["default"]["excess_brier"], "default_mean_abs_logodds_all": every["default"]["mean_abs_logodds"],
             "one_slope_removes_at_most": every["one_slope"]["removes_at_most"],
             "a_slope_for_each_kind_removes": every["one_slope"]["a_slope_for_each_kind_removes"],
             "e_code_removes": {k: v["removes"] for k, v in every["e_code"].items()}, "in_item_removes": every["in_item"]["removes"]}
    cond("7 separation", short["default"]["excess_brier"] >= a.min_gap and every["default"]["excess_brier"] >= a.min_gap_all
         and short["default"]["far"] >= a.min_far and every["one_slope"]["removes_at_most"] <= a.max_slope
         and every["e_code"][f"true K={POOL_SIZES[-1]}"]["removes"] >= a.min_ecode
         and every["e_code"][f"true K={POOL_SIZES[0]}"]["removes"] >= a.min_ecode_small
         and every["e_code"][f"relabelled K={POOL_SIZES[-1]}"]["removes"] <= a.max_placebo, brief)
    out["separation_check_draw"] = sep
    out["stats_check_draw"] = stats_table(big)
    # 8. every rendering parses back to the record, in both forms and every development cover story
    texts, failed, leaks, longest = 0, [], 0, 0
    for it in items:
        blind = {"id": it["id"], "world": it["world"]}
        for domain in ren.DEV_DOMAINS:
            for form in FORMS:
                text = render(blind, form, domain)
                texts += 1
                back = parse(text, domain)
                ok = (back["tallies"] == it["tallies"] and back["new"] == it["world"]["new"] and back["kinds"] == it["world"]["kinds"]
                      and back["form"] == form and back["universe"] == (UNIVERSE[it["family"]] if form == "stated" else None)
                      and abs(forecast(back["tallies"], back["new"], [UNIVERSE[it["family"]][c] for c in back["kinds"]]) - it["posterior"]) < 1e-12)
                if not ok:
                    failed.append((it["id"], domain, form))
                leaks += any(s in text for s in (f"{it['posterior']:.4f}", f"{it['posterior']:.3f}"))
                longest = max(longest, len(text))
    cond("8 round trip", not failed and not leaks, {"renderings": texts, "failed": len(failed), "examples": failed[:4], "showing_the_reference": leaks})
    # 9. what is held out is refused: the two cover stories, and the family with the link reversed
    refused = []
    for attempt in (lambda: render({"id": items[0]["id"], "world": items[0]["world"]}, "stated", "corporate"),
                    lambda: draw_family("dev", items[0]["draw"], "C2r", 1), lambda: draw_pool("dev", items[0]["draw"], 0, 1, "C2r")):
        try:
            attempt()
            refused.append(False)
        except SystemExit:
            refused.append(True)
    cond("9 held out refused", all(refused), {"cover_stories": ren.HELD_OUT_DOMAINS, "families": HELD_OUT_FAMILIES, "refused": refused})
    # 10. a pool as experience parses back, and each placebo changes what it says it changes and nothing else
    okay, lengths = True, {}
    for k in POOL_SIZES[:2]:
        for index in range(3):
            pool = draw_pool("dev", items[0]["draw"], index, k)
            for how in ("true", "swapped", "relabelled"):
                p2 = placebo(pool, how, env.rng_for(VERSION, "check", "placebo", how, index, k))
                text = render_experience(p2)
                back = parse_experience(text, [domain_of(ep) for ep in p2])
                okay &= len(back) == k and all(b["tallies"] == tallies(ep["world"]) and b["new"] == ep["world"]["new"] and b["kinds"] == ep["world"]["kinds"]
                                               and b["outcome"] == ep["gold"]["outcome"] for b, ep in zip(back, p2))
                same_records = all(x["world"]["reports"] == y["world"]["reports"] and x["world"]["outcomes"] == y["world"]["outcomes"]
                                   and x["world"]["new"] == y["world"]["new"] for x, y in zip(pool, p2))
                same_kinds = all(x["world"]["kinds"] == y["world"]["kinds"] for x, y in zip(pool, p2))
                same_ends = all(x["gold"]["outcome"] == y["gold"]["outcome"] for x, y in zip(pool, p2))
                kinds_kept = sorted(c for ep in pool for c in ep["world"]["kinds"]) == sorted(c for ep in p2 for c in ep["world"]["kinds"])
                ends_kept = sorted(ep["gold"]["outcome"] for ep in pool) == sorted(ep["gold"]["outcome"] for ep in p2)
                okay &= same_records and kinds_kept and ends_kept and {"true": same_kinds and same_ends, "swapped": same_kinds, "relabelled": same_ends}[how]
                lengths[f"K={k}"] = max(lengths.get(f"K={k}", 0), len(text))
    cond("10 experience round trip and placebos", okay, {"longest_text_characters": lengths})
    out["passed"] = all(c["pass"] for c in out["conditions"].values())
    out["longest_item_characters"] = longest
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[check] {'ALL PASS' if out['passed'] else 'FAILED'}; written to {OUT / a.name / 'check.json'}")
    sys.exit(0 if out["passed"] else 1)


# ---------------------------------------------------------------- stats, build, show

def stats(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    table = stats_table(items)
    print(f"{a.name}: {len(items)} items; excess Brier loss against the reference (share of items more than 0.10 from it)")
    for key, row in table.items():
        cells = "  ".join(f"{k} {row[k]['excess_brier']:.4f} ({row[k]['far']:.0%})" for k in ("default", "in_item", "base_rate", "plugin", "laplace", "votes", "strongest", "logistic"))
        print(f"  {key:<10} n {row['n']:4d}  irreducible {row['irreducible_brier']:.4f}  oracle {row['oracle_excess']:.4f}  {cells}")
    (OUT / a.name / "stats.json").write_text(json.dumps(table, indent=1), encoding="utf-8")


def build(a: argparse.Namespace) -> None:
    env.need_drive()
    items = draw_set("dev", a.draw, a.reps)
    d = OUT / a.name
    d.mkdir(parents=True, exist_ok=True)
    text = dump(items)
    (d / "items.jsonl").write_text(text, encoding="utf-8")
    manifest = {"experiment": "EXP-0101", "version": VERSION, "split": "dev", "draw": a.draw, "reps": a.reps, "items": len(items),
                "universe": {f: {k: list(p) for k, p in zip(KINDS, UNIVERSE[f])} for f in FAMILIES},
                "relaxed": sum(it["bin_relaxed"] for it in items), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "python": sys.version.split()[0], "numpy": np.__version__}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"[build] {len(items)} items to {d / 'items.jsonl'}; {manifest['relaxed']} with a relaxed bin; sha256 {manifest['sha256'][:16]}")


def show(a: argparse.Namespace) -> None:
    env.need_drive()
    if a.pool is not None:
        pool = placebo(draw_pool("dev", DRAW, a.pool, a.k), a.placebo, env.rng_for(VERSION, "show", a.placebo, a.pool, a.k))
        print(f"[pool {a.pool}, {a.k} worlds, {a.placebo}; most likely numbers by kind {fitted(pool_evidence(pool))}]\n")
        print(render_experience(pool))
        return
    for it in load(a.name):
        if it["id"] == a.id:
            print(f"[{it['id']}  cell {it['cell']}  reference {it['posterior']:.4f}  oracle {it['gold']['oracle']:.4f}  "
                  f"rules { {k: round(v, 3) for k, v in it['rules'].items()} }]\n")
            print(render({"id": it["id"], "world": it["world"]}, a.form, a.domain))
            return
    sys.exit(f"no item {a.id} in {a.name}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("build", build), ("check", check), ("stats", stats), ("show", show)):
        s = sub.add_parser(name)
        s.add_argument("--name", default="pilot")
        s.set_defaults(fn=fn)
        if name == "build":
            s.add_argument("--draw", type=int, default=DRAW)
            s.add_argument("--reps", type=int, default=REPS)
        if name == "check":
            s.add_argument("--calibration-reps", type=int, default=120)
            s.add_argument("--min-gap", type=float, default=0.012)       # default reader's excess Brier, shortest records
            s.add_argument("--min-gap-all", type=float, default=0.008)   # the same over all items
            s.add_argument("--min-far", type=float, default=0.30)        # share of shortest-record items it is more than 0.10 off
            s.add_argument("--max-slope", type=float, default=0.25)      # the most of the gap a slope may remove
            s.add_argument("--min-ecode", type=float, default=0.90)      # the least E-code must remove with the largest pool
            s.add_argument("--min-ecode-small", type=float, default=0.50)  # and with the smallest
            s.add_argument("--max-placebo", type=float, default=0.25)    # the most it may remove from a pool with kinds dealt again
        if name == "show":
            s.add_argument("--id")
            s.add_argument("--form", default="unstated", choices=FORMS)
            s.add_argument("--domain", default=None, choices=ren.DEV_DOMAINS)
            s.add_argument("--pool", type=int, default=None)
            s.add_argument("--k", type=int, default=5)
            s.add_argument("--placebo", default="true", choices=("true", "swapped", "relabelled"))
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
