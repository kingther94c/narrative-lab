# Stream 16b: vintage replay, an older model generation as the replay ground (draft)

Sources checked 2026-12-26, for sub-study S2 (report `../../../reports/2026-12_s2-replay/`,
section 1, EXP-0139 and EXP-0140). Notes are in `../papers/`; all 11 rows are in
`16b_vintage_replay.csv`: 2 deep notes and 9 triaged rows. A third paper read in depth here,
Zhang and Stadie (2026), already has a note written the same day by stream 16c
(`zhang-2026-temporal-leakage-adjusted-scores`); it is cited by that key and has no row here.
Already covered and not repeated: stream 08 (`jia-2026` on measured cutoffs, `wu-2026`,
`benhenda-2026`), stream 03 (`lopez-lira-2025`, `gao-2025`, the triaged point-in-time model
rows), stream 12 section 6 (Sclar et al.; `halawi-2024`), stream 15b sections 2 and 6
(`chen-2023`, Li et al. 2026 on simulated ignorance, drift under one API name), stream 15c
section 2. `angelopoulos-2023` (stream 07) is cited by key. This draft is not merged into
`../matrix.csv`.

The question the stream has to settle: can S2 develop prompts, inputs, scaffolds and learning
loops on the post-cutoff window of the previous model generation, where clean episodes are many,
and confirm only the winners on the frontier model's few clean episodes; and what would have to
hold for that to be valid?

## What the stream establishes

**1. Vintage ladders and point-in-time model families**

- **Verified fact.** Ladders of model vintages, each scored only after its own cutoff, exist
  only for purpose-built small open models: ChronoGPT (27 annual vintages 1999 to 2025, about
  8B parameters; each year scored by the vintage whose cutoff is the previous year-end,
  `he-2026`), PIT models up to 4B with monthly checkpoints 2013 to 2024 (Kelly et al. 2026),
  DatedGPT (stream 03). The December 2026 survey lists no ladder built from commercial model
  generations and does not discuss an older generation as a surrogate for a newer one (Wu and
  Yang 2026).
- **Verified fact.** The one paper that uses a vendor's earlier vintage as a clean reference
  does so to measure leakage, not to transfer an intervention: a model clean on a window is a
  control for a contaminated model on that window, and inflation is a difference in differences
  of pre-to-post changes. The authors note that model families "ship vintages with different
  cutoffs", so clean controls are standard artefacts; Claude Opus 4.7 (January 2026 cutoff, per
  the paper) is one of their near-clean controls (`zhang-2026-temporal-leakage-adjusted-scores`,
  section 5.2).
- **Empirical finding (skill lost).** The leak-free 8B reasoning vintage reached a long-short
  Sharpe of 2.05 on news to next-day returns, against 3.70 and 3.09 for unrestricted models of
  the same size (55% to 66%; 68% to 76% on 2014 to 2025). The authors call it a "conservative
  lower bound" and cannot split the gap into capability and leakage; their look-ahead share is
  13.4% with a 95% interval of -25.5% to 52.2% (`he-2026`, Tables 5, 7, 8).
- **Empirical finding (capability matters more than hindsight).** In the same paper, reasoning
  on against off moved the Sharpe from 0.70 to 2.05; one year of hindsight (vintage t against
  t-1) moved it by -0.09 [-0.63, 0.44] (`he-2026`). Across annual checkpoints of three PIT
  families, newer checkpoints showed no detectable gain on a fixed window, and a domain adapter
  kept the sign of its gain across families (Lee et al. 2026, abstract).
- **Convention (accepted as leak-free).** Point-in-time families are treated as leak-free by
  construction, with "no detectable" look-ahead as the claim; the screens are LLM judges and
  dated-term lists, and OCR can mis-date text (`he-2026`). Fine-tuning alone cannot make a
  non-PIT model PIT, and the cutoff must hold through instruction tuning (Wu and Yang 2026).

**2. Do intervention effects transfer between models?**

