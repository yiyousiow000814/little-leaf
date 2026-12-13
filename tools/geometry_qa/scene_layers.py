"""Compile sampled native calibration layers. No runtime or image editing dependencies."""
from hashlib import sha256
import json
import math

from .master import CURRENT, _match


def verify_pose(row, scale, progress):
    """Observe emitted painter joints, including mirroring, in the same pixel space."""
    joint = row["anchors"]
    name = row["species"]
    body = CURRENT["character"]
    distance = lambda a, b: math.dist(joint[a], joint[b])/scale
    if row["pose"] == "cooking":
        _match([distance("shoulder", "elbow"), distance("elbow", "hand")],
               body["cooking_links"], f"GEO22 {name} cooking")
        _match(distance("grip_target", "hand"), 0, f"GEO26 {name} grip")
    elif row["pose"] == "sit":
        _match(distance("shoulder", "hand"), body["generic_arm"], f"GEO22 {name} seated")
        meal = CURRENT["dining"]
        _match(distance("hand", "tip"), meal["spoon_length"], f"GEO26 {name} spoon")
        phase = progress*meal["bites"]
        if .20 <= phase <= meal["pickup"]:
            _match(distance("tip", "plate_contact"), 0, f"GEO26 {name} pickup")
        if meal["mouth"] <= phase < meal["return"]:
            _match(distance("tip", "mouth"), 0, f"GEO26 {name} mouth")
    elif row["pose"] == "stand":
        for side in ("near", "far"):
            _match(distance(side+"_shoulder", side+"_hand"), body["generic_arm"], f"GEO22 {name} idle")
            _match(distance(side+"_hip", side+"_foot"), body["leg_single"], f"GEO22 {name} leg")
    else:
        raise ValueError("Missing pose contract")
    return {key:[(v[i]-row["anchor"][i])/scale for i in range(2)] for key,v in joint.items()}


def order(turn):
    if turn in (0, 3):
        return ["idle","table","dish","cup","seat","diner","rail","stove","chef","fixtures"]
    return ["idle","rail","seat","diner","table","dish","cup","spoon","chef","stove","grip","fixtures"]


def subjects(key, frame, alpha, region):
    """Partition the three separated columns by their observed idle roots."""
    import numpy as np

    if key == "fixtures":
        return []  # Connected modules need their own isolated passes.
    rows = frame["rows"]
    roots = [r for r in rows if r.get("pose") == "stand"]
    cuts = [0] + [round((a["anchor"][0]+b["anchor"][0])/2)
                  for a,b in zip(roots, roots[1:])] + [alpha.shape[1]]
    pose = {"idle":"stand", "diner":"sit", "spoon":"sit", "chef":"cooking", "grip":"cooking"}
    part = {"table":"table", "cup":"table", "dish":"table", "seat":"chair", "rail":"chair", "stove":"stove"}
    result = []
    for root, left, right in zip(roots, cuts[:-1], cuts[1:], strict=True):
        if key in pose:
            item, = [r for r in rows if r.get("pose")==pose[key] and r["species"]==root["species"]]
            anchor = item["anchor"]
            identity = root["species"]
        else:
            item, = [r for r in rows if r.get("kind")==part[key] and left <= r["anchor"][0] < right
                     and r["anchor"][1] < alpha.shape[0]*.8]
            anchor = item[{"cup":"cup", "dish":"plate"}.get(key, "anchor")]
            identity = "stove" if key=="stove" else "cottage_single"
        y, x = np.nonzero(alpha[:,left:right])
        if not x.size or x.min()==0 or x.max()==right-left-1 or y.min()==0 or y.max()==alpha.shape[0]-1:
            raise ValueError(f"Empty or clipped {key} for {root['species']}")
        l, t = left+int(x.min()), int(y.min())
        w, h = int(x.max()-x.min()+1), int(y.max()-y.min()+1)
        result.append(dict(identity=identity, column=root["species"], region=[l,t,w,h],
                           pivot_px=[anchor[0]-l,anchor[1]-t], mask_stride=region[2],
                           mask_offset=(t-region[1])*region[2]+l-region[0]))
    return result


