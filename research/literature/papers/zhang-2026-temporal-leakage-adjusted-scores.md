# Temporal Leakage in LLM Backtesting: Measurement, Validation, and Adjusted Scores

- **Citation:** Zeyu Zhang and Bradly C. Stadie (2026). Transactions on Machine Learning Research,
  11/2026, per the arXiv comments field. arXiv 2608.02985; v1 dated 4 August 2026, v2 10 November
  2026. Version read: v2, arXiv HTML.
- **Link:** https://arxiv.org/abs/2608.02985 (code: GitHub repository "Temporal-Leakage-Backtesting",
  named on the abstract page, not opened)
- **Stream:** 16c, replay methods update (S2)
- **Verified against source:** yes, 2026-12-26, in part. The abstract page (authors, dates,
  venue) and the first two thirds of the v2 HTML (about 200,000 of 309,000 characters, through
  the main text, the conclusion and the limitations) were read through a machine extraction.
  Appendix C (the paraphrase protocol), the appendix D.7 tables with the main difference-in-
  differences estimates, and E.8 (the calibration gate) were not read. No number was checked
  against the PDF.

## Question
Can leakage in an LLM backtest be measured and subtracted from the score, rather than avoided,
when the analyst sees only the model's outputs?

## Data
- Main panel: 1,646 resolved binary questions from the ForecastBench archive (Polymarket,
  Metaculus, Manifold, INFER), resolving 2024Q3 to 2026Q3, each with a frozen crowd forecast c0.
  Not company disclosures.
- Score per question: s = (c0 - Y)^2 - (P - Y)^2, the model's Brier gain over the crowd.
- Targets: Qwen3.5-35B-A3B (main), DeepSeek-V3.1, Kimi-K2.6, GPT-5.4, GPT-5.5. Claude Opus 4.7
  appears only as a near-clean control (January 2026 cutoff). No Claude 5.x model.
- Also Hubble (question answering at pretraining scale), LiveCodeBench, and planted-leakage twins.

## Method
- **Convex-pull model.** P = (1 - w) P_hon + w Y, extraction weight w in [0, 1]. Per-question
  inflation is b0 w (2 - w) with b0 = (P_hon - Y)^2, the honest Brier. Partial pull buys most of
  the inflation: w = 0.5 gives 75% of full memorisation, w = 0.3 gives 51%. Leakage that points
  the wrong way (w < 0) is excluded by assumption.
- **Route 1, known cutoff.** A regression discontinuity: the jump in the score at the documented
  cutoff identifies leakage at the boundary, assuming honest risk is continuous there. A small
  jump does not rule out larger leakage further back.
- **Route 2, matched clean control.** Difference in differences: B = (change in the target's
  score across windows) - (change in a control model's score across the same windows). The
  control must be clean on the evaluation window and share the target's response to recency.
  It is chosen by a pre-registered profile-matching protocol on post-boundary questions, plus a
  trend test (GPT-5 chosen over Gemini-3.1-Pro at profile distance 0.0051 against 0.0088).
- **Adjusted score.** Risk_adj = Risk_meas + B for losses; Score_adj = Score_meas - B.
- **Route 3, paraphrase residual covariance.** Black-box paraphrase calls, calibrated on
  leakage-free anchors; detection only. It passed the planted-leakage test and failed its
  real-data calibration-stability gate.
- **Access.** Routes 1 and 2 need only forecasts, outcomes, dates and a reference model's
  forecasts: no log-probabilities. The twins' probabilities were read from log-probabilities,
  but those are the authors' own models.

## Outcome variable and horizon
Brier gain over the crowd on binary questions; forecasts at the crowd-forecast date, horizon by
question.

## Result
- **Empirical finding. The naive check fails on clean questions.** Four of five flagship models
  show pre-minus-post gaps of +0.044 to +0.061 on questions they cannot have memorised; the
  authors attribute this to models knowing more about periods near their cutoff.
- **Empirical finding. Planted leakage is recovered with a dose response.** Two LoRA twins of
  Qwen3.5-35B-A3B-Base on the same 95M-token corpus, one with outcome-stating documents and one
  with outcomes scrubbed, on 988 questions resolving before a pseudo-cutoff of April 2026; dose
  0, 1, 4, 16, 64 documents per question. Inflation -0.003 at dose 0 rising monotonically to
  +0.063 at 64 (about 0.01 for one document, 0.04 for sixteen). Treatment twin naive gap +0.053,
  boundary jump +0.052; control twin +0.001 and +0.012; placebo boundary -0.014.
- **Empirical finding. Leakage concentrates where the honest forecast was wrong.** At dose 64,
  inflation rose from +0.010 in the easiest quintile of honest Brier to +0.128 in the hardest,
  about 13 times. The law's zero-parameter prediction fell inside the interval in 4 of 5
  quintiles at dose 16 and 3 of 5 at dose 64; it overshoots in the hardest quintile.
- **Empirical finding. Frontier models.** No own-cutoff boundary jump significant (joint
  permutation p = 0.53); GPT-5.5 against archived real-time forecasts shows +0.078 and +0.108 at
  its December 2025 cutoff, the one signature found. Difference in differences for Qwen3.5
  against the matched control: no adjusted estimate significantly positive (the point estimates
  are in appendix D.7, not read); a deliberately weak control (GPT-3.5-Turbo) raised the
  estimate to +0.055.
- Power: minimum detectable effect about 2.8 clustered standard errors, 0.046 to 0.11 Brier per
  cell.

## Look-ahead and memorisation
The subject of the paper. Outcome dates against documented, month-resolved cutoffs; planted
leakage as ground truth; post-cutoff placebo boundaries.

## What it settles for us
- **Verified fact (for S2).** S2's yardstick, old-episode readout minus clean-episode readout,
  is the naive gap this paper shows can be positive with no memorisation at all. The design
  review's item A (same companies in both windows) removes the company mix, not recency.
- **Reusable, black-box.** Route 2 fits S2 as it stands: Opus 4.8 has an earlier cutoff and
  EXP-0139 found no sign that it knows the bounded quarters. With Opus 4.8 as the control, the
  leak on the bounded window is [Opus 5.5 bounded - Opus 5.5 clean] - [Opus 4.8 bounded - Opus
  4.8 clean], and the old-episode score minus that B is an adjusted score that needs no blinding.
  It requires parallel change across the two windows, which a trend test on earlier clean
  windows of Opus 4.8 can probe but not prove (our reading).
- **Reusable.** The convex-pull law gives S2 a dose and a stratification it has not used: a leak
  should be largest on episodes where an honest forecaster (code, or the clean-calibrated PM)
  was wrong. A leak flat across honest difficulty argues for a prior or recency effect, not
  memory (our inference).
- **Not usable.** Route 1 needs dense episodes around the cutoff; S2 has quarterly releases and
  one clean quarter.

## Limits
- Forecasting questions, not disclosures; no Claude 5.x model; twins are LoRA runs of one base.
- B is not identified from passive scores alone; everything rests on the control's parallel
  change, which failed for GPT-5 against Qwen3.5 in one test.
- The main difference-in-differences tables and the paraphrase protocol were not read.
