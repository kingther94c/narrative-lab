# Errors in Probabilistic Reasoning and Judgment Biases

- **Citation:** Daniel J. Benjamin (2019). Chapter 2 of the Handbook of Behavioral Economics:
  Applications and Foundations, volume 2 (eds. Bernheim, DellaVigna and Laibson), Elsevier.
  Version read: NBER Working Paper 25200, October 2018, 203 pages, whose title page states that
  it "will appear" as that chapter. The published chapter was not opened; its page range (69 to
  186) comes from a search result and was not checked.
- **Link:** https://www.nber.org/papers/w25200 (PDF read:
  https://www.nber.org/system/files/working_papers/w25200/w25200.pdf)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3). The human
  reference for the analysis of belief updating.
- **Verified against source:** yes, 2026-11-27. PDF text extracted with macOS PDFKit; equations
  came out scrambled and were reconstructed from the surrounding text. Read: title page,
  abstract, table of contents; section 4.A in full; in section 4.B the passages that state
  Stylized Facts 1 to 7 and the meta-analysis estimates; the end of section 4.C (Stylized Facts
  8 to 11); the opening of section 10.A. Not read: sections 1 to 3, 5 to 9, the rest of 10,
  Tables 2 to 4 and Figures 2 to 5 themselves (numbers are taken from the text that reports
  them). Section numbers and estimates may differ in the published chapter.

## Question
How do people's posterior beliefs deviate from Bayes' rule when the prior and the likelihoods
are known to them, how large are the deviations, and what do they depend on?

## Data
"Bookbag-and-poker-chip" experiments, mostly from psychology in 1964 to 1973 and from
economics since Grether (1980): two states, a stated prior, independent binary signals with
stated rates, and an elicited posterior. The meta-analysis of simultaneous samples covers 16
papers with symmetric binomial problems that report everything needed to compute the correct
answer and the participants' mean or median posterior; a second meta-analysis covers 5
sequential-sample papers, and a summary of published regressions covers 8.

## Method
- **The reduced form (after Grether 1980), in odds:**
  pi(A|S) / pi(B|S) = [p(S|A) / p(S|B)]^c x [p(A) / p(B)]^d.
  Bayes is c = d = 1. c below 1 is underinference (often called conservatism); d below 1 is
  base-rate neglect. Taking logs gives the regression of log posterior odds on the log
  likelihood ratio and the log prior odds; Grether's own specification adds indicators for a
  sample proportion equal to one of the two rates.
- **Identification.** With equal priors the prior term drops out and c is identified alone;
  with equal likelihoods d is identified alone. The absolute values of c and d both matter:
  c = d below 1 weights the two correctly relative to each other and still biases the posterior.
- **Sequential samples** use the panel version (Grether 1992): the previous stated posterior
  takes the place of the prior.
- The author treats c and d as descriptions that vary with the problem, not as fixed
  parameters of a person.

## Outcome variable and horizon
Stated posterior probability (as log odds) of one of two states. Not a forecasting task.

## Result
Empirical findings from human experiments, as reported in the working paper.

- **People underinfer.** In equal-prior problems the regression slope of stated on correct log
  posterior odds is c = 0.20 (SE 0.063); in incentivised experiments 0.38 (SE 0.028).
  "Underinference is by far the dominant direction of bias" (Stylized Fact 1).
- **More so from larger samples** (Fact 2). With a single signal the mean c is 0.70 (SE 0.057),
  and 0.86 (SE 0.078) in incentivised experiments; for sample sizes 2 to 6 the means are 0.73,
  0.98, 0.52, 1.06 and 0.67, so overinference cannot be rejected at 3 and 5.
- **Sample proportion counts for more than sample size** (Fact 4). In a regression after Griffin
  and Tversky (1992), the coefficient on the sample proportion term is 0.85 (SE 0.071) and on
  sample size 0.41 (SE 0.049); Bayes requires 1 and 1.
- **More underinference when signals are more diagnostic** (Fact 6); when the two rates are
  close together, people may overinfer.
- **Priors are under-used** (Fact 7): d = 0.60 (SE 0.066), and 0.43 (SE 0.086) in incentivised
  experiments.
- **Sequential updating** (Facts 8 to 11). People do not pool the signals as one sample. Across
  eight papers that estimate the panel regression, the weight on the likelihood ratio ranges
  from 0.25 to 1.23 with an inverse-variance-weighted mean of 0.53 (SE 0.012), and the weight
  on the previous belief from 0.51 to 1.88 with a mean of 0.88 (SE 0.009). In several studies
  one-third to one-half of participants do not update at all on a signal. Early signals count
  for more than middle ones (primacy), and so do the most recent ones (recency).
- **When people update too much** (section 10.A, the author's summary): by and large too
  little, with three exceptions: weakly diagnostic signals; a signal that agrees with the
  prior (prior-biased updating); and extreme priors with a signal against them (base-rate
  neglect).
- A regularity noted in a footnote: feedback on the correct posterior removed underinference
  within about 10 trials in one study and produced overinference on a new problem.

## Look-ahead and memorisation
Not applicable (human laboratory studies).

## What it settles for us
- **The primary analysis for Experiment 01:** per model and per task family, regress the log
  odds of the stated probability on the log likelihood ratio and the log prior odds, and report
  c and d with intervals against 1. This is the standard description in the human literature
  and makes S3's numbers comparable with it and with `mu-2025`.
- **Design consequence.** The item grid must vary the prior and the likelihood ratio
  independently, and must contain equal-prior items (to identify c) and equal-likelihood items
  (to identify d). Report c and d, not only their ratio.
- **Human reference values to print beside the model's:** c about 0.2 to 0.4 for one-shot
  samples (0.7 to 0.9 for a single signal), d about 0.4 to 0.6; in sequential tasks 0.53 on the
  new signal and 0.88 on the previous belief.
- **Moderators to cross with c in S3,** because they move it in people: number of signals,
  diagnosticity of each signal, extremeness of the prior, agreement between signal and prior,
  simultaneous against sequential presentation, and position in the sequence. A model that is
  Bayesian in aggregate could still show these patterns cell by cell.
- **Zero updating is a mode of its own** in human data. Record the share of items on which the
  model's answer equals its prior before fitting a slope.
- **Our reading.** The human pattern is mostly too little updating. The LLM evidence in this
  stream points to different failures (over-weighting of contradicting advice, repetition
  counted as evidence, order effects at the end of a sequence), so the human reference is a
  yardstick, not a prior for what S3 will find.

## Limits
- The working paper, not the published chapter, was read; and only part of it.
- Meta-analytic estimates pool mean or median responses of groups, across decades and designs;
  individual heterogeneity is large (see `mu-2025` for latent types on two of these data sets).
- The log-odds regression needs a rule for stated probabilities of 0 and 1, which the passages
  read do not discuss.
- The published regressions in sequential tasks treat the previous stated belief as measured
  without error; the author notes that only two papers correct for this.
- Grether (1980) itself was checked only at abstract level (IDEAS/RePEc record, QJE 95(3),
  537-557); its regression is taken from this chapter's description.
