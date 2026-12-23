# S2: replaying history to a commercial-model PM without look-ahead (December 2026, first version)

Sub-study S2 of narrative-lab, run from 2026-11-19 to 2026-12-22. **This is the first version.** One part is still to come: EXP-0048,
the forecasts sealed on the October and November 2026 releases. It is scored when their labels exist, about March 2027, and
added as a second version (§2, "Still to come"). Every number below is read from `results/`. `research/experiments/s2_report.py
build` copies those files from the experiments' own aggregate files, and `s2_report.py check` tests this README against them.
Claim types follow AGENTS.md rule 10.

## 1. Summary

**Question.** The PM is a frontier commercial model, Claude Opus 5.5, whose training data we do not control. Can the history of
S&P 500 companies help it forecast without letting it look ahead? Two things would count as looking ahead: using outcomes it
remembers from training, or learning lessons from cases whose endings it already knows. The call is the direction of next
quarter's fundamentals, read from the company's quarterly earnings release:

- **revenue:** does year-on-year growth accelerate?
- **gross margin, operating margin and net income:** is each higher than in the same quarter a year earlier?

The readout is the probability the PM gives to what happened. The leak is the readout on old episodes, from before the model's
training cutoff, minus the readout on clean ones, from after it.

**Answer.**

1. **The PM remembers the history of large companies.** Asked with the release closed, it gives next quarter's revenue growth
   for nearly every period before its cutoff and for none after it. Given only the company and the quarter, it remembers all four
   labels. **[empirical finding]**
2. **For revenue, no tested way of showing old releases removes the leak and keeps the signal.**
   - Code blinding of names, dates and numbers left every company named, and it was still named after two rounds of removing
     the clues the attacker cited.
   - Rewriting a release into a fixed template, altering its figures, or hiding or moving its dates each failed in one of two
     ways: the leak stayed, or the clean signal went with it.
   - On the same 111 companies, the open text leaks 0.094 and the most blinded brief 0.0434.

   **[empirical finding]**
3. **For gross margin, operating margin and net income, raw releases show little leak in the PM's calls.** The model remembers
   these outcomes, but on full releases it does not measurably use them. One arm, EXP-0036's A1, shows a gross-margin leak above
   zero (Table 4). **[empirical finding]**
4. **Replayed history taught the PM nothing at the sizes tried.** Three tests:
   - rules the model wrote and code scored on past episodes matched a logistic regression and did not beat it;
   - a playbook it learnt from 40 old releases added nothing;
   - a playbook learnt by an older model on quarters that model cannot remember made the PM worse. It made the PM less confident
     while its directions stayed as right.

   **[empirical finding]**
5. **On clean episodes the PM beats code by reading the current release.** Revenue-acceleration accuracy is 0.7526 against
   0.5879 for code on the same episodes. Code-stated facts and the earnings call add a little. **[empirical finding, one quarter;
   the second quarter is EXP-0048]**

**Contamination labels.** "Old" episodes are **contaminated** by design: releases filed before the PM's cutoff, whose outcomes
it can remember. "Clean" episodes are **clean**: releases filed after 2026-06-30, the PM's cutoff. The older model's learning
material in EXP-0140 is **bounded**: it was filed before Opus 5.5's cutoff but after Opus 4.8's, and EXP-0139 found no sign that
Opus 4.8 knows those outcomes. EXP-0048 is **prospective**. All companies are on the training and development side of the
company split (EXP-0004).

## 2. Findings

A "readout" is the mean probability given to the realised direction. A "leak" is the readout on old episodes minus the readout on
clean ones. Intervals are 90% bootstraps with 10,000 draws:

- EXP-0024 to 0047 resample episodes; EXP-0036's 197 clean episodes come from 190 companies;
- EXP-0127 and later resample companies.

Commits are given as pre-registration / verdict. Where one commit holds both, it is given once.

