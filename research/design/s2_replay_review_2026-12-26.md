# Sub-study S2: review of replay methods, December 2026

Status: written 2026-12-27 for the owner, who asked on 2026-12-26: "Review一下 还有没有其他好的方法 深度研究探索 直到找到不错的replay". Written by Claude Fable 5.2 from the
registry, the score files on the drive and three literature streams commissioned for it (16a to 16c). Five experiments were registered and run for it (EXP-0141 to
EXP-0145; 2,202 model calls, on models and data already approved). Claim types: **[finding]** from a registered experiment, **[fact]** checked for this note,
**[literature]** as the streams report it, **[judgement]**, **[open]**.

## 1. Where the question stood on 2026-12-26

The owner's aim (2026-11-18): history should help a frontier PM learn and iterate, without looking ahead. Before this review **[finding]**:

- **Blinding is closed.** No design removes the revenue leak of a large company while keeping the signal (waves 1 to 3; stage summary §2.4).
- **The model does not learn from replay at the sizes tried.** A playbook from raw old cases added nothing (EXP-0137). One learnt by Opus 4.8 on quarters it cannot
  remember added nothing either (EXP-0140). Rules written over aggregates match a logistic regression and do not beat it (EXP-0136). In S3 the model barely moved
  when shown its own track record or told its calibration (EXP-0118, 0119).
- **The leak is on revenue.** On matched companies the open text leaks 0.09 on revenue and no measurable amount on gross margin and net income (EXP-0138).
- **The only clean error signal was one quarter:** 197 episodes of July and August 2026.

So the review asked a narrower question than "how to blind": **who can learn from old episodes, and which old episodes are clean for whom?**

## 2. What was looked at

**Literature [literature]** (streams 16a to 16c, 34 rows merged; most triaged rows rest on abstracts):

- Nothing published hides a large company and keeps the numbers a fundamentals call needs (16c).
- A second stage fitted by code on an LLM's forecasts gives small gains in calibration and none in direction (16a). Nobody has studied one fitted on forecasts that
  memory inflates.
- One remedy S2 had not used: measure the leak against a model that cannot remember, as a difference in differences across model and window
  (`zhang-2026-temporal-leakage-adjusted-scores`). A plain before-and-after gap showed 0.04 to 0.06 on questions no model could have memorised.
- Nobody has tested whether the effect of an input or a scaffold carries from one commercial model generation to the next (16b). Within one lineage prompt effects
  rank-correlate at 0.18 to 0.44.
- Synthetic worlds and counterfactual outcomes have no evidence of transfer to real post-cutoff cases (16c).

**Candidate methods, as judged before any run [judgement]:**

| Method | What it would give | Prior | Cost | Outcome |
|---|---|---|---|---|
| Code learns the PM's calibration from raw replay | Better probabilities on clean episodes | Medium: S3 found the PM too near one half | No call | EXP-0141, §3.1 |
| The quarter that straddles the cutoff | A second clean quarter for any new model, from its first day | Medium | Part of EXP-0142, EXP-0144 | §3.3 |
| Calibration learnt on that quarter | The revenue lesson EXP-0141 could not show | Medium | No call | EXP-0143, §3.4 |
| The older model as a stand-in ground | About 450 episodes on which inputs and scaffolds can be screened | Low to medium (16b) | Part of EXP-0142 | §3.2 |
| The older model as a clean control | A leak measured without the plain gap's offsets | Medium | Part of EXP-0142, EXP-0144, EXP-0145 | §3.3 |
| Stacking the PM with the code baseline | Direction | Low: EXP-0036's average did not beat A1 | No call | Tried inside EXP-0141: no gain |
| A model fitted on LLM-extracted features | Direction | Low: the brief already loses signal; next-quarter revenue guidance is in about 6% of releases | Calls | Not run |
| Composite companies, altered figures | Old text without recognition | Low: recall is exact, and the call follows altered figures yet still leaks (EXP-0129, 0132) | Calls | Not run again |
| Synthetic worlds, counterfactual outcomes | Unlimited practice | Low: no transfer shown (16c) | Calls | Not run |
| Closed-book subtraction by repeated samples | A per-episode correction | Unknown: untested anywhere; EXP-0134 could not test it at 60 episodes | Several samples a call | Not run |
| A faster proxy target (analyst revisions) | Feedback in days | Unknown | A data pull, which needs the owner's word | Not run |

## 3. What was run and found

### 3.1 Code can learn the PM's calibration from raw replay (EXP-0141, no call) **[finding]**

A map from the PM's probability to the outcome, fitted by code on its forecasts for old releases and applied to its forecasts on clean ones of the same 111 companies:

| Label | Brier, raw | With the old-fit map | Change (90%) |
|---|---|---|---|
| Revenue | 0.168 | 0.155 | -0.013 (-0.027 to +0.001), no gain shown |
| Gross margin | 0.126 | 0.092 | -0.034 (-0.056 to -0.009) |
| Operating margin | 0.135 | 0.128 | -0.007 (-0.025 to +0.013), no gain shown |
| Net income | 0.130 | 0.109 | -0.021 (-0.033 to -0.009) |
| Three earnings-side labels pooled | | | -0.020 (-0.032 to -0.007) |

- The PM's probabilities sit too near one half, and the map stretches them. It is a lesson about confidence: accuracy moves by 0 to 3.5 points.
- It did not repeat on EXP-0036's smaller old set (60 episodes), and adding the code baseline to the map added nothing.
- Maps fitted on old releases are too steep (slopes 1.9 to 3.2 against 1.6 to 2.4 on clean episodes): memory makes the old forecasts look sharper than they are.

### 3.2 The older model can stand in for the PM when inputs are compared (EXP-0142, Part 1) **[finding]**

Claude Opus 4.8 (cutoff January 2026) answered, word for word, prompts Opus 5.5 had answered on the clean quarter. Three contrasts by four labels:

| Contrast | Opus 4.8 | Opus 5.5 |
|---|---|---|
| The release over the company's name alone | +0.08 to +0.11 | +0.08 to +0.13 |
| Code-stated facts added | 0.00 to +0.04 | +0.01 to +0.03 |
| The brief in place of the release | -0.02 to -0.06 | -0.04 to -0.09 |

- Over the 12 contrast-labels the rank correlation is 0.97 (0.94 to 0.99). All ten that are decided on Opus 5.5 have the same sign on Opus 4.8.
- **Opus 4.8's effects run at about 0.8 of Opus 5.5's** (slope 0.83, 0.74 to 0.90). It understates what the brief costs by 0.02 to 0.04 on every label.
- Level: Opus 4.8 reads 0.04 to 0.06 below Opus 5.5 and sits nearer one half. Their probabilities correlate at 0.86 to 0.95 episode by episode.
- Opus 5.5 gave the same A1 readout as on 2026-11-22 within 0.004: no drift in five weeks.
- **A fourth contrast is a caution** (EXP-0144): the reader form adds +0.024 to Opus 4.8's revenue readout where it has something to add, and nothing to Opus 5.5's
  (difference +0.028, 0.004 to 0.052). An aid to reading can help the older model where the newer needs none. Every loss of information seen on the stand-in
  carried to the PM; a gain seen there has to be confirmed on the PM.
- **Limit [judgement]:** the three contrasts lie far apart, which alone gives a high rank correlation, and all change what the model is shown. None changes how it
  is asked to reason, where the literature expects worse transfer (16b). The stand-in is shown for input screening, not for scaffolds.

### 3.3 For the PM itself, releases of April to June 2026 are clean and those of February and March nearly (EXP-0142 Part 2, EXP-0144, EXP-0145) **[finding]**

The gap between the two models on the clean quarter (W2) is what the gap is with no memory on either side. The same gap on earlier windows, minus W2's, is the leak:

| Label | February and March releases (outcome filed before the PM's cutoff) | April to June releases (outcome filed after it) | Both |
|---|---|---|---|
| Revenue | -0.004 (-0.026 to +0.019) | +0.014 (-0.006 to +0.034) | +0.007 (-0.011 to +0.024) |
| Gross margin | -0.026 (-0.050 to -0.001) | -0.015 (-0.034 to +0.003) | -0.020 (-0.037 to -0.003) |
| Operating margin | -0.003 (-0.026 to +0.021) | -0.002 (-0.020 to +0.016) | -0.003 (-0.020 to +0.015) |
| Net income | -0.013 (-0.036 to +0.012) | +0.001 (-0.019 to +0.021) | -0.004 (-0.022 to +0.013) |

- **No label shows a leak on either window** (EXP-0144, one prompt build on all three windows; 101, 150 and 197 episodes of the same 190 companies). Releases of
  2019 to 2025 leak 0.09 on revenue on EXP-0138's plain gap, a different yardstick.
- **February and March were predicted to leak on revenue and do not.** Their outcomes were filed before the PM's cutoff. The second table below says why.
- **The first reading was different, and why.** EXP-0142 read revenue on April to June at +0.023 (0.003 to 0.043), "leaks". It set windows asked without the reader
  form against a clean quarter asked with it. The form helps Opus 4.8 on revenue (+0.024 where it has something to add) and not Opus 5.5, which narrowed the clean
  quarter's gap. EXP-0144 asked the 65 clean episodes whose prompt the form changes again without it. By the rule registered before that run, the quarter counts as
  clean for revenue, with 0.043 quoted as the bound.
- **The yardstick is steady only to about 0.02.** On gross margin the gap between the models is narrower in the earlier windows by that much. So it rules out leaks
  of about 0.03 and more, not smaller ones.
- **The PM's episodes without a measured leak on these companies go from 197 to 448.**

The same gap without the release (EXP-0145: company, ticker and quarter only, both models) measures what is held in memory:

| Label | February and March releases | April to June releases |
|---|---|---|
| Revenue | +0.044 (+0.019 to +0.070), remembers | +0.017 (-0.002 to +0.035), no memory found |
| Gross margin | +0.042 (+0.007 to +0.078), remembers | +0.008 (-0.018 to +0.033), no memory found |
| Operating margin | +0.035 (+0.009 to +0.061), remembers | +0.013 (-0.006 to +0.034), no memory found |
| Net income | +0.016 (-0.011 to +0.042), no memory found | +0.007 (-0.014 to +0.028), no memory found |

- **April to June: nothing measurable is held.** That quarter is clean with the release and without it, and for a reason that holds for any model: its outcomes
  were filed after the cutoff. It adds 150 clean episodes to the 197.
- **February and March: a little is held,** a fifth to a quarter of what the model holds of 2019 to 2025 (+0.13 to +0.22 on EXP-0138's plain gap). With the release
  in front of it the PM does not measurably use it. In the proportion seen on old releases the leak would be about 0.02 on revenue, which sits at the upper end of
  the interval above. So these 101 episodes are a ground for trying things on, not for confirming them.

### 3.4 Calibration learnt where nothing is remembered carries to the clean quarter (EXP-0143, no call) **[finding]**

Maps fitted on forecasts for the February to June windows, applied to the same model's forecasts on the clean quarter:

| Lesson | Earnings-side labels pooled, Brier change (90%) | Revenue |
|---|---|---|
| Opus 5.5, April to June releases (outcome after its cutoff) | -0.010 (-0.016 to -0.005) | -0.008 (-0.030 to +0.015), no gain shown |
| Opus 5.5, February to June releases | -0.010 (-0.015 to -0.005) | -0.008 (-0.031 to +0.014), no gain shown |
| Opus 4.8, February to June, on its own clean-quarter forecasts | -0.013 (-0.019 to -0.007) | -0.001 (-0.019 to +0.017), no gain shown |
| Opus 4.8's map applied to Opus 5.5's forecasts | -0.010 (-0.016 to -0.004) | -0.015 (-0.030 to +0.001), no gain shown |

- On the earnings-side labels every lesson carries, by about 0.010 of a raw Brier of 0.14, and none is worse than a map fitted on the clean quarter itself.
- **The older model's map helps the PM as much as the PM's own.** This was predicted not to hold. Both models are too near one half in the same way.
- **Revenue: no map shows a gain**, the clean quarter's own included. There the PM is off in level, not in spread: it gave acceleration 0.41 to 0.49 on average in
  quarters where 0.53 to 0.67 of companies accelerated, and a level carried from one quarter to the next is a bet on the base rate.
- A third set of frozen maps (fitted on 251 episodes of February to June 2026) is registered for the sealed forecasts of EXP-0048, beside EXP-0141's and S3's.

## 4. A replay that works on this evidence **[judgement, built on the findings above]**

The review's answer is not one method. It is four grounds, each clean for a different learner, and a fixed order of use:

| Ground | Releases | On the drive now (500 largest) | Clean for | Use | Evidence |
|---|---|---|---|---|---|
| A | 2019 to 2025 | thousands | nobody | Code fits calibration, earnings-side labels only; its maps come out too steep | EXP-0138, 0141 |
| B | February to August 2026 | about 890 | Opus 4.8 | Screening inputs: sign and rough size | EXP-0139, 0142 Part 1 |
| C1 | April to June 2026 | about 356 (150 used) | Opus 5.5: the outcome postdates its cutoff; checked with and without the release | The PM's own ground; code fits calibration | EXP-0142 to 0145 |
| C2 | February and March 2026 | about 274 (101 used) | Nobody by construction: a little is held, no leak is measured | Extra episodes for trying things on; code fits calibration | EXP-0143 to 0145 |
| D | From July 2026 | about 260 (197 used), plus 172 sealed | Opus 5.5 by construction | Confirmation only | EXP-0036, 0048 |

Counts are releases with text on the drive, training and development side, before the filter for length and earnings words; no pull is needed for them.

1. **Screen on B.** A candidate input is tried on Opus 4.8. Drop what loses readout there. Keep what gains 0.03 or more; do not rank close candidates there.
2. **Check on C.** The survivors are tried on Opus 5.5 on April to June 2026, with February and March as extra episodes. Revenue readings there may carry a tilt
   of up to about 0.04.
3. **Confirm on D,** once, with the contrast registered in advance.
4. **Calibrate by code.** Fit the map on C (and on A for the earnings-side labels), apply it to the PM's forecasts, keep the PM's direction.
5. **Seal prospectively** each quarter. March 2027 scores three frozen sets of maps and the PM's clean skill on a second quarter.

**What it buys.** Before this review the PM had 197 clean episodes. C1 adds 150 on the same companies. Grounds B and C hold about 890 and 630 episodes on the
drive with no new pull, on which a candidate can be tried before any clean episode is spent. Calibration by code takes about 0.010 to 0.020 off a Brier of 0.13 to 0.14 on the earnings-side labels.

**What carries to the next model [judgement].** Each new model brings its predecessor as stand-in and control, and the quarter that straddles its cutoff as
ground C1, from its first day; C2 has to be measured each time (EXP-0145 is the cheap check). Opus 5.6 (cutoff October 2026 by the vendor's page, read
2026-12-26) would have Opus 5.5 in that role for July to October 2026.

## 5. What this does not give

- **No lesson about direction.** Nothing here raises accuracy. History improves the PM's confidence through code, and widens the ground on which inputs are tested.
  The PM's edge still comes from reading the current release (stage summary §3). **[finding + judgement]**
- **No calibration lesson on revenue,** the label S2 began with. **[finding]**
- **The stand-in is shown for three input contrasts,** on one pair of models and one quarter, and a fourth shows where it misleads. Reasoning scaffolds are untested. **[fact]**
- **Ground C rests on an assumption:** that the gap between the models would be the same across windows without memory. It holds to about 0.02 (gross margin
  drifts by that much), so a leak below about 0.03 is not excluded, and revenue on April to June had one reading of two above 0. **[fact]**
- **February and March 2026 are not clean by construction.** The PM holds a little of their outcomes and does not measurably use it with the release in front
  of it; a leak of about 0.02 on revenue is not excluded, and another model may use what it holds. **[finding]**
- One sample a call, 190 companies, readout as the yardstick (not a proper score). **[fact]**

## 6. Open for the owner

1. **Test the stand-in on a known gain.** Every contrast so far that carried was a loss of information or a large change. The call transcript is a gain already
   measured on the PM: +0.037 on revenue readout (0.025 to 0.050) on 171 clean episodes (EXP-0047). Asked of Opus 4.8 with the stored prompts it costs 171 long
   calls and no pull. If Opus 4.8 shows the gain, screening on ground B is shown for gains as well as losses.
2. **Use the replay for a new question:** a candidate input or scaffold not yet tried on the clean quarter, screened on B, checked on C, confirmed on D. Which
   candidate is the owner's choice; one that needs new text is a pull and so the owner's word.
3. **Widen C and D to all 630 and 260 episodes on the drive** (no pull; up to about 900 calls for A1 on both models). It narrows the intervals of §3.3 by about a quarter.
4. **Opus 5.6 as PM.** Not called here. If the PM moves to it, the releases of S2's clean quarter (July and August 2026) fall before its cutoff, so that quarter
   becomes its ground C to be checked, the sealed October and November releases stay clean, and Opus 5.5 becomes the control.
5. **The S2 report** (`reports/2026-12_s2-replay/`) predates EXP-0141 to 0145. A dated addendum can carry them; the report itself is not edited.

My recommendation **[judgement]**: 1, then 2. Point 1 is cheap and settles the one doubt EXP-0144 raised about the stand-in. The name-only probe this list first
held was run (EXP-0145), being cheap and within the leave given.

## 7. Where the numbers are

Every number above is in the registry entries EXP-0141 to EXP-0145 (`research/registry/experiment_registry.md`), which were written from the score files
`s2/exp0141/` to `s2/exp0145/score.json` on the drive. Scripts: `research/experiments/exp0141_s2_code_lessons.py`, `exp0142_s2_vintage_ground.py`,
`exp0143_s2_straddle_lessons.py`, `exp0144_s2_matched_control.py`, `exp0145_s2_memory_dose.py`. Literature: `research/literature/streams/16a_code_second_stage.md`, `16b_vintage_replay.md`,
`16c_replay_methods_update.md`. Each experiment was registered and pushed before its calls were made or its replies read.
