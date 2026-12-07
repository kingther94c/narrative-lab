# Stream 15c: learning at inference time, at matched compute; hybrids; and choosing what information to get (draft)

Sources checked 2026-11-27, for sub-study S3 "LLM as a probabilistic information processor"
(brief: `../../../docs/proposal/s3_v0.1.md`; this stream serves RQ3, RQ4 and RQ5, hypotheses H3
to H6, Phase 3 arms A to J, Phase 4 and pilot Experiment 03). Notes are in `../papers/`; all 29
rows are in `15c_inference_time_learning.csv`: 7 deep notes and 22 triaged rows. Already covered
elsewhere and cited, not repeated: stream 12 (`schoenegger-2025`, `halawi-2024` with its
ensembling table, `pratt-2024`, `sprague-2025`, `turpin-2023`, `lanham-2023`), stream 08
(`wu-2026` MemTrial, `gencay-2026`, `paleka-2024`), stream 05 (`mosbach-2023`). Streams 15a
(probabilistic reasoning on synthetic tasks, in-context learning of a process) and 15b
(forecasting benchmarks, scoring, recalibration) ran in parallel; where a finding belongs to
them it is marked. This draft is not merged into `../matrix.csv`.

The question the stream has to settle: with a commercial model reached only through its API,
which inference-time intervention is worth building into S3's Phase 3 (instructions, worked
examples, stored experience, reflections, distilled skills, tools, sampling), what must each be
compared against so that a gain can be called learning and not prompt length or extra calls, and
what is known about agents that choose which information to get.

## What the stream establishes

**1. Instructions against examples**

- **Empirical finding. On 2023 to early-2024 models, examples beat instructions.** Choosing
  exemplars alone gained more than 11% over a seed prompt against about 8% for the best
  instruction optimiser; optimised instructions lost more between validation and test than
  optimised exemplars; models imitated exemplars over instructions when the two conflicted (Wan
  et al., triaged; PaLM 2, Gemini 1.0 and 1.5). The DSPy line agrees: optimising demonstrations
  alone beat optimising instructions alone on most tasks, with one exception, tasks whose rules
  are conditional and cannot be shown in a few examples (Opsahl-Ong et al., lead).
- **Empirical finding. On 2025 models the order reverses.** Instructions evolved by reflection
  on trajectories beat jointly optimised instructions plus few-shot examples on six tasks, with
  a smaller validation-to-test gap and prompts up to 9.2 times shorter (Agrawal et al., triaged;
  GPT-4.1 Mini and Qwen3 8B). On an agent and a finance benchmark, putting as many training
  examples in context as fit gained 3.6 and 0.5 points where a distilled playbook gained 17.0
  and 12.8 (`zhang-2026-ace`; not token-matched).
- **Empirical finding. For reasoning models, worked examples add little and can hurt.**
  Retrieved high-quality reasoning traces for closely matched problems lowered accuracy for
  small reasoning models: roughly 6 to 16% for one example on AIME 2025 and up to 35% for three
  (Wang et al. 2025, triaged; 30 questions). On o1-preview, few-shot prompting was inconsistent
  and on average hurt, while a more detailed task description helped marginally (Nori et al.,
  lead). For strong instruction-tuned models, zero-shot chain of thought matched few-shot once
  an answer-extraction artefact was fixed, and noise in the exemplars did not matter (Cheng et
  al., lead). Converting the same examples into explicit insights, then solving without the
  examples in view, recovered a gain (GPT-4.1 on AIME 34.0 to 48.0; Wang et al. 2025).
- **Empirical finding. What examples transfer.** Mostly the task's format, label space and input
  distribution: random labels barely hurt classification (Min et al., lead); chain-of-thought
  examples with invalid steps keep 80 to 90% of the gain (Wang et al. 2023, lead); on MATH,
  problems without solutions worked as well as problems with solutions (Agarwal et al.,
  triaged). They transfer new information when there is some: overriding a prior (flipped
  labels) or learning a numeric function took many shots, and repeating 25 examples up to 1,000
  times gained nothing, so the benefit is information and not length (Agarwal et al.).
- **Empirical finding. Sensitivity.** Which examples and in what order still matters at 50
  shots: the best ordering for one subset of MATH was weak on another, and accuracy fell beyond
  about 125 shots on MATH and at 250 on GPQA (Agarwal et al.). Three optimised exemplars beat
  using all, and nearest or diverse selection did not beat random (Wan et al.). Retrieval of
  similar cases works largely by near-duplication: random successful cases gained 2.5 points
  against 19 for similar ones (`zhao-2024-expel`), and a memory system's gain correlated 0.72
  with within-dataset task similarity (Wei et al., lead).
- **Our reading.** For a current commercial reasoning model, a worked example is the wrong
  carrier for a strategy and the right carrier for facts about the data (formats, base rates,
  how reliable a signal has been). Arm D should therefore be split in two: examples that
  demonstrate a method on a task whose process is stated, and examples that are the data from
  which a process must be learned. The second is arm E under another name (stream 15a, theme 4).
- **Gap (this pass).** No comparison of instructions against examples for stated probabilities.

**2. Learning from experience without weight updates**

What each system stores, what it gained and what it controlled for. All gains are the authors'
own unless a re-evaluation is named.

