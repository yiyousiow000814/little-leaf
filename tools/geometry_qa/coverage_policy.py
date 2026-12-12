"""Reviewed acceptance cases for geometry with an existing authority."""
from .assembly_runtime import DINING_KINDS, DINING_SOURCE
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


# Only the logical table-to-seat module. Rendered docking, reach and
# clearances are different requirements. New styles need their own review.
DINING_CONNECTION = "docs/design/owned-storage.md#reuse-and-interaction"
DINING_ADJACENCY = "tests/building/test_economy_revision.gd#verify_dining_index_order"
DINING_CASES = {
    f"dining:{kind}": {
        f"dining/{kind}/{turn}/{check}": reference
        for turn in range(4)
        for check, reference in (("members", DINING_ADJACENCY), ("reconnect", DINING_CONNECTION),
                                 ("binding", DINING_ADJACENCY))
    } for kind in DINING_KINDS
}


def coverage_contract(assets):
    required, exempt = {}, {}
    for asset in assets:
        if asset.id == "system:projection":
            for rule, cases in PROJECTION_CASES.items():
                required[asset.id, rule] = tuple(CaseRequirement(case, WORLD_UNITS) for case in cases)
        if asset.category == "dining" and asset.source == DINING_SOURCE and asset.id in DINING_CASES:
            required[asset.id, "GEO15"] = tuple(
                CaseRequirement(case, reference) for case, reference in DINING_CASES[asset.id].items()
            )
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
