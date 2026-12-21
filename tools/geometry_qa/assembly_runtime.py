"""Independent comparisons of captured production assembly measurements."""

from __future__ import annotations

from collections.abc import Mapping
import math
from typing import NamedTuple

from .assembly import AssemblyCheck, alignment, modular_connection, topology
from .kernel import FURNITURE, WORLD, ground_quarter_turn


CAPTURE_KIND = "godot-production-assembly-api-v1"
CAPTURE_MARKER = "GEOMETRY_ASSEMBLY_OBSERVATIONS "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_assembly.gd"

OPENINGS_SOURCE = "game/scripts/gameplay/cafe_wall_openings.gd"
WALLS_SOURCE = "game/scripts/gameplay/cafe_walls.gd"
DINING_SOURCE = "game/scripts/gameplay/cafe_dining_sets.gd"
STOVE_SOURCE = "game/scripts/rendering/illustrated_furniture.gd"
KITCHEN_SOURCE = "game/scripts/rendering/kitchen_worktop_geometry.gd"
WALL_CONTRACT = "docs/design/starter-wall-grid-segments.md"
STOVE_CONTRACT = "tests/presentation/test_stove_full_tile.gd"
CONTACT_STUDY = "docs/art-audio/art-scale-contact-011.md"

GROUND_TOLERANCE = 0.00001  # Native Vector2 ground coordinates are float32.
CANVAS_TOLERANCE = 0.001  # Presentation-pixel budget for the scoped primitive comparisons.
HOST_CASES = ("door", "window", "gap", "half", "perpendicular", "beyond_span", "unused_host", "overlap")
DINING_KINDS = {
    "table_set": ("oak_single", "chair"),
    "table_set_cottage": ("cottage_single", "chair"),
    "table_set_retro": ("retro_single", "chair"),
    "table_set_refined": ("refined_single", "chair"),
    "table_set_legacy_bench": ("legacy_bench", "bench"),
}
DINING_DIRECTIONS = ((0, 1), (-1, 0), (0, -1), (1, 0))


class AssemblyObservation(NamedTuple):
    asset_id: str
    rule: str
    check: AssemblyCheck
    case: str

def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _point(value):
    return isinstance(value, (tuple, list)) and len(value) == 2 and all(map(_number, value))


def _same(actual, expected, tolerance):
    if isinstance(expected, (list, tuple)):
        return (
            isinstance(actual, (list, tuple))
            and len(actual) == len(expected)
            and all(_same(a, e, tolerance) for a, e in zip(actual, expected))
        )
    if _number(expected):
        return _number(actual) and abs(actual - expected) <= tolerance
    return type(actual) is type(expected) and actual == expected


def _select(rows, **keys):
    if isinstance(rows, list):
        matches = [
            row for row in rows
            if isinstance(row, Mapping) and all(
                _same(row.get(key), value, 0) for key, value in keys.items()
            )
        ]
        if len(matches) == 1:
            return matches[0]
    return {}


def _observation(asset, rule, case, part, sources, measured, expected, verdict):
    return AssemblyObservation(asset, rule, AssemblyCheck(verdict, {
        "part": part, "sources": sources, "value": measured,
    }, expected), case)


