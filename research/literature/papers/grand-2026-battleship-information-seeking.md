# Shoot First, Ask Questions Later? Building Rational Agents that Explore and Act Like People

- **Citation:** Gabriel Grand, Valerio Pepe, Jacob Andreas and Joshua B. Tenenbaum (2026). ICLR
  2026 per the arXiv comments field. arXiv 2510.20886; v1 of 23 October 2025, v2 of 6 March
  2026. Version read: v2.
- **Link:** https://arxiv.org/abs/2510.20886 (HTML read: https://arxiv.org/html/2510.20886v2)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v2 converted
  to plain text and read directly: abstract, sections 1 to 6, Table 1, and the captions of
  Tables 3 to 5. Not read: appendices A to E (human study details, the sequential Monte Carlo
  details, prompts, full result tables, the second game). Figures read through captions and the
  text describing them.

## Question
When an agent must choose between gathering information (asking a question) and acting on what
it knows, do language models behave like rational agents? And does computing the belief, the
value of a question and the ask-or-act decision in code, with the model only proposing
questions and translating them, do better than the model alone?

## Data
- **Collaborative Battleship.** An 8 by 8 board with hidden ships. A Captain sees a partial
  board and each turn either asks a yes/no question in natural language or shoots a tile, with
  at most 15 questions and 40 shots. A Spotter sees the whole board and answers yes or no.
- **Human data.** 42 participants in pairs, 126 full games on 18 boards; 931 questions with
  agreed gold answers (human answer accuracy 92.5%).
- **SpotterQA:** answer the 931 human questions, 15 models. **CaptainQA:** play the Captain, 54
  games per strategy (18 boards, 3 seeds), three models: Llama-4-Scout, GPT-4o, GPT-5. The
  Spotter is fixed to GPT-5 with reasoning and code.
- A second game, Guess Who?, replicates the main comparison.

## Method
- **Formal frame: Bayesian experimental design.** The hidden board is a random variable; the
  belief is a weighted set of sampled boards consistent with what has been seen, updated by
  sequential Monte Carlo. A question is translated into a Python function of the board, so its
  answer on every sampled board is computed, not guessed.
