"""V14 tree: footbridges, entry balconies, doorstep objects and basket hoists."""
import csv
from bough_hollows import Front
from bough_paths import Route, local_paths
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.interpolate import RegularGridInterpolator
import shapely as sh

from bough_mesh import Pages, source

REPORT = Path('docs/design/godot3d/homes/spans15')
UP = np.array([0., 0., 1.])
BARK, HONEY, BIND, VINE = (105, 69, 45), (194, 138, 80), (220, 183, 114), (110, 101, 54)
rng = np.random.default_rng(1515)
pages = Pages('spans')


def unit(v):
    return v / np.maximum(1e-10, np.linalg.norm(v, axis=-1, keepdims=True))


def tube(path, radius, color, n=5, solid=False, closed=False):
    a = np.asarray(path, float)
    if closed:
        d = unit(np.roll(a, -1, 0)-np.roll(a, 1, 0))
    else:
        d = unit(np.gradient(a, axis=0))
    x = unit(np.cross(d, [1., 0., 0.] if abs(d[:,2]).min() > .85 else UP))
    y = np.cross(d, x)
    t = np.arange(n)*2*np.pi/n
    r = np.broadcast_to(radius, (len(a),))[:, None, None]
    v = a[:, None]+r*(x[:, None]*np.cos(t)[:, None]+y[:, None]*np.sin(t)[:, None])
    i = np.arange(len(a)*n if closed else (len(a)-1)*n)
    j = i+1-(i%n == n-1)*n
    f = np.vstack([np.c_[i, j, j+n], np.c_[i, j+n, i+n]]) % (v.size//3)
    if not closed and (n >= 5 or (n==4 and abs(d[:,2]).min() > .85)):
        q = np.arange(1, n-1)
        lid = np.c_[q*0, q, q+1]
        f = np.vstack((f, lid[:, ::-1], lid+(len(a)-1)*n))
    pages.add(v, f, color, solid)


def fence(line, height, bridge=False, repair=False):
    distances = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1))]
    cuts = distances if bridge else np.unique(np.round(np.r_[distances, np.linspace(0, distances[-1],
                     int(np.ceil(distances[-1]/1.55))+1)], 5))
    pt = np.column_stack([np.interp(cuts, distances, col) for col in line.T])
    tone = BIND if repair else VINE
    tube(pt+UP*(height-.047), .052, tone, 5, True)
    tube(pt+UP*.53, .034, tone, 4, True)
    if bridge:
        tube(pt-UP*.212, .126, BARK)
    last = -2
    for i, (s, pos) in enumerate(zip(cuts, pt)):
        if i != len(pt)-1 and (s-last < 1.2 or cuts[-1]-s < .58):
            continue
        tube([pos-UP*.16, pos+UP*(height+.036)], [.069, .051], BARK, 4)
        if bridge and s//13 > last//13:
            tube([pos+UP*.92, pos+UP*1.02], .081, BIND, 6)
            tube([pos+h*UP for h in (1.1, 1.23, 1.36)], [.07, .135, .029], (255, 198, 95), 6)
        last = s


def wing(route):
    """Fan the inner corner where ring 138 turns across the foot of 485."""
    start, after = np.array(route['中线'])[:2,1:3]
    axis = unit(after-start)
    lateral = np.array([-axis[1],axis[0]])
    pts = np.array([[-.43,.67],[1.45,.67],[1.45,1.03],[1.23,1.41],[-.43,1.8]])
    return sh.Polygon(start+pts@np.array([axis,lateral]))


