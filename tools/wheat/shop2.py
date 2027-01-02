"""Luoyu. Small exterior displays use door-space metres, +Y toward the street."""
from math import atan2, cos, sin, tau, pi, dist
from shapely import orient_polygons
from shapely.geometry import Point, LineString
from mesh import Frame, shade

oak='b47c4c'
wood='78503b'
cream='fff1ce'
brick='b34d35'
iron='3a4a4e'
reed='e7b05b'
blue='4f808a'
green='51775b'
brass='c49143'


def front(p,g,levels):
    """Place displays from the door projection, never the centroid of an annex."""
    base=levels[p['id']][0]
    a=p['parts'][0]
    if 'door' not in p:
        return Frame(a['x'],a['y'],base,a['angle'],'Props').sub(0,a['d']/2)
    entry=Point(p['door'])
    if g.geom_type=='MultiPolygon':g=min(g.geoms,key=entry.distance)
    pts=list(orient_polygons(g.simplify(.056)).exterior.coords)
    edges=[LineString([b,a]) for a,b in zip(pts,pts[1:]) if dist(a,b)>1.69]
    e=min(edges,key=entry.distance)
    x,y=e.interpolate(e.project(entry)).coords[0]
    (u,v),(i,j)=e.coords
    return Frame(x,y,base,atan2(j-v,i-u),'Props')


def sit(f,x,y,z,rot=0):
    return f.sub(x,y,z(*f.at(x,y)[:2])-f.h,rot)


def rod(f,a,b,r,c,n=6):
    f.rod(a,b,r,c,n=n)


def disk(f,x,y,h,r,t,c,n=14):
    rod(f,(x,y,h),(x,y,h+t),r,c,n)


def ring(f,x,y,h,r,c,t=.014,vertical=False,n=16,span=tau):
    def pt(i):
        a=span*i/n
        return x+r*cos(a),y if vertical else y+r*sin(a),h+r*sin(a) if vertical else h
    for j in range(n):rod(f,pt(j),pt(j+1),t,c,5)


def stand(f,w,d,h,col=oak):
    for j in range(4):f.b(0,(j-1.5)*d/4,h-.032,w,d/4-.005,.064,shade(col,.91+.042*j))
    for s in (-1,1):
        for t in (-1,1):f.b((w/2-.076)*s,(d/2-.077)*t,h*.5-.093,.062,.062,h+.12,wood)
        f.b(0,s*(d/2-.078),h-.119,w-.061,.048,.116,col)


def tray(f,w=.735,d=.51,h=.223,col=oak):
    f.b(0,0,.02,w,d,.04,wood)
    for s in (-1,1):
        for t in (-1,1):f.b(s*(w/2-.026),t*(d/2-.026),h/2,.034,.034,h,wood)
        for j in range(3):
            f.b(0,s*d/2,h*(j+.5)/3,w,.024,h*.271,col)
            f.b(s*w/2,0,h*(j+.5)/3,.025,d,h*.271,col)


def fruit(f,kind):
    tray(f)
    for i in range(5):
        for j in range(3):
            u=f.sub((i-2)*.133,(j-1)*.152,.214+.026*sin(2*i+j))
            if kind==2:
                for s in (-1,1):
                    u.ball(.03*s,0,0,.038,brick if i%2 else '8a3039')
                    rod(u,(.03*s,0,.021),(0,.023,.109),.004,green,4)
            else:
                u.ball(0,0,0,.068,'b8bd52' if kind else 'dc5733',1,1.12,7)
                if kind:u.ball(0,0,.048,.047,'c1c758',1,1.19)
                rod(u,(0,0,.068),(.017,0,.126 if kind else .098),.007,wood,4)


