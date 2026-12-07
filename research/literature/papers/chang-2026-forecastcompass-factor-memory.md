# ForecastCompass: Guiding Agentic Forecasting with Adaptive Factor Memory

- **Citation:** Yurui Chang, Yongkang Du, Yuanpu Cao, Jinghui Chen and Lu Lin (2026). NeurIPS 2026
  per the arXiv comments field. arXiv 2605.30858; v1 of 29 May 2026, v2 of 5 November 2026.
  Version read: v2.
- **Link:** https://arxiv.org/abs/2605.30858 (HTML read: https://arxiv.org/html/2605.30858v2)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page for authors, dates and venue;
  arXiv HTML of v2 converted to plain text and read directly: abstract, sections 1 to 4, and
  appendices A.1, A.2, B.1, B.2, B.4 to B.10, the first memory example of D.1, and F. Not read:
  sections 5 and 6, appendices B.3 (weekly ECE table), C, D.2 and E, and the checklist. Figures
  were read through their captions only, so the transfer results (Figures 3 and 6) carry no
  numbers here.

## Question
Can an agent that forecasts real-world questions get better by keeping a memory built from its
own resolved forecasts, with no weight update? Which form of memory works: stored cases, written
reflections, or a distilled, category-keyed list of predictive factors and calibration rules?

## Data
- Prophet Arena and FutureX, two live forecasting benchmarks with multi-outcome questions
  (sports, technology, finance and others). For each, "the latest five weeks": week 0 builds the
  memory, weeks 1 to 4 are evaluated. Six further FutureX weeks (W5 to W10) for one model.
- The number of questions per week is not stated in the sections read.
- Agents search the web; the search window is cut at one week before each question's resolution
  time.
- Models: GPT-5-mini (medium reasoning effort, top_p 0.7) and Gemini-2.5-Flash. The same model
  forecasts and writes the memory, except in a cross-model transfer test.

## Method
- **Memory.** A taxonomy of categories and subcategories, grown as new question types appear.
  Each subcategory holds a *factor memory* (named predictive factors, what to check, typical
  failure modes, the usual effect on the probability) and a *reasoning memory* (calibration and
  probability-update rules). A new question is routed to a subcategory and gets that memory in
  its prompt.
- **Learning signal.** After a question resolves, the agent is given post-resolution evidence
  and writes a *retrospective trajectory* explaining what would have supported the realised
  outcome. The original and retrospective trajectories are contrasted; the differences become
  revision suggestions; suggestions are aggregated per batch and applied. The aggregation prompt
  keeps only signals "supported by at least two events in the batch". This
  diagnose-aggregate-revise step is repeated for N epochs (3 on Prophet Arena, 2 on FutureX).
- **Baselines, all on the same factor-first forecasting prompt.** Base (no memory); Base (Retro),
  a non-deployable reference that sees post-resolution evidence; FoCo (Static), the week-0
  memory never updated; Reflexion (a reflection written from the trajectory, the forecast and
  the outcome, retrieved later); Mem0 and A-Mem (stored cases with outcomes, retrieved by
  similarity); Graphiti (a graph of extracted facts); Reflexion plus the retrospective
  trajectory.
- **Statistics.** Bootstrap over questions (10,000 resamples) and a paired bootstrap of each
  method's difference from Base.

## Outcome variable and horizon
Multi-class Brier score, the sum over a question's outcomes of the squared error, and top-label
expected calibration error. Lower is better. This Brier is not on the scale of the binary Brier
used in stream 12: for a two-outcome question it is twice as large (our arithmetic). Horizon: at
least one week between the last admissible evidence and resolution.

## Result
Empirical findings unless marked.

- **Average Brier, weeks 1 to 4 (Table 1).**

  | | GPT-5-mini, Prophet Arena | GPT-5-mini, FutureX | Gemini-2.5-Flash, Prophet Arena | Gemini-2.5-Flash, FutureX |
  |---|---|---|---|---|
  | Base | 0.150 | 0.241 | 0.202 | 0.266 |
  | Mem0 | 0.149 | 0.197 | 0.208 | 0.272 |
  | Reflexion | 0.150 | 0.203 | 0.196 | 0.252 |
  | A-Mem | 0.109 | 0.194 | 0.204 | 0.269 |
  | Graphiti | 0.134 | 0.218 | 0.215 | 0.275 |
  | FoCo (Static) | 0.083 | 0.203 | 0.134 | 0.243 |
  | FoCo | 0.075 | 0.187 | 0.118 | 0.216 |

- **Paired bootstrap against Base (Table 8, pooled over questions; the caption does not name
  the model).** FoCo: -0.0263 [-0.0443, -0.0020] on FutureX and -0.0756 [-0.0923, -0.0560] on
  Prophet Arena. The generic memories are not distinguishable from no memory: on FutureX Mem0
  -0.020 (p = 0.457), Reflexion -0.019 (p = 0.194), A-Mem -0.015 (p = 0.592), Graphiti +0.006
  (p = 0.759); on Prophet Arena Mem0 +0.011 (p = 0.331), Reflexion +0.000 (p = 0.963), Graphiti
  -0.008 (p = 0.599). The exception is A-Mem on Prophet Arena, -0.037 [-0.060, -0.010].