def _opening_row(axis, case, row):
    valid = case in ("door", "window")
    kind = "window" if case == "window" else "door"
    expected = {"has_host": case not in ("gap", "half", "perpendicular"), "support_accepted": valid}
    measured = {field: row.get(field) for field in expected}
    observed = all(type(value) is bool for value in measured.values())
    yield _observation(
        f"opening:{kind}", "GEO12", f"hosted/{axis}/{case}/support",
        "hosted opening and exact installed member support", (OPENINGS_SOURCE, WALLS_SOURCE),
        measured, {**expected, "reference": WALL_CONTRACT},
        measured == expected if observed else None,
    )
    if not valid:
        return

    base = (2, 3)
    tangent = (1, 0) if axis == "x" else (0, 1)
    def location(offset):
        return tuple(base_i + offset * direction for base_i, direction in zip(base, tangent))

    half_width = .35 if kind == "window" else .5
    bottom, top = (43, 91) if kind == "window" else (0, 120)
    low, high = 1 - half_width, 1 + half_width
    expected_opening = {
        "a": location(low), "b": location(high), "bottom": bottom, "top": top,
        "host_a": base, "host_b": location(2), "wall_ids": ("first", "second"),
    }
    opening = row.get("opening")
    opening_present = isinstance(opening, dict)
    yield _observation(
        f"opening:{kind}", "GEO06", f"hosted/{axis}/{case}/aperture",
        "installed opening span and elevation", (OPENINGS_SOURCE, WALLS_SOURCE),
        opening, {**expected_opening, "ground_tolerance_tiles": GROUND_TOLERANCE, "reference": WALL_CONTRACT},
        all(_same(opening.get(field), value, GROUND_TOLERANCE) for field, value in expected_opening.items())
        if opening_present else None,
    )

    expected_panels = [(0, low, 0, 128)]
    if bottom:
        expected_panels.append((low, high, 0, bottom))
    expected_panels.extend(((low, high, top, 128), (high, 2, 0, 128)))
    panels = row.get("panels")
    panel_values = None
    panel_keys = ("from", "to", "bottom", "top")
    if isinstance(panels, list) and all(isinstance(p, Mapping) for p in panels):
        panel_values = [tuple(p.get(key) for key in panel_keys) for p in panels]
    yield _observation(
        f"opening:{kind}", "GEO14", f"hosted/{axis}/{case}/panels",
        "solid wall panels around the opening", (OPENINGS_SOURCE,),
        panel_values, {"panel_order": panel_keys, "panels": expected_panels, "reference": WALL_CONTRACT},
        _same(panel_values, expected_panels, GROUND_TOLERANCE) if panel_values is not None else None,
    )

    if kind == "door":
        raw_members = row.get("members")
        members = None
        if isinstance(raw_members, list) and len(raw_members) == 2 and all(isinstance(unit, Mapping) for unit in raw_members):
            endpoints = [(unit.get("a"), unit.get("b")) for unit in raw_members]
            if all(_point(p) for edge in endpoints for p in edge):
                members = tuple(tuple(tuple(point) for point in edge) for edge in endpoints)
        connection = None
        if members is not None and all(first != last for first, last in members):
            connection = modular_connection(*members, endpoint_tolerance=GROUND_TOLERANCE, require_parallel=True)
        yield _observation(
            "wall-height:full", "GEO15", f"hosted/{axis}/contiguous-members",
            "ordered installed wall seam", (OPENINGS_SOURCE, WALLS_SOURCE), members,
            {"parallel_forward": True, "endpoint_tolerance_tiles": GROUND_TOLERANCE, "reference": WALL_CONTRACT},
            connection.passed if connection else None if members is None else False,
        )
        if axis == "x":
            yield from _corner_row(members, row.get("corner"))


def _corner_row(members, perpendicular_row):
    corner = None
    if isinstance(perpendicular_row, Mapping):
        start, end = perpendicular_row.get("a"), perpendicular_row.get("b")
        if _point(start) and _point(end):
            corner = tuple(start), tuple(end)
    measured = None if members is None or corner is None else (members[0], corner)
    verdict = None
    if measured is not None:
        verdict = all(a != b for a, b in measured) and alignment(
            *measured, perpendicular=True, max_angle_error_degrees=0.001,
        ).passed
    yield _observation(
        "wall-height:full", "GEO10", "hosted/x/right-angle-wall",
        "grid-axis alignment for adjoining walls", (OPENINGS_SOURCE, WALLS_SOURCE),
        measured, {"perpendicular": True, "angular_tolerance_degrees": .001, "reference": WALL_CONTRACT}, verdict,
    )


