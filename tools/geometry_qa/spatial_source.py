"""Partial GEO16–GEO20 observations against pinned production declarations.

These checks cover specific geometric inputs. They leave composed rendering,
live gameplay state, and unsupported extraction shapes unresolved.
"""

import json
import math
from pathlib import Path
import re
from typing import Iterator

from .assembly import AssemblyCheck
from .assembly_source import (
    GAMEPLAY,
    NUMBER,
    Observation,
    RENDERING,
    SOURCE_EPSILON,
    VECTOR,
    UnsupportedSource,
    _body,
    _declaration,
    _literal,
    _number,
)
from .spatial import circular_opening_entry, footprint_difference

MODEL = "game/scripts/core/cafe_model.gd"
FOOTPRINT = GAMEPLAY + "cafe_footprint.gd"
PRESET = GAMEPLAY + "cafe_starter_preset.gd"
OPENINGS = GAMEPLAY + "cafe_wall_openings.gd"
PARKING = "game/scripts/world/cafe_parking.gd"
CAR_GEOMETRY = RENDERING + "cafe_car_geometry.gd"
FLEET = "game/assets/exterior/blossom/PROVENANCE.json"
EXTERIOR = "game/scripts/world/exterior_environment.gd"
CAFE = RENDERING + "illustrated_cafe.gd"


def _source(root: Path, path: str) -> str:
    return (root / path).read_text(encoding="utf-8")


def _integer(source: str, name: str) -> int:
    value = _declaration(source, name)
    if not re.fullmatch(r"[+-]?\d+", value):
        raise UnsupportedSource(f"{name} is no longer an integer literal")
    return int(value)


def _numbers(text: str) -> tuple[float, ...]:
    if not re.fullmatch(r"\s*" + NUMBER + r"(?:\s*,\s*" + NUMBER + r")*\s*", text):
        raise UnsupportedSource("expected a numeric literal list")
    return tuple(map(float, text.split(",")))


def _exact(statement: str, expected: str) -> None:
    if re.sub(r"\s+", "", statement) != re.sub(r"\s+", "", expected):
        raise UnsupportedSource("observed source uses an unsupported declaration or operation")


def _contains(source: str, statement: str) -> None:
    if re.sub(r"\s+", "", statement) not in re.sub(r"\s+", "", source):
        raise UnsupportedSource("observed source uses an unsupported declaration or operation")


def _starter_floor(root: Path) -> Iterator[Observation]:
    preset = _source(root, PRESET)
    footprint_source = _source(root, FOOTPRINT)
    model = _source(root, MODEL)
    _contains(_body(preset, "floors"), '''
        for z in range(Footprint.DEPTH):
            for x in range(Footprint.WIDTH):
                result["%d,%d"%[x,z]]={"style":FLOOR_STYLE,"paid_cost":0}
    ''')
    _exact(_declaration(preset, "FLOOR_STYLE"), '"warm_oak"')
    _exact(_declaration(model, "BASE_WIDTH"), "Footprint.WIDTH")
    _exact(_declaration(model, "BASE_DEPTH"), "Footprint.DEPTH")
    _contains(_body(model, "_floor_owned_in"), "if cell.x<BASE_WIDTH and cell.y<BASE_DEPTH:return true")
    _contains(_body(preset, "structure"), '"floors":floors()')
    _contains(model, "var structure=StarterPreset.structure()")
    _contains(model, "floor_finishes.merge(structure.floors)")
    width, depth = (_integer(footprint_source, axis) for axis in ("WIDTH", "DEPTH"))
    if max(width, depth) > 256:
        raise UnsupportedSource("starter dimensions exceed source extractor bounds")
    # Independently specified by tests/building/test_starter_geometry.gd.
    expected = {(x, z) for x in range(12) for z in range(9)}
    installed = {(x, z) for x in range(width) for z in range(depth)}
    max_width, max_depth = (_integer(model, name) for name in ("MAX_WIDTH", "MAX_DEPTH"))
    known_owned = {cell for cell in installed if cell[0] < max_width and cell[1] < max_depth}
    difference = footprint_difference(expected, installed, known_owned)
    yield "floor:warm_oak", "GEO16", AssemblyCheck(
        not (difference.missing or difference.unexpected or difference.outside_ownership),
        {"part": "fresh starter floor input footprint", "extents_tiles": [width, depth],
         "tile_count": len(installed), "missing": sorted(difference.missing),
         "unexpected": sorted(difference.unexpected),
         "outside_ownership": sorted(difference.outside_ownership),
         "preset_source": PRESET, "ownership_source": MODEL},
        {"extents_tiles": [12, 9], "tile_count": 108, "outside_ownership": [],
         "contract_source": "tests/building/test_starter_geometry.gd"},
    ), FOOTPRINT