- **Most of the gain is in the week-0 memory.** FoCo (Static) already reaches 0.083 of FoCo's
  0.075 on Prophet Arena with GPT-5-mini (Base 0.150), and the two are identical in week 1
  (0.064). Weekly revision adds 0.008 there and 0.016 on FutureX.
- **Six more FutureX weeks, GPT-5-mini (Table 4).** Base 0.227, Reflexion 0.220, FoCo 0.196;
  ECE 0.218, 0.188 and 0.161.
- **Components (Table 3, FutureX, GPT-5-mini).** Base 0.241; without factor memory 0.207;
  without reasoning memory 0.205; full 0.187.
- **Sensitivity to the number of revision epochs (Table 11).** Week-1 Brier with 1, 2, 3 and 4
  epochs: FutureX 0.254, 0.221, 0.270, 0.308 (Base 0.310); Prophet Arena 0.135, 0.114, 0.064,
  0.087 (Base 0.130). So the week-1 gain over Base runs from 0.002 to 0.089 on FutureX and from
  -0.005 to 0.066 on Prophet Arena, depending only on this setting. The epoch count was chosen
  on week 1, and week 1 is inside the reported averages.
- **Validating edits on recent data did not work (Table 12).** A held-out 20% of FutureX week 4
  prefers 1 epoch (0.142 against 0.168 and 0.183), but week 5 is best with 2 epochs (0.209
  against 0.240 and 0.232). The authors read this as week-to-week shifts in topic mix.
- **Post-resolution evidence helps a little on its own.** Reflexion with the retrospective
  trajectory: 0.150 to 0.138 on Prophet Arena, 0.203 to 0.198 on FutureX.
- **Cost.** Output tokens per forecast: Base 3,997, Reflexion 3,757, FoCo 4,265. Input tokens
  and the cost of building the memory are not reported in the sections read.
- **What the memory says (Appendix D.1, sports match winner).** Among its rules: "use
  vig-removed market probabilities as the default prior", move away from the market only with
  independent corroborated evidence, never output exactly 0 or 1, keep base rates as the prior
  absent strong evidence.
- **Authors' claim (not shown with numbers in the text read).** The memory transfers across
  weeks and from one backbone model to the other.

## Look-ahead and memorisation
Chronological protocol: memory is built only from questions already resolved and used only on
later questions; search is cut one week before resolution; no baseline sees post-resolution
information about the question being forecast. The retrospective trajectories do use
post-resolution evidence, by design, and the authors rely on aggregation and an LLM-judged
"generalisability" score to argue that event-specific facts do not enter memory. Whether the
questions postdate the models' training cutoffs is not discussed in the sections read. Leakage
through search (pages edited after the event) is not tested.

## What it settles for us
- **A study with noisy outcome feedback exists, and its honest effect is small.** This is the
  closest published design to S3's loop (forecast, outcome, reflection, memory update, new
  forecast) on real questions. With intervals, the gain is -0.026 [-0.044, -0.002] on FutureX
  on a sum-form Brier, and stored cases or free reflections gain nothing reliable. Supports a
  low prior for arms E, F and H; contradicts nothing in the brief; H3 stays open.
- **Distilled, category-keyed rules beat raw cases here (H4, arm G against E and H).** But the
  static memory carries most of it, which looks like one-off transfer of base-rate and anchoring
  rules for recurring question types, not continued learning. Our reading: an instruction arm
  holding the same rules (for example "start from the market or base rate") is the missing
  control, and S3 must include it.
- **Fragility is a result in itself.** The gain flips with one hyperparameter (epochs) and
  recent-data validation picked the wrong setting. S3 needs development pools resampled as a
  random factor and a frozen configuration before the holdout is opened.
- **Controls absent, to add in S3:** token-matched filler; prompt scaffold with empty memory;
  outcomes shuffled across cases; a statistical baseline fitted on the same resolved cases;
  compute spent on building memory.
- **Reusable:** the retrospective-contrast signal (compare the forecast-time reasoning with
  reasoning done after the outcome), the "at least two events" filter, the paired bootstrap
  against the no-memory arm, and the week-ahead search cutoff.

## Limits
- Number of questions per week not found; two mid-size models; five weeks (ten for one cell).
- The paired-bootstrap table does not say which model it is for, and its Base values (0.2253,
  0.1432) differ from Table 1's, so the two tables are pooled differently.
- No arm separates memory content from prompt length, and no arm gives the same rules as a
  fixed instruction.
- Authors' own limitation: stored memories are hard to interpret and verify.
- Multi-outcome benchmark questions with web search; nothing here is a controlled test against
  a known posterior.
