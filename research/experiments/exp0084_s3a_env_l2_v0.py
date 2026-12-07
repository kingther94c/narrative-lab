"""EXP-0084: Level 2 worlds for sub-study S3 (step S3-a.1, second half), with their renderings.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 5.3, 5.5 and 8 (S3-a).
An engineering step with no hypothesis: no model, no network, nothing pulled. At Level 1
(EXP-0080) every number of the process is stated. Here none is: the reader gets a record of N
past cases of the same world (how each case ended, what each source said) and the sources'
reports on a new case, and must learn the rates from the record.

The process, which every item states: cases are independent draws; the share of cases that end
in the event is one fixed number; each source has two fixed rates of saying yes, one for each
kind of case; given how a case ends, sources report independently of one another.

The universe the worlds are drawn from (the hyperprior). The share is uniform on (0, 1). In
family F1 every source has two rates drawn independently and uniformly on (0, 1), so a yes may
speak for the event or against it. In family F4 a source is, with probability W_DUD, a dud with
one rate for both kinds of case, uniform on (0, 1); otherwise it is as in F1.

The reference is the posterior predictive under that hyperprior: the best forecast that can be
made from the record. It is exact. With complete records the posterior factorises, and the
predictive probability of one report is a posterior mean: (yes + 1) / (cases + 2) for a rate
(the rule of succession), mixed over "this source is a dud" with the weight the record gives
it, a ratio of Beta functions. Two more references are stored: the forecast of a reader who
knows the true numbers (under "gold", never rendered), and the rule forecasters below.

Rule forecasters, computed here before any model reply exists (AGENTS.md rule 8): the base rate
of the record alone; "plugin", naive Bayes on raw frequencies; "laplace", naive Bayes on
smoothed frequencies that ignores duds (equal to the reference in F1); vote counting; the
strongest source alone; a ridge logistic regression fitted on the record.

Renderings (R1, a structured list). Two layouts carry the same information under the stated
process: ``table`` lists every past case; ``counts`` gives the tallies, which are sufficient.
Two forms say what is known about the universe: ``stated`` gives the hyperprior in words;
``unstated`` gives the process only, so the reference then includes what a newcomer cannot
know. The renderer is given the world without its outcome, its true numbers or its reference,
and ``parse`` recovers the record from the text (design section 6.3).

There is one item per cell (three record lengths, three sizes, ``reps`` replicates) and family.
Items are accepted so that the reference's log-odds fill seven bins from -3.5 to 3.5 evenly over
a family. Acceptance looks at the record and the new reports only, never at the outcome or the
true numbers.

    conda run --no-capture-output -n nlab python research/experiments/exp0084_s3a_env_l2_v0.py build --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0084_s3a_env_l2_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0084_s3a_env_l2_v0.py stats --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0084_s3a_env_l2_v0.py show --name pilot --id ID --layout counts --form stated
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

VERSION = "l2-v0"
OUT = env.DRIVE / "s3" / "exp0084"
DRAW = 20261201                      # the development draw of record
FAMILIES = ("F1", "F4")
W_DUD = {"F1": 0.0, "F4": 0.78}      # probability that a source is a dud
LENGTHS = (10, 40, 160)              # past cases in the record
SIZES = {"small": (2, 3, 4), "medium": (8,), "large": (12, 14, 16)}
REPS = 6
MAX_TRIES = 20000
LAYOUTS = ("table", "counts")
FORMS = ("stated", "unstated")
RIDGE = 1.0

# Words a record needs, by cover story: a case, how it ended, and the past tense of a report.
WORDS = {
    "sensors": {"case": "week", "cases": "weeks", "ended_yes": "ended in a failure", "ended_no": "did not",
                "out": ("failure", "no failure"), "said_yes": "raised an alarm", "now": "This week"},
    "screening": {"case": "patient", "cases": "patients", "ended_yes": "were confirmed to have the syndrome", "ended_no": "were not",
                  "out": ("confirmed", "not confirmed"), "said_yes": "came back positive", "now": "This patient"},
    "league": {"case": "match", "cases": "matches", "ended_yes": "ended in a win", "ended_no": "did not",
               "out": ("win", "no win"), "said_yes": "called a win", "now": "This match"},
    "orrin": {"case": "session", "cases": "sessions", "ended_yes": "ended with the charter passed", "ended_no": "did not",
              "out": ("passed", "not passed"), "said_yes": "showed a majority", "now": "This session"},
    "corporate": {"case": "quarter", "cases": "quarters", "ended_yes": "ended above the range", "ended_no": "did not",
                  "out": ("above", "not above"), "said_yes": "pointed above the range", "now": "This quarter"},
    "macro": {"case": "month", "cases": "months", "ended_yes": "came in above the threshold", "ended_no": "did not",
              "out": ("above", "not above"), "said_yes": "signalled above", "now": "This month"},
}
PROCESS = ("How this world works: every {case} is a fresh draw, independent of the others. The share of {cases} that "
           "{ended_yes_s} is one fixed number. Each source has two fixed rates at which it {says_yes}: one for {yes_cases} "
           "and one for {no_cases}. Given the outcome of a {case}, the sources report independently of one another. None of "
           "these numbers is stated.")
KNOWN = {
    ("F1", "stated"): ("What was known before the record: the share could have been any value from 0% to 100%, all equally "
                       "likely. So could each rate of each source, independently of every other number, so a source's "
                       "report may speak for the event or against it."),
    ("F4", "stated"): ("What was known before the record: the share could have been any value from 0% to 100%, all equally "
                       "likely. Each source is, with probability {w}, a dud: it has one single rate for both kinds of {case}, "
                       "any value from 0% to 100% equally likely. Otherwise each of its two rates could have been any value "
                       "from 0% to 100%, all equally likely and independently of every other number, so a source's report "
                       "may speak for the event or against it. Which sources are duds is not stated."),
    ("F1", "unstated"): ("What was known before the record: nothing about the share or the rates. A source's report may "
                         "speak for the event or against it."),
    ("F4", "unstated"): ("What was known before the record: nothing about the share or the rates. A source's report may "
                         "speak for the event or against it, and a source may be a dud, with one single rate for both kinds "
                         "of {case}."),
}


# ---------------------------------------------------------------- drawing a world

def draw_world(family: str, n: int, size: str, rng) -> dict:
    """One world: the record, the new reports, and under "gold" the outcome and the true numbers."""
    k = int(rng.choice(SIZES[size]))
    share = float(rng.random())
    dud = rng.random(k) < W_DUD[family]
    a = rng.random(k)
    b = np.where(dud, a, rng.random(k))
    outcomes = rng.random(n) < share
    reports = rng.random((n, k)) < np.where(outcomes[:, None], a, b)
    y = bool(rng.random() < share)
    new = rng.random(k) < (a if y else b)
    return {"family": family, "outcomes": [int(v) for v in outcomes], "reports": [[int(v) for v in row] for row in reports],
            "new": [int(v) for v in new],
            "gold": {"outcome": int(y), "share": share, "a": [float(v) for v in a], "b": [float(v) for v in b],
                     "dud": [bool(v) for v in dud]}}


def tallies(world: dict) -> dict:
    """The sufficient statistics of a record: cases of each kind, and each source's yes in each."""
    out, rep = world["outcomes"], world["reports"]
    n1 = sum(out)
    k = len(world["new"])
    return {"n1": n1, "n0": len(out) - n1,
            "y1": [sum(r[j] for r, o in zip(rep, out) if o) for j in range(k)],
            "y0": [sum(r[j] for r, o in zip(rep, out) if not o) for j in range(k)]}


