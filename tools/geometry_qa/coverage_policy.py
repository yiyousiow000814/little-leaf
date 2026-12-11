"""Reviewed acceptance cases for geometry with an existing authority."""
from .report import CaseRequirement, CoverageContract

WORLD_UNITS = "docs/art-audio/ART_BIBLE.md#world-units-and-normal-scale-calibration"
CAMERAS = ("landscape", "portrait", "wall_detail")

# These two rows concern the global projection API. Individual asset coordinate
# conventions, camera transitions, and rendered art have separate obligations.
PROJECTION_CASES = {
    "GEO01": tuple(
        f"camera/{camera}/{case}"
        for camera in CAMERAS
        for case in ("viewport", "wall_detail", "ground_inverse")
    ),
    "GEO03": tuple(f"camera/{camera}/projection" for camera in CAMERAS),
}


def coverage_contract(assets):
    if not any(asset.id == "system:projection" for asset in assets):
        return CoverageContract()
    return CoverageContract(required_cases={
        ("system:projection", rule): tuple(CaseRequirement(case, WORLD_UNITS) for case in cases)
        for rule, cases in PROJECTION_CASES.items()
    })
