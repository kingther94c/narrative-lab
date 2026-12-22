# S1: teaching a 0.8B model to read earnings releases (December 2026)

Sub-study S1 of narrative-lab, run from 2026-11-15 to 2026-12-07 on one Apple-silicon machine.
Every number below is read from `results/`, which `research/experiments/s1_report.py build`
copies from the experiments' own aggregate files, and `s1_report.py check` tests the tables
against those files. Claim types follow AGENTS.md rule 10.

## 1. Summary

**Question.** How much of a 4-billion-parameter model's skill at reading US earnings releases
can be moved into a 0.8-billion-parameter model of the same family (Qwen3.5), trained on one
desktop machine, and what is lost? The skill is tested on releases filed after the models'
knowledge cutoff, from companies never used in training.

**Answer.**

1. **Short worked answers from the 4B teach the 0.8B; bare answers do not.** On a reasoning exam
   over real release tables (section R), the 0.8B trained on 8,000 of the 4B's checked worked
   answers scores 72.5 against 51.8 for the released 0.8B, and beats the released 2B by 9.1
   points. The same items with the answer alone push it to 30.3, below where it started.
   **[empirical finding]**
2. **What it learns first is a habit, not the headings.** That student read the current period
   from the column's position, not from the year in its heading. Training answers that write
   each figure with its heading's year fix this: the new student follows swapped headings on
   82.5% of items (37.6 before) and scores 78.1. **[empirical finding]**
3. **The rest of the gap is reading, and a calculator closes arithmetic.** On lookups the
   distilled 0.8B matches the 4B from the start. On calculations a calculator that evaluates the
   student's own expression adds 33.4 points. What is left is taking the wrong column or row of a
   wide table. **[empirical finding]**
4. **More sampling, not more training, reaches the teacher.** A majority of 8 samples lifts the
   best student to 83.3, level with the 4B's single answer (82.6), at four times the tokens.
   One round of on-policy distillation from the 4B, as run here, lowered the student to 42.7.
   **[empirical finding]**
5. **Training costs general finance skill.** Every trained 0.8B falls on FinQA: from 38 of 100
   for the released 0.8B to 29 for F2-8k and 23 for H. **[empirical finding, small samples]**

All results are **clean**: test releases were accepted after 2026-06-30, the latest knowledge
cutoff of any model used, and come from companies on the test side of a fixed company split
(EXP-0004). One training seed for section R; two seeds for the calculation exam.

## 2. Findings

Accuracy is in percent. "B" is EarningsExam v0.2 (B1 lookups, B2 calculations; 3,000 test items a
draw). "R" is section R v1 (nine question templates over release tables, the mean over
templates; 1,503 test items from 905 companies). Intervals resample companies, 10,000 times: 97.5%
on B (two primary contrasts a run), 95% on R. Commits: pre-registration / verdict.

### Table 1. Is there room? Zero-shot gaps on development B items (EXP-0011; `10dcbd9` / `030a94d`)

| Teacher → student | B1 gap | B2 gap | Passes the gate |
|---|---|---|---|
| Qwen3.5-9B → 4B | 2.5 | −1.7 | no |
| Qwen3.5-9B → 0.8B | 36.1 | 32.9 | yes |
| Qwen3.5-4B → 0.8B | 33.6 | 34.6 | yes |

The 4B matches the 9B, so 4B → 0.8B was the one pair carried forward (owner, 2026-11-18).
Development items, thinking off, 512-token cap; 95% intervals in `results/exp0011_headroom.json`.

### Table 2. Distilling the 4B into the 0.8B on B (EXP-0014; `13adbd2` / `1d94e17`)

Test draw `manifests/test_B_exp0014.csv`. Trained arms: mean of two seeds.

| Arm | All | B1 lookups | B2 calculations |
|---|---|---|---|
| 0.8B as released | 60.3 | 59.5 | 61.5 |
| 4B as released | 92.7 | 92.9 | 92.5 |
| D1: trained on gold answers only | 58.9 | 87.5 | 19.4 |
| D2: trained on its own right answers | 68.1 | 86.4 | 42.7 |
| D3: trained on the 4B's answers | 74.6 | 93.8 | 48.1 |

- **H1 supported:** D3 − D2 = +6.52 [5.04, 8.02]. The teacher's answers teach more than the
  student's own.