- **Noisy answers.** The Spotter is modelled as a binary symmetric channel with flip probability
  epsilon (0.1, set from GPT-5's measured answer accuracy). The expected information gain of a
  question has a closed form, H_b(epsilon + (1 - 2 epsilon) p) - H_b(epsilon), where p is the
  belief that the true answer is yes and H_b is binary entropy. Ceiling at epsilon = 0.1: 0.531
  bits.
- **Three code-side strategies, added one at a time to a model-only Captain.** Bayes-Q: the
  model proposes up to 10 candidate questions and code asks the one with the highest expected
  information gain. Bayes-M: code shoots the tile with the highest hit probability under the
  belief. Bayes-D: ask only if the discounted (0.95) expected hit probability after the best
  question exceeds the current best hit probability (one-step lookahead).
- **References.** Random shots; greedy shots from the prior with no questions; human players.

## Outcome variable and horizon
Targeting score (F1 over ship tiles), shots used, questions asked, expected information gain per
question, share of questions with zero information gain, and a board-matched win rate (fewest
shots to sink all ships). One game.

## Result
Empirical findings.

- **Answering: code beats reasoning in prose (15 models).** Translating the question to code
  raises answer accuracy by 13.2 points over direct answering; code with chain of thought by
  14.7 (Mann-Whitney p < 0.001). GPT-4.1 75.2 to 90.9; Claude 4 Opus 86.8 to 94.4. Models still
  drop on context-dependent questions (GPT-4o 72.8 to 60.4) where people do not (92.8 and 91.9).
- **Model-only Captains span near-random to human level.** Targeting F1: Llama-4-Scout 0.367,
  GPT-4o 0.450, GPT-5 0.716.
- **With belief, question choice and decision in code, weak models pass the strongest model.**
  Llama-4-Scout 0.367 to 0.764; GPT-4o 0.450 to 0.782. Both win 0.82 to 0.83 of matched games
  against humans and 0.67 against GPT-5 alone, at about 1% (Llama-4-Scout) and 35% (GPT-4o) of
  GPT-5's cost. Guess Who?: GPT-4o 0.617 to 0.900, Llama-4-Scout 0.300 to 0.724.
- **The strongest model gains nothing from the same help.** "GPT-5 itself does not
  significantly benefit from Bayesian question or move selection."
- **Weak models ask useless questions.** Share of questions with zero information gain:
  Llama-4-Scout 18.5%, GPT-4o 14.6%; with Bayes-Q 0.2% and 1.2%. Humans and GPT-5 rarely do.
  Bayes-Q raises information gain by up to 0.227 bits per question, 94.2% of the ceiling.
- **Better questions alone do not buy better outcomes.** Bayes-Q alone improves targeting by
  only 0.021 to 0.026 F1. The step that converts information into results is the code-side
  belief used to act (Bayes-M), which "explicitly marginalizes over the implications of each
  question".
- **When to stop asking.** Weak models spend all 15 questions at the start; humans and GPT-5
  ask about 8 and spread them through the game (8.0 to 8.2 against 14.1 to 14.9). The one-step
  lookahead rule moves weak models towards the human pattern. Among human pairs, asking more
  questions correlates with score (rho = 0.684).
- **Authors' limit.** The method needs a generative model of the hidden state from which
  consistent samples can be drawn, written by hand here; and a fixed noise rate, where people
  adapt to how reliable a partner is.

## Look-ahead and memorisation
Not applicable: boards are sampled, and the task is played, not recalled. The human questions
are new data. The models' prior exposure to Battleship strategy is not discussed and would
affect only the model-only baseline.

## What it settles for us
- **H5 (hybrid reasoning): supported, with its boundary stated.** When the hypothesis space can
  be sampled and the evidence can be translated into a function of the hidden state, belief
  kept in code beats belief kept in the model's prose by a wide margin for mid-tier models
  (+0.33 to +0.40 F1) and by nothing for the frontier model. Our reading for S3: on a
  commercial frontier model the hybrid arm may show little gain on easy structures, so the
  hybrid comparison needs tasks hard enough that the model alone is not at ceiling, and it
  should report the model-only gap to the code optimum first.
- **Where the gain sits.** Extraction (question to code) and posterior use (acting on the
  marginal) matter more than choosing the most informative question. For Phase 4, score
  acquisition and use separately: information gained per query, and loss given the information
  held.
- **H6 and Phase 4: reusable design.** (1) An environment where every query is a deterministic
  function of a latent state, so the value of any query is computable; (2) a noise channel on
  answers with a closed-form information gain; (3) baselines in increasing order: random,
  greedy without queries, model only, model proposes and code selects, code decides ask or act;
  (4) diagnostics: share of zero-gain queries, queries used against budget, timing of queries;
  (5) a myopic lookahead rule as the stopping reference. The greedy information-gain baseline
  in the brief's Phase 4 list is exactly Bayes-Q.
- **How LLMs fare against greedy information gain.** Mid-tier models fall far short and waste
  15 to 19% of queries; GPT-5 is near enough that selecting by information gain adds nothing
  significant. One game family; thin as a general statement.
- **Cost framing for section 5.4 of the brief.** A weak model with code-side inference beat
  the strong model at about one hundredth of the cost, which is the comparison "improvement per
  unit of cost" asks for.

## Limits
- Board games with a hand-written world model; real research questions do not come with a
  sampler for the hidden state.
- CaptainQA uses three models and 54 games per cell; the full code-side decision rule was not
  run with GPT-5 because of cost.
- Binary answers only; the query cost is a count, not a price that varies by source.
- The one-step lookahead is myopic by design; no optimal multi-step policy is computed.
