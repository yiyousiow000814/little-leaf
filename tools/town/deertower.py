"""The open-centre Deer Shadow Tower, #740 survey in metres, clockwise from south."""
from math import atan2, cos, hypot, pi, radians, sin, tau
from random import Random
import json

import shapely as sh
from mesh import shade
from architecture import layer

CEDAR = 'b98d63'
RAIL = 'a27a56'
BOARD = 'd3ad80'
BEAM = '885f40'
GREEN = '93b85c'
STONE = 'ddd3bf'
LIGHT = 'fdf3dc'
GRASS = ('84ae48', 'a9ca57', '759b42', 'b5d76b', '9aba50')
RAILS = ((.22, .03), (.5, .03), (.8, .03), (1.12, .05))


def polar(a, r, z):
    return (r*cos(a), r*sin(a), z)


def lift(p, h):
    return p[0], p[1], p[2]+h


def strip(f, a, b, c, d, t, color):
    """Four edges kept closed, even when viewed from the interior of the spiral."""
    points = (a, b, c, d)
    f.q(*points, color, True)
    f.q(*(lift(p, -t) for p in reversed(points)), shade(color, .83))
    for p, q in zip(points, (b, c, d, a)):
        f.q(q, p, lift(p, -t), lift(q, -t), shade(color, .78))


def rail(f, p, q):
    for h, r in RAILS:
        f.rod(lift(p, h), lift(q, h), r, RAIL, n=7)


def post(f, p):
    f.rod(lift(p, -.065), lift(p, 1.13), .05, RAIL, n=10)


def grass_blades(g, rng, p, a, size, hanging=False):
    x, y, z = p
    wind = (.16 if hanging else .03)
    for _ in range(5):
        b = a+rng.uniform(-.68, .68) if hanging else rng.random()*tau
        dx, dy = cos(b), sin(b)
        root = (x+rng.uniform(-.048,.048), y+rng.uniform(-.048,.048), z-.014)
        h = size*rng.uniform(.56, 1.14)
        t = rng.uniform(.019, .044)
        start = (root[0]+dy*t, root[1]-dx*t, root[2])
        end = (root[0]-dy*t, root[1]+dx*t, root[2])
        tip = (root[0]+dx*(wind+.38*h), root[1]+dy*(wind+.38*h), z+h)
        color = rng.choice(GRASS)
        if hanging:
            knee = (root[0]+dx*.155, root[1]+dy*.155, z+.055)
            u = (knee[0]+dy*t, knee[1]-dx*t, knee[2])
            v = (knee[0]-dy*t, knee[1]+dx*t, knee[2])
            g.q(start, end, v, u, color)
            start, end, tip = u, v, (tip[0], tip[1], z-h)
        g.tri(start, end, tip, color)


def spiral(f, data, local, rng, ground):
    centers = [local(p) for p in data['坡']['中线']]
    sod = layer(f, 'LivingRoof')
    grass = layer(f, 'Sedge')
    stone = layer(f, 'Stone')
    loose = [local(p) for p in data['坡']['松了会响的两块板']]

    def at(i, offset=0., dz=0.):
        u = min(431, int(i/2))
        t = i*.5-u
        a, b = centers[u], centers[u+1]
        radius = (1-t)*hypot(*a[:2])+t*hypot(*b[:2])
        return polar(pi/2+tau*i/144, radius+offset, a[2]*(1-t)+b[2]*t+dz)

    def segment(frame, i, l, r, z, tint):
        frame.q(at(i,l,z), at(i,r,z), at(i+1,r,z), at(i+1,l,z), tint)

    def join(i):
        return i >= 856  # the last twenty degrees open into the platform

    # Transverse slats, the two continuous curved rim joists and their planted verges.
    for i in range(864):
        a, b = i+.012, i+.988
        loose_here = any(hypot(*(u-v for u,v in zip(at(i), p))) < .004 for p in loose)
        h = .023 if loose_here else 0
        tint = RAIL if loose_here or rng.random() < .2 else BOARD
        strip(f, at(a,-.6,h), at(a,.6), at(b,.6), at(b,-.6), .05, shade(tint, rng.uniform(.967,1.031)))
        segment(f, i, -1.2, 1.2, -.052, BEAM)
        segment(f, i, 1.2, -1.2, -.152, CEDAR)
        for s in (-1, 1):
            l, r = .6*s, 1.2*s
            if s < 0 and join(i):
                segment(f, i, r, l, 0, BOARD)
                continue
            segment(sod, i, l, r, -.003, GREEN)
            strip(f, at(i,r,.08),at(i,r-s*.10,.08),
                  at(i+1,r-s*.10,.08),at(i+1,r,.08),.36,CEDAR)
            for j in range(4):
                t = i+rng.random()
                grass_blades(grass,rng,at(t,rng.uniform(.66,1.093)*s),0,rng.uniform(.19,.36))
            if s == 1:
                grass_blades(grass,rng,at(i+.48,1.165,.08),pi/2+tau*(i+.48)/144,.30,True)
            if at(i)[2] < .75:
                def foot(j):
                    x,y,_ = at(j,r)
                    return x,y,ground(*f.at(x,y)[:2])-f.h-.05
                stone.q(at(i,r,-.15),at(i+1,r,-.15),foot(i+1),foot(i),STONE)
        for side in (-1.2,1.2):
            if side > 0 or not join(i):
                rail(f, at(i,side), at(i+1,side))
    for j, row in enumerate(data['栏杆柱']):
        post(f, local(row['外']))
        if not join(j*6):
            post(f, local(row['里']))
    post(f,at(856,-1.2))
    post(f,at(864,-1.2))
    rail(f,at(864,-1.2),at(864,1.2))
    f.q(at(864,-1.2),at(864,1.2),at(864,1.2,-.152),at(864,-1.2,-.152),CEDAR)
    # Blend the last metres of the approach into the first surveyed board.
    south = [at(0, r) for r in (-1.2,1.2)]
    def apron(i,p):
        x,y,h = p
        end = ground(f.x+2.6,f.y+y)-f.h+.023
        return x+i*2.6, y, h+(end-h)*i
    for i in range(5):
        t,u = i/5,(i+1)/5
        strip(layer(f,'Paving'),apron(t,south[0]),apron(u,south[0]),apron(u,south[1]),apron(t,south[1]),.23,'e1c69c')


