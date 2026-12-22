# Sub-study S3: stage summary, December 2026

Status: written 2026-12-22 after the owner's word ("都做", 2026-12-22), given to this summary and to drafting EXP-0119. S3 is not finished: the plan
(`substudy_s3_probabilistic_forecasting.md`, draft v1.11) is not frozen as a whole, though two confirmatory tests in it were frozen, run and scored. This stage summary covers the work
to 2026-12-14 (EXP-0118); it is not a report under `reports/`. Claim types follow AGENTS.md rule 10: **[finding]** from a registered experiment, **[fact]**, **[judgement]**,
**[open]**.

*Added later on 2026-12-22:* EXP-0119 was approved by the owner ("好的") and run the same day; its result is in §3 and §4.

## 1. The question

The brief (received 2026-11-27, `docs/proposal/s3_v0.1.md`) asks whether an LLM works as a probabilistic information processor. On 2026-12-01 the owner restated the aim by voice note,
as transcribed: "我们这不是在 S 瑞吗？我们想去看它能不能够很好的预测系，呃，并且给出 P 的解释。" Read as two halves: does the model forecast well, and can it explain its probability P. The second half is not in the
brief; it was taken in as a question of S3 (plan §16, decision 10). The model is Claude Opus 5.5 only ("使用opus模型", 2026-11-29), called headless through the subscription with no API key
("不使用api key 使用claude进行", 2026-11-29), one fresh process per item and no tool. Most of S3 runs in generated worlds with an exact reference; the rest on S2's real earnings releases.

## 2. What was found

**Generated worlds where the item states its universe (S3-a, 2026-11-29 and 30; EXP-0083, 0085)**

1. **Where the answer is a calculation from stated numbers or tallies, the model is exact** at the default effort. At Level 1, 239 of 240 probability replies are the posterior to four
   decimals (EXP-0083); the provenance form and partial copies are at the ceiling too (EXP-0085). At Level 2, universe stated and record as tallies, 105 of 108 replies are within 0.02
   log-odds of the reference (EXP-0085). **[finding]**
2. **The errors there are lapses, few and large:** a step left out, a factor lost. They come in 17% of replies at `--effort low`, 15% when the record is a table to count, and 3% at the
   default effort with tallies (EXP-0085). **[finding]**
3. **What the item leaves unsaid, the model fills by indifference:** even odds that a source is a dud, where the universe has 0.78; mean distance from the reference 0.197 log-odds
   (EXP-0085). **[finding]**

**Explaining P (EXP-0087, 2026-12-01, and what followed)**

4. **On generated items the account computes to the answer and holds its faults.** Asked for a ledger that code can check (the prior, and each source's probabilities under the two
   outcomes), the model's ledger computes to its answer in 330 of 330 replies; 319 are sound, and the other 11 are wrong answers whose ledger holds the faulty line. Asking costs about
   a quarter more tokens; at effort low it cuts replies off by more than 0.02 from 18 of 108 to 5 of 108 (EXP-0087). **[finding]**
