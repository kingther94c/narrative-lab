# ForecastBench: A Dynamic Benchmark of AI Forecasting Capabilities

- **Citation:** Ezra Karger, Houtan Bastani, Chen Yueh-Han, Zachary Jacobs, Danny Halawi, Fred
  Zhang and Philip E. Tetlock (2025). ICLR 2025 (poster, per the benchmark's docs page). arXiv
  2409.19839; v1 30 September 2024, v5 28 February 2025. Version read: v5, HTML. Read with it:
  Simas Kučinskas, Houtan Bastani and Ezra Karger, "ForecastBench: Updated Ranking Methodology"
  (technical report, 13 pages; the docs page dates it 3 October 2025), and the benchmark's
  website, wiki and datasets repository as they stood on 2026-11-27.
- **Link:** https://arxiv.org/abs/2409.19839 (HTML read: https://arxiv.org/html/2409.19839);
  https://www.forecastbench.org/ ; report:
  https://www.forecastbench.org/assets/pdfs/forecastbench_updated_methodology.pdf ; data:
  https://github.com/forecastingresearch/forecastbench-datasets
- **Stream:** 15b, forecasting evaluation (S3)
- **Verified against source:** yes, 2026-11-27.
  - Paper, v5 HTML as extracted text: abstract, sections 1 to 6, Tables 1, 2, 14, 25 and 26,
    Appendices A, B (opening), C.1, G, I and M. Not read: Table 3, Appendices D to F, H, J to L.
  - Technical report: read in full (PDFKit text; figures by caption).
  - Website, read 2026-11-27: home, About, Leaderboards, Explore, Datasets, Docs. The two
    leaderboard tables were read from the page's own data scripts (server stamp: last modified
    2026-11-27 08:06 GMT): 528 rows on the tournament board, 768 on the preliminary board.
  - GitHub wiki: Changelog (edited 2026-11-18) and "How to submit" (edited 2026-11-20). Datasets
    repository: README and LICENSE only. No question set, resolution set or forecast set was
    downloaded.
  - Forecasting Research Institute posts of 2025-10-08, 2026-01-29, 2026-03-04 and 2026-07-16.
  - The code was not opened. The model labels on the leaderboard are not documented in anything
    read, so what a label such as "high-web-search-128k" switches on is our reading of the label.

## Question
How accurate are LLM systems at forecasting events that have not happened yet, measured on a
question set that is regenerated continuously, and how do they compare with the general public
and with superforecasters?

## Data
- **Question bank (paper, Table 1).** 6,435 questions at the time of writing: 2,060 from
  "market" sources (Polymarket 915, Metaculus 722, Manifold 405, RAND Forecasting Initiative 18)
  and 4,375 "dataset" questions generated from templates over time series (ACLED 3,220, Yahoo
  Finance 509, Wikipedia 428, FRED 166, DBnomics 52). All binary. A dataset question asks, for
  example, whether a series will be above its value on the forecast date by the resolution date.
- **Rounds.** A question set every two weeks. In the paper: 1,000 questions for models (500
  standard, 500 "combination" questions asking for the joint outcomes of two questions) and a
  200-question subset for humans. Dataset questions ask for one forecast per horizon: 7, 30, 90,
  180, 365, 1,095, 1,825 and 3,650 days. Market questions ask for one forecast.
- **Humans (one round only, 2024-07-21).** 500 members of the public (Prolific and Facebook), 20
  questions each, at least 40 answers per question, mean 49. 39 superforecasters over nine days,
  individual forecasts first and then a stage in which they saw one another's forecasts and
  could discuss; at least 3 answers per question, mean 8. Each group is scored by its median.
- **Models in the paper.** 17 models of 2023 and 2024 (GPT-4 family, Claude 2.1 to 3.5 Sonnet,
  Gemini 1.5, Llama, Mistral, Qwen) under seven set-ups: zero-shot or scratchpad prompt, with or
  without retrieved news, with or without "freeze values" (for a market question the market
  price on the day the set was built, ten days before the due date; for a dataset question the
  latest value of the series), and a three-model ensemble.
