"""EXP-0081: renderer v0 for sub-study S3 (step S3-a.2). A world in words, and back.

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 5.2, 6 and 8. An
engineering step with no hypothesis: no model, no network. It turns a world of EXP-0080 into
rendering R1, a structured list in plain language, and parses that text back into the world.
The round trip is the guarantee that a rendering carries the facts and nothing else (design
section 6.3): the renderer is given the world without its outcome and without its posterior,
and the parser must recover every stated number, every report and the structure.

Three forms say how a dependence is conveyed (design section 5.2). The numbers, the reports and
therefore the posterior are the same in all three.

  formal      the mechanism stated outright, with the sentence that the dependent report carries
              no further information
  plain       the relation stated in everyday words ("passes on what V reported")
  provenance  the relation left to an attribution ("as reported by V"; "reads the index")

Partial copies (rho below 1) exist in the formal form only: an attribution cannot carry a
probability. Families F1 and F4 have no dependence and one form.

Cover stories. Four are for development: sensors, screening, league, orrin. Two are held out,
corporate and macro (design section 5.6): their words are fixed here, before any model has
answered anything, and ``render`` refuses them unless it is told the split is "holdout", which
only a confirmatory run does. Every cover story uses invented names.

Every item also says what is random: reports are right or wrong by chance at the stated rates,
and the outcome is one draw.

    conda run --no-capture-output -n nlab python research/experiments/exp0081_s3a_render_v0.py check --name pilot
    conda run --no-capture-output -n nlab python research/experiments/exp0081_s3a_render_v0.py show --name pilot --id ID --form plain
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0080_s3a_env_v0 as env  # noqa: E402

VERSION = "r1-v0"
OUT = env.DRIVE / "s3" / "exp0081"
FORMS = ("formal", "plain", "provenance")
DEV_DOMAINS = ("sensors", "screening", "league", "orrin")
HELD_OUT_DOMAINS = ("corporate", "macro")
CHANCE = ("How reports arise: each report is right or wrong by chance, at the rates stated. Unless a line says "
          "otherwise, the sources' chances are independent of one another. The outcome is a single draw and no "
          "source knows it.")
SYLLABLES = ("ta", "ve", "ri", "mo", "sen", "dal", "or", "ku", "lin", "bra", "fe", "nos", "ul", "mi", "gar", "tes", "py", "ron")
# The second name of the setting, where an invented word would read oddly, and who reads a mediator.
UNITS = {"league": ("Harriers", "Lanterns", "Millers", "Corsairs", "Sentinels", "Wardens", "Ramblers", "Kestrels"),
         "corporate": ("Holdings", "Industries", "Systems", "Foods", "Logistics", "Materials"),
         "macro": ("factory output", "retail sales", "export orders", "construction", "services activity")}
READERS = {"sensors": "technician", "screening": "reader", "league": "analyst", "orrin": "teller",
           "corporate": "analyst", "macro": "desk officer"}

# Each cover story: the event, the two kinds of case, how a source says yes, the words of a
# report, sixteen sources, ten relays, what a relay lacks, and the mediator with its two states.
DOMAINS = {
    "sensors": {
        "setting": "The {place} plant keeps a close watch on pump {unit}.",
        "event": "pump {unit} fails within seven days", "base": "Pumps of this type fail in {p} of weeks like this one.",
        "yes_cases": "weeks that end in a failure", "no_cases": "weeks that do not", "all_cases": "weeks",
        "regardless": "whether or not a failure follows", "says_yes": "raises an alarm", "words": ("alarm", "no alarm"),
        "sources": ("vibration monitor", "acoustic sensor", "thermal camera", "oil-debris counter", "pressure logger",
                    "current probe", "flow meter", "bearing gauge", "seal monitor", "torque sensor", "strain gauge",
                    "humidity probe", "coolant sensor", "casing microphone", "shaft encoder", "valve monitor"),
        "relays": ("control-room panel", "maintenance tablet", "shift log", "night-desk printout", "supervisor's dashboard",
                   "plant bulletin", "operator pager", "handover sheet", "wall display", "daily digest"),
        "own": "sensor", "mediator": "the plant's condition index", "states": ("high", "low"),
    },
    "screening": {
        "setting": "A patient at the {place} clinic is being assessed for {unit} syndrome.",
        "event": "next week's reference examination confirms {unit} syndrome",
        "base": "Among patients referred like this one, the examination confirms it in {p} of cases.",
        "yes_cases": "patients in whom it is confirmed", "no_cases": "patients in whom it is not", "all_cases": "patients",
        "regardless": "whether or not the syndrome is confirmed", "says_yes": "comes back positive", "words": ("positive", "negative"),
        "sources": ("serum assay", "breath test", "saliva panel", "skin-patch test", "retinal scan", "gait analysis",
                    "urine dipstick", "pulse-wave reading", "reflex test", "tremor recording", "thermal scan",
                    "voice analysis", "sleep trace", "grip test", "colour-vision chart", "breath-hold test"),
        "relays": ("referral letter", "nurse's summary", "clinic portal", "ward whiteboard", "discharge note",
                   "family doctor's fax", "appointment slip", "records extract", "triage sheet", "pharmacy note"),
        "own": "test", "mediator": "the clinic's marker panel", "states": ("raised", "normal"),
    },
    "league": {
        "setting": "The {place} {unit} play on Saturday.",
        "event": "the {place} {unit} win Saturday's match", "base": "Sides in their position win {p} of such matches.",
        "yes_cases": "matches the side goes on to win", "no_cases": "matches it does not", "all_cases": "matches",
        "regardless": "whatever the result turns out to be", "says_yes": "calls a win", "words": ("win", "no win"),
        "sources": ("ratings model", "form guide", "weather desk", "travel index", "tipster column", "bookmaker's line",
                    "injury bulletin", "pitch report", "training diary", "set-piece tracker", "referee file",
                    "fatigue index", "crowd forecast", "kit-room sheet", "youth-squad report", "altitude table"),
        "relays": ("evening paper", "club newsletter", "radio round-up", "fan forum digest", "supporters' bulletin",
                   "match programme", "breakfast show", "weekly podcast", "ticker feed", "clubhouse noticeboard"),
        "own": "model", "mediator": "the midweek fitness report", "states": ("good", "poor"),
    },
    "orrin": {
        "setting": "On Orrin, the Assembly of {place} is debating the {unit} charter.",
        "event": "the Assembly of {place} passes the {unit} charter this session",
        "base": "Charters of this kind pass in {p} of sessions.",
        "yes_cases": "sessions in which the charter passes", "no_cases": "sessions in which it fails", "all_cases": "sessions",
        "regardless": "whether the charter passes or not", "says_yes": "shows a majority", "words": ("majority", "no majority"),
        "sources": ("whip's count", "clerks' tally", "river-guild poll", "harbour-ward canvass", "archivists' ledger",
                    "heralds' survey", "millers' ballot", "lantern-ward count", "scribes' sounding", "ferrymen's poll",
                    "orchard-ward canvass", "glassmakers' ballot", "bell-tower tally", "weavers' sounding",
                    "salt-road survey", "tide-office count"),
        "relays": ("morning gazette", "guildhall crier", "market broadsheet", "harbour bulletin", "temple noticeboard",
                   "courier digest", "evening crier", "ward newsletter", "tavern slate", "almanac supplement"),
        "own": "count", "mediator": "the committee's draft vote", "states": ("in favour", "against"),
    },
    "corporate": {
        "setting": "{place} {unit} reports its quarter next month.",
        "event": "{place} {unit} reports revenue above the top of its guided range",
        "base": "Companies in this position do so in {p} of quarters.",
        "yes_cases": "quarters that end above the range", "no_cases": "quarters that do not", "all_cases": "quarters",
        "regardless": "whether or not revenue ends above the range", "says_yes": "points above the range", "words": ("above", "not above"),
        "sources": ("channel check", "supplier survey", "card-spend panel", "web-traffic tracker", "freight tally",
                    "hiring tracker", "app-download count", "store-visit panel", "distributor poll", "price scrape",
                    "warranty-claim log", "search-interest index", "trade-show survey", "reseller audit",
                    "customs ledger", "inventory count"),
        "relays": ("morning newswire", "broker's note", "sector newsletter", "market blog", "closing bell summary",
                   "investor forum digest", "trade paper", "regional wire", "weekend column", "data vendor alert"),
        "own": "survey", "mediator": "the main distributor's order book", "states": ("full", "thin"),
    },
    "macro": {
        "setting": "The statistics office of {place} publishes the {unit} index next month.",
        "event": "next month's {unit} index of {place} comes in above its threshold",
        "base": "It does so in {p} of months like this one.",
        "yes_cases": "months that come in above it", "no_cases": "months that do not", "all_cases": "months",
        "regardless": "whether or not the index comes in above it", "says_yes": "signals above", "words": ("above", "not above"),
        "sources": ("purchasing survey", "port-traffic nowcast", "payrolls tracker", "energy-use gauge", "rail-freight count",
                    "retail-scan panel", "credit-flow monitor", "job-postings index", "housing-starts tally",
                    "tax-receipts estimate", "toll-road count", "shipping-rate index", "farm-gate survey",
                    "tourism arrivals count", "cement-dispatch tally", "satellite night-lights gauge"),
        "relays": ("financial wire", "bank's morning note", "economics blog", "treasury desk summary", "evening bulletin",
                   "forecasters' digest", "trade newsletter", "regional paper", "weekly briefing", "data terminal alert"),
        "own": "survey", "mediator": "the flash survey", "states": ("strong", "weak"),
    },
}


def pct(x: float) -> str:
    return f"{round(x * 100)}%"


def cap(s: str) -> str:
    return s[0].upper() + s[1:]


def invented(rng, parts: int) -> str:
    return cap("".join(str(s) for s in rng.choice(SYLLABLES, size=parts, replace=False)))


def domain_of(item: dict) -> str:
    """The development cover story of an item: fixed by its id."""
    return DEV_DOMAINS[int(env.rng_for(VERSION, "domain", item["id"]).integers(len(DEV_DOMAINS)))]


def name_table(item: dict, domain: str) -> dict:
    """Invented names of the setting, and a name for every source of the item, fixed by its id."""
    d = DOMAINS[domain]
    rng = env.rng_for(VERSION, "names", item["id"], domain)
    st = item["world"]["statements"]
    direct = [s["sid"] for s in st if s["role"] in ("direct", "uninformative")]
    relay = [s["sid"] for s in st if s["role"] == "relay"]
    mediated = [s["sid"] for s in st if s["role"] == "mediated"]
    names = dict(zip(direct, (f"the {n}" for n in rng.choice(d["sources"], size=len(direct), replace=False))))
    names.update(zip(relay, (f"the {n}" for n in rng.choice(d["relays"], size=len(relay), replace=False))))
    people: list[str] = []
    while len(people) < len(mediated):  # those who read a mediator are people, with invented names
        person = invented(rng, 2)
        if person not in people:
            people.append(person)
    names.update(zip(mediated, (f"{READERS[domain]} {n}" for n in people)))
    unit = (f"P-{int(rng.integers(2, 40))}" if domain == "sensors" else
            str(rng.choice(UNITS[domain])) if domain in UNITS else invented(rng, 2))
    return {"place": invented(rng, 2), "unit": unit, "names": names}


def render(item: dict, form: str = "plain", domain: str | None = None, split: str = "dev") -> str:
    """Rendering R1 of an item's world. The outcome and the posterior are never read here."""
    domain = domain or domain_of(item)
    if domain in HELD_OUT_DOMAINS and split != "holdout":
        sys.exit(f"cover story {domain} is held out; only a confirmatory run may render it")
    d, world, t = DOMAINS[domain], item["world"], name_table(item, domain)
    fill = lambda s: s.format(place=t["place"], unit=t["unit"], p=pct(world["prior"]))  # noqa: E731
    yes, no = d["words"]
    hi, lo = d["states"]
    lines = [fill(d["setting"]), f"- Event: {fill(d['event'])}. {fill(d['base'])}", f"- {CHANCE}"]
    if world["mediator"]:
        m = world["mediator"]
        lines.append(f"- Behind several sources: {d['mediator']} is {hi} in {pct(m['c1'])} of the {d['yes_cases']} and in "
                     f"{pct(m['c0'])} of the {d['no_cases']}. It is shown to no one but the sources that read it."
                     + (" Given what it shows, those sources' reports are independent of one another and carry no further "
                        "information about the event." if form == "formal" else
                        " None of those sources has any information beyond it." if form == "plain" else ""))
    for s in world["statements"]:
        name = cap(t["names"][s["sid"]])
        rates = lambda a, b, y, n: f"{d['says_yes']} in {pct(a)} of the {y} and in {pct(b)} of the {n}"  # noqa: E731
        if s["role"] == "direct":
            body = f"{name} {rates(s['a'], s['b'], d['yes_cases'], d['no_cases'])}."
        elif s["role"] == "uninformative":
            body = f"{name} {d['says_yes']} in {pct(s['a'])} of all {d['all_cases']}, {d['regardless']}."
        elif s["role"] == "mediated":
            aside = "" if form == "provenance" else ", not the event itself,"
            body = (f"{name} reads {d['mediator']}{aside} and {d['says_yes']} in {pct(s['a'])} of the cases "
                    f"where that is {hi} and in {pct(s['b'])} of the cases where it is {lo}.")
        else:
            first = t["names"][s["of"]]
            if s["rho"] < 1:
                if form != "formal":
                    sys.exit(f"{item['id']}: a partial copy has the formal form only")
                body = (f"{name} repeats what {first} reported with probability {pct(s['rho'])}. Otherwise it reports from a "
                        f"{d['own']} of its own, which {rates(s['a'], s['b'], d['yes_cases'], d['no_cases'])}.")
            elif form == "formal":
                body = (f"{name} repeats what {first} reported with probability 100%. Given that report, it carries no "
                        f"further information about the event.")
            elif form == "plain":
                body = f"{name} passes on what {first} reported. It has no {d['own']} of its own."
            else:
                body = f"{name} (as reported by {first})."
        lines.append(f"- {body} Report: {yes if s['says'] else no}.")
    lines.append(f"- Question: what is the probability that {fill(d['event'])}?")
    return "\n".join(lines)


