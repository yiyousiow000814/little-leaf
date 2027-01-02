"""Town shop displays and the surveyed awnings and market stalls.

The architecture pass owns walls, doors and access steps. All shop displays
use its exact front wall and sill axes. Fixtures arrive in world coordinates.
"""
import json
from math import atan2,cos,dist,pi,sin
import shapely as sh
from shapely.geometry import Point,LineString,shape
from mesh import Frame,shade
import architecture
from trades_stock import (bread,bucket,box,chair,disk,face,fish,jug,paint,
                          rim,rod,seat,wood,oak,brown,cream,iron,brass,red,
                          green,teal,blue)
from trades_show import clockmaker,florist,joiner,on_grade

_tents={}
_vendors={}
_canvas=('b5573f','4f7358','46627f','c99a45','7d5a6d','4d8183','8a6446','c9beab','474b51')


def setup(D):
    """Match mapped fabrics to actual walls and clear door/party-wall edges."""
    def read(n):return json.loads((D/'地图'/n).read_bytes())
    _tents.clear()
    _vendors.clear()
    for ft in read('地标和店铺.geojson')['features']:
        p=ft['properties']
        if p['name'] in ('葱伯的菜','鱼婶的鱼','麦香的面包','桂圆的糖水','青芽的花'):
            _vendors[tuple(ft['geometry']['coordinates'])]=p['name']
    levels={k:l for k,*l in read('房子高度.json')['房子']}
    edges=[]
    owners=[]
    for ft in read('房子.geojson')['features']:
        p=ft['properties']
        g=shape(ft['geometry'])
        for geom in sh.get_parts(sh.orient_polygons(g.simplify(.056))):
            pts=list(geom.exterior.coords)
            for a,b in zip(pts,pts[1:]):
                if dist(a,b)>1.65:
                    edges.append(LineString([b,a]))
                    owners.append(p)
    idx=sh.STRtree(edges)
    for ft in read('小物件.geojson')['features']:
        p=ft['properties']
        kind=p['kind']
        small=kind.startswith('st_') and p.get('scale',1)<.75
        if not small and not kind.startswith(('awl_','aws_','awning')):continue
        xy=tuple(ft['geometry']['coordinates'])
        pt=Point(xy)
        angle=p.get('angle',0.)
        candidates=idx.query(pt,predicate='dwithin',distance=2.6)
        def score(i):
            a,b=edges[i].coords
            error=abs(sin(atan2(b[1]-a[1],b[0]-a[0])-angle))
            return edges[i].distance(pt)+2.3*error+(.34 if not architecture.is_shop(owners[i]) else 0.)
        if not len(candidates):continue
        i=min(candidates,key=score)
        edge=edges[i]
        k=owners[i]['id']
        (a,b),(x,y)=edge.coords
        yaw=atan2(y-b,x-a)
        offset=edge.project(pt)
        w=(1.56 if small else (3.5 if kind.startswith('aws_') else 5.)*p.get('scale',1.))
        w=min(w,edge.length-.14)
        u=max(.064+w/2,min(offset,edge.length-.064-w/2))
        if small:
            # Counter-only stalls use the wall-side half of the marker,
            # leaving a clear route past the shop. Never sit across a door.
            door=owners[i].get('door')
            if door and edge.distance(Point(door))<.35:
                at=edge.project(Point(door))
                left,right=(.067,at-.93) if offset<at else (at+.93,edge.length-.067)
                if right-left<.705:left,right=max([(.067,at-.93),(at+.93,edge.length-.067)],key=lambda p:p[1]-p[0])
                w=min(w,max(.69,right-left))
                u=max(left+w/2,min(offset,right-w/2))
        _tents[xy]=(*edge.interpolate(u).coords[0],levels[k][0],yaw,w,k)


