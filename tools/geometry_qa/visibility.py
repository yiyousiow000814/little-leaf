"""QA reference depths and completed-render evidence for Little Leaf's 2D camera.

The spatial proxies belong to QA. They are expressed in tiles (x, z) and height
pixels at 1x (h), independent of production draw order, painter offsets, and
cached artwork. Render samples come from framebuffer readback after draw.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from math import dist, isfinite, sqrt
from pathlib import Path
from struct import unpack, unpack_from
from types import MappingProxyType
from typing import Mapping, Sequence
from zlib import crc32, decompressobj


Point2 = tuple[float, float]
Point3 = tuple[float, float, float]
Pixel = tuple[int, int]
Rgba = tuple[int, int, int, int]
BACKGROUND = "<background>"


@dataclass(frozen=True)
class Finding:
    status: str
    measured: object
    expected: object
    reason: str
    evidence: object = None


def _compare(actual: object, expected: object, reason: str) -> Finding:
    if actual is None or expected is None:
        return Finding("UNKNOWN", actual, expected, "Required evidence is missing. " + reason)
    return Finding("PASS" if actual == expected else "FAIL", actual, expected, reason)


@dataclass(frozen=True)
class ReferenceCamera:
    """The independently specified isometric image plane and viewport."""

    origin: Point2
    scale: float
    viewport: tuple[int, int]

    def __post_init__(self) -> None:
        if not isfinite(self.scale) or self.scale <= 0 or min(self.viewport) <= 0:
            raise ValueError("camera needs positive scale and viewport")
        if not all(map(isfinite, self.origin)):
            raise ValueError("camera origin must be finite")

    def project(self, point: Point3) -> Point2:
        x, z, height = point
        return (
            self.origin[0] + 39 * self.scale * (x - z),
            self.origin[1] + self.scale * (19.5 * (x + z) - height),
        )

    def ray_origin(self, image: Point2) -> Point3:
        # The ray crosses the ground (h=0) at this point. As t increases,
        # (x,z,h) += t*(1,1,39) stays on the same pixel and moves towards camera.
        u = (image[0] - self.origin[0]) / (39 * self.scale)
        v = (image[1] - self.origin[1]) / (19.5 * self.scale)
        return ((v + u) / 2, (v - u) / 2, 0.0)


def _unit_height(point: Point3) -> Point3:
    x, z, height = point
    return x, z, height / 39


@dataclass(frozen=True)
class Box:
    """Axis-aligned bounds, optionally rotated in the ground plane about center."""

    center: Point3
    half: Point3
    heading: Point2 = (1.0, 0.0)

    def __post_init__(self) -> None:
        if not all(map(isfinite, self.center + self.half + self.heading)):
            raise ValueError("box geometry must be finite")
        if min(self.half) <= 0 or abs(dist(self.heading, (0, 0)) - 1) > 1e-9:
            raise ValueError("box requires positive extents and a unit heading")

    def front(self, world_origin: Point3, margin: float) -> float | None:
        cx, cz, ch = _unit_height(self.center)
        hx, hz, hh = _unit_height(self.half)
        x, z, h = _unit_height(world_origin)
        ux, uz = self.heading
        relative = (x - cx, z - cz)
        offset = (
            relative[0] * ux + relative[1] * uz,
            relative[1] * ux - relative[0] * uz,
            h - ch,
        )
        direction = (ux + uz, ux - uz, 1.0)
        lower, upper = -float("inf"), float("inf")
        for a, b, half in zip(offset, direction, (hx, hz, hh)):
            extent = half + margin
            if extent <= 0:
                return None
            if abs(b) <= 1e-12:
                if abs(a) > extent or (margin < 0 and abs(a) == extent):
                    return None
                continue
            first, last = sorted(((-extent - a) / b, (extent - a) / b))
            lower, upper = max(lower, first), min(upper, last)
            if upper < lower or (margin < 0 and upper == lower):
                return None
        return upper


@dataclass(frozen=True)
class Sphere:
    """Sphere in normalized tile space, with height radii mapped to 39px per tile."""

    center: Point3
    radius: float

    def __post_init__(self) -> None:
        if not all(map(isfinite, self.center + (self.radius,))) or self.radius <= 0:
            raise ValueError("sphere requires a finite center and positive radius")

    def front(self, world_origin: Point3, margin: float) -> float | None:
        radius = self.radius + margin
        if radius <= 0:
            return None
        relative = tuple(a - b for a, b in zip(_unit_height(world_origin), _unit_height(self.center)))
        # |relative × d|²/|d|² gives the squared perpendicular distance for
        # d=(1,1,1) without subtracting nearly equal squared ray coordinates.
        x, z, h = relative
        perpendicular_sq = ((z - h) ** 2 + (h - x) ** 2 + (x - z) ** 2) / 3
        gap = radius ** 2 - perpendicular_sq
        if gap < 0 or (margin < 0 and gap == 0):
            return None
        return -sum(relative) / 3 + sqrt(gap / 3)


@dataclass(frozen=True)
class OccludingPart:
    owner: str
    proxy: Box | Sphere
    uncertainty: float
    opaque: bool = True

    def __post_init__(self) -> None:
        if not self.owner or self.owner == BACKGROUND:
            raise ValueError("occlusion proxy requires a stable part ID")
        if not isfinite(self.uncertainty) or self.uncertainty <= 0:
            raise ValueError("proxy needs a positive, calibrated uncertainty margin")


@dataclass(frozen=True)
class VisibilityReference:
    camera: ReferenceCamera
    parts: tuple[OccludingPart, ...]
    complete: bool
    depth_tolerance: float = 1e-8

    def __post_init__(self) -> None:
        if len({part.owner for part in self.parts}) != len(self.parts):
            raise ValueError("part IDs must be unique within a reference")
        if not isfinite(self.depth_tolerance) or self.depth_tolerance < 0:
            raise ValueError("depth tolerance must be finite and nonnegative")

    def owner_at(self, pixel: Pixel) -> str | None:
        """Return definite ownership, or None at unresolved depth/alpha boundaries."""
        x, y = pixel
        width, height = self.camera.viewport
        if not self.complete or not (0 <= x < width and 0 <= y < height):
            return None
        center = (x + 0.5, y + 0.5)
        # Bound variation across a pixel using the ground-ray origin. 1/(39*s)
        # is its largest normalized component shift for this projection, and
        # sqrt(2) preserves the bound after a ground rotation or sphere norm.
        pixel_margin = sqrt(2) / (39 * self.camera.scale)
        origin = self.camera.ray_origin(center)
        possible: dict[str, float] = {}
        definite: dict[str, float] = {}
        for part in self.parts:
            margin = part.uncertainty + pixel_margin
            front = part.proxy.front(origin, margin)
            if front is None:
                continue
            possible[part.owner] = front
            inner_front = part.proxy.front(origin, -margin)
            if part.opaque and inner_front is not None:
                definite[part.owner] = inner_front
        if not possible:
            return BACKGROUND
        if not definite:
            return None
        candidate = max(definite, key=definite.__getitem__)
        if any(
            front >= definite[candidate] - self.depth_tolerance
            for owner, front in possible.items()
            if owner != candidate
        ):
            return None
        return candidate


@dataclass(frozen=True)
class FrameStamp:
    source_revision: str
    scenario: str
    frame: int
    adapter: str
    viewport: tuple[int, int]

    def __post_init__(self) -> None:
        if not self.source_revision or not self.scenario or not self.adapter:
            raise ValueError("frame observation needs source, scenario and renderer provenance")
        if self.frame < 0 or min(self.viewport) <= 0:
            raise ValueError("frame number and viewport are out of range")


@dataclass(frozen=True)
class CompletedFrame:
    stamp: FrameStamp
    rgba: Mapping[Pixel, Rgba]
    artifact_sha256: str

    def __post_init__(self) -> None:
        if len(self.artifact_sha256) != 64 or any(c not in "0123456789abcdef" for c in self.artifact_sha256):
            raise ValueError("completed frame needs a lowercase SHA-256 receipt")
        width, height = self.stamp.viewport
        for (x, y), channels in self.rgba.items():
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError("sample lies outside the viewport")
            if len(channels) != 4 or any(type(value) is not int or not 0 <= value <= 255 for value in channels):
                raise ValueError("sample must be RGBA8")
        object.__setattr__(self, "rgba", MappingProxyType(dict(self.rgba)))


@dataclass(frozen=True)
class IdentityPalette:
    colors: Mapping[Rgba, str]
    qualification: str

    def __post_init__(self) -> None:
        if not self.qualification:
            raise ValueError("part colors require a documented, qualified observation method")
        if BACKGROUND not in self.colors.values() or not all(self.colors.values()):
            raise ValueError("palette requires background and nonempty part identities")
        if any(
            len(channels) != 4 or channels[3] != 255
            or any(type(value) is not int or not 0 <= value <= 255 for value in channels)
            for channels in self.colors
        ):
            raise ValueError("identity colors must be opaque RGBA8")
        object.__setattr__(self, "colors", MappingProxyType(dict(self.colors)))

    def decode(self, frame: CompletedFrame, pixel: Pixel) -> str | None:
        # An unrecognized, antialiased or blended color is unresolved evidence.
        return self.colors.get(frame.rgba.get(pixel))


@dataclass(frozen=True)
class AuthoredLayer:
    """A reviewed, probe-local artistic rule, including legitimate depth ties."""

    stamp: FrameStamp
    pixel: Pixel
    allowed_owners: frozenset[str]
    source: str

    def __post_init__(self) -> None:
        if not self.allowed_owners or not all(self.allowed_owners) or not self.source:
            raise ValueError("an artistic layer rule needs stable owner IDs and reviewed provenance")


def check_visibility(
    reference: VisibilityReference,
    stamp: FrameStamp,
    frame: CompletedFrame | None,
    palette: IdentityPalette | None,
    pixel: Pixel,
    authored_layer: AuthoredLayer | None = None,
) -> Finding:
    """GEO31–GEO34. Each probe names one pixel, frame, applicable scene and rule."""
    expected_owner = reference.owner_at(pixel)
    expected = None if expected_owner is None else (expected_owner,)
    if authored_layer is not None:
        if (authored_layer.stamp, authored_layer.pixel) != (stamp, pixel):
            raise ValueError("authored layer rule must identify this exact frame and probe")
        expected = tuple(sorted(authored_layer.allowed_owners))
    actual = None
    evidence = {"pixel": pixel}
    if authored_layer is not None:
        evidence["authored_layer"] = authored_layer.source
    if frame and palette and frame.stamp == stamp and reference.camera.viewport == stamp.viewport:
        actual = palette.decode(frame, pixel)
        evidence.update({
            "completed_capture_sha256": frame.artifact_sha256,
            "rgba": frame.rgba.get(pixel),
            "identity_qualification": palette.qualification,
        })
    if actual is None or expected is None:
        return Finding("UNKNOWN", actual, expected, "Ownership evidence is incomplete or ambiguous.", evidence)
    return Finding(
        "PASS" if actual in expected else "FAIL", actual, expected,
        "Frontmost stable part or background at the completed pixel.", evidence,
    )


def check_visibility_trace(
    reference: Sequence[tuple[FrameStamp, Pixel, str | None]],
    observations: Mapping[FrameStamp, CompletedFrame],
    palette: IdentityPalette,
) -> Finding:
    """GEO35. Check a complete, consecutive sequence of authored transition probes."""
    if not reference:
        return Finding("UNKNOWN", (), (), "No visibility transition was recorded.")
    stamps = [stamp for stamp, _, _ in reference]
    first = stamps[0]
    if any(
        (s.source_revision, s.scenario, s.adapter) != (first.source_revision, first.scenario, first.adapter)
        or s.frame != first.frame + index
        for index, s in enumerate(stamps)
    ):
        raise ValueError("trace requires consecutive frames from one source, scenario and adapter")
    expected = tuple(owner for _, _, owner in reference)
    actual = tuple(
        palette.decode(observations[s], pixel) if s in observations and observations[s].stamp == s else None
        for s, pixel, _ in reference
    )
    if any(a is not None and e is not None and a != e for a, e in zip(actual, expected)):
        return Finding("FAIL", actual, expected, "A frame disagrees with the independent transition reference.")
    if any(a is None or e is None for a, e in zip(actual, expected)):
        return Finding("UNKNOWN", actual, expected, "The transition trace has unresolved frames.")
    return Finding("PASS", actual, expected, "Every frame in the requested transition agrees.")


def _landmark(actual: Point2 | None, expected: Point2, tolerance: float, reason: str) -> Finding:
    if not isfinite(tolerance) or tolerance < 0 or not all(map(isfinite, expected)):
        raise ValueError("landmark reference needs finite coordinates and nonnegative tolerance")
    if actual is None:
        return Finding("UNKNOWN", actual, expected, reason)
    error = dist(actual, expected)
    return Finding("PASS" if error <= tolerance else "FAIL", actual, expected, reason)


def check_camera(camera: ReferenceCamera, world: Point3, actual: Point2 | None, tolerance: float) -> Finding:
    """GEO36. Compare a production image landmark to an independent world anchor."""
    return _landmark(actual, camera.project(world), tolerance, "World control point in the declared viewport.")


def check_registration(expected: Point2, actual: Point2 | None, tolerance: float) -> Finding:
    """GEO37. Compare a registered artwork landmark, in image coordinates."""
    return _landmark(actual, expected, tolerance, "Rendered anchor relative to the approved artwork registration.")


def check_picking(expected: str | None, actual: str | None) -> Finding:
    """GEO38. BACKGROUND is a measured miss. None is missing evidence."""
    return _compare(actual, expected, "Picking ownership in the scenario's declared logical or visible region.")


def check_shadow(
    ground_anchor: Point2,
    light_displacement: Point2,
    actual_shadow_landmark: Point2 | None,
    tolerance: float,
) -> Finding:
    """GEO39. Test an authored shadow landmark against a declared lighting model."""
    expected = (ground_anchor[0] + light_displacement[0], ground_anchor[1] + light_displacement[1])
    return _landmark(actual_shadow_landmark, expected, tolerance, "Shadow landmark for the declared lighting model.")


def check_equivalence(
    baseline: CompletedFrame | None,
    candidate: CompletedFrame | None,
    pixels: Sequence[Pixel],
    *,
    baseline_reference_passed: bool,
) -> Finding:
    """GEO40. Compare exact completed pixels in a declared unchanged-art scope."""
    if not baseline_reference_passed or not pixels or baseline is None or candidate is None:
        return Finding("UNKNOWN", None, None, "Requires an independently qualified baseline and completed captures.")
    a, b = baseline.stamp, candidate.stamp
    if (a.scenario, a.frame, a.viewport) != (b.scenario, b.frame, b.viewport):
        return Finding("UNKNOWN", b, a, "Scenario, frame and image size must match across captures.")
    if any(pixel not in baseline.rgba or pixel not in candidate.rgba for pixel in pixels):
        return Finding("UNKNOWN", None, tuple(pixels), "The requested probe set is incomplete.")
    differences = tuple(pixel for pixel in pixels if baseline.rgba[pixel] != candidate.rgba[pixel])
    return Finding("FAIL" if differences else "PASS", differences, (), "Completed pixels differ at the reported coordinates.")


def _png_chunks(data: bytes):
    """Read CRC-verified chunks from a Godot capture."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("frame capture is not PNG")
    offset = 8
    while offset + 12 <= len(data):
        length, kind = unpack_from(">I4s", data, offset)
        first = offset + 8
        last = first + length
        if last + 4 > len(data):
            raise ValueError("truncated PNG frame")
        payload = data[first:last]
        if crc32(kind + payload) != unpack_from(">I", data, last)[0]:
            raise ValueError("PNG frame CRC mismatch")
        yield kind, payload
        offset = last + 4
        if kind == b"IEND":
            if offset != len(data) or payload:
                raise ValueError("invalid PNG frame ending")
            return
    raise ValueError("PNG frame is incomplete")


