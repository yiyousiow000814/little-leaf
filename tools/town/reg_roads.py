"""District street surfaces and measured road markings, in map metres."""
from collections import Counter
import json
from math import atan2, cos, sin, pi

import numpy as np
import shapely as sh

import streets as st
import oasis_roads as ink
from coast_roads import _Levels
from mesh import Frame, rgb

KINDS = st.KINDS | {'zeb12', 'zeb13', 'zeb14', 'zeb16', 'rb_9', 'rb_29', 'rb_30','rb_32'}
DEFAULTS = {
    '平石收边': ('Kerb', 'cbbda3'), '巷子': ('SandRoad', 'd8c7aa'),
    '石砖': ('Paving', 'd3c9ae'), '柏油（公路）': ('Asphalt', 'c4c5ba'),
    '柏油（大街）': ('Asphalt', 'b7b8b0'), '柏油': ('Asphalt', 'c6c5b9'),
    '人行道石板': ('Sidewalk', 'ded2b9'), '步道红砖': ('Path', 'c49178')
}
LOCAL = {
    '热带岛屿': ('SandRoad', 'd8c49a'), '红岩村': ('SandRoad', 'c08d64'),
    '旧城区': ('OldPavers', 'aaa294'), '森林小镇': ('SandRoad', 'a08362'),
    '云端城市': ('TideStone', 'd6cfc1'), '雪山村庄': ('SandRoad', 'eceff1'),
}
SOFT = {'热带岛屿','椰影岛','红岩村','雪山村庄'}


def _palette(D, topo):
    custom = {}
    for p, _ in topo.paves:
        name = p['material']
        if name not in DEFAULTS:
            key, col = LOCAL.get(D.name,('Paving','d4c4ab'))
            if D.name in ('云端城市','雪山村庄','枫林城','白鹤城','樱花小镇','灯河港'):
                col = p['colors'][0][1:]
            custom[name] = key, col
    base = dict(DEFAULTS)
    if D.name=='雾泉乡':
        for p,_ in topo.paves:
            if p['material'] in custom:custom[p['material']]='TideStone',p['colors'][0][1:]
        base.update({'石砖':('Paving','b0aca4'),'巷子':('TideStone','aba79f'),'柏油':('Asphalt','b9b8b2')})
    if D.name=='雪笠村':
        for p,_ in topo.paves:
            if p['material'] in custom:custom[p['material']]='TideStone',p['colors'][0][1:]
        base.update({'步道红砖':('Pebble','bfb7a7'),'石砖':('PebbleWide','b8b3a9'),
                     '巷子':('SandRoad','b79f7c'),'人行道石板':('Sidewalk','bebcb6'),
                     '柏油':('Asphalt','b3b9bc')})
    if D.name=='千层湾':
        custom['舟屋街自己的铺地']='TideStone','dfd3ba'
    if D.name=='鹿鸣原':
        for m in custom:custom[m]='SandRoad','d9ceb8'
        base['步道红砖']='Path','d1bf9b'
    if D.name in ('枫林城','白鹤城','樱花小镇','灯河港'):
        materials = json.loads((D/'地图/路面怎么铺.json').read_bytes())['地区'][0]['面']
        for k,m,key in [('步道红砖','步道','Pebble'),('石砖','街道','Paving'),
                         ('柏油（大街）','大马路','Asphalt'),('人行道石板','人行道','Sidewalk'),
                         ('巷子','巷子','Paving')]:
            base[k] = key, materials[m]['颜色'][0][1:]
        base['平石收边'] = 'Kerb','8a9295' if D.name=='枫林城' else 'acaeaf'
    if D.name=='樱花小镇':
        base['平石收边']='Kerb','c8c0b6'
        base['步道红砖']='SandRoad','d8cfbf'
        base['巷子']='PebbleWide','c5c0ba'
    if D.name=='灯河港':
        base['石砖']='OldPavers','b7b5b0'
        base['平石收边']='Kerb','b2aea9'
        base['柏油（公路）']='Asphalt','bdbfbe'
        base['步道红砖']='Path','a98c69'
    if D.name in ('热带岛屿','椰影岛'):
        base.update({'柏油（大街）':('SandRoad','d8c49a'),
                     '平石收边':('SandRoad','cfb48c'), '人行道石板':('SandRoad','e4d0ac'),
                     '步道红砖':('SandRoad','dfc99d'), '巷子':('SandRoad','d3bb91')})
        if D.name == '椰影岛':
            base = {m:('SandRoad','d8c49a') for m in base}
    elif D.name == '红岩村':
        base.update({'步道红砖':('SandRoad','ca956f'),'人行道石板':('SandRoad','d4a27b')})
    elif D.name in ('森林小镇','苔径口'):
        base.update({'柏油（大街）':('PebbleWide','a4aa94'),'石砖':('PebbleWide','aab19e'),
                     '步道红砖':('SandRoad','a9906c'),'巷子':('SandRoad','aa8c67')})
    elif D.name in ('旧城区','云端城市'):
        base.update({'步道红砖':('Paving','bdb39f'),'巷子':('Pebble','b4a896')})
    elif D.name == '雪山村庄':
        base.update({'步道红砖':('SandRoad','e3e9ed'),'人行道石板':('SandRoad','f0f3f4'),
                     '巷子':('SandRoad','e0e6e9'),'石砖':('SandRoad','dce2e6')})
    elif D.name == '茶坡':
        base['步道红砖'] = 'SandRoad', 'bd8764'
    elif D.name in ('盐湾','风沙驿'):
        base['步道红砖'] = 'SandRoad', 'd7bb90'
    elif D.name == '石滩':
        base['步道红砖'] = 'Pebble', 'b3ae9e'
    return {**custom,**base}