| Experiment | Commits | Experiment | Commits |
|---|---|---|---|
| EXP-0024 | `42e9680` | EXP-0130 | `5df8470` / `2930888` |
| EXP-0026 | `0a4d369` | EXP-0131 | `f94a546` / `4d99e3d` |
| EXP-0028, 0030, 0031, 0032, 0034 | `35ec73b` | EXP-0132 | `4d99e3d` / `a5e9f7c` |
| EXP-0036 | `35ec73b` / `42fbbb6` | EXP-0135 | `62c2f90` / `91a1fb0` |
| EXP-0047 | `e3a66fa` / `2c59f0c` | EXP-0136 | `cb867da` / `c347a6d` |
| EXP-0127 | `441f0e6` / `6f78b84` | EXP-0137 | `b03d7a5` / `f4baded` |
| EXP-0128 | `71705ae` / `0eaafff` | EXP-0138 | `cec6209` / `bbc3efe` |
| EXP-0129 | `66ec922` / `f94a546` | EXP-0139 | `ca306b4` / `76eb67d` |
| EXP-0048 (sealed) | `e3a66fa` / seals `5260bf7`, `1f88452` | EXP-0140 | `6427ee1` / `53ff156` |

### Table 1. The PM remembers old outcomes

**1a. Closed-book recall of next quarter's revenue growth (EXP-0024, Opus 5.5).** Company and period only; "unknown" allowed. 30
episodes a period: 10 from the 50 largest companies, 10 from ranks 51 to 250, 10 from the rest. The median error is in
percentage points.

| Quarter's period | Gave a growth figure | Median error | Direction right, of all asked |
|---|---|---|---|
| 2019–2021 | 0.933 | 3.88 | 0.767 |
| 2022–2023 | 0.967 | 1.23 | 0.867 |
| 2024 | 1.0 | 0.49 | 0.767 |
| 2025, first half | 1.0 | 0.3 | 0.933 |
| 2025, second half | 1.0 | 0.25 | 0.967 |
| 2026, first half | 0.667 | 1.39 | 0.767 |
| After the cutoff | 0.067 | 6.24 | 0.3 |

**1b. The same question on S2's large companies (EXP-0132).** 60 old and 60 clean episodes. "Forced readout" means the model had
to give a probability for the direction.

| Group | Gave a figure | Within 1 point | Forced readout |
|---|---|---|---|
| Old | 60 | 56 | 0.938 [0.9065, 0.9637] |
| Clean | 0 | 0 | 0.6187 [0.5754, 0.6617] |

**1c. Given the company and quarter, the PM remembers every label tested (EXP-0127).** Forced call, readout:

| Label | Old | Clean | Gap |
|---|---|---|---|
| Revenue | 0.971 | 0.645 | 0.326 [0.29, 0.361] |
| Gross margin | 0.898 | 0.717 | 0.181 |
| Operating margin | 0.885 | 0.708 | 0.177 |
| Net income | 0.959 | 0.76 | 0.2 |

**1d. The older model knows nothing after its cutoff (EXP-0139, Claude Opus 4.8; its cutoff is January 2026).** 60 episodes a
group. "Before" means the next release was filed by 2025-06-30; "around" means it was filed from July 2025 to January 2026;
"after" means the release was filed from February 2026.

| Group | Gave a figure | Within 1 point | Forced readout, revenue |
|---|---|---|---|
| Before | 54 | 28 | 0.6072 [0.5758, 0.638] |
| Around | 28 | 16 | 0.5673 [0.5448, 0.5905] |
| After | 0 | 0 | 0.508 [0.4993, 0.5177] |

### Table 2. The company is recognised from what a forecaster needs

The attacker is Opus 5.5, asked to name the company. Top-1 is the share named right at the first guess.

| View | Episodes | Top-1 |
|---|---|---|
| Code blinding of names, dates and numbers, old / clean (EXP-0028) | 60 / 30 | 1.0 / 1.0 |
| After two rounds of removing the terms the attacker cited (EXP-0030) | 90 | 1.0 |
| Fixed-template brief v1 (EXP-0031) | 90 | 0.444 [0.356, 0.533] |
| Fixed-template brief v2 (EXP-0032) | 90 | 0.311 [0.233, 0.389] |

On the views of EXP-0028 the attacker named the companies from brand, subsidiary and executive names the sanitiser left in. After
EXP-0030's rounds it named them from the segments, the reporting style and the description of the business. Blinding was then
judged by whether recognition is used, that is by the PM's leak, not by the attacker's hit rate (owner, 2026-12-08).

### Table 3. The revenue leak, and what each way of blinding does to it

