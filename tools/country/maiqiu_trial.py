"""Isolated A08 trial with the original 11059, A12, A15 join and A16.
Use an empty scratch directory. No files under game/ are written.
This diagnostic switches the shop and its door, not the whole village.
It leaves the old ground, kerbs and neighbouring lots for overlap checks.
Run from repository root with Python 3, Godot 4.6.3 and a fetched #740.
"""

import argparse
import hashlib
import json
import os
import subprocess as sp
import sys
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("godot", type=Path)
parser.add_argument("scratch", type=Path)
parser.add_argument("--time", action="store_true", help="measure two minutes per build")
parser.add_argument(
    "--uncapped",
    action="store_true",
    help="disable the project 60 fps cap during the comparison",
)
parser.add_argument("--design", default="39382ab53e1")
parser.add_argument(
    "--walk",
    action="store_true",
    help="check stairs and gate openings in the combined map",
)
parser.add_argument(
    "--clear55", action="store_true", help="remove only the old car blocking gate 55"
)
parser.add_argument(
    "--bay43", action="store_true", help="test the B35 car on lot 11101"
)
args = parser.parse_args()
d = args.scratch.resolve()
stage = d / "stage"
if stage.exists():
    raise SystemExit("Choose an empty scratch directory for each build")
stage.mkdir(parents=True)
(stage / "project.godot").write_text("config_version=5\n", encoding="utf8")
os.environ["CAFE_OUT"] = str(d)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")


def git(*args):
    return sp.check_output(["git", *args])