def _areas(topo,palette):
    by_type = {k:[] for k in palette}
    for p,g in topo.paves:
        by_type[p['material']].append(g.simplify(.021))
    used = sh.Polygon()
    areas = {}
    for name,polys in by_type.items():
        if name == '人行道石板':
            road = used
        if not polys:
            continue
        # The named streets overlay the carriageways in the source. Cut their
        # footprint out of the asphalt instead of drawing coplanar surfaces.
        area = sh.union_all(polys).difference(used)
        if area.geom_type=='GeometryCollection':
            area = area.buffer(0)  # Discard zero-width contacts at ring junctions.
        if not area.is_empty:
            areas[name] = area
            used = used.union(area)
    return areas,road,used


_GORGE = [(15168.4,6809.4),(15169.4,6742.2)]


def _abutments(topo):
    # The surveyed trail continues over the void. The timber deck is emitted
    # by reg_track, so grade only the shoulders where the earth meets it.
    from reg_track import gorge_height
    x0,y0,*_ = topo.bounds
    for end,next_pt in ((_GORGE[0],_GORGE[1]),(_GORGE[-1],_GORGE[-2])):
        u = np.subtract(next_pt,end)
        u /= np.linalg.norm(u)
        h = gorge_height(end[1])
        i,j = np.floor(end).astype(int)
        y,x = np.mgrid[j-8:j+9,i-8:i+9]
        dx,dy = x-end[0],y-end[1]
        away = -dx*u[0]-dy*u[1]
        wt = topo._fade(np.hypot(dx,dy),2.45,7.)*topo._fade(-away,.6,2.6)
        # Match the revised approach profile on each bank, including
        # the four-and-a-half metre rise toward the southern alley.
        height = h + np.clip(away,0.,10.6)*(-.7/8.6 if u[1]>0 else 4.5/10.6)
        ij = y-y0,x-x0
        for field in (topo._road,topo._surface):
            field[ij] += wt*(height-field[ij])
        bed = topo._bed[ij]
        # Support each narrow sill at its landward edge and retain the
        # open ravine beyond it. No ground ribbon beneath the span.
        cap = bed - wt*np.maximum(0.,bed-height+.125)
        seat = topo._fade(np.hypot(dx,dy),2.1,3.7)*topo._fade(-away,.36,1.22)
        topo._bed[ij] = cap + seat*np.maximum(0.,height-.14-cap)


def _gorge_gap(occupied,counts):
    from reg_track import gorge_height
    for end,next_pt in ((_GORGE[0],_GORGE[1]),(_GORGE[-1],_GORGE[-2])):
        dx,dy = np.subtract(next_pt,end)
        f = Frame(*end,gorge_height(end[1]),atan2(dy,dx),'Kerb')
        f.b(-.09,0,-.565,1.07,3.14,.92,'955e44',True)
        for i in range(4):
            f.b(-.145,(i-1.5)*.769,-.071,.531,.764,.191,('c58c64','d6a479')[i%2],True)
    axis = sh.LineString(_GORGE)
    counts['gorge_span_m'] = round(axis.length,2)
    return occupied.union(axis.buffer(2.4,cap_style='flat'))