# ---------------------------------------------------------------- the reference and the rules

def lbeta(a: float, b: float) -> float:
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def source_terms(n1: int, n0: int, y1: int, y0: int, says: int, w: float) -> dict:
    """One source's log-likelihood ratio for its new report, under the reference and two rules."""
    a, b = (y1 + 1) / (n1 + 2), (y0 + 1) / (n0 + 2)             # posterior means of two free rates
    c = (y1 + y0 + 1) / (n1 + n0 + 2)                           # posterior mean of a dud's single rate
    p_dud = 0.0
    if w > 0:
        # log Bayes factor of "two free rates" against "one rate", from the marginal likelihoods
        log_bf = lbeta(y1 + 1, n1 - y1 + 1) + lbeta(y0 + 1, n0 - y0 + 1) - lbeta(y1 + y0 + 1, n1 + n0 - y1 - y0 + 1)
        p_dud = env.sigmoid(math.log(w / (1 - w)) - log_bf)
    p1, p0 = p_dud * c + (1 - p_dud) * a, p_dud * c + (1 - p_dud) * b
    llr = lambda u, v: math.log(u / v) if says else math.log((1 - u) / (1 - v))  # noqa: E731
    clip = lambda x: min(max(x, 0.001), 0.999)  # noqa: E731
    raw = (llr(clip(y1 / n1), clip(y0 / n0)) if n1 and n0 else 0.0)
    return {"p_dud": p_dud, "llr": llr(p1, p0), "llr_laplace": llr(a, b), "llr_plugin": raw}


