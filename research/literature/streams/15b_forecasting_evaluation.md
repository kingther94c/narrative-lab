# Stream 15b: real-world LLM forecasting, how it is evaluated, and what human forecasting research says (draft)

Sources checked 2026-11-27, for sub-study S3 (brief: `../../../docs/proposal/s3_v0.1.md`; draft
plan: `../../design/substudy_s3_probabilistic_forecasting.md`). Notes are in `../papers/`; all 28
rows are in `15b_forecasting_evaluation.csv`: 7 deep notes and 21 triaged rows. Already covered
and cited here, not repeated: stream 12 (`schoenegger-2025`, `halawi-2024`, `pratt-2024`, and its
triaged row for Schoenegger et al. 2024), stream 08 (`paleka-2024-consistency-checks`,
`jia-2026`, `wu-2026`), stream 07 (`card-2020`, `angelopoulos-2023`). Streams 15a (Bayesian
reasoning on synthetic tasks, elicitation) and 15c (experience, memory, matched compute, hybrid
probability, information acquisition) were written in parallel and are not duplicated. This
draft is not merged into `../matrix.csv`.

The stream serves the brief's Phase 5 (prospective forecasting), its section 5 (evaluation) and
hypothesis H7. It has six questions to settle: where LLM forecasters stand on questions that had
not resolved when they answered; how such evaluations go wrong; what improved human forecasts
and why; how to score; what statistical post-processing is worth; and how much a model drifts
under one name.

Scores below are Brier scores on the 0-to-1 scale, (p − outcome)², unless marked. ForecastBench
displays a "Brier Index", (1 − √Brier) × 100, where 50 is always answering 0.5 and 100 is
perfect.

## What the stream establishes

**1. Where LLM forecasters stand on prospective questions**

- **Verified fact (design).** ForecastBench issues 500 binary questions every two weeks: 250
  generated from public time series by template (ACLED, FRED, DBnomics and others; "dataset"
  questions, each asked at horizons of 7 to 365 days) and 250 taken from prediction platforms
  ("market" questions). Every question is unresolved when forecasts are due. Question sets,
  nightly resolutions and all submitted forecasts are published under CC BY-SA 4.0
  (`karger-2025`).
- **Empirical finding (2024).** With the same questions and date, the superforecaster median
  scored 0.096, the public median 0.121 and the best model 0.122 (Claude 3.5 Sonnet, given the
  market price), p < 0.001 against superforecasters (`karger-2025`, Table 2).
- **Verified fact (what the leaderboard showed on 2026-11-27).** Brier Index, tournament board:
  best entry 69.5, superforecaster median 68.1 (rank 9, tied), public median 62.9 (rank 322 of
  528). Ten systems are at or above the superforecaster median overall and 41 above it on
  dataset questions (63.5). Claude Opus 5.5 with web search: 66.8 overall, 62.3 on dataset
  questions. The best systems are third-party scaffolds, most of them anonymous (`karger-2025`).
- **Our reading.** "Parity" on that board is an extrapolation, not a match. The human forecasts
  are one round from July 2024 on other questions, linked to today's systems by a fixed-effects
  model of question difficulty. The benchmark's operators say the comparison "relies on a
  statistical extrapolation that grows less reliable over time"; a new human round announced for
  autumn 2026 was not on the page. The human line itself moved from 0.081 (October 2025) to
  about 0.102 (our conversion of 68.1) with no change in the forecasts, because the adjustment
  constant depends on the question pool.
