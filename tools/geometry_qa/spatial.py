"""QA reference predicates for GEO16–GEO20 in explicitly supplied spaces.

Planar coordinates are world X/Z. A prism's height coordinate has its own
declared units. A caller must transform observations and references to matching
units before making comparisons. These models carry no production defaults.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from math import hypot, isfinite
from typing import Iterable

from .kernel import distance_to_segment, ground_quarter_turn, segments_intersect

Point = tuple[float, float]
PointAtHeight = tuple[float, float, float]
Cell = tuple[int, int]
Edge = tuple[Cell, Cell]


def _point(point: Point) -> None:
    if len(point) != 2 or not all(isfinite(value) for value in point):
        raise ValueError("planar coordinates must be finite X and Z")


def _nonnegative(value: float, name: str) -> None:
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and non-negative")


def _cell(cell: Cell) -> None:
    if len(cell) != 2 or any(type(value) is not int for value in cell):
        raise ValueError("cell must have two integer coordinates")


_CELL_AXES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def footprint(cells: Iterable[Cell], origin: Cell, turns: int) -> frozenset[Cell]:
    """Rotate explicit local cell offsets about a cell and then translate.

    Consecutive turns send local +X through +Z, -X, and -Z. Resolve asset
    rotation metadata into that convention before applying this operation.
    """
    _cell(origin)
    if type(turns) is not int:
        raise ValueError("footprint turns must be an integer")
    result = set()
    for cell in cells:
        _cell(cell)
        x, z = ground_quarter_turn(cell, turns)
        result.add((origin[0] + x, origin[1] + z))
    return frozenset(result)


@dataclass(frozen=True)
class FootprintDifference:
    missing: frozenset[Cell]
    unexpected: frozenset[Cell]
    outside_ownership: frozenset[Cell]


def footprint_difference(
    expected: Iterable[Cell], observed: Iterable[Cell], owned: Iterable[Cell]
) -> FootprintDifference:
    """Compare logical occupancy. Visual overhang has its own representation."""
    reference, actual, available = map(frozenset, (expected, observed, owned))
    for cell in reference | actual | available:
        _cell(cell)
    return FootprintDifference(reference - actual, actual - reference, actual - available)


@dataclass(frozen=True)
class Rect:
    low: Point
    high: Point

    def __post_init__(self) -> None:
        _point(self.low)
        _point(self.high)
        if any(low >= high for low, high in zip(self.low, self.high)):
            raise ValueError("rectangle extents must be positive")

    @property
    def corners(self) -> tuple[Point, Point, Point, Point]:
        x0, z0 = self.low
        x1, z1 = self.high
        return self.low, (x1, z0), self.high, (x0, z1)


@dataclass(frozen=True)
class Prism:
    ground: Rect
    bottom: float
    top: float

    def __post_init__(self) -> None:
        if not all(map(isfinite, (self.bottom, self.top))) or self.bottom >= self.top:
            raise ValueError("prism height extent must be finite and positive")

    @property
    def dimensions(self) -> PointAtHeight:
        x0, z0 = self.ground.low
        x1, z1 = self.ground.high
        return x1 - x0, z1 - z0, self.top - self.bottom

    @property
    def volume(self) -> float:
        width, depth, height = self.dimensions
        return width * depth * height


def prism_overlap(a: Prism, b: Prism) -> PointAtHeight:
    """Return signed common interval lengths along X, Z and height.

    Strictly positive overlap on every axis means positive common volume.
    Contact on a boundary contributes zero overlap on that axis. Apply
    caller-supplied per-axis tolerances in the declared units.
    """
    x = min(a.ground.high[0], b.ground.high[0]) - max(a.ground.low[0], b.ground.low[0])
    z = min(a.ground.high[1], b.ground.high[1]) - max(a.ground.low[1], b.ground.low[1])
    height = min(a.top, b.top) - max(a.bottom, b.bottom)
    return x, z, height


def prism_containment(inner: Prism, outer: Prism) -> PointAtHeight:
    """Return the least clearance to a containing face on each axis."""
    x = min(inner.ground.low[0] - outer.ground.low[0], outer.ground.high[0] - inner.ground.high[0])
    z = min(inner.ground.low[1] - outer.ground.low[1], outer.ground.high[1] - inner.ground.high[1])
    height = min(inner.bottom - outer.bottom, outer.top - inner.top)
    return x, z, height


def segment_distance(start: Point, finish: Point, other_start: Point, other_finish: Point) -> float:
    """Minimum planar distance between two closed line segments."""
    for point in (start, finish, other_start, other_finish):
        _point(point)
    if segments_intersect(start, finish, other_start, other_finish):
        return 0.0
    return min(
        distance_to_segment(start, other_start, other_finish),
        distance_to_segment(finish, other_start, other_finish),
        distance_to_segment(other_start, start, finish),
        distance_to_segment(other_finish, start, finish),
    )


def swept_disk_clearance(start: Point, finish: Point, radius: float, obstacle: Rect) -> float:
    """Minimum segment-to-obstacle distance less the positive disk radius.

    This continuous result applies to linear center motion. Negative values
    indicate intersection, zero is tangency, and positive values are gaps.
    The value saturates at minus the radius when the center enters the obstacle.
    """
    _point(start)
    _point(finish)
    _nonnegative(radius, "disk radius")
    if radius == 0:
        raise ValueError("disk radius must be positive")
    for point in (start, finish):
        if all(low <= value <= high for low, value, high in zip(obstacle.low, point, obstacle.high)):
            return -radius
    corners = obstacle.corners
    return min(
        segment_distance(start, finish, a, b)
        for a, b in zip(corners, corners[1:] + corners[:1])
    ) - radius


@dataclass(frozen=True)
class MovingClearance:
    fraction: float
    clearance: float
    overlap: tuple[float, float] | None


def moving_disk_clearance(
    a0: Point, a1: Point, a_radius: float, b0: Point, b1: Point, b_radius: float,
) -> MovingClearance:
    """Synchronous linear tracks over the same interval in world X/Z.

    Report the nearest time and the bounds of strict penetration, clipped
    to [0, 1]. Tangency alone has no overlap. There is no default radius or
    reservation policy. Split paths at turns, stops and discontinuities first.
    """
    for point in (a0, a1, b0, b1):
        _point(point)
    for radius in (a_radius, b_radius):
        _nonnegative(radius, "body radius")
        if radius == 0:
            raise ValueError("body radius must be positive")
    radius = a_radius + b_radius
    x, z = a0[0]-b0[0], a0[1]-b0[1]
    dx, dz = a1[0]-b1[0]-x, a1[1]-b1[1]-z
    speed = hypot(dx, dz)
    if not all(map(isfinite, (x, z, radius, speed))):
        raise ValueError("relative motion outside finite range")
    if not speed:
        gap = hypot(x, z)-radius
        return MovingClearance(0.0, gap, (0.0, 1.0) if gap < 0 else None)

    # Project the relative track onto its unit direction. The half chord
    # measures distance inside the sum of the two supplied radii.
    ux, uz = dx/speed, dz/speed
    along = -(x*ux+z*uz)
    fraction = min(1.0, max(0.0, along/speed))
    distance = hypot(x+dx*fraction, z+dz*fraction)
    interval = None
    if distance < radius:
        normal = abs(x*uz-z*ux)
        half = radius * max(0.0, 1.0-(normal/radius)**2)**.5
        interval = (max(0.0, (along-half)/speed), min(1.0, (along+half)/speed))
    return MovingClearance(fraction, distance-radius, interval)


@dataclass(frozen=True)
class OpeningEntry:
    fraction: float
    point: Point
    radial_clearance: float


def circular_opening_entry(
    start: PointAtHeight,
    finish: PointAtHeight,
    center: Point,
    height: float,
    radius: float,
    stream_radius: float = 0.0,
) -> OpeningEntry | None:
    """Witness a downward linear crossing of a horizontal circular mouth.

    A stream radius is the bound of its cross-section in the opening plane.
    This result only covers mouth entry. Containment below the mouth needs a
    separate measurement or bound. Curved flow needs a validated subdivision
    or a different reference calculation.
    """
    _point(center)
    if any(len(point) != 3 or not all(map(isfinite, point)) for point in (start, finish)):
        raise ValueError("stream endpoints must be finite X, Z, and height")
    _nonnegative(radius, "opening radius")
    _nonnegative(stream_radius, "stream radius")
    if radius == 0 or not isfinite(height):
        raise ValueError("opening requires positive radius and finite height")
    if not finish[2] <= height < start[2]:
        return None
    fraction = (start[2] - height) / (start[2] - finish[2])
    x = start[0] + fraction * (finish[0] - start[0])
    z = start[1] + fraction * (finish[1] - start[1])
    gap = radius - stream_radius - hypot(x - center[0], z - center[1])
    return OpeningEntry(fraction, (x, z), gap)


def aperture_clearance(
    low: float, high: float, bottom: float, top: float,
    lateral_position: float, actor_radius: float, actor_bottom: float, actor_top: float,
) -> tuple[float, float]:
    """Return minimum lateral and vertical clearance of a standing body.

    Lateral quantities share the ground units. Vertical quantities share the
    height units. The caller decides whether boundary contact is allowed.
    """
    if not all(map(isfinite, (low, high, bottom, top, lateral_position, actor_bottom, actor_top))):
        raise ValueError("aperture and body extents must be finite")
    _nonnegative(actor_radius, "actor radius")
    if low >= high or bottom >= top or actor_bottom >= actor_top:
        raise ValueError("aperture and body extents must be positive")
    lateral = min(lateral_position - low, high - lateral_position) - actor_radius
    vertical = min(actor_bottom - bottom, top - actor_top)
    return lateral, vertical


def _edge(a: Cell, b: Cell) -> Edge:
    return (a, b) if a < b else (b, a)


def reachable_paths(
    walkable: Iterable[Cell], blocked_edges: Iterable[Edge], start: Cell
) -> dict[Cell, Cell | None]:
    """Calculate reachability independently of production route selection.

    The result maps visited cells to predecessor cells, with None at the start.
    Supply observed walkable cells and wall edges after classifying authored
    apertures with the active movement policy. Geometric clearance and contact
    at the reached workface require separate evidence.
    """
    available = frozenset(walkable)
    _cell(start)
    for cell in available:
        _cell(cell)
    blocked = set()
    for a, b in blocked_edges:
        _cell(a)
        _cell(b)
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            raise ValueError("a blocked edge must join two cardinal neighbors")
        blocked.add(_edge(a, b))
    if start not in available:
        return {}
    previous: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for dx, dz in _CELL_AXES:
            neighbor = (cell[0] + dx, cell[1] + dz)
            if neighbor in available and neighbor not in previous and _edge(cell, neighbor) not in blocked:
                previous[neighbor] = cell
                queue.append(neighbor)
    return previous
