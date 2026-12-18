# Decision log

Newest last. Each entry: what we decided, why, what we rejected, and what would make us revisit it.

---

## D1 — One frozen eval set: `data/eval/eval_v1.jsonl` (2026-10-02)

**Decision.** Score every checkpoint, the base model and any future baseline on one 200-example set that doesn't change. Mistakes found later go into an `eval_v2.jsonl`, and everything is re-scored on it.

**Why.** The golden set grew from 50 to 75 examples between v4 and v5, so old pass rates weren't comparable. At 50 examples, a score is only good to about ±14 points; at 200, about ±6.

**How it was built.** The 75 golden examples, minus 4 found verbatim in training data, plus 129 new ones covering what the golden set lacked: mm heights, division counts, typos, distractor numbers, negations, and range edges. Labeling rules are in `data/eval/README.md`.

**Status.** The 129 new examples were drafted by Claude and still need Tim's review (`data/eval/eval_v1_review.md`).

**Rejected.** Continuing to grow `golden_examples.jsonl` in place, because every change invalidates all earlier numbers.

**Revisit if** the review finds labeling errors. Fix them in v2 and re-score; don't edit v1.

---

## D2 — Report strict pass rate and same-bin rate (2026-10-02)

**Decision.** Keep the strict metric (exact arguments or correct rejection) and add same-bin: whether the call renders the same bin (`_rendered_form` in `scripts/inference.py`).

**Why.** Strict scoring fails calls that produce the identical bin, e.g. an explicit `"magnet_holes": false`, or division counts on a solid bin. A frontier-model baseline will spell out defaults, so comparing it with strict alone would be unfair. Same-bin is the user-facing question: did they get the bin they asked for?

**Revisit if** a case comes up where same-bin calls two different bins equal.

---

## D3 — Score each checkpoint with the developer message it was trained on (2026-10-02)

**Decision.** `inference.py --system-prompt {canonical, placeholder, legacy}`.

- `placeholder` (the literal string `system_prompt`) for hand_* and synthetic_v1–v3
- `canonical` for synthetic_v4, synthetic_v5 and the base model

**Why.** `finetune.py` trains on the messages as written, and only `prepare_dataset.py` replaces the placeholder. The models trained on raw files therefore saw the literal placeholder. Before this, every model was scored with a third, short prompt it had never seen.

**Kept.** `legacy` reproduces the old `runs/` numbers.

---

## D4 — System prompt lives in `schema/gridfinity_tool.py` (2026-10-02)

**Decision.** Move `SYSTEM_PROMPT` out of `prepare_dataset.py` into the schema module, next to the tool definition, and import it in both places.

**Why.** The prompt used for training and the one used for eval drifted apart (D3). With one constant, that can't happen again.

---

## D5 — Stop generation at the end of the tool call (2026-10-02)

**Decision.** Generation stops at `<end_of_turn>` or `<start_function_response>`, and `max_new_tokens=256` is enforced again.

**Why.** After `<end_function_call>`, FunctionGemma emits `<start_function_response>` and waits for the tool's output. Without a stop there, it kept generating, which took 4–34 s per prompt. Everything the parser needs comes before the stop, so scores can't change.

---

## D6 — Past checkpoints are judged in 4-bit; bf16 is a second column (2026-10-02)

**Decision.** For checkpoints trained with QLoRA, the "as trained" score is 4-bit inference (`--precision 4bit`). bf16-merged scores are also reported.