- **Empirical finding (market questions measure the edge over a price).** The market price on
  the due date scores 70.4 on market questions; superforecasters 73.5 (N = 57); the best system
  74.3. Of 517 outside entries 105 are above the price, 10 with an interval wholly above it and
  240 wholly below (our count from the page). Given the price in the prompt, GPT-4.5 returned it
  almost unchanged (correlation 0.994) (`karger-2025`, operators' post of 2025-10-08).
- **Empirical finding (Metaculus, professional forecasters on the same questions).** Head-to-head
  score of the best bots' aggregate against a team of ten Pros, in units of 100 × the log-score
  difference: −11.3 (Q3 2024; interval −21.8 to −0.7), −8.9 (Q4 2024; −18.8 to 1.0), −17.7 (Q1
  2025; −28.3 to −7.0), −20.0 (Q2 2025; −28.6 to −11.4), then −1.25 (January to April 2026;
  −4.87 to 2.37; 99 questions; one-sided p = 0.247). In 2026 nine of ten Pros still beat every
  individual bot. Pro forecasts were hidden from the bots (Wilson and Bash 2026; Wilson 2026;
  triaged).
- **Empirical finding (against a liquid market).** On 1,367 Kalshi events (76% sports), with the
  price in the prompt, the best model scored 0.184 ± 0.006 and the price 0.187 ± 0.006; no model
  reached break-even returns; models were ahead of the price far from resolution and behind it
  close to resolution (Yang et al. 2025, triaged). On 1,610 forecasts of liquid political and
  economic markets a full agentic system scored 0.1258 against the price's 0.1106 (`alur-2025`).
- **Empirical finding (a no-LLM baseline is strong).** On two ForecastBench rounds of late 2025
  the market price plus a base rate per source and question type scored a raw Brier Index of
  69.9 (81.5 market, 58.3 dataset). The best agent was 3.4 points above it (2.3 on market
  questions, not significant; 4.5 on dataset questions); the three other agents compared were
  not significantly different from it overall (Murphy 2026, triaged; 791 resolution events).
- **Verified fact (other live benchmarks; abstracts only).** FutureX is a daily-updated live
  benchmark for agents (Zeng et al. 2025). Bench to the Future is a "pastcasting" set of resolved
  questions each with a frozen corpus of tens of thousands of pages (FutureSearch 2025). Neither
  was read beyond the abstract; no licence was checked.

*What moved accuracy, and by how much*

- **Model generation.** About 0.016 Brier a year for the best model on ForecastBench
  (`karger-2025`, operators' post); about 0.9 peer-score points a month on Metaculus (Wilson
  2026).
- **Information.** The largest lever in every study that isolates it.
  - Market price in the prompt: 0.116 to 0.103 without search, 0.085 to 0.075 with it
    (`alur-2025`, Table 4).
  - Search: 0.1230 with none, 0.1217 with one-shot search from the weaker provider, 0.1140 with
    agentic search from the better one (`alur-2025`, Table 3). On 64 live markets, 0.3609
    without search and 0.1002 with it: without news the system was worse than always saying 0.5.
  - Same model with and without web search on ForecastBench: 64.0 against 66.6 (GPT-5.5), 61.5
    against 66.0 (Claude Opus 4.8) (`karger-2025`; our reading of the row labels).
  - On Metaculus the top scaffolds beat the same model without a scaffold by 5 to 11 peer points,
    "worth 9 months of base model progress"; the number of research sources correlated 0.42 with
    score (Wilson 2026).
  - ForecastBench removed its no-tool leaderboard on 2026-11-18 because "models without web
    search are relatively handicapped".
- **Reasoning effort.** Claude Opus 5.5, dataset questions: 60.7 at low effort, 61.6 at high,
  62.8 at extra-high; about 0.016 Brier from low to extra-high (`karger-2025`; our conversion).
- **Averaging samples.** One run 0.1182, mean of ten 0.1140 (`alur-2025`); 0.002 to 0.003 for six
  (`halawi-2024`). On Metaculus an aggregate of the top 2 to 10 bots scored about −2 against −4.5
  for the top bot alone, and got worse beyond 10 (Wilson and Bash 2026).
- **Recalibration.** 0.004 to 0.006 (`alur-2025`); see theme 5.
- **Prompts.** Nothing reliable (stream 12). A prompt optimised against the Metaculus community
  prediction did worse live than its baseline (+2.76 against +4.71 peer points); prompts with
  "Bayesian" in the title underperformed in two rounds of prompt search (Wilson 2026).
- **Fine-tuning and reinforcement learning.** Reported to bring small open models to the level
  of the previous generation of closed models, not the current one (Wilson 2026; abstracts of
  Turtel et al. 2025). Outside S3's constraints.

**2. How evaluations of LLM forecasters go wrong**

- **Empirical finding (the constraint in the brief has direct support; abstract only).** Asking
  a model to ignore what it knows does not work: across 477 questions and 9 models, cutoff
  instructions left a 52% performance gap between simulated and true ignorance, and reasoning
  models were worse at it (Li et al. 2026). The authors of `paleka-2025` reach the same position
  by argument.
- **Empirical finding (retrieval leaks, and the rate depends on the model).** After date filters,
  about 1.65% of search results still revealed the future for one base model and 17% of queries
  for another, enough to produce an apparent best score that the authors call "a mirage"
  (`alur-2025`). A four-layer filter left 1.5% (Murphy 2026). Pages edited after their stated
  date, live widgets, and a ranking model trained on the future are the channels
  (`paleka-2025`).
- **Empirical finding (selection of questions leaks).** At least 3.8% and 10% of two published
  backtest sets are answerable from the fact that the question had resolved; a 2021 text
  classifier with no retrieval reaches 55 to 80% on questions generated from news (`paleka-2025`).
- **Empirical finding (cutoffs).** Vendor dates are approximate (`paleka-2025`; `jia-2026` in
  stream 08 measured cutoffs three to eight months early for five of seven models). One report
  gives two different cutoffs for its own base model (`alur-2025`).
- **Empirical finding (copying a human aggregate).** See theme 1. An outside analysis of the
  ForecastBench data (unreviewed, code linked) reports that the price in the prompt was worth
  about 16 Brier Index points to the benchmark's own baseline runs, and that as of 2026-08-11
  none of 527 entries beat the price after correction for multiple tests (lead, read).
- **Empirical finding (question sets are skewed and change).** ForecastBench's dataset questions
  follow a few templates; Prophet Arena is 76% sports; about two thirds of Metaculus binary
  questions resolve No; ForecastBench's changelog has seven entries changing sources or horizons
  between August and October 2026 (`karger-2025`; `paleka-2025`; Wilson and Bash 2026).
- **Empirical finding (horizon).** Models compare best with a market far from resolution and
  worst near it (Yang et al. 2025). Without news, short-horizon live questions were answered
  worse than chance (`alur-2025`). The window between a model's cutoff and its release is
  shrinking, so backtests cover ever shorter horizons (`paleka-2025`, hypothesis about the trend).
- **Empirical finding (thresholds hide tail errors).** On series with fast growth and regime
  risk, more capable models gave worse distributional forecasts while single-threshold binary
  scores showed the opposite sign on the same outputs (Merrill, Lee and Karger 2026, abstract).
- **Empirical finding (resolution error).** 30 of 327 questions in one Metaculus season were
  annulled; an automated question writer was judged unambiguous about 96% of the time and its
  resolver correct about 95% (Bosse et al. 2026, abstract); automated resolution was wrong on 1
  to 5% of questions (`paleka-2025`, citing `paleka-2024`).
- **Verified fact (metrics).** With any label noise the log score rewards pulling forecasts away
  from 0 and 1; a Brier average is dominated by questions near 50%; a base-rate forecaster can
  be perfectly calibrated (`paleka-2025`). The Brier Index is not proper for a single question
  (`karger-2025`).
- **Empirical finding (claims of human-level performance).** Each earlier claim rested on one of:
  an equivalence margin wide enough to include always answering 0.5 (31 questions); a play-money
  market as the human bar; post-processing applied to the model and not to the crowd; or a
  retrospective set (Wilson 2026; the 2024 critique by FutureSearch, an interested party; leads).
- **Empirical finding (one run is not a result).** Run-to-run variation of the model is ignored
  by the usual bootstrap over questions and "dramatically understates" uncertainty (`alur-2025`).
  The top ten bots of a Metaculus season could not be told apart (Wilson and Bash 2026).

**3. What improved human forecasts, and which analogues have been tried on models**

- **Empirical finding (sizes).** In the Good Judgment Project, under an hour of training in
  probabilistic reasoning improved Brier scores by 6 to 12% in each of four years (Chang et al.
  2016, triaged; its abstract says 6 to 11%); teaming by about 17% on early forecasts; the
  selected top 2% were about 46% below untrained individuals and made five times as many
  forecasts per question (`mellers-2014`; our arithmetic from its Table 1).
- **Empirical finding (why: mostly noise).** In the bias, information and noise model, noise fell
  under every intervention. Of the modelled gain, noise reduction was 82 to 89% for training, 45
  to 59% for teaming and 50 to 51% for the step to superforecasters (our arithmetic from Table
  2). Removing all noise would cut an ordinary forecaster's Brier score by about half, removing
  bias by a quarter, perfect information by a quarter. Bias fell clearly only under teaming
  (`satopaa-2021`).
- **Verified fact (how the model defines its terms).** Noise is variation in the forecast that
  does not covary with the outcome; it shows up as overconfidence (in theme 4's terms, a
  calibration slope below 1). Bias is a shift in level. Information is covariance with the
  outcome (`satopaa-2021`).
- **Empirical finding (aggregation).** An average of people's probabilities is too moderate and
  improves when pushed towards 0 or 1 by t(p) = p^a / (p^a + (1 − p)^a) with a > 1. Two reasons:
  noise on a bounded scale pulls a mean towards 0.5, and each forecaster holds back because they
  know they lack information others have (Baron et al. 2014, triaged). The right amount depends
  on how much the forecasters' information overlaps: with complete overlap, average; with none,
  extremise strongly (Satopää, Pemantle and Ungar 2014, triaged).
- **Empirical finding (belief revision).** Tournament forecasters moved their beliefs 20% more
  than the uncertainty they resolved; a sports betting market 1 to 5% more (`augenblick-2021`).
  People over-infer from weak signals and under-infer from strong ones: in a card experiment,
  over-inference for signals with diagnosticity between 0.5 and 0.6, under-inference above 2/3;
  in markets, too much movement far from resolution and too little near it (Augenblick, Lazarus
  and Thaler 2025, triaged).
- **Analogues tested on models.**
  - *Training → instructions:* no reliable gain (stream 12; Wilson 2026).
  - *Teaming → models reading each other:* an LLM that reads several forecasts and answers is
    worse than their mean (`halawi-2024`; `alur-2025`, 0.1168 against a mean of 0.1140, from
    two tables); multi-persona aggregation showed little or nothing (Wilson 2026). A supervisor
    that fetches new information to settle disagreements gained about 0.0015 over the mean in
    one system (`alur-2025`) and was worse than the mean in another author's hands (Murphy
    2026, preliminary).
  - *Tracking → choosing the model:* the largest single factor on Metaculus until late 2025
    (Wilson 2026).
  - *Averaging → k samples:* works, about 0.002 to 0.004.
  - *Extremising → a Platt coefficient above 1:* works a little; theme 5.
  - *The noise account itself:* fitted once to model forecasts, with five samples per question
    treated as forecasters, to compare reward functions in training (Turtel et al. 2026,
    triaged). Not applied to prompting, memory or tools.
