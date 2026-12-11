"""Independent predicates over measured shapes and explicit assembly constraints.

Ground and height measurements may have different units. Contact checks use
separate tolerances for the ground plane and height.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

from .kernel import orient_sign, point_in_polygon, segments_intersect, signed_polygon_area

Point = tuple[float, float]
Edge = tuple[Point, Point]


@dataclass(frozen=True)
class Interval:
    low: float
    high: float

    def __post_init__(self) -> None:
        if not (math.isfinite(self.low) and math.isfinite(self.high) and self.low <= self.high):
            raise ValueError("interval requires ordered finite endpoints")

    def includes(self, value: float, tolerance: float) -> bool:
        return self.low - tolerance <= value <= self.high + tolerance


@dataclass(frozen=True)
class AssemblyCheck:
    passed: bool | None
    measured: object
    expected: object


def _nonnegative(value: float) -> None:
    if not math.isfinite(value) or value < 0:
        raise ValueError("expected a finite nonnegative magnitude")


def _points(points: Sequence[Point]) -> None:
    if any(len(point) != 2 or not all(map(math.isfinite, point)) for point in points):
        raise ValueError("expected finite two-dimensional points")


def dimension(actual: float, permitted: Interval, *, tolerance: float = 0.0) -> AssemblyCheck:
    """GEO06. Compare a measured extent with an independent bound."""
    _nonnegative(actual)
    _nonnegative(tolerance)
    return AssemblyCheck(permitted.includes(actual, tolerance), actual, {
        "low": permitted.low, "high": permitted.high, "tolerance": tolerance,
    })


def _ratio(numerator: float, denominator: float, permitted: Interval) -> AssemblyCheck:
    _nonnegative(numerator)
    if not math.isfinite(denominator) or denominator <= 0:
        raise ValueError("reference extent must be positive and finite")
    return dimension(numerator / denominator, permitted)


def proportion(part: float, whole: float, permitted: Interval) -> AssemblyCheck:
    """GEO07. Part-to-whole measurements must use the same units."""
    return _ratio(part, whole, permitted)


def relative_scale(asset: float, neighbor: float, permitted: Interval) -> AssemblyCheck:
    """GEO11. Cross-asset measurements must share a calibrated space and units."""
    return _ratio(asset, neighbor, permitted)


def topology(points: Sequence[Point], *, min_area: float = 0.0) -> AssemblyCheck:
    """GEO08. A simple closed contour with implicit closing edge."""
    _points(points)
    _nonnegative(min_area)
    size = len(points)
    edges = list(zip(points, points[1:]))
    if points:
        edges.append((points[-1], points[0]))
    repeated_vertices = size - len(set(points))
    zero_edges = [index for index, (a, b) in enumerate(edges) if a == b]
    folds = []
    intersections = []
    for index, (a, b) in enumerate(edges):
        c = edges[(index + 1) % size][1]
        if orient_sign(a, b, c) == 0:
            if any((left < vertex and right < vertex) or (left > vertex and right > vertex)
                   for left, vertex, right in zip(a, b, c)):
                folds.append(index)
        for other in range(index + 2, size):
            if index == 0 and other == size - 1:
                continue
            if segments_intersect(a, b, *edges[other]):
                intersections.append((index, other))
    area = abs(signed_polygon_area(points)) if size >= 3 else 0.0
    passed = (size >= 3 and area > min_area and not
              (repeated_vertices or zero_edges or folds or intersections))
    return AssemblyCheck(passed, {
        "vertex_count": size, "area": area, "repeated_vertices": repeated_vertices,
        "zero_length_edges": zero_edges, "folded_edges": folds,
        "nonadjacent_edge_intersections": intersections,
    }, {"simple": True, "min_vertices": 3, "area_strictly_above": min_area})


def joined_parts(parts: Sequence[str], seam_contacts: Sequence[tuple[str, str]]) -> AssemblyCheck:
    """GEO08. All parts in the declared component are joined at verified seams."""
    if not parts or len(set(parts)) != len(parts):
        raise ValueError("expected distinct part identities")
    neighbors: dict[str, set[str]] = {part: set() for part in parts}
    for first, second in seam_contacts:
        if first not in neighbors or second not in neighbors or first == second:
            raise ValueError("contact must join two distinct known parts")
        neighbors[first].add(second)
        neighbors[second].add(first)
    visited = {parts[0]}
    frontier = [parts[0]]
    while frontier:
        new_nodes = neighbors[frontier.pop()] - visited
        visited.update(new_nodes)
        frontier.extend(new_nodes)
    disconnected = sorted(set(parts) - visited)
    return AssemblyCheck(not disconnected, {"disconnected_parts": disconnected}, {
        "component_count": 1,
    })


def thickness(outer: float, inner: float, *, minimum: float,
              centered: bool = False) -> AssemblyCheck:
    """GEO09. Nested extents on the same normal; centered extents imply two walls."""
    _nonnegative(outer)
    _nonnegative(inner)
    _nonnegative(minimum)
    material = (outer - inner) / (2.0 if centered else 1.0)
    return AssemblyCheck(material > 0 and material >= minimum, material, {
        "positive": True, "minimum": minimum,
    })


def alignment(first: Edge, second: Edge, *, perpendicular: bool,
              max_angle_error_degrees: float) -> AssemblyCheck:
    """GEO10. Angular error for explicitly declared straight-axis features."""
    _points(first + second)
    _nonnegative(max_angle_error_degrees)
    directions = []
    for a, b in (first, second):
        length = math.dist(a, b)
        if length == 0 or not math.isfinite(length):
            raise ValueError("each feature must have a finite nonzero length")
        directions.append(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
    (ax, ay), (bx, by) = directions
    cross = abs(ax * by - ay * bx)
    dot = abs(ax * bx + ay * by)
    acute_angle = math.degrees(math.atan2(cross, dot))
    angle_error = 90.0 - acute_angle if perpendicular else acute_angle
    return AssemblyCheck(angle_error <= max_angle_error_degrees, angle_error, {
        "relationship": "perpendicular" if perpendicular else "parallel",
        "maximum_error_degrees": max_angle_error_degrees,
    })


def symmetry(axis: Edge, pairs: Sequence[tuple[Point, Point]], *, tolerance: float) -> AssemblyCheck:
    """GEO10. Verify only the named pairs intended to reflect across an axis."""
    if not pairs:
        raise ValueError("symmetry requires one or more declared pairs")
    _points(axis)
    _nonnegative(tolerance)
    origin, end = axis
    length = math.dist(origin, end)
    if length == 0 or not math.isfinite(length):
        raise ValueError("symmetry axis requires a finite nonzero length")
    ux, uy = (end[0] - origin[0]) / length, (end[1] - origin[1]) / length
    errors = []
    for first, second in pairs:
        _points((first, second))
        dx, dy = first[0] - origin[0], first[1] - origin[1]
        perpendicular = dx * uy - dy * ux
        reflected = (first[0] - 2 * perpendicular * uy, first[1] + 2 * perpendicular * ux)
        errors.append(math.dist(reflected, second))
    return AssemblyCheck(max(errors) <= tolerance, errors, {"max_reflection_error": tolerance})


def attachment(anchor: Point, attached: Point, *, anchor_height: float,
               attached_height: float, ground_tolerance: float,
               height_tolerance: float) -> AssemblyCheck:
    """GEO12. Compare contact registration in one declared space."""
    _points((anchor, attached))
    if not (math.isfinite(anchor_height) and math.isfinite(attached_height)):
        raise ValueError("contact heights must be finite")
    _nonnegative(ground_tolerance)
    _nonnegative(height_tolerance)
    ground_gap = math.dist(anchor, attached)
    vertical_gap = attached_height - anchor_height
    return AssemblyCheck(ground_gap <= ground_tolerance and abs(vertical_gap) <= height_tolerance, {
        "ground_gap": ground_gap, "vertical_gap": vertical_gap,
    }, {"ground_tolerance": ground_tolerance, "height_tolerance": height_tolerance})


def support(surface: Sequence[Point], contact_points: Sequence[Point], *, surface_height: float,
            contact_height: float, height_tolerance: float) -> AssemblyCheck:
    """GEO13. Verify a horizontal convex support surface and coplanar contacts."""
    _points(contact_points)
    if not contact_points or not math.isfinite(surface_height) or not math.isfinite(contact_height):
        raise ValueError("support requires measured contacts and two finite heights")
    _nonnegative(height_tolerance)
    valid_topology = topology(surface)
    senses = {orient_sign(surface[index - 2], surface[index - 1], vertex)
              for index, vertex in enumerate(surface)} - {0}
    valid_surface = valid_topology.passed and len(senses) == 1
    outside = [
        index for index, point in enumerate(contact_points)
        if not valid_surface or not point_in_polygon(point, surface)
    ]
    gap = contact_height - surface_height
    return AssemblyCheck(valid_surface and not outside and abs(gap) <= height_tolerance, {
        "valid_surface": valid_surface, "outside_contacts": outside, "vertical_gap": gap,
    }, {"convex_support": True, "outside_contacts": [], "height_tolerance": height_tolerance})


def clearance(container: Sequence[Interval], occupied: Sequence[Interval], *,
              margins: Sequence[float]) -> AssemblyCheck:
    """GEO14. Compare measured envelopes along explicitly corresponding axes."""
    if not container or len(container) != len(occupied) or len(container) != len(margins):
        raise ValueError("provide a common axis and minimum margin for every extent")
    gaps = []
    for available, body, margin in zip(container, occupied, margins):
        _nonnegative(margin)
        gaps.append(min(body.low - available.low, available.high - body.high))
    return AssemblyCheck(all(gap >= margin for gap, margin in zip(gaps, margins)), gaps, {
        "minimum_margin_per_axis": list(margins),
    })


def modular_connection(first: Edge, second: Edge, *, endpoint_tolerance: float,
                       require_parallel: bool, max_angle_error_degrees: float = 0.0) -> AssemblyCheck:
    """GEO15. Measured edge endpoints are supplied in installed joining order."""
    _points(first + second)
    _nonnegative(endpoint_tolerance)
    if first[0] == first[1] or second[0] == second[1]:
        raise ValueError("connection requires nonzero edges")
    gap = math.dist(first[1], second[0])
    ang = None
    continues = True
    if require_parallel:
        angular = alignment(first, second, perpendicular=False,
                            max_angle_error_degrees=max_angle_error_degrees)
        ang = angular.measured
        (a, b), (c, d) = first, second
        # Parallel parts pointing back into the first are overlapping, not an extension.
        direction_dot = (b[0] - a[0]) * (d[0] - c[0]) + (b[1] - a[1]) * (d[1] - c[1])
        continues = angular.passed and direction_dot > 0
    return AssemblyCheck(gap <= endpoint_tolerance and continues, {
        "endpoint_gap": gap, "parallel_error_degrees": ang,
        "forward_continuation": continues if require_parallel else None,
    }, {"endpoint_tolerance": endpoint_tolerance, "require_parallel": require_parallel,
        "max_angle_error_degrees": max_angle_error_degrees if require_parallel else None})
