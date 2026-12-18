# Experiments

What each training run used and how it scored.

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
| base (no fine-tune) | 14.0% (10–19%) | 12.0% | 11.5% | 8–17% |
| hand_v1 | 4.5% (2–8%) | 13.5% | 12.0% | 9–19% |
| hand_v1b | 2.5% (1–6%) | 15.0% | 14.5% | 11–21% |
| **hand_e6** | **52.5%** (46–59%) | 36.0% | 31.5% | 30–43% |
| synthetic_v1 | 12.5% (9–18%) | 18.0% | 16.5% | 13–24% |
| synthetic_v2 | 14.0% (10–19%) | 28.0% | 25.0% | 22–35% |
| synthetic_v3 | 14.0% (10–19%) | 29.5% | 29.5% | 24–36% |
| synthetic_v4 | 13.5% (9–19%) | 27.5% | 17.5% | 22–34% |
| synthetic_v5 | 23.0% (18–29%) | 28.5% | 22.5% | 23–35% |

Same-bin follows the division rule in [D9](decisions.md); results were recomputed from the saved predictions when it changed.

**Findings**

- **Hand-written data is the best so far.** hand_e6 in 4-bit (52.5%, 46–59%) is clearly above every other model in either precision, and its old 50% holds up on the frozen set.
- **Every other checkpoint does better merged into bf16 than in 4-bit**, often by a lot (synthetic_v3: 14.0% → 29.5%). hand_e6 is the only exception. Why it differs isn't known yet (see [quantization-and-lora](concepts/quantization-and-lora.md#the-merge-mismatch)).
- **The old April scores were 4-bit scores**, and they line up with the 4-bit column here (e.g. synthetic_v3: 10% then, 14.0% now). So the old v1 → v5 story was told in the precision where the synthetic models are weakest.
- **v3–v5's data changes didn't beat hand_e6.** Their best scores (bf16: 29.5%, 27.5%, 28.5%) have overlapping intervals.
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

## D7 test: bf16 LoRA vs QLoRA on the same data (2026-10-02)

Retrained the hand data and the v5 data with nothing changed except the base precision, on the pinned April stack (D11). The hand reruns have no validation set and keep the final epoch (D10). Each model is scored the way it was trained.

| Data | QLoRA → 4-bit | QLoRA → merged into bf16 | **LoRA in bf16** |
| --- | --- | --- | --- |
| hand (`examples.jsonl`) | 52.5% (46–59%), 4.7 s | 36.0% (30–43%) | **50.0% (43–57%), 0.8 s** |
| v5 synthetic (`train.jsonl`) | 23.0% (18–29%), 6.0 s | 28.5% (23–35%) | **34.5% (28–41%), 0.9 s** |

Same-bin rate (95% CI), mean latency per example. QLoRA → 4-bit is the rerun; it matches the April checkpoint exactly on v5 (23.0%) and on hand (52.5%, 173/200 identical outputs).

**Findings**

- **bf16 LoRA is the best shippable model for both datasets.** On hand data it ties QLoRA in 4-bit (overlapping intervals) at a sixth of the latency. On v5 data it beats both QLoRA options.
- **Merging a QLoRA adapter is the worst option for the hand data** (36.0%), which is what an export would have shipped.
- **The golden-set selection (D10) didn't inflate hand_e6:** the final-epoch rerun scores the same 52.5%.
- **Reproducible:** the April stack reproduces the old training losses exactly (hand 0.098823, v5 0.04006 / eval 0.045342).
- **v5's data problems survive the precision fix.** In bf16, v5 data still gets height wrong 54% of the time, now mostly too high (4 → 6 ×10, 3 → 5 ×9, 5 → 7 ×7), and scores 0% on `divided_nocounts`. It does better than hand data on mm (17% vs 3%) and half heights (80% vs 40%).

**Runs:** `output/hand_4bit_rerun`, `output/hand_bf16`, `output/v5data_4bit_rerun`, `output/v5data_bf16`; logs in `runs/train_20261002_*.json`.

## Capacity sweep: LoRA rank and full fine-tuning (2026-10-02)

Hand data (`examples.jsonl`), bf16, 6 epochs, seed 42, final epoch kept, placeholder prompt. LoRA keeps alpha/r = 2, so only capacity changes. One run per config.

