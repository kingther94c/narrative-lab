# Stream 15a: probabilistic reasoning and representation sensitivity when the right answer is known (draft)

Sources checked 2026-11-27, for sub-study S3 "LLM as a probabilistic information processor"
(brief: `../../../docs/proposal/s3_v0.1.md`; this stream serves RQ1, RQ2, hypotheses H1, H2 and
H7, and pilot Experiments 01 and 02). Notes are in `../papers/`; all 27 rows are in
`15a_probabilistic_reasoning.csv`: 7 deep notes and 20 triaged rows. Already covered elsewhere
and cited, not repeated: stream 12 (`schoenegger-2025`, `halawi-2024`, `pratt-2024`,
`sprague-2025`, `turpin-2023`, `lanham-2023`; triaged there: Tian et al., Xiong et al., Fu et
al., Sclar et al.), stream 08 and 13b (`paleka-2024`, `mirzadeh-2024`), stream 09 (`wu-2024`,
ClashEval). Streams 15b (forecasting benchmarks, scoring rules, recalibration, drift) and 15c
(in-context and experience learning, hybrid probability, active acquisition) run in parallel;
where a finding here belongs to them it is marked. This draft is not merged into `../matrix.csv`.

The question the stream has to settle: when the correct probability is known, where do current
LLMs depart from it, how should the departure be measured, and which changes of presentation
move the answer when the information is the same?

Short names: `rodriguez-2026` (BNqMark), `filbry-2026`, `mu-2025`, `benjamin-2019`,
`chen-2026-llms`, `falck-2024`, `andrews-2026`. Triaged papers are cited by author.

## What the stream establishes

**1. Where the headroom is when the process is stated**

- **Empirical finding. Explicit-number Bayes is at or near ceiling for thinking models on small
  problems.** On exact inference in generated Bayesian networks, GPT-5.4 and Claude Sonnet 4.6
  at the highest reasoning effort are within 0.002 and 0.001 mean absolute error on the queries
  they answer, and the best models solve the low-complexity cells "almost perfectly"
  (`rodriguez-2026`, Table 1 and section 6.2). With reasoning on, open-weight models of about
  30B stay at a KL divergence near zero from the closed-form posterior in a generated
  protein-classification world at every round; in the worked example Gemma-4-31B-it gives
  0.643 without reasoning and the exact 0.967 with it (`filbry-2026`, Table 4). On the two-urn
  task GPT-4o already reached 99.4% decision efficiency in early 2025, against 96.0% for human
  subjects, and ignored the prior in 0.6% of responses against 82.4% for GPT-3.5 (`mu-2025`,
  Tables 5 and 7). On a learn-from-a-table task GPT-5.5, Gemini 3 Flash, Gemini 3.1 Pro and
  Claude Sonnet 4.6 with thinking have zero regret when there are 0 or 1 features (Sun et al.,
  triaged).
- **Empirical finding. It is not at ceiling in four circumstances.**
  - *More to marginalise.* Raw accuracy on BNqMark is 0.45 to 0.81 across the nine models,
    because of refusals, truncation and arithmetic at scale; the coefficient on total factor
    size is -5.389 against -0.274 for prompt tokens. Claude Sonnet 4.6 answers only 52.5% of
    queries without tools (`rodriguez-2026`). In Sun et al., belief loss appears at 3 and 5
    features.
  - *No thinking.* Every non-reasoning model loses at least 30 points of posterior mass on the
    true class (`filbry-2026`); GPT-5.5 without reasoning mis-maps even simple beliefs to
    actions (Sun et al.).
  - *Likelihoods that cannot be computed by hand.* Gemini 2.5 Pro, reasoning only, recognises
    that it needs Monte Carlo and then reports an invented simulation: 0.847 on a class whose
    posterior is 0.261. With code it returns 0.372, 0.214, 0.148, 0.266 against 0.360, 0.216,
    0.162, 0.261 (`filbry-2026`, Table 5).
  - *All evidence at once, own likelihoods.* GPT-5.1 is "very close to optimal" when it updates
    one step at a time with its own likelihoods in view, and "frequently far" from its own Bayes
    product when it reads all the evidence in one prompt (`chen-2026-llms`).
- **Empirical finding. Reading the numbers out of text is not the bottleneck.** GPT-4 extracted
  every probability and every graph correctly in BLInD (Nafar et al., triaged), and GPT-3.5 to
  GPT-4o misread the urn set-up in 0.0 to 0.4% of responses (`mu-2025`). In 2024 the failure was
  the computation: GPT-4 with few-shot chain of thought scored 78% on 2-variable networks and
  7% on 10-variable ones (29% overall), 48 to 49% when it wrote plain arithmetic code, and 94
  to 98% when it wrote a sampler or a probabilistic logic program (Nafar et al.). Difficulty
  followed the number of variables, not the naturalness of the wording (adapted CLadder: 64 to
  65% with chain of thought, 96 to 98% with code).
- **Empirical finding. Dependent and repeated sources: the model can recognise the dependence
  and still count the evidence twice.** GPT-5.5 names the independent trial in 10 of 10
  recognition calls and counts a second report of the same trial as independent corroboration
  in 5 of 5 aggregation calls, in all three provenance families tested; an explicit "group by
  study" instruction brings 4 of 5 down to 0 of 5 (Krishna et al., triaged; very small n). In 13
  open models, repeating a table from a low-credibility source reverses the preference for a
  government source by about as much whether the repeat comes from a second source (gap 33.90)
  or the same one (30.04), while two sources named on a single table hardly matter (6.17): the
  repeated text is what counts (Schuster et al., triaged). Paraphrases of one opposing document
  flip answers more often than distinct documents, 69.8 to 76.5% against 62.9 to 67.6% (Naphade,
  triaged; distinct documents were not shown to be independent). A naive aggregator that treats
  32 reports of one piece of evidence as independent sees its posterior coverage fall from
  0.940 to 0.263 (Bara, triaged, abstract).
