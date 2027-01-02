"""South Cape cottages, in the u, v, z frame of 房子/南角.json.

jia.py passes the individual net spacing and thread gauge through to lao.js.
The limewashed walls are shared between the street and the interior scene.
"""
from math import atan2, ceil, cos, pi, sin, tau
from mesh import shade
from facades5 import Local

STONE, IRON, TRIM = 'a9a49a', '4a5254', 'f2ecdc'


def roof_net(f, length, span, eave, rise, overhang, end, nt):
    """Local X along the ridge, centred on its projection onto the floor."""
    half = length/2 + end + .12
    depth = span/2 + overhang + .12
    slope = rise/(span/2)
    cord = nt['颜色']
    edge = shade(cord, .75)
    floats = nt['浮球']
    glass = f.sub(key='FloatGlass')
    pitch = nt['网眼']
    r = nt['线粗']/2
    for sign in (-1, 1):
        def p(x, v, lift=0):
            return x, sign*v, eave + rise - slope*v + .09 + lift
        # Clip the two diagonal families to each of the two sloping sheets.
        count = ceil((half+depth)/pitch)
        for i in range(-count, count+1):
            k = i*pitch
            lo, hi = max(0., -half-k), min(depth, half-k)
            if hi-lo > .01:
                for direction in (-1, 1):
                    f.rod(p((lo+k)*direction, lo), p((hi+k)*direction, hi), r, cord, n=3)
        for x in (-half, half):
            f.rod(p(x, 0), p(x, depth), .022, edge, n=5)
        f.rod(p(-half, depth), p(half, depth), .022, edge, n=5)
        n = max(2, round(2*half/2.2))
        for i in range(n+1):
            x = (.5-i/n)*(2*half-.5)
            y = sign*(span/2+.035)
            z = eave-.75
            f.rod(p(x, 0, .02), p(x, depth, .02), .032, 'e0d0a6', n=5)
            f.rod(p(x, depth, .02), (x, y, z), .018, 'e0d0a6', n=4)
            f.ball(x, y, z, .052, IRON, n=4)
        n = max(2, round(2*half/floats['每隔']))
        for i in range(n+1):
            x, y, z = p(half*(2*i/n-1), depth)
            radius = floats['直径'][i%3]/2
            drop = .1+.03*(i%3)
            f.rod((x, y, z), (x, y, z-drop), .008, edge, n=3)
            glass.ball(x, y, z-drop-radius, radius, floats['颜色'][int(i%3 == 1)])


def slope_panel(f, half, y0, z0, y1, z1, thick, color):
    def corners(d):
        return [(-half, y0, z0-d), (half, y0, z0-d), (half, y1, z1-d), (-half, y1, z1-d)]
    a, b = corners(0), corners(thick)
    f.q(*a, color)
    f.q(*b[::-1], shade(color, .73))
    for i in range(4):
        f.q(a[i-1], b[i-1], b[i], a[i], shade(color, .85))


def roof(f, rect, mass, main, tile, wall, nt):
    u, v, U, V = rect
    along = mass['脊'] in ('u', '跟街平行')
    length, span = (U-u, V-v) if along else (V-v, U-u)
    g = f.sub((u+U)/2, (v+V)/2, 0, 0 if along else pi/2, 'Roofs')
    e, h = mass['檐口'], mass['升高']
    overhang = main['出檐']*(1 if mass is main else .8)
    end = main['山墙出檐']
    half = length/2 + end
    d = span/2 + overhang
    low = e - h*overhang/(span/2)
    for sign in (-1, 1):
        x = sign*length/2
        g.tri((x, -sign*span/2, e), (x, sign*span/2, e), (x, 0, e+h), wall)
        y0, z0, y1, z1 = (-d, low, 0, e+h) if sign == -1 else (0, e+h, d, low)
        slope_panel(g, half, y0, z0, y1, z1, main['厚'], tile)
        # Overlapping courses follow the actual pitch of the slate.
        courses = ceil(d/.34)
        for i in range(1, courses):
            y = sign*d*i/courses
            z = e+h+(low-e-h)*i/courses
            g.b(0, y, z+.003, 2*half, .027, .017, shade(tile, .86))
    g.b(0, 0, e+h+.03, 2*half+.02, .30, .16, 'efe9dc')
    if nt:
        roof_net(g, length, span, e, h, overhang, end, nt)


