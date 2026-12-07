# Belief Movement, Uncertainty Reduction, and Rational Updating

- **Citation:** Ned Augenblick and Matthew Rabin (2021). Quarterly Journal of Economics 136(2),
  933-985 (volume and pages from the RePEc record shown in search results; the journal page was
  not opened). Version read: the authors' working paper dated November 2020, 54 pages, from
  Augenblick's Berkeley page.
- **Link:** https://faculty.haas.berkeley.edu/ned/AugenblickRabin_MovementUncertainty.pdf
- **Stream:** 15b, forecasting evaluation (S3)
- **Verified against source:** yes, 2026-11-27. PDF text extracted with macOS PDFKit: abstract,
  sections 1, 2.1 to 2.8, 3.1, the start of 3.2, 4, 5 and 6, Tables 1 to 3. The extraction drops
  the symbol for a belief, so the formulas below are restated and each was checked against the
  paper's worked examples (Table 1). Sections 3.2 (rest) and 3.3 and the proofs were not read.
  Differences between this version and the published one were not checked.

## Question
Can one test whether a stream of probability judgements about one event is consistent with
Bayesian updating without knowing the right answer, the signals, or the process that generated
them?

## Data
Three sets of belief streams (Table 3):
- Good Judgment Project forecasters, 2011 to 2014: 593,218 probability assessments by 3,408
  people on 291 geopolitical events (from Mellers et al. 2014 and Moore et al. 2017).
- FanGraphs' in-game win-probability algorithm, baseball 2006 to 2010: 926,083 beliefs, 11,753
  games.
- Betfair in-play prices for five sports, 2006 to 2014: 7,422,530 observations, 286,257 events,
  first trade of each minute.

## Method
Notation: π_t is the probability held at time t for a binary event.
- **Movement** from t1 to t2: m = Σ over t from t1 to t2 − 1 of (π_{t+1} − π_t)².
- **Uncertainty** at t: u_t = π_t (1 − π_t). **Uncertainty reduction:** r = u_{t1} − u_{t2}.
- **Proposition 1.** For a Bayesian, under any data-generating process, E[M] = E[R] over any
  window. It follows from the martingale property: the one-step excess is
  m − r = (2π_t − 1)(π_t − π_{t+1}), whose expectation is zero when E[π_{t+1} | history] = π_t.
- **Corollary 1.** If the stream ends in certainty, E[M] = π_0 (1 − π_0).
- **Single-stream bounds.** Pr(M ≥ u_0/α) ≤ α. With a prior of 1/2, movement above 5 rejects at
  5%; a variance bound brings this to 2.69, and the authors believe the true cut-off is near
  1.31. Too little movement cannot be rejected from one stream.
- **Main test.** Pool n one-step observations from any streams and processes. Excess movement
  X = mean(m) − mean(r). Z = √n · X / s, with s the sample standard deviation of m − r, is
  asymptotically standard normal under the null. Normalised statistic X_norm = mean(m)/mean(r),
  which is 1 under the null; 1.2 reads as 20% more movement than the uncertainty resolved.
- **When the normal approximation is safe.** A rule of thumb from simulation: total movement
  across all streams of at least 3. Many tiny movements can otherwise reject a true Bayesian.
- **What the sign means.** Positive excess movement is a tendency to drift back towards 1/2. In
  a model with exponent a on the prior odds and b on the signal's likelihood ratio (Bayes is
  a = b = 1), with one signal and a prior other than 1/2: over-reaction (b > 1) and base-rate
  neglect (a < 1) give E[M] > E[R]; under-reaction (b < 1) and confirmation bias (a > 1) give
  E[M] < E[R] (Proposition 6).
- **Other measures.** Any surprisal function gives a matching pair; with log surprisal,
  uncertainty is Shannon entropy and movement is the sum of Kullback-Leibler divergences between
  successive beliefs. The result extends to many states by summing over states, and to
  expectations of a number only if the perceived variance is also observed (Propositions 3 to 5).

## Outcome variable and horizon
Excess movement, raw and normalised, with its Z statistic. No forecast horizon; the unit is a
belief revision.

## Result
- **Empirical finding (Table 3).** Individual forecasters: X = 0.0137, Z = 4.22, X_norm = 1.20
  (errors clustered by person and event); 64% of forecasters positive. FanGraphs: X = −0.00022,
  Z = 9.40, X_norm = 0.931, too little movement. Betfair: X = 0.00036, Z = 19.55, X_norm = 1.046,
  and 1.012 once trades below 1% of average volume are dropped.
