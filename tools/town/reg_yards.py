"""Regional exterior gardens. Survey coordinates are metres, local z is up."""
from collections import Counter
from math import atan2, ceil, cos, dist, floor, pi, sin, tau
from random import Random

import shapely as sh
import _reg_garden_cities as cities
from mesh import Frame, shade
from yards import _bed, _boundary, _path, _rows, _service, _tuft
from coast_yards import _frond, _gate, _grass, _wash
from oasis_yards import _waterway

KINDS = set('greens flowerbed blooms bush potrow herbs bgate cgate_w1 cgate_w2 '
            'cgate_g1 cgate_g2 cgate_i1 cgate_i2 fgate fgate_o cloth cloth_w tuft '
            'fern shrub hedge reeds roundbed lily linen reed glasswort sr_court sr_courtr'.split())
LINES = set('fence hedge lowwall mudwall whitewall wall2 stonewall brook tea swale notch '
            'canal drain ditch hv xbd scaffold hoard upipe pipe rope string'.split())
GARDEN_TOWNS = cities.CITIES + ('樱花小镇','灯河港')
FIELDS = set('paddy paddyw paddyg copra veg vegbed flower herb moss mossbed reedbed '
             'wheat bean vine teab longgrass pasture meadow raked'.split())
FLOWERS = ('ed7253','f6bc45','f89a82','faf1cb','e0606f')
GRASS = ('729d4a','86a853','6d994b','91b348','789d45')
PAVED = set('pkwalk walk parking deck pier platform gravelc asphalt plaza plaza_d quay '
            'boardwalk court court_d step stall_k stall_s stall_a stall_g stall_b'.split())


def _read(D,k):
    for r in _rows(D,k):
        g = sh.geometry.shape(r['geometry'])
        yield r['properties'],g if g.is_valid else g.buffer(0)


def _blossom(f,point,r,color,phase):
    x,y,z = point
    for i in range(5):
        a = phase+tau*i/5
        u,v = r*cos(a),r*sin(a)
        f.q((x,y,z),(x+.59*u+.39*v,y+.59*v-.39*u,z+.19*r),
            (x+u,y+v,z+.52*r),(x+.59*u-.39*v,y+.59*v+.39*u,z+.19*r),color)
    f.tri((x-.248*r,y-.16*r,z+.097*r),(x+.257*r,y-.16*r,z+.097*r),
          (x,y+.29*r,z+.226*r),'ffd34f')


def _island_hedge(line,z,avoid,flowering,rng):
    # Draw a continuous leaf mass. End sections taper towards a tuft rather than
    # exposing a flat vertical cap. Each crown rolls along its own small arc.
    from mesh import collision
    f = Frame(key='Shrubs')
    length = line.length
    count = max(2,ceil(length/.637))
    lip = min(.322,length*.247)
    sample = [0.,.42*lip,lip]
    sample.extend(lip+(length-2*lip)*i/count for i in range(1,count))
    sample.extend([length-lip,length-.42*lip,length])
    base = rng.choice(('4d7f45','5d8948','537f4b','619043','528655'))
    flowers = rng.choice(FLOWERS)
    phase = rng.uniform(0,tau)
    prev = None
    for i,d in enumerate(sample):
        x,y = line.interpolate(d).coords[0]
        a,b = line.interpolate(max(0,d-.236)).coords[0]
        u,v = line.interpolate(min(length,d+.236)).coords[0]
        t = atan2(v-b,u-a)
        g = z(x,y)
        end = min(i,len(sample)-1-i)
        scale = .229 if end==0 else .788 if end==1 else 1.
        w = rng.uniform(.272,.323)*scale
        h = (.998 if flowering else 1.093)+.081*sin(d*2.138+phase)+rng.uniform(-.053,.061)
        h -= .311 if end==0 else .094 if end==1 else 0
        lean = rng.uniform(-.049,.049)
        def point(r,e):
            q = w*r+lean*e
            return x-sin(t)*q,y+cos(t)*q,g+e
        row = [point(-.63,-.22),point(-.944,.31*h),point(-1,.714*h),
               point(-.678,.921*h),point(.043,h),point(.713,.899*h),
               point(.997,.643*h),point(.87,.197*h),point(.58,-.22)]
        if prev:
            tone = rng.uniform(.956,1.049)
            for j,s in enumerate((.702,.833,1.004,1.165,1.128,.963,.813,.71)):
                f.q(prev[j],row[j],row[j+1],prev[j+1],shade(base,tone*s))
            collision.extend(((lo,point(0,-.23),point(0,h)),(lo,point(0,h),hi)))
        if not end:
            for j in range(1,8):
                f.tri(row[0],row[j],row[j+1],shade(base,.91))
        prev,lo,hi = row,point(0,-.23),point(0,h)
        if not end or len(avoid.query(sh.Point(x,y),predicate='dwithin',distance=.339)):
            continue
        side = rng.choice((-1,1))
        for j in range(2 if rng.random()<.62 else 1):
            r = rng.uniform(.42,.78)*side
            root = point(r,h*(1-.31*abs(r))-.07)
            crown = f.sub(*root,t+side*pi*.5)
            for k in (-1,0,1):
                q = rng.uniform(.108,.178)
                tip = (q,k*.089,.182+.047*(k==0))
                crown.tri((0,0,0),(.58*q,k*.068-.043,.147),tip,shade(base,1.25))
                crown.tri((0,0,0),tip,(.6*q,k*.068+.04,.132),shade(base,1.072))
            if flowering and rng.random()<.556:
                _blossom(crown,(.126,0,.206),rng.uniform(.071,.114),flowers,rng.random()*tau)
            side = -side