| Config | Trainable params | Final train loss | Same-bin (95% CI) | Strict | Train time |
| --- | --- | --- | --- | --- | --- |
| LoRA r = 8, lr 1e-4 | 1.90M | 0.142 | 38.0% (32–45%) | 34.5% | 203 s |
| LoRA r = 16, lr 1e-4 (hand_bf16) | 3.80M | 0.098 | 50.0% (43–57%) | 47.0% | 235 s |
| LoRA r = 64, lr 1e-4 | 15.19M | 0.045 | 60.0% (53–67%) | 57.5% | 214 s |
| Full fine-tune, lr 1e-5 | 268.1M | 0.151 | 42.5% (36–49%) | 38.5% | 222 s |
| **Full fine-tune, lr 5e-5** | **268.1M** | **0.035** | **67.0% (60–73%)** | **64.0%** | 207 s |

Inference latency is ~0.75 s per example for all of them, since LoRA is merged into the same-size model.

**Findings**

- **More capacity helped, against the prediction.** Before the sweep, the near-zero training loss was read as "capacity isn't the limit" and r = 64 was expected to land within noise of r = 16. Instead, same-bin climbs 38 → 50 → 60 → 67%. Lower training loss went with better eval scores at every step, so the smaller adapters were under-fitting, not memorizing.
- **Full fine-tuning at 5e-5 is the best model so far**, and its interval doesn't overlap r = 16's.
- **Learning rate matters as much as capacity.** Full fine-tuning at 1e-5 barely trained (loss 0.151) and scored below r = 16.
- **Where the gain shows up:** division counts 26% (r = 16) → 70%; optional features 68% → 82%; natural sentences 46% → 77%; height 69% → 80%.
- **What it doesn't fix:** mm heights stay at 0–3% in every config. The hand data barely covers mm, and no amount of capacity learns what isn't in the data. Rejections stay around 43–54% (13–16 false positives).
- **Only one seed each**, and LoRA's learning rate wasn't tuned: r = 64 might improve at another lr.

**Runs:** `output/hand_bf16_r8`, `output/hand_bf16_r64`, `output/hand_full_lr1e-5`, `output/hand_full_lr5e-5`.

## v6: fixed synthetic data (2026-10-02)

Full fine-tune, lr 5e-5, bf16, 6 epochs, final epoch, canonical prompt (via `prepare_dataset.py --val_split 0`). Data from the D12 generator: `data/synthetic_v6.jsonl` (1,156 tool calls + 231 rejections).

| Training data | Examples | Same-bin (95% CI) | Strict | Height acc |
| --- | --- | --- | --- | --- |
| hand only (`data/v6/hand`) | 244 | 64.0% (57–70%) | 58.5% | – |
| synthetic v6 only (`data/v6/synth`) | 1,387 | 71.5% (65–77%) | 69.5% | – |
| **hand + synthetic v6 (`data/v6/mixed`)** | **1,631** | **81.5% (76–86%)** | **78.5%** | **96%** |
| hand + synthetic v6, LoRA r = 64 | 1,631 | 80.0% (74–85%) | 79.0% | – |

For reference, the same full fine-tune on hand data with the placeholder prompt scored 67.0%, so switching to the canonical prompt changes little (64.0%, overlapping intervals).

**Findings**

- **v6_mixed is the best model: 81.5%**, up from 67.0% (hand only), with non-overlapping intervals. Each data source helps the other: the mix beats either alone.
- **The fixed synthetic data is now worth having on its own.** v6 synthetic alone (71.5%) beats the hand data alone (64.0%). v5's synthetic data never beat the hand data in any setup.
- **With more data, LoRA r = 64 catches up to full fine-tuning** (80.0% vs 81.5%, a tie). On 244 examples, full fine-tuning had led 67% to 60%.
- **Gains by tag (hand full fine-tune → v6_mixed):** mm 0% → 69%, `mm_rounding` 0% → 43%, half heights 40% → 90%, divided without counts 79% → 97%, divided with counts 70% → 83%, optional 82% → 94%, height accuracy 80% → 96%.

**Remaining misses (37 of 200), the v7 targets**

