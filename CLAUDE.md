# CLAUDE.md

Fine-tuning FunctionGemma 270M to turn natural-language requests into `generate_gridfinity_bin` tool calls. Being prepared as a portfolio showcase: frozen eval, baselines, results table, write-up, demo.

## Key files

- `schema/gridfinity_tool.py`: the tool schema and `SYSTEM_PROMPT`, the single source of truth for training and eval
- `data/eval/eval_v1.jsonl`: the frozen benchmark. Don't edit it; put fixes in a new version (see `data/eval/README.md`)
- `scripts/inference.py`: inference and scoring. Score each model with the `--system-prompt` and `--precision` it was trained with
- `scripts/finetune.py`, `scripts/prepare_dataset.py`, `dataset_gen/`: training and data generation
- `results/eval_v1/`: committed eval results (`runs/` and `output/` are gitignored)

## Working conventions

- Two venvs, both built with `uv`:
  - `.venv` for inference, eval and tests (`.venv/bin/python -m pytest tests/`)
  - `.venv-april` for **training**, pinned in `requirements-train.txt` (D11). Newer unsloth/PEFT/torch diverge on the same data
- Before training, unload Ollama models (`ollama ps`, then `ollama stop <model>`). Ollama keeps a model on the GPU for 5 minutes after use, and a full fine-tune ran out of memory next to llama3.1:8b
- Rendering needs a recent OpenSCAD: `tools/OpenSCAD.AppImage` (gitignored; snapshot from https://files.openscad.org/snapshots/) or `$OPENSCAD`. The system's OpenSCAD 2021.01 can't parse gridfinity-rebuilt v2.0.0.
- Keep the wiki (`docs/wiki/`) current in the same session as the change: decisions go in `decisions.md` (dated, numbered, never deleted; a reversal is a new entry), run results in `experiments.md`, and new concepts in `concepts/` and `glossary.md`. Tim learns from the wiki, so explain ideas using this project's code (with file:line links) and real measured numbers, and verify every number against an actual run.