| System (row or note) | Task and model | What is stored | Gain reported | Token or call control | Test information in memory | Out of distribution | Failure modes seen |
|---|---|---|---|---|---|---|---|
| Reflexion (triaged) | ALFWorld, HotpotQA, code; GPT-3.5, GPT-4 | Free reflections on failed trials of the same task | 130 of 134; HumanEval 91.0 against 80.1 | None | Yes: retries on the evaluated task; gold-answer grading on HotpotQA | Not tested | Below baseline when the signal is noisy (MBPP 77.1 against 80.1; 16.3% false-positive tests) |
| `zhao-2024-expel` | HotpotQA, ALFWorld, WebShop; gpt-3.5 | Successful trajectories plus rules distilled by GPT-4 | 28.0 to 39.0; 40.0 to 59.0 | None; prompt 2 to 3 times longer | No: disjoint halves, one attempt | HotpotQA to FEVER 63 to 70 | Reflections spoil distillation (29.0); stronger writer confound |
| Agent Workflow Memory (lead) | Mind2Web, WebArena | Reusable workflows from successes | +24.6% and +51.1% relative | Not in abstract | Online variant learns on test queries | +8.9 to +14.0 points as gap widens | See Ye et al. below |
| Dynamic Cheatsheet (triaged) | AIME, GPQA, puzzles; Claude 3.5 Sonnet, GPT-4o | Self-curated strategies and code | AIME 2024 23.3 to 50.0; Game of 24 10 to 99 | Empty-memory scaffold arm; vote of three | Yes: built on the test stream, no labels | Not tested | Scaffold alone gives 36.7; drops on MMLU-Pro (53.2 to 44.0); nothing for reasoning models |
| `zhang-2026-ace` | AppWorld, XBRL finance; DeepSeek-V3.1, GPT-5.1 | Itemised playbook, appended in code | Finance 69.1 to 81.9 with labels | Same model writes and reads; no filler | Offline no; online yes | Not tested | Below base without labels (FiNER 67.3); context collapse 18,282 to 122 tokens |
| ReasoningBank (triaged) | WebArena, Mind2Web, SWE-Bench; three models incl. Gemini-2.5-flash | Titled strategy items from self-judged successes and failures | +4.6 to +8.3 points | Compared with more rollouts | Yes: test stream, self-judged | Mind2Web cross-domain | See Ye et al. |
| Ye et al. re-evaluation (triaged) | WebArena and two more; GPT-5-mini | The two systems above | +1.5 points (p = 0.23) | Three runs, shuffled order | Yes | n/a | -4.5 points under random task order; variance up in 17 of 24 cases |
| GEPA (triaged) | Six program tasks; GPT-4.1 Mini, Qwen3 8B | One evolved instruction per module | More than double MIPROv2's gain | Rollout counts reported | No: test split held out | Cross-model +9.0% | Most budget spent on validation |
| Skills (SkillsBench, triaged) | 87 agentic tasks; 18 configurations | Human-curated or self-written procedures | Curated +16.6 points | Authors note the missing length-matched baseline | No | n/a | Self-written, no experience: -8.1 to -11.5 points |
| Stored rules against stored cases (Wang, Panaganti and Zhou, triaged) | ALFWorld, WebShop, ScienceWorld; three open models | Trajectories, abstractions, both, or compile on demand | 59.9 against 53.5, 49.0, 49.3 | Shared context budget; calls counted | No: held-out partition | Held-out tasks | A wrong rule is re-derived from the runs it shaped |
| `chang-2026-forecastcompass` | Prophet Arena, FutureX; GPT-5-mini, Gemini 2.5 Flash | Category-keyed factors and calibration rules | -0.026 [-0.044, -0.002]; -0.076 | Output tokens only | No: earlier weeks only | Later weeks; other model (figures) | Gain swings from -0.005 to 0.066 with one setting |
| Live-Evo (triaged) | Prophet Arena; GPT-4.1-mini and others | Weighted experiences compiled per task | 0.19 to 0.14; 0.01 on stronger models | None; twice the calls | Sequential; validated on the source task | Deep-research set 0.46 against 0.45 | No intervals |
| Self-reflection loop (Kacholia, triaged) | Metaculus; nine models | The prompt itself, rewritten after each batch | None: -0.022 to +0.061 | Mean of 5 in both arms | No: 87 training, 49 test | Test questions | Level drift +5 to +10 points; prompts grow 7.6% per round |

- **Empirical finding. Gains on tasks with a checkable answer are real in the authors' runs and
  shrink under controls.** One re-evaluation with three runs and shuffled order turned +1.5
  points into -4.5 and found that a newer model without memory already matched the earlier
  memory-enabled score (Ye et al.). One controlled testbed found the memories beat no memory in
  1 of 10 warm-up pools, lost to irrelevant filler of the same length (0.66 to 0.67 against
  0.800) and were matched by a 15-token instruction (`jia-2026`). One scaffold control showed
  that the prompt template with an empty memory gives half or more of a headline gain (Dynamic
  Cheatsheet: 23.3, 36.7, 50.0).