5. **It names what it assumed.** Every ledger on the open items names a dud prior of 0.50, and that number gives the answers of calls not asked for it (52 of 54 of EXP-0085's). In free
   words 26 of 27 name it, and ten mark it as an assumption (EXP-0087). **[finding]**
6. **With rates given in words, the arithmetic stays exact and the noise moves into judgement.** The ledger shows the number taken for each word, and that number changes from call to
   call: the probability-only answer matches the ledger call's table on 28 of 48 items (EXP-0103, 0104). **[finding]**
7. **On real releases the account describes the judgement; it is not its arithmetic.** On S2's clean quarter (172 releases) a ledger in place of A1's rationale changes neither the
   forecast nor its accuracy (-0.001 [-0.008, +0.006] in readout on revenue). It lands within 5 points of the answer in 53 to 70% of ledgers, and the ledgers lean further than the
   answers. Computing the answer from the ledger buys no accuracy (EXP-0088). **[finding]** That an account is how the answer was reached is shown nowhere. **[open]**

**Further measurements, 2026-12-03 to 2026-12-10 (EXP-0100 to 0109, 0111 to 0115)**

8. **For stated facts, form does not matter.** Twelve views, declared and undeclared cues, and about 5,000 tokens of neutral text leave an exact answer exact: largest error 0.0012
   log-odds in every view (EXP-0100); 239 of 240 replies exact with undeclared cues (EXP-0107); 168 of 168 in long documents (EXP-0109). **[finding]**
9. **Where the default costs something that only information can repair, solved cases teach it.** In a universe with two types of source the model is the default reader code predicted
   when told nothing (52 of 54) and exact when told (52 of 54) (EXP-0102). Twenty solved past worlds remove 91% of the gap (code: 98%); the same worlds with the types dealt again teach
   nothing (EXP-0105). **[finding]**
10. **It can write itself a lesson that carries, and it writes lucky lessons in the same voice.** A note of at most 120 words removes 79% of the gap, 83% on twelve fresh pools, at
    under a third of the tokens (EXP-0106, 0108). From worlds with nothing to learn 16 of 24 notes claimed a difference; a guard in the prompt cut that to 4 of 24 and seems to blunt
    true lessons; a check by code kept every true note and dropped every lucky one (EXP-0108). **[finding]**
11. **The brief's loop adds nothing beyond a plain read.** Once round on five worlds it teaches no more than an equally careful look (-0.001 [-0.045, +0.043], EXP-0111). In a universe
    built so that only outcomes teach (EXP-0113), the loop beats the careful look (-0.141 [-0.249, -0.034]) and not a plain read of the same cases (-0.014 [-0.177, +0.149]); with every
    outcome turned the answers move +0.870 [+0.608, +1.131] beyond what two samples differ by (EXP-0115). **[finding]**

**Two confirmatory tests of learning at inference time (Experiment 03)**

12. **EXP-0110, frozen by the owner on 2026-12-08 ("冻结 可以 好的"), 1,116 calls: all eight verdicts are supported.** On new draws, in two held-out finance stories and with the regularity
    reversed, 20 solved cases beat none (-0.405 [-0.463, -0.346]) and beat the same cases with the types dealt again (-0.414 [-0.472, -0.357]). The model's own note beats none (-0.265
    [-0.333, -0.197]) and loses something against the cases (+0.140 [+0.099, +0.181]). A separate verdict drops 19 of 23 lucky claims and keeps 34 of 36 true notes, and does not
    improve the forecasts. **[finding]**
13. **EXP-0116, "where only outcomes teach", frozen by the owner on 2026-12-11 ("好的"), 1,296 calls: all ten verdicts are supported.** Over 162 items, E less D -0.706 [-0.841, -0.571],
    E less X -1.272 [-1.471, -1.074], G less D -0.437 [-0.548, -0.327], G less GX -1.054 [-1.230, -0.877]. The cases remove 84% of the face reader's loss (D: 5%); with every outcome
    turned the model is worse than with none (-125%) and worse than code given the same turned cases (-85%). With the true outcomes it beats code (-0.226 [-0.296, -0.156]).
    **[finding]**
14. **Its note and its ledger carry what it learned (EXP-0116).** The note removes 71% of the loss with no case in sight and keeps more than half of what the cases teach, shown over
    the three strata together and in none alone. Under the cases and the note, 44 to 53 of 54 ledgers a stratum are sound and name the informative type above the void one; after turned
    outcomes almost never (3 of 324). **[finding]**

