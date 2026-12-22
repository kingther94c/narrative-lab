# Sub-study S2: review of the blinding designs and what is left to try

Status: DRAFT for the owner, 2026-12-12, asked for by the owner ("研究一下还有什么盲化方法可以尝试，总结看看是不是之前有什么设计问题"). Written by Claude Fable 5.2 from the
registry, the scripts and the score files on the drive; two tabulations were made for it (§1.1, §1.2), no model was called, no literature was searched. Nothing here changes a
registered result. Claim types: **[finding]** registered, **[fact]** checked for this note, **[judgement]**, **[open]**.

## 1. Design problems in the work so far

### 1.1 The yardstick compares unlike samples **[fact]**

Every leak is "readout on 60 old episodes minus readout on 60 clean ones". The two groups differ in more than date:

| | Old (60) | Clean (60) |
|---|---|---|
| Median revenue rank | 54 | 247 |
| Among the 50 largest | 30 | 3 |
| Companies in both groups | 12 | 12 |
| Share "higher": gross margin / operating margin / net income | 0.59 / 0.66 / 0.62 | 0.47 / 0.68 / 0.75 |

The old set was drawn from the 250 largest (EXP-0026), the clean set from the 500 largest (EXP-0036). EXP-0133 held the size of the change and the code baseline equal, not
company size or the label's base rate. So "old minus clean" has an unknown offset that is not memory, and the registered leaks carry it.

### 1.2 The offset is visible, and it puts "no leak on the other three labels" in doubt **[fact + judgement]**

*Checked by EXP-0138 (2026-12-22), matched companies:* the open text shows no leak found on gross margin and net income and is undecided on operating margin (at most about 0.06); the open text still adds +0.03 to +0.05 over the brief on old episodes on every label, so the two readings below remain open for those labels.

EXP-0135's brief is the arm least open to memory. Its old-minus-clean readout is not 0 on the three earnings-side labels; the full blinded text moves it up by about as much as on revenue:

| Label | Brief, old minus clean | Brief + whole text | Added by the text (90%) |
|---|---|---|---|
| Revenue | +0.05 | +0.17 | +0.12 (0.08 to 0.16) |
| Gross margin | -0.06 | +0.03 | +0.10 (0.05 to 0.15) |
| Operating margin | -0.07 | +0.03 | +0.10 (0.05 to 0.14) |
| Net income | -0.04 | +0.02 | +0.06 (0.01 to 0.11) |

Read as a difference in differences, the text adds 0.06 to 0.10 more on old episodes than on clean ones on every label. On the three labels that lands near 0 only because the
old episodes start lower. Two readings fit: memory leaks on all four labels and an offset hides it on three; or the brief loses more of the old releases' content. The data
cannot tell them apart. Either way the statement "the three labels show no leak" (stage summary §2.3) is weaker than written, and EXP-0137's premise with it. EXP-0137's own
result, no gain from the playbook, does not depend on it.

### 1.3 Designs were dropped by recognition after the bar had moved to use **[fact]**

The owner's bar (2026-12-08) is whether recognition is used, measured by the PM's leak. Tested by the PM's leak: the instruction, altered figures with names (M1, version T),
hidden time (M4), wrong date (M6), the coded base, the brief and its ladder. Dropped on the attacker's hit rate or on code alone, never given a PM arm: de-styling (M2), round-trip
translation (M3), coarse numbers (M5), decoy company (M7), composite company (M8), peer comparison (M10), M1 without names and version N, many views (M11).

### 1.4 Power and noise **[fact]**

- At 60 and 60 a leak's interval is about ±0.065. "No leak found" allowed an upper end of 0.10, the size of the revenue leak itself; the brief's 0.05 (-0.01 to 0.11) is undecided for that reason.
- One sample per prompt; the same prompts moved 0.10 from one day to the next (EXP-0131, 0135). Within-day comparisons hold, levels do not.
- The headless calls ran at effort medium, not the `high` of the agent definitions (EXP-0085).

