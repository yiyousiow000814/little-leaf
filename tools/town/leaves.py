"""Little Leaf Town. Positions and local frames use map X,Y and elevation Z."""
import csv
import json
from collections import Counter
from math import atan2, cos, dist, hypot, pi, sin, tau
from pathlib import Path
from random import Random

import shapely as sh

from mesh import Frame, shade


# The scale-only objects have no surveyed heights. Their dimensions are at
# scale 1. Named street trees override both dimensions, including saplings.
PLANTED = {
    'round': (7.7, 3.05), 'birch': (9.8, 2.56), 'orange_t': (7.4, 3.02),
    'sakura': (6.65, 3.03), 'pine': (10.5, 2.28), 'olive': (5.4, 2.4),
    'redmaple': (8.1, 3.28), 'ginkgo': (9.4, 3.38),
}
AVENUE = {'老树': 'old', '椴树': 'linden', '银杏': 'ginkgo', '果树': 'fruit',
          '小树': 'young', '枫树': 'redmaple', '柳树': 'willow'}
WILD = {'阔叶树': 'round', '白桦': 'birch', '针叶树': 'pine', '橙黄秋叶树': 'orange_t'}
SKIP = set(PLANTED) | {'tallreed', 'bigfern', 'bigclover'}


def _stakes(f, h, trunk):
    # A weathered pair of stakes, two soft ties and the crosspiece.
    top = min(1.45, h*.39)
    dx = trunk + .205
    for s in (-1, 1):
        f.rod((s*dx, 0, -.18), (s*dx*.93, 0, top+.11), .047, '997047', .039)
        f.rod((s*dx*.93, 0, top+.112), (s*dx*.93, 0, top+.12), .039, 'ceae83')
    f.b(0, trunk+.044, top, 2*dx+.12, .064, .068, 'b58c5e')
    for x in (-dx*.93, 0, dx*.93):
        d = .044 if x else trunk
        for z in (top-.012, top+.016):
            f.b(x, trunk*.5-d*.5+.028, z, 2*d+.025, d+trunk+.11, .022, '655237')


def _fallen(f, radius, topo, rnd):
    # Fallen ginkgo fans gather in small windrows, occasionally with single
    # leaves between them. Sample the sidewalk at each individual fan.
    for k in range(12):
        a = rnd.random()*tau
        r = rnd.uniform(.18, .86)*radius
        for _ in range(rnd.randrange(4, 16)):
            x = f.x + r*cos(a) + rnd.gauss(0, .38)
            y = f.y + r*sin(a) + rnd.gauss(0, .19)
            g = Frame(x, y, topo.z(x, y)+rnd.uniform(.029, .035), rnd.random()*tau, 'Timber')
            size = rnd.uniform(.055, .13)
            c = rnd.choice(('edba44', 'efc85a', 'd89936', 'e4a333', 'f3d379'))
            arc = [(size*cos(t), size*sin(t), size*.04) for t in (-.76, -.37, .0, .37, .76)]
            arc[2] = (.76*size, 0, .009)
            for u, v in zip(arc, arc[1:]):
                g.tri((0, 0, 0), u, v, c)


def _trees(folder, topo, load, rnd):
    items = [(p['properties'], p['geometry']['coordinates'])
             for p in load('小物件.geojson')['features'] if p['properties']['kind'] in PLANTED]
    # Sixteen street-tree coordinates differ from the object layer by up to
    # 7 cm due to survey rounding. Match one-to-one before filling the rest.
    trees, trunks, matched = [], {}, set()
    for t in load('加种的树.json')['树']:
        kind = AVENUE[t['树种']]
        x, y, h, r = t['x'], t['y'], t['高'], t['冠半径']
        expected = kind if kind in PLANTED else 'round'
        i = next(i for i, (p, xy) in enumerate(items)
                 if i not in matched and p['kind']==expected and dist(xy, (x,y))<.08)
        matched.add(i)
        base = float(topo.z(x, y))
        trunks[str(len(trees))] = t['干半径']
        trees.append([x, y, base, kind, h, r])
        f = Frame(x, y, base, items[i][0]['angle'], 'Timber')
        if kind=='young':
            _stakes(f, h, t['干半径'])
        if kind=='ginkgo':
            _fallen(f, r, topo, rnd)
    for i, (p, (x,y)) in enumerate(items):
        if i in matched:
            continue
        kind, s = p['kind'], p['scale']
        h, r = PLANTED[kind]
        trees.append([x, y, float(topo.z(x,y)), kind, round(h*s*rnd.uniform(.91,1.11),2), round(r*s,2)])
    with (folder/'野树.csv').open(encoding='utf-8-sig', newline='') as src:
        for row in csv.DictReader(src):
            x, y, r = map(float, (row['x'], row['y'], row['树冠半径']))
            kind = WILD[row['种类']]
            h, radius = PLANTED[kind]
            # Use the final ground under the trunk, including graded areas.
            height = (1.7+(h-1.7)*r/radius)*rnd.uniform(.90,1.09)
            trees.append([x, y, float(topo.z(x,y)), kind, round(height,2), r])
    return dict(trees=trees, trunks=trunks, planted=len(items), wild=len(trees)-len(items),
                street_trees=len(matched), tree_species=dict(Counter(t[3] for t in trees)))


