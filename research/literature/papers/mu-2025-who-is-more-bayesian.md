# Who is More Bayesian: Humans or ChatGPT?

- **Citation:** Tianshi Mu, Pranjal Rawat, John Rust, Chengjun Zhang and Qixuan Zhong (2025).
  Working paper (Georgetown University; one author at Tsinghua University), dated February 2025
  on its title page. arXiv 2504.10636, v1 of 14 April 2025 (the only version), 86 pages. Version
  read: v1, HTML.
- **Link:** https://arxiv.org/abs/2504.10636 (HTML read: https://arxiv.org/html/2504.10636v1)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The arXiv abstract page; the HTML of v1 converted
  to text. Read: abstract, section 1, section 3 up to the start of 3.1 (the model), Tables 2 and
  3 with their text and the opening passages of sections 4.2 and 4.3, sections 5 and 6 in full,
  section 7's first paragraphs, appendices B and C (algorithm and prompts). Not read: section 2,
  sections 3.1 and 3.2, the rest of section 4 (the human reanalysis), appendices A and D to G. The bulleted conclusions of
  sections 4.4 and 5.5 did not survive the HTML conversion. Figures (1 to 20, F1, F2) were read
  through their captions and the text; several results exist only in figures.

## Question
In the classic two-urn updating task, where the prior and the likelihoods are stated and Bayes'
rule gives the optimal answer, are successive versions of ChatGPT closer to Bayes than human
subjects were, and where in their written reasoning do they go wrong?

## Data
- **Human data, reanalysed:** El-Gamal and Grether's experiments (California, 221 subjects;
  Wisconsin, 79 students) and Holt and Smith (2009; 22 and 24 subjects). Citations as given by
  the paper; the originals were not opened.