- **Empirical finding. Raw cases or distilled rules: it depends on the task, and stored rules
  carry a risk of their own.** Rules won on question answering and cases on procedures (36
  against 31; 50 against 55; `zhao-2024-expel`). With a clean holdout, stored abstractions were
  worse than stored trajectories in seven of nine settings, and compiling guidance per task from
  retrieved trajectories was best (Wang, Panaganti and Zhou). A distilled rulebook that scored
  0.97 to 0.98 on five development pools scored 0.03 to 0.98 on five fresh ones (`jia-2026`).
  Whole-memory rewriting can erase the memory (`zhang-2026-ace`). On domain knowledge and on
  real forecasts, distilled and structured memories beat stored cases (`zhang-2026-ace`;
  `chang-2026-forecastcompass`).
- **Empirical finding. What to store: verified successes, not self-diagnosed failures.**
  Storing incorrect self-outputs degraded performance, sometimes below zero-shot, and telling
  agents about their incorrect outputs sometimes hurt (Wu et al., StreamBench, lead). Memory
  grown from every trajectory, or from those an off-the-shelf LLM judged good, stayed flat or
  declined, while memory grown from ground-truth-checked ones kept improving (Xiong et al.,
  lead). Reflections fed into
  distillation cost 10 points (`zhao-2024-expel`). Skills written by the model without
  experience scored below no skills (SkillsBench).
- **Empirical finding. Feedback quality sets the sign.** With correct labels a playbook gained
  7.5 to 12.8 points on finance tasks; with execution feedback only, 3.8 to 8.0, and one task
  fell below the base model (`zhang-2026-ace`). Reflexion fell below its baseline where its
  self-written tests were unreliable.
- **Is there any study with noisy probabilistic outcomes as the feedback? Yes, six, all from
  2025 and 2026, and they do not support a confident prior.**
  1. *Real forecasts, prompt rewritten after reflection on outcomes.* Nine models, none
     improved; final minus initial Brier from -0.022 to +0.061 over 17 fits; one model
     significantly worse through an upward drift of its probabilities (Kacholia, thesis, 49
     test questions).
  2. *Real forecasts, factor memory.* -0.026 [-0.044, -0.002] and -0.076 [-0.092, -0.056] on a
     sum-form Brier, most of it present in a memory built from one week and never updated;
     Reflexion, Mem0 and Graphiti not distinguishable from no memory
     (`chang-2026-forecastcompass`).
  3. *Real forecasts, weighted experience bank.* 0.19 to 0.14 for GPT-4.1-mini and about 0.01
     for three other models, no intervals (Live-Evo).
  4. *Financial news to industry returns.* Five experience mechanisms, negative on average for
     one model and near zero for the other, sign changing with horizon (FinEvolveBench). Stream
     08's `wu-2026` found the same on portfolios: no learning agent beat equal weight, and
     outcome credit tracked the market, not the lesson.
  5. *Within-event memory.* A belief notebook carried across forecast dates lowered Brier for 6
     of 12 models, none significantly, and raised it significantly for two (Forecast-Dojo,
     lead; 15b's benchmark). Agents came to treat their own stored lessons as facts and stayed
     anchored on poor first forecasts (FutureSim, lead).
  6. *Synthetic, one link of the loop.* A lesson written from a chance failure of a sound
     decision moved 11.6% of next decisions to the worse option against 0.4% with an irrelevant
     item; nothing after a lucky success; 0.000 [-0.029, +0.029] for Claude Opus 5.5 and
     Sonnet 5.5 and up to +0.352 for other models (`nakayashiki-2026`).
- **Gap (this pass).** None of the six scores a learned memory against a known posterior, none
  has a token-matched or shuffled-outcome control on forecasts, and none tests transfer to a
  different data-generating process.

**3. Is the gain information or computation?**

- **Empirical finding. Reflection without outside feedback is neither.** It lowered accuracy at
  three to five times the calls (GPT-4 on GSM8K 95.5, 91.5, 89.0), and the published gains came
  from the evaluated item's own label deciding when to stop (`huang-2024`). A survey of the
  field reached the same conclusion for feedback from prompted models (Kamoi et al., lead).
  GPT-4 recognised its own wrong answers 2.9% to 46.1% of the time by dataset (Wang et al.
  2024, triaged).
- **Empirical finding. Part of what looks like learning is instruction content.** Moving the
  requirement that a feedback prompt introduced into the first instruction scored 81.8 in one
  call against 75.1 after self-correction (`huang-2024`). A 15-token instruction equalled the
  best distilled rulebook (`jia-2026`). A forecasting memory that helped contained rules such as
  "use vig-removed market probabilities as the default prior" (`chang-2026-forecastcompass`;
  that this rule carries the gain is our reading).
- **Empirical finding. Part is prompt composition.** Irrelevant filler of equal length moved
  the outcome more than the memory did, and four fillers differed among themselves by more than
  the claimed effect (`jia-2026`).
- **Empirical finding. At equal calls, sampling and averaging beats interaction.** A majority
  vote over 9 responses scored 88.2 against 83.0 for debate (`huang-2024`). At matched queries
  or tokens, voting matched or beat debate and Reflexion on five datasets, and those two could
  get worse with more budget as answers lost diversity (Wang et al. 2024). Majority voting
  accounts for most of debate's gains on seven benchmarks (Choi et al., lead). At equal
  thinking tokens a single agent was best or tied at every budget above 100 tokens (Tran and
  Kiela, triaged). On real forecasts an LLM that reads several forecasts and answers was worse
  than their mean (`halawi-2024`, stream 12; Murphy, triaged, as a preliminary result).
- **Empirical finding. Sampling gains are bounded and can reverse.** Voting helps where a
  single sample is right more often than not and hurts otherwise (Wang et al. 2024); more calls
  help easy items and hurt hard ones (Chen et al., lead); a vote of three gave nothing on AIME
  (Dynamic Cheatsheet). For probabilities the gain is small: 0.002 to 0.003 Brier at six
  samples (`halawi-2024`).
- **Empirical finding. More thinking has diminishing and sometimes negative returns.** Accuracy
  flattened beyond 1,000 to 2,000 thinking tokens (Tran and Kiela); extended thinking improved
  then declined, and parallel samples with a vote did up to 20% better at the same budget
  (Ghosal et al., lead); on a forecasting simulation higher reasoning effort helped up to
  "high", where the agent also made many more tool calls, and not beyond (FutureSim, lead).
  API thinking budgets are not spent as requested (Tran and Kiela).
- **Empirical finding. What reliably moves forecasts is new information.** Research tools
  lowered Brier for all 12 models tested, and step-to-step improvement ran from -0.007 in the
  lowest quartile of new evidence to -0.071 in the highest (Forecast-Dojo, lead), in line with
  `halawi-2024`.
- **Our arithmetic.** With a known posterior p* and outcome y drawn from it, the expected Brier
  of a forecast p exceeds the oracle's by E[(p - p*)^2], which splits into squared bias (mean
  forecast minus p*) plus the variance of p across samples. Averaging K independent samples
  removes the fraction 1 - 1/K of the variance and none of the bias. One paper reports a
  within-question standard deviation across trials of 0.094 on market questions (Murphy);
  squared, that bounds the gain from averaging five trials near 0.007 Brier, and near 0.0007
  for the 0.030 it reports with a structured belief state.

