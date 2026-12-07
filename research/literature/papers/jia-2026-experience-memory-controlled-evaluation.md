# When Does Experience Memory Help Closed-Loop LLM Driving Agents? A Controlled Evaluation with Resampled Warmup Pools, Token-Matched Fillers, and Audited Baselines

- **Citation:** Yingxin Jia and Xuanyi Li (2026), independent researchers. ACML 2026 per the arXiv
  comments field. arXiv 2610.27714, v1 of 20 October 2026 (the only version listed).
- **Link:** https://arxiv.org/abs/2610.27714 (HTML read: https://arxiv.org/html/2610.27714v1)
- **Stream:** 15c, inference-time learning (S3)
- **Verified against source:** yes, 2026-11-27. arXiv abstract page; arXiv HTML of v1 converted
  to plain text and read directly: abstract, section 1 with Table 1, section 4, section 5.1
  (certificates, pool resampling, filler control, rulebook, model dependence, decision
  frequency), section 5.5, sections 6 and 7. Not read: sections 2 and 3, sections 5.2 to 5.4
  beyond their headings, and the supplementary tables (S-numbered) that the text cites. Figures
  read through captions.

## Question
Papers on LLM agents report that an experience memory (past situations and what worked,
retrieved into the prompt) improves decisions. Is the gain due to what the memory stores, or to
which experiences happened to be in the warm-up pool and to what any extra tokens do to the
prompt?

## Data
- HighwayEnv simulator, kinematic observations, discrete actions, one decision per second.
  Main task: `merge-v0`, 100 evaluation seeds per method, paired across methods. Two constructed
  diagnostics with scripted oracle solutions (40 episodes each), and replays of 54 real cut-in
  events.
- Models through OpenRouter at temperature 0: gpt-4o-mini for every decisive contrast;
  llama-3.3-70b-instruct and mistral-small-3.2-24b elsewhere.
- Not text and not finance. The value for S3 is the experimental design.

## Method
- One frozen planner, scene encoder and prompt skeleton; only the memory system varies.
  Protocol: warm up on 8 seeds with learning on, freeze the memory, evaluate on disjoint seeds.
- **Memory designs:** a flat-text retrieval memory (a port of DiLu, with LLM reflection on
  crashes); a grid-pattern memory; the authors' temporal-graph memory with five variants; a
  retrieval-free *consolidated rulebook*, the same experience distilled once into at most eight
  rules in the style of ExpeL and injected at every decision; a raw history of the last steps.
- **Controls the literature had not used:**
  - the warm-up pool as a random factor: ten disjoint 8-episode pools, an exact sign test over
    pools, a bootstrap over pool-level effects;
  - token-matched irrelevant filler: fixed, explicitly non-advisory text matching the memory's
    prompt footprint (1,037 tokens per decision against 210 for no memory), plus a suite of four
    filler contents and a disclaimer-by-domain factorial;
  - a single 15-token instruction ("drive defensively; when uncertain, prefer SLOWER");
  - scripted non-LLM policies that bound what blanket caution achieves;
  - a metric that prices caution (collision-free and no timeout and speed at least 0.9 of the
    no-memory mean);
  - an audit of how faithfully the baseline systems were re-implemented.
- Exact McNemar tests on paired seeds, Holm-adjusted; hypotheses fixed in advance are marked
  pre-registered.

## Outcome variable and horizon
Collision-free rate per episode on the merge task; the caution-priced composite; success on the
diagnostics.

## Result
Empirical findings, each stated by the authors as a property of this testbed.

- **The headline gain belongs to one pool.** No memory scores 0.510. Under the pool first
  reported, the two retrieval memories score 0.670 and 0.660. Over nine more pools they range
  from 0.110 to 0.370 and from 0.080 to 0.480. Each beats no memory in 1 pool of 10 (sign test
  p = 0.011) and is significantly worse in 5. Pool-averaged effect of adding memory: -0.20
  [-0.29, -0.10] and -0.20 [-0.30, -0.09].
