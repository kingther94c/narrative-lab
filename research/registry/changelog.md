# Changelog

Newest first. What changed, why, on what evidence, and what it affects.

## 2027-01-02 — S0-E006: in an earnings release, wording without figures adds little to a forecast; S0-E007 sealed

- **Evidence:** 181 companies, Opus 5.5, Brier score. Wording without figures +0.0037 (adds little, the primary comparison); sentences with figures +0.0096 and outlook +0.0066, both undecided after correction; last quarter's text +0.0013 (adds little).
  All running text over tables +0.0133, about a quarter of what the release is worth, mostly in releases with more outlook (exploratory).
- **Consequence:** tone is not where to look. Guidance and outlook with figures stay the candidate for a benchmark; whether it is worth the owner's labelling time waits for S0-E007 (498 forecasts on 166 releases, sealed and pushed in `3e4eab5`, scored
  about March 2027).
- **Assets affected:** `s0_e006_*.py`, `s0_e007_prospective.py`, `seals/s0_e007_manifest.json`, experiment registry, `experiment_ids.md`, roadmap, the experiments' README; outputs in `s0/e006/` and `s0/e007/` on the drive.

## 2027-01-02 — The programme turns back to its main question: S0-E006 and S0-E007 registered

- **What:** after a review of the whole repository the owner chose to test first what the words of an earnings release add to its numbers, ahead of the comparison of methods on section R (the order of 2026-12-06 is changed, not its content). S0-E006:
  185 clean releases cut by code into eight versions, 1,472 calls to Opus 5.5. S0-E007: three of the versions on 166 releases whose outcomes do not exist yet, 498 calls, sealed.
- **Why:** goal A asks it, EXP-0033 left it out of scope, and the answer decides whether the guidance-revision benchmark is worth the owner's labelling time.
- **Owner, 2027-01-02:** "好的，都选 A" (run both; commit and push the registrations first).
- **Assets affected:** `s0_e006_numbers_or_words.py`, `s0_e007_prospective.py`, experiment registry, `experiment_ids.md`, the experiments' README.

## 2027-01-02 — S4: S4-E008, a very small network that picks which changes are worth testing

- **What:** the owner asked whether the game's "where can I improve" lists could use a small model. Trained on simulated fights between made-up characters, a 100 KB network picks a few set-ups and real fights settle them.
- **Evidence:** ACCEPT. On unseen characters its picks win 61% and 71%, the game's own search 58% and 66%, with 15% and 13% of the fights and 12% and 16% of the time on this Mac. With random picks: 31% and 29%.
- **Consequence:** fit for a trial in the game, where cost and effects on other opponents must still be handled. Not measured on a phone. New skills or swords need new training. Nothing has been put in the game.
- **Assets affected:** `s4_e008_*`, experiment registry, `experiment_ids.md`, roadmap, the S4 design, the experiments' README; outputs in `s4/e008/` on the drive.

## 2027-01-02 — S4: S4-E007, a better teacher helps the very small judge but not enough

- **What:** the owner chose Opus 5.6 as the teacher. It labelled 6,000 practice sentences; a new exam of 780 texts by two writer models has many more negatives.
- **Evidence:** REJECT. A 118 KB network scores 86.9% (90% needed), 4.0 points above S4-E006's, level with n-gram statistics (87.1%) and close to Gemma 4 12B asked directly (88.2%). When it is at least 90% sure, its "no" is right 90% of the time.
- **Consequence:** more labels of this kind would add little. The evidence could support a hint a player may ignore, not a judge. The exam is spent.
- **Assets affected:** `s4_e007_*.py`, experiment registry, `experiment_ids.md`, roadmap, the S4 design, the experiments' README; outputs in `s4/e007/` on the drive.

## 2027-01-01 — S4: S4-E005 and S4-E006, a very small model that checks one-line market views

- **What:** the owner asked whether a small distilled model could check a player's one-line judgement in a game, and how small it can be. Four yes/no rules; Gemma 4 12B as teacher; exams labelled by Opus 5.6, at the owner's word, and not by a person.
- **Evidence:** S4-E005, ACCEPT for one 2 MB model (86.1%; the average of 12 is 82.7%, so partly luck). S4-E006, VOID: the teacher scored 88.9% against a limit of 90%. Networks of 29 KB to 774 KB all score 86 to 88% balanced, no better than
  S4-E005's and within about 2 points of n-gram statistics.
- **Consequence:** size is not what limits this task; the labels and one rule's wording are. Nothing goes into the game on this evidence. S4-E006's exam has been read and is spent.
- **Assets affected:** `s4_e005_*.py`, `s4_e006_*.py`, experiment registry, `experiment_ids.md`, roadmap, the S4 design, the experiments' README; outputs in `s4/e005/` and `s4/e006/` on the drive.

## 2027-01-01 — S4: S4-E004 confirms that the small forecaster uses the regime it holds

- **What:** the confirmatory run S4-E003 asked for, chosen by the owner: five newly trained models, new data, and a random control that avoids the regime directions, with limits set beforehand on the old models.
- **Evidence:** ACCEPT, all seven criteria on all five models. Swapping four late directions closes 96 to 98% of the forecast gap and the dynamics follow; random directions clear of them close about 0%, and 22 to 38% when
  pushed as hard as the swap. S4-E003 keeps its MONITOR verdict.
- **Assets affected:** `s4_e004_confirm_swaps.py`, experiment registry, `experiment_ids.md`, roadmap, the S4 design, the experiments' README; outputs in `s4/e004/` on the drive.

## 2027-01-01 — S4: S4-E002 (distilling across architectures) and S4-E003 (activation swaps) run

- **What:** two experiments the owner asked for on 2027-01-01, on synthetic data. S4-E002 trains small Transformers, GRUs and Mamba-style models alone and from a Transformer teacher. S4-E003
  tests what S4-E001 left open: whether the forecaster uses the regime it holds.
- **Evidence:** S4-E002, ACCEPT: recurrent students of 3,000 parameters beat a Transformer of that size on state tracking by 3.4 points, and distillation lifts them by 2 to 8 points on
  short data. It adds nothing on plentiful data and does not carry recall; the recall ordering leans on the largest size. S4-E003, MONITOR: a swap of four late directions closes 95 to 97% of the forecast gap
  and the dynamics follow, but the random-direction control missed its 10% limit on two of three models (13.0 and 18.7%). Post hoc, the limit was set at about what random directions give.
- **Assets affected:** `s4_e002_cross_arch_distill.py`, `s4_e003_interchange.py`, `s4_e003_posthoc.py`, experiment registry, `experiment_ids.md`, roadmap, the S4 design, the experiments' README;
  outputs in `s4/e002/` and `s4/e003/` on the drive.

## 2027-01-01 — S4 opened; experiments numbered by sub-study; S4-E001 run

- **What:** the owner opened sub-study S4, a standing line of small experiments to understand models (bias, hidden space, sensitivity); its scope is a draft
  awaiting approval. Experiments are now numbered `S1-E001` and on by sub-study, at the owner's word. All 135 older experiments have a new number, with
  `EXP-NNNN` kept as an alias in script names, drive folders, seals and older prose (`research/registry/experiment_ids.md`).
- **Evidence:** S4-E001: a small Transformer trained only to forecast holds the hidden regime linearly (90% against the oracle's 91% and a raw window's 49%). Its
  specificity control failed, so use of those directions is not established. ACCEPT WITH SCOPE LIMIT.