def bridges(data):
    # Side triangles are only needed along the outer rims and each step face.
    # At a riser the high plank closes the step, leaving no doubled vertical face.
    records = []
    decks = []
    for r in data['走法']:
        if r['类']=='门前' and r['中线'][0][1:]==r['中线'][-1][1:]:
            rim = Route(r, np.array(data['中心'][:2]), [])
            poly = sh.Polygon(rim.edges[rim.outer])
            if r['名']=='门前138':
                poly = poly.union(wing(data['走法'][484]))
            decks.append((rim.zs[0], poly))
    for index, route in enumerate(data['走法']):
        if route['类'] != '木桥':
            continue
        q = np.array(route['中线'])
        seg = np.array(route['段'], float)
        a, b, low, high, steps = seg.T
        lengths = b-a
        before = min(lengths[steps==0])
        stair = steps > 0
        normal = unit(np.gradient(q[:, 1:3], axis=0)[:, ::-1]*[-1, 1])
        width = route['宽']
        if stair.any():
            assert np.all(abs(high-low)[stair] <= steps[stair]*.17+1e-6)
            # Short ends continue on the flat circular approach. Moving every
            # flight to make these ends longer displaced intermediate treads.
            assert lengths[1:-1][~stair[1:-1]].min() >= 1.19999
            assert abs(b[-1]-q[-1, 0]) < .012
            assert np.allclose(lengths[stair], steps[stair]*.30)
        samples, levels, hand = [], [], []
        for start, end, z0, z1, count in seg:
            m = int(count) or max(1, round((end-start)/.345))
            # Centre the tread on the design altitude, then allow 25 mm
            # of nosing on the downhill side. Pitch and rise stay unchanged.
            tread = np.linspace(start, end, m+1)[:-1]
            samples.extend(tread + (.15-.025*np.sign(z1-z0) if count else 0.))
            z = np.linspace(z0, z1, m+1)
            levels.extend(np.c_[z[:-1], z[1:]] if not count else np.repeat(z[1:, None], 2, axis=1))
            hand.extend(np.linspace(start, end, max(1, int(np.ceil((end-start)/1.4)))+1)[:-1])

        def edge(stations, side):
            xy = np.column_stack([np.interp(stations, q[:, 0], col) for col in q.T[1:3]])
            norm = unit(np.column_stack([np.interp(stations, q[:, 0], col) for col in normal.T]))
            return xy+norm*side

        samples.append(b[-1])
        hand.append(b[-1])
        L, R = (edge(samples, side*width*.5) for side in (-1, 1))
        # The last plank bears on the approach. Keep both the authored
        # endpoint and the edge of its receiving deck over solid timber.
        for end, prev in [(0,1),(-1,-2)]:
            axis = unit(q[end,1:3]-q[prev,1:3])
            L[end] += axis*.062
            R[end] += axis*.062
        levels = np.array(levels)
        count = len(levels)
        top = np.concatenate([np.stack([L[:-1], L[1:], R[1:], R[:-1]], 1),
                              levels[:, [0, 1, 1, 0], None]], axis=2)
        # Board end shadows are painted into the vertex colours.
        bottom = top-UP*.20
        face = [[0,1,2],[2,3,0],[4,6,5],[6,4,7],[0,4,5],[0,5,1],[2,6,7],[2,7,3]]
        f = (np.array(face)+8*np.arange(count)[:,None,None]).reshape(-1, 3)
        gap = levels[1:, 0]-levels[:-1, 1]
        risers = np.flatnonzero(abs(gap) > 1e-5)
        walls = []
        for k in risers:
            walls.extend((np.array([[2,1,8], [2,8,11]])+8*k).tolist())
        if walls:
            f = np.vstack((f, walls))
        tone = np.array([163, 115, 70])+rng.uniform(-12, 13, (count,1))
        shading = np.array([.94, 1, 1, .94, .62, .62, .62, .62])
        pages.add(np.concatenate([top,bottom], axis=1), f,
                  (tone[:,None]*shading[:,None]).reshape(-1, 3))
        for sign in (-1, 1):
            # Ease the slope of the vine through the landing. Keep the same
            # tread elevations, with no more than 6 cm deflection at a bend.
            bends=np.r_[a[stair],b[stair]]
            ease=np.concatenate((bends-.39,bends+.39))
            hand=np.unique(np.r_[hand,ease[(ease>.1)&(ease<b[-1]-.1)]])
            hand=hand[np.r_[True,np.diff(hand)>.055]]
            hand[-1]=b[-1]
            ref=np.interp(hand,np.r_[a,b[-1]],np.r_[low,high[-1]])
            smooth=np.mean([np.interp(hand+t,np.r_[a,b[-1]],np.r_[low,high[-1]])
                            for t in np.linspace(-.6,.6,17)],axis=0)
            z=ref+np.clip(smooth-ref,-.06,.06)
            pts = np.c_[edge(hand, sign*width*.5), z]
            # Where a side walk meets a bridge at a tight angle, its tread
            # protects the corner. Return that rail to the edge of the joint.
            for side in data['走法']:
                if side['类'] != '侧路':
                    continue
                last = np.array(side['中线'][-1][1:])
                if np.linalg.norm(last-q[0,1:]) > .08:
                    continue
                merge = sh.LineString(np.array(side['中线'][-9:])[:,1:3])
                if sh.Point(pts[0,:2]).distance(merge) < .78:
                    start = 0
                    while sh.Point(pts[start,:2]).distance(merge) < .78:
                        start += 1
                    begin = pts[start-1]
                    for ray in np.linspace(begin,pts[start],32):
                        if sh.Point(ray[:2]).distance(merge) >= .775:
                            break
                    pts = np.vstack((ray,pts[start:])) if np.linalg.norm(ray-pts[start])>.02 else pts[start:]
            # Trim only where an extended approach deck supports both sides.
            for reverse in (False, True):
                if reverse:
                    pts = pts[::-1]
                for zdeck, rim in decks:
                    if abs(zdeck-pts[0,2]) > .2:
                        continue
                    if not rim.contains(sh.Point(pts[0,:2])):
                        continue
                    path = sh.LineString(pts[:8,:2])
                    overlap = path.intersection(rim.buffer(-.025))
                    if overlap.length < .02:
                        continue
                    along = np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1))]
                    cut = min(max(0,overlap.length-.045),along[-1]-.5)
                    meet = np.array([np.interp(cut,along,c) for c in pts.T])
                    pts = np.vstack((meet,pts[along>cut+.013]))
                if reverse:
                    pts = pts[::-1]
            fence(pts, 1.1, True)
        records.append([index, *q[0,1:], *q[-1,1:], b[-1], width, int(steps.sum()),
                        min(lengths[1:-1][~stair[1:-1]]), max(abs(high-low)/np.maximum(steps,1)*stair),
                        before])
    return records


