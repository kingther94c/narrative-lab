"""EXP-0103: Level 1 worlds whose rates are given in words, for sub-study S3 (S3-a, the judged items).

Design: research/design/substudy_s3_probabilistic_forecasting.md, section 8 ("The explanation
probe", the second of its three further tests). An engineering step with no hypothesis: no
model, no network, nothing pulled. In EXP-0080 every rate of a source is a stated number, so a
ledger line (EXP-0087) can be wrong in arithmetic only. Here a rate is said in a word of
frequency ("usually", "rarely"), and the reader must judge the number: a line can then be wrong
in judgement, and the ledger shows which number the reader took.

The lexicon is ours, by convention, and is cited to no paper: seven words, each with a range of
whole percentages; the ranges do not overlap, cover 1% to 99% and mirror one another about one
half. A source's rate is drawn as one whole percentage of its word's range, every value equally
likely and independently of every other number. Families F1 (independent sources) and F2 (a
first source and pure relays), as in EXP-0080; the prior is a stated number.

Three forms of one world carry different information on purpose.

  numbers  the drawn rates printed, as EXP-0081 prints them (plain form). The control.
  keyed    the words, and a key that gives each word's range and says how a rate is drawn.
  words    the words alone. The open form: what number a word stands for is left to the reader.

Two references are stored for every item. ``posterior`` is EXP-0080's posterior of the drawn
rates: the reference of the ``numbers`` form. ``lexicon.posterior`` is the posterior of a reader
who knows the lexicon and not the drawn rates: the reference of the ``keyed`` form, and for the
``words`` form the forecast of one particular reader, ours. With one report per source it is
exact: each likelihood is linear in the source's rate, rates are drawn independently, so the
mean of a range stands in for the rate, and a pure relay adds nothing. ``check`` verifies it by
a sum over every combination of rates and by simulating the generator. ``gap`` is the first
reference's log-odds less the second's: what a word loses against the number.

Other readers of the words, computed here before any model reply exists (AGENTS.md rule 8): a
cautious one, whose numbers lie 0.6 of the way from one half to the range's middle; a bold one,
who takes the far end of every range; and on the lexicon's means the rules of EXP-0080 (prior
alone, the double counter, votes, the strongest statement).

Items are accepted so that the lexicon reference's log-odds fill seven bins from -3.5 to 3.5
evenly over a family. Acceptance looks at the prior, the words and the reports only, never at
the drawn rates or the outcome, so both references stay exact for an accepted item.

The renderer of ``keyed`` and ``words`` is given the world without its drawn rates, and ``parse``
recovers words, reports and structure from the text (design section 6.3).

    conda run --no-capture-output -n nlab python research/experiments/exp0103_s3a_env_words_v0.py build --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0103_s3a_env_words_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0103_s3a_env_words_v0.py stats --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0103_s3a_env_words_v0.py show --name pilot --id ID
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

VERSION = "w-v0"
OUT = env.DRIVE / "s3" / "exp0103"
DRAW = 20261204                       # the development draw of record
FAMILIES = ("F1", "F2")
PRIOR_LEVELS = (0.06, 0.22, 0.47, 0.79)
SIZES = {"small": (2, 3, 4), "medium": (8,)}
REPS = 6
MAX_TRIES = 6000
FORMS = ("numbers", "keyed", "words")
# A word of frequency, and the lowest and highest whole percentage it stands for.
LEXICON = (("almost never", 1, 6), ("rarely", 7, 20), ("sometimes", 21, 40), ("about half the time", 41, 59),
           ("often", 60, 79), ("usually", 80, 93), ("almost always", 94, 99))
WORDS = tuple(w for w, _, _ in LEXICON)
RANGE = {w: (lo, hi) for w, lo, hi in LEXICON}
MEANS = {w: (lo + hi) / 200 for w, lo, hi in LEXICON}
# Each further step between a source's two words is this much less likely, by size.
GAP_WEIGHT = {"small": 0.8, "medium": 0.6}
CAUTION = 0.6
READERS = {"cautious": {w: 0.5 + CAUTION * (m - 0.5) for w, m in MEANS.items()},
           "bold": {w: (lo if lo + hi < 100 else hi if lo + hi > 100 else 50) / 100 for w, lo, hi in LEXICON}}

assert "at the rates stated" in ren.CHANCE
CHANCE = ren.CHANCE.replace("at the rates stated", "at its source's rates")
IN_WORDS = "The sources' rates are given in words."
OPEN = "Each use of a word stands for a fixed rate that is not stated."
KEY = ("What each word means here, as a share of cases: "
       + "; ".join(f"{w}, {lo}% to {hi}%" for w, lo, hi in LEXICON)
       + ". Each rate is one whole percentage in its word's range, every value in the range equally likely, and each was "
         "drawn independently of every other number.")


# ---------------------------------------------------------------- drawing a world

def pair(rng, size: str) -> tuple[int, int]:
    """A source's two words: the one for cases that end in the event is the higher."""
    pairs = [(hi, lo) for hi in range(len(LEXICON)) for lo in range(hi)]
    w = np.array([GAP_WEIGHT[size] ** (hi - lo - 1) for hi, lo in pairs])
    return pairs[int(rng.choice(len(pairs), p=w / w.sum()))]