def prepare(D,topo):
    if D.name=='红岩村':
        _abutments(topo)
    if D.name=='雪山村庄':
        import reg_gallery,reg_land
        reg_gallery.prepare(D,topo)
        reg_land.fit_snow(topo,topo.snow_floors)
    # Include the corners of ground cells crossed by sub-metre returns.
    # Only trim the land underneath paving, never raise a water bed.
    walk = [g for p,g in topo.paves]
    xy = sh.get_coordinates(sh.segmentize(walk,.4))
    ij = np.floor(xy-topo.bounds[:2]).astype(int)
    for dx,dy in ((0,0),(1,0),(1,1),(0,1)):
        x = np.clip(ij[:,0]+dx,0,topo._bed.shape[1]-1)
        y = np.clip(ij[:,1]+dy,0,topo._bed.shape[0]-1)
        topo._bed[y,x] = np.minimum(topo._bed[y,x],topo._road[y,x]-.103)
    if D.name in ('雾泉乡','旧城区','云端城市','雪山村庄'):
        import reg_risers
        reg_risers.prepare(D,topo)


def _aggregate(patches,counts):
    # Tumbled pottery embedded in the red street surface.
    rng = np.random.default_rng(18721)
    colors = np.array([rgb(c) for c in ('b36e48','d5a37c','98593d','efcb9c','8c7161')])
    total = 0
    for mesh in patches:
        a,b,c = mesh.transpose(1,0,2)
        cross = np.cross(b-a,c-a)
        area = np.abs(cross[:,2])*.5
        ids = rng.choice(len(mesh),int(area.sum()*.65),p=area/area.sum())
        weights = rng.dirichlet([2,2,2],len(ids))
        pos = np.einsum('ij,ijk->ik',weights,mesh[ids])
        ang = rng.uniform(0,6.28,(len(ids),1))+np.array([0,1.8,4.28])
        size = rng.uniform(.022,.064,(len(ids),1))
        delta = np.stack([np.cos(ang),np.sin(ang)],axis=-1)*size[:,:,None]
        tri = np.repeat(pos[:,None,:],3,axis=1)
        tri[:,:,:2] += delta
        n = cross[ids]
        tri[:,:,2] += .004 - np.einsum('ijk,ik->ij',delta,n[:,:2])/n[:,2,None]
        st._geometry('Kerb',tri,colors[rng.integers(0,len(colors),len(ids))])
        total += len(ids)
    counts['ceramic_chips'] = total


def _edge(poly,level,colour):
    rings = sh.get_rings(sh.get_parts(sh.orient_polygons(poly).segmentize(1.15)))
    xy, ids = sh.get_coordinates(rings,return_index=True)
    mask = ids[1:]==ids[:-1]
    a,b = xy[:-1][mask],xy[1:][mask]
    front = level.edge.query(.5*(a+b))[0]<.21
    length = np.linalg.norm(a[front]-b[front],axis=1).sum()
    p,q = st._xyz(a,level.walk),st._xyz(b,level.walk)
    r,s = q-[0,0,.38],p-[0,0,.38]
    st._geometry('Kerb',np.concatenate([np.stack([s,r,q],1),np.stack([s,q,p],1)]),colour)
    return float(length)


def _objects(D):
    rows = []
    for row in st._read(D,'小物件'):
        p = row['properties']
        if p['kind'] in KINDS:
            rows.append((p['kind'],*row['geometry']['coordinates'],p['angle'],p['scale']))
    return rows


def _crossings(D,objects,areas,counts):
    table = json.loads((D/'地图'/'停车和过马路.json').read_bytes())['斑马线']
    marks = sh.MultiPoint([(x,y) for k,x,y,*_ in objects if k.startswith('zeb')])
    bays = sh.MultiPoint([(x,y) for k,x,y,*_ in objects if k in ('kbay','lbay','busbox')])
    routes = [(f['properties'],sh.geometry.shape(f['geometry'])) for f in st._read(D,'道路')]
    counts['crossings'] = len(table)
    counts['registry_only'] = []
    counts['parking_conflicts'] = []
    for row in table:
        x,y,width = row['x'],row['y'],row['宽']
        q = sh.Point(x,y)
        if q.distance(marks)<5.:
            continue
        if not bays.is_empty and q.distance(bays)<7.75:
            counts['parking_conflicts'].append([x,y])
            continue
        matching = [g for p,g in routes if row['路'] and p.get('name')==row['路']]
        axis = min(matching or [g for p,g in routes if p['kind'] not in ('path','steps','trail')],key=q.distance)
        s = axis.project(q)
        d = np.subtract(axis.interpolate(s+1).coords[0],axis.interpolate(max(0,s-1)).coords[0])
        a = atan2(d[1],d[0])+pi/2
        if row.get('安全岛'):
            objects.append(('refuge',x,y,a-pi/2,1.))
            for side in (-1,1):
                u = side*(width/4+.5)
                objects.append(('zeb5',x+cos(a)*u,y+sin(a)*u,a,(width-2)/10))
        else:
            n = round(width)
            objects.append(('zeb'+str(n),x,y,a,width/n))
        for side in (-1,1):
            u = side*(width/2+.85)
            xy = x+cos(a)*u,y+sin(a)*u
            if sh.contains_xy(areas['人行道石板'],*xy):
                objects.append(('tactile',*xy,a-pi/2,1.))
        counts['registry_only'].append([x,y])


