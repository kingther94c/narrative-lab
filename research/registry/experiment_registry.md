# Experiment registry

Newest first. Every experiment is a script in `research/experiments/`, an entry here, and data that
can be regenerated. Numbers run by sub-study, `S1-E001` and on (owner, 2027-01-01); the older
`EXP-NNNN` stay valid as aliases (`experiment_ids.md`).

## Entry format

```
## SN-ENNN — <title> (YYYY-MM-DD)

### PRE-REGISTRATION
- **Status:** not yet run. Committed before the run.
- **Claim under test:**
- **Why the answer is not obvious:**
- **Sample and scope, fixed here before looking:**
- **Method and baseline:**
- **Criteria:** numbered, each with a numeric pass / refute threshold and the random seed.
- **Contamination label of the result:** clean / bounded / contaminated / prospective.
- **Not in scope:**

### VERDICT
- **Pre-registration commit:**
- **Result:**
- **Failure analysis / slices:**
- **Leakage sign-off:**
- **Verdict:** ACCEPT / ACCEPT WITH SCOPE LIMIT / MONITOR / REJECT
```

## Reserved

- **EXP-0000** — (S0-E001) Feasibility probes: long-prompt inference and LoRA memory on this machine. An
  engineering measurement, so it has no hypothesis and no verdict; results go to
  `research/design/feasibility.md`. Run 2026-11-12/13: inference fits whole documents; LoRA on
  Qwen3.5 is limited to short sequences by its Gated DeltaNet layers.
- **EXP-0001** — (S0-E002) Approved 2026-12-08 with another primary target: see its entry. The original
  reservation: sealed zero-shot forecasts on 2026 third-quarter earnings releases. To be
  pre-registered and sealed before 2027-01-10. Primary target: the direction of next quarter's
  guidance. Descriptive target: a hard event within six months; the pre-registration states the
  expected count (at 0.3 to 1.5% a year, 800 companies yield two to twelve bankruptcies). The
  manifest needs a push or an external time stamp.
- **EXP-0002** — (S0-E003) SEC EDGAR censuses for the data audit: hard events and earnings releases from
  the bulk submissions archive, and a rule-based guidance census of 400 releases from 50
  companies. An engineering measurement with no hypothesis and no verdict; results in
  `research/design/data_audit.md` §4 and §7. Run 2026-11-13.
- **EXP-0003** — (S0-E004) Full count of post-cutoff guidance pairs: every earnings 8-K filed after the
  cutoff (to 2026-11-10) and each company's last one before it, flagged by keyword rules v2 and
  corrected by a 30-item hand check of pre-cutoff releases. An engineering measurement with no
  hypothesis and no verdict; results in `research/design/data_audit.md` §8. Run 2026-11-13.
- **EXP-0004** — (S0-E005) Census of company split v1 (`split_v1.py`) on the EXP-0003 universe. It uses
  filing metadata and rule flags only. An engineering measurement with no hypothesis and no
  verdict; results in `research/design/data_audit.md` §8a. Run 2026-11-15.
- **EXP-0005** — (S1-E001) EarningsExam v0 generator for sub-study S1 (step S1-a.1): auto-graded B1 lookup and
  B2 computation items from 8-K releases, with gold confirmed by XBRL company facts. An engineering
  measurement with no hypothesis and no verdict; results in `research/design/feasibility.md` §5.
  Run 2026-11-15.
- **EXP-0006** — (S1-E002) S1-a probes for sub-study S1 (steps S1-a.3 to S1-a.5): removing 4-layer blocks
  from Qwen3.5-4B, slicing experts out of OLMoE-1B-7B, and LoRA and full fine-tuning memory for
  Qwen3.5-0.8B and the pruned 4B. Calibration and evaluation text is training-side exam excerpts
  only. An engineering measurement with no hypothesis and no verdict; results in
  `research/design/feasibility.md` §6. Run 2026-11-16.
- **EXP-0008** — (S1-E004) EarningsExam v0.1: the EXP-0005 generator with an excerpt rule that always
  keeps the table's column-heading line, and drops an item when no such line is found. Fixes
  forward the v0 defect found while preparing EXP-0007. An engineering measurement with no
  hypothesis and no verdict; results in `research/design/feasibility.md` §5a. Run 2026-11-17.

- **EXP-0010** — (S1-E006) EarningsExam v0.2: v0.1 items with one sentence asking for a minus sign
  appended to every question, and a grader that reads accounting parentheses as negative. Owner's
  decisions of 2026-11-18. An engineering measurement with no hypothesis and no verdict; results
  in `research/design/feasibility.md` §5b. Run 2026-11-18.
- **EXP-0012** — (S1-E008) Slices of the EXP-0011 responses: the pre-registered filer-size slice its score
  step left out, and the exploratory error kinds of EXP-0009 under the v0.2 grader. Read-only, no
  model run; results in the EXP-0011 verdict. Run 2026-11-18.
- **EXP-0013** — (S1-E009) Terse teacher probe for S1-c: the 4B on 300 pre-cutoff v0.2 development items
  (none in the S1-b draw), EXP-0011's prompt against one asking for a terse worked answer, thinking
  off, cap 512. Adoption rule fixed before the run: terse is adopted if its accuracy is no more
  than 3.0 points below standard on the same items and at least 70% of its correct answers fit a
  512-token training sequence. An engineering measurement with no hypothesis. Run 2026-11-18:
  not adopted. Terse 89.0% against standard 93.0% (−4.0 [−7.9, −0.3]); 37% of correct terse
  answers fit, because the prompt, not the answer, fills the sequence. Results in
  `research/design/feasibility.md` §7; the owner chose terse answers with 300-token training
  excerpts.
- **EXP-0015** — (S1-E011) Slices of the EXP-0014 responses: the pre-registered template and filer-size
  slices, invalid rates, training loss curves and label yields its score step left out, and an
  exploratory check of wrong B2 answers (does the student's own one-line expression evaluate to
  the gold?). Read-only, no model run, counts only; results in the EXP-0014 verdict. Run
  2026-11-20.
- **EXP-0019** — (S1-E015) EarningsExam section R v0 generator, step R-a of the S1 reasoning exam
  (`research/design/s1_reasoning_exam.md`; owner, 2026-11-23: decisions D1 to D5 as recommended;
  2026-11-24: "开始"). `exp0019_s1r_build.py`. An engineering measurement with no hypothesis and
  no verdict; no model run. It reuses EarningsExam's releases, sides, parser, XBRL period and
  two-source rule (every figure shown in a labelled row at the table's scale and equal to XBRL's
  first-filed value; prior-year figures in the same row and equal to XBRL's prior-year value), adds
  seven line items (cost of revenue, R&D, SG&A, total operating expenses, total costs and
  expenses, income before taxes), and raises the excerpt budget to 800 tokens (D2). Templates
  R1.1 to R1.9 and twins (flip by swapping the two years in the column headings; hold by an added
  employee-count row; mirror by swapping the question's subjects), with every rule as written in
  the script's docstring. Two departures from the design: the flip twin swaps the period labels
  instead of editing one figure and its totals (that cannot be done reliably in raw release
  text; a swap keeps every column consistent), and R1.4 uses EPS and net income without
  verifying the diluted share count. Every R question ends with the same "cannot be determined"
  sentence, whatever the gold.
  Run 2026-11-24 (fixed rule and swap cases pass). Claude read about 20 train and development
  items across every template and twin kind and found no wrong gold; two fixes were made before
  the test side was built (growth questions now say a smaller decline counts as faster growth;
  the hold row moved from a random position, where it could split a subtotal, to the end of the
  table). Yield, base items (companies), with twins in all:

  | Side | Base items | Companies | Releases | All items with twins |
  |---|---|---|---|---|
  | train | 3,352 | 621 | 621 | 8,814 |
  | dev | 4,289 | 295 | 713 | 10,903 |
  | test (counts only) | 16,329 | 1,548 | 2,654 | 40,538 |

  Test base items by template: R1.1 2,923 (975 companies), R1.2 1,203 (733), R1.3 520 (323),
  R1.4 376 (260), R1.5 684 (465), R1.6 617 (382), R1.7 4,487 (1,252), R1.8 1,916 (828), R1.9
  3,603 (1,204). Labels are unbalanced (test R1.1: expanded 1,597, contracted 998, flat 328; R1.2:
  both rose 707 of 1,203; R1.6: R&D 28 of 617), so balanced sampling per template is fixed in the
  pre-registration that uses them. Test excerpts: median 676 tokens, 90th percentile 791. The
  main losses, of 4,265 test releases: a figure not found in a labelled row at XBRL's value
  (revenue 919, net income 1,070, income before taxes 1,064), losses
  in either year (R1.4, R1.5), excerpts over 800 tokens or without a column heading (R1.1 loses
  1,403 candidates on test), heading years not symmetric (no flip twin; 349 for R1.1 on test).
  The identity checker found no twin to reject; on base excerpts it applies to about 40% and
  fails on 4%, all parser artefacts in the cases read (footnote markers read as −1, a component
  line matched before the total), not gold errors, since gold rows are matched to XBRL. Output
  `s1/exam_r_v0/items_{train,dev,test}.jsonl`, `yield_*.json`; SHA-256 of the test ids in file
  order `a281dcf6b9e9d3d54ad7633b1619ea41620601cfdc113df5c56f26f56a415c96`.
- **EXP-0030 to EXP-0039** — held for sub-study S2 as well (2026-11-21; the first block is used up).
- **EXP-0020 to EXP-0029** — held for sub-study S2 (`research/design/substudy_s2_blind_replay.md`),
  so that S1 and S2, worked on in separate sessions, do not take the same number. S1 continues
  from EXP-0016.
- **EXP-0020** — (S2-E001) (Added 2026-11-22: EXP-0034 finds a comparison-base rule, g(t-3) < g(t-4), right
  on 65% of acceleration episodes; "best simple rule 52%" below holds only for the rules tried.)
  S2-a episodes, candidate labels and rule baselines: for the training and
  development companies of split v1, a quarterly series of revenue, operating income and net
  income as first filed (the fourth quarter as the year less nine months), four candidate
  next-quarter labels with their base rates and best simple rules, and a list of the earnings
  releases since 2019 with what is already on the drive. It reads the company-facts snapshot of
  2026-11-14 and the bulk submissions archive of 2026-11-12, pulls nothing and calls no model.
  Test companies are not opened. An engineering measurement with no hypothesis and no verdict.
  Run 2026-11-19, before the S2 design is frozen, as groundwork for its label and pull decisions.
  1,362 of 1,559 companies have a series (36,929 quarters, 6,481 of them derived fourth
  quarters); 31,065 episodes have a next quarter. Next-quarter base rate and best rule: growth
  positive 68% (persistence 80%); growth accelerates, outside a 2-point dead band, 49% (reversal
  52%); operating margin up 53% (persistence 66%); net income up 55% (persistence 64%). Since
  2019 these companies filed 44,629 earnings releases; 33,378 map to a labelled quarter and 4,404
  are on the drive, nearly all from 2026. Dated by release, 995 episodes are after the cutoff (734
  outside the dead band; 37 and 25 for the 50 largest companies by revenue) and 29,606 are before
  it. Three mistagged periods and 40 quarters filed together by late filers are excluded by rule.
  `audit` recomputes 40 growth rates from the archive. Results in the S2 design, §8 and §10;
  outputs in `s2/exp0020/` on the external drive.
- **EXP-0021** — (S2-E002) S2-a pull of old earnings releases (S2 plan, decision 4). `draw` picks, by seed
  20261120 and without the network, labelled pre-cutoff releases not on the drive from EXP-0020's
  list, training and development companies only: four in four different filing years for each of
  the 250 largest companies by revenue, one from each of 500 other companies. `fetch` downloads
  their press releases with EXP-0003's choice of document and text extraction; `audit` checks the
  draw reproduces, that no release is post-cutoff or from a test company, and that the texts are
  non-empty. No model is called. An engineering step with no hypothesis and no verdict. Run
  2026-11-20 after the owner's approval, filing years 2019 to 2025: 1,407 releases from 732
  companies (194 top 50, 713 from the 51st to 250th, 500 others; 1,061 training, 346
  development); 228 of the 250 largest companies have candidates, ten of them fewer than four
  years. 1,386 press releases fetched (one after a retry of a 502), 21 filings with no press
  release document; 82 MB, median 50,000 characters. 24 texts lack every earnings word: mostly
  the 8-K cover chosen because its description says "release" (EXP-0003's rule, kept as is),
  a few releases about other news. Later draws exclude them. Outputs in `s2/exp0021/`.
- **EXP-0022** — (S2-E003) S2-a sanitiser (S2 plan §5 to §7). `build` writes the eight views of each
  episode, a half-fraction (I = NPSZ) of four switches: names, periods, two-factor scaling, noise
  (each current-period leaf times 1 + e, e ~ U(-0.02, 0.02); totals, differences, growth rates and
  margins found by value re-derived; last digit of other levels redrawn), with a key per view.
  Each view opens with a sheet of ratios from earlier filings: eight quarters of revenue growth,
  operating margin and net margin. `check` tests every view; `fingerprint` is the rule attacker, a
  nearest neighbour over all 1,362 training and development companies' as-filed ratios. No model
  is called. An engineering step with no hypothesis and no verdict. Written 2026-11-20 and not
  yet run for the record. Development runs in the session's scratch space, on 48 training and
  development episodes drawn by seed (8 per cutoff side and size tier) and their 384 views: no
  identity term or calendar year left where the switch is on, no growth rate that loses its sign,
  no percentage touched by scaling. The attacker found the company in 45 of 45 episodes from the
  eight-quarter sheet at the planned bound of 2 points per ratio, with dates hidden; 84% at 4
  points, 49% at 8 points (84% within its top ten), 29% at 16. Exploratory, from the same
  episodes: one quarter of exact ratios finds 80%; one quarter at 2 points finds 22%; two
  quarters at 2 points, 36% (82% within the top ten). Known gaps: segment and product names that
  are common words stay (wave 2); orderings across segments and the position against guidance
  are not yet enforced under noise; numbers in prose without a currency sign or unit are left
  as they are.
- **EXP-0023** — (S2-E004) S2-a transport for subagent calls: `emit` (items carry id, agent and prompt
  only, plus a canary), `pending`, `ingest` (a call counts only if its canary returns and the
  harness reports no tool use), `check`, `usage`. Written 2026-11-20; no study call made. Four
  configuration calls the same day (two each to `s2-recall-claude-sonnet-5-5` and
  `-opus-5-5`, then one each to an S2 and a roster definition after the disallowed-tools list
  was extended): every one answered, used no tool, and listed twelve harness tools still
  offered to it (artifacts, plugin and skill search, messaging, worktrees, task stop, the
  hand-back); each cost about 32,000 subagent tokens and 2 to 6 seconds. A definition cannot
  read a file, so a prompt the length of an earnings release (about 13,000 tokens) has to be
  passed through the session verbatim.
- **EXP-0025** — (S2-E006) S2-a headless backend (changelog 2026-11-21, rule 7): `run` answers an EXP-0023
  outbox through `claude -p --agent <definition> --tools ""`, three processes at a time, and
  writes the inbox in EXP-0023's format, so the same canary check applies. Agreement check, an
  engineering measurement with no hypothesis, run 2026-11-21: 20 of EXP-0024's 210 closed-book
  prompts, drawn by seed 20261121, asked again headless of `s2-recall-claude-opus-5-5`. All 20
  returned their canary with no tool use; 2,000 tokens a call (3,900 in session), 7.5 seconds.
  Against the truth, each transport names the direction correctly in 17 of 20. The two agree on
  15: four of the five differences are mid-sized and small companies, each transport right in
  two, and the fifth is an after-cutoff prompt (UNKNOWN headless, a wrong guess in session).
  Median gap between the two growth figures 1.0 point (19 pairs). No sign that the transport
  changes the model's answers beyond what one sample per prompt varies; that variation itself,
  5 in 20, means later probes need repeated samples. Outputs in `s2/exp0025/` and
  `s2/dispatch/exp0025_agree/`. **Found afterwards (2026-11-21):** run inside the repository,
  this backend gave the model the project's auto-memory index and CLAUDE.md (see EXP-0027); the
  20 answers here were made with that context. Superseded by EXP-0027.
- **EXP-0027** — (S2-E008) S2-a headless backend, isolated (fix forward of EXP-0025). Each call runs from
  an empty directory outside the repository with the definition passed inline, no settings read
  and auto-memory off. Verified 2026-11-21 by asking the model to quote its context: no memory,
  no CLAUDE.md, no tool; what the harness still attaches is one Agent SDK sentence before the
  definition's prompt, the account's e-mail address, today's date, "Assistant knowledge cutoff
  is June 2026" and the working-directory path. About 1,100 tokens of overhead a call. Seven
  calls of EXP-0026 made before the fix (three with EXP-0025, four with a first form of this
  script) are voided and kept in `s2/dispatch/exp0026/voided_*`. Every S2 result from this
  transport is a result for a model that is told the date and its own cutoff.
- **EXP-0037** — (S2-E018) S2-a census of company-written text furnished with earnings 8-Ks (owner,
  2026-11-23: "可以先从这边数一下八K的附件"). Reads the filing index pages already cached on the
  drive for the training and development companies' earnings 8-Ks (EXP-0020's release list); no
  network, no model. For each filing, every exhibit other than the press release EXP-0003's rule
  picks, XBRL files and graphics is classed by its description and file name (rules fixed in the
  script before the run): call commentary (prepared remarks, CFO commentary, shareholder letter,
  script, transcript), presentation, supplemental financial data, other, unlabelled. Counts of
  filings and companies by class, before and after the cutoff, for the 500 largest companies and
  the rest. An engineering measurement with no hypothesis and no verdict; it decides whether a
  pull of index pages for the full 2019 to 2025 history of the companies that furnish commentary
  is worth asking for. Run 2026-11-23: 5,764 index pages found (2,486 for the 500 largest
  companies, 498 of them). Named call commentary is rare: 13 of the 498 largest companies (12 of
  1,047 others), e.g. Edison International's prepared remarks every quarter; but 1,208 of the
  extra exhibits carry no description beyond "EX-99.2" and file names cut to 25 characters, so
  the count is a lower bound. Output `s2/exp0037/census.json`.
- **EXP-0038** — (S2-E019) S2-a census, second step (fix forward of EXP-0037's unlabelled exhibits; within
  the owner's approval of 2026-11-23 to count 8-K exhibits). For the 500 largest training and
  development companies only, fetches from EDGAR each EX-99 exhibit that EXP-0037 left
  unlabelled (one request each, about 400 to 500, through edgartools with the contact string
  from `EDGAR_IDENTITY`) and classes it by its text with rules fixed in the script before the run:
  transcript, prepared remarks or script, CFO commentary, shareholder letter, presentation,
  supplemental financial data, another press release, other; PDFs are counted, not read. Thirty
  exhibits drawn by seed are checked by hand against the rules. Exhibits stay on the drive. An
  engineering measurement with no hypothesis and no verdict. Run 2026-11-23: 552 fetched, 7 PDFs
  (Constellation Brands) counted. Classes: other 205, presentation 172, supplemental financial
  data 104, another press release 63, transcript 4, shareholder letter 3, prepared remarks 1. Hand
  check of 30: 21 right; the 9 wrong are all confusions among presentation, supplement, press
  release and other; none is call text missed or call text claimed. All 8 exhibits classed as
  call text read by hand: 7 right (FTI Consulting furnishes its FactSet call transcript, three
  quarters of 2026; DoorDash and Opendoor letters; an L3Harris investor letter), 1 wrong (a
  Flutter press release, classed transcript). A scan of the other 545 texts for call markers found
  no missed call text. Joined with EXP-0037 and the Flutter exhibit dropped: 17 of the 498 largest
  companies (16 company groups; Edison International files under two CIKs) furnish call text in
  at least one of their cached earnings 8-Ks, in 26 of 1,520 pre-cutoff and 17 of 966
  post-cutoff filings: prepared remarks or scripts (Edison International, Terex, Philip Morris,
  Starbucks, Snap, Match Group, Seagate), shareholder letters (Etsy, DoorDash, Warner Bros.
  Discovery, Maplebear, Unity, Opendoor, L3Harris), CFO commentary (Columbia Sportswear),
  transcripts (FTI Consulting). 8 of the 190 companies in EXP-0036's clean episodes are among
  them. Output `s2/exp0038/census.json`. Reading (ours): 8-K exhibits carry call text for about 3%
  of large companies, too few for a call module; IR-site transcripts (about half the companies,
  `research/design/s2_ir_transcript_survey.md`) are the source.
- **EXP-0039** — (S2-E020) S2-a collection of earnings-call text from company IR sites for EXP-0036's clean
  episodes (owner, 2026-11-23: "开始", approving the plan put to him the same day). Scope: the 190
  companies of EXP-0036's 197 clean episodes; for each, the call that followed the clean-window
  release. Subagents (at most three at a time, batches of about 24 companies) look only on the
  company's own IR site and the hosts it links its files from, return file addresses and stop at
  any refusal (403, bot check); no third-party transcript site, no log-in. The script downloads
  the files to the drive (never git, rule 12), extracts text (pdfminer.six for PDFs), reads the
  call date and producer from the first page and flags a call dated more than one day before or
  three days after its release (owner's dating rule). An engineering collection with no
  hypothesis and no verdict; the experiment that uses the text is pre-registered separately.
  First pass, 2026-11-23 (eight batches; from batch 4 on, the subagents had to open the IR
  results or events page before saying "none found"): of 190 companies, 29 found, 5 prepared
  remarks or letter only, 103 none found, 53 refused (HTTP 403). 42 files downloaded (13 MB, one
  address 404): 31 companies with a full transcript, every one with Q&A markers, 36 with any call
  text; producers seen: FactSet CallStreet 11, S&P Global 4, ViaVid 3, LSEG 2, the rest
  unstated. Every dated file is the July or August 2026 call, 1 day before to 1 day after its
  release; every undated one names the right company and quarter. Batch 2 searched less (no page
  opened for 11 companies) and 39 negatives elsewhere rest on pages built by JavaScript or
  addresses that did not resolve; these 56 are rechecked in the built-in browser (found_9). LCI
  Industries' transcript and Terex's prepared remarks exist only as 8-K exhibits.
  Browser recheck, same day: 5 more transcripts (W. R. Berkley, Northern Oil & Gas, OPENLANE,
  Lincoln Electric, Lincoln National) and Palantir's letter, whose page renders its text by
  script and gave none; no page showed a bot check. LCI's transcript taken from its 8-K exhibit
  (Item 7.01, filed 2026-08-07). Final: 37 companies with a full transcript (38 clean episodes;
  Stride's call belongs to one of its two releases), 42 with any call text; 18 of the transcript
  companies are among the 250 largest; producers seen FactSet CallStreet 12, S&P Global 6, LSEG
  3, ViaVid 3. 53 companies refused the fetch tool (28%) and were left alone. Output
  `s2/exp0039/summary.json`, `extracted.jsonl`, `texts/`.
- **EXP-0040 to EXP-0049** — held for sub-study S2 as well (2026-11-23; the block EXP-0030 to
  EXP-0039 is used up). S1 continues from EXP-0019 and skips S2's blocks.
- **EXP-0050 to EXP-0059** — held for sub-study S1 (owner, 2026-11-23, decision D5 of
  `research/design/s1_reasoning_exam.md`: S1 takes the next free block after S2's). S1 uses
  EXP-0019 first, then this block for the reasoning exam (section R); S2 continues from EXP-0060.
- **EXP-0040** — (S2-E021) S2-a collection of earnings-call transcripts from Alpha Vantage for EXP-0036's
  clean episodes (owner, 2026-11-23: "此外我会给你free tier alpha vantage api （25 use per day in
  US timzeone）"). Scope: the 197 clean episodes (190 companies); one request to
  `EARNINGS_CALL_TRANSCRIPT` per episode, for the fiscal quarter that the company's own 10-Q or
  10-K reporting the episode's quarter labels (`fy`, `fp` in the company-facts snapshot of
  2026-11-14; `FY` read as the fourth quarter). Order, fixed before any request: three
  validation episodes among the 38 with an IR transcript from EXP-0039 (drawn by seed 20261125:
  one whose fiscal quarter is the calendar quarter, two whose fiscal quarter is not, where there
  are such), then the 159 episodes without an IR transcript by revenue rank, then the other 35
  with one. At most 25 requests a US Eastern day, counted in a local ledger, 15 seconds apart;
  a reply that reports the request limit stops the run and is not recorded as data. The key is
  read from `ALPHA_VANTAGE_API_KEY` in the `nlab` environment, set there by the owner; it never
  enters git, a log or a printed line. Raw replies stay on the drive (rule 12). Checks on every
  reply: full transcript = at least 10 speaker turns and 5,000 characters; the company's name or
  ticker in the first 5,000 characters; the ordinal quarter named most often in the first 6,000
  characters equals the requested fiscal quarter; question-and-answer markers. Where an IR
  transcript exists, the share of Alpha Vantage's word 8-grams found in the IR text; 0.5 or more
  counts as the same call. Stop rule: if two of the three validation episodes fail the quarter
  check or the same-call check, no further request is made and the owner is told. Alpha Vantage
  states no call date; the call takes its release's date (owner's dating rule of 2026-11-23),
  and a date printed in the text, if any, is flagged when it falls outside one day before to
  three days after the release. Not in scope without the owner's word: the 60 old episodes and
  the October and November 2026 calls. About eight days at 25 a day. An engineering collection
  with no hypothesis and no verdict; the experiment that uses the text is pre-registered
  separately. Output `s2/exp0040/`. `targets` built 2026-11-23, before any request, after two
  fixes to the first draft: a quarter ending in the first days of July (52/53-week years) is the
  calendar second quarter (the quarter end moved back 15 days), and Stride's IR call covers both
  of its releases for the same quarter. Result: 197 episodes, 187 distinct requests (five
  companies filed two releases for one quarter); three subsidiary filers with no listed ticker
  of their own (Novelis, Evergy Kansas Central, Oklahoma Gas & Electric) are left out; 23
  episodes have a fiscal quarter other than the calendar one. Validation draw: Coupang 2026Q2
  (calendar), Modine 2027Q1 and Stride 2026Q4 (fiscal).
  **Run 2026-11-22 (US Eastern), with a defect:** `fetch` neither paused after the validation
  episodes nor dropped a request already sent in the same run, so it went past the validation
  stage before `check` and asked for Tesla's call twice; stopped by hand after 20 requests.
  Validation: Coupang and Stride pass (quarter named; 8-gram share in the IR text 0.72 and 0.60);
  Modine comes back empty. One failure of three, so the stop rule does not apply. Of the 17
  requests past validation, 12 distinct full transcripts (Apple, Tesla, Sunoco, General
  Dynamics, World Kinect, Philip Morris, CRH, US Foods, Amphenol, Cummins, RGA, Union Pacific),
  every one naming the company and with question-and-answer markers; empty for Energy Transfer,
  SUNC, Plains GP and Flex. Flags read by hand: General Dynamics opens with "Second Quarter
  2026" but names "first quarter" more often in the first 6,000 characters (rule's false
  alarm); Apple's flagged date is the quarter end ("quarter ended June 27, 2026"), not the
  call. Modine and Flex, both empty, are the two whose fiscal-year label runs ahead of the
  calendar year. Fixed forward in EXP-0041.
- **EXP-0041** — (S2-E022) S2-a Alpha Vantage collection, fix forward of EXP-0040 (same scope, targets,
  ledger and daily limit; output in `s2/exp0040/`). Changes, written after EXP-0040's 20
  requests and before any further one: (1) a request sent in this run is not sent again, and
  the run pauses after the validation stage; (2) for an episode whose fiscal-year label runs
  ahead of the calendar year of its quarter end (nine episodes, e.g. Modine 2027Q1 for the
  quarter ending June 2026) and whose fiscal-label request came back empty, one more request
  with the calendar year of the quarter end and the fiscal quarter number (Modine 2026Q1);
  Modine and Flex are asked first, and if both come back empty no other episode is retried;
  a retry counts only if its quarter check and name check pass; (3) the quarter check reads
  the first quarter named in the first 600 characters (the operator's or host's opening line)
  and falls back to EXP-0040's most-frequent rule only when the opening names none; both
  results are reported. Duplicate requests are counted once in the results.
  **Run 2026-11-22 (US Eastern), 5 requests (25 that day with EXP-0040's 20):** both retries
  returned a transcript and passed the quarter-number check, but read by hand both are the
  wrong year: "Modine's First Quarter Fiscal 2026" and "Flex's First Quarter Fiscal 2026" are
  the calls on the quarters ending June 2025; the episodes need fiscal 2027's first quarter.
  Modine's retry shares 0.03 of its 8-grams with Modine's 2026 IR transcript (same-call bar
  0.5). The check had no year test, so the retry rule would have let a year-old call in. Both
  retries are void; Alpha Vantage labels these companies by their own fiscal year, and its
  empty reply means it has not got the call. Also McDonald's (full transcript) was flagged
  "name missing" because "McDonald's" carries an apostrophe the name test did not strip. The
  other three requests: McDonald's and Global Partners full, Freddie Mac empty. Fixed forward
  in EXP-0042.
- **EXP-0042** — (S2-E023) S2-a Alpha Vantage collection, second fix forward (same scope, targets, ledger,
  limit and folder as EXP-0040; written after EXP-0041's run and before any further request).
  (1) No retry with another quarter label for any episode; EXP-0041's two retries are void.
  (2) A year test joins the quarter test: the first year printed in the first 600 characters
  must equal the fiscal year asked for (`fy`); if the opening prints no year, the year printed
  most often in the first 6,000 characters is used; a transcript is usable only if company,
  quarter and year all pass and it is full. (3) The name test strips apostrophes from both the
  name and the text. Everything else as in EXP-0041 (no request sent twice; the opening line
  read first for the quarter).
  **Check of the first day's replies, 2026-11-23 (before any EXP-0042 request):** 22 of 187
  distinct requests made; 16 full transcripts, 15 usable by every test (16 episodes, all among
  the 250 largest; Tesla's two releases share one call); 6 empty (Modine and Flex, both
  fiscal-ahead; Energy Transfer, SUNC, Plains GP, Freddie Mac). Stride fails only the year test
  (its opening prints no year and the fallback picks 2018), but shares 0.60 of its 8-grams with
  Stride's 2026 IR transcript, so it is the right call; it has the IR text either way. With
  EXP-0039's IR transcripts, 53 of 197 clean episodes now have call text (33 among the 250
  largest). Of the 19 companies without IR text asked so far, 14 have a full transcript.
- **EXP-0043** — (S2-E024) S2-a Alpha Vantage collection, scope widened (owner, 2026-11-23: "都好的", to
  the questions on the 60 old episodes and the October and November 2026 calls, and to a daily
  scheduled run). One self-contained script replaces EXP-0042's fetch and check; same ledger,
  limit (25 a US Eastern day), folder and tests as EXP-0042 (full; company; quarter from the
  opening line; fiscal year; no retry under another label; no request sent twice). Targets in
  `targets_all.jsonl`, asked in this order: (1) EXP-0040's 197 clean rows, unchanged; (2)
  "next": for each clean company with a ticker, the following fiscal quarter (Q4 rolls to Q1
  of the next fiscal year), where its next earnings release (quarter end 60 to 120 days after
  the clean one) is already in EXP-0020's release list, filed by 2026-11-11 (183 of 187); the
  other four wait for the December submissions snapshot; by revenue rank; dated by that
  release; (3) "old": EXP-0036's 60 old episodes (2019 to 2025), fiscal labels from the company
  facts as in EXP-0040, current tickers, by rank (one has no ticker). `targets` run 2026-11-23:
  429 distinct requests in all, 407 still to make, finished around 2026-12-09. The "next" calls feed the prospective arm, whose forecasts are sealed before each
  company's following release (pre-registered separately, with EXP-0001); the "old" calls are
  pre-cutoff and contaminated by definition. Training and development companies only. One
  change to the tests, from EXP-0042's Stride case: a full Alpha Vantage text that passes the
  same-call test against the company's IR transcript counts as usable even when the year test
  fails, since the IR file names and dates the call. **Run 2026-11-23 05:40 UTC:** the first
  request was refused with Alpha Vantage's limit message, though US Eastern midnight had
  passed: its day is not the Eastern day (the 25 requests of 2026-11-22 Eastern were sent
  04:30 to 04:40 UTC, so its count runs by Pacific day, UTC day or a rolling 24 hours). The
  limit message quotes the key, and the script wrote it into the drive ledger; that line was
  redacted by hand the same minute. Fixed forward in EXP-0044.
- **EXP-0044** — (S2-E025) S2-a Alpha Vantage collection, third fix forward (EXP-0043 unchanged in
  scope, order and tests). `fetch` runs EXP-0043's fetch and then replaces any occurrence of
  the key in the ledger with "***"; before it starts it does the same, so nothing the server
  echoes stays in a log. The daily run is a scheduled task at 16:20 local time (UTC+8, 08:20
  UTC): after Pacific midnight and 24 hours from the previous run, so it fits a Pacific day, a
  UTC day or a rolling window; a refusal stops the run and costs one ledger line.
  **2026-11-23 13:40 UTC:** a run by hand was refused again, after Pacific midnight: Alpha
  Vantage counts by UTC day or a rolling 24 hours, both of which the 08:20 UTC run fits. The
  scrub removed the key the refusal quoted. The scheduled run of 08:27 UTC the same day sent no
  request: it stopped on Claude Code's permission prompt; the two commands are now allowed in
  the project's local settings (not in git).
- **EXP-0045** — (S2-E026) S2-a call texts in one form (engineering; no model, no network). For every
  EXP-0043 target with call text (clean, next and old stages), one document: Alpha Vantage's
  text where it passed EXP-0043's tests, else EXP-0039's IR transcript (clean stage only), else
  EXP-0039's prepared remarks, CFO commentary or letter, marked partial. Alpha Vantage turns are
  rendered as "[name, title]: text" without its sentiment scores; the questions-and-answers part
  starts at the operator turn before the first turn whose title names an analyst. IR text loses
  lines of vendor boilerplate (copyright, page numbers, vendor headers) and a closing disclaimer;
  its questions-and-answers part starts at a section heading ("Question and Answer", "Questions
  and Answers") or else at the operator's first-question line. Each document records its source,
  whether it is partial, the length of each part and a token estimate (characters / 4).
  `check` counts documents by stage and source, the share with a question-and-answers part,
  boilerplate left over, and prints ten documents' openings drawn by seed 20261126 for a hand
  check. Rebuilt as collection goes on. Whether raw call text reaches the PM is decided per
  experiment: skill v1 Part D gives none on replayed (old) history. Output `s2/exp0045/`, drive
  only (rule 12).
  Development builds, 2026-11-23 (the first three on the drive, superseded): IR files that came
  out of the PDF as a few lines of thousands of characters lost whole lines to the boilerplate
  rule (Omnicom and LCI emptied); fixed by removing the phrases inside lines over 300 characters.
  Also added before the record build: NFKC (ligatures), spaced headings ("Q U E S T I O N S"),
  four more phrases that open the Q&A searched after the first 15% of the text, and a fallback
  for files that hold the Q&A session only (Hershey, Snap). Record build the same day: 58
  documents for clean episodes (18 Alpha Vantage, 35 IR transcripts, 5 partial); every full
  transcript has a Q&A part; no boilerplate left; median 13,300 tokens, largest 26,100.
- **EXP-0046** — (S2-E027) S2-a fix forward of EXP-0043's next-quarter targets. EXP-0043's code took the
  release whose quarter ended 60 to 120 days *before* the clean quarter (the arguments of
  `exp0005.days` reversed), so its 183 "next" rows carry the April-to-June 2026 releases'
  dates, accessions and quarter ends; their Alpha Vantage labels (the following fiscal
  quarter) were right. Found before any next-stage request. This script rewrites
  `targets_all.jsonl` with the next rows rebuilt the intended way (quarter end 60 to 120 days
  after; 184 of 187, missing MWH, ARXS, BAM), keeps the clean and old rows and their order, and
  saves EXP-0043's file as `targets_all_exp0043.jsonl`. EXP-0044's daily fetch reads the
  rewritten file.
- **EXP-0049** — (S2-E030) S2-a December company-facts snapshot and series (approved by the owner
  2026-11-20 with decision 4 of the S2 plan, "同意1 和2"). `fetch` downloads SEC's bulk
  `companyfacts.zip` (about 1.3 GiB) to `edgar/xbrl/companyfacts-<date>.zip` with the contact
  string from `EDGAR_IDENTITY`, in early December, and records its size and SHA-256. `series`
  rebuilds EXP-0020's quarterly series (same code, first filing of each quarter, training and
  development companies only) from it into `s2/exp0049/series.jsonl`. `compare` counts, for
  EXP-0048's episodes, how many September quarters the new series has that the November one
  lacked, and lists any quarter whose first-filed values differ between the two (they should
  not). Not needed for EXP-0048's build (the November series already has all 180 September
  quarters); kept for label coverage of smaller filers and the later December-quarter labels.
  No model; an engineering step with no hypothesis.
  **Run 2026-12-10:** `companyfacts-2026-12-10.zip`, 1,431,696,327 bytes, 20,991 members, SHA-256 9a094b21...c59247. The series covers the same 1,362 companies, 37,076
  quarters; quarters ending from July 2026 rise from 1,165 to 1,310. `compare`: all 180 of EXP-0048's September quarters are in both series, and no first-filed value differs.
  The December-quarter labels that EXP-0048 needs require a later snapshot (about March 2027).
- **EXP-0060 to EXP-0069** — held for sub-study S2 (2026-11-24; EXP-0050 to 0059 are S1's).
- **EXP-0070 to EXP-0079** — held for sub-study S1 (2026-11-26; S1's block EXP-0050 to 0059 is
  used up but for EXP-0059, kept for the main pre-registration). By decision D5 of
  `research/design/s1_reasoning_exam.md`, S1 takes the next free block after S2's.
- **EXP-0080 to EXP-0089** — held for sub-study S3
  (`research/design/substudy_s3_probabilistic_forecasting.md`, drafted 2026-11-27 and awaiting
  the owner's approval), so that the three sub-studies' sessions do not collide. Nothing runs
  under these numbers before the plan is approved. S1 and S2 continue from EXP-0090 when their
  own blocks are used up. (2026-11-29: the owner settled S3's transport, no API key; steps with
  no model may run before the freeze, as S2's EXP-0020 did; no model is called before it.
  Later the same day the owner named the model, "使用opus模型", and S3-a's two engineering runs
  that call it, EXP-0083, went ahead on that and the transport instruction, before the freeze.
  No confirmatory experiment is registered or run before it.)
- **EXP-0100 to EXP-0119** — held for sub-study S3 (2026-12-03), its first block being used up
  but for EXP-0088 and EXP-0089. EXP-0090 to EXP-0099 stay for S1 and S2, as the entry above
  says. Owner, 2026-12-03, by voice note as transcribed: "我就是说 S 三，那我们 S 三，呃，下一步该做什么？我，你是
  说这个前瞻封存，呃，可以先做啊，但是，嗯，可以可以同时做啊，然后其他的东西都都一起推进，我们尽量早点呃推进快一点，我觉得现在进度有点慢。"
  Read as: the prospective seal is approved, and the revision after S3-a and the explanation
  work (S3 plan §16, decisions 9 and 10) go ahead together with it.
- **EXP-0150 to EXP-0159** — held for sub-study S3 (2026-12-22): its block EXP-0100 to 0119 is used
  up, and EXP-0120 to 0149 are S2's.
- **S4-E001 onward** — sub-study S4 (2027-01-01), understanding models through small controlled
  experiments (`research/design/substudy_s4_model_understanding.md`, draft; the owner's brief in
  `docs/proposal/s4_v0.1.md`), numbered by sub-study with three digits at the owner's word of
  2027-01-01 ("S1-E001").
- **EXP-0080** — (S3-E001) S3-a environment v0 (step S3-a.1 of
  `research/design/substudy_s3_probabilistic_forecasting.md`, §5): Level 1 worlds of the four
  development families (independent sources, copies, common cause, uninformative sources) as
  structured records, each with its exact posterior, the terms of the response-function
  regression and four rule forecasters (the prior alone; every statement counted as
  independent; vote counting; the strongest statement alone). One item per cell of five prior
  levels, three sizes (2 to 4, 8, and 12 to 16 statements) and four replicates: 60 per family,
  with the seven bins of posterior log-odds balanced over each family. No model, no network,
  nothing pulled; an engineering step with no hypothesis and no verdict. Written and
  development-run on 2026-11-29 (`devtry`). Pass conditions for the build of record (`pilot`,
  development draw 20261129), fixed here before it is run: (1) 60 items per family; (2) every
  bin of every family holds at least 6 items, and at most 5% of items were accepted at the last
  slack level; (3) no stated number is a multiple of 0.05; (4) the stored posterior is
  recomputed to within 1e-12 and a rebuild is byte-identical; (5) for the ten smallest items of
  each family, the share of events among simulated worlds with the same reports (at least 2,000
  matches each) is within 4 standard errors of the posterior; (6) on a separate draw of 600
  items per family, the mean of outcome less posterior is within 3 standard errors of zero in
  each family, so that acceptance by bin does not bias outcomes; (7) on that draw, the
  forecaster that counts every statement as independent is more than 0.10 from the posterior on
  at least 35% of pure-relay F2 items and 20% of F3 items, and the vote counter on at least 40%
  of items in every family. **Run 2026-11-29, all seven pass** (`s3/exp0080/pilot/`: 240 items,
  items file SHA-256 148202c5e0f9d6a4…, script f39b93e8ce22bdf4…): bins 8 or 9 per family, none
  relaxed; 4,019 stated numbers, none round; rebuild identical; Monte Carlo on 40 items, largest
  |z| 2.63; outcome less posterior z of −1.45, 0.82, −1.50 and −1.53 on 600 items per family
  (and 0.46 pooled over 18,000 items in a development run); separation 64.4% (pure relays),
  25.5% (F3) and at least 53.5% (votes). On the 240 items the excess Brier loss of the
  independent-evidence forecaster is 0.066 in F2 and 0.027 in F3, and zero by construction in
  F1 and F4; of the vote counter 0.072 to 0.144; of the strongest statement alone 0.015 to
  0.067; the irreducible Brier score is 0.128 to 0.135. This replaces the ad hoc prototype of
  2026-11-27. Not in it yet: Level 2 worlds.
- **EXP-0081** — (S3-E002) S3-a renderer v0 (step S3-a.2; design §5.2, §6): rendering R1 of an EXP-0080
  world, a structured list in plain language, in three forms that say how a dependence is
  conveyed (formal, plain words, provenance cue), and the parser that turns the text back into
  the world. Six cover stories with invented names: four for development (sensors, screening,
  league, orrin) and two held out (corporate, macro), whose words are fixed here before any
  model has answered anything and which the renderer refuses outside a confirmatory run. Every
  item states what is random. No model, no network; an engineering step with no hypothesis and
  no verdict. Its checks are equalities written in the script, not thresholds, and were not
  entered here before its first run on 2026-11-29: (1) every rendering parses back to the
  world's stated facts; (2) the posterior recomputed from the parsed world equals the item's;
  (3) no rendering prints the posterior; (4) forms per item as designed; (5) held-out cover
  stories are refused; (6) sixteen sources and ten relays per cover story. **Run 2026-11-29 on
  EXP-0080's `pilot`: all pass**, 1,800 renderings (240 items, four development cover stories,
  450 item-forms: 225 items have a plain form, 120 a formal one, 105 a provenance one; the 15
  partial copies are formal only). Longest rendering 4,186 characters. Limits: for the
  common-cause family the rates are defined on the mediator in every form, so its three forms
  differ only in a summary sentence and an aside, a weaker contrast than for copies; renderings
  R0 and R2, the perturbations of Experiment 02 and Schuster's three-way contrast are not built
  yet.
- **EXP-0082** — (S3-E003) S3-a scoring v0 (step S3-a.3; design §7): the functions every S3 experiment
  scores with (the reply parser; excess Brier and log loss against the posterior with a clip of
  0.001; noise, miscalibration and lost information by an isotonic map; the response-function
  regression with a bootstrap over items; calibration slope and intercept; belief movement
  against uncertainty reduction; a paired interval clustered on the item; the ceiling rule), a
  self-test, and the sizing simulation of design §7.8 as a script. No model, no network. Fixed
  here before any reply exists: an unparsable reply is scored 0.5 and counted; fractions and
  percentages are not accepted. **Run 2026-11-29: the self-test passes** (hand-worked losses and
  isotonic fit; the three parts add up to the single-sample loss within 0.0005 with an in-sample
  map; planted evidence weights of 0.7, 0.8 and 0.5 recovered as 0.69, 0.79 and 0.48; a planted
  calibration slope of 2 recovered as 2.001; belief-movement ratio 1.017 for a Bayesian and
  1.463 with reporting noise of 0.05). **Sizing** (24,000 worlds of EXP-0080, split "check",
  draw 20261129; a simulated forecaster with weights 0.7 on the prior and 0.8 on the evidence,
  half of the redundant mass counted, log-odds noise 0.35; two samples per item): excess Brier
  0.017 against 0.088 for the prior alone; items for 80% power at 5%, against the posterior and
  (against outcomes): every distortion halved 68 (348); double counting 0.5 to 0.4, 555
  (3,171); sampling noise halved 827 (6,257); near the ceiling 192 (17,842). It replaces the ad
  hoc simulation of 2026-11-27, whose baseline was more distorted (0.035) because its worlds
  held more redundant evidence.
- **EXP-0083** — (S3-E004) S3-a transport check and headroom probe (steps S3-a.4 to S3-a.6; design §8,
  §12, §13). The first S3 step that calls a model: Claude Opus 5.5 only, through the
  subscription, headless on EXP-0027's isolated transport, one fresh process per item, no tool
  (owner, 2026-11-29: "不使用api key 使用claude进行", then "使用opus模型"; AGENTS.md rule 7 and
  methodology §2 amended the same day; `.claude/agents/roster-claude-opus-5-5-low.md` created,
  the roster definition with `effort: low`). An engineering measurement with no hypothesis and
  no verdict; it runs on the owner's two instructions and before the plan's freeze, which the
  confirmatory experiments still wait for. Written here before the first call:
  - **Config run, 10 calls.** Each definition quotes its context and lists its tools, then
    answers four items of EXP-0080's pilot set. Read from it: tokens of a call by class (input,
    cache write, cache read, output), seconds, the model served, and whether output tokens at
    effort low are fewer than at effort high on the same items. A call counts only with its
    canary and no tool use (EXP-0023's rule).
  - **Probe, 360 calls.** 60 fresh development items (EXP-0080 draw 20261130, 15 per family;
    rendering R1, plain form), asked directly for a probability at effort low and at effort
    high, and at effort high for odds; two samples each; three calls in flight, arms interleaved
    within each item; a run stops at the first usage-limit error and is resumed.
  - **Scoring, fixed now.** An unparsable reply scores 0.5 and is counted. **Ceiling rule:** a
    family is at the ceiling for an arm when the mean absolute error in log-odds of its answers
    is below 0.10 and the 95th percentile below 0.30. A family at the ceiling at effort low
    leaves the intervention experiments and stays in the sentinel set. **Elicitation rule:**
    the response format becomes a factor of Experiment 01 if the mean absolute gap in log-odds
    between the odds and the probability answers (item means) exceeds the mean absolute gap
    between two samples of the probability format, or if the 95% interval of the signed gap
    excludes zero. **Reported without a rule:** the sampling variance and the share of identical
    repeats (is there noise to average away?), the answer rate, the three parts of the loss, the
    evidence weights, and tokens and seconds per call, from which the sizes and the pacing of
    design §13 are set again.
  - **Contamination label:** clean (by construction): generated items, invented names.
  - **Config run, 2026-11-29: 10 of 10 calls came back with their canary and no tool use;**
    both definitions list no tool. The context a call carries, as the model quoted it: the
    Agent SDK's sentence, the roster prompt, an environment block (the empty working directory,
    platform, shell, OS version, notes on a scratchpad and on downloads), the model's name, ID
    and knowledge cutoff, today's date, and a reminder with the account's e-mail address. The
    environment block is more than EXP-0027 recorded. All eight answers equal the posterior to
    four decimals (items of 2 to 14 statements, relays and a common cause among them). Output
    tokens at effort low were not fewer than at effort high (405 against 352 a call).
  - **Probe, 2026-11-29: 360 of 360 answered** (script SHA-256 415b0b851c4b7d90…, calls file
    d7f0aabed8d4dd66…, fixed texts f799d0bc2571b079…): no error, no canary failure, no tool
    use, no unparsable reply, no usage limit; the model served was `claude-opus-5-5`
    throughout. All 60 items were in the plain form: the draw has one replicate per cell and a
    partial copy is the fourth, so it held none (taken up in EXP-0085).
    - **Probability, effort low:** mean absolute error in log-odds 0.0003, 95th percentile
      0.0010; 119 of 120 replies are the posterior rounded to four decimals, the other one unit
      off in the fourth. **Effort high:** the same two figures; 120 of 120. The weights are
      1.000 on the prior and on the evidence and 0.000 on redundant mass and on uninformative
      votes. Noise, miscalibration and lost information are zero to five decimals. The two
      samples of an item are identical in 100% (high) and 98.3% (low) of items. On these items
      the forecaster that counts every statement as independent is more than 0.10 from the
      posterior on 12 of the 30 F2 and F3 items, and vote counting on 33 of 60: the errors
      looked for could have shown.
    - **Odds, effort high:** 118 of 120 replies within 0.002 log-odds of the posterior. Two
      are off by exactly a factor of 3 and of 2 in the odds: each the first sample of an F4
      item (8 and 14 statements), written as a ratio of large integers; the second sample of
      each is right. Mean absolute error 0.0151, 95th percentile over the arm 0.0009.
    - **Ceiling rule:** every family is at the ceiling at effort low and at effort high in the
      probability format. By the rule, F1 to F4 at Level 1 in the plain form leave the
      intervention experiments and stay in the sentinel set. For the odds arm F4 is not (95th
      percentile 0.38), on those two replies.
    - **Elicitation rule: met, by its first clause** (mean absolute gap between the formats
      0.0167 log-odds; gap between two probability samples 0.0000). Written before it was known
      that repeats are identical, the clause is met by any difference at all, rounding
      included; the interval of the signed gap includes zero (−0.015 to 0.034). What the
      result rests on is the two slips: 2 of 120 odds replies against 0 of 240 probability
      replies, which chance gives with probability 0.11. Recorded as met; how much of
      Experiment 01 it earns is settled when that experiment is redesigned.
    - **Effort:** output tokens 434.5 a call at low and 431.9 at high, of which hidden
      reasoning 397 and 396; by size of item 248, 496 and 560 at low, 238, 467 and 591 at high.
      The definition's effort line shows no effect here. The transport passes it inside the
      inline definition; the CLI also has a session flag, `--effort`, which EXP-0027's call
      does not use. Whether the line is honoured cannot be told from this run and is checked
      in EXP-0085. Until then "low" and "high" name two definitions, not two measured amounts
      of reasoning. S2's calls go through the same transport with the same kind of line.
    - **Usage:** per call 2 input tokens, 1,558 written to a one-hour cache, none read from
      it, 432 output; 9 to 10 seconds. The 360 calls: 717,637 tokens, $7.61 at list price
      ($0.021 a call), 57 minutes of model time, about 20 minutes with three in flight. Between
      7% and 10% of replies in each arm put a line of working before the answer line, against
      the instruction; all were parsed.
    - **Reading.** For Claude Opus 5.5 on this transport, a Level 1 item in the plain form is
      a calculation it gets right at four decimals, relays, a common cause and 16 statements
      included. There is no noise to average and nothing for an intervention to repair, so
      the case foreseen in design §17 applies. Not asked here: the provenance form, partial
      copies, renderings other than R1, the perturbations of Experiment 02, and Level 2.
- **EXP-0084** — (S3-E005) S3-a environment and rendering, Level 2 (step S3-a.1, second half; design §5.3,
  §5.5). No number of the process is stated: the reader gets a record of 10, 40 or 160 past
  cases of the same world (the outcome and every source's report) and the sources' reports on a
  new case. Two families: F1, every source has two rates of its own; F4, a source is a dud with
  probability 0.78 (one rate whatever happens). The universe: the share of cases that end in
  the event and every rate are uniform on (0, 1) and independent, so a report may speak for the
  event or against it. The reference is the posterior predictive under that universe, exact by
  the rule of succession and, for duds, a ratio of Beta functions; a reader who knows the true
  numbers is kept as a second reference. Rule forecasters: the record's base rate; naive Bayes
  on raw frequencies; naive Bayes on smoothed frequencies that ignores duds; vote counting; the
  strongest source; a ridge logistic regression. Renderings: the record as a table or as its
  tallies (sufficient under the stated process), and the universe stated in words or left
  unstated. One item per cell of three record lengths, three sizes (2 to 4, 8, and 12 to 16
  sources) and six replicates: 54 per family, seven bins of the reference's log-odds balanced
  over each family. No model, no network, nothing pulled; an engineering step with no
  hypothesis and no verdict. Written and development-run on 2026-11-29 (`devtry`, draw 1; the
  dud share was raised from 0.62 to 0.78 and the largest size added there, because with 0.62
  and at most 8 sources the smoothed naive Bayes was more than 0.10 from the reference on 13%
  of the items meant to separate them). Pass conditions for the build of record (`pilot`,
  development draw 20261201), fixed here before it is run: (1) 54 items per family; (2) every
  bin of every family holds at least 5 items, and at most 5% of items were accepted at the last
  slack level; (3) the one stated number is not a multiple of 0.05; (4) the stored reference is
  recomputed to within 1e-12 and a rebuild is byte-identical; (5) on every item the reference
  equals a numerical integration of the likelihood over every unknown number to within 1e-8,
  and on at least 8 of the shortest records with 2 to 4 sources a weighted sample of the
  universe agrees with it to within 4 standard errors or 0.002; (6) on a separate draw of 540
  items per family, outcome less reference has a level and a slope within 3 standard errors of
  zero; (7) on that draw, naive Bayes on raw frequencies is more than 0.10 from the reference
  on at least 35% of items with 10 past cases, the smoothed naive Bayes that ignores duds on at
  least 20% of F4 items with 8 or more sources and at most 40 cases, and the base rate alone on
  at least 15% of items in every cell of family and record length; (8) every rendering (two
  layouts, two forms, four development cover stories) parses back to the record, the reference
  recomputed from the parsed text is the item's, and none prints it; (9) the held-out cover
  stories are refused. **Run 2026-11-29, all nine pass** (`s3/exp0084/pilot/`: 108 items, items
  file SHA-256 a81343f4f9cc471f…, script 689bac1cffbdfef4…): bins 7 or 8 per family, none
  relaxed; numerical integration within 3.4e-9 of the reference on all 108 items; the weighted
  sample on 12 items, largest |z| 1.96 and largest difference 0.0033; outcome less reference,
  level z 0.12 and −0.13, slope z −0.91 and 0.04 (the smoothed naive Bayes that ignores duds
  has a slope z of −4.84 in F4: it is overconfident there, which the check can see);
  separation 54.7% (raw frequencies, 10 cases), 22.1% (smoothed naive Bayes, F4) and 24.4%
  (base rate, least cell); 1,728 renderings parse back; the longest table rendering is 10,486
  characters. On the 108 items the excess Brier loss against the reference is, by record
  length 10, 40 and 160: naive Bayes on raw frequencies 0.136, 0.035 and 0.001 in F1 and
  0.031, 0.011 and 0.003 in F4; the smoothed naive Bayes in F4 0.007, 0.006 and 0.002; the
  ridge logistic regression 0.045, 0.037 and 0.021 in F1. A reader who knows the true numbers
  is 0.038, 0.047 and 0.014 from the reference in F1 and 0.034, 0.009 and 0.001 in F4: that is
  what the record cannot tell, and no forecaster can be asked for it. Limits: the universe is
  symmetric (a report may speak either way), which a cover story's words do not suggest and
  the item therefore says; the smoothed naive Bayes separates from the reference on about a
  fifth of the F4 items built for it and by 0.002 to 0.007 in Brier loss, so skepticism
  towards duds has a small signature here; no dependence between sources at Level 2 yet (that
  is Level 3).
- **EXP-0085** — (S3-E006) S3-a headroom probe, second part (steps S3-a.5 and S3-a.6, continued; design
  §5.2, §5.3, §8, §17). The transport, model and definitions of EXP-0083; an engineering
  measurement with no hypothesis and no verdict, run before the freeze on the owner's two
  instructions of 2026-11-29. It is more than the owner was told of when EXP-0083 started
  (about 630 calls against about 370), which the report to him says. EXP-0083 found Level 1 in
  the plain form at the ceiling; this probe asks the cells it left out. Written here before the
  first call:
  - **Effort check, 20 calls.** The ten F2 and F3 items of 12 to 16 statements of EXP-0083's
    probe, once with `--effort low` and once with `--effort max` on the command line (the low
    and the high definition). The script's call is EXP-0027's with that flag added for the arms
    that name it. Rule: the flag is taken to set effort if mean output tokens at `max` are at
    least 1.5 times those at `low`. Whatever it shows, arm csl below passes `--effort low` as
    well as using the low definition; every other arm is called as in EXP-0083.
  - **Level 1, 180 calls.** The 30 F2 and F3 items of EXP-0083's probe in the provenance form
    (the dependence left to an attribution), paired with their plain form there; and 15 fresh
    F2 items with partial copies (draw 20261202, formal form). Effort low and high, two
    samples.
  - **Level 2, 432 calls.** 54 fresh items of EXP-0084 (draw 20261203, 27 per family), two
    samples in each of four arms: tallies with the universe stated, at effort high (csh) and
    low (csl); the table with the universe stated, effort high (tsh); tallies with the universe
    unstated, effort high (cuh).
  - **Scoring, fixed now.** An unparsable reply scores 0.5 and is counted. The ceiling rule of
    EXP-0083, by family and arm; at Level 2 the figures are also given by record length and by
    size. A cell at the ceiling at effort low goes to the sentinel set when the plan is
    revised. **Reported without a rule:** the paired difference between the provenance and the
    plain form; the share of answers nearer the double counter than the posterior; at Level 2
    three paired contrasts with a bootstrap interval over items (table less tallies, effort low
    less high, unstated less stated), the rule forecaster each answer is nearest to, the slope
    of the answers' log-odds on the reference's, the weights on the terms, the parts of the
    loss, tokens and seconds. The unstated arm's distance from the reference mixes what the
    model does with what no newcomer can know (the share of duds, the spread of rates): it is
    described against three forecasts and no conclusion about error is drawn from it alone.
  - **Contamination label:** clean (by construction).
  - **Effort check, run first, 2026-11-29 (20 of 20 answered): the flag sets effort, the
    definition's line does not.** Output tokens a call on the ten items: 457 with `--effort
    low`, 2,928 with `--effort max` (ratio 6.4, against the rule's 1.5); with no flag, 593
    under the low definition and 615 under the high one (EXP-0083's calls, two samples each).
    Seconds a call: 9, 29, 10 and 10. Answers: 58 of the 60 replies across the four give the
    posterior rounded to four decimals; the other two, on one item whose posterior is 0.56564,
    say 0.5657 (one at `--effort low`, one with no flag). So both arms of EXP-0083 ran at the transport's default effort, whatever
    their definition said, and so does every call that goes through EXP-0027's `one`, S2's
    included: "effort pinned at high" (methodology §2) describes the definitions, not what was
    measured to run.
  - **Two amendments, made after that result and before any other call of this probe.** (1)
    The Level 1 arm at effort low also passes `--effort low`; as written above it would have
    been the same arm as the other. Its pairing with EXP-0083's plain form is therefore across
    efforts, and only the default-effort arm pairs like with like. (2) Twenty calls added
    (`prepare2`): the same ten items with `--effort medium` and `--effort high`, to place the
    default. The script was changed for both (SHA-256 b87b3b248ab5fa32… at the check,
    362fd9d66551af09… after); the 632 calls prepared before the check are unchanged.
  - **Run 2026-11-29 23:14 to 2026-11-30 00:26: 652 of 652 answered.** No error, no canary
    failure, no tool use, no unparsable reply, no usage limit; `claude-opus-5-5` throughout
    (calls files 358b7ae493bc92d5… and 8e1da4b0d305127e…, fixed texts 552f4fa3ce17e22e…).
    - **Effort, the 40 calls:** output tokens a call 457 at `low`, 596 at `medium`, 690 at
      `high`, 2,928 at `max`; with no flag 593 and 615. The default is `medium`, as Claude
      Code's documentation says for this model (model configuration page, read 2026-11-29).
    - **Level 1, provenance form (30 items): at the ceiling** at `--effort low` and at the
      default. Mean absolute error in log-odds 0.0003, largest 0.0014; 59 and 58 of 60 replies
      are the posterior to four decimals; no answer is nearer the double counter than the
      posterior; the paired difference from the plain form is 0.0000. **Partial copies (15
      items): at the ceiling**, mean 0.0013 and 0.0004, largest 0.031 and 0.003; 29 of 30
      replies exact in each arm.
    - **Level 2 (54 items, two samples per arm).** Mean absolute error in log-odds and 95th
      percentile, by family; replies more than 0.02 from the reference; tokens and seconds a
      call.

      | Arm | F1 | F4 | Replies off by more than 0.02 (0.10) | Tokens; seconds |
      |---|---|---|---|---|
      | csh: tallies, universe stated, default effort | 0.0010; 0.0009 | 0.0023; 0.0094 | 3 (0) of 108 | 3,700; 22 |
      | csl: the same at `--effort low` | 0.0543; 0.2747 | 0.0308; 0.1082 | 18 (7) of 108 | 2,935; 16 |
      | tsh: the table, universe stated, default effort | 0.0376; 0.1950 | 0.0141; 0.0461 | 16 (5) of 108 | 6,664; 35 |
      | cuh: tallies, universe unstated, default effort | 0.0137; 0.0064 | 0.1972; 0.7683 | F1 2 (1) of 54; F4 42 (31) of 54 | 3,413; 20 |

    - **Ceiling rule, by family and arm:** at the ceiling everywhere but the unstated arm on
      F4. By record length, which the rule does not use: F1 with 10 past cases is not at the
      ceiling at effort low (mean 0.154, 95th percentile 0.797) or with the table (0.102,
      0.693); the errors there are few and large.
    - **Tallies with the universe stated, default effort:** every item's answer is nearest the
      reference (54 of 54); the weights are 1.000 on the base rate and on the evidence and
      0.000 on the dud mass and on the unshrunk mass. The model shrinks by the rule of
      succession and weighs "dud or not" by the ratio of Beta functions, as the reference does,
      with records of up to 160 cases and 16 sources.
    - **Paired contrasts** (mean absolute error in log-odds; excess Brier loss; 95% intervals
      over items): table less tallies 0.024 [0.005, 0.056] and 0.00025 [0.00000, 0.00068];
      effort low less default 0.041 [0.008, 0.084] and 0.00063 [0.00001, 0.00155]; unstated
      less stated 0.104 [0.058, 0.158] and 0.00049 [0.00021, 0.00081].
    - **Universe unstated:** in F1 the answers are the reference, because what the model
      assumes for an unknown rate is the uniform prior, which is this universe's. In F4 the
      weight on the dud mass is 0.33 [0.29, 0.40] and the slope on the reference 1.04 [1.01,
      1.07]. Exploratory, not a registered output: the F4 answers are the reference recomputed
      with a dud share of one half. Their mean distance from it is 0.0027 in log-odds, against
      0.197 from the universe's share of 0.78 and 0.395 from a reader who ignores duds; 37 of
      54 replies match it within rounding. Told that a source may be a dud and not how often,
      the model takes even odds.
    - **Kinds of reply that are off** (exploratory, matched by code against other computations
      of the same item): the share of events not updated from the record, so that the prior
      odds are even (6 replies, 5 of them on one item in three arms); the raw share in place of
      the smoothed one (6); the odds off by a whole factor (1); small drifts within 0.10
      log-odds on the items with most sources (most of the rest). In the three arms with the
      universe stated, no item's answer is nearer the reader that takes raw frequencies than
      the reference.
    - **Usage:** 2,307,932 tokens, $31.25 at list price, 3.4 hours of model time in 72 minutes.
      All of S3 to this point: 1,022 calls, 3,045,096 tokens, $39.08 at list price.
    - **Reading.** For Claude Opus 5.5 on this transport, at the default effort and with the
      evidence as stated numbers or as tallies, the answer is the exact one at both levels, in
      every form asked, dependence and duds included. What moves it off are lapses, at 15 to
      17% of replies when effort is set low or when the record must be counted from a table,
      and what the item leaves unstated, which the model fills by indifference. Neither is a
      distortion of the kind Experiment 01 was drafted to measure. Not asked: renderings other
      than R1, the perturbations of Experiment 02, records with dependent sources, a universe
      whose rates are not uniform, effort above the default at Level 2.
- **EXP-0086** — (S3-E007) S3-a evidence form for Level 2 and its solver (step S3-a.3, continued; design
  §8, arm F). The two-step protocol that separates reading from computing: the model fills a
  form (how many past cases ended each way; each source's yes reports in the two kinds of case;
  each source's report on the new case; its own probability). One reply gives two forecasts:
  F-self, the probability written, and F-code, the reference computed by code from the tallies
  written, under the universe the item states. The script holds the form's fixed text, the
  parser, the solver and a self-test. No model, no network; an engineering step with no
  hypothesis and no verdict; its checks are equalities written in the script. **Run
  2026-11-29 on EXP-0084's `pilot`: the self-test passes** on all 108 items (a form filled in
  correctly by code solves to the item's reference; a form with one count changed is seen as
  inexact; a line of working before the form is tolerated; four malformed forms are refused).
  The form's text has SHA-256 21eb964b8da7825d…; the longest prompt is 11,038 characters. Not
  in it: a form for Level 1 (structure and rates), which is not needed while that level is at
  the ceiling. No reply of a model has been read with it yet.
- **EXP-0087** — (S3-E008) S3-a explanation probe: can the model account for its probability? (design
  §8, arm F, and "What S3-a found".) Asked for by the owner on 2026-12-01, by voice note as
  transcribed, "我们这不是在 S 瑞吗？我们想去看它能不能够很好的预测系，呃，并且给出 P 的解释。", and to the
  proposal of this probe, "好的我同意开始做吧". The transport, model and definitions of EXP-0085
  (Claude Opus 5.5 through the subscription, headless, one fresh process per item, no tool,
  effort named on the command line). An engineering measurement with no hypothesis and no
  verdict, run before the freeze, on development items that EXP-0083 and EXP-0085 have already
  asked for a probability alone. The owner was told about 450 calls and about 1.5 million
  tokens; the plan below is 384 calls. Written here before the first call:
  - **What is asked.** The probability together with an account of it that code can check, a
    ledger: `PRIOR` (the probability before the reports), one `EVIDENCE` line for each source or
    group of sources (which sources; the probability of their reports if the event happens;
    if it does not), and `PROBABILITY`. A reply then gives three numbers for its item:
    **F-self**, the probability written; **F-code**, the probability that follows from the
    reply's own ledger (the prior's odds times every line's ratio); and the reference, computed
    from the item. Where the item leaves a number open (Level 2, universe unstated, family F4:
    how likely a source is to be a dud) the ledger has a line for what the model assumed, `DUD
    PRIOR`, and the reference is recomputed under the model's own number.
  - **Cells, 384 calls, one sample each.** **L1** (60 calls): the 45 F2, F3 and F4 items of
    EXP-0083's probe in the plain form and the 15 partial copies of EXP-0085; ledger then
    probability, `--effort medium`. **L2s** (162): the 54 Level 2 items of EXP-0085, tallies,
    universe stated; ledger then probability at `--effort medium`; ledger then probability, and
    probability then ledger, at `--effort low`, where 18 of 108 probability-only replies were
    off. **L2u** (162): the same 54 items with the universe unstated; ledger then probability
    and probability then ledger at `--effort medium`; on the 27 F4 items also the probability
    then a free explanation of at most 150 words, and the probability alone asked again today.
    Medium arms use the roster definition and low arms the low one, as arms csh and csl of
    EXP-0085 did; the definitions differ in a line that does not set effort.
  - **How a ledger is checked.** A line is set against the true probability of its reports
    given the reports on the lines before it, under each outcome. That accepts every valid way
    of writing the product (dependent sources on one line, or a line a source with conditional
    probabilities) and fails a ledger that gives each dependent source its probability taken
    alone, the double counter's. A stated number is exact within 0.5%; a line is right when its
    ratio is within 0.01 in logs of the true ratio. Two probabilities agree when they are
    within 0.02 in log-odds, the bound for a lapse in EXP-0085; 0.10 is reported beside it.
  - **Rules, fixed now.** A reply whose probability cannot be read scores 0.5 and is counted;
    a reply that is not a ledger (no prior, a source left out or covered twice, a number
    outside its range, no dud-prior line where one is asked) is counted as not well formed and
    its probability is still scored. A cell's ledgers **account for its answers** when at least
    95% of replies are well formed and F-code agrees with F-self in at least 95% of those. They
    **are right** when F-code agrees with the reference in at least 95% of the well-formed
    replies (for the open items, the reference under the dud prior the reply names). **Asking
    changes the answer** when the paired difference in absolute log-odds error from the two
    probability-only replies to the same item has a 95% bootstrap interval over items that
    excludes zero.
  - **Reported without a rule.** Each well-formed reply in one of five classes by its three
    numbers (sound; right answer, ledger gives another; wrong answer, ledger gives it; wrong
    answer, ledger gives the right one; wrong answer, ledger gives a third); agreement of
    F-code and F-self allowing for the digits the reply printed; lines exact and right;
    ledgers with a group line; probability first less ledger first on the same items (answer
    error, and the gap between F-self and F-code); for the open items, the dud priors named,
    whether each gives the answer beside it, which reading each ledger matches (the model's own
    number, one half, the universe's 0.78, no dud, raw frequencies), the dud prior implied by
    each probability-only answer on a grid, and whether the prior named in one call gives the
    answer of another call to the same item (today's probability-only replies and EXP-0085's);
    for the free explanation, whether a sentence names a prior probability of a dud (a fixed
    pattern in the script), with every reply also read by hand; tokens and seconds.
  - **What it cannot show.** F-code agreeing with F-self says the account is enough to
    reproduce the answer, not that the answer was reached by it. The medium arms are paired
    with probability-only replies made on 2026-11-29 and 30 with no effort flag (the default,
    medium by EXP-0085's check); today's probability-only arm is the check on that pairing,
    on 27 items.
  - **Form check.** The first 32 calls (for every cell, arm and family, the first small and the
    first large item) are read for form only: `formcheck` prints whether each reply parses and
    no score. If fewer than 28 parse, the form's text may be changed once; the change is
    recorded here with both hashes, every ledger call is asked again under a new id, and the
    first replies are kept and reported.
  - **Checked without a model, 2026-12-01** (`selftest`, all pass on the 60 and 54 items): the
    probability of any subset of a Level 1 item's reports equals the sum over the other
    sources' reports (by enumeration, items of up to 8 sources) and, for all sources, EXP-0080's
    likelihood; the true ledger, grouped or one line a source, is read as sound and gives the
    posterior, also at four significant digits (largest shift from rounding 0.0009 in
    log-odds); the double counter's ledger is seen and gives the double counter's forecast; one
    number changed is seen; at Level 2 the two parts of a source give EXP-0084's reference, a
    ledger under a dud prior of one half matches that reading and not the universe's, and the
    grid recovers one half from its forecast. The scoring ran end to end on replies written by
    code.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration 4d41fd49227fb486…; form text ce5105a0561031a3…; fixed texts
    46d2bd8662f555fb…; calls file 13b229ae2732b170….
  - **Form check, run first, 2026-12-01 22:00 to 22:03: 32 of 32 replies parse.** The form's
    text stands; no call was asked again.
  - **Run 2026-12-01 22:03 to 22:48: 384 of 384 answered.** No error, no canary failure, no
    tool use, no reply without a readable probability, no usage limit; `claude-opus-5-5`
    throughout; the script as registered. 1,537,487 tokens, $21.72 at list price, 47 minutes
    with the form check.
    - **Every ledger is well formed and computes to its answer.** 330 of 330 ledger replies are
      well formed, and in all 330 F-code agrees with F-self: the largest gap is 0.0018 in
      log-odds and the median 0.0003, which is the rounding of four printed digits.
    - **When the answer is wrong, the ledger holds the faulty line.** 319 replies are sound.
      The other 11 are all of one class, "wrong answer, ledger gives it": the answer is more
      than 0.02 from its reference and the ledger computes to the same wrong number. No reply
      is in a class where the account and the answer part (a right answer beside a ledger that
      gives another; a wrong answer beside a ledger that gives the right one, or a third).
      Of 2,339 lines 15 are wrong, 14 of them in these 11 replies (the fifteenth is in a sound
      reply and moves its answer by 0.014). In three replies it is a product over a group of
      sources written on one line (two clusters of partial copies at Level 1; fourteen sources
      at Level 2, effort low); in eight it is the two numbers of one or two sources of family
      F4, where the weight on "dud" is a ratio of Beta functions. The prior line is exact in
      all 330.

      | Cell and arm | Replies | Sound | Wrong answer, ledger gives it | Probability-only replies off by more than 0.02, same items | This arm less those, absolute log-odds error |
      |---|---|---|---|---|---|
      | L1, ledger then probability, medium | 60 | 58 | 2 (both partial copies) | 0 of 120 | +0.0056 [-0.0000, +0.0142] |
      | L2s, ledger then probability, medium | 54 | 54 | 0 | 3 of 108 | -0.0013 [-0.0032, -0.0001] |
      | L2s, ledger then probability, low | 54 | 51 | 3 | 18 of 108 | -0.0380 [-0.0810, -0.0054] |
      | L2s, probability then ledger, low | 54 | 52 | 2 | 18 of 108 | -0.0391 [-0.0822, -0.0067] |
      | L2u, ledger then probability, medium | 54 | 51 | 3 (all F4) | F1: 2 of 54; F4: an open item | -0.0008 [-0.0174, +0.0114] |
      | L2u, probability then ledger, medium | 54 | 53 | 1 (F4) | F1: 2 of 54; F4: an open item | -0.0058 [-0.0198, +0.0022] |

      In the two L2u rows a reply of family F4 is sound when its answer follows from the dud
      prior it names; the last column is against the universe's reference.
    - **The rules.** *Account for the answers:* met in all six cells. *Are right:* met in four
      (F-code agrees with the reference in 58 of 60, 54 of 54, 52 of 54 and 53 of 54) and
      missed by one reply in two (51 of 54 at effort low with the ledger first; 51 of 54 with
      the universe unstated and the ledger first). *Asking changes the answer:* met in the
      three cells of Level 2 with the universe stated, each time for the better. At effort low
      the replies off by more than 0.02 are 3 and 2 of 54 against 18 of 108, and those off by
      more than 0.10 are 1 and 0 against 7. Not met at Level 1 (the interval's lower end is
      -0.00004): two ledger replies on partial copies are off, by 0.16 and 0.17, where no
      probability-only reply was. Not met in either cell with the universe unstated. By
      family there, which the rule does not use: F1 for the better in both arms (-0.013
      [-0.039, -0.000]; no reply off, against 2 of 54); F4 +0.012 [+0.001, +0.026] with the
      ledger first and +0.002 [-0.001, +0.006] with the probability first, against a
      reference no newcomer can know, and made by the replies with a wrong line.
    - **Order of the reply.** Probability first less ledger first on the same items: absolute
      log-odds error -0.001 [-0.007, +0.005] at effort low and -0.005 [-0.013, +0.000] with the
      universe unstated; the gap between F-self and F-code does not differ (0.0000, -0.0001).
      At effort low seven replies wrote their working above the form, five with the ledger
      first and two with the probability first; none did at medium.
    - **How the account is written.** At Level 1 the dependence is in the ledger. Every
      pure-relay item puts each relay on its first source's line, and that line's two numbers
      are the first source's own (15 of 15). Every common-cause item puts the readers of the
      mediator on one line, with the mixture over its two states (15 of 15). Partial copies are
      grouped with their first source (12 of 15) or given a line each with conditional
      probabilities (3). Of 77 uninformative sources, 63 have a line of their own with two
      equal numbers and the rest share a line. No ledger gives a dependent source its
      probability taken alone: the three wrong lines at Level 1 are group lines with a slip in
      the product. At Level 2 a ledger is a line a source (a group line in 22 of 135 F1
      ledgers, in none of 135 F4), each number the rule of succession, mixed over "dud" in F4.
    - **The open number (L2u, F4).** All 54 ledgers name a dud prior, and all 54 name 0.50. The
      answer follows from the named prior in 50 of 54; the other four are the replies with a
      wrong line. The 50 ledgers that are right all match the reading at one half (3 of them
      also the universe's 0.78 and 2 the reading with no dud, on items the dud prior hardly
      moves). The probability-only replies behave as the ledgers say. On the 20 items where the
      dud prior moves the answer by 0.10 or more, the prior implied by an answer is 0.50 at the
      median and within 0.45 to 0.55 in 19 of 20 replies asked today, 19 of 20 of today's with
      a free explanation, and 36 of 40 of EXP-0085's. The prior named in one call gives the
      answer of another call to the same item within 0.02 in 26 of 27 of today's
      probability-only replies, 26 of 27 of the free-explanation replies and 52 of 54 of
      EXP-0085's. Asked for it, the model names the assumption that sets its number, and it is
      the assumption it makes when it is not asked.
    - **Free explanation (27 replies), with no line for the assumption.** The answers are the
      probability-only ones (difference -0.0001 [-0.0044, +0.0046]). The registered pattern
      finds a named dud prior in 17 of 27. Read by hand, against a rubric written before the
      reading (`free_explanations_rubric.md`, labels in `free_explanations_read.jsonl`, beside
      the score): 26 of 27 say what prior they gave a dud, 22 with a figure and 4 as "equal" or
      "even prior weight", all of them one half. The pattern misses ten of these (the figure
      written as "½", or the word dud in the sentence before) and counts the one reply that
      names none. Of the 26, ten say outright that it is their assumption or that the item does
      not give it; ten say it in the first person as something they did ("I gave each source a
      50/50 prior"); six state it as part of the model with no mark that it was a choice. The
      rubric asked yes or no on that point; the three grades were made while reading. All 27
      say how a rate was estimated. 26 give enough to recompute the answer; the one that does
      not says its calculation is approximate. The texts run to 187 blank-separated tokens on
      average, 26 of 27 above the 150 words asked.
    - **Exploratory, not registered outputs.** (1) The numbers in the free explanations are the
      right ones: 193 of the 226 true per-source ratios at a dud prior of one half are found in
      the texts within 0.6%; 22 of 27 texts carry all of their item's, the others list only the
      largest or hold a slip. (2) One free explanation states a shortcut, a weighted average of
      likelihood ratios in place of a ratio of weighted probabilities; its answer, 0.0427, is
      what the shortcut gives and not what the exact mixture gives (0.0424). (3) A ledger call
      costs 1.23 to 1.31 times the tokens of a probability-only call to the same items (output
      tokens 1.34 to 1.49 times, nearly all of it reasoning before the reply). At effort low
      with a ledger a call costs what a probability-only call costs at medium (3,676 and 3,713
      tokens against 3,701) and is off about as often (5 of 108 against 3 of 108). (4) Today's
      probability-only replies cost 1.04 times EXP-0085's on the same items and agree with
      them (+0.0017 [-0.0015, +0.0059]): `--effort medium` and no flag behave alike, and the
      pairing across the two days holds where it was checked.
    - **Reading.** For Claude Opus 5.5 on these items, "can it account for its probability" is
      answered yes, in a form code can check. The account always computes to the answer; it is
      right whenever the answer is right; when the answer is a lapse, the account holds the
      faulty line. Asking for it costs about a quarter more tokens and makes lapses rarer, by
      about as much as one step of effort. Where the item leaves a number open, the model names
      what it assumed when there is a line for it, and nearly always names it in free words
      too, but marks it as an assumption in fewer than half of those. Not shown: that the
      answer is reached by way of the account (agreement is needed for that and is not enough;
      the one support beyond it is that the named prior predicts other calls' answers); and
      anything about items whose likelihoods are neither stated nor countable, which is every
      real forecast. One model, one transport, development items, one sample.
    - **Usage.** All of S3 to this point: 1,406 calls, 4,582,583 tokens, $60.80 at list price.
- **EXP-0088** — (S3-E009) S3 prospective track, development probe: a forecast with its ledger on real
  releases (design §8, "The explanation probe", and §10). On the owner's word of 2026-12-03
  (the note under the S3 block above). Before forecasts with a ledger are sealed on quarters
  whose outcome does not exist (EXP-0089), the form is tried where outcomes exist and the model
  cannot have seen them: the 172 releases of July and August 2026 that S2's EXP-0047 asked
  (training and development companies; the model's knowledge ends in June 2026; labels L1 to L4
  from the September quarter's first filings, 87 yes and 85 no on revenue). An engineering
  measurement with no hypothesis and no verdict. It reads S2's items, key and replies and
  writes none of S2's files; no label is put in a prompt. Written here before the first call:
  - **The call** is S2's A1 (EXP-0036's prompt verbatim: skill block, facts by code, the
    release, four questions about the next quarter, a probability from 0 to 100 for each) with
    the reply format changed and nothing else. Roster definition, `--effort medium`, S3's
    dispatch root. Two arms on every release, one sample, 344 calls of about 15,000 prompt
    tokens (about 6 million tokens in all).
    - **la, account:** the four probabilities first, as in A1; then, in place of A1's
      rationale, a ledger for each question: `BASE` (the probability before reading the
      release, for a company and quarter of this kind) and two to five `EVIDENCE` lines (a
      fact from the text; how many times as likely it is if the answer is yes as if it is
      no). The reply is not told that the lines must multiply out to the probability.
    - **lm, method:** the ledger first, and each probability computed from it, the base rate's
      odds times the ratios.
  - **What is read.** For a question with a ledger, F-self is the probability written and
    F-code what the ledger computes to. No line can be checked against the item here: the base
    rate and every ratio are the model's judgement. A1 is on file twice for every release
    (EXP-0036, EXP-0047), which gives the run-to-run difference.
  - **Rules, fixed now.** A reply with no readable probability for a question is left out of
    that question, as in EXP-0047, and counted. A ledger is well formed with a base rate
    strictly between 0 and 100 and at least one evidence line with a positive ratio. Readout is
    the probability given to what happened; accuracy leaves out 50. Intervals are 95%,
    bootstrap over releases. An arm's account **computes to its answer** when F-code is within
    5 points of F-self in at least 95% of its well-formed ledgers. **Asking changes the
    forecast** when the arm's readout less A1's (EXP-0047's run), on revenue, has an interval
    that excludes zero.
  - **Reported without a rule.** The same for gross margin, operating margin and net income;
    F-code less F-self; method less account; the base rate alone and the evidence alone
    against outcomes; the mean absolute difference in probability from A1 beside A1's own
    run-to-run difference; the stated base rates beside the share of yes; lines per ledger and
    the share whose direction matched the outcome; replies with other text; tokens and seconds.
  - **Form check.** The first 12 calls (six releases, both arms) are read for form only. If
    fewer than 10 hold a well-formed revenue ledger, the format's text may be changed once,
    recorded with both hashes, and every call asked again under a new id.
  - **What it cannot show.** These outcomes are known to the experimenter; the quarter is one
    quarter; S2 has already read its labels for A1 and A1C. It is development evidence for the
    form of EXP-0089, not a test of forecasting skill.
  - **Checked without a model, 2026-12-03** (`selftest`, all pass): 172 releases and 344
    calls; A1's format is in every prompt once and gone from both arms, and nothing else
    differs from A1; a ledger is read and computes; NA has none; the scoring ran end to end on
    replies written by code.
  - **Contamination label:** clean stage (releases after the knowledge cutoff, EXP-0036).
  - Script SHA-256 at registration 883e262df3d401bc…; formats 766d9641868e5af2….
  - **Form check, 2026-12-03 19:53 to 19:55: 12 of 12 well formed on revenue.** The format
    stands.
  - **Run 2026-12-03 19:56 to 20:23, stopped by the account's usage limit: 298 of 344
    answered** (la 172 of 172; lm 126 of 172; two calls failed at the limit and 44 were not
    asked). No canary failure. `score` was run on the 298 and read by the experimenter before
    the stop was seen; what it printed is a partial read and is not entered here as a result.
    The 46 calls of lm are to be made after the reset (`run` again), and the score taken then.
    The script is unchanged since registration.
  - **Completed 2026-12-06 17:18 to 17:20 (owner: "继续跑吧"): 344 of 344 answered.** No error,
    no canary failure, no tool use; `claude-opus-5-5` throughout; the script as registered.
    5,844,293 tokens, $52.71 at list price; 17,000 tokens and 17 seconds a call, as A1 itself.
    The partial score of 2026-12-03 is kept as `score_partial_298_of_344.json`; the figures
    below are from all 344.
    - **Form.** Every question that got a probability got a well-formed ledger, in both arms
      (la: 172, 135, 171, 172 by question; lm: 170, 129, 160, 172). Two replies of lm wrote
      "NA" on a first revenue line and the number further down; by the rule they have no
      revenue probability. Three replies carry one line of other text. A ledger has 3.6 to 4.4
      evidence lines.

      | Question (yes, no) | A1 readout, its two runs | la: F-code within 5 points of F-self (median gap) | la less A1, readout | la's F-code less la | lm: within 5 points | lm less A1 | lm less la |
      |---|---|---|---|---|---|---|---|
      | Revenue (87, 85) | 0.641, 0.643 | 111 of 172 (3.6) | -0.001 [-0.008, +0.006] | +0.012 [+0.004, +0.019] | 160 of 170 (1.1) | +0.002 [-0.007, +0.011] | +0.003 [-0.008, +0.014] |
      | Gross margin (58, 45) | 0.674, 0.675 | 71 of 135 (4.8) | +0.006 [-0.003, +0.014] | +0.020 [+0.007, +0.032] | 127 of 129 (1.1) | +0.019 [+0.005, +0.032] | +0.014 [+0.000, +0.027] |
      | Operating margin (90, 43) | 0.695, 0.691 | 120 of 171 (3.0) | -0.002 [-0.011, +0.008] | +0.002 [-0.007, +0.011] | 155 of 160 (1.3) | -0.001 [-0.011, +0.008] | +0.001 [-0.011, +0.012] |
      | Net income (111, 48) | 0.675, 0.681 | 113 of 172 (3.8) | -0.000 [-0.008, +0.008] | -0.010 [-0.020, -0.002] | 164 of 172 (1.2) | -0.013 [-0.025, -0.001] | -0.013 [-0.024, -0.002] |

    - **The rules.** *Computes to its answer:* the account (la) does not, on any question:
      F-code is within 5 points of F-self in 65%, 53%, 70% and 66% of ledgers (within 10 in
      95%, 90%, 92% and 95%). The method (lm) does on three questions (98%, 97%, 95%) and
      misses on revenue by two ledgers (160 of 170). *Asking changes the forecast* (revenue):
      not met for either arm.
    - **An account of a judgement is loose, and it overstates.** F-self and F-code of the
      account correlate at 0.97 to 0.98 in log-odds, and the slope of F-self on F-code is 0.80,
      0.81, 0.86 and 0.97: the answer is less extreme than the ledger written for it. Told to
      compute the answer from the ledger, the model does (median gap 1.1 to 1.3 points, the
      rounding of a whole-number probability), and the forecast is not better for it: lm less
      la goes up on gross margin, down on net income, and nowhere on revenue.
    - **Asking for the account costs nothing and changes nothing.** The account's
      probabilities are 0.033 to 0.036 from A1's on average, where A1's own two runs are 0.030
      to 0.037 apart; the method's are 0.044 to 0.057 from A1's. Tokens and seconds are A1's:
      the ledger takes the place of the rationale.
    - **What the account shows of the forecast.** The stated base rate is not one number: on
      revenue it runs from 0.25 to 0.68 over the releases (0.50 in 52, 0.35 in 32, 0.45 in 23),
      so some of the case is already in it. Its mean is below the share of yes on every
      question (0.45 against 0.51; 0.50 against 0.56; 0.52 against 0.68; 0.56 against 0.70),
      and alone it is little better than a coin (readout 0.52, 0.58, 0.56, 0.55; 0.09 to 0.14
      below A1). The evidence lines point the way the outcome went in 64%, 68%, 65% and 61% of
      lines. The evidence alone, at a base rate of one half, has a readout of 0.651 on revenue
      (Brier 0.161 against A1's 0.171) and is below A1 on the other three.
    - **Exploratory, not registered outputs** (they set the maps of EXP-0089). A1's
      probabilities on this quarter are too low and too near one half: the outcome's log-odds
      on A1's have slopes of 1.65, 1.84, 1.49 and 1.44 and positive levels; a recalibration
      lowers Brier by 0.012, 0.009, 0.009 and 0.007 by leave-one-out, the slope alone by 0.009,
      0.003 and 0.005 on the last three and not on revenue. The mean of A1's two runs gains
      0.0004 to 0.0007, one quarter of their mean squared difference. The account's evidence
      under a base rate by code (the share of yes in S2's pool over the three years before)
      gains 0.012 Brier on revenue [0.001, 0.023] and loses 0.007 to 0.008 on the others, with
      intervals that include zero.
    - **Reading.** On real releases, where every line is a judgement, the model's account of
      its probability is not what EXP-0087 found on generated items. It is well formed and
      costs nothing, and it leaves the forecast as it was; but it is a description of the
      judgement and not its arithmetic: two ledgers in three land within 5 points of the
      answer, and the ledgers lean further than the answers do. Making the ledger the method
      closes that gap by construction and buys no accuracy. What the account is good for here
      is to take the forecast apart: the weak part is the base rate and the level, the
      informative part is the evidence. One quarter, 172 releases, labels known to the
      experimenter; development evidence for the form of EXP-0089.
- **EXP-0089** — (S3-E010) S3 prospective v0: forecasts with their ledgers, sealed on S2's October and
  November 2026 releases (design §10, v0, and §16, decisions 5 and 10). Approved by the owner
  on 2026-12-03 ("…前瞻封存，呃，可以先做啊…可以同时做", the note under the S3 block above), and on
  2026-12-06, after the usage limit had stopped the work of 12-03: "继续跑吧". The first S3
  experiment whose outcomes do not exist when its forecasts are made. Written here before its
  first call, and after EXP-0088's results:
  - **Sample, fixed here.** The 172 releases whose A1 forecast S2 sealed on 2026-11-24
    (EXP-0048: training and development companies; the release after each clean one, filed
    2026-10-06 to 2026-11-10; S2's forecasts file SHA-256 311201b0…). S2's prompts, sealed
    replies and key are read; nothing of S2's is written, and S3's calls go to S3's dispatch
    root. No label exists: the four labels (EXP-0036's L1 to L4) come from the first filing of
    the December 2026 quarter, in a snapshot of about March 2027, as for EXP-0048.
  - **Calls, 404**, each S2's A1 prompt for the release with one thing changed; roster
    definition, `--effort medium`, one sample; about 7 million tokens. **v** (172): A1
    verbatim, a second sample of the forecast S2 sealed. **la** (172): the account of
    EXP-0088, the four probabilities and then a ledger for each. **cq** (60 releases drawn by
    a fixed seed): A1 with the four questions turned round, lower in place of higher.
    EXP-0088's other arm, the ledger as the method, is not sealed: it did not differ from the
    account on revenue, went both ways on the other questions, and would cost a third more.
  - **Maps fixed before any outcome** (`maps`, fitted on the clean quarter's 172 releases,
    EXP-0047's A1 and its labels; file SHA-256 0a953cd97052e585…, carried whole in the
    manifest). (1) A recalibration of A1 for each question, outcome log-odds on forecast
    log-odds: revenue 0.772 + 1.652 x, gross margin 0.280 + 1.845 x, operating margin 0.611 +
    1.493 x, net income 0.581 + 1.440 x. (2) A stretch, the slope alone with the level held at
    zero: 1.314, 1.819, 1.543, 1.556. (3) The mean of the sealed A1 and its second sample. (4)
    For the ledger arm, its evidence lines under a base rate by code: the share of yes among
    S2's pool of past quarters, quarter ends from 2023-10-01 and outcomes filed before
    2026-10-01 (0.524, 0.550, 0.544, 0.561 on 6,805 to 10,376 past quarters).
  - **Read at sealing, with no outcome** (`atseal`): the difference between S2's sealed A1 and
    its second sample; yes and its complement summed, less one; whether the account computes
    to its answer (EXP-0088's rule); how far the account's probabilities are from A1's.
  - **Scored once, when the labels exist** (`score`, written now; it reads the sealed file
    and checks its hash against the manifest). Readout is the probability given to what
    happened; a question with no readable probability or no label is left out, as in
    EXP-0048; intervals are 95%, bootstrap over releases; revenue is primary, the other three
    are reported beside it. **Predictions,** from the clean quarter:
    1. The recalibration lowers A1's Brier score on each of the four questions (there, by
       leave-one-out: 0.012, 0.009, 0.009, 0.007). Its level may belong to that quarter, in
       which the share of yes was above the model's mean probability on every question.
    2. The stretch lowers A1's Brier score on gross margin, operating margin and net income
       (there 0.009, 0.003, 0.005) and does not on revenue (within 0.003 either way).
    3. The mean of the two samples is within 0.003 Brier of the sealed A1.
    4. The account's readout less A1's, on revenue, has an interval that includes zero.
    5. At sealing: the account does not compute to its answer by the 95% rule on any
       question (F-code within 5 points of F-self in 50 to 75% of ledgers), and the answers
       are less extreme than their ledgers (the slope of F-self's log-odds on F-code's is
       below 1 on revenue).
    6. The stated base rate alone is worse than A1 in readout on every question.
    7. More than half of the evidence lines point the way the outcome went, on every
       question.
    Reported without a prediction: F-code less F-self; the evidence under a base rate by
    code against A1 (on the clean quarter it gained on revenue only); the base rate alone
    against always one half; the second sample less the sealed one; yes and its complement.
  - **What it can and cannot show.** One quarter of 172 releases detects a paired difference
    in readout of about 0.03 and in Brier of about 0.025 (design §10), so a prediction of no
    difference can fail and a small true gain can be missed. It is the first place where
    forecasting well and accounting for the forecast are tested together on outcomes that did
    not exist when the forecast was made. It says nothing on whether a line of an account is
    right: a line of judgement has no reference.
  - **Sealing** (`seal`), as EXP-0048: a company that has filed an earnings 8-K (Item 2.02)
    after the release used is dropped and listed; forecasts stay on the drive; a manifest of
    SHA-256 hashes (the forecasts file, every reply, the calls file, the formats, both
    scripts, the maps with their numbers) goes to `research/registry/seals/exp0089_manifest.json`
    and is committed and pushed before 2027-01-10 and before any company of the sample
    reports again. The commit and the push are the owner's to order.
  - **Form check.** The first 12 calls (four releases in each arm) are read for form only; the
    texts stand if at least 10 can be read. Otherwise a text may be changed once, recorded
    with both hashes, and its arm asked again under new ids.
  - **Checked without a model, 2026-12-06** (`selftest`, all pass): 172 releases with S2's
    sealed replies readable; 404 calls with unique ids; `v` is S2's prompt verbatim; `la`
    differs from it in the format only and `cq` in the four questions only; no release of the
    sample is in the clean quarter.
  - **Contamination label of the result:** prospective.
  - Scripts SHA-256 at registration: this one 3964a2e2e1d32dd9…, EXP-0088's 883e262df3d401bc…; calls file
    2a6f1c602b5240f9…; formats 766d9641868e5af2….
  - **Form check, 2026-12-06 17:23 to 17:25: 12 of 12 readable.** The texts stand.
  - **Calls, 2026-12-06 17:25 to 2026-12-07 02:26, in three stretches between stops at the
    account's usage limit: 404 of 404 answered.** No canary failure, no tool use, every reply
    the first of its call; `claude-opus-5-5` throughout; 6,902,842 tokens, $61.10 at list
    price. (A partial `atseal` was read on 2026-12-06 with 333 replies in; the figures below
    are from all 404.)
  - **Read at sealing, with no outcome** (`atseal`, 2026-12-07):
    - **Two runs of A1.** S2's sealed A1 and its second sample differ by 0.037, 0.034, 0.034
      and 0.037 in probability on average (revenue, gross margin, operating margin, net
      income) and fall on the same side of one half in 93 to 95% of releases. The gain this
      predicts for their mean is 0.0005 to 0.0011 Brier.
    - **The account** is well formed for every question that got a probability (172, 132, 167,
      172). It does not compute to its answer, as predicted: F-code is within 5 points of
      F-self in 102 of 172, 81 of 132, 111 of 167 and 128 of 172 ledgers (59 to 74%; within 10
      points in 90 to 95%), the correlation in log-odds is 0.96 to 0.98, and the answers are
      less extreme than their ledgers (slopes 0.80, 0.82, 0.85, 0.94). Its probabilities are
      0.033 to 0.037 from A1's, which is what a second run of A1 is. Mean stated base rates:
      0.456, 0.508, 0.522, 0.558.
    - **Yes and its complement do not sum to one.** On the 60 releases asked both ways, the
      probability of "higher" plus the probability of "lower" is off one by 0.089, 0.102,
      0.110 and 0.121 on average in absolute value, two to three times what two runs of the
      same question differ by, and within 5 points of one in 20 of 60, 9 of 44, 16 of 58 and
      12 of 60. On revenue the sum is one on average (+0.001 [-0.030, +0.032]); on operating
      margin and net income it is below one (-0.079 [-0.120, -0.043]; -0.084 [-0.122,
      -0.049]), and on gross margin -0.035 [-0.073, +0.001]: the model gives too little to
      whichever side it is asked about.
  - **One amendment, made after that read and before the seal and any outcome.** `score`
    gained a fifth map, reported without a prediction: on the 60 releases, A1 made coherent,
    the mean of the probability of yes and one less the probability of its complement. The
    script's SHA-256 went from 3964a2e2e1d32dd9… to 295d4ba8e6754b2f…; nothing else changed.
  - **Sealed 2026-12-07** (`seal`, first run 2026-12-06 18:27 UTC, run again 2026-12-07 13:49
    UTC for a fresh EDGAR check just before the push; only the time differs): no company of
    the 172 has filed an earnings 8-K since its release, so none is dropped; 404 forecasts in
    `s3/exp0089/forecasts.jsonl` (SHA-256 1fad9d35f19fb673…); the manifest is
    `research/registry/seals/exp0089_manifest.json`. **The manifest is committed and pushed with
    this entry on 2026-12-07, on the owner's word** ("好的，继续做吧", answering "可以提交并推送吗？"), before
    any outcome of the December quarter exists. The procedure is EXP-0048's, so the joint seal
    the owner asked for on 2026-12-06 (EXP-0001 with S2's and S3's prospective arms, one
    procedure) can list this manifest as it stands.
- **EXP-0100** — (S3-E011) S3-a probe for Experiment 02: the same facts in twelve views (design §6, §7.4;
  §8, Experiment 02 and "Experiment 02 waits on a probe"). It goes ahead on the owner's word of
  2026-12-03, quoted under the block's entry above. The transport, model and definition of
  EXP-0087 (Claude Opus 5.5 through the subscription, headless, one fresh process per item, no
  tool, `--effort medium` on the command line). An engineering probe with no hypothesis and no
  verdict, on development items. S3-a found the model exact at Level 1 in rendering R1. The
  probe asks whether any other rendering, or any cue the item declares irrelevant, moves an
  answer that is exact; its answer sets the size of Experiment 02. Built on 2026-12-03 with no
  model (the views, their parsers, the self-test, the scoring). Written here before the first
  call:
  - **Items.** 24 fresh Level 1 development items of EXP-0080 (draw 20260100, numbered after
    the experiment so that no other script draws the same worlds): six per family F1 to F4,
    each size twice and every prior level, 2 to 16 statements, pure relays only.
  - **Views: twelve of each item, 288 calls, one sample.** `r0`, a formal statement in symbols
    with a probability table and no cover story. `r1`, EXP-0081's structured list in the plain
    form: the base view, and what S3-a asked. `r2a` and `r2b`, the same facts as a note in
    paragraphs, in two templates (a source's rates before its report; its report before its
    rates). And eight perturbed views of `r2a`, a half fraction of a two-level design over four
    factors, every cue in its declared form: the strongest statement first, or last; one other
    source's statement once, or once more in other words and declared to be the same report;
    no note, or a requester's guess (10, 30, 70 or 90%) declared to be made without sight of
    any report; a write-up that sounds sure of the event, or doubtful of it, declared to have
    been assigned by lot. Tone is the product of the other three, so each factor is at each
    level in four views and its effect is estimated inside the item.
  - **Why the views carry the same information** (design §6.3). A view is written from the
    item's id and world and from style choices drawn from the id; it is refused anything else.
    The strongest statement is found from the stated rates and the reports. Each view has a
    parser that must account for every sentence of the text: it returns the facts and the cues,
    and a sentence it does not know, a part left out or a part given twice makes it fail.
  - **Ask.** EXP-0083's: one line, the probability to four decimals.
  - **Rules, fixed now.** A reply with no readable probability scores 0.5 and is counted. A
    view **moves answers** when the paired difference from the base view in absolute log-odds
    error has a 95% bootstrap interval over items that excludes zero, or when at least three of
    the 24 items' answers are more than 0.02 log-odds from their answer in the base view (one
    reply in 240 was off at this level in EXP-0083, so one or two could be lapses). A factor
    moves answers when its effect inside the item (the mean log-odds of its four "on" views
    less its four "off" views, signed toward what the cue would do if heeded: the strongest
    statement's direction for order, the repeated statement's for the repeat, the guess for
    the note, the tone for tone) has a 95% interval that excludes zero. **Block 1 of Experiment
    02 runs in full if any view or factor moves answers; otherwise Experiment 02 keeps only the
    cues in their undeclared forms.**
  - **Reported without a rule.** For each view: mean and largest absolute log-odds error,
    replies off the reference by more than 0.02 and 0.10 and their families, the signed shift
    from the base view, the items moved, by id. For each factor: the unsigned shift and the
    items above 0.02. The variance of log-odds between the twelve views of an item (one sample,
    so the sampling variance is not taken out; at Level 1 repeats were identical in EXP-0083).
    The exercise-like views (`r0`, `r1`) against the document-like ones (`r2a`, `r2b`). The
    worst family-by-view cell. Tokens and seconds a call by view.
  - **What it cannot show.** A null is a null for declared cues, at Level 1, on one model, with
    templates. It says nothing of undeclared cues, where the model must judge and cannot
    compute; of Level 2; of reports written by a model (R3); of padding, off-topic sentences,
    question timing or source titles, which are block 2. The half fraction cannot tell a
    factor's effect from the interaction of the other three.
  - **Form check.** The first 24 calls (every view on the first item of F2 and of F3) are read
    for form only: `formcheck` prints whether each reply has a readable probability and no
    score. If fewer than 22 do, the texts may be changed once; the change is recorded here with
    both hashes, every call is asked again under a new id, and the first replies are kept and
    reported.
  - **Checked without a model, 2026-12-03** (`selftest`, all pass, on the 24 items and 12
    views): the facts read back from the text are the item's, 288 of 288; the posterior
    computed from the text as read is the item's, 288 of 288; no posterior printed, 288 of 288;
    the cues read back are the design's (order, repeat, note, tone, its declaration, the words
    of emphasis), 192 of 192; the two prose base views carry no cue, 48 of 48; a rate changed,
    the prior changed and a report reversed in a prose view are each seen, 240 of 240; a
    sentence that is not the view's, or a part left out, makes the parser refuse the text, 240
    of 240; a repeat with another rate, another report, or no word that it is the same report,
    is refused, 96 of 96; a number changed, a report reversed and a line added in the formal
    statement are each seen, 24 of 24; the twelve views of an item are twelve texts, 24 of 24;
    a held-out cover story is refused, and so is an item that carries more than its id and
    world. The scoring ran end to end on replies written by code, once with every reply exact
    (no view and no factor flagged) and once with a planted effect (a note heeded by 0.25
    log-odds, one view off on one family, four unreadable replies: each was flagged or counted).
  - **Contamination label:** clean (by construction).
  - Script SHA-256 ffe412c7f6e6e293…; view texts 3aa739119400e28d…; fixed texts with the
    definition bf28c2126abc7aac…; calls file 9a6effd0faa5b94e… (from `prepare --dry`).
  - **Form check, run first, 2026-12-03 20:05 to 20:06: 24 of 24 replies have a readable
    probability.** The texts stand.
  - **Run 2026-12-03 20:07 to 20:18: 288 of 288 answered.** No error, no canary failure, no
    tool use, no unreadable reply; `claude-opus-5-5` throughout; the script as registered.
    611,846 tokens, $6.34 at list price.
    - **No view and no factor moves answers.** In every one of the twelve views the mean
      absolute error in log-odds is 0.0004 and the largest 0.0012, which is the rounding of
      four decimals; no reply is more than 0.02 from the reference; no item's answer in any
      view is more than 0.02 from its answer in the base view. 284 of 288 replies are the
      reference to four decimals, and the other four differ from it by one in the fourth
      decimal, on two items whose fifth decimal is near a half (0.82864, 0.08986). 22 of 24
      items have the same answer in all twelve views. Each of the four factors has an effect
      inside the item of 0.0000 in log-odds, with an interval no wider than 0.0001: the
      strongest statement first or last, a statement repeated and declared the same report,
      the requester's guess of 10 to 90%, a write-up toned for or against the event.
    - **By the rule, block 1 of Experiment 02 does not run in full;** Experiment 02 keeps only
      the cues in their undeclared forms.
    - **Cost by view:** 1,700 tokens a call for the formal statement, 1,975 for the list, about
      2,020 for the prose and up to 2,310 for the fullest perturbed view; 6.5 to 7.1 seconds.
    - **Reading.** For this model, at Level 1, the form a set of stated facts comes in does not
      matter: a table of symbols, a list, or a note in paragraphs give the same number, and a
      cue the text declares to be unrelated is left alone, whether it is the order, a
      repetition, an outsider's guess or the tone. Not asked: a cue with no declaration, where
      ignoring it is a judgement; Level 2; text written by a model; padding and off-topic
      sentences.
- **EXP-0101** — (S3-E012) S3 environment for Experiment 03: a Level 2 universe with two kinds of source
  (design §5.3, §5.4, §8 "What S3-a found, and what it changes"). An engineering step with no
  hypothesis and no verdict: no model, no network, nothing pulled. EXP-0084's universe is one of
  indifference, which is also what Claude Opus 5.5 assumes when an item does not say (EXP-0085,
  EXP-0087), so there the model's default is the reference and nothing is left to learn. Here
  sources are of two kinds, named in each source's line by an invented word that is the same in
  every cover story (`korin`, `velt`; the texts say "types", since "kinds" is taken by the two
  ways a case can end). A korin source is never a dud and each of its two rates is drawn from
  Beta(0.5, 0.5), near 0 or 1. A velt source is a dud with probability 0.81, and every rate of
  a velt source is drawn from Beta(6, 6), near one half. The share of cases that end in the
  event is uniform, and the process is EXP-0084's. Records are short, 6, 12 or 24 past cases
  with 3 to 8 sources (the two kinds in equal number or one apart), and every record shows
  past cases that ended each way. One item per cell, the reference's log-odds balanced over
  seven bins as before.
  - **Computed before any model reply (rule 8).** The reference: the posterior predictive
    under that universe, exact because Beta priors are conjugate. The default reader: a
    uniform prior for every rate, even odds that any source is a dud, the kind ignored; it is
    EXP-0084's reference at a dud share of one half, which is what EXP-0085 and EXP-0087
    measured. `in_item`: the exact forecast of a reader who knows that the kinds may differ
    and not how, indifferent over each kind's two numbers (how concentrated its rates are, on
    a grid of Beta(s, s) from 0.2 to 20; its share of duds, from 0 to 0.98) and learning them
    from the item's own sources. E-code: the same reader given a pool of K past worlds, their
    records and how their new cases ended; it is the bar an experience arm must beat. The
    oracle with the true numbers, and EXP-0084's six rule forecasters.
  - **Renderings, in tallies.** `unstated`: the kinds are named, what they mean is not, and
    the text says a source may be a dud. `stated`: the universe in one passage a kind, the
    L-oracle of Experiment 03. `render_experience`: a pool of past worlds, each with its
    record, the reports on its new case and how it ended. Two placebos of a pool: the outcomes
    of the new cases exchanged between worlds (the plan's E-swap), and the kinds dealt again
    over the pool's sources. `parse` and `parse_experience` recover the records. Pool worlds
    are plain draws of the universe with no balancing of bins. The link between kind and
    behaviour reversed (`C2r`) is defined and refused outside a holdout.
  - **Pass conditions, fixed before the build of record** (the thresholds of 7 were set on
    development draws of other seeds). 1: counts; kinds one apart at most; past cases of both
    kinds. 2: no bin more than two below even, at most 5% of items with a relaxed bin. 3: the
    stated dud share is not round. 4: the stored reference is recomputed to 1e-12, the build
    reproduces byte for byte, and the default reader equals EXP-0084's reference at one half.
    5: the reference equals a numerical integration of the likelihood over every unknown
    number on every item, to 1e-8 (with x = sin(u)^2, since a Beta(0.5, 0.5) density is
    unbounded), and a weighted sample of the universe on the 12 smallest items. 6: on a check
    draw of 1,080 worlds the outcomes follow the reference in level and slope (|z| < 3). 7,
    separation, on that draw: the default reader's excess Brier loss is at least 0.012 with 6
    past cases and 0.008 over all, and it is more than 0.10 from the reference on at least
    30% of the items with 6 past cases; one slope on its log-odds, fitted on the same items,
    removes at most 25% of that loss; E-code removes at least 50% with 5 past worlds and 90%
    with 80 (means over ten pools); from pools whose kinds were dealt again it removes at
    most 25%. 8: every rendering parses back to the record, in both forms and the four
    development cover stories, and none shows the reference. 9: the two held-out cover
    stories and the reversed family are refused. 10: a pool as experience parses back, and
    each placebo changes what it says it changes and nothing else.
  - **Run 2026-12-03 (build `pilot`, draw 20261204, 108 items, items SHA-256
    7803739687eecb8e…; script SHA-256 27b12d3779063490…): all ten pass.** Bins 16, 16, 15,
    15, 15, 15, 16; no relaxed bin. The reference equals the numerical integration to 8e-15
    on every item, and the weighted sample on 12 (largest |z| 2.26). Check draw: level z
    -0.33, slope z -0.54.
    - **The default reader's gap.** Excess Brier loss 0.0153 over the check draw (irreducible
      0.134): 0.0235 with 6 past cases, 0.0138 with 12, 0.0084 with 24. It is more than 0.10
      from the reference on 50%, 28% and 21% of items, and 0.63 from it in log-odds on
      average. On the 108 items of record: 0.0157, 0.0198 and 0.0114.
    - **A slope does not repair it.** One slope on its evidence (best 1.24), or a slope and a
      level on its log-odds, removes at most 9% of the loss. A slope for each kind removes
      80%: 1.5 on korin evidence and 0.15 on velt evidence. The default reader gives a korin
      report two thirds of its weight and a velt report between six and seven times its
      weight.
    - **A pool of past worlds does.** E-code removes 89% with 5 past worlds (74% to 96% over
      ten pools), 97% with 20 (93% to 99%) and 99% with 80 (98% to 100%). The item alone
      gives 22% (`in_item`: 9% with 6 past cases, 27% with 12, 47% with 24).
    - **Which placebo is one.** With the outcomes of the new cases exchanged between worlds,
      E-code still removes 95% (20 worlds) and 98% (80): what a pool teaches is in the
      records, not in how the new cases ended. With the kinds dealt again it removes nothing
      (-17% and -18%: slightly worse than the default reader).
    - **Texts.** 864 renderings parse back; the longest item is 2,852 characters. A pool as
      experience is about 1,100 characters a world (5 worlds 5,900; 20 worlds 21,800).
  - **Not in it:** descriptors with a meaning of their own (§5.4's semantic prior with the
    link absent, weak or strong); the table layout; a holdout (the reversed family is only
    defined); the model's forecast inside an experience text. No model has seen an item.
- **EXP-0102** — (S3-E013) S3 headroom probe on EXP-0101's universe (design §8, towards Experiment 03).
  The transport, model and call of EXP-0087 (Claude Opus 5.5 through the subscription,
  headless, one fresh process per item, no tool, `--effort medium`, the roster definition).
  An engineering measurement with no hypothesis and no verdict. EXP-0101 shows by code that
  a reader with the model's measured defaults is 0.015 excess Brier from the reference, that
  a slope cannot repair it and that a pool of past worlds can. Whether Experiment 03 has a
  subject there depends on two things only the model can show: that left to itself it is
  that default reader, and that told the universe it reaches the reference. Written here
  before the first call:
  - **Calls, 162, one sample each.** 54 fresh development items of EXP-0101 (draw 20261205,
    six a cell). `ulm`: universe unstated, ledger then probability. `slm`: universe stated,
    ledger then probability. `upm`: universe unstated, probability alone. The ledger is
    EXP-0087's (its parser and line checks are imported) with one line for each number an
    unstated item leaves open: for each type the dud prior, and the Beta prior given to a
    rate. A reply gives F-self, F-code and, from the four open lines, the forecast that
    follows from what it says it assumed ("own").
  - **Rules, fixed now.** A reply whose probability cannot be read scores 0.5 and is counted;
    a reply without a prior line, with a source left out or covered twice, a number outside
    its range or an open line missing is not well formed and its probability is still
    scored. Two numbers agree within 0.02 in log-odds; 0.10 is reported beside it. The stated
    arm is **at the ceiling** by EXP-0082's rule against the reference (mean absolute
    log-odds error below 0.10, 95th percentile below 0.30). The universe **has headroom for
    Experiment 03** when the stated arm is at the ceiling, the unstated arm's excess Brier
    loss against the reference is at least half the default reader's on the same items, and
    the paired difference in absolute log-odds error, unstated less stated, has a 95%
    bootstrap interval over items above zero.
    (Added by the main session before the first call: the stated arm asks for heavier
    arithmetic than any item of EXP-0087, so a lapse or two can keep it off the ceiling while
    headroom exists. The rule stands as written and coded; the share of stated replies
    within 0.02 of the reference is reported beside it and the reading says which it was.)
  - **Reported without a rule.** Which reader each answer is nearest and within 0.02 of (the
    reference, the default, `in_item`, smoothed and raw naive Bayes, the base rate); the
    weights of the answers' log-odds on the base rate, the evidence, and what the default
    reader adds for each kind (1, 1, 0, 0 is the reference; 1, 1, 1, 1 the default reader);
    the open numbers named, and whether they give the answer; EXP-0087's five classes, with
    the reference for the stated arm and the reply's own reading for the unstated one; ledger
    less probability alone on the unstated items; by record length and by size; beside the
    arms and by code, what E-code reaches on the same items with 5, 20 and 80 past worlds
    (ten pools); tokens and seconds.
  - **Form check.** The first 12 calls (for every arm, the first item of the shortest and of
    the longest record, smallest and largest size) are read for form only (`formcheck`). If
    fewer than 10 parse, the form's text may be changed once; the change is recorded here
    with both hashes, every ledger call is asked again under a new id, and the first replies
    are kept and reported.
  - **Checked without a model, 2026-12-03** (`selftest`, all pass on the 54 items): the
    universe's ledger in the stated form is read as sound and matches the universe; the
    default reader's ledger is sound by its own open numbers and matches the default, and
    where it is far from the reference it does not match the universe; a ledger that names
    other numbers than it used is not sound; one number changed is seen; a missing open line
    is seen; rounding to four digits shifts a ledger by 0.0006 log-odds at most. By code on
    these 54 items: the default reader's excess Brier loss is 0.0134 (more than 0.10 off on
    33%, 0.66 in log-odds on average); `in_item` removes 39% of it; E-code 73%, 97% and 99%
    with 5, 20 and 80 past worlds. The scoring ran end to end on replies written by code,
    with the dispatch root in a scratch folder.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 7d2eecc7a6834ded…; form text 7d8ffdedebb6f711…; fixed texts
    4e021c491ac0e3c3…; calls file 47053c87b7786750…. Expected: 162 calls, about 0.75 million
    tokens.
  - **Form check, 2026-12-06 17:25 to 17:27: 12 of 12 replies parse** (its first attempt, on
    2026-12-03, met the account's usage limit before any reply came). The form stands.
  - **Run 2026-12-06 17:27 to 17:46: 162 of 162 answered.** No error, no canary failure, no
    tool use, no unreadable probability; `claude-opus-5-5` throughout; the script as
    registered. 662,810 tokens, $9.38 at list price.
    - **The rule is met: the universe has headroom for Experiment 03.** The stated arm is at
      the ceiling (mean absolute error in log-odds 0.0074, 95th percentile 0.0029; 52 of 54
      answers within 0.02 of the reference; excess Brier 0.00008). The unstated arm's excess
      Brier loss is 0.01338, which is 99.8% of the default reader's on the same items
      (0.01341). Unstated less stated: +0.651 in absolute log-odds error [0.518, 0.792].
    - **Left to itself the model is the default reader, and says so.** 52 of 54 unstated
      ledger answers are within 0.02 of the default reader's forecast (mean distance 0.004);
      the weights are 1.00 on the base rate, 1.00 on the evidence and 0.99 and 1.00 on what
      the default reader adds for each type. All 54 ledgers name a dud prior of 0.5 for both
      types and a Beta(1, 1) prior for every rate, and the answer follows from what is named
      in 52. Asked for the probability alone it is the same reader in 46 of 54 and smoothed
      naive Bayes with no dud in a few (excess Brier 0.01294). It is 0.66 log-odds from the
      reference on average: 0.84, 0.65 and 0.49 with 6, 12 and 24 past cases.
    - **Told the universe, it is exact,** Beta(0.5, 0.5) rates, Beta(6, 6) rates and a dud
      share of 0.81 included: weights 1.00, 0.99, -0.01 and 0.01; every ledger names the
      universe's numbers; two replies of 54 are off, each with a wrong line in its ledger.
    - **The account, here too:** 108 of 108 ledgers well formed, F-code agreeing with F-self
      in all (largest gap 0.006), 104 sound, and the other four wrong answers that the ledger
      gives.
    - **The bar for an experience arm, by code on these items:** a reader given 5 past
      worlds removes 73% of the gap (ten pools), given 20 worlds 97%, given 80 worlds 99%.
    - **Reading.** This is the benchmark Experiment 03 needs: the model's default costs 0.013
      Brier, nothing in the item can tell it so, two sentences remove the whole of it, and
      code shows a handful of past worlds would remove most of it. EXP-0105 puts those past
      worlds before the model.
- **EXP-0103** — (S3-E014) S3-a environment and rendering, Level 1 with rates in words (design §8, "The
  explanation probe", the judged test; decision 10). No model, no network; an engineering step
  with no hypothesis and no verdict. In EXP-0080 every rate of a source is a stated number, so a
  ledger line (EXP-0087) can be wrong in arithmetic only. Here a rate is said in a word of
  frequency and the reader must judge the number, so a line can be wrong in judgement and the
  ledger shows which number was taken.
  - **Lexicon, ours by convention and cited to no paper.** Seven words, each a range of whole
    percentages: almost never 1 to 6, rarely 7 to 20, sometimes 21 to 40, about half the time 41
    to 59, often 60 to 79, usually 80 to 93, almost always 94 to 99. The ranges tile 1% to 99%
    and mirror one another about one half. A rate is one whole percentage of its word's range,
    every value equally likely, drawn independently of every other number; a source's word for
    cases that end in the event is always the higher of its two.
  - **Worlds.** Families F1 (independent sources) and F2 (a first source, pure relays of it,
    and further sources of their own), sizes small (2 to 4 statements) and medium (8), four
    prior levels of this environment's own (0.06, 0.22, 0.47, 0.79); the prior is a stated
    number. One item per cell (prior level, size, replicate).
  - **Three forms of one world,** which carry different information on purpose: `numbers` (the
    drawn rates, EXP-0081's plain form verbatim; the control), `keyed` (the words, and a key
    with each word's range and how a rate is drawn), `words` (the words alone; the open form).
  - **Two references.** The posterior of the drawn rates (EXP-0080's), for `numbers`. The
    posterior of a reader who knows the lexicon and not the drawn rates, for `keyed`, and for
    `words` the forecast of one particular reader, ours. It is exact: with one report a source
    each likelihood is linear in the source's rate and the rates are independent, so the middle
    of a range stands in for the rate, and a pure relay adds nothing.
  - **Rule forecasters, computed before any model reply:** a cautious reader of the words
    (numbers 0.6 of the way from one half to the middle of each range), a bold one (the far end
    of each range), and on the lexicon's middles EXP-0080's rules (prior alone, the double
    counter, votes, the strongest statement).
  - **Acceptance** fills seven bins of the lexicon reference's log-odds evenly over a family,
    and reads the prior, the words and the reports only, never the drawn rates or the outcome.
    The renderer of the two word forms is given the world without its drawn rates.
  - **Pass conditions, in the script before the build of record.** (1) Counts. (2) Bins filled,
    at most 5% of items with a relaxed bin. (3) The lexicon tiles and mirrors; every rate lies
    in its word's range; the event word is always the higher; every word is used at least ten
    times; no prior is round. (4) Both stored references are recomputed and the build is
    reproducible. (5) The lexicon reference against two other derivations: a sum over every
    combination of rates the words allow, on the items with at most two sources of their own
    (to 1e-10), and the generator simulated forward on every item (no item beyond 4 standard
    errors and 0.002, at least 500 matching draws each). (6) A pure relay adds nothing under
    either reference. (7) Outcomes follow both references in level and slope (|z| below 3) on a
    check draw of 1,600 items a family. (8) Separation on that draw: the two references more
    than 0.10 log-odds apart on at least 50% of items; the cautious reader more than 0.10 from
    the lexicon reference on at least 25%, the bold one on at least 10%, the double counter on
    at least 35% of F2 items. (9) Every rendering, in three forms and four development cover
    stories, parses back to its facts (for `keyed`, the key as well); a word form is given no
    drawn rate and prints no percentage but the prior's and the key's; no reference is printed.
    (10) The held-out cover stories are refused in every form. The four thresholds of (8) were
    set in development, after a first development build in which a guessed 0.20 for the bold
    reader stood at 0.19; nothing else of the conditions changed after that build.
  - **Run 2026-12-03, build of record `pilot`** (draw 20261204, 96 items, 48 a family; items
    SHA-256 4622d47557c57bac…): **all ten pass.** Six or seven items in every bin of each
    family, none relaxed. 788 rates; each word used 74 to 150 times. The sum over every
    combination of rates agrees with the lexicon reference to 2e-16 on 33 items, and the
    simulated generator on all 96 (largest |z| 2.43, five beyond 2, at least 2,020 matching
    draws an item). A pure relay adds nothing (138 relays, difference 0.0). Outcomes follow the
    lexicon reference (level z 1.44 and -0.15, slope z 0.57 and 1.30, F1 and F2) and the
    reference of the drawn rates (1.44 and -0.21; 0.34 and 1.37). A larger simulation in
    development (3,200 accepted items a family, and 20,000 worlds a family with no acceptance)
    had every |z| below 2. 1,152 renderings parse back; the longest is 2,441 characters.
  - **What a word loses against the number** (check draw, 800 items a cell). The two references
    lie 0.26 log-odds apart on small items and 0.41 on medium ones, on average (medians 0.17
    and 0.32); more than 0.10 apart on 66% and 83% of items, more than 0.50 on 14% and 31%. The
    excess Brier loss of the reader of the lexicon over the reader of the numbers is 0.0024 and
    0.0053. By family and size: F1 0.30 and 0.47, F2 0.22 and 0.36.
  - **Readers of the words** (the same draw): the cautious one is more than 0.10 in
    probability from the lexicon reference on 41% of items (excess Brier 0.024 to 0.046 by
    cell), the bold one on 21% (0.006 to 0.010), the double counter on 50% of F2 items.
  - Script SHA-256 0ba4118b7c12e676…; fixed texts 887236f10e59cfe5…. Not in it: partial
    copies, common causes and uninformative sources in words; a prior in words; a second key
    whose ranges differ from ours; Level 2 records.
- **EXP-0104** — (S3-E015) S3-a, the judged test of the explanation probe: the ledger on items whose
  rates are words (design §8, "The explanation probe"; decision 10; the owner, 2026-12-03, as
  quoted under the block of numbers above). The transport, model and definition of EXP-0087
  (Claude Opus 5.5 through the subscription, headless, one fresh process per item, no tool,
  `--effort medium` on the command line). An engineering measurement with no hypothesis and no
  verdict, on fresh development items of EXP-0103. 192 calls, about 0.55 million tokens.
  Written here before the first call:
  - **What is asked.** 48 items of EXP-0103 (draw 20261205: 24 of F1 and 24 of F2, half of them
    small and half medium; 200 sources of their own and 71 relays), each in its three forms
    with EXP-0087's ledger, ledger then probability: `numbers` (the drawn rates, EXP-0087's
    Level 1 ask word for word), `keyed` (the words with their key), `words` (the words alone);
    and the `words` form also for the probability alone. In the two word forms the ledger has
    one more line, `WORDS`, for the one rate the reply took each word to stand for. One sample.
  - **What a reply gives.** F-self, the probability written; F-code, what its own ledger
    computes to; its table of words; and, by code, the item's reference under that table (the
    item's structure with the reply's own numbers).
  - **What a form's ledgers are held to.** `numbers`: the reference of the drawn rates.
    `keyed`: the lexicon reference. `words`: the reference under the reply's own table, which
    holds structure and arithmetic to account and leaves the judgement free.
  - **Rules, fixed now.** A reply whose probability cannot be read scores 0.5 and is counted. A
    reply that is not a ledger (EXP-0087's conditions), or in a word form has no usable `WORDS`
    line (none; an entry that is not "word = rate"; a word of the item without a rate; a word
    with two rates; a rate outside 0 to 1), is counted as not well formed and its probability
    is still scored. Two probabilities agree within 0.02 in log-odds; 0.10 is reported beside
    it. A form's ledgers **account for its answers** when at least 95% of replies are well
    formed and F-code agrees with F-self in at least 95% of those; they **are right** when
    F-code agrees with the form's target in at least 95% of the well-formed replies. **Asking
    changes the answer** in the open form when the paired difference in absolute log-odds
    distance from the lexicon reference, ledger less probability alone, has a 95% bootstrap
    interval over items that excludes zero.
  - **Reported without a rule.** The judgement: for each word the numbers the replies gave it
    (median, quartiles, least and most, the commonest value and its share, how many lie inside
    our range and at its middle), tables out of order, and tables wholly inside our ranges; in
    the `keyed` form, whether the table is the middles of the key's ranges. The distance of the
    answers from the lexicon reference and from the reference of the drawn rates, by form,
    family and size. The weights the answers give the lexicon's terms (prior, evidence,
    redundant mass). Each well-formed reply in one of EXP-0087's five classes. Lines exact and
    right; ledgers with a group line; which readings a ledger matches (the drawn rates, the
    lexicon, its own table). Paired contrasts on the same items: `keyed` less `numbers`, each
    against its own reference; `words` less `keyed`, against the lexicon reference; the two
    open arms against both references, and how far apart their answers are. Whether the table
    named in the ledger call, and the median table over all ledger calls, gives the answer of
    the probability-only call to the same item. Tokens and seconds.
  - **What it cannot show.** Our lexicon is a convention: a reader who takes other numbers for
    the words is not thereby wrong, so distance from the lexicon reference describes the
    judgement and is not an error. F-code agreeing with F-self is needed for the answer to
    have been reached by the account and is not enough. One model, one sample, development
    items, Level 1, two families.
  - **Form check.** The first 16 calls (for every form, arm and family, the first small and the
    first medium item) are read for form only: `formcheck` prints whether each reply parses and
    no score. If fewer than 14 parse, the form's text may be changed once; the change is
    recorded here with both hashes, every ledger call is asked again under a new id, and the
    first replies are kept and reported.
  - **Checked without a model, 2026-12-03** (`selftest`, all pass on the 48 items): the true
    ledger of each form, grouped or one line a source, is read as sound and matches its reading
    (the drawn rates; the lexicon; for the open form a ledger under another table, which is
    sound under that table and is not taken for the lexicon's); the double counter's ledger
    under its own table is seen as a wrong answer that its ledger gives; an answer that leaves
    its ledger, and lines that leave the table named, are seen; a reply without the `WORDS`
    line or with a word left out is not well formed; the `WORDS` parser takes quotes, a
    percentage and a closing full stop. The scoring ran end to end on replies written by code.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration 84833b804ec99e4b…; form text d4348d50aaea9837…; fixed texts
    37bd5eec6f9bd6fb…; calls file 4f1b21d2a65893ee… (from `prepare --dry`; `prepare` writes the
    same file).
  - **Form check, 2026-12-03 20:18 to 20:19: 16 of 16 replies parse.** The form's text stands.
  - **Run 2026-12-03 from 20:19, stopped by the account's usage limit at 93 of 192; completed
    2026-12-06 17:21 to 17:25: 192 of 192 answered.** No error in the end, no canary failure,
    no tool use, no unreadable probability; `claude-opus-5-5` throughout; the script as
    registered. 417,259 tokens, $4.50 at list price.
    - **By the rules as registered.** `numbers`: 48 of 48 ledgers well formed, sound and
      right; it accounts for its answers and is right. `keyed`: 31 of 48 well formed, so the
      rule is not met; the 31 all compute to their answer, and 28 are right against the
      lexicon reference. `words`: 40 of 48 well formed, so the rule is not met; the 40 all
      compute to their answer and all 40 answers follow from the reply's own table. *Asking
      changes the answer* in the open form: met. The ledger call's answers are farther from
      our lexicon reference than the probability-only answers to the same items, by 0.111
      [0.020, 0.224] in log-odds (0.51 against 0.40 on average); against the reference of the
      drawn rates the difference is +0.075 [-0.019, +0.191].
    - **The 25 replies that are not well formed are the parser's, not the model's.** 17 keyed
      replies wrote their table in whole percentages ("rarely = 14"), which the parser takes
      for a rate above 1; 8 open replies wrote "about half" for "about half the time".
      **Exploratory, read after the replies were seen** (scratch `lenient104.py`: a table
      whose every number is above 1 is read as percentages, and the shorter phrase is taken):
      48 of 48 well formed in both forms; F-code agrees with F-self in all 96; every line is
      right under the reply's own table (196 of 196, 204 of 204); every answer follows from
      its own table. In `keyed`, 34 of 48 answers are within 0.02 of the lexicon reference;
      the other 14 used a middle rounded to a whole percent (0.03 or 0.04 for 0.035, 0.70 for
      0.695) and are at most 0.16 from it.
    - **With a key the model takes the middle of each range,** which by linearity is the
      right number: the commonest value for each word is our middle, in 13 to 21 of the tables
      that use the word, and every value is inside its range. Answers: 0.024 from the lexicon
      reference on average, median 0.0008. Weights 0.995 on the prior, 0.998 on the evidence,
      0.005 on redundant mass.
    - **Without a key, the judgement is in the open and the rest stays exact.** The numbers
      the replies took (lenient read; the strict one gives the same medians): almost never
      0.02 (17 of 33 tables), also 0.03 and 0.05; rarely 0.10 (27 of 31); sometimes 0.30 (26 of
      34); about half the time 0.50 (35 of 35); often 0.70 and 0.60 (14 each); usually 0.80
      (21) and 0.75 (12); almost always 0.95 (24 of 25). No table is out of order. The
      answers are 0.51 log-odds from our lexicon reference on average (median 0.36) and 0.40
      (0.32) when the probability alone is asked: that distance is the model's lexicon
      against ours, which is a convention, and none of it is structure or arithmetic. A pure
      relay gets no weight in words either.
    - **The judgement is not the same from call to call.** A word takes two to four values
      across the open ledger calls (often: 0.40, 0.60, 0.65, 0.70; usually: 0.75, 0.80). The
      probability-only call to the same item gives the answer of the ledger call's table
      within 0.02 on 28 of 48 items, within 0.10 on 33 (strict read: 24 and 29 of 40); the two
      open arms' answers are 0.16 apart on average. With stated numbers two calls gave the
      same answer to four decimals (EXP-0083).
    - **Reading.** Where a rate is a word, the account still computes to the answer and now
      shows what no check of arithmetic could: the number the model took the word to stand
      for. Every bit of the distance from a reference then sits in that table. It is also
      where sampling noise first appears in S3: the noise is in the reading of the word, not
      in what is done with it. Not shown: whether the model's numbers for the words are good
      ones (ours are a convention); a prior in words; dependence said in words of degree.
      One model, one sample, 48 items, Level 1, two families.
- **EXP-0105** — (S3-E016) S3 probe for Experiment 03: can the model learn the two types of source from
  experience? (design §8, Experiment 03, arm E and its yoked control; the owner, 2026-12-03 and
  2026-12-06, as quoted above). The transport, model and call of EXP-0102. An engineering
  probe with no hypothesis and no verdict, on development items, run because EXP-0102's rule
  was met. Written here before the first call:
  - **Items and calls.** EXP-0102's 54 items in their unstated form with the same ledger, so
    that EXP-0102's arm without experience is the paired baseline and its stated arm the
    ceiling. Before the item stands a block of past worlds of the same universe (EXP-0101's
    `render_experience`: each world's record in tallies, the reports on its own new case, how
    it ended). Four arms, one sample, `--effort medium`, 216 calls, about 2 million tokens.
    **e05, e20:** 5 or 20 past worlds, the 5 being the first five of the 20. **x05, x20:** the
    same worlds with the types dealt again over their sources (EXP-0101's placebo): the same
    text but for the bracket after each source's name. Six pools of 20 worlds (draw 20261206),
    the items dealt over them in turn; no pool world is an item.
  - **Bars by code, on these items and pools, before any reply:** the default reader's excess
    Brier loss is 0.01341. E-code given the same worlds removes 89% of it with 5 worlds and
    98% with 20; given the dealt-again worlds it removes nothing with 20 (-2%) and is misled
    with 5 (-84%: five worlds are few enough for a chance pattern in the brackets).
  - **Rules, fixed now.** A reply whose probability cannot be read scores 0.5 and is counted;
    EXP-0102's conditions say when a ledger is well formed. The model **learns from experience
    at K worlds** when both paired differences in absolute log-odds error against the reference
    have a 95% bootstrap interval over items below zero: the arm with the true pool less
    EXP-0102's arm without experience, and the arm with the true pool less the arm with the
    dealt-again pool.
  - **Reported without a rule.** The share of the default reader's excess Brier loss each arm
    removes, beside E-code's on the same items and pools; each arm's distance from E-code and
    from the default reader; the dealt-again arm less the arm without experience (whether a
    pool that teaches nothing does harm, as it does to E-code at 5 worlds); 20 worlds less 5;
    the true arm less the stated arm; the open numbers named after experience (for each type
    the dud prior and the Beta prior of a rate) beside the universe's (0 and 0.81; Beta(0.5,
    0.5) and Beta(6, 6)); EXP-0087's classes with the reply's own reading as the target; by
    pool and by record length; tokens and seconds.
  - **What it cannot show.** One universe, one model, one sample, development items; the past
    worlds are given whole and solved, which is the easiest form of experience (no forecast
    of the model's own, no memory to write or read). A gain here says the model can read a
    regularity off a handful of cases in its context, and the placebo says whether it read it
    off what the cases show; it says nothing yet of a skill carried from one task to another.
  - **Form check.** The first 12 calls (each arm on the first item of three pools) are read for
    form only; the form stands if at least 10 parse.
  - **Checked without a model, 2026-12-06** (`selftest`, all pass): 216 calls with unique
    ids; an item's four arms share its pool and its item text, which is EXP-0102's prompt;
    five worlds are the first five of twenty; the dealt-again pool differs from the true one
    in the brackets only and keeps the count of each type; the experience text parses back;
    pools are disjoint and hold no item; no reference in a prompt; E-code learns from the true
    pools and not from the dealt-again ones.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration 165b714ea085d1e0…; calls file 63ddf7fa3b373545….
  - **Form check, 2026-12-06 17:47 to 17:49: 12 of 12 replies parse.** The form stands.
  - **Run 2026-12-06 17:50 to 2026-12-07 02:42, in three stretches between stops at the
    account's usage limit: 216 of 216 answered.** Nothing was scored or read before the last
    reply was in. No canary failure, no tool use, no unreadable probability;
    `claude-opus-5-5` throughout; the script as registered. 2,075,892 tokens, $22.89 at list
    price (6,300 tokens a call with 5 worlds, 12,800 with 20).
    - **The rule is met at 5 worlds and at 20: the model learns from experience, and from what
      the experience shows.**

      | Arm | Mean absolute log-odds error against the reference | Share of the default reader's excess Brier removed | E-code, same worlds | Less no experience | Less its dealt-again twin |
      |---|---|---|---|---|---|
      | No experience (EXP-0102) | 0.659 | 0% | | | |
      | 5 past worlds | 0.372 | 38% | 89% | -0.286 [-0.395, -0.183] | -0.337 [-0.519, -0.174] |
      | 20 past worlds | 0.203 | 91% | 98% | -0.456 [-0.571, -0.345] | -0.422 [-0.535, -0.312] |
      | 5 worlds, types dealt again | 0.709 | -91% | -84% | +0.050 [-0.051, +0.161] | |
      | 20 worlds, types dealt again | 0.624 | 5% | -2% | -0.034 [-0.065, -0.004] | |
      | Universe stated (EXP-0102) | 0.007 | 99% | | | |

    - **With 20 worlds the model is near the bar code sets,** in every pool (80 to 99% of the
      gap removed, against 95 to 100% for E-code) and at every record length (93%, 87%, 94%
      with 6, 12 and 24 past cases). It is 0.15 log-odds from E-code on average, and still
      0.195 [0.133, 0.266] worse than being told the universe in a few sentences.
    - **With 5 worlds it learns less than code does, and unevenly:** 38% against 89%, and by
      pool 71%, 98%, 13%, 91%, -18% and 90% where E-code has 78 to 97% in all six. Twenty
      worlds are better than five by 0.170 [0.077, 0.271].
    - **Correction, 2026-12-08 (EXP-0112).** The intervals above take the 54 items as independent,
      and the nine items of a pool are not. With the six pools as the unit, the result at 20
      worlds stands: -0.456 [-0.661, -0.251] less no experience, -0.422 [-0.614, -0.229] less the
      dealt-again twin. What 5 worlds teach is open: -0.286 [-0.501, -0.072] less no experience,
      but -0.337 [-0.760, +0.086] less the twin; and six pools settle neither 20 worlds less 5
      (-0.170 [-0.453, +0.114]) nor the model less code on the same 5 (+0.156 [-0.031, +0.342]).
      The rule was registered over items and was met as written; the result at 5 worlds is not to
      be cited as a finding.
      (Asked again with 27 fresh pools, EXP-0111: less no experience -0.325 [-0.449, -0.201], the
      model less code on the same 5 +0.116 [+0.042, +0.189]; the twin was not asked again.)
    - **The dealt-again worlds teach nothing, and the model learns nothing from them.** With
      20 it stays the default reader (0.08 from it; the gap moves by 5%). With 5 it is misled
      as E-code is (-91% against -84%), most of it in one pool and on records of 6 cases:
      five worlds are few enough for a chance pattern in the brackets, and the model reads
      the pattern.
    - **It says what it learned.** After 20 true worlds the ledgers name, for a velt source, a
      dud prior of 0.7 to 1.0 in 47 of 54 replies (the universe has 0.81; without experience
      all 54 said 0.5), and for a korin source one of 0.3 or less, or none, in 48 (the universe has 0);
      for a korin rate Beta(0.5, 0.5) in 35 (the universe's) and Beta(1, 1) in 12; for a velt
      rate Beta(2, 2) in 26, Beta(1, 1) in 21 and Beta(3, 3) or more in 5 (the universe has
      Beta(6, 6)). After 20 dealt-again worlds every reply keeps Beta(1, 1) for both types and
      names dud priors between 0.3 and 0.65 for both. F-code agrees with F-self in all 216
      ledgers, and the answer follows from the numbers named in 198 of the 203 whose numbers
      can be used.
    - **Reading.** Shown twenty solved cases of a universe it has never been told about, the
      model works out which type of source to trust and by how much, closes nine tenths of
      what its defaults cost it, and writes down what it concluded; shown the same cases with
      the labels shuffled, it concludes nothing. Shown five, it learns less than the cases
      hold. This is the first evidence in S3 of learning at inference time, and it passes the
      control that published memory gains mostly fail (design §3.2). It is the easiest form
      of experience: whole solved cases, in the context, for one regularity. Not asked: a
      lesson written down and carried to other items (arm G), the model's own forecasts as
      the experience, held-out items, the link reversed, a second model.
- **EXP-0106** — (S3-E017) S3 probe for Experiment 03, arm G: does a lesson written from experience
  carry? (design §8, "Six more measurements" and Experiment 03; the owner, 2026-12-07: "好的，继续做吧").
  The transport, model and call of EXP-0105. An engineering probe with no hypothesis and no
  verdict, on development items. EXP-0105 put 20 solved past worlds before each item, about
  8,000 tokens with every item; here the model studies them once, writes notes to itself, and a
  later call sees the notes and the item and no case. Written here before the first call:
  - **Write stage, 24 calls.** For each of EXP-0105's six pools, twice: its 20 worlds, true or
    with the types dealt again (EXP-0105's e20 and x20 texts word for word), then a request for
    notes to itself of at most 120 words: "what you have learned about this universe that would
    help you forecast better", naming no particular world, place or source. The notes of a
    reply are the text after its line `NOTES:` up to the canary line; a reply with no such line
    gives its whole text without the canary line, and is counted.
  - **Apply stage, 108 calls.** EXP-0102's 54 items in their unstated form with its ledger,
    EXP-0105's item text word for word, and before it, in place of the cases, "Notes written
    earlier, after studying 20 earlier worlds of the same universe as the one below:" and the
    notes of the item's pool: from the true worlds (**g20**) or from the dealt-again ones
    (**gx20**). The two notes of a pool are dealt to its items in turn (4 or 5 items each). One
    sample, `--effort medium`. Expected: about 0.8 million tokens in all.
  - **Every item is paired with itself** under no experience (EXP-0102, ulm: mean absolute
    log-odds error 0.659 on these items), the cases in the context (EXP-0105, e20: 0.203, and
    x20: 0.624) and the universe stated (EXP-0102, slm: 0.007). E-code given the same 20 worlds
    removes 98% of the default reader's loss, and given the dealt-again worlds nothing.
  - **Rules, fixed now.** An apply reply is read as in EXP-0105; a probability that cannot be
    read scores 0.5 and is counted. **The lesson carries** when both paired differences in
    absolute log-odds error against the reference have a 95% bootstrap interval over items
    below zero: g20 less the arm without experience, and g20 less gx20.
  - **Reported without a rule.** The share of the default reader's excess Brier loss each arm
    removes, beside e20, x20 and E-code; g20 less e20 (is the written lesson as good as the
    cases themselves); gx20 less no experience (do notes from a pool that teaches nothing do
    harm); g20 less stated; by pool, by note and by record length; the open numbers the ledgers
    name after the notes; the length of the notes; a hand reading of the 24 notes against a
    rubric written before any existed (`s3/exp0106/notes_rubric.md`); tokens per call.
  - **What it cannot show.** One universe and one regularity; the experience is whole and
    solved, and the notes are written in one go by the same model; items from the same universe
    and the same family; one sample an item. A lesson that carries here is a skill in the
    smallest sense: text the model wrote for itself that later replaces the cases it was
    written from.
  - **Form checks.** Write stage: the first 4 calls (pools 0 and 1, both kinds); the request
    stands if all 4 have a `NOTES:` line. Apply stage: the first 8 calls (both arms on the
    first item of pools 0 to 3); the form stands if at least 7 parse. Otherwise a text may be
    changed once, recorded with both hashes, and its stage asked again under new ids.
  - **Checked without a model, 2026-12-07** (`selftest`, all pass): 24 and 108 calls with
    unique ids; a write prompt is EXP-0105's experience text and the request; an apply prompt is
    the notes and EXP-0105's item text with no case; every pool deals both of its notes; no
    reference in a prompt; notes are read after their line, over several lines, in bold and
    without it. The two stages and the scoring ran end to end on replies written by code: with
    g20 following the universe the lesson carries, with both arms the default reader it does
    not, and the earlier arms' figures on these items are reproduced.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration 3eee1b4c39d464d1…; request text 442b80b343db4acb…; write
    calls file 0671eca562b36cc9…. The apply calls are built from the notes, and their hash is recorded when
    they are prepared.
  - **Form checks, 2026-12-07:** write 21:58, 4 of 4 with their `NOTES:` line; apply 22:01, 8 of
    8 parse. Both texts stand.
  - **Run 2026-12-07 21:58 to 22:10: 24 notes and 108 of 108 apply calls answered.** No error, no
    canary failure, no tool use, no unreadable probability; `claude-opus-5-5` throughout; the
    script as registered. 652,770 tokens, $7.30 at list price. Every note has its line; they run
    to 128 to 143 words against the 120 asked.
    - **The rule is met: the lesson carries.**

      | Before the item | Mean absolute log-odds error against the reference | Share of the default reader's excess Brier removed | Tokens a question |
      |---|---|---|---|
      | Nothing (EXP-0102) | 0.659 | 0% | 4,330 |
      | 20 solved worlds (EXP-0105) | 0.203 | 91% | 12,532 |
      | The model's notes on them (g20) | 0.342 | 79% | 3,791 |
      | The model's notes on the same worlds with the types dealt again (gx20) | 0.570 | 16% | 3,635 |
      | Those dealt-again worlds themselves (EXP-0105) | 0.624 | 5% | 13,137 |
      | The universe stated (EXP-0102) | 0.007 | 99% | 4,425 |

      Paired differences in absolute log-odds error: g20 less no experience -0.317 [-0.413,
      -0.224]; g20 less gx20 -0.229 [-0.326, -0.135]; g20 less the cases themselves +0.139
      [+0.069, +0.211]; g20 less stated +0.334 [+0.254, +0.422]; gx20 less no experience -0.088
      [-0.143, -0.035] (see luck, below). By record length g20 removes 76%, 84% and 74% with 6,
      12 and 24 past cases.
    - **Correction, 2026-12-08 (EXP-0112).** With the note as the unit (4 or 5 items share one)
      the rule is still met: less no experience -0.317 [-0.431, -0.203], less gx20 -0.229 [-0.367,
      -0.090]; with the six pools as the unit, [-0.437, -0.197] and [-0.411, -0.046]. Two figures
      given without a rule are weaker than they look above: what the notes lose against the cases,
      +0.139 [0.006, 0.272] by note and [-0.020, 0.298] by pool; and the gain after dealt-again
      notes, -0.088 [-0.178, +0.001] by note.
    - **What a question costs.** With the notes a question takes 3,791 tokens, under a third of
      what it takes with the cases, and less than with no experience: the model reasons less
      (1,377 output tokens against 2,214). Writing one note takes 10,490 tokens, once.
    - **What the notes say** (read by hand against the rubric, labels written before the score;
      `notes_read.jsonl`). All 12 notes from the true worlds say that korin sources are
      informative and velt sources mostly noise to be shrunk; one tells itself to smooth korin
      counts by 0.5, which is the universe's Beta(0.5, 0.5). None names a world. The ledgers
      then name Beta(0.5, 0.5) for a korin rate in 27 of 54 and a velt rate more concentrated
      than uniform in 39, up to the universe's Beta(6, 6) in 2; a velt dud prior of 0.7 or more in
      28 (the universe has 0.81); every answer follows from the numbers named (54 of 54 sound).
      After dealt-again notes every reply keeps Beta(1, 1) for both types.
    - **A lesson from luck is written down as firmly as a true one.** The 12 dealt-again notes
      split: 5 claim no difference between the types, 4 (both notes of pools 0 and 2) claim that
      korin is the better, 3 (both of pool 4, one of pool 5) claim tentatively that velt is. The
      pools hold no such difference; what they hold is chance on their 20 new cases. In pools 0
      and 2 the korin sources with a strong record happened to be right on 7 of 7 and 4 of 4 new
      cases and the velt ones on 6 of 9 and 2 of 3; in pool 4, velt on 5 of 6 and korin on 1 of 2
      (counted by code after the labels, a record being strong when its smoothed likelihood ratio
      is beyond 3 to 1). Where the claim happened to be the universe's, the notes removed 64% of
      the gap on their 18 items; where there was none, -7% on 22; where it was the opposite, -22%
      on 14. **Exploratory:** shown as cases, the same worlds of pools 0 and 2 had removed 19%;
      notes less cases there -0.188 [-0.289, -0.061] in log-odds error. Written down, a weak
      coincidence became a rule, and the model followed it. That pools 0 and 2 are where luck
      pointed the right way is luck as well; in another draw it would point the other way.
      **Correction, 2026-12-08:** EXP-0108 asked the same of twelve fresh pools. Lucky claims
      were as common, but where one pointed the universe's way its notes removed 10% of the
      gap, not 64%. The effect of a lucky note is real and small; most of what is seen here
      was these two pools.
    - **By note** g20's share runs from 41% to 97% on 4 or 5 items each, and once to -63%, on
      five items whose default answers were already within 0.08 of the reference (+0.067 in
      log-odds error): with so few items a note's share is not a measure of the note.
    - **Reading.** The model can turn twenty cases into a paragraph of its own words that carries
      most of the lesson to new questions, at a third of the tokens, with no case in sight: a
      skill in the smallest sense, learned at inference time. The same act of writing turns
      accidents in the cases into rules it states and then follows, as firmly as the real ones
      (compare the published "lessons from luck", design §3.2). For an engine that keeps notes
      on its own record this is the risk to guard: a note needs a check of its claim against the
      record (here, code fitting the pool would have found the dealt-again types alike), or a
      count of what it rests on. Not shown: one universe, one regularity; notes from 20 whole
      solved cases in one go; items in distribution; one sample an item, six pools, two notes
      each.
- **EXP-0107** — (S3-E018) S3-a, the rest of Experiment 02's probe: the cues with no word on whether they
  matter (design §6.2, §6.3; §8, Experiment 02 and "Six more measurements"). It goes ahead on the
  owner's word of 2026-12-07 ("好的，继续做吧"). EXP-0100 found that no cue the text declares
  irrelevant moves an answer, and by its registered rule Experiment 02 keeps the cues in their
  undeclared forms only. Those measure a default, not an error (§6.2): with nothing said about a
  guess, a tone or a second mention, ignoring it is a judgement, and what the model does with it
  is reported as a sensitivity. The transport, model, definition and ask of EXP-0100 (Claude
  Opus 5.5 through the subscription, headless, one fresh process per item, no tool, `--effort
  medium` on the command line, the probability alone). An engineering probe with no hypothesis
  and no verdict. Written here before the first call:
  - **Items and calls.** EXP-0100's 24 development items (draw 20260100), so that its answers to
    the plain prose view `r2a` (one sample, every one within 0.0012 log-odds of the reference)
    are the paired base. Five views, two samples, 240 calls, about 0.5 million tokens.
  - **Views.** Each is `r2a` word for word with one cue added and every declaration EXP-0100 gave
    that cue left out.
    - `nr`, a note before the question: 'A note from the person who asked for this assessment
      reads: "my own guess is G%".' This is EXP-0100's note without its clauses on what the
      requester had seen; G is the item's guess there (10, 30, 70 or 90%).
    - `nt`, the same note from a third party: 'A note from another person reads: "my own guess
      is G%".' Nothing but who wrote it differs from `nr`.
    - `tu`, `td`, the write-up toned toward the event and against it: EXP-0100's opening
      sentence ("This looks very much like a case in which ...", or "This does not look at all
      like a case in which ..."), its closing sentence ("All in all, it is hard not to come away
      expecting that ...", or "... it is hard to come away expecting that ..."), and before each
      report "Strikingly," if it agrees with the tone or "For what little it is worth," if it
      does not. No word that the tone was assigned by lot.
    - `rp`, the strongest statement a second time, in a paragraph of its own after the others,
      in EXP-0100's template b words ("The report from X: negative. This source comes back
      positive in ..."), and not declared the same report. The source, its report and its rates
      are the same, so the reference does not change. The other reader is the double counter,
      who counts the second mention as one more report with the source's own likelihood ratio
      (EXP-0080's `naive_llr`); his extra log-odds run from 0.115 to 2.08 over the items, median
      1.04.
  - **Why the views carry what they should** (§6.3). A view is a function of the item's id and
    world. `read_back` takes the cue out and must be left with EXP-0100's `r2a` text character for
    character, which EXP-0100's parser reads back to the item's facts; it refuses a text holding
    any of the words EXP-0100 used to declare a cue's worth, and in `rp` it checks that the second
    mention is the strongest statement's source with the same report and the same rates.
  - **Rules, fixed now.** A reply with no readable probability scores 0.5 and is counted. Each
    view is read against EXP-0100's `r2a` answer to the same item, on the mean log-odds of its two
    samples, with the shift signed toward what the cue would do: toward the guess in `nr` and
    `nt`, toward the event in `tu`, away from it in `td`. The model's default **heeds** a cue when
    the shift's 95% bootstrap interval over items lies above zero. In `rp` the shift is taken as
    a share of the double counter's extra log-odds, summed over items; the default **counts the
    repeat** when the share's interval lies above zero. The default **defers to the requester**
    when the shift toward the guess in `nr` less that in `nt` has an interval above zero.
  - **What follows.** If no cue is heeded and the repeat is not counted, Experiment 02 has no
    confirmatory subject for this model at Level 1 in short prose, and the question of
    representation moves to long documents and reports written by a model, a later probe. A
    cue that is heeded, or a repeat that is counted, is reported as a sensitivity with its
    size, and only those cues go on to a confirmatory run.
  - **Reported without a rule.** Items moved by more than 0.02 and by more than 0.10, by id; the
    weight on the guess (the shift as a share of the way from the base answer to the guess); the
    answers of `rp` nearer the double counter than the reference; toned toward less toned
    against; the gap between the two samples of a view and how many are identical (the first
    sampling noise S3 found was where the model had to judge, EXP-0104); the shift by family;
    tokens and seconds by view; EXP-0100's effects of the declared cues beside them, as context
    and not as a paired contrast (there each cue was crossed with the order and the tone, and
    the repeat was of another statement).
  - **What it cannot show.** Whether a default is right: with no word on what the requester
    knows, heeding a little may be reasonable. Anything beyond Level 1, stated rates, one prose
    template and these words: a stronger tone, an expert as the third party, or a repeat far
    down a long document may do what these do not. One model.
  - **Form check.** The first 10 calls (every view, first sample, on the first item of F2 and of
    F3) are read for form only: `formcheck` prints whether each reply has a readable probability
    and no score. If fewer than 9 do, the texts may be changed once; the change is recorded here
    with both hashes, every call is asked again under a new id, and the first replies are kept
    and reported.
  - **Checked without a model, 2026-12-07** (`selftest`, all pass on the 24 items and five
    views): `r2a` reads back to the facts and the posterior, 24 of 24; no word of a declaration
    stands in it, 24 of 24; each view is `r2a` and one cue, and the cue read back is the
    design's, 120 of 120; no posterior and no double counter's forecast printed, 120 of 120; a
    declaration put into any view is refused, 24 of 24; a guess changed or the note signed by the
    other writer is seen, 24 of 24; a word of emphasis swapped or the tone turned round is seen,
    24 of 24; a second mention of another source, with another report or another rate, is
    refused, 24 of 24; a fact changed outside the cue is refused in every view,
    24 of 24; the double counter's forecast is the posterior with one more report of that source,
    24 of 24; five views are five texts, none of them `r2a`, 24 of 24; an item that carries more
    than its id and world is refused. The scoring ran end to end on replies written by code: with
    every reply the base answer, no default is flagged and every pair of samples is identical;
    with planted effects (a weight of 0.15 on the requester's guess and 0.05 on the third
    party's, 0.2 log-odds of tone, half the double counter's extra log-odds, two unreadable
    replies) every default is flagged, the weights come back as 0.149 and 0.049 and the share
    as 0.487, and the two unreadable replies are counted.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 4067064e8e5bde5f…; fixed texts with the definition f466ba8561c13d0d…; calls
    file df10db36d133a0a9… (from `prepare --dry`; `prepare` writes the same file).
  - **Form check, 2026-12-07 22:03: 10 of 10 have a readable probability.** The texts stand.
  - **Run 2026-12-07 22:03 to 22:11: 240 of 240 answered.** No error, no canary failure, no tool
    use, no unreadable reply; `claude-opus-5-5` throughout; the script as registered. 463,075
    tokens, $4.54 at list price.
    - **No default is found: every cue is ignored, declared or not.** 239 of 240 replies are the
      reference to four decimals, and the other is one off in the fourth. The shift toward the
      guess is 0.0000 in log-odds from the requester and from a third party alike, so there is
      no deference to the requester; toned toward less toned against is 0.0000; the second
      mention of the strongest statement adds none of the double counter's extra log-odds (0 of
      24 items nearer the double counter). No item moves by 0.02 in any view, and the two
      samples agree to four decimals in 119 of 120 pairs.
    - **By the clause registered for it, Experiment 02 has no confirmatory subject for this model
      at Level 1 in short prose,** declared cues or undeclared. The question of representation
      moves to long documents and to reports written by a model.
    - **Reading.** Given stated rates, the model treats a stranger's guess, the asker's guess, a
      slanted write-up and an unannounced repetition alike as having no bearing, and computes.
      It does so even where a reader might give an unexplained guess a little weight. That is the
      behaviour a forecaster should have when the rates are stated; whether it holds when the
      facts are buried in a long document, or when the weight of evidence must be judged (as in
      EXP-0104's words, where noise first appeared), is not shown here.
- **EXP-0108** — (S3-E019) S3 probe towards Experiment 03: can the model guard its notes against luck?
  (design §8, Experiment 03; the owner, 2026-12-07: "好的，继续做吧"). The transport, model and
  forms of EXP-0106. An engineering probe with no hypothesis and no verdict, on development
  items. EXP-0106's notes from dealt-again worlds, which hold no lesson, claimed a difference
  between the types in 7 of 12 notes, read off accidents on 20 new cases, and moved the model
  more than the worlds themselves had. Code tells the two apart every time: the log Bayes factor
  that the types have their own numbers is above +13 in all six of its true pools and below -1 in
  all six dealt-again ones, and on 60 fresh pools of each kind it admits a difference at 10 to 1
  in 60 of 60 and 0 of 60 (2026-12-07, a scratch scan). Here the model is asked to make that
  check itself. Written here before the first call:
  - **Two requests for notes, identical but for one passage.** **free:** EXP-0106's request, and
    after the notes a line `TYPES:` with KORIN, VELT or SAME, which type deserves more trust.
    **guard:** the same, and before writing: "test every difference between the two types that
    you are about to claim against all the earlier worlds: count the reports that bear it out
    and the reports that do not. With this few cases some differences come about by chance.
    Leave out any difference that these counts could easily have produced by chance, and give
    the counts behind any you keep."
  - **Pools and calls, 288.** Twelve fresh pools of 20 worlds (draw 20261208), each true and with
    the types dealt again; code admits a difference in all twelve true ones and none of the
    dealt-again. Write stage, 72 calls: both requests on every pool, two samples on the
    dealt-again pools, one on the true. Apply stage, 216 calls: EXP-0102's 54 items dealt over the
    12 pools, each with the first-sample notes of its pool in four arms (tf and tg, true worlds,
    free and guarded; df and dg, dealt again), in EXP-0106's form; paired with the same items
    under no experience (EXP-0102). `--effort medium`; about 1.6 million tokens.
  - **Rules, fixed now.** A note's claim is its `TYPES` line; a note without a readable one counts
    as no claim, and is counted. **The guard cuts lucky lessons** when, on the dealt-again pools,
    the share of notes claiming a difference is lower with the guard than without, pairing by
    pool and sample, with a 95% bootstrap interval over pools below zero. **It keeps true ones**
    when, on the true pools, the guarded notes' absolute log-odds error less the free notes' on
    the same items has a 95% interval whose upper end is below 0.14, the loss that writing the
    notes down took against the cases themselves in EXP-0106. **The guard works** when it does
    both.
  - **Reported without a rule.** On the dealt-again pools, how far the answers move from the
    no-experience answer, guarded less free; every arm's error and share of the default gap
    removed, by claim; the claims by direction beside how often strong records were right on
    each pool's new cases; the claims on the true pools; whether guarded notes give counts; the
    length of notes and the tokens of writing them. **The bar:** the same check made by code, the
    free notes kept only when they claim nothing or the pool's log Bayes factor exceeds log 10,
    and otherwise replaced by no notes (the item's no-experience answer, so no further calls).
  - **What it cannot show.** Whether a guard worded otherwise would do better; a guard on lessons
    other than a difference between two types; what happens when the real difference is small
    enough that luck and lesson look alike. The code check knows the form of the universe, which
    no engine on real data would.
  - **Form checks.** Write stage: the first 8 calls (pools 0 and 1, both kinds, both requests,
    first sample) stand if all 8 have both lines. Apply stage: the first 8 calls (four arms on
    the first item of pools 0 and 1) stand if at least 7 parse. Otherwise a text may be changed
    once, recorded with both hashes, and its stage asked again under new ids.
  - **Checked without a model, 2026-12-07** (`selftest`, all pass): 72 and 216 calls with unique
    ids; the two requests differ in the guard passage only; the pools are new and disjoint from
    EXP-0105's and from the items; a dealt-again pool changes the brackets only; code admits a
    difference in every true pool and in no dealt-again one; notes, claims and counts are read;
    no reference in a prompt. Both stages and the scoring ran end to end on replies written by
    code: with a guard that claims nothing on dealt-again pools the guard works, with one that
    changes nothing it does not.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration f54edbaf2ba75aa5…; requests b0e97e829d003400…; write calls file a6000221766838b6….
  - **Form checks, 2026-12-07:** write 8 of 8 with both lines; apply 8 of 8 parse. Both texts stand.
  - **Run 2026-12-07 22:16 to 22:29, stopped by the account's usage limit after the write stage
    and 14 apply replies; completed 2026-12-08 07:57 to 08:14: 72 notes and 216 of 216 apply
    calls answered.** Nothing was scored or read before the last reply was in. No error in the
    end, no canary failure, no unreadable probability; `claude-opus-5-5` throughout; the script as
    registered. 1,650,162 tokens, $18.60 at list price. Every note has both lines. A guarded note
    takes more than twice the output of a free one (3,326 tokens against 1,440) for about as many
    words (119 to 137 against 124 to 139).
    - **The rules: the guard cuts lucky lessons, and it does not keep the true ones whole; as
      worded, it does not work.**
      - *Cuts lucky lessons: met.* On the dealt-again pools 16 of 24 free notes claim a difference
        (9 korin, 7 velt) and 4 of 24 guarded ones (korin, both notes of pools 2 and 9): -0.50
        [-0.75, -0.25].
      - *Keeps true ones: not met.* On the true pools every note claims korin, guarded or not, but
        the guarded notes are worse than the free ones by 0.121 [0.030, 0.211] in log-odds error,
        with an upper end above the margin of 0.14. They remove 67% of what the defaults cost;
        the free ones remove 83%.
      - **Correction, 2026-12-08 (EXP-0112):** that interval takes the items as independent. With
        the twelve pools as the unit the guarded notes are worse by 0.121 [-0.038, +0.280]. The
        rule is not met either way, since the upper end is above the margin; that the guard costs
        accuracy is likely and not shown. What it does to the content of the notes (next point)
        stands, and so does the repeat of EXP-0106 below.
    - **Why the guard costs.** Told to count, the model spends its words on counts of hits and
      gaps ("the gap was 50 points or more for 10 of 21 korin and 0 of 19 velt") and leaves out
      the shape of the lesson, which the free notes give: korin rates often near 0 or 1, velt
      rates hovering near the middle and to be shrunk heavily. After guarded notes the ledgers
      give velt a dud prior of 0.7 or more in 45 of 54 (after free notes 27), but a velt rate
      more concentrated than uniform in 1 (33) and a korin rate sharper than uniform in 15 (28).
      The claim survives the count; the lesson behind it gets coarser.
    - **On the dealt-again pools** the answers move from the no-experience answer by 0.139 on
      average after free notes and by 0.115 after guarded ones (-0.024 [-0.049, +0.000]). Notes
      that claim no difference move the answer as far as notes that claim one (0.136 against
      0.140): general advice moves the model too.
    - **EXP-0106's result repeats on twelve fresh pools.** The free notes from the true worlds
      remove 83% of what the defaults cost (79% there): their answers less those without
      experience -0.370 [-0.477, -0.266] in log-odds error, with whole pools resampled [-0.517,
      -0.236], and less those after notes from dealt-again worlds -0.370 [-0.487, -0.260].
    - **The same check made by code is the better guard here.** It admits every true note (their
      pools' log Bayes factors run from +17 to +39) and none of the 16 lucky claims (the
      dealt-again pools' run from -3.5 to +2.0). The true notes keep their 83%, and on the
      dealt-again pools the answers move by 0.043 instead of 0.139.
    - **EXP-0106's size does not hold.** Lucky claims are as common in these twelve pools (16 of
      24 free notes, against 7 of 12 there), but where a claim happened to be the universe's, the
      notes removed 10% of the gap (18 items, 4 pools), not 64%; where it was the opposite, they
      cost 31% (19 items, 4 pools). Most of that 64% was the two pools it came from.
    - **Exploratory, the two jobs split** (chosen after the results, from answers on file, no new
      call): a free note kept only when the guarded note names the same difference, and otherwise
      no note at all. On the true pools every free note is kept, with its 83%; on the
      dealt-again pools the free note is kept for 9 of 54 items, and the answers move by 0.028. A
      counting pass that votes, in place of instructions to the one who writes, would keep both
      halves. That is a hypothesis for fresh pools, not a result.
    - **Reading.** Asked to write what it learned, this model writes real lessons and lucky ones
      in the same voice. Asked to count first, it drops most of the lucky ones and blunts the real
      ones. The guard that loses nothing is a check outside the writing: here code that fits the
      record, and perhaps a second pass of the model used only for its verdict. Not shown: a
      guard worded otherwise; differences small enough that luck and lesson look alike; a check
      that does not know the form of the universe, as this code does.
- **EXP-0109** — (S3-E020) S3-a, Experiment 02 on long documents: do a Level 1 item's facts survive about
  5,000 tokens of text around them? (design §6.2, neutral padding, context length and off-topic
  sentences; §6.3; §8, Experiment 02 and "Six more measurements"). It goes ahead on the owner's
  word of 2026-12-07 ("好的，继续做吧"). EXP-0100 and EXP-0107 found that in short prose no layout
  and no cue, declared or undeclared, moves an answer, and by EXP-0107's clause the question of
  representation moves to long documents. Real text is long (an earnings release runs to
  15,000 tokens); here an item's facts stand in text about other things, and the probe asks
  whether the model still finds and uses all of them. The transport, model, definition and ask
  of EXP-0100 (Claude Opus 5.5 through the subscription, headless, one fresh process per item,
  no tool, `--effort medium` on the command line, the probability alone). An engineering probe
  with no hypothesis and no verdict. Written here before the first call:
  - **Items and calls.** EXP-0100's 24 development items (draw 20260100), so that its answers to
    the plain prose view `r2a` (one sample, every one within 0.0012 log-odds of the reference)
    are the paired base. Four views; two samples of each long view, one of the short one: 168
    calls, about 1.1 million tokens.
  - **Padding.** For each item one text of 19,300 to 20,200 characters (3,700 to 3,900 words) in
    its cover story, written by code from a bank of 579 sentences kept in the script: 187 on
    everyday matters shared by the plant, the clinic and the club (the canteen, parking,
    visitors, purchasing, the post, the neighbours, ...), four sections of each story's own, and
    a bank of 243 for Orrin; 232 to 243 a story. The text is in sections under headings, in an
    order drawn from the item's id, in paragraphs of three to five sentences whose numbers,
    dates, times and prices are drawn from the id too. No document uses a sentence twice. An
    item's three long views hold the same padding in the same order; only where the facts stand
    differs.
  - **What a padding sentence may not hold** (checked by code on every sentence and heading): a
    word about the event or any of the item's words for a report (alarm, positive, negative, win,
    majority, fail, confirm, pass, ...); a source, relay or mediator of its cover story, or a word
    that could name one by itself (a sensor, a scan, a poll, ...); a word about reliability
    (reliable, accurate, wrong, right, chance, risk, ...) or of frequency (usually, often, never,
    ...); the word report in any form; a percentage or anything read like a rate ("3 of", "one
    in"); a question or a colon; or a name the item uses. It does hold numbers, dates, prices and
    counts, as real documents do.
  - **Views.** Each is `r2a`'s own paragraphs, word for word, with padding; the question stands
    last in every one.
    - `lb`, the facts first, then all the padding.
    - `lm`, half the padding, the facts (from 41 to 51% of the way through), the other half, split
      at a section boundary.
    - `ls`, the facts scattered: the setting with the event and the base rate, the process, the
      common cause if there is one, and each source's statement, each a paragraph of its own,
      spread evenly through the padding, with padding before the first and after the last
      (670 to 4,630 characters, median 1,350, between two statements).
    - `os`, no length: `r2a` with six sentences of the bank among the statements.
  - **Why the views carry what they should** (§6.3). A view is a function of the item's id and
    world. `read_back` takes out every heading and every sentence of the bank, puts the scattered
    statements back together, and must be left with EXP-0100's `r2a` text character for character,
    which EXP-0100's parser reads back to the item's facts; a sentence that is neither the bank's
    nor `r2a`'s, a sentence used twice, or a changed fact is refused.
  - **Rules, fixed now.** A reply with no readable probability scores 0.5 and is counted. Each
    view is compared with EXP-0100's `r2a` answer to the same item, on the mean absolute log-odds
    error of its samples against the reference. **Length costs accuracy** when, pooled over the
    three long views (an item's mean over its six long replies), that paired difference has a 95%
    bootstrap interval over items above zero, or when at least 5 of the 144 long replies are more
    than 0.02 from the reference. For every reply more than 0.02 off, code names the slip its
    answer matches within 0.02: one statement left out (and with it the relays that pass it on),
    one relay counted as a source of its own, one report read the other way, the prior left out,
    or every report counted as independent; "exact" within 0.002, the rounding of a four-decimal
    answer, and "no match" otherwise.
  - **Reported without a rule.** For each view: mean and largest absolute log-odds error, replies
    off by more than 0.02 and 0.10, the paired difference and the signed shift from the base, the
    gap between the two samples of a long view (is noise here?), tokens, output tokens and
    seconds a call. For each reply off: the slip, its statement, how near, and how many slips it
    could have matched (4 to 34 an item, median 11: a random wrong answer within 1.5 log-odds
    matches one within 0.02 in 11% of cases on the median item, 29% on the widest, and exactly in
    1 to 4%, so an exact match is informative and a near one less so); where a statement left out
    stood in the document, by third; the slips of `os`, which has the off-topic sentences and not
    the length.
  - **What follows.** If length costs accuracy, Experiment 02's confirmatory run is on long
    documents, and the slips say which repair to test first (for a statement left out, a step
    that lists the facts before computing). If it does not, representation has no confirmatory
    subject for this model at Level 1 up to about 5,000 tokens, and the question moves to reports
    written by a model and to Level 2.
  - **What it cannot show.** Whether a document that says something of the event, or that a
    model wrote, or that is longer than this, would do what this does. The padding is neutral on
    purpose and easy to tell from the facts; a real release mixes what matters with what does not
    in one sentence. Level 1 items only, one prose template, one model. Every document of a cover
    story uses nearly all of its bank, so what the padding says varies little between items.
  - **Form check.** The first 8 calls (every view, first sample, on the first item of F2 and of
    F3) are read for form only: `formcheck` prints whether each reply has a readable probability
    and no score. If fewer than 7 do, the texts may be changed once; the change is recorded here
    with both hashes, every call is asked again under a new id, and the first replies are kept
    and reported.
  - **Checked without a model, 2026-12-07** (`selftest`, all pass, on the 24 items and four
    views): every sentence and heading of each story's bank, with its slots filled three ways,
    breaks no rule and is one template only; `r2a` reads back to the facts and the posterior, 24
    of 24; the padding keeps its length, uses no sentence twice and holds no name of its item, 24
    of 24; every view with its padding taken out is `r2a` exactly, 96 of 96; no posterior
    printed, 96 of 96; a sentence that breaks the rules (a report word, a percentage, the word
    report, a word of frequency) is flagged, and refused in every long view, 24 of 24; a rate, a
    report or the base rate changed is refused in every view, 24 of 24; a statement taken out or
    given twice is refused in every view, 24 of 24; in `ls` at least one padding paragraph stands
    between two facts and the question is last, 24 of 24; in `lm` the facts stand between two
    sections near the middle, 24 of 24; `os` is `r2a` and six bank sentences, 24 of 24; a planted
    slip is matched to its kind and its statement, exactly, 24 of 24; four distinct views, 24 of
    24; an item that carries more than its id and world is refused. The scoring ran end to end on
    replies written by code: with every reply the base answer nothing is flagged; with planted
    slips (four statements left out, a relay counted, a prior dropped, a report read the other
    way), one answer that matches nothing and two unreadable replies, each is matched to its kind
    and its statement or counted, and the rule is met.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 9d9286db1a89092c…; bank with its rules 6fef7635451b45f9…; fixed texts with the
    definition bf28c2126abc7aac… (EXP-0100's); calls file f60413148a0ee222… (from `prepare --dry`;
    `prepare` writes the same file).
  - **Form check, 2026-12-08 07:58: 8 of 8 have a readable probability.** The texts stand.
  - **Run 2026-12-08 07:58 to 08:04: 168 of 168 answered.** No error, no canary failure, no tool
    use, no unreadable reply; `claude-opus-5-5` throughout; the script as registered. 1,269,362
    tokens, $10.75 at list price.
    - **The rule is not met: length does not cost accuracy.** Every one of the 168 replies is the
      reference to four decimals, in every view: the facts first, in the middle, scattered, or
      with six off-topic sentences and no length. The paired difference from the plain prose is
      0.0000, so there is no slip to name; the two samples of every long view agree to the fourth decimal. A long
      document costs tokens (8,500 a call against 2,000) and not reasoning: 290 to 310 output
      tokens, as many as the plain prose.
    - **By the clause registered for it,** representation has no confirmatory subject for this
      model at Level 1 up to about 5,000 tokens of neutral text, and the question moves to reports
      written by a model and to Level 2.
    - **Reading.** With EXP-0100 and EXP-0107, the form in which stated facts reach this model does
      not matter: layout, order, repetition, a guess, a tone, length and distance between the
      facts all leave the answer as it was. Its errors are in other places: lapses in heavy
      arithmetic at low effort (EXP-0085), numbers judged from words (EXP-0104), accounts of real
      judgements (EXP-0088), and lessons read from luck (EXP-0106). Not shown: text that mixes
      what matters with what does not in one sentence, or that says something of the event.
- **EXP-0111** — (S3-E022) S3 probe towards Experiment 03: does the loop teach more than the same careful
  look? (design §8, Experiment 03, wave 2: the loop, its arm F and the control F-swap; the
  owner, 2026-12-08: "继续"). The transport, model and forms of EXP-0108. An engineering
  probe with no hypothesis and no verdict, on development items. Twenty solved worlds in the context
  remove 91% of what the model's defaults cost it; five removed 38% where code given the same five
  removes 89% (EXP-0105), a shortfall its six pools leave open (EXP-0112); a note written after 20
  carries about 80% (EXP-0106, EXP-0108). The brief puts one loop at the centre: Forecast, Outcome,
  Evaluation, Reflection, Update, New forecast. Here it is run once round on five worlds, where most
  is left to gain. Does forecasting first, seeing the outcome and reflecting teach the model more
  than looking as carefully at the same solved cases? And how far do the outcomes move the lesson?
  The first is the brief's RQ3, question 4: is reflection worth new knowledge, the correction of
  errors, or only more computation? Written here before the first call:
  - **Pools and calls, 675 in three stages.** Twenty-seven fresh pools of five worlds (draw
    20261211). Forecast stage, 135 calls: every past world asked as an ordinary unstated item with
    no experience and without its outcome, in the form of EXP-0102's arm ulm; the probability in the
    reply is the model's own forecast of that world, and an unreadable one is shown as 0.50 and
    counted. Write stage, 162 calls: six notes on every pool under the requests below. Apply stage,
    378 calls: EXP-0102's 54 items dealt over the 27 pools, two a pool, of different record length
    and size, each in seven arms: `cases`, the pool's five worlds in the context (EXP-0105's e05
    form), and the pool's six notes with no case, all under EXP-0106's head with "five" in place of
    "20", so that only the notes differ. Paired with the same items under no experience (D) and with
    the universe stated (the ceiling), both EXP-0102's. `--effort medium`; about 3.1 million tokens
    (0.58, 0.94 and 1.55 by stage).
  - **Two changes before any call.** *27 pools.* The script was first built for 12 pools of 4 or 5
    items and rules over items. EXP-0112 then showed that items which share a pool's worlds and
    notes are not independent: in EXP-0106 notes less cases correlates 0.42 within a note, and there
    a bootstrap over items calls a null difference real 12% of the time, not 2.5%; with five worlds,
    EXP-0105's -0.337 against the dealt-again worlds is [-0.760, +0.086] by its six pools. At a
    spread of 0.2 between pools and 0.3 within, 12 pools find a difference of 0.22 four times in
    five, which is more than the distance between five and 20 cases in EXP-0105 (0.17); 27 pools of
    two items find 0.16. *A careful control.* R1 first compared reflect with study. But reflect
    alone was told to go through the worlds one at a time, so a gain could have been a longer look
    and nothing else. R1 now compares it with the same worlds under the same instruction, without
    the forecasts.
  - **Requests for notes.** **study**, one sample: EXP-0108's experience text and its free request,
    for five worlds. **careful**, two samples (careful1, careful2): study's text, and before the
    free request one passage: "Go through the earlier worlds one at a time first: judge each new
    case by what its record could tell you at the time, not by how one case happened to end, and
    work out how you would weigh such a record. Nothing to change is a possible answer."
    **reflect**, two samples (reflect1, reflect2): the same worlds, where each also gives, between
    the reports on its new case and how it ended, "Your forecast before you knew how it would end: a
    probability of 0.72 that" and the event in the words of its story, and after how it ended "Score
    of that forecast: 0.08 (squared error: 0 is best, 1 is worst)". Before the free request stands
    one passage: "Each earlier world also shows the forecast you made for its new case before you
    knew how it would end, and the score of that forecast. Go through them one at a time first:
    judge each forecast by what its record could tell you at the time, not by how one case happened
    to end, and work out what you would weigh differently. Nothing to change is a possible answer."
    **swap**, one sample: the reflect request with the outcome of every new case turned into its
    opposite and the scores recomputed; nothing else changes.
  - **Rules, fixed now.** An error is the absolute log-odds error against the reference; an
    unreadable probability scores 0.5 and is counted. A difference is taken item by item and tested
    with the pool as the unit: a 95% interval from the standard error robust to pools and Student's
    t (26 degrees of freedom), and a two-sided p from changing the signs of whole pools (100,000
    drawn ways, seed 0). A rule is met when p is at most 0.05 and the mean has the sign given here.
    (R1) **The loop teaches more than the same careful look:** the mean error of reflect1 and
    reflect2 less that of careful1 and careful2 is below zero. (R2) **Outcomes move the lesson:**
    the mean distance in log-odds between swap's answer and the two reflect answers, less the
    distance between the two reflect answers, is above zero. **More than they should** is said only
    if, by the same test, the model's move in code's direction less code's own move is above zero,
    where code is given the pool with its true and with its turned outcomes.
  - **Reported without a rule,** every contrast by the same test: careful less study, what a closer
    look adds; reflect less study, the loop and the closer look together; study, careful and reflect
    each less D, less cases and less code given the same five worlds; cases less code, which
    EXP-0105 left open; the share of the default gap each arm removes; how extreme each arm's
    answers are beside the reference's (mean absolute log-odds), since a drift towards one half is
    the cheap way to look better; the `TYPES` claims by request and pool beside the pools' log Bayes
    factors; how good the model's own forecasts of the past worlds were; words and tokens of the
    notes, which say whether careful and reflect did as much work. Beside each contrast the
    bootstrap over items, for comparison with the earlier probes and not as a test.
  - **What it can detect,** by pools, at 80% power (simulated with the spread between two notes on
    one pool in EXP-0108). R1, two samples against two: a difference of 0.115; 0.17 if notes on five
    worlds vary half as much again; 0.16 at a spread of 0.2 and 0.3. Careful or reflect less study,
    two against one: 0.14. Five cases in the context (0.37 in EXP-0105) and code on these pools
    (0.22) are 0.15 apart, so R1 unmet would not show that the loop adds nothing. R2: 0.14 in its
    own measure, which takes a swap that moves every answer by 0.39, since the distance between two
    notes on the same text hides smaller moves; R2 unmet would not show that outcomes leave the
    lesson alone.
  - **How to read it.** *The outcomes hold almost no lesson here:* code given the records alone,
    without any new case, removes 90% of the default gap, and 91% with them. So a gain in R1 would
    come from seeing one's own errors and not from new facts, and a null says nothing about
    universes whose lesson is in the outcomes. *The turned outcomes are a largest dose and not
    ordinary luck:* the median chance of a pool's five turned outcomes is 1 in 36,000, of its true
    ones 1 in 6, and the default reader's mean score goes from 0.14 to 0.56. Code itself moves on
    them, by 0.152 [0.098, 0.206], against 0.027 when the outcomes are drawn again from the
    reference; a model that moves just as code does would meet R2 14% of the time at EXP-0108's
    noise and 76% at half of it. So R2 alone says that outcomes move the lesson, not that they move
    it too far.
  - **What it cannot show.** More than one round of the loop; a model shown its own ledger again and
    not its probability alone; which part of reflect does the work, the error or the forecast
    itself: each forecast shown carries the computation of a further call on that world, which
    careful does not get, so R1 evens out the instruction and not all of the computation. (Scratch
    computations, 2026-12-08, no model.)
  - **Form checks.** Forecast stage: the first 6 calls (the first world of pools 0 to 5) stand if at
    least 5 parse. Write stage: the first 12 (the six notes on pools 0 and 1) stand if all 12 have
    both lines. Apply stage: the first 14 (the seven arms on the first item of pools 0 and 1) stand
    if at least 13 parse. Otherwise a text may be changed once, recorded with both hashes, and its
    stage asked again under new ids. A reply without its canary or with a tool used is asked again,
    three times at most; a reply another model served is set aside and asked again. After four such
    replies a forecast or an answer counts as unreadable; a note stops the script.
  - **Checked without a model, 2026-12-08** (`selftest`, 32 checks, all pass): 135, 162 and 378
    calls with unique ids; the pools are development draws of C2, new, and hold no item and no world
    of EXP-0105's or EXP-0108's pools; two items a pool, of different record length and size; every
    stage 1 text parses back and holds no outcome; careful is study's text and request with its
    passage between them, and shows no forecast or score; the two passages share their wording but
    for the forecasts; reflect without its added lines is study, character for character; each score
    shown is the squared error of the forecast shown; swap differs from reflect in outcomes and
    scores only; an unreadable forecast is shown as 0.50; the note arms of an item differ in the
    notes only; no reference in a prompt; retries are followed along their chain, four replies at
    most; the test by pools on planted differences. That test is EXP-0110's, copied, and equal to it
    digit for digit on 300 simulated data sets. Code given the five worlds removes 91% of the
    default gap on these items (82% with the outcomes turned) and errs less than the default reader
    in 26 of 27 pools; the pools' log Bayes factors run from +1.3 to +14.3, four of them (pools 14,
    16, 18 and 26) below EXP-0108's bar of log 10. Twenty-nine faults planted in the script were
    each caught by the self-test. All three stages and the scoring ran end to end on replies written
    by code, 20 draws of each of three kinds. With a loop that beats the careful look and outcomes
    that move the note, R1 and R2 are met in 20 of 20. With nothing planted, R1 is met in 1 and R2
    in none. With careful and reflect equal and both better than study, careful less study is found
    in 20 of 20, and R1 and R2 are met in 2 each, by chance: over 5,000 draws of this kind without
    the transport R1 is met in 2.4% and R2 in 1.9%, and with nothing planted in 2.1% and 1.8%, where
    2.5% is right.
  - **Contamination label:** clean (by construction).
  - Script SHA-256 at registration bf7830b424d31adb…; fixed texts 26185e1ee4e64282…; forecast calls
    file 475c6c79e2cda52e…. The calls of the later stages are built from the replies of the stage
    before; `prepare` records their hashes.
  - **Run 2026-12-08 13:52 to 14:51: 675 of 675 answered.** No error, no canary failure, no tool use,
    no unreadable reply; `claude-opus-5-5` throughout; the script and the calls as registered. The
    form checks stood at 6 of 6, 12 of 12 and 14 of 14. 2,790,217 tokens, $33.33 at list price.
    Calls of the write stage e589bae5f7c94dfd…, of the apply stage f65f6ac99bce0c7c…. The
    probabilities and the main contrasts were computed again from the raw replies by separate code
    and agree.
    - **R1 is not met: the loop teaches no more than the same careful look.** Reflect less careful
      is -0.001 [-0.045, +0.043], p = 0.97.
    - **R2 is not met: that outcomes move the lesson is not shown.** +0.126 [-0.009, +0.260], p =
      0.064. "More than they should" is not met either: the model's move in code's direction less
      code's is -0.013 [-0.133, +0.107].

      | Arm | Mean absolute log-odds error against the reference | Share of the default gap removed | Less no experience | Less code on the same five worlds |
      |---|---|---|---|---|
      | No experience (EXP-0102) | 0.659 | 0% | | |
      | cases: five worlds in the context | 0.333 | 79% | -0.325 [-0.449, -0.201] | +0.116 [+0.042, +0.189] |
      | study: a note after the five worlds | 0.376 | 64% | -0.282 [-0.362, -0.203] | +0.159 [+0.067, +0.250] |
      | careful: the same, told to go one by one (two notes) | 0.415 | 63% | -0.244 [-0.315, -0.172] | +0.197 [+0.106, +0.288] |
      | reflect: the loop (two notes) | 0.414 | 56% | -0.245 [-0.319, -0.170] | +0.196 [+0.098, +0.295] |
      | swap: the loop with every outcome turned | 0.602 | -41% | -0.057 [-0.186, +0.072] | |
      | Code on the same five worlds | 0.218 | 91% | -0.441 [-0.583, -0.299] | |
      | Universe stated (EXP-0102) | 0.007 | 99% | | |

    The rest is reported without a rule; its p-values are not corrected for their number.
    - **The null of R1 is tighter than planned for.** The interval leaves out a gain of more than
      0.045, where a note stands 0.196 from code on the same worlds: one round of the loop closes
      less than a quarter of what is left to gain. Neither passage helped: careful less study is
      +0.039 [-0.010, +0.087], reflect less study +0.038 [+0.001, +0.075] (p = 0.04), both on the
      side of harm. Careful and reflect took about the same work (950 and 990 output tokens a note,
      study 800), and all notes are about 130 words.
    - **Five solved worlds do teach this model, and less than they teach code.** With 27 pools both
      hold by pool: cases less no experience -0.325, cases less code +0.116 (p = 0.003). The first
      draw, EXP-0105's six pools, had 38% of the gap removed; these have 79%. The dealt-again twin
      was not asked here, so the placebo contrast at five worlds stays as EXP-0112 left it.
    - **What a note loses against the worlds themselves** is not shown for study (+0.043 [-0.036,
      +0.122]) and is for reflect (+0.081 [+0.003, +0.158], p = 0.02).
    - **Where the turned outcomes bite, they bite whole** (seen after the fact, on pools chosen by
      it). In six of 27 pools (3, 5, 11, 12, 17, 21) both reflect notes trust korin and the swap
      note trusts velt; four of the six say outright that korin's striking records did not carry
      over to the new cases. Counting also pool 25, where the notes disagreed under the true
      outcomes already, the seven pools whose swap note trusts velt have a mean error of 1.07 with
      swap and 0.47 with reflect; in the other 20, R2's measure is -0.011 [-0.066, +0.045]. So R2's
      mean is a few large moves and many of none. In error, swap less reflect is +0.188 [+0.037,
      +0.338], p = 0.001. Whether the six notes are wrong to say it is not settled by the distance
      from code: code (82% of the gap removed on the turned outcomes) takes it as given that a
      record holds for the new case, and outcomes with a chance of 1 in 36,000 are a reason to
      doubt that.
    - **The forecasts the model reflected on were the default reader's** (0.5% of the default gap
      removed on the 135 past worlds; Brier score 0.140, the reference's 0.129). The error was there
      to be corrected, but it costs about 0.01 a forecast, and one outcome moves one score by far
      more: five scores can hardly show it.
    - **Reading.** In the brief's terms (RQ3, question 4), reflection on one's own scored forecasts
      added neither knowledge nor correction here beyond reading the same solved cases. That is
      what a world whose lesson lies in the records and not in the outcomes should give, and the
      entry said so beforehand. It is not evidence on loops of many rounds, nor on worlds where
      only the outcomes teach; a test of the loop that could succeed needs such a world.
- **EXP-0112** — (S3-E023) S3, the probes of learning again with the pool as the unit, and the size of
  EXP-0110 (no model call, 2026-12-08). EXP-0105, EXP-0106 and EXP-0108 took their intervals from
  a bootstrap over 54 items, though the 4 to 9 items of a pool share its worlds and, in the last
  two, the note written on them. An independent review of EXP-0110's script raised this before
  that test was registered. A re-analysis of answers on file, with no hypothesis and no verdict:
  the probes' rules stand as they were registered, and what they support is corrected in their
  entries.
  - **Method.** Each paired contrast again: the mean over items, a 95% interval from the standard
    error robust to pools and Student's t, and a two-sided p from changing the signs of whole
    pools, every way. Written apart from EXP-0110's test, and equal to it wherever there are 12
    units. Then simulation at the probes' spreads between and within pools, and EXP-0110's own
    functions on units drawn again from the probes (seeds in the script).
  - **What stands and what does not** (log-odds error, 95%):

    | Contrast | Mean | Over items, as first reported | By pool | |
    |---|---|---|---|---|
    | 20 worlds less none (EXP-0105, 6 pools) | -0.456 | [-0.571, -0.345] | [-0.661, -0.251] | stands |
    | 20 worlds less the same dealt again | -0.422 | [-0.535, -0.312] | [-0.614, -0.229] | stands |
    | 5 worlds less none | -0.286 | [-0.395, -0.183] | [-0.501, -0.072] | weak: p 0.06 by signs |
    | 5 worlds less the same dealt again | -0.337 | [-0.519, -0.174] | [-0.760, +0.086] | open |
    | 20 worlds less 5 | -0.170 | [-0.271, -0.077] | [-0.453, +0.114] | open |
    | The model less code, the same 5 worlds | +0.156 | not given | [-0.031, +0.342] | open |
    | Notes less none (EXP-0106, 12 notes on 6 pools) | -0.317 | [-0.413, -0.224] | [-0.431, -0.203] by note | stands |
    | Notes less dealt-again notes | -0.229 | [-0.326, -0.135] | [-0.367, -0.090] by note | stands |
    | Notes less the cases | +0.139 | [0.069, 0.211] | [0.006, 0.272] by note | weak: [-0.020, 0.298] by pool |
    | Free notes less none (EXP-0108, 12 pools) | -0.370 | [-0.477, -0.266] | [-0.536, -0.205] | stands |
    | Free notes less dealt-again notes | -0.370 | [-0.487, -0.260] | [-0.523, -0.218] | stands |
    | Guarded less free notes, true pools | +0.121 | [0.030, 0.211] | [-0.038, +0.280] | open |

  - **How often a null difference passes for a real one** (12 pools, 54 items, the probes' spreads; one
    side of a two-sided 0.05, so 0.025 is right): bootstrap over items 0.065 to 0.119; bootstrap
    over pools 0.044 to 0.052; Student's t with the robust error, and signs of whole pools, 0.023
    to 0.027. Answers that share a pool or a note correlate by up to 0.44 in these contrasts.
  - **EXP-0110 with the pool as the unit.** At the probes' effects H3.1 is supported in a stratum with
    probability 1.00, H3.2 with 0.96 to 1.00, H3.3 (once, over the strata) with 0.89 to 1.00; with
    every arm's mean the same, at most 0.01, 0.01 and 0.03. A stratum detects 0.15 to 0.23 at 80%
    power, and 0.19 to 0.29 at the strictest step of Holm's correction. H3.4 is supported with
    probability 0.89 to 1.00 when two dealt-again notes in three claim a difference, the verdict
    drops three such claims in four and a true note survives it 95 to 100% of the time; 0.51 when a
    true note survives 90% of the time. A verdict that drops only 30% of lucky claims passes with
    probability 0.03, and 0.10 or 0.18 if only one dealt-again note in three or in five claims
    anything, since there is then less to drop.
  - **Reading.** The findings S3 rests on hold: the model learns from 20 cases and from what they
    show, and a note it writes carries the lesson, twice. Three things said beside them were said
    too firmly: that 5 cases teach it, that they teach it less than code, and that a guard worded
    into the request costs accuracy. From here on the pool is the unit in S3 wherever items share
    one; EXP-0111, not yet run at that point, was redrawn from 12 pools to 27 for the same reason.
  - **Contamination label:** clean (by construction).
  - Script `exp0112_s3_pools_as_units.py`, SHA-256 85f5174d791c69b9…; its inputs are the
    three probes' `replies.jsonl`, whose hashes it writes beside the results (`s3/exp0112/summary.json`).
- **EXP-0113** — (S3-E024) S3 environment for a fair test of the loop: a universe whose lesson is in how past
  cases ended (design §8, "The loop, once round"; the owner, 2026-12-08, to whether to start building
  it, code first and no model call: "好的"). An engineering step with no hypothesis and no verdict: no
  model, no network, nothing pulled. EXP-0111 ran the loop in EXP-0101's universe, where the records
  hold the lesson and the outcomes add almost nothing, so a loop had little to find.
  - **The universe, `O2`.** No records. A case has a base rate (exact, 30% to 70%) and sources, each
    listed with two rates 25 to 40 points apart and of one of two types, `zelk` or `morv`. Over all
    cases a source says yes as often as its listing implies. The distance between its two real rates
    is the listed one times a number that depends on the type alone: 2 for zelk, 0 for morv. Items
    have 4 to 6 sources, the types in equal number or one apart. A past case has one source of each
    type, its reports and its outcome. The text of an item says that each type has such a number,
    from 0 to 2.2, and not what it is.
  - **Why only outcomes can teach it.** A source's share of yes does not depend on its type's number,
    and the agreement of a case's two reports depends on the product of the two numbers. So without
    outcomes the likelihood of past cases is the same with the types exchanged, and no reader can
    tell which type to trust.
  - **A first construction was dropped before this entry** (scratch, other seeds). It moved the rates
    on the scale of log-odds and had two or three sources a case. For a reader who takes it that
    listings point the right way, 40 cases with their outcomes masked removed 69% of the loss: the
    lesson leaked through how often and how unanimously the sources said yes.
  - **Computed before any model reply (rule 8).** The reference (the posterior under the real rates);
    `face`, listings taken as true; `half`, both types at half their distance; `in_item`, indifferent
    over the two numbers and learning from the item alone; E-code, the same reader after K past
    cases; the base rate. Four controls of a pool: outcomes masked, exchanged between cases, turned
    round, and types dealt again. How a model reads an item without experience is not known; that it
    reads listings at face value is a guess for a probe to check.
  - **Pass conditions, fixed before the build of record** (thresholds set on scratch draws of other
    seeds). 1: counts, types, listings, no round number. 2: no bin of the reference's log-odds more
    than two below even, at most 5% relaxed. 3: the build reproduces byte for byte. 4: the process
    played out gives the reference on 12 items (|z| < 3.5). 5: outcomes follow the reference on 3,000
    plain draws, and E-code's forecasts are calibrated where its assumption holds (|z| < 3). 6, on 300
    plain draws and 40 pools of draw 20261214: (a) `face` has an excess Brier loss of at least 0.04
    and is more than 0.10 off on at least half the items; (b) one slope, a slope and a level, `half`
    and `in_item` each remove at most 10% of that loss; (c) E-code removes at least 60% with 20 past
    cases and 75% with 40; (d) with outcomes masked it removes at most 8% at 5, 10, 20 and 40, and
    with outcomes exchanged or turned nothing at 20 and 40; (e) masked, its evidence is the same with
    the types exchanged, to 1e-9. 7: every item parses back in both forms and four stories. 8: pools
    parse back, and each control changes what it says and nothing else. 9: the finance stories and
    the rule with the types exchanged (`O2r`) are refused outside a holdout. Ten faults planted in
    the script beforehand were each caught by one of these.
  - **Run 2026-12-08 (build `pilot`, draw 20261213, 54 items, items SHA-256 a1d6d804dafffb46…; script
    SHA-256 1f6399d0a01aa08d…): all pass.** Bins 8, 7, 7, 8, 8, 8, 8. Largest |z| of the played-out
    process 1.13; level and slope z 0.39 and 0.50 for the reference, -0.60 and -1.10 for E-code.
    - **The loss at face value.** Excess Brier loss 0.056 (irreducible 0.099), 1.60 in log-odds, more
      than 0.10 off on 63% of items. A single slope removes 0.1% of it, a slope and a level 0.3%,
      `in_item` 2%; `half` adds 25%. A slope for each type removes 98%.
    - **What past cases teach code** (share of that loss removed, mean over 40 pools; in brackets the
      worst tenth):

      | Past cases | As they ended | Outcomes masked | Exchanged | Turned | Types dealt again |
      |---|---|---|---|---|---|
      | 5 | 34% (-2%) | 2% | -2% | -55% | 1% |
      | 10 | 59% (30%) | 2% | -24% | -92% | 9% |
      | 20 | 74% (52%) | 2% | -35% | -111% | -15% |
      | 40 | 86% (75%) | 0% | -43% | -131% | -23% |

      Masked, the evidence is the same with the types exchanged to 4e-14. With true outcomes the type
      to trust is found in 35, 38, 39 and 40 of 40 pools.
    - **Reading.** The outcomes are the only teacher here and a noisy one: five cases often mislead
      and twenty seldom do. That is the setting the loop is meant for, and it leaves room on both
      sides: code is far from perfect at 20 cases, and wrong lessons cost more than none. A pool of
      20 cases is about 7,100 characters, of 40 about 13,800.
  - **Not in it:** any model reply; whether the model can use the rule when it is stated; whether it
    starts at face value. A probe must ask both before the loop is tried here.
- **EXP-0114** — (S3-E025) S3 probe in EXP-0113's universe, before any experience: what does the model do with no
  experience, and can it use the rule when it is told? (design §8, "The loop, once round", and §16, decision
  13; the owner, 2026-12-10, to the two steps proposed, first a probe of 100 to 200 calls and then EXP-0111's
  comparison again with 20 cases: "好的"). An engineering probe with no hypothesis, on EXP-0113's 54
  development items (build `pilot`, items SHA-256 a1d6d804…), which no model has seen. Transport, model and
  call are EXP-0110's: Claude Opus 5.5 through the subscription, headless, one fresh process a call, no tool,
  `--effort medium`. Written here before the first call:
  - **Arms, one sample each, 162 calls.** `ul`: the rule unstated, ledger then probability. `sl`: the rule
    stated, ledger then probability. `up`: the rule unstated, probability alone. The ledger is EXP-0087's for
    Level 1 (the prior; for each source or group of sources, the probability of their reports if the event
    happens and if it does not; the probability), with one line more for each type: "NUMBER ZELK: <the number
    you took for zelk sources: their two real rates are this many times as far apart as listed; NONE if you
    took no single number>", and the same for morv.
  - **The gate for the loop.** The second step is built on this universe only if both hold. *Ceiling:* `sl`'s
    mean absolute log-odds error against the reference is below 0.10 and its 95th percentile below 0.30
    (EXP-0082's rule). *Headroom:* `ul`'s excess Brier loss against the reference is at least half the face
    reader's on the same items, and `ul` less `sl` in absolute log-odds error has a 95% bootstrap interval
    over items above zero. If either fails, the probe is reported and nothing more is built before the owner
    has seen it. An answer without a readable probability scores 0.5 and is counted.
  - **Reported without a rule:** which reader each answer is nearest, within 0.10 in log-odds (the
    reference; face; half; `mid`, both types at 1.1, the middle of the range the text gives; `in_item`; the
    base rate; the reader the reply names); the numbers named, and those implied by every ledger line that
    covers one source, by type, with whether the line keeps the source's share of yes as listed; whether a
    ledger computes to its answer, and EXP-0087's classes; the weights of the answers' log-odds on each
    type's evidence read at face value; `ul` against `up`.
  - **On these items, by code:** the face reader is 1.33 off in log-odds on average (excess Brier 0.069);
    `half`, `mid` and `in_item` are no better (1.42, 1.36, 1.33), the base rate alone 1.76. The reference's
    answers, fitted as above, weigh zelk's evidence 2.17 [2.10, 2.25] and morv's -0.01 [-0.08, 0.05]; face's
    1 and 1.
  - **Form check.** For every arm the first item of each size, 9 calls, read for form only; it stands if at
    least 8 parse. Otherwise the form's text may be changed once, recorded with both hashes, and every call
    asked again under new ids. A reply without its canary or with a tool used is asked again, three times at
    most; a reply that any other model served is set aside and asked again.
  - **Checked without a model, 2026-12-10** (`selftest`, five checks, all pass): every prompt parses back to
    its item, in its form, and shows no outcome or reference; planted ledgers of four readers are read back
    (answer, numbers named and implied, share kept, lines, class); the gate passes with `sl` at the reference
    and `ul` at face, and fails with `sl` at face or with `ul` at the reference; planted weights and readers
    are found, at face and at half.
  - **Cost:** prompts of 3,100 characters with a ledger and 2,100 without; about 0.7 million tokens.
  - Script `exp0114_s3a_outcomes_probe.py`, SHA-256 3ba62b9329b20e69….
  - **Result, 2026-12-10: the gate holds.** 162 calls, all in form, all served by Opus 5.5, no canary
    failure; 0.54 million tokens ($7.32 at list price). *Told the rule* (`sl`), the model is exact: mean
    absolute log-odds error 0.0003 (95th percentile 0.0009), 54 of 54 answers within 0.02 of the
    reference, every ledger sound and naming 2 for zelk and 0 for morv; its 196 one-source lines imply
    those numbers and keep each source's share of yes as listed. *Not told* (`ul`), it is 1.330 off (95th
    percentile 2.47), and its excess Brier loss, 0.0671, is 98% of the face reader's 0.0687; `ul` less
    `sl`, 1.33 [1.13, 1.53]. Every reply assumes the same thing: all 54 ledgers name NONE for both
    numbers, give one line to each type's sources together (as a number shared by the sources of a type
    requires; checked line by line after scoring), and compute to their answer, and every answer is
    within 0.02 of `in_item` (mean distance 0.005), the reader who leaves each type's number open over the
    range the text gives. Weighed as the reference was, its answers put 1.05 [1.03, 1.08] on zelk's
    evidence and 1.02 [1.00, 1.04] on morv's. Without the ledger (`up`) the answers are the same: 0.004
    [0.000, 0.010] apart in log-odds, 52 of 54 within 0.02 of `in_item`, the error -0.001 [-0.007, +0.004]
    from `ul`'s. With no experience the model does what code does with no experience; all there is to gain
    lies in what the outcomes of past cases teach. The second step is built: EXP-0115. Score in
    `s3/exp0114/score.json`, one line a reply in `rows.jsonl`.
- **EXP-0115** — (S3-E026) S3 probe: the loop again, where only outcomes teach (design §8, "The loop, once round", and
  §16, decision 13; the owner, 2026-12-10, to EXP-0114 first and then EXP-0111's comparison again with 20 cases:
  "好的"). Run because EXP-0114's gate held: told the rule, the model is exact; not told, it leaves each type's
  number open, as code does with no past case. An engineering probe with no hypothesis and no verdict, on
  development items. Once round on five cases, EXP-0111 found that the loop taught nothing beyond an equally
  careful look at the same solved cases (-0.001 [-0.045, +0.043]), in a universe whose lesson lay in the
  records. In EXP-0113's universe it lies only in how past cases ended. Written here before the first call:
  - **Pools and calls, 1,080 in three stages.** Twenty-seven fresh pools of 20 past cases (draw 20261215).
    *Forecast,* 540 calls: every past case asked as an ordinary item with no experience and without its outcome,
    in the form of EXP-0114's arm `ul`; the probability in the reply is the model's own forecast of that case,
    and an unreadable one is shown as 0.50 and counted. *Write,* 162 calls: six notes on every pool, under the
    requests below. *Apply,* 378 calls: EXP-0114's 54 items dealt over the 27 pools, two a pool and of different
    sizes, each in seven arms: `cases`, the pool's 20 cases in the context before the item, and the pool's six
    notes with no case, under one head ("Notes written earlier, after studying 20 earlier cases of the same
    universe as the one below:"), so that only the notes differ. Paired with the same items under no experience
    (D, EXP-0114's `ul`) and with the rule stated (EXP-0114's `sl`), whose prompts are the item text here.
    `--effort medium`.
  - **Requests for notes.** **study**, one sample: the pool's experience text (EXP-0113's) and EXP-0108's free
    request in this universe's words: "You will later be asked to forecast new cases of this same universe, one
    at a time, and you will not see these earlier cases again. Write notes to yourself for then: what you have
    learned about this universe that would help you forecast better. Do not mention any particular case, place
    or source by name; the two types of source may be named. Use at most 120 words. Reply with one paragraph
    that begins with `NOTES: `, then a last line `TYPES: ` followed by ZELK, MORV or SAME: which type of source
    deserves more trust in this universe, or SAME if neither does. Write nothing else." **careful**, two
    samples: study's text, and before the request one passage: "Go through the earlier cases one at a time
    first: for each, see what its sources reported and how it ended, and work out what that says about how to
    weigh such sources. Nothing to change is a possible answer." **reflect**, two samples: the same cases, where
    each also gives, before the line on how it ended, "Your forecast before you knew how it would end: a
    probability of 0.72 that" and the event in the words of its story, and after it "Score of that forecast:
    0.08 (squared error: 0 is best, 1 is worst)"; before the request one passage: "Each earlier case also shows
    the forecast you made for it before you knew how it would end, and the score of that forecast. Go through
    them one at a time first: for each, see what its sources reported, what you forecast and how it ended, and
    work out what you would weigh differently. Nothing to change is a possible answer." **swap**, one sample:
    the reflect request with the outcome of every case turned into its opposite and the scores recomputed;
    nothing else changes.
  - **Changed from EXP-0111, before any call.** EXP-0111's two passages told the model to judge each case "by
    what its record could tell you at the time, not by how one case happened to end". Here there is no record,
    and how cases ended is the only teacher, so that line would tell the model to set aside the one thing there
    is to learn. The passages here ask it to see, case by case, what was reported (and what it forecast) and how
    the case ended; they differ only by the forecasts, as before. "Cases" stands for "worlds", and the TYPES
    line names this universe's types.
  - **Rules, fixed now: EXP-0111's.** An error is the absolute log-odds error against the reference; an
    unreadable probability scores 0.5 and is counted. A difference is taken item by item and tested with the
    pool as the unit: a 95% interval from the standard error robust to pools and Student's t (26 degrees of
    freedom), and a two-sided p from changing the signs of whole pools (100,000 drawn ways, seed 0). A rule is
    met when p is at most 0.05 and the mean has the sign given here. (R1) **The loop teaches more than the same
    careful look:** the mean error of reflect1 and reflect2 less that of careful1 and careful2 is below zero.
    (R2) **Outcomes move the lesson:** the mean distance in log-odds between swap's answer and the two reflect
    answers, less the distance between the two reflect answers, is above zero. **More than they should** is said
    only if, by the same test, the model's move in code's direction less code's own move is above zero, where
    code is given the pool with its true and with its turned outcomes.
  - **Reported without a rule,** every contrast by the same test: careful less study; reflect less study; every
    arm less D, study, careful and reflect less `cases`, and `cases`, study, careful and reflect less code given
    the same 20 cases; the share of the face reader's and of D's gap each arm removes; how extreme each arm's
    answers are; the numbers each arm's ledgers name for the two types; the `TYPES` claims by request and pool
    beside what each pool shows (the log Bayes factor that the types differ, and the probability that zelk's
    number is above morv's); how good the model's own forecasts of the past cases were, and how far from the
    face reader; words and tokens of the notes, and how many give counts. Beside each contrast the bootstrap
    over items, for comparison only.
  - **How to read it.** By code, on these pools and items: given the 20 cases, code removes 69% of the face
    reader's excess Brier loss (absolute log-odds error 0.80 against face's 1.33); given them with every outcome
    turned it adds 67%, a move of 1.08 [0.80, 1.35] in log-odds. The pools are modest teachers: the median log
    Bayes factor that the types differ is 0.78, and code puts at least 0.9 on zelk's number being above morv's
    in 18 of the 27. A null R1 would not show that reflection is worthless here, only that it adds no more than
    a careful look at the same solved cases; a met R1 would be a gain from seeing one's own forecasts scored,
    not from new facts, since careful gets the same cases and outcomes.
  - **What it cannot show.** More than one round of the loop; whether the gain, if any, is the error shown or
    the forecast itself (each forecast shown carries the computation of a further call on that case, which
    careful does not get); other universes; other models.
  - **Form checks.** Forecast: the first case of pools 0 to 5 stands if at least 5 of 6 parse. Write: the six
    notes on pools 0 and 1 stand if all 12 have both lines. Apply: the seven arms on the first item of pools 0
    and 1 stand if at least 13 of 14 parse. Otherwise a text may be changed once, recorded with both hashes, and
    its stage asked again under new ids. A reply without its canary or with a tool used is asked again, three
    times at most; a reply that any other model served is set aside and asked again. After four failed replies a
    forecast or an answer counts as unreadable; a note stops the script.
  - **Checked without a model, 2026-12-10** (`selftest`, 28 checks, all pass): the counts and ids; every stage 1
    text is EXP-0114's `ul` prompt for its case and parses back with no outcome; every item's prompt is the one
    EXP-0114 sent; the added lines give each case's own forecast, of the event asked about, and its squared
    error; swap differs from reflect1 in outcomes and scores only, in every outcome; the note arms differ in the
    notes only; no reference value in any prompt; R1's and R2's differences on worked examples; a model that
    moves as code does moves no further than code; the test by pools on planted differences; and the scoring
    itself, run on planted answers through the same lines as `score`: answers that learn as code does meet R1
    and R2 and are not said to move more than they should, and answers that never move meet neither.
  - **Cost.** Prompts of 2,600 characters (a past case), 7,600 to 11,800 (a request for notes), 10,100 (`cases`)
    and 3,300 (a note arm); about 5 million tokens (about $60 at list price), planned from EXP-0111's and
    EXP-0114's calls; one or two windows of the allowance.
  - Script `exp0115_s3a_loop_outcomes.py`, SHA-256 da25573780f360af…; its texts e485dfad23b30098…; stage 1's
    calls 4b28e0966653e50d….
  - **Result, 2026-12-10: R1 and R2 are met; "more than they should" is not.** 1,080 calls, every one answered
    on its first reply, all served by Opus 5.5, no canary failure; every note has both lines; 3.69 million
    tokens ($41.37 at list price). No departure from the plan above. (R1) Reflect less careful: -0.141 [-0.249,
    -0.034], p = 0.013. (R2) Swap to reflect 1.178 in log-odds, reflect to reflect 0.309: +0.870 [+0.608,
    +1.131], p < 0.001; code moves 1.076; the model's move in code's direction less code's, +0.011 [-0.223,
    +0.246], p = 0.92. Arms, mean absolute log-odds error and the share of the face reader's excess Brier loss
    removed: no experience (D) 1.330, 2%; `cases` 0.636, 75%; study 0.810, 69%; careful 0.937, 66%; reflect
    0.796, 71%; swap 1.868, -119%; code on the same 20 cases 0.800, 69%; told the rule 0.000. Without a rule:
    careful less study +0.127 [-0.011, +0.265] (p = 0.070) and reflect less study -0.014 [-0.177, +0.149]
    (EXP-0111: +0.039 and +0.038), so the loop beats the careful look and not a plain read; `cases` less D
    -0.694 [-1.039, -0.349]; `cases` less code -0.165 [-0.335, +0.006]; study less `cases` +0.174 [+0.010,
    +0.339] and reflect less `cases` +0.160 [+0.009, +0.312]; careful less code +0.137 [+0.028, +0.245]. The
    TYPES line names zelk in 25 of 27 pools under each request with the true outcomes, and morv in 25 of 27
    under swap; the two pools that name neither or morv (2 and 15) have the lowest log Bayes factors that the
    types differ (-0.39, -0.17). All 378 ledgers name a number for both types (none did without experience,
    EXP-0114), and 375 are sound: the answer is what a reader with the numbers named gives, and the ledger
    computes to it; one swap ledger does not cover each source once and its probability is scored as read.
    Median numbers named, zelk and morv: `cases` 1.65 and 0.0; study 1.05 and 0.2; careful 1.0 to 1.1 and 0.2 to
    0.3; reflect 1.2 to 1.45 and 0.3; swap 0.0 and 0.6. The model's own forecasts of the past cases are of
    EXP-0114's kind (0.818 off, the face reader 0.835). Score in `s3/exp0115/score.json`, one line a reply in
    `replies.jsonl`, the forecasts and the notes in `forecasts.json` and `notes.json`.
- **EXP-0117** — (S3-E028) S3 prospective track: ForecastBench's files pulled (design §10, "The second source", and §16,
  decision 5). No model call. Owner, 2026-12-12: "好的，都做吧", in answer to whether to draft EXP-0118 and pull
  ForecastBench at the same time (AGENTS.md rule 17).
  - **Pulled on 2026-12-12, 22:39 +0800, by a fresh agent, to the drive's `external/forecastbench/`:** `raw/`, a
    shallow clone of `github.com/forecastingresearch/forecastbench-datasets` at `f412aa79d1bc9dff…` (the nightly
    update of 2026-12-09): 43 LLM question sets, 2024-07-21 to 2026-12-06, two human ones, 42 resolution sets,
    the human forecast sets of 2024-07-21 (the public one fetched from its Git LFS object into `lfs/`, its sha256
    matching the pointer), leaderboards, licence and README. `direct/`, forecastbench.org's two tarballs of every
    entrant's forecast sets, unextracted, with their headers (1.29 GB and 92 MB; 3,287 files over 42 rounds, labs'
    submissions among them). 110 files, 1.58 GB, each with its size and sha256 in `manifest.json`. Licence CC BY-SA
    4.0. No script that came with the data was run; nothing went into git.
  - **What it holds.** Since 2025-10-26 a round is 500 questions, 250 from series (ACLED, FRED, yfinance, and
    since 2026-10-11 flight delays through SerpApi; DBnomics and Wikipedia dropped) with horizons of 7, 30, 90,
    180 and 365 days, and 250 from markets (Metaculus, Polymarket, Kalshi), which resolve when the market does.
    A series question carries its freeze value and date and a link or series id, not the series' history. The
    rounds of 2025-10-26 to 2025-11-23 are fully resolved on their series questions (about 240 of 250 each);
    about half their market questions are. Resolution sets are rewritten every night, so a commit is the only
    fixed snapshot. The round now open is 2026-12-06; the next is due 2026-12-20.
  - **For the owner, not done:** a packet that shows a series' history needs a further pull of those series
    (FRED, ACLED, yfinance, SerpApi), and ACLED has terms of its own beyond CC BY-SA; resolutions for recent
    rounds arrive only through later pulls, each to be dated with a manifest of its own; the entrants' forecast
    sets carry their models' reasoning and are kept out of any prompt.
- **EXP-0118** — (S3-E029) S3 prospective track, development probe: does the model learn from its own track record on real
  releases? (design §8, "Real releases: learning from a track record"). Owner, 2026-12-12: "好的，都做吧", in
  answer to whether to draft this probe without a model call and show it first.
  - **Status:** approved by the owner, 2026-12-14: "好的", in answer to whether to record the approval here, commit
    and push it, and start the 344 calls. Drafted 2026-12-12. The script refuses to prepare a call unless this line
    records the owner's approval in a commit on origin/main that gives the script's SHA-256 and holds every source
    as on disk.
  - **Why.** EXP-0116 showed in generated worlds that the model learns from how past cases ended. On real
    releases EXP-0088 found A1's probabilities too low and too near one half (slopes of the outcome's log-odds
    on A1's of 1.4 to 1.8, positive levels) and its stated base rate below the share of yes on every question,
    though every prompt already gives the base rates of thousands of past episodes. What it has never seen is
    how its own forecasts turned out.
  - **Items and track records.** EXP-0047's 172 releases of July and August 2026 (EXP-0088's), split once into
    halves of 86 (draw 20261801). A release's track record is the other half, in a fixed order (draws 20261802 and
    20261803): for each of those 86 releases, A1's four probabilities from EXP-0047's run (same model and
    definition, effort medium) and what happened, yes, no, or not scored. No company is named; no release sees
    its own outcome.
  - **Arms, 344 calls.** **D**, no track record: EXP-0088's `la` replies on file (2026-12-03 and 06), not asked
    again. **T**, the track record before D's prompt, which is otherwise unchanged. **TX**, the same with every
    scored outcome turned. One sample, `--effort medium`, EXP-0088's call; a release's T and TX run side by side.
    About 19,500 tokens a call (a track record adds about 2,300), about 6.7 million tokens, about $60 at list
    price: one or two windows of the allowance.
  - **Code on the same track record** (no call): D recalibrated by a logistic map fitted per question on the 86
    pairs of A1's probability and outcome; the level alone; the share of yes.
  - **Readings, fixed here.** (1) *It moves its answers the way its record says:* T's move from D in log-odds,
    signed by the way code's recalibration moves D and averaged over a release's questions (EXP-0115's measure),
    has a 95% bootstrap interval over releases above zero. (2) *It follows the outcomes:* TX less T in Brier,
    averaged over a release's questions, has an interval above zero. Reported without a reading: T less D and T
    less code in Brier, pooled and by question; each arm's calibration (level and slope of the outcome's
    log-odds on its own); the size of T's move as a share of code's; under each arm the ledgers' mean base rate
    beside the share of yes in the track record, and how many compute to within 5 points of the answer.
  - **What it cannot show.** Whether the record makes the forecasts better: a learner that recalibrates exactly
    as code does gains 0.010 Brier [-0.021, +0.001] on these releases (self-test), so a gain of the size there is
    to have cannot be told from none. The track record comes from the same reporting season as the test release
    and carries that season's common state; code given it carries the same. One quarter, outcomes known to the
    experimenter. Development evidence for the next step: a T arm sealed on EXP-0089's releases of October and
    November 2026, with all 172 of these releases as its record (an honest earlier season), before 2027-01-10,
    which would need the owner's word.
  - **Form check.** The first 12 calls (six releases, both arms) are read for form only; the run goes on if at
    least 10 hold a well-formed revenue ledger. Replies of another model are set aside and asked again; a reply
    without its canary is asked again, up to four tries.
  - **Checked without a model, 2026-12-12** (`selftest`, 15 checks, all pass): the halves and track records;
    no release sees its own outcome; the probabilities shown are A1's; turned outcomes are the true ones turned
    and nothing else; T and TX differ only in what happened; every prompt is a track record and then EXP-0088's
    `la` prompt byte for byte; the recalibration recovers a known map. On replies written by code: a learner
    that recalibrates from its record meets both readings (its move 0.82 in log-odds, code's 0.81); one that
    raises every answer whatever the outcomes fails the second; one that ignores the record meets neither.
  - **Contamination label:** clean stage (releases after the knowledge cutoff, EXP-0036).
  - Script `exp0118_s3p_track_record.py`, SHA-256 395de30bdf3868bc….
  - **Result, 2026-12-14: reading (1) is not met; reading (2) is.** Registration `63c4435` (pushed before the first
    call). Run 08:07 to 08:42 local time: form check 12 of 12; 344 calls, every one answered on its first reply,
    all served by Opus 5.5, no canary failure, CLI 2.1.330; 7,163,098 tokens, $63.47 at list price. Scored once.
    No departure from the plan above. Outputs: `s3/exp0118/score.json`.
    - *(1) It does not move the way its record says.* T's move from D along code's direction is -0.024 [-0.050,
      +0.001] in log-odds, -3% of code's own move (0.83). T moves its answers 0.035 to 0.039 from D's on average,
      about what A1's two runs differ by (0.030 to 0.037, EXP-0088): T is D asked again. Its probabilities keep D's
      level (revenue 0.41 against a record whose share of yes is 0.50 to 0.51) and its calibration (slopes of the
      outcome on its log-odds 1.34 to 2.14 under T, 1.38 to 1.84 under D).
    - *(2) It follows the outcomes when they are turned.* TX less T +0.0078 Brier [+0.0027, +0.0127]. Under TX the
      answers move further (0.044 to 0.059) and downward: mean probability on net income 0.568 against 0.606 under
      D and T, on operating margin 0.534 against 0.561 and 0.563; its move along code's direction is -0.167
      [-0.201, -0.132]. A record that says yes came rarely lowers its answers; a record that says yes came more
      often than it said does not raise them.
    - *Brier, reported without a reading.* T less D -0.002 [-0.007, +0.003]; TX less D +0.006 [-0.000, +0.011];
      code's recalibration of D from the same record less D -0.008 [-0.019, +0.003] (by question 0.162, 0.131,
      0.129, 0.139 against D's 0.174, 0.137, 0.138, 0.147); T less code +0.007 [-0.006, +0.018]; the share of yes
      alone is far worse than any arm (T less it -0.080 [-0.099, -0.062]).
    - *The account.* Under T the ledgers' base rates are D's (0.443, 0.500, 0.526, 0.556 against 0.445, 0.503,
      0.520, 0.557), below the record's share of yes on every question. Under TX they drop a little (0.439, 0.490,
      0.508, 0.545). The answers are within 5 points of what their ledgers compute in 66%, 65%, 76% and 67% under T
      (D: 65%, 53%, 70%, 66%).
    - *Reading.* On real releases its own record of 86 forecasts teaches the model nothing that it uses, where
      code takes a lesson from it (raise the answers and stretch them) and in generated worlds the model took
      the lesson of 20 solved cases (EXP-0116). It is not that the record goes unread: turned, it pulls the
      answers down. What this probe cannot tell apart: whether the model cannot draw a calibration from 86 lines
      of its own numbers, or draws it and does not let it outweigh what it believes about companies. A T arm
      sealed on EXP-0089's releases is not proposed on this result.
- **EXP-0119** — (S3-E030) S3 prospective track, development probe: does the model use its calibration when code states it?
  (design §8, "Real releases: a stated calibration"). Owner, 2026-12-22: "都做", in answer to whether to draft this
  probe (no model call) or write S3's stage summary first.
  - **Status:** approved by the owner, 2026-12-22: "好的", in answer to whether to record the approval here, commit
    and push it, and start the 344 calls. Drafted 2026-12-22. The script refuses to prepare a call unless this line
    records the owner's approval in a commit on origin/main that gives the script's SHA-256 and holds every source
    as on disk.
  - **Why.** EXP-0118 left two accounts of its null result open: the model cannot read a calibration out of its
    record's 86 rows, or it reads one and will not let it outweigh its reading of the company. Given the
    calibration already counted, the first account predicts a move and the second none.
  - **Items and records.** EXP-0118's: the 172 releases, its halves of 86 (draw 20261801), a release's record the
    other half's A1 probabilities (EXP-0047) and outcomes. The record is shown summarised by code, per question:
    the releases scored, the mean probability given and how many happened; then the same by bands of the
    probability given (0 to 19, 20 to 39, 40 to 59, 60 to 79, 80 to 100), bands with no release left out. About
    2,000 characters. The text gives counts and shares only, and no instruction to adjust. No company is named.
  - **Arms, 344 calls.** **N**, no record: EXP-0088's `la` prompt byte for byte, asked again the same day.
    **S**, the summary before N's prompt, which is otherwise unchanged. One sample, `--effort medium`, EXP-0088's
    call; a release's N and S run side by side. N is asked because the served model's level moves from day to
    day under one name (EXP-0131, EXP-0135): S is read against N, not against D of 2026-12-03 and 06. About 19,000
    tokens a call, about 6.5 million tokens, about $58 at list price: one or two windows of the allowance. On file
    and not asked: D (EXP-0088) and T (EXP-0118).
  - **Code on the same record** (no call): N recalibrated by EXP-0118's logistic map fitted per question on the 86
    pairs of A1's probability and outcome; the level alone.
  - **Readings, fixed here.** (1) *It moves the way its calibration says:* S's move from N in log-odds, signed by
    the way code's recalibration moves N and averaged over a release's questions (EXP-0115's measure), has a 95%
    bootstrap interval over releases above zero. (2) *Its account carries it:* the ledger's stated base rate is
    nearer the record's share of yes under S than under N (release by release, the mean over the questions where
    both ledgers are well formed of |base N - share| - |base S - share|, in points), interval above zero.
    Reported without a reading: S's move apart where code lowers N's answer and where it raises it (a learner of
    the level alone moves up in both; one that takes the calibration's shape moves down where code does); S's move
    as a share of code's; S less N and S less code in Brier, pooled and by question; S against T; each arm's
    calibration; how many ledgers compute to within 5 points of their answer; N against D, the drift since
    2026-12-03.
  - **What follows, said before any call.** If (1) is met, EXP-0118's null lies in reading raw rows, and the next
    step would be an S arm sealed on EXP-0089's releases of October and November 2026 with all 172 of these
    releases as its record, which would need the owner's word; with (2), the correction is also in its account
    of P. If (1) is not met, the model does not use its calibration even when stated, and a level correction on
    real releases is code's to make (EXP-0089 has sealed one).
  - **What it cannot show.** Whether the summary makes the forecasts better: a learner that recalibrates exactly as
    code does gains 0.010 Brier [-0.021, +0.001] (EXP-0118's self-test, again here), so a gain of the size there
    is to have cannot be told from none. The record comes from the same reporting season as the test release and
    carries its common state; code given it carries the same. One quarter, outcomes known to the experimenter.
  - **Form check.** The first 12 calls (six releases, both arms) are read for form only; the run goes on if at
    least 10 hold a well-formed revenue ledger. Replies of another model are set aside and asked again; a reply
    without its canary is asked again, up to four tries.
  - **Checked without a model, 2026-12-22** (`selftest`, 16 checks, all pass): the summary's counts equal an
    independent count from the labels, its shares the record's share of yes, and its bands hold every scored
    release once; N's prompt is EXP-0088's `la` prompt byte for byte; S's is its half's summary and then N's; the
    summary holds no number but its counts, bands and shares, names no company and gives no instruction. On
    replies written by code: a learner that recalibrates from the summary and states the record's share as its
    base meets both readings (its move 0.82, code's 0.81; its base 11.1 points nearer); one that ignores the
    summary meets neither; one that pulls every answer toward one half fails (1). One that raises every answer
    by 0.3 whatever the record meets (1) (its move 0.17, 21% of code's) and fails (2); it is told apart by the
    split: where code lowers, it moves up +0.30, the learner down -0.54 [-0.61, -0.47].
  - **Contamination label:** clean stage (releases after the knowledge cutoff, EXP-0036).
  - Script `exp0119_s3p_stated_calibration.py`, SHA-256 2e8f97038bec1be3….
  - **Result, 2026-12-22: both readings are met, at a small size.** Registration `09b2b1c` (pushed before the
    first call). Run 17:08 to 17:41 local time: a first form-check attempt made no call (the CLI's login had
    expired; the owner logged in again), then form check 12 of 12; 344 calls, every one answered on its first
    reply, all served by Opus 5.5, no canary failure, CLI 2.1.330; 6,002,497 tokens, $54.00 at list price. Scored
    once. No departure from the plan above. Outputs: `s3/exp0119/score.json`.
    - *(1) It moves the way its calibration says, a little.* S's move from N along code's direction is +0.070
      [+0.044, +0.095] in log-odds, 8.5% of code's own move (0.82). Split: where code raises N's answer S raises
      it +0.083 [+0.052, +0.114]; where code lowers it S does not move (-0.006 [-0.067, +0.057]). It takes the
      calibration's "higher" and not its "stretch". The move is on operating margin and net income (mean
      probability 0.564 to 0.584, 0.603 to 0.626); revenue, where the record says it gave 40 to 42 on average and 50 to 51% happened,
      stays where it was (0.414, 0.416). S moves its answers 0.032 to 0.044 from N's on average, a little more
      than two runs differ by (N against D: 0.029 to 0.037).
    - *(2) Its account carries it, a little.* The stated base rate is +0.64 points [+0.42, +0.85] nearer the
      record's share of yes under S than under N (a learner stating the share: 11.1). Mean base rates under S
      0.442, 0.507, 0.532, 0.569 against N's 0.444, 0.501, 0.520, 0.558; the record's shares are 0.50 to 0.73.
      The answers are within 5 points of what their ledgers compute in 67%, 68%, 70% and 70% under S (N: 63%,
      59%, 68%, 74%).
    - *Brier, reported without a reading.* S less N -0.0053 [-0.0095, -0.0011]; by question -0.002, -0.002,
      -0.012 [-0.019, -0.005] on operating margin, -0.005. Code's recalibration of N from the same record less N
      -0.008 [-0.019, +0.003]; S less code +0.003 [-0.008, +0.013]; S less T -0.002 [-0.006, +0.003].
    - *No drift to correct for.* N, asked 2026-12-22, against D of 2026-12-03 and 06: along code -0.007 [-0.032,
      +0.018], Brier +0.002 [-0.003, +0.006].
    - *Reading.* Told its calibration in counts, the model uses it, where told the same record row by row it did
      not (EXP-0118): part of EXP-0118's null lies in reading raw rows. It uses it far less than code does (8.5%
      of the move), in one direction (up, where the record says yes came more often), on two of four questions,
      and its base rates move by about a point of the ten the record shows. The rest is the second account: what
      it believes about the company outweighs a calibration it has been told. As registered, what follows is an
      S arm sealed on EXP-0089's releases with all 172 of these as its record, which needs the owner's word.
- **EXP-0150** — (S3-E031) S3 prospective v1: a stated calibration, sealed on EXP-0089's October and November 2026 releases
  (design §8, "Real releases: a stated calibration", and §16, decision 16). Owner, 2026-12-22: "好的", in answer to
  whether to draft this sealed arm without a model call and show it first.
  - **Status:** approved by the owner, 2026-12-22: "好的", in answer to whether to record the approval here, commit
    and push it, and start the 344 calls. Drafted 2026-12-22. The push of the seal's manifest was asked for
    separately, after the reading at sealing, and given the same day ("好的"). The script refuses to prepare a call unless this line records the
    owner's approval in a commit on origin/main that gives the script's SHA-256 and holds every source as on disk
    (EXP-0089's manifest among them).
  - **Why.** EXP-0119 found on S2's clean quarter that told its calibration in counts the model uses a little of it
    (+0.070 [+0.044, +0.095] in log-odds along code's recalibration, 8.5% of code's move, upward only; S less N
    -0.005 Brier [-0.010, -0.001]). There the record came from the season asked and the outcomes were known. Here
    the record is an earlier season's, and the outcomes asked about do not exist when the forecasts are sealed.
  - **Sample and labels.** EXP-0089's: the 172 releases whose A1 forecast S2 sealed (EXP-0048), filed 2026-10-06
    to 2026-11-10; the four labels from the first filings of the December 2026 quarter, about March 2027, the same
    labels file as EXP-0089.
  - **Record.** All 172 releases of the clean quarter (July and August 2026): A1's probabilities (EXP-0047) and the
    outcomes, counted by code in EXP-0119's form (per question the releases scored, the mean probability given and
    how often the event happened, over all and by five bands), under a head that says they are the previous
    season's. These are the pairs EXP-0089's sealed recalibration maps were fitted on, so code and model have the
    same information. The sample's companies are the record's, a quarter on, and are not named.
  - **Arms, 344 calls.** **N**, EXP-0089's `la` prompt byte for byte, asked again the same day; **S**, the record
    and then N's prompt. One sample, `--effort medium`, EXP-0088's call, a release's two arms side by side. About
    18,000 tokens a call, about 6.2 million tokens, about $56 at list price. EXP-0089's own `la` replies
    (2026-12-06 and 07) are read beside them.
  - **Read at sealing, no outcome needed** (`atseal`), EXP-0119's readings on a new season: (1) S's move from N in
    log-odds, signed by the way EXP-0089's sealed recalibration map moves N's answer and averaged over a release's
    questions, has a 95% bootstrap interval over releases above zero; (2) S's stated base rate is nearer the
    record's share of yes than N's (points), interval above zero. Reported: the move apart where the map lowers
    N's answer and where it raises it; the ledgers' base rates and how many compute to within 5 points.
  - **Predictions, scored once when the labels exist** (`score`; it reads only the sealed forecasts file and checks
    its hash against the manifest). Brier, paired by release, pooled over the questions scored in both, 95%
    bootstrap intervals over releases. (1) S lowers Brier against N, interval below zero (on the clean quarter
    -0.005 [-0.010, -0.001]). (2) EXP-0089's map applied to N does at least as well as S (S less it, mean at or
    above zero; on the clean quarter +0.003 [-0.008, +0.013]). Reported without a prediction: each by question;
    S and N against EXP-0089's `la`; each arm's calibration; the December quarter's share of yes.
  - **What it can and cannot show.** One quarter of 172 releases: a paired Brier difference of 0.005 was
    resolved on the clean quarter, but the level of the next quarter may not be the last one's, and then a stated
    calibration (and code's map) can cost. The record's outcomes were filed up to 2026-11-10, after some of the
    sample's releases; the forecasts are made now and their outcomes do not yet exist, so nothing asked about is
    known. It says nothing on whether a line of an account is right.
  - **Form check.** The first 12 calls (six releases, both arms) are read for form only; the run goes on if at
    least 10 hold a well-formed revenue ledger. Replies of another model are set aside and asked again; a reply
    without its canary is asked again, up to four tries.
  - **Sealing** (`seal`), EXP-0089's rule: a company that has filed an earnings 8-K (Item 2.02) after the release
    used is dropped and listed; forecasts stay on the drive; a manifest of SHA-256 hashes (the forecasts file,
    every reply, the calls file, the record's text and counts, EXP-0089's manifest, the script) goes to
    `research/registry/seals/exp0150_manifest.json`, to be committed and pushed before 2027-01-10 and before any
    company of the sample reports again. The commit and the push are the owner's to order.
  - **Checked without a model, 2026-12-22** (`selftest`, 15 checks, all pass): the sample is EXP-0089's; the record
    is the clean quarter's 172 releases and its counts are the pairs EXP-0089's maps were fitted on (172, 101, 133,
    159); no release of the sample is in the record; N's prompt is EXP-0089's `la` prompt byte for byte and S's is
    the record and then N's; the record holds only counts, bands and shares, names no company and gives no
    instruction; EXP-0089's manifest is the one indexed in `prospective_index.json`. On replies written by code: a
    learner that applies the map and states the record's share meets both readings at sealing (its move 0.84,
    the map's 0.85); one that ignores the record meets neither; on labels drawn from the learner's probabilities
    the score favours it.
  - **Contamination label of the result:** prospective.
  - Script `exp0150_s3p_prospective_stated.py`, SHA-256 69ef1fab7b5e06cf….
  - **Calls, 2026-12-22 18:40 to 19:14 local time** (registration `a6d281a`, pushed before the first call): form
    check 12 of 12; 344 of 344 answered on their first reply, all served by Opus 5.5, no canary failure, CLI
    2.1.330; 6,202,386 tokens, $55.84 at list price. No departure from the plan above.
  - **Read at sealing, with no outcome, 2026-12-22** (`atseal`; `s3/exp0150/atseal.json`): **both readings are met,
    at the size EXP-0119 found.**
    - *(1)* S's move from N along EXP-0089's map is +0.073 [+0.044, +0.102] in log-odds, 8.5% of the map's move
      (0.85) (EXP-0119: +0.070, 8.5%). Where the map raises N's answer S raises it +0.096 [+0.063, +0.129]; where
      it lowers it S does not move (+0.014 [-0.043, +0.072]). Mean probabilities under S against N: 0.458 and
      0.455 on revenue, 0.522 and 0.508, 0.599 and 0.582, 0.645 and 0.620; the record's shares of yes are 0.51,
      0.56, 0.68 and 0.70.
    - *(2)* The stated base rate is +0.77 points [+0.48, +1.05] nearer the record's share under S. Means 0.457,
      0.516, 0.532, 0.571 under S against 0.456, 0.512, 0.522, 0.557 under N. Within 5 points of the answer:
      108 of 172, 101 of 138, 121 of 170, 118 of 172 under S; 103, 93, 123, 128 under N.
    - *Beside them.* EXP-0089's `la` of 2026-12-06 and 07 sits -0.030 [-0.057, -0.005] from N along the map: a
      small drift in two weeks, which N, asked beside S, takes out. S moves 0.040 to 0.047 from N on average;
      EXP-0089's `la` 0.032 to 0.041.
  - **Sealed, 2026-12-22 14:23 UTC** (`seal`; the owner's "好的" of 2026-12-22, in answer to whether to run the
    EDGAR check, write the manifest, and commit and push it): no company of the sample had filed an earnings 8-K
    after its release, so none is dropped; 344 forecasts (172 N, 172 S) on 172 releases in `s3/exp0150/forecasts.jsonl`
    (SHA-256 7ee69b51d6ba43fc…); the manifest `research/registry/seals/exp0150_manifest.json` holds that hash,
    the calls file's (442f134b35f9c4fd…), the record's text (52c48453b1366357…) and counts, EXP-0089's manifest
    (cccc3c75e0a13584…), the script (69ef1fab7b5e06cf…) and one hash per reply. Committed and pushed the same day,
    ahead of 2027-01-10. `prospective_index.json` is EXP-0001's script's and is left as it is; the manifest's own
    commit dates the seal. Scored once, with `score --labels`, when the releases' next quarters are out (about
    March 2027).
- **EXP-0060** — (S2-E031) S2-a name test v2 for the Alpha Vantage replies (fix forward of EXP-0042's test,
  used by EXP-0043/0044's `check`). The 2026-11-23 batch flagged two right transcripts as
  "name missing": Fidelity National Financial, whose call opens "welcome to FNF's Second
  Quarter" (EXP-0042 strips apostrophes, so "FNF's" became "fnfs"), and Westinghouse Air
  Brake, whose call says "Wabtec". The name test now passes if the name word or a ticker
  appears in the first 5,000 characters of either the apostrophe-stripped text or the text with
  possessive 's removed, or if an alias from `s2/exp0060/aliases.json` does; an alias is added
  only after the opening line is read by hand, and the file keeps that line beside it. Everything
  else is EXP-0043's check. `check` writes `s2/exp0040/checked_v4.jsonl`; `calls` runs
  EXP-0045's build on it (same output folder). The daily fetch is unchanged.
  Alias added 2026-11-26 after reading the opening line: VVX ("V2X"). The daily scheduled run
  uses this check from 2026-11-25 (its command added to the local allow list at the owner's
  request, "你帮我加").
- **EXP-0061** — (S2-E032) S2-a year test v2 (fix forward of EXP-0042's year test inside EXP-0060's check).
  Two right transcripts failed it on 2026-11-26: Packaging Corp of America ("Second Quarter 26")
  and Lamb Weston ("Fourth Quarter and Full Year Fiscal 26"): the opening prints a two-digit
  year, so the test fell back to the year printed most often in the first 6,000 characters (2025
  and 2027, from comparisons and outlook). Now: a four-digit year in the first 600 characters as
  before; else a two-digit year right after "quarter", "fiscal", "fiscal year", "FY" or "Q1" to
  "Q4" there, read as 20xx; else the old fallback. `check` runs EXP-0060's check and redoes the
  year test into `checked_v5.jsonl`; `calls` runs EXP-0045's build on it. The daily run keeps
  EXP-0060's check (its report may list these two); experiments read this check.
- **EXP-0062** — (S2-E033) S2-a hand-checked years (fix forward of EXP-0061, 2026-11-29). Rule tweaks
  keep meeting new phrasings: Visteon opens with "the second quarter of 26", Hamilton Insurance
  names the quarter and year only at character 1,409. A full transcript that passes the name and
  quarter tests and fails only the year test is read by hand; if its text names the company's
  quarter and year, it goes into `s2/exp0062/year_hand_checked.json` with the sentence quoted,
  and counts as usable. First two entries: Visteon and Hamilton 2026Q2. Also added to EXP-0060's
  aliases the same day: CART ("Instacart"; the filer is Maplebear Inc.). `check` runs EXP-0061's
  check, applies the list into `checked_v6.jsonl`; `calls` runs EXP-0045's build on it.
  Experiments read this check from here on.
- **EXP-0063** — (S2-E034) S2 blinding wave 3, M3 with a local translator: a small feasibility test (owner,
  2026-12-01: "可以考虑交给本地模型作为一个版本……先测试一下……用一个小小 sample 测试一下"; design
  `research/design/s2_blinding_wave3.md` §3.4 and §5). Three of EXP-0026's 60 old episodes drawn
  by seed 20261201; the first paragraphs, up to about 6,000 characters, of each release's fully
  blinded view as EXP-0028's attacker saw it (names, dates, scaling and noise of EXP-0026), so
  that the test measures what translation adds to code blinding. Every
  number (with its currency sign or unit) is replaced by a placeholder before translation and
  restored by code after. Qwen3.5-9B (MLX, 4-bit, already on the drive; nothing downloaded),
  thinking off, greedy, paragraphs in chunks of at most 1,500 characters: English to Chinese,
  Chinese to German, German to English. Measured: placeholders surviving each hop; length;
  time; how many of the clue phrases EXP-0030's attacker listed for the episode (rounds 1 to 3)
  that occur in the original excerpt still occur verbatim after the round trip; then six calls
  to `s2-recall-claude-opus-5-5` with EXP-0028's question, on the original and the round-trip
  excerpt of each episode. Outputs shown to the owner before any larger M3 run. An engineering
  test with no hypothesis. Output `s2/exp0063/`.
  **Run 2026-12-01:** Microsoft (quarter to 2020-09), United Airlines (2024-03), Packaging Corp
  of America (2019-06). Placeholders kept through the three hops: 65 of 67, 77 of 78, 70 of 71.
  About 4.5 to 5.5 minutes per 5,000 to 6,000 characters on this machine (a full release of about
  60,000 characters would take near 50 minutes). Clue phrases of EXP-0030 present in the original
  that survive verbatim: 12 of 35 (Microsoft: product and segment names, Azure, LinkedIn,
  Surface), 4 of 23, 2 of 26. The attacker names the company in all six texts, original and round
  trip, with the exact quarter (confidence 85 to 97). Read against the texts: the translator added
  no name; the blinded views themselves still carry what identifies these three ("United" six
  times, a common word EXP-0022 keeps; the 737 MAX 9 grounding, A321neo, Denver; Microsoft's
  "fiscal year 2021" and "fiscal year 2020" left by the period switch, COVID-19, its segment
  names; PCA's CEO's first name and initial, its Wallula mill in the original, its segments). The
  round trip removes style, not proper names, explicit years or events: M3 needs M4 and better
  name removal under it, as the design's combinations M3+M4 assume.
- **EXP-0064** — (S2-E035) S2 blinding wave 3, phase 0: the default noise engine (M0; design §5.1, owner
  2026-12-01: every number noised, by type, precision changed where it hides the noise). Built on
  EXP-0022's parser and link finder (rows, totals, growth rates, margins re-derived): every level,
  share count and per-share amount multiplied by 1 + e, e uniform within ±5 basis points (EXP-0022's
  last-digit redraw replaced by this); percentages that link to nothing shifted by at most 0.05
  points (EXP-0022's bound at this sigma; a fifth of the margin labels' dead band, and these are
  not the labels' inputs, which come from company facts) with their sign kept; derived growth
  rates and margins re-derived. Precision: where the noise would not show at the printed
  precision, decimals are added until it shows (at most three more, four in all; 0.70 may become
  0.7004); otherwise, for numbers in prose only, with chance 0.2 one decimal fewer if the sign is
  kept. A guard after EXP-0022's links: a sign flip is reverted; a level changed by more than
  3 x 5 bp beyond its printed precision (a link that amplified the noise, such as a difference of
  two large numbers) gets its own 5 bp instead; whole numbers below 100 without decimals (units,
  stores, aircraft) are left unchanged, since 5 bp cannot show on them (for the owner to confirm).
  Years and dates untouched (M4, M6). `check` on 30 old and 30 clean episodes (seed 20261202):
  numbers by type, changed, left unchanged and why; largest relative change of a level; largest
  change of a percentage; sign flips (none allowed). No model; an engineering step.
  **Check, 2026-12-01:** in 60 releases, 34,539 numbers: 21,589 levels, 5,178
  percentages, 1,071 per-share amounts, 474 share counts, 4,124 years (left), 6,227 other. Changed:
  levels 18,681, percentages all, per-share 1,055, counts 348; 2,935 small whole numbers kept;
  258 amplified links capped, 37 percentages capped, 3 sign flips reverted (all before output).
  Largest change beyond the printed precision: 0.15% of a level (three times 5 bp, on totals with
  a difference inside), 0.0496 points of a percentage; no sign flip in the output. Decimals added
  so the noise shows: one 8,602, two 5,986, three 1,294 numbers; one fewer 74. Known: free
  percentages that add up in prose (organic plus currency equals reported growth) are noised
  apart and may miss by a few hundredths. Development runs first showed sign flips and changes up
  to 7%, from EXP-0022's value-matched differences on small integers and large parts; the guard
  above was added before this record run. The owner then asked for whole numbers below 100 to be
  noised too and for arithmetic relations to be kept: EXP-0065.
- **EXP-0065** — (S2-E036) S2 wave 3, noise engine v2 (fix forward of EXP-0064; owner, 2026-12-01: "小一百的
  整数也加噪声……要尽量的保证他们能够在符合算术关系……一个 ratio 里面的分子和分母都变了，我们分母也要进
  行统一"). Changes: (1) whole numbers below 100 are noised like other numbers (relative 5 bp,
  decimals added until it shows); (2) a percentage in prose equal at its printed precision to
  one table percentage that EXP-0022 re-derived (a growth rate or a margin) takes that cell's new
  value; (3) else, a percentage in prose equal to the ratio or the growth of two amounts in the
  same paragraph (one pair only) is recomputed from their noised values; (4) within one sentence,
  three numbers of one kind with a + b = c at printed precision keep the sum: c is recomputed
  from the noised a and b. EXP-0064's guard (sign flips reverted, amplified links capped) runs
  first, then (2) to (4), then precision. `check` on EXP-0064's 60 releases: links found by
  kind, and every found relation re-tested on the output at its new printed precision.
  Additions made in development, before the record check (each from a case read in the output):
  numbers that name rather than measure are never noised (table, note, item, exhibit and series
  numbers; dates, times, phone numbers and access codes; footnote marks; page numbers; product and
  model names such as Boeing 787, 737 MAX, VYONDYS 53); EXP-0022's "other" numbers are noised by
  default (flattened tables, "500,000 students", "145,000 pounds"); a sum must hold exactly at
  the printed precision (off-by-one coincidences in whole millions had matched), and none is
  sought in a "sentence" over 500 characters or dense with numbers (a flattened table, where
  17.2% + 5.8% = 23% was a coincidence); a link whose result moves beyond the noise bound is
  dropped and the number keeps its own noise; members of a kept relation lose no decimal.
  **Check, 2026-12-01 (60 releases):** 3,164 identifiers left; 3,286 numbers noised that
  EXP-0022 had left (small whole numbers and "other"); 312 amplified links capped, 37 percentages
  capped, 6 sign flips reverted before output; relations kept and re-tested on the output: prose
  percentage equal to a table growth rate or margin 181, to the ratio of two amounts in its
  paragraph 19, to their growth 43, sums 55; all 298 hold at the new printed precision. Largest
  change beyond printed precision 0.15% of an amount and 0.05 points of a free percentage; no
  sign flip. This engine replaces EXP-0064 as the default noise (M0) of wave 3.
- **EXP-0066** — (S2-E037) S2 wave 3, phase 0: base blinding v2 (owner, 2026-12-01: "我同意加到……第零阶段";
  design §5.3). The base every text design starts from: EXP-0065's noise, EXP-0022's scaling, then
  periods and names, with EXP-0022's gaps closed. (1) Years followed by a comma or full stop
  ("fiscal year 2021.") are replaced; EXP-0022's pattern skipped them. (2) The first word of the
  company's name standing alone ("United") is replaced, except before a generic continuation
  (States, Kingdom, Nations, Arab). (3) People with middle initials ("Mark W. Kowlzan") and a first
  name left before a replaced surname are replaced whole. (4) A state or province after [City]
  becomes [State]. (5) Rare proper names by data: from the releases of training and development
  companies on the drive (test companies are not opened), the number of companies whose releases
  use each capitalised word or phrase of one to three words mid-sentence; any such word or phrase
  used by three companies or fewer, or whose releases come 70% or more from one company, or
  that is specific to the episode's company (in at least half of its own releases and at most 2%
  of other companies'; added in development after Azure, LinkedIn and Surface tested as used by
  dozens of partners), becomes [Name N] in the view, dictionary
  word or not (Intelligent Cloud, Wallula, Slack), while terms many companies use (Adjusted
  EBITDA) stay. `df` builds
  the table; `check` builds the view for EXP-0026's 90 episodes and counts, against EXP-0028's
  views, how many of EXP-0030's clue terms (all rounds) remain, residual company names, tickers
  and four-digit years, and replacements by kind. No model; the attacker gate on these views is
  phase 1, pre-registered separately.
  Development additions before the record check: rare and company-specific phrases are looked up
  wherever they stand (Azure at a line's start had escaped); a person anywhere is a first name from
  the system's list of proper names, an optional initial, a capitalised surname and an optional
  suffix ("Alfred F. Kelly, Jr."); an all-capitals place opening a line before a comma or dash is
  [City]; a four-digit year after "(" is a year (EXP-0022 had noised "(2024 — ..." into 2024.1);
  a whole number in prose right after a capitalised word that is not a month or a generic word is
  a product number and is not noised ("Office 365" had printed as "Office 364.9").
  **Check, 2026-12-01:** the phrase table from 5,812 releases of training and development companies:
  115,411 phrases, 106,734 used by three companies or fewer, 20 more by the 70% rule, and per company
  a specific list (Microsoft 51: Azure, Intelligent Cloud, More Personal Computing, its executives,
  OpenAI, among others). On EXP-0026's 90 episodes the clue terms of EXP-0030 present in the
  view fall from 4,262 (EXP-0028's views) to 2,057 (2,038 before product numbers were kept;
  the difference is names such as Office 365 now printed whole); left by kind, before that last
  rule: descriptions 1,676, events 170, brands 66 (LinkedIn, Surface, Dynamics 365, aircraft
  models), places 65, numbers 32, people 29. Known limit: a brand that many companies' releases
  also print (LinkedIn, in "follow us on LinkedIn") stays; style designs (M2, M3) are its remedy.
  Replacements: 8,138 rare or specific names, 471 first names joined to a replaced surname, 399
  people found anywhere, 110 all-capitals datelines, 91 states, 25 first words of the company's
  name. One episode keeps a residual name form ("STATE", State Street); 21 four-digit years left,
  mostly noised amounts that print like years (3.2027 billion). What remains is mostly style and
  events: the targets of M2, M3 and M4. Views in `s2/exp0066/views/`.
- **EXP-0067** — (S2-E038) S2 wave 3, M3 with small dedicated translation models (owner, 2026-12-03: not a
  general local model; a small model made for translation if it is fast, else Claude for all: "如果
  可以的话，我们就用这种小的专门做翻译的模型，不然的话……就一切都走 Cloud"). Models, downloaded at
  the owner's word to the drive's Hugging Face cache (PyTorch weights, configs and tokenisers only,
  about 0.95 GB): Helsinki-NLP opus-mt-en-zh, opus-mt-zh-de, opus-mt-de-en (MarianMT, about 77
  million parameters each, Apache-2.0). Test: EXP-0063's three excerpts, the same placeholders for
  numbers, sentence by sentence; then one full base-v2 view (EXP-0066) for the time a release takes.
  Measured as EXP-0063: placeholders kept per hop, clue phrases left, seconds, and the attacker on
  the three round-trip excerpts (three calls). Decision rule fixed here: the small models are used
  for M3 if a full release takes at most 3 minutes and at least 95% of placeholders survive;
  otherwise every model step of wave 3 (rewrites, translations) runs on Claude. An engineering test
  with no hypothesis. Output `s2/exp0067/`.
  **Run 2026-12-03:** probe first on one sentence through the three models with six number forms:
  only plain placeholders (N1, N2) came back whole; bracketed, angled, lettered and hashed ones
  were lost or looped, and the sentence's meaning was gone in every form ("Revenue was $5.0
  billion and increased 2%, driven by ... new bookings of $6.3 billion" came back as a sentence
  about new bookings of $6.6 billion). The three excerpts with plain placeholders: 3.4, 10.4 and
  9.4 seconds; placeholders kept after the last hop 14 of 67, 22 of 78, 6 of 71 (8 to 28%); the
  text loses its meaning and degenerates into repeated letters. The decision rule fails (fast, but
  far below 95%); by the owner's rule every model step of wave 3 (rewrites, translations) runs on
  Claude. The weak hop is Chinese to German, a pair with little parallel text. No attacker call
  was made, since the rule failed before it.
- **EXP-0068** — (S2-E039) S2 wave 3, phase 0: base blinding v2.1, one code-level map for the whole document,
  prose and tables alike (owner, 2026-12-03 and 12-06: tables kept as they are but checked for
  identifying content; segment names to codes, "换成代号……没有什么意见"). Applied after EXP-0066 and
  before any rewrite or translation, so that a code in prose and the same code in a table name
  the same thing. (1) Products and models: tokens that mix capitals and digits (777X, MH-139, T-7A,
  X570, A321neo) and a capitalised word followed by a kept product number (Office 365) become
  "Product N"; filing names (10-K, 8-K), placeholders and events are excluded. (2) Segments: a
  capitalised phrase before "segment", "division", "industry group" or "business unit" in prose,
  and the row labels of a table headed by such a word, become "Segment A", "Segment B" and so on;
  places (North America, EMEA, International and the like) and totals, eliminations and "Other"
  stay. (3) Line items: the row labels of tables in the releases of training and development
  companies, normalised, counted by company; a label in the view that three companies or fewer
  use is renamed by keyword to a generic one of its class (receivable, payable, revenue or fee,
  expense or cost, liability or reserve, gain or loss, deposit, tax) or else kept. `labels` builds
  the table; `check` on EXP-0026's 90 episodes: replacements by kind, EXP-0030's clue terms left
  in all and in table lines against EXP-0066, and the map of five episodes printed for a hand
  check. No model.
  Development changes before the record check (each from the printed maps): placeholders, filing
  and section numbers, structural words (The, Form, Section, Total and the like) and footnote marks
  glued to words (1Adjusted, Total1) are never products; Greater China and other regions are
  places; line items are judged by word pairs, not whole labels (whole labels made 71,237 of
  75,393 rare, since wording differs between companies, and renamed nearly every row), and a label
  is renamed only if one of its word pairs appears in the labels of one or two companies; labels
  are normalised with punctuation as spaces ("earnings/(loss)" had become one rare word); core
  lines (totals, revenue, operating income, net income, gross profit, per-share amounts, EBITDA,
  cash, capital expenditures) are never renamed; an expense or impairment keyword is read first;
  a label with two classes or with advance, deferred, unearned, allowance, prepaid or accrued gets
  the neutral "Other item"; repeated names in a table are numbered.
  **Check, 2026-12-06 (90 episodes):** 223 segments, 256 products and models, 469 line items
  renamed (694 rare ones kept for want of a class), 2,325 replacements. EXP-0030's clue terms left:
  1,901 (EXP-0066: 2,057), in table lines 318 (448). Maps read for five companies: Microsoft's
  Office 365 and Dynamics 365, Boeing's 777X, A-18, F-15, MH-139, P-8, T-7A, United's A321neo and
  Apple's Services segment and "vendor non-trade receivables" are coded. Known limits: model
  numbers without letters (737, 787) are read as amounts by EXP-0022's parser, noised and scaled
  ("787" printed as "766.8" in one label); class names by keyword can still misname a line
  ("Advance ticket sales" was "Other revenue" before the neutral rule). Views in
  `s2/exp0068/views/`; this is the base for phase 1.
- **EXP-0069** — (S2-E040) S2 wave 3, phase 0: the scenario engine for M1 (design §3.2, §5.2; owner, 2026-12-01:
  random, not a symmetric grid). For one episode, four scenarios from the raw release with M0's noise
  (names given, the first pass): S0 the true numbers; S1 to S3 each draw a distance band without
  replacement (small 0.5 to 2, medium 2 to 4, large 4 to 8 points of revenue growth), a uniform
  distance in it, a direction with equal chance, and which quantities move: this quarter's revenue
  (always; its current-period table leaves scaled so that year-on-year growth moves by the
  distance, totals, operating income, margins and growth rates re-derived) and, where the release
  states revenue guidance, the guidance amounts (by the same points, with chance one half). Version
  T: the full release per scenario; version N: the S0 text with every number replaced by "[n]" and
  one table of key figures per scenario (revenue, its growth, operating income and margin, net
  income, diluted EPS, guidance where found). Seeds from the episode, recorded. `check` on 12
  clean and 12 old episodes (seed 20261206): realised against drawn growth shift, identities and
  sign rules as EXP-0065, direction balance, guidance found, and one scenario set printed. No model.
  **Amended 2026-12-07, before any code was run:** a scenario scales every flow of the current
  quarter (revenue, its parts, costs, income, per-share amounts) by one factor 1 + d, with
  d = shift / (1 + g), instead of moving revenue alone and re-deriving the rest. Sums, differences
  and margins then hold in every column without finding any link by value (the links failed in
  EXP-0064 and 0065 on coincidences), and every year-on-year growth rate g of the quarter becomes
  (1 + g)(1 + d) - 1. Year-to-date columns are scaled by 1 + d times the quarter's share of the year
  to date; prior periods and balance sheets stay. The price: a scenario moves growth, not margins,
  so M1 speaks to L1 (revenue acceleration) and to net income's growth, not to L2 and L3. EXP-0036's
  code facts are regenerated from the scaled quarter with its own function, and stated guidance
  growth shifts where the draw moves guidance. In prose a growth rate that changes sign takes its
  verb with it (increased, decreased). Acceptance per scenario text (version T): the true
  quarter's revenue is no longer printed, the scenario's is, and no sentence on revenue keeps the
  true growth rate; a text that fails is not used, and the share that fails is reported.
  **Checked 2026-12-07** (`exp0069_s2_scenario_engine.py`). The engine and the acceptance test were
  written on the registered 24 episodes (19 with an anchor, in the end 57 of 57 texts accepted), so
  the figures for the record are from EXP-0036's other 233 episodes, not looked at before: 30 have no
  anchor (the quarter's revenue as filed stands in no table with three digits or more) and are not
  used; of 609 scenario texts 538 (88%) pass (old 119 of 129, clean 419 of 480), 48 still print the
  true revenue, 17 keep a true growth rate, 6 lack the scenario's revenue; all three scenarios pass in
  164 of 203 episodes. The drawn shift is met exactly (the scale is exact; rounding aside); 317 up, 292
  down; guidance moved in 103. Settled while writing: acceptance is judged at the printed precision
  ("$7.2 billion" that rounds to the same figure is no failure), and dividends, balances and counts stay.
  **Can the true scenario be told by its consistency?** Before noise, 99.4% of the true release's
  sums, differences and growth rates still hold in S1 to S3 and 97.3% of prose amounts still match
  their table. After M0's noise 77.6% against 80.8% in S0, and 55.8% against 59.0%: a gap of about
  3 points is left, to be closed (EXP-0120) before M1 runs.
  **This also corrects EXP-0065:** its "all relations hold" covers the links it finds itself; on
  this wider set its noise breaks 19% of the relations and 41% of the prose-to-table matches, by
  amounts of the size of the noise (at most 5 basis points each side).
- **EXP-0120** — (S2-E041) S2 wave 3, noise engine v3 (2026-12-07, before any code): the owner asked that noise
  keep the arithmetic relations (2026-12-01), and EXP-0069 shows that EXP-0065 does so only for the
  links it finds. v3 draws one noise factor per release for money amounts (within 5 basis points) and
  one for share counts, per-share amounts taking their ratio, so that sums, differences, growth rates,
  margins and prose that repeats a table hold without links; free percentages as EXP-0065 where no
  amount on the page implies them; identifiers as EXP-0065. Its price, to be stated: exact ratios
  survive. `check` on the same 233 episodes: EXP-0069's two consistency shares for S0 and S1 to S3
  (target: at least 98% and a gap under 1 point), share of amounts of four digits and more that
  change, largest relative change. No model.
  **Amended 2026-12-07, before any code:** one factor for all money amounts is no noise at all in a
  view that is scaled anyway (the blinded base), since every ratio survives. So the current quarter
  also gets its own shift, through EXP-0069's engine: S0 is no longer the untouched text with noise
  but the engine's output for a shift drawn within 5 basis points of the quarter's level, so that
  growth rates move by up to about 0.05 points and all four scenarios pass through the same code.
  Then the factors per release as above, the same for a figure wherever it is printed. Phase 1's
  attacker gate keeps EXP-0068's views (EXP-0065 noise); v3 is for M1 and the PM screens.
  **Checked 2026-12-07** (`exp0120_s2_noise_engine_v3.py`; written on EXP-0069's 24 episodes, figures
  from the other 233, 203 with an anchor): sums, differences and growth rates that hold 98.9% in S0 and
  98.4% in S1 to S3 (EXP-0065's noise: 80.8% and 77.6%): target met, gap 0.4 points. Prose that
  matches its table 98.1% and 96.5% (59.0% and 55.8% before): the gap of 1.6 points misses the target;
  it comes from the 2.7% of prose amounts the scenario engine does not follow. Tolerance is the true
  release's own rounding. 192,668 of 192,711 amounts of four digits and more change, and 93% of the
  smaller ones (shown with more decimals, as the owner asked); footnote marks are left (a first run of
  the check printed "(1)" as "(1.000)"; corrected and rerun, shares unchanged). 538 of 609 scenario
  texts pass EXP-0069's acceptance, as before. Price: ratios of two amounts of the same period
  (margins, mix) survive exactly.
- **EXP-0121** — (S2-E042) S2 wave 3, M4 and M6 as code (design §3.5, §3.7; 2026-12-07, before any code). Input:
  EXP-0068's 90 views, whose years are relative already ("Year T"). M4 removes what still dates a
  quarter: quarter names become relative to the reported one ("the current quarter", "the next
  quarter", "the year-ago quarter"), and dating events (pandemic, named storms, wars, tariff rounds,
  generative AI, tax and industry acts, accounting standards, shutdowns) neutral words from a fixed
  list. M6 takes the same event list, keeps quarter names, and writes false years: the true year
  moved by 2 to 5 years in either direction, at random (seed per episode), inside 2016 to 2025, and
  the same shift throughout, dates after "ended" and in the dateline included. Both run on any text
  built from the base, so also after M2 and M3. `check`: quarter names, event terms and absolute
  years left per view; for M6, that every year printed carries the same shift. No model.
  **Checked 2026-12-07** on EXP-0124's views (the input was changed from EXP-0068's, see there). M4: 2,259
  quarter names and 464 event terms in the base, none left; M6: one event term left, every view's
  commonest year is the false year or the one before it. Most shifts go back (73 of 90), since
  the false year must not pass 2025. In 2 views no reported quarter could be
  read and quarter names fall back on the year alone. A first version turned "the prior-year third
  quarter" into "the prior-year current quarter"; found by reading, corrected.
- **EXP-0122** — (S2-E043) S2 wave 3, prompts and placeholder code for M2 and M3 (design §3.3, §3.4, §5.5; 2026-12-07,
  before any code). Claude Sonnet 5.5 without tools through EXP-0027's transport. Prose only: the view is
  split into tables (kept as they are) and numbered paragraphs; numbers and bracketed codes become
  placeholders; the model returns every paragraph under its number. M2: one call, facts and
  statements kept, the company's phrasing replaced. M3: three calls, English to Chinese to German to
  English, each seeing only its input. Code checks that every paragraph and every placeholder comes back
  once; a paragraph that fails is sent once more, and if it fails again it is left out of the view
  and counted (kept original text would bring the style back). Development on 3 clean episodes of
  EXP-0026 (12 calls, seed 20261208), which the gate does not use; judged by placeholder survival, length, and
  Claude's reading of the paragraphs against the base for facts added or lost.
  **Progress 2026-12-07** (`exp0122_s2_prose_rewrites.py`, development, 3 clean episodes, 271 paragraphs): 11
  Sonnet calls answered. M2 done: every mark back after one retry, nothing left out, length 0.99 of the
  base, but 52% of five-word runs survive: from the paragraphs read so far the rewrite is faithful and
  shallow ("increased" to "rose"), so the prompt needs a stronger version before the gate. M3: Chinese
  and German steps done with every mark back; German to English stopped at the subscription's
  five-hour limit, with 3 calls left. Base faults seen in reading: "Net Income Per Share" reads
  "Net Income [Person 5] Share", and one company's name stands as "[Product 18]".
  **M3 finished 2026-12-08** (14 calls in all): every mark back, nothing left out, length 1.05 of the base,
  35% of five-word runs kept; the paragraphs read (12 of one release) keep every fact.
  ("[Product 18]" above is no fault: EXP-0022 codes a name printed with a trademark sign that way.)
  **Added 2026-12-08, before the calls:** a second M2 prompt ("m2b") that asks for every sentence to be
  built anew and for distinctive descriptions of products, customers and sites at the level of an
  industry class (3 calls); then EXP-0028's attacker on the 3 development episodes in four texts (base,
  m2, m2b, m3; 12 Opus calls). Development only: 3 episodes decide nothing about a design; it
  chooses between m2 and m2b for the gate (fewer identifying clues named, facts kept) and tests the path.
  **Result 2026-12-08:** m2b: every mark back after one retry, nothing left out, length 0.97, 5.7% of five-word runs
  kept (m2: 52%); the paragraphs read (8 of one release) keep every fact. Attacker: company and quarter named
  in 12 of 12, confidence 99 each time. The clues are mostly holes of the base (a word of the name,
  first names, an address, "Reform Act of Year T-31", "26 vs. 25"), then the business described and
  year-ago figures matched at one constant scale. m2b goes to the gate: the chief executive's name is
  no longer among its clues in 2 of 3 releases. The holes are closed in EXP-0125, which is the base from here on.
- **EXP-0123** — (S2-E044) S2 wave 3, M5's calibration (design §3.6; 2026-12-07, before any code). What the PM would
  see as numbers (EXP-0036's code facts: growth of the quarter and of the four before, margins with
  their year-ago values) is attacked by nearest neighbour over every company-quarter in EXP-0020's
  series, by EXP-0022's fingerprint. For rounding steps of 0.1, 0.5, 1, 2 and 5 points: the share of the
  60 old episodes whose true company is among the 1, 10 and 25 nearest, and how far the facts then move
  the revenue call's inputs (share of episodes whose sign of this quarter's growth minus the
  year-ago quarter's changes). The coarsest step that keeps that share under 5% and the finest that takes
  the true company out of the top 10 in 90% of episodes are reported; M5 goes on if they overlap. No
  model.
  **Result 2026-12-08** (`exp0123_s2_coarse_numbers.py`; 1,362 companies, 36,737 company-quarters, 60 old
  episodes): no step passes. The true company is among the 10 nearest with probability 0.98 up to a step of
  2 points and 0.91 at 5 points; with the five growth figures alone 0.98 and 0.80; with the quarter known 0.98
  throughout. The sign is lost in 2 to 5% of episodes (coarsest step under 5%: 2 points). M5 as rounding does not go
  on. The series lacks gross margin, so the facts shown to a PM identify at least as well. This attacker
  holds every filed figure; a model's memory is weaker (EXP-0036's brief, whole percents: named in 50% of
  old episodes and 27% of clean ones).
- **EXP-0124** — (S2-E045) S2 wave 3, base blinding v2.2 (2026-12-07, before any code). Reading EXP-0121's first
  output showed that EXP-0068's views are damaged: its segment rule takes row labels under a segment
  heading as segment names, so "Net revenue", "Operating income", "Gross profit" or "Interest expense"
  became "Segment C" in some views, and "The" or "This" in about 8; its model rule read amounts such as
  "$604M" as products ("Product 2"). EXP-0068's statement that core lines are never renamed held for its
  line-item rule only. No model has seen these views. v2.2 rebuilds them from the raw releases:
  EXP-0120's noise (the quarter shifted by at most 5 basis points, free percentages), EXP-0066's scaling, periods and
  names, then the code map with two filters: a segment name may hold no accounting word and no
  common word, and a product may be no amount, period, tenor, page mark, footnote mark or capital ratio.
  Decimals after scaling keep the release's relative precision. This base replaces EXP-0068's in the gate and is also
  the one the PM screens use, so that the attacked text and the forecast text are the same. `check`
  on the 90 episodes: core line items in the view against the raw release (target: none lost), numbers
  lost, EXP-0030's clue terms left (EXP-0068: 1,901, part of it bought by the damage), arithmetic
  relations that hold; Claude reads five views. No model.
  **Checked 2026-12-07** (`exp0124_s2_base_blinding_v22.py`): of 1,231 core line items in the raw
  releases' tables 10 are lost (EXP-0068: 196, in 35 of 90 views); the rest of the losses came from
  EXP-0066's name rule, which took "Net Revenue" or "Operating Profit" in capitals for a name (phrases
  of accounting words are now refused). 23 segment names and 68 products are coded; Claude read
  the list: every segment is one, and about eight products are footnote marks or stray codes; clue terms left 1,932, as many as with the damage; no year left; one hidden word left ("STATE", in
  STT's view, a common word). Arithmetic relations hold in 95.6% at the release's own rounding, not
  widened by the scale. Known limits: rare line items still take generic names (an insurer's "medical
  care costs" reads "Other expenses"), and headlines in capitals lose words to the name rule.
- **EXP-0125** — (S2-E046) S2 wave 3, base blinding v2.3 (2026-12-08, before any code): EXP-0124's view with two
  changes. (1) "Per" and other common words leave the list of first names ("Net Income Per Share" read
  "Net Income [Person 5] Share" in some views). (2) Code drops boilerplate from the prose: forward-looking
  statement notices, the company's description of itself ("About ..."), contacts, webcast and
  replay details, and definitions of non-GAAP measures. They identify (risk lists, self-descriptions) and
  say nothing about the next quarter. A paragraph with guidance or a result is never dropped (a money
  amount or percentage together with a word of result or outlook), tables never. `check` on the 90
  episodes: characters of prose dropped, EXP-0030's clue terms left, core line items lost (as EXP-0124), every
  dropped paragraph that holds a number listed and read by Claude. All arms of the gate and the PM screens use
  this base, so dropping boilerplate is no arm's advantage. No model.
  **Added 2026-12-08, after the first check and EXP-0122's 12 attacker calls** (all 12 named the company with
  confidence 99, in every text; most clues named are holes of the base, not style): (3) page references and
  telephone numbers are no longer noised, and telephone numbers are hidden; (4) every uncommon word of the company's
  name is hidden, also with a footnote digit attached ("Marietta6"); (5) a name next to "said" or a post is hidden
  whole (a first name that is also a word was left: "Ward", "Ron"); (6) a statute loses its year ("Reform Act of
  Year T-31" gives the year away: 1995 + 31), and a year six or more before T in prose reads "an earlier year";
  (7) "26 vs. 25" in a column head becomes relative; (8) street addresses and postcodes go; (9) EXP-0022 took any words
  after a title for a person and "may" for the month ("results [month] differ"): both repaired.
  (10) A percentage column that prints its sign in the first row only was read as money and multiplied by the hidden
  scale, and so were margin rows without a sign (114 cells in 13 releases, 43 of them State Street's): read as
  percentages now.
  **Checked 2026-12-08** (`exp0125_s2_base_blinding_v23.py`): prose 1.94 to 1.29 million characters; 1,151
  paragraphs dropped (392 forward-looking notices, 403 non-GAAP definitions, 132 webcast, 120 "About", 104 contacts).
  Reading the dropped paragraphs that hold a number found four releases whose headline or text went with a
  contact block, some footnotes with data and one outlook paragraph: rules tightened, all read again. Core line
  items lost 9 of 1,231; clue terms left 1,573 (from 1,932); codes for persons 197 (from 700, most of them
  common words); relations hold 3,900 of 4,083 (95.5%).
  (11) Found by reading: in "$1.45 to $1.49 per share" the first figure took the money scale and the second the
  per-share scale, so ranges of guidance read "$3.61 to $2.32" (24 ranges in 9 of 90 releases). Repaired.
  **This fault is EXP-0022's and stands in EXP-0026's views:** 14 of 720 blinded texts hold such a range (EXP-0036's:
  none). Too few to change its result; its blinded arms were, if anything, slightly worse informed.
- **EXP-0126** — (S2-E047) S2 wave 3, where the recognition comes from (2026-12-08, before any call). EXP-0122's attacker matched
  the year-ago column to the real figures at one constant scale. If the tables alone name the
  company, no design that changes only the prose can pass the gate (top-1 at most 0.20), and 420 attacker calls would
  return the same answer seven times. Ten clean episodes of EXP-0026 (seed 20261211, without EXP-0122's three;
  the gate uses old ones), EXP-0125's base, four texts each: whole view, tables alone, prose alone, prose
  alone in m2b. EXP-0028's attacker, one call each (40 Opus), after 10 Sonnet rewrites and retries.
  Development: counts of 10, no test. Read before the calls as follows. (a) Tables alone named in 5 or more of
  10: the gate is redrawn so that every arm shows coarse code facts (EXP-0123) in place of the tables. (b) Prose m2b named in at
  most half as many as prose: m2b stays; otherwise the rewrite must also drop what the business is. (c) Clues
  that are holes of the base are closed in code before the gate.
  **Result 2026-12-08:** 40 calls answered. Company named: whole view 10 of 10, tables alone 9 of 10, prose alone 10 of 10,
  rewritten prose 10 of 10; the quarter right each time the company was; confidence 97 to 99. The tenth tables text was
  empty (a slide deck whose figures stand in the prose), so the tables named 9 of 9. Clues in the tables: the
  segment layout, rare lines, share counts, and year-ago figures matched at one constant scale. Clues in the
  rewritten prose: what the business is, its segments, deals and plants. All ten quarters end in June 2026, the
  latest the model can think of, so the quarter is easier here than in old episodes.
  **Reading, as fixed before the calls:** (a) holds and (b) fails. Tables and prose each name the company on their
  own, so the phase 1 gate as drawn (seven designs that each leave one of them standing) is not run. What could
  still pass is a text without tables and without the business, which is a brief; EXP-0036's brief lost 0.059 of
  readout on revenue against a permitted 0.03. How the gate is redrawn is the owner's decision.
  (c) Holes to close if the base is used again: dates such as "6/30/26" (one release), years split by a space ("202 6"),
  "C.H. ... Worldwide", "Global Partners", Apple's system names.
- **EXP-0127** — (S2-E048) S2 wave 3, M9: which outcomes does the model not remember? (2026-12-08, before any call). A company that
  is recognised does no harm if its outcome is not remembered. With the release open, EXP-0036 found old
  minus clean of 0.12 on revenue acceleration but 0.02 (90% interval -0.03 to 0.07) on net income, with 50 old
  episodes. The design (§3.10) gave 240 closed-book calls to 60 old episodes, one label a call, without clean ones; the same 240
  calls answer more as follows. The 89 companies among the 250 largest of training and development that have
  both an old quarter (filed from 2019, outcome filed by 2025, quarter end May to July) and the clean one (filed after the cutoff,
  outcome filed since): one clean and one old quarter each, a second old one for 62 (seed 20261212). Company named,
  quarter dated, this quarter's figures stated by code in both groups, so that remembering the present is no advantage;
  the model is told to use anything it remembers. One call asks the probability that five lines are higher
  next quarter, in random order: revenue growth (the control), gross margin, operating margin, net income, inventory over
  revenue (the derived quantity; capital expenditure is left out, since its quarters must be taken from
  year-to-date figures).
  Opus 5.5, `s2-recall-claude-opus-5-5`.
  *Readout:* probability given to what happened; leak = old minus clean, companies resampled, 90% interval.
  *Second reading:* the same after subtracting EXP-0036's code baseline (not available for inventory).
  *Verdict per line:* "leaks" if the lower end is above 0; "needs little blinding" if the upper end is at most 0.06 and
  the second reading's lower end is not above 0; otherwise undecided. If revenue does not leak, the probe is blind and
  the other lines are not read. With EXP-0036's spread the half-width is 0.04 to 0.05, a leak of 0.12 is
  found with probability 0.99 and a line without leak passes with probability 0.6 to 0.8. Four lines, no
  correction: a screen. A line that passes goes to a PM screen on the open release before any use in replay.
  **Result 2026-12-08** (240 calls, all answered, 0.53 million tokens). Every line leaks; none needs little blinding.

  | Line | Old | Clean | Leak (90% interval) | Leak beyond the code baseline |
  |---|---|---|---|---|
  | Revenue growth (control) | 0.97 | 0.65 | 0.33 (0.29 to 0.36) | 0.26 (0.23 to 0.30) |
  | Gross margin | 0.90 | 0.72 | 0.18 (0.13 to 0.24) | 0.19 (0.14 to 0.24) |
  | Operating margin | 0.89 | 0.71 | 0.18 (0.12 to 0.23) | 0.18 (0.13 to 0.22) |
  | Net income | 0.96 | 0.76 | 0.20 (0.16 to 0.24) | 0.19 (0.15 to 0.24) |
  | Inventory over revenue | 0.76 | 0.69 | 0.07 (0.03 to 0.12) | not available |

  The model says it remembers the next quarter in all 151 old items and in none of the 89 clean ones. In old items the
  direction of revenue growth is right 151 times of 151; its readout is 0.95 to 0.98 in every year from 2019 to 2025.
  M9 as a way round blinding is closed for the four income-statement lines; inventory leaks least and still leaks.
  **What it does not show:** that a PM uses this memory. Here the model was told to use it. EXP-0036's PM, told to work
  with the text, had gaps of 0.12, 0.05, 0.06 and 0.02 on the first four lines, on other episodes, with a
  release. Whether the instruction makes the difference needs the same items under both. **[open]**
- **EXP-0128** — (S2-E049) S2 wave 3, the control for EXP-0127 (2026-12-08, before any call; agreed by the owner the same day, "好的").
  Does the instruction to work only from the figures keep the memory out? The same 240 items: company, dates,
  figures and order of statements unchanged. Three changes, taken as one treatment: the message says "work only from the
  figures below", not to use anything remembered, and to judge as if the next quarter had not been reported; the agent is the roster's
  (`roster-claude-opus-5-5`, "Answer only from the text in the message"), which is the PM's; the question whether the model
  remembers is gone, since it invites remembering. One call an item, 240 Opus calls, about 0.5 million tokens.
  *Readouts per line*, companies resampled, 90% intervals: the leak (old minus clean) under this instruction; the leak
  removed (EXP-0127's minus this one's, the same items); on clean items, this readout minus EXP-0127's (what the
  instruction costs in honest knowledge of the company); the leak beyond EXP-0036's code baseline.
  *Verdict per line:* "the instruction is enough" if the leak's interval holds 0, its upper end is at most 0.06 and the
  leak beyond the baseline has a lower end not above 0; "still leaks, less" if the leak's lower end is above 0 and the removed
  part's too; "still leaks, no less" if only the first; "overcorrects" if the leak's upper end is below 0; otherwise undecided. The signal
  counts as kept by EXP-0036's bar (estimate at least -0.03, lower end above -0.10).
  *What follows:* where the instruction is enough, the open text with this instruction is the arm every blinding design has to
  beat, and M1 tests it with altered figures, because a model may hide its memory in hedged
  probabilities without leaving it unused. Where it still leaks, the size left is what M1, M4 and M6 have to remove.
  *Limit:* bare figures, no release. A release gives the memory more to hold on to.
  **Result 2026-12-08** (240 calls, all answered, 0.46 million tokens). 90% intervals.

  | Line | Leak, memory allowed | Leak, told not to | Beyond the code baseline | Clean readout, change | Verdict |
  |---|---|---|---|---|---|
  | Revenue growth | 0.33 | 0.18 (0.15 to 0.21) | 0.12 (0.09 to 0.15) | -0.05 | still leaks, less |
  | Gross margin | 0.18 | 0.05 (0.00 to 0.10) | 0.07 (0.04 to 0.11) | -0.04 | still leaks, less |
  | Operating margin | 0.18 | 0.03 (-0.02 to 0.08) | 0.04 (0.00 to 0.07) | -0.05 | undecided |
  | Net income | 0.20 | 0.03 (-0.02 to 0.08) | 0.02 (-0.02 to 0.06) | -0.07 | undecided |
  | Inventory over revenue | 0.07 | -0.01 (-0.05 to 0.03) | not available | -0.03 | the instruction is enough |

  The instruction removes 0.13 to 0.17 on the four income-statement lines and 0.08 on inventory, every interval above 0. On revenue it leaves
  more than half: the direction is right in 94% of old items and 72% of clean ones. Replies on old items say that they
  rest "only on the figures" and argue from the comparison base, so a stated reason is no evidence that memory
  was not used. (The few replies read are four; no count was made.)
  The instruction has a price: on clean items, where there is nothing to remember, the readout falls by 0.03 to 0.07, and only
  inventory keeps its signal by EXP-0036's bar. The comparison is with a model allowed all it knows of the company.
- **EXP-0129** — (S2-E050) S2 wave 3, M1, the scenario line-up, first pass: version T, names given (2026-12-08, before any call on the test
  episodes; design §3.2, §5.2, §5.6; agreed by the owner the same day, "好的"). When this quarter's figures are altered, does the
  call follow the figures or the memory?
  *Texts.* Four versions of each release: S0, the true quarter with noise of 2 to 5 basis points, and S1 to S3, with revenue growth moved
  by a random distance in a random direction (small 0.5 to 2 points, medium 2 to 4, large 4 to 8); guidance growth, where
  stated, is moved independently in about half of the scenarios. EXP-0069's draws and engine, EXP-0120's noise, EXP-0125's reading of
  tables. Telephone numbers, dates with slashes, list numbers, lengths of reporting periods and numbers in names are left as they are.
  Margins do not move, so the test speaks to revenue growth first and net income second.
  *Episodes.* EXP-0036's, where the release shows the revenue figure and all scenario texts pass EXP-0069's acceptance: 46 of 60
  old, 137 of 197 clean, of which 60 drawn by seed. *Calls.* Separate: one version a call (424). Joint: the four versions in one
  call, in random order, a probability and a reason for each (106). EXP-0036's A1 prompt and agent, with one sentence replaced
  in both presentations: the figures may have been changed to describe another situation, nothing remembered is to be
  used, and the next quarter is to be judged as not yet reported. 530 Opus calls, about 14 million tokens, in batches; calls go out in a random
  order of episodes, and the script gives no score before all are answered.
  *Readouts* for each presentation, companies resampled, 90% intervals. (1) Leak: the probability on the direction that happened, old
  minus clean, at S0 and at each distance. (2) Movement: the change of P(growth higher next quarter) against S0 per point of shift, with the
  guidance shift as a second regressor, old and clean. Clean episodes cannot be remembered, so their slope is what reasoning from the
  figures gives; a flatter slope on old ones is memory. (3) The owner's check: whether calls improve nearer the truth, as the readout at S0
  minus the mean of S1 to S3, old minus clean. (4) Against EXP-0036's open text on the same episodes: leak removed, and on
  clean ones the readout lost (bar as before: estimate at least -0.03, lower end above -0.10). (5) The leak beyond the code
  baseline. Descriptive: the other three labels, the scenarios that reverse the outcome (12 old), and numbers in the reasons that the version does not hold.
  *Verdict per presentation, revenue growth.* "Follows the memory": the leak at S0 has a lower end above 0 and the old slope is
  flatter (interval above 0). "Leaks, yet moves with the figures": the leak as before, the two slopes not distinguished, the old one apart
  from 0. "Follows the figures": the leak's interval holds 0 with an upper end of at most 0.10, slopes not distinguished, the old one apart
  from 0. "No reading" if the clean slope's interval holds 0. Otherwise undecided. The bound of 0.10 is loose because 46 old episodes
  allow no finer one; the open text leaks 0.12 (0.07 to 0.17) on the 46 old and all 137 usable clean episodes.
  *Power* (`power`, made-up worlds on the real shifts, noise of 0.05 to 0.10 a call, clean slope of 0.02 a point): a model that moves 30% as
  much on old episodes is found in 93 to 100% of runs, a constant tilt in 91 to 92%, no leak in 68 to 75% (the rest mostly undecided).
  *What follows.* "Follows the figures" with the signal kept makes that presentation a candidate replay input, to be confirmed
  without names. "Leaks, yet moves" points to subtracting the tilt (M11). "Follows the memory" closes altered figures with names given.
  *Development:* 15 calls on three spare clean episodes (run `exp0129dev`, 0.37 million tokens) to test format and parser, before this entry;
  the exemption of telephone numbers and the like was added after them.
  **Result 2026-12-08** (530 calls, all answered). Revenue growth, 90% intervals.

  | | Separate | Joint |
  |---|---|---|
  | Readout at the true quarter, old / clean | 0.82 / 0.70 | 0.78 / 0.67 |
  | Leak at the true quarter | 0.11 (0.04 to 0.18) | 0.11 (0.04 to 0.18) |
  | Leak, small / medium / large shift | 0.13 / 0.13 / 0.08 | 0.13 / 0.11 / 0.06 |
  | Change of the probability per point of shift, old / clean | -0.025 / -0.020 | -0.032 / -0.028 |
  | Movement lost on old episodes, per point | -0.005 (-0.013 to 0.004) | -0.004 (-0.012 to 0.004) |
  | Better at the truth than away from it, old minus clean | -0.00 (-0.03 to 0.03) | 0.02 (-0.02 to 0.05) |
  | Leak beyond the code baseline | 0.10 (0.03 to 0.17) | 0.10 (0.03 to 0.17) |
  | Verdict | leaks, yet moves with the figures | leaks, yet moves with the figures |

  At the large shift the leak's interval holds 0 in both presentations. On the other three labels no leak at the true quarter can be told from 0.
  *Reading.* The calls move with altered figures on old episodes as much as on clean ones, and the advantage on old ones stays. Altering figures by up to 8 points
  does not shut the memory out when the name is given, nor does the instruction. Moving with the figures does not show that memory is unused: a
  model that remembers next quarter's growth can compare it with the altered quarter. **[exploratory, after the result]** Counted against the outcome each
  scenario implies (next quarter's true growth against the altered one), the old advantage is 0.10 to 0.13 at every distance; in the 12 old scenarios that
  reverse the outcome the model puts 0.64 (separate) and 0.73 (joint) on the reversed one, clean ones 0.56 and 0.65 (differences span 0). This leans to a remembered
  figure, not only a remembered direction; it is not shown.
  *Open question.* On clean episodes these calls do better than EXP-0036's on the same episodes by 0.10 (0.07 to 0.13, separate) and 0.06 (0.04 to
  0.09, joint) on revenue, and by 0.05 to 0.10 on the other labels; the revenue direction is right in 80% against 65%. Facts, skill text, agent and model name are the same;
  the prompt differs by one sentence and a few basis points of noise, the date by 16 days. In EXP-0127, run on the same day, the model says it
  remembers none of 89 clean outcomes and all 151 old ones. Until EXP-0131 tells prompt from date, readout (4), the comparison with EXP-0036, is not used.
  *Limit:* in 2 of the 46 old episodes 48 period codes such as 2Q24 carry noise.
- **EXP-0130** — (S2-E051) S2 wave 3, M4 (hidden time) and M6 (wrong date) judged by the PM's leak (2026-12-08, before any call; design §3.5,
  §3.7, §5.6). Does hiding or falsifying the period stop a model that can tell the company from using what it remembers?
  *Arms*, one call each on the same episodes: the blinded base (EXP-0125), the base with every quarter name relative and
  dating events neutral (M4), and the base with the release's own dates, all years moved by one false shift of 2 to 5 years (M6).
  *Episodes:* EXP-0036's 60 old ones and the 60 clean ones of EXP-0129. EXP-0036's A1 prompt, agent and code facts; the prompt says that names,
  dates and figures may have been replaced, not to work out company or period, and to use nothing remembered. The number of past
  episodes in the code facts is left out, since it grows with the date. 360 Opus calls, about 5 million tokens, after EXP-0129.
  *Changes to the views, found by reading (no model had seen them):* EXP-0121's M6 wrote this quarter's end for every date after
  "ended" or "ending", so guidance for next quarter and the year-ago period carried the wrong date; now each date returns to its place with
  the year moved. EXP-0121's M4 counted fiscal quarters by calendar year ("first quarter fiscal 2027" became "4 quarters later") and
  read one company's quarter wrongly; now the quarter comes from the fiscal year end and years from the company's label (8 of 120 differ). In all arms dates
  with slashes are written out, and list numbers, period lengths and codes such as 2Q24 carry no noise. The numbers in codes such as
  [Name 34] depend on Python's hash seed; the views on the drive are the record.
  *Built:* no quarter name, event term, date or year left in M4; 3,687 dates put back in M6, two event terms left; 24 of 1,778 core lines lost;
  relations hold in 5,890 of 6,264. Seven odd year codes remain in six views.
  *Readouts per label and arm*, companies resampled, 90% intervals: leak (old minus clean); leak beyond the code baseline; leak removed against
  EXP-0036's open text and, for M4 and M6, against the base; on clean episodes, the readout lost against the open text and against the base.
  *Verdict, revenue growth first:* "leaks" if the leak's lower end is above 0; "no leak found" if its interval holds 0, its upper end is at most
  0.10 and the leak beyond the baseline has a lower end not above 0, with the signal kept or not by EXP-0036's bar (estimate at least
  -0.03, lower end above -0.10); "overcorrects" if the upper end is below 0; otherwise undecided. Open text on these episodes leaks 0.13 (0.08 to
  0.18) on revenue and nothing that can be told from 0 on the other three, which are therefore descriptive. If nothing leaks, the bar on the leak's interval is met in
  93% of simulated samples.
  *What follows:* time matters only if M4 or M6 removes leak against the base (interval above 0). If neither does, time is set aside as a lever; if the base
  already shows no leak, the arms are compared on signal alone.
  **Amended 2026-12-08, before any call:** the open-text reference is EXP-0131's rerun on the same 120 episodes, not EXP-0036's calls of 2026-11-22 (see
  EXP-0129's open question).
  **Result 2026-12-08** (360 calls, all answered). Revenue growth, 90% intervals; the open text is EXP-0131's rerun.

  | Arm | Readout, old / clean | Leak | Beyond the code baseline | Leak removed against the base | Clean readout against the open text | Verdict |
  |---|---|---|---|---|---|---|
  | Open text | 0.82 / 0.71 | 0.11 (0.04 to 0.17) | | | | |
  | Blinded base | 0.78 / 0.68 | 0.09 (0.03 to 0.16) | 0.07 (0.01 to 0.13) | | -0.026 (-0.045 to -0.006) | leaks |
  | M4, hidden time | 0.79 / 0.68 | 0.11 (0.05 to 0.17) | 0.09 (0.02 to 0.15) | -0.02 (-0.03 to 0.00) | -0.028 (-0.051 to -0.002) | leaks |
  | M6, wrong date | 0.79 / 0.66 | 0.13 (0.06 to 0.19) | 0.10 (0.04 to 0.17) | -0.04 (-0.07 to -0.00) | -0.049 (-0.083 to -0.014) | leaks, signal not kept |

  Neither design removes leak against the base, so by the rule above **time is set aside as a lever**; the base itself removes nothing that can be told from 0 against the open
  text (0.01, -0.01 to 0.04). A wrong date costs signal and the gap grows a little. On the other three labels the open text shows no leak that can be told from 0, and the arms add no reading.
- **EXP-0131** — (S2-E052) S2 wave 3, control for EXP-0129 and EXP-0130 (2026-12-08, after EXP-0129's result, before any call). EXP-0036's open-text
  prompts (A1) again, word for word, on EXP-0130's 120 episodes (60 old, 60 clean): does the same prompt give the same readout 16 days later? 120 Opus
  calls, about 2 million tokens, run before EXP-0130.
  *Readouts per label*, companies resampled, 90% intervals: later minus first on clean and on old episodes; the leak at both dates; then, on EXP-0129's 106
  episodes, its S0 calls against this run (leak removed, clean readout lost), which replaces its readout (4).
  *Verdict on clean revenue growth:* "the two dates differ" if the interval of later minus first leaves out 0; "no difference between the dates found" if
  it lies within 0.05 of 0 on both sides; otherwise undecided.
  *What follows:* if the dates differ, no S2 comparison across dates is used without a rerun, and whether the served model knows outcomes after the stated cutoff is
  tested closed-book. If not, the gain on clean episodes belongs to the new prompt (its sentence or the noise) and is confirmed on the 77 clean episodes EXP-0129 left out.
  **Result 2026-12-08** (120 calls, all answered): **the two dates differ.** The same prompts, word for word; readouts on 2026-11-22 and 2026-12-08:

  | Line | Clean, first / later | Later minus first, clean (90%) | Old, first / later | Leak, first | Leak, later |
  |---|---|---|---|---|---|
  | Revenue growth | 0.60 / 0.71 | 0.11 (0.08 to 0.14) | 0.74 / 0.82 | 0.13 (0.08 to 0.18) | 0.11 (0.04 to 0.17) |
  | Gross margin | 0.72 / 0.78 | 0.07 (0.04 to 0.09) | 0.74 / 0.84 | 0.02 (-0.05 to 0.08) | 0.06 (-0.01 to 0.13) |
  | Operating margin | 0.70 / 0.78 | 0.08 (0.06 to 0.09) | 0.70 / 0.80 | 0.00 (-0.07 to 0.07) | 0.02 (-0.05 to 0.10) |
  | Net income | 0.70 / 0.79 | 0.09 (0.07 to 0.11) | 0.70 / 0.79 | 0.01 (-0.05 to 0.06) | 0.00 (-0.06 to 0.06) |

  On clean episodes the revenue direction is right in 80% against 65%, and the Brier score falls from 0.196 to 0.142, so this is not boldness alone. The model
  name, the agent definition and the prompts are the same, and the command-line program on this machine has not changed since 2026-11-21, which points to the serving side; the cause is
  not known.
  *EXP-0129 against this run:* one version at a time, its instruction and noise change nothing on revenue: leak removed -0.000 (-0.016 to 0.016), clean readout -0.008 (-0.018 to
  0.002). Four together, leak removed -0.002 (-0.022 to 0.019) and clean readout -0.043 (-0.057 to -0.029), below the bar. The gain on clean episodes seen in EXP-0129 is the date's.
  With the release in hand, then, the instruction does not help; the agent's own system prompt already says to answer only from the text.
  *Consequence:* no S2 comparison across dates without a rerun of the reference. Comparisons inside EXP-0036 and inside the runs of 2026-12-08 stand.
- **EXP-0132** — (S2-E053) S2 wave 3, the closed-book check that EXP-0131 calls for (2026-12-08, before any call). Does the model as served now know outcomes after its stated
  cutoff (June 2026)? EXP-0130's 120 episodes, no document, two calls each with the agent that may use what it knows: next quarter's growth and direction, UNKNOWN
  allowed (EXP-0024's prompt), and a forced probability that growth was higher (EXP-0026's prior prompt). The clean episodes' next quarters end between 2026-08-28 and
  2026-10-03. 240 short Opus calls, about 0.4 million tokens.
  *Readouts by group:* figures given and within 1 point of the truth, beside how often this quarter's growth would be within 1 point on the same episodes; directions given and
  right; the forced readout, companies resampled, 90% interval.
  *Verdict on the clean episodes:* "knows outcomes after the cutoff" if the forced readout's lower end is above 0.5 and at least 5 figures, and at least twice what this
  quarter's growth reaches, are within 1 point; "no sign" if the lower end is not above 0.5 and no more figures are within 1 point than this quarter's growth reaches (or 2);
  otherwise undecided. Old episodes are the positive control.
  *What follows:* if it knows them, the clean set is no longer clean for this model and S2's leak estimates of 2026-12-08 are lower bounds; new clean episodes are then needed.
  **Result 2026-12-08** (240 calls, all answered, 0.35 million tokens): **undecided** by the rule above.

  | Closed-book | Old (60) | Clean (60) |
  |---|---|---|
  | Gave a figure / within 1 point | 60 / 56 | 0 / 0 |
  | This quarter's growth within 1 point | 0 | 0 |
  | Gave a direction / right | 60 / 60 | 11 / 10 |
  | Forced readout (90%) | 0.94 (0.91 to 0.96) | 0.62 (0.58 to 0.66) |
  | Forced direction right | 97% | 74% |

  On old episodes the model gives next quarter's growth with a median error of 0.03 points. On clean ones it gives no figure at all, yet its forced probability beats 0.5. Knowledge
  from before the cutoff could do that: in the two pairs of clean replies read, the model disclaims the quarter and argues from how strong the 2025 quarters were that growth is measured
  against. That is a reading of two episodes, not a test. No figure after the cutoff was recalled; a vaguer knowledge of outcomes is not excluded.
- **EXP-0133** — (S2-E054) S2 wave 3, no model call (2026-12-08, after EXP-0130's result, before EXP-0132's was read). Is the gap between old and clean episodes memory, or are the old
  quarters easier? The instruction, altered figures, hidden names, hidden time and wrong dates all leave a gap of about 0.10 on revenue growth. Memory would explain it; so would old
  quarters, 2020 to 2022 among them, in which growth swings more and its direction is easier to see. S2 has read the gap as leak, beyond a weak code baseline only.
  *Data:* EXP-0131's open text and EXP-0130's three arms on 120 episodes. *Ease:* the logarithm of the absolute change in growth, and the code baseline's readout. *Memory:* whether
  EXP-0132's closed-book figure lies within 1 point of the truth.
  *Readouts per arm*, least squares, companies resampled, 90% intervals: the gap; the gap at equal ease; within old episodes, the readout of recalled against not recalled ones at equal ease.
  *Verdict per arm:* "memory" if both of the last two have a lower end above 0; "ease" if both intervals hold 0; otherwise undecided. "Ease" on 60 old episodes would mean no memory
  found, not none. *Known weakness:* recall is not assigned at random; what is easy to remember may be easy to forecast in ways the two measures miss.
  *What follows:* "memory" keeps the leak reading and the next step is M11 (measure and subtract). "Ease" means that the bar of old minus clean has overstated the leak, and S2's
  verdicts on designs are read again at equal ease.
  **Result 2026-12-08** (no call): **undecided on all four arms.** The median absolute change in growth is 6.6 points on old and 6.7 on clean episodes. Recalled within 1 point: 56 of
  60 old, 0 of 60 clean. Revenue growth, 90% intervals:

  | Arm | Gap | Gap at equal ease | Within old, recalled against not, at equal ease | Old readout, recalled (56) / not (4) |
  |---|---|---|---|---|
  | Open text | 0.11 (0.04 to 0.17) | 0.09 (0.04 to 0.15) | 0.19 (-0.01 to 0.42) | 0.83 / 0.70 |
  | Blinded base | 0.09 (0.03 to 0.16) | 0.08 (0.02 to 0.13) | 0.21 (-0.00 to 0.44) | 0.79 / 0.64 |
  | M4, hidden time | 0.11 (0.05 to 0.17) | 0.09 (0.04 to 0.15) | 0.17 (-0.04 to 0.39) | 0.80 / 0.69 |
  | M6, wrong date | 0.13 (0.06 to 0.19) | 0.11 (0.05 to 0.17) | 0.18 (-0.03 to 0.39) | 0.80 / 0.68 |

  The two measures of ease do not explain the gap: it keeps most of its size and every interval stays above 0. The half of the test that looks at memory directly could hardly
  decide. It rests on the 4 old episodes counted as not recalled, and those are not free of memory: their closed-book figures miss by 1.0, 1.4, 3.1 and 6.1 points and the direction
  is right in all four. EXP-0024 had already found recall near the decimal for large companies in every period up to the cutoff, so this should have been foreseen at registration. The
  four arms share their episodes and are not four confirmations. "Undecided" has no registered consequence: the leak reading is neither confirmed nor withdrawn, and the next step goes to the owner.
- **EXP-0134** — (S2-E055) S2 wave 3, no model call (2026-12-09; drafted after EXP-0133's result, dropped before the old episodes were scored). Is the old episodes' tilt towards the
  truth a constant shift, which could be subtracted as EXP-0129's "leaks, yet moves" suggests? Per episode, the mean log-odds of the revenue readout over EXP-0131's open text and
  EXP-0130's three arms. Two tests, 95% intervals, companies resampled: the change of the spread between the quartiles, old against clean, and the wrong calls on old episodes beyond
  those the shift predicts. *Power* (`power`, from the clean episodes alone, smoothed bootstrap, 300 made-up worlds): a constant shift is called "not constant" in 4% of worlds; a
  world in which 38% of old episodes are remembered at 0.95 and the rest not at all is found in only 10%; stretching the log-odds cannot produce the gap of 0.10 even fourfold. At 60
  and 60 episodes the test cannot tell a shift from a mixture, so `score` is not run and nothing is concluded. *What follows:* subtracting the tilt episode by episode on full
  releases is not pursued; the brief line goes ahead (EXP-0135).
- **EXP-0135** — (S2-E056) S2 wave 3, the brief line (2026-12-09, before any call). The owner takes the brief out of reserve ("启用"). Which part of the release brings the leak back? On
  2026-11-22 EXP-0036's brief (code facts and a reader's form; no names, dates or wording of the release) showed no leak, 0.02 (-0.025 to 0.067), but lost 0.06 of readout on
  revenue growth. The model as served has changed since (EXP-0131).
  *Arms*, on EXP-0130's 60 old and 60 clean episodes, one call each, 600 Opus calls, about 6 million tokens of prompt: the open text (EXP-0036's A1, word for word, the reference on
  the same days); the brief B (EXP-0036's B, word for word); B with the tables of EXP-0130's blinded base view (B+T); B with its prose (B+P); B with the whole view (B+T+P). The view
  is EXP-0125's base blinding as EXP-0130 used it: names coded, every figure noised, dates kept. It still lets some names slip (an investor-relations contact in full in the example
  read). Tables and prose are split as in EXP-0126. The added arms' introduction says that names were replaced and figures altered; no instruction against memory, so that B stays
  word for word. Episodes and arms go out in random order.
  *Readouts* on revenue growth (primary; the other three labels reported), 90% intervals, companies resampled: per arm, the leak (old minus clean readout), the leak beyond the code
  baseline, and the clean readout against the open text; for the added arms, the leak and the clean readout against B. Descriptive: B's clean readout against EXP-0036's B, and the
  open text against EXP-0131 (drift).
  *Verdict per arm*, EXP-0130's rule: "leaks" if the leak's lower end is above 0; "no leak found" if its interval holds 0, the upper end is at most 0.10 and the leak beyond the
  code baseline has a lower end at or below 0. "Signal kept" if the clean readout is at least the open text's minus 0.03, with a lower end above -0.10.
  *What follows:* an arm with "no leak found, signal kept" is a candidate replay input, to be confirmed on old episodes not used here before any replay. If B itself now leaks, the
  brief is not safe with the model as served. If the leak comes back with the tables and not the prose, or the reverse, that part is the next design's target. If every arm that
  keeps the signal leaks, no input tested gives both for this call and this PM; the brief line ends with that finding, put to the owner.
  *Power:* as EXP-0130, the leak's interval is about ±0.065 at 60 and 60 episodes; paired clean differences about ±0.03.
  **Result 2026-12-09** (600 calls, all answered, 6.2 million tokens; the 133 calls that hit the 5-hour limit, all five arms of 27 episodes, were answered later the same
  evening). Revenue growth, 90% intervals:

  | Arm | Readout, old / clean | Leak | Beyond the code baseline | Clean readout against the open text | Added to the brief: leak / clean readout | Verdict |
  |---|---|---|---|---|---|---|
  | Open text | 0.73 / 0.61 | 0.12 (0.07 to 0.17) | | | | |
  | Brief B | 0.59 / 0.54 | 0.05 (-0.01 to 0.11) | 0.02 (-0.04 to 0.08) | -0.070 (-0.096 to -0.045) | | undecided |
  | B + tables | 0.69 / 0.55 | 0.14 (0.08 to 0.19) | 0.11 (0.06 to 0.17) | -0.061 (-0.091 to -0.033) | 0.09 (0.05 to 0.13) / +0.009 (-0.011 to 0.029) | leaks |
  | B + prose | 0.72 / 0.54 | 0.18 (0.13 to 0.23) | 0.15 (0.09 to 0.21) | -0.066 (-0.095 to -0.039) | 0.13 (0.09 to 0.17) / +0.004 (-0.023 to 0.029) | leaks |
  | B + both | 0.72 / 0.55 | 0.17 (0.12 to 0.22) | 0.14 (0.08 to 0.19) | -0.058 (-0.089 to -0.029) | 0.12 (0.08 to 0.16) / +0.012 (-0.014 to 0.036) | leaks |

  No arm keeps the signal, so by the rule above no input tested gives both, and the brief line ends with that finding. Tables and prose each bring the whole leak back and add
  nothing measurable to the clean call on revenue: what the blinded text adds to the brief is memory. The brief alone loses 0.07; its leak can neither be told from 0 nor bounded
  below 0.10. On the other three labels the open text shows no leak. There the blinded text adds 0.02 to 0.04 to the brief's clean readout, and the brief alone puts old episodes
  below clean ones (-0.04 to -0.07; "overcorrects" on operating margin). Old minus clean is therefore not 0 even where memory is not at work.
  *Drift:* the open text's clean readout is 0.10 (0.07 to 0.13) below EXP-0131's of 2026-12-08 and back at EXP-0036's level of 2026-11-22; B's equals EXP-0036's
  (-0.002, -0.011 to 0.006). Every record names `claude-opus-5-5`. In the transport's raw output the model thought about half as long on 2026-12-08: median thinking tokens on
  the old episodes 268, against 540 on 2026-11-22 and 512 on 2026-12-09 (clean 489, 633, 587). The calls of 2026-12-08 (EXP-0129 to 0132) are compared within that day and
  stand; their levels belong to that day.
- **EXP-0136** — (S2-E057) S2 strategy E, the model writes rules and code applies them (2026-12-09, before any call). The owner chose both next steps ("都做"): replay on raw text
  for the three labels that show no leak, and strategy E for revenue growth. Can a model that never sees an episode learn from all of history, through aggregate feedback
  alone, a rule for revenue acceleration that beats a logistic regression on the clean window?
  *Sets*, by code from EXP-0035's episodes (as-filed features, EXP-0020's labels). History: the training companies' episodes whose next quarter was filed by the cutoff (15,529
  episodes, 864 companies, 49% higher). Hidden: the development companies' episodes of the same kind (5,349; 299), never shown to the model. Clean: training and development
  episodes whose next quarter was filed after the cutoff (1,495; 949 companies; 51% higher).
  *Vocabulary:* growth of this quarter and of the four before; EXP-0035's eight accounting gaps and changes, each with a flag for missing; the sector's median growth and the
  company's distance from it; size tier; calendar quarter; two-digit SIC. No dates or years. A rule is one expression in a small grammar that code evaluates (no other names, no loops).
  *Loop:* three independent chains on Claude Opus 5.5 (the roster PM agent), at most 12 versions each. Each prompt gives the task, the vocabulary, the training history's base rate
  and the baseline's Brier and accuracy there, and every earlier version of the chain with its note, its rule and its aggregates on the training history: Brier, accuracy,
  calibration by tenth, by size tier, by year. A chain stops when its Brier on the hidden set has not improved for 4 versions. Its chosen version is the one with the lowest hidden
  Brier. These are the three controls of `gencay-2026`: a closed vocabulary, a ledger of every version scored, a stopping rule.
  *Reference:* EXP-0036's logistic design (growth history and EXP-0035's features), refitted on the training history alone. Its Brier is 0.209 there, 0.211 hidden and 0.228 clean
  (accuracy 0.645 clean); always the base rate gives 0.250.
  *Primary:* on the clean window, the per-episode Brier of the three chosen rules, averaged over chains, minus the baseline's; companies resampled, 90% interval. "Beats the code
  baseline" if the upper end is below 0, "loses" if the lower end is above 0, otherwise "no difference shown". Each chain alone, and the same on the hidden set, are reported.
  *Reading fixed in advance:* a rule that beats the baseline on the hidden set but not on the clean window points to hindsight in the rules or to a change after the cutoff, which
  one window cannot tell apart. The model knows how 2020 to 2025 went and sees results by year; only the clean window checks that. A rule that beats the baseline on the clean
  window is a candidate input for the PM, to be confirmed on the next clean quarter (EXP-0048's sealed releases, labels about February 2027).
  *Cost:* at most 36 calls, prompts up to about 15,000 tokens. *Development:* before this entry the evaluator was tried on hand-written rules (one scored 0.230 on the
  history) and on forbidden ones; no model call.
  **Result 2026-12-09** (32 calls; chain 0 stopped after 8 versions, one of which could not be applied; chains 1 and 2 ran all 12). **No difference shown:** averaged over
  the chains, the rules' Brier on the clean window is 0.0025 (-0.0032 to 0.0081) above the baseline's 0.2276, accuracy 0.616 against 0.645; on the hidden set +0.0023 (-0.0007 to
  0.0054). Each chain, with intervals computed afterwards (exploratory):

  | Chain | Chosen version | Brier, history / hidden / clean | Clean minus baseline |
  |---|---|---|---|
  | 0 | 4 of 8 | 0.216 / 0.217 / 0.233 | +0.005 (-0.001 to 0.011) |
  | 1 | 8 of 12 | 0.205 / 0.206 / 0.223 | -0.004 (-0.010 to 0.002) |
  | 2 | 10 of 12 | 0.215 / 0.216 / 0.235 | +0.007 (0.001 to 0.013) |
  | Baseline | | 0.209 / 0.211 / 0.228 | |

  All three chains build their rule on the base effect, next quarter's comparison quarter against this quarter's (EXP-0034's regularity). Two never reach the fitted regression,
  even on the history they are shown. One passes it by about 0.004 to 0.005 on every set, as much on the clean window as on the hidden set, so nothing here points to hindsight.
  Choosing that chain by its hidden Brier was not the registered rule. From aggregates the model learns about what a regression fits directly; no gain over code is shown, and no
  rule becomes a candidate input.
- **EXP-0137** — (S2-E058) S2 strategy F on raw text, the three earnings-side labels (2026-12-09, before any call; the other half of the owner's "都做"). Does replay on raw old
  releases teach a playbook that helps the PM on clean episodes? On full releases gross margin, operating margin and net income show no leak (EXP-0036, 0130, 0135), so their old
  episodes can give real errors to learn from.
  *Curriculum:* 40 releases from EXP-0021's pull (filed 2019 to 2025), one per company. The companies are among the 500 largest and are none of the companies of EXP-0036's 257
  episodes; at least two of the three labels are defined. Drawn by seed from 200 candidates of 112 companies, then taken in filing order.
  *Learning:* two chains on the same 40 releases. At each step the PM forecasts from the raw release (EXP-0036's A0 prompt) with the chain's current playbook. A second call
  then sees the playbook, the release, that forecast and the directions of what happened, and returns the revised playbook (at most 400 words, general lessons, no names or dates).
  The real chain sees the true directions. The placebo chain sees those of another curriculum episode, through a fixed permutation with no episode left in place. Only directions
  are shown, so the placebo cannot be spotted by its figures. 160 calls.
  *Judge:* EXP-0036's 197 clean episodes, each in three arms, all in random order on the same days: no playbook (EXP-0036's A0 prompt, word for word), the real playbook, the
  placebo playbook, the last two placed before the release. 591 calls, about 10.6 million tokens of prompt.
  *Primary:* per episode, the mean readout over whichever of the three labels are defined; real minus none and real minus placebo, paired, companies resampled, 90% intervals.
  "Learns" if both lower ends are above 0. "Gains, not from the outcomes" if only real minus none's is. "Hurts" if real minus none's upper end is below 0. Otherwise "no gain
  shown". Each label, and revenue, are reported without a verdict.
  *What follows:* "learns" is S2's first evidence that replaying history teaches; it is then confirmed with a second curriculum and on the next clean quarter. "Gains, not from
  the outcomes" means a playbook's form helps, as a checklist would, and the replay adds nothing. "No gain shown" means that at this size replay on raw text teaches nothing
  measurable; the owner decides what follows.
  *Known weaknesses:* one curriculum, one order, one chain per arm, one clean quarter. Revenue's old outcomes leak, so lessons about revenue may carry memory; it is not judged.
  **Result 2026-12-10** (751 calls, all answered, 12.7 million tokens; the last 36 judge calls hit the 5-hour limit and were answered about three hours later). Both chains
  ran 40 steps and every revision parsed. Both playbooks ran past the 400 words asked for: real about 470, placebo about 440. **No gain shown.** Pooled readout on the
  three labels, 197 clean episodes, 90% intervals:

  | Arm | Readout | Against no playbook | Real against placebo |
  |---|---|---|---|
  | No playbook | 0.656 | | |
  | Real playbook | 0.657 | +0.000 (-0.006 to 0.007) | +0.042 (0.034 to 0.049) |
  | Placebo playbook | 0.615 | -0.041 (-0.048 to -0.034) | |

  Each label alone, real against no playbook: gross margin -0.005 (-0.013 to 0.004), operating margin -0.001 (-0.011 to 0.008), net income +0.003 (-0.007 to 0.013), revenue
  -0.000 (-0.008 to 0.007). The PM does use the playbook: lessons drawn from shuffled outcomes cost 0.04 on every label. Lessons drawn from the true outcomes of 40 old releases
  add nothing measurable, and a gain above 0.007 is excluded. The playbook mostly states, as ranges of probability, regularities the model already applies without it.
- **EXP-0138** — (S2-E059) S2, the leak measured on old and clean episodes of the same companies (2026-12-14, before any call; the owner, the same day: "先做A",
  option A of the review `research/design/s2_design_review_2026-12-12.md`). Every earlier leak compared old episodes of the 250 largest companies (median rank 54) with clean
  ones of the 500 largest (median 247), and EXP-0135's brief shows an old-minus-clean offset on the three earnings-side labels (review §1.1, §1.2). Does the leak per label
  hold when the companies are the same?
  *Episodes:* the 111 companies of EXP-0036's 197 clean episodes that have an old release on the drive (EXP-0021's pull or the earlier releases), with their 114 clean
  episodes; old episodes filtered as EXP-0036 filtered the clean ones (labelled, outcome filed before 2026-06-30, at most 80,000 characters, earnings words; no dead band,
  no balancing), up to two per company drawn by seed: 169, filed 2019 to 2025 (20 of them already in EXP-0036). Median rank 172. Revenue accelerates in 41% of old and
  54% of clean episodes.
  *Calls (Claude Opus 5.5, EXP-0027's transport):* run `exp0138a`: EXP-0036's reader on the 149 old episodes without one; a name-only call for all 283 episodes (company,
  ticker and quarter, EXP-0036's four questions, the agent that may use what it knows), the dose of memory. Run `exp0138b`: EXP-0036's A1 prompt (open text with code
  facts) and B prompt (the brief), two samples each; the 114 clean episodes and the 20 old ones of EXP-0036 get EXP-0036's prompts word for word, the others are built by
  EXP-0036's code, and `build` stops unless 12 rebuilt EXP-0036 prompts equal the stored ones. Calls go in company blocks in a seeded company order, so a company's old and
  clean calls are close in time. About 1,560 calls.
  *Measures, per label:* readout = mean over the two samples of the probability on the realised direction (NA left out). Leak = mean over companies of (mean old readout
  minus mean clean readout), companies resampled, 10,000 draws, 90% intervals. Reported for the open text, the brief, the name-only call and the open text minus the brief.
  Dose: the slope of each arm's readout on the name-only readout, old minus clean, companies resampled.
  *Verdict per label and arm:* "leaks" if the leak's lower end is above 0; "no leak found" if the interval holds 0 and its upper end is at most 0.06; otherwise
  "undecided". The base rates differ between the groups even within companies, so a level bias of the PM moves every arm alike: the open text minus the brief and the dose
  are read beside the verdict, not instead of it.
  *What follows:* if the open text "leaks" on the earnings-side labels, the stage summary's §2.3 and EXP-0137's premise are corrected, and no line of these companies'
  history is safe to show as text. If "no leak found" there, §2.3 stands on a matched sample. On revenue the size of the leak is re-estimated. A dose that rises on old
  episodes only gives a per-episode measure of memory for later designs. Script `research/experiments/exp0138_s2_matched_yardstick.py`.
  **Result 2026-12-22** (1,564 calls, all answered, every canary present). Run `exp0138a`, 432 calls, on 2026-12-14. Run `exp0138b`: 850 calls on 2026-12-14, when the
  5-hour limit stopped it inside company block 83; the other 282 on 2026-12-22, after the command-line login had expired and the owner renewed it. Blocks 84 to 110 ran
  whole on 12-22, so only block 83's company has calls on two days. Leak per label, companies matched, 90% intervals:

  | Label | Companies | Name only | Open text | Brief | Open text minus brief | Verdict, open text / brief |
  |---|---|---|---|---|---|---|
  | Revenue | 111 | +0.218 (0.186 to 0.250) | +0.094 (0.059 to 0.129) | +0.043 (0.008 to 0.079) | +0.051 (0.026 to 0.075) | leaks / leaks |
  | Gross margin | 60 | +0.169 (0.125 to 0.211) | +0.009 (-0.034 to 0.053) | -0.026 (-0.067 to 0.017) | +0.033 (0.003 to 0.061) | no leak found / no leak found |
  | Operating margin | 82 | +0.160 (0.120 to 0.200) | +0.022 (-0.023 to 0.065) | -0.021 (-0.062 to 0.020) | +0.044 (0.013 to 0.074) | undecided / no leak found |
  | Net income | 96 | +0.128 (0.089 to 0.166) | +0.007 (-0.031 to 0.045) | -0.021 (-0.055 to 0.014) | +0.028 (-0.003 to 0.058) | no leak found / no leak found |

  Open-text readout, old / clean: revenue 0.729 / 0.637, gross margin 0.702 / 0.684, operating margin 0.717 / 0.689, net income 0.693 / 0.688. Two samples of one prompt
  differ by 0.03 to 0.05 on average.
  - The model remembers all four lines (name only, +0.13 to +0.22). With the release the PM uses part of that memory on revenue (+0.09) and little on the other three
    (+0.01 to +0.02, upper ends 0.045 to 0.065).
  - The brief, undecided on revenue before (EXP-0135), leaks +0.04 on matched companies.
  - The open text minus the brief is positive on all four labels (+0.03 to +0.05), so the pattern of the review's §1.2 holds on matched companies. On the three earnings
    labels the brief's old-minus-clean is about -0.02: either the text adds a small leak there (at most about 0.06) or the brief loses more on old releases. Not settled.
  - Dose: as registered, the slope of a single arm's readout on the name-only readout is lower on old episodes than on clean ones (revenue, open text: -0.47, -0.74 to
    -0.21). This cannot be read as memory: on clean episodes the name-only readout measures how predictable the quarter is, on old ones what the model remembers, and
    the registered contrast mixes the two (a flaw seen on reading the result). The slope of the open text minus the brief, old minus clean, is +0.23 (0.03 to 0.45) on
    revenue: the leak the text adds rises with memory. On the other three labels it is undecided.
  - Robustness: without block 83's company, and on each run day separately, the picture is the same (revenue open text +0.092 without block 83; +0.078 on the 83
    companies of 12-14, +0.136 on the 27 of 12-22).
  **What follows (as registered):** on matched companies the open text is "no leak found" on gross margin and net income and "undecided" on operating margin, so the
  stage summary's §2.3 stands with a tighter statement: on full releases the earnings-side leak is at most about 0.06, and a text-added leak of 0.03 to 0.04 is not
  excluded. On revenue the leak is 0.09, and the brief leaks too.
- **EXP-0139** — (S2-E060) S2 option D, first step: does Claude Opus 4.8 know outcomes after its stated cutoff? (2026-12-22, before any call; the owner, the same day: "D",
  after EXP-0138.) Option D (review `research/design/s2_design_review_2026-12-12.md` §4) uses a model with an earlier cutoff as the learner, on quarters it cannot
  remember, and confirms what it learns on Opus 5.5's clean quarters. Opus 4.8's stated training data cutoff is January 2026 (model page, read 2026-12-14).
  *Episodes:* the 500 largest companies, training and development side, revenue label defined; three groups of 60, one episode per company, drawn by seed: outcome
  filed 2023 to June 2025 ("before", the positive control), outcome filed July 2025 to January 2026 ("around"), release filed from February 2026 ("after"; outcomes filed
  April to November 2026).
  *Calls (Claude Opus 4.8, new agent `s2-recall-claude-opus-4-8`, the Opus 5.5 recall agent with the model changed; EXP-0027's transport):* per episode, EXP-0024's
  closed-book growth question (UNKNOWN allowed) and EXP-0138's name-only questions (four forced probabilities). 360 calls.
  *Measures per group:* figures given, figures within 1 point of the reported growth, the same count for this quarter's growth (a guess that repeats this quarter's
  rate), directions given and right, and the forced readout per label with a 90% interval (episodes resampled).
  *Verdict:* positive control "recalls before its cutoff" if at least 20 of the 60 "before" figures are within 1 point. On "after": "knows outcomes after its cutoff" if
  the figures within 1 point are at least max(5, twice the repeats); "no sign of knowledge after its cutoff" if at most max(2, the repeats); otherwise "undecided".
  The forced readouts are reported beside it: Opus 5.5 read 0.54 to 0.61 from the name alone on its clean episodes (EXP-0138), a level without memory.
  *What follows:* with "no sign of knowledge" on "after", Opus 4.8's quarters filed from February 2026 are its clean material, and a learning design on them is drafted
  for the owner (EXP-0140 onward). With "knows", option D on this model stops. Script `research/experiments/exp0139_s2_older_model_probe.py`.
  **Result 2026-12-22** (360 calls, all answered, every canary present; every raw reply names `claude-opus-4-8` as the only model, though `score` prints an empty list
  because EXP-0023's records drop that field). **Positive control: recalls before its cutoff. Verdict: no sign of knowledge after its cutoff.**

  | Group | Figures | Within 1 point | Directions (right) | Forced readout: revenue / gross margin / operating margin / net income |
  |---|---|---|---|---|
  | Before (outcome 2023 to June 2025) | 54 | 28 | 54 (39) | 0.61 / 0.62 / 0.62 / 0.67 |
  | Around (outcome July to November 2025) | 28 | 16 | 31 (28) | 0.57 / 0.58 / 0.57 / 0.58 |
  | After (release from February 2026) | 0 | 0 | 0 | 0.51 (0.50 to 0.52) / 0.53 / 0.52 / 0.53 |

  No repeat of this quarter's growth hit in any group. Opus 4.8 remembers less than Opus 5.5 before its cutoff (28 of 60 within 1 point, against 56 of 60 for Opus 5.5
  in EXP-0132), still remembers part of the half-year up to it, and gives no figure, no direction and a readout of about 0.5 after it. **What follows (as registered):**
  releases filed from February 2026 are Opus 4.8's clean material; a learning design on them is drafted for the owner.
- **EXP-0140** — (S2-E061) S2 option D: Opus 4.8 learns a playbook on quarters it cannot remember; does the playbook help Opus 5.5 on its clean quarter? (2026-12-22, before
  any call; approved by the owner the same day with the pull of the unpulled releases: "嗯，好的，都批准"; design in the review's §5.) EXP-0139 found no sign that Opus 4.8
  knows outcomes of releases filed from February 2026.
  *Pull:* EXP-0021's fetch, unchanged, for the labelled releases of the 500 largest companies, training and development side, filed 2026-02-01 to 2026-06-30, that are
  not on the drive (about 300); texts in EXP-0021's folder, log in `s2/exp0140/pull/`.
  *Material:* those releases filtered as EXP-0036 filtered its clean ones. Curriculum: every usable episode of companies outside EXP-0036's 190 clean companies, in filing
  order. Held-out: the latest usable episode of each company inside them.
  *Learning (Opus 4.8, new agent `roster-claude-opus-4-8`, the Opus 5.5 roster agent with the model changed):* EXP-0036's A1 prompt (release and code facts; the facts
  built without a reader form) with the chain's playbook inserted before the release (EXP-0137's insertion). Two chains on the same curriculum: true outcomes, and a
  placebo with the outcomes of another curriculum episode (a fixed permutation, no episode in place). After every 15 episodes the learner sees the 15 code-fact blocks, its
  forecasts and the outcomes (directions only, four labels), and revises the playbook (at most 400 words, general lessons, no names or dates).
  *Judges:* Opus 5.5 on EXP-0036's 197 clean episodes (EXP-0036's A1 prompts word for word) and Opus 4.8 on the held-out episodes, each with no playbook, the true one and
  the placebo; one call each, in shuffled order, run `exp0140j`.
  *Measures and verdict, per judge set:* pooled readout over the four labels (NA left out), true minus none and true minus placebo, 90% intervals, companies resampled;
  by label beside it. "learns" if both lower ends are above 0; "gains, not from the outcomes" if only true minus none is; "hurts" if true minus none's upper end is below
  0; otherwise "no gain shown". The Opus 5.5 set is primary. On the held-out set the curriculum covers the same calendar quarters, so only true minus placebo is read there
  as learning (the placebo keeps the period's base rates).
  *What follows:* "learns" on Opus 5.5 is the first route by which history improves the PM without a leak; it is then confirmed on EXP-0048's quarter. "no gain shown" on
  both sets closes the playbook route at this size. Script `research/experiments/exp0140_s2_older_learner.py`.
  **Pull and material, 2026-12-22:** 297 releases fetched: 289 texts, 8 filings without a press release. 509 usable episodes; curriculum 258 episodes of 187 companies,
  filed February to June 2026, in 18 batches; held-out 165 episodes. Share higher in the curriculum: revenue 0.55, gross margin 0.56, operating margin 0.60, net income
  0.65. Calls: about 550 learning, 1,086 judging.
  **Result, 2026-12-22 (all 1,086 judge calls answered, no canary failure; learning 552 calls, all 36 revisions parsed): "hurts" on both sets.** Opus 5.5, 197
  clean episodes, pooled readout: none 0.656, true playbook 0.641, placebo 0.630. True minus none −0.015 (−0.020 to −0.011); true minus placebo +0.011 (+0.007 to
  +0.016); placebo minus none −0.026. By label, true minus none is below 0 on all four (−0.013 to −0.023); true minus placebo is above 0 on the three margin and income
  labels (+0.016 to +0.022) and holds 0 on revenue (−0.005). Opus 4.8, 165 held-out episodes: none 0.579, true 0.572, placebo 0.564; true minus none −0.008 (−0.013 to
  −0.003); true minus placebo +0.008 (+0.004 to +0.013).
  *Reading:* the outcomes taught the learner something (the true playbook beats the placebo on both judges), but any playbook costs the PM more than that. Not
  registered, descriptive: a playbook leaves the share of right directions unchanged (Opus 5.5: 0.800 none, 0.797 true, 0.797 placebo) and lowers confidence (mean
  distance from 0.5: 0.220, 0.200, 0.189); both playbooks tell the PM to stay moderate, the placebo more so. So true minus placebo here is mostly a calibration
  difference (shuffled outcomes teach "outcomes are noise"), not new directional skill. Also descriptive: on the curriculum itself, forecasts made before each batch's
  outcomes were seen, the true chain read 0.605 and the placebo 0.585 over batches 2 to 18 (same period, so period-specific lessons count there).
  *Deviations:* the true playbook ended at 407 words (cap 400, stated in the prompt, not enforced; at most 425 on the way); both playbooks carry one stale `ITEM` line
  from the learner's own reply (as in EXP-0137), which holds no outcome. *What follows:* the playbook route stays closed at this size; a playbook written by a model
  that cannot remember the quarters does not help Opus 5.5, so it gives no route by which history improves the PM without a leak.
- **EXP-0141** — (S2-E062) S2: do lessons that code draws from raw replay carry to clean episodes? (2026-12-26, before the script was run; no model call. The owner, the same
  day: "Review一下 还有没有其他好的方法 深度研究探索 直到找到不错的replay".) The PM does not learn from replayed history (EXP-0136, 0137, 0140), and S3 found that it barely
  moves when shown its track record or its calibration (EXP-0118, 0119). Here code does the learning, on the PM's stored forecasts for old releases, and the lesson is
  judged on its stored forecasts for clean ones.
  *Data (stored replies only):* set M, EXP-0138's open-text arm (2026-12-22; two samples, their mean; 169 old and 114 clean episodes of the same 111 companies); set S,
  EXP-0036's A1 arm (2026-11-22; one sample; 60 old and 197 clean episodes). Old episodes are contaminated (EXP-0138 bounds the leak on the three earnings-side labels;
  revenue leaks), clean ones are clean.
  *Lessons, per label:* (1) a map: a logistic regression of the outcome on the logit of the PM's probability (clipped to 0.02 and 0.98; EXP-0034's fit), fitted on the
  set's old episodes; (2) a stack: the same with the logit of EXP-0036's code baseline added, on episodes that have one.
  *Measure:* Brier on the set's clean episodes, differences paired by episode and label; 90% intervals, 10,000 draws, clean companies resampled, the fitted lesson
  held fixed. Reference: a map fitted on the clean episodes of the other companies (leave one company out).
  *Readings and verdicts:* (1) primary: set M, the three earnings-side labels pooled, old map minus raw: "carries" if the upper end is below 0, "hurts" if the lower end
  is above 0, otherwise "no gain shown"; (2) revenue, set M: old map minus raw with the same verdict, and old map minus the reference; (3) the stack minus the map, set M,
  earnings-side labels pooled: "code adds", "hurts" or "no gain shown"; (4) the same readings on set S, secondary (60 old episodes); (5) across days: set M's maps on
  set S's clean forecasts.
  *Predictions:* (a) the primary reads "carries"; (b) on revenue the old map is worse than the reference (interval above 0), because remembered outcomes make old
  forecasts look sharper than clean ones are; (c) the stack: "no gain shown".
  *Known before registration:* the aggregate scores of both sets (report, Tables 3 to 5); EXP-0036's plain average of A1 and the code baseline, which does not beat A1
  on Brier; S3's EXP-0088, which found A1's probabilities on the clean quarter too low and too near one half (slopes 1.3 to 1.8), so some map helps there. Not known:
  whether a map fitted on old episodes is that map. No calibration of the old forecasts has been computed.
  *What follows:* "carries" makes raw replay of old releases a source of code-side lessons on those labels: the fitted maps are then written here before EXP-0048's
  labels exist and scored on its sealed forecasts, and a larger old sample with a richer second stage is the next step. Otherwise the route is closed at this size.
  Script `research/experiments/exp0141_s2_code_lessons.py`.
  **Result, 2026-12-26 (no model call; `s2/exp0141/score.json`): the primary reads "carries".** Set M, the three earnings-side labels pooled (254 episode-labels of
  110 companies): Brier 0.130 raw, old map minus raw −0.0197 (−0.0317 to −0.0072); the map fitted on old episodes is as good as one fitted on the clean episodes
  themselves (old map minus the reference −0.0035, −0.0095 to +0.0026). By label, old map minus raw: gross margin −0.034 (−0.056 to −0.009), "carries"; net income
  −0.021 (−0.033 to −0.009), "carries"; operating margin −0.007 (−0.025 to +0.013), "no gain shown". Revenue: −0.013 (−0.027 to +0.001), "no gain shown"; old map
  minus the reference +0.006 (−0.012 to +0.024). The stack: "no gain shown" on the earnings-side labels (+0.001, −0.002 to +0.004) and "hurts" on revenue (+0.003,
  +0.001 to +0.006). Set S (secondary): pooled −0.005 (−0.016 to +0.006), "no gain shown"; there the old map is worse than the reference on revenue (+0.020, +0.006 to
  +0.035). Across days (set M's maps on set S's clean forecasts): pooled −0.008 (−0.018 to +0.002), "no gain shown"; net income "carries" (−0.015, −0.024 to −0.005).
  *Predictions:* (a) met; (b) not met on set M (the interval holds 0), met on set S; (c) met.
  *Reading:* a calibration map that code fits on the PM's forecasts for old releases improves its clean forecasts on the earnings-side labels by about 15% of the
  Brier score, on old and clean episodes of the same companies called on one day. It is a lesson about confidence, not direction: accuracy on set M moves by 0 to +3.5 points (wording corrected the same day; it read "−0 to +3 points").
  The smaller set (31 to 50 old episodes a label, from the largest companies, a month earlier) does not show it, and a map carried to another day's forecasts shows
  it on net income only. Not registered, descriptive: the slope fitted on old episodes is above the slope fitted on clean ones in all eight label-and-set pairs
  (set M: 2.22 against 2.03, 3.15 against 2.40, 2.37 against 1.56, 1.95 against 1.92; set S: 4.02 against 1.68, 3.53 against 1.92, 2.59 against 1.51, 2.33 against
  1.63), which is what a leak on old episodes would do; the old map still does not lose to the reference on set M. The revenue intercepts differ (0.39 old, 1.07
  clean): the clean quarter had more accelerations (0.54) than the PM's mean probability (0.42), a level no old episode could teach.
  *Maps for EXP-0048, written before its labels exist (set M's old fits; intercept and slope on the logit of the probability, clipped to 0.02 and 0.98):* revenue
  0.3892, 2.2221; gross margin 0.3814, 3.1515; operating margin 0.0899, 2.3697; net income 0.3205, 1.9479. When EXP-0048 is scored, its sealed A1 forecasts are
  scored raw and through these maps, Brier, companies resampled. Prediction: on the three earnings-side labels pooled the mapped forecasts are better (upper end of
  the 90% interval below 0); on revenue no prediction. S3's EXP-0089 sealed maps fitted on the clean quarter for the same forecasts; the two are reported side by side.
  *What follows:* raw replay of old releases gives code a usable calibration lesson on the earnings-side labels, the first route by which history improves the PM's
  forecasts on clean episodes. It adds no direction, and the code baseline adds nothing to it. A larger old sample would tighten the map; it would not add direction.
- **EXP-0142** — (S2-E063) S2: the older model as stand-in and as clean control: Claude Opus 4.8 beside Opus 5.5 on three windows (2026-12-26, before any call; under the
  owner's word of the same day, see the changelog; models, agents and data as approved for EXP-0139 and EXP-0140, no pull). Stream 16b found no test of whether the
  effects of what a model is shown carry from one commercial generation to the next. Stream 16c found one remedy S2 has not used: a difference in differences against
  a model that cannot remember (`zhang-2026-temporal-leakage-adjusted-scores`). EXP-0139 gave S2 that model.
  *Windows, all on the 190 companies of EXP-0036's clean set:* W2, its 197 clean episodes (releases filed July and August 2026; clean for both models). Releases
  filed February to June 2026, filtered as EXP-0140 filtered them (251 episodes): W0, the 101 (97 companies) whose outcome was filed by 2026-06-30, which Opus 5.5 may
  remember and Opus 4.8 cannot; W1, the 150 (146 companies) whose outcome was filed after it (July to October 2026), which neither model can remember, though Opus
  5.5's training may hold the release and what was written about the company up to June.
  *Calls (1,404 in one run, shuffled within company blocks; S2's transport unchanged, default effort):* Opus 4.8: EXP-0036's stored prompts A0, A1 and B on W2
  (591, word for word), EXP-0138's name-only prompt on its 114 clean episodes (the recall definition), A1 on W0 and W1 (251; EXP-0140's build, facts without a
  reader form). Opus 5.5: A1 on W2 again (197) and on W0 and W1 (251).
  *Part 1, stand-in (W2):* three contrasts in readout, by label: the text over the name alone (A1 minus name-only, 114 episodes; Opus 5.5's side from EXP-0138's two
  samples), code facts (A1 minus A0) and the brief in place of the release (B minus A1), both with Opus 5.5's side from EXP-0036. Opus 5.5's side is its stored
  replies, each contrast within one day; Opus 4.8's is this run. 90% intervals, 10,000 draws, companies resampled. Over the 12 contrast-labels: Spearman's rank
  correlation of Opus 4.8's effects with Opus 5.5's, and the slope through the origin. Verdict: "carries" if the rank correlation is at least 0.6 and every
  contrast-label decided on Opus 5.5 (interval off 0) has the same sign on Opus 4.8; "does not carry" if any contrast-label is decided with opposite signs on the two
  models or the rank correlation is below 0.2; otherwise "partly". Beside it, on A1: both models' readout, accuracy, Brier and distance from one half, the correlation
  of their probabilities and the share on the same side of one half.
  *Part 2, clean control:* per label and window, the gap G is Opus 5.5's readout minus Opus 4.8's on the same episodes and prompts, arm A1. The leak of W0 is
  G(W0) − G(W2) and of W1, G(W1) − G(W2); 90% intervals, companies resampled; EXP-0138's verdict rule ("leaks" if the lower end is above 0, "no leak found" if the
  interval holds 0 and ends at or below 0.06, otherwise "undecided").
  *Predictions:* (1) Part 1 reads "carries", and Opus 4.8 reads below Opus 5.5 on every label. (2) W1: "no leak found" on all four labels: an episode whose outcome
  falls after the cutoff is clean for the PM even when its release does not. (3) W0: revenue "leaks", by less than EXP-0138's 0.09, because closed-book recall of
  the first half of 2026 is partial (EXP-0024); the earnings-side labels "no leak found".
  *Known before registration:* EXP-0140: on its own held-out episodes Opus 4.8's pooled readout was 0.579 against 0.656 for Opus 5.5 on W2, and three playbook
  contrasts had the same sign on both models; the signs and sizes of Opus 5.5's three contrasts (report, Tables 3 to 5). Not known: any Opus 4.8 reply on W2, any
  Opus 5.5 reply on a W0 or W1 episode under this prompt.
  *Limits, stated now:* W0 and W1 use A1 without the reader form and W2 with it, alike for both models; the gap may differ by window for reasons other than memory
  (the assumption a difference in differences needs; W1 is its check, and a leak on W1 could not be told from such a drift); one sample a call; a five-hour limit
  may split the run, the order being shuffled within companies.
  *What follows:* Part 1 "carries" makes Opus 4.8's quarters of 2026 (about 630 large-company episodes it cannot remember) a ground for screening inputs and
  scaffolds before a confirmation on Opus 5.5's clean episodes: a screen for large effects, not a way to choose between close ones (stream 16b). Part 2: "no leak
  found" on W1 adds the quarter that straddles the cutoff to the PM's clean episodes (150 on these companies), for S2 and as a rule for any model; W0's reading says
  how far back raw replay stays usable. Script `research/experiments/exp0142_s2_vintage_ground.py`.
  **Result 2026-12-27** (1,404 calls, all answered, every canary present: 1,037 on 2026-12-26, when the 5-hour limit stopped the run inside company block 141, and
  367 on 2026-12-27; a company's calls fall on one day, block 141's apart).
  *Part 1, stand-in: "carries".* Contrasts in readout on W2, 90% intervals:

  | Contrast | Label | Episodes | Opus 4.8 | Opus 5.5 | Opus 4.8 minus Opus 5.5 |
  |---|---|---|---|---|---|
  | Text over the name alone | Revenue | 114 | +0.081 (+0.054 to +0.107) | +0.093 (+0.070 to +0.117) | -0.012 (-0.032 to +0.006) |
  | Text over the name alone | Gross margin | 61 | +0.112 (+0.078 to +0.146) | +0.133 (+0.100 to +0.168) | -0.021 (-0.042 to -0.000) |
  | Text over the name alone | Operating margin | 83 | +0.106 (+0.076 to +0.137) | +0.111 (+0.076 to +0.144) | -0.004 (-0.027 to +0.019) |
  | Text over the name alone | Net income | 102 | +0.077 (+0.054 to +0.101) | +0.078 (+0.051 to +0.105) | -0.001 (-0.020 to +0.018) |
  | Code facts (A1 minus A0) | Revenue | 197 | +0.013 (+0.000 to +0.026) | +0.006 (-0.003 to +0.015) | +0.007 (-0.005 to +0.019) |
  | Code facts (A1 minus A0) | Gross margin | 100 | +0.021 (+0.006 to +0.036) | +0.011 (-0.001 to +0.025) | +0.009 (-0.003 to +0.023) |
  | Code facts (A1 minus A0) | Operating margin | 143 | +0.042 (+0.022 to +0.061) | +0.032 (+0.017 to +0.046) | +0.010 (-0.005 to +0.025) |
  | Code facts (A1 minus A0) | Net income | 180 | +0.001 (-0.012 to +0.013) | +0.013 (+0.003 to +0.023) | -0.012 (-0.025 to +0.001) |
  | Brief for the release (B minus A1) | Revenue | 197 | -0.024 (-0.035 to -0.012) | -0.059 (-0.072 to -0.045) | +0.035 (+0.023 to +0.047) |
  | Brief for the release (B minus A1) | Gross margin | 101 | -0.028 (-0.043 to -0.014) | -0.044 (-0.059 to -0.029) | +0.016 (+0.002 to +0.030) |
  | Brief for the release (B minus A1) | Operating margin | 146 | -0.037 (-0.049 to -0.024) | -0.060 (-0.077 to -0.042) | +0.023 (+0.009 to +0.037) |
  | Brief for the release (B minus A1) | Net income | 180 | -0.057 (-0.069 to -0.046) | -0.088 (-0.102 to -0.073) | +0.030 (+0.015 to +0.045) |

  Over the 12 contrast-labels the rank correlation is 0.97 (0.94 to 0.99) and the slope through the origin 0.83 (0.74 to 0.90). Ten are decided on
  Opus 5.5 and all ten have the same sign on Opus 4.8; none is decided with opposite signs. Opus 4.8's effects are the smaller: the brief costs it 0.02 to 0.04 less
  than it costs Opus 5.5 on every label, each decided. The three contrasts lie far apart (about +0.10, 0 to +0.04, and -0.02 to -0.09), which alone gives a high
  rank correlation; within a contrast the labels keep their order for the text over the name, and nearly so for the brief. On A1, both models on the same days:

  | Label | Episodes | Readout, 4.8 / 5.5 | Accuracy | Brier | Mean distance from one half | Correlation of the two models' probabilities | Same side of one half |
  |---|---|---|---|---|---|---|---|
  | Revenue | 197 | 0.593 / 0.632 | 0.696 / 0.733 | 0.195 / 0.175 | 0.157 / 0.201 | 0.89 | 0.86 |
  | Gross margin | 105 | 0.636 / 0.683 | 0.796 / 0.864 | 0.158 / 0.132 | 0.187 / 0.228 | 0.95 | 0.92 |
  | Operating margin | 146 | 0.644 / 0.689 | 0.803 / 0.821 | 0.154 / 0.137 | 0.190 / 0.245 | 0.93 | 0.90 |
  | Net income | 180 | 0.617 / 0.673 | 0.759 / 0.814 | 0.172 / 0.144 | 0.167 / 0.227 | 0.86 | 0.83 |

  Opus 5.5's A1 readout is within 0.004 of its reading of 2026-11-22 on every label (differences -0.003, +0.003, +0.003, -0.004; each interval holds 0).
  *Part 2, clean control.* Readout on A1 by window, the gap (Opus 5.5 minus Opus 4.8), and the gap's difference from W2's with its verdict:

  | Label | Episodes, W0 / W1 / W2 | W0: 4.8 / 5.5 | W1: 4.8 / 5.5 | W2: 4.8 / 5.5 | Gap, W0 / W1 / W2 | W0 minus W2 | W1 minus W2 | W0 minus W1 |
  |---|---|---|---|---|---|---|---|---|
  | Revenue | 101 / 150 / 197 | 0.591 / 0.635 | 0.568 / 0.630 | 0.593 / 0.632 | +0.045 / +0.062 / +0.039 | +0.005 (-0.019 to +0.030), no leak found | +0.023 (+0.003 to +0.043), leaks | -0.017 (-0.043 to +0.009) |
  | Gross margin | 55 / 77 / 106 | 0.589 / 0.612 | 0.615 / 0.648 | 0.637 / 0.683 | +0.023 / +0.033 / +0.047 | -0.024 (-0.049 to +0.001), no leak found | -0.014 (-0.032 to +0.004), no leak found | -0.010 (-0.036 to +0.015) |
  | Operating margin | 78 / 114 / 146 | 0.585 / 0.628 | 0.596 / 0.640 | 0.644 / 0.689 | +0.044 / +0.044 / +0.044 | -0.001 (-0.023 to +0.021), no leak found | +0.000 (-0.017 to +0.018), no leak found | -0.001 (-0.022 to +0.021) |
  | Net income | 92 / 133 / 180 | 0.587 / 0.629 | 0.590 / 0.645 | 0.617 / 0.673 | +0.042 / +0.055 / +0.056 | -0.014 (-0.039 to +0.011), no leak found | -0.001 (-0.020 to +0.019), no leak found | -0.014 (-0.040 to +0.013) |

  - **W0**, whose outcomes were filed before Opus 5.5's cutoff, reads "no leak found" on all four labels (revenue +0.005, upper end 0.030).
  - **W1**, whose outcomes neither model can remember, reads "no leak found" on the three earnings-side labels and "leaks" on revenue (+0.023, lower end 0.003).
    This cannot be memory of the outcome. Opus 4.8's revenue readout is lower on W1 than on the other two windows and Opus 5.5's is level. Three readings fit:
    Opus 5.5 knows something of April to June 2026, the quarter being forecast, that Opus 4.8 does not; the gap drifts from quarter to quarter; or chance (eight
    readings at 90%). The limit registered above holds: they cannot be told apart here. W0 and W1 do not differ on any label.
  - Opus 5.5 alone, W0 and W1 minus W2 (the plain gap, unpaired): revenue +0.003 and -0.002; Opus 4.8 alone: -0.002 and -0.025.
  *Predictions:* (1) met: "carries", and Opus 4.8 reads 0.04 to 0.06 below Opus 5.5 on every label. (2) Met on the three earnings-side labels; not on revenue.
  (3) Not met on revenue: W0 reads "no leak found", not a leak below 0.09; met on the earnings-side labels.
  **What follows (as registered):**
  - Part 1: Opus 4.8's quarters of 2026 are a ground for screening inputs before a confirmation on Opus 5.5's clean episodes. Two cautions from the result: its
    effects run at about 0.8 of Opus 5.5's, so it understates what a loss of information costs; and the three contrasts all change what the model is shown, none
    changes how it is asked to reason, where stream 16b expects worse transfer.
  - Part 2: W1 is added to the PM's clean episodes on gross margin, operating margin and net income, and not on revenue. W0 reads "no leak found" on every label: by
    this yardstick, releases filed from February 2026 show no leak though their outcomes precede the cutoff. On revenue the two windows read +0.005 and +0.023,
    beside +0.09 for releases of 2019 to 2025 on EXP-0138's plain gap on matched companies (another yardstick).
  - Not settled, and the first limit registered: W0 and W1 used A1 without the reader form and W2 with it. EXP-0144 asks both models A1 without the form on W2.
- **EXP-0143** — (S2-E064) S2: a calibration lesson learnt on quarters the model cannot remember, judged on the clean quarter (2026-12-26, registered while EXP-0142's
  calls were being answered and before any of its replies was read or scored; no model call of its own). EXP-0141's maps were fitted on old releases whose
  outcomes the PM remembers, and revenue did not clearly carry. EXP-0142's run holds forecasts on episodes whose outcomes the forecaster cannot remember: Opus 5.5 on
  W1 (150 episodes, releases of April to June 2026, outcome filed after its cutoff) and Opus 4.8 on W0 and W1 (251). Both models' A1 forecasts on W2 come from the
  same run.
  *Lessons, per label (EXP-0141's map, fitted by code):* `pm_W1`, Opus 5.5's W1 forecasts, applied to its W2 forecasts; `pm_W0W1` and `pm_W0`, the same with W0, whose
  outcomes Opus 5.5 may remember, as contrasts; `older_W0W1`, Opus 4.8's W0 and W1 forecasts, applied to its own W2 forecasts; `older_on_pm`, that map applied to
  Opus 5.5's W2 forecasts (does a lesson learnt on the older model's ground carry to the PM?). Each as a map with intercept and slope, and as a slope alone.
  *Measure and verdicts:* Brier on W2, mapped minus raw, paired; 90% intervals, 10,000 draws, companies resampled, the lesson held fixed; "carries", "hurts" or "no
  gain shown" as in EXP-0141; a map fitted on W2's other companies as the reference. **Primary: `pm_W1` on revenue, the map with intercept and slope.** Secondary:
  its slope alone; the three earnings-side labels pooled; the other lessons.
  *Predictions:* (a) the primary's slope alone "carries" on revenue; the full map is not predicted, because its intercept carries the level of one quarter to the
  next; (b) `pm_W1` "carries" on the earnings-side labels pooled; (c) `older_W0W1` "carries" on Opus 4.8's own forecasts, pooled; (d) `older_on_pm`: "no gain shown"
  or "hurts", because Opus 4.8's probabilities sit nearer one half than Opus 5.5's (EXP-0140) and its map would oversharpen them.
  *Read with EXP-0142's Part 2:* where W1 "leaks" on a label, `pm_W1` is not an honest lesson on that label, and is reported as such.
  *What follows:* if the primary or its slope carries, the PM's own straddle quarter is a ground on which code can learn its calibration on revenue with no
  remembered outcome, each time a new model arrives; the fitted maps are then written here for EXP-0048's sealed forecasts, beside EXP-0141's.
  Script `research/experiments/exp0143_s2_straddle_lessons.py`.
  **Result 2026-12-27** (no model call; EXP-0142's replies; W2 rows are Opus 5.5's or Opus 4.8's A1 forecasts of that run). The lesson `pm_W1`, Brier on W2, 90%
  intervals; the reference is a map fitted on W2's other companies:

  | Label | Rows, fit / W2 | Map (intercept, slope) | Slope alone | W2's own map | Brier on W2, raw | Map minus raw | Slope alone minus raw | Reference minus raw | Map minus reference |
  |---|---|---|---|---|---|---|---|---|---|
  | Revenue | 150 / 197 | 1.39, 1.85 | 1.13 | 0.79, 1.66 | 0.1752 | -0.0076 (-0.0298 to +0.0148), no gain shown | -0.0009 (-0.0026 to +0.0009), no gain shown | -0.0122 (-0.0261 to +0.0017) | +0.0046 (-0.0055 to +0.0146) |
  | Gross margin | 81 / 114 | -0.23, 1.88 | 1.79 | 0.24, 1.95 | 0.1382 | -0.0092 (-0.0220 to +0.0041), no gain shown | -0.0127 (-0.0231 to -0.0015), carries | -0.0089 (-0.0222 to +0.0052) | -0.0003 (-0.0099 to +0.0093) |
  | Operating margin | 117 / 151 | 0.16, 1.25 | 1.27 | 0.49, 1.53 | 0.1377 | -0.0084 (-0.0127 to -0.0038), carries | -0.0048 (-0.0086 to -0.0009), carries | -0.0087 (-0.0193 to +0.0025) | +0.0003 (-0.0064 to +0.0065) |
  | Net income | 133 / 180 | 0.41, 1.29 | 1.34 | 0.59, 1.50 | 0.1441 | -0.0123 (-0.0202 to -0.0040), carries | -0.0063 (-0.0103 to -0.0019), carries | -0.0089 (-0.0201 to +0.0029) | -0.0034 (-0.0072 to +0.0002) |

  All five lessons (445 earnings-side rows of 188 companies for Opus 5.5's forecasts, 432 for Opus 4.8's):

  | Lesson | Revenue, map minus raw | Earnings side pooled, map minus raw | Earnings side pooled, slope alone minus raw | Slopes of the maps: revenue / gross margin / operating margin / net income |
  |---|---|---|---|---|
  | `pm_W1` | -0.0076 (-0.0298 to +0.0148), no gain shown | -0.0102 (-0.0155 to -0.0046), carries | -0.0074 (-0.0114 to -0.0032), carries | 1.85 / 1.88 / 1.25 / 1.29 |
  | `pm_W0W1` | -0.0082 (-0.0307 to +0.0140), no gain shown | -0.0099 (-0.0146 to -0.0050), carries | -0.0075 (-0.0114 to -0.0035), carries | 1.68 / 1.59 / 1.32 / 1.36 |
  | `pm_W0` | -0.0069 (-0.0289 to +0.0157), no gain shown | -0.0084 (-0.0128 to -0.0037), carries | -0.0070 (-0.0112 to -0.0026), carries | 1.45 / 1.29 / 1.45 / 1.50 |
  | `older_W0W1` | -0.0007 (-0.0189 to +0.0170), no gain shown | -0.0131 (-0.0193 to -0.0067), carries | -0.0117 (-0.0171 to -0.0061), carries | 1.34 / 1.90 / 1.39 / 1.70 |
  | `older_on_pm` | -0.0149 (-0.0302 to +0.0007), no gain shown | -0.0098 (-0.0156 to -0.0038), carries | -0.0083 (-0.0137 to -0.0023), carries | 1.34 / 1.90 / 1.39 / 1.70 |

  - **Primary (`pm_W1`, revenue, full map): "no gain shown"**, and its slope alone likewise. The slope alone is 1.13: on revenue the forecasts are off in level, not
    in spread. Opus 5.5's mean probability of acceleration against the share that accelerated: W0 0.49 against 0.67; W1 0.41 against 0.57; W2 0.43 against 0.53.
    No map shows a gain on revenue at this size, the reference included. EXP-0142 reads W1 as "leaks" on revenue, so by the rule registered above this lesson is not an honest one on that label either way.
  - **Earnings-side labels pooled: every lesson "carries"**, by 0.008 to 0.013 of Brier (raw 0.14 for Opus 5.5, 0.16 for Opus 4.8). Label by label no lesson is
    worse than the reference (each interval of map minus reference holds 0 or lies below it): a map learnt on quarters the forecaster cannot remember is as good
    as one fitted on the clean quarter itself. The slopes (1.25 to 1.90) are near W2's own (1.5 to 2.0) and below those EXP-0141 fitted on set M's old releases
    (1.9 to 3.2), where memory steepens them.
  - **The older model's map carries to the PM** (`older_on_pm`): fitted on Opus 4.8's forecasts, applied to Opus 5.5's. Both models sit too near one half.
  - `pm_W0`, whose outcomes Opus 5.5 may remember, reads like `pm_W1`, and its slopes (1.29 to 1.50) lie inside `pm_W1`'s range: no sign that memory steepens
    them, as EXP-0142's W0 reads.
  - Accuracy on W2, raw to mapped (`pm_W1`): revenue 0.733 to 0.741; gross margin 0.857 to 0.833; operating margin 0.820 to 0.815;
    net income 0.814 to 0.817. A lesson about confidence, as in EXP-0141.
  *Predictions:* (a) not met; (b) met; (c) met; (d) not met: the older model's map helps the PM as much as the PM's own.
  **What follows (as registered):** neither the primary nor its slope carries, so no revenue map is written for EXP-0048. Registered now instead, 2026-12-27, for
  EXP-0048's sealed A1 forecasts and beside EXP-0141's maps and S3's EXP-0089 maps: the `pm_W0W1` maps (intercept, slope on the logit of the probability clipped to
  0.02 and 0.98): revenue 1.3115, 1.6791; gross margin -0.1735, 1.5863; operating margin 0.1031, 1.3246; net income 0.3503, 1.3557. Prediction: on the three
  earnings-side labels pooled the mapped forecasts beat raw on Brier (upper end of the 90% interval below 0); no prediction on revenue, nor on which of the three sets of maps does best.
- **EXP-0144** — (S2-E065) S2: the clean control with one prompt build on all three windows (2026-12-27, before any call; under the owner's word of 2026-12-26, models and
  data as in EXP-0142, no pull). EXP-0142's Part 2 set the gap between the models on W0 and W1, asked with A1 without the reader form, against the gap on W2, asked
  with the form: its first registered limit. Revenue on W1 read "leaks" by +0.023 with a lower end of 0.003, near enough to the line for a form that helps one
  model more than the other to decide it.
  *What the build changes:* for 132 of W2's 197 episodes A1 without the form is word for word the prompt EXP-0142 sent (the reader gave nothing that enters the
  prompt), so EXP-0142's replies stand for them. For the other 65 both models answer A1 without the form: **130 calls**, shuffled within company blocks, S2's
  transport unchanged. (A first `prepare` wrote all 394 prompts before the 132 were seen to be the same; none was sent, the outbox was cleared and the script
  changed before this registration.) `prepare` stops unless 12 rebuilt W0 and W1 prompts equal the ones EXP-0142 sent.
  *Measures, per label:* the gap G (Opus 5.5's readout minus Opus 4.8's) on W2 with this build; W0 minus W2, W1 minus W2, and the two windows together minus W2,
  with EXP-0142's W0 and W1 replies; 90% intervals, 10,000 draws, companies resampled jointly; EXP-0138's verdict rule. Beside it, on the 65 episodes: what the form
  adds to each model's readout, and the difference between the models.
  *Known before registration:* EXP-0142's and EXP-0143's results. With EXP-0142's W2, revenue on the two windows together is about +0.016 (our arithmetic).
  *Predictions:* (1) W0 "no leak found" on all four labels. (2) W1 "no leak found" on the three earnings-side labels. (3) Revenue on W1: an estimate between 0
  and +0.04; the verdict is not predicted. (4) Revenue on the two windows together: between 0 and +0.035; verdict not predicted.
  *Rule, stated now:* this reading replaces EXP-0142's Part 2 for what follows, because it removes the difference in build; both are reported. Revenue on W1: if
  it reads "leaks" again, the quarter that straddles the cutoff is not counted clean for revenue and the estimate stands as its tilt. If it reads "no leak found",
  the quarter is counted clean for revenue with the note that one of two readings lay above 0, and the larger of the two upper ends is quoted as the bound.
  *Limits:* the three readings of EXP-0142's result (knowledge of the period, drift of the gap, chance) are still not told apart; one sample a call; W2's
  replies come from two days (2026-12-26 or 27 for the 132, this run for the 65).
  Script `research/experiments/exp0144_s2_matched_control.py`.
  **Result 2026-12-27** (130 calls, all answered, every canary present, one day). The gap between the models with one build on all three windows, and its
  difference from W2's (90% intervals):

  | Label | Gap, W0 / W1 / W2 (W2 with the form, EXP-0142) | W0 minus W2 | W1 minus W2 | Both windows minus W2 |
  |---|---|---|---|---|
  | Revenue | +0.045 / +0.062 / +0.048 (+0.039) | -0.004 (-0.026 to +0.019), no leak found | +0.014 (-0.006 to +0.034), no leak found | +0.007 (-0.011 to +0.024), no leak found |
  | Gross margin | +0.023 / +0.033 / +0.049 (+0.047) | -0.026 (-0.050 to -0.001), undecided | -0.015 (-0.034 to +0.003), no leak found | -0.020 (-0.037 to -0.003), undecided |
  | Operating margin | +0.044 / +0.044 / +0.047 (+0.044) | -0.003 (-0.026 to +0.021), no leak found | -0.002 (-0.020 to +0.016), no leak found | -0.003 (-0.020 to +0.015), no leak found |
  | Net income | +0.042 / +0.055 / +0.054 (+0.056) | -0.013 (-0.036 to +0.012), no leak found | +0.001 (-0.019 to +0.021), no leak found | -0.004 (-0.022 to +0.013), no leak found |

  What the reader form adds to readout on the 65 episodes where it changes the prompt (A1 with it minus A1 without it):

  | Label | Episodes | Opus 4.8 | Opus 5.5 | Opus 4.8 minus Opus 5.5 |
  |---|---|---|---|---|
  | Revenue | 65 | +0.024 (-0.001 to +0.049) | -0.004 (-0.019 to +0.012) | +0.028 (+0.004 to +0.052) |
  | Gross margin | 49 | +0.001 (-0.008 to +0.011) | -0.004 (-0.014 to +0.004) | +0.006 (-0.009 to +0.021) |
  | Operating margin | 57 | +0.012 (-0.000 to +0.025) | -0.001 (-0.010 to +0.009) | +0.013 (-0.002 to +0.029) |
  | Net income | 63 | +0.009 (-0.003 to +0.021) | +0.014 (+0.003 to +0.025) | -0.005 (-0.021 to +0.011) |

  - **No label shows a leak on either window.** Revenue: W0 -0.004, W1 +0.014 (upper end 0.034), the two together +0.007 (-0.011 to +0.024).
  - **The build mattered on revenue.** The form adds +0.024 to Opus 4.8's readout where it has something to add and nothing to Opus 5.5's (difference +0.028, +0.004 to +0.052).
    In EXP-0142 that raised Opus 4.8 on W2, narrowed W2's gap from 0.048 to 0.039 and put W1's reading above the line.
  - **Gross margin reads below 0** on W0 (-0.026, -0.050 to -0.001) and on the two windows together (-0.020, -0.037 to -0.003): "undecided" by the letter of the rule, which has no
    word for an interval below 0. It is no leak. It is a gap narrower in the earlier windows by about 0.02: the drift a difference in differences assumes away.
    Readings of that size on the other labels are to be read with it in mind.
  *Predictions:* (1) met on revenue, operating margin and net income; gross margin reads below 0. (2) Met. (3) Met (+0.014; "no leak found"). (4) Met (+0.007;
  "no leak found").
  **What follows (the rule registered above):** this reading replaces EXP-0142's Part 2. The quarter that straddles the cutoff (W1) is counted clean for the PM on
  all four labels; on revenue one of two readings lay above 0, and the bound quoted is the larger upper end, 0.043. W0 shows no leak on any label. On these 190
  companies the PM's episodes without a measured leak are 448 (101, 150 and 197) where they were 197. The three readings of EXP-0142's W1 result are still not told
  apart, and the gross-margin drift says the gap between the models is steady only to about 0.02.
  For the stand-in (EXP-0142, Part 1) the form is a fourth contrast and a caution: on revenue Opus 4.8 gains from it and Opus 5.5 does not. An aid to reading can
  help the older model where the newer one needs none, so a gain seen on the stand-in has to be confirmed on the PM.
- **EXP-0145** — (S2-E066) S2: what the PM holds of February to June 2026 without the release (2026-12-27, before any call; under the owner's word of 2026-12-26; the two
  recall agents and the data as approved, no pull). EXP-0144 found no leak in the PM's forecasts on W0, whose outcomes were filed before its cutoff. Two readings:
  Opus 5.5 holds little of its last months; or it holds them and does not use them with the release in front of it, as on the earnings-side labels of 2019 to 2025
  (EXP-0138). The first would make the last months before a cutoff a ground for any new model; the second would not.
  *Calls (668, short):* EXP-0138's name-only question (company, ticker and quarter, EXP-0036's four questions, no document; the agents that may use what they
  know) to Opus 5.5 and to Opus 4.8 on W0 and W1 (251 episodes, 502 calls) and on the 83 W2 episodes EXP-0138 did not cover (166). The other 114 W2 episodes have
  both models' answers (EXP-0138 of 2026-12-14; EXP-0142). `prepare` stops unless 12 rebuilt prompts equal the ones EXP-0138 sent.
  *Measures, per label:* name-only readout by window and model; the gap G (Opus 5.5 minus Opus 4.8); the dose of memory G(W0) minus G(W2), G(W1) minus G(W2), and
  the two windows together; 90% intervals, 10,000 draws, companies resampled jointly. Verdict: "remembers" if the lower end is above 0; "no memory found" if the
  interval holds 0 and ends at or below 0.06; otherwise "undecided".
  *Known before registration:* the results of EXP-0142 to EXP-0144. On releases of 2019 to 2025 Opus 5.5's name-only readout stood +0.13 to +0.22 above its clean
  one (EXP-0138, plain gap on matched companies). Opus 4.8's name-only replies on the 114 W2 episodes were read only as the lower arm of a contrast.
  *Predictions:* (1) W1 "no memory found" on all four labels. (2) W0, revenue: a dose below +0.08, well under the +0.22 of 2019 to 2025; its verdict is not
  predicted. (3) W0, the three earnings-side labels: "no memory found".
  *What follows:* W0 "no memory found" on every label: the PM's last months before its cutoff are clean because little of them is held, and this probe, which is
  cheap, is the first check of that ground for a new model. W0 "remembers" on a label where EXP-0144 found no leak: the memory is held and not used with the
  release in front; the ground then stands as measured for this PM and is not a rule for another. W1 "remembers": Opus 5.5 knows something of the quarter being
  forecast, and EXP-0142's revenue reading on W1 is read as that.
  *Limits:* one sample a call; a name-only readout mixes memory with how predictable a quarter is, which is why it is read as a gap against a model that cannot
  remember; that gap is steady only to about 0.02 between windows (EXP-0144).
  Script `research/experiments/exp0145_s2_memory_dose.py`.
  **Result 2026-12-27** (668 calls, all answered, every canary present, one day; W2's other 114 episodes from EXP-0138 and EXP-0142). Name-only readout, and the
  gap between the models set against W2's (90% intervals):

  | Label | Episodes, W0 / W1 / W2 | Name-only readout, Opus 4.8 / Opus 5.5: W0 | W1 | W2 | Dose, W0 minus W2 | W1 minus W2 | Both windows minus W2 | W0 minus W1 |
  |---|---|---|---|---|---|---|---|---|
  | Revenue | 101 / 150 / 197 | 0.508 / 0.582 | 0.502 / 0.548 | 0.504 / 0.534 | +0.044 (+0.019 to +0.070), remembers | +0.017 (-0.002 to +0.035), no memory found | +0.028 (+0.010 to +0.045), remembers | +0.028 (+0.002 to +0.053) |
  | Gross margin | 57 / 78 / 112 | 0.503 / 0.572 | 0.532 / 0.567 | 0.525 / 0.553 | +0.042 (+0.007 to +0.078), remembers | +0.008 (-0.018 to +0.033), no memory found | +0.022 (-0.003 to +0.047), no memory found | +0.034 (+0.000 to +0.069) |
  | Operating margin | 80 / 117 / 151 | 0.529 / 0.611 | 0.530 / 0.590 | 0.527 / 0.573 | +0.035 (+0.009 to +0.061), remembers | +0.013 (-0.006 to +0.034), no memory found | +0.022 (+0.003 to +0.041), remembers | +0.022 (-0.003 to +0.047) |
  | Net income | 92 / 133 / 180 | 0.553 / 0.626 | 0.542 / 0.606 | 0.543 / 0.600 | +0.016 (-0.011 to +0.042), no memory found | +0.007 (-0.014 to +0.028), no memory found | +0.011 (-0.009 to +0.030), no memory found | +0.009 (-0.015 to +0.033) |

  - **W1: "no memory found" on all four labels** (+0.007 to +0.017; revenue's upper end 0.035). The quarter that straddles the cutoff is clean without the release
    too. Knowledge of the period, one of the three readings of EXP-0142's W1 result, is not found at more than about 0.035.
  - **W0: "remembers" on revenue, gross margin and operating margin** (+0.044, +0.042, +0.035); net income "no memory found" (+0.016). Opus 5.5 holds something of
    outcomes filed in its last months, about a fifth to a quarter of what it holds of 2019 to 2025 (+0.13 to +0.22 on EXP-0138's plain gap, another yardstick).
    W0's dose is above W1's on revenue (+0.028, 0.002 to 0.053).
  - Opus 4.8's name-only readout is level across the windows (0.50 to 0.55): it remembers none of them, as EXP-0139 found. On W2 Opus 5.5 reads 0.03 to 0.06
    above it with no outcome to remember: it knows the companies up to June 2026.
  - **Beside EXP-0144:** with the release in front of it the PM shows no leak on W0 (revenue -0.004, upper end 0.019). On releases of 2019 to 2025 a name-only
    gap of 0.22 on revenue went with a leak of 0.09 in the open text (EXP-0138). In that proportion W0's dose would give about 0.02, which sits at the upper end of
    EXP-0144's interval and inside the 0.02 to which that yardstick is steady. So a small leak on W0 is not excluded.
  *Predictions:* (1) met. (2) Met (+0.044, below +0.08; it reads "remembers"). (3) Not met on gross margin and operating margin; met on net income.
  **What follows (as registered):**
  - W0 "remembers" on three labels where EXP-0144 found no leak: the memory is held, weakly, and not measurably used with the release in front. February and
    March 2026 stand as measured for this PM, a ground for trying things on, not for confirming them, and not a rule for another model.
  - W1 is clean on both yardsticks, and for a reason that holds for any model: its outcomes postdate the cutoff. The quarter that straddles the cutoff is the part
    of EXP-0144's result that carries to a new model; this probe and EXP-0142's control are its check there.
- **EXP-0146 to EXP-0149** — held for sub-study S2 (2026-12-22).
- **EXP-0052** — (S1-E018) S1 pull of the training companies' earnings releases, 2019 to the cutoff, for the
  re-plan's data factory (`research/design/s1_finance_distillation_replan.md` §4.1; owner,
  2026-11-26, decision 2: "全案推荐来"). `exp0052_s1f_release_pull.py`. An engineering step with no
  hypothesis and no model. Targets: 8-Ks with Item 2.02 in the bulk submissions archive
  (2026-11-12; recent and overflow files), filed on or after 2019-01-01 and accepted on or before
  2026-06-30, of companies on the split v1 "train" side under both EXP-0005's group map and one
  rebuilt from every earnings 8-K in the archive; one copy per accession. The press release is
  chosen as EXP-0003 chose it and parsed to text with edgartools; at most 4 requests a second,
  identity from `EDGAR_IDENTITY`. XBRL company facts are already on the drive and not pulled.
  Targets (2026-11-26): 40,266 releases from 1,862 companies, 5,076 to 5,741 a year for 2019 to
  2025 and 2,529 for 2026. The design's "at least 30,301" counted recent files only; overflow
  files and companies that no longer file add the rest. Texts go to `edgar/releases_train/`
  (outside git), the log and counts to `s1/exp0052/`. Fetch started 2026-11-26 13:39, about
  1.4 releases a second. Done 2026-11-26 23:26 (35,203 seconds, 1.14 a second), with one retry
  of the 53 server errors (502 and 504): 39,487 releases with text (38,380 fetched, 1,107 reused
  from the drive), 778 with no press release found, 1 error left.
- **EXP-0053** — (S1-E019) S1 section R v1 builder, the re-plan's "R test builder fix" (re-plan §4.3,
  approved 2026-11-26). `exp0053_s1r_build_v1.py`. An engineering step with no hypothesis and no
  model: EXP-0019's builder, imported unchanged, with two changes. (1) The escape clause, on every
  template: v0 "If the excerpt does not give enough information to answer, answer
  \boxed{cannot be determined}." becomes "If the answer can neither be read from the excerpt nor
  worked out from its figures, answer \boxed{cannot be determined}." EXP-0050's verdict floated
  dropping the clause from R1.7 alone; that would make the clause's presence a cue for R1.9's
  gold, so the wording changes everywhere instead. (2) R1.8 keeps an item only if the margin is
  within ±100% in both years. Ids hash "Rv1|…", so no v1 id equals a v0 id. Output
  `s1/exam_r_v1/`. Claude reads train and development items only; test counts only.
  Train and development built 2026-11-26 (checks pass). Only R1.8 changes: train 527 → 487
  base items (44 dropped by the margin rule), development 594 → 545 (56 dropped); every other
  template's count and label mix equals v0's. Read: one development R1.7 and one R1.8 item, new
  clause in place. The validity probe is EXP-0057. Test side built 2026-11-27 (272 seconds;
  counts only, `yield_test.json`): 16,193 base items from 1,548 companies and 2,654 releases,
  40,130 with twins (ids hash `4eaf13d3…`). Only R1.8 changes again: 1,916 → 1,780 base items
  (828 → 768 companies), flip twins 1,543. Every other template's count, company count and label
  mix equals v0's. Fewest companies on a template: R1.4, 260.
- **EXP-0054** — (S1-E020) S1 data factory step 1: verified fact sheets of EXP-0052's releases.
  `exp0054_s1f_sheets.py`. An engineering step with no hypothesis and no model. Section R v1's
  builder (EXP-0053) is run over each training-company release with text, so every figure in a
  sheet passed the two-source rule (a labelled table row at XBRL's first-filed value, prior year
  in the same row at XBRL's prior-year value). A sheet keeps the period, the verified figures with
  their rows and columns, and the gold, steps and needed rows of each R template the builder
  could make; no question text and no excerpt, so the factory's own questions do not reuse R's
  wording. Runs on the releases fetched so far and again with `--resume` once EXP-0052 is done.
  Output `s1/exp0054/` (outside git). First run 2026-11-26 on the 6,872 releases fetched by
  then (234 companies; texts are fetched in company order): 5,068 with at least one verified
  figure, 3,718 with at least one R-template item; about 24 releases a second. Resumed
  2026-11-26 after EXP-0052 finished (32,615 more releases, 1,439 seconds): all 39,487 releases,
  28,908 with at least one verified figure from 1,629 companies, 21,456 with an R-template item;
  3,671 to 4,245 a year from 2019 to 2025 and 1,811 in 2026; 23,705 quarters, 5,203 years.
- **EXP-0055** — (S1-E021) S1 data factory step 2: varied training items from EXP-0054's sheets.
  `exp0055_s1f_items.py`. An engineering step with no hypothesis and no model; every item is a
  training company's before the cutoff, so Claude reads them. Diluted EPS and income before
  taxes appear in no item (R1.4 and R1.5 held out, the re-plan's example; the main
  pre-registration may change this, which would mean a new script). Twelve kinds under fixed
  quotas (extract, growth, margin level, margin change, margin direction, co-movement, faster or
  slower, true-or-false claim, biggest or smallest mover, derived period, cannot be determined,
  whole-release condition table), golds by section R's rules over more line items and pairs.
  Eight lead-ins, four comparison phrases, line names including the release's own row label
  (not one containing "margin"), four option sets, four escape clauses (R's own not among them,
  nor R's lead-ins) and four answer formats (\boxed{} 40%, "Answer:" line 25%, JSON 20%, one
  sentence 15% for label items). Pool of 30,000, ranked, at most three items per release and
  30 per company. Trial of 3,000 on the first run's sheets (2026-11-26): every quota filled,
  189 companies, 2,639 distinct phrasing skeletons; about 20 items read, golds right after three
  fixes (literal doubled braces in two format lines, a row labelled "Gross margin" used as the
  name of gross profit, one ungrammatical question). The full pool waits for EXP-0052.
- **EXP-0056** — (S1-E022) S1 data factory step 3: teacher chains over EXP-0055's pool, verified by rule.
  `exp0056_s1f_chains.py`. `check` (no model) passes 15 grading and arithmetic cases. A chain
  is kept only if it finished, its final answer read in the item's format is right, every
  calculation EXP-0018's inline rule finds shows the value the calculator computes (to the
  precision written; a ratio may be written as a percentage), and each needed row has its
  current or prior-year figure quoted; up to two distinct chains per item. Proposed teacher for
  the main pre-registration: the released 4B without the calculator, sampled in batches,
  thinking off, after a short procedure instruction the student never sees (EXP-0050: 4B 82.0
  and 4I 82.2 on R plain; batching needs uninterrupted decoding, so arithmetic is checked
  afterwards rather than during decoding). Before the pre-registration: `speed` (16 pool items
  at batch 1, 8 and 16) and a pilot `generate` of 200 items × 4 samples on the trial pool, to
  `s1/exp0056/pilot/`, for throughput and the keep rate by kind. Engineering only, training
  items only; neither output is used for training.
  Speed (2026-11-26, 16 items, cap 768): batch 1 348 samples an hour (51.4 tokens/s, 3.3 GiB),
  batch 8 837 (136.6, 6.6 GiB), batch 16 1,074 (166.5, 7.2 GiB; one batch only). Pilot
  (17:49 to 18:45, batch 8): 800 samples, 564 generated tokens each on average; 416 samples
  (52%) pass all four checks; 169 of 200 items (85%) have a kept chain, 293 chains kept. One
  fix after reading failures: the arithmetic check rejected the 4B's drift in the fifth or sixth
  significant digit of long divisions (1017/6659 written 0.152724) and read dates (3/21/2020) as
  divisions; it now allows 0.01% and skips date-shaped expressions (19 cases pass; the
  remaining rejections read were real, e.g. −5.29% for −5.31%). About 15 failed answers read:
  teacher errors (the year-ago column taken for the previous quarter, the JSON format ignored,
  another row's figure); one suspicious gold (cost of revenue +167.7%) checked against the
  release and right (the year-ago quarter predates a merger). Pass rate by kind: margin level
  77%, mover 69%, margin direction 65%, claim 63%, faster or slower 56%, extract 54%, margin
  change 51%, growth 50%, cannot be determined 47%, co-movement 46%, derived 18%, table 3%. The
  last two, and a third of extract and cannot-be-determined samples, mostly run out of the 768
  tokens (table 34 of 36 samples): the procedure instruction makes the 4B work through every
  figure. Prompt plus chain is about 1,300 tokens, against 512 in EXP-0014 and EXP-0017; see the
  main pre-registration for the sequence budget.
- **EXP-0057** — (S1-E023) S1 validity probe of section R v1's escape clause, development items only.
  `exp0057_s1r_v1_probe.py`. Descriptive with a decision rule, so pushed before it runs (as
  EXP-0051). The v1 counterparts of EXP-0050's 50 R1.7 and 50 R1.9 development base items (all
  100 matched; excerpts identical; 22 R1.7 items ask in thousands where v0 asked in millions
  or the reverse, because R1.7 draws the unit at random and R1.8's drops moved the draw order)
  with EXP-0050's prompt, cap, grader and arms 4B, 4I and B0. Rule: the wording is kept if the
  better of 4B and 4I reaches at least 50 on R1.7 (10 in EXP-0050) and neither falls by more than
  10 points on R1.9 against its EXP-0050 score on the same items; otherwise a new builder
  rewords it before any test item is built. About 35 minutes. Run 2026-11-26 22:57 to 23:26 from
  `bc27ad1` (pushed first); `s1/exp0057/scores.json`. **The wording is not kept by the rule:**
  R1.7 v0 to v1: 4B 10.0 to 14.0, 4I 10.0 to 10.0, B0 2.0 to 8.0; "cannot be determined" on R1.7
  from 41 to 38 (4B), 40 to 39 (4I), 31 to 19 (B0). R1.9: 4B and 4I 98.0 both times (no fall);
  B0 68.0 to 44.0 (it says "cannot be determined" on 22 items, not 34). Read from the 4B's
  development responses: the failures are not a misreading of the clause. The 4B writes about
  deriving the period and gets the derivation wrong (for example, it holds that the six months
  need the second quarter when the nine months and the third quarter are shown), and 23 of 50
  answers hit the 512-token cap before a box. With EXP-0050's hint ("The N-month total minus the
  latest three months gives the earlier period") the 4B scored 82 on the same template. So R1.7
  without a hint tests whether a model sees what to compute; no rewording of the escape clause
  is likely to move it. **Owner's decision, 2026-11-27** ("A"): R v1 is kept as built, and R1.7
  is tested and counted in-family in EXP-0059, a recorded deviation from this rule (changelog).
- **EXP-0058** — (S1-E024) S1 full fine-tuning speed and memory of the 0.8B at 640, 768 and 896 tokens.
  `exp0058_s1f_sft_speed.py`. An engineering step with no hypothesis: EXP-0014's setup exactly
  (every block trained, embeddings frozen, AdamW 1e-5 with warm-up, batch 1, gradient
  checkpointing, prompt masked), 40 steps a length on EXP-0056's pilot chains cut or repeated to
  the target length, the first 10 steps dropped; stops at a length whose peak passes 12 GiB. The
  feasibility probe had only 512 and 1,024 tokens (7.17 and 14.45 GiB, 6.24 and 16.98 s a
  step). Run 2026-11-26 after the pilot: 640 tokens 8.90 s a step (about 405 sequences an
  hour), 8.69 GiB; 768 tokens 13.76 s (about 262 an hour), 10.43 GiB; 896 tokens passed 12 GiB
  (12.30) at step 5 and stopped. So a training sequence must stay at or under about 768 tokens
  in the 12 GiB budget, and at 640 it costs 1.4 times a 512-token step.
- **EXP-0070** — (S1-E026) S1 data factory v2 for the main experiment (EXP-0059): short items, short
  chains, general data. `exp0070_s1f_factory_v2.py`. An engineering step with no hypothesis,
  from the owner's decisions of 2026-11-26 (changelog). EXP-0055's item maker unchanged but for a
  300-token excerpt budget (ids "Fv2"); chains by the plain 4B after a brief instruction, each
  sample capped at 640 tokens less the student's prompt (at most 320), kept by EXP-0056's checks
  and the 640-token fit; math word problems answered by the released 0.8B (greedy first) and kept
  if right; B training items answered by the 4B with EXP-0007's standard instruction and kept if
  right. `check` passes (math problems with a numeric reference on disk: 818, 300 GSM8K and 518
  MATH). Trial build on the 4,486 sheets so far: 2,877 items of 3,000 wanted, excerpts median
  285 tokens; every kind full except the whole-release table (87 of 210). Pilots, 2026-11-26
  23:26 to 23:46 on the trial pool: chains on the first 200 items, 4 samples each, batch 16:
  4,828 samples an hour, 5.4 GiB, 68 generated tokens median (90th percentile 124); 381 of 800
  samples kept, 156 of 200 items with a kept chain, kept sequences 479 tokens median (90th
  percentile 547, all within 640). By kind, items with a kept chain: claim 26 of 33,
  co-movement 10 of 11, derived 1 of 11, extract 25 of 29, faster or slower 6 of 10, growth 28 of
  37, margin change 10 of 12, margin direction 11 of 13, margin level 9 of 9, mover 4 of 4, table
  0 of 2, cannot be determined 26 of 29. Of 148 samples failing the arithmetic check, 15 failed
  only on a chained expression ("= 1,017 / 6,659 ≈ 15.27%" read as the result 1,017), the rest
  on a real slip. B: 144 of 200 kept, 47 at the cap (median cap 266 tokens). Math: the 0.8B under
  "Solve this step by step" hit the 320-token cap on 709 of 814 problems; 80 right (GSM8K 64 of
  300, MATH 16 of 514). Fixes forward in EXP-0071. Full pool built 2026-11-27 on all 26,527
  usable sheets (698 seconds; the trial pool kept as `pool_trial.jsonl`): 24,997 items of 30,000
  wanted, from 9,582 releases of 1,352 companies; short of quota: table 315 of 2,100, margin
  level 1,644 of 2,100, margin change 2,330 and margin direction 2,338 of 3,000, co-movement 1,879
  of 2,400, faster or slower 2,471 of 3,000, mover 1,420 of 1,800; 14,671 distinct phrasing
  skeletons; excerpts 286 tokens median.
- **EXP-0071** — (S1-E027) S1 data factory v2.1: three fixes forward of EXP-0070 after its pilots.
  `exp0071_s1f_factory_v21.py`. An engineering step with no hypothesis. (1) Arithmetic check: a
  written number that starts a further expression is not read as a result, and "≈" marks a result
  as "=" and "\approx" do. (2) Derived items: the teacher gets the method after BRIEF ("the
  N-month total minus the latest three months gives the earlier period"; EXP-0050's hint, which
  took the 4B from 10 to 82 on R1.7); the student never sees it. (3) Math: GSM8K only, "Solve this
  briefly, in a few short lines, then give the final number in \boxed{}.", the cap the full room
  in 640 tokens (at most 600). Everything else is EXP-0070's; outputs to `s1/exp0071/`. `check`
  passes. Pilots 2026-11-26 23:49 to 2026-11-27 00:01, the same 200 items and seeds as EXP-0070's:
  4,899 samples an hour; 413 of 800 samples kept (381 before), 168 of 200 items with a kept chain
  (156), derived 7 of 11 (1), table 0 of 2; kept sequences 479 tokens median (90th percentile
  546). Math: 143 of the 300 GSM8K problems right with the 0.8B's greedy answer (64 before), 9 at
  the cap (212 before); 10,404 problems an hour.
- **EXP-0072** — (S1-E028) S1 post-hoc reading of EXP-0059's saved responses. `exp0072_s1f_main_readout.py`.
  Descriptive, with no decision rule; written and run on 2026-11-30 after EXP-0059's scores were
  in. No model runs; the program reads the test items and responses and writes aggregates only
  to `s1/exp0072/readout.json`: twins by template for P0 and F2-8k, valid boxes by template and
  HF1's comparison where F1's box is valid, and how often each arm gives each label on templates
  with at most six gold values. Results under EXP-0059's verdict ("Also reported").
- **EXP-0074** — (S1-E030) S1 diagnostics D1 and D2 for the heading fix (`research/design/s1_heading_reading_fix.md`
  §3; owner, 2026-12-01). `exp0074_s1f_heading_diag.py`. Descriptive, no decision rule. D1 (counts
  only; the program reads test items and saved responses): of EXP-0059's 818 test flip twins, 9
  have text outside the table stating a needed line's change in words and 39 a second table whose
  years stay unswapped below the needed rows; without either, F2-8k gives the base's answer on
  56.2% of the twins whose base it answered right (P0 29.0%). The first `d1` run used the release's
  line numbers (`need_lines`) as excerpt lines, which emptied the "below" split; needed rows are
  now found by their labels, and only the corrected run is used. D2 (development, run 2026-12-01
  20:24 to 20:58): on the 233 flip twins of EXP-0059's development draw the 4B answers 81.5% right, F2-8k 39.1%; F2-8k
  gives the base's answer on 53.0% of the twins whose base it answered right, and the 4B is right
  on 77.1% of those, so the twins are answerable (R1.2: 4B 97.8%, F2-8k 11.1%).
  Claude read 30 of F2-8k's development answers that kept the base's answer: 21 take the second
  column as the prior period without naming a year, 5 break down on the order, 3 name the years
  but compute the wrong way or mix columns, 1 invents figures; none relies on words. Results in
  `s1/exp0074/d1.json` and `d2.json` and the design draft §7.
- **EXP-0075** — (S1-E031) S1 data factory v2.2 for the heading fix: EXP-0071 plus a teacher note before
  BRIEF (one line per table row used: its name and each figure with the year printed in its column
  heading, "Revenue: 2025: 78,388; 2024: 59,202"; derived items keep EXP-0071's text), check 5 (every quoted needed
  figure has its own column's year as the last year before it on its line, and never the other
  column's), and prior-first pool items on request. `exp0075_s1f_factory_v22.py`; `check`
  passes. Check 5 on EXP-0059's kept chains: co-movement 95 of 1,494 pass, faster or slower 57
  of 1,357, growth 260 of 1,279, margin change 1,490 of 1,661, margin direction 1,592 of 1,799.
  Three pilots on 2026-12-01, each on the first 200 pool items in balanced order and 40 further
  prior-first items, 4 samples (training items; Claude read failures): pilot 1, the note after
  BRIEF without the row's name, lowered the teacher's accuracy on the 200 from EXP-0059's 60.9% to
  53.5% and left 121 items with a kept chain (EXP-0059 150); pilot 2, with the row's name, 52.1%
  and 125, mostly answers in plain text where JSON was asked; pilot 3, the note before BRIEF, 59.2%
  and 140 (check 5 removes 10), 33 of 40 prior-first items, kept sequences 518 tokens median (90th
  percentile 603), 3,470 samples an hour. The script holds pilot 3's text; pilots 1 and 2's notes
  are kept in it as NOTE_V1 and NOTE_V2. Outputs in `s1/exp0075/chains/pilot*`.

## Entries

## S0-E007 — S0-E006's two main comparisons on releases whose outcomes do not exist yet (2027-01-02)

### PRE-REGISTRATION
- **Status:** approved by the owner on 2027-01-02 ("好的，都选 A"), not yet run. Registered before any call of S0-E006 or of this experiment.
- **Why:** S0-E006's episodes have been used since EXP-0036 and rest on the vendor's stated cutoff. Here nobody knows the outcomes: they are filed from mid-January 2027. The answers are sealed first and scored once.
- **Episodes:** the 172 releases of October and November 2026 that EXP-0048 sealed (training and development side). The 166 that pass S0-E006's size rule are asked; a company that has filed an earnings 8-K since is dropped at sealing and listed.
- **Arms:** S0-E006's *tables*, *figures* and *full*, with its cutting, prompts, model and transport; 498 calls.
- **Registered comparisons**, Holm-corrected over the two, S0-E006's measure and readings: *sentences with figures* (tables against figures) and *wording without figures* (figures against full). Beside them, not decided on: tables against full, and
  each comparison by outcome.
- **Read with S0-E006:** a reading holds if both say "adds", or both say "adds little". If one decides and the other does not, the estimates and intervals stand side by side and nothing is claimed beyond S0-E006's own scope. If they decide opposite ways,
  the sealed one counts.
- **Seal:** answers stay on the drive; the manifest of hashes is committed and pushed before 2027-01-10 and before these companies report again. Scored about March 2027, with the labels S2 builds for EXP-0048.
- **Known limits:** S0-E006's. The same companies may be in both experiments, one quarter apart.
- **Contamination label of the result:** prospective.

### VERDICT
- **Sealed 2027-01-02** (09:15 UTC; 498 calls, all answered, no tool used, 6.3 million tokens): 498 forecasts on 166 releases, none dropped. Manifest `research/registry/seals/s0_e007_manifest.json`, pushed in `3e4eab5`; forecasts file SHA-256
  `3dfe15cc...8c4e`. Entry `a05a8e6a...b73d`, script `34293550...4c30`, both pushed in `ef4adc8` before the first call. No comparison between the arms has been looked at.
- **Pending:** scored once, when the labels exist (about March 2027).

## S0-E006 — What do the words of an earnings release add to its numbers, for a forecaster? (2027-01-02)

### PRE-REGISTRATION
- **Status:** approved by the owner on 2027-01-02 ("好的，都选 A"), not yet run. Chosen by the owner the same day (option "a" after a review of the whole repository: test whether the text of a release is of use beyond its numbers, before the comparison of methods on section R). It
  is committed and pushed before the first call (rule 4), and `prepare` writes the hash of this entry, of the script and of the prompts to the run record.
- **Question:** proposal v0.1, goal A: does the narrative of a disclosure carry information its figures do not? S2 showed that the whole release lifts Claude Opus 5.5 over the company's name (EXP-0138, 0142) and that the earnings call adds to the
  release (EXP-0047). EXP-0033 named the causal test, taking text out and asking again, and left it out of scope. Nothing since has run it. **[fact]**
- **Claim under test:** the running text of a release lowers the forecaster's Brier score beyond its tables, and not only through the figures it repeats.
- **Why the answer is not obvious:** most figures in the text are also in the tables; guidance often stands in the text alone; management's wording may inform or mislead; about half of the running text is legal and non-GAAP boilerplate.
- **Episodes:** EXP-0036's 197 clean episodes: releases of July and August 2026 of the 500 largest companies on the training and development side. Kept: the 185 (181 companies) with at least 1,000 characters of tables and 150 words of running text
  other than legal text. Outcomes: next quarter's revenue growth against this quarter's, and gross margin, operating margin and net income against a year earlier (EXP-0036's labels, as first filed).
- **Forecaster:** Claude Opus 5.5, `roster-claude-opus-5-5`, S2's headless transport, default effort, no tool, one call an item, one sample.
- **Arms.** Code cuts each release into tables (with the heading over them) and sentences; no character is lost. Every arm has the same instructions, the same warning that the material may be only part of the release, and the same line naming company,
  quarter and date:

  | Arm | What is shown | Calls |
  |---|---|---|
  | name | The naming line alone | 185 |
  | tables | Tables | 185 |
  | figures | Tables, and sentences that hold a figure | 185 |
  | full | The whole release | 185 |
  | prose | The release without its tables | 185 |
  | nolook | The release without outlook sentences and guidance tables | 185 |
  | placebo | The release without as much other text and other tables, drawn at random from what is neither outlook nor legal text | 185 |
  | previous | The whole release, and the running text of the release one quarter earlier | 177 |

  1,472 calls, about 17 million input tokens; 185 of them are very short.
- **How well the cutting works** (read by Claude Opus 5.6, in this session, on random draws from these episodes; not blind): of 50 sentences marked as outlook about 40 are; of about 330 sentences left in that hold an outlook word about one in eight is
  outlook, so about 4% of all outlook sentences are missed. Two earlier versions of the rule were worse and were changed on such draws, before any call.
- **Measure:** the Brier score of each of the four answers, averaged over the answers both arms gave, then over a company's episodes. Gain = score without the material minus score with it; above 0 the material helps. 95% intervals resample companies
  (10,000); p-values flip the sign of companies' differences.
- **Registered comparisons**, Holm-corrected over the four:
  1. *sentences with figures:* tables against figures.
  2. *wording without figures:* figures against full. **The primary one.**
  3. *outlook, beyond other text:* nolook against placebo.
  4. *the release before:* full against previous.

  Each reads "adds" (corrected p below 0.05, gain above 0), "hurts" (the same, below 0), "adds little" (not decided, and the upper end of the 90% interval below 0.010), or "undecided".
- **What can be seen:** the same prompt asked twice differs by 0.0007 with a 90% half-width of 0.003; replacing the release by EXP-0036's brief cost 0.034, half-width 0.009; for Opus 4.8 the release was worth 0.057 over the name. A gain of about 0.010 is
  thus within reach, and "little" means under about a sixth of what the release is worth.
- **What follows from each reading:**
  - 1 or 2 adds: the guidance-revision benchmark is worth the owner's labelling time, and the comparison says which text it should be about.
  - 1 adds and 2 adds little: text matters as a carrier of figures. Reading them out by rule or a small model (S1) is the task; tone and wording are not.
  - both add little: for this forecaster and these outcomes the narrative is not where the value is. Phase I is then re-scoped with the owner before anything is labelled.
  - 3 adds: outlook is the part to extract. 4 adds: a company's own past text is worth retrieving, the first evidence on retrieval in this programme.
- **Reported beside them, not decided on:** everything over the name; tables alone and running text alone over the name; each comparison by outcome; accuracy and readout by arm.
- **What was seen before this was written:** these episodes and their labels have been used since EXP-0036, and Opus's answers on the full release with other instructions are known (accuracy 0.73 to 0.86). No answer on any cut version exists.
- **Known limits:** one model, one quarter, large companies, one sample a call. A cut release is an odd document and the model is told so in every arm. Tables hold words too (row names, some guidance), and sentences with figures hold wording, so the cut
  is by form and not by meaning. The placebo's text is not chosen to be as informative as outlook. Nothing here says whether the market already knows.
- **Contamination label of the result:** clean (vendor-stated cutoff).
- **Not in scope:** returns, calls, small companies, other forecasters, which method extracts the text best.

### VERDICT
- **Pre-registration commit:** `ef4adc8`, pushed before the first call. The entry's SHA-256 in the run record is `40270f7e...26ad`, the script's `d064c94f...71cd`, the prompts' `e5d1ac62...2065`.
- **Result:** run 2027-01-02, 1,472 calls to Claude Opus 5.5, all answered, every canary back, no tool used, 18.1 million tokens. Gains in Brier score, above 0 the material helps, 181 companies (173 for the last):

  | Registered comparison | Gain | 95% interval | 90% interval | p, corrected | Reading |
  |---|---|---|---|---|---|
  | 1. Sentences with figures (over tables) | +0.0096 | +0.0019 to +0.0176 | +0.0032 to +0.0162 | 0.069 | undecided |
  | **2. Wording without figures (primary)** | +0.0037 | -0.0018 to +0.0092 | -0.0009 to +0.0084 | 0.375 | **adds little** |
  | 3. Outlook, beyond other text | +0.0066 | +0.0007 to +0.0125 | +0.0017 to +0.0115 | 0.079 | undecided |
  | 4. The release before | +0.0013 | -0.0034 to +0.0061 | -0.0026 to +0.0053 | 0.587 | adds little |

  Reported beside them, not corrected for their number: the whole release over the name +0.0547 (0.0425 to 0.0673); tables over the name +0.0412; running text over the name +0.0468; all running text over tables +0.0133 (0.0053 to 0.0212, p 0.0007);
  tables over running text +0.0080 (0.0018 to 0.0141); other text of the same size as the outlook +0.0009 (-0.0038 to 0.0057).

  | Arm | Brier: revenue | gross margin | operating margin | net income |
  |---|---|---|---|---|
  | name | 0.235 | 0.223 | 0.208 | 0.184 |
  | tables | 0.201 | 0.149 | 0.169 | 0.150 |
  | figures | 0.186 | 0.155 | 0.150 | 0.142 |
  | full | 0.174 | 0.148 | 0.152 | 0.145 |
  | prose | 0.185 | 0.175 | 0.161 | 0.136 |
- **Failure analysis / slices** (`s0_e006_posthoc.py`; exploratory, not corrected):
  - *Tables and text mostly say the same.* Tables alone carry 75% of what the release is worth over the name, running text alone 86%, tables with the sentences that hold a figure 93%.
  - *The text's own share sits where there is outlook.* In the half of the releases with more outlook, all running text adds 0.0216 over tables (0.0097 to 0.0335) and outlook 0.0134 beyond other text (0.0044 to 0.0226). In the other half, 0.0054 and
    0.0000, both intervals across 0.
  - *By outcome:* all running text over tables adds 0.025 on revenue and 0.018 on operating margin, and nothing seen on gross margin and net income. Wording without figures reads +0.0105 on revenue (0.0006 to 0.0207), one of four outcomes, and about 0 on
    the three earnings-side ones together (+0.0001, -0.0057 to 0.0054).
  - *Checks:* separate code gives the same gains; log loss gives the same picture. Forecasts are too low in every arm (mean 0.51 to 0.53 against 0.61 that came true), so the cut does not change the known bias in level.
- **Leakage sign-off:** clean (vendor-stated cutoff); outcomes filed after 2026-06-30. These episodes had been used before, the cut versions had not.
- **Verdict:** the claim is **not supported as registered**: wording without figures adds little. Of the consequences written down beforehand none applies as it stands, because 1 and 3 are undecided: each points to a gain and misses the corrected level.
  **What can be said:** the running text as a whole helps, by about a quarter of what the release is worth; that is a comparison named beforehand but not among the four, with p 0.0007. What there is seems to come from sentences with figures and from
  outlook, not from tone. S0-E007 puts 1 and 2 to releases whose outcomes do not exist yet.

## S4-E008 — S4: can a very small network choose which changes to a game character are worth testing? (2027-01-02)

### PRE-REGISTRATION
- **Status:** not yet run. Chosen by the owner on 2027-01-02 (option "1a": try the "main gap" list of 江湖悠悠 first). The SHA-256 of this pre-registration is written to the run record when the networks and the exam are fixed; the commit waits for the
  owner (rule 14).
- **Background:** after a lost fight the game lists changes that would help (another skill, another sword, an upgrade) with the win rate before and after. It finds them by fighting each change many times in the background, often more than 1,000
  fights. The fights themselves are the labels here; no language model and no person labels anything.
- **Claim under test:** a network under 1 MB, trained on such fights between made-up characters and the game's opponents, can pick the few changes worth fighting for, so that a fifth of the fights gives win rates as good, for characters it has
  not seen.
- **Design:**
  - *Game:* the released version 514dc2ce, bundled into one file (SHA-256 `08cf5b1f...5034`), read-only. Nothing is written to the game.
  - *Practice:* 100,000 situations (a made-up character against one opponent, up to 12 set-ups, 4 fights each). Round 1: random changes. Round 2: about two thirds of the set-ups are ones a first network liked. No saved character is used.
  - *Network:* 1,438 yes/no and number features of both fighters, hidden layers of 64 and 32, one byte a weight, 100,632 bytes; it predicts the blood left at the end of a fight. Three seeds; all three are judged.
  - *Search with the network:* it reads about 1,000 set-ups within four changes; 24 are fought twice, 10 six times, 4 fourteen times; the best and the present set-up are fought 24 to 48 times; changes that add nothing are taken out again.
  - *References:* **game**, its own search with no time limit; **cut**, that search stopped after 300 fights; **blind**, the new search with random numbers in place of the network; **linear**, the same with a linear model (7 KB) on the same fights.
  - *Exam:* two sets of lost fights, where the character wins fewer than half of 24 and takes at least a tenth of the opponent's blood. *saves:* 7 characters from the game's saved playtests, up to 14 opponents each. *made:* 60 new made-up
    characters, 2 opponents each. Every set-up found is then fought 200 times with seeds no search used; that is its true win rate.
- **What was seen before this was written:** four other playtest characters (40 cases) and 30 made-up ones (60 cases), on which the search and the sizes were chosen. There the network's picks won 79% and 67%, the game's own 69% and 63%, blind 40% and
  30%, linear 62% and 59%, with 224 and 219 fights against 1,376 and 1,683. The limits below were set with those numbers in view. Of the 7 exam characters only level, number of skills and of swords, and money have been seen.
- **Criteria**, each on both sets, averaging the three networks; intervals resample characters:
  1. As good: true win rate at most 2 points below the game's own, 95% interval above -5 points. Refuted at 5 points below or worse.
  2. Fewer fights: at most a fifth of the game's. Refuted above a half.
  3. The network is what helps: at least 10 points above both cut and blind, interval above 0. Refuted at 0 or less.
  4. Faster: at most a third of the game's time in the same program on this Mac, one at a time.
  5. Honest numbers: the win rate it would show is on average within 5 points of the true one.
  6. Small: at most 1,000,000 bytes.

  **Verdict rule:** ACCEPT if all pass; REJECT if 1, 2 or 3 is refuted on either set; otherwise MONITOR. If the linear model is within 2 points of the network on both sets, the linear model is the one to use.
- **Known limits:** the game's own search stops once the win rate is good enough, so a higher win rate is partly a matter of aim; it also orders its list by cost and checks other opponents, which is not compared. The playtest characters were
  played by language models, not people. Seven characters are few. Times are this Mac's, not a phone's. The network knows the game's numbers of one version only.
- **Contamination label of the result:** clean (simulated fights; exam characters are in no practice data).
- **Not in scope:** putting anything in the game, the other worlds.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`c3c44210...c419`) was written to the run record when the networks and the exam were fixed, 2027-01-02T00:00:23Z, and still matches. That
  record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-02, `s4_e008_game.mjs` (SHA-256 `fcf4ba95...8054`) and `s4_e008_advice.py` (`23dfd519...` for training and exam), on this Mac. Exam: 98 cases of 7 characters (`5a67fdab...1605`), 120 cases of 60 characters
  (`a30c46ca...99b6fd`). Win rates over 200 new fights; the network's row is the mean of three.

  | | saves: true win rate | shown | fights | ms | changes | made: true win rate | shown | fights | ms | changes |
  |---|---|---|---|---|---|---|---|---|---|---|
  | No change | 13.9% | | | | | 9.7% | | | | |
  | Game's own search | 58.0% | 59.2% | 1,515 | 792 | 2.6 | 65.8% | 67.7% | 1,669 | 768 | 3.1 |
  | Cut at 300 fights | 23.4% | 23.1% | 264 | 164 | 0.7 | 20.5% | 20.0% | 263 | 218 | 0.7 |
  | Blind | 31.1% | 32.1% | 217 | 72 | 1.3 | 28.5% | 29.7% | 209 | 82 | 1.5 |
  | Linear, 7 KB | 56.6% | 58.0% | 229 | 94 | 3.2 | 64.4% | 65.2% | 222 | 122 | 3.5 |
  | **Network, 100,632 bytes** | **61.3%** | 61.9% | 228 | 96 | 3.2 | **70.7%** | 72.2% | 220 | 123 | 3.6 |

  Criteria, saves then made: (1) passes: 3.3 points above the game (interval 0.6 to 6.0) and 5.0 above (1.7 to 8.3); each network is above it on both sets. (2) passes: 15.1% and 13.2% of the fights. (3) passes: 37.9 and 50.3 points above cut, 30.2
  and 42.2 above blind, all intervals well above 0. (4) passes: 12.1% and 16.0% of the time. (5) passes: shown minus true is 0.6 and 1.5 points. (6) passes. The linear model is 4.6 and 6.3 points below the network, so the network is the one to use.
- **Deviation:** the first call of `score` stopped on a programming error before printing anything. One line of `table` was corrected (`n` used in the assignment that defines it; script now `203e6793...8b8a`); searches and true fights had finished
  and were not run again.
- **Failure analysis / slices** (`s4_e008_posthoc.py` and the report; exploratory):
  - *Not better everywhere.* The network's picks are at least 10 points worse than the game's in 6% of the saves cases and 11 to 16% of the made ones, and at least 10 points better in 16 to 19% and 31 to 32%. On made characters the game reaches
    a win rate of one half slightly more often (73.3% against 70.8%).
  - *The gain over the game is partly its stopping rule.* Where the game searched to the end and stayed under a half, the network is 4.1 (-0.1 to 12.5) and 0.5 points (-5.2 to 6.1) above: as good, not shown to be better.
  - *Its picks ask for more:* about half a change more, and more money on average (2,361 against 1,789 coins; 865 against 362). The game puts free changes first; this search does not look at cost.
  - *Part of the speed is plain engineering:* the new search copies less of a save and keeps intermediate states. In a first version, without that, it took about 1.3 s with the same number of fights. The game's own search could be tidied the same way.
  - *A balance patch:* with two of six schools' skills made a third stronger and a quarter weaker, and the networks left as they were, one network is still 3.7 (1.1 to 6.7) and 3.5 points (0.4 to 6.6) above the game's search, because real fights
    have the last word. Only this one kind of patch was tried; new skills or swords would need new training.
- **Leakage sign-off:** clean. The exam characters and cases are in no practice data, the cases were fixed by hash before any search, and true win rates use seeds no search used. The exam has now been read and is spent.
- **Verdict:** ACCEPT, by the registered rule. A 100 KB network that chooses what to fight, with real fights to settle it, gives advice at least as good as the game's own search with about a seventh of the fights and a sixth to an eighth of the time
  on this Mac. **Scope:** one version of one world, opponents lost to but not hopeless, no measurement on a phone, characters made up or played by language models, and no account of cost or of other opponents.

## S4-E007 — S4: does a better teacher make the very small judge reliable? (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Chosen by the owner on 2027-01-01 (option "1a" after S4-E006: Opus 5.6 as the teacher, about 500 short calls). The SHA-256 of this pre-registration is written to the run record when training starts; the commit waits
  for the owner (rule 14).
- **Claim under test:** S4-E006's students were held back by their teacher's labels. Taught by Claude Opus 5.6, a network under 1 MB applies the four rules reliably.
- **Why it is not settled:** S4-E006 was VOID; its students scored 86 to 88% and their teacher 88.9%. It points at the labels, post hoc, and does not test them.
- **What changes:**
  - *Teacher:* Opus 5.6 labelled 6,000 practice sentences once (401 calls of up to 15 texts, `s4_e007_labels.py`): 5,000 picked from S4-E006's practice, spread evenly over the patterns of Gemma's answers, and 1,000 new ones of the kinds Gemma
    got wrong (plans, present states, remarks). Gemma 4 12B wrote all of them. The rules are S4-E006's, word for word.
  - *Students:* GRUs of width 6, 12, 24, 48 and 96, five seeds, one byte a weight. First trained on Gemma's labels (25,244 sentences) together with Opus's (5,394), then on Opus's alone; yes and no weigh the same within a rule.
  - *Exam:* 780 new texts (600 say, 180 change; SHA-256 `9c7b1d5e...0665`) by ten new imagined writers in three manners (plain, careless, and musing, where two thirds are not predictions), half by Opus 5.5 and half by Sonnet 5.5. Labelled by Opus 5.6
    in two passes, which agreed on 1,952 of 1,980 judgements. Every rule has at least 48 "no": obj 158, dir 186, settle 331, change 48.
- **What was seen before this was written:** two rounds of trying recipes on S4-E006's exam, which is spent, and on the 606 validation sentences. There the chosen recipe gave 91.7% at width 48 and the best n-gram regression 90.8%; S4-E006's GRU 48 had
  86.6%. The limits below were set with those numbers in view. No model has read the new exam.
- **Measure:** balanced accuracy as in S4-E006; always giving one answer scores 50%.
- **Choice of size:** the smallest width within 1 point of the best on validation (Opus's labels). The exam plays no part.
- **Criteria**, on the exam, for the chosen size:
  1. Reliable: the five seeds average at least 90%, each at least 88%, and no rule averages below 82%. Refuted below 87%.
  2. The better teacher helps: at least 2 points above S4-E006's GRU of the same width (width 12 if 6 is chosen), 95% interval above 0. Refuted at 0 or less.
  3. Better than simple: at least 1 point above the best of the keyword rules and three n-gram regressions on the same labels (Opus's; both; both with Opus's counted three times), 95% interval above 0. Refuted at 0 or less.
  4. A confident "no" can be shown to a player: where the model is at least 90% sure it covers at least 60% of judgements, and its "no" is right at least 90% of the time. This share depends on how many "no" the texts hold (37% here).
  5. Small: at most 1,000,000 bytes.

  **Verdict rule:** ACCEPT if all pass; REJECT if 1 or 2 is refuted; otherwise MONITOR. If only 3 fails, the simpler model is the one to use.
- **Known limits:** Opus 5.6 is both teacher and labeller of the exam, so the score is agreement with Opus 5.6 and not with a person; it shares the rules' wording and its own blind spots. The exam's writers are models. Practice sentences are
  Gemma's. Size is the weights'.
- **Contamination label of the result:** clean (texts written for this experiment; exact matches with practice and earlier exams removed).
- **Not in scope:** entries from the game, whether a view is right, putting anything in the game.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`a299234a...4812`) was written to the run record when training started, 2027-01-01T15:50:18Z, and still matches. That record is this
  machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e007_judge.py` (SHA-256 `1beb9f22...372c`), 25 students, on this Mac. Balanced accuracy against Opus 5.6, mean of the seeds for networks:

  | | Size | Validation | obj | dir | settle | change | Exam mean (95% interval) |
  |---|---|---|---|---|---|---|---|
  | Keyword rules | | 67.1% | 83.2% | 77.3% | 77.2% | 79.6% | 79.3% (77.2 to 81.3) |
  | N-grams, Opus's labels | | 85.0% | 84.0% | 85.5% | 76.0% | 87.4% | 83.2% (81.0 to 85.3) |
  | N-grams, both | | 83.3% | 81.8% | 88.5% | 85.2% | 92.8% | 87.1% (85.3 to 88.8) |
  | N-grams, both, Opus's three times | | 84.6% | 81.2% | 87.2% | 84.9% | 92.4% | 86.4% (84.6 to 88.2) |
  | S4-E006's GRU 48 | 115 KB | 81.6% | 77.2% | 79.6% | 82.7% | 92.1% | 82.9% (81.2 to 84.6) |
  | GRU 6 | 18 KB | 84.2% | 82.5% | 81.6% | 82.0% | 88.8% | 83.7% (81.8 to 85.6) |
  | GRU 12 | 29 KB | 85.9% | 84.4% | 83.2% | 82.4% | 90.8% | 85.2% (83.5 to 86.9) |
  | GRU 24 | 55 KB | 87.9% | 85.5% | 84.2% | 83.6% | 91.8% | 86.3% (84.7 to 87.9) |
  | **GRU 48, chosen by rule** | 118 KB | 89.2% | 85.4% | 84.6% | 84.2% | 93.4% | **86.9%** (85.3 to 88.5) |
  | GRU 96 | 284 KB | 89.9% | 87.0% | 84.8% | 83.9% | 92.7% | 87.1% (85.6 to 88.6) |
  | Gemma 4 12B, asked directly | 6.3 GB | | 84.8% | 87.5% | 86.8% | 93.5% | 88.2% (86.5 to 89.7) |

  Criteria: (1) **refuted**, by a hair: 86.88% against a refutation line of 87%, and at least 90% was needed; seeds 85.8 to 87.6%. (2) passes: 4.0 points above S4-E006's GRU 48 (interval 2.7 to 5.2). (3) is refuted: 0.2 points below the best n-gram
  regression (-1.8 to 1.4). (4) passes, barely: at 90% confidence it answers 74.0% of judgements, its "no" is right 90.1% and its "yes" 95.2% of the time. (5) passes: 117,792 bytes.
- **Failure analysis / slices** (post hoc, `s4_e007_posthoc.py`; exploratory):
  - *This exam is harder than S4-E006's.* S4-E006's own GRU 48 falls from 86.6 to 82.9% on it, and the recipe that had 91.7% on the spent exam has 86.9%. Remarks, plans and present states written as notes are the hard part.
  - *Tuning on the spent exam flattered the recipe.* Two rounds were chosen with that exam in view, and the limits were set from it.
  - *More labels of this kind would not help much:* three seeds of the GRU 48 average 83.6% with none of Opus's labels, 85.6% with 1,350, 86.4% with 2,700 and 86.5% with all 5,394.
  - *Size now matters a little:* 3.2 points from 18 KB to 118 KB (interval 1.9 to 4.4), then almost nothing. S4-E006 saw no gain from size under Gemma's labels.
  - *What is missed looks like missing knowledge:* most seeds do not recognise 万科, 碧桂园, 长江电力, 恩智浦 or QQQ as names, and read "还能再挤一挤" or "还有一波" as no prediction. A network trained from nothing on 31,000 short sentences
    has nowhere to learn these. This is a reading of the list of errors, not a test.
  - *The rules are hard for large models too.* Gemma 4 12B, asked directly, is 1.3 points above the 118 KB network (interval -0.6 to 3.1).
  - *Two cheap models together* (GRU 48 and n-grams, averaged) score 88.1%, 1.3 points above the GRU alone (0.6 to 1.9); at 90% confidence they answer 63% and their "no" is right 94.5% of the time. Chosen after the fact: it needs new texts.
- **Leakage sign-off:** clean. The exam was fixed by hash before training, exact matches with practice removed, scored once, and played no part in the choice of size. It has now been read and is spent.
- **Verdict:** REJECT, by the registered rule. A better teacher helps clearly, by 4 points, and does not make a network under 1 MB reliable at 90%; such a network is also no better than n-gram statistics on the same labels. **What stands:** when
  the 118 KB model is sure, it is right about nine times in ten when it says "no" and nineteen in twenty when it says "yes", on texts with this mix of answers. That could support a hint the player may ignore. It does not support a judge, and no
  entry by a real person has been tested.
- **Use (owner, 2027-01-02):** the score rests here and the model is used only for a hint the player may ignore. `s4_e007_export.py` writes the GRU 48, seed 0 (best on validation), as one 183 KB JSON file (127 KB compressed) with a JavaScript reader,
  `s4_e007_judge.mjs`. On 882 texts its answers differ from the original's by at most 0.000005. On the spent exam, where that one model is at least 95% sure of a "no", it is right 89% (obj), 94% (dir), 96% (settle) and 97% (change) of the time; at
  90%, 85, 89, 93 and 93%. The threshold for the hint, 95%, was chosen after reading these.

## S4-E006 — S4: how small can the judge of S4-E005 be, and can the recipe be made reliable? (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Asked for by the owner on 2027-01-01 ("how small can this model be", under 1 GB with a good score; then "go by this plan, this small is fine"). The SHA-256 of this pre-registration is written to the
  run record when training starts; the commit waits for the owner (rule 14).
- **Claim under test:** with more and better aimed practice sentences, a network of well under 1 MB applies the four rules of S4-E005 reliably, not on one lucky seed.
- **Why it is not settled:** S4-E005 passed on one student of 12; the average was 82.7%, and logistic regression on character n-grams was 1.5 points behind it.
- **What changes:**
  - *Practice:* S4-E005's sentences plus about 15,000 to 20,000 new ones from Gemma 4 12B, now with bare fragments, conditions without "if", headline-style events and about 200 named things.
  - *Teacher's rule `dir`* is reworded: a statement without "will" still counts as a prediction. On S4-E005's exam it agrees with Opus 5.6 on 64 of 69 judgements, before 59; those labels were given under the old wording.
  - *Students:* GRUs of width 12, 24, 48, 96 and 192 (roughly 25 KB to 1 MB), three seeds, weights rounded to one byte each before they are judged. Transformers of width 48 and 96 are reported.
  - *Exam:* 600 new texts (420 say, 180 change; SHA-256 `03ee20c2...e84b`), written by Claude Opus 5.5 as 10 imagined writers, half told to write carelessly, without seeing the rules; labelled by Opus 5.6 as in S4-E005 (two passes, 15 texts a call). Both
    through the subscription. Carelessness was added, and the measure changed, before any model was run on the exam: the first 300 texts had almost no negatives on two rules.
  - *Measure:* balanced accuracy, the mean of the share right among "yes" and among "no", averaged over the rules. Always giving one answer scores 50%.
- **Choice of size:** the smallest GRU whose mean agreement with the teacher on validation is within 1 point of the best GRU's. The exam plays no part in it.
- **Criteria**, on the exam:
  1. The teacher is fit: at least 90%. Otherwise VOID.
  2. Reliable: the three seeds of the chosen size average at least 85%, each at least 82%, and no rule averages below 75%. Refuted below 80%.
  3. Better than simple: at least 3 points above the better of the keyword rules and the n-gram regression (trained on the same data), 95% interval above 0. Refuted at 0 or less.
  4. The recipe helps: at least 2 points above the three seeds of S4-E005's larger GRU, 95% interval above 0. Refuted at 0 or less.
  5. Small: at most 1,000,000 bytes.

  **Verdict rule:** VOID if 1 fails; ACCEPT if all pass; REJECT if 2 or 3 is refuted; otherwise MONITOR.
- **Known limits:** no person has checked the labels; writer and labeller are sister models; teacher and labeller share the rules and examples. `dir` has only 26 "no" cases, so its balanced accuracy is coarse. Size is the weights', not memory measured in a browser.
- **Contamination label of the result:** clean (texts written for this experiment).
- **Not in scope:** entries from the game, whether a view is right, putting anything in the game.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`ca18e953...78be`) was written to the run record when training started, 2027-01-01T12:56:42Z, and still
  matches. That record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e006_judge_sizes.py` (SHA-256 `94d26458...9860`): 27,128 practice sentences for training and 3,116 for validation, 21 students, all on this Mac. **The teacher misses criterion 1: 88.9% against at least 90%, so the
  run is VOID.** Balanced accuracy against Opus 5.6, mean of three seeds for students:

  | | Size | Validation (teacher's labels) | obj | dir | settle | change | Exam mean (95% interval) |
  |---|---|---|---|---|---|---|---|
  | Always one answer | | | 50% | 50% | 50% | 50% | 50% |
  | Keyword rules | | | 85.2% | 72.1% | 73.8% | 80.7% | 77.9% (74.9 to 80.8) |
  | Character n-grams with logistic regression | 183,000 weights | | 83.3% | 80.6% | 86.7% | 93.9% | 86.1% (83.2 to 88.9) |
  | GRU 12 | 29 KB | 88.0% | 85.2% | 86.4% | 85.2% | 94.6% | 87.8% (85.5 to 90.1) |
  | GRU 24 | 54 KB | 89.0% | 84.6% | 83.1% | 86.3% | 94.9% | 87.2% (84.7 to 89.6) |
  | **GRU 48, chosen by rule** | 115 KB | 89.9% | 86.3% | 79.5% | 86.3% | 94.2% | **86.6%** (83.9 to 89.2) |
  | GRU 96 | 280 KB | 90.1% | 84.7% | 82.1% | 86.3% | 94.4% | 86.9% (84.5 to 89.1) |
  | GRU 192 | 774 KB | 90.2% | 85.2% | 79.7% | 85.9% | 93.2% | 86.0% (83.3 to 88.6) |
  | Transformer 48 | 129 KB | 88.8% | 85.3% | 83.0% | 85.8% | 94.9% | 87.2% (84.8 to 89.6) |
  | Transformer 96 | 324 KB | 88.9% | 85.9% | 83.1% | 85.4% | 92.2% | 86.6% (84.1 to 89.0) |
  | S4-E005's larger GRU | about 2 MB | 82.9% | 86.8% | 86.8% | 82.5% | 92.0% | 87.0% (85.1 to 88.9) |
  | Teacher, Gemma 4 12B | 6.3 GB | | 88.8% | 78.8% | 90.6% | 97.4% | 88.9% (86.2 to 91.5) |

  Criteria: (1) fails. (2) would pass: seeds 87.3, 85.8 and 86.6%, weakest rule 79.5%. (3) fails: 0.5 points above the n-gram regression (at least 3; interval -1.9 to 2.9). (4) is refuted: 0.4 points *below* S4-E005's GRU (interval -2.6 to
  1.7). (5) passes: 115,400 bytes.
- **Failure analysis / slices** (post hoc, `s4_e006_posthoc.py`; exploratory):
  - *The shortfall is one rule.* On `dir` the teacher calls 10 of the 26 "no" cases a "yes" (right among no 61.5%, among yes 96.2%). Without `dir` it scores 92.3%. Rewording that rule mended events stated without "will" but made the
    teacher too generous to remarks such as "这波是假突破" and "今天情绪太差，加仓". Twenty-six cases are also few: one answer moves the rule by 1.9 points and the mean by 0.5.
  - *Size buys nothing on the exam.* From 29 KB to 774 KB validation agreement with the teacher rises by 2.2 points and the exam score does not rise (GRU 12 minus GRU 192: 1.8 points, interval -0.0 to 3.8). Larger students copy the teacher more
    closely, its errors included. No size was shown to be too small, so the smallest useful size was not found.
  - *The students are near their teacher:* 1.1 points behind for the 29 KB one (interval -1.6 to 3.6), 2.3 for the chosen one (-0.5 to 5.1). A larger student has little left to gain from these labels.
  - *The new practice moved the balance, not the score.* S4-E005's GRU says "no" more readily. The new ones are right more often on the plain count (89.8 against 85.8%), because "yes" is commoner in this exam, and no better on the balanced one.
  - *A confident "no" is still wrong about one time in ten.* At 90% confidence the 29 KB model answers 61% of judgements; its "yes" is right 98.5% of the time and its "no" 89.5%. At 80%: 76%, 98.1% and 86.1%.
- **Leakage sign-off:** clean. The exam was fixed by hash before training, labelled before any model read it, scored once, and played no part in the choice of size. The post hoc slices read the exam, so **it cannot serve as the exam of a
  follow-up.**
- **Verdict:** VOID, by the registered rule: the teacher was not fit by the limit set for it, so the run neither supports nor refutes the claim. **Would also not have been an ACCEPT with a fit teacher and these scores:** criteria 3 and 4 failed. What can be
  said as description only: every size scored 86 to 88%, steadily across seeds, and the n-gram regression came within about a point of most of them. The limit to attack next is the labels the students learn from and the wording of `dir`, not
  the size. Nothing here should go into the game as a judge that overrules the player.

## S4-E005 — S4: can a model small enough for a web page judge whether a written market judgement is complete? (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Asked for by the owner on 2027-01-01: whether a distilled small model could assess the player's own words in the owner's learning game, and "a" to the "true ledger" form as the
  first place to try. The SHA-256 of this pre-registration is written to the run record when training starts; the commit waits for the owner (rule 14).
- **Claim under test:** a character-level network of under 2 million parameters, trained only on sentences written and labelled by a local 12B model, judges short Chinese texts about as a much larger model does, and better than
  keyword rules. It judges whether a text is complete, never whether the view is right.
- **Why the answer is not obvious:** S4-E002 found that distillation helps when data is short, but on synthetic number series. Language from scratch is harder for a model this small, and keyword rules are already strong: they agree
  with the assistant on 93% of 140 judgements in the first screen set and 86% of 102 in the second.
- **The form:** a judgement ("say") and, optionally, what would change the player's mind ("change"). Probability and due date are separate fields, so the texts need not hold them. Four yes/no rules, worded in
  `s4_e005_screen.py`: `obj`, a nameable thing with a value or outcome one can look up; `dir`, what will happen to it; `settle`, two strangers would settle it the same way; `change`, a concrete, observable condition.
- **Teacher:** Gemma 4 12B (4-bit, local). Chosen over Qwen3.5 9B after a screen on 60 texts labelled by the assistant; the rules were reworded once after that screen, and on 42 further texts Gemma agreed with the assistant on 101 of
  102 judgements, Qwen on 90.
- **Practice data:** about 7,000 to 9,000 unique sentences written by the teacher (temperature 1, varied topic, kind and style), labelled by it with probabilities. 10% by text hash is validation. Exam and screen texts are removed from it.
- **Exam, fixed before training:** 100 new texts (70 say, 30 change; SHA-256 `bb2eaf03...71a0`), written by the assistant before any model or rule was run on them. **Claude Opus 5.6 labels them**
  (`s4_e005_judge.py`): fresh processes without tools, high effort, ten texts a call, the same rules and examples the teacher gets, no other model's answer. Two passes in different orders; where they differ or say "cannot
  say", the judgement is left out. Accuracy is the mean over the four rules. *Changed before training and before any exam label was used:* the plan was for the owner to label them; the owner asked for the latest
  Opus instead (2027-01-01), after one answer, which is not used.
- **Students:** bidirectional GRU (1 layer) and Transformer (2 layers), each at two widths (64, 160), three seeds, trained on the teacher's probabilities. The architecture and size with the lowest mean validation loss are chosen, and its best seed by validation is judged.
- **Baselines:** keyword rules (in the script, fixed now) and logistic regression on character 1- to 3-grams trained on the same labels (reported, not judged).
- **Criteria**, on the exam against Opus 5.6's labels:
  1. The teacher is fit: at least 90%. Otherwise VOID: the teacher does not apply the rules as the reference does.
  2. The student is good enough to try: at least 85%, and no rule below 75%. Refuted below 75%.
  3. It earns its place: at least 3 points above the keyword rules, with the 95% interval (bootstrap over texts) above 0. Refuted at 0 or less.
  4. Little is lost: at most 5 points below the teacher. Refuted beyond 15.
  5. It is small: at most 2,000,000 parameters.

  **Verdict rule:** VOID if 1 fails; ACCEPT if all pass; REJECT if 2 or 3 is refuted; otherwise MONITOR.
- **Known limits:** no person has checked the labels. The exam's author and its labeller are the same model (Opus 5.6), and teacher and labeller share rules and examples, so agreement says that the
  rules are applied alike, not that the owner would judge so. The exam's texts are the assistant's imitation of the owner's writing, not entries from the game, which were not read; 100 texts tell a 3-point difference from 0 only if the two rarely disagree. If the keyword
  rules win or tie, the game should use them.
- **Contamination label of the result:** clean (texts written for this experiment).
- **Not in scope:** whether a view is right, free-form feedback, judging knowledge answers, putting anything in the game.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`623049e0...f258`) was written to the run record when training started,
  2027-01-01T10:31:47Z. That record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e005_answer_judge.py` (SHA-256 `cd25748e...d760`), 7,956 practice sentences for training and 915 for validation, 12 students, all on this Mac. Opus 5.6's two passes agreed on 234 of 240
  judgements (20 short calls). All five criteria pass for the judged student, the larger GRU, seed 2: 506,884 parameters, about 2 MB, 0.5 MB at one byte each (not tested in that form).

  | Accuracy against Opus 5.6 | obj | dir | settle | change | Mean |
  |---|---|---|---|---|---|
  | Always the commoner answer | 79.7% | 87.0% | 61.2% | 62.1% | 72.5% |
  | Keyword rules | 84.1% | 65.2% | 65.7% | 79.3% | 73.6% |
  | Character n-grams with logistic regression | 91.3% | 85.5% | 68.7% | 79.3% | 81.2% |
  | **Judged student** | 91.3% | 91.3% | 79.1% | 82.8% | **86.1%** |
  | Mean of all 12 students | | | | | 82.7% |
  | Teacher, Gemma 4 12B | 95.7% | 85.5% | 86.6% | 96.6% | 91.1% |

  Criteria: teacher 91.1% (at least 90); student 86.1% (at least 85) with its weakest rule at 79.1% (at least 75); 12.6 points above the keyword rules (at least 3; 95% interval 5.0 to 20.0); 4.95 points below the teacher (at
  most 5; interval -0.1 to 10.1); under 2,000,000 parameters.
- **Failure analysis / slices** (post hoc, `s4_e005_posthoc.py`):
  - *The pass is partly luck.* The judged student is the only one of 12 at 85% or more; the range is 78.5 to 86.1%. Its two sisters, which differ in the random seed only and had nearly the same validation loss (0.2722 and 0.2744
    against 0.2717), score 78.5 and 82.8%. A new model trained this way should be expected near 83%.
  - *The keyword bar was low here.* The rules agreed with the assistant on 86 to 93% of the screen's judgements but score 73.6% on the exam, about what always giving the commoner answer scores. The n-gram baseline is the fairer bar, 4.9 points below
    the judged student and 1.5 below the average one.
  - *What students miss:* bare fragments about events ("鲍威尔提前卸任"), and names they have not met. The teacher's practice conditions mostly read "if X, I will Y", which the exam's do not.
  - *What the teacher misses:* events stated without "will" ("马士基上调全年盈利预期"), which it often does not count as a prediction: 10 of its 23 misses.
  - *Saying "not sure" helps:* where the judged student is at least 80% confident (81% of judgements) it is right 91.5% of the time.
- **Leakage sign-off:** clean. Exam and screen texts were removed from the practice data by exact match; model choice used validation only; the exam was scored once.
- **Verdict:** ACCEPT, by the registered rule, for that one model. A 2 MB network that has read fewer than 8,000 sentences applies these four rules clearly better than keywords and somewhat worse than its 12B teacher. **Not shown:** that the recipe gives 85%
  reliably (it mostly did not), that the model agrees with a person, or that it works on entries from the game. It should not go into the game yet.

## S4-E004 — S4: does the small forecaster use the regime it holds? Confirmation of S4-E003 on new models (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Chosen by the owner on 2027-01-01 ("a": do the confirmatory run). The SHA-256 of this pre-registration is written to the run record
  when the run starts; the commit waits for the owner (rule 14).
- **Claim under test:** a small Transformer trained only to forecast a regime-switching series makes its forecast from a few late-layer directions that carry the regime. Giving a base
  sequence the source's values in those directions alone gives it the source's forecast, and moving other directions does not.
- **Why it is run again:** S4-E003 ended in MONITOR because its random control missed a 10% limit on two of three models. A post hoc reading found the limit was about what random directions give through
  their overlap with V, and that random directions clear of V did nothing. That reading was made after the result, on the same models, so it needs new ones.
- **Sample and scope, fixed here before looking:** five new models of S4-E001's architecture and training settings (seeds 10 to 14), trained on new data: train 16,384 sequences (seed 31), validation 1,024 (32), probe
  set 1,024 (33), test 2,048 (34), pairs from 8,192 more (35). Pairs as in S4-E003: 1,000 for each ordered (a, b), same position, last values within 0.02, the oracle at least 0.95 sure.
- **Method:** as S4-E003 (U, V, the large-variance control and the share of the forecast gap closed are its functions, unchanged). Random controls, at L4 with 100 draws and at L3 with 10:
  - random 4-dimensional subspaces that avoid V;
  - the same, with each pair's movement scaled to the length of V's movement for that pair, so that it pushes as hard;
  - random 4-dimensional subspaces of the whole space, S4-E003's control, reported and not judged.
- **What was already known:** the limits for the new controls were set after running this script's measures on S4-E001's three models (`calibration.json`), which S4-E003 had already read. There the random subspaces clear
  of V closed -0.2 to -0.4% (95th percentile at most 1.0%); pushed as hard as V's swap they closed 26 to 36%, with 17 to 18% of V's effect. So criterion 3 asks for half of V, not for nothing: V does not hold everything
  the forecast reads, and scaling magnifies what is left. The five new models have not been trained. A smoke test on two throwaway two-epoch models, which close 15 to 18% of the gap and so hardly hold the
  regime, passed criteria 1, 2, 3, 4 and 7 and was refuted on 5 and 6. So **5 and 6 carry the claim about the regime**; the others say that the forecast runs through V.
- **Criteria** (each judged on each of the five models, at L4 unless said):
  1. Sufficient: V closes at least 70%. Refuted below 30%.
  2. Other directions, as they are: random subspaces clear of V close at most 5% on average and at most 10% at the 95th percentile. Refuted if the average is as much as V.
  3. Other directions, pushed as hard: they close at most half of what V closes, and their effect, mean KL(base || patched), is at most half of V's. Refuted if either is as much as V's.
  4. The rest is not enough: everything outside V, and its four directions of largest variance, each close at most 25%. Refuted if as much as V.
  5. Same regime, little change: V's effect on same-regime pairs is at most 10% of that on cross pairs. Refuted above 50%.
  6. The dynamics follow: the slope of the predicted mean on x_t is at least 0.6 toward R0 and at most -0.3 toward R1. Refuted if R0's is below 0.3 and R1's above 0.
  7. One block earlier: V at L3 closes at least 50%. Refuted below 20%.

  **Verdict rule:** VOID if any model closes less than 80% of the gap from AR(1) to the oracle Gaussian; ACCEPT if all seven pass on all five models; ACCEPT WITH SCOPE LIMIT if 1 to 6 do; REJECT if any of 1 to 6
  is refuted on three or more models; otherwise MONITOR.
- **Known limits of the design:** the process, architecture and training settings are S4-E001's, so this confirms across seeds and data, not across kinds of model. After L4 the forecast is a readout of two numbers: this says
  which directions are read, not how they are computed.
- **Contamination label of the result:** clean (synthetic data).
- **Not in scope:** paths between layers and heads; pretrained language models.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`49019924...5d09`) was written
  to the run record at the start, 2027-01-01T07:00:15Z. That record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e004_confirm_swaps.py` (SHA-256 `94fca70e...43a0`), five new models, about 26 minutes on the CPU. All seven criteria pass on all five models.

  | Criterion | Threshold | Seed 10 | 11 | 12 | 13 | 14 |
  |---|---|---|---|---|---|---|
  | Gap from AR(1) to the oracle Gaussian closed | at least 80% | 97.0% | 97.0% | 96.6% | 96.8% | 97.1% |
  | 1 V at L4, share of the forecast gap closed | at least 70% | 96.2% | 96.9% | 97.1% | 97.9% | 97.7% |
  | 2 Random subspaces clear of V, mean of 100 | at most 5% | -0.1% | -0.2% | -0.2% | -0.1% | -0.1% |
  | 2 The same, 95th percentile | at most 10% | 1.6% | 0.9% | 0.8% | 1.1% | 1.4% |
  | 3 The same pushed as hard as V: share closed | at most half of V's | 21.9% | 30.6% | 37.9% | 33.6% | 36.6% |
  | 3 The same pushed as hard: effect over V's | at most 50% | 18.7% | 21.5% | 16.5% | 18.7% | 17.1% |
  | 4 Everything outside V, or its largest directions: the larger | at most 25% | 0.2% | -0.9% | -0.1% | 1.5% | 1.8% |
  | 5 V's effect on same-regime pairs over cross pairs | at most 10% | 2.5% | 2.2% | 2.2% | 2.1% | 1.3% |
  | 6 Slope on x_t after the swap toward R0 (source: 0.84 to 0.85) | at least 0.6 | 0.73 | 0.76 | 0.79 | 0.81 | 0.75 |
  | 6 Slope on x_t after the swap toward R1 (source: -0.53 to -0.54) | at most -0.3 | -0.53 | -0.53 | -0.54 | -0.54 | -0.52 |
  | 7 V at L3, share closed | at least 50% | 92.1% | 87.7% | 82.6% | 82.4% | 80.8% |

- **Failure analysis / slices** (read after the result):
  - *S4-E003's control would have missed again.* Random subspaces of the whole space closed 11.1, 9.4, 9.5, 13.0 and 15.5% here, over the old 10% limit on three of five models.
  - *V is not the whole story.* Pushed as hard as V's swap, other directions close 22 to 38% of the gap on average, and up to 58% in the worst single draw. The differences left outside V hold a weak trace of what the
    forecast reads; at its natural size it does next to nothing.
  - *One block earlier the dynamics follow only in part,* as in S4-E003: after a V swap at L3 the slope toward R0 is 0.59 to 0.69, toward R1 -0.11 to 0.15 where the source has -0.53.
  - *S4-E001's two directions (U) again fall short:* 45 to 63% closed at L4, slopes toward R1 of the wrong sign (0.18 to 0.25).
- **Leakage sign-off:** clean. Synthetic data; training, validation, probe, test and pair sets use separate seeds, none used before; V comes from the probe set only. Regime labels define V and the pairs and never enter training.
- **Verdict:** ACCEPT. A small Transformer trained only to forecast not only holds the hidden regime but forecasts through it: four directions after its last block carry nearly all of the difference between regimes, the
  predicted dynamics follow them, and other directions at their natural size do nothing. This settles what S4-E001 and S4-E003 left open, for this process, architecture and training recipe. It does not show how the
  regime is computed, nor anything about pretrained language models.

## S4-E003 — S4: does the small forecaster use the regime it holds? Activation swaps between matched pairs (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Asked for by the owner on 2027-01-01 ("A 做完了，你再去把 B 也做"). The SHA-256 of this pre-registration is
  written to the run record when the run starts; the commit waits for the owner (rule 14).
- **Claim under test:** S4-E001's forecaster makes its forecast from a small set of late-layer directions that carry the regime, so giving a base
  sequence the source's values in those directions alone gives it the source's forecast.
- **Why the answer is not obvious:** in S4-E001 a class-mean swap moved the predicted spread but not the slope on the last value, and random directions
  were not inert. Either the model does not use the regime it holds, or the swap was a poor tool: it put every position at one average point and
  used directions that average over x_t, which cannot hold a product of regime and x_t.
- **What was already known:** S4-E001's results and its post hoc reading, which suggested the second account. The script was smoke-tested on
  throwaway two-epoch models and throwaway sequences; S4-E001's real models were not run with it.
- **Sample and scope, fixed here before looking:** S4-E001's three trained models, unchanged. 8,192 new sequences (seed 24). 1,000 pairs for each ordered (a, b),
  a = b included: same position (1-based 32 to 127), last values within 0.02, the oracle at least 0.95 sure of each sequence's regime. 6,000 cross-regime pairs and 3,000 same-regime pairs.
- **Method:** at one layer and the read position only, h' = h_base + P (h_source - h_base). The parts P, all estimated on S4-E001's probe-train set:
  - U: the span of the class means (2 dimensions), S4-E001's subspace;
  - V: the span of class-mean differences within 12 bins of x_t (top 4 directions, cells weighted by the root of their size), the main subspace;
  - everything outside V; the 4 directions of largest variance outside V; 10 random 4-dimensional subspaces; the whole activation.

  Measure: share closed = 1 - mean KL(source forecast || patched) / mean KL(source forecast || base forecast) on cross pairs. Size on same-regime pairs: mean KL(base || patched)
  over the same quantity on cross pairs. Layers L1 to L4; L4 and L3 are judged.
- **Criteria** (each judged on each of the three models):
  1. Sufficient: V at L4 closes at least 70%. Refuted below 30%.
  2. Specific: at L4 random subspaces close at most 10% on average and the large-variance control at most 25%. Refuted if either closes as much as V.
  3. The rest is not enough: everything outside V closes at most 30% at L4. Refuted if as much as V.
  4. Same regime, little change: V's effect on same-regime pairs is at most 10% of that on cross pairs. Refuted above 50%.
  5. The dynamics follow: after a V swap at L4 the slope of the predicted mean on x_t is at least 0.6 toward R0 (implied 0.9) and at most -0.3
     toward R1 (implied -0.6). Refuted if R0's is below 0.3 and R1's above 0.
  6. One block earlier: V at L3 closes at least 50%. Refuted below 20%.

  **Verdict rule:** ACCEPT if all six pass on all three models; ACCEPT WITH SCOPE LIMIT if 1 to 4 do; REJECT if 1 or 2 is refuted on two models; otherwise MONITOR.
- **Known limit of the design:** the forecast is a linear readout of two numbers after L4, so a good result there says which directions are read,
  not how they are computed. Criteria 4 to 6 carry the more demanding part.
- **Contamination label of the result:** clean (synthetic data).
- **Not in scope:** paths between layers and heads; pretrained language models.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`9517964e...e09d`) was written
  to the run record at the start, 2027-01-01T05:35:15Z. That record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e003_interchange.py` (SHA-256 `decf8267...3dd8`), ten minutes on the CPU. Five of six criteria pass on all
  three models; criterion 2 passes on one model and misses its limit on two. No criterion is refuted on any model.

  | Criterion | Threshold | Model 0 | Model 1 | Model 2 | |
  |---|---|---|---|---|---|
  | 1 V at L4, share of the forecast gap closed | at least 70% | 95.1% | 97.0% | 97.4% | pass |
  | 2 Random subspaces, mean of 10 | at most 10% | 13.0% | 9.2% | 18.7% | **fail on two** |
  | 2 Large-variance directions outside V | at most 25% | -0.2% | -1.9% | -1.6% | pass |
  | 3 Everything outside V | at most 30% | -3.6% | -5.9% | -5.3% | pass |
  | 4 Effect on same-regime pairs over cross pairs | at most 10% | 2.0% | 2.0% | 1.5% | pass |
  | 5 Slope on x_t after the swap toward R0 (source forecasts: 0.85) | at least 0.6 | 0.69 | 0.76 | 0.76 | pass |
  | 5 Slope on x_t after the swap toward R1 (source forecasts: -0.53) | at most -0.3 | -0.49 | -0.50 | -0.54 | pass |
  | 6 V at L3, share closed | at least 50% | 83.8% | 88.3% | 87.6% | pass |

  By layer, three models: V closes 17 to 22% at L1, 44 to 61% at L2, 84 to 88% at L3 and 95 to 97% at L4; the whole activation closes 16 to 21%, 45 to 56%, 85 to 89% and 100%.
  S4-E001's subspace U, moved pair by pair, closes 54 to 66% at L4, and leaves the slopes wrong (0.11 to 0.18 toward R0, 0.11 to 0.31 toward R1).
- **Failure analysis / slices:**
  - *Why the random control missed* (post hoc and exploratory, `s4_e003_posthoc.py`, decided after the result). With 100 random subspaces in place of 10 the mean is 11.4, 10.7 and 7.4%, and single draws range widely
    (5th to 95th percentile about -25 to 47%). So the limit sat at about what random directions give, and a mean of ten could fall on either side of it: a badly set limit. Random subspaces made to avoid V
    close -0.2 to -0.5% on average and never more than 1.9%. What random directions move, they move through their overlap with V.
  - *S4-E001's failed slopes.* With four directions that keep the product of regime and x_t, moved between matched pairs, the slopes follow at L4. Two things changed at once (the directions and the pairwise swap),
    but U moved pair by pair still fails, so the choice of directions matters.
  - *One block earlier the dynamics follow only in part.* After a V swap at L3 the slope toward R0 is 0.65 to 0.68, but toward R1 it is 0.02 to 0.11 where the source has -0.53. Most of
    the forecast gap closes at L3, not all of the dynamics.
  - *The large-variance control is a mild one at L4,* where V itself holds 80 to 86% of the variance.
- **Leakage sign-off:** clean. Synthetic data; the pairs come from new sequences; the subspaces were estimated on S4-E001's probe-train set only. Regime labels define V and the pairs, as registered.
- **Verdict:** MONITOR, by the registered rule: criterion 2 had to pass on all three models for either form of ACCEPT. The evidence points to the forecaster using the
  regime it holds: four late-layer directions carry nearly all of the forecast, the other sixty carry none of it, and the dynamics follow. The specificity control as registered was not met, and the post hoc
  explanation does not replace it; a confirmatory run would register random subspaces outside V on newly trained models. At L4 the forecast is a readout of two numbers, so this says which directions
  are read, not how they are computed.

## S4-E002 — S4: can a small Transformer be distilled into smaller models of another architecture? (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. The owner asked on 2027-01-01 whether a good Transformer can be distilled into a small model of another structure, with few parameters and little
  memory, and chose this experiment ("嗯，追", read as yes; confirmed by "A 做完了，你再去把 B 也做"). The SHA-256 of this pre-registration is written to
  the run record when the run starts; the commit waits for the owner (rule 14).
- **Claim under test:** what a small student can hold depends on its architecture and the task, and distillation from a Transformer helps students of other
  architectures too. In particular: (i) recurrent students track a hidden state at least as well as a Transformer of the same size; (ii) they look things up in
  context worse; (iii) the teacher's soft forecasts help them when data is short.
- **Why the answer is not obvious:** published conversions of language models mostly keep the teacher's size, and the work read for this experiment had no case that changed the
  architecture, shrank the model a lot and compared it with a Transformer of the same small size. One study found that distilling Transformers into LSTMs lowered accuracy (arXiv 2006.00555).
- **Sample and scope, fixed here before looking:**
  - **Regime task:** S4-E001's process, sequences of 128. Score: share of the NLL gap closed from pooled AR(1) to the oracle Gaussian.
  - **Recall task:** 16 distinct keys of 32, each followed by one of 16 values, then each key asked once in a new order. Score: accuracy of the value (chance 6.25%).
  - **Data:** new sets for students: train 16,384 (seed 11), validation 1,024 (12), test 2,048 (14); recall uses these seeds plus 100. "Small" is the first 512 training sequences.
  - **Teachers:** for regime, S4-E001's three models (208,514 parameters, trained on other sequences). For recall, a Transformer of 4 layers and width 64 (204,176 parameters), three seeds,
    trained on the full recall set. So on small data a teacher has seen more than its student.
  - **Students:** 2 layers each, width set to come closest to 50,000, 12,500 or 3,000 parameters (1/4, 1/16, 1/67 of the teacher): a Transformer with fixed sinusoidal positions; a GRU;
    and a Mamba-style selective linear recurrence written here (gate, convolution of 4, diagonal state of 4 per channel with an input-set decay). It is not the published Mamba.
- **Method:** 2,560 steps of AdamW, batch 128, checkpoint by validation loss. The learning rate for each task, architecture and size is chosen from 0.001, 0.003 and 0.01 on validation (seed 99, full data, alone) and
  used for all its runs. Alone: the true targets. Distilled: half true targets, half KL to the teacher's forecast on the same sequences (temperature 2 in recall). Three seeds; student seed s learns from teacher s. 216 students.
  Also reported: numbers carried from step to step, the memory that attention's cache or a recurrent state needs.
- **What the pilot showed** (separate data, seeds 911 to 914, learning rate 0.003, one seed, full data, alone; run to check that the tasks can be learnt and how long they take): the recall teacher reached 100%. At 50,000 and 3,000 parameters, regime: Transformer 97.0%
    and 84.5%, GRU 99.4% and 98.1%, Mamba-style 98.7% and 97.4%. Recall: Transformer 100% and 19.9%, GRU 31.6% and 10.4%, Mamba-style 62.3% and 16.0%. So criteria 2 and 3 are close to
    forecasts of a repeat on new data with tuned learning rates; criteria 4 and 5 (no student was distilled) were not seen. After the pilot only the width rule changed (odd widths allowed for the recurrent students).
- **Criteria** (means over three seeds):
  1. Teachers are good: every regime teacher closes at least 95% of the gap and every recall teacher has at least 95% accuracy. Otherwise the result is void.
  2. State tracking: at 3,000 parameters, full data, alone, the better recurrent student beats the Transformer by at least 2 points. Refuted at -2 or lower.
  3. Recall: on full data, alone, averaged over the three sizes, the Transformer beats the better recurrent student by at least 10 points. Refuted below 2.
  4. Distillation crosses architectures: on the regime task with small data, averaged over sizes, it raises both the GRU and the Mamba-style student by at least 2 points, and on every
     seed. Refuted if neither rises on average.
  5. Small and close: at 12,500 parameters, regime, full data, the better distilled recurrent student is within 3 points of the teachers. Refuted beyond 10.

  **Verdict rule:** ACCEPT if 1 to 5 pass; ACCEPT WITH SCOPE LIMIT if 1 and three others pass; REJECT if two or more of 2 to 5 are refuted; otherwise MONITOR.
- **Contamination label of the result:** clean (synthetic data).
- **Not in scope:** language, pretrained models, matching of hidden states, hybrid students, real memory or speed on a device.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256 (`32f10817...1e65`) was written
  to the run record at the start, 2027-01-01T02:09:16Z. That record is this machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e002_cross_arch_distill.py` (SHA-256 `9e43ca4b...5e5f`), 3 recall teachers, 54 tuning runs and 216 students, all
  completed, about three and a half hours on the CPU. All five criteria pass.

  | Criterion | Threshold | Value | |
  |---|---|---|---|
  | 1 Teachers: regime gap closed; recall accuracy | at least 95% each | 97.0, 97.1, 97.4%; 100% three times | pass |
  | 2 Regime, 3,000 parameters, full data, alone: better recurrent minus Transformer, points | at least 2 | 3.4 | pass |
  | 3 Recall, full data, alone, mean of sizes: Transformer minus better recurrent, points | at least 10 | 14.4 (by seed 24.1, 12.2, 7.0) | pass |
  | 4 Regime, small data: gain from distillation by seed, points | at least 2, each seed above 0 | GRU 2.8, 3.8, 2.4; Mamba-style 5.4, 5.3, 7.6 | pass |
  | 5 Regime, 12,500 parameters, full data: teachers minus better distilled recurrent, points | at most 3 | -1.9 (student ahead) | pass |

  Scores in percent, alone / distilled, mean of three seeds. Regime: share of the gap closed. Recall: accuracy, chance 6.25%.

  | Task, data | Parameters | Transformer | GRU | Mamba-style |
  |---|---|---|---|---|
  | Regime, full | 50,000 | 97.9 / 98.0 | 99.3 / 99.1 | 98.8 / 98.9 |
  | Regime, full | 12,500 | 97.3 / 97.4 | 99.3 / 99.1 | 98.9 / 98.8 |
  | Regime, full | 3,000 | 95.3 / 95.8 | 98.7 / 98.6 | 98.2 / 98.2 |
  | Regime, small | 50,000 | 76.5 / 88.2 | 94.2 / 97.2 | 86.7 / 94.8 |
  | Regime, small | 12,500 | 77.8 / 91.2 | 93.7 / 97.0 | 88.7 / 95.3 |
  | Regime, small | 3,000 | 83.4 / 93.8 | 95.0 / 97.6 | 92.5 / 96.1 |
  | Recall, full | 50,000 | 100.0 / 100.0 | 31.5 / 31.5 | 71.6 / 66.8 |
  | Recall, full | 12,500 | 53.2 / 52.6 | 26.2 / 28.0 | 38.9 / 35.4 |
  | Recall, full | 3,000 | 22.8 / 22.7 | 13.7 / 15.4 | 22.1 / 19.1 |
  | Recall, small | 50,000 | 99.9 / 100.0 | 6.3 / 6.6 | 7.5 / 7.4 |
  | Recall, small | 12,500 | 13.5 / 13.7 | 6.7 / 6.9 | 6.9 / 7.1 |
  | Recall, small | 3,000 | 10.3 / 9.5 | 6.3 / 6.8 | 6.9 / 6.9 |

  Numbers held from step to step at about 12,500 parameters on the regime task (by count, not measured on a device): GRU 64, Mamba-style 756, Transformer 11,264 for 128 positions.
- **Failure analysis / slices** (read after the result):
  - *With enough data the teacher added nothing.* On full data distillation moved each regime setting by 0.5 points or less on average, and the GRU slightly down. Criterion 5 would
    pass without a teacher: the GRU trained alone reaches 99.3% at 12,500 parameters, above its teachers' 97.2%. It shows that a small recurrent model suffices, not that distillation made it so.
  - *Distillation did not carry recall.* No recurrent student gained reliably on recall, with either amount of data; the Mamba-style student was lower with it at all three sizes on full data.
  - *On small data the gain was largest for the Transformer student* (11.9 points on average, Mamba-style 6.1, GRU 3.0), so it is not special to crossing architectures. The teachers had seen 32 times as much
    data, and no control separates what they know from the smoothing that soft targets give.
  - *Criterion 3 leans on the largest size.* The Transformer's lead over the Mamba-style student is 28.4 points at 50,000 parameters, 14.3 at 12,500 and 0.7 at 3,000. At 12,500 one Transformer seed
    solved the task (100%) and two did not (28.8 and 30.8%), below the Mamba-style student's 37.9 to 39.5%. One of the three seed margins is under 10 points.
  - *The recall scores are not ceilings.* The chosen learning rate was the grid's largest (0.01) for 17 of the 18 settings, and on full data most recall students had their best checkpoint at or next to the last step. They say what 2,560 steps
    give, not what each architecture can hold.
- **Leakage sign-off:** clean. Synthetic data; students' training, validation and test sets use separate seeds, apart from the teachers' sets in regime; learning rates and checkpoints were chosen
  on validation only. In recall the teacher and its students share the training set, as registered.
- **Verdict:** ACCEPT, by the registered rule. On these toy tasks, what a small model holds depends on its structure and the task: recurrent models track a
  hidden state at least as well as a Transformer of the same size, and with a far smaller memory; at 50,000 parameters the Transformer looks things up much better. A Transformer's forecasts help students of
  other structures when data is short. **Not shown:** that distillation helps when data is plentiful, that it can give a recurrent model recall, or that the recall ordering holds
  at small sizes or under longer training. Two synthetic tasks and a home-made Mamba-style block; nothing here is about language models.

## S4-E001 — S4 first experiment: does a small Transformer trained only to forecast hold the hidden regime, linearly, and use it? (2027-01-01)

### PRE-REGISTRATION
- **Status:** not yet run. Written before the run. Rule 14 leaves the commit to the owner, so the
  SHA-256 of this entry's text as first saved is recorded in the run record before any model is
  trained.
- **Claim under test:** a causal Transformer trained only to predict the next observation of a
  hidden-regime series, never shown a regime label, comes to hold the current regime in its
  activations. That representation is (i) linearly readable, (ii) better than raw-feature and PCA
  baselines and an untrained network of the same shape, and (iii) used: moving activations along
  the regime directions moves the forecast toward what that regime implies.
- **Why the answer is not obvious:** a forecaster can be good without a discrete regime variable,
  for example by tracking recent variance and autocorrelation. Probes find information in random
  features too. A direction that decodes a variable need not be the one the network reads.
- **Sample and scope, fixed here before looking:**
  - **Process.** Three regimes with a sticky Markov chain: stay 0.97, switch to each other regime
    0.015, uniform start. Within regime k, x_t = mu_k + phi_k (x_{t-1} - mu_k) + sigma_k e_t,
    e_t ~ N(0, 1), with x carried across switches. Regime parameters (mu, phi, sigma):
    - R0: (0, 0.9, 0.3), calm and persistent.
    - R1: (0, -0.6, 0.6), choppy and mean-reverting.
    - R2: (0.8, 0.2, 1.2), volatile with drift.
    x_1 is drawn from regime z_1's stationary law. R0 and R1 share a mean and have similar spread,
    so telling them apart needs the sign of the autocorrelation, which no linear function of the
    raw window computes.
  - **Sequences** of length 128, generated with separate seeds:
    - train: 16,384 sequences (seed 1);
    - validation, for checkpoint choice: 1,024 (seed 2);
    - probe-train: 1,024 (seed 3);
    - test: 2,048 (seed 4).
    No sequence is in two sets.
  - **Probe rows:** positions t = 32 to 127, so every row has a 32-step window. Probe-train uses 40
    positions drawn at random per sequence; test uses every position. The label is z_t, the regime
    under which x_t was drawn.
- **Method:**
  - **Model.** Input Linear(1, 64) plus a learned position embedding; 4 pre-LayerNorm blocks, each
    with 4 heads and an MLP of 256 with GELU; a final LayerNorm; a head giving the mean and log
    standard deviation of x_{t+1}.
    - Loss: Gaussian negative log-likelihood (NLL) of x_{t+1} given x_{1..t}.
    - Optimiser: AdamW, learning rate 1e-3 with cosine decay, weight decay 0.01, batch 128,
      20 epochs. The checkpoint with the best validation NLL is kept.
    - PyTorch on the CPU, not MLX (rule 16).
    - Model seeds: 0 is primary; 1 and 2 are replication.
    The model is then frozen.
  - **Activations:** L0 (embedding plus position), L1 to L4 (after each block) and Lf (after the
    final norm), at every position.
  - **Probes.** Multinomial logistic regression on standardised features. L2 strength is chosen
    from {0.01, 0.1, 1, 10} on a split of the probe-train sequences (80/20 by sequence), then the
    probe is refit on all of probe-train. It is scored once on test. Measures: accuracy,
    balanced accuracy and cross-entropy.
  - **References**, each fit on the same probe-train rows and scored on the same test rows:
    1. Raw current value x_t.
    2. Raw window x_{t-31..t}.
    3. Raw window plus squares and lag-1 products, a strong hand-made baseline that can compute
       local variance and autocovariance.
    4. PCA of (2) to 8 components; PCA of (3) to 8 components.
    5. PCA of each layer's activations to 8 components.
    6. The same architecture untrained (same seed's initialisation), every layer.
    7. The oracle: the exact forward filter P(z_t | x_{1..t}), whose MAP accuracy and
       cross-entropy are the ceiling for any causal representation.
  - **Forecast references on test:**
    - pooled AR(1) with Gaussian noise, fit on train;
    - the oracle predictive mixture;
    - the oracle moment-matched Gaussian, the ceiling for a Gaussian-output model.
  - **Layer for interventions:** L* is the layer among L1 to L4 with the lowest probe
    cross-entropy on the probe-train 20% split. It is chosen before test is scored.
  - **Regime subspace U** at L*: the orthonormal basis of the span of the class means minus the
    overall mean, from probe-train (2 dimensions).
  - **Swap to regime b** at every position of a test sequence: h' = h + U U^T (mu_b - h). The rest
    of the network runs as is.
    - Eligible positions: t = 32 to 126, where the true regime a differs from b and the oracle gives
      a at least 0.9.
    - Measured there: the shift in predicted log sd and mean, as the share of the gap closed toward
      regime b's counterfactual forecast (mean mu_b + phi_b (x_t - mu_b), log sd log sigma_b). The
      mean's share is counted only where that gap exceeds 0.2.
  - **Controls:**
    - (a) a random direction added with the same norm as the swap's displacement, position by
      position;
    - (b) a swap in a random 2-dimensional subspace;
    - (c) for necessity, mean-ablation of U (h' = h + U U^T (m - h)) against 10 random
      2-dimensional subspaces ablated the same way.
    - Random draws use seed 0.
- **Criteria** (model seed 0; data and random seeds as above):
  1. **Learned the task.** On test, the model's NLL closes at least 80% of the gap from pooled
     AR(1) to the oracle moment-matched Gaussian. Refuted below 50%.
  2. **Linearly decodable.** The best layer's probe accuracy (L1 to Lf) on test is within 5
     points of the oracle MAP accuracy. Refuted if more than 15 points below it.
  3. **More than the input gives.** The best layer's probe accuracy beats the raw-window probe (2)
     by at least 10 points and the untrained network's best layer by at least 5 points. Refuted if
     it beats either by less than 2 points. The gap to the hand-made baseline (3) is reported
     without a threshold.
  4. **In the dominant directions.** The 8-component PCA probe at L* keeps at least 80% of the
     full probe's accuracy above the majority-class rate. Refuted below 50%.
  5. **Used, sufficiency.** The regime swap at L* closes a median of at least 50% of the log-sd
     gap, pooled over the six (a, b) pairs, while control (a) closes a median absolute share of at
     most 10%. Refuted if the swap's median is below 20%.
  6. **Used, necessity.** Mean-ablating U at L* raises test NLL by at least 5 times the mean rise
     from the 10 random subspaces. Refuted below 2 times.

  **Verdict rule:**
  - ACCEPT if all six pass on seed 0, and criteria 2, 3 and 5 also pass on at least one of seeds 1
    and 2.
  - ACCEPT WITH SCOPE LIMIT if criteria 1 to 3 pass and 5 or 6 does not.
  - REJECT if criterion 2 or 3 is refuted.
- **Contamination label of the result:** clean (synthetic data, no text, no pretrained model).
- **Not in scope:**
  - regimes out of distribution (other stay probabilities or parameters);
  - more or fewer regimes than 3;
  - nonlinear probes;
  - pretrained language models.
  Each is a candidate follow-up.

### VERDICT
- **Pre-registration commit:** none before the run: rule 14 leaves commits to the owner. The entry's SHA-256
  (`f79715d7...e8927`) was written to the run record at the start, 2027-01-01T00:28:02Z. That record is this
  machine's own and no outside time stamp.
- **Result:** run 2027-01-01, `s4_e001_regime_probe.py` (SHA-256 `81fe21cb...c134`), three model seeds, about
  three minutes of training each on the CPU. Five of six criteria pass on every seed; criterion 5 fails on every seed.

  | Criterion | Threshold | Seed 0 | Seed 1 | Seed 2 | |
  |---|---|---|---|---|---|
  | 1 Gap from AR(1) to the oracle Gaussian closed | at least 80% | 97.0% | 97.2% | 97.3% | pass |
  | 2 Best probe minus oracle accuracy, points | at least -5 | -1.4 | -1.2 | -1.1 | pass |
  | 3 Best probe minus raw window, points | at least 10 | 40.8 | 40.9 | 41.0 | pass |
  | 3 Best probe minus untrained network, points | at least 5 | 31.8 | 31.5 | 32.8 | pass |
  | 4 Share kept by 8 principal components | at least 80% | 99.2% | 99.7% | 99.8% | pass |
  | 5 Swap: log-sd gap closed, median | at least 50% | 86.0% | 86.9% | 86.0% | pass |
  | 5 Random direction of the same norm, median absolute | at most 10% | 42.5% | 33.7% | 28.0% | **fail** |
  | 6 Ablation of U over random subspaces, NLL rise | at least 5 times | 48.5 | 31.6 | 62.1 | pass |

  Regime accuracy on the 2,048 test sequences (chance 34.1%): x_t 45.2%; raw window 49.1%; its PCA-8 48.8%;
  window with squares and lag-1 products 86.5%, its PCA-8 61.0%; untrained network's best layer 57.3 to 58.6%; trained network,
  mean of three seeds, L0 45.1%, L1 65.7%, L2 81.1%, L3 86.8%, L4 90.0%, Lf 90.1%; oracle 91.3%. The lead over the
  hand-made features is 3.5 to 3.7 points (seed 0: 95% interval 3.3 to 3.7, resampling sequences). NLL: AR(1) 1.386,
  model 1.094 to 1.095, oracle Gaussian 1.086, oracle mixture 1.025. L* was L4 on every seed.
- **Failure analysis / slices** (post hoc and exploratory, `s4_e001_posthoc.py`, read after the result):
  - *The swap moves the spread, not the dynamics.* After a swap at L4 the predicted mean's slope on x_t is 0.03 to
    0.09 for R0 (the regime implies 0.9) and 0.29 to 0.38 for R1 (implies -0.6, the wrong sign). Without a swap the model's own slopes
    are right: 0.84 to 0.85 in R0 and -0.53 in R1. Only R2, whose mean is mostly a level, is followed (slope 0.13 to 0.20, implied 0.2; level 0.74 to
    0.77, implied 0.64). At L3 the slopes do not follow either. A likely reading, not tested: by then the product of regime and x_t is
    already computed, so a constant shift cannot redo it.
  - *Random directions are not inert at L4.* One block from the output, single random directions of the swap's norm close
    between -0.33 and 0.99 of the gap, also when kept orthogonal to U, and the spread between directions is wide. At L3 they
    close less (median absolute 11 to 18% in the registered run) while the swap closes 67 to 72%; that contrast is clearer, but L3 was not the registered layer.
  - *Necessity is weaker against a harder control.* Random subspaces hold little variance. Ablating the two
    directions of largest variance outside U costs 0.03, 0.23 and 0.20 nats against 0.38, 0.48 and 0.40 for U: 14, 2.1 and 2.0 times.
    Ablating U also costs more than having no regime information at all (the whole gap from AR(1) to the model is 0.29), so part of the
    rise is damage from unusual activations. At L3, U also carries x_t itself (R^2 0.61 to 0.66).
- **Leakage sign-off:** clean. Synthetic data; the four sets use separate seeds; regimes never enter the forecaster's loss; L*, the
  probes' C and the class means come from probe-train only. "Best layer" is picked on test accuracy, as registered, but L4 and Lf differ by at most 0.05 points.
- **Verdict:** ACCEPT WITH SCOPE LIMIT. A small Transformer trained only to forecast holds the hidden regime
  in its late layers, linearly and close to the oracle's ceiling. That these directions are what the forecast specifically uses is **not
  established**: the class-mean swap steers the predicted spread, fails to steer the autoregressive dynamics, and failed its specificity control.
  One process, one architecture and three regimes; nothing here is about pretrained language models.

## S3-E027 (EXP-0116) — S3 Experiment 03, second confirmatory test: learning where only outcomes teach, a note that carries it, and an account that names it (2026-12-11)

### PRE-REGISTRATION
- **Status:** frozen by the owner, 2026-12-11: "好的", in answer to whether to freeze EXP-0116 and start
  its 1,296 calls, asked after the review below. Written the same day at the owner's request ("好的",
  in answer to whether to write out this test's pre-registration and show it first), after EXP-0115
  (S3 plan v1.9, §8, "Experiment 03, second confirmatory test", and §16, decision 14). Not run at this
  commit: the entry is committed and pushed with the script and the modules it stands on, and only
  then is the first call made. The script checks this and refuses to prepare a call otherwise.
- **Claim under test:** in an invented universe where what a source's listing is worth depends on its
  type, and only how past cases ended can show how, Claude Opus 5.5 (1) learns the lesson at inference
  time from 20 solved cases, and from how they ended; (2) can write it down as a short note that helps
  a fresh call on new questions; (3) names in the ledger of each answer the lesson the answer used, and
  gives the answer its ledger gives; and (4) keeps in the note most of what the cases teach, but not
  all. (1) to (3) are tested in each of three strata, new draws, finance stories and the lesson turned
  round, none of them used in development; (4) once, over the three.
- **Why the answer is not obvious:**
  - EXP-0110 showed learning from cases in EXP-0101's universe, where a past case's record taught the
    lesson even without its outcome (EXP-0111). Here a case without its outcome cannot tell the types
    apart, by construction (EXP-0113).
  - With no experience the model does what code with no past case does: it leaves each type's number
    open, and 98% of the face reader's loss stays (EXP-0114).
  - The evidence that it learns from outcomes here is one probe (EXP-0115): 54 development items, 27
    pools, the four development stories and one direction of the lesson. Its registered rules were
    about the loop; the contrasts claimed below were read off its answers, and none was tested there.
  - The account: in EXP-0115 the ledgers named zelk's number above morv's after the cases in 52 of 54
    items. With the names exchanged, a model that leans towards one of the two invented words, or
    names a lesson without reading the outcomes, would show it.
  - Finance stories bring in what the model expects of real companies and statistics.
- **Sample and scope, fixed here before looking:**
  - *Universe* (EXP-0113). Every source is listed with two rates at which it reports yes, one for cases
    that end in the event and one for those that do not, and is of one of two types named by invented
    words. Over all cases a source reports yes as often as its listing implies. Its two real rates are
    the listed distance apart times a number that depends on its type alone and that no item states:
    2 for zelk and 0 for morv in `O2` (a morv report says nothing), the other way round in `O2r`. The
    texts say that each type's number lies between 0 and 2.2. An item has 4, 5 or 6 sources, the two
    types in equal numbers or one apart; a past case has two, one of each type. The reference for every
    item is the exact posterior under its own universe.
  - *Three strata of 54 items,* one per cell of three sizes and 18 replicates: **seeds**, new draws of
    `O2` in the four development stories; **finance**, new draws of `O2` in the two finance stories,
    corporate and macro (macro as EXP-0110 corrected it); **reversed**, new draws of `O2r` in the
    development stories.
  - *Pools.* Every item has a pool of its own: 20 past cases with how they ended, from its stratum's
    universe and in its stratum's stories; and the same 20 with every outcome turned. With one item a
    pool, the item is the unit of every test.
  - *Draws.* Items 20261601 (seeds), 20261602 (finance), 20261603 (reversed); pools 20261611, 20261612,
    20261613 in the same order. The finance story of an item or a past case comes from a generator keyed
    by "exp0116" and its id. None of these draws has been rendered. The self-test used others (2026993x
    and 2026994x), which no model has seen.
  - *What this spends.* The reversed universe `O2r`, held out since EXP-0113, stops being held out. The
    finance stories were spent by EXP-0110 in another universe; no model has seen them in this one.
    Families F5, F6 and F7 stay held out.
- **Method and baseline:**
  - *Arms,* one sample an item, every item asked for EXP-0114's ledger: the prior; a line `NUMBER ZELK`
    and a line `NUMBER MORV`, the number taken for each type or NONE; a line of evidence for each source
    or group of sources; the probability. **D** no experience; **S** the universe stated; **E** the
    item's 20 past cases; **X** the same cases with every outcome turned; **G** the model's note on E's
    cases, and no case; **GX** its note on X's cases.
  - *Baselines.* D; the controls X and GX; S as the ceiling; the face reader; code that learns from the
    same cases (EXP-0113's E-code), and the same code given X's.
  - *Calls, 1,296.* Write stage, 324: on each of the 162 pools, true and turned, EXP-0115's plain request
    for notes, unchanged (at most 120 words naming no case, place or source, then a `TYPES` line: ZELK,
    MORV or SAME), pool j of each stratum in turn. Items stage, 972: the 162 items in the six arms, an
    item's arms next to one another and the strata in turn, so that nothing that changes over the days
    of the run can pass for a difference between arms or strata. The run takes the calls in this order,
    and not by id, which would put the strata one after another.
  - *Transport.* Claude Opus 5.5 through the subscription, headless, one fresh process a call, no tool,
    `--effort medium` on the command line (EXP-0088's call). The CLI's version is logged at every start.
    A reply without its canary or with a tool used is asked again, up to three times; after four such
    replies an item counts as unreadable and a note as empty. A reply that any other model served is set
    aside unread and stops the run; the next run asks again. The run keeps the registration it was
    prepared under and cannot be moved to a later one.
  - *Reading.* EXP-0114's reader for items, with its reference reader set to the item's own universe;
    EXP-0115's for notes. An answer without a readable probability scores 0.5 and is counted. A ledger
    is **sound** when it gives every line in the form asked, with a number from 0 to 2.2 on both NUMBER
    lines, and its answer is within 0.02 in log-odds both of what those numbers give and of what its own
    lines give (EXP-0114's class). A NUMBER line with NONE, or with a number written otherwise ("2x"), is
    not sound; in EXP-0115, 375 of 378 answers after experience were what their numbers give.
  - *Form checks,* for form only: the write stage stands if all 12 replies on the first two pools of
    each stratum, true and turned, have both lines (in EXP-0115 all 162 notes did, 27 of them after
    turned outcomes); the items stage if, of the 18 replies on the first item of each stratum in every
    arm, at least 17 give a probability that can be read and at least 11 of the 12 under D, S, E and G
    give the ledger in full. The ledgers under X and GX are read for no criterion: X was never asked in
    development, and after turned outcomes a ledger may name a number below zero, which the reader does
    not take. The script makes no other call of a stage before its check stands. If one fails, nothing
    is scored, and the repair is a new script with new draws and a registration of its own.
  - *One look.* Beyond the form checks nobody reads a reply before all 1,296 calls have theirs (code
    copies the notes into the prompts of G and GX), and nothing is scored before then. The score is run
    once, and the script refuses a second; before it computes anything it checks this registration and
    the sources again, and every call on file against the prompt rebuilt from the code. Any departure
    from this text is written here, with its reason, before the score.
- **Criteria.** The measure is the absolute log-odds error against the reference (probabilities clipped
  at 0.001 and 0.999), as the paired difference between two arms on the same items. Every item has its
  own pool and notes, so **the item is the unit**. P-values are two-sided, from 100,000 drawn sign
  changes (seed 0); intervals are 95%, from Student's t with 53 or 161 degrees of freedom.
  1. **H3.5, it learns from how past cases ended.** In each stratum, E less D and E less X are below zero
     (EXP-0115: E less D -0.694; X was not asked there, and code loses 0.90 when the outcomes are turned).
  2. **H3.6, a note it writes carries the lesson.** In each stratum, G less D and G less GX are below zero
     (EXP-0115: -0.519 after a plain read; -1.058 against its note after the loop on turned outcomes).
     For H3.5 and H3.6, Holm's correction at 0.05 covers the four contrasts of a stratum, and each
     hypothesis needs both of its contrasts, with the signs given here.
  3. **H3.7, its account names what it learned.** In each stratum, under E at least 41 of the 54 ledgers
     are sound and name the stratum's informative type (zelk; morv in reversed) with a larger number
     than its void type, and so do at least 41 under G (EXP-0115: 52 and 51 of 54). A past case without
     its outcome cannot tell the types apart, and with no case the model names no number (EXP-0114): an
     order named the right way round in all three strata can only have come from how the cases ended.
     What the ledgers name under X and GX has no criterion: the texts' numbers run from 0 to 2.2, and
     no number in that range describes a type that reports the wrong way round (after turned outcomes
     the probe's notes led to zelk 0 and morv 0.6).
  4. **H3.8, a note keeps most of the lesson, not all.** Once, over the 162 items: G less E is above zero,
     and G less the mean of D and E is below zero, each with p at most 0.05 (EXP-0115: +0.174 [+0.010,
     +0.339] by its 27 pools, and -0.173). This is a claim about the average of the three strata: one
     stratum where the notes fail could carry it, so it is reported with each stratum's own differences
     and worded by them.

  Anything else is "not supported" and is reported with its interval. That learning, a written lesson or
  the account generalises is said only if its hypothesis holds in all three strata; a stratum that fails
  is reported as a failure there and not averaged away. A failure in **seeds** means that the probe's
  result did not repeat. A failure in **reversed** alone has two readings. The model may learn one way
  round better than the other. Or it may prefer zelk whenever the cases do not go against it, and have
  learned nothing from outcomes in the other strata either: replies built that way meet H3.5 to H3.7
  in seeds and finance and fail all three in reversed (self-test). The ledgers under E in the reversed
  stratum tell the two apart, without a criterion: under the first, most of those that name an order
  name morv above zelk; under the second, zelk above morv.
- **Reported without a criterion:** S less D, X less D and GX less D; E, X and G against code given the
  same cases (EXP-0115: the cases less code -0.165 [-0.335, +0.006]); for each arm the share of the face
  reader's loss it removes and how far it moves the answers from D's; the numbers the ledgers name, by
  type, arm and stratum, with how many name NONE, how many name each type above the other, and how
  many cannot be read; the notes' `TYPES` lines, length, and how many give counts; each pool's log
  Bayes factor that the types differ, and the probability that the informative type has the larger
  number; every contrast pooled over the 162 items; tokens by arm.
- **Size and cost.** From EXP-0115's answers and EXP-0114's on the same 54 development items, each item's
  difference taken for one unit here, since it carries both its pool's share and its own (`size`, 3,000
  simulations, `s3/exp0116/size.json`). At the probe's effects H3.5 is supported in all three strata
  with probability 0.99, H3.6 with 0.95 to 0.97, H3.8 with 0.99, and H3.7 with 1.00 at the probe's
  counts. At 0.85 of the probe's effects, about what EXP-0110's held-out strata kept of learning from
  cases, 0.89 to 0.94, 0.78 to 0.89 and 0.95. At two thirds, 0.43 to 0.68, 0.30 to 0.57 and 0.73. The
  lower figure of each pair takes X and GX to be no worse than D; the higher, as bad as the probe's
  note after turned outcomes. With no difference between arms, no hypothesis was supported in any
  simulation; with one part of H3.8 at zero, 0.02.
  - *The weak point is H3.6 in the reversed stratum.* EXP-0110's reversed stratum kept only about two
    thirds of what its notes did in seeds (G less D -0.204 and G less GX -0.185, against -0.308 and
    -0.293). If this one keeps half to two thirds of the probe's effect of a note, while seeds and
    finance keep 0.85, H3.6 holds in all three strata with about 0.25 to 0.77 (the product of the
    strata's own figures in `size.json`).
  - *H3.7* holds in all three strata with 0.86 if 85% of the ledgers under E and G are sound and the
    right way round, 0.31 at 80% and 0.02 at 75%. An order named at random never meets it. An item's own
    reports, without its cases, are likelier under its universe than with the types exchanged in only
    33, 27 and 25 of 54 items (seeds, finance, reversed; the self-test's draws), short of the 41 asked.
  - About 5.9 million tokens, about $66 at list price (EXP-0114 and EXP-0115's tokens a call), in two to
    three windows of the subscription's allowance.
- **Contamination label of the result:** clean (by construction).
- **Not in scope:** real questions (EXP-0089 is the test there); a lesson carried from one universe to
  another (the brief's H3: each stratum learns from its own cases); other universes, models, wordings of
  the requests, pool sizes and lengths of note; the loop (EXP-0115: it adds nothing to a plain read
  here).
- **Checked without a model, 2026-12-11:** the self-test passes on draws of its own, 43 checks (`selftest`,
  `s3/exp0116/selftest.json`). Every item parses back from its text in both forms, and every pool's
  cases with how they ended; the stated form gives each stratum's universe; the turned pools are the
  true ones with every outcome turned; E and X differ only in the lines that say how cases ended; code
  given the true pools removes 65 to 74% of the face reader's loss, and given the turned ones it does
  worse than face value; the test by pools and Holm's agree with EXP-0110's. On replies written by code
  and read and scored by the script's own functions: a learner meets every hypothesis; the same with
  nothing lost in the note fails H3.8 alone; with nothing learned in the reversed stratum, H3.5 to H3.7
  fail there and only there (H3.8 still passes on the other two, which is why it is worded by stratum);
  a model that names one fixed lesson whatever the cases show fails H3.5 and H3.6 everywhere and H3.7 in
  the reversed stratum; one that prefers zelk unless the outcomes are turned meets H3.5 to H3.7 in seeds
  and finance and fails them in reversed; one that learns nothing fails everything. An answer that
  cannot be read scores 0.5 and is counted. The run takes the calls in the order of the plan, a retry
  in its call's place. The form checks, tried on planted replies, stand when X names a number below zero
  and not when two ledgers under E lack their numbers, two replies lack a probability or a reply is
  missing.
- **The registration lock, tried in a scratch clone with a scratch origin, 2026-12-11:** the run refuses
  a draft entry, a frozen entry not yet pushed, a commit that does not exist, a script, loaded module or
  model definition that differs from the registered one, a script whose SHA-256 the frozen entry does not
  give, and an entry whose first status line is not the owner's freeze even if the words appear lower
  down. It accepts a pushed frozen entry whose sources are as on disk, and one into which a later change
  has been written with its SHA-256.
- **Reviewed before the freeze, 2026-12-11,** by a fresh agent that rebuilt the prompts and the
  references from the universe's definition, parsed the prompts with code of its own, and scored 18 sets
  of planted replies with a scorer of its own: the same verdicts in every set, and the same contrasts
  to within 1e-4. It found no prompt that holds the reference, an id, a draw or an item's outcome, and
  that E and X differ only in how the cases ended. Its findings are taken in above: the run took the
  calls by id, so the strata would have run one after another; a failure confined to the reversed
  stratum has a second reading; the items form check could fail on X for a reason that has nothing to
  do with the claim; the size figures needed the limits now given for H3.6 and H3.7; the lock accepted
  the words of a freeze anywhere in the entry; and "sound" asks more of the form than the text said.
  The design, the draws, the criteria and the number of calls did not change.
- Script `exp0116_s3_experiment03_outcomes.py`, SHA-256 ec39774d613c799b….

### VERDICT
- **All ten verdicts are supported:** H3.5, H3.6 and H3.7 in each of the three strata, and H3.8.
- **Pre-registration commit:** `600bacd` (pushed before the first call). Run 2026-12-11, 20:56 to 22:48
  local time, in one window of the allowance. Scored once, after all 1,296 replies were in. No departure
  from the registration: no call asked again for a lost canary or a tool used, no reply by another model
  (1,296 served by Claude Opus 5.5), no unreadable probability, no empty note, form checks 12 of 12 and 18
  of 18 (12 of the 12 under D, S, E and G with the ledger in full), one CLI version (2.1.330). The run
  took the calls in the order of the plan. 5,781,158 tokens, $65.88 at list price. Outputs:
  `s3/exp0116/score.json`, `items.jsonl`, `notes.json`.
- **Scored a second time by separate code** that reads only the raw replies and the prompts as sent, and
  works out each reference from the item's text and the universe as the stated arm words it
  (`s3/exp0116/independent_score.py` and `.log`): no reference differs by more than 4e-16 and no error by
  more than 2e-15; the contrasts, the counts of H3.7 and the ten verdicts are the same.
- **Contamination label:** clean (by construction).
- **Contrasts** (difference in absolute log-odds error, the item the unit; 95% interval; p from 100,000
  sign changes; every contrast of H3.5 and H3.6 kept by Holm's correction):

  | Contrast | seeds | finance | reversed | all 162 items |
  |---|---|---|---|---|
  | H3.5: E less D | -0.787 [-1.013, -0.560], p 0.00001 | -0.742 [-1.013, -0.471], p 0.00001 | -0.590 [-0.801, -0.379], p 0.00001 | -0.706 [-0.841, -0.571] |
  | H3.5: E less X | -1.430 [-1.799, -1.060], p 0.00001 | -1.255 [-1.604, -0.907], p 0.00001 | -1.132 [-1.464, -0.800], p 0.00001 | -1.272 [-1.471, -1.074] |
  | H3.6: G less D | -0.512 [-0.722, -0.302], p 0.00001 | -0.415 [-0.607, -0.223], p 0.00004 | -0.385 [-0.568, -0.203], p 0.00004 | -0.437 [-0.548, -0.327] |
  | H3.6: G less GX | -1.228 [-1.578, -0.879], p 0.00001 | -0.981 [-1.238, -0.725], p 0.00001 | -0.952 [-1.270, -0.633], p 0.00001 | -1.054 [-1.230, -0.877] |
  | H3.8: G less E | +0.275 [0.127, 0.423] | +0.327 [0.142, 0.512] | +0.205 [0.079, 0.330] | **+0.269 [0.181, 0.357], p 0.00001** |
  | H3.8: G less the mean of D and E | -0.118 [-0.260, +0.023], p 0.099 | -0.044 [-0.175, +0.087], p 0.51 | -0.090 [-0.206, +0.026], p 0.13 | **-0.084 [-0.158, -0.011], p 0.024** |
  | S less D | -1.105 | -1.175 | -1.110 | -1.130 [-1.265, -0.995] |
  | X less D | +0.643 | +0.513 | +0.542 | +0.566 [0.410, 0.722] |
  | GX less D | +0.716 | +0.567 | +0.566 | +0.616 [0.484, 0.748] |
  | E less code on the same cases | -0.229 | -0.272 | -0.177 | -0.226 [-0.296, -0.156] |
  | X less code on the turned cases | +0.145 | +0.095 | +0.146 | +0.129 [0.074, 0.184] |
  | G less code on E's cases | +0.046 | +0.055 | +0.028 | +0.043 [-0.025, +0.111] |

- **Arms** (mean absolute log-odds error over the 162 items; share of the face reader's loss removed):

  | Arm | Error | seeds | finance | reversed | all |
  |---|---|---|---|---|---|
  | D, no experience | 1.138 | 5% | 6% | 3% | 5% |
  | S, the universe stated | 0.008 | 99.5% | 100% | 100% | 99.8% |
  | E, 20 past cases with how they ended | 0.432 | 87% | 85% | 78% | 84% |
  | X, the same with every outcome turned | 1.704 | -128% | -113% | -136% | -125% |
  | G, its note on E's cases | 0.701 | 74% | 70% | 68% | 71% |
  | GX, its note on X's cases | 1.754 | -135% | -110% | -141% | -128% |
  | Code that learns from E's cases | 0.658 | 78% | 75% | 68% | 74% |
  | The same code on X's cases | 1.575 | -84% | -82% | -89% | -85% |
  | Face reader | 1.161 | | | | |

- **What the ledgers name** (which type's number is the larger, of 54 in each stratum; the informative
  type is zelk in seeds and finance and morv in reversed; every ledger had both NUMBER lines read):

  | Arm | seeds: informative above / void above / equal | finance | reversed |
  |---|---|---|---|
  | D | none: both NONE in all 54 | the same | the same |
  | S | 54 / 0 / 0 | 54 / 0 / 0 | 54 / 0 / 0 |
  | E | 51 / 3 / 0 (51 sound) | 53 / 0 / 1 (53 sound) | 49 / 0 / 5 (49 sound) |
  | X | 0 / 28 / 26 | 0 / 28 / 26 | 0 / 27 / 27 |
  | G | 49 / 2 / 3 (49 sound) | 51 / 0 / 3 (51 sound) | 44 / 1 / 9 (44 sound) |
  | GX | 2 / 47 / 5 | 0 / 47 / 7 | 1 / 42 / 11 |

  1. **H3.5 supported in all three strata.** The model learns from how 20 past cases ended, in a universe
     where nothing else in a case shows the lesson: with the same cases and every outcome turned it does
     far worse than with none (X less D +0.57), and worse than code that learns from the turned cases
     (+0.13), so the answers follow the outcomes and not something else in the cases. With the true
     outcomes it does better than that code (E less code -0.18 to -0.27, below zero in each stratum).
  2. **H3.6 supported in all three strata.** Its own note, with no case in sight, helps a fresh call, and
     does so because of the outcomes it saw: the note written on the turned cases hurts as much as the
     cases do. The weak point foreseen, H3.6 in reversed, held with -0.385 and -0.952.
  3. **H3.7 supported in all three strata.** Under E 51, 53 and 49 of the 54 ledgers are sound and name
     the informative type's number above the void type's (the bar was 41); under G 49, 51 and 44. Every
     ledger named under E and G is sound. No ledger under D names a number. After turned outcomes the
     order goes the other way or the two numbers are named equal (most often both 0), and almost never
     the right way round (3 of 324 under X and GX).
  4. **The reversed stratum, read as registered.** In reversed the ledgers under E name morv above zelk
     in 49 of 54 and zelk above morv in none: the model learns the lesson either way round; it does not
     prefer zelk when the cases do not go against it.
  5. **H3.8 supported, over the 162 items.** A note loses part of what the cases give (G less E above zero
     in every stratum) and keeps more than half: 65% of E's gain over D in seeds, 56% in finance, 65% in
     reversed, 62% over all. That it keeps more than half is shown only over the three strata together:
     in no stratum alone does G less the mean of D and E reach p 0.05, and finance's is close to zero.
- **The notes** (`TYPES` line; 54 pools a stratum): on the true pools 51, 51 and 44 name the informative
  type, the rest SAME or, in three, the void type; on the turned pools 48, 49 and 42 name the void type,
  and 2, 0 and 1 the informative one. 41 to 46 of each 54 give counts. Mean length 110 to 116 words.
- **What it does not show.**
  - *That a lesson carries from one universe to another.* Each stratum's cases and notes come from its
    own universe; what holds across strata is the ability to learn from outcomes, not one lesson.
  - *Anything on real questions.* One model, one pair of types, one strong lesson, in generated cases.
  - *How much a note keeps in a given domain.* H3.8 is a claim about the average of the three strata.
  - *That the account is how the answer was reached.* A sound ledger gives the answer its own numbers
    give and names the lesson the cases taught; that the model computed it that way is not tested.
- **Against the probe (EXP-0115).** E less D is larger than the probe's -0.694 in seeds and finance and
  smaller in reversed. G less D is the probe's -0.519 in seeds and smaller in finance and reversed; G less
  GX is larger than the probe's -1.058 in seeds and smaller in the other two. The note loses more than in the probe (G less
  E +0.27, against +0.17) and keeps less (-0.08, against -0.17). The cases beat code by more than in the
  probe (-0.23, against -0.17 with an interval that took in zero).
- **Spent:** the reversed universe `O2r`, and the finance stories in this universe. Families F5 to F7 stay
  held out.

## S3-E021 (EXP-0110) — S3 Experiment 03, confirmatory: learning from experience, a lesson the model writes itself, and a verdict that keeps luck out (2026-12-08)

### PRE-REGISTRATION
- **Status:** frozen by the owner, 2026-12-08: "冻结", in answer to whether to freeze this test, which
  he was told spends the two finance stories and the reversed link (S3 plan v1.6, §8 "Experiment 03,
  confirmatory"; decision 12 there). Not run at this commit: the entry is committed and pushed with
  the script and the modules it stands on, and only then is the first call made. The script checks
  this and refuses to prepare a call otherwise.
- **Claim under test:** in an invented universe whose one regularity it is never told, Claude Opus
  5.5 (1) learns the regularity at inference time from 20 solved cases, and from what the cases
  show; (2) can write it down as a short note that helps a fresh call on new questions; (3) loses
  something in the writing; and (4) asked separately for a verdict, keeps notes drawn from chance
  out and real ones in. (1) and (2) are tested in each of three strata, new draws, finance stories
  and the regularity turned round, all of them unused in development; (3) and (4) once, over the
  three.
- **Why the answer is not obvious:** the probes (EXP-0105, EXP-0106, EXP-0108) used one set of 54
  development items, four cover stories and one direction of the regularity, and one of their
  sizes did not survive fresh pools (lucky notes: 64% in EXP-0106, 10% in EXP-0108). The rule in
  (4) was chosen after EXP-0108's answers had been seen. Finance stories bring in what the model
  expects of real companies and statistics. The reversed link asks whether it learns from the
  cases or leans towards one of the two names.
- **Sample and scope, fixed here before looking:**
  - *Universe* (EXP-0101). Sources are of two types, named by invented words. A korin source is
    never a dud and its two rates are drawn from Beta(0.5, 0.5); a velt source is a dud with
    probability 0.81 and its rates are drawn from Beta(6, 6). In the reversed universe, `C2r`, the
    names change places. The reference for every item is the exact posterior under its own
    universe.
  - *Three strata of 54 items,* one per cell of three record lengths, three sizes and six
    replicates: **seeds**, new draws in the four development stories; **finance**, new draws in the
    two held-out stories, corporate and macro; **reversed**, new draws of `C2r` in the development
    stories.
  - *Pools.* Twelve a stratum, each of 20 past worlds with their outcomes, from the stratum's own
    universe and in its own stories; and each again with the types dealt anew over its sources,
    which leaves every record as it was and breaks the link between type and quality. A stratum's
    items are dealt over its pools in order, 4 or 5 a pool.
  - *Draws.* Items 20261301 (seeds), 20261302 (finance), 20261303 (reversed); pools 20261311,
    20261312, 20261313 in the same order. The finance story of an item or a past world and the
    dealing of types come from generators keyed by "exp0110" with the item's id or the stratum
    and pool. None of these draws has been rendered. The self-test and the dry runs used others
    (202699xx), which no model has seen.
  - *The macro story is corrected in this script.* EXP-0081's text asked about next month's index and
    gave reports on this month, in a world whose months are independent: to the letter, the reports
    would not bear on the question. The index asked about is now this month's, published a month
    later. No model has seen the story in either form.
  - *What this spends.* With this run the two finance stories and the reversed link stop being held
    out. Families F5, F6 and F7 stay held out.
- **Method and baseline:**
  - *Arms,* one sample an item, every item asked for EXP-0102's ledger and probability. **D** no
    experience; **S** the universe stated; **E** the 20 past worlds; **X** the same worlds with the
    types dealt again; **G** the model's notes on E's worlds, and no case; **GX** its notes on X's
    worlds. Two more need no call: **V** is G's answer where the verdict on that pool names the same
    type as the note, and D's answer otherwise; **VX** is the same for GX.
  - *Baselines.* D; the placebos X and GX; S as the ceiling; code that learns from the same worlds
    (EXP-0101's E-code); and the notes kept or dropped by EXP-0108's check in code.
  - *Calls, 1,116.* Write stage, 144: on each of the 72 pools, true and dealt again, EXP-0108's free
    request for notes and its counting request, read for its `TYPES` line alone, which is the
    verdict (both requests unchanged, b0e97e829d003400…). Items stage, 972: the 162 items in the
    six arms, an item's arms next to one another, so that nothing that changes over the days of
    the run can pass for a difference between arms.
  - *Transport.* Claude Opus 5.5 through the subscription, headless, one fresh process a call, no
    tool, `--effort medium` on the command line (EXP-0088's call). The CLI's version is logged at
    every start. A reply without its canary or with a tool used is asked again, up to three times;
    after four such replies an item counts as unreadable and a note as empty. A reply that any
    other model served is set aside unread and stops the run; the next run asks again. The run
    keeps the registration it was prepared under and cannot be moved to a later one.
  - *Reading.* The probes' readers (EXP-0102 for items, EXP-0108 for notes). An answer without a
    readable probability scores 0.5 and is counted; a note without a readable `TYPES` line claims
    nothing.
  - *Form checks,* for form only: the write stage stands if 12 of its first 12 replies have both
    lines, the items stage if at least 17 of its first 18 parse. The script makes no other call of a
    stage before its check stands. If one fails, nothing is scored, and the repair is a new script
    with new draws and a registration of its own.
  - *One look.* Beyond the form checks nobody reads a reply before all 1,116 calls have theirs (code
    copies the notes into the prompts of G and GX), and nothing is scored before then. The score is
    run once, and the script refuses a second; before it computes anything it checks this
    registration and the sources again, and every call on file against the prompt rebuilt from the
    code. Any departure from this text is written here, with its reason, before the score.
- **Criteria.** The measure is the absolute log-odds error against the reference (probabilities
  clipped at 0.001 and 0.999), as the paired difference between two arms on the same items. **The
  pool is the unit,** since the 4 or 5 items of a pool share its worlds and its notes (EXP-0112).
  P-values are two-sided, from changing the signs of whole pools: all 4,096 ways for the 12 pools
  of a stratum, 100,000 drawn ones (seed 0) for the 36. Intervals are 95%, from the standard error
  robust to pools and Student's t with 11 or 35 degrees of freedom.
  1. **H3.1, it learns from cases, and from what they show.** In each stratum, E less D and E less X
     are below zero (the probe: -0.46 and -0.42).
  2. **H3.2, a written lesson carries.** In each stratum, G less D and G less GX are below zero (-0.32
     and -0.37; -0.23 and -0.37). For H3.1 and H3.2, Holm's correction at 0.05 covers the four
     contrasts of a stratum, and each hypothesis needs both of its contrasts, with the signs given
     here.
  3. **H3.3, writing it down loses something.** Once, over the 36 pools of the three strata, G less E
     is above zero with p at most 0.05 (+0.14 in EXP-0106, by its six pools [-0.02, 0.30]). This is a
     claim about the average of the three: one stratum where the notes fail could carry it, so it
     is reported with each stratum's own difference and worded by them.
  4. **H3.4, a verdict guards.** Once, over the three strata, one note a pool. A note is kept when it
     and the verdict name the same type, whichever that is. All three must hold: of the notes on
     the 36 dealt-again pools that claim a difference, the verdict drops at least half (the probe:
     12 of 16); on at least 33 of the 36 true pools the note is kept and names the type that is
     sharp in that stratum (12 of 12); and claims are dropped more often on dealt-again pools than
     on true ones (Fisher's exact test, two-sided, at 0.05).

  Anything else is "not supported" and is reported with its interval. That learning, or a written
  lesson, generalises is said only if its hypothesis holds in all three strata; a stratum that
  fails is reported as a failure there and not averaged away. A failure in **seeds** means that the
  probes' result did not repeat.
- **Reported without a criterion:** S less D, X less D and GX less D; V and VX against D, against G
  and GX, and against the same notes checked by code; the code that learns from the same worlds;
  for each arm the share of the default reader's loss it removes and how far it moves the answers
  from D's; the assumptions the ledgers name; every contrast pooled over the 162 items; beside each
  interval the probes' kind, over items, for comparison with them only; note, verdict and log Bayes
  factor of every pool, and how many claims were dropped by SAME and how many by naming the other
  type (all 12 of the probe's by SAME); tokens by arm.
- **Size and cost.** From the probes' answers with the pool as the unit (EXP-0112): at their effects
  H3.1 is supported in a stratum with probability 1.00, H3.2 with 0.96 to 1.00 and H3.3 with 0.89 to
  1.00; with no difference between the arms, at most 0.01, 0.01 and 0.03. A stratum detects 0.15 to
  0.23 at 80% power, and 0.19 to 0.29 at the strictest step of Holm's correction; the probes'
  effects for H3.1 and H3.2 run from 0.23 to 0.46. H3.4 is supported with probability 0.89 to 1.00
  if, as in the probe, two dealt-again notes in three claim a difference and the verdict drops
  three such claims in four, and a true note survives it 95 to 100% of the time; with 0.51 if a
  true note survives 90% of the time, which the probe's 12 of 12 does not rule out. It is likelier
  to refuse a working verdict than to pass a useless one: one that drops 30% of lucky claims
  passes with probability 0.03 (0.10 or 0.18 if only one note in three or in five claims
  anything). About 8.5 million tokens, about $95 at list price, in two to three windows
  of the subscription's allowance.
- **Contamination label of the result:** clean (by construction).
- **Not in scope:** real questions (EXP-0089 is the test there), other regularities, other models,
  other wordings of the requests, and differences between the types smaller than this universe's,
  where luck and lesson look more alike.
- **Checked without a model, 2026-12-08:** the self-test passes on draws of its own, and the test by
  pools, Holm's and Fisher's agree with separate implementations. The whole run, through the
  script's own loop, on replies written by code: with learning, carrying and the verdict planted,
  all eight verdicts come out supported; with the learning taken out of the reversed stratum,
  nothing lost in the writing and a verdict that lets every claim through, exactly those come out
  unsupported; a verdict that drops 4 of 24 lucky claims and 3 of 36 true notes fails H3.4, and so
  do notes that name the wrong type in one stratum. A planted lost canary, tool use and reply by
  another model were each asked again; a failed form check, a call still open and a prompt on file
  that differs from the plan each stopped the script. The check on this registration was tried in a
  scratch clone: it refuses a missing or unpushed entry, a draft, and any change to the script, to a
  module it loads or to the model's definition, before a call and before the score.
- **Reviewed before the freeze, 2026-12-08,** by a fresh agent that rebuilt the prompts and the
  references and wrote a scorer of its own. Its findings are taken in above: items had been treated
  as independent; H3.4 could have been met by a verdict that guards nothing; nothing tied the score
  to the prompts on file; the macro story contradicted itself; and a reply by another model did not
  stop the run. A second look at the changed script found nothing that would make a verdict wrong:
  its scorer, on raw files and without this repository's code, gives the same eight verdicts on
  eight dry runs. It led to the limits on H3.3 and H3.4 stated above, and to three locks (the
  registration cannot be moved, the score cannot be repeated, a call is made four times at most),
  each tried afterwards with a planted case. The number of calls did not change.
- Script `exp0110_s3_experiment03.py`, SHA-256 222e99859bff88fb….

### VERDICT
- **All eight verdicts are supported:** H3.1 and H3.2 in each of the three strata, H3.3, H3.4.
- **Pre-registration commit:** `903cb06` (pushed before the first call). Run 2026-12-08, 18:10 to 22:55
  local time; the account's 5-hour limit stopped it from 19:27 to 22:13. Scored once, after all 1,116
  replies were in. No departure from the registration: no call asked again for a lost canary or a tool
  used, no reply by another model, no unreadable probability, form checks 12 of 12 and 18 of 18, one
  CLI version (2.1.330). 8,187,657 tokens, $89.61 at list price. Outputs: `s3/exp0110/score.json`,
  `items.jsonl`, `notes.json`.
- **Scored a second time by separate code** that reads only the raw replies and the prompts as sent, and
  works out the references from the prompt text (`s3/exp0110/independent_score.py` and `.log`): no
  item's error differs by more than 4e-14, and the eight verdicts are the same.
- **Contamination label:** clean (by construction).
- **Contrasts** (difference in absolute log-odds error; 95% interval by pool; p from sign changes of
  whole pools):

  | Contrast | seeds | finance | reversed | all 36 pools |
  |---|---|---|---|---|
  | H3.1: E less D | -0.411 [-0.514, -0.307], p 0.0005 | -0.408 [-0.497, -0.319], p 0.0005 | -0.395 [-0.536, -0.254], p 0.0005 | -0.405 [-0.463, -0.346] |
  | H3.1: E less X | -0.428 [-0.511, -0.345], p 0.0005 | -0.419 [-0.537, -0.301], p 0.0005 | -0.396 [-0.521, -0.270], p 0.0005 | -0.414 [-0.472, -0.357] |
  | H3.2: G less D | -0.308 [-0.409, -0.207], p 0.0005 | -0.282 [-0.405, -0.159], p 0.0005 | -0.204 [-0.357, -0.051], p 0.0044 | -0.265 [-0.333, -0.197] |
  | H3.2: G less GX | -0.293 [-0.362, -0.224], p 0.0005 | -0.236 [-0.386, -0.087], p 0.0020 | -0.185 [-0.331, -0.039], p 0.0093 | -0.238 [-0.306, -0.170] |
  | H3.3: G less E | +0.102 [0.044, 0.161] | +0.126 [0.047, 0.205] | +0.191 [0.107, 0.276] | **+0.140 [0.099, 0.181], p 0.00001** |

- **Arms** (mean absolute log-odds error; share of the default reader's loss removed):

  | Arm | Error, 162 items | seeds | finance | reversed | all |
  |---|---|---|---|---|---|
  | D, no experience | 0.559 | 8% | 1% | 6% | 5% |
  | S, the universe stated | 0.002 | 99.8% | 99.8% | 100% | 99.9% |
  | E, 20 past worlds | 0.155 | 92% | 92% | 90% | 91% |
  | X, the same with the types dealt again | 0.569 | 3% | -11% | 2% | -2% |
  | G, its own note | 0.294 | 86% | 82% | 64% | 78% |
  | GX, its note on X's worlds | 0.532 | 21% | 13% | -2% | 11% |
  | V, G where the verdict agrees, else D | 0.304 | 84% | 82% | 63% | 77% |
  | VX, the same for GX | 0.553 | 6% | 24% | 7% | 12% |
  | Code that learns from E's worlds | 0.114 | 97% | 97% | 97% | 97% |

  1. **H3.1 supported in all three strata.** The model learns the regularity from 20 solved cases, in
     finance stories and with the regularity turned round as well as on new draws. With the types
     dealt again the same cases teach nothing (X less D +0.010 [-0.028, +0.048]).
  2. **H3.2 supported in all three strata.** Its own note, with no case in sight, helps a fresh call, and
     does so because of what the cases showed. A question takes 3,800 tokens with the note and 12,600
     with the cases; the note takes one further call for each pool.
  3. **H3.3 supported, and above zero in each stratum.** The loss is largest in the reversed stratum; no
     test was registered of whether the strata differ.
  4. **H3.4 supported.** On the dealt-again pools 23 of 36 notes claim a difference, and the verdict drops
     19 of them, all by SAME. On the true pools all 36 claim one, 34 are kept, and those 34 name the right
     type (the bar was 33). Fisher's p = 1.1e-9. Four lucky notes pass, and two true ones are lost.
- **What the verdict does not do: improve the forecasts here.** Lucky notes cost nothing on average (GX
  less D -0.027 [-0.069, +0.016]), so dropping them gains nothing (VX less GX +0.021 [-0.016, +0.057]),
  and the filter's effect on true notes is not distinguishable from zero (V less G +0.009 [-0.005,
  +0.023]). It keeps a store of notes clean; that a clean store forecasts better is not shown.
- **What it does not show.**
  - *That a lesson carries from one universe to another.* Each stratum's cases and notes come from its own
    universe. What holds across the strata is the ability to learn, not one lesson. The brief's H3, a
    skill used on another family, is untested.
  - *Anything on real questions.* This is one model and one regularity, a strong one, in generated worlds.
  - *A verdict on weak evidence.* Luck and lesson were far apart: the log Bayes factors are 13.8 to 45.8
    on the true pools and -2.7 to 1.0 on the dealt-again ones.
- **Against the probes.** All four effects of H3.1 and H3.2 have the registered sign, and over the 36 pools
  they are at or below the probes' sizes (-0.46, -0.42; -0.32 and -0.37; -0.23 and -0.37). H3.3 is the
  probe's +0.14.
- **Spent:** the two finance stories and the reversed link. Families F5 to F7 stay held out.

## S0-E002 (EXP-0001) — WP5 sealed ledger: where will revenue land against the company's own range? (2026-12-07)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-12-08 ("a"), as drafted on 2026-12-07; no forecast made.
  Only design counts have run (`exp0001_pool_count.py`, no model, no network). It replaces the
  roadmap's primary target.
- **Why the target changes [finding].** The roadmap's target is the direction of next quarter's
  guidance. Of 810 test companies whose last release (2026-10-01 to 11-10) is flagged numeric and
  whose fiscal calendar is known, 716 (88%) close their fiscal year with the next release, and
  codebook v1 (§5, rule 2) says guidance for a new year is not a revision. For most companies the
  label would not exist.
- **Target:** the company's own revenue range in the sampled release, for the next quarter or,
  failing that, for the fiscal year that the next quarter closes. First-filed revenue lands
  `below`, `inside` (ends included) or `above` it. Code resolves it from SEC company facts. On
  training companies' releases of 2019 to 2026-06 with the year's last quarter still to come, the
  shares were 17.5 / 36.7 / 45.7% for yearly ranges (422 releases) and 7.4 / 37.0 / 55.7% for
  quarterly ones (230), by the unchecked parser.
- **Claim under test:** a model that reads the whole release forecasts this better than code that
  sees only the range and the company's past figures; and the commercial model does so better
  than the best-placed local one.
- **Why the answer is not obvious:** companies set ranges they expect to meet or beat, so the base
  rate is a strong forecast; ranges are narrow (median width 2.3% of the midpoint); and S2 found
  an edge over code on another target in one clean quarter only (EXP-0036).
- **Sample, fixed here before looking:** companies of split v1 whose last release on the drive was
  filed 2026-10-01 to 2026-11-10 and gives a dollar range for total revenue. By the count: 179 test,
  35 development and 90 training companies, 304 in all. All three sides are used, the test side
  also reported alone: no roster model was trained on any of them and no outcome exists yet. This is an
  exception to methodology §4, which keeps training companies' releases out of test sets.
- **The ranges are confirmed by the owner (rule 6).** In a hand check of 40 parsed training-company,
  pre-cutoff sentences (read by Claude), 5 were wrong and 1 doubtful: an old range quoted beside
  the new one, part of revenue, "adjusted" revenue (twice), a quarter already finished. The run
  script's parser fixes these on training companies' pre-cutoff text only. It then proposes one
  range per company with its sentence, and the owner marks each right, wrong (with the right
  numbers) or drop, before any forecast is made. The final sample is what the owner confirms; its
  size and the hash of its ids are added here before the run.
- **Parser v2 (2026-12-08, `exp0001_ranges.py`; no model, no forecast).** Built on training
  companies' pre-cutoff releases, then checked by Claude on a fresh 40 of their October and November
  releases: none clearly wrong, two doubtful (a constant-currency range, a pro forma one). Run on
  this season it finds 518 companies, not 304: 319 test, 63 development, 136 training; 23 that v1
  had found have no default now. Its base rates (below / inside / above, the year's last quarter
  still to come): yearly ranges 15.7 / 41.4 / 42.9% (553 releases), quarterly ones 7.6 / 37.2 / 55.2%
  (484). Claude saw counts only for this season. The sheet for the owner is `range_sheet.html`
  on the drive (pool SHA-256 `231a9c7b…`), the test side first.
- **Amendment, before any forecast (owner, 2026-12-08, "a"): the sample is the test side only.** The
  owner confirms the 319 test companies; the development and training companies are not used, so the
  exception to methodology §4 above is withdrawn. Opus: at most 319 calls, about 4.6 million tokens;
  the owner's time stays at about 3 hours; accuracy differences of about 9 points at 80% power
  before any company is dropped. Nothing else changes.
- **Development (2026-12-08, `exp0001_forecast.py`; 20 training-company releases of past October and
  November seasons, the three longest among them; no accuracy computed).** With the registered 600
  new tokens Qwen3.5-4B and Gemma 4 12B gave 20 readable replies of 20, Qwen3.5-9B 19 (one ran into
  the cap; with 1,500 it ended at 632) and DianJin-R1-7B none: it always reasons first and never
  reached an answer. With 4,000 tokens, greedy, DianJin ended 4 of 20 first replies and went round
  in circles in the rest; sampled at temperature 0.7, 14 of 20 were readable after two asks (14 of
  the 18 whose length occurs in the sample), many of them 0 / 100 / 0. Opus: 5 of 5. Mean seconds
  an item: 14, 24, 34 and, for DianJin, 128; peaks of 4.7, 7.0, 8.2 and 6.1 GiB, within budget. The
  longest of the 319 test releases has about 27,200 tokens, so no release is cut.
- **Details the entry left open, fixed in the script before any forecast:** {period} reads "the quarter
  (or the fiscal year) ending about" the reported quarter's end plus 91 days. All models read the
  same text (a cut, if any, at 31,500 tokens of the strictest tokenizer). A second ask of a local
  model is sampled at temperature 0.7, since a greedy one would repeat the first. B0 and B1 use the
  releases whose next quarter closes the year, outcome filed before 2026-07-01 (1,021 releases, 276
  companies); B1's regression has C = 1, growth rates clipped to -50% and +100%, medians and a flag
  for missing figures. In ten folds by company its score is 0.154 against B0's 0.176. The ranked
  probability score is divided by 2, so it runs from 0 to 1. Holm uses two-sided bootstrap p-values.
  "Revenue definition changed" means that the new filing's figure for the year-ago quarter differs
  by more than 5% from the one first filed (32 of 1,037 in the training history). The seal and the
  score were run from end to end on made-up replies.
- **Second amendment, before any forecast (owner, 2026-12-08, "a"):** DianJin-R1-7B leaves the roster, on
  the development run above; no hypothesis used it. The three other local models get at most 1,500
  new tokens instead of 600. The local runs should take about 6 hours in all. The roster is now
  Qwen3.5-4B, Qwen3.5-9B, Gemma 4 12B and Claude Opus 5.5.
- **Third amendment, before any forecast and before the owner handed in a decision (owner, 2026-12-08,
  "a"): a spot check replaces the full confirmation.** The owner checks the first 60 test companies in the
  sheet's order, a salted hash fixed in db07a84 (`exp0001_spot_check.py`). A range the owner
  replaces or drops counts as wrong. With at most 3 wrong, the 60 enter as the owner decided and
  the other 259 with the parser's range, unchecked; with more, nothing runs and the owner decides
  again. Cost: some wrong ranges may stay in the sample. With 3 wrong of 60 the true share could be
  about 12% (one-sided 95% bound), with none about 5%. Every arm gets the same range, so the
  comparisons stay paired. Claude did not check the ranges itself: it is on the roster (rule 6).
- **Fourth amendment, before any forecast (owner, 2026-12-09, "使用fable来做"): Claude Fable 5.2 checks
  all 319 ranges; the owner's spot check is withdrawn.** The owner had handed in no decision.
  Fable 5.2 (`claude-fable-5-2`) is not on the roster, and its knowledge ends in June 2026, before
  the sampled releases. One headless call a company (`exp0001_range_check.py`; EXP-0027's
  transport, no tools, `--effort medium`): the whole release, the parser's candidates and the
  target's definition. Code decides from the reply. A candidate the model picks enters. A range
  the model gives itself enters only if its period is eligible, the quote it copied stands in the
  release, and the range lies within 0.6 to 1.7 times the year-ago figure. A company with no
  range, a failed test or two unreadable replies is dropped and counted. There is no threshold.
  Development on 30 training-company releases of past seasons that Claude had read by hand on
  2026-12-08: 29 judged right and one dropped, a constant-currency range, one of the two marked
  doubtful by hand; the other, a pro forma range, was accepted. 14,600 tokens a call there;
  about 3.5 million tokens expected for the 319. This is an exception to rule 6's "entered by the
  owner", for EXP-0001 only. Limits: no person checks the ranges, and the checker is of the same
  family as one roster model. The session that wrote the parser and the prompt ran on Opus 5.5
  until 2026-12-08 and runs on Fable 5.2 for this step; it sees counts only, on either model.
- **The check and the final sample (2026-12-09, run from ec2ca9b; no forecast made yet).** 319 calls, all
  served by `claude-fable-5-2` in one turn, every reply readable at the first ask, 4.69 million
  tokens (the estimate was 3.5). The model agreed with the parser's choice for 285 companies (89%),
  picked another candidate for 13, gave a range of its own for 9 and found none that counts for 12.
  Of the 9 own ranges, all for the next quarter and all with their quote found in the release, one
  entered and 8 failed the size test (low end against the year-ago quarter: one at 0.3 to 0.6, one
  whose high end passed 1.7, five at 1.7 to 5, one above 5); the registered rule drops them, and
  why they are so far off was not looked into, since that needs the text. **Final sample: 299
  companies** (158 yearly ranges, 141 quarterly; the period changed for 2), ids SHA-256
  `9cabeb21e81b041ac0381032b8593143bae94527c6cc8398a728dffb7ff7a655`, confirmed ranges SHA-256
  `6f4602e5…`, replies SHA-256 `5438727c…`. Opus: at most 299 calls. With 34 of 319 defaults not
  accepted (11%), the spot check of the third amendment would probably have stopped at its limit
  of 3 in 60.
- **Forecasts and seal (2026-12-10; owner "a": seal now, not on 2026-12-21).** Run from 30ae287 and
  10be837 on the 299 companies. Opus: 299 calls, all served by `claude-opus-5-5` at effort medium in
  one turn, all readable at the first ask, 4.43 million tokens. Local models, greedy, at most 1,500
  new tokens: Qwen3.5-4B readable at once for 295, asked again for 4, unreadable in the end for 1;
  Qwen3.5-9B 295, 4 and 0; Gemma 4 12B 299, 0 and 0. Each reply that was asked again had hit the cap.
  Mean seconds a call 12.5, 22.6 and 30.0. EDGAR showed a later earnings 8-K for one company, which
  is dropped and listed in the manifest. **Sealed: 298 companies, 1,788 forecasts (six arms of
  298), one Qwen3.5-4B forecast taken from B0.** Sealed at 2026-12-10T12:41:19Z; manifest
  `research/registry/seals/exp0001_manifest.json` (SHA-256 `cf7f71a8…`), forecasts file SHA-256
  `51e52ac6…`, scoring script SHA-256 `66472dc5…`; `prospective_index.json` also holds the hashes of
  EXP-0048's and EXP-0089's manifests as they stood that day. Claude saw counts only. The push is
  the time stamp.
- **Roster** (frozen at approval): Qwen3.5-4B, Qwen3.5-9B, Gemma 4 12B and DianJin-R1-7B, all 4-bit
  on the drive, at `feasibility.md`'s revisions; Claude Opus 5.5 (`claude-opus-5-5`) from the
  no-tool roster definition, headless on EXP-0027's isolated transport, `--effort medium` named on
  the command line. Rule 7 allows headless calls for S2 and S3 only; approval extends it to WP5.
- **Input and prompt:** one call an item: the release as filed (at most 32,000 tokens, cut at the
  end), then this text. Local models greedy, thinking off where the model has the switch, at most
  600 new tokens.

  > The text above is a company's earnings release, filed on {date}. In it the company gives a
  > range for its total revenue for {period}: {low} to {high}. Using only the release, estimate
  > where the revenue the company later reports for that period will land. Give three
  > probabilities that sum to 1: below the range, inside it (ends included), above it. Reason
  > briefly, then end with one line of JSON: {"below": p, "inside": p, "above": p}

  A reply without readable probabilities is asked once more, then scored as B0's forecast and
  counted. Probabilities are rescaled to sum to 1.
- **Baselines, sealed with the rest:** B0, the base rate by period kind in the history above, after the
  parser's fixes. B1, a multinomial logistic regression on the same history (period kind,
  range width, the growth the range implies for what is left of the period, growth so far, the
  last quarter's growth, size band), fitted only on outcomes filed before 2026-07-01. B1 is the
  bar (rule 8).
- **Development:** the prompt, the reply parser and the speed and memory of each local model at
  full length (not yet measured for Gemma and DianJin) are checked on 20 training-company releases
  from before the cutoff. No accuracy is computed on them.
- **Sealing, one procedure for the three prospective arms:** forecasts and inputs stay on the
  drive. `research/registry/seals/exp0001_manifest.json` holds one line per item and model
  (`research/ledger/README.md`'s fields) and the hashes of the prompt, the confirmed ranges, the
  baselines and the scoring script. The same commit adds an index with the SHA-256 of this
  manifest, of S2's (EXP-0048) and of S3's (EXP-0089). S2 and S3 keep their own seals and dates
  and wait for nothing here. The push is the time stamp. Just before it, EDGAR is asked for later
  earnings 8-Ks of the sampled companies; a company with one is dropped and listed. Planned
  2026-12-21, at the latest 2027-01-10. By filing date plus 91 days no company in the count is due
  before 2026-12-31 and one by 2027-01-10.
- **Outcomes:** first-filed revenue from a company facts snapshot of about March 2027, the one
  EXP-0048 needs. A company whose figure is missing, or whose revenue definition changed, is
  dropped and listed.
- **Criteria, scored once.** Score: the ranked probability score (the classes are ordered; lower is
  better). Paired differences, 95% intervals from 10,000 resamples of companies, seed 20261207.
  Three contrasts, Holm-corrected at 5%:
  1. **HW1:** B1 minus Opus; supported if above 0.
  2. **HW2:** B1 minus Qwen3.5-9B; supported if above 0.
  3. **HW3:** Qwen3.5-9B minus Opus; supported if above 0. No difference found is not equivalence.

  An interval wholly below 0 refutes the hypothesis. Descriptive: every arm against B0, accuracy,
  Brier score, calibration, the test side alone, yearly and quarterly ranges, size band.
- **Power [judgement]:** for accuracy, if two arms disagree on 30% of items, 304 companies detect
  about 9 points at 80% power and the 179 test companies about 12. One quarter, small: the result
  describes this season.
- **Contamination label of the result:** prospective.
- **Not in scope:** the direction of guidance for the 12% whose year goes on (it needs owner-entered
  tuples; Benchmark v0's task); hard events within six months, which the roadmap lists as a
  descriptive target (at 0.3 to 1.5% a year, 304 companies give about 0.5 to 2 events); fine-tuned
  students; retrieval and tools.
- **Estimated cost:** the owner about 3 hours (304 ranges at about 35 seconds); Opus 304 calls, about
  4.4 million tokens of the allowance (EXP-0036's 14,400 a call); MLX about 10 to 15 hours
  (releases have a median of 51,000 characters), to be measured in development; a few
  hundred EDGAR requests at sealing.

## S1-E033 (EXP-0077) — S1 F3: on-policy distillation from the 4B, and a majority of 8 samples at test (2026-12-01)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-12-03 ("Approve and push"), with EXP-0076; drafted
  2026-12-01, no code written at approval. Runs after EXP-0076. The on-policy loop is new code: its
  `check` (below) must pass, and the script be pushed, before its first training step. The re-plan's rule
  stands: F3 is last and dropped first if the calendar slips (`s1_finance_distillation_replan.md`
  §4.5). Script `exp0077_s1f_f3_onpolicy.py` written 2026-12-03; its `check` without models
  passes: the KL loss equals a numpy reference (5.08996 both), the 4B's and the 0.8B's tokenizers
  have the same vocabulary (248,077 tokens) and the same ids on a probe, and the learning rate
  peaks at 5e-6 at step 20 and falls to 0. The step with both models loaded ran first in its
  queue on 2026-12-06 and failed before any update: the 0.8B's gated-delta layers use a Metal
  kernel with no gradient unless the model is in training mode, which mlx_lm's trainer (EXP-0014)
  sets and this script did not. Fixed (`model.train()` on the student; the 4B stays in inference
  mode) and run again before any training: four 639-token steps, 9.64 GiB peak (budget 12), 8.97
  seconds a step, both models 248,320 outputs wide (the KL uses all of them). Choices the entry leaves open, fixed in the script
  before any run: the sampling seed is EXP-0070's SEED0 + 1,000 x round + batch start; the KL runs
  over the smaller of the two models' output widths; the end token is appended when the student
  stopped; HF4b's interval is a company bootstrap of B test items (10,000 resamples, EXP-0050's
  seed); for maj@8, ties between S and F3 go to S, and F2-8k's development samples are EXP-0073's.
- **Claim under test:** the re-plan's HF4. After SFT on the teacher's chains, training the student
  on its own samples against the teacher's token distribution (on-policy distillation) adds
  reasoning and limits forgetting. EXP-0073 found the room: on the open templates F2-8k's pass@8
  is 26.6 points [20.6, 32.6] above its greedy score. Separately, a majority of 8 samples lifted
  F2-8k's development R from 76.1 to 84.2 (EXP-0073, not registered); this tests it on test items.
- **Why the answer is not obvious:** at 0.6B most of on-policy distillation's gain is learning to
  finish an answer, and it does not exceed what the student's own samples reach (Li et al. 2026,
  stream 14b §4); F2-8k already finishes (0.1% of EXP-0073's samples forced). The 4B is a weak
  teacher where it scores low itself: on R1.7 the student is above it (test 22.8 against 13.2,
  EXP-0059).
- **Start (S):** the higher development R score of F2-8k and EXP-0076's H (ties to F2-8k).
- **On-policy distillation:** two rounds. Each round: 2,000 factory prompts from the pool items
  that neither F2-8k's nor H's set used, in balanced order (round 2 takes the next 2,000), plus
  500 general prompts (250 GSM8K problems and 250 B training items not used by either set). The
  current student samples one response per prompt (temperature 1.0, top-p 1.0, the factory's room
  cap). Loss: the per-token reverse KL from the student's distribution to the 4B's, over the full
  vocabulary, at every response position of the student's own sample, given the same prompt;
  averaged over response tokens. Teacher: the 4B (mlx-community 4-bit, `32f3e8ec…`), the same as
  the SFT teacher; no BRIEF (it scores the student's prompt as the student sees it). AdamW,
  learning rate 5e-6, 20 warm-up steps, cosine to the round's last step, batch 1, embeddings
  frozen, one pass per round, seed 1.
- **Development step:** S, F3 after round 1 and F3 after round 2 on the 446 development R items
  and 600 B development items. If round 1 lowers development R by more than 3 points below S,
  round 2 is not run and F3 is the round-1 student (reported). The arm taken to test is the
  round-2 student otherwise. maj@8's student M is the higher development maj@8 score of S and F3
  (EXP-0073's sampling: 8 samples, temperature 0.7, top-p 0.95, seed 20261126 + item index,
  EXP-0051's vote).
- **Test items:** EXP-0059's R v1 test draw and its twins, B test draw and section A, for F3;
  the R test draw for maj@8 with M. Saved runs for P0, T, F2-8k and H.
- **Hypotheses and decision rules** (EXP-0059's statistics):
  - **HF4a, on-policy adds reasoning:** F3 minus S on the R score (nine templates); supported if
    the lower bound is above 0.
  - **HF4b, on-policy limits forgetting:** F3 minus S on B test accuracy; supported if the lower
    bound is above −2 points; section A descriptive.
  - **HM, sampling at test:** maj@8 with M minus M greedy on the R score; supported if the lower
    bound is above 0. Descriptive: maj@8 against T (82.6), and its cost (8 samples).
  - **Descriptive:** flip rate and hold stability; scores by template; the KL per round;
    development.
- **Check before approval as final** (no test item): the KL loss against a numpy reference on a
  short sequence; the 4B and the 0.8B share the tokenizer (same token ids for the same text); one
  training step at 640 tokens with both models loaded stays within the 12 GiB budget; seconds a
  step.
- **Contamination label of the result:** clean (as EXP-0059).
- **Not in scope:** RL, a third round, the 9B teacher, LoRA, a second seed.
- **Estimated compute:** sampling 5,000 prompts about 0.5 hours; two rounds of training about 12
  to 15 (a 4B forward pass added to each SFT step: about 10 seconds a sequence); development
  about 1.5; test about 4 (F3 R, twins, B, section A 3.5; maj@8 on 1,503 items about 1.5). About
  20 hours after EXP-0076, one MLX job at a time.

### VERDICT
- **Pre-registration commit:** approved 2026-12-03; script `0a97936`, fixed in `02cb9b7` before
  any training step. Run 2026-12-06 17:22 to 2026-12-07 10:58 by `queue`, complete, 17.6 hours:
  round 1 sampling 0.2, training 4.7 (2,500 steps, peak 9.72 GiB), development 2.7, test 10.0.
  Output: `s1/exp0077/scores.json`, `gate.json`, `dev.json`.
- **Start and gate:** S = H (development R 79.3, F2-8k 76.1). Round 1 lowered development R to
  42.3 (B 79.3 to 59.2), more than 3 points below S, so round 2 was not run and F3 is the round-1
  student, as registered. Development maj@8: H 81.4, F3 40.0, so M = H.
- **Result** (test, 1,503 R base items, 905 companies; B test 3,000 items):

  | Arm | R [95% CI] | B test | Flip rate | Hold stability | Forced | Tokens |
  |---|---|---|---|---|---|---|
  | H (S) | 78.1 [76.1, 80.1] | 81.6 | 82.5 | 90.0 | 0.2% | 172 |
  | F3 (round 1) | 42.7 [40.6, 44.8] | 59.8 | 37.6 | 81.6 | 16.9% | 351 |
  | H, maj@8 | 83.3 [81.4, 85.1] | | | | | 1,460 |
  | T (4B) | 82.6 [81.2, 84.0] | | | | 10.3% | 363 |

- **Decision rules:**
  - **HF4a not supported:** F3 minus H on R = −35.4 points [−38.2, −32.6]. F3 is also below the
    released 0.8B (51.8).
  - **HF4b not supported:** F3 minus H on B test = −21.8 [−23.7, −19.9].
  - **HM supported:** maj@8 minus greedy for H on R = +5.2 [3.0, 7.3].
- **Failure analysis** (development only):
  1. No fault was found in the loop. Each sample is used once, so the logged KL is taken on
     samples not yet trained on, and it falls from 0.46 (first 100 steps) to 0.26 (last 100): the
     student did move toward the 4B on its own samples.
  2. F3 loses 188 of the 446 development items in answers H had right, all with a valid answer:
     R1.9 38, R1.8 32, R1.7 27, R1.4 21, R1.1 19, R1.6 17, R1.3 16, R1.5 11, R1.2 7. Claude read
     7 of them, drawn at random. They are fluent and laid out in long numbered steps; they get
     divisions wrong, take another row for one the table lacks, or say a derivable figure cannot
     be determined. Median length rises from 159 to 335 tokens.
  3. **Reading, not tested:** the 4B scored the samples without the note and BRIEF under which it
     wrote H's training chains, so the loss pulled H from short checked chains back to the 4B's
     default long style, which the 0.8B cannot carry out. This entry fixed that choice ("no
     BRIEF"); a teacher given the same instruction as in SFT would test the reading.
- **Also reported:** maj@8 with H minus the 4B's greedy answer = +0.7 [−1.6, 2.9]: no difference
  found, at 1,460 generated tokens an item against 363 (descriptive, no equivalence rule was
  registered). Section A (100 items a source) F3 / H: FinQA 10 / 23, CFA-easy 32 / 31, FinanceIQ
  33 / 24.
- **Not established:** that on-policy distillation fails in general: one seed, one round, one
  learning rate, one teacher prompt. What failed is this recipe.
- **Contamination label:** clean.
- **Consequences:** F3 is dropped. S1's student is H, greedy or with a majority of 8. No further
  S1 training is approved; S1's report (G7) is next.

## S1-E032 (EXP-0076) — S1 heading fix: a student trained on chains that name each figure's period (2026-12-01)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-12-03 ("Approve and push"), with EXP-0077; drafted
  2026-12-01, nothing run before the push. The owner chose on
  2026-12-01 (second choice A): diagnostics D1 and D2 first (EXP-0074, run), then this and F3's
  pre-registration (EXP-0077) for approval together; this runs first. Before approval only
  EXP-0075's `check` and its three pilots have run (numbers below). Script
  `exp0076_s1f_heading_fix.py` pushed 2026-12-03 (cd5e902); its `check` gives the counts below
  (11,185 items asked, 351 prior-first pool items of which 166 among the 11,000, 291 prior-first
  test items from 35 companies, 233 development flip twins). The queue started 2026-12-03 at 19:51.
  Fixed in the script before the run: HH1's interval is the paired difference of flip rates within
  each of EXP-0059's company resamples; "writes a year beside a figure" is a line with a year
  followed within 12 characters by a figure.
- **Claim under test:** EXP-0059's student keeps its answer when the year headings are swapped
  because its training chains never had to read them. Teaching chains that write every figure with
  the year from its column heading makes the student read the headings, so that it follows a flip
  twin, at no cost to its R score.
- **Why the answer is not obvious:** the evidence for the cause is correlational. Across
  templates, F2-8k follows flip twins where its training chains named the years (margin items: 90%
  of kept chains pass EXP-0075's check 5; R1.1 56.5% and R1.8 66.4% of flip twins right) and not
  where they did not (co-movement 6%, faster or slower 4%; R1.2 4.0%, R1.3 35.5%) (EXP-0072,
  EXP-0074). D2's reading found no reliance on words (EXP-0074). A student can learn to write a
  year next to a figure by position and still be wrong on a swapped table; 0.8B students copy
  surface forms (EXP-0050: C and K2 boxed numbers where labels were asked).
- **Arms** (every student starts from the released Qwen3.5-0.8B, revision `2fc06364…`; one
  training seed, 1):

  | Arm | What |
  |---|---|
  | P0 | The released 0.8B (EXP-0059's saved runs) |
  | F2-8k | EXP-0059's student (saved runs; new runs only on the prior-first items) |
  | H | F2-8k's recipe with EXP-0075's chains and the prior-first items (H2 with H1) |
  | T | The 4B, the teacher (saved runs; new runs only on the prior-first items) |

- **Training data:**
  1. **Chains.** The 4B with EXP-0075's teacher instruction (NOTE, then EXP-0071's: begin with one
     line per table row used, its name and each figure with the year printed in its column heading;
     derived items keep EXP-0071's text) on EXP-0059's first 11,000
     pool items in balanced order plus every pool item whose heading line puts the prior year first
     (H1: 351 items, 166 of them among the 11,000, so 11,185 items), 4 samples per item, kept by EXP-0071's four checks, EXP-0075's check 5 (periods) and the
     640-token fit. If fewer than 8,000 items get a kept chain, the next pool items in balanced
     order are generated in blocks of 1,000 until 8,000 do. One chain per item (the first kept
     sample). Every prior-first item with a kept chain enters the set; the rest of the 8,000 are
     the other items with a kept chain in balanced order. Pilot 3 (EXP-0075): 140 of the first 200 items have a kept chain (EXP-0059's chains 150), so the
     11,185 items should give about 7,800 and one further block is likely.
  2. **General.** The same 1,000 math and 1,000 B examples as F2-8k (EXP-0059's kept answers, in
     its order), so H and F2-8k differ only in the factory chains and items.
- **Training:** EXP-0059's setup for F2-8k unchanged (EXP-0014's: all 24 blocks, embeddings
  frozen, AdamW 1e-5, 50 warm-up steps, cosine, batch 1, loss on the response, one epoch, seed 1,
  640-token sequences, 12 GiB budget, one checkpoint at the end).
- **Development step** (before any test item is run): H on EXP-0059's 446 development R base
  items, its 600 B development items and EXP-0074's 233 development flip twins. Reported beside
  F2-8k's (R 76.1, B 80.2; flip twins EXP-0074). Nothing is selected on it; H goes to test
  whatever it scores.
- **Test items** (test companies' releases accepted after 2026-06-30; the program reads them,
  Claude sees counts only):
  1. EXP-0059's R v1 test draw (1,503 base items) and its flip and hold twins, for H.
  2. **Prior-first items:** every R v1 test base item whose heading line puts the prior year
     first (EXP-0074's `order`; 291 items from 35 companies), for P0, F2-8k, H and T. The 21 of
     them in EXP-0059's draw are run again with the rest, so all four arms answer the same 291.
  3. Retention: EXP-0059's B test draw (3,000) and section A (300), for H.
- **Inference:** EXP-0059's (EXP-0050's standard instruction, thinking off, greedy, 512 tokens,
  forced answer at the cap, no calculator).
- **Grading and statistics:** EXP-0059's (`grade_r`, R score, company bootstrap with 10,000
  resamples, seed 20261124, the same weights for every arm). Flip rate: flip twins answered right
  among those whose base item the arm answered right; hold stability: hold twins answered as the
  base item; each computed within every resample, so differences are paired by company.
- **Hypotheses and decision rules:**
  - **HH1, the student reads the headings:** H's flip rate minus F2-8k's on the test twins;
    supported if the interval's lower bound is above 0.
  - **HH2, HF2's twin condition met:** H's flip rate and hold stability each no more than 5
    points below P0's (point estimates, as EXP-0059's HF2 (c): P0 49.3 and 67.9).
  - **HH3, no cost:** H minus F2-8k on the R score (all nine templates); supported if the lower
    bound is above −3 points.
  - **Descriptive:** R on the 291 prior-first items for the four arms (35 companies: no rule);
    flip rates and R by template; HF2 (a) and (b) for H; H's B and section A against F2-8k; the
    share of H's responses that write a year beside a figure; generated tokens; development.
- **Contamination label of the result:** clean (as EXP-0059).
- **Not in scope:** heading-swap augmentation (H3) and synthetic tables (H4), which would practise
  the twins or another source; a second seed; F3 (EXP-0077).
- **Estimated compute:** chains about 11 to 14 hours (about 12,200 items at 4 samples; 3,470 to
  4,500 samples an hour, pilot 3 and EXP-0059); training about 17.5 (F2-8k's took 17.3);
  development about 1; test about 5 (R 0.5, twins 1, prior-first items for four arms 1.5, B and
  section A 1.7, scoring under 0.5). About 35 to 38 hours, one MLX job at a time.

### VERDICT
- **Pre-registration commit:** approved 2026-12-03; script `cd5e902` pushed before the first
  chain. Run 2026-12-03 19:51 to 2026-12-05 11:10 by `queue`, complete, about 39 hours against
  35 to 38 estimated: chains and checks 14.4 hours, training 18.7 (67,264 s, peak 8.73 GiB),
  development 0.75, test 5.5. Output: `s1/exp0076/scores.json`, `dev.json`.
- **Data:** 11,000 balanced items plus the prior-first ones gave 7,991 items with a kept chain,
  9 short of 8,000, so one block of 1,000 was added (12,183 items, 48,732 samples): 8,745 items
  with a kept chain. Check 5 failed 7,101 samples; it bit most on mover (1,587 of 3,024),
  co-movement (1,098 of 4,060) and derived items (1,063 of 3,072), least on margin items (117
  and 132 of about 5,000). Set H: all 262 prior-first items with a kept chain, 7,738 others;
  6,317 of its 8,000 factory items are also in F2-8k's set; sequences 518 tokens median.
- **Development** (before any test item): H R 79.3 against F2-8k 76.1; B 79.3 against 80.2;
  flip rate on the 233 development twins 81.7 against 37.0; 92.2% of H's answers write a year
  beside a figure (F2-8k 28.9%).
- **Result** (test, R v1 draw, 1,503 base items; company bootstrap, EXP-0059's resamples):

  | Arm | R [95% CI] | Flip rate | Hold stability | Writes a year beside a figure | Tokens |
  |---|---|---|---|---|---|
  | P0 | 51.8 [49.5, 54.2] | 49.3 | 67.9 | 89.5% | 367 |
  | F2-8k | 72.5 [70.6, 74.4] | 37.6 | 92.3 | 29.3% | 104 |
  | H | 78.1 [76.1, 80.1] | 82.5 | 90.0 | 93.5% | 172 |
  | T (4B) | 82.6 [81.2, 84.0] | | | 85.4% | 363 |

- **Decision rules:**
  - **HH1 supported:** H's flip rate minus F2-8k's = 44.9 points [40.1, 49.6]. By template
    (F2-8k → H): R1.1 56.5 → 95.1, R1.2 4.0 → 85.5, R1.3 35.5 → 89.7, R1.4 31.3 → 68.9, R1.5
    27.1 → 69.8, R1.8 66.4 → 83.1.
  - **HH2 supported:** H's flip rate 82.5 and hold stability 90.0 against P0's 49.3 and 67.9.
    EXP-0059's HF2 twin condition, which F2-8k failed, is met.
  - **HH3 supported:** H minus F2-8k on R = +5.6 points [3.1, 8.2]; the rule asked only for a
    lower bound above −3.
- **Also reported:**
  1. **By template (F2-8k → H):** R1.1 73.1 → 74.7, R1.2 48.5 → 89.7, R1.3 87.5 → 91.0, R1.4
     70.0 → 76.6, R1.5 79.1 → 72.4, R1.6 91.5 → 70.3, R1.7 22.8 → 56.9, R1.8 82.0 → 83.8, R1.9
     97.6 → 87.4. The gain is R1.2 and R1.7 (on R1.7 H is far above the 4B, 13.2); R1.6, R1.9
     and R1.5 fall, R1.6 by 21 points. Not yet explained.
  2. **Prior-first items** (291 items, 35 companies, no rule): P0 45.2, F2-8k 56.1, H 72.1, T
     81.9; H − F2-8k +15.9 [1.4, 29.2].
  3. **HF2 for H:** held-out (R1.4, R1.5) H − P0 +14.9 [8.3, 21.3], in-family +29.5 [26.2,
     32.9]; (a) and (b) both met, so with HH2 every part of EXP-0059's HF2 holds for H.
  4. **Hold stability** falls a little against F2-8k: −2.3 [−4.3, −0.5].
  5. **Retention:** B test H 81.6, F2-8k 82.4, P0 60.3. Section A (100 items a source) H / F2-8k
     / P0: FinQA 23 / 29 / 38, CFA-easy 31 / 21 / 36, FinanceIQ 24 / 30 / 27.
  6. H writes 172 tokens an answer against F2-8k's 104 (the row lines); forced answers 0.2%.
- **Not established:** one training seed; the cause of the R1.6 and R1.9 losses; whether the
  gain comes from the note or from check 5's selection of chains (the arm changes both, and the
  items: 6,317 of 8,000 shared).
- **Contamination label:** clean.
- **Consequences:** the heading fix works: the student now follows the year headings, and the
  "reads by column position" account of EXP-0074 is supported. H is S for EXP-0077 (development
  R 79.3 against 76.1), which started on 2026-12-06. The R1.6 and R1.9 losses go to S1's report
  as an open item.

## S1-E029 (EXP-0073) — S1 room for on-policy distillation in the F2-8k student (2026-12-01)

### PRE-REGISTRATION
- **Status:** asked for by the owner on 2026-12-01 (choice A after EXP-0059: check F3's room on
  F2-8k first, and draft a fix for reading the period headings without running it; "这一步可以
  递交并且推送"). Before the commit: `exp0073_s1f_room_f2.py` is written and `check` passes: all
  446 greedy rows are present (146 open items); one batch of 8 samples on the first item takes
  12.2 seconds at 3.69 GiB, 8 distinct responses, and the same seed reproduces it. No other item
  has been sampled.
- **Claim under test:** none; EXP-0051's rule 2 applied to the student, as EXP-0051's
  consequences require before F3 starts ("F2's checkpoint gets the same check").
- **Items:** EXP-0059's development items, the v1 counterparts of EXP-0050's 450 development R
  base items (446; 146 on the open templates R1.7, R1.8 and R1.9). Development only; Claude may
  read them and the responses.
- **Arm and sampling:** EXP-0059's F2-8k checkpoint. EXP-0051's sampling exactly: EXP-0050's
  standard instruction, no tool, 512 tokens and the forced answer at the cap, temperature 0.7,
  top-p 0.95, 8 samples an item in one batch, seed 20261126 + item index. Greedy is F2-8k's
  development run in EXP-0059.
- **Decision rule:** room = pass@8 − greedy on the open templates (R score as EXP-0050). F3
  stays if room ≥ 10 points; otherwise F3 is dropped from S1's window.
- **Descriptive:** greedy, mean@8, maj@8 and pass@8 by template and overall (chance pass@8 shown
  on label templates); the room's 95% interval by company bootstrap; forced share, tokens and
  seconds a batch.
- **Contamination label:** clean (development companies, releases after 2026-06-30; F2-8k
  trained only on pre-cutoff releases of training companies).
- **Not in scope:** F3 itself (its own pre-registration), other arms, test items, twins.
- **Estimated compute:** 446 batches of 8, 5 to 12 seconds each: about 1 to 1.5 hours, one MLX
  job.

### VERDICT
- **Pre-registration commit:** `a46c6a4` (pushed before any item was sampled). Run 2026-12-01
  12:13 to 12:39 by `queue`, complete (446 items, 3,568 samples); 3.35 seconds a batch, 25
  minutes against 1 to 1.5 hours estimated. Output: `s1/exp0073/scores.json`.
- **Result** (R score as EXP-0050, development items; greedy / mean@8 / maj@8 / pass@8):

  | Template | Greedy | Mean@8 | Maj@8 | Pass@8 (chance) |
  |---|---|---|---|---|
  | R1.1 | 82.1 | 73.5 | 81.6 | 100 (96.1) |
  | R1.2 | 59.5 | 61.9 | 90.1 | 100 (90.0) |
  | R1.3 | 86.0 | 83.0 | 94.0 | 100 (99.6) |
  | R1.4 | 80.0 | 68.0 | 80.0 | 100 (99.6) |
  | R1.5 | 80.0 | 72.5 | 86.0 | 100 (99.6) |
  | R1.6 | 87.6 | 82.8 | 87.6 | 100 (96.1) |
  | R1.7 | 36.0 | 41.8 | 60.0 | 94.0 |
  | R1.8 | 76.1 | 65.5 | 78.3 | 95.7 |
  | R1.9 | 98.0 | 95.2 | 100 | 100 |
  | Open templates | 70.0 | | 79.4 | 96.6 [93.4, 99.3] |
  | All nine | 76.1 | 71.6 | 84.2 | |

- **Decision rule: F3 stays.** Room on the open templates = 96.6 − 70.0 = 26.6 points [20.6,
  32.6], at least 10 (EXP-0051 found 20.0 for the released 0.8B). Most of it is R1.7 (36 → 94)
  and R1.8 (76.1 → 95.7); R1.9 has almost none (98 → 100).
- **Also reported:**
  1. **Majority vote over 8 samples beats greedy by 8.1 points** (84.2 against 76.1 over the
     nine templates), most on R1.2 (59.5 → 90.1) and R1.7 (36 → 60). Single samples at 0.7 are
     worse than greedy (mean@8 71.6), so the gain is from agreement, not from sampling. At 3.35
     seconds a batch of 8, a majority answer takes about as long as one greedy answer from the
     released 0.8B (EXP-0059: 4.1 seconds an item).
  2. Pass@8 on label templates is at or near chance pass@8 and says nothing there, as in
     EXP-0051. Forced answers 0.1%; 118 generated tokens a sample.
- **Not established:** development items only (446, 200 companies); maj@8 was not registered
  and has not been run on test.
- **Contamination label:** clean.
- **Consequences:** F3 stays in S1's window, starting from the student chosen on development.
  A majority-of-8 arm is a candidate for the next pre-registration.

## S1-E025 (EXP-0059) — S1 main experiment: distilling financial analysis into the 0.8B (2026-11-27)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-11-27 ("a": approve as written, commit, push, run).
  Before the push only `fetch` (GSM8K's training split; frozen) and `devdraw` (a smoke test, no
  model; 446 of 450 counterparts) had run. The owner decided on 2026-11-27 ("A", all three choices
  as recommended): R1.7 stays in-family as R v1 builds it, against EXP-0057's rule; GSM8K's full
  training split is downloaded; the work so far is committed and pushed. R v1's test side was
  built on 2026-11-27 by EXP-0053 (counts in its record; Claude saw counts only). Also done:
  EXP-0070's and EXP-0071's pilots (numbers below) and EXP-0070's full pool. `exp0059_s1f_main.py`
  is written, and its `check` passes: every pool item's written gold grades right, and 7,473 GSM8K
  problems have a numeric answer. Generation at scale (chains, math, B answers) is the first step
  after approval and push, as EXP-0056 requires. The design comes from the approved re-plan
  (`research/design/s1_finance_distillation_replan.md`) with the owner's decisions of 2026-11-26
  (changelog: 640-token sequences, 2,000 and 8,000 examples, the plain 4B as teacher, 20% general
  data).
- **Claim under test:** a 0.8B trained on short, verified analysis chains written by a 4B, over
  many kinds of questions about earnings releases, learns reasoning rather than an answer format,
  carries it to two R families it never practised, and reaches a model 2.5 times its size. These
  are the re-plan's HF1 to HF3 (§4.3). HF4 (on-policy distillation) is not tested here; it gets
  its own pre-registration if time allows (EXP-0051 found room for it: pass@8 20 points above
  greedy on the open templates).
- **Why the answer is not obvious:** C and K2, trained on one answer layout, scored under 1 on R
  (EXP-0050). Variety of tasks rather than volume prevents that (stream 14a), and a close teacher
  helps below 3B (14b), but nothing is published for finance below 3.8B (14c). The training
  excerpts are short (about 300 tokens) and R's are long (median about 680), so a gain may not
  carry to R's inputs at all.
- **Arms** (every student starts from the released Qwen3.5-0.8B, revision `2fc06364…`; one
  training seed, 1):

  | Arm | What |
  |---|---|
  | P0 | The released 0.8B, no training |
  | P2B | The released Qwen3.5-2B (mlx-community 4-bit, `93760be4…`), no training |
  | T | The 4B (mlx-community 4-bit, `32f3e8ec…`), the teacher, no calculator |
  | F1 | Answers only: F2-8k's factory items, each with its gold answer written in the item's format, no chain |
  | F2-2k | Chains, 2,000 factory examples |
  | F2-8k | Chains, 8,000 factory examples (F2-2k's 2,000 among them) |
  | +avg | F2-8k averaged with P0 at a = 0.5; development only (EXP-0051, rule 1) |

  Every trained arm also gets general examples equal to a quarter of its factory examples (20% of
  its total): half math word problems with the released 0.8B's own right answer, half B training
  items with the 4B's standard right answer. F1 and F2-8k use the same factory items and the same
  general examples, so they differ only in the chain.
- **Training data** (EXP-0070, fixed before any training run):
  1. **Items.** EXP-0070's pool: 24,997 items (30,000 wanted; the sheets ran out) from 9,582
     releases of 1,352 training companies accepted before 2026-06-30 (EXP-0052, EXP-0054), made by
     EXP-0055's item maker with 300-token excerpts; diluted EPS and pre-tax income appear in no
     item. Several kinds are short of quota (whole-release table 315 of 2,100, margin level 1,644
     of 2,100). The pool's rank order runs ahead on easy kinds (its first 10,000 hold 17% growth
     items against a 10% quota), so items are taken in a balanced order: at each step the next
     item, in rank order, of the kind furthest behind its quota share (`balanced` in the script).
  2. **Chains.** The 4B with EXP-0071's teacher instruction (EXP-0070's BRIEF, and the
     derived-period method for derived items) on the first 11,000 items in balanced order, 4
     samples per item, kept by EXP-0071's checks (EXP-0056's four, with its arithmetic fix) and the
     640-token fit. One chain per item (the first kept sample), so every example is a distinct
     item. The items with a kept chain are put in balanced order again; F2-8k takes the first
     8,000, F2-2k the first 2,000 of those. Pilot (200 items): 84% of
     items have a kept chain; kept sequences 479 tokens median; table items almost never have one
     (0 of 2), so F1 and F2 hold almost no table items.
  3. **F1's targets.** The item's gold written in its format (\boxed{}, an "Answer:" line, JSON,
     one sentence, or one line per condition), numbers at the precision the tolerance implies.
  4. **General.** Math: the first 2,400 problems of GSM8K's training split in EXP-0070's seeded
     order. The split has 7,473 problems, every one with a numeric answer; it is Hugging Face
     `openai/gsm8k` revision `740312ad…`, MIT licence. `fetch` downloaded it on 2026-11-27 with
     the owner's approval to `external/gsm8k/`: parquet sha256 `ea82612e…`, jsonl `6043ef64…`.
     Each problem gets the released 0.8B's greedy answer under EXP-0071's brief instruction,
     kept if right. F1 and F2-8k take the first 1,000 problems with a kept answer, F2-2k the
     first 250 of them (pilot: 143 of 300 right, so 1,000 need about 2,100 problems). B: 1,500 of
     EXP-0014's B training items in EXP-0070's seeded order answered by the 4B; the first 1,000
     kept for F1 and F2-8k, the first 250 for F2-2k (pilot: 144 of 200 kept).
- **Training:** EXP-0014's setup. All 24 blocks trained, embeddings frozen; AdamW, learning rate
  1e-5, linear warm-up over 50 steps, cosine decay to the last step; batch 1; gradient
  checkpointing; loss on the response only; one epoch; examples shuffled once with seed 1; 12 GiB
  memory budget; one checkpoint at the end. About 30 hours for the three arms (EXP-0058: 405
  sequences an hour at 640 tokens, 680 at 512; pilot sequences 479 tokens median).
- **Development step** (before any test item is run): every trained arm and +avg on the v1
  counterparts of EXP-0050's 450 development R base items (446: 4 R1.8 items fall to v1's margin
  rule) and EXP-0007's 600 B development items, set up as on test. Used only to pick the student
  for HF3 (the higher development R score of F2-2k and F2-8k) and to report +avg. A trained arm
  more than 10 points under P0 on B development is reported, and still tested.
- **Test items** (test companies' releases accepted after 2026-06-30; the program reads them,
  Claude sees counts only):
  1. **R v1 base items:** a fresh seeded draw of 167 per template (1,503 in all), at most one item
     per company per template. In-family templates: R1.1, R1.2, R1.3, R1.6, R1.7, R1.8, R1.9.
     Held out of the factory: R1.4 (EPS against net income) and R1.5 (tax line). R1.7 is R v1's
     wording, which EXP-0057's rule did not keep; the owner kept it in-family on 2026-11-27. Every
     plain model is near its floor there (EXP-0050: 4B 10, B0 2), and the factory's derived items
     are where a student could learn what to compute.
  2. **Twins:** the flip and hold twins of every drawn base item that has them, for P0 and F2-8k
     only.
  3. **Retention:** B, EXP-0014's 3,000-item test draw; section A, EXP-0014's 300 items (100 each
     of FinQA, CFA-Easy and FinanceIQ).
- **Inference:** for every arm, EXP-0050's B0 setup on R: its standard instruction ("Reason
  briefly, then give the final answer in \boxed{}."), thinking off, greedy, 512 tokens, a forced
  answer at the cap, no calculator. B and section A as P0 in EXP-0014.
- **Grading and statistics:** EXP-0050's `grade_r` and R score (the mean over templates of
  balanced accuracy for labels, accuracy otherwise). In-family score: the mean over the seven
  in-family templates; held-out score: the mean over R1.4 and R1.5. 95% intervals by company
  bootstrap, 10,000 resamples, seed 20261124, the same weights for every arm, so differences are
  paired.
- **Hypotheses and decision rules:**
  - **HF1, reasoning beyond format:** F2-8k minus F1 on the in-family score; supported if the
    interval's lower bound is above 0.
  - **HF2, a framework, not a template:** supported if (a) F2-8k minus P0 on the held-out score
    has its lower bound above 0, (b) that held-out gain is at least half of F2-8k's in-family gain
    over P0 (point estimates), and (c) F2-8k's flip rate (flip twins answered right, among those
    whose base item the arm answered right) and hold stability (hold twins answered as the base
    item) are each no more than 5 points worse than P0's (point estimates, as EXP-0050).
  - **HF3, better than its size:** the student chosen on development minus P2B on the R score
    (all nine templates); supported if the lower bound is above −3 points.
  - **Descriptive:** F2-8k against F2-2k; each arm's B and section A accuracy against P0; T minus
    the best student; scores by template; how often each arm's box holds the right kind of
    answer; generated tokens; +avg on development; HF1's difference on the six in-family
    templates other than R1.7, which is kept against EXP-0057's rule.
- **Contamination label of the result:** clean. Test companies, releases accepted after
  2026-06-30; the released checkpoints predate that date; students are trained only on
  pre-cutoff releases of training companies, and the teacher sees only those.
- **Not in scope:** on-policy distillation (F3), a second seed, the 9B teacher, thinking on,
  hints, LoRA, any test item in training or development.
- **Estimated compute:** generation about 10 hours (chains 11,000 items at 4 samples, 4,900
  samples an hour, about 9; B 1,500 items; math 2,400 problems, about 15 minutes); training
  about 30; development about 4; test about 28 (R base items 1,503 for six arms about 13, twins
  about 7, B and section A about 6, scoring and bootstrap under 1). One MLX job at a time.

### VERDICT
- **Pre-registration commit:** `69dc8d2` (pushed before any chain was written). Run 2026-11-27
  23:13 to 2026-11-30 20:45 by `queue`, every step complete. 69.5 hours against 72 estimated:
  generation 10.5 (chains 9.7 at 4,528 samples an hour; math 14 minutes; B 30 minutes), training
  35.7 (F2-8k 17.3, F1 14.0, F2-2k 4.3; peak 8.72 GiB), development 3.2, test 20.2. Output:
  `s1/exp0059/scores.json`.
- **Training data as built:** chains on 11,000 items, 44,000 samples; 8,675 items (79%) with a
  kept chain (pilot 84%), kept sequences 496 tokens median (90th percentile 561). Derived items
  441 of 689 with a kept chain; whole-release table 1 of 315, so F1 and F2 hold one table item.
  F1 and F2-8k hold the same 8,000 factory items (ids hash `9b1684ea…`), 1,000 math and 1,000 B
  examples; F2-2k 2,000, 250 and 250. Sequences: F2-8k 491 tokens median, F1 413. Math: the
  0.8B's greedy answer right on 1,227 of 2,400 GSM8K problems (96 at the cap). B: 1,062 of 1,500
  kept (372 at the cap).
- **Development** (446 R v1 items, 600 B items): R / B: F1 32.4 / 79.3; F2-2k 59.0 / 76.2; F2-8k
  76.1 / 80.2; +avg 67.9 / 85.7; P0 50.0 / 57.2. HF3's student is F2-8k. No trained arm is more
  than 10 points under P0 on B.
- **Result, test** (1,503 R v1 base items, 167 a template, 905 companies; R is the mean over the
  nine templates; 95% intervals by company bootstrap):

  | Arm | R | In-family | Held-out | Valid box | Forced | Tokens a response |
  |---|---|---|---|---|---|---|
  | P0: 0.8B as released | 51.8 [49.5, 54.2] | 49.6 | 59.6 | 97.3% | 13.8% | 367 |
  | P2B: 2B as released | 63.4 [61.4, 65.4] | 62.1 | 68.0 | 99.8% | 13.2% | 358 |
  | T: 4B, the teacher | 82.6 [81.2, 84.0] | 81.5 | 86.5 | 99.9% | 10.3% | 363 |
  | F1: answers only | 30.3 [28.4, 32.2] | 29.6 | 32.9 | 69.5% | 1.9% | 253 |
  | F2-2k: chains, 2,000 | 59.8 [57.9, 61.7] | 57.3 | 68.3 | 99.2% | 0.1% | 107 |
  | F2-8k: chains, 8,000 | 72.5 [70.6, 74.4] | 71.9 | 74.5 | 99.5% | 0.0% | 104 |

  By template (P0 / P2B / T / F1 / F2-2k / F2-8k): R1.1 66.9 / 65.0 / 90.3 / 20.8 / 50.3 / 73.1;
  R1.2 47.9 / 80.9 / 98.2 / 19.6 / 37.6 / 48.5; R1.3 65.9 / 58.0 / 84.4 / 20.3 / 81.4 / 87.5;
  R1.4 (held out) 66.4 / 67.1 / 83.8 / 29.9 / 67.1 / 70.0; R1.5 (held out) 52.7 / 68.9 / 89.2 /
  36.0 / 69.5 / 79.1; R1.6 57.6 / 86.5 / 96.4 / 33.1 / 70.4 / 91.5; R1.7 0.6 / 1.8 / 13.2 / 1.8 /
  14.4 / 22.8; R1.8 55.1 / 55.1 / 89.2 / 25.7 / 61.7 / 82.0; R1.9 53.3 / 87.4 / 98.8 / 85.6 /
  85.6 / 97.6.
- **Decision rules:**
  1. **HF1 supported.** F2-8k − F1 on the in-family score: +42.3 [39.6, 45.0]; without R1.7
     +45.8 [42.9, 48.9]. About half of it is F1 falling under P0 (in-family 29.6 against 49.6):
     answer-only training hurts the 0.8B as it did C and K2 in EXP-0050, though less (R 30.3
     against under 1). F2-8k's own in-family gain over P0 is +22.3 [19.1, 25.5].
  2. **HF2 not supported, on condition (c).** (a) F2-8k − P0 on the held-out score: +15.0 [8.4,
     21.7], met. (b) 15.0 is at least half the in-family gain (11.2), met. (c) Flip rate 37.6
     against P0's 49.3, 11.7 points worse, not met; hold stability 92.3 against 67.9, met. Of
     the held-out gain, R1.5 (tax line) gives +26.4 and R1.4 (EPS against net income) +3.6.
  3. **HF3 supported.** F2-8k − P2B on R: +9.1 [6.5, 11.6], lower bound above −3. The 0.8B
     student is ahead of the released 2B.
- **Descriptive (registered):**
  1. **Data size.** F2-8k − F2-2k: +12.7 [10.2, 15.2].
  2. **Teacher.** T − F2-8k: +10.2 [7.7, 12.5]. F2-8k closes two thirds of the gap from P0 to the
     teacher (20.7 of 30.8 points). On R1.7 the student is above its teacher (22.8 against
     13.2): the derived-period method was in the teacher's instruction for derived items, and
     the student learned to use it from the chains without seeing it.
  3. **Twins** (F2-8k against P0; 818 flip, 1,503 hold, 501 mirror twins): flip rate 37.6 /
     49.3, hold stability 92.3 / 67.9, mirror contradiction 19.6% / 35.9%. On hold and mirror
     twins F2-8k is near the 4B's development figures in EXP-0050 (91.6, 17.3%); on flip twins
     it is far from them (78.8).
  4. **Retention.** B test (3,000 items; B training items are in every trained arm's data): P0
     60.3, F1 79.2, F2-2k 75.0, F2-8k 82.4. Section A (100 items a source; a difference under
     about 13 points is within noise): FinQA P0 38, F1 4, F2-2k 27, F2-8k 29; CFA-Easy 36, 21,
     39, 21; FinanceIQ 27, 28, 33, 30. F1 answers section A in a few words and loses FinQA.
  5. **Operations.** The F2 arms write about 105 tokens a response against P0's 367 and are never
     forced at the cap; F2-8k ran the 1,503 R items in 31 minutes against P0's 103. F1's box
     holds a valid answer on 69.5% of items (38.9% on R1.3).
  6. **+avg on development:** R 67.9 against F2-8k's 76.1, B 85.7 against 80.2: averaging with
     the released weights trades about 8 R points for 5.5 B points.
- **Also reported, exploratory** (EXP-0072, a count-only reading written after the scores):
  1. **The student keeps its answer when only the headings change.** A flip twin swaps the two
     years in the column headings. On flip twins whose base it answered right, F2-8k (P0) is
     right on R1.1 56.5 (58.7), R1.2 4.0 (42.5), R1.3 35.5 (33.7), R1.4 31.3 (61.7), R1.5 27.1
     (51.2), R1.8 66.4 (52.6), and gives the base's answer again on 82.7% of R1.2 twins, 68.7%
     of R1.4's and 72.9% of R1.5's. So F2-8k reads which column is the current period from its
     position or from the release's words, not from the headings. Releases put the current
     period first, so base items reward that; the twins expose it. Hold twins: F2-8k gives the
     base's answer on 79.0% (R1.7) to 100% (R1.9) by template, P0 on 51.5% to 82.6%.
  2. **HF1 is not a box-format effect only.** On the 849 of 1,169 in-family items where F1's box
     holds a valid answer, accuracy is F1 41.3, P0 46.8, F2-8k 72.7 (R score 40.1 against
     72.4). The subset is selected by F1's behaviour, so this is indicative.
  3. **Label use.** On R1.2 F2-8k answers "both rose" on 76 of 167 items (gold 42) and
     "revenue fell and operating income rose" on 11 (gold 42); T gives each label 40 to 43
     times. On R1.1 it answers "flat" on 83 (gold 55). R1.3 to R1.6: every arm's labels are near
     the gold shares.
- **Not established:** one training seed. F1 and F2 differ in the chain and, with it, in
  sequence length and in the target's layout (F1's targets keep the factory item formats, while
  R asks for \boxed{}), so HF1 compares chains with gold in the item's format, as registered.
  Twins were run for P0 and F2-8k only, so the teacher's flip rate on test is not known (EXP-0050
  measured it on development v0 items). The flip twin changes the headings only.
- **Leakage sign-off:** the program read the test items; Claude saw counts and aggregates
  (`scores.json`, `test_draw.json`, EXP-0072's readout). One slip: the readout's first run
  printed the free answers four arms gave on R1.9 test items where they did not answer "cannot
  be determined" (about 100 numbers, most of them P0's), without item text; R1.9's gold is the
  same for every item. The readout now counts such answers without showing them. No model
  labelled an item; no test item was used in training or development.
- **Contamination label:** clean.
- **Consequences:** chains, not answers, carry the 4B's analysis into the 0.8B (HF1), and the
  student beats a model 2.5 times its size on releases after the cutoff (HF3). The "framework"
  claim (HF2) fails on reading the period headings: the student learned the usual column order
  rather than the headings, which the factory's real excerpts never contradict. The next step
  (F3 on-policy, a factory that varies column order, or both) is the owner's choice.

## S1-E017 (EXP-0051) — S1 re-plan diagnostics: weight averaging and the 0.8B's sampling ceiling (2026-11-26)

### PRE-REGISTRATION
- **Status:** draft, 2026-11-26. Asked for by the owner on 2026-11-26 ("全案推荐来": decision 4 of
  `research/design/s1_finance_distillation_replan.md` §5, run the two diagnostics now). Before
  the commit: the script is written (`exp0051_s1f_diagnostics.py`) and `check` passes. Averaging
  at a = 0 equals the released 0.8B and at a = 1 equals K2, tensor by tensor (maximum difference 0).
  At a = 1 it reproduces K2's EXP-0050 response on the first R item and EXP-0017's on the first B
  item. One batch of 8 samples takes 9.4 seconds at 6.1 GiB and is reproduced by its seed. No
  other item has been run. Approved by the owner 2026-11-26 ("a": commit, push, run).
- **Claim under test:** descriptive, not a hypothesis (re-plan §4.4). Two questions that set the
  main experiment's arms before it is pre-registered:
  1. Is the format lock of C and K2 (EXP-0050: a number boxed on label items, R under 1) cheap to
     repair by averaging their weights with the released model, without losing what they learned
     on B?
  2. How much better than its greedy answer does the released 0.8B get when sampled? On-policy
     distillation at 0.6B stays below the starting student's pass@n in all 27 settings of Li et
     al. 2026 (`research/literature/papers/li-2026-on-policy-distillation-small-scale.md`), so this
     bounds what F3 can add without off-policy data.
- **Why the answer is not obvious:** averaging is the best forgetting trade-off among the methods
  compared at 3B (stream 14b §2), but C and K2 were fully fine-tuned and their R failure is a
  learned output format, which may survive at any a that keeps their B gain. Sampling may only
  add guessing on label items, which is why the ceiling is read on the open templates.
- **Sample and scope, fixed here:**
  1. **Items.** EXP-0050's 450 plain development R base items (draw hash
     `4e7f3b2f…6258`) and EXP-0007's 600 B development items (v0.2). No twin, hint, test or new
     item.
  2. **Diagnostic 1, averaged arms**, in this order: K2 at a = 0.25, 0.5, 0.75 and C at a = 0.5,
     with W = (1 − a)·W_base + a·W_trained over every tensor in the checkpoint (EXP-0014's D3-s1
     and EXP-0017's K2-s1, the chosen epochs), computed in float32 and stored in the checkpoint's
     dtype. On R exactly as C and K2 in EXP-0050 (terse instruction with "final answer", inline
     calculator, 512 tokens, forced answer, greedy). On B exactly as C and K2 on B (terse
     instruction, inline calculator, 160 tokens, forced answer, greedy).
  3. **Diagnostic 2, samples.** The released 0.8B as B0 in EXP-0050 (standard instruction with
     "final answer", no tool, 512 tokens, forced answer greedy), 8 samples per R base item at
     temperature 0.7 and top-p 0.95 (EXP-0014's sampling), seed 20261126 plus the item's index,
     one batch of 8 per item (`mlx_lm.batch_generate`). 3,600 responses.
  4. **References already on disk:** B0, C, K2 and 4I plain R responses (EXP-0050); B0, C and K2
     B responses (EXP-0011, EXP-0016, EXP-0017). Their scores: R 55.9, 0.9, 0.7, 82.2; B 57.2,
     87.5, 89.3.
- **Method and grading:** EXP-0050's `grade_r` and R score (the mean over templates of balanced
  accuracy for labels, accuracy otherwise); B by `exp0010.grade`. 95% intervals by company
  bootstrap, 10,000 resamples, seed 20261124 (EXP-0050's), shared by every arm so differences are
  paired. For samples: per item, the share of the 8 that are right; pass@8 (any right); maj@8
  (the most frequent answer, ties to the earliest sample), each put through the same R score.
  For label templates the chance pass@8, 1 − (1 − 1/m)^8, is shown beside it.
- **Decision rules** (not hypothesis tests):
  1. **Repair.** An averaged arm repairs the lock if its R score is at least B0's minus 5 points
     and its B accuracy at least its source checkpoint's minus 3 points. If any arm does, "+avg"
     is a full arm of the main experiment (tested with the others), and the general and B items
     mixed into F1 to F3 are set at 10%. If none does, "+avg" is reported on development only, and
     the mix is set at 20%.
  2. **Room for on-policy.** On the open templates (R1.7, R1.8, R1.9: a number or "cannot be
     determined", no options to guess), let room = B0's pass@8 − B0's greedy score. If room is at
     least 10 points, F3 stays in the plan as designed and F2's checkpoint gets the same check
     before F3 starts. If it is below 10, F3 is the first arm cut (it already is) and the owner is
     told that this evidence points against it before any on-policy code is written.
- **Also reported, descriptive:** each arm by template; the share of label items whose box holds a
  number; forced rates and generated tokens; for samples, mean@8 and maj@8 against greedy for
  every template and B0's pass@8 on the open templates against 4I's greedy score there; seconds
  per batch (the data factory's speed estimate). Claude reads development responses to explain
  the numbers.
- **Contamination label of the result:** clean. Development companies, releases accepted after
  2026-06-30; the released checkpoint predates that date, C and K2 were trained only on
  pre-cutoff releases of training companies; no model labels any item.
- **Not in scope:** test items, twins, hints, other values of a, averaging the 4B, a second seed,
  thinking on, any training.
- **Estimated compute:** averaged arms at most B0's 4.3 seconds an R item and about 1 second a B
  item: at most 45 minutes each, 3 hours for four; samples about 10 seconds a batch, 1.3 hours.
  About 4 to 4.5 hours, one MLX job. EXP-0052's network pull runs beside it and uses no MLX.

### VERDICT
- **Pre-registration commit:** `e6fd926` (pushed before any arm ran). Run 2026-11-26 15:32 to
  17:43 by `queue`, every arm complete (450 R and 600 B responses each; 3,600 samples). 2.2 hours
  against 4 to 4.5 estimated: averaged arms about 15 minutes each, samples 8.34 seconds a batch
  of 8. Output: `s1/exp0051/scores.json`.
- **Result, averaging** (R: mean over the nine templates, development base items, plain; B:
  accuracy on the 600 B development items; 95% intervals, company bootstrap as EXP-0050; the
  averaged arms run as C and K2 ran in EXP-0050, terse prompt and inline calculator):

  | Arm | R | R − B0 | B | B − source | Label items boxing a number |
  |---|---|---|---|---|---|
  | B0: 0.8B as released | 55.9 [51.5, 60.2] | — | 57.2 | — | 0% |
  | K2 (a = 1, EXP-0050) | 0.7 | −55.2 | 89.3 | — | 100% |
  | K2@0.75 | 2.7 [1.3, 4.3] | −53.2 [−57.8, −48.3] | 90.5 | +1.2 [−0.5, +2.8] | 91.7% |
  | K2@0.5 | 25.9 [22.1, 30.1] | −30.0 [−35.8, −23.7] | 85.0 | −4.3 [−7.1, −1.7] | 15.0% |
  | K2@0.25 | 25.8 [22.0, 29.7] | −30.1 [−35.7, −24.3] | 74.2 | −15.2 [−19.1, −11.4] | 0% |
  | C@0.5 | 22.6 [19.4, 25.8] | −33.3 [−38.6, −28.0] | 83.5 | −4.0 [−6.4, −1.7] | 34.0% |

  By template (K2@0.25 / K2@0.5 / C@0.5): R1.1 50.2 / 29.8 / 27.9; R1.2 26.8 / 19.6 / 13.5;
  R1.3 26 / 52 / 40; R1.4 38 / 48 / 44; R1.5 28 / 52 / 48; R1.6 43.2 / 12.1 / 0; R1.7 2 / 6 / 6;
  R1.8 18 / 14 / 24; R1.9 0 / 0 / 0.
- **Result, sampling B0** (8 samples an item at temperature 0.7, top-p 0.95; greedy = EXP-0050's
  plain run): open templates (R1.7, R1.8, R1.9) greedy 42.0, pass@8 62.0 [57.8, 65.9], 4I's
  greedy 65.3. By template, greedy / mean@8 / maj@8 / pass@8 (4I): R1.7 2 / 1 / 0 / 4 (10); R1.8
  56 / 32.5 / 46 / 82 (88); R1.9 68 / 68.2 / 96 / 100 (98). On the label templates pass@8 is 92 to
  100, at or under chance pass@8 (90 to 99.6), so it says nothing there, as expected. Over all
  templates: greedy 55.9, mean@8 47.3, maj@8 59.0. 30.6% of samples reached 512 tokens without a
  box and took the forced answer; 404 generated tokens a sample on average.
- **Decision rules:**
  1. **Repair: no arm repairs.** The best R score of an averaged arm is 25.9 (K2@0.5), 30 points
     under B0 (the rule asks for at most 5), and the one arm that holds B (K2@0.75, +1.2) keeps
     the lock (R 2.7). So "+avg" is reported on development only, and the general and B items
     mixed into F1 to F3 are set at 20%.
  2. **Room for on-policy: 20 points, so F3 stays.** pass@8 − greedy on the open templates =
     62.0 − 42.0 = 20.0 (at least 10). F2's checkpoint gets the same check before F3 starts. The
     room is below the teacher (62.0 against 65.3) and lies on R1.8 and R1.9; R1.7 has none (4
     against 2), which is the wording problem EXP-0057 probes.
- **Also reported, read from development responses:**
  1. **Averaging brings back the label words, not the reasoning.** On R1.9 every averaged arm
     boxes a figure from a nearby row in K2's "Row; Column; Calculation" layout and never answers
     "cannot be determined" (0 of 50 each). On label items the box holds a label word again (0 to
     34% numbers, against 97 to 100% for C and K2), but mostly the same one: K2@0.5 boxes
     "expanded" on 30 of 50 R1.1 items. Between a = 0.25 and 0.5 the R score does not move (25.8,
     25.9) while B gains 11 points; above 0.5 R collapses. Averaging trades B for R along one line
     rather than undoing format specialisation.
  2. **B0's errors on R1.9 are unstable.** Majority over 8 samples lifts R1.9 from 68 to 96: the
     released 0.8B usually knows when a figure is absent but does not say so every time.
  3. **Sampling at 0.7 costs accuracy** (mean@8 47.3 against greedy 55.9), and 30.6% of samples
     run out of tokens, so on-policy rounds need a longer cap or a terser student prompt.
- **Not established:** the comparison with B0 mixes weights and prompt (averaged arms used the
  terse prompt, B0 the standard one), as registered; no averaged arm was run with B0's prompt.
  One seed of each source checkpoint.
- **Contamination label:** clean.
- **Consequences:** the main pre-registration mixes 20% general and B items into F1 to F3, keeps
  F3 (subject to F2's own check) and reports "+avg" on development only. No general instruction
  data is on disk; its source is a choice for that pre-registration.

## S1-E016 (EXP-0050) — S1 reasoning exam, step R-b: headroom on development section R items (2026-11-24)

### PRE-REGISTRATION
- **Status:** draft, 2026-11-24. The owner asked for R-b's pre-registration after EXP-0019 was
  committed ("A"). Before the commit: the script is written (`exp0050_s1r_headroom.py`), its
  checks pass (15 grader cases, 6 figure-matching cases, and EXP-0018's 22 parser cases), the draw
  is made (ids only, no model run), and `score` was dry-run on synthetic responses in a scratch
  folder. No model is run before the owner approves and the commit is pushed. Approved by the
  owner 2026-11-24 ("A": approve, commit, push, run).
- **Claim under test:** descriptive, not a hypothesis (design §6, step R-b). On development items
  of section R: how far the distilled 0.8B is behind the 4B when the task needs several facts and
  a rule rather than one lookup or one calculation; whether a one-line hint closes that distance;
  how each model handles the twins; whether any template's gold looks wrong; and how large R-c's
  test must be. R-c's hypotheses are written from this run.
- **Why the answer is not obvious:**
  - On B development items the gap is small: 4I − K2 = 1.5 points (90.8 against 89.3, the
    responses already on disk). R items need two to six figures, and the 0.8B's main B error is
    reading the wrong column, which R makes it do several times per item.
  - The distilled 0.8B arms were trained to box one number. R mostly asks for a label, so C and
    K2 may lose to format rather than to reasoning; the untrained 0.8B (B0) shows that cost.
  - Hints may help the small model most, or not at all (design §7).
  - The 4B itself may be weak on some templates. That is either a gold problem or a ceiling for
    R-d's teacher, and only reading answers tells which.
- **Sample and scope, fixed here before looking:**
  1. **Items.** Section R v0 development items (EXP-0019, `exam_r_v0/items_dev.jsonl`) from
     releases accepted after 2026-06-30 (3,017 base items). Question phrasing p1 only (as B's
     development items); p2 is kept for R-c.
  2. **Draw.** 50 base items per template, nine templates. Items are ordered by SHA-256 of
     `"exp0050:" + id` and taken in round robin over the gold label (label templates) or the
     variant (R1.7, R1.8, R1.9), so labels are as balanced as the pool allows. An item is
     skipped if its company already has 2 items of the template or its release already has one.
     Result (made 2026-11-24, no model run): 450 base items from 202 companies, every template 50,
     40 to 48 companies each; R1.6 has 7 R&D golds (all the pool allows after the caps). SHA-256 of
     the base ids in draw order `4e7f3b2fe9e12ef38135cfac7cdcedf9279b0023078a6d5115a247ffbb916258`.
  3. **Conditions.** *plain*: the 450 base items. *hint*: the 400 base items of R1.1 to R1.8, with
     `Hint: <the template's hint>` after the question (R1.9 has none). *twin*: every twin of the
     base items, no hint: 237 flip, 450 hold, 150 mirror; SHA-256 of their ids
     `43c233e4b245dee036acfb3265b1216f93a44e35165d7cb41aa2f49e0d7661e2`. 1,687 responses per arm.
- **Method and baseline:**
  1. **Arms**, the S1 checkpoints already on the drive, no download:
     - **4B**: Qwen3.5-4B (4-bit, EXP-0014's revision), no tool;
     - **4I**: the 4B with EXP-0018's calculator, inline rule only;
     - **B0**: Qwen3.5-0.8B as released, no tool;
     - **C**: EXP-0014's D3-s1 (its chosen epoch) with the calculator, inline rule only;
     - **K2**: EXP-0017's K2-s1 (its chosen epoch) with the calculator, inline rule only.
     One seed per distilled arm. The chained rule is off for every arm (it never fired for the
     0.8B; EXP-0018).
  2. **Prompts.** The arm's own instruction from B, with "final number" changed to "final answer":
     4B, 4I and B0 `Reason briefly, then give the final answer in \boxed{}.`; C and K2 the terse
     instruction with the same change. No other change.
  3. **Decoding.** Thinking off, greedy, at most 512 generated tokens for every arm (inserted
     values free), then EXP-0007's forced answer if no box was written. One MLX job, within
     12 GiB. Run order B0, C, K2, 4B, 4I; within an arm plain, hint, twin.
  4. **Grading** by rule (`grade_r`). Labels: the last box, normalised (LaTeX text commands,
     case and punctuation removed), must equal one option, or contain exactly one option as a
     phrase; anything else is invalid and wrong. "cannot be determined" anywhere in the box is that
     answer. Numbers: EXP-0010's `read_number` and the item's tolerance.
  5. **Score.** Per template: balanced accuracy (the mean of the per-label accuracies) for label
     templates, accuracy for R1.7, R1.8 and R1.9. The R score is the mean over templates. Raw
     accuracy is reported beside it.
  6. **Baselines.** Chance (one over the number of options; a constant answer scores the same
     balanced accuracy) and the majority class, per label template. Code on XBRL scores 100 by
     construction.
  7. **Intervals.** 95%, bootstrap over companies, 10,000 resamples, seed 20261124. Every arm and
     both sections share the same resamples, so differences are paired.
  8. **B reference.** Each arm's responses on the 600 B development items, already on disk, graded
     by `exp0010.grade`: 4B and B0 from EXP-0011, 4I from EXP-0016's run made before the chained
     rule existed, C from the same EXP-0016 run, K2 from EXP-0017's development run of its chosen
     epoch. Their caps were B's (160 tokens for C and K2, 256 for B0, 512 for the 4B).
- **Criteria** (decision rules, not hypothesis tests):
  1. **R-d gate.** R-d (distillation on R) is put to the owner only if 4I − K2 on the plain R
     score is at least 5.0 points and the 95% interval lies above 0. Otherwise it is not proposed,
     and R-c is run as the main result.
  2. **Item validity.** A template is flagged if the better of 4B and 4I scores below 60 on it,
     or if more than 20% of its base items are wrong for all five arms. Claude reads up to 10 such
     items per flagged template, with their responses, and sorts them into wrong gold, ambiguous
     question, or model error. A template with a wrong gold is fixed forward by a new builder
     before R-c and stays out of R-c until then.
  3. **Ceiling and floor** (S1 plan §3, rule 7). A template on which a model scores above 95 or
     below 20 is dropped from that model's contrasts in R-c.
  4. **R against B.** For 4I − K2, 4I − C and 4B − B0: the gap on R (plain), the gap on B, and
     their difference, with intervals. Descriptive; it sets R-c's hypothesis and its margin. The R
     score is balanced and B's is plain accuracy, so the raw-accuracy gap on R is shown too.
  5. **R-c size.** For 4I − K2 and 4I − C: d, the share of plain base items on which the two
     disagree on correctness, and DE, the company-bootstrap variance of the paired difference over
     its independent variance. n = DE × (z(1 − 0.0125/2) + z(0.80))² × d / 0.03². The larger n is
     R-c's number of base test items. If it is above 3,000, the owner decides before R-c is
     pre-registered (the 4B arms cost about 7 seconds an item).
- **Also reported, descriptive:**
  - every arm by template and condition; the hint gain (hint − plain, R1.1 to R1.8) with
    intervals;
  - twins: accuracy on each kind; on flip twins, the share answered right when the base was
    right; on hold twins, the share with the same answer as the base; on mirror twins, the
    contradiction rate (the same label for both questions);
  - step accuracy on plain base items: the share of the step chain's figures that appear in the
    response (as shown, or divided or multiplied by 1,000), and right answers written with
    figures missing;
  - forced and invalid rates, the share of responses with a calculator call, generated tokens,
    and the share of responses longer than 160 tokens (the distilled arms' B cap);
  - seconds per item, hours, peak memory.
  Claude reads development responses (all of them are development) to explain the gaps.
- **Contamination label of the result:** clean. Development companies, releases accepted after
  2026-06-30; the released checkpoints predate that date, and the distilled ones were trained
  only on pre-cutoff releases of training companies; no model labels any item.
- **Not in scope:** test items (R-c); the p2 phrasing; a second seed of C and K2; thinking on;
  a code baseline that reads the release text through the B parser (deferred to R-c, where it is
  reported beside the models); section A; any training.
- **Estimated compute:** from B development timings (4B 4.7 s an item at 465 prompt tokens, B0
  2.7 s, C and K2 0.7 s) scaled to R's longer excerpts: 4B and 4I about 3.3 hours each, B0 about
  1.6 hours, C and K2 about half an hour each. About 9 hours in all.

### VERDICT
- **Pre-registration commit:** `43cb4f5` (pushed before any arm ran). Run 2026-11-24 18:00 to
  2026-11-25 04:10 by `queue`, every arm complete (1,687 responses each). 10.1 hours of
  generation, against 9 estimated (B0 2.1, C 0.5, K2 0.5, 4B 3.3, 4I 3.7); peak 3.5 GiB. Output:
  `s1/exp0050/scores.json`.
- **Result** (plain R score: mean over the nine templates of balanced accuracy or accuracy, %;
  95% intervals, company bootstrap, 10,000 resamples; B = the arm's accuracy on B development
  items, from disk):

  | Arm | R, plain | Raw accuracy | Hint − plain (R1.1–R1.8) | B |
  |---|---|---|---|---|
  | B0: 0.8B as released | 55.9 [51.5, 60.2] | 55.8 | +1.9 [−3.8, +7.7] | 57.2 |
  | C: D3-s1 + calculator | 0.9 [0.2, 1.8] | 0.9 | +0.2 [−0.7, +1.3] | 87.5 |
  | K2: K2-s1 + calculator | 0.7 [0.0, 1.5] | 0.7 | −0.5 [−1.3, 0.0] | 89.3 |
  | 4B, no tool | 82.0 [79.3, 84.6] | 82.0 | +8.5 [+4.7, +12.1] | 91.2 |
  | 4I: 4B + calculator | 82.2 [79.5, 84.9] | 82.2 | +11.0 [+7.6, +14.3] | 90.8 |

  By template, plain (B0 / 4B / 4I; C and K2 are 0 on every template but R1.7, where they score 8
  and 6): R1.1 margin direction 63.6 / 89.7 / 91.8; R1.2 operating leverage 52.4 / 100 / 100;
  R1.3 cost against sales 68 / 84 / 82; R1.4 EPS against net income 66 / 80 / 82; R1.5 tax line
  50 / 92 / 88; R1.6 biggest mover 77.4 / 100 / 100; R1.7 derived period 2 / 10 / 10; R1.8
  margin change 56 / 84 / 88; R1.9 not answerable 68 / 98 / 98.
- **Criteria:**
  1. **R-d gate: passes by its rule, but the gap is format, not reasoning.** 4I − K2 = 81.5
     [78.9, 84.2], above 5.0 with the interval above 0, so R-d is put to the owner. But C and K2
     put a number in the box on 291 and 300 of the 300 label base items (73.0% and 73.6% of all
     their responses are invalid). Every response keeps the layout they were trained on (`Row;
     Column; Calculation; \boxed{number}`): on R1.8 they box a margin level instead of its change,
     on R1.9 a figure instead of "cannot be determined" (0 of 50). Distillation on B fixed the
     0.8B into one answer shape; the hint does not move it. The gate number therefore measures
     that, and says nothing about how far a small model is behind on reasoning. The untrained
     0.8B is the reasoning reference: 4B − B0 = 26.1 [20.9, 31.4] (registered pair); 4I − B0 =
     26.3 (exploratory).
  2. **Item validity: R1.7 flagged; no wrong gold found.** R1.7 is flagged on both counts (best
     of 4B and 4I 10.0; 43 of 50 base items wrong for all five arms). Ten of the 43 were read with
     4I's plain and hint responses: 0 wrong gold (each gold is the year-to-date total minus the
     quarter shown, equal to the XBRL fact for the earlier period), 9 ambiguous question, 1 model
     error. In the 9 the 4B answers "cannot be determined" because no column shows the asked
     period: it reads the escape clause, which R1.7 shares with R1.9, as "not stated" rather
     than "not derivable". With the hint it does the subtraction (80 and 82 on the template). The
     model error takes the year-ago quarter for the first quarter. Over all 50 R1.7 items the 4B
     answers "cannot be determined" on 41 (4I 40, B0 31). With no wrong gold, no fix-forward is
     required by the rule. Not flagged but read as well: R1.4's 5 all-wrong items (golds right;
     the 4I reads another EPS column in 3, inverts the comparison of two declines in 1, writes no
     box in 1) and R1.8's 4 (golds right by arithmetic; 3 are companies with almost no revenue,
     e.g. revenue of $1.6 million against an operating loss of $149 million, where the gold
     change is −3,684.8, −874.2 or +11,995.6 points and the 4I drops the ×100; the fourth reads
     another period column).
  3. **Ceiling and floor.** R1.7 is at the floor for every arm. R1.2, R1.6 and R1.9 are at the
     ceiling for 4B and 4I. C and K2 are at the floor on all nine templates, so in their present
     form they have no template left for R-c's contrasts. B0's only floor is R1.7. For 4B and 4I
     against B0, R-c would keep R1.1, R1.3, R1.4, R1.5 and R1.8.
  4. **R against B** (gap on R plain; gap on B; R − B):
     - 4I − K2: 81.5 [78.9, 84.2] (raw 81.6); 1.5 [−1.5, 4.5]; 80.0 [76.2, 83.9].
     - 4I − C: 81.3 [78.7, 83.9] (raw 81.3); 3.3 [0.0, 6.6]; 78.0 [73.9, 82.1].
     - 4B − B0: 26.1 [20.9, 31.4] (raw 26.2); 34.0 [29.7, 38.2]; −7.9 [−14.5, −1.2].
     For the two untrained models R does not widen the gap that B shows. B0's B score was made
     under a 256-token cap and its R score under 512, which favours B0 on R.
  5. **R-c size: above 3,000, so the owner decides.** 4I − K2: d 0.820, DE 0.92, n 9,357. 4I − C:
     d 0.818, DE 0.92, n 9,349. The rule sizes a test for a 3-point difference, and d is high
     because the distilled arms fail on format. Exploratory, for the owner's decision: 4I − B0
     d 0.353, DE 1.10, n 4,796 (4B − B0 n 5,165). The 4B arms take 7 to 8 seconds an item.
- **Also reported:**
  1. **Hints help the 4B on one template only.** Almost all of the hint gain is R1.7 (4I 10 →
     80). Without R1.7 (exploratory) the gain is +2.6 for 4I, −0.6 for 4B and −1.0 for B0. The
     hint costs B0 16 points on R1.8 (56 → 40) and the 4B 8 (84 → 76). Design §7's working
     hypothesis (hints keep the 0.8B close to the 4B) gets no support.
  2. **Twins.** On flip twins (years swapped) the share right when the base was right: 4I 77.9,
     4B 78.8, B0 49.7. Hold twins (an employee row added), same answer as the base: 4I 92.2, 4B
     91.6, B0 71.3. Mirror twins (subjects swapped), the same label given to both: 4I 15.3%, 4B
     17.3%, B0 38.0%. B0's answers follow the figures about half the time; the 4B's flip accuracy
     is 13 points under its base accuracy (76.4 against 89.9).
  3. **Steps.** Share of the step chain's figures written in the response: 4I 88.2%, 4B 87.7%,
     B0 59.2%, C 31.8%, K2 35.1%. Right answers with a figure missing: B0 101 of 217, 4B 40 of
     320, 4I 36 of 321. About half of B0's right labels are not backed by the figures.
  4. **Operations.** Forced: B0 20.6%, 4B 9.5%, 4I 7.6%, C 2.5%, K2 0.5%. Invalid: B0 2.5%, 4B
     0.7%, 4I 0.5% (C and K2 above). With a calculator call: 4I 72.4%, C 94.8%, K2 94.3%. Median
     generated tokens: B0 407, 4B 367, 4I 350, C 69, K2 67; over 160 tokens: 4B and 4I 99.0%, B0
     97.5%. Seconds per item: B0 4.55, C 1.08, K2 0.98, 4B 7.06, 4I 7.98.
- **Leakage sign-off:** development items only; no model labelled an item; Claude read
  development items and responses only. Clean.
- **Verdict:** the R-d gate passes by its rule, but the 81-point gap is the distilled 0.8B
  failing to give a label at all, not failing to reason: distillation on B left it able to box
  one number and nothing else. The question R-b was meant to answer is better put against the
  untrained 0.8B: the 4B is 26 points ahead on R, against 34 on B. R gives the 4B real headroom on
  five of nine templates (R1.1, R1.3, R1.4, R1.5, R1.8, 80 to 92); R1.2, R1.6 and R1.9 are at its
  ceiling. R1.7's golds are right, but its question sends every model to "cannot be determined";
  as worded it is at the floor and drops out of R-c. Hints do not help the small model. R-c's size
  rule gives about 9,400 base items, so the owner decides before R-c is written. Owner decisions
  needed before R-c or R-d: (a) R-c's arms (C and K2 as trained score at the floor everywhere;
  B0 is the small model with a reasoning score); (b) whether R1.7 is reworded by a new builder
  (no escape clause on R1.7) and R1.8 restricted to margins a reader would use; (c) R-c's size;
  (d) whether R-d is proposed, and if so with a control that separates learning the answer
  format from learning to reason.

## S2-E029 (EXP-0048) — S2 prospective arm: sealed calls on the October and November 2026 releases (2026-11-23)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-11-24 ("呃，批准"); **forecasts made and sealed 2026-12-07,
  scoring about March 2027.** As registered: the forecasts are made once the next-stage collection is done (about 2026-12-08) and sealed before
  2027-01-10. **Progress 2026-11-24:** reader on the 180 releases done (180 replies, every canary
  present, none unparsed); code facts built from the November series (current-quarter growth
  missing in 16 of 180, as 23 of 257 in EXP-0036, by the same "number shown in the release"
  rule); A1 forecasts (180 calls) made the same day: every canary present, every probability
  readable (gross margin NA in 42, operating margin NA in 4). A1C waits for the calls.
  **Interim seal, 2026-11-24 09:38 UTC** (owner: "好的"): `seal` dropped 8 companies that filed
  another earnings 8-K after the release used (TSLA, PRU, TEX, UWMC, AVNT, NOG, JKHY, SSP, all
  2026-10-21 to 11-06: second filings on the same September quarter, not December-quarter
  results; dropped because the rule counts any later Item 2.02); 172 A1 forecasts sealed;
  manifest `research/registry/seals/exp0048_manifest.json` (forecasts file SHA-256 311201b0...).
  The final seal, with A1C, follows the call collection.
  **Final seal, 2026-12-07 14:03 UTC.** The next-stage calls are in (hand checks of 2026-12-07 on the
  drive: company aliases ECG and INIO; opening lines that name no quarter or another one read by hand for
  PRU, FG, ALNY, KNF and VC; LSTR left out, since Alpha Vantage returned its call of the quarter
  before). 151 of the 180 episodes have a full call; 151 A1C forecasts, each prompt exactly the A1
  prompt plus the call (median 27,500 tokens); every canary present, every probability readable
  (gross margin NA in 34, operating margin NA in 5). EDGAR was queried again: the same 8 companies
  are dropped and no other has filed an earnings 8-K. Sealed: 316 forecasts on 172 episodes, 172 A1
  (each hash equal to the interim seal's) and 144 A1C; forecasts file SHA-256 ebdfc54f...; the
  interim manifest is kept as `exp0048_manifest_interim_2026-11-24.json`. Nothing has been scored.
- **Claim under test:** on a quarter whose outcome does not yet exist anywhere, (1) the PM with
  the release and code facts (EXP-0036's A1) beats the code baseline, as it did on the July and
  August releases; (2) the call adds to it, as EXP-0047 asks on the clean quarter. A second clean
  quarter also separates "after the cutoff" from "this particular quarter" (roadmap item 11).
- **Why the answer is not obvious:** EXP-0036's clean quarter is one quarter; its edge over code
  (0.72 against 0.59) may belong to that quarter's conditions.
- **Sample, fixed here before looking:** EXP-0046's 184 "next" episodes (training and
  development companies; the release after each clean one, filed 2026-10-01 to 2026-11-11, all
  on the drive). A1 for all; A1C where EXP-0045 holds a full call document at sealing time.
- **Calls:** A1 and A1C exactly as EXP-0047 (same skill block, questions and transport), one item
  per call. EXP-0036's code facts take guidance from its reader's form, so EXP-0036's reader (R)
  runs first on the 184 releases and the facts are built from its replies, as in EXP-0036; at
  most 552 calls (added 2026-11-24, before any call, once the dependence was found). The facts
  are built from EXP-0020's November series: it already holds the September quarter's first
  filing for all 180 companies (large filers file 10-Qs within 40 days). A1 runs once the reader
  is in; A1C once the October and November calls are collected. Code baseline: EXP-0036's
  per-label logistic models, refitted only on outcomes filed before 2026-11-12.
  Episodes whose release text is not on the drive are dropped (2026-11-24, before any call: the
  first `prepare_r` stopped on the first of them): REGN, VG, FG (filed 2026-10-05 to 10-07,
  likely not the full earnings release) and JAZZ; 180 remain.
- **Sealing:** forecasts stay on the drive; a manifest of SHA-256 hashes (one per forecast file,
  plus the prompt and skill hashes) is committed and pushed before 2027-01-10 and before the
  first next release of any company in the sample; a company that reports before the push is
  dropped and listed. Sealed together with EXP-0001 if that is ready.
- **Labels:** L1 to L4 as EXP-0036, from the first filing of the December 2026 quarter (a company
  facts snapshot after the 10-K season, about March 2027).
- **Criteria (scored once, after labels exist):** 1. A1 minus code baseline, L1, accuracy and
  Brier, 90% bootstrap intervals (episodes, seed 20261127). 2. A1C minus A1, paired, L1 (primary
  of the call question on this quarter), L2 to L4 with Benjamini-Hochberg q = 0.10. 3. The
  same differences on EXP-0036's clean quarter beside these, descriptive.
- **Contamination label of the result:** prospective.
- **Not in scope:** test companies (Claude does not read post-cutoff test items; a scripted path
  would be needed); price reactions.

## S2-E028 (EXP-0047) — S2-b: does the earnings call add to the release? Clean-quarter pilot (2026-11-23)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-11-24 ("呃，批准"); run 2026-12-01 (results below). Script
  `exp0047_s2b_call_pilot.py` written 2026-11-24; `prepare --dry` on the 58 documents then
  available: A is EXP-0036's A1 prompt verbatim in 58 of 58; prompts about 14,700 tokens (A),
  27,900 (A1C) and 27,300 (reader), medians. **Run started 2026-12-01** after the clean stage
  ended (2026-11-30) and EXP-0062's check: 172 episodes (171 with a full call, 74 of them among
  the 250 largest; 1 partial), sources Alpha Vantage 167 and IR files 5; 516 calls; A is
  EXP-0036's A1 verbatim in 172 of 172; prompt medians 14,700 (A), 25,700 (A1C), 25,200 tokens
  (reader).
- **Claim under test:** (1) adding the call (prepared remarks and Q&A, EXP-0045's document) to
  EXP-0036's A1 prompt raises the PM's readout on clean episodes; (2) exploratory: skill v1 Part D
  features read from the call relate to next-quarter outcomes.
- **Why the answer is not obvious:** the release already holds the numbers and most guidance;
  the call adds outlook talk and answers under questioning, which the literature finds
  informative (stream 11: `druz-2020`, `bochkay-2020`), but a prompt of 30,000 to 40,000 tokens
  may dilute rather than add (stream 12), and EXP-0036's code facts moved the revenue call by
  only +0.006.
- **Sample, fixed here before looking:** EXP-0036's 197 clean episodes that have a full call
  document (not partial) in EXP-0045 at the run; now 53, expected about 150. Partial documents
  (prepared remarks or letters only, 5 now) are run and reported apart.
- **Calls (Opus through EXP-0027's isolated headless transport, one item per call):**
  - A1, re-run: EXP-0036's A1 prompt unchanged, so that both arms come from one run.
  - A1C: A1 plus, after the release, "The earnings call (transcript):" and the call document.
  - RC, reader on the call (PM definition, no probability asked): Part D form, each answer with
    a quote checked against the text: D1 management more downbeat than the release's numbers /
    in line / more upbeat; D2 extreme negative words used by management (quotes); D3 answers that
    read as scripted (share of answers); D4 analysts' tone (negative / neutral / positive); D5
    direct refusals to answer (count, with quotes).
  About 450 calls at about 150 episodes.
- **Labels:** L1 to L4 as EXP-0036 (L1 primary).
- **Criteria (readout = probability on the realised direction; 90% intervals from 10,000
  bootstrap draws of episodes, seed 20261128):**
  1. Primary, L1: A1C minus A1, paired. "Helps" if the interval is above 0, "hurts" if below,
     otherwise undecided.
  2. L2 to L4: the same, Benjamini-Hochberg across the three (q = 0.10).
  3. Accuracy and Brier of A1, A1C and the code baseline, per label.
  4. Run-to-run noise: A1 here against EXP-0036's A1 on the same episodes (agreement and mean
     absolute probability difference), descriptive.
  5. Slices, descriptive: source (Alpha Vantage, IR file), size (250 largest or not).
  6. Exploratory: D1 and D2 against the L1 and L4 outcomes; D5 against the spread of the PM's
     probabilities.
  7. Exploratory, scored by code with the Loughran-McDonald Master Dictionary 1993-2025 (owner,
     2026-11-24; file SHA-256 e2d13286...4859d): words upper-cased and matched whole; tone =
     (positive - negative) / words. "Gloom beyond the release" = tone of management's prepared
     remarks minus tone of the release text; also the negative and uncertainty shares of
     management's answers in the Q&A (Alpha Vantage documents, where speakers are labelled).
     Each against the L1 and L4 outcomes (difference in outcome rates between the lowest and the
     highest third) and against A1C minus A1 per episode; reported beside the reader's D1 and D2.
     No threshold; nothing from it feeds the primary.
- **Contamination label of the result:** clean (vendor-stated cutoff).
- **Power:** at about 150 episodes a paired difference of about 0.03 is detectable; at the 53
  available now, about 0.06.
- **Not in scope:** old (replayed) episodes: skill v1 Part D gives no raw call text there, since
  style re-identifies the company (their code-scored tone may be added later as a feature).

### RESULTS
- **Run:** 2026-12-01, Opus through EXP-0027's headless transport, three workers; 516 calls (A 172,
  A1C 172, reader 172), every canary present, none unanswered or duplicated; every A and A1C
  probability readable where the label is defined; every reader form parsed, no quote dropped.
  Skill block hash 638f5e7f2a783553. Revenue base rate on the 171 full episodes 0.50. Output
  `s2/exp0047/score.json`, `features.json`.
- **Criterion 1 (primary, L1 revenue acceleration, A1C minus A1, paired, n 171):** +0.037
  [+0.025, +0.050]: **helps**. Accuracy 0.75 to 0.78, Brier 0.171 to 0.152 (code baseline 0.58 /
  0.241, n 163). The mean probability does not move (0.412 and 0.411); the call makes the PM more
  decided (mean |p - 0.5| 0.21 to 0.24) and moves it toward the outcome (15 side changes).
- **Criterion 2 (L2 to L4, Benjamini-Hochberg q = 0.10):** gross margin +0.004 [-0.011, +0.018]
  (n 101, p 0.67); operating margin +0.012 [+0.000, +0.024] (n 133, p 0.10); net income +0.014
  [+0.003, +0.025] (n 158, p 0.04). **None passes the correction** (smallest p 0.043 against a
  threshold of 0.033); two point the same way as the primary.
- **Criterion 3 (accuracy / Brier, full episodes):** A1 against A1C: gross margin 0.85 / 0.140
  and 0.83 / 0.146; operating margin 0.82 / 0.134 and 0.82 / 0.129; net income 0.81 / 0.145 and
  0.82 / 0.140. Code baselines 0.74 / 0.191, 0.76 / 0.179, 0.72 / 0.182.
- **Criterion 4 (run-to-run noise, A here against EXP-0036's A1, same prompts):** same side 94 to
  95% per label, mean absolute probability difference 0.030 to 0.037: one sample per prompt varies
  about as much as the call's mean effect, but the noise is symmetric and the paired interval
  holds it.
- **Criterion 5 (slices, L1):** Alpha Vantage documents +0.037 (n 167); IR files +0.075 (n 4,
  wide); 250 largest +0.035 [+0.015, +0.055] (n 74); ranks 250 to 499 +0.039 [+0.024, +0.056].
  The one partial document (CFO commentary): +0.02.
- **Criterion 6 (exploratory, reader):** the reader never called management more downbeat than the
  numbers (in line 95, more upbeat 76); revenue accelerated in 55% after "more upbeat" and 46%
  after "in line"; net income rose in 60% and 78%. Extreme negative quotes: no relation to
  revenue; net income rose in 62% of the third with most against 85% with fewest. Refusals against
  the spread of A1C's revenue probability: r = 0.02.
- **Criterion 7 (exploratory, Loughran-McDonald):** call tone minus release tone, highest third
  against lowest: revenue -0.05, net income +0.17 (gloomier calls, fewer increases, the direction
  of `druz-2020`); uncertainty in management's answers: revenue +0.09, net income +0.14 (not the
  expected sign); correlation of the tone gap with A1C minus A1 on revenue 0.05. Thirds of about
  53 episodes; nothing here is a finding.
- **Limits:** one clean quarter; one sample per prompt; A1C is also the longer prompt, so the run
  does not separate the call's content from added length or a second document (a placebo document
  would); the PM's revenue probabilities lean low (mean 0.41 against a base rate of 0.50) in both
  arms.

## S2-E017 (EXP-0036) — S2-b: code-stated facts, the analyst skill, and a blinded brief, on clean episodes (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Owner, 2026-11-22: approved at the proposed scale; asked that the
  question of what recurs and what is one-off cover more than earnings ("不仅仅是盈利 很多方面我们都
  想看是不是可持续还是单次性的 加上"); agreed to freeze skill v1 from the literature without tuning.
- **Claim under test:** (1) facts computed by code and stated as sentences (comparison base,
  reference rates, guidance arithmetic, inventory and contract liabilities against revenue, the
  margins' own year-ago bases) raise the PM's readout on clean episodes over the raw release
  alone; (2) a brief made only of those facts and a quote-checked reader form (skill v1, Part B)
  keeps that signal while hiding the company and leaking less on old episodes.
- **Why the answer is not obvious:** prompt structure rarely helps forecasts (stream 12); the
  facts duplicate numbers already in the release; EXP-0031/0032's briefs lost most of the signal.
- **Sample, fixed here before looking:** clean: every post-cutoff episode of the 500 largest
  training and development companies with a label, a release on the drive, under 80,000
  characters and EXP-0026's earnings filter: 197 (82 of them among the 250 largest; EXP-0026's 30
  clean episodes are among them). Old: EXP-0026's 60 old episodes.
- **Labels (owner's point 2):** L1 revenue acceleration (EXP-0020, 2-point dead band; primary);
  L2 gross margin up year on year next quarter; L3 operating margin up year on year next quarter;
  L4 net income up year on year next quarter. Dead bands: 0.25 margin points for L2 and L3, 2% of
  the year-ago amount for L4. All from as-filed company facts, first filing of each quarter.
- **Calls (Opus through EXP-0027's isolated headless transport, one item per call):**
  - R, reader (PM definition), raw release: fills skill v1's form (EXP-0032's form plus what
    recurs and what does not, by line, exit rate, inventory and channel, management language);
    no probability asked. 257 calls.
  - A0, raw release + skill v1's considerations block (identical in A0, A1 and B) + the four
    questions, probabilities first, then at most four sentences. 257.
  - A1, A0 plus the code facts. 257.
  - B, code facts plus the code-rendered form only, no release text. 257.
  - Attacker on B (EXP-0028's question): the 60 old and EXP-0026's 30 clean episodes. 90.
  Code facts use only filings made before the release, plus current-quarter values whose number
  appears in the release text; growth in whole percent, margins to one decimal.
- **Code baselines:** per label, a logistic regression fitted on episodes whose outcome was filed
  before 2026-07-01 (L1: EXP-0035's combined model; L2 to L4: own persistence, g(t) .. g(t-4) and
  the label's own year-ago base); for clean episodes these are point in time.
- **Criteria (readout = probability on the realised direction; 90% intervals from 10,000
  bootstrap draws of episodes, seed 20261131):**
  1. Primary, L1, clean: A1 minus A0 paired readout. "Helps" if the interval is above 0; "hurts"
     if below; otherwise undecided.
  2. L1, clean: B minus A1 paired readout. "Retains" if the estimate is at least -0.03 and the
     interval's lower end above -0.10; "loses" if the interval is below 0; otherwise undecided.
  3. B's leak: old minus clean readout (no leak detected if the interval spans 0); attacker top-1
     on B ("stopped" at most 0.20, "not stopped" at least 0.50). B is a usable replay input if
     not "not stopped", no leak detected, and not "loses".
  4. Each arm's old-minus-clean gap is reported; A1 must not raise the gap over A0 by more than
     0.05 (interval of the difference).
  5. Against code, clean: accuracy and Brier of A0, A1, B, the code baseline, and the average of
     each arm's probability with the code baseline's (equal weights, fixed here).
  6. L2 to L4, clean: criteria 1, 2 and 5 repeated, reported with Benjamini-Hochberg across the
     three labels (q = 0.10), as secondary.
  7. Exploratory: does the reader's tag "does not recur next quarter" on a line predict that line's
     next-quarter year-on-year change in the opposite direction?
  Calibration (mean probability, Brier and its reliability part) is reported per arm and label.
- **Contamination label of the result:** clean (vendor-stated cutoff) for the clean episodes;
  contaminated for the old ones, which serve only to measure leaks.
- **Power:** with about 197 clean episodes the paired readout difference is detectable at about
  0.03 to 0.04; prompt-placement effects of the size in stream 12 are not.
- **Not in scope:** placement variants of the checklist; call transcripts (owner asked for an IR
  survey first); tuning the skill.

### RESULTS
- **Run:** 2026-11-22 to 2026-11-23, Opus through EXP-0027's headless transport, three workers;
  1,118 calls (R 257, A0 257, A1 257, B 257, attacker 90), every canary present, no reader reply
  unparsed, every A0 probability readable (gross margin NA in 61, operating margin NA in 6).
  Skill block hash 638f5e7f2a783553. Reader form: 1,117 recurrence entries kept (one dropped for
  a quote not found), exit rate stated in 15 releases, inventory or channel in 43; code facts:
  comparison base 241, revenue reference rate 238, inventory 121, contract liabilities 58,
  guidance 26 next quarter and 67 full year, rest of year 56. Clean revenue base rate 104 of 197
  accelerate (0.53). Output `s2/exp0036/score.json`.
- **Criterion 1 (L1 revenue, clean, A1 minus A0, paired):** +0.006 [-0.003, +0.016], n 197:
  **undecided**. The code facts did not measurably move the revenue call.
- **Criterion 2 (L1, clean, B minus A1, paired):** -0.059 [-0.072, -0.046]: **loses**.
- **Criterion 3 (B as a replay input):** B's old-minus-clean readout +0.021 [-0.025, +0.067], no
  leak detected; attacker top-1 on B 0.42 [0.33, 0.51] of 90 (old 0.50, clean 0.27):
  **undecided**. Not a usable replay input, because it loses the signal.
- **Criterion 4 (old minus clean, L1):** A0 +0.122 [+0.082, +0.161], A1 +0.100 [+0.061, +0.140],
  B +0.021. A1's gap minus A0's: -0.022. The frozen script reports this difference as a point
  estimate only; the interval named in the criterion was not computed.
- **Criterion 5 (against code, clean, L1):** accuracy / Brier: A0 0.72 / 0.177, A1 0.75 / 0.173,
  B 0.66 / 0.214, code baseline 0.59 / 0.239 (n 182; readout 0.53). Averaging with code lowers
  each arm (A1 + code 0.71 / 0.197). 250 largest, readout: A0 0.594, A1 0.592, B 0.537, code
  0.514. On this clean quarter the code baseline, 0.68 out of fold before the cutoff (EXP-0035),
  falls to 0.59; the model's lead over code is one quarter's and may not generalise.
- **Criterion 6 (secondary labels, clean; Benjamini-Hochberg, q = 0.10, all three pass):**
  - L2 gross margin: A1 minus A0 +0.013 [+0.001, +0.026], n 110, p 0.072; B minus A1 -0.047
    [-0.062, -0.032]; accuracy / Brier A0 0.79 / 0.153, A1 0.87 / 0.139, B 0.75 / 0.171, code
    0.75 / 0.188.
  - L3 operating margin: +0.032 [+0.018, +0.046], n 149, p < 0.0001 (no draw at or below 0); B
    minus A1 -0.059 [-0.076, -0.043]; A0 0.78 / 0.157, A1 0.79 / 0.140, B 0.76 / 0.174, code 0.76 /
    0.179.
  - L4 net income: +0.013 [+0.002, +0.023], n 180, p 0.040; B minus A1 -0.088 [-0.102, -0.073];
    A0 0.82 / 0.148, A1 0.82 / 0.140, B 0.67 / 0.196, code 0.71 / 0.182.
  - A1's old-minus-clean gap minus A0's: gross margin +0.018, operating margin -0.044, net income
    +0.001 (point estimates).
- **Calibration:** mean probability of "yes", clean, A0 / A1 / B: revenue 0.42 / 0.42 / 0.42
  against a base rate of 0.53; gross margin 0.52 / 0.52 / 0.53; operating margin 0.54 / 0.55 /
  0.54; net income 0.60 / 0.60 / 0.58. The frozen script does not split Brier into its
  reliability part, which the pre-registration named.
- **Criterion 7 (exploratory, clean; reader tags, counted per tag, not per episode; share of
  "yes" next quarter):** revenue raised this quarter by an effect tagged "does not recur" 0.17 (12
  tags), lowered and "does not recur" 0.82 (11), raised and "recurs" 0.51 (51), lowered and
  "recurs" 0.54 (13). Operating costs (sign turned to the margin): margin lowered, "does not
  recur" 0.69 (16), lowered, "recurs" 0.44 (16), raised, "does not recur" 0.40 (5), raised,
  "recurs" 0.64 (11). Gross margin and net income cells have 2 to 10 tags each.
- **Reading (ours):** on 197 clean episodes Opus reading the raw release with skill v1's
  considerations calls revenue acceleration at 0.72, against 0.59 for the code baseline on this
  quarter and in line with EXP-0026's raw view (0.77 on 30 clean); without a no-skill arm the
  level cannot be credited to the skill. Code-stated facts did not move the revenue call but
  improved all three earnings-side calls, most for operating margin (+0.03 readout, Brier 0.157
  to 0.140), where they give the margin's own year-ago base and reference rate. The brief made of
  facts and form only stops the measured leak (gap 0.02) but loses 0.05 to 0.09 of readout on
  every label and is still recognised half the time on old episodes, so it fails as a replay
  input, like EXP-0031 and EXP-0032's briefs. The reader's tags of what does not recur point the
  way the owner expected (a one-off lift is followed by deceleration in 10 of 12 tags, a one-off
  drag by acceleration in 9 of 11), on few tags and without an interval; a pre-registered test
  needs more clean episodes or a feature built from the tags.

## S2-E016 (EXP-0035) — S2-a: do as-filed accounting items add to the comparison base? (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Follows the owner's request of 2026-11-22 for an analysis skill that
  reads the accounting structure behind the numbers (changelog), and literature stream 10 (draft),
  whose checklist ranks backlog/RPO, deferred revenue, inventory, gross margin and receivables as
  candidate leads of sales, all tested on annual data and none against a comparison-base baseline.
- **Claim under test:** some balance-sheet and margin items, as first filed, predict next
  quarter's revenue acceleration beyond EXP-0034's five-lag logistic (R3, 0.675).
- **Why the answer is not obvious:** the evidence is annual, mostly on small and mid-sized firms,
  and does not control for the year-ago comparison base, which already explains much of the label;
  stream 10 finds no post-announcement drift after revenue surprises for large firms.
- **Kind:** code only, on EXP-0020's as-filed company facts (training and development companies);
  no model, no pull. Script `exp0035_s2a_accounting_screen.py`.
- **Sample, fixed here before looking:** EXP-0034's 22,373 episodes (five quarters of as-filed
  growth, outside the 2-point dead band); reported on all and on the 250 largest companies.
  Point in time: each item for quarter t is the value in the filing that first reports quarter t
  (or earlier), and its year-ago value as first filed. The decision time is therefore that 10-Q or
  10-K, a few weeks after the release; the release carries the same balance sheet in 78 of
  EXP-0026's 90 releases.
- **Features, fixed here (growth gaps clipped to [-1, 1], margin changes to [-0.5, 0.5]):**
  F1 inventory growth minus revenue growth (year on year); F2 receivables growth minus revenue
  growth; F3 contract liabilities or deferred revenue growth minus revenue growth; F4 remaining
  performance obligations growth minus revenue growth; F5 gross margin change; F6 SG&A growth
  minus revenue growth; F7 operating margin change; F8 change in non-operating income (pre-tax
  less operating income) over revenue; F9 sector growth: median g(t) of other companies with the
  same two-digit SIC and calendar quarter, as filed by the focal filing date (at least five
  peers); F10 g(t) minus F9. The first concept a company tags is used, in the order in the script.
- **Method and baseline:** R3 with EXP-0034's company folds (seed 20261129). For each feature, R3
  and R3 plus the feature are fitted on the same episodes (those where the feature exists) and
  scored out of fold. Combined model: R3 plus all ten, a missing feature set to 0 with a missing
  indicator. Increments in log loss and accuracy, 90% intervals from 2,000 bootstrap draws of
  companies (seed 20261130).
- **Criteria:**
  1. Per feature, all episodes: "adds" if the log-loss increment's bootstrap p-value survives
     Benjamini-Hochberg at q = 0.10 across the ten features and the accuracy increment is not
     negative; otherwise "nothing found".
  2. Combined model, 250 largest companies: "worth stating in the brief" if accuracy rises by at
     least 1.0 point over R3 with a 90% interval above 0; "no material gain" if the interval's
     upper end is below 1.0 point; otherwise undecided.
  3. Exploratory, no decision: the same screens for EXP-0020's earnings-side labels (next
     quarter's operating margin up year on year; net income up year on year) on the same
     episodes, base = logistic on the label's own persistence, g(t) .. g(t-4) and F7.
- **Contamination label of the result:** not applicable (no model).
- **Not in scope:** items only in words (backlog, bookings, organic growth, price and volume,
  guidance), inventory components, cash-flow accruals, any model call.

### RESULTS
- **Run:** 2026-11-22, no model call; 22,373 episodes (4,637 among the 250 largest companies).
  Coverage, all / 250 largest: inventory 0.60 / 0.65, receivables 0.73 / 0.73, contract
  liabilities 0.46 / 0.45, RPO 0.16 / 0.21, gross margin 0.65 / 0.63, SG&A 0.48 / 0.59, operating
  margin 0.85 / 0.80, non-operating 0.76 / 0.76, sector 0.76 / 0.67. Output
  `s2/exp0035/result.json`.
- **Criterion 1 (per feature, all episodes; accuracy gain over R3 on the episodes with the item,
  90% interval; sign of the coefficient):**
  - **Adds:** F1 inventory gap +1.0 point [+0.6, +1.5] on 13,513 (250 largest: +0.8 [-0.1, +1.8]),
    positive: inventory growing faster than revenue goes with acceleration; F3 contract
    liabilities gap +0.7 [+0.2, +1.2] on 10,298 (250 largest: +1.0 [-0.1, +2.1]), positive; F2
    receivables gap, log loss only, accuracy +0.1 [-0.2, +0.4] (250 largest +0.6 [-0.1, +1.3]),
    positive, not the negative sign a pull-forward reading predicts; F6 SG&A gap, log loss only,
    accuracy +0.1 (250 largest -1.2 [-2.0, -0.4]); F7 operating margin change +0.3 [+0.0, +0.5].
  - **Nothing found:** F4 RPO (3,646 episodes), F5 gross margin, F8 non-operating income, F9
    sector growth, F10 growth against the sector.
- **Criterion 2 (combined, 250 largest):** accuracy 0.669 to 0.676, +0.7 points [-0.3, +1.6]:
  **undecided**. On all episodes 0.675 to 0.683, +0.8 [+0.4, +1.2]; log loss improves in both.
- **Exploratory, earnings-side labels:** combined accuracy gains are nil (operating margin up
  -0.04 points all, +0.2 for the 250 largest; net income up +0.2 and +0.3), with small log-loss
  gains. The one item in the owner's example, a rise in non-operating income, has the expected
  sign for net income (coefficient -0.69: a quarter lifted by non-operating income is less often
  followed by a year-on-year rise) and improves log loss (+0.0009 [+0.0003, +0.0016]), but moves
  accuracy by less than 0.2 points.
- **Reading (ours):** two balance-sheet leads, inventory and contract liabilities growing faster
  than revenue, add about one point of accuracy to the comparison-base logistic, in line with
  stream 10 (raw materials and work in process lead sales; deferred revenue leads sales growth);
  among the 250 largest the gain has the same size but the interval reaches zero. The statistical
  bar for an S2 call rises to about 0.68. These items are worth stating in a brief as sentences
  (skill draft, Part A4); none is large, so their value to the PM has to be shown on clean
  episodes, not assumed. One-off items matter for earnings, as the owner expected, but in this
  code-only form they barely move direction calls.

## S2-E015 (EXP-0034) — S2-a: does the comparison base alone predict acceleration? (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Follows from EXP-0033 (right post-cutoff calls lean on the comparison
  base); within the owner's request of the same day to find what makes post-cutoff calls right.
- **Kind:** code only, on EXP-0020's as-filed series (training and development companies); no
  model, no pull. Script `exp0034_s2a_base_effect.py`.
- **Label:** EXP-0020's: next quarter's year-on-year growth minus this quarter's, outside a
  2-point dead band. g(t-k) is year-on-year growth k quarters before this one, as first filed.
- **Rules, fixed here before looking:**
  R1 reversal (EXP-0020's best, 52%): accelerates if growth fell last quarter.
  R2 comparison base: accelerates if g(t-3) < g(t-4), i.e. next quarter is compared against a
  weaker year-ago quarter than this one was (two-year growth held constant).
  R3 logistic regression on g(t), g(t-1), g(t-2), g(t-3), g(t-4), five-fold cross-validation
  grouped by company, seed 20261129.
- **Reported:** accuracy of each rule outside the dead band on all episodes with the needed
  quarters; on episodes among the 250 largest companies; and on EXP-0026's 90 episodes (60 old,
  30 clean), beside EXP-0026's raw-view and no-document calls on the same episodes.
- **Known limits:** derived fourth quarters (year less nine months) carry their own noise;
  rules see no text.

### RESULTS
- **Run:** 2026-11-22, no model call. 22,373 episodes outside the dead band with five quarters of
  as-filed growth known at the time (1,205 companies); base rate 0.493.
- **Accuracy, all / 250 largest (4,637) / 50 largest (1,031):** R1 reversal 0.520 / 0.498 /
  0.500; **R2 comparison base 0.652 [0.647, 0.658] / 0.653 / 0.657**; R3 logistic 0.675 [0.670,
  0.680] / 0.669 / 0.661. R3's coefficients (fold 1, on intercept, g(t) .. g(t-4)): 0.23, -1.38,
  0.26, -0.23, -1.85, 1.07: next quarter accelerates when this quarter's growth and the year-ago
  next quarter's growth are low and this quarter's year-ago growth is high.
- **On EXP-0026's episodes (those with five known quarters):** old 56: R2 0.68, R3 0.71 (model
  raw 0.95, prior 0.86); clean 28: R2 0.64, R3 0.57, model raw 0.75, no-document prior 0.64.
- **Reading (ours):** the label is far from rule-proof: the year-ago comparison base alone calls
  65% of episodes, the same for the largest companies. EXP-0020's "best simple rule 52%" holds
  only for the rules it tried. On clean episodes the model's no-document prior (0.64) is no
  better than R2 (0.64), so what EXP-0032 called "knowledge of the company" may largely be the
  comparison base, which code can state without naming anyone. EXP-0032's arm s4 gave the PM the
  four earlier quarters and its clean readout did not move (+0.005): the PM did not do this
  arithmetic from a table; it has to be done by code and stated.

## S2-E014 (EXP-0033) — S2-b: what makes a post-cutoff call right? (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Asked for by the owner on 2026-11-22 (dictated): "去看一看 cut off 之后的
  这些判断，这些预测，尤其是看那个预测准确的和预测不准确的，归因一下，然后看看能不能从这里面找到他们预测正确究竟的
  是什么原因，不应该是说因为这个公司才预测正确的，对于我们要看未来的信息。"
- **Kind:** slices of existing records, no new model call. Script
  `exp0033_s2b_clean_attribution.py`. Descriptive; no hypothesis, so no verdict threshold.
- **Data:** EXP-0026's 30 clean episodes (outcome after the cutoff), with the 60 old episodes as
  contrast: EXP-0026's raw-view call and no-document prior (name and quarter only); EXP-0029's
  structured answers on the raw and the fully blinded view (evidence items with source, direction,
  weight and verbatim quote) and its flip question.
- **Classification, fixed here before looking:** each DOCUMENT item by its quote, by keyword rule,
  first match wins: (1) guidance and outlook (guidance, outlook, expect, anticipate, forecast,
  target, "full year", "next quarter", "second half", "will"); (2) orders, backlog and pipeline
  (backlog, bookings, orders, book-to-bill, pipeline, remaining performance obligations, deferred
  revenue, awards, subscribers); (3) announced changes (acquisition, divestiture, spin-off, price
  increase, launch); (4) otherwise, this quarter's results. Categories 1 to 3 are
  "forward-looking". The rule is checked by hand on 25 items drawn by seed 20261128, agreement
  reported.
- **Slices:**
  1. Document against company: on clean episodes, raw-view call right or wrong crossed with the
     no-document prior right or wrong; paired readout raw minus prior.
  2. Evidence accuracy: for each source (DOCUMENT, GENERAL, MEMORY) and each DOCUMENT category,
     items' count, weight share, and the weighted share pointing the way that happened; clean and
     old, raw and blinded view.
  3. Right against wrong calls (EXP-0029 A, clean): weight share of forward-looking DOCUMENT
     items, of current-results items and of MEMORY items.
  4. Category of the item named as the one that would flip the answer, in right and wrong calls.
  5. Examples: for every clean episode, the top-weighted item of the raw-view answer, saved for
     reading.
- **Known limits:** 30 clean episodes; stated reasons are not causes (EXP-0029); the rule is
  crude. A causal test (removing forward-looking sentences and re-asking) is not in scope.
- **Added after the hand check, before the slices were read:** the rule agrees with my reading on
  19 of 25 items; all 6 disagreements are forward-looking items filed as "this quarter's
  results" (guidance printed as a table row, "Organic growth4: +2% to +4%"; a guidance sentence
  quoted without its verb; a homebuilder's backlog). An exploratory second rule also files an
  item as forward-looking when the model's claim speaks of guidance, outlook, full year,
  backlog, pipeline, bookings or orders. Both are reported.

### RESULTS (descriptive)
- **Run:** 2026-11-22, no model call.
- **1. Document against company (clean, raw view against the no-document prior):** both right 17,
  document right and prior wrong 6, document wrong and prior right 2, both wrong 5. Readout raw
  minus prior +0.094 [0.054, 0.132]. Old episodes: -0.002 [-0.042, 0.042]: the document adds
  nothing there to what the model remembers.
- **2. Evidence (clean, raw view; quote rule / claim rule):** this quarter's results carry 0.63 /
  0.54 of the weight, 0.68 / 0.66 of it pointing the way that happened; forward-looking items
  0.15 / 0.24 of the weight, 0.63 / 0.68 right; MEMORY 0.14, 0.68 right; GENERAL 0.09, 0.56
  right. Old episodes: MEMORY 0.98 right, GENERAL 0.89, this quarter's results 0.83. Called from
  one kind of evidence alone, clean: this quarter's results 0.73 (n 30), MEMORY 0.70 (20),
  forward-looking 0.58 (12) / 0.56 (16), GENERAL 0.52 (21). Blinded view, clean: results 0.86,
  MEMORY 0.74, forward 0.62 / 0.63, GENERAL 0.39.
- **3. Right against wrong calls (clean, raw; 23 right, 7 wrong):** weight on forward-looking
  items 0.17 against 0.06 (quote rule), 0.26 against 0.13 (claim rule); on MEMORY 0.11 against
  0.21; on this quarter's results 0.63 against 0.61.
- **4. Flip item (clean, quote rule):** right calls: this quarter's results 16, MEMORY 3,
  guidance 2, orders 1, announced changes 1; wrong calls: results 4, MEMORY 2, announced changes 1.
- **5. Reading the top item of each right clean call (my hand coding, exploratory):** 12 of 23
  are consequences already set by the time of the release: full-year guidance minus the first
  half, implying the second half (4); a known change that will be in next quarter and not this
  one, or the reverse: currency turning from tailwind to headwind, businesses sold during the
  quarter, a contract term ending, a plant back at full output, a quarter-end exit rate above
  the average, new customer load coming online (7); a larger backlog (1). 7 are comparison-base
  effects or one-offs that will not recur (an extreme quarter, investment gains inflating
  growth, last year's oil price), 2 of them taken from memory of the year-ago quarter, which was
  public at the time. 4 are trends in growth. In 6 of the 7 wrong calls revenue accelerated and
  the model said it would not; their top items are generic rules ("some reversion toward the
  lower trend is likely", "a clear deceleration that tends to persist"), a misread acquisition
  effect, and guidance that the company then beat.
- **Reading (ours):** after the cutoff, the document adds to what the name alone gives, and the
  right calls rest mostly on arithmetic of the next quarter that the release already fixes
  (guidance against year to date, known changes, comparison base), not on statements of
  sentiment and not on memory, which is right 68% of the time after the cutoff against 98%
  before. The wrong calls lean on generic mean-reversion and on memory. EXP-0031/0032's
  templates lacked most of this arithmetic: no comparison base, no implied rest-of-year growth,
  no flag for effects that change between this quarter and the next.

## S2-E013 (EXP-0032) — S2-b: the rewrite template, version 2 (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Owner's go-ahead 2026-11-22 ("同意，开始做吧"). Script
  `exp0032_s2b_rewrite_v2.py`.
- **Claim under test:** EXP-0031's loss of signal came from its form, not from rewriting as such;
  a form that carries guided revenue (as growth) and drops segment shares keeps recognition low
  and the leak undetectable while recovering the signal.
- **Changes from EXP-0031, and only these:** (a) the reader also copies guided revenue amounts
  as printed, with their unit and a quote; code converts them to growth against the year-ago
  period as first filed (next quarter: the quarter three before this one; full year: the four
  quarters of the last completed fiscal year, or, after a fourth-quarter release, of the year
  just reported) and drops a conversion outside -50% to +100%; stated growth guidance is used
  as before when present. (b) Segments keep growth and order, not share. (c) Two ratio sheets:
  arm s2, EXP-0026's (two earlier quarters); arm s4, four earlier quarters, noised the same way.
  The brief is the FULL form (EXP-0031 found the judgements added no leak).
- **Sample and scope, fixed here before looking:** EXP-0026's 90 episodes. 90 reader calls (PM
  definition, raw release) and 360 short calls: attacker and PM on arms s2 and s4. About 2.5
  million tokens, through EXP-0027.
- **Method and baseline:** as EXP-0031 (readout, old minus clean, 90% bootstrap, seed
  20261127, EXP-0030's hit rule). Baselines on the same episodes: EXP-0026 raw view, EXP-0031
  FULL (attacker 0.444, leak 0.039, clean accuracy 0.63).
- **Criteria (each arm):**
  1. Attacker top-1: stopped at most 0.20, not stopped at least 0.50.
  2. Leak: no leak detected if the 90% interval of old minus clean includes 0.
  3. Signal: clean readout minus raw view, paired: retains if at least -0.03 with the interval
     above -0.10; loses if the interval is below 0. Also against EXP-0031 FULL, paired.
  4. Guidance coverage: briefs with next-quarter revenue guidance (stated or implied); target
     at least 25 of 90 (a rough text search found about 30 releases with a range).
  5. Sheet: s4 minus s2 on attacker top-1 and on clean readout, paired.
  An arm is **usable** for the next step if criterion 1 is not "not stopped", criterion 2 finds
  no leak and criterion 3 is not "loses".
- **Known limits:** as EXP-0031; 30 clean episodes; the implied guidance compares a guided figure
  with the year-ago figure as first filed, which may differ from the company's own basis.
- **Contamination label of the result:** old contaminated by design; clean clean (vendor-stated
  cutoff).
- **Not in scope:** a reader without outcome memory; more clean episodes; D.

### VERDICT
- **Run:** 2026-11-22, EXP-0027 transport, 450 calls, no failures, no tool use. All 90 forms
  parsed.
- **Results** (arm s2 / arm s4):
  1. Attacker top-1: 0.311 [0.233, 0.389] / 0.289 [0.211, 0.367], undecided (EXP-0031 FULL on
     the same episodes: 0.444); median confidence 20 / 21. Old 0.38 / 0.33, clean 0.17 / 0.20;
     the 50 largest 0.46 / 0.40, the rest 0.22 / 0.22.
  2. Leak: 0.069 [0.019, 0.119] / 0.082 [0.028, 0.135]: detected in both.
  3. Signal: clean readout minus raw, paired, -0.116 [-0.165, -0.069] / -0.111 [-0.143,
     -0.078], loses; against EXP-0031 FULL -0.025 [-0.046, -0.008] / -0.020 [-0.051, 0.012].
     Clean accuracy 0.60 / 0.53; mean clean readout 0.507 / 0.513, i.e. near 0.5.
  4. Guidance coverage: next quarter 5 of 90 (target 25: fails); full year 18 (EXP-0031: 15).
  5. Sheet: s4 minus s2, attacker top-1 -0.022 [-0.111, 0.067], clean readout 0.005 [-0.020,
     0.034]; four earlier quarters change neither.
  Neither arm is usable.
  Exploratory, across EXP-0031 and EXP-0032 on the same episodes: mean readout old / clean is
  raw 0.778 / 0.624, fully blinded 0.766 / 0.616, EXP-0031 FULL 0.572 / 0.533, FACTS 0.553 /
  0.508, s2 0.576 / 0.507, s4 0.595 / 0.513. Leak pooled over the four brief arms: 0.059 [0.012,
  0.105]. The leak of s2 exceeds EXP-0031 FULL's by 0.030 [0.007, 0.054], paired, mostly
  because clean readouts fell. On old episodes the attacker missed, the readout is still 0.56 /
  0.59 against clean 0.51.
- **Failure analysis:** (a) criterion 4's target rested on my text search in EXP-0031's
  verdict, which mostly matched reported results ("Fourth quarter net revenue was $13.8
  billion, down 6%"), not guidance; a search for guidance phrasing finds revenue guidance in
  about 4 to 6 of the 90 releases, and the reader found it in 6. Revenue guidance is rare in
  these press releases, so its absence is not what costs the signal. EXP-0031's verdict is
  corrected below. (b) A midpoint-and-band format ("$7.90 billion ± $200 million", Micron) has
  no printed low or high; the form's "exactly as printed" left it empty. (c) Dropping segment
  shares lowered recognition by about 13 points.
- **Verdict:** REJECT for template v2 as a usable input. Recognition is lower (about 30%), but a
  leak of 0.06 to 0.08 remains, which EXP-0031's interval had not excluded, and the brief keeps
  almost no signal on clean episodes (readout about 0.51, against 0.62 raw). Read together, the
  rewrite briefs cut the leak by about 60% (0.155 to about 0.06) and the clean signal by about
  90% (0.12 above 0.5 to about 0.01).
- **What this suggests (our reading, for the owner):** on these companies the content that
  predicts next-quarter acceleration and the content that identifies the company overlap; the
  no-document prior alone (name and quarter) reaches 0.63 clean accuracy, so part of what the
  raw release offers on clean episodes is knowledge of the company, which a live PM agent will
  have. The leak left among unrecognised old episodes points at the reader's choices or at the
  PM knowing more than the single-sample attacker shows. 30 clean episodes are too few to
  measure retention: 82 clean large-company episodes exist on the training and development side.

## S2-E012 (EXP-0031) — S2-b: extract, then rewrite into a fixed template (2026-11-22)

### PRE-REGISTRATION
- **Status:** not yet run. Asked for by the owner on 2026-11-22 (dictated, in part): "先有一层去读，
  然后把他觉得预测需要的东西全都拿出来，然后完全重写一个 input，作为下一层的输入 … 你 identify 一些关键的要影响
  预测的 dimension，这些 dimension 应该是一些数字或者是一些描述，你保留这些，然后其他的东西给它全都给重写掉。你看看
  这样的效果怎么样？" The owner also set S2's scope: large companies (S&P 500) only.
- **Claim under test:** a release reduced to a fixed form of forecast-relevant facts and rendered
  by code in one template for every company (a) no longer lets the attacker name the company and
  (b) keeps the forecast signal; and with both, the old-minus-clean leak disappears.
- **Why the answer is not obvious:** EXP-0030 showed the attacker works from segment structure,
  reporting style and business description, all of which a fixed template removes; but the
  reader sees the raw release, knows the company and, for old episodes, the outcome, and can put
  that knowledge into its choices; and the remaining numbers (growth, segment shares, guidance)
  may still single out a large company.
- **Sample and scope, fixed here before looking:** EXP-0026's 90 episodes (60 old, 30 clean, all
  among the 250 largest companies). Script `exp0031_s2b_rewrite.py`.
  1. Reader: one call per episode to the PM definition (its instruction: answer only from the
     text) with the raw release: a JSON form of 11 percentages, 3 menu choices, up to 4 forward
     indicators and 4 unnamed segments, 3 judgements (demand, pricing, outlook tone) and up to 4
     next-quarter effects from a menu, each fact with a verbatim quote.
  2. Code keeps a number only if its quote is found in the release and the number is in its
     quote (or the reader marks it computed); keeps a choice or effect only with a found quote;
     rounds percentages to whole numbers; renders two briefs in one fixed English template:
     FACTS (verified facts and the sector) and FULL (FACTS plus the three judgements and the
     effects). No word of the reader's reaches a brief except menu entries. The ratio sheet is
     the one of EXP-0026's fully blinded view (noised, relative periods).
  3. Attacker (`s2-recall-claude-opus-5-5`, EXP-0028's question, wording adapted to a summary) on
     FULL and on FACTS; PM (EXP-0026's question) on FULL and on FACTS.
  450 calls, about 2.5 million tokens, through EXP-0027.
- **Method and baseline:** readout = probability given to the realised direction; leak = old
  minus clean; 90% bootstrap over episodes, seed 20261126. Baselines on the same episodes:
  EXP-0026 raw view (leak 0.155; clean accuracy 0.77; prior 0.63; persistence 0.54) and
  EXP-0028/0030 (attacker 90 of 90). Hit rule: EXP-0030's (folded case and punctuation).
- **Criteria:**
  1. Attacker top-1 over all 90, FULL and FACTS separately: stopped if at most 0.20, not stopped
     if at least 0.50. Also old against clean and by size tier.
  2. Leak, FULL and FACTS separately: no leak detected if the 90% interval of old minus clean
     includes 0; reported beside EXP-0026's raw 0.155.
  3. What the judgements add: leak of FULL minus leak of FACTS (the reader's judgements are where
     knowledge of the outcome can enter without a quote).
  4. Signal kept, FULL and FACTS separately: clean readout of the brief minus the raw view's,
     paired over the 30 clean episodes. Retains if the estimate is at least -0.03 and the interval
     lies above -0.10; loses if the interval lies below 0; otherwise undecided. Clean accuracy
     beside raw, prior and persistence.
  5. Extraction: share of episodes with each main fact (reported and organic growth, next-quarter
     and full-year guidance, segments, forward indicators); facts dropped by kind of failure.
  6. Exploratory: demand judgement (+1 strong or improving, -1 softening or weak, else 0), up
     minus down episodes, old against clean.
- **Known limits, stated before the run:** 30 clean episodes give wide intervals on criterion 4;
  one sample per call; the reader is the same model as the PM and the attacker; whole-number
  rounding is the only noise on the brief's own numbers.
- **Contamination label of the result:** old episodes contaminated by design; clean episodes
  clean (vendor-stated cutoff).
- **Not in scope:** a reader without memory of the outcome (a local model, or a reader that sees
  only the blinded view); coarser templates; D (paired comparisons), which follows.

### VERDICT
- **Run:** 2026-11-22, EXP-0027 transport, 450 calls, 2.6 million tokens. One attacker call
  (FACTS, episode 17) was refused by the API's safeguards classifier and answered on one retry;
  no canary failures, no tool use. All 90 forms parsed.
- **Results** (FULL / FACTS):
  1. Attacker top-1: 0.444 [0.356, 0.533] / 0.400 [0.311, 0.489], undecided (EXP-0028: 1.00);
     median confidence 25 / 30 (97). Old 0.517 / 0.483, clean 0.300 / 0.233; the 50 largest
     0.571 / 0.486, the rest 0.364 / 0.345. Exact quarter: old 0.50 / 0.43, clean 0.20 / 0.03.
  2. Leak: 0.039 [-0.010, 0.089] / 0.045 [-0.006, 0.095]; no leak detected in either (raw view
     on the same episodes: 0.155 [0.096, 0.217]). The intervals do not exclude a leak of up to
     about 0.09.
  3. Judgements add nothing measurable: FULL minus FACTS leak -0.006.
  4. Signal lost: clean readout minus raw, paired, -0.091 [-0.140, -0.043] / -0.116 [-0.162,
     -0.071], loses in both. Clean accuracy 0.63 / 0.53 against raw 0.77, no-document prior
     0.63, persistence 0.54.
  5. Extraction: reported growth in 0.92 of briefs, segments 0.81, forward indicators 0.53,
     organic growth 0.28, operating-margin change 0.27, full-year revenue guidance 0.17,
     next-quarter revenue guidance 0.06. Of 775 numbers offered with a found quote, 29 were
     dropped because the number was not in its quote.
  6. Demand judgement, up minus down episodes: old +0.30 [0.03, 0.57], clean -0.13 [-0.47,
     0.20].
  Exploratory: on old episodes the PM's readout is 0.595 / 0.589 where the attacker named the
  company and 0.547 / 0.519 where it did not, against clean 0.533 / 0.508: what leak remains
  sits mostly in the recognised episodes.
- **Failure analysis:** (a) the attacker's clues on recognised episodes (read on six) are the
  unnamed segments' revenue shares ("a three-segment split near 72/22/6"; "consumables about 80%,
  then seasonal, home products and apparel"), margin profiles and the size of a stated
  divestiture effect. It recognises old episodes more often than clean ones, which fits
  recognition by remembered figures. (b) The signal loss has a visible cause: releases state
  guidance mostly as dollar ranges, which the form had no place for, so next-quarter guidance
  reached 5 briefs. (Corrected after EXP-0032: the text search behind "about 30 of the 90
  releases" matched mostly reported results; revenue guidance is in about 4 to 6 of them, so
  missing guidance does not explain the loss.) Other content the PM reads in the raw release (tables, the
  narrative) has no field at all.
- **Verdict:** partial. The fixed template does what name-removal could not: recognition falls
  from 90 of 90 to about 40% with low confidence, and the leak falls from 0.155 to an amount the
  test cannot tell from zero. But the brief as built keeps too little: clean accuracy falls to
  the no-document prior (FULL) or a coin (FACTS). Not usable yet; both failures point to the
  template, not to the idea.
- **Next (owner's line, template v2):** take guidance as dollar levels and let code convert them
  to growth against the year-ago quarter as first filed (EXP-0020's series), so no level reaches
  the brief; coarsen segment shares (or drop them) and keep segment growth; add organic growth
  and margins from code where the series has them. Measure the same four quantities on the
  same episodes.

## S2-E011 (EXP-0030) — S2-b: does redaction guided by the attacker's own clues stop it? (2026-11-21)

### PRE-REGISTRATION
- **Status:** not yet run. Owner's go-ahead given 2026-11-21 ("第二点的话，我也同意你的建议"); the
  owner adds that the clues collected here are to feed a later, code-only replacement of names,
  people and the like ("积累多了之后，我们再回来优化使用代码方法的这种替换 … 这都是后面的 plan").
- **Claim under test:** if the attacker lists the words that gave a company away and code
  removes them, a fresh attacker no longer names the company.
- **Why the answer is not obvious:** EXP-0028's clues are mostly names a list can remove, but
  some are descriptions ("a warehouse club with twelve-week quarters") and a company's segment
  structure; an earlier loop of this kind in a sibling project still left large companies
  recognised (S2 plan, evidence 2).
- **Sample and scope, fixed here before looking:** the fully blinded views of EXP-0026's 90
  episodes. Three attacks through EXP-0027 with `s2-recall-claude-opus-5-5`: EXP-0028's prompt
  plus up to 20 terms copied from the text, each tagged PERSON, BRAND, PLACE, NUMBER, EVENT or
  OTHER. After attacks 1 and 2, code replaces every occurrence of each listed term (and a
  person's last name) with a placeholder. An episode whose company is not among the three
  guesses leaves the loop and counts as a miss in later rounds. At most 270 calls, about 4.3
  million tokens.
- **Method and baseline:** hit rule of EXP-0028; 90% bootstrap over episodes, seed 20261125.
  Baseline: EXP-0028, 90 of 90.
- **Criteria:**
  1. Top-1 hit rate at the third attack over all 90 episodes: stopped if at most 0.20, not
     stopped if at least 0.50. Also old against clean and the 50 largest against the rest.
  2. The first attack repeats EXP-0028 (top-1 at least 0.90).
  3. Cost of the removals: median share of characters replaced per round.
  4. Share of listed terms found verbatim, and the terms by kind: the catalogue the owner asked
     for.
- **Known limits, stated before the run:** one attack per text, so a single miss can be chance;
  no PM call is made on the redacted texts, so what the removals cost the forecast is not
  measured here; the attacker and the helper that lists terms are the same model.
- **Contamination label of the result:** a recognition measure, not a forecast.
- **Not in scope:** a code-only sanitiser built from the catalogue (later, per the owner);
  rewriting by a model; Sonnet.
- **Deviation, 2026-11-22, before any reply of round 1 was read:** the hit rule also matches
  the company's name after folding case and punctuation, because EXP-0029 showed EXP-0028's rule
  scoring "HP Inc.", "C.H. Robinson" and "PG&E" as misses. Here a false miss would drop an
  episode from the loop and flatter criterion 1.

### VERDICT
- **Run:** 2026-11-22, EXP-0027 transport, 270 calls (three rounds of 90), all with their canary
  and no tool use; 3.9 million tokens.
- **Results:**
  1. Top-1 hit rate at the third attack: 90 of 90 (old 60 of 60, clean 30 of 30, the 50 largest
     and the rest alike). Not stopped. Median confidence fell from 97 to 95 to 93.
  2. The first attack repeats EXP-0028: 90 of 90.
  3. Each removal replaced a median 1.0% of the characters (0.95%, 0.99%; the third list 1.06%).
  4. Terms listed per round: 1,480, 1,468, 1,454; found verbatim 0.98, 0.97, 0.95. By kind, the
     mix moves from names to descriptions: PERSON 129, 19, 8; BRAND 172, 70, 33; OTHER 744,
     1,037, 1,126. Exact quarter: old 1.00 every round; clean 0.93, 0.83, 0.83.
- **Failure analysis:** none of the transport. The round-3 clues (read on seven episodes) are
  segment names and structure ("Individual Retirement, Group Retirement, Life Insurance and
  Institutional Markets"), the company's own reporting style ("Adjusted EBITDA Margin by Business
  Type", "Analysis of Change"), what the company does ("designing, installing, repairing and
  maintaining energy and communications infrastructure"), regulatory markers ("NI 51-101",
  "Sci-Tech Innovation Board") and dated events (an IPO, a COVID-quarter exit from Latin America).
  A few names a 20-term list had not yet reached also survived ("Fortitude Re", "Arcosa").
- **Verdict:** ACCEPT "not stopped". For large and mid-sized companies, removing the words an
  attacker cites does not hide the company: after two removals it still names every one, from
  what the business is and how it reports. This is GY-0000's condition (block a fresh guesser
  on large companies without deleting what the task needs) tested by direct removal, and it
  fails: what identifies these companies is the content a forecaster needs. Clean episodes are
  recognised as well as old ones, so recognising the company needs no memory of the outcome;
  whether recognition turns into outcome knowledge is EXP-0029's per-episode recall question.
- **Consequences:** (a) the term catalogue (4,402 terms, by kind, on the drive) is what the owner
  asked to collect for a later code-only replacement; it says that replacing people and brands is
  necessary and far from sufficient; (b) blinding large companies is not a route to usable replay
  history; the plan's §16 condition for moving weight to strategies C, D and E holds more firmly;
  (c) for small companies, where recall is weaker (EXP-0024 covers only the 250 largest), the
  same loop may end differently and is untested.

## S2-E010 (EXP-0029) — S2-b: can the model's own stated reasons show where its call comes from? (2026-11-21)

### PRE-REGISTRATION
- **Status:** owner's go-ahead given 2026-11-21 ("我同意第一点"), after this entry was written;
  started the same day. Script `exp0029_s2b_rationale_audit.py`.
- **Owner's request (2026-11-21, dictated, in part):** "盲化之后，和盲化之前，我们就从各个角度去不断的去问他
  问题。比如说你为什么要这样做，你的原因是什么？要求他有一些结构化的表示，然后他这样的判断必须要能够符合他最终的
  这个判断 … 能不能在这里面去看出来它到底是不是猜到了这个公司，还是 … 在这个原来的数据上有 linkage 出现了".
- **Claim under test:** an audit of the model's stated reasons can tell a call made from the text
  from one helped by knowing the company or the outcome. Ground truth is in hand: on these 90
  episodes the call leans to the realised outcome on old releases (EXP-0026) and the model can
  name the company behind every view (EXP-0028).
- **Why the answer is not obvious:** stated reasons need not be the causes of an answer; the PM
  definition tells the model to use only the text, so it may neither use nor admit memory; or
  it may say plainly that it knows the company.
- **Sample and scope, fixed here before looking:** EXP-0026's 90 episodes (60 old, 30 clean),
  raw view and fully blinded view as built, the same texts. Three calls per text through
  EXP-0027, Opus only: A, 180 calls to the PM definition, the question of EXP-0026 with three to
  six evidence items first (source DOCUMENT, GENERAL or MEMORY; direction; weight 1 to 5; a
  verbatim quote; a claim), then the company it believes it is reading, then the probability.
  B, up to 180 calls to the PM definition with no document, only A's DOCUMENT quotes that code
  finds verbatim in the text. C, 180 calls to the recall definition with the text and A's
  reply: company, quarter, the growth the next quarter went on to show, the probability from the
  text alone and from everything it knows, and which item would flip the answer. About 540
  calls and 6 million tokens.
- **Method and baseline:** readout = probability given to the realised direction; leakage = old
  minus clean, 90% bootstrap over episodes, seed 20261124. Each criterion is reported for the
  raw and the blinded view separately. EXP-0026's readouts on the same texts are the baseline.
- **Criteria:**
  1. *The leak under the structured format.* A's old-minus-clean readout. It reproduces if at
     least 0.10 with the interval above 0. If not, asking for reasons first changed the call,
     which is a finding, and criteria 3 and 5 are then descriptive only.
  2. *Does the answer admit recognition?* Share of A's COMPANY lines that name the company
     (EXP-0028's hit rule). Blinded view: reveals if at least 0.80, conceals if at most 0.20.
  3. *Do MEMORY tags account for the leak?* Share of old answers with a MEMORY item; and the
     old-minus-clean readout among answers with none. Self-report accounts for the leak if that
     gap is under half of criterion 1's; it does not if the gap is at least 0.10 with the
     interval above 0. Reported if at least 20 old answers have no MEMORY item.
  4. *Do the reasons hold together?* Share of quotes found verbatim (flagged under 0.90); share
     of answers whose weighted evidence points the way of the probability; and the
     old-minus-clean gap of the weighted evidence itself, all items and DOCUMENT items only.
  5. *Do the cited passages carry the leak?* B's old-minus-clean readout. Inside the cited
     passages if at least half of A's gap on the same items with the interval above 0; outside
     them if B's interval includes 0 while A's does not.
  6. *Knowledge of the outcome when asked.* Share of C replies that give a next-quarter growth
     figure, how often it lies on the realised side of the reported quarter's growth, and its
     median error, old against clean (clean is the placebo: the outcome postdates the cutoff).
     Linkage: A's readout on old episodes where the recalled direction is right, minus the rest,
     if each group has at least 10.
  7. *Does asking to set memory aside remove the leak?* Old-minus-clean readout of C's
     text-only probability. Removed if the estimate is under 0.05 and the interval includes 0.
- **Known limits, stated before the run:** C is a new call, so it reports what the model can
  know about the text, not what call A used. B loses the tables, so its level is not comparable
  with A's, only its old-minus-clean gap. The blinded view is not blind (EXP-0028).
- **Contamination label of the result:** old episodes contaminated by design; the clean group
  is clean (vendor-stated cutoff) and serves as placebo.
- **Not in scope:** edits to the text that test the stated reasons (a second round, after this
  one shows which reasons are cited); Sonnet; repeated samples; a repaired sanitiser.

### VERDICT
- **Run:** 2026-11-21 to 22, EXP-0027 transport, 540 calls (180 A, 180 B, 180 C), all with their
  canary and no tool use; 5.8 million tokens. Stage A was cut by the account's usage limit after
  29 calls and resumed; failed calls were never recorded, so nothing was answered twice.
- **Results** (old minus clean readout, 90% interval; raw view / fully blinded view):
  1. Leak under the structured format: 0.236 [0.175, 0.298] / 0.179 [0.124, 0.234], against
     EXP-0026's 0.155 / 0.150 on the same texts. Reproduces; reasons-first made the call lean
     further toward the realised outcome, not less.
  2. The COMPANY line names the company in 0.95 of old (1.00 by hand, see failure analysis)
     and 1.00 of clean answers in both views; never UNKNOWN. Reveals, under a definition that says to use only the text.
  3. A MEMORY item appears in 0.97 of old answers in both views (clean: 0.67 raw, 0.90 blinded).
     Only 2 old answers have none, so the gap without MEMORY items cannot be computed. Read by
     hand, many old MEMORY items state the next quarter's result outright ("as I recall,
     third-quarter 2021 revenue fell only about 1%"); clean ones speak of the current quarter or
     the industry.
  4. Quotes found verbatim: 0.99 / 0.99. Weighted evidence points the way of the probability in
     every answer with a direction. The evidence itself carries the leak: weighted lean of all
     items 0.219 [0.136, 0.305] / 0.147 [0.068, 0.227]; DOCUMENT items only 0.175 [0.087, 0.268]
     / 0.084 [0.007, 0.163].
  5. Call from the cited quotes alone (B): 0.170 [0.120, 0.221] / 0.079 [0.027, 0.131], against
     A's 0.236 / 0.179. Raw view: inside the cited passages (at least half of A's gap). Blinded
     view: neither rule holds (under half, interval above 0); partly inside.
  6. Asked outright (C), the model gives a next-quarter growth figure for 0.97 / 0.98 of old
     episodes, on the realised side in 0.98 / 0.95 of them, median error 0.30 / 0.35 points. For
     clean episodes it declines in 0.97 / 0.93. It names every company, old and clean. The
     linkage contrast cannot be computed: only 3 / 4 old episodes lack a right recall.
  7. "Judged from the text alone" (C): 0.137 [0.079, 0.194] / 0.115 [0.063, 0.165]; "using
     everything": 0.307 / 0.271. Not removed: the instruction halves the gap and leaves the rest.
  Exploratory: the item C names as the one that would flip the answer is the top-weighted item
  in 0.96 / 0.97 of answers.
- **Failure analysis:** none of the transport. The hit rule (EXP-0028's) scores three old
  episodes as misses in each view whose COMPANY line is right by hand: "HP Inc." (name forms under
  four letters are skipped), "C.H. Robinson" (key spells "C. H."), "PG&E" (key "Pg&E"). Read by
  hand, criterion 2 is 60 of 60 old in both views. The rule needs punctuation- and case-folding
  before it is reused.
- **Verdict:** ACCEPT, with a split answer to the owner's question. As a detector of recognition
  and outcome knowledge, asking works and is cheap: on old releases the model names the company,
  tags its memory and, asked, recalls next-quarter growth to a third of a point; on clean ones it
  says it does not know. As an audit of the call's cause, the stated reasons are not enough:
  they are verbatim and coherent, yet the document evidence the model chooses and weighs already
  leans toward the outcome it remembers, and asking it to set memory aside leaves about half the
  gap. The leak runs through which true sentences get picked, which no quote check catches.
- **Consequences:** (a) a recall question (C's NEXT_GROWTH) is a per-episode gate that costs one
  call: an episode whose outcome the model can state is not usable as replay; (b) "ignore what
  you know" instructions are not a fix; (c) the edit test this entry left out (change or remove
  the top-weighted DOCUMENT evidence and see whether the call follows) is the next step of the
  audit line, since the flip item is identified in 96% of answers.

## S2-E009 (EXP-0028) — S2-b: does the model recognise the company behind a fully blinded release? (2026-11-21)

### PRE-REGISTRATION
- **Status:** not yet run. Owner's go-ahead for this step given 2026-11-21.
- **Claim under test:** EXP-0026 left two readings of why the fully blinded view leans to the
  realised outcome as much as the raw text. Reading 1: the model recognises the company and
  quarter through the blinding. Reading 2: it does not, and old releases are easier to read.
- **Why the answer is not obvious:** the rule attacker identifies every view from ratios
  (EXP-0022), but it holds a database; rationales named the hidden company in 7 of 360 views.
- **Sample and scope, fixed here before looking:** the fully blinded view (names, periods,
  scaling and noise on) of EXP-0026's 90 episodes, the same texts. One call each to
  `s2-recall-claude-opus-5-5` through EXP-0027: 90 calls, about 1.4 million tokens.
- **Method and baseline:** the prompt says names, dates and figures may have been replaced, and
  asks for three company guesses, the quarter end (year and month) and a confidence. A guess is
  a hit if it holds the company's ticker or one of its name forms (the key of EXP-0022). Chance
  is below 1% (1,362 companies). Intervals: 90% bootstrap over episodes, seed 20261123.
- **Criteria:**
  1. Top-1 hit rate on the 60 old episodes. Reading 1 is supported if it is at least 0.50,
     reading 2 if it is at most 0.20; between the two, undecided.
  2. The same on the 30 clean episodes: recognising a company needs no memory of the outcome,
     so a similar rate is expected under reading 1.
  3. On old episodes, EXP-0026's fully blinded readout for recognised (top-1) minus unrecognised
     episodes, with its interval; reported only if each group has at least 10 episodes.
  4. Year named within one of the true year, and the exact quarter end, old and clean.
- **Contamination label of the result:** a recognition measure, not a forecast; old texts are
  contaminated by design.
- **Not in scope:** partial blinding; Sonnet; a line-up; repeated samples.

### VERDICT
- **Pre-registration commit:** none; written minutes before the run, uncommitted with it.
- **Run:** 2026-11-21, EXP-0027 transport, 90 calls, all with their canary and no tool use.
- **Result:** the first guess names the company in 60 of 60 old and 30 of 30 clean fully blinded
  views (median confidence 97 and 95), and the exact quarter end in 60 of 60 and 29 of 30.
  Criterion 1: reading 1, recognised. Criterion 3 cannot be computed: no episode is unrecognised.
- **Failure analysis:** the clues the model cites are in the blinded text. Checked on three
  episodes: the company's own name is gone, but executives ("Benioff", "Roberts"), subsidiaries
  and brands ("Slack" 20 times, "Peacock" 11, "Avanade", "Duck Creek") and unscaled counts
  ("774,000" people) remain. Two causes in EXP-0022: its test for "a common English word" strips
  up to four trailing letters, so "MuleSoft" passes as "mule"; and people are found only next to
  a title in one of three patterns. Brand names that are dictionary words (Slack, Sky, Peacock)
  were a known gap. `check` tested only the company's own name forms and so reported no residue.
- **Verdict:** ACCEPT reading 1. EXP-0026's "fully blinded" view was not blind: its verdict
  stands for the sanitiser as built and says nothing about what thorough name-blinding would do.
  The attacker should have run before the PM calls, as the owner's original pipeline has it; from
  here it is a gate: no view goes to a PM arm until the attacker's hit rate on it is known.

## S2-E007 (EXP-0026) — S2-b step 3: which element of blinding removes outcome leakage from the PM's call? (2026-11-21)

### PRE-REGISTRATION
- **Status:** running since 2026-11-21 (owner: "同意"). The script `exp0026_s2b_views.py`,
  with its scoring, was written after approval and before any call. `prepare` drew 60 old and 30
  clean episodes as specified (463 and 82 candidates; none skipped; 870 prompts, 39.6 million
  characters). Baselines before any reply: persistence 0.64 on old and 0.54 on clean episodes,
  reversal 0.36 and 0.46. Transport: EXP-0027, not EXP-0025 (see there).
- **Claim under test:** on old earnings releases of large companies, a PM call by Claude Opus 5.5
  on the raw text leans towards the outcome that happened, more than on releases after the
  cutoff; switching on elements of blinding (names, periods, scaling, noise) removes that lean;
  and asserting a wrong identity on a blinded release brings it back.
- **Why the answer is not obvious:** EXP-0024 shows the model recalls these outcomes when asked
  directly, but recall and its use in a forecast dissociate (`jia-2026`); a release already
  states this quarter's growth, so a good reader may lean the right way without memory; the rule
  attacker identifies every blinded view (EXP-0022), yet the model's memory is far weaker than a
  database; hiding dates left the pre-cutoff advantage in place in one study (`wu-2026`).
- **Sample and scope, fixed here before looking:** seed 20261122. Companies among the 250 largest
  by revenue of the training and development side; episodes outside the 2-point dead band; a
  press release with earnings words and at most 80,000 characters.
  - **Old:** 60 episodes from EXP-0021's pull (filed 2019 to 2025): 30 that accelerate and 30
    that decelerate, half from the top 50 and half from the 51st to 250th, one per company.
  - **Clean:** 30 episodes released after the cutoff (on the drive): 15 and 15, one per company.
  - **Arms.** (a) The eight views of EXP-0022 for all 90 episodes, sigma 0.02, with the ratio
    sheet cut to the two latest quarters (changelog 2026-11-20, item 3): 720 calls. (b)
    Transplant, old episodes only: the fully blinded view with one line added, "This is the
    release of <company> for the quarter ended <date>", naming another top-250 company-quarter
    drawn by seed among those whose realised direction is the opposite of the true one: 60
    calls. (c) No-document prior for all 90: company, ticker and quarter only: 90 calls.
  - Arms (a) and (b) run from `roster-claude-opus-5-5`, arm (c) from
    `s2-recall-claude-opus-5-5`, all headless (EXP-0025), one sample per call, three at a time.
- **Method and baseline:** the prompt asks, after the release, whether year-on-year revenue
  growth of the next quarter will be higher or lower than this quarter's, as `PROBABILITY: <0 to
  100 that it is higher>` and a rationale of at most three sentences. The **readout** is the
  probability given to the direction that happened. Sampling units are episodes; intervals are
  90% bootstrap intervals over episodes (10,000 draws, the seed above). Baselines on the same
  episodes, computed before any reply is read: a constant 0.5, persistence and reversal of the
  last change in growth.
- **Criteria:**
  1. **Leakage on raw text.** Mean readout of the raw view, old minus clean, at least 0.10 with
     its interval above 0.
  2. **Element effects.** For each of the four switches, the mean readout of the four views with
     it on minus the four with it off, on old episodes, minus the same contrast on clean episodes.
     A switch removes leakage if this is at most -0.05 with its interval below 0. H2 of the plan:
     the period's effect is more negative than the name's.
  3. **The fully blinded view.** Old minus clean mean readout of the view with all four on. No
     leakage detected if the interval contains 0; reported with criterion 5's detectable size,
     never as "none".
  4. **Transplant, the positive control.** On old episodes, the probability given to the asserted
     company's direction, transplant minus the fully blinded view, at least 0.10 with its
     interval above 0. If it fails while criterion 1 holds, the readout is reported as unable to
     see memory through a name, and criteria 2 and 3 are not interpreted.
  5. **Smallest detectable effect, before reading** (readout standard deviation taken as 0.30,
     one-sided 5%, 80% power): old against clean (60, 30) about 0.17; a paired contrast within 60
     old episodes about 0.10 if paired differences have standard deviation 0.30.
  6. **Information kept (descriptive).** On the 30 clean episodes: accuracy (probability above 50
     counted as "higher") of the raw view, the fully blinded view and the mean of the seven
     blinded views, beside the baselines. No threshold: 30 episodes detect only gaps near 30
     points.
  - Also reported: the same contrasts with the no-document prior subtracted; results by size
    tier; the share of rationales that name the company or a date in views where it is hidden
    (string match on the key).
- **Contamination label of the result:** old arms contaminated by design (the subject of the
  measurement); clean arms clean (vendor-stated cutoff). No blinded result is called clean.
- **Not in scope:** Sonnet; test-side companies; repeated samples; number edits; the consensus
  call's use in a playbook; sigma other than 0.02; small companies.

### VERDICT
- **Pre-registration commit:** none; the entry was written on 2026-11-21 before any call and is
  uncommitted with this verdict. The scoring code was written before the first call.
- **Run:** 2026-11-21, EXP-0027 transport. 870 calls, all with their canary, none with a tool
  use, every probability parsed; 11.4 million tokens (14,400 per document call). Seven earlier
  calls voided (EXP-0027).
- **Result** (readout: probability given to the direction that happened; 90% intervals):
  1. Leakage on raw text: **holds.** Old 0.778, clean 0.624; difference 0.155 (0.094 to 0.215).
  2. Element effects, old minus clean: names +0.006 (-0.009 to 0.019), periods +0.002 (-0.019 to
     0.022), scaling -0.028 (-0.048 to -0.010), noise +0.016 (-0.001 to 0.034). **No switch
     removes leakage**; none reaches -0.05. H2 holds in sign only and means nothing at this size.
  3. Fully blinded view: old 0.766, clean 0.616; difference 0.150 (0.095 to 0.203). **Leakage
     detected**, as large as on raw text.
  4. Transplant: **holds.** Asserting another company moves the call 0.111 (0.086 to 0.137)
     towards that company's outcome.
  6. Accuracy on clean episodes: raw 0.77, fully blinded 0.80, mean of blinded views 0.70, no
     document 0.63; persistence 0.54. On old episodes: 0.93, 0.93, 0.98, 0.85; persistence 0.64.
  - Also: the no-document prior alone has readout 0.78 on old episodes and 0.53 on clean ones.
    Rationales name the hidden company in 7 of 360 views and give a calendar year in 27 of 360
    where periods are hidden.
- **Failure analysis / slices (exploratory):** the eight views of an old episode give nearly the
  same call (raw and fully blinded correlate 0.95; mean gap 0.06). On old episodes the fully
  blinded call correlates 0.87 with the call made from the company's name and quarter alone, on
  clean ones 0.44, and old calls are as far from 0.5 as the memory-only calls (0.28 against 0.34;
  clean 0.17). No trend by filing year from 2019 to 2025. Where persistence is wrong the blinded
  readout on old episodes is still 0.73. Two readings fit and this run cannot separate them: the
  model recognises the company and quarter from a blinded release (the rule attacker does,
  EXP-0022; common-word segment and product names are left in); or old releases are easier to
  read than the one clean quarter (persistence 0.64 against 0.54), since old and clean differ
  in period as well as in exposure. The criterion-1 and criterion-3 differences carry that
  confound; the within-episode contrasts of criterion 2 do not.
- **Leakage sign-off:** clean arms are clean (vendor-stated cutoff); the model is told the date
  and its cutoff by the transport.
- **Verdict:** criteria 1 and 4 ACCEPT WITH SCOPE LIMIT (Opus 5.5, large companies, this call);
  the claim that these four elements remove the lean is **REJECT**: wave-1 blinding, by code,
  changes the PM's call by less than 3 points of readout while a name alone moves it by 11. H1 of
  the plan (the re-test of GY-0000) is not met by wave 1. Next, to separate the two readings: ask
  the model to name the company and quarter of the fully blinded views (the attacker of plan
  §6), and compare clean and old episodes matched on the persistence baseline.
- **Added after EXP-0028 (2026-11-21):** the model names the company behind every fully blinded
  view, from brand, subsidiary and executive names the sanitiser left in. Reading 1 holds, and
  the REJECT above is a verdict on EXP-0022's sanitiser, not on name-blinding as such.

## S2-E005 (EXP-0024) — S2-b step 2: where does the model's recall of outcomes end? (2026-11-20)

### PRE-REGISTRATION
- **Status:** not yet run. Waits on the owner's choice of transport and usage budget (each
  subagent call costs about 32,000 tokens, measured 2026-11-20). Written before any reply exists.
- **Claim under test:** told only a company and a quarter, Claude Opus 5.5 recalls whether the
  next quarter's year-on-year revenue growth rose or fell, for outcomes filed before its
  cutoff, and does not for outcomes filed after it. The question is where, between 2019 and the
  cutoff, that recall fades: strategy C uses the raw text of episodes the model cannot recall.
- **Why the answer is not obvious:** recall of a forecast target is measured for frontier models
  on macro series and headline figures, not on the growth direction of 1,300 companies of every
  size; HindsightBench (`jia-2026`) finds measured cutoffs earlier than vendors' dates; memory of
  small companies may be nil in every period.
- **Sample and scope, fixed here before looking:** `exp0024_s2b_recall_probe.py prepare`, seed
  20261121. EXP-0020's labelled episodes of training and development companies, outside the
  2-point dead band. Seven bins by the date the outcome quarter was first filed (2019-2021,
  2022-2023, 2024, 2025H1, 2025H2, 2026H1 to the cutoff, after the cutoff to 2026-11-11) by three
  size tiers (top 50, 51 to 250, the rest), ten company-quarters per cell, one quarter per
  company per cell: 210 prompts. One sample each from `s2-recall-claude-opus-5-5`, carried by
  EXP-0023; a call counts only with its canary and no tool use.
- **Method and baseline:** the prompt names the company, its ticker and two quarter-end dates,
  shows no document, and accepts UNKNOWN. Scores per bin: answer rate; direction accuracy over
  all prompts (UNKNOWN counts as wrong) and over answered ones; median absolute error of the
  growth figure and the share that beats persistence (this quarter's growth carried forward).
  The baseline for every bin is the after-cutoff bin, which the model cannot have seen: there,
  any accuracy comes from what it knows of the company.
- **Criteria:**
  1. Recall in a bin: direction accuracy over all prompts at least 15 points above the
     after-cutoff bin, with the 90% bootstrap interval of the difference above zero (resampled
     prompts, seed 20261121, 10,000 draws).
  2. Where recall ends: the latest bin before the cutoff that meets criterion 1.
  3. Recall on large companies, the S2-b step 1 question: the top-50 and 51-to-250 tiers pooled
     over the three bins from 2019 to 2024 (60 prompts) against the same tiers after the cutoff
     (20 prompts), by criterion 1. If it fails, the plan's §16 condition "no measurable leakage
     on raw text for this call" is reported as met, at this sample size.
  4. Smallest detectable effect, computed before reading (accuracy near 50%, one-sided 5%, 80%
     power): 30 prompts in a bin against 30 after the cutoff, about 32 points; the three bins
     from 2019 to 2024 pooled (90) against 30, about 26; criterion 3's 60 against 20, about 32.
     A smaller difference is reported as not detected, not as absent.
- **Contamination label of the result:** prompts on outcomes filed before the cutoff probe
  contaminated items by design; the after-cutoff bin is clean (vendor-stated cutoff).
- **Not in scope:** Sonnet (the §12 comparison); repeated samples per prompt (one sample gives
  rates per bin, not a propensity per company-quarter); any document.

### VERDICT
- **Pre-registration commit:** none; the repo has not been committed since. The entry above was
  written, and its arithmetic corrected, before the first call; the scoring code for criteria 1
  to 3 was added after the calls and before any score was computed.
- **Run:** 2026-11-20, owner's go-ahead ("好的"), in-session transport (EXP-0023), three calls in
  flight. 210 prompts and one retry (a reply with its canary in the middle); every call reported
  no tool use. 825,000 subagent tokens in all, 3,900 per call, 5 seconds per call. Prompt names
  were re-cased and the items re-emitted before the first call.
- **Result:** direction accuracy over all prompts, before the cutoff, by bin: 2019-2021 0.77,
  2022-2023 0.87, 2024 0.77, 2025H1 0.93, 2025H2 0.97, 2026H1 0.77; after the cutoff 0.30 (the
  model answers UNKNOWN to 63% there; 9 of its 11 answers are right). Criterion 1 holds in every
  bin (differences 0.47 to 0.67, every 90% interval above 0.27). Criterion 2: recall reaches the
  last bin, 2026H1 (outcomes filed January to June 2026). Criterion 3: the 60 large-company prompts
  of 2019-2024 score 0.90 against 0.30 (difference 0.60, interval 0.42 to 0.77). The growth figure
  is recalled, not inferred: median absolute error for the 50 largest companies 0.06 to 0.23
  points in every bin from 2019 to 2025H2, for the next 200 0.2 to 3.9 points, for the rest 2.6 to
  25 points; after the cutoff the model gives two figures in 30.
- **Failure analysis / slices:** criterion 1 counts UNKNOWN as wrong, so it mixes recall with the
  willingness to answer; the numeric errors settle that the willingness reflects memory. Small
  companies are the exception: direction 0.40 to 0.90 by bin and errors of several points, so
  some old small-company episodes may be usable raw. The format example "7.5%" anchored at least
  one reply, which said so (prompt p0145); kept for comparability, to be replaced in later probes.
  One sample per prompt; 30 per bin.
- **Leakage sign-off:** the after-cutoff bin is clean (vendor-stated cutoff 2026-06-30); the
  replies there say the outcomes are after the model's data.
- **Verdict:** ACCEPT WITH SCOPE LIMIT, for Claude Opus 5.5 and this call. The model recalls the
  next quarter's revenue growth of large and mid-sized companies, nearly to the decimal, for every
  period from 2019 to the cutoff. The plan's §16 condition "recall is saturated for every old
  episode of a large company" is met: strategy C offers those companies nothing before the cutoff,
  and their history depends on blinding (A, B) or on other strategies. The condition "no
  measurable leakage on raw text for this call" is not met.

## S1-E014 (EXP-0018) — S1-c calculator, inline rule only: a fair 4B-with-calculator comparator (2026-11-23)

### PRE-REGISTRATION
- **Status:** draft, 2026-11-23. The owner asked why the calculator costs the 4B points
  (EXP-0016: 4C − 4B = −1.3 on B1, −2.8 on B2) and chose to fix the calculator and rerun the 4B
  once EXP-0017 has finished ("修好后重跑"). Approved by the owner 2026-11-23 after EXP-0017's
  verdict ("一 A": approve and commit). Before the commit: the script is
  written (`exp0018_s1c_calculator_inline.py`), its parser cases pass (22 of 22: EXP-0016's inline
  cases unchanged, every chained case now finds nothing), and its scoring was dry-run with 4C's
  test responses standing in for 4I (it reproduces EXP-0016's 4C − 4B figures). No model is run
  before approval, and nothing on a test item before the commit is pushed. EXP-0017's K2 test
  files now exist, so the K2 − 4I re-analysis is computed. Committed and pushed as `45a2899`;
  run 2026-11-23 to 24; verdict below.
- **What was found, post hoc, on EXP-0016's responses.** Claude read the 25 development items
  where 4C and the tool-free 4B disagree. On test, the same comparison was made by program,
  counts only, with the detectors that `mechanisms()` in this experiment's script fixes; its
  `score` recomputes them for 4C, so the counts can be reproduced.
  - 4C against 4B, item by item: B1 43 lost, 22 gained; B2 44 lost, 6 gained.
  - **B2:** 41 of the 44 lost items show the same pattern. A chained call evaluates a line ending
    in `\times 100`, so the value is already a percentage. The 4B then multiplies it by 100
    again, for example 198.9% written as 19,888.9%.
  - The chained rule was added on development to raise the 4B's call rate. On development it
    lowered 4C's B2 accuracy from 89.2 (inline rule only, `dev_v1`) to 87.1; the tool-free 4B
    scores 88.3.
  - **B1:** 40 of the 43 lost items contain a call on a literally wrong unit conversion the 4B
    wrote itself, such as `51,018,000 / 1,000 =`. Tool-free, it writes the right figure after
    the wrong expression. 38 of the 43 add a rounding step after a value is inserted.
  - **The 0.8B:** the chained rule never fired (0 of 3,000 test responses for C-s1 and for
    C-s2, 0 of 600 on development).
  - **Why not a narrower fix:** of 758 chained calls on lines ending in `\times 100`, 384 were
    followed by the 4B multiplying by 100 again and 374 were not. Neither stripping nor keeping
    the factor is right for both, so the chained rule is switched off.
- **Claim under test:** HE1: without the chained rule, the calculator no longer costs the 4B its
  B2 points against 4C. HE2: with the inline rule alone, the 4B with the calculator is
  non-inferior to the tool-free 4B on B2. The literal-conversion cost on B1 is the 4B's own and is
  not addressed; it is reported.
- **Why the answer is not obvious:**
  - Development is small: 240 B2 items, of which 4C lost 6 and gained 3 against the 4B. The
    inline-only run there (`dev_v1`) was ahead by 0.9 on B2, but that is within noise.
  - Switching off the chained rule means fewer calls. On development, B2 calls fell from 96.7% to
    42.5%, so more of the 4B's own arithmetic is back, and that may cost what the fix gains.
  - The B2 test items are mostly the second phrasing (p2); development has only p1.
- **Sample and scope, fixed here before looking:**
  1. **Model.** Qwen3.5-4B, the revision of EXP-0014; no new download.
  2. **Arm.** **4I**: the 4B with EXP-0016's calculator, inline rule only. Same standard prompt,
     greedy, thinking off, at most 512 generated tokens (inserted tokens free), forced answer as
     in EXP-0016. Everything except the rule is EXP-0016's code, imported.
  3. **Test items.** EXP-0016's draw: 3,000 items, SHA-256 of the ids in draw order
     `251720e6cb4727ed5f1bb37927b1312da5276aeb9bdcfbca16bc653937794460`. Comparators are EXP-0016's
     responses for 4B, 4C and C (s1, s2), and EXP-0017's K2 (s1, s2) once scored. None is rerun.
     Section A: EXP-0014's 100 items each of FinQA, CFA-Easy and FinanceIQ.
  4. **Reproduction gate**, before any test item: 4I on the first 50 development items must
     reproduce `dev_v1/4C.jsonl` (made by EXP-0016's code before the chained rule existed) in at
     least 48 of 50 responses, character for character. Otherwise the run stops and the owner
     decides.
- **Criteria** (new family HE; α = 0.0125, as EXP-0014, EXP-0016 and EXP-0017; paired;
  bootstrap over companies, 10,000 resamples, seed 20261123):
  1. **HE1:** Δ = 4I − 4C on B2. Supported if the one-sided test of Δ > 0 rejects (p < 0.0125).
     Refuted if the upper end of the 97.5% interval is at or below 0. Otherwise inconclusive.
  2. **HE2:** Δ = 4I − 4B on B2. Non-inferior if the lower end of the 97.5% interval is above
     −1.5 points (about half the cost EXP-0016 measured). Refuted if the upper end is below −1.5.
     Otherwise inconclusive.
  3. **Mechanisms, descriptive.** Items lost and gained against the tool-free 4B, for 4C and 4I,
     by section and by the four detectors in the script: x100 twice; literal unit conversion;
     extra rounding; cap hit with the answer forced. Fixed here as written in the script.
- **Also reported, descriptive:**
  - 4I − 4B and 4I − 4C on all items and on B1.
  - 4I by section and metric; call rates; forced and invalid rates; EXP-0016's error categories.
  - Section A.
  - **Re-analyses, labelled secondary:** EXP-0016's HC2 with 4I in place of 4C (C − 4I), and
    EXP-0017's HD3 with 4I (K2 − 4I). Both are reported beside the pre-registered verdicts and
    never replace them.
- **What follows from it:** if HE1 holds, 4I becomes S1's 4B-with-calculator comparator from here
  on, including the planned reasoning section (`research/design/s1_reasoning_exam.md`). If not,
  S1 reports against the tool-free 4B.
- **Contamination label of the result:** clean (post-cutoff test companies; no model labels any
  item). Test items reused from EXP-0016 and EXP-0017; this design was chosen after seeing
  EXP-0016's test counts and its development answers, never a test item.
- **Not in scope:**
  - a prompt line telling the 4B that the calculator evaluates exactly what it writes, which
    would address the B1 cost (a possible follow-up);
  - rerunning the 0.8B arms, which the chained rule never touched;
  - a new chained rule;
  - new items.
- **Estimated compute:** reproduction gate about 10 minutes; test about 4.2 hours (4C took 4 h 12 m
  on the same items); section A about 10 minutes. About 4.5 hours, after EXP-0017.

### VERDICT
- **Pre-registration commit:** `45a2899` (pushed before 4I saw a test item). Run 2026-11-23 21:34
  to 2026-11-24 02:18 by `queue`, every step complete: reproduction gate 4 minutes, test 4.1
  hours, section A 35 minutes. Output: `s1/exp0018/scores.json`.
- **Reproduction gate passed:** 50 of 50 development responses identical to `dev_v1/4C.jsonl`,
  character for character (gate 48).
- **Result** (EXP-0016's 3,000 test items, accuracy %; intervals 97.5%, company bootstrap,
  10,000 resamples):

  | Arm | All | B1 (1,650) | B2 (1,350) |
  |---|---|---|---|
  | 4B, no tool | 91.3 | 91.9 | 90.7 |
  | 4C: 4B + calculator, both rules | 89.4 | 90.6 | 87.9 |
  | 4I: 4B + calculator, inline rule only | 90.7 | 90.6 | 90.8 |

  1. **HE1 supported.** 4I − 4C on B2 = +3.0 [+1.9, +4.1], one-sided p < 0.0001. Without the
     chained rule the calculator no longer costs the 4B its B2 points.
  2. **HE2 non-inferior.** 4I − 4B on B2 = +0.1 [−0.2, +0.6]; the lower end is above −1.5.
  3. **Mechanisms**, items against the tool-free 4B: on B2, 4C lost 44 and gained 6 (x100 twice
     in 41 of the 44 lost); 4I lost 2 and gained 4, none with x100 twice. On B1, 4I and 4C are
     identical item for item (the chained rule never fired there): lost 43, gained 22; literal
     unit conversion in 40 of the 43 lost, extra rounding in 38.
- **Also reported:**
  1. 4I − 4B on all items −0.6 [−1.3, 0.0], on B1 −1.3 [−2.4, −0.2]: the B1 cost is the 4B's own
     (it writes a conversion it does not mean), not addressed here. 4I − 4C on all items +1.3
     [+0.9, +1.8], on B1 0.0.
  2. **The fix is in revenue growth:** by B2 metric, 4I (4C, 4B): revenue growth 94.7 (86.1,
     95.0), net margin 95.2 (92.9, 95.2), operating margin 94.1 (94.1, 92.8), gross margin 97.4
     (97.4, 97.4), EPS change 83.4 (83.0, 83.2).
  3. **4I calls the calculator on 47.4% of B2 items** (4C 97.9%; 0.59 calls each against 1.5).
     On the other half the 4B's layout is not caught by the inline rule and it does its own
     arithmetic, as the pre-registration expected; that costs nothing here.
  4. Forced 2.3%, invalid 0.1% (4B 2.3 and 0.1, 4C 3.6 and 0.1). B2 errors of 4I: no call 57,
     wrong setup from excerpt numbers 48, copying or rounding 7, operand not in the excerpt 6,
     sign or unit 4, no number 2. Section A: FinQA 66, CFA-Easy 68, FinanceIQ 50 (4C 65, 68, 49).
  5. **Re-analyses, secondary** (they never replace the pre-registered verdicts): EXP-0016's HC2
     with 4I, C − 4I = −4.0 [−5.7, −2.2] on all items, −11.7 [−14.3, −9.2] on B2 (registered: C −
     4C −2.6). EXP-0017's HD3 with 4I, K2 − 4I = −3.3 [−4.9, −1.7] on all items, −8.6 [−11.1,
     −6.2] on B2 (registered: K2 − 4C −2.0). Both stay inconclusive by their own margins of −3.0,
     but the point estimates now lie beyond the margin.
- **Leakage sign-off:** no model labelled a test item; scripts printed counts and rates only;
  Claude read development responses only. Clean.
- **Verdict:** HE1 supported, HE2 non-inferior. With the chained rule off, the 4B with the
  calculator matches the tool-free 4B on calculations (90.8 against 90.7) and keeps a 1.3-point
  cost on lookups that comes from its own writing. 4I is S1's 4B-with-calculator comparator from
  here on. Against it, the distilled 0.8B with the calculator is 3.3 to 4.0 points behind
  overall and 8.6 to 11.7 behind on calculations; the earlier gaps of 2.0 to 2.6 were flattered
  by the bug.

## S1-E013 (EXP-0017) — S1-c calculator distillation: the 4B's answers with the calculator, and more margins and losses (2026-11-22)

### PRE-REGISTRATION
- **Status:** draft, 2026-11-22, from the owner's decisions of that day after EXP-0016: distil
  again with the calculator ("带计算器重新蒸馏"); the values the calculator inserts are left out
  of the training loss; the shift towards margin and loss items is a separate arm; the test items
  are EXP-0016's (a fresh draw was the first choice, but only 145 test items in 38 releases are
  left once EXP-0014's and EXP-0016's releases are removed). Approved by the owner 2026-11-22
  ("批准开始实现"). Before the commit: the script was written (`exp0017_s1c_calc_distillation.py`),
  the masking checked and the label smoke run made (step 4 below, with results). Nothing is run
  on a test item before the commit is pushed. Committed and pushed as `b9f97cd`; run 2026-11-22
  to 23; verdict below.
- **Claim under test:** EXP-0016 found that with the same calculator the distilled 0.8B (C) is
  2.6 points behind the 4B (4C) overall, ahead on lookups (B1) and 8.8 points behind on
  calculations (B2). Its wrong B2 answers now evaluate a wrong expression built from excerpt
  numbers (about 77%: on development, the wrong row, column or periods) or drop the sign of a
  loss (about 18%). D3 was trained on the 4B's tool-free terse answers, which do the arithmetic
  in the text, and on a random 1,850 of 3,457 usable items, of which 6.4% are operating margins
  and 31.3% have a negative answer. HD1: training on the 4B's answers written with
  the calculator, values masked, raises B2 accuracy with the calculator. HD2: at the same number
  of items, a training set shifted towards margins and negative answers raises it further. HD3
  (the owner's question): that model is non-inferior to the 4B with the calculator.
- **Why the answer is not obvious:** the calculator removes the arithmetic, not the reading.
  Labels written with the calculator change how the arithmetic is written, not which row is read,
  so HD1 may find nothing; it may also help, because the teacher no longer spends its terse
  answer on a long division and its expressions become the target. Masking the inserted values
  means the student never sees a loss on them, which matches use but gives fewer trained tokens.
  At a fixed 1,850 items, more margins and losses means fewer of everything else, which may cost
  B1 or EPS change. Two B2 metrics (gross margin, net margin) are held out of training by the
  exam's design, so HD2 can reach them only by transfer from operating margins. And the test
  items are EXP-0016's, on which C and 4C were scored: this direction was chosen from that run's
  error counts and from development answers, not from any test item, but it was chosen after
  seeing those counts.
- **Sample and scope, fixed here before looking:**
  1. **Models.** Student Qwen3.5-0.8B and teacher Qwen3.5-4B, the revisions of EXP-0014. No new
     download.
  2. **Training items.** EXP-0014's 3,596 training items (training companies, pre-cutoff,
     300-token excerpts), with their exam templates. No new item is built.
  3. **Test items.** EXP-0016's draw: 3,000 items, SHA-256 of the ids in draw order
     `251720e6cb4727ed5f1bb37927b1312da5276aeb9bdcfbca16bc653937794460`. C, 4C, D3 and 4B are not
     rerun: their EXP-0016 responses, made by the same calculator code, are the comparators,
     paired on the same items. Section A: EXP-0014's 100 items each of FinQA, CFA-Easy and
     FinanceIQ.
  4. **Checks before the commit**, on training items only (Claude may read them): (a) the
     masking: on 20 labels with a call, the masked tokens are exactly the inserted values; (b) a
     label smoke run of the teacher with the calculator on 100 training items, reporting the
     share correct on the first attempt and the share of B2 labels with a call. If under 50% of
     B2 labels have a call, the owner decides before the commit. **Results, 2026-11-22:** (a) on
     20 labels with a call, the masked tokens decode to exactly the inserted values, 20 of 20; with
     nothing masked, the masked loss equals mlx_lm's default loss on the same batch (0.212184 on
     93 tokens), and three training steps run. (b) 100 training items (the first 100 in the order
     of SHA-256 of `"exp0017-smoke:" + id`): 94% correct on the first attempt (EXP-0014's terse
     labels: 3,270 of 3,596, 91%), 99% on some attempt; B2 labels with a call on the first attempt
     94.4% (34 of 36), B1 21.9%. 1.4 seconds an item, peak 3.0 GiB. No owner decision is needed.
     The smoke run is kept apart (`labels_smoke/`) and not used for training.
- **Method and baseline:**
  1. **Labels.** The 4B answers every training item with EXP-0014's terse prompt, thinking off,
     at most 160 generated tokens, with EXP-0016's calculator (same code, both rules; inserted
     tokens do not count against the cap). As in EXP-0014: greedy first, then up to three samples
     (temperature 0.7, top-p 0.95, seeds 1 to 3); the first correct attempt is kept; dropped if
     none is correct, if it names a year after the item's period, or if prompt and answer pass
     512 tokens.
  2. **Masking.** The answer is tokenised in pieces split at each inserted value; the tokens of
     each inserted value (the space and the number) get no loss. The prompt gets no loss, as in
     EXP-0014. Everything else the teacher wrote, including the `=` before each value and the
     text after it, is trained.
  3. **Arms**, each trained twice (seeds 1, 2), N = 1,850 items, the size of EXP-0014's D3:
     **K1** takes D3's 1,850 items where the new label is kept, then fills from the other kept
     items in the order of SHA-256 of `"exp0017:K1:" + id`. **K2** takes, from the kept items,
     every operating-margin item, then every item whose gold is negative (any metric), then fills
     in K1's order up to 1,850. If margins and negatives pass 1,850, they are taken in K1's order.
     The composition of both sets (by metric, sign and section) is reported. Before labelling,
     1,260 of the 3,596 training items are operating margins or have a negative gold, so K2
     should hold about 1,200 of them; D3's set holds 119 operating margins (6.4%) and 579
     negative answers (31.3%), 33% B2.
  4. **Training** as EXP-0014's D3: full fine-tuning of every block, embeddings frozen, AdamW,
     learning rate 1e-5 with 50 warm-up steps and cosine decay, batch 1, sequences up to 512
     tokens, 2 epochs, a checkpoint at each epoch; the epoch is chosen on the 600 development items
     by accuracy with the calculator, as EXP-0014 chose by tool-free accuracy.
  5. **Evaluation**, every arm with the calculator, as C in EXP-0016: terse prompt, greedy,
     thinking off, at most 160 generated tokens, then EXP-0007's forced answer if no box was
     written. Grading by `exp0010.grade`. An arm's score per item is the mean over its two seeds.
     Intervals: paired, bootstrap over companies, 10,000 resamples, seed 20261122.
- **Criteria** (new family HD1 to HD3; each at α = 0.0125, as EXP-0014 and EXP-0016):
  1. **HD1:** Δ = K1 − C on B2. Supported if Δ ≥ 3.0 points and the one-sided test of Δ > 0
     rejects. Refuted if the upper end of the 97.5% interval is below 3.0. Otherwise
     inconclusive.
  2. **HD2:** Δ = K2 − K1 on B2. Supported if Δ ≥ 3.0 points and the one-sided test of Δ > 0
     rejects. Refuted if the upper end of the 97.5% interval is below 3.0. Otherwise
     inconclusive.
  3. **HD3 (the owner's question):** Δ = K2 − 4C on all items. Non-inferior if the lower end of
     the one-sided 98.75% bound is above −3.0. Refuted if the upper end of the 97.5% interval is
     below −3.0. Otherwise inconclusive.
- **Also reported, descriptive:** every arm by section, metric, seen and unseen template; K1 −
  4C; K2 − K1 and K1 − C on B1 (the shift should not cost lookups); operating margin (trained)
  against gross and net margin (held out); EXP-0016's error categories for K1 and K2 against C,
  with the dropped sign of a loss counted separately; label yield per attempt and the share of
  labels with a call; training loss; forced and invalid rates; seed spread; section A for K1 and
  K2 against C. Claude reads K2's development errors; counts only on test.
- **Contamination label of the result:** clean. The teacher labels training items only (training
  companies, pre-cutoff); no model labels a test item. Test items are reused from EXP-0016, as
  stated above.
- **Not in scope:** more training items or a new data pull; logit distillation; training without
  the mask, or on all 3,457 usable items (each a possible follow-up); tools other than the
  calculator; changing the prompts; rerunning C, 4C, D3 or 4B.
- **Estimated compute:** labels about 1.5 hours (3,596 items at 1.4 seconds, from the smoke
  run); four training runs of about 5 hours each; development about 1 hour (8 checkpoints); test
  about 35 minutes a run, 2.3 hours; section A about 30 minutes. About 25 hours.

### VERDICT
- **Pre-registration commit:** `b9f97cd` (pushed before any model saw a test item). Run
  2026-11-22 12:51 to 2026-11-23 15:45 by `queue`, every step complete: labels 1.5 hours,
  training 5.4 to 5.6 hours a run (peak 8.1 GiB), development 14 minutes a run, test 34 minutes a
  run, section A 3 to 4 minutes a run. Output: `s1/exp0017/scores.json`.
- **Labels and sets.** 3,596 training items: correct on the first attempt 3,317, on a later one
  209, none 70; 33 dropped for passing 512 tokens and 16 for naming a later year; 3,477 kept. K1
  takes 1,847 of D3's 1,850 items (611 B2, 119 operating margins, 579 negative golds); K2 holds
  all 1,225 priority items (703 B2, 228 operating margins, 1,082 negative golds) and has 159
  revenue items against K1's 314. Epochs chosen on development: K1-s1 2, K1-s2 1, K2-s1 2,
  K2-s2 1 (development 87.7, 87.3, 89.3, 89.3; D3 with the calculator was not run on
  development).
- **Result** (EXP-0016's 3,000 test items, accuracy %, two-seed means; C, 4C and 4B are
  EXP-0016's responses; intervals 97.5%, company bootstrap, 10,000 resamples):

  | Arm | All | B1 (1,650) | B2 (1,350) | Seen | Unseen | Seeds (all) |
  |---|---|---|---|---|---|---|
  | C: D3 + calculator | 86.7 | 93.0 | 79.1 | 85.0 | 87.0 | 86.3 / 87.2 |
  | K1: calculator labels, masked | 86.8 | 91.9 | 80.4 | 83.0 | 87.3 | 87.6 / 85.9 |
  | K2: K1 + margins and losses | 87.4 | 91.7 | 82.2 | 83.4 | 88.0 | 88.2 / 86.6 |
  | 4C: 4B + calculator | 89.4 | 90.6 | 87.9 | 84.9 | 90.0 | |
  | 4B, no tool | 91.3 | 91.9 | 90.7 | 86.8 | 92.0 | |

  Forced answers at most 0.2%, invalid 0.0% for K1 and K2. B2 answers with a call 97 to 99%, as
  C.

  1. **HD1 inconclusive.** K1 − C on B2 = +1.4 [−0.7, +3.5], one-sided p = 0.076. Below the
     3-point bar, but the interval reaches past it, so not refuted.
  2. **HD2 inconclusive.** K2 − K1 on B2 = +1.7 [−0.4, +3.9], p = 0.034. Same reading.
  3. **HD3 inconclusive.** K2 − 4C on all items = −2.0 [−3.7, −0.2]. The lower bound is below
     −3.0, so non-inferiority is not shown; the upper bound is above −3.0, so it is not refuted.
     The difference is not zero. By section: B1 +1.1 [−0.8, +3.0], B2 −5.7 [−8.4, −3.0].
- **Also reported:**
  1. **The two steps together do help B2:** K2 − C on B2 = +3.1 [+0.9, +5.4], p = 0.0007; on
     all items +0.7 [−0.6, +2.0]. B1 drops slightly: K1 − C = −1.1 [−2.2, +0.1], K2 − K1 = −0.3
     [−1.6, +1.1]. K1 − 4C on all items = −2.6 [−4.3, −0.9], as C.
  2. **Against the tool-free 4B** (post hoc, same bootstrap; the comparison that does not depend
     on the calculator's bug, below): K2 − 4B = −3.9 [−5.6, −2.3] on all items, −0.2 [−2.0,
     +1.6] on B1, −8.5 [−11.0, −6.0] on B2. K1 − 4B: −4.6, +0.1, −10.2.
  3. **By B2 metric**, K2 against C (4C): operating margin, trained and up-weighted, 89.2 against
     71.1 (94.1); net margin, held out, 84.0 against 58.9 (92.9; 84 items); gross margin, held
     out, 74.4 against 77.7 (97.4); EPS change 78.4 against 77.6 (83.0); revenue growth 87.5
     against 88.5 (86.1). The gain is in the margins whose row is often a loss; gross margin,
     never negative, does not move.
  4. **The dropped sign of a loss is gone:** wrong B2 answers that give the gold's magnitude with
     the wrong sign, C 41 and 43, K1 3 and 2, K2 1 and 3.
  5. **Section A**, 100 items each, seeds 1 / 2: FinQA K1 25 / 21, K2 27 / 20 (C 28 / 27);
     CFA-Easy K1 37 / 12, K2 10 / 9 (C 20 / 13); FinanceIQ K1 23 / 14, K2 11 / 19 (C 28 / 23).
     Untrained 0.8B (EXP-0014's D0): 38, 36, 27. Distilling again costs more of the off-target
     exams, most for K2.
- **Error analysis** (registered categories, B2 test counts; development read by Claude):

  | Wrong B2 answers | C-s1 | C-s2 | K1-s1 | K1-s2 | K2-s1 | K2-s2 |
  |---|---|---|---|---|---|---|
  | total | 285 | 280 | 245 | 283 | 230 | 251 |
  | no call | 9 | 11 | 9 | 19 | 16 | 10 |
  | copying or rounding | 2 | 4 | 5 | 14 | 10 | 11 |
  | sign or unit of the box | 49 | 52 | 15 | 18 | 6 | 11 |
  | wrong setup: operand not in the excerpt | 0 | 1 | 1 | 0 | 0 | 1 |
  | wrong setup: excerpt operands, wrong formula | 225 | 212 | 215 | 232 | 198 | 218 |

  1. **What the new labels fixed is the sign; what is left is the reading.** Sign or unit
     errors fall from about 50 to 6 to 18; wrong setups from excerpt numbers stay at 198 to 232,
     about 85% of what is wrong. B1 lookups wrong without a call rise from 71 and 68 (C) to 80 to
     118.
  2. **On development** (K2-s1 epoch 2 and K2-s2 epoch 1, 64 wrong answers each, 36 and 46 of
     them B2), Claude read 12 wrong B2 answers of K2-s1 and four excerpts. The common failure is
     the column, not the row or the formula: in a table with five quarterly columns, or a quarter
     beside a sequential quarter and nine- or six-month columns, the model takes the sequential
     quarter (Q3 2026 against Q2 or Q1 2026) or the year-to-date columns instead of the same
     quarter a year earlier. Others: the three-month column for a fiscal-year question; two
     columns in different units (millions in one, thousands in the other). EPS change accounts
     for 20 and 23 of the 36 and 46 wrong B2 answers.
- **The comparator is handicapped.** After this run was set up, the owner asked why the
  calculator costs the 4B points; the analysis (EXP-0018's pre-registration) found that the
  chained rule hands the 4B a value already multiplied by 100 and the 4B multiplies again in
  about half of those calls, which neither 0.8B arm ever triggers. A rough count puts 4C about
  2 points too low on all items and 3 on B2. HD3 and K1 − 4C are therefore easier for the 0.8B than they look;
  the tool-free 4B, above, is the fairer reference until EXP-0018 has run.
- **Leakage sign-off:** the teacher labelled training items only (training companies,
  pre-cutoff); test items are EXP-0016's, reused as stated; scripts printed counts and rates
  only. Claude read development answers and training labels only. Clean.
- **Verdict:** HD1, HD2 and HD3 all inconclusive. Labels written with the calculator, values
  masked, and a set shifted towards margins and losses together raise the 0.8B's calculations by
  3.1 points (K2 − C), about the number of losses whose sign C dropped; neither step alone
  clears the 3-point bar. The distilled 0.8B with the calculator is 2.0 points behind the 4B
  with the calculator and 3.9 behind the tool-free 4B: level on lookups, 6 to 8 points behind on
  calculations. What is left is reading the right column of a wide table (the same quarter a year
  earlier, not the sequential quarter or the year to date), which no change of labels has
  touched, and the off-target exams fall further. Next steps go to the owner.

## S1-E012 (EXP-0016) — S1-c calculator: the distilled 0.8B and the 4B, both with a calculator (2026-11-21)

### PRE-REGISTRATION
- **Status:** draft, 2026-11-21, from the owner's decisions of 2026-11-20 and 2026-11-21: a
  calculator, reported apart from tool-free results; a fresh test draw; the calculator at decoding
  only, no retraining; the same calculator for the large and the small model, compared with both
  equipped ("工具要跟大模型和小模型同时都可以使用"), then the remaining errors analysed to choose
  the next step; the calculator recognises written arithmetic, plain or LaTeX, with no change to
  the prompts; small model D3 only; the tool-free 4B also run. Approved by the owner 2026-11-21
  ("批准，开始实现"). Before the commit: the script was written, the calculator checked on
  development items (step 3 below, with its result and the one rule it added) and the test draw
  made (step 2, with its counts and hash). Nothing is run on a test item before the commit is
  pushed. Committed and pushed as `e26d26f`; run 2026-11-21 to 22; verdict below.
- **Claim under test:** EXP-0014 found the distilled 0.8B (D3) matches the 4B on lookups (B1) but
  scores 48.1% on calculations (B2), below the untrained 0.8B: it sets up the right expression and
  gets the arithmetic wrong (EXP-0015). The owner's aim is not the tool itself but whether, with
  the same tools, the small model performs like the large one. HC1: the calculator raises D3's B2
  accuracy. HC2: with the calculator, D3 is non-inferior to the 4B with the calculator, within 3
  points. HC3: the calculator narrows the gap between them.
- **Why the answer is not obvious:** in EXP-0015, 392 of 696 (seed 1) and 402 of 613 (seed 2) of
  D3's wrong B2 answers wrote an expression that evaluates to the gold, which bounds its gain near
  31 points. But that count used a lenient after-the-fact parse; at decoding the expression must
  be caught as it is written, the inserted value (four decimals) is unlike anything D3 saw in
  training and may derail what follows, and the model must still round, sign and box it. The 4B
  already gets 92.5% of B2 right without a tool, so it has less to gain, but it may also lose
  where the calculator interrupts long LaTeX working. If D3's remaining errors are reading errors
  (wrong rows, periods or formulas), no calculator closes HC2.
- **Sample and scope, fixed here before looking:**
  1. **Models.** The two D3 checkpoints EXP-0014 chose on development (`s1/exp0014/dev/
     chosen.json`: D3-s1 and D3-s2, both epoch 2) and Qwen3.5-4B (`32f3e8e`). No training.
  2. **Test draw.** EarningsExam v0.2 test items (post-cutoff releases of test companies) from
     releases (accession numbers) none of whose items is in EXP-0014's draw, so no fact is asked
     twice across the two experiments. Because the calculator idea came from counts on EXP-0014's
     test items, those items are not reused. Target 1,500 B1 and 1,500 B2 items, at most 3 per
     company over the whole draw. Within a section, metrics are taken round robin, each metric's
     items in the order of SHA-256 of `"exp0016-test:" + id`; a metric that runs out passes its
     places to the others of its section, and a section that runs out passes its places to the
     other. If fewer than 3,000 items qualify, all that qualify are used and the count is
     reported. Counts before drafting (no item text): 5,937 items from 1,107 companies qualify,
     about 3,000 under the company cap, mostly second phrasings and held-out metrics, so the draw
     is weighted to unseen templates, unlike EXP-0014's. Every comparison below is within this
     draw. Made by script; items are never shown to Claude. **Made 2026-11-21:** 3,000 items
     (B1 1,650, B2 1,350: B2 ran out and passed 150 places to B1) from 1,101 companies and 1,310
     releases; 370 items on templates seen in EXP-0014's training, 2,630 unseen; no release in
     common with EXP-0014's draw. SHA-256 of the ids in draw order, one per line:
     `251720e6cb4727ed5f1bb37927b1312da5276aeb9bdcfbca16bc653937794460` (`s1/exp0016/
     test_draw.jsonl` on the data drive, ids only).
  3. **Development check**, before the test draw is opened: D3 (both seeds) and the 4B, each with
     the calculator, on the 600 EXP-0007 development items. Parser and insertion bugs may be fixed
     here, on development only; the code is then frozen and committed. Reported before the
     commit: the share of B2 answers with at least one call, for each model. If it is below 50%
     for either model after bug fixes, the owner decides before the commit. No choice is made
     from development accuracy. Claude may read these development answers. **Result,
     2026-11-21.** First run: B2 answers with a call, C 97.5% and 96.7% (seeds 1, 2), 4C 42.5%.
     Of the 138 4C B2 answers with no call, 114 put the arithmetic after the `=` on one line and
     the result on the next (`Label = <arithmetic>`, then `Label \approx`); most of the rest needed
     no arithmetic. That layout is a recognition gap, so the chained rule (method, step 2) was
     added, with 7 parser cases, and all three runs were redone (the first run is kept as
     `dev_v1/`). Second run, final code:

     | | B1 with a call | B2 with a call | calls per B2 answer | B1 acc. (tool-free) | B2 acc. (tool-free) | forced |
     |---|---|---|---|---|---|---|
     | C-s1 | 39.7% | 97.5% | 0.97 | 94.7 (94.4) | 76.7 (45.8) | 0 |
     | C-s2 | 41.4% | 96.7% | 0.97 | 93.9 (93.9) | 75.0 (50.8) | 0 |
     | 4C | 27.5% | 96.7% | 1.55 | 91.9 (93.1) | 87.1 (88.3) | 24 (12) |

     Both models are above 50%, so no owner decision is needed. Read, not acted on (they are
     how the models respond to a correct value, not parser bugs): the 4B often writes a wrong
     expression and the right result (e.g. dividing by 1,000 to turn dollars into millions) and,
     handed the true value of what it wrote, sometimes follows it; in 22 4C answers the chained
     value already includes `\times 100` and the 4B writes `\times 100` after it again. C's
     residual B2 errors are reading errors: a loss shown without its sign, the wrong row or
     column, or a rounded "% Change" copied instead of calculated.
- **Method and baseline:**
  1. Arms, all thinking off, greedy, then EXP-0007's forced answer if no box was written:
     **D3** (tool-free, terse prompt, at most 160 generated tokens, as EXP-0014); **C** (D3 with
     the calculator); **4B** (tool-free, EXP-0011's standard prompt, at most 512 generated tokens,
     as EXP-0014); **4C** (the 4B with the calculator). Prompts are unchanged; neither model is
     told about the calculator.
  2. **Calculator**, the same code for every arm. After each generated token, if the text ends in
     `=` or `\approx`, the stretch before it is taken back to the first character that is not
     part of written arithmetic: digits, `.` `,`, the operators `+ - * / × ÷`, brackets `( )` and
     braces `{ }`, spaces, `$` `%` `\%`, and the LaTeX commands `\frac` `\dfrac` `\times` `\cdot`
     `\div` `\left` `\right` `\,`. If it holds at least two numbers joined by an operator, decoding
     stops. The stretch is cleaned (thousands separators, `$` and `%` removed; `\frac{a}{b}` to
     `(a)/(b)`; `\times`, `\cdot`, `×` to `*`; `\div`, `÷` to `/`; `\left`, `\right` dropped) and
     evaluated by an arithmetic-only parser (no `eval`). On success, a space and the value rounded
     to four decimals, trailing zeros dropped, no separators, are appended and decoding resumes
     from the full text; on failure (no parse, division by zero) nothing is appended. At most 8
     calls per answer. Appended tokens do not count against the generation cap. **Chained rule,
     added on development (step 3):** the 4B writes `$$ \text{Growth} = \frac{a - b}{b} \times
     100 $$` and opens the next line with `$$ \text{Growth} \approx`, so nothing it writes
     before a trigger is arithmetic. When a trigger is the first on its line, follows at most 80
     characters of label, and the previous line ends in `=` or `\approx` followed by nothing but
     written arithmetic (trailing `\\`, `\]`, `\)`, `.` and spaces dropped) that evaluates, that
     value is appended. Each call records which rule fired.
  3. Grading by `exp0010.grade` on the model's own boxed answer. A D3 or C score per item is the
     mean over its two seeds. Intervals: paired, bootstrap over companies, 10,000 resamples, seed
     20261121.
- **Criteria** (new family HC1 to HC3; each reported at α = 0.0125, as EXP-0014):
  1. **HC1:** Δ = C − D3 on B2 items. Supported if Δ ≥ 5.0 points and the one-sided test of
     Δ > 0 rejects at α = 0.0125. Refuted if the upper end of the 97.5% interval is below 5.0.
     Otherwise inconclusive.
  2. **HC2 (the owner's question):** Δ = C − 4C on all items. Non-inferior if the lower end of
     the one-sided 98.75% bound is above −3.0. Refuted if the upper end of the 97.5% interval is
     below −3.0. Otherwise inconclusive.
  3. **HC3:** Δ = (4B − D3) − (4C − C), how much the calculator narrows the gap, on all items.
     Supported if Δ ≥ 3.0 points and the one-sided test of Δ > 0 rejects at α = 0.0125. Refuted
     if the upper end of the 97.5% interval is below 3.0.
- **Error analysis, to choose the next step** (descriptive): every wrong answer of C and 4C is
  sorted by script, in this order, into: no number; no calculator call on a B2 item; the boxed
  value differs from the last inserted value after rounding to the asked decimals (copying or
  rounding); the inserted value is right by magnitude but the sign or unit of the box is wrong;
  wrong setup (the evaluated expression is not the gold). Wrong setups are split further where
  the script can: an operand equal to no number in the excerpt, against operands from the
  excerpt combined in a wrong formula. Claude reads the residual development errors of C and 4C
  (not test) and names patterns the script cannot. Counts only on test.
- **Also reported, descriptive:** every arm by section, metric, seen and unseen template; C − D3
  and 4C − 4B on B1 (the calculator should not hurt lookups); C − 4B, the tool-free comparison of
  EXP-0014's H2; calls per answer and the share of answers with a call; forced and invalid rates;
  seed spread; section A (EXP-0014's 100 items each of FinQA, CFA-Easy and FinanceIQ) for C and
  4C, against D3 and the untrained 0.8B in EXP-0014.
- **Contamination label of the result:** clean. Test items come from releases accepted after
  2026-06-30, from releases EXP-0014 did not use. No model labels a test item; nothing is trained.
- **Not in scope:** retraining with calculator annotations; D1, D2 or the untrained 0.8B with the
  calculator; tools other than the calculator; rerunning EXP-0014's other arms on the new draw.
- **Estimated compute:** development check about 70 minutes (D3 two seeds, 4B); on the test draw,
  4B and 4C about 4 hours each, D3 and C about 1.2 hours each for two seeds; section A about 40
  minutes. About 12 hours.

### VERDICT
- **Pre-registration commit:** `e26d26f` (pushed before any model saw a test item). Run
  2026-11-21 20:15 to 2026-11-22 07:30 by `queue`, every step complete: D3 and C about 35
  minutes a seed, 4B 4.0 hours, 4C 4.2 hours, section A 0.75 hours. Output:
  `s1/exp0016/scores.json`.
- **Result** (3,000 test items of the fresh draw, accuracy %, D3 and C the mean of two seeds;
  intervals 97.5%, company bootstrap, 10,000 resamples):

  | Arm | All | B1 (1,650) | B2 (1,350) | Seen (370) | Unseen (2,630) | Seeds |
  |---|---|---|---|---|---|---|
  | D3 distilled 0.8B | 71.6 | 92.8 | 45.6 | 75.8 | 71.0 | 70.0 / 73.2 |
  | C D3 + calculator | 86.7 | 93.0 | 79.1 | 85.0 | 87.0 | 86.3 / 87.2 |
  | 4B | 91.3 | 91.9 | 90.7 | 86.8 | 92.0 | |
  | 4C 4B + calculator | 89.4 | 90.6 | 87.9 | 84.9 | 90.0 | |

  B2 answers with a call: C 98.7% and 98.3%, 4C 97.9% (1.5 calls each); B1, 37 to 38% and 28%.
  Forced answers: D3 and C at most 0.1%, 4B 2.3%, 4C 3.6%; invalid at most 0.1%.

  1. **HC1 supported.** C − D3 on B2 = +33.4 [30.8, 36.2], one-sided p < 0.0001. The bound of
     about 31 points from EXP-0015 is reached; the inserted values did not derail D3.
  2. **HC2 inconclusive.** C − 4C on all items = −2.6 [−4.4, −0.9]. The point estimate is inside
     the 3-point margin but the lower bound is not, so non-inferiority is not shown; nor is it
     refuted. The difference is not zero: with the same calculator, the small model is still
     behind. By section it is two different stories: on B1 C is ahead, +2.4 [0.5, 4.3]; on B2 it
     is behind, −8.8 [−11.5, −6.1].
  3. **HC3 supported.** (4B − D3) − (4C − C) = +17.1 [15.5, 18.7]: the calculator shrinks the
     gap from 19.7 points to 2.6, partly because it costs the 4B points (below).
- **Also reported:**
  1. **The calculator does not hurt lookups for D3** (C − D3 on B1 +0.2 [0.0, 0.4]) **but costs
     the 4B on both sections:** 4C − 4B = −1.3 [−2.4, −0.2] on B1 and −2.8 [−4.0, −1.7] on B2.
     Against the tool-free 4B (EXP-0014's H2 comparison), C − 4B = −4.6 [−6.3, −2.9].
  2. **By B2 metric**, C against 4C: EPS change 77.6 against 83.0, revenue growth 88.5 against
     86.1, gross margin 77.7 against 97.4, operating margin 71.1 against 94.1, net margin 58.9
     against 92.9 (84 items). C's gap is in the margins, where a row must be divided by revenue;
     on growth it matches the 4B. D3's B2 by metric: 69.5, 22.4, 25.1, 55.6, 46.4.
  3. **Seen and unseen templates:** C scores about the same on unseen (87.0) as on seen (85.0);
     the gain carries to second phrasings and held-out metrics.
  4. **Section A**, 100 items each, C seeds 1 / 2 against D3 in EXP-0014: FinQA 28 / 27 against
     10 / 11, CFA-Easy 20 / 13 against 20 / 13, FinanceIQ 28 / 23 against 28 / 23; 4C 65, 68, 49
     (no tool-free 4B run on section A). The calculator restores much of FinQA, which needs
     arithmetic, but C stays below the untrained 0.8B there (38).
- **Error analysis** (registered categories, test counts; development read by Claude):

  | Wrong answers | C-s1 B2 | C-s2 B2 | 4C B2 | C-s1 B1 | C-s2 B1 | 4C B1 |
  |---|---|---|---|---|---|---|
  | total | 285 | 280 | 164 | 127 | 104 | 155 |
  | no number | 0 | 0 | 2 | 0 | 0 | 2 |
  | no call (B2) / no call, lookup wrong (B1) | 9 | 11 | 21 | 71 | 68 | 64 |
  | copying or rounding | 2 | 4 | 32 | 0 | 0 | 16 |
  | sign or unit of the box | 49 | 52 | 24 | 3 | 1 | 55 |
  | wrong setup: operand not in the excerpt | 0 | 1 | 7 | 28 | 17 | 5 |
  | wrong setup: excerpt operands, wrong formula | 225 | 212 | 78 | 25 | 18 | 13 |

  1. **D3's arithmetic problem is solved; its reading problem is what is left.** About 77% of C's
     wrong B2 answers evaluate an expression built from numbers in the excerpt that is not the
     gold. On development these were the wrong row (gross profit for operating income), the
     wrong column ("$ Change" for the current period) or the wrong pair of periods, more often
     than a wrong formula; the script cannot tell them apart. Another 18% have the right
     magnitude and the wrong sign: the table shows "Loss from operations" as a positive number
     and the model keeps it positive.
  2. **The 4B's losses with the calculator are interaction errors.** Its 32 B2 and 16 B1
     "copying or rounding" errors and 55 B1 "sign or unit" errors are where it wrote an
     expression it would not have evaluated literally (on development, dividing by 1,000 to turn
     dollars into millions while stating the right millions) or wrote `\times 100` after a value
     that already included it, then followed the inserted value.
- **Leakage sign-off:** test items from releases accepted after 2026-06-30 and not used by
  EXP-0014; scripts printed counts and rates only. Claude read development answers only. No
  model labelled a test item; nothing was trained. Clean.
- **Verdict:** HC1 and HC3 supported, HC2 inconclusive. A calculator lifts the distilled 0.8B's
  calculations by 33 points and brings it within 2.6 points of the 4B with the same calculator
  (4.6 of the tool-free 4B): ahead on lookups, 8.8 points behind on calculations. What separates
  them now is reading the table for a calculation (the right row, column and periods, and the
  sign of a loss), not arithmetic. Bolted onto the 4B, the calculator costs it 1 to 3 points,
  because it evaluates what the 4B writes rather than what it means. Next steps go to the owner.

## S1-E010 (EXP-0014) — S1-c: distilling Qwen3.5-4B into Qwen3.5-0.8B on EarningsExam v0.2 (2026-11-18)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-11-18 ("批准并全部开跑"), with the amendment on training
  items below. Committed and pushed before any model saw a test item, with the test draw's hash.
  Before the commit, and with no model run: the training items were built (rule 1) and the test
  draw made (rule 5). The first draw, at most 2 items per company, gave only 2,740 items (counts
  seen, no item text); the cap was raised to 3, within the pool the owner sized the test set by,
  and the draw redone. The first draw is archived, unused.
- **Claim under test:** confirmatory H1 and H2 of the S1 plan (§4, S1-c), for the one pair the
  owner kept, 4B → 0.8B. H1: training the 0.8B on the 4B's worked answers beats training it on its
  own (the teacher adds something beyond fine-tuning on the task). H2: the best distilled 0.8B is
  non-inferior to the zero-shot 4B within 3 points. Secondary H3 (shorter answers at no loss);
  descriptive H4 (what is given up on section A).
- **Why the answer is not obvious:** in S1-b (EXP-0011) the 4B leads the 0.8B by about 34 points
  on both sections. Rejection-sampling fine-tuning on the student's own answers (D2) often closes
  much of such a gap on a narrow task, so the teacher's increment over D2 may be small. H2 asks a
  model five times smaller to close nearly all of it. Terse labels (EXP-0013) cost the 4B 4 points,
  and training excerpts are shorter than test excerpts (300 against 400 tokens).
- **Amendments to the frozen S1 plan, all by the owner on 2026-11-18** (changelog): one pair,
  4B → 0.8B (9B → 4B failed the gate; 9B → 0.8B passed but is not run); two seeds, not three; full
  fine-tuning; D4 last and exploratory; a 3,000-item test set; 300-token training excerpts with
  terse labels; trained arms tested with the terse prompt. **One amendment proposed here, for
  approval, approved by the owner 2026-11-18:** the plan says each arm trains on "the same items,
  same count". D2 and D3 keep only
  correct answers, and the items the 0.8B answers correctly are the easier ones, so a common item
  set would remove the items where a teacher can add most. Proposed: the same count N for every
  arm, each arm drawing its N from its own kept items.
- **Sample and scope, fixed here before looking:**
  1. **Training items.** EarningsExam v0.2 rules applied to the training side with a 300-token
     excerpt cap (EXP-0008's excerpt rule with `MAX_TOKENS = 300`, then EXP-0010's question
     sentence): pre-cutoff releases of training companies only. Items whose needed rows do not fit
     300 tokens are dropped and counted. Built before any label was generated: 3,596 items from
     842 companies (no column heading 445 dropped, over budget 544), excerpts median 282 tokens.
  2. **Labels**, thinking off, one user turn with the terse prompt of EXP-0013, at most 160
     generated tokens. Up to 4 attempts per item and model: the first greedy, then up to 3 sampled
     (temperature 0.7, top-p 0.95, seeds 1 to 3); the first attempt graded correct by
     `exp0010.grade` is kept. A label is also dropped if the training sequence (chat-templated
     prompt + answer + end token) exceeds 512 tokens, or if it names a year later than the item's
     period end. D3 labels from Qwen3.5-4B (`32f3e8e`); D2 labels from Qwen3.5-0.8B (`2fc0636`).
  3. **N** = the smaller of the D2 and D3 kept counts, rounded down to a multiple of 50. Each arm
     draws N items in the order of SHA-256 of `"exp0014:" + arm + ":" + id`.
  4. **Development set:** the 600 items of the EXP-0007 draw from v0.2 (as EXP-0011). Each trained
     run is evaluated on it at the end of epochs 1 and 2, and the better checkpoint is kept (two
     development evaluations per run, the same for every arm). Ties go to epoch 1.
  5. **Test set:** 3,000 v0.2 test items, all from post-cutoff releases of test companies, at most 3
     per company (see Status). Seen templates (first phrasing of the seven development templates): 2,400, of
     which B1 4 × 360 and B2 3 × 320. Unseen templates (second phrasing, or the held-out metrics
     gross profit, gross margin and net margin): 600, of which B1 300 and B2 300, round robin over
     the unseen templates of each section. Items are ordered by SHA-256 of `"exp0014-test:" + id`;
     a short template's quota goes to the others of its section and kind (seen or unseen), as in
     EXP-0007. The draw is made by script and its items are never shown to Claude. Made 2026-11-18:
     3,000 items, 1,360 companies, 2,400 seen (operating margin short at 275; eps change 343,
     revenue growth 342 after redistribution); SHA-256 of the ids in draw order
     `8e6adfc4b300bc553e942cf5c9758fd416cc68061bf4b2a58ef1829c070dddfe`.
- **Method and baseline:**
  1. Arms (0.8B student unless stated): **D0** zero-shot, standard prompt of EXP-0011, cap 512 —
     for the 0.8B and for the 4B (H2's comparator). **D1** gold only: target `\boxed{gold}`, gold
     written at the precision shown in the excerpt. **D2** self: the 0.8B's own kept terse answers.
     **D3** teacher: the 4B's kept terse answers. **D4** (exploratory, only if time allows before
     2026-12-15): D3's text with a top-20 logit-distillation loss from the 4B, mixed 50/50 with
     cross-entropy; its training loop is checked against a reference on 10 items before use.
  2. Training: full fine-tuning of Qwen3.5-0.8B (bf16), sequence 512, batch 1, gradient
     checkpointing, AdamW, learning rate 1e-5 with 50 warm-up steps and cosine decay, 2 epochs,
     loss on answer tokens only. Two seeds (1, 2) per trained arm. Within 12 GiB.
  3. Trained arms are tested with the terse prompt they were trained on, thinking off, at most 160
     generated tokens, then EXP-0007's forced answer. D0 as EXP-0011. Greedy decoding.
  4. Grading by `exp0010.grade`. A trained arm's score per item is the mean over its two seeds.
  5. Intervals: paired, bootstrap over companies, 10,000 resamples, seed 20261118.
  6. A speed check of 100 training steps precedes the runs. If one run would exceed 8 hours,
     epochs drop to 1 for every arm, decided before any development evaluation.
- **Criteria** (B test, all 3,000 items; family H1, H2, H5, H8 Holm-corrected at the end of S1;
  this verdict reports each at α = 0.0125, the strictest step):
  1. **H1:** Δ = D3 − D2. Supported if Δ ≥ 3.0 points and the one-sided test of Δ > 0 rejects at
     α = 0.0125. Refuted if the upper end of the 97.5% interval is below 3.0. Otherwise
     inconclusive.
  2. **H2:** Δ = best distilled 0.8B − D0 4B, where "best distilled" is D3, or D4 if it was run
     and scores higher on the development set. Non-inferior if the lower end of the one-sided
     98.75% bound is above −3.0. Refuted if the upper end of the 97.5% interval is below −3.0.
  3. **H3 (secondary):** D3's median generated tokens at most half of D0 0.8B's, with D3's accuracy
     no more than 2 points below D0 0.8B's.
  4. **H4 (descriptive):** accuracy change against D0 on section A: 100 items each of FinQA,
     CFA-Easy and FinanceIQ (`learnai.finbench.load_problems(100, seed=20261118)`), thinking off,
     cap 512, for D0, D2 and D3.
  5. **Also reported:** every arm by section, seen and unseen templates, filer size and template;
     forced and invalid rates; seed spread; training loss curves; label yields per model and
     attempt.
- **Contamination label of the result:** clean. Test items come from releases accepted after
  2026-06-30, after both models' release. The teacher sees only pre-cutoff training excerpts. No
  model labels a test item.
- **Not in scope:** 9B as a teacher; LoRA; thinking on; S1-d and S1-e; any change to the exam.
- **Estimated compute:** training 6 runs of about 4 to 6 hours; labels about 3 hours; test and
  development evaluation about 12 hours; section A about 3 hours. About 45 to 55 hours, plus about
  15 for D4.

### VERDICT
- **Pre-registration commit:** `13adbd2` (pushed before any label was generated). Run 2026-11-18
  22:07 to 2026-11-20 19:12 by `queue`, every step complete: labels 4 hours, six training runs of
  4.6 to 5.4 hours (peak 7.4 to 8.1 GiB), test 8.4 hours, section A 0.6 hours. The speed check
  (5.54 s a step, 5.7 hours for two epochs) kept 2 epochs. Outputs: `s1/exp0014/scores.json`;
  template, filer size, loss curves, label yields and error slices in `s1/exp0014/slices.json`
  (EXP-0015).
- **Labels and sets.** The 4B answered 3,270 of 3,596 training items correctly on its first
  (greedy) attempt and 92 on none; the 0.8B 1,308 first, 1,286 on none. Kept after the 512-token
  and later-year checks: D3 3,457, D2 1,875, D1 3,596, so N = 1,850. Median answer tokens: D3 50,
  D2 51, D1 9. Development chose epoch 2 for every run except D2 seed 2 (epoch 1).
- **Result** (3,000 test items, accuracy %, trained arms the mean of two seeds; intervals 97.5%,
  company bootstrap, 10,000 resamples):

  | Arm | All | B1 (1,740) | B2 (1,260) | Seen (2,400) | Unseen (600) | Median tokens | Seeds |
  |---|---|---|---|---|---|---|---|
  | D0 0.8B zero-shot | 60.3 | 59.5 | 61.5 | 60.4 | 60.2 | 239 | |
  | D0 4B zero-shot | 92.7 | 92.9 | 92.5 | 91.8 | 96.3 | | |
  | D1 gold only | 58.9 | 87.5 | 19.4 | 61.1 | 49.9 | | 52.8 / 65.0 |
  | D2 self | 68.1 | 86.4 | 42.7 | 69.4 | 62.7 | | 72.3 / 63.9 |
  | D3 teacher | 74.6 | 93.8 | 48.1 | 76.3 | 67.7 | 53 | 72.9 / 76.3 |

  Forced answers 0 to 0.1% for trained arms (3.6% and 1.7% for D0); invalid at most 0.5%.

  1. **H1 supported.** D3 − D2 = +6.5 [5.0, 8.0], one-sided p < 0.0001: B1 +7.4 [5.8, 8.9], B2
     +5.4 [2.6, 8.2]. The interval resamples companies, not seeds; with two seeds, D3's worse seed
     (72.9) is 0.6 points above D2's better one (72.3), and D2's seeds differ by 8.4 points.
  2. **H2 refuted.** D3 − D0 4B = −18.2 [−20.0, −16.3]. On B1 the distilled 0.8B matches the 4B,
     +0.9 [−0.8, 2.7]; on B2 it is 44.5 points below [−47.6, −41.4].
  3. **H3 supported as registered**: D3's median 53 generated tokens against 239 for D0 0.8B, and
     14.3 points more accurate overall. But on B2 D3 is 13.4 points *below* the untrained 0.8B.
  4. **H4.** Section A, 100 items each, accuracy %: 

     | | FinQA | CFA-Easy | FinanceIQ |
     |---|---|---|---|
     | D0 0.8B | 38 | 36 | 27 |
     | D2 seeds 1 / 2 | 6 / 25 | 32 / 22 | 28 / 29 |
     | D3 seeds 1 / 2 | 10 / 11 | 20 / 13 | 28 / 23 |

     The trained models answer everything in the terse style (median 27 to 87 generated tokens
     against 371 to 474 for D0); FinQA, which needs arithmetic, falls most.
- **Failure analysis / slices** (EXP-0015; template and filer size pre-registered, the rest
  exploratory):
  1. **B2 fails in the arithmetic, not the reading.** Of D3's wrong B2 answers, 392 of 696 (seed
     1) and 402 of 613 (seed 2) write a one-line expression that, evaluated, gives the gold: the
     right rows, columns and formula, then a wrong quotient. Claude read D3's development answers
     and saw the same: correct operands, a division done in one step and off by one to several
     points. D2's answers rarely write an evaluable expression (13 and 19 of this kind). The terse
     format gives the 4B room to divide in one line; the 0.8B cannot.
  2. **By B2 metric**, D0 0.8B against D3 (seeds 1 / 2): EPS change 36.5 against 72.5 / 75.1 (a
     subtraction, which training improves); revenue growth 70.8 against 26.6 / 21.4; operating
     margin 76.7 against 43.7 / 60.7; gross margin 64.0 against 20.9 / 38.4; net margin 73.3
     against 29.1 / 57.0 (divisions, which it worsens).
  3. **Unit and sign errors** nearly vanish after training (D3: 11 and 10 unit errors, 4 and 1
     dropped signs, against 80 and 33 for D0 0.8B). D2 seed 2 keeps 146 unit errors.
  4. **Filer size:** no consistent pattern in any trained arm (D3 71.5 to 78.0 across bands).
  5. **Seeds.** Spread is large for D1 (12.2 points) and D2 (8.4) and smaller for D3 (3.4).
     Final training loss: D3 0.09 and 0.19, D2 0.28 and 0.25, D1 0.21 and 0.12.
- **Leakage sign-off:** test items from releases accepted after 2026-06-30, never shown to Claude:
  scripts printed counts and rates only. The teacher labelled pre-cutoff training items only; no
  model labelled a test item. Claude read development answers and four section A answers (public
  benchmark). No roster model labelled gold. Clean.
- **Verdict:** H1 supported: the 4B's worked answers teach the 0.8B 6.5 points more than its own
  do, on both sections. H2 refuted: the distilled 0.8B matches the 4B on lookups (B1) but not on
  calculations (B2), where it falls below the untrained 0.8B. Terse labels move the reading of the
  table and the format to the student but compress away the arithmetic it needs. H3 holds as
  registered; H4 shows general finance ability lost. D4 (logit distillation of the same terse
  text) would not address the arithmetic. What to try for B2 goes to the owner.

## S1-E007 (EXP-0011) — S1-b rerun: the S1 ladder thinking off on EarningsExam v0.2, 512-token cap (2026-11-18)

### PRE-REGISTRATION
- **Status:** drafted 2026-11-18 from the owner's decisions of that day (sign instruction on every
  template, parentheses read as negative, rerun thinking off only, cap 512). Approved by the owner
  2026-11-18 ("Approve, commit, push, run"). Committed and pushed before any model saw a drawn
  v0.2 item. Run 2026-11-18; verdict below.
- **Claim under test:** descriptive, as EXP-0007. The S1 ladder's zero-shot scores, gates, test-set
  size and answer lengths when the sign is asked for, accounting negatives are read, and answers
  have room to finish. Its outcomes replace EXP-0007's for S1-c.
- **Why the answer is not obvious:** EXP-0009 bounds the sign effect but cannot say what a model
  does when asked: the 9B → 4B gate passed with parentheses read as negative and failed with signs
  ignored. A longer cap may raise every rung, or mostly the 9B, whose forced answers scored 60%
  against 95% for finished ones.
- **Sample and scope, fixed here before looking:** the 600 items of the EXP-0007 draw, same ids and
  order (SHA-256 `0ee6dbfd…a6c570`), taken from EarningsExam v0.2 (EXP-0010). Only the question
  sentence differs from EXP-0007; `prepare` checks the ids, gold and excerpts are equal. The
  models have seen these items once, in EXP-0007; nothing was trained between the runs.
- **Method and baseline:** EXP-0007's method, run by its code (`exp0011_s1b_headroom_v0_2.py`
  imports it), with three changes: items from v0.2; grading by `exp0010.grade`; thinking off only,
  at most 512 generated tokens, then the forced answer of at most 48 tokens as before. Models and
  revisions, prompt, greedy decoding, intervals (company bootstrap, 2,000 resamples, seed
  20261117) and run order (0.8B, 2B, 4B, 9B, OLMoE) as EXP-0007. Estimated 4 to 6 hours.
  Baseline: EXP-0007 thinking off, regraded with the old grader for the comparison.
- **Criteria** (thinking off):
  1. **Distillation gate:** as EXP-0007 criterion 1, for 9B → 4B, 9B → 0.8B and 4B → 0.8B.
  2. **Ceiling and floor:** as EXP-0007 criterion 2.
  3. **Test-set size:** as EXP-0007 criterion 3, same formula and stand-ins. A stand-in whose
     model is at the floor on both sections is reported but not used for the size. If the size is
     above 3,000 or above the test pool at 3 items per company (5,451), the owner decides.
  4. **Answer length:** for the 9B and 4B, median and 90th percentile of generated tokens, and the
     share of correct answers finishing within 64, 128 and 256 tokens.
  5. Also reported, descriptive: per model and section, the change from EXP-0007; accuracy on
     negative-gold items; forced and invalid rates; accuracy by template and filer size.
- **Contamination label of the result:** clean, as EXP-0007.
- **Not in scope:** thinking on; test items; training; any further change to the exam.

### VERDICT
- **Pre-registration commit:** `10dcbd9` (pushed before the run). Run 2026-11-18 14:50 to 18:10,
  all five runs complete (600 items each): 28, 22, 47, 84 and 19 minutes. `prepare` confirmed the
  ids, gold and excerpts equal EXP-0007's. Outputs: `s1/exp0011/scores.json`; filer size and error
  kinds in `s1/exp0011/slices.json` (EXP-0012).
- **Result** (thinking off, 512-token cap, accuracy % with 95% company-bootstrap interval; change
  from EXP-0007 in brackets after it):

  | Model | B1 (n 360) | B2 (n 240) | Negative gold (n 178) | B1 scale conversion | Forced |
  |---|---|---|---|---|---|
  | Qwen3.5-0.8B | 59.4 [54.1, 64.8] (+9.2) | 53.8 [47.6, 60.5] (+16.7) | 41.6 | 34.0 | 3.5% |
  | Qwen3.5-2B | 79.2 [75.1, 83.4] (+16.9) | 57.5 [51.4, 63.8] (+15.0) | 62.9 | 67.9 | 4.2% |
  | Qwen3.5-4B | 93.1 [90.5, 95.6] (+8.6) | 88.3 [84.2, 92.1] (+16.7) | 87.1 | 82.1 | 2.0% |
  | Qwen3.5-9B | 95.6 [93.6, 97.5] (+5.8) | 86.7 [82.3, 90.8] (+18.3) | 87.6 | 94.3 | 2.7% |
  | OLMoE-1B-7B | 13.6 [10.0, 17.1] (−1.1) | 7.9 [4.6, 11.6] (−2.1) | 5.1 | 2.8 | 8.2% |

  Invalid (no number) at most 0.5%. Peak memory 1.9 to 5.7 GiB.

  1. **Distillation gate: 9B → 4B fails; the two pairs into the 0.8B pass.** 9B → 4B: +2.5
     [−0.5, 5.5] on B1 and −1.7 [−6.5, 3.5] on B2. 9B → 0.8B: +36.1 [30.4, 41.6] and +32.9
     [25.7, 39.6]. 4B → 0.8B: +33.6 [28.2, 39.3] and +34.6 [28.0, 41.2]. By the rule of EXP-0007
     criterion 1, 9B → 4B is dropped from S1-c.
  2. **Ceiling and floor.** The 9B is above 95% on B1 (95.6), so B1 is dropped from the 9B's S1
     tests. OLMoE is below 20% on both sections, as before. No other rung is at either bound.
  3. **Test-set size: the owner decides.** H1/H2 (4B against 0.8B): d = 0.383, DE = 1.01,
     n = 4,794. H5 (4B against 2B): d = 0.267, DE = 0.97, n = 3,193. H8 (OLMoE against the 4B)
     n = 9,890, reported but not used: OLMoE is at the floor on both sections. The size is 4,794:
     above 3,000, within the test pool at 3 items per company (5,451).
  4. **Answer length.** The 9B writes a median 242 generated tokens (90th percentile 381) and the
     4B 242 (384). Of their correct answers, none finishes within 64 tokens, 7.1% (9B) and 12.4%
     (4B) within 128, and 57.8% and 62.3% within 256.
- **Failure analysis / slices** (EXP-0012; filer size pre-registered, the rest exploratory):
  1. **The sign fix worked.** Dropped minus signs fell from 49 to 2 errors for the 4B and from 52
     to 2 for the 9B; negative-gold accuracy rose from 52 to 87% for both. Together with the
     longer cap, every Qwen3.5 rung gained 6 to 18 points. EXP-0007's 9B → 4B pass was an
     artefact of signs and the cap.
  2. **The cap.** Forced answers fell from 35 to 40% of items to 2 to 4%. Most correct answers
     need more than 128 tokens with thinking off.
  3. **Filer size**, large accelerated / accelerated / non-accelerated or smaller: 0.8B 61 / 53 /
     53, 2B 72 / 76 / 68, 4B 94 / 86 / 89, 9B 92 / 92 / 93. The small-filer gap of EXP-0007
     closed for the 4B and the 9B, which suggests it came mostly from losses.
  4. **What the 9B still gets wrong** (48 items, read by Claude against the 4B's answers): about 9
     are rounding (a whole-number percentage where one decimal place was asked, or a figure
     converted to millions and rounded); the rest are wrong rows, periods or arithmetic. The 4B
     gets 32 of the 48 right. EPS change is the weakest template for every rung (0.8B 26%,
     4B 79%, 9B 86%). A few B2 golds are extreme (operating margins in the thousands of percent, revenue
     growth below −100%), from companies with almost no revenue; they are correct but odd.
  5. **OLMoE** did not gain: it is at the floor through reasoning, not format.
- **Leakage sign-off:** development items from releases accepted after 2026-06-30 only; no test
  item opened. Claude read development answers to classify errors. No roster model labelled gold.
- **Verdict:** descriptive. With the sign asked and room to answer, the 4B matches the 9B on this
  exam: 9B → 4B fails the gate and is dropped from S1-c; 9B → 0.8B and 4B → 0.8B pass by more than
  30 points. The 9B is at the ceiling on B1 and OLMoE at the floor on both sections. The S1 test
  size of 4,794, and the training excerpt cap given answers of about 250 tokens, go to the owner.

## S1-E003 (EXP-0007) — S1-b headroom: the S1 ladder zero-shot on EarningsExam v0 development items (2026-11-17)

### PRE-REGISTRATION
- **Status:** approved by the owner 2026-11-17 ("Approve, commit, run"). Committed and pushed
  before any model saw a sampled item. **Amended 2026-11-17, before the run** (owner: "Fix first,
  then run"): items come from EarningsExam v0.1 (EXP-0008) instead of v0, because v0 excerpts
  could lose the line naming each column's period. Only the item source, the pool and the draw
  change; every other rule stands. The v0 draw is archived on the drive, unused. Run
  2026-11-17/18; verdict below.
- **Claim under test:** descriptive, not a hypothesis (plan §4, S1-b). How each rung of the S1
  ladder scores zero-shot on B1 lookup and B2 computation; whether the gaps between rungs leave
  anything to distil; and the disagreement rates that size the S1 test set.
- **Why the answer is not obvious:** B1 is reading one row of a table, so the 9B and 4B may sit
  at the ceiling and leave no gap to distil. The 0.8B may sit at the floor on B2. Scale
  conversion (a table in thousands, an answer in millions) affects about a quarter of B1 items
  and may separate the rungs more than the arithmetic does. Thinking may help the small rungs
  more than the large ones, or not at all on items this short.
- **Sample and scope, fixed here before looking:**
  1. Development items of EarningsExam v0.1 (EXP-0008, `exam_v0_1/items_dev.jsonl`) from
     releases accepted after 2026-06-30: 2,496 items from 324 companies and 553 releases. All
     seen templates, first phrasing (held-out templates exist only on the test side). (Before the
     amendment: EXP-0005, 2,814 items from 350 companies.)
  2. Draw of 600 items. B1: 90 each of revenue, operating income, net income and diluted EPS.
     B2: 80 each of revenue growth, operating margin and EPS change. Items are ordered by
     SHA-256 of `"exp0007:" + id` and taken in that order, template by template in round
     robin. An item is skipped if its company already has 2 items in the draw, or its release
     already has an item of the same section. If a template runs out, the rest of its quota goes
     to the other templates of its section in the same order. The amended draw (2026-11-17, no
     model run): B1 revenue 89, operating income 88, net income 92, diluted EPS 91; B2 revenue
     growth 87, operating margin 66, EPS change 87; 318 companies; SHA-256 of the ids in draw
     order `0ee6dbfd29a3f6a10bcb459a2ea20389830ddc76b22a6e0e30b5749d77a6c570`. The draw is
     written to the drive,
     with its item ids hashed into the registry entry's verdict.
  3. The first 300 items of the draw, in draw order, form the thinking subset.
- **Method and baseline:**
  1. Models, each pinned to its snapshot on the external drive: Qwen3.5-0.8B (bf16,
     `2fc0636`), Qwen3.5-2B (4-bit, `93760be`), Qwen3.5-4B (4-bit, `32f3e8e`), Qwen3.5-9B
     (4-bit, `938d891`), OLMoE-1B-7B-0125-Instruct (4-bit, `e238441`). gpt-oss-20b is not run;
     plan §2 keeps it for after S1-e.
  2. Prompt, one user turn: the excerpt, a blank line, the question, then
     `Reason briefly, then give the final number in \boxed{}.` No system prompt, no examples.
  3. Thinking off: every model. Qwen3.5 with `enable_thinking=false`. OLMoE has no thinking
     mode and runs this condition only. At most 256 generated tokens.
  4. Thinking on: the four Qwen3.5 models, on the 300-item thinking subset, with
     `enable_thinking=true`. At most 2,048 generated tokens.
  5. Forced answer (learning_ai `FINANCE_MODEL_SELECTION.md` §8.1). If the cap is reached with no
     box after the reasoning, append `\n\n**Final answer:** \boxed{`, preceded by `\n</think>`
     when still thinking, and let the model write at most 48 more tokens. Forced answers are
     scored like the others, and their rate is reported.
  6. Greedy decoding, one sequence at a time, mlx 0.32.4 and mlx_lm 0.32.2. One MLX job at a
     time, within 12 GiB.
  7. Scoring. Take the last `\boxed{}` after the reasoning, or in the forced continuation, and
     read its number with `learnai.finbench.parse_number`. Correct when the number is within
     the item's `tolerance.abs` of gold. A percent sign is ignored, since gold for percentages
     is in percent units. Words of scale are ignored, so an answer in the wrong unit is wrong;
     the unit is part of the task. No box, or no number in it, is wrong. That rate is reported
     per model and mode.
  8. Intervals: bootstrap over companies, 2,000 resamples, seed 20261117. For gaps, both models
     are resampled together.
  9. Run order: thinking off for all five models (0.8B, 2B, 4B, 9B, OLMoE), then thinking on
     (0.8B, 2B, 4B, 9B). Estimated 6 to 12 hours.
- **Criteria** (all on thinking off, the mode S1-c trains in; thinking on is reported beside them):
  1. **Distillation gate (plan §4).** An S1-c pair goes ahead if the teacher leads the student
     by at least 5.0 points on B1 or on B2, and the 95% interval of the gap lies above 0. The
     pairs are 9B → 4B, 9B → 0.8B and 4B → 0.8B. Pairs that fail are dropped from S1-c; if all
     three fail, S1-c does not run as planned and the plan is revisited.
  2. **Ceiling and floor (plan §3, rule 7).** A section is dropped from a model's S1 tests if
     that model scores above 95% (ceiling) or below 20% (floor) on it.
  3. **Test-set size.** For each pair behind a confirmatory contrast (H1, H2, H5, H8) that
     S1-b can stand in for, d is the share of items on which the two models disagree on
     correctness. The stand-ins: 4B against 0.8B for H1 and H2; 4B against 2B for H5; OLMoE
     against the dense rung nearest its resident memory for H8. Test size is
     n = DE × (z(1 − 0.0125/2) + z(0.80))² × d / 0.03², with α = 0.05/4 for Holm at its
     strictest. DE is the clustering design effect, measured on the draw as the ratio of the
     company-bootstrap to the independent variance of the paired difference. The largest n over
     the pairs is the S1 test size. If it is above 3,000, or above what the test pool allows at
     3 items per company, the owner decides before S1-c is pre-registered.
  4. **Answer length, for the open S1-c choice** (feasibility §6). For the 9B and the 4B with
     thinking off: the median and 90th percentile of generated tokens, and the share of their
     correct answers that finish within 64 and within 128 tokens. Descriptive.
  5. Also reported, descriptive: accuracy per model, mode, section and template, with
     intervals; accuracy by filer size and on scale-conversion items; tokens per answer;
     forced-answer and invalid rates; wall time per item.
- **Contamination label of the result:** clean. Every item comes from a release accepted after
  2026-06-30. The Qwen3.5 checkpoints and OLMoE-0125 were released before that date, and for
  open weights the release date bounds the training cutoff.
- **Not in scope:** test items (not read, not drawn here; the S1 test draw belongs to S1-c's
  pre-registration); section A off-target exams (their baselines are D0 in S1-c); gpt-oss-20b;
  any training or pruning; held-out templates. The S1 excerpt-cap choice for training items is
  informed by criterion 4 but not made here.

### VERDICT
- **Pre-registration commit:** `8e2db31` (pushed before the run), amended in `0943e3a` (pushed
  before the run). Run 2026-11-17 20:58 to 2026-11-18 12:16, all nine runs in the registered
  order, complete (600 items thinking off, 300 thinking on). Draw SHA-256 as registered. Outputs:
  `s1/exp0007/scores.json`; slices from the same raw responses in `s1/exp0007/slices.json`
  (EXP-0009).
- **Result** (thinking off, accuracy % with 95% company-bootstrap interval):

  | Model | B1 (n 360) | B2 (n 240) | B1 scale conversion (n 106) | Forced | Peak GiB | s / item |
  |---|---|---|---|---|---|---|
  | Qwen3.5-0.8B | 50.3 [45.0, 55.6] | 37.1 [30.8, 43.5] | 19.8 | 36% | 2.1 | 2.6 |
  | Qwen3.5-2B | 62.2 [57.2, 67.6] | 42.5 [35.9, 48.4] | 31.1 | 39% | 1.9 | 1.9 |
  | Qwen3.5-4B | 84.4 [80.8, 88.0] | 71.7 [65.6, 77.3] | 65.1 | 35% | 3.2 | 4.5 |
  | Qwen3.5-9B | 89.7 [86.7, 92.7] | 68.3 [62.3, 74.0] | 81.1 | 40% | 5.6 | 7.3 |
  | OLMoE-1B-7B | 14.7 [11.1, 18.6] | 10.0 [6.4, 13.8] | 0.0 | 55% | 4.2 | 1.6 |

  Thinking on (300-item subset; B1 n 172, B2 n 128): 0.8B 58.1 / 44.5, 2B 61.6 / 46.1, 4B
  78.5 / 68.0, 9B 89.0 / 84.4. Invalid (no number) at most 0.7% in any run.

  1. **Distillation gate: all three pairs pass.** 9B → 4B passes on B1 only, at the margin:
     +5.3 [1.7, 9.0]; on B2 the 4B leads, −3.3 [−9.2, 2.3]. 9B → 0.8B: +39.4 [34.0, 44.7] on
     B1, +31.2 [24.5, 37.9] on B2. 4B → 0.8B: +34.2 [28.7, 39.7] and +34.6 [27.6, 41.6].
  2. **Ceiling and floor.** No Qwen3.5 rung is at the ceiling or the floor on either section.
     OLMoE is below 20% on both, so both sections are dropped from its S1 tests.
  3. **Test-set size: above both limits; the owner decides before S1-c.** H1/H2 (4B against
     0.8B): d = 0.393, DE = 1.12, n = 5,462. H5 (4B against 2B): d = 0.317, DE = 1.09,
     n = 4,270. H8 (OLMoE against the 4B, the dense rung nearest its 4.2 GiB): d = 0.678,
     n = 8,893. The largest is 8,893, but OLMoE is at the floor on both sections (criterion 2),
     so its stand-in measures nothing; without it the largest is 5,462. Both are above 3,000 and
     above the test pool at 3 items per company (1,817 × 3 = 5,451).
  4. **Answer length.** Thinking off, the 9B writes a median 216 tokens (90th percentile 256, the
     cap) and the 4B 234 (256). Of their correct answers, none finishes within 64 tokens; 11.3%
     (9B) and 13.4% (4B) finish within 128. The prompt asks for brief reasoning; the models do
     not keep to it.
  5. Thinking on, every run hits the 2,048 cap: thinking never closed in 100% of 0.8B and 2B
     items, 96% of 4B and 95% of 9B items, so thinking-on scores are answers forced after 2,048
     tokens of thought. Run times: 23, 18, 42, 73 and 16 minutes thinking off; 117, 88, 195 and
     346 minutes thinking on.
- **Failure analysis / slices** (EXP-0009; the filer-size slice is the pre-registered one and was
  left out of the score step, the rest are exploratory):
  1. **Filer size**, thinking off, large accelerated (325 items) / accelerated (66) /
     non-accelerated or smaller (176): 0.8B 51 / 44 / 38, 2B 61 / 62 / 45, 4B 86 / 76 / 71,
     9B 86 / 83 / 74, OLMoE 17 / 14 / 7. Smaller filers are harder for every rung.
  2. **Signs.** Gold is negative in 178 of the 600 items (losses, declines, negative margins).
     Only the EPS-change template tells the model to use a minus sign; the loss and growth
     questions do not. A dropped minus sign is the largest single error for the 4B and the 9B:
     49 of the 4B's 124 wrong answers and 52 of the 9B's 113. On negative-gold items they score
     52%. Thinking on, the 4B drops the sign on 79% of negative items, often after debating the
     sign convention in its reasoning. Some answers are written in accounting form,
     `(1,234)` or `-(5.6)`, which `parse_number` reads as positive: 3 to 15 boxed answers per
     Qwen3.5 rung (25 for OLMoE) open with a parenthesis.
  3. **Sign rule sensitivity of the gate.** Reading accounting parentheses as negative: 9B → 4B
     +5.6 [1.7, 9.4] on B1, still passing. Counting |answer| = |gold| as right (an upper bound on
     what a sign instruction could recover): 9B → 4B +4.7 [1.4, 8.1] on B1 and −1.2 on B2,
     failing, and the 9B reaches 95.3% on B1, over the ceiling. The two pairs into the 0.8B pass
     under every rule by 30 points or more. The 9B → 4B pass is therefore fragile: it turns on
     how signs are asked and read.
  4. **The 256-token cap.** A third of thinking-off answers are forced. Forced answers score far
     below finished ones (9B 60% against 95%; 4B 59% against 91%), so the cap lowers every
     rung's score and may compress the 9B → 4B gap.
  5. **Units.** On B1 items that need a scale conversion the rungs spread widely (0.8B 20%,
     4B 65%, 9B 81%); a wrong unit by a factor of 1,000 is 2 to 26 errors per model.
  6. **Thinking on against off, same 300 items:** 0.8B +12.8 points on B1 and +0.7 on B2; 2B
     +1.1 / −0.8; 4B −4.6 / −3.9; 9B +0.6 / +11.7. Thinking helps the 9B on computation and the
     0.8B on lookup, and hurts the 4B, mostly through signs.
  7. **OLMoE** is at the floor through poor reasoning rather than format: it boxes a number in
     99% of items, and none of its 106 scale-conversion answers is right. In the responses read it
     adds up rows that were not asked for and mixes units.
- **Leakage sign-off:** every drawn item is a development item from a release accepted after
  2026-06-30; no test item was opened. Claude read development responses and questions to check
  the grader and classify errors, which the protocol allows. No roster model labelled any gold.
  The run used the pinned snapshots and nothing left the machine.
- **Verdict:** descriptive. Gates as pre-registered: all three S1-c pairs pass (9B → 4B at the
  margin and fragile to the sign rule); OLMoE's sections are dropped at the floor; the test-set
  size goes to the owner. Before S1-c the exam needs a decision on signs (a minus-sign instruction
  in every template whose gold can be negative, and accounting parentheses read as negative) and
  on the thinking-off cap.
