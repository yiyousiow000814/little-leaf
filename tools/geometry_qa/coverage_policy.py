"""Reviewed acceptance cases for geometry with an existing authority."""
from . import furniture_regions
from .assembly_runtime import DINING_KINDS, DINING_SOURCE
from .spatial_runtime import SINGLE_TILES, TILE_CASES
from .registry import FURNITURE_ATLAS, MODEL, OPENINGS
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


SPATIAL_REFERENCE = "docs/development/geometry-qa.md#logical-footprints-and-intersections"
# Each authority binds a reviewed asset, a specific production fault anchor
# and mandatory observations. Future variants require explicit review.
SPATIAL_CASES = {
    (f"dining:{kind}", "GEO16"): (
        DINING_SOURCE, "dining/table_set/0/preview",
        tuple(
            f"dining/{kind}/{turn}/{field}" for turn in range(4)
            for field in (("preview", "owned_clear") if seat == "bench"
                          else ("preview", "owned_clear", "placed", "installed"))
        ) + (("clearance/dining_owned_seat", "clearance/dining_unowned_seat") if kind == "table_set" else ()),
    ) for kind, (_, seat) in DINING_KINDS.items()
}
SPATIAL_CASES.update({
    ("dining:table_set", "GEO18"): (
        DINING_SOURCE, "dining/table_set/0/preview",
        ("clearance/dining_occupied_seat", "clearance/dining_free_seat"),
    ),
    ("floor:warm_oak", "GEO20"): (
        MODEL, "routes/closed_partition",
        tuple(f"routes/{case}" for case in (
            "surface", "detour", "blocked_target", "floor_target", "outside_target",
            "closed_partition", "open_partition",
        )),
    ),
    ("furniture:plant", "GEO18"): (
        MODEL, "clearance/plant_body_clear",
        ("clearance/plant_body_penetration", "clearance/plant_body_clear", "clearance/plant_body_corner_clear"),
    ),
    ("opening:door", "GEO18"): (
        OPENINGS, "door/wall_cross",
        ("door/wall_cross", "door/wall_cross_reverse", "door/wall_ends_before_point",
         "door/door_cross", "door/door_diagonal_into_jamb"),
    ),
})


for kind in SINGLE_TILES:
    for rule, fields in TILE_CASES.items():
        key = (f"furniture:{kind}", rule)
        anchor = "tile/plant/0/preview" if rule == "GEO16" else "clearance/plant_body_clear"
        if kind == "lamp" and rule == "GEO18":
            anchor = "clearance/lamp_body_overlap"
            SPATIAL_CASES[key] = MODEL, anchor, (anchor,)
        prior = SPATIAL_CASES[key][2] if key in SPATIAL_CASES else ()
        SPATIAL_CASES[key] = MODEL, anchor, prior + tuple(
            f"tile/{kind}/{turn}/{field}" for turn in range(4) for field in fields
        )


# Logical volume of the station glass, before corner trim or painter occlusion.
# Closed half-planes bound the liquid. Visible flow must enter the rim chord.
CUP_REFERENCE = "docs/development/geometry-qa.md#station-containment"
CUP_CASES = tuple(
    f"drinks/{turn}/{phase}/{test}"
    for turn in range(4)
    for phase in ("dry", "shallow", "quarter", "half", "three_quarters", "filled", "ready", "stale")
    for test in ("occupancy", "liquid_envelope", "rim_entry")
    if test != "liquid_envelope" or phase not in ("dry", "stale")
) + tuple(f"drinks/{turn}/first_pour" for turn in range(4))


def coverage_contract(assets):
    required, exempt = {}, {}
    for asset in assets:
        for rule in ("GEO16", "GEO18", "GEO20"):
            spec = SPATIAL_CASES.get((asset.id, rule))
            if spec and asset.registered and asset.source == spec[0]:
                required[asset.id, rule] = tuple(CaseRequirement(case, SPATIAL_REFERENCE) for case in spec[2])
        if (asset.registered and asset.id == "furniture:beverage"
                and asset.source == "game/scripts/core/cafe_model.gd"):
            required[asset.id, "GEO19"] = tuple(CaseRequirement(case, CUP_REFERENCE) for case in CUP_CASES)
        if asset.id == "system:projection":
            for rule, cases in PROJECTION_CASES.items():
                required[asset.id, rule] = tuple(CaseRequirement(case, WORLD_UNITS) for case in cases)
        if asset.category == "dining" and asset.source == DINING_SOURCE and asset.id in DINING_CASES:
            required[asset.id, "GEO15"] = tuple(
                CaseRequirement(case, reference) for case, reference in DINING_CASES[asset.id].items()
            )
        # Only the reviewed fixed rectangular bitmap regions, never the
        # live painter, attached props, held objects or the parent character.
        if (asset.category == "atlas-part" and asset.registered and asset.source == FURNITURE_ATLAS
                and asset.properties.get("parent") == "atlas:furniture"
                and asset.properties.get("producer_sha256") in {
                    "5c0579b00867679792ce970a96449ffcb98d65aef4a470e36272484742e32d5f",
                    "1c7cc2e5074d34e80d7c6ae506d67d331f3a5c46344f4807016db4ec0763e28b",
                    "dc2922df6664963c6736dd0d0b1e96fe04797bc7804596737566f80658bbfd28",
                }):
            reason = ("Reserved empty atlas space, not the separate visible furniture resource."
                      if asset.properties.get("reserved_only") else
                      "Fixed furniture bitmap crop copied by blit_rect without a body, bones or limb articulation.")
            for rule in ("GEO21", "GEO22", "GEO23", "GEO24", "GEO25"):
                exempt[asset.id, rule] = Exemption(reason, asset.source)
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
    for asset in assets:
        variants = furniture_regions.cases(asset)
        if variants:
            for rule in ("GEO05", "GEO06", "GEO14", "GEO18"):
                required[asset.id, rule] = tuple(CaseRequirement(k, furniture_regions.REFERENCE) for k in variants)
    return CoverageContract(required_cases=required, exemptions=exempt)
