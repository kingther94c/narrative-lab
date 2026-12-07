# AIA Forecaster: Technical Report

- **Citation:** Rohan Alur, Bradly C. Stadie, Daniel Kang, Ryan Chen, Matt McManus, Michael
  Rickert, Tyler Lee, Michael Federici, Richard Zhu, Dennis Fogerty, Hayley Williamson, Nina
  Lozinski, Aaron Linsky and Jasjeet S. Sekhon (2025). Technical report, arXiv 2511.07678, v1
  of 10 November 2025 (the only version listed). A secondary source attributes it to Bridgewater
  AIA Labs; the affiliation was not checked in the text read. No venue.
- **Link:** https://arxiv.org/abs/2511.07678 (HTML read: https://arxiv.org/html/2511.07678v1)
- **Stream:** 15b, forecasting evaluation (S3)
- **Verified against source:** yes, 2026-11-27. arXiv HTML of v1 as extracted text: abstract,
  sections 3 to 8, Tables 1 to 17, Appendices A, B, C, E and G.2. Sections 1 and 2 were skimmed;
  Appendices D, F and G.1 were not read. Figures by caption only, so the curve of Brier score
  against ensemble size and the superforecaster recalibration curve were not read as numbers.

## Question
Can an LLM system reach superforecaster accuracy on binary questions, and which of its parts
(search, ensembling, a reconciling supervisor, statistical correction) carry the gain?

## Data
- **FB-7-21:** the 498 ForecastBench forecasts of the July 2024 round, with that round's public
  and superforecaster medians. **FB-8-14:** a later snapshot of the same round with 602
  forecasts resolved. **FB-Market:** the 76 market questions among them.
- **MarketLiquid (their own):** 322 markets from "a popular public prediction market platform"
  on politics, economics, finance and technology, resolved 2 April to 23 May 2025, open at least
  a week with at least 5,000 contracts traded; five forecast dates per market, 1,610 forecasts.
- **Live test:** about 1,500 open markets a night, 250 sampled each night, 15 to 21 August 2025.
- Base model OpenAI o3 unless stated. Search through two commercial providers (anonymised) and
  an internal news corpus. No company documents.

## Method
- **Pipeline.** M agents (10 in the reported runs) each search adaptively and give a
  probability. A supervisor reads their reasoning, lists disagreements, runs further searches to
  settle them, and may replace the mean with its own forecast, but only when it rates its update
  "high" confidence. A fixed Platt scaling is applied last.
- **Platt scaling as extremising.** p' = sigmoid(α · logit(p)), with no shift term and
  α = √3 ≈ 1.73, a value taken from Neyman and Roughgarden (2022) "to avoid the risk of
  overfitting to the benchmarks". Appendix G.2 shows that this is the transformation
  p^α / (p^α + (1 − p)^α) of Baron et al. (2014).
- **Retrospective evaluation with a leak audit.** The FB questions had resolved when the system
  ran, so search was date-restricted. An LLM judge flagged search results that reveal the
  future; the judge was validated by hand on 502 traces.
- **Statistics.** Bootstrap p-values on per-question Brier differences, as in ForecastBench. The
  authors state that this ignores the run-to-run variation of the model.

## Outcome variable and horizon
Brier score on binary questions; horizons from one day to months.

## Result
Empirical findings.

**Headline (Tables 2, 12 to 15).**

| Set | AIA | Superforecaster median | Market price | o3 alone |
|---|---|---|---|---|
| FB-7-21 (498) | 0.1076 | 0.1110 (p = 0.15) | n/a | 0.1221 |
| FB-8-14 (602) | 0.1099 | 0.1152 (p = 0.09) | n/a | 0.1262 |
| FB-Market (76) | 0.0753 | 0.0740 (p = 0.43) | 0.0965 (0.0956 in Table 12) | 0.1096 |
| MarketLiquid (1,610) | 0.1258 | n/a | 0.1106 (p = 0.06) | 0.1324 |

"Statistically indistinguishable from superforecasters" rests on these p-values. On the harder
market set the system is worse than the price.

**Search (Table 3, FB-7-21, no supervisor, no scaling).** None 0.1230; non-agentic search 0.1217
and 0.1174 by provider; agentic search 0.1182 and 0.1140. The weakest search is no better than
none, which the authors offer as the reason earlier work found search useless.

**Market price in the prompt (Table 4, FB-Market).** No search 0.116; with the price 0.103; the
price alone 0.096; agentic search without the price 0.085; with it 0.075.

**Live markets (Table 8).** On 64 markets that closed by 26 August 2025: with search 0.1002,
without search 0.3609, price 0.1111. Without search the system is worse than always saying 0.5.

