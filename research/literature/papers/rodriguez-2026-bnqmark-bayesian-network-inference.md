# BNqMark: Bayesian-Network Inference in Large Language Models

- **Citation:** Fernando Rodriguez and Bojan Mihaljević (2026). Proceedings of the 13th
  International Conference on Probabilistic Graphical Models (PGM), Proceedings of Machine
  Learning Research 343:725-757. Version read: the proceedings PDF.
- **Link:** https://proceedings.mlr.press/v343/rodriguez26a.html (PDF:
  https://raw.githubusercontent.com/mlresearch/v343/main/assets/rodriguez26a/rodriguez26a.pdf)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The proceedings abstract page, and the PDF with
  its text extracted by macOS PDFKit. Read in full: pages 725 to 736 (sections 1 to 7, Tables 1
  to 3, limitations, data and code statement). Not read: appendices A to H (pages 740 to 757).
  Figures read through their captions; Figure 3's curves were not read.

## Question
When a discrete Bayesian network is fully specified, can current reasoning models compute an
exact conditional probability, either in their own reasoning or by writing code, and which
property of the problem makes them fail?

## Data
- **BNqMark-20**, a test-only set made by the authors' generator: 78 binary networks with 4 to 20
  variables, built to target treewidths of 2 to 12 (39 size-and-treewidth configurations, two
  sets of conditional probability tables each, sampled from a symmetric Dirichlet with
  concentration 1.0 or 0.5, so one set is near-uniform and one near-deterministic).
- 434 queries of the form P(Q = q | E = e), with one or two target variables and one or two
  evidence variables at graph distance 1, 2 or 3. A query is kept only if conditioning moves the
  answer by at least 0.1, so answering with the marginal is wrong by 0.1 or more.
- Ground truth by variable elimination in pgmpy. Each query carries its inference cost: induced
  width, total factor size and the number of scalar additions and multiplications.
- The tables are given as serialised text tables with headers V0, V1 and states s0, s1. The graph
  is not given; it has to be read off the table headers. No natural language, no worked examples,
  no mention of Bayesian networks.

## Method
- Nine models through OpenRouter at temperature 1.0 and the highest available reasoning effort:
  Claude Sonnet 4.6, DeepSeek V3.2-Speciale, Gemini 3.1 Pro, GLM-5, GPT-5.4, Grok 4.20, Kimi K2.5,
  MiniMax M2.7 and Qwen3-Max-Thinking.
- Two protocols on the same prompts. Raw reasoning: return a final line with the probability to
  three decimals. Code generation: write a Python program, run in a sandbox with pgmpy and
  pyAgrum available.
- Metrics: answerability (a valid, parseable answer); accuracy (absolute error at most 0.01, with
  unanswered queries counted as wrong); mean absolute error and relative error on answered
  queries only. Queries that do not fit a model's context are left out for that model.
- Pooled logistic regressions of answerability and accuracy on treewidth, total factor size,
  input tokens and network size (all standardised), with an intercept per model.

## Outcome variable and horizon
The conditional probability itself; not a forecasting task.

## Result
Empirical findings.

- **Accuracy, raw reasoning against code generation (Tables 1 and 2).**

  | Model | Raw: answered | Raw: accuracy | Raw: MAE (SD) | Code: answered | Code: accuracy |
  |---|---|---|---|---|---|
  | GPT-5.4 | 0.825 | 0.813 | 0.002 (0.013) | 0.882 | 0.876 |
  | Gemini 3.1 Pro | 0.908 | 0.789 | 0.012 (0.040) | 0.866 | 0.854 |
  | Grok 4.20 | 0.963 | 0.728 | 0.034 (0.083) | 0.846 | 0.820 |
  | Qwen3-Max-Thinking | 0.721 | 0.602 | 0.022 (0.072) | 0.821 | 0.754 |
  | Kimi K2.5 | 0.774 | 0.597 | 0.041 (0.097) | 0.828 | 0.749 |
  | GLM-5 | 0.770 | 0.578 | 0.044 (0.109) | 0.649 | 0.625 |
  | Claude Sonnet 4.6 | 0.525 | 0.522 | 0.001 (0.013) | 0.809 | 0.809 |
  | DeepSeek V3.2-Speciale | 0.501 | 0.461 | 0.013 (0.062) | 0.619 | 0.590 |
  | MiniMax M2.7 | 0.583 | 0.451 | 0.033 (0.097) | 0.612 | 0.562 |

