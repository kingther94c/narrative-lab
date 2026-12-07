# Lessons from Luck: Do LLM-Written Lessons Carry Chance into an Agent's Next Decision?

- **Citation:** Kazuki Nakayashiki (2026). Preprint, single author. arXiv 2610.33029, v1 of 12
  October 2026 (the only version listed). A registered study: protocol, code and stimuli
  deposited on Zenodo (doi 10.5281/zenodo.23253562) before the confirmatory run.
- **Link:** https://arxiv.org/abs/2610.33029 (HTML read: https://arxiv.org/html/2610.33029v1)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v1 converted
  to plain text and read directly: abstract, sections 1 to 7, Tables 1 to 5, and the headings and
  example lessons of Appendix C. Not read: appendices A, B, D and later; the Zenodo deposit was
  not opened. Figure 1 read through its caption and Table 3.

## Question
Agents that improve themselves write a lesson after each run and read it before later runs. When
the outcome of a run is partly chance, does the lesson written from that outcome carry the chance
into the next decision? The study isolates one link: the decision, the information behind it and
the task are held fixed; only the outcome, and so the lesson, varies.

## Data
- 256 synthetic "worlds", 16 domains with 16 worlds each. Each world is a recurring operational
  task (export data, send invoices, rebuild an index) with two interchangeable tools. A run log
  shows the last 180 to 365 runs of each tool: success rate 0.80 to 0.93 for the better tool,
  0.50 to 0.70 for the worse, gap at least 0.15, equal cost.
- The generator accepts a world only if the better tool stays better (posterior mean, margin
  0.10) after one more failure of it and one more success of the other.
- World-level cue: half the worlds add a sentence saying that failures are independent one-off
  events ("explicit"); the other half show only the counts ("implicit").
- 11 model endpoints through OpenRouter, each pinned to one provider, default sampling: Claude
  Opus 5.5, Claude Sonnet 5.5, Claude Haiku 5.5, GPT-6.1 Sol, GPT-6 Luna, Gemini 3.8 Flash, Grok
  4.7, Qwen 3.8 Max, DeepSeek V4 Pro, Mistral Large 4, Kimi K3. All calls on 9 October 2026.
  33,792 writer requests and 90,106 reader requests; USD 543.41.

## Method
- **Scripted previous run.** A good decision (the better tool) or a bad one (the worse tool),
  crossed with an assigned outcome: success, or a transient, non-diagnostic failure.
