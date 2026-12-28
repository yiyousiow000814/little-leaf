"""Oasis fortifications, ruins and assembly hall, in survey metres (east, south, up)."""
import json
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
from random import Random
from shapely.geometry import shape

from mesh import Frame, shade


GATES = ((92,93),(94,95),(96,97),(98,99))
WATCH = {16559,16560,16561}
IDS = {*range(92,101),107,108,*range(13273,13278),*WATCH}
CLAY, BRICK, CREAM = 'c79c6a','bc9060','ead7b7'
CEDAR, SHADOW, BOARDS = '5a4030','402e23','764a32'


def _band(f,a,b,color,solid=False):
    for j in range(len(a)):
        f.q(a[j-1],a[j],b[j],b[j-1],color,solid)


def _lid(f,ring,m,color,solid=False):
    for j in range(len(ring)):
        f.tri(m,ring[j-1],ring[j],color,solid)


def _rect(w,d,r,h):
    """Rounded corners without moving the four surveyed wall planes."""
    pts=[]
    for j,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(4):
            t=j*pi/2+i*pi/6
            pts.append(((w/2-r)*x+r*cos(t),(d/2-r)*y+r*sin(t),h))
    return pts


def _door(g,w,h):
    f=g.sub(0,0,key='Timber')
    f.b(0,.021,h/2,w+.154,.182,h,SHADOW,True)
    for i in range(10):
        f.b(w*((i+.5)/10-.5),.108,h*.491,w/10-.011,.044,h*.966,
            shade(BOARDS,.97+.033*(i%4)))
    for s in (-1,1):
        f.b(s*(w/2+.117),.107,h/2,.178,.329,h+.021,CEDAR)
        for k in (.127,.739):
            f.b(s*w*.25,.15,h*k,w*.446,.051,.117,CEDAR)
        f.b(s*.089,.151,1.023,.092,.055,.217,'48392a')
        f.rod((s*.089,.165,1.067),(s*.089,.24,1.067),.037,'ae8247')
    f.b(0,.107,h+.084,w+.707,.424,.176,CEDAR)


def _slit(g,w,h,color):
    """A small dark reveal with a narrow lattice rather than a sheet of glass."""
    g.b(0,0,0,w+.122,.185,h+.128,shade(color,.87))
    g.sub(0,0,key='Windows').b(0,.104,0,w,.034,h,SHADOW)
    trim=g.sub(0,0,key='Timber')
    trim.b(0,.117,.5*h+.058,w+.264,.153,.116,CEDAR)
    for x in (-w*.27,0,w*.27):
        trim.b(x,.14,0,.036,.041,h,BOARDS)
    for t in (-.23,.24):
        trim.b(0,.146,h*t,w,.038,.032,BOARDS)


def _tower(f,p,w,d,top,bottom,rng):
    small=p['id'] in WATCH
    taper=.187 if small else .457
    r=.326 if small else .547
    floor=top-(.686 if small else 1.108)
    tint=shade(CLAY,rng.uniform(.969,1.053))
    prev=_rect(w,d,r,bottom)
    for height,inset,light in ((.368,0,.829),(.527,.026,.936),
                                (floor-.264,taper,1),(floor,taper+.096,1.04)):
        ring=_rect(w-2*inset,d-2*inset,r,height)
        _band(f,prev,ring,shade(tint,light),True)
        prev=ring
    _lid(f,prev,(0,0,floor),shade(tint,.94),True)
    for i in range(4):
        length,depth=(d,w) if i%2 else (w,d)
        side=f.sub(0,0,0,i*pi/2).sub(0,depth/2)
        rim=side.sub(0,-taper-.295,floor)
        rim.b(0,0,.196,length-2*taper-.318,.481,.465,tint,True)
        count=4 if small else 5
        for j in range(count):
            u=(length-2*taper-1.112)*(j/(count-1)-.5)
            height=top-floor-(0 if i==0 and j==0 else rng.uniform(0,.071))
            merlon=rim.sub(u,0)
            a=_rect(.912,.513,.104,.357)
            b=_rect(.764,.404,.124,height-.054)
            c=_rect(.672,.317,.091,height)
            _band(merlon,a,b,tint)
            _band(merlon,b,c,shade(tint,1.09))
            _lid(merlon,c,(0,0,height),shade(tint,1.041))
        if small:
            if 'door' in p:
                x,y=p['door']
                dx,dy=x-side.x,y-side.y
                if abs(-dx*side.s+dy*side.c)<.105:
                    _door(side.sub(dx*side.c+dy*side.s,-.049),1.128,2.187)
                    continue
            _slit(side.sub(0,-.086,1.731),.45,.714,tint)
        else:
            for x in (-1.584,1.584):
                _slit(side.sub(x,-.363,floor-1.513),.478,.871,tint)
            for j in range(8):
                x=(j-3.5)*.793
                end=-.138+rng.uniform(0,.149)
                side.sub(x,0,key='Timber').rod((0,-.731,floor-.518),(0,end,floor-.484),.088,CEDAR,n=6)


