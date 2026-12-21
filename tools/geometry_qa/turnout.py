"""#522 native raster diagnostic. Never change the shipping road or its footprint."""
from __future__ import annotations

from hashlib import sha256
import json

from .visibility import FrameStamp, sample_captured_png


def sample_join(root, receipt, sample):
    """Only compare pixels flanked by unoccluded matching asphalt in this frame."""
    stamp = FrameStamp(receipt["source_revision"], "turnout", sample["frame"],
                       receipt["adapter"], tuple(receipt["viewport"]))
    (x0, y0), (x1, y1) = sample["join"]
    if not x1 < x0 or not y0 < y1:
        raise ValueError("Missing projected turnout span")
    centers = [(x, round(y0 + (x + .5 - x0) * (y1 - y0) / (x1 - x0) - .5))
               for x in range(int(x1) + 1, int(x0))]
    pixels = [(x, y + offset) for x, y in centers for offset in (-3, -1, 0, 1, 3)]
    if sample["file"] != f"turnout-{sample['steps']}.png":
        raise ValueError("Unexpected turnout frame path")
    frame = sample_captured_png(root / sample["file"], stamp, pixels)
    if len(frame.rgba) != len(pixels):
        raise ValueError("Turnout projected outside frame crop")
    asphalt = (139, 155, 144, 255)  # shared draw_ground fill 8b9b90
    clear, pale = [], []
    for x, y in centers:
        if not frame.rgba[x, y - 3] == frame.rgba[x, y + 3] == asphalt:
            continue
        clear.append(x)
        if any(all(c > base for c, base in zip(frame.rgba[x, yy][:3], asphalt[:3]))
               for yy in (y - 1, y, y + 1)):
            pale.append(x)
    if not clear:
        raise ValueError("No unoccluded asphalt witnesses")
    return {"clear_columns": clear, "pale_columns": pale, "sha256": frame.artifact_sha256}


def capture_pair(command, project, output, env, revision, capture):
    """Test whether covering the shared edge before drawing the turnout isolates the line."""
    source = project / "scripts/world/exterior_environment.gd"
    control = source.read_bytes()
    anchor = b"var stop_polygon=projected(a,stop_edges)"
    continuous = b'quad(a,STOP_CURB-.05,STOP_APPROACH.x,ROAD_LEFT+.25,STOP_APPROACH.y,"8b9b90")'
    if control.count(continuous) == 1:
        # Adjacent native quads can tile perfectly even without overlap.
        # Leave a known hairline of paving exposed in the disposable control
        # (about one projected pixel) to prove both samples detect a seam.
        variant = "exposed_paving"
        repaired = True
        joint = (b'quad(a,STOP_CURB-.05,STOP_APPROACH.x,ROAD_LEFT,STOP_APPROACH.y,"dfe0c8")\n\t'
                 + continuous.replace(b"ROAD_LEFT+.25", b"ROAD_LEFT-.04"))
        altered = control.replace(continuous, joint)
    elif control.count(anchor) == 1:
        underpaint = (b'quad(a,ROAD_LEFT-.15,STOP_APPROACH.x,ROAD_LEFT+.15,STOP_APPROACH.y,"8b9b90")\n\t'
                      + anchor)
        repaired = control.count(underpaint) == 1
        variant = "without_overlap" if repaired else "underpaint"
        altered = control.replace(underpaint, anchor) if repaired else control.replace(anchor, underpaint)
    else:
        raise ValueError("Review the production turnout before staging the comparison")
    arms = {}
    try:
        for name, data in (("starter", control), ("control", control), (variant, altered)):
            source.write_bytes(data)
            root = output / name
            root.mkdir()
            record = capture(command, output / f"{name}.log", dict(env, GEO_QA_CAPTURE_OUTPUT=str(root),
                             GEO_QA_TURNOUT_LIVE="0" if name == "starter" else "1"),
                             revision, "tests/geometry_qa/capture_turnout.gd", "GEOMETRY_TURNOUT ",
                             ("--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial"))
            record["staged_artist_sha256"] = sha256(data).hexdigest()
            if [s["steps"] for s in record["samples"]] != [0, 3]:
                raise ValueError("Both turnout zooms are required")
            for sample in record["samples"]:
                sample.update(sample_join(root, record, sample))
            arms[name] = record
    finally:
        source.write_bytes(control)
    for key in ("display", "adapter", "viewport", "engine"):
        if not arms["starter"][key] == arms["control"][key] == arms[variant][key]:
            raise ValueError(f"Different render conditions: {key}")
    for starter, a, b in zip(arms["starter"]["samples"], arms["control"]["samples"], arms[variant]["samples"]):
        if repaired and starter["pale_columns"]:
            raise ValueError("Visible seam on starter terrain")
        if any(a[k] != b[k] for k in ("steps", "unit", "zoom", "join", "crop", "frame", "clear_columns")):
            raise ValueError("Unpaired turnout observations")
        if repaired and (a["pale_columns"] or not b["pale_columns"]):
            raise ValueError("Production seam visible or diagnostic seam was not detected")
        print(f"Turnout at {a['steps']} steps: {len(a['pale_columns'])} to {len(b['pale_columns'])}"
              f" pale columns of {len(a['clear_columns'])} clear witnesses")
    (output / "turnout.json").write_text(json.dumps(arms, indent=2) + "\n", encoding="utf-8")
