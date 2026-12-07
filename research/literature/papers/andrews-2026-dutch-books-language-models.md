# Dutch Books for Language Models

- **Citation:** Isaiah Andrews (MIT and NBER) and Suproteem Sarkar (University of Chicago)
  (2026). Preprint. arXiv 2609.02797, v1 of 2 September 2026 (the only version), 14 pages.
  Version read: the 14-page PDF hosted on the MIT Economics site, marked "Preprint"; that it is
  identical to arXiv v1 was not checked beyond title, authors, abstract and page count.
- **Link:** https://arxiv.org/abs/2609.02797 (PDF read:
  https://economics.mit.edu/sites/default/files/2026-09/main_0.pdf)
- **Stream:** 15a, probabilistic reasoning and representation sensitivity (S3)
- **Verified against source:** yes, 2026-11-27. The arXiv abstract page; the PDF with its text
  extracted by macOS PDFKit. Read in full: sections 1 to 5 (pages 1 to 8) and appendices A to C;
  the first paragraph of appendix D. Figures 2 to 4 carry most of the per-arm and per-model
  values on log axes; only the numbers the text states were taken. The companion paper (Andrews
  2026, arXiv 2608.05015) was checked at abstract level only.

## Question
Are an LLM's probability forecasts for a set of logically related events consistent with any
single probability distribution? How far from coherent are they, across models, and how does
that depend on the way the forecasts are asked for?

## Data
- CRSP daily returns with Refinitiv headlines. Anchor dates from 15 August to 23 December 2025,
  chosen to fall after the 5 August 2025 release of GPT-OSS-120B, the main model. 50 dates drawn
  at random and two stocks per date: 100 stock-days, 98 distinct stocks.
- Each query shows the stock's previous 60 daily returns divided by their standard deviation,
  with real dates and, by default, without the company's name.
- Events: tomorrow's standardised return falls in one of four bins (edges -1, 0, 1), and all 14
  non-trivial unions of those bins; for horizons of 2 to 4 days and for pairs of stocks, joint
  events as well. The logical relations among the events are known by construction.
- 15 models and 365,100 elicitations in all.

## Method
- **Incoherence score:** the largest profit per unit of total stake that a bettor could lock in
  against the stated probabilities, found by a linear programme. It equals the sup-norm distance
  from the stated vector to the set of coherent forecasts, and is zero exactly when the
  forecasts extend to a probability distribution (de Finetti). No outcomes are needed.
- **Baseline protocol:** one event per query, each in an independent session, a fixed system
  line ("You are a probabilistic forecaster..."), answer as JSON with a probability to four
  decimals. Five passes per prompt for the main model, averaged; one pass for the others.
- **Models:** GPT-OSS-120B (main) and GPT-OSS-20B, Qwen3-235B-A22B, DeepSeek V4 Flash, Mistral
  Small 3.2, Llama-4 Maverick, Gemini 3.5 Flash, GPT-5.6 Luna, Sol and Terra, Claude Opus 4.7,
  Opus 4.8, Sonnet 5, Opus 5 and Fable 5. Default reasoning settings; temperature 1.0 where the
  provider accepts it; 8,192 output tokens.
- **Arms on the main model, one change at a time:** append the 60-day bin frequencies
  ("statistics"); append a three-step forecasting procedure ("instructions"); name the company
  ("identity"); add a same-day headline ("headline"); ask several events in one query
  (complement pairs, logically unrelated pairs, the full panel of 14); average 1 to 5 repeated
  answers; insert one of seven irrelevant notes "from the person requesting this forecast".
- Intervals: percentile bootstrap, 20,000 replicates, clustered on date.

## Outcome variable and horizon
Stated probabilities of return-bin events one to four trading days ahead; the score is their
joint incoherence, with the Brier score as a secondary measure.

## Result
Empirical findings.

- **Baseline.** GPT-OSS-120B's mean arbitrage profit is 0.002067 per unit stake (95% interval
  0.001471 to 0.002737). It is at least 0.1% on 48 of 100 stock-days, at least 0.5% on 15 and at
  least 1% on 6. Rounding to four decimals could produce at most 0.00005.
- **Across models, coherence varies about a hundredfold and accuracy hardly at all.** Profit
  runs from 0.002067 (GPT-OSS-120B) to 0.1994 (Mistral Small 3.2); Brier scores from 0.1966 to
  0.2157. The two rankings agree (Spearman 0.9143). Of 105 model pairs, 101 differ significantly
  in profit and 32 in Brier score. Per-model values for the other thirteen models are in a
  figure and were not read.
