"""Seaside shops: window stock, low street displays, marine canvas and gear.
All lengths in metres, +Y faces customers, +Z points up.
"""
import json
from math import atan2, cos, sin, pi, tau, dist
import shapely as sh
from shapely.geometry import Point, Polygon, shape

from mesh import Frame, shade
import coast_homes as houses
from trades_stock import (box, bread, bucket, disk, face, fish, jug, leaf, rim,
                          rod, seat)

KINDS={'awning','awning_b','awning_g','sr_net','prop','rodrow'}
KINDS.update(f'aw{size}_{j}' for size in 'ls' for j in range(8))
ink='314856'
blue='2f6f86'
red='b44e38'
cream='f9edd1'
sun='eab449'
sea='4d917f'
sand='d9aa77'
wood='935f42'
indigo='375776'
pink='e58b76'
linen='eadbbd'
aqua='90cbb9'
brass='cd954b'
paints=(blue,sea,red,sun,indigo,aqua,pink)
_shells=('f3b48b','f5dcc6','e4927f','e8bd83','b59cba','c5d8d8')
_edges={}
_waterfront=None
_cars=None
_clearance=None


def setup(D):
    def data(name):return json.loads((D/'地图'/name).read_bytes())
    def rows(name):
        for ft in data(name+'.geojson')['features']:
            yield ft['properties'],shape(ft['geometry'])
    global _cars,_waterfront,_clearance
    _edges.clear()
    levels={k:r for k,*r in data('房子高度.json')['房子']}
    _cars=sh.union_all([g.buffer(0) for p,g in rows('路面') if '柏油' in p['material']])
    _waterfront=sh.union_all([g.buffer(0) for p,g in rows('地块') if p['kind']=='pier'])
    sh.prepare(_cars)
    sites=list(rows('房子'))
    nearby=sh.STRtree([g for _,g in sites])
    obstacles=[Polygon(v['边']) for v in data('街上的造型.json')['东西'] if v['名字']=='门前晾的网']
    sizes={'bench':1.02,'barrel':.361,'crate':.431,'potrow':.749,'pottedtree':.577,'treepit':.736,
           'toro':.36,'bike':.768,'flowerbox':.63,'cafeset':1.19,'tableset':1.3,
           'gdoor':1.423,'bstep':.74,'lamp':.252,'basket':.413,'board':.469,
           'table':.838,'planter':.524,'bin':.364,'lifering':.462,'stone':.454}
    for p,g in rows('小物件'):
        kind=p['kind']
        if kind in sizes:obstacles.append(g.buffer(sizes[kind]*p.get('scale',1)))
        if kind!='sr_net' and not kind.startswith('aw'):continue
        hp,wall=sites[nearby.nearest(g)]
        k=hp['id']
        def score(edge):
            a,b=edge.coords
            return edge.distance(g)+1.418*abs(sin(atan2(b[1]-a[1],b[0]-a[0])-p['angle']))
        e=min((e for e in houses.edges(wall) if e.length>1.5),key=score)
        w=min(e.length-.143,(3.5 if kind.startswith('aws') else 5.)*p['scale'])
        u=max(w/2+.066,min(e.length-w/2-.066,e.project(g)))
        f=houses.along(e,levels[k][0],'Props').sub(u,0)
        if kind=='sr_net':f=houses.frontage(hp,wall,levels)['f'].sub(0,0,key='Props')
        _edges[g.x,g.y]=f,w,k
    _clearance=sh.STRtree(obstacles)


def street(z):
    # The net racks and shore boats in the street survey belong to the port.
    return {}