- **Our reading.** A model's samples under one prompt share all their information. On the
  aggregation theory that is the case for averaging and against extremising for
  information-pooling reasons; any extremising that still helps is correcting the model's own
  hedging. And the human record gives a prior for RQ3: a method that helps will mostly be
  removing noise, which an average of samples does more cheaply.

**4. Scoring and statistics**

- **Verified fact.** A scoring rule is proper when the expected score is best at the true
  distribution. Each proper rule has an entropy (the best achievable expected score) and a
  divergence (the expected loss from reporting P when Q is true). For the Brier score the
  divergence is squared distance; for the log score it is the Kullback-Leibler divergence
  (Gneiting and Raftery 2007, triaged). The formulas for a binary event are in "For the S3
  design".
- **Verified fact.** Murphy's partition of the Brier score into reliability, resolution and
  uncertainty (Murphy 1973, abstract) is exact only when forecasts take a few distinct values.
  With continuous forecasts it needs bins, stops being exact and changes with the bins. The CORP
  decomposition replaces bins by isotonic regression: miscalibration is the score lost relative
  to the isotonic recalibration of the same forecasts, discrimination is what the recalibrated
  forecasts gain over the base rate; both are non-negative, the split is exact, and it works for
  any proper score (Dimitriadis, Gneiting and Jordan 2021, triaged).
