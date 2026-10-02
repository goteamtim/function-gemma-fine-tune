"""
Summarize eval result JSONs into a markdown table, overall and per tag.

Usage:
    python scripts/summarize_results.py results/eval_v1/bf16 > results/eval_v1/bf16/summary.md
"""

import json
import math
import sys
from pathlib import Path

EVAL = "data/eval/eval_v1.jsonl"
TAGS = ["reject", "mm", "mm_rounding", "half_height", "divided_counts", "divided_nocounts",
        "optional", "negation", "distractor", "casual", "words", "natural"]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for k successes out of n."""
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half


def main(results_dir: str):
    tags_by_index = [json.loads(line)["meta"]["tags"] for line in open(EVAL)]
    runs = [(p.stem, json.load(open(p))) for p in sorted(Path(results_dir).glob("*.json"))]

    print(f"# Results on {EVAL} ({Path(results_dir).name})\n")
    print("| model | prompt | strict pass | same bin | 95% CI (same bin) | height acc | latency |")
    print("|---|---|---|---|---|---|---|")
    for name, r in runs:
        lo, hi = wilson(r["same_bin"], r["total_examples"])
        height = r["param_accuracy"].get("height", {}).get("accuracy", 0)
        print(f"| {name} | {r['system_prompt']} | {r['pass_rate']:.1%} | {r['same_bin_rate']:.1%} "
              f"| {lo:.0%}–{hi:.0%} | {height:.0%} | {r['mean_latency_ms']:.0f} ms |")

    print("\n## Same-bin rate by tag\n")
    print("| model | " + " | ".join(TAGS) + " |")
    print("|---|" + "---|" * len(TAGS))
    for name, r in runs:
        cells = []
        for tag in TAGS:
            rows = [x for x in r["results"] if tag in tags_by_index[x["index"]]]
            cells.append(f"{sum(x['same_bin'] for x in rows) / len(rows):.0%}" if rows else "–")
        print(f"| {name} | " + " | ".join(cells) + " |")
    counts = {t: sum(t in tags for tags in tags_by_index) for t in TAGS}
    print("\n_n per tag: " + ", ".join(f"{t} {n}" for t, n in counts.items()) + "_")

    print("\n## Breakdown\n")
    kinds = list(runs[0][1]["breakdown"]) if runs else []
    print("| model | " + " | ".join(kinds) + " |")
    print("|---|" + "---|" * len(kinds))
    for name, r in runs:
        print(f"| {name} | " + " | ".join(str(r["breakdown"][k]) for k in kinds) + " |")


if __name__ == "__main__":
    main(sys.argv[1])
