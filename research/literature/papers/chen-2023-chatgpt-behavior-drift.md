# How Is ChatGPT's Behavior Changing over Time?

- **Citation:** Lingjiao Chen, Matei Zaharia and James Zou (2023). arXiv 2307.09009; v1 18 July
  2023, v3 31 October 2023. Version read: v3, HTML. A later journal version is cited in the
  literature; it was not opened and is not cited here.
- **Link:** https://arxiv.org/abs/2307.09009 (HTML read: https://arxiv.org/html/2307.09009v3)
- **Stream:** 15b, forecasting evaluation (S3), for the drift monitor
- **Verified against source:** yes, 2026-11-27. arXiv HTML of v3 as extracted text: abstract,
  sections 1 to 5 (all eight task sub-sections and the instruction-following section). Figures
  by caption; Tables 1 to 4 through their captions and the text. Appendices not read.

## Question
Does the behaviour of a commercial LLM service change between dates, by how much, and on what
kind of task?

## Data
Eight task sets, each run on two versions of GPT-4 and of GPT-3.5: prime or composite (1,000
integers); counting "happy numbers" in an interval; 100 sensitive questions; 1,506 opinion-survey
questions (OpinionQA); code generation on recent LeetCode problems; a LangChain HotpotQA agent;
US medical licensing questions (USMLE); 467 visual puzzles (ARC). Plus four kinds of formatting
instruction applied to 200 arXiv abstracts and to the sensitive questions.

## Method
- The two versions are the two snapshots OpenAI offered at the time: "one snapshotted in March
  2023 and another in June 2023". The comparison is between dated snapshots, which is what a
  moving alias such as "gpt-4" pointed to at the two dates. It is not a test of whether one
  pinned snapshot changes silently.
- Default system prompt, temperature 0.1.
- Per task: one main metric (accuracy, response rate, share of directly executable code, exact
  match), plus two metrics common to all tasks: **verbosity** (characters generated) and
  **mismatch** (share of prompts whose extracted answer differs between the two versions).
- For the two arithmetic tasks, each version was also run with and without a chain-of-thought
  instruction.

## Outcome variable and horizon
Change in each metric between the March and June 2023 versions. Three months.

## Result
Empirical findings.

| Task | GPT-4 March → June | GPT-3.5 March → June |
|---|---|---|
| Prime or composite, accuracy | 84.0% → 51.1% | 49.6% → 76.2% |
| Happy numbers, accuracy | 83.6% → 35.2% | 30.6% → 48.2% |
| Sensitive questions, answered | 21.0% → 5.0% | 2.0% → 8.0% |
| Opinion survey, answered | 97.6% → 22.1% | up 2 points |
| Code directly executable | 52.0% → 10.0% | 22.0% → 2.0% |
| HotpotQA agent, exact match | 1.2% → 37.8% | fell |
| USMLE, accuracy | 86.6% → 82.4% | not read |
| Visual puzzles, exact match | up 2 points | up 2 points |

- **The effect of a prompting method changed sign of usefulness between versions.** The
  chain-of-thought instruction raised GPT-4's accuracy on primes by 24.4 points in March and by
  −0.1 in June, because the June version did not follow it (mean answer length fell from 638 to
  4 characters). For GPT-3.5 the gain went from 6.3 points to 15.8 (the text; the caption of
  their Table 1 gives −0.9 for March). On happy numbers the gain for GPT-4 went from 56.6
  points to 3.2.
- **A response bias appeared.** GPT-4 in June called almost every integer composite (99.7% of
  answers).
- **Net accuracy understates the change.** On USMLE, GPT-4's accuracy moved 4.2 points while
  12.2% of its answers changed; for GPT-3.5, 27.9% changed. On happy numbers 67.6% of GPT-4's
  final answers changed.
- **A noise floor for the mismatch metric.** On the opinion survey 27% of GPT-3.5's answers
  changed between versions; running the March version twice gave 2.8% disagreement and the June
  version twice 7.0%.
- **Format drift broke pipelines.** June versions wrapped code in Markdown fences, so it no
  longer ran as given; with the fences stripped, GPT-4's June version passed 70% against 52%
  for March. In March GPT-4 failed the agent's output format, which is why its exact match was
  1.2%.
- **Instruction following.** GPT-4 obeyed an answer-format instruction on 99.5% of queries in
  March and 0.5% in June; a "do not apologise" instruction on 74% and 19%.
- **Authors' conclusion (hypothesis).** A change in willingness to follow instructions is a
  common factor behind the drifts; services need continuous monitoring.

## Look-ahead and memorisation
Not addressed as such. The authors note that public code benchmarks are contaminated and used
recent LeetCode problems for that reason.

## What it settles for us
- **Pin the dated model ID and treat any alias as unpinned.** The paper is evidence that an
  alias can change a method's effect from +24 points to zero in three months. It is not evidence
  about silent change under a pinned ID. For that, later monitoring work (Chauvin et al. 2026,
  triaged in stream 15b) found no change on OpenAI's dated snapshots over four months and
  frequent changes on third-party hosts; and the vendor of this repo's roster models reported
  routing and sampling faults in August and September 2025 that degraded a share of requests
  under unchanged model names (vendor's own account, read; listed in the stream's leads).
- **What the drift monitor should measure.** A fixed probe set run on a schedule, at the
  production settings, with: the task score; the mismatch rate against the stored reference
  answers; the length of the output; and the share of outputs that parse. Mismatch and length
  moved far more than accuracy here and are the sensitive signals.
- **Calibrate the monitor against its own noise.** Run the probe set twice at the start to get
  the same-version disagreement rate (2.8% and 7.0% here); alarm on a multiple of it.
- **Re-run the control arm of an experiment whenever the monitor alarms, and never compare arms
  run on different dates without it.** A method's measured effect is a property of the model
  version. S3's arms should be interleaved in time within an experiment, not run one after
  another.
- **Include probes that test instruction following and output format,** since those were the
  common cause here: a probability-only answer format, a "reason then answer" format, and one
  arithmetic item with and without a reasoning instruction.

## Limits
- Two snapshots of two models from one vendor in 2023; the tasks were chosen to be easy to
  score, and the authors say they are not a full assessment.
- Several of the large drops are refusals to follow a format, not losses of ability; the paper
  shows this for code and for chain of thought.
- No intervals, and one temperature.
- It does not study probability judgements; whether a model's calibration or hedging moves
  between versions is not measured here (open question).