- **Convention.** Calibration slope (target 1; below 1 means forecasts too extreme, above 1 too
  moderate) and intercept (target 0; negative means forecasts too high). A flexible calibration
  curve needs about 200 events and 200 non-events; with less, report slope and intercept only
  (Van Calster et al. 2019, triaged).
- **Verified fact.** A Bayesian's expected belief movement equals the expected reduction in
  uncertainty, whatever generates the evidence; this gives a test that needs neither outcomes
  nor a known posterior. It is blind at a belief of 1/2, inflated by reporting noise (by twice
  the noise variance per step), and unreliable unless total movement is at least 3
  (`augenblick-2021`).
- **Empirical finding (how many questions).** Realised scores are noisy.
  - 498 forecasts separated 0.1076 from 0.1110 only at p = 0.15 (`alur-2025`).
  - 99 questions gave an interval of ±3.6 on a log-score difference of −1.25 (Wilson and Bash
    2026).
  - 200 market events could not resolve differences of 2 Brier Index points (Murphy 2026).
  - A model-based power analysis puts the number at about 350 resolved binary forecasts to
    detect an edge of 0.02 over a market at 80% power, and four times that for 0.01
    (Nechepurenko and Shuvalov 2026, abstract; lead).
  - Stream 12 arrived at about 500 items for 0.015 from an SD of paired differences near 0.12.
- **Verified fact (ranking across different question sets).** A difficulty adjustment by
  two-way fixed effects recovers true rankings better than raw Brier, peer score or a Brier skill
  score when model quality and question difficulty drift (Spearman 0.91 against 0.64 to 0.81),
  but retains only 53% of the true top 20, and it assumes skill is the same in every domain
  (`karger-2025`, technical report). A percentage Brier skill score ranked at random (−0.13).

**5. Statistical post-processing of LLM probabilities (H7)**

- **Empirical finding (frontier systems are already fairly well calibrated).** Top bot and Pros
  were "both well calibrated" in Q4 2024; expected calibration error of 0.04 for the best models
  on Kalshi events, better than the price's 0.069; one top ForecastBench team reported using no
  post-hoc calibration; binning and isotonic recalibration did not help `halawi-2024` (Molly and
  Liptay 2025; Yang et al. 2025; `karger-2025`).
- **Empirical finding (what separated models from professionals was discrimination).** Mean
  forecast on questions that resolved Yes minus mean on those that resolved No: 44 points for
  Pros, 26 for the top bot. "The Pros' superior accuracy is not a result of better calibration;
  it is a result of better discrimination" (Molly and Liptay 2025, 96 questions, 2024 models).
- **Empirical finding (a hedge towards 0.5 remains).** The same bot's top fifth of forecasts
  averaged 76% against the Pros' 87%, and its bottom fifth 7% against 2%. Models with the price
  in the prompt stayed short of it at the extremes (Yang et al. 2025). After averaging ten runs
  the best-fitting slope was still 2.27; the superforecaster median's was 1.72 (`alur-2025`).
- **Empirical finding (size of the fix, and whether it was fitted out of sample).**

  | Source | Correction | How fitted | Gain |
  |---|---|---|---|
  | `alur-2025` | Platt, slope √3, no shift | fixed in advance | 0.0064 |
  | `alur-2025` | Platt | on another benchmark | 0.0036 |
  | `alur-2025` | Platt | leave-one-out, same set | 0.0069 |
  | `alur-2025` | isotonic | on another benchmark | 0.0006 |
  | Wilson 2026 | Platt, bots of two seasons | not stated in what was read | 0.016 binary |
  | Murphy 2026 | Platt, weaker backbone | preliminary | 0.7 to 1.5 Index points |
  | Murphy 2026 | Platt, strong backbone | not stated in what was read | none resolved |
  | `halawi-2024` | binning, isotonic | validation | none |

- **Verified fact (where it helps and where it cannot).** The gain comes from forecasts between
  0.2 and 0.4 and between 0.6 and 0.8, and only when the forecast is on the right side of 0.5
  (`alur-2025`). A monotone map cannot change the ordering of forecasts, so it cannot add
  discrimination (by construction; Dimitriadis et al. 2021).
- **Empirical finding (the opposite adjustment also has support).** Capping forecasts away from
  0 and 1 was the strongest correlate of rank among winning bots (r = 0.48, 38% of winners)
  (Wilson 2026); label noise makes it rational under a log score (`paleka-2025`).
- **Empirical finding (round numbers).** Verbalised confidence concentrates on a few round
  values, over 78% of answers on three values across six models (Dai and Wang 2026, abstract;
  question answering, not forecasting; lead). Rounding to 5% moved the belief-movement statistic
  by up to 5% in either direction (`augenblick-2021`).
- **Our reading of H7.** Both halves hold in what was found. The cheap half is small: a
  one-parameter correction is worth about 0.004 to 0.006 Brier when fitted honestly, less on
  stronger models, and flexible recalibration fitted elsewhere is worth nothing. The other half
  is where the gap to professionals was. H7 does not need a confirmatory experiment of its own.

