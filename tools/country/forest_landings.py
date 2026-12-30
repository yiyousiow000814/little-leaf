"""Back the measured 20 mm seams in small tree-house landings with dark timber.
The cap, tread heights, rim, survey cutouts and existing planks remain intact.
"""
import csv
import json
import subprocess
from pathlib import Path

import numpy as np
import shapely as sh

from forest_wells import SPEC, REPORT, meshes, PLACES, encode

def timber(poly,level):
    # Keep the backing 12 mm recessed within the original 100 mm boards,
    # leave a 15 mm perimeter, and triangulate around all open wells.
    poly=sh.set_precision(poly.buffer(-.015,join_style="mitre"),.001)
    out=[]
    def add(xyz):
        xyz=np.asarray(xyz,dtype="<f4")
        n=-np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
        length=np.linalg.norm(n)
        if length<1.e-8:return
        face=np.empty((3,10),dtype="<f4")
        face[:,:3]=xyz
        face[:,3:6]=n/length
        face[:,6:]=[.345,.242,.167,1.]
        out.append(face)
    top=level-.012
    bottom=level-.083
    for tri in sh.constrained_delaunay_triangles(poly).geoms:
        rim=sh.orient_polygons(tri).exterior.coords[:3]
        add([(a,top,b) for a,b in rim])
        add([(a,bottom,b) for a,b in rim[::-1]])
    for piece in sh.get_parts(sh.orient_polygons(poly)):
        for ring in [piece.exterior,*piece.interiors]:
            for (x,z),(u,v) in zip(ring.coords,ring.coords[1:]):
                a,b,c,d=(x,top,z),(u,top,v),(u,bottom,v),(x,bottom,z)
                add([a,b,c])
                add([a,c,d])
    return out

def main():
    houses={h['编号']:h for h in json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",SPEC]))
            if "在" in h["里面"][-1] and h["编号"] in (121,125,128,129,132,134,136,138,143)}
    report=[]
    edits={}
    for key,h in houses.items():
        parts=[(addr,t) for owner,mat,addr,t in meshes("sylvan",{key},{"Timber"})]
        p=h['位置']
        axes=np.array([p['往右'],p['往屋里']])
        def world(local):return np.array(local)@axes+p["门面正中"]
        ext=h["外观"]
        d=ext["平台"]
        targets=[(sh.LineString(world(r["中线"])).buffer(.58,cap_style=2).buffer(.05),r["高"],
                 sh.LineString(world(r["中线"]))) for r in ext["外面的楼梯"]["平台"]]
        deck=sh.Polygon(world(d["边"]),[world(r) for r in d['洞']]).buffer(0)
        targets.append((deck,d["高"],deck.buffer(-.12)))
        for poly,z,test in targets:
            alt=p["一楼地板海拔"]+z
            faces={}
            for addr,t in parts:
                idx=(np.abs(t[:,:,1]-alt).max(1)<.001)&(t[:,0,4]>.99)
                faces[addr]=sh.polygons(t[idx][:,:,[0,2]])
            addr=max(faces,key=lambda addr:len(faces[addr]))
            actual=sh.union_all(sh.make_valid(np.concatenate(list(faces.values()))))
            gap=test.difference(actual)
            measure=gap.area if z==d["高"] else gap.length
            coverage=actual.intersection(poly).area/poly.area
            assert .72<coverage<1.001,(key,z,coverage)
            if measure<.005:continue
            insert=timber(poly,alt)
            if not addr in edits:edits[addr]=[]
            edits[addr].extend(insert)
            report.append([key,z,"m²" if z==d["高"] else "m",round(measure,4),
                           round(coverage,4),len(insert),round(poly.centroid.x,3),round(poly.centroid.y,3)])
    target=PLACES/"sylvan_landings.bin"
    tmp=target.with_suffix(".part")
    tmp.write_bytes(encode([],{addr:([],[(-1,np.array(data,dtype='<f4'))]) for addr,data in edits.items()}))
    tmp.replace(target)
    with (REPORT/"landings.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["id","storey_height","unit","gap_before","coverage","triangles","x","z"])
        writer.writerows(report)
    print(len(houses),len(report),target.stat().st_size)
if __name__=="__main__":main()
