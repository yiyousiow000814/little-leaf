"""#535: projected bristle and peel fills at the production ownership change."""
from __future__ import annotations

from math import dist

from .calibration_spatial import FACINGS, _group, _point
from .kernel import point_in_polygon, segments_intersect, signed_polygon_area
from .spatial_runtime import SpatialComparison, _finite

CAPTURE_OBSERVER = "tests/geometry_qa/capture_sweep.gd"
CAPTURE_MARKER = "GEOMETRY_SWEEP "


def _polygon(points):
    return (isinstance(points, list) and len(points) >= 3 and all(map(_point, points))
            and abs(signed_polygon_area(points)) > 1e-6)


def _overlap(a, b):
    if point_in_polygon(a[0], b) or point_in_polygon(b[0], a):
        return True
    return any(segments_intersect(p, q, r, s) for p, q in zip(a, a[1:] + a[:1])
               for r, s in zip(b, b[1:] + b[:1]))


def compare_sweep(receipt, *, expected_source_revision):
    """Sample .85 s at 60 Hz. The 51st tick removes the litter before drawing."""
    data = _group(receipt)
    cases = data.get("cases")
    known = (data.get("source_revision") == expected_source_revision
             and _finite(data.get("step")) and abs(data["step"] - 1/60) < 1e-9
             and isinstance(cases, list) and len(cases) == 4)
    checks = []
    for index, facing in enumerate(("north", "east", "south", "west")):
        case = _group(cases[index]) if known else {}
        frames, peel = case.get("frames"), case.get("peel")
        back, mirrored = FACINGS[facing]
        valid = (isinstance(frames, list) and len(frames) == 50 and isinstance(peel, list)
                 and peel and all(map(_polygon, peel))
                 and all(_polygon(_group(frame).get("brush")) for frame in frames))
        timing = contact = None
        measured = {}
        if valid:
            timing = (case.get("completed") == 1 and case.get("owner") == "disposed"
                      and case.get("after") == [] and case.get("removed") == 50 and all(
                          f.get("tick") == i and f.get("owner") == "floor" and f.get("back") is back
                          and f.get("mirror") == (-1 if mirrored else 1)
                          and _finite(f.get("phase")) and abs(f["phase"] - (i+1)/51) < 1e-6
                          for i, f in enumerate(frames)))
            last = frames[-1]["brush"]
            contact = any(_overlap(last, polygon) for polygon in peel)
            measured = {
                "last_projected_contact": contact,
                "final_25_samples_max_vertex_displacement_px": max(
                    dist(a, b) for f in frames[-25:] for a, b in zip(last, f["brush"])),
            }
        for metric, result, actual, expected in (
            ("ownership", timing, {k: case.get(k) for k in ("completed", "owner", "removed")},
             "floor until release at .85 s, exactly one disposal and no residual fill"),
            ("last-contact", contact, measured, "bristle and opaque peel polygons touch before removal"),
        ):
            checks.append(SpatialComparison(
                "tool:broom", "GEO27", f"sweeping/{facing}/{metric}",
                "UNKNOWN" if result is None else "PASS" if result else "FAIL", actual, expected, 0,
                expected_source_revision, CAPTURE_OBSERVER))
    return tuple(checks)
