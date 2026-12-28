"""Keep the existing street, lot and road meshes. Recess only terrain vertices
supporting first-floor triangles inside the designed settlement archives.
The active district's map heights supersede earlier floor plans.
"""
import json
import numpy as np
import shapely as sh
from shapely.affinity import affine_transform


def footprint(plan):
    # A floor is sampled up to the inside wall. Cloud wings have distinct local
    # outlines. Never carve the corner of the bounding box of a round tower.
    if "范围组" in plan["外观"].get("层",[{}])[0]:
        main = sh.union_all([sh.box(*r) for r in plan["外观"]["层"][0]["范围组"]]).buffer(-.35)
        parts = []
    elif "里面的边" in plan["里面"][0]:
        main = sh.Polygon(plan["里面"][0]["里面的边"]).buffer(.044)
        parts = [sh.Polygon(piece["外边"]).buffer(-.35) for piece in plan["旁屋"]]
    else:
        w = plan["宽"]*.5
        main = sh.box(-w,.0,w,plan["深"]).buffer(-.35)
        parts = [sh.box(*piece["范围"]).buffer(-.35)
                 for piece in plan["旁边的块"] if not piece["太窄只做外形"]]
    p = plan["位置"]
    x, y = p["门面正中"]
    a, b = p["往右"]
    c, d = p["往屋里"]
    return affine_transform(sh.union_all([main, *parts]), [a,c,b,d,x,y])


def cut(plans, bed, ox, oy):
    # A terrain vertex affects the six triangles touching it, up to one cell
    # away. Test the actual hexagonal support rather than padding each lot
    # with an arbitrary circle that could cut into a neighbour.
    changes = {}
    for h in plans:
        p = h["位置"]
        cap = p["一楼地板海拔"] - .035
        poly = footprint(h)
        l,t,r,b = poly.bounds
        i0, i1 = max(0,int(l-ox)), min(bed.shape[1], int(r-ox)+2)
        j0, j1 = max(0,int(t-oy)), min(bed.shape[0], int(b-oy)+2)
        patch = bed[j0:j1,i0:i1]
        y,x = np.nonzero(patch>cap+.0001)
        if not len(y):
            continue
        vx,vy = x+i0+ox,y+j0+oy
        dx = np.array([1,1,0,-1,-1,0])
        dy = np.array([-1,0,1,1,0,-1])
        support = sh.polygons(np.stack((vx[:,None]+dx,vy[:,None]+dy),axis=-1))
        hit = sh.intersects(poly,support)
        if hit.any():
            a, b = y[hit], x[hit]
            changes[h["编号"]] = [len(a), round(float(patch[a,b].max()-cap), 3)]
            patch[a,b] = cap
    return changes


def fit(place, topo):
    archive = place/"房子设计"
    files = sorted((archive/"房子").glob("*.json"))
    if not files:
        return
    designs = {}
    levels = {r[0]:r[1] for r in json.loads((place/"地图/房子高度.json").read_bytes())["房子"]}
    for f in [*files,archive/"大房子.json",archive/"公共房子/公共房子.json"]:
        if not f.exists():
            continue
        contents = json.loads(f.read_bytes())
        for h in (contents.values() if isinstance(contents,dict) else contents):
            k = h["编号"]
            h["位置"]["一楼地板海拔"] = levels[k if k in levels else k//100]
            designs[(k,h["名字"] if k==410 else None)] = h
    plans = list(designs.values())
    original = topo._bed.copy()
    if place.name != "长桥镇":
        _landings(plans,topo)
    changes = cut(plans, topo._bed, *topo.bounds[:2])
    if place.name in ("旧城区","海边小镇","云端城市"):
        import entrance_steps
        entrance_steps.cut(place,topo)
        void = sh.union_all(entrance_steps.masks(place))
        topo.paves = [(p, g.difference(void) if g.intersects(void) else g) for p,g in topo.paves]
    # Preserve the independent road deck and pavement above the bare DEM.
    changed = (original!=topo._bed) & (original==topo._surface)
    topo._surface[changed] = topo._bed[changed]
    print("recessed building pads",len(changes),flush=True)

def walkways(place,topo):
    import walkable
    if not hasattr(topo,"plots"):
        topo.plots = list(topo._rows("地块"))
    if not hasattr(topo,"sea"):
        topo.sea = sh.Polygon()
    walkable.fit(place,topo)


def _landings(plans,t):
    # Reserve the public paving and the rail and water decks. Flatten the dirt
    # beneath the step only where a private frontage is actually available.
    gates = {p["id"]: p["door"] for p,g in t._rows("房子") if p.get("door")}
    retain = [(g,1) for p,g in t.paves]
    retain.extend([(t.wet,1),(t.sea,1)])
    retain.extend((g.buffer(2.8),1) for _,g in t._rows("铁路"))
    retain.extend((g,1) for p,g in t.plots if p["kind"] in ("water","pier","deck","platform"))
    protected = t._mask(retain)>0
    count = 0
    x0,y0,x1,y1 = t.bounds
    for plan in plans:
        k = plan["编号"]
        if k not in gates or k in (3386,3052,4788):
            continue
        x,y = gates[k]
        if not (x0<x<x1 and y0<y<y1):
            continue
        p = plan["位置"]
        nx,ny = p["往屋里"]
        goal = p["一楼地板海拔"]-.105
        i,j = int(x-x0),int(y-y0)
        sl = np.s_[max(0,j-4):j+6,max(0,i-4):i+6]
        yy,xx = np.mgrid[sl]
        dx,dy = xx+x0-x,yy+y0-y
        weight = t._fade(abs(nx*dx+ny*dy+.57),1.19,2.22) * t._fade(abs(ny*dx-nx*dy),1.21,2.55)
        weight *= ~protected[sl]
        delta = goal-t._bed[sl]
        # Multi-storey drops and skyways require their own staircase.
        weight *= t._fade(abs(delta),1.12,1.45)
        t._bed[sl] += weight*delta
        count += int(weight.max()>.90)
    t.walk_aprons = count
