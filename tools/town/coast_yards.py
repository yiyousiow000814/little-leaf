"""Painted coastal courtyards, hill fences and the allotments above the port."""
from collections import Counter
from math import atan2, ceil, cos, dist, floor, pi, sin, tau
from random import Random

import shapely as sh

from mesh import Frame, shade
from yards import _bed, _boundary, _path, _rows, _service, _tuft
import coast_homes

KINDS = set('greens flowerbed blooms bush potrow herbs bgate cgate_w1 cgate_w2 '
            'cgate_g1 cgate_g2 cloth cloth_w tuft fern shrub'.split())
LINES = set('hedge fence lowwall stonewall brook hoard scaffold hv'.split())
GREENS = ('457955','698b40','51865c','749b51','678e46','7ea652')
LINEN = ('f4e9cb','e6b35a','619baf','e39978','6ca794','f5efde','ca6650')


def _lines(D,topo,avoid,rng):
    area = sh.box(*topo.bounds)
    counts = Counter()
    clipped, towers, trimmed = [], set(), []
    drive = sh.STRtree([sh.geometry.shape(r['geometry']) for r in _rows(D,'路面')
                        if r['properties']['material'].startswith(('柏油','巷子'))])
    reserved = __import__('entrance_steps').yard_clearance(D)
    from fence_grade import Batch
    fences=Batch(D,topo)
    wet_length = 0.
    for item in _rows(D,'线状物'):
        p = item['properties']
        k = p['kind']
        if k not in LINES:
            continue
        line = sh.geometry.shape(item['geometry'])
        spans = [line]
        if not area.covers(line):
            spans = [g for g in sh.get_parts(line.intersection(area))
                     if g.geom_type=='LineString' and g.length>.01]
            clipped.append([k,line.coords[0],line.coords[-1],
                            [(g.coords[0],g.coords[-1]) for g in spans]])
        if k in ('fence','hedge') and reserved.intersects(line):
            spans=[g for part in spans for g in sh.get_parts(part.difference(reserved))
                   if g.geom_type=='LineString' and g.length>.21]
            clipped.append([k,line.coords[0],line.coords[-1],
                            [(g.coords[0],g.coords[-1]) for g in spans]])
        for seg in spans:
            if k=='brook':
                # Terrain already supplies the water polygons for these centre lines.
                wet_length += seg.intersection(topo.wet).length
                for reach in sh.get_parts(seg.difference(topo.wet)):
                    if reach.length>.5:
                        _service(reach,k,topo,avoid,towers)
            elif k in ('scaffold','hoard','hv'):
                _service(seg,k,topo,avoid,towers)
            elif k=='stonewall':
                _pond_wall(seg,topo)
            elif fences.add(seg,p):
                continue
            else:
                # Subdivide over changes in grade, not just long spans.
                pts = _path(list(seg.coords),2.94 if k=='fence' else 2.66)
                path = [pts[0]]
                def grade(a,b,depth):
                    mid = (a[0]+b[0])*.5,(a[1]+b[1])*.5
                    if depth and abs(topo.z(*mid)-(topo.z(*a)+topo.z(*b))/2)>.126:
                        grade(a,mid,depth-1)
                        grade(mid,b,depth-1)
                    else:
                        path.append(b)
                for a,b in zip(pts,pts[1:]):
                    grade(a,b,3)
                # A few alleys have less than half a hedge width between centre and curb.
                if k=='hedge':
                    near = drive.query(seg,predicate='dwithin',distance=.33)
                    if len(near):
                        room = min(seg.distance(drive.geometries[j]) for j in near)
                        width = round(min(p['thick'],1.57*room),3)
                        if width>0 and width<p['thick']:
                            trimmed.append([k,list(seg.coords),p['thick'],width])
                            p = dict(p,thick=width)
                _boundary(path,p,topo.z,rng)
        counts[k] += 1
    fences.build()
    return dict(lines=dict(counts),clipped=clipped,trimmed=trimmed,towers=len(towers),brook_water_m=round(wet_length,2))


