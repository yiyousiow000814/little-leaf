"""Offline geometry operations and Little Leaf's reference presentation spaces.

Ground axes use (x, z) order. Positive x projects southeast and positive z
southwest, in a canvas whose y increases downward. Elevation increases upward.
These are presentation coordinates with mixed units, so spatial distances must
use calibrated physical coordinates supplied by a fixture.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import cos, dist, fsum, hypot, isfinite, sin
from sys import float_info

from .master import CURRENT

Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b):
        raise ValueError("dot product requires equal vector dimensions")
    return fsum(x * y for x, y in zip(a, b))


def distance_to_segment(p: Sequence[float], a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b) or len(a) != len(p):
        raise ValueError("point and segment require equal dimensions")
    delta = tuple(y - x for x, y in zip(a, b))
    offset = tuple(y - x for x, y in zip(a, p))
    length = hypot(*delta)
    if not length:
        return dist(p, a)
    direction = tuple(value / length for value in delta)
    along = min(length, max(0.0, dot(offset, direction)))
    closest = tuple(x + along * step for x, step in zip(a, direction))
    return dist(p, closest)


def ground_quarter_turn(point: Vec2, turns: int) -> Vec2:
    """Turn about the origin in authored (x,z) order, with no trig drift."""
    x, z = point
    return ((x, z), (-z, x), (-x, -z), (z, -x))[turns % 4]


@dataclass(frozen=True)
class Affine2:
    """A column-basis affine map. compose(inner) applies inner first."""

    x_axis: Vec2 = (1.0, 0.0)
    y_axis: Vec2 = (0.0, 1.0)
    offset: Vec2 = (0.0, 0.0)

    @classmethod
    def pose(
        cls, offset: Vec2 = (0.0, 0.0), angle: float = 0.0,
        scale: Vec2 = (1.0, 1.0), pivot: Vec2 = (0.0, 0.0),
    ) -> "Affine2":
        """Apply scale and rotation about pivot, then translate by offset."""
        c, s = cos(angle), sin(angle)
        x_axis = (c * scale[0], s * scale[0])
        y_axis = (-s * scale[1], c * scale[1])
        x, y = cls(x_axis, y_axis).vector(pivot)
        return cls(x_axis, y_axis, (pivot[0] - x + offset[0], pivot[1] - y + offset[1]))

    def vector(self, vector: Vec2) -> Vec2:
        x, y = vector
        return (
            x * self.x_axis[0] + y * self.y_axis[0],
            x * self.x_axis[1] + y * self.y_axis[1],
        )

    def point(self, point: Vec2) -> Vec2:
        x, y = self.vector(point)
        return x + self.offset[0], y + self.offset[1]

    def compose(self, inner: "Affine2") -> "Affine2":
        return Affine2(
            self.vector(inner.x_axis), self.vector(inner.y_axis), self.point(inner.offset),
        )

    def inverse(self, *, relative_det_min: float = 32 * float_info.epsilon) -> "Affine2":
        if not isfinite(relative_det_min) or not 0.0 <= relative_det_min < 1.0:
            raise ValueError("relative determinant threshold must be finite and in [0,1)")
        x_length, y_length = hypot(*self.x_axis), hypot(*self.y_axis)
        if not all(isfinite(v) and v > 0.0 for v in (x_length, y_length)):
            raise ValueError("basis must have finite, nonzero columns")
        a, c = (v / x_length for v in self.x_axis)
        b, d = (v / y_length for v in self.y_axis)
        determinant = a * d - c * b
        if abs(determinant) <= relative_det_min:
            raise ValueError("basis is singular or below the relative determinant threshold")
        inverse = Affine2(
            ((d / determinant) / x_length, (-c / determinant) / y_length),
            ((-b / determinant) / x_length, (a / determinant) / y_length),
        )
        offset = inverse.vector((-self.offset[0], -self.offset[1]))
        if not all(isfinite(v) for pair in (inverse.x_axis, inverse.y_axis, offset) for v in pair):
            raise ValueError("inverse is outside the finite coordinate range")
        return Affine2(inverse.x_axis, inverse.y_axis, offset)


@dataclass(frozen=True)
class Projection:
    """Symmetric presentation basis, with projection along a view line.

    Coordinates are (ground x, ground z, upward elevation). Ground uses the
    named unit and elevation uses calibrated art pixels. Screen y points down.
    """

    horizontal_step: float
    vertical_step: float
    ground_unit: str

    def __post_init__(self) -> None:
        if not self.ground_unit or not all(
            isfinite(v) and v > 0.0 for v in (self.horizontal_step, self.vertical_step)
        ):
            raise ValueError("projection requires finite positive steps and a named ground unit")

    def project(self, point: Vec3) -> Vec2:
        x, z, elevation = point
        return (
            self.horizontal_step * (x - z),
            self.vertical_step * (x + z) - elevation,
        )

    def unproject_at_elevation(self, point: Vec2, *, elevation: float) -> Vec3:
        """Return a point on the specified horizontal plane in this space."""
        x, y = point
        diff = x / self.horizontal_step
        total = (y + elevation) / self.vertical_step
        return (total + diff) * 0.5, (total - diff) * 0.5, elevation

    def view_line(self, point: Vec2) -> tuple[Vec3, Vec3]:
        """Return origin and direction parameterized by upward elevation."""
        ground = self.unproject_at_elevation(point, elevation=0.0)
        step = 0.5 / self.vertical_step
        return ground, (step, step, 1.0)


# Reference values are the established Art Bible calibration and the intended
# local projection used by original furniture painters. Source in integration
# reports: docs/art-audio/ART_BIBLE.md and illustrated_furniture.gd.
WORLD = Projection(*CURRENT["world_half_axes"], "world_cells")
FURNITURE = Projection(*CURRENT["furniture_half_axes"], "furniture_units")


@dataclass(frozen=True)
class PresentationCamera:
    """Effective canvas origin and scales sampled from a completed camera update."""

    origin: Vec2
    ui_scale: float
    zoom: float
    wall_detail: bool = False

    def __post_init__(self) -> None:
        if not all(isfinite(v) for v in self.origin) or not isfinite(self.scale) or self.scale <= 0:
            raise ValueError("camera requires finite origin and finite positive scales")
        if self.ui_scale <= 0.0 or self.zoom <= 0.0:
            raise ValueError("both camera scales must be positive")

    @property
    def scale(self) -> float:
        return self.ui_scale * self.zoom * (CURRENT["detail_scale"] if self.wall_detail else 1.0)

    def project(self, point: Vec3) -> Vec2:
        x, y = WORLD.project(point)
        return self.origin[0] + self.scale * x, self.origin[1] + self.scale * y

    def unproject_at_elevation(self, point: Vec2, *, elevation: float) -> Vec3:
        art = ((point[0] - self.origin[0]) / self.scale, (point[1] - self.origin[1]) / self.scale)
        return WORLD.unproject_at_elevation(art, elevation=elevation)

    def character_to_canvas(self, visual_anchor: Vec2, *, mirrored: bool = False) -> Affine2:
        """Place character presentation pixels at the supplied visual world anchor."""
        origin = self.project((*visual_anchor, 0.0))
        x_scale = -self.scale if mirrored else self.scale
        return Affine2((x_scale, 0.0), (0.0, self.scale), origin)


def furniture_to_world(local: Vec2, anchor: Vec2, turns: int = 0) -> Vec2:
    x, z = ground_quarter_turn(local, turns)
    ratio = FURNITURE.horizontal_step / WORLD.horizontal_step
    return anchor[0] + ratio * x, anchor[1] + ratio * z


_SOURCE = CURRENT["source_worktop"]
_KITCHEN = CURRENT["kitchen"]
_CHECKOUT = CURRENT["checkout"]
_DROP = _SOURCE - _KITCHEN


def kitchen_height(source_height: float) -> float:
    if source_height <= 1.0:
        return source_height
    if source_height >= _SOURCE:
        return source_height - _DROP
    return source_height + (source_height - 1.0) * (-_DROP / (_SOURCE - 1))


def kitchen_source_height(height: float) -> float:
    if height <= 1.0:
        return height
    if height >= _KITCHEN:
        return height + _DROP
    return height + (height - 1.0) * (_DROP / (_KITCHEN - 1))


def checkout_height(source_height: float) -> float:
    return source_height * (_CHECKOUT / _SOURCE) if source_height < _SOURCE else source_height - (_SOURCE - _CHECKOUT)


def checkout_source_height(height: float) -> float:
    return height * (_SOURCE / _CHECKOUT) if height < _CHECKOUT else height + (_SOURCE - _CHECKOUT)


def orient_sign(a: Vec2, b: Vec2, c: Vec2) -> int:
    """Return the exact orientation sign for the finite input coordinates."""
    if not all(isfinite(v) for point in (a, b, c) for v in point):
        raise ValueError("orientation requires finite points")
    left = (a[0] - c[0]) * (b[1] - c[1])
    right = (a[1] - c[1]) * (b[0] - c[0])
    det = left - right
    # First stage of Shewchuk's orient2d filter with a conservative bound.
    # Fall back for cancellation, subnormal products, and overflow.
    size = abs(left) + abs(right)
    if size >= float_info.min / float_info.epsilon and abs(det) > 4 * float_info.epsilon * size:
        return 1 if det > 0.0 else -1
    ax, ay = map(Fraction, a)
    bx, by = map(Fraction, b)
    cx, cy = map(Fraction, c)
    exact = (ax - cx) * (by - cy) - (ay - cy) * (bx - cx)
    return (exact > 0) - (exact < 0)


def _between(point: Vec2, a: Vec2, b: Vec2) -> bool:
    return all(min(start, end) <= p <= max(start, end) for p, start, end in zip(point, a, b))


def segments_intersect(
    a: Vec2, b: Vec2, c: Vec2, d: Vec2, *, include_touch: bool = True,
) -> bool:
    """Check segment intersection. Without touch, count only proper crossings."""
    abc, abd = orient_sign(a, b, c), orient_sign(a, b, d)
    cda, cdb = orient_sign(c, d, a), orient_sign(c, d, b)
    if abc * abd < 0 and cda * cdb < 0:
        return True
    return include_touch and (
        (abc == 0 and _between(c, a, b))
        or (abd == 0 and _between(d, a, b))
        or (cda == 0 and _between(a, c, d))
        or (cdb == 0 and _between(b, c, d))
    )


def signed_polygon_area(points: Sequence[Vec2]) -> float:
    """Return signed area in square coordinate units using a translated fan."""
    if len(points) < 3:
        return 0.0
    x, y = points[0]
    double_area = fsum(
        (a[0] - x) * (b[1] - y) - (a[1] - y) * (b[0] - x)
        for a, b in zip(points[1:-1], points[2:])
    )
    return double_area * 0.5


def point_in_polygon(point: Vec2, points: Sequence[Vec2], *, include_boundary: bool = True) -> bool:
    """Apply the even-odd rule to a polygon. Supply a separately verified ring."""
    if len(points) < 3:
        return False
    inside = False
    a = points[-1]
    for b in points:
        orientation = orient_sign(a, b, point)
        if orientation == 0 and _between(point, a, b):
            return include_boundary
        if (a[1] > point[1]) != (b[1] > point[1]) and (orientation > 0) == (b[1] > a[1]):
            inside = not inside
        a = b
    return inside
