"""Exterior landmarks of Little Leaf Town. Survey axes are east, south, up."""
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import json

from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from mesh import Frame, shade, collision

IDS = {411,412,413,414,415,421,1925,2206,2207,2208,2209,19734,19735,19736}
LIME, SAND, STONE, BONE = 'eee6d0','e4cfac','baa98c','fff1d2'
PINE, OAK, IRON, GOLD = '3f6858','885334','364649','d29b48'
GLASS = ('94aaac','9cb1ac','89a4aa','98b3b6')


def _roof(f,w,d,h,top,c,wall,hip=False):
    """Hipped or gabled ridge, stepped tile courses, closed eaves."""
    roof=f.sub(0,0,key='Roofs')
    W,D=w*.5+.31,d*.5+.31
    r=max(.08,W-.92*D) if hip else W
    peak=top-.096
    roof.b(0,0,h-.09,2*W,2*D,.18,shade(c,.77))
    n=max(3,round(hypot(D,peak-h)/.389))
    for side in (-1,1):
        t=roof.sub(0,0,0,pi if side<0 else 0)
        for i in range(n):
            def edge(j,s):
                v=j/n
                return (s*(W+(r-W)*v),D*(1-v),h+(peak-h)*v)
            a,b,u,v=edge(i,-1),edge(i,1),edge(i+1,1),edge(i+1,-1)
            t.q(b,a,v,u,shade(c,1-.039*(i%3)))
            t.q(b,a,(a[0],a[1],a[2]+.028),(b[0],b[1],b[2]+.028),shade(c,.71))
        if hip:
            t.tri((W,-D,h),(W,D,h),(r,0,peak),c)
        else:
            f.sub(0,0,0,t.a-f.a).tri((w/2,-D,h-.04),(w/2,D,h-.04),(w/2,0,peak),wall)
        for s in (-1,1):
            t.rod((W,s*D,h),(r,0,peak),.083,shade(c,1.074),n=6)
    roof.rod((-r,0,peak),(r,0,peak),.096,shade(c,1.13),n=8)


def _window(f,w,h,glass,shutter=False):
    p=f.sub(0,0,key='Paint')
    p.b(0,.035,0,w+.12,.11,h+.15,BONE)
    f.sub(0,0,key='Windows').q((w/2,.099,-h/2),(-w/2,.099,-h/2),
                                  (-w/2,.099,h/2),(w/2,.099,h/2),glass)
    p.b(0,.124,0,.045,.047,h,BONE)
    p.b(0,.124,.154*h,w,.047,.051,BONE)
    f.sub(0,0,key='Stone').b(0,.114,-h/2-.085,w+.261,.261,.112,SAND)
    if shutter:
        for s in (-1,1):
            q=p.sub(s*(w*.5+.27),.1,0,.176*s)
            q.b(0,0,0,.361,.062,h,'b56149')
            for v in (-.34,.34):
                q.b(0,.043,h*v,.34,.038,.06,'964733')


