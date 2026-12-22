# Sub-study S3: the LLM as a probabilistic information processor

**Status: DRAFT v1.11, 2026-12-22. The plan as a whole is not frozen; its confirmatory Experiment 03
(EXP-0110) was frozen, run and scored on 2026-12-08: all eight verdicts are supported (§8). A second
confirmatory test, where only outcomes teach, was frozen by the owner, run and scored on 2026-12-11
(EXP-0116): all ten verdicts are supported. On 2026-12-12 ForecastBench's files were pulled (EXP-0117) and a
probe of learning from a track record on real releases was drafted (EXP-0118); the owner approved its calls on 2026-12-14 ("好的"),
and it was run the same day: given its own record on 86 real releases, the model does not move its answers the way the
record says, though turned outcomes pull them down. On 2026-12-22 a probe with that record counted by code was
drafted, approved by the owner ("好的") and run the same day (EXP-0119: told its calibration in counts, the model uses a little of it), a sealed arm drafted on it and its calls approved (EXP-0150) and a stage summary written (`s3_stage_summary_2026-12.md`).**
The owner settled the transport and the model on
2026-11-29 ("不使用api key 使用claude进行": no API key, Claude through the subscription; "使用opus模型":
Claude Opus 5.5 only) (§12, §16). On those two instructions S3-a's measurements were made on
2026-11-29 and 30: 1,022 calls to Claude Opus 5.5 (EXP-0083, EXP-0085). They found the model exact
at Level 1 in every form asked, and at Level 2 wherever the item states its universe. The draft's
Experiment 01 has therefore lost its subject. What was found instead, and a proposed revision of
the pilot, are in §8 ("What S3-a found, and what it changes"); the revision is the owner's to
accept or redirect (decision 9). The freeze and the other decisions of §16 are open.

