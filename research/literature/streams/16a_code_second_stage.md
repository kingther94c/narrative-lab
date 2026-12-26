# Stream 16a: letting code learn from history: second stages fitted on LLM forecasts, LLM-extracted features in fitted models, and look-ahead through extraction (draft)

Sources checked 2026-12-26, for sub-study S2 "replaying history to a commercial-model PM without
look-ahead" (findings so far: `../../../reports/2026-12_s2-replay/README.md`, section 1 and Table
6). The stream serves one design idea: let code do the learning from history, not the model.
Variants: (a) a calibration or stacking map fitted by code on the PM's forecasts for old episodes
and applied to new ones; (b) the PM extracts quote-checked facts from each release and a fitted
statistical model learns from thousands of past episodes; (c) the PM's probability combined with
a statistical model's (stacking, an error model, or a prior handed to the PM). Notes are in
`../papers/`; all 12 rows are in `16a_code_second_stage.csv`: 3 deep notes and 9 triaged rows.
Already covered elsewhere and cited by key, not repeated: stream 15b section 5 (post-processing:
`alur-2025`, `halawi-2024`, Wilson 2026, Murphy 2026), stream 15c section 4 (hybrids, and its gap
on LLM features in a fitted logistic regression), stream 08 (`levy-2026`, `wu-2026`,
`gencay-2026`, `li-2026`), stream 09, stream 12 sections 5 and 6, stream 03 (`ludwig-2025`,
`gao-2025`, chronologically consistent models), stream 02 and 10 (`kim-2024`, withdrawn;
`li-2024`), `koijen-2026`. This draft is not merged into `../matrix.csv`.

## What the stream establishes

**1. A second stage fitted by code on an LLM's own forecasts**

- **Empirical finding. Stacking an LLM with an external forecast, fitted on strictly earlier
  cases, gains a few per cent of Brier skill, even when the LLM alone is worse.** On 4,974
  resolved binary questions, the best of four open models was 24.9% worse than a calibrated
  market, crowd or time-series forecast (0.0946 against 0.0757 Brier); an affine pool with
  per-source weights fitted only on already-resolved questions, shrunk to a global pool and
  recalibrated chronologically reached 0.0732, a gain of 0.00254 [0.00136, 0.00371] or 3.35%
  Brier skill. Logistic, hierarchical and XGBoost stackers did as well (0.0730 to 0.0731). On 520
  questions against a classical time-series ensemble, 0.1737 to 0.1691. A locked holdout of 1,173
  questions gave +0.00227 with an interval including zero (`tiwari-2026`).
- **Empirical finding. The gain depends on how much the other source leaves.** The LLM's net
  weight fell from 0.20 in thin markets and crowds to 0.03 in the most-traded ones; Polymarket
  gained 0.0004, not distinguishable from zero (`tiwari-2026`).
- **Empirical finding. Pools of weaker LLMs fitted by code can match the strongest model.** A
  learned linear pool of two weaker ForecastBench forecasters matched or beat the strongest single
  model in 11 of 16 groups and was within 5% of its Brier in all 16; weights learnt on separate
  training data, split by time not stated in the abstract (Peng et al. 2026, triaged).
- **Empirical finding. Equal-weight averaging with weaker sources can hurt.** Averaging Claude
  Opus 5.5 with three weaker frontier models lowered AUC by 0.039 [0.023, 0.057] against Claude
  alone on 675 trials (`fezzi-2026`).
- **Empirical finding. Recalibration alone is worth little on good models, more where the model
  is biased.** Two-fold cross-fitted Platt scaling, same period, lowered Claude Opus 5.5's Brier
  from 0.101 to 0.091 on trial completion, where every model under-predicted (Claude's mean 0.658
  against a rate of 0.754) (`fezzi-2026`). Chronological isotonic recalibration of the pool added
  0.00066 Brier (`tiwari-2026`). Stream 15b's table puts honestly fitted Platt at about 0.004 to
  0.006 on forecasting questions (`alur-2025`; `halawi-2024` found none).
- **Empirical finding. Feeding an LLM's call into a fitted model did not always capture the
  complementarity.** On credit-rating changes, XGBoost on numbers plus text clusters scored 53.9%
  (three balanced classes), GPT-4o on text 49.6% and on all data 40.2%; adding GPT-4o's estimate
  and probability as XGBoost features gave 53.8%, although one of the two was right on 69.9% of
  cases (Drinkall et al. 2024, triaged; sample ends 2017, memorisation not addressed).
- **Convention.** Forecast combination is fitted on expanding or rolling past windows and scored
  against a calibrated single-source reference, so calibration is not credited to the second
  source (`tiwari-2026` follows this; stream 15b on scoring).