**6. Model drift under one API name**

- **Empirical finding (an alias moves a great deal).** Between the March and June 2023 snapshots
  of GPT-4, accuracy on one arithmetic task went from 84.0% to 51.1%; the gain from a
  chain-of-thought instruction went from 24.4 points to −0.1; answer length from 638 characters
  to 4; obedience to a format instruction from 99.5% to 0.5%. On a medical exam accuracy moved 4
  points while 12% of answers changed (`chen-2023`).
- **Verified fact (what that paper does not show).** It compares two dated snapshots. It is not
  evidence that a pinned snapshot changes.
- **Empirical finding (pinned first-party snapshots looked stable; hosts did not).** Hourly
  monitoring of 189 endpoints from 10 providers over four months found 37 suspected changes, 0.86
  per endpoint-year; none on 19 OpenAI endpoints in 6.9 endpoint-years; 34 of 37 on open-weight
  models (Chauvin et al. 2026, triaged; the method needs token log-probabilities).
  In 2024, 11 of 31 hosted endpoints for Llama models differed from the reference weights (Gao,
  Liang and Guestrin 2025, triaged).
- **Verified fact (the vendor of this repo's roster has had silent faults).** By its own account,
  between August and early September 2025 three infrastructure faults degraded responses under
  unchanged model names: at the worst hour 16% of requests to one model were misrouted, about 30%
  of users of its coding tool had at least one affected message, and routing was "sticky". Its
  own evaluations "didn't capture the degradation" (lead, read).
- **Convention (how change is detected).** A fixed set of prompts sampled on a schedule and
  compared with a stored reference by a two-sample test on the outputs: maximum mean discrepancy
  with a string kernel reached a median power of 77.4% with about 10 samples per prompt (Gao et
  al. 2025); tests on first-token log-probabilities are far cheaper where the API returns them
  (Chauvin et al. 2026). Simple signals that moved most in `chen-2023`: the share of answers
  that differ from the reference, and output length.

## Gaps

Tried to refute by search, and could not:
- No head-to-head of 2026 systems against superforecasters on the same questions. The only human
  panel on ForecastBench is from July 2024 (leaderboard note, 2026-11-27). Metaculus has
  same-question comparisons with its own Pro forecasters (theme 1).
- No use of the bias, information and noise decomposition on inference-time methods (prompts,
  examples, memory, tools). One search; the only application to models found is to training
  rewards (Turtel et al. 2026).
- No application of the belief-movement test to model forecasts. One search; none found. Stream
  15a's `falck-2024` tests a related martingale property in in-context learning.
- No measurement of round-number bias in model forecasts or of its cost in accuracy. One search;
  only confidence-scale work in question answering.
- No drift study that measures probability judgements. The detection papers found detect that
  an endpoint changed, not what happened to calibration or hedging.

Not found in this pass, without a dedicated search:
- No evidence on calibration and discrimination of 2026 models under fixed, supplied information
  with no tools. Every recent prospective result allows search, and the one no-tool leaderboard
  was retired.
- No prospective, pre-registered test of a recalibration map fitted on earlier forecasts of the
  same system. `alur-2025` is retrospective; the Metaculus analysis does not say how it was
  fitted.
- No standard reference for the power of paired comparisons of probability forecasts; the
  figures in theme 4 are from individual studies.
- No licence or access check for FutureX, Bench to the Future or Prophet Arena.

## Limits of this pass

- **Spot check, 2026-11-27 (added by the planning session).** A fresh reviewer re-opened three
  of this stream's sources (`karger-2025` with the live site and its datasets repository,
  `alur-2025`, `satopaa-2021`) for nine figures; all nine were found, with these qualifications.
  - ForecastBench: the licence covers question sets, resolution sets and forecast sets, but the
    datasets repository's `forecast_sets` folder held only the round of 2024-07-21 on the day of
    the check. Whether other entrants' current forecasts can be had (the note mentions direct
    downloads from the site) was not verified; design rule 1's "paired comparisons without
    submitting" depends on it. The board removed on 2026-11-18 is called the "baseline
    leaderboard" by the source. The paper describes sets of 1,000 questions; the site's sets
    have had 500 since 2025-10-17. The board rates superforecasters above Claude Opus 5.5 only
    as "likely" (p = 0.08).
  - `alur-2025`: the aggregator that scores 0.1168 is the non-agentic supervisor (Table 10) and
    the 0.1140 it is set against is from Table 9; the agentic supervisor of Table 10 scores
    0.1125, better than the mean, as theme 3 says. The recalibration gains are subtractions from
    Table 11, not printed figures. The report's own numbers differ slightly between text and
    tables (0.11435 against 0.1140; a no-aggregation baseline of 0.1199 against 0.1182).

- arXiv papers were read as machine extractions of their HTML, journal articles as macOS PDFKit
  text. Equations were often garbled and were restated from the prose and checked against worked
  examples where the source had them. Numbers shown only in figures were not read (`alur-2025`,
  ensemble-size curve and superforecaster recalibration curve; `satopaa-2021`, the by-horizon
  figure; `mellers-2014`, bar charts).
- `augenblick-2021` was read in its November 2020 working-paper version, not the published one.
- The ForecastBench leaderboard was read from the page's data on one date. Row labels are not
  documented; comparisons between rows use different question subsets and a difficulty
  adjustment. No question, resolution or forecast file was downloaded, so nothing was recomputed.