def _arch(g,r,bottom,spring,station):
    """Fanlight, radiating bars, ring of individual cut stones and keystone."""
    p=g.sub(0,.092,spring,key='Paint' if station else 'Stone')
    glass=g.sub(0,.058,spring,key='Windows')
    d=spring-bottom
    c=PINE if station else SAND
    glass.q((r,0,-d),(-r,0,-d),(-r,0,0),(r,0,0),GLASS[1])
    def pt(t,b,y=0):
        return b*cos(t),y,b*sin(t)
    n=24 if station else 13
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        glass.tri((0,0,0),pt(b,r),pt(a,r),GLASS[1])
        R=r+(.226 if station or i==n//2 else .149)
        t=shade(c,1-.037*(i%3))
        p.q(pt(a,r),pt(b,r),pt(b,R),pt(a,R),t)
        p.q(pt(a,R),pt(b,R),pt(b,R,-.117),pt(a,R,-.117),shade(t,.8))
        if station:
            p.rod(pt(a,r*.452),pt(b,r*.452),.071,PINE,n=5)
    for i in (-1,1):
        p.b(i*(r+.072),-.013,-d*.5,.158,.16,d,c)
    p.b(0,0,0,2*r,.094,.092,c)
    p.b(0,0,-d,2*r+.36,.29,.138,c)
    if station:
        for j in range(1,6):
            p.rod((0,.044,0),pt(j*pi/6,r,.044),.051,PINE,n=6)
            p.b(r*(j/3-1),.022,-d*.5,.073,.097,d,PINE)
    else:
        p.b(0,.019,(r-d)*.5,.055,.071,d+r,BONE)
        for i in (1,2):
            p.b(0,.018,-d*i/3,2*r,.076,.058,BONE)


def _steps(g,w,z,landing=.47,three=False):
    """Sample actual toe height and bridge the treads with one walkable ramp."""
    st=g.sub(0,0,key='Stone')
    def level(y):
        return float(z(*g.at(0,y)[:2]))-g.h
    n=3
    for _ in range(8):
        bottom=level(landing+n*.336)
        count=max(1,min(24,ceil(-bottom/.182)))
        if three or count==n:
            break
        n=count
    bottom=level(landing+n*.336)
    rise=max(.029,-bottom/n)
    foot=landing+n*.336
    low=min(-.43,level(foot)-.21,-n*rise-.14)
    st.b(0,landing*.5,low/2,w,landing,-low,STONE,True)
    for i in range(n):
        y=landing+.336*(i+.5)
        st.b(0,y,(low-i*rise)/2,w+.088*i,.336,-i*rise-low,shade(SAND,1-.038*(i%2)))
    if n>4:
        for s in (-1,1):
            a=s*(w*.5-.11)
            q=g.sub(a,0,key='Iron')
            for j in range(ceil(n/4)+1):
                t=j/ceil(n/4)
                q.b(0,landing+.336*n*t,bottom*t+.33,.112,.119,1.176,IRON)
            q.rod((0,landing,.903),(0,foot,bottom+.903),.071,OAK,n=7)
    a,b,c,d=[g.at(x,y,u) for x,y,u in [(-w/2,landing-.02,.006),(w/2,landing-.02,.006),
                                         (w/2,foot,bottom+.017),(-w/2,foot,bottom+.017)]]
    collision.extend([(a,b,c),(a,c,d)])


def _door(g,w,h,tone,stone=False):
    p=g.sub(0,0,key='Paint')
    trim=g.sub(0,0,key='Stone' if stone else 'Timber')
    c=SAND if stone else OAK
    for s in (-1,1):
        trim.b(s*(w/2+.108),.087,h/2,.221,.259,h,c)
        if stone:
            for i in range(8):
                trim.b(s*(w/2+.138),.12,h*(i+.5)/8,.28,.249,h/8-.016,shade(c,1-.033*(i%3)))
    trim.b(0,.096,h+.12,w+.64,.293,.244,c)
    trim.b(0,.123,h+.264,w+.84,.369,.093,shade(c,1.13))
    for s in (-1,1):
        x=s*w*.249
        p.b(x,.056,h/2,w*.493,.139,h,tone)
        p.b(x,.134,.53,w*.355,.062,.598,shade(tone,.826))
        p.b(x,.131,.626*h,w*.373,.068,.418*h,shade(tone,.732))
        if stone:
            for j in range(4):
                p.b(x+w*(j-1.5)*.081,.16,.626*h,w*.075,.037,h*.383,shade(tone,1.143))
        else:
            g.sub(0,0,key='Windows').b(x,.165,.626*h,w*.329,.03,h*.388,GLASS[0])
            p.b(x,.187,.626*h,.054,.053,h*.388,BONE)
            p.b(x,.187,.66*h,w*.337,.055,.055,BONE)
        p.rod((s*.116,.161,1.057),(s*.116,.237,1.057),.055,GOLD,n=7)
    g.sub(0,0,key='PorchLight').b(0,.24,h+.101,w*.67,.049,.093,'ffda8c')


def _clock(p,r):
    g=p.sub(0,0,key='Iron')
    for y,rr,c in ((0,1.05,IRON),(.06,1,GOLD),(.12,.878,BONE)):
        g.rod((0,y-.056,0),(0,y+.022,0),r*rr,c,n=32)
    for j in range(12):
        a=tau*j/12
        g.rod((.723*r*sin(a),.166,.723*r*cos(a)),(.819*r*sin(a),.166,.819*r*cos(a)),.026,IRON,n=5)
    for a,s in ((1.571,.53),(0,.706)):
        g.rod((0,.19,0),(s*r*sin(a),.19,s*r*cos(a)),.047,IRON,n=6)
    g.rod((0,.17,0),(0,.234,0),.092,GOLD,n=8)


def _tower(p,g,base,top,z):
    a=p['parts'][0]
    root=Frame(a['x'],a['y'],base,a['angle'],'Walls')
    school=p['id']==2207
    # The round foundations in the survey surround a square belfry.
    rad=a['w']*.5
    w=3.37 if school else 7.47
    skirt=9.56 if school else .59
    stone=root.sub(0,0,key='Stone')
    stone.rod((0,0,-1.3),(0,0,skirt),rad,LIME if school else STONE,n=48,solid=True)
    stone.rod((0,0,skirt-.104),(0,0,skirt+.072),rad+.086,SAND,n=48)
    ledge=14.31 if school else 8.71
    eave=14.44 if school else 10.89
    root.b(0,0,(ledge+skirt)*.5,w,w,ledge-skirt,LIME,True)
    stone.b(0,0,ledge,w+.39,w+.39,.234,SAND)
    if not school:
        root.b(0,0,(eave+ledge)*.5,w*.84,w*.84,eave-ledge,LIME)
        x,y=p['door']
        entry=root.sub(w/2,0,0,-pi/2)
        u=(x-entry.x)*entry.c+(y-entry.y)*entry.s
        depth=-(x-entry.x)*entry.s+(y-entry.y)*entry.c
        portal=entry.sub(u,depth)
        entry.b(u,depth/2,1.68,2.591,depth,3.36,LIME,True)
        _door(portal,1.79,2.56,PINE,True)
        _steps(portal,2.64,z)
    for j in range(4):
        t=root.sub(0,0,0,j*pi/2)
        _clock(t.sub(0,w/2,13.332 if school else 6.713),.795 if school else 1.498)
        if not school:
            for h in ((3.976,) if j==3 else (1.781,3.976)):
                _window(t.sub(0,w/2,h),.786,1.218,GLASS[0])
            q=t.sub(0,w*.42,ledge+.982,key='Timber')
            q.b(0,.029,0,1.65,.107,1.716,'493b34')
            for i in range(7):
                q.b(0,.115,(i-3)*.204,1.517,.123,.096,'795033')
    width=w if school else w*.896
    stone.b(0,0,eave-.072,width,width,.216,SAND)
    roof=root.sub(0,0,key='Roofs')
    for i in range(10):
        v=i/10
        r=width*.526
        lo=eave+(top-.306-eave)*v
        hi=eave+(top-.306-eave)*(v+.1)
        roof.b(0,0,lo,r*2*(1-v),r*2*(1-v),.049,shade(a['color'],.801))
        for side in range(4):
            t=roof.sub(0,0,0,side*pi/2)
            m=r*(1-v)
            n=max(.023,m-.1*r)
            t.q((m,m,lo),(-m,m,lo),(-n,n,hi),(n,n,hi),shade(a['color'],1-.044*(i%2)))
    roof.ball(0,0,top-.154,.153,GOLD,n=10)


def _portico(g,z):
    # The portico projects four metres. The flight continues down to the grade.
    st=g.sub(0,0,key='Stone')
    _door(g,2.91,3.28,PINE,True)
    _steps(g,14.48,z,3.989)
    for i in range(6):
        x=(i-2.5)*2.61
        q=st.sub(x,3.18)
        q.b(0,0,.213,.923,.932,.426,STONE,True)
        q.rod((0,0,.426),(0,0,.614),.464,SAND,.366,12)
        q.rod((0,0,.614),(0,0,5.397),.356,LIME,.302,14,True)
        q.rod((0,0,5.397),(0,0,5.634),.331,SAND,.469,14)
        q.b(0,0,5.718,.943,.943,.181,BONE)
    st.b(0,1.932,6.003,14.673,3.91,.416,SAND)
    st.b(0,1.96,6.281,15.21,4.001,.152,BONE)
    for i in range(25):
        st.b(.586*(i-12),3.924,6.057,.25,.174,.266,LIME)
    _roof(g.sub(0,1.812,0,pi/2),3.716,14.74,6.364,8.682,'788b8f',LIME)
    for s in (-1,1):
        st.rod((0,3.716,8.312),(s*6.455,3.716,6.528),.084,SAND,n=6)
    st.rod((0,3.64,7.29),(0,3.811,7.29),.47,GOLD,n=12)


def _cupola(g,top):
    p=g.sub(0,0,top-4.18,key='Stone')
    p.rod((0,0,-1.3),(0,0,1.84),1.986,LIME,n=12)
    p.rod((0,0,1.75),(0,0,1.98),2.123,SAND,n=12)
    for j in range(12):
        w=p.sub(0,0,0,(j+.5)*tau/12)
        _window(w.sub(0,1.927,1.01),.486,.788,GLASS[1])
    q=p.sub(0,0,1.964,key='Roofs')
    for i in range(6):
        a=i*pi/12
        b=(i+1)*pi/12
        q.rod((0,0,1.955*sin(a)),(0,0,1.955*sin(b)),2.148*cos(a),
              shade('608582',1-.029*i),max(.04,2.148*cos(b)),24)
    q.ball(0,0,2.064,.151,GOLD,n=10)


def _porch(g,length,reach,z):
    """Braced canopy, bolted feet and a folded green zinc edge."""
    q=g.sub(0,0,key='Iron')
    q.q((-length/2,0,3.33),(length/2,0,3.33),(length/2,reach,3.048),(-length/2,reach,3.048),PINE)
    q.b(0,reach,3.039,length,.149,.214,'588071')
    count=ceil(length/4.95)
    for j in range(count+1):
        x=(length-.46)*(j/count-.5)
        q.rod((x,0,3.291),(x,reach,3.012),.078,PINE,n=6)
        at=reach-.316
        bottom=min(-.09,z(*g.at(x,at)[:2])-g.h-.146)
        q.b(x,at,(3+bottom)*.5,.156,.154,3-bottom,PINE,True)
        q.b(x,at,.082,.321,.313,.456,IRON)
        for s in (-1,1):
            if 0<=j+s<=count:
                q.rod((x,at,2.275),(x+s*.765,at,3.026),.067,PINE,n=6)


def _front(g,k,z):
    if k==1925:
        _arch(g,4.136,2.842,4.088,True)
        for x in (-3.13,0,3.13):
            _door(g.sub(x,0),2.098,2.404,OAK)
        _steps(g,9.074,z)
    elif k==413:
        for s in (-1,1):
            for x in (3.164,5.446,7.738):
                _arch(g.sub(s*x,0),.812,1.044,4.66,False)
        _door(g,2.214,3.469,OAK,True)
        _steps(g,3.453,z,.712,True)
    elif k==412:
        _portico(g,z)
    elif k in (414,415):
        _door(g,2.58,2.57,'426d71')
        _steps(g,3.84,z)
        _porch(g,4.715,2.672,z)
        q=g.sub(0,0,key='Paint')
        q.b(0,.156,4.787,1.647,.227,1.647,BONE)
        q.b(0,.292,4.787,.47,.074,1.333,'508878')
        q.b(0,.293,4.787,1.333,.074,.47,'508878')
    else:
        small=k>=19734
        w=1.184 if small else 2.036
        _door(g,w,2.332 if small else 2.598,'53735b' if small else OAK)
        _steps(g,w+.52,z)
        if k==2206:
            _porch(g,4.2,1.944,z)


def build(p,g,levels,z):
    """Take over only the surveyed civic buildings. Ordinary streets use facades."""
    k=p['id']
    if k not in IDS:
        return False
    base,storeys,h,_,peak_level=levels[k][-5:]
    top=peak_level-base
    if k in (411,2207):
        _tower(p,g,base,top,z)
        return True
    rng=Random(k)
    station=k==1925
    wc=k>=19734
    school=2206<=k<=2209
    plaster={413:'ca8f75',414:'e9e7df',415:'e9e7df',2208:'e2ba91'}.get(k,LIME)
    parts=p['parts']
    # Angle the street elevations along the clipped exterior, including school returns.
    edges=list(orient(g,sign=-1).exterior.coords)
    lines=[LineString([a,b]) for a,b in zip(edges,edges[1:])]
    if 'door' in p:
        target=Point(p['door'])
    elif station:
        target=Point(g.bounds[0],parts[0]['y'])
    else:
        a=parts[0]
        target=Point(Frame(a['x'],a['y'],base,a['angle']).at(0,a['d']/2)[:2])
    main=min((line for line in lines if line.length>2.2),key=lambda line:line.distance(target))
    for edge in lines:
        (x,y),(u,v)=edge.coords
        w=edge.length
        wall=Frame((x+u)/2,(y+v)/2,base,atan2(v-y,u-x),'Walls')
        st=wall.sub(0,0,key='Stone')
        low=min(-.68,min(z(*wall.at(t*w,0)[:2]) for t in (-.5,0,.5))-base-.249)
        wing=station and x<9300 and u<9300 and w>20
        tone='b66a51' if wing else plaster
        wall.b(0,-.105,h/2,w,.21,h,tone,True)
        st.b(0,-.035,(low+.42)*.5,w,.253,.42-low,STONE,True)
        st.b(0,-.01,.435,w,.317,.117,SAND)
        st.b(0,0,h-.168,w,.265,.23,shade(tone,1.14))
        count=max(1,round(w/.694))
        for j in range(count):
            st.b(w*((j+.5)/count-.5),.093,.193,w/count-.017,.044,.321,shade(STONE,rng.uniform(.927,1.086)))
        if edge is main:
            centre=edge.project(target)-w/2
            _front(wall.sub(centre,0),k,z)
            if k in (413,1925):
                continue
        if wing:
            _porch(wall,w-.412,2.315,z)
        if w<2.047:
            continue
        if k==421:
            wall.sub(0,0,key='Timber').b(0,.025,3.037,w,.184,.178,OAK)
        if school or wing:
            for s in (-1,1):
                st.b(s*(w*.5-.104),.022,h/2,.206,.169,h-.248,SAND)
        bays=max(1,round(w/(3.452 if school else 3.681)))
        for j in range(bays):
            t=w*((j+.5)/bays-.5)
            width=min(w/bays-.889,1.764 if school else 1.552)
            if wc:
                width=min(.987,width)
            for floor in range(storeys):
                if edge is main and (floor==0 or k in (412,414,415) or wc):
                    if abs(t-centre)<(2 if wc else 2.958 if k in (414,415) else 2.417):
                        continue
                if station and x>9310 and u>9310 and 7102<wall.at(t,0)[1]<7116:
                    continue
                height=2.118 if wc else floor*3+1.685
                _window(wall.sub(t,0,height),width,.624 if wc else 1.664,rng.choice(GLASS),school and w/bays>3.018)
    for i,a in enumerate(parts):
        q=Frame(a['x'],a['y'],base,a['angle'],'Walls')
        w,d=a['w'],a['d']
        if (station and not i) or (not station and w<d):
            q=q.sub(0,0,0,pi/2)
            w,d=d,w
        peak=top
        if station and i==0:
            peak=9.623
        if k==412:
            peak=top-3.173
            _cupola(q,top)
        if k==2206:
            peak-=.317*i
        _roof(q,w,d,h,peak,a['color'],plaster,a['roof']=='hip' and not station)
        if k==421:
            chimney=q.sub(-2.391,1.375,0,key='Stone')
            chimney.b(0,0,8.717,.79,.673,1.714,STONE)
            chimney.b(0,0,9.622,.923,.857,.166,SAND)
    return True


def _stone_ring(p,r,thick,low,high,count,gaps,rng):
    """Tapered masonry segments. The inside faces are visible through open bays."""
    for i in range(count):
        if i in gaps:
            continue
        a=(i-.493)*tau/count
        b=(i+.493)*tau/count
        tone=rng.choice(('b9af93','aba691','a59783','c9bea5','b7ad9c'))
        def end(t,radius):
            return [(radius*sin(t),radius*cos(t),z) for z in (low,high)]
        q,Q=end(a,r)
        s,S=end(b,r)
        u,U=end(a,r-thick)
        v,V=end(b,r-thick)
        p.q(q,Q,S,s,tone,True)
        p.q(v,V,U,u,shade(tone,.79),True)
        p.q(q,u,U,Q,tone,True)
        p.q(v,s,S,V,tone,True)
        p.q(Q,U,V,S,shade(tone,1.12),True)
        p.q(q,s,v,u,shade(tone,.71))


def _ancient(p,z,bath,rng):
    r=3.74 if bath else 7.56
    n=24 if bath else 40
    # The three thresholds face the same clearing on a slope. Keep the uphill
    # perimeter above the turf without cutting a new terrace into the terrain.
    edge=max(z(*p.at(r*cos(tau*j/n),r*sin(tau*j/n))[:2]) for j in range(n))
    p=p.sub(0,0,max(0,edge+.089-p.h))
    gaps={0,1,n-1} if bath else {j for j in range(n) if j%5!=2}
    _stone_ring(p,r,.56,-1.29,2.44,n,gaps,rng)
    _stone_ring(p,r+.092,.76,2.44,2.862,n,set(),rng)
    low=p.sub(0,0,key='Stone')
    # Sunken join around the floor, level threshold against the rising hillside.
    low.rod((0,0,-1.26),(0,0,-.024),r-.427,'a59b87',n=n,solid=True)
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        low.tri((0,0,-.021),((r-.42)*cos(a),(r-.42)*sin(a),-.021),
                ((r-.42)*cos(b),(r-.42)*sin(b),-.021),'b9ae9e',True)
    _steps(p.sub(0,r-.527),2.106,z)
    if not bath:
        _stone_ring(p,r-.424,1.546,2.861,3.187,n,set(),rng)
        _stone_ring(p,r-1.997,.298,2.677,3.176,n,set(),rng)
        for j in range(17):
            a=tau*(j+1)/18
            x,y=4.276*sin(a),4.276*cos(a)
            h=rng.uniform(.323,.672)
            width=rng.uniform(.377,.592)
            t=p.sub(x,y,0,a)
            t.rod((0,0,-.074),(0,0,h-.146),width*.901,'908c7c',width*.776,7,True)
            t.rod((0,0,h-.146),(0,0,h),width,'c6b8a3',width*.937,9,True)
        return
    _stone_ring(p,2.087,.352,-.036,.391,26,set(),rng)
    water=p.sub(0,0,key='Water')
    water.rod((0,0,.276),(0,0,.299),1.776,'81b7b0',n=36)
    # Broken turf roof with a round opening above the hot pool.
    leaves=p.sub(0,0,key='Leaves')
    for i in range(n):
        u,v=tau*i/n,tau*(i+1)/n
        def pt(t,r,h):
            return (r*cos(t),r*sin(t),h)
        a,b=pt(u,r+.088,2.814),pt(v,r+.088,2.814)
        c,d=pt(v,1.462,3.512),pt(u,1.462,3.512)
        leaves.q(a,b,c,d,rng.choice(('788644','728047','7f9754')))
        low.q(pt(u,r-.46,2.719),pt(u,1.462,3.202),pt(v,1.462,3.202),pt(v,r-.46,2.719),STONE)
        low.q(c,d,pt(u,1.462,3.202),pt(v,1.462,3.202),STONE)
        for j in range(5):
            t=rng.uniform(u,v)
            s=rng.uniform(1.617,r+.046)
            x,y,h=pt(t,s,2.823+.296*(r-s))
            leaves.tri((x-.087,y,h),(x+.089,y,h),(x+.14,y-.137,h+rng.uniform(.13,.354)),'91a056')


def _pillars(x,y,z):
    for u,v,dx,dy,h in ((-4.18,1.132,.18,.074,10.617),(2.11,-1.48,3.289,.712,8.247),
                       (-3.46,5.507,9.748,.389,.017)):
        q=Frame(x+u,y+v,z(x+u,y+v),0,'Stone')
        fallen=h<1
        start=1.397 if fallen else -.53
        end=(z(x+u+dx,y+v+dy)-q.h+1.439) if fallen else h
        def at(t):
            return (dx*t,dy*t,start+(end-start)*t)
        for i in range(5):
            q.rod(at(i/5),at((i+1)/5),1.557-.019*i,shade('a49e86',1-.027*(i%3)),1.499-.019*i,13,True)
        q.rod(at(.972),at(1.023),1.559,'c0b295',1.582,13,True)
        if fallen:
            q.rod(at(.036),at(-.021),1.634,'aaa48c',1.574,13,True)


def _mill(x,y,a,water):
    # All rotor vertices are world-space. Only the timber bearing blocks are static.
    h=float(water)+2.621
    rotor=Frame(x,y,h,a,'MillWheel')
    sill=Frame(x,y,h,a,'Timber')
    sill.rod((-4.966,0,0),(-.811,0,0),.203,'6f4731',n=10)
    for s in (-1,1):
        u=s*1.444
        sill.sub(0,0,key='Stone').b(u,0,-2.446,.609,1.682,2.981,STONE,True)
        sill.b(u,0,-.481,.442,.424,1.231,OAK,True)
        sill.b(u,0,.207,.632,.646,.137,'513a2c')
    rotor.rod((-1.688,0,0),(1.683,0,0),.221,'71442d',n=12)
    def pt(u,t,r):
        return (u,r*cos(t),r*sin(t))
    for s in (-1,1):
        u=s*.934
        for j in range(24):
            a0,b0=tau*j/24,tau*(j+1)/24
            rotor.rod(pt(u,a0,3.143),pt(u,b0,3.143),.149,OAK,n=8)
            if j%3==0:
                rotor.rod((u,0,0),pt(u,a0,3.174),.098,'78472e',n=5)
                rotor.rod(pt(u,a0,2.788),pt(u,b0,3.139),.061,'c49261',n=5)
    for j in range(12):
        t=tau*j/12
        for k in range(3):
            r=2.484+.301*k
            x0,x1=-.996,.996
            tint=shade('b47a4b',1-.061*k)
            rotor.q(pt(x0,t,r),pt(x1,t,r),pt(x1,t,r+.291),pt(x0,t,r+.291),tint)
            rotor.rod(pt(x0,t,r),pt(x1,t,r),.034,'8b5532',n=4)
    return {'center':[x,h,y],'axis':[cos(a),0,sin(a)]}


def grounds(D,z,water_level=None):
    """Names and point positions come from the same revision as the surveyed houses."""
    folder=Path(D)/'地图'
    def features(name):
        return json.loads((folder/(name+'.geojson')).read_bytes())['features']
    wanted={'老石厅','三口老池子','歪柱子'}
    sites={f['properties']['name']:f['geometry']['coordinates'] for f in features('地标和店铺')
           if f['properties']['name'] in wanted}
    rng=Random(740)
    x,y=sites['老石厅']
    _ancient(Frame(x,y,z(x,y)+.372,.937,'Stone'),z,False,rng)
    x,y=sites['三口老池子']
    for dx,dy in ((-4.926,-2.99),(4.538,-2.471),(.388,5.461)):
        _ancient(Frame(x+dx,y+dy,z(x+dx,y+dy)+.251,atan2(dx,-dy),'Stone'),z,True,rng)
    _pillars(*sites['歪柱子'],z)
    fixture=next(f for f in features('小物件') if f['properties']['kind']=='waterwheel')
    x,y=fixture['geometry']['coordinates']
    water=water_level(x,y) if water_level else 41.0
    return {'sites':sites,'wheel':_mill(x,y,fixture['properties']['angle'],water)}
