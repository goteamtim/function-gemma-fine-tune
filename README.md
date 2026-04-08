# gridfinity-ft

Fine-tuning FunctionGemma ( https://huggingface.co/google/functiongemma-270m-it ) for Gridfinity bin generation via tool calling.

## Setup

```bash
pip install unsloth datasets trl transformers
pip install torch --index-url https://download.pytorch.org/whl/cu121
sudo apt install openscad   # for validation

export GRIDFINITY_REPO=/path/to/gridfinity-rebuilt-openscad
```

## Structure

```
gridfinity-ft/
├── data/
│   ├── examples.jsonl      # seed examples (edit/expand this)
│   ├── train.jsonl         # generated after split
│   └── val.jsonl           # held-out eval set
├── schema/
│   └── gridfinity_tool.py  # single source of truth for the tool schema
├── scripts/
│   ├── prepare_dataset.py  # clean seed data, inject system prompt, split train/val
│   ├── finetune.py         # QLoRA training via Unsloth
│   └── validate.py         # OpenSCAD CLI validation + dataset scoring
└── output/                 # saved model checkpoints
```

## Preparing the Dataset

Edit the `SYSTEM_PROMPT` constant at the top of `scripts/prepare_dataset.py`,
then run:

```bash
python scripts/prepare_dataset.py
```

This strips comments from `data/examples.jsonl`, injects the system prompt into
every example that contains the placeholder string, and writes an 80/20 split to
`data/train.jsonl` and `data/val.jsonl`.

To override defaults:

```bash
python scripts/prepare_dataset.py data/examples.jsonl data/ --val_split 0.1 --seed 7
```

## Training

```bash
python scripts/finetune.py \
  --data data/train.jsonl \
  --val_data data/val.jsonl \
  --output output/gridfinity-finetune-v1 \
  --epochs 3 \
  --lora_rank 16
```

## Validation

```bash
# Score an entire dataset
python scripts/validate.py --dataset data/val.jsonl

# Validate a single tool call inline
python scripts/validate.py --args '{"width":2,"depth":1,"height":3,"style":"scoop"}'
```

---

## Writing Training Examples

All examples live in `data/examples.jsonl` — one JSON object per line.

### Format

Every example is a `messages` array with three possible shapes:

**1. Happy path — tool call produced**
```json
{
  "messages": [
    {"role": "system", "content": "You are a Gridfinity bin generator..."},
    {"role": "user",   "content": "2x3 bin, 4 tall, scooped"},
    {"role": "assistant", "content": null, "tool_calls": [{
      "type": "function",
      "function": {
        "name": "generate_gridfinity_bin",
        "arguments": {"width": 2, "depth": 3, "height": 4, "style": "scoop"}
      }
    }]}
  ]
}
```

**2. Rejection — missing required params**
```json
{
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user",   "content": "make me a bin"},
    {"role": "assistant", "content": "I need width, depth, height, and style. Example: '2 wide, 1 deep, 3 units tall, scooped'."}
  ]
}
```

**3. Out of scope — not a bin request**
```json
{
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user",   "content": "what time is it"},
    {"role": "assistant", "content": "I can only generate Gridfinity bins. Please describe the bin you'd like."}
  ]
}
```

---

## Parameter Reference

| Param        | Type    | Required | Notes                                    |
|--------------|---------|----------|------------------------------------------|
| width        | int     | yes      | Grid units (1 unit = 42mm)               |
| depth        | int     | yes      | Grid units                               |
| height       | float   | yes      | Height units (1 unit = 7mm). 3–6 typical |
| style        | string  | yes      | "solid", "scoop", or "divided"           |
| divisions_x  | int     | no       | Only meaningful when style="divided"     |
| divisions_y  | int     | no       | Only meaningful when style="divided"     |
| magnet_holes | bool    | no       | For baseplate attachment                 |
| screw_holes  | bool    | no       | For baseplate attachment                 |
| label_tab    | bool    | no       | Front label                              |

---

## What to Write: Coverage Checklist

Work through this when writing examples by hand. Aim for 3–5 examples per row.

### Style coverage
- [X] solid — various sizes
- [X] scoop — various sizes
- [X] divided — with explicit division counts
- [X] divided — without division counts (model should default to 2x2 or similar)

### Language variation (same output, different phrasing)
- [X] "2 wide" / "two units wide" / "84mm wide" / "fits two 42mm slots"
- [X] "3 tall" / "three height units" / "about 21mm tall" / "short"
- [X] "scooped" / "with a scoop" / "easy grab" / "angled bottom"
- [X] "divided" / "with compartments" / "split into sections"

### Unit conversion (mm → grid units)
- [X] Exact: 84mm → 2, 126mm → 3, 168mm → 4
- [X] Round up: 90mm → 2 or 3 (document your rounding convention in schema)
- [X] Approximate: "about 10cm wide" → 2

### Optional params
- [X] magnet_holes alone
- [X] screw_holes alone
- [X] label_tab alone
- [X] all three together
- [X] magnet + label combo

### Rejections (no tool call)
- [X] Completely off-topic request
- [X] Missing all required params ("make me a bin")
- [X] Missing just height ("2x3 solid bin")
- [X] Missing just style ("2x3x4 bin")
- [X] Impossible values ("50 units wide")

### Edge cases
- [X] 1x1xN (smallest footprint)
- [X] Large bins (5x5+)
- [X] Half-height units (height: 1.5, 2.5)
- [X] divided with max divisions

---

## Notes on the Model Card

Before running training, check the FunctionGemma model card ( https://huggingface.co/google/functiongemma-270m-it ) for:
- Exact special tokens for tool calls (`<tool_call>`, `[TOOL_CALL]`, etc.)
- Whether `apply_chat_template` is supported (preferred)
- Any specific prompt formatting requirements

The formatter in `finetune.py` will use `apply_chat_template` automatically
if the tokenizer supports it, otherwise falls back to manual Gemma IT format.
