"""Scoped geometry observations from production declarations and draw inputs."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Iterator

from .assembly import AssemblyCheck, support, thickness, topology
from .kernel import point_in_polygon

GAMEPLAY = "game/scripts/gameplay/"
RENDERING = "game/scripts/rendering/"
NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
VECTOR = r"Vector2\(\s*(" + NUMBER + r")\s*,\s*(" + NUMBER + r")\s*\)"
SOURCE_EPSILON = 1e-9
# User-approved common datum, including the later visible-profile correction.
WALL_PROFILE_REFERENCE = "docs/design/starter-wall-grid-segments.md#isolated-playable-integration-candidate-2026-10-14"
WALL_PROFILE_TILES = {"physical": (-0.08, 0.08), "visual": (-0.13, 0.13)}

Observation = tuple[str, str, AssemblyCheck, str]


class UnsupportedSource(ValueError):
    """A declaration or call changed shape and requires an updated extractor."""


def _literal(source: str, pattern: str) -> re.Match:
    matches = list(re.finditer(pattern, source, re.MULTILINE))
    if len(matches) != 1:
        raise UnsupportedSource(f"expected one source match for {pattern}")
    return matches[0]


def _declaration(source: str, name: str) -> str:
    return _literal(source, rf"^const\s+{name}\s*:?=\s*([^\n#]+)").group(1).strip()


def _number(source: str, name: str) -> float:
    declaration = _declaration(source, name)
    if not re.fullmatch(NUMBER, declaration):
        raise UnsupportedSource(f"{name} is no longer a scalar literal")
    return float(declaration)


def _body(source: str, name: str) -> str:
    return _literal(source, rf"^(?:static )?func {name}\([^\n]*\n((?:[ \t]+[^\n]*\n)+)").group(1)


def _vector(source: str, name: str) -> tuple[float, float]:
    x, z = _literal(_declaration(source, name), "^" + VECTOR + "$").groups()
    return float(x), float(z)


def _contour(declaration: str, name: str) -> list[tuple[float, float]]:
    if not re.fullmatch(r"\[\s*" + VECTOR + r"(?:\s*,\s*" + VECTOR + r")*\s*\]", declaration):
        raise UnsupportedSource(f"{name} is no longer a literal Vector2 contour")
    return [(float(x), float(z)) for x, z in re.findall(VECTOR, declaration)]


def _table_contour(declarations, name):
    contour = _declaration(declarations, name)
    if name == "SQUARE_TOP":
        scalar = _declaration(declarations, "SQUARE_HALF")
        ratio = re.fullmatch(rf"({NUMBER})/\(2\.0\*({NUMBER})\)", scalar)
        if not ratio or float(ratio[2]) <= 0:
            raise UnsupportedSource("Unsupported square conversion")
        contour = contour.replace("SQUARE_HALF", str(float(ratio[1])/(2*float(ratio[2]))))
    return _contour(contour, name)


def _table_observations(root: Path) -> Iterator[Observation]:
    declaration_path = GAMEPLAY + "dining_placement.gd"
    painter_path = RENDERING + "dining_style_art.gd"
    declarations = (root / declaration_path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    for style in ("cottage", "refined"):
        name = f"{style.upper()}_TOP"
        body = _body(painter, f"_{style}_table")
        if style == "cottage":
            name = "SQUARE_TOP"
            variable = r"Placement\.SQUARE_TOP"
        else:
            variable = _literal(body, rf"\bvar\s+(\w+)\s*=\s*Placement\.{name}\b").group(1)
        if not re.search(rf"\bslab\({variable},", body):
            raise UnsupportedSource(f"{name} no longer drives the slab")
        points = _table_contour(declarations, name)
        checked = topology(points)
        measured = {"part": "tabletop input contour", **checked.measured,
                    "units": "furniture-local ground units squared", "painter": painter_path}
        yield f"dining:table_set_{style}", "GEO08", AssemblyCheck(
            checked.passed, measured, checked.expected,
        ), declaration_path


def _table_support_observations(root: Path) -> Iterator[Observation]:
    declaration_path = GAMEPLAY + "dining_placement.gd"
    painter_path = RENDERING + "dining_style_art.gd"
    declarations = (root / declaration_path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    for style in ("cottage", "refined"):
        name = f"{style.upper()}_TOP"
        leg_name = f"{style.upper()}_LEGS"
        body = _body(painter, f"_{style}_table")
        _literal(body, rf"\bfor q in Placement\.{leg_name}:")
        if style == "cottage":
            name = "COTTAGE_APRON"
            top_variable = r"Placement\.COTTAGE_APRON"
        else:
            top_variable = _literal(body, rf"\bvar (\w+)\s*=\s*Placement\.{name}\b").group(1)
        slab_calls = re.findall(rf"(?m)^\s*slab\({top_variable},\s*({NUMBER}),\s*({NUMBER}),", body)
        if not slab_calls:
            raise UnsupportedSource("no supported slab attached to tabletop contour")
        upper_anchor = rf"point\(q\.x,\s*q\.y,\s*({NUMBER})\)"
        if style == "cottage":
            binding = rf"edge\(point\(q\.x,\s*q\.y,\s*{NUMBER}\),\s*{upper_anchor},"
        else:
            _literal(body, r"\bedge\(foot,top,")
            binding = rf"\bvar top\s*=\s*{upper_anchor}"
        upper = float(_literal(body, binding).group(1))
        contour = _contour(_declaration(declarations, name), name)
        legs = _contour(_declaration(declarations, leg_name), leg_name)
        slabs = [(float(height) - float(thickness), float(height)) for height, thickness in slab_calls]
        top = _table_contour(declarations, "SQUARE_TOP") if style == "cottage" else contour
        outside = [leg for leg in legs if not point_in_polygon(leg, contour) or not point_in_polygon(leg, top)]
        joined = any(low <= upper <= high for low, high in slabs)
        yield f"dining:table_set_{style}", "GEO13", AssemblyCheck(
            topology(top).passed and topology(contour).passed and len(legs) == 4 and len(set(legs)) == 4 and not outside and joined,
            {"part": "upper leg anchors, supporting slab and top outline", "painter": painter_path,
             "outside_leg_anchors": outside, "leg_anchors": legs, "declared_slabs_height_px": slabs,
             "leg_upper_height_px": upper, "rotations_by_rigid_equivalence": (0, 1, 2, 3)},
            {"leg_anchor_count": 4, "all_leg_anchors_inside_top_contour": True,
             "upper_leg_anchor_touches_slab": True, "height_space": "unconverted authored px"},
        ), declaration_path


def _authored_dining_clearance(root: Path) -> Iterator[Observation]:
    declaration_path = GAMEPLAY + "dining_placement.gd"
    painter_path = RENDERING + "dining_style_art.gd"
    declarations = (root / declaration_path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    service_height = _number(declarations, "TABLE_HEIGHT")
    _literal(_body(declarations, "plane"), r"\(point\.x\+point\.y\)\*17-TABLE_HEIGHT\)")
    seat_height = float(_literal(
        _body(painter, "chair_seat"), rf"pts\.append\(seat_point\(q\.x,q\.y,({NUMBER})\)\)",
    ).group(1))
    for style in ("cottage", "retro", "refined"):
        _literal(_body(painter, f"_{style}_chair"), r"(?m)^\s*chair_seat\(")
        yield f"dining:table_set_{style}", "GEO11", AssemblyCheck(
            0 < seat_height < service_height,
            {"part": "table service elevation relative to chair seat", "seat_height_px": seat_height,
             "service_height_px": service_height, "difference_px": service_height - seat_height,
             "painter": painter_path},
            {"seat_above_ground": True, "service_plane_above_seat": True},
        ), declaration_path


def _wall_observations(root: Path) -> Iterator[Observation]:
    definition_path = GAMEPLAY + "cafe_walls.gd"
    painter_path = RENDERING + "illustrated_walls.gd"
    definitions = (root / definition_path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    placement = _declaration(definitions, "PLACEMENT")
    measured = {"units": "world tiles", "painter": painter_path,
                "part": "default installed segment cross section"}
    expected = {"reference": WALL_PROFILE_REFERENCE}
    width_checks = []
    for label, declarations in (("physical", definitions), ("visual", painter)):
        back, front = (
            float(_literal(placement, rf'"{label}_{side}"\s*:\s*({NUMBER})').group(1))
            for side in ("back", "front")
        )
        if label == "visual" and _declaration(painter, "THICKNESS") == "Geometry.Footprint.WALL_WIDTH":
            # Follow the actual wall-to-footprint binding. Keep the independent
            # accepted profile below so a bad shared width still fails.
            if (_declaration(painter, "Geometry") != 'preload("res://scripts/gameplay/cafe_walls.gd")'
                    or _declaration(definitions, "Footprint") != 'preload("res://scripts/gameplay/cafe_footprint.gd")'):
                raise UnsupportedSource("unrecognized wall profile source")
            footprint = root / (GAMEPLAY + "cafe_footprint.gd")
            authored_width = _number(footprint.read_text(encoding="utf-8"), "WALL_WIDTH")
        else:
            authored_width = _number(declarations, "THICKNESS")
        width = front - back
        accepted_back, accepted_front = WALL_PROFILE_TILES[label]
        measured[label] = {"back": back, "front": front, "thickness": width,
                           "declared_thickness": authored_width}
        expected[label] = {"back": accepted_back, "front": accepted_front,
                           "thickness": accepted_front - accepted_back}
        width_checks.append(abs(back - accepted_back) <= SOURCE_EPSILON
                            and abs(front - accepted_front) <= SOURCE_EPSILON
                            and abs(width - authored_width) <= SOURCE_EPSILON)
    expected["absolute_tolerance_tiles"] = SOURCE_EPSILON
    for height in ("half", "full"):
        yield f"wall-height:{height}", "GEO09", AssemblyCheck(
            all(width_checks), measured, expected,
        ), definition_path


def _sink_observations(root: Path) -> Iterator[Observation]:
    path = RENDERING + "kitchen_worktop_geometry.gd"
    painter_path = RENDERING + "illustrated_furniture.gd"
    source = (root / path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    body = _body(painter, "_sink_cavity")
    names = ("SINK_BASIN_OUTER", "SINK_BASIN_INNER", "SINK_BOTTOM_RADIUS")
    for name in names:
        if f"KitchenGeometry.{name}" not in body:
            raise UnsupportedSource(f"{name} no longer supplies the sink cavity")
    outer, inner, bottom = [_vector(source, name) for name in names]
    rim = [thickness(o, i, minimum=0.0) for o, i in zip(outer, inner)]
    passes = all(0.0 < b <= i for b, i in zip(bottom, inner)) and all(check.passed for check in rim)
    yield "furniture:sink", "GEO09", AssemblyCheck(passes, {
        "part": "co-centered authored sink cavity",
        "rim_axis_thickness": [check.measured for check in rim],
        "inner_semiaxes": inner, "bottom_semiaxes": bottom,
        "units": "furniture-local ground units", "painter": painter_path,
    }, {"rim_positive_on_both_axes": True, "bottom_inside_opening": True}), path


def _sink_outlet_observation(root: Path) -> Iterator[Observation]:
    path = RENDERING + "kitchen_worktop_geometry.gd"
    painter_path = RENDERING + "illustrated_furniture.gd"
    source = (root / path).read_text(encoding="utf-8")
    painter = (root / painter_path).read_text(encoding="utf-8")
    faucet = _body(painter, "_sink_faucet")
    _literal(faucet, r"var x=KitchenGeometry\.SINK_BASIN_CENTER\.x")
    _literal(faucet, r"point\(x,KitchenGeometry\.SINK_TAP_OUTLET_Z,KitchenGeometry\.SINK_TAP_OUTLET_HEIGHT\)")
    opening_body = _body(painter, "_sink_cavity")
    _literal(opening_body, r"var opening=_sink_outline\(inner,KitchenGeometry\.SINK_OPENING_HEIGHT\)")
    _literal(opening_body, r"var inner=KitchenGeometry\.SINK_BASIN_INNER")
    _literal(_body(painter, "_sink_outline"), r"KitchenGeometry\.sink_outline\(radius,source_height,turn\)")
    _literal(_body(source, "sink_outline"), r"result.append\(surface\(SINK_BASIN_CENTER\+")
    center = _literal(
        _declaration(source, "SINK_BASIN_CENTER"),
        rf"^Vector2\(\s*{NUMBER},\s*({NUMBER})\+SINK_WORK_SHIFT\)$",
    )
    outlet = _literal(
        _declaration(source, "SINK_TAP_OUTLET_Z"), rf"^({NUMBER})\+SINK_WORK_SHIFT$",
    )
    offset = float(outlet.group(1)) - float(center.group(1))
    inner_x, inner_z = _vector(source, "SINK_BASIN_INNER")
    clearance = _number(source, "SINK_TAP_OUTLET_HEIGHT") - _number(source, "SINK_OPENING_HEIGHT")
    yield "furniture:sink", "GEO14", AssemblyCheck(
        inner_x > 0 and abs(offset) < inner_z and clearance > 0,
        {"part": "sink spout outlet above the basin mouth", "opening_semiaxes_local": (inner_x, inner_z),
         "outlet_offset_local": (0, offset), "outlet_opening_height_difference_authored_px": clearance,
         "painter": painter_path},
        {"strictly_above_opening_height": True, "outlet_projection_inside_opening_ellipse": True},
    ), path


def _beverage_observations(root: Path) -> Iterator[Observation]:
    tray_path = RENDERING + "illustrated_furniture.gd"
    cup_path = RENDERING + "illustrated_cafe.gd"
    height_path = RENDERING + "kitchen_worktop_geometry.gd"
    furniture = (root / tray_path).read_text(encoding="utf-8")
    cafe = (root / cup_path).read_text(encoding="utf-8")
    heights = (root / height_path).read_text(encoding="utf-8")
    base = _body(furniture, "_beverage_base")
    tray_call = r"^\s*box\(" + r"\s*,\s*".join([rf"({NUMBER})"] * 6) + r"\s*,"
    tray_x, tray_z, width, depth, bottom, top = map(float, _literal(base, tray_call).groups())
    rest = _body(cafe, "_drink_surface_point")
    x, z, cup_h = map(float, _literal(
        rest, r"^[ \t]*return FurnitureArt\.KitchenGeometry\.surface\(" + VECTOR
        + rf"\s*,\s*({NUMBER})\s*,\s*rotation\)[ \t]*(?:#[^\n]*)?$",
    ).groups())
    spout = _body(furniture, "beverage_spout_path")
    spout_x, spout_z, spout_h = map(float, _literal(
        spout, r"^[ \t]*var end\s*=\s*KitchenGeometry\.surface\(" + VECTOR
        + rf"\s*,\s*({NUMBER})\s*,\s*rotation\)[ \t]*(?:#[^\n]*)?$",
    ).groups())
    height_body = _body(heights, "height")
    if not re.search(r"if source_height>=SOURCE_WORKTOP_HEIGHT:return source_height-DROP\b", height_body):
        raise UnsupportedSource("equipment height mapping no longer translates the upper branch")
    base_h = _number(heights, "SOURCE_WORKTOP_HEIGHT")
    if min(top, cup_h, spout_h) < base_h:
        raise UnsupportedSource("beverage contact moved outside the upper translation branch")
    _literal(_body(cafe, "_cup"), r"^[ \t]*outlined_ellipse\(bottom\+Vector2\(0,-CUP_RIM_HEIGHT\),")
    mouth_h = cup_h + _number(cafe, "CUP_RIM_HEIGHT")
    # The common height translation cancels. All quarter turns preserve planar contact and distance.
    surface = [(tray_x + sx * width * .5, tray_z + sz * depth * .5)
               for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    contact = support(surface, [(x, z)], surface_height=top, contact_height=cup_h,
                      height_tolerance=SOURCE_EPSILON)
    metadata = {"cup_source": cup_path, "height_source": height_path,
                "rotations_by_rigid_equivalence": [0, 1, 2, 3]}
    yield "furniture:beverage", "GEO13", AssemblyCheck(
        width > 0 and depth > 0 and top > bottom and contact.passed,
        {"part": "authored cup bottom anchor on tray", "tray_size_local_units": (width, depth),
         "tray_thickness_px": top - bottom, **contact.measured, **metadata},
        {"positive_tray_dimensions": True, **contact.expected},
    ), tray_path
    gap = spout_h - mouth_h
    yield "furniture:beverage", "GEO14", AssemblyCheck(
        gap > SOURCE_EPSILON,
        {"part": "authored outlet tip and cup mouth center", "height_gap_px": gap,
         "center_offset_local_units": (spout_x - x, spout_z - z), **metadata},
        {"minimum_height_gap_px_exclusive": SOURCE_EPSILON},
    ), tray_path


def observations(root: Path) -> Iterator[Observation]:
    """Yield sourced partial checks. Missing or unsupported inputs yield no pass."""
    for extract in (
        _table_observations, _table_support_observations, _authored_dining_clearance,
        _wall_observations, _sink_observations, _sink_outlet_observation, _beverage_observations,
    ):
        try:
            yield from extract(root)
        except (FileNotFoundError, UnsupportedSource):
            # The registry-level requirement stays UNKNOWN without this observation.
            continue
