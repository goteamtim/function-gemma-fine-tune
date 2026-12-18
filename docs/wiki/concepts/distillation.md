# Distillation

How a 270M model can learn from a 12B one, and why that's the next step after the [baselines](../experiments.md#off-the-shelf-baselines-llama318b-and-gemma412b-2026-12-17) showed gemma4:12b at 97.0% same-bin against v6_mixed's 81.5%. Every number here comes from this repo.

## The idea: a student copies a teacher

**Distillation** trains a small **student** model to reproduce what a large **teacher** model does. The teacher already does the task well. Instead of learning from labels written by hand or by rules, the student learns from the teacher's answers.

Here:

| Role | Model | Size | Same-bin on eval_v1 | Latency |
| --- | --- | --- | --- | --- |
| Teacher | gemma4:12b (Ollama, Q4) | 7.6 GB | 97.0% (94–99%) | 9.7 s |
| Student | FunctionGemma 270M | 536 MB | 81.5% today (v6_mixed) | 0.8 s |

The question distillation answers: **how much of the teacher's 97% fits into a model that's 14× smaller and 12× faster?**

## Distillation vs fine-tuning

They aren't alternatives. **Fine-tuning is how weights get updated. Distillation is where the training answers come from.**

The common form of distillation is just fine-tuning on answers a teacher wrote. [`scripts/finetune.py`](../../../scripts/finetune.py) doesn't change at all; only the data does.

## Two ways to distill

### 1. Train on the teacher's answers (sequence-level)

1. Collect many **inputs**: bin requests, messy phrasings, negations, off-topic questions.
2. Send each to the teacher and record its **answer**: a tool call or a refusal.
3. Drop answers that are clearly wrong (e.g. they fail the schema check).
4. Fine-tune the student on the input/answer pairs, exactly as v6 was trained.

The student only ever sees the teacher's final answer, one token sequence per input. This works with any teacher you can call, including Ollama.

### 2. Match the teacher's probabilities (logit distillation)

The original method (Hinton et al., 2015). At every token, a model produces a probability for every token in its vocabulary. Normal training only says "the right next token was `4`". Logit distillation trains the student to match the teacher's whole distribution: say, `4` at 80%, `3.5` at 15%, `5` at 4%. Those near-misses carry extra information (the teacher's "dark knowledge"): `3.5` is a plausible height, `banana` isn't.

The loss is a KL divergence between the two distributions, usually softened with a temperature so the small probabilities count.

**Why this project uses form 1.** Logit distillation needs the teacher's full distribution at every token (Ollama's API doesn't return it), a custom training loss, and, in practice, a shared tokenizer, so that "token 4,512" means the same text to both models.

## You've already used a large model, in the other role

v6's synthetic data also came from a large model (llama3.1:8b), but that wasn't distillation:

| | Who writes the request | Who writes the correct answer |
| --- | --- | --- |
| **v6 synthetic data** ([D12](../decisions.md)) | llama3.1:8b | The sampler ([`dataset_gen/sampler.py:22`](../../../dataset_gen/sampler.py#L22)): it picks the bin specs first, so the label is right by construction |
| **Distillation** | You, the sampler, or any source | **The teacher** |

In v6, the large model was the **writer**: it turned known specs into natural sentences. In distillation, it's the **labeler**: it decides what the right answer is.

### Why that matters here: negation

Because v6 labels came first, any sentence that didn't match its label had to be thrown away. The consistency filter does that at [`dataset_gen/generate.py:117-118`](../../../dataset_gen/generate.py#L117-L118):

```python
for key, word in _FEATURE_WORDS.items():
    checks[key] = bool(params.get(key)) == (word in t)
```

"no magnets" contains "magnet" while the label has no magnets, so the check fails and the example is dropped. **No negated request ever reached training**, and v6_mixed scores 0/3 on the `negation` tag, turning "no magnets" into `magnet_holes: true`.

A teacher can label any sentence, so negations can stay. gemma4:12b gets 3/3 on that tag.

## The catches

- **The student inherits the teacher's mistakes**, and it won't be more accurate than the teacher. gemma4's 6 eval misses are all out-of-range requests it built anyway (12x2, 25 tall). Schema validation catches every one, and it never invented a missing value. Compare llama3.1:8b, which invented 12 (e.g. "How do I assemble a gridfinity bin?" → a 5x3x10 bin): a worse teacher.
- **The teacher has its own conventions.** Asked for "2x2 bin, 3 tall, solid, no magnets please", gemma4 returns `"magnet_holes": false`. This project's labels leave defaults out. Both render the same bin, but a student trained on raw teacher output would learn to spell defaults out, which fails strict scoring ([D2](../decisions.md)). Normalize teacher answers to the project's label conventions ([D8](../decisions.md), [D9](../decisions.md)) before training.
- **Never send eval_v1 prompts to the teacher** ([D10](../decisions.md)). Training on the teacher's answers to test questions is [leakage](evaluation.md#trap-2-leakage): the score would measure memory, not skill.
- **It's slow.** At 9.7 s per answer with reasoning on, 2,000 inputs take ~5.4 hours on the RTX 3060. Turning reasoning off (`"think": false`) is faster, but its accuracy hasn't been measured.
- **The student has a ceiling.** The [capacity sweep](../experiments.md#capacity-sweep-lora-rank-and-full-fine-tuning) showed that 270M parameters are a real limit on this task. Where the distilled student lands is a result either way.

## Try it

Run from the repo root. Each takes seconds to a minute.

1. **See the teacher's habits.** Ask gemma4 a negated request and look at the arguments. Predict first: will it include `magnet_holes` at all?
   ```bash
   .venv/bin/python -c "
   import sys, json; sys.path.insert(0, 'scripts')
   from baseline_ollama import chat
   print(json.dumps(chat('gemma4:12b', '2x2 bin, 3 tall, solid, no magnets please').get('tool_calls')))"
   ```
2. **Compare to the student.** Same request through v6_mixed:
   ```bash
   .venv/bin/python scripts/inference.py --model output/v6_mixed --prompt "2x2 bin, 3 tall, solid, no magnets please"
   ```
3. **Find the teacher's mistakes.** List every row gemma4 got wrong, and decide which a schema check would catch:
   ```bash
   .venv/bin/python -c "
   import json
   for r in json.load(open('results/eval_v1/ollama/gemma4-12b.json'))['results']:
       if not r['same_bin']: print(r['user'], '->', r['predicted_args'])"
   ```
4. **Reasoning on vs off.** Rerun exercise 1 with `"think": False` added to the request body in `chat` ([`scripts/baseline_ollama.py:27`](../../../scripts/baseline_ollama.py#L27)). Does the answer change? How much faster is it?

Unload the teacher afterwards so it doesn't hold the GPU: `ollama stop gemma4:12b`.
