"""
Prepare the Gridfinity training dataset for fine-tuning.

Usage:
    python scripts/prepare_dataset.py                          # uses defaults
    python scripts/prepare_dataset.py data/examples.jsonl     # explicit input
    python scripts/prepare_dataset.py data/my.jsonl data/ --seed 99 --val_split 0.1

Steps performed:
  1. Strip comment lines (starting with //) and blank lines from the seed file.
  2. Replace the exact placeholder string "system_prompt" in every system
     message with SYSTEM_PROMPT defined below.  Edit that constant and rerun
     to regenerate all training data with an updated system prompt — no need
     to touch individual examples.
  3. Shuffle with a fixed random seed and write an 80/20 train/val split to
     data/train.jsonl and data/val.jsonl (or the specified output directory).
"""

import argparse
import json
import random
from pathlib import Path

# ---------------------------------------------------------------------------
# Edit this constant and rerun the script to update the system prompt across
# all training examples in one pass.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a Gridfinity bin generator. "
    "Extract parameters from the user's description and call generate_gridfinity_bin. "
    "Required parameters: width (integer, 1–10 grid units), depth (integer, 1–10 grid units), "
    "height (number, 1–20 height units, fractional values like 3.5 are allowed), "
    "style (one of: solid, scoop, divided). "
    "If style is divided, also include divisions_x and/or divisions_y if the user specifies them. "
    "Optional parameters include magnet_holes (boolean), screw_holes (boolean), and label_tab (boolean). "
    "If you cannot determine all required parameters, do not call the tool."
)
# ---------------------------------------------------------------------------


def load_examples(input_path: Path) -> list[dict]:
    """Read the seed JSONL, skipping comment lines and blank lines."""
    examples = []
    with open(input_path, encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("//"):
                continue
            examples.append(json.loads(stripped))
    return examples


def inject_system_prompt(examples: list[dict]) -> list[dict]:
    """
    Replace only the exact placeholder string 'system_prompt' in system
    messages.  Any example that already carries a real system message is left
    untouched.
    """
    result = []
    for ex in examples:
        messages = []
        for msg in ex.get("messages", []):
            if msg.get("role") == "developer" and msg.get("content") == "system_prompt":
                msg = {**msg, "content": SYSTEM_PROMPT}
            messages.append(msg)
        result.append({**ex, "messages": messages})
    return result


def write_jsonl(path: Path, examples: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean, inject system prompt, and split the Gridfinity dataset."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="data/examples.jsonl",
        help="Path to the seed JSONL file (default: data/examples.jsonl)",
    )
    parser.add_argument(
        "output_dir",
        nargs="?",
        default="data",
        help="Directory to write train.jsonl and val.jsonl (default: data/)",
    )
    parser.add_argument(
        "--val_split",
        type=float,
        default=0.2,
        help="Fraction of examples held out for validation (default: 0.2)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible splits (default: 42)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)

    examples = load_examples(input_path)
    print(f"Loaded {len(examples)} examples from {input_path}")

    examples = inject_system_prompt(examples)

    rng = random.Random(args.seed)
    rng.shuffle(examples)

    n_val = max(1, round(len(examples) * args.val_split))
    val_examples = examples[:n_val]
    train_examples = examples[n_val:]

    train_path = output_dir / "train.jsonl"
    val_path = output_dir / "val.jsonl"

    write_jsonl(train_path, train_examples)
    write_jsonl(val_path, val_examples)

    print(f"Train: {len(train_examples)} examples  →  {train_path}")
    print(f"Val:   {len(val_examples)} examples  →  {val_path}")


if __name__ == "__main__":
    main()