def awning(t,w,c,seed):
    # Cotton sags between the roller and the front rod. Some fabric is
    # sun-faded on the hanging lip only.
    count=max(4,round(w/.412))
    for i in range(count):
        x=w*(i/count-.5)
        dx=w/count
        tone=shade(c,.93+.064*sin(seed)) if i%2==0 else ('f6edd6' if seed%3 else shade(c,.744))
        def at(x,r):return (x,.033+1.166*r,3.006-.464*r-.066*sin(r*pi)-.035*(1-(2*x/w)**2))
        for a,b in ((0,.46),(.46,1)):
            t.q(at(x,a),at(x+dx,a),at(x+dx,b),at(x,b),tone)
        for j in range(4):
            def edge(v):
                u,y,h=at(x+v*dx/4,1)
                return u,y+.03,h-.087-.059*sin(v*pi/4)
            t.q(at(x+j*dx/4,1),at(x+(j+1)*dx/4,1),edge(j+1),edge(j),shade(tone,1.046))
    for s in [-1,1]:
        x=s*(w*.5-.063)
        rod(t,(x,.021,2.191),(x,1.179,2.501),.024,iron,5)
        rod(t,(x,1.178,2.511),(x,.039,2.941),.024,iron,5)
    rod(t,(-w*.5,1.156,2.493),(w*.5,1.156,2.493),.025,brown,5)


def cloth(t,seed):
    for j in range(4):
        c=paint[(seed+j)%7]
        t.b(0,0,.034+.064*j,.467,.382,.061,c,rot=.02*cos(seed+j))
        t.b(-.135,.194,.034+.064*j,.021,.011,.06,cream)


def fare(t,kind,i,seed):
    if kind in ('veg','fruit','bread','fish'):
        box(t,kind,i+seed)
    elif kind=='cloth':cloth(t,seed+i)
    elif kind=='hot':
        disk(t,0,0,0,.196,.093,brown)
        t.rod((0,0,.092),(0,0,.32),.134,iron,.223,13)
        disk(t,0,0,.312,.203,.012,'b9673a',13)
        for j in range(6):t.ball(.12*cos(j),.119*sin(j),.328,.031,cream if j%2 else green,1,.631,5)
        for s in [-1,1]:rim(t,s*.214,0,.292,.063,iron,.013,9,True)
        t.sub(0,0,key='Steam').ball(0,0,.56,.092,'f5ead2',1,2.319,7)
    elif kind=='junk':
        if i==1:jug(t,.32,.164,'87a5a0')
        elif i==0:
            t.b(0,0,.16,.491,.322,.31,'784025')
            face(t,-.08,.184,.16,.111,.036,iron,14)
            for j in range(5):t.b(.126,.165,.094+.031*j,.116,.012,.013,brass)
        else:
            t.b(0,0,.108,.39,.318,.194,blue if i==2 else wood)
            t.b(0,0,.222,.402,.33,.038,oak)
            t.b(0,.17,.19,.061,.023,.061,brass)
    elif kind=='pickle':
        jug(t,.37,.174,[teal,red,oak,green][i])
        disk(t,0,0,.361,.106,.043,cream)
    elif kind=='spice':
        t.rod((0,0,0),(0,0,.232),.169,'aa8251',.248,11)
        t.rod((0,0,.232),(0,0,.405),.23,['b5442d','dc8836','693d23','968544'][i],.023,11)
        rod(t,(.06,0,.317),(.179,.092,.503),.014,wood)
    elif kind=='lamp':
        disk(t,0,0,0,.116,.066,brown)
        t.sub(0,0,key='PorchLight').ball(0,0,.183,.111,'ffd577',1,1.281,7)
        t.rod((0,0,.293),(0,0,.381),.144,paint[i],.061,10)
        rim(t,0,0,.39,.096,brass,.012,8,True,pi)
    elif kind=='bloom':bucket(t,['ed857e','ffd349','edb6b2','e9e6ed'][i],seed+i,False)
    elif kind=='sweet':
        for j in [-1,1]:
            t.rod((j*.104,0,0),(j*.104,0,.125),.061,cream,.094,10)
            disk(t,j*.104,0,.123,.083,.009,'9a482e')
            for k in range(5):t.ball(j*.104+.049*sin(k*2.4),.043*cos(k*2.4),.134,.016,'eecb94',1,.62,4)