def shadecloth(f,w,c,k):
    # Sewn panels dip gently in the middle. Some shops have a plain hem.
    d=1.222+.132*sin(k*.389)
    n=max(4,round(w/.468))
    striped=k%5 in (0,1) or k==3203
    def top(v,t):
        return (w*(v/n-.5),d*t-.031,2.825-.409*t-.088*sin(t*pi)-.042*sin(v*pi/n)*t)
    for i in range(n):
        col=cream if striped and i%2==0 else shade(c,.981+.028*cos(i*.91))
        for l,r in ((0,.394),(.394,.771),(.771,1)):
            f.q(top(i,l),top(i+1,l),top(i+1,r),top(i,r),col)
        def hem(t):
            x,y,h=top(i+t,1)
            return x,y+.025,h-.102-.068*(sin(pi*t) if k%3 else 0)
        for j in range(4):
            f.q(top(i+j/4,1),top(i+(j+1)/4,1),hem((j+1)/4),hem(j/4),shade(col,1.037))
            if not striped:
                a,b=hem(j/4),hem((j+1)/4)
                f.q(a,b,(b[0],b[1]+.002,b[2]-.029),(a[0],a[1]+.002,a[2]-.029),linen)
    rod(f,(-w/2,0,2.789),(w/2,0,2.789),.056,wood,8)
    rod(f,(-w/2,d-.047,2.336),(w/2,d-.047,2.336),.027,ink,6)
    for s in (-1,1):
        x=(w/2-.097)*s
        f.b(x,.064,2.288,.083,.107,.308,wood)
        rod(f,(x,.053,2.206),(x,d-.041,2.334),.024,ink)
        rod(f,(x,.025,2.763),(x,d-.041,2.334),.024,ink)
        f.ball(x,d-.047,2.334,.048,brass,1,1,6)


def net_shop(f):
    # A fishing net stretched as a sun screen. One diamond is left open.
    w=6.56
    def knot(i,j):
        u=i/24
        v=j/6
        return w*(u-.5),1.622*v,2.844-.412*v-.119*sin(pi*v)-.068*sin(pi*u)
    for i in range(24):
        for j in range(6):
            if (i,j) in ((10,2),(11,2),(10,3),(11,3)):continue
            l,r=(j+i)%2,1-(j+i)%2
            rod(f,knot(i+l,j),knot(i+r,j+1),.012,blue,4)
    for j in range(6):
        for i in (0,24):rod(f,knot(i,j),knot(i,j+1),.029,sand)
    for i in range(24):rod(f,knot(i,6),knot(i+1,6),.029,wood)
    rod(f,knot(0,0),knot(24,0),.046,wood)
    for i in (0,24):
        x,y,h=knot(i,6)
        rod(f,(x,0,2.112),(x,y,h),.039,wood)
        rod(f,(x,0,2.81),(x,y,h),.037,wood)
    for i in range(9):
        x,y,h=knot(3*i,6)
        f.ball(x,y,h,.102,red if i%3 else cream,1,1.21,8)
        disk(f,x,y,h-.024,.101,.038,linen,8)


def rodrow(f):
    # Each reference point is over the water. Attach the butt and reel to
    # the nearest part of the surveyed pier. Nothing here represents a person.
    for j in range(4):
        x,y,_=f.at(0,(j-1.5)*1.4)
        _,(x0,y0)=sh.shortest_line(Point(x,y),_waterfront).coords
        t=Frame(x0,y0,1.60,atan2(y-y0,x-x0),'Props')
        length=max(2.869,dist((x,y),(x0,y0))+.371)
        h=.62+.098*(j%3)
        t.b(-.167,0,.043,.306,.216,.073,wood)
        disk(t,-.128,0,.074,.038,h-.105,ink,7)
        def at(u):return -.128+u*length,.134*sin(j*3.86)*u,h+u*(.43+.21*j)+.451*sin(u*pi)
        rod(t,(-.714,0,h-.287),at(0),.035,wood)
        for i in range(6):
            t.rod(at(i/6),at((i+1)/6),.029-.0036*i,indigo if j%2 else wood,.026-.0035*i,6)
        face(t,-.346,.068,h-.137,.114,.127,ink,11)
        face(t,-.346,.076,h-.137,.073,.021,brass,11)
        u,v,_=at(1)
        rod(t,at(1),(u+.124,v,-1.59),.005,'9db5aa',4)
        t.ball(u+.124,v,-1.572,.054,red,1,1.76,7)
        disk(t,u+.124,v,-1.56,.052,.033,cream,8)
        p=t.sub(-.654,.216)
        p.rod((0,0,.003),(0,0,.283),.113,paints[j],.158,11)
        disk(p,0,0,.26,.166,.036,cream,11)
        disk(p,0,0,.293,.14,.011,ink,11)
        rim(p,0,0,.262,.144,ink,.009,9,True,pi)


