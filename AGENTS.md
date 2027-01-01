# narrative-lab: house rules

One file, so Claude and any other coding agent read the same thing. `CLAUDE.md` points here.

## 1. Start of every session

Read [`research/registry/01_roadmap.md`](research/registry/01_roadmap.md). It says which phase is
open, which work packages are in flight, and which decisions are waiting on the owner.

## 2. Where things live

| What | Where |
|---|---|
| The owner's proposal, one file per version | `docs/proposal/` |
| Plans as the owner approved them, verbatim | `docs/plans/` |
| Roadmap, methodology, experiments, graveyard, feature evidence, changelog | `research/registry/` |
| Paper notes, evidence matrix, gap analysis | `research/literature/` |
| Data audit, feasibility numbers, labelling codebook, research design | `research/design/` |
| Hash manifests of sealed forecasts | `research/ledger/` |
| Reports of finished studies: findings and how to reproduce them | `reports/<study>/` |
| Experiment scripts (`sN_eNNN_*.py`; before 2027 `expNNNN_*.py`), frozen once run | `research/experiments/` |
| Experiment numbers: `S<sub-study>-E<three digits>`, such as `S1-E001`, with the old `EXP-NNNN` as aliases | `research/registry/experiment_ids.md` |
| Corpus, gold labels, sealed forecast contents, run outputs, adapters | `/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/`, outside git, created on first use |
| Model checkpoints | `/Volumes/Seagate Backup Plus Drive/DATA/huggingface`, shared with `learning_ai` |

## 3. Standing rules

The reasoning behind the research rules is in
[`research/registry/00_master_methodology.md`](research/registry/00_master_methodology.md).

### Research validity

1. **One clock.** A document exists for this research from its SEC EDGAR acceptance timestamp and
   not before. Every index, retrieval step and tool filters on it. Fundamentals are used as first
   filed, never as restated.
2. **Clean tests only.** Test documents are dated after the knowledge cutoff of every model on the
   evaluation roster (after 2026-06-30 as of this writing). Training and development data are
   earlier and come from different companies. Masking is not used: it removes the numbers that
   are the label, and ResearchOS showed that large caps stay identifiable after it. Sub-study S2
   studies masking as its subject (the re-test of GY-0000); a result on masked pre-cutoff text is
   never labelled clean.
3. **Every result carries a contamination label**: clean, bounded, contaminated or prospective.
4. **Pre-register, then look.** A hypothesis gets a `PRE-REGISTRATION` entry in
   `experiment_registry.md`, committed before any outcome data is touched. The verdict cites that
   commit. A refutation is a result. A local commit is not an independent time stamp:
   registrations and sealed manifests are pushed to the public `origin` before the run or the
   reveal. GitHub's record of the push, not the commit date, is the time stamp. Whether sealed
   manifests also get a second, external stamp is still open (roadmap decision 4).
5. **The test set is opened once per frozen configuration.** Development happens on the
   development set, with the same number of evaluations for every method being compared.
6. **No model on the evaluation roster touches gold test labels**, as annotator or as
   pre-annotator. Tuples are entered by the owner; revision labels are computed by rule and
   checked by the owner. A rule-based parser may propose tuples.
7. **Evaluated models get no web access.** Their inputs come only from the frozen corpus. The
   commercial models (Claude Opus 5.5 and Sonnet 5.5) are called only through the no-tool agent
   definitions in `.claude/agents/roster-claude-*.md`, as fresh subagents (never forks), one item per
   call, with no gold labels in the message; the experiment script logs every raw output.
   Sub-study S2's attacker and recall probe, which must answer from memory, use the separate
   no-tool definitions `s2-recall-claude-*.md` (methodology §2). For S2, the same definitions may
   also be run headless from a script, one fresh process per item
   (`claude -p --agent <definition> --tools ""`), which offers the model no tool at all and keeps
   the items out of the session (changelog, 2026-11-21). Sub-study S3 calls Claude Opus 5.5 the
   same headless way and with no API key, through the roster definition and an effort-low
   variant that differs from it in the effort line only (`roster-claude-opus-5-5-low.md`)
   (owner, 2026-11-29; changelog). In a headless call that line does not set effort: S3 names
   it on the command line (`--effort`), and a call without the flag runs at the CLI's default
   (EXP-0085). WP5's sealed forecasts (EXP-0001) call Claude Opus 5.5 the same headless way,
   through the roster definition, with the effort named (owner, 2026-12-08; changelog).