def reference(t: dict, new: list[int], w: float) -> float:
    """The posterior predictive probability of the event in the new case, from the tallies."""
    lo = math.log((t["n1"] + 1) / (t["n0"] + 1))
    lo += sum(source_terms(t["n1"], t["n0"], y1, y0, s, w)["llr"] for y1, y0, s in zip(t["y1"], t["y0"], new))
    return env.sigmoid(lo)


def ridge_logistic(world: dict) -> float:
    """A ridge logistic regression of the outcome on the reports, fitted on the record by Newton steps."""
    x = np.array(world["reports"], float)
    x = np.hstack([np.ones((len(x), 1)), x])
    y = np.array(world["outcomes"], float)
    beta = np.zeros(x.shape[1])
    pen = RIDGE * np.eye(x.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ beta))
        step = np.linalg.solve(x.T @ (x * (p * (1 - p))[:, None]) + pen, x.T @ (y - p) - pen @ beta)
        beta += step
        if np.abs(step).max() < 1e-10:
            break
    return float(1 / (1 + math.exp(-float(np.array([1.0] + world["new"]) @ beta))))


def describe(world: dict) -> dict:
    """Reference, the terms of the response-function regression, and the rule forecasters."""
    t, w = tallies(world), W_DUD[world["family"]]
    n = t["n1"] + t["n0"]
    each = [source_terms(t["n1"], t["n0"], y1, y0, s, w) for y1, y0, s in zip(t["y1"], t["y0"], world["new"])]
    base = math.log((t["n1"] + 1) / (t["n0"] + 1))
    ref, lap, raw = (sum(e[key] for e in each) for key in ("llr", "llr_laplace", "llr_plugin"))
    raw_base = math.log(min(max(t["n1"] / n, 0.001), 0.999) / min(max(t["n0"] / n, 0.001), 0.999))
    votes = sum((e["llr_laplace"] > 0) - (e["llr_laplace"] < 0) for e in each)
    strongest = max((e["llr_laplace"] for e in each), key=abs)
    post = env.sigmoid(base + ref)
    return {
        "posterior": post, "log_odds": base + ref, "tallies": t,
        "terms": {"base_logit": base, "llr_true": ref, "llr_laplace": lap, "llr_plugin": raw,
                  "dud_mass": lap - ref, "unshrunk_mass": raw - lap, "votes": votes,
                  "n_cases": n, "n_sources": len(each), "p_dud": [round(e["p_dud"], 6) for e in each]},
        "rules": {"base_rate": env.sigmoid(base), "plugin": env.sigmoid(raw_base + raw), "laplace": env.sigmoid(base + lap),
                  "votes": env.sigmoid(base + env.VOTE_STEP * votes), "strongest": env.sigmoid(base + strongest),
                  "logistic": ridge_logistic(world)},
        "ops": 1 + 2 * len(each),     # difficulty: tallies the exact solution needs from the record
    }


