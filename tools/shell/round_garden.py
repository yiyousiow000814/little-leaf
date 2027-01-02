"""Add the surveyed oyster walls and a few hand-placed scenes in clear yard corners."""
import json
from math import cos, hypot, sin, tau
from random import Random

import shapely as sh
from mesh import shade


def _layer(D, name):
    data = json.loads((D / '地图' / (name + '.geojson')).read_bytes())
    return [(r['properties'], sh.geometry.shape(r['geometry'])) for r in data['features']]


def _wall(f, line, height, thick, h, rng):
    # Mitre the cross sections at bends. All detail uses the same grade as the coping.
    xy = list(line.segmentize(.63).coords)
    normals = []
    stations = []
    for (x, y), (u, v) in zip(xy, xy[1:]):
        length = hypot(u-x, v-y)
        normals.append(((y-v)/length, (u-x)/length))
    for i, (x, y) in enumerate(xy):
        a, b = normals[max(0, i-1)]
        c, d = normals[min(i, len(normals)-1)]
        m = 1 + a*c + b*d
        stations.append((x, y, height(x, y), (a+c)/m, (b+d)/m))

    def pt(i, offset, z):
        x, y, g, u, v = stations[i]
        return x+offset*u, y+offset*v, g+z

    # Coral limestone plinth, shell mortar, projecting chamfered cap.
    w = thick/2
    profile = [(w-.013, -.16), (w-.013, .14), (w-.04, .18), (w-.04, h-.135),
               (w, h-.105), (w, h-.035), (w-.034, h)]
    colors = ('857c68', 'b1a089', '968b78', 'b6a58c', 'cfbc9c', 'e7d8b9')
    for i in range(len(xy)-1):
        tone = rng.uniform(.93, 1.04)
        for side in (-1, 1):
            j, k = (i, i+1) if side < 0 else (i+1, i)
            for ((a, z), (b, t)), color in zip(zip(profile, profile[1:]), colors):
                f.q(pt(j, side*a, z), pt(k, side*a, z), pt(k, side*b, t),
                    pt(j, side*b, t), shade(color, tone), True)
        f.q(pt(i, -w+.034, h), pt(i+1, -w+.034, h), pt(i+1, w-.034, h),
            pt(i, w-.034, h), shade('ddceac', tone), True)
    for i, s in ((0, 1), (-1, -1)):
        for ((a, z), (b, t)), col in zip(zip(profile, profile[1:]), colors):
            f.q(pt(i, s*a, z), pt(i, -s*a, z), pt(i, -s*b, t), pt(i, s*b, t), col, True)

    # Cupped valves with broad scalloped lips, uneven dark rims and a narrow hinge.
    shells = 0
    palette = ('e5dcc6', 'd6cbb7', 'f0dfc3', 'cbc9c1', 'edd4bc', 'c5baac', 'd7d3c8')
    shape = ((-.32,-.92),(.33,-1),(.95,.16),(.82,.73),(.15,1),(-.7,.87),(-.94,.33))
    for side in (-1, 1):
        for row in range(5):
            count = max(1, round(line.length/rng.uniform(.19, .228)))
            step = line.length/count
            j = 0
            start = 0
            for k in range(count+(row%2)):
                a = max(0, (k-.5*(row%2))*step)
                b = min(line.length, (k+1-.5*(row%2))*step)
                s = (a+b)/2
                while True:
                    x, y, z, nx, ny = stations[j]
                    u, v, t, ax, ay = stations[j+1]
                    length = hypot(u-x,v-y)
                    if s <= start+length:
                        break
                    start += length
                    j += 1
                q = (s-start)/length
                x, y, z = x+(u-x)*q, y+(v-y)*q, z+(t-z)*q
                nx, ny = nx+(ax-nx)*q, ny+(ay-ny)*q
                z += .29+row*.216+rng.uniform(-.012,.012)
                lean = rng.uniform(-.21,.21)
                def valve(dx, dz, depth):
                    offset = side*(w-.04+depth)
                    dx = (dx+lean*dz)*(b-a)*.48
                    return x+offset*nx-side*dx*ny, y+offset*ny+side*dx*nx, z+.111*dz
                lip, edge = [], []
                for dx, dz in shape:
                    dz *= rng.uniform(.86, 1.07)
                    edge.append(valve(dx, dz, -.007))
                    lip.append(valve(dx*.84, dz*.86, rng.uniform(.021,.039)))
                mid = valve(0, -.19, rng.uniform(.008,.018))
                color = rng.choice(palette)
                for n in range(len(shape)):
                    # Local horizontal follows side * normal rotated by +90 degrees.
                    f.q(edge[n-1], edge[n], lip[n], lip[n-1], shade(color, .7 if n<3 else .88))
                    f.tri(lip[n-1], lip[n], mid, shade(color, (.84,.95,.99,1.03,.94,.88,.91)[n]))
                shells += 1
    return shells