8. **Simple baselines first.** A rule-based baseline sets the bar before any model result is read.
9. **Every number is traceable** to a script and a run record: the command, the model repo and
   revision or the commercial model ID, and the date. Keep the raw request and response of every
   model call.
10. **Say what kind of claim it is**: verified fact, empirical finding, convention, hypothesis,
    open question or judgement.
11. **Check citations against the source.** No paper is cited from memory.

### Repository

12. **Nothing licensed, gold or secret goes into git.** That covers third-party text such as
    transcripts and vendor data, gold test labels, the contents of sealed forecasts, API keys and
    contact strings. Hash manifests are fine.
13. **The repo is public and is the programme's record.** The owner confirmed this on 2026-11-15,
    and `main` is pushed to `origin`. Everything committed is published, so check rule 12 before
    every commit. Push only when the owner asks. Every finished study gets a report under
    `reports/<study>/`, with its findings and instructions to reproduce them, as
    `reports/README.md` sets out.
14. **Commit only when the owner asks.** Experiment scripts are frozen once run: fix forward in a
    new numbered script.
15. **English by default** for documents, comments and commit messages. The owner's own Chinese
    text is kept verbatim, with its date.

### This machine

16. **One MLX job at a time.** On this 32 GB Mac two concurrent jobs end in `[METAL] Insufficient
    Memory` or a silent `Killed: 9`. Queue long runs as resumable background jobs. Read
    `learning_ai/CLAUDE.md` and `learning_ai/docs/FINANCE_MODEL_SELECTION.md` before running one.
17. **Download no model and pull no data set without the owner's say-so.** SEC EDGAR requests need
    the contact string the owner chooses. It is read from an environment variable and never
    written into the repo.
18. **Change no system setting.**
19. **At most three research agents in parallel.** Eight at once exhausted the usage allowance
    on 2026-11-12.

## 4. Environment

- Anything that runs a model uses the conda env `py313` (Python 3.13, arm64, `mlx_lm` 0.32.2)
  until the project gets its own environment in Phase I:
  `conda run --no-capture-output -n py313 python ...`. Never a bare `python3`, which is a
  different interpreter on this machine.
- SEC EDGAR access uses `edgartools`, pinned in `requirements-nlab.txt`, in its own conda env
  `nlab`, so that `py313` stays as `learning_ai` set it up:
  `conda run --no-capture-output -n nlab python ...`. Recreate it with
  `conda create -n nlab -c conda-forge python=3.13 pip -y` and
  `conda run -n nlab python -m pip install -r requirements-nlab.txt`.
- The contact string SEC requires is read from the `EDGAR_IDENTITY` environment variable and is
  never written into the repo. It is set as a conda env variable of `nlab`
  (`conda env config vars list -n nlab`), so `conda run -n nlab` picks it up. Set `EDGAR_LOCAL_DATA_DIR` to
  `/Volumes/Seagate Backup Plus Drive/DATA/narrative_lab/edgar` so nothing the library caches
  lands on the internal disk.
- Checkpoints already on the external drive: `mlx-community/Qwen3.5-4B-MLX-4bit`,
  `mlx-community/Qwen3.5-9B-MLX-4bit`, `mlx-community/gemma-4-12B-it-4bit`, `DianJin/DianJin-R1-7B`
  (4-bit, quantised locally), `mlx-community/gpt-oss-20b-MXFP4-Q8`.
- If the external drive is not mounted, stop and say so. Do not fall back to the internal disk.

## 5. Code to reuse before writing new

| Need | Where |
|---|---|
| Model loading and memory budget | `../learning_ai/learnai/openweights.py` |
| Batched generation, prefill cache, token log-probabilities, activation recording | `../learning_ai/learnai/weightedit.py` |
| Run-record format and resumable queue | `../learning_ai/tools/finance_model_select.py` |
| Brier score, calibration table, log loss | `../Foundry/tools/tools/stats.py` |
| Event return, abnormal return, max drawdown | `../Foundry/tools/tools/returns.py` |
| Paired comparison and bootstrap interval | `../Foundry/ResearchOS/researchos/compare.py` (resamples cases; panels need clustering by company and quarter) |
| Seal-then-reveal layout on disk | `../Foundry/ResearchOS/researchos/cases.py` |
| Structured output and prompt caching for the commercial model | `../Foundry/ResearchOS/researchos/llm.py` |

Whether these become dependencies or are copied in is decided in the research design (work
package 6). Do not modify the sibling repos from here.