def propeller(t,k):
    # Three broad cupped bronze blades in a low wooden cradle.
    r=.457+.064*cos(k)
    for i in [-1,1]:
        t.b(0,r*.47*i,.066,r*1.782,.113,.157,wood)
    for j in range(3):
        q=t.sub(0,0,.189,j*tau/3+.337*sin(k))
        spine=[(.106,0,0),(.43*r,.031,.063),(.763*r,.111,.084),(.921*r,.169,.071)]
        for i in range(3):
            def edge(l,s):
                x,y,h=spine[l]
                return x,y+s*[.063,.108,.131,.026][l],h+s*[.027,.048,.071,.022][l]
            for s in [-1,1]:
                q.q(spine[i],spine[i+1],edge(i+1,s),edge(i,s),'c5823f' if s<0 else 'edb657')
                a,b=edge(i,s),edge(i+1,s)
                q.q(a,b,(b[0],b[1],b[2]-.027),(a[0],a[1],a[2]-.027),'9c5f34')
    disk(t,0,0,.098,.147,.216,brass,16)
    disk(t,0,0,.311,.094,.022,'90522b',13)
    disk(t,0,0,.331,.058,.012,ink,11)


def fixture(p,f):
    kind=p['kind']
    if kind not in KINDS:return False
    if kind=='rodrow':rodrow(f)
    elif kind=='prop':propeller(f,round(f.y*2))
    else:
        t,w,k=_edges[f.x,f.y]
        if kind=='sr_net':net_shop(t)
        else:
            c=houses.paint(k)
            if c=='e8e0cc':c=linen
            c={'awning_b':blue,'awning_g':sea,'awning':red}.get(kind,c)
            shadecloth(t,w,c,k)
    return True

def scallop(t,r,c):
    # A deeply fluted fan, sold on an individual paper tag.
    t.b(0,0,.012,1.78*r,1.197*r,.023,cream)
    t.b(.529*r,.542*r,.029,.456*r,.217*r,.013,linen)
    def at(i,u):
        a=(i-8)*.134
        y=.212-.272*u+(.069 if i%2 else -.038)*u
        h=(1.307 if i%2 else 1.179)*u
        return r*h*sin(a),r*y,.024+r*h*cos(a)
    for i in range(16):
        x=at(i,1);y=at(i+1,1)
        t.tri(at(0,0),x,y,shade(c,.859 if i%2 else 1.074))
        l,b=at(i,.271),at(i+1,.271)
        t.tri((0,.212*r+.003,.024),(l[0],l[1]+.003,l[2]),(b[0],b[1]+.003,b[2]),cream)
    t.ball(0,.341*r,r*.266,.21*r,cream,1,.947,7)


def ring(t,r,colour):
    n=24
    def at(i):return (r*sin(i*tau/n),0,r*cos(i*tau/n))
    for i in range(n):rod(t,at(i),at(i+1),.218*r,cream if i%6 in (0,5) else colour,7)


def pots(t,w,k):
    n=min(5,max(1,int(w/.266)))
    for i in range(n):
        r=.096+.024*sin(k+i*2.371)
        q=t.sub(w*((i+.5)/n-.5),0)
        h=.291+.094*cos(i+k)
        jug(q,h,r,paints[(i+k)%7],9)
        disk(q,0,0,h,.061,.046,wood,8)
        q.b(0,r*.871,h*.426,r*1.095,.026,h*.341,cream)


