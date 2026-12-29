"""Build surveyed parking decks after threshold fitting, before any render layer.

World XY is east/south. Keep the original terrain under the exposed slab and
query the exact plane at props and wheels rather than rounding to grid cells.
"""
import json
import numpy as np
import shapely as sh


def _near(tree, poly):
    indices = tree.query(poly, predicate="intersects")
    return sh.union_all(tree.geometries[indices]) if len(indices) else sh.Polygon()


def _clip(g, tree):
    if g.is_empty:
        return g
    near = _near(tree, g)
    return g.difference(near) if not near.is_empty else g


def _exception(D, t):
    # The two quay cars share a stone apron, with the deck itself at 1.55 m.
    path = D.parent / '共用/停车的地方/还歪的车.json'
    if not path.exists():
        return
    import shapely.affinity
    for name, kind, x, y, _ in json.loads(path.read_bytes()):
        if name != D.name:
            continue
        item = next((p for p, g in t._rows('小物件') if p['kind'] == kind and
                     g.distance(sh.Point(x, y)) < .05), None)
        if item is None:
            continue
        pad = shapely.affinity.rotate(sh.box(x-2.95, y-1.63, x+2.95, y+1.63),
                                      item['angle'], use_radians=True)
        h = 1.495 if kind in ('car','car_y') else float(t.z(x,y))
        if kind in ('car','car_y'):
            pad = pad.buffer(1.1,join_style=2)
        yield dict(平台=list(pad.exterior.coords), 中心=[x,y], 高=h,
                   斜向东=0., 斜向南=0.)


