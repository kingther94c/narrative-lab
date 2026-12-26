# Can language models forecast inductively?

- **Citation:** Liv G. d'Aliberti, Lillio Mok, Kate Sieck and Manoel Horta Ribeiro (2026).
  Accepted at ICLR 2027 per the arXiv page. arXiv 2612.33534 v1, 20 December 2026. Version read:
  v1, arXiv HTML.
- **Link:** https://arxiv.org/abs/2612.33534
- **Stream:** 16c, replay methods update (S2)
- **Verified against source:** yes, 2026-12-26, in part: the abstract page and the first
  100,000 of about 213,000 characters of the v1 HTML through a machine extraction (experiments
  1 to 4 and their main results). Appendix E.1 ("leakage controls") and the model roster tables
  were not read. No number was checked against the PDF.

## Question
Do language models recover and use the relation between evidence and outcome in judgemental
forecasting, and does training on families of such relations transfer to new settings?

## Data
- Synthetic: "Coin City", poll change = g x + noise (x news coverage, g a city's sensitivity,
  strong 0.90 or weak 0.25, noise sd 5); "Coin Harbor", a new domain (shipping bulletins, other
  scale); two causal structures (effect only while the input lasts; effect carried by a
  mediator).
- Real: Polymarket binary questions; 1,736 resolved questions for post-training; held-out sets
  of 1,024 and 318 questions with different events and templates; forecasts 30 days before
  resolution from the question and pre-forecast price history, no outside information.
- Models: hosted (Claude Opus 4.8, Opus 5, GPT-5.4, GPT-5.6, DeepSeek V4-Pro, Kimi K3, Gemini 3.6
  Flash) in context only; Qwen3 and Llama 3.1 open models post-trained.

## Method
- Experiments 1 and 2: in-context belief updating and relation recovery (frontier models).
- Experiment 3: RL with verifiable rewards (Dr. GRPO) on Coin City structure A for Qwen3-4B and
  8B; an "episode-matched" arm against a "population-prior" control with targets shuffled across
  episodes; tests under domain shift, structure shift, and both.
- Experiment 4: post-training on 1,736 real Polymarket questions (300 rounds, seeds 42 to 44),
  tested on held-out real questions.

## Outcome variable and horizon
MAE in the synthetic worlds; Brier on Polymarket questions 30 days ahead.

## Result
- **Empirical finding.** Synthetic-to-synthetic transfer: under domain shift the episode-matched
  model beat the shuffled-target control by 0.11 MAE (base 7.30 to 2.00 for the control itself);
  under domain plus structure shift an advantage of 0.126 [0.018, 0.242] over eight seeds; under
  structure shift alone little advantage.
- **Empirical finding.** Real-to-real transfer by training shrinks with model strength: Brier on
  318 held-out markets Qwen3-1.7B 0.225 to 0.125, Qwen3-8B 0.137 to 0.129, Qwen3-32B 0.1265 to
  0.1266; untrained frontier models 0.1266 to 0.1333. No intervals reported for these.
- **Empirical finding.** In context, frontier models used cues about which reference city
  resembled the target and beat OLS with 0 or 1 direct observations, even with arbitrary labels;
  a wrong cue sharply worsened forecasts until direct evidence accumulated.

## Look-ahead and memorisation
Synthetic worlds need none. For the real questions the paper refers to leakage controls in an
appendix not read; model cutoffs against question dates were not seen in the part read.

## What it settles for us
- **Verified fact.** No synthetic-to-real transfer test is reported in the part read: the real
  transfer (experiment 4) trains on real questions; the synthetic transfer stays synthetic.
- **Empirical finding, against a training route.** For models near the frontier, post-training
  on real resolved questions bought nothing (32B). S2's PM cannot be trained anyway.
- **Reusable.** The shuffled-target control ("population prior") is the right control for any
  S2 lesson learnt from replay: a lesson that helps equally when outcomes are shuffled across
  episodes carries base rates, not episode-specific skill.
- **Relevant to the composite and decoy designs.** A wrong cue about which reference case the
  target resembles misled frontier models until direct evidence accumulated (our reading: a
  decoy identity may misdirect only where the release itself is thin).

## Limits
Half the paper unread, including the leakage appendix; no intervals on the real-question Brier
table; open models for all training results.
