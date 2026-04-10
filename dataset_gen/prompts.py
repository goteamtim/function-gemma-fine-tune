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
]


def build_prompt(params, n=3):
    # Build a human-readable hint about optional features that are set
    optional_hints = []
    if params.get("magnet_holes"):
        optional_hints.append("magnet holes in the base")
    if params.get("screw_holes"):
        optional_hints.append("screw holes in the base")
    if params.get("label_tab"):
        optional_hints.append("a front label tab")
    optional_str = (
        f" It also has: {', '.join(optional_hints)}." if optional_hints else ""
    )

    style_hint = {
        "solid": "flat bottom",
        "scoop": "angled / scooped interior for easy grab access",
        "divided": "multiple internal compartments",
    }[params["style"]]

    divisions_str = ""
    if params["style"] == "divided":
        divisions_str = (
            f" It is divided into {params['divisions_x']} columns and "
            f"{params['divisions_y']} rows of compartments."
        )

    height_mm = params["height"] * 7

    return f"""You are generating diverse natural-language user requests for a Gridfinity bin generator.

The target bin has these exact specifications:
- Width: {params['width']} grid units ({params['width'] * 42}mm)
- Depth: {params['depth']} grid units ({params['depth'] * 42}mm)
- Height: {params['height']} height units (~{height_mm:.0f}mm)
- Interior style: {params['style']} ({style_hint}){divisions_str}{optional_str}

Generate {n} diverse user requests that would all result in this exact configuration.

REQUIRED — each of the {n} requests must use a DIFFERENT phrasing style, cycling through this list twice:
  (a) Terse shorthand: Example: "Make a {params['width']}x{params['depth']} bin, {params['height']} tall, {params['style']}" — short, direct, no filler
  (b) Comma-list format: "X wide, Y deep, Z tall, style" — dimensions as a plain list
  (c) Natural sentence: a full sentence describing the bin, possibly with a use case (e.g. "for screws", "for my desk")
  (d) Approximate/mm: uses mm measurements or approximate language ("about 50mm tall", "roughly 84mm wide")

Additional variation rules:
- Vary the imperative verb: "make", "create", "build", "give me", "I need", "I want", "please generate", "need a", etc.
- Style can be named as: {params['style']} / {"solid bottom" if params["style"] == "solid" else "scooped" if params["style"] == "scoop" else "divided"} / {"flat" if params["style"] == "solid" else "with a scoop" if params["style"] == "scoop" else "with compartments"}
- Occasionally include realistic spacing quirks around 'x' (e.g. "3x2", "3 x2", "3 x 2", "3by2")
- Optional features (if any) can appear as: "with magnets", "magnet holes", "screw holes", "label tab", "all extras", or listed at the end
- Do NOT say "magnet_holes=true" or use any parameter names — describe features naturally
- All {n} requests must unambiguously specify width, depth, height, and style

Return ONLY a JSON array of {n} strings, no other text.
"""