def _opening_extents(root: Path) -> Iterator[Observation]:
    source = _source(root, OPENINGS)
    aperture = _body(source, "aperture")
    _contains(aperture, '"bottom":0.0 if attachment.kind=="door" else WINDOW_BOTTOM')
    _contains(aperture, '"top":DOOR_TOP if attachment.kind=="door" else WINDOW_TOP')
    _contains(_body(source, "solid_panels"), 'height=WALL_HEIGHT if host.height=="full"')
    heights = (("door", 0.0, _number(source, "DOOR_TOP")),
               ("window", _number(source, "WINDOW_BOTTOM"), _number(source, "WINDOW_TOP")))
    host = _number(source, "WALL_HEIGHT")
    widths = _declaration(source, "WIDTHS")
    for kind, bottom, top in heights:
        width = float(_literal(widths, rf'"{kind}"\s*:\s*({NUMBER})').group(1))
        yield "opening:" + kind, "GEO17", AssemblyCheck(
            width > 0 and 0 <= bottom < top <= host,
            {"part": "full-wall aperture product extents", "width_tiles": width,
             "bottom_top_px": [bottom, top], "height_px": top - bottom, "host_top_px": host},
            {"positive_width": True, "height_condition": "0 <= bottom < top <= full host height"},
        ), OPENINGS


def _starter_access(root: Path) -> Iterator[Observation]:
    preset = _source(root, PRESET)
    footprint_source = _source(root, FOOTPRINT)
    model = _source(root, MODEL)
    source = _source(root, OPENINGS)
    _contains(_body(preset, "structure"), '"kind":"door","wall_ids":[door_id]')
    _contains(_body(preset, "structure"), '"width":Footprint.DOOR_WIDTH')
    _contains(_body(preset, "structure"), 'Walls.make("z",0,z,"full",WALL_MATERIAL)')
    _contains(_body(preset, "structure"), 'Footprint.WIDTH+int(Footprint.DOOR_START)+1')
    _exact(_declaration(footprint_source, "DOOR_START"), "float(ENTRANCE.y)")
    _exact(_declaration(footprint_source, "DOOR_WIDTH"), "DOOR_END - DOOR_START")
    width = float(_literal(_declaration(footprint_source, "DOOR_END"),
                           rf"^DOOR_START\s*\+\s*({NUMBER})$").group(1))
    position = float(_literal(_body(preset, "structure"), rf'"offset":({NUMBER})').group(1))
    clearance = float(_literal(_body(model, "_built_edge_blocked"),
                                rf"else openings,({NUMBER})\)").group(1))
    guard = _body(source, "point_in_door")
    near_tolerance = float(_literal(guard, rf"float\(cut.from\)\+clearance\+({NUMBER})").group(1))
    far_tolerance = float(_literal(guard, rf"float\(cut.to\)-clearance-({NUMBER})").group(1))
    tolerance = max(near_tolerance, far_tolerance)
    start = float(_literal(_declaration(footprint_source, "ENTRANCE"),
                           rf"Vector2i\(0,\s*({NUMBER})\)").group(1))
    low, high = position - width / 2, position + width / 2
    lateral = min(0.5 - max(0, low), min(1, high) - 0.5) - clearance
    yield "opening:door", "GEO20", AssemblyCheck(
        0 <= start < _integer(footprint_source, "DEPTH") and lateral > tolerance,
        {"part": "starter door grid midpoint envelope", "segment_z": start,
         "relative_aperture_tiles": [low, high], "center_clearance_tiles": lateral,
         "clearance_radius_tiles": clearance, "hosted_opening_source": OPENINGS},
        {"midpoint_clearance_exclusive_tiles": tolerance, "starter_host_in_bounds": True},
    ), PRESET