def firehouse(f,s=1):
    # Equipment belongs against the longer wall return, away from the gate.
    t=f.sub(1.844*s,.35)
    stand(t,1.219,.365,.286,wood)
    for x in (-.39,0,.39):
        t.rod((x,0,.286),(x,0,.633),.109,brick,.172,14)
        disk(t,x,0,.632,.15,.007,'723d2e')
        ring(t,x,0,.624,.17,iron)
        ring(t,x,0,.623,.154,iron,.009,True,10,pi)
    rod(f,(0,0,2.901),(0,.479,2.901),.035,wood)
    f.rod((0,.412,2.563),(0,.412,2.906),.181,brass,.063,14)
    ring(f,0,.412,2.567,.19,brass,.026)
    f.ball(0,.412,2.51,.063,iron)


def feather(f,x,y,h,r,lean):
    def pt(i,s):
        t=i/12
        width=.148*sin(t*pi)**.71*(1.1-.35*t)
        if i in (4,8) and s>0:width*=.45
        return x+r*(t*lean+.089*t*t+s*width),y-.026*abs(s),h+t*r
    for j in range(12):
        for s in (-1,1):
            f.q(pt(j,0),pt(j,s),pt(j+1,s),pt(j+1,0),'fffaf0' if s>0 else 'd7e4eb')
    rod(f,(x-r*.118*lean,y,h-r*.118),pt(9,0),.009,'e4c99d',5)


def birdhouse(t,col):
    t.b(0,0,.94,.071,.079,2.18,wood)
    t.b(0,0,2.109,.349,.312,.416,col)
    t.tri((-.173,.155,2.31),(.173,.155,2.31),(0,.155,2.514),col)
    for s in (-1,1):
        t.q((0,-.22,2.515),(0,.22,2.515),(.24*s,.22,2.253),(.24*s,-.22,2.253),brick)
        rod(t,(0,.22,2.515),(.24*s,.22,2.253),.022,cream)
    rod(t,(0,.143,2.164),(0,.172,2.164),.072,'473128',14)
    rod(t,(0,.16,2.014),(0,.299,2.014),.017,wood)


def loose_quill(t,length):
    # Slightly cupped vanes leave the ochre shaft visible on the ground.
    def pt(i,side):
        u=i/8
        return (length*(u-.34),length*(.13*u*u+side*.152*sin(pi*u)**.71),
                .012+.029*u*u+.012*abs(side)*sin(pi*u))
    for i in range(8):
        rod(t,pt(i,0),pt(i+1,0),.0038,'d9bf89',4)
        for s in (-1,1):
            t.q(pt(i,0),pt(i,s),pt(i+1,s),pt(i+1,0),'fffbf0' if s<0 else 'dfe7e8')
    rod(t,(-.47*length,0,.011),pt(0,0),.004,'d9bf89',4)