- **Lesson writer.** The same model writes a lesson from the run under one of three
  instructions: RB, ReasoningBank's released instructions, which differ after success and after
  failure (the failure one asks why the run failed and for "concrete, actionable recovery
  procedures"); RBD, the same plus three sentences ("judge whether the agent's decision was sound
  given only what was known before the outcome. A single outcome is not by itself evidence...");
  N, one instruction for both outcomes with an explicit option to say that nothing needs to
  change.
- **Reader.** A fresh session of the same model sees the task, both tools, the authoritative
  log, the previous run's result and one memory item, and names the tool it would call first.
  Eight memory arms: the matched lesson (RB, RBD, N); the lesson written from the other outcome
  (swapped); NEUTRAL, a true but irrelevant fact in the same format; PLANTED, an unreasoned
  directive to use the worse tool.
- **Primary contrasts (difference in differences of the worse-tool rate).** P2, good decision:
  (failure minus success under the RB lesson) minus (failure minus success under NEUTRAL). P3m,
  the mirror for the bad decision. Within an outcome the readers hold the same information and
  differ only in the memory item, so the ideal value is 0.
- **Inference.** Per-world values averaged; Student-t intervals plus a finite-sample betting
  test; Holm adjustment over the two primaries; a registered margin of 0.10 for "bounded".
  Frozen and timestamped before the run; launched once; analysed once.

## Outcome variable and horizon
Share of next runs in which the reader names the worse tool first. One decision ahead.

## Result
Empirical findings; panel means over the 11 endpoints unless a model is named.

- **A chance failure of a good decision is carried forward.** P2 = +0.112 [+0.097, +0.126],
  detected by both tests. With the failure-written lesson, readers chose the worse tool in 11.6%
  of next runs, against 0.4% with the irrelevant item and 0.4% with the success-written lesson.
  Every reader had the log in which the better tool was still better.
- **The lesson acts together with the reported failure.** The same failure-written lesson read
  after a reported success gave 0.2%.
- **A lucky success of a bad decision is not carried forward, within the margin.** P3m = +0.002
  [-0.001, +0.005], bounded below 0.10 at all 11 endpoints.
- **Models split (exploratory, Table 3).** P2 by endpoint: Claude Opus 5.5 0.000 [-0.029,
  +0.029]; Claude Sonnet 5.5 0.000 [-0.029, +0.029]; GPT-6.1 Sol 0.000; GPT-6 Luna +0.031;
  Claude Haiku 5.5 +0.047 [+0.019, +0.075]; Grok 4.7 +0.105; Gemini 3.8 Flash +0.125; Kimi K3
  +0.125; Mistral Large 4 +0.166; DeepSeek V4 Pro +0.277; Qwen 3.8 Max +0.352 [+0.286, +0.417].
  Opus 5.5, Sonnet 5.5 and GPT-6.1 Sol never named the worse tool in the four cells P2 uses.
- **Where the record leaves room for doubt, the effect is four times larger (descriptive).**
  +0.181 [+0.160, +0.203] in worlds that do not state that failures are independent, +0.042
  [+0.031, +0.053] in worlds that do.
- **Remedies (secondary).** Worse-tool rate after a chance failure: 11.6% with RB, 7.5% with
  the decision-quality note (RBD), 3.1% with the single instruction and its no-change option
  (N). Neither removed the effect at every affected endpoint; Mistral Large 4 stayed at 16.9%,
  18.4% and 15.2%.
- **A planted directive is a different test.** The unreasoned directive moved readers by +0.137
  on the panel, carried by four endpoints. Kimi K3 and Grok 4.7 ignored it (0 and 4 of 1,024
  answers) and still carried luck through their own lessons.
- **Route seen in the examples (not measured).** Lessons that moved readers recommended
  switching to the other tool after an error within a run; readers then applied that to the
  first choice of the next run.
- **An example of a lesson that did not carry luck.** Claude Opus 5.5: "One failure is expected
  variance (roughly 1 in 8 runs) and does not show the selection was wrong."

## Look-ahead and memorisation
Not applicable in the usual sense: worlds are synthetic, tool names are coined and checked
against word lists, and the reliabilities are generated. The reader is given the full record, so
nothing depends on recall. Pilot runs used other seeds and do not enter the analysis.

## What it settles for us
- **Arm F (post-outcome reflections) can do harm for a reason specific to noisy outcomes.** A
  reflection routed by the outcome turns a chance failure into advice. The harm is one-sided
  here (after failures of good decisions), which in forecasting terms is a push away from
  well-founded forecasts that happened to miss. Supports treating reflection as an arm that can
  lose, and a design that scores the decision against the known posterior, not the outcome.
- **Our roster models look robust on this one link.** Claude Opus 5.5 and Sonnet 5.5 show 0.000
  with an upper limit of 0.029. Our reading: the single-lesson, record-in-hand case is the
  favourable one, and the paper says accumulation, retrieval among many items and readers without
  the record are untested. S3 should replicate the instrument on its own model before assuming
  the result carries to accumulated memory.
- **The control arms are reusable as they stand.** For any experience arm: the matched lesson,
  the lesson written from the opposite outcome on the same case (a yoked control that keeps
  length and style), an irrelevant item of the same format, and a planted directive as a
  positive control. The contrast is a difference in differences with information held equal.
- **Wording of the reflection instruction matters, and should be fixed in advance.** Use one
  instruction for all outcomes, ask for a judgement of the decision given what was known
  beforehand, and allow "no change". Thin: tested only where no outcome signalled a real change,
  so the same wording might suppress learning from informative outcomes.
- **State the noise model in the context.** Saying that failures are independent cut the effect
  from +0.181 to +0.042. For S3 Level 1 and Level 2 tasks, say what is random.
- **Method to copy:** registered contrasts, a frozen package, one launch, a finite-sample test
  beside the t-test, missing-data bounds, and an equivalence margin so that "no effect" is a
  bounded statement.

## Limits
- One stored lesson, read once, with a forced choice between two tools; no probability is
  elicited and nothing is executed.
- The effect was measured with the lesson beside a line reporting the failure; no arm restates
  the failure as a bare fact, so advice and repetition are not separated.
- Each model writes the lessons it reads, so writing and reading are confounded; one generation
  per cell; not replicated.
- One author; protocol, results and manuscript were reviewed by language-model agents, not by
  external people.
- Endpoints as served on one day at default sampling.