- **Empirical finding (small effects do not rank consistently).** Shapley effects of 100 prompt
  adjectives correlate 0.440 between two models of one developer (o3, gpt-4o-mini), 0.182
  (p = 0.069) between llama-3-8b and llama-3-70b, and -0.036 to 0.123 across developers; the
  same model's profile correlates 0.002 and 0.019 across two benchmarks (Malmqvist 2026). This
  agrees with Sclar et al. in stream 12.
- **Empirical finding (gains shrink or reverse with the next version).** Across three version
  pairs, one of five prompt techniques' gains over zero-shot moved the same way in all three
  families; few-shot's gain on GPT fell from about +10 to about +3 functions of 195; three
  technique-family cells changed sign (`rudyk-2026`, Tables VI and VII, our reading). A
  constrained prompt that beat chain of thought on gpt-4o by 4 points lost to it on gpt-5 by 2.4
  (Khan 2025, one task, no intervals).
- **Empirical finding (scaffold effects can grow with capability).** Scaffold choice moved GAIA
  accuracy by up to 28 points within one model; the scaffold effect differed significantly by
  model in every slice, and the most capable Anthropic model gained most from structured
  scaffolds; family, not capability tier, conditioned the multi-agent advantage (Starace 2026,
  abstract, pre-registered, single author).
- **Empirical finding (a cheap proxy can rank interventions).** For pretraining-data choices,
  ranking at 150M parameters predicted the 1B ranking in about 80% of pairwise comparisons, and
  no scaling-law method beat that (Magnusson et al. 2025). Interventions there are training
  corpora, not prompts; the benchmark matters for how predictable the ranking is.
- **Empirical finding (this repo).** EXP-0140: the sign of all three contrasts of a playbook
  learnt by Opus 4.8 agreed between Opus 4.8's held-out episodes and Opus 5.5's clean episodes.
  Three signs of one intervention is the whole published evidence on vintage transfer for a
  fundamentals task.
- **Open question.** No study reports a rank correlation of intervention effects between two
  generations of one commercial family on a forecasting task, nor how often a gain on the older
  generation vanishes on the newer.

**3. Statistical frameworks for a surrogate's large sample with the target's small one**

- **Verified fact (prediction-powered inference).** Valid whatever the quality of the
  predictor, if the labelled and unlabelled samples come from one distribution and the predictor
  is fixed independently of both; a covariate-shift version needs a known density ratio
  (`angelopoulos-2023`). Cross-task recalibration adds power beyond power-tuned PPI only if the
  proxy-to-truth relation is nonlinear (Emmenegger, Stahler and Podimata 2026, abstract; not a
  row).
- **Verified fact (surrogate index).** The effect on a primary outcome can be identified from a
  sample with treatment and surrogates plus another with surrogates and the primary outcome,
  under surrogacy (primary outcome independent of treatment given the surrogates) and
  comparability (the same outcome-surrogate relation in both samples). Surrogates add precision
  even where the primary outcome is observed (Athey et al. 2024).
- **Verified fact (difference in differences across vintages).** The leakage estimator of
  `zhang-2026-temporal-leakage-adjusted-scores` needs "transportable recency": honest
  performance changes by the same amount for target and control across the window. The control
  need not match the target's level. The authors state the assumption cannot be fully tested
  because the target's pre-cutoff cell is contaminated by construction; a too-weak control
  overstated leakage (+0.055 with GPT-3.5-Turbo as control).
- **Our reading.** In S2 the frontier model's clean outcome is unobservable on February to June
  2026, the window where the older model is clean. PPI's same-distribution condition therefore
  holds only on the window where both models are clean (July 2026 onward), and there it only
  narrows intervals on the frontier model's own episodes. Any use of the older model's February
  to June episodes to estimate the frontier model's effect is a surrogate-index argument whose
  comparability assumption is untestable on that window. No framework read turns the older
  model's sample into valid inference about the frontier model without an untestable transport
  assumption.

**4. Failure modes**

- **Empirical finding (cutoffs are labels).** Effective cutoffs differ from reported ones,
  because new crawls carry old data and deduplication misses near-duplicates (Cheng et al.
  2024); measured cutoffs run months early for most models (`jia-2026`, stream 08).