def _slope(line,z,span):
    pts = _path(list(line.coords),span)
    result = [pts[0]]
    def add(a,b,depth):
        m = (a[0]+b[0])*.5,(a[1]+b[1])*.5
        if depth and abs(z(*m)-(z(*a)+z(*b))*.5)>.14:
            add(a,m,depth-1)
            add(m,b,depth-1)
        elif dist(result[-1],b)>.005:
            result.append(b)
    for a,b in zip(pts,pts[1:]):
        add(a,b,3)
    return result


def _lines(D,topo,avoid,roads,lanes,stats):
    z = topo.z
    extent = sh.box(*topo.bounds)
    towers = set()
    openings = []
    if D.name in ('旧城区','云端城市'):
        openings.append(__import__('entrance_steps').yard_clearance(D))
    if D.name=='雪山村庄':
        # The survey carries several short fence runs across the foot of
        # the snow gallery. Open only the route to the nearest walk.
        walks=[g for p,g in topo.paves if p['material']=='人行道石板']
        tree=sh.STRtree(walks)
        for p,house in topo._rows('房子'):
            if p['kind']!='chalet' or not p.get('door'):continue
            pt=sh.Point(p['door'])
            link=sh.shortest_line(pt,walks[tree.nearest(pt)])
            if link.length<5.:openings.append(link.buffer(.89))
    gaps=sh.STRtree(openings)
    counts = Counter()
    for i,(p,line) in enumerate(_read(D,'线状物')):
        k = p['kind']
        if k not in LINES:
            continue
        rng = Random(740023+i*997)
        parts = [line]
        if not extent.covers(line):
            parts = [g for g in sh.get_parts(line.intersection(extent))
                     if g.geom_type=='LineString' and g.length>.012]
            stats['clipped'].append([k,line.coords[0],line.coords[-1],
                                     [(a.coords[0],a.coords[-1]) for a in parts]])
        if (k=='fence' or k=='whitewall' and D.name=='云端城市') and openings:
            nearby=gaps.query(line,predicate='intersects')
            if len(nearby):
                cut=sh.union_all([openings[i] for i in nearby])
                parts=[g for seg in parts for g in sh.get_parts(seg.difference(cut))
                       if g.geom_type=='LineString' and g.length>.15]
                stats['clipped'].append([k,line.coords[0],line.coords[-1],
                                         [(a.coords[0],a.coords[-1]) for a in parts]])
        for g in parts:
            if D.name=='白鹤城' and p.get('name')=='护城河的拦水石':
                import crane_moat
                crane_moat.sill(g,p,topo)
            elif D.name=='鹿鸣原' and k in ('fence','whitewall') and g.centroid.x<26900:
                __import__('_reg_antler').woven(g,z)
            elif k in ('hedge','fence','lowwall'):
                points = _slope(g,z,3.54 if D.name in GARDEN_TOWNS else 2.93 if k=='fence' else 2.18)
                if len(points)<2:
                    continue
                if k=='hedge' and D.name in ('热带岛屿','椰影岛'):
                    flowering = bool(len(lanes.query(g,predicate='dwithin',distance=17)))
                    stats['flowering'] += int(flowering)
                    _island_hedge(g,z,avoid,flowering,rng)
                else:
                    _boundary(points,p,z,rng)
                    if k=='fence' and D.name=='雪山村庄':
                        _snow_cap(points,z)
            elif k in ('ditch','notch','drain','canal'):
                _waterway(g,'ditch' if k=='drain' else k,z,roads)
            elif k=='brook':
                for part in sh.get_parts(g.difference(topo.wet)):
                    if part.length>.49:
                        _service(part,k,topo,roads,towers)
            elif k=='pipe':
                _service(g,'upipe',topo,roads,towers)
            elif k in ('hv','swale','upipe','hoard','scaffold','string','xbd'):
                _service(g,k,topo,roads,towers)
            else:
                from reg_yard_lines import special
                special(D,g,p,topo,roads,rng)
        counts[k] += 1
    stats.update(lines=dict(counts),towers=len(towers))


