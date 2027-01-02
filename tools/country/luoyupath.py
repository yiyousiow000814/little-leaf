"""Build #740 first-street walk inputs. Run from the repository root.

python -B tools/country/luoyupath.py <qa_dir> --rev f26bba94
godot --headless --fixed-fps 60 --path game --script <qa_dir>/all.gd -- <qa_dir>
Retains through_walk.gd's real strides and return test. No map or game writes.
"""
import argparse
import json
from pathlib import Path
import sys
import through_walk as tw
from maipath import targets

IDS = [str(i) for i in range(12309, 12317)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--rev", default="f26bba94")
    opt = p.parse_args()
    tw.REV = opt.rev
    folder = opt.folder
    sys.argv = ["through_walk", str(folder), "luoyu", "--only", *IDS]
    tw.main()
    dest = folder/"routes.json"
    tests = json.loads(dest.read_bytes())
    assert [h["id"] for h in tests] == IDS
    src = tw.Source()
    plans = src.designs("落羽村")
    files = {plans[uid][4] for uid in IDS}
    homes = {}
    for file in files:
        data = src.read(file)
        for h in data.values() if isinstance(data,dict) else data:
            if isinstance(h,dict) and str(h.get("编号")) in IDS:
                homes[str(h["编号"])] = h
    roads = src.read("落羽村/地图/道路.geojson")["features"]
    src.close()
    for h in tests:
        room = homes[h["id"]]
        assert h["storeys"] == len(room["里面"]) == 1
        h.update(survey=list(targets(room)))
        if h["id"] == "12311":
            # Enter via the yard mouth. Walk down to the doorway along
            # the original path behind the continuous boundary hedge.
            h["waypoints"] = [[6514.39182, 75.86, 7105.64971], [6514.45791, 75.726, 7106.17395], [6514.31378, 75.565, 7106.52556], [6514.18862, 75.404, 7106.8309], [6514.06679, 75.222, 7107.18084], [6516.13136, 75.201, 7108.1028], [6517.45997, 75.176, 7108.65824], [6518.9034, 75.16, 7109.24993], [6520.48017, 75.16, 7109.88547]]
    centre = roads[20]["geometry"]["coordinates"]
    assert centre[2] == [6490.2,7066.3]
    street = [*centre[2:-1], tests[-1]["gates"][0][1][0]]
    tests.append(dict(id="lane20",slug="luoyu",spine=street,storeys=0))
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
    code = Path(__file__).with_name("maipath.gd.in").read_text("utf8")
    widths = dict(zip(IDS, [[-4.76,7.46],[-5.988,6.04],[-7.24,7.18],[-4.07,7.15],
                           [-7.23,4.69],[-6.55,6.67],[-7.19,7.18],[-5.14,5.08]]))
    code = code[:code.index("# Original front slab")] + "func footing(door:Vector3,origin:Transform3D):\n\tvar widths:=" + json.dumps(widths) + "\n" + code[code.index("\tvar spec:Array="):]
    code = code.replace("var edge:=door+origin.basis.x", "var edge:=door+origin.basis.z*.06+origin.basis.x")
    (folder/"all.gd").write_bytes((base+"\n"+code).encode())


if __name__ == "__main__":
    main()
