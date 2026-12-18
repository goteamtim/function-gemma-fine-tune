"""
Distillation (D14): have a teacher model label requests, then turn its answers into training data
for the 270M student. See docs/wiki/concepts/distillation.md.

Two steps:

    # 1. Label. Appends one line per request to the raw file and resumes where it stopped,
    #    so it can be interrupted (Ctrl-C) and restarted at any time.
    .venv/bin/python dataset_gen/distill.py label --limit 20

    # 2. Build training data from whatever has been labeled so far.
    .venv/bin/python dataset_gen/distill.py build

Requests come from the existing data files' user messages, most useful first, plus negated
variants of v6 requests ("..., no magnets"), which the D12 consistency filter kept out of v6.
eval_v1 and golden_examples.jsonl (70 of its 75 rows are in eval_v1) never go to the teacher (D10).
"""

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from baseline_ollama import chat  # noqa: E402
from inference import coerce_types, validate_args  # noqa: E402

TEACHER = "gemma4:12b"
RAW = ROOT / "data/distill/teacher_raw.jsonl"
OUT = ROOT / "data/distill/distilled.jsonl"

# Labeled in this order, so a partial run holds the most useful requests
SOURCES = [
    "data/examples.jsonl",            # hand-written
    "data/synthetic_v6.jsonl",        # D12 generator, realistic distributions
    "NEGATIONS",                      # negated variants, built below
    "data/synthetic_v3.jsonl",
    "data/synthetic_20260410_105407.jsonl",  # v5
    "data/synthetic_v2.jsonl",
    "data/synthetic_v1.jsonl",
]
EXCLUDE = ["data/eval/eval_v1.jsonl", "data/golden_examples.jsonl"]

NEGATIONS = ["no magnets", "without magnet holes", "skip the magnets", "no screw holes",
             "without screws", "no label tab", "don't add a label tab", "no labels",
             "no magnets or screws", "without magnets, screws or a label"]
NUM_NEGATIONS = 300

# Short fixed refusals. Only the decision (call or not) is scored, and the teacher's own refusals
# are long markdown a 270M student would waste tokens copying.
REFUSAL = ("I can only generate Gridfinity bins, and I need the width, depth, height and style. "
           "Please describe the bin you'd like.")
# For teacher calls that fail the schema (out-of-range values): eval_v1 expects a refusal.
OUT_OF_RANGE = ("Width and depth must be 1–10 grid units and height 1–20 height units. "
                "Please choose a size in range.")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def read_rows(path: str) -> list[dict]:
    rows = []
    for line in open(ROOT / path):
        line = line.strip()
        if line and not line.startswith("//"):
            rows.append(json.loads(line))
    return rows


def user_msg(row: dict) -> str:
    return next(m["content"] for m in row["messages"] if m["role"] == "user")


def negated_requests() -> list[str]:
    """v6 tool-call requests with no optional features, plus a negated feature phrase."""
    rows = [r for r in read_rows("data/synthetic_v6.jsonl") if r["messages"][-1].get("tool_calls")]
    plain = [user_msg(r) for r in rows
             if not any(k in r["messages"][-1]["tool_calls"][0]["function"]["arguments"]
                        for k in ("magnet_holes", "screw_holes", "label_tab"))]
    rng = random.Random(42)
    picked = rng.sample(plain, min(NUM_NEGATIONS, len(plain)))
    return [f"{text.rstrip('.!? ')}, {rng.choice(NEGATIONS)}" for text in picked]


def collect_requests() -> list[str]:
    excluded = {norm(user_msg(r)) for path in EXCLUDE for r in read_rows(path)}
    seen, requests = set(), []
    for source in SOURCES:
        texts = negated_requests() if source == "NEGATIONS" else [user_msg(r) for r in read_rows(source)]
        for text in texts:
            key = norm(text)
            if key not in seen and key not in excluded:
                seen.add(key)
                requests.append(text)
    return requests


def label(limit: int | None, think: bool | None):
    requests = collect_requests()
    RAW.parent.mkdir(parents=True, exist_ok=True)
    done = {norm(json.loads(line)["user"]) for line in open(RAW)} if RAW.exists() else set()
    todo = [r for r in requests if norm(r) not in done][:limit]
    print(f"{len(requests)} requests, {len(done)} already labeled, labeling {len(todo)} with {TEACHER}")

    with open(RAW, "a") as f:
        for i, text in enumerate(todo, 1):
            t0 = time.perf_counter()
            message = chat(TEACHER, text, think=think)
            seconds = round(time.perf_counter() - t0, 2)
            f.write(json.dumps({"user": text, "message": message, "seconds": seconds, "think": think}) + "\n")
            f.flush()
            calls = message.get("tool_calls") or []
            answer = json.dumps(calls[0]["function"]["arguments"]) if calls else "(no call)"
            print(f"[{i}/{len(todo)}] {seconds:5.1f}s | {text[:50]:50s} -> {answer[:80]}")


def normalize(args: dict) -> dict:
    """Match this project's label conventions: omit false flags and unused divisions, whole heights as ints."""
    out = {}
    for k, v in coerce_types(args).items():
        if v is False:
            continue
        if k in ("divisions_x", "divisions_y") and args.get("style") != "divided":
            continue
        if k == "height" and float(v).is_integer():
            v = int(v)
        out[k] = v
    return out


def build():
    counts = {"tool_call": 0, "teacher_rejection": 0, "out_of_range_rejection": 0, "skipped_empty": 0}
    with open(OUT, "w") as f:
        for line in open(RAW):
            item = json.loads(line)
            calls = item["message"].get("tool_calls") or []
            if calls:
                args = normalize(calls[0]["function"]["arguments"])
                if validate_args(args)[0]:
                    assistant = {"role": "assistant", "content": None, "tool_calls": [
                        {"type": "function", "function": {"name": "generate_gridfinity_bin", "arguments": args}}]}
                    counts["tool_call"] += 1
                else:
                    assistant = {"role": "assistant", "content": OUT_OF_RANGE}
                    counts["out_of_range_rejection"] += 1
            elif item["message"].get("content", "").strip():
                assistant = {"role": "assistant", "content": REFUSAL}
                counts["teacher_rejection"] += 1
            else:
                counts["skipped_empty"] += 1
                continue
            row = {"messages": [{"role": "developer", "content": "system_prompt"},
                                {"role": "user", "content": item["user"]}, assistant]}
            f.write(json.dumps(row) + "\n")
    print(f"Wrote {sum(counts.values()) - counts['skipped_empty']} examples to {OUT.relative_to(ROOT)}: {counts}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("label", help="Label requests with the teacher (resumable)")
    p.add_argument("--limit", type=int, help="Label at most this many requests this run")
    p.add_argument("--no-think", action="store_true", help="Turn off the teacher's reasoning (faster)")
    sub.add_parser("build", help="Turn labeled requests into training data")
    args = parser.parse_args()
    if args.cmd == "label":
        label(args.limit, False if args.no_think else None)
    else:
        build()