def _flowerbed(f,s,rng):
    r = 1.86*s
    f.rod((0,0,-.28),(0,0,.209),r*.92,'b78561',r,12)
    f.rod((0,0,.205),(0,0,.248),r*.874,'75533e',n=12)
    color = rng.choice(FLOWERS)
    for i in range(9):
        a = i*2.4
        d = .675*r*(i/9)**.5
        _tuft(f,d*cos(a),d*sin(a),.228,.279*r,.44-.2*i/9,rng.choice(GRASS),rng,color)


def _plants(f,k,s,topo,avoid,rng):
    if k=='roundbed':
        _flowerbed(f,s,rng)
    elif k=='fern':
        _frond(f,s,rng)
    elif k=='tuft':
        _grass(f,.5*s,.33*s,'86a452',rng)
    elif k=='lily':
        for i in range(6):
            r = rng.uniform(.116,.243)*s
            x,y,_ = f.at(.097*i*cos(i*2.4),.097*i*sin(i*2.4))
            h = topo.water(x,y)+.041 if sh.intersects_xy(topo.wet,x,y) else topo.z(x,y)+.038
            leaf = Frame(x,y,h,i*2.399,'Vegetation')
            for j in range(7):
                a,b = tau*j/8,tau*(j+1)/8
                leaf.tri((0,0,0),(r*cos(a),r*sin(a),.021),(r*cos(b),r*sin(b),.021),'558858')
            if not i:
                _blossom(leaf,(0,0,.039),.109,'fac4cb',0)
    else:
        salt = k=='glasswort'
        for i in range(8 if salt else 17):
            d = (.077 if salt else .28)*s*i**.5
            x,y,_ = f.at(d*cos(i*2.4),d*sin(i*2.4))
            if i and len(avoid.query(sh.Point(x,y),predicate='dwithin',distance=.285)):
                continue
            grass = Frame(x,y,topo.z(x,y),rng.random()*tau,'Vegetation')
            if salt:
                _grass(grass,s*rng.uniform(.243,.41),.16*s,rng.choice(('b85f58','cd7751','8b9c4d')),rng)
            else:
                _grass(grass,s*rng.uniform(.68,1.66),.312*s,rng.choice(GRASS),rng,i%4==2)


