"""Surveyed timber snow galleries. Local +Y faces the street."""
from collections import defaultdict
from math import atan2, ceil
import json

import numpy as np
import shapely as sh

from mesh import Frame
import streets as st


def _data(D):
    rows = json.loads((D/'地图'/'街上的造型.json').read_bytes())['东西']
    houses = [f['properties'] for f in st._read(D,'房子')]
    tree = sh.STRtree([sh.geometry.shape(f['geometry']).buffer(0) for f in st._read(D,'房子')])
    floors = {k:z for k,z,*_ in json.loads((D/'地图'/'房子高度.json').read_bytes())['房子']}
    for row in rows:
        xy = np.array(row['边'])
        if row['名字']=='雪檐':
            house = houses[tree.nearest(sh.Polygon(xy))]
            yield xy, house, floors[house['id']]
        else:
            yield xy, [houses[tree.nearest(sh.Point(q))]['id'] for q in xy[:2]], None


def prepare(D,topo):
    samples = defaultdict(list)
    topo.gallery = list(_data(D))
    for xy,p,z in topo.gallery:
        if z is None:
            continue
        # Ground along a facade can still carry the house's original
        # foundation cut. Reference the adjacent measured road instead.
        a,b,c,d = xy
        t = np.clip(np.dot(np.array(p.get('door',(a+b)*.5))-a,b-a)/np.dot(b-a,b-a),0,1)
        pt = d+(c-d)*t
        h = float(topo.road(*pt))+.48
        samples[p['id']].append((z,h,*pt))
    topo.snow_floors = {}
    topo.gallery_changes = []
    for k,rows in samples.items():
        z,_,x,y = rows[0]
        h = round(float(np.median([r[1] for r in rows])),3)
        if abs(z-h)>.55:
            topo.snow_floors[k] = h
            topo.gallery_changes.append([k,round(x,2),round(y,2),z,h])


def _spans(a,b,width,blocked):
    # Project each obstruction onto the long edge. A bay or garage remains
    # open sky even when it only intrudes on a corner of the mapped strip.
    tangent = (b-a)/np.linalg.norm(b-a)
    side = np.array([-tangent[1],tangent[0]])*width
    poly = sh.Polygon([a,b,b+side,a+side])
    intervals = []
    for obstacle in sh.get_parts(blocked.intersection(poly)):
        if obstacle.area<.01:
            continue
        t = (sh.get_coordinates(obstacle)-a)@tangent
        intervals.append((t.min()-.035,t.max()+.035))
    u = 0.
    for lo,hi in sorted(intervals):
        if lo-u>.55:
            yield u,lo
        u = max(u,hi)
    if np.linalg.norm(b-a)-u>.55:
        yield u,np.linalg.norm(b-a)


def _roof(f,length,width,dz):
    # A single pitch from the house to a projecting fascia. A separate
    # powder cap wraps over the edge with a shallow chamfer.
    def edge(y,z):
        return [(0,y,z),(length,y,z+dz)]
    runs = [edge(-.02,3.17),edge(width+.08,2.66),edge(width+.08,2.8),
            edge(width+.12,2.84),edge(width+.095,2.93),edge(0,3.49)]
    for a,b,col in zip(runs,runs[1:]+runs[:1],('856144','624129','b3c3d5','d7e0e8','eff4f6','d5dde6')):
        f.q(a[0],a[1],b[1],b[0],col)
    for k in (0,1):
        for j in range(1,len(runs)-1):
            f.tri(runs[0][k],runs[j][k],runs[j+1][k],'815532' if j==1 else 'e2eaf0')
    f.rod((.01,width-.14,2.608),(length-.01,width-.14,2.608+dz),.094,'714b32',n=6)