**Why.** The adapters were trained against the 4-bit base. Merging into bf16 changes the model: hand_e6 goes from 52.5% to 36.0% and synthetic_v5 from 23.0% to 28.5% (same-bin, D9 rule) (see [quantization-and-lora](concepts/quantization-and-lora.md#the-merge-mismatch)).

**Note.** `inference.py` defaults to `--precision bf16`, because that's how v6 onward will be trained and shipped (D7).

---

## D7 — Train plain LoRA in bf16, not QLoRA (2026-10-02)

**Decision.** `scripts/finetune.py --precision bf16` (now the default): the base stays in bf16 (`unsloth/functiongemma-270m-it`), with the same LoRA rank and target modules. `--precision 4bit` reproduces the April QLoRA setup on the pre-quantized base.

**Why.** Training, eval, Hugging Face upload and demo all use one set of weights, and merging is exact. The cost is negligible: the base model needs 536 MB in bf16, and 4-bit only saved ~130 MB, because the 167.8M embedding weights aren't quantized anyway.

**Status.** Approved by Tim on 2026-10-02. First test: retrain the hand and v5 data in both precisions, changing nothing else (see [experiments](experiments.md#d7-test-bf16-lora-vs-qlora-on-the-same-data)).

---

## D8 — mm in a request means height without the stacking lip (2026-10-02)

**Decision.** Convert mm heights with the schema's rule, `round(mm / 7 * 2) / 2`, treating the mm as the bin's height **without** the stacking lip. "28mm tall" is height 4, which prints 31.55 mm tall overall.

**Why.** It matches the library (`fromGridfinityUnits(u) = u * 7`, lip excluded) and the tool schema the models were trained with, and keeps every eval_v1 label and past result valid.

**Rejected.** Treating mm as the overall printed height: more natural for a user holding a ruler, but it would relabel every mm row in eval_v1 and change the schema text the models see.

**Consequence.** A request for "a 30mm tall bin" prints about 35 mm tall (height 4.5 → 7 × 4.5 + 3.55). The demo should show the overall height so this is visible.

**Revisit if** user testing shows people expect overall height.

---

## D9 — "Divided" with no counts renders one compartment per grid square (2026-10-02)

**Decision.** `effective_divisions()` in `schema/gridfinity_tool.py`, used by both the renderer (`tool_call_to_scad`) and the same-bin metric:

- not divided → 1 × 1
- divided, no counts → `width × depth` compartments (each capped at the schema max of 8)
- divided, one count → that axis as asked, the other left whole ("3 columns" on a 3x3 is 3 × 1, not 3 × 3)

**Why.** Before this, divisions defaulted to 1 × 1, so "a 2x2 bin with compartments" rendered byte-for-byte the same as a solid bin: no dividers at all. That affected the 33 `divided_nocounts` eval rows. One compartment per grid square is how Gridfinity bins are usually split.

**Also.** Same-bin now compares exactly what the renderer uses (dimensions, scoop or not, divisions, flags) and requires the prediction to pass the schema. A test renders each case and checks the metric agrees with the geometry (`tests/test_validate.py`).

**Not changed.** The tool schema text the models see, and every eval label. Only rendering and the same-bin score changed; saved results were recomputed without rerunning models.

**Rejected.** Divisions along the width only (`width × 1`), and leaving 1 × 1.

**Caveat.** 15 of the 23 `divided_counts` eval rows ask for exactly one per grid square, so same-bin now overstates division handling for models that never write counts (see [experiments](experiments.md#known-eval-weakness-fix-in-eval_v2)).

---

## D10 — Never pick checkpoints with eval data (2026-10-02)

**Decision.** `--val_data` (which turns on `load_best_model_at_end`, keeping the epoch with the lowest validation loss) only ever points at a split of the training data, such as `data/val.jsonl`. Never at the golden set or `data/eval/`.

**Why.** hand_e6 was trained with `--val_data data/golden_examples.jsonl` (`runs/train_20260409_074734.json`), so its saved checkpoint was the epoch that did best on the golden set at the time (50 examples). Most of those are now in eval_v1. That's mild leakage: the model was picked partly for how well it does on test questions, which can inflate its eval_v1 score.

**Check.** The D7 reruns of the hand data use no validation set and keep the final epoch, which shows how much of hand_e6's 52.5% depended on that selection.

---

## D11 — Train on a pinned stack: `requirements-train.txt` (2026-10-02)

**Decision.** Training runs in `.venv-april`, built from `requirements-train.txt`: unsloth 2026.4.4, unsloth-zoo 2026.4.4, PEFT 0.18.1, torch 2.10.0, torchao 0.17.0, bitsandbytes 0.49.2, TRL 0.24.0, transformers 5.5.0. Inference and eval stay in `.venv` (current versions), where every result so far was scored.

**Why.** The first D7 run used `.venv` (unsloth 2026.9.14, PEFT 0.21.2, torch 2.12.1) and **diverged**: loss rose 5.72 → 15.2 → 26.4 over 6 epochs on the hand data, where April's run fell 3.52 → 0.099. On the pinned stack, the same command reproduces April's loss curve digit for digit (3.515, 1.611, 0.6028, 0.1894, …, 0.09882). The original `requirements.txt` had no versions, so the April environment had to be rebuilt from the framework versions saved in each checkpoint's `README.md` and the wheels left in uv's cache.

**Also.** Unsloth writes generated trainer code to `unsloth_compiled_cache/` in the working directory. After switching versions, delete it so it's regenerated.

**Revisit if** a newer stack is needed. Then find which package causes the divergence (unsloth, PEFT or torch), by changing one at a time against this baseline.

---

## D12 — v6 synthetic data: realistic distributions, and three generator bugs fixed (2026-10-02)

**Bugs found in the v4/v5 generator (`dataset_gen/`).**

1. **Every divided bin without counts was silently dropped.** `validator.py` required both `divisions_x` and `divisions_y` on divided bins, so the ~40% the sampler generated without counts failed validation and were skipped with a warning lost in the progress output. v5's data has 288 divided examples, all with both counts, which explains its 0% on `divided_nocounts`. The hand data has 42 without counts, and the hand models score 64–73% there.
2. **Labels claimed division counts the request never stated.** The prompt said counts should appear in "some requests", while "others may just say 'divided'", but every request was labeled with the counts. That teaches the model to invent counts.
3. **Heights were unrealistic.** Uniform from 1–20 in 0.5 steps meant half the labels ended in .5 and most were taller than anyone asks for. v5 models add .5 (4-bit) or overshoot by about 2 (bf16).

**Decision.**

- **Heights:** 70% whole numbers 2–6; 10% 1 or 7–12; 12% halves (1.5–6.5); 8% 13–20 (`sample_height` in `sampler.py`).
- **Footprints:** weighted toward small bins: 1–3 units make up 54%.
- **Divided:** 35% no counts, 20% one axis only, 45% both axes. The validator allows all three.
- **Prompts:** every request must state exactly the counts in its label. The rows-only case never uses "N deep", which reads as the bin's depth.
- **mm phrasing:** mm heights are any whole mm that converts back to the label under the schema rule (`mm_for_height`), not only multiples of 7.
- **Consistency filter (`text_matches` in `generate.py`):** drop any LLM request that doesn't state the label's width, depth and height (as digits, words or mm), its division counts (next to a division word), or exactly its optional features. Drop counts are printed per reason.

**Not tuned on eval_v1.** The distributions come from what's realistic for Gridfinity bins, not from eval_v1's rows; the eval set stays a held-out test.

---

## D13 — Train v6 with full fine-tuning at lr 5e-5 (2026-10-02)

**Decision.** v6 trains every weight in bf16 (`scripts/finetune.py --full --lr 5e-5`), 6 epochs, final epoch kept.

**Why.** On the hand data it scored 67.0% same-bin (60–73%), against 50.0% (43–57%) for the LoRA r = 16 setup used until now, at the same training time (~3.5 min) and latency (~0.75 s). The intervals don't overlap.

**Rejected.** LoRA r = 64 (60.0%): close, and possibly better with its own learning rate, but not tuned yet. LoRA r = 16: the old default.

**Note.** The capacity sweep contradicted the prediction made before it ran (that r = 64 would land within noise of r = 16). That's why it was run instead of assumed.

**Revisit if** v6 data changes the picture, e.g. full fine-tuning overfits the larger mixed dataset. Then compare against r = 64.

---

## D14 — Next: distill gemma4:12b into the 270M model (2026-12-17)

**Decision.** The next training data is labeled by gemma4:12b (the teacher) instead of by the sampler, and FunctionGemma 270M (the student) is fine-tuned on it. See [concepts/distillation.md](concepts/distillation.md).

**Why.** The [baselines](experiments.md#off-the-shelf-baselines-llama318b-and-gemma412b-2026-12-17) showed gemma4:12b at 97.0% same-bin (94–99%) with no fine-tuning, against v6_mixed's 81.5% (76–86%). "Fine-tuned 270M gets 81.5%" no longer answers "why not just use gemma?". "How much of a 12B model's accuracy fits in 270M?" does. A teacher can also label requests the D12 consistency filter has to drop, such as negations (v6_mixed: 0/3 on that tag; gemma4: 3/3).

**Rejected.**
- *Ship v6 as is, framed as the cost tradeoff* (536 MB vs 4.9 GB for llama3.1:8b, at 81.5% vs 86.5%): honest, but a weaker story.
- *Logit distillation*: needs the teacher's full token probabilities, which Ollama doesn't return, and a custom loss.
- *llama3.1:8b as teacher*: 86.5%, and 12 invented calls on eval_v1 (gemma4: 0).

**Constraints.** No eval_v1 prompt goes to the teacher (D10). Teacher answers are normalized to this project's label conventions before training (gemma4 writes defaults like `"magnet_holes": false` explicitly).

**Revisit if** the distilled student doesn't beat v6_mixed. Then ship v6 with the cost-tradeoff framing.