def _access_post(topo, pad, obj):
    """A two-sided marker beyond the head of the stall, clear of the aisle."""
    kind,x,y,a,scale = obj
    half = (2.6 if kind=='baya' else 3.15)*scale
    axis = np.array([-sin(a),cos(a)])
    # Prefer the end nearest the edge of the parking platform, away from
    # other stalls. Do not put the pole on the footway or in the bay.
    centre = np.array([x,y])
    options = []
    walls = [sh.LineString(q) for q,*_ in topo.parking.wall_sections
             if np.linalg.norm(q[0]-centre)<14.]
    across = np.array([cos(a),sin(a)])
    # Keep the icon visible beside tall parked vehicles in wide stalls.
    # Short surveyed bays may end before their standard paint template.
    for short in (False,True):
        ends = (2.49,) if short else (half+.39,half+.27,half+.17,half+.05)
        sides = (-1.29,1.29) if short else ((1.42,-1.42,0.) if kind=='bayh' else (0.,))
        for side in (-1,1):
            for end in ends:
                for lateral in sides:
                    u,v = centre+axis*side*end+across*lateral
                    pt = sh.Point(u,v)
                    if not pad.contains(pt) or pad.boundary.distance(pt)<.14:
                        continue
                    if topo.parking.paved.query(pt,predicate='dwithin',distance=.36).size:
                        continue
                    if any(pt.distance(line)<.36 for line in walls):
                        continue
                    cost = pad.boundary.distance(pt)+abs(end-half-.32)
                    if kind=='bayh' and lateral==0.:
                        cost += .4
                    options.append((cost,u,v))
        if options:
            break
    if not options:
        return None
    _,u,v = min(options)
    h = topo.z(u,v)+.012
    f = Frame(u,v,h,a,'Timber')
    f.rod((0,0,-.08),(0,0,1.61),.049,'644c3d',n=10)
    f.rod((0,0,-.02),(0,0,.21),.086,'455759',n=10)
    f.rod((0,0,1.32),(0,0,1.38),.055,'bd9864',n=10)
    f = f.sub(0,0,1.73,key='Paint')
    f.rod((0,-.038,0),(0,.038,0),.331,'445459',n=32)
    for side in (0,pi):
        face = f.sub(0,0,0,side)
        face.rod((0,.034,0),(0,.046,0),.314,'f5edd4',n=32)
        face.rod((0,.045,0),(0,.051,0),.292,'32677e',n=32)
        # A clean raised pictogram, with a break in the wheel at the seat.
        pale='fff6dd'
        face.rod((-.061,.05,.161),(-.061,.065,.161),.041,pale,n=16)
        def stroke(p,q):
            face.rod((p[0],.06,p[1]),(q[0],.06,q[1]),.017,pale,n=8)
        seat=[(-.061,.092),(-.027,-.027),(.087,-.027),(.151,-.145),(.191,-.13)]
        for p,q in zip(seat,seat[1:]):
            stroke(p,q)
        stroke((-.049,.047),(.068,.047))
        arc = [(-.065+.116*cos(t),-.076+.116*sin(t)) for t in np.linspace(1.97,6.17,22)]
        for p,q in zip(arc,arc[1:]):
            stroke(p,q)
    return [round(float(u),3),round(float(v),3)]