1. **Rejections: 13 false positives.** It calls the tool for out-of-range values (12x2, depth 11, 25 tall) and invents missing values ("can you make a 2x3 bin, solid?" → height 3). The training rejections are ~20 fixed templates, repeated. Out-of-range calls would be caught by schema validation at runtime; invented values are the real problem, because they give a valid but wrong bin.
2. **Negation: 0/3.** "no magnets" → `magnet_holes: true`. Caused by the D12 consistency filter, which drops any request that mentions a feature not in its label, so "no magnets" never appears in training.
3. **One-axis divisions.** "3 columns" on a 3x3 → 3 × 3 instead of 3 × 1. The filter left only 49 one-axis examples.
4. **mm still slips:** "50mm" → height 50.0, "14mm" → 14.0; rounding cases are off by 0.5.
5. **Feature words in the use case:** "for loose screws" → `screw_holes: true`.
6. **Over-rejecting terse requests (5 missed calls),** e.g. "4X4 BIN 2 TALL SOLID".

## Off-the-shelf baselines: llama3.1:8b and gemma4:12b (2026-12-17)

The "why not just prompt a bigger model?" check. Each model gets the same tool schema and `SYSTEM_PROMPT` through Ollama's tool-calling API (`scripts/baseline_ollama.py`), temperature 0, seed 42, and the same scoring as every checkpoint (`eval_mode` in `scripts/inference.py`). Only structured tool calls count. Ollama 0.30.5, Q4_K_M builds, RTX 3060; gemma4 runs with its default reasoning ("thinking") on.

| Model | Weights | Same-bin (95% CI) | Strict | Height acc | Reject | Latency |
| --- | --- | --- | --- | --- | --- | --- |
| FunctionGemma 270M, untuned (base) | 536 MB (bf16) | 12.0% (8–17%) | 11.5% | 34% | 71% | 808 ms |
| **v6_mixed (fine-tuned 270M)** | **536 MB (bf16)** | **81.5% (76–86%)** | **78.5%** | **96%** | **54%** | **792 ms** |
| llama3.1:8b, no fine-tune | 4.9 GB (Q4) | 86.5% (81–91%) | 83.0% | 99% | 25% | 1,184 ms |
| gemma4:12b, no fine-tune | 7.6 GB (Q4) | 97.0% (94–99%) | 94.0% | 100% | 79% | 9,720 ms |

Reject is the same-bin rate on the 28 `reject` rows. Full tables: `results/eval_v1/ollama/summary.md`.

**False positives by kind.** Out-of-range calls (12x2, 25 tall) fail schema validation at runtime; valid-but-invented calls give the user a wrong bin with no error.

| Model | False positives | Out of range | Valid but invented |
| --- | --- | --- | --- |
| v6_mixed | 13 | 5 | 8 |
| llama3.1:8b | 21 | 9 | 12 |
| gemma4:12b | 6 | 6 | 0 |

**Findings**

- **Both off-the-shelf models beat the fine-tuned model on accuracy.** llama3.1:8b's interval (81–91%) overlaps v6_mixed's (76–86%), so that one is close to a tie; gemma4:12b (94–99%) is clearly better.
- **gemma4:12b is effectively at the ceiling of eval_v1.** Every one of its misses is an out-of-range request it called anyway, and validation would catch all six. It never invented a value. Tool calls themselves: 100% on every parameter.
- **v6_mixed's advantage is cost, not accuracy:** a ninth of llama3.1:8b's file size even with llama at 4-bit (536 MB vs 4.9 GB; 30× fewer parameters), and 12× faster than gemma4:12b (0.8 s vs 9.7 s), at 81.5%. The latency comparison isn't fully like-for-like: v6_mixed runs in bf16 through transformers, the baselines Q4 through llama.cpp.
- **llama3.1:8b is the worst at saying no.** It rejected 7 of 28 rows, and its 12 invented calls include "How do I assemble a gridfinity bin?" → a 5x3x10 bin.
- **mm and negation, v6_mixed's weak tags, are easy for the big models** (mm: 86% and 97% vs 69%; negation 3/3 each vs 0/3). That's world knowledge and instruction following a 270M model doesn't bring with it.
- **eval_v1 can't separate strong models.** Its hard cases are hard for a 270M model, not for a 12B one. Anything above gemma4 needs a harder eval_v2.

**Rerun**

```bash
.venv/bin/python scripts/baseline_ollama.py llama3.1:8b      # ~4 min
.venv/bin/python scripts/baseline_ollama.py gemma4:12b       # ~33 min with thinking on
.venv/bin/python scripts/summarize_results.py results/eval_v1/ollama > results/eval_v1/ollama/summary.md
```

## Distillation: distill_v1 (2026-12-18)