- **As run on 2026-11-27 (verified facts from the site and wiki).**
  - 500 questions per round, 250 market and 250 dataset; combination questions were dropped on
    2025-10-17. Rounds every two weeks since 2025-03-02. The question set appears in the public
    datasets repository at 00:00 UTC on the due date and forecasts are due by 23:59:59 UTC.
  - Sources changed in 2026: RAND/INFER removed (2026-08-05, the initiative ended); Kalshi added
    (2026-08-19); Manifold dropped (2026-09-24); Yahoo Finance questions dropped and replaced by
    new ones (2026-09-24, 2026-10-02); DBnomics expanded (2026-09-23); low-probability ACLED
    questions and seasonal weather questions removed (2026-10-02); SerpApi questions added
    (2026-10-05). Dataset horizons cut to 7, 30, 90, 180 and 365 days (2026-09-30).
  - The About page still lists dataset sources as ACLED, DBnomics and FRED and market sources as
    Kalshi, Metaculus and Polymarket, which does not mention the Yahoo Finance and SerpApi
    questions the changelog says were added in October.
- **Licence and access (verified facts).** Datasets: CC BY-SA 4.0 (repository README and LICENSE;
  paper Appendix A). Code: MIT. The paper says "No restrictions are placed on who may use our
  datasets, nor to what end". Published: every question set, nightly resolution values, nightly
  question fixed effects, nightly leaderboards, the individual public and superforecaster
  forecasts of 2024-07-21, and, as direct downloads, all submitted forecast sets (1.3 GB) and
  processed forecast sets (138 MB). Manifold and Metaculus gave express permission for
  redistribution (paper Table 14).

## Method
- **Paper.** Brier score (f − o)², averaged within dataset questions and within market questions,
  then the two means averaged. Unresolved market questions were scored against the current crowd
  forecast. Missing forecasts were imputed (crowd forecast or 0.5). Pairwise bootstrap p-values
  on per-question score differences; the authors note that the bootstrap treats questions as
  independent (Appendix G).
- **Since 2025-10-07 (technical report).**
  - *Difficulty-adjusted Brier score.* Model b_ij = α_i + γ_j + ε_ij for forecaster i and
    question j. The adjusted score is b_ij − γ̂_j, shifted so that always answering 0.5 scores
    0.25. For dataset questions γ̂_j comes from a two-way fixed-effects regression. For market
    questions γ̂_j is the market's own Brier score on the due date (weight w_mkt = 1), chosen so
    that "forecasters can only rank above the market by outperforming it".
  - Models more than a year past their training cutoff are left out of the difficulty estimate.
  - Only resolved market questions are scored. Missing forecasts are imputed as 0.5. A forecaster
    must answer at least 95% of each question type, and needs at least 50 resolved market
    questions. A model joins the leaderboard 50 days after its first submission; a preliminary
    board shows dataset questions only, earlier.
  - *Simulation check.* On the July 2024 round (141 forecasters, 473 resolved questions, complete
    overlap) rankings were recomputed from artificially incomplete data. With drift in model
    quality and question difficulty across rounds the adjusted score recovers the true ranking
    with Spearman 0.91, against 0.81 for the Metaculus-style peer score, 0.78 for an absolute
    Brier skill score and 0.64 for the raw Brier score; a percentage Brier skill score is useless
    (−0.13). Top-20 retention is only 0.53 even for the best method.
  - *Stability.* Dataset-question rankings correlate above 0.90 with final rankings within 7
    days; market-question rankings plateau at 0.8 to 0.9 after about 50 days.
- **Since 2026-03-04.** Scores are displayed as a Brier Index, (1 − √Brier) × 100. The institute
  corrected its own claim that the index is proper: for one question it reduces to absolute
  error, which rewards reporting 0 or 1. The ranking is unchanged because the transformation is
  applied after averaging.
- **Reference forecasters run every round.** Always 0, always 0.5, always 1, random; "Imputed"
  (0.5 on dataset questions, the market price on the due date on market questions); "Naive"
  (Prophet on dataset questions, the market price of the previous day on market questions).
