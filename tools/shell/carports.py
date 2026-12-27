"""Shell Island parking courts and the four palm-leaf carports, in survey metres."""
from math import atan2, ceil, cos, pi, sin, tau
from random import Random

import shapely as sh

from mesh import Frame, shade


IVORY = 'fff5d9'
BEAM = '945e39'
IRON = '40504d'
BLUE = '356588'


def height(f, ground, x, y):
    return ground(*f.at(x, y)[:2]) - f.h


def inlay(f, ground, shape, z, color):
    # Short segments follow the sloping seaside court. Tile wide fills first.
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(sh.segmentize(shape, .39))):
        points = list(sh.orient_polygons(tri).exterior.coords)[:3]
        f.tri(*[(x, y, height(f, ground, x, y) + z) for x, y in points], color)


def edging(f, ground, line, width, z, color, rng):
    # The sand falls 40 cm across some stalls. Embed both ends of each stone.
    count = ceil(line.length / .56)
    step = line.length / count
    for i in range(count):
        a, b = (line.interpolate(t) for t in (step*i+.009, step*(i+1)-.009))
        angle = atan2(b.y-a.y, b.x-a.x)
        dx, dy = -sin(angle)*width/2, cos(angle)*width/2
        points = [(p.x+dx*s, p.y+dy*s) for p, s in ((a,-1), (b,-1), (b,1), (a,1))]
        top = [(x, y, height(f, ground, x, y)+z) for x, y in points]
        hue = shade(color, rng.uniform(.92, 1.04))
        f.q(*top, hue)
        for j, p in enumerate(top):
            q = top[j-1]
            f.q((*q[:2], q[2]-z-.09), (*p[:2], p[2]-z-.09), p, q, shade(hue,.85))


def accessible(f, ground):
    # Follow the bayh symbol in the map, including its striped transfer space.
    for i in range(11):
        for j in range(15):
            x, y = -2.11+i*.382, -3.06+j*.408
            inlay(f, ground, sh.box(x, y, x+.382, y+.408), .032, '507e9e')
    stripes = [sh.box(1.13, -3.06, 1.24, 3.06)]
    for i in range(9):
        y = -2.89+i*.64
        stripes.append(sh.LineString([(1.26,y), (2.07,y+.49)]).buffer(.062, cap_style=2))
    wheel = sh.LineString([(-.45+.75*cos(.2+i*.15), .5+.75*sin(.2+i*.15))
                           for i in range(29)])
    body = sh.LineString([(-.55,-1.08), (-.45,.4), (.3,.4), (.6,1.2)])
    glyph = sh.union_all(stripes + [wheel.buffer(.096), body.buffer(.099),
                                    sh.Point(-.55,-1.51).buffer(.28, quad_segs=6)])
    inlay(f, ground, glyph, .054, IVORY)


def bay(f, ground, assisted, boundaries, rng):
    if assisted:
        accessible(f, ground)
    for x in (-2.2, 2.2):
        point = sh.Point(f.at(x, 0)[:2])
        # Positions are rounded to decimetres. Lay each shared line only once.
        if any(point.distance(p) < .16 for p in boundaries):
            continue
        boundaries.append(point)
        edging(f, ground, sh.LineString([(x,-3.15), (x,3.15)]), .16, .048, IVORY, rng)
    edging(f, ground, sh.LineString([(-2.1,3.15),(2.1,3.15)]), .16, .048, IVORY, rng)
    x = -.45 if assisted else 0
    stop = f.sub(x, 2.45, height(f, ground, x, 2.45))
    stop.b(0, 0, .036, 2.10, .27, .23, 'b6a992', True)
    stop.b(0, 0, .157, 2.04, .20, .044, 'e2d7bd')
    for s in (-1,1):
        stop.b(s*.76, 0, .156, .235, .214, .06, 'edac47')
        stop.rod((s*.48,0,.176), (s*.48,0,.19), .04, IRON)


def post(f, ground, x, y, head):
    foot = height(f, ground, x, y)
    f.b(x, y, foot+.08, .30, .30, .31, '95856f', True)
    f.b(x, y, (foot+head)/2, .177, .177, head-foot, BEAM, True)
    for z in (foot+.25, head-.14):
        f.b(x, y, z, .19, .19, .079, IRON)