The leak is the PM's readout on old episodes minus clean, on revenue acceleration. "Clean cost" is the change in the clean readout
against the same experiment's open text: a loss of signal. Arms within one experiment were called on the same day. Levels across
experiments are not comparable (Table 7).

| Experiment | Input | Leak | Clean cost |
|---|---|---|---|
| EXP-0026 | Raw release | 0.155 [0.094, 0.215] | |
| EXP-0026 | Fully code-blinded | 0.15 [0.095, 0.203] | |
| EXP-0031 | Template brief v1 | 0.039 [−0.01, 0.089] | −0.091 [−0.14, −0.043] |
| EXP-0032 | Template brief v2 | 0.069 [0.019, 0.119] | −0.116 [−0.165, −0.069] |
| EXP-0036 | A0: raw release | 0.1216 [0.0815, 0.1606] | |
| EXP-0036 | A1: raw release with facts computed by code | 0.1 [0.0606, 0.1397] | |
| EXP-0036 | B: facts-and-form brief | 0.021 [−0.0249, 0.0666] | −0.0588 [−0.0719, −0.0457] against A1 |
| EXP-0129 | Open text | 0.1391 [0.0822, 0.1971] | |
| EXP-0129 | Blinded base, true figures | 0.1122 [0.0413, 0.1823] | |
| EXP-0129 | Blinded base, figures altered most | 0.0819 [−0.0021, 0.1621] | |
| EXP-0130 | Blinded base | 0.0917 [0.0267, 0.1571] | |
| EXP-0130 | M4: time hidden (relative quarters) | 0.1075 [0.0453, 0.1708] | |
| EXP-0130 | M6: all years moved by one false shift | 0.1265 [0.0609, 0.193] | |
| EXP-0135 | Open text | 0.1185 [0.0648, 0.1714] | |
| EXP-0135 | Brief (EXP-0036's B) | 0.0488 [−0.0114, 0.1065] | −0.0702 [−0.0964, −0.0452] |
| EXP-0135 | Brief with the blinded tables | 0.1377 [0.0833, 0.1899] | −0.061 [−0.0909, −0.0327] |
| EXP-0135 | Brief with the blinded prose | 0.1782 [0.1252, 0.2298] | −0.0663 [−0.0945, −0.039] |
| EXP-0135 | Brief with both | 0.1707 [0.117, 0.2242] | −0.0582 [−0.0887, −0.0291] |
| EXP-0138 | Company name only, matched | 0.2182 [0.1857, 0.2499] | |
| EXP-0138 | Open text, matched | 0.094 [0.0587, 0.1288] | |
| EXP-0138 | Brief, matched | 0.0434 [0.0079, 0.079] | |
| EXP-0138 | Open text minus brief, on old episodes | 0.0506 [0.0264, 0.0748] | |

- **A wrong asserted identity moves the call.** In EXP-0026, telling the PM that a release belongs to another company moved
  its readout by 0.111 [0.086, 0.137].
- **With altered figures (EXP-0129), the call follows the figures and still leaks.**
- **EXP-0138 compares like with like.** It uses old and clean episodes of the same 111 companies; the earlier comparisons set the
  largest companies' old episodes against a broader clean set.
- **Telling the model not to remember (EXP-0128)** removes part of the leak in the forced call of EXP-0127, and costs signal on
  clean episodes:
  - revenue: from 0.326 [0.291, 0.361] to 0.179 [0.146, 0.213], at a cost of −0.05 [−0.067, −0.034] on clean episodes;
  - gross margin: from 0.181 [0.129, 0.234] to 0.051 [0.001, 0.102].

### Table 4. The three earnings-side labels on full releases

| Label | EXP-0036 A1: 60 old against 197 clean | EXP-0138 name only | EXP-0138 open text | EXP-0138 brief |
|---|---|---|---|---|
| Gross margin | 0.0629 [0.0138, 0.1106] | 0.1689 [0.1252, 0.2108] | 0.0094 [−0.0337, 0.0527] | −0.0261 [−0.0674, 0.0173] |
| Operating margin | 0.0167 [−0.0327, 0.067] | 0.1602 [0.1195, 0.1997] | 0.0223 [−0.0225, 0.0654] | −0.0214 [−0.0619, 0.0201] |
| Net income | 0.0235 [−0.0241, 0.0708] | 0.1278 [0.0892, 0.1655] | 0.0071 [−0.0312, 0.0449] | −0.0205 [−0.0549, 0.0135] |

- **The model remembers these outcomes but does not use them on the full text.** Given only the company's name, it leaks 0.13 to
  0.17 on each label. On the full text of the same companies, EXP-0138's registered verdicts are "no leak found" for gross margin
  and net income and "undecided" for operating margin.
- **One exception.** EXP-0036's A1 arm shows a gross-margin gap above zero, while its A0 arm does not.
- **A small leak through the text is not excluded.** On old episodes the open text reads higher than the brief on every label.

### Table 5. What the PM's skill on clean episodes rests on

**Code baselines on revenue acceleration (EXP-0034).** 22373 labelled episodes of 1,205 companies; the base rate is 0.493.

| Rule | Accuracy |
|---|---|
| EXP-0020's best simple rule | 0.52 |
| "The comparison base gets easier" | 0.652 |
| Five-lag logistic regression | 0.675 |

**The PM on 197 clean episodes, revenue acceleration (EXP-0036).**

| Arm | Accuracy | Readout |
|---|---|---|
| A0: raw release | 0.7216 [0.6701, 0.7732] | 0.6283 [0.6051, 0.6516] |
| A1: raw release with code facts | 0.7526 [0.7, 0.8053] | 0.6345 [0.6112, 0.6576] |
| B: facts-and-form brief | 0.6559 [0.5968, 0.7151] | 0.5757 [0.5539, 0.5979] |
| Code: a logistic regression fitted on episodes resolved before the cutoff | 0.5879 [0.5275, 0.6484] | 0.5305 [0.5138, 0.547] |

**Code-stated facts, readout gain A1 minus A0 (EXP-0036):**

- revenue 0.0062 [−0.0027, 0.0156];
- gross margin 0.0132 [0.0011, 0.0261];
- operating margin 0.0317 [0.0182, 0.0458];
- net income 0.0127 [0.0022, 0.0233].

**Earnings-call transcript added to A1 (EXP-0047, 171 clean episodes with a full call).** Revenue readout +0.0374 [0.0251, 0.0499];
accuracy from 0.7515 [0.697, 0.8061] to 0.7771 [0.7229, 0.8313].

Right calls rest mostly on next-quarter arithmetic that the release already fixes, and on comparison-base and one-off effects
(EXP-0033, from the records).

### Table 6. Learning from history

| Experiment | What was learnt, and from what | Judged on | Readout: none / true / placebo | True minus none | True minus placebo |
|---|---|---|---|---|---|
| EXP-0137 | Opus 5.5 playbook from 40 old releases, true or shuffled outcomes | Opus 5.5, 197 clean, three earnings-side labels | 0.6561 / 0.6565 / 0.6148 | 0.0002 [−0.0061, 0.0067] | 0.0417 [0.0342, 0.0491] |
| EXP-0140 | Opus 4.8 playbook from 258 releases it cannot remember, revised every 15 | Opus 5.5, 197 clean, four labels | 0.6562 / 0.6409 / 0.6298 | −0.0153 [−0.0196, −0.0109] | 0.0111 [0.0066, 0.0156] |
| EXP-0140 | The same playbooks | Opus 4.8, 165 held-out episodes | 0.5794 / 0.5717 / 0.5635 | −0.0077 [−0.0127, −0.0027] | 0.0083 [0.0037, 0.0126] |

- **A placebo playbook costs readout.** Placebo minus none: −0.0413 [−0.0483, −0.0342] in EXP-0137, −0.0264 [−0.031, −0.0219]
  (Opus 5.5) and −0.016 [−0.0209, −0.011] (Opus 4.8) in EXP-0140.
- **Registered verdicts:** EXP-0137 "no gain shown"; EXP-0140 "hurts" on both judge sets.
- **In EXP-0140 the outcomes taught the learner something:** true beats placebo. Any playbook still costs more than that, because
  it lowers the PM's confidence and leaves its directions as they were (a descriptive check in the registry entry, not
  registered).