- **Model data, new:** the same designs run through the OpenAI API on GPT-3.5, GPT-4 and GPT-4o,
  with a "limited analysis" of o1. A "subject" is a temperature setting, varied on purpose to
  create heterogeneity (default 0.7).
  - Binary-choice experiments (El-Gamal and Grether's Wisconsin study). Six-ball design: cage A
    holds 4 balls marked N and 2 marked G, cage B holds 3 and 3; a ten-sided die fixes the
    prior; 6 balls are drawn with replacement; the subject names the more likely cage. The
    seven-ball design uses proportions 0.4 and 0.6 and serves as the validation sample.
  - Holt and Smith design: two urns (2 light and 1 dark; 1 light and 2 dark), a die-determined
    prior, a small sample; the subject reports a probability, paid by a Becker-DeGroot-Marschak
    lottery.
- One user message per trial, no system message, with an invitation to explain the reasoning in
  steps. A no-reasoning variant of each prompt is listed in appendix C; no result for it was
  found in the text read.

## Method
- **Structural logit model.** The subject's log posterior odds are
  beta0 + beta1 x LLR + beta2 x LPR + noise, where LLR is the log likelihood ratio of the sample
  and LPR the log prior odds; Bayes is (0, 1, 1) with no noise. beta2 below beta1 is base-rate
  neglect (the authors' "representativeness"); beta2 above beta1 is conservatism. A second
  stage turns the subjective posterior into a noisy choice. Estimated by maximum likelihood,
  with latent types by a finite-mixture method and an estimation-classification algorithm.
- **Efficiency:** the subject's expected probability of naming the right cage, divided by the
  Bayesian's. It weights mistakes by how costly they are, unlike agreement with Bayes
  ("accuracy").
- **Error taxonomy:** 500 responses per model graded by o3-mini on nine yes/no flags, with 50
  per model also graded by a co-author and by o1.

## Outcome variable and horizon
The chosen cage, or the reported posterior probability of urn A. Not a forecasting task.

## Result
Empirical findings.

- **Binary choice, six-ball design (Table 4; standard errors in brackets).**

  | | GPT-3.5 | GPT-4 | GPT-4o | Humans |
  |---|---|---|---|---|
  | Efficiency, % | 84.9 (0.6) | 96.0 (0.3) | 97.5 (0.2) | 96.5 (0.5) |
  | Agreement with Bayes, % | 59.4 | 77.7 | 85.5 | 81.9 |
  | Latent types found | 2 | 1 | 1 | 3 |

- **Reported posteriors, Holt and Smith experiment 1 (Table 5).**

  | | GPT-3.5 | GPT-4 | GPT-4o | Humans |
  |---|---|---|---|---|
  | Efficiency, % | 75.0 (1.0) | 93.0 (0.4) | 99.4 (0.3) | 96.0 (0.7) |
  | Agreement with Bayes, % | 58.1 | 84.0 | 98.2 | 87.4 |
  | R-squared of reported on true posterior, % | 0.7 | 41.8 | 88.0 | 63.5 |

- **Weights on prior and likelihood.** GPT-3.5's choices are not even monotone in the prior or
  the evidence, and the model fits it poorly out of sample. GPT-4 puts more weight on the prior
  than on the likelihood in the binary task, and less weight on the prior in the
  reported-posterior task (both of its types). GPT-4o puts almost equal weights on the two and
  has negligible bias; a restriction to noisy Bayes is not rejected for it in the binary task.
  The coefficient values are shown only as fitted curves and classification lines (Figures 17,
  19, F1).
- **Noise falls by generation.** The standard deviation of the error in log odds is 2.8 and 2.1
  for GPT-3.5's two types, 0.8 and 1.6 for GPT-4's, and 0.4 and 0.0025 for GPT-4o's; 45% of
  GPT-4o "subjects" are classed as noiseless Bayesians. The noisier type has the higher
  temperature (mean 0.75 against about half that).
- **o1:** efficiency "close to 100%", from a limited analysis with no table.
- **Cover story.** Replacing cages and balls with ponds and fish on 100 trials per model changed
  agreement with Bayes from 0.63 to 0.69 (GPT-3.5), 0.85 to 0.83 (GPT-4) and 0.94 to 0.92
  (GPT-4o); p = 0.40, 0.66, 0.53 (Table 6).
- **Where the reasoning fails (Table 7, % of 500 responses).**

  | Error | GPT-3.5 | GPT-4 | GPT-4o |
  |---|---|---|---|
  | Misreads the set-up (three flags) | 0.0 to 0.4 | 0.0 to 0.4 | 0.0 |
  | Ignores the prior | 82.4 | 1.4 | 0.6 |
  | Ignores the likelihood | 0.2 | 0.0 | 0.0 |
  | Wrong likelihood calculation | 70.0 | 67.8 | 13.6 |
  | Wrong posterior or posterior odds | 98.4 | 72.0 | 21.8 |
  | Final choice contradicts own reasoning | 4.4 | 3.0 | 4.6 |
  | Choice differs from Bayes | 35.2 | 14.2 | 9.2 |

  A human grader put GPT-4o's last-step contradiction at 14% of 50 responses: it reports exact
  fractions and then compares them wrongly (7 of 17 fraction answers, against 1 of 33 decimal
  answers).
- **Human reference in the same model (Tables 2 and 3).** Pooled California subjects: beta1 =
  2.38 (0.28) on the likelihood and beta2 = 1.86 (0.19) on the prior, noisy Bayes rejected.
  Wisconsin six-ball subjects split into three types (32%, 24%, 44%) with (beta1, beta2) =
  (1.48, 1.40), (1.25, 2.27) and (2.48, 1.39).

## Look-ahead and memorisation
Not addressed. The designs are published experiments and the prompts follow the originals
closely, so the tasks may be familiar to the models. The pond-and-fish reframing is the only
check, and it found no difference with 100 trials per model.

## What it settles for us
- **The analysis plan has a direct precedent.** Regressing log posterior odds on the log
  likelihood ratio and the log prior odds, with a noise term and latent types, has been applied
  to both human and ChatGPT data in one framework. S3 can use the same regression with the
  ground-truth posterior on the right-hand side decomposed in the same way.
- **Elicit the probability, not a choice.** With binary choices the weights are identified only
  up to their ratio and the fitted beliefs can be nearly flat; the reported-posterior design
  gives the levels and an R-squared against the truth. (The identification argument is in the
  paper's section 3.1, which was not read in full.)
- **The single-update, stated-numbers urn task was nearly solved by GPT-4o in early 2025.** Its
  remaining errors were arithmetic (13.6% wrong likelihoods) and a final comparison slip, not a
  missing concept: ignoring the prior fell from 82.4% to 0.6% in two generations. For S3's
  2026 thinking models this task is a control cell (hypothesis, consistent with
  `rodriguez-2026` and `filbry-2026`).
- **Error taxonomy to copy for RQ1.** Read-in errors, conceptual errors (prior or likelihood
  ignored), calculation errors and decision-against-own-reasoning errors are separable from the
  written answer, and read-in errors were near zero. That is the split between "mathematics",
  "comprehension" and "probability estimate" the brief asks for.
- **Answer format matters at the last step.** Ask for a decimal probability; exact fractions
  led GPT-4o to a wrong final comparison.
- **Reports of exactly 0 or 1 need a rule fixed in advance.** Log odds are undefined there. For
  the human posteriors the authors report that excluding such reports, or recoding them to
  0.00001 and 0.99999, left their conclusions unchanged (section 4.3).
- **Temperature is a noise dial.** Higher temperature produced the noisier latent type. Fix it
  and record it.
- **A cover-story change did not move accuracy**, which is weak evidence against a large effect
  of surface framing in this task (100 trials, a difference of 2 to 6 points would not be
  detected).

## Limits
- Models stop at GPT-4o, with o1 mentioned only in passing; no thinking model is analysed.
- Estimated coefficients for the models are not tabulated.
- "Subjects" are temperature settings of one model, not independent agents; the type analysis
  mainly recovers temperature.
- The text's description of which human type is conservative and which is "representative"
  appears to be swapped against Table 3's coefficients (type 2 has the larger weight on the
  prior); we report the table.
- Grading of reasoning is by another LLM, validated on 50 responses per model, with visible
  disagreement on calculation errors (64% to 82% for GPT-4 across graders).
- A working paper; not peer reviewed.