def pullset(root, prefix, allow=lambda k: True):
    p = "docs/design/world/codex/" + prefix + "/"
    for line in git("ls-tree", "-rz", args.design, p).decode().strip("\0").split("\0"):
        if not line:
            raise RuntimeError(p)
        head, file = line.split("\t")
        key = file[len(p) :]
        if not allow(key):
            continue
        path = root / key
        if (
            path.exists()
            and git("hash-object", str(path)).decode().strip() == head.split()[-1]
        ):
            continue
        raw = git("cat-file", "blob", head.split()[-1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        print(key, len(raw), flush=True)


pullset(stage, "麦丘村/整平的地/Godot")
gate_rows = json.loads((stage / "整平/麦丘村/院门.json").read_bytes())
if len(gate_rows) == 54:
    if args.clear55:
        parser.error(
            "--clear55 applies to v5 only. In v6 bay 55 keeps its posts and car."
        )
    if {int(row["号"]) for row in gate_rows} != set(range(64)) - {
        7,
        12,
        22,
        25,
        49,
        50,
        52,
        55,
        47,
        57,
    }:
        raise ValueError("Check v6 gate numbers against the design")
elif len(gate_rows) != 62:
    raise ValueError("Unknown A12 release")
pullset(stage, "麦丘村/人行道/模型")
pullset(
    stage,
    "麦丘村/石墙房子_11090/模型",
    lambda k: (
        "/materials/" in k
        or k.endswith("/house.gd")
        or k.split("/")[-1]
        in (
            "yard_11090_join.tscn",
            "yard_11090_join.glb",
            "grass_11090.res",
            "yard_join.gd",
        )
    ),
)
pullset(
    stage, "麦丘村/十一家/模型", lambda k: "/house_1" not in k or "/house_11059/" in k
)
pullset(d / "refs", "麦丘村/十一家/图", lambda k: "11059" in k)
sp.run([args.godot, "--headless", "--path", stage, "--import"], check=True)
scripts = Path(__file__).resolve().parent
gate_check = sp.run(
    [args.godot, "--path", stage, "--script", scripts / "yard_gate_check.gd"],
    check=False,
)
# A clearance failure needs a second observation with the actual player.
# Keep the failure in the combined exit status, even if that walk succeeds.
if gate_check.returncode not in (0, 1) or not args.walk:
    gate_check.check_returncode()


base = {
    "terrain/places/village_survey.gd": "d6acdd7b587805301bd542ff933cdb541e2dc8af6430a6344abc728519f857b7",
    "terrain/places/main.gd": "d368c21f7b0ff21140deba0e11f404ef148dc334531e41cb257bcb33727bd1ce",
    "terrain/entries/main.gd": "b5e2d5f6d7543621ed34f5fd8ba1ed4a102d265b82f1b01841912d09390b8382",
    "terrain/places/mai_stone.gd": "887074a394a62bd8b15183a809fca45e920d6be79fe2c1642333b684b4c094b1",
}
with zipfile.ZipFile(d / "mai.zip", "w") as z:
    for folder in ("整平", "maiqiu_houses"):
        for file in (stage / folder).rglob("*"):
            if not file.is_file() or file.suffix == ".uid":
                continue
            key = file.relative_to(stage).as_posix()
            if (
                key.startswith("maiqiu_houses/materials/")
                and Path("game", key).is_file()
            ):
                continue
            if key == "maiqiu_houses/house.gd":
                continue
            z.write(file, key)
    for file in (stage / ".godot/imported").iterdir():
        if file.suffix in (".scn", ".ctex", ".res"):
            z.write(file, file.relative_to(stage).as_posix())

    def read(name):
        raw = Path("game", name).read_bytes()
        digest = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        # The approved B21 grate layer does not change the house selection.
        compatible = (
            name == "terrain/places/main.gd"
            and digest
            == "26c624997bdff7f09ce5dc372f5f2613501434644a58c5a6c9ecb603de3f4498"
        )
        if not compatible and digest != base[name]:
            raise RuntimeError("Refresh the trial adapter for " + name)
        return raw.decode("utf8").replace("\r\n", "\n")

    if args.clear55 or args.bay43:
        k = "terrain/places/village_survey.gd"
        extra = ""
        if args.clear55:
            extra += """if row[7]==200550 and absf(row[1]-7379.)<.01:
			registration+=1
			continue
		"""
        if args.bay43:
            extra += """if row[7]==239608 and absf(row[1]-7213.46)<.01 and absf(row[3]-8525.)<.01:
			# 11101: surveyed bay axis, gate normal, 1.63 m to the nose of the 3.3 m kit.
			var axis=Vector2(3.24,-3.94).normalized()
			var inward=Vector2(2.02,-2.86).normalized()
			var center=Vector2(7213.90,8525.10)
			var depth=(center-Vector2(7211.53,8526.64)).dot(inward)
			var shift=axis*(1.65+(1.63-depth)/axis.dot(inward))
			var slope=Vector2(-.0119,.0161)
			var pos=center+shift
			var ground=62.083+shift.dot(slope)
			var kit=preload("res://terrain/leafcar/leaf_six.gd").new()
			kit.registration=registration
			kit.configure("v2",Color(Paint[row[0]]))
			kit.lamps_auto=false
			kit.sky=sky
			var normal=Vector3(-slope.x,1.,-slope.y).normalized()
			var back=Vector3(axis.x,slope.dot(axis),axis.y).normalized()
			kit.transform=Transform3D(Basis(normal.cross(back),normal,back),Vector3(pos.x,ground,pos.y))
			node.add_child(kit)
			registration+=1
			continue
		"""
        z.writestr(k, read(k).replace("var car=Car.new()", extra + "var car=Car.new()"))
    k = "terrain/places/main.gd"
    s = read(k).replace(
        'in ["11082","11084","11051","11090"]:continue',
        'in ["11082","11084","11051","11090","11059"]:continue',
    )
    z.writestr(k, s)
    k = "terrain/entries/main.gd"
    s = read(k).replace(
        "for id in survey.MAI_LANDINGS:",
        'info.entries.erase("11059")\n\t\t\tfor id in ["11063"]:',
    )
    z.writestr(k, s)
    k = "terrain/places/mai_stone.gd"
    s = read(k)
    s = (
        s[: s.index("\tyard=load(")]
        + """	yard=load("res://maiqiu_houses/yard/yard_11090_join.tscn").instantiate()
	add_child(yard)
	for path in ["整平/麦丘村/整平","maiqiu_houses/street/pavement","maiqiu_houses/house_11059/house_11059"]:
		var scene=load("res://"+path+".tscn").instantiate()
		if path.ends_with("house_11059"):
			scene.position=scene.world_position
			scene.rotation_degrees.y=scene.world_rotation_y
		add_child(scene)
	for body in find_children("*","CollisionObject3D",true,false):body.collision_layer=8

"""
        + s[s.index("# The delivered turf") :]
    )
    s = s.replace(
        "last_light=light",
        'last_light=light\n\t\t\tget_node("House11059").set_light(light.x,sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES,sky.wheat_fill(),sky.wheat_sun())',
    )
    z.writestr(k, s)

for name in ("Market0", "Market1"):
    sp.run(
        [
            args.godot,
            "--path",
            "game",
            "--windowed",
            "--resolution",
            "1400x875",
            "--disable-vsync",
            "--script",
            scripts / "maiqiu_trial.gd",
            "--",
            name,
        ]
        + (["time"] if args.time else [])
        + (["uncapped"] if args.uncapped else []),
        check=True,
    )

if args.walk:
    walking = sp.run(
        [
            args.godot,
            "--path",
            "game",
            "--windowed",
            "--resolution",
            "960x540",
            "--disable-vsync",
            "--script",
            scripts / "maiqiu_walk.gd",
            "--",
            d / "mai.zip",
        ],
        check=False,
    )
    print("A12 isolated exit", gate_check.returncode, "player exit", walking.returncode)
    sys.exit(walking.returncode or gate_check.returncode)
