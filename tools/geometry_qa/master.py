"""Offline dimensional references. No production imports or inferred approvals."""
from pathlib import Path
import json
import math

STANDARD = json.loads(Path(__file__).with_name("master_geometry.json").read_text(encoding="utf-8"))
CURRENT = STANDARD["production"]


def _match(actual, expected, label):
    if isinstance(expected, (tuple, list)):
        if not isinstance(actual, (tuple, list)) or len(actual) != len(expected):
            raise ValueError(f"Missing or malformed {label}")
        for value, reference in zip(actual, expected):
            _match(value, reference, label)
    elif type(actual) not in (float, int) or not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-4):
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def station_contract(payload):
    """Keep topology and current height regression gates separate from aesthetic approval."""
    stations = {k:v for k,v in CURRENT["stations"].items() if k != "counter"}
    pending = {(name, turn) for name in stations for turn in range(4)}
    observations = []
    x, y = CURRENT["world_half_axes"]
    span = x / CURRENT["furniture_half_axes"][0]
    for row in payload.get("station_boxes", []):
        name, turn = row["kind"], row["turn"]
        if type(turn) is not int or (name, turn) not in pending:
            raise ValueError(f"Unexpected or repeated station {name}/{turn}")
        pending.remove((name, turn))
        if name == "register" and "frame" in row:
            # The current cabinet uses baked cells. Unproject the two contacts
            # and rotate in the tile plane, not around the screen-space pivot.
            _match(row["frame"], [[-39, -52], [78, 72]], "Daybook frame")
            for socket, px, py in (("clerk", 15.93111, -36.17556), ("guest", -21.81098, -19.56931)):
                # Opposite views reflect around the same vertical origin.
                baseline = -28.21
                for _ in range(turn):
                    px, py = -2 * (py - baseline), baseline + px/2
                _match(row.get(socket), [px, py], f"Daybook {socket}/{turn}")
            observations.append(dict(part=name, turn=turn, frame=row["frame"], guest=row["guest"], clerk=row["clerk"]))
            continue
        spec = stations[name]
        index = spec["box"]
        if not isinstance(row.get("boxes"), list) or len(row["boxes"]) <= index:
            raise ValueError(f"Missing contact plane for {name}")
        box = row["boxes"][index]
        height = spec["surface"]
        if isinstance(height, str):
            height = CURRENT[height]
        label = f"{name}/{turn}"
        _match(box.get("center_local"), [0, 0], f"GEO05 {label}")
        _match(box.get("size_local"), [span, span], f"GEO16 {label}")
        heights = box.get("presentation_height")
        _match(heights, [CURRENT["kitchen"] if name == "stove_base" else 0, height], f"GEO06 {label}")
        # Rotate the four corner indices. Adjacent modules must share the complete edge.
        diamond = [[0, -y-height], [x, -height], [0, y-height], [-x, -height]]
        _match(box.get("top_corners"), diamond[turn:] + diamond[:turn], f"GEO02 {label}")
        observations.append(dict(part=name, turn=turn, surface=height, dimensions_tiles=[1, 1]))
    if pending:
        raise ValueError(f"Missing station measurements: {sorted(pending)}")
    return observations
