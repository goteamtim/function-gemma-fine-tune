import random

STYLES = ["solid", "scoop", "divided"]

# Real requests are mostly small bins, 2-6 units tall, in whole units. v5 sampled height
# uniformly from 1-20 in 0.5 steps, so half its labels ended in .5 and the model learned
# to add .5 or overshoot (docs/wiki/decisions.md, D12).
_FOOTPRINT_WEIGHTS = [14, 22, 18, 14, 10, 8, 5, 4, 3, 2]  # grid units 1..10


def sample_height():
    r = random.random()
    if r < 0.70:
        return random.choices([2, 3, 4, 5, 6], weights=[15, 25, 25, 20, 15])[0]
    if r < 0.80:
        return random.choice([1, 7, 8, 9, 10, 12])
    if r < 0.92:
        return random.choice([1.5, 2.5, 3.5, 4.5, 5.5, 6.5])
    return random.randint(13, 20)


def sample_params():
    style = random.choice(STYLES)

    params = {
        "width": random.choices(range(1, 11), weights=_FOOTPRINT_WEIGHTS)[0],
        "depth": random.choices(range(1, 11), weights=_FOOTPRINT_WEIGHTS)[0],
        "height": sample_height(),
        "style": style,
    }

    # Only include optional booleans when True — False is the default / absent
    # 20% probability keeps them as the minority, preventing the model from treating them as defaults
    for key in ("magnet_holes", "screw_holes", "label_tab"):
        if random.random() < 0.2:
            params[key] = True

    if style == "divided":
        # 35% no counts (renders one compartment per grid square, D9), 20% one axis only,
        # 45% both axes
        r = random.random()
        if 0.35 <= r < 0.55:
            params[random.choice(["divisions_x", "divisions_y"])] = random.randint(2, 8)
        elif r >= 0.55:
            dx, dy = 1, 1
            while (dx, dy) == (1, 1):
                dx, dy = random.randint(1, 8), random.randint(1, 8)
            params["divisions_x"], params["divisions_y"] = dx, dy

    return params


def edge_case_params():
    """Deterministic high-value edge cases"""
    return [
        {"width": 1, "depth": 1, "height": 1, "style": "solid"},
        {"width": 10, "depth": 10, "height": 20, "style": "solid"},
        {"width": 3, "depth": 3, "height": 5.5, "style": "divided", "divisions_x": 3, "divisions_y": 3},
        {"width": 2, "depth": 1, "height": 2, "style": "scoop"},
    ]