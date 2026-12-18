# Gridfinity bins from plain English, with a 270M model

A fine-tuned [FunctionGemma 270M](https://huggingface.co/google/functiongemma-270m-it) that turns requests for [Gridfinity](https://github.com/kennetek/gridfinity-rebuilt-openscad) storage bins into tool calls, and refuses the ones it shouldn't build. The call renders a printable bin with OpenSCAD.

> "I need a 3x2 bin about 35mm tall for resistors, divided into 3 across and 2 deep, with a label tab"

```
generate_gridfinity_bin(width=3, depth=2, height=5, style="divided", divisions_x=3, divisions_y=2, label_tab=true)
```

![The bin rendered from the model's call: 3x2 grid units, 6 compartments, label tabs](docs/images/example_bin.png)

*Actual model output for the request above (35 mm converts to 5 height units), rendered with `scripts/validate.py`.*

- **12% → 87.5%** on a frozen, hand-reviewed 200-request benchmark, matching llama3.1:8b (86.5%) at a ninth of its size and faster. Runs on a CPU.
- **Distilled from a 12B teacher.** gemma4:12b labeled 3,152 training requests; that beat hand-written and generated labels on the same requests by 6 points (81.5% → 87.5%, paired test p = 0.029).
- **Measured, not assumed:** confidence intervals, off-the-shelf baselines, known failure modes, and a log of every decision and run ([docs/](docs/)).

Model on Hugging Face: [goteamtim/functiongemma-270m-gridfinity](https://huggingface.co/goteamtim/functiongemma-270m-gridfinity)

## Quickstart

```bash
git clone https://github.com/goteamtim/function-gemma-fine-tune && cd function-gemma-fine-tune
uv venv .venv --python 3.12 && uv pip install --python .venv torch transformers
.venv/bin/python scripts/inference.py --model goteamtim/functiongemma-270m-gridfinity --prompt "2x3 bin, 4 tall, scooped"
```

Leave out `--prompt` to type requests interactively. A GPU is used if there is one; on a CPU a request takes a few seconds. Rendering the bin needs OpenSCAD and the gridfinity library (see [Rendering dependencies](#rendering-dependencies)).

## Results

Scored on the frozen benchmark `data/eval/eval_v1.jsonl` (200 examples). Fine-tuned models run in bf16; full tables are in `results/eval_v1/bf16/summary.md`.

| model | weights | same bin | 95% CI | height acc | latency |
|---|---|---|---|---|---|
| FunctionGemma 270M, untuned | 536 MB | 12.0% | 8%–17% | 34% | 808 ms |
| v6_mixed (hand + synthetic labels) | 536 MB | 81.5% | 76%–86% | 96% | 792 ms |
| **distill_v1 (distilled from gemma4:12b)** | **536 MB** | **87.5%** | **82%–91%** | **99%** | **753 ms** |
| llama3.1:8b, no fine-tune (Ollama, Q4) | 4.9 GB | 86.5% | 81%–91% | 99% | 1,184 ms |
| gemma4:12b, no fine-tune (Ollama, Q4) | 7.6 GB | 97.0% | 94%–99% | 100% | 9,720 ms |

"Same bin" means the call renders the same bin as the expected one. Latency is per request on an RTX 3060. Baselines: `scripts/baseline_ollama.py`, results in `results/eval_v1/ollama/`. Every run is in `docs/experiments.md`, and the reasoning behind each choice in `docs/decisions.md`.

## Known limitations

- **The benchmark was AI-drafted, then reviewed by hand.** 130 of the 200 eval rows were drafted with Claude; all 130 were checked by hand against the labeling rules (`data/eval/eval_v1_review.md`) and no errors were found. One reviewer, though, and the set is narrow: short English requests for one tool.
- **One eval set, one seed.** 200 rows put about ±5 points on each score. Every configuration was trained once (seed 42). distill_v1's gain over v6_mixed holds on a paired test (19 rows fixed vs 7 broken, McNemar p = 0.029), but from a single run each.
- **Same-bin overstates division handling.** In 15 of the 23 `divided_counts` rows, the requested counts equal the default (one compartment per grid square), so a model that never writes counts still passes them. Strict pass rate catches this; eval_v2 should fix it.
- **Latency isn't like-for-like.** The fine-tuned models run in bf16 through transformers; the baselines run 4-bit through Ollama (llama.cpp). All on one RTX 3060.
- **Known failure modes of distill_v1** (25 of 200 missed): it builds out-of-range bins instead of refusing (8, e.g. "15x3"), refuses some clear terse requests (7, e.g. "4X4 BIN 2 TALL SOLID"), invents a missing size (2, "a scoop bin, 5 tall" → 5x1), takes distractor numbers as sizes ("5 drawers" → width 5), and drops one-axis division counts.
- **The teacher isn't perfect.** gemma4:12b agreed with 92% of the v6 labels (which are correct by construction); some of the rest were the v6 labels' own errors. Only 3,179 of the 5,320 candidate requests were labeled.
- **`--max_seq_len 512` isn't the limit that applies.** Every training example is 618–708 tokens, and `finetune.py` passes the setting under trl's old name, so it isn't applied. Left as is to keep the pinned stack reproducing old runs (D11).

## Layout

```
schema/gridfinity_tool.py   tool schema + SYSTEM_PROMPT, the single source of truth
data/eval/                  frozen benchmark (eval_v1.jsonl); see data/eval/README.md
data/                       hand-written examples, synthetic sets, train/val splits; see data/README.md
dataset_gen/                synthetic data generator (sampler, LLM prompts, validator); distill.py labels requests with a teacher model
scripts/
  prepare_dataset.py        inject SYSTEM_PROMPT, split train/val
  finetune.py               training (LoRA / full fine-tune via Unsloth)
  inference.py              interactive inference and eval scoring
  validate.py               render a tool call with OpenSCAD to check it makes a bin
  rescore_eval_v1.sh        score every checkpoint on the frozen eval
  summarize_results.py      results JSON -> markdown tables
results/eval_v1/            committed eval results
docs/                       decisions.md (D1–D15) and experiments.md (every run and its numbers)
tests/                      pytest suite
```

Gitignored, local only: `output/` (checkpoints), `runs/` (logs), `tools/`, `gridfinity-rebuilt-openscad/`, `unsloth_compiled_cache/`, `.venv*`.

## Setup

Two virtualenvs, both built with `uv`:

- `.venv` for inference, eval and tests.
- `.venv-april` for **training**, pinned in `requirements-train.txt` (decision D11). Newer unsloth/PEFT/torch diverge on the same data.

```bash
uv venv .venv --python 3.12 && uv pip install --python .venv -r requirements.txt   # unpinned; install torch for your CUDA first
uv venv .venv-april --python 3.12 && uv pip install --python .venv-april -r requirements-train.txt
```

### Rendering dependencies

`scripts/validate.py` renders bins with two external pieces, neither of which is tracked in this repo:

1. **The gridfinity library**, v2.0.0, cloned into the repo root (or point `$GRIDFINITY_REPO` at it):
   ```bash
   git clone --branch 2.0.0 https://github.com/kennetek/gridfinity-rebuilt-openscad
   ```
2. **A recent OpenSCAD.** Put a snapshot AppImage from https://files.openscad.org/snapshots/ at `tools/OpenSCAD.AppImage` (or set `$OPENSCAD`). The system's OpenSCAD 2021.01 can't parse gridfinity-rebuilt v2.0.0, so `apt install openscad` isn't enough.

## Usage

Run from the repo root.

```bash
# Try a prompt
.venv/bin/python scripts/inference.py --model output/<checkpoint> --prompt "2x3 bin, 4 tall, scooped"

# Score one model on the frozen eval
.venv/bin/python scripts/inference.py --model output/<checkpoint> \
  --eval data/eval/eval_v1.jsonl --system-prompt <canonical|placeholder> --precision <bf16|4bit>

# Score every checkpoint, then summarize
scripts/rescore_eval_v1.sh bf16
.venv/bin/python scripts/summarize_results.py results/eval_v1/bf16

# Render a tool call, or a whole dataset
.venv/bin/python scripts/validate.py --args '{"width":2,"depth":1,"height":3,"style":"scoop"}'
.venv/bin/python scripts/validate.py --dataset data/val.jsonl

# Tests
.venv/bin/python -m pytest tests/
```

Score each model with the `--system-prompt` and `--precision` it was trained with (decision D3); otherwise the numbers aren't comparable.

### Training

Use the training venv, and unload Ollama models first (`ollama ps`, then `ollama stop <model>`). Ollama holds a model on the GPU for 5 minutes after use, and a full fine-tune ran out of memory next to llama3.1:8b.

The best model, distill_v1: label requests with the teacher, turn its answers into training data, then train every weight.

```bash
.venv/bin/python dataset_gen/distill.py label     # resumable; ~10 GPU hours for 3,179 requests
.venv/bin/python dataset_gen/distill.py build     # -> data/distill/distilled.jsonl
.venv/bin/python scripts/prepare_dataset.py data/distill/distilled.jsonl data/distill/train --val_split 0

.venv-april/bin/python scripts/finetune.py \
  --data data/distill/train/train.jsonl --output output/distill_v1 \
  --full --lr 5e-5 --epochs 6 --precision bf16 --seed 42
```

`finetune.py --help` lists the rest (`--precision bf16|4bit`, `--full` for a full fine-tune, `--lr`, ...). Never pick checkpoints using the eval set (D10).

## Data format

Raw data is JSONL, one `messages` array per line. Three shapes:

- **Tool call:** assistant message with `tool_calls` for `generate_gridfinity_bin`.
- **Rejection:** assistant plain-text reply when required parameters are missing ("make me a bin").
- **Out of scope:** assistant plain-text reply for a non-bin request ("what time is it").

```json
{"messages": [
  {"role": "developer", "content": "system_prompt"},
  {"role": "user", "content": "2x3 bin, 4 tall, scooped"},
  {"role": "assistant", "content": null, "tool_calls": [{"type": "function", "function": {
    "name": "generate_gridfinity_bin",
    "arguments": {"width": 2, "depth": 3, "height": 4, "style": "scoop"}}}]}
]}
```

`prepare_dataset.py` replaces the `system_prompt` placeholder with `SYSTEM_PROMPT` from the schema file.

## Tool parameters

Defined in `schema/gridfinity_tool.py`; that file wins if this table drifts.

| Param | Type | Required | Notes |
|---|---|---|---|
| width | int, 1–10 | yes | Grid units (1 unit = 42mm) |
| depth | int, 1–10 | yes | Grid units |
| height | number, 1–20 | yes | Height units (1 unit = 7mm), halves allowed. From mm: `round(mm / 7 * 2) / 2` |
| style | string | yes | `solid`, `scoop` or `divided` |
| divisions_x | int, 1–8 | no | Only used when style is `divided` |
| divisions_y | int, 1–8 | no | Only used when style is `divided` |
| magnet_holes | bool | no | |
| screw_holes | bool | no | |
| label_tab | bool | no | |

The labeling conventions (mm heights, divided with no counts, and so on) are in `data/eval/README.md` and `docs/decisions.md`.

## Decisions and experiments

`docs/decisions.md` records each decision (D1–D15): what was chosen, why, what was rejected, and what would change it. `docs/experiments.md` has every training run with its data, settings and scores, including the ones that didn't work.

## License

Code: MIT (`LICENSE`). The model weights are a derivative of Gemma and are provided under and subject to the [Gemma Terms of Use](https://ai.google.dev/gemma/terms).