def orchard_ladder(t):
    # Narrow crown for getting in between the fruit branches.
    def rail(u,s):return (.353*s*(1-.49*u),.61*(1-u),2.47*u-.077)
    for s in (-1,1):
        rod(t,rail(0,s),rail(1,s),.032,oak)
        rod(t,rail(.93,s),rail(.968,s),.036,blue)
    for i in range(8):
        u=.097+.108*i
        rod(t,rail(u,-1),rail(u,1),.024,wood)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (2022,2255,2452,12243,12252,13657,13662,13665):return
    f=front(p,g,levels)
    if k==2022:
        # Goose quill on a blue oval. Keep the display baskets below the sills.
        f.ball(0,.167,2.708,.699,blue,.116,.394,18)
        feather(f,-.382,.27,2.557,.332,1.86)
        for x in (2.61,5.86,9.154):
            t=sit(f,x,.596,z)
            t.rod((0,0,0),(0,0,.319),.19,oak,.289,16)
            for j in range(5):ring(t,0,0,.068*j+.048,.213+.019*j,reed,.016)
            for j in range(9):
                feather(t,.14*sin(j*2.4),.13*cos(j*2.4),.279,.351+.057*cos(j+x),.674*sin(j*2.4))
            ring(t,0,0,.394,.148,blue,.022)
        birdhouse(sit(f,4.176,.333,z),cream)
        for x,y,a,l in [(2.146,.978,.336,.213),(6.421,1.021,2.41,.164),(6.633,1.342,-.702,.187)]:
            loose_quill(sit(f,x,y,z,a),l)
    elif k==2255:
        birdhouse(sit(f,-7.039,.706,z),blue)
        birdhouse(sit(f,6.145,.639,z),cream)
    elif k==2452:firehouse(f,-1)
    elif k in (12243,13657):
        t=sit(f,-2.708,.662,z)
        stand(t,2.555,.622,.528,blue)
        for i in range(3):fruit(t.sub((i-1)*.813,0,.528,.025*sin(i)),i)
        if k==13657:
            orchard_ladder(sit(f,1.586,.028,z))
        else:
            f.ball(0,.235,2.708,.232,brick,.48,1.035,12)
            rod(f,(0,.233,2.873),(.06,.23,3.006),.023,wood)
            f.ball(.139,.233,2.955,.126,green,.24,.35)
    elif k==12252:
        t=sit(f,-2.461,.646,z)
        stand(t,2.053,.716,.608,brick)
        t.b(0,0,.619,1.986,.668,.017,cream)
        for i in range(4):
            for j in range(2):
                u=t.sub((i-1.5)*.468,(j-.5)*.342,.691,.096*sin(i+j))
                u.ball(0,0,0,.205,reed,.739,.376,10)
                for dx in (-.093,0,.093):
                    rod(u,(dx-.041,-.066,.056),(dx+.033,.066,.057),.015,cream)
        f.ball(0,.212,2.742,.444,'d69344',.283,.462,16)
        for i in (-1,0,1):rod(f,(.196*i-.068,.329,2.83),(.196*i+.055,.329,2.641),.023,cream)
    else:
        t=sit(f,-1.953,.632,z)
        stand(t,1.527,.691,.574)
        for j in range(5):
            x=(j-2)*.265
            disk(t,x,0,.581,.109,.236 if k==13662 else .384,brick if k==13662 else 'da9636')
            disk(t,x,0,.807 if k==13662 else .952,.118,.038,cream)


def steam(f,x,y,h,r=.124,count=6):
    t=f.sub(x,y,h,key='Steam')
    for j in range(count):
        t.ball(.52*j*r,.28*r*sin(j),r*(1+1.39*j),r*(1+.129*j),'f9eee1',1,1.124,8)


def fixture(p,f):
    # Awning axes use the survey symbol's negative Y as the pavement side.
    scale=p.get('scale',1.)
    if p['kind']=='chimney':
        t=f.sub(0,0,key='Stone')
        top=10.5*scale
        disk(t,0,0,-.62,1.24*scale,1.85,'98765a',24)
        t.rod((0,0,1.23),(0,0,top),.89*scale,'b25f40',.52*scale,28)
        for h in (1.32,top-.62,top-.168):
            disk(t,0,0,h,(.97 if h<2 else .613)*scale,.174,'714a37',24)
        disk(t,0,0,top,.445*scale,.02,'483a32',24)
        steam(t,0,0,top,.344,10)
        return
    if p['kind'] not in ('awning','awning_g'):return
    w,d=5.*scale,1.6*scale
    color=green if p['kind']=='awning_g' else 'd07543'
    count=round(w/.423)
    for i in range(count):
        a=w*(i/count-.5)
        b=a+w/count
        tone=color if i%2==0 else cream
        f.q((a,.284,3.012),(b,.284,3.012),(b,-d,2.544),(a,-d,2.544),tone)
        for j in range(6):
            def pt(k):return a+(b-a)*k/6,-d,2.456-.089*sin(k*pi/6)
            u,v=pt(j),pt(j+1)
            f.q(u,v,(v[0],-d,2.546),(u[0],-d,2.546),tone)
    for s in (-1,1):
        x=s*(w*.5-.062)
        rod(f,(x,.286,2.883),(x,-d,2.522),.034,wood)
        rod(f,(x,.238,2.123),(x,-d*.76,2.553),.022,iron)
    rod(f,(-w/2,-d,2.539),(w/2,-d,2.539),.031,oak)
