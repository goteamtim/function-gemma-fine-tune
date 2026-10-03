# Quantization, LoRA and QLoRA

Why the same adapter can score 52.5% one way and 36.0% another, and why v6 should train plain LoRA in bf16. Every number here comes from this repo; the commands are at the bottom.

## A model is a big table of numbers

FunctionGemma 270M is **268.1M numbers** (weights). Your prompt is turned into tokens, and every answer is computed by multiplying those tokens' vectors through the weights. Where they live:

| Part | Weights | Share |
| --- | --- | --- |
| Token embeddings (262,144-token vocabulary × 640 dims) | 167.8M | 63% |
| 18 transformer layers (attention + MLP) | 100.3M | 37% |

The embedding table is huge because Gemma's vocabulary is huge. The "thinking" happens in the 18 layers.

## Precision: how many bits per number

| Format | Bits per weight | What it keeps | This model |
| --- | --- | --- | --- |
| fp32 | 32 | ~7 significant digits | 1,072 MB |
| **bf16** | 16 | ~3 significant digits, same range as fp32 | **536 MB** |
| **NF4** (4-bit) | 4 | one of 16 levels per block | 409 MB on disk (see below) |

### Common mix-up: quantization doesn't touch your inputs

Your prompt reaches the model exactly the same in every format: no averaging, no shortening. Quantization changes how precisely the **stored weights** are kept.

## How 4-bit (NF4) works here