**2. LLM-extracted features in a fitted model**

- **Empirical finding. Text features add to numeric fundamentals in fitted models of earnings.**
  Adding FinBERT embeddings of earnings calls (numbers and dates masked, model pretrained before
  2014) to more than 300 firm characteristics cut out-of-sample MSE by about 6 to 13% for analyst
  expectations and realized earnings at one to three years (Clark-West t large and positive); six
  narrative dimensions rated by Llama 3.1 carried about 25 to 35% of the embeddings' explanatory
  capacity (Matera 2025, triaged). Structured LLaMA-3.1-70B features added 0.019 F1 to FinBERT
  sentiment on stock movement (Zhu et al. 2026, triaged; look-ahead not addressed).
- **Empirical finding. Against a rules extractor, LLM extraction added nothing.** With features
  frozen before fitting, a text-free recalibration control and a single-use holdout, LLM-extracted
  notice features did not lower the 60-minute Brier of a strong numeric model (-0.66% in
  development, -0.09% on the holdout); at 24 hours they gained +1.65% in development but rules
  gained +1.47% and the two were equivalent; the holdout was inconclusive (`lin-2026`).
- **Empirical finding. Extracted numbers are often wrong without a source check.** An extractor's
  megawatt figure matched a figure in the notice for 35% of 3,923 notices (`lin-2026`); 37% to 81%
  of one SEC pipeline's 186,539 quotations matched the filing, depending on the matching policy
  (Gun and Liang 2026, triaged); in 8-K tagging, precision rose from 12% to 96% with a
  second-pass grade of the supporting quote (Dolphin et al. 2026, triaged).
- **Empirical finding (pre-LLM).** A machine-learning analyst combined with human analysts'
  judgement gave the most accurate forecasts (Cao et al. 2021, triaged, abstract only).
- **Open question.** No study found compares, on the same fundamentals task, a model fitted on
  LLM-extracted features with the LLM's own direct probability, or stacks the two. Stream 15c's gap
  stands.

**3. Does extraction by a model that remembers carry look-ahead into the features?**

