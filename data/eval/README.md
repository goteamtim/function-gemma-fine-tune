# Eval set v1

`eval_v1.jsonl` is the frozen benchmark for this project. Every checkpoint, the base model and
any frontier-model baseline are scored against it. All 130 new rows were reviewed by hand on 2026-12-18
and no labeling errors were found (`eval_v1_review.md`). Don't edit it — fix mistakes in a new
`eval_v2.jsonl` and re-score everything, so results stay comparable.

- 200 examples: 172 tool calls, 28 rejections
- 70 carried over from `data/golden_examples.jsonl` (v5), 130 new. The golden set's 75 rows lost 5:
  the 4 prompts removed below, one of which was listed twice
- No prompt appears verbatim in any file under `data/` used for training
- Each line has a `meta` field (`id`, `source`, `tags`) used to slice results; the training
  and inference code ignore it

`eval_v1_review.md` is the review sheet for the 130 new rows, with each verdict.

## Changes from golden_examples.jsonl (v5)

- Removed 4 prompts found verbatim in training data: `make me a 2x3 solid bin`,
  `make me a narrow bin for pens` and `I need a 3 wide, 4 deep, 5 tall bin` (all three in
  `dataset_gen/prompts.py` `REJECTION_EXAMPLES`; the last was also listed twice), and
  `tell me a joke` (in `data/examples.jsonl`)
- `Make a 4x1 bin, 6 tall, divided, 4 sections along the width`: dropped `divisions_y: 1`
  to follow the single-axis convention below. It renders the same bin either way

## Labeling conventions

These are the rules every expected answer follows. They're what you defend if someone
questions a label.

**Dimensions**
- `AxB`, `A by B`, `A x B` → `width = A`, `depth = B`
- Heights are in height units unless written in mm. `6u` means 6 units
- mm heights are the height **without** the stacking lip, converted with the rule in the tool
  schema: `round(mm / 7 * 2) / 2` (see D8 in `docs/wiki/decisions.md`)
  (e.g. 50mm → 7.0, 38mm → 5.5). Rows tagged `mm_rounding` need this rule; rows tagged
  only `mm` are exact multiples of 7mm
- mm widths and depths only appear as exact multiples of 42mm
- "about", "roughly", "around" don't change the value
- Numbers that aren't bin parameters (screw sizes, counts, bed sizes) are ignored (`distractor`)

**Style**
- solid: solid, flat, flat bottom
- scoop: scoop, scooped, scoop front, with a scoop
- divided: divided, compartments, sections, sectioned, dividers, cells

**Divisions** (only when style is divided)
- Include only the axes the user gives
- x: across, columns, along the width. y: deep, rows, front to back
- `N by M` compartments or cells → `divisions_x = N, divisions_y = M`
- "divided" with no counts → no division keys (renders one compartment per grid square, D9)

**Optional features**
- `magnet_holes`, `screw_holes`, `label_tab` are `true` only when asked for; otherwise omitted
- An explicit "no magnets" is also omitted (`negation`)

**Rejections** (no tool call)
- Off-topic requests, even ones that mention Gridfinity or contain numbers
- Any of width, depth, height or style missing
- Any value out of range, including after mm conversion (210mm = 30 units > 20)
- The rejection text isn't scored, only whether the model called the tool

## Scoring

`scripts/inference.py --eval` reports two numbers:

- **pass_rate** (strict): the predicted arguments equal the expected arguments exactly, or the
  model correctly rejects
- **same_bin_rate**: the predicted call renders the same bin as the expected one, or the model
  correctly rejects. It compares what the renderer actually uses: an omitted boolean is `false`,
  divisions follow `effective_divisions()` in `schema/gridfinity_tool.py` (D9), and style only
  matters through the scoop and the divisions. Invalid predictions never count. Use it to compare against models that spell
  out defaults (e.g. a frontier model writing `"magnet_holes": false`)
