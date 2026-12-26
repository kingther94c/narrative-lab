# Leakage, Recall and the Limits of Temporal Holdouts: Auditing LLM Forecasts of Phase 3 Cancer Trial Completion

- **Citation:** Camilla Fezzi (2026). Preprint, single author, arXiv 2611.37981 (stat.AP).
  Version read: v1 of 21 October 2026 (the only version seen).
- **Link:** https://arxiv.org/abs/2611.37981 (HTML read: https://arxiv.org/html/2611.37981)
- **Stream:** 16a, code second stage (S2)
- **Verified against source:** yes, 2026-12-26. arXiv HTML of v1 converted to plain text and read
  directly: abstract, sections 1, 3.4, 4, 5.1 to 5.8 (5.2 to 5.4 in part), 6. Not read:
  appendices and the released replies. Figures read through captions and tables.

## Question
Retrospective tests of LLM forecasters can be inflated by outcome information hidden in the
input and by outcomes the model remembers. How much of four frontier models' skill at predicting
whether a Phase 3 cancer trial completes survives an audit of both?

## Data
675 Phase 3 cancer trials from ClinicalTrials.gov (test set; completion rate 0.754), all of
which reached primary completion by 16 December 2025, plus two post-cutoff sets selected by the
date the registry status first became final: 136 trials from 1 December 2025 (35 stopped) and 43
from 1 July 2026 (9 stopped). Full registry version histories retrieved on 11 October 2026.

## Method
- Claude Opus 5.5 (published cutoff June 2026), GPT-5.5 (1 December 2025), Gemini 3.6 Flash (March
  2026) and DeepSeek V4.1 Flash (not stated), zero-shot through first-party APIs, 12 to 16 October
  2026; seven prompt variants; six repeat runs on 150 trials; an earlier independent collection
  run for replication.
- Baselines: gradient-boosted tree on registry fields; base rate. Two-fold cross-fitted Platt
  scaling of every forecaster. Equal-weight average of the four models.
- Recognition probe: ask for the NCT identifier from design fields; prompt ablation with only the
  identifier and title.
- Window tests: a model's lead over another on trials that became final between their two cutoffs,
  minus its lead on trials neither could have seen.

## Outcome variable and horizon
Completion versus stop. AUC with bootstrap intervals, Brier with base-rate reference, ECE (10
bins), mean forecast. Horizon from registration to final status, typically years.

## Result
- Input leakage: actual enrolment, recorded after stopping, gives most of the tree's skill; the
  ratio of actual to planned enrolment alone reaches AUC 0.755 against the tree's 0.716.
- Recall: models return the exact identifier for 43 to 69% of trials (Claude 69%), and an
  identifier-plus-title prompt comes within 0.016 AUC of the full record without enrolment.
- In-sample (test set, enrolment withheld): Claude 0.899, GPT-5.5 0.844, Gemini 0.828, DeepSeek
  0.716, tree 0.556.
- Post-cutoff (from 1 December 2025): Claude 0.722 [0.636, 0.804], GPT-5.5 0.647, Gemini 0.590,
  DeepSeek 0.574, tree 0.566. From 1 July 2026: Claude 0.824 [0.688, 0.935] on 9 stopped trials.
- Window test: Claude's lead over GPT-5.5 is +0.010 on trials only Claude could have seen and
  +0.237 on trials neither could have seen (difference -0.227 [-0.447, -0.042]), the opposite of
  what memorisation of outcomes predicts.
- Calibration: every model under-predicts completion (Claude mean 0.658 against 0.754).
  Cross-fitted Platt lowers Claude's in-sample Brier from 0.101 to 0.091 and repairs DeepSeek
  (0.223 to 0.148). Averaging the four models is worse than Claude alone by 0.039 AUC [0.023,
  0.057].

## Look-ahead and memorisation
The paper's subject. Recall is measured directly; holdouts stratified by results-posting date are
shown not to test memorisation because all strata lie before the cutoffs and the leaking field
changes across strata; honest skill is reported on outcomes dated after each model's cutoff.
The author reads the window tests as evidence that remembered outcomes do not drive
between-model differences, "not as proof that the models remember nothing".

## What it settles for us
- The same model S2 uses (Claude Opus 5.5) loses about 0.18 AUC between in-sample and post-cutoff
  trials. Whatever the cause (recall or a harder set), a calibration map or stacking weight fitted
  on the in-sample period would be fitted to a more discriminating forecaster than the one it is
  applied to. This is indirect evidence for S2 question 4, not a test of it: Platt here is
  cross-fitted within the in-sample period and never carried to the post-cutoff set.
- Claude's systematic under-prediction mirrors S2's finding that the PM's probabilities are too
  low; a one- or two-parameter map fixes that kind of error, and here it was worth 0.010 Brier
  in-sample.
- Averaging Claude with weaker models hurt: equal weights are not a safe default for variant (c).
- Reusable checks: a recognition probe (the PM names the company and quarter from a blinded
  release), and window tests across models with different cutoffs.

## Limits
Single author, single version, not peer reviewed. Post-cutoff sets are small (35 and 9 stopped
trials) and differ in kind from the main sample. Label measures completion, not success. No
second stage is fitted on one period and applied to another.