- **Empirical finding. Conflicting evidence is weighted asymmetrically.** Advice that contradicts
  the model's first answer moves its confidence 2.4 to 3.4 times as far as Bayes prescribes,
  advice that agrees about 1.1 times (Kumaran et al., triaged). With one question after all the
  evidence, the side heard last wins (theme 5).
- **Empirical finding. Verbal probabilities.** With premises in words of estimative probability,
  GPT-4 Turbo's error on QUITE (RMSE 0.341 to 0.394) is no better than always answering 50%
  (0.363); with numbers it is 0.304 (Schrader et al., triaged; 2024 models). The number a model
  assigns to "probable" depends on whether it believes the statement: 7.0 points lower for false
  statements on average, 49.5 for "possible" (Belem et al., triaged).
- **Empirical finding. Base rates.** Neglect of a stated prior has largely gone in frontier
  models on stated-number tasks (`mu-2025`). It remains where the prior must be combined with
  context: models' own priors are biased (60 to 80% "heads" for small models, Gupta et al.,
  triaged), and stated verbal uncertainty is contaminated by the model's knowledge (Belem et
  al.).
- **Empirical finding. Context length as such is a minor factor in what has been measured.**
  Prompt tokens have a small negative coefficient once inference load is controlled
  (`rodriguez-2026`). Adding a second stock to the prompt raises incoherence on the first
  stock's events (`andrews-2026`). Inserted irrelevant text raises error and chain of thought
  restores much of it (Dettki et al., triaged, figures only). No dose-response study of
  posterior error against context length was found.
- **Our reading: where Experiment 01 should spend its items.**

  | Task family (process stated) | Headroom for a thinking model | Basis |
  |---|---|---|
  | One or a few independent signals, numbers given | None to speak of: control cell | `rodriguez-2026`, `filbry-2026`, `mu-2025`, Sun et al. |
  | Many signals or a deep structure, numbers given | Moderate, from refusals and arithmetic; repaired by code | `rodriguez-2026`, Nafar et al. |
  | Likelihood needs simulation | Large without code, none with | `filbry-2026` |
  | Sources that share an origin, dependence described in words | Large (thin: small or indirect studies) | Krishna et al., Schuster et al., Naphade, Bara |
  | Signals that conflict with a stated or self-stated belief | Large, asymmetric | Kumaran et al., Cekinmez et al. |
  | Probabilities given in words | Large in 2024 models; untested since | Schrader et al., Belem et al. |
  | All of the above without thinking | Large everywhere | `filbry-2026`, Sun et al. |

**2. Evidence weights: how the departure is measured**

- **Convention.** The reduced form in the human literature is posterior odds = (likelihood
  ratio)^c x (prior odds)^d, estimated as a regression of log posterior odds on the log
  likelihood ratio and the log prior odds; Bayes is c = d = 1 (`benjamin-2019`, after Grether
  1980, which was checked at abstract level only). c is identified on equal-prior items, d on
  equal-likelihood items, and both levels matter, not only their ratio.
- **Empirical finding, human reference.** c = 0.20 (SE 0.063) over one-shot samples and 0.38 (SE
  0.028) with incentives; 0.70 for a single signal; d = 0.60 (SE 0.066), 0.43 with incentives.
  In sequential tasks the weight on the new signal averages 0.53 (SE 0.012) and on the previous
  belief 0.88 (SE 0.009). Underinference grows with sample size and with the diagnosticity of
  the signal; people over-infer from weak signals; one-third to one-half do not update at all on
  a given signal (`benjamin-2019`, NBER version, section 4).
- **Empirical finding, LLMs, the same regression.** One paper fits it to ChatGPT with a noise
  term and latent types: GPT-3.5's answers are not even monotone in prior or evidence; GPT-4
  over-weights the prior in binary choices and under-weights it when reporting a posterior;
  GPT-4o weights the two almost equally with negligible bias, and noise in log odds falls from
  2.1 to 2.8 (GPT-3.5) to 0.0025 to 0.4 (GPT-4o). The coefficients are shown only in figures
  (`mu-2025`).
- **Empirical finding, LLMs, other estimates of over- and under-updating.**
  - Ratio of observed to Bayesian confidence change: 2.58 (Gemma 3 12B), 3.40 (Gemma 3 27B),
    2.44 (GPT-4o) for opposing advice; 1.08 to 1.10 for agreeing advice (Kumaran et al.).
  - Against the model's own likelihoods: mid-size models under- or over-update in the right
    direction; non-reasoning small models often update in the wrong direction; GPT-5.1 is near
    Bayes step by step (`chen-2026-llms`; no numbers, figures only).
  - Coin flips, probabilities from option log-probabilities: the smaller of seven open models
    (3B to 70B) stay too near the middle and the larger ones overshoot the Beta posterior
    (Samanta et al., triaged). A discounted Bayesian filter fits small models with discount
    0.31 to 0.91, lower for instruction-tuned ones, which is recency weighting (Gupta et al.).
  - Across reasoning steps, belief change is predictable from the current belief in 51 of 54
    chain-of-thought set-ups (slope 0.075 on average; 0.037 on forecasting questions): reasoning
    pushes a belief further the way it already leans (He et al., triaged; beliefs scored by a
    judge model).
  - Evidence supplied by another source is taken up in proportion to how probable the receiver
    already found it, and is adopted in 93 to 100% of cases even after the model has verified it
    invalid (Kawada and Kellis, triaged, abstract only).
