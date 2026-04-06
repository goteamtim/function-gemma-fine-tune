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

# Path to your local gridfinity-rebuilt-openscad v2.0.0 repo
GRIDFINITY_REPO = os.environ.get("GRIDFINITY_REPO", "./gridfinity-rebuilt-openscad")


def tool_call_to_scad(arguments: dict) -> str:
    """
    Convert a tool call arguments dict into a .scad file string.
    Targets kennetek/gridfinity-rebuilt-openscad v2.0.0 API.
    """
    width = arguments["width"]
    depth = arguments["depth"]
    height = arguments["height"]
    style = arguments["style"]

    # Divisions only used when style is "divided"
    divx = arguments.get("divisions_x", 1) if style == "divided" else 1
    divy = arguments.get("divisions_y", 1) if style == "divided" else 1

    # scoop_percent: 1 for scoop style, 0 otherwise
    scoop_val = 1 if style == "scoop" else 0

    # SCAD booleans are lowercase
    mag = "true" if arguments.get("magnet_holes", False) else "false"
    screw = "true" if arguments.get("screw_holes", False) else "false"

    # style_tab: 1=Auto (shows label), 5=None
    style_tab = 1 if arguments.get("label_tab", False) else 5

    # height() with gridz_define=0 maps gridfinityUnits → height_mm (excludes stacking lip)
    scad = f"""include <{GRIDFINITY_REPO}/src/core/standard.scad>
use <{GRIDFINITY_REPO}/src/core/gridfinity-rebuilt-utility.scad>
use <{GRIDFINITY_REPO}/src/core/gridfinity-rebuilt-holes.scad>
use <{GRIDFINITY_REPO}/src/core/bin.scad>
use <{GRIDFINITY_REPO}/src/core/cutouts.scad>
use <{GRIDFINITY_REPO}/src/helpers/generic-helpers.scad>
use <{GRIDFINITY_REPO}/src/helpers/grid.scad>
use <{GRIDFINITY_REPO}/src/helpers/grid_element.scad>

$fa = 4;
$fs = 0.25;

hole_options = bundle_hole_options(magnet_hole={mag}, screw_hole={screw});

bin1 = new_bin(
    grid_size = [{width}, {depth}],
    height_mm = fromGridfinityUnits({height}),
    hole_options = hole_options
);

bin_render(bin1) {{
    bin_subdivide(bin1, [{divx}, {divy}]) {{
        cut_compartment_auto(cgs(), {style_tab}, scoop_percent={scoop_val});
    }}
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