# Checked against both the plan and existing meshes. No replacement of survey props.
_SITES = (
    ('net', 5730.838, 15921.070, -1.493),
    ('net', 5824.865, 15944.774, -.862),
    ('net', 5972.168, 15891.869, -1.538),
    ('boxes', 5836.631, 15974.093, 4.043),
    ('boxes', 5873.699, 15973.657, -2.324),
    ('boxes', 5791.577, 15962.352, 1.515),
    ('wash', 5925.982, 15847.322, -.109),
    ('wash', 5948.383, 15928.090, -1.653),
    ('wash', 5852.787, 15868.247, -5.678),
)


def _line(f, height, wash, variant):
    high = 1.97 if wash else 1.63
    for x in (-1.55, 1.55):
        base = height(*f.at(x, 0)[:2])-f.h-.09
        f.rod((x,0,base), (x,0,high+.14), .061, '84613e', .049, solid=True)
        for z in (high-.028, high, high+.028):
            f.rod((x,0,z), (x,0,z+.023), .062, 'cab387')
    def span(u, v=0):
        sag = 4*u*(1-u)
        return (3.1*u-1.55, .1*v*sin(10*u+variant),
                high-sag*(.14 if wash else .26)-v*(1.07-.14*sag))
    for i in range(20):
        f.rod(span(i/20), span((i+1)/20), .013, 'a58c61', n=5)
    if wash:
        colors = (('f0e1c7','a7c6c5','cf876d','e6bd78'), ('49758a','738b9e','b8d7d3','4e6e87'),
                  ('d4b675','e8dcc8','7b9995','e4b092'))[variant]
        for k, color in enumerate(colors):
            wide = (.55,.72,.42,.55)[k]/3.1
            u = (.06,.284,.562,.755)[k]
            drop = (.57,.94,.49,.81)[k]
            def fold(i, j):
                x,y,z = span(u+wide*i/8)
                return x, y+.032*sin(1.47*i)+.08*j*j, z-drop*j+.016*j*cos(i)
            for i in range(8):
                for a,b in ((0,.82),(.82,.86),(.86,1)):
                    pts = [fold(i,a), fold(i,b), fold(i+1,b), fold(i+1,a)]
                    tint = 'efe3ca' if a==.82 and k else color
                    f.q(*pts, shade(tint, 1-.08*(i%3)))
                    f.q(*reversed(pts), shade(tint, .93-.08*(i%3)))
            for i in (1,7):
                x,y,z = fold(i,0)
                f.b(x,y,z,.029,.051,.11,'a9794d')
        return
    twine = ('4e7468','698589','4b716f')[variant]
    for j in range(8):
        for i in range(20):
            for a,b in ((0,1),(1,0)):
                f.rod(span((i+a)/20,j/8), span((i+b)/20,(j+1)/8), .006, twine, n=3)
    for i in range(20):
        f.rod(span(i/20,1), span((i+1)/20,1), .013, '655b49', n=4)
        if i%2:
            f.ball(*span(i/20), .057, 'e7d19c' if i%4==1 else 'c4784f', 1, 1.38)
            x,y,z = span(i/20,1)
            f.rod((x,y,z-.037),(x,y,z+.022),.031,'525953',.024,n=6)