- **Empirical finding (recency mimics leakage).** Four of five flagship models showed pre/post
  gaps of +0.044 to +0.061 on questions that all resolved after their cutoffs; the gaps
  collapsed in a matched window (`zhang-2026-temporal-leakage-adjusted-scores`). Comparing the
  older model before and after its own cutoff confounds leakage with recency.
- **Verified fact (vendor documentation, opened 2026-12-26).** Claude Opus 4.8: released 28 May
  2026, reliable knowledge and training data cutoff January 2026, retirement not
  sooner than 28 May 2027. Claude Opus 5.5: released 22 September 2026, cutoff June 2026,
  retirement not sooner than 22 September 2027. Claude Opus 5.6 and Sonnet 5.6 are
  the latest models, with an October 2026 cutoff and retirement not sooner than 21 December 2027.
  (Checked a second time on 2026-12-26 by the S2 session: the deprecations page marks Opus 4.8,
  5, 5.5 and 5.6 "Active"; an earlier wording of this line called 4.8 and 5.5 "legacy", which the
  page does not say.) Opus 4, Sonnet 4, Opus 4.1 and Sonnet 4.5 were retired 12
  to 14 months after release (our arithmetic from the dated model IDs and the deprecation
  table). The vendor states every model ID is a pinned snapshot, and that `temperature`,
  `top_p` and `top_k` are removed in API version 2026-10-21 (models overview; model
  deprecations page).
- **Hypothesis.** Opus 4.8 was released four months after its stated cutoff; post-training data
  from February to May 2026 could carry facts past the cutoff. EXP-0139 found no recall of
  releases filed from February 2026, which bounds this for the probed items only. `he-2026`
  screens instruction data for exactly this channel and reports none detectable in its models.
- **Verified fact (from stream 15b).** Silent infrastructure faults under unchanged names have
  occurred at this vendor; detection needs a fixed probe set sampled on a schedule.

**5. Dated October to December 2026**

`he-2026` v3 (17 December), `zhang-2026-temporal-leakage-adjusted-scores` v2 in TMLR (10
November), Wu and Yang's survey (8 December), Kelly et al. v3 (12 October), Lee et al. PALM v2
(19 October), Engelberg et al., "Lookahead Bias in Large Language Models: Measurement and
Mitigation" (arXiv 2612.05165, 3 December; a review of entity neutering and chronologically
consistent models, abstract only, no numbers; not a row), and the release of an Opus generation
with an October 2026 cutoff. None tests whether an intervention found on one generation holds on
the next.

## Gaps

"Searched" means a targeted web search on 2026-12-26 tried to find a counter-example and did not.

- No study measures transfer of prompt, input, retrieval or memory effects between generations
  of one commercial family on a forecasting or financial task. Searched three ways (prompt
  transfer across generations; surrogate or proxy models for scaffold ranking; vintage replay in
  the look-ahead literature).
- No study uses an older commercial generation's post-cutoff window as a development set for a
  newer one. Searched twice; the nearest is the leakage control in
  `zhang-2026-temporal-leakage-adjusted-scores`.
- No statistical treatment of a surrogate model whose clean window precedes the target's.
  Searched once; PPI and surrogate-index papers assume the samples share a distribution or a
  transportable relation.
- No rank-correlation evidence for intervention effects at the effect sizes S2 expects (a few
  points of accuracy or 0.01 Brier).

## Limits of this pass

- About 40 search and fetch calls. arXiv HTML read through a machine extraction; no number was
  checked against a PDF. `he-2026`: first 100,000 of 118,732 characters (appendices not read).
  `zhang-2026`: first 100,000 of 308,873 characters (section 7.3 onward not read here; stream
  16c read more).
- Triaged rows rest on abstracts, except Malmqvist (sections named in the row) and Wu and Yang
  (sections 3, 5, 6).
- Not opened: NBER WP 26463 (403; the arXiv version was read instead); NBER WP 35247 (the arXiv
  version was read instead); the GEPA paper's cross-model transfer result (arXiv 2507.19457),
  PromptBridge (arXiv 2512.01420), a chess prompt-optimisation benchmark reporting 31 of 49
  positive cross-model pairs (arXiv 2610.00416), and arXiv 2608.00437 were seen only in search
  summaries; nothing is claimed from them.
