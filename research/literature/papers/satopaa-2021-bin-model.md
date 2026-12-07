# Bias, Information, Noise: The BIN Model of Forecasting

- **Citation:** Ville A. Satopää, Marat Salikhov, Philip E. Tetlock and Barbara Mellers (2021).
  Management Science 67(12), 7599-7618. Version read: the published article, from the copy on
  the Wharton faculty site.
- **Link:** https://doi.org/10.1287/mnsc.2020.3882 (PDF read:
  https://faculty.wharton.upenn.edu/wp-content/uploads/2022/03/mnsc.2020.3882.pdf)
- **Stream:** 15b, forecasting evaluation (S3)
- **Verified against source:** yes, 2026-11-27. PDF text extracted with macOS PDFKit: abstract,
  sections 1 to 5, Tables 1 to 3, Appendices A and B. Figures by caption only; equations were
  partly garbled by the extraction and are restated here from the surrounding prose. Appendix C
  (the worked Shapley example) and the online supplement were not read.

## Question
When an intervention makes probability forecasts more accurate, does it work by removing
systematic error (bias), by removing random error (noise), or by extracting more of the
information that bears on the outcome? The paper builds a model that separates the three and
applies it to the Good Judgment Project's experiments on training, teaming and tracking.

## Data
- Good Judgment Project forecasts, IARPA tournament, 2011 to 2015. Binary questions open for at
  most 180 days, re-oriented so that "yes" means a change from the status quo.
- Six two-group comparisons, each on the same questions for both groups: 87 to 191 questions per
  comparison, median 52 to 116 forecasters per group per question (Table 3).
- Main analysis: each forecaster's standing forecast 30 days before resolution. Repeated for
  every day from 1 to 60 days before resolution.
- Forecasts of exactly 0 or 1 were moved to 0.0001 and 0.9999.

## Method
- **Model.** The outcome is Y = 1(Z\* > 0) with Z\* normal, variance 1, and mean set by the base
  rate. A forecaster's reading of the evidence is a normal variable Z with
  - bias μ = E[Z] − E[Z\*],
  - information γ = Cov(Z, Z\*), between 0 and 1,
  - noise δ = Var(Z) − Cov(Z, Z\*), variation that does not covary with the outcome.

  The forecaster reports Φ(Z / √(1 − γ)), that is, behaves as if unaware of the bias and the
  noise. This assumption is what identifies the three components.
- **Where calibration sits.** Over- and under-confidence (a calibration curve with the wrong
  slope) is produced in the model by noise, following Erev et al. (1994): mean-zero noise on the
  latent scale makes forecasts too extreme. "Bias" is reserved for a shift in level.
- **Assumptions.** Normal latent variables; forecasters within a group exchangeable; forecasts
  and outcomes independent and identically distributed across questions. The authors report a
  mean correlation of 0.12 between forecasts of different questions and say the estimates
  survive mild dependence and t-distributed latents in simulation.
- **Estimation.** Bayesian, flat priors, Hamiltonian Monte Carlo in Stan, two groups fitted
  jointly so that differences have posterior probabilities. An R package, BINtools, is named.
- **Attribution.** The expected Brier score has a closed form in (μ, δ, γ, base rate) (Appendix
  B). The gain of a treatment over its control is split among the three components by Shapley
  values, the average over the six orders in which the parameters can be changed, because the
  components interact.
- **Recovery check.** With 75 forecasters per group the intervals close in on the true values as
  questions go from 10 to 200; with 100 questions the root mean squared error of the estimates
  is "always below 0.14, and in most cases, well below 0.05".

## Outcome variable and horizon
Brier score on the 0 to 1 scale, (forecast − outcome)², 30 days before resolution; components
on the probit scale.

## Result
Empirical findings (Tables 1 and 2), posterior means.

| Comparison (control → treatment) | Brier | Bias | Information | Noise | Share of gain from noise |
|---|---|---|---|---|---|
| Training, individuals | 0.21 → 0.19 | 0.8% | 0.0% | 6.2% | 89% |
| Training, teams | 0.18 → 0.16 | 0.9% | 1.3% | 10.0% | 82% |
| Teaming, untrained | 0.22 → 0.18 | 3.7% | 2.0% | 8.3% | 59% |
| Teaming, trained | 0.19 → 0.14 | 6.0% | 3.8% | 8.1% | 45% |
| Trained teams → superforecasters | 0.14 → 0.08 | 10.0% | 6.4% | 16.9% | 51% |
| Untrained individuals → superforecasters | 0.19 → 0.08 | 15.0% | 8.1% | 23.5% | 50% |

