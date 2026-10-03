import random

# ---------------------------------------------------------------------------
# Hardcoded rejection examples — interleaved at a fixed ratio by generate.py.
# Two types: completely off-topic, and incomplete bin requests.
# The assistant response is intentionally short and consistent with how the
# hand-written examples respond.
# ---------------------------------------------------------------------------
REJECTION_EXAMPLES = [
    # Off-topic
    {"user": "what time is it",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    {"user": "what's the weather like today",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    {"user": "write me a poem",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    {"user": "how do I make pasta",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    {"user": "who won the world cup",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    {"user": "can you order me a pizza",
     "assistant": "I can only generate Gridfinity bins. Please describe the bin you'd like."},
    # Missing required params
    {"user": "make me a bin",
     "assistant": "I need the width, depth, height, and style to generate a bin. For example: '2 wide, 1 deep, 3 units tall, with a scoop'."},
    {"user": "I want a solid bin please",
     "assistant": "I need the width, depth, and height too. For example: '2 wide, 1 deep, 3 units tall, solid'."},
    {"user": "make me a 2x3 bin",
     "assistant": "I also need the height and style. For example: '2 wide, 3 deep, 4 tall, scooped'."},
    {"user": "I need a 3x2x4 bin",
     "assistant": "I also need the style — solid, scoop, or divided."},
    {"user": "something for my desk",
     "assistant": "I need the width, depth, height, and style to generate a bin. For example: '2 wide, 1 deep, 3 units tall, with a scoop'."},
    {"user": "a bin for small parts",
     "assistant": "I need the width, depth, height, and style to generate a bin. For example: '2 wide, 1 deep, 3 units tall, with a scoop'."},
    # Out-of-range
    {"user": "make me a 50 units wide bin, 2 deep, 4 tall, solid",
     "assistant": "Width must be between 1 and 10 grid units. Please choose a smaller width."},
    {"user": "I need a 2x2 bin that is 100 units tall, solid",
     "assistant": "Height must be between 1 and 20 units. Please choose a shorter height."},
    # Missing single required param
    {"user": "make me a 2x3 solid bin",
     "assistant": "I need the height to generate a bin. Example: '2 wide, 3 deep, 4 tall, solid'."},
    {"user": "I need a 3 wide, 4 deep, 5 tall bin",
     "assistant": "I need the style (solid, scoop, or divided) to generate a bin. Example: '3 wide, 4 deep, 5 tall, solid'."},
    {"user": "make me a narrow bin for pens",
     "assistant": "I need the width, depth, height, and style to generate a bin. For example: '2 wide, 1 deep, 6 units tall, with a scoop'."},
]


def mm_for_height(height):
    """
    A whole-mm height that converts back to `height` under the schema rule
    round(mm / 7 * 2) / 2, so mm phrasings aren't all exact multiples of 7.
    """
    exact = height * 7
    candidates = [mm for mm in range(int(exact) - 2, int(exact) + 3)
                  if mm > 0 and round(mm / 7 * 2) / 2 == height]
    return random.choice(candidates)


def build_prompt(params, n=3, height_mm=None):
    style_aliases = {
        "solid": ["solid", "flat", "flat bottom"],
        "scoop": ["scoop", "scooped", "with a scoop"],
        "divided": ["divided", "with compartments", "with sections"],
    }

    style_hint = {
        "solid": "flat bottom",
        "scoop": "angled / scooped interior for easy grab access",
        "divided": "multiple internal compartments",
    }[params["style"]]

    height_mm = height_mm or mm_for_height(params["height"])

    # Divisions spec and constraint
    # Every request must state exactly the counts in the label. v5 allowed "others may just
    # say 'divided'", which labeled those requests with counts the user never gave.
    has_x, has_y = "divisions_x" in params, "divisions_y" in params
    if params["style"] == "divided":
        if has_x and has_y:
            dx, dy = params["divisions_x"], params["divisions_y"]
            divisions_spec = f" Divided into {dx} columns and {dy} rows."
            divisions_constraint = (
                f"- Divisions: EVERY request MUST state both counts: {dx} across (columns) and {dy} deep "
                f"(rows), e.g. '{dx} across and {dy} deep', '{dx} by {dy} compartments', "
                f"'{dx} columns and {dy} rows'."
            )
        elif has_x:
            dx = params["divisions_x"]
            divisions_spec = f" Divided into {dx} columns across the width only."
            divisions_constraint = (
                f"- Divisions: EVERY request MUST say {dx} compartments across the width, e.g. "
                f"'{dx} columns', '{dx} sections across', '{dx} slots along the width'. "
                f"Do NOT give any count front to back."
            )
        elif has_y:
            dy = params["divisions_y"]
            divisions_spec = f" Divided into {dy} rows front to back only."
            divisions_constraint = (
                f"- Divisions: EVERY request MUST say {dy} compartments front to back, e.g. "
                f"'{dy} rows', '{dy} sections front to back'. Never write '{dy} deep', which reads as the bin's depth. "
                f"Do NOT give any count across the width."
            )
        else:
            divisions_spec = ""
            divisions_constraint = (
                "- Divisions: NOT specified — do NOT include any division counts. "
                "Just say 'divided', 'with compartments', or 'with sections'."
            )
    else:
        divisions_spec = ""
        divisions_constraint = "- Divisions: N/A"

    # Optional features spec and constraint
    optional_hints = []
    if params.get("magnet_holes"):
        optional_hints.append("magnet holes")
    if params.get("screw_holes"):
        optional_hints.append("screw holes")
    if params.get("label_tab"):
        optional_hints.append("label tab")

    if optional_hints:
        optional_spec = f" Optional: {', '.join(optional_hints)}."
        optional_constraint = (
            f"- Optional features: {', '.join(optional_hints)} — MUST be mentioned naturally "
            f"(e.g. 'with magnets', 'screw holes', 'label tab'). Do NOT add any other optional features."
        )
    else:
        optional_spec = ""
        optional_constraint = (
            "- Optional features: NONE — do NOT mention magnet holes, screw holes, or label tab in any request."
        )

    aliases_str = " / ".join(style_aliases[params["style"]])

    return f"""You are generating diverse natural-language user requests for a Gridfinity bin generator.

The target bin has these exact specifications:
- Width: {params['width']} grid units ({params['width'] * 42}mm)
- Depth: {params['depth']} grid units ({params['depth'] * 42}mm)
- Height: {params['height']} height units (~{height_mm:.0f}mm)
- Interior style: {params['style']} ({style_hint}){divisions_spec}{optional_spec}

Generate {n} diverse user requests that would all result in this exact configuration.

REQUIRED — each of the {n} requests must use a DIFFERENT phrasing style, cycling through this list twice:
  (a) Terse shorthand: "Make a {params['width']}x{params['depth']} bin, {params['height']} tall, {params['style']}" — short, direct, no filler
  (b) Comma-list format: "X wide, Y deep, Z tall, style" — dimensions as a plain list
  (c) Natural sentence: a full sentence describing the bin, possibly with a use case (e.g. "for screws", "for my desk")
  (d) Approximate/mm: uses mm measurements or approximate language ("about {height_mm:.0f}mm tall", "roughly {params['width'] * 42}mm wide")

HARD CONSTRAINTS — every single request MUST obey:
{optional_constraint}
{divisions_constraint}

Additional variation rules:
- Vary the imperative verb: "make", "create", "build", "give me", "I need", "I want", "please generate", "need a", etc.
- Style can be named as: {aliases_str}
- Occasionally include realistic spacing quirks around 'x' (e.g. "3x2", "3 x2", "3 x 2", "3by2")
- Do NOT use parameter names like "magnet_holes=true" — describe features naturally
- All {n} requests must unambiguously specify width, depth, height, and style

Return ONLY a JSON array of {n} strings, no other text.
"""