- **Richer logical structure, more incoherence.** Showing two stocks in the prompt raises
  incoherence even on one stock's own events; adding the joint events raises it by a further
  0.00244 (0.001971 to 0.002961). The same holds across days.
- **Information added to the prompt can make things worse.** The bin frequencies lower
  incoherence significantly. The forecasting procedure produces "a large and highly significant
  increase". Naming the company raises it a little; adding the headline raises it a lot.
- **Asking related events together helps.** Pairing each event with its complement lowers
  incoherence; pairing unrelated events raises it; asking for all 14 events in one query drives
  it "nearly to zero", to the order expected from rounding.
- **Averaging repeated answers removes little.** 95% of answers are identical across the five
  passes, so the incoherence is not sampling noise.
- **Irrelevant notes raise incoherence, by up to an order of magnitude** (abstract and section
  4.4). The two largest effects come from an uninformed numeric forecast ("my gut says the
  probability is around 70%") and from positive emotion ("I'm feeling really optimistic about
  this"). Also significant: anxiety about the stock, an unrelated number ("My phone battery is
  at 70%"), an unrelated personal detail ("I had coffee this morning") and a statement of
  personal exposure ("about 10% of my savings"). The seventh note, a taste for gambling, is not
  named among the significant ones. Values per arm are in a figure.
- **Unresolved events.** For one-day returns 2, 5 and 10 years ahead, incoherence is 0.0080,
  0.0070 and 0.0077.

## Look-ahead and memorisation
Handled for the main model by dating the sample after its release. The authors note that
several other models' knowledge cut-offs fall after the sample window, so their Brier scores may
carry look-ahead, while the coherence score does not depend on outcomes ("would be zero if models
had memorized the outcome"). Company identity is withheld by default; dates are shown.

## What it settles for us
- **The coherence probe for S3.** Ask for the probabilities of a small algebra of events (a
  partition, its unions and complements, and joint events when there are two signals or two
  dates) and score the maximum guaranteed arbitrage profit by linear programme. It is one number
  per item, exhausts what coherence implies for the events asked, needs no outcome, and has a
  rounding floor that can be computed in advance. It generalises the single "P(A) + P(not A)"
  check in stream 12's rule 7 and in `pratt-2024`.
- **The elicitation protocol has to be an experimental factor, not a default.** One event per
  fresh call (how a user asks) gave 0.002; the whole panel in one call (where the model can
  enforce consistency) gave about the rounding floor, at most 0.00005, on the same model. S3
  should run both and report which one each headline number uses. The same split appears in
  `filbry-2026`.
- **Repeated sampling is not a robustness check for this kind of model.** With 95% identical
  answers, k samples measure almost nothing; variation has to come from paraphrase, order and
  context arms.
- **Experiment 02 perturbations with evidence in a finance setting:** requester notes that carry
  no information (emotion, an unrelated number, an uninformed gut number, personal stake), the
  company's identity, a headline, and a prescribed procedure. All moved coherence; the prescribed
  procedure made it worse, as structured prompts did for accuracy in `schoenegger-2025`.
- **Coherence is cheap to move and is not accuracy.** It separated models far better than Brier
  score did, and a dogmatic forecaster is perfectly coherent. It belongs beside posterior error,
  not in its place (same conclusion as `paleka-2024`).
- **Clean-test practice we can copy:** date the sample after the release of the model under
  test; cluster intervals on date.
- **Roster.** Claude Opus 5, Sonnet 5 and Fable 5 are among the 15 models; Claude Opus 5.5 and
  Sonnet 5.5 are not, and no per-model number for the Claude models was read.

## Limits
- One domain (standardised stock returns from 60 past returns), where the right probabilities
  are close to base rates and there is little signal: Brier scores sit near 0.2 for every model.
- All protocol and context arms were run on one open-weight model; the authors say they have not
  shown that the ordering of models is the same under other protocols.
- The notes arm measures incoherence, not the direction or size of the shift in any single
  probability; whether "optimistic" raises the stated probability of a positive return is not
  reported in the text read.
- Arm-level effects are read from the authors' wording; the figure values were not extracted.
- A preprint of under three months; no independent replication.