**4. Hybrid LLM plus probabilistic computation (H5)**

- **Empirical finding. Wins, where the structure is explicit and extraction is reliable.**
  - Probabilities stated in text: direct answers were "very low" and code written by the model
    (Python, Monte Carlo, ProbLog) solved almost every question with GPT-4, with extraction of
    the numbers at 100% (Nafar et al. 2024, lead; cf. stream 15a's `rodriguez-2026`).
  - A game with a samplable hidden state: belief, query choice and the ask-or-act rule in code
    lifted mid-tier models by 0.33 to 0.40 F1 and past the frontier model alone at about 1% of
    its cost; answering questions by code beat prose by 14.7 points (`grand-2026`).
  - Question asking: explicit information gain with hypotheses filtered in code gained 37.4
    points over direct prompting; chain of thought closed little of the gap (44, 55, 88), and
    beliefs left to in-context updating collapsed to 18 (BED-LLM, triaged).
  - Fine-grained evidence weighting: a factor network fitted to the model's own coarse
    judgements agreed with human preferences at F1 0.59 against 0.29 for GPT-4's stated
    probabilities; a plain count of supporting factors reached 0.53 (BIRD, triaged).
  - Small tabular prediction: LLM-elicited priors in a Bayesian linear model consistently beat
    in-context prediction (Capstick et al., lead).
- **Empirical finding. Losses and nulls.**
  - Open-ended evidence: Bayes' rule in code over LLM-elicited likelihood scores scored 65.73
    Brier Index against 70.38 for the model's own update, barely above the prior (63.08), with
    a tempering exponent of 0.35 chosen on the same 80 questions; asking for a likelihood
    ratio directly gave inflated, often wrong-signed weights (Murphy).
  - When the model must also choose the model class: adding explicit statistical models "does
    not consistently improve" on the plain LLM (BoxingGym, triaged).
  - At the frontier: GPT-5 gained nothing significant from code-side question or move
    selection (`grand-2026`).
  - On real forecasts, instructing the model to be Bayesian in prose raised Brier by 0.030
    (`schoenegger-2025`, stream 12), and BIRD lost to chain of thought on two of three sets
    with the weaker model (-2.8, -4.8 points).
- **Our reading.** The hybrid wins when three things hold: the hypothesis space can be
  enumerated or sampled, each piece of evidence maps to a quantity the code can use without the
  model inventing a likelihood, and the model alone is not already at ceiling. It loses at the
  likelihood-elicitation step. H5 as written ("LLM extracts, algorithm computes") is supported
  for S3's Level 1 and for Phase 4, and is an open question for Level 3 and for real text.
- **Gap (this pass).** No study feeds LLM-extracted features to a fitted logistic regression and
  compares its Brier with the model's own probability on forecasting questions.

**5. Choosing what information to get (triage depth)**

- **Empirical finding. Models below the frontier choose queries poorly; the frontier model is
  close to greedy information gain in one game.** Mid-tier models asked zero-information
  questions 14.6 to 18.5% of the time and spent their whole question budget at once; GPT-5 and
  people asked about 8 of 15 and rarely wasted one (`grand-2026`). Picking the most informative
  of the same candidate questions by judgement scored 47 against 88 for computed information
  gain (BED-LLM). Simulating answers a few steps ahead with an uncertainty reward gained 38.1%
  over direct prompting (Hu et al., triaged). Prompting a model to ask questions lowered
  clinical accuracy; a separate abstain-or-ask module improved it by 22.3%, still below full
  information (Li et al., MediQ, lead).
- **Empirical finding. Better queries are not better outcomes.** Selecting questions by
  information gain alone added 0.021 to 0.026 F1; the gain came from acting on a code-side
  posterior (`grand-2026`).
- **Empirical finding. Stopping is the weak point, and prompts do not fix it.** Agents judged a
  failing source's results useless 97 to 100% of the time and kept querying; a stated budget
  moved stopping to the deadline; a stopping rule in the prompt was followed at most partly; a
  rule enforced by the harness worked (Zhang et al. 2026, triaged).
- **Empirical finding. Learning from noisy rewards in context needs summarised history.** Only
  GPT-4 with chain of thought and externally computed sufficient statistics explored robustly
  (Krishnamurthy et al., triaged; 2023 models); algorithm-computed support let smaller models
  surpass larger ones on a bandit suite (Nie et al., lead).
- **Verified fact (designs seen), reusable for Phase 4.**
  - Environments as probabilistic programs, information gain by nested Monte Carlo, regret
    against the best of 100 random designs (BoxingGym).
  - Queries as deterministic functions of a latent state, answers through a binary symmetric
    channel with a closed-form information gain, a one-step lookahead ask-or-act rule
    (`grand-2026`).
  - Baseline ladder: direct prompting, chain of thought, even-split heuristic, computed
    information gain (BED-LLM); random and greedy-without-queries (`grand-2026`).
  - A source that fails and recovers under experimenter control, with a time-matched contrast
    that separates stopping on evidence from stopping on the clock (Zhang et al. 2026).
- **Gap (this pass).** No benchmark found in which sources differ in price, reliability and
  redundancy and the reference is expected improvement in a proper score per unit cost. One
  paper applies a value-of-information controller to multi-hop question answering under
  tool-call and token budgets (Fang et al., lead), without a known optimum.

## Gaps

"Searched" means a targeted web search on 2026-11-27 tried to find a counter-example and did
not.

- No experience-learning study scores a memory built from noisy outcomes against a known
  posterior in a synthetic environment. Searched three ways (reflection memory with a
  Bayes-optimal reference; agent memory with stochastic rewards and a known generating process;
  cue-learning tasks with trial feedback). Nearest: `nakayashiki-2026` (one lesson, a binary
  choice) and Reflection-Bench (a cognitive test, no memory system).
- No forecasting study has a token-matched, shuffled-outcome or instruction-equivalent control
  for its memory. Searched. Nearest: output-token counts in `chang-2026-forecastcompass`.
- No matched-compute comparison of instructions, examples and experience on stated
  probabilities. Searched.
- No test of whether a learned skill transfers to a different data-generating process.
  Searched for controlled out-of-distribution studies of skill libraries; found only authors'
  own claims on agent tasks.
- No hybrid of LLM-extracted features and a fitted statistical model compared on Brier with the
  model's own probability. Searched once.
- No acquisition benchmark with source-specific cost, reliability and redundancy and a
  value-of-information optimum. Searched once.
- Not searched separately: whether chance carried by one lesson compounds over an accumulating
  memory (the limit `nakayashiki-2026` states for itself).
- No experience-learning result on Claude Opus 5.5 or Sonnet 5.5 apart from that one-link test.

## Limits of this pass

- arXiv HTML pages were saved, converted to plain text by a local script and read directly, in
  the sections each note or row names. One thesis was read from its PDF through macOS PDFKit
  text extraction. Numbers shown only in figures were not read: the main bar chart of
  `zhao-2024-expel`, all curves in Wang et al. (2024), the transfer and memory-ablation figures
  of `chang-2026-forecastcompass` and FutureSim, the heat map of Nori et al.
- Triaged rows rest on the abstract plus the sections listed in each citation; Krishnamurthy et
  al. on the abstract alone.
- Web searches run (2026-11-27): forecasting agents with memory of resolved questions;
  self-evolving forecasting agents; memory with stochastic outcomes and spurious lessons;
  placebo and token-matched controls for agent memory; few-shot examples and reasoning models;
  budget-matched multi-agent evaluation; LLM plus Bayesian network forecasting; variance and
  task order in self-improving agents; LLM features into logistic regression; skill libraries
  out of distribution; value of information and stopping; SkillsBench; cue learning with noisy
  feedback; calibration feedback in prompts; and the three gap checks above.
- `chang-2026-forecastcompass` does not state the number of questions in the sections read, and
  its two Brier tables are pooled differently.
- SkillsBench changed between versions: v3 reports 86 tasks, +16.2 points and self-written
  skills as "negligible or negative"; v4 reports 87 tasks, +16.6 points and self-written skills
  below baseline on three configurations. The row uses v4.
- Multi-class Brier scores in the 2026 forecasting papers sum over outcomes and are not on the
  scale of the binary Brier in stream 12.
- Several 2026 items are single-version preprints, one a master's thesis, one a single-author
  registered study reviewed by language models. Each row says which.

## Leads checked and not added as rows

Abstract page opened for each; more where stated. All of the brief's leads exist.

- **Instructions and examples.** Min et al. (EMNLP 2022, arXiv 2202.12837 v2): random labels
  barely hurt in-context classification across 12 models; demonstrations supply label space,
  input distribution and format. Cheng et al. (Findings of EMNLP 2025, arXiv 2506.14641 v3,
  passages read): for Qwen2.5 models zero-shot chain of thought matches few-shot after an
  evaluation fix; exemplars mainly align format. Nori et al. (arXiv 2411.03590 v1, sections 4.3
  and 4.4 read): o1-preview on medical benchmarks, as cited above; ensembling helped on every
  benchmark. Opsahl-Ong et al. (EMNLP 2024, arXiv 2406.11695 v2, lessons read): as cited above.
  Khattab et al., DSPy (arXiv 2310.03714): self-bootstrapped demonstrations beat standard
  few-shot by over 25% (GPT-3.5). Yuksekgonul et al., TextGrad (arXiv 2406.07496): GPT-4o
  zero-shot GPQA 51% to 55%. Lu et al. (ACL 2022, arXiv 2104.08786): example order can move
  few-shot results from near state of the art to chance, and good orders do not transfer across
  models. Wang et al. (ACL 2023, arXiv 2212.10001): invalid reasoning in demonstrations keeps
  80 to 90% of performance. Bertsch et al. (NAACL 2025, arXiv 2405.00200): long-context ICL is
  less sensitive to shuffling; grouping same-label examples hurts. Wan et al. (arXiv
  2502.00330): many-shot gains trace to a few influential examples.
- **Experience and memory.** Wang et al., Agent Workflow Memory (arXiv 2409.07429): numbers in
  the table above. Wei et al., Evo-Memory (arXiv 2511.20857 v2, analysis read): gain correlates
  with task similarity (r = 0.717 and 0.563); a plain retrieve-past-cases baseline outperforms
  several complex designs. Wu et al., StreamBench (NeurIPS 2024 datasets track, arXiv
  2406.08747 v2, passages read) and Xiong et al. (arXiv 2505.16067 v2, section 3 read): as
  cited above. Ye, Wang and others, Forecast-Dojo (arXiv 2609.28876 v2, abstract and section
  5.2 read) and Goel et al., FutureSim (arXiv 2605.15188 v1, sections 4 and 5 read): as cited;
  both are 15b's benchmarks. Zhong et al., ForeDreamer (Findings of EMNLP 2026, arXiv
  2608.20920): a dual memory for open-web forecasting; no numbers in the abstract. Dixit et al.
  (arXiv 2605.29463): Reflexion-style agents store confident wrong readings of the task; 0 of
  121 reflections name the right object in 16 stuck environments. Zhu et al. (arXiv
  2606.24428): unanimous verification of lessons cuts the share of retained erroneous guidance
  from 11.0% to 5.0%. Tang et al. (arXiv 2605.09330): memory helps on clean inputs and
  amplifies reliance on spurious patterns. Tang et al. (arXiv 2611.14326): test each memory
  update as a hypothesis on probes before committing it. Zheng et al., LifelongAgentBench
  (arXiv 2505.11942): plain experience replay has limited effect. Lu et al., LLM-as-RNN (arXiv
  2601.13352): a memory summary rewritten from feedback under a fixed token budget, +6.5%
  accuracy on three sequential sets. Li et al., Reflection-Bench (arXiv 2410.16270) and
  Schubert et al. (arXiv 2402.03969; in-context learners update more from better-than-expected
  outcomes): 15a's territory. Kim et al. (arXiv 2602.21229): a mixture of the market price and
  an LLM that updates it beats the market on earnings-call mention markets; 15b's and stream
  12's territory. Chen et al., SkillCAT (arXiv 2606.13317): authors' claim only.