- **Empirical finding. Values recalled from memory carry later information.** Claude Sonnet 3.5's
  recalled GDP mixes first prints with revisions whatever is asked; with controls, the
  unforecastable shock to t+1 is related to the recalled value for t, and dropping it raises RMSE
  by 21% and 10% (Crane et al. 2025, triaged; suggestive by the authors' own reading).
- **Empirical finding. A frontier model recognises most documents of the past.** Claude Opus 5.5
  returned the exact registry identifier for 69% of trials from design fields alone, and a prompt
  with only identifier and title came within 0.016 AUC of the full record (`fezzi-2026`).
- **Open question.** No study tests look-ahead in features extracted from a document (pre- against
  post-cutoff documents, embeddings against structured fields, quote-checked against free
  extraction). `lin-2026` names the risk and notes that its development folds predate the
  extractor; Matera avoids it by choosing an embedding model older than the sample, not by testing.
- **Hypothesis (our reading).** A quote-checked numeric fact can only be what the document says,
  so memory can enter only through which facts are chosen and how they are classified; judgement
  fields (tone, "strength of guidance") are exposed in the same way as the PM's forecast. This
  matches the extraction-safety distinction in stream 03 but has not been tested.

**4. A second stage trained on memory-inflated forecasts**

- **Open question.** No study fits a calibration map or stacking weights on pre-cutoff LLM
  outputs and measures what happens after the cutoff. `tiwari-2026` fits only on post-cutoff
  hindcasts; `fezzi-2026` cross-fits Platt within the in-sample period and never carries it to the
  post-cutoff set.
- **Empirical finding (indirect).** The same model S2 uses loses about 0.18 AUC from in-sample to
  post-cutoff trials (0.899 to 0.722 [0.636, 0.804]); the author's window tests point away from
  recall as the cause of differences between models, but the drop itself has two readings (lost
  memory or harder trials) (`fezzi-2026`). Stream 08: Opus 5.5 remembers pre-cutoff revenue
  outcomes (S2 report).
- **Hypothesis (by construction).** A second stage fitted where the PM looks more discriminating
  than it is will over-weight the PM in a stack and, for a Platt map, fit a steeper slope; applied
  to clean episodes, both push probabilities too far from one half. S2's clean-episode problem
  is the opposite (probabilities too near one half), so a map fitted on contaminated episodes
  could look right by accident. Neither direction has been measured.

**5. October to December 2026**

`tiwari-2026` v2 (13 October), `fezzi-2026` (21 October), `lin-2026` (3 November), Engelberg et
al. 2026 (3 December, abstract: a survey of entity neutering and chronologically consistent
models, nothing on extracted features or second stages), Gun and Liang 2026 (6 December, quote
verification). Peng et al. 2026 is 27 September.

## Gaps

"Searched" means a targeted web search on 2026-12-26 looked for a counter-example and did not
find one.

- No head-to-head of a fitted model on LLM-extracted features against the LLM's direct
  probability, on fundamentals or any forecasting task, scored by Brier. Searched three ways
  (extraction versus end-to-end; LLM features in logistic regression; guidance extraction for
  revenue). Nearest: Drinkall et al. (accuracy, credit ratings), `lin-2026` (against rules, not
  against the LLM's forecast).
- No second stage fitted on pre-cutoff LLM forecasts and evaluated post-cutoff. Searched twice.
- No test of look-ahead in document-grounded extracted features (pre- versus post-cutoff
  documents; quote-checked versus free extraction). Searched twice. Quote-verification papers
  measure extraction accuracy only.
- No stacking result where the LLM is the stronger source and the statistical model the weaker
  one, which is S2's situation. Not searched separately.
- No study of a statistical forecast handed to the model as a prior, beyond `tiwari-2026`'s
  elicitation control on small open models.

## Limits of this pass

- About 33 search or fetch calls. arXiv HTML pages of the three deep notes and two triaged papers
  (Matera, Drinkall) were saved, converted to plain text by a local script and read in the
  sections each row names; the FEDS paper was read from its PDF through macOS PDFKit text
  extraction. Abstract pages only for Peng, Zhu, Gun and Liang, Dolphin, Engelberg et al.
- Not opened: the NBER page for Cao et al. (HTTP 403; the RePEc abstract page was used instead)
  and its 2024 journal version; the ECB survey combination paper (Ren and Wang 2025, arXiv
  2506.23154, abstract only, judged peripheral and not added).
- `tiwari-2026`: a search snippet describes another version (2,357 questions, five models); only
  v2 was read.
- `fezzi-2026` and `lin-2026` are single-version preprints; `fezzi-2026` has a single author.
- Leads not added as rows: Ren and Wang 2025 (LLM adjusting expert-combination weights, ECB
  survey); Crisostomo and Mykhalyuk 2026 (arXiv 2603.19944, LLM stock picks, abstract only, no
  second stage); SAE-FiRE (arXiv 2505.14420, sparse-autoencoder features for earnings surprise,
  not opened); Kong et al. 2026 (arXiv 2602.14233, bias checklist, abstract only).

## For the S2 design

1. **Second stage fitted by code (variant a).** Yes, but the gains in the literature are small: a
  stack of an LLM with a calibrated statistical forecast gained 3.35% Brier skill when fitted on
  strictly earlier cases (`tiwari-2026`); honest Platt 0.004 to 0.006 (`alur-2025`), 0.010 where
  the model was biased (`fezzi-2026`, same period). A monotone map cannot add discrimination.
  Empirical finding. Worth trying in S2 only on clean episodes or as a cheap fix for the
  too-near-one-half problem; it will not raise the 0.75 accuracy.
2. **LLM-extracted features in a fitted model (variant b).** Text features add to numbers in fitted
  earnings models (Matera, 6 to 13% MSE), but against a rules extractor LLM extraction added
  nothing (`lin-2026`), and no study compares the fitted model with the LLM's own forecast.
  Empirical finding plus open question. S2 should run it with two controls copied from
  `lin-2026`: a rules or XBRL extractor and a text-free recalibration arm; the target to beat is the
  PM's own probability, not the logistic regression.
3. **Look-ahead through extraction.** Untested for document-grounded extraction; recalled values
  do carry later information (Crane et al.), and the PM recognises old documents (`fezzi-2026`).
  Open question; hypothesis that quote-checked numeric facts are safe and judgement fields are
  not. S2 can test it directly: fit the variant-(b) model on pre-cutoff episodes with facts only
  versus facts plus judgement fields, and compare their drop on clean episodes.
4. **Second stage trained on memory-inflated outputs.** No study. By construction it over-weights
  the PM and over-steepens a calibration map; `fezzi-2026` shows a 0.18 AUC in-sample to
  post-cutoff drop for Opus 5.5. Hypothesis. S2 should fit any map on the PM's forecasts either
  on clean episodes only, or on old episodes of the three earnings-side labels where S2 found
  little leak, and report the map fitted on contaminated revenue episodes as a contrast arm.
5. **October to December 2026.** Three relevant preprints (`tiwari-2026`, `fezzi-2026`,
  `lin-2026`) and two peripheral (Engelberg et al., Gun and Liang). The one change to S2's plan:
  combine the PM with a statistical forecast in code rather than handing the forecast to the PM
  as a prior; in one study the latter halved the combination value (`tiwari-2026`, small open
  models).
