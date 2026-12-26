# Chronologically Consistent Generative AI

- **Citation:** Songrun He, Linying Lv, Asaf Manela and Jimmy Wu (2026). arXiv 2510.11677, v3 of
  17 December 2026 (v1 13 October 2025 and v2 17 November 2025 carried the title "Instruction
  Tuning Chronologically Consistent Language Models"; stream 03 triaged v2). Version read: v3.
- **Link:** https://arxiv.org/abs/2510.11677 (HTML read: https://arxiv.org/html/2510.11677v3)
- **Stream:** 16b, vintage replay
- **Verified against source:** yes, 2026-12-26. Abstract, sections 2.1 to 2.3, 3.1 to 3.3,
  Tables 1 to 5, 7 and 8, read through a machine extraction of the arXiv HTML (the first 100,000
  of 118,732 characters; the tail, mostly appendices, was not read). No number was checked
  against the PDF.

## Question
Can a family of chat and reasoning models trained only on text available before each year-end
give a leak-free lower bound on how much of a forecasting signal survives without look-ahead,
and how much skill does chronological consistency cost?

## Data
- Models: ChronoGPT-Instruct (chat) and ChronoGPT-Think (reasoning), 27 annual vintages 1999 to
  2025, about 8B parameters, 16,384-token context. The 1999 base is trained from scratch (111B
  tokens); each later vintage is continued pretraining on that year's text with replay of older
  text (237B tokens by 2025).
- Task: Dow Jones Newswire headlines aggregated by firm and day, January 2007 to September 2025;
  4,932,895 stock-days over 4,696 trading days; next-day close-to-close CRSP returns. Number of
  firms not reported in the part read. Delisted firms: CRSP-based, not discussed in the part
  read.

## Method
- Instruction data screened for post-cutoff content by one local LLM judge and audited by a
  second, which answers "leak" when unsure, plus a dictionary of dated terms. Reasoning problems
  screened at a 1999 cutoff so that one set serves every vintage.
- Leak tests per vintage: questions about presidents and events before and after the cutoff,
  and a neologism test.
- Each year's headlines are scored by the vintage whose cutoff is the previous year-end (the
  t-1 vintage): a ladder of vintages, each used only after its own cutoff. A t-vintage arm
  measures what one year of hindsight adds.
- Comparison with Llama-3.1-8B-Instruct (cutoff December 2023) and Qwen3-8B (March 2025).
  Look-ahead share estimated by a panel regression of daily long-short returns with model and
  day fixed effects and a pre-cutoff indicator (Eq. 5, Table 8), using the ChronoGPT-Think t-1
  series as the clean benchmark.

## Outcome variable and horizon
Next-day stock return; daily decile long-short portfolio; annualised Sharpe ratio.

## Result
- **Empirical finding.** Leak tests: base model 86/89 pre-cutoff and 1/73 post-cutoff on
  presidents, 82/87 and 0/75 on events; correct post-cutoff answers are attributed to guessing
  (Tables 1 to 4).
- **Empirical finding.** Sharpe ratio 2007 to 2025: ChronoGPT-Think (t-1) 2.05 with reasoning on,
  0.70 with it off; ChronoGPT-Instruct -0.51; Llama-3.1-8B-Instruct 3.70; Qwen3-8B 3.09
  (thinking on), 2.72 (off). 2014 to 2025: 1.80 against 2.65 and 2.38; PIT-4B-FT (Kelly et al.)
  1.25 (Tables 5 and 7).
- **Empirical finding.** One year of hindsight (t against t-1 vintage): 1.96 against 2.05,
  paired difference -0.09 [-0.63, 0.44].
- **Empirical finding.** Look-ahead share of the comparison models' pre-cutoff Sharpe: 13.4%
  (SE 19.8; 95% interval -25.5% to 52.2%; one-sided upper bound 46%). Separately, Llama 9.0% and
  Qwen 54.4% (SE 34.7); Qwen 93% when compared with the benchmark alone. Qwen has 106
  post-cutoff days.
- **Empirical finding.** Chat quality: AlpacaEval win rate against Qwen-1.5-1.8B-Chat 34.2%
  (1999) to 56.0% (2025); against Qwen3-8B, 2.2% to 5.0%.
- Incremental to: nothing beyond the long-short sort; no controls for known return predictors
  in the part read.

## Look-ahead and memorisation
The paper's subject. Pretraining by date, LLM-judge screening of instruction data, per-vintage
knowledge probes. The authors claim no "detectable" look-ahead from instruction tuning or
reasoning training and call the result a "conservative lower bound" on leak-free
predictability. They note that OCR can mis-date text. The judges that screen the data are
themselves unrestricted models.

## What it settles for us
- **Verified fact.** A ladder of vintages, each scored only after its own cutoff, is a working
  design in finance, and its authors treat it as leak-free by construction.
- **Empirical finding.** The leak-free model reaches 55% to 76% of the Sharpe of same-size
  unrestricted models, and the authors cannot say how much of the gap is capability and how much
  leakage. For S2 the analogue is the older model's lower skill against the frontier model: a
  vintage ground measures a lower bound of what an intervention is worth, not the frontier's.
- **Empirical finding.** Test-time reasoning moved the leak-free model from 0.70 to 2.05:
  capability of the scoring model changed the signal more than one year of hindsight did. An
  intervention's value can depend strongly on the model it is run on.
- Reusable: the t against t-1 vintage contrast as a direct measure of what hindsight adds, and
  the fixed-effects look-ahead share regression with a clean vintage as benchmark.

## Limits
- 8B models; nothing about commercial frontier models.
- The look-ahead share is imprecise; its interval spans zero and one half.
- One task (news to next-day returns); no fundamentals, no earnings releases.
- Read through a machine extraction; the appendices were not read.
