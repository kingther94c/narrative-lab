# Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models

- **Citation:** Qizheng Zhang, Changran Hu, Shubhangi Upasani, Boyuan Ma, Fenglu Hong, Vamsidhar
  Kamanuru, Jay Rainton, Chen Wu, Mengmeng Ji, Hanchen Li, Urmish Thakker, James Zou and Kunle
  Olukotun (2026). ICLR 2026 per the arXiv comments field. arXiv 2510.04618; v1 of 6 October
  2025, v3 of 29 March 2026. Version read: v3.
- **Link:** https://arxiv.org/abs/2510.04618 (HTML read: https://arxiv.org/html/2510.04618v3)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v3 converted
  to plain text and read directly: abstract, sections 2 to 5, Tables 1 to 4, and appendices A.1
  (Tables 5 to 9), A.2, A.4 and A.5. Not read: section 1 beyond its summary, appendices A.3, A.6,
  B to F. A text search of the page found no seed counts, intervals or test-set sizes.

## Question
Methods that adapt an LLM by rewriting its context (prompts, memories, playbooks) tend to shrink
the context into short generic instructions, and to lose detail when a model rewrites the whole
context at each step. Does a context that grows by small itemised additions do better, offline
(built on training data) and online (built during the test stream)?

## Data
- AppWorld, an agent benchmark (API use, code, environment interaction), with test-normal and
  test-challenge splits.
- Two financial tasks built on XBRL filings: FiNER (tag tokens with one of 139 entity types) and
  Formula (numerical reasoning with financial concepts). Also DDXPlus (medical) and BIRD-SQL.
- "All datasets follow the original train/validation/test splits." Sizes are not given in the
  text read.
- Models: DeepSeek-V3.1 (non-thinking mode) throughout the main tables; GPT-OSS-120B, GPT-5.1
  and Llama-3.3-70B-Instruct in the appendix.

## Method
- **ACE.** Three roles played by the same model: a Generator solves the task with the current
  playbook and marks which entries helped or misled; a Reflector writes lessons from the
  trajectory (up to 5 refinement rounds); a Curator turns them into small "delta" entries.
  Entries are itemised bullets with identifiers and helpful/harmful counters, merged by
  non-LLM code and de-duplicated by embedding similarity. Nothing is rewritten wholesale.
- **Offline:** the playbook is built on the training split (up to 5 epochs) and frozen for the
  test split. **Online:** on the test split itself, "the model first predicts with the current
  context, then updates its context based on that sample".
- **With and without ground-truth labels.** With labels, the Reflector sees the correct answer;
  without, it sees only execution feedback (for example whether code ran).
- **Baselines:** the base model; in-context learning with as many training examples as fit;
  MIPROv2 and GEPA (prompt optimisers); Dynamic Cheatsheet in cumulative mode (online).
- **A control the authors state.** Generator, Reflector and Curator are the same model, "preventing
  knowledge transfer from a stronger Reflector or Curator to a weaker Generator".

## Outcome variable and horizon
Task and scenario goal completion on AppWorld; exact-match accuracy on FiNER and Formula. No
horizon.

## Result
Empirical findings. Single numbers per cell; no intervals.

- **AppWorld, DeepSeek-V3.1, average of four metrics (Table 1).** Base agent 42.4. Offline with
  labels: examples in context 46.0, GEPA 46.4, ACE 59.4. Offline without labels: ACE 57.2.
  Online without labels: Dynamic Cheatsheet 51.9, ACE 59.5.
- **Finance, DeepSeek-V3.1 (Table 2; FiNER, Formula, average).**

  | | Labels | FiNER | Formula | Average |
  |---|---|---|---|---|
  | Base model | | 70.7 | 67.5 | 69.1 |
  | Examples in context | yes | 72.3 | 67.0 | 69.6 |
  | MIPROv2 | yes | 72.4 | 69.5 | 70.9 |
  | GEPA | yes | 73.5 | 71.5 | 72.5 |
  | ACE, offline | yes | 78.3 | 85.5 | 81.9 |
  | ACE, offline | no | 71.1 | 83.0 | 77.1 |
  | Dynamic Cheatsheet, online | yes | 74.2 | 69.5 | 71.8 |
  | Dynamic Cheatsheet, online | no | 68.3 | 62.5 | 65.4 |
  | ACE, online | yes | 76.7 | 76.5 | 76.6 |
  | ACE, online | no | 67.3 | 78.5 | 72.9 |

