"""Supply surveyed shoreline footpath starts for the 19 stilt-house checks.
Use the public pier polygon, including its three shore junctions. The result
is only a set of directions. Every step still requires the game collider.
"""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np
import shapely as sh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

def layers(name):
    ref="fcb84282:docs/design/world/codex/热带岛屿/地图/"+name+".geojson"
    data=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',ref]))
    return [(f['properties'],sh.geometry.shape(f['geometry'])) for f in data['features']]

def main(src,out):
    routes=json.loads((src/"routes.json").read_bytes())
    relevant=[r for r in routes if r['gates'] and (r['gates'][0][0][1]==1.6 or r['id'] in ["16694","2203","9753"])]
    piers=[g for p,g in layers('地块') if p['kind']=='pier']
    spine=piers[0]
    arms=piers[1:35]
    entries=[]
    for p,r in layers("道路"):
        if not r.intersects(spine):continue
        anchor=min([r.coords[0],r.coords[-1]],key=lambda pt:spine.distance(sh.Point(pt)))
        line=sh.LineString(r.coords if anchor==r.coords[0] else r.coords[::-1])
        entries.append((line.interpolate(6).coords[0],anchor))
    assert len(entries)==3
    xx,zz=np.mgrid[6927:7282:.4,15117:15400:.4]
    pavilion=next(geom for data,geom in layers('房子') if data['id']==2074)
    seats=[g for p,g in layers('小物件') if p['kind']=='bench' and g.distance(pavilion)<5]
    aisle=spine.buffer(-.48)-pavilion.buffer(.8)-sh.union_all([g.buffer(.89) for g in seats])
    points=np.argwhere(sh.contains_xy(aisle,xx,zz))
    xy=points*.4+[6927,15117]
    bins={tuple(p):i for i,p in enumerate(points)}
    pairs=[(i,bins[q]) for i,(x,z) in enumerate(points)
           for q in [(x+1,z),(x,z+1),(x+1,z-1),(x+1,z+1)] if q in bins]
    edges=np.array(pairs)
    weight=np.linalg.norm(xy[edges[:,0]]-xy[edges[:,1]],axis=1)
    net=coo_matrix((weight,edges.T),shape=(len(points),len(points))).tocsr()
    def nearest(pt):return int(np.argmin(np.linalg.norm(xy-pt,axis=1)))
    dist,prev=dijkstra(net,directed=False,indices=[nearest(a) for _,a in entries],return_predecessors=True)
    for r in relevant:
        g=r['gates'][0][0]
        if g[1]!=1.6:continue
        door=sh.Point(g[0],g[2])
        arm=min(arms,key=door.distance)
        join=arm.intersection(spine).centroid
        if join.is_empty:join=sh.shortest_line(arm,spine).centroid
        target=nearest(door.coords[0] if r['id']=='2074' else join.coords[0])
        start=int(dist[:,target].argmin())
        assert np.isfinite(dist[start,target])
        chain=[]
        while target>=0:
            chain.append(xy[target])
            target=prev[start,target]
        begin,anchor=entries[start]
        walk=sh.LineString([anchor,*reversed(chain)]).simplify(.25)
        assert spine.buffer(.01).covers(walk)
        r["pier"]=[list(x) for x in walk.segmentize(2.8).coords if sh.Point(x).distance(pavilion)>2.5]
        if start==0:r["pier"]=[[6966.37,15117.92,2.819],[6967.16,15121.53,1.55]]+[x for x in r["pier"] if sh.Point(x).distance(sh.Point(anchor))>=2.]
        if start==2:r["pier"]=[[7277.60,15294.,2.21],[7276.05,15294.47,2.21]]+[x for x in r["pier"] if sh.Point(x).distance(sh.Point(anchor))>=3.3]
        if r["id"]!="2074":r["pier"].append(list(arm.centroid.coords[0]))
        r['gates'][0][1]=[list(begin)]
        print(r['id'],start,round(walk.length),len(r["pier"]))
    out.mkdir(parents=True,exist_ok=True)
    (out/'routes.json').write_text(json.dumps(relevant),encoding="utf-8")

if __name__=='__main__':main(*map(Path,sys.argv[1:3]))
