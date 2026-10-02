# Results on data/eval/eval_v1.jsonl (4bit)

| model | prompt | strict pass | same bin | 95% CI (same bin) | height acc | latency |
|---|---|---|---|---|---|---|
| base | canonical | 14.0% | 14.0% | 10%–19% | 5% | 5225 ms |
| hand_4bit_rerun | placeholder | 48.0% | 52.5% | 46%–59% | 73% | 4705 ms |
| hand_e6 | placeholder | 50.0% | 52.5% | 46%–59% | 76% | 4234 ms |
| hand_v1 | placeholder | 4.5% | 4.5% | 2%–8% | 53% | 6288 ms |
| hand_v1b | placeholder | 1.5% | 2.5% | 1%–6% | 35% | 8740 ms |
| synthetic_v1 | placeholder | 11.5% | 12.5% | 9%–18% | 28% | 5038 ms |
| synthetic_v2 | placeholder | 13.0% | 14.0% | 10%–19% | 55% | 4983 ms |
| synthetic_v3 | placeholder | 14.0% | 14.0% | 10%–19% | 23% | 5416 ms |
| synthetic_v4 | canonical | 13.5% | 13.5% | 9%–19% | 31% | 6123 ms |
| synthetic_v5 | canonical | 23.0% | 23.0% | 18%–29% | 27% | 4847 ms |
| v5data_4bit_rerun | canonical | 23.0% | 23.0% | 18%–29% | 27% | 6028 ms |

## Same-bin rate by tag

| model | reject | mm | mm_rounding | half_height | divided_counts | divided_nocounts | optional | negation | distractor | casual | words | natural |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 100% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 12% | 0% | 0% | 0% |
| hand_4bit_rerun | 43% | 7% | 0% | 60% | 39% | 67% | 68% | 67% | 50% | 75% | 50% | 54% |
| hand_e6 | 43% | 7% | 0% | 60% | 22% | 73% | 68% | 67% | 50% | 88% | 33% | 54% |
| hand_v1 | 21% | 0% | 0% | 0% | 0% | 6% | 0% | 0% | 0% | 0% | 0% | 0% |
| hand_v1b | 11% | 0% | 0% | 0% | 0% | 0% | 3% | 0% | 0% | 0% | 0% | 8% |
| synthetic_v1 | 57% | 0% | 0% | 0% | 4% | 0% | 3% | 33% | 25% | 0% | 0% | 0% |
| synthetic_v2 | 64% | 0% | 0% | 0% | 13% | 3% | 9% | 67% | 25% | 0% | 0% | 0% |
| synthetic_v3 | 68% | 0% | 0% | 10% | 0% | 3% | 3% | 0% | 12% | 12% | 0% | 0% |
| synthetic_v4 | 61% | 0% | 0% | 10% | 0% | 0% | 0% | 0% | 12% | 12% | 0% | 8% |
| synthetic_v5 | 68% | 3% | 14% | 60% | 4% | 0% | 9% | 33% | 25% | 25% | 0% | 8% |
| v5data_4bit_rerun | 68% | 3% | 14% | 60% | 4% | 0% | 9% | 33% | 25% | 25% | 0% | 8% |

_n per tag: reject 28, mm 29, mm_rounding 7, half_height 10, divided_counts 23, divided_nocounts 33, optional 34, negation 3, distractor 8, casual 8, words 6, natural 13_

## Breakdown

| model | exact | required_match | wrong_args | missed_tool_call | correct_rejection | false_positive |
|---|---|---|---|---|---|---|
| base | 0 | 0 | 19 | 153 | 28 | 0 |
| hand_4bit_rerun | 84 | 17 | 71 | 0 | 12 | 16 |
| hand_e6 | 88 | 18 | 66 | 0 | 12 | 16 |
| hand_v1 | 3 | 4 | 164 | 1 | 6 | 22 |
| hand_v1b | 0 | 7 | 165 | 0 | 3 | 25 |
| synthetic_v1 | 7 | 3 | 137 | 25 | 16 | 12 |
| synthetic_v2 | 8 | 19 | 107 | 38 | 18 | 10 |
| synthetic_v3 | 9 | 21 | 122 | 20 | 19 | 9 |
| synthetic_v4 | 10 | 40 | 119 | 3 | 17 | 11 |
| synthetic_v5 | 27 | 10 | 123 | 12 | 19 | 9 |
| v5data_4bit_rerun | 27 | 10 | 123 | 12 | 19 | 9 |