- **Without reliable feedback, adaptation can go below the base model.** FiNER without labels:
  ACE online 67.3 and Dynamic Cheatsheet 68.3 against 70.7. The authors: "the constructed
  context can be polluted by spurious or misleading signals"; adaptation "depends critically on
  feedback quality".
- **A stronger model shows the same pattern with smaller gains (Tables 6 and 8, GPT-5.1).**
  Finance average: base 73.3; GEPA 73.8; ACE offline with labels 82.8, without 77.4; Dynamic
  Cheatsheet online without labels 69.5; ACE online without labels 77.1. AppWorld test-normal
  average: base 54.2; GEPA 56.2; ACE offline 60.2 and 61.3; ACE online 65.8.
- **Context collapse, observed (section 2.2, AppWorld, Dynamic Cheatsheet).** At adaptation step
  60 the context held 18,282 tokens and accuracy was 66.7; at the next step the model rewrote it
  to 122 tokens and accuracy fell to 57.1, below the 63.7 of no adaptation.
- **Incremental updates carry most of the gain (Table 18).** AppWorld test-normal average: base
  53.3; ACE with whole-context rewriting 56.9; ACE with incremental updates 70.3.
- **Noise in the reflections (Table 17, FiNER, offline).** A deliberately harmful reflection
  every 100, 50, 25, 10 or 5 steps: 78.2, 78.2, 77.8, 77.0, 76.1 (clean 78.3). Every step: 66.7,
  below the base 70.7.
- **Reflector strength matters little (Table 16).** FiNER 76.6, 78.3 and 78.5 with a weaker,
  the same and a stronger Reflector.
- **Cost.** Against GEPA on AppWorld: 82.3% less adaptation latency and 75.1% fewer rollouts
  (357 against 1,434). Against Dynamic Cheatsheet on FiNER: 91.5% less latency. The playbook
  makes the prompt longer; with prompt caching 91.8% of input tokens were served from cache.
- **Authors' limits.** Tasks that need a short instruction (they name HotpotQA) or a single rule
  (Game of 24) gain nothing from a long playbook.
- **Attribution.** "Brevity bias" is credited to Gao et al. (2025) on prompt optimisation for
  test generation; "context collapse" is this paper's term.

## Look-ahead and memorisation
Offline results use a playbook built on the training split and frozen, which keeps test items
out of the memory. Online results are prequential: each test item is predicted before it is
used, but the reported score is the average over a stream in which later items benefit from
earlier test items and, in the "labels" rows, from their answers. Whether the benchmarks are in
the models' training data is not addressed.

## What it settles for us
- **Feedback quality decides whether experience helps (arms E to H).** With correct answers the
  finance average gains 7.5 to 12.8 points across the two models and two modes; without them
  3.8 to 8.0, and FiNER goes below the base model online. In S3
  the feedback is a realised outcome that is right only on average, which sits nearer the
  "no reliable feedback" rows than the "labels" rows. Supports a low prior and a design in which
  the true posterior, available in the synthetic environment, is used to score lessons.
- **How to store distilled knowledge (arm G, H4).** Itemised entries with counters, appended
  and merged in code, never rewritten wholesale by the model. The collapse from 18,282 to 122
  tokens is the failure S3's "skill" arm must be built to avoid, and a reason to log the size of
  every memory version.
- **Examples in context did little where a playbook did much** (finance +0.5 against +12.8;
  AppWorld +3.6 against +17.0). Evidence, on a domain-knowledge task, that a distilled text can
  carry more than raw cases at equal access to the training set. Not a matched-token comparison.
- **Same model writes and reads.** A control S3 should copy, so that a memory arm does not
  import a stronger model's knowledge.
- **Online numbers are not holdout numbers.** S3's rule that the holdout never feeds the memory
  rules out the online protocol for confirmatory results.
- **Missing controls.** No token-matched filler, no shuffled-label memory, no pool resampling,
  no intervals, no test sizes. `jia-2026` shows what those controls can do to a result of this
  kind.

## Limits
- Classification, formula and agent tasks with a checkable answer; no probabilities, no
  stochastic outcomes.
- One run per cell, as far as the text read shows.
- The comparison with examples in context differs in tokens and in adaptation compute.
- The main model is a mid-size open model; the GPT-5.1 tables are in the appendix and smaller.
