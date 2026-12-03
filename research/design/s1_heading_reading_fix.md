# S1: teaching the student to read the period headings (draft, 2026-12-01)

Status: draft for the owner (choice A of 2026-12-01: draft the fix, do not run it). Nothing here
is pre-registered. It follows EXP-0059's verdict (HF2 not supported) and EXP-0072's readout.
Owner (2026-12-01): run D1 and D2, then pre-register H2 with H1; F3 follows the fix.

## 1. What EXP-0059 found

On flip twins (the current and prior years swapped in the excerpt's column headings, so the
answer reverses) the F2-8k student is right on 37.6% of the twins whose base it answered right,
against 49.3% for the released 0.8B and 78.8% for the 4B (EXP-0050, development v0). It gives
the base's answer again on 82.7% of R1.2's twins, 68.7% of R1.4's and 72.9% of R1.5's. Hold
stability rose (92.3 against 67.9), so the student is stable, but it does not read which column
is which period from the headings.

## 2. Why: column position predicts the period in the training data

A count over the column-heading lines above an excerpt's first figure row (no model; training
and development items read directly, test items counted by a program):

| Items | Current year first | Prior year first | No heading line with both years |
|---|---|---|---|
| Factory pool (EXP-0070), 24,997 | 86.3% | 1.4% (351) | 12.3% |
| Development R v1 base items, 4,240 | 89.2% | 2.7% (114) | 8.1% |
| Test R v1 base items, 16,193 | 89.6% | 1.8% (291, 35 companies) | 8.6% |

Where both years appear in a heading line, the current year is first 98% of the time in the
training pool. A student that takes the first column as the current period is right almost
always, and the chains never had to say otherwise. On EXP-0059's test draw only 21 base items put
the prior year first; F2-8k's accuracy there is 52.4% against 72.9% on current-first items (the
4B 71.4% against 82.6%; P0 42.9% against 51.5%). Twenty-one items are too few to conclude from.

A second explanation is not excluded yet. `swap_years` (EXP-0019) swaps the years only in the
heading lines above the first needed row; text that states the change in words ("research and
development expenses increased 32%") is left as it was, so a flip twin can contradict itself. A
student that trusts the words keeps its answer, and that is not wrong in the same way.

## 3. Diagnostics before any fix

- **D1, no model, counts only (minutes).** Split the test flip twins by whether the base
  excerpt's text outside the table states the needed line's change in words (a direction word
  or a percentage on a line that names the line item), and report P0's and F2-8k's flip rate in
  each part. If F2-8k's flip rate is low where no words state the change, position is the cause.
- **D2, development only (about 30 minutes of MLX, after EXP-0073).** F2-8k and the 4B on the
  development flip twins of R v1. Claude reads 30 F2-8k responses that keep the base's answer
  and classifies what each relies on: the column's position, the words, or something else.

## 4. Fix options

Each option is a new arm trained exactly as F2-8k (same items where possible, 640-token
sequences, one seed), compared with F2-8k.

| Option | What changes | Keeps the flip twins unseen | Cost |
|---|---|---|---|
| H1 Natural prior-first items | All 351 pool items with the prior year first get chains and enter the set | Yes | Chains for about 350 items; small (4% of 8,000), likely too weak alone |
| H2 Chains that name the period | The teacher's instruction asks it to write each figure with its heading's year ("2025: 78,388; 2024: 59,202"); a fifth check keeps a chain only if every figure it uses is written next to the right year | Yes | New chains for the 8,000 items (about 9 to 10 hours), training about 17 |
| H3 Heading-swap augmentation | The flip-twin transform applied to a share of training items whose text states no change in words, gold reversed | No: the twins become a practised perturbation | Chains for the swapped items, training about 17 |
| H4 Synthetic tables | Code-made tables with the column order drawn at random join the general mix | Mostly (a different source, the same skill) | A small generator, no teacher time beyond chains |

Physically reordering columns with their figures is left out: EXP-0019 found it cannot be done
reliably in raw release text.

## 5. How a fix would be judged

- Flip rate and hold stability on test twins, as EXP-0059 (P0, F2-8k and the new arm).
- A natural check that no option practises: R on every prior-first test base item (291 items,
  35 companies; counts only for Claude). The company count is small, so it is descriptive.
- R overall must not fall more than 3 points below F2-8k, and section A and B as EXP-0059.

## 6. Proposal

D1 now (no model). D2 once EXP-0073 has finished. Then H2 with H1 (both keep the twins unseen);
H3 only if H2 fails, with the prior-first items as its held-out check. Rough time: new chains
about 10 hours, training about 17, development and test about 4, so about 1.5 days of the MLX
machine. Together with F3 (if EXP-0073 leaves room) it fits before 2026-12-15 only if run in
sequence without delays.

## 7. Diagnostics run (EXP-0074, 2026-12-01)

- **D1 (counts only).** Of EXP-0059's 818 test flip twins, 9 have a base excerpt whose text states
  a needed line's change in words, and 39 keep a second table's years unswapped below the needed
  rows. Without either, F2-8k still gives the base's answer on 56.2% of the twins whose base it
  answered right (P0 29.0%). The words explanation of §2 does not account for the failure.
- **D2 (development).** On EXP-0059's 233 development flip twins the 4B answers 81.5% right and F2-8k
  39.1%; F2-8k gives the base's answer on 53.0% of the twins whose base it answered right, and on
  those the 4B is right 77.1% of the time, so the twins are answerable from the table. R1.2 shows
  the gap most: 4B 97.8%, F2-8k 11.1%.
- **Reading 30 kept answers** (development twins where F2-8k answered the base right and the
  twin as the base): 21 name no year and take the second column as the prior period ("Revenue rose
  from [second column] to [first column]"); 5 break down on the unusual order (one figure used for
  both periods, a growth of 0, then a default label); 3 name the years correctly but subtract the
  wrong way or mix in the nine-month columns; 1 invents figures. None cites words in the text.
- **The training chains.** Under EXP-0075's check 5 (every quoted needed figure carries its own
  column's year), EXP-0059's kept chains pass on 6% of co-movement items, 4% of faster-or-slower,
  21% of growth and about 90% of margin items. Across templates F2-8k follows flip twins where its
  chains named the years (R1.1 56.5% right, R1.8 66.4%) and not where they did not (R1.2 4.0%,
  R1.3 35.5%) (EXP-0072). This is a correlation across six templates, not a test.
- **Consequence.** H2 (chains that name each figure's year, with check 5) with H1 goes to
  pre-registration as EXP-0076, its factory as EXP-0075. Its third pilot keeps the teacher's
  accuracy (59.2% against 60.9% on the same 200 items) with 140 of 200 items keeping a chain.
