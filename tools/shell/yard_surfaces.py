"""Surveyed outdoor work yards, vegetable plots and small water edges."""
from math import atan2, ceil, cos, floor, sin, tau
import random

import shapely as sh
from mesh import Frame, shade


def yard_height(ground, x, y):
    # Adjacent terrain and yard triangles can choose opposite diagonals.
    # Use the upper diagonal in each cell, including clipped shell chips.
    i,j = floor(x),floor(y)
    s,t = x-i,y-j
    a,b,c,d = ground(i,j),ground(i+1,j),ground(i+1,j+1),ground(i,j+1)
    twist = a+c-b-d
    return a+(b-a)*s+(d-a)*t+max(twist*min(s,t),twist*max(0,s+t-1))


def ground_cover(f, area, ground, offset, color):
    # Cut on the metre grid of the height image. Long triangles across a
    # concave court would bridge grade changes and cover the footway.
    x0, y0, x1, y1 = area.bounds
    def point(x, y):
        return x,y,yard_height(ground,x,y)+offset
    for x in range(floor(x0), ceil(x1)):
        for y in range(floor(y0), ceil(y1)):
            cell = sh.box(x, y, x+1, y+1)
            if not area.intersects(cell):
                continue
            a,b,c,d = point(x,y),point(x+1,y),point(x+1,y+1),point(x,y+1)
            if a[2]+c[2]<b[2]+d[2]:
                a,b,c,d = b,c,d,a
            if area.covers(cell):
                f.q(a,b,c,d,color)
                continue
            for half in ((a,b,c),(c,d,a)):
                cut = area.intersection(sh.Polygon([v[:2] for v in half]))
                for t in sh.get_parts(sh.constrained_delaunay_triangles(cut)):
                    if t.area>1e-6:
                        coords = sh.orient_polygons(t).exterior.coords[:3]
                        f.tri(*(point(*q) for q in coords),color)


def workyard(area, gravel, ground, rng):
    f = Frame(key='SettsPumpCourt' if gravel else 'SettsShellCourt')
    ground_cover(f, area, ground, .021, 'b6aa94' if gravel else 'e4c798')
    # The sun-bleached path runs through the gap in the hedge and forks
    # between the drying trays and the three heaps at the back.
    if not gravel:
        lane = sh.LineString([(5870,15840),(5871.7,15836),(5872,15830),
                              (5872,15824),(5875.8,15818.4),(5879,15814)])
        spur = sh.LineString([(5872,15830),(5869,15828),(5865,15827)])
        strip = lane.union(spur).buffer(.82, quad_segs=4)
        ground_cover(f, strip.intersection(area), ground, .042, 'cba874')
    u = rng.uniform
    tones = ('7e776c','92897a','d6c8ab','e1d5bb') if gravel else ('fff3d8','f9debc','efad90','fff8e7')
    x0,y0,x1,y1 = area.bounds
    sh.prepare(area)
    for _ in range(round((x1-x0)*(y1-y0)*(4 if gravel else 1.25))):
        x,y = u(x0,x1),u(y0,y1)
        if not sh.contains_xy(area,x,y):
            continue
        for j in range(rng.randint(1,3)):
            a,b = x+u(-.14,.14),y+u(-.14,.14)
            if not sh.contains_xy(area,a,b):
                continue
            r = u(.023,.073) if gravel else u(.021,.063)
            z = .042 if not gravel and sh.contains_xy(strip,a,b) else .021
            g = f.sub(a,b,0,u(0,tau))
            def chip(i,j,h):
                x1,y1,_ = g.at(i*r,j*r)
                return x1,y1,yard_height(ground,x1,y1)+z+h*r
            col = rng.choice(tones)
            # Half-buried chips with a low crown and irregular facets.
            f.tri(chip(-1,0,.035),chip(.2,-.65,.035),chip(1,0,.24),col)
            f.tri(chip(-1,0,.035),chip(1,0,.24),chip(.1,.69,.035),shade(col,.93))


