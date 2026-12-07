# Large Language Models Cannot Self-Correct Reasoning Yet

- **Citation:** Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu,
  Xinying Song and Denny Zhou (2024). ICLR 2024. arXiv 2310.01798; v1 of 3 October 2023, v2 of
  14 March 2024. Version read: v2.
- **Link:** https://arxiv.org/abs/2310.01798 (HTML read: https://arxiv.org/html/2310.01798v2)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v2 converted
  to plain text and read directly: abstract, sections 1 to 7, Tables 1 to 8. Appendix A (prompts
  and example outputs) not read. Figures 1 and 2 read through captions and the text describing
  them.

## Question
If a model can correct its own reasoning, why does it not give the corrected answer the first
time? The paper asks whether reported gains from self-correction, reflection and multi-agent
debate survive three checks: no oracle label, the same number of model responses for the
baseline, and an initial prompt as informative as the feedback prompt.

## Data
- GSM8K (1,319 test problems), CommonSenseQA (1,221 dev questions), HotpotQA (the 100 questions
  used by Reflexion, closed book, exact match), CommonGen-Hard (constrained generation, from the
  Self-Refine paper).
- Models: gpt-3.5-turbo-0613 and GPT-4 (accessed 2023-08-29) at temperature 1; gpt-4-1106-preview
  and Llama-2-70b-chat at temperature 0. GPT-3.5 on the full sets; the others on 200 sampled
  questions per set (100 for HotpotQA). Debate on the full GSM8K test set with gpt-3.5-turbo-0301.

## Method
- **Self-correction loop.** Answer; ask the model to review its answer and give feedback; answer
  again with the feedback. At most two rounds.
- **With oracle labels (as in the source papers RCI and Reflexion).** The ground-truth label
  decides when to stop: a correct answer is never revised.
- **Intrinsic.** No label; the model decides whether to keep its answer. Three feedback prompts
  are tried.
- **Matched number of responses.** Multi-agent debate (3 agents, 2 rounds, the source paper's
  prompts) against self-consistency (majority vote) with the same number of sampled responses.
- **Matched prompt information.** For constrained generation, the requirement that appears only
  in the source paper's feedback prompt is moved into the initial instruction.

## Outcome variable and horizon
Accuracy (exact match for HotpotQA); concept coverage for CommonGen-Hard. No horizon.

## Result
Empirical findings.

- **With oracle labels self-correction "works" (Table 2).** GPT-3.5: GSM8K 75.9 to 84.3,
  CommonSenseQA 75.8 to 89.7, HotpotQA 26.0 to 29.0. GPT-4: 95.5 to 97.5, 82.0 to 85.5, 49.0 to
  59.0. The label stops correct answers from being changed, so this is an oracle's performance.
- **Without labels it lowers accuracy (Tables 3 and 4), at 3 and 5 calls instead of 1.**
  GPT-3.5: GSM8K 75.9, 75.1, 74.7; CommonSenseQA 75.8, 38.1, 41.8; HotpotQA 26.0, 25.0, 25.0.
  GPT-4: GSM8K 95.5, 91.5, 89.0; CommonSenseQA 82.0, 79.5, 80.0; HotpotQA 49.0, 49.0, 43.0.
  GPT-4-Turbo: GSM8K 91.5, 88.0, 90.0; CommonSenseQA 84.0, 81.5, 83.0. Llama-2: GSM8K 62.0,
  43.5, 36.5; CommonSenseQA 64.0, 37.5, 36.5.
- **No feedback wording fixed it (Tables 5 and 6).** The best of three prompts for GPT-4-Turbo
  ends at 91.0 and 83.5 against 91.5 and 84.0 with one call.
- **Why.** After two rounds GPT-3.5 keeps its GSM8K answer 74.7% of the time; when it changes,
  correct to incorrect is more common than the reverse. The authors' reading: the model cannot
  judge the correctness of its own reasoning, and a review prompt is an extra prompt that can
  pull a good first answer away.
- **Debate against self-consistency at equal responses (Table 7, GSM8K, GPT-3.5).** One response
  76.7. Self-consistency with 3, 6 and 9 responses: 82.5, 85.3, 88.2. Debate after round 1 (6
  responses) 83.2 and after round 2 (9 responses) 83.0. At 9 responses debate is 5.2 points
  below a majority vote. The authors: debate's gain is consistency across samples, with the vote
  done by a model instead of by counting.
- **The initial prompt can hold what the feedback adds (Table 8, CommonGen-Hard, concept
  coverage).** Source paper: 44.0 to 67.0 with self-correction at 7 calls. Replication: 53.0 to
  61.1. With "include ALL of the above concepts" added to the first instruction: 81.8 in one
  call; applying self-correction on top lowers it to 75.1.
- **Authors' guidance (convention).** Use external feedback when it is valid (code execution,
  tools, trained verifiers); compare against baselines of equal inference cost, including
  self-consistency; put equal effort into the initial prompt and the correction prompts.

## Look-ahead and memorisation
Not addressed as contamination: the benchmarks are public and predate the models. The paper's
contribution is a different leak, the use of the test item's own label to decide when to stop
revising, which it shows accounts for the published gains of two methods.

## What it settles for us
- **RQ3 question 4 (is reflection new knowledge, error correction or more computation?):
  partly answered for the no-feedback case.** Reflection without external feedback is not error
  correction: it lowers accuracy at three to five times the calls. Where earlier papers showed
  gains, they came from label information or from instructions first introduced in the feedback
  prompt. Supports S3's requirement that reflection arms use outcomes from development data
  only, and that every reflection arm has an instruction-matched control.
- **RQ3 question 5 (do complex workflows win at equal cost?): contradicted for debate.** A
  majority vote over the same number of samples beat debate by 2.1 points at 6 responses and 5.2
  at 9. Supports arm J as the compute-matched comparator for every multi-call arm, and supports
  not building a multi-agent arm in the pilot (as the brief already says).
- **Three audit questions for any gain in S3,** taken from the paper's three checks: (a) did
  any label or outcome of the evaluated item reach the model before its final answer; (b) what
  does a plain average over the same number of calls score; (c) what does the baseline score
  when the content of the learned text is placed in the first instruction.
- **Open.** Probabilistic forecasts: these are tasks with one right answer and a majority vote.
  Whether a review step moves stated probabilities systematically (level or extremity) is not
  tested here; `kacholia`'s thesis result in the stream synthesis is the nearest evidence.

## Limits
- 2023 models; the strongest is GPT-4-Turbo, and no reasoning-mode model is tested.
- Reasoning and multiple-choice tasks; the authors note that self-correction for style or safety
  can work, since models judge those properties better.
- Samples of 200 (100 for HotpotQA) for three of four models; no intervals.
- Debate is one protocol on one dataset with one model.
