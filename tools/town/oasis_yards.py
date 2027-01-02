"""Oasis courtyard adobe, open garden gates and the lower storey of the date groves."""
from collections import Counter
from math import atan2, ceil, cos, floor, hypot, pi, sin
from random import Random

import shapely as sh
from mesh import Frame, collision, shade
from yards import _bed, _boundary, _laundry, _path, _rows, _service

KINDS = set('greens flowerbed blooms bush herbs potrow cloth bgate cgate_w1 cgate_w2 fgate'.split())
LINES = set('mudwall notch ditch swale fence hedge brook canal upipe'.split())
EARTH = ('c79c6a','caa171','c59665','be9365','cfaa7a','cda172')
LEAF = ('718547','64804b','879452','5d7a45','829a5e','647c53')


def _adobe(coords,p,z,rng):
    # Thicker, darker foot; the top two bands turn in towards the rounded coping.
    f = Frame(key='Stone')
    h,r = p['height'],p['thick']/2
    color = 'dfc9a4' if rng.random()<.036 else rng.choice(EARTH)
    # Follow rapid changes where an alley climbs past a level house foundation.
    pts = _path(coords,2.27)
    xy = [pts[0]]
    def follow(a,b,depth):
        x,y = (a[0]+b[0])/2,(a[1]+b[1])/2
        if depth and abs(z(x,y)-(z(*a)+z(*b))/2)>.173:
            follow(a,(x,y),depth-1)
            follow((x,y),b,depth-1)
        else:
            xy.append(b)
    for u,v in zip(pts,pts[1:]):
        follow(u,v,3)
    normals = []
    for (x,y),(u,v) in zip(xy,xy[1:]):
        d = hypot(u-x,v-y)
        normals.append(((y-v)/d,(u-x)/d,d))
    prev = None
    closed = xy[0]==xy[-1]
    for i,(x,y) in enumerate(xy):
        a,b,l = normals[i-1 if i or closed else 0]
        c,d,m = normals[0 if closed and i==len(normals) else min(i,len(normals)-1)]
        k = 1+a*c+b*d
        nx,ny = ((a+c)/k,(b+d)/k) if k>.21 else (a,b)
        reach = r*abs(nx*b-ny*a)
        if reach>.43*min(l,m):
            s = .43*min(l,m)/reach
            nx,ny = nx*s,ny*s
        g = float(z(x,y))
        top = h+rng.uniform(-.029,.031)
        foot = rng.uniform(.22,.29)
        def pos(w,t):
            return (x+nx*r*w,y+ny*r*w,g+t)
        row = [pos(-1,-.49),pos(-.983,foot),pos(-.789,top-.102),pos(-.493,top),
               pos(.493,top),pos(.789,top-.102),pos(.983,foot),pos(1,-.49)]
        if closed and i==len(normals):
            row = first
        if not i:
            first = row
        if not closed and i in (0,len(normals)):
            for j,tone in enumerate((.81,.95,1.04)):
                f.q(row[j],row[j+1],row[-2-j],row[-1-j],shade(color,tone))
        if prev:
            tone = rng.uniform(.983,1.017)
            for j,s in enumerate((.818,.98,1.041,1.091,1.031,.97,.806)):
                f.q(prev[j],row[j],row[j+1],prev[j+1],shade(color,s*tone))
            collision.append((lo,pos(0,-.49),pos(0,top)))
            collision.append((lo,pos(0,top),hi))
        prev,lo,hi = row,pos(0,-.49),pos(0,top)