def clearing(f, ground, rng):
    sod = layer(f, 'LivingRoof')
    grass = layer(f, 'Sedge')
    height = ground(f.x,f.y)-f.h
    for i in range(120):
        a,b = i*tau/120,(i+1)*tau/120
        sod.tri((0,0,height+.018),polar(a,7.7,height+.018),polar(b,7.7,height+.018),'9aba67')
        for j in range(22):
            angle = rng.uniform(a,b)
            r = 7.69*rng.random()**.37
            grass_blades(grass,rng,polar(angle,r,height+.018),angle,
                         rng.uniform(.08,.165)*(.8+.17*sin(r*1.23+angle*3)))


def columns(f,data,local,ground):
    stone = layer(f,'Stone')
    for tree in data['树干']:
        trunk = [local(p) for p in tree['中线']]
        x,y,_ = trunk[0]
        pad=ground(*f.at(x,y)[:2])-f.h
        stone.rod((x,y,pad-.24),(x,y,pad+.15),.62,STONE,.616,n=18)
        stone.rod((x,y,pad+.15),(x,y,pad+.22),.616,STONE,.538,n=18)
        for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
            f.rod(a,b,tree['半径'][i],CEDAR,tree['半径'][i+1],n=14)
        for a,b,c in tree['分枝']:
            f.rod(local(a),local(b),.121,CEDAR,.094,n=11)
            f.rod(local(b),local(c),.094,CEDAR,.067,n=11)
    for cross in data['托坡的横木']:
        f.rod(local(cross['从']),local(cross['到']),.11,CEDAR,n=11)
        if cross['斜撑']:
            a,b=cross['斜撑']
            f.rod(local(a),local(b),.085,RAIL,n=9)


def benches(f,deck,z):
    for bench in deck['长凳']:
        a,b = map(radians,bench['方位角'])
        r = bench['里半径']
        t = bench['外半径']
        for i in range(16):
            u,v = a+(b-a)*i/16,a+(b-a)*(i+1)/16
            for l in range(3):
                inner = r+(t-r)*l/3
                outer = inner+(t-r)/3-.012
                h = z+bench['高']
                strip(f,polar(u,inner,h),polar(u,outer,h),polar(v,outer,h),polar(v,inner,h),.067,BOARD)
            if i in (1,7,14):
                for radius in (r+.05,t-.05):
                    f.rod(polar(u,radius,z),polar(u,radius,z+.39),.061,RAIL,n=10)
                f.rod(polar(u,r,z+.34),polar(u,t,z+.34),.046,RAIL,n=9)


