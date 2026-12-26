# Large Language Models for Forecasting of Electricity Price Spikes

- **Citation:** Liang Lin, Jianguo Zhu, Gang Lei, Allen Wang and Xin Lu (2026). Preprint, arXiv
  2611.04354 (eess.SY). Version read: v1 of 3 November 2026.
- **Link:** https://arxiv.org/abs/2611.04354 (HTML read: https://arxiv.org/html/2611.04354)
- **Stream:** 16a, code second stage (S2)
- **Verified against source:** yes, 2026-12-26. arXiv HTML of v1 converted to plain text and read
  directly: abstract, sections 1, 2, 4 to 8, 10 (in part), appendix A (in part). Tables 4 to 10
  read; figures through captions.

## Question
Do features that a language model extracts from market notices improve probability forecasts of
electricity price-spike onset beyond a strong numeric model, against a rule-based extractor, on a
test period fixed before it was examined?

## Data
Australia's National Electricity Market, five regions. Market notices (reserve shortfalls,
outages, constraints, interventions) and numeric market data including the operator's own
short-horizon price forecasts. Development: rolling-origin back-test, nine folds, July 2022 to
July 2024, 365,622 scored origins at 60 minutes. Holdout: 15 August to 17 October 2026, 30,720
origin-region pairs per horizon, 5 onsets on 3 days.

## Method
- Feature sets: A numeric (with the operator's forecasts); A0 a text-free increment on A; B
  rule-based notice features; L1 the same kinds of features extracted by an LLM; L2 L1 plus a
  16-component notice embedding.
- Extractor: a community text-only build of Qwen3.5-9B at a fixed revision, fixed prompt, greedy
  decoding, eight fields per notice, run once per notice after it is deemed visible. Features
  frozen and hashed before any model was fitted.
- Learner: LightGBM; text enters as an increment fitted with A's out-of-fold logit as an offset,
  so A0 absorbs any recalibration and only the text's extra contribution is credited to L1.
- Protocol frozen and hashed locally (not publicly registered), 44 dated amendments, holdout
  opened once; three hypotheses with a graphical Holm procedure; day- and three-day-block
  bootstrap.

## Outcome variable and horizon
Spike onset within 60 minutes and within 24 hours. Brier score, relative Brier skill, Murphy
decomposition, AUC, PR-AUC.

## Result
- Development, 60 minutes: L1 against A -0.66% [-1.04, -0.24]; L1 against B -0.14% (equivalent).
- Development, 24 hours: L1 against A0 +1.65% [0.54, 2.74]; B against A0 +1.47% [0.32, 2.56]; L1
  against B +0.18% [-0.69, 1.08], equivalent. The signal is not specific to LLM extraction.
- Holdout: H1 (L1 against A, 60 minutes) -0.09%, not established; H3 (L1 against A0, 24 hours)
  +0.37% [-9.74, 1.39], inconclusive. Base rate 1.56% on the holdout against 14.0% in development.
- Extraction quality: the LLM agreed with the rules on reserve level for 99.5% of reserve notices,
  but where both produced a megawatt figure (3,923 notices) the LLM's value matched a figure stated
  in the notice in only 35%. Extracted fields were not validated against human labels.

## Look-ahead and memorisation
Point-in-time handling of the text is careful: only notices visible at the origin, with a
measured publication delay. The authors note that "an LLM may carry knowledge of the evaluation
period" and that the holdout postdates the extractor's release while the development folds do
not. Memorisation by the extractor was not tested; numeric archives hold revised values.

## What it settles for us
- The cleanest published design for variant (b): LLM extracts once, features are frozen, a fitted
  model learns on hundreds of thousands of cases, and the comparison includes a rule-based
  extractor and a text-free recalibration control. S2 should copy all three controls.
- The result is a null: LLM-extracted features added nothing a rules extractor did not, and
  nothing at the short horizon. For S2, the analogue of "rules" is XBRL or regex-parsed figures
  from the release; LLM extraction has to beat that, not only a model without text.
- Extracted numbers are unreliable without a check against the source (35% matched). S2's
  quote-checked extraction is needed, not optional.
- Says nothing about the LLM's direct forecast; no stacking with an LLM probability.

## Limits
Different domain (power markets, minutes to a day). Retrospective holdout with very few events;
protocol frozen locally, not publicly time-stamped; many amendments after development results.
