# Sub-study S4: understanding models through small controlled experiments

**Status: DRAFT v0.1, 2027-01-01. Not approved as a whole.** The owner opened S4 on 2027-01-01
(brief verbatim in `docs/proposal/s4_v0.1.md`) and asked for a proposal of its scope. This file is
that proposal. Its first experiment, S4-E001, was asked for by name and ran before the rest was
approved, as S3's first engineering runs did.

## 1. Question

S1 to S3 ask what models can do with financial text. S4 asks **what is inside them and why they
answer as they do**: what a model represents, where, whether it uses it, and which systematic
distortions its answers carry. It is a standing line of small experiments rather than one study.
Each experiment asks one question, has a known or checkable answer, and runs in under a day on this
machine.

## 2. Strands

| Strand | Question | Typical tools | Models |
|---|---|---|---|
| S4-R Representations (the hidden space) | Is a quantity encoded in the activations, where, linearly, and is it used? | Linear probes with controls (untrained network, raw features, PCA), representation geometry (PCA, CKA), activation patching and steering | Toy models trained here; local open models already downloaded (Qwen3.5 0.8B to 9B, Gemma4-12B) |
| S4-B Behavioural bias | Do answers shift with things that should not matter? | Matched prompt pairs: order and position, anchors, number format and units, company or person names, framing and sentiment, recency, the model's own earlier answer | Local models and the roster models through the subscription (no API key) |
| S4-J Sensitivity (the Jacobian) | How does the output move when an input or a hidden state moves? | Input and hidden-state Jacobians, their spectra and low-rank structure, gradient attributions checked against ablation, local linearity | Toy and local open models (needs weights) |
| S4-T Known-answer tasks | Can a model learn to do inference whose exact answer we can compute? | Synthetic worlds with an oracle: hidden Markov regimes, Bayesian updating, autoregressive and switching processes | Toy models trained here |

The strands combine: a known-answer task (S4-T) gives ground truth for a probe (S4-R); a probe
direction gives a place to take a Jacobian (S4-J); a bias found in behaviour (S4-B) gives a target
to look for in the hidden space.

## 3. Links to S1 to S3

- **S1** (compressing small models): what distillation and pruning keep or remove inside the 0.8B,
  for example whether period and unit information is linearly readable before and after training.
- **S2** (replay without look-ahead): whether memory of a company or quarter shows in hidden states
  before it shows in answers.
- **S3** (the LLM as a probabilistic processor): whether a posterior the model states in words is
  also held in its activations, and whether its known biases (copies counted as independent, prior
  neglect) have a locus.

## 4. How S4 works

- **One experiment, one question.** Each gets an `S4-ENNN` entry with a pre-registration written
  before the run, a script `research/experiments/s4_eNNN_*.py`, run outputs under
  `s4/eNNN/` on the data drive, and a verdict.
- **Known answers first.** Synthetic tasks with an oracle come before claims about large models, so
  that a probe's accuracy can be read against the best any representation could do.
- **Controls every time.** A probe result is reported beside an untrained network of the same
  shape, raw-feature and PCA baselines, and the oracle ceiling. An intervention is reported beside a
  random direction of the same size.
- **Contamination.** Synthetic data is clean by construction. Experiments on real text follow the
  programme's rules 1 to 7 unchanged.
- **Machine limits.** Rule 16 (one MLX job at a time) holds; toy models train with PyTorch on the
  CPU so as not to compete with MLX jobs for Metal memory. No model download without the owner's
  word (rule 17).
- **Experiment numbers:** S4-E001, S4-E002 and on, three digits within the sub-study (owner,
  2027-01-01).

## 5. Experiments run

S4-E001 (S4-T with S4-R): a small Transformer trained to predict a hidden-regime time series, never
shown the regimes; linear probes for the regime on each layer against raw-feature, PCA,
untrained-network and oracle references on unseen sequences; and interventions along the regime
directions. Run 2027-01-01, ACCEPT WITH SCOPE LIMIT: the regime is read almost as well as the oracle
allows, but the intervention failed its specificity control (registry entry).

S4-E002 (S4-T): small students of three architectures, alone and distilled from a
Transformer. Run 2027-01-01, ACCEPT: structure and task decide what a small model holds, and
distillation helps across structures only when data is short.

S4-E003 (S4-R): candidate 0 below, activation swaps between matched pairs on S4-E001's models. Run
2027-01-01, MONITOR: the swap works and the dynamics follow, but the random-direction control missed
its limit on two of three models.

S4-E004 (S4-R): S4-E003 repeated on five new models with that control set properly. Run 2027-01-01,
ACCEPT: the forecaster uses the regime it holds.

S4-E005 (S4-T): can a network of a few MB, distilled from a local 12B model, check whether a one-line
market view names its object, says what will happen and can be settled, and whether a stated
condition would change it? Asked by the owner for a game. Run 2027-01-01, ACCEPT for the one judged
model (86.1% against Opus 5.6); the average of 12 was 82.7%.

S4-E006 (S4-T): the same task, more practice, five sizes from 29 KB to 774 KB. Run 2027-01-01, VOID:
the teacher scored 88.9% against a limit of 90%. All sizes scored 86 to 88%, so what the students
learn from limits them, not their size.

S4-E007 (S4-T): the same task with Opus 5.6 as the teacher and a harder exam. Run 2027-01-01, REJECT:
4 points better than S4-E006's students, but 86.9% at 118 KB where 90% was needed, and level with
n-gram statistics.

S4-E008 (S4-T): can a very small network choose which changes to a game character are worth testing,
with simulated fights as its only labels? Asked by the owner for a game. Run 2027-01-02, ACCEPT: as
good as the game's own search with about a seventh of the fights.

## 6. Candidates after it, for the owner to choose from

0. **S4-R a fair test of use, on S4-E001's models:** run as S4-E003 and confirmed in
   S4-E004. What remains open is how the regime is computed (paths between layers and heads).
1. **S4-B order and anchor bias in forecasts:** the S3 or EXP-0001 question asked with evidence
   reordered or an irrelevant number shown first; local models and Opus 5.5.
2. **S4-R period in the 0.8B:** is "which fiscal period a figure belongs to" linearly readable in
   Qwen3.5-0.8B before and after S1's distillation (S1's heading fix, EXP-0076)?
3. **S4-J regime Jacobian:** in S4-E001's model, the Jacobian of the predicted variance with
   respect to past inputs, and whether its low-rank directions match the probe directions.
4. **S4-R stated versus held probability:** a local model's stated probability on S3's Level 1
   worlds against a probe of its hidden states for the exact posterior.

## 7. Open decisions for the owner

1. Approve S4's scope and strands, or narrow them.
2. Whether S4 experiments may call roster models through the subscription (S4-B), and within what
   call budget.
3. Which of §6's candidates comes next.