- **More warm-up stabilises the result at zero.** With 40-episode pools no cell differs from no
  memory after correction (0.540 and 0.600 for the flat memory).
- **Irrelevant text of the same length does better than memory.** The token-matched filler
  scores 0.800: above no memory (paired p = 2e-6) and above both memories (p = 0.029 and
  0.024). Four different fillers span 0.59 to 0.80, a spread larger than the claimed memory
  margin of +0.15.
- **A one-line instruction reaches the ceiling.** The 15-token caution line scores 0.980, equal
  to the best distilled rulebook and to the scripted always-slow policy, and above every memory
  (p at most 4e-9). The planner chose the slow action 99.9% of the time.
- **The distilled rulebook looked robust, then was not.** On five pools it scored 0.97 to 0.98.
  On five fresh pools, registered in advance with a falsifier, it scored 0.98, 0.33, 0.03, 0.78
  and 0.23. Its score tracks how cautious the distilled rules happen to be (Spearman 0.89 with
  the early-slow share). Under the caution-priced metric its best cells score 0.00.
- **Lessons and filler do not stack.** The flat memory padded to the matched length fell to
  0.26 to 0.30 on three pools, below either alone.
- **The memory's own novelty did little.** Removing temporal edges, the design's central
  component: 0.550 against 0.660 (p = 0.070, one pool). Removing reflection: 0.475 (p = 0.004).
- **A badly ported baseline flips conclusions.** A subtly crippled port scored 0.375 against
  0.670 for the audited one and produced a false win for the authors' own method.
- **Boundary condition (exploratory, n = 20).** The memory-minus-none margin is +0.40 at one
  decision per two seconds, +0.16 at one per second and -0.30 at three per second.

## Look-ahead and memorisation
Not applicable: a simulator with fixed, released, disjoint warm-up and evaluation seeds. The
relevant leakage is of another kind and is the paper's subject: reporting the best of several
warm-up pools, and crediting the memory for effects of prompt length.

## What it settles for us
- **The control set for every experience arm in S3 (E, F, G, H).** Supported, and directly
  reusable:
  1. resample the development pool the memory is built from (ten disjoint pools here) and test
     at the pool level, because a single pool is one draw;
  2. a token-matched irrelevant filler arm, and more than one filler, because fillers differ
     among themselves by as much as the effect of interest;
  3. a short fixed instruction that states the memory's net disposition, because a 15-token line
     matched the best learned rulebook;
  4. a rule or scripted baseline that bounds what the cheap behaviour achieves;
  5. a metric that cannot be won by the cheap behaviour.
- **Arm G (distilled skills): distillation removes retrieval noise and adds a lottery of its
  own.** Which disposition gets distilled depends on the pool; "robust on five pools" was
  falsified by five more. Supports H4's caution about compression, and requires several
  independent distillations per condition before any claim about a skill.
- **The S3 analogue of "caution" is level and extremity.** Our reading: in forecasting the
  cheap behaviour a memory can induce is a shift of all probabilities towards the base rate or
  towards 0.5, which improves Brier when the model is overconfident. A fixed one-line
  instruction ("shrink towards the base rate") and a recalibration fitted in code are the
  matching controls, and resolution or excess loss over the known posterior is the metric that
  shrinkage alone cannot win.
- **Contradicts** any plan to compare memory designs on one development pool.

## Limits
- One simulator, one weak model (gpt-4o-mini) for the decisive contrasts, pools of 8 to 40
  episodes; the authors call it a weak-planner regime and do not claim generality.
- Ten pools fix the sign of the average effect, not its size.
- Filler mechanisms (length, position, style, salience) are only partly separated.
- Conclusions about the baseline systems concern the authors' ports, not the published systems.
- A driving-control task; transfer to probability forecasts is our inference.