def angler(t,w,k):
    n=min(7,max(2,int(w/.153)))
    t.b(0,0,.063,w,.223,.124,indigo)
    t.b(0,.032,.643,w,.112,.052,wood)
    for i in range(n):
        x=(i-(n-1)/2)*w/n*.917
        h=1.327+.169*sin(i+k)
        rod(t,(x,0,.631),(x,0,h),.009,ink,5)
        rod(t,(x,0,.11),(x,0,.639),.019,paints[(k+i)%7],6)
        rod(t,(x,0,.138),(x,0,.331),.026,wood)
        face(t,x,.049,.377,.055,.062,ink,9)
        face(t,x,.053,.377,.033,.012,brass,9)
        t.ball(x,.005,h-.074,.024,red,1,2.162,5)


def float_display(t,w,k):
    n=2 if w>1.539 else 1
    r=min(.294,w*.345)
    for i in range(n):
        q=t.sub((i-.5)*.796 if n==2 else 0,0)
        ring(q.sub(0,0,1.2*r),r,(sun,red,blue)[(i+k)%3])
        q.ball(0,.052,.474*r,.457*r,cream,1,1,8)
        q.ball(.071*r,.327*r,.492*r,.344*r,sea,1,1,7)


def cups(t,w,k):
    n=2 if w>1.096 else 1
    for i in range(n):
        q=t.sub((i-.5)*.619 if n==2 else 0,0)
        c=paints[(k+i)%7]
        disk(q,0,0,.005,.195,.028,c,14)
        q.rod((0,0,.031),(0,0,.187),.092,cream,.141,12)
        disk(q,0,0,.188,.123,.006,'743f28',12)
        rim(q,.139,0,.121,.062,cream,.015,12,True)
        disk(q,0,0,.196,.061,.004,'dca968',9)
        q.ball(-.017,0,.203,.033,cream,1.249,.167,5)


def cones(t,w,k):
    n=max(1,min(4,int(w/.293)))
    t.b(0,0,.037,w,.164,.074,blue)
    for i in range(n):
        x=w*((i+.5)/n-.5)
        t.rod((x,0,.069),(x,0,.286),.023,'df9957',.102,9)
        disk(t,x,0,.241,.104,.039,'ebb673',9)
        c=[pink,cream,aqua,'9a6252'][i]
        t.ball(x,0,.329,.112,c,1,.968,9)
        t.ball(x,0,.422,.075,shade(c,1.072),1,.897,8)
        if (i+k)%3==0:t.ball(x+.019,0,.503,.034,red,1,1,6)


def chips(t,k):
    t.rod((0,0,.021),(0,0,.257),.086,cream,.162,7)
    disk(t,0,0,.16,.141,.047,red,7)
    for i in range(9):
        a=i*tau/9
        rod(t,(.083*cos(a),.083*sin(a),.244),(.13*cos(a),.13*sin(a),.424+.061*sin(i+k)),.022,sun,4)
    t.ball(.015,.003,.392,.074,'ce7d35',.731,2.213,9)


def platter(t,k):
    disk(t,0,0,0,.211,.04,blue,13)
    disk(t,0,0,.041,.189,.011,cream,13)
    fish(t.sub(0,.021,.054,.124*sin(k)),['d08352','af7462','c59e62'][k%3],.41)
    for i in range(3):t.ball((i-1)*.068,-.108,.074,.041,'7a9b48',1,.631,5)


