# Sub-study S2: stage summary, December 2026

Status: written 2026-12-10 after the owner's choice ("1"): S2 writes up where it stands and makes no new model calls until the next clean quarter's labels exist (about March
2027). It follows the review of 2026-12-01 (`s2_review_2026-12.md`), whose recommendation to close blinding the owner did not take; blinding was redesigned and tested since
(`s2_blinding_wave3.md`). Claim types follow AGENTS.md rule 10: **[finding]** from a registered experiment, **[fact]**, **[judgement]**, **[open]**.

## 1. The question

The owner's request of 2026-11-18: a frontier commercial model whose training data we do not control acts as the PM, and history should help it learn as much as possible,
without looking ahead. The PM is Claude Opus 5.5; the call is the direction of next quarter's fundamentals for S&P 500 names, revenue acceleration first, with gross margin,
operating margin and net income beside it. Every result below is judged on post-cutoff ("clean") episodes.

## 2. What was found after 2026-12-01

**Blinding (wave 3, EXP-0120 to 0135)**

1. **Rewriting alone hides nobody, and both halves of a release name the company:** its tables and its prose each identify it on their own (EXP-0122, 0123, 0125, 0126). **[finding]**
2. **Given the company and quarter, the model remembers every line tested**, gross margin, operating margin and net income as well as revenue (EXP-0127). Choosing labels the model
   does not remember (M9) offers no way round. **[finding]**
3. **On full releases only revenue shows a leak in the PM's calls**, about 0.10 to 0.12 of readout on old episodes over clean ones. The other three labels show none that can be told
   from 0, in every run that measured them (EXP-0036, 0128, 0130, 0135). The model remembers those outcomes but does not measurably use them. **[finding]**
   *Correction, 2026-12-23 (S2 report, Table 4):* EXP-0036's A1 arm shows a gross-margin gap above 0 (0.063, 0.014 to 0.111); its A0 and B arms
   and the later runs do not. The sentence above holds for those.
   *Rechecked 2026-12-22 on old and clean episodes of the same 111 companies (EXP-0138):* revenue +0.09 on the open text and +0.04 on the brief; gross margin and net
   income "no leak found", operating margin "undecided" (+0.02, upper end 0.065). The open text adds +0.03 to +0.05 over the brief on old episodes on every label, so a
   small text-borne leak on the earnings-side labels is not excluded. **[finding]**
4. **No design removes the revenue leak while keeping the signal:**
   - telling the model not to remember removes part of the leak, not on revenue (EXP-0128);
   - with altered figures the call follows the figures and still leaks 0.11 (EXP-0129);
   - hidden time and wrong dates do not help (EXP-0130);
   - the brief leaks no measurable amount but loses 0.07, and adding back the blinded tables or prose brings the whole leak back and no signal (EXP-0135). **[finding]**
5. **The gap is memory, as far as can be told:** closed-book, the model gives next quarter's growth within 1 point for 56 of 60 old episodes and for none of 60 clean ones
   (EXP-0132). Easier old quarters do not explain the gap (EXP-0133). Whether the tilt could be subtracted episode by episode cannot be tested at this size (EXP-0134). **[finding]**

**Learning from history without blinding (EXP-0136, 0137)**

6. **Strategy E, rules from aggregates:** the model wrote rules over as-filed features, and code scored them on 15,529 past episodes, returning aggregates only. The rules match a
   logistic regression on the 1,495 clean episodes and do not beat it (Brier +0.0025, -0.0032 to 0.0081). All three chains found the comparison-base effect. **[finding]**
7. **Strategy F, a playbook from raw replay, on the three labels without a leak:** a playbook learnt from 40 old releases adds nothing on 197 clean episodes (+0.000, -0.006 to
   0.007). One learnt from shuffled outcomes costs 0.041. The PM follows a playbook, and true cases teach it nothing it does not already do. **[finding]**

**Measurement**

8. **The served model's level moves from day to day.** The same prompts read 0.60, 0.71 and 0.61 on clean revenue on 2026-11-22, 12-08 and 12-09, under one model name. On
   2026-12-08 the model thought about half as long. Comparisons within a day stand; levels across days need a rerun of the reference (EXP-0131, 0135). **[finding]** S3 found that
   S2's headless calls run at the default effort, medium, not at the `high` the agent definitions name (EXP-0085). **[fact]**

## 3. Where this leaves the question

- **For revenue, old releases of S&P 500 names cannot be shown to this PM without a leak, and nothing that stops the leak keeps the signal.** That is the review's §3 with wave 3's
  designs added; the owner's redesign was tested and the result stands. **[judgement]**
- **For the three earnings-side labels, raw replay is safe as far as measured, but it teaches nothing at the size tried.** Its lessons are ones the model already applies. **[finding + judgement]**
- **History does help through code:** the comparison-base effect and the accounting gaps that code fits from history are what the model's rules rediscover. The PM already beats
  code on clean episodes (0.72 to 0.78 against 0.58 to 0.59 on revenue, EXP-0036, 0047). On this evidence the PM's edge comes from reading the current release, not from replayed
  experience. **[judgement]**
- **The only clean error signal is post-cutoff**, about 200 large-company episodes a quarter, with labels three months later. **[fact]**

## 4. What is paused and what resumes

- **Paused from 2026-12-10:** new S2 model calls. Nothing in S2 is running.
- **Finishing on its own:** the daily Alpha Vantage collection of old-episode calls (EXP-0040 to 0062), expected to end on 2026-12-10. The owner can then turn the daily task off.
- **Resumes about March 2027:** EXP-0048, the 172 A1 forecasts on the October and November 2026 releases, sealed on 2026-11-24 and 2026-12-07. It is scored when their labels
  exist. That is the second clean quarter: it tests whether the PM's clean skill holds, and it is the confirmation set the registered "what follows" of EXP-0135 to 0137 named.
  Its labels need a company-facts snapshot taken after the December quarter is filed. EXP-0049's December snapshot (approved 2026-11-20, code only) is run now
  for the label coverage of the current clean quarter.
- **Not chosen, kept as options:** a larger replay (about 200 cases and another set of companies; the owner's option 2 of 2026-12-10); the S2 test-side run (roadmap item 10).

## 5. Open for the owner

None now. At the March 2027 scoring: whether S2 continues as a prospective study only (sealing calls each quarter), and whether a larger replay is worth its cost. **[open]**