def market(f,kind,scale,seed,vendor):
    w=3*scale
    d=1.2*scale
    c=_canvas[(seed+3)%8]
    for s in [-1,1]:
        x=(w*.5-.116)*s
        for q in [-1,1]:
            y=q*(d-.139)
            f.b(x,y,1.074,.083,.083,2.507,wood)
            rod(f,(x,y,1.924),(x-.351*s,y,2.302),.03,oak)
            rod(f,(x,y,2.267),(x,0,2.695),.049,wood)
        f.b(0,s*(d-.131),2.278,w-.134,.073,.082,oak)
    for i in range(9):
        col=c if i%2 else ('edddb5' if seed%3 else shade(c,.86))
        for s in [-1,1]:
            def pt(j,u):return ((j/9-.5)*w,d*s*u,2.729-.424*u-.076*sin(pi*u)-.05*sin(pi*j/9))
            for a,b in [(0,.53),(.53,1)]:
                f.q(pt(i,a),pt(i+1,a),pt(i+1,b),pt(i,b),col)
            f.q(pt(i,1),pt(i+1,1),((i+.871-4.5)*w/9,d*s,2.109),((i+.09-4.5)*w/9,d*s,2.109),col)
    f.b(0,d-.51,.392,w-.406,.623,.864,wood,True)
    for j in range(13):f.b((j-6)*(w-.39)/13,d-.193,.415,(w-.41)/13-.007,.041,.793,shade(oak,.874+.103*sin(1.24*j)))
    f.b(0,d-.51,.855,w-.328,.688,.073,'d8ab77')
    f.b(0,-d+.297,.611,w-.448,.391,.067,oak)
    for s in [-1,1]:f.b(s*(w/2-.309),-d+.307,.297,.079,.381,.736,wood)
    n=3 if scale<.97 or seed%5==1 else 4
    for i in range(n):
        t=f.sub((i-(n-1)/2)*(w-.375)/n,d-.471,.893)
        fare(t,kind,i,seed)
    back=f.sub(0,-d+.337,.648)
    if vendor=='鱼婶的鱼':
        for j in range(3):fish(back.sub(0,.079*(j-1)),blue,.26)
    elif vendor=='麦香的面包':bread(back,'69412d',3)
    elif vendor=='葱伯的菜':
        for j in range(12):rod(back,(-.24,(j-6)*.019,.02),(.21,(j-6)*.029,.118),.014,'588649',4)
        back.b(0,0,.071,.048,.289,.061,cream)
    elif vendor=='桂圆的糖水':jug(back,.42,.168,'96452c')
    elif vendor=='青芽的花':bucket(back,cream,4,True)
    else:
        for i in range(2+seed%3):back.b(-.6+.502*i,0,.126,.382,.31,.247,shade(oak,1-.081*i))
    if seed%3!=0:
        x=.781 if seed%2 else -.781
        rod(f,(x,d-.164,2.283),(x,d-.164,2.013),.012,iron)
        f.sub(0,0,key='PorchLight').ball(x,d-.164,1.955,.113,'ffcf7b',1,1.38,8)


def fixture(p,f):
    kind=p['kind']
    xy=f.x,f.y
    seed=round(f.x*11+f.y*17)
    if kind=='sr_flower':return True  # The mapped lean-to is the florist's facade.
    if kind=='cafesign':
        for s in [-1,1]:f.b(.361*s,0,.509,.059,.063,1.171,wood)
        f.b(0,0,.857,.835,.095,.628,'28583d')
        for a in [0,pi]:cup(f.sub(0,.0,.893,a))
        return True
    if kind.startswith(('awl_','aws_','awning')):
        x,y,h,a,w,k=_tents.get(xy,(*xy,f.h,f.a,3.5,0))
        col=_canvas[int(kind[-1])] if kind[-1].isdigit() else {'awning_g':green,'awning_b':blue}.get(kind,red)
        awning(Frame(x,y,h,a,'Props'),w,col,seed)
        return True
    if not kind.startswith('st_'):return False
    scale=p.get('scale',1.)
    if xy in _tents:
        x,y,h,a,w,k=_tents[xy]
        t=Frame(x,y,f.h,a,'Props').sub(0,.806)
        seat(t,w,.714,oak)
        n=2 if w>1.29 else 1
        for i in range(n):fare(t.sub((i-(n-1)*.5)*.653,0,.715),kind[3:],i,seed)
    else:market(f,kind[3:],scale,seed,_vendors.get(xy))
    return True


