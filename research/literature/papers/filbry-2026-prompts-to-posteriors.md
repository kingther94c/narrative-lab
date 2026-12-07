# From Prompts to Posteriors: Can LLM Agents Perform Bayesian Inference in Context?

- **Citation:** Linus Filbry, Luckeciano C. Melo and Yarin Gal (2026). Preprint, OATML,
  University of Oxford. arXiv 2610.29331, v1 of 21 October 2026 (the only version). Version
  read: v1, HTML.
- **Link:** https://arxiv.org/abs/2610.29331 (HTML read: https://arxiv.org/html/2610.29331v1)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The arXiv abstract page; the HTML of v1 converted
  to text. Read in full: sections 1 to 7, appendices B, C, D and F.3, Tables 3 to 5. Not read:
  appendices A (example instances, empty in the HTML), E.1 (example Dutch books), F.1 and F.2.
  Every quantitative result in the main text is a figure (Figures 2 to 9); only the statements
  the authors make about them, and the three appendix tables, were read.

## Question
The authors ask whether LLMs can update beliefs by Bayes' rule in context, along three axes:
are stated probabilities coherent, do stated posteriors match a Bayesian oracle, and does the
gap cost anything in a task that chooses experiments by expected information gain? They vary
reasoning (thinking on or off) and access to code.

## Data
- **Coherence.** Binary questions from ForecastBench (version of 21 June 2026), each turned into
  sets of related events: an event and its complement (normalisation), six nested events
  (monotonicity), two wordings of one event (extensionality). Ten scenarios per type, 30 in all.
- **20 Questions.** 40 target animals, 20 rounds. Hypotheses and yes/no questions are open-ended.
  The oracle posterior is built from the model's own likelihood judgements, so this environment
  tests self-consistency, not truth.
- **ProteinWorld (new).** For each instance a fictional world is generated: 8 protein classes,
  an 8-dimensional attribute vector with class-specific Gaussian parameters, 6 experiments; 5
  worlds, each class the true one once, 40 runs of 6 rounds. All names are invented by an LLM and
  all parameters are drawn at random. Simple version: independent Gaussian attributes, each
  experiment reveals one attribute, so the likelihood is a Gaussian density and the posterior has
  a closed form. Hard version: attributes depend on each other through squares, tanh, sums and
  products, each experiment mixes at least two attributes and returns a Gaussian, uniform or
  Bernoulli outcome; the likelihood needs Monte Carlo (the oracle uses 30,000 samples).
- The prompt gives the full process (all distributions and parameters), an explicit prior, and
  the history of experiments and outcomes.

## Method
- Coherence: Gemini 2.5 Pro, Gemma-4-31B-it and Qwen-2.5-32B-Instruct; each event asked in a
  separate conversation, or all events of a scenario in one conversation. A scenario counts as
  violated if any Dutch book exists, whatever its size.
- Updating: Qwen-2.5-32B-Instruct, Phi-4, Gemma-4-31B-it, Gemma-4-26B-A4B-it and Qwen-3.6-35B-A3B
  without reasoning; the last three also with reasoning. Gemini 2.5 Pro with reasoning, with and
  without its Python tool, on the hard version only.
- Posteriors are verbalised (a probability per class, required to sum to 1), sampled at
  temperature 1.0, with up to two retries on format errors. The no-reasoning arms forbid any
  reasoning text in the answer.
- Scores: forward KL from the oracle to the model's posterior (model values clipped at 1e-6),
  and the gap in posterior mass on the true class between an oracle that chooses its own
  experiments and the model's run.

## Outcome variable and horizon
The posterior distribution over 8 classes (or over animals) after each of up to 6 (or 20)
pieces of evidence. Not a forecasting task.

## Result
Empirical findings unless marked. Numbers are those the text states.

- **Coherence depends on whether the questions share a conversation.** Asked in separate
  conversations, violation rates exceed 50% of scenarios for almost every model and axiom. Asked
  together, they fall to 10% for Gemini 2.5 Pro and to one scenario of 30 for Gemma-4-31B-it.
- **Without reasoning, posteriors are wrong even when the answer has a closed form.** KL to the
  oracle is large after a few experiments in both environments, and the loss in posterior mass
  on the true class is at least 30 points for every model. In the worked example (Table 4) the
  stronger model finds the right class and misjudges the mass: 0.643 and 0.357 against the
  oracle's 0.967 and 0.033. Weaker models are at chance.
