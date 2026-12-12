"""Reviewed acceptance cases for geometry with an existing authority."""
from .report import CaseRequirement, CoverageContract, Exemption

WORLD_UNITS = "docs/art-audio/ART_BIBLE.md#world-units-and-normal-scale-calibration"
CAMERAS = ("landscape", "portrait", "wall_detail")

# These three rows concern the global projection API. Individual asset coordinate
# conventions, camera transitions, and rendered art have separate obligations.
PROJECTION_CASES = {
    "GEO01": tuple(
        f"camera/{camera}/{case}"
        for camera in CAMERAS
        for case in ("viewport", "wall_detail", "ground_inverse")
    ),
    # Each fixture fixes viewport, pan, zoom, wall mode and the revealed
    # plot. Measure both scale factors and both half-diamond axes.
    "GEO02": tuple(
        f"camera/{camera}/{case}"
        for camera in CAMERAS
        for case in ("map_size", "zoom", "ui_scale", "tile")
    ),
    "GEO03": tuple(f"camera/{camera}/projection" for camera in CAMERAS),
}


def coverage_contract(assets):
    required, exempt = {}, {}
    for asset in assets:
        if asset.id == "system:projection":
            for rule, cases in PROJECTION_CASES.items():
                required[asset.id, rule] = tuple(CaseRequirement(case, WORLD_UNITS) for case in cases)
        if asset.category == "resource" and asset.registered:
            # This scope is the resource itself. A character holding the
            # resource still needs contact, occlusion and joint evidence.
            if asset.properties.get("coordinate_space") == "texture":
                reason = "A static texture has no skeleton or independently articulated limbs."
            elif asset.properties.get("samplers") == ["whole", "front"]:
                reason = "The shelter compositing material only combines fixed texture samples."
            elif asset.properties.get("surfaces") and asset.properties.get("parent") == "effect:leaf_coin":
                reason = "Rigid coin mesh without skinning or skeletal animation."
            else:
                continue
            for rule in ("GEO21", "GEO22", "GEO23", "GEO24", "GEO25"):
                exempt[asset.id, rule] = Exemption(reason, asset.source)
    return CoverageContract(required_cases=required, exemptions=exempt)