def _reed(f, h, radius, col, rnd, minor, submerged):
    """Twisted folded blades. The darker side of each fold faces its neighbour."""
    for k in range(rnd.randint(6, 9)):
        g = f.sub(0, 0, a=k*2.4+rnd.uniform(-.3,.3))
        width = min(.138, radius*rnd.uniform(.09, .17))
        a = g.a-f.a
        reach = rnd.uniform(.47, 1.)/hypot(cos(a)/radius,sin(a)/minor)
        tip = h*rnd.uniform(.56, .93)
        lean = rnd.uniform(-.28, .28)
        twist = rnd.uniform(-.82, .82)
        c = shade(col, rnd.uniform(.85,1.14))
        for i, t in enumerate((0, .29, .56, .83, 1.)):
            x = reach*(.085+.915*t*t)
            y = lean*radius*t
            z = tip*(1.42*t-.42*t*t) - .07*(1.-t)
            center = x,y,z
            if i==4:
                g.tri(left,mid,center,c)
                g.tri(mid,right,center,shade(c,1.14))
                break
            w = width*(.57+.53*sin(pi*t))*(1.-.47*t*t)
            dx, dy = sin(twist*t)*w, cos(twist*t)*w
            a, b = (x+dx+.21*w, y-dy, z), (x-dx+.21*w, y+dy, z)
            if i:
                g.q(left,mid,center,a,shade(c,.68+.33*t))
                g.q(mid,right,b,center,shade(c,.74+.41*t))
            left, mid, right = a, center, b
    for i in range(1+int(h>2.5 and rnd.random()<.44)):
        g = f.sub(0,0,a=rnd.uniform(-pi,pi))
        end = h if not i else h*rnd.uniform(.68,.84)
        x = radius*rnd.uniform(.17,.41)
        r = min(.104,end*.024)
        stem = (x*.85,0,end*.86)
        g.rod((0,0,-.07-submerged),stem,.42*r,'9ba14f',.29*r,5)
        brown = rnd.choice(('7d492e','874f30','965938'))
        g.rod(stem,(x*.88,0,end*.872),.55*r,shade(brown,.85),r,7)
        g.rod((x*.88,0,end*.872),(x,0,end*.99),r,brown,.92*r,7)
        g.rod((x,0,end*.99),(x,0,end),.92*r,shade(brown,1.09),.45*r,7)


def _fern(f, h, radius, col, rnd):
    # Each pinna sprouts from the curve's chord, keeping the two halves
    # joined to the tapered midrib even on drooping tips.
    for k in range(3+int(h>1.3)+int(h>3.)):
        g = f.sub(0,0,a=2.4*k+rnd.uniform(-.39,.39))
        reach = radius*(.58 if k==0 else rnd.uniform(.76,.97))
        height = h if k==0 else h*rnd.uniform(.49,.9)
        bend = rnd.uniform(1.84,2.27)
        sideways = rnd.uniform(-.15,.15)*reach
        count = min(19,8+int(height*3.))
        axis = [(reach*t**1.45,sideways*t*t,height*sin(bend*t)-.04*(1.-t))
                for t in (i/count for i in range(count+1))]
        c = shade(col,rnd.uniform(.89,1.12))
        stalk = min(.043,h*.015)
        for i, (a,b) in enumerate(zip(axis,axis[1:])):
            t = (i+.5)/count
            r = stalk*(1.-.88*t)
            g.rod(a,b,r,'879a50',r*.93,4)
            if i==0:
                continue
            w = radius*(.14+.205*sin(pi*t))*(1.-t**6)*rnd.uniform(.86,1.1)
            x,y,z = a
            dx,dy,dz = (b[j]-a[j] for j in range(3))
            for s in (-1,1):
                # Offset alternate rows, fold each narrow blade along its vein.
                u = .12 if s==1 else -.09
                base = x+u*dx,y+u*dy,z+u*dz
                back = x+.91*dx,y+.91*dy,z+.91*dz
                tip = x+1.34*dx, y+s*w, z+1.09*dz-w*rnd.uniform(.05,.22)
                ridge = x+.79*dx, y+.51*s*w, z+.82*dz+w*.072
                rim = x+.39*dx, y+.68*s*w, z+.4*dz
                green = shade(c,.79+.3*t+.048*s)
                g.tri(base,ridge,rim,green)
                g.tri(rim,ridge,tip,shade(green,1.08))
                g.tri(back,tip,ridge,shade(green,1.14))
                g.tri(back,ridge,base,shade(green,.91))


