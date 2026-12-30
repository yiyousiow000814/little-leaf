"""Classify rail-envelope contact groups using the ordered design rules."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/design/godot3d/small/rail_contacts.csv"
OUTPUT = ROOT / "docs/design/godot3d/small/rail_causes.csv"
CATEGORIES = {
    "小物件.geojson": {"bufstop": "A", "bollard": "C", "boom": "C",
                     "rocks": "C", "rock": "C", "board": "C"},
    "线状物.geojson": {"xbd": "B", "fence": "E"},
    "桥和隧道.geojson": {"bridge": "D", "tunnel": "D"},
}
LIMITS = {"A": 2.0, "B": 1.0, "C": 2.0, "D": 2.0, "E": 2.0}
EXPECTED = {"A": 15, "B": 77, "C": 8, "D": 11, "E": 2, "F": 42}


@dataclass(frozen=True)
class Feature:
    kind: str
    path: str
    index: int
    segments: tuple
    bounds: tuple


def polyline_segments(points, closed=False):
    points = [tuple(p[:2]) for p in points]
    if not points:
        raise ValueError("Empty geometry")
    if closed and points[-1] != points[0]:
        points.append(points[0])
    if len(points) == 1:
        return [(points[0], points[0])]
    return list(zip(points, points[1:]))


def geometry_segments(geometry):
    kind = geometry["type"]
    data = geometry["coordinates"]
    if kind == "Point":
        p = tuple(data[:2])
        return [(p, p)]
    if kind == "MultiPoint":
        return [(tuple(p[:2]), tuple(p[:2])) for p in data]
    if kind == "LineString":
        return polyline_segments(data)
    if kind == "MultiLineString":
        return [s for line in data for s in polyline_segments(line)]
    if kind == "Polygon":
        return [s for ring in data for s in polyline_segments(ring, closed=True)]
    if kind == "MultiPolygon":
        return [s for polygon in data for ring in polygon
                for s in polyline_segments(ring, closed=True)]
    raise ValueError(f"Unsupported geometry: {kind}")


def read_features(folder):
    features = {key: [] for key in LIMITS}
    for filename, kinds in CATEGORIES.items():
        for path in sorted(folder.rglob(filename)):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            for i, feature in enumerate(data["features"], 1):
                kind = feature["properties"].get("kind")
                if kind not in kinds:
                    continue
                segs = tuple(geometry_segments(feature["geometry"]))
                if not segs:
                    raise ValueError(f"Empty feature: {path}, row {i}")
                points = [p for segment in segs for p in segment]
                xs, zs = zip(*points)
                bounds = min(xs), min(zs), max(xs), max(zs)
                features[kinds[kind]].append(Feature(
                    kind, path.relative_to(folder).as_posix(), i, segs, bounds))
    return features


def segment_distance_squared(x, z, a, b):
    u, v = a
    dx, dz = b[0] - u, b[1] - v
    length2 = dx * dx + dz * dz
    t = max(0.0, min(1.0, ((x - u) * dx + (z - v) * dz) / length2)) if length2 else 0
    return (x - u - t * dx) ** 2 + (z - v - t * dz) ** 2


def nearest(x, z, features):
    best = None
    for feature in features:
        x0, z0, x1, z1 = feature.bounds
        bound = max(x0 - x, 0, x - x1) ** 2 + max(z0 - z, 0, z - z1) ** 2
        if best is not None and bound > best[0]:
            continue
        distance2 = min(segment_distance_squared(x, z, a, b) for a, b in feature.segments)
        key = (distance2, feature.path, feature.index, feature)
        if best is None or key[:3] < best[:3]:
            best = key
    return best


def classify(row, features):
    x, z = float(row["X"]), float(row["Z"])
    nearest_by_rule = {}
    for rule, limit in LIMITS.items():
        candidate = nearest(x, z, features[rule])
        if candidate is None:
            continue
        nearest_by_rule[rule] = candidate
        if candidate[0] <= limit ** 2 and (rule != "B" or float(row["max_height_m"]) <= 0.6):
            return rule, candidate
    # F remains unknown: record only the closest tested design feature and
    # distance as an observation, not as a claimed cause.
    return "F", min(nearest_by_rule.values(), key=lambda x: x[:3], default=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    args = parser.parse_args()
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        source = [row for row in reader if row["name"].startswith(("places/", "crossings/", "paving/"))]
    print(f"Selected contact groups: {len(source)}")
    if len(source) != 155:
        raise ValueError("Expected 155 selected contact groups")
    feature_sets = read_features(args.design)
    output = []
    counts = Counter()
    for row in source:
        rule, candidate = classify(row, feature_sets)
        counts[rule] += 1
        feature = candidate[3] if candidate else None
        observed = f"{feature.kind} | {feature.path}#{feature.index}" if feature else ""
        distance = f"{math.sqrt(candidate[0]):.6f}" if candidate else ""
        output.append({"answer": rule, "nearest_design": observed,
                       "distance_m": distance, **row})
    for name, expected in EXPECTED.items():
        print(f"{name}: {counts[name]}")
    if dict(counts) != EXPECTED:
        raise ValueError("Classification counts differ from the task; no report written")

    output.sort(key=lambda row: (row["answer"], -float(row["max_height_m"]),
                                row["name"], float(row["X"]), float(row["Z"])))
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.DictWriter(report, fieldnames=("answer", "nearest_design", "distance_m", *fields),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    main()