def _columns(f,length,width,dz,door,topo,counts,notch=None):
    posts = np.linspace(.106,length-.106,max(2,ceil(length/3.07)+1))
    posts = [s for s in posts if abs(s-door)>.84]
    if notch is not None:
        posts=[x for x in posts if not sh.contains_xy(notch,*f.at(x,width-.13)[:2])]
    if not posts:
        return
    for s in posts:
        p = f.sub(s,width-.13,dz*s/length)
        low = min(-.17,topo.ground(p.x,p.y)-p.h-.14)
        p.b(0,0,(2.69+low)*.5,.133,.147,2.69-low,'876042',True)
        p.b(0,0,.098,.169,.184,.223,'5b4133')
        p.b(0,0,2.48,.21,.19,.115,'674028')
        p.rod((0,.04,2.47),(0,-.49,2.765),.049,'866246',n=5)
    if length<1.5:
        return
    s = min(posts,key=lambda t:abs(t-length*.5))
    p = f.sub(s,width+.007,2.16+dz*s/length)
    p.b(0,0,.17,.182,.171,.045,'564339')
    p.b(0,0,-.17,.182,.171,.045,'564339')
    p.sub(0,0,key='PorchLight').b(0,0,0,.135,.138,.298,'ffd488')
    for sign in (-1,1):
        p.b(.069*sign,.072,0,.014,.018,.299,'815635')
    counts['gallery_lights']+=1


def _walk(f,length,width,dz):
    # Connect neighbouring floors with level wooden treads. The roof follows
    # the slope while each tread remains horizontal.
    n = max(1,ceil(abs(dz)/.17))
    for i in range(n):
        z = dz*(i+.5)/n
        L = length/n
        p = f.sub(L*i,0,z)
        boards = max(1,round(L/.245))
        for j in range(boards):
            x = (j+.5)*L/boards
            p.b(x,width/2,-.057,L/boards-.007,width,.114,
                ('ae8054','ac7a52','b6865a','ac7b4e')[j%4])
        p.b(L/2,width/2,-.166,L,width,.111,'725139',True)
        p.q((0,0,-.012),(L,0,-.012),(L,width,-.012),(0,width,-.012),'725238',True)
    return n


def _entry(f,x,width,topo,blocked):
    p = f.sub(x,width)
    a,b,c,d = [p.at(u,v)[:2] for u,v in ((-.66,0),(.66,0),(.66,.62),(-.66,.62))]
    if blocked.intersects(sh.Polygon([a,b,c,d])):
        return False
    rise = p.h-topo.z(*p.at(0,.66)[:2])
    if rise<.096:
        return False
    for i in range(2):
        z = -rise*(i+1)/3
        p.b(0,.154+.297*i,z-.071,1.265,.298,.142,'ab784a',True)
        p.b(0,.296+.297*i,z-.044,1.274,.018,.079,'c29566')
    for u in (-.51,.51):
        p.rod((u,0,-.139),(u,.56,-.144-2*rise/3),.063,'735236',n=5)
    return True


def _banks(topo,frontages,blocked,counts):
    """Banked snow at the ends of plough passes, interrupted at every gate."""
    street = sh.union_all([g for p,g in topo.paves if p['material']=='炉火街自己的铺地'])
    walk = sh.union_all([g for p,g in topo.paves if p['material']=='人行道石板'])
    gaps = [sh.Point(x,y).buffer(2.75) for p,q in topo._rows('小物件')
            if p['kind'] in ('dropk','dropw','tactile','bs_pole','grate')
            for x,y in q.coords]
    free = walk.difference(sh.union_all([blocked,*frontages,*gaps]).buffer(.09))
    path = street.buffer(.37).boundary.intersection(free)
    f = Frame(key='Kerb')
    length = 0.
    for row in sh.get_parts(path):
        if row.geom_type!='LineString' or row.length<5.:
            continue
        station = np.linspace(.25,row.length-.25,ceil(row.length/.78)+1)
        xy = sh.get_coordinates(sh.line_interpolate_point(row,station))
        v = np.gradient(xy,axis=0)
        across = v[:,::-1]*[-1,1]/np.maximum(.001,np.linalg.norm(v,axis=1))[:,None]
        previous = None
        for i,point in enumerate(xy):
            off = np.array([-.213,-.126,.044,.151,.21])
            sample = point + off[:,None]*across[i]
            if not sh.contains_xy(free,*sample.T).all():
                previous = None
                continue
            high = (.212+.068*np.sin(point[1]*1.23))*min(1.,(i+.2)*.72,(len(xy)-i-.8)*.72)
            h = topo.road(*sample.T)+.12 + np.array([-.027,.71,1.,.59,-.026])*high
            current = np.column_stack([sample,h])
            if previous is not None:
                for j,c in enumerate(('c1cfdc','f1f5f6','e6eef3','b8cadb')):
                    f.q(previous[j],previous[j+1],current[j+1],current[j],c)
                length += station[i]-station[i-1]
            previous = current
    counts['ploughed_edge_m'] = round(float(length),2)


