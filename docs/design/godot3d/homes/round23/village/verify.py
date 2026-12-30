"""Verify the two unchanged door records and the enclosed third yard."""
import csv
import gzip
import json
from pathlib import Path
from runpy import run_path
import shapely as sh

here = Path(__file__).resolve().parent
homes = here.parents[1]
validator = run_path(str(homes / 'round21/villages/verify.py'))
walk = validator["walk"]
walk.REV = "37e10e89"
db = walk.Source()


def item(kind, index):
    return db.read("风沙驿/地图/" + kind + ".geojson")["features"][index]


def solid(kind, index):
    return sh.geometry.shape(item(kind,index)["geometry"])


try:
    original = {(r['slug'], r['id']):r for r in json.loads(
        (homes/'round20/approach/input.json').read_bytes())}
    paths = gzip.decompress((here/'paths.jsonl.gz').read_bytes()).splitlines()
    routes = json.loads((here/'routes.json').read_bytes())
    assert [r['id'] for r in routes] == ['2012','7981']
    with (here/'walk.csv').open(encoding="utf8") as fp:
        for route,row,path in zip(routes,csv.DictReader(fp),paths,strict=True):
            key = route['slug'],route['id']
            validator["check_origin"](route,original[key],db)
            print(key, validator["check_trace"](route,row,json.loads(path)))
    a,b = [solid("房子",i) for i in (0,10)]
    c,d = [solid("线状物",i) for i in (14,20)]
    assert [item("房子",i)["properties"]["id"] for i in (0,10)] == [2003,11336]
    assert all(item("线状物",i)["properties"]["thick"] == .36 for i in (14,20))
    radius = .185
    boundaries = sh.union_all([part.buffer(radius+width/2) for part,width in
                               ((a,0),(b,0),(c,.36),(d,.36))])
    gate, = boundaries.interiors
    x,_,z,dx,dz,*_ = original["sandpost","2003"]["gates"][0][0]
    yard = sh.Polygon(gate)
    assert yard.contains(sh.Point(x-dz,z+dx))
    assert all(yard.disjoint(sh.geometry.shape(obj["geometry"])) for obj in
               db.read("风沙驿/地图/道路.geojson")["features"])
    print("2003 yard enclosed, m2", yard.area, "gaps", a.distance(b), c.distance(d)-.36)
finally:
    db.close()
