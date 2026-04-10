import random

STYLES = ["solid", "scoop", "divided"]

def sample_params():
    style = random.choice(STYLES)

    params = {
        "width": random.randint(1, 10),
        "depth": random.randint(1, 10),
        "height": round(random.uniform(1, 20) * 2) / 2,
        "style": style,
    }

    # Only include optional booleans when True — False is the default / absent
    for key in ("magnet_holes", "screw_holes", "label_tab"):
        if random.choice([True, False]):
            params[key] = True

    if style == "divided":
        params["divisions_x"] = random.randint(1, 8)
        params["divisions_y"] = random.randint(1, 8)

    return params


def edge_case_params():
    """Deterministic high-value edge cases"""
    return [
        {"width": 1, "depth": 1, "height": 1, "style": "solid"},
        {"width": 10, "depth": 10, "height": 20, "style": "solid"},
        {"width": 3, "depth": 3, "height": 5.5, "style": "divided", "divisions_x": 3, "divisions_y": 3},
        {"width": 2, "depth": 1, "height": 2, "style": "scoop"},
    ]