def rate(rng, i: int) -> float:
    """One whole percentage of a word's range, every value equally likely."""
    return int(rng.integers(LEXICON[i][1], LEXICON[i][2] + 1)) / 100


def draw_world(family: str, level: int, size: str, rng) -> dict:
    """One world: the prior, each source's words and drawn rates, the reports, and the outcome (gold)."""
    prior = None
    while prior is None:
        prior = env.stated(min(max(PRIOR_LEVELS[level] * rng.uniform(0.85, 1.15), 0.02), 0.97))
    y = env.says(rng, prior)
    m = int(rng.choice(SIZES[size]))
    st: list[dict] = []

    def direct(weights: str) -> None:
        i, j = pair(rng, weights)
        a, b = rate(rng, i), rate(rng, j)
        st.append({"role": "direct", "a": a, "b": b, "pa": WORDS[i], "pb": WORDS[j], "says": env.says(rng, a if y else b)})

    if family == "F1":
        for _ in range(m):
            direct(size)
    elif family == "F2":                      # one cluster of pure relays, then sources of their own, as in EXP-0080
        extra = {"small": 0 if m <= 3 else 1, "medium": 3}[size]
        direct("small")
        for _ in range(m - 1 - extra):
            st.append({"role": "relay", "of": 0, "rho": 1.0, "says": st[0]["says"]})
        for _ in range(extra):
            direct(size)
    else:
        raise ValueError(family)
    order = rng.permutation(len(st)) if family == "F1" else np.arange(len(st))
    index = {int(old): new for new, old in enumerate(order)}
    out = []
    for old in order:
        s = dict(st[int(old)])
        if "of" in s:
            s["of"] = f"S{index[s['of']] + 1}"
        out.append({"sid": f"S{len(out) + 1}", **s})
    return {"prior": prior, "mediator": None, "statements": out, "gold": {"outcome": y, "z": None}}


# ---------------------------------------------------------------- the two references and the rules

def read_world(world: dict, number: dict) -> dict:
    """The world as a reader takes it who gives every word one number."""
    return {"prior": world["prior"], "mediator": None,
            "statements": [{**s, "a": number[s["pa"]], "b": number[s["pb"]]} if s["role"] == "direct" else dict(s) for s in world["statements"]]}


def describe(world: dict) -> dict:
    """Both references, their terms and rules, the gap between them, and the other readers of the words."""
    num, lex = env.describe(world), env.describe(read_world(world, MEANS))
    return {**num,                                   # the drawn rates: EXP-0080's posterior, terms, rules, ops
            "lexicon": {k: lex[k] for k in ("posterior", "log_odds", "terms", "rules")},
            "gap": num["log_odds"] - lex["log_odds"],
            "readers": {name: env.posterior(read_world(world, table)) for name, table in READERS.items()}}


