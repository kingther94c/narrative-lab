# Stream 16c: replay methods, update sweep (October to December 2026) (draft)

Sources checked 2026-12-26, for sub-study S2 "replaying history to a commercial-model PM without
look-ahead" (report `../../../reports/2026-12_s2-replay/README.md`; review
`../../design/s2_design_review_2026-12-12.md`). The question: is there any method S2 has not
tried? Notes are in `../papers/`; all 13 rows are in `16c_replay_methods_update.csv`: 3 deep notes
and 10 triaged rows. About 33 search and fetch calls. Already covered and not repeated: streams
08 and 09 in full, 03, 15b section 2, 15c section 2. Papers there are cited by key only (for
example `li-2025` FactFin, `jia-2026` HindsightBench, `li-2026` FinCAD, `merchant-2025`,
`gao-2025` LAP, `paleka-2024`, `nakayashiki-2026`, and stream 13b's Wu et al. 2024 counterfactual
tasks and stream 04's RFC-BENCH). This draft is not merged into `../matrix.csv`.

## What the stream establishes

**1. New work on look-ahead in financial and economic backtests, October to December 2026**

- **Verified fact. The first survey of the finance literature finds no black-box remedy beyond
  those S2 tried.** Its taxonomy (input masking, prompting, steering, decoding, retrieval with
  claim checks, RL training, output filtering) has no counterfactual-outcome evaluation, no
  synthetic data, no bias-adjusted estimator and no repeated-sampling debiasing; it calls
  existing methods inconsistent and without guarantees (Wu and Yang, survey, 8 December 2026).
- **Empirical finding. Scale does not remove the memory S2 measured.** More training data per
  parameter lowers memorisation slowly and not to zero; headline financial results are the kind
  of frequently repeated content expected to stay memorised (Levy and Merchant, 2 December 2026,
  abstract). This agrees with S2's Table 1.
- **Verified fact. The new finance benchmarks gate retrieval, not memory.** Timestamp-gated
  document stores (Investor's Last Exam: Claude Opus 5.5 66.9 of 100) and minute-stamped news
  with blind and named runs (rta-bench-1: no significant alpha in 91 runs; seed-only reruns
  differ by 5.2 points) handle what the agent can look up. Neither proposes a remedy for what
  the model remembers.
- **Empirical finding. A post-cutoff disclosure study supplies a placebo S2 has not run.**
  Six open-weight models forecasting EPS from 8,476 post-cutoff filings were about as accurate
  on word-scrambled filings as on the real ones, and over 90% of their answer variance was
  sampling noise (Mitts, Ofir and Shillo, read through the authors' blog post). Small open
  models only.

**2. Correcting a contaminated backtest instead of blinding it**

- **Empirical finding. The pre-minus-post gap is not a leak measure.** Four of five flagship
  models showed gaps of +0.044 to +0.061 Brier on questions they could not have memorised,
  attributed to better knowledge of the months near the cutoff (`zhang-2026-temporal-leakage-adjusted-scores`).
  S2's readout, old minus clean, is this gap.
- **Empirical finding. A difference in differences against a clean control model recovers
  planted leakage, with outputs only.** On LoRA twins with outcome documents planted at 0 to 64
  per question, inflation rose from -0.003 to +0.063 and the estimators returned null on clean
  questions; a deliberately weak control inflated the estimate to +0.055, so control choice
  decides the answer (`zhang-2026-temporal-leakage-adjusted-scores`). Adjusted score = measured score minus the
  estimated leak.
- **Empirical finding. Leakage concentrates where an honest forecast would have been wrong.**
  Under the convex-pull model P = (1 - w) P_hon + w Y, inflation is b0 w (2 - w); in the twins
  it was 13 times larger in the hardest fifth of honest Brier than in the easiest, and partial
  pull (w = 0.3) already gives half the full effect (`zhang-2026-temporal-leakage-adjusted-scores`).
- **Empirical finding. Aggregate gaps of zero can hide cancelling errors.** Stratifying
  per-question gaps against a clean model by clean difficulty showed that earlier mitigations
  overstated restoration (Hou et al., abstract; its decoding fix needs token control).
- **Verified fact. Nobody has tested a black-box, repeated-sampling version of prior
  subtraction.** FinCAD names it and does not evaluate it (`li-2026`, as read in stream 08 and
  in this pass's search results); the survey lists none.

**3. Counterfactual or perturbed-outcome replays**

- **Verified fact. In finance the only design that alters facts so the right answer changes is
  FactFin** (`li-2025`, already in stream 08), scored on trading, not on a disclosure-based
  fundamentals call, and with no comparison against post-cutoff skill.
- **Empirical finding, outside finance. Rewriting old items to new answers has not been shown
  to restore clean behaviour.** Twenty benchmark-update strategies, scored question by question
  against a clean model, did not beat leaving the benchmark unchanged on contamination
  resistance (Sun et al., abstract; whether counterfactual rewrites were among them not
  checked).
- **Verified fact.** A "counterfactual social world" benchmark anonymises entities and shifts
  dates but keeps the real outcomes and reports no comparison with real post-cutoff events
  (SocietyBench).
- **Open question.** Whether skill scored against an altered answer matches skill on real
  post-cutoff cases. No study found measures it.

**4. Synthetic or simulated worlds as learning grounds**

- **Empirical finding. Simulated-world skill is mostly general capability.** Over 24 models,
  scores correlated 0.86 [0.69, 0.93] with a capability index; partial on it, correlations with
  real forecasting benchmarks were 0.59, 0.67 and -0.25, every interval including zero
  (`lee-2026-forecastbench-sim`).
- **Empirical finding. Training on synthetic relation families transfers to new synthetic
  domains, unevenly to new structures**: 0.126 [0.018, 0.242] MAE under domain plus structure
  shift, little under structure shift alone; training on real resolved questions helped small
  models and not a 32B model, and untrained frontier models were already at the trained level
  (`daliberti-2026-inductive-forecasting`).
- **Verified fact. No study found tests whether skill or a lesson learnt in a synthetic world
  transfers to real post-cutoff cases**; ForecastBench-Sim's authors say so of their own
  benchmark. Stream 15c's `nakayashiki-2026` stays inside synthetic worlds too.

**5. Faster clean feedback**

- **Verified fact. Targets that resolve at a scheduled release exist and accrue clean episodes
  at each release**: hourly macro nowcasts scored at the release and by announcement-window
  returns (LiveMacroEval); analyst revisions and target-price changes as outcomes of a frozen
  model's score (Lehner and Lopez-Lira); analysts who forecast within 10 trading days of a
  filing as the benchmark for model revisions (Mitts et al.).
- **Empirical finding. Outcome-free agreement did not track accuracy in the one disclosure
  study.** Model pairs agreed on revision direction about as often as chance and revisions
  moved towards realised EPS about a third of the time (Mitts et al.). Stream 08's
  `paleka-2024` remains the only positive evidence that consistency tracks later Brier, and
  forcing consistency did not help.
- **Open question.** Whether any target resolving within weeks of a release (consensus
  revision for next quarter, guidance revision, announcement return) is close enough to next
  quarter's fundamentals direction to stand in for it. Nobody has measured it for an LLM.

## Gaps

- No black-box, outcome-scored correction of a contaminated backtest on company disclosures.
- No counterfactual-outcome replay scored against the altered answer and compared with
  post-cutoff skill.
- No synthetic-to-real transfer test of a lesson or of skill for any LLM forecaster.
- No validated fast proxy for a quarterly fundamentals label.
- None of the new studies includes Claude Opus 5.5 except ILE's leaderboard.

## Limits of this pass

- Three deep notes rest on partial reads of arXiv HTML (one to two thirds of each, through a
  machine extraction). In `zhang-2026-temporal-leakage-adjusted-scores` the main difference-in-differences
  tables and the paraphrase protocol were not read.
- The 10 triaged rows rest on abstracts; Mitts et al. on the authors' blog post, not the SSRN
  paper.
- Not opened: Kathiravelu (SSRN 6995518, not found); Eliseev and Seleznev (arXiv 2601.07992);
  TEMPO (arXiv 2605.18843); Schreiter et al. (European Financial Management); the C-BOD and
  dynamic-template benchmark papers seen in search results. Nothing is claimed from them beyond
  what the survey says of them.
- Searches in this pass were general web searches restricted by wording, not by date; work
  posted in the last weeks of December may be missed.

## For the S2 design

1. **New remedies, October to December 2026.** One that S2 has not tried: a leak-adjusted score
   from a difference in differences against a clean control model (`zhang-2026-temporal-leakage-adjusted-scores`; black-box; keeps all numbers because nothing is blinded; leak measured on planted
   twins). Everything else is retrieval gating, survey or training. *Empirical finding.*
2. **Counterfactual-outcome replays.** Only FactFin in finance; no evidence that skill on
   altered answers matches post-cutoff skill; rewriting did not restore clean behaviour in
   general benchmarks. Does not add a route beyond S2's altered figures and the composite
   company. *Verified fact / open question.*
3. **Synthetic worlds.** Transfer to real cases untested; cross-model skill on simulations is
   mostly general capability. Low prior as a learning ground for S2. *Empirical finding / open
   question.*
4. **Correcting estimators.** The main change this pass brings: S2's yardstick is the naive gap,
   and S2 already has the control the correction needs (Opus 4.8, clean on the bounded quarters,
   EXP-0139). Leak should also rise with honest difficulty, a test S2 can run on its existing
   calls. Black-box repeated-sampling subtraction remains untested anywhere. *Empirical finding
   / hypothesis.*
5. **Faster feedback.** Release-scheduled targets and 10-day analyst windows exist; none is
   validated as a proxy for a quarterly fundamentals label; outcome-free agreement did not track
   accuracy in the one disclosure study. *Verified fact / open question.*

**Methods S2 has not tried**

- **Leak-adjusted score by difference in differences (model by window).** Needs Opus 5.5 and
  Opus 4.8 on the same companies in two windows (bounded quarters and the clean quarter), two
  or three samples per call, all on one day; a trend test of Opus 4.8 on an earlier clean
  window; a pre-registered statement of the parallel-change assumption. Gives an adjusted
  old-episode score without blinding.
- **Leak stratified by honest difficulty.** Needs, per old episode, an honest-error measure
  (code's or the clean-calibrated PM's Brier) and the existing open-text calls; prediction: the
  leak rises steeply with honest error. Cost: analysis only.
- **Black-box prior subtraction by repeated sampling.** Needs K samples of the closed-book call
  (company and quarter only) and of the open call per episode; fit P_open = a + b P_release +
  c P_closed on old episodes and read the release-only part; validate on the clean quarter,
  where c should be zero. Untested in the literature (`li-2026`).
- **Shuffled-outcome control for any replay lesson.** Needs the same lesson pipeline run with
  outcomes permuted across episodes (`daliberti-2026-inductive-forecasting`); separates
  episode skill from base rates.
- **Scrambled-text placebo.** Needs one arm with the release's words shuffled within sentences;
  tells how much of the PM's clean skill needs the text in order (Mitts et al.).
- **Faster proxy target.** Needs analyst consensus revisions for next quarter in the 10 trading
  days after each release, and a check on old and clean episodes that the proxy's direction
  agrees with the fundamentals label often enough to be worth scoring.