The 4-bit base model is [`unsloth/functiongemma-270m-it-unsloth-bnb-4bit`](https://huggingface.co/unsloth/functiongemma-270m-it-unsloth-bnb-4bit), quantized with bitsandbytes NF4:

1. The weights of each layer are split into **blocks of 64**.
2. Each block stores one scale: its largest absolute value.
3. Each weight is divided by that scale and **rounded to the nearest of 16 levels**. The levels are spaced to fit a bell curve, because trained weights are roughly normally distributed. That's the "N" in NF4.
4. "Double quantization" also compresses the per-block scales.
5. At compute time, each block is turned back into bf16 just before its matrix multiply (`bnb_4bit_compute_dtype: bfloat16`). **The math is bf16, but the values are the rounded ones.**

**What it does to real weights.** Layer 10's query projection (`model.layers.10.self_attn.q_proj`, 1024 × 640), bf16 vs 4-bit:

| | weight 1 | weight 2 | weight 3 | weight 4 | weight 5 |
| --- | --- | --- | --- | --- | --- |
| bf16 | 0.00897 | 0.00104 | −0.00156 | 0.00078 | −0.00169 |
| 4-bit | 0.01038 | 0.00146 | −0.00168 | 0.00146 | −0.00168 |

- The average weight in this matrix is 0.02655, and the average rounding error is 0.00256. That's **9.6% of the typical weight**.
- Small weights suffer most: 0.00078 nearly doubles.
- Different weights can collapse onto the same level: −0.00156 and −0.00169 both become −0.00168. The first block of 64 weights only uses 14 distinct values.

**What isn't quantized.** The embeddings, the output head and layer 3's MLP stay in bf16; they're on the model's skip list because they're sensitive to rounding. So 4-bit only shrinks the 100.3M layer weights, and the saving is just **~130 MB** (536 → 409 MB). For a 7B model, 4-bit is the difference between ~14 GB and ~4 GB; for this one it barely matters.

## LoRA: train a small add-on instead of the whole model

Fine-tuning all 268M weights is possible but expensive and easy to overfit with 244 examples. LoRA freezes the base weights `W` and learns a small correction for selected matrices:

```
W_effective = W + (alpha / r) · B · A
```

`A` and `B` are thin matrices: rank `r` = 16 means their shared inner dimension is 16.

**What the rank means.** Take layer 10's `q_proj`, a 1024 × 640 matrix: 655,360 weights. The change `B · A` uses `B` (1024 × r) and `A` (r × 640), and can only be a combination of at most `r` basic patterns. Full fine-tuning gives 655,360 individual knobs; LoRA gives `r` sliders, each moving a whole coordinated pattern of weights.

| Rank | Trained in this matrix | Share of it | Whole model (7 matrices × 18 layers) |
| --- | --- | --- | --- |
| r = 8 | 13,312 | 2% | 1.90M |
| r = 16 | 26,624 | 4% | 3.80M |
| r = 64 | 106,496 | 16% | 15.19M |
| full fine-tune | 655,360 | 100% | 268.1M (embeddings too) |

**Does more rank help?** On this task, yes: same-bin went 38% → 50% → 60% for r = 8 → 16 → 64, and full fine-tuning reached 67% (see [experiments](../experiments.md#capacity-sweep-lora-rank-and-full-fine-tuning)). The task needs many separate skills (dimensions, mm conversion, styles, divisions, features, refusing), and 8 or 16 patterns per matrix weren't enough. `alpha / r` was kept at 2 for every rank, so only the number of patterns changed.

Your original setup ([`scripts/finetune.py:141-146`](../../../scripts/finetune.py#L141-L146)):

- `r = 16`, `lora_alpha = 32`, so the correction is scaled by 2
- applied to all 7 projections in every layer: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
- **3.80M trainable parameters, 1.4% of the model**, saved as `adapter_model.safetensors` (15.2 MB, fp32)

## QLoRA = LoRA on top of a 4-bit base

QLoRA is the same thing with the frozen `W` stored in 4-bit ([`scripts/finetune.py:138`](../../../scripts/finetune.py#L138), `load_in_4bit=True`). The adapter itself trains in higher precision. So during training the model actually computes:

```
W_effective = round4(W) + (alpha / r) · B · A
```

**The adapter learns against `round4(W)`, not `W`.** Part of what it learns is compensation for the rounding errors in those particular weights.

## The merge mismatch

To ship a LoRA model you usually merge the adapter into the base so there's one set of weights. [`scripts/inference.py:63-70`](../../../scripts/inference.py#L63-L70) does that with the **bf16** base:

```
merged = W + (alpha / r) · B · A        # but the adapter was trained for round4(W)
```

The difference from what was trained is exactly `W − round4(W)`, the rounding error (about 9.6% per weight, as above). The adapter's compensation is now aimed at errors that are no longer there. Analogy: a prescription fitted while looking through a smudged window, then used with the window cleaned.

**What it did on eval_v1** (same-bin rate, 200 examples):

| Model | 4-bit (as trained) | bf16 merged |
| --- | --- | --- |
| base (no adapter) | **14.0%** | 12.0% |
| hand_v1 | 4.5% | **13.5%** |
| hand_v1b | 2.5% | **15.0%** |
| hand_e6 | **52.5%** | 36.0% |
| synthetic_v1 | 12.5% | **18.0%** |
| synthetic_v2 | 14.0% | **28.0%** |
| synthetic_v3 | 14.0% | **29.5%** |
| synthetic_v4 | 13.5% | **27.5%** |
| synthetic_v5 | 23.0% | **28.5%** |

- **The swing is large.** For hand_e6 and synthetic_v5, the raw outputs differ on 122 and 187 of the 200 prompts.
- **7 of 8 adapters do better merged into bf16**, even though bf16 isn't what they trained against. synthetic_v5's height accuracy jumps from 27% to 63%.
- **hand_e6 is the exception.** It loses its optional features in bf16 (68% → 6% on that tag).
- **Why isn't known yet.** One guess: the 4-bit rounding hurts the model more than the adapter's compensation helps, except for hand_e6, whose adapter came to depend on the rounded weights. Only v6 (trained in bf16, so there's nothing to mismatch) will settle which number to trust.
- The categories every model fails (mm heights, division counts) stay bad in both modes, so those are data problems, not precision problems.

## Why v6 should train plain LoRA in bf16

Train with `load_in_4bit=False`, so `W` stays bf16 during training. Then:

- The adapter learns against exactly the weights that ship, so merging is exact (one model, one number)
- The eval, the Hugging Face upload and the demo all use the same weights
- Cost: the base needs 536 MB instead of ~409 MB. Adam keeps two extra values per **trainable** parameter (3.80M × 2), which is tiny. All of it fits easily on the 12 GB RTX 3060

QLoRA is the right tool when the base model otherwise wouldn't fit on your GPU. At 268M parameters that never applies.

## Lesson: QLoRA saves memory, not time

The natural assumption is that 4-bit is faster because the numbers are smaller. On this project it wasn't, in either training or inference:

| | QLoRA (4-bit base) | LoRA (bf16 base) |
| --- | --- | --- |
| Training, hand data (244 examples, 6 epochs) | 239 s | **235 s** |
| Training, v5 data (1,174 examples, 6 epochs) | 1,208 s | **1,170 s** |
| Inference, per eval example | 4.7 s (unmerged adapter on 4-bit base) | **0.8 s** (merged) |
| Same-bin, hand data | 52.5% | 50.0% (a tie) |
| Same-bin, v5 data | 23.0% | **34.5%** |

**Why 4-bit isn't faster.** The GPU can't multiply 4-bit numbers directly. Before every matrix multiply, each block of weights is unpacked back to bf16 (step 5 in [How 4-bit (NF4) works here](#how-4-bit-nf4-works-here)). That's extra work on every layer, every token. 4-bit wins when the model otherwise **wouldn't fit**, or when memory bandwidth is the bottleneck on a big model. For a 268M-parameter model on a 12 GB card, neither applies.

**Why the merged bf16 model is fastest.** After merging, there's one set of plain bf16 weights: no unpacking, and no separate adapter computation on top.

**The general rule.** Pick QLoRA when the base model doesn't fit on your GPU in 16-bit (7B parameters ≈ 14 GB). Otherwise use plain LoRA, and measure rather than assume. On a small model, quantization costs accuracy and speed and buys nothing.

## Try it

1. **See one answer change with precision.**
   ```bash
   .venv/bin/python scripts/inference.py --model output/synthetic_v5 --prompt "2x3 bin, 4 tall, solid" --precision 4bit
   .venv/bin/python scripts/inference.py --model output/synthetic_v5 --prompt "2x3 bin, 4 tall, solid" --precision bf16
   ```
   On 2026-10-02 the 4-bit run answered `height: 4.5` and bf16 answered `height: 4`.

2. **Find every prompt where the two modes disagree.**
   ```python
   import json
   a = json.load(open("results/eval_v1/4bit/hand_e6.json"))["results"]
   b = json.load(open("results/eval_v1/bf16/hand_e6.json"))["results"]
   for x, y in zip(a, b):
       if x["same_bin"] != y["same_bin"]:
           print("4bit" if x["same_bin"] else "bf16", "right |", x["user"])
   ```
   Do the flips cluster in some tags (`data/eval/eval_v1.jsonl` → `meta.tags`)?

3. **Measure rounding error in another layer.** Rerun the measurement from this page on a different matrix (try `mlp.down_proj` in layer 0 vs layer 17):
   ```python
   import torch, bitsandbytes as bnb
   from transformers import AutoModelForCausalLM
   full = AutoModelForCausalLM.from_pretrained("unsloth/functiongemma-270m-it", dtype=torch.bfloat16)
   q = AutoModelForCausalLM.from_pretrained("unsloth/functiongemma-270m-it-unsloth-bnb-4bit", device_map="cuda")
   name = "model.layers.10.self_attn.q_proj.weight"
   w = dict(full.named_parameters())[name].float().cuda()
   p = dict(q.named_parameters())[name]
   err = (w - bnb.functional.dequantize_4bit(p.data, p.quant_state).float()).abs()
   print(f"relative error {err.mean() / w.abs().mean():.1%}")
   ```