def opening(f, rec, paint, topo, goat=False, deep=False):
    w, h = rec['宽'], rec['高']
    if '底' not in rec:
        # The pivot sits at the inner reveal. The open plank lies along the wall.
        jamb = shade(paint, .82)
        for e in (-1, 1):
            # The outer stop steps back from the full-depth inner jamb.
            # Keep its inner edge clear of the existing swinging leaf.
            if deep:
                f.b(e*w/2, .262, h/2-.018, .064, .31, h-.036, jamb)
                f.b(e*(w/2+.021), .033, h/2-.018, .058, .152, h-.036, paint)
            else:
                f.b(e*w/2, .376, h/2, .064, .082, h, jamb)
        if deep:
            f.b(0, .262, h, w+.064, .31, .072, jamb)
            f.b(0, .033, h, w+.10, .152, .072, paint)
        else:
            f.b(0, .376, h, w+.064, .082, .072, jamb)
        f.b(0, .17, .004, w, .48, .022, STONE)
        opening = topo.entrance(f, w, h, 'wood')
        span = w-.079
        with opening.part(-span/2, .402, 1) as leaf:
            g = leaf.sub(span/2)
            g.b(0,0,h/2,span,.068,h-.088,paint)
            for i in range(1, 6):
                for face in (-1,1):
                    g.b(span*(i/6-.5),face*.034,h/2,.011,.006,h-.09,shade(paint,.76))
            for z in (.28,h-.28):
                g.b(-.125*span,.044,z,.744*span,.027,.073,IRON)
                leaf.rod((0,.025,z-.083),(0,.025,z+.083),.021,IRON,n=7)
            if goat:
                for k in range(9):
                    a,b = pi*(1.06+k*.097),pi*(1.06+(k+1)*.097)
                    g.rod((.126*cos(a),-.041,.62+.09*sin(a)),
                          (.126*cos(b),-.041,.62+.09*sin(b)),.009,shade(paint,.76),n=4)
                g.ball(-.025,-.037,.614,.1,shade(paint,.88),.085,.62)
            g.rod((.35*span,-.072,.98),(.35*span,.072,.98),.026,'c19859')
            for face in (-1,1):
                g.ball(.35*span,face*.068,.98,.039,'c19859')
        return
    if deep:
        # Split the glass at the muntin and seat each light in the frame.
        for e in (-1,1):
            f.sub(key='Pane5').panel(e*w/4, .16, .01, w/2-.026, h-.02, '9ac5cd')
    else:
        f.sub(key='Pane5').panel(0, .16, 0, w, h, '9ac5cd')
    for e in (-1, 0, 1):
        # Give the centre post a full rebate for the two meeting lights.
        # Keep the outer frame clear of the stone sill.
        if deep:
            f.b(w*e/2, .227 if e else .16, h/2, .06 if e else .082, .276 if e else .105, h+.045, TRIM)
        else:
            f.b(w*e/2, .16, h/2, .055 if e else .068, .085 if e else .105, h+.045, TRIM)
    for i in range(4):
        f.b(0, .153, h*i/3, w, .09, .042, TRIM)
    f.b(0, .13, -.025, w+.12, .48, .07, 'd0cabb')
    if rec.get('窗板'):
        color = rec['窗板']
        for e in (-1, 1):
            # A 160 mm hinge return sent the outer edge of the open
            # shutter into adjacent doorways. Hang at the actual reveal.
            x = e*(w*.75+.062)
            f.b(x, -.03, h/2, w/2, .06, h, color)
            for z in (.23, h-.26):
                f.b(x, -.071, z, w/2-.06, .03, .08, shade(color, .85))
                f.b(x-e*(w/4-.045), -.093, z, .08, .022, .05, IRON)


