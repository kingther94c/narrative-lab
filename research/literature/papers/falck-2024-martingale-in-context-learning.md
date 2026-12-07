# Is In-Context Learning in Large Language Models Bayesian? A Martingale Perspective

- **Citation:** Fabian Falck, Ziyu Wang and Chris Holmes (2024). International Conference on
  Machine Learning (ICML) 2024, PMLR volume 235 (per the arXiv comment and the proceedings
  listing in a search result). arXiv 2406.00793, v1 of 2 June 2024 (the only version). Version
  read: v1, HTML.
- **Link:** https://arxiv.org/abs/2406.00793 (HTML read: https://arxiv.org/html/2406.00793v1)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The arXiv abstract page; the HTML of v1 converted
  to text. Read: abstract, section 1, sections 2.1 and 2.2, sections 3 to 5 in full, the first
  part of appendix C.1 (test statistics, set-up, prompt format). Not read: sections 2.3 and 2.4
  (martingale posterior, link to Bayesian systems), appendices A, B, C.2 and D. All results are
  figures (Figures 3 to 6) with confidence bands; the text gives no table of test statistics.

## Question
If in-context learning on exchangeable data were Bayesian, the model's predictive distribution
would have the martingale property. Do LLMs have it, and does their uncertainty shrink with the
number of observations at the rate a Bayesian learner's would?

## Data
Three synthetic sources, drawn fresh: Bernoulli with rate 0.3, 0.5 or 0.7; Gaussian with mean
-1, 0 or 1 and unit variance; and a "clinical" text version in which each case is a symptom
(present or absent, probability 0.5) and a disease (probability 0.3 without and 0.7 with the
symptom) written as words. The prompt names the distribution family and says the observations
are independent and identically distributed.

## Method
- **Martingale property (Definition 1):** given the observed data, the predictive distribution
  of the next observation equals that of the k-th next one, for every k. Equivalently,
  predictions do not change on average when the model first fills in further observations
  itself. It is necessary for exchangeability, and so for any Bayesian model of exchangeable
  data. The authors call a violation an "introspective hallucination": by querying itself the
  model changes its own prediction.
- **Checks on sampled paths.** From n observed values (20, 50 or 100) the model continues the
  sequence for m more (n/2 or 2n), J = 200 times (80 for the text task), with the observed
  values re-permuted for each path. Two statistics: the difference in the mean of g(z) between
  the first and second half of the continuation, and a lagged cross-moment; both are zero in
  expectation under the property. They are compared with a bootstrap band from a reference
  Bayesian model (Beta(1,1) prior for the Bernoulli case, a wide Gaussian prior for the Gaussian
  case) run through the same procedure. Outlier paths are removed.
- **Why one reference is enough (footnote 3):** at these sample sizes the band from a Beta(1,11)
  prior differs from the Beta(1,1) band by about 0.0001, so a deviation is a deviation from any
  reasonable Bayesian model.
- **Uncertainty scaling.** The spread (interquartile range) of the maximum-likelihood estimate
  across sampled continuations, as a function of n, against a Bayesian model and two
  "fractional" Bayesian models that learn more slowly.
- **Models:** Llama-2-7B, Mistral-7B, GPT-3 (2.7B and 170B), GPT-3.5 and GPT-4. GPT-4 needs one
  API call per sampled value, so it is used only in the Bernoulli case with n up to 50 and in
  the text task.

## Outcome variable and horizon
Statistics of sequences the model generates as continuations of in-context data. No stated
probability is elicited and nothing is forecast.

## Result
Empirical findings, as the authors describe their figures.

- **Short continuations mostly pass.** In the Bernoulli case with n = 50 and m = n/2, most models
  stay inside the reference band; GPT-4 is the main exception (rates 0.3 and 0.5).
- **Long continuations fail.** With m = 2n, deviations are more frequent for all models: the
  generated sequence drifts.
- **Gaussian data fail more clearly.** With n = 100, m = 50 and mean -1, every model except
  GPT-3.5 deviates, and further settings show GPT-3.5 deviating too.
- **Text version.** GPT-3.5 and GPT-4 both deviate from the reference.
- **Instruction tuning may hurt.** GPT-3.5 does better than GPT-4 and worse than the 170B GPT-3;
  the authors suggest instruction tuning as a reason (hypothesis).
- **Uncertainty.** At rate 0.5, where all models roughly pass the first checks, Llama-2-7B and
  GPT-3.5 shrink their uncertainty more slowly than a Bayesian learner, and GPT-3.5 is
  over-confident at small n. GPT-3 (170B) and Mistral-7B are closer to the Bayesian rate.
- **Authors' conclusion:** the hypothesis that in-context learning in these LLMs is Bayesian is
  falsified.

## Look-ahead and memorisation
Not an issue for the data (random draws). Replacing digits with random words did not change
behaviour noticeably (appendix C.1).

## What it settles for us
- **The reference optimum for a process that must be learned (the brief's Level 2).** Use the
  posterior predictive of a Bayesian model whose likelihood family is the one the prompt states,
  under a weak prior, and choose the number of in-context observations large enough that the
  choice of prior does not matter: with 50 Bernoulli observations two quite different Beta
  priors gave the same reference to about 0.0001. With few observations there is no single right
  answer, and S3 must either state the prior in the prompt or score against a band of priors.
- **Two invariances to test at Level 2, both free of any outcome.** (i) Order: permuting the
  in-context observations must not change the stated probability. (ii) Horizon: the probability
  for the next draw must equal the probability for the k-th next draw. The second can be asked
  directly in words of a model that states probabilities; that adaptation is our construction
  (thin: the paper tests sampled sequences, not stated probabilities).
- **Do not let the model simulate its own data.** Predictions drifted when the model extended
  the sequence itself, more with longer extensions. An S3 arm that asks the model to "imagine
  further cases" or to roll a scenario forward before answering should expect drift
  (hypothesis for stated probabilities).
- **Learning rate as a readout.** Compare how fast the model's stated uncertainty, or its error
  against the reference, falls with n against the 1/n Bayesian rate; slower learning and
  small-sample over-confidence were both seen here in older models.
- **Cost warning.** The sampling-based test needs hundreds of paths times the continuation
  length in API calls per configuration when the model cannot be given its own output as plain
  text. For API-only thinking models, stated probabilities are the feasible route.
- **Code:** https://github.com/meta-inf/bayes_icl (MIT licence per the GitHub API on
  2026-11-27).

## Limits
- Models are from 2023 and early 2024; no reasoning model. Later work reads the same violations
  differently: Chlon et al. (2025, abstract read) argue they cost little in log loss, and Gupta
  et al. (2025) find small models' updates close to Bayes after a biased starting point. Both
  are in the stream file.
- What is tested is the distribution of generated sequences, not a stated probability; an
  instruction-tuned model's sampling behaviour and its stated belief need not agree.
- Results are shown as points against bands; no effect sizes or p-values in the text read.
- The sizes of the text experiment are given as n = 80, m = 40 in section 4.2 and as n = 100,
  m = 50 in appendix C.1.
- "Not Bayesian" here means "not exchangeable over long self-generated continuations"; over
  short ones most models passed.