class Pads:
    def __init__(self,t,rows):
        self.t = t
        self.raw = t._bed.copy()
        self.z0 = t.z
        self.items = []
        self.paved = sh.STRtree([g for p,g in t.paves])
        houses = sh.STRtree([g for p,g in t._rows('房子') if p.get('kind') not in ('footbridge',)])
        for p in rows:
            x,y = p['中心']
            a,b = p['斜向东'],p['斜向南']
            # Four-decimal export can round the length of a 5% gradient up.
            scale = max(1.,np.hypot(a,b)/.05)
            a,b = a/scale,b/scale
            def plane(u,v,x=x,y=y,z=p['高'],a=a,b=b):
                return z+(np.asarray(u)-x)*a+(np.asarray(v)-y)*b
            pad = sh.Polygon(p['平台']).buffer(0)
            ramp = sh.Polygon(p.get('斜坡') or []).buffer(0)
            self.items.append((_clip(_clip(pad,self.paved),houses),plane,
                               _clip(_clip(ramp,self.paved),houses)))
        # Never let a driveway overwrite another platform or emit two faces.
        allpads = sh.STRtree([g for g,_,_ in self.items])
        cuts = sh.STRtree([r for _,_,r in self.items])
        visible = []
        for i,(g,plane,r) in enumerate(self.items):
            for tree,shape in ((allpads,g),(cuts,r)):
                other = tree.query(shape,predicate='intersects')
                if (other<i).any():
                    shape = shape.difference(sh.union_all(tree.geometries[other[other<i]]))
                if tree is allpads:
                    g = shape
                else:
                    r = _clip(shape,allpads)
            if g.area > .002:
                visible.append((g,plane,r))
        self.items = visible
        self.tree = sh.STRtree([g.union(r) for g,_,r in visible])
        self.near = {}
        self.rasters()

    def ramp(self,i,x,y):
        g,plane,r = self.items[i]
        x,y = np.broadcast_arrays(np.atleast_1d(x),np.atleast_1d(y))
        points = sh.points(x,y)
        end = sh.get_point(sh.shortest_line(points,g),1)
        a,b = sh.get_x(end),sh.get_y(end)
        distance = np.hypot(a-x,b-y)
        if i not in self.near:
            box = r.buffer(6)
            edge = _near(self.paved, box).intersection(box)
            extent = sh.distance(g,sh.points(sh.get_coordinates(r))).max(initial=.3)
            self.near[i] = edge,extent
        edge,extent = self.near[i]
        top = plane(a,b)
        if edge.is_empty:
            return top
        foot = sh.get_point(sh.shortest_line(points,edge),1)
        left = sh.distance(points,foot)
        level = self.z0(sh.get_x(foot),sh.get_y(foot))
        u = distance/np.maximum(distance+left,.02)
        return top+(level-top)*u

    def rasters(self):
        t = self.t
        x0,y0 = t.bounds[:2]
        # Exact perimeter mesh above, conservative cut under it. A false peak
        # one grid cell outside can still pierce a long thin apron triangle.
        protected = None
        self.underlay = []
        for apron in (True,False):
            for i,(g,plane,r) in enumerate(self.items):
                q = r if apron else g
                if q.is_empty:
                    continue
                a,b,c,d = q.bounds
                x1,y1 = max(0,int(a-x0)-2),max(0,int(b-y0)-2)
                x2,y2 = min(t._size[1],int(c-x0)+3),min(t._size[0],int(d-y0)+3)
                if x2<=x1 or y2<=y1:
                    continue
                Y,X = np.mgrid[y1:y2,x1:x2]
                x,y = X.ravel()+x0,Y.ravel()+y0
                pts = sh.points(x,y)
                dist = sh.distance(q,pts)
                mask = dist < 1.43
                if not mask.any():
                    continue
                if protected is None:
                    protected = t._mask([(p,1) for p in self.paved.geometries]+
                                        [(p,1) for _,p in t._rows('房子')])>0
                if not mask.any():
                    continue
                ix = Y.ravel()[mask],X.ravel()[mask]
                z = (self.ramp(i,x[mask],y[mask]) if apron else plane(x[mask],y[mask]))
                old = t._bed[ix]
                # A house grid vertex may also carry a triangle outside its footprint.
                # Cut just the substrate, without moving its threshold or the street.
                self.underlay.append((ix,z-.052))
                cut = np.where(protected[ix],old,
                               np.where(dist[mask]<=1.e-6,z-.052,np.minimum(z-.052,old)))
                t._surface[ix] = np.where(t._surface[ix]==old,cut,t._surface[ix])
                t._bed[ix] = cut

    def at(self,x,y):
        x,y = np.broadcast_arrays(np.atleast_1d(x),np.atleast_1d(y))
        out = np.full(x.size,np.nan)
        x,y = x.ravel(),y.ravel()
        idx,which = self.tree.query(sh.points(x,y),predicate='intersects')
        order = np.argsort(which)
        unique,first = np.unique(which[order],return_index=True)
        for i,j,end in zip(unique,first,[*first[1:],len(idx)]):
            g,plane,r = self.items[i]
            sel = idx[order[j:end]]
            inside = sh.intersects_xy(g,x[sel],y[sel])
            a = sel[inside]
            out[a] = plane(x[a],y[a])
            b = sel[~inside]
            if len(b) and not r.is_empty:
                out[b] = self.ramp(i,x[b],y[b])
        return out

    def z(self,x,y):
        z = self.z0(x,y)
        if np.isscalar(x) and np.isscalar(y):
            h = self.at(x,y)[0]
            return z if np.isnan(h) else float(h)
        h = self.at(x,y).reshape(np.broadcast(x,y).shape)
        return np.where(np.isnan(h),z,h)


