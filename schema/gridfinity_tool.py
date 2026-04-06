"""
Gridfinity tool schema definition.
This is the single source of truth for the tool the model will learn to call.
Import this in both training data generation and inference.
"""

GRIDFINITY_TOOL = {
    "name": "generate_gridfinity_bin",
    "description": "Generate a Gridfinity storage bin using the gridfinity-rebuilt-openscad library.",
    "parameters": {
        "type": "object",
        "properties": {
            "width": {
                "type": "integer",
                "description": "Width of the bin in grid units (1 unit = 42mm). Min 1.",
                "minimum": 1,
                "maximum": 10
            },
            "depth": {
                "type": "integer",
                "description": "Depth of the bin in grid units (1 unit = 42mm). Min 1.",
                "minimum": 1,
                "maximum": 10
            },
            "height": {
                "type": "number",
                "description": "Height of the bin in height units (1 unit = 7mm). Can be fractional e.g. 3, 4.5, 6. When converting from mm, use round(mm / 7 * 2) / 2 to round to the nearest 0.5 unit (e.g. 50mm -> 7.0, 21mm -> 3.0, 38mm -> 5.5).",
                "minimum": 1,
                "maximum": 20
            },
            "style": {
                "type": "string",
                "enum": ["solid", "scoop", "divided"],
                "description": "Interior style: solid (flat bottom), scoop (angled for easy access), divided (multiple compartments)"
            },
            "divisions_x": {
                "type": "integer",
                "description": "Number of divisions along the X axis. Only used when style is 'divided'. Min 1.",
                "minimum": 1,
                "maximum": 8
            },
            "divisions_y": {
                "type": "integer",
                "description": "Number of divisions along the Y axis. Only used when style is 'divided'. Min 1.",
                "minimum": 1,
                "maximum": 8
            },
            "magnet_holes": {
                "type": "boolean",
                "description": "Whether to include magnet holes in the base for attaching to a Gridfinity baseplate."
            },
            "screw_holes": {
                "type": "boolean",
                "description": "Whether to include screw holes in the base."
            },
            "label_tab": {
                "type": "boolean",
                "description": "Whether to include a front label tab."
            }
        },
        "required": ["width", "depth", "height", "style"]
    }
}

# Convenience: all param names for validation
REQUIRED_PARAMS = {"width", "depth", "height", "style"}
OPTIONAL_PARAMS = {"divisions_x", "divisions_y", "magnet_holes", "screw_holes", "label_tab"}
ALL_PARAMS = REQUIRED_PARAMS | OPTIONAL_PARAMS