# ---------------------------------------------------------------- drawing a set

def draw_family(split: str, draw: int, family: str, reps: int) -> list[dict]:
    """One family's items, one per cell (prior level, size, replicate). The seven bins of the lexicon
    reference's log-odds are filled as evenly as the cells allow, as in EXP-0080."""
    cells = [(level, size, rep) for level in range(len(PRIOR_LEVELS)) for size in SIZES for rep in range(reps)]
    order = env.rng_for(VERSION, split, draw, family, "order").permutation(len(cells))
    counts = [0] * 7
    items = {}
    for k in order:
        level, size, rep = cells[int(k)]
        for attempt in range(MAX_TRIES):
            world = draw_world(family, level, size, env.rng_for(VERSION, split, draw, family, level, size, rep, attempt))
            d = describe(world)
            b = env.bin_of(d["lexicon"]["log_odds"])
            if b is not None and counts[b] - min(counts) <= env.slack(attempt):
                break
        else:
            sys.exit(f"no world accepted for {family} {level} {size} {rep}")
        counts[b] += 1
        gold = world.pop("gold")
        items[int(k)] = {"id": f"s3{VERSION}-{split}-{draw}-{family}-{level}{list(SIZES).index(size)}{rep:02d}",
                         "version": VERSION, "level": 1, "split": split, "draw": draw, "family": family,
                         "cell": {"prior_level": level, "size": size, "rep": rep}, "attempt": attempt, "bin": b,
                         "bin_relaxed": env.slack(attempt) > 2, "world": world, **d, "gold": gold}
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


# ---------------------------------------------------------------- rendering and parsing

def blind(item: dict, form: str) -> dict:
    """What a renderer is given: never the outcome or a reference; the drawn rates for ``numbers``
    only, and the words for ``keyed`` and ``words`` only."""
    drop = ("pa", "pb") if form == "numbers" else ("a", "b")
    world = item["world"]
    return {"id": item["id"], "world": {"prior": world["prior"], "mediator": None,
                                        "statements": [{k: v for k, v in s.items() if k not in drop} for s in world["statements"]]}}


def phrase(d: dict, word: str) -> str:
    """How a source says yes with a word of frequency: "usually raises an alarm"."""
    return f"{d['says_yes']} {word}" if word == "about half the time" else f"{word} {d['says_yes']}"


def render(item: dict, form: str = "words", domain: str | None = None, split: str = "dev") -> str:
    """Rendering R1 of an item in one of the three forms. No outcome or reference is read here."""
    if form == "numbers":
        return ren.render(item, "plain", domain, split)
    domain = domain or ren.domain_of(item)
    if domain in ren.HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    d, world, t = ren.DOMAINS[domain], item["world"], ren.name_table(item, domain)
    fill = lambda s: s.format(place=t["place"], unit=t["unit"], p=ren.pct(world["prior"]))  # noqa: E731
    yes, no = d["words"]
    lines = [fill(d["setting"]), f"- Event: {fill(d['event'])}. {fill(d['base'])}", f"- {CHANCE}",
             f"- {IN_WORDS} {OPEN if form == 'words' else KEY}"]
    for s in world["statements"]:
        name = t["names"][s["sid"]]
        if s["role"] == "direct":
            body = f"In the {d['yes_cases']}, {name} {phrase(d, s['pa'])}; in the {d['no_cases']}, it {phrase(d, s['pb'])}."
        else:
            body = f"{ren.cap(name)} passes on what {t['names'][s['of']]} reported. It has no {d['own']} of its own."
        lines.append(f"- {body} Report: {yes if s['says'] else no}.")
    lines.append(f"- Question: what is the probability that {fill(d['event'])}?")
    return "\n".join(lines)


