"""Pack the 97 countryside surveys straight into spatial Godot MultiMesh pages."""
import argparse
import csv
import hashlib
import io
import tempfile
import json
import zlib
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'game/terrain/forest97'
REPORT = ROOT / 'docs/design/godot3d/homes/forest97'
# Match the same species used in tools/town/reg_grove.py. Separate the two
# autumn tints even though they share bark and branch geometry.
SPECIES = {
    "阔叶树": ("round",7.65,3.04), "针叶树": ("pine",8.28,3.04),
    "精灵森林的大树": ("ancient",20.6,6.45), "疏林的树（黄绿）": ("lime",9.23,3.42),
    "橙黄秋叶树": ("orange_t",6.94,2.91), "樱花树": ("sakura",6.08,2.86),
    "白桦": ("birch",8.75,2.49), "红枫树": ("redmaple",5.92,2.51),
    "橙红枫树": ("orange_t",6.94,2.91), "椰子树": ("palm",9.4,3.14),
    "银杏（黄）": ("ginkgo",8.76,3.37), "竹丛": ("bamboo_t",5.37,1.44),
    "伞形树（绿）": ("acacia",4.3,2.94),
}
SPAN = 144
STRIDE = 256


def write_csv(name, rows):
    with (REPORT / name).open("w", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)


def read(path):
    return json.loads(path.read_bytes())


def lines(paths):
    parts = []
    for path in paths:
        p = np.asarray(path,float)[:,:2]
        parts.extend(np.stack((p[:-1],p[1:]),axis=1))
    return sh.STRtree(sh.linestrings(np.array(parts)))


def elevation(grid, x, y):
    u = np.clip(x/6-.5,0,grid.shape[1]-1.001)
    v = np.clip(y/6-.5,0,grid.shape[0]-1.001)
    a,b = u.astype(int),v.astype(int)
    u -= a
    v -= b
    return ((grid[b,a]*(1-u)+grid[b,a+1]*u)*(1-v)
            +(grid[b+1,a]*(1-u)+grid[b+1,a+1]*u)*v)


def margin(tree, x, y):
    points = sh.points(x,y)
    nearby = np.unique(tree.query(points,predicate="dwithin",distance=16)[0])
    d = np.full(len(points),16.)
    if len(nearby):
        p = points[nearby]
        d[nearby] = sh.distance(p, tree.geometries[tree.nearest(p)])
    return d


def keep_clear(global_dir, x, y, r):
    survey = [f["geometry"]["coordinates"] for f in read(global_dir/"铁路.geojson")["features"]]
    fitted = [f["线形"] for f in read(global_dir/"铁路高度.json")["铁路分段"]]
    rail = lines(survey+fitted)
    power = lines([f["线"] for f in read(global_dir/"电力.json")["高压线"]])
    snow = read(global_dir/"失传的魔法.json")["地方"][0]
    cx,cy = snow["大概在"]
    radius = snow["风雪的大小"]/2
    # Reserve an extra 20 cm for foliage motion and the curved rail.
    blank = np.hypot(x-cx,y-cy) <= radius+r+.2
    rail_hit = margin(rail,x,y) < r+4.2
    wire_hit = margin(power,x,y) < r+1.2
    ids = np.where((rail_hit | wire_hit) & ~blank)[0]
    # Take a perpendicular step away from the closest segment. For junctions,
    # retry against the closest *remaining* segment before searching sideways.
    for _ in range(4):
        for tree,offset in [(rail,4.22),(power,1.22)]:
            p = sh.points(x[ids],y[ids])
            near = tree.geometries[tree.nearest(p)]
            dist = sh.distance(p,near)
            which = np.where(dist < r[ids]+offset-.001)[0]
            if not len(which):
                continue
            line = sh.shortest_line(near[which],p[which])
            vec = sh.get_coordinates(line).reshape(-1,2,2)
            vec = vec[:,1]-vec[:,0]
            i = ids[which]
            factor = (r[i]+offset-dist[which])/np.maximum(dist[which],1e-8)
            x[i] += vec[:,0]*factor
            y[i] += vec[:,1]*factor
    miss = ((margin(rail,x[ids],y[ids]) < r[ids]+4.2) |
            (margin(power,x[ids],y[ids]) < r[ids]+1.2))
    lots = [sh.geometry.shape(f["geometry"]) for layer in ["路面","房子"]
            for file in sorted((global_dir.parent/"格子").glob(f"*/{layer}.geojson"))
            for f in read(file)["features"]]
    lots = sh.STRtree(lots)
    def obstacle(a,b):
        hit = np.zeros(len(a),bool)
        hit[lots.query(sh.points(a,b),predicate="dwithin",distance=.75)[0]] = True
        return hit
    miss |= obstacle(x[ids],y[ids])
    for i in ids[miss]:
        a = np.arange(96)*np.pi/48
        d = np.arange(.1,30,.1)[:,None]
        xx,yy = (x[i]+np.cos(a)*d).ravel(),(y[i]+np.sin(a)*d).ravel()
        valid = ((margin(rail,xx,yy) >= r[i]+4.21) & (margin(power,xx,yy) >= r[i]+1.21))
        valid &= ~obstacle(xx,yy)
        j = np.flatnonzero(valid)[0]
        x[i],y[i] = xx[j],yy[j]
    assert (margin(rail,x[ids],y[ids]) >= r[ids]+4.2).all()
    assert (margin(power,x[ids],y[ids]) >= r[ids]+1.2).all()
    assert np.all(np.hypot(x[~blank]-cx,y[~blank]-cy)>radius+r[~blank]+.19)
    assert not obstacle(x[ids],y[ids]).any()
    open_soil = np.ones(len(x),bool)
    open_soil[lots.query(sh.points(x,y),predicate="dwithin",distance=r+.25)[0]] = False
    return blank,rail_hit,wire_hit,open_soil