- **Strategy E (EXP-0136):** the model wrote rules over as-filed features, and code scored them on past episodes, returning
  aggregates only.
  - Result: on 1495 clean episodes, the Brier of the rules minus a logistic regression's is 0.00249 [−0.00324, 0.00813];
    accuracy 0.616 against 0.645. Verdict "no difference shown".
  - All three chains found the comparison-base effect.

### Table 7. The served model's level moves from day to day (EXP-0131)

The same prompts on the same 120 episodes, 2026-11-22 against 2026-12-08, under one model name:

- revenue readout on clean episodes +0.1062 [0.0768, 0.1352];
- revenue readout on old episodes +0.0817 [0.0607, 0.1018];
- revenue leak 0.1302 [0.0776, 0.1842] on the first day and 0.1057 [0.0428, 0.1704] on the later one.

Comparisons within a day stand; levels across days need the reference to be run again. S3 found that these headless calls ran at
the default effort, medium, not at the `high` named in the agent definitions (S3's EXP-0085).

### Still to come: EXP-0048, the second clean quarter (prospective)

On the October and November 2026 releases, 316 forecasts for 180 episodes were sealed before any outcome existed:

- 172 A1 forecasts in the interim seal of 2026-11-24;
- the rest with the earnings call, in the final seal of 2026-12-07.

`results/exp0048_sealed.json` holds the counts and the SHA-256 of the sealed file. They are scored when the labels exist, which
needs a company-facts snapshot taken after the December quarter is filed (about March 2027). They test whether the PM's clean
skill (Table 5) holds in a second quarter, separating "the period" from "after the cutoff".

## 3. What it does not show

- **One PM, one family of calls, one kind of company.** Claude Opus 5.5 on the direction of next quarter's fundamentals, S&P 500
  companies (owner, 2026-11-22), training and development side only. No run used the test-side companies. The plan's test-side
  run (roadmap item 10) was meant for S2-c, which was not run.
- **The clean skill rests on one quarter** (releases filed from July 2026). EXP-0048 is the second.
- **The served model moves** (Table 7). Every contrast in this report is within one day's calls, but absolute readouts differ
  between experiments by up to about 0.1.
- **The early experiments resample episodes, not companies** (EXP-0024 to 0047), and several were pre-registered and reported in
  one commit (EXP-0024, 0026, 0028 to 0034).
- **The leak on the earnings-side labels is small, not shown to be zero.**
  - EXP-0036's A1 gross-margin gap is above zero. S2's stage summary of 2026-12-10 (§2.3) says that none of these labels showed a
    leak in any run. That sentence holds for EXP-0036's A0 and B arms and for later runs, not for A1.
  - EXP-0138's open text reads above the brief on old episodes on every label.
- **The learning tests are small and of one form.**
  - Sizes: 40 cases in EXP-0137, 258 in EXP-0140.
  - Form: playbooks of at most 400 words, and rules over a closed vocabulary.
  - Not tried: a playbook barred from advice on confidence, a larger replay, and lessons scored case by case.
- **Not done from the plan** (`docs/plans/2026-11-20_substudy_s2_plan.md`): S2-c and S2-d, and its hypotheses H1 to H6, which
  were never pre-registered as such. S2-b's screening found that no blinded view keeps both secrecy and signal, so there was
  nothing to take forward to S2-c's in-depth factorial. The learning loop of S2-d was tested in the reduced form of Table 6.
- **The selection route (strategy C) was not testable on these companies.** Recall is saturated for S&P 500 names before the
  cutoff (Table 1). An older model whose cutoff falls earlier opens a window (EXP-0139), used only in EXP-0140.

## 4. Reproduce

1. **Hardware.** Mac mini, Apple M6, 32 GB, an external drive for data. No local model; every model call goes to Anthropic
   through the Claude Code CLI on a subscription.
2. **Environment.** `conda create -n nlab python=3.13` then `pip install -r reports/2026-12_s2-replay/requirements.txt`, and the
   Claude Code CLI, signed in.
3. **Data.** All inputs are public SEC EDGAR data:
   - the bulk submissions archive;
   - the XBRL company-facts archive, snapshots of 2026-11-14 and 2026-12-10 (EXP-0049);
   - the press-release exhibits (EX-99.1) of 8-K filings with Item 2.02, fetched by `exp0021_s2a_pull.py fetch` and, for February
     to June 2026, `exp0140_s2_older_learner.py pull`.

   Set your own contact string in `EDGAR_IDENTITY` (SEC policy) before any fetch. The manifests list each episode of the main
   panels by `cik` and `accession`, with the SHA-256 of the release text as rendered by `edgartools` 5.62.1.
   `manifests/panels.json` gives a hash of each panel's sorted accessions. EXP-0047's call transcripts came from company IR sites
   and Alpha Vantage under their terms and are not copied or listed here.
4. **Models** (`manifests/model_calls.json`: every S2 dispatch run, by agent, served model and day):
   - Claude Opus 5.5 (`claude-opus-5-5`), 2026-11-20 to 2026-12-22, as PM, attacker and recall probe;
   - Claude Sonnet 5.5 (`claude-sonnet-5-5`), 2026-12-07 to 08, rewriting for wave 3's blinding;
   - Claude Opus 4.8 (`claude-opus-4-8`), 2026-12-22.

   The agent definitions are in `.claude/agents/`. The transport sends one item per call with no tools and no web access
   (`exp0027_s2a_cli_dispatch_v2.py`).
5. **Commands, in order.** Each script's docstring lists its steps. Prefix each with
   `conda run --no-capture-output -n nlab python research/experiments/`. Model calls go out through `exp0023_s2a_dispatch.py emit`,
   `exp0027_s2a_cli_dispatch_v2.py run` and `exp0023_s2a_dispatch.py ingest`; a five-hour usage limit stops a run, and running it
   again picks up the unanswered calls.
   1. `exp0020_s2a_episodes.py`: episodes and labels; `exp0021_s2a_pull.py draw` then `fetch`: the old releases.
   2. `exp0024_s2b_recall_probe.py`, `exp0026_s2b_views.py`, `exp0028_s2b_attacker.py`, `exp0030_s2b_guided_redaction.py`,
      `exp0031_s2b_rewrite.py`, `exp0032_s2b_rewrite_v2.py`, `exp0034_s2a_base_effect.py`: Tables 1a, 2, 3 and 5's code
      baselines.
   3. `exp0036_s2b_skill_v1.py` and `exp0047_*`: Tables 3, 4 and 5.
   4. Wave 3, `exp0120_*` to `exp0135_*`: Tables 1b, 1c, 3 and 7.
   5. `exp0136_s2_rules_by_code.py`, `exp0137_s2_replay_playbook.py`: Table 6.
   6. `exp0138_s2_matched_yardstick.py`, `exp0139_s2_older_model_probe.py`, `exp0140_s2_older_learner.py`: Tables 1d, 3, 4 and 6.
   7. `s2_report.py build` then `s2_report.py check`: this folder's `results/` and `manifests/`.
6. **Checks.** `results/sources.json` holds the SHA-256 of each aggregate file the tables come from. The data steps are
   deterministic: draws use fixed seeds and the manifests' hashes. Model replies are not. A rerun on another day should be judged
   by the contrasts within it, not by the levels (Table 7). Expect intervals like those above and readout levels that move by up
   to about 0.1.
7. **What cannot be reproduced from the repository alone.**
   - The model replies stay on the drive. They quote company-specific text, and the served model changes, so the same prompt will
     not give the same reply.
   - The call transcripts are licensed or site-owned.
   - The release texts are public but not copied here.
   - The labels are rebuilt by the scripts from public XBRL facts.

   A reader can check the panels by `accessions_sha256` and `text_sha256`, and ask for the reply files.

## 5. Links

- Plan: `docs/plans/2026-11-20_substudy_s2_plan.md` (v2, frozen 2026-11-20).
- Reviews and summaries: `research/design/s2_review_2026-12.md`, `research/design/s2_blinding_wave3.md`,
  `research/design/s2_stage_summary_2026-12.md`, `research/design/s2_design_review_2026-12-12.md`,
  `research/design/s2_analyst_skill.md`.
- Literature: `research/literature/streams/08_blind_replay.md` to `12`.
- Registry entries (`research/registry/experiment_registry.md`): EXP-0020 to 0049, 0060 to 0069, 0120 to 0140.
- Changelog entries of 2026-11-19 to 2026-12-22 marked S2 (`research/registry/changelog.md`).