def _low_bush(f,s,z,roads,rng,large,dry):
    # Irregular joined crowns fit the street-facing edge of each individual planting.
    span = (1.721 if large else .768)*s
    neighbors = roads.query(sh.Point(f.x,f.y),predicate='dwithin',distance=span*1.11)
    color = rng.choice(('909950','849056','91a062') if dry else ('6d994f','639644','517e46','658749'))
    for j in range(5):
        t = j*pi*.5
        x,y = (.568*span*cos(t),.568*span*sin(t)) if j else (0,0)
        radius = span*(.49 if j else .691)
        if len(neighbors):
            center = sh.Point(*f.at(x,y)[:2])
            radius = min(radius,min(roads.geometries[i].distance(center) for i in neighbors)-.021)
            if radius<.127:
                continue
        g = z(*f.at(x,y)[:2])-f.h
        h = span*(rng.uniform(.449,.567) if j else .705)
        ring = [(x+cos(t+i*tau/6)*radius,y+sin(t+i*tau/6)*radius,g+.483*h) for i in range(6)]
        crown = [(x+cos(t+i*tau/6)*radius*.677,y+sin(t+i*tau/6)*radius*.677,
                  g+h*rng.uniform(.748,.947)) for i in range(6)]
        for i in range(6):
            f.tri((x,y,g-.219),ring[i],ring[i-1],shade(color,.791))
            f.q(ring[i-1],ring[i],crown[i],crown[i-1],shade(color,.965+.044*(i%2)))
            f.tri(crown[i-1],crown[i],(x,y,g+h),shade(color,1.108))


def _snow_cap(coords,z):
    snow = Frame(key='Stone')
    prev = None
    for i,(x,y) in enumerate(coords):
        a,b = coords[max(i-1,0)]
        u,v = coords[min(i+1,len(coords)-1)]
        angle = atan2(v-b,u-a)
        g = z(x,y)
        row = [(x-.072*sin(angle),y+.072*cos(angle),g+.951),(x,y,g+1.029),
               (x+.072*sin(angle),y-.072*cos(angle),g+.955)]
        if prev:
            snow.q(prev[0],row[0],row[1],prev[1],'c8d7e4')
            snow.q(prev[1],row[1],row[2],prev[2],'f3f6fa')
        prev = row


def _objects(D,topo,avoid,stats,hard):
    z = topo.z
    counts = Counter()
    reserved = __import__('entrance_steps').yard_clearance(D) if D.name in ('旧城区','云端城市') else None
    for i,r in enumerate(_rows(D,'小物件')):
        p = r['properties']
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = r['geometry']['coordinates']
        if reserved is not None and 'gate' in k and reserved.distance(sh.Point(x,y))<1.8:
            stats['fitted'].append([k,x,y,'stairwell'])
            continue
        rng = Random(7411+i*257)
        s = p.get('scale',1.)
        f = Frame(x,y,z(x,y),p.get('angle',0),'Shrubs')
        if 'gate' in k:
            timber = k.startswith(('bgate','fgate','cgate_w'))
            paint = '795b40' if timber else '435558' if k.startswith('cgate_i') else '57875d'
            if k in ('fgate','fgate_o'):
                k2,s = 'cgate_w1',s*1.193
            else:
                k2 = k
            _gate(f.sub(0,0,key='Timber' if timber else 'Iron'),k2,s,z,rng,paint)
        elif k in ('cloth','cloth_w','linen'):
            _wash(f.sub(0,0,key='Props'),'cloth_w' if k=='linen' else k,
                  .563*s if k=='linen' else s,z,rng,avoid,stats['fitted'])
        elif k in ('sr_court','sr_courtr'):
            cities.rear_shop(f.sub(0,0,key='Timber'),k,s,z,rng)
        elif D.name in GARDEN_TOWNS and k=='hedge':
            cities.hedge_plant(f,s,rng)
        elif k in ('shrub','bush','hedge'):
            _low_bush(f,s,z,hard,rng,k=='hedge',D.name in ('盐湾','红岩村','风草村','风沙驿'))
        elif k in ('roundbed','tuft','fern','lily','reed','reeds','glasswort'):
            _plants(f,k,s,topo,avoid,rng)
        else:
            _bed(f,k,s,z,rng,avoid,stats['fitted'])
        counts[k] += 1
    stats['objects'] = dict(counts)

def _field_rows(poly,pitch):
    if poly.is_empty:return
    corners = list(poly.minimum_rotated_rectangle.exterior.coords)
    (x,y),(u,v) = max(zip(corners,corners[1:]),key=lambda ab:dist(*ab))
    length = dist((x,y),(u,v))
    width = poly.minimum_rotated_rectangle.area/length
    n = max(1,round(width/pitch))
    dx,dy = (u-x)/length,(v-y)/length
    cx,cy = poly.minimum_rotated_rectangle.centroid.coords[0]
    for i in range(n):
        off = ((i+.5)/n-.5)*width
        x,y = cx-dy*off,cy+dx*off
        line = sh.LineString(((x-dx*length,y-dy*length),(x+dx*length,y+dy*length)))
        for strip in sh.get_parts(line.intersection(poly)):
            if strip.geom_type=='LineString' and strip.length>.31:
                a,b = strip.coords[0],strip.coords[-1]
                yield Frame(*a,0,atan2(b[1]-a[1],b[0]-a[0]),'Vegetation'),dist(a,b)


