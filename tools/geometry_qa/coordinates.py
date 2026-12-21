"""Compare named, production-API coordinate observations to an offline model.

This covers the scoped capture cases. Raster ownership, all camera transitions,
and validation of individual production assets require separate evidence.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import floor, isfinite, ulp

from .kernel import (
    FURNITURE,
    WORLD,
    PresentationCamera,
    checkout_height,
    ground_quarter_turn,
    kitchen_height,
)

CAPTURE_KIND = "godot-production-coordinate-api-v1"
CAPTURE_MARKER = "GEOMETRY_COORDINATE_OBSERVATIONS "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_coordinates.gd"

_CAMERA_CASES = {
    "landscape": ((1360, 880), (12, -7), 0.8, False),
    "portrait": ((540, 900), (-19, 11), 1.25, False),
    "wall_detail": ((1024, 768), (32, 14), 1.1, True),
}
# The fixture starts with a 12 × 9 owned plot and its 3-cell first reveal ring.
# Derive the range of the presentation camera from the fixture contract rather
# than computing expectations from the size reported by the runtime.
_STARTER_VIEW_CELLS = (15, 12)
_WORLD_POINTS = (
    (0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 23), (-2.75, 4.125, 19),
)
_GROUND_PIXELS = ((38, 64), (-16, 725), (732.5, 341.25))
_LOCAL_POINTS = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0.31, -0.22, 16), (-0.28, 0.37, 42))
_HEIGHTS = (-4, 0, 1, 1.001, 14.5, 20, 28.999, 29, 29.001, 43)
_LOCAL_ORIGIN = (-8, 33)
_HEIGHT_MAPS = {"plain": float, "kitchen": kitchen_height, "checkout": checkout_height}
_PICKING_EXPECTATIONS = {
    # At (261.5, 527.25) the oak seat is transparent, 19.5 px left
    # and 9.75 px above its cell centre. Keep this floor edge clear.
    # The paired seat and tabletop both select the logical dining set.
    "ground_cells": ((1, 3), (2, 3), (3, 3), (-1, 0), (0, 0), (2, 2), (2, 3), (0, 2), (2, 3), (0, 0)),
    "logical_items": (-1, -1, -1, -1, -1, -1, -1, 11, 11, -1),
    "view_membership": (True, True, False, False, False),
    "play_pick": -1,
}
# The fixture starts already seated. The chair starts pulled in .15
# and releases by .20 of dismount. The guest moves at most .15 per .1 s
# towards the standing offset of -.055 along the seat-to-table axis.
_SEAT_CHAIR = tuple((x, 0) for x in (.15, .15, .15, .15, 0, 0, 0))
_SEAT_LOGICAL = (2.5, 3.5)
_SEAT_VISUAL = tuple((x, 3.5) for x in (2.66, 2.66, 2.66, 2.66, 2.51, 2.445, 2.445))

# The pinned engine stores Vector2 coordinates as binary32. At this fixture's
# viewport scale these tolerances allow a few representable positions of
# rounding through basis, translation and inversion. They are coordinate API
# tolerances and do not imply any physical or visual acceptance thresholds.
_CANVAS_EPSILON = 0.001
_GROUND_EPSILON = 0.00005
_SCALE_EPSILON = 0.000002


@dataclass(frozen=True)
class CoordinateComparison:
    rule: str
    case: str
    status: str
    measured: object
    expected: object
    tolerance: float
    source_revision: str
    observation: str


def _finite_number(value: object) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _shape_matches(actual: object, expected: object) -> bool:
    if isinstance(expected, tuple):
        return (
            isinstance(actual, (tuple, list))
            and len(actual) == len(expected)
            and all(_shape_matches(a, e) for a, e in zip(actual, expected))
        )
    if isinstance(expected, bool):
        return isinstance(actual, bool)
    return _finite_number(actual)


def _close(actual: object, expected: object, tolerance: float) -> bool:
    if isinstance(expected, tuple):
        return all(_close(a, e, tolerance) for a, e in zip(actual, expected))
    if isinstance(expected, bool):
        return actual is expected
    return abs(actual - expected) <= tolerance


def _one(rows: object, **keys) -> Mapping:
    if not isinstance(rows, list):
        return {}
    candidates = [
        row for row in rows if isinstance(row, Mapping)
        and all(type(row.get(k)) is type(v) and row.get(k) == v for k, v in keys.items())
    ]
    return candidates[0] if len(candidates) == 1 else {}


def _camera_reference(case: str) -> tuple[tuple[int, int], PresentationCamera]:
    (width, height), pan, zoom, detail = _CAMERA_CASES[case]
    map_width, map_depth = _STARTER_VIEW_CELLS
    play_size = (max(250, width - 52), max(260, height - 250))
    bounds_width = (map_width + map_depth) * 39
    bounds_height = 128 + (map_width + map_depth) * 19.5
    frame_center = (26 + play_size[0] * 0.5, 104 + play_size[1] * 0.5)
    focus = (-map_depth * 39 + bounds_width * 0.5, -128 + bounds_height * 0.5)
    ui_scale = min(play_size[0] / bounds_width, play_size[1] / bounds_height)
    if case == "portrait":
        ui_scale = max(0.50, min((width - 36) / 430, (height - 300) / 500))
        frame_center = (width * 0.5, (height - 90) * 0.5)
        focus = (175, 155)
    if detail:
        origin = (width * 0.80 + pan[0], 130 * ui_scale + pan[1])
    else:
        origin = tuple(p + center - value * ui_scale * zoom for p, center, value in zip(pan, frame_center, focus))
    return play_size, PresentationCamera(origin, ui_scale, zoom, detail)


def compare_coordinates(
    report: Mapping, *, expected_source_revision: str,
) -> tuple[CoordinateComparison, ...]:
    """Compare a capture. Missing, malformed, or stale evidence is UNKNOWN."""
    source_valid = (
        report.get("capture_kind") == CAPTURE_KIND
        and report.get("source_revision") == expected_source_revision
        and isinstance(report.get("godot"), str)
        and bool(report.get("godot"))
    )
    comparisons = []

    def compare(rule, case, observed, expected, tolerance, key):
        if not source_valid or expected is None or not _shape_matches(observed, expected):
            status = "UNKNOWN"
        else:
            status = "PASS" if _close(observed, expected, tolerance) else "FAIL"
        comparisons.append(CoordinateComparison(
            rule, case, status, observed, expected, tolerance, expected_source_revision,
            key if source_valid else "missing or mismatched capture provenance",
        ))

    for case, (viewport, _, zoom, detail) in _CAMERA_CASES.items():
        row = _one(report.get("cameras"), case=case) if source_valid else {}

        def camera(rule, key, expected, tolerance=_CANVAS_EPSILON):
            compare(rule, f"camera/{case}/{key}", row.get(key), expected, tolerance, f"cameras/{case}/{key}")

        play_size, reference = _camera_reference(case)
        camera("GEO01", "viewport", viewport, 0.0)
        camera("GEO02", "map_size", _STARTER_VIEW_CELLS, 0.0)
        camera("GEO01", "wall_detail", detail, 0.0)
        camera("GEO04", "play_rect", ((26, 104), play_size))
        camera("GEO02", "zoom", zoom, _SCALE_EPSILON)
        camera("GEO02", "ui_scale", reference.ui_scale, _SCALE_EPSILON)
        camera("GEO05", "origin", reference.origin)
        expected_tile = (WORLD.horizontal_step * reference.scale, WORLD.vertical_step * reference.scale)
        camera("GEO02", "tile", expected_tile)
        projection = tuple(reference.project(p) for p in _WORLD_POINTS)
        camera("GEO03", "projection", projection)
        inverse = tuple(reference.unproject_at_elevation(p, elevation=0)[:2] for p in _GROUND_PIXELS)
        camera("GEO01", "ground_inverse", inverse, _GROUND_EPSILON)
        camera("GEO38", "ground_cells", tuple((floor(x), floor(z)) for x, z in inverse), 0.0)
        visual = (2.875, 3.375)
        camera("GEO05", "visual_anchor", visual, _GROUND_EPSILON)
        transforms = tuple(reference.character_to_canvas(visual, mirrored=m) for m in (False, True))
        character = tuple((t.point((0, 0)), t.point((8, -10))) for t in transforms)
        camera("GEO04", "character_transform", character)

    def group(name, checks):
        raw = report.get(name)
        row = raw if isinstance(raw, Mapping) else {}
        for key, (rule, expected, tolerance) in checks.items():
            compare(rule, f"{name}/{key}", row.get(key), expected, tolerance, f"{name}/{key}")

    _, landscape = _camera_reference("landscape")
    resize_anchor = landscape.unproject_at_elevation((680, 492), elevation=0)[:2]
    zoom_anchor = landscape.unproject_at_elevation((695, 470), elevation=0)[:2]
    group("transition", {
        "resize_anchors": ("GEO36", (resize_anchor,) * 4, _GROUND_EPSILON),
        "resize_zooms": ("GEO36", (0.8,) * 4, _SCALE_EPSILON),
        "zoom_anchors": ("GEO36", (zoom_anchor,) * 3, _GROUND_EPSILON),
        "zoom_levels": ("GEO36", (0.8, 0.96, 0.8), _SCALE_EPSILON),
        "zoom_final_origin": ("GEO05", landscape.origin, _CANVAS_EPSILON),
        "zoom_final_hover": ("GEO38", tuple(map(floor, zoom_anchor)), 0.0),
    })
    group("picking", {key: ("GEO38", expected, 0.0) for key, expected in _PICKING_EXPECTATIONS.items()})
    pick_camera = PresentationCamera((320, 420), 1, 1)
    group("seating", {
        "chair_offsets": ("GEO05", _SEAT_CHAIR, _GROUND_EPSILON),
        "visual_anchors": ("GEO05", _SEAT_VISUAL, _GROUND_EPSILON),
        "canvas_anchors": ("GEO03", tuple(pick_camera.project((*point, 0)) for point in _SEAT_VISUAL), _CANVAS_EPSILON),
        "logical_positions": ("GEO01", (_SEAT_LOGICAL,) * len(_SEAT_VISUAL), 0.0),
    })

    for turn in range(4):
        for mode, height_map in _HEIGHT_MAPS.items():
            row = _one(report.get("furniture"), turn=turn, mode=mode) if source_valid else {}
            case = f"furniture/{mode}/{turn}"
            points = []
            for x, z, h in _LOCAL_POINTS:
                ground = ground_quarter_turn((x, z), turn)
                p = FURNITURE.project((*ground, height_map(h)))
                points.append((p[0] + _LOCAL_ORIGIN[0], p[1] + _LOCAL_ORIGIN[1]))
            actual = row.get("points")
            compare("GEO04", case, actual, tuple(points), _CANVAS_EPSILON, f"{case}/points")
            pivot = actual[0] if isinstance(actual, (tuple, list)) and actual else None
            compare("GEO05", f"{case}/pivot", pivot, _LOCAL_ORIGIN, _CANVAS_EPSILON, f"{case}/points/0")

    heights = report.get("heights") if source_valid else {}
    for mode in ("kitchen", "checkout"):
        case = f"heights/{mode}"
        values = heights.get(mode) if isinstance(heights, Mapping) else None
        expected = tuple(_HEIGHT_MAPS[mode](h) for h in _HEIGHTS)
        # Scalar GDScript floats are double precision, separate from Vector2 storage.
        tolerance = 32 * ulp(max(map(abs, expected)))
        compare("GEO02", case, values, expected, tolerance, case)

    return tuple(comparisons)
