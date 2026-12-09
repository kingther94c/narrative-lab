# Sub-study S2: blinding, wave 3 — design for the owner

Status: DRAFT for the owner, 2026-12-01. Nothing here is pre-registered; each experiment below is
pre-registered separately before it runs. Claim types follow AGENTS.md rule 10: **[finding]**,
**[fact]**, **[judgement]**, **[hypothesis]**, **[open]**.

## 0. Why this document

After EXP-0047 the review draft (`s2_review_2026-12.md`) proposed closing blinding. The owner kept
it open and asked for new ways to blind (2026-12-01): "我不想关闭盲画路线，我们再想一想还有没有其他
方法可以……使用盲画。我们重新设计一下". In the same conversation he added four designs of his own:

1. A small numeric noise everywhere, by default, of a few basis points, with numbers whose
   smallest changes matter treated apart ("无论如何……都要把那个数字稍微加一点噪声。这个噪声可能可以
   很小，就比如说几个 basis point……有的数据可能……非常细小的变化也很重要，那样我们就再单独考虑").
2. A scenario line-up: the true quarter's numbers hidden among perturbed versions of the same
   company, a forecast and a reason for each, and a check that the calls get better the closer a
   scenario is to the truth ("其中有一组数是真的，然后其他的是加了 noise……要看它的最后这个判断是不是
   在越接近那个真实情况下，它越越对"). Two versions (text and numbers per scenario; one shared text
   and numbers per scenario), each tested with the scenarios in one prompt and one per call; the
   full release; names given first for diagnosis, then withheld.
3. De-styling: rewrite the release so the company's own way of speaking is gone.
4. Round-trip translation: into a second language, then a third, then back, which strips style
   ("翻译成另一种语言，然后再把它……翻译成第三种语言，然后再翻译回来。在翻译的过程中，我们可能也会去
   掉很多风格").

He asked that the earlier proposals be tested as well ("也包含你之前的那个方案。我们现在尽量多的去测
试不同的方案"). This document lists all of them, the measures they share and an order.

## 1. What blinding has to beat

- **Recognition is near total on raw and code-blinded text.** Code blinding (names, dates,
  scaling, ±2% noise), then three rounds of removing the words an attacker cites, left 90 of 90
  episodes named, with the exact quarter for every old one (EXP-0028, 0030). **[finding]**
- **What identifies a company is mostly not what the forecast needs.** In EXP-0030's third round
  (Accenture, fourth quarter of fiscal 2024; read 2026-12-01) the clues were the company's own
  slogans ("lead reinvention for clients", "talent- and innovation-led"), its reporting
  structure (Consulting and Managed Services, five industry groups, new bookings), a structure
  peculiar to it (non-controlling interest in an operating partnership), the dateline and a few
  missed year mentions. The arithmetic the PM uses (growth, comparison base, guidance; EXP-0033)
  was not among them. **[finding, one episode read in full, seven in EXP-0030]**
- **Numbers identify too, when exact.** A nearest-neighbour attacker over all companies finds 80%
  from one quarter of exact ratios, 22% at 2 points of noise, 36% from two quarters at 2 points
  (EXP-0022). EXP-0036's brief gave four quarters of exact growth, a fingerprint. **[finding]**
- **The leak needs company and quarter together.** The model recalls next quarter's growth per
  firm-quarter (EXP-0024). Hiding either one may be enough. **[hypothesis]**
- **Rewriting into a template removed the signal** (EXP-0031, 0032: leak about -60%, signal about
  -90%), because the template dropped the arithmetic (EXP-0033). **[finding]**

The designs below therefore aim at three targets separately: the company's *style*, its
*structure and numbers*, and the *time*; or they *misdirect* recall instead of hiding; or they
*change the question* so recall does not help.

## 2. Shared elements

### 2.1 Default numeric noise (owner's design 1), applied in every arm

- Every currency amount that is a leaf of the statements is multiplied by (1 + e), e uniform in
  ±5 basis points, one draw per amount per view; totals, differences, growth rates and margins
  are re-derived by code (EXP-0022's machinery, with its bound cut from 2% to 0.05%).
- **Treated apart:** per-share amounts (EPS, dividends; rounding to cents would swallow the noise
  or move a beat by a cent), share counts, percentages and ranges written in the text, guidance
  ranges. Default: unchanged; a per-share amount may move only if its order against the year-ago
  value, the guidance range and any stated consensus stays the same.
- Checks by code on every view: identities hold within rounding; signs and orderings unchanged;
  no growth rate or margin moves by more than a tenth of the label's dead band (2 points for
  revenue acceleration, 0.25 points for margins).
- Basis: in `levy-2026`, randomising the least significant digits cut GPT-4's directional accuracy
  from about 60% to about 51% and a gradient-boosted model's by about 0.4 points (S2 design §2,
  evidence 1). **[finding, other model]** For Opus on text, recognition runs mainly through words
  (§1), so this noise is expected to remove exact-number look-up, not recognition. **[hypothesis]**

### 2.2 Three measures for every design

1. **Recognition** (attacker, `s2-recall-claude-opus-5-5`, EXP-0028's prompt): top-1 company, and
   the quarter (exact; within one quarter), on old and clean episodes.
2. **Leak:** the PM's readout on old episodes minus clean, for the treated text, against the same
   gap on raw text (EXP-0036: about 0.10 to 0.12).
3. **Signal:** the PM's clean readout on the treated text minus EXP-0047's A1 on the same episodes
   (raw release with code facts).

A design is **usable for replay** if recognition is "stopped" (top-1 at most 0.20), no leak is
detected (interval spans 0), and it "retains" signal (estimate at least -0.03, interval's lower
end above -0.10): EXP-0036's thresholds, kept so that results stay comparable.

### 2.3 Samples, labels, transport

- Old: EXP-0026's 60 old episodes (2019 to 2025, the 250 largest training and development
  companies), and for the PM screens 60 more drawn by seed from EXP-0021's releases with labels.
- Clean: 60 drawn by seed from EXP-0047's 171 (each with A1 and A1C already).
- Labels L1 to L4 as EXP-0036; L1 primary.
- Opus 5.5 through EXP-0027's isolated headless transport; at most three calls at a time.
- **Attacker gate first** (lesson of EXP-0028): a text design goes to PM calls only after its
  recognition on the 60 old episodes is known.

## 3. The designs

| ID | Design | Target | Source | Cost per 60 episodes |
|---|---|---|---|---|
| M0 | Default bp noise alone (§2.1) | exact numbers | owner (1); `levy-2026` | 60 attacker + 120 PM |
| M1 | Scenario line-up | memory vs reasoning | owner (2) | see §3.2 |
| M2 | De-styling rewrite | style | owner (3) | 60 rewrite + 60 attacker |
| M3 | Round-trip translation | style | owner (4) | 180 translation + 60 attacker |
| M4 | Time blinding | time | S2 plan H2; `jia-2026` | 60 attacker |
| M5 | k-anonymous numbers, minimal disclosure | numbers, structure | `li-2023-k-anonymity`, `zhou-2025` | code, then 120 PM |
| M6 | Wrong date | misdirect time | `jia-2026` (wrong-date arm) | 60 attacker + 120 PM |
| M7 | Decoy company | misdirect identity | `frikha-2024` (IncogniText) | 60 rewrite + 60 attacker |
| M8 | Composite company | identity | new | 60 build + 60 attacker |
| M9 | Labels the model does not remember | question | `merchant-2025` recall-set rule | 240 recall probes |
| M10 | Peer comparison | question | S2 plan strategy D | 120 PM |
| M11 | Many views per episode | measure and subtract | S2 plan §5; `wu-2026-memtrial` | ×K on a chosen design |

### 3.1 M0. Default noise alone

The same old and clean episodes, raw release with A1's code facts, with and without the noise of
§2.1. Answers how much of the leak exact numbers carry. Cheapest test; all other arms carry M0.

### 3.2 M1. Scenario line-up (owner's design)

- **Scenarios.** Four per episode: S0, the true numbers with M0's noise; S1 to S3, the quantities
  the next-quarter call rests on (this quarter's revenue level and so its growth, the year-ago
  base, next-quarter and full-year guidance, year to date, inventory and contract liabilities)
  moved by code at three distances (small, medium, large; on revenue growth about 1, 3 and 6
  points, sized to the label's 2-point dead band), directions balanced so that half push toward
  acceleration and half away. Totals and text re-derived.
- **Versions.** T: a full release per scenario, its text rewritten in step with the scenario's
  numbers (sentences such as "up 12%" changed with them). N: one shared release with its numbers
  replaced by placeholders, and one table of numbers per scenario. All text carries M0.
- **Presentation.** Joint: the four scenarios in one prompt, told they are the same company in
  different situations, in random order; a probability and a short reason for each. Separate: one
  scenario per call. Both are run.
- **Names.** First with the company's name (diagnosis: a remembering model should ignore the
  scenarios), then without.
- **Analysis.** (a) The owner's check: readout against distance from the truth, on clean episodes
  (no memory possible: the reasoning curve) and on old ones; the old curve's excess over the
  clean curve at each distance is the leak at that distance, and a peak at S0 marks recall.
  (b) Sensitivity: does the probability move the way each perturbation points? A remembering
  model moves less on old episodes than on clean ones (S2 design §9, "contradiction
  interaction"). (c) Reasons: share citing the scenario's own numbers against claims not in the
  text. (d) The usable window: the largest distance at which the old and clean curves coincide
  while the clean readout stays within 0.03 of S0's; forecasts at that distance are blind calls
  for replay.
- **Calls, first pass (with names):** 2 versions × (1 joint + 4 separate) × 120 episodes = 1,200;
  the joint prompts are about 60,000 tokens (version T). A first pass on version T only, 600.

### 3.3 M2. De-styling rewrite

A model rewrites the release, keeping every fact, number and statement of management about demand,
prices, costs and guidance, and replacing the company's own phrasing: slogans and taglines,
branded names of segments, programmes and products (by a functional description: "the consulting
segment"), the order and headings of its tables, its dateline and boilerplate. Numbers are swapped
for placeholders before the rewrite and restored by code after; code checks that every
placeholder survives once. EXP-0036's reader runs on both texts and its extracted facts are
compared (retention). Differs from EXP-0031/0032: no template, the release's content and length
stay. Optional second round fed with the attacker's clues (`staab-2025`).

### 3.4 M3. Round-trip translation (owner's design)

English to Chinese, Chinese to German, German to English (one model call each, the same
placeholders as M2 so that no number passes through translation). Removes idiom and slogans as a
side effect; keeps content where the translator is faithful. Checks as M2. A variant with a local
open model as translator is possible and costs no allowance, at lower fidelity. **[open]**

### 3.5 M4. Time blinding

Every absolute year, fiscal-year label and quarter name removed or made relative ("this quarter",
"the year-ago quarter", "two years earlier"), events that date a quarter (pandemic, a named
acquisition's closing, an IPO, tariff rounds) replaced by neutral descriptions, levels scaled
(so size does not date the quarter), history given as relative quarters. Attacker asked for the
quarter only. Tests whether a recognised company with an unknown quarter still leaks. **[hypothesis]**

### 3.6 M5. k-anonymous numbers, minimal disclosure

Code first, no model: every number the PM would see (code facts, ratio sheet) is coarsened
(rounded, bucketed) or noised until EXP-0022's nearest-neighbour attacker over all 1,362
companies no longer places the true company in its top k (k = 10, 25), for each episode.
Then a minimal-disclosure search per episode (`zhou-2025`): start from the most protective brief
(the k-anonymous numbers and the reader's categories only: guidance raised or lowered, one-off
items, inventory building) and add one field at a time while the attacker stays below its bar.
The PM then sees the resulting brief, with the call's categories (EXP-0047's reader) where they
pass the same test.

### 3.7 M6. Wrong date (temporal decoy)

The release keeps its content but carries a false period: years shifted by a random 2 to 5 years
in either direction, consistently through the text and the ratio sheet, events left out as in M4.
If the model recognises the company and believes the date, its recall points at the wrong quarter
and turns into noise unrelated to the truth; if it notices the anachronism, the attacker's period
answer shows it.

### 3.8 M7. Decoy company

The rewrite of M2, conditioned on a named peer in the same industry (similar size and fiscal
calendar): segment names, style and structure in the peer's manner, numbers scaled to the peer's
size. Success is the attacker naming the decoy, not the truth; the decoy's own outcome is recorded
to check that the PM's errors do not follow it. Harder to build; second wave. **[judgement]**

### 3.9 M8. Composite company

Two or three peers with the same fiscal calendar and industry, same quarter: their statements
summed by code, their commentary merged by a model into one release; the label computed from the
summed revenue. Recall would need every component and a sum. The arithmetic of guidance adds up;
commentary may read oddly. Second wave.

### 3.10 M9. Labels the model does not remember

Closed-book recall probes (EXP-0024's design) on the 60 old episodes for gross margin, operating
margin and net income direction and for derived quantities (inventory days, capital expenditure
over revenue): 240 calls. A label whose recall is near chance needs little or no blinding.

### 3.11 M10. Peer comparison

Pairs of companies in the same industry and quarter, both blinded with the best text design:
which accelerates more? Time-specific recall cancels when both are recognised only if the model
remembers neither; useful mainly after M2 to M4. Second wave.

### 3.12 M11. Many views per episode

On the best design, K views per episode with different random seeds; within an episode, compare
the calls of views the attacker recognised with views it did not (S2 design §5, use 3): a direct
estimate of the leak that does not need clean episodes, and a filter for replay data.

## 4. Order and budget

| Phase | What | Calls (about) |
|---|---|---|
| 0 | Code, no model: M0 noise engine and checks (EXP-0064, v2 EXP-0065); base blinding v2 from EXP-0030's catalogue (EXP-0066); M1 perturbation engine (versions T and N); M5 calibration against the nearest-neighbour attacker; placeholders for M2 and M3 (EXP-0063) | 0 |
| 1 | Attacker gate on 60 old episodes: M0, M2, M3, M4, M6, and M2+M4, M3+M4; rewrites and translations for M2, M3 | 420 attacker + 240 rewrite and translation |
| 1 | M9 recall probes | 240 |
| 2 | M1 first pass (version T, names given, joint and separate, 60 old + 60 clean) | 600 |
| 2 | PM screens (old 120 + clean 60, readout and leak) for the designs that pass the gate, and M0, M5 | about 180 per design |
| 3 | M1 without names and version N; M6 to M8, M10; M11 on the best design | after phase 2 |

Phases 0 to 2 come to about 2,500 calls and an estimated 40 to 50 million tokens of the
subscription allowance: the line-up about 14 million, the attacker gate about 6, rewrites and
translations about 7, the PM screens about 13 for five designs. **[judgement]**

**2026-12-08:** the attacker gate is not run as drawn. EXP-0126 shows that tables and prose each name the company
on their own, and EXP-0123 that rounding does not hide the numbers. M9 goes first, redrawn within its
240 calls (EXP-0127): every label tested is remembered, so M9 offers no way round blinding. Phase 1 is
redrawn in §5.6.

## 5. Owner's decisions, 2026-12-01

"好的，我同意，就按表上来吧" — §4's order stands. Then:

1. **M3 with a local model as its own version.** A weaker translator may serve the goal better;
   test it first on a small sample ("可以考虑交给本地模型作为一个版本……反而会更好的实现我们的目标……
   用一个小小 sample 测试一下"). The test is EXP-0063.
2. **M1's perturbations are not a fixed symmetric grid:** each scenario's distance and direction
   carry randomness ("最好不要对称的，就每次都有一些随机性在里面").
3. **Every number gets noise, percentages included, with a range set by its type:** code first
   classifies each number, then adds noise suited to it; precision itself may change, a decimal
   place more or fewer ("百分比也要加噪音，就所有的东西我们都要加噪音，但是不一定是加同样范围噪音……
   小数点后面多几位啊，或者是少几位啊。首先要对它进行判断，然后再进行噪音的添加"). §2.1 is revised
   below accordingly.

### 5.1 Revised default noise (replaces §2.1's exemptions)

Code classifies every number in a view, then perturbs it by class; nothing is exempt.

| Class | Examples | Noise |
|---|---|---|
| Currency amount, leaf | revenue, cost lines, balance-sheet items | relative, uniform within ±5 bp; totals re-derived |
| Currency amount, derived | totals, differences | re-derived from the noised leaves |
| Percentage or ratio | growth, margins, mix, tax rate | additive, a random fraction of the last shown digit, then shown with one decimal more or fewer (12.3% may become 12.31% or 12%), at most 0.05 points; growth rates and margins that link to amounts are re-derived instead |
| Per-share amount | EPS, dividends | shown with a random extra decimal (1.23 becomes 1.2312) or kept to the cent, with the order against year-ago, guidance and any stated consensus unchanged |
| Count | shares, employees, stores | relative, within ±5 bp, rounded to the original precision or one finer |
| Guidance range | both ends | each end as its class, the range's order and width kept within one shown digit |
| Year, quarter, date | | not noised here; handled by M4 and M6 |

Checks per view as before (identities, signs, orderings, dead bands), plus a count of numbers by
class and of any left unclassified.

### 5.2 Revised M1 perturbations

Per scenario, the distance is drawn at random within a band (small 0.5 to 2, medium 2 to 4, large
4 to 8 points of revenue growth, scaled to the other quantities), the direction at random with
equal chance, and the quantities moved drawn at random among those the call rests on; one draw
per scenario and episode, from a seed recorded with the view.

### 5.3 Owner's decisions after EXP-0063 and EXP-0064, 2026-12-01

- Whole numbers below 100 are noised too, relatively, like other numbers ("小一百的整数也加噪声，我们加
  百分比加"); decimals are added until the noise shows (4 may print as 4.002).
- Arithmetic relations are kept wherever both sides change: a ratio is recomputed from its noised
  numerator and denominator, and a sum stated in prose (organic growth plus currency equals
  reported growth) stays a sum ("要尽量的保证他们能够在符合算术关系……一个 ratio 里面的分子和分母都变了，
  我们分母也要进行统一"). Noise engine v2 (EXP-0065).
- A stronger base blinding joins phase 0 ("我同意加到……第零阶段"): EXP-0063 showed that the
  round trip removes style but not what code blinding left behind (a company named by a common
  word, aircraft models, "fiscal year 2021", a chief executive's first name and initial). It is
  built from EXP-0030's catalogue of about 4,400 clue terms by kind, as the owner asked on
  2026-11-21. Base blinding v2 (EXP-0066).

### 5.4 Translator for M3, 2026-12-03

The owner set aside general local models ("先不要用本地模型了吧") and asked for a small dedicated
translation model if it is fast, else Claude for every model step. EXP-0067: MarianMT (about 77
million parameters a hop) is fast (seconds a release) but keeps 8 to 28% of the number placeholders
and loses the text's meaning. **M2 and M3 run on Claude**, through the isolated headless transport,
with numbers as placeholders and an instruction to add and drop nothing. EXP-0063's local 9B result
stays on record.

### 5.5 Owner's decisions, 2026-12-03

- Rewrites and translations (M2, M3) use Claude Sonnet 5.5 (`roster-claude-sonnet-5-5`, no tools,
  headless); the PM and the attacker stay on Opus 5.5 ("就用 Sonnet 五点五").
- Tables are kept as they are in M2 and M3: only prose is rewritten or translated. Tables are
  checked for identifying content of their own, since they are not rewritten ("对表格要保持原样吧，但
  是要注意表格上有没有什么特殊信息啊").

### 5.6 Owner's decision, 2026-12-08: the bar is use, not recognition

EXP-0126 and EXP-0127: tables and prose each name the company, and once company and quarter are known
the model remembers every outcome tested. Claude proposed, and the owner agreed ("好的"):

- A design passes by the PM's leak (readout on old minus clean episodes), no longer by the attacker's
  hit rate. The attacker gate of phase 1 is dropped.
- First EXP-0128: EXP-0127's items with the instruction to work only from the figures.
- Then M1, the line-up, with names given as planned; the question is whether the call follows the
  altered figures or the memory.
- M4 and M6 are judged by the PM's leak. The brief (EXP-0036's arm B) stays in reserve: its leak on
  revenue spans 0, but it lost 0.059 of readout against a permitted 0.03.

### 5.7 M1 as registered, 2026-12-08 (EXP-0129)

§3.2's first pass with three changes. The PM is told that figures may have been altered and not to use what it remembers,
since EXP-0128 found that such an instruction removes part of the leak. The main test is the slope of the call on the shift,
old against clean (§3.2's analysis b): a model that remembers next quarter's figure can also look right on an altered quarter, so being right
nearer the truth is not enough by itself. The sample is 46 old episodes, not 60: in the others the release does not
show the revenue figure in a form the engine can move, or a scenario text fails its checks.

**Result:** the call moves with the altered figures on old episodes as on clean ones, and the leak on revenue growth stays at 0.11 (0.04 to 0.18) in both
presentations. Version T with names given does not give blind calls at any distance tested (§3.2's usable window is empty up to 4 points and undecided from 4 to 8).
Against the open text answered on the same day (EXP-0131) the instruction and the noise remove nothing: 0.000 (-0.016 to 0.016).

### 5.8 M4 and M6, 2026-12-08 (EXP-0130)

Judged by the PM's leak on revenue growth, neither helps: blinded base 0.09, hidden time 0.11, wrong date 0.13, open text 0.11. Time is set aside as a lever. Since no design of
this wave moves the gap, EXP-0133 asks whether it is memory at all or easier old quarters.

### 5.9 What the gap is, 2026-12-08 (EXP-0132, EXP-0133)

Closed-book, the model knows next quarter's revenue growth within 1 point on 56 of 60 old episodes and gives no figure on the clean ones. The old quarters are not easier by the two
measures tried: at equal ease the gap stays at 0.08 to 0.11. Memory is the likelier reading, not a shown one, because the model has the direction right closed-book on all 60 old episodes: there is nothing to compare within them.

### 5.10 The brief line, 2026-12-09 (EXP-0134, EXP-0135)

The owner takes the brief out of reserve ("启用"). Subtracting the tilt on full releases is dropped: at 60 and 60 episodes a test cannot tell a constant tilt from one that acts
on some episodes only (EXP-0134). EXP-0135 starts from the brief, which showed no leak on 2026-11-22, and adds back the blinded release's tables, its prose, or both.

**Result:** on revenue growth the brief's leak cannot be told from 0 (0.05, -0.01 to 0.11), at a cost of 0.07 against the open text. The blinded tables and the blinded prose
each bring the whole leak back (0.14 to 0.18) and add nothing measurable to the clean call. With the noise and codes of the base blinding, what the release adds to the brief
is memory, not signal. No input tested gives both; this line, like the text designs before it, ends there for the revenue call.

## 6. Decisions still open

None at present. M3's language chain stays English, Chinese, German, English (no objection
2026-12-01); the local translator is chosen in EXP-0063.

## Sources

All in `research/literature/streams/08_blind_replay.csv` and `09_rewrite_blinding.csv`, read
there against the source: `levy-2026` (Levy, Caution Ahead, JAR 64(3)); `jia-2026` (HindsightBench);
`li-2023-k-anonymity` (Li, Schneider, Yu and Gupta, Information Systems Research);
`zhou-2025` (Zhou, Mireshghallah and Li, data minimisation for LLM prompting); `frikha-2024`
(IncogniText); `staab-2025` (Language Models are Advanced Anonymizers, ICLR 2025);
`merchant-2025` (Merchant and Levy, divergence decoding; recall-set rule); `wu-2026-memtrial`
(MemTrial).