- **With reasoning, the closed-form case is solved.** On the simple version the reasoning models
  have KL near zero at every round; Gemma-4-31B-it matches the oracle throughout and returns
  0.967 and 0.033 in the example. Remaining errors are arithmetic slips and answers cut off
  when the reasoning budget runs out. On 20 Questions, reasoning keeps Gemma-4-31B-it mostly
  consistent for up to 10 pieces of evidence.
- **Reasoning without tools fails on the intractable case.** Gemini 2.5 Pro sets the model up
  correctly and says, unprompted, that the integral needs Monte Carlo, then reports numbers from
  a simulation it cannot have run: 0.847 on a class whose true posterior is 0.261, and 0.102 on
  the true mode (0.360). Told not to simulate, it plugs in attribute means and assigns exactly
  zero to two classes holding 0.162 and 0.261 (Table 5). Gemma-4-31B-it did not invent a
  simulation.
- **With code, the intractable case is solved.** Gemini 2.5 Pro writes a nested Monte Carlo
  estimator and returns 0.372, 0.214, 0.148, 0.266 against 0.360, 0.216, 0.162, 0.261.
- **Cost.** After reaching the right posterior, every reasoning model inspected went on
  re-deriving it for thousands of further tokens.
- **Harness (appendix D).** On 20 Questions a re-implementation of BED-LLM, which keeps beliefs
  outside the model and asks it only for single likelihoods, did not beat a plain prompt to a
  reasoning model. The authors' conclusion (hypothesis about the field): strict belief-updating
  harnesses may no longer be needed for reasoning models, though an explicit belief state is
  still useful across conversations.

## Look-ahead and memorisation
Handled by construction for ProteinWorld: every world has invented names and random parameters.
The coherence questions concern events that had not resolved. 20 Questions uses real animals,
but its reference is the model's own likelihoods. Contamination is not discussed further.

## What it settles for us
- **Reasoning is the first moderator to control.** The same model family goes from a 30-point
  loss to oracle-level posteriors when thinking is switched on. Every S3 arm must fix and record
  the reasoning setting, and Experiment 01 needs both a direct-answer and a thinking arm;
  otherwise "LLM against tool" confounds tools with thinking (empirical finding on open-weight
  models of 26 to 35 billion parameters; transfer to our roster is a hypothesis).
- **Where the stated-process task still has headroom for a thinking model:** likelihoods that
  cannot be computed by hand. There the failure is confident fabrication, and a zero assigned to
  a live hypothesis, which no later evidence can undo. An "intractable without code" family
  belongs in Experiment 01 beside the closed-form family, with the tool arm as its remedy.
- **Hypothesis H5 (hybrid reasoning) is conditional.** Code is necessary when the likelihood is
  intractable and adds little when it has a closed form; an external belief-tracking harness did
  not help a reasoning model on 20 Questions.
- **Elicitation protocol.** Probabilities asked one per conversation are incoherent in more than
  half the scenarios; asked together they mostly cohere. S3 must choose, and say, whether a
  coherence probe is within one call or across calls. The two measure different things: the
  first, whether the model can apply the axioms; the second, whether independent calls share a
  belief.
- **Scoring sequential updates.** Compare the model's posterior with the oracle's given the same
  evidence, and penalise zeros on live hypotheses (forward KL, clipping stated in advance).
- **Reuse.** ProteinWorld is a design we can copy: a generated fictional world, an explicit
  prior, a stated process, a tractable and an intractable variant. Code:
  https://github.com/LinusFilbry/PromptsToPosteriors (no licence shown by the GitHub API on
  2026-11-27).
- **Not covered:** dependent or repeated sources (signals are independent given the class);
  natural-language or verbal renderings (the process is given as formulas); a process to be
  learned from examples; frontier commercial models on the closed-form task (Gemini 2.5 Pro was
  run only on the hard version).

## Limits
- All main results are curves; no table of KL values or intervals in the text read.
- 40 runs per environment from 5 worlds; runs within a world are not independent.
- Coherence rests on 30 scenarios per model and a pass or fail criterion with no tolerance.
- The no-reasoning arms forbid written reasoning, so they are a lower bound on what a
  non-thinking model does when allowed to show its work.
- A preprint of one month's standing; no independent replication.