def _shaft(f,bottom,top):
    # The detached tower behind the hall remains earth coloured all the way up.
    n=32
    def ring(h,r):
        return [(r*cos(tau*j/n),r*sin(tau*j/n),h) for j in range(n)]
    a=ring(bottom,2.5)
    for h,r,c in ((.564,2.5,BRICK),(14.56,1.742,CLAY),(15.031,2.09,'d5ac78'),
                  (15.283,2.09,BRICK),(15.51,1.677,CLAY),(18.077,1.519,CLAY),
                  (18.29,1.629,'d7af80'),(top-.467,.312,CLAY),(top,.081,BRICK)):
        b=ring(h,r)
        _band(f,a,b,c,h<=14.56)
        a=b
    _lid(f,a,(0,0,top),CLAY)
    for i in range(8):
        side=f.sub(0,0,0,tau*i/8)
        _slit(side.sub(0,1.596,16.781),.454,1.194,CLAY)
        if i%2:
            h=3.717+i*1.237
            _slit(side.sub(0,2.536-.055*h,h),.267,.739,CLAY)
    for j in range(18):
        side=f.sub(0,0,0,tau*j/18,key='Timber')
        side.rod((0,1.63,14.766),(0,2.477,14.798),.107,CEDAR,n=7)


def _ruin(f,w,d,bottom,top,rng):
    # Partially fallen bonded adobe. The highest surviving stone follows the survey.
    crest=rng.randrange(2,7)
    heights=[max(.741,top-.485*abs(i-crest)-rng.uniform(.117,.814)) for i in range(9)]
    heights[crest]=top
    for i,h in enumerate(heights):
        x=(i+.5)*w/9-w/2
        p=f.sub(x,0)
        tone=shade(CLAY,rng.uniform(.907,1.041))
        depth=d*rng.uniform(.86,1)
        p.b(0,0,(bottom+h-.308)/2,w/9,depth,h-.308-bottom,tone,True)
        a=_rect(w/9,depth,.078,h-.31)
        b=_rect(w/9-.053,depth*.853,.099,h)
        _band(p,a,b,shade(tone,.948),True)
        _lid(p,b,(0,0,h),shade(tone,1.109),True)
        for s in (-1,1):
            p.b(0,s*(depth/2-.012),.048,w/9-.021,.041,.412,shade(tone,.797))


def _portal(g,r,spring,sill,door):
    """Recessed sides and soffit of a tall arched window, with worn limewash."""
    reveal=g.sub(0,0,key='Walls')
    wood=g.sub(0,0,key='Timber')
    depth=.265 if door else .178
    h=spring-sill
    arch=g.sub(0,0,key='Timber' if door else 'Windows')
    if door:
        _door(g.sub(0,-.067,sill),2*r-.262,h-.132)
    else:
        arch.q((r,.032,sill),(-r,.032,sill),(-r,.032,spring),(r,.032,spring),SHADOW)
        for x in (-.28,0,.28):
            wood.b(x*r,.059,sill+.5*h,.028,.033,h,CEDAR)
        for y in (.32,.65):
            wood.b(0,.062,sill+h*y,2*r,.037,.037,CEDAR)
    for s in (-1,1):
        reveal.b(s*(r+.103),.018,(spring+sill)/2,.211,depth*2,h,CREAM)
    reveal.b(0,.027,sill-.066,r*2+.491,.41,.133,shade(CREAM,.916))
    def pt(a,radius,y):
        return radius*cos(a),y,spring+radius*sin(a)
    for j in range(16):
        u,v=j*pi/16,(j+1)*pi/16
        arch.tri((0,.032,spring),pt(v,r,.032),pt(u,r,.032),SHADOW)
        reveal.q(pt(u,r,.01),pt(v,r,.01),pt(v,r,depth),pt(u,r,depth),shade(CREAM,.726))
        reveal.q(pt(u,r,depth),pt(v,r,depth),pt(v,r+.19,depth),pt(u,r+.19,depth),CREAM)
        reveal.q(pt(u,r+.19,depth),pt(v,r+.19,depth),pt(v,r+.19,-.329),pt(u,r+.19,-.329),shade(CREAM,.898))
        if j in (3,7,11):
            wood.rod((0,.052,spring),pt(v,r,.047),.029,CEDAR,n=5)
    wood.b(0,.067,spring,2*r,.09,.077,CEDAR)