def build(D,topo,road,counts):
    floor = {k:z for k,z,*_ in json.loads((D/'地图'/'房子高度.json').read_bytes())['房子']}
    floor.update(topo.snow_floors)
    # Chalet galleries were previously placed at a road-derived elevation.
    # Keep the surveyed street strip and clearance cuts, but meet the new
    # house floor and the actual door, which may be off the parcel centre.
    from city_homes import load
    homes = load(D) if (D/'房子设计/房子').is_dir() else {}
    for k,h in homes.items():
        floor[k]=h['位置']['一楼地板海拔']
    drives = [g for p,g in topo.plots if p['kind'].startswith('dv') or p['kind'] in ('sandp','parking')]
    obstacles = [road,*drives]
    for f in st._read(D,'小物件'):
        k = f['properties']['kind']
        if k.startswith(('cgate','gdoor','bgate')):
            obstacles.append(sh.geometry.shape(f['geometry']).buffer(.65 if k=='bgate' else 1.78))
    blocked = sh.union_all(obstacles)
    sh.prepare(blocked)
    _banks(topo,[sh.Polygon(xy) for xy,p,z in topo.gallery],blocked,counts)
    counts['gallery_changes'] = topo.gallery_changes
    counts['gallery_cuts'] = []
    for xy,p,original in topo.gallery:
        a,b,c,d = xy
        v = b-a
        width,L = np.linalg.norm(d-a),np.linalg.norm(v)
        if original is None:
            z0,z1 = (floor[i] for i in p)
            door = -100.
        else:
            z0 = z1 = floor[p['id']]
            door = np.dot(np.array(p['door'])-a,v)/L if p.get('door') else -100.
            home=homes.get(p['id'])
            if home and isinstance(home['大门'],(int,float)):
                pos=home['位置']
                point=np.array(pos['门面正中'])+np.array(pos['往右'])*home['大门']
                door=np.dot(point-a,v)/L
        root = Frame(*a,z0,atan2(v[1],v[0]),'Timber')
        spans = list(_spans(a,b,width+.13,blocked))
        for smaller in (1.72,1.47,1.21):
            if spans:
                break
            width = min(smaller,width)
            spans = list(_spans(a,b,width+.13,blocked))
        if sum(y-x for x,y in spans)<L-.05:
            counts['gallery_cuts'].append([round(a[0],2),round(a[1],2),round(L,2),
                                           round(float(sum(y-x for x,y in spans)),2)])
        for x,y in spans:
            p0 = root.sub(x,0,(z1-z0)*x/L)
            dz = (z1-z0)*(y-x)/L
            _roof(p0,y-x,width,dz)
            notch=None
            if original is not None and p['id']==1 and hasattr(topo,'snow_site'):
                from snow_parking import gallery
                notch=gallery(p0,y-x,width,topo.snow_site)
            _columns(p0,y-x,width,dz,door-x,topo,counts,notch)
            n = _walk(p0,y-x,width,dz) if notch is None else 1
            if original is None:
                counts['gallery_treads']+=n
            elif p['id'] not in homes and y-x>=1.32 and x-.12<=door<=y+.12:
                center = np.clip(door-x,.66,y-x-.66)
                counts['gallery_entries']+=int(_entry(p0,center,width,topo,blocked))
        if spans:
            counts['galleries']+=1
            counts['gallery_links']+=int(original is None)