def _paeth(left: int, above: int, diagonal: int) -> int:
    gradient = left + above - diagonal
    return min((left, above, diagonal), key=lambda sample: abs(sample - gradient))


def _read_scanlines(raw: bytes, width: int, height: int, channels: int):
    stride = width * channels
    previous = bytearray(stride)
    for y in range(height):
        offset = y * (stride + 1)
        mode = raw[offset]
        row = bytearray(raw[offset + 1:offset + stride + 1])
        if mode not in (0, 1, 2, 3, 4):
            raise ValueError("unknown PNG scanline filter")
        if mode:
            for x in range(stride):
                left = row[x - channels] if x >= channels else 0
                above = previous[x]
                diagonal = previous[x - channels] if x >= channels else 0
                predictor = (0, left, above, (left + above) // 2)
                value = _paeth(left, above, diagonal) if mode == 4 else predictor[mode]
                row[x] = (row[x] + value) & 255
        yield row
        previous = row


def sample_captured_png(
    path: Path,
    stamp: FrameStamp,
    pixels: Sequence[Pixel],
    crop_origin: Pixel = (0, 0),
) -> CompletedFrame:
    """Read a native Godot capture, including cropped prepare_depth_occlusion output.

    Accepts the noninterlaced 8-bit RGB/RGBA capture formats. A cropped-out
    pixel supplies no observation. This reader only recovers completed colors;
    the capture needs separately qualified identity colors for owner comparison.
    """
    data = path.read_bytes()
    chunks = iter(_png_chunks(data))
    kind, payload = next(chunks)
    if kind != b"IHDR" or len(payload) != 13:
        raise ValueError("PNG frame header is missing")
    width, height, depth, color_type, compression, filter_method, interlace = unpack(">IIBBBBB", payload)
    if (depth, compression, filter_method, interlace) != (8, 0, 0, 0) or color_type not in (2, 6):
        raise ValueError("unsupported PNG frame format; need noninterlaced RGB8 or RGBA8")
    x0, y0 = crop_origin
    viewport_width, viewport_height = stamp.viewport
    if (
        width == 0 or height == 0 or width * height > 16_777_216
        or x0 < 0 or y0 < 0 or x0 + width > viewport_width or y0 + height > viewport_height
    ):
        raise ValueError("invalid or oversized PNG frame crop")
    compressed = bytearray()
    data_closed = False
    for kind, payload in chunks:
        if kind == b"IDAT":
            if data_closed:
                raise ValueError("fragmented PNG image data")
            compressed.extend(payload)
        elif kind != b"IEND":
            if kind == b"tRNS" or not kind[0] & 0x20:
                raise ValueError("unsupported PNG frame chunk")
            data_closed = bool(compressed)
    channels = 3 if color_type == 2 else 4
    expected_length = height * (width * channels + 1)
    decoder = decompressobj()
    raw = decoder.decompress(compressed, expected_length + 1)
    if len(raw) != expected_length or not decoder.eof or decoder.unused_data:
        raise ValueError("PNG capture did not decode to the declared dimensions")
    rows: dict[int, list[int]] = {}
    for x, y in dict.fromkeys(pixels):
        if x0 <= x < x0 + width and y0 <= y < y0 + height:
            rows.setdefault(y - y0, []).append(x - x0)
    sampled: dict[Pixel, Rgba] = {}
    for y, row in enumerate(_read_scanlines(raw, width, height, channels)):
        for x in rows.get(y, ()):
            start = x * channels
            rgb = tuple(row[start:start + 3])
            sampled[(x + x0, y + y0)] = (*rgb, row[start + 3] if channels == 4 else 255)
    return CompletedFrame(stamp, sampled, sha256(data).hexdigest())


def isolated_pixel_owner(
    pixel: Pixel,
    baseline: CompletedFrame,
    a_only: CompletedFrame,
    b_only: CompletedFrame,
    composite: CompletedFrame,
    repeated_composite: CompletedFrame,
    owners: tuple[str, str],
) -> str | None:
    """Observe the opaque winner at stable, distinct two-object overlap probes.

    The capture caller must hold scene, camera and pose fixed across passes and
    suppress only the tested draw bodies, preserving the production comparator.
    Unstable samples, common colors, blending and missing overlap are unresolved.
    """
    if len(set(owners)) != 2 or any(not owner or owner == BACKGROUND for owner in owners):
        raise ValueError("two distinct non-background identities required")
    frames = (baseline, a_only, b_only, composite, repeated_composite)
    stamps = {f.stamp for f in frames}
    if len(stamps) != 1:
        return None
    colors = tuple(f.rgba.get(pixel) for f in frames)
    if any(color is None or color[3] != 255 for color in colors):
        return None
    background, a, b, actual, repeated = colors
    if actual != repeated or len({background, a, b}) != 3:
        return None
    return {a: owners[0], b: owners[1]}.get(actual)