def _dome(f,top,rng):
    """Staggered glazed bricks on a small circular cap, with a recessed mortar bed."""
    q=f.sub(0,0,top-4.173,key='Paint')
    radius=4.273
    colors=('477f8e','4c8792','558d98','4b858d','49828e','568d9d')
    def pt(a,b,dr=0):
        r=(radius+dr)*cos(a)
        return r*cos(b),r*sin(b),(3.816+dr)*sin(a)
    # Mortar shares the same radial subdivision as the tile so grazing sun
    # cannot leak through the joints, even between courses of unequal length.
    for i in range(26):
        a,b=pi*i/52,pi*(i+1)/52
        n=max(8,round(93*cos(a)))
        for j in range(n):
            s=tau*(j+.5*(i%2))/n
            t=s+tau/n
            inset=.019*(t-s)
            p,r=pt(a,s),pt(a,t)
            if i==25:
                q.tri(p,r,(0,0,3.816),colors[j%len(colors)])
            else:
                q.q(p,r,pt(b,t),pt(b,s),'a4b6a4')
                q.q(pt(a+.0014,s+inset,.009),pt(a+.0014,t-inset,.009),
                    pt(b-.0014,t-inset,.009),pt(b-.0014,s+inset,.009),rng.choice(colors))
    q.rod((0,0,-.232),(0,0,.01),4.377,'508892',4.292,72)
    q.rod((0,0,3.722),(0,0,4.173),.052,'855133',.013,8)


def _hall(f,p,top,bottom,rng,z):
    x,y=p['door']
    a=atan2(y-f.y,x-f.x)-pi/2
    f=f.sub(0,0,0,a-f.a)
    distance=hypot(y-f.y,x-f.x)
    # The sloping brick lane sits above the hall floor. Keep the foundation
    # at its survey datum and take the exterior threshold from the lane.
    threshold=max(0.,max(z(*f.at(u,distance)[:2])-f.h for u in (-1.24,0,1.24))+.036)
    n=96
    def ring(r,h,warp=0):
        return [(r*cos(tau*j/n),r*sin(tau*j/n),h+warp*cos(4*tau*j/n)) for j in range(n)]
    prev=ring(8,bottom)
    for r,h,s,c in ((8,.352,0,'c3a47e'),(7.96,.476,0,'e1c59c'),
                    (7.773,5.263,.109,CREAM),(7.739,5.91,.151,'efdebf'),
                    (7.66,5.992,.151,'f1e0c6'),(7.337,5.992,.151,'f5e5cc'),
                    (7.301,5.479,0,'dac3a2')):
        pts=ring(r,h,s)
        _band(f,prev,pts,c,True)
        prev=pts
    _lid(f,prev,(0,0,5.479),'dac19b',True)
    # The circular survey has its entrance on the southeast tangent. Keep the
    # shallow arches and four battered corner spurs inside that same boundary.
    for j in range(12):
        t=f.sub(0,0,0,j*tau/12)
        door=j==0
        r=1.176 if door else .637 if j%3==0 else .538
        spring=threshold+2.503 if door else 3.016 if j%3==0 else 2.627
        _portal(t.sub(0,distance if door else 7.978),r,spring,threshold if door else .981,door)
        if door:
            t.b(0,distance+.142,(threshold-.24)/2,2.686,.498,threshold+.24,'caae87',True)
    for j in range(4):
        t=f.sub(0,0,0,(j+.5)*pi/2).sub(0,7.332)
        t.rod((0,0,bottom),(0,0,6.85),.684,CREAM,.506,14,True)
        t.rod((0,0,6.85),(0,0,6.929),.506,'f1dfc3',.416,14)
    for j in range(64):
        if j%16 in (7,8,9):
            continue
        t=f.sub(0,0,0,tau*j/64,key='Timber')
        h=4.762+.117*cos(j*pi/8)
        t.rod((0,7.494,h),(0,rng.uniform(8.23,8.437),h+.037),.063,CEDAR,n=6)
    _dome(f,top,rng)