def _snow_bays(D,topo,areas,objects,counts):
    """Resolve snow coverage from the same surfaces as the terrain bake."""
    from bay_walls import SNOW
    if D.name not in SNOW:
        return set()
    pads = getattr(topo,'parking',None)
    covered = set()
    signs = []
    for obj in objects:
        k,x,y,_,_ = obj
        if k in ('kbay','lbay','busbox'):
            # Only the lanes with a packed snow finish hide curb paint.
            if D.name=='雪山村庄' and any(
                sh.contains_xy(g,x,y) for name,g in areas.items()
                if name in ('巷子','石砖') or name.endswith('自己的铺地')):
                covered.add(obj)
        elif pads is not None and k in ('bay','baya','bayg','bayh','bayb','cbay'):
            pt = sh.Point(x,y)
            for i in pads.tree.query(pt,predicate='intersects'):
                pad = pads.items[i][0]
                if not pad.covers(pt):
                    continue
                covered.add(obj)
                if k in ('baya','bayh'):
                    signs.append([x,y,_access_post(topo,pad,obj)])
                break
    counts['covered_bays'] = dict(Counter(obj[0] for obj in sorted(covered)))
    if any(point is None for _,_,point in signs):
        raise ValueError(f'No clear position for an accessible snow marker: {signs}')
    counts['winter_access_posts'] = signs
    return covered


def _paint(D,topo,objects,areas,road,crown,sidewalk,counts):
    marks,tiles,grates,lots,walk_drains = [st._Marks() for _ in range(5)]
    parking,guides = [],[]
    mask = sh.STRtree([g for p,g in topo.paves])
    for row in st._read(D,'地块'):
        kind = row['properties']['kind']
        if kind=='tact':
            guides.append(sh.geometry.shape(row['geometry']).buffer(0))
        elif kind in ('parking','sandp','asphalt','plaza') or kind.startswith('dv'):
            g = sh.geometry.shape(row['geometry'])
            if not g.is_valid:
                g = g.buffer(0)
            for i in mask.query(g):
                paved = topo.paves[i][1]
                if g.intersects(paved):
                    g = g.difference(paved)
            if not g.is_empty:
                parking.append(g)
    if guides:
        ribbon = sh.union_all(guides).intersection(areas['人行道石板']).simplify(.014)
        ink._street_ink(tiles,st._triangles(ribbon,.68),'d9a74c')
        counts['guide_m2'] = round(ribbon.area,2)
    sh.prepare(road)
    bays = st._Marks()
    covered = _snow_bays(D,topo,areas,objects,counts)
    for obj in objects:
        if obj in covered:
            continue
        k,x,y,a,scale = obj
        if k in ('rb_9','rb_29','rb_30','rb_32'):
            from _reg_bridge_cities import island
            island(topo,x,y,int(k[3:]) * scale)
            continue
        if k == 'tactile':
            ink._warning(tiles,x,y,a,scale)
            continue
        on_road = sh.contains_xy(road,x,y)
        lines = marks
        if k in ('kbay','lbay','busbox'):
            lines = bays
        elif k.startswith('zeb') and not on_road:
            lines = lots
        paint = marks if k=='arrow' and on_road else lots
        if D.name=='雾泉乡' and k.startswith('zeb'):
            __import__('_reg_onsen').crossing(obj,objects,lines)
            continue
        st._details([obj],lines,tiles,grates if on_road else walk_drains,paint,topo)
    if bays.tris:
        pts = np.asarray(bays.tris)[:,:,:2]
        inside = sh.contains_xy(road,*pts.reshape(-1,2).T).reshape(-1,3).all(axis=1)
        for col in (rgb(st.WHITE),rgb(st.YELLOW)):
            same = (np.array(bays.colors)==col).all(axis=1)
            ink._street_ink(marks,pts[same & inside],col)
            for face in sh.polygons(pts[same & ~inside]):
                ink._street_ink(marks,st._triangles(face.intersection(road),.81),col)
    # No centre stripe on a sand road or a walking lane.
    highways = sh.union_all([g for k,g in areas.items() if k.startswith('柏油')])
    if not highways.is_empty and D.name not in ('热带岛屿','椰影岛'):
        counts['divider_dashes'] = st._centrelines(D,highways,marks,objects)
    marks.emit(crown,'Marking')
    grates.emit(crown,'Drain')
    tiles.emit(sidewalk,'Marking')
    walk_drains.emit(sidewalk,'Drain')
    if lots.tris:
        surface = topo.z
        if parking:
            tri = np.concatenate([st._triangles(g,1.6)for g in parking])
            if len(tri):
                surface = st._Surface(st._xyz(tri,topo.z),topo.z)
        lots.emit(lambda x,y:np.maximum(surface(x,y),topo.ground(x,y))+.028,'Marking')