def cup(t):
    t.b(0,.071,-.116,.439,.031,.024,cream)
    t.q((-.202,.082,.073),(.146,.082,.073),(.093,.082,-.083),(-.133,.082,-.083),cream)
    rim(t,.151,.078,.019,.066,cream,.014,11,True)
    for s in [-1,1]:
        t.tri((-.017,.087,.106),(.132*s,.087,.158),(.079*s,.087,.207),cream)


def volumes(t,w,k):
    n=max(1,int(w/.083))
    for i in range(n):
        h=.241+.096*sin(k+i*7.41)
        x=(i-(n-1)/2)*.083
        t.b(x,0,h*.5,.078,.193,h,paint[(i+k)%7])
        if (i+k)%4==0:t.b(x,.099,h*.748,.067,.006,.019,cream)


def shade_lamp(t,r,c):
    disk(t,0,0,0,r*.618,.027,brown,8)
    disk(t,0,0,.018,.013,r*2.152,brass,6)
    t.sub(0,0,key='PorchLight').ball(0,0,r*1.73,r*.501,'ffe5aa',1,1.228,7)
    t.rod((0,0,r*1.751),(0,0,r*2.65),r,c,r*.44,10)


def tabletop(t,w,h=.806):
    for i in range(4):t.b(0,(i-1.5)*.141,h-.032,w,.136,.064,shade(oak,.918+.059*i))
    for s in [-1,1]:
        for v in [-1,1]:t.b(s*(w/2-.073),v*.192,(h-.056)/2,.062,.062,h-.039,wood)
        t.b(0,.181*s,h-.129,w-.087,.041,.127,brown)


def umbrella(t,seed):
    p=t.sub(0,0,0,.381*seed)
    rod(p,(0,0,.018),(0,0,.792),.014,brown)
    for i in range(8):
        a=i*pi/4
        p.tri((0,0,.009),(.089*cos(a),.089*sin(a),.63),(.089*cos(a+pi/4),.089*sin(a+pi/4),.63),
              paint[seed%7] if i%2 else shade(paint[seed%7],.826))
    disk(p,0,0,.395,.07,.039,cream,8)
    rim(p,.058,0,.791,.058,wood,.014,7,True,pi)