The middle three columns are the paper's "percentage of control group Brier score". The last
column is our arithmetic: the noise column over the sum of the three.

- **Noise falls under every intervention** (posterior probability 1.00 in all six comparisons).
  Information rises under all but training of individuals (0.52 there, 0.97 to 1.00 elsewhere).
  Bias falls clearly only under teaming (0.99, 1.00).
- **Levels.** Noise δ: 0.91 to 1.07 for untrained individuals, 0.28 for superforecasters.
  Information γ: 0.21 to 0.34 for untrained forecasters, 0.60 for superforecasters. Bias μ: 0.36
  to 0.51 for regular forecasters, who overstate the chance of change, and −0.09 for
  superforecasters. The estimated base rate of change is Φ(−0.88) = 0.189.
- **Ceiling.** Removing all noise would cut the control group's Brier score by about 50% (48.7 to
  55.9%), removing all bias by about 25% (16.5 to 34.5%), full information by the remaining 25%
  (15.3 to 26.7%). The authors: "reducing noise is roughly twice as effective as reducing bias
  or increasing information".
- **By horizon (Figure 4, read from the text).** Noise reduction is the largest part at every
  horizon and is larger 30 to 60 days out than 1 to 30. Information matters more close to
  resolution for teams. Superforecasters become more biased than regular teams about 10 days
  out; the authors suspect forecasts of exactly 0 made to win the tournament.
- **Our arithmetic.** A constant forecast at the base rate of 0.189 scores 0.153. Untrained
  individuals (0.19 to 0.22) were worse than that 30 days out; superforecasters (0.08) were far
  better.
- **Authors' reading (hypothesis).** Superforecasters "owe their success more to superior skills
  at tamping down measurement error, than to unusually incisive readings of the news".

## Look-ahead and memorisation
Not applicable: human forecasts made before the outcomes existed.

## What it settles for us
- **The decomposition S3 should report is bias, noise and information, not calibration and
  resolution alone.** Calibration is a mixture: a level shift (bias) and a slope error that this
  model attributes to noise. S3's draft split into noise, miscalibration and lost information
  (design §7.3) maps onto it and should state the mapping.
- **A prior for RQ3: expect an inference-time method that helps to help mostly by cutting
  noise.** In people, a short training module (about 45 minutes, per `mellers-2014`) worked
  almost entirely through noise (82 to 89%), and half of the superforecaster advantage was noise. The cheapest noise remover for a
  model is an average of k samples. So every method of RQ3 has to be compared with a plain
  k-sample average at the same cost before it is credited with anything else (hypothesis for
  models; the finding is about people).
- **With a model, noise can be measured directly.** People cannot be re-run; a model can. The
  variance of repeated samples on one item is within-item noise with no model needed. BIN-style
  estimation is needed only for the rest: variation across items that does not track the truth.
  In the synthetic phases, where the posterior is known, "information" is the covariance of the
  model's log-odds or probit with the true one, read off directly (our reading).
- **Precedent for fitting BIN to model output.** Turtel et al. (2026, triaged in stream 15b)
  fitted it to 4,825 forecasts, treating five sampled responses per question as exchangeable
  forecasters. No use on prompting or other inference-time methods was found.
- **Sample size.** The paper's own comparisons used 87 to 191 questions with a median of 52 to
  116 forecasters per group. A BIN fit on the prospective track's first season (172 episodes, a
  handful of samples each) would be at the lower edge of what the recovery check covers.

## Limits
- The identifying assumption (forecasters do not know their own noise or bias) is a modelling
  choice. If a forecaster shrinks towards the base rate to offset noise, the model reads it as
  less information.
- The noise term absorbs anything the normal latent model does not fit; the authors say so.
- One tournament, one class of events (change from the status quo), human forecasters.
- Independence across questions is assumed; S3's items that share a latent world violate it and
  need the cluster structure the draft already plans.