def _boxes(f, height, variant, rng):
    for i, (x, z, yaw) in enumerate(((-.51,0,-.095),(.51,0,.085),(-.51,.48,.032))):
        if i == 2 and variant == 1:
            break
        g = f.sub(x,0,height(*f.at(x,0)[:2])-f.h+z-.024,yaw)
        wood = ('a87b51','936f4e','ae8d63')[(i+variant)%3]
        g.b(0,0,.055,.88,.64,.11,'6e533e',True)
        for side in (-1,1):
            for end in (-1,1):
                g.b(.39*side,.267*end,.26,.072,.064,.44,'765439')
                g.b(.407*side,.317*end,.416,.062,.026,.081,'56716c')
            for k in range(3):
                g.b(0,side*.31,.165+k*.124,.88,.028,.109,shade(wood,rng.uniform(.89,1.12)),True)
                g.b(side*.426,0,.165+k*.124,.03,.6,.109,shade(wood,rng.uniform(.89,1.12)),True)
            g.b(side*.41,0,.465,.062,.65,.032,'c49f6c')
            g.b(0,side*.295,.472,.76,.06,.026,'b99766')
            g.rod((side*.447,-.11,.39),(side*.447,0,.311),.016,'ddbe86')
            g.rod((side*.447,0,.311),(side*.447,.11,.39),.016,'ddbe86')
        if not i or variant==1:
            for k in range(5):
                g.b(0,(k-2)*.104,.455,.756,.101,.046,shade(wood,rng.uniform(.87,1.13)))
        elif i==1:
            for k in range(4):
                for j in range(12):
                    def loop(n):
                        return .269*cos(n*tau/12),.19*sin(n*tau/12),.14+.054*k
                    g.rod(loop(j),loop(j+1),.031,'d3b481',n=5)
        else:
            for k in range(9):
                g.ball(.233*(k%3-1),.134*(k//3-1),.22+.061*(k%2),.121,
                       rng.choice(('a09255','8c9552','ad7c4f')), .89, 1.18)


def build(f, D, height):
    f = f.sub(0,0,key='Reef')
    plan = json.loads((D / '新平面.json').read_bytes())
    mapped = [(p,line) for p,line in _layer(D,'线状物') if p['kind']=='oysterwall']
    roads = sh.union_all([poly.buffer(0) for p,poly in _layer(D,'路面')])
    rows = [r for r in plan['加线'] if r['种类']=='蚝壳墙']
    stats = dict(walls=[], scenes=[], shells=0, length=0)
    rng = Random(740)
    for row, (p, mapped_line) in zip(rows,mapped,strict=True):
        line = sh.LineString(row['线'])
        if line.hausdorff_distance(mapped_line)>.08 or row['高'] != p['height']:
            raise ValueError('Wall plan and survey disagree')
        # The third wall terminates inside the existing paved walk. Leave its edge clear.
        placed = line.difference(roads.buffer(p['thick']/2+.02))
        if placed.geom_type != 'LineString' or placed.is_empty:
            raise ValueError('Unexpected split in oyster wall')
        stats['shells'] += _wall(f,placed,height,p['thick'],row['高'],rng)
        stats['walls'].append(dict(source=row['线'], placed=list(placed.coords),
                                   width=p['thick'], height=row['高']))
        stats['length'] += placed.length
    for i,(kind,x,y,a) in enumerate(_SITES):
        z = float(height(x,y))
        g = f.sub(x,y,z,a)
        bounds = sh.Polygon([g.at(u,v)[:2] for u,v in
                             ((-1.81,-.435),(-1.81,.435),(1.81,.435),(1.81,-.435))])
        if bounds.distance(roads) < .59:
            raise ValueError('Yard scene too close to pavement')
        if kind == 'boxes':
            _boxes(g,height,i%3,rng)
        else:
            _line(g,height,kind=='wash',i%3)
        stats['scenes'].append(dict(kind=kind,x=x,y=y,z=z,angle=a))
    return stats