- **Empirical finding. Being consistent with one's own stated likelihoods is not being right.**
  The explicit Bayes product of a model's prior and likelihoods performed worse than its direct
  answer on medical diagnosis for every model, and better on a card game whose rules were in the
  prompt, except for strong reasoning models (`chen-2026-llms`). Same lesson as `paleka-2024` for
  coherence.
- **Gap.** No estimate of c and d, with intervals, for a 2025-2026 thinking model on elicited
  posteriors was found.

**3. Benchmarks with a ground-truth posterior: reuse or build**

| Benchmark | Content and size | Rendering | Dependent sources | Process to be learned | Newest models tested | Reuse |
|---|---|---|---|---|---|---|
| BNqMark-20 (`rodriguez-2026`) | 78 generated binary networks (4 to 20 nodes, treewidth to 12), 434 queries | Serialised probability tables, no language | Dependence among variables, stated in the tables | No | GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6 and six others | Generator and items public; no licence found on the repository |
| ProteinWorld (`filbry-2026`) | Generated fictional worlds: 8 classes, 8 attributes, 6 experiments; closed-form and simulation-only versions | Formulas with invented names | No (signals independent given the class) | No | Gemma 4, Qwen 3.6, Gemini 2.5 Pro | Code public; no licence found |
| BLInD (Nafar et al.) | Generated tree-shaped binary networks, 2 to 10 nodes; 900 test items | Two sentence templates | No (trees, one parent each) | No | GPT-4 (0613), Llama-3-70B | Public; no licence found; 2024 items may be in training data |
| QUITE (Schrader et al.) | 30 sub-networks of 14 published networks, categorical; 1,192 premises in numeric and in verbal form; 577 queries | LLM-written sentences, hand-checked; verbal form maps each number to the nearest adverb | Dependence among variables (up to 3 parents) | No | GPT-4 Turbo | Code AGPL-3.0; networks are published, contamination possible |
| CLadder (Jin et al.; abstract, and the two rows above for details) | 10K questions from causal graphs, with an oracle engine | Templates; yes/no answers; fewer than 5 variables | No | No | 2023 models | Not examined |
| Sun et al. synthetic task | Labelled tables with 0 to 5 binary features, 50 rows per level, target posteriors 1/50 to 49/50 | Tables of examples | No | Yes: the form of the process is not stated | GPT-5.5, Gemini 3.1 Pro, Claude Sonnet 4.6 | Generating rule is in the paper |
| BayesBench (Samanta et al.) | Coin flips; anonymised user types from MovieLens; two style-controlled text tasks without a posterior | Multi-turn conversation | No | Yes (bias; user type) | Open models to 70B | Not examined |
| Flight recommendation (Qiu et al.) | 624 simulated users, 5 rounds of 3 options | Text or numeric options | No | Yes (a user's preferences) | Gemini 1.5 Pro, GPT-4.1 Mini | 15c's ground for the method |
| Urn designs (`mu-2025`, `benjamin-2019`) | Prior x signal grids from published experiments | Short vignette | No | No | GPT-4o | Classic items: assume memorised |

- **Our reading.** Build. Nothing covers what the brief makes central: sources whose dependence
  is described in language, the same information in several renderings with an equivalence
  check, and a process learned from examples, all with an exact posterior and all on a current
  thinking model. Three of five repositories carry no licence, the public items are exposed to
  training, and generation is cheap. What to take over is design: generated fictional worlds
  (`filbry-2026`), difficulty indexed by operation count (`rodriguez-2026`), templates verified
  by a solver (Nafar et al.), a second rendering checked statement by statement (Schrader et
  al.), and a tractable and an intractable twin of each world (`filbry-2026`).

**4. Learning a process in context (the brief's Level 2)**

- **Empirical finding. Off-the-shelf models learn little across rounds of feedback in a
  preference-inference task.** Accuracy after five rounds is 37.0% (95% CI 30.6 to 43.5) for
  three small model families against 33.3% for guessing, with little gain after the first round;
  Gemini 1.5 Pro and GPT-4.1 Mini are also "considerably" below the Bayesian assistant. Chain of
  thought, numeric options and 30 rounds did not help (Qiu et al., triaged; the paper's remedy is
  fine-tuning, which the brief excludes, and belongs to 15c).
- **Empirical finding. From a table of labelled examples, thinking models are exact when the
  structure is simple** and lose accuracy as features are added; part of the loss comes from
  assuming a different functional form than the generator used (Sun et al.).
- **Empirical finding. Older and smaller models are not exchangeable learners.** Sequences they
  generate from in-context data drift when extended to twice the data length; uncertainty
  shrinks more slowly than 1/n for Llama-2-7B and GPT-3.5 (`falck-2024`; GPT-4 was the main
  exception even at short horizons). Models start from a biased prior (60 to 80% heads) and
  100 flips do not fully remove the error (Gupta et al.). Later work prices the order
  dependence at 0.011 to 0.039 bits of excess code length per prediction for Qwen2.5 7B and 14B
  at 256 observations and finds the predictions nearer the Bayesian predictive than the
  maximum-likelihood plug-in (Chlon et al., abstract only, not a row).
- **Empirical finding. Inferring the latent is easier than using it.** With scale, the error of
  the inferred user type falls (TVD 61.4 to 45.4) while the error of the rating prediction built
  on it rises (28.1 to 65.7 at Qwen 32B) (Samanta et al., Table 1).
- **Convention: the reference optimum.** The posterior predictive of a Bayesian model with the
  likelihood family the prompt states, under a weak prior, with enough observations that the
  prior does not matter: at 50 Bernoulli observations two different Beta priors gave references
  about 0.0001 apart (`falck-2024`, footnote 3); BayesBench uses (1 + heads) / (2 + flips). With
  few observations the reference depends on the prior, which must then be stated in the prompt.
  When the functional form is not stated, more than one reference is defensible and the score
  should be reported against each (Sun et al., appendix H).
- **Gap.** No coin-flip, regression or martingale test on a 2025-2026 thinking model through
  stated probabilities; the only Level 2 result on frontier models is Sun et al.'s table task.

**5. Representation sensitivity with the information held fixed**

- **Empirical finding. Order, by when the question is asked.** Same eight items, two orders, 30
  runs: with one question at the end, Claude 4 Sonnet returns "guilty" in 1.00 of runs when the
  prosecution comes last and 0.20 when it comes first (GPT-4o 1.00 and 0.033; Cohen's h up to
  about 2.1). Asked for a belief after every item, most models show no significant order
  effect. Newer models show more of it; Gemini 3 Flash with thinking still shows it (0.37
  against 0.07); Gemini 2.5 Flash shows none (Cekinmez et al., triaged). In people the pattern
  is the reverse. Smaller effects elsewhere: confirming evidence first raises prior retention
  by 3.5 points (Naphade).
- **Empirical finding. Repetition.** See theme 1: a repeat of the same text is worth about 30
  points of preference whoever it is attributed to (Schuster et al.).
- **Empirical finding. Source and authority cues.** Open models rank synthetic sources
  government, newspaper, individuals, with high agreement (Kendall's W 0.74) (Schuster et al.).
  A belief stated by the user moves the model's probability more than the same belief
  attributed to a third party (Atwell et al., triaged). Sycophancy as such was shown on
  free-text tasks, not probabilities (Sharma et al., lead).
- **Empirical finding. Irrelevant context, in a finance forecasting task.** A one-line note from
  the requester (an uninformed "gut" 70%, optimism, anxiety, an unrelated "70%", a remark about
  coffee, a personal stake) raises the incoherence of a model's return forecasts, by up to an
  order of magnitude; so do the company's name and a headline; a prescribed forecasting
  procedure raises it too, while the 60-day bin frequencies lower it (`andrews-2026`, one model).
  For arithmetic, an irrelevant clause cost GPT-4o 32 points and o1-preview 15 (`mirzadeh-2024`).
- **Empirical finding. Framing and tone.** Fact-preserving reframing (time slice, value-tinted
  narration, vividness) flips 28.6% of decisions on average, in the direction of the frame
  (Hwang et al., triaged, abstract). Against that: a user's conceding, neutral or defending
  style did not move the final verdict beyond one standard error, though it changed how the
  model responded (Samanta et al.); and replacing urns with ponds and fish left accuracy
  unchanged (0.94 against 0.92 for GPT-4o, 100 trials) (`mu-2025`).
- **Empirical finding. Interaction itself.** The same evidence delivered through a conversation
  with a simulated user, instead of being read passively, shifts beliefs towards the user and
  lowers the probability on the true triage tier by 0.054 to 0.173 in five of seven models
  (Samanta et al.). Showing the model its own first answer cuts changes of mind from 32.5% to
  13.1% (Kumaran et al.).
- **Empirical finding. Numbers, words, tables.** Numbers to adverbs: large loss (Schrader et
  al.). Numeric option values instead of text: no better, if anything worse (Qiu et al., Gemma 2
  9B). Serialised tables are handled well by frontier models (`rodriguez-2026`). No study
  compares a table with prose for the same probabilistic content.
- **Verified fact (designs seen): how studies kept the information fixed.**
  - Same items in every order, permuted within blocks, both orders run (Cekinmez et al.;
    Schuster et al.; cyclic rotation of answer options with a proof that position bias cancels,
    Samanta et al.).
  - Fictional entities, so the model has no prior about the content (Schuster et al.;
    `filbry-2026`).
  - One structured record, several deterministic renderings, with the answer recomputed by a
    solver (Nafar et al.; Qiu et al.).
  - LLM-written text checked by hand against the formal statement, 1,192 statements (Schrader et
    al.).
  - An outcome that is independent of the manipulated attribute by construction (style, in
    Samanta et al.; source audits in Krishna et al.).
  - A control for the information an opinion carries: a third party's belief as baseline, the
    user's belief as the treatment (Atwell et al.).
  - A contrast that separates token repetition from source count: two sources in two tables, two
    sources in one table, one source in two tables (Schuster et al.).
  - Paired differences against the unperturbed prompt, clustered on the sampling unit
    (`andrews-2026`).
- **Our reading.** The large, replicated effects are on order (with a single final question),
  repetition and irrelevant personal context. Cover story and conversational style produced
  nulls. Two things the brief treats as "representation" are not information-preserving and
  should be labelled as separate arms: adverbs in place of numbers (information is lost), and a
  stated opinion or a source label (information is added, of unknown worth).

**6. Eliciting a probability**

- **Empirical finding. Coherence depends on whether related questions share a call.** One event
  per fresh call: violations in more than half of scenarios (`filbry-2026`) and arbitrage profit
  of 0.002 per unit stake for the most coherent of 15 models, 0.199 for the least
  (`andrews-2026`). All related events in one call: 10% of scenarios (Gemini 2.5 Pro), one of
  30 (Gemma 4), and incoherence at the rounding floor (GPT-OSS-120B).
- **Empirical finding. Repeated sampling adds little for some models.** 95% of GPT-OSS-120B's
  answers were identical across five passes, and averaging removed little incoherence
  (`andrews-2026`). Older models vary more, most near 0.5 (Zhu and Griffiths, triaged). Averaging
  samples was worth about 0.003 Brier in stream 12 (`halawi-2024`).
- **Empirical finding. Coherence tracks accuracy across models and is not accuracy.** Spearman
  0.91 between incoherence and Brier score over 15 models, with a hundredfold spread in the
  first and 0.197 to 0.216 in the second (`andrews-2026`); enforcing consistency does not buy
  accuracy (`paleka-2024`).
- **Empirical finding. Probability identities.** Sums such as P(A) + P(B) - P(A and B) - P(A or
  B) average near zero, while identities with more positive than negative terms are biased
  upwards, as in people; the pattern fits answers shrunk towards 0.5 (Zhu and Griffiths; four
  2023 models, figures only). P(event) + P(not event) fell well below 1 for PaLM 2
  (`pratt-2024`).
- **Empirical finding. Token probabilities against stated probabilities.** For an open model,
  scoring continuations gave beliefs closer to the truth than asking for a distribution (Qiu et
  al., Gemma 2 9B). Raw option logits needed a temperature of 3.3 to be calibrated (Kumaran et
  al.). Thinking models behind an API often expose no logits (o1-preview in Kumaran et al.), so
  stated probabilities are the only route there. Stream 12 has the calibration comparison (Tian
  et al.).
- **Empirical finding. Stated beliefs and actions can part.** Without thinking, GPT-5.5 picked
  the action its own stated probability implies 87.0 to 89.9% of the time, and reliably with
  thinking (Sun et al.). Direct predictions and predictions computed from the model's stated
  beliefs agreed less than half the time in small models (Qiu et al.).
- **Empirical finding. Elicited distributions.** Priors elicited from six frontier models on
  real-world quantities are often inaccurate and over-confident; the elicitation format matters
  modestly, reasoning effort and sampling strategy do not (Renda et al., triaged, abstract).
- **Empirical finding. Answer format.** GPT-4o reported exact fractions and then mis-compared
  them in 7 of 17 cases, against 1 of 33 for decimals (`mu-2025`).
- **Gap.** No comparison of odds against probability as the response scale was found.

## Gaps

Tried to refute by search on 2026-11-27 and could not:

- No estimate of the Grether weights (c on the likelihood ratio, d on the prior) with intervals
  for a 2025-2026 thinking model on stated posteriors. `mu-2025` stops at GPT-4o and prints no
  coefficients; Kumaran et al. give a ratio for one kind of signal.
- No benchmark with an exact posterior in which sources are dependent or redundant and the
  dependence has to be read from a description of provenance. The nearest are Krishna et al.
  (clinical reports, no posterior, 14 families), Schuster et al. (forced choice, no posterior),
  Bara (the aggregator is tested, not the model's judgement) and BNqMark (dependence stated in
  tables).
- No study that renders one data-generating process as mathematics, as structured language and
  as a report, checks the renderings for equivalence, and scores a current model against the
  exact posterior. The nearest are QUITE (numbers against adverbs, not equivalent), `mu-2025`
  (cover story) and Qiu et al. (numeric against textual options).
- No bullish, bearish or neutral narrative manipulation with facts fixed and a known posterior,
  in finance or elsewhere. The nearest are FRAGILE (decisions, other domains) and the emotion
  notes in `andrews-2026` (coherence only, direction of shift not reported).
- No odds-against-probability elicitation comparison; no table-against-prose comparison for
  probabilistic content.
- No dose-response of posterior error against context length.
- No Level 2 test (coin flips, regression, martingale or order invariance) on a thinking model
  through stated probabilities.
- No result on Claude Opus 5.5 or Sonnet 5.5. The nearest: Claude Sonnet 4.6 (`rodriguez-2026`,
  Sun et al.), Claude 4 Sonnet (Cekinmez et al.), Claude Opus 5, Sonnet 5 and Fable 5
  (`andrews-2026`, per-model values in a figure not read).

Not searched or only touched: human superforecasting, scoring rules and recalibration (15b);
reflection, memory and matched-compute comparisons (15c).

## Limits of this pass

- **Spot check, 2026-11-27 (added by the planning session).** A fresh reviewer re-opened three
  of this stream's sources for nine figures; all nine were found in the source, with three
  qualifications that the text above should be read with.
  - `rodriguez-2026`: each model is scored on the queries that fit its context, not on all 434
    (only two models have all 434); Claude Sonnet 4.6's 52.5% is an answer rate on its own
    queries, and the errors of 0.001 and 0.002 are on answerable queries at the "xhigh" setting.
  - Cekinmez et al.: the 1.00 against 0.20 for Claude 4 Sonnet is one scenario of three
    (0.967 against 0.00 in the other two). The end-of-sequence mode asks its questions after
    each side's block, and the printed per-item prompts ask for the likelihood of each piece of
    evidence, not for a belief in guilt. Design rule 8 (i) should be read as "when the model is
    questioned", and a running belief as S3's own adaptation.
  - Krishna et al.: the grouping instruction takes GPT-5.5 from 4 of 5 to 0 of 5 and leaves
    Qwen3-4B and Gemma at 5 of 5.

- **How sources were read.** arXiv HTML pages were converted to text by a script and read as
  text; mathematics came through as LaTeX. Three PDFs (`rodriguez-2026`, `andrews-2026`,
  `benjamin-2019`) were read through macOS PDFKit text extraction, with scrambled equations in
  the last. Numbers that exist only in figures were not read; this affects `filbry-2026`,
  `chen-2026-llms`, `falck-2024`, Zhu and Griffiths, Dettki et al. and the per-arm values of
  `andrews-2026`, whose results are reported here in the authors' words.
- **Depth.** Seven papers have notes. Read beyond the abstract but without a note (which
  sections is stated in each CSV row): Nafar et al., Schrader et al., Qiu et al., Gupta et al.,
  Samanta et al., Sun et al., Zhu and Griffiths, Kumaran et al., He et al., Krishna et al.,
  Schuster et al., Naphade, Cekinmez et al., Belem et al., Atwell et al., Dettki et al. Abstract
  or listing page only: Bara, Hwang et al., Kawada and Kellis, Renda et al.
- **`benjamin-2019`** was read in its NBER working-paper version (2018), section 4 and the start
  of section 10 only. Grether (1980) was opened only as a bibliographic record with abstract.
- **Evidence quality.** Sixteen of the 27 rows are preprints, working papers or workshop papers
  from 2025 and 2026 without replication; several key effects rest on tens of items (Krishna et
  al.: 5 to 10 calls per family; Cekinmez et al.: 30 runs per cell, three scenarios;
  `filbry-2026`: 40 runs).
  Schuster et al.'s scale (probability difference times 100) is our reading of their figures'
  units.
- **Searches (web, 2026-11-27):** LLM Bayesian updating benchmark; base-rate neglect LLM;
  Grether regression, underinference, conservatism, balls and urns with LLMs; correlation
  neglect, double counting, redundant or dependent sources; order effects, primacy and recency in
  belief updating; martingale score and belief entrenchment; change of mind and contrary advice;
  Bayesian reasoning benchmark for reasoning models; verbalised against token probability,
  sampling and odds; framing and narrative tone with equivalent information; irrelevant context
  and probability judgements; in-context learning as Bayesian inference, exchangeability;
  conjunction fallacy and memorised items; Dutch books for language models.
- The other two S3 streams were not available when this was written; overlaps are possible on
  `andrews-2026`, Qiu et al. and Sun et al.

## Leads checked and not added as rows

Abstract pages read unless stated; nothing below changes a design decision beyond what the rows
already say. Where a paper says something other than its title suggests, that is noted.

- Jin et al., CLadder (NeurIPS 2023, arXiv 2312.04350 v3): 10K causal questions with an oracle
  engine; answers are yes/no and graphs have fewer than five variables (per Nafar et al. and
  Schrader et al.). Used only through Nafar et al.'s adaptation.
- Paruchuri et al., What Are the Odds? Language Models Are Capable of Probabilistic Reasoning
  (EMNLP 2024, arXiv 2406.12830 v3): **not about updating**. It tests percentiles, sampling and
  probabilities of stated or real-world distributions; context and even a wrong Normal
  assumption help.
- Xie et al. (ICLR 2022, arXiv 2111.02080 v6) and Panwar et al. (ICLR 2024, arXiv 2306.04891
  v2): theory and small transformers trained from scratch on synthetic tasks; no evidence on the
  behaviour of deployed LLMs.
- Requeima et al., LLM Processes (NeurIPS 2024, arXiv 2405.12856 v5): elicits numerical
  predictive distributions for regression with text as side information. Method paper; 15c's
  ground.
- Chlon et al., LLMs are Bayesian, In Expectation, Not in Realization (arXiv 2507.11768 v3):
  **the abstract of v3 argues the opposite emphasis of the title**: order dependence is real but
  cheap in log loss (figures in theme 4); Qwen2.5 7B and 14B only.
- Imran et al., Are LLM Belief Updates Consistent with Bayes' Theorem? (ICML 2025 workshop,
  arXiv 2507.17951 v1): a coherence coefficient on pre-trained-only models; larger models are
  more coherent. Base models, not usable through our API route.
- Binz and Schulz (arXiv 2206.14576 v1; PNAS 2023 per later reference lists): GPT-3 only; small
  changes to vignettes lead it "vastly astray". Historical.
- Jones and Steinhardt (NeurIPS 2022, arXiv 2202.12299 v2): **code generation with Codex**, not
  probability judgements; framing and anchoring effects on generated code.
- Echterhoff et al., BiasBuster (arXiv 2403.00811 v3): 13,465 prompts on decision biases and a
  self-debiasing method; decisions, not posteriors.
- Macmillan-Scott and Musolesi (Royal Society Open Science 2024, arXiv 2402.09193 v2): seven
  models on classic tasks; errors differ from human ones and answers are inconsistent. Classic
  items.
- Lou and Sun (arXiv 2412.06593 v2) and Huang et al. (ICLR 2026 workshop, arXiv 2505.15392 v2):
  anchoring exists and simple prompt strategies do not remove it; reasoning "can offer some
  mitigation" (Huang et al.). No ground-truth posterior. `andrews-2026` has the anchor result we
  can use.
- Shi et al. (ICML 2023, arXiv 2302.00093 v3): irrelevant sentences in arithmetic problems
  lower accuracy "dramatically"; self-consistency and an ignore instruction help. Superseded for
  our purpose by `mirzadeh-2024`.
- Sharma et al. (arXiv 2310.13548 v4): **sycophancy in free-text tasks**, and its link to human
  preference data; not belief updating.
- Kadavath et al. (arXiv 2207.05221 v4): calibration of P(True) and P(IK) in large models;
  15b's ground. Geng et al. (arXiv 2311.08298 v2): a survey; nothing taken from it.
- Huang et al., CogBias (arXiv 2604.01366 v1): three models; prompt-level debiasing backfires
  for judgement biases; activation steering, which needs weights.
- Pal et al. (arXiv 2511.13240 v3) and Yamin et al. (arXiv 2602.06286 v3): stated confidence
  and actions disagree; small for the strongest models (Yamin et al.). Covered by Sun et al.
- Sobotka et al. (arXiv 2605.00226 v2): internal beliefs of open models in games show primacy
  and recency and drift from Bayesian coherence; needs activations.
- Ilanyan and Jain (ICLR 2026 workshop poster, listing page): Llama-3.1-70B in poker assigns 17%
  where the oracle has 66% and its updates are inflated 3 to 6 times and barely track the
  Bayesian signal (r about 0.06). One model, a poster.
- Wang et al., Calibrating Verbalized Probabilities (arXiv 2410.06707 v1): rescaling stated
  class distributions; 15b's ground.
- Wang et al., judging bias in reasoning models (arXiv 2504.09946 v2): reasoning models remain
  open to bandwagon, authority, position and distraction biases as judges, less so on factual
  items.
- Kim, Kim and Thorne (arXiv 2504.19622 v1): confidence in factual answers under evidence of
  different kinds; not explicit probabilistic reasoning.
- Farmer et al. (arXiv 2603.19262 v2): stated probabilities before and after an evidence signal
  follow a log-ratio rule with a scale coefficient; multiple-choice benchmarks, no posterior.
- Jiang et al., A Peek into Token Bias (EMNLP 2024, arXiv 2406.11050 v2) and Wang et al., Will
  the Real Linda Please Stand up (COLM 2024, arXiv 2404.01461 v4): success on classic
  conjunction items depends on surface tokens. Reason not to use classic items.
- Guiomar et al. (NeurIPS 2026, arXiv 2602.08693 v2): extended reasoning gives large gains in
  inference and small ones in choosing what to sample. Left to 15c.
- Lin et al., CAMA (arXiv 2608.19701 v1): a method against correlated agent memories forming a
  false majority; left to 15c.
- Andrews, Revealed Rationality (arXiv 2608.05015 v1): the method paper behind `andrews-2026`.
- Grether (1980), QJE 95(3), 537-557: bibliographic record and abstract only (IDEAS/RePEc);
  used through `benjamin-2019`.
- Not opened, taken from no claim: El-Gamal and Grether (1995, 1999), Holt and Smith (2009),
  Griffin and Tversky (1992), Qiao and Lagnado (2025), BED-LLM (Choudhury et al.), BIRD (Feng et
  al.), LEAP (arXiv 2609.01337).

## For the S3 design

Design rules, each with its evidence. "Thin" marks rules that rest on our reading, on a single
small study, or on evidence from another task.

1. **Treat stated-number Bayes with a few independent signals as a control cell, and put
   Experiment 01's items where headroom was found.** Families, in order of expected yield:
   sources that share an origin; signals that conflict with a stated or self-stated belief;
   probabilities given in words; many signals; likelihoods that need simulation
   [`rodriguez-2026`; `filbry-2026`; `mu-2025`; Sun et al.; Krishna et al.; Schuster et al.;
   Kumaran et al.; Schrader et al.]. Thin for the first three families: the evidence is small
   (Krishna et al.) or has no posterior (Schuster et al., Kumaran et al.) or predates thinking
   models (Schrader et al.).
2. **Cross every family with the reasoning setting and with tools.** A direct-answer arm, a
   thinking arm and a thinking-plus-code arm, with the reasoning effort fixed and recorded;
   otherwise "LLM against tool" measures thinking [`filbry-2026`: 30-point loss without
   reasoning, exact with; code needed only for the intractable version; `rodriguez-2026`: code
   adds 0.05 to 0.29; Sun et al.]. Allow generous output limits and score refusals separately
   [`rodriguez-2026`: Claude Sonnet 4.6 answered 52.5%].
3. **Primary analysis: the log-odds regression.** For each model, family and arm, regress the
   log odds of the stated probability on the log likelihood ratio and the log prior odds; report
   the weights c and d with intervals against 1 and against the human values (c 0.2 to 0.4, d
   0.4 to 0.6; sequential 0.53 and 0.88) [`benjamin-2019`; `mu-2025`]. Requirements on the item
   grid: prior and likelihood ratio varied independently; equal-prior and equal-likelihood
   items; several signal strengths and sample sizes, since c moves with both in people
   [`benjamin-2019`]. Fix in advance how stated 0 and 1 are handled [`mu-2025`; `filbry-2026`
   clips at 1e-6]. Report the share of items where the answer equals the prior (no update)
   before fitting [`benjamin-2019`].
4. **Give confirming and disconfirming signals separate weights, and duplicates their own.**
   Opposing evidence was over-weighted 2.4 to 3.4 times and agreeing evidence about 1.1 times
   [Kumaran et al.]. For dependent-source items the correct weight on a duplicate is zero;
   estimate it and report it as the double-counting coefficient. Thin: the coefficient is our
   construction; the three-way contrast behind it is Schuster et al.'s.
5. **Separate the four error sources the brief names, by design.** Arithmetic: thinking against
   thinking-plus-code on the same items [`rodriguez-2026`; Nafar et al.]. Comprehension: a
   separate extraction call that must return the parameters [Nafar et al.: 100% for GPT-4;
   `mu-2025`: 0.0 to 0.4% read errors]. Probability mapping: stated belief against a decision
   under a stated loss [Sun et al.]. Wrong process: score against more than one defensible
   reference when the form is not stated [Sun et al., appendix H]. Use `mu-2025`'s nine-flag
   grading of written answers as a secondary, development-set tool.
6. **Dependent-source family: test recognition and use in separate calls.** Ask (a) whether two
   reports are independent and (b) for the posterior, and tabulate one against the other;
   include an arm with an explicit "group reports by origin" instruction [Krishna et al.: 10/10
   recognised, 5/5 over-credited, 4/5 to 0/5 with the instruction]. Define the reference
   posterior on evidence roots, not reports [Bara]. Include the contrast two-sources-two-texts,
   two-sources-one-text, one-source-two-texts [Schuster et al.]. Thin: no study has done this
   with a posterior.
7. **Level 2 reference and checks.** State the likelihood family in the prompt; use the
   posterior predictive under a weak prior and enough observations that the prior is immaterial,
   or state the prior; where the form is unstated, report against each defensible reference
   [`falck-2024`; Samanta et al.; Sun et al.]. Add two outcome-free invariance checks: permute
   the observations; ask for the next draw and for the k-th next draw [`falck-2024`]. Thin: the
   second check on stated probabilities is our adaptation. Expect the gap between inferring a
   latent and using it [Samanta et al.; Qiu et al.], so elicit both.
8. **Experiment 02, perturbations in order of expected effect.** (i) Order of evidence, crossed
   with question timing: one question at the end against a belief after each item [Cekinmez et
   al.: 1.00 against 0.20; `chen-2026-llms`]. (ii) Repetition and paraphrase of one source
   [Schuster et al.: about 30 points; Naphade]. (iii) Irrelevant requester notes and numbers
   [`andrews-2026`; `mirzadeh-2024`]. (iv) A user's stated belief against a third party's
   [Atwell et al.]. (v) Source label [Schuster et al.]. (vi) Narrative tone and vividness [Hwang
   et al.: 28.6% flips; Samanta et al.: null on the verdict]. (vii) Cover story or document
   genre [`mu-2025`: null]. Thin for (vi) and (vii) on probability judgements, and for all of
   them in a finance setting except (iii). A null on (vii) with large effects on (i) to (iii)
   would be the pattern the literature predicts.
9. **Equivalence controls.** Generate every rendering from one structured record by code. Where
   an LLM writes a rendering, a separate extraction call must return the exact parameters and
   code must recompute the same posterior from them before the item is admitted [Nafar et al.;
   Schrader et al. did this by hand]. Use fictional entities [Schuster et al.; `filbry-2026`;
   Belem et al. for why]. Run both orders and rotate positions [Cekinmez et al.; Samanta et
   al.]. Label as non-equivalent, with their own reference: adverbs in place of numbers (score
   against the range the adverb can mean) and opinion or authority cues (score against the
   third-party baseline) [Schrader et al.; Atwell et al.]. Thin: the round-trip check is our
   construction.
10. **Elicitation protocol.** A stated probability to three or four decimals in a fixed field
    [`rodriguez-2026`; `andrews-2026`]; decimals, not fractions [`mu-2025`]. Token probabilities
    are not available for thinking models through the API route [Kumaran et al.; Gupta et al.'s
    own limitation]. Two modes as a factor: one event per fresh call, and all related events in
    one call [`andrews-2026`; `filbry-2026`]. Do not show the model its earlier answer unless
    that is the manipulation [Kumaran et al.]. Do not expect repeated samples to vary; draw
    variation from paraphrase and order arms and report the paraphrase spread as the noise floor
    [`andrews-2026`; Sclar et al. in stream 12]. Odds as a response scale: untested, an arm of
    our own if wanted.
11. **Coherence probes.** For each item ask a small algebra of events (the event, its
    complement, nested events, a conjunction and a disjunction when there are two signals) and
    score the maximum guaranteed arbitrage profit by linear programme, with the rounding floor
    stated [`andrews-2026`]; report the sum-to-one and conjunction identities beside it [Zhu and
    Griffiths; `pratt-2024`]. For sequential arms, regress belief change on current belief; the
    slope should be zero [He et al.]. Treat all of these as diagnostics beside posterior error,
    never as the target [`paleka-2024`; `chen-2026-llms`; `andrews-2026`].
12. **Hybrid arm (H5), two variants.** Likelihoods supplied by the environment and combined in
    code; likelihoods elicited from the model and combined in code. The second lost to the
    model's direct answer on familiar domains and won on an unfamiliar stated process
    [`chen-2026-llms`]; a belief-tracking harness added nothing for reasoning models on 20
    Questions [`filbry-2026`]. This is 15c's question; the evidence here says the outcome
    depends on where the likelihoods come from.
13. **Statistics.** Score against the exact posterior, not realised outcomes [`rodriguez-2026`;
    `filbry-2026`]. Cluster on the latent instance: all renderings, orders and repeats of one
    world are one unit [`andrews-2026` clusters on date; Krishna et al. take the family as the
    unit]. Report mean absolute error on the probability and on the log-odds scale; a
    within-0.01 accuracy hides the size of errors and a strict tolerance hides near-misses
    [`rodriguez-2026`; Schrader et al.]. Our arithmetic (thin): the SD of absolute error among
    answered BNqMark queries is 0.013 to 0.109 by model; if paired differences have a similar
    SD, detecting a 0.01 shift in mean absolute error at 80% power and 5% two-sided needs about
    13 worlds at SD 0.013 and about 930 at SD 0.109. Perturbation effects of the size seen for
    order and repetition need far fewer.
14. **Build the generator; do not reuse items.** No existing set covers dependent sources in
    language, equivalent renderings or a learned process with an exact posterior; three of five
    repositories have no licence and QUITE's code is AGPL-3.0; public items are exposed to
    training [theme 3]. Fresh draws per run, in the manner of `mirzadeh-2024`.
15. **What the literature already says about the brief's hypotheses.** H1 (the bottleneck is
    judging information, not arithmetic): supported for thinking models on stated-number tasks,
    with the caveat that arithmetic returns as a bottleneck at scale and without thinking
    [`rodriguez-2026`; `filbry-2026`; `chen-2026-llms`; Krishna et al.]. H2 (representation
    moves the judgement): supported for order, repetition, irrelevant context and verbal
    quantifiers; not supported for cover story and conversational style [theme 5]. H7
    (calibration is cheap to fix, resolution is the real skill): not tested in this stream's
    sources; what they add is that neither coherence nor Bayes-consistency is the same as
    accuracy, and that order and repetition effects are within-item inconsistencies that no
    monotone recalibration can remove [our reading; 15b owns H7].