def grade_delta(x,y):
    # Match surface.py's 1 m road cuts, rail beds and embankments on top
    # of the 6 m bilinear terrain. Split on atlas boundaries, not forest pages.
    atlas = ROOT/"game/terrain/atlas"
    manifest = read(atlas/"manifest.json")
    dx,dy = x-3,y-3
    ids = (dx//768).astype(int)+256*(dy//768).astype(int)
    order = np.argsort(ids)
    pages,starts,counts = np.unique(ids[order],return_index=True,return_counts=True)
    changes = np.zeros_like(x)
    for k,start,count in zip(pages,starts,counts):
        i,j = k%256,k//256
        name = f"{i}_{j}.bin"
        if name not in manifest["pages"]:
            continue
        with (atlas/name).open("rb") as stream:
            size,length = np.frombuffer(stream.read(8),"<u4")
            block = zlib.decompress(stream.read(int(length)))
            assert len(block)==size
            delta = np.frombuffer(block,"<f4").reshape(769,769)
        p = order[start:start+count]
        changes[p] = elevation(delta,(dx[p]-i*768)*6+3,(dy[p]-j*768)*6+3)
    return changes


def buffer(x,y,z,r,species):
    # Seed from the final stem coordinates, never tile order.
    key = np.rint(x*100).astype("u8")*10000019+np.rint(y*100).astype("u8")

    def mix(salt):
        v = (key+salt)*0x9e3779b97f4a7c15
        v = (v^(v>>30))*0xbf58476d1ce4e5b9
        v = (v^(v>>27))*0x94d049bb133111eb
        return (v>>32)/4294967296.

    angles = mix(1)*np.pi*2
    co,si = r*np.cos(angles),r*np.sin(angles)
    sizes = np.array([(h-1.8)/w for _,h,w in SPECIES.values()])
    height = (1.8+sizes[species]*r)*(.83+.34*mix(2))
    matrix = np.zeros((len(x),16),dtype="<f4")
    matrix[:,0],matrix[:,2],matrix[:,3] = co,si,x
    matrix[:,5],matrix[:,7] = height,z
    matrix[:,8],matrix[:,10],matrix[:,11] = -si,co,y
    tint = .89+.11*mix(3)
    warm = mix(4)*.08
    matrix[:,12] = tint-.08+warm
    matrix[:,13] = tint*np.where(species==8,.69,1.)
    matrix[:,14] = tint-warm
    matrix[:,15] = 1.
    return matrix


def publish(path,payload):
    # Never truncate streamed buffers. A reader which already has the old
    # file open can finish, and identical atlas reruns leave it untouched.
    if path.exists() and path.read_bytes()==payload:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(payload)
    temp = Path(f.name)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def pack(x,y,z,r,species,grass):
    cell = (x//SPAN).astype(int)+STRIDE*(y//SPAN).astype(int)
    order = np.lexsort((~grass,species,cell))
    data = buffer(x,y,z,r,species)[order]
    pages,starts,counts = np.unique(cell[order],return_index=True,return_counts=True)
    kinds = species[order]
    rooted = grass[order]
    index = {"span":SPAN,"stride":STRIDE,"species":[v[0] for v in SPECIES.values()],
             "count":len(data),"pages":[]}
    checked = 0
    with io.BytesIO() as stream:
        for key,start,count in zip(pages.tolist(), starts.tolist(), counts.tolist()):
            raw = data[start:start+count].tobytes()
            page = zlib.compress(raw,3)
            assert zlib.decompress(page)==raw
            s,n = np.unique(kinds[start:start+count],return_counts=True)
            counts_grass = np.add.reduceat(rooted[start:start+count],np.r_[0,np.cumsum(n)[:-1]])
            groups = list(zip(s.tolist(),n.tolist(),counts_grass.tolist()))
            checked += sum(size for _,size,_ in groups)
            index["pages"].append([key,stream.tell(),len(page),len(raw),groups])
            stream.write(page)
        assert checked==len(data)
        publish(OUT/"canopy.bin",stream.getvalue())
    publish(OUT/"index.json",json.dumps(index,separators=(",",":")).encode())
    return len(pages)


def bake(folder):
    OUT.mkdir(exist_ok=True,parents=True)
    REPORT.mkdir(exist_ok=True,parents=True)
    meta = read(folder/"格子.json")["格子"]
    global_dir = folder/"全图"
    rows,grid,blocks = [],[],[]
    for tile in sorted(meta,key=lambda t:meta[t]["次序"]):
        path = folder/"格子"/tile/"野树.csv"
        start = len(rows)
        if path.exists():
            with path.open(encoding="utf-8-sig") as f:
                rows.extend(list(csv.reader(f))[1:])
        assert len(rows)-start==meta[tile]["野树"],tile
        grid.extend([tile]*(len(rows)-start))
        blocks.append((tile,slice(start,len(rows))))
    ox,oy,name,r,oz = np.asarray(rows).T
    ox,oy,r,oz = (t.astype(float) for t in (ox,oy,r,oz))
    x,y = ox.copy(),oy.copy()
    names = list(SPECIES)
    species = np.array([names.index(n) for n in name])
    blank,rail,wire,grass = keep_clear(global_dir,x,y,r)
    moved = (rail|wire) & ~blank
    height = np.asarray(Image.open(global_dir/"高度图_16位.png"),float)/50-200
    z = elevation(height,x,y)
    correction = grade_delta(x,y)
    z += correction
    water = np.asarray(Image.open(global_dir/"水面高度图_16位.png"),float)/50-200
    assert np.all(elevation(water,x[~blank],y[~blank]) < z[~blank])
    # Suppress understory on cliffs, grading work, low tidal margins, snow
    # and the reserved settlement interior. Keep bough reach clear of the road.
    gy,gx = np.gradient(height,6.)
    slope = np.hypot(elevation(gx,x,y),elevation(gy,x,y))
    grass &= (slope<.66) & (abs(correction)<.01) & (z>1.45) & (z<380.) & ~blank
    pages = pack(x[~blank],y[~blank],z[~blank],r[~blank],species[~blank],grass[~blank])
    changes = [["格","树种","原x","原y","现x","现y","树冠半径","海拔","原因"]]
    for i in np.where(blank|moved)[0]:
        reason = "忘归谷留空" if blank[i] else "、".join(
            n for n,f in [("铁路",rail[i]),("高压线",wire[i])] if f)
        changes.append([grid[i],name[i],ox[i],oy[i],"" if blank[i] else round(x[i],3),
                        "" if blank[i] else round(y[i],3),r[i],"" if blank[i] else round(z[i],3),reason])
    write_csv("clearance.csv",changes)
    write_csv("grids.csv",[["次序","格","原表","留空","侧移","实放","树根高度最大校正m"]]+[
        [meta[k]["次序"],k,meta[k]["野树"],int(blank[s].sum()),int(moved[s].sum()),
         int((~blank[s]).sum()),round(abs(z[s]-oz[s]).max(initial=0.),3)] for k,s in blocks])
    write_csv("species.csv",[["树种","原表","实放","留空"]]+[
        [n,int((species==i).sum()),int(((species==i)&~blank).sum()),int(((species==i)&blank).sum())]
        for i,n in enumerate(names)])
    stats = dict(understory=int(grass.sum()),cells=len(meta),survey=len(rows),trees=int((~blank).sum()),pages=pages,
                 adjusted_to_atlas=int(((np.abs(correction)>.01)&~blank).sum()),
                 species=len(names),skipped=int(blank.sum()),moved=int(moved.sum()),
                 rail=int((rail&~blank).sum()),power=int((wire&~blank).sum()),
                 largest_move=round(float(np.hypot(x-ox,y-oy).max()),3),
                 canopy_sha256=hashlib.sha256((OUT/"canopy.bin").read_bytes()).hexdigest())
    print(stats)
    (REPORT/"counts.json").write_bytes((json.dumps(stats,indent=2)+"\n").encode())


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder",type=Path,help="PR #740 城外 directory")
    bake(parser.parse_args().folder)