def sample(t,w,use,k):
    if use=='贝壳铺':
        n=max(1,min(5,int(w/.446)))
        for i in range(n):
            q=t.sub(((i+.5)/n-.5)*w,0)
            scallop(q,.148+.028*sin(i*1.742+k),_shells[(i+k)%6])
    elif use=='泳具店':float_display(t,w,k)
    elif use=='渔具店':angler(t,w,k)
    elif use=='冰淇淋店':cones(t,w,k)
    elif use=='花店':bucket(t,('ec8d69','ffcb5d','c89cb2','f8ecd0')[k%4],k,False)
    elif use in ('咖啡座','咖啡馆'):cups(t,w,k)
    elif use=='餐厅' and k==3203:chips(t,k)
    elif use in ('食堂','餐厅'):platter(t,k)
    elif use in ('鱼铺','面包店','杂货店'):
        box(t,{'鱼铺':'fish','面包店':'bread','杂货店':'fruit'}[use],k)
    elif use=='手工作坊':
        for i in range(3):
            q=t.sub((i-1)*.171,0)
            disk(q,0,0,.005,.077,.247,wood,9)
            disk(q,0,0,.023,.083,.205,[red,blue,cream][i],9)
    elif use=='房屋行':
        t.b(0,0,.165,.339,.28,.327,linen)
        for s in (-1,1):
            t.q((0,-.161,.49),(0,.161,.49),(s*.21,.161,.32),(s*.21,-.161,.32),red)
            t.tri((0,.14,.483),(s*.172,.14,.314),(0,.14,.314),linen)
            t.b(s*.099,.141,.194,.073,.01,.084,blue)
        t.b(0,.14,.087,.063,.016,.174,sea)
    elif use=='药房' or k%2:pots(t,w,k)
    else:
        for i in range(3):t.b(0,0,.059+i*.113,.419-.047*i,.243,.109,paints[(i+k)%7],rot=.092*cos(i+k))


def stockroom(t,w,k,use):
    w=min(w,2.423)
    if use in ('药房','贝壳铺','面包店','杂货店','鱼铺','食堂') and w>1.06:
        # The rear row sits on a painted riser. Keep the gap to the glass.
        t.b(0,-.129,.174,w,.331,.339,shade(sand,.931))
        t.b(0,-.129,.346,w+.024,.358,.042,wood)
        if use in ('杂货店','药房'):pots(t.sub(0,-.126,.368),min(w,1.473),k)
        elif use=='贝壳铺':sample(t.sub(0,-.126,.368),w,use,k+3)
        elif use=='面包店':
            for i in range(3):bread(t.sub((i-1)*.331,-.129,.37),'ce8646',i)
        else:
            for i in range(2):fish(t.sub((i-.5)*.454,-.119,.384),[blue,'db866a'][i],.462)
        t=t.sub(0,.224)
    if use=='药房':pots(t,min(w,1.461),k+2)
    elif use=='冰淇淋店':cones(t,min(w,1.438),k)
    elif use=='渔具店':angler(t,min(w,1.124),k)
    elif use=='花店':
        for i in range(1+int(w>1.231)):sample(t.sub((i-.5)*.678 if w>1.231 else 0,0),w,use,k+i)
    elif use=='贝壳铺':sample(t,w,use,k)
    else:
        n=2 if w>1.625 and use not in ('咖啡馆','咖啡座','泳具店') else 1
        for i in range(n):sample(t.sub(.763*(i-.5) if n==2 else 0,0),min(w,.716) if n==2 else w,use,k+i)

def on_ground(f,x,y,z,a=0):
    return f.sub(x,y,z(*f.at(x,y)[:2])-f.h,a)


def tide_board(t):
    # High and low water are two chalk clock faces over a tide curve.
    for s in (-1,1):
        for side in (-1,1):
            rod(t,(s*.499,side*.249,-.091),(s*.499,0,1.537),.039,wood)
        t.b(0,0,.979+s*.526,1.234,.128,.066,wood)
    t.b(0,.048,.969,1.116,.078,.995,'275153')
    t.b(0,.124,.456,1.104,.126,.042,wood)
    for s in (-1,1):
        q=t.sub(.271*s,.103,1.184)
        rim(q,0,0,0,.181,cream,.009,18,True)
        rod(q,(0,0,0),(.096*s,0,.035*s),.012,cream,4)
        rod(q,(0,0,0),(-.053,0,.118*s),.009,cream,4)
        for j in (-1,1):
            rod(q,(j*.052,0,-.267-.044*s),(0,0,-.267+.033*s),.009,sun,4)
    def at(i):return (-.479+i*.0318,.099,.707+.082*cos(.327*i))
    for i in range(30):rod(t,at(i),at(i+1),.008,'98d9e2',4)
    t.b(.236,.129,.494,.111,.017,.021,cream)