def _clover(f, h, radius, col, rnd):
    flowering = h>.49 and rnd.random()<.17
    for k in range(rnd.randint(3,5)):
        g = f.sub(0,0,a=k*2.4+rnd.random()*.59)
        z = h*(.92 if not k else rnd.uniform(.49,.8))
        x = radius*(.21 if not k else rnd.uniform(.36,.55))
        r = min(.023,.014*h)
        joint = (x*.22,0,z*.52)
        g.rod((0,0,-.04),joint,r,'699349',r*.91,5)
        g.rod(joint,(x,0,z),r*.91,'7da755',r*.7,5)
        for j in range(3):
            leaf = g.sub(x,0,z,j*tau/3.+.32*k)
            length = radius*rnd.uniform(.44,.63)
            c = shade(col,rnd.uniform(.84,1.16))
            lift = min(h*.072,length*rnd.uniform(.12,.29))
            # Paired lobes with a cleft and a paler crescent across both halves.
            for s in (-1,1):
                def p(u,v,d):
                    return length*u,length*s*v,d*lift
                a,b = p(0,0,0),p(.43,.46,.85)
                d,e = p(.78,.49,.96),p(.98,.31,.69)
                tip = p(.99,.13,.39)
                mid, end = p(.48,0,.36),p(.86,0,.12)
                tint = shade(c,1.+.052*s)
                leaf.tri(a,mid,b,tint)
                leaf.tri(b,mid,p(.63,.28,.81),shade(tint,1.23))
                leaf.tri(b,p(.63,.28,.81),d,tint)
                leaf.tri(mid,end,p(.63,.28,.81),shade(tint,1.09))
                leaf.tri(end,d,p(.63,.28,.81),tint)
                leaf.q(end,tip,e,d,shade(tint,.96))
    if flowering:
        x, r = -.14*radius, min(.132,h*.082)
        g = f.sub(x,0,h-r)
        f.rod((0,0,-.03),(x,0,h-r),r*.13,'739644',r*.108,5)
        for i in range(19):
            floret = g.sub(0,0,a=2.4*i)
            a = i/18*1.88-.32
            base = (.35*r*cos(a),0,.35*r*sin(a))
            tip = (r*cos(a),0,r*sin(a))
            l = (.68*r*cos(a),-.24*r,.69*r*sin(a))
            v = (.68*r*cos(a), .24*r,.69*r*sin(a))
            mid = (.76*r*cos(a),0,.76*r*sin(a)+.19*r)
            floret.q(base,l,mid,v,'d78392')
            floret.q(mid,l,tip,v,rnd.choice(('f3bbca','ffd6df','ffe2e0')))


def _vine_leaf(f, length, color, rnd):
    """Pointed ivy, two upper lobes and a raised vein tapering to the tip."""
    rise = rnd.uniform(.08,.31)
    fall = rnd.uniform(.56,.99)
    def p(u,v,lift=0):
        return length*u,length*v,length*(rise*sin(pi*u)-fall*u*u+lift)
    root, mid, tip = p(0,0),p(.46,0,.035),p(1,0)
    for s in (-1,1):
        c = shade(color,1.+s*.065)
        a = p(-.066,s*.24,.058)
        b = p(.16,s*.41,-.07)
        side = p(.42,s*.50,-.1)
        end = p(.66,s*.24,-.065)
        f.tri(root,mid,a,c)
        f.tri(a,mid,b,shade(c,1.05))
        f.tri(b,mid,side,shade(c,1.14))
        f.tri(mid,end,side,c)
        f.tri(mid,tip,end,shade(c,.96))


