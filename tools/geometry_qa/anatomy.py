"""Independent anatomy and motion checks for declared reference geometry.

Inputs use a single declared frame and unit system per observation. Angles
are in radians. Authored art coordinates only establish projected geometry.
Pass separately calibrated limits and reference geometry when evaluating them.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from math import atan2, dist, hypot, isfinite, pi, sqrt

from .kernel import distance_to_segment, dot, orient_sign, point_in_polygon


Point = tuple[float, ...]
JointNamePair = tuple[str, str]


@dataclass(frozen=True)
class Measurement:
    passed: bool | None
    measured: object
    expected: object


@dataclass(frozen=True)
class Band:
    minimum: float
    maximum: float

    def __post_init__(self) -> None:
        if not (isfinite(self.minimum) and isfinite(self.maximum) and self.minimum <= self.maximum):
            raise ValueError("a band must have ordered finite endpoints")

    def contains(self, value: float, tolerance: float) -> bool:
        return self.minimum - tolerance <= value <= self.maximum + tolerance


@dataclass(frozen=True)
class BodyMeasure:
    endpoints: JointNamePair
    band: Band
    relative_to: JointNamePair | None = None


@dataclass(frozen=True)
class JointLimit:
    proximal: str
    pivot: str
    distal: str
    angle: Band
    side: int | None = None

    def __post_init__(self) -> None:
        if len({self.proximal, self.pivot, self.distal}) != 3:
            raise ValueError("joint limits require three distinct names")
        if not 0 <= self.angle.minimum <= self.angle.maximum <= pi:
            raise ValueError("joint angle limits must lie within [0, pi]")
        if self.side not in (None, -1, 1):
            raise ValueError("joint bend side must be -1, 1, or unspecified")


@dataclass(frozen=True)
class Capsule:
    start: Point
    end: Point
    radius: float

    def __post_init__(self) -> None:
        _check_points(self.start, self.end)
        _check_tolerance(self.radius)


@dataclass(frozen=True)
class LinearPath:
    start: Point
    end: Point
    start_time: float
    end_time: float

    def __post_init__(self) -> None:
        _check_points(self.start, self.end)
        if not isfinite(self.start_time) or not isfinite(self.end_time) or self.end_time <= self.start_time:
            raise ValueError("a linear path requires finite increasing time bounds")


def _check_tolerance(tolerance: float) -> None:
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")


def _check_points(*points: Point) -> None:
    if not points:
        return
    dimension = len(points[0])
    if dimension not in (2, 3) or any(
        len(point) != dimension or not all(map(isfinite, point)) for point in points
    ):
        raise ValueError("points must have a common dimension and finite coordinates")


def _difference(left: Point, right: Point) -> Point:
    return tuple(a - b for a, b in zip(left, right))


def _cross(left: Point, right: Point) -> Point:
    if len(left) == 2:
        return (left[0] * right[1] - left[1] * right[0],)
    x, y, z = left
    u, v, w = right
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def _along(start: Point, end: Point, unit_time: float) -> Point:
    return tuple(a + (b - a) * unit_time for a, b in zip(start, end))


def _length(positions: Mapping[str, Point], pair: JointNamePair) -> float | None:
    start, end = pair
    if start not in positions or end not in positions:
        return None
    _check_points(positions[start], positions[end])
    return dist(positions[start], positions[end])


def skeleton(
    positions: Mapping[str, Point],
    parents: Mapping[str, str | None] | None,
    tolerance: float,
) -> Measurement:
    """Check a declared rooted skeleton and its observed joint positions."""
    _check_tolerance(tolerance)
    expected = "one connected rooted skeleton with nondegenerate links"
    if not parents:
        return Measurement(None, "no skeleton contract", expected)

    roots = [name for name, parent in parents.items() if parent is None]
    if len(roots) != 1:
        return Measurement(False, {"roots": roots}, expected)
    root = roots[0]
    for joint in parents:
        current = joint
        visited = set()
        while current != root:
            if current not in parents or current in visited:
                return Measurement(False, {"disconnected_or_cyclic": joint}, expected)
            visited.add(current)
            current = parents[current]

    present = [positions[joint] for joint in parents if joint in positions]
    _check_points(*present)
    missing = sorted(parents.keys() - positions.keys())
    degenerate = [
        joint
        for joint, parent in parents.items()
        if parent is not None and joint in positions and parent in positions
        and dist(positions[joint], positions[parent]) <= tolerance
    ]
    if degenerate:
        return Measurement(False, {"degenerate_links": degenerate, "missing": missing}, expected)
    if missing:
        return Measurement(None, {"missing": missing}, expected)
    return Measurement(True, {"joint_count": len(parents), "root": root}, expected)


def proportions(
    positions: Mapping[str, Point],
    approved_bands: Mapping[str, BodyMeasure] | None,
    *,
    length_tolerance: float,
    ratio_tolerance: float,
) -> dict[str, Measurement]:
    """Compare neutral lengths and ratios against independent species limits."""
    _check_tolerance(length_tolerance)
    _check_tolerance(ratio_tolerance)
    if not approved_bands:
        return {"calibration": Measurement(None, "unavailable", "approved species dimensions")}
    results = {}
    if all(rule.relative_to is not None for rule in approved_bands.values()):
        results["absolute_scale"] = Measurement(None, "unavailable", "an approved absolute dimension")
    for name, rule in approved_bands.items():
        if name == "absolute_scale" and name in results:
            raise ValueError("absolute_scale is reserved for missing calibration")
        length = _length(positions, rule.endpoints)
        tolerance = length_tolerance
        if rule.relative_to is not None:
            denominator = _length(positions, rule.relative_to)
            if denominator is None or denominator <= length_tolerance or length is None:
                results[name] = Measurement(None, {"length": length, "reference_length": denominator}, rule.band)
                continue
            length /= denominator
            tolerance = ratio_tolerance
        results[name] = Measurement(None if length is None else rule.band.contains(length, tolerance), length, rule.band)
    return results


def joint_limit(
    positions: Mapping[str, Point],
    limit: JointLimit | None,
    *,
    length_tolerance: float,
    angle_tolerance: float,
) -> Measurement:
    """Measure the interior joint angle and the declared 2D bend orientation."""
    _check_tolerance(length_tolerance)
    _check_tolerance(angle_tolerance)
    if limit is None:
        return Measurement(None, "unavailable", "joint angle calibration")
    names = (limit.proximal, limit.pivot, limit.distal)
    if not all(name in positions for name in names):
        return Measurement(None, {"missing": [name for name in names if name not in positions]}, limit)
    proximal, pivot, distal = (positions[name] for name in names)
    _check_points(proximal, pivot, distal)
    if min(dist(proximal, pivot), dist(pivot, distal)) <= length_tolerance:
        return Measurement(False, "degenerate link", limit)
    left, right = _difference(proximal, pivot), _difference(distal, pivot)
    cross = _cross(left, right)
    angle = atan2(hypot(*cross), dot(left, right))
    if not limit.angle.contains(angle, angle_tolerance):
        return Measurement(False, {"angle": angle}, limit)
    if limit.side is None:
        return Measurement(True, {"angle": angle}, limit)
    if len(left) != 2:
        return Measurement(None, {"angle": angle}, "signed bend requires a reference plane")
    if min(angle, pi - angle) <= angle_tolerance:
        return Measurement(None, {"angle": angle}, "collinear pose has no measured bend orientation")
    side = 1 if cross[0] > 0 else -1
    return Measurement(side == limit.side, {"angle": angle, "side": side}, limit)


def limb_consistency(
    neutral: Mapping[str, Point],
    action: Mapping[str, Point],
    segments: Mapping[str, JointNamePair],
    tolerance: float,
    *,
    neutral_qualified: bool | None,
) -> dict[str, Measurement]:
    """Reject action length drift and require a qualified neutral reference."""
    _check_tolerance(tolerance)
    if not segments:
        return {"segments": Measurement(None, "unavailable", "declared moving segments")}
    results = {}
    for name, pair in segments.items():
        _check_points(*(pose[joint] for pose in (neutral, action) for joint in pair if joint in pose))
        before, after = _length(neutral, pair), _length(action, pair)
        expected = {"qualified_neutral": True, "maximum_length_change": tolerance}
        measured = {"neutral_length": before, "action_length": after, "neutral_qualified": neutral_qualified}
        if before is None or after is None:
            passed = None
        elif before <= tolerance or after <= tolerance or abs(before - after) > tolerance:
            passed = False
        else:
            passed = neutral_qualified
        results[name] = Measurement(passed, measured, expected)
    return results


def _segment_distance(left: Capsule, right: Capsule) -> float:
    # Minimize a convex quadratic over two bounded segment parameters. Its
    # minimum is either on an edge or at the unconstrained stationary point.
    p, q, r, s = left.start, left.end, right.start, right.end
    _check_points(p, q, r, s)
    minimum = min(
        distance_to_segment(p, r, s), distance_to_segment(q, r, s),
        distance_to_segment(r, p, q), distance_to_segment(s, p, q),
    )
    first, second = _difference(q, p), _difference(s, r)
    normal = _cross(first, second)
    squared_normal = dot(normal, normal)
    if squared_normal > 0.0:
        between = _difference(r, p)
        t = dot(_cross(between, second), normal) / squared_normal
        u = dot(_cross(between, first), normal) / squared_normal
        if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
            minimum = min(minimum, dist(_along(p, q, t), _along(r, s, u)))
    return minimum


def _clearance(left: Capsule, right: Capsule) -> float:
    return _segment_distance(left, right) - left.radius - right.radius


def body_envelope(
    parts: Mapping[str, Capsule],
    clearances: Mapping[JointNamePair, float] | None,
    tolerance: float,
) -> dict[JointNamePair, Measurement] | dict[str, Measurement]:
    """Check declared pairs. Negative limits explicitly allow bounded overlap."""
    _check_tolerance(tolerance)
    if not clearances:
        return {"clearances": Measurement(None, "unavailable", "applicable body part pairs")}
    results = {}
    for pair, minimum in clearances.items():
        if not isfinite(minimum):
            raise ValueError("required clearance must be finite")
        a, b = pair
        actual = _clearance(parts[a], parts[b]) if a in parts and b in parts else None
        results[pair] = Measurement(None if actual is None else actual >= minimum - tolerance, actual, minimum)
    return results


def solve_reach_2d(
    root: Point,
    target: Point,
    upper: float | None,
    lower: float | None,
    tolerance: float,
    *,
    joint: JointLimit | None,
    angle_tolerance: float,
    admissible: Callable[[Point], bool | None] | None,
) -> Measurement:
    """Solve both planar elbow branches at fixed lengths and fixed target.

    The callback can check each entire candidate for external clearance,
    contact and support, and return None for incomplete observations.
    """
    _check_points(root, target)
    _check_tolerance(tolerance)
    _check_tolerance(angle_tolerance)
    if len(root) != 2:
        raise ValueError("planar reach requires points in a declared 2D plane")
    expected = "fixed rigid lengths, reachable target, and simultaneous joint and clearance constraints"
    if upper is None or lower is None:
        return Measurement(None, "missing segment lengths", expected)
    if not all(isfinite(length) and length > tolerance for length in (upper, lower)):
        raise ValueError("reach lengths must be finite and greater than tolerance")
    distance = dist(root, target)
    if distance > upper + lower + tolerance or distance < abs(upper - lower) - tolerance:
        return Measurement(False, {"reach_distance": distance, "limits": [abs(upper - lower), upper + lower]}, expected)
    if distance <= tolerance:
        return Measurement(None, {"reach_distance": distance}, "coincident target requires a continuous direction search")

    direction = tuple(value / distance for value in _difference(target, root))
    along = ((upper - lower) * (upper + lower) + distance * distance) / (2.0 * distance)
    height = sqrt(max(0.0, (upper - along) * (upper + along)))
    axis_center = tuple(root[i] + direction[i] * along for i in range(2))
    perpendicular = (-direction[1], direction[0])
    candidates = []
    for side in (-1, 1) if height > 0.0 else (1,):
        elbow = tuple(axis_center[i] + side * height * perpendicular[i] for i in range(2))
        valid_lengths = abs(dist(root, elbow) - upper) <= tolerance and abs(dist(elbow, target) - lower) <= tolerance
        observed_joint = (
            joint_limit(
                {joint.proximal: root, joint.pivot: elbow, joint.distal: target},
                joint, length_tolerance=tolerance, angle_tolerance=angle_tolerance,
            )
            if joint is not None else Measurement(None, "unavailable", "joint limits")
        )
        clearance = admissible(elbow) if admissible is not None else None
        outcomes = (valid_lengths, observed_joint.passed, clearance)
        candidates.append({"elbow": elbow, "joint": observed_joint.measured, "passed": _combine(outcomes)})
    result = any(candidate["passed"] is True for candidate in candidates)
    if not result and any(candidate["passed"] is None for candidate in candidates):
        result = None
    return Measurement(result, {"reach_distance": distance, "candidates": candidates}, expected)


def _combine(outcomes: Sequence[bool | None]) -> bool | None:
    if any(value is False for value in outcomes):
        return False
    if not outcomes or any(value is None for value in outcomes):
        return None
    return True


def contacts(
    observed: Mapping[str, Point],
    required: Mapping[str, tuple[str, str, float]] | None,
) -> Measurement:
    """Require every contact within its independently specified tolerance."""
    if not required:
        return Measurement(None, "unavailable", "declared simultaneous contacts")
    measured, outcomes = {}, []
    for name, (first, second, tolerance) in required.items():
        _check_tolerance(tolerance)
        gap = _length(observed, (first, second))
        measured[name] = gap
        outcomes.append(None if gap is None else gap <= tolerance)
    return Measurement(_combine(outcomes), measured, {name: rule[2] for name, rule in required.items()})


def motion_continuity(
    paths: Sequence[LinearPath] | None,
    maximum_speed: float | None,
    *,
    position_tolerance: float,
    time_tolerance: float,
    periodic: bool = False,
) -> Measurement:
    """Check continuity and speed on certified piecewise-linear trajectories."""
    _check_tolerance(position_tolerance)
    _check_tolerance(time_tolerance)
    expected = {"maximum_speed": maximum_speed, "seam_gap": position_tolerance, "time_gap": time_tolerance}
    if paths is None or not paths or maximum_speed is None:
        return Measurement(None, "missing trajectory or speed bound", expected)
    _check_tolerance(maximum_speed)
    _check_points(*(point for path in paths for point in (path.start, path.end)))
    joins = [dist(before.end, after.start) for before, after in zip(paths, paths[1:])]
    times = [abs(before.end_time - after.start_time) for before, after in zip(paths, paths[1:])]
    if periodic:
        joins.append(dist(paths[-1].end, paths[0].start))
    speeds = [dist(path.start, path.end) / (path.end_time - path.start_time) for path in paths]
    max_join, max_time_gap, max_speed = max(joins, default=0.0), max(times, default=0.0), max(speeds)
    measured = {"maximum_speed": max_speed, "seam_gap": max_join, "time_gap": max_time_gap}
    return Measurement(max_join <= position_tolerance and max_time_gap <= time_tolerance and max_speed <= maximum_speed,
                       measured, expected)


def swept_clearance(
    start: Capsule,
    finish: Capsule,
    obstacles: Mapping[str, Capsule] | None,
    *,
    minimum: float,
    tolerance: float,
    max_subdivisions: int = 12,
) -> Measurement:
    """Certify clearance for a constant-radius capsule with linear endpoints.

    Distance to a static capsule is Lipschitz bounded by the maximum endpoint
    displacement. Interval samples only witness violations, or certify safety
    with that bound. An interval still straddling the limit is UNKNOWN.
    """
    _check_tolerance(tolerance)
    _check_points(start.start, start.end, finish.start, finish.end)
    if not isfinite(minimum) or not isinstance(max_subdivisions, int) or max_subdivisions < 0:
        raise ValueError("require a finite clearance and nonnegative subdivision depth")
    if start.radius != finish.radius:
        raise ValueError("linear capsule sweep requires a constant radius")
    if obstacles is None:
        return Measurement(None, "missing obstacles", minimum)
    displacement = max(dist(start.start, finish.start), dist(start.end, finish.end))
    threshold = minimum - tolerance
    unresolved = []
    point_sweep = Capsule(start.start, finish.start, start.radius) if (
        start.start == start.end and finish.start == finish.end
    ) else None
    for name, obstacle in obstacles.items():
        if point_sweep is not None:
            minimum_gap = _clearance(point_sweep, obstacle)
            if minimum_gap < threshold:
                return Measurement(False, {"obstacle": name, "minimum_clearance": minimum_gap}, minimum)
            continue
        start_clearance, end_clearance = _clearance(start, obstacle), _clearance(finish, obstacle)
        intervals = [(0.0, 1.0, start_clearance, end_clearance, max_subdivisions)]
        while intervals:
            left, right, at_left, at_right, remaining = intervals.pop()
            if min(at_left, at_right) < threshold:
                time, gap = (left, at_left) if at_left < threshold else (right, at_right)
                return Measurement(False, {"obstacle": name, "time": time, "clearance": gap}, minimum)
            middle = (left + right) / 2.0
            half_width = (right - left) / 2.0
            if min(at_left, at_right) - displacement * half_width >= threshold:
                continue
            pose = Capsule(_along(start.start, finish.start, middle),
                           _along(start.end, finish.end, middle), start.radius)
            at_middle = _clearance(pose, obstacle)
            if at_middle < threshold:
                return Measurement(False, {"obstacle": name, "time": middle, "clearance": at_middle}, minimum)
            if at_middle - displacement * half_width >= threshold:
                continue
            if remaining == 0:
                unresolved.append({"obstacle": name, "start": left, "end": right})
                continue
            intervals.extend(((left, middle, at_left, at_middle, remaining - 1),
                              (middle, right, at_middle, at_right, remaining - 1)))
    return Measurement(None if unresolved else True, {"unresolved": unresolved, "obstacles": len(obstacles)}, minimum)


def grounding(
    planted_feet: Mapping[str, LinearPath] | None,
    ground_height: float | None,
    support_vertices: Sequence[Point] | None,
    center_of_mass: Point | None,
    tolerance: float,
) -> Measurement:
    """Measure planted slip and ground height over a linear stance interval.

    Feet use (x, y, height), while support and projected center use (x, y).
    Support vertices describe a point, segment, or convex hull in boundary order.
    """
    _check_tolerance(tolerance)
    expected = {"ground_height": ground_height, "maximum_slip": tolerance, "center_within_support": True}
    measurements = {}
    outcomes = []
    if ground_height is None or not planted_feet:
        outcomes.append(None)
    else:
        if not isfinite(ground_height):
            raise ValueError("ground height must be finite")
        for name, path in planted_feet.items():
            if len(path.start) != 3:
                raise ValueError("grounded feet require (x, y, height) points")
            slip = dist(path.start[:2], path.end[:2])
            height = max(abs(point[2] - ground_height) for point in (path.start, path.end))
            measurements[name] = {"slip": slip, "ground_gap": height}
            outcomes.append(slip <= tolerance and height <= tolerance)
    if not support_vertices or center_of_mass is None:
        outcomes.append(None)
    else:
        _check_points(center_of_mass, *support_vertices)
        if len(center_of_mass) != 2:
            raise ValueError("support balance requires a declared 2D ground plane")
        measurements["support_distance"] = _distance_to_support(center_of_mass, support_vertices)
        outcomes.append(measurements["support_distance"] <= tolerance)
    return Measurement(_combine(outcomes), measurements, expected)


def _distance_to_support(point: Point, vertices: Sequence[Point]) -> float:
    if len(vertices) == 1:
        return dist(point, vertices[0])
    if len(vertices) == 2:
        return distance_to_segment(point, *vertices)
    edges = list(zip(vertices, (*vertices[1:], vertices[0])))
    winding = {orient_sign(a, b, vertex) for a, b in edges for vertex in vertices} - {0}
    if len(winding) > 1:
        raise ValueError("support vertices must trace a convex hull")
    if winding and point_in_polygon(point, vertices):
        return 0.0
    return min(distance_to_segment(point, start, end) for start, end in edges)