- Metaculus material is the platform's own analysis, read on a discussion-forum mirror; its
  calibration analysis of May 2026 and its fall 2025 results were not located.
- Triaged rows rest on abstracts or partial reads as each row says.
- Searches (web, 2026-11-27): ForecastBench leaderboard and parity; Metaculus AI benchmark
  results; Prophet Arena; superhuman forecasting claims and critiques; pitfalls in evaluating
  forecasters; the BIN model and its use on LLMs; belief movement and LLMs; simulated ignorance;
  calibration and resolution of LLM forecasters; round-number bias; LLM API drift and change
  detection; the human-forecasting papers by title.

## Leads checked and not added as rows

Abstract or page read unless stated; none changes a design decision beyond what is said above.

- Schoenegger and Park (2023), arXiv 2310.13014: GPT-4 in a 2023 Metaculus tournament was no
  better than always answering 50% and worse than the crowd; the authors say their data do not
  support a midpoint-hedging explanation.
- Zou et al. (2022), Autocast, arXiv 2206.15474 v2 (NeurIPS 2022): thousands of tournament
  questions with a news corpus organised by date for backtesting; models far below a human
  expert baseline.
- Hsieh, Fu and Chen (2024), arXiv 2408.12036 v2: agents "competitive with" human predictions
  (201 Manifold questions, per Wilson 2026); the human bar and the date filter are criticised by
  FutureSearch.
- Center for AI Safety (2024), "FiveThirtyNine" post (Phan, Zeng, Mazeika, Khoja, Hendrycks):
  87.7% ± 1.4 accuracy against the Metaculus crowd's 87.0% on 177 resolved questions,
  retrospective. The technical report ("LLMs Are Superhuman Forecasters") is a file on a drive
  service and was not opened. The brief's title for it differs.
- FutureSearch (2024), "Contra papers claiming superhuman AI forecasting" (forum post, declared
  conflict of interest): read; source of the points in theme 2.
- Turtel, Franklin and Schoenegger (2025), arXiv 2502.05253; Turtel et al. (2025), arXiv
  2505.17989 v4: outcome-based fine-tuning and reinforcement learning of 14B models to the level
  of GPT-4o and o1. Out of scope.
- Lu (2025), arXiv 2507.04562 v3: o3 at 0.135 on 464 Metaculus questions against 0.023 for hired
  experts on a subset; whether the two forecast at the same time is not clear in what was read.
- Karkar and Chopra (2025), arXiv 2511.18394: forecasting ability varies by domain and framing.
- Dai, Teehan, Torabian and Ren (2026), arXiv 2605.27668: a small language model reads the
  question and the forecast and outputs a Beta distribution, trained on outcomes and crowd
  forecasts; it improves discrimination, so it is a second forecaster, not a recalibration.
- Mostafa, Shastri and Lee (2026), TimeSeek, arXiv 2604.04220: 10 models, 150 Kalshi markets,
  five checkpoints; web search helps every model overall and hurts in 12% of model-checkpoint
  pairs; two-model ensembles do not pass the market.
- Nechepurenko and Shuvalov (2026), Foresight Arena, arXiv 2605.00420 v2: the power figure in
  theme 4; its numerical results are a simulation, as v2 states.
- Chauvin et al. (2026), arXiv 2602.11083 v4 (ICML 2026): change detection from output tokens
  only, on prompts where two tokens are nearly tied at temperature 0; 8 of 53 endpoints changed
  in 23 days. Needs temperature control and a visible first token, which our transport may not
  give. Leshin et al. (2026), arXiv 2603.19022, and Dima et al. (2025), arXiv 2504.12335: other
  output-distribution monitors.
- Anthropic (2025-09), "A postmortem of three recent issues" (vendor engineering post): read;
  theme 6.
- Dai and Wang (2026), arXiv 2603.09309 v5: theme 5.
- Good Judgment Inc. (2026-04-14), "What ForecastBench Doesn't Measure (Yet)" (interested
  party), and an EA Forum analysis of 2026-08-21, "The Copier Line" (unreviewed): both read;
  used in `karger-2025`. Good Judgment's "Not So Fast" (2026-07-24) was not opened.
- Metaculus results for Q1 and Q2 2025 (Wilson; Wilson and Bash): headline numbers read.
- Satopää et al. (2014), International Journal of Forecasting 30(2): abstract only (a
  one-parameter logit aggregator, 1,300 forecasters, 69 events); the copy fetched under that
  title was a different paper by Satopää, Pemantle and Ungar, which is the triaged row.
- Karvetski et al. (2022), International Journal of Forecasting 38(2): working-paper abstract;
  top forecasters' rationales use more comparison classes and more two-sided reasoning.
- Mellers et al. (2015), Perspectives on Psychological Science 10(3): could not be opened; no
  claim taken.
- Stephenson, Coelho and Jolliffe (2008) and Ferro and Fricker (2012) on bias in the binned
  Brier decomposition: not opened; no claim taken.

## For the S3 design

Design rules, each with its evidence. "Thin" marks rules that rest on our reading or on one
source.

**Recommended question source for the prospective track**

