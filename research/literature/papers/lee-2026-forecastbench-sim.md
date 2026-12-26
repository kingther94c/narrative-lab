# ForecastBench-Sim: Forecasting Simulated Worlds

- **Citation:** Jaeho Lee, Nick Merrill, Fabio D. Rocha and Ezra Karger (2026). arXiv 2611.35160
  v1, 25 November 2026 (70 pages). Version read: v1, arXiv HTML.
- **Link:** https://arxiv.org/abs/2611.35160 (code and data on Zenodo, linked from the page, not
  opened)
- **Stream:** 16c, replay methods update (S2)
- **Verified against source:** yes, 2026-12-26, in part: the abstract page and the first
  100,000 of about 236,000 characters of the HTML through a machine extraction (design, main
  results, external-validity analysis, limitations). Appendix A.5 (model roster) and D.3 (the
  Micropolis knowledge test) were not read.

## Question
Can forecasting skill be measured on simulated worlds, with questions that resolve at once and
cannot be memorised, and does that score track real forecasting benchmarks?

## Data
Three simulators: Micropolis (city), FreeCiv (strategy game), Starsim (epidemic). Ground truth by
replaying each snapshot about 1,000 times with different seeds: event shares, outcome
distributions, conditional shares, intervention effects. Models read a text world report (about
4,900 tokens for FreeCiv), not the simulator state. 24 models through OpenRouter at the lowest
reasoning setting offered.

## Method
Brier and log scores against the replay distribution; correlation of model scores with the Epoch
Capabilities Index (ECI) and with three real benchmarks, raw and partial on ECI.

## Outcome variable and horizon
Simulated outcomes at stated horizons (for example 150 FreeCiv turns, weeks of an epidemic);
scored immediately.

## Result
- **Empirical finding.** Scores track general capability: Spearman 0.86 [0.69, 0.93] with ECI
  over 24 models.
- **Empirical finding.** Against real benchmarks: Metaculus FutureEval 0.90, Prophet Arena 0.86,
  ForecastBench 0.37; partial on ECI 0.59, 0.67 and -0.25, every 95% interval including zero.
  Starsim against ForecastBench on 17 shared models 0.45 [-0.14, 0.88].
- **Empirical finding.** One shared bias between simulation and reality: upper quantiles too low
  in FreeCiv (55.8% exceedance of the 75th percentile at 150 turns, nominal 25%) and in
  historical US measles forecasts (82.3% at 20 weeks; all 28 models above 25%).
- **Verified fact.** The authors state that whether improvements learnt in simulation transfer
  to real forecasting is untested.

## Look-ahead and memorisation
Fresh worlds and unreleased answers avoid reliance on cutoffs; the authors note the open-source
simulators are likely in training data and propose fresh configurations and withheld rules.

## What it settles for us
- **Empirical finding, against using a simulated world as S2's learning ground.** Across models,
  simulated-world skill is mostly general capability; what is left over correlates with real
  forecasting skill with intervals that include zero, and negatively for one benchmark. Nothing
  shows that a lesson learnt in a simulation helps on real cases.
- **Reusable as an outcome-free check.** The replay-distribution ground truth is the same idea
  as S3's known posterior; for S2 a generated-company world could test whether a lesson moves
  forecasts towards the generating process, but that says nothing about real releases.
- **One transferable bias (thin).** Tail quantiles too narrow in both a simulation and a real
  epidemic: a simulation may reveal a calibration bias that also holds on real data.

## Limits
Correlations are across 24 models, not within a model across lessons; truths condition on state
the models do not see; half the paper unread.