def workshop(f,a,k,use,z):
    left,right=a['left']+.404,a['right']-.404
    s=1 if right>=-left else -1
    x=(right if s>0 else left)*.613
    w=min(2.04,max(.752,abs(x)*1.13))
    t=f.sub(x,-.763)
    if k==17421:
        for j in range(3):chair(f.sub(-3.914+j*1.133,-.597+.311*j,0,-.101+j*.168),[wood,red,oak][j],1.03,j+1)
        chair(on_grade(f,-3.543,.454,z,.196),green,.942,1)
        chair(on_grade(f,-1.197,.479,z,-.186),oak,.961,0)
        return
    tabletop(t,w)
    if k==17420:
        for i in range(5):
            x1=right-.178-.135*i
            rod(f,(x1,-.172,.023),(x1-.129,-.759,1.63+.686*sin(i*2.54)),.096,
                [wood,oak,'cc995c'][i%3],4)
        for j in range(4):
            t.b(.041*sin(j*2),0,.869+j*.116,w*.881,.348,.108,shade(oak,.789+.054*j))
        rod(t,(-.239,.23,1.304),(.442,.21,1.28),.028,brown)
        t.b(.432,.21,1.291,.074,.232,.076,iron)
    elif k==17422:
        t.b(0,-.183,1.415,w,.096,1.185,wood)
        for j in range(10):
            q=t.sub((j%5-2)*.299,-.093,1.291+.491*(j//5))
            rim(q,0,0,.033,.072,brass,.019,10,True)
            rod(q,(0,0,-.036),(0,0,-.209),.017,brass)
            for u in range(j%3+1):q.b(.024,0,-.182+.041*u,.056,.033,.025,brass)
    elif k==17424 or use=='旧书店':
        volumes(t.sub(-.264,0,.806),w-.594,k)
        for j in range(6):t.b(w*.354,0,.824+j*.039,.318,.202,.033,paint[j],rot=.162*cos(j))
    elif k==17426:
        for j in range(3):
            q=t.sub((j-1)*.48,0,.824,.137*sin(j*1.78))
            q.ball(0,0,.203,.217,[wood,'a24d2c',oak][j],.464,1.04,10)
            q.ball(0,0,.472,.159,oak,.622,1.167,9)
            q.b(0,0,.686,.092,.083,.674,brown)
            face(q,0,.108,.345,.082,.031,brown,13)
            for s1 in [-1,1]:
                rod(q,(s1*.018,.107,.178),(s1*.016,.071,1.03),.004,cream,4)
                q.b(.056*s1,0,.984,.043,.024,.026,brass)
    elif k==17429:
        for j in range(6):umbrella(t.sub((j-2.5)*.261,0,.805),j)
    elif k==429 or use=='修理铺':
        t.b(0,-.174,1.382,w*.974,.08,1.21,'67706a')
        for i in range(6):
            u=(i-2.5)*w*.141
            rod(t,(u,-.116,1.764),(u,-.107,1.132+.133*sin(i)),.026,paint[i])
            t.b(u,-.103,1.769,.14,.077,.056,iron)
        t.b(.127,.066,.952,.533,.3,.293,blue)
        face(t,.057,.231,.95,.114,.033,iron)
        face(t,.286,.231,.95,.033,.034,brass)
    else:
        for s1 in [-1,1]:t.b(s1*(w/2-.037),-.191,1.106,.066,.078,1.017,wood)
        t.b(0,-.064,1.556,w,.376,.051,oak)
        for i in range(4):
            for h in [.81,1.582]:
                q=t.sub((i-1.5)*w*.23,-.046,h)
                jug(q,.424+.104*sin(i*3.868),min(.166,w*.092),paint[(k+i)%7])
        if k==17419:
            p=on_grade(f,3.743,.518,z)
            tabletop(p,1.292,.516)
            for j in range(3):jug(p.sub((j-1)*.381,0,.516),.415+.133*cos(j*4),.154,[teal,red,oak][j])
    q=f.sub(-s*.845,-2.269)
    seat(q,1.162,.467,wood)
    f.sub(0,0,key='PorchLight').ball(x,-.792,2.219,.125,'ffe5ae',1,1.353,8)
    rod(f,(x,-.792,2.331),(x,-.792,2.873),.013,iron)


def costumer(t,w,seed):
    for i in range(3):
        q=t.sub((i-1)*w*.324,0)
        disk(q,0,0,0,.044,.144+.102*cos(i*3),brass,6)
        q=q.sub(0,0,.144+.102*cos(i*3))
        rod(q,(0,0,.03),(0,0,.956),.011,brass)
        q.b(0,0,.024,.226,.193,.048,oak)
        q.ball(0,0,.748,.136,cream,.682,1.398,7)
        c=paint[(seed+i)%7]
        q.rod((0,0,.193),(0,0,.721),min(.223,w*.157),c,.081,8)
        disk(q,0,0,.58,.125,.041,brown,9)


def shop_window(t,w,use,k,seed):
    # A narrow bay never receives the same amount of stock as a picture window.
    c=paint[seed%7]
    if k==857:
        for i in range(3):
            q=t.sub((i-1)*.431,0,0,.167*sin(seed+i))
            leather=[brown,'8c522d','6c4243'][i]
            q.ball(0,0,.027,.172,iron,.511,.146,8)
            q.ball(-.021,0,.081,.149,leather,.547,.426,8)
            q.rod((.066,0,.084),(.066,0,.219),.083,leather,.068,10)
            disk(q,.066,0,.218,.053,.008,brown)
            for j in range(3):rod(q,(-.044+.022*j,-.059,.134),(-.048+.022*j,.061,.133),.006,cream,4)
    elif k==1000:
        volumes(t.sub(-.506,0),.717,seed)
        cloth(t.sub(.075,0),seed)
        q=t.sub(.559,0)
        disk(q,0,0,0,.132,.032,wood)
        rod(q,(0,0,.03),(0,0,1.128),.018,brass)
        q.rod((0,0,.203),(0,0,.627),.249,blue,.127,10)
        q.ball(0,0,.804,.176,cream,.789,1.338,9)
        for i in [-1,1]:rod(q,(0,.156,.735),(.114*i,.094,.951),.018,blue,6)
    elif k==13296:
        for j in [-1,1]:
            rod(t,(-.463*j,0,.033),(.527*j,0,1.507),.028,oak)
            q=t.sub(0,0,0,0 if j==1 else pi)
            q.q((.283,.043,1.15),(.435,.043,1.554),(.626,.043,1.478),(.346,.043,1.092),wood)
            q.q((.435,.043,1.554),(.479,.043,1.646),(.677,.043,1.561),(.626,.043,1.478),teal)
        rim(t,0,.148,.455,.357,red,.094,22,True)
        rim(t,0,.148,.455,.415,cream,.014,22,True)
    elif k==17432:
        for i in range(3):
            q=t.sub((i-1)*.522,0)
            disk(q,0,0,0,.164,.029,brass)
            disk(q,0,0,.025,.043,.115+.057*i,oak)
            q=q.sub(0,0,.138+.057*i)
            disk(q,0,0,0,.215,.019,cream)
            disk(q,0,0,.02,.191,.126,['ae6652','e7b171','754737'][i],16)
            disk(q,0,0,.081,.192,.023,cream,16)
            disk(q,0,0,.142,.195,.026,cream,16)
            for j in range(7):q.ball(.117*cos(j*.898),.117*sin(j*.898),.192,.041,red if i%2 else 'b34f48',1,1.072,6)
    elif use=='旧书店':
        for i in range(2):
            volumes(t.sub(0,0,i*.413),min(w,.99),seed+i)
            if i:t.b(0,0,.38,min(w,1.139),.263,.059,wood)
    elif use=='花店':
        bucket(t,c,seed,False)
    elif use=='服装店' or k==17400:
        costumer(t,w,seed)
    elif k==17431:
        for i in range(3):shade_lamp(t.sub((i-1)*.462,0),.161+.049*sin(2*i),paint[(i+seed)%7])
    elif k in (17402,17434) or use=='修理铺':
        t.b(0,0,.231,.631,.31,.424,'795538' if k!=17402 else iron)
        face(t,0,.211,.24,.141,.066,brass,13)
        face(t,0,.254,.24,.114,.082,iron if k!=17434 else blue,13)
        for i in range(4):t.b(.219,.167,.137+.062*i,.084,.026,.041,cream)
        t.b(-.143,0,.478,.199,.17,.074,brown)
        if k==17434:rod(t,(.193,0,.43),(.332,0,1.121),.012,iron)
    elif k in (17414,17415,17416,2268,2271) or use in ('面包店','点心铺','水果铺','甜点店'):
        kind='fish' if k==17416 else 'veg' if k in (17415,2268,2271) else 'fruit' if use=='水果铺' else 'bread'
        for i in range(1+int(w>1.387)):
            box(t.sub((i-.5)*.694 if w>1.387 else 0,0,.012),kind,seed+i)
    elif k in (17405,17418) or use in ('药铺','理发店'):
        for j in range(2):
            t.b(0,0,.154+j*.484,min(w,1.246),.331,.049,wood)
            for i in range(4):
                q=t.sub((i-1.5)*min(.254,w*.22),0,.181+j*.484)
                r=min(.094,w*.093)
                jug(q,.294+.037*sin(i),r,paint[(seed+i)%7],7)
                disk(q,0,0,.114,r*1.01,.075,cream,8)
    elif k==17436:
        for j in range(1 if w<1.061 else 2):cloth(t.sub((j-.5)*.556 if w>=1.061 else 0,0),seed+j)
    elif use in ('茶馆','餐厅','小吃铺','早餐店','甜点店','咖啡馆') or k in (485,707,770,1038,1459,1499,13297):
        for j in [-1,1]:
            p=t.sub(min(.301,w*.261)*j,0)
            disk(p,0,0,.012,.137,.023,c)
            p.rod((0,0,.039),(0,0,.207),.082,cream,.132,10)
            disk(p,0,0,.207,.117,.008,'8b4b2f',10)
            rim(p,.129,0,.143,.059,cream,.013,8,True)
        if w>1.24:shade_lamp(t.sub(0,-.147),.123,green)
    elif k in (17399,427,869,924,13326,16586) or use in ('文具店','房屋行'):
        for j in range(4):
            t.b(.07*cos(j),0,.045+.081*j,.446,.319,.078,paint[(seed+j)%7],rot=.194*sin(j+seed))
        if w>1.214:
            disk(t,-.425,0,0,.096,.184,c,8)
            for j in range(6):rod(t,(-.431,0,.079),(-.521+.041*j,.024*cos(j),.411+.061*sin(j)),.013,paint[j],4)
    elif k==1156:
        t.b(0,0,.426,1.11,.37,.844,brown)
        for j in range(17):
            x=(j-8)*.061
            t.b(x,.211,.575,.058,.173,.036,cream)
            if j%7 not in (2,6):t.b(x+.029,.185,.609,.027,.119,.028,iron)
    elif '伞' in use:
        for i in range(3):umbrella(t.sub((i-1)*.217,0),i+seed)
    else:
        if seed%3==1:cloth(t,seed)
        elif seed%3==0:
            for j in (-1,0,1):
                q=t.sub(min(.293,w*.314)*j,0)
                jug(q,.411+.128*sin(j+seed),min(.111,w*.143),paint[(seed+j)%7],8)
        else:
            for j in range(3):t.b(.031*j,0,.086+.171*j,.46-.052*j,.289,.162,paint[(j+seed)%7])


def build(p,g,levels,z):
    if not architecture.is_shop(p):return False
    data=architecture.frontage(p,g,levels)
    k=p['id']
    f=data['f'].sub(0,0,key='Props')
    use=p.get('use','')
    if k==17441:clockmaker(f)
    elif k==17446:florist(f,z)
    elif k==17447:joiner(f,z)
    elif data['open']:workshop(f,data,k,use,z)
    else:
        bays=sorted(data['bays'],key=lambda v:v[1]-v[0],reverse=True)
        for j,(a,b) in enumerate(bays):
            w=b-a-.152
            if w<.574:continue
            if j>0 and k%3==0 and not p.get('name'):continue
            t=f.sub((a+b)/2,-.409,.568)
            t.b(0,-.058,-.287,w+.107,.764,.568,shade(data['color'],.773))
            t.b(0,-.058,-.027,w+.132,.789,.054,'ca9866')
            if j==0:
                t.b(0,-.077,1.909,min(1.329,w),.161,.24,wood)
                t.sub(0,0,key='PorchLight').b(0,-.077,1.793,min(1.287,w-.033),.134,.021,'fdd497')
            if w<1.181 and (use in ('服装店','洗衣店','甜点店','钢琴教室') or k==17432):
                volumes(t,w,k)
            else:shop_window(t,w,use,k,k+5*j)
        if k in (17414,17415,17416):
            # Keep the garage, street barrel and the mapped stall clear.
            x={17414:-3.417,17415:-1.672,17416:1.779}[k]
            t=on_grade(f,x,.492,z)
            seat(t,1.141,.642,wood)
            kind={17414:'bread',17415:'veg',17416:'fish'}[k]
            box(t.sub(0,0,.642),kind,k)
        if k in (17369,17399,17405,17418,992):
            t=f.sub(0,.176,2.638)
            t.b(0,-.076,0,.867,.132,.465,shade(data['color'],.764))
            t.b(0,-.059,.231,.912,.142,.033,oak)
            if k==17369:cup(t.sub(0,-.063))
            if k==17399:
                t.b(0,0,0,.548,.036,.326,cream)
                for s in [-1,1]:rod(t,(s*.272,.033,.139),(0,.033,-.034),.014,red)
            if k in (17418,992):
                for s in [-1,1]:t.b(0,0,0,.391 if s==1 else .131,.068,.391 if s==-1 else .131,cream)
            if k==17405:
                for i in [-1,1]:
                    rod(t,(-.143*i,0,-.109),(.173*i,0,.187),.023,cream)
                    rim(t,-.162*i,0,-.149,.072,cream,.016,12,True)
    return True