- **Matched compute.** Wang et al., self-consistency (ICLR 2023, arXiv 2203.11171). Li et al.
  (TMLR, arXiv 2402.05120): sampling and voting scales with the number of agents, more on
  harder tasks. Du et al. (arXiv 2305.14325): debate, no equal-budget baseline in the abstract.
  Wang et al. (arXiv 2402.18272, passages read; ChatGPT-3.5): a single agent with a strong
  prompt and a demonstration matches the best discussion framework. Smit et al. (arXiv
  2311.17371 v3, passages read; GPT-3.5): debate does not reliably beat self-consistency and is
  sensitive to settings. Choi et al. (NeurIPS 2025 Spotlight, arXiv 2508.17536), Kamoi et al.
  (TACL 2024, arXiv 2406.01297), Chen et al. (arXiv 2403.02419), Ghosal et al. (NeurIPS 2025,
  arXiv 2506.04210): as cited above. Li et al. (arXiv 2502.00674): aggregating samples of the
  single best model beats mixing models by 6.6% on one benchmark. Kim et al. (arXiv 2512.08296
  v3): multi-agent change against a single agent from +80.8% on decomposable financial
  reasoning to -70.0% on sequential planning. Stroebl et al. (arXiv 2411.17501 v3): resampling
  against an imperfect verifier has a ceiling.
