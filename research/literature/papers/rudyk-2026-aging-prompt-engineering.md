# Aging of Prompt Engineering Techniques Across LLM Versions

- **Citation:** Anastasiia Rudyk, Julian Oertel and Regina Hebig (2026). ICSME 2026 (accepted, per
  arXiv comments); arXiv 2608.24641 v1, 25 August 2026. Version read: v1.
- **Link:** https://arxiv.org/abs/2608.24641 (HTML read: https://arxiv.org/html/2608.24641v1)
- **Stream:** 16b, vintage replay
- **Verified against source:** yes, 2026-12-26. Abstract page and the HTML (sections IV to VI,
  Tables V to VIII) through a machine extraction; no PDF check. The extraction flagged that
  Table VI's caption says "rates" while its cells are counts out of 195.

## Question
Do prompt engineering techniques that helped one version of a model keep helping its successor?

## Data
Cleaned subset of CodePromptEval: 218 Python function-generation tasks (195 effective after 23
extraction failures), 19,620 generations, three runs per prompt and model. Three version pairs:
GPT-3.5-Turbo to GPT-4o; Qwen2 7B to Qwen2.5 7B Instruct; Mistral-7B-Instruct to Mistral-Large
(123B). No financial text.

## Method
Partial replication of Khojah et al. (2025). Five techniques (zero-shot, few-shot, chain of
thought, contrastive chain of thought, an adapted program of thought) on each model; gain of
each technique relative to zero-shot, compared between base model and successor. Descriptive
statistics only.

## Outcome variable and horizon
pass@1 to pass@3 functional correctness; no horizon.

## Result
- **Empirical finding.** Successor minus base, in the technique's gain over zero-shot (Table
  VII): Qwen few-shot +7.9, chain of thought +1.9, contrastive +11.5, program of thought -2.3;
  Mistral +0.8, -13.8, +5.6, -12.1; GPT -7.4, -0.8, +1.1, +4.2.
- **Empirical finding.** Only contrastive chain of thought moves the same way in all three
  families. Few-shot's gain on GPT fell from about +10 to about +3 (our averages of Table VI);
  chain of thought and program of thought on Mistral, and program of thought on Qwen, change
  sign between versions (our reading of Table VI averages).
- **Hypothesis (authors).** Newer GPT models gain little from structured prompting because the
  scaffold is "built in"; ageing is family-dependent.
- No rank correlation, no tests, no intervals; the authors concede "limited statistical power".

## Look-ahead and memorisation
Partly addressed: models were chosen with stated cutoffs before the benchmark's source was
published (February 2024), with cutoffs taken from vendors or community discussion; the authors
"cannot rule out data leakage completely". No contamination test.

## What it settles for us
- **Empirical finding (weak).** The effect of a prompt technique measured on one version does not
  reliably carry its sign to the next version of the same family; one of four techniques kept
  its direction in all three pairs. Gains that compensate a weakness of the older model shrink.
- For S2: an intervention found on the older vintage needs confirmation on the frontier model;
  expect the gains to shrink, and expect the ones that work by supplying information (inputs,
  facts) to transfer better than those that work by shaping reasoning (our hypothesis, not
  tested in this paper).

## Limits
- Code generation, three runs per cell, no inference; pairs differ in size as well as version
  (Mistral 7B to 123B).
- Inconsistent table captions in the version read.