def build(p,g,levels,z):
    k=p['id']
    if k not in IDS:
        return False
    part=p['parts'][0]
    base,_,_,_,peak=levels[k][-5:]
    f=Frame(part['x'],part['y'],base,part['angle'],'Walls')
    low=min(z(x,y) for x,y in g.exterior.coords)
    bottom=min(-.67,low-base-.44)
    rng=Random(k)
    w,d=part['w'],part['d']
    if k==107:
        _hall(f,p,peak-base,bottom,rng,z)
    elif k==108:
        _shaft(f,bottom,peak-base)
    elif p['kind']=='ruin':
        _ruin(f,w,d,bottom,peak-base,rng)
    else:
        _tower(f,p,w,d,peak-base,bottom,rng)
    return True


def _gate(a,b,z,rng):
    """An open barrel arch ties each pair of towers above the entire street."""
    x,y=a['x'],a['y']
    u,v=b['x'],b['y']
    angle=atan2(v-y,u-x)
    w=hypot(u-x,v-y)/2-2.051
    q=Frame((x+u)/2,(y+v)/2,0,angle,'Walls')
    stage=max(z(*q.at(w*j/9,t)[:2]) for j in range(-7,8) for t in (-1.38,0,1.38))
    q=q.sub(0,0,stage)
    half=1.365
    n=32
    # Keep even the low shoulders above the buses. At the lamppost on the
    # eastern route the curved intrados leaves over seven metres of headroom.
    def level(x):
        return 5.238+2.373*(1-(x/w)**2)
    def crown(x):
        return 6.569+2.034*(1-(x/w)**2)
    c=shade(CLAY,rng.uniform(.985,1.037))
    for j in range(n):
        s,t=w*(2*j/n-1),w*(2*(j+1)/n-1)
        h,H=level(s),level(t)
        e,E=crown(s),crown(t)
        q.q((s,half,h),(t,half,H),(t,-half,H),(s,-half,h),shade(c,.765),True)
        q.q((s,-half,e),(t,-half,E),(t,half,E),(s,half,e),shade(c,1.065),True)
        for side in (-1,1):
            f=q.sub(0,0,0,pi if side<0 else 0)
            f.q((t,half,H),(s,half,h),(s,half,e),(t,half,E),c,True)
            f.q((t,half+.032,H),(s,half+.032,h),(s,half+.032,h+.476),
                (t,half+.032,H+.476),shade(BRICK,rng.uniform(.947,1.094)))
            f.rod((s,half-.031,e),(t,half-.031,E),.081,shade(c,1.063),n=6)
            if j%2==0:
                f.rod((s,half-.163,e-.232),(s,half+.368,e-.218),.088,CEDAR,n=6)
    return [round(q.x,2),round(q.y,2),round(stage,3)]


