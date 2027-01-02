"""Inspect the three additional towns. Uses the running game's survey output."""
from pathlib import Path
import math,sys,json
import numpy as np
import shapely as sh
import signal8_moves as T
import signal_moves as M

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent.parent/'round28/width'))
from inspect_width import R, streets, dist

R.w.REV = T.REV
site = T.design()
poses = json.loads(T.PLACES.read_bytes())["sites"]
out = Path(sys.argv[1])
rows = M.read(out)
layers = T.surfaces(out,rows)
db = R.w.Source()
guide = R.tactile(db,[])
R.RADIUS.pop('signal')
R.RADIUS.pop('walksig')
reach = {'小叶镇':.45,'枫林城':.65,'灯河港':.30}

# Clip each actual model at pedestrian height, including projecting buttons.
def envelope(label):
    src = T.fetch("共用/红绿灯/模型/"+label+".glb")
    n = int.from_bytes(src[12:16],"little")
    model = json.loads(src[20:20+n])
    data = src[28+n:]
    def read(i):
        a = model['accessors'][i]
        buf = model['bufferViews'][a['bufferView']]
        fmt = {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        size = {"VEC3":3,"SCALAR":1}[a["type"]]
        return np.frombuffer(data,dtype=fmt,count=size*a["count"],
                             offset=buf.get("byteOffset",0)+a.get("byteOffset",0))
    points = []
    for node in model["nodes"]:
        if "mesh" not in node:continue
        assert "matrix" not in node and "rotation" not in node
        for prim in model["meshes"][node["mesh"]]["primitives"]:
            v = read(prim["attributes"]["POSITION"]).reshape(-1,3)
            v = v*np.array(node.get('scale',[1,1,1]))+np.array(node.get('translation',[0,0,0]))
            points.append(v[v[:,1]<=2.1])
            f = v[read(prim["indices"]).reshape(-1,3)]
            for side in [-1,1]:
                other = np.roll(f,side,axis=1)
                mask = (f[:,:,1]<=2.1)&(other[:,:,1]>2.1)
                start = f[mask]
                d = other[mask]-start
                points.append(start+d*((2.1-start[:,1])/d[:,1])[:,None])
    return sh.get_coordinates(sh.MultiPoint(np.concatenate(points)[:,[0,2]]).convex_hull)

models = {r["款"]:envelope(r["款"]) for r in site.values()}
def points(i):
    yaw = site[i]["朝"]
    c,s = math.cos(yaw),math.sin(yaw)
    return models[site[i]["款"]]@np.array([[c,-s],[s,c]])


def plan(r,nearby):
    loc = np.array([r['x'],r['z']])
    n = np.array([r['nx'],r['nz']])
    lo,hi = r['a'],r['b']
    band = sh.LineString([loc+lo*n,loc+hi*n]).buffer(.25,cap_style='flat')
    vs = points(r['id'])@n
    gaps = [(lo,min(vs.min(),hi)),(max(vs.max(),lo),hi)]
    blocks = []
    for name,g in nearby:
        if not band.intersects(g):continue
        rr = (sh.get_coordinates(band.intersection(g))-loc)@n
        if not len(rr):continue
        a,b = rr.min(),rr.max()
        gaps=[v for u,w in gaps for v in ((u,min(w,a)),(max(u,b),w)) if v[1]>v[0]]
        blocks.append(name)
    return dict(free=max([0]+[b-a for a,b in gaps]),blocks="|".join(sorted(set(blocks))))

R.measure = plan
def surfaces(slug):
    roads = []
    marks = []
    for k,v,c in streets(slug):
        if k in ('Asphalt','OldPavers','Paving'):roads.append(v)
        if k=='Marking':
            sel = np.isin(c@[65536,256,1],[0xd6a450,0xd9a74c,0xe5ad49,0xf2c55b,0xf4cb67,0xc79248,0xdaaa66])
            if sel.any():marks.append(v[sel])
    floor = []
    for (zone,path,off,mat),v in rows.items():
        if zone!=slug or layers.get((zone,path,off))!='Sidewalk':continue
        if path.startswith("paving_"):
            if path in ["paving_W1.bin","paving_X3.bin","paving_X4.bin"]:
                c=np.fromfile(out/path,"<f4").reshape(-1,3,6)[:,0,3:]
                marks.append(v[(c[:,0]>.66)&(c[:,0]-c[:,2]>.39)&(c[:,1]-c[:,2]>.19)])
            continue
        floor.append(v)
    def index(vv):
        return sh.STRtree(sh.polygons(np.concatenate(vv)[:,:,[0,2]]))
    return index(roads),index(marks),index(floor),np.concatenate(floor)


def inspect(t,slug,routes):
    roads,pads,surface,verts=routes
    i=t['id']
    area=site[i]['地方']
    xy=np.array([t['x'],t['z']])
    loc=sh.Point(xy)
    shape=sh.MultiPoint(points(i)+xy).convex_hull
    ix=surface.query(loc,predicate="dwithin",distance=6.)
    tang=np.array([t['tx'],t['tz']])
    n=np.array([t['nx'],t['nz']])
    surf=R.sections([xy[0],0,xy[1]],tang,n,[('Sidewalk',verts[ix])],None)
    span=R.assess(surf,0,False)
    if not span:raise ValueError(("sidewalk",i))
    lo,hi=span[-2:]
    w=points(i)@n
    paved=max(w.min()-lo,hi-w.max())
    return dict(plan=round(float(t["free"]),5),paved=round(float(paved),5),
                clear=round(float(min(paved,t["free"])),5),blocks=t["blocks"],
                guide=round(dist(guide,shape),5),strip=round(dist(pads,shape),5),
                road=round(dist(roads,loc),5),required=reach[area])

result=[]
for area,slug in T.DISTRICTS.items():
    sites=[i for i,r in site.items()if r['地方']==area]
    routes=surfaces(slug)
    items=[]
    for i in sites:
        p=poses[i-1]
        assert p[3:]==[site[i]['朝'],site[i]['款']]
        for x,z in (site[i]['点'],p[:3:2]):
            items.append(dict(id=i,x=x,z=z,wall=0))
    R.survey(db,area+'/地图',items)
    for a,b in zip(items[::2],items[1::2]):
        i=a['id']
        v=inspect(a,slug,routes)
        u=inspect(b,slug,routes)
        row=dict(id=i,place=area,style=site[i]["款"],old_x=a['x'],old_z=a['z'],
                 x=b['x'],z=b['z'],height=poses[i-1][1],
                 move=round(math.dist(site[i]['点'],[b['x'],b['z']]),5))
        row.update({'old_'+k:t for k,t in v.items()})
        row.update(u)
        result.append(row)
db.close()
R.write(ROOT/'checks.csv',result)
assert len(result)==87
bad=[r for r in result if r["clear"]<1.5 or min(r['guide'],r['strip'])<=0 or r['road']<=r['required']]
print('checked',len(result),'failed',len(bad))
for r in bad:print(r)
assert not bad
