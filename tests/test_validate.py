"""
Rendering checks for scripts/validate.py. Needs a recent OpenSCAD (tools/OpenSCAD.AppImage or $OPENSCAD).

    .venv/bin/python -m pytest tests/ -v
"""

import hashlib
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate  # noqa: E402

pytestmark = pytest.mark.skipif(
    shutil.which(validate.OPENSCAD) is None or not Path(validate.GRIDFINITY_REPO).is_dir(),
    reason="needs a recent OpenSCAD and gridfinity-rebuilt-openscad (see README)",
)

BIN = {"width": 2, "depth": 1, "height": 4, "style": "solid"}


def bbox(stl_path: Path) -> list[float]:
    """Width, depth and height in mm of an ASCII STL."""
    pts = [tuple(map(float, line.split()[1:])) for line in stl_path.read_text().splitlines()
           if line.strip().startswith("vertex")]
    return [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]


def render(tmp_path: Path, args: dict) -> Path:
    stl = tmp_path / "bin.stl"
    ok, msg = validate.validate_tool_call(args, stl_path=str(stl))
    assert ok, msg
    return stl


def digest(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def test_valid_bin_renders():
    assert validate.validate_tool_call(BIN) == (True, "OK")


@pytest.mark.parametrize("bad", [
    {**BIN, "style": "banana"},
    {**BIN, "width": 15},
    {**BIN, "height": 0.5},
    {"width": 2, "depth": 1, "style": "solid"},
])
def test_invalid_args_fail(bad):
    ok, _ = validate.validate_tool_call(bad)
    assert not ok


def test_missing_library_fails(monkeypatch):
    # The original bug: OpenSCAD 2021.01 warned about the missing include, rendered nothing
    # and exited 0, so every call passed. Recent OpenSCAD exits non-zero here as well.
    monkeypatch.setattr(validate, "GRIDFINITY_REPO", "/nonexistent")
    ok, _ = validate.validate_tool_call(BIN)
    assert not ok


@pytest.mark.parametrize("width,depth,height", [(2, 1, 4), (1, 1, 6.5), (3, 2, 2)])
def test_dimensions(tmp_path, width, depth, height):
    # 42 mm grid minus 0.5 mm clearance; 7 mm height units plus 3.55 mm of stacking lip
    w, d, h = bbox(render(tmp_path, {"width": width, "depth": depth, "height": height, "style": "solid"}))
    assert w == pytest.approx(42 * width - 0.5, abs=0.01)
    assert d == pytest.approx(42 * depth - 0.5, abs=0.01)
    assert h == pytest.approx(7 * height + 3.55, abs=0.01)


@pytest.mark.parametrize("change", [
    {"magnet_holes": True}, {"screw_holes": True}, {"label_tab": True},
    {"style": "scoop"}, {"style": "divided", "divisions_x": 2},
])
def test_each_option_changes_geometry(tmp_path, change):
    plain = digest(render(tmp_path, BIN))
    assert digest(render(tmp_path, {**BIN, **change})) != plain


def test_explicit_false_matches_omitted(tmp_path):
    plain = digest(render(tmp_path, BIN))
    falses = {**BIN, "magnet_holes": False, "screw_holes": False, "label_tab": False}
    assert digest(render(tmp_path, falses)) == plain


def test_divided_without_counts_is_one_compartment_per_grid_square(tmp_path):
    two_by_two = {"width": 2, "depth": 2, "height": 3, "style": "divided"}
    no_counts = digest(render(tmp_path, two_by_two))
    assert no_counts == digest(render(tmp_path, {**two_by_two, "divisions_x": 2, "divisions_y": 2}))
    assert no_counts != digest(render(tmp_path, {**two_by_two, "style": "solid"}))


def test_divided_with_one_count_leaves_other_axis_whole(tmp_path):
    bin_3x3 = {"width": 3, "depth": 3, "height": 3, "style": "divided", "divisions_x": 3}
    assert digest(render(tmp_path, bin_3x3)) == digest(render(tmp_path, {**bin_3x3, "divisions_y": 1}))


@pytest.mark.parametrize("predicted,gt,same", [
    ({"width": 2, "depth": 2, "height": 3, "style": "divided"},
     {"width": 2, "depth": 2, "height": 3, "style": "divided", "divisions_x": 2, "divisions_y": 2}, True),
    ({"width": 2, "depth": 2, "height": 3, "style": "solid"},
     {"width": 2, "depth": 2, "height": 3, "style": "divided"}, False),
    ({"width": 2, "depth": 2, "height": 3, "style": "solid"},
     {"width": 2, "depth": 2, "height": 3, "style": "divided", "divisions_x": 1, "divisions_y": 1}, True),
    ({"width": 2, "depth": 2, "height": 3, "style": "banana"},
     {"width": 2, "depth": 2, "height": 3, "style": "solid"}, False),
])
def test_same_bin_metric_agrees_with_renderer(tmp_path, predicted, gt, same):
    from inference import _same_bin
    assert _same_bin(predicted, gt) is same
    if validate.validate_args(predicted)[0]:
        assert (digest(render(tmp_path, predicted)) == digest(render(tmp_path, gt))) is same