def _wheel_margins(t,D,rows):
    """Fill narrow notches under wheel pairs identified by the tyre survey.

    Bind a correction only to an existing vehicle at its surveyed position.
    Ordinary street parking follows the street. Buildings and footways are
    cut from the resulting shapes before fitting.
    """
    from shapely.affinity import rotate
    fixes = {
        (3956.4,7781.4), (3954.5,7774.1), (21554.4,12406.6), (25757.35,6462.45),
        (11241.1,9934.9), (5148.05,1297.73), (25659.89,12083.78),
        (23624.39,13551.21), (14291.36,7877.56), (21374.4,13498.3)
    }
    pads = sh.STRtree([sh.Polygon(row['平台']).buffer(0) for row in rows])
    for obj,g in t._rows('小物件'):
        k = obj['kind']
        if not k.startswith(('car','bus','coach')):
            continue
        x,y = g.x,g.y
        if (x,y)==(11479.9,2996.5) and D.name=='雪山村庄':
            # The brick trail crosses a bay. Finish the trail flush with
            # the parking slab at both ends, never on top of the vehicle.
            geom = pads.geometries[pads.nearest(g)]
            t.paves = [(p,poly.difference(geom) if p['material']=='步道红砖'
                        else poly) for p,poly in t.paves]
        if (x,y) not in fixes:
            continue
        a,b = (4.15,1.72) if k.startswith(('coach','bus')) else (2.,1.43)
        pad = rotate(sh.box(x-a,y-b,x+a,y+b),obj['angle'],use_radians=True)
        i = pads.nearest(g)
        if i is not None and pads.geometries[i].covers(g):
            union = sh.Polygon(rows[i]['平台']).buffer(0).union(pad)
            if union.geom_type=='Polygon' and not union.interiors:
                rows[i] = dict(rows[i],平台=list(union.exterior.coords))
        elif (x,y)==(21374.4,13498.3):
            rows.append(dict(平台=list(pad.exterior.coords), 中心=[x,y], 高=float(t.z(x,y)),
                             斜向东=0., 斜向南=0.))


def fit(t,D):
    import street_levels
    if D.name == '精灵森林':
        return
    if not hasattr(t, 'plots'):
        t.plots = list(t._rows('地块'))
    street_levels.apply(t,D)
    if D.name in ('雪山村庄','竹里村','小叶镇'):
        import cliff_steps
        cliff_steps.prepare(D,t)
    prepare(t,D)


def prepare(t,D):
    path = D.parent/'共用/停车的地方/停车平台'/(D.name+'.json')
    t.parking = None
    if not path.exists():
        return
    rows = json.loads(path.read_bytes())['平台']
    rows.extend(_exception(D,t))
    _wheel_margins(t,D,rows)
    if not rows:
        return
    t.parking = P = Pads(t,rows)
    t.z = P.z
    import bay_walls
    bay_walls.prepare(t,P,D)
    for ix,ceiling in P.underlay:
        t._bed[ix] = np.minimum(t._bed[ix],ceiling)
    P.underlay.clear()


def trim(t,poly):
    P = getattr(t,'parking',None)
    return _clip(poly,P.tree) if P is not None else poly


def build(t,D):
    import streets as st
    import bay_walls
    P = getattr(t,'parking',None)
    if P is None:
        return {}
    snow = D.name in ('雪山村庄','雪笠村','雾松哨','雪口驿')
    mat,col = ('SandRoad','eef2f7') if snow else ('Paving','c8b393')
    counts = dict(pads=len(P.items),ramps=0)
    for i,(g,plane,r) in enumerate(P.items):
        for q,is_ramp in ((g,False),(r,True)):
            if q.is_empty:
                continue
            step = .6 if is_ramp else 1.65
            try:
                xy = st._triangles(q,step)
            except sh.errors.GEOSException:
                # Slivers at coincident plot and verge boundaries can be sub-mm.
                xy = st._triangles(sh.set_precision(sh.make_valid(q),.001),step)
            if not len(xy):
                continue
            if is_ramp:
                counts['ramps'] += 1
            v = st._xyz(xy,(lambda x,y: P.ramp(i,x,y)) if is_ramp else plane)
            v[:,:,2] += .012
            st._geometry(mat,v,col,True)
    counts['walls'] = bay_walls.build(t,P,D)
    if D.name in bay_walls.SNOW:
        counts['snow_faces'] = __import__('snowdrifts').build(t,P,D)
    return counts
