"""Town survey yard boundaries, furnished plots and crops. Z is altitude in metres."""
import json
from collections import Counter
from math import atan2, ceil, cos, dist, hypot, pi, sin, tau
from random import Random

import shapely as sh
from mesh import Frame, collision, shade

KINDS = set('greens flowerbed blooms hedge bush potrow herbs bgate cgate_g1 cgate_g2 '
            'cgate_w1 cgate_w2 cloth cloth_w fgate_o'.split())
LINES = {'fence','lowwall','hedge'}
SERVICES = set('swale moorl hv brook scaffold hoard xbd canal string upipe'.split())
OAK = ('967056','a77c54','866445','967355','ad895e','a3997b')
GREENS = ('54793e','5e8149','537450','668545','638349','6d884b')
PETALS = (('f2c45e','ec9548'), ('df907d','f7cba6'), ('c0788a','f5b0a2'),
          ('9087bd','e3c1df'), ('f0e8c5','f7be54'), ('de6e42','f6ae53'))


def _rows(D, file):
    return json.loads((D / '地图' / (file+'.geojson')).read_bytes())['features']


def _path(coords, interval):
    result = [coords[0]]
    for (x,y),(u,v) in zip(coords,coords[1:]):
        n = ceil(hypot(u-x,v-y)/interval)
        result.extend((x+(u-x)*i/n,y+(v-y)*i/n) for i in range(1,n+1))
    return result


def _boundary(coords, p, z, rng):
    kind, h, r = p['kind'], p['height'], p['thick']/2
    rail = kind=='fence'
    leafy = kind=='hedge'
    f = Frame(key='Timber' if rail else 'Shrubs' if leafy else 'Stone')
    color = rng.choice(OAK if rail else GREENS if leafy else ('c2b39b','b08872','bcb39d'))
    xy = _path(coords,3.55 if rail else 4.5)
    norms = []
    for (x,y),(u,v) in zip(xy,xy[1:]):
        length = hypot(u-x,v-y)
        norms.append(((y-v)/length,(u-x)/length))
    # Each shared post is also the mitred joint between adjacent panels.
    rows = []
    closed = xy[0]==xy[-1]
    for i,(x,y) in enumerate(xy):
        a,b = norms[i-1 if i or closed else 0]
        c,d = norms[0 if i==len(norms) and closed else min(i,len(norms)-1)]
        # Short doglegs and survey reversals must not fold the inside face through itself.
        k = 1+a*c+b*d
        nx,ny = ((a+c)/k,(b+d)/k) if k>.22 else (a,b)
        if 0 < i < len(xy)-1:
            clearance = .43*min(dist(xy[i-1],xy[i]),dist(xy[i],xy[i+1]))
            if r*abs(nx*b-ny*a)>clearance:
                scale = clearance/(r*abs(nx*b-ny*a))
                nx,ny = nx*scale,ny*scale
        g = float(z(x,y))
        top = h+(rng.uniform(-.052,.046) if leafy else 0)
        def pt(w,t):
            return x+w*nx,y+w*ny,g+t
        if rail:
            row = [pt(0,t) for t in (.32,.45,.82,.97)]
            if not (closed and i==len(xy)-1):
                for u,v in ((.057*b,-.057*a),(.057*a,.057*b)):
                    f.q((x-u,y-v,g-.13),(x+u,y+v,g-.13),
                        (x+.76*u,y+.76*v,g+h),(x-.76*u,y-.76*v,g+h),shade(color,.83))
            row.extend([pt(-r,.97),pt(r,.97)])
        else:
            shoulder = .17 if leafy else .077
            crown = .61*r if leafy else .85*r
            row = [pt(-r,-.19),pt(-r,top-shoulder),pt(-crown,top),
                   pt(crown,top),pt(r,top-shoulder),pt(r,-.19)]
            if not closed and i in (0,len(xy)-1):
                f.q(row[0],row[1],row[4],row[5],shade(color,.84))
                f.q(row[1],row[2],row[3],row[4],color)
        if rows:
            prev, lo, hi = rows[-1]
            tone = rng.uniform(.94,1.05) if leafy else 1.
            if rail:
                for j,scale in ((0,.87),(2,1.),(4,1.14)):
                    f.q(prev[j],row[j],row[j+1],prev[j+1],shade(color,scale))
            else:
                for j,scale in enumerate((.86,1.01,1.09,.98,.89)):
                    f.q(prev[j],row[j],row[j+1],prev[j+1],shade(color,tone*scale))
            # One collision sheet per section, including both open timber rails.
            collision.append((lo,pt(0,-.18),pt(0,h)))
            collision.append((lo,pt(0,h),hi))
        rows.append((row,pt(0,-.18),pt(0,h)))