- **H2 refuted:** D3 − 4B = −18.15 [−20.02, −16.27]. Level on lookups, far behind on
  calculations, where the student sets up the right expression and gets the division wrong.

### Table 3. A calculator, and distilling with it (EXP-0016, 0017, 0018)

Test draw `manifests/test_B_exp0016.csv`, shared by the three experiments. Two-seed means for
the 0.8B arms. The calculator evaluates an expression the model writes and puts the value back
into its answer.

| Arm | All | B1 | B2 |
|---|---|---|---|
| D3: distilled 0.8B | 71.6 | 92.8 | 45.6 |
| C: D3 + calculator | 86.7 | 93.0 | 79.1 |
| K2: distilled again with calculator answers, more margins and losses | 87.4 | 91.7 | 82.2 |
| 4B, no tool | 91.3 | 91.9 | 90.7 |
| 4C: 4B + calculator, first rule set | 89.4 | 90.6 | 87.9 |
| 4I: 4B + calculator, inline rule only | 90.7 | 90.6 | 90.8 |

| Contrast | Value [97.5% interval] | Verdict | Commits |
|---|---|---|---|
| HC1: C − D3, B2 | +33.44 [30.78, 36.23] | supported | `e26d26f` / `5ea3440` |
| HC2: C − 4C, all (non-inferior within 3) | −2.63 [−4.40, −0.91] | inconclusive | same |
| HC3: gap 4B − D3 minus gap 4C − C | +17.10 [15.52, 18.72] | supported | same |
| HD1: calculator answers, values masked, B2 | +1.37 [−0.71, 3.49] | inconclusive | `b9f97cd` / `45a2899` |
| HD2: more margins and losses, B2 | +1.74 [−0.37, 3.86] | inconclusive | same |
| HD3: K2 − 4C, all (non-inferior within 3) | −1.97 [−3.66, −0.22] | inconclusive | same |
| HE1: 4I − 4C, B2 | +2.96 [1.90, 4.07] | supported | `45a2899` / `96a908e` |
| HE2: 4I − 4B, B2 (non-inferior within 1.5) | +0.15 [−0.23, 0.58] | non-inferior | same |
| Re-analysis: K2 − 4I, all / B2 | −3.3 / −8.63 [−11.14, −6.16] | secondary | `96a908e` |

The first calculator rule handed the 4B values already multiplied by 100, and it multiplied
again (EXP-0018); 4I is the fair comparator. Against it the best calculator student is 3.3
points behind overall and 8.6 behind on calculations. About 85% of what that student still gets
wrong on B2 is an expression built from the wrong numbers of the excerpt: the sequential
quarter or year to date instead of the same quarter a year earlier, the wrong row, or a loss
shown as a positive number (EXP-0016 and 0017, error tables in the registry).

### Table 4. Section R: reasoning over release tables (EXP-0059, 0076, 0077)

Test draw `manifests/test_R_exp0059.csv`. One training seed. "Flip rate": on twins of an item
whose two year headings are swapped, the share answered right among those whose base item was
answered right (818 flip twins). "Hold stability": the same answer on a rewording that keeps
the facts (1,503 hold twins).

| Arm | R [95% CI] | Flip rate | Hold stability | B test | Tokens an answer |
|---|---|---|---|---|---|
| P0: 0.8B as released | 51.8 [49.5, 54.2] | 49.3 | 67.9 | 60.3 | 366.5 |
| P2B: 2B as released | 63.4 [61.4, 65.4] | | | | 358.2 |
| T: 4B, the teacher | 82.6 [81.2, 84.0] | | | | 362.8 |
| F1: 8,000 answers only | 30.3 [28.4, 32.2] | | | 79.2 | 252.8 |
| F2-2k: 2,000 worked answers | 59.8 [57.9, 61.7] | | | 75.0 | 106.6 |
| F2-8k: 8,000 worked answers | 72.5 [70.6, 74.4] | 37.6 | 92.3 | 82.4 | 104.0 |
| H: 8,000 worked answers that name each figure's year | 78.1 [76.1, 80.1] | 82.5 | 90.0 | 81.6 | 171.6 |
| F3: H after one round of on-policy distillation | 42.7 [40.6, 44.8] | 37.6 | 81.6 | 59.8 | 350.7 |
| H, majority of 8 samples | 83.3 [81.4, 85.1] | | | | 1460.2 a item |