def plate(poly, z, color):
    """Cross-cut boards share edges; a single skirt closes the outside."""
    hull = np.array(sh.orient_polygons(poly).exterior.coords[:-1])
    n = len(hull)
    i = np.arange(n)
    j = (i+1)%n
    f = np.vstack([np.c_[i, i+n, j], np.c_[i+n, j+n, j]])
    side = np.vstack((np.c_[hull, np.full(n,z)], np.c_[hull, np.full(n,z-.16)]))
    pages.add(side, f, BARK, False)

    def surface(geom, h, up, tone):
        tris = sh.get_parts(sh.constrained_delaunay_triangles(geom))
        if not len(tris):
            return
        xy = sh.get_coordinates(sh.orient_polygons(tris, exterior_cw=not up)).reshape(-1,4,2)
        xy = xy[:, :3].reshape(-1, 2)
        pages.add(np.c_[xy, np.full(len(xy), h)], np.arange(len(xy)).reshape(-1,3), tone, up)
    surface(poly, z-.16, False, BARK)
    x0,y0,x1,y1 = poly.bounds
    cuts = np.linspace(x0,x1, max(3, int(np.ceil((x1-x0)/.365))+1))
    for lo,hi in zip(cuts,cuts[1:]):
        piece = poly.intersection(sh.box(lo, y0-1, hi, y1+1))
        surface(piece, z, True, color+rng.uniform(-10, 10))