- **Hybrids.** Nafar et al. (arXiv 2402.09614 v3, experiments read) and Capstick et al.,
  AutoElicit (arXiv 2411.17284 v5, passages read): as cited above. Liu et al., DeLLMa (arXiv
  2402.02392): a structured expected-utility procedure, up to 40% accuracy gain over competing
  methods. Nafar et al. (TMLR 2026, arXiv 2505.15918): LLM-elicited conditional probabilities
  are usable priors for 80 Bayesian networks. Vacareanu et al. (arXiv 2404.07544): in-context
  regression rivals standard learners on some sets; 15a's territory.
- **Acquisition.** Li et al., MediQ (arXiv 2406.00922 v3) and Nie et al., EVOLvE (ICML 2025,
  arXiv 2410.06238): as cited above. Zhou et al., AR-Bench (ICML 2025, arXiv 2506.08295):
  models fail to acquire or use missing information in three puzzle families; tree search gives
  modest gains. Fang et al. (arXiv 2605.05701): as cited above. Piriyakulkij et al. (arXiv
  2312.12009) and Handa et al. (arXiv 2403.05534): entropy or experimental-design selection of
  questions beats LLM-only preference elicitation. Ye, Dineen and others, Hindcast (arXiv
  2607.14051): retrieval helps only where the archive discussed the event beforehand; 15b's.
