"""Survey the eight approved city plans in the original map coordinate system."""
from pathlib import Path
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
DESIGN = Path(os.environ["DESIGN"])
OUT = Path(os.environ["CAFE_OUT"])
TOWN = ROOT / "game/town"
DOCS = ROOT / "docs/design/godot3d/cityqa"
PLACES = {"viaduct":"长桥镇", "coast":"海边小镇", "oldcity":"旧城区", "maple":"枫林城", "cloud":"云端城市","oasis":"沙漠绿洲","leaf":"小叶镇","cherry":"樱花小镇"}

SELECTED = {
    "oldcity": ["3372Aerial","3372Street","3372Inside21","8909Inside10","5474Street","3386Stairs"],
    "coast": ["19222Aerial","19222Street","19222Inside11","3029Inside20","3145Street","3052Stairs"],
    "maple": ["5881Aerial","5881Street","5881Inside10","18580Inside20","10060Dusk"],
    "viaduct": ["4604Aerial","4604Street","4604Inside10","4595Inside21","410中Street","410中Inside11"],
    "cloud": ["25Aerial","8313Dusk","2224Inside11","17Inside10","2633Lane","4788Stairs"],
    "oasis": ["107Aerial","101Street","9453Inside10","3544Inside11","107Inside10"],
    "leaf": ["485Aerial","485Street","485Inside11","447Inside20","411Dusk","13308Hall","1929Freight1"],
    "cherry": ["8423Aerial","2658Street","2658Inside10","8423Inside21","5069Dusk"],
}

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def plans(slug):
    source = DESIGN / PLACES[slug] / "房子设计" / "房子"
    designs = {}
    height = {k:a for k,a,*rest in read(source.parent.parent / "地图/房子高度.json")["房子"]}
    for file in [*sorted(source.glob("*.json")), *source.parent.glob("大房子.json"),
                 *(source.parent / "公共房子").glob("*.json")]:
        raw = read(file)
        for h in (raw.values() if isinstance(raw, dict) else raw):
            k = h["编号"]
            h["qa"] = str(k)
            if slug == "viaduct" and k == 410:
                h["qa"] += h["名字"].split("（")[1][0].replace("大","中")
            h["位置"]["一楼地板海拔"] = height[k if k in height else k//100]
            designs[h["qa"]] = h
    return list(designs.values())


def world(plan, u, v, h):
    loc = plan["位置"]
    x, y = loc["门面正中"]
    a, b = loc["往右"]
    c, d = loc["往屋里"]
    return [round(x + a*u + c*v, 3), round(loc["一楼地板海拔"] + h, 3), round(y + b*u + d*v, 3)]


def cameras(slug):
    folder = OUT / slug
    folder.mkdir(parents=True, exist_ok=True)
    refs = {p.stem for p in (DESIGN / PLACES[slug] / "房子设计/图").glob("*.jpg")}
    shots = {}
    for p in plans(slug):
        if p["编号"] in (3386,4788,3052):
            offset = p.get("大门") if slug=="cloud" else p["外观"]["门"][0]["中"]
            z = {3386:6.72,4788:6.03,3052:5.75}[p["编号"]]
            code = p["qa"]
            shots[code+"Stairs"] = [world(p,offset-4,-4,z+4),world(p,offset-2,-1,z-.7),65]
            shots[code+"Top"] = [world(p,offset-2,-2,z+9),world(p,offset-2,-1,z-.4),57]
            shots[code+"Door"] = [world(p,offset,-1.9,1.55),world(p,offset,-.1,1.35),73]
            shots[code+"Approach"] = [world(p,offset+2,-6,z+1.64),world(p,offset-1,-1,z-.27),62]
        if p["编号"]==1929:
            shots["1929Freight1"] = [world(p,-22,26,3),world(p,0,7,2),60]
        if p["编号"]==13308:
            shots["13308Hall"] = [world(p,-3.1,3.5,6.65),world(p,.5,23,6.52),63]
            shots["13308Tracks"] = [world(p,-25,24,1.7),world(p,0,21,6),58]
            shots["13308Overview"] = [world(p,-35,-23,24),world(p,0,21,3),49]
        if str(p["街"]) + str(p["门牌"]) + "号" not in refs and p["名字"] not in refs and p["qa"] not in ("9453","3539","3544","101","107","410中","2407","13332","411"):
            continue
        code = p["qa"]
        storeys = p["层数"]
        shots[code + "Aerial"] = [world(p,-38,-61,51), world(p,0,3,3), 50]
        shots[code + "Street"] = [world(p,-6,-7,1.68), world(p,2,0, min(4.7,storeys*1.45)), 64]
        shots[code + "Lane"] = [world(p,7,-4,1.61), world(p,-6,-1,2.56), 58]
        shots[code + "Dusk"] = [world(p,5,-9,2.1), world(p,-2,0,min(4.3,storeys*1.35)), 61]
        for i in sorted({0, min(1, storeys-1)}):
            floor = p["里面"][i]
            height = floor["底"] if "底" in floor else p["外观"]["层"][i]["底"]
            def bounds(room):
                if "范围" in room:
                    return room["范围"]
                xs,ys = zip(*room["边"])
                return min(xs),min(ys),max(xs),max(ys)
            rooms = sorted(floor["房间"], key=lambda r: len(r["家具"]), reverse=True)
            if not rooms:
                continue
            a,b,x,y = bounds(rooms[0])
            for mark,side in enumerate([1,-1]):
                u = (a+x)*.5 - side*(x-a)*.32
                v = (b+y)*.5 - side*(y-b)*.32
                shots[code + f"Inside{i+1}{mark}"] = [world(p,u,v,height+1.56),
                    world(p, a+x-u, b+y-v, height+.84),70]
        if code == "410中":
            # The symmetrical room diagonal terminates underneath the west staircase.
            shots[code+"Inside11"] = [world(p,-6,14,1.58), world(p,3,2,2.90),67]
    (folder / "shots.json").write_text(json.dumps(shots, indent=1),encoding="utf8")
    (folder / "final.json").write_text(json.dumps({k: shots[k] for k in SELECTED[slug]}),encoding="utf8")
    print(slug, len(shots),flush=True)


if __name__ == "__main__":
    for slug in sys.argv[1:] or PLACES:
        cameras(slug)
