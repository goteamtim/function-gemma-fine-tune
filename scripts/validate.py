"""
Render tool calls into Gridfinity bins with the OpenSCAD CLI, and check they work.

Usage:
    python scripts/validate.py --args '{"width":2,"depth":1,"height":4,"style":"solid"}'
    python scripts/validate.py --args '{"width":2,"depth":1,"height":4,"style":"solid"}' --stl bin.stl
    python scripts/validate.py --dataset data/eval/eval_v1.jsonl

gridfinity-rebuilt-openscad v2.0.0 needs a recent OpenSCAD; the 2021.01 release
can't parse it. Download a snapshot AppImage from https://files.openscad.org/snapshots/
to tools/OpenSCAD.AppImage, or point $OPENSCAD at another recent build.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from inference import validate_args  # noqa: E402

# Absolute, because OpenSCAD resolves include paths relative to the .scad file (a temp file)
GRIDFINITY_REPO = os.environ.get("GRIDFINITY_REPO", str(_REPO_ROOT / "gridfinity-rebuilt-openscad"))
_APPIMAGE = _REPO_ROOT / "tools" / "OpenSCAD.AppImage"
OPENSCAD = os.environ.get("OPENSCAD", str(_APPIMAGE) if _APPIMAGE.exists() else "openscad")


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


def validate_scad(scad_content: str, timeout: int = 120, stl_path: str | None = None) -> tuple[bool, str]:
    """
    Render the .scad content to an STL and check it worked.
    Returns (success: bool, message: str). Keeps the STL at stl_path if given.

    A render only passes with exit code 0, no ERROR or WARNING lines (a missing include
    is only a WARNING, and the bin silently renders empty), and a non-empty STL.
    """
    with tempfile.NamedTemporaryFile(suffix=".scad", mode="w", delete=False) as f:
        f.write(scad_content)
        scad_path = f.name

    out_path = stl_path or scad_path[:-len(".scad")] + ".stl"

    try:
        result = subprocess.run(
            [OPENSCAD, "--backend", "Manifold", "-o", out_path, scad_path],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        problems = [line for line in result.stderr.splitlines() if line.startswith(("ERROR", "WARNING"))]

        if result.returncode != 0:
            return False, result.stderr.strip()
        if problems:
            return False, "\n".join(problems)
        if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
            return False, "OpenSCAD produced no geometry"
        return True, "OK"

    except subprocess.TimeoutExpired:
        return False, f"Timeout after {timeout}s"
    except FileNotFoundError:
        return False, f"OpenSCAD not found: {OPENSCAD}"
    finally:
        os.unlink(scad_path)
        if stl_path is None and os.path.exists(out_path):
            os.unlink(out_path)


def validate_tool_call(arguments: dict, stl_path: str | None = None) -> tuple[bool, str]:
    """Check the args against the tool schema, then render them."""
    ok, msg = validate_args(arguments)
    if not ok:
        return False, msg
    scad = tool_call_to_scad(arguments)
    return validate_scad(scad, stl_path=stl_path)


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
    parser.add_argument("--stl", help="With --args: keep the rendered STL at this path")
    args = parser.parse_args()

    if args.dataset:
        results = score_dataset(args.dataset)
        print(json.dumps(results, indent=2))

    elif args.args:
        tool_args = json.loads(args.args)
        ok, msg = validate_tool_call(tool_args, stl_path=args.stl)
        print(f"{'PASS' if ok else 'FAIL'}: {msg}")