- **Existence confirmed, no claim taken.** Voyager (arXiv 2305.16291) and CLIN (arXiv
  2310.10134): title and authors only.

## For the S3 design

Design rules, each with its evidence. "Thin" marks rules that rest on our reading or on evidence
from other tasks. Brier figures are binary unless marked "sum-form".

1. **Score every arm as excess loss over the known posterior, split into bias and variance.**
   Per item, squared bias is (mean of K samples minus the posterior) squared and variance is
   the spread across samples. Arm J removes variance only; any arm that claims to add
   information or correct errors must lower squared bias. This is the operational form of RQ3
   question 4 [our arithmetic in theme 3; `huang-2024`; Wang et al. 2024]. Thin as a design
   precedent: no paper read does this decomposition.
2. **Give every arm the same K and report tokens and calls actually used.** K = 5 samples
   averaged in code for all arms, K = 1 beside it; count the calls spent building a memory;
   log thinking tokens used, not requested [`huang-2024`; Wang et al. 2024; Tran and Kiela;
   `halawi-2024`]. Do not let a model aggregate [`halawi-2024`; Murphy].
3. **Split arm D and arm E by what the examples carry.** D-method: worked examples of a method
   on a stated process. E-cases: resolved cases from which a process must be learned. E-stats:
   the same cases as code-computed counts and rates. E-code: a statistical model fitted on the
   same cases, as the baseline the LLM arms must beat (AGENTS.md rule 8) [Agarwal et al.;
   Krishnamurthy et al.; Capstick et al.; `wu-2026`; stream 15a theme 4]. Thin for commercial
   reasoning models: the summarised-history result is from 2023 models.