def _paddy(poly,k,z,rng):
    # Water is a thin skin fitted to the unmodified land; the paddy bund encloses it.
    f = Frame(key='Stone')
    flooded = k=='paddyw'
    young = k=='paddyg'
    tint = '7db3a2' if flooded else '6e9d55' if young else 'bba955'
    for edge in sh.get_parts(poly.boundary):
        ps = _path(list(edge.simplify(.061).coords),1.32)
        prev = None
        for i,(x,y) in enumerate(ps):
            a,b = ps[(i-1)%(len(ps)-1)]
            u,v = ps[(i+1)%(len(ps)-1)]
            t = atan2(v-b,u-a)
            g = z(x,y)
            row = [(x-.226*sin(t),y+.226*cos(t),g-.061),(x,y,g+.187),
                   (x+.226*sin(t),y-.226*cos(t),g-.05)]
            if prev:
                f.q(prev[0],row[0],row[1],prev[1],'a49659')
                f.q(prev[1],row[1],row[2],prev[2],'818c47')
            prev = row
    pitch = .949 if flooded else .774
    crop = poly.buffer(-.255)
    if crop.is_empty:
        return 0
    total = 0
    for f,length in _field_rows(crop,pitch):
        n = max(1,round(length/(1.18 if flooded else .839)))
        color = rng.choice(('83ab45','779d3b','76a149') if young else
                           ('8eb957','9dbc4f') if flooded else ('ceb746','daba4b','bfa342'))
        prev = None
        for i in range(n+1):
            x = i*length/n
            g = z(*f.at(x,0)[:2])
            def at(y):
                return (x,y,z(*f.at(x,y)[:2])+.053)
            row = [at(-pitch*.484),at(pitch*.484)]
            if prev:
                f.q(prev[0],row[0],row[1],prev[1],tint)
                a = (i-.5)*length/n
                gh = (prev[0][2]+row[1][2])*.5-.033
                h = rng.uniform(.165,.26) if flooded else rng.uniform(.36,.559) if young else rng.uniform(.52,.716)
                for j in (-1,0,1):
                    u = a+.225*j
                    f.tri((u-.071,.026*j,gh),(u+.098,.126*j,gh+h),(u+.069,-.047*j,gh),color)
                    f.tri((u,-.088,gh),(u+.098,.126*j,gh+h),(u+.021,.092,gh),shade(color,.87))
                if not (flooded or young):
                    f.q((a+.071,0,gh+h*.91),(a+.113,0,gh+h+.04),
                        (a+.285,.034,gh+h-.035),(a+.272,.034,gh+h-.097),'edd264')
                total += 1
            prev = row
    return total