def solar(f, ground, count, boundaries):
    # One continuous pitched roof. Low beam clears even the highest end by 3 m.
    width = count*4.4
    # Keep the panels centred on solcan. The surveyed bay lines differ from
    # the panel joints by up to 11 cm, so register the uprights separately.
    lines = [(p.x-f.x)*f.c + (p.y-f.y)*f.s for p in boundaries]
    edges = [min(lines, key=lambda x: abs(x-(i*4.4-width/2))) for i in range(count+1)]
    assert len(set(edges))==len(edges)
    low = max(height(f, ground, x, y) for x in edges for y in (-2.5, 2.5)) + 3.04
    def plane(x, y, z=0):
        return x, y, low+.42+.139*(2.5-y)+z
    for y in (-1.96, 1.88):
        head = plane(0, y, -.18)[2]
        f.b(0, y, head-.109, width+.32, .19, .218, 'b27b4b')
        for x in edges:
            post(f, ground, x, y, head-.19)
    for x in edges:
        f.rod(plane(x,-2.48,-.094), plane(x,2.48,-.094), .117, BEAM, n=6)
    def sheet(x, y, w, d, z, color):
        f.q(plane(x,y,z), plane(x+w,y,z), plane(x+w,y+d,z), plane(x,y+d,z), color)
    sheet(-width/2-.10, -2.51, width+.20, 5.02, 0, 'aebbb7')
    for s in (-1,1):
        x, y = s*(width/2+.09), 2.5*s
        f.rod(plane(x,-2.51), plane(x,2.51), .064, IRON)
        f.b(0, y, plane(0,y)[2], width+.21, .086, .134, IRON)
    for i in range(count*4):
        for j in range(3):
            x, y = -width/2+i*1.1+.027, -2.46+j*1.64
            sheet(x,y,1.046,1.584,.025, '294574' if (i+2*j)%3 else '345682')
            sheet(x+.516,y,.015,1.584,.039, '718ba0')
            for k in range(1,4):
                sheet(x,y+k*.394,1.046,.014,.039, '567895')


def carport(f, ground, rng):
    # The map's cport_w spans 5.9 x 3.5 m. Keep the eaves under the house eaves.
    beam = max(height(f, ground, x, y) for x in (-2.4,2.4) for y in (-1.42,1.42))+2.42
    for s in (-1,1):
        y = s*1.42
        for x in (-2.4,2.4):
            post(f, ground, x, y, beam)
            f.rod((x,y,beam-.49), (x*.75,y,beam), .082, BEAM)
        f.b(0,y,beam,5.71,.16,.176,'ae7444')
        for i in range(-3,4):
            x = .87*i
            f.rod((x,0,beam+.71), (x,1.69*s,beam+.05), .071, BEAM)
        # Overlapping palm mats with uneven lower edges and a split fringe.
        for row in range(4):
            for i in range(28):
                x = -2.94+i*.21
                t = row*.396
                def leaf(u,v,dz=0):
                    return x+u, s*v, beam+.92-v*.395-row*.021+dz
                tip = t+rng.uniform(.48,.55)
                color = shade('c1975c',rng.uniform(.87,1.09))
                a,b = leaf(0,t),leaf(.221,t)
                c,d = leaf(.221,tip),leaf(0,tip-.024)
                f.q(a,b,c,d,color)
                mid = leaf(.11,tip-.012)
                f.tri(mid,d,leaf(.07,tip+.043,-.11),shade(color,.91))
                f.tri(c,mid,leaf(.186,tip+.034,-.075),shade(color,.86))
                if row==3:
                    f.q(c,d,leaf(0,tip-.12,-.16),leaf(.221,tip-.12,-.16),'90653b')
    f.rod((-2.97,0,beam+.92),(2.97,0,beam+.92),.097,'ae8149',n=9)


def equipment(f, kind):
    if kind=='psign':
        f.rod((0,0,-.16),(0,0,2.46),.073,BEAM,solid=True)
        f.b(0,0,2.11,1.10,.13,.84,IVORY)
        for s in (-1,1):
            face = f.sub(0,0,2.11,pi if s<0 else 0)
            face.b(0,.069,0,1.024,.03,.768,BLUE)
            # Car pictogram on both faces. No lettering.
            face.b(0,.091,-.055,.69,.023,.164,IVORY)
            face.b(0,.091,.108,.48,.023,.184,IVORY)
            face.b(0,.108,.105,.36,.018,.096,BLUE)
            for x in (-.219,.219):
                face.b(x,.099,-.181,.106,.025,.102,IVORY)
                face.rod((x,.109,-.052),(x,.121,-.052),.047,BLUE,n=10)
    elif kind=='paypost':
        f.b(0,0,.369,.317,.34,.814,IRON,True)
        f.b(0,0,1.166,.636,.467,.914,BLUE,True)
        f.b(0,0,1.644,.745,.617,.081,'e2c57e')
        f.b(0,.246,1.336,.51,.083,.356,IRON)
        f.b(0,.292,1.336,.413,.019,.26,'acd4ce')
        f.b(-.073,.245,.967,.31,.04,.079,'283535')
        f.rod((.182,.245,1.011),(.182,.272,1.011),.062,'efad42',n=12)
    else:
        f.rod((0,0,-.1),(0,0,1.44),.201,'428477',.188,n=12,solid=True)
        f.rod((0,0,1.378),(0,0,1.529),.203,IVORY,.149,n=12)
        f.b(0,-.184,1.142,.224,.054,.374,IRON)
        f.b(0,-.217,1.221,.17,.017,.089,'8cdca7')
        cable = [(.122,-.146,1.32),(.24,-.23,1.24),(.28,-.23,.54),
                 (.194,-.26,.323),(.034,-.26,.292),(-.124,-.24,.424),(-.117,-.23,.898)]
        for a,b in zip(cable,cable[1:]):
            f.rod(a,b,.026,'263733')
        f.rod(cable[-1],(0,-.236,1.025),.059,IVORY)