- **Empirical finding.** Excess movement is a stable trait: first- and second-half statistics of
  a person correlate 0.230, and 0.709 among people with an above-average number of assessments.
- **Verified fact (stated limits of the test).**
  - It has no power at a belief of exactly 1/2: the one-step statistic is zero there whatever
    the next belief is.
  - It does not detect a wrong prior followed by correct updating (power 0.05 to 0.06 in their
    simulation), nor a forecaster who ignores a signal consistently.
  - A well-calibrated forecaster can fail it: one who reports beliefs from the latest signal
    only is calibrated at every horizon and has large excess movement. Calibration relates one
    belief to the outcome; this test relates beliefs to each other.
  - Opposite errors in different conditions can cancel in the pooled statistic.
- **Empirical finding (simulation, Table 2).** With signals of precision 0.75 and streams of up
  to 100 revisions, power at 5% for 10, 30 and 100 streams: under-reaction (b = 0.85) 0.13,
  0.25, 0.63; over-reaction (b = 1.2) 0.10, 0.23, 0.62; base-rate neglect (a = 0.95) 0.09, 0.25,
  0.70; confirmation bias (a = 1.2) 0.38, 0.76, 1.00. About twice the power of the best
  autocorrelation test. False rejection is 0.05 except with very strong signals and few streams
  (precision 0.95, 10 streams: 0.35).
- **Verified fact (measurement error).** If reported beliefs are true beliefs plus independent
  mean-zero noise of variance σ², the expected one-step excess is 2σ², always positive. In their
  simulation, noise whose 95% band at a belief of 1/2 is 0.01, 0.05, 0.10 and 0.20 wide gives
  X_norm of 1.001, 1.006, 1.022 and 1.084. Explaining the forecasters' 1.20 by noise alone would
  need a standard deviation of 0.13 at a belief of 1/2.
- **Empirical finding (rounding).** Rounding to 1%, 2%, 5% and 10% gives 0.998, 0.999, 1.001 and
  1.094 in one process; with 5% rounding the statistic ranges from 0.986 to 1.050 across signal
  strengths. Small, and of either sign.

## Look-ahead and memorisation
Not applicable to the paper. For S3 the point is the reverse: the test needs no outcome and no
known posterior, so it can run on a prospective ledger before anything resolves, and a model's
memory of an outcome cannot enter it except through the beliefs themselves.

## What it settles for us
- **The formula for S3's belief-movement measure (design §7.5).** For each sequential item, the
  stream of probabilities after each piece of evidence; m and r as above; report X, X_norm and
  Z over one-step observations, with errors clustered on the item or world.
- **Never start a sequential item at a prior of 1/2 if this test is to be used.** The statistic
  is blind there. Priors should be spread away from 1/2.
- **Average samples before computing movement, or subtract the noise term.** A model's reported
  probability varies from sample to sample. That variance enters as 2σ² per step and looks like
  over-reaction. With a per-sample standard deviation of 0.05 the inflation is 0.005 a step,
  which is 7% of the mean uncertainty reduction per step in the forecaster data (0.0683) (our
  arithmetic). Use the mean of k samples at each step and report the statistic at k = 1 as well;
  the gap between the two is itself a measure of noise.
- **Check the scale before trusting Z.** Require total movement of at least 3 across the pooled
  streams, and design enough informative steps to reach it.
- **Use it beside calibration, not instead of it.** It catches a forecaster who is calibrated
  but forgets, which calibration cannot; it misses a wrong prior, which calibration catches.
- **In the synthetic phases, go one step further than the paper.** The true posterior stream is
  known, so the model's M and R can each be compared with the Bayesian's. The four biases
  separate on that pair: base-rate neglect moves more and resolves less; confirmation bias
  moves less and resolves more; over-reaction raises both; under-reaction lowers both (their
  section 1 and 3.3; 3.3 not read in full).
- **A human benchmark.** Volunteers in a tournament: 20% excess movement. A sports betting
  market: about 1 to 5%.

## Limits
- Binary beliefs only without extra information; for a forecast of a number the test needs the
  forecaster's variance too.
- The test is agnostic about what went wrong. It gives a direction and a size, not a mechanism.
- The human data pool many people with few revisions each; the rule of thumb on total movement
  is a simulation heuristic, not a theorem.
- Working-paper version read; numbers in the published article may differ.