def parse(text: str, form: str, domain: str) -> dict:
    """What a rendering states. For ``numbers`` the world of EXP-0081's parser; otherwise the prior,
    each source's words or what it relays, the reports, and for ``keyed`` the key."""
    if form == "numbers":
        return ren.parse(text, domain)
    d = ren.DOMAINS[domain]
    yes, _ = d["words"]
    said = {phrase(d, w): w for w in WORDS}
    either = "|".join(re.escape(p) for p in sorted(said, key=len, reverse=True))
    source = re.compile(rf"In the {re.escape(d['yes_cases'])}, (?P<name>.+?) (?P<a>{either}); in the {re.escape(d['no_cases'])}, it (?P<b>{either})\.")
    relay = re.compile(rf"(?P<name>.+?) passes on what (?P<first>.+?) reported\. It has no {re.escape(d['own'])} of its own\.")
    lines = text.split("\n")
    out: dict = {"prior": int(re.search(r"(\d+)%", lines[1]).group(1)) / 100, "mediator": None, "statements": [],
                 "key": [(m.group(1), int(m.group(2)), int(m.group(3))) for m in re.finditer(r"([a-z][a-z ]+?), (\d+)% to (\d+)%", lines[3])]}
    names: dict[str, str] = {}
    for line in lines[4:-1]:
        head, report = line[2:].rsplit(" Report: ", 1)
        s: dict = {"sid": f"S{len(out['statements']) + 1}", "says": int(report.rstrip(".") == yes)}
        m = source.fullmatch(head)
        if m:
            s.update(role="direct", pa=said[m.group("a")], pb=said[m.group("b")])
            name = m.group("name")
        else:
            m = relay.fullmatch(head)
            s.update(role="relay", of=names[m.group("first")], rho=1.0)
            name = m.group("name")[0].lower() + m.group("name")[1:]
        names[name] = s["sid"]
        out["statements"].append(s)
    return out


def facts(world: dict, form: str) -> list[dict]:
    """A world reduced to what a rendering of one form must carry, for comparison."""
    keys = ("sid", "role", "says", "of", "rho") + (("a", "b") if form == "numbers" else ("pa", "pb"))
    return [{k: s[k] for k in keys if k in s} for s in world["statements"]]


# ---------------------------------------------------------------- checks

def by_sum(world: dict) -> float:
    """The lexicon reference by a sum over every combination of rates the words allow, with no
    mean taken: for worlds of at most two sources of their own (160,000 combinations at most)."""
    own = [s for s in world["statements"] if s["role"] == "direct"]
    assert len(own) <= 2
    grids = np.meshgrid(*[np.arange(RANGE[s[k]][0], RANGE[s[k]][1] + 1) / 100 for s in own for k in ("pa", "pb")], indexing="ij")
    up, down = np.ones_like(grids[0]), np.ones_like(grids[0])
    for i, s in enumerate(own):          # a pure relay repeats its first source's report with certainty
        a, b = grids[2 * i], grids[2 * i + 1]
        up, down = up * (a if s["says"] else 1 - a), down * (b if s["says"] else 1 - b)
    p = world["prior"]
    return float(p * up.sum() / (p * up.sum() + (1 - p) * down.sum()))


def simulate(world: dict, rng, n: int = 400_000, want: int = 2_000, cap: int = 16_000_000) -> tuple[float, int]:
    """The generator run forward from the prior and the words: rates, outcome and reports are drawn,
    and the share of events is taken among the draws whose reports equal the item's."""
    hits = events = done = 0
    by = {s["sid"]: i for i, s in enumerate(world["statements"])}
    while hits < want and done < cap:
        y = rng.random(n) < world["prior"]
        match = np.ones(n, bool)
        drawn: list[np.ndarray] = []
        for s in world["statements"]:
            if s["role"] == "direct":
                a = rng.integers(RANGE[s["pa"]][0], RANGE[s["pa"]][1] + 1, n) / 100
                b = rng.integers(RANGE[s["pb"]][0], RANGE[s["pb"]][1] + 1, n) / 100
                r = rng.random(n) < np.where(y, a, b)
            else:
                r = drawn[by[s["of"]]]
            drawn.append(r)
            match &= r == bool(s["says"])
        hits += int(match.sum())
        events += int(y[match].sum())
        done += n
    return (events / hits if hits else float("nan")), hits