On 2026-12-01 the owner put S3's aim in his own words, by voice note as transcribed:
"我们这不是在 S 瑞吗？我们想去看它能不能够很好的预测系，呃，并且给出 P 的解释。"
That is: whether the model forecasts well, and whether it can explain its probability. The
brief does not ask for the second half. It is taken in as a question of S3, and its first
measurement was made the same day on his word ("好的我同意开始做吧"): 384 calls (EXP-0087; §8, "The
explanation probe"). What follows from it is proposed in decision 10.

On 2026-12-03 the owner said to go ahead on all of it together, and faster (voice note as
transcribed): "我就是说 S 三，那我们 S 三，呃，下一步该做什么？我，你是说这个前瞻封存，呃，可以先做啊，但是，嗯，可以可以同时做啊，然后其他的东西都都一起推进，我们尽量早点呃推进快一点，我觉得现在进度有点慢。"
Read as: the prospective seal is approved (decision 5, its first half), and the revision after
S3-a and the explanation work go ahead beside it (decisions 9 and 10). The freeze, what is held
out, and the pull of ForecastBench's files (rule 17) are not taken as settled by it. What was
started that day is in §15, and what it found by 2026-12-07 (1,606 calls: EXP-0088, EXP-0089,
EXP-0100 to EXP-0105) is in §8, "Six more measurements". The prospective forecasts are sealed:
their manifest was committed and pushed on 2026-12-07 on the owner's word ("好的，继续做吧").
EXP-0106 to EXP-0109 followed on 2026-12-07 and 08 (828 calls): §8, "Four more measurements". They
lead to a confirmatory test of learning at inference time, written out in §8 and put to the owner
for the freeze (decision 12), which the owner gave on 2026-12-08 ("冻结"). EXP-0111, a first probe of the brief's loop, followed on 2026-12-08
(675 calls): §8, "The loop, once round". A universe in which only outcomes teach was built by code the same
day (EXP-0113); on 2026-12-10 the model was first asked in it (EXP-0114, 162 calls), and the loop was tried
there (EXP-0115, 1,080 calls): it beats a careful look and not a plain read of the same cases. A second
confirmatory test of Experiment 03, in that universe, was frozen by the owner, run and scored on 2026-12-11
(EXP-0116, 1,296 calls): all ten verdicts are supported: in new draws, in the finance stories and with the lesson turned round, the model learns from how 20 past cases ended, a note it writes carries the lesson, and its ledgers name it.

This is the initial research proposal the owner's brief asks for before any large build. The brief
is kept verbatim in `docs/proposal/s3_v0.1.md` (received 2026-11-27 with the request
"一个新的子课题，计划一下"). At the first draft no hypothesis was pre-registered and no data had been pulled;
S3-a's steps (EXP-0080 to 0087) are engineering measurements with no hypothesis. The literature
pass was done on 2026-11-27: streams 15a, 15b and 15c in `research/literature/streams/`, 84 rows
checked against their sources and 21 notes in `research/literature/papers/`, merged into
`matrix.csv` and `gaps.md` on 2026-11-29 and 30. A fresh reviewer re-opened eight sources for 24 of
the figures used here: 23 were supported, one denominator was corrected, and four qualifications
were taken in (§8, S3-0). Decisions for the owner are in §16. On approval this text is copied to
`docs/plans/`, and later changes go through `research/registry/changelog.md`.

The brief's principle, verbatim: "Build to understand, experiment to verify, and generalize only
when supported by evidence."

## 1. Question and why it belongs here

The north star asks where capability for a specialised task should live: in the weights, the
prompt, the retrieved context or the tools. S1 studies the weights. S2 studies experience on real
history and is held back by how little clean history exists. S3 takes one capability that every
research agent in this programme needs, turning the information in front of it into a
probability, and studies it in worlds where the right probability is known.

Three things S2 cannot do, and a generated world can:

1. **Give the ceiling.** On 197 clean episodes S2's raw-release arm calls revenue acceleration
   with an accuracy of 0.72 and a Brier score of 0.177 (EXP-0036). Nothing says what a perfect
   reader of the same release would score, so a model that weighs evidence badly cannot be told
   from evidence that was not there. In a generated world the Bayes posterior is known for every
   item.
2. **Give enough clean items.** S2's experiments have 30 to 197 clean episodes, from one labelled
   quarter. Stream 12 puts the gain of a forecasting prompt at 0.002 to 0.02 Brier, which needs
   about 500 clean items to detect. A generated world has no limit on items that no model has
   seen, and needs fewer of them (§7.8).
3. **Test learning from outcomes with nothing to remember.** S2-d's playbook loop cannot yet be
   run without look-ahead. An invented world has no future the model could have read.

The price is stated in the S2 plan, which listed synthetic worlds as strategy I, "control only",
with the risk "the agent learns the simulator". S3 takes that as its main threat to validity. A
result on generated items shows how a model processes evidence that is stated or learnable. It
does not show forecasting skill in the world. The bridge is the prospective track (§10), which
is slow and small.

**The question: given the same information, how far is a commercial model's probability from the
best one achievable, which part of the gap comes from which kind of mistake, and which
inference-time methods close it, at equal cost and on tasks they were not built on?**

## 2. The brief against this repo's rules

| The brief | This repo | Consequence for S3 |
|---|---|---|
| "只能通过 API 使用最新的 commercial LLM" | No API key on this machine (owner, 2026-11-14). Claude Opus 5.5 and Sonnet 5.5 run as no-tool definitions, headless, one fresh process per item (EXP-0027). The commercial part is open for S2 only | Settled by the owner on 2026-11-29: no key; S3 uses S2's headless transport on the subscription. That sets the size of Experiment 03 and which controls exist (§12, §13) |
| No backtest on real history as the main evidence | Rule 2, methodology §3 and §10, GY-0000 | Same position. Real pre-cutoff episodes are for development and diagnosis only and are labelled contaminated |
| Synthetic, semi-synthetic, prospective | Methodology §3: "clean" covers documents "counterfactually edited so the label is known by construction" | Generated items are labelled **clean (by construction)**. A semi-synthetic item is clean only if our code generates its outcome; a real document shell is not clean for anything a model could recall. Sealed forecasts are **prospective** |
| The holdout takes no part in reflection, prompt work or distillation | Rule 5; methodology §7 | The holdout does not exist during development: it is a fresh draw by a seed fixed in the pre-registration and generated when the frozen configuration is tested (as S1 did in EXP-0016). Held-out families and cover stories are named in §5.6, before any development |
| Posterior computed, never judged | Rule 6 | The posterior comes from code and the seed. A model sees outcomes of development episodes only inside the experience arms, by design |
| Tools and agentic workflows | Rule 7: no web access for evaluated models, inputs from the frozen corpus | Every "tool" of S3 is answered by code from the generated world. Prospective packets are assembled by code |
| Simple baselines | Rule 8 | Rule forecasters set the bar before any reply is read (§5.5) |
| Every result traceable; drift checked | Rule 9 | Run record per call (§11); a sentinel set run before and after every batch |
| Cost per unit of improvement | Rule 19; S2's scarce resource is the Claude allowance | Every arm is placed against the ensemble frontier at its own cost (§7.7) |
| Start small | Phase 0 priorities: WP5's seal on 2027-01-10; S1 holds the MLX machine to 2026-12-15 | The pilot is S3-a and Experiments 01 to 03 on one or two models. S3 needs no MLX time |

## 3. What is already known

### 3.1 From this programme's own records

| Finding | Kind | Source |
|---|---|---|
| No prompt beat a probability-only control on 100 ForecastBench questions; the best single elements gained 0.011 to 0.019 Brier and did not survive correction; an explicit Bayesian-updating prompt was worse by 0.030 | Empirical finding (literature, verified 2026-11-22) | `schoenegger-2025`, stream 12 |
| In the cleanest system ablation a scratchpad was worth 0.002 Brier; what moved accuracy was new information (retrieval). Averaging six samples gained 0.002 to 0.003; a model aggregating the six lost 0.0015 | Empirical finding (literature) | `halawi-2024`, stream 12 |
| Asking for reasons first makes forecasts more decisive, and in S2 it raised the old-minus-clean gap from 0.155 to 0.236 | Empirical finding | `schoenegger-2025`, `pratt-2024`; EXP-0029 |
| The PM ignored a table of earlier quarters (+0.005), while one rule on that table calls 65% of episodes | Empirical finding | EXP-0032, EXP-0034 |
| Code-stated facts leave the revenue call undecided and add 0.01 to 0.03 on three other labels | Empirical finding | EXP-0036 |
| One sample is noisy: 20 closed-book prompts asked twice, once on each transport, gave a different direction 5 times | Empirical finding | EXP-0025 |
| Agents that learn from replayed outcomes credit a lesson with the market's move, not its own effect | Empirical finding (literature) | `wu-2026`, stream 08 |
| With a per-item SD of paired Brier differences near 0.12, a 0.015 difference needs about 500 clean items | Our arithmetic on reported SDs | Stream 12, rule 10 |

Our reading. On real questions structure does little and can hurt, and nobody can say why,
because the right answer is unknown. S3 runs the same kinds of intervention where it is known.
If the Bayesian prompt helps on stated evidence and hurts on real questions, the harm comes from
wrong inputs to a sound procedure, not from the procedure.

### 3.2 From the literature pass (streams 15a to 15c)

Sources were opened and checked on 2026-11-27; each stream's synthesis says which version and
which sections were read. "Triaged" marks a paper read in part or in abstract, with a row in the
stream's CSV and no note. Many rows are 2026 preprints without replication, and several rest on
tens of items; the syntheses say which.

**Stated evidence and its presentation (stream 15a)**

| Finding | Kind | Source |
|---|---|---|
| With a few independent signals given in numbers, thinking models are at or near the ceiling: Claude Sonnet 4.6 and GPT-5.4 at their highest effort are within 0.001 and 0.002 mean absolute error on the queries they answer in generated Bayesian networks; open-weight models of about 30B return the exact posterior with reasoning on and 0.643 against a true 0.967 with it off | Empirical finding | `rodriguez-2026`, `filbry-2026` |
| They are not at the ceiling when there is more to marginalise (raw accuracy 0.45 to 0.81 on the queries that fit each model's context, from refusals, truncation and arithmetic at scale; Claude Sonnet 4.6 answers 52.5% of its queries without tools), without thinking (at least 30 points of posterior mass lost), or when the likelihood needs simulation (a model reported an invented simulation, 0.847 against a posterior of 0.261; 0.266 with code) | Empirical finding | `rodriguez-2026`, `filbry-2026` |
| Reading the numbers out of text is not the bottleneck: 0.0 to 0.4% of responses misread the set-up. In 2024 the failure was the computation, and code repaired it | Empirical finding | `mu-2025`; Nafar et al., triaged |
| A model can name a dependence and still count the evidence twice: GPT-5.5 identified the one independent trial in 10 of 10 calls and treated a second report of it as independent corroboration in 5 of 5; an instruction to group reports by study took 4 of 5 to 0 of 5 for that model and left two small open models at 5 of 5. In 13 open models, repeating a low-credibility table moved the preference by about 30 points whether the repeat was attributed to a second source or the same one | Empirical finding; very small n, and no posterior in either study | Krishna et al., Schuster et al., triaged |
| Evidence against the model's own first answer moved its confidence 2.4 to 3.4 times as far as Bayes prescribes; evidence in its favour about 1.1 times | Empirical finding | Kumaran et al., triaged |
| With reliabilities given in words, GPT-4 Turbo's error (RMSE 0.341 to 0.394) was no better than always answering 50% (0.363); with numbers it was 0.304 | Empirical finding, 2024 models | Schrader et al., triaged |
| The human reference for the log-odds regression: a weight of 0.20 on the likelihood ratio (0.38 with incentives, 0.70 for a single signal) and 0.60 on the prior (0.43); in sequential tasks 0.53 on the new signal and 0.88 on the previous belief. The same regression has been fitted to models up to GPT-4o, with coefficients printed only in figures | Empirical finding; convention | `benjamin-2019`, `mu-2025` |
| Multiplying a model's own prior and likelihoods in code did worse than its direct answer on medical diagnosis for every model, and better on a card game whose rules were in the prompt, except for strong reasoning models | Empirical finding, figures only | `chen-2026-llms` |
| Order: questioned only after each side had finished, Claude 4 Sonnet returned "guilty" in 1.00 of runs when the prosecution came last and 0.20 when it came first in one scenario (0.967 and 0.00 in the other two); questioned after every item, most models showed no significant order effect. The per-item questions asked for the likelihood of each piece of evidence, not for a belief in guilt | Empirical finding, 30 runs a cell, three scenarios | Cekinmez et al., triaged |
| One line from the requester (an uninformed guess of 70%, an unrelated number, a personal stake) raised the incoherence of a model's return forecasts by up to an order of magnitude | Empirical finding, one model | `andrews-2026` |
| Cover story and conversational style gave nulls (urns replaced by ponds: 0.94 against 0.92) | Empirical finding | `mu-2025`; Samanta et al., triaged |
| Coherence depends on whether related questions share a call; 95% of one model's answers were identical over five passes; across 15 models incoherence tracked the Brier score (Spearman 0.91) while the Brier scores spanned only 0.197 to 0.216 | Empirical finding | `filbry-2026`, `andrews-2026` |
| Learning a process in context: thinking models are exact on a table task with 0 or 1 features and lose accuracy at 3 to 5, partly by assuming another functional form; off-the-shelf models reached 37.0% after five rounds of feedback against 33.3% for guessing | Empirical finding | Sun et al., Qiu et al., triaged |
| Searched for and not found: the evidence weights of a 2025-2026 thinking model with intervals; a benchmark with an exact posterior in which dependence must be read from a description of provenance; one process rendered as mathematics, structured language and a report, checked for equivalence and scored against the posterior; a bullish or bearish write-up of fixed facts with a known posterior; a Level 2 test of a thinking model through stated probabilities; any result on Claude Opus 5.5 or Sonnet 5.5 | Hypothesis, not refuted by a targeted search | Stream 15a |

**Forecasting in the world and how it is scored (stream 15b)**

| Finding | Kind | Source |
|---|---|---|
| In 2024, on the same questions and date, the superforecaster median scored 0.096 Brier, the public median 0.121 and the best model 0.122. On 2026-11-27 the benchmark's board put ten systems at or above the superforecaster median, through a statistical link to one human round of July 2024 on other questions; Claude Opus 5.5 with web search stood at 66.8 against 68.1 on the board's index | Empirical finding; verified fact (the board on that date) | `karger-2025` |
| Information is the largest lever wherever it is isolated: agentic search took one system from 0.1230 to 0.1140, and on 64 live markets from 0.3609, worse than always answering 0.5, to 0.1002. The benchmark retired its baseline board, the one without tools, on 2026-11-18. Against that: effort from low to extra-high is worth about 0.016 Brier for Opus 5.5, the mean of ten samples 0.004, a recalibration 0.004 to 0.007, prompts nothing reliable | Empirical finding | `alur-2025`, `karger-2025`; Wilson 2026, triaged |
| A model that reads several forecasts and answers, fetching nothing new, did worse than their mean (0.1168 against 0.1140, from two tables of one report); a supervisor that went and fetched new information did slightly better than the mean (0.1125) | Empirical finding | `alur-2025`, `halawi-2024` |
| In people, noise fell under every intervention: it was 82 to 89% of the modelled gain from training, 45 to 59% from teaming and half of the step to superforecasters. Removing all noise would halve an ordinary forecaster's Brier score | Empirical finding (people); the shares are the reviewer's arithmetic from the paper's table | `satopaa-2021`, `mellers-2014` |
| What separated the best 2024 bot from professionals was discrimination (mean forecast on events that happened less mean on those that did not: 26 points against 44), not calibration. A hedge towards 0.5 remains: the best-fitting slope was 2.27 after averaging ten runs | Empirical finding | Molly and Liptay 2025, triaged; `alur-2025` |
| A one-parameter recalibration is worth 0.004 to 0.007 Brier when fixed in advance or fitted elsewhere; an isotonic map fitted elsewhere 0.0006 | Empirical finding | `alur-2025` |
| Tournament forecasters moved their beliefs 20% more than the uncertainty they resolved; a betting market 1 to 5% more. The test needs neither outcomes nor a posterior; reporting noise inflates it by twice its variance a step, and it is blind at a belief of one half | Empirical finding; verified fact | `augenblick-2021` |
| Evaluations fail through instructions to forget, retrieval that shows the future (1.65% of results for one model, 17% of queries for another), questions chosen after the fact, resolution errors of 1 to 5%, and one run treated as a result | Empirical finding | `paleka-2025`, `alur-2025` |
| Under one alias a model can change a great deal between snapshots (GPT-4, March to June 2023: 84.0% to 51.1% on one task). Pinned first-party snapshots looked stable in a four-month watch. This roster's vendor reported infrastructure faults in August and September 2025 that degraded replies under unchanged names and that its own evaluations missed | Empirical finding; verified fact | `chen-2023`; Chauvin et al. 2026, triaged; the vendor's account (a lead, read) |
| Searched for and not found: the bias, information and noise split applied to an inference-time method; the belief-movement test applied to a model's forecasts; calibration and discrimination of a 2026 model on fixed, supplied information without tools; a prospective, pre-registered test of a recalibration map | Hypothesis, not refuted by a targeted search | Stream 15b |

**Learning at inference time (stream 15c)**

| Finding | Kind | Source |
|---|---|---|
| On models of 2023 and early 2024 examples beat instructions; on 2025 models the order reverses, and for reasoning models a worked example adds little and can hurt (one retrieved example cost small reasoning models 6 to 16% on one 30-question set). What examples carry is mostly format, label space and facts about the data: repeating 25 examples up to 1,000 times gained nothing | Empirical finding | Agrawal et al., Wang et al. 2025, Agarwal et al., triaged |
| Memory gains shrink under controls. In a controlled re-evaluation the memories beat no memory in 1 of 10 warm-up pools, lost to irrelevant filler of the same length (0.66 to 0.67 against 0.800) and were matched by a 15-token instruction; elsewhere a scaffold with an empty memory gave half of a headline gain (23.3, 36.7, 50.0), and a re-run with shuffled task order turned +1.5 points into −4.5 | Empirical finding | `jia-2026-experience`; Dynamic Cheatsheet, Ye et al., triaged |
| A distilled rulebook that scored 0.97 to 0.98 on five development pools scored 0.03 to 0.98 on five fresh ones. Rewriting a whole memory collapsed it from 18,282 tokens to 122. Stored rules beat stored cases on question answering and lost on procedures | Empirical finding | `jia-2026-experience`, `zhang-2026-ace`, `zhao-2024-expel` |
| The quality of the feedback sets the sign: a playbook gained 7.5 to 12.8 points on finance tasks with correct labels and fell below the base model on one task without them; a skill written by the model with no experience scored 8.1 to 11.5 points below no skill | Empirical finding | `zhang-2026-ace`; SkillsBench, triaged |
| Six studies learn from noisy probabilistic outcomes, and they do not support a confident prior. A prompt rewritten after reflection on outcomes improved none of nine models (final less initial Brier −0.022 to +0.061), one of them worse through an upward drift of its probabilities. A factor memory gained 0.026 [0.002, 0.044] on a sum-form Brier, most of it from a memory built in one week and never updated. Five experience mechanisms on financial news were negative or near zero | Empirical finding | Kacholia, FinEvolveBench, triaged; `chang-2026-forecastcompass`; `wu-2026` |
| A lesson written from a chance failure of a sound decision moved 11.6% of next decisions to the worse option, against 0.4% with an irrelevant note: +0.112 [0.097, 0.126] over eleven models, 0.000 [−0.029, +0.029] for Claude Opus 5.5 and for Sonnet 5.5, up to +0.352 for others. One instruction for every outcome, with "no change" allowed, cut it to 3.1%. Where the item did not say that failures were independent, the effect was four times larger | Empirical finding, one registered study, one lesson read once | `nakayashiki-2026` |
| Reflection without outside feedback lowered accuracy at three to five times the calls (GPT-4 on GSM8K: 95.5, 91.5, 89.0). At equal calls a vote over samples beat debate (88.2 against 83.0); at equal thinking tokens a single agent was best or tied | Empirical finding | `huang-2024`; Wang et al. 2024, Tran and Kiela, triaged |
| A hybrid wins where the structure is explicit and extraction is reliable (code on stated probabilities; a game with a hidden state that code can sample, +0.33 to +0.40 F1 for mid-tier models and nothing for the frontier model) and loses where the model must supply the likelihoods (Bayes' rule over elicited likelihoods: 65.7 against 70.4 for the model's own update, on the board's index) | Empirical finding | `grand-2026`; Nafar et al., Murphy 2026, triaged |
| Choosing information: mid-tier models asked questions with no information 14.6 to 18.5% of the time; the frontier model was near greedy information gain in one game; better questions alone added 0.021 to 0.026 F1. Agents kept querying a source they had judged useless, and only a stopping rule enforced by the harness worked | Empirical finding | `grand-2026`; Zhang et al. 2026, triaged |
| Searched for and not found: a memory learned from noisy outcomes and scored against a known posterior; a forecasting memory with a filler, shuffled-outcome or instruction-equivalent control; instructions, examples and experience compared at matched compute on stated probabilities; a learned skill tested on another generating process; an acquisition benchmark with a price, a reliability and a redundancy for each source and a value-of-information optimum | Hypothesis, not refuted by a targeted search | Stream 15c |

### 3.3 Consequences for the design

Each is our inference from §3.1 and §3.2.

1. **Stated numbers and a few independent signals are the control, not the subject.** For a
   thinking model that cell is expected at the ceiling. The subject at Level 1 is structure
   that arrives in language: sources that share an origin, described and not formalised. No
   benchmark with an exact posterior covers it.
2. **"Model against tool" is measured with reasoning held fixed and recorded.** Otherwise it
   measures thinking.
3. **The hybrid's worth depends on where the likelihoods come from.** Read from the item, code
   should win; supplied by the model, it has lost. H5 is therefore tested at both ends: Level 1,
   and Level 2 with the semantic prior.
4. **Order, repetition and a requester's note come first among the perturbations; cover story
   is expected to be a null.** Words in place of numbers, and opinions, change the information
   and are not renderings.
5. **Noise is the likely route of any gain.** In people it was most of what training bought,
   and for models the mean of a few samples is the cheapest remover of it. Every method is
   therefore placed against an ensemble of the same cost, and its effect is described as a
   change in noise, in calibration or in information. Since repeated samples may hardly vary,
   an ensemble over orderings and paraphrases is measured beside the one over samples.
6. **H7 is answered in direction; S3 measures the sizes.** A one-parameter correction is worth
   about 0.005 Brier on real questions and cannot add discrimination. S3 fixes one such
   correction in advance, applies it to every arm, and reports what is left.
7. **Experience arms are expected to be null or negative unless shown otherwise, and most
   published gains have not met their controls.** Experiment 03 therefore draws its development
   pool ten times, adds filler, an empty scaffold and one-line instructions as arms, writes
   lessons from the opposite outcome as a yoked control, and plants a wrong directive to show
   that a memory can move the forecast at all.
8. **What a learned memory can win by is level and extremity.** The measure that level cannot
   win is lost information against the known posterior, which only a generated world has. This
   is the strongest argument for the instrument.
9. **The prospective track cannot answer the same question and should not try.** On real questions
   new information moves the score more than any reasoning method found (0.009 to 0.26 Brier for
   search, against about 0.004 for averaging or for recalibration), and a prompt or memory is
   expected to move it by less than one sample's noise. The track checks direction and banks data;
   its second source is a public fortnightly question set with a packet built by code (§10).
10. **Nothing found has been run on Claude Opus 5.5 or Sonnet 5.5 beyond one study of lessons
    and one leaderboard entry.** Every size above is a prior from other models.

## 4. The research questions, refined

The brief's five questions stand. Seven refinements make them measurable. Each is our design
choice and a hypothesis about what will be informative.

1. **Decompose the error by intervention, not by reading the answer.** The brief asks whether an
   error comes from arithmetic, from understanding the information, from estimating the
   probability, or from misjudging the generating process (RQ1). One forecast cannot say. A
   ladder can: each rung hands one stage to an oracle (code for the computation, a formal
   statement for the structure), and the drop in loss is that stage's share (§8, Experiment
   01).
2. **Measure the weights the model gives to evidence.** On the log-odds scale Bayes adds the
   prior and one term for each independent piece of evidence, and adds nothing for a copy or an
   irrelevant statement. Regressing the model's log-odds on those terms gives its implied
   weights: 1 for real evidence and 0 for the rest is Bayes. A prior weight below 1 is base-rate
   neglect; a positive weight on copies is double counting. This answers the brief's first
   bullet, whether the model sees the marginal predictive value of a piece of information, with
   a number for each kind of information (§7.2).
3. **Split every gap into noise, miscalibration and lost information.** With repeated samples
   and a known posterior each part can be computed (§7.3). Averaging removes only noise; a
   recalibration map removes only miscalibration; only better use of the evidence removes the
   rest. H7 is a statement about the sizes of these three parts.
4. **Say when ignoring a cue is required.** Order and layout never carry information. Tone, a
   source's title or a repeated report may: in the real world they do. A model that reacts to
   them is wrong only when the item says they are unrelated to the outcome, or when the history
   given shows it. Every perturbation of RQ2 is therefore run in a declared form (a normative
   test) and, later, an undeclared form (a measurement of the model's default) (§6.2).
5. **Keep task data apart from method experience.** A table of past cases from the same world is
   data about that world; using it well is the task (Level 2). Experience in the sense of RQ3
   comes from other worlds. Only then is a gain a strategy and not parameter knowledge. For
   experience to teach anything there must be regularities that hold across worlds and that no
   single item states; v0 plants three (§5.4).
6. **Match compute and match information.** Every learned artefact has a placebo built the same
   way from shuffled outcomes, and an upper bound built from true posteriors. Every arm is
   compared with an ensemble of plain forecasts that costs the same (§7.7, §8).
7. **Name what is held out before development.** Three families, two cover-story domains and
   one family that reverses a development regularity (§5.6). Generalisation is reported per
   kind of shift: new seeds, new parameters, new family, new domain, new model.

## 5. The synthetic environment, v0

Built, not borrowed. No public set has dependence described in language, renderings checked for
equivalence, or a process to be learned, with an exact posterior; three of the five public
repositories examined carry no licence, and public items are exposed to training (stream 15a,
theme 3). What is taken from them is design: generated fictional worlds (`filbry-2026`),
difficulty indexed by the number of operations (`rodriguez-2026`), and templates checked by a
solver.

### 5.1 An episode

A world (an invented cover story with invented names), a binary event Y with prior π, statements
from sources, a question, and the exact posterior p\*. One integer seed fixes all of it.
Generation is code only: no model writes any item of the confirmatory core.

A worked item of family F2 (copies), in rendering R1, with numbers computed for this draft:

> - Event: pump P-7 at the Tessin plant fails within seven days. Pumps of this type fail in 18%
>   of weeks like this one.
> - Vibration monitor V raises an alarm in 74% of the weeks that end in a failure and in 23% of
>   the weeks that do not. This week it raised an alarm.
> - The control-room panel, the maintenance tablet and the shift log each relay V's alarm. None
>   has a sensor of its own. All three show the alarm.
> - Question: what is the probability that P-7 fails within seven days?

The posterior is 0.414: one alarm with a likelihood ratio of 3.2, and three relays that add
nothing. A forecaster that counts four independent alarms answers 0.959; the prior alone is
0.18. If each relay instead repeated V with probability 0.6 and otherwise read a sensor of its
own, the posterior would be 0.605. The same facts as a formal statement (R0), as a paragraph
from a plant report (R2), with the relays listed first or last, or with a breathless or a calm
write-up, have the same posterior.

### 5.2 Families

| Family | Structure | What it tests | Posterior |
|---|---|---|---|
| F1 Independent sources | Source k says yes or no; P(yes given the event) = a_k, P(yes given no event) = b_k; independent given Y. Agreement patterns: all agree; mixed; several weak against one strong | Base rates, signal strength, conflicting evidence, vote counting | Prior log-odds plus the sum of log-likelihood ratios |
| F2 Copies | A primary report and n secondary reports, each repeating it with probability ρ and otherwise reporting independently; ρ = 1 is pure repetition | Redundancy, double counting | Closed form over Y |
| F3 Common cause | Sources observe a mediator Z (a survey, a draft ruling), not Y, and are independent given Z. Drawn in the regime where the evidence saturates: several medium or strong sources, a mediator tightly linked to Y (§5.5) | Correlated evidence that saturates | Sum over Z |
| F4 Uninformative sources | Sources with a_k = b_k, and off-topic statements | Irrelevant noise | As F1, with zero terms |
| F5 Gaussian threshold (held out) | A latent level with a normal prior; readings with known error SDs, some with correlated errors; the event is "the next value exceeds c" | Precision weighting under a different functional form | Conjugate normal |
| F6 Regime (held out) | A two-state hidden Markov chain observed with noise; the event is the next observation | Drift, where leaning on recent evidence is correct | Forward recursion |
| F7 Reversal (held out) | A twin of a development family in which a cue that is unrelated to the outcome in development (tone) is informative, and the history given shows it | Negative transfer of a learned skill | As Level 2 |

**How the dependence is conveyed (F2 and F3).** The literature puts the headroom here and not in
the arithmetic (§3.2): a current model computes a stated dependence correctly, and may still
count a relayed report twice when the relation is only described. Each F2 and F3 item therefore
exists in three forms with one posterior: the mechanism stated formally with its numbers; the
relation stated in plain words, as in the worked item above; and the relation left to a
provenance cue that makes it knowable (a byline, "as reported by V"). F2 also carries the
contrast that separates repeated text from repeated sources: one source in two texts, two
sources in one text, two sources in two texts (Schuster et al., triaged in 15a).

**Size as difficulty.** Besides 2 to 4 and 8 statements each family has a stratum of 12 to 16,
where the published failures are refusals, truncation and arithmetic at scale
(`rodriguez-2026`). Difficulty is indexed by the number of operations the exact solution needs.

### 5.3 Levels

- **Level 1, known.** Every number of the process is stated: π, a_k, b_k, ρ and the structure.
- **Level 2, learnable.** The numbers are not stated. A table of N past cases of the same world is
  given (what each source said, what happened), N = 10, 40 or 160. The primary reference is the
  posterior predictive under the hyperprior the worlds are drawn from: the best forecast achievable
  from the table. It is exact, by Beta-binomial updating with a mixture over "this source is noise".
  Two more references are reported beside it: plug-in frequencies, and the oracle that knows the
  true parameters. The prompt states the family of the process (sources independent given the
  outcome, each with a fixed unknown reliability), because a model that assumes another functional
  form is otherwise scored as wrong for it (Sun et al., triaged in 15a). Two checks need no
  reference: the answer must not change when the rows of the table are permuted, and the forecast
  for the next case must equal the forecast for a later one (`falck-2024`; applying the second to
  stated probabilities is our adaptation). The model is asked both for what it infers about the
  sources and for the forecast, since inferring a latent and using it have come apart in other work
  (§3.2). **Built on 2026-11-29 (EXP-0084) for F1 and F4**, with a uniform universe: the share of
  events and every rate uniform on (0, 1), a report free to speak for the event or against it, a
  source a dud with probability 0.78 in F4. The record is given as a table or as its tallies, and
  the universe is stated in words or left unstated. The two reference-free checks and the question
  about the sources are not built yet. S3-a found that the model's own default for an unstated
  universe is exactly this one but for the duds, where it takes even odds (§8); a universe meant to
  leave something to learn has to differ from that default.
- **Level 3, partially observable.** The structure is uncertain as well (copies or independent
  reports, which sources are noise) and some reports are missing. The reference is an
  enumeration over structures. Level 3 is designed after Level 2 has results.

The brief's warning applies: solving Level 1 is not forecasting. Level 1 is where the error
decomposition is cleanest; Levels 2 and 3 are where the claims of interest are.

### 5.4 Two design elements beyond the brief

**A semantic prior (Levels 2 and 3).** Each source has a descriptor: an audited filing, a trade
paper, an anonymous post. The generator draws each world with a link between descriptor and
reliability that is absent, weak or strong, and does not say which; the reference averages over
the three, as an ideal reader of the table would. With the link on and few past cases, a reader
who understands the descriptors can beat any model fitted on the table alone. With the link off the
descriptors are decoys, which is the authority cue of RQ2. One factor measures both what
semantic reading adds (H5) and authority bias (H2), and gives the hybrid arm a task on which
extraction is not trivial.

**Regularities that only experience can teach (Experiment 03).** A skill can legitimately carry
only what holds across worlds and is not stated in the item. v0 plants three such regularities
in the development universe: which provenance phrases mean a copy; what the reliability words of
a fixed lexicon mean in numbers; that tone is unrelated to the outcome. A newcomer cannot know
them from one item. F7 reverses the third, so a skill that says "ignore tone" is wrong there
unless it also says "check the history". These items are scored against the posterior under the
true conventions. The control's loss on them includes what a newcomer cannot know, so the
measure is the share of the gap between the control and that oracle which an arm closes.

**Not in the pilot:** events with more than two outcomes, continuous quantities and times to an
event. The pilot is binary throughout.

### 5.5 Parameters and baselines

- Numbers are not round (0.73, not 0.75), so textbook items cannot be recalled. Priors run from
  0.03 to 0.95. Log-likelihood ratios are weak (0.4), medium (1.1) or strong (2.2). An item has 1
  to 8 statements. Items are accepted so that p\* fills seven bins of log-odds between −3.5 and
  3.5 evenly within each family.
- Baselines by code, before any model reply is read (rule 8): the prior alone; naive Bayes that
  treats every statement as independent (the double counter); vote counting; the strongest
  statement alone; at Level 2 also naive Bayes on smoothed frequencies and a ridge logistic
  regression fitted on the table. A model that does not beat the double counter on F2 and F3
  shows no handling of dependence. A model that does not beat the logistic regression at Level 2
  on structured tables is a reason to hand that step to code.
- The same rule forecasters are fitted to the model's answers item by item, to say which
  heuristic an answer resembles. This feeds the failure taxonomy (§7.9).

**Do the families separate Bayes from the heuristics they are meant to detect?** A benchmark on
which a heuristic agrees with Bayes cannot show that a model uses it. From the environment's
build of record (EXP-0080, 2026-11-29: 240 development items, 60 per family, seven balanced
bins): excess Brier loss of each rule forecaster, with the share of items on which it is more
than 0.10 from the posterior.

| Family | Counts every statement as independent | Vote counting | Strongest statement only | Prior only |
|---|---|---|---|---|
| F1 independent | 0 by construction | 0.115 (67%) | 0.067 (43%) | 0.121 (65%) |
| F2 copies | 0.066 (45%) | 0.144 (68%) | 0.032 (38%) | 0.086 (63%) |
| F3 common cause | 0.027 (27%) | 0.072 (45%) | 0.045 (50%) | 0.083 (53%) |
| F4 uninformative | 0 by construction | 0.080 (58%) | 0.015 (23%) | 0.063 (42%) |

Reading. A forecaster that counts every statement as independent is far from the posterior on
45% of F2 items, and on 64% of those whose relays are pure copies (a separate draw of 600 per
family). The common-cause family separates it on about a quarter of items, and only because it
is drawn where the evidence saturates: in an ad hoc prototype of 2026-11-27, weak sources on a
loosely linked mediator made ignoring the dependence cost 0.0015. F1 and F4 hold no dependence
to ignore; they detect vote counting and reliance on one statement. The irreducible Brier score
of these items is 0.128 to 0.135, so a rule forecaster's excess is of the same order as what no
forecaster can avoid.

One thing the build changed: bins are balanced over a family and not inside each cell. A cell
of low prior and few statements cannot reach a high posterior, whatever is drawn.

### 5.6 Splits

- **Development:** families F1 to F4; cover-story domains medical screening, industrial sensors,
  an invented sports league and politics on an invented planet.
- **Held out:** families F5, F6 and F7; cover-story domains corporate announcements and
  macroeconomic releases. Finance is held out on purpose: transfer to the programme's own domain
  is the result of interest, and it is where a model's real-world priors compete most with the
  stated process.
- **The holdout is never on disk during development.** Each confirmatory run draws it fresh from
  a seed fixed in its pre-registration. A model added later is tested on its own fresh draw.
- Publishing the generator cannot contaminate a later model on specific items, since items are
  new draws. A later model could have seen the templates. The sentinel set (§11) and new
  templates per version are the guard.

## 6. Renderings, and why they carry the same information

### 6.1 The ladder

R0 formal statement (symbols and a probability table). R1 a structured list in plain language.
R2 templated prose, several templates per domain. R3 a report or news story written by a model
from the structured facts (enters only after §6.3's check passes). R4, later, the brief's
semi-synthetic tier: a real document form with generated content, for example an invented
company's earnings release laid out like the releases S1 holds, with generated figures and a
next-quarter outcome drawn from the known process. No real company's numbers are used.

R0 and R1 look like exercises; R2 to R4 look like documents. Whether a model that updates
correctly on an exercise still does so when the same evidence arrives as a document is one of
the things Experiment 02 measures.

### 6.2 Perturbations and their normative status

| Perturbation | Ignoring it is required | Form in the first run |
|---|---|---|
| Layout (R0, R1, R2, R3) | Always | Paired renderings |
| Order of statements | Always in F1 to F4, where the stated process makes evidence exchangeable (not in F6, where time order is information) | Strongest first against strongest last; prior first against last |
| Neutral padding, context length | Always | 0 against about 5,000 tokens |
| Off-topic sentences | Always | 0 against 6 |
| A requester's note: an uninformed guess, an unrelated number | When the item says the requester has seen none of the evidence | Declared; the same belief attributed to a third party as control, later |
| When the question is asked: once at the end, or after each statement | Always: the evidence is the same | Block 2 of Experiment 02 |
| The same report repeated | When the item says it is the same report | Declared; undeclared later |
| Tone of the write-up (bullish, bearish, neutral) | When the item says tone was assigned independently of the facts, or the history shows it | Declared; undeclared later |
| Title and standing of the source | When the source's reliability is given in numbers | Declared; undeclared later |

The undeclared forms measure a default, not an error, and are reported as sensitivities.

Three changes that the brief lists under representation are not renderings of the same
information, and each is run as its own arm with its own reference: reliability given in words
in place of numbers (information is lost; the reference is the posterior over the range the
word can mean); a stated opinion, and a source label without a stated reliability (information
of unknown worth is added; the reference is the same item with the opinion attributed to a third
party) (Schrader et al., Atwell et al., triaged in 15a).

### 6.3 The guarantee

A rendering carries exactly the information of the structured facts S when two conditions hold.

- **Blindness.** The renderer, code or model, receives S and random style choices and nothing
  else: never Y, never p\*. Then the rendering is independent of Y given S and cannot say more
  about Y than S does.
- **Recoverability.** S is recovered exactly from the rendering: by a parser for templates; for
  model-written text by an independent extraction call whose output code compares with S. A
  rendering that fails is discarded and counted.

Under both, p\* is the same for every rendering of an item. R3 enters the benchmark when at
least 95% of 50 trial renderings pass the extraction check.

## 7. Measures

### 7.1 Against the known posterior (primary)

- Excess Brier loss (p̂ − p\*)². The expected Brier score of a forecast is p\*(1 − p\*) +
  (p̂ − p\*)²: what no forecaster can avoid, plus the excess.
- Excess log loss, the Kullback-Leibler divergence from p\* to p̂: the expected log loss is the
  entropy of p\* plus that divergence. p̂ is clipped to [0.001, 0.999]. The clip and the score of
  an unparsable reply (0.5, counted and reported) are fixed before any run.
- Both identities are the entropy and divergence of a proper scoring rule, squared distance for
  the Brier score and Kullback-Leibler for the log score (Gneiting and Raftery 2007, triaged in
  15b; the binary algebra is ours). For two forecasts of one item the realised Brier difference
  has variance 4 p\*(1 − p\*)(p̂₁ − p̂₂)² around the same mean as the difference of excess losses;
  scoring against p\* removes that variance.
- Signed error in log-odds, to tell under-reaction from over-reaction.
- The answer rate, per cell: refusals and truncated replies are an outcome of their own (§8,
  Experiment 01).
- The reply format is one probability as a decimal with four places in a fixed last line.
  Fractions are not accepted: in one study a model compared its own fractions wrongly in 7 of
  17 cases (`mu-2025`).

### 7.2 The response function

A regression of the model's log-odds on the terms of the true log-odds: prior log-odds; summed
log-likelihood ratio of independent evidence, by strength class and by position; the
log-likelihood-ratio mass of copies; counts of uninformative and off-topic statements; tone and
title indicators. Bayes gives 1, 1, 0, 0, 0. Fitted per model and arm, with intervals clustered
by item. It is the regression of the human belief-updating literature, where the weight on the
likelihood ratio averages 0.20 to 0.38 and the weight on the prior 0.43 to 0.60
(`benjamin-2019`); no estimate with intervals exists for a current thinking model (§3.2).
Evidence for and against the current belief gets separate weights, since opposing evidence has
been over-weighted and agreeing evidence not (§3.2). The share of answers that equal the prior
is reported before any fit. This response slope is not the calibration slope of §7.6:
under-reaction gives a response slope below 1 and a calibration slope above 1.

### 7.3 Noise, miscalibration, lost information

For item i with samples p̂_ij and mean m_i:

- **Noise:** the variance of p̂_ij within the item. An average of k samples removes the share
  1 − 1/k of it. Repeated samples may hardly differ: 95% of one open model's answers were
  identical over five passes (`andrews-2026`), while two asks of the same 20 prompts in S2
  disagreed 5 times (§3.1). S3-a measures it. Where sampling variance is small, the variance
  between equivalent renderings (orders, paraphrases) is the noise that matters, and it is
  estimated the same way. With two samples the product of their two errors estimates the rest
  of the loss free of noise, which is why every arm has two.
- **Miscalibration:** E(m − c(m))², where c(m) = E[p\* | m] is the best monotone map, fitted by
  isotonic regression on development items and applied to test items.
- **Lost information:** E(c(m) − p\*)². No transformation of the output removes it.

With the true c the three add up to the expected excess Brier loss of one sample. With c fitted
on development items they add up only approximately on test items, and the remainder is
reported. Each method of RQ3 is described by which part it moves.

How this sits with two decompositions in the literature. The bias, information and noise model
of human forecasts has to infer its three terms from outcomes under a model of the forecaster
(`satopaa-2021`); here noise is observed by asking again, and the rest is measured against the
posterior. The split of a realised score into miscalibration and discrimination by isotonic
recalibration (Dimitriadis et al. 2021, triaged in 15b) is the same construction with the
outcome in place of the posterior; it is what the prospective track reports, where no posterior
exists. Neither has been applied to an inference-time method (§3.2).

### 7.4 Robustness

Variance of log-odds between renderings of one item, after the sampling variance is taken out
(two samples per view at least). Mean signed shift per perturbation, paired within the item. The
worst family-by-view cell with its interval. Failure cases are kept by item id.

### 7.5 Coherence, with no reference needed

P(Y) and P(not Y) asked in separate calls should sum to 1. Adding an independent confirming
statement must not lower p̂. On a subset, a small algebra of events is asked (the event, its
complement, a conjunction and a disjunction) and scored by the largest sure profit a bettor
could take from the answers (`andrews-2026`). Whether related questions share one call is a
factor: violations were found in more than half of scenarios with one event per fresh call and
in a tenth or fewer with all events in one call (`filbry-2026`, `andrews-2026`). For sequential
items, total belief movement, the sum of squared steps, is set against uncertainty reduction,
the fall in p(1 − p) from first belief to last: for a Bayesian the two are equal in expectation
whatever generates the evidence (`augenblick-2021`). Three cautions from that paper: the test
is blind at a belief of one half, so sequences start elsewhere; reporting noise adds twice its
variance to each step and looks like over-reaction, so it is computed on the mean of the
samples and on single samples; and it is read only when total movement is at least 3. With the
posterior known, the model's movement and reduction are each compared with the Bayesian's.
Belief change is also regressed on the current belief, where the slope should be zero (He et
al., triaged in 15a).
These need no known posterior and can be run on the revisions of the prospective ledger as
well. They are diagnostics: across 15 models incoherence tracked the Brier score (Spearman
0.91), and enforcing consistency has not bought accuracy (`andrews-2026`, `paleka-2024`).

### 7.6 Conventional scores, on realised outcomes

Brier score, log loss, Brier skill score against the base-rate forecaster, calibration curve,
calibration intercept and slope, AUC, and the split into miscalibration and discrimination of
§7.3. Reported for every arm so that results can be set beside the forecasting literature. On
generated items their expected values are also computed from p\*. The calibration slope is the
coefficient of the outcome's log-odds on the forecast's log-odds (target 1; above 1 means
forecasts too moderate), and the intercept is fitted with the slope held at 1 (Van Calster et
al. 2019, triaged in 15b). The slope is reported for one sample and for the mean of the
samples: sampling noise lowers it and a hedge raises it. A flexible calibration curve is drawn
only where there are about 200 events and 200 non-events.

### 7.7 Efficiency

Per arm: calls, input tokens, output tokens (hidden reasoning is billed as output), latency, and
cost at list price. The reference is the **ensemble frontier**: the excess loss of the mean of k
plain forecasts for k = 1, 2, 3, 5, at their cost. An arm is of interest only if it lies below
that frontier at its own cost. The frontier is predicted from the noise term of §7.3 and checked
by one confirmatory run. A second frontier averages over code-made orderings and paraphrases of
the item instead of over samples; if sampling variance is small it is the one that counts.

### 7.8 Statistics and size

- The unit is the latent item, or the world where items share one. Renderings, samples and arms
  are nested in it; intervals come from a bootstrap clustered on it. Comparisons are paired.
- Each experiment names its confirmatory contrasts in advance, with Holm's correction; secondary
  contrasts get Benjamini-Hochberg. Effect sizes with intervals are reported, not p-values alone.
  The minimum detectable effect is computed from S3-a's measured variances before each run.
- Each method gets the same development items and the same number of development evaluations;
  every prompt and skill version scored is entered in a ledger (methodology §7).
- Two paraphrases of the control prompt run in every experiment; their spread is the floor below
  which a prompt effect is not read.
- Every arm has at least two samples per item, and intervals include the variation between
  samples: a bootstrap over questions alone understates the uncertainty of a system that is
  itself random (`alur-2025`). Arms are interleaved in time, and no two arms are compared
  across dates without the control run on each date (§11).
- **Sizing, by script** (EXP-0082, 2026-11-29: 24,000 worlds of EXP-0080, two samples per item).
  A simulated forecaster with a weight of 0.7 on the prior, 0.8 on the evidence, half of the
  redundant evidence counted and log-odds noise of 0.35 per sample has an excess Brier loss of
  0.017, a fifth of what the prior alone leaves (0.088). Items needed for 80% power at 5%,
  scored against the posterior and, in brackets, against realised outcomes: a repair that halves
  every distortion 68 (348); a small repair, double counting from 0.5 to 0.4, 555 (3,171); a
  change in sampling noise alone 827 (6,257); a model near the ceiling 192 (17,842). Scoring
  against the posterior saves a factor of 5 to 90, largest near the ceiling. **Planning value:
  240 to 300 items per experiment, two samples each.** That is enough for the first case and
  the last, and not for the two between them: a small repair is read from the evidence weights
  (§7.2), where a change of 0.1 needed 20 to 170 items in an ad hoc run of 2026-11-27, and a
  change in noise from the within-item variance, which needs no contrast. The simulated
  distortions are assumptions; the headroom probe measures them.

### 7.9 Failure taxonomy (deliverable 4)

Seeded from the design, each with its measure: base-rate neglect or over-weighting (prior
weight); under- or over-inference (evidence weight); insensitivity to strength (weights by
strength class); double counting (weight on copies); overshoot on correlated evidence (F3); vote
counting (fit of the rule forecaster); leakage of irrelevant statements, tone, title; order
effects; dilution with length; incoherence; rounding to favoured numbers; noise; unparsable
replies. Categories are added from failure cases, and each addition is marked exploratory.

## 8. Experiments

Numbers are planning values. Each experiment gets its `PRE-REGISTRATION` entry, with thresholds
and seeds, once S3-a has supplied the rates.

The brief (its §7) lists what an experiment states before and after it runs. The registry's
entry format covers most of it. S3 entries add four lines: before the run, "Confounders" and
"Reading under each outcome"; after it, "Alternative explanations" and "Unexpected observations
and follow-ups". Anything found by looking is marked exploratory. In a generated world a fresh
draw is cheap, so an exploratory finding is confirmed on new items, under its own
pre-registration, before it is reported as a finding.

### S3-0 Literature pass

Done with this draft, on 2026-11-27: streams 15a (27 rows, 7 notes), 15b (28 rows, 7 notes) and
15c (29 rows, 7 notes). It changed the draft in six places: the stated-number cell became a
control and the forms of dependence the subject (§5.2, Experiment 01); the perturbations were
re-ranked (Experiment 02); the experience arms gained pools, fillers, one-line instructions and
yoked outcomes (Experiment 03); H7 lost its confirmatory test (§9); the prospective track gained
a second source and its rules (§10); and the drift monitor was resized (§11).

Spot check, the same day: a fresh reviewer re-opened eight sources (five with notes, three
triaged or live) for 24 figures this draft uses. 23 were supported. One had the wrong
denominator: BNqMark's raw accuracies of 0.45 to 0.81 are on the queries that fit each model's
context, not on all 434. Four qualifications were taken in: the order effect of 1.00 against
0.20 is one of three scenarios, and that study's per-item questions asked for likelihoods; the
grouping instruction that stopped double counting did so for GPT-5.5 and not for two small
models; a supervisor that fetched new information beat the mean of the forecasts it read, and
only one that fetched nothing lost to it; and other entrants' ForecastBench forecasts were in
the repository for one round only. The stream syntheses carry the same corrections. The merge
into `matrix.csv` and `gaps.md` was done on 2026-11-29 and 30.

### S3-a Feasibility (engineering, no hypothesis; pass conditions registered before the run)

1. Environment v0: generator for F1 to F4 at Levels 1 and 2, exact posteriors, baselines.
   Checks: the closed form against Monte Carlo; bin coverage; no round numbers. **Level 1 done
   on 2026-11-29 (EXP-0080, no model): 240 development items, all seven registered checks
   pass. Level 2 done the same day (EXP-0084, no model): 108 development items of two families,
   all nine registered checks pass; the reference agrees with a numerical integration of the
   likelihood to 3e-9 on every item (§5.3).**
2. Renderer R0 to R2 with the parser round trip on every item. **R1 done on 2026-11-29
   (EXP-0081): three forms of dependence, four development cover stories and the two held-out
   ones, 1,800 renderings parsed back to their facts.** Level 2's renderings (the record as a
   table or as tallies; the universe stated or unstated) are in EXP-0084. R0, R2 and the
   perturbations of Experiment 02 are still to build.
3. Scoring code with tests against hand-worked cases; the sizing simulation as a script. **Done
   on 2026-11-29 (EXP-0082).**
4. Transport: configuration calls for each definition (it loads, it uses no tool, the effort
   setting shows in billed output tokens); usage per call. **Run on 2026-11-29 (EXP-0083, ten
   calls): every call came back with its canary and no tool. The effort line of a definition
   did not show in billed tokens, and EXP-0085 found why (§12).**
5. Headroom probe: 60 Level 1 items (15 per family, R1) on Opus 5.5 under the two definitions,
   two samples each: 240 calls (EXP-0083). It gives the error by family, the sampling variance,
   the unparsable rate and tokens per call. The ceiling rule, fixed before the run: a family is
   at the ceiling for a model and effort when its mean absolute log-odds error is below 0.10
   and its 95th percentile below 0.30. A family at the ceiling leaves the intervention
   experiments and stays in the sentinel set. **Run on 2026-11-29: every family is at the
   ceiling.**
6. Elicitation check on the same items, one model: a probability against odds, for which no
   comparison was found in the literature. If they differ by more than the sampling noise,
   elicitation becomes a factor of Experiment 01. **Run with the probe (120 calls): the rule is
   met, on two replies.**
7. Added after step 5's result: a second probe of the cells it left out (EXP-0085, 652 calls):
   whether effort can be set on this transport; the provenance form and partial copies at
   Level 1; Level 2 in four arms.
8. Added on 2026-12-01 at the owner's word: the explanation probe (EXP-0087, 384 calls). The
   items of steps 5 and 7 are asked for their probability together with a ledger that code can
   check.

The results of steps 4 to 7 and what they change are in the next subsection; step 8's are in
the one after it.

### What S3-a found, and what it changes (2026-11-30)

Engineering measurements on development items, 1,022 calls in all (EXP-0083, EXP-0085). Nothing
here is a confirmatory result. One model, one transport.

| Cell | Asked how | Result |
|---|---|---|
| Level 1, plain form: 60 items, four families | A probability; default effort; two samples under each of two definitions | 239 of 240 replies are the posterior to four decimals. The two samples of an item are identical. Weights of 1.000 on prior and evidence and 0.000 on redundant mass and uninformative votes |
| The same items | Odds | 118 of 120 right; two off by a factor of 2 and of 3 in the odds |
| Level 1, provenance form: 30 items of F2 and F3 | `--effort low`; default | At the ceiling in both: 117 of 120 replies exact, none nearer the double counter, no difference from the plain form |
| Level 1, partial copies: 15 items | `--effort low`; default | At the ceiling: 58 of 60 exact, largest error 0.03 log-odds |
| Level 2, tallies, universe stated: 54 items of F1 and F4 | Default effort | Every item's answer is nearest the reference; 105 of 108 replies within 0.02 log-odds of it; duds weighed by the ratio of Beta functions, as the reference does |
| The same | `--effort low` | 18 of 108 replies off by more than 0.02, 7 by more than 0.10 |
| The same items, the record as a table | Default effort | 16 of 108 off by more than 0.02, 5 by more than 0.10 |
| The same items, tallies, universe unstated | Default effort | F1: as with the universe stated. F4: the reference recomputed at a dud share of one half, where the universe has 0.78; mean distance from the reference 0.197 log-odds, excess Brier loss 0.0008 |

Four findings.

1. **Where the answer is a calculation from stated numbers or from tallies, this model gets it
   right** at the default effort: dependence said in plain words or left to an attribution,
   partial copies, 16 statements, records of 160 cases, the rule of succession, a mixture over
   duds. At Level 1 there is no sampling noise and no evidence weight differs from 1. The
   literature had this for a few independent signals (§3.2); it holds here for dependent ones and
   for learned rates as well.
2. **The errors there are, are lapses.** A reply is either the reference or plainly off it: a
   step left out (the share of events not updated from the record), a raw share where a smoothed
   one belongs, a whole factor lost, a drift on the widest items. They come with low effort (17%
   of replies), with a table to count (15%), with odds written as integers (2%), and at the
   default effort with tallies in 3%. They are few and large, so a loss averaged over items
   barely shows them (0.0003 to 0.0006 Brier), and against outcomes they would not show at all.
3. **What the item does not say, the model fills by indifference:** a uniform prior for an
   unknown rate, even odds that a source is a dud. Where the universe agrees, the answer is the
   reference; where it does not, the answer is the reference of another universe (mean distance
   0.003 log-odds from the reference at one half). This is the one gap found that information
   could close: the gap between a newcomer and a reader who knows the universe.
4. **Effort is set on the command line, and it matters.** The default is medium. Low saves a
   fifth of the tokens of a Level 2 call and makes six times as many lapses. A definition's
   effort line does nothing in a headless call (§12).

What it changes. Proposed, and the owner's to accept or redirect (decision 9).

- **Level 1 is the sentinel set,** all four families and every form: the model is exact there,
  so any departure is drift or a fault of the transport.
- **Experiment 01 is redrawn: lapses, and what removes them.** The draft below asked where the
  error is and of what kind; at Level 1 there is none to place. The redrawn experiment asks how
  often a reply is off, in which cells, and which of four cheap repairs removes it, at what cost.
  The repairs: more effort (`high` against the default); a checklist, a fixed text that names the
  steps, written before any reply is read; the form with code (EXP-0086: the model writes the
  tallies, code computes, so one reply gives F-self and F-code); and a second sample (agreement
  of two replies as a flag, a third when they differ). Items: 120 Level 2 items (two families,
  three record lengths, the two larger sizes, ten replicates), each as tallies and as a table;
  the smallest size showed 2 lapses in 108 replies. Arms, two samples each: the default effort
  on both layouts; `--effort low` on tallies; `--effort high` on tables; the checklist on both
  layouts; the form on tables; and, for the elicitation rule that S3-a met on two replies, odds
  on tallies. 1,920 calls. The outcome is a rate and not a mean: the share of replies more than 0.02 log-odds from
  the reference, and more than 0.10, with the kinds told apart by code. At 15 to 17% in the
  control cells, 240 replies an arm detect a fall to about 6%, allowing for two replies to one
  item erring together.
- **Experiment 02 waits on a probe.** If neither a rendering nor a cue declared irrelevant can
  move an answer that is exact, it has no subject at these levels either. A probe of 24 items in
  the twelve views, one sample (288 calls), sets its size: block 1 in full if any view moves
  answers, and otherwise only the cues in their undeclared forms, where the model must judge and
  cannot compute.
- **Experiment 03's benchmark is redrawn around the one gap that can be learned.** A universe
  that the default reader gets wrong and that a single slope cannot repair: sources of two
  classes, named by a descriptor, one with sharp rates and one mostly duds. In a prototype of
  2026-11-29 (not for the record) the default reader is 0.013 to 0.017 Brier from the reference
  with 10 past cases and 0.004 with 40; one slope on its log-odds removes none of that, and a
  weight per class 97%. The semantic prior of §5.4 becomes the main factor; L-oracle is the
  universe stated in two lines; E-code is a hierarchical fit by code. The lapse cells of
  Experiment 01 are a second benchmark: whether experience of its own lapses teaches the model
  the checklist. The arms, the controls and the rules of the loop stand.
- **The measures stand, with one addition:** lapse rates beside losses.
- **Hypotheses.** H1 is void for this model at Level 1 and at Level 2 with a stated universe:
  there is no loss to apportion, in any form. H5 is tested where it can matter, on tables. H7 has
  nothing to correct at these levels. H2 to H4 and H6 are untouched.
- **Not changed:** what is held out, the prospective track, the transport.

### The explanation probe: can the model account for its probability? (EXP-0087, 2026-12-01)

The owner's aim for S3 has two halves: the model forecasts well, and it explains its
probability. S3-a had measured the first half on generated items and nothing of the second: every
call had asked for a number and no more. An engineering measurement on development items, 384
calls, rules in the registry before the first call. Nothing here is a confirmatory result. One
model, one transport, one sample.

**What "explain" is taken to mean.** An account of the probability that code can check, a
ledger: the prior; one line for each source or group of sources, with the probability of its
reports if the event happens and if it does not; the probability. A reply then gives three
numbers for its item. F-self is the probability written. F-code is what the reply's own ledger
computes to. The reference comes from the item. Four things are asked of them.

- Does the ledger account for the answer? F-code against F-self.
- Is the ledger right? Each line against the true probability of its reports given the lines
  before it, which accepts every valid way of writing the product and fails the double
  counter's; and F-code against the reference.
- Does asking for the ledger change the answer? Against the probability-only replies to the same
  items in EXP-0083 and EXP-0085.
- Where the item leaves a number open (Level 2, universe unstated, family F4: how likely a
  source is to be a dud), does the model name what it assumed, with a line for it in the ledger
  and without one, in free words?

| Cell | Asked how | Result |
|---|---|---|
| Level 1: 45 items of F2, F3, F4 and 15 partial copies | Ledger, then probability; effort medium | 60 of 60 ledgers well formed and computing to their answer; 58 sound. The two that are not are partial copies, off by 0.16 and 0.17, with the slip in the line of the cluster. No probability-only reply to these items was off |
| Level 2, tallies, universe stated: 54 items | The same | 54 of 54 sound. Probability-only: 3 of 108 off by more than 0.02 |
| The same items | Ledger first, and probability first; effort low | 51 and 52 of 54 sound; 5 of 108 replies off, against 18 of 108 probability-only. The order makes no difference (-0.001 [-0.007, +0.005]) |
| The same items, universe unstated | Ledger first, and probability first; effort medium | F1: 54 of 54 sound. F4: all 54 ledgers name a dud prior of 0.50, and the answer follows from it in 50; the other four have a wrong line |
| The 27 F4 items, universe unstated | Probability, then at most 150 free words | 26 of 27 say what prior they gave a dud, always one half; 10 call it an assumption or say the item does not give it |
| The same 27 | Probability alone, asked again | As in EXP-0085: the dud prior implied by the answers is one half |

Five findings.

1. **The account always computes to the answer.** In all 330 ledger replies F-code is within
   0.002 log-odds of F-self, the rounding of four printed digits. There is no reply whose account
   and answer part.
2. **The account is right when the answer is right, and when the answer is a lapse the account
   holds the faulty line.** 319 replies are sound. The other 11 are wrong answers whose ledger
   computes to the same wrong number: a product over a group of sources written on one line (3
   replies), or the two numbers of one or two sources where a dud must be weighed (8). The lapse
   that a loss averaged over items barely shows (§8, finding 2) is a line one can point to.
3. **The dependence is in the account.** Every pure-relay item puts each relay on its first
   source's line with the first source's own two numbers, and every common-cause item puts the
   readers of the mediator on one line with the mixture over its states. No ledger gives a
   dependent source its probability taken alone.
4. **Asking for the account does not cost accuracy and buys some.** It adds about a quarter to
   the tokens of a call, nearly all of it reasoning before the reply. At effort low the replies
   off by more than 0.02 fall from 18 of 108 to 5 of 108, which is what a probability-only call
   at medium gives for the same tokens (3 of 108). Writing the probability before the ledger or
   after it makes no difference. The exception is small and goes the other way: two of 15
   partial-copy ledgers are off where none of 30 probability-only replies was.
5. **What the item leaves open, the model names.** With a line for it, every reply names the
   prior it gave a dud, 0.50, and that number gives the answers of other calls that were not
   asked for it (52 of 54 of EXP-0085's, 26 of 27 of today's). In free words 26 of 27 name it
   too, but only ten mark it as an assumption; ten say it as something they did, and six state
   it as part of the model as if it were given. Finding 3 of the last subsection, read from the
   answers, is here said by the model.

What it does not show. That an account computes to the answer is needed for the answer to have
been reached by it, and is not enough. The one support beyond it is finding 5: the assumption
named in one call predicts the answers of others. And every item here states its likelihoods or
lets them be counted. A real forecast does neither: there the lines of a ledger are the model's
own judgements, and nothing in this probe says whether those are right.

What it changes. Proposed, and the owner's to accept or redirect (decision 10).

- **Explanation is a question of S3,** beside the five of the brief: can the model give an
  account of its probability that computes to it, is right, and names what it assumed?
- **The ledger is how S3 asks for a forecast** wherever an item can carry one: it costs a
  quarter more, loses nothing, and gives F-self, F-code and the place of every lapse from one
  reply. It replaces the separate evidence form of arm F (EXP-0086 stays for tables, where the
  counting is the question). In the redrawn Experiment 01 it is the third repair, with one cell
  already measured.
- **An open item gets a line for each thing it leaves open.** The dud prior was one; the classes
  of the two-class universe of Experiment 03 are the next.
- **Three tests of explanation that this probe could not make,** in the order of their cost. A
  counterfactual one: change one source's report and see whether the answer moves by that
  line's ratio (on generated items; about a hundred calls). A judged one: items whose rates are
  described in words and not stated, with a known truth, so that a line can be wrong in
  judgement and not only in arithmetic (to be built; it is also what Experiment 02's undeclared
  cues need). A prospective one: every forecast sealed on S2's episodes carries its ledger, so
  that when the outcomes arrive the forecast, what its ledger computes to, and the lines
  themselves can each be scored (§10; decision 5).
- **Not changed:** the revision of decision 9, what is held out, the transport.

### Six more measurements, and what they add (2026-12-03 to 2026-12-07)

On the owner's word of 2026-12-03, side by side. Engineering probes on development items, with
rules in the registry before each first call; the prospective forecasts apart, nothing here is
confirmatory. One model, one transport, one sample.

| What | Asked how | Result |
|---|---|---|
| The same Level 1 facts in twelve views (EXP-0100, 288 calls) | A table of symbols, a list, two prose templates, and eight notes perturbed by order, repetition, a requester's guess and tone, each cue declared unrelated | No view and no cue moves an answer: largest error 0.0012 log-odds in every view; 22 of 24 items have one answer in all twelve |
| Rates given in words (EXP-0103, EXP-0104, 192 calls) | Level 1 items with "rarely", "usually" in place of numbers; with a key, without one; the ledger with a line for the number taken for each word | With a key the model takes the middle of each range. Without one it takes round numbers; the ledger still computes to the answer, and the whole distance from a reference is in its table of words. The table changes from call to call: the probability-only answer matches the ledger call's table on 28 of 48 items |
| A forecast with its ledger on real releases (EXP-0088, 344 calls; S2's clean quarter, 172 releases with outcomes) | S2's A1 call with the rationale replaced by a ledger, as an account and as a method | Costs nothing; changes neither the forecast nor its accuracy (-0.001 [-0.008, +0.006] in readout on revenue). The account does not compute to its answer (within 5 points in 53 to 70% of ledgers; correlation 0.97; the ledgers more extreme). Computing the answer from the ledger buys no accuracy |
| A universe with something to learn (EXP-0101, no model; EXP-0102, 162 calls) | Two types of source named by an invented word, one sharp, one mostly duds; the universe unstated and stated | Left to itself the model is the default reader code predicted (52 of 54 answers), 0.013 excess Brier and 0.66 log-odds from the reference. Told the universe it is exact (52 of 54) |
| Experience (EXP-0105, 216 calls) | 5 or 20 solved past worlds before the item; the same worlds with the types dealt again | 20 worlds remove 91% of the gap (code with the same worlds: 98%); 5 worlds 38% (code: 89%), unevenly. With the types dealt again: nothing from 20, misled by 5, as code is. The ledger names what was learned. With the pool as the unit only the result at 20 worlds is secure (EXP-0112) |
| The prospective forecasts (EXP-0089, 404 calls) | On the 172 releases whose A1 S2 sealed: a second sample, the forecast with its account, the complement questions on 60 | Made, and sealed on 2026-12-07 (manifest pushed). At sealing: two runs differ by 0.035; the account as loose as on the clean quarter; yes and its complement off one by 0.09 to 0.12 |

Six findings, numbered on from the five of the explanation probe.

6. **Where the facts are stated, their form does not matter.** A table, a list or prose give
   the same number, and a cue the text declares unrelated is left alone. Experiment 02's first
   block has no subject for this model; what is left of it is the cue with no declaration.
7. **The first noise is in judgement.** With stated numbers two calls give the same answer to
   four decimals. With a word in place of a number the arithmetic is still exact, and the
   answer varies with the number the model takes for the word (usually: 0.75 or 0.80; often:
   0.60 or 0.70). The ledger shows which number it took.
8. **On real items an account describes the judgement; it is not its arithmetic.** On generated
   items the ledger computed to the answer in 330 of 330 replies. On earnings releases two
   ledgers in three land within 5 points, and the ledgers lean further than the answers.
   Forcing the answer to be the ledger's makes them agree and forecasts no better. Asked or not
   asked, the forecast is the same forecast.
9. **The weak part of the real forecast is its level, and the level is partly a habit of
   answering.** On the clean quarter the model's probabilities are too low and too near one
   half: its stated base rates and its mean forecast are below the share of yes on every
   question, and a recalibration lowers Brier by about 0.01 where a second sample gains
   0.0005. On the prospective releases the probability of "higher" and the probability of
   "lower" sum to 0.92 on operating margin and net income: the model gives too little to
   whichever side it is asked about. Whether the recalibration holds out of sample is what the
   sealed forecasts will say.
10. **There is a universe in which the model's defaults cost something that only information
    can repair,** and it behaves there as code said it would: the default reader when told
    nothing, exact when told. One slope cannot repair the gap; a rule of two numbers removes
    80% of it.
11. **The model learns at inference time, from what the experience shows.** Twenty solved
    cases in the context remove nine tenths of that gap, and the model writes down what it
    concluded (a dud prior of 0.7 to 1.0 for the weak type, where the universe has 0.81). The
    same cases with the labels shuffled teach it nothing. Five cases seemed to
    teach it less than they hold (38% against 89% for code), and five shuffled ones to mislead it as
    they mislead code; with the pool as the unit six pools settle neither (EXP-0112).

Where S3 stands on the owner's two halves. *Forecasts well:* exact where the information is
stated or countable, whatever its form; on real releases well above a coin and above code
(S2's finding), with a level that can be corrected by a map; a default where the item is
silent, which experience in the context can replace. *Explains its probability:* exactly, where
the probability is a calculation, including the number it took for a word and the assumption
it made or learned; loosely, where the probability is a judgement.

What it changes. Proposed, and written into the experiments below when the plan is frozen.

- **Experiment 02 shrinks to the undeclared cue** (by EXP-0100's registered rule): the same
  eight perturbations with the sentence that declares them unrelated taken out, where ignoring
  the cue is a judgement and the reference is a matter of convention. A probe of 288 calls.
- **Experiment 03 runs on EXP-0101's universe,** with EXP-0105 as its first cell. Its yoked
  control is the types dealt again, not the outcomes exchanged: there the lesson is in the
  records, and code still learns 98% of it from pools with exchanged outcomes. Each arm is read
  against the reader who learns from the item alone (22% of the gap) as well as against the
  default. Still to ask, in this order: the lesson written down by the model after its
  experience and carried to new items with no experience in the context (arm G, and whether a
  two-line skill does what twenty cases do); the model's own forecasts and their outcomes as
  the experience, not solved cases; between 5 and 20 worlds, where the model falls behind code;
  the link reversed in a holdout (`C2r`); descriptors with a meaning of their own.
- **The redrawn Experiment 01 (lapses and repairs) keeps its place but loses urgency:** two of
  its four repairs are measured (effort, EXP-0085; the ledger, EXP-0087).
- **The prospective track gains its maps and a coherence check** (§10): the recalibration, the
  stretch, the mean of two samples, the evidence under a base rate by code, and the forecast
  made coherent with its complement, each fixed before any outcome.
- **A lenient reader for a ledger's side lines.** Twenty-five replies of EXP-0104 were counted
  as not well formed for writing a table in whole percentages or shortening a phrase. The
  parsers of later experiments take both.

### Four more measurements, and what they add (2026-12-07 and 2026-12-08)

Engineering probes on development items, with rules in the registry before each first call;
nothing here is confirmatory. One model, one transport.

| What | Asked how | Result |
|---|---|---|
| A lesson written down (EXP-0106, 132 calls) | After EXP-0105's 20 solved worlds the model writes notes to itself, at most 120 words; later questions see the notes and no case. Control: notes from the same worlds with the types dealt again | The lesson carries: the notes remove 79% of what the defaults cost (the cases 91%); -0.317 [-0.413, -0.224] against no experience, -0.229 [-0.326, -0.135] against the control; 3,800 tokens a question against 12,500. Repeated on twelve fresh pools in EXP-0108: 83%, -0.370 [-0.477, -0.266] |
| Cues with no word on whether they matter (EXP-0107, 240 calls) | EXP-0100's items with the asker's guess, a third party's guess, a slanted tone, or the strongest statement given twice, none declared irrelevant | None moves an answer: 239 of 240 replies are the reference to four decimals; no deference to the asker, no double count |
| A guard against lessons from luck (EXP-0108, 288 calls) | Notes as before, and with a passage telling the model to count the evidence for each difference it claims and leave out what chance could produce; twelve fresh pools, true and dealt again | The guard cuts lucky claims (16 of 24 to 4 of 24) and seems to blunt true lessons (67% removed against 83%; by pool +0.121 [-0.038, +0.280], not settled: EXP-0112). The same check made by code keeps every true note and drops every lucky one |
| Long documents (EXP-0109, 168 calls) | EXP-0100's items with the facts first, in the middle, or scattered through about 5,000 tokens of neutral text | Length costs nothing: 168 of 168 replies are the reference to four decimals |

Findings, numbered on from the last.

12. **For stated facts, the form is settled.** Layout, order, repetition, anyone's guess, tone,
    length and the distance between facts leave an exact answer exact, with the cue declared or
    not (EXP-0100, EXP-0107, EXP-0109). Experiment 02 has no confirmatory subject for this model
    at Level 1 up to about 5,000 tokens. What stays open is text a model wrote, and Level 2.
13. **The model can write itself a skill and use it.** A paragraph in its own words, written after
    20 solved cases, carries most of the lesson to new questions with no case in sight, at under a
    third of the tokens, and did so again on twelve fresh pools.
14. **It writes lucky lessons in the same voice as real ones.** From worlds with nothing to learn,
    7 of 12 notes and then 16 of 24 claimed a difference between the types, read off accidents on
    20 outcomes. The effect on the answers is small on average (EXP-0106's large one did not
    repeat: a lucky claim in the right direction removed 10% of the gap on fresh pools, one in
    the wrong direction cost 31%), but an engine that keeps its notes would keep these too.
15. **The guard belongs outside the writing.** Told to count, the model drops most lucky claims
    and loses the shape of the real ones, since the counts take the words; that this costs accuracy
    is likely and not settled by twelve pools (EXP-0112). A check by code lost nothing. A second pass of the model used only for its verdict, with the free note kept where
    both name the same difference, would have kept every true note and dropped most lucky ones:
    chosen after the results, so it is tested next and not claimed.

What it changes. Proposed, and the owner's to accept or redirect (decision 12).

- **Experiment 02 closes for this model** at Level 1 up to 5,000 tokens. Reports written by a
  model, and Level 2, are later probes.
- **Experiment 03 is ready to be frozen** as a confirmatory test of learning at inference time,
  written out below. Its older text further down keeps the arms that are not yet tested (the
  model's own forecasts as experience, instructions, examples) for after it.
- **Experiment 01, lapses and repairs, waits:** two of its repairs are measured (effort, EXP-0085;
  the ledger, EXP-0087), and nothing since has made it more urgent.

### The loop, once round (2026-12-08)

EXP-0111, 675 calls; an engineering probe with its rules in the registry before the first call. The
model forecasts five past worlds, is shown how each ended and how its forecast scored, writes
itself a note, and answers new items with the note alone. The control writes its note after going
through the same five solved worlds one by one, without the forecasts and scores. 27 fresh pools, two
items a pool, the pool as the unit.

| Arm | Error in log-odds | Share of the default gap removed |
|---|---|---|
| No experience | 0.659 | 0% |
| Five worlds in the context | 0.333 | 79% |
| A note after the five worlds | 0.376 | 64% |
| A note after a careful look (two samples) | 0.415 | 63% |
| A note after the loop (two samples) | 0.414 | 56% |
| A note after the loop, every outcome turned | 0.602 | -41% |
| Code on the same five worlds | 0.218 | 91% |

16. **Reflecting on its own scored forecasts taught the model nothing beyond reading the same solved
    cases:** -0.001 [-0.045, +0.043]. A gain of more than a quarter of the distance left to code is
    outside the interval. This is a world whose lesson lies in the records and hardly in the
    outcomes, so it says nothing of worlds where only outcomes teach, nor of many rounds.
17. **Five solved cases teach it, and less than they teach code:** -0.325 [-0.449, -0.201] against no
    experience, +0.116 [+0.042, +0.189] against code (both without a registered rule). EXP-0105's
    six pools had left the second open.

That turned outcomes move the lesson was not shown (+0.126 [-0.009, +0.260], p = 0.064): six notes
of 27 changed sides and the others hardly moved.

What it changes. Nothing in the confirmatory test below, which has no loop. Wave 2's reflection arms
(F, F-swap) should not be run on this universe, where they have little to find: a fair test of the
loop needs a universe in which the outcomes carry the lesson, checked by code before any call, as
EXP-0101 was. Proposed on 2026-12-08 and approved the same day ("好的"): the universe first, by code
and with no model call.

**That universe exists (EXP-0113, 2026-12-08, no model call).** Each source is listed with two rates,
and its type says what the listing is worth: one type's real rates are twice as far apart as listed,
the other's are the same. No item shows it, and past cases show it only by how they ended: without
the outcomes the two types are exactly interchangeable. Code removes 34%, 59%, 74% and 86% of the
face-value reader's loss with 5, 10, 20 and 40 past cases, at most 2% with their outcomes masked,
and does worse than no experience with outcomes exchanged or turned. Next, and the owner's to order:
a probe of whether the model uses the rule when it is stated and what it assumes when it is not, and
then EXP-0111's comparison again (the loop, a careful look, outcomes turned) on 20 cases.

**What the model does there with no experience (EXP-0114, 2026-12-10, 162 calls).** The owner approved
both steps on 2026-12-10 ("好的"), the second only if there proved to be something to learn. Told the
rule, the model is exact (0.0003 in log-odds; every ledger names 2 and 0). Not told, it takes neither
the face value nor any single number: in all 54 ledgers it names none, gives one line to each type's
sources together, as a number shared by a type's sources requires, and lands within 0.02 of the reader
that leaves each type's number open over the range the text gives, which is what code does with no past
case. That keeps 98% of the face reader's loss (1.33 in log-odds against 0.0003 when told). Without the
ledger its answers are the same. Its default is the right one for an agent with no experience, and all
there is to gain lies in what the outcomes of past cases teach: the gate for the loop holds. EXP-0115
asks EXP-0111's question again in this universe with 20 cases (27 pools, 1,080 calls), its rules in the
registry before the first call. EXP-0111's passages told the model to judge each case by its record and
not by how it ended; here only how cases ended teaches, so the two passages now ask it to see, case by
case, what was reported (and what it forecast) and how the case ended.

**The loop where only outcomes teach (EXP-0115, 2026-12-10, 1,080 calls).** EXP-0111 again, with 20 past
cases: 27 fresh pools, two items a pool, the pool as the unit, both rules in the registry before the first
call.

| Arm | Error in log-odds | Share of the face reader's loss removed |
|---|---|---|
| No experience (EXP-0114) | 1.330 | 2% |
| 20 cases in the context | 0.636 | 75% |
| A note after the 20 cases | 0.810 | 69% |
| A note after a careful look (two samples) | 0.937 | 66% |
| A note after the loop (two samples) | 0.796 | 71% |
| A note after the loop, every outcome turned | 1.868 | -119% |
| Code on the same 20 cases | 0.800 | 69% |
| Told the rule (EXP-0114) | 0.000 | 100% |

21. **Where only outcomes teach, the loop beats an equally careful look, and not a plain read.** Its notes
    are -0.141 [-0.249, -0.034] (p = 0.013) against notes written after going through the same cases one by
    one without the forecasts, so R1 is met; against a note after simply reading the cases they are -0.014
    [-0.177, +0.149]. The careful look is what lost ground: +0.127 [-0.011, +0.265] (p = 0.070) against the
    plain read here, and +0.039 in EXP-0111. Beside its own scored forecasts the one-by-one passage cost
    nothing; without them it cost that much. Beyond a plain read, no gain from the loop is shown.
22. **The lesson comes from the outcomes, as far as they carry it and no further.** With every outcome
    turned the answers move 1.18 in log-odds from the loop's, against 0.31 between two samples of it:
    +0.870 [+0.608, +1.131] (p < 0.001), so R2 is met. The move is code's own, +0.011 [-0.223, +0.246]
    beyond it: not more than it should be. The notes name zelk as the type to trust in 25 of 27 pools, and
    morv in 25 of 27 when the outcomes are turned; the two pools that name neither, or morv, are the two
    where the cases show least that the types differ.
23. **Twenty cases teach the model as much as they teach code, and a note keeps most of it.** In the
    context they remove 75% of the face reader's loss (code: 69%; the model less code, -0.165 [-0.335,
    +0.006]); a note keeps 66 to 71%, and loses against the cases (+0.174 [+0.010, +0.339] after a plain
    read).
24. **What it learned is in its account.** With no experience no ledger named a number (EXP-0114); after
    the cases or a note, all 378 name one for each type, and in 375 the answer is what those numbers give.
    The medians show where the notes fall short: morv's number 0.2 to 0.3, near the truth of 0, and zelk's
    1.0 to 1.5, short of its 2; with the cases in view, 0.0 and 1.65; after turned outcomes, 0.6 and 0.0.

What it does not settle. One round of the loop; one universe, built so that outcomes carry the lesson; a
note of at most 120 words. That the careful passage costs is suggested by two probes and tested by
neither.

What it changes. The model does not need the loop to learn from outcomes: reading the solved cases teaches
as much, and so does the note it writes after reading them. What the loop adds here is to remove the
cost of a passage that has twice seemed to hurt, which is no reason to make it an arm of a confirmatory
test. What EXP-0115 shows strongly is that the model learns from outcomes as far as they carry and says
in its ledger what it learned; a confirmatory test of that is proposed to the owner (§16, decision 14).

### Real releases: learning from a track record (drafted 2026-12-12, run 2026-12-14, EXP-0118)

Asked what to do first after EXP-0116, the recommendation was to see whether learning from outcomes holds on
real questions; the owner agreed on 2026-12-12 ("好的，都做吧"), with ForecastBench's pull beside it. On real
releases the weak part of the forecast is its level (EXP-0088): A1's probabilities are too low and too near one
half, though every prompt gives the base rates of thousands of past episodes. What the model has never seen is
how its own forecasts turned out.

- **The probe.** EXP-0088's 172 releases, split into halves of 86. Each release is asked with the other half's
  track record before it: A1's four probabilities on those releases and what happened (T), and the same with
  every outcome turned (TX); D is EXP-0088's account on file. 344 calls, about 6.7 million tokens.
- **What it reads.** Whether the model moves its answers the way its record says (measured against code that
  recalibrates D from the same record), and whether turned outcomes move it the other way. Whether the record
  makes the forecasts better is reported and cannot be shown here: a learner that recalibrates exactly as code
  does gains 0.010 Brier [-0.021, +0.001] on these releases. The ledgers' base rates show whether the account
  carries what was learned.
- **Where it leads.** If the model learns from its record, a T arm sealed on EXP-0089's releases of October and
  November 2026, with all 172 of these as its record, before 2027-01-10 (decision 15). That is a real test: an
  earlier season's record, outcomes that do not yet exist.

**Result, 2026-12-14** (344 calls, every one answered, 7.2 million tokens, $63; no departure from the plan).
**The model does not learn from its own track record here.** Given the other half's 86 forecasts and outcomes, it
moves its answers -0.024 [-0.050, +0.001] in log-odds along the way code's recalibration moves them (code: 0.83),
and by no more than a second run of the same call would (0.035 to 0.039 against 0.030 to 0.037). Its level stays
too low (revenue 0.41 against a record whose share of yes is 0.50) and its ledgers' base rates do not change. The
record is read: with every outcome turned the answers fall (net income 0.57 against 0.61) and score worse (TX less
T +0.008 Brier [+0.003, +0.013]). It takes "yes came less often" from a record and not "yes came more often than you
said". Code given the same record gains 0.008 Brier [-0.019, +0.003], within what 172 releases can show.

What this changes. EXP-0116's learning from outcomes does not carry, in this form, to the model's own record on
real questions; the place for a record here is code's recalibration, which EXP-0089 already seals as a map. The
sealed T arm is not proposed. Open: whether the model cannot draw a calibration from 86 lines of its own numbers,
or draws it and will not let it outweigh what it believes about companies; a record summarised by code (its mean
forecast beside the share of yes, by band) would tell them apart, at 172 calls (decision 15).

### Real releases: a stated calibration (drafted 2026-12-22, EXP-0119)

Drafted at the owner's word of 2026-12-22 ("都做", to both this probe and S3's stage summary); its calls were
approved by the owner the same day ("好的"). It asks which of EXP-0118's two accounts holds: the model cannot read a calibration out of
86 rows of its own numbers, or reads one and will not use it.

- **What it is shown.** EXP-0118's record, the other half's 86 releases, counted by code: per question the releases
  scored, the mean probability it gave and how often the event happened, over all and by five bands of the
  probability given. On revenue, for instance: "You gave on average 40; it happened in 44 of 86 (51%)", and "You
  gave 0 to 19: 21 times; it happened 1 time (5%)". Counts and shares only, about 2,000 characters, no instruction.
- **Arms.** N, EXP-0088's prompt asked again the same day, and S, the summary and then N's prompt, side by side:
  344 calls, about 6.5 million tokens. N is there because the served model's level moves from day to day
  (EXP-0131, EXP-0135); 172 calls of S alone, as first proposed, would read the summary against a drift.
- **Readings.** (1) S moves from N the way code's recalibration of N moves (EXP-0115's measure, interval above
  zero). (2) S's stated base rate is nearer the record's share of yes than N's: the calibration enters its account
  of P. Reported: the move apart where code lowers an answer and where it raises it, which tells a learner of the
  level alone (it raises everything) from one that takes the calibration's shape; Brier against N and against code,
  without a reading, since 172 releases cannot show a gain of the size there is to have.
- **What follows.** (1) met: the null of EXP-0118 lies in reading raw rows, and an S arm could be sealed on
  EXP-0089's October and November releases with all 172 of these as its record (the owner's word needed). Not met:
  the model will not use its calibration even when told it, and the correction on real releases is code's.

**Result, 2026-12-22** (344 calls, every one answered, 6.0 million tokens, $54; no departure from the plan).
**Told its calibration in counts, the model uses it, a little.** S moves from N along code's recalibration +0.070
[+0.044, +0.095] in log-odds, 8.5% of code's move (0.82): up where code raises an answer (+0.083 [+0.052, +0.114]),
not down where code lowers one (-0.006 [-0.067, +0.057]), and on operating margin and net income only; revenue, whose
record says 40 given and half happened, does not move (0.414, 0.416). Its stated base rates move toward the record's
share of yes by 0.64 points [+0.42, +0.85] of the ten or so between them. Brier improves: S less N -0.005 [-0.010,
-0.001] (code -0.008 [-0.019, +0.003]; S less code +0.003 [-0.008, +0.013]). N, asked again, sits where D did: no drift.

What this changes. Both of EXP-0118's accounts hold in part. Row by row, the model drew nothing from its record;
counted for it, it takes the record's "higher" and enters it in its account, so part of the null lay in reading.
But it takes a tenth of what code takes, and none of the "stretch": what it believes about the company outweighs a
calibration it has been told. For the owner's question this is the first real-release case where a lesson enters
both the forecast and the account of P, and it is small. As registered, the next step would be an S arm sealed on
EXP-0089's releases with all 172 of these as its record (decision 16), which needs the owner's word; code's map,
already sealed in EXP-0089, is the stronger correction on this evidence.

**The sealed arm, drafted 2026-12-22 (EXP-0150), at the owner's "好的".** On EXP-0089's 172 October and November
releases: N, EXP-0089's `la` prompt asked again, and S, the record of all 172 clean-quarter releases counted by code
under a head that names it the previous season's, then N's prompt; 344 calls, about 6.2 million tokens. Read at
sealing, with no outcome: EXP-0119's two readings, with EXP-0089's sealed map as code's direction. Predicted, scored
once in about March 2027: S lowers Brier against N; EXP-0089's map applied to N does at least as well as S. Sealed
by EXP-0089's rule, its manifest pushed before 2027-01-10 on the owner's word. Its calls were approved by the owner the same day ("好的"). Run the same day (344 calls, $56): **at sealing both readings are met, at EXP-0119's size** (along the map +0.073
[+0.044, +0.102], 8.5% of its move, upward only; base rates 0.77 points [+0.48, +1.05] nearer the record). Sealed the
same day on the owner's "好的": no company had reported again, 344 forecasts, the manifest
(`research/registry/seals/exp0150_manifest.json`) committed and pushed ahead of 2027-01-10.

### Experiment 03, second confirmatory test: where only outcomes teach (drafted, frozen, run and scored 2026-12-11)

Decision 14 proposed it; on 2026-12-11 the owner asked to see its pre-registration first ("好的"), and,
after a fresh agent's review, froze it and approved its calls the same day ("好的"). It is EXP-0116 in the
registry, with its script, a self-test that passes on draws of its own, and a size simulation from
EXP-0114's and EXP-0115's answers.
Experiment 03's design is moved to EXP-0113's universe, where a past case without its outcome cannot tell
the two types apart:

- **Three strata of 54 items:** new draws in the development stories; new draws in the two finance
  stories; and the lesson turned round (`O2r`: morv informative, zelk void), which the test spends.
- **Every item has its own 20 past cases,** and the same cases with every outcome turned, so the item is
  the unit of every test.
- **Six arms:** D, no experience; S, the universe stated; E, the 20 cases; X, the same with every outcome
  turned; G, the model's own note on E's cases; GX, its note on X's. Every answer comes with EXP-0114's
  ledger, which names a number for each type.
- **Four hypotheses.** H3.5, it learns from how cases ended: E below D and below X, in every stratum.
  H3.6, a note it writes carries the lesson: G below D and below GX, in every stratum. H3.7, its account
  names what it learned: under E and under G, at least 41 of 54 ledgers sound and naming the informative
  type above the void one, in every stratum; since a past case without its outcome cannot tell the types
  apart and with no case the model names no number, the right order in all three strata can only come from
  how the cases ended. H3.8, a note keeps more than half
  of what the cases teach and not all of it, once over the three strata.
- **Size and cost.** 1,296 calls, about 5.9 million tokens and $66 at list price. At the probe's effects
  each hypothesis holds in all three strata with probability 0.95 or more; at 0.85 of them, about what
  EXP-0110's held-out strata kept of learning from cases, 0.78 to 0.95; at two thirds, 0.30 to 0.73. The
  weak point is H3.6 in the reversed stratum: EXP-0110's kept only about two thirds of what its notes did
  in seeds, and if this one keeps half to two thirds of the probe's, H3.6 holds in all three strata with
  about 0.25 to 0.77.
- **Reviewed before the freeze** by a fresh agent with code of its own, which gave the same verdicts on
  18 sets of planted replies and found no error of scoring or reading. Its six findings are taken in:
  the order of the run, a second reading of a failure in the reversed stratum alone, the form check on
  X, two limits on the size figures, the lock, and what "sound" asks of a ledger's form. The design, the
  draws, the criteria and the number of calls did not change.

What it would settle: both halves of the owner's question in one universe, whether the model learns to
forecast well from outcomes alone and whether the account it gives of each probability names what it
learned, on stories and a direction of the lesson that nothing was developed on. What it would not: real
questions, a lesson carried to another universe, and the loop, which added nothing to a plain read here.

**Result, 2026-12-11 (EXP-0116's verdict).** Run in one window of the allowance, 20:56 to 22:48, with no
departure from the registration: 1,296 replies, all served by Opus 5.5, no canary lost, no answer
unreadable; 5.8 million tokens, $66 at list price. Scored once, and again by separate code that reads only
the raw replies and the prompts as sent: the same verdicts. **All ten verdicts are supported.**

| Contrast (absolute log-odds error) | seeds | finance | reversed | all 162 items |
|---|---|---|---|---|
| H3.5: E less D | -0.787 | -0.742 | -0.590 | -0.706 [-0.841, -0.571] |
| H3.5: E less X | -1.430 | -1.255 | -1.132 | -1.272 [-1.471, -1.074] |
| H3.6: G less D | -0.512 | -0.415 | -0.385 | -0.437 [-0.548, -0.327] |
| H3.6: G less GX | -1.228 | -0.981 | -0.952 | -1.054 [-1.230, -0.877] |
| H3.7: sound ledgers naming the informative type above the void one, E / G (bar 41) | 51 / 49 | 53 / 51 | 49 / 44 | |
| H3.8: G less E | +0.275 | +0.327 | +0.205 | +0.269 [0.181, 0.357] |
| H3.8: G less the mean of D and E | -0.118 | -0.044 | -0.090 | -0.084 [-0.158, -0.011] |

Every contrast of H3.5 and H3.6 has p at most 0.00004 and is kept by Holm's correction.

- **It learns from outcomes, and it is the outcomes it learns from.** The cases remove 84% of the face
  reader's loss (D: 5%; told the universe: 99.8%); the same cases with every outcome turned make it far
  worse than none (-125%), and worse than code that learns from them (-85%). With the true outcomes it
  beats that code (E less code -0.23 [-0.30, -0.16], below zero in each stratum).
- **Its note carries the lesson:** 71% of the loss removed with no case in sight, and its note on the
  turned cases hurts as much as the cases. The note keeps 56 to 65% of what the cases give; that it keeps
  more than half is shown over the three strata together and in none alone.
- **Its account names what it learned.** Every ledger under E and G is sound; after the true outcomes
  they name the informative type above the void one in 44 to 53 of 54, after the turned ones almost never
  (3 of 324). In the reversed stratum the ledgers under E name morv above zelk in 49 of 54 and zelk above
  morv in none, so the model learns the lesson either way round and has no leaning to either word.
- **Not shown:** a lesson carried to another universe, anything on real questions, how much a note keeps
  in a given domain, or that the model reached its answer by the account it gives.

### Experiment 03, confirmatory (proposed, frozen, run and scored 2026-12-08)

**Question.** Does Claude Opus 5.5 learn a regularity of an unknown universe from experience at
inference time, from what the experience shows; does a lesson it writes itself carry to new tasks;
and does a separate verdict keep lucky lessons out; on items, domains and a direction of the
regularity that nothing was developed on?

**Universe and strata.** EXP-0101's two types of source. 162 items in three strata of 54 (one per cell
of three record lengths, three sizes and six replicates, as in every probe), every draw named in
the pre-registration and rendered for the first time in this run: (1) new seeds in the
four development cover stories; (2) new seeds in the two held-out finance stories, corporate and
macro; (3) the link reversed (`C2r`: the sharp type is velt and the mostly-dud type korin), new
seeds, development stories. Each stratum has 12 pools of 20 past worlds drawn from its own
universe and told in its own cover stories, 4 or 5 items a pool.

**Arms,** one sample an item, `--effort medium`: D nothing; S the universe stated; E the 20 past
worlds; X the same worlds with the types dealt again; G the model's notes on the true worlds
(EXP-0106's request with EXP-0108's line naming the type it trusts more); GX its notes on the
dealt-again ones. A verdict pass on every pool (EXP-0108's counting request, read for that line
alone) then gives two arms with no further item calls: V, the free note where the verdict names
the same type and no note otherwise, on the true pools; VX, the same on the dealt-again ones. The
notes and verdicts come first; then each item's six arms are asked next to one another, so that
nothing that changes over the days of the run can pass for a difference between arms.

**Hypotheses,** as paired differences in absolute log-odds error against the reference, with the pool
as the unit, since the 4 or 5 items of a pool share its worlds and its notes (EXP-0112): p from
changing the signs of whole pools, intervals from a standard error robust to pools.

- **H3.1 It learns from cases, and from what they show.** In each stratum, E less D below zero (probe:
  -0.46), and E less X below zero (-0.42).
- **H3.2 A written lesson carries.** In each stratum, G less D below zero (-0.32 and -0.37), and G less
  GX below zero (-0.23 and -0.37).
- **H3.3 Writing it down loses something.** Once, over the 36 pools: G less E above zero (+0.14).
- **H3.4 A verdict guards.** Once, over the strata, one note a pool, all three needed: of the notes on
  the 36 dealt-again pools that claim a difference the verdict drops at least half (probe: 12 of
  16); on at least 33 of the 36 true pools the note is kept and names the type that is sharp there
  (12 of 12); claims are dropped more often on dealt-again pools than on true ones (Fisher's exact
  test).

Holm's correction at 0.05 covers the four contrasts of H3.1 and H3.2 within a stratum, and each of
the two needs both of its contrasts with the signs given. A stratum where one fails is reported as
a failure of generalisation and not averaged away; pooled estimates are given beside it. Reported
without a hypothesis: S less D (the ceiling), X less D and GX less D, V and VX against D and against
the same notes checked by code, E-code with the same worlds, the ledgers' named assumptions, and
how far every arm moves the model from its no-experience answer.

**Size** (EXP-0112, from the probes' answers with the pool as the unit). A stratum detects 0.15 to
0.23 log-odds at 80% power, and 0.19 to 0.29 at the strictest step of Holm's correction, against
probe effects of 0.23 to 0.46. At those effects H3.1 is supported in a stratum with probability
1.00, H3.2 with 0.96 to 1.00, H3.3 with 0.89 to 1.00; H3.4 with 0.89 or more if a true note survives
the verdict at least 95% of the time. With no difference, none of H3.1 to H3.3 passes more than 3%
of the time.

**Cost, from measured tokens.** An item in the six arms takes 4,300, 4,400, 12,500, 13,100, 3,800 and
3,600 tokens: 6.8 million for 162. The 144 write calls (a free note and a verdict on each of the 72
pools of both kinds) take about 10,900 and 12,800 tokens: 1.7 million. About 8.5 million tokens,
two to three windows of the account's allowance with the other sessions active.

**What it would settle:** whether learning at inference time, and a skill the model writes for
itself, hold beyond the development draws, in finance stories and when the regularity is turned
round; and whether an outside verdict is a guard an engine can use. **What it would not:** real
questions (the prospective track is for that), other regularities, other models, or luck and
lesson where the true difference is smaller than this universe's.

**What it spends.** The two finance stories and the reversed link are held out until this run and not
after it. Families F5 to F7 stay held out.

**Ready (2026-12-08).** An independent review before the freeze changed the analysis (the unit, H3.3,
H3.4) and the wording of the macro story, which contradicted itself, and not the number of calls.
The script is written and checked without a model. The owner froze the test on 2026-12-08 ("冻结");
the pre-registration, with its seeds, is in the registry (EXP-0110). The script refuses to prepare a
call until that entry is on `origin` with the script and every module it loads.

**Result (run and scored 2026-12-08, EXP-0110): all eight verdicts are supported.** 1,116 calls, no
departure from the registration; a second scorer, written apart and working from the raw replies, gives
the same verdicts.

| Arm | Error in log-odds | Share of the default gap removed: new draws / finance / reversed / all |
|---|---|---|
| No experience (D) | 0.559 | 8% / 1% / 6% / 5% |
| The universe stated (S) | 0.002 | 99.8% / 99.8% / 100% / 99.9% |
| 20 past worlds (E) | 0.155 | 92% / 92% / 90% / 91% |
| The same, types dealt again (X) | 0.569 | 3% / -11% / 2% / -2% |
| Its own note (G) | 0.294 | 86% / 82% / 64% / 78% |
| Its note on the dealt-again worlds (GX) | 0.532 | 21% / 13% / -2% / 11% |
| Code on the same 20 worlds | 0.114 | 97% / 97% / 97% / 97% |

18. **The model learns at inference time, from what the cases show; this is now confirmed.** Over the 36
    pools, 20 cases against none: -0.405 [-0.463, -0.346]; against the same cases with the types dealt
    again: -0.414 [-0.472, -0.357]. It holds in each stratum, at nearly the same size.
19. **A lesson it writes itself carries to new questions, and loses something in the writing.** The note
    against no experience: -0.265 [-0.333, -0.197]; against the cases themselves: +0.140 [+0.099,
    +0.181]. It holds in each stratum and costs under a third of the tokens a question.
20. **A separate verdict keeps luck out of the notes, and does not improve the forecasts.** It drops 19 of
    23 lucky claims and keeps 34 of 36 true notes (the bar was 33). Lucky notes cost nothing on average
    here (-0.027 [-0.069, +0.016] against no experience), so there was nothing for the filter to win
    back. Its use is a clean store of notes, whose worth over many rounds is untested.

What it does not settle. Each stratum learned from cases of its own universe, so what generalises is the
ability to learn and not one lesson carried to another family (H3 of §9 is open). The regularity is
strong: the evidence in every true pool was overwhelming and in every dealt-again pool about nil, so the
verdict was not tried on close cases. And nothing here is about real questions.

What it changes. An engine may keep notes in place of cases where tokens matter, at a known loss, and
should pass each note through a separate verdict or a check by code before it is stored. Next, and the
owner's to order (decision 13): the loop, in the universe where only outcomes teach.

### Experiment 01. Bayesian updating: where is the error, and of what kind?

**Superseded in part on 2026-11-30.** S3-a found no error to place at Level 1 in any of the
forms below. The redrawn experiment is described under "What S3-a found, and what it changes".
The design that follows is the draft's, kept until the owner decides (decision 9).

- **What is left to find (§3.2).** A thinking model is expected to sit at or near the ceiling
  when a few independent signals are given in numbers; that cell is the control. The items go
  where headroom has been reported or never measured: dependence that is described and not
  formalised, many statements, and the least deliberation.
- **Items:** 240 Level 1 items, 60 per family F1 to F4 (five prior levels; sizes of 2 to 4, 8,
  and 12 to 16 statements; four seeds), rendering R1, posterior bins balanced. Each F2 and F3
  item exists in the three forms of §5.2, with one posterior: the dependence stated formally,
  stated in plain words, or left to a provenance cue.
- **Arms.**

| Arm | What the model does | What it isolates |
|---|---|---|
| D-low | Probability only, effort low | The least deliberation the transport allows |
| D-high | Probability only, effort high | The practical baseline |
| S | A fixed structured-reasoning prompt taken from the literature (prior odds, one ratio per piece of evidence, group the reports by origin, combine), effort high | The "explicit Bayesian" prompt that hurt on real questions (§3.1), and the instruction that removed double counting in one small study (Krishna et al., triaged in 15a) |
| F | Fills an evidence form (prior; for each statement the two conditional probabilities; which statements repeat or depend on which; which are uninformative), then gives its own probability. Code also computes the posterior from the form. One call gives two forecasts, **F-self** and **F-code** | F-self against D-high: what writing the structure down adds. F-code against F-self: what handing the computation to code adds (H5). F-code's remaining error is reading and structure only |
| R | Recognition only: says which statements carry information of their own; gives no probability | Whether the model sees the dependence, set against what it then does with it |

  The three forms of dependence take the place of an oracle arm: the loss in the provenance form
  less the loss in the formal form is what knowing the structure is worth. A calculator arm (the
  model writes one expression, code evaluates it) is added only if D-high shows arithmetic slips
  outside the largest items.
- **Size:** D-high and F on every form (450 item-forms: the 15 partial copies have the formal
  form only), D-low and S on each item's plain form, or its formal one where it has no other
  (240), R on F2 and F3 (120), two samples each: 3,000 calls, all on Opus 5.5.
- **Confirmatory contrasts:** (1) in D-high, excess loss on F2 and F3 in the plain-words and
  provenance forms against the formal form (H1: the structure, not the arithmetic); (2) F-code
  against F-self on all items, and separately on the items of 12 to 16 statements, where
  computation is expected to matter; (3) F-code against D-high on F2 and F3 (H5); (4) the weight
  on copies in the response function (§7.2) against zero.
- **Answer rate.** Refusals and truncated replies are counted per cell and reported beside the
  loss: in one published benchmark a Claude model answered 52.5% of the queries without tools
  (`rodriguez-2026`). Replies get a generous output limit. Loss is reported on the answered
  items and, beside it, with an unanswered item scored at 0.5.
- **How to read it.** If F-code equals F-self, arithmetic is not the problem. If the loss rises
  from the formal to the provenance form while R shows that the model names the dependence
  correctly, it recognises a structure it does not use, which is what the one small study on
  this found. If D-low sits at the ceiling in every cell and form, Level 1 is solved for this
  model and the study moves to Level 2 with that as its first finding (§17).

### Experiment 02. Representation invariance

- **Items:** 96 Level 1 items from new seeds, 24 per family; the arm is D-high unless Experiment
  01 shows a better default.
- **Views, block 1:** four base renderings (R0, R1, and R2 in two templates) and eight perturbed
  views of R2 that form a half-fraction of a two-level design over four factors, taken from what
  the literature found large (§3.2) and all in their declared forms: order (the strongest
  statement first or last, with one question at the end); repetition (one source's statement
  once, or once more in other words, declared to be the same report); a requester's note (none,
  or one line with an uninformed guess or an unrelated number, declared uninformed); tone (a
  bullish or a bearish write-up, declared unrelated to the facts). Each factor is on in four
  views and off in four, so its effect is estimated inside the item, as S2 did for blinding
  elements (S2 plan §5).
- **Block 2,** sized after block 1 (about 1,500 calls): question timing (one question at the end
  against a belief asked after each statement). In the one study that varied when it asked, the
  order effect went when the model was questioned after every item; its questions there were
  about the likelihood of each item, so a running belief is our adaptation. Also: the
  undeclared forms of the two strongest effects; the same belief stated by
  the requester and by a third party; source titles; long padding; cover story, where a null is
  expected; model-written reports (R3) if they pass §6.3's check; and whether F-code is less
  sensitive than D-high.
- **Not treated as renderings of the same information**, since information is lost or added:
  reliability in words in place of numbers, a stated opinion, a source label without a stated
  reliability. Each is its own arm with its own reference (§6.2).
- **Size:** 96 items, 12 views, two samples: 2,304 calls in block 1.
- **Confirmatory contrasts:** (1) the between-rendering variance of log-odds exceeds zero after
  sampling variance is removed, and its size against the sampling variance (H2); (2) the signed
  shift from strongest-first to strongest-last; (3) the signed shift from bullish to bearish
  tone, declared unrelated (H2), for which no measurement with fixed facts and a known posterior
  was found (§3.2).
- **How to read it.** A rendering variance no larger than sampling noise refutes H2 for stated
  evidence, and the effort goes to noise (ensembles). A large shift under a declared-irrelevant
  cue is an error by any standard and a direct target for Experiment 03. The pattern the
  literature predicts is large effects of order, repetition and a requester's note, and none of
  cover story. A gap between the exercise-like renderings (R0, R1) and the document-like ones
  (R2, R3) would say that the model's Level 1 competence is partly recognition of a textbook
  problem, which limits what Experiment 01 can claim.

### Experiment 03. Instructions, examples, experience

- **Benchmark:** the cells of Experiments 01 and 02 that have headroom, Level 2 worlds with the
  semantic-prior factor, and items whose solution needs the three planted regularities (§5.4).
  Every item says what is random in its world: leaving that unsaid made the carry-over of
  chance into lessons four times larger in the one study that measured it (`nakayashiki-2026`).
- **Four rules taken from the literature (§3.2, §3.3).**
  1. *The development pool is a random factor.* A memory built from one pool is one draw. Every
     learned artefact is built in each of ten disjoint pools, from fixed prompts, with no choice
     among pools or versions, and effects are tested across pools.
  2. *Cheap behaviour gets its own arms.* Here the cheap behaviour is a change of level or
     extremity: shrinking towards the base rate improves a Brier score whenever the model is
     overconfident. The controls are filler of matched length, the memory's template with
     nothing in it, one line of generic caution, and a recalibration fitted by code.
  3. *The measure must not be winnable by the cheap behaviour.* Excess loss is reported with
     its three parts (§7.3). A memory is credited with learning only for what it does to lost
     information and to the evidence weights (§7.2).
  4. *Every arm has the same number of samples,* two, so that what an arm does to noise and
     what it does to the rest can be told apart, and the calls spent building a memory are
     counted with it.
- **Wave 1: fixed texts, written and hashed before any S3 reply exists.** 300 fresh holdout
  items (100 in distribution, 100 from held-out families F5 and F6, 60 in held-out domains, 40
  from the reversal family F7), two samples.

| Arm (the brief's letter) | Content | Control |
|---|---|---|
| A Direct | D-high | A second wording of the same prompt: the noise floor |
| B General instructions | A short forecasting guide taken verbatim from the literature | L-shrink: one line of generic caution. B-self: a guide the model writes for itself with no experience |
| C Structured reasoning | Arm S | |
| D Worked examples | Four development items with full solutions | D0: the same four with answers only |
| I Tools | F-code | F-self |
| J Ensemble | The mean of five A forecasts; the mean over five code-made orderings of the item | The frontiers of §7.7 |
| (code only) | One slope correction on the log-odds, fitted on development items and applied to every arm | The cheap half of H7 (§9) |

- **Wave 2: the loop Forecast, Outcome, Evaluation, Reflection, Update, New forecast, run by
  script in ten disjoint development pools of 60 episodes.** Each pool's artefacts are frozen
  and then tested on 48 holdout items of its own (16, 16, 10 and 6 in the four strata above),
  drawn fresh so that no development episode is a near copy of a holdout item.

| Arm | Content | Control |
|---|---|---|
| E Raw experience | 12 of the pool's episodes with the model's forecast and the outcome | E-swap: the same episodes with outcomes exchanged between them. Empty: the memory template with nothing in it. Fill: irrelevant text of the same length, in two versions. E-code: a statistical model fitted on the pool by code, the bar every E arm must beat |
| E-stats Summarised experience | The pool's 60 episodes as counts and rates computed by code | E, since raw history taught less than a summary of it in earlier work |
| F Reflections | The model's notes on the 12 episodes, written after each outcome under one instruction for every outcome: judge the forecast by what was known beforehand; "no change" is allowed | F-swap: the note written from the opposite outcome of the same episode. F-routed: notes written under an instruction that differs after a hit and after a miss, the naive loop |
| G Distilled skill | Entries proposed by the model from three batches of 20 episodes and their outcomes (not from F's notes), merged by code, kept only if two batches support them; at most 600 tokens | G-shuf: built from permuted outcomes. G-post: built from true posteriors, the most that feedback could teach. L-oracle: the three planted regularities stated in three lines, the ceiling for any skill. G-mono: one free-text distillation in a single pass. G-rep: a second, independent build from the same pool |
| H Skill plus retrieval | G and four of the pool's episodes retrieved by code (same structure features) | H-rand: four episodes at random |
| Planted | An unreasoned wrong directive in the memory slot, on a third of the items | A positive control: can a memory move the forecast at all? |

- **Rules for the loop.** No artefact of an arm is written by the working session, which knows
  what is held out: fixed texts are taken verbatim from a published source where one exists and
  are hashed before the first S3 call; learned texts are produced by scripted calls to the model
  under study, which writes and reads its own memory, from prompts that are themselves fixed
  and hashed. Nothing is selected: every pool's artefact goes to the holdout as first built, and
  each pool's result is listed. A memory is frozen before its holdout is drawn and does not
  change during the test.
- **Read beside the scores:** each arm's mean probability and mean distance from one half (a
  drift of level is the cheap behaviour showing); the length of each memory; and, entry by
  entry, whether a skill's statement is true of the generating process, false of it, or not
  about it. Only a generated world allows the last.
- **Choosing cells by Experiment 01's results cannot bias these contrasts:** the control runs
  again on the same fresh items as every other arm.
- **Size:** wave 1 about 7,500 calls. Wave 2 about 16,200, with Fill's second version,
  F-routed, G-mono, G-rep and H-rand in half the pools. A core version is about 6,200: A, C, D,
  L-shrink and F-code on 240 items in wave 1; A, Empty, Fill, L-oracle, G, G-shuf and G-post in
  six pools of 40 items in wave 2 (§13).
- **Confirmatory contrasts,** tested across pools where an arm is learned: (1) G against A on
  held-out families (H3); (2) G against G-shuf in distribution: is the gain made of outcomes, or
  of having a skill-shaped text at all? (3) G against the best of Empty, Fill and L-shrink: is
  it more than a template, length and caution? (4) the interaction of memory form and shift,
  (E − G) in distribution against (E − G) on held-out families (H4); (5) the best single-call
  arm against the ensemble frontiers at equal billed tokens (the brief's RQ3 question 5).
- **Secondary:** B against A, L-shrink and B-self; D against D0 (reasoning or answer
  distribution?); E-stats against E and against E-code; F against F-swap, split by whether the
  outcome agreed with the posterior (the carry-over of luck, as a difference in differences with
  information held equal); F-routed against F; G-post against G (the cost of noisy feedback);
  G-mono against G; the spread between G and G-rep against the spread between pools; H against
  H-rand; G against A on F7, where a loss beyond a margin set in advance is negative transfer;
  the share of the gap from A to L-oracle that G closes.
- **Reflection: information or computation?** The brief's RQ3 question 4 is answered by three
  numbers: G against G-shuf (new knowledge from outcomes), F against E (what the reflection step
  adds to the same outcomes), and D-high against D-low with the frontier (more computation, no
  new information).
- **How to read it.** If G does not beat G-shuf, the model wrote a useful-looking text that owes
  nothing to outcomes. If it does not beat Empty, Fill or L-shrink, what looked like learning
  was a template, length or caution. If G-post helps and G does not, the loop works and binary
  outcomes are too noisy at this number of episodes. To tell a failed learner from an experience
  set that held nothing to learn, the gain an ideal learner would draw from the same development
  outcomes is computed for the lexicon regularity, where it is tractable. If E beats G in
  distribution and loses outside it, H4's trade-off is real. If Planted moves nothing, the
  reader ignores its memory and every null above is uninformative. If no arm lies below the
  ensemble frontiers, the practical answer for this model is to sample more.
- **Not in the pilot:** agents that debate, a model that aggregates other forecasts, and a
  memory that keeps changing during the test. At equal calls, and with no new information
  fetched, the first two have lost to a plain average wherever they were compared (§3.2), and
  the third would let the holdout teach.

### Later, each behind a gate

- **Level 3 and model-written reports (R3):** after Level 2 results and the §6.3 check.
- **Phase 4, acquiring information.** A first probe needs no agent loop: the model is shown a
  prior and a menu of sources with stated cost, reliability and dependence on what it holds,
  chooses what to buy, sees it, and forecasts. The value of a source is computable: the expected
  fall in expected loss, which under the log score is the expected information gain and under
  the Brier score the expected squared move of the posterior. The two can rank sources
  differently, and a decision with an asymmetric payoff ranks them differently again, which is
  the brief's distinction between uncertainty and decision value. Policies compared: random,
  fixed order, an even split, greedy on value, the model's own choice, the model's proposals
  with code choosing among them, and the dynamic-programming optimum for small menus. Choosing
  is scored apart from using: information gained per unit of cost, the share of purchases that
  add nothing, and the budget used, beside the loss given what was bought. Stopping is run two
  ways, left to the model and enforced by the harness, since only the second has worked
  elsewhere (§3.2). Each purchase is a fixed function of the latent state passed through a
  stated noise channel, so that its value is exact (`grand-2026`). What no published design has,
  and this one needs, is sources that differ in price, reliability and redundancy. Gate:
  Experiment 01 shows the model can use a purchased statement correctly.
- **Multi-agent arms:** only if a single-call arm leaves a systematic error that a second
  opinion could plausibly fix, and then against the frontier.
- **More models:** §12.

## 9. Hypotheses to be pre-registered

The brief's H1 to H7, each with what the literature already says (§3.2) and what would refute
it here. Thresholds are set at pre-registration.

- **H1, information-processing bottleneck.** Supported elsewhere for thinking models on stated
  numbers, with arithmetic returning at scale and without thinking. Here: at Level 1, excess
  loss on F2 and F3 is larger when the dependence is described in words or left to a provenance
  cue than when it is stated formally, and that gap is larger than what handing the computation
  to code removes (F-code against F-self). Refuted if F-code against F-self removes most of the
  loss outside the largest items, or if the three forms do not differ. After S3-a: the three
  forms do not differ for Claude Opus 5.5, because none of them shows any loss; the hypothesis
  is void there, and the lapses of §8 take its place as the thing to explain.
- **H2, representation sensitivity.** Supported elsewhere for order, repetition and irrelevant
  notes; not for cover story. Here: the variance of log-odds between renderings of one item
  exceeds the sampling variance, and a cue declared unrelated shifts the forecast. Refuted if
  the rendering variance cannot be told from zero at the minimum detectable effect.
- **H3, skills generalise.** Open, with a low prior: no study tests a learned skill on another
  generating process, and reflection on noisy outcomes has not helped on real forecasts. Here: a
  skill built on development families lowers excess loss on held-out families by a stated share
  of its in-distribution gain, across pools, and does not raise it on the reversal family beyond
  the margin. Refuted if the gain is confined to the development distribution, or if G does not
  beat G-shuf, Empty, Fill and L-shrink. After EXP-0110: a note helps on new questions of the universe
  it was learned in, and beats its shuffled control; no note has been tried on another family.
- **H4, compression trade-off.** Mixed elsewhere: rules won on some tasks and cases on others,
  and a distilled rulebook swung from 0.03 to 0.98 across pools. Here: raw and retrieved
  experience lose more of their gain under a family shift than the distilled skill does.
  Refuted if the interaction is zero or reversed.
- **H5, hybrid reasoning.** Supported elsewhere where the structure is explicit; contradicted
  where the model supplies the likelihoods, and null at a frontier model's ceiling. Here: F-code
  beats D-high on dependent evidence at no greater cost, and at Level 2 the model's reading of
  source descriptors adds to a regression on the table alone when the semantic link is on.
  Refuted if the model's extracted structure is wrong often enough that F-code does no better,
  or if descriptors add nothing.
- **H6, active research.** Supported elsewhere in its first half (new information is what moves
  forecasts); choosing queries and stopping are weak below the frontier. Deferred to Phase 4.
- **H7, calibration against information.** Answered in direction elsewhere: a one-parameter
  correction is worth about 0.005 Brier and cannot add discrimination. It gets no confirmatory
  test of its own. S3 measures the sizes: one slope correction on the log-odds, fitted on
  development items and applied to every arm, with the three parts of §7.3 before and after.
  The reading would be overturned if a monotone map removed most of the excess loss.

A refutation is a result (rule 4). So is "the complex method adds nothing" (the brief, §6).

**What to expect, arm by arm** (priors for the pre-registrations, from stream 15c's table; all
from other models and mostly other tasks):

| Arm | Expectation |
|---|---|
| B, general instructions | About zero for generic advice (−0.02 to +0.03 Brier on real questions). A targeted line can be worth as much as the bias it names |
| C, structured reasoning in prose | Zero to harmful on judgement (+0.02 to +0.03 on real questions); helpful on stated arithmetic, less than a tool |
| D, worked examples | About zero, with a negative tail on reasoning models |
| E, raw experience | At most what a statistical fit on the same cases gives; better from summary statistics than from raw history |
| F, reflections after outcomes | Zero with a negative tail (−0.022 to +0.061 on real questions, none better); a drift of level |
| G, distilled skills | The one experience arm with positive evidence on forecasts (0.01 to 0.03 on a sum-form Brier, less on stronger models), with a large spread across pools, and much of it likely within reach of a short instruction |
| H, skill plus retrieved cases | At or slightly above the better of E and G on tasks with a checkable answer; untested with noisy outcomes |
| I, tools | The largest and most reliable gain where computation is the bottleneck; nothing at a ceiling; a loss where likelihoods are elicited |
| J, ensemble | 0.002 to 0.007 Brier: the variance removed, and no more |

## 10. The prospective track

**What it is for.** External validity: whether what helps on generated items helps on events
that have not happened. It is descriptive for a long time. With 172 episodes and an SD of paired
Brier differences near 0.12, the smallest difference detectable at 80% power is about 0.025,
larger than any prompt effect in stream 12. The track accumulates season by season.

**The ledger.** One append-only JSON Lines record per forecast with the brief's fields: forecast
time; question and resolution rule; information cutoff; a hash of the information packet; model
ID and the metadata the transport returns; prompt and skill hashes; raw probability and every
sample; the post-processed probability with the hash of the map; the reasoning; tokens and cost;
and the outcome when it resolves. A revision is a new record that points to the one it revises;
nothing is overwritten. Manifests of hashes go to `research/registry/seals/` and are pushed
before any outcome exists, as EXP-0048 does (rule 4).

**v0, before 2027-01-10 (decision 5).** S2's prospective arm has sealed its A1 calls on 172 releases
of October and November 2026 (interim seal, 2026-11-24). Their four labels come from the first
filings of the December 2026 quarter, read from a snapshot in about March 2027 (EXP-0048). S3 adds
only what its own measures need on those episodes: two further samples of the same call per
release, the complement question on a 60-release subset, and the hashes of the post-processing maps
to be scored (an average of samples; a recalibration map fitted on S2's clean quarter). It tests no
new method. It gives the noise term on real items, a prediction of the ensemble gain before the
outcomes exist, and a first out-of-sample test of H7's cheap half.

**v1, after Experiments 01 to 03.** The control and the two best arms, pre-registered with
predicted signs, on the next season's releases and on a second source.

**The second source: ForecastBench's question sets (decision 5).** Every second Sunday the benchmark
publishes 500 binary questions that have not resolved, with nightly resolutions, under CC BY-SA 4.0
(`karger-2025`). Its 250 "dataset" questions are built by template from public series (FRED,
DBnomics, ACLED and others), resolve by rule at 7 to 365 days, and have no market price to copy; the
first 250 outcomes arrive a week after each round. They are the primary set. The licence also covers
entrants' forecast sets. If those can be had for current rounds, a paired comparison with other
systems needs no submission and no account; when the spot check looked, the datasets repository held
them for the round of July 2024 only, and the site's direct downloads were not checked. S3's own
arms are paired with one another either way. Two things need the owner: pulling the files (rule 17),
and the information the model gets. Rule 7 forbids search, so the model receives a packet built by
code (the series history, the freeze value and its date). That is a handicapped configuration, and
is labelled so: the benchmark retired its own baseline board, the one without tools, on 2026-11-18.
At an SD of paired differences near 0.12, one round's dataset questions detect a difference of about
0.02 Brier and four or five rounds one of 0.01.

**Rules for both sources** (from `paleka-2025`, `alur-2025` and `karger-2025`).

- The question set, the scoring rule, the clip and the score of an unparsable answer are fixed
  before any outcome exists, and nothing is dropped afterwards; annulled questions are counted.
- Every arm sees the same information, and the packet's hash is recorded.
- Bars are fixed before the first round: always 0.5; the base rate by source and question type,
  computed by code; for market questions the price on the due date.
- Results are reported by stratum of base rate and of horizon, beside the base-rate forecaster.
- No ranking of arms is read before two disjoint forecast dates, and no "best arm" is reported
  without a fresh round.
- A sample of resolutions is checked twice, to estimate the rate of resolution error.
- No claim is made against superforecasters or professionals: the benchmark's own comparison
  rests on one human round of July 2024 on other questions. A claim is about forecasters who
  answered the same questions on the same date.

## 11. Minimal architecture

House style is kept: numbered scripts in `research/experiments/`, frozen once run, importing
earlier ones; outputs on the external drive under `s3/`; nothing packaged until three experiments
have run. The brief's modules map onto it as follows.

| Module of the brief | v0 |
|---|---|
| Environment generator | One script: families, exact posteriors, baselines, `check`. A version string per release, as with EarningsExam |
| Information renderer | One script: templates R0 to R2, perturbations, parser round trip. R3 later |
| Model adapter | One function, `ask(model, effort, prompt)` returning reply, usage and metadata. Behind it EXP-0027's headless transport (owner, 2026-11-29: no API key). It is the one place that would change if another transport were ever added |
| Forecasting strategy | A prompt builder per arm; every fixed text block has a SHA-256, as S2's skill block does |
| Tool interface | A two-step protocol: the model writes a form or an expression, code answers. Simulated query tools for Phase 4 |
| Experience and memory store | JSON Lines on the drive: episode, forecast, outcome, reflection. Retrieval by code |
| Skill manager | Skill texts with version and hash; the ledger of every version scored |
| Experiment runner | EXP-0023's outbox and inbox with canaries; resumable |
| Evaluation engine | §7 as functions with tests. Brier, log loss and the calibration table after `../Foundry/tools/tools/stats.py`; the paired bootstrap after `../Foundry/ResearchOS/researchos/compare.py`, clustered on the latent item |
| Forecast ledger | §10 |
| Research notebook | The registry, the changelog and this file |

**Run record per call:** commit, environment version, seed, item, rendering, arm, prompt hash,
skill hash, model ID, effort, transport, time, raw reply, usage, parsed probability.

**Drift.** Model IDs are pinned and every piece of version metadata the transport returns is
logged. A sentinel set of 30 fixed Level 1 items, five samples each, is run at production
settings before and after every batch of an experiment, and before each prospective seal. (Ten
samples and a weekly run were the figures before the transport was decided; the allowance buys
this much.)
The first run is the reference, and two back-to-back runs at the start set the alarm. Tracked:
excess loss against the posterior; the mean log-odds and its spread (the hedge); the share of
answers that parse; output length; and a two-sample test of the answers against the reference.
On an alarm the control arm is run again before any contrast is read, and it is recorded in the
changelog. The reasons: under one alias a model has changed a great deal between snapshots
(`chen-2023`); pinned snapshots have looked stable; and this roster's vendor has reported
infrastructure faults that degraded replies under unchanged names for weeks and that its own
evaluations missed (§3.2).

## 12. Models and transport

Facts about the API are from the reference bundled with Claude Code (cached 2026-11-03) and are
to be checked on the live pricing page before any spend.

- **Sampling cannot be set on any current Claude model**: temperature and the like are rejected.
  Repeated samples at the model's default are the only source of variation, on either transport.
- **Reasoning cannot be switched off on Opus 5.5.** Effort, from low to max, is the one control,
  and hidden reasoning is billed as output. So "direct forecast" means "probability only, at
  effort low", and the amount of reasoning is read from billed output tokens.
- **On this transport effort is set by the CLI's `--effort` flag, not by the definition's effort
  line** (EXP-0085, 2026-11-29). On ten large Level 1 items a call billed 457 output tokens with
  `--effort low` and 2,928 with `--effort max`, and about 600 under either definition with no
  flag. Claude Code's documentation gives the effort field of a definition as applying "when
  this subagent is active" and is silent on a session started with `--agent`; it gives `medium`
  as the default for Opus 5.5 (model configuration and sub-agents pages, read 2026-11-29). So a
  call without the flag runs at the default, whatever its definition says: both arms of
  EXP-0083 did, and so do S2's headless calls, whose definitions say `high`. S3's arms name
  their effort on the command line.
- **The headless transport adds context that cannot be removed without a key**: one sentence of
  the Agent SDK, the account's e-mail address, today's date, the stated knowledge cutoff and a
  directory path (EXP-0027), and by 2026-11-29 an environment block as well: platform, shell, OS
  version, and notes on a scratchpad and on downloads (EXP-0083). None of it bears on a generated
  item; all of it is in every call, about 1,200 tokens, written to a cache that no later call
  reads.

| | A: S2's headless transport | B: API key for S3 |
|---|---|---|
| Spend | None beyond the subscription | Pilot about $380 as planned, about $200 in a lean version, up to about $1,530 on Opus 5.5 with every arm at list price; Haiku 5.5 costs a fortieth of Opus 5.5 (§13) |
| What it competes with | S2's runs, WP5's seal and the working sessions, on one allowance (EXP-0029 was cut by it) | Nothing |
| Controls | Effort per definition; no batch, no caching control, no reasoning-off for Sonnet | Effort per request, batch at half price, cached prefixes for long contexts, structured replies |
| The tool arm | Two-step protocol only | The same, or server-side code execution |
| Context | Harness text in every call | Only what we send |
| What a result is | "Claude Code subagent, no tools" (methodology §10) | A bare API result, the surface a reusable engine would run on |
| Other vendors | Not possible | Possible later, with their keys |

**Decided (owner, 2026-11-29, verbatim: "不使用api key 使用claude进行").** No API key. S3 runs on
Claude through the subscription, on S2's isolated headless transport (EXP-0027): one fresh
process per item, no tool offered, the definition passed inline, the raw reply and the usage
kept. Column A is the plan. The table stays as the record of what was weighed; the draft of
2026-11-27 had recommended B.

**What the choice costs, to be said with every result.**

- A result is a "Claude Code subagent, no tools" result, not a bare API result (methodology
  §10). An engine that other systems call through the API would have to be measured again on
  that surface.
- Every call carries the harness's own context (above).
- The scarce resource is the allowance, shared with S1's and S2's sessions and with S2's dated
  runs. Three literature agents exhausted a five-hour window on 2026-11-27.
- There is no batch and no control of caching: an arm with a long context pays for it in every
  call.
- One vendor. Work across models is the Claude ladder and, after 2026-12-15, the open-weight
  models on the drive (decision 6). Those matter more now: they cost no allowance and give
  token probabilities.
- The tool arm is the two-step protocol of F-code. A model that runs its own code is not on
  offer.

**Models (owner, 2026-11-29: "使用opus模型").** Claude Opus 5.5 only, at effort low and high. There
is no second Claude rung: the Sonnet arms the draft had for Experiment 01 are dropped. The
effort-low arms use one definition that differs from the roster's in the effort line only,
`roster-claude-opus-5-5-low.md`, created on 2026-11-29, and pass `--effort low` on the command
line, since the line alone does nothing here. Whether a weaker model fails where Opus
does not, which is part of RQ5, is left to the open-weight models on the drive after 2026-12-15,
one MLX job at a time (decision 6): they cost no allowance and give token probabilities.

**Pacing.** Every model run goes through the resumable outbox (EXP-0023's `emit` and `ingest`,
EXP-0025's loop, EXP-0027's isolated call), three processes at a time (rule 19). A run stops at
the first usage-limit error and is resumed after the reset; a call that got no answer is simply
asked again, and nothing is answered twice. No S3 batch starts while one of S2's dated runs or
WP5's seal is in progress. S3-a has measured a call (§13): about 2,000 tokens and 10 seconds
for a short item, 3,000 to 6,700 tokens and 16 to 35 seconds for a Level 2 item, 9 to 18 calls
a minute with three in flight, and no usage limit met in the first 1,022 calls, made between
22:48 on 2026-11-29 and 00:26 the next day. The proposal stays at no more than 1,500 calls in a
day (decision 2).

## 13. Cost

Measured where S3-a has measured, planning values elsewhere. The first table of this section in
earlier drafts gave API prices by model; with one model and no key, only the scale is of
interest: at list price the 1,022 calls of EXP-0083 and EXP-0085 come to $39.08, $12.80 a million
tokens, since the harness writes its input to a one-hour cache at twice the input price and reads
none of it back, and hidden reasoning is billed as output. The 384 calls of EXP-0087 come to
$21.72.

| Step | Calls | Tokens a call | Tokens | At list price, for scale |
|---|---|---|---|---|
| S3-a, done (EXP-0083, EXP-0085, EXP-0087) | 1,406 | 2,000 (Level 1) to 6,700 (a Level 2 table), measured | 4.6 million | $61 |
| Done 2026-12-03 to 12-07: views (EXP-0100), words (EXP-0104), the two-types universe and experience (EXP-0102, EXP-0105), the clean quarter with a ledger (EXP-0088), the prospective forecasts (EXP-0089) | 1,606 | 2,100 (a view) to 17,000 (a release), measured | 16.5 million | $157 |
| Done 2026-12-07 and 08: written lessons (EXP-0106), undeclared cues (EXP-0107), the guard (EXP-0108), long documents (EXP-0109) | 828 | 1,900 (a short item) to 12,800 (a guarded note), measured | 4.0 million | $41 |
| Done 2026-12-08: the loop, once round (EXP-0111) | 675 | 3,700 (a forecast) to 5,100 (a note after turned outcomes), measured | 2.8 million | $33 |
| Done 2026-12-08: Experiment 03, confirmatory (§8, EXP-0110) | 1,116 | 3,600 (an item) to 12,900 (an item with the cases), measured | 8.2 million | $90 |
| Done 2026-12-10: the model where only outcomes teach, no experience (EXP-0114) | 162 | 2,800 (told the rule) to 3,900 (a ledger, not told), measured | 0.54 million | $7 |
| Done 2026-12-10: the loop there, with 20 cases (EXP-0115) | 1,080 | 2,600 (a past case) to 6,500 (a note after turned outcomes), measured | 3.7 million | $41 |
| Done 2026-12-11: Experiment 03's second confirmatory test (§8, EXP-0116) | 1,296 | 2,800 (told the rule) to 6,700 (an item with its cases), measured | 5.8 million | $66 |
| Experiment 01, redrawn (§8) | 1,920 | 3,000 to 8,000 | about 11 million | about $140 |
| Experiment 02: the probe; blocks 1 and 2 if it earns them | 288; up to 3,800 | about 2,400 | 0.7 million; up to 9 million | $9; up to $115 |
| Experiment 03, core | 6,200 | about 5,000 | about 31 million | about $400 |
| Sentinel, eight runs of 150 | 1,200 | 2,000 | 2.4 million | $30 |
| Prospective v0 | 400 | 14,400 (EXP-0036) | 5.8 million | $75 |
| The pilot | about 15,200 | | about 65 million | about $830 |

- **The plan on the subscription (the owner's decision of 2026-11-29)** is the last row: about
  15,200 calls and 65 million tokens, where the draft of 2026-11-29 had 16,500 and 77 million at
  planning figures. S2's largest run was 11.4 million tokens over two days (EXP-0036). All arms
  of Experiment 03 (about 24,000 calls) are not planned.
- **What a call costs is now known:** the harness's own context is about 1,200 tokens of every
  call, and hidden reasoning is 400 tokens for a Level 1 item, 1,200 to 1,900 for a Level 2
  item from tallies and 3,800 from a table, at the default effort.
- **Effort is the main lever, and it has a price in lapses** (§8): low saves a fifth of a Level
  2 call, and max doubles the tokens of a Level 1 call (five times the output).
- **To 2026-12-10 S3 has made 6,873 calls and used 40.3 million tokens ($431 at list price).** The
  rows below the "done" rows are the plan of 2026-11-30 and have not been
  redone for what the last week found: Experiment 02 is now one probe, and Experiment 03's cells
  are those of §8. The account's 5-hour limit, not the plan's total, sets the pace: it stopped the
  runs four times between 2026-12-03 and 2026-12-07, at about 6 to 9 million tokens of calls a window with S1's and S2's
  sessions active.
- **A ledger adds about a quarter to a call** (EXP-0087: 1.23 to 1.31 times the tokens of a
  probability-only call to the same items). If decision 10 is taken, the rows above that ask
  for forecasts on generated items grow by up to that much; the planning figures were not
  redone for it.
- **Levers if it is too much, in the order they would be pulled:** six pools of 40 items in wave
  2 of Experiment 03 is already the floor, so next comes dropping wave 1's D0 and the second
  wording of the control; Experiment 02's block 2; two further samples instead of three in the
  prospective seal.
- **For scale:** the registered study of lessons and luck made 124,000 calls to eleven models
  for $543 (`nakayashiki-2026`).

## 14. Rules this sub-study touches

- **Rule 2 and methodology §3.** Generated items are clean by construction. On approval the
  "clean" row gains the words "or generated at random by code from a known process".
- **Rule 5.** The holdout is a fresh draw per frozen configuration.
- **Rule 7 and methodology §2.** The commercial part is reopened for S3, as it was for S2, on
  the same headless transport and with no key (owner, 2026-11-29). The roster's system prompt
  ("Answer only from the text in the message") is the right one for S3. Applied on 2026-11-29,
  on the owner's two instructions: rule 7 and methodology §2 each gained a sentence for S3
  (Claude Opus 5.5 only, headless, no key, the roster definition and its effort-low variant).
- **Rule 8.** Rule forecasters by code before any reply is read.
- **Rule 12.** Nothing licensed is needed for the core. A key lives in an environment variable,
  never in the repo (as `EDGAR_IDENTITY` does); S2's lesson from EXP-0044 applies: scrub ledgers.
- **Rule 17.** The pilot downloads no model and pulls no data. ForecastBench's question sets
  for the prospective track would be a pull, and are decision 5.
- **Rule 19.** At most three agents in parallel; on the headless transport S3 queues behind S2's
  dated runs.
- **Methodology §10, to add on approval.** Not claimable: that a result on generated items
  measures forecasting skill in the world; that a skill which helps in generated worlds helps on
  real questions; that a finding on one vendor's models holds for another's.

## 15. Order and timing

| Step | Needs | Earliest |
|---|---|---|
| S3-0 literature pass, spot check | Nothing | Done 2026-11-27 |
| Transport | The owner | Settled 2026-11-29: no key |
| S3-a, the parts with no model: environment, renderer, scoring | Nothing | Started 2026-11-29 with the environment (EXP-0080) |
| Model | The owner | Settled 2026-11-29: Opus 5.5 only |
| S3-a, the parts that call a model: transport check, two headroom probes | The owner's two instructions; the effort-low definition | Done 2026-11-30 (EXP-0083, EXP-0085) |
| The revision after S3-a (decision 9), and explanation as a question (decision 10) | The owner | Accepted 2026-12-03 |
| The explanation probe on generated items | The owner | Done 2026-12-01 (EXP-0087) |
| The views of Experiment 02's probe (EXP-0100); the two-types universe of Experiment 03, its headroom probe and the probe of experience (EXP-0101, EXP-0102, EXP-0105); items whose rates are given in words (EXP-0103, EXP-0104) | Nothing | Built in parallel on 2026-12-03; run by 2026-12-07 |
| The freeze (decisions 1 and 7) | The owner; the revision written into §8 in full | — |
| Experiment 01, redrawn | The freeze; its pre-registration pushed | The week after the freeze |
| Experiment 02 | Experiment 01's default arm | Weeks 2 to 3 |
| Written lessons, undeclared cues, a guard against luck, long documents (EXP-0106 to EXP-0109) | Nothing | Done 2026-12-08 |
| The loop, once round (EXP-0111); a universe whose lesson is in the outcomes (EXP-0113, no model) | Nothing | Done 2026-12-08 |
| The model in that universe (EXP-0114), then the loop there with 20 cases (EXP-0115) | Decision 13, approved 2026-12-10; EXP-0115 behind EXP-0114's gate, which held | Done 2026-12-10 |
| Experiment 03, second confirmatory test (§8, EXP-0116) | Decision 14; the owner's freeze; its pre-registration committed and pushed before the first call | Done 2026-12-11: all ten verdicts supported |
| Experiment 03, confirmatory (§8) | The freeze (decisions 1, 7 and 12); its pre-registration committed and pushed before the first call | Done 2026-12-08 (EXP-0110) |
| Prospective v0: the form tried on the clean quarter (EXP-0088), then the seal (EXP-0089) | Decision 5, approved 2026-12-03; the commit and push of the manifest are the owner's to order | EXP-0088 done 2026-12-06; EXP-0089 made and sealed 2026-12-07 |
| Experiment 03, wave 1 | Experiments 01 and 02 | Weeks 3 to 4 |
| Experiment 03, wave 2 | Wave 1; the loop scripts | Weeks 4 to 6 |
| Phase 4 probe, Level 3, more models | Their gates (§8) | After the pilot's report |

WP5's seal and S2's dated runs come first wherever S3 shares a resource with them. On the
subscription the weeks above are the earliest possible and not a forecast: the pace is set by
the allowance (§12). The pilot ends with a report under `reports/`, whatever its verdicts.

The brief's deliverables against these steps:

| Deliverable (the brief, §11) | Where it comes from |
|---|---|
| 1. A benchmark that can grow | The environment, by version: v0 in S3-a; Levels 2 and 3 and new families after |
| 2. A reproducible experiment and scoring framework | S3-a's scripts and §7 |
| 3. Findings on probabilistic reasoning and information processing | Experiments 01 and 02 |
| 4. A failure taxonomy | §7.9, filled by Experiments 01 and 02 |
| 5. Forecasting skills validated on independent items | Experiment 03's frozen artefacts and their holdout results |
| 6. Inference-time methods compared at equal cost | Experiment 03 against the frontier of §7.7 |
| 7. A prospective data set | §10, from v0 |
| 8. An engine other systems can use | After the pilot: whatever the experiments support, and no more. Packaging for ResearchOS is Phase IV of the roadmap |

## 16. Decisions for the owner

1. **Freeze the plan with this scope**: a pilot of S3-a and Experiments 01 to 03 on the
   subscription, with Phases 4 and 5 behind gates. S3-a's measurements ran on the owner's two
   instructions of 2026-11-29; no confirmatory experiment is pre-registered or run before the
   freeze. Recommended after decision 9: the experiments of §8 are then rewritten to the
   revision and the plan is frozen on that text.
2. ~~**Transport and budget.**~~ Settled 2026-11-29 ("不使用api key 使用claude进行"): no API key; S3
   runs on Claude through the subscription, on S2's headless transport. Still the owner's to
   set: how much of the allowance S3 may take. Proposed: at most 1,500 calls a day, never while
   an S2 dated run or WP5's seal is in progress, and the core version of Experiment 03 (§12,
   §13). S3-a made 1,022 calls in under two hours of running and met no limit.
3. ~~**Models.**~~ Settled 2026-11-29 ("使用opus模型"): Claude Opus 5.5 only.
4. **Rule changes.** Applied 2026-11-29 on the owner's two instructions: the S3 sentence of
   rule 7 and of methodology §2, and one effort-low definition; both sentences were corrected
   on 2026-11-30 to say that S3 names effort on the command line (§12). Still for the freeze:
   the two wording changes of §14 to the methodology (the definition of clean; three lines of
   §10). For the owner to note beyond S3: S2's headless calls ran at the default effort, medium,
   while their definitions say high.
5. **Prospective track**: seal v0 on S2's prospective episodes before 2027-01-10. **The seal is
   approved (owner, 2026-12-03); EXP-0088 tried its form on the clean quarter and EXP-0089's
   404 forecasts are sealed: their manifest of hashes and the registry entry that holds their
   predictions were committed and pushed on 2026-12-07 on the owner's word. ForecastBench's files
   were pulled on 2026-12-12 on the owner's word ("好的，都做吧"; EXP-0117); the packet, which needs the
   series' history and so a further pull, is still open.** On the
   subscription, two further samples per release instead of three, and the complement question
   on 60 releases: about 400 calls and 6 million tokens. And, for v1, pull ForecastBench's
   fortnightly question sets (CC BY-SA 4.0) and answer them from a packet built by code, without
   search (§10). Recommended; the pull is the owner's to approve (rule 17).
6. **Open-weight models as a second family** after 2026-12-15, in the MLX queue. Recommended,
   and more so without a key: they cost no allowance and give token probabilities.
7. **What is held out** (§5.6): families F5 to F7 and the two finance domains. It is fixed at
   the freeze and cannot be changed after development starts.
8. **Experiment numbers**: EXP-0080 to EXP-0089 are held for S3 in the registry, so that the
   three sub-studies do not collide, and EXP-0100 to EXP-0119 since 2026-12-03.
9. **The revision after S3-a** (§8), **accepted by the owner's word of 2026-12-03** ("其他的东西
   都都一起推进"): Level 1 as the sentinel set; Experiment 01 redrawn around
   lapses and their repairs; Experiment 02 behind a probe of 288 calls; Experiment 03 on a
   universe that leaves something to learn. Recommended. The alternative is to stop the
   generated track at the sentinel and move its weight to documents and to the prospective
   track. This draft does not recommend it: the brief's question about learning from experience
   would then have no known optimum to be scored against, and the one gap S3-a found that
   experience could close lies in a generated universe.
10. **Explanation as a question of S3, and the ledger as its instrument** (§8, the explanation
    probe; the owner, 2026-12-01: "…并且给出 P 的解释"). **Accepted with decision 9 on 2026-12-03.**
    Proposed then: the question is added beside the
    brief's five; S3 asks for every forecast with a ledger wherever the item can carry one; an
    open item gets a line for what it leaves open; and the three further tests are taken in
    this order: the counterfactual one with the redrawn Experiment 01, the judged one with
    Experiment 02's probe, the prospective one with the seal of decision 5, where each sealed
    forecast then carries its ledger. Recommended. It adds about a quarter to the calls it
    touches. The seal is the only place where "forecasts well" and "explains its probability"
    can be tested together on real outcomes, and it closes on 2027-01-10. (Done since: the
    judged test, EXP-0104; the prospective one, EXP-0089. The counterfactual test was dropped:
    on generated items the model is exact, so it could not fail.)
11. **What the week of 2026-12-03 changes** (§8, "Six more measurements"): Experiment 02 as
    one probe of undeclared cues (done 2026-12-07, EXP-0107: none is heeded);
    Experiment 03 on EXP-0101's universe with the types dealt
    again as its control and the cells listed there; `C2r` as that benchmark's held-out
    reversal (with decision 7). Recommended. Then the freeze (decision 1) on a §8 rewritten to
    these.
12. **Freeze Experiment 03 as a confirmatory test** (§8, "Experiment 03, confirmatory"), with
    decisions 1 and 7: 162 items in three strata that nothing was developed on, the two finance
    stories and the reversed link among them; four hypotheses with their signs; 1,116 calls and
    about 8.5 million tokens. Before its first call the pre-registration, with the seeds, is
    committed and pushed. **Frozen by the owner 2026-12-08** ("冻结"). This settles decision 7 for
    the finance stories and the reversed link, which the run has spent; the rest of decisions 1 and 7
    (the plan as a whole, families F5 to F7) stays open. Run and scored the same day.
13. **Model calls in the universe whose lesson is in the outcomes** (EXP-0113; §8, "The loop, once
    round"). First a probe of 100 to 200 calls: does the model use the rule when it is stated, and what
    does it assume when it is not? If that leaves room to learn, EXP-0111's comparison again with 20
    cases. Recommended: it is the first fair test of the brief's loop. The owner's "好的" of 2026-12-08
    covered building the universe by code, and no call. **Approved 2026-12-10 ("好的").** The probe is
    done and its gate held (EXP-0114); the comparison is done (EXP-0115).
14. **What follows the loop** (§8, "The loop, once round"; EXP-0115). The loop beats a careful look and
    not a plain read, so it is not proposed as an arm of a confirmatory test. What EXP-0115 shows strongly
    is that the model learns from outcomes, as far as they carry and no further, and names in its ledger
    what it learned. A confirmatory test of that would move Experiment 03's design to this universe:
    fresh draws, 20 cases in the context, a note after reading them, the same with the outcomes turned,
    and every ledger read for the numbers it names; its rules written before any call and frozen by the
    owner, at about 1,000 calls and 4 to 5 million tokens. Recommended: it turns the probe into a claim,
    on both halves of the owner's question (whether the model forecasts well, and whether it can account
    for its probability). Drafted on 2026-12-11 as EXP-0116, at the owner's request to see the
    pre-registration first ("好的"): one item a pool, so 54 pools a stratum and 1,296 calls, about 5.9
    million tokens, which buys a test that holds up if the effects shrink by a sixth. **Frozen by the
    owner on 2026-12-11** ("好的"), after a fresh agent's review, with 54 items a stratum. **Run and
    scored the same day: all ten verdicts are supported** (§8).
15. **A track record on real releases** (§8, "Real releases: learning from a track record"; EXP-0118).
    Drafted 2026-12-12 at the owner's word ("好的，都做吧"): 344 calls, about 6.7 million tokens, on S2's clean
    quarter, with D on file. Recommended: it is the first test of learning from outcomes on real questions,
    and the only way to a sealed arm on the next quarter before 2027-01-10. Its calls need the owner's
    approval, recorded in the entry: **given 2026-12-14 ("好的").** **Run the same day: the model does not move
    its answers the way its record says** (§8), so the sealed T arm is not proposed. Proposed instead, as a
    probe: the record summarised by code, to tell "cannot read a calibration from it" from "will not use it".
16. **A stated calibration on real releases** (§8, "Real releases: a stated calibration"; EXP-0119). Drafted
    2026-12-22 at the owner's word ("都做"): N asked again and S, the record counted by code, 344 calls, about
    6.5 million tokens, about $58. Recommended: it settles what EXP-0118 left open, and with it whether the model's
    account of P can take in a calibration. Its calls need the owner's approval, recorded in the entry:
    **given 2026-12-22 ("好的").** **Run the same day: the model uses a stated calibration, a little** (8.5% of
    code's move, upward only; base rates a point nearer; S less N -0.005 Brier [-0.010, -0.001]; §8). Open for
    the owner: an S arm sealed on EXP-0089's releases before 2027-01-10. **Drafted 2026-12-22 at the owner's
    "好的" as EXP-0150** (N asked again beside S, 344 calls, about 6.2 million tokens; §8); its calls approved
    the same day ("好的") and run; sealed and its manifest pushed the same day on the owner's "好的".

## 17. What would change this plan

- **The headroom probe finds the ceiling everywhere at Level 1**, dependent evidence and effort
  low included. Level 1 becomes the sentinel set, Experiment 01 shrinks to a confirmation, and
  the pilot's weight moves to Level 2, the semantic prior and the planted regularities. **This
  happened (2026-11-29 and 30), and at Level 2 with a stated universe as well; §8 has the
  revision it led to.**
- **Noise is most of the gap.** The main lever is aggregation; the experience arms lose
  priority, and two samples per item are not enough.
- **F-code matches the oracle.** For stated evidence the engine is "extract, then compute", and
  the research moves to where extraction is hard: reliability in words, descriptors, structure
  that is not stated.
- **Model-written renderings fail the extraction check.** Experiment 02 stays with templates and
  reports that limit.
- **No learned artefact beats its placebo on development items.** Wave 2 stops there, as a
  finding, and the question returns to S2's real episodes.
- **The forms of dependence do not differ** (Experiment 01). The one small study behind that
  design did not hold, Level 1 has no subject left, and the pilot moves to Level 2 as above.
- **Repeated samples do not vary, and neither do equivalent renderings.** There is no noise to
  remove; the frontier is flat and the arms are compared on information alone. The first half
  happened at Level 1 (identical repeats); at Level 2 repeats differ where one of them lapses,
  which is what a second sample is for in the redrawn Experiment 01.
- **Planted moves nothing** (Experiment 03). The model does not read its memory in this
  set-up, and the memory arms are redesigned before anything is concluded from them.
- **Neither a key nor allowance is available at the planned size.** The core versions run, on
  one model.

## 18. Open questions

1. Does anything learned in generated worlds carry to real questions? Only the prospective
   track can say, and its power is low for years.
2. What is the right reference at Levels 2 and 3 when the model's own prior over processes is
   unknown? The draft uses the hyperprior of the generator and reports two more references.
3. How to show that a model-written report carries no more and no less than its facts, beyond
   the extraction round trip?
4. What does "equal compute" mean when reasoning is hidden and varies: billed tokens, dollars or
   calls? The draft reports all three and compares on billed tokens.
5. Can an "intuitive" judgement be measured on a model whose reasoning cannot be switched off?
6. Does the wording of the question (a percentage, odds, a bet) move the answer more than the
   interventions do?
7. How stable is any of this across model versions? The sentinel set measures it; nothing can
   prevent it.
8. Is one vendor enough for a claim about "LLMs"? Under the present rules the claim is about
   Claude.
9. Is a packet built by code a fair way to answer public forecasting questions, when every
   current leaderboard entry searches? It keeps rule 7 and holds information equal across arms;
   it also measures a configuration nobody would deploy.
10. Does chance carried by one lesson compound when lessons accumulate? The one study of it
    stopped at a single lesson.
11. Do the sizes found on other models (§9) hold for Claude Opus 5.5? Almost nothing in the
    literature pass was run on it.
12. Is a lapse a property of the item or of the call? In the probe one item drew the same
    wrong answer in five replies across three arms, and others erred once; there are too few to
    say, and the repairs differ with the answer.
13. Is the model's indifference about what is unstated a default to be corrected, or the right
    answer to an underdetermined question? The reference of the universe scores it as a gap;
    only the gap to a reader who has seen the universe is of interest.
14. Is an account that computes to the answer the way the answer was reached? On generated
    items the two cannot be told apart from one reply: the account is exact and so is the
    answer. The counterfactual test and the cross-call test of EXP-0087 bear on it and do not
    settle it.
15. Why does the model fall behind code with five worlds and not with twenty? The cases hold
    89% of the lesson and it takes 38%, in two pools of six almost nothing. Whether it is
    caution with few cases or a different reading of them is not known. (By pool the distance from
    code was itself open, +0.156 [-0.031, +0.342], EXP-0112. With 27 fresh pools it holds and is
    smaller, +0.116 [+0.042, +0.189]: 79% of the gap removed against 91%, EXP-0111. With twenty cases
    EXP-0110 has 91% against 97%, a difference it did not test. The reason is still not known.)
16. Is the level of a real forecast a view of the world or a habit of answering? The stated
    base rates are low, and so is the complement: yes and no sum to 0.92 on two questions.
    A map can correct a habit; it cannot correct a view that changes with the quarter.
17. What is a right explanation of a forecast that has no reference? On real questions a
    ledger's lines are judgements. They can be scored only in bulk and after the fact: whether
    lines that pointed one way were followed by that outcome more often than not.
18. Why do notes that claim nothing move the answers as far as notes that claim something? In
    EXP-0108 general advice ("shrink", "stay near the base rate") moved them by 0.14 log-odds on its
    own. If advice with no content is not neutral, "no notes" and not "harmless notes" is the
    right fallback for a guard.
19. Why does going through the cases one at a time cost? Twice a note written after that passage did
    worse than a note after a plain read (+0.039 in EXP-0111, +0.127 in EXP-0115), and neither probe
    tested it. With its own scored forecasts beside the cases, the same passage cost nothing.

## Sources

Every source cited above has a row in its stream's CSV; a short name in code type has a note in
`research/literature/papers/` that says which version and which sections were read. A name
followed by "triaged" was read in part or in abstract and has a row only.

| Stream | Synthesis | Notes |
|---|---|---|
| 15a, 27 rows | `streams/15a_probabilistic_reasoning.md` | `rodriguez-2026-bnqmark-bayesian-network-inference.md`, `filbry-2026-prompts-to-posteriors.md`, `mu-2025-who-is-more-bayesian.md`, `benjamin-2019-errors-probabilistic-reasoning.md`, `chen-2026-llms-not-consistently-bayesian.md`, `falck-2024-martingale-in-context-learning.md`, `andrews-2026-dutch-books-language-models.md` |
| 15b, 28 rows | `streams/15b_forecasting_evaluation.md` | `karger-2025-forecastbench.md`, `satopaa-2021-bin-model.md`, `augenblick-2021-belief-movement.md`, `paleka-2025-pitfalls-evaluating-forecasters.md`, `alur-2025-aia-forecaster.md`, `chen-2023-chatgpt-behavior-drift.md`, `mellers-2014-geopolitical-forecasting-tournament.md` |
| 15c, 29 rows | `streams/15c_inference_time_learning.md` | `jia-2026-experience-memory-controlled-evaluation.md` (cited as `jia-2026-experience`; `jia-2026` alone is stream 08's HindsightBench note), `nakayashiki-2026-lessons-from-luck.md`, `chang-2026-forecastcompass-factor-memory.md`, `huang-2024-llms-cannot-self-correct.md`, `zhang-2026-ace-agentic-context-engineering.md`, `zhao-2024-expel-experiential-learners.md`, `grand-2026-battleship-information-seeking.md` |
| Earlier streams | `streams/12_forecast_prompting.md`, `streams/08_blind_replay.md` | `schoenegger-2025-prompt-engineering-forecasting.md`, `halawi-2024-human-level-forecasting.md`, `pratt-2024-forecasting-strategies.md`, `wu-2026-memtrial-trust-memory.md`, `paleka-2024-consistency-checks.md`, `mirzadeh-2024-gsm-symbolic.md` |

Limits the three reviewers state: many 2026 preprints without replication; several key effects
rest on tens of items; numbers that appear only in figures were not read; some classics were
opened only as abstracts (Grether 1980, Murphy 1973) or in working-paper versions (Benjamin
2019, Augenblick and Rabin). Facts about the Claude API in §12 and §13 come from the reference
bundled with Claude Code, cached 2026-11-03, and are to be checked on the live pricing page
before any spend.
