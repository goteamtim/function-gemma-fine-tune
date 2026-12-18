# Results on data/eval/eval_v1.jsonl (ollama)

| model | prompt | strict pass | same bin | 95% CI (same bin) | height acc | latency |
|---|---|---|---|---|---|---|
| gemma4-12b | canonical | 94.0% | 97.0% | 94%–99% | 100% | 9720 ms |
| llama3.1-8b | canonical | 83.0% | 86.5% | 81%–91% | 99% | 1184 ms |

## Same-bin rate by tag

| model | reject | mm | mm_rounding | half_height | divided_counts | divided_nocounts | optional | negation | distractor | casual | words | natural |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma4-12b | 79% | 97% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| llama3.1-8b | 25% | 86% | 71% | 100% | 91% | 97% | 97% | 100% | 88% | 100% | 83% | 100% |

_n per tag: reject 28, mm 29, mm_rounding 7, half_height 10, divided_counts 23, divided_nocounts 33, optional 34, negation 3, distractor 8, casual 8, words 6, natural 13_

## Breakdown

| model | exact | required_match | wrong_args | missed_tool_call | correct_rejection | false_positive |
|---|---|---|---|---|---|---|
| gemma4-12b | 166 | 6 | 0 | 0 | 22 | 6 |
| llama3.1-8b | 159 | 10 | 3 | 0 | 7 | 21 |