def without_relays(world: dict) -> dict:
    return {**world, "statements": [s for s in world["statements"] if s["role"] != "relay"]}


def stats_table(items: list[dict]) -> dict:
    """By family and size: how far the two references lie apart, and each reader of the words
    against the lexicon reference (excess Brier loss; share of items more than 0.10 from it)."""
    table = {}
    for f in FAMILIES:
        for size in SIZES:
            sub = [it for it in items if it["family"] == f and it["cell"]["size"] == size]
            if not sub:
                continue
            lex = np.array([it["lexicon"]["posterior"] for it in sub])
            num = np.array([it["posterior"] for it in sub])
            gap = np.abs(np.array([it["gap"] for it in sub]))
            row = {"n": len(sub), "irreducible_brier": {"numbers": round(float(np.mean(num * (1 - num))), 4), "lexicon": round(float(np.mean(lex * (1 - lex))), 4)},
                   "gap": {"mean_abs_log_odds": round(float(gap.mean()), 3), "median_abs_log_odds": round(float(np.median(gap)), 3),
                           "beyond_0.10_log_odds": round(float(np.mean(gap > 0.10)), 3), "beyond_0.50_log_odds": round(float(np.mean(gap > 0.50)), 3),
                           "excess_brier_of_the_lexicon_reader": round(float(np.mean((lex - num) ** 2)), 4),
                           "beyond_0.10_probability": round(float(np.mean(np.abs(lex - num) > 0.10)), 3)}}
            rules = {"cautious": [it["readers"]["cautious"] for it in sub], "bold": [it["readers"]["bold"] for it in sub],
                     **{k: [it["lexicon"]["rules"][k] for it in sub] for k in ("prior_only", "independent", "votes", "strongest")}}
            for name, r in rules.items():
                r = np.array(r)
                row[name] = {"excess_brier": round(float(np.mean((r - lex) ** 2)), 4), "far": round(float(np.mean(np.abs(r - lex) > 0.10)), 3)}
            table[f"{f} {size}"] = row
    return table