def _dining_row(kind, turn, row):
    variant, seat = DINING_KINDS[kind]
    dx, dz = DINING_DIRECTIONS[turn]
    expected_parts = [("table", 6, 4, turn, variant), (seat, 6 + dx, 4 + dz, turn, variant)]
    parts = row.get("parts")
    accepted = row.get("accepted")
    values = None
    if isinstance(parts, list) and all(isinstance(p, Mapping) for p in parts):
        values = [tuple(part.get(field) for field in (
            "kind", "x", "z", "rot", "dining_variant",
        )) for part in parts]
    actual_acceptance = values is not None and type(accepted) is bool
    yield _observation(
        f"dining:{kind}", "GEO15", f"dining/{kind}/{turn}/members", "dining table and seat assembly",
        (DINING_SOURCE,), {"parts": values, "accepted": accepted},
        {"parts": expected_parts, "accepted": True, "units": "world tiles"},
        _same(values, expected_parts, 0) and accepted if actual_acceptance else None,
    )

    connection = row.get("connection")
    if not isinstance(connection, Mapping):
        connection = {}
    # An owned set has one binding regardless of which member is selected.
    # Rotate the table-to-seat vector +90 degrees and translate both members.
    next_turn = (turn + 1) % 4
    expected_move = [(43, "table", 3, 6, next_turn, variant),
                     (17, seat, 3 - dz, 6 + dx, next_turn, variant)]
    moved = connection.get("moved")
    links = connection.get("links")
    link_rows = moves = None
    if isinstance(links, list) and all(isinstance(link, Mapping) for link in links):
        link_rows = [tuple(link.get(k) for k in ("id", "table_id", "seat_id", "rot", "variant"))
                     for link in links]
    if isinstance(moved, list) and all(isinstance(pair, list) and all(isinstance(part, Mapping)
                                      for part in pair) for pair in moved):
        moves = [[tuple(part.get(k) for k in ("id", "kind", "x", "z", "rot", "dining_variant"))
                  for part in pair] for pair in moved]
    expected_links = [(43, 43, 17, turn, variant)]
    yield _observation(
        f"dining:{kind}", "GEO15", f"dining/{kind}/{turn}/reconnect", "existing pair from either member",
        (DINING_SOURCE,), {"links": link_rows, "moves": moves},
        {"links": expected_links, "moves": [expected_move, expected_move]},
        _same(link_rows, expected_links, 0) and _same(moves, [expected_move, expected_move], 0)
        if link_rows is not None and moves is not None else None,
    )
    checks = connection.get("checks")
    expected = {"connected": True, "stale_turn": False, "wrong_kind": False, "missing": False,
                "wrong_guest": False, "offset_0_0": False, "offset_1_1": False,
                f"offset_{2 * dx}_{2 * dz}": False}
    observed = isinstance(checks, Mapping) and all(type(checks.get(k)) is bool for k in expected)
    yield _observation(
        f"dining:{kind}", "GEO15", f"dining/{kind}/{turn}/binding", "valid and broken owned links",
        (DINING_SOURCE,), checks, expected, checks == expected if observed else None,
    )


def _stroke_points(value):
    return isinstance(value, list) and all(
        isinstance(stroke, list) and all(_point(point) for point in stroke) for stroke in value
    )


def _match_rectangle(face, expected):
    return len(face) == 4 and all(
        sum(math.dist(vertex, point) <= CANVAS_TOLERANCE for point in face) == 1 for vertex in expected
    )