def pump(ground):
    # The south wall of shed 2473 turns slightly north towards the door.
    f = Frame(5784.9,15900.6,ground(5784.9,15900.6)+.022,atan2(-1,7.4),'HandPump')
    iron, brass, dark = '356e64','db9e52','304742'
    f.b(0,.21,.035,.78,1.03,.10,'9d927f',True)
    f.rod((0,0,.06),(0,0,.24),.235,iron,.13,12,True)
    f.rod((0,0,.22),(0,0,1.09),.114,iron,.136,12,True)
    for h in (.21,.68,.93,1.08):
        f.rod((0,0,h),(0,0,h+.04),.153,brass,n=12)
    f.ball(0,0,1.123,.16,iron,rz=.46)
    f.rod((0,0,.79),(0,.36,.83),.091,iron,.067)
    f.rod((0,.36,.83),(0,.455,.755),.068,iron,.06)
    f.rod((0,.455,.76),(0,.455,.71),.073,brass)
    f.rod((0,0,1.15),(0,0,1.33),.036,dark)
    f.rod((.14,0,.96),(.22,0,1.28),.043,iron)
    f.rod((-.04,0,1.34),(.52,0,1.19),.04,iron)
    f.rod((.52,0,1.19),(.79,0,.87),.037,iron)
    f.rod((.73,0,.94),(.89,0,.72),.055,'a46237')
    f.rod((.22,-.076,1.27),(.22,.076,1.27),.052,brass)

    # Tapered enamel pail, rolled lip, water and bent wire bail.
    g = f.sub(0,.45,.084)
    g.rod((0,0,0),(0,0,.34),.144,'91acab',.203,14)
    g.rod((0,0,.34),(0,0,.364),.212,'e9ebdb',n=14)
    g.rod((0,0,.364),(0,0,.367),.186,'427e7c',n=14)
    for j in range(10):
        def hoop(i):
            a = i*tau/20
            return .207*cos(a),.15*sin(a),.31+.156*sin(a)
        g.rod(hoop(j),hoop(j+1),.011,dark,n=5)
    ladder = f.sub(1.53,.02)
    for side in (-.32,.32):
        ladder.rod((side,0,-.025),(side,-.64,2.78),.057,'92613d',solid=True)
    for i in range(1,9):
        z = i*.317
        ladder.rod((-.32,-.23*z,z),(.32,-.23*z,z),.041,'cca56c')


def tuft(f, radius, height, rng, aquatic=False):
    # Folded leaves with an arched midrib.
    tones = ('467d62','749849','9bac57') if aquatic else ('669440','96b649','427742')
    for j in range(7):
        g = f.sub(0,0,0,j*2.4)
        h = height*rng.uniform(.55,1.16)
        r = radius*rng.uniform(.51,1.15)
        w = r*(.13 if aquatic else .37)
        col = rng.choice(tones)
        for sign in (-1,1):
            edge = (.54*r,sign*w,h*.72)
            tip = (r,0,h*(1 if aquatic else .61))
            vein = (.53*r,0,.89*h)
            g.tri((0,0,0),edge,vein,col)
            g.tri(vein,edge,tip,shade(col,1.11))


