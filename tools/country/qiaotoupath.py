"""Build #740 first-street walk inputs. Run from the repository root.

python -B tools/country/qiaotoupath.py <qa_dir> --rev f26bba94
godot --headless --fixed-fps 60 --path game --script <qa_dir>/all.gd -- <qa_dir>
Retains through_walk.gd's real strides and return test. No map or game writes.
"""
import argparse
import json
from pathlib import Path
import sys
import through_walk as tw
from maipath import targets

IDS = [str(i) for i in range(11735, 11745)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--rev", default="f26bba94")
    opt = p.parse_args()
    tw.REV = opt.rev
    folder = opt.folder
    sys.argv = ["through_walk", str(folder), "qiaotou", "--only", *IDS]
    tw.main()
    dest = folder/"routes.json"
    tests = json.loads(dest.read_bytes())
    assert sorted(h["id"] for h in tests) == IDS
    src = tw.Source()
    plans = src.designs("桥头村")
    files = {plans[uid][4] for uid in IDS}
    homes = {}
    for file in files:
        data = src.read(file)
        for h in data.values() if isinstance(data,dict) else data:
            if isinstance(h,dict) and str(h.get("编号")) in IDS:
                homes[str(h["编号"])] = h
    roads = src.read("桥头村/地图/道路.geojson")["features"]
    src.close()
    for h in tests:
        room = homes[h["id"]]
        assert h["storeys"] == len(room["里面"]) == len(room["层"])
        h["survey"] = []
        for layout, storey in zip(room["里面"], room["层"]):
            for name, box, points in targets({"里面":[layout]}):
                h["survey"].append([name,box,points,storey["层"],storey["地板高"]])
        if h["id"] == "11738":
            h["waypoints"] = [
                [7657.63776, 86.85, 4871.87213],
                [7659.1522, 86.79, 4870.94079],
                [7660.28272, 86.77, 4869.91883],
                [7661.93445, 86.72, 4868.1499],
                [7662.84466, 86.18, 4869.02118],
                [7665.15321, 86.22, 4871.09255],
            ]
        if h["id"] == "11739":
            h["waypoints"] = [
                [7640.61239, 88.1, 4855.95831],
                [7642.37103, 87.98, 4854.51884],
            ]
        if h["id"] == "11740":
            h["waypoints"] = [
                [7684.40002, 84.78, 4942.22767],
                [7683.1318, 84.7, 4942.0443],
                [7681.79672, 84.73, 4942.13575],
                [7682.15473, 84.64, 4947.86714],
                [7681.36118, 84.65, 4947.86548],
                [7680.83414, 84.99, 4947.8093],
                [7680.33696, 85.33, 4947.75602],
            ]
        if h["id"] == "11741":
            h["waypoints"] = [
                [7685.32611, 84.45, 4933.40252],
                [7683.68797, 84.56, 4932.81686],
                [7680.958, 84.64, 4932.80042],
                [7680.22788, 84.54, 4931.53593],
                [7679.06718, 84.48, 4927.59318],
            ]
    centre = roads[21]["geometry"]["coordinates"]
    assert centre[2] == [7688.4,4939.8]
    gates = {h["id"]:h["gates"][0][1][0] for h in tests}
    street = [gates["11740"], *centre[2:-2], gates["11739"]]
    tests.append(dict(id="lane21",slug="qiaotou",spine=street,storeys=0))
    dest.write_bytes((json.dumps(tests,ensure_ascii=False,indent=1)+"\n").encode())
    # Keep all through-walk cases intact and add isolated measurement hooks.
    base = Path(tw.__file__).with_suffix(".gd").read_text("utf8")
    for anchor, extra in [
            ("var origin:Transform3D=house.global_transform", "\n\tfooting(door,origin)"),
            ("func visit():", "\n\tif subject.has(\"spine\"):return await lane()"),
            ('\tvisits.append(trace.size()-1)\n\t# Follow the clear',
             None)]:
        if not extra:
            check='\tif not await tour(origin,1):return false\n'
            check2='\t\tif not await tour(origin,floor_index+1):return false\n'
            assert anchor in base and '\t\tvisits.append(trace.size()-1)\n\tstage="return"' in base
            base=base.replace(anchor,check+anchor)
            base=base.replace('\t\tvisits.append(trace.size()-1)\n\tstage="return"',check2+'\t\tvisits.append(trace.size()-1)\n\tstage="return"')
            continue
        assert base.count(anchor)==1
        base = base.replace(anchor, anchor+extra)
    code = Path(__file__).with_name("maipath.gd.in").read_text("utf8")
    code=code.replace('func tour(frame:Transform3D):','func tour(frame:Transform3D,level:int):')
    code=code.replace('subject.id+".csv"),FileAccess.WRITE)','subject.id+"_"+str(level)+".csv"),FileAccess.WRITE)',1)
    code=code.replace('serial+=1','serial+=1\n\t\tif int(area[3])!=level:continue')
    code=code.replace('frame*Vector3(via[0],0.,-via[1])','frame*Vector3(via[0],area[4],-via[1])')
    widths = dict(zip(IDS, [[-5.37,5.35],[-6.14,6.18],[-5.81,6.01],[-6.41,6.41],
                           [-5.46,5.66],[-5.289,5.42],[-7.419,6.18],[-5.668,5.66],
                           [-5.986,5.18],[-5.81,5.91]]))
    code = code[:code.index("# Original front slab")] + "func footing(door:Vector3,origin:Transform3D):\n\tvar widths:=" + json.dumps(widths) + "\n" + code[code.index("\tvar spec:Array="):]
    code = code.replace("var edge:=door+origin.basis.x", "var edge:=door+origin.basis.z*.06+origin.basis.x")
    (folder/"all.gd").write_bytes((base+"\n"+code).encode())


if __name__ == "__main__":
    main()