### 1.5 The two learning tests had little room to win **[judgement]**

- EXP-0136's vocabulary was exactly the regression's features, so the regression was close to the ceiling by construction; nothing read from text could enter a rule.
- EXP-0137's no-playbook arm already carries skill v1's considerations (comparison base, one-offs, guidance), which is most of what a playbook restates. 40 cases, one at a
  time, one chain; lessons were never tested on held-out old cases before being kept, as the S2 plan's strategy F asks.

### 1.6 What stands **[judgement]**

The closed-book recall (EXP-0024, 0127, 0132), recognition from tables or prose alone (EXP-0126), and the within-day, same-episode contrasts: the instruction, time and wrong
date remove nothing against the base (EXP-0128 to 0130), and tables or prose added to the brief raise old episodes far more than clean ones (EXP-0135). Those do not rest on the offset.

## 2. What is left to try, in the order recommended

| | What | Why it is different | Prior | Cost |
|---|---|---|---|---|
| A | **Repair the yardstick first.** Old and clean episodes of the same companies (the 197 clean companies have old releases to pull or on the drive); 150+ pairs; two or three samples per call; all arms on one day; the brief as the offset arm; each episode's closed-book forced probability as a dose: a leak should rise with it | Every later verdict depends on it; settles §1.2 | needed | about 1,500 calls for open text, brief and one design |
| B | **Structured ladder from the brief.** Add code-made, coarse fields one at a time (guidance arithmetic, segment growth in buckets, backlog direction, the call reader's categories), not text. M5's minimal-disclosure search, judged by the PM's leak | EXP-0135 added text and got the leak back; fields that code coarsens were never added stepwise | medium | 120 to 180 calls a step |
| C | **Composite company (M8).** Two or three peers of one quarter summed by code; the label from the sum | Memory of each part does not fix the sum's label when the parts disagree; that sub-sample is the test | medium-low | 60 builds + 240 calls |
| D | **An earlier-cutoff model as the learner.** Not blinding: a Claude model whose cutoff is a year or more earlier has several clean quarters of large-cap history; lessons, prompts and inputs proven there are then confirmed on Opus 5.5's one clean quarter | Gives thousands of clean episodes instead of 200; needs the owner to allow a second model, and its availability on the subscription is unchecked | medium | to be sized |
| E | M1 without names, version N; rewrites (M2, M3) with a PM arm | Completes §1.3 | low: prose and tables each carry the leak (EXP-0135) | 240+ calls each |
| F | Decoy company (M7), peer comparison (M10) | | low: a wrong date did not misdirect memory (EXP-0130) | |

Outside the owner's scope, noted only: companies the model does not remember (small caps, EXP-0024) as learning material for large-cap calls.

## 3. Recommendation **[judgement]**

A before anything else, because §1.2 means the present map of "which labels leak" may be wrong. Then B. D is the only route that enlarges the clean sample and is the
owner's call. S2's pause (2026-12-10) stands until the owner decides.

## 4. Option D looked into (2026-12-14)

The owner, 2026-12-14: "先做A，D也去查一下". Model facts are from the model pages on platform.claude.com, read 2026-12-14; availability was checked with one
"reply ok" call per model through EXP-0027's flags, no study item. **[fact]**

| Model | ID | Reliable knowledge / training data cutoff | Retirement | Answers on the subscription |
|---|---|---|---|---|
| Opus 4.5 | `claude-opus-4-5-20251101` | May 2025 / Aug 2025 | deprecated, retires 2027-01-22 | not tried |
| Opus 4.6 | `claude-opus-4-6` | May 2025 / Aug 2025 | not before 2027-02-05 | yes |
| Sonnet 4.6 | `claude-sonnet-4-6` | Aug 2025 / Jan 2026 | not before 2027-02-17 | yes |
| Opus 4.7 | `claude-opus-4-7` | Jan 2026 / Jan 2026 | not before 2027-04-16 | not tried |
| Opus 4.8 | `claude-opus-4-8` | Jan 2026 / Jan 2026 | not before 2027-05-28 | yes |
| Opus 5 | `claude-opus-5` | May 2026 / May 2026 | not before 2027-07-24 | not tried |
| Opus 5.5 (the PM) | `claude-opus-5-5` | Jun 2026 / Jun 2026 | not before 2027-09-22 | yes |

Labelled episodes of the 500 largest companies by filing window, release on the drive / not yet pulled **[fact]**:

| Filed | On the drive | Not pulled | Clean for |
|---|---|---|---|
| Sep to Dec 2025 | 30 | 322 | Opus 4.6 |
| Jan to Feb 2026 | 0 | 335 | Opus 4.6; Opus 4.8 from February |
| Mar to Jun 2026 | 341 | 58 | Opus 4.6, Opus 4.8 |
| after Jun 2026 | 260 | 10 | every model above |

- **Opus 4.8** is the practical learner: the strongest of the older models, served until at least May 2027, and about 600 clean large-cap episodes already on the drive
  besides Opus 5.5's own quarter (two more quarters). **[judgement]**
- **Opus 4.6** has four clean quarters (about 1,370 episodes, 631 on the drive; the rest needs a pull of releases filed September 2025 to February 2026, which needs the
  owner's word), but it is a weaker model and may be retired from February 2027. **[judgement]**
- Before use, a closed-book probe as EXP-0024 on the chosen model must show that it does not know those quarters' outcomes: a training cutoff is a vendor statement, and
  for Opus 4.6 the training data runs three months past its reliable knowledge. **[open]**
- What the older model learns (a playbook, a prompt, which inputs help) is confirmed on Opus 5.5's clean quarters; a lesson that helps a weaker model may not help a
  stronger one. Using a second model as learner is the owner's decision. **[open]**

## 5. Option D: a learning design on Opus 4.8's clean quarters (DRAFT for the owner, 2026-12-22)

EXP-0139 found no sign that Opus 4.8 knows outcomes of releases filed from February 2026. On the drive: 299 such episodes of the 500 largest companies (releases of the
March 2026 quarter, filed March to June 2026, outcome the June quarter), training and development side, one per company; 154 of the companies are outside EXP-0036's clean
set. A further 297 (mostly February 2026 releases) are not pulled. **[fact]**

Proposed as EXP-0140, nothing run:
- **Learner:** Opus 4.8 with a new roster agent (answers only from the text), EXP-0036's A1 prompt (release and code facts) with a playbook inserted, all four labels.
  Revenue is included: these outcomes are unknown to the learner, so the revenue leak that closed raw replay for Opus 5.5 does not arise.
- **Curriculum:** 150 episodes of the 154 companies outside EXP-0036's clean set, in filing order. Two chains: true outcomes and a placebo (outcomes of another curriculum
  episode). After every 15 cases the learner sees those 15 forecasts and outcomes and revises the playbook (at most 400 words, general lessons, no names or dates):
  10 revisions per chain.
- **Judges:** Opus 4.8 on its other 145 clean episodes, and Opus 5.5 on its 197 clean episodes (EXP-0036's A1), each with no playbook, the true one and the placebo.
- **Primary:** Opus 5.5's pooled readout on the four labels, true playbook minus none, and true minus placebo, 90% intervals, companies resampled. Secondary: the same on
  Opus 4.8's held-out episodes (does the lesson help the learner itself?).
- **Cost:** about 320 learning calls and 1,030 judge calls, about 1,350 in all.
- **Options the owner may add:** a pull of the 297 unpulled releases (a second learning quarter); the call transcripts where Alpha Vantage has them.

**Run as EXP-0140 (2026-12-22), with the pull: "hurts".** The true playbook beat the placebo on both judges, but any playbook lowered the readout below none (Opus
5.5: −0.015 for true, −0.026 for placebo), by making the PM less confident while its directions stayed as right. See the registry entry.