**Ensembling (Tables 9 and 10, FB-7-21).** One forecast 0.1182; mean of ten 0.1140; trimmed mean
0.1142; median 0.1138. An LLM that reads the ten and answers: 0.1168. An LLM that picks one of
the ten: 0.1191, against 0.1199 for no aggregation in that run. The searching supervisor: 0.1125.

**Statistical correction (Table 11, FB-7-21).** The uncorrected score in this table is 0.1140,
the same figure as the mean of ten in Table 9; the text does not say which stage it is.

| Method | Fixed parameter | Fitted in sample (leave-one-out) | Fitted on another set (Halawi et al.) |
|---|---|---|---|
| Platt scaling | 0.1076 | 0.1071 | 0.1104 |
| Log-odds extremising | 0.1085 | n/a | n/a |
| Isotonic regression | n/a | 0.1097 | 0.1134 |
| Linear regression | n/a | 0.1119 | 0.1125 |

- The gain from the fixed correction is 0.0064 (5.6%). Fitted out of sample it is 0.0036.
  Isotonic regression fitted out of sample gains 0.0006.
- The largest gains come from forecasts between 0.2 and 0.4 and between 0.6 and 0.8.
- The coefficient that fits the system best is 2.27; the one that fits the superforecaster
  median best is 1.72. Both are above 1: both are too moderate. The authors say the system stays
  ahead of the superforecaster median across a range of coefficients applied to both (their
  Figure 6, not read as numbers).
- Authors' statement: prompt changes were "largely ineffective" at removing the hedging; "post
  hoc calibration only helps when initial judgments are already on the correct side of 0.5".

**Base models (Table 16, MarketLiquid, no supervisor).** Claude Sonnet 4 0.1195; o3 0.1242;
GPT-5 0.1412; Gemini 2.5 Pro 0.1456; GPT-4o 0.1485.

## Look-ahead and memorisation
- **Pre-training.** The base model's cutoff precedes the questions. The report gives it as 31
  May 2024 in section 5.1 and as October 2023 in Appendix B; either is before July 2024.
- **Search.** Estimated share of search results that reveal the future: about 1.65% (236 of
  4,411 flagged; judge precision and recall from the hand audit: 16 true and 65 false positives,
  9 misses in 502 traces). Dropping every flagged response moves the Brier score from 0.1159 to
  0.1161; scoring every question with five or more flags as 0.5 gives 0.1166.
- **The leak rate depends on the model.** An open-weight model scored 0.1076 on MarketLiquid, an
  apparent best; 17.09% of its search queries leaked the future and 57% of the benchmark was
  affected. The authors call the result "a mirage".
- **Sources of leaks found.** Live data widgets on archived pages; continuously edited pages
  (Wikipedia) returned in their current version despite a date filter.
- The live test has no leak by construction, and is small (64 resolved markets).

## What it settles for us
- **H7's cheap half, with sizes.** A one-parameter extremising correction fixed in advance was
  worth 0.006 Brier on a system that hedges; fitted on other data it was worth 0.004;
  flexible recalibration fitted on other data was worth almost nothing. So: one parameter,
  fitted on development items only, and expect a few thousandths. Do not use isotonic
  regression as the correction (it is still the right tool for measuring miscalibration).
- **The hedge towards 0.5 is real and survives ensembling and prompting.** A fitted slope of
  2.27 after averaging ten runs means that sample noise is not the whole story; the model's
  stated probabilities are too moderate even on average. S3 should estimate the calibration
  slope per arm at k = 1 and at k = 5 to separate the two.
- **An average of samples is the baseline every aggregation method must beat.** Ten samples were
  worth 0.004; an LLM reading the ten was worse than their mean; only an aggregator that fetched
  new information did better, by about 0.0015 (0.1125 against 0.1140, figures from two tables
  whose baselines differ). This matches `halawi-2024` and is the ensemble frontier S3's design
  §7.7 already uses.
- **Information dominates everything else.** Search was worth 0.009 on ForecastBench and the
  whole difference between worse-than-chance and market-level on live short-horizon markets.
  Any prospective arm that differs in the information it sees is not comparable with one that
  does not; hold the packet fixed across arms.
- **Run-to-run variation must be in the interval.** One run per item understates uncertainty
  "dramatically" in the authors' words; S3 needs at least two samples per item in every arm.
- **A leak audit has to be repeated for each model.** A filter that leaves 1.65% of leaks for
  one model left 17% for another.

## Limits
- The headline comparison with superforecasters is retrospective, on one question round from
  July 2024, against 39 people answering under time pressure. The live test is against a market
  price on 64 markets.
- The extremising coefficient was not fitted, but the pipeline as a whole was developed with
  these benchmarks in view; no pre-registration or held-out round is described in what was read.
- A technical report from a firm with a product interest; search providers are anonymised and
  the internal news corpus is not available, so the system cannot be reproduced.
- ForecastBench's dataset questions are half the FB sets; the report itself calls ForecastBench
  "a relatively easy forecasting benchmark".