def _pond_wall(seg,topo):
    # Dark green waterline, wide masonry base, narrow sunlit top.
    f = Frame(key='Stone')
    from fence_grade import profile
    import numpy as np
    def ground(x,y):
        soil=topo.z(x,y)
        return np.where(sh.intersects_xy(topo.wet,x,y),np.fmax(soil,topo.water(x,y)),soil)
    fit=profile(seg,ground,getattr(topo,'wall_top',None))
    if fit is None:
        return
    path,levels,gaps=fit
    previous = None
    for i,(x,y) in enumerate(path):
        a,b = path[max(i-1,0)]
        c,d = path[min(i+1,len(path)-1)]
        angle = atan2(d-b,c-a)
        surface = topo.z(x,y)
        wet = sh.intersects_xy(topo.wet,x,y)
        h = levels[i]
        def at(r,z):
            return x-r*sin(angle),y+r*cos(angle),z
        base = min(surface,gaps[max(0,i-1)][0],gaps[min(i,len(gaps)-1)][0])-.52
        row = [at(-.36,base),at(-.304,h+.208),at(-.251,h+.81),at(-.207,h+.894),
               at(.207,h+.894),at(.251,h+.81),at(.304,h+.208),at(.36,base)]
        if previous:
            foot = '586e61' if wet else '877e6b'
            stone = ('a59c89','afa58e','9d9887')[i%3]
            for j,col in enumerate((foot,stone,'bcb29a','d3c7ab','bcb29a',stone,foot)):
                f.q(previous[j],row[j],row[j+1],previous[j+1],col,j in (1,3,5))
        if i in (0,len(path)-1):
            for j in range(3):
                f.q(row[j],row[j+1],row[-j-2],row[-j-1],'a59c89')
        previous = row


def _gate(f,k,s,z,rng,paint):
    back = k=='bgate'
    slide = k.endswith('2')
    wood = back or k.startswith('cgate_w')
    w = (.7 if back else 1.75)*s
    h = 1.047 if back else 1.218
    fill = paint if wood else '3f7a5e' if slide else 'e8e0cc'
    for sign in (-1,1):
        x = w*sign
        base = z(*f.at(x,0)[:2])-f.h
        f.b(x,0,base+h*.5,.128,.148,h+.185,'8c6547' if wood else 'c9baa0')
        f.b(x,0,base+h+.084,.159,.18,.079,paint)
        if slide and sign>0:
            continue
        # Gates rest on the yard side without a barrier across the lane.
        length = 2*w if slide else w-.026
        leaf = f.sub(x,.39 if slide else 0,base,pi if slide else pi/2+.042*sign)
        def grade(u):
            return z(*leaf.at(u,0)[:2])-leaf.h
        lo,hi = grade(0),grade(length)
        def rail(bottom,top,c,offset=0):
            leaf.q((0,offset,lo+bottom),(length,offset,hi+top),
                   (length,offset,hi+top+.085),(0,offset,lo+bottom+.085),c)
        rail(.174,.174,shade(fill,.76))
        rail(h-.201,h-.201,shade(fill,.91))
        if wood:
            rail(.22,h-.251,'806043',-.017)
        n = max(4,round(length/(.182 if wood else .221)))
        for i in range(n):
            u = (i+.5)*length/n
            a = .059 if wood else .025
            g = grade(u)
            t = lo+(hi-lo)*u/length+h-(.115 if wood else .044)*abs(2*u/length-1)
            leaf.q((u-a,.012,g+.106),(u+a,.012,g+.106),
                   (u+a,.012,t),(u-a,.012,t),shade(fill,rng.uniform(.95,1.03)))
            if wood:
                leaf.tri((u-a,.012,t),(u+a,.012,t),(u,.012,t+.049),fill)
        leaf.b(length-.064,0,hi+h*.58,.085,.082,.082,'3c4d51')


