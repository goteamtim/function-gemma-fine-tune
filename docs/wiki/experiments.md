# Experiments

What each training run used and how it scored. The narrative of v1–v5 is in Tim's notes (`Fine Tuning Notes/`); this page holds the numbers.

## Training runs (April 2026)

All runs are QLoRA on `unsloth/functiongemma-270m-it-unsloth-bnb-4bit` with rank 16, alpha 32, batch 4 × grad accum 4, seed 42. The early 3-epoch runs used lr 2e-4; from hand_e6 on, lr 1e-4. Logs are in `runs/train_*.json`.

| Checkpoint (`output/`) | eval_v1 name | Training data | Epochs | Final train loss | Trained with prompt |
| --- | --- | --- | --- | --- | --- |
| `gridfinity-finetune-v1` | hand_v1 | `examples.jsonl` (2026-04-06, before training logs existed) | – | – | placeholder |
| `gridfinity-v1` | hand_v1b | `examples.jsonl` | 3 | 4.571 | placeholder |
| `gridfinity_e6_r16_20260409_074005` | hand_e6 | `examples.jsonl`, 244 hand-written | 6 | 0.099 | placeholder |
| `synthetic` | synthetic_v1 | synthetic v1, 601 | 6 | 0.118 | placeholder |
| `synthetic_v2` | synthetic_v2 | synthetic v2, 604 (4 phrasing styles) | 6 | 0.064 | placeholder |
| `synthetic_v3` | synthetic_v3 | synthetic v3, 1,680 | 6 | 0.052 | placeholder |
| `synthetic_v4` | synthetic_v4 | `train.jsonl` (v4 split) | 6 | 0.043 | canonical |
| `synthetic_v5` | synthetic_v5 | `train.jsonl`, 1,174 (v5 generator fixes) | 6 | 0.040 | canonical |

hand_v1b is matched to `train_20260408_070957` by its TensorBoard folder (`output/gridfinity-v1/runs/Apr08_07-08-28`); a loss of 4.571 means it barely trained. synthetic_v1 and v2 were both logged as `data/synthetic.jsonl`; the counts assume those files were later renamed to `synthetic_v1.jsonl` / `synthetic_v2.jsonl`. The `train.jsonl` used for v4 was overwritten by v5's split, so v4's exact data can't be recovered.

## Old scores (not comparable to each other)

Scored at the time with the short legacy prompt, in 4-bit, on whichever golden set existed then. Kept for the story, not for comparison (see [D1](decisions.md)).

| Model | Golden set | Old pass rate |
| --- | --- | --- |
| hand_e6 | 50 examples | 50.0% |
| synthetic_v1 | 50 | 8.0% |
| synthetic_v2 | 50 | 24.0% |
| synthetic_v3 | 50 | 10.0% |
| synthetic_v4 | 50 / 75 | 10.0% / 14.7% |
| synthetic_v5 | 75 | 18.7% |

## Re-score on eval_v1 (2026-10-02)

200 examples, each model prompted as it was trained ([D3](decisions.md)). The fair column for these QLoRA checkpoints is 4-bit ([D6](decisions.md)). Full per-tag tables are in `results/eval_v1/{4bit,bf16}/summary.md`.

| Model | 4-bit same-bin (as trained) | bf16 same-bin | bf16 strict | bf16 95% CI |
| --- | --- | --- | --- | --- |
| base (no fine-tune) | 14.0% (10–19%) | 11.5% | 11.5% | 8–17% |
| hand_v1 | 4.5% (2–8%) | 12.0% | 12.0% | 8–17% |
| hand_v1b | 2.5% (1–6%) | 14.5% | 14.5% | 10–20% |
| **hand_e6** | **50.0%** (43–57%) | 31.5% | 31.5% | 25–38% |
| synthetic_v1 | 12.0% (8–17%) | 16.5% | 16.5% | 12–22% |
| synthetic_v2 | 14.0% (10–19%) | 25.0% | 25.0% | 20–31% |
| synthetic_v3 | 14.0% (10–19%) | 29.5% | 29.5% | 24–36% |
| synthetic_v4 | 13.5% (9–19%) | 27.0% | 17.5% | 21–34% |
| synthetic_v5 | 23.0% (18–29%) | 29.0% | 22.5% | 23–36% |

**Findings**

- **Hand-written data is the best so far.** hand_e6 in 4-bit (50.0%, 43–57%) is clearly above every other model in either precision, and its old 50% holds up on the frozen set.
- **Every other checkpoint does better merged into bf16 than in 4-bit**, often by a lot (synthetic_v3: 14.0% → 29.5%). hand_e6 is the only exception. Why it differs isn't known yet (see [quantization-and-lora](concepts/quantization-and-lora.md#the-merge-mismatch)).
- **The old April scores were 4-bit scores**, and they line up with the 4-bit column here (e.g. synthetic_v3: 10% then, 14.0% now). So the old v1 → v5 story was told in the precision where the synthetic models are weakest.
- **v3–v5's data changes didn't beat hand_e6.** Their best scores (bf16: 29.5%, 27.0%, 29.0%) have overlapping intervals.
- **Gaps in every model, either precision:** mm heights (0–7%), `mm_rounding` (0%), division counts (0–13%).
- **v4/v5 have a +0.5 height bias.** In v4 bf16: 3 → 3.5 (24×), 4 → 4.5 (17×), 5 → 5.5 (15×). Likely cause: `dataset_gen/sampler.py:11` samples height uniformly from 1–20 in 0.5 steps, so half of all labels end in .5, while real requests are mostly whole numbers from 2 to 6.
- **v5 sometimes copies mm into height:** "56mm" → 56.0, "21mm" → 21.0.
- **v4/v5 under-call the tool:** 24 missed tool calls each, vs 0 for hand_e6.

**Rerun**

```bash
scripts/rescore_eval_v1.sh bf16                 # all models, bf16 merged
scripts/rescore_eval_v1.sh 4bit hand_e6         # one model, 4-bit
.venv/bin/python scripts/summarize_results.py results/eval_v1/bf16 > results/eval_v1/bf16/summary.md
```

bf16 takes ~0.7 s per example (~2.5 min per model); 4-bit takes ~4–5 s per example (~15 min per model) on the RTX 3060.

## Rendering status (2026-10-02)

No tool call has ever been turned into a bin. Training and eval only compare the model's arguments with the expected ones as text. What was found:

- **`scripts/validate.py` reports PASS for anything**, even `"style": "banana"`. With the default relative `GRIDFINITY_REPO`, OpenSCAD can't find the library from the temp file in `/tmp`, renders nothing, and still exits 0 for a PNG export.
- **No pipeline calls it.** `dataset_gen/generate.py` uses `dataset_gen/validator.py`, which only checks schema ranges.
- **The installed OpenSCAD (2021.01) is too old for gridfinity-rebuilt v2.0.0.** The library's own `gridfinity-rebuilt-bins.scad` fails with a parser error at line 125.
- **The SCAD from `tool_call_to_scad` crashes when the library is found**: `Assertion 'is_grid_element($_grid_element)' failed` inside `cut_compartment_auto(cgs(), ...)`. This may be the OpenSCAD version too; it can't be told apart until a newer OpenSCAD is installed.
