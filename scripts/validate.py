"""
Validate generated .scad files using the OpenSCAD CLI.
Used both during dataset construction (filter bad examples) and
as the eval metric during/after fine-tuning.

Usage:
    python scripts/validate.py --scad_dir output/scad_files
    python scripts/validate.py --file output/scad_files/example.scad

Expects OpenSCAD to be installed and on PATH.
On Ubuntu: sudo apt install openscad
"""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

# Path to your local gridfinity-rebuilt-openscad repo
GRIDFINITY_REPO = os.environ.get("GRIDFINITY_REPO", "./gridfinity-rebuilt-openscad")

# The main entry file in the kennetek repo
GRIDFINITY_MAIN = "gridfinity_rebuilt_openscad.scad"


def tool_call_to_scad(arguments: dict) -> str:
    """
    Convert a tool call arguments dict into a .scad file string.
    Adjust variable names to match the actual kennetek library params.
    """
    width = arguments["width"]
    depth = arguments["depth"]
    height = arguments["height"]
    style = arguments["style"]

    # Map style enum to kennetek's integer
    style_map = {"solid": 0, "scoop": 1, "divided": 2}
    style_int = style_map.get(style, 0)

    divisions_x = arguments.get("divisions_x", 1)
    divisions_y = arguments.get("divisions_y", 1)
    magnet_holes = 1 if arguments.get("magnet_holes", False) else 0
    screw_holes = 1 if arguments.get("screw_holes", False) else 0
    label_tab = 1 if arguments.get("label_tab", False) else 0

    # Adjust include path and variable names to match your local repo version
    scad = f"""
include <{GRIDFINITY_REPO}/{GRIDFINITY_MAIN}>;

$fa = 8;
$fs = 0.25;

gridfinityInit(
    gridx = {width},
    gridy = {depth},
    gridz = {height},
    sl = {style_int}
) {{
    gridfinityLid(
        enable_label = {label_tab}
    );
}}
"""
    return scad


def validate_scad(scad_content: str, timeout: int = 30) -> tuple[bool, str]:
    """
    Run OpenSCAD CLI to check if the .scad content renders without errors.
    Returns (success: bool, message: str).
    """
    with tempfile.NamedTemporaryFile(suffix=".scad", mode="w", delete=False) as f:
        f.write(scad_content)
        scad_path = f.name

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        png_path = f.name

    try:
        result = subprocess.run(
            ["openscad", "--render", "-o", png_path, scad_path],
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if result.returncode == 0:
            return True, "OK"
        else:
            error = result.stderr.strip()
            return False, error

    except subprocess.TimeoutExpired:
        return False, f"Timeout after {timeout}s"
    except FileNotFoundError:
        return False, "openscad not found on PATH"
    finally:
        os.unlink(scad_path)
        if os.path.exists(png_path):
            os.unlink(png_path)


def validate_tool_call(arguments: dict) -> tuple[bool, str]:
    """Convenience wrapper: dict of args → validate."""
    scad = tool_call_to_scad(arguments)
    return validate_scad(scad)


def score_dataset(jsonl_path: str) -> dict:
    """
    Run validation over an entire JSONL dataset and return pass rate stats.
    Useful for scoring a held-out eval set.
    """
    examples = []
    with open(jsonl_path) as f:
        for line in f:
            if line.strip():
                examples.append(json.loads(line))

    total, passed, failed, skipped = 0, 0, 0, 0
    failures = []

    for i, ex in enumerate(examples):
        messages = ex.get("messages", [])
        assistant = next((m for m in messages if m["role"] == "assistant"), None)

        if not assistant or not assistant.get("tool_calls"):
            skipped += 1
            continue

        total += 1
        args = assistant["tool_calls"][0]["function"]["arguments"]
        ok, msg = validate_tool_call(args)

        if ok:
            passed += 1
        else:
            failed += 1
            user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")
            failures.append({"index": i, "user": user_msg, "args": args, "error": msg})

    return {
        "total_with_tool_calls": total,
        "skipped_no_tool_call": skipped,
        "passed": passed,
        "failed": failed,
        "pass_rate": passed / total if total > 0 else 0.0,
        "failures": failures
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", help="Score an entire JSONL dataset")
    parser.add_argument("--args", help="JSON string of tool call args to validate inline")
    args = parser.parse_args()

    if args.dataset:
        results = score_dataset(args.dataset)
        print(json.dumps(results, indent=2))

    elif args.args:
        tool_args = json.loads(args.args)
        ok, msg = validate_tool_call(tool_args)
        print(f"{'PASS' if ok else 'FAIL'}: {msg}")
