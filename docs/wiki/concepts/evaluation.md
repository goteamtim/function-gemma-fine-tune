# Evaluating a tool-calling model

How this project measures a checkpoint, and the traps that made the early numbers misleading. The eval set itself and its labeling rules are in [`data/eval/README.md`](../../../data/eval/README.md).

## What a "pass" is

For each eval example, [`scripts/inference.py`](../../../scripts/inference.py) prompts the model, parses its tool call (or the lack of one), and compares it to the expected answer. Each result gets one of six labels:

| Label | Meaning |
| --- | --- |
| `exact` | Tool called with exactly the expected arguments |
| `required_match` | width, depth, height and style right; an optional argument differs |
| `wrong_args` | Tool called, but a required argument is wrong |
| `missed_tool_call` | Should have called the tool, didn't |
| `correct_rejection` | Correctly didn't call the tool (off-topic, missing info, out of range) |
| `false_positive` | Called the tool when it shouldn't have |

Two headline numbers come out of these:

- **Strict pass rate** = (`exact` + `correct_rejection`) / total
- **Same-bin rate** = the call renders the same bin as the expected one, or it's a correct rejection ([`_rendered_form`, inference.py:301](../../../scripts/inference.py#L301)). `{"magnet_holes": false}` and an omitted `magnet_holes` build the same bin; strict scoring calls that a miss, same-bin doesn't.

Same-bin is what a user cares about: did they get the bin they asked for? The gap between the two numbers is informative too. synthetic_v4 scores 17.5% strict but 27.0% same-bin because it often adds division counts to solid and scoop bins, where they have no effect.

## Trap 1: a moving eval set

The golden set went from 50 to 75 examples between v4 and v5. The old 50% (hand_e6) and 18.7% (v5) were measured on **different tests**, so comparing them says nothing. Fix: freeze one set (`eval_v1.jsonl`, 200 examples) and re-score every checkpoint on it ([D1](../decisions.md)).

## Trap 2: leakage

If an eval prompt also appears in the training data, the model can just remember the answer. Four golden prompts were in training data. Three came from `REJECTION_EXAMPLES` in `dataset_gen/prompts.py`, which the generator injects into the synthetic data; the fourth, "tell me a joke", was in `examples.jsonl`. They were removed, and every prompt in eval_v1 is checked against every training file.

Similar-looking prompts with **different answers** (`3x3 bin 5 tall scoop` in eval vs `3x1 bin 2.5 tall scoop` in training) aren't leakage. Reading numbers off a familiar template is the skill being tested.

## Trap 3: prompting differently from training

A model should be scored with the same developer message it was trained with. Before October, every checkpoint was scored with a short prompt in `inference.py`, but:

- hand and synthetic v1–v3 were trained with the literal text `system_prompt`. `finetune.py` doesn't substitute the placeholder; only `prepare_dataset.py` does
- v4 and v5 were trained with the long `SYSTEM_PROMPT` (now in `schema/gridfinity_tool.py`)

So every old number measured the model on a prompt it had never seen. `--system-prompt` now selects the matching one ([D3](../decisions.md)).

## Trap 4: scoring different weights than were trained

A QLoRA adapter scored with merged bf16 weights is a different model. See [quantization-and-lora](quantization-and-lora.md). hand_e6 is 50.0% one way and 31.5% the other.

## How sure is a number? Confidence intervals

With 200 examples, a model that's "really" 30% will score anywhere from about 24% to 36% on a given draw of 200 questions. [`scripts/summarize_results.py`](../../../scripts/summarize_results.py#L18) reports a 95% **Wilson interval** for each model. Rule of thumb:

- If two models' intervals overlap a lot, you can't claim either is better. In bf16, hand_e6 (25–38%), synthetic_v3 (24–36%) and synthetic_v5 (23–36%) are a tie
- If they don't overlap, the difference is real. hand_e6 at 50.0% in 4-bit (43–57%) is clearly above every bf16 score

On the old 50-example set, the interval was about ±14 points, so most of the v1 → v5 story there was within noise.

## Read the tags, not just the headline

Each eval example carries tags (`mm`, `divided_counts`, `optional`, `reject`, …). The per-tag table in `results/eval_v1/<precision>/summary.md` shows *what* a model can't do. On eval_v1 every model scores 0–13% on `mm` and on `divided_counts`, which tells you exactly what the next dataset needs.

## Try it

1. Open `results/eval_v1/bf16/summary.md` and find the model with the biggest gap between strict and same-bin. Then find its `required_match` rows in the JSON and see which argument it adds.
2. Pick 10 rows from `data/eval/eval_v1_review.md` and check each expected answer against the conventions in `data/eval/README.md`. That's the review you'd do before defending the set.
3. Compute a Wilson interval by hand for 63/200 (`summarize_results.wilson(63, 200)`), then for 25/50. Notice how much wider the second is.