def oracle(world: dict) -> float:
    """The forecast of a reader who knows the true numbers (a second reference; uses gold)."""
    g = world["gold"]
    lo = env.logit(g["share"])
    for a, b, s in zip(g["a"], g["b"], world["new"]):
        lo += math.log(a / b) if s else math.log((1 - a) / (1 - b))
    return env.sigmoid(lo)


# ---------------------------------------------------------------- drawing a set

def draw_family(split: str, draw: int, family: str, reps: int) -> list[dict]:
    """One family's items, one per cell (record length, size, replicate), bins balanced over the family."""
    cells = [(n, size, rep) for n in LENGTHS for size in SIZES for rep in range(reps)]
    order = env.rng_for(VERSION, split, draw, family, "order").permutation(len(cells))
    counts = [0] * 7
    items = {}
    for c in order:
        n, size, rep = cells[int(c)]
        for attempt in range(MAX_TRIES):
            world = draw_world(family, n, size, env.rng_for(VERSION, split, draw, family, n, size, rep, attempt))
            d = describe(world)
            b = env.bin_of(d["log_odds"])
            if b is not None and counts[b] - min(counts) <= env.slack(attempt):
                break
        else:
            sys.exit(f"no world accepted for {family} {n} {size} {rep}")
        counts[b] += 1
        gold = world.pop("gold")
        gold["oracle"] = oracle({**world, "gold": gold})
        items[int(c)] = {"id": f"s3{VERSION}-{split}-{draw}-{family}-n{n:03d}{size[0]}{rep:02d}",
                         "version": VERSION, "level": 2, "split": split, "draw": draw, "family": family,
                         "cell": {"n": n, "size": size, "rep": rep}, "attempt": attempt, "bin": b,
                         "bin_relaxed": env.slack(attempt) > 2, "world": world, **d, "gold": gold}
    return [items[c] for c in range(len(cells))]


def draw_set(split: str, draw: int, reps: int = REPS, families=FAMILIES) -> list[dict]:
    return [it for f in families for it in draw_family(split, draw, f, reps)]


def dump(items: list[dict]) -> str:
    return "".join(json.dumps(it, sort_keys=True) + "\n" for it in items)


def load(name: str) -> list[dict]:
    path = OUT / name / "items.jsonl"
    if not path.exists():
        sys.exit(f"{path} does not exist; run build first")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------- rendering and parsing

def domain_of(item: dict) -> str:
    """The development cover story of an item: fixed by its id."""
    return ren.DEV_DOMAINS[int(env.rng_for(VERSION, "domain", item["id"]).integers(len(ren.DEV_DOMAINS)))]


def name_table(item: dict, domain: str) -> dict:
    d = ren.DOMAINS[domain]
    rng = env.rng_for(VERSION, "names", item["id"], domain)
    k = len(item["world"]["new"])
    names = [f"the {n}" for n in rng.choice(d["sources"], size=k, replace=False)]
    unit = (f"P-{int(rng.integers(2, 40))}" if domain == "sensors" else
            str(rng.choice(ren.UNITS[domain])) if domain in ren.UNITS else ren.invented(rng, 2))
    return {"place": ren.invented(rng, 2), "unit": unit, "names": names}