def _branch(frame, points, width, rng, color, leaves=.0, start=.0):
    # Catmull-Rom interpolation keeps each surveyed support on the branch.
    curve = [points[0],*points,points[-1]]
    count = len(points)-1
    prev = points[0]
    for i, (a,b,c,d) in enumerate(zip(curve,curve[1:],curve[2:],curve[3:])):
        n = max(2,round(dist(b,c)/.26))
        for j in range(1,n+1):
            t = j/n
            point = tuple(v+.5*t*((w-u)+t*(2*u-5*v+4*w-x+t*(-u+3*v-3*w+x)))
                          for u,v,w,x in zip(a,b,c,d))
            s = (i+t)/count
            r = width*(1.-.83*s)
            frame.rod(prev,point,r+width*.83/(count*n),'765136',r,8 if width>.1 else 5)
            if leaves and s>=start:
                for k in range(rng.randint(2,4)):
                    g = frame.sub(*point,a=2.4*(j+k)+rng.uniform(-.47,.47))
                    l = leaves*rng.uniform(.56,1.09)
                    stalk = l*rng.uniform(.14,.61)
                    z = l*rng.uniform(.13,.47)
                    g.rod((0,0,0),(stalk,0,z),.009,'678037',.006,4)
                    leaf = g.sub(stalk,0,z,a=rng.uniform(-.52,.52),key='Shrubs')
                    _vine_leaf(leaf,l,shade(color,rng.uniform(.83,1.29)),rng)
            prev = point


