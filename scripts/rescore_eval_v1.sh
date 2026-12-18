#!/usr/bin/env bash
# Score every checkpoint (and the untuned base model) on the frozen eval set.
# Each model is prompted with the developer message it was trained on:
#   placeholder — trained directly on examples.jsonl / synthetic*.jsonl, where the developer
#                 message is the literal "system_prompt" (finetune.py does not substitute it)
#   canonical   — trained on train.jsonl from prepare_dataset.py
#
# Usage: scripts/rescore_eval_v1.sh [bf16|4bit] [model-name ...]
set -euo pipefail
cd "$(dirname "$0")/.."

PRECISION="${1:-bf16}"
shift || true
EVAL=data/eval/eval_v1.jsonl
OUT=results/eval_v1/$PRECISION
mkdir -p "$OUT"

# name|model path|system prompt
MODELS=(
  "base|unsloth/functiongemma-270m-it|canonical"
  "hand_v1|output/gridfinity-finetune-v1|placeholder"
  "hand_v1b|output/gridfinity-v1|placeholder"
  "hand_e6|output/gridfinity_e6_r16_20260409_074005|placeholder"
  "synthetic_v1|output/synthetic|placeholder"
  "synthetic_v2|output/synthetic_v2|placeholder"
  "synthetic_v3|output/synthetic_v3|placeholder"
  "synthetic_v4|output/synthetic_v4|canonical"
  "synthetic_v5|output/synthetic_v5|canonical"
  # D7: same data, base precision is the only difference; hand runs keep the final epoch
  "hand_4bit_rerun|output/hand_4bit_rerun|placeholder"
  "hand_bf16|output/hand_bf16|placeholder"
  "v5data_4bit_rerun|output/v5data_4bit_rerun|canonical"
  "v5data_bf16|output/v5data_bf16|canonical"
  # Capacity sweep on the hand data, bf16 (hand_bf16 above is r=16)
  "hand_bf16_r8|output/hand_bf16_r8|placeholder"
  "hand_bf16_r64|output/hand_bf16_r64|placeholder"
  "hand_full_lr1e-5|output/hand_full_lr1e-5|placeholder"
  "hand_full_lr5e-5|output/hand_full_lr5e-5|placeholder"
  # v6 (D12, D13): full fine-tune lr 5e-5, canonical prompt via prepare_dataset.py
  "v6_hand|output/v6_hand|canonical"
  "v6_synth|output/v6_synth|canonical"
  "v6_mixed|output/v6_mixed|canonical"
  "v6_mixed_r64|output/v6_mixed_r64|canonical"
  # D14: trained on gemma4:12b answers (dataset_gen/distill.py)
  "distill_v1|output/distill_v1|canonical"
)

for entry in "${MODELS[@]}"; do
  IFS="|" read -r name path prompt <<< "$entry"
  if [[ $# -gt 0 && ! " $* " =~ " $name " ]]; then continue; fi
  echo "=== $name ($path, $prompt, $PRECISION)"
  .venv/bin/python scripts/inference.py --model "$path" --eval "$EVAL" \
    --system-prompt "$prompt" --precision "$PRECISION" --out "$OUT/$name.json" \
    | grep -E "^(Pass rate|Same bin|Latency)"
done