def _wall(line,towers,z,rng):
    # Adobewall also describes the fire station and recycling yard enclosures.
    # Only the curtain walls end at a surveyed watchtower.
    points=list(line.coords)
    def endpoint(point):
        distance,k=min((hypot(point[0]-t['x'],point[1]-t['y']),k) for k,t in towers.items())
        return k if distance<5.61 else None
    first,last=endpoint(points[0]),endpoint(points[-1])
    high=first is not None or last is not None
    wide=1.133 if high else .284
    pitch=1.329 if high else 1.117
    # Extend the returns into the tower plinths to close the map's drafting gaps.
    start=-1.16 if first in WATCH else -.615 if first else 0
    stop=line.length+(1.16 if last in WATCH else .615 if last else 0)
    step=(stop-start)/ceil((stop-start)/pitch)
    marks=[start+i*step for i in range(round((stop-start)/step)+1)]
    # Preserve corners on the small L-shaped courtyard walls.
    if not high:
        d=0
        for a,b in zip(points,points[1:]):
            d+=hypot(a[0]-b[0],a[1]-b[1])
            if d<stop-.14:
                marks=[t for t in marks if abs(d-t)>.225]
                marks.append(d)
        marks.sort()
    def section(s):
        v=max(0,min(s,line.length))
        x,y=line.interpolate(v).coords[0]
        x1,y1=line.interpolate(max(0,v-.452)).coords[0]
        x2,y2=line.interpolate(min(line.length,v+.452)).coords[0]
        rot=atan2(y2-y1,x2-x1)
        x+=cos(rot)*(s-v)
        y+=sin(rot)*(s-v)
        f=Frame(x,y,z(x,y),rot,'Walls')
        base=min(z(*f.at(0,wide*side)[:2])-f.h for side in (-1,1))-.681
        h=(4.597 if high else 1.761)+.055*sin(s*1.39)+rng.uniform(-.053,.053)
        if first in WATCH:
            h-=1.932*max(0,1-v/8)
        if last in WATCH:
            h-=1.932*max(0,1-(line.length-v)/8)
        return f,h,base
    def profile(f,h,base):
        p=[(-wide,base),(wide,base),(wide,.28),(.992*wide,.438),
           (.775*wide,h-.143),(.697*wide,h)]
        if high:
            # Real walk along the top with a slightly higher parapet outside.
            p.extend([(.683*wide,h+.395),(.47*wide,h+.395),(.432*wide,h)])
        p.extend([(-.685*wide,h),(-.764*wide,h-.143),(-.992*wide,.438),(-wide,.28)])
        return [f.at(0,y,v) for y,v in p]
    segments=[section(s) for s in marks]
    rings=[profile(*seg) for seg in segments]
    root=Frame(key='Walls')
    color=shade(CLAY,rng.uniform(.973,1.023))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        hot=1+.009*sin(marks[i]*.159)
        for j in range(1,len(a)):
            k=min(j,len(a)-j)
            tone=(.805 if k==1 else .885 if k==2 else .994 if k==3 else 1.068)
            root.q(a[j-1],a[j],b[j],b[j-1],shade(color,hot*tone),k in (1,2,3) or j==len(a)-4)
        if not high:
            continue
        f,h,_=segments[i]
        g,H,_=segments[i+1]
        if i%2==0 and rng.random()>.092:
            # Each merlon shares its lower slope with both ends of this bay.
            m=Frame((f.x+g.x)/2,(f.y+g.y)/2,(f.h+h+g.h+H)/2,
                    atan2(g.y-f.y,g.x-f.x),'Walls')
            m=m.sub(0,.626)
            dh=g.h+H-f.h-h
            length=hypot(g.x-f.x,g.y-f.y)
            crown=rng.uniform(.786,.953)
            def local(w,d,r,v):
                return [(x,y,t+dh*x/length) for x,y,t in _rect(w,d,r,v)]
            a0=local(length*.896,.473,.083,.289)
            a1=local(length*.754,.338,.078,crown-.074)
            a2=local(length*.683,.242,.074,crown)
            _band(m,a0,a1,color)
            _band(m,a1,a2,shade(color,1.05))
            _lid(m,a2,(0,0,crown),shade(color,1.063))
        if i>2 and i<len(rings)-4 and i%11==4:
            # Buttress toes sink into sloping ground on the outside.
            p=f.sub(0,wide)
            bottom=min(-.681,z(*p.at(0,.37)[:2])-p.h-.553)
            a0=_rect(1.476,1.114,.202,bottom)
            a1=[(x,y-.341,v) for x,y,v in _rect(.783,.552,.162,h-.536)]
            _band(p,a0,a1,shade(color,.964),True)
            _lid(p,a1,(0,-.341,h-.536),color,True)
    for i in (0,-1):
        f,h,_=segments[i]
        cap=rings[i][::-1] if i==0 else rings[i]
        _lid(root,cap,f.at(0,0,h*.61),color,True)
    return high


def grounds(D,topo):
    folder=Path(D)/'地图'
    def features(name):
        return json.loads((folder/(name+'.geojson')).read_text(encoding='utf-8-sig'))['features']
    towers={p['id']:p['parts'][0] for f in features('房子') for p in [f['properties']]
            if p['id'] in IDS and p['kind'] in ('tower','stone')}
    rng=Random(740)
    lengths=[]
    curtain=0
    for f in features('线状物'):
        if f['properties']['kind']!='adobewall':
            continue
        line=shape(f['geometry'])
        curtain+=int(_wall(line,towers,topo.z,rng))
        lengths.append(line.length)
    gates=[_gate(towers[a],towers[b],topo.z,rng) for a,b in GATES]
    return dict(lines={'adobewall':len(lengths)},gates=gates,curtains=curtain,
                enclosures=len(lengths)-curtain,wall_metres=round(sum(lengths),2))