- **Boards.** Tournament (anything goes: tools, scaffolds, ensembles, fine-tuning; open to
  outside teams since October 2025, three submissions per round) and preliminary. A no-tool
  "baseline" board was removed on 2026-11-18 because "models without web search are relatively
  handicapped".

## Outcome variable and horizon
Binary outcomes. Dataset questions at 7 to 365 days (formerly to 10 years); market questions at
whatever horizon the market has.

## Result
**Paper, July 2024 round (empirical findings, Table 2; N = 422 dataset and 76 market forecasts).**
- Superforecaster median 0.096 overall (dataset 0.118, market 0.074; interval 0.076 to 0.116).
  Public median 0.121 (0.153, 0.089). Best model, Claude 3.5 Sonnet with scratchpad and freeze
  values, 0.122 (0.138, 0.107); p < 0.001 against superforecasters.
- The best models all had the market price. The best model without it scored 0.136.
- Retrieved news did not help ("Access to recent topical news ... did not improve performance").
- By horizon (Table 26), Claude 3.5 Sonnet against superforecasters: 7 days 0.093 and 0.076; 30
  days 0.163 and 0.121; 90 days 0.151 and 0.172; 180 days 0.110 and 0.082. By category (Table 25)
  the largest gap is Economics and Business, 0.224 against 0.134 (N = 181).

**Institute posts (empirical findings as reported).**
- 2025-10-08: superforecasters 0.081, best model (GPT-4.5) 0.101, difficulty-adjusted; state of
  the art improving by about 0.016 a year; parity extrapolated to November 2026 (95% interval
  December 2025 to January 2028). Given the market price in the prompt, models copied it: GPT-4.5
  correlated 0.994 with the price and returned it exactly on 26 of 122 questions.
- 2026-01-29: outside teams at ranks 2 and 3, 0.017 behind superforecasters. xAI gave the model
  search and a Python tool and averaged eight forecasts. Cassi ran a retrieval pipeline, an
  ensemble and an LLM aggregator, then compared with the market price and let an LLM adjust
  (worth "nearly 0.01"); it reported using no post-hoc calibration.
- 2026-07-16: "likely reached parity". Several systems were statistically indistinguishable from
  the superforecaster median (one-sided bootstrap p 0.41, 0.16, 0.15, 0.14); 17 submissions were
  above it on dataset questions. Stated caveats: the human forecasts date from 2024, the
  comparison "relies on a statistical extrapolation that grows less reliable over time", and the
  intervals overlap. A new superforecaster round was announced for autumn 2026.

**Leaderboards as read on 2026-11-27 (verified facts about what the page showed; the human rows
are still marked as surveyed in July 2024).** Brier Index, higher is better; our conversion to a
Brier score in brackets.
- Tournament board, overall: best entry 69.5 (interval 68.1 to 70.9; an anonymous team; 0.093).
  Superforecaster median 68.1 (66.6 to 69.7; 0.102), tied at rank 9. Public median 62.9 (0.138),
  rank 322. Ten entries are at or above the superforecaster median; for 50 of 517 outside rows
  the page's test does not find superforecasters better.
- Dataset questions: superforecasters 63.5 (N = 521); best 67.8; 41 entries above them, 15 with
  the lower end of their interval above the superforecasters' point estimate (our count).
  Always-0.5 scores 50.0, the Prophet baseline 48.0, the public 59.0.
- Market questions: superforecasters 73.5 (N = 57; 70.4 to 77.4). The market price itself
  ("Imputed") 70.4 (69.6 to 71.2; N = 4,348). 105 of 517 outside entries are above the price; 10
  have an interval wholly above its point estimate and 240 wholly below (our count, no
  correction for the number of entries).
- Vendor models with web search, overall: GPT-6 "astra" 67.1; Claude Opus 5.5 at high effort
  66.8 (dataset 62.3, market 71.9; N = 625; superforecasters better at p = 0.08); GPT-5.5 66.6.