def _parking(root: Path) -> Iterator[Observation]:
    exterior = _source(root, EXTERIOR)
    parking = _source(root, PARKING)
    capacity = _integer(parking, "CAPACITY")
    positions = _numbers(_declaration(parking, "BAY_X")[1:-1])
    _contains(parking, "func bay_point(bay:int)->Vector2:return Vector2(BAY_X[bay],BAY_Z)")
    z = _number(parking, "BAY_Z")
    divider_list, front_value, rear_value = _literal(
        _body(exterior, "draw_ground"),
        rf'for x in \[({NUMBER}(?:\s*,\s*{NUMBER})+)\]:a.line\(a.iso\(x,({NUMBER})\),a.iso\(x,({NUMBER})\)',
    ).groups()
    front, rear = float(front_value), float(rear_value)
    divisions = _numbers(divider_list)
    car = _body(exterior, "draw_car")
    _contains(car, "Cars.draw(a,rect,axis,color,travel)")
    # Use evaluated Blender meshes including mirrors, without contact shadows.
    dimensions = json.loads(_source(root, FLEET)).get("half_extents_tiles", {})
    from .asset_sources import CAR_MODELS
    # Honey and Mist use the same body.
    models = {f"{i:02} | {name}" for i, name in enumerate(("Blossom", *CAR_MODELS[2:]), 1)}
    if (set(dimensions) != models
            or any(len(size) != 3 or not all(math.isfinite(x) and x > 0 for x in size)
                   for size in dimensions.values())):
        raise UnsupportedSource("missing or invalid fleet envelope")
    geometry = _source(root, CAR_GEOMETRY)
    _contains(_body(geometry, "bounds"), "var scale:float = (ground.y - artist.iso(at.x,at.y,1).y)*BODY_SCALE")
    scale = _number(geometry, "BODY_SCALE")
    half_width = scale * max(size[0] for size in dimensions.values())
    half_depth = scale * max(size[1] for size in dimensions.values())
    gaps = [right - left - 2 * half_width for left, right in zip(positions, positions[1:])]
    data = {"car_body_half_width_tiles": half_width, "car_body_half_depth_tiles": half_depth,
            "parking_behavior_source": PARKING, "baked_dimensions": FLEET}
    yield "generator:world/cafe_parking.gd", "GEO18", AssemblyCheck(
        half_width > 0 and len(positions) == capacity and all(gap >= -SOURCE_EPSILON for gap in gaps),
        {"part": "stationary adjacent passenger-car body rectangles",
         "body_gap_tiles": gaps, "capacity": capacity, "positions": positions, **data},
        {"adjacent_minimum_gap_tiles": 0, "one_position_per_bay": True,
         "roundoff_tolerance_tiles": SOURCE_EPSILON},
    ), EXTERIOR
    side_gaps = [
        min(x - half_width - left, right - x - half_width)
        for x, left, right in zip(positions, divisions, divisions[1:])
    ]
    front_back_gap = min(z - half_depth - front, rear - z - half_depth)
    yield "generator:world/cafe_parking.gd", "GEO19", AssemblyCheck(
        half_width > 0 and half_depth > 0 and len(side_gaps) == len(positions) == capacity == len(divisions) - 1
        and front_back_gap >= -SOURCE_EPSILON and all(gap >= -SOURCE_EPSILON for gap in side_gaps),
        {"part": "stationary car body within painted bay dividers", "side_gap_tiles": side_gaps,
         "front_back_gap_tiles": front_back_gap, "bay_dividers_tiles": divisions, **data},
        {"side_and_end_minimum_gap_tiles": 0, "one_rectangle_per_bay": True,
         "roundoff_tolerance_tiles": SOURCE_EPSILON},
    ), EXTERIOR


def _beverage(root: Path) -> Iterator[Observation]:
    source = _source(root, CAFE)
    cup = _body(source, "_cup")
    station = _body(source, "_station_payloads")
    center_x, radius_x, _ = map(float, _literal(
        cup, rf"outlined_ellipse\(bottom\+Vector2\(({NUMBER}),-CUP_RIM_HEIGHT\),{VECTOR},",
    ).groups())
    _contains(station, "var rim=bottom-Vector2(0,CUP_RIM_HEIGHT)")
    _contains(station, "_cup(bottom,fill)")
    rotations = _numbers(_literal(station, r"posmod\(rotation,4\) in \[([^\]]+)\]").group(1))
    ax, ay, bx, by = map(float, _literal(station, r"line\(rim-" + VECTOR + r",rim\+" + VECTOR).groups())
    if radius_x <= 0:
        entry = None
    else:
        # Take height as minus canvas Y in this 2D artwork measurement only.
        entry = circular_opening_entry((-ax, 0, ay), (bx, 0, -by), (center_x, 0), 0, radius_x)
    yield "furniture:beverage", "GEO19", AssemblyCheck(
        entry is not None and entry.radial_clearance >= 0,
        {"part": "authored stream centerline crossing cup center-height chord",
         "rotations_with_visible_stroke": rotations, "rim_center_x_px": center_x,
         "rim_chord_semiaxis_px": radius_x,
         "crossing_x_px": entry.point[0] if entry else None,
         "chord_margin_px": entry.radial_clearance if entry else None},
        {"centerline_crosses_within_authored_chord": True},
    ), CAFE


def observations(root: Path) -> Iterator[Observation]:
    """Yield supported source-only checks. Missing evidence remains unresolved."""
    for extract in (_starter_floor, _opening_extents, _starter_access, _parking, _beverage):
        try:
            yield from extract(root)
        except (FileNotFoundError, UnsupportedSource):
            continue