def court(f, ground, sand, throat, beds, rng):
    boundary = sand.simplify(.05).boundary.difference(throat.buffer(.42))
    for line in sh.get_parts(sh.line_merge(boundary)):
        edging(f, ground, line, .186, .094, 'b39875', rng)
    for bed in beds:
        outline = bed.simplify(.068)
        edging(f, ground, outline.exterior, .168, .17, 'a28b6a', rng)
        a,b,c,d = bed.bounds
        for i in range(ceil(c-a)):
            for j in range(ceil(d-b)):
                tile = outline.intersection(sh.box(a+i,b+j,a+i+1,b+j+1))
                if tile.area>.0001:
                    inlay(f, ground, tile, .093, '7e874c')
        # Low ground cover around the survey's existing trees.
        for _ in range(ceil(bed.area*2.3)):
            x,y = rng.uniform(a,c),rng.uniform(b,d)
            if not bed.contains(sh.Point(x,y)):
                continue
            z = height(f, ground, x,y)
            for j in range(8):
                t = tau*j/8+rng.random()*.3
                u,v = .34*cos(t),.34*sin(t)
                f.q((x,y,z), (x+.5*u-.27*v,y+.5*v+.27*u,z+.22),
                    (x+u,y+v,z+rng.uniform(.11,.46)),(x+.5*u+.27*v,y+.5*v-.27*u,z+.16),
                    rng.choice(['66833a','749849','99ad54','4e7946']))
            if rng.random()<.27:
                f.ball(x,y,z+.31,.083,rng.choice(['ed9c43','ffe2a7','ec8862']),rz=.67,n=4)
    # Larger shell fragments over the shader's finer crushed shell aggregate.
    a,b,c,d = sand.bounds
    for _ in range(ceil(sand.area*2.8)):
        x,y = rng.uniform(a,c),rng.uniform(b,d)
        if not sand.contains(sh.Point(x,y)):
            continue
        z = height(f, ground, x,y)+.013
        r = rng.uniform(.026,.076)
        f.tri((x-r,y,z),(x+r*.6,y-r,z),(x+r,y+r*.63,z+.007),
              rng.choice(['f6e7cd','e4c898','efccae','c7ad87']))


def build(features, ground):
    rng = Random(7302)
    props = list(features('小物件'))
    plots = [(p['kind'],g.buffer(0)) for p,g in features('地块')
             if p['kind'] in ('sandp','parking','pkisle')]
    exclusion = [g for k,g in plots if k in ('sandp','parking')]
    for i,(k,sand) in enumerate(plots):
        if k!='sandp':
            continue
        key = 'Parking%d'%i
        throat = min((g for kind,g in plots if kind=='parking'),key=sand.distance)
        beds = [g for kind,g in plots if kind=='pkisle' and sand.intersects(g)]
        court(Frame(key=key), ground, sand, throat, beds, rng)
        fixtures = [(p['kind'],Frame(g.x,g.y,ground(g.x,g.y),p['angle'],key))
                    for p,g in props if p['kind'] in ('bayh','bayg','solcan','psign','giveway',
                                                     'paypost','evpost','arrow')
                    and sand.distance(g)<.65]
        canopies = [f for kind,f in fixtures if kind=='solcan']
        assert len(canopies) in (2,4) and len(beds)==3
        x,y = (sum(row)/len(row) for row in zip(*[(f.x,f.y) for f in canopies]))
        boundaries = []
        for kind,f in fixtures:
            if kind in ('bayg','bayh'):
                bay(f,ground,kind=='bayh',boundaries,rng)
            elif kind=='giveway':
                for j in range(6):
                    u = j-2.5
                    inlay(f,ground,sh.Polygon([(u-.431,.35),(u,-.35),(u+.431,.35)]),.038,IVORY)
            elif kind=='arrow':
                arrow = sh.Polygon([(-1.28,-.13),(.24,-.13),(.24,-.56),(1.36,0),
                                    (.24,.56),(.24,.13),(-1.28,.13)])
                inlay(f,ground,arrow,.038,IVORY)
            elif kind in ('psign','paypost','evpost'):
                equipment(f,kind)
        solar(Frame(x,y,ground(x,y),canopies[0].a,key),ground,len(canopies),boundaries)
    for i,(p,g) in enumerate(props):
        if p['kind']=='cport_w':
            f = Frame(g.x,g.y,ground(g.x,g.y),p['angle'],'Carport%d'%i)
            carport(f,ground,rng)
            exclusion.append(sh.Polygon([f.at(x,y)[:2] for x,y in
                                        ((-2.95,-1.75),(2.95,-1.75),(2.95,1.75),(-2.95,1.75))]))
    return sh.union_all(exclusion)