def _wash(f,k,s,z,rng,avoid,changes):
    white = k=='cloth_w'
    full = width = (9.55 if white else 11.68)*s
    for i in range(10):
        axis = sh.LineString([f.at(x,0)[:2] for x in (-width/2,width/2)])
        if not len(avoid.query(axis,predicate='dwithin',distance=.17)):
            break
        width *= .91
    if width!=full:
        changes.append([k,f.x,f.y,round(full,3),.32,round(width,3),.32])
    n = max(3,round(width/rng.uniform(.986,1.206)))
    a,b = (z(*f.at(x,0)[:2])-f.h for x in (-width/2,width/2))
    for x,g in ((-width/2,a),(width/2,b)):
        f.b(x,0,g+1.016,.079,.074,2.248,'886148')
        f.b(x,0,g+2.074,.085,.082,.075,'e9cc92')
    def at(u,t=0):
        return (u-.5)*width,.102*t*sin(18*u),2.081+(b-a)*u+a-.68*u*(1-u)-t
    for i in range(n):
        f.q(at(i/n),at((i+1)/n),at((i+1)/n,.014),at(i/n,.014),'816546')
        if i and rng.random()<.121:
            continue
        shirt = not white and rng.random()<.42
        span = min(.778,width/n*.83)
        u = (i+.5)/n
        color = rng.choice(('f5efde','eee2cc')) if white else rng.choice(LINEN)
        drop = rng.uniform(.49,.72) if shirt else rng.uniform(.725,1.24)
        half = span*(.289 if shirt else .45)/width
        l,r = u-half,u+half
        for side,x in ((-1,l),(1,r)):
            f.q(at(x),at(u),at(u,drop),at(x,drop),shade(color,.91 if side<0 else 1.))
            if shirt:
                end = x+side*half*.47
                f.q(at(x),at(end,.063),at(end,.248),at(x,.208),color)
            p,q,h = at(x)
            f.tri((p-.024,q+.012,h+.048),(p+.024,q+.012,h+.048),(p,q+.012,h-.074),'bb834c')
        if not shirt:
            trim = rng.choice(('f1e9d2','e2aa70','51859a')) if not white else 'eddab6'
            f.q(at(l,drop),at(r,drop),at(r,drop+.046),at(l,drop+.046),trim)

def _frond(f,s,rng):
    for i in range(7):
        a = i*tau/7
        length = s*rng.uniform(.383,.648)
        t = f.sub(0,0,-.038,a)
        for j in range(5):
            u = (j+.5)/5
            x,h = length*u,length*(1.68*u-.96*u*u)
            for side in (-1,1):
                t.tri((x-.075,0,h-.04),(x+.098*length,side*.14*length,h+.071),
                      (x+.074,0,h+.063),GREENS[(j+i)%len(GREENS)])
        t.q((0,-.013,0),(0,.013,0),(.47*length,.012,.594*length),(.47*length,-.012,.594*length),'6e9651')
        t.q((.47*length,-.012,.594*length),(.47*length,.012,.594*length),
            (length,.009,.72*length),(length,-.009,.72*length),'83a156')


def _grass(f,h,w,color,rng,reed=False):
    # Broad tapered blades face the sea breeze with a single lit fold.
    for i in range(5):
        a = i*2.4
        x,y = w*cos(a),w*sin(a)
        tip = (x+.13*h,y-.04*h,h*rng.uniform(.67,1.15))
        m = (.58*x-.223*y,.58*y+.223*x,h*.52)
        f.tri((0,0,-.058),m,tip,shade(color,1.08))
        f.tri((0,0,-.058),(.58*x+.223*y,.58*y-.223*x,h*.52),tip,shade(color,.94))
    if reed:
        f.q((-.014,0,0),(.014,0,0),(.118,0,h),(.093,0,h),'728647')
        f.rod((.105,0,h-.026),(.132,0,h+.226),.04,'9e653b',.029,4)


def _allotment(poly,z,rng,index):
    # Keep the original marker posts clear. Each renter chooses the row spacing and crop.
    corners = list(poly.minimum_rotated_rectangle.exterior.coords)
    (x,y),(u,v) = max(zip(corners,corners[1:]),key=lambda edge:dist(*edge))
    t = atan2(v-y,u-x)
    c,s = cos(t),sin(t)
    x,y = poly.centroid.coords[0]
    safe = poly.buffer(-.315)
    col = GREENS[index%len(GREENS)]
    rows,plants = 0,0
    variety = index%4
    for j in range(-13,14):
        shift = (.75+.046*variety)*j
        a,b = x-s*shift,y+c*shift
        axis = sh.LineString(((a-16*c,b-16*s),(a+16*c,b+16*s)))
        for strip in sh.get_parts(axis.intersection(safe)):
            if strip.geom_type!='LineString' or strip.length<.62:
                continue
            f = Frame(*strip.coords[0],0,t,'Vegetation')
            prev = None
            n = max(1,round(strip.length/(.585+.048*variety)))
            for m in range(n+1):
                X = strip.length*m/n
                g = z(*f.at(X,0)[:2])
                row = [(X,-.274,g-.061),(X,0,g+.104),(X,.274,g-.061)]
                if prev:
                    for i in (0,1):
                        f.q(prev[i],prev[i+1],row[i+1],row[i],('906443','ac8357')[i])
                    root = (prev[1][2]+row[1][2])*.5-.038
                    xx = X-.5*strip.length/n
                    if variety==2:
                        _grass(f.sub(xx,0,root),.58,.25,col,rng)
                    else:
                        _tuft(f,xx,0,root,.297,.31+.09*variety,col,rng)
                    if variety==3 and m%2==1:
                        f.rod((xx,0,root), (xx,.066,root+1.07),.021,'9b7548',n=4)
                        f.ball(xx,.109,root+.466,.082,'cb5237',n=4)
                    plants += 1
                prev = row
            rows += 1
    return rows,plants


