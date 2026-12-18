# Data

Raw files are one `messages` array per line (format in the top-level README). Files under `v6/` have `SYSTEM_PROMPT` injected by `scripts/prepare_dataset.py`.

| File | Rows | What it is |
|---|---|---|
| `eval/eval_v1.jsonl` | 200 | **Frozen benchmark.** Never train on it or edit it; see `eval/README.md` |
| `distill/train/train.jsonl` | 3,152 | **Training data for distill_v1:** `distilled.jsonl` with `SYSTEM_PROMPT` injected |
| `distill/distilled.jsonl` | 3,152 | Teacher answers turned into training rows (`dataset_gen/distill.py build`) |
| `distill/teacher_raw.jsonl` | 3,179 | Raw gemma4:12b answers, reasoning included (`distill.py label`); ~10 GPU hours, keep it |
| `v6/mixed/train.jsonl` | 1,631 | Training data for v6_mixed: hand + synthetic v6 |
| `v6/hand/train.jsonl` | 244 | Hand-written examples only (v6_hand) |
| `v6/synth/train.jsonl` | 1,387 | Synthetic v6 only (v6_synth) |
| `v6/*/val.jsonl` | 0 | Empty: v6 trains with `--val_split 0` and keeps the final epoch (D10) |
| `examples.jsonl` | 244 | Hand-written source data (raw, placeholder prompt). `//` comment lines are section headers that `prepare_dataset.py` skips |
| `synthetic_v6.jsonl` | 1,387 | Synthetic v6 source: 1,156 tool calls + 231 rejections, D12 generator |
| `golden_examples.jsonl` | 75 | Old golden set, superseded by `eval/eval_v1.jsonl` (D1) |
| `synthetic_v1.jsonl`, `synthetic_v2.jsonl`, `synthetic_v3.jsonl` | 601, 604, 1,680 | Early synthetic sets, kept to reproduce the v1–v3 runs |
| `synthetic_20260410_105407.jsonl` | 1,468 | Synthetic v5 source |
| `train.jsonl`, `val.jsonl` | 1,174, 294 | The v5 split of the file above; also `prepare_dataset.py`'s default output path, so rerunning it overwrites them |

Which checkpoint used which file is in `docs/wiki/experiments.md`.
