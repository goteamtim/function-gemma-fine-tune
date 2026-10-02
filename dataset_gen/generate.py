import json
import random
import time
from datetime import datetime
from pathlib import Path
from sampler import sample_params, edge_case_params
from prompts import build_prompt, REJECTION_EXAMPLES
from llm import generate_text
from validator import validate

# Always write relative to the repo root (two levels up from this script)
_REPO_ROOT = Path(__file__).parent.parent
_RUN_TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_FILE = _REPO_ROOT / "data" / f"synthetic_{_RUN_TIMESTAMP}.jsonl"

# One rejection example is injected every N tool-call examples
REJECTION_RATIO = 5

SYSTEM_MESSAGE = {"role": "developer", "content": "system_prompt"}


def build_example(user_text, params):
    """Happy-path example: user request that maps to a full tool call."""
    return {
        "messages": [
            SYSTEM_MESSAGE,
            {"role": "user", "content": user_text},
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "type": "function",
                        "function": {
                            "name": "generate_gridfinity_bin",
                            "arguments": params,
                        },
                    }
                ],
            },
        ]
    }


def build_rejection_example(user_text, assistant_text):
    """Rejection example: assistant declines with a helpful message, no tool call."""
    return {
        "messages": [
            SYSTEM_MESSAGE,
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text},
        ]
    }


def parse_llm_output(text):
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return [r for r in result if isinstance(r, str)]
        # Fallback: if the model wrapped the array in an object, find the first list value
        if isinstance(result, dict):
            for v in result.values():
                if isinstance(v, list):
                    strings = [r for r in v if isinstance(r, str)]
                    if strings:
                        return strings
        return []
    except Exception:
        return []


PHRASINGS_PER_PARAMS = 8  # n passed to build_prompt — 2 full cycles through all 4 phrasing styles


def main(num_samples=1400):
    """
    num_samples: target total tool-call examples in the output (excluding rejections).
    Edge cases are generated first and count toward this total.
    """
    # How many random param sets we need after the fixed edge cases
    edge_case_count = len(list(edge_case_params()))
    edge_examples = edge_case_count * PHRASINGS_PER_PARAMS
    remaining = max(0, num_samples - edge_examples)
    num_random_sets = max(0, -(-remaining // PHRASINGS_PER_PARAMS))  # ceiling div

    dataset = []
    tool_call_count = 0
    rejection_pool = list(REJECTION_EXAMPLES)  # copy so we can cycle
    random.shuffle(rejection_pool)
    rejection_idx = 0
    total_sets = edge_case_count + num_random_sets
    set_idx = 0
    t_start = time.monotonic()

    def log_progress(label):
        elapsed = time.monotonic() - t_start
        total_ex = len(dataset)
        rejections = total_ex - tool_call_count
        rate = total_ex / elapsed if elapsed > 0 else 0
        eta = (num_samples - tool_call_count) / rate if rate > 0 else float("inf")
        eta_str = f"{eta:.0f}s" if eta != float("inf") else "?"
        print(
            f"  [{set_idx:>{len(str(total_sets))}}/{total_sets}] "
            f"{tool_call_count}/{num_samples} tool-calls  "
            f"+{rejections} rejections  "
            f"{elapsed:.0f}s elapsed  ETA {eta_str}  ({label})"
        )

    def maybe_add_rejection():
        nonlocal rejection_idx
        if tool_call_count > 0 and tool_call_count % REJECTION_RATIO == 0:
            entry = rejection_pool[rejection_idx % len(rejection_pool)]
            dataset.append(build_rejection_example(entry["user"], entry["assistant"]))
            rejection_idx += 1

    print(f"Generating ~{num_samples} tool-call examples ({total_sets} LLM calls)...")

    # Edge cases first
    for params in edge_case_params():
        set_idx += 1
        try:
            validate(params)
        except (AssertionError, KeyError) as e:
            print(f"[WARN] edge case validation failed: {e} — {params}")
            continue

        prompt = build_prompt(params, n=PHRASINGS_PER_PARAMS)
        try:
            responses = parse_llm_output(generate_text(prompt))
        except Exception as e:
            print(f"[WARN] LLM call failed: {e}")
            continue

        for r in responses:
            dataset.append(build_example(r, params))
            tool_call_count += 1
            maybe_add_rejection()

        log_progress(f"edge case: {params['style']} {params['width']}x{params['depth']}x{params['height']}")

    # Random samples
    for _ in range(num_random_sets):
        set_idx += 1
        params = sample_params()
        try:
            validate(params)
        except (AssertionError, KeyError) as e:
            print(f"[WARN] sample validation failed: {e} — {params}")
            continue

        prompt = build_prompt(params, n=PHRASINGS_PER_PARAMS)
        try:
            responses = parse_llm_output(generate_text(prompt))
        except Exception as e:
            print(f"[WARN] LLM call failed: {e}")
            continue

        for r in responses:
            dataset.append(build_example(r, params))
            tool_call_count += 1
            maybe_add_rejection()

        log_progress(f"{params['style']} {params['width']}x{params['depth']}x{params['height']}")

    # Write JSONL
    Path(OUTPUT_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        for row in dataset:
            f.write(json.dumps(row) + "\n")

    elapsed_total = time.monotonic() - t_start
    rejections = sum(1 for ex in dataset if not any("tool_calls" in m for m in ex["messages"]))
    print(f"\nDone in {elapsed_total:.0f}s — {len(dataset)} examples ({len(dataset) - rejections} tool calls, {rejections} rejections) → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()