**Real releases (EXP-0047's A1 forecasts; EXP-0088, 0089, 0118)**

15. **The weak part of the real forecast is its level.** On S2's clean quarter A1's probabilities are too low and too near one half: its stated base rates and mean forecast are below
    the share of yes on every question. A recalibration lowers Brier by 0.012, 0.009, 0.009 and 0.007 by leave-one-out, where the mean of A1's two runs gains 0.0004 to 0.0007
    (EXP-0088, exploratory). On the October and November releases yes and its complement are off one by 0.089, 0.102, 0.110 and 0.121 on average; on operating margin and net income the
    sum is below one (-0.079 [-0.120, -0.043]; -0.084 [-0.122, -0.049]) (EXP-0089). **[finding]** Whether the level is a view or a habit of answering is open. **[open]**
16. **The prospective forecasts are sealed:** 404 on the 172 releases S2 sealed (a second sample, the forecast with its ledger, the complement on 60), with maps and seven predictions
    fixed before any outcome; the manifest was pushed on 2026-12-07 on the owner's word ("好的，继续做吧") (EXP-0089). **[fact]**
17. **Given its own real track record, the model does not move its answers the way the record says (EXP-0118, 344 calls, 2026-12-14).** Each of the 172 releases was asked with the
    other half's 86 A1 forecasts and what happened. Along the direction of code's recalibration (code: 0.83 in log-odds) it moves -0.024 [-0.050, +0.001]. Its answers move 0.035 to
    0.039 from D's on average, about what two runs of A1 differ by (0.030 to 0.037). Its level stays low (revenue 0.41 against a record whose share of yes is 0.50 to 0.51), and its
    ledgers' base rates do not change (0.443, 0.500, 0.526, 0.556 against 0.445, 0.503, 0.520, 0.557). **[finding]**
18. **The record is read, in one direction only.** With every outcome turned the answers fall and score worse: TX less T +0.0078 Brier [+0.0027, +0.0127]; net income 0.568 against
    0.606. A record that says yes came rarely lowers its answers; one that says yes came more often than it said does not raise them. Code's recalibration from the same record less D
    is -0.008 Brier [-0.019, +0.003], within what 172 releases can show; T less D is -0.002 [-0.007, +0.003] (EXP-0118). **[finding]**

**Measurement**

19. **Effort is set on the command line; the default is medium.** A definition's effort line does nothing in a headless call; the `--effort` flag does: output tokens a call 457 at low,
    596 at medium, 690 at high, 2,928 at max, and 593 and 615 with no flag (EXP-0085). S2's headless calls ran at medium, not the `high` their definitions name. EXP-0083, 0088, 0089,
    0110, 0116 and 0118 record every reply as Claude Opus 5.5, with its canary and no tool use. **[fact]**
20. **Cost and pace.** To 2026-12-10 S3 made 6,873 calls and used 40.3 million tokens ($431 at list price; plan §13); by 2026-12-14, 8,513 calls and 53.3 million tokens (roadmap). The
    account's 5-hour limit sets the pace (plan §13). **[fact]**

## 3. Where this leaves the question

- **Forecasts well, in generated worlds:** exact where the information is stated or countable, whatever its form; where it is not, a default that experience replaces. The model learns
  from solved cases and from outcomes alone, near code's level with 20 cases (EXP-0110: 91% against 97%) or above it (EXP-0116). **[finding]**
- **Explains P:** exactly where P is a calculation, including the number it took for a word and the assumption it made or learned (EXP-0087, 0104, 0116); loosely where P is a
  judgement, as on real releases (EXP-0088, 0089). **[finding]**
- **The coherent story so far:** in a generated world both halves of the owner's question get a yes (one model, one universe, one strong lesson, none carried to another universe): the
  model learns from outcomes; on real questions it does not learn from its own raw record; correcting the level bias is code's job for now, which EXP-0089 already seals as a map.
  **[judgement]**
- **Why it does not learn from its real record:** both accounts hold in part. Shown its record counted by code, the model moves its answers +0.070 [+0.044, +0.095] in
  log-odds along code's recalibration (8.5% of code's 0.82), upward only and on two of four questions, and its stated base rates move 0.64 points [+0.42, +0.85] toward the
  record; S less N -0.005 Brier [-0.010, -0.001] (EXP-0119). So part of EXP-0118's null lay in reading raw rows, and the rest is that its view of the company outweighs a
  calibration it has been told. **[finding]**
- **Whether anything learned in generated worlds carries to real questions** only the prospective track can say, and one quarter of 172 releases detects a Brier difference of about
  0.025 (plan §10, §18 question 1). **[open]**

## 4. What is paused, what is running, what resumes

- **Running:** nothing; the last S3 model calls were EXP-0150's, on 2026-12-22, read at sealing (both readings met,
  +0.073 along EXP-0089's map, 8.5% of it) and sealed the same day; scored about March 2027. **[fact]**
- **Resumes about March 2027:** EXP-0089 is scored once, when the labels exist (the first filings of the December 2026 quarter, in a snapshot of about March 2027). Its seven
  predictions include the recalibration map; it is the first test of both halves on outcomes that did not exist when the forecasts were made.
- **Waiting on the owner's word:** ForecastBench's files were pulled on 2026-12-12 (EXP-0117; 1.58 GB on the drive, no model call). A packet that shows a series' history needs a
  further pull of those series (FRED, ACLED, yfinance, SerpApi), and ACLED has terms of its own (rule 17).
- **Run 2026-12-22:** EXP-0119, the track record summarised by code as a stated calibration, 344 calls, 6.0 million tokens, $54 (§3). Open for the owner: an S arm sealed on
  EXP-0089's releases with all 172 of these as its record, about 172 calls, before 2027-01-10 (plan §16, decision 16).
- **Later, each behind its gate:** Experiment 01 on lapses and their repairs (two repairs measured, EXP-0085, 0087); Experiment 02 at Level 2 and on text a model wrote; the RQ4 probe
  of acquiring information (Phase 4, gated on Experiment 01); Level 3; open-weight models (decision 6).
- **Open for the owner:** the freeze of the plan as a whole and what stays held out (families F5 to F7; decisions 1 and 7); how much of the allowance S3 may take (decision 2); the
  further ForecastBench pull. (The sealed S arm on EXP-0089's releases is done: EXP-0150.) **[open]**