1. **Use ForecastBench's fortnightly question sets, dataset questions as the primary set.**
   - *Licence:* CC BY-SA 4.0 for question sets, resolutions and forecast sets; code MIT.
   - *Cadence:* a set of 500 (250 dataset, 250 market) at 00:00 UTC every second Sunday, in the
     public datasets repository; resolutions refreshed nightly; dataset questions resolve at 7,
     30, 90, 180 and 365 days, so the first 250 outcomes arrive a week after each round.
   - *Why:* nothing has resolved when the set appears; resolution is by rule from named public
     series; the forecasts of several hundred other systems on the same questions can be
     downloaded, which gives paired comparisons without submitting; dataset rankings are stable
     within about a week. [`karger-2025`]
   - *Bars, fixed before the first round:* always 0.5; the base rate per source and question
     type computed in code; the benchmark's own run of the roster model, whose forecasts should
     be in the published forecast sets (not checked); for market questions the price on the due
     date. [`karger-2025`; Murphy 2026]
   - *Owner decisions it needs:* pulling the files (AGENTS.md rule 17); whether the model may
     search, which rule 7 forbids, or receives a frozen packet built by code (the series
     history, the freeze value and its date), which keeps rule 7 and holds information fixed
     across arms. The packet route measures a handicapped configuration and should be labelled
     so. Submitting to the leaderboard is not needed and would require an account.
   - *Cautions:* the question mix changed in autumn 2026, so pool rounds only within one
     regime; threshold questions hide tail errors [Merrill et al. 2026]; market questions test
     the edge over a price and should be a secondary read-out.
   - *Second source, later:* the Metaculus bot tournaments have a professional comparator on
     about 100 questions a season and numeric questions, but need an account and public
     forecasts, and Metaculus's terms did not allow redistribution without express permission
     [`karger-2025`, Table 14]. Thin: terms were not read directly.
2. **Keep S2's sealed episodes as v0 and add ForecastBench as the second source** only after the
   owner's decision; the draft's ledger fields already cover what ForecastBench needs (question
   id, source, freeze value, due date, resolution dates).

**Protocol guardrails**

3. **Fix the question set, the scoring rule, the clip and the treatment of unparsable answers
   before any outcome exists; drop nothing afterwards.** Annulled questions are reported as a
   count. [`paleka-2025`; Wilson and Bash 2026]
4. **Hold information fixed across arms and record the packet's hash.** An arm that sees more is
   a different experiment: search or a price moved scores by 0.01 to 0.03 Brier where the best
   prompt structure moved them by about 0.002. [`alur-2025`; `karger-2025`; `halawi-2024`]
5. **No historical question as evidence, even with instructions to forget.** [Li et al. 2026;
   `paleka-2025`]
6. **At least two samples per item in every arm, and intervals that include sample variation.**
   Cluster on the item or world; interleave arms in time. [`alur-2025`; `chen-2023`]
7. **Report by stratum of base rate and of horizon, beside the base-rate forecaster in each.**
   [`paleka-2025`; Yang et al. 2025]
8. **At least two disjoint forecast dates before any ranking of arms is read, and no "best arm"
   score without a fresh round.** [`paleka-2025`; Wilson and Bash 2026]
9. **Estimate the resolution-error rate** by checking a sample of resolutions twice. Thin.
   [`paleka-2025`; Bosse et al. 2026]

**Formulas**

10. **Expected scores when the posterior q is known** (binary outcome, forecast p).
    - Brier: E[(p − Y)²] = q(1 − q) + (p − q)². The excess over the best possible is (p − q)².
    - Log: E[−ln p(Y)] = H(q) + KL(q‖p), with H(q) = −q ln q − (1 − q) ln(1 − q) and
      KL(q‖p) = q ln(q/p) + (1 − q) ln((1 − q)/(1 − p)). The excess is KL(q‖p).
    - Source: Gneiting and Raftery (2007), equations 6 and 7 and Examples 1 and 3 (entropy and
      divergence of a proper score; squared distance for Brier, Kullback-Leibler for log). The
      binary algebra is ours. Their Brier score sums over both outcomes, so their divergence is
      2(p − q)²; the single-probability form used here halves it.
    - Why it matters: for two forecasts p1 and p2 of one item the realised Brier difference is
      (p1 − p2)(p1 + p2 − 2Y), with mean (p1 − q)² − (p2 − q)² and variance 4q(1 − q)(p1 − p2)².
      Scoring against q removes that variance (our arithmetic). The draft's design §7.1 is
      right to make this primary.
11. **Brier decomposition.**
    - Classical, for forecasts taking k values z_j, each used n_j times with o_j events, overall
      frequency ȳ: mean Brier = (1/n) Σ n_j (o_j/n_j − z_j)² − (1/n) Σ n_j (o_j/n_j − ȳ)² +
      ȳ(1 − ȳ), that is reliability − resolution + uncertainty. Source: Murphy (1973), as
      restated in Dimitriadis et al. (2021, Appendix C).
    - Use instead, for continuous forecasts: mean score = MCB − DSC + UNC, where MCB = S(p) −
      S(c), DSC = S(ȳ) − S(c), UNC = S(ȳ), S is the mean Brier or log score and c is the
      isotonic (pool-adjacent-violators) recalibration of p. Source: Dimitriadis et al. (2021,
      equation 3).
    - This is H7 as a measurement: MCB is all that any monotone post-processing could remove in
      sample; DSC is what it cannot add. Report both per arm with bootstrap intervals. In-sample
      MCB is biased upwards in small samples, which is why the draft's §7.3 fits the map on
      development items; keep that. Thin on the size of the bias: not quantified in what was
      read.