def _stove_row(turn, row):
    asset = "furniture:stove"
    sources = (STOVE_SOURCE, KITCHEN_SOURCE)
    faces = row.get("base_faces")
    stove_deck = tuple(WORLD.project((x, z, 22)) for x, z in (
        (-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5),
    ))
    matches = None
    if _stroke_points(faces):
        matches = [face for face in faces if _match_rectangle(face, stove_deck)]
    yield _observation(
        asset, "GEO06", f"stove/{turn}/deck", "full tile static stovetop",
        sources, matches, {"top_polygon": stove_deck, "units": "presentation px", "reference": STOVE_CONTRACT},
        len(matches) == 1 if matches is not None else None,
    )

    lines = row.get("base_lines")
    shapes = row.get("vessel_polygons")
    contour = None
    if _stroke_points(shapes) and len(shapes) == 1 and len(shapes[0]) >= 8 and not len(shapes[0]) % 2:
        contour = tuple(tuple(p) for p in shapes[0])
    lower_arc = None
    if contour is not None:
        lower_arc = contour[len(contour) // 2:]
    topology_check = topology(contour) if contour is not None else None
    observed_shape = _stroke_points(shapes)
    yield _observation(
        asset, "GEO08", f"stove/{turn}/body-contour", "continuous raw tapered pan contour",
        (STOVE_SOURCE,), topology_check.measured if topology_check else shapes,
        {"one_simple_body_contour": True, "units": "presentation px"},
        topology_check.passed if topology_check else False if observed_shape else None,
    )

    # Scope the support contact to the geometric anchors of the three grate
    # strokes and the lower vessel arc. The ellipse drawn around the contact
    # plane conveys stylized depth and is not a physical collision volume.
    grate = None
    if _stroke_points(lines):
        grate = [stroke for stroke in lines if len(stroke) == 2 and abs(stroke[0][0] - stroke[1][0]) <= CANVAS_TOLERANCE]
    lower_center = tuple((a + b) / 2 for a, b in zip(lower_arc[0], lower_arc[-1])) if lower_arc else None
    supports = tuple(FURNITURE.project((*ground_quarter_turn(p, turn), 25)) for p in (
        (-.247, 0.0), (.247, 0.0), (0.0, .247),
    ))
    attachment_known = grate is not None and observed_shape
    support_check = (
        grate is not None and len(grate) == 3
        and all(sum(math.dist(stroke[1], p) <= CANVAS_TOLERANCE for stroke in grate) == 1 for p in supports)
        and _same(lower_center, (0.0, -25.0), CANVAS_TOLERANCE)
    )
    yield _observation(
        asset, "GEO13", f"stove/{turn}/grate-support", "static grate and pan contact anchors",
        sources, {"grate": grate, "pan_anchor": lower_center},
        {"supports": supports, "presentation_height": 25, "pan_anchor": (0, -25), "height_reference": CONTACT_STUDY},
        support_check if attachment_known else None,
    )

    rims = row.get("vessel_rims")
    food = row.get("food_anchor")
    rims_known = isinstance(rims, list) and all(isinstance(rim, Mapping) for rim in rims)
    rim_center = rims[0].get("center") if rims_known and rims else None
    radii = tuple(rim.get("radii") for rim in rims) if rims_known else None
    lid_and_bowl = radii is not None and len(radii) == 2 and all(_point(size) for size in radii)
    checked = False if rims_known and len(rims) != 2 else None
    if lid_and_bowl:
        bowl, lid = radii
        checked = all(0 < cap <= opening + CANVAS_TOLERANCE for opening, cap in zip(bowl, lid))
    yield _observation(
        asset, "GEO07", f"stove/{turn}/lid-radii", "neutral lid against its corresponding pan rim",
        (STOVE_SOURCE,), radii, {"bowl_then_lid_radii_px": True, "lid_inside_rim_on_both_axes": True},
        checked,
    )
    yield _observation(
        asset, "GEO12", f"stove/{turn}/food-plane", "pan rim and authored food anchor registration",
        sources, {"pan_rim_center": rim_center, "food_anchor": food},
        {"pan_rim_center": (0, -32), "food_anchor": (0, -32), "height_reference": CONTACT_STUDY},
        _same(rim_center, (0, -32), CANVAS_TOLERANCE) and _same(food, (0, -32), CANVAS_TOLERANCE)
        if rims_known and _point(food) else None,
    )


def compare_assembly(payload, expected_revision):
    """Compare named fixture rows. Missing, duplicated and stale evidence stays unknown."""
    valid = (
        isinstance(payload, Mapping) and payload.get("capture_kind") == CAPTURE_KIND
        and payload.get("source_revision") == expected_revision
        and isinstance(payload.get("godot"), str) and bool(payload["godot"])
    )
    data = payload if valid else {}
    results = []
    for axis in ("x", "z"):
        for case in HOST_CASES:
            results.extend(_opening_row(axis, case, _select(data.get("hosted"), axis=axis, case=case)))
    for kind in DINING_KINDS:
        for turn in range(4):
            results.extend(_dining_row(kind, turn, _select(data.get("dining"), kind=kind, turn=turn)))
    for turn in range(4):
        results.extend(_stove_row(turn, _select(data.get("stove"), turn=turn)))
    return tuple(results)