def vegetables(p, point, ground, index, rng):
    x,y = point.coords[0]
    f = Frame(x,y,0,p['angle'],'Vegetables'+str(index//9))
    def at(a,b):
        return ground(*f.at(a,b)[:2])
    corners = [(-1.09,-.66),(1.09,-.66),(1.09,.66),(-1.09,.66)]
    for j,(a,b) in enumerate(corners):
        c,d = corners[j-1]
        f.b(a,b,at(a,b)+.126,.096,.096,.36,'94643d')
        def side(t,z):
            u,v = a+(c-a)*t,b+(d-b)*t
            return u,v,at(u,v)+z
        for k in range(4):
            s,t = k/4,(k+1)/4
            f.q(side(s,-.054),side(t,-.054),side(t,.221),side(s,.221),'ab7748')
            f.rod(side(s,.205),side(t,.205),.032,'dba873',n=4)
    for i in range(6):
        for j in range(4):
            a,b = -1.09+i*2.18/6,-.66+j*.33
            def soil(u,v):
                return u,v,at(u,v)+.167
            f.q(soil(a,b),soil(a+.36334,b),soil(a+.36334,b+.33),soil(a,b+.33),
                shade('754731',rng.uniform(.93,1.04)))
    for row in (-1,0,1):
        for i in range(5):
            a,b = (i-2)*.408+rng.uniform(-.04,.04),row*.416+rng.uniform(-.04,.04)
            g = f.sub(a,b,at(a,b)+.149,rng.random()*tau)
            tuft(g,.202,.19+.067*(index%3),rng,index%3==1)
            if index%3==0:
                g.ball(0,0,.105,.081,'cf6352',rz=.82,n=5)
            elif index%3==2:
                g.ball(0,0,.156,.105,'bcd665',rz=1.1,n=5)
    return sh.Polygon([f.at(*q)[:2] for q in corners]).buffer(.12)

def pond(area, ground, rng):
    f = Frame(key='SettsLilyPool')
    x,y = area.centroid.coords[0]
    ring = sh.orient_polygons(area.simplify(.041).segmentize(.32)).exterior
    edge = ring.coords[:-1]
    water = max(ground(*q) for q in edge)+.04
    # Transition to grade around a level, slightly raised pool. The deeper
    # green centre and translucent-looking shallows share one water plane.
    def rim(q, scale, h):
        a,b = q
        return x+scale*(a-x),y+scale*(b-y),h
    for j,q in enumerate(edge):
        p = edge[j-1]
        def bank(v):
            a,b = rim(v,1.29,0)[:2]
            return a,b,ground(a,b)-.045
        f.tri((x,y,water),rim(p,.82,water),rim(q,.82,water),'358682',True)
        f.q(rim(p,.82,water),rim(p,1,water),rim(q,1,water),rim(q,.82,water),'69aba0',True)
        f.q(rim(p,1,water),bank(p),bank(q),rim(q,1,water),'948359',True)
        if j%2==0:
            a,b,h = rim(q,1.049,water)
            r = rng.uniform(.20,.39)
            g = f.sub(a,b,h-.065,rng.random()*tau)
            g.ball(0,0,0,r,rng.choice(('afa387','786f61','978976','d1bc94')),1.16,.65,7)
            if j%6==0:
                tuft(g.sub(0,0,.095),.34,.76,rng,True)
    # Floating pads with a narrow notch and small cream water blossoms.
    for j,(a,b) in enumerate(((-1.47,-.61),(-1.02,-.76),(-1.21,-.27),
                               (.86,.76),(.53,.58),(1.25,.49),(1.18,.98))):
        g = f.sub(x+a,y+b,water+.015+j*.003,rng.random()*tau)
        r = rng.uniform(.14,.24)
        for i in range(1,11):
            g.tri((0,0,0),(r*cos(i*tau/11),r*sin(i*tau/11),.005),
                  (r*cos((i+1)*tau/11),r*sin((i+1)*tau/11),.005),
                  '7aa953' if j%2 else '578e51')
        if j in (1,4):
            for i in range(8):
                g.sub(0,0,0,i*tau/8).ball(.062,0,.048,.069,'fff3d6',.55,.58,5)
            g.ball(0,0,.068,.043,'ffbe54')
    # Broken highlights along the wind direction.
    for j in range(32):
        a,b = rng.uniform(-2,2),rng.uniform(-1.3,1.3)
        if sh.contains_xy(area,x+a,y+b):
            f.tri((x+a-.11,y+b,water+.009),(x+a+.095,y+b+.013,water+.009),
                  (x+a,y+b+.026,water+.009),'a0dacc')


def strand(features, ground, rng):
    # Use the final, smoothed tide line. The marker is out on the deck.
    deck = sh.union_all([g.buffer(.68) for p,g in features('地块')
                        if p['kind'] in ('pier','quay')])
    f = Frame(key='SettsForeshore')
    u = rng.uniform
    patches = []
    for i in range(470):
        a,b = u(5760,5796),u(15803,15819)
        h = ground(a,b)
        if not -.18<h<.67 or sh.contains_xy(deck,a,b):
            continue
        p = sh.Point(a,b)
        if any(g.distance(p)<1.35 for g in patches):
            continue
        scale = u(.29,.85)
        patches.append(p.buffer(scale))
        for j in range(rng.randint(4,8)):
            x,y = a+u(-.88,.88),b+u(-.65,.65)
            z = ground(x,y)
            if z<-.41 or z>1.26 or sh.contains_xy(deck,x,y):
                continue
            r = scale if j==0 else u(.095,.41)
            g = f.sub(x,y,z-.066,u(0,tau))
            g.ball(0,0,0,r,rng.choice(('847967','bda685','716d63','9c8974')),1.22,.81,7)
            if j in (1,3) and -.17<z<.55:
                tuft(g.sub(.18,.07,.036),.29,.56,rng,True)
        if len(patches)==15:
            break
    return sh.union_all(patches)


def build(features, ground, paving=None):
    rng = random.Random(2473)
    paths = paving() if paving else features('路面')
    keep = sh.union_all([g.buffer(.025) for p,g in paths]+
                        [g.buffer(.015) for p,g in features('房子')])
    clear = []
    for p,g in features('地块'):
        k = p['kind']
        if k in ('court','gravelc'):
            area = g.buffer(0).difference(keep).simplify(.03)
            workyard(area,k=='gravelc',ground,rng)
            clear.append(g.buffer(.14))
            if k=='gravelc':
                pump(ground)
        elif k=='water':
            pond(g,ground,rng)
            clear.append(g.buffer(.51))
    beds = [(p,g) for p,g in features('小物件') if p['kind']=='greens']
    for index,(p,g) in enumerate(beds):
        clear.append(vegetables(p,g,ground,index,rng))
    clear.append(strand(features,ground,rng))
    return sh.union_all(clear)