def _door(f,k,s,z,rng):
    small = k=='bgate'
    field = k=='fgate'
    slide = k=='cgate_w2'
    w = (.706 if small else 2.12 if field else 1.75)*s
    h = 1.18 if field else rng.uniform(1.58,1.76)
    paint = '3d7686' if rng.random()<.074 else rng.choice(('624735','74533d','715039','644634','876345'))
    wood = '593e2d'
    cap = rng.choice(EARTH)
    hinge = rng.choice((-1,1))
    for sign in (-1,1):
        x = sign*w
        base = z(*f.at(x,0)[:2])-f.h
        f.b(x,0,base+h*.5,.128,.174,h+.244,wood)
        if not field:
            f.b(x+.093*sign,0,base+h*.48,.206,.347,h+.201,cap)
            f.b(x+.093*sign,0,base+h+.051,.188,.295,.12,shade(cap,1.1))
        if (small or slide) and sign!=hinge:
            continue
        # The local +Y side is inside the courtyard. Keep the whole threshold clear.
        leaf_w = w*2-.127 if small or slide else w-.057
        a = (0 if sign>0 else pi) if slide else pi/2-sign*.055
        panel = f.sub(x,.29 if slide else 0,base,a)
        def ground(x):
            return z(*panel.at(x,0)[:2])-panel.h
        left,right = ground(0),ground(leaf_w)
        def grade(x):
            return left+(right-left)*x/leaf_w
        n = round(leaf_w/(.32 if field else .217))
        for i in range(n):
            u,v = leaf_w*i/n,leaf_w*(i+1)/n-.013
            if field:
                v = u+.102
            top = h+rng.uniform(-.057,.012)
            panel.q((u,0,.074+ground(u)),(v,0,.074+ground(v)),(v,0,top+grade(v)),(u,0,top+grade(u)),
                    shade(paint,rng.uniform(.917,1.081)))
        for level in (.27,h-.28):
            lo,hi = left+level,right+level
            for y in (-.028,.028):
                panel.q((0,y,lo-.059),(leaf_w,y,hi-.059),(leaf_w,y,hi+.059),(0,y,lo+.059),wood)
            panel.q((0,-.028,lo+.059),(leaf_w,-.028,hi+.059),
                    (leaf_w,.028,hi+.059),(0,.028,lo+.059),wood)
        if not slide:
            panel.q((0,.041,.24+left),(leaf_w,.041,h-.31+right),
                    (leaf_w,.041,h-.212+right),(0,.041,.338+left),shade(wood,1.14))
        panel.b(leaf_w-.087,0,h*.54+grade(leaf_w-.087),.116,.112,.087,'494339')


def _waterway(line,k,z,avoid):
    # The short outlets need to meet their parent irrigation bed, not cover its edge.
    w = {'canal':.93,'ditch':.392,'notch':.158}[k]
    stone = 'b6976d' if k=='canal' else 'a7865e'
    bed = '5b908a' if k=='canal' else '75a69b'
    parts = [line]
    for j in avoid.query(line,predicate='dwithin',distance=w+.06):
        mask = avoid.geometries[j].buffer(w+.06)
        parts = [g for old in parts for g in sh.get_parts(old.difference(mask))
                 if g.geom_type=='LineString' and g.length>.11]
    f = Frame(key='Stone')
    for part in parts:
        pts = _path(list(part.coords),.94 if k!='notch' else .62)
        prev = None
        for i,(x,y) in enumerate(pts):
            u,v = pts[max(0,i-1)]
            a,b = pts[min(len(pts)-1,i+1)]
            t = atan2(b-v,a-u)
            def pt(d,offset):
                X,Y = x-sin(t)*w*d,y+cos(t)*w*d
                return X,Y,z(X,Y)+offset
            lip = .072 if k=='notch' else .118
            h = .052 if k=='notch' else .039
            row = [pt(-1,-.075),pt(-.87,lip),pt(-.661,h),pt(.661,h),pt(.87,lip),pt(1,-.075)]
            if prev:
                for j,c in enumerate(('947250',stone,bed,stone,'947250')):
                    f.q(prev[j],row[j],row[j+1],prev[j+1],c)
            prev = row

def _plot(f,z,w,d,rng):
    # A sunken watering square with a hand-packed berm, two rows of edible greens.
    def vertex(u,v,h):
        x,y,_ = f.at(u,v)
        return (u,v,z(x,y)+h)
    outer,top,inside = [],[],[]
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        outer.append(vertex(i*w,j*d,-.081))
        top.append(vertex(i*(w-.091),j*(d-.091),.14))
        inside.append(vertex(i*(w-.194),j*(d-.194),.059))
    for j in range(4):
        f.q(outer[j-1],outer[j],top[j],top[j-1],'ba8e55')
        f.q(top[j-1],top[j],inside[j],inside[j-1],'a17546')
    f.q(*inside,rng.choice(('87603e','916a42','795b3c')))
    color = rng.choice(LEAF)
    n = max(2,round(w*2/.69))
    tall = rng.uniform(.24,.49)
    for j in range(2):
        for i in range(n):
            a,b = (i+.5)/n,.238+j*.524
            x,y = (2*a-1)*(w-.194),(2*b-1)*(d-.194)
            g = ((1-max(a,b))*inside[0][2]+max(a-b,0)*inside[1][2]+
                 min(a,b)*inside[2][2]+max(b-a,0)*inside[3][2]-.03)
            h = tall*rng.uniform(.8,1.23)
            angle = rng.uniform(0,pi)
            for k in range(3):
                u,v = .321*cos(angle+k*2.0944),.321*sin(angle+k*2.0944)
                a1 = (x+.67*u-.52*v,y+.67*v+.52*u,g+h*.62)
                tip = (x+u,y+v,g+h)
                f.tri((x,y,g),tip,a1,shade(color,.82+k*.086))
                f.tri(a1,tip,(x,y,g+.84*h),shade(color,1.02+k*.063))