def _vine(v, topo, levels, rng):
    x,y = v['柱脚']
    z = float(topo.z(x,y))
    f = Frame(x,y,z,1.161,'Timber')
    # Local X follows the street, positive towards the stationer's shop.
    # Heights for the two eaves are absolute survey datums, not offsets
    # from the uneven sidewalk under the supporting post.
    def ground(a,b):
        return float(topo.z(*f.at(a,b)[:2]))-z
    col = v['颜色']
    def branch(points, r, l=0., start=0.):
        _branch(f,points,r,rng,col,l,start)
    xyz = v['撑柱']
    dx,dy = xyz[0]-x,xyz[1]-y
    u,w = dx*f.c+dy*f.s,dy*f.c-dx*f.s
    post_base = ground(u,w)
    fruit, paper = levels[v['房子']],levels[17693]
    eave = min(v['顶']-.2,fruit[0]+fruit[2]-z)
    low = fruit[0]+3.09-z
    ridge = paper[0]+paper[3]-z
    canopy = max(ground(i,1.65) for i in range(7))+4.36
    # A flared root and twisted runners disappear into the gap between
    # shops. The front wall's three horizontal bands are free of glazing.
    for k in range(9):
        a = k*tau/9
        x1,y1 = cos(a)*rng.uniform(.47,.92),sin(a)*rng.uniform(.46,.73)
        branch([(0,0,.61),(.39*x1,.39*y1,.23),(.71*x1,.74*y1,.12),
                (x1,y1,ground(x1,y1)-.074)],.139)
    branch([(0,0,-.14),(.06,-.04,.6),(-.19,-.28,1.41),(-.11,-.46,2.6),
            (-.4,-.42,3.71),(-.35,-.9,4.9),(-.45,-1.08,6.2),(-.36,-1.43,7.6),
            (-.53,-1.84,eave)],.367,.42,.34)
    for k in range(3):
        points=[]
        for i in range(19):
            t=i/18
            a = t*10+k*tau/3.
            points.append((-.48*t+(.33-.22*t)*cos(a),-.1-1.44*t+(.31-.18*t)*sin(a),t*eave))
        branch(points,.091,.29,.23)
    for i,(h,end) in enumerate(((low,-4.36),(low+3.,-4.68),(eave-.18,-3.81))):
        branch([(-.36,-.64,h-.63),(-.53,-.37,h-.16),(-1.51,-.39,h),
                (-2.72,-.32,h+.058),(end,-.23,h-.022)],.103,.29 if i<2 else .385)
    for i in range(5):
        y1 = -.89-.94*i
        z1 = eave-.62-i*.46
        # Eave on the side of 17685 recedes in X as the wall turns.
        x1 = -.48+.086*y1
        branch([(-.36,-1.19,5.42),(-.45,-1.56,6.28),(x1,y1,z1),
                (x1+.035,y1-.37,z1+.64)],.085,.48,.23)
    # The roof ridge of 17693 is parallel to its longer dimension.
    branch([(-.21,-.54,2.65),(.11,-.64,ridge-1.97),(.91,-.69,ridge-1.21),
            (2.23,-.71,ridge-.41),(3.38,-1.32,ridge+.14),(3.37,-3.73,ridge+.07)],.157,.43)
    for i in range(4):
        w1=-1.34-.73*i
        branch([(3.34,w1,ridge+.13),(2.78,w1-.14,ridge-.18),
                (1.78,w1-.27,ridge-.88),(.62,w1-.52,ridge-1.58)],.063,.42)
    branch([(-.21,-.5,2.57),(-.09,.21,canopy-.61),(.34,1.02,canopy-.18),
            (u,w,canopy),(2.42,1.89,canopy+.06),(4.57,1.45,canopy+.28),
            (6.24,1.76,canopy+.02)],.249,.49,.19)
    for i in range(8):
        a = 1.06+i*.614
        b = 1.71+.195*sin(a-1)
        s = (-1)**i
        branch([(a,b,canopy+.11),(a+.32,b+s*.43,canopy+.34),
                (a+.68,b+s*.73,canopy+.26)],.071,.419)
    # Timber prop, fork, weathered binding and a short slatted bench.
    height = canopy-post_base
    f.rod((u,w,post_base-.19),(u,w,canopy),.107,'785336',.093,8,True)
    for s in (-1,1):
        f.rod((u,w,canopy-.59),(u+s*.41,w+s*.17,canopy-.047),.061,'805b39',.046)
    for i in range(4):
        f.rod((u,w,canopy-.283-.028*i),(u,w,canopy-.305-.028*i),.112,'bd9459')
    a,b = 1.77,.83
    seat = ground(a,b)+.46
    for s in (-1,1):
        for t in (-1,1):
            i,j = a+s*.54,b+t*.164
            f.rod((i,j,ground(i,j)-.08),(i,j,seat-.03),.043,'4b4138',n=5)
        f.b(a+s*.54,b,seat-.061,.079,.48,.061,'453731')
        f.b(a+s*.54,b-.194,seat+.177,.06,.07,.544,'5d4431')
    for i in range(4):
        f.b(a,b-.174+.116*i,seat,1.47,.102,.054,('9c6840','ae804e')[i%2],True)
    for i in range(2):
        f.b(a,b-.139,seat+.28+i*.126,1.47,.057,.112,'926640')
    return dict(vine_post_height=round(height,3), vine_bench=list(f.at(a,b,seat)))


def build(D, topo):
    folder=Path(D)/'地图'
    def load(name):
        return json.loads((folder/name).read_text(encoding='utf-8-sig'))
    stats=_trees(folder,topo,load,Random(740))
    levels={row[0]:row[1:] for row in load('房子高度.json')['房子']}
    counts=Counter()
    for i, item in enumerate(load('街上的造型.json')['东西']):
        kind=item['名字']
        counts[kind]+=1
        rnd=Random(7197+i*171)
        if kind=='老藤':
            stats.update(_vine(item,topo,levels,rnd))
            continue
        x,y=item['柱脚']
        bed=z=float(topo.z(x,y))
        # A water stage is interpolated even on dry banks. Only use it
        # inside the actual water footprint, keeping the stem in the bed.
        if kind=='水草' and (not hasattr(topo,'wet') or sh.intersects_xy(topo.wet,x,y)):
            water=topo.water(x,y)
            if water is not None:
                z=max(z,float(water)-.04)
        f=Frame(x,y,z,item['朝向'],'Shrubs')
        border=[(u-x,v-y) for u,v in item['边']]
        radius=max(abs(u*f.c+v*f.s) for u,v in border)
        minor=max(abs(u*f.s-v*f.c) for u,v in border)
        args=(f,item['顶'],radius,item['颜色'],rnd)
        if kind=='水草':
            _reed(*args,minor,z-bed)
        elif kind=='蕨叶':
            _fern(*args)
        elif kind=='三叶草':
            _clover(*args)
    stats['special_leaves']=dict(counts)
    return stats