Each training set also holds 1,000 GSM8K problems and 1,000 B items (F2-2k: 250 each), which is
why B rises for every trained arm.

| Contrast | Value [95% interval] | Verdict | Commits |
|---|---|---|---|
| HF1: F2-8k − F1, in-family templates | +42.3 [39.6, 45.0] | supported | `69dc8d2` / `a46c6a4` |
| HF2: F2-8k − P0 on held-out templates R1.4, R1.5, and twins no worse than P0 | +15.0 [8.4, 21.7]; flip rate 11.7 worse | not supported | same |
| HF3: F2-8k − P2B | +9.1 [6.5, 11.6] | supported | same |
| F2-8k − F2-2k (descriptive) | +12.7 [10.2, 15.2] | | same |
| T − F2-8k (descriptive) | +10.2 [7.7, 12.5] | | same |
| HH1: H − F2-8k, flip rate | +44.9 [40.1, 49.6] | supported | `cd5e902` / `3eebba0` |
| HH3: H − F2-8k, R (not worse by 3) | +5.6 [3.1, 8.2] | supported | same |
| HF2 again, for H: H − P0 held-out | +14.9 [8.3, 21.3]; twins pass | holds | same |
| HF4a: F3 − H, R | −35.4 [−38.2, −32.6] | not supported | `0a97936` (fix `02cb9b7`) / `3eebba0` |
| HF4b: F3 − H, B test | −21.8 [−23.7, −19.9] | not supported | same |
| HM: majority of 8 − greedy, H | +5.2 [3.0, 7.3] | supported | same |
| H majority of 8 − T greedy (descriptive) | +0.7 [−1.6, 2.9] | no difference found | same |

How the heading habit was found: after EXP-0059, a count-only readout (EXP-0072) showed F2-8k
keeping its answer when only the headings were swapped, and diagnostics (EXP-0074) showed the
teacher's worked answers named the years on margin items only, while column position predicts
the period in 98% of training excerpts. The fix (EXP-0076) changed the teacher's instruction
and added a check that each figure is written with the year of its heading.

### Table 5. What training costs: section A, 100 items a source (EXP-0059, 0076)

| Arm | FinQA | CFA-Easy | FinanceIQ |
|---|---|---|---|
| P0: 0.8B as released | 38.0 | 36.0 | 27.0 |
| F2-8k | 29.0 | 21.0 | 30.0 |
| H | 23.0 | 31.0 | 24.0 |

A difference under about 13 points is within noise at 100 items. FinQA, which needs arithmetic
on a passage, falls for every trained arm in every experiment.

## 3. What it does not show