def walls(f, row, rect, index, height, color, topo):
    u, v, U, V = rect
    x = row['外观']
    interior = row['里面'][0]
    deep = row['编号'] == 12177
    shared = {'右':'W', '左':'E', '后':'S'}[row['旁边的块'][index-1]['在']] if index else None
    for face, a, b, k, angle, sign in (
            ('S', u, U, v, 0, 1), ('N', u, U, V, pi, -1),
            ('E', v, V, U, pi/2, 1), ('W', v, V, u, -pi/2, -1)):
        if face == shared:
            continue
        sn = face in 'SN'
        g = f.sub(0, k, 0, angle) if sn else f.sub(k, 0, 0, angle)
        windows = [q for q in x['窗']+x['门'] if q.get('块', 0) == index and q['面'] == face]
        if not index:
            for q in interior['内门']:
                if q['向'] == ('u' if sn else 'v') and abs(q['在']-(k+(.2 if face in 'SW' else -.2))) < .005:
                    windows.append(q)
        # Each jamb belongs to just one wall. Annexes use the main house
        # wall (and the door specified in 内门) on their common side.
        lo = a + (.4 if not sn and shared != 'S' else 0)
        hi = b - (.4 if not sn else 0)

        def panel(l, r, bottom, top):
            if r-l < .001 or top-bottom < .001:
                return
            mid = sign*(r+l)/2
            z = (top+bottom)/2
            if deep:
                # The painted inner face below closes the wall. A second
                # face just 1 mm behind it used to bleed through the paint.
                g.panel(mid, 0, bottom, r-l, top-bottom, color)
                for dx in (l, r):
                    if dx in (lo, hi):
                        dx *= sign
                        g.q((dx,0,bottom),(dx,.401,bottom),(dx,.401,top),(dx,0,top),color)
                for dz in (bottom, top):
                    g.q((l*sign,0,dz),(r*sign,0,dz),(r*sign,.401,dz),(l*sign,.401,dz),color)
            else:
                g.b(mid, .2, z, r-l, .4, top-bottom, color)
            if top-bottom > 2.4 and r-l > .38:
                for i in range(ceil((r-l)/.8)):
                    t = l+.08+i*.8
                    if r-t < .22:
                        break
                    y = .51+1.9*((i*.382+abs(k+mid))%1)
                    width = min(r-t-.035,.39)
                    g.panel(sign*(t+width/2), -.004, y, width, .135, shade(color, .982))
            if bottom == 0:
                g.b(mid, .17, .155, r-l, .44, .39, STONE)
                # Course joints with small changes in colour and relief.
                count = ceil((r-l)/.65)
                step = (r-l)/count
                for i in range(count):
                    xpos = mid+(i-(count-1)/2)*step
                    g.panel(xpos, -.054, .017, step-.014, .16, shade(STONE, .93+.04*(i%4)))
                    g.panel(xpos, -.056, .188, step-.012, .15, shade(STONE, .98+.035*(i%3)))
            g.panel(mid, .401, bottom, r-l, top-bottom, interior['墙色'])
        for q in sorted(windows, key=lambda t: t['中']):
            m, w, h, z = q['中'], q['宽'], q['高'], q.get('底', 0)
            l, r = m-w/2, m+w/2
            panel(lo, l, 0, height)
            panel(l, r, 0, z)
            panel(l, r, z+h, height)
            if deep:
                # Side returns belong only to the open part of this strip.
                for dx in (l*sign, r*sign):
                    g.q((dx,0,z),(dx,.401,z),(dx,.401,z+h),(dx,0,z+h),color)
            if '面' in q:
                opening(g.sub(sign*m, 0, z), q, x['门颜色'], topo, face=='S' and row['行']=='goat', deep)
            else:
                g.b(sign*m, .2, -.009, w, .4, .024, interior['地面'].split()[-1])
            lo = r
        panel(lo, hi, 0, height)


def lamp(f, x, y, z):
    f.sub(key='PorchLight').rod((x, y, z), (x, y, z+.24), .09, 'ffdc95')
    f.rod((x, y, z+.24), (x, y, z+.32), .12, IRON, .03)
    f.rod((x, 0, z+.3), (x, y, z+.3), .015, IRON)


