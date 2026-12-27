"""Measure the compiled shop and apron without relying on camera perspective."""
import json
import struct
import zlib
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate

ROOT = Path(__file__).resolve().parents[2] / "game/shell"


def geometry(asset, skip, wanted):
    meta = json.loads((ROOT / (asset + ".json")).read_bytes())
    with (ROOT / (asset + ".bin")).open("rb") as stream:
        def block(read=False):
            size, count = struct.unpack("<II", stream.read(8))
            if not read:
                stream.seek(count, 1)
                return
            raw = zlib.decompress(stream.read(count))
            assert len(raw) == size
            return np.frombuffer(raw, "<f4").reshape(-1, 3, 3).astype(float)
        for _ in range(skip):
            block()
        for key, _ in meta["groups"]:
            keep = key.startswith(wanted)
            pts = block(keep)
            block()
            block()
            if keep:
                yield key, pts


def check_spar():
    meta = json.loads((ROOT / "shops.json").read_bytes())
    (x, z, y), a = meta["sites"]["Shop12108"]
    basis = np.array([[np.cos(a), -np.sin(a), 0], [0, 0, 1], [np.sin(a), np.cos(a), 0]])
    shop = {key: (verts - [x, y, z]) @ basis
            for key, verts in geometry("shops", 1, "Shop12108")}
    roof = shop["Shop12108_reed"]
    body = shop["Shop12108_body"]
    flag = shop["Shop12108_flag"]
    # Exclude the ground-level sill and overhead eaves from the clear path.
    low = body.reshape(-1,3)
    occupied = low[(low[:,2] > .005) & (low[:,2] <= 2.1)]
    assert np.allclose([x,z],[5869.51,15894.96],rtol=0,atol=.001)
    assert occupied[:,1].max() <= 1.3
    print("Shop frontage projection",occupied[:,1].max())
    pole = body[(body[:, :, 0].max(axis=1) < -5.87) & (body[:, :, 2].max(axis=1) > 2.66)]
    gap = roof[:, :, 0].min() - pole[:, :, 0].max()
    # Bound all waves by their maximum displacement; local x can only
    # decrease in the flag shader. Include triangles below the high roof.
    low = flag[:, :, 2].min() - (.107 + .054 + .021)
    high_roof = roof[roof[:, :, 2].max(axis=1) >= low]
    # Clip long sloped faces at the lowest possible cloth elevation.
    profile = sh.polygons(high_roof[:, :, [0, 2]])
    clipped = sh.intersection(profile, sh.box(-12, low, 12, 20))
    clearance = sh.total_bounds(clipped)[0] - flag[:, :, 0].max()
    print("Pole / roof minimum horizontal gap %.3f m, moving cloth %.3f m" % (gap, clearance))
    assert gap > .12 and clearance > .3


def check_throats():
    faces = np.concatenate([v for _, v in geometry("island", 3, "Walk_")])[:, :, [0, 2]]
    lanes = np.concatenate([v for _, v in geometry("island", 3, "Lane_")])[:, :, [0, 2]]
    profiles = json.loads((ROOT / "street_links.json").read_bytes())["profiles"]
    from fleet_specs import specs
    meta=json.loads((ROOT / "island.json").read_bytes())
    cars=meta["cars"]
    parked={row[0]:row[3:5] for row in meta["parked"]}
    assert len(parked)==4
    for i, x, z, a, end, edge, _ in profiles:
        if i < 6:
            continue
        near = faces[np.linalg.norm(faces[:, 0] - (x, z), axis=1) < 9.]
        walk = sh.union_all(sh.polygons(near))
        def transform(poly):
            return rotate(translate(poly, -x, -z), -a, origin=(0, 0), use_radians=True)
        local = transform(walk)
        front=edge-.075
        # Compare the actual landward slab edge to its continuation on each side.
        def start(v):
            section=local.intersection(sh.LineString([(0,v),(end-.46,v)]))
            assert not section.is_empty
            return section.bounds[0]
        left,right=start(-2.2),start(2.2)
        assert front<=min(left,right)+.01
        # At a skew driveway the street can enter the check rectangle on
        # one side first. Check to the rendered curved edge on every section.
        nearby=lanes[np.linalg.norm(lanes[:,0]-(x,z),axis=1)<9.]
        street=transform(sh.union_all(sh.polygons(nearby)))
        sweep=sh.box(front+.003,-1.45,end-.46,1.45)
        assert sh.box(front+.003,-1.45,front+1.5,1.45).disjoint(street)
        missing = sweep.difference(street).difference(local).area
        assert missing < .0001,(i,missing)
        bricks=np.concatenate([v for key,v in geometry("island",3,"Setts"+str(i))])
        apron=transform(sh.convex_hull(sh.multipoints(bricks[:,:,[0,2]].reshape(-1,2))))
        assert apron.bounds[2]<=front+.002 and apron.bounds[0]<front-4.96
        print("B%d width %.2f m, unpaved %.6f m2"%(i-5,end-front,missing),end=" ")
        if i in parked:
            name,u,_,v,yaw,_=next(car for car in cars if np.linalg.norm(np.array([car[1],car[3]])-parked[i])<.01)
            l,w=specs[name][:2]
            body=transform(translate(rotate(sh.box(-l/2,-w/2,l/2,w/2),yaw,(0,0),use_radians=True),u,v))
            assert apron.covers(body) and body.distance(local)>.4
            print(name,"clear of walk %.2f m"%body.distance(local))
        else:
            print("vacant")


if __name__ == "__main__":
    check_spar()
    check_throats()