def _gate(f, k, s, z, rng):
    back = k=='bgate'
    field = k=='fgate_o'
    sliding = k.endswith('2')
    timber = k.startswith('cgate_w') or field or back
    w = 1.98 if field else (.7 if back else 1.75)*s
    t = 1.08 if back else 1.19
    finish = rng.choice(OAK) if timber else ('427664' if sliding else 'e4dfcc')
    post = '795339' if timber else 'bbb49f'
    for side in (-1,1):
        x = side*w
        base = float(z(*f.at(x,0)[:2]))-f.h
        f.b(x,0,base+t*.5,.134,.14,t+.24,post)
        if sliding and side==1:
            continue
        # Open inward along the driveway edges. Sliding leaves park next to the fence.
        depth = 2*w if sliding else w-.04
        a = pi if sliding else side*.069+pi/2
        leaf = f.sub(x,.37 if sliding else 0,base,a)
        slope = float(z(*leaf.at(depth,0)[:2]))-leaf.h
        def band(x0,z0,x1,z1,width,color,offset=0):
            a0 = z0+slope*x0/depth
            a1 = z1+slope*x1/depth
            leaf.q((x0,offset,a0),(x1,offset,a1),(x1,offset,a1+width),(x0,offset,a0+width),color)
        band(0,.19,depth,.19,.095,finish)
        band(0,t-.17,depth,t-.17,.107,finish)
        if timber:
            band(0,.27,depth,t-.18,.067,shade(finish,.86),-.013)
        n = max(3,round(depth/(.325 if timber else .255)))
        for j in range(1,n+1):
            x = (depth-.057)*j/n
            u = slope*x/depth
            leaf.q((x-.047,.012,u+.13),(x+.047,.012,u+.13),
                   (x+.047,.012,u+t-.022),(x-.047,.012,u+t-.022),shade(finish,rng.uniform(.92,1.07)))
        leaf.b(depth-.084,0,t-.35+slope,.077,.096,.086,'4b4e47')


def _laundry(f, k, s, z, rng):
    white = k=='cloth_w'
    width = (9.55 if white else 11.68)*s
    n = max(3,round(width/rng.uniform(1.02,1.35)))
    rising = [float(z(*f.at(x,0)[:2]))-f.h for x in (-width/2,width/2)]
    for x,g in zip((-width/2,width/2),rising):
        f.b(x,0,g+1.008,.077,.077,2.22,'946f48')
    def at(u,drop=0):
        return (u-.5)*width,.09*drop*sin(31*u),2.01+rising[0]*(1-u)+rising[1]*u-.78*u*(1-u)-drop
    for i in range(n):
        a,b = i/n,(i+1)/n
        f.q(at(a),at(b),at(b,.019),at(a,.019),'795836')
        if rng.random()<.12 and i>0:
            continue
        drop = rng.uniform(.81,1.34) if white else rng.uniform(.48,1.2)
        color = rng.choice(('f0e8d4','f1ebde','e1dccd') if white else
                           ('d59b78','b67364','ead9aa','a6bfc2','628795','ddc981','ebe2c9','67978e'))
        lo,hi = a+.078/n,b-rng.uniform(.08,.32)/n
        mid = (lo+hi)*.5
        for x,y,tone in ((lo,mid,1.),(mid,hi,.92)):
            f.q(at(x),at(y),at(y,drop),at(x,drop),shade(color,tone))
        if rng.random()<.55:
            f.q(at(lo,drop),at(hi,drop),at(hi,drop+.049),at(lo,drop+.049),shade(color,.73))
        for u in (lo,hi):
            x,y,t = at(u)
            f.tri((x-.024,y+.016,t+.052),(x+.024,y+.016,t+.052),(x,y+.016,t-.067),'a2784c')

def _tuft(f,x,y,g,r,h,c,rng,flower=None):
    # A folded four-leaf rosette. The centre of the calyx meets the young leaves.
    a = rng.random()*tau
    tip = (x,y,g+h*.88)
    for j in range(4):
        t = a+j*pi/2
        u,v = r*cos(t),r*sin(t)
        end = (x+u,y+v,g+h*rng.uniform(.63,1.09))
        knee = (x+.62*u-.46*v,y+.62*v+.46*u,g+h*.55)
        f.tri((x,y,g),end,knee,shade(c,.89+j*.04))
        f.tri(knee,end,tip,shade(c,1.11))
    if flower:
        b = r*rng.uniform(.4,.64)
        for j in range(5):
            t = a+j*tau/5
            u,v = b*cos(t),b*sin(t)
            f.tri(tip,(x+u-v*.59,y+v+u*.59,tip[2]+b*.47),
                  (x+u+v*.59,y+v-u*.59,tip[2]+b*.83),shade(flower,1.-j*.035))