def _grow(D,topo,avoid,rng):
    counts, planted = Counter(),Counter()
    rows = 0
    for item in _rows(D,'地块'):
        k = item['properties']['kind']
        if k not in ('vegbed','swath','longgrass','reedbed','herb'):
            continue
        counts[k] += 1
        poly = sh.geometry.shape(item['geometry']).buffer(0)
        for j in avoid.query(poly,predicate='intersects'):
            poly = poly.difference(avoid.geometries[j].buffer(.16))
        if k=='vegbed':
            n,m = _allotment(poly,topo.z,rng,counts[k])
            rows += n
            planted[k] += m
            continue
        # Only grow inside mapped parcels, leaving paths and beach sand untouched.
        herb,reed,hay = k=='herb',k=='reedbed',k=='swath'
        pitch = .34 if herb else .814 if reed else 1.08
        safe = poly.buffer(-.172 if herb else -.381)
        if safe.is_empty:
            continue
        sh.prepare(safe)
        x,y,u,v = safe.bounds
        for i in range(ceil((u-x)/pitch)):
            for j in range(ceil((v-y)/pitch)):
                X,Y = x+(i+rng.uniform(.1,.9))*pitch,y+(j+rng.uniform(.1,.9))*pitch
                if not sh.contains_xy(safe,X,Y):
                    continue
                f = Frame(X,Y,topo.z(X,Y),rng.random()*tau,'Vegetation')
                if herb:
                    _tuft(f,0,0,-.04,.18,.33,rng.choice(GREENS),rng,'dfcbf2' if i%3==0 else None)
                elif hay:
                    _grass(f,.215,.31,rng.choice(('dcb769','e2c484','cdae66')),rng)
                elif reed:
                    _grass(f,rng.uniform(.89,1.67),.336,rng.choice(('62854e','839b53','6e904b')),rng,i%3==1)
                else:
                    _grass(f,rng.uniform(.42,.79),.419,rng.choice(('99a84c','85993e','b6b656')),rng)
                planted[k] += 1
    return dict(fields=dict(counts),planted=dict(planted),allotment_rows=rows)


def build(D,topo):
    houses = [(r['properties'],sh.geometry.shape(r['geometry'])) for r in _rows(D,'房子')]
    objects = [(r['properties'],sh.geometry.shape(r['geometry'])) for r in _rows(D,'小物件')]
    if not coast_homes._seeds:
        coast_homes.configure(houses,objects)
    homes = sh.STRtree([g for p,g in houses])
    avoid = sh.STRtree([sh.geometry.shape(r['geometry']) for r in _rows(D,'路面')]+[g for p,g in houses])
    stats = _lines(D,topo,avoid,Random(74011))
    stats.update(_grow(D,topo,avoid,Random(74117)))
    reserved=__import__('entrance_steps').yard_clearance(D)
    counts,fitted = Counter(),[]
    for i,(p,point) in enumerate(objects):
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = point.coords[0]
        if reserved.distance(point)<(1.8 if 'gate' in k else .43):
            fitted.append([k,x,y,'stairwell'])
            continue
        rng = Random(74119+257*i)
        s = p['scale']
        f = Frame(x,y,topo.z(x,y),p['angle'],'Shrubs')
        if 'gate' in k:
            owner = houses[homes.nearest(point)][0]['id']
            _gate(f.sub(0,0,key='Timber'),k,s,topo.z,rng,coast_homes.paint(owner))
        elif k.startswith('cloth'):
            _wash(f.sub(0,0,key='Props'),k,s,topo.z,rng,avoid,fitted)
        elif k=='tuft':
            _grass(f,.49*s,.316*s,'879845',rng)
        elif k=='fern':
            _frond(f,s,rng)
        else:
            _bed(f,'bush' if k=='shrub' else k,s,topo.z,rng,avoid,fitted)
        counts[k] += 1
    stats.update(objects=dict(counts),fitted=fitted)
    return stats