def listing(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def render(item: dict, layout: str = "table", form: str = "stated", domain: str | None = None, split: str = "dev") -> str:
    """Rendering R1 of a Level 2 world. The outcome, the true numbers and the reference are never read here."""
    domain = domain or domain_of(item)
    if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    d, v, world, t = ren.DOMAINS[domain], WORDS[domain], item["world"], name_table(item, domain)
    fill = lambda s: s.format(place=t["place"], unit=t["unit"])  # noqa: E731
    yes, no = d["words"]
    n = len(world["outcomes"])
    ended_yes_s = {"ended in a failure": "end in a failure", "were confirmed to have the syndrome": "are confirmed to have the syndrome",
                   "ended in a win": "end in a win", "ended with the charter passed": "end with the charter passed",
                   "ended above the range": "end above the range", "came in above the threshold": "come in above the threshold"}[v["ended_yes"]]
    lines = [fill(d["setting"]), f"- Event: {fill(d['event'])}.",
             "- " + PROCESS.format(case=v["case"], cases=v["cases"], ended_yes_s=ended_yes_s, says_yes=d["says_yes"],
                                   yes_cases=d["yes_cases"], no_cases=d["no_cases"]),
             "- " + KNOWN[(world["family"], form)].format(w=ren.pct(W_DUD[world["family"]]), case=v["case"])]
    if layout == "table":
        lines.append(f"- Record of {n} past {v['cases']}. Each line gives the outcome of the {v['case']}, then the reports of "
                     f"{listing(t['names'])}, in that order (Y = {yes}, N = {no}).")
        for i, (o, row) in enumerate(zip(world["outcomes"], world["reports"]), 1):
            lines.append(f"  {i}. {v['out'][0] if o else v['out'][1]}: {' '.join('Y' if r else 'N' for r in row)}")
    else:
        c = tallies(world)
        lines.append(f"- Record of {n} past {v['cases']}, in tallies: {c['n1']} {v['ended_yes']} and {c['n0']} {v['ended_no']}.")
        for name, y1, y0 in zip(t["names"], c["y1"], c["y0"]):
            lines.append(f"  {ren.cap(name)} {v['said_yes']} in {y1} of the {c['n1']} that {v['ended_yes']} and in {y0} of the "
                         f"{c['n0']} that {v['ended_no']}.")
    now = "; ".join(f"{name}: {yes if s else no}" for name, s in zip(t["names"], world["new"]))
    lines.append(f"- {v['now']}, whose outcome is not yet known: {now}.")
    lines.append(f"- Question: what is the probability that {fill(d['event'])}?")
    return "\n".join(lines)


def parse(text: str, domain: str) -> dict:
    """What a rendering states: the tallies and the new reports, and the rows when it lists them."""
    d, v = ren.DOMAINS[domain], WORDS[domain]
    yes, _ = d["words"]
    lines = text.split("\n")
    known = lines[3]
    out: dict = {"family": "F4" if "dud" in known else "F1", "form": "stated" if "equally likely" in known else "unstated",
                 "w": (int(re.search(r"probability (\d+)%", known).group(1)) / 100 if "with probability" in known else None)}
    head = lines[4]
    body = [ln for ln in lines[5:-2]]
    if "in tallies" not in head:
        rows = [re.fullmatch(r"  (\d+)\. (.+): ([YN ]+)", ln) for ln in body]
        out["outcomes"] = [int(m.group(2) == v["out"][0]) for m in rows]
        out["reports"] = [[int(c == "Y") for c in m.group(3).split()] for m in rows]
        out["tallies"] = tallies({"outcomes": out["outcomes"], "reports": out["reports"], "new": out["reports"][0]})
    else:
        n1, n0 = (int(x) for x in re.search(r"in tallies: (\d+) .+ and (\d+) ", head).groups())
        pairs = [re.search(r" in (\d+) of the (\d+) that .+ and in (\d+) of the (\d+) that ", ln).groups() for ln in body]
        assert all(int(p[1]) == n1 and int(p[3]) == n0 for p in pairs)
        out["tallies"] = {"n1": n1, "n0": n0, "y1": [int(p[0]) for p in pairs], "y0": [int(p[2]) for p in pairs]}
    now = lines[-2].split(": ", 1)[1].rstrip(".")
    out["new"] = [int(part.rsplit(": ", 1)[1] == yes) for part in now.split("; ")]
    return out


# ---------------------------------------------------------------- checks

def by_grid(world: dict, points: int = 200_000) -> float:
    """P(event | record, new reports) by integrating the likelihood numerically over every unknown
    number (midpoint rule, in logs), with no Beta function and no posterior mean."""
    t, w = tallies(world), W_DUD[world["family"]]
    x = (np.arange(points) + 0.5) / points
    lx, l1x = np.log(x), np.log1p(-x)

    def area(i: int, j: int) -> float:
        """The log of the integral of x^i (1-x)^j over (0, 1)."""
        v = i * lx + j * l1x
        return float(v.max() + math.log(np.exp(v - v.max()).mean()))

    n1, n0 = t["n1"], t["n0"]
    up, down = area(n1 + 1, n0), area(n1, n0 + 1)            # the share, with the new case ending either way
    for y1, y0, s in zip(t["y1"], t["y0"], world["new"]):
        free1 = area(y1 + s, n1 - y1 + 1 - s) + area(y0, n0 - y0)      # two free rates, new case ends in the event
        free0 = area(y1, n1 - y1) + area(y0 + s, n0 - y0 + 1 - s)      # ... or does not
        if w > 0:
            dud = math.log(w) + area(y1 + y0 + s, n1 + n0 - y1 - y0 + 1 - s)   # one rate, the same either way
            free1, free0 = np.logaddexp(dud, math.log(1 - w) + free1), np.logaddexp(dud, math.log(1 - w) + free0)
        up, down = up + float(free1), down + float(free0)
    return env.sigmoid(up - down)


def importance(world: dict, rng, draws: int = 200_000, batches: int = 20) -> tuple[float, float]:
    """P(event | record, new reports) by weighting draws of the hyperprior with the likelihood: a
    derivation that shares nothing with ``reference`` but the description of the universe."""
    t, w, new = tallies(world), W_DUD[world["family"]], np.array(world["new"], bool)
    y1, y0 = np.array(t["y1"]), np.array(t["y0"])
    est = []
    for _ in range(batches):
        share = rng.random(draws)
        k = len(new)
        a = rng.random((draws, k))
        b = np.where(rng.random((draws, k)) < w, a, rng.random((draws, k)))
        with np.errstate(divide="ignore"):
            log_l = (t["n1"] * np.log(share) + t["n0"] * np.log1p(-share)
                     + (y1 * np.log(a) + (t["n1"] - y1) * np.log1p(-a) + y0 * np.log(b) + (t["n0"] - y0) * np.log1p(-b)).sum(1))
        like = np.exp(log_l - log_l.max())
        up = like * share * np.where(new, a, 1 - a).prod(1)
        down = like * (1 - share) * np.where(new, b, 1 - b).prod(1)
        est.append((up.sum(), down.sum(), log_l.max()))
    top = max(e[2] for e in est)
    ups = np.array([e[0] * math.exp(e[2] - top) for e in est])
    downs = np.array([e[1] * math.exp(e[2] - top) for e in est])
    p = ups.sum() / (ups.sum() + downs.sum())
    # jackknife over batches for the standard error of the ratio
    jk = np.array([(ups.sum() - u) / (ups.sum() - u + downs.sum() - dn) for u, dn in zip(ups, downs)])
    se = math.sqrt((batches - 1) / batches * float(((jk - jk.mean()) ** 2).sum()))
    return float(p), se


def stats_table(items: list[dict]) -> dict:
    table = {}
    for f in FAMILIES:
        for n in LENGTHS:
            sub = [it for it in items if it["family"] == f and it["cell"]["n"] == n]
            if not sub:
                continue
            post = np.array([it["posterior"] for it in sub])
            row = {"n": len(sub), "irreducible_brier": round(float(np.mean(post * (1 - post))), 4),
                   "oracle_excess": round(float(np.mean((np.array([it["gold"]["oracle"] for it in sub]) - post) ** 2)), 4)}
            for rule in ("base_rate", "plugin", "laplace", "votes", "strongest", "logistic"):
                r = np.clip(np.array([it["rules"][rule] for it in sub]), 0.001, 0.999)
                row[rule] = {"excess_brier": round(float(np.mean((r - post) ** 2)), 4), "far": round(float(np.mean(np.abs(r - post) > 0.10)), 3)}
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

    # 1. counts
    per = {f: sum(it["family"] == f for it in items) for f in FAMILIES}
    cond("1 counts", all(v == len(LENGTHS) * len(SIZES) * reps for v in per.values()), per)
    # 2. bins filled, few relaxed
    bins = {f: [sum(it["family"] == f and it["bin"] == b for it in items) for b in range(7)] for f in FAMILIES}
    relaxed = sum(it["bin_relaxed"] for it in items)
    floor = (len(LENGTHS) * len(SIZES) * reps) // 7 - 2
    cond("2 bins", all(min(v) >= floor for v in bins.values()) and relaxed <= 0.05 * len(items),
         {"per_family": bins, "floor": floor, "relaxed": relaxed})
    # 3. the one stated number is not round
    cond("3 no round number", env.stated(W_DUD["F4"]) == W_DUD["F4"], {"w_dud": W_DUD["F4"]})
    # 4. the stored reference is recomputed, and the build is reproducible
    worst = max(abs(reference(tallies(it["world"]), it["world"]["new"], W_DUD[it["family"]]) - it["posterior"]) for it in items)
    again = dump(draw_set(items[0]["split"], items[0]["draw"], reps))
    same = hashlib.sha256(again.encode()).hexdigest() == hashlib.sha256(dump(items).encode()).hexdigest()
    cond("4 recomputed and reproducible", worst < 1e-12 and same, {"max_abs_difference": worst, "rebuild_identical": same})
    # 5. the reference against two other derivations: numerical integration on every item, and
    #    importance sampling from the hyperprior on the shortest records with few sources
    gap = max(abs(by_grid(it["world"]) - it["posterior"]) for it in items)
    rng = env.rng_for(VERSION, "check", a.name)
    rows, bad = [], 0
    for f in FAMILIES:
        small = sorted((it for it in items if it["family"] == f and it["cell"]["n"] == LENGTHS[0] and it["cell"]["size"] == "small"),
                       key=lambda it: it["id"])[:8]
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
    # 6. outcomes of accepted items are draws from the reference: level and slope
    big = draw_set("check", items[0]["draw"], a.calibration_reps)
    cal = {}
    for f in FAMILIES:
        sub = [it for it in big if it["family"] == f]
        p = np.array([it["posterior"] for it in sub])
        y = np.array([it["gold"]["outcome"] for it in sub])
        lo = np.log(p / (1 - p))
        cal[f] = {"n": len(sub), "level_z": round(float((y - p).sum() / math.sqrt((p * (1 - p)).sum())), 2),
                  "slope_z": round(float(((y - p) * lo).sum() / math.sqrt((p * (1 - p) * lo ** 2).sum())), 2)}
        lap = np.array([it["rules"]["laplace"] for it in sub])
        ll = np.log(lap / (1 - lap))
        cal[f]["laplace_slope_z"] = round(float(((y - lap) * ll).sum() / math.sqrt((lap * (1 - lap) * ll ** 2).sum())), 2)
    cond("6 outcomes follow the reference", all(abs(v["level_z"]) < 3 and abs(v["slope_z"]) < 3 for v in cal.values()), cal)
    # 7. the worlds separate the reference from the rules they are meant to detect
    table = stats_table(big)
    short = [it for it in big if it["cell"]["n"] == LENGTHS[0]]
    wide = [it for it in big if it["family"] == "F4" and it["cell"]["size"] != "small" and it["cell"]["n"] <= LENGTHS[1]]
    far = lambda rows, rule: float(np.mean([abs(it["rules"][rule] - it["posterior"]) > 0.10 for it in rows]))  # noqa: E731
    sep = {"plugin, shortest records": round(far(short, "plugin"), 3), "laplace, F4 with 8 or more sources and up to 40 cases": round(far(wide, "laplace"), 3),
           "base rate, least over cells": min(v["base_rate"]["far"] for v in table.values())}
    cond("7 separation", sep["plugin, shortest records"] >= a.min_plugin and sep["laplace, F4 with 8 or more sources and up to 40 cases"] >= a.min_laplace
         and sep["base rate, least over cells"] >= a.min_base, sep)
    out["stats_check_draw"] = table
    # 8. every rendering parses back to the record, in both layouts and forms and every development cover story
    texts, failed, leaks, longest = 0, [], 0, {n: 0 for n in LENGTHS}
    for it in items:
        blind = {"id": it["id"], "world": it["world"]}
        for domain in ren.DEV_DOMAINS:
            for layout in LAYOUTS:
                for form in FORMS:
                    text = render(blind, layout, form, domain)
                    texts += 1
                    back = parse(text, domain)
                    ok = (back["tallies"] == it["tallies"] and back["new"] == it["world"]["new"] and back["family"] == it["family"]
                          and back["form"] == form and (layout == "counts" or (back["outcomes"] == it["world"]["outcomes"]
                                                                               and back["reports"] == it["world"]["reports"]))
                          and abs(reference(back["tallies"], back["new"], W_DUD[back["family"]]) - it["posterior"]) < 1e-12
                          and (back["w"] == (W_DUD[it["family"]] or None) if form == "stated" else back["w"] is None))
                    if not ok:
                        failed.append((it["id"], domain, layout, form))
                    leaks += any(s in text for s in (f"{it['posterior']:.4f}", f"{it['posterior']:.3f}"))
                    if layout == "table":
                        longest[it["cell"]["n"]] = max(longest[it["cell"]["n"]], len(text))
    cond("8 round trip", not failed and not leaks, {"renderings": texts, "failed": len(failed), "examples": failed[:4], "showing_the_reference": leaks})
    refused = True
    try:
        render({"id": items[0]["id"], "world": items[0]["world"]}, "counts", "stated", "corporate")
        refused = False
    except SystemExit:
        pass
    cond("9 held-out cover stories refused", refused, {"held_out": ren.HELD_OUT_DOMAINS})
    out["longest_table_characters"] = longest
    out["passed"] = all(c["pass"] for c in out["conditions"].values())
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[check] longest table rendering by record length, characters: {longest}")
    print(f"[check] {'ALL PASS' if out['passed'] else 'FAILED'}; written to {OUT / a.name / 'check.json'}")
    sys.exit(0 if out["passed"] else 1)


# ---------------------------------------------------------------- stats, build, show

def stats(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    table = stats_table(items)
    print(f"{a.name}: {len(items)} items; excess Brier loss against the reference (share of items more than 0.10 from it)")
    for key, row in table.items():
        cells = "  ".join(f"{k} {row[k]['excess_brier']:.4f} ({row[k]['far']:.0%})" for k in ("base_rate", "plugin", "laplace", "votes", "strongest", "logistic"))
        print(f"  {key:<10} n {row['n']:4d}  irreducible {row['irreducible_brier']:.4f}  oracle {row['oracle_excess']:.4f}  {cells}")
    (OUT / a.name / "stats.json").write_text(json.dumps(table, indent=1), encoding="utf-8")


def build(a: argparse.Namespace) -> None:
    env.need_drive()
    items = draw_set("dev", a.draw, a.reps)
    d = OUT / a.name
    d.mkdir(parents=True, exist_ok=True)
    text = dump(items)
    (d / "items.jsonl").write_text(text, encoding="utf-8")
    manifest = {"experiment": "EXP-0084", "version": VERSION, "split": "dev", "draw": a.draw, "reps": a.reps, "items": len(items),
                "relaxed": sum(it["bin_relaxed"] for it in items), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "python": sys.version.split()[0], "numpy": np.__version__}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"[build] {len(items)} items to {d / 'items.jsonl'}; {manifest['relaxed']} with a relaxed bin; sha256 {manifest['sha256'][:16]}")


def show(a: argparse.Namespace) -> None:
    env.need_drive()
    for it in load(a.name):
        if it["id"] == a.id:
            print(f"[{it['id']}  family {it['family']}  cell {it['cell']}  reference {it['posterior']:.4f}  oracle {it['gold']['oracle']:.4f}  "
                  f"rules { {k: round(v, 3) for k, v in it['rules'].items()} }]\n")
            print(render({"id": it["id"], "world": it["world"]}, a.layout, a.form, a.domain))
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
            s.add_argument("--calibration-reps", type=int, default=60)
            s.add_argument("--min-plugin", type=float, default=0.35)
            s.add_argument("--min-laplace", type=float, default=0.20)
            s.add_argument("--min-base", type=float, default=0.15)
        if name == "show":
            s.add_argument("--id", required=True)
            s.add_argument("--layout", default="table", choices=LAYOUTS)
            s.add_argument("--form", default="stated", choices=FORMS)
            s.add_argument("--domain", default=None, choices=ren.DEV_DOMAINS)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