def terraces(homes, data):
    rings = {int(r['名'][2:]): Route(r, np.array(data['中心'][:2]), [])
             for r in data['走法'] if r['类']=='门前' and r['中线'][0][1:]==r['中线'][-1][1:]}
    assert len(rings) == 40
    bridge_ends = []
    for r in data['走法']:
        if r['类']=='木桥':
            for q in (r['中线'],r['中线'][::-1]):
                bridge_ends.append(np.asarray(q[:8])[:,1:])
    records = []
    for home in homes:
        pos = home['位置']
        frame = np.array([[*pos['往右'],0], [*pos['往屋里'],0], UP])
        offset = np.array([*pos['门面正中'], pos['一楼地板海拔']-.03])
        assert np.linalg.det(frame) > .999
        deck = home['外观']['门前']
        def world(xy):
            return np.array(xy)@frame[:2,:2]+offset[:2]
        poly = sh.Polygon(world(deck['边']))
        assert poly.is_valid
        stop = sh.Point(world(deck['门前的点']))
        door = sh.Point(world(home['里面'][0]['门'][0]['中']))
        entry = sh.LineString([door,stop])
        # Several free-standing homes put the door marker just beyond a bend in
        # the balustrade. Extend only the outer lip and bend its existing rail.
        rails = []
        lip = entry.buffer(.565, cap_style='flat').union(stop.buffer(.565, quad_segs=4))
        clear = entry.buffer(.57)
        for pt in deck.get('桥头', []):
            clear = clear.union(sh.Point(world(pt)).buffer(.72))
        if home['编号']==1110:
            # Side path 364 joins the porch along 5.18 metres at floor+13mm.
            # Return the original balustrade where the path itself begins.
            side = local_paths(data)[363]
            approach = Route(side, np.array(data['中心'][:2]), [])
            section = (approach.x >= 3.) & (approach.x <= 12.8)
            assert max(abs(approach.level(approach.x[section])-offset[2])) < .02
            border = np.vstack([approach.edges[0][section], approach.edges[1][section][::-1]])
            clear = clear.union(sh.Polygon(border).buffer(-.046))
        old_area = poly.area
        if home['编号']==1122:
            poly = poly.union(wing(data['走法'][484]))
        if home['编号']==1152:
            # The original apron projects across the final flight of bridge 479.
            # Let the treads bear on the flat header, not beneath a second floor.
            bridge = data['走法'][478]
            q = np.array(bridge['中线'])
            axis = unit(q[-1,1:3]-q[-2,1:3])
            edge = q[-1,1:3] - axis*(q[-1,0]-bridge['段'][-1][0]-.04)
            pocket = sh.LineString([edge-axis*2,edge]).buffer(.91,cap_style='flat')
            poly = poly.difference(pocket)
        poly = poly.union(lip)
        for strip in deck['栏杆']:
            line = sh.LineString(world(strip))
            if not home['木洞'] and line.distance(entry) < .545:
                direction = unit(np.array([stop.x-door.x,stop.y-door.y]))
                coords = np.array([line.interpolate(s).coords[0]
                          for s in np.arange(0,line.length,.10)]+[line.coords[-1]])
                dr = coords-np.array([stop.x,stop.y])
                along = dr@direction
                side = abs(dr@np.array([-direction[1],direction[0]]))
                move = np.maximum(0, np.sqrt(np.maximum(0,.58**2-side**2))-along)
                move *= np.clip((1.04-side)/.46,0,1)*np.clip((along+1.2)/.43,0,1)
                shifted = sh.LineString(coords+move[:,None]*direction).simplify(.012)
                if line.hausdorff_distance(shifted) <= 1.3:
                    line = shifted
                    poly = poly.union(line.buffer(.069,quad_segs=2))
            for part in sh.get_parts(line.difference(clear)):
                if part.length > .14:
                    rails.append(part)
        if poly.geom_type != 'Polygon':
            poly = max(poly.geoms,key=lambda g:g.area)
        poly = sh.Polygon(poly.exterior).simplify(.005)
        ring = rings.get(home['凹处编号'])
        if ring:
            # A ring is a low, solid disk. The private balcony often ends in
            # its middle. Guard only the actual fall boundary of their union.
            rim = sh.Polygon(ring.edges[ring.outer])
            outer = sh.Polygon(poly.union(rim).exterior)
            access = []
            for end in bridge_ends:
                if abs(end[0,2]-offset[2]) < .25 and outer.distance(sh.Point(end[0,:2])) < 1:
                    access.append(sh.LineString(end[:,:2]).buffer(.863))
            guard = outer.buffer(-.046).boundary.difference(sh.union_all(access))
            rails = [line for line in sh.get_parts(sh.line_merge(guard)) if line.length > .22]
            assert access and rails
        plate(poly, offset[2], np.array([163, 115, 69])+rng.uniform(-8, 8))
        damage = '栏杆的一段藤' in home['外观'].get('坏掉的','')
        for k,rail in enumerate(rails):
            fence(np.c_[np.array(rail.coords), np.full(len(rail.coords), offset[2])],
                  deck['栏杆高'], repair=damage and k == 0)
        if not home['木洞']:
            builder = Front(home)
            for item in deck['摆']:
                prop = item['东西']
                w,d,h = [item[key] for key in ('宽','深','高')]
                if prop == '装种子的布袋':
                    builder.tube([(0,0,h*t) for t in (0,.25,.66,.84,1)],
                                 min(w,d)*np.array([.38,.5,.35,.10,.22]), BIND, 9)
                    builder.tube([(0,0,.81*h),(0,0,.88*h)],min(w,d)*.145, VINE)
                elif prop == '磨颜料的石盘':
                    builder.vessel(0,0,0,min(w,d)*.47,h*.75,
                                   np.array([131,123,108]), np.array([144,67,49]))
                    builder.tube([(-.18*w,0,h*.65),(.27*w,0,h*.94)],.045,BARK)
                elif prop == '试颜色的木板':
                    builder.plank(0,0,h/2,w,d,h,HONEY)
                    for i, color in enumerate((HONEY,VINE,(149,90,61),(110,155,142))):
                        builder.plank((i-1.5)*w*.20,0,h,.15*w,.62*d,.006,color)
                else:
                    builder.porch({**item,'朝':-90.,'心':[0.,0.]})
                angle = np.radians(item['朝']+90)
                c,s = np.cos(angle), np.sin(angle)
                turn = np.array([[c,s,0],[-s,c,0],UP])@frame
                center = np.r_[world(item['心']),offset[2]]
                for solid, pieces in builder.geometry.items():
                    for v,f,col in pieces:
                        pages.add(v@turn+center, f, col, solid)
                    pieces.clear()
        gap = min([entry.distance(rail) for rail in rails] or [99])
        assert stop.distance(poly) < .001 and gap > .56
        records.append([home['编号'], home['凹处编号'], stop.x, stop.y, offset[2], poly.area,
                        stop.distance(poly), gap if rails else '', len(rails), int(damage),
                        len(deck['摆']) if not home['木洞'] else 0, poly.area-old_area])
    return records