- Seen at abstract level, no claim taken beyond the abstract and not added as rows: Pandey, Ye
  and Li (arXiv 2603.28038; optimised prompts rely on model-specific heuristics, no numbers);
  Pęzik et al., LLMLagBench (arXiv 2511.12116; no numbers in the abstract); Emmenegger et al.
  (NeurIPS 2026 page; multi-task PPI); Engelberg et al. (arXiv 2612.05165).
- Vendor documentation is not a paper and has no row; its facts are dated to the day read.

## For the S2 design

1. **Vintage ladders: who, how much skill lost, accepted as leak-free?** Only purpose-built small
   point-in-time families (`he-2026`; Kelly et al.; Lee et al.), accepted as leak-free by
   construction with "no detectable" as the claim. Leak-free vintages kept 55% to 76% of the
   Sharpe of same-size unrestricted models, and the scoring model's capability moved the signal
   more than a year of hindsight. Commercial vintages appear only as leakage controls
   (`zhang-2026-temporal-leakage-adjusted-scores`). *Empirical finding / convention.* Changes S2:
   the vintage ground is novel; report it as a lower bound and expect level differences.
2. **Do intervention effects transfer?** Directionally within a family for large effects, often
   not for small ones: rank correlations of 0.18 to 0.44 within a lineage and about zero across
   (Malmqvist 2026); gains shrink or reverse with the next version (`rudyk-2026`; Khan 2025);
   scaffold effects can grow with capability (Starace 2026); a proxy ranks training-data choices
   right 80% of the time (Magnusson et al. 2025). EXP-0140's three agreeing signs are the only
   evidence on S2's task. *Empirical finding; open question at S2's effect sizes.* Changes S2:
   use Opus 4.8 to screen out and to narrow to a few candidates with large effects, never to
   pick among close ones; confirm each on Opus 5.5 with a pre-registered contrast; expect
   reasoning-shaping prompts to transfer worse than added information (hypothesis).
3. **Statistical framework?** PPI (`angelopoulos-2023`) needs one distribution for both samples;
   the surrogate index (Athey et al. 2024) needs surrogacy and comparability; the vintage
   difference in differences needs transportable recency. In S2 each would have to hold across
   the January to June 2026 window where the frontier model cannot be observed clean.
   *Verified fact plus our reading.* Changes S2: confirmatory inference uses only the frontier
   model's clean episodes; the older model's results on the same episodes may serve as a
   control variate there (both models clean from July 2026), which is valid. Measure
   surrogate-target agreement of effects on that overlap and report it as the calibration of the
   vintage ground.
4. **Failure modes.** Cutoffs are labels and often early (Cheng et al. 2024; `jia-2026`);
   recency mimics leakage (`zhang-2026-temporal-leakage-adjusted-scores`); post-training after
   the cutoff is an unmeasured channel (hypothesis; EXP-0139 bounds it for probed items);
   Opus 4.8 is no longer among the latest models, with retirement not before 28 May 2027 and earlier Opus models were retired
   12 to 14 months after release; sampling parameters can no longer be pinned. *Verified fact /
   empirical finding / hypothesis.* Changes S2: finish vintage-ground work before mid-2027,
   archive every Opus 4.8 response, keep a buffer after each cutoff, run a fixed drift probe.
5. **October to December 2026.** `he-2026` v3, `zhang-2026-temporal-leakage-adjusted-scores` in
   TMLR, Wu and Yang's survey, Kelly et al. v3, PALM v2, Engelberg et al.; and an Opus vintage
   with an October 2026 cutoff, which makes Opus 5.5 a second rung: its clean window (July 2026
   onward) can serve as the replay ground for Opus 5.6 in the same way. Nothing published tests
   transfer between commercial vintages. *Verified fact.* Changes S2: the ladder can be tested
   on two links (4.8 to 5.5, 5.5 to 5.6) instead of one.