def _fields(D,z,avoid,channels,rng):
    from oasis_grove import orchard, FIELD_ANGLE
    roots = sh.STRtree([sh.Point(x,y) for x,y,*_ in orchard(D)])
    water = sh.STRtree(channels)
    grid = Frame(14000.,7400.,0.,FIELD_ANGLE,'Vegetation')
    counts,beds = Counter(),Counter()
    for r in _rows(D,'地块'):
        k = r['properties']['kind']
        if k not in ('veg','date1','date2','date3'):
            continue
        counts[k] += 1
        parcel = sh.geometry.shape(r['geometry']).buffer(-.172)
        sh.prepare(parcel)
        # Interleave two 4.25 m strips with each row of date palms.
        xs,ys = zip(*(((x-grid.x)*grid.c+(y-grid.y)*grid.s,(y-grid.y)*grid.c-(x-grid.x)*grid.s)
                      for x,y in sh.get_coordinates(parcel)))
        for i in range(floor(min(xs)/4.4),ceil(max(xs)/4.4)):
            for j in range(floor((min(ys)-1)/4.25),ceil((max(ys)-1)/4.25)):
                if k!='veg' and rng.random()<.124:
                    continue
                f = grid.sub((i+.5)*4.4,(j+.5)*4.25+1)
                for w,d in ((1.91,1.44),(1.29,1.089)):
                    box = sh.Polygon([f.at(u,v)[:2] for u,v in ((w,d),(w,-d),(-w,-d),(-w,d))])
                    if (parcel.covers(box) and not len(roots.query(box,predicate='dwithin',distance=.63))
                            and not len(avoid.query(box,predicate='dwithin',distance=.39))
                            and not len(water.query(box,predicate='intersects'))):
                        _plot(f,z,w,d,rng)
                        beds[k] += 1
                        break
    return dict(counts),dict(beds)


def build(D,topo):
    z = topo.z
    extent = sh.box(*topo.bounds)
    from fence_grade import Batch
    fences=Batch(D,topo)
    rng = Random(740392)
    avoid = sh.STRtree([sh.geometry.shape(r['geometry']) for layer in ('路面','房子')
                        for r in _rows(D,layer)])
    counts,lines = Counter(),Counter()
    fitted,clipped,channels,subsurface = [],[],[],[]
    for r in _rows(D,'线状物'):
        p,coords = r['properties'],r['geometry']['coordinates']
        k = p['kind']
        if k not in LINES:
            continue
        line = sh.LineString(coords)
        spans = [line]
        if not extent.covers(line):
            spans = [g for g in sh.get_parts(line.intersection(extent))
                     if g.geom_type=='LineString' and g.length>.009]
            clipped.append([k,coords[0],coords[-1],[(g.coords[0],g.coords[-1]) for g in spans]])
        for path in spans:
            if fences.add(path,p):
                continue
            elif k=='hedge':
                _boundary(list(path.coords),p,z,rng)
            elif k in ('notch','canal','ditch'):
                _waterway(path,k,z,avoid)
                channels.append(path.buffer({'notch':.21,'canal':1.,'ditch':.49}[k]))
            elif k=='upipe':
                # This is the buried qanat linking the seven surveyed ventilation shafts.
                subsurface.append(list(path.coords))
            elif k=='brook':
                # Its entire in-bounds centreline already has a polygonal water surface.
                for uncovered in sh.get_parts(path.difference(topo.wet)):
                    if uncovered.length>.6:
                        _service(uncovered,k,topo,avoid,set())
            else:
                _service(path,k,topo,avoid,set())
        lines[k] += 1
    fences.build()
    for r in _rows(D,'小物件'):
        p = r['properties']
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = r['geometry']['coordinates']
        f = Frame(x,y,float(z(x,y)),p['angle'],'Shrubs')
        s = p['scale']
        if 'gate' in k:
            _door(f.sub(0,0,key='Timber'),k,s,z,rng)
        elif k=='cloth':
            _laundry(f.sub(0,0,key='Props'),k,s,z,rng)
        else:
            _bed(f,k,s,z,rng,avoid,fitted)
        counts[k] += 1
    fields,rows = _fields(D,z,avoid,channels,rng)
    return dict(objects=dict(counts),lines=dict(lines),fields=fields,beds=rows,
                fitted=fitted,clipped=clipped,underground=subsurface)
