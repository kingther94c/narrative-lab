"""S0-E006: what do the words of an earnings release add to its numbers, for a forecaster? Releases cut by code, one commercial model.

Registry: research/registry/experiment_registry.md, entry S0-E006. Nothing here calls a model: `prepare` writes the prompts, S2's headless transport sends them, `score` reads the replies.

    P="conda run --no-capture-output -n nlab python research/experiments"
    $P/s0_e006_numbers_or_words.py check          # cuts every release, prints counts, writes a sample to read; no call file
    $P/s0_e006_numbers_or_words.py prepare        # items, then emit (run s0e006)
    $P/exp0027_s2a_cli_dispatch_v2.py run --run s0e006
    $P/exp0023_s2a_dispatch.py ingest --run s0e006
    $P/s0_e006_numbers_or_words.py score
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import random
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0022_s2a_sanitiser as e22  # noqa: E402
import exp0023_s2a_dispatch as e23  # noqa: E402
import exp0024_s2b_recall_probe as e24  # noqa: E402
import exp0026_s2b_views as e26  # noqa: E402
import exp0036_s2b_skill_v1 as e36  # noqa: E402
import exp0129_s2_lineup as e129  # noqa: E402

OUT, RUN, SEED = e23.DRIVE / "s0" / "e006", "s0e006", 20270102
ARMS = ("name", "full", "tables", "figures", "prose", "nolook", "placebo", "previous")
WORD, RULE = re.compile(r"[A-Za-z]{2,}"), re.compile(r"^[\s─]+$")
SENT = re.compile(r"(?<=[.!?”\"])(?<!U\.S\.)(?<!Inc\.)(?<!No\.)(?<!Mr\.)(?<!Ms\.)(?<!Dr\.)(?<!Co\.)(?<!Corp\.)\s+(?=[A-Z“\"•])")
FIGURE = re.compile(r"\$?\d[\d,.]*\s*(?:%|percent|million|billion|thousand|basis|bps|points?|cents|per share|x\b)|\$\s?\d|\b\d+\.\d+\b", re.I)
AHEAD = re.compile(r"\b(guidance|outlook|we expect|(?:is|are|now|currently|still) expect(?:ed|s|ing)?|expects?(?! to (?:file|report|release|host|announce its))|expecting|expectations? (?:for|of)|anticipat(?:e|es|ing)|(?:is|are) anticipated|forecast(?:s|ing)? (?!period)|(?:we|company|management) (?:project|target|plan|intend|aim)s?\b|(?:is|are) (?:projected|targeted|targeting|planned)|on track|next (?:quarter|year|fiscal)|(?:coming|remaining|upcoming) (?:quarter|year|month)s?|second half of (?:the year|20\d\d|fiscal)|back half|(?:rest|remainder|balance) of (?:the|this|20\d\d|fiscal)|going forward|looking (?:ahead|forward)|(?:well|strongly) positioned|confident|visibility|will)\b", re.I)
RANGE = re.compile(r"\b(?:range of|between|from|of)\s+(?:approximately\s+)?\$?[\d.,]+\s*(?:%|percent|million|billion)?\s*(?:to|and|-|–)\s*\$?[\d.,]+", re.I)
PAST = re.compile(r"\b(?:was|were|increased|decreased|grew|rose|fell|declined|compared|versus|reported|repurchased|paid|returned|ended|averaged|improved|expanded|year[- ]over[- ]year|yoy|prior[- ]year)\b|\b(?:up|down) \d", re.I)
# a future tense that says nothing about the business: calls, web pages, dividends, filings
NOT_AHEAD = re.compile(r"\b(webcast|conference call|replay|dial|live call|website|web site|investor relations|shareholders? of record|stockholders? of record|payable|form 10-[qk]|press release|in isolation|useful to investors|suspected adverse|exceeded|prior guidance was)\b", re.I)
TABLE_AHEAD = re.compile(r"\b(guidance|outlook|forecast|expected range)\b", re.I)
LEGAL = re.compile(r"^\W*(?:cautionary|safe harbor|forward[- ]looking|about\b|non[- ]gaap|use of non|conference call|webcast|contacts?\b|investor|media|note regarding|explanation of|definitions?|basis of presentation)", re.I)
LEGAL_TEXT = re.compile(r"private securities litigation reform act|actual results (?:could|may|to) differ|forward[- ]looking statements|undertakes? no obligation|generally accepted accounting principles|non[- ]gaap|(?:is|are) defined as|we define|useful (?:to|for|because|information)|similarly titled|investor relations|webcast|conference call|in isolation|suspected adverse|headquartered in|(?:please )?(?:refer to|see) (?:the|note|our|“|\"|non|additional)", re.I)


def words(t: str) -> int:
    return len(WORD.findall(t))


def cut(text: str) -> list[dict]:
    """The release as pieces in order: tables (with the heading line over them) and sentences. Every character that is not white space is in one piece."""
    raw: list[dict] = []
    for block in re.split(r"\n\s*\n", text):
        group: list[str] = []
        kind = ""
        for line in block.split("\n"):
            if not line.strip():
                continue
            cells = len(re.findall(r"\S\s{3,}\S", line))
            # an indented line is a table row, unless it is running text that only sits inside a layout table
            k = kind if RULE.match(line) and kind else "table" if (line.startswith("  ") or RULE.match(line)) and not (words(line) >= 15 and cells == 0) else "text"
            if k != kind and group:
                raw.append({"kind": kind, "text": "\n".join(group)})
                group = []
            kind = k
            group.append(line.rstrip())
        if group:
            raw.append({"kind": kind, "text": "\n".join(group)})
    out: list[dict] = []
    legal = section = lead = False                         # under a legal heading; under an outlook heading; after "we expect the following:"
    for i, p in enumerate(raw):
        if p["kind"] == "table":
            head = out[-1] if out and out[-1]["kind"] == "heading" else None
            out.append({"kind": "table", "text": p["text"], "ahead": bool(TABLE_AHEAD.search(p["text"][:400] + " " + (head["text"] if head else "")))})
            if head:
                head["over_table"] = True
            continue
        t = p["text"].strip()
        if words(t) <= 14 and not re.search(r"[.;]$", t) and not t.startswith("•"):
            section, lead = bool(TABLE_AHEAD.search(t)) and not re.search(r"\b(results|reports?|reported|highlights|recap|announces?)\b", t, re.I), False
            legal = not section and bool(LEGAL.match(t) or LEGAL_TEXT.search(t))
            out.append({"kind": "heading", "text": t, "over_table": False, "legal": legal})
            continue
        bullet = bool(re.match(r"^[•◦▪\-–*○■●]", t))
        lead = lead and bullet
        for j, s in enumerate(SENT.split(re.sub(r"\s*\n\s*", " ", t))):
            fig = bool(FIGURE.search(s))
            block_legal = legal or (not fig and bool(LEGAL.match(s) or LEGAL_TEXT.search(s)))
            told = bool(AHEAD.search(s)) and not NOT_AHEAD.search(s)
            ahead = not block_legal and (told or ((lead or (section and (fig or bullet)) or (fig and bool(RANGE.search(s)))) and not PAST.search(s)))
            out.append({"kind": "sentence", "text": s, "figure": fig, "ahead": ahead, "legal": block_legal, "start": j == 0})
            if told and s.rstrip().endswith(":"):
                lead = True
    return out


def join(ps: list[dict]) -> str:
    """Pieces back into text: sentences of one paragraph run on, everything else stands apart."""
    t = ""
    for p in ps:
        t += (" " if p["kind"] == "sentence" and not p["start"] and t and not t.endswith("\n") else "\n\n") + p["text"]
    return t.strip()


def first(ps: list[dict]) -> list[dict]:
    """A paragraph whose first sentence was removed still starts on its own line."""
    out, fresh = [], True
    last = None
    for p in ps:
        if p["kind"] == "sentence":
            out.append({**p, "start": p["start"] or last is None or last.get("para") != p.get("para")})
        else:
            out.append(p)
        last = p
    return out


def arms(ps: list[dict], rng: random.Random) -> tuple[dict[str, str], dict]:
    n = 0
    for p in ps:
        if p["kind"] != "sentence" or p["start"]:
            n += 1
        p["para"] = n
    tab = lambda p: p["kind"] == "table" or (p["kind"] == "heading" and p["over_table"])  # noqa: E731
    gone = [p for p in ps if p["kind"] in ("sentence", "table") and p["ahead"]]
    # the placebo loses as many words of running text and as many characters of tables, drawn from what is neither outlook nor legal text
    need_w, need_c = sum(words(p["text"]) for p in gone if p["kind"] == "sentence"), sum(len(p["text"]) for p in gone if p["kind"] == "table")
    other = [p for p in ps if p["kind"] == "sentence" and not p["ahead"] and not p["legal"]]
    others = [p for p in ps if p["kind"] == "table" and not p["ahead"]]
    rng.shuffle(other)
    rng.shuffle(others)
    drop, w, c = [], 0, 0
    for p in other:
        if w >= need_w:
            break
        drop.append(id(p))
        w += words(p["text"])
    for p in others:
        if c + len(p["text"]) / 2 > need_c:
            continue
        drop.append(id(p))
        c += len(p["text"])
    g = {id(p) for p in gone}
    keep = {"full": lambda p: True, "tables": tab, "figures": lambda p: tab(p) or (p["kind"] == "sentence" and p["figure"]), "prose": lambda p: p["kind"] != "table",
            "nolook": lambda p: id(p) not in g, "placebo": lambda p: id(p) not in set(drop)}
    texts = {a: join(first([p for p in ps if f(p)])) for a, f in keep.items()}
    info = {"table_chars": sum(len(p["text"]) for p in ps if p["kind"] == "table"), "prose_words": sum(words(p["text"]) for p in ps if p["kind"] == "sentence"),
            "legal_words": sum(words(p["text"]) for p in ps if p["kind"] == "sentence" and p["legal"]), "figure_words": sum(words(p["text"]) for p in ps if p["kind"] == "sentence" and p["figure"]),
            "ahead_words": need_w, "ahead_table_chars": need_c, "placebo_words": w, "placebo_table_chars": c, "ahead_sentences": sum(p["kind"] == "sentence" for p in gone)}
    return texts, info


def previous_prose(ep: dict, lab: dict) -> str | None:
    """The running text of the release one quarter earlier, if it is on the drive."""
    for r in lab.get(ep["cik"], []):
        d = (dt.date.fromisoformat(ep["quarter_end"]) - dt.date.fromisoformat(r["quarter_end"])).days
        if 75 <= d <= 110 and e22.text_path(r):
            t = e36.release_text(r)
            if e26.EARNINGS.search(t) and len(t) <= e26.MAX_CHARS:
                return join([p for p in cut(t) if p["kind"] == "heading" or (p["kind"] == "sentence" and not p["legal"])])
    return None


INTRO = ("You are an analyst working for a portfolio manager. Below is material from an earnings release for one quarter of one company. It may be only part of the release. "
         "Work with what is given.")
HEAD = "Company: {name} (ticker {ticker}). Quarter reported: ended {end}. Release dated {filed}."


def prompt(head: str, text: str | None, prev: str | None = None) -> str:
    """The same words around every arm, so that only the material differs."""
    block, _ = e36.considerations()
    body = head + ("\n\nThe material:\n\n" + text if text else "\n\nNo text of the release is given.")
    body += f"\n\nFor reference, the running text of the company's release one quarter earlier:\n\n{prev}" if prev else ""
    return INTRO + "\n\n" + e36.QUESTIONS.format(this="named below") + "\n\n" + block + "\n\n" + body


def episodes() -> list[dict]:
    return [k for k in e26.load(e36.OUT / "key.jsonl") if k["group"] == "clean"]


def build() -> tuple[list[dict], list[dict]]:
    rel = collections.defaultdict(list)
    for r in e26.load(e22.LIST):
        if r.get("quarter_end") and r.get("side") in e22.SIDES:
            rel[r["cik"]].append(r)
    import exp0140_s2_older_learner as e140
    for r in e140.candidates():
        rel[r["cik"]].append(r)
    rows, items = [], []
    zf = zipfile.ZipFile(e22.BULK)
    for k in episodes():
        t = e36.release_text(k)
        ps = cut(t)
        lost = len(re.sub(r"\s", "", t)) - len(re.sub(r"\s", "", "".join(p["text"] for p in ps)))
        a, info = arms(ps, random.Random(f"{SEED}-{k['accession']}"))
        prev = previous_prose(k, rel)
        ok = info["table_chars"] >= 1000 and info["prose_words"] - info["legal_words"] >= 150
        rows.append({"i": k["i"], "cik": k["cik"], "usable": ok, "lost_characters": lost, "has_previous": prev is not None, **info, "chars": {x: len(v) for x, v in a.items()}})
        if ok:
            name, ticker = e24.company(zf, k["cik"])
            head = HEAD.format(name=name, ticker=ticker, end=k["quarter_end"], filed=k["filing_date"])
            for x in ARMS:
                if x == "previous" and prev is None:
                    continue
                items.append({"id": f"{x}-{k['i']:03d}", "cik": k["cik"], "prompt": prompt(head, {"name": None, "previous": a["full"]}.get(x, a.get(x)), prev if x == "previous" else None)})
    return rows, items


def check(_: argparse.Namespace) -> None:
    e23.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, items = build()
    u = [r for r in rows if r["usable"]]
    q = lambda f: [round(float(x), 3) for x in np.percentile([f(r) for r in u], [10, 50, 90])]  # noqa: E731
    rep = {"episodes": len(rows), "usable": len(u), "companies": len({r["cik"] for r in u}), "calls_by_arm": dict(collections.Counter(i["id"].split("-")[0] for i in items)), "calls": len(items),
           "characters_lost_by_cutting_max": max(r["lost_characters"] for r in rows), "p10_p50_p90": {
               "prose words": q(lambda r: r["prose_words"]), "of them legal": q(lambda r: r["legal_words"] / r["prose_words"]), "with a figure": q(lambda r: r["figure_words"] / r["prose_words"]),
               "outlook words": q(lambda r: r["ahead_words"]), "placebo words": q(lambda r: r["placebo_words"]), "outlook table chars": q(lambda r: r["ahead_table_chars"]), "placebo table chars": q(lambda r: r["placebo_table_chars"]),
               **{f"length of {a}, share of full": q(lambda r, a=a: r["chars"][a] / r["chars"]["full"]) for a in ("tables", "figures", "prose", "nolook", "placebo")}},
           "no outlook found": sum(r["ahead_words"] + r["ahead_table_chars"] == 0 for r in u), "approx input tokens": round(sum(len(i["prompt"]) for i in items) / 3.6)}
    (OUT / "check.json").write_text(json.dumps({"summary": rep, "rows": rows}, indent=1))
    print(json.dumps(rep, indent=1))


def prepare(a: argparse.Namespace) -> None:
    """Fixes the run: a company's calls stand together in shuffled order, companies in shuffled order."""
    check(a)
    rows, items = build()
    rng, per = random.Random(SEED), collections.defaultdict(list)
    for it in items:
        per[it["cik"]].append(it)
    order = sorted(per)
    rng.shuffle(order)
    out = []
    for b, c in enumerate(order):
        rng.shuffle(per[c])
        out += [{"id": f"q{b:03d}-{it['id']}", "agent": e26.PM, "prompt": it["prompt"]} for it in per[c]]
    (OUT / "items.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
    reg = (Path(__file__).resolve().parents[1] / "registry" / "experiment_registry.md").read_text(encoding="utf-8")
    entry = reg[reg.index("## S0-E006 "):]
    entry = entry[: entry.index("### VERDICT")]
    rec = {"when": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "preregistration": hashlib.sha256(entry.encode()).hexdigest(),
           "script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "items": hashlib.sha256((OUT / "items.jsonl").read_bytes()).hexdigest(), "calls": len(out)}
    (OUT / "record.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))
    e23.emit(argparse.Namespace(run=RUN, items=str(OUT / "items.jsonl")))


# =============================== scoring ===============================

# what: (the arm without it, the arm with it); positive = the material lowers the Brier score
STEPS = {"sentences with figures": ("tables", "figures"), "wording without figures": ("figures", "full"), "outlook, beyond other text": ("nolook", "placebo"), "the release before": ("full", "previous")}
OTHERS = {"everything over the name": ("name", "full"), "tables over the name": ("name", "tables"), "running text over the name": ("name", "prose"), "all running text over tables": ("tables", "full"),
          "tables over running text": ("prose", "full"), "outlook, plain": ("nolook", "full"), "other text of the same size": ("placebo", "full")}
LITTLE, DRAWS = 0.010, 10_000


def table(reply: dict[str, str]) -> dict:
    """arm -> label -> episode -> probability"""
    return {x: {lab: {k["i"]: e129.prob_in(reply.get(f"{x}-{k['i']:03d}", ""), lab) for k in episodes()} for lab in e36.LABELS} for x in ARMS}


def compare(P: dict, lo: str, hi: str, labels: tuple, loss) -> dict:
    """Mean over companies of loss(lo) - loss(hi), each company the mean of its episodes, each episode the mean of the labels both arms answered."""
    per = collections.defaultdict(list)
    for k in episodes():
        v = []
        for lab in labels:
            y, p, q = k["labels"][lab], P[lo][lab][k["i"]], P[hi][lab][k["i"]]
            if y is not None and not np.isnan(p) and not np.isnan(q):
                v.append(loss(p, y) - loss(q, y))
        if v:
            per[k["cik"]].append(float(np.mean(v)))
    d = np.array([np.mean(per[c]) for c in sorted(per)])
    rng = np.random.default_rng(SEED)
    b = d[rng.integers(0, len(d), (DRAWS, len(d)))].mean(1)
    s = np.abs((d * rng.choice([-1.0, 1.0], (DRAWS, len(d)))).mean(1))
    return {"companies": len(d), "gain": round(float(d.mean()), 4), "ci95": [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])], "ci90": [round(float(x), 4) for x in np.percentile(b, [5, 95])],
            "p": round(float((1 + (s >= abs(d.mean()) - 1e-12).sum()) / (DRAWS + 1)), 5)}


def verdicts(res: dict) -> None:
    """Holm over the registered comparisons."""
    left, stop = len(res), False
    for n in sorted(res, key=lambda n: res[n]["p"]):
        r = res[n]
        r["holm"] = round(min(1.0, r["p"] * left), 5)
        stop = stop or r["holm"] >= 0.05
        left -= 1
        r["verdict"] = ("adds" if r["gain"] > 0 else "hurts") if not stop else "adds little" if r["ci90"][1] < LITTLE else "undecided"


def brier(p: float, y: bool) -> float:
    return (p - y) ** 2


def report(reply: dict[str, str]) -> dict:
    P = table(reply)
    L = e36.LABELS
    main_ = {n: compare(P, *a, L, brier) for n, a in STEPS.items()}
    verdicts(main_)
    lev = {}
    for x in ARMS:
        lev[x] = {}
        for lab in L:
            v = [(P[x][lab][k["i"]], k["labels"][lab]) for k in episodes() if k["labels"][lab] is not None and not np.isnan(P[x][lab][k["i"]])]
            p, y = np.array([a for a, _ in v]), np.array([float(b) for _, b in v])
            lev[x][lab] = {"n": len(v), "brier": round(float(((p - y) ** 2).mean()), 4), "accuracy": round(float(((p > .5) == (y > .5))[p != .5].mean()), 4), "readout": round(float((p * y + (1 - p) * (1 - y)).mean()), 4)} if v else {"n": 0}
    return {"registered": main_, "other": {n: compare(P, *a, L, brier) for n, a in OTHERS.items()},
            "by_label": {n: {lab: compare(P, *a, (lab,), brier) for lab in L} for n, a in {**STEPS, **OTHERS}.items()}, "levels": lev}


def score(_: argparse.Namespace) -> None:
    items = e26.load(OUT / "items.jsonl")
    got = {r["id"].split(".")[0]: r["reply"] for r in e23.records(e23.ROOT / RUN) if r["canary_ok"]}
    miss = [it["id"] for it in items if it["id"] not in got]
    if miss:
        sys.exit(f"{len(miss)} of {len(items)} calls unanswered: no score before all are")
    out = report({i.split("-", 1)[1]: t for i, t in got.items()})
    (OUT / "score.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("registered", "other", "levels")}, indent=1))


def selftest(_: argparse.Namespace) -> None:
    """Invented replies with a known order of the arms: the scorer must find it, and find nothing where there is nothing."""
    rng = np.random.default_rng(1)
    for name, step in (("words help", {"name": 0.0, "tables": .5, "figures": .8, "full": 1.1, "prose": .6, "nolook": .8, "placebo": 1.05, "previous": 1.1}), ("nothing helps", {})):
        rep = {}
        for k in episodes():
            z = rng.normal(0, 1)
            for x in ARMS:
                o = [f"P_{lab.upper()}: {100 / (1 + np.exp(-((1 if k['labels'][lab] else -1) * (.3 + step.get(x, .5)) * .8 + z * .8 + rng.normal(0, .15)))):.0f}" if k["labels"][lab] is not None else f"P_{lab.upper()}: NA" for lab in e36.LABELS]
                rep[f"{x}-{k['i']:03d}"] = "\n".join(o)
        print(name, json.dumps({n: [r["gain"], r["ci90"], r["holm"], r["verdict"]] for n, r in report(rep)["registered"].items()}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("check", check), ("selftest", selftest), ("prepare", prepare), ("score", score)):
        sub.add_parser(name).set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