def check(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    cells = len(PRIOR_LEVELS) * len(SIZES)
    reps = len(items) // (len(FAMILIES) * cells)
    out: dict = {"name": a.name, "version": VERSION, "conditions": {}}

    def cond(key: str, ok: bool, detail) -> None:
        out["conditions"][key] = {"pass": bool(ok), "detail": detail}
        print(f"[check] {'PASS' if ok else 'FAIL'} {key}: {detail}", flush=True)

    # 1. counts
    per = {f: sum(it["family"] == f for it in items) for f in FAMILIES}
    cond("1 counts", all(v == cells * reps for v in per.values()), per)
    # 2. bins of the lexicon reference filled, few relaxed
    bins = {f: [sum(it["family"] == f and it["bin"] == b for it in items) for b in range(7)] for f in FAMILIES}
    relaxed = sum(it["bin_relaxed"] for it in items)
    floor = (cells * reps) // 7 - 2
    cond("2 bins", all(min(v) >= floor for v in bins.values()) and relaxed <= 0.05 * len(items),
         {"per_family": bins, "floor": floor, "relaxed": relaxed})
    # 3. the lexicon, and every drawn rate inside its word
    edges = [v for _, lo, hi in LEXICON for v in (lo, hi)]
    lex_ok = (edges[0] == 1 and edges[-1] == 99 and all(edges[i] + 1 == edges[i + 1] for i in range(1, len(edges) - 1, 2))
              and all(lo + LEXICON[-1 - i][2] == 100 and hi + LEXICON[-1 - i][1] == 100 for i, (_, lo, hi) in enumerate(LEXICON)))
    own = [s for it in items for s in it["world"]["statements"] if s["role"] == "direct"]
    inside = all(RANGE[s[p]][0] <= round(s[k] * 100) <= RANGE[s[p]][1] and abs(s[k] * 100 - round(s[k] * 100)) < 1e-9 for s in own for k, p in (("a", "pa"), ("b", "pb")))
    higher = all(WORDS.index(s["pa"]) > WORDS.index(s["pb"]) for s in own)
    used = {w: sum(s[p] == w for s in own for p in ("pa", "pb")) for w in WORDS}
    cond("3 lexicon and rates", lex_ok and inside and higher and min(used.values()) >= 10 and all(env.stated(it["world"]["prior"]) == it["world"]["prior"] for it in items),
         {"words": len(LEXICON), "ranges_tile_1_to_99_and_mirror": lex_ok, "rates": 2 * len(own), "every_rate_in_its_range": inside,
          "event_word_always_the_higher": higher, "uses_of_each_word": used})
    # 4. both stored references are recomputed, and the build is reproducible
    worst = max(max(abs(env.posterior(it["world"]) - it["posterior"]), abs(env.posterior(read_world(it["world"], MEANS)) - it["lexicon"]["posterior"])) for it in items)
    again = dump(draw_set(items[0]["split"], items[0]["draw"], reps))
    same = hashlib.sha256(again.encode()).hexdigest() == hashlib.sha256(dump(items).encode()).hexdigest()
    cond("4 recomputed and reproducible", worst < 1e-12 and same, {"max_abs_difference": worst, "rebuild_identical": same})
    # 5. the lexicon reference against two other derivations: a sum over every combination of rates
    #    where there are at most two sources of their own, and the generator simulated on every item
    few = [it for it in items if sum(s["role"] == "direct" for s in it["world"]["statements"]) <= 2]
    exact = max(abs(by_sum(it["world"]) - it["lexicon"]["posterior"]) for it in few)
    rng = env.rng_for(VERSION, "check", a.name)
    rows, bad = [], 0
    for it in items:
        p = it["lexicon"]["posterior"]
        freq, hits = simulate(it["world"], rng)
        se = math.sqrt(max(p * (1 - p), 1e-9) / max(hits, 1))
        z = (freq - p) / se if hits else float("inf")
        bad += (abs(z) > 4 and abs(freq - p) > 0.002) or hits < 500
        rows.append({"id": it["id"], "reference": round(p, 5), "simulated": round(freq, 5), "matches": hits, "z": round(z, 2)})
    zs = np.array([r["z"] for r in rows])
    cond("5 two other derivations", exact < 1e-10 and len(few) >= 20 and bad == 0,
         {"summed_items": len(few), "sum_max_abs_difference": exact, "simulated_items": len(rows), "simulated_failed": int(bad),
          "largest_abs_z": float(np.abs(zs).max()), "beyond_2_se": int((np.abs(zs) > 2).sum()), "fewest_matches": min(r["matches"] for r in rows),
          "largest_abs_difference": round(max(abs(r["simulated"] - r["reference"]) for r in rows), 5)})
    out["simulation"] = rows
    # 6. a pure relay adds nothing, under either reference
    f2 = [it for it in items if it["family"] == "F2"]
    relay = max(max(abs(env.posterior(without_relays(it["world"])) - it["posterior"]),
                    abs(env.posterior(without_relays(read_world(it["world"], MEANS))) - it["lexicon"]["posterior"])) for it in f2)
    cond("6 a pure relay adds nothing", relay < 1e-12 and all(any(s["role"] == "relay" for s in it["world"]["statements"]) for it in f2),
         {"items": len(f2), "relays": sum(s["role"] == "relay" for it in f2 for s in it["world"]["statements"]), "max_abs_difference": relay})
    # 7. outcomes of accepted items are draws from both references: level and slope
    big = draw_set("check", items[0]["draw"], a.calibration_reps)
    cal = {}
    for f in FAMILIES:
        sub = [it for it in big if it["family"] == f]
        y = np.array([it["gold"]["outcome"] for it in sub])
        cal[f] = {"n": len(sub)}
        for name, p in (("lexicon", np.array([it["lexicon"]["posterior"] for it in sub])), ("numbers", np.clip(np.array([it["posterior"] for it in sub]), 1e-6, 1 - 1e-6))):
            lo = np.log(p / (1 - p))
            cal[f][name] = {"level_z": round(float((y - p).sum() / math.sqrt((p * (1 - p)).sum())), 2),
                            "slope_z": round(float(((y - p) * lo).sum() / math.sqrt((p * (1 - p) * lo ** 2).sum())), 2)}
    cond("7 outcomes follow both references", all(abs(v[k][z]) < 3 for v in cal.values() for k in ("lexicon", "numbers") for z in ("level_z", "slope_z")), cal)
    # 8. the worlds have a subject: the word loses against the number, and readers of the words differ
    table = stats_table(big)
    far = lambda rows, f: float(np.mean([f(it) for it in rows]))  # noqa: E731
    sep = {"references more than 0.10 apart in log-odds": round(far(big, lambda it: abs(it["gap"]) > 0.10), 3),
           "cautious reader more than 0.10 from the lexicon reference": round(far(big, lambda it: abs(it["readers"]["cautious"] - it["lexicon"]["posterior"]) > 0.10), 3),
           "bold reader more than 0.10 from it": round(far(big, lambda it: abs(it["readers"]["bold"] - it["lexicon"]["posterior"]) > 0.10), 3),
           "double counter more than 0.10 from it, F2": round(far([it for it in big if it["family"] == "F2"], lambda it: abs(it["lexicon"]["rules"]["independent"] - it["lexicon"]["posterior"]) > 0.10), 3)}
    cond("8 separation", sep["references more than 0.10 apart in log-odds"] >= a.min_gap and sep["cautious reader more than 0.10 from the lexicon reference"] >= a.min_cautious
         and sep["bold reader more than 0.10 from it"] >= a.min_bold and sep["double counter more than 0.10 from it, F2"] >= a.min_double, sep)
    out["stats_check_draw"] = table
    # 9. every rendering parses back, in the three forms and every development cover story; the
    #    renderer of the word forms is given no drawn rate and prints no percentage but the prior's
    #    and the key's
    texts, failed, leaks, longest = 0, [], [], {f: 0 for f in FORMS}
    key_numbers = sorted(v for _, lo, hi in LEXICON for v in (lo, hi))
    for it in items:
        for domain in ren.DEV_DOMAINS:
            for form in FORMS:
                given = blind(it, form)
                text = render(given, form, domain)
                texts += 1
                back = parse(text, form, domain)
                if form == "numbers":
                    ok = ren.facts(back) == ren.facts({**it["world"], "statements": given["world"]["statements"]}) and abs(env.posterior(back) - it["posterior"]) < 1e-12
                else:
                    ok = (back["prior"] == it["world"]["prior"] and facts(back, form) == facts(it["world"], form)
                          and abs(env.posterior(read_world(back, MEANS)) - it["lexicon"]["posterior"]) < 1e-12
                          and (back["key"] == [tuple(x) for x in LEXICON] if form == "keyed" else back["key"] == []))
                    shown = sorted(int(x) for x in re.findall(r"(\d+)%", text))
                    want = sorted([round(it["world"]["prior"] * 100)] + (key_numbers if form == "keyed" else []))
                    ok = ok and shown == want and not any("a" in s or "b" in s for s in given["world"]["statements"])
                if not ok:
                    failed.append((it["id"], domain, form))
                if any(v in text for ref in (it["posterior"], it["lexicon"]["posterior"]) for v in (f"{ref:.4f}", f"{ref:.3f}", f"{ref * 100:.1f}%")):
                    leaks.append((it["id"], domain, form))
                longest[form] = max(longest[form], len(text))
    cond("9 round trip", not failed and not leaks, {"renderings": texts, "failed": len(failed), "examples": failed[:4], "showing_a_reference": len(leaks)})
    refused = 0
    for form in FORMS:
        try:
            render(blind(items[0], form), form, "corporate")
        except SystemExit:
            refused += 1
    cond("10 held-out cover stories refused", refused == len(FORMS), {"held_out": ren.HELD_OUT_DOMAINS, "forms_refusing": refused})
    out["longest_characters"] = longest
    out["passed"] = all(c["pass"] for c in out["conditions"].values())
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[check] longest rendering by form, characters: {longest}")
    print(f"[check] {'ALL PASS' if out['passed'] else 'FAILED'}; written to {OUT / a.name / 'check.json'}")
    sys.exit(0 if out["passed"] else 1)


# ---------------------------------------------------------------- stats, build, show

def stats(a: argparse.Namespace) -> None:
    env.need_drive()
    items = load(a.name)
    table = stats_table(items)
    print(f"{a.name}: {len(items)} items. The gap between the two references, and each reader of the words against the lexicon "
          "reference: excess Brier loss (share of items more than 0.10 from it)")
    for key, row in table.items():
        g = row["gap"]
        cells = "  ".join(f"{k} {row[k]['excess_brier']:.4f} ({row[k]['far']:.0%})" for k in ("cautious", "bold", "prior_only", "independent", "votes", "strongest"))
        print(f"  {key:10s} n {row['n']:3d}  gap: mean {g['mean_abs_log_odds']:.3f}, median {g['median_abs_log_odds']:.3f} log-odds, "
              f"beyond 0.10 {g['beyond_0.10_log_odds']:.0%}, excess Brier {g['excess_brier_of_the_lexicon_reader']:.4f}  |  {cells}")
    n = {s: sorted({len(it["world"]["statements"]) for it in items if it["cell"]["size"] == s}) for s in SIZES}
    own = {s: sorted({sum(x["role"] == "direct" for x in it["world"]["statements"]) for it in items if it["cell"]["size"] == s}) for s in SIZES}
    print("  statements per item:", n, " sources of their own:", own)
    (OUT / a.name / "stats.json").write_text(json.dumps(table, indent=1), encoding="utf-8")


def build(a: argparse.Namespace) -> None:
    env.need_drive()
    items = draw_set("dev", a.draw, a.reps)
    d = OUT / a.name
    d.mkdir(parents=True, exist_ok=True)
    text = dump(items)
    (d / "items.jsonl").write_text(text, encoding="utf-8")
    manifest = {"experiment": "EXP-0103", "version": VERSION, "split": "dev", "draw": a.draw, "reps": a.reps, "items": len(items),
                "relaxed": sum(it["bin_relaxed"] for it in items), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "lexicon": [list(x) for x in LEXICON],
                "sha256_fixed_texts": hashlib.sha256(json.dumps([CHANCE, IN_WORDS, OPEN, KEY], sort_keys=True).encode()).hexdigest(),
                "python": sys.version.split()[0], "numpy": np.__version__}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"[build] {len(items)} items to {d / 'items.jsonl'}; {manifest['relaxed']} with a relaxed bin; sha256 {manifest['sha256'][:16]}")


