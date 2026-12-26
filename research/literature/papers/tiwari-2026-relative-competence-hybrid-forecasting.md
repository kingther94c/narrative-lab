# When Do Language Models Add Value? Relative Competence in Hybrid Event Forecasting

- **Citation:** Aditi Tiwari, Aashrith Bandaru and Heng Ji (2026). Preprint, arXiv 2609.12101
  (cs.AI). Version read: v2 of 13 October 2026. A search snippet describes an earlier version
  with 2,357 questions and five models; v1 was not opened and its numbers are not used here.
- **Link:** https://arxiv.org/abs/2609.12101 (HTML read: https://arxiv.org/html/2609.12101)
- **Stream:** 16a, code second stage (S2)
- **Verified against source:** yes, 2026-12-26. arXiv HTML of v2 converted to plain text and read
  directly: abstract, sections 1 to 9, appendices B (in part), C, D, E.2, E.3, F, L (in part).
  Figures read through their captions only.

## Question
A forecasting system already has a probability from a market, a crowd or a statistical model.
When does adding a language model's probability improve it, and can the weight on the model be
learnt from resolved history by code? The paper separates "replacement advantage" (the LLM is
more accurate than the external source) from "combination value" (pooling the two lowers Brier).

## Data
- 6,269 registered questions: 4,974 development, 1,173 locked, 120 gap, 2 invalid parses.
  Sources: Polymarket, Manifold, INFER, a ForecastBench-derived crowd subset, and 520
  "structured" questions (FRED, ACLED, DBnomics weather, Yahoo Finance) whose external forecast
  is an equal-weight mean of persistence, ETS, ARIMA and a local-level state-space model (plus a
  count model for ACLED).
- Four open models: gpt-oss-20b, gpt-oss-120b (cutoff taken as 1 June 2024), Llama-3.1-8B and
  Llama-3.3-70B (cutoff taken as 31 December 2023). Input: question, forecast date and resolution
  criteria only; no retrieval and no external probability. Temperature zero.

## Method
- **Gate.** At each forecast time, only questions already resolved enter. A global affine pool
  (external probability plus the four LLM probabilities, coefficients summing to one, ridge
  penalty, signed weights allowed) and one per source regime are fitted by least squares; regime
  weights are shrunk towards the global ones; the output is clipped and then passed through an
  isotonic calibrator fitted only on past out-of-sample pooled forecasts, never recomputed with
  later weights.
- **Comparators.** External forecast with chronological Platt (main reference) or isotonic
  calibration; regime-aware logistic stacking; hierarchical logistic stacking; an XGBoost router;
  local prediction pools. All fitted chronologically with the most recent 20% of past data for
  tuning.
- **Elicitation control.** The same models asked again with the external probability shown.
- Paired Brier differences with event-clustered bootstrap (10,000 draws); a locked holdout.

## Outcome variable and horizon
Binary Brier score and Brier skill against the chronologically calibrated external forecast.
Horizon is question-specific.

## Result
- Best LLM alone: 0.0946 Brier, 24.9% worse than the calibrated external forecast (0.0757).
- Gate: 0.0732, gain 0.00254 [0.00136, 0.00371], Brier skill 3.35% [1.80, 4.90]. External-only
  isotonic: 0.0756, so the gain is not a calibration artefact.
- Flexible stackers: logistic 0.07306, hierarchical logistic 0.07308, XGBoost 0.07302, local pools 0.07316; not
  significantly different from the gate.
- Locked holdout (1,173 questions): +0.00227 with an interval that includes zero.
- By source: Manifold +0.0037, crowd subset +0.0031, INFER +0.0048, Polymarket +0.0004 (interval
  spans zero). Net LLM coefficient falls from 0.20 in the lowest-participation quartile to 0.03 in
  the highest.
- Structured questions (520): calibrated classical ensemble 0.1737, hybrid 0.1691 (gain 0.0047).
- Ablations: regime-specific weights add 0.0010 to 0.0011; chronological recalibration of the
  pool adds 0.00066.
- Showing the model the external probability: the model's own Brier improves (0.1017 to 0.0979),
  correlation with the external forecast rises from 0.60 to 0.84, and combination value falls from
  0.00153 to 0.00072 (53% less).

## Look-ahead and memorisation
Every LLM forecast is a retrospective hindcast for a question dated at least 31 days after the
model's assigned cutoff, with no post-date evidence in the input. The authors state this "cannot
prove" that pretraining lacked outcome information and list training-data contamination as a
limitation. All weights and calibrators are fitted on strictly earlier resolved questions, so the
second stage itself has no look-ahead. The paper does not test a second stage fitted on
pre-cutoff (memory-inflated) LLM forecasts.

## What it settles for us
- Supports variant (c) of the S2 idea in its stacking form: an LLM probability pooled with a
  statistical forecast by weights fitted on strictly earlier resolved cases gains a few per cent of
  Brier skill even when the LLM alone is worse. The gain is largest where the external forecast is
  weakest; in S2 the PM already beats a logistic regression (0.75 against 0.59 accuracy on revenue),
  so the PM is the strong source and the logistic regression the weak one, the reverse of this
  setting.
- Contradicts handing the statistical forecast to the model as a prior: in this one study it
  halved the measured combination value. Pooling in code keeps the two sources independent.
- Reusable design: chronological fitting, shrinkage towards a global pool, a text-free calibrated
  reference so that calibration alone is not credited to the model, a locked holdout.

## Limits
- Small open models from 2024, question-only prompts, no documents. Effects are small (0.0025
  Brier) and the locked holdout is underpowered.
- Signed affine weights (21% negative) and clipping make the pool less interpretable than claimed.
- Single-version reading; whether v1 differed materially was not checked.
