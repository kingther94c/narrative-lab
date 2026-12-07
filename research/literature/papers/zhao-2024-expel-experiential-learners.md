# ExpeL: LLM Agents Are Experiential Learners

- **Citation:** Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu and Gao Huang
  (2024). AAAI-24 per the arXiv comments field. arXiv 2308.10144; v1 of 20 August 2023, v3 of 20
  December 2024. Version read: v3.
- **Link:** https://arxiv.org/abs/2308.10144 (HTML read: https://arxiv.org/html/2308.10144v3)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v3 converted
  to plain text and read directly: abstract, sections 4 to 6, Tables 1 to 3, and appendices C,
  D, E and J (Tables 5 and 6). Not read: sections 1 to 3, appendices A, B, F to I. The main
  result is a bar chart (Figure 5); numbers below are those the text and tables state, so the
  full system's WebShop success rate is missing.

## Question
Can an agent learn across tasks with no weight update, by collecting its own trajectories on
training tasks and then using them in two ways: retrieving similar successful trajectories as
examples, and distilling written "insights" from successes and failures? Which of the two
carries the gain, and do insights transfer to a different task?

## Data
- HotpotQA (100 questions, Wikipedia search tool), ALFWorld (134 household tasks), WebShop (100
  shopping tasks), FEVER (fact verification, transfer target). The same task sets as ReAct and
  Reflexion.
- "Four-fold validation": train on one half and evaluate on the other, and the reverse; mean
  and standard error over folds.
- Models: gpt-3.5-turbo-0613 acts and reflects; gpt-4-0613 writes the insights. Temperature 0.
  Experiments run July to August 2023.

## Method
- **Gathering experience.** On each training task the agent tries with ReAct; on failure it
  reflects (Reflexion) and retries, up to 3 retries. Every trajectory goes into a pool. Success
  is judged by the environment (exact match against the gold answer for HotpotQA).
- **Insights (distilled rules).** A stronger model is shown a failed and a successful trajectory
  of the same task, or a list of up to 8 successes from different tasks, and edits a running
  list of insights with four operations: ADD, EDIT, UPVOTE, DOWNVOTE. A new insight starts with
  a count of two and is removed at zero.
- **Retrieval (raw cases).** At test time the k most similar successful trajectories (by task
  embedding) replace the fixed few-shot examples (k = 6 for HotpotQA, 2 elsewhere).
- **Test.** One attempt per held-out task with all insights in the prompt plus the retrieved
  trajectories. Variants: insights only; retrieval only.
- **Transfer.** HotpotQA insights rewritten for FEVER by gpt-4 with a few FEVER examples, no
  FEVER experience pool.

## Outcome variable and horizon
Task success rate (exact match, task completed, item with all attributes bought). No horizon.

## Result
Empirical findings; gpt-3.5-turbo as the acting model throughout.

- **Main effect (Table 3 and text).** HotpotQA: ReAct 28.0 (s.e. 1.4), ExpeL 39.0 (1.7).
  ALFWorld: ReAct 40.0 (0.3), ExpeL 59.0 (0.3). WebShop mean reward: 0.665 against 0.701.
- **Raw cases against distilled rules depends on the task.** Insights only against retrieval
  only: HotpotQA 36 against 31; ALFWorld 50 against 55; WebShop 37 against 38. The authors:
  question answering needs general guidelines, while ALFWorld needs specific action sequences
  that are "better derived from past experiential trajectories". Both together beat either.
- **Retrieval works through similarity, not through having examples (ALFWorld).** Similar
  successful trajectories 59.0; trajectories chosen by reasoning similarity 48.5; randomly
  sampled successful trajectories 42.5; fixed examples (ReAct) 40.0. The authors note that with
  a near-identical stored task the agent "only needs to closely imitate the successful
  trajectory".
- **Who writes the insights matters (HotpotQA).** gpt-4 insights 39.0; gpt-3.5-turbo insights
  32.0; insights written by hand after studying the agent's mistakes 32.0; ReAct 28.0.
- **Reflections make the insights worse.** Adding the agent's own reflections to the material
  the insights are distilled from: 29.0, against 39.0 without. The authors suspect hallucinated
  reflections.
- **Insights need experience.** Insights extracted only from the fixed few-shot examples gave
  "no advantage compared to the ReAct agent" (Figure 6; no number in the text).
- **Transfer (Table 1, FEVER).** Act 58 (0.0), ReAct 63 (0.4), transferred insights without
  task examples 65 (1.7), with a few task examples 70 (0.7).
- **Against retrying on the test task.** ExpeL in one attempt: HotpotQA 39 and ALFWorld 59;
  Reflexion after three retries on the same task: 40 and 54.
- **Tokens per trajectory (Table 6).** HotpotQA: ReAct 1,320; insights only 3,526; retrieval
  only 3,609; ExpeL 4,310. ALFWorld: 2,051; 2,790; 2,190; 2,857.

## Look-ahead and memorisation
Training and evaluation tasks are disjoint halves, and the test is a single attempt with no
feedback, so no label of an evaluated item reaches the agent. The training-side reflection loop
does use the environment's success signal, including exact match against gold answers. Public
benchmark contamination is not addressed.

## What it settles for us
- **Arms E, G and H in one design, with the answer "it depends on the task" (supports H4).**
  Distilled rules won where the task is reasoning over text (+8 against +3); retrieved cases won
  where the task is a fixed procedure (+15 against +10); the combination was best. The effect
  sizes, 8 to 19 points, are for a 2023 small model on deterministic tasks.
- **The case-retrieval gain is mostly near-duplicate lookup.** Random successful examples of the
  same kind added 2.5 points; similar ones 19. For S3 this is a warning about arms E and H in a
  synthetic environment: if development and holdout scenarios share generators, a retrieved case
  can be a near copy. Retrieval arms need a holdout whose scenarios are not neighbours of the
  development pool, and a random-retrieval control.
- **A confound to avoid.** Seven of the eleven HotpotQA points came with a stronger model
  writing the insights (39.0 against 32.0 with the acting model's own). S3 should have the same
  model write and read, as `zhang-2026-ace` does, or report both.
- **Raw reflections are a poor ingredient.** Feeding reflections into distillation cost 10
  points. Consistent with `huang-2024` on unreliable self-assessment and with the forecasting
  thesis in the stream synthesis. Supports building arm G from cases and outcomes, not from
  arm F's reflections.
- **A placebo already in the paper.** Insights written without experience did nothing, so the
  gain is not from having an insights section in the prompt. S3 should keep that arm.
- **Transfer exists across two neighbouring tasks with the same tool** (+2 without examples, +7
  with). Thin for H3: one pair of tasks, and the insights were rewritten by a stronger model.

## Limits
- gpt-3.5-turbo; 50 to 67 evaluation tasks per fold; standard errors over folds only.
- No token-matched control: the ExpeL prompt is two to three times longer than ReAct's.
- Deterministic success signals; nothing probabilistic.
- The insights-only and retrieval-only numbers are given in the text as whole percentages.