def lifeguard(t):
    t.b(0,0,.934,.119,.129,2.119,wood)
    t.b(0,0,1.879,.831,.094,.093,wood)
    ring(t.sub(0,.126,1.354),.418,'df5337')
    rod(t,(0,.148,1.738),(0,0,1.918),.021,cream)
    for j in range(4):
        disk(t,0,0,.24+.068*j,.178,.071,sand,13)
    t.b(0,0,.206,.443,.409,.058,wood)


def engine(t):
    # Outboard on an open service stand, with the cowling laid beside it.
    for x in (-.247,.247):
        t.b(x,0,.089,.093,.531,.069,ink)
        t.b(x,0,.501,.046,.064,.866,ink)
        for y in (-.227,.227):
            rod(t,(x-.044,y,.048),(x+.044,y,.048),.071,ink,9)
    t.b(0,0,.898,.628,.126,.119,wood)
    t.b(0,.099,.628,.173,.142,.889,'617781')
    t.b(0,.089,.464,.298,.319,.032,ink)
    t.b(0,.026,1.136,.327,.271,.321,ink)
    for j in range(4):
        t.b(.051,.083,1.096+.072*j,.434,.262,.034,'b3b7aa')
    disk(t,0,0,1.321,.164,.043,red,12)
    rod(t,(-.197,.111,1.091),(-.484,.138,1.167),.036,ink)
    face(t,0,.221,.283,.095,.174,ink,12)
    for i in range(3):
        a=i*tau/3
        t.tri((-.036,.227,.281),(.133*cos(a),.241,.283+.139*sin(a)),
              (.117*cos(a+.8),.251,.283+.118*sin(a+.8)),brass)
    q=t.sub(.706,0)
    q.ball(0,0,.218,.32,blue,.622,.692,10)
    q.b(0,0,.103,.56,.314,.181,blue)
    q.b(0,.165,.136,.569,.013,.046,cream)


def narrow_shop(f,k,use):
    # Inset wicket doors have no spare floor space. Use the painted transom.
    t=f.sub(0,.11,2.688)
    t.b(0,-.071,0,1.019,.093,.358,indigo)
    t.b(0,-.043,.181,1.061,.124,.053,wood)
    if k==8849:
        for i in range(3):
            q=t.sub(.283*(i-1),.005)
            c=(sun,cream,aqua)[i]
            q.rod((-.109,0,0),(.112,0,0),.091,c,n=11)
            q.b(.043,.087,0,.021,.018,.109,red)
        # The little oilskin hangs from the jamb, clear of both doors.
        q=f.sub(.844,.279,1.321,pi/2)
        rod(q,(-.281,0,.611),(.394,0,.611),.014,ink)
        rim(q,.14,0,.547,.068,wood,.008,9,True)
        q.rod((.14,0,-.311),(.14,0,.442),.151,sun,.117,6)
        q.ball(.14,0,.394,.144,sun,1,.968,7)
        for s in (-1,1):
            rod(q,(.14+s*.106,0,.354),(.14+s*.297,0,-.079),.062,sun)
            rod(q,(.14,s*.106,.38),(.14,s*.133,-.272),.013,cream)
    elif use=='渔具店' or k==5252:
        for j in (-1,0,1):
            q=t.sub(j*.269,0)
            q.ball(0,.034,.012,.077,(sun,red,cream)[j],.759,1.341,7)
            disk(q,0,.034,.017,.078,.024,cream,9)
            rod(q,(0,.048,-.129),(0,.048,.149),.014,wood)
        for j in range(3):
            x=.882+.057*(j-1)
            rod(f,(.88,.201+.048*j,.394),(x,.235+.048*j,2.067+.103*j),.014,ink)
            face(f,.88,.251+.048*j,.713+.143*j,.077,.059,brass,9)
        f.b(.884,.248,.321,.148,.326,.318,blue)
        f.b(.884,.141,.344,.143,.302,.077,wood)
    else:
        for i in (-1,0,1):
            t.ball(i*.269,.018,0,.098,(sun,cream,red)[i],.74,.969,7)
            disk(t,i*.269,.018,0,.103,.024,blue,7)


