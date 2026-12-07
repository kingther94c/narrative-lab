# Pitfalls in Evaluating Language Model Forecasters

- **Citation:** Daniel Paleka, Shashwat Goel, Jonas Geiping and Florian Tramèr (2025). arXiv
  2506.00723, v1 of 31 May 2025 (the only version listed). An ICLR 2026 poster page and an
  earlier ICML 2025 position-paper version appeared in search results and were not opened.
- **Link:** https://arxiv.org/abs/2506.00723 (HTML read: https://arxiv.org/html/2506.00723v1)
- **Stream:** 15b, forecasting evaluation (S3). The same first author's earlier paper on
  consistency checks is `paleka-2024-consistency-checks`.
- **Verified against source:** yes, 2026-11-27. arXiv HTML of v1 as extracted text: abstract,
  sections 1 to 5, Appendices A to E (the proofs in D and E in outline). Appendix F (question
  templates) was not read. Figures by caption only.

## Question
Why are claims that LLM forecasters match or beat people hard to trust, and what would a sound
evaluation look like? The paper is an argument with examples and small measurements, not a new
benchmark.

## Data
Re-analysis of published benchmarks (Halawi et al. 2024; Tao et al. 2025; Dai et al. 2025;
Paleka et al. 2024; ForecastBench), search-engine screenshots, counts of Manifold questions, and
a weak text classifier trained on question wording. No company documents.

## Method
A taxonomy in two parts, each item with examples, a measurement where the authors had one, and a
suggested remedy.

**Part 1: can the result be trusted? (leakage in backtests)**
1. *Logical leakage.* Choosing questions that have resolved by the evaluation date reveals
   answers. "Will X happen before 2040?" can only have resolved by 2025 if X happened.
2. *Date-restricted retrieval is unreliable.* Pages are edited after their stated date; pages
   carry live widgets and comments; and the ranking model itself was trained on the future, so a
   search for "jan 6" limited to 2020 returns results shaped by 2021.
3. *Cutoff dates are a guideline.* A stated cutoff is not a guarantee, and system prompts and
   post-training can carry later facts.

**Part 2: does a good score mean a good forecaster?**
4. *Piggybacking on human forecasts.* Market prices are in the training data or reachable by
   search, so "matches the crowd" can be circular.
5. *Gaming by betting.* When questions share a latent cause, committing to one outcome maximises
   the chance of topping a leaderboard; the top entry of many is then overstated.
6. *Skewed question sets.* Platforms over-represent what their users like; ForecastBench's
   non-market questions follow a few time-series templates.
7. *Imperfect metrics.* Calibration can reward a useless forecaster; accuracy is not proper;
   Brier scores are not comparable across base rates; label noise breaks propriety.

## Outcome variable and horizon
Not applicable.

## Result
Empirical findings unless marked.
- **Logical leakage is measurable.** At least 3.8% of Halawi et al.'s questions resolved "early"
  and need no forecasting; at least 10% of Tao et al.'s are trivial given the resolution date.
- **Questions generated from news after the fact are answerable from their wording.** A DeBERTa
  classifier from 2021, with no retrieval and a temporal split, reaches up to 80% on a
  four-option set built from news (chance 25%), 55% when the authors rebuild that pipeline with
  a newer model, and 55% and 59% on balanced Metaculus and Manifold questions. The authors
  estimate that over 90% of one news-generated set consists of questions too specific to have
  been asked beforehand, and call that judgement subjective.
- **Retrieval leaks (examples, not rates).** A search restricted to January to September 2024
  returned a page dated 14 January 2024 that reports the Nobel Peace Prize of October 2024.
- **Cutoff (one example, flagged by the authors as inconclusive).** GPT-4o (August 2024), stated
  cutoff October 2023, produced the date of a November 2023 meeting when the system prompt
  suggested a later cutoff.
- **Label noise.** Paleka et al. (2024) report 1 to 5% wrong resolutions from automated
  resolution. Verified fact (their Appendix D): with a constant probability of a flipped label,
  truthful reporting no longer maximises the expected log score; pulling forecasts away from 0
  and 1 does better, by an amount of order the noise rate squared.
- **Metrics (verified facts, by construction).**
  - A forecaster who gives each of 100 candidates 1% is perfectly calibrated and useless; one who
    gives 10% to five front-runners including the winner is worse calibrated and more useful.
  - A forecaster who always gives the correct base rate b scores b(1 − b). In a set that is half
    coin flips and half 5% events, perfect foresight on the rare half gives about 0.125 overall,
    while improving the coin flips from 0.25 to 0.15 with no skill on the rare half gives about
    0.10. An average Brier score mostly measures skill on questions near 50%.
- **The backtest window is closing (their Figure 7, hypothesis about the trend).** Cutoffs are
  moving closer to release dates, which leaves fewer and shorter-horizon resolved questions.
- **Authors' recommendations (convention proposed).** Prefer live evaluation. In a backtest keep
  only questions whose every possible answer could be verified by the evaluation date; retrieve
  from a frozen, dated corpus or a source with reliable dates; keep a buffer of months after the
  stated cutoff. Measure the edge over the crowd and let the forecaster see the price. Evaluate
  over several disjoint periods with different forecast dates. Report Brier score, log score
  and calibration together.
- **Authors' caveat.** "We also do not have proof that the benchmark issues we uncover would
  lower the performance claims"; the argument is that the evaluations cannot be trusted, not
  that the claims are false. They note that ForecastBench shows fewer leakage problems than the
  others.

## Look-ahead and memorisation
It is the subject. The paper's position is the brief's: only forecasts made before the outcome
exists are clean, and a backtest needs a frozen corpus, a logical filter on questions and a
buffer after the cutoff. It adds one channel this repo had not listed: the retriever's ranking,
which is trained on the future even when every returned page is old.

## What it settles for us
- **Supports S3's ban on historical backtests as evidence, and S3's plan to give the model a
  frozen packet instead of search.** A packet built by code from dated sources removes both the
  edited-page channel and the ranking channel.
- **Question selection for the prospective track must be fixed before outcomes exist.** Any
  filter applied after resolution (dropping annulled or "uninteresting" questions) reintroduces
  logical leakage and survivorship.
- **Report by base-rate stratum.** A pooled Brier score is dominated by questions near 50%. S3's
  synthetic items should be stratified by prior and posterior, and the prospective track should
  report the score beside the base-rate forecaster's within each source and question type.
- **Clip probabilities before the log score, and fix the clip in advance.** With any resolution
  error the log score punishes honest extreme forecasts; the draft's clip to [0.001, 0.999] is
  the right kind of guard. A resolution-error rate should be estimated for the prospective
  track by double-checking a sample of resolutions.
- **Several periods, not one.** A method that wins one season may have bet on one latent event.
  S3's prospective claims need at least two disjoint forecast dates before any ranking is read.
- **Never select the best of many arms on the prospective set and report its score.** The
  winner's curse applies to our own arms as it does to a leaderboard.

## Limits
- A position paper: most evidence is by example, with few rates and no intervals.
- The cutoff example is a single prompt that the authors themselves hedge.
- It does not quantify how much any published result is inflated.
- Its analysis of ForecastBench predates the benchmark's October 2025 scoring change and the
  2026 changes of question sources.