def platform(f, data, local):
    deck=data['台面']
    z=deck['海拔']-data['坡脚海拔']
    # Each sawn board is clipped to the opening, leaving a real view of the meadow.
    disk = sh.Point(0,0).buffer(4.3,quad_segs=36)-sh.Point(0,0).buffer(1.,quad_segs=24)
    f.flat(disk,z-.014,BEAM)
    for j in range(-21,21):
        board = disk.intersection(sh.box(-5,j*.21+.004,5,(j+1)*.21-.004))
        f.flat(board,z,shade(BOARD,1+.04*cos(j*3.5)),True)
    f.flat(disk,z-.183,CEDAR)
    for radius,steps in ((1.,96),(4.3,144)):
        for i in range(steps):
            a,b=tau*i/steps,tau*(i+1)/steps
            p,q=polar(a,radius,z),polar(b,radius,z)
            f.q(p,q,lift(q,-.183),lift(p,-.183),RAIL)
            if radius>1 and 28<=i<39:continue
            rail(f,p,q)
            if i%(6 if radius>1 else 8)==0:post(f,p)
    for i in range(856,864):
        def edge(k):
            row = data['坡']['中线']
            j = min(431,int(k/2))
            r = [hypot(*local(row[u])[:2]) for u in (j,j+1)]
            return polar(tau*(k-828)/144,r[0]+(k*.5-j)*(r[1]-r[0])-1.2,z)
        a,b=tau*(i-828)/144,tau*(i+1-828)/144
        strip(f,polar(a,4.3,z),edge(i),edge(i+1),polar(b,4.3,z),.15,BOARD)
    post(f,polar(radians(70),4.3,z))
    post(f,polar(radians(97.5),4.3,z))
    rail(f,polar(radians(70),4.3,z),edge(856))
    rail(f,polar(radians(97.5),4.3,z),edge(864))
    benches(f,deck,z)
    basin=layer(f,'Stone').sub(*local(deck['石水盆']['中心']))
    profile=[(.32,0),(.45,.16),(.50,.36),(.49,.405),(.46,.42),(.412,.408),(.37,.205),(.18,.087)]
    for i in range(36):
        a,b=tau*i/36,tau*(i+1)/36
        for k,((r,h),(u,w)) in enumerate(zip(profile,profile[1:])):
            basin.q(polar(a,r,h),polar(b,r,h),polar(b,u,w),polar(a,u,w),shade('c4bfaf',1+.016*sin(4*i+k)))
    layer(basin,'Windows').rod((0,0,.306),(0,0,.314),.392,'75b5b7',n=36)
    lantern=f.sub(*local(deck['纸灯']['中心']))
    lantern.rod((0,0,.32),(0,0,4.66),.012,BEAM,n=7)
    for i in range(28):
        a,b=i*tau/28,(i+1)*tau/28
        for k in range(14):
            def rib(angle, j):
                angle_v = (j-7)*.166
                return polar(angle,.3*cos(angle_v),.372*sin(angle_v))
            layer(lantern,'PorchLight').q(rib(a,k),rib(b,k),rib(b,k+1),rib(a,k+1),LIGHT)
            if k>0:
                lantern.rod(rib(a,k),rib(b,k),.0026,'c9a577',n=4)
    for s in (-1,1):
        lantern.rod((0,0,s*.31),(0,0,s*.36),.136,BEAM,n=20)


def cap(f,data,rng):
    roof=data['草伞底面']
    def pt(i,j,h=0.):
        ring=roof[j]
        values=ring['每15度的海拔']
        u=i//6%24
        z=values[u]+i%6/6*(values[(u+1)%24]-values[u])
        return polar(i*tau/144,ring['半径'],z-data['坡脚海拔']+h)
    lawn=layer(f,'LivingRoof')
    grass=layer(f,'Sedge')
    for i in range(144):
        for j in range(1,len(roof)):
            f.q(pt(i,j-1),pt(i,j),pt(i+1,j),pt(i+1,j-1),shade(BOARD,1+.034*sin(i*2.52)))
            lawn.q(pt(i,j-1,.24),pt(i,j,.24),pt(i+1,j,.24),pt(i+1,j-1,.24),GREEN)
            if i%6==0:f.rod(pt(i,j-1),pt(i,j),.047,RAIL,n=8)
        f.q(pt(i,-1),pt(i+1,-1),pt(i+1,-1,.24),pt(i,-1,.24),GREEN)
        for j in range(3):
            t = i+j/3
            z = pt(i,-1,.24)[2]
            grass_blades(grass,rng,polar(t*tau/144,7.763,z),t*tau/144,.294,True)


def build(f, source, lights):
    data=json.loads((source/'鹿影塔'/'鹿影塔.json').read_bytes())
    x,y=data['塔心']
    def local(p):
        return p[0]-x,p[1]-y,p[2]-data['坡脚海拔']
    from topo import ground
    rng=Random(336)
    spiral(f,data,local,rng,ground)
    clearing(f,ground,rng)
    columns(f,data,local,ground)
    platform(f,data,local)
    cap(f,data,rng)
    lights.clear()
    for p in data['矮灯']:
        u,v,h=local(p)
        lamp=f.sub(u,v,h,atan2(v,u))
        lamp.rod((0,0,.12),(.161,0,.065),.016,RAIL,n=6)
        lamp.rod((.161,0,.066),(.161,0,.025),.052,BEAM,.132,n=12)
        layer(lamp,'PorchLight').rod((.161,0,.025),(.161,0,-.065),.091,LIGHT,.079,n=12)
        lights.append(lamp.at(.161,0,-.079))
