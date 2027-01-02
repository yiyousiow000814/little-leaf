"""The propped temple cherry and April's drift of petals."""
from math import cos, sin, tau, atan2, ceil
from random import Random

import shapely as sh
from mesh import Frame
from _reg_garden_cities import _crown


PINK = ('ffcfdb','ffe1e8','ffbccd','fff1ed','f5b3c9')


def _elder(topo):
    x,y = 21468.,12341.
    z = topo.z(x,y)
    t = Frame(x,y,z,.204,'Timber')
    rng = Random(740035)
    # The old tree is a regular instance. Only this low lateral branch and
    # its brace are fixed to the courtyard, independently of the tree's yaw.
    t.rod((0,0,1.48),(1.23,.19,2.47),.266,'67434b',.184,8)
    t.rod((1.21,.19,2.46),(3.43,0,2.29),.191,'68444a',.121,8)
    t.rod((3.39,0,2.29),(4.63,-.08,2.79),.127,'68444a',.069,7)
    for i in range(7):
        a = i*2.4
        d = 2.15+i*.433
        r = rng.uniform(.81,1.38)
        p = (d+.39*cos(a),r*sin(a),2.99+rng.uniform(0.,.69))
        t.rod((min(d,4.49),0,2.36 if d<3.5 else 2.29+(d-3.43)*.393),p,.068,'734852',.021,5)
        _crown(t.sub(*p,a,'Blossom'),r*.74,rng.choice(PINK),rng)
    # Lash a fork on either side of the low point; its foot follows the slope.
    u,v = t.at(3.58,.092)[:2]
    h = topo.z(u,v)-z
    t.rod((3.58,.092,h-.084),(3.34,0,1.92),.094,'ab835d',.073,8)
    for side in (-1,1):
        t.rod((3.34,0,1.86),(3.34,side*.217,2.465),.075,'b69266',.046,7)
    for i in range(4):
        t.rod((3.34,0,1.892+i*.043),(3.34,0,1.929+i*.043),.113,'dbc69a',n=8)
    return [x,y,round(u,3),round(v,3)]


def _petal(f,x,y,h,rng):
    a = rng.uniform(0,tau)
    s = rng.uniform(.023,.057)
    u,v = s*cos(a),s*sin(a)
    f.q((x-u,y-v,h),(x+.727*v,y-.727*u,h+.007),
        (x+u,y+v,h+.004),(x-.652*v,y+.652*u,h+.005),rng.choice(PINK))


def details(D,topo):
    from reg_yards import _read
    rng = Random(350407)
    f = Frame(key='Petal')
    street = 0
    for p,line in _read(D,'道路'):
        main = p.get('name')=='花见大道'
        if not main and p.get('name') not in ('茶屋街','河畔小路','纸伞巷','站前横街','庭院街'):
            continue
        pitch = .517 if main else 2.37
        for i in range(ceil(line.length/pitch)):
            d = i*pitch
            x,y = line.interpolate(d).coords[0]
            u,v = line.interpolate(d+.07).coords[0]
            a = atan2(v-y,u-x)
            for side in (-1,1):
                if sin(.382*d+side)+cos(.175*d)<-.83:
                    continue
                for j in range(rng.randint(5,13) if main else rng.randint(2,5)):
                    off = side*(p['width']*.5-.154-1.02*rng.random()**3)
                    if rng.random()<.029:
                        off *= rng.random()
                    t = rng.uniform(-.33,.33)
                    X,Y = x+t*cos(a)-off*sin(a),y+t*sin(a)+off*cos(a)
                    h = max(topo.ground(X,Y)+.027,topo.road(X,Y))
                    _petal(f,X,Y,h+.021,rng)
                    street += 1
    temple = stream = 0
    for x,y in ((21468.,12341.),(21428.,12338.),(21470.,12296.),(21430.,12290.)):
        for i in range(242):
            a = rng.uniform(0,tau)
            d = rng.uniform(1.1,4.9)
            X,Y = x+d*cos(a),y+d*sin(a)
            _petal(f,X,Y,topo.z(X,Y)+.048,rng)
            temple += 1
    # Short trains on the water, only along the river walk.
    lane = next(g for p,g in _read(D,'道路') if p.get('name')=='河畔小路')
    wet = topo.wet.intersection(lane.buffer(48.)).buffer(-1.)
    sh.prepare(wet)
    for i in range(150):
        x,y = lane.interpolate(i/150.,normalized=True).coords[0]
        x += rng.uniform(-8.,8.)
        y += rng.uniform(-46.,46.)
        for j in range(rng.randint(5,12)):
            X,Y = x+j*.219,y+sin(j*.34)+rng.uniform(-.24,.24)
            if sh.contains_xy(wet,X,Y):
                _petal(f,X,Y,topo.water(X,Y)+.038,rng)
                stream += 1
    return dict(elder_cherry=_elder(topo),april_petals=dict(street=street,temple=temple,river=stream))


def flower_farm(poly,z,rng):
    """Broad flower fields south of the station. Two blooms per leafy clump."""
    safe = poly.buffer(-.38)
    if safe.is_empty:
        return 0
    sh.prepare(safe)
    a,b,c,d = safe.bounds
    tint,accent = rng.choice((('ffcf79','fff0c9'),('df95ad','ffe8d9'),('b999dc','e6c6ea'),('fff0df','fed7a9')))
    total = 0
    pitch = .842
    for i in range(ceil((c-a)/pitch)):
        for j in range(ceil((d-b)/pitch)):
            x = a+(i+rng.uniform(.27,.73))*pitch
            y = b+(j+rng.uniform(.27,.73))*pitch
            if not sh.contains_xy(safe,x,y):
                continue
            g = Frame(x,y,z(x,y),rng.uniform(0,tau),'Vegetation')
            h = rng.uniform(.349,.567)
            leaf = rng.choice(('719842','87b350','698f4b','659753'))
            for sign in (-1,1):
                u = sign*.166
                g.tri((0,-.14,-.096),(u,-.05,h),(sign*.416,.216,.094),leaf)
                g.tri((u,-.05,h),(0,.12,-.079),(sign*.351,-.274,.18),'96b858')
                color = accent if sin(.321*x)+cos(.179*y)+rng.random()<.18 else tint
                g.q((u-.144,-.056,h+.038),(u,.098,h+.049),
                    (u+.156,-.041,h+.017),(u,-.204,h-.058),color)
                h *= .784
            total += 1
    return total