def export_scene(folder, report, output):
    """Read original lossless samples and export alpha contribution separately from input policy."""
    import numpy as np
    from PIL import Image

    plates = json.loads((folder/"plates.json").read_text())
    if plates["source_revision"] != report["revision"]:
        raise ValueError("Mismatched game revisions")
    viewport = plates["viewport"]
    scale = plates["scale"]
    if [frame["turn"] for frame in plates["frames"]] != list(range(4)):
        raise ValueError("Four turns required")
    if not output.is_dir():
        output.mkdir(parents=True)
    def original(name, digest):
        path = folder/name
        if path.parent != folder or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Stale frame {name}")
        if folder.resolve() != output.resolve():
            (output/name).write_bytes(path.read_bytes())
        with Image.open(path) as image:
            if list(image.size) != viewport or image.mode != "RGBA":
                raise ValueError(f"Unexpected format for {name}")
            return np.array(image)
    def sample(row):
        actors = []
        for actor in row["rows"]:
            if "species" in actor:
                sockets = verify_pose(actor, scale, row.get("progress", plates["progress"]))
                actors.append(dict(actor, offsets=sockets))
        if len(actors) != 9:
            raise ValueError("Missing character layer")
        return dict(actors=actors, progress=row.get("progress", plates["progress"]),
                    objects=[r for r in row["rows"] if "kind" in r])
    turns = []
    for frame in plates["frames"]:
        turn = frame["turn"]
        layers = {entry["name"]:entry for entry in frame["layers"]}
        sequence = order(turn)
        if set(layers) != set(sequence) | {"composite"} or len(layers) != len(frame["layers"]):
            raise ValueError("Unresolved layer sequence")
        assets = {}
        transmittance = np.ones(viewport[::-1], dtype=np.float32)
        composite = original(layers["composite"]["file"], layers["composite"]["sha256"])
        masks = bytearray()
        for key in reversed(sequence):
            entry = layers[key]
            rgba = original(entry["file"], entry["sha256"])
            alpha = rgba[:,:,3]
            y, x = np.nonzero(alpha)
            if not x.size:
                raise ValueError(f"Empty native layer {key}/{turn}")
            l, t, r, b = int(x.min()), int(y.min()), int(x.max()+1), int(y.max()+1)
            visible = np.rint(alpha*transmittance).astype(np.uint8)
            # Opaque, unobstructed fragments must survive the actual composite.
            solid = (alpha == 255) & (transmittance == 1)
            # Separate RGBA8 passes can round twice where earlier layers show through.
            delta = np.abs(rgba[solid].astype(np.int16) - composite[solid])
            if delta.max(initial=0) > 1:
                raise ValueError(f"Unexpected native order {key}/{turn}")
            transmittance *= 1 - alpha.astype(np.float32)/255
            pair = {}
            for label, data in (("source", alpha), ("contribution", visible)):
                raw = data[t:b,l:r].tobytes()
                pair[label] = dict(offset=len(masks), length=len(raw), sha256=sha256(raw).hexdigest())
                masks.extend(raw)
            region = [l,t,r-l,b-t]
            assets[key] = dict(entry, region=region, masks=pair, subjects=subjects(key, frame, alpha, region),
                               opaque_exact=int(solid.sum() - np.any(delta, axis=1).sum()),
                               rounded_pixels=int(np.any(delta, axis=1).sum()))
        error = np.abs((1-transmittance)*255-composite[:,:,3])
        if error.max() > 1:
            raise ValueError(f"Alpha stack differs by {error.max()} on turn {turn}")
        filename = f"turn-{turn}.a8"
        (output/filename).write_bytes(masks)
        clips = []
        for moment in frame["samples"]:
            original(moment["file"], moment["sha256"])
            clips.append(dict(sample(moment), file=moment["file"], sha256=moment["sha256"]))
        if len(clips) != 7:
            raise ValueError("Missing transition sample")
        turns.append(dict(sample(frame), turn=turn, sequence=sequence, layers=assets, composite=layers["composite"],
                          alpha_error=float(error.max()), frames=clips, masks=filename,
                          sha256=sha256(masks).hexdigest()))
    manifest = dict(version=report["offline_assets"]["version"], source_revision=report["revision"],
                    scale=scale, viewport=viewport, origin="top-left", turns=turns,
                    fixture_sha256=plates["fixture_sha256"], engine=plates["engine"], adapter=plates["adapter"],
                    ready=False, unresolved=["device sampling", "release input", "unobserved actions and variants", "isolated environment and clothing"])
    (output/"scene.json").write_text(json.dumps(manifest, indent=2, allow_nan=False)+"\n", encoding="utf8")