12. **Calibration slope and intercept.** Fit logit P(Y = 1) = a + b · logit(p). Slope b: target
    1; b > 1 forecasts too moderate, b < 1 too extreme. Intercept: target 0, by convention
    estimated with b fixed at 1; negative means forecasts too high. Sources: Van Calster et al.
    (2019) for definitions and targets (the estimation recipe is the standard one and was not in
    the text read); `alur-2025`, Appendix G.2, for the identity with Platt scaling,
    p' = sigmoid(α · logit(p) + log d).
    - Report b at k = 1 and at the k-sample mean. Sample noise lowers the slope (noise reads as
      overconfidence, `satopaa-2021`); a hedge raises it. If b rises well above 1 after
      averaging, the hedge is in the model and not in the sampling [`alur-2025`: 2.27 after ten
      runs]. Thin: the two-k comparison is our reading.
    - Do not confuse it with the response slope of the draft's §7.2 (model log-odds regressed on
      true log-odds). Under-reaction gives a response slope below 1 and a calibration slope
      above 1.
13. **Belief-movement test.** For a stream of probabilities π_0 … π_T on one event: movement
    m = Σ (π_{t+1} − π_t)²; uncertainty reduction r = π_0(1 − π_0) − π_T(1 − π_T). Under
    Bayesian updating E[m] = E[r]. Pool one-step observations: X = mean(m) − mean(r),
    X_norm = mean(m)/mean(r), Z = √n · X / s. Source: `augenblick-2021`, Proposition 1 and
    section 2.4.
    - Start sequential items away from a prior of 1/2 (the test is blind there).
    - Compute it on the mean of k samples per step and also at k = 1; sample noise adds 2σ² per
      step and looks like over-reaction.
    - Require total movement of at least 3 before reading Z; cluster on the item.
    - Human reference: 1.20 for tournament forecasters, 1.01 to 1.05 for a betting market.
    - With the true posterior known, compare the model's m and r each with the Bayesian's: the
      pair separates over-reaction, under-reaction, base-rate neglect and confirmation.
14. **Sample size for a paired contrast on realised outcomes.** n ≈ 7.85 σ_d² / δ² for 80% power
    at 5%, with σ_d the SD of per-item score differences. With σ_d = 0.12: about 280 items for
    a difference of 0.02, 1,130 for 0.01. One ForecastBench round of dataset questions gives 250
    forecasts per horizon, so a 0.02 contrast needs at least one round and a 0.01 contrast at
    least four to five; more in practice, because horizons of one series and questions from one
    source are not independent. [`card-2020` for the approach; stream 12 for σ_d; Nechepurenko
    and Shuvalov 2026 give 350 for 0.02.] Thin: σ_d and the clustering for our items are not
    yet measured.

**What to expect, and what not to test**

15. **Treat H7 as answered in direction and measure its size, not its truth.** Pre-register one
    correction, p' = sigmoid(α · logit(p̄)) with α fitted on development items, applied equally
    to every arm, and report MCB and DSC before and after. Expect 0.004 to 0.006 Brier at most
    and less for Opus 5.5. Do not use a flexible map as the correction. [`alur-2025`;
    Murphy 2026; `halawi-2024`]
16. **Clip as well as extremise.** Stretch the middle, cap the ends, with the cap fixed in
    advance. [Wilson 2026; `paleka-2025`] Thin: the evidence for capping is a correlation among
    29 surveyed prize winners.
17. **The ensemble of plain samples is the reference for every method of RQ3,** at equal cost,
    and the bias, noise and information split is the description of what each method changed.
    Expect methods that help to help through noise. [`satopaa-2021`; `alur-2025`; `halawi-2024`]
    Thin: the noise finding is about people.
18. **Do not extremise an average of one model's samples on wisdom-of-crowds grounds.** Its
    samples share their information. Extremising is justified only by a measured slope above 1
    on development items. [Baron et al. 2014; Satopää, Pemantle and Ungar 2014] Thin: our
    reading of theory built for people.
19. **Expected level on the prospective track.** With search, Opus 5.5 is about one Brier Index
    point below the 2024 superforecaster median on dataset questions and five below the best
    scaffold; raising effort from low to extra-high is worth about 0.016 Brier. Without search
    expect clearly less. A prompt or memory method should be expected to move the score by less
    than one sampled forecast's noise. [`karger-2025`; stream 12]
20. **Make no claim against superforecasters or professionals.** Claim only positions relative
    to forecasters who answered the same questions on the same date. [`karger-2025`]

**Drift monitor**

21. **Pin dated model IDs and log every piece of version metadata the transport returns.**
    [`chen-2023`]
22. **A fixed probe set, run at production settings before and after every experiment batch and
    at least weekly while the ledger is open.** About 30 items from the synthetic generator with
    known posteriors, 10 samples each. Store the first run as the reference. Track: excess Brier
    against the posterior; mean log-odds and its spread (the hedge); share of answers that parse;
    output length; and a two-sample test of the answer distributions against the reference.
    Calibrate the alarm on two back-to-back runs at the start. [`chen-2023`; Gao et al. 2025]
    Thin: the probe size is our choice, and the token-level detectors that have published power
    need log-probabilities or temperature control that our transport may not expose.
23. **On an alarm, re-run the control arm before reading any contrast, and never compare arms
    run on different dates without a control in each.** The vendor's own incident shows faults
    that affect a share of requests for weeks and that ordinary benchmarks miss. [`chen-2023`;
    vendor postmortem]
