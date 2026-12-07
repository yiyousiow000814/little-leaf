import base64
import json
import math
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
for arm, handoff_z in (("stock", -2.5), ("fix", -0.26)):
    folder = root / arm
    report = json.loads((folder / "parking.json").read_text())
    trace = report["trace"]
    assert report["display"].lower() == "x11" and report["synthetic"]
    assert not report["failures"] and report["boarded"]
    assert math.isclose(report["handoff_z"], handoff_z, rel_tol=1e-4)
    assert report["frames"] == len(trace) == len(list(folder.glob("*.jpg")))
    start_return = next(i for i, frame in enumerate(trace) if frame["phase"] == "walking_return")
    board = next(i for i, frame in enumerate(trace) if frame["phase"] == "car_departing")
    cross_door = next(i for i, frame in enumerate(trace) if frame["actor"][0] < -0.02)
    assert 0 < cross_door < start_return < board < len(trace)
    assert len({x["bay"] for x in trace}) == 1
    # Key frames from the uninterrupted sequence include the door, handoff
    # and the final approach before the actor boards their original car.
    points = report["screen_points"]
    assert len(points) == len(trace)
    for label, i in (("inside", cross_door-4), ("door", cross_door), ("outside", cross_door+7), ("handoff", start_return+5), ("approach", board-7), ("boarded", board+8)):
        image = folder / f"{i:04d}.jpg"
        x, y = points[i]
        jpg = subprocess.check_output(["convert", str(image), "-crop", f"240x210+{max(x-120,0)}+{max(y-148,0)}", "+repage", "-strip", "-quality", "80", "jpeg:-"])
        assert len(jpg) < 24000
        print(f"PARKING_FRAME {arm} {label} {base64.b64encode(jpg).decode()}")
    print(f"PARKING_TIMELINE {arm} frames={len(trace)} door={cross_door} handoff={start_return} car={board}")
