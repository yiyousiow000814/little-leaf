"""Check the projected, pre-raster vessel and stream authored by the station."""
from __future__ import annotations

from collections.abc import Mapping
from math import hypot

from .spatial_runtime import SpatialComparison, _finite

CAPTURE_KIND = "godot-station-drink-geometry-v1"
CAPTURE_MARKER = "GEOMETRY_DRINK_OBSERVATIONS "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_spatial_drinks.gd"
PHASES = ("dry", "shallow", "quarter", "half", "three_quarters", "filled", "ready", "stale")
_FILLS = frozenset(("shallow", "quarter", "half", "three_quarters"))
_CHANNELS = ("round", "ellipse", "mouth", "line")
_EPSILON = 0.0001


def _point(value):
    return isinstance(value, (tuple, list)) and len(value) == 2 and all(map(_finite, value))


def _rounded(value):
    return (
        isinstance(value, (tuple, list)) and len(value) == 2
        and isinstance(value[0], list) and len(value[0]) >= 3
        and all(map(_point, value[0])) and _finite(value[1])
    )


def _ellipse(value):
    return isinstance(value, (tuple, list)) and len(value) == 2 and all(map(_point, value))


def _line(value):
    return (isinstance(value, (tuple, list)) and len(value) == 3
            and _point(value[0]) and _point(value[1]) and _finite(value[2]))


def _channels(row):
    return isinstance(row, Mapping) and all(
        isinstance(row.get(key), list) and all(map(parse, row[key]))
        for key, parse in zip(_CHANNELS, (_rounded, _ellipse, _ellipse, _line))
    )


def _edges(points):
    return zip(points, points[1:] + points[:1])


def _container_margin(body, contents, surface):
    """Check the authored convex envelope before corner trim."""
    area2 = sum(a[0] * b[1] - a[1] * b[0] for a, b in _edges(body))
    if abs(area2) <= _EPSILON or min(surface[1]) <= 0:
        return None
    orientation = 1 if area2 > 0 else -1
    center, radii = surface
    margins = []
    for a, b in _edges(body):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        if length <= _EPSILON:
            return None
        nx, ny = orientation * -dy / length, orientation * dx / length

        def distance(point):
            return nx * (point[0] - a[0]) + ny * (point[1] - a[1])

        if min(map(distance, body)) < -_EPSILON:
            return None
        margins.append(min(
            min(map(distance, contents)),
            distance(center) - hypot(nx * radii[0], ny * radii[1]),
        ))
    return min(margins)


def _rim_margin(mouth, line):
    """Check the centerline crossing using the horizontal chord of the drawn rim."""
    (cx, cy), (radius, vertical) = mouth
    start, finish, width = line
    dy = finish[1] - start[1]
    if min(radius, vertical, width, dy) <= _EPSILON or not start[1] < cy < finish[1]:
        return None
    dx = finish[0] - start[0]
    crossing_x = start[0] + dx * (cy - start[1]) / dy
    # The infinite strip conservatively bounds the finite stroke at this chord.
    strip_half_width = width * hypot(dx, dy) / (2 * dy)
    return radius - abs(cx - crossing_x) - strip_half_width


def compare_drinks(receipt: Mapping, *, expected_source_revision: str) -> tuple[SpatialComparison, ...]:
    """Missing or malformed evidence stays UNKNOWN. Supported faults become FAIL."""
    claim = receipt if isinstance(receipt, Mapping) else {}
    source_valid = (
        claim.get("capture_kind") == CAPTURE_KIND
        and claim.get("source_revision") == expected_source_revision
        and isinstance(claim.get("godot"), str)
        and bool(claim.get("godot"))
    )
    rows = claim.get("cases") if source_valid else None
    if not isinstance(rows, Mapping):
        rows = {}
    results = []

    def record(case, measured, expected, passed):
        results.append(SpatialComparison(
            "furniture:beverage", "GEO19", case,
            "UNKNOWN" if passed is None else "PASS" if passed else "FAIL",
            measured, expected, _EPSILON, expected_source_revision,
            case if source_valid else "missing or mismatched capture provenance",
        ))

    for turn in range(4):
        for phase in PHASES:
            key = f"{turn}/{phase}"
            row = rows.get(key)
            known = _channels(row)
            present = phase != "stale"
            liquid = present and phase != "dry"
            stream = turn in (0, 3) and phase in _FILLS
            if known:
                rounds, ellipses, mouths, lines = (row[name] for name in _CHANNELS)
            else:
                rounds, ellipses, mouths, lines = (), (), (), ()
            expected = {
                "cup_regions": int(present) + int(liquid),
                "ellipses": int(present) + int(liquid),
                "cup_mouths": int(present),
            }
            measured = {
                "cup_regions": len(rounds), "ellipses": len(ellipses),
                "cup_mouths": len(mouths),
            }
            matches = measured == expected
            record(f"drinks/{key}/occupancy", measured if known else None, expected, matches if known else None)
            if liquid:
                margin = _container_margin(rounds[0][0], rounds[1][0], ellipses[1]) if matches else None
                record(f"drinks/{key}/liquid_envelope", {"clearance_px": margin} if known else None,
                       {"min_clearance_px": 0},
                       margin is not None and margin >= -_EPSILON if known else None)
            expected_count = int(present) + int(stream)  # Highlight plus visible pour.
            count = len(lines)
            crossing = _rim_margin(mouths[0], lines[1]) if stream and count == 2 and len(mouths) == 1 else None
            record(f"drinks/{key}/rim_entry",
                   {"lines": count, "crossing_clearance_px": crossing} if known else None,
                   {"lines": expected_count, "min_crossing_clearance_px": 0 if stream else None},
                   count == expected_count and (not stream or crossing is not None and crossing >= -_EPSILON)
                   if known else None)
    return tuple(results)


def first_pour(claim, revision):
    """Measure whether the capture sampled the low-fill escape boundary."""
    rows = claim.get("cases")
    if (claim.get("source_revision") != revision or claim.get("capture_kind") != CAPTURE_KIND
            or not isinstance(rows, Mapping)):
        rows = {}
    for turn in range(4):
        # An ordinary quarter-fill cannot establish first-pour containment.
        # Require a positive liquid band thinner than the full cap's radius
        # minus the bottom inset, where the untrimmed ellipse would escape.
        shallow, full = rows.get(f"{turn}/shallow"), rows.get(f"{turn}/filled")
        depth = limit = None
        if (_channels(shallow) and _channels(full) and len(shallow["round"]) == 2
                and len(full["ellipse"]) == 2):
            vessel, juice = (r[0] for r in shallow["round"])
            base = max(v[1] for v in juice)
            depth = base - min(v[1] for v in juice)
            limit = full["ellipse"][1][1][1] - (max(v[1] for v in vessel) - base)
        # Without a witness, leave the mandatory case absent. The contract
        # then reports UNKNOWN even if the other 88 measurements all pass.
        if depth is None or not 0 < depth < limit:
            continue
        yield SpatialComparison(
            "furniture:beverage", "GEO19", f"drinks/{turn}/first_pour",
            "PASS", depth, {"positive_below_px": limit},
            _EPSILON, revision, f"drinks/{turn}/shallow",
        )
