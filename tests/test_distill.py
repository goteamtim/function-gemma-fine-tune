"""Label normalization for distilled data (dataset_gen/distill.py). No teacher needed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dataset_gen"))
import distill  # noqa: E402


def test_drops_false_flags():
    assert distill.normalize({"width": 2, "depth": 2, "height": 3, "style": "solid", "magnet_holes": False}) == \
        {"width": 2, "depth": 2, "height": 3, "style": "solid"}


def test_keeps_true_flags():
    assert distill.normalize({"width": 2, "depth": 2, "height": 3, "style": "solid", "label_tab": True})["label_tab"]


def test_drops_divisions_on_non_divided():
    assert "divisions_x" not in distill.normalize(
        {"width": 2, "depth": 2, "height": 3, "style": "scoop", "divisions_x": 2})


def test_heights_match_label_style():
    assert distill.normalize({"width": 1, "depth": 1, "height": 4.0, "style": "solid"})["height"] == 4
    assert distill.normalize({"width": 1, "depth": 1, "height": "3.5", "style": "solid"})["height"] == 3.5


def test_eval_prompts_never_reach_the_teacher():
    requests = {distill.norm(r) for r in distill.collect_requests()}
    for path in distill.EXCLUDE:
        assert not requests & {distill.norm(distill.user_msg(r)) for r in distill.read_rows(path)}
