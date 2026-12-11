"""Required scenario and fault coverage denominator for milestone reporting."""

SCENARIOS = {
    "cooking": (
        "neutral anatomy", "working stance", "limb lengths", "joint limits",
        "hand/tool contact", "tool/food contact", "pan support", "body clearance",
        "foreground/background ownership", "directions and phases",
    ),
    "beverage": (
        "cup/tray support", "outlet and mouth clearance", "liquid enters mouth",
        "machine clearance", "cup wall ownership", "pickup and transfer", "rotations",
    ),
    "vegetation": (
        "trunk and canopy", "front and back crossing", "partial and complete occlusion",
        "equal-depth ties", "continuous crossing", "complete visible parts",
    ),
    "dining": (
        "chair/table clearance", "seated hips and legs", "reach", "food support",
        "chair/body ownership", "neighbor interactions",
    ),
    "environment": (
        "floor/wall alignment", "wall thickness and joins", "door clearance by species",
        "multi-cell footprints", "road/vehicle scale", "parking/traffic clearance",
        "building/scenery ownership",
    ),
    "lifecycle": (
        "create and remove", "move and rotate", "preview/commit/cancel",
        "camera and viewport", "cache and atlas admission", "save and reload",
    ),
}

FAULTS = (
    "projection angle", "coordinate or unit conversion", "rotation origin",
    "unapproved dimensions", "excessive limbs", "consistently oversized neutral",
    "joint bending", "floating or penetration", "invalid support",
    "furniture clearance", "unreachable work", "stretched tool or limb",
    "liquid misses container", "partial occlusion", "reversed painter order",
    "self-occlusion", "inter-frame obstacle crossing", "atlas registration",
    "picking region", "missing reference geometry",
)
