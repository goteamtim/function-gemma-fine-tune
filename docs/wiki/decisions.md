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

**Why.** The adapters were trained against the 4-bit base. Merging into bf16 changes the model: hand_e6 goes from 50.0% to 31.5% and synthetic_v5 from 23.0% to 29.0% (see [quantization-and-lora](concepts/quantization-and-lora.md#the-merge-mismatch)).

**Note.** `inference.py` defaults to `--precision bf16`, because that's how v6 onward will be trained and shipped (D7).

---

## D7 — v6 trains plain LoRA in bf16, not QLoRA (proposed, 2026-10-02)

**Proposal.** `load_in_4bit=False` in `scripts/finetune.py`, with the same LoRA rank and target modules.

**Why.** Training, eval, Hugging Face upload and demo all use one set of weights, and merging is exact. The cost is negligible: the base model needs 536 MB in bf16, and 4-bit only saved ~130 MB, because the 167.8M embedding weights aren't quantized anyway.

**Status.** Not yet run. Confirm before training v6.

---

## D8 — mm in a request means height without the stacking lip (2026-10-02)

**Decision.** Convert mm heights with the schema's rule, `round(mm / 7 * 2) / 2`, treating the mm as the bin's height **without** the stacking lip. "28mm tall" is height 4, which prints 31.55 mm tall overall.

**Why.** It matches the library (`fromGridfinityUnits(u) = u * 7`, lip excluded) and the tool schema the models were trained with, and keeps every eval_v1 label and past result valid.

**Rejected.** Treating mm as the overall printed height: more natural for a user holding a ruler, but it would relabel every mm row in eval_v1 and change the schema text the models see.

**Consequence.** A request for "a 30mm tall bin" prints about 35 mm tall (height 4.5 → 7 × 4.5 + 3.55). The demo should show the overall height so this is visible.

**Revisit if** user testing shows people expect overall height.
