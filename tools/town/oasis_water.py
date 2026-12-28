"""Oasis waterworks. Heights and outlines in 街上的造型 are local map metres."""
from collections import Counter
from math import cos, sin, pi, tau, atan2, hypot, ceil
from random import Random
import json

import numpy as np
import shapely as sh
from shapely.geometry import shape

from mesh import Frame, shade

KINDS = {'well', 'qanat', 'sluice', 'trough', 'pumpwell'}
STONE, CAP, SHALE = 'caa171', 'dfbf91', '96755a'
WOOD, BLACK, COPPER = '775034', '413d35', 'ad7347'
CLEAR, DEEP = '6cbbb6', '347f83'


def _read(place, file):
    return json.loads((place / '地图' / file).read_bytes())


def _features(place, name):
    for item in _read(place, name+'.geojson')['features']:
        yield item['properties'], shape(item['geometry'])


def _grade_grove(place, topo):
    """Blend the mapped brook into the flat lake, without the six-metre
    DEM's alternating high/low cells at the date orchard's irrigation beds."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    x0,y0 = topo.bounds[:2]
    sl = np.s_[7308-y0:7500-y0,13820-x0:14155-x0]
    y,x = np.mgrid[sl]
    x,y = x+x0,y+y0
    box = sh.box(x.min(),y.min(),x.max(),y.max())
    creek = next(g for p,g in _features(place,'地块') if p['kind']=='water' and g.intersects(box))
    lake = next(g for p,g in _features(place,'水面') if p['kind']=='lake')
    creek_mask = sh.contains_xy(creek,x,y)
    lake_mask = sh.contains_xy(lake,x,y)
    to_creek = distance_transform_edt(~creek_mask)
    to_lake = distance_transform_edt(~lake_mask)
    banks = np.minimum(to_creek,to_lake)
    # Preserve both buildings' foundations and every travelled surface.
    def distance(rows):
        mask = np.zeros(x.shape,bool)
        for p,g in rows:
            if g.intersects(box):
                sh.prepare(g)
                mask |= sh.contains_xy(g,x,y)
        return distance_transform_edt(~mask)
    houses = distance(_features(place,'房子'))
    paved = distance(topo.paves)
    weight = topo._fade(to_creek,17.,46.)*topo._fade(x,14047,14104)
    weight *= (1-topo._fade(x,13839,13895))*(1-topo._fade(houses,1.,12.))
    # The lake's measured level is authoritative. Follow the outlet downhill
    # to the next undisturbed reach rather than sampling the steep sides.
    stage = np.interp(x,[13840,13896,13925,13970,14019],
                      [80.8,81.65,83.91,84.48,float(topo._water[sl][lake_mask].mean())])
    broad = gaussian_filter(topo._bed[sl],10.)
    floodplain = np.maximum(broad,stage+.26)
    shoulder = stage+.22
    grade = floodplain+(shoulder-floodplain)*topo._fade(banks,1.8,8.)
    grade -= .79*topo._fade(banks,.15,2.)
    # The road is a bridge where the channel crosses it. Preserve its top
    # and the footings, cutting only the ground below the span.
    weight *= 1-topo._fade(to_lake,1.5,6.)
    # Blend from the nearest measured road edge, not from the uncorrected
    # valley on the next cell, which would keep the cliff by the bridge.
    near = distance_transform_edt(paved>0,return_distances=False,return_indices=True)
    verge = gaussian_filter(topo._road[sl][tuple(near)],1.5)-.11
    verge = np.where(paved<=1.45,np.minimum(verge,topo._road[sl]-.11),verge)
    rise = topo._fade(paved,.6,14.)*(1-topo._fade(to_creek,1.75,5.))
    grade += (verge-grade)*rise
    # Terrace the sandy shoulders, leaving open water and paved decks intact.
    grade += (gaussian_filter(grade,2.7)-grade)*(1-topo._fade(banks,1.4,3.6))
    grade = np.where(paved<=1.45,np.minimum(grade,topo._road[sl]-.11),grade)
    bank = weight*(paved>0)
    bed = np.maximum(bank,weight*topo._fade(to_creek,1.7,5.))
    # Never draw water up the abutment or a house foundation. Only the
    # bank mesh needs setback from masonry. One cross-section has one stage.
    reach = topo._fade(x,14047,14104)*(1-topo._fade(x,13839,13895))
    reach *= (1-topo._fade(to_lake,1.5,6.))*topo._fade(to_creek,6.,11.)
    topo._water[sl] += (stage-topo._water[sl])*reach
    channel = topo._fade(to_creek,.12,1.25)*reach
    grade -= np.maximum(grade-stage+.37,0)*channel
    bed = np.maximum(bed,channel)
    topo._bed[sl] += (grade-topo._bed[sl])*bed
    topo._surface[sl] += (grade-topo._surface[sl])*bank


def _junction(topo):
    # The lake road fork uses one connected surface, with two profiles
    # 4 m apart in elevation. Feather the nearest-line join within 20 m.
    from scipy.ndimage import gaussian_filter
    x0,y0 = topo.bounds[:2]
    sl = np.s_[7448-y0:7509-y0,14244-x0:14305-x0]
    y,x = np.mgrid[sl]
    distance = np.hypot(x+x0-14274,y+y0-7478)
    road = topo._road[sl]
    delta = (gaussian_filter(road,5.4)-road)*topo._fade(distance,6.,20.)
    for field in (topo._bed,topo._surface,topo._road):
        field[sl] += delta


def prepare(place, topo):
    """Excavate the stepwell and clear the station decks before terrain export."""
    _grade_grove(place,topo)
    _junction(topo)
    old = next(p for p in _read(place, '街上的造型.json')['东西'] if p['名字']=='老井')
    poly = sh.Polygon(old['边'])
    x0,y0 = topo.bounds[:2]

    def patch(g):
        a,b,c,d = g.bounds
        sl = np.s_[int(b)-y0-3:int(d)-y0+5, int(a)-x0-3:int(c)-x0+5]
        y,x = np.mgrid[sl]
        return sl,x+x0,y+y0

    sl,x,y = patch(poly)
    # A one-metre terrain triangle can cross the rim even with its centre
    # outside the well. The apron covers the cut, leaving the plaza intact.
    cut = sh.contains_xy(poly.buffer(.35),x,y)
    floor = topo.z(*poly.centroid.coords[0])+old['底']
    topo._bed[sl][cut] = floor
    for p,g in _features(place, '地块'):
        if p['kind']!='platform':
            continue
        sl,x,y = patch(g)
        distance = sh.distance(g,sh.points(x,y))
        deck = 85.9 + np.maximum(14228-x,0)*.0162 - np.maximum(x-14228,0)*.0016
        t = np.clip(1.85-distance,0,1)
        for data in (topo._bed,topo._surface):
            data[sl] -= np.maximum(0,data[sl]-deck+.09)*t*t*(3-2*t)


def _stone(f, corners, top, bottom, color, solid=False):
    """A dressed block with a worn arris, in local coordinates."""
    n = len(corners)
    mx = sum(x for x,y in corners)/n
    my = sum(y for x,y in corners)/n
    a = [(x,y,bottom) for x,y in corners]
    b = [(x,y,top-.014) for x,y in corners]
    c = [(x+.043*(mx-x),y+.043*(my-y),top) for x,y in corners]
    for i in range(n):
        f.q(a[i-1],a[i],b[i],b[i-1],shade(color,.89),solid)
        f.q(b[i-1],b[i],c[i],c[i-1],shade(color,1.025))
    f.q(*c,color,solid)


def _ring(f, points, inner, outer, bottom, top, color, rng, solid=False):
    for a,b in zip(points,np.roll(points,-1,axis=0)):
        _stone(f,[a*outer,b*outer,b*inner,a*inner],top,bottom,
               shade(color,rng.uniform(.924,1.051)),solid)


def _circle(rx,ry,n=16):
    return np.array([(rx*cos(i*tau/n),ry*sin(i*tau/n)) for i in range(n)])


def _jar(f, size):
    clay = 'bb6644'
    rings = [(0,.102),(.054,.119),(.258,.157),(.365,.126),(.43,.069),(.494,.063),(.522,.089)]
    for (a,r),(b,s) in zip(rings,rings[1:]):
        f.rod((0,0,a*size),(0,0,b*size),r*size,clay,s*size,12)
    f.rod((0,0,.513*size),(0,0,.525*size),.067*size,'552f20',n=12)
    for sign in (-1,1):
        handle = [(sign*x*size,0,z*size) for x,z in ((.074,.434),(.147,.411),(.166,.366),(.137,.318))]
        for a,b in zip(handle,handle[1:]):
            f.rod(a,b,.014*size,clay,n=6)


def _steps(item, topo, rng):
    edge = np.asarray(item['边'])
    center = np.array(sh.Polygon(edge).centroid.coords[0])
    f = Frame(*center,topo.z(*center),key='Stone')
    # Keep the survey's asymmetry. Split each edge into three facing stones.
    ring = np.array([a+(b-a)*t for a,b in zip(edge,np.roll(edge,-1,axis=0))
                     for t in (0,1/3,2/3)]) - center
    # Outside paving returns down into the cut. The apron also conceals the
    # interpolation width of the coarse terrain triangles.
    _ring(f,ring,1.,1.16,-1.95,.041,'d1ad80',rng)
    _ring(f,ring,1.16,1.34,-.62,.027,'d9b787',rng)
    _ring(f,ring,.921,1.,-.31,.147,CAP,rng,True)
    _ring(f,ring,.848,.921,-.31,.157,CAP,rng,True)
    # Only the NE side descends. Solid butt ends on the stair fan avoid
    # unsupported steps at the transition to the vertical back wall.
    mid = ring+np.roll(ring,-1,axis=0)
    angle = np.arctan2(mid[:,1],mid[:,0])
    stair = (angle > -1.89) & (angle < .17)
    for i,(a,b) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        steps = stair[i]
        jamb = steps and not (stair[i-1] and stair[(i+1)%len(ring)])
        for j in range(10):
            hi = .157-.188*j
            outer = .848-(.052*j if steps else 0)
            inner = outer-(.052 if steps else .021)
            color = shade(STONE if j<8 else 'ac895f',rng.uniform(.91,1.06))
            _stone(f,[a*outer,b*outer,b*inner,a*inner],hi-.188,
                   item['底'] if jamb or j==9 else hi-.41,color,steps)
        f.q((*a*.848,.151),(*b*.848,.151),(*b*.848,item['底']),(*a*.848,item['底']),SHALE)
    water = f.sub(0,0,key='Water')
    for a,b in zip(ring,np.roll(ring,-1,axis=0)):
        water.tri((0,0,-1.615),(*a*.859,-1.615),(*b*.859,-1.615),DEEP)
    for i,size in [(59,1.19),(60,.89),(79,1.036)]:
        _jar(f.sub(*(ring[i]*.927),.158,key='Pots'),size)
    # Earthen seats underneath the shade tree, facing the well.
    seat = Frame(14106.9,7684.95,topo.z(14106.9,7684.95),.775,'Adobe')
    for x in (-.814,0,.814):
        seat.b(x,0,.13,.805,.47,.46,'b48859',True)
        seat.b(x,0,.388,.814,.553,.094,'d0a370',True)


def _well(f, rim, scale, rng, special=False):
    s = scale
    _ring(f,rim,.7,1.,-.45*s,.28*s,'ba9469',rng)
    _ring(f,rim,.7,.977,.28*s,.527*s,STONE,rng,True)
    _ring(f,rim,.65,1.,.527*s,.616*s,CAP,rng,True)
    f.sub(0,0,key='Water').flat(sh.Polygon(rim*.78),.112*s,DEEP)
    a = .91*max(abs(rim[:,0]))
    timber = f.sub(0,0,key='Timber')
    iron = f.sub(0,0,key='Iron')
    for side in (-1,1):
        x = a*side
        timber.rod((x,0,.55*s),(x,0,2.19*s),.067*s,WOOD,n=9)
        iron.rod((x,0,.63*s),(x,0,.755*s),.085*s,BLACK,n=9)
        timber.rod((x,0,1.657*s),(x-side*.32*s,0,2.054*s),.046*s,WOOD)
    timber.rod((-a-.11*s,0,2.052*s),(a+.21*s,0,2.052*s),.074*s,WOOD,n=9)
    for i in range(-4,5):
        timber.rod(((i-.487)*.032*s,0,2.052*s),((i+.487)*.032*s,0,2.052*s),
                   (.123+.009*cos(i))*s,'c39b65',n=12)
    x = a+.145*s
    iron.rod((x,0,2.052*s),(x,.19*s,1.846*s),.025*s,BLACK)
    timber.rod((x,.19*s,1.846*s),(x+.15*s,.19*s,1.846*s),.034*s,'a06a37')
    z = .318*s if special else rng.uniform(.25,.74)*s
    iron.rod((.033*s,.093*s,2.065*s),(.033*s,.093*s,z+.415*s),.014*s,'d7b177')
    bucket = timber.sub(.033*s,.093*s,z)
    bucket.rod((0,0,0),(0,0,.263*s),.118*s,'9a663b',.147*s,12)
    for h in (.036,.229):
        r = .125+h*.109
        bucket.rod((0,0,h*s),(0,0,(h+.024)*s),r*s,BLACK,n=12)
    bucket.rod((0,0,.263*s),(0,0,.268*s),.129*s,'453026',n=12)
    for i in range(8):
        def loop(j):
            return (.146*s*cos(j*pi/8),0,(.239+.177*sin(j*pi/8))*s)
        bucket.rod(loop(i),loop(i+1),.011*s,BLACK,n=5)


def _drinking_trough(f, length, width, h, rng):
    # Weathered limestone coping, an inset waterline and a solid socket.
    x,y = length*.5,width*.5
    f.b(0,0,h*.32,length,width,h*.68+.2,'a58160',True)
    f.b(0,0,-.083,length*.93,width*.97,.409,'93765d')
    f.sub(0,0,key='Water').b(0,0,h-.144,length-.195,width-.194,.052,'7fb3a5')
    n = ceil(length/.63)
    for s in (-1,1):
        for j in range(n):
            u,v = length*j/n-x,length*(j+1)/n-x
            a,b = sorted((s*(y-.117),s*y))
            _stone(f,[(u,a),(v,a),(v,b),(u,b)],h,-.019,
                   shade('dcb989',rng.uniform(.91,1.037)),True)
        u,v = sorted((s*(x-.114),s*x))
        _stone(f,[(u,-y+.117),(v,-y+.117),(v,y-.117),(u,y-.117)],h,-.018,CAP,True)


def _spout(topo):
    # The surveyed caravanserai courtyard is higher than the well plaza.
    f = Frame(14088.,7860.,topo.z(14088.,7860.),.2,'Stone')
    f.b(0,0,-.19,2.65,2.174,.481,'bc986e',True)
    for i in range(4):
        f.b(0,-.703,.241+i*.36,1.755-.066*i,.5,.358,
            ('b28b62','c6a272','cba77b','b79269')[i],True)
    f.b(0,-.703,1.531,1.709,.608,.126,CAP)
    for side in (-1,1):
        f.b(side*.778,-.683,.568,.288,.636,1.108,STONE,True)
        f.b(side*.778,-.683,1.153,.322,.691,.096,CAP)
    _drinking_trough(f.sub(0,.138,.048),1.884,.965,.532,Random(103))
    pipe = f.sub(0,0,key='Iron')
    pipe.rod((0,-.546,1.07),(0,-.41,1.07),.192,'697468',n=12)
    pipe.rod((0,-.43,1.07),(0,.031,1.058),.072,COPPER,.055,10)
    pipe.rod((0,.014,1.058),(0,.092,.996),.064,'a2673c',.073,10)
    water = f.sub(0,0,key='Water')
    for i in range(8):
        def flow(t):
            return (0,.096+.151*t,1.-.566*t*t)
        water.rod(flow(i/8),flow((i+1)/8),.038-.002*i,'ace0d3',n=6)
    water.ball(0,.242,.47,.102,'bcdfc9',.84,.24,9)
    _jar(f.sub(-.977,.787,.053,key='Pots'),1.07)


def _fixture(kind,f,s,rng):
    if kind=='trough':
        _drinking_trough(f,3.4*s,1.1*s,.544*s,rng)
    elif kind=='well':
        _well(f,_circle(1.42*s,1.27*s),s,rng)
    elif kind=='qanat':
        # The shafts ventilate the buried channel. Keep the irregular spoil
        # mounds low and leave the middle dark and open under a timber grille.
        ring = _circle(3.15*s,3.15*s,22)
        for a,b in zip(ring,np.roll(ring,-1,axis=0)):
            f.q((*a*1.063,-.485),(*b*1.063,-.485),(*b*.379,.481),(*a*.379,.481),
                shade('c79761',rng.uniform(.94,1.05)))
        _ring(f,ring,.213,.384,.027,.58,STONE,rng,True)
        f.rod((0,0,.054),(0,0,.122),.732,'3b3225',n=20)
        timber = f.sub(0,0,key='Timber')
        for j in range(-3,4):
            timber.b(j*.20,0,.596,.076,1.77-.049*j*j,.078,WOOD,True)
    elif kind=='sluice':
        for sign in (-1,1):
            f.b(0,sign*1.48*s,.14*s,.84*s,.423*s,1.65*s,STONE,True)
            f.b(0,sign*1.48*s,1.01*s,.886*s,.478*s,.119*s,CAP,True)
        timber = f.sub(0,0,key='Timber')
        for i in range(5):
            timber.b(0,0,(-.478+i*.26)*s,.13*s,2.643*s,.254*s,WOOD,True)
        timber.b(0,0,1.136*s,.18*s,3.245*s,.173*s,'855832')
        iron = f.sub(0,0,key='Iron')
        for sign in (-1,1):
            iron.b(.082*s,sign*.81*s,.094*s,.052*s,.069*s,1.157*s,BLACK)
        iron.rod((0,0,.62*s),(0,0,1.496*s),.034*s,BLACK)
        iron.rod((-.27*s,0,1.496*s),(.27*s,0,1.496*s),.026*s,COPPER)
    elif kind=='pumpwell':
        f.rod((0,0,-.483*s),(0,0,.125*s),1.5*s,STONE,1.359*s,12,True)
        _drinking_trough(f.sub(.497,0,.14*s,pi/2),1.539*s,.618*s,.386*s,rng)
        iron = f.sub(-.364*s,0,.122*s,key='Iron')
        for a,b,r,c in ((0,.141,.278,BLACK),(.141,1.28,.165,'436e6c'),
                        (.749,.869,.193,BLACK),(1.28,1.358,.211,'648989')):
            iron.rod((0,0,a*s),(0,0,b*s),r*s,c,n=11)
        iron.rod((0,0,1.03*s),(.858*s,0,1.017*s),.084*s,'527773')
        iron.rod((.858*s,0,1.017*s),(.858*s,0,.85*s),.084*s,COPPER)
        iron.rod((.149*s,0,1.308*s),(-.721*s,0,1.006*s),.046*s,BLACK)
        iron.rod((-.721*s,0,1.006*s),(-.917*s,0,.686*s),.061*s,WOOD)


def _aqueduct(place, topo, survey, rng):
    from oasis_roads import walk_height
    f = Frame(key='Stone')
    water = Frame(key='Water')
    lengths = []
    for line in survey['水渠']:
        # Each crossing is a lid over one continuous channel. The gap between
        # the two surveyed lines stays underground beneath Spice Street.
        points = sh.get_coordinates(sh.LineString(line).segmentize(.52))
        lengths.append(sh.LineString(line).length)
        dx,dy = np.gradient(points,axis=0).T
        normal = np.stack((-dy,dx),axis=1)/np.hypot(dx,dy)[:,None]
        left, right = points-.282*normal, points+.282*normal
        top = topo.road(*points.T)-.041
        for i in range(1,len(points)):
            water.q((*left[i-1],top[i-1]),(*left[i],top[i]),
                    (*right[i],top[i]),(*right[i-1],top[i-1]),CLEAR)
        for n in (normal,-normal):
            a = points+.275*n
            b = points+.388*n
            inner = walk_height(place,topo,*a.T)+.006
            outer = walk_height(place,topo,*b.T)+.006
            for i in range(1,len(points)):
                k = i-1
                tone = shade(STONE,rng.uniform(.885,1.075))
                f.q((*a[k],inner[k]),(*a[i],inner[i]),(*b[i],outer[i]),(*b[k],outer[k]),tone)
                f.q((*a[k],inner[k]),(*a[i],inner[i]),(*a[i],top[i]-.149),
                    (*a[k],top[k]-.149),shade(tone,.84))
                f.q((*b[k],outer[k]),(*b[i],outer[i]),(*b[i],top[i]-.112),
                    (*b[k],top[k]-.112),tone)
        for i in (0,-1):
            x,y = points[i]
            end = Frame(x,y,top[i],atan2(dy[i],dx[i]),'Stone')
            end.b(0,0,-.028,.098,.568,.257,SHALE)
            # Mouth of the buried conduit, inset behind a narrow lintel.
            end.b(0,0,.041,.115,.481,.096,'423d34')
            end.b(0,0,.125,.218,.67,.066,CAP)
    slabs = [p for p in survey['东西'] if p['名字']=='渠上的石板']
    for p in slabs:
        a,b,c,d = np.asarray(p['边'])
        n = ceil(hypot(*(b-a))/.35)
        strips = np.stack((np.linspace(a,b,n+1),np.linspace(d,c,n+1)),axis=1)
        z = walk_height(place,topo,*strips.transpose(2,0,1))+.009
        thickness = p['顶']-p['底']
        tone = shade(CAP,rng.uniform(.91,1.045))
        for i in range(1,n+1):
            f.q((*strips[i-1,0],z[i-1,0]),(*strips[i,0],z[i,0]),
                (*strips[i,1],z[i,1]),(*strips[i-1,1],z[i-1,1]),tone,True)
        for i in (0,n):
            f.q((*strips[i,0],z[i,0]),(*strips[i,1],z[i,1]),
                (*strips[i,1],z[i,1]-thickness),(*strips[i,0],z[i,0]-thickness),
                shade(tone,.836))
    return dict(canal_m=lengths, cover_stones=len(slabs))


def build(place, topo):
    survey = _read(place,'街上的造型.json')
    rng = Random(7540)
    stats = _aqueduct(place,topo,survey,rng)
    details = Counter()
    for item in survey['东西']:
        name = item['名字']
        if name == '老井':
            _steps(item,topo,rng)
        elif name == '小井':
            edge = np.asarray(item['边'])
            x,y = edge.mean(axis=0)
            _well(Frame(x,y,topo.z(x,y),key='Stone'),edge-[x,y],1.,rng,True)
        elif name == '旧石水槽':
            edge = np.asarray(item['边'])
            x,y = edge.mean(axis=0)
            v = edge[1]-edge[0]
            f = Frame(x,y,topo.z(x,y),atan2(v[1],v[0]),'Stone')
            _drinking_trough(f,hypot(*v),hypot(*(edge[2]-edge[1])),item['顶'],rng)
        else:
            continue
        details[name] += 1
    _spout(topo)
    objects = Counter()
    for p,g in _features(place,'小物件'):
        kind = p['kind']
        if kind in KINDS:
            f = Frame(g.x,g.y,topo.z(g.x,g.y),p['angle'],'Stone')
            _fixture(kind,f,p['scale'],rng)
            objects[kind] += 1
    return dict(objects=dict(objects),lines={},wells=dict(details),spring=[14088.,7860.],**stats)