def _copra(poly,z,rng):
    n = 0
    for f,length in _field_rows(poly.buffer(-.42),1.35):
        for i in range(floor(length/2.13)):
            x = (i+.5)*2.13
            g = z(*f.at(x,0)[:2])
            f.b(x,0,g+.089,1.89,.889,.241,rng.choice(('a97142','ae8253')))
            for j in range(12):
                u,v = x+(j%6-2.5)*.273,(j//6-.5)*.392
                # Ivory copra inside a curved brown half-shell.
                r = rng.uniform(.08,.114)
                for k in (-1,1):
                    f.tri((u-r,v,g+.241),(u+r,v,g+.241),(u,v+k*r,g+.285),'fff0c7')
                    f.tri((u-r,v,g+.241),(u,v+k*r,g+.285),(u,v,g+.201),'915431')
                    f.tri((u+r,v,g+.241),(u,v+k*r,g+.285),(u,v,g+.201),'995c38')
            n += 1
    return n


def _verge(lanes,z,avoid,rng,forest):
    n = 0
    for line,width in lanes:
        for i in range(ceil(line.length/.554)):
            d = i*.554
            if sin(.171*d)+cos(.077*d)<-.42:
                continue
            x,y = line.interpolate(d).coords[0]
            u,v = line.interpolate(d+.161).coords[0]
            a = atan2(v-y,u-x)+pi*.5
            for side in (-1,1):
                r = side*(width*.5+rng.uniform(.41,4.61 if forest else 2.23))
                X,Y = x+r*cos(a),y+r*sin(a)
                if len(avoid.query(sh.Point(X,Y),predicate='dwithin',distance=.445 if forest else .239)):
                    continue
                f = Frame(X,Y,z(X,Y),rng.uniform(0,tau),'Vegetation')
                if forest and rng.random()<.364:
                    _frond(f,.641,rng)
                else:
                    _grass(f,rng.uniform(.132,.313),.178,rng.choice(GRASS),rng)
                n += 1
    return n


def build(D,topo):
    roads = [g for p,g in _read(D,'路面')]
    houses = [g for p,g in _read(D,'房子')]
    plots = list(_read(D,'地块'))
    pavement = [g for p,g in plots if p['kind'] in PAVED or p['kind'].startswith('dv')]
    hard = sh.STRtree(roads+houses)
    avoid = sh.STRtree(roads+houses+pavement)
    lanes = [(g,p['width']) for p,g in _read(D,'道路') if p.get('name','').startswith(
             {'热带岛屿':('椰子巷','贝风巷'),'旧城区':('城墙根',),'森林小镇':('年轮大街','蜂蜜街','木匠街')}.get(D.name,()))]
    stats = dict(fitted=[],clipped=[],flowering=0)
    _lines(D,topo,avoid,hard,sh.STRtree([g for g,w in lanes]),stats)
    _objects(D,topo,avoid,stats,hard)
    stats['verge'] = _verge(lanes,topo.z,avoid,Random(740012),D.name=='森林小镇')
    counts,planted = Counter(), Counter()
    for i,(p,poly) in enumerate(plots):
        k = p['kind']
        if D.name=='千层湾' and k.startswith('paddy'):continue
        if D.name=='雪笠村' and k.startswith('paddy'):
            counts[k]+=1
            continue
        if k not in FIELDS:
            continue
        rng = Random(71123+i*1193)
        counts[k] += 1
        # Surveyed drying racks and apothecary beds sit *inside* paved courts.
        mask = hard if k in ('copra','herb','raked') or (k=='moss' and D.name in GARDEN_TOWNS) else avoid
        for j in mask.query(poly,predicate='intersects'):
            poly = poly.difference(mask.geometries[j].buffer(.212))
        for part in sh.get_parts(poly):
            if part.geom_type!='Polygon' or part.area<.52:
                continue
            if k=='raked':
                planted[k] += cities.raked(part,topo.z,'SandRoad' if D.name=='鹿鸣原' else 'Stone')
            elif D.name=='樱花小镇' and k=='flower':
                from _reg_blossoms import flower_farm
                planted[k] += flower_farm(part,topo.z,rng)
            elif D.name in GARDEN_TOWNS and k in ('veg','paddy','paddyg','paddyw','wheat'):
                planted[k] += cities.trellises(part,k,topo.z,rng)
            elif k.startswith('paddy'):
                planted[k] += _paddy(part,k,topo.z,rng)
            elif k=='copra':
                planted[k] += _copra(part,topo.z,rng)
            else:
                from reg_yard_fields import field
                planted[k] += field(D,part,k,topo.z,rng)
    if D.name=='旧城区':
        from reg_yard_fields import monastery
        stats['monastery_herb_beds'] = monastery(D,topo.z)
    if D.name=='樱花小镇':
        from _reg_blossoms import details
        stats.update(details(D,topo))
    if D.name=='白鹤城':
        stats['moat_grass'] = cities.moat_grasses(plots,topo,avoid)
    if D.name=='千层湾':stats['terraces']=__import__('_reg_sheaves').terrace(topo)
    if D.name=='雪笠村':stats['terraces']=__import__('_reg_kasa').terrace(topo)
    stats.update(fields=dict(counts),planted=dict(planted))
    return stats