def _bed(f,k,s,z,rng,avoid,changes):
    def grade(x,y):
        return float(z(*f.at(x,y)[:2]))-f.h
    if k in ('hedge','bush'):
        r = (1.84 if k=='hedge' else .82)*s
        color = rng.choice(GREENS)
        for j in range(4):
            a = j*tau/3
            u,v = (.58*r*cos(a),.58*r*sin(a)) if j else (0,0)
            h = grade(u,v)
            peak = r*(.62 if j else .83)
            ring = [(u+.47*r*cos(i*tau/5),v+.47*r*sin(i*tau/5),h+peak*rng.uniform(.43,.67)) for i in range(5)]
            for i in range(5):
                f.tri((u,v,h+peak),ring[i-1],ring[i],shade(color,rng.uniform(.99,1.19)))
                f.tri((u,v,h-.24),ring[i],ring[i-1],shade(color,.82))
        return
    w,d,n,m = {'greens':(3.06,1.71,5,2),'herbs':(1.88,.59,4,1),'potrow':(2.18,.57,4,1),
               'flowerbed':(5.1,2.91,5,2),'blooms':(4.36,1.81,4,2)}[k]
    w,d = w*s,d*s
    # Neighbouring 4.2 m garden symbols repeat at a 3.3 m pitch before scaling.
    # Keep the centre, yaw and gutter. Small beds beside walls also fit their site.
    original = (w,d)
    for i in range(9):
        corners = [f.at(x*w*.5,y*d*.5)[:2] for x,y in ((1,1),(-1,1),(-1,-1),(1,-1))]
        if not len(avoid.query(sh.Polygon(corners),predicate='intersects')):
            break
        w *= .912
        d *= .912
    if original != (w,d):
        changes.append([k,f.x,f.y,*original,round(w,3),round(d,3)])
    raised = k in ('flowerbed','greens','herbs')
    if raised:
        edge = rng.choice(OAK) if k!='flowerbed' else rng.choice(('b5937b','c2b18f','bd8167'))
        border = f.sub(0,0,key='Timber' if k!='flowerbed' else 'Stone')
        base = [(x,y,grade(x,y)+.146) for x,y in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        border.q(*base,'826044')
        for j in range(4):
            a,b = base[j-1],base[j]
            border.q((*a[:2],a[2]-.33),(*b[:2],b[2]-.33),b,a,shade(edge,.81))
            border.q(a,b,(b[0]*.954,b[1]*.906,b[2]+.041),(a[0]*.954,a[1]*.906,a[2]+.041),edge)
    tone = rng.choice(GREENS)
    flower = rng.choice(PETALS) if k in ('blooms','flowerbed','potrow') else None
    tall = rng.uniform(.33,.62) if flower else rng.uniform(.23,.46)
    for j in range(n):
        for l in range(m):
            x = w*((j+.5)/n-.5)
            y = d*((l+.5)/m-.5)
            g = grade(x,y)
            if k=='potrow':
                f.rod((x,y,g-.04),(x,y,g+.32*s),.139*s,rng.choice(('ad6749','bf8056','b49974')),.229*s,5)
                g += .31*s
            elif raised:
                # Follow the two actual soil triangles, including on sloping yards.
                a,b = x/w+.5,y/d+.5
                g = ((1-max(a,b))*base[0][2]+max(a-b,0)*base[1][2]+
                     min(a,b)*base[2][2]+max(b-a,0)*base[3][2]-.021)
            else:
                g -= .04
            r = min(w/n,d/m)*rng.uniform(.46,.66)
            _tuft(f,x,y,g,r,tall*s*rng.uniform(.9,1.23),shade(tone,rng.uniform(.94,1.12)),
                  rng,rng.choice(flower) if flower else None)


def _crops(poly,flower,z,rng,avoid):
    # Follow the long axis of each mapped field. Clip separately on each bank.
    safe = poly.buffer(-.67)
    for j in avoid.query(safe,predicate='intersects'):
        safe = safe.difference(avoid.geometries[j].buffer(.63))
    if safe.is_empty:
        return 0
    corners = list(poly.minimum_rotated_rectangle.exterior.coords)
    (x,y),(u,v) = max(zip(corners,corners[1:]),key=lambda pair:dist(*pair))
    a = atan2(v-y,u-x)
    vx,vy = cos(a),sin(a)
    long = dist((x,y),(u,v))
    short = poly.minimum_rotated_rectangle.area/long
    cx,cy = poly.minimum_rotated_rectangle.centroid.coords[0]
    palette = rng.choice(PETALS)
    green = rng.choice(GREENS)
    f = Frame(key='Vegetation')
    hits = 0
    count = max(1,round(short/(1.51 if flower else 1.65)))
    for i in range(count):
        k = short*((i+.5)/count-.5)
        x,y = cx-k*vy,cy+k*vx
        cut = sh.LineString(((x-long*vx,y-long*vy),(x+long*vx,y+long*vy))).intersection(safe)
        for span in sh.get_parts(cut):
            if span.length < .68 or span.geom_type!='LineString':
                continue
            hits += 1
            prev = None
            c = shade(green,rng.uniform(.91,1.12))
            for u,v in _path(list(span.coords),4.55):
                g = float(z(u,v))
                h = rng.uniform(.36,.56) if flower else rng.uniform(.26,.41)
                def pt(r,t):
                    return u-r*vy,v+r*vx,g+t
                row = [pt(-.59,-.083),pt(-.29,h),pt(.29,h*.96),pt(.59,-.083)]
                if prev:
                    for j in range(3):
                        tone = shade(rng.choice(palette) if flower and j==1 else c,rng.uniform(.92,1.11))
                        f.q(prev[j],row[j],row[j+1],prev[j+1],tone)
                    # Break up the crown with small folded blades.
                    f.tri(prev[1],row[1],pt(-.46,h+.124),shade(c,1.13))
                prev = row
    return hits


def _service(path,k,topo,avoid,towers):
    z = topo.z
    f = Frame(key='Iron')
    coords = list(path.coords)
    if k in ('brook','swale','canal','xbd'):
        # Follow the exposed surface at both banks. Road crossings are culverted.
        width = {'brook':.83,'canal':1.09,'swale':.46,'xbd':.09}[k]
        edge,base = {'brook':('81945d','659792'),'swale':('819456','6b7845'),
                     'canal':('b3a789','679797'),'xbd':('c9c1a9','d6c7a9')}[k]
        f = Frame(key='Stone')
        pieces = [path]
        if k!='xbd':
            for i in avoid.query(path,predicate='dwithin',distance=width+.03):
                mask = avoid.geometries[i].buffer(width+.03)
                pieces = [g for part in pieces for g in sh.get_parts(part.difference(mask))
                          if g.geom_type=='LineString' and g.length>.18]
        for part in pieces:
            pts = _path(list(part.simplify(.045).coords),1.58)
            prev = None
            for i,(x,y) in enumerate(pts):
                u,v = pts[max(0,i-1)]
                a,b = pts[min(i+1,len(pts)-1)]
                angle = atan2(b-v,a-u)
                def bank(r,h):
                    X,Y = x-r*width*sin(angle),y+r*width*cos(angle)
                    return X,Y,z(X,Y)+h
                row = ([bank(-1,.035),bank(1,.035)] if k=='xbd' else
                       [bank(-1,.068),bank(-.74,.038),bank(.74,.038),bank(1,.068)])
                if prev:
                    for j in range(len(row)-1):
                        f.q(prev[j],row[j],row[j+1],prev[j+1],base if j==1 else edge)
                prev = row
        return
    if k=='moorl':
        (x,y),(u,v) = coords
        a = topo.water(x,y)+.49
        b = max(z(u,v),topo.water(u,v)+.35)+.42
        m = ((x+u)/2,(y+v)/2,(a+b)/2-.17)
        f.rod((x,y,a),m,.026,'a5895f',n=5)
        f.rod(m,(u,v,b),.026,'a5895f',n=5)
        return
    if k=='hv':
        # A shared mast at the substation. Stay above both ridges and road cuttings.
        coords = [p for p in coords if not len(avoid.query(sh.Point(p),predicate='dwithin',distance=1.45))]
        if len(coords)<2:
            raise ValueError('Transmission line lacks clear supports')
        for x,y in coords:
            if (x,y) in towers:
                continue
            towers.add((x,y))
            g = z(x,y)
            mast = f.sub(x,y,g)
            mast.rod((0,0,-.43),(0,0,21),.51,'778583',.193,n=6)
            mast.b(0,0,.27,1.52,1.52,.82,'a09e91')
            for j in range(3):
                h = 20-j*1.56
                side = 1 if j!=1 else -1
                mast.b(1.46*side,0,h,3.1,.23,.21,'657576')
                mast.rod((2.8*side,0,h),(2.8*side,0,h-.58),.14,'576455',n=4)
        for (x,y),(u,v) in zip(coords,coords[1:]):
            g,t = z(x,y),z(u,v)
            for j in range(3):
                prev = None
                for i in range(13):
                    a = i/12
                    X,Y = x+(u-x)*a,y+(v-y)*a
                    point = (X+(2.8 if j!=1 else -2.8),Y,
                             max(g+(t-g)*a+19.43-15*a*(1-a),z(X,Y)+14)-j*1.56)
                    if prev:
                        f.rod(prev,point,.038,'535c5b',n=3)
                    prev = point
        return
    if k=='upipe':
        pts = _path(coords,5.6)
        prev = None
        for x,y in pts:
            g = z(x,y)
            h = max(g+.83,topo.water(x,y)+.72 if topo.wet.covers(sh.Point(x,y)) else g+.83)
            f.b(x,y,(g+h)/2-.18,.39,.56,h-g+.24,'9c9988')
            if prev:
                f.rod(prev,(x,y,h),.24,'71888a',n=7)
            prev = (x,y,h)
        return
    pts = _path(coords,3.07 if k!='string' else 7)
    prev = None
    for i,(x,y) in enumerate(pts):
        g = z(x,y)
        if k=='scaffold':
            f.rod((x,y,g-.13),(x,y,g+5.2),.055,'747c77',n=4)
        elif k=='string':
            f.b(x,y,g+.57,.052,.052,1.38,'987550')
        else:
            f.b(x,y,g+.95,.092,.095,2.19,'5e6e6c')
        if prev:
            u,v,b = prev
            if k=='scaffold':
                for h in (.31,2.57,4.79):
                    f.rod((u,v,b+h),(x,y,g+h),.048,'7a847f',n=4)
                f.rod((u,v,b+.3),(x,y,g+2.57),.038,'808681',n=3)
                f.rod((x,y,g+2.57),(u,v,b+4.79),.038,'808681',n=3)
            elif k=='string':
                f.rod((u,v,b+1.19),(x,y,g+1.19),.018,'bb8843',n=4)
            else:
                f.q((u,v,b-.18),(x,y,g-.18),(x,y,g+1.85),(u,v,b+1.85),
                    '658683' if i%3 else '708e88')
                f.q((u,v,b+1.85),(x,y,g+1.85),(x,y,g+1.99),(u,v,b+1.99),'e4d6b7')
        prev = x,y,g


def build(D, topo):
    z = topo.z
    from fence_grade import Batch
    fences=Batch(D,topo)
    rng = Random(74023)
    counts, lines, changes = Counter(), Counter(), []
    extent = sh.box(*getattr(topo,'bounds',(7692,6060,9822,8202)))
    avoid = sh.STRtree([sh.geometry.shape(r['geometry']) for layer in ('路面','房子')
                        for r in _rows(D,layer)])
    clipped = []
    towers = set()
    for r in _rows(D,'线状物'):
        p = r['properties']
        if p['kind'] in LINES or p['kind'] in SERVICES:
            coords = r['geometry']['coordinates']
            line = sh.LineString(coords)
            spans = [coords]
            if not extent.covers(line):
                spans = [list(g.coords) for g in sh.get_parts(line.intersection(extent)) if g.length>.01]
                if p['kind'] in LINES:
                    clipped.append([p['kind'],coords,spans])
            for part in spans:
                if p['kind'] in LINES:
                    if not fences.add(sh.LineString(part),p):
                        _boundary(part,p,z,rng)
                else:
                    _service(sh.LineString(part),p['kind'],topo,avoid,towers)
            lines[p['kind']] += 1
    fences.build()
    for r in _rows(D,'小物件'):
        p = r['properties']
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = r['geometry']['coordinates']
        s = p['scale']
        frame = Frame(x,y,float(z(x,y)),p['angle'],'Shrubs')
        if 'gate' in k:
            _gate(frame.sub(0,0,key='Timber' if k.startswith('cgate_w') or k in ('bgate','fgate_o') else 'Iron'),
                  k,s,z,rng)
        elif k.startswith('cloth'):
            _laundry(frame.sub(0,0,key='Props'),k,s,z,rng)
        else:
            _bed(frame,k,s,z,rng,avoid,changes)
        counts[k] += 1
    fields, rows = Counter(), Counter()
    for r in _rows(D,'地块'):
        k = r['properties']['kind']
        if k in ('veg','flower'):
            rows[k] += _crops(sh.geometry.shape(r['geometry']),k=='flower',z,rng,avoid)
            fields[k] += 1
    return dict(objects=dict(counts), lines=dict(lines), fields=dict(fields), rows=dict(rows), fitted=changes, clipped=clipped)