The [D14](decisions.md) run: gemma4:12b labels requests, the 270M student trains on its answers. Concept: [distillation](concepts/distillation.md).

**Labeling** (`dataset_gen/distill.py label`). 5,320 candidate requests: the user messages of every data file except eval_v1 and `golden_examples.jsonl` (70 of its rows are in eval_v1), deduplicated, plus 300 negated v6 requests ("…, no magnets"). Queued most useful first: hand → v6 → negations → v3 → v5 → v2 → v1. Stopped after 3,179 (all of hand, v6 and the negations, then part of v3), about 10 hours with reasoning on: median 8.5 s, mean 13.6 s per request.

**Reasoning on vs off** (15 requests, before the run). Off is 4× faster (2.4 s vs 10.4 s), but the answers differed on 2 of 15 and reasoning-on was right both times: "…, skip the magnets" → `magnet_holes: true` with it off, and 29 mm → 8.5 instead of 4. Run with reasoning on.

**Teacher quality** (first 3,146 labels, after the same normalization as `build`):

| Check | Agreement |
| --- | --- |
| v6 labels (right by construction) | 92.0% (1,071 / 1,164) |
| Hand labels | 86.8% (211 / 243) |
| Negations (no unwanted feature) | 96% (289 / 300) |

Many disagreements are the reference's fault, not the teacher's. The hand labels guess values for vague requests ("pretty short" → 3) where eval_v1's rules say refuse, and 4 of 443 v6 size labels are swapped (one batch where llama wrote "3x2" for a 2 × 3 label; the consistency filter checks that both numbers appear, not their order). Real teacher mistakes: "100 units tall" → 14.5 (read as mm), a missed screw hole, "tall enough for markers" → 20.

**Data** (`distill.py build`, then `prepare_dataset.py --val_split 0`). 3,152 examples: 3,007 tool calls, 140 teacher refusals, 5 out-of-range calls turned into refusals, 27 empty replies skipped. Defaults are normalized (`false` flags dropped) and refusals use one short fixed text. The student's training requests include all of v6_mixed's, so the comparison is mostly about the labels.

**Training.** v6_mixed's recipe exactly: full fine-tune, bf16, lr 5e-5, 6 epochs, batch 4 × 4, seed 42, final epoch. 2,490 s (2× the data), final loss 0.0386 (v6_mixed: 0.0385).

| Model | Same-bin (95% CI) | Strict | Height acc | Latency |
| --- | --- | --- | --- | --- |
| v6_mixed | 81.5% (76–86%) | 78.5% | 96% | 792 ms |
| **distill_v1** | **87.5% (82–91%)** | **84.5%** | **99%** | **753 ms** |
| llama3.1:8b, no fine-tune | 86.5% (81–91%) | 83.0% | 99% | 1,184 ms |
| gemma4:12b (teacher) | 97.0% (94–99%) | 94.0% | 100% | 9,720 ms |

**Is +6 points real?** The intervals overlap, but both models answered the same 200 rows, so a paired test fits better: distill_v1 is right where v6_mixed is wrong on 19 rows, the reverse on 7. Exact McNemar test: p = 0.029.

**Findings**

- **Distillation beats hand + synthetic labels on the same requests**, and the 270M student now ties llama3.1:8b at a ninth of its file size. It closes about 40% of the gap to the teacher (81.5 → 87.5, against 97.0).
- **Negation 0/3 → 3/3**, the gap D14 targeted. Also mm 69% → 83%, `mm_rounding` 43% → 86%, natural 85% → 100%, optional 94% → 100%, division counts 83% → 91%, refusals 54% → 64%.
- **Training loss didn't predict this:** 0.0386 vs 0.0385, for a 6-point gap.

**Remaining misses (25 of 200), the distill_v2 targets**

1. **Out-of-range requests built anyway: 8** (15x3, 25 tall, 210 mm). The teacher's own habit; `build` converts those calls to refusals, but only 5 training rows were affected. Fix: add out-of-range requests labeled as refusals.
2. **Clear terse requests refused: 7** (v6_mixed: 5), e.g. "4X4 BIN 2 TALL SOLID", "1x1 bin, 1 tall, solid". Cause not yet known.
3. **Distractor numbers: 75% → 62%.** "Our shop has 5 drawers… 6x4 bin" → width 5.
4. **One-axis divisions** ("divided into 3 columns") still drop the count.