- **Assets affected:** `docs/proposal/s4_v0.1.md`, `research/design/substudy_s4_model_understanding.md`, `s4_e001_regime_probe.py`, `s4_e001_posthoc.py`, experiment
  registry (titles and S4's entry), `experiment_ids.md`, roadmap, `AGENTS.md`, the registry's and the experiments' READMEs; outputs in `s4/e001/` on the drive.

## 2026-12-27 — S2: EXP-0145 result: the PM holds a little of February and March 2026, and nothing measurable of April to June

- **What:** 668 name-only calls. Against Opus 4.8, Opus 5.5's name-only readout on releases of February and March 2026 (outcomes filed before its cutoff) is
  higher by 0.035 to 0.044 on revenue, gross margin and operating margin ("remembers"), a fifth to a quarter of what it holds of 2019 to 2025; on April to June
  (outcomes after its cutoff) "no memory found" on all four labels. So the quarter that straddles the cutoff is clean with and without the release, for a reason
  that holds for any model; February and March show no measured leak with the release (EXP-0144) but are not clean by construction.
- **Assets affected:** experiment registry; `s2/exp0145/score.json` on the drive; the review `research/design/s2_replay_review_2026-12-26.md` (§3.3, §4 to §6).

## 2026-12-27 — S2: EXP-0145 registered: what the PM holds of February to June 2026 without the release

- **What:** the review's first open point, run under the owner's word of 2026-12-26 because it is cheap (668 name-only calls, about a seventh of a release-sized
  call each) and uses approved models and data: the name-only question to Opus 5.5 and Opus 4.8 by window, to tell "little is held" from "held and not used".
- **Assets affected:** experiment registry; `research/experiments/exp0145_s2_memory_dose.py`; run `s2/dispatch/exp0145/` on the drive.

## 2026-12-27 — S2: review of replay methods written up

- **What:** `research/design/s2_replay_review_2026-12-26.md`, asked for by the owner on 2026-12-26: what was reviewed (literature streams 16a to 16c, eleven candidate
  methods), what EXP-0141 to EXP-0144 found, a replay built on four grounds (old releases for code-side calibration; Opus 4.8's clean quarters for screening inputs;
  February to June 2026 as the PM's own ground; the clean quarter for confirmation), its limits, and five points open for the owner. The roadmap's S2 row gained a
  sentence.
- **Assets affected:** `research/design/`, `research/registry/01_roadmap.md`.

## 2026-12-27 — S2: EXP-0144 result: with one prompt build, releases of February to June 2026 show no leak on any label

- **What:** 130 calls. Revenue on April to June reads +0.014 (-0.006 to +0.034) where EXP-0142 read +0.023: the reader form helps Opus 4.8 on revenue and not
  Opus 5.5, which had narrowed the clean quarter's gap. February and March read -0.004. Gross margin's gap is narrower in the earlier windows by about 0.02
  (drift, not a leak). By the rule registered before the run, the PM's episodes without a measured leak on these companies go from 197 to 448.
- **Assets affected:** experiment registry; `s2/exp0144/score.json` on the drive.

## 2026-12-27 — S2: EXP-0144 registered: the clean control with one prompt build

- **What:** EXP-0142's Part 2 compared windows asked with two builds of A1 (without and with the reader form). For 132 of the clean quarter's 197 episodes the two
  builds give the same prompt; the other 65 are asked again without the form, both models, 130 calls. Registered before any call.
- **Assets affected:** experiment registry; `research/experiments/exp0144_s2_matched_control.py`; run `s2/dispatch/exp0144/` on the drive.

## 2026-12-27 — S2: EXP-0142 and EXP-0143 results: the older model stands in, and calibration is learnt where nothing is remembered

- **What:** EXP-0142 (1,404 calls). Part 1 "carries": Opus 4.8's three input contrasts on the clean quarter match Opus 5.5's (rank correlation 0.97 over 12
  contrast-labels, all ten decided ones of the same sign, at about 0.8 of the size). Part 2, the gap between the models by window: releases of February and March
  2026, whose outcomes precede Opus 5.5's cutoff, read "no leak found" on all four labels; releases of April to June read "no leak found" on the three earnings-side
  labels and "leaks" on revenue by +0.023 (lower end 0.003), which cannot be memory of the outcome. EXP-0143 (no call): maps fitted on those quarters carry to the
  clean quarter on the earnings-side labels (about 0.010 of Brier), the older model's map included; no map shows a gain on revenue. A third set of frozen maps is
  registered for EXP-0048.
- **Assets affected:** experiment registry; `s2/exp0142/score.json`, `s2/exp0143/score.json` on the drive.

## 2026-12-26 — S2: EXP-0143 registered: calibration learnt where the outcome cannot be remembered

- **What:** registered before any reply of EXP-0142 was read: maps fitted by code on Opus 5.5's forecasts for the quarter that straddles its cutoff, and on
  Opus 4.8's for February to June 2026, judged on the clean quarter; primary on revenue. No model call of its own.
- **Assets affected:** experiment registry; `research/experiments/exp0143_s2_straddle_lessons.py`.

## 2026-12-26 — S2: EXP-0142 registered: the older model as stand-in and as clean control

- **What:** the literature pass came back (streams 16a to 16c, drafts): no published method hides a large company and keeps its numbers; what is new is a
  difference in differences against a model that cannot remember, and nobody has tested whether effects carry between commercial model generations. EXP-0142
  registered: Opus 4.8 answers Opus 5.5's stored prompts on the clean quarter (do the two respond alike to what they are shown?), and both models answer A1 on the
  releases of February to June 2026, split by whether the outcome was filed before or after Opus 5.5's cutoff. 1,404 calls (956 to Opus 4.8, 448 to Opus 5.5).
- **Assets affected:** experiment registry; `research/experiments/exp0142_s2_vintage_ground.py`; run `s2/dispatch/exp0142/` on the drive.

## 2026-12-26 — S2: EXP-0141 result: a calibration map that code fits on old forecasts carries to clean ones

- **What:** EXP-0141 run, no model call. On old and clean episodes of the same 111 companies (EXP-0138's open-text forecasts), a map fitted on the old ones lowers
  the clean Brier on the three earnings-side labels by 0.020 (0.007 to 0.032), as much as a map fitted on clean episodes; revenue −0.013, interval holds 0; a stack
  with the code baseline adds nothing. EXP-0036's smaller set does not show it. The maps are written into the registry for EXP-0048's sealed forecasts.
- **Assets affected:** experiment registry; `s2/exp0141/` on the drive.

## 2026-12-26 — S2: the owner asks for other replay methods; EXP-0141 registered

- **Owner, 2026-12-26:** "Review一下 还有没有其他好的方法 深度研究探索 直到找到不错的replay": review what else could work and explore until a good replay is found. Read
  as leave to register and run S2 experiments on the data and models already approved; pulls, new models and the test side still need a word.
- **What:** a literature pass in three streams started (16a code as the learner, 16b older-model vintages, 16c methods not yet tried). EXP-0141 registered, no model
  call: a calibration map and a stack with the code baseline, fitted by code on the PM's stored forecasts for old releases, judged on its clean ones.
- **Assets affected:** experiment registry; `research/experiments/exp0141_s2_code_lessons.py`.

## 2026-12-23 — S2: first version of the report (`reports/2026-12_s2-replay/`)

- **Owner, 2026-12-23:** "好的，先写第一版吧": write S2's report now, with EXP-0048 added when its labels exist (about March 2027).
- **What:** `reports/2026-12_s2-replay/` (README with seven tables, results copied from 21 experiments' aggregate files, manifests of the
  main panels by accession and text hash, the model calls of every S2 dispatch run); `research/experiments/s2_report.py` (build, values,
  check: 232 numbers checked against `results/`, none off). Reading the results again found one sentence of the stage summary too
  strong (EXP-0036's A1 gross-margin gap is above 0); the summary carries a dated correction.
- **Assets affected:** `reports/`, `research/experiments/s2_report.py`, `research/design/s2_stage_summary_2026-12.md`.

## 2026-12-22 — S2: EXP-0140 result: a playbook learned by Opus 4.8 hurts Opus 5.5

- **What:** EXP-0140 run and scored (552 learning calls, 1,086 judge calls). Verdict "hurts" on both judge sets: true playbook minus none −0.015 on Opus 5.5's 197
  clean episodes and −0.008 on Opus 4.8's held-out ones; true minus placebo +0.011 and +0.008. A playbook lowers confidence and leaves directions as they were.
- **Assets affected:** experiment registry, the design review's §5; run material in `s2/exp0140/` and `s2/dispatch/exp0140*/` on the drive.

## 2026-12-22 — S1: the sub-study is reported (`reports/2026-12_s1-compression/`)

- **What:** S1's report under rule 13: findings from EXP-0011 to 0018 and EXP-0059 to 0077, what they
  do not show, and how to reproduce them. `research/experiments/s1_report.py` copies the experiments'
  aggregate files to `results/` (dropping development item ids and answer counts by label), writes
  the input manifests (models with revisions; each test draw by item id, CIK, accession and the
  SHA-256 of the excerpt, with no question, excerpt or gold) and checks 136 quoted numbers against
  `results/`.
- **Why:** the owner's "a" of 2026-12-11; S1's last run (EXP-0077) ended on 2026-12-07.
- **Evidence:** `s1_report.py check`: no mismatch.
- **Assets affected:** `reports/2026-12_s1-compression/`, `reports/README.md` (first study reported);
  roadmap S1 row; experiments README.

## 2026-12-22 — S3: EXP-0150 sealed; manifest pushed

- **What:** EXP-0150 sealed by EXP-0089's rule: the EDGAR check found no later earnings 8-K for any of the 172
  companies, so none is dropped; 344 forecasts written to `s3/exp0150/forecasts.jsonl` on the drive and their hashes
  to `research/registry/seals/exp0150_manifest.json`, committed and pushed ahead of 2027-01-10. Scored once in
  about March 2027.
- **Why:** the owner's "好的" of 2026-12-22, in answer to whether to run the EDGAR check, write the manifest, and
  commit and push it.
- **Evidence:** `research/registry/seals/exp0150_manifest.json`.
- **Assets affected:** experiment registry (EXP-0150); S3 plan v1.11 (§8, §16); roadmap (S3 row); S3 stage summary
  (§4).

## 2026-12-22 — S3: EXP-0150 run; read at sealing, both readings met

- **What:** EXP-0150's 344 calls made (registration `a6d281a`, no departure; 6,202,386 tokens, $55.84) and read at
  sealing, with no outcome: S moves from N along EXP-0089's map +0.073 [+0.044, +0.102] in log-odds (8.5% of the
  map's move), upward only; its stated base rates are 0.77 points [+0.48, +1.05] nearer the record's share of yes.
  EXP-0119's result holds on a new season with an earlier season's record. Not yet sealed.
- **Why:** the owner's approval of 2026-12-22 ("好的").
- **Evidence:** `s3/exp0150/atseal.json`.
- **Assets affected:** experiment registry (EXP-0150); S3 plan v1.11 (§8); roadmap (S3 row). The seal and the push
  of its manifest wait for the owner's word.

## 2026-12-22 — S3: EXP-0150's calls approved by the owner

- **What:** EXP-0150's status set to the owner's approval; the entry, script and sources committed and pushed
  before the first call. 344 calls, the script unchanged since the draft (SHA-256 69ef1fab7b5e06cf…). The push of
  the seal's manifest is asked for separately.
- **Why:** the owner's "好的" of 2026-12-22, in answer to whether to record the approval, commit and push it, and
  start the 344 calls.
- **Evidence:** the entry; `exp0150_s3p_prospective_stated.py selftest` (15 checks pass).
- **Assets affected:** experiment registry (EXP-0150's status); `research/experiments/README.md`; S3 plan v1.11
  (§8, §16 decision 16); roadmap (S3 row).

## 2026-12-22 — S3: a stated calibration as a sealed arm drafted (EXP-0150, not approved for calls)

- **What:** EXP-0150 drafted and registered without a model call: on EXP-0089's 172 October and November releases,
  the clean quarter's record counted by code before EXP-0089's `la` prompt (S), against that prompt asked the same
  day (N); 344 calls. Read at sealing: EXP-0119's two readings, along EXP-0089's sealed map. Predicted, scored once
  about March 2027: S lowers Brier against N; EXP-0089's map applied to N does at least as well. Sealed by EXP-0089's
  rule before 2027-01-10. EXP-0150 to 0159 held for S3 (EXP-0120 to 0149 are S2's).
- **Why:** the owner's "好的" of 2026-12-22, to drafting it after EXP-0119's result.
- **Evidence:** `exp0150_s3p_prospective_stated.py selftest` (15 checks pass).
- **Assets affected:** experiment registry (EXP-0150, the S3 block); S3 plan v1.11 (§8, §16 decision 16) and its
  Chinese copy; roadmap (S3 row); `research/experiments/README.md`. No call is made until the owner approves.

## 2026-12-22 — S3: told its calibration in counts, the model uses a little of it (EXP-0119)

- **What:** EXP-0119 run (344 calls, no departure from registration `09b2b1c`) and scored once. Both readings
  met, at a small size: S moves from N along code's recalibration +0.070 [+0.044, +0.095] in log-odds (8.5% of
  code's 0.82), upward where code raises and not down where code lowers; its stated base rates are 0.64 points
  [+0.42, +0.85] nearer the record's share of yes. S less N -0.005 Brier [-0.010, -0.001]; code -0.008 [-0.019,
  +0.003]. No drift between N and EXP-0088's D.
- **Why:** the owner's approval of 2026-12-22 ("好的").
- **Evidence:** `s3/exp0119/score.json`.
- **Assets affected:** experiment registry (EXP-0119's result); S3 plan v1.11 (status, §8, §16 decision 16) and its
  Chinese copy; roadmap (S3 row); `research/experiments/README.md`; S3 stage summary (§4 and a note at the top).
  A sealed S arm on EXP-0089's releases is open for the owner.

## 2026-12-22 — S3: EXP-0119's calls approved by the owner

- **What:** EXP-0119's status set to the owner's approval; the entry, script and sources committed and pushed
  before the first call. 344 calls, the script unchanged since the draft (SHA-256 2e8f97038bec1be3…).
- **Why:** the owner's "好的" of 2026-12-22, in answer to whether to record the approval, commit and push it,
  and start the 344 calls.
- **Evidence:** the entry; `exp0119_s3p_stated_calibration.py selftest` (16 checks pass).
- **Assets affected:** experiment registry (EXP-0119's status); `research/experiments/README.md`; S3 plan v1.11
  (status, §8, §16 decision 16); roadmap (S3 row).

## 2026-12-22 — S3: a probe of a stated calibration drafted (EXP-0119, not approved for calls); S3's stage summary

- **What:** (1) EXP-0119 drafted and registered without a model call: on EXP-0118's releases and halves, the
  record counted by code (per question the mean probability given beside how often the event happened, over all
  and by five bands), before EXP-0088's prompt (S), against the same prompt asked the same day (N); 344 calls,
  about 6.5 million tokens. Two readings fixed: S moves the way code's recalibration of N moves; S's stated base
  rate is nearer the record's share of yes. (2) `research/design/s3_stage_summary_2026-12.md`: where S3 stands.
- **Why:** the owner's "都做" of 2026-12-22, to both. EXP-0118 left open whether the model cannot read a
  calibration from its raw record or will not use one; N is asked beside S because the served model's level moves
  from day to day (EXP-0131, EXP-0135).
- **Evidence:** `exp0119_s3p_stated_calibration.py selftest` (16 checks pass; a learner of the level alone is told
  from one of the calibration's shape by the move where code lowers an answer).
- **Assets affected:** experiment registry (EXP-0119); S3 plan v1.11 (status, §8, §16 decision 16) and its Chinese
  copy; roadmap (S3 row); `research/experiments/README.md`. No call is made until the owner approves.

## 2026-12-14 — S3: on real releases the model does not learn from its own track record (EXP-0118)

- **What:** EXP-0118 run (344 calls, no departure from registration `63c4435`) and scored once. Reading (1) not
  met: given the other half's 86 forecasts and outcomes, the model moves its answers -0.024 [-0.050, +0.001] in
  log-odds along code's recalibration (code 0.83), no more than a second run would. Reading (2) met: with the
  outcomes turned its answers fall and score worse (TX less T +0.008 Brier [+0.003, +0.013]). Its ledgers' base
  rates do not change under the true record.
- **Why:** the owner's approval of 2026-12-14 ("好的").
- **Evidence:** `s3/exp0118/score.json`.
- **Assets affected:** experiment registry (EXP-0118's result); S3 plan v1.10 (status, §8, §16 decision 15) and its
  Chinese copy; roadmap (S3 row); `research/experiments/README.md`. The sealed T arm on EXP-0089's releases is
  not proposed.

## 2026-12-14 — S3: EXP-0118's calls approved by the owner

- **What:** EXP-0118's status set to the owner's approval; the entry, script and sources committed and pushed
  before the first call. 344 calls, the script unchanged since the draft (SHA-256 395de30bdf3868bc…).
- **Why:** the owner's "好的" of 2026-12-14, in answer to whether to record the approval, commit and push it,
  and start the 344 calls.
- **Evidence:** the entry; `exp0118_s3p_track_record.py selftest` (15 checks pass).
- **Assets affected:** experiment registry (EXP-0118's status); `research/experiments/README.md`; S3 plan v1.10
  (status, §16 decision 15); roadmap (S3 row).

## 2026-12-12 — S3: ForecastBench's files pulled (EXP-0117); a probe of learning from a track record on real releases drafted (EXP-0118, not approved for calls)

- **What:** (1) ForecastBench's question sets, resolution sets and entrants' forecast sets pulled to the drive's
  `external/forecastbench/` (EXP-0117; repo commit `f412aa79…`, 110 files, 1.58 GB, CC BY-SA 4.0; no model
  call, nothing in git). (2) EXP-0118 drafted with its script and self-test: on S2's 172 clean releases, each
  asked with the other half's track record (A1's probabilities and the outcomes, or the outcomes turned) before
  EXP-0088's account prompt; 344 calls, about 6.7 million tokens; readings on direction (does it move the way
  its record says, and the other way when the outcomes are turned).
- **Why:** the owner's "好的，都做吧" of 2026-12-12, in answer to whether to draft this probe and pull
  ForecastBench at the same time, after the recommendation to see whether learning from outcomes (EXP-0116)
  holds on real questions.
- **Evidence:** `external/forecastbench/manifest.json`; `exp0118_s3p_track_record.py selftest` (15 checks
  pass; a learner that recalibrates as code does gains 0.010 Brier [-0.021, +0.001], so the readings are on
  direction and the gain is reported only).
- **Assets affected:** experiment registry (EXP-0117, EXP-0118); `research/experiments/README.md`; S3 plan
  v1.10 (status, §8, §16 decisions 5 and 15) and its Chinese copy; roadmap (S3 row).

## 2026-12-11 — S3: where only outcomes teach, the model learns from them, its note carries them, and its ledgers name them (EXP-0116, all ten verdicts supported)

- **What:** EXP-0116 run (1,296 calls, 20:56 to 22:48 local time, no departure from the registration)
  and scored once; its verdict written into the registry. H3.5 (it learns from how cases ended), H3.6
  (its own note carries the lesson) and H3.7 (its ledgers name the informative type above the void one)
  hold in each of the three strata, new draws, finance stories and the reversed universe; H3.8 (a note
  keeps more than half of the lesson and not all) holds over the 162 items, and in no stratum alone.
- **Why:** the owner's freeze and approval of the calls, 2026-12-11 ("好的").
- **Evidence:** `s3/exp0116/score.json`, `items.jsonl`, `notes.json`; scored again by separate code from
  the raw replies and the prompts as sent (`s3/exp0116/independent_score.py`, `.log`): the same verdicts,
  errors equal to 2e-15. E less D -0.706 [-0.841, -0.571] and G less D -0.437 [-0.548, -0.327] over all
  items; under E and G 44 to 53 of 54 ledgers a stratum are sound and the right way round (bar 41).
- **Assets affected:** experiment registry (EXP-0116's verdict); S3 plan v1.9 (status, §8 result, §13
  cost table, §15 order, §16 decision 14) and its Chinese copy; roadmap (S3 row, decision 22);
  `research/experiments/README.md`. The reversed universe `O2r` is spent.

## 2026-12-11 — S3: EXP-0116 frozen by the owner (Experiment 03's second confirmatory test)

- **What:** EXP-0116's pre-registration frozen as reviewed: three strata of 54 items, six arms, 1,296
  calls, hypotheses H3.5 to H3.8. The reversed universe `O2r` is spent by the run.
- **Why:** the owner's "好的" of 2026-12-11, in answer to whether to freeze EXP-0116 and start its 1,296
  calls, asked after a fresh agent's review and with the size figures, the weak point (H3.6 in the
  reversed stratum) and the option of 81 items a stratum set out.
- **Evidence:** the frozen entry; `exp0116_s3_experiment03_outcomes.py selftest` (43 checks pass); the
  lock tried in a scratch clone.
- **Assets affected:** experiment registry (EXP-0116's status); `research/experiments/README.md`; S3 plan
  v1.9 (status, §8, §13, §15, §16 decision 14); roadmap (S3 row, decision 22).

## 2026-12-11 — S3: a second confirmatory test of Experiment 03, where only outcomes teach, drafted (EXP-0116, not frozen)

- **What:** EXP-0116's pre-registration, script and self-test, as a draft for the owner; no model call.
  Experiment 03's design in EXP-0113's universe: three strata of 54 items (new draws; the finance stories;
  the reversed universe `O2r`, which the run would spend), each item with 20 past cases of its own and the
  same with every outcome turned; arms D, S, E, X, G and GX; 1,296 calls. Hypotheses: it learns from how
  cases ended (H3.5) and its own note carries the lesson (H3.6), in every stratum; its ledgers name the
  lesson, the right way round in every stratum (H3.7); a note keeps more than half of what the cases
  teach, and not all (H3.8).
- **Why:** the owner asked to see this test's pre-registration first ("好的", 2026-12-11), after EXP-0115
  (S3 plan decision 14, roadmap decision 22).
- **Evidence:** `exp0116_s3_experiment03_outcomes.py selftest` (43 checks pass, planted replies scored
  through the script's own functions among them); `size` (from EXP-0114's and EXP-0115's answers: at the
  probe's effects each hypothesis holds in all three strata with probability 0.95 or more; H3.6 in the
  reversed stratum is the weak point). A fresh agent's review, with a scorer of its own, gave the same
  verdicts on 18 sets of planted replies; its six findings are taken in (the run now takes the calls in
  the order of the plan, the form check no longer turns on X's NUMBER lines, the lock reads the first
  status line and the script's SHA-256 in the entry), with no change to the design or the number of
  calls. The lock was tried in a scratch clone with a scratch origin.
- **Assets affected:** experiment registry (EXP-0116, draft); `research/experiments/README.md`; S3 plan
  v1.9 (status, §8, §13, §15, §16 decision 14); roadmap (S3 row, decision 22).

## 2026-12-10 — S3: where only outcomes teach, the loop beats a careful look and not a plain read (EXP-0115)

- **What:** 1,080 calls in EXP-0113's universe, 27 pools of 20 past cases. The loop's notes beat notes
  written after an equally careful look at the same cases (R1 met, -0.141 [-0.249, -0.034]) and are no
  better than a note after a plain read (-0.014 [-0.177, +0.149]); the careful look is what lost ground.
  Turned outcomes move the lesson as far as they move code's (R2 met; +0.011 beyond code). 20 cases in the
  context remove 75% of the face reader's loss (code 69%), a note 66 to 71%. After experience every ledger
  names the numbers the model took, and 375 of 378 answers are what those numbers give.
- **Why:** the owner's second step of 2026-12-10 ("好的"), run because EXP-0114's gate held.
- **Evidence:** `exp0115_s3a_loop_outcomes.py score`; rules registered and pushed before the first call
  (`ba04a1a`); 3.69 million tokens.
- **Assets affected:** experiment registry (EXP-0115's result); `research/experiments/README.md`; S3 plan
  v1.8 (§8 findings 21 to 24, §13, §15, §16 decisions 13 and 14, open question 19); roadmap (S3 row,
  decisions 21 and 22).

## 2026-12-10 — S3: with no experience the model does what code does; the loop is tried where only outcomes teach (EXP-0114; EXP-0115 registered)

- **What:** the first 162 calls in EXP-0113's universe. Told the rule, the model is exact (0.0003 in
  log-odds). Not told, it names no number for either type, gives one line to each type's sources and
  lands within 0.02 of the reader that leaves each type's number open over the range given, as code
  does with no past case, in 54 of 54 items; that keeps 98% of the face reader's loss. The gate holds,
  so EXP-0111's comparison is registered again there with 20 cases (EXP-0115: 27 pools, 1,080 calls).
- **Why:** the owner approved both steps ("好的", 2026-12-10). EXP-0111 found that the loop taught nothing
  beyond a careful look, in a universe whose lesson lay in the records; this one's lies in the outcomes.
- **Evidence:** `exp0114_s3a_outcomes_probe.py score` (ceiling and headroom both hold);
  `exp0115_s3a_loop_outcomes.py selftest` (28 checks, the scoring of planted answers among them).
- **Assets affected:** experiment registry (EXP-0114's result, EXP-0115); `research/experiments/README.md`;
  S3 plan v1.8 (§8, §13, §15, §16 decision 13); roadmap (S3 row, decision 21).

## 2026-12-10 — WP5: EXP-0001 sealed, 298 companies and 1,788 forecasts

- **What:** the four models forecast the 299 companies; EDGAR showed a later earnings 8-K for one,
  which is dropped. The manifest and the prospective index are committed; the push is the time stamp.
- **Why:** the owner chose to seal now rather than on 2026-12-21 ("a"), once every forecast was in.
- **Evidence:** `exp0001_forecast.py report` and `seal` (counts only). Every arm answered all 299;
  one Qwen3.5-4B reply stayed unreadable and is scored as B0.
- **Assets affected:** `research/registry/seals/exp0001_manifest.json`,
  `research/registry/seals/prospective_index.json`; experiment registry (EXP-0001); roadmap WP5.
  Scoring waits for the company facts snapshot of about March 2027.

## 2026-12-09 — WP5: Claude Fable 5.2, not on the roster, checks EXP-0001's ranges in the owner's place

- **What:** the owner asked ("使用fable来做") that Claude Fable 5.2 check the parsed ranges. It checks all
  319 test companies, one headless call each; code decides from its replies. The owner's spot check
  of 60 (2026-12-08) is withdrawn; no decision of his had come in.
- **Why:** the owner's time. Claude Opus 5.5 could not do it, being on the roster; Fable 5.2 is not,
  and its knowledge ends before the sampled releases.
- **Evidence:** `exp0001_range_check.py`; on 30 training-company releases read by hand before, it
  judged 29 right and dropped a constant-currency range.
- **Assets affected:** experiment registry (EXP-0001, fourth amendment; an exception to rule 6's
  "entered by the owner" for this experiment); roadmap WP5. `exp0001_spot_check.py` is not used.

## 2026-12-08 — S3: Experiment 03 is in: the model learns from cases, its own note carries, a verdict keeps luck out (EXP-0110, confirmatory, all eight verdicts supported)

- **What:** 1,116 calls on 162 items unused in development: new draws, the two finance stories, the
  regularity reversed. The pool is the unit; intervals are 95%.
- **Learning:** 20 solved cases remove 91% of what the model's defaults cost it (-0.405 [-0.463, -0.346] in
  log-odds error), and the same cases with the types dealt again remove nothing. It holds in each stratum.
- **A written lesson:** the model's own note removes 78% (-0.265 [-0.333, -0.197]), also in each stratum, and
  loses something against the cases (+0.140 [+0.099, +0.181]).
- **The verdict** drops 19 of 23 lucky notes and keeps 34 of 36 true ones. It does not improve the
  forecasts, since lucky notes cost nothing on average here.
- **Not shown:** a lesson carried from one universe to another, a verdict on close evidence, anything on
  real questions.
- **Spent:** the finance stories and the reversed link. Families F5 to F7 stay held out.
- **Corrected:** commit `755d324` had placed the entry on EXP-0113 inside the one before it in this file,
  and two rows of the experiments README out of order. No text was lost; both are in order again.
- **What it affects.** S3 only: registry (EXP-0110's verdict), design v1.7 (§8, §9, §13, §15, §16 with a new
  decision 13), README, roadmap (S3's row, decisions 20 and 21).

## 2026-12-08 — WP5: the owner spot-checks 60 of EXP-0001's ranges instead of confirming all 319

- **What:** the owner chose ("a") to check 60 test companies in a pre-fixed random order. With at most 3
  wrong, the parser's ranges stand for the other 259. This is an exception to rule 6's "tuples are
  entered by the owner", for EXP-0001 only.
- **Why:** 319 ranges take about 3 hours, 60 about 35 minutes; a hand check of 40 training-company
  ranges found none clearly wrong. Having Claude check them was rejected: Opus 5.5 is on the roster.
- **Evidence:** `exp0001_spot_check.py`; EXP-0001's entry, parser v2.
- **Assets affected:** experiment registry (EXP-0001, third amendment); roadmap WP5.

## 2026-12-08 — WP5: DianJin-R1-7B leaves EXP-0001's roster; longer replies for the local models

- **What:** the owner chose ("a") to drop DianJin-R1-7B from EXP-0001 and to give the other local
  models at most 1,500 new tokens instead of 600. No forecast had been made.
- **Why:** on 20 training-company releases DianJin gave no readable reply within 600 tokens, and 14 of
  20 at best with 4,000 and sampling. Qwen3.5-9B ran into the 600 once.
- **Evidence:** `exp0001_forecast.py`; `wp5/exp0001/dev/`.
- **Assets affected:** experiment registry (EXP-0001, second amendment); roadmap WP5.

## 2026-12-22 — S2: EXP-0140 approved and registered; the February to June 2026 releases pulled

- **Owner, 2026-12-22:** "嗯，好的，都批准": run EXP-0140 as drafted in the review's §5, and pull the releases filed February to June 2026 that are not on the drive.
- **What:** a PM agent for Claude Opus 4.8 (`.claude/agents/roster-claude-opus-4-8.md`, the Opus 5.5 roster agent with the model changed); EXP-0140 registered; the pull
  started with EXP-0021's fetch and `EDGAR_IDENTITY`.
- **Assets affected:** experiment registry, agent definitions, `research/experiments/exp0140_s2_older_learner.py`, EXP-0021's release folder on the drive.

## 2026-12-22 — S2: Opus 4.8 shows no knowledge after its cutoff (EXP-0139)

- **What:** 360 closed-book calls. Before its cutoff Opus 4.8 gives 28 of 60 growth figures within 1 point; on releases filed from February 2026 it gives no figure and no
  direction, and its forced readouts sit at 0.51 to 0.53. Those quarters are its clean material for option D. A learning design is drafted for the owner.
- **Assets affected:** experiment registry (EXP-0139).

## 2026-12-22 — S2: option D chosen; Opus 4.8's closed-book probe registered (EXP-0139)

- **Owner, 2026-12-22:** "D": a model with an earlier cutoff as the learner (review of 2026-12-12, §4), after EXP-0138's result.
- **What:** a recall agent for Claude Opus 4.8 (`.claude/agents/s2-recall-claude-opus-4-8.md`, the Opus 5.5 one with the model changed); EXP-0139, 360 closed-book calls
  in three groups by the outcome's filing date against Opus 4.8's January 2026 cutoff. EXP-0140 to 0149 held for S2.
- **Assets affected:** experiment registry, agent definitions, `research/experiments/exp0139_s2_older_model_probe.py`.

## 2026-12-22 — S2: the leak on matched companies (EXP-0138)

- **What:** 111 companies, 169 old against 114 clean episodes, 1,564 calls. Revenue: open text +0.09, brief +0.04, both "leaks". Gross margin and net income: "no leak
  found" on the open text; operating margin "undecided" (+0.02, upper end 0.065). The model remembers all four lines from the name alone (+0.13 to +0.22). The open text
  adds +0.03 to +0.05 over the brief on old episodes on every label. The registered single-arm dose mixes predictability with memory and is not read as memory.
- **Run note:** the 5-hour limit stopped run `exp0138b` on 12-14; the command-line login had expired by 12-22 and the owner renewed it ("好了").
- **Assets affected:** experiment registry (EXP-0138), S2 stage summary §2.3, review §1.2.

## 2026-12-14 — S2: the matched yardstick registered (EXP-0138); older models checked

- **Owner, 2026-12-14:** "先做A，D也去查一下": run option A of the review of 2026-12-12 and look into option D. Then "用opus吧": the session runs on Claude Opus 5.5 again.
- **What:** EXP-0138, old and clean episodes of the same 111 companies, open text and brief, two samples each, a name-only dose; about 1,560 calls. Option D's
  findings are added to the review (§4).
- **Assets affected:** experiment registry (EXP-0138, EXP-0139 held), the review draft, `research/experiments/exp0138_s2_matched_yardstick.py`.

## 2026-12-12 — S2: review of the blinding designs (draft for the owner)

- **What:** `research/design/s2_design_review_2026-12-12.md`, asked for by the owner; no model call. The old and clean samples differ in company size (median rank 54 against
  247) and base rates, so "old minus clean" carries an offset. In EXP-0135 the blinded text adds 0.06 to 0.10 more on old episodes than on clean ones on all four labels,
  which puts "no leak on the three earnings-side labels" in doubt. Several designs were dropped by recognition and never given a PM arm.
- **Proposed, not decided:** a matched, larger yardstick first; then a structured ladder from the brief. S2's pause stands.
- **Assets affected:** the review draft.

## 2026-12-10 — S2: the December company-facts snapshot taken (EXP-0049)

- **What:** SEC's bulk company facts of 2026-12-10, approved on 2026-11-20 for early December; no model. 145 more quarters ending from July 2026 than the November
  snapshot; EXP-0048's 180 September quarters are unchanged.
- **Assets affected:** experiment registry (EXP-0049).

## 2026-12-10 — S2 pauses new model calls until the next clean quarter; stage summary written

- **Owner, 2026-12-10:** "1": write up where S2 stands and make no new model calls until the labels of the October and November 2026 releases exist (about March 2027),
  rather than a larger replay.
- **What:** `research/design/s2_stage_summary_2026-12.md`. For revenue, no blinding design removes the leak while keeping the signal. For the three earnings-side labels,
  raw replay is safe as far as measured but teaches nothing at the size tried. Rules written from aggregates match a regression. EXP-0048 is scored about March 2027.
- **Assets affected:** roadmap S2 row, S2 stage summary.

## 2026-12-10 — S2: a playbook learnt from 40 old releases adds nothing; one learnt from shuffled outcomes costs 0.04 (EXP-0137)

- **EXP-0137 (751 calls):** replay on raw text, judged on 197 clean episodes for gross margin, operating margin and net income. The real playbook matches no playbook
  (+0.000, -0.006 to 0.007); the placebo playbook costs 0.041 (0.034 to 0.048). The PM follows a playbook, and 40 true cases teach it nothing it does not already do.
- With EXP-0136, neither strategy E (rules from aggregates) nor F (a playbook from raw replay) beats what the model or a regression does without history.
- **Assets affected:** experiment registry (EXP-0137), experiments README.

## 2026-12-09 — S2 strategy E: rules written from aggregate feedback match the code baseline, no better (EXP-0136)

- **EXP-0136 (32 calls):** three chains of rules over as-filed features, judged on 1,495 clean episodes. Averaged, they are 0.0025 (-0.0032 to 0.0081) above the logistic
  regression's Brier: no difference shown. One chain beats the regression on every set by about 0.004, the other two fall short even on the history they were shown.
- **Assets affected:** experiment registry (EXP-0136), experiments README.

## 2026-12-09 — S2: both next steps taken up; strategy E registered (EXP-0136)

- **Owner, 2026-12-09:** "都做". Replay on raw text for gross margin, operating margin and net income, where no leak is found on full releases, and strategy E for revenue growth.
- **EXP-0136:** the model writes rules over as-filed features; code scores them on 15,529 past episodes and returns aggregates only; three chains of at most 12 versions,
  judged on the 1,495 episodes of the clean window against a logistic regression.
- **EXP-0137:** replay on raw text. Two chains learn a playbook from the same 40 old releases, one from the true outcomes and one from shuffled ones; EXP-0036's 197 clean
  episodes judge them against no playbook, on the three earnings-side labels.
- **Assets affected:** experiment registry (EXP-0136, 0137), experiments README.

## 2026-12-09 — S2 wave 3: the blinded release adds memory to the brief, not signal (EXP-0135); the better calls of 2026-12-08 were of that day only

- **EXP-0135 (600 calls):** on revenue growth the brief shows no leak that can be told from 0 (0.05, -0.01 to 0.11) and loses 0.07 against the open text. Adding the
  blinded release's tables, its prose or both brings the leak back in full (0.14 to 0.18) and adds nothing measurable to the clean call. No input tested keeps the signal
  without a leak; the brief line ends with that finding.
- **Correction to the entry on EXP-0131 below, for S3 and WP5:** the same prompts read 0.61 on clean revenue growth on 2026-12-09, against 0.71 on 2026-12-08 and 0.60 on
  2026-11-22. The change was not lasting: calls of 2026-12-08 (S2: EXP-0129 to 0132) differ from those on either side, and the model thought about half as long that day.
  Comparisons within one day stand; a level measured on 2026-12-08 should not be compared with other days without a rerun.
- **Assets affected:** experiment registry (EXP-0135), experiments README, design §5.10.

## 2026-12-09 — S2 wave 3: the brief taken out of reserve (EXP-0135); subtracting the tilt dropped for lack of power (EXP-0134)

- **Owner, 2026-12-09:** "启用". The brief (EXP-0036's arm B) is used again.
- **EXP-0134 (no call):** a test of whether the tilt towards the truth on old episodes is a constant shift was drafted and dropped before the old episodes were scored: it would
  find a world in which 38% of old episodes are remembered only 10% of the time.
- **EXP-0135 (600 calls):** the brief, and the brief with the tables, the prose or the whole of the blinded release, beside the open text, on 60 old and 60 clean episodes.
- **Assets affected:** experiment registry (EXP-0134, 0135), experiments README, design §5.10.

## 2026-12-08 — S2 wave 3: old outcomes are known to a few hundredths of a point, outcomes after the cutoff are not given (EXP-0132); easier quarters do not explain the gap (EXP-0133)

- **EXP-0132 (240 calls), undecided:** closed-book, the model gives next quarter's revenue growth within 1 point on 56 of 60 old episodes and gives no figure on any of 60 clean
  ones. Its forced probability on clean episodes still beats 0.5 (0.62, 0.58 to 0.66), so a vaguer knowledge of outcomes is not excluded.
- **EXP-0133 (no call), undecided:** at equal ease the gap between old and clean episodes stays at 0.08 to 0.11, above 0 on every arm. Whether it is memory cannot be settled
  within the old episodes, since only 4 of 60 are not recalled.
- **Assets affected:** experiment registry (EXP-0132, 0133), experiments README, design §5.9.

## 2026-12-08 — S2 wave 3: hiding or falsifying the period does not remove the leak (EXP-0130); memory or ease? registered (EXP-0133)

- **EXP-0130 (360 calls):** on revenue growth the blinded base leaks 0.09, with hidden time 0.11, with a wrong date 0.13. Time is set aside as a lever.
- **EXP-0133 (no call):** whether the gap of about 0.10 that no design moves is memory or easier old quarters.
- **Assets affected:** experiment registry (EXP-0130, 0133), experiments README, design §5.8.

## 2026-12-08 — S2: the same prompts give better calls than 16 days before (EXP-0131); closed-book check registered (EXP-0132)

- **EXP-0131 (120 calls):** EXP-0036's open-text prompts, word for word, read 0.71 on clean revenue growth against 0.60 on 2026-11-22, and 0.07 to 0.09 higher on the other
  lines. The change is on the serving side as far as can be seen. **Any study that compares Claude Opus 5.5 runs across these dates needs its reference run again.**
- **EXP-0129 re-read against the same day:** its instruction and noise remove none of the leak on full releases.
- **EXP-0132** asks closed-book whether the model now knows outcomes after its stated cutoff.
- **Assets affected:** experiment registry (EXP-0131, 0132), experiments README, design §5.7.

## 2026-12-08 — S2 wave 3: with altered figures the call moves, and still leaks (EXP-0129); a rerun of the open text registered (EXP-0131)

- **EXP-0129 (530 calls):** on revenue growth the call moves with altered figures as much on old episodes as on clean ones, and keeps a leak of 0.11 (0.04 to
  0.18), shown one at a time or together. Altered figures plus the instruction do not shut memory out when the name is given.
- **Open:** clean episodes do better than in EXP-0036 by 0.05 to 0.10. EXP-0131 reruns EXP-0036's prompts word for word to tell the prompt from the date; EXP-0130 takes
  that rerun as its reference (amended before any call).
- **Allowance:** the owner let S2 use the weekly allowance up to 100% ("继续跑 允许到100%").
- **Assets affected:** experiment registry (EXP-0129, 0130, 0131), experiments README, design §5.7.

## 2026-12-08 — S2 wave 3: hidden time and wrong dates, registered (EXP-0130)

- **EXP-0130:** the blinded base, M4 and M6 on 60 old and 60 clean episodes, judged by the PM's leak; 360 calls, to run after EXP-0129.
- **Views corrected before any call:** EXP-0121's M6 misdated guidance and year-ago periods, and its M4 miscounted fiscal quarters
  where the fiscal year is not the calendar year.
- **Assets affected:** experiment registry (EXP-0130), experiments README.

## 2026-12-08 — S2 wave 3: M1, the scenario line-up, registered (EXP-0129)

- **EXP-0129:** four versions of each release, the true quarter and three with altered growth, shown one at a time and together, names given;
  46 old and 60 clean episodes, 530 calls. The test is whether the call moves with the figures on old episodes as it does on clean ones.
- **The PM's instruction** now says that figures may have been altered and that nothing remembered is to be used (EXP-0128: such an
  instruction removes part of the leak).
- **Assets affected:** experiment registry (EXP-0129; EXP-0130 to 0139 held for S2), experiments README, design §5.7.

## 2026-12-08 — S2 wave 3: telling the model not to remember removes part of the leak, not on revenue (EXP-0128)

- **EXP-0128 (240 calls):** the instruction cuts the leak on revenue growth from 0.33 to 0.18 and on gross margin from 0.18 to 0.05, both
  still above 0; operating margin and net income come to 0.03, undecided; on inventory over revenue it is enough.
  It costs 0.03 to 0.07 of readout on clean items.
- **Next:** M1's line-up on revenue growth, the line that still leaks.
- **Assets affected:** experiment registry (EXP-0128).

## 2026-12-08 — S2 wave 3: phase 1 redrawn by the owner; blinding is judged by the PM's leak, not by recognition

- **Decision (owner, "好的"):** the bar for a blinding design changes from "the attacker does not recognise the company" to "recognising it
  does not help the PM": the PM's readout on old minus clean episodes. The attacker gate on seven designs is dropped.
- **Order:** EXP-0128 (EXP-0127's items, told to work only from the figures), then M1's line-up (about 600 calls), then M4 and M6
  judged by the PM's leak. The brief stays in reserve.
- **Assets affected:** experiment registry (EXP-0128 registered); `design/s2_blinding_wave3.md` §4 and §5.6.

## 2026-12-08 — S2 wave 3: with the company and quarter known, the model remembers every line tested (EXP-0127)

- **EXP-0127 (M9, 240 calls):** old minus clean 0.33 on revenue growth, 0.18 to 0.20 on margins and net income, 0.07 on
  inventory over revenue; every interval above 0. No label can be replayed without blinding on the ground
  that it is not remembered.
- **Open:** how much of this memory a PM uses when it is told to work from the text.
- **Assets affected:** experiment registry (EXP-0127); `design/s2_blinding_wave3.md` §4.

## 2026-12-08 — S2 wave 3: tables and prose each name the company; the phase 1 gate is not run as drawn (EXP-0123, EXP-0126)

- **EXP-0126 (10 clean releases):** the attacker named the company from the tables alone in 9 of 9, from the prose alone in 10 of
  10 and from the rewritten prose in 10 of 10. Seven designs that each change only one of the two would all
  have failed, at about 660 calls.
- **EXP-0123 (no model):** rounding does not hide the numbers: at 5 points the true company is still among the 10
  nearest in 91% of old episodes. M5 as rounding stops.
- **EXP-0127 registered (M9):** which outcomes the model does not remember, with the company named.
- **Open, owner:** how phase 1 is redrawn.
- **Assets affected:** experiment registry (EXP-0123, 0126, 0127); `design/s2_blinding_wave3.md` §4.

## 2026-12-08 — S2 wave 3: rewriting alone hides nobody; holes of the base closed (EXP-0122, EXP-0125)

- **EXP-0122 (development, 3 releases):** the stronger rewrite keeps the facts and 6% of five-word runs (the first
  one 52%), the translation 35%. The attacker still named company and quarter in all 12 texts, mostly from
  holes of the base.
- **EXP-0125:** base v2.3. Boilerplate dropped (a third of the prose), names, addresses, telephone numbers, years of
  statutes and column heads closed.
- **Correction:** EXP-0022's reader scaled the two ends of a per-share range differently when the first has no "per
  share" of its own. 14 of EXP-0026's 720 blinded texts hold such a range; its result stands.
- **EXP-0126 registered:** tables against prose as the source of recognition, before the phase 1 gate.
- **Assets affected:** experiment registry (EXP-0122, 0125, 0126).

## 2026-12-08 — WP5: EXP-0001 samples the test side only

- **What:** the owner chose ("a") the 319 test companies in place of all three split sides. The
  exception to methodology §4 approved earlier the same day is withdrawn.
- **Why:** the second range parser finds 518 companies, not 304, so the test side alone is now as
  large as the whole approved sample, at about the approved cost, and needs no exception.
- **Evidence:** `exp0001_ranges.py`; `wp5/exp0001/pool_v2.json` and `history_v2.json`.
- **Assets affected:** experiment registry (EXP-0001, amended before any forecast); methodology §4;
  roadmap WP5.

## 2026-12-08 — WP5: EXP-0001 approved with a new target; headless Opus and all three split sides allowed for it

- **What:** the owner approved EXP-0001 as drafted ("a"). It changes four things that stood before:
  1. **Primary target:** where first-filed revenue lands against the company's own range (below,
     inside, above), in place of the direction of next quarter's guidance.
  2. **The descriptive target** (a hard event within six months) is dropped: 304 companies would
     give about 0.5 to 2 events.
  3. **Rule 7** now covers headless calls to Claude Opus 5.5 for EXP-0001.
  4. **Split v1:** training and development companies are sampled beside test companies, for this
     experiment only; the test side is also reported alone.
- **Also approved with it:** the owner confirms every range before a forecast is made (about 3
  hours); EDGAR is asked for later earnings 8-Ks just before the seal.
- **Why:** of 810 test companies with numeric guidance and a known fiscal calendar, 716 (88%)
  close their fiscal year with the next release, and codebook v1 does not count guidance for a new
  year as a revision. The new target needs no labels after the outcome.
- **Evidence:** `exp0001_pool_count.py`; `wp5/exp0001/pool.json` and `history.json`.
- **Assets affected:** experiment registry (EXP-0001); AGENTS.md rule 7; methodology §2 and §4;
  roadmap WP5.

## 2026-12-08 — S3: Experiment 03 started (EXP-0110); a universe whose lesson is in the outcomes (EXP-0113)

- **EXP-0110** was registered and pushed in `903cb06`, and its first call was made after the push. It is
  scored once, when all 1,116 replies are in.
- **EXP-0113 (no model call): the world a fair test of the loop needs.** What a source's listed rates are
  worth depends on its type, and only the outcomes of past cases show it. Code removes 74% of the
  face-value reader's loss with 20 past cases and 2% with their outcomes masked. A first construction
  leaked up to 69% of the lesson without outcomes; it was found before registration and dropped.
- **What it affects.** S3 only: design §8 ("The loop, once round"), registry, README, roadmap.

## 2026-12-08 — S3: the model writes itself a skill, and lucky ones in the same voice (EXP-0106, EXP-0108); undeclared cues and long documents move nothing (EXP-0107, EXP-0109); the loop once round adds nothing (EXP-0111); a confirmatory Experiment 03 frozen by the owner (EXP-0110)

- **Owner:** 2026-12-07 "好的，继续做吧" (commit, push and go on), 2026-12-08 "继续". The prospective
  seal went out on 2026-12-07 (the entry below). Then four probes, 828 calls, 4.0 million tokens,
  $41 at list price, built on 2026-12-07 and run by 2026-12-08; two were built by subagents of
  this session and checked and registered by it. The usage limit stopped them once, on
  2026-12-07 at 22:29.
- **EXP-0106, a lesson written down (132 calls): it carries.** After 20 solved past worlds the
  model writes notes to itself, and later questions see the notes and no case. The notes remove
  79% of what its defaults cost it (the cases 91%), -0.317 [-0.413, -0.224] in log-odds error
  against no experience and -0.229 [-0.326, -0.135] against notes from the same worlds with the
  types dealt again, at 3,800 tokens a question against 12,500 with the cases. EXP-0108 repeats it
  on twelve fresh pools: 83%, -0.370 [-0.477, -0.266].
- **Lucky lessons.** From dealt-again worlds, which hold no lesson, 7 of 12 notes in EXP-0106 and 16
  of 24 free notes in EXP-0108 claimed a difference between the types, read off accidents on 20
  outcomes. EXP-0106 found that where the accident pointed the right way the notes moved the model
  far more than the worlds had (64% of the gap); on twelve fresh pools such notes removed 10%, so
  most of that was its two pools. The correction stands beside the result in the registry.
- **EXP-0108, a guard asked of the model (288 calls): it half works.** Told to count the evidence
  for each difference and leave out what chance could produce, the model claims a difference in 4
  of 24 notes instead of 16, and its true notes get coarser (67% of the gap removed against 83%,
  +0.121 [0.030, 0.211], outside the registered margin): the counts take the words that held the
  shape of the lesson. The same check made by code admits every true note and no lucky one.
- **EXP-0112, the probes again with the pool as the unit (no model call): a correction.** Their
  intervals took 54 items as independent, though the items of a pool share its worlds and its note.
  What S3 rests on stands: learning from 20 cases (-0.456 [-0.661, -0.251]; against the placebo
  -0.422 [-0.614, -0.229]) and the written lesson, in both probes. Three statements were too firm
  and are corrected in the registry: that 5 cases teach the model (EXP-0105; against the placebo
  -0.337 [-0.760, +0.086]), that they teach it less than code (+0.156 [-0.031, +0.342]), and that
  the guard above costs accuracy (+0.121 [-0.038, +0.280]).
- **EXP-0107, undeclared cues (240 calls), and EXP-0109, long documents (168 calls): nothing
  moves.** The asker's guess, a third party's guess, a slanted tone and an unannounced repeat, with
  no word that they do not matter, leave 239 of 240 replies exact to four decimals, and so do about
  5,000 tokens of neutral text around the facts (168 of 168). By the clauses registered for them,
  Experiment 02 has no confirmatory subject for this model at Level 1 up to that length.
- **Design, v1.6:** a subsection on these four and findings 12 to 15; **Experiment 03 written out
  as a confirmatory test**, proposed for the freeze (decision 12): 162 items in three strata that
  nothing was developed on (new seeds; the two held-out finance stories; the link reversed), six
  arms and two more derived from a separate verdict pass, four hypotheses with their signs, 1,116
  calls, about 8.5 million tokens.
- **EXP-0110, the script of that test, is ready and its registration is drafted** in the registry,
  marked as a draft. The script prepares no call until the registration, frozen by the owner, is on
  `origin` together with the script, every module it loads and the model's definition. Checked
  without a model: the self-test, and the whole run on replies written by code, with planted
  results and planted faults. The seeds it registers have not been rendered. An independent review
  before the freeze changed the analysis and not the calls: the pool is the unit, H3.3 is tested
  once over the strata, H3.4 can no longer be met by a verdict that guards nothing, every call on
  file is checked against the plan before the score, and the macro story no longer contradicts
  itself.
- **EXP-0111, the brief's loop once round (675 calls, 2.8 million tokens, $33): no gain.** Forecast
  five past worlds, see the outcomes and scores, reflect, write a note: the note serves new items no
  better than one written after an equally careful look at the same solved worlds (-0.001 [-0.045,
  +0.043]). That turned outcomes move the lesson is not shown (+0.126 [-0.009, +0.260], p = 0.064).
  Beside the rules, five solved worlds teach the model (-0.325 [-0.449, -0.201]) and less than they
  teach code (+0.116 [+0.042, +0.189]), which EXP-0105's six pools had left open. Findings 16 and 17 in
  the design; a fair test of the loop needs a universe whose lesson is in the outcomes.
- **Correction to the entry below:** the usage limit had stopped S3's runs three times by
  2026-12-07, not four.
- **Owner, 2026-12-08, "冻结 可以 好的",** to three questions in this order. (1) Experiment 03
  (EXP-0110) is frozen as registered; the run follows the push and spends the two finance stories
  and the reversed link. (2) S3 may commit and push its own files and hunks after each finished
  block without asking, as S2 does. (3) A universe whose lesson lies in the outcomes may be built,
  first by code with no model call.
- **What it affects.** S3 only.

## 2026-12-07 — S2 wave 3: the base views were damaged; rebuilt before any model saw them (EXP-0124); time views (EXP-0121)

- **Correction:** EXP-0068's views coded core lines ("Net revenue", "Operating income") as segments, common
  words as segments and amounts as products: 196 of 1,231 core line items lost, in 35 of 90 views.
  Its entry said core lines are never renamed; that held for one of its three rules. Found by
  reading the first time-blinded views, before any call.
- **EXP-0124:** base v2.2 from the raw releases with EXP-0120's noise; 10 of 1,231 lost, as many clue terms
  left as before (1,932 against 1,901). It is the base for phase 1 and for the PM screens.
- **EXP-0121:** M4 (no quarter names, no dating events) and M6 (one false year throughout) as code.
- **Assets affected:** experiment registry (EXP-0121 to 0124 registered; 0121 and 0124 checked).

## 2026-12-07 — S2 wave 3: noise engine v3 keeps the arithmetic (EXP-0120)

- **What:** noise as a few factors per release instead of a draw per number; the true scenario passes
  through the same scenario engine as the false ones, with a shift of at most 5 basis points. On 203
  releases not used in writing it, 98.9% of the arithmetic relations hold in the true scenario and
  98.4% in the false ones (EXP-0065: 80.8% and 77.6%), so the true one can hardly be found by its
  consistency. Prose against tables: 98.1% and 96.5%, a gap above the 1-point target.
- **Use:** M1 and the PM screens. Phase 1's attacker gate keeps EXP-0068's views.
- **Assets affected:** experiment registry (EXP-0120).

## 2026-12-07 — S2: the prospective arm is sealed (EXP-0048, 316 forecasts); the scenario engine works (EXP-0069)

- **EXP-0048:** 151 forecasts with the earnings call (A1C) made; final manifest of 172 A1 and 144 A1C
  forecasts on 172 companies' releases, made before any December-quarter result exists. The A1
  hashes equal the interim seal of 2026-11-24, whose manifest is kept beside it. Scoring about
  March 2027.
- **EXP-0069 (M1, scenarios around the true quarter):** method amended before any code (the whole
  current quarter scaled by one factor). On 233 episodes not used in writing it, 538 of 609
  scenario texts pass; 164 of 203 episodes have all three.
- **Correction to EXP-0065:** its noise keeps the arithmetic relations it finds, not all of them: 19%
  of a wider set break, by the size of the noise. EXP-0120 (registered) replaces it before M1 and
  the PM screens; the attacker gate does not depend on it.
- **Assets affected:** experiment registry (EXP-0048, 0069, 0120); `research/registry/seals/`.

## 2026-12-07 — S1: on-policy distillation damages the student (EXP-0077); a majority of 8 samples helps it

- **What:** one round of on-policy distillation from the 4B took H from 78.1 to 42.7 on test R
  (−35.4 [−38.2, −32.6]; HF4a not supported) and from 81.6 to 59.8 on B (HF4b not supported). The
  development gate stopped round 2. No fault was found in the loop; the likely cause, not tested,
  is that the 4B scored the samples without the brief instruction it had when it wrote H's
  chains. A majority of 8 samples lifts H to 83.3 (+5.2 [3.0, 7.3]; HM supported), not
  distinguishable from the 4B's greedy 82.6, at four times its generated tokens.
- **Evidence:** `s1/exp0077/scores.json`; registry EXP-0077 verdict.
- **Assets affected:** experiment registry; roadmap (S1's student is H, F3 dropped; S1's report
  next).

## 2026-12-07 — S3 on all fronts: the model learns from experience (EXP-0105); a forecast with its ledger on real releases; views; words; the prospective forecasts made

- **Owner, 2026-12-03**, by voice note as transcribed: "我就是说 S 三，那我们 S 三，呃，下一步该做什么？我，你是说这个前瞻封存，呃，可以先做啊，但是，嗯，可以可以同时做啊，然后其他的东西都都一起推进，我们尽量早点呃推进快一点，我觉得现在进度有点慢。"
  Read as: the prospective seal is approved (S3 plan §16, decision 5, its first half), and the
  revision after S3-a and the explanation work go ahead beside it (decisions 9 and 10). The
  freeze, what is held out and the pull of ForecastBench's files are not taken as settled by
  it. The account's usage limit stopped the work three times between 2026-12-03 and 12-07; each
  time the owner said to go on ("继续跑吧", "继续", "继续吧").
- **How it was done.** Three builds with no model ran at once as subagents of this session and
  were checked and registered by it (EXP-0100; EXP-0101 and 0102; EXP-0103 and 0104); this
  session built and ran the prospective track (EXP-0088, EXP-0089) and the probe of experience
  (EXP-0105). S3 holds EXP-0100 to 0119 from now.
- **EXP-0100, twelve views of the same facts (288 calls): nothing moves an exact answer.** A
  table of symbols, a list, a note in paragraphs under two templates, and eight perturbed
  notes (the strongest statement first or last, a statement repeated and declared the same
  report, a requester's uninformed guess, a tone assigned by lot): every view's largest error
  is 0.0012 log-odds and 22 of 24 items have one answer in all twelve. By the registered rule
  Experiment 02 keeps only the cues in their undeclared forms.
- **EXP-0103 and EXP-0104, rates in words (192 calls): the account holds, and shows the
  judgement.** With a key the model takes the middle of each word's range. Without one it
  takes round numbers (rarely 0.10, usually 0.80 or 0.75, often 0.70 or 0.60), the ledger
  computes to the answer in every well-formed reply, and the whole distance from a reference
  sits in that table of words. The numbers change from call to call: the probability-only
  answer to an item matches the ledger call's table on 28 of 48. That is the first sampling
  noise S3 has found, and it is in the reading of a word. (By the rules as registered two
  forms fail on well-formedness: 25 replies wrote their table in whole percentages or
  shortened a phrase, which the parser did not take; read leniently, all 96 are well formed.)
- **EXP-0088, a forecast with its ledger on 172 real releases (344 calls, S2's clean quarter,
  outcomes known and after the model's cutoff).** Asking for a ledger in place of the
  rationale costs nothing and changes neither the forecast nor its accuracy (readout less A1's
  on revenue -0.001 [-0.008, +0.006]). But the account does not compute to the answer as it
  did on generated items: F-code is within 5 points of F-self in 53 to 70% of ledgers
  (correlation 0.97), and the ledgers lean further than the answers. Told to compute the
  answer from the ledger, the model does, and forecasts no better. The account does take the
  forecast apart: the stated base rates are below what happened on every question and alone
  are little better than a coin; the evidence lines point the right way in 61 to 68% of lines.
- **A1's probabilities on that quarter are too low and too near one half** (exploratory; it
  sets the maps of EXP-0089): slopes of 1.44 to 1.84 for the outcome's log-odds on the
  forecast's; a recalibration lowers Brier from 0.171 to 0.159 on revenue by leave-one-out; the
  mean of two runs gains 0.0004.
- **EXP-0101, a universe with something to learn (no model):** sources of two types named by
  an invented word, one sharp and never a dud, one weak and mostly duds. The reader with the
  model's measured defaults is 0.015 excess Brier from the reference; one slope removes at most
  9% of that; a reader given 5 past worlds removes 89% and given 20, 97%. A finding for the
  design of Experiment 03: exchanging outcomes between past worlds is not a placebo there (the
  lesson is in the records; 98% is still removed), and dealing the types again is.
- **EXP-0102, headroom there (162 calls): the rule is met.** Left to itself the model is that
  default reader (52 of 54 answers within 0.02 of it; every ledger names a dud prior of 0.5
  and uniform rates for both types) and is 0.66 log-odds from the reference; told the
  universe in a few sentences it is exact (52 of 54).
- **EXP-0105, experience (216 calls): the model learns from it, and from what it shows.**
  With 20 solved past worlds before the item it removes 91% of what its defaults cost it
  (code given the same worlds: 98%); with 5 worlds 38% (code: 89%), unevenly by pool. With
  the types dealt again over the same worlds it learns nothing from 20 and is misled by 5,
  as code is. Both registered contrasts are below zero at both sizes (20 worlds: -0.456
  [-0.571, -0.345] against no experience, -0.422 [-0.535, -0.312] against the dealt-again
  twin). Its ledger names what it learned: a dud prior of 0.7 to 1.0 for the weak type in 47
  of 54 replies, where the universe has 0.81. This is S3's first evidence of learning at
  inference time, with the control that takes the lesson out.
- **EXP-0089, the prospective forecasts, are made and wait to be sealed:** on the 172 October
  and November releases whose A1 S2 sealed, 404 calls: a second sample of A1, the forecast with
  its account, and the complement questions on 60. Maps fixed before any outcome (a
  recalibration, a stretch, the mean of two samples, the ledger's evidence under a base rate
  by code, and A1 made coherent) and seven predictions with their signs. Read at sealing: two
  runs of A1 differ by 0.035 on average; the account is as loose as on the clean quarter
  (within 5 points of its answer in 59 to 74% of ledgers); and yes and its complement do not
  sum to one, off by 0.09 to 0.12 on average and below one by 0.08 on operating margin and net
  income: the model gives too little to whichever side it is asked about. No company of the
  sample has reported again. **Sealed on 2026-12-07** on the owner's word ("好的，继续做吧", answering "可以提交并推送吗？"): the
  manifest of hashes (`research/registry/seals/exp0089_manifest.json`) is committed and pushed
  with this entry, after a fresh EDGAR check that dropped no company. The procedure is
  EXP-0048's, so the joint seal with EXP-0001 and S2's arm that the owner asked for on
  2026-12-06 can list it as it stands.
- **Not done:** the counterfactual test proposed on 2026-12-01. On generated items the model is
  exact, so a changed report moves the answer by the line's ratio by construction; EXP-0088
  and EXP-0104 are the tests of an account that could fail.
- **What it affects.** S3 only, and it reads S2's clean-quarter and prospective files without
  writing any. Registry: EXP-0088, 0089, 0100 to 0104; README rows; the S3 plan (v1.5: header,
  decisions 5, 8, 9, 10, §15). All of S3 to date: 3,012 calls, 21.1 million tokens, $218 at
  list price; the 1,606 calls since 2026-12-03 met the account's 5-hour limit three times.
  Committed and pushed on 2026-12-07: S3's own files and hunks since the sub-study began on
  2026-11-27, and nothing of S1's or S2's.

## 2026-12-06 — Owner decides the programme review: section R as the first factorial test bed; EXP-0001 drafted now with Opus; labelling time given

- **What:** the owner chose option (a) on each of the review's open questions ("都是a"):
  1. **The spine:** keep the plan and add S1's section R as the first test bed for the factorial
     of the four methods (review §5, step 3), ahead of Benchmark v0.
  2. **WP5 (EXP-0001):** draft it now and seal it with S2's and S3's prospective arms under one
     procedure; the roster is the local models plus Claude Opus 5.5 through the subscription
     transport (the commercial part of Phase 0, set aside since 2026-11-14, comes back for WP5).
  3. **Labelling:** about 7 hours in mid-December and 7 more fourteen days later (WP4).
  4. The four orphaned `yes` processes (running since 2026-11-17 at full CPU each) were ended at
     the owner's word.
- **Why:** the review of 2026-12-01 (`research/design/programme_review_2026-12.md`) ranked the
  gaps; these choices address G1 (the prospective seal), G2, G4 and G5 (no common test bed, no
  retrieval, no commercial reference) and G3 (no gold for Benchmark v0).
- **Assets affected:** the review (status: decided); roadmap; WP4 and WP5 plans; EXP-0001 to be
  drafted.

## 2026-12-06 — S1: the heading fix works (EXP-0076: HH1, HH2, HH3 supported); F3 started (EXP-0077)

- **What:** H, F2-8k's recipe trained on chains that write each figure with the year from its
  column heading, follows the year headings: test flip rate 82.5 against F2-8k's 37.6 (+44.9
  [40.1, 49.6]) and P0's 49.3, hold stability 90.0; R 78.1 against 72.5 (+5.6 [3.1, 8.2]); on
  the 291 prior-first test items 72.1 against 56.1. B test 81.6 against 82.4. With HH2 every
  part of EXP-0059's HF2 now holds for H. R1.6 (−21) and R1.9 (−10) fall, not yet explained.
- **Also:** EXP-0077's check with both models failed before any update (the 0.8B's gated-delta
  kernel has no gradient outside training mode); fixed, run again (9.64 GiB, 9.0 seconds a step)
  and pushed (`02cb9b7`). EXP-0077 started 2026-12-06 17:22 with S = H (development R 79.3
  against 76.1).
- **Evidence:** `s1/exp0076/scores.json`; registry EXP-0076 verdict.
- **Assets affected:** experiment registry (EXP-0076 verdict, EXP-0077 status); roadmap.

## 2026-12-06 — S2 wave 3: base blinding v2.1 codes products, segments and rare line items (EXP-0068)

- **What:** the owner chose codes for segment names and agreed to the rest of the table plan
  ("换成代号，然后可以开始做了，没有什么意见"). EXP-0068 applies one code map to prose and tables
  after EXP-0066: products and models (Office 365, 777X, MH-139, A321neo) to Product N, segments to
  Segment A, line items with a word pair that one or two companies' labels use to a generic name
  of their class or to "Other item"; core lines are never renamed. Clue terms left in the views:
  1,901 (from 2,057), in tables 318 (from 448).
- **Known limits:** numeric model names (737, 787) are still read as amounts by EXP-0022's parser;
  keyword class names can misname a minor line.
- **Assets affected:** experiment registry (EXP-0068); the base views for wave 3's phase 1.

## 2026-12-03 — S2 wave 3: small translation models fail; rewrites and translations run on Claude

- **What:** the owner set aside general local models for translation and asked for a small model
  made for translation if it is fast, else Claude for every model step ("如果可以的话，我们就用这种小
  的专门做翻译的模型，不然的话……就一切都走 Cloud"). Three MarianMT models (Helsinki-NLP en-zh,
  zh-de, de-en, Apache-2.0, 0.93 GB) were downloaded to the drive at his word and tested (EXP-0067):
  seconds per excerpt, but 8 to 28% of number placeholders kept and the meaning lost. M2 and M3
  therefore run on Claude.
- **Also since 2026-12-01:** noise engine v2 (EXP-0065: every number except identifiers, ratios and
  sums kept; all 298 relations found hold) and base blinding v2 (EXP-0066: clue terms left in the
  views fall from 4,262 to 2,057; the rest is mostly style and events).
- **Assets affected:** wave-3 design §5.4; experiment registry (EXP-0065 to 0067).
- **Owner, same day:** Sonnet 5.5 for rewrites and translations; tables kept as they are, but
  checked for identifying content of their own ("对表格要保持原样吧，但是要注意表格上有没有什么特殊信
  息啊"); commit ("其他的可以交替", read as 提交).

## 2026-12-01 — S3: the model can account for its probability (EXP-0087); the owner's aim for S3 in his words

- **Owner, 2026-12-01**, by voice note as transcribed: "我们这不是在 S 瑞吗？我们想去看它能不能够很好的预测系，呃，并且给出 P 的解释。"
  S3's aim as he puts it has two halves: the model forecasts well, and it explains its
  probability. The brief (`docs/proposal/s3_v0.1.md`) does not ask for the second; it is taken
  in as a question of S3. To the proposal of a probe of it, about 450 calls and 1.5 million
  tokens: "好的我同意开始做吧".
- **A mis-hearing, for the record.** An earlier dictated question the same day reached this
  session as about "S 二", and a review of S2 was given in answer; then "我们现在跑 exp 四十七" was
  taken as S2's EXP-0047. This session ran nothing of S2 and changed none of its files:
  EXP-0047 had been run by S2's session earlier that day, which a diff of its registry section and
  the folders on the drive showed before any call was made.
- **EXP-0087, the explanation probe** (384 calls to Claude Opus 5.5, 1,537,487 tokens, $21.72 at
  list price, 47 minutes; rules in the registry before the first call; a form check of 32 calls
  first, all of which parsed). The items that EXP-0083 and EXP-0085 asked for a probability
  alone are asked for it with a ledger code can check: the prior, and for each source or group
  of sources the probability of its reports under each outcome. A reply gives F-self (the
  probability written), F-code (what its own ledger computes to) and the reference.
  - All 330 ledgers are well formed, and all compute to their answer (largest gap 0.0018
    log-odds). 319 are sound. The other 11 are wrong answers whose ledger computes to the same
    wrong number, with the slip in a line that can be pointed to. No reply has an account and
    an answer that part.
  - The dependence is in the account: relays on their first source's line with that source's
    own numbers, the readers of a common cause on one line with the mixture. No ledger counts a
    dependent source alone.
  - Asking for the ledger costs about a quarter more tokens and makes lapses rarer: at effort
    low, 5 of 108 replies off by more than 0.02 against 18 of 108 probability-only (paired
    difference -0.038 [-0.081, -0.005] and -0.039 [-0.082, -0.007]); at medium none of 54
    against 3 of 108. Writing the probability before or after the ledger makes no difference.
    At Level 1 the rule is not met: two of 15 partial-copy ledgers are off where no
    probability-only reply was.
  - Where the item leaves a number open (universe unstated, family F4), every one of 54 ledgers
    names the dud prior it assumed, 0.50, and that number gives the answers of other calls that
    were not asked for it (52 of 54 of EXP-0085's, 26 of 27 of today's). In a free explanation
    26 of 27 replies name it too; ten mark it as an assumption, ten say it as something they
    did, six state it as part of the model. The registered pattern for this found 17 of 27; the
    hand reading, against a rubric written first, is the better count and both are reported.
  - Not shown: that the answer is reached by way of the account (agreement is needed for that
    and is not enough), and anything about items whose likelihoods are neither stated nor
    countable, which is every real forecast.
- **Design, v1.4** (`research/design/substudy_s3_probabilistic_forecasting.md`; the Chinese
  reading copy follows it). The owner's aim in the header; step 8 of S3-a; a subsection of §8
  on the probe; §13's table (S3-a now 1,406 calls, 4.6 million tokens, $61; a ledger adds about
  a quarter to a call); two open questions (§18); and **decision 10**, the owner's to take:
  explanation as a question of S3 beside the brief's five; the ledger as how S3 asks for a
  forecast wherever an item can carry one; a line for each thing an item leaves open; and three
  further tests in order of cost (a counterfactual one, a judged one on items whose rates are
  described and not stated, a prospective one in which every sealed forecast carries its
  ledger). Decision 9 (the revision after S3-a) and the freeze are still open.
- **What it affects.** S3 only. `research/experiments/README.md` has the script's row;
  `01_roadmap.md` has decision 17. Nothing is committed. All of S3 to date: 1,406 calls,
  4,582,583 tokens, $60.80 at list price, no usage limit met.

## 2026-12-01 — S2 wave 3, phase 0 begun: noise engine (EXP-0064), local round trip (EXP-0063)

- **Owner's decisions:** order as in the wave-3 table ("好的，我同意，就按表上来吧"); a local model
  as one translator for M3, tried first on a small sample; M1's perturbations random, not a
  symmetric grid; every number noised by its type, precision changed where needed; then (after
  the results below) whole numbers below 100 noised too, arithmetic relations kept (ratios from
  noised numerator and denominator, sums in prose), a stronger base blinding added to phase 0,
  and a commit ("也可以提交了，然后……下面就可以开始做了").
- **EXP-0064 (noise engine):** 60 releases, 34,539 numbers; no sign flip in the output; largest
  change beyond printed precision 0.15% of a level, 0.05 points of a percentage; per-share
  amounts print with up to four decimals so that 5 bp shows (0.70 to 0.6997).
- **EXP-0063 (local round trip, Qwen3.5-9B, three excerpts):** placeholders 97 to 100% intact,
  about 5 minutes per 6,000 characters; most of EXP-0030's clue phrases gone (12 of 35, 4 of 23,
  2 of 26 left), yet all three companies named with the exact quarter, because the code-blinded
  base still held "United", aircraft models, "fiscal year 2021" and a chief executive's first name.
  The translator added no name but made errors (a mill's town turned into another town; one
  sentence's comparison garbled).
- **Assets affected:** wave-3 design (§5.1 to 5.3); experiment registry (EXP-0063, 0064; 0065 and
  0066 to come).

## 2026-12-01 — Owner: four blinding designs of his own; wave-3 design drafted

- **What:** the owner proposed a default numeric noise of a few basis points in every arm, with
  numbers whose smallest changes matter handled apart; a scenario line-up with the true quarter
  hidden among perturbed versions, checked for calls that improve as a scenario nears the truth
  (versions with text and numbers per scenario and with one shared text; scenarios in one prompt
  and one per call; full release; names first); de-styling; and round-trip translation through two
  other languages. He asked that the earlier proposals be tested too. All twelve designs, their
  shared measures (recognition, leak, signal) and an order are in
  `research/design/s2_blinding_wave3.md` (draft); an Accenture example from EXP-0030 shows that
  the clues that survive are style and structure, not the forecast's arithmetic.
- **Assets affected:** S2 design (blinding stays open; wave 3 drafted, nothing pre-registered).

## 2026-12-01 — Owner: keep blinding open and redesign it; finish the old-episode calls

- **What:** after EXP-0047 and the S2 review draft (`research/design/s2_review_2026-12.md`), the
  owner kept blinding open and asked for new ways to blind ("我不想关闭盲画路线，我们再想一想还有没
  有其他方法可以……使用盲画。我们重新设计一下"), and for the 59 old-episode calls to be collected day
  by day ("旧样本那个之后，我们慢慢每天采集一下，然后把它采集完").
- **How it is applied:** the review's recommendation to close blinding is withdrawn; new blinding
  designs are drawn up for the owner before any pre-registration. The daily collection is
  unchanged (the old stage follows the next stage).
- **Assets affected:** S2 review draft; S2 plan (strategies A and B stay open).

## 2026-12-01 — EXP-0047: the earnings call helps the revenue call; earnings labels do not survive correction

- **What:** EXP-0047 run on 171 clean episodes with a full call (516 Opus calls, every canary
  present). Adding the call to EXP-0036's A1 prompt raises the revenue-acceleration readout by
  +0.037 [+0.025, +0.050] (accuracy 0.75 to 0.78, Brier 0.171 to 0.152; code baseline 0.58). The
  call makes the PM more decided without shifting its mean. Gross margin +0.004, operating margin
  +0.012, net income +0.014: none passes Benjamini-Hochberg at q = 0.10. Reader and
  Loughran-McDonald features are exploratory; gloomier calls than releases precede fewer net-income
  increases, the direction of `druz-2020`, on thirds of about 53 episodes.
- **Limits:** one clean quarter; A1C is also the longer prompt (no placebo document); revenue
  probabilities lean low in both arms (mean 0.41, base rate 0.50).
- **Why it matters:** the first input after the release that adds measurably to the revenue call;
  EXP-0036's code facts did not (+0.006). It feeds EXP-0048's A1C and the review of S2's question
  and design that the owner asked for after the pilot ("试点之后可以重新审视我们的课题和设计").
- **Assets affected:** experiment registry (EXP-0047 results); S2 analyst skill, Part D (the call
  earns a place on clean and prospective episodes).

## 2026-12-01 — S1: the student reads the period from column position (EXP-0074); heading fix and F3 drafted (EXP-0075 to 0077); programme review drafted

- **What:**
  1. EXP-0074, D1 (counts only): of EXP-0059's 818 test flip twins, 9 state the change in words
     and 39 keep a second table's years unswapped; without either, F2-8k still gives the base's
     answer on 56.2% of the twins whose base it answered right (P0 29.0%). D2 (development): the
     4B answers 81.5% of the 233 flip twins right and F2-8k 39.1%; where F2-8k kept the base's
     answer the 4B is right 77.1% of the time. Claude read 30 of those answers: 21 take the second
     column as the prior period without naming a year; none relies on words.
  2. The training chains name each figure's year on margin items (about 90% pass EXP-0075's
     check 5) and almost never on co-movement (6%) and faster-or-slower items (4%); F2-8k follows
     flip twins on the first (R1.1 56.5%, R1.8 66.4%) and not on the second (R1.2 4.0%).
  3. EXP-0075, factory v2.2: the teacher writes each figure as "YEAR: value" from its column
     heading; check 5 keeps a chain only if every quoted needed figure carries its own column's
     year. Three pilots on 240 training items: with the note placed before BRIEF (pilot 3) the
     teacher is right on 59.2% of samples (EXP-0059's chains 60.9% on the same items) and 140 of
     200 items keep a chain (150); the first two placements cost the final answer format.
  4. Drafts for the owner, not approved: EXP-0076 (the heading fix, H2 with H1, against F2-8k on
     test twins, R and the 291 prior-first test items; about 35 to 38 hours) and EXP-0077 (F3, two
     rounds of on-policy distillation from the 4B, and a majority of 8 samples at test; about 20
     hours after EXP-0076; its loop is new code with a check before it is final).
  5. `research/design/programme_review_2026-12.md`: a review of the whole programme for the owner
     (asked for the same day), with the gaps ranked and the steps that close them; nothing in it
     is decided.
  6. Owner, 2026-12-03 ("Approve and push"): EXP-0076 and EXP-0077 approved as written; this work
     committed and pushed. The review's own decisions (the spine, EXP-0001, labelling time) are
     still open.
- **Why:** owner, 2026-12-01 (second choice A): diagnostics first, then both pre-registrations;
  and the owner's request for a review of the programme.
- **Evidence:** `s1/exp0074/d1.json`, `d2.json`; `s1/exp0075/chains/pilot/`; design draft §7.
- **Assets affected:** experiment registry (EXP-0074, 0075 entries; EXP-0076, 0077 drafts); the
  heading-fix design draft §7; README rows; the programme review draft.

## 2026-12-01 — S1: F3 keeps its place (EXP-0073); a fix for reading period headings drafted

- **What:**
  1. EXP-0073 ran (pre-registered and pushed in `a46c6a4`): on the development items F2-8k's pass@8
     on the open templates is 96.6 against 70.0 greedy, a room of 26.6 points [20.6, 32.6]; by
     EXP-0051's rule F3 stays. A majority of 8 samples lifts the development R score from 76.1 to
     84.2 (not registered; development only).
  2. `research/design/s1_heading_reading_fix.md` drafted, not run: in the training pool the
     current year comes first in 98% of heading lines that carry both years, so column position
     predicts the period; two diagnostics (D1 counts only, D2 development) and four fix options,
     with 291 prior-year-first test base items (35 companies) as a natural check.
  3. Owner (2026-12-01, second choice A): both, in order. Diagnostics D1 and D2 first; then two
     pre-registrations for approval together, the heading fix (H2 with H1) and F3 with a test arm
     that takes the majority of 8 samples; the fix runs first, and F3 starts from whichever
     student scores higher on development.
- **Why:** EXP-0051's consequences require F2's room check before F3; the owner chose this order
  (choice A, 2026-12-01).
- **Evidence:** `s1/exp0073/scores.json`; counts in the design draft (§2).
- **Assets affected:** experiment registry (EXP-0073 verdict); the design draft; roadmap (S1 row).

## 2026-11-30 — S1: main experiment run (EXP-0059): HF1 and HF3 supported, HF2 not

- **What:**
  1. EXP-0059 ran as registered, 2026-11-27 23:13 to 2026-11-30 20:45 (69.5 hours), every step
     complete. On R v1's test items the student trained on 8,000 of the 4B's verified chains
     (F2-8k) scores 72.5 against 51.8 for the released 0.8B, 63.4 for the released 2B and 82.6
     for the 4B.
  2. HF1 supported (chains against answers only, in-family +42.3 [39.6, 45.0]); HF3 supported
     (F2-8k against the 2B, +9.1 [6.5, 11.6]). HF2 not supported: the held-out gain is real
     (+15.0 [8.4, 21.7]), but the flip rate on twins whose year headings are swapped falls
     from 49.3 to 37.6, past the 5-point limit.
  3. EXP-0072, a count-only reading written after the scores, shows that F2-8k keeps its answer
     when only the headings change (R1.2, R1.4, R1.5 most), and that HF1's gap holds on the items
     where F1's box is valid.
  4. A leakage slip in EXP-0072's first run (free answers to R1.9 test items printed, no item
     text) is recorded in EXP-0059's sign-off.
  5. Owner, 2026-12-01 ("下一步做 A ... 这一步可以递交并且推送"): F3's room is checked on F2-8k
     first (EXP-0073, EXP-0051's rule 2, pre-registered and pushed before it runs), and a fix
     for reading the period headings is drafted, not run; this result is committed and pushed.
- **Why it matters:** the claim of a "framework, not a template" fails on one specific reading
  habit the factory's excerpts never challenge (the current period always first). Whether F3,
  the heading fix or both follow is decided after EXP-0073 and the draft; the MLX machine is
  S1's until 2026-12-15.
- **Evidence:** `s1/exp0059/scores.json`; `s1/exp0072/readout.json`; `s1/exp0059/queue_stdout.log`.
- **Assets affected:** experiment registry (EXP-0059 verdict, EXP-0072, EXP-0073);
  `exp0072_s1f_main_readout.py`, `exp0073_s1f_room_f2.py`; experiments README; roadmap (S1 row).

## 2026-11-29 — S3: Opus 5.5 only (owner); first model calls: Level 1 is at the ceiling (EXP-0083); Level 2 built and probed (EXP-0084, EXP-0085)

- **Owner's decision (2026-11-29, verbatim):** "使用opus模型". It settles decision 3 of the S3
  draft: Claude Opus 5.5 only, no second Claude rung; the Sonnet arms the draft had are dropped.
  Read together with the transport decision of the same day ("不使用api key 使用claude进行") as
  leave to start S3-a's engineering measurements on Opus 5.5 before the freeze; that reading
  was told to the owner when the first run started. The freeze, the held-out sets, the pacing
  of the allowance, the prospective seal and the second model family are still his to decide.
  No confirmatory experiment is registered or run.
- **Rule texts amended on those two instructions:** AGENTS.md rule 7 and methodology §2 each
  gained a sentence for S3 (Opus 5.5 only, headless, no key, the roster definition and
  `roster-claude-opus-5-5-low.md`). The new definition is the roster's with `effort: low`.
- **EXP-0083, transport check and headroom probe (370 calls):** every call came back with its
  canary and no tool; the model served was `claude-opus-5-5`. A call carries more harness
  context than EXP-0027 recorded (an environment block as well as the date, the knowledge
  cutoff and the account's e-mail address). A short item costs about 2,000 tokens, of which
  about 430 are output and nearly all of those hidden reasoning, and takes 9 to 10 seconds; no
  token is read from cache. On 60 fresh Level 1 items in the plain form, two samples each:
  **239 of 240 probability replies are the exact posterior to four decimals**, the two samples
  of an item are identical, the weights on prior and evidence are 1.000 and on redundant mass
  and uninformative votes 0.000, and every family is at the ceiling by the rule fixed before
  the run. In the odds format 118 of 120 replies are right and two are off by exactly a factor
  of 2 and of 3; the elicitation rule is met by its first clause, which any difference at all
  would have met once repeats turned out identical, so the result rests on those two replies
  (chance gives it with probability 0.11).
- **What it means for the plan (design §17, first case):** for this model a Level 1 item in the
  plain form is a calculation done right, relays, a common cause and 16 statements included.
  There is no noise to average and nothing for an intervention to repair there. Experiment 01
  as drafted has lost its subject in that cell.
- **EXP-0084, Level 2 worlds, no model:** the rates are not stated; a record of 10, 40 or 160
  past cases and the new reports. The reference is the posterior predictive under the universe
  the worlds are drawn from, checked against a numerical integration on every item (3e-9) and
  against a weighted sample of the universe. 108 development items, all nine registered checks
  pass. During development the share of duds was raised from 0.62 to 0.78 and a largest size
  added, because the forecaster that ignores duds was too close to the reference to be told
  from it; even so it separates on about a fifth of the items built for it.
- **EXP-0085, second probe (652 calls), its first step: effort is set by the CLI flag, not by
  the definition.** On ten large Level 1 items a call billed 457 output tokens with `--effort
  low` and 2,928 with `--effort max`, and 593 and 615 under the low and the high definition
  with no flag. Claude Code's documentation gives the effort field of a definition as applying
  when a subagent is active and is silent on a session started with `--agent`; it gives
  `medium` as the default for Opus 5.5. So both arms of EXP-0083 ran at the default, and so do
  the headless calls of S2, whose definitions say `high`: **for S2's sessions to note**, since
  methodology §2's "effort pinned at `high`" describes those definitions and not what ran.
  AGENTS.md rule 7 and methodology §2 now say that S3 names effort on the command line. The
  probe's arm at effort low was amended to pass the flag before any of its calls was made.
  With `--effort medium` and `--effort high` the same items billed 596 and 690: the default is
  medium.
- **EXP-0085, the rest (run to 2026-11-30 00:26; 652 of 652 answered): the ceiling holds in
  every Level 1 form and at Level 2.** Level 1 with the dependence left to an attribution, and
  with partial copies: exact at `--effort low` and at the default (175 of 180 replies are the
  posterior to four decimals; none is nearer the double counter). Level 2 with the record as
  tallies and the universe stated, at the default effort: every item's answer is nearest the
  reference, 105 of 108 replies within 0.02 log-odds of it, weights 1.000 on base rate and
  evidence. The model applies the rule of succession and weighs "dud or not" by the ratio of
  Beta functions, with up to 160 cases and 16 sources.
- **What moves the answer off is of two kinds, and neither is a distortion.** (1) Lapses:
  replies more than 0.02 log-odds from the reference are 3 of 108 at the default effort with
  tallies, 18 of 108 at `--effort low` and 16 of 108 when the record is a table to be counted.
  By code they are a step left out (the share of events not updated from the record), a raw
  share in place of a smoothed one, a whole factor lost, or a small drift on the items with
  most sources. (2) Defaults for what the item does not say: with the universe unstated the
  model takes a uniform prior for a rate, which is this universe's, and even odds that a
  source is a dud, where the universe has 0.78; its answers there are the reference recomputed
  at one half (mean distance 0.003 log-odds, against 0.197 from the reference). That second
  gap is what no newcomer can know, and the one thing found so far that experience could
  teach.
- **What it costs:** 1,022 calls in all on 2026-11-29 and 30, 3.05 million tokens, $39 at list
  price, no usage limit met. A Level 2 item costs 2,900 to 6,700 tokens and 16 to 35 seconds.
  The second probe was about 650 calls where the owner had been told of about 370; the report
  to him says so.
- **EXP-0086, no model:** the evidence form of arm F for Level 2 (the model writes the
  tallies, code computes) with its parser and solver; self-test passes on EXP-0084's items.
- **The S3 draft is v1.3** (2026-11-30, not frozen): S3-a's results are in it, with a proposed
  revision for the owner. Level 1 becomes the sentinel set; Experiment 01 is redrawn around
  lapses and what removes them (more effort, a checklist, the form with code, a second
  sample); Experiment 02 waits on a small probe of whether any rendering moves an exact
  answer; Experiment 03's benchmark becomes a universe that the default reader gets wrong and
  a single slope cannot repair. A prototype of such a universe (two classes of source; not for
  the record) puts the default reader 0.013 to 0.017 Brier from the reference at 10 past
  cases, none of it removed by one slope and 97% by a weight per class.
- **Literature:** streams 15a to 15c (84 rows) are merged into `matrix.csv`, and `gaps.md` has
  their section.

## 2026-11-29 — S3: no API key, Claude through the subscription (owner); S3-a's steps without a model (EXP-0080 to 0082)

- **Owner's decision (2026-11-29, verbatim):** "不使用api key 使用claude进行". It settles decision 2
  of the S3 draft, against the draft's recommendation of an API key: S3 runs on Claude through
  the subscription, on S2's isolated headless transport (EXP-0027), one fresh process per item,
  no tool. The draft is now v1.1 and is not frozen: its scope, what is held out, the models,
  the rule-7 sentence with two effort-low definitions, the prospective seal and the second
  model family are still the owner's to decide (roadmap decisions 12 to 15).
- **What follows from it** (S3 draft §12, §13): results are "Claude Code subagent, no tools"
  results (methodology §10); the allowance, shared with S1's and S2's sessions, is S3's scarce
  resource; no batch, no caching control, one vendor; the tool arm is the two-step protocol. The
  pilot is the core version of Experiment 03: about 16,500 calls and about 77 million tokens at
  planning figures, nearly seven times S2's largest run. The sentinel is cut to five samples and
  eight runs, the prospective seal to two further samples. Proposed pacing: at most 1,500 calls
  a day until S3-a has measured what a call costs against the allowance, and never during an S2
  dated run or WP5's seal. What the allowance charges for (the harness's own prompt is in every
  call) is the first thing S3-a measures.
- **EXP-0080, run the same day, no model and no network:** environment v0, the first step of
  S3-a. Level 1 worlds of the four development families as structured records with the exact
  posterior, the terms of the response-function regression and four rule forecasters; 240
  development items, 60 per family, posterior bins balanced over each family. Its pass
  conditions were entered in the registry before the build of record, and all seven hold (the
  closed form against Monte Carlo; outcomes follow posteriors under acceptance by bin; a rebuild
  is byte-identical; the independent-evidence forecaster is more than 0.10 from the posterior on
  64% of pure-relay items and 26% of common-cause items). It replaces the ad hoc prototype of
  2026-11-27. One design change came out of it: bins are balanced over a family, not inside a
  cell, since a cell of low prior and few statements cannot reach a high posterior.
- **EXP-0081 and EXP-0082, the same day, no model:** the renderer (rendering R1 in three forms
  of dependence, four development cover stories and two held-out ones fixed now and refused
  outside a confirmatory run; 1,800 renderings of the pilot items parse back to their stated
  facts and the same posterior) and the scoring code (self-test passes; the sizing simulation
  as a script). The scripted sizing replaces the ad hoc one of 2026-11-27 and changes its
  numbers: on 24,000 worlds of EXP-0080 the simulated forecaster's excess Brier loss is 0.017,
  not 0.035, and scoring against the posterior saves a factor of 5 to 90 over scoring against
  outcomes, not 3 to 15. With two samples per item, 240 to 300 items detect a large repair (68
  items needed) or a repair near the ceiling (192) and not a small one (555) or a change in
  noise alone (827); those are read from the evidence weights and from the within-item
  variance. Experiment 01 has 450 item-forms, not 480: the 15 partial copies have the formal
  form only. One limit of the renderer is recorded in the registry: for the common-cause family
  the three forms differ only in a summary sentence.
- **Why steps ran before the freeze:** they call no model and pull nothing, as S2's EXP-0020
  did on the day S2 was drafted. No model is called for S3 before the plan is frozen.
- **Assets affected:** the S3 design file and its Chinese reading copy (v1.1); roadmap (S3 row,
  decisions 13 and 14); experiment registry (EXP-0080; the block note);
  the three scripts `research/experiments/exp0080_s3a_env_v0.py`, `exp0081_s3a_render_v0.py`
  and `exp0082_s3a_score_v0.py` and their README rows; outputs on the drive under `s3/exp0080/`,
  `s3/exp0081/` and `s3/exp0082/`. AGENTS.md and the methodology are unchanged: the S3 sentence for rule 7 is
  proposed in the draft's §14 and waits for the freeze.

## 2026-11-29 — S2: clean-stage collection nearly done; hand-checked years (EXP-0062)

- **What:** scheduled runs of 2026-11-27 to 29 sent 75 requests (63 full, 12 empty), all
  unattended. Three more right transcripts failed a test: Instacart (filer Maplebear; alias added),
  Visteon ("the second quarter of 26") and Hamilton Insurance (quarter and year named only at
  character 1,409). EXP-0062 lists such year checks by hand with the sentence quoted.
- **Result:** 171 of 197 clean episodes have a full call (Alpha Vantage 155, IR files 16), 1 a
  CFO commentary only. 258 requests left: 15 clean (IR companies, source change only), 184 next,
  59 old. EXP-0047 runs after the 2026-11-30 batch.
- **Assets affected:** experiment registry (EXP-0060 aliases, EXP-0062); call documents.

## 2026-11-27 — Sub-study S3 drafted: the LLM as a probabilistic information processor

- **What:** a third sub-study, drafted in
  `research/design/substudy_s3_probabilistic_forecasting.md` and not approved. The owner's brief
  of 2026-11-27 is kept verbatim in `docs/proposal/s3_v0.1.md`. S3 asks how far a commercial
  model's probability is from the best one achievable on the same information, what kind of
  mistake the gap is, and which inference-time methods close it at equal cost on tasks they were
  not built on. Its instrument is a generated world with a known posterior: four development
  families (independent sources, copies, common cause, uninformative sources), three held out
  (a Gaussian threshold, a regime chain, a reversal of a development regularity), three levels
  (known, learnable, partially observable), renderings that carry the same information by
  construction, and a prospective track. The pilot is S3-a (feasibility and headroom) and three
  experiments: Bayesian updating with the dependence stated formally, in words or by provenance
  only; representation invariance; and instructions, examples and experience, with every learned
  artefact built in ten development pools.
- **Why:** the owner's request. S2 cannot say what a perfect reader would score, has 30 to 197
  clean episodes per experiment, and cannot yet run a learning loop without look-ahead.
- **Literature:** three new streams, `research/literature/streams/15a_probabilistic_reasoning`,
  `15b_forecasting_evaluation` and `15c_inference_time_learning`, each with its CSV: 84 rows
  checked against their sources on 2026-11-27 and 21 notes in `papers/`. Not merged into
  `matrix.csv` or `gaps.md`. The pass changed the draft in six places. (1) For a thinking model,
  Bayes on a few independent signals given in numbers is at the ceiling in published work, so
  that cell is the control, and the subject is dependence described in language, which no
  benchmark with an exact posterior covers. (2) Order, repetition and a requester's note are the
  perturbations with large published effects; cover story gave nulls. (3) Published gains of
  experience memories mostly fail their controls (one pool in ten; beaten by filler of the same
  length; matched by a 15-token instruction), and a lesson written after a chance failure
  carried the chance forward in 11.6% of next decisions in a registered study, though not for
  Claude Opus 5.5 or Sonnet 5.5; so Experiment 03 resamples the pool and adds filler, an empty
  scaffold, one-line instructions, yoked outcomes and a planted directive. (4) H7 is answered in
  direction (a one-parameter recalibration is worth about 0.005 Brier and cannot add
  discrimination) and is measured, not tested. (5) ForecastBench's fortnightly question sets (CC
  BY-SA 4.0) are proposed as the second prospective source, answered from a packet built by code.
  (6) The drift monitor follows the detection literature: 30 items, ten samples, before and
  after every batch.
- **Spot check:** a fresh reviewer re-opened eight sources (BNqMark, the experience-memory
  re-evaluation, the lessons-and-luck study, ForecastBench with its live site and repository,
  the AIA report, the BIN paper, and two triaged papers) for 24 figures the draft uses. 23 were
  supported. One denominator was wrong and is corrected: BNqMark's raw accuracies are on the
  queries that fit each model's context, not on all 434. Four qualifications were taken into
  the draft and into the syntheses of 15a and 15b: the order effect of 1.00 against 0.20 is one
  scenario of three, with per-item questions about likelihoods; the grouping instruction worked
  for GPT-5.5 and not for two small models; only a supervisor that fetches nothing loses to the
  mean of the forecasts it reads; and other entrants' ForecastBench forecasts were in the
  repository for one round only, so a paired comparison with them is not yet assured.
- **Evidence of our own (provisional, ad hoc runs of 2026-11-27 kept on the drive under
  `s3/draft_2026-11-27/`, to be re-run by script in S3-a):** scoring against the known posterior
  needs 3 to 15 times fewer items than scoring against outcomes (planning value 240 to 300 items
  per experiment); the copies family separates a double counter from Bayes on 41% of items, and
  the common-cause family only when drawn in its saturating regime (excess Brier 0.0015 as first
  drawn, 0.016 there). API facts (no sampling parameters on current Claude models; reasoning
  cannot be switched off on Opus 5.5; prices) are from the reference bundled with Claude Code,
  cached 2026-11-03.
- **Proposed, not applied:** an S3 clause in AGENTS.md rule 7 (commercial part reopened for S3;
  effort variants of the roster definitions, or bare API calls if the owner provides a key);
  "or generated at random by code from a known process" in the methodology's definition of
  clean; three lines for methodology §10.
- **Assets affected:** roadmap (status table; open decisions 12 to 15); experiment registry
  (EXP-0080 to EXP-0089 held for S3); new files: the brief, the design file, the three streams,
  their CSVs and 21 notes. A Chinese reading copy of the design sits beside it and stays out of
  git (`.git/info/exclude`), as S2's does. Nothing of S1's or S2's is touched. No hypothesis is
  pre-registered, no model has been called for S3, nothing has been pulled and no agent
  definition has been created.

## 2026-11-27 — S1: R1.7 kept in-family; full GSM8K training split for general data; main experiment drafted

- **What:**
  1. EXP-0057 ran. By its rule R v1's wording was not kept (the better of 4B and 4I scored 14 on
     R1.7 against a bar of 50). The owner decided on 2026-11-27 ("A", all three choices as
     recommended) to keep R v1 as built: R1.7 is tested and counted in-family, a recorded
     deviation from EXP-0057's rule. EXP-0059 also reports HF1 without R1.7, descriptively. R v1's
     test side was then built (EXP-0053; 16,193 base items, only R1.8 smaller than v0; counts only).
  2. GSM8K's full training split (7,473 problems, Hugging Face `openai/gsm8k`, MIT licence, 2.31
     MB) was downloaded with the owner's approval to the drive's `external/gsm8k/`, never into
     git. This replaces the "no download" of decision 3 of 2026-11-26. Correction: the earlier
     report that the full split was on disk was wrong; learning_ai's cache holds 300 of its
     problems.
  3. Factory v2 (EXP-0070) and v2.1 (EXP-0071) were built and piloted, and the full pool built
     (24,997 items of 30,000 wanted).
  4. The main experiment (EXP-0059) was drafted, pre-registration and script; it is not yet
     approved.
  5. EXP-0052's fetch finished, and EXP-0054's sheets were resumed (39,487).
  6. Literature streams 13a to 14c were merged into the matrix and the gaps.
  7. EXP-0070 to EXP-0079 are held for S1 (D5).
- **Why:** in EXP-0057 the 4B's R1.7 failures are a wrong derivation and the token cap, not the
  escape clause; with the method given it scores 82, so no rewording is likely to move it. R1.7
  measures whether a model sees what to compute, which the factory's derived items teach. On
  GSM8K, the 0.8B answered 143 of the 300 problems on disk right, and 1,000 kept answers need
  about 2,100 problems.
- **Evidence:** `s1/exp0057/scores.json`; `s1/exp0071/math/pilot/`; `external/gsm8k/manifest.json`.
- **Assets affected:** experiment registry (EXP-0052, EXP-0053, EXP-0054, EXP-0057, EXP-0059,
  EXP-0070, EXP-0071, the block note); `exp0059_s1f_main.py`; literature matrix and gaps; roadmap.

## 2026-11-26 — S2: daily collection running unattended; two-digit years fixed (EXP-0061)

- **What:** the scheduled run sent 25 requests on 2026-11-25 (25 full) and 25 on 2026-11-26 (23
  full, 2 empty) with no permission prompt, using EXP-0060's check from 2026-11-25. Its report
  named three right transcripts as not usable: Packaging Corp of America and Lamb Weston print a
  two-digit year in the opening ("Second Quarter 26", "Fiscal 26"), and V2X's name has a digit.
  EXP-0061 reads two-digit years; V2X joins EXP-0060's alias list after its opening was read.
- **Result:** of 97 clean requests made, 88 usable, 9 empty; 127 of 197 clean episodes now have a
  full call (Alpha Vantage 92, IR files 35). 333 requests left (clean 90, next 184, old 59): the
  clean stage ends about 2026-11-30, when EXP-0047 runs.
- **Assets affected:** experiment registry (EXP-0060, EXP-0061); call documents (EXP-0045 output).

## 2026-11-26 — S1 factory: shorter sequences, smaller sizes, plain 4B teacher (owner-approved)

- **What:** the owner approved three changes to the re-plan on 2026-11-26 ("全安推荐", meaning
  "all as recommended"):
  1. Training sequences at most 640 tokens (excerpts about 300 tokens, short teacher chains); F2
     at 2,000 and 8,000 factory examples, one epoch each, in place of 5,000 and 20,000.
  2. Teacher: the plain 4B, batched, arithmetic checked afterwards, in place of 4I; arm T is the
     4B.
  3. The 20% general data: half GSM8K training problems with the released 0.8B's own correct
     answers, half B training items with the 4B's standard answers; no download.
  R1.4 and R1.5 stay held out. Recorded as a dated decision in the re-plan's §4.5.
- **Why:** EXP-0058 measured full fine-tuning at about 405 sequences an hour at 640 tokens and
  262 at 768, and 896 tokens passed the 12 GiB budget; factory items as built ran about 1,300
  tokens. EXP-0056's pilot showed the plain 4B, batched, keeps 52% of samples at about 1,070
  samples an hour, against an untested batched calculator loop for 4I. EXP-0050 scored the 4B
  and 4I level on R (82.0 and 82.2).
- **Evidence:** `s1/exp0058/speed.json`; `s1/exp0056/speed/` and `pilot/verify_report.json`.
- **Assets affected:** re-plan §4.1, §4.2 and §4.5 (superseded where they differ); the main
  pre-registration (EXP-0059) sets exact counts and rules.

## 2026-11-26 — S1 re-plan diagnostics run (EXP-0051); factory steps built; fine-tuning rate corrected

- **What:** EXP-0051 ran (verdict in the registry). By its registered rules: weight averaging
  does not repair C's and K2's lock (best R 25.9 against B0's 55.9), so "+avg" is reported on
  development only and 20% general and B items are mixed into F1 to F3; B0's pass@8 exceeds its
  greedy score by 20 points on the open templates, so F3 stays. Section R v1's builder
  (EXP-0053; escape clause reworded on every template, R1.8 limited to margins within ±100%)
  built train and development items; its probe (EXP-0057) is written, not run. Data factory
  steps 1 to 3 (EXP-0054 to 0056) are written and checked on the releases fetched so far.
- **Correction:** the re-plan's fine-tuning rate (1,260 examples an hour) is wrong; EXP-0017's
  logs give about 680 sequences an hour at 512 tokens, and full fine-tuning at 1,024 tokens
  needs 14.45 GiB, over the 12 GiB budget. The SFT sizes and sequence lengths are reset in the
  main pre-registration (noted in the re-plan, §4.5).
- **Evidence:** `s1/exp0051/scores.json`; EXP-0017's `train_log.json` files; `feasibility.md`.
- **Assets affected:** registry (EXP-0051 verdict; EXP-0053 to 0057); re-plan §4.5; experiments
  README.

## 2026-11-26 — S1 re-plan: distilling financial analysis into the 0.8B (owner-approved)

- **What:** the owner asked (2026-11-25) whether a larger model's way of reading a release and
  reasoning about it can be distilled into a small model that is strong in this one domain
  (verbatim in the re-plan doc), and approved the re-plan on 2026-11-26: "全案推荐来". The four
  decisions, each as recommended:
  1. The rest of S1's window (to 2026-12-15) goes to `research/design/s1_finance_distillation_replan.md`.
     The 4B with the calculator writes step-verified analysis chains over training-company
     releases; students start from the released 0.8B (arms P0, P2B, F1 answers only, F2 chains
     at two sizes, F3 on-policy, +avg). "A framework, not a template" is tested by held-out R
     families, held-out combinations, twins, within-release coherence and a whole-release
     condition table, graded by rule. R-c and R-d as drafted are superseded, C and K2 retired,
     S1-d (layer pruning) and S1-e (expert pruning) deferred beyond the window.
  2. EDGAR pull of training-company earnings releases, 2019 to the cutoff, approved (EXP-0052).
  3. Local open-weight teachers only: Qwen3.5-4B, with the 9B as a pilot.
  4. Two diagnostics before any training (EXP-0051, pre-registered).
- **Evidence:** EXP-0050 (C and K2 learned one answer shape, not a skill) and literature streams
  14a to 14c (61 papers screened, 15 read closely): variety of tasks rather than volume cures
  format specialisation, a close teacher beats a strong one below 3B, on-policy data limits
  forgetting, step-verified chains distil a procedure (DianJin-R1), and below 3.8B nothing is
  known for finance.
- **Assets affected:** re-plan doc (approved); S1 roadmap row; reasoning exam design §6;
  registry (EXP-0051 pre-registration, EXP-0052); experiments README; literature streams 14a to
  14c and their deep notes (not yet merged into `matrix.csv` and `gaps.md`).

## 2026-11-25 — S1 reasoning exam: R-b run (EXP-0050)

- **What:** the five arms on 450 development R base items and 837 twins, with and without hints.
  Plain R score: 4B 82.0, 4I 82.2, untrained 0.8B 55.9, C 0.9, K2 0.7.
- **Finding:** the distilled 0.8B checkpoints box a number on 291 and 300 of the 300 label
  items, in the layout they were trained on, so the R-d gate (4I − K2 = 81.5) passes on format,
  not reasoning. Against the untrained 0.8B the 4B is 26 points ahead on R and 34 on B. No wrong
  gold; R1.7 is at every arm's floor because its escape clause reads as "not stated". Hints help
  the 4B on R1.7 only and do not help the 0.8B. R-c's size rule gives about 9,400 base items.
- **Why it matters:** R-c cannot use C and K2 as trained (floor on every template), and an R-d
  run would need a control for learning the answer format.
- **Assets affected:** registry (EXP-0050 verdict); S1 roadmap row; reasoning exam design §6;
  experiments README. Owner decisions pending: R-c's arms, size and template fixes; R-d.

## 2026-11-24 — S1 reasoning exam: R-b pre-registered (EXP-0050)

- **What:** the headroom step of section R, written as a pre-registration with its script
  (`exp0050_s1r_headroom.py`) and its development draw: 450 base items (50 per template, labels
  balanced as far as the pool allows, 202 companies) and their 837 twins, in three conditions
  (plain, with a one-line hint, twins). Five arms: the 4B with and without the calculator, the
  untrained 0.8B, C and K2. Not yet run.
- **Why:** the owner asked for it after R-a ("A"). R-b decides whether R-d (distillation on R)
  is worth proposing, flags templates whose gold may be wrong, and sizes R-c's test.
- **Decision rules fixed before any model runs:** R-d is put to the owner only if 4I − K2 is at
  least 5 points on the plain R score with its 95% interval above 0 (on B development items the
  same gap is 1.5); a template is checked by hand if the 4B scores below 60 on it or every arm
  misses more than 20% of it; R-c's size comes from the disagreement rate, with the owner
  deciding if it passes 3,000 base items.
- **One change to the prompts:** "final number" becomes "final answer" in each arm's B
  instruction, since most R items want a label.
- **Assets affected:** registry (EXP-0050); S1 roadmap row; reasoning exam design §6; experiments
  README.

## 2026-11-24 — S2: EXP-0048's A1 forecasts made and sealed (interim)

- **What:** 180 A1 forecasts on the October and November 2026 releases (every canary present,
  every probability readable). At the owner's word ("好的") an interim seal before the final one:
  EDGAR was checked for later earnings 8-Ks, 8 companies with a second filing on the same
  September quarter were dropped by the registered rule, and the SHA-256 manifest of the 172
  remaining forecasts is committed in `research/registry/seals/exp0048_manifest.json` (hashes
  only; the forecasts stay on the drive). The push is the time stamp: the December-quarter
  outcomes do not exist yet.
- **Next:** A1C once the October and November calls are collected (about 2026-12-08), then the
  final seal before 2027-01-10.
- **Assets affected:** experiment registry (EXP-0048); `research/registry/seals/`.

## 2026-11-24 — S1 reasoning exam: section R items built (EXP-0019, step R-a)

- **What:** nine multi-fact templates (R1.1 to R1.9) and their twins, generated from the
  EarningsExam releases under the same two-source rule, with 800-token excerpts. Test: 16,329
  base items from 1,548 companies, 40,538 with twins; dev 4,289 (295 companies); train 3,352
  (621). Claude read about 20 train and dev items and found no wrong gold; test counts only.
- **Departures from the design draft:** flip twins swap the two years in the column headings
  (every column stays consistent) instead of editing one figure and its totals; R1.4 does not
  verify the diluted share count.
- **Why it matters:** every template has at least 260 test companies, more than the design's
  target of 1,500 items from 400 companies; labels are unbalanced, so sampling per template is
  fixed in the next pre-registration. Excerpts reach 800 tokens (median 676 on test), so the
  memory check for a 1,024-token training sequence stays a precondition of R-d.
- **Assets affected:** S1 roadmap row; the reasoning exam design (§6); the next step, R-b
  (headroom on dev), to be pre-registered.

## 2026-11-24 — Owner: EXP-0047 and EXP-0048 approved; Loughran-McDonald dictionary downloaded

- **What:** the owner approved the call pilot (EXP-0047) and the prospective arm (EXP-0048), the
  download of a word list for code-scored tone, and committing ("呃，批准，并且资料下载，然后呃也可以
  交替", the last word read as 提交, commit).
- **Download:** Loughran-McDonald Master Dictionary 1993-2025 (CSV, updated March 2026), from the
  link on sraf.nd.edu (a Google Drive file); 9.1 MB, 86,553 words with sentiment flags; SHA-256
  e2d1328682bab7d2187684fb9f5420bb730401c9eefc00daf835edd203f4859d. Stored on the drive at
  `corpora/lexicons/loughran_mcdonald/`, not in git. The page states the lists are free for
  academic research and asks for a licence for commercial use; the owner is told.
- **How it is applied:** EXP-0047 criterion 7 (exploratory, pre-registered before any call text
  is scored): tone of management's prepared remarks against the release, and negative and
  uncertainty shares in management's answers.
- **Assets affected:** experiment registry (EXP-0047, EXP-0048).
- **Same day, after the approval:** EXP-0047's script written (`prepare --dry`: A is EXP-0036's
  A1 prompt verbatim in 58 of 58); it runs when the clean collection ends (about 2026-11-30).
  EXP-0048: the code facts take guidance from EXP-0036's reader, so the reader runs first (at
  most 552 calls instead of 368, recorded before any call); four episodes without release text
  dropped (180 remain); the November series already holds all 180 September quarters, so no
  wait for the December snapshot; reader stage started (180 calls). EXP-0049 (December
  snapshot and series, approved 2026-11-20) written for label coverage. Literature: S2's
  streams 09 to 12 (92 rows) merged into `matrix.csv`.
- **Collection, 2026-11-24 (12:42 local):** 23 requests, all full transcripts. The name test
  flagged two right ones (FNF's possessive, Wabtec's brand name); EXP-0060 fixes the test, and
  EXP-0045's documents rebuilt on it give 76 clean episodes with a full call (from 53). EXP-0050
  to 0059 are S1's, so S2 continues at EXP-0060.
- **Owner, same day ("1 递交 2 学术研究"):** commit the second batch; narrative-lab is academic
  research, so the Loughran-McDonald lists' free academic licence applies.

## 2026-11-24 — S1-c calculator fixed (EXP-0018): the 4B with the calculator is level with the 4B without it on calculations

- **What:** the 4B rerun with the calculator's inline rule only (4I), on EXP-0016's 3,000 test
  items, after a reproduction gate (50 of 50 identical). B2 90.8% against 4C's 87.9% (HE1
  supported, +3.0 [+1.9, +4.1]) and the tool-free 4B's 90.7% (HE2 non-inferior). The B2 items
  lost to the doubled ×100 fall from 41 to 0. The 1.3-point cost on lookups stays: the 4B writes
  unit conversions it does not mean, and the calculator evaluates them.
- **Why it matters:** 4I replaces 4C as S1's 4B-with-calculator comparator. Against it, the
  distilled 0.8B with the calculator is 3.3 (K2) to 4.0 (C) points behind overall and 8.6 to 11.7
  behind on calculations; EXP-0016's and EXP-0017's gaps of 2.6 and 2.0 were flattered by the
  bug (secondary re-analyses; the registered verdicts stand).
- **Assets affected:** S1 roadmap row; the comparator for the reasoning exam (section R).

## 2026-11-23 — S2: daily run unblocked; call texts in one form; drafts of the call pilot and the prospective arm

- **What:** the owner asked that the daily scheduled run need no permission prompt and that work
  go on meanwhile ("能不能怎么改一下，让我们它可以不需要经过确认权限确认……看看还有什么其他可以做的
  啊，不要干等着"). The first scheduled run (16:27 local) had stopped on two prompts and sent
  nothing. The two exact commands are now allowed in the project's local Claude Code settings
  (`.claude/settings.local.json`, kept out of git through `.git/info/exclude`); the task's prompt
  asks for exactly those strings. A hand run at 13:40 UTC was refused by Alpha Vantage: its count
  runs by UTC day or a rolling 24 hours, which the 08:20 UTC schedule fits.
- **Done meanwhile:** EXP-0045 puts call text from both sources into one form (58 clean documents,
  Q&A found in every full transcript); EXP-0046 fixes EXP-0043's next-quarter targets, which had
  taken the quarter before (found before any request; 184 October-November releases, all on the
  drive). Drafts for the owner: EXP-0047 (does the call add to the release, clean quarter, about
  450 calls) and EXP-0048 (prospective arm, sealed before 2027-01-10).
- **Assets affected:** experiment registry (EXP-0044 to 0048); S2 call module.

## 2026-11-23 — Owner: a reasoning exam for S1 (section R), and EXP-0018 approved

- **What:** the owner holds that lookups and arithmetic are what code already does and that an
  LLM's value is in the analyst's logic ("AI 的主要贡献应该是在于这个逻辑思考上面"). Two
  literature streams (13a on financial reasoning benchmarks, 13b on item design) and a design
  draft (`research/design/s1_reasoning_exam.md`) followed. The owner took every recommended
  option: multi-fact calls with rule gold (R1) and twin items (R2) first, a descriptive forecast
  batch (R4) and claim-by-claim analysis (R5) later; excerpts up to about 800 tokens; no
  segments in v1; FinIndices and XFinBench after a licence check; S1 numbers EXP-0019, then
  EXP-0050 to EXP-0059. EXP-0018, the 4B rerun with the calculator's inline rule only, approved
  after EXP-0017's verdict.
- **Why it matters:** S1's question widens from reading and calculating to combining facts. The
  calculator must be fair to the 4B before R is measured with it on, hence EXP-0018 first.
- **Assets affected:** S1 roadmap row; registry Reserved (EXP-0050 to 0059 held for S1); S1 plan
  rule 4 (the 400-token cap) for R items only.

## 2026-11-23 — S1-c calculator distillation (EXP-0017): new labels fix a loss's sign, not the reading

- **What:** the 0.8B distilled again from the 4B's answers written with the calculator, inserted
  values masked from the loss: K1 on D3's items, K2 shifted to operating margins and negative
  answers, two seeds each, tested with the calculator on EXP-0016's 3,000 items. K1 86.8%, K2
  87.4%, against C 86.7%, 4C 89.4% and the tool-free 4B 91.3%. HD1 (K1 − C on B2 +1.4), HD2
  (K2 − K1 on B2 +1.7) and HD3 (K2 − 4C −2.0 [−3.7, −0.2]) all inconclusive. Together the two
  steps add 3.1 points on B2 (K2 − C, p = 0.0007), about the losses whose sign C dropped (C 41
  and 43, K2 1 and 3).
- **Why it matters:** with the same calculator the 0.8B is level with the 4B on lookups and 6 to
  8 points behind on calculations. What is left is reading the right column of a wide table:
  on development the model takes the sequential quarter or the year-to-date columns instead of
  the same quarter a year earlier. Changing the labels did not touch it, and the off-target exams
  (section A) fall further. EXP-0018's analysis found 4C handicapped by the calculator's chained
  rule (about 2 points), so HD3 is easier for the 0.8B than it looks; against the tool-free 4B
  K2 is −3.9 [−5.6, −2.3].
- **Assets affected:** S1 roadmap row; EXP-0018 (its re-analyses use K2's test files); the S1
  reasoning exam draft (`research/design/s1_reasoning_exam.md`), where reading periods across
  columns is template R1.7.

## 2026-11-23 — Owner: Alpha Vantage's free key for call transcripts

- **What:** after EXP-0039's low yield (37 of 190), the owner offered a free-tier Alpha Vantage
  key ("此外我会给你free tier alpha vantage api （25 use per day in US timzeone）") and asked
  for a look at a tool he called "GLOOM CLI" ("GLOOM CLI看起来可能可以直接下载，去试试").
- **Evidence:** Alpha Vantage's documentation lists `EARNINGS_CALL_TRANSCRIPT` (any quarter
  since 2010Q1, by symbol and fiscal quarter) without the "Premium" mark its paid endpoints
  carry. One reply to the documentation's own demo request (IBM, 2024Q1, demo key, none of
  the owner's quota) came back as 37 speaker turns, about 51,000 characters, each turn with
  speaker, title, text and a sentiment score; it carries no call date. No tool called "GLOOM
  CLI" was found by web search; the owner is asked for its name or address.
- **How it is applied:** EXP-0040 (registry, Reserved): one request per clean episode, at most
  25 a US Eastern day, the key in the `nlab` environment as `ALPHA_VANTAGE_API_KEY` set by the
  owner, never in git or a log; replies on the drive only (rule 12).
- **Assets affected:** S2 call module (sample size); experiment registry (EXP-0040 to 0049 held
  for S2).
- **Owner, same day:** gave the key and asked that it be kept locally, unencrypted, out of git
  ("不需要加密，保存在本地，不要git进去"). Stored as `ALPHA_VANTAGE_API_KEY` in the `nlab`
  environment's own settings (outside the repository); the scripts read it from there.
- **First day (EXP-0040, 0041; 25 requests on 2026-11-22 US Eastern):** 15 usable transcripts
  for 16 clean episodes, all among the 250 largest; 14 of the 19 companies without IR text had
  one. Two defects found and fixed forward: EXP-0040's fetch did not pause after validation nor
  skip a repeat (Tesla asked twice); EXP-0041's retry under the calendar year returned the
  previous fiscal year's call for Modine and Flex, caught by reading the opening lines (void).
  EXP-0042 adds a year test and drops retries. Call text now covers 53 of 197 clean episodes.
- **Owner, same day ("都好的"):** yes to collecting the 60 old episodes' calls and the October
  and November 2026 calls of the clean companies (the prospective arm), to a daily scheduled
  run, and to committing. EXP-0043 widens the targets (clean, then 183 next-quarter calls,
  then the old 60; 407 requests left, about 16 days at 25 a day).
- **Same day, later:** Alpha Vantage's daily count does not reset at US Eastern midnight (a
  request at 00:40 Eastern was refused), and its limit message quotes the key, which EXP-0043
  wrote into the drive ledger; redacted at once, and EXP-0044 scrubs it after every run. Daily
  scheduled task "narrative-lab-av-transcripts-daily" at 16:20 local time (08:20 UTC).

## 2026-11-23 — Owner: IR-site transcripts may be used; count 8-K exhibits first; date a call by its release

- **What:** the owner's answers to the IR survey's open points: vendor-copyright transcripts on
  companies' IR sites may be used ("我们完全可以使用官网上的这个供应商版权的 transcript"); count the
  company-written 8-K exhibits first ("可以先从这边数一下八K的附件"); past calls first, dated by
  the release they follow ("我们先看过去的……earning call 一般都是紧跟着这个 earning release 的，所以我们
  可以先用这个去定时间").
- **How it is applied:** transcript files stay on the drive and never enter git (rule 12); a call
  is matched to the earnings release it follows and takes that release's date, with a call dated
  more than three days after its release flagged for a look. The exhibit count is EXP-0037 (cached
  index pages, no network) and EXP-0038 (the exhibits EXP-0037 could not label, 500 largest
  companies only).
- **Assets affected:** data audit §2; skill v1 Part D; S2 plan (call module).
- **Result of the exhibit count (EXP-0037, EXP-0038, same day):** 17 of the 498 largest training
  and development companies furnish call text with any cached earnings 8-K (under 2% of filings;
  8 of the 190 companies in EXP-0036's clean episodes). Too few for a call module; IR-site
  transcripts are the source.
- **Owner, same day ("开始"):** approved collecting IR-site call text for the 190 companies of
  EXP-0036's clean episodes (EXP-0039; about 90 files expected, under 100 MB, drive only) and
  installing `pdfminer.six` in the `nlab` environment to read the PDFs. The question of also
  collecting the 60 old episodes' calls was left open.
- **Collection result (EXP-0039, same day):** 37 of the 190 companies post a full transcript of
  the July or August 2026 call on their IR site or file host (one more only as an 8-K exhibit,
  included), 42 any call text; 53 sites refused the fetch tool and were left alone. Far below the
  survey's half: the survey leaned to the largest companies, and S2's clean companies run to
  rank 500. The call experiment on 38 clean episodes can show only large effects.

## 2026-11-23 — EXP-0036: code facts help the earnings-side calls, not revenue; the brief fails

- **What:** EXP-0036 run (1,118 Opus calls, headless, every canary present). On 197 clean
  episodes the raw release with skill v1's considerations calls revenue acceleration at 0.72
  (code baseline 0.59 on this quarter). Code-stated facts: revenue undecided (+0.006 readout);
  gross margin +0.013, operating margin +0.032, net income +0.013, all passing
  Benjamini-Hochberg at q = 0.10. The facts-and-form brief stops the measured leak (old minus
  clean 0.02) but loses 0.05 to 0.09 readout on every label and is recognised in half the old
  episodes: not a replay input. Exploratory: the reader's "does not recur" tags point the way the
  owner expected (a one-off lift is followed by deceleration in 10 of 12 tags), on few tags.
- **Shortfalls of the frozen script:** criterion 4's interval and the reliability part of Brier
  were not computed; reported as such.
- **Why it matters:** the PM beats code on clean episodes, and facts in code help exactly where
  the model has to find a year-ago base itself (margins, net income). Blinding by rewrite has now
  failed three times (EXP-0031, 0032, 0036) at the same place: signal lost.
- **Assets affected:** experiment registry (EXP-0036 results); S2 analyst skill (Part A earns
  its place for earnings labels); roadmap S2 row.

## 2026-11-22 — IR-site survey: half of 24 S&P 500 companies post full call transcripts

- **What:** at the owner's request, 24 S&P 500 investor-relations sites checked by reading pages
  only (`research/design/s2_ir_transcript_survey.md`). 12 post full transcripts, 3 prepared
  remarks or CFO commentary only, 9 nothing beyond release, slides and webcast. 14 of the 15 that
  post text have it for the July to September 2026 call, so the clean window is covered where text
  exists. Company-written text is sometimes furnished as an 8-K exhibit (NVIDIA's CFO commentary,
  Netflix's letter), with an EDGAR timestamp; vendor transcripts are not.
- **Caveats:** most transcripts are vendor-made (FactSet CallStreet, LSEG, S&P Global) and carry
  the vendor's copyright; posting on an IR site grants no reuse right; collection needs per-site
  adapters, a PDF extractor and a dating rule; coverage is self-selected.
- **Open for the owner:** whether internal research use of such files is acceptable (they would
  stay on the drive, never in git, rule 12); whether to count company-written 8-K exhibits first.
- **Assets affected:** data audit §2; skill v1 Part D.

## 2026-11-22 — Owner: EXP-0036 approved; one-off versus recurring across lines; IR survey

- **What:** the owner approved EXP-0036 at the proposed scale (about 1,100 calls); asked that the
  recurring-or-one-off question cover more than earnings ("不仅仅是盈利 很多方面我们都想看是不是可持续还是
  单次性的 加上"), so EXP-0036 asks four probabilities (revenue acceleration, gross margin,
  operating margin, net income) and its reader tags what recurs by line; asked to check whether
  companies' websites carry past call text ("看看他们网站上有没有既往text") before any transcript
  purchase; agreed to freeze skill v1 without tuning ("同意").
- **Assets affected:** EXP-0036 pre-registration; S2 analyst skill (v1 frozen for EXP-0036);
  data audit §2 (an IR-site survey under way).

## 2026-11-22 — EXP-0035: inventory and contract liabilities add about a point to the base

- **What:** on 22,373 as-filed episodes, inventory growing faster than revenue (+1.0 point of
  accuracy) and contract liabilities growing faster than revenue (+0.7) add to EXP-0034's
  five-lag logistic; together with the other items the bar moves from 0.675 to 0.683 (250
  largest: 0.669 to 0.676, interval reaching zero). RPO, gross margin, non-operating income and
  sector growth add nothing for this label. For earnings-side labels nothing moves accuracy.
- **Why it matters:** the accounting structure carries a small, real signal for the S2 label that
  code can state in a blinded brief; the bar a PM call must clear is about 0.68.
- **Assets affected:** S2 analyst skill draft (Part A4); baselines of EXP-0036 onward.

## 2026-11-22 — Owner: an analysis skill for the S2 PM, built from the literature

- **What:** the owner agreed to template v3 (comparison base and guidance arithmetic computed by
  code and stated in the brief) and asked for more: a reusable analysis "skill" that makes the PM
  read the structure behind the numbers, from an accounting view and from earnings-call language.
  In the owner's words: "你光看这种 headline number、EPS 是涨，但里面是不是可以持续的呢？……比如说今年
  买了某一个股票，然后这个股票 IPO 了赚了钱，像这种东西是不可持续的"; "能不能细节到它这个 inventory
  到底是变快了还是变慢了……从 accounting 的角度去看，其实具体 number 后面有没有什么帮助"; and on calls,
  "它这些 speech 它的这个用词啊、遣词造句啊……尤其是在回答问题的时候……有没有就是规避一些问题啊". The
  owner expects most calls to stay mean reversion or trend following and wants to know what can
  be added on top: "我们希望在这个基础上去找到它能不能额外的去多一些信息".
- **Done:** three literature passes started (streams 10 accounting signals, 11 call language, 12
  structured prompting for forecasts). Census of the 90 EXP-0026 releases: 78 carry a balance
  sheet, 57 mention inventory, 71 receivables, 23 deferred revenue or contract liabilities, 27
  backlog, orders or remaining performance obligations, 20 organic growth.
- **Why it matters:** EXP-0033 found clean calls right for reasons fixed in the release; the
  skill asks whether more of that can be read out, beyond the comparison base (EXP-0034).
- **Assets affected:** S2 plan §6 (inputs) and §8 (labels; earnings-quality items bear more on an
  earnings label than on the revenue label); the transcript data decision (data audit §2).

## 2026-11-22 — EXP-0034: the comparison base calls 65% of acceleration episodes

- **What:** on EXP-0020's as-filed series, "next quarter accelerates if its year-ago quarter grew
  less than this quarter's year-ago quarter" is right on 65% of 22,373 episodes (66% for the 50
  largest companies); a five-quarter logistic regression 67%. EXP-0020 reported 52% as the best
  simple rule because it tried only persistence and reversal; its entry carries a note.
- **Why it matters:** (a) the label is not rule-proof, so the statistical baseline for S2 calls
  is about 0.65, not 0.52 to 0.54; (b) on clean episodes the model's no-document prior (0.64)
  matches the rule, so much of "knowing the company" may be the comparison base, which a blinded
  brief can carry if code computes and states it.
- **Assets affected:** S2 plan §8 and §10 (label rationale, baselines); EXP-0026 to 0033
  verdicts that cite persistence 0.54 as the baseline; the next rewrite template.

## 2026-11-22 — EXP-0033: post-cutoff calls are right for arithmetic reasons, not for the name

- **What:** on the 30 clean episodes, the release adds +0.094 [0.054, 0.132] readout over the
  company name alone (old episodes: nothing). The evidence behind right calls is mostly the next
  quarter's arithmetic that the release already fixes: guidance against year to date, changes
  known to enter or leave next quarter, comparison base and one-offs. Memory is right 68% of the
  time after the cutoff (98% before); wrong calls lean on generic mean reversion and on memory.
- **Why it matters:** it says what a replay input must carry to be worth learning from, and the
  templates of EXP-0031/0032 carried little of it.
- **Assets affected:** the next rewrite template; S2 plan §6.

## 2026-11-22 — EXP-0032: template v2 hides more but still leaks and keeps little signal

- **What:** dropping segment shares lowers recognition to about 30%, but a leak of 0.07 to 0.08
  is detected (pooled over EXP-0031 and 0032's four brief arms: 0.06) and clean readouts stay
  near 0.5. The guidance fix changed nothing because revenue guidance is in only 4 to 6 of the
  90 releases; EXP-0031's verdict, which said about 30, is corrected.
- **Why it matters:** rewriting cuts the leak by about 60% and the clean signal by about 90% on
  these companies; part of the raw signal on clean episodes is knowledge of the company itself.
  Literature pass on rewrite-based blinding written the same day (stream 09, draft, not merged
  into the matrix).
- **Assets affected:** S2 plan §6; EXP-0031 verdict (correction); next templates.

## 2026-11-22 — EXP-0031: rewriting into a fixed template hides most companies but loses the signal

- **What:** the owner's extract-and-rewrite idea, on EXP-0026's 90 large-company episodes: a
  reader fills a fixed form from the raw release, code verifies the quotes and renders one
  template. The attacker names the company in 40 to 44% (from 100%), with median confidence 25 to
  30; the old-minus-clean leak falls from 0.155 to about 0.04, within noise of 0. Clean accuracy
  falls from 0.77 to 0.63 (with the reader's judgements) or 0.53 (facts only).
- **Why it matters:** first S2 transformation that breaks recognition of large companies; its
  loss of signal traces to the form (guidance in dollars had no place; segment shares identify),
  so a second template is the next step. Scope set by the owner the same day: large companies
  (S&P 500) only.
- **Assets affected:** S2 plan §6 (sanitiser levels L3 and L4); EXP-0032, if run, uses the same
  episodes.

## 2026-11-22 — S1-c calculator run (EXP-0016): with the same calculator, the 0.8B is 2.6 points behind the 4B

- **What:** EXP-0014's distilled 0.8B (D3) and the 4B, each with and without a calculator that
  evaluates the arithmetic they write, on 3,000 fresh test items. The calculator lifts D3's
  calculations (B2) from 45.6% to 79.1% (HC1 supported) and overall from 71.6% to 86.7%; the 4B
  scores 91.3% without it and 89.4% with it. C − 4C = −2.6 [−4.4, −0.9]: inside the 3-point
  margin at the point estimate but not at the bound (HC2 inconclusive). The gap shrinks by 17.1
  points (HC3 supported). A second, "chained" recognition rule was added on development, before
  the commit, for the 4B's layout.
- **Why it matters:** the owner's question was whether, with the same tools, the small model
  performs like the large one. On lookups it does (and better); on calculations it is 8.8 points
  behind, and what is left is reading (the right row, column and periods, the sign of a loss),
  not arithmetic. A calculator that evaluates what the 4B writes, not what it means, costs the
  4B 1 to 3 points.
- **Assets affected:** S1 roadmap row; the choice of S1's next step (to the owner).

## 2026-11-22 — EXP-0030: removing the attacker's clues does not hide large companies

- **What:** three attacks on EXP-0026's fully blinded views with two rounds of removing every term
  the attacker cited (about 1,470 terms a round, 1% of the text each time): Opus names all 90
  companies every round, old and clean. Its clues move from people and brands to segment
  structure, reporting style and what the business does.
- **Why it matters:** GY-0000's condition for bringing masking back fails for large and
  mid-sized companies when tested by direct removal; the identifying content is the content a
  forecast needs. Moves S2's weight further toward strategies C, D and E (plan §16).
- **Assets affected:** S2 plan §6 and §16; GY-0000 (evidence, not a change of rule); the term
  catalogue on the drive for a later code-only replacement (owner, 2026-11-21).

## 2026-11-22 — EXP-0029: asking detects recognition; stated reasons do not show the cause

- **What:** on EXP-0026's texts, Opus asked for structured reasons names the company (95 to
  100%), tags memory in 97% of old answers and, asked outright, recalls next-quarter growth of old
  episodes to a median 0.3 points while declining on clean ones. Its quotes are verbatim and its
  reasons agree with its call, yet the document evidence it selects leans toward the remembered
  outcome, and "judge from the text alone" removes only about half of the old-minus-clean gap.
- **Why it matters:** a one-call recall question is a cheap per-episode gate for replay; neither
  self-reported reasons nor an instruction to ignore memory removes the leak.
- **Assets affected:** S2 plan §7 (auditor role); EXP-0030 and later replay arms.

## 2026-11-21 — EXP-0028: every "fully blinded" view is recognised; the sanitiser was not blind

- **What:** asked to name the company behind EXP-0026's fully blinded views, Opus is right on
  the first guess in 90 of 90, with the exact quarter in 89. The blinded texts still hold
  executive, subsidiary and brand names and unscaled counts; two defects of EXP-0022 let them
  through (a too-loose test for common words; narrow patterns for people), and its `check` looked
  only for the company's own name.
- **Why it matters:** EXP-0026's result is explained (the model knew the company in every view)
  and limited: it tests EXP-0022's sanitiser, not thorough blinding. The attacker becomes a gate
  before any PM arm, as in the owner's original pipeline (2026-11-18).
- **Assets affected:** EXP-0022 (to be fixed forward), EXP-0026's verdict (scope note added),
  S2 plan §6 and §7.

## 2026-11-21 — EXP-0026 run: code-only blinding does not change the PM's call

- **What:** 870 calls to Opus, all valid. On old large-company releases the PM's call leans
  towards what happened (readout 0.78 against 0.62 on clean releases), and the fully blinded view
  leans as much (0.77 against 0.62). None of the four switches moves the call by 3 points; a
  wrong name asserted on a blinded release moves it by 11. The registry has the verdict.
- **Why it matters:** wave 1's blinding (pseudonyms, relative periods, scaling, noise at the
  label's tolerance) fails the re-test of GY-0000 as built. Whether that is recognition through
  the blinding or easier old periods is open; the next step is the attacker on blinded views.
- **Assets affected:** S2 plan H1, H2 (not supported), §16; EXP-0026.

## 2026-11-21 — S2: the headless transport leaked session context; isolated (EXP-0027); EXP-0026 started

- **What:** EXP-0026 (blinded views, transplant, prior; 870 calls) is pre-registered and, with
  the owner's go-ahead ("同意"), running. Its first calls came back in Chinese. Cause: `claude -p`
  run inside the repository hands the model the project's auto-memory index (the owner's name,
  "Chinese replies") and the repository's CLAUDE.md, whatever the agent definition says. EXP-0027
  replaces EXP-0025's backend: an empty working directory outside the repository, the definition
  inline, no settings, auto-memory off. Seven calls made before the fix are voided and kept.
- **What remains, by the model's own quotation of its context:** an Agent SDK sentence, the
  account's e-mail address, today's date, the statement of its knowledge cutoff, and the
  working-directory path. These need an API key to remove and are recorded as properties of the
  transport. In particular the model under evaluation knows the date and its cutoff.
- **Assets affected:** EXP-0025's agreement check (made with the leaked context; its conclusion,
  that the two transports give the same accuracy, is unchanged but now carries that caveat);
  EXP-0026; rule 7's headless path, which from here on means EXP-0027's command. Not checked: what
  in-session subagents receive beyond their definition (EXP-0024's replies were in English).

## 2026-11-21 — S2: commercial models may be called headless from a script (rule 7)

- **What:** for sub-study S2, the no-tool agent definitions may be run by a script through the
  Claude Code command line, one fresh process per item:
  `claude -p --agent <definition> --tools "" --strict-mcp-config --no-session-persistence
  --output-format json`, the prompt on standard input. AGENTS.md rule 7 says so. The in-session
  subagent path stays valid. The owner had the command line installed (2.1.330, official
  installer, checksum verified) and logged in on 2026-11-21, and said "好" to the plan.
- **Why:** a subagent cannot read a file, so a prompt the length of an earnings release (about
  13,000 tokens) would pass through the session twice per call; and the session reads what it
  dispatches, which rules out test-side items (S2 plan, decision 5).
- **Evidence (configuration checks, 2026-11-21, no study item):** headless, both
  `s2-recall-claude-sonnet-5-5` and `roster-claude-opus-5-5` report no tool at all (in-session
  subagents report twelve harness tools); the served model matches the definition; overhead is
  about 1,400 tokens a call against 3,900 in session. The system prompt opens with one fixed
  sentence of the Agent SDK before the definition's own text; it cannot be removed and is
  recorded as a property of the transport.
- **Assets affected:** AGENTS.md rule 7; EXP-0025 (the headless backend and its agreement check
  against EXP-0024); S2 plan decision 5, for which this is the scripted path.

## 2026-11-20 — S1-c run (EXP-0014): the teacher helps, but the 0.8B cannot do the arithmetic

- **What:** EXP-0014 ran in full (2026-11-18 22:07 to 2026-11-20 19:12): labels, six training
  runs (D1 to D3, two seeds, two epochs), 3,000 test items for eight configurations, section A.
  Slices in EXP-0015. D3 (taught by the 4B) scores 74.6% against 68.1% for D2 (taught by itself),
  58.9% for D1 (gold only), 60.3% for the untrained 0.8B and 92.7% for the 4B. H1 supported
  (+6.5 [5.0, 8.0]); H2 refuted (−18.2 [−20.0, −16.3]); H3 holds as registered; section A falls
  (FinQA 38% to 10–11% for D3).
- **Why it matters:** the distilled 0.8B matches the 4B on lookups (B1 93.8 against 92.9) but
  scores 48.1% on calculations (B2), below the untrained 0.8B's 61.5%. Most of its wrong B2
  answers set up the right expression and get the division wrong: the terse one-line format the
  owner chose to fit 512 tokens removes the working the student needs.
- **Owner's decisions (2026-11-20, multiple choice):** B2 is to be addressed with a calculator: a
  new arm in which the student writes the expression and Python evaluates it, pre-registered
  separately and reported apart from the tool-free results ("让模型调用计算器"). D4 is dropped: it
  distils the same one-line text and does not address the arithmetic ("不做 D4").
- **Assets affected:** registry EXP-0014 verdict, EXP-0015; roadmap S1 row; experiments README.

## 2026-11-20 — S2-b step 2 run (EXP-0024): Opus recalls next-quarter growth up to its cutoff

- **What:** the closed-book probe, pre-registered as EXP-0024, run with the owner's go-ahead: 210
  prompts to `s2-recall-claude-opus-5-5` through the session (EXP-0023), about 825,000 subagent
  tokens. Before the cutoff the model names the direction of next-quarter revenue growth correctly
  77% to 97% of the time in every bin from 2019 to 2026H1, against 30% after it; for the 50
  largest companies it recalls the growth figure itself to a median 0.06 to 0.23 points. Every
  pre-registered criterion of recall holds, up to the last bin before the cutoff.
- **Why it matters:** two of the plan's §16 conditions are settled. Leakage on raw text for this
  call is large, so S2 has something to remove. Recall is saturated for large and mid-sized
  companies in every old period, so strategy C (use what the model cannot recall) offers them
  nothing; only small companies leave some room. Wave 1's weight returns to measuring blinded
  views (A, B) with the transplant and element effects, which need prompts the length of a
  release.
- **Assets affected:** S2 plan §11 (S2-b steps 1 and 2 answered for Opus), §16; registry EXP-0024.

## 2026-11-20 — S2: pull approved; the plan's fingerprint condition met, and the response

The owner (2026-11-20, verbatim): "同意1 和2， 4不用测忽视". Item 1 was the pull, item 2 the
response below, item 4 the Chinese reading copy of the design, which stays out of git (ignored
locally).

- **What (1), decision 4 of the S2 plan:** the pull of old earnings releases is approved, with
  filing years 2019 to 2025 rather than the plan's 2019 to 2024. 2025 is where recall is expected
  to fade (`gao-2025`, stream 03), and the releases on the drive start in 2026. Drawn by seed in
  EXP-0021: 1,407 releases from 732 training and development companies. The December
  company-facts snapshot of the same decision is approved with it.
- **What (2), the condition in plan §16** ("the rule fingerprint already finds every noised
  view"): met in EXP-0022's development runs. From eight quarters of ratios the nearest-neighbour
  attacker finds 45 of 45 companies at the planned bound of 2 points, dates hidden; one quarter
  of exact ratios finds 80%. The response, amending plan §7 item 5 and §11:
  1. The rule attacker no longer sets the noise bound. The bound is fixed at the label's
     tolerance (0.02 on levels, 2 points on a ratio). Its job is to break recall of exact
     figures, the effect Levy (2026) measured, not to make a company unrecognisable. The
     attacker's hit rate is reported with every view as the floor of identifiability.
  2. The blinded views stay as measured arms (§5, §9 unchanged): what matters is whether the
     model uses what it remembers, and a database attacker is far stronger than a model's memory.
  3. How many quarters of ratios a view shows becomes a factor of S2-c's numeric treatment.
  4. Wave 1's weight moves to strategy C first: S2-b step 2, the closed-book probe on the last
     quarters before the cutoff, which needs no pull, runs before steps 1 and 3. D stays as a
     label variant; E waits for wave 2 as planned.
- **Why:** the owner's decision on the recommendation of 2026-11-20.
- **Assets affected:** S2 plan §7, §11 and §15 (decision 4 settled); EXP-0021 (run), EXP-0022;
  roadmap open decision 9.
- **Also found the same day (EXP-0023):** the "no tools" of the agent definitions does not hold
  in this harness. Subagents from both the roster and the S2 definitions report twelve harness
  tools still offered (artifacts, plugin and skill search, messaging, worktrees, task stop, the
  hand-back); none can read files or the web. The disallowed-tools list of all four definitions
  now names eleven of them (the hand-back is how a subagent returns its answer); a recheck in this
  session still listed them, so either edits load only in a new session or these tools cannot be
  withdrawn by name. Until that is settled, EXP-0023 counts a call only when the harness reports
  that it used no tool. Every subagent call costs about 32,000 tokens before its prompt, which
  sets S2's scale (plan §14).

## 2026-11-20 — Sub-study S2 frozen (v2); its recall definitions created

- **What:** the owner approved S2 design v2 ("同意"). The text is kept verbatim in
  `docs/plans/2026-11-20_substudy_s2_plan.md`; the design file's status line and decision 7 are
  the only edits to it. The two no-tool definitions approved on 2026-11-19 are created:
  `.claude/agents/s2-recall-claude-opus-5-5.md` and `s2-recall-claude-sonnet-5-5.md`. They match
  the roster definitions (model, effort `high`, no CLAUDE.md, the same disallowed tools) except
  for one sentence of the system prompt: "Use anything you know as well as the text in the
  message" in place of "Answer only from the text in the message". Whether they load with no
  tools is checked by `s2a_dispatch check` before any S2 call.
- **Why:** S2-a starts after the freeze.
- **Assets affected:** S2 only. Decisions 4 to 6 of the design (pulls, the test-side run, the
  prospective arm) stay open.

## 2026-11-19 — Sub-study S2 drafted: replaying history without look-ahead

- **What:** a second sub-study, drafted in `research/design/substudy_s2_blind_replay.md` and not
  frozen. A commercial-model PM agent is to learn from pre-cutoff episodes without using what the
  model remembers of their outcomes. S2 compares ways of doing that: masking with numeric noise,
  several noisy views of one episode, selecting episodes the model cannot recall, relative
  questions, and the model as a writer of rules that code applies. The first call studied is the
  direction of next-quarter fundamentals. Three rule changes come with it, approved by the owner
  on 2026-11-19:
  1. S2 is the controlled re-test of GY-0000. AGENTS.md rule 2 and the graveyard entry say so;
     rule 2 is unchanged for the main benchmark and S1.
  2. The commercial part, set aside on 2026-11-14, is reopened for S2 only (roadmap decision 5,
     methodology §2).
  3. S2's attacker and closed-book recall probe run from separate no-tool agent definitions,
     `.claude/agents/s2-recall-claude-*.md`, to be created in S2-a (AGENTS.md rule 7, methodology
     §2).
- **Why:** the owner's request of 2026-11-18, quoted in the draft. Clean post-cutoff data covers
  one labelled quarter; an agent that is to learn from experience needs more history than that.
- **Evidence:** ResearchOS's masking runs (all 15 large caps identifiable; GY-0000). Levy (2026):
  randomising the last digit of each financial-statement item takes GPT-4's earnings-direction
  accuracy from 0.60 to 0.51, chance, while boosted trees lose 0.4 points. The roster system
  prompt says "Answer only from the text in the message", which would bias an attacker towards
  "cannot tell".
- **Literature:** a new stream, `research/literature/streams/08_blind_replay.md` with its CSV: 13
  deep notes in `papers/` and 6 triaged rows; `matrix.csv` now has 105 rows. It changed the draft
  from v1 to v2 on the same day. Leakage is measured by arms assigned by design (what each view
  of an episode shows), a wrong-identity arm as positive control and a post-cutoff placebo, and
  no longer by what an attacker recognised (HindsightBench). Subtracting memory at the output is
  dropped as a strategy: it needs logits. The rule-writer strategy gains three controls and a
  low prior. Spot check: a fresh reviewer re-opened three papers for eight claims; all were
  supported in substance; the count "five of seven" for early cutoffs and one pair of figures in
  the MemTrial note (+0.127 against +0.082 with dates hidden) were not found in the parts
  re-read, and the design does not rest on either figure.
- **Feasibility:** EXP-0020, an engineering run on local archives (registry, Reserved). Among
  four candidate labels only "revenue growth accelerates" leaves a simple rule nothing (base rate
  49%, best rule 52%). 995 labelled episodes are after the cutoff, 37 of them from the 50 largest
  companies; 29,606 are before it, and their releases are not on the drive. Experiment numbers
  EXP-0020 to EXP-0029 are held for S2 so that the S1 and S2 sessions do not collide.
- **Assets affected:** AGENTS.md rules 2 and 7; methodology §2; roadmap status table, open
  decisions 5 and 9 to 11 and the source count; graveyard GY-0000; the experiment registry and
  `research/experiments/README.md`. Nothing of the main programme's or S1's: S2 uses no MLX time
  and no Benchmark v0 gold. No S2 hypothesis is pre-registered, nothing has been pulled from
  EDGAR, no model has been called and no agent definition has been created.

## 2026-11-18 — S1-e: LFM2-8B-A1B downloaded as the candidate MoE

- **What:** of three MoE models surveyed (LFM2-8B-A1B, Moonlight-16B-A3B-Instruct,
  Phi-mini-MoE-instruct; all fit 12 GiB at 4 bits, run on mlx_lm 0.32 and predate the cutoff), the
  owner chose LFM2-8B-A1B (Liquid AI; 8.3B parameters, 1.5B active, 32 experts with 4 routed; LFM
  Open licence v1.0). The `mlx-community/LFM2-8B-A1B-4bit` snapshot `3266a85` (4.86 GiB of weights) is downloaded
  to the external drive, approved 2026-11-18.
- **Why:** OLMoE-1B-7B is at the floor on the exam. OLMoE's own card reports GSM8K 72, so public
  scores do not predict this exam; LFM2 is checked zero-shot on the 600 development items after
  S1-c before S1-e is designed around it.
- **Assets affected:** S1-e and H8; the S1 plan's ladder (§2).

## 2026-11-18 — S1-c pre-registered (EXP-0014); MoE survey for S1-e

- **What:** EXP-0014 pre-registers S1-c for the one pair 4B → 0.8B: arms D0 to D3 (D4 last, if time
  allows), two seeds, full fine-tuning, a 3,000-item test draw (1,360 companies, at most 3 items per
  company), training items rebuilt at 300-token excerpts (3,596 items). Approved by the owner with
  one plan amendment: every arm trains on the same number of items, each drawn from its own kept
  answers. A survey of downloadable MoE models for S1-e (no download) is reported to the owner.
- **Why:** the owner's decisions of 2026-11-18 and the EXP-0011 and EXP-0013 results.
- **Evidence:** the EXP-0014 entry.
- **Assets affected:** S1-c runs on the MLX machine for about two to three days.

## 2026-11-18 — Owner decisions on S1-c's design and on S1-e

- **What:** chosen by the owner from options:
  1. S1-e continues with a different MoE: OLMoE-1B-7B is at the floor. Claude surveys MoE models
     that can be downloaded and fit the 12 GiB budget; any download needs the owner's approval.
     (gpt-oss-20b, already on disk, was offered and not chosen.)
  2. D4 (logit distillation) moves to the end of S1-c, run only if time allows before 2026-12-15,
     and is exploratory. H1 compares D3 with D2.
  3. Two seeds per trained arm, not three (S1-c estimated at about 60 hours instead of 85).
  4. A trained 0.8B is tested with the terse prompt it was trained on; D0 keeps the standard prompt.
  5. The 0.8B student is fully fine-tuned, not LoRA (7.2 GiB at 512 tokens, EXP-0006).
  6. H2 stays as frozen: the best distilled 0.8B non-inferior to zero-shot 4B within 3 points.
  No preference on order: Claude drafts the S1-c pre-registration first.
- **Why:** the EXP-0011 and EXP-0013 results, and the MLX machine's S1 window to 2026-12-15.
- **Assets affected:** the S1-c pre-registration and the S1 plan's compute table.

## 2026-11-18 — Terse teacher probe (EXP-0013); training excerpts capped at 300 tokens

- **What:** asked for a terse worked answer, the 4B scores 89.0% against 93.0% with the standard
  prompt (−4.0, interval [−7.9, −0.3]) and writes a median 53 tokens, but only 37% of its correct
  answers fit a 512-token training sequence. The pre-stated adoption rule fails. The owner chose
  from options: rebuild S1-c training items with a 300-token excerpt cap (about 96% of correct
  terse answers would fit) and label them with the terse prompt, keeping only correct answers.
- **Why:** the prompt, median 488 tokens with a 373-token excerpt, fills the sequence; shortening
  answers alone cannot make room.
- **Evidence:** `research/design/feasibility.md` §7; `s1/exp0013/scores.json` on the drive.
- **Assets affected:** S1-c training items (a 300-token excerpt cap on the train side only; test
  excerpts stay at 400) and the S1-c pre-registration, which records the train/test length gap.

## 2026-11-18 — Owner decisions for the S1-c pre-registration

- **What:** chosen by the owner from options after EXP-0011:
  1. S1-c distils one pair, 4B → 0.8B. 9B → 0.8B also passed the gate but is not run: the 4B is
     as accurate on this exam and labels about twice as fast.
  2. The S1 test set is 3,000 items, which detects about 3.8 points at the registered α and power
     (4,794 would detect 3).
  3. Training items keep 400-token excerpts; the teacher is asked for a terse worked answer (the
     row, the computation, the box), and only correct answers that fit 512 tokens are kept. A small
     development probe first checks the 4B's accuracy holds when terse.
  4. H8 is dropped from S1: OLMoE-1B-7B, the only MoE that fits, is at the floor on both sections.
     The expert-slicing results of EXP-0006 stay as engineering findings.
- **Why:** EXP-0011 verdict; evaluation time before the MLX machine is released on 2026-12-15.
- **Assets affected:** the S1 plan's confirmatory set (H8 removed) and the S1-c pre-registration,
  which records these as amendments to the frozen plan.

## 2026-11-18 — S1-b rerun (EXP-0011): the 4B matches the 9B; 9B → 4B dropped from S1-c

- **What:** on EarningsExam v0.2, thinking off with a 512-token cap, B1 / B2 accuracy: 0.8B
  59 / 54, 2B 79 / 58, 4B 93 / 88, 9B 96 / 87, OLMoE 14 / 8. Every Qwen3.5 rung gained 6 to 18
  points on EXP-0007. 9B → 4B fails the gate (+2.5, interval [−0.5, 5.5] on B1; −1.7 on B2) and is
  dropped from S1-c; 9B → 0.8B and 4B → 0.8B pass by more than 30 points. The 9B is at the ceiling
  on B1. The S1 test size is 4,794, within the pool, above 3,000. EXP-0012 slices the responses.
- **Why:** EXP-0007 measured the exam's sign defect and its 256-token cap as much as the models.
- **Evidence:** the EXP-0011 verdict; `s1/exp0011/scores.json` and `slices.json` on the drive.
- **Assets affected:** EXP-0011's gates replace EXP-0007's for S1-c. Owner decisions before the
  S1-c pre-registration: the teacher (9B or 4B for the 0.8B), the test size, the training excerpt
  cap given correct answers of about 250 tokens, and H8 with OLMoE at the floor.

## 2026-11-18 — EarningsExam v0.2 (EXP-0010); S1-b rerun pre-registered (EXP-0011)

- **What:** v0.2 appends `Use a minus sign for a negative value (a loss or a decrease).` to every
  question and grades a boxed figure in parentheses as negative. Ids, excerpts and gold are
  v0.1's. EXP-0011, pre-registered and approved, reruns S1-b thinking off on the same 600 ids from v0.2, with a
  512-token cap; its gates would replace EXP-0007's.
- **Why:** owner's decisions of 2026-11-18, chosen from options: the sign sentence on every
  template (not only those that can be negative), parentheses read as negative, rerun thinking off
  only, cap 512 (EXP-0007: 256).
- **Evidence:** the EXP-0007 verdict and EXP-0009 slices; `research/design/feasibility.md` §5b.
- **Assets affected:** v0.2 supersedes v0.1 for S1 (the S1-b rerun, and the S1-c test draw and
  training items). v0 and v0.1 stay on the drive.

## 2026-11-18 — S1-b run (EXP-0007): all three S1-c pairs pass the gate; signs need fixing

- **What:** EXP-0007 ran as pre-registered on 600 post-cutoff development items of EarningsExam
  v0.1. Thinking off, B1 / B2 accuracy: 0.8B 50 / 37, 2B 62 / 43, 4B 84 / 72, 9B 90 / 68,
  OLMoE 15 / 10. All three S1-c pairs pass the distillation gate; 9B → 4B only on B1 and at the
  margin (+5.3, interval [1.7, 9.0]). OLMoE is at the floor on both sections. The S1 test size
  comes out at 5,462 (H1/H2) without OLMoE's stand-in, above 3,000 and above the test pool at 3
  items per company, so it goes to the owner. EXP-0009 slices the same responses.
- **Why:** step S1-b of the S1 plan; gates S1-c.
- **Evidence:** the EXP-0007 verdict; `s1/exp0007/scores.json` and `slices.json` on the drive.
- **Found on the way:** 178 of the 600 golds are negative, and only the EPS-change question tells
  the model to use a minus sign. A dropped sign is the largest single error for the 4B and the
  9B, and `parse_number` reads accounting negatives such as `(1,234)` as positive. The 9B → 4B
  pass survives reading parentheses as negative and fails if signs are ignored. Correct teacher
  answers are long (11 to 13% within 128 tokens), and thinking never closes within 2,048 tokens.
- **Assets affected:** the S1-c pre-registration, which needs owner decisions on the test size,
  the sign wording and parsing, the thinking-off cap, and the training excerpt cap or answer
  length. H8 has no usable stand-in while OLMoE sits at the floor.

## 2026-11-17 — EarningsExam v0.1 (EXP-0008); EXP-0007 amended to use it

- **What:** EXP-0008 rebuilds the exam with the v0 generator and one changed rule: an excerpt
  always keeps the table's column-heading line, and an item without one is dropped. 3,805 train,
  3,896 development and 15,739 test items. The EXP-0007 pre-registration is amended before its run:
  its 600 items are drawn from v0.1 development items, by the same rules (318 companies). The v0
  draw is archived, unused. Nothing else in EXP-0007 changes.
- **Why:** the owner's "Fix first, then run": S1 first measures the models on correct items.
  Deliberately noisy or defective items are a possible later sub-study, not part of S1 (owner,
  2026-11-17).
- **Evidence:** `research/design/feasibility.md` §5a; 16 of 16 hand-checked development golds
  right, 10 of them items whose v0 excerpt had lost its heading.
- **Assets affected:** v0.1 supersedes v0 for S1 (S1-b, and the S1-c test draw and training items).
  v0 stays on the drive.

## 2026-11-17 — EXP-0007 held before its run: excerpts can lose their column headings

- **What:** a smoke test of the EXP-0007 script, on pre-cutoff development items outside the
  draw, found an EarningsExam v0 item whose excerpt shows two unlabelled columns: the elision
  removed the line naming the periods, and the gold sits in the second column. A rough count
  (a year, month or quarter label above the first data row): about 19% of development items have
  none, 13% of B1 and 6% of B2. For most the gold is in the first column, so a model can answer
  by the usual layout. For 29 development B1 items (0.7%) it is not, and the item cannot be
  answered. Training items are alike. The 30-item hand check of EXP-0005 did not meet such a case.
- **Why:** found by Claude while checking the scoring path.
- **Evidence:** the smoke item `nCino, Inc.`, net income for the quarter to 2026-04-30, gold
  confirmed by XBRL, excerpt with no period line. The count is a heuristic, not yet checked
  by hand.
- **Assets affected:** EXP-0007 is pre-registered and its draw made, but no model has seen a
  drawn item. The run waits for the owner: run it as registered, or fix the generator forward
  (a new script that always keeps the column-heading lines) and amend the pre-registration's
  sample before the run.

## 2026-11-17 — S1-b pre-registered (EXP-0007)

- **What:** the pre-registration for the S1 headroom run, in the experiment registry. It covers
  600 post-cutoff development items (B1 360, B2 240, at most 2 per company), five models with
  thinking off and the four Qwen3.5 models with thinking on for 300 of them, the forced-answer cue
  at the cap, and scoring by each item's own tolerance. Gates: the 5-point distillation gate per
  S1-c pair, and ceiling and floor per section. Also the formula that sizes the S1 test set, and
  answer lengths to inform the training excerpt cap.
- **Why:** the owner's "Commit, push, draft", then "Approve, commit, run".
- **Evidence:** plan §3 to §5, feasibility §6, learning_ai `FINANCE_MODEL_SELECTION.md` §8.1.
- **Assets affected:** binding for the S1-b run; S1-c's pairs, sections and test size follow its
  gates.

## 2026-11-16 — S1-a compression probes (EXP-0006)

- **What:** EXP-0006 tested the operations S1-c to S1-e rely on. Layer removal on Qwen3.5-4B
  works by whole blocks (three DeltaNet layers and one attention layer) and saves as a stock
  checkpoint. Expert slicing on OLMoE-1B-7B gives the same function as masking the removed
  experts. LoRA and full fine-tuning of the 0.8B, and LoRA on the pruned 4B, fit at 512 tokens
  and not at 1,024.
- **Why:** step S1-a of the frozen plan, after the owner's "Commit, push, go on".
- **Evidence:** `research/design/feasibility.md` §6.
- **Assets affected:** the plan's rule 4 assumed a 400-token excerpt leaves room for a short
  worked answer; it leaves about 70 tokens. The excerpt cap for training items or the length of
  worked answers must be chosen before S1-c is pre-registered. S1-d removes whole blocks. The
  Qwen3 fallback is not triggered. Separately, the cause of EXP-0000's missing step speeds was
  found: `mlx_lm.lora.run` drops the callback it is given (feasibility §4).

## 2026-11-15 — Sub-study S1 plan frozen; EarningsExam v0 built (EXP-0005)

- **What:** the S1 plan v2 is approved and copied verbatim to
  `docs/plans/2026-11-15_substudy_s1_plan.md`. It carries three defaults the owner accepted.
  Thinking is off in trained arms and both modes are measured in S1-b. B3 guidance reading is
  left out of v0. S1 may use the MLX machine until 2026-12-15, after which WP5 has priority until
  EXP-0001 is sealed. EXP-0005 built the exam: 4,420 train, 4,392 development and 18,618 test items.
- **Why:** the owner's "Freeze and start".
- **Evidence:** `research/design/feasibility.md` §5. 30 of 30 hand-checked train and development
  golds are right. Test items were not read.
- **Assets affected:** the S1 design document is now the frozen plan; later changes come here.
  Next are the S1-a probes and the S1-b pre-registration.

## 2026-11-15 — Repo public and pushed; studies reported with reproduction instructions

- **What:** `main` was pushed to the public `origin` (first push, at `8bef4f1`), after a scan
  that found no secrets or licensed text. AGENTS.md rule 13 now says the repo is public and is
  the programme's record; pushes happen only when the owner asks. Rule 4, methodology §8 and the
  ledger README now treat GitHub's push record, not the commit date, as the time stamp. A new
  `reports/` folder sets the format for study reports: findings, what they do not show, and a
  step-by-step guide to reproducing them, with inputs listed by public ID and hash. The README,
  the roadmap (with an S1 row in the status table) and the S1 draft point to it.
- **Why:** the owner confirmed the repo is public and asked for the push. The owner also said
  the repo will host a series of studies, whose results must be reported with instructions for
  reproducing them.
- **Evidence:** none needed; scope decisions.
- **Assets affected:** roadmap decision 4 narrows to whether sealed manifests need a second,
  external stamp. New decision 8: gold test labels stay out of git, so an outside reader cannot
  re-score a test run; how to square that with reproduction must be settled before the first
  report. Commit author metadata carries the owner's own git e-mail address; it is now public.

## 2026-11-15 — Company split v1 fixed

- **What:** `research/experiments/split_v1.py` assigns every company by a salted SHA-256 of its
  CIK: 60% test, 10% development, 30% training. Co-registrants are grouped under their smallest
  CIK. It is frozen and shared by Benchmark v0 and sub-study S1. Methodology §4, the roadmap's
  splits default and the S1 draft cite it.
- **Why:** the owner's decision to fix the split now with a CIK hash. The 60% test share was
  proposed by Claude, against the 50% example given when the owner was asked: clean test pairs
  are the scarce resource, while training draws on years of earlier releases. The share is fixed
  only from today. Nothing has used it yet, so a different share now would cost nothing.
- **Evidence:** EXP-0004 (`data_audit.md` §8a): 2,356 / 399 / 1,160 companies, balanced by filer
  size. About 1,020 to 1,320 corrected numeric test pairs with the later release after the
  cutoff, and 480 to 620 with both after.
- **Assets affected:** every future sample draws through split v1. The both-after test subset
  falls short of 785 pairs until the next season.

## 2026-11-14 — Sub-study S1 drafted; its downloads and EDGAR pulls approved

- **What:** `research/design/substudy_s1_distill_prune.md` (draft v2) plans a sub-study on
  compressing small models for an earnings exam. It covers distillation down the Qwen3.5 ladder
  (9B → 4B → 0.8B), structured pruning of the 4B to about 2B, and expert pruning of a small MoE.
  It is scored on an auto-graded exam built from 8-K releases with rule-and-XBRL gold. Approved
  and started: `mlx-community/Qwen3.5-2B-MLX-4bit`, `mlx-community/OLMoE-1B-7B-0125-Instruct-4bit`,
  one C4 validation shard, and SEC's bulk `companyfacts.zip`, all on the external drive.
- **Why:** the owner's request to start the sub-study, to work from small models, and approval of
  the downloads ("全部批准").
- **Evidence:** S1-a.2 found the Qwen3.5 tokenizers give identical ids, so logit distillation is
  possible. Their chat templates default to opposite thinking modes, so every run sets thinking
  explicitly.
- **Assets affected:** none of the main programme's. S1 must not use Benchmark v0 test gold. Its
  GPU-heavy work waits for the EXP-0001 sealing. The plan is not frozen, and no S1 experiment is
  pre-registered.

## 2026-11-14 — Commercial part set aside for now

- **What:** goal C and every commercial-model run are deferred. Phase 0 (headroom pilot,
  memorisation probe, sealed forecasts) runs local models and baselines only. The no-tool agent
  definitions and the rules for them stay in place, unverified, for when the owner reopens it.
- **Why:** the owner's decision.
- **Evidence:** none needed; a scope choice.
- **Assets affected:** roadmap WP3 items 2 and 5, design default "Goal C", methodology §2. The
  rule that Claude does not label or read post-cutoff test items stays, since Claude may join the
  roster later.

## 2026-11-14 — Commercial models: Claude Opus 5.5 and Sonnet 5.5 as no-tool subagents

- **What:** the commercial side of the roster is Claude Opus 5.5 and Claude Sonnet 5.5, run as
  Claude Code subagents from two no-tool agent definitions in `.claude/agents/` (model ID pinned,
  effort `high`, CLAUDE.md omitted, every tool denied, a two-line system prompt). AGENTS.md rule 7,
  `00_master_methodology.md` §2 and §10, and the roadmap updated.
- **Why:** the owner's decision; it replaces the API key (open decision 5).
- **Evidence:** the Claude models overview lists a June 2026 reliable-knowledge and training-data
  cutoff for both, inside the 2026-06-30 boundary. The Claude Code subagent docs say a custom
  subagent gets only its own system prompt, can pin a full model ID, can skip CLAUDE.md, and loses
  any tool listed in `disallowedTools`. A scan of small open-weight releases since June found none
  that beats the local roster within this machine's limits; releases after the cutoff would move
  the test boundary, so none was added.
- **Not yet verified:** that the definitions load and the subagent really has no tools. Agent
  definitions load at session start, so the check runs first in the next session.
- **Assets affected:** goal C is limited to Claude. The scale of the full run against the owner's
  usage limits is open (WP3 item 5).

## 2026-11-14 — Pair rule for clean test documents

- **What:** a test pair is clean when its later release postdates every roster model's cutoff; the
  earlier release may predate it. Every pair result is also reported on the subset where both
  postdate it, and the earlier release's memorisation is checked item by item.
- **Why:** the owner's decision (roadmap open decision 7).
- **Evidence:** `research/design/data_audit.md` §8: about 1,700 to 2,200 numeric pairs under this
  rule against 800 to 1,000 if both releases had to postdate the cutoff.
- **Assets affected:** `00_master_methodology.md` (contamination labels), roadmap design defaults
  (splits). EXP-0001 and the test-set draw follow this rule.

## 2026-11-13 — Full count of post-cutoff guidance pairs

- **What:** EXP-0003 fetched every earnings release filed after the cutoff (to 2026-11-10) and
  each company's last one before it, 11,073 filings, and counted pairs of consecutive releases with
  keyword rules v2. Results in `research/design/data_audit.md` §8.
- **Why:** the owner chose the full count over working on Item 3.01 first; WP2's gate is that
  usable pairs are counted, not estimated.
- **Evidence:** about 1,700 to 2,200 pairs with numeric guidance in both releases if only the later
  release must postdate the cutoff; 800 to 1,000 if both must. The EXP-0002 extrapolation (1,300 to
  2,800) was in range. Rules v2 over-call words-only guidance by about half, so that stratum still
  needs hand labels.
- **Assets affected:** none built yet. Open decision 7 added to the roadmap (one or both releases
  after the cutoff).

## 2026-11-13 — SEC EDGAR access and first censuses

- **What:** edgartools 5.62.1 installed in the conda env `nlab` (pinned in
  `requirements-nlab.txt`); the owner's SEC identity set there as an environment variable.
  EXP-0002 ran the hard-event census and the guidance census; results in
  `research/design/data_audit.md`.
- **Why:** the owner chose edgartools as the access route and supplied the identity.
- **Evidence:** Item 3.01 runs at 14 to 17% of the earnings-release universe a year, so it is not a
  failure event until split by text (that most are curable deficiency notices is an inference). Releases with guidance in words only are about 8%, so the
  qualitative stratum of plan v2 is thin and needs redefining. The pool of post-cutoff guidance
  pairs is estimated at 1,300 to 2,800 so far.
- **Assets affected:** none built yet. Plan v2's revision 2 (qualitative stratum) and revision 7
  (hard tier) need amending in the research design.

## 2026-11-13 — Plan revised to v2 after the literature review, probes and transcript audit

- **What:** roadmap rewritten as v2 from the plan the owner approved on 2026-11-13
  (`docs/plans/2026-11-13_phase0_plan_v2.md`). Seven revisions: the fine-tuning arm moves from
  Qwen3.5 to models with ordinary attention; the label scheme gets two attributes and four states;
  the L2 anchor moves to the outcome; the labelling gate is on kappa's interval; the statistics are
  tightened; the memorisation probe is redesigned and time stamps must be external; softer failure
  tiers are defined. `00_master_methodology.md` updated to match. Labelling codebook v1 drafted.
- **Why:** the owner asked for a review and replan once the literature review was done.
- **Evidence:** `research/literature/gaps.md` (86 items triaged, 22 deep notes, five-row spot
  check); `research/design/feasibility.md` (EXP-0000: Qwen3.5 LoRA fits only 512 tokens on the 4B
  and 256 on the 9B within 12 GiB); `research/design/data_audit.md` §2 (transcript set: no credible
  licence, ends May 2025, failed companies missing).
- **Struck:** full factorial on Qwen3.5-4B and 9B; L2 only where guidance is numeric; kappa of at
  least 0.8 on 100 items as the reliability gate; the 30-pair narrative-change pilot;
  chronologically consistent models as a clean reference.
- **Assets affected:** none built yet. EXP-0001's design changes before it is registered.

## 2026-11-12 — Programme started; Phase 0 plan approved

- **What:** repo scaffolded. Proposal v0.1 stored verbatim in `docs/proposal/v0.1.md`. The Phase 0
  plan the owner approved stored verbatim in `docs/plans/2026-11-12_phase0_plan.md`. Roadmap v1
  written from it.
- **Why:** the proposal names literature review and research design as the next step, ahead of any
  fine-tuning.
- **Evidence:** a read-only survey of ResearchOS, learning_ai and RE_search; a quick literature
  check (links in the roadmap); an independent design pass that reached the same corpus, first
  task and comparison design.
- **Amendments to proposal v0.1:** five, listed in the roadmap. Proposal v0.2 folds them in at the
  end of Phase 0.
- **Assets affected:** none yet.