def porch(f, pr, tile, wall, topo, occupied):
    u, v, U, V = pr['范围']
    low, top, paint = pr['矮墙'], pr['高'], pr['框']
    side = 1 if pr['门']['面']=='E' else -1
    f.b((u+U)/2, (v-.1)/2, -.6, U-u+.2, -v+.1, 1.2, STONE)
    slope_panel(f.sub((u+U)/2), (U-u)/2+.12, v-.11, top+.08, .02, top+.43, .08, tile)
    for axis in (0, -1, 1):
        g = f.sub((u+U)/2, v) if not axis else f.sub(U if axis>0 else u, v/2, 0, axis*pi/2)
        width = -v if axis else U-u
        intervals = [(-width/2, width/2)]
        if axis == side:
            d = pr['门']
            m = side*(d['中']-v/2)
            intervals = [(-width/2, m-d['宽']/2), (m+d['宽']/2, width/2)]
            g.b(m, .03, (top+d['高'])/2, d['宽'], .065, top-d['高'], paint)
        for a, b in intervals:
            mid, w = (a+b)/2, b-a
            g.b(mid, .048, low/2, w, .096, low, wall)
            g.sub(key='Glass').panel(mid, .05, low, w, top-low, 'abd5db')
            g.b(mid, .04, low, w, .12, .068, paint)
            n = ceil(w/.58)
            for i in range(n+1):
                dx = a+i*w/n
                h = top+.35*(.5+axis*dx/width) if axis else top
                g.b(dx, .04, (low+h)/2, .062, .083, h-low, paint)
        if axis != side:
            g.b(0, .034, low+(top-low)*.62, width, .075, .05, paint)
        g.b(0, .034, top, width, .09, .078, paint)
        if axis:
            g.sub(key='Glass').tri((-axis*width/2,.05,top),(axis*width/2,.05,top),(axis*width/2,.05,top+.35),'abd5db')
    # Leave room for the crate/tray on porches with a display next to the jamb.
    if occupied:
        side = -side
    d = pr['门']
    frame = f.sub(d['在'],d['中'],0,pi/2 if d['面']=='E' else -pi/2)
    opening = topo.entrance(frame, d['宽'], d['高'], 'porch')
    span = d['宽']-.073
    with opening.part(side*span/2,-.037,side) as leaf:
        g = leaf.sub(-side*span/2)
        g.b(0,0,1.04,span,.055,2.024,paint)
        for z in (.23,1.84):
            leaf.rod((0,0,z-.062),(0,0,z+.062),.018,IRON)
        for face in (-1,1):
            g.ball(-side*(span/2-.115),face*.054,1.,.046,'b08c53')
    f.b(u+.9,v+.125,1.78,1.27,.06,.064,'936848')
    for i, c in enumerate(('e0b23c','3f6f7c','e0b23c')):
        x = u+.45+.45*i
        f.rod((x,v+.12,1.78),(x,v+.2,1.75),.022, IRON)
        f.rod((x,v+.2,.95),(x,v+.2,1.75),.114,c,.06)
        f.ball(x,v+.2,1.71,.1,c,1,.9)
    for i in range(4):
        x, c = u+.4+(i//2)*.55+(i%2)*.13, 'c8503c' if i<2 else '3a4a44'
        f.rod((x,v+.25,.04),(x,v+.25,.32),.055,c,.06)
        f.ball(x,v+.2,.065,.062,c,1.75,.9)
    lamp(f, (u+U)/2, -.54, 1.97)


def entry(f, row, topo):
    pos, x = row['位置'], row['外观']
    pr = x.get('玻璃门廊')
    if pr:
        side = 1 if pr['门']['面']=='E' else -1
        mid = pr['门']['在']+side*.75
    else:
        mid = x['门'][0]['中']
    if cp := x.get('门檐'):
        w, d, z, m = cp['宽'], cp['伸出'], cp['高'], cp['中']
        f.b(m,-d/2,z+.09,w,d,.08,'8f939a')
        for e in (-1,1):
            u = m+e*(w/2-.15)
            f.rod((u,0,z-.35),(u,-d+.1,z+.05),.025,IRON)
    if lp := x.get('门灯'):
        lamp(f, lp['中'], -.18, lp['高'])
    if road := pos.get('门前路'):
        n, h, depth, w = road['级数'], road['每级高'], road['每级深'], road['宽']
        start = road['长']-n*depth
    elif pos['门前台阶']:
        n, depth, w = pos['门前台阶'], .34, 1.4
        start = 1.4 if pr else .34
        h = (f.h-topo.ground(*f.at(mid, -start-depth*n)[:2]))/n
    else:
        return
    base = max(1., h*n+.15)
    f.b(mid,-start/2,-base/2,w,start,base,STONE)
    for i in range(n):
        f.b(mid,-start-(i+.5)*depth,-base/2-(i+1)*h,w,depth,base,shade(STONE, .98 if i%2 else 1))


def props(f, items, topo, landing):
    for item in items:
        u, w, name = item['从'], item['宽'], item['东西']
        # Preserve surveyed horizontal spans. Limit depth next to a porch door.
        compact = landing is not None and 0 < u-landing < .3
        # Keep the props at the specified z=0 even where the street sits
        # below the entry. Continue the uncovered stone footing under them.
        depth = .36 if compact else .63 if '竹匾' in name else .49 if '海石竹' in name else .57
        base = max(.15, max(f.h-topo.ground(*f.at(a,b)[:2])+.08
                             for a in (u,u+w/2,u+w) for b in (-depth,0)))
        f.b(u+w/2,-depth/2,-base/2,w,depth,base,STONE)
        if '船桨' in name:
            for i in range(4):
                t = u+.1+i*.22
                f.rod((t,-.45,0),(t+.08,-.06,2.1+i*.12),.022,'b58d5e')
                if i<2:
                    f.b(t,-.47,.225,.16,.06,.45,'4f8a8a')
        elif '浮球' in name:
            if compact:
                f.b(u+w/2,-.195,.2,w,.29,.4,'a5835c')
                for h in (.06,.33):
                    f.b(u+w/2,-.346,h,w,.024,.048,'836246')
                for i in range(6):
                    f.sub(key='FloatGlass').ball(u+.13+.2*(i%3),-.255+.125*(i//3),.45,.08,'9fd6c8' if i%2 else '8fc0da')
                continue
            f.b(u+w/2,-.315,.2,w,.47,.4,'a5835c')
            for h in (.06,.33):
                f.b(u+w/2,-.556,h,w,.024,.048,'836246')
            for i in range(6):
                f.sub(key='FloatGlass').ball(u+.13+.2*(i%3),-.42+.22*(i//3),.45,.11,'9fd6c8' if i%2 else '8fc0da')
        elif '竹匾' in name:
            if compact:
                for a in (.05,w-.4):
                    f.b(u+a+.175,-.196,.225,.35,.31,.45,'a5835c')
                f.ball(u+w/2,-.196,.478,.51,'d2b074',.34,.07,n=14)
                for i in range(5):
                    f.ball(u+w/2-.3+.15*i,-.196,.53,.032,'a4bdc5',3.4,.9,n=4)
                continue
            for a in (.05,w-.4):
                f.b(u+a+.175,-.375,.225,.35,.45,.45,'a5835c')
            t = u+w/2
            f.rod((t,-.42,.46),(t,-.42,.51),.5,'d2b074',n=14)
            for i in range(5):
                f.ball(t-.3+.15*i,-.6,.54,.032,'a4bdc5',3.4,.9,n=4)
        elif '海石竹' in name:
            t = u+.2
            f.rod((t,-.25,0),(t,-.25,.28),.15,'c0785a',.19)
            f.ball(t,-.25,.34,.19,'719764',1,.7)
            for i in range(22):
                z, r = .39+.075*sin(i*2.2), .16*(1-i/26)
                f.ball(t+r*cos(i*2.4),-.25+r*sin(i*2.4),z,.036,'d98aa0',n=4)


def build(row, topo):
    pos, x = row['位置'], row['外观']
    f = Local(*pos['门面正中'], pos['一楼地板海拔'], atan2(*pos['往右'][::-1]), 'Walls')
    main = x['屋顶']
    wall, tile = x['墙料'].split()[-1], main['料'].split()[-1]
    nt = x.get('屋顶的渔网')
    for i, mass in enumerate([main]+x['块屋顶']):
        rect = mass['范围'] if i else [-row['宽']/2,0,row['宽']/2,row['深']]
        u,v,U,V = rect
        base = max(1.2, max(f.h-topo.ground(*f.at(a,b)[:2])+.16 for a in (u,U) for b in (v,V)))
        f.b((u+U)/2,(v+V)/2,-base/2-.03,U-u+.1,V-v+.1,base,STONE)
        walls(f, row, rect, i, mass['檐口'], wall, topo)
        roof(f, rect, mass, main, tile, wall, nt if nt and (not i or nt['重一点']) else None)
    for ch in x['烟囱']:
        g = f.sub(ch['u'],ch['v'])
        w,d,h,e = ch['宽'],ch['深'],ch['顶'],main['檐口']
        g.b(0,0,(e+h)/2,w,d,h-e,wall)
        g.b(0,0,h+.05,w+.14,d+.14,.1,'cfc8b6')
        g.rod((0,0,h+.1),(0,0,h+.5),.13,'c0785a',.1)
        g.rod((0,0,h+.5),(0,0,h+.506),.07,'483733')
    landing = None
    if pr := x.get('玻璃门廊'):
        if pr['门']['面']=='E':
            landing = pr['门']['在']
        occupied = landing is not None and any(0 < it['从']-landing < .3 for it in x['门口的东西'])
        porch(f, pr, tile, wall, topo, occupied)
    entry(f, row, topo)
    props(f, x['门口的东西'], topo, landing)
    verge(f, row, topo)


def verge(f, row, topo):
    """Sparse blades along surveyed garden boundaries near the front wall."""
    import json
    import numpy as np
    import shapely as sh
    from random import Random
    from mesh import Frame
    if not hasattr(topo, 'verges'):
        data = json.loads((topo.D / '城外/格子/C6/地块.geojson').read_bytes())
        def polygons(kind):
            return [sh.geometry.shape(o['geometry']) for o in data['features']
                    if o['properties']['kind'] in kind]
        topo.verges = sh.STRtree(polygons(('garden',)))
        topo.courts = sh.STRtree(polygons(('dvs','pkwalk','walk')))
    terrain = topo.verges
    front = sh.Point(f.x,f.y).buffer(6)
    yards = terrain.geometries[terrain.query(front)]
    if not len(yards):
        return
    lawn = min(yards, key=lambda p:p.distance(sh.Point(*f.at(0,-.46)[:2])))
    if lawn.distance(sh.Point(f.x,f.y)) > .8:
        return
    hard = topo.courts.geometries[topo.courts.query(front)]
    margin = sh.union_all([lawn.boundary]+[p.boundary for p in hard])
    # Sample from the same one-metre triangles as the relief mesh.
    rng = Random(row['编号'])
    count = round(row['宽']*210)
    u = np.array([rng.uniform(-row['宽']/2,row['宽']/2) for _ in range(count)])
    v = np.array([rng.uniform(-3.7,-.14) for _ in range(count)])
    x,y,_ = f.at(u,v,0)
    test = sh.points(x,y)
    dist = sh.distance(test,margin)
    keep = (dist < .27) & sh.contains(lawn,test)
    keep &= np.abs(u-row['外观']['门'][0]['中'])>.53
    porch = row['外观'].get('玻璃门廊')
    if porch:
        a,b,c,d=porch['范围']
        keep &= (v < b-.2) | (u<a-.15) | (u>c+.15)
    if len(hard):
        keep &= ~sh.contains(sh.union_all(hard),test)
    z = topo.ground(x[keep],y[keep])
    mesh = Frame(key='Garden')
    for a,b,h,edge in zip(x[keep],y[keep],z,dist[keep]):
        height = rng.uniform(.045,.12)*(1.-edge*1.55)
        for i in range(3):
            angle = rng.random()*pi*2.
            dx,dy = .019*cos(angle),.019*sin(angle)
            long = rng.uniform(1.2,3.1)
            tip = (a+dy*long,b-dx*long,h+.032+height*rng.uniform(.65,1.12))
            mesh.tri((a-dx,b-dy,h-.025),(a+dx,b+dy,h-.025),tip,
                     rng.choice(('91b258','8ca546','a7be66','b5c564','738b44')))
