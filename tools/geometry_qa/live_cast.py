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

def verify_shared(folder: Path, revision: str):
    from PIL import Image, ImageChops

    receipt = json.loads((folder / "shared.json").read_text())
    actors = receipt["actors"]
    if receipt["revision"] != revision or set(actors) != {"cleaner", "waiter"}:
        raise ValueError("Wrong source or cast")
    samples = receipt["samples"]
    if len(samples) != 20 or {(v["role"], v["frame"]) for v in samples} != {
            (role, i) for role in actors for i in range(10)}:
        raise ValueError("Incomplete action capture")
    if not any(v["role"] == "waiter" and v["prop"] == "covered_plate" for v in samples):
        raise ValueError("Missing delivery")
    for row in samples:
        if row["role"] == "cleaner":
            if row["prop"] != "broom" or not math.isclose(row["contact"], .25, abs_tol=.01):
                raise ValueError("Broom contact")
        if len(row["arms"]) != 2:
            raise ValueError("Missing arm")
        for a, b, c in row["arms"]:
            if not (abs(math.dist(a, b)-8.298) < .01 and abs(math.dist(b, c)-7.859) < .01):
                raise ValueError("Arm length")
    if math.dist(*(v["tile"] for v in actors.values())) < .6:
        raise ValueError("Shared stance collapsed")
    results = {}
    with Image.open(folder / "shared-9.png") as scene:
        for name, row in actors.items():
            x, y = row["screen"]
            s = row["scale"]
            with Image.open(folder / (name + ".png")) as layer, Image.open(folder / ("without-" + name + ".png")) as bg:
                # Same settled frame with one actual skinned actor hidden. A visible
                # pixel must lie inside its projected ink, even where props overlap.
                a, b, c, d = layer.getchannel("A").getbbox()
                k = s*144/layer.width
                projected = (x-72*s+a*k, y-122*s+b*k, x-72*s+c*k, y-122*s+d*k)
                delta = ImageChops.difference(scene.convert("RGB"), bg.convert("RGB")).convert("L")
                box = delta.point(lambda v: 255 if v >= 4 else 0).getbbox()
                count = sum(delta.histogram()[4:])
                if not box or count < 2500 or any(box[i] < projected[i]-3 or box[i+2] > projected[i+2]+3 for i in (0, 1)):
                    raise ValueError(f"{name}: actor coverage or registration")
                results[name] = {"pixels": count, "bounds": box, "projected": projected}
    (folder / "shared-checks.json").write_text(json.dumps(results, indent=2)+"\n")
    return results
