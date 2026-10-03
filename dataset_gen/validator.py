import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from schema.gridfinity_tool import GRIDFINITY_TOOL  # noqa: E402

_PROPS = GRIDFINITY_TOOL["parameters"]["properties"]


def _bounds(key):
    p = _PROPS[key]
    return p.get("minimum", 1), p.get("maximum", 999)


def validate(params):
    for key in ("width", "depth", "height"):
        lo, hi = _bounds(key)
        assert lo <= params[key] <= hi, f"{key}={params[key]} out of range [{lo}, {hi}]"

    assert params["style"] in ("solid", "scoop", "divided"), f"invalid style: {params['style']}"

    if params["style"] == "divided":
        # Counts are optional: none, one axis, or both. This used to require both, which
        # silently dropped every divided bin without counts from the v5 data.
        for div_key in ("divisions_x", "divisions_y"):
            if div_key not in params:
                continue
            lo, hi = _bounds(div_key)
            assert lo <= params[div_key] <= hi, f"{div_key}={params[div_key]} out of range [{lo}, {hi}]"
    else:
        assert "divisions_x" not in params, "divisions_x set on non-divided style"
        assert "divisions_y" not in params, "divisions_y set on non-divided style"