**Note: `--max_seq_len 512` isn't what limits training.** Every example is 618–708 tokens with the tool declaration and system prompt (distilled and v6_mixed alike). If training cut at 512, the model would never see an answer, yet both learned. trl 0.24 names the setting `max_length` (default 1024); `scripts/finetune.py` passes the old name `max_seq_length`, so the 512 isn't what applies. Left unchanged so the pinned stack keeps reproducing old runs ([D11](decisions.md)).

**Rerun**

```bash
.venv/bin/python dataset_gen/distill.py label            # resumable; data/distill/teacher_raw.jsonl
.venv/bin/python dataset_gen/distill.py build            # -> data/distill/distilled.jsonl
.venv/bin/python scripts/prepare_dataset.py data/distill/distilled.jsonl data/distill/train --val_split 0
.venv-april/bin/python scripts/finetune.py --data data/distill/train/train.jsonl --output output/distill_v1 \
  --full --lr 5e-5 --epochs 6 --precision bf16 --seed 42
.venv/bin/python scripts/inference.py --model output/distill_v1 --eval data/eval/eval_v1.jsonl \
  --system-prompt canonical --precision bf16 --out results/eval_v1/bf16/distill_v1.json
```

## Choosing the generator LLM (2026-10-02)

Same seed (same bin specs) and the same consistency filter for each model; 15 calls, 120 requested phrasings each, via Ollama on the RTX 3060.

| Model | Requests that pass the filter | Seconds per call | Notes |
| --- | --- | --- | --- |
| **llama3.1:8b** | **66%** | **5.0** | Used for v6 |
| gemma4:12b | 50% | 10.9 | Fails mostly on height and invented screw holes |
| qwen3.5-65k | 48% (6 calls) | 7.8 | Needs `"think": false`; skips required division counts |
| qwen3.5:4B | 0% | 2.8 | With thinking on, the answer goes to the `thinking` field and `response` is empty; with it off, output is garbled |

**Takeaway.** None of the installed models beats llama3.1:8b, and newer or larger didn't mean better at following "don't mention X" constraints. The filter makes a weaker generator cost time rather than label quality: a lower pass rate just means more calls. Any new model can be compared the same way before switching.

## Rendering status (2026-10-02)

Until 2026-10-02, no tool call had ever been turned into a bin; training and eval only compare arguments as text. What was wrong, and what's fixed:

| Problem | Status |
| --- | --- |
| `validate.py` passed anything, even `"style": "banana"`: with a relative library path, OpenSCAD 2021.01 rendered nothing and still exited 0 for a PNG | **Fixed.** Absolute library path, STL export, fails on a non-zero exit, `ERROR`/`WARNING` lines, or an empty STL; args are checked against the schema first |
| OpenSCAD 2021.01 can't parse gridfinity-rebuilt v2.0.0 (parser error in the library's own `gridfinity-rebuilt-bins.scad`) | **Fixed.** OpenSCAD 2026.10.01 snapshot AppImage in `tools/` (gitignored), Manifold backend: 0.3–0.6 s per bin |
| `tool_call_to_scad` output crashed in `cut_compartment_auto` | **Was the old OpenSCAD.** Renders correctly on 2026.10.01 |
| No pipeline renders anything (`generate.py` uses `dataset_gen/validator.py`, schema checks only) | Open |
| **"divided" with no counts rendered exactly like "solid"**: divisions defaulted to 1 × 1, one compartment (identical STL) | **Fixed** ([D9](decisions.md)): one compartment per grid square |

**Measured geometry** (`tests/test_validate.py`, all 21 pass): footprint `42 × n − 0.5` mm, overall height `7 × units + 3.55` mm. Magnets, screws, label tab, scoop and division counts each change the geometry; explicit `false` flags render identically to omitted ones.

```bash
.venv/bin/python -m pytest tests/ -v
.venv/bin/python scripts/validate.py --args '{"width":2,"depth":1,"height":4,"style":"scoop"}' --stl bin.stl
```

## Known eval weakness (fix in eval_v2)

In 15 of the 23 `divided_counts` rows, the requested counts equal one compartment per grid square (e.g. "4x3, 4 across and 3 deep"). Under D9, a model that never writes division counts still gets the same bin on those rows. hand_e6 (4-bit) wrote counts on only 5 of the 23. Strict scoring still catches it, but same-bin overstates division handling. eval_v2 should add rows whose counts differ from the grid.