4. **Controls for every experience arm (E, F, G, H).** Each is a separate arm on the same
   items.
   - *Scaffold, empty memory:* the arm's prompt template with nothing in the memory slot
     [Dynamic Cheatsheet: 23.3, 36.7, 50.0].
   - *Token-matched filler:* irrelevant, explicitly non-advisory text of the same length, in at
     least two versions [`jia-2026`; the SkillsBench authors' own caveat].
   - *Instruction-equivalent:* the memory's net advice as a short fixed instruction written by
     hand before the run, and a skill written by the model with no experience [`jia-2026`;
     `huang-2024`; `zhao-2024-expel`; SkillsBench].
   - *Yoked outcomes:* the same cases with outcomes permuted across cases (arm E), and
     reflections or skills written from the permuted outcomes (arms F, G). Length and style
     stay, outcome information goes [`nakayashiki-2026`'s swapped-lesson arm].
   - *Pool resampling:* build each memory on at least ten disjoint development pools, treat the
     pool as a random factor, shuffle case order, and for arm G distil more than once per pool
     [`jia-2026`; Ye et al.; `chang-2026-forecastcompass`].
   - *Same writer and reader:* one model writes and uses the memory [`zhang-2026-ace`;
     `zhao-2024-expel`].
   - *Frozen memory:* built on development data, frozen before the holdout; no online
     adaptation in confirmatory runs [the brief; `zhang-2026-ace`; Wang, Panaganti and Zhou].
   - *No near-duplicates:* holdout scenarios drawn so that no development case is a neighbour;
     a random-retrieval control for arm H [`zhao-2024-expel`; Wei et al.].
   - *Compute-matched comparator:* arm J at the same total calls [rule 2].
5. **Arm F: one instruction for all outcomes, judging the decision.** Ask whether the forecast
   was sound given what was known, allow "no change", never route by outcome. Run
   `nakayashiki-2026`'s instrument (matched lesson, opposite-outcome lesson, irrelevant item,
   planted directive) on the S3 model before the main run [`nakayashiki-2026`]. In the
   synthetic environment, also test a variant in which the reflection is told the true
   posterior, as the upper bound on what an outcome could teach (thin: our design).
6. **Arm G: itemised entries, merged in code, each with support counts.** Admit an entry only
   if at least two cases support it; never let the model rewrite the whole memory; log memory
   size per version; build G from cases and outcomes, not from arm F's reflections
   [`zhang-2026-ace`; `chang-2026-forecastcompass`; `zhao-2024-expel`; StreamBench; Xiong et
   al.]. Add a variant that keeps cases and compiles guidance per item, discarding it after use
   [Wang, Panaganti and Zhou; Live-Evo].
7. **Arm I and H5: compare three hybrids, and expect the answer to differ by level.** (a) The
   model writes and runs code on stated numbers; (b) the model extracts evidence into a fixed
   schema and code computes the posterior; (c) the model supplies likelihood ratios and code
   multiplies. Expect (a) and (b) to win at Level 1 and (c) to lose wherever likelihoods are
   not stated [Nafar et al.; `grand-2026`; BED-LLM; Murphy; BoxingGym]. Include a factor-count
   baseline [BIRD]. Report the model-only gap to the code optimum first: a frontier model at
   ceiling leaves the hybrid nothing to add [`grand-2026`].
8. **State the noise model in every prompt.** Say what is random and that outcomes are single
   draws [`nakayashiki-2026`: +0.042 against +0.181]. Thin: descriptive split in one study.
9. **Readouts beyond the score.** Mean probability and distance from 0.5 per arm (level drift),
   memory length per version, run-to-run spread, share of memory entries that contradict the
   generating process (checkable in a synthetic world) [Kacholia; `zhang-2026-ace`; Ye et al.;
   `pratt-2024`].
10. **Phase 4.** Make each query a deterministic function of the latent state plus a stated
    noise channel so that information gain is computable; score acquisition (information per
    unit cost, share of zero-gain queries, queries used against budget) separately from use
    (loss given the information held); run the ladder random, fixed checklist, even-split,
    greedy information gain, LLM-chosen, LLM-proposed and code-selected; give the LLM arm two
    stopping variants, free and harness-enforced, and measure stopping with a time-matched
    contrast [`grand-2026`; BED-LLM; BoxingGym; Zhang et al. 2026]. Thin: all four designs have
    a single query price and none has redundant sources.
11. **Expected size of gains, arm by arm.** Priors for the pre-registration, from the evidence
    above. "Real" means real forecasting questions; other figures are from tasks with a
    checkable answer and transfer to probabilities only by our reading.

    | Arm | Expect | Evidence |
    |---|---|---|
    | B, general instructions | About zero for generic advice: -0.02 to +0.03 Brier (real). As large as the bias it names for a targeted line: a 15-token instruction matched the best learned memory; curated procedures +16.6 points on agent tasks | `schoenegger-2025`; `jia-2026`; `huang-2024`; SkillsBench |
    | C, structured probabilistic reasoning in prose | Zero to harmful on judgement: +0.02 to +0.03 Brier (real); helpful on stated arithmetic but less than a tool | `schoenegger-2025`; `sprague-2025`; Nafar et al.; BED-LLM |
    | D, worked examples of a method | About zero, with a negative tail on reasoning models (-6 to -16% accuracy for one example in one study); format alignment only | Wang et al. 2025; Nori et al.; Cheng et al.; Agarwal et al. |
    | E, raw experience | At most what a statistical fit on the same cases gives; unreliable from raw history, better from summary statistics; not distinguishable from zero on real forecasts (-0.02 to +0.01 sum-form, one cell at -0.037); can be negative on market outcomes | Krishnamurthy et al.; `chang-2026-forecastcompass`; FinEvolveBench; `wu-2026`; stream 15a |
    | F, post-outcome reflections | Zero, with a negative tail: -0.022 to +0.061 Brier (real), none better; level drift of 5 to 10 points in one model; near zero luck-carrying for Claude 5.5 on one link | Kacholia; `nakayashiki-2026`; `huang-2024`; `zhao-2024-expel` |
    | G, distilled skills | The one experience arm with positive forecasting evidence: -0.01 to -0.03 sum-form Brier (real) in most cells, -0.05 to -0.08 in the two least controlled; large spread across pools and settings; much of it likely reproducible by the instruction-equivalent arm (thin) | `chang-2026-forecastcompass`; Live-Evo; `jia-2026`; `zhang-2026-ace`; Wang, Panaganti and Zhou |
    | H, instructions plus retrieved examples | At or slightly above the better of E and G on checkable tasks (39 against 36 and 31); untested with noisy outcomes; watch near-duplicates | `zhao-2024-expel`; Wang, Panaganti and Zhou; Live-Evo |
    | I, tools | The largest and most reliable gain where computation is the bottleneck: near the optimum on stated numbers; nothing where the model is at ceiling; negative where likelihoods are elicited (-4.7 Brier Index) | Nafar et al.; `grand-2026`; BED-LLM; Murphy; `sprague-2025` |
    | J, independent ensemble | -0.002 to -0.007 Brier, exactly the removed variance; the comparator for every other arm | `halawi-2024`; Murphy; `huang-2024`; our arithmetic |

    What this means for sample size: stream 12's arithmetic puts about 500 items on a 0.015
    Brier difference at a per-item standard deviation of 0.12. Scoring against the posterior
    instead of the outcome removes outcome noise from that standard deviation, which is the
    reason the brief's rule "prefer the ground-truth posterior" matters most for arms E to H,
    where the expected effects are 0.01 or less (our reading).
12. **What not to build in the pilot.** No multi-agent or debate arm, no model-run aggregation,
    no online memory adaptation on the holdout [`huang-2024`; Wang et al. 2024; Tran and Kiela;
    Choi et al.; `halawi-2024`].