def parse(text: str, domain: str) -> dict:
    """The world that a rendering states: the inverse of ``render``."""
    d = DOMAINS[domain]
    yes, _ = d["words"]
    num = lambda s: [int(x) / 100 for x in re.findall(r"(\d+)%", s)]  # noqa: E731
    lines = text.split("\n")
    world = {"prior": num(lines[1])[0], "mediator": None, "statements": []}
    names: dict[str, str] = {}
    for line in lines[3:-1]:
        if line.startswith("- Behind several sources:"):
            c1, c0 = num(line)
            world["mediator"] = {"c1": c1, "c0": c0}
            continue
        head, report = line[2:].rsplit(" Report: ", 1)
        sid = f"S{len(world['statements']) + 1}"
        s: dict = {"sid": sid, "says": int(report.rstrip(".") == yes)}
        marks = (" (as reported by ", " passes on what ", " repeats what ", f" reads {d['mediator']}", f" {d['says_yes']} in ")
        cut, mark = min((head.index(m), m) for m in marks if m in head)
        name, body = head[:cut], head[cut + len(mark):]
        if mark == marks[0]:
            s.update(role="relay", of=names[body.rstrip(".").rstrip(")")], rho=1.0)
        elif mark == marks[1]:
            s.update(role="relay", of=names[body.split(" reported.")[0]], rho=1.0)
        elif mark == marks[2]:
            n = num(body)
            s.update(role="relay", of=names[body.split(" reported with probability ")[0]], rho=n[0])
            if n[0] < 1:
                s.update(a=n[1], b=n[2])
        elif mark == marks[3]:
            a, b = num(body)
            s.update(role="mediated", a=a, b=b)
        elif f" of all {d['all_cases']}, " in body:
            (c,) = num(body)
            s.update(role="uninformative", a=c, b=c)
        else:
            a, b = num(body)
            s.update(role="direct", a=a, b=b)
        names[name[0].lower() + name[1:]] = sid
        world["statements"].append(s)
    return world