S = np.array([.765,-.644])
T = np.array([.644,.765])


def axis(h):
    u = np.maximum(h, 0)/600.
    s = -30+150*u**1.7+26*np.sin(h/115.+.5)
    t = 30*np.sin(h/170.)-10*u
    return s[...,None]*S+t[...,None]*T


def envelope(origin):
    # Rebuild gushu14's cylindrical envelope from the actual playable bark.
    with Path('game/terrain/elder/trunk0.bin').open('rb') as fp:
        vertices = np.fromfile(fp, '<f4', int.from_bytes(fp.read(4),'little')//4)
    local = vertices.reshape(-1,3)[:,[0,2,1]]-origin
    h = local[:,2]
    v = local[:,:2]-axis(h)
    r = np.linalg.norm(v,axis=1)
    angle = np.degrees(np.arctan2(v@T,v@S))%360
    keep = (h>-2)&(h<636)&(r<330)
    cells = np.zeros((360,160))
    np.maximum.at(cells,(angle[keep].astype(int)%360,np.rint(h[keep]/4).astype(int).clip(0,159)),r[keep])
    for _ in range(6):
        cells = np.where(cells>0, cells, maximum_filter1d(
            maximum_filter1d(cells,3,axis=0,mode='wrap'),3,axis=1))
    return RegularGridInterpolator((np.arange(360),4*np.arange(160)), cells), local+origin


def lifts(data):
    origin = np.asarray(data['中心'])
    env, bark = envelope(origin)
    records = []
    for k,(a,low,high) in enumerate(data['藤篮']):
        rad = np.radians(a)
        normal = np.cos(rad)*S+np.sin(rad)*T
        r = env((a+np.linspace(-.5,.5,30),np.linspace(low,high,30))).max()+5.5

        def anchor(h,dr=0.):
            return origin+np.r_[axis(float(h))+(r+dr)*normal,h]
        z = low+(high-low)*(.24+.52*((.618*k+.42)%1))
        center = anchor(z)
        hub = anchor(high+6)
        # Find real upper bark instead of ending the hoist beam in air.
        crown = bark[bark[:,2] >= hub[2]-2]
        shoulder = crown[np.argmin(np.linalg.norm(crown-hub,axis=1))]
        heel = np.linalg.norm(shoulder-hub)
        tip = hub+.4*unit(hub-shoulder)
        ridge = .5*(tip+shoulder)+UP*(.065*heel)
        tube([tip, ridge, shoulder+.55*unit(shoulder-ridge)], [.31,.47+.009*heel,.73+.015*heel], BARK, 8)
        if heel>12:
            upper = crown[crown[:,2]>hub[2]+.32*heel]
            support = upper[np.argmin(np.linalg.norm(upper-hub,axis=1))]
            tube([hub, support], [.125,.29+.005*heel], VINE, 6)
        tube([anchor(h) for h in np.linspace(z+2.35,high+6,12)], .085, VINE, 6)
        tube([anchor(h,-1.4) for h in np.linspace(low,high+5.5,16)], .054, BARK, 5)
        t = np.arange(24)*2*np.pi/24
        ring = np.column_stack([np.cos(t),np.sin(t),t*0])
        tube([center-UP*.12,center], .929, BARK, 24, True)
        for radial in ring[::2]:
            tube([center+.89*radial,center+1.22*radial+UP*1.11], .052, VINE, 4)
        for radial in ring[::6]:
            tube([center+1.22*radial+UP*1.1, anchor(z+2.4)], .046, VINE, 5)
        for j,h in enumerate(np.linspace(.02,1.11,11)):
            rope = center+ring*(.89+.30*h+.031*np.cos(t*6+j*np.pi))[:,None]+UP*h
            tube(rope,.067 if j in (0,10) else .052,HONEY if j%2 else BIND,5,closed=True)
        tube([anchor(z+h) for h in (1.96,2.18,2.4)], [.06,.21,.034], (255,201,110,255), 9)
        records.append([a,low,high,r,*anchor(low),*anchor(high),*center,heel])
    return records


def report(name, title, rows):
    with (REPORT/(name+'.csv')).open('w', newline='', encoding='utf-8-sig') as fp:
        writer = csv.writer(fp,lineterminator='\n')
        writer.writerow(title.split())
        for row in rows:
            writer.writerow([round(float(v),4) if not isinstance(v, (int, str)) else v for v in row])


if __name__ == '__main__':
    REPORT.mkdir(parents=True, exist_ok=True)
    data = source('位置.json')
    homes = [r for g in ('公共屋子','住家','店') for r in source('屋子/房子/'+g+'.json')]
    spans = bridges(data)
    print('bridges',len(spans),flush=True)
    patios = terraces(homes, data)
    print('terraces',len(patios),flush=True)
    hoists = lifts(data)
    assert len(spans)==40 and len(patios)==176 and len(hoists)==9
    pages.name = 'spans_pending'
    pages.save().replace('game/terrain/elder/spans.bin')
    report('bridges','走法下标 起X 起Y 起Z 终X 终Y 终Z 长度 宽度 踏步数 最短中间平段 最大步高 含桥头最短平段',spans)
    report('entries','编号 凹处编号 门前X 门前Y 门前台面海拔 面积 门前点距台外 门前通道距栏杆 栏杆组数 浅藤修补 本页物件数 平台面积变化',patios)
    report('lifts','角度 相对低 相对高 半径 低X 低Y 低Z 高X 高Y 高Z 篮X 篮Y 篮Z 支点距离',hoists)