def _tree_wells(D,walk,surface):
    # Keep the continuous sidewalk collision. A flush inset follows the actual
    # triangles, including sloping streets. Never straddle a kerb or ramp.
    trees=json.loads((D/'地图/加种的樱花.json').read_bytes())['加种的树']
    sh.prepare(walk)
    ring=Frame(key='Stone')
    soil=Frame(key='Paint')
    wells=[]
    for t in trees:
        x,y=t['x'],t['y']
        if not walk.contains(sh.Point(x,y).buffer(.628)):continue
        theta=np.arange(16)*pi/8
        X=x+np.array([.19,.49,.602])[:,None]*np.cos(theta)
        Y=y+np.array([.19,.49,.602])[:,None]*np.sin(theta)
        Z=surface(X.ravel(),Y.ravel()).reshape(X.shape)
        if np.ptp(Z)>.125:continue
        center=(x,y,surface(np.array([x]),np.array([y]))[0]+.017)
        def point(r,i,dz):return (X[r,i],Y[r,i],Z[r,i]+dz)
        for i in range(16):
            soil.tri(center,point(0,i-1,.018),point(0,i,.018),'785843')
            soil.q(point(0,i-1,.018),point(0,i,.018),point(1,i,.019),point(1,i-1,.019),
                   ('926d55','97735a','87644e')[i%3])
            ring.q(point(1,i-1,.039),point(1,i,.039),point(2,i,.027),point(2,i-1,.027),
                   ('ac9b83','bba890','b2a18b')[i%3])
            for r,dz in [(1,.039),(2,.027)]:
                ring.q(point(r,i-1,dz),point(r,i,dz),point(r,i,-.028),point(r,i-1,-.028),'806f61')
        wells.append([x,y])
    return wells


def build(D,topo):
    objects = _objects(D)
    counts = Counter(k for k,*_ in objects)
    palette = _palette(D,topo)
    areas,road,occupied = _areas(topo,palette)
    _crossings(D,objects,areas,counts)
    level = _Levels(topo,road,objects)
    if D.name=='雪山村庄':
        # The two dropw markers represent a double vehicle entrance. Ease
        # the full apron into the road, including the edge of both lanes.
        decks=[sh.Point(p['door']) for p,g in topo._rows('房子') if p['kind']=='pdeck']
        for ramp in level.ramps:
            if any(pt.distance(sh.Point(*ramp[:2]))<4. for pt in decks):
                ramp[4]=3.2
    main, clay = [], []
    for name,poly in areas.items():
        key,colour = palette[name]
        cut=None
        if D.name=='雪山村庄' and hasattr(getattr(topo,'parking',None),'wet'):
            cut=__import__('snow_clear').surfaced(topo,name,poly,level)
        if name=='人行道石板':
            tri = cut if cut is not None else st._surfaced(poly,1.17,level.walk,topo)
            sidewalk = st._Surface(tri,level.walk)
            if D.name in SOFT:
                length = _edge(poly,level,{'雪山村庄':'c0cbd5','红岩村':'ac7656'}.get(D.name,'c4a679'))
            else:
                length = st._kerbs(poly,level)
            counts['kerb_metres'] = round(length,2)
        elif name=='步道红砖':
            tri = st._surfaced(poly,1.38,topo.road,topo)
        else:
            tri = cut if cut is not None else st._surfaced(poly,1.88,topo.road,topo)
            main.append(tri)
        if cut is None:st._geometry(key,tri,colour,True)
        if D.name=='红岩村' and '自己的铺地' in name and len(tri):
            clay.append(tri)
    crown = st._Surface(np.concatenate(main),topo.road)
    _paint(D,topo,objects,areas,road,crown,sidewalk,counts)
    if D.name=='樱花小镇':
        counts['wells']=_tree_wells(D,areas['人行道石板'],sidewalk)
    if clay:
        _aggregate(clay,counts)
    if D.name in ('雾泉乡','旧城区','云端城市','雪山村庄','茶坡'):
        import reg_risers
        reg_risers.build(D,topo,areas,occupied,sidewalk,counts)
    else:
        if D.name=='红岩村':
            occupied = _gorge_gap(occupied,counts)
        st._trails(D,topo,occupied,counts)
    if D.name=='雪山村庄':
        import reg_gallery
        reg_gallery.build(D,topo,road,counts)
    if D.name in ('雪山村庄','竹里村'):__import__('cliff_steps').build(D,topo,counts)
    counts['surface_m2'] = {k:round(g.area,2)for k,g in areas.items()}
    counts['named_roads'] = sum('自己的铺地' in k for k in areas)
    return dict(counts)