def show(a: argparse.Namespace) -> None:
    env.need_drive()
    for it in load(a.name):
        if it["id"] == a.id:
            print(f"[{it['id']}  family {it['family']}  cell {it['cell']}  cover story {a.domain or ren.domain_of(it)}]")
            print(f"[reference of the drawn rates {it['posterior']:.4f}; lexicon reference {it['lexicon']['posterior']:.4f}; gap {it['gap']:+.3f} log-odds; "
                  f"cautious reader {it['readers']['cautious']:.4f}; bold reader {it['readers']['bold']:.4f}]")
            for form in ((a.form,) if a.form else FORMS):
                print(f"\n--- {form} ---\n" + render(blind(it, form), form, a.domain))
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
            s.add_argument("--reps", type=int, default=REPS)
            s.add_argument("--draw", type=int, default=DRAW)
        if name == "check":
            s.add_argument("--calibration-reps", type=int, default=200)
            s.add_argument("--min-gap", type=float, default=0.50)
            s.add_argument("--min-cautious", type=float, default=0.25)
            s.add_argument("--min-bold", type=float, default=0.10)
            s.add_argument("--min-double", type=float, default=0.35)
        if name == "show":
            s.add_argument("--id", required=True)
            s.add_argument("--form", default=None, choices=FORMS)
            s.add_argument("--domain", default=None, choices=ren.DEV_DOMAINS)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
