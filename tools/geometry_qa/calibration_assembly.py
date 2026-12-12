"""Summarize native geometry receipts for calibration review."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from hashlib import sha256
import json
import math
from pathlib import Path
import re

from .assembly_runtime import CAPTURE_KIND, DINING_KINDS
from .kernel import WORLD


from .master import CURRENT

STATIONS = {name: entry["box"] for name, entry in CURRENT["stations"].items()}
ASSET_IDS = {"stove_base": "stove", "beverage_base": "beverage"}


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _pair(value):
    return isinstance(value, list) and len(value) == 2 and all(_number(item) for item in value)


def _faces(value):
    return isinstance(value, list) and len(value) == 4 and all(_pair(point) for point in value)


def _unique(records, **keys):
    rows = [
        row for row in records if isinstance(row, Mapping)
        and all(row.get(key) == expected for key, expected in keys.items())
    ] if isinstance(records, list) else []
    return rows[0] if len(rows) == 1 else {}


def _array_at(value, index):
    return value[index] if isinstance(value, list) and len(value) > index else None


def _centroid(polygon):
    return tuple(math.fsum(coord) / len(polygon) for coord in zip(*polygon))


def _dimensions(polygon, elevation):
    if not _faces(polygon) or not _number(elevation):
        return None
    planar = [WORLD.unproject_at_elevation(tuple(p), elevation=elevation) for p in polygon]
    return [max(axis) - min(axis) for axis in zip(*[point[:2] for point in planar])]


def _opening_width(opening, first="a", last="b"):
    a, b = opening.get(first), opening.get(last)
    return math.dist(a, b) if _pair(a) and _pair(b) else None


def _opening_height(opening):
    top, bottom = opening.get("top"), opening.get("bottom")
    return top - bottom if _number(top) and _number(bottom) else None


def _metrics(add, assembly, neutral):
    for axis in ("x", "z"):
        for kind in ("door", "window"):
            row = _unique(assembly.get("hosted"), axis=axis, case=kind)
            opening = row.get("opening")
            opening = opening if isinstance(opening, Mapping) else {}
            prefix = f"hosted/{axis}/{kind}"
            add(f"opening:{kind}", prefix, "aperture width", _opening_width(opening),
                "world tiles", "native model aperture endpoints", "assembly")
            add(f"opening:{kind}", prefix, "aperture height", _opening_height(opening),
                "presentation px", "native model aperture bottom and top", "assembly")

    if neutral is not None:
        opening = neutral.get("door_aperture")
        opening = opening if isinstance(opening, Mapping) else {}
        add("opening:door", "neutral-review/installed-door", "aperture width",
            _opening_width(opening, "a_tiles", "b_tiles"),
            "world tiles", "actual door in the photographed neutral review scene", "neutral")
        add("opening:door", "neutral-review/installed-door", "aperture height",
            _opening_height(opening), "presentation px",
            "actual door in the photographed neutral review scene", "neutral")

    for kind in DINING_KINDS:
        asset = f"dining:{kind}"
        for turn in range(4):
            prefix = f"dining/{kind}/{turn}"
            row = _unique(assembly.get("dining"), kind=kind, turn=turn)
            parts = row.get("parts")
            coords = [[part.get("x"), part.get("z")] for part in parts if isinstance(part, Mapping)] if isinstance(parts, list) else []
            distance = math.dist(*coords) if len(coords) == 2 and all(_pair(point) for point in coords) else None
            add(asset, prefix, "table-to-seat center spacing", distance, "world tiles",
                "native logical layout; visually pulled chair may differ", "assembly")
            planes = _unique(assembly.get("dining_planes"), kind=kind, turn=turn)
            origin, seat = planes.get("service_plane_origin"), planes.get("seat_top_polygon")
            dock = planes.get("dock_target_tiles")
            docked_spacing = None
            if _pair(dock) and distance is not None:
                docked = [coord + offset for coord, offset in zip(coords[1], dock)]
                docked_spacing = math.dist(coords[0], docked)
            add(asset, prefix, "table-to-docked-seat target spacing", docked_spacing, "world tiles",
                "production eating dock target; recorded independently of interpolation", "assembly")
            tabletop = -origin[1] if _pair(origin) and origin[0] == 0 else None
            seat_center = _centroid(seat) if _faces(seat) else None
            # The Basic chair front is recessed while its seat pivot stays fixed.
            shift = planes.get("seat_center_shift", [0, 0])
            aligned = seat_center is not None and _pair(shift) and abs(seat_center[0] - shift[0]) <= .001
            seat_level = shift[1] - seat_center[1] if aligned else None
            add(asset, prefix, "service plane", tabletop, "presentation px above floor",
                "centered service-plane anchor from dining layout", "assembly")
            add(asset, prefix, "seat top", seat_level, "presentation px above floor",
                "seat top centroid relative to its projected ground center", "assembly")
            add(asset, prefix, "service plane to seat top",
                tabletop - seat_level if tabletop is not None and seat_level is not None else None,
                "presentation px", "difference of the service and seat planes", "assembly")
            add(asset, prefix, "seat footprint at seat plane", _dimensions(seat, seat_level), "world tiles (x, z)",
                "unprojected seat surface primitive", "assembly")
            for part in ("cup", "plate"):
                anchor = planes.get(part)
                add(asset, prefix, f"{part} anchor", anchor if _pair(anchor) else None,
                    "presentation px (x, y)", "table-local authored contact; no hand or dish envelope", "assembly")

    for kind, index in STATIONS.items():
        asset = f"furniture:{ASSET_IDS.get(kind, kind)}"
        for turn in range(4):
            row = _unique(assembly.get("station_boxes"), kind=kind, turn=turn)
            recorded = _array_at(row.get("boxes"), index)
            box = recorded if isinstance(recorded, Mapping) else {}
            heights = box.get("presentation_height")
            top = heights[1] if _pair(heights) else None
            top_face = box.get("top_corners")
            if top is None and kind == "stove_base":
                stove = _unique(assembly.get("stove"), turn=turn)
                faces = stove.get("base_faces")
                top_face = faces[-1] if isinstance(faces, list) and faces else None
                centroid = _centroid(top_face) if _faces(top_face) else None
                if centroid is not None and abs(centroid[0]) <= .001:
                    top = -centroid[1]
            prefix = f"station/{kind}/{turn}"
            add(asset, prefix, "worktop height", top, "presentation px above floor",
                "production center-point height conversion at cabinet or stove-deck top", "assembly")
            add(asset, prefix, "worktop dimensions", _dimensions(top_face, top), "world tiles (x, z)",
                "unprojected production worktop corners", "assembly")
            if kind == "beverage_base":
                tray = _array_at(row.get("boxes"), 1)
                tray = tray if isinstance(tray, Mapping) else {}
                heights = tray.get("presentation_height")
                level = heights[1] if _pair(heights) else None
                add(asset, prefix, "cup tray top", level, "presentation px above floor",
                    "production tray top plane; cup base support remains a separate check", "assembly")
                add(asset, prefix, "cup tray dimensions", _dimensions(tray.get("top_corners"), level),
                    "world tiles (x, z)", "unprojected production tray corners", "assembly")


def build_report(assembly, expected_revision, *, neutral=None, receipt_ids=None):
    """Emit measured values separately from owner-reviewed standards."""
    if not re.fullmatch(r"[0-9a-f]{40}", expected_revision):
        raise ValueError("Use a full source revision.")
    if (
        not isinstance(assembly, Mapping) or assembly.get("capture_kind") != CAPTURE_KIND
        or assembly.get("source_revision") != expected_revision
    ):
        raise ValueError("Assembly calibration requires matching native assembly evidence.")
    if neutral is not None and (
        not isinstance(neutral, Mapping)
        or neutral.get("source_revision") != expected_revision
        or neutral.get("schema_version") != 2
    ):
        raise ValueError("Neutral and assembly calibration require the same source revision.")
    evidence = receipt_ids or {}
    rows = []

    def add(asset, case, metric, value, unit, method, receipt):
        rows.append({
            "asset_id": asset, "case": case, "metric": metric,
            "value": value, "unit": unit, "method": method,
            "source_revision": expected_revision,
            "evidence": evidence.get(receipt, receipt),
            "measurement": "observed" if value is not None else "unknown",
            "approval": "unreviewed",
        })

    _metrics(add, assembly, neutral)
    return {"source_revision": expected_revision, "engine": assembly.get("godot"), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--neutral", type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    evidence = {}

    def read(name, path):
        raw = path.read_bytes()
        evidence[name] = f"{path.name} (SHA-256 {sha256(raw).hexdigest()})"
        return json.loads(raw)

    assembly = read("assembly", args.assembly)
    neutral = read("neutral", args.neutral) if args.neutral else None
    print(json.dumps(build_report(assembly, args.revision, neutral=neutral, receipt_ids=evidence), indent=2))


if __name__ == "__main__":
    main()