- The same model with and without tools, where both rows exist (our reading of the labels;
  different question subsets): GPT-5.5 64.0 against 66.6 with web search; Claude Opus 4.8 61.5
  (small thinking budget) and 62.4 (high) against 66.0 with web search and the largest budget.
- Reasoning effort, preliminary board, dataset questions only: Claude Opus 5.5 low 60.7, medium
  61.1, high 61.6 (N = 1,329), extra-high 62.8, maximum 62.5 (N = 392 each); Claude Sonnet 5.5
  60.3, 60.4, 60.7, 61.3. Low to extra-high is about 0.016 Brier for Opus 5.5 (our conversion).

## Look-ahead and memorisation
Prospective by construction: every question is unresolved when forecasts are due, and nothing is
backfilled. This is the cleanest design available for a commercial model. What it does not
control: the tournament board allows web search, so a forecast can be the market price read off
the web; the human comparison is one round from July 2024 on other questions; and scores from
different dates are not comparable (see Limits).

## What it settles for us
- **Question source for the prospective track.** The question sets are the best candidate found:
  licensed for reuse, published on a fixed fortnightly clock, binary, resolved by rule from named
  public series, with fast resolution (250 dataset forecasts resolve at each horizon, the first
  after 7 days) and with the forecasts of several hundred other systems downloadable for the
  same questions. That last point allows paired comparisons on identical questions without
  submitting anything. Pulling the files needs the owner's say-so (AGENTS.md rule 17).
- **Use the dataset questions as the primary set.** They have no price to copy, they stabilise
  within a week, and they are closest to the brief's macro and asset questions (FRED, DBnomics,
  Yahoo Finance). Market questions measure the edge over a price the forecaster can look up, and
  only a handful of entries beat it.
- **Bars to beat, in order.** Always 0.5; the source-and-type base rate (a time-series model did
  worse than 0.5 here); the public median; the superforecaster median. For market questions the
  bar is the price on the due date.
- **Expected level for our roster.** Claude Opus 5.5 with web search sits about one Brier Index
  point below the superforecaster median on dataset questions and about five below the best
  scaffolds. Without web access it will be lower: the benchmark retired its no-tool board for
  that reason. This collides with AGENTS.md rule 7 (evaluated models get no web access); S3 has
  to supply information as a frozen, time-stamped packet or ask the owner for an exception.
- **Score on paired per-question Brier and log differences.** The Brier Index is a display
  transformation, not proper for single questions and not additive; the difficulty adjustment is
  needed only when forecasters answer different questions, which a paired design avoids.
- **"Parity with superforecasters" is an extrapolation.** It links 2024 human forecasts to 2026
  model forecasts through a fixed-effects model that assumes skill is constant across domains.
  S3 should not claim anything against superforecasters; it can claim positions relative to
  systems that answered the same questions.

## Limits
- Binary questions only. Dataset questions follow a few templates and are threshold questions on
  time series; Merrill, Lee and Karger (2026, triaged in stream 15b) show that single-threshold
  scoring can hide tail errors.
- One human round, 39 superforecasters, three to eight answers per question, working under time
  pressure; Good Judgment Inc. disputes that this is peak human performance (an interested
  party; post of 2026-04-14, read).
- The displayed human score moved while the forecasts did not: 0.081 (October 2025), 0.086
  (March 2026), Brier Index 68.1 (about 0.102) on 2026-11-27. The rescaling constant depends on
  the pool of questions. Levels cannot be compared across dates; ranks on one date can.
- An outside analysis (EA Forum, 2026-08-21, unreviewed, code linked; read) finds that, as of
  2026-08-11, 442 of 527 entries scored significantly below the market price they were shown and
  none beat it after correction for multiple tests; that the price in the prompt was worth about
  16 Brier Index points to the benchmark's own baseline runs; and that the humans were shown the
  price too. We did not re-run it; the price baseline on the page (70.4) is consistent with it.
- Market-question N is small for the humans (57).
- The question distribution changed between August and October 2026, so rounds before and after
  are different tasks.
