# Results on data/eval/eval_v1.jsonl (bf16)

| model | prompt | strict pass | same bin | 95% CI (same bin) | height acc | latency |
|---|---|---|---|---|---|---|
| base | canonical | 11.5% | 12.0% | 8%–17% | 34% | 808 ms |
| distill_v1 | canonical | 84.5% | 87.5% | 82%–91% | 99% | 753 ms |
| hand_bf16 | placeholder | 47.0% | 50.0% | 43%–57% | 69% | 778 ms |
| hand_bf16_r64 | placeholder | 57.5% | 60.0% | 53%–67% | 80% | 786 ms |
| hand_bf16_r8 | placeholder | 34.5% | 38.0% | 32%–45% | 62% | 744 ms |
| hand_e6 | placeholder | 31.5% | 36.0% | 30%–43% | 59% | 697 ms |
| hand_full_lr1e-5 | placeholder | 38.5% | 42.5% | 36%–49% | 66% | 751 ms |
| hand_full_lr5e-5 | placeholder | 64.0% | 67.0% | 60%–73% | 80% | 744 ms |
| hand_v1 | placeholder | 12.0% | 13.5% | 9%–19% | 52% | 712 ms |
| hand_v1b | placeholder | 14.5% | 15.0% | 11%–21% | 49% | 768 ms |
| synthetic_v1 | placeholder | 16.5% | 18.0% | 13%–24% | 34% | 698 ms |
| synthetic_v2 | placeholder | 25.0% | 28.0% | 22%–35% | 54% | 694 ms |
| synthetic_v3 | placeholder | 29.5% | 29.5% | 24%–36% | 67% | 863 ms |
| synthetic_v4 | canonical | 17.5% | 27.5% | 22%–34% | 41% | 789 ms |
| synthetic_v5 | canonical | 22.5% | 28.5% | 23%–35% | 63% | 759 ms |
| v5data_bf16 | canonical | 34.0% | 34.5% | 28%–41% | 46% | 881 ms |
| v6_hand | canonical | 58.5% | 64.0% | 57%–70% | 82% | 784 ms |
| v6_mixed | canonical | 78.5% | 81.5% | 76%–86% | 96% | 792 ms |
| v6_mixed_r64 | canonical | 79.0% | 80.0% | 74%–85% | 95% | 796 ms |
| v6_synth | canonical | 69.5% | 71.5% | 65%–77% | 93% | 715 ms |

## Same-bin rate by tag

| model | reject | mm | mm_rounding | half_height | divided_counts | divided_nocounts | optional | negation | distractor | casual | words | natural |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 71% | 3% | 0% | 0% | 4% | 3% | 0% | 0% | 12% | 0% | 0% | 0% |
| distill_v1 | 64% | 83% | 86% | 90% | 91% | 100% | 100% | 100% | 62% | 75% | 100% | 100% |
| hand_bf16 | 43% | 3% | 0% | 40% | 26% | 64% | 68% | 67% | 25% | 50% | 33% | 46% |
| hand_bf16_r64 | 50% | 3% | 0% | 50% | 57% | 79% | 71% | 33% | 50% | 100% | 33% | 69% |
| hand_bf16_r8 | 46% | 3% | 0% | 30% | 30% | 39% | 26% | 33% | 25% | 38% | 17% | 38% |
| hand_e6 | 39% | 7% | 0% | 30% | 35% | 45% | 6% | 33% | 25% | 50% | 17% | 38% |
| hand_full_lr1e-5 | 50% | 3% | 0% | 30% | 39% | 45% | 41% | 67% | 50% | 50% | 17% | 31% |
| hand_full_lr5e-5 | 54% | 0% | 0% | 40% | 70% | 79% | 82% | 67% | 50% | 100% | 83% | 77% |
| hand_v1 | 18% | 0% | 0% | 20% | 13% | 15% | 0% | 67% | 12% | 12% | 0% | 23% |
| hand_v1b | 14% | 0% | 0% | 0% | 4% | 18% | 0% | 67% | 25% | 0% | 0% | 15% |
| synthetic_v1 | 39% | 0% | 0% | 30% | 9% | 15% | 0% | 67% | 12% | 12% | 17% | 15% |
| synthetic_v2 | 39% | 3% | 0% | 40% | 26% | 24% | 0% | 67% | 25% | 38% | 17% | 23% |
| synthetic_v3 | 43% | 0% | 0% | 20% | 9% | 6% | 18% | 33% | 12% | 62% | 17% | 54% |
| synthetic_v4 | 50% | 3% | 0% | 60% | 9% | 3% | 0% | 0% | 25% | 50% | 17% | 38% |
| synthetic_v5 | 61% | 3% | 0% | 70% | 13% | 0% | 3% | 33% | 12% | 38% | 17% | 54% |
| v5data_bf16 | 61% | 17% | 29% | 80% | 13% | 0% | 24% | 33% | 12% | 12% | 0% | 31% |
| v6_hand | 54% | 7% | 0% | 80% | 61% | 82% | 76% | 33% | 75% | 100% | 83% | 69% |
| v6_mixed | 54% | 69% | 43% | 90% | 83% | 97% | 94% | 0% | 75% | 88% | 83% | 85% |
| v6_mixed_r64 | 57% | 66% | 43% | 80% | 83% | 91% | 94% | 0% | 88% | 62% | 83% | 92% |
| v6_synth | 71% | 55% | 43% | 80% | 70% | 79% | 82% | 33% | 62% | 38% | 67% | 100% |

_n per tag: reject 28, mm 29, mm_rounding 7, half_height 10, divided_counts 23, divided_nocounts 33, optional 34, negation 3, distractor 8, casual 8, words 6, natural 13_

## Breakdown

| model | exact | required_match | wrong_args | missed_tool_call | correct_rejection | false_positive |
|---|---|---|---|---|---|---|
| base | 3 | 1 | 121 | 47 | 20 | 8 |
| distill_v1 | 151 | 8 | 6 | 7 | 18 | 10 |
| hand_bf16 | 82 | 22 | 68 | 0 | 12 | 16 |
| hand_bf16_r64 | 101 | 17 | 52 | 2 | 14 | 14 |
| hand_bf16_r8 | 56 | 20 | 96 | 0 | 13 | 15 |
| hand_e6 | 52 | 32 | 88 | 0 | 11 | 17 |
| hand_full_lr1e-5 | 63 | 17 | 90 | 2 | 14 | 14 |
| hand_full_lr5e-5 | 113 | 12 | 44 | 3 | 15 | 13 |
| hand_v1 | 19 | 9 | 144 | 0 | 5 | 23 |
| hand_v1b | 25 | 6 | 141 | 0 | 4 | 24 |
| synthetic_v1 | 22 | 6 | 144 | 0 | 11 | 17 |
| synthetic_v2 | 39 | 21 | 112 | 0 | 11 | 17 |
| synthetic_v3 | 47 | 39 | 86 | 0 | 12 | 16 |
| synthetic_v4 | 21 | 31 | 96 | 24 | 14 | 14 |
| synthetic_v5 | 28 | 27 | 93 | 24 | 17 | 11 |
| v5data_bf16 | 51 | 17 | 93 | 11 | 17 | 11 |
| v6_hand | 102 | 22 | 48 | 0 | 15 | 13 |
| v6_mixed | 142 | 15 | 10 | 5 | 15 | 13 |
| v6_mixed_r64 | 142 | 11 | 10 | 9 | 16 | 12 |
| v6_synth | 119 | 14 | 15 | 24 | 20 | 8 |