- **One training seed on section R.** The intervals cover companies, not training runs. On B,
  two seeds of the same arm differed by up to 12 points (EXP-0014's D1: 52.8 and 65.0).
- **The heading fix is two changes at once:** the teacher's instruction and the check that
  selects chains. Which one did the work is not known. H also loses 21 points on template R1.6
  and 10 on R1.9 against F2-8k, not explained (`results/exp0076_heading_fix.json`, by template).
- **On-policy distillation is not shown to fail in general.** One round, one learning rate, and
  a teacher that scored the student's samples without the instruction it wrote H's training
  answers under. The likely reading, not tested: the loss pulled the student back to the 4B's
  long default style, which it cannot carry out.
- **The majority of 8 is level with the 4B only in score.** It costs about 1,460 generated
  tokens an item against the 4B's 363; no equivalence margin was registered.
- **Section A is small** (100 items a source) and its losses are seen, not measured precisely.
- **Not done from the original plan** (`docs/plans/2026-11-15_substudy_s1_plan.md`): structured
  pruning of a dense model (S1-d) and expert pruning of a mixture-of-experts model (S1-e), both
  deferred by the re-plan of 2026-11-26; three seeds per trained arm. The 9B → 4B pair was
  dropped because the 4B matched the 9B (Table 1).
- **Only one family, one size pair and one domain.** Qwen3.5 0.8B and 4B, US earnings releases
  in English, tables as rendered to text from the filings.
- **The exam is the project's own.** Gold for B comes from the release's table checked against
  the XBRL value as first filed; gold for R from rules over the same tables. Items where the two
  sources disagree were dropped and counted (EXP-0005, 0010, 0053).

## 4. Reproduce

1. **Hardware.** Mac mini, Apple M6, 32 GB unified memory, an external drive for data and
   checkpoints. Peak memory: training the 0.8B in full precision 7.4 to 8.7 GiB, on-policy
   distillation with the 4B loaded 9.7 GiB, the 4B at inference about 5 GiB.
2. **Environment.** `conda create -n py313 python=3.13` then `pip install -r
   reports/2026-12_s1-compression/requirements.txt`. MLX needs Apple silicon. The EDGAR steps
   use a separate env with `edgartools==5.62.1`.
3. **Data.** All inputs are public SEC EDGAR filings: the bulk submissions archive of
   2026-11-12, the XBRL company facts archive of 2026-11-14, and the press-release exhibits
   (EX-99.1) of 8-K filings with Item 2.02. Set your own contact string in `EDGAR_IDENTITY`
   (SEC policy) before any fetch. The manifests list each test item by `accession`; after
   rebuilding the items, compare `excerpt_sha256` to check you have the same text, and
   `manifests/test_draws.json` gives a hash of each draw's sorted ids.
4. **Models** (`manifests/models.json`): Qwen/Qwen3.5-0.8B at `2fc06364…` (the student, trained
   in bf16), mlx-community/Qwen3.5-4B-MLX-4bit at `32f3e8ec…` (the teacher),
   mlx-community/Qwen3.5-2B-MLX-4bit at `93760be4…` (size reference). GSM8K (MIT licence)
   supplies the math share of the training data.
5. **Commands, in order.** Each script's docstring lists its steps; most have a `queue` step that
   runs them in the registered order. Prefix each with
   `conda run --no-capture-output -n py313 python research/experiments/` (EDGAR steps: `-n nlab`).
   1. `exp0004_company_split.py`: the company split (train, development, test).
   2. `exp0005_earnings_exam.py build`, fixed forward by `exp0008_…` and `exp0010_earnings_exam_v0_2.py`: EarningsExam v0.2.
   3. `exp0011_s1b_headroom_v0_2.py`: Table 1, 4 to 6 hours.
   4. `exp0014_s1c_distillation.py`: Table 2, about 2 days (labels, six training runs, test).
   5. `exp0016_s1c_calculator.py queue`, `exp0017_s1c_calc_distillation.py`, `exp0018_s1c_calculator_inline.py`: Table 3, about 11, 27 and 5 hours.
   6. `exp0053_s1r_build_v1.py build`: section R v1.
   7. `exp0052_s1f_release_pull.py fetch` (nlab), `exp0054_s1f_sheets.py run`, `exp0055_s1f_items.py build`: the data factory's 39,487 training-company releases and its items.
   8. `exp0059_s1f_main.py queue`: F1, F2-2k, F2-8k and the references, 69.5 hours.
   9. `exp0076_s1f_heading_fix.py queue`: H, about 39 hours.
   10. `exp0077_s1f_f3_onpolicy.py queue`: F3 and the majority of 8, 17.6 hours.
   11. `s1_report.py build` then `s1_report.py check`: this folder's `results/` and `manifests/`.
6. **Checks.** `results/sources.json` holds the SHA-256 of each aggregate file the tables come
   from. Greedy decoding with MLX is deterministic on one machine: EXP-0018 reproduced 50 of 50
   development answers character for character. Training on other hardware will not give the
   same weights; expect test scores within a few points, and B seeds that differ by several.
7. **What cannot be reproduced from the repository alone.** The items' questions and gold
   answers are not published, so that they do not become training data (roadmap decision 8);
   the scripts rebuild them from the public filings. The release text is public but is not
   copied here. Checkpoints (about 1.9 GB each) and model answers stay on the drive. A reader can
   check the draws by `ids_sha256`, the excerpts by `excerpt_sha256`, and ask for the answer
   files.

## 5. Links

- Plans: `docs/plans/2026-11-15_substudy_s1_plan.md` (frozen 2026-11-15),
  `research/design/s1_finance_distillation_replan.md` (2026-11-26),
  `research/design/s1_reasoning_exam.md`, `research/design/s1_heading_reading_fix.md`.
- Registry entries (`research/registry/experiment_registry.md`): EXP-0004 to 0019, 0050 to 0059,
  0070 to 0077.
- Changelog entries of 2026-11-15 to 2026-12-07 marked S1 (`research/registry/changelog.md`).