- **Two different failure profiles.** Claude Sonnet 4.6 answers about half the queries without
  tools and is almost always right when it does (answered 0.525, accurate 0.522, MAE 0.001). Grok
  4.20 answers nearly everything (0.963) and is often numerically wrong (0.728).
- **Code helps every model**, by 0.05 (GLM-5) to 0.29 (Claude Sonnet 4.6) in accuracy; our
  subtraction from the two tables. With code, MAE on answered queries falls to 0.000 to 0.005 for
  five of the nine models. GPT-5.4's working programs all avoided the Bayesian-network libraries
  and were right 99.22% of the time. Code does not reach 100%: the remaining failures are missing
  or non-running code, output-format violations and malformed tables.
- **What makes a query hard.** Accuracy falls with treewidth and with total factor size. In the
  raw protocol the coefficient on total factor size is -5.389 against -0.908 for treewidth,
  -0.274 for input tokens and -0.021 for network size (N = 3,583; AUC 0.851). With code the two
  complexity terms are about equal (-0.984 and -1.009). Prompt length matters less than the
  amount of marginalisation.
- **Scale reached.** Without tools, two models answered a query that needs 13,083 scalar
  operations by variable elimination; with code, GPT-5.4 answered one that needs 68,687.
- **Threshold.** Tightening the tolerance from 0.01 to 0.001 barely changes accuracy (0.876 to
  0.862 for GPT-5.4 with code): answers are either right or clearly wrong.
- The authors report that the best models solve low-treewidth, low-factor-size queries "almost
  perfectly"; the per-cell heat maps are in appendices that were not read.

## Look-ahead and memorisation
Not discussed by the authors. The design gives some protection: networks and queries are drawn at
random, and the text has no real-world content. The 434 items are public on Hugging Face, so a
later model could have seen them; the generator can draw new ones.

## What it settles for us
- **Explicit-number Bayes is not where the headroom is for a thinking model on small problems.**
  The two best models are within 0.002 of the exact answer when they answer at all, and the best
  models are near-perfect on the low-complexity cells. In Experiment 01 a stated-numbers,
  few-variables cell should be kept as a positive control and a check of the pipeline, not as the
  main measurement (empirical finding; the transfer to our two-state signal problems is our
  reading).
- **The axis that creates difficulty is how much has to be marginalised**, not the number of
  variables shown or the length of the prompt. If Experiment 01 wants a graded difficulty in the
  stated-numbers family, vary the number of signals that must be combined and the dependence
  structure, and record the operation count per item.
- **Score answering and accuracy separately.** Counting a refusal or a truncated answer as wrong
  moved Claude Sonnet 4.6 from the most accurate model on answered queries to seventh of nine.
  S3 should report the share of valid answers, the error on valid answers and the combined
  score, and should set output limits generously for thinking models.
- **The tool arm (brief, group I) will mostly repair refusals and arithmetic at scale.** Expect a
  gain of 0.05 to 0.29 in accuracy on problems of this size and little on small ones. This
  supports comparing tools against thinking at matched difficulty (hypothesis for our tasks).
- **Reuse.** The generator (https://github.com/ferjorosa/bnqmark) and the items
  (https://huggingface.co/datasets/ferjorosa/bnqmark-20) are public. The GitHub API showed no
  licence on the repository on 2026-11-27; the data set's licence was not checked. Until that is
  settled, reuse the design, not the files.
- **Not covered, so still ours to build:** natural-language renderings; verbal probabilities;
  sources whose dependence must be recognised from a description; a process that must be learned
  from examples; sequential updating; any model on our roster (Claude Opus 5.5 and Sonnet 5.5).

## Limits
- Binary variables, at most 20 nodes, at most two evidence variables; only 6 of 434 answers are
  below 1%, so small probabilities are hardly tested.
- One reasoning setting (the highest); no arm without reasoning, so the paper cannot say what
  thinking adds.
- One run per query at temperature 1.0; no repeated sampling.
- Models are compared on different numbers of queries where context limits apply (310 to 434).
- The "almost perfectly" statement for easy cells rests on appendix figures not read here.
