# LLMs are not (consistently) Bayesian: Quantifying internal (in)consistencies of LLMs' probabilistic beliefs

- **Citation:** Chacha Chen, Matthew Jörke, Adam Goliński, Masha Fedzechkina, Guillermo Sapiro,
  Sinead Williamson and Nicholas Foti (2026). Preprint; the corresponding author's address is at
  Apple and a footnote says part of the work was done during an internship there. arXiv
  2605.06915; v1 of 7 May 2026, v2 of 26 May 2026. Version read: v2, HTML.
- **Link:** https://arxiv.org/abs/2605.06915 (HTML read: https://arxiv.org/html/2605.06915v2)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The arXiv abstract page; the HTML of v2 converted
  to text. Read in full: abstract and sections 1 to 6. Not read: appendices A to D (prompts,
  data set details, per-model plots), apart from two lines of appendix B.1 on answer options. All results are figures (Figures 1 to 7 and appendix
  figures); only the authors' statements about them were read, and the paper gives no table of
  values in the main text.

## Question
When an LLM is given evidence and asked for beliefs over a set of hypotheses, is its stated
posterior the Bayes product of its own stated prior and its own stated likelihoods? And when it
is not, is the task performance better or worse than an explicit Bayes update would give?

## Data
Four multiple-choice tasks, each cut into a sequence of evidence steps: Animals (identify an
animal from attributes), Political Ideology (identify a survey respondent's ideology from
answers), MediQ (diagnose a patient from a clinical visit) and Eleusis (identify the hidden
rule of a card game from the cards played, with the candidate rules given in the prompt). None
has a ground-truth posterior; performance is scored against the correct option.

## Method
- **Models:** Qwen3 8B and 14B, Ministral 8B and 14B (reasoning and non-reasoning versions),
  DeepSeek-R1-0528-Qwen3-8B, GPT-4o mini, and GPT-5.1 with medium and with no reasoning effort.
- **Elicitation:** verbalised probabilities for the prior, the likelihood of each new piece of
  evidence under each hypothesis, and the post-evidence distribution.
- **Two ways of taking in evidence.** Belief propagation (BP): one step at a time, in a fresh
  prompt that contains the model's previous beliefs and its own elicited likelihoods for the new
  evidence, but not the earlier evidence and no instruction to use Bayes. Batch: all evidence so
  far in one prompt, no intermediate beliefs or likelihoods.
- **Information processing gap:** the KL divergence from the model's post-evidence distribution
  to the Bayes posterior computed from its own prior and likelihoods. Zero if and only if the
  update is Bayesian with respect to what the model itself stated. It decomposes into how far
  beliefs moved and how much of that move the stated likelihoods justify, which classifies an
  update as near-Bayesian (gap below 0.05), under-updated, over-updated or in the wrong
  direction.
- **Counterfactual:** the AUROC of the explicit Bayes posterior built from the model's own prior
  and likelihoods, against the AUROC of what the model said in batch mode.
- 95% intervals by bootstrap; analyses use the latest evidence step at which at least 80% of
  outputs were valid for all models.

## Outcome variable and horizon
A probability distribution over the answer options after each evidence step; AUROC and expected
calibration error against the correct option. Not a forecasting task.

## Result
Empirical findings; all read from the authors' description of their figures.

- **Given its own likelihoods one step at a time, a strong model is close to Bayes.** GPT-5.1 is
  "very close to optimal in all cases", with and without reasoning; DeepSeek-R1-0528-Qwen3-8B is
  similar. Qwen3 14B mostly under- or over-updates in the right direction. The non-reasoning
  Ministral models often update in the wrong direction.
- **Given all the evidence at once, the same models are far from their own Bayes product.** Even
  GPT-5.1 is "frequently far from optimal" in batch mode, with many wrong-direction and strongly
  over-updated cases. The median gap is lower in BP than in batch mode for most model and data
  set pairs.
- **Yet batch mode performs better.** Weaker models have higher AUROC and lower calibration error
  in batch than in BP mode on Animals, Political Ideology and MediQ; stronger models are about
  equal; Eleusis shows no difference.
- **Forcing Bayes does not reliably help.** On MediQ every model would do worse with the explicit
  Bayes posterior than with its batch answer. On Eleusis most models would do better, except the
  reasoning models (other than Ministral 8B with reasoning). On the other two tasks there is no
  consistent gain.
- **The stated likelihoods are the weak part.** On every task but Eleusis, about half of the
  batch-mode updates that go against the model's own likelihoods agree in direction with the
  likelihoods of the strongest model (GPT-5.1, used as a stand-in for the truth), and about 15%
  more end up closer to the Bayes posterior built from those reference likelihoods than to the
  one built from their own. Where a model's likelihoods differ much from that reference, an
  explicit update with the reference likelihoods improves performance markedly (appendix C.3,
  not read).
- **A diagnostic.** The batch-mode gap of a model correlates with its BP-mode task performance
  (Spearman correlation described as strong; value in a figure).
- **Authors' reading (hypothesis):** models have seen many examples of conclusions drawn from
  several pieces of evidence and few of explicit priors and likelihoods, so on familiar domains
  the implicit map from evidence to belief is better than their explicit forward model; on an
  unfamiliar game whose rules are in the prompt, the explicit model is better.

## Look-ahead and memorisation
Not addressed. Three of the four tasks draw on knowledge the models have; that is part of the
finding. Eleusis is described as uncommon and is the one task whose rules are supplied.

## What it settles for us
- **Hypothesis H5 (LLM extracts, code computes) needs a condition attached.** A pipeline that
  asks the model for likelihoods and multiplies them in code is exactly this paper's explicit
  Bayes posterior. It lost to the model's direct answer wherever the model knew the domain, and
  won where the process was unfamiliar and stated. For S3 the prediction is: hybrid helps when
  the process is given or learnable and the bottleneck is combination; it hurts when the model
  must invent the likelihoods (empirical finding here; the prediction for our tasks is a
  hypothesis). The hybrid arm therefore needs two variants: likelihoods supplied by the
  environment, and likelihoods elicited from the model.
- **Hypothesis H1 (the bottleneck is judging information, not arithmetic): supported.** With
  priors and likelihoods on the page, a 2025-2026 frontier model multiplies them correctly; what
  it cannot do reliably is state likelihoods that agree with its own conclusions.
- **Elicitation mode is a design factor.** "Update after each item with your last belief in
  view" and "read everything, then answer" are different information-processing rules in the
  same model. Experiment 01 and 02 should treat step-by-step against all-at-once as a crossed
  factor (see also Cekinmez, Wu and Griffiths 2026, in the stream file).
- **An analysis S3 can add without ground truth:** elicit prior, likelihoods and posterior
  separately and report the gap between the stated posterior and their Bayes product, split
  into under-, over- and wrong-direction updates. In S3's synthetic tasks the same split can be
  made against the true posterior, which this paper could not do.
- **Being Bayes-consistent is not the target.** Internal consistency and accuracy came apart
  here, as coherence and accuracy do in `paleka-2024`.

## Limits
- No ground-truth posterior anywhere; "oracle" likelihoods are another model's.
- No numbers in the text read: every result is a scatter plot or bar chart.
- BP mode hands the model its own likelihoods, so its near-Bayesian behaviour shows that the
  model can multiply and normalise, not that it would do so unaided.
- The gap is not comparable across evidence steps or data sets (stated by the authors), and
  depends on one prompt format for eliciting likelihoods.
- Multiple-choice tasks with a handful of hypotheses (five options in the two task descriptions
  checked in appendix B.1); the open-weight models are small (8B to 14B).
- A preprint; no independent replication.
