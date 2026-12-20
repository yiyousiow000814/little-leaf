"""Check current character rigs against independent projection and raster observations."""
import json
import math
from pathlib import Path


def verify(folder: Path, revision: str):
    from PIL import Image, ImageChops

    report = json.loads((folder / "actors.json").read_text())
    models = {"chef": "rabbit", "waiter": "fox", "cleaner": "bear"}
    expected = {f"{role}-{turn}" for role in models for turn in range(8)}
    rows = report["rows"]
    if report["revision"] != revision or set(rows) != expected:
        raise ValueError("Wrong source or incomplete cast")
    anchors = {"Head", "Body"} | {f"{j}.{s}" for j in ("Upper", "Fore", "Paw", "Foot") for s in "LR"}
    results = {}
    for key, row in rows.items():
        role, direction = key.split("-")
        angle = int(direction) * math.pi / 4
        if row["model"] != role + ":" + models[role] or abs(math.remainder(row["yaw"] - angle, math.tau)) > .001:
            raise ValueError(f"{key}: identity or orientation")
        with Image.open(folder / (key + ".png")) as opened, Image.open(folder / (key + "-blink.png")) as blink:
            if opened.mode != "RGBA" or opened.size != (256, 256) or blink.size != opened.size:
                raise ValueError(f"{key}: unexpected render format")
            bounds = opened.getchannel("A").getbbox()
            if not bounds or min(bounds[:2]) < 1 or max(bounds[2:]) >= 256:
                raise ValueError(f"{key}: blank or clipped")
            points = row["points"]
            if set(points) != anchors:
                raise ValueError(f"{key}: incomplete skeleton")
            for joint, (u, v, x, y, z) in points.items():
                # Independent ortho projection, 30 degrees above the diagonal.
                scale = 256 / 144
                screen = ((72 + (x-z)/math.sqrt(2))*scale,
                          (122 - y*math.sqrt(3)/2 + (x+z)/math.sqrt(8))*scale)
                if not math.dist((u, v), screen) < .01 or opened.getpixel((round(u), round(v)))[3] < 128:
                    raise ValueError(f"{key}: {joint} projection or coverage")
            # Compare identical poses with only the blink morph changed. Front
            # and back are controls for each other. Ears share the face mesh.
            diff = ImageChops.difference(opened.convert("RGB"), blink.convert("RGB")).convert("L")
            changed = sum(diff.histogram()[3:])
            if (direction in "12" and changed < 40) or (direction in "56" and changed):
                raise ValueError(f"{key}: blink visibility {changed}")
            results[key] = {"bounds": bounds, "blink_pixels": changed}
    (folder / "cast-checks.json").write_text(json.dumps(results, indent=2) + "\n")
    return len(results)