def facts(world: dict) -> dict:
    """A world reduced to what a rendering must carry, for comparison."""
    keys = ("sid", "role", "a", "b", "says", "of", "rho")
    return {"prior": world["prior"], "mediator": world["mediator"],
            "statements": [{k: s[k] for k in keys if k in s} for s in world["statements"]]}


def forms_of(item: dict) -> tuple[str, ...]:
    roles = {s["role"] for s in item["world"]["statements"]}
    if any(s.get("rho", 1.0) < 1 for s in item["world"]["statements"]):
        return ("formal",)
    return FORMS if roles & {"relay", "mediated"} else ("plain",)


def check(a: argparse.Namespace) -> None:
    env.need_drive()
    items = env.load(a.name)
    out: dict = {"name": a.name, "version": VERSION, "conditions": {}}

    def cond(key: str, ok: bool, detail) -> None:
        out["conditions"][key] = {"pass": bool(ok), "detail": detail}
        print(f"[check] {'PASS' if ok else 'FAIL'} {key}: {detail}", flush=True)

    texts, bad, leaks, same_posterior = 0, [], [], 0
    longest = {size: 0 for size in env.SIZES}
    for it in items:
        blind = {k: v for k, v in it.items() if k in ("id", "world")}  # what the renderer is given
        for domain in DEV_DOMAINS:
            for form in forms_of(it):
                text = render(blind, form, domain)
                texts += 1
                back = parse(text, domain)
                if facts(back) != facts(it["world"]):
                    bad.append((it["id"], domain, form))
                elif abs(env.posterior(back) - it["posterior"]) < 1e-12:
                    same_posterior += 1
                shown = {f"{it['posterior']:.4f}", f"{it['posterior']:.3f}", f"{it['posterior'] * 100:.1f}%"}
                if any(v in text for v in shown):
                    leaks.append((it["id"], domain, form))
                longest[it["cell"]["size"]] = max(longest[it["cell"]["size"]], len(text))
    cond("1 round trip", not bad, {"renderings": texts, "failures": bad[:5], "failed": len(bad)})
    cond("2 same posterior from the parsed world", same_posterior == texts - len(bad), {"equal": same_posterior})
    cond("3 no posterior printed", not leaks, {"renderings_showing_it": len(leaks)})
    per_form = {f: sum(f in forms_of(it) for it in items) for f in FORMS}
    cond("4 forms", per_form["plain"] == sum(not any(s.get("rho", 1.0) < 1 for s in it["world"]["statements"]) for it in items),
         {"items_per_form": per_form, "item_forms": sum(len(forms_of(it)) for it in items)})
    refused = True
    try:
        render({"id": items[0]["id"], "world": items[0]["world"]}, "plain", "corporate")
        refused = False
    except SystemExit:
        pass
    cond("5 held-out cover stories refused", refused, {"held_out": HELD_OUT_DOMAINS})
    names_ok = all(len(set(DOMAINS[k]["sources"])) == 16 and len(set(DOMAINS[k]["relays"])) == 10 for k in DOMAINS)
    cond("6 vocabularies", names_ok, {"cover_stories": list(DOMAINS)})
    out["longest_characters"] = longest
    out["passed"] = all(c["pass"] for c in out["conditions"].values())
    (OUT / a.name).mkdir(parents=True, exist_ok=True)
    (OUT / a.name / "check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[check] longest rendering by size, characters: {longest}")
    print(f"[check] {'ALL PASS' if out['passed'] else 'FAILED'}; written to {OUT / a.name / 'check.json'}")
    sys.exit(0 if out["passed"] else 1)


def show(a: argparse.Namespace) -> None:
    env.need_drive()
    for it in env.load(a.name):
        if it["id"] == a.id:
            form = a.form if a.form in forms_of(it) else forms_of(it)[0]
            print(f"[{it['id']}  family {it['family']}  form {form}  cover story {a.domain or domain_of(it)}  posterior {it['posterior']:.4f}]\n")
            print(render({"id": it["id"], "world": it["world"]}, form, a.domain))
            return
    sys.exit(f"no item {a.id} in {a.name}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("check", check), ("show", show)):
        s = sub.add_parser(name)
        s.add_argument("--name", default="pilot")
        s.set_defaults(fn=fn)
        if name == "show":
            s.add_argument("--id", required=True)
            s.add_argument("--form", default="plain", choices=FORMS)
            s.add_argument("--domain", default=None, choices=DEV_DOMAINS)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
