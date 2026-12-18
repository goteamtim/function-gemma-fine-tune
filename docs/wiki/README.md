# FunctionGemma Gridfinity wiki

The project's memory: **why** things are the way they are, **what** each experiment showed, and **how** the underlying ML works, explained with this project's own code and numbers.

This wiki is the reference: decisions, measured results, and concepts.

## Pages

| Page | Read it when you want to… |
| --- | --- |
| [decisions.md](decisions.md) | Remember why something was chosen, and what was rejected |
| [experiments.md](experiments.md) | See every training run, how it scored, and how to rerun the scoring |
| [glossary.md](glossary.md) | Look up a term fast |
| **Concepts** | |
| [concepts/evaluation.md](concepts/evaluation.md) | Understand how a checkpoint is scored, and the traps that skewed the early numbers |
| [concepts/quantization-and-lora.md](concepts/quantization-and-lora.md) | Understand 4-bit vs bf16, LoRA vs QLoRA, and why merging changed the results |
| [concepts/distillation.md](concepts/distillation.md) | Understand how a small model learns from a large one, and how that differs from fine-tuning |

**Learning path:** evaluation → quantization-and-lora → distillation. Each concept page ends with "Try it" exercises you can run in this repo.

## Running things

All commands run from the repo root with the project venv (`.venv`, built with `uv`).

| Command | What it does |
| --- | --- |
| `.venv/bin/python scripts/inference.py --model output/synthetic_v5` | Interactive: type a request, see the raw output and parsed tool call |
| `.venv/bin/python scripts/inference.py --model <path> --eval data/eval/eval_v1.jsonl --system-prompt <canonical\|placeholder> --precision <bf16\|4bit>` | Score one model on the frozen eval set |
| `scripts/rescore_eval_v1.sh <bf16\|4bit> [names…]` | Score every checkpoint (or the named ones) with the right prompt for each |
| `.venv/bin/python scripts/summarize_results.py results/eval_v1/bf16` | Markdown table: overall, per tag, and breakdown |
| `python scripts/prepare_dataset.py <raw.jsonl>` | Inject `SYSTEM_PROMPT` and write `data/train.jsonl` / `data/val.jsonl` |
| `.venv/bin/python scripts/finetune.py --data data/train.jsonl --val_data data/val.jsonl --output output/<name>` | Train a LoRA adapter |

## Conventions for this wiki

- Decisions are dated and numbered (D1, D2, …) and never deleted; a reversed decision gets a new entry that supersedes the old one.
- Numbers come from actual runs in this repo, with the command that produced them.
- Concept pages explain the general idea, then point at the exact file and line where it happens here.
