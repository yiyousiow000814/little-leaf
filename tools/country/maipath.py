"""Build #740 first-street walk inputs. Run from the repository root.

python -B tools/country/maipath.py <qa_dir> --rev f26bba94
godot --headless --fixed-fps 60 --path game --script <qa_dir>/all.gd -- <qa_dir>
Retains through_walk.gd's real strides and return test. No map or game writes.
"""
import argparse
import json
from pathlib import Path
import sys
import through_walk as tw

IDS = [str(i) for i in range(11091, 11100)]


def targets(plan):
    floor = plan["里面"][0]
    apertures = []
    for gate in floor["内门"]:
        a, b = gate["中"], gate["在"]
        apertures.append((a,b) if gate["向"]=="u" else (b,a))
    for room in floor["房间"]:
        x, z, r, t = room["范围"]
        points = []
        # Sample away from the door leaf, not the centre of a table.
        for u,v in apertures:
            if x < u < r and min(abs(z-v), abs(t-v)) <= .26:
                points.append([u,z+.48 if v<z else t-.48])
            if z < v < t and min(abs(x-u),abs(r-u)) <= .26:
                points.append([x+.48 if u<x else r-.48,v])
        points.append([(x+r)*.5,(z+t)*.5])
        yield [room["名"],room["范围"],points]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--rev", default="f26bba94")
    opt = p.parse_args()
    tw.REV = opt.rev
    folder = opt.folder
    sys.argv = ["through_walk", str(folder), "wheat", "--only", *IDS]
    tw.main()
    dest = folder/"routes.json"
    tests = json.loads(dest.read_bytes())
    assert [h["id"] for h in tests] == IDS
    src = tw.Source()
    plans = src.designs("麦丘村")
    files = {plans[uid][4] for uid in IDS}
    homes = {}
    for file in files:
        data = src.read(file)
        for h in data.values() if isinstance(data,dict) else data:
            if isinstance(h,dict) and str(h.get("编号")) in IDS:
                homes[str(h["编号"])] = h
    roads = src.read("麦丘村/地图/道路.geojson")["features"]
    src.close()
    for h in tests:
        room = homes[h["id"]]
        assert h["storeys"] == room["层数"] == 1
        h.update(survey=list(targets(room)))
        if h["id"] == "11093":
            # From the front of the settee, step back out into the free
            # left-hand aisle. Do not thread the seat / table crevice.
            h["aisle"] = [[-1.35,1.63],[-3.42,1.63],[-3.42,3.59]]
    # Clipped to the nine frontages rather than continuing beyond this block.
    centre = roads[26]["geometry"]["coordinates"]
    assert centre[2] == [7487.3,8453.9] and centre[-2] == [7559.1,8423.]
    street = [tests[5]["gates"][0][1][0],*centre[2:-1],tests[4]["gates"][0][1][0]]
    tests.append(dict(id="lane26",slug="wheat",spine=street,storeys=0))
    dest.write_bytes((json.dumps(tests,ensure_ascii=False,indent=1)+"\n").encode())
    # Keep all through-walk cases intact and add isolated measurement hooks.
    base = Path(tw.__file__).with_suffix(".gd").read_text("utf8")
    for anchor, extra in [
            ("var origin:Transform3D=house.global_transform", "\n\tfooting(door,origin)"),
            ("func visit():", "\n\tif subject.has(\"spine\"):return await lane()"),
            ('if not usable:return reject("inside_path",str(walker.foot))',
             '\n\t\tif subject.has("survey") and not await tour(origin):return false')]:
        assert base.count(anchor)==1
        base = base.replace(anchor, anchor+extra)
    code = Path(__file__).with_suffix(".gd.in").read_text("utf8")
    (folder/"all.gd").write_bytes((base+"\n"+code).encode())


if __name__ == "__main__":
    main()