def vendor(t,w,k,use):
    if use=='花店':
        bucket(t,_shells[k%6],k)
        if w>1.154:bucket(t.sub(.424,0),pink,k+3,False)
        return
    if use=='渔具店':
        angler(t,w,k)
        return
    if use in ('咖啡座','咖啡馆'):
        disk(t,0,0,-.047,.19,.095,ink,10)
        disk(t,0,0,.037,.041,.676,ink,7)
        disk(t,0,0,.694,.346,.056,wood,14)
        cups(t.sub(0,0,.752),.52,k)
        return
    if use=='泳具店':
        float_display(t,w,k)
        return
    if use in ('贝壳铺','药房','冰淇淋店','食堂','餐厅','手工作坊'):
        seat(t,w,.567,wood)
        t.b(0,.205,.433,w,.027,.138,houses.paint(k))
        if use=='冰淇淋店':cones(t.sub(0,0,.568),min(1.14,w),k)
        else:sample(t.sub(0,0,.568),w-.056,use,k)
        return
    n=2 if w>1.398 else 1
    for i in range(n):
        q=t.sub(.678*(i-.5) if n==2 else 0,0,0,sin(k+i)*.043)
        h=.221+.146*((k+i)%2)
        q.b(0,0,h*.5-.047,.573,.384,h+.083,wood)
        for j in (-1,0,1):
            q.b(0,.197,h*(j*.279+.494),.587,.027,h*.227,shade(sand,.92+.083*cos(j+k)))
        sample(q.sub(0,0,h),.641,use,k+i)


def build(p,g,levels,z):
    k=p['id']
    if k==59 or not (houses.is_shop(p) or k in (62,2303,8758)):return False
    info=houses.frontage(p,g,levels)
    f=info['f'].sub(0,0,key='Props')
    if k==62:
        tide_board(on_ground(f,-1.695,.505,z,.043))
        return True
    if k==8758:
        lifeguard(on_ground(f,1.753,.546,z))
        return True
    if k==2303:
        engine(on_ground(f,3.756,.679,z,.214))
        return True
    use={61:'贝壳铺',5252:'渔具店',2277:'杂货店',16605:'泳具店'}.get(k,p.get('use',''))
    bays=sorted(info['bays'],key=lambda pair:pair[0]-pair[1])
    if not bays:
        narrow_shop(f,k,use)
        return True
    for i,(a,b) in enumerate(bays):
        w=b-a-.113
        t=f.sub((a+b)/2,-.479,.595)
        if w<.677:jug(t,.386,.094,houses.paint(k))
        else:stockroom(t,w,k+7*i,use)
    # Reserve the central walking line, the projected width of the threshold
    # and garage doors. Displays are one shallow row against a shop window.
    if not p.get('name') and k%5>=(4 if p.get('street')=='贝壳街' else 2):return True
    for a,b in bays:
        w=min(1.463,b-a-.119)
        if w<.744:continue
        for x in ((a+b)/2,a+w/2+.059,b-w/2-.059):
            if abs(x)<info['width']*.5+.227+w*.5:continue
            t=on_ground(f,x,.472,z)
            footprint=Polygon([t.at(i*w*.5,j*.351)[:2] for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
            if _cars.intersects(footprint) or len(_clearance.query(footprint,predicate='intersects')):continue
            vendor(t,w,k,use)
            return True
    return True
