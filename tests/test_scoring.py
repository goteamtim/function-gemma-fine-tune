"""
Unit tests for the parsing and scoring in scripts/inference.py: the code behind every reported number.
No GPU, model or OpenSCAD needed.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import inference  # noqa: E402

# Real v6_mixed outputs from results/eval_v1/bf16/v6_mixed.json
DIVIDED_CALL = (
    "<start_function_call>call:generate_gridfinity_bin{depth:3,divisions_x:4,divisions_y:3,height:3,"
    "style:<escape>divided<escape>,width:4}<end_function_call><start_function_response>"
)
REJECTION = "I can only generate Gridfinity bins. Please describe the bin you'd like.<end_of_turn>"


# --- parse_tool_call ---

def test_parses_native_functiongemma_call():
    assert inference.parse_tool_call(DIVIDED_CALL) == {
        "depth": 3, "divisions_x": 4, "divisions_y": 3, "height": 3.0, "style": "divided", "width": 4,
    }


def test_plain_text_is_a_rejection():
    assert inference.parse_tool_call(REJECTION) is None


def test_coerces_types_to_schema():
    args = inference.parse_tool_call(
        "<start_function_call>call:generate_gridfinity_bin{width:2,depth:1,height:3.5,"
        "style:<escape>scoop<escape>,magnet_holes:true,label_tab:false}<end_function_call>"
    )
    assert args == {"width": 2, "depth": 1, "height": 3.5, "style": "scoop",
                    "magnet_holes": True, "label_tab": False}
    assert isinstance(args["height"], float) and isinstance(args["width"], int)


def test_legacy_tool_call_tag():
    raw = '<tool_call>{"name": "generate_gridfinity_bin", "arguments": {"width": 1, "depth": 1, "height": 2, "style": "solid"}}</tool_call>'
    assert inference.parse_tool_call(raw) == {"width": 1, "depth": 1, "height": 2.0, "style": "solid"}


# --- _score_match ---

GT = {"width": 2, "depth": 3, "height": 4.0, "style": "scoop"}


@pytest.mark.parametrize("predicted, gt, expected", [
    (GT, GT, "exact"),
    ({**GT, "label_tab": True}, GT, "required_match"),
    ({**GT, "height": 4.5}, GT, "wrong_args"),
    (None, GT, "missed_tool_call"),
    (None, None, "correct_rejection"),
    (GT, None, "false_positive"),
])
def test_score_match(predicted, gt, expected):
    assert inference._score_match(predicted, gt) == expected


# --- _same_bin ---

def test_explicit_false_flag_renders_same_as_omitted():
    assert inference._same_bin({**GT, "magnet_holes": False}, GT)


def test_true_flag_is_a_different_bin():
    assert not inference._same_bin({**GT, "magnet_holes": True}, GT)


def test_divided_without_counts_equals_one_per_grid_square():
    # D9: "divided" with no counts renders width x depth compartments
    gt = {"width": 3, "depth": 2, "height": 3.0, "style": "divided"}
    assert inference._same_bin({**gt, "divisions_x": 3, "divisions_y": 2}, gt)
    assert not inference._same_bin({**gt, "divisions_x": 3, "divisions_y": 1}, gt)


def test_divided_is_not_solid():
    gt = {"width": 2, "depth": 2, "height": 3.0, "style": "divided"}
    assert not inference._same_bin({**gt, "style": "solid"}, gt)


def test_out_of_range_call_is_never_the_same_bin():
    big = {"width": 12, "depth": 2, "height": 3.0, "style": "solid"}
    assert not inference._same_bin(big, big)


def test_rejections():
    assert inference._same_bin(None, None)
    assert not inference._same_bin(None, GT)
    assert not inference._same_bin(GT, None)
