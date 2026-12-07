# Programme review, 2026-12-01: where the sub-studies leave the proposal, and what closes the gap

Status: DECIDED by the owner 2026-12-06: option (a) on all three questions in §6 ("都是a"); see
`changelog.md`. Drafted 2026-12-01. Asked for the same day ("重新看一下我们整个大课题里面推荐的
哪些小课题，现在进度在哪里，然后重新去想一想，我们还有哪些 step 去 close 这个 gap"). Nothing here
changes an approved plan until the owner decides; decisions go to `changelog.md` only then. Claim
types follow AGENTS.md rule 10: **[finding]**, **[fact]**, **[judgement]**, **[open]**. The S2
review of the same day (`s2_review_2026-12.md`) is S2's own and is summarised, not changed, here.

## 1. The question and the plan it became

Proposal v0.1 (`docs/proposal/v0.1.md`) asks where capability should live for a specialised
research task (the weights, the prompt, retrieved context or tools), with financial narrative
understanding as the test bed and equity failure detection as the application. Three goals: A,
what LLMs can extract from financial text and whether it carries economic information (L1
extraction, L2 interpretation against an outcome, L3 prediction); B, prompting, retrieval,
fine-tuning and tools compared, alone and combined; C, small open-weight against commercial.

Roadmap v2 (2026-11-13) made this one spine: a guidance-revision benchmark (Benchmark v0) with
owner-entered gold, a factorial of the four methods on it (Phase II), goal C as non-inferiority on
the same items, and a sealed prospective ledger (WP5, EXP-0001) before 2027-01-10. **[fact]**

Since 2026-11-14 the work has gone into three sub-studies, each opened by the owner. **[fact]**

## 2. Where each part stands

### 2.1 The spine (Phase 0 work packages)

| Work package | State on 2026-12-01 |
|---|---|
| WP1 Literature | Done; streams 08 to 15c added for the sub-studies |
| WP2 Data audit | Release text, hard-event census, guidance census and pair count done (2026-11-13). Fundamentals as filed, delisting-aware returns and consensus not started (`data_audit.md` §3, 5, 6) |
| WP3 Feasibility | Probes 1 and 2 done (EXP-0000). Headroom pilot on 100 pairs, memorisation probe, output compliance not started; Qwen2.5-7B download undecided (open decision 2) |
| WP4 Labelling pilot | Codebook v1 drafted; not started (needs about 7 hours of the owner's time twice, 14 days apart; open decision 3) |
| WP5 Sealed ledger | EXP-0001 not pre-registered. Deadline 2027-01-10. MLX machine passes to WP5 after 2026-12-15 |
| WP6 Research design v1.0 | Not started (`research_design.md`: "Status: not started"); target was the end of December |
| Reports (rule 13) | None yet under `reports/` |

The spine has not moved since 2026-11-15. **[fact]** Its two dated items are at risk: the seal
(40 days left, no draft) and the design freeze (the labelling pilot alone needs 14 days between
rounds). **[judgement]**

### 2.2 The sub-studies

| | Question | What it has established | Goal it feeds |
|---|---|---|---|
| S1 (to 2026-12-15) | Can a small open-weight model be taught the 4B's reasoning on earnings tables? | Verified 4B chains lift the 0.8B from 51.8 to 72.5 on R v1 test items (4B 82.6, released 2B 63.4); chains beat answers by 42 points; a calculator removes arithmetic errors (EXP-0016, 0018); the student reads the period from column position, not the headings (EXP-0059, 0072, 0074); sampling has 27 points of room (EXP-0073). Gold comes by rule from verified figures: 16,193 test base items with twins, no labelling **[finding]** | B (fine-tuning, tools; inference-time sampling), C within open weights (0.8B against 2B and 4B) |
| S2 | Can pre-cutoff history help a commercial PM agent without look-ahead? | Opus recalls large companies' next-quarter growth to the decimal up to its cutoff (EXP-0024); no blinding that keeps the signal hides an S&P 500 company (EXP-0028, 0030 to 0032, 0036); on clean episodes the PM calls revenue acceleration at 0.72 to 0.78 against a code baseline of 0.58 (statistical bar about 0.65 to 0.68), and the earnings call adds +0.037 (EXP-0036, 0047); 172 forecasts sealed (EXP-0048). Owner (2026-12-01): blinding stays open and is redesigned **[finding]** | A at L2 (one clean quarter), B (prompt inputs), point-in-time method |
| S3 (draft v1.3, not frozen) | How far is a commercial model's probability from the best achievable, and what closes the gap? | Opus is exact at Level 1 and at Level 2 with a stated universe; what moves it off is lapses (3% at default effort, 17% at low) and defaults for what an item leaves unsaid (EXP-0083 to 0085). Revision awaiting the owner (decision 16) **[finding]** | A's reasoning layer; B (inference-time methods) |

## 3. What the sub-studies settle for the spine

1. **Time, not masking, is confirmed for large companies** (roadmap amendment 5). S2 tried
   five ways to hide an S&P 500 company and every one that kept the signal failed. The spine's
   rule that confirmatory claims rest on post-cutoff or prospective items stands, with S2's
   experiments as direct evidence rather than literature alone. **[finding]** (S2 keeps its
   redesign of blinding open; this point is about the spine's test sets.)
2. **Fine-tuning and tools are not substitutes on table reasoning; they fix different errors.**
   Tools removed arithmetic errors; chains taught what to compute; neither taught which column is
   which period. That is the interaction structure the factorial was designed to measure, seen
   once on one task. **[finding]**
3. **A test bed with gold by construction exists.** S1's section R has rule-derived gold, flip,
   hold and mirror twins, a company split shared with the spine, and a clean test side. It needs
   no labelling. Benchmark v0 still needs the owner's labels. **[fact]**
4. **The commercial model is strong where the spine expected headroom.** S3 finds Opus exact on
   stated-number reasoning; S2 finds it above code on a clean call. Goal C's non-inferiority test
   will sit near the ceiling on easy strata, as the methodology warned (§6). **[judgement]**
5. **Retrieval has not been tested anywhere.** Every S1 item hands the model its excerpt; every
   S2 prompt hands it the release. **[fact]**
6. **The proposal's narrative core is barely touched.** S1 reads tables; S2's call pilot is the
   only test of narrative text (+0.037 on revenue; tone features exploratory). **[fact]**

## 4. The gap, ranked

| | Gap | Why it matters | Cost to close |
|---|---|---|---|
| G1 | WP5's seal (EXP-0001) not drafted | The only prospective data point for the spine; it cannot be made after 2027-01-10 | Drafting now; MLX from 2026-12-15; one joint seal with S2's EXP-0048 and S3's prospective arm |
| G2 | No common test bed for goals B and C | Each sub-study answers part of goal B on its own task and model; nothing compares all four methods, or open against commercial, on the same items | See §5, step 3 |
| G3 | Benchmark v0 has no gold | Goal A's L1 claim and the guidance task wait on it | The owner's labelling pilot, about 14 hours over three weeks |
| G4 | Retrieval never tested | One of the four methods in goal B | A retrieval level in whichever test bed runs the factorial |
| G5 | Goal C never run | Set aside on 2026-11-14 | Opus through the scripted transport (S2's EXP-0027) on items the session never reads |
| G6 | L3 inputs missing | Returns with delistings and consensus are not started | Data budget (open decision 6); L3 stays exploratory |
| G7 | No study report | Rule 13; S1's window closes 2026-12-15 | About a day after S1's last verdict |
| G8 | Design v1.0 and proposal v0.2 unwritten | The exit of Phase 0 | After G1 to G3 |

## 5. Steps that close it, in order

**Step 1, now to 2026-12-15 (MLX: S1).** S1 finishes as the owner chose: the heading fix (H2 with
H1), then F3 with a majority-of-8 arm, each pre-registered; then S1's report (G7). In parallel,
with no MLX: draft EXP-0001 (G1) and, with S2's and S3's sessions, one sealing procedure for all
three prospective arms.

**Step 2, 2026-12-15 to 2027-01-10 (MLX: WP5).** Run EXP-0001's forecasts on the frozen roster
and seal before 2027-01-10. If the owner can give the time, labelling round 1 in mid-December
and round 2 fourteen days later (G3).

**Step 3, January 2027: a first full answer to goals B and C on S1's section R (G2, G4, G5).**
**[judgement]** The factorial the roadmap planned for Benchmark v0 can run first on section R,
because its gold needs no labelling and its test side is clean: prompting (standard against
worked hints), fine-tuning (released against the distilled student), tools (with and without the
calculator), and retrieval at the roadmap's three levels (the whole release with no retrieval,
passages retrieved from it, the excerpt supplied as now), with Opus through the scripted transport
as goal C's reference.
Section R is numeric reading, not narrative, so this answers goal B for that task family only.

**Step 4, February to March 2027 (the next earnings season).** Score the sealed forecasts (WP5,
S2's EXP-0048, S3) as outcomes arrive; build Benchmark v0 if the labelling pilot passes its gate;
add the season's clean items to section R and to S2's episodes.

**Step 5, after step 4.** Research design v1.0 and proposal v0.2 (G8), with the factorial
repeated on Benchmark v0 for the narrative side of goal A.

## 6. Decisions for the owner

1. **The spine.** (a) As in §5: keep the plan, add section R as the first factorial test bed
   (recommended); (b) keep the plan as it stands; (c) re-scope Phase I onto section R and S2's
   episodes and drop the guidance-revision benchmark.
2. **WP5 (EXP-0001).** Start the draft now, sealed jointly with S2 and S3? And its roster: local
   models only, or Opus as well (the commercial part of Phase 0 has been set aside since
   2026-11-14)?
3. **Labelling time.** Can the owner give about 7 hours in mid-December and 7 more fourteen days
   later? If not, Benchmark v0 moves to the next season and step 3 carries goals B and C alone.
