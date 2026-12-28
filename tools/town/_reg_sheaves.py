"""Qian Ceng Bay: survey XY in metres, Z up. Quays face local +Y."""
from math import ceil,pi,tau,sin,cos,atan2,hypot
from random import Random
import numpy as np
import shapely as sh

from mesh import Frame,shade
from architecture import layer,quad

PAINT=('3f7fae','d1583f','e8ab3e','3f9a8c','e9e2d0')
OIL='58464a'
WOOD='95613f'
ROPE='dbb778'
DARK='42333a'
REED='c6954d'
SIDES=(-1,1)
CRACK=363
LASH=361
EMPTY=7961
fields=[]
piers={}
boats={}
shore_details=[]
roof_stats={}


def dye(i):
    return PAINT[Random(i*971).randrange(len(PAINT))]


def frame(a,h=0,key='Timber'):
    return Frame(a['x'],a['y'],h,a['angle'],key)


def box_at(f,x,y,w,d):
    return sh.Polygon([f.at(x+u*w/2,y+v*d/2)[:2] for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])



def settle(t):
    """Protect wheel footprints from the last door and sidewalk interpolation."""
    from town_traffic import CARS
    x,y,X,Y=t.bounds
    keep=sh.union_all([g for p,g in t.paves]+[g for _,g in t._rows('房子')])
    doors=sh.MultiPoint([p['door'] for p,_ in t._rows('房子') if p.get('door')])
    for p,g in t._rows('小物件'):
        if p['kind'] not in CARS:continue
        u,v=g.coords[0]
        f=Frame(u,v,0,p['angle'])
        w,d=CARS[p['kind']][:2]
        a,b=w*.3215*p['scale'],d*.5*p['scale']-.047
        wheels=np.array([f.at(a*i,b*j)[:2] for i in SIDES for j in SIDES])
        heights=t.z(*wheels.T)
        if np.ptp(heights)<.143:continue
        h=float(np.median(heights))
        before=float(t.ground(u,v))
        j,i=int(v-y),int(u-x)
        sl=np.s_[max(0,j-6):j+7,max(0,i-6):i+7]
        yy,xx=np.mgrid[sl]
        nodes=sh.points(xx+x,yy+y)
        edge=sh.distance(nodes,box_at(f,0,0,a*2,b*2))
        weight=t._fade(edge,1.04,2.55)*(~sh.contains(keep,nodes))*(sh.distance(nodes,doors)>.98)
        for data in (t._bed,t._surface):
            data[sl]+=(h-data[sl])*weight
        if not any(a[0]==[u,v] for a in t.bay_changes):
            t.bay_changes.append([[u,v],round(before,3),0])
    for row in t.bay_changes:row[2]=round(float(t.ground(*row[0])),3)


def prepare(t):
    # Water cuts stop within the surveyed footprint at the landward sill.
    piers.clear()
    boats.clear()
    fields.clear()
    shore_details.clear()
    roof_stats.clear()
    settle(t)
    house=list(t._rows('房子'))
    cuts=[]
    for p,g in house:
        if p['kind']!='funaya':continue
        a=p['parts'][0]
        f=frame(a)
        piers[p['id']]=(f,a['w'],a['d'])
        cuts.append(box_at(f,0,3.97,a['w']-.62,a['d']+3.96))
    mouth=sh.union_all(cuts)
    cut=t._mask([(mouth,1)])>0
    from scipy.ndimage import distance_transform_edt as edt
    dist=edt(~cut)
    t._bed-=np.maximum(t._bed+1.13,0)*t._fade(dist,1.,2.9)
    t._surface[dist<=1]=t._bed[dist<=1]
    # The solid rear room is a retaining wall. Return its landward edge to
    # the sill, tapering outside the steps. Preserve mapped walks and doors.
    for k,(f,w,d) in piers.items():
        x,y,_=f.at(0,-d/2)
        i,j=int(x-t.bounds[0]),int(y-t.bounds[1])
        sl=np.s_[j-8:j+9,i-8:i+9]
        yy,xx=np.mgrid[sl]
        dx,dy=xx+t.bounds[0]-x,yy+t.bounds[1]-y
        u,v=dx*cos(f.a)+dy*sin(f.a),dy*cos(f.a)-dx*sin(f.a)
        weight=t._fade(abs(u),w/2-.9,w/2+.12)*t._fade(-v,.9,3.4)*(v<=.69)
        pad=t._bed[sl]
        pad+=np.maximum(0,1.54-pad)*weight
        t._surface[sl]=np.maximum(t._surface[sl],pad)
    t.sea=t.sea.union(mouth)
    for p,g in t._rows('小物件'):
        if p['kind']=='rowboat':
            k=min(piers,key=lambda i:hypot(piers[i][0].x-g.x,piers[i][0].y-g.y))
            boats[g.x,g.y]=k
    # Keep the dry bund on its own contour. Flatten the interior, never the roads.
    avoid=sh.union_all([g for p,g in t.paves]+[g for p,g in house]+
                       [g for p,g in t.plots if p['kind'] in ('platform','water','parking','walk','pkwalk')])
    margin=avoid.buffer(.84)
    safe=t._mask([(avoid.buffer(.26),1)])==0
    x0,y0,X,Y=t.bounds
    raw=t._bed.copy()
    for p,poly in t.plots:
        if not p['kind'].startswith('paddy'):continue
        k='stubble' if p.get('name')=='收过的稻田' else p['kind']
        for g in sh.get_parts(poly.difference(margin).buffer(-.39)):
            if g.geom_type!='Polygon' or g.area<2:continue
            x,y=g.centroid.coords[0]
            if hypot(x-22770.35,y-14524.67)<.5:k='leak'
            l,b,r,u=g.bounds
            j,i=np.mgrid[max(0,int(b-y0)-1):min(Y-y0+1,ceil(u-y0)+2),
                         max(0,int(l-x0)-1):min(X-x0+1,ceil(r-x0)+2)]
            mask=sh.contains_xy(g.buffer(.16),x0+i,y0+j)&safe[j,i]
            if not mask.any():continue
            h=round(float(np.median(raw[j[mask],i[mask]])),2)
            t._surface[j[mask],i[mask]]=h-.09
            t._bed[j[mask],i[mask]]=h-.09
            fields.append((k,g,h))


def terrace(t):
    from streets import _triangles,_geometry
    rng=np.random.default_rng(74024)
    summary=[]
    f=Frame(key='Props')
    for i,(kind,g,h) in enumerate(fields):
        flooded=kind=='paddyw'
        wet=kind in ('paddy','paddyw')
        crop=kind in ('paddyg','paddy')
        colour={'paddy':'89ad53','paddyg':'deaf46','paddyw':'8abebe','stubble':'c39b58','leak':'aa8554'}[kind]
        top=g.buffer(-.38)
        if top.is_empty:top=g
        tris=_triangles(top,4.)
        if not len(tris):continue
        mesh=np.dstack((tris,np.full(tris.shape[:2],h)))
        _geometry('RiceMirror' if flooded else 'Field',mesh,colour)
        summary.append([kind,*[round(v,2)for v in g.centroid.coords[0]],h,round(top.area,2)])
        breach=sh.Point(g.exterior.interpolate(0)).buffer(1.68) if kind=='leak' else None
        for ring in [g.exterior,*g.interiors]:
            xy=np.asarray(sh.segmentize(ring,1.13).coords)
            low=t.ground(*xy.T)
            for j,(a,b) in enumerate(zip(xy,xy[1:])):
                c=shade('988566',.91+.081*sin(j*2))
                high=h+.161
                if breach and breach.contains(sh.Point(a)):
                    high=h-.022
                    f.ball(*a,h,.207,c,1.31,.51)
                f.q((*a,min(low[j]-.86,h-.24)),(*b,min(low[j+1]-.86,h-.24)),(*b,high),(*a,high),c)
        rim=g.difference(top)
        if breach:rim=rim.difference(breach)
        if not rim.is_empty:
            v=_triangles(rim,2.8)
            if len(v):_geometry('Bund',np.dstack((v,np.full(v.shape[:2],h+.145))),'b5ac68' if wet else 'c9a262')
            for ring in sh.get_parts(top):
                pts=list(ring.exterior.coords)
                for a,b in zip(pts,pts[1:]):
                    if breach and breach.intersects(sh.LineString([a,b])):continue
                    f.q((*a,h-.1),(*b,h-.1),(*b,h+.146),(*a,h+.146),'896e48')
        if not crop and kind!='stubble':continue
        x,y,X,Y=top.bounds
        v,u=np.mgrid[y:Y:.69,x:X:.62]
        mask=sh.contains_xy(top,u,v)
        u,v=u[mask],v[mask]
        if not len(u):continue
        roots=np.stack([u,v,np.full(len(u),h-.025)],axis=1)
        dx=np.array([.065,0,0])
        tips=roots+np.array([.02,.04,1])*rng.uniform(.85,1.12,(len(u),1))*{'stubble':.165,'paddy':.452,'paddyg':.712}[kind]
        c=np.array(shade({'paddy':'a4cd5d','paddyg':'ffcc56','stubble':'e0b464'}[kind],1))
        _geometry('RiceSeed',np.stack([roots-dx,roots+dx,tips],axis=1),c*rng.uniform(.88,1,(len(u),1)))
    return summary


def lattice(f,w,c,high=1.22,closed=False):
    # Deep painted reveals, translucent paper and split bamboo screens.
    f.b(0,.051,0,w+.18,.108,high+.18,DARK)
    if not closed:
        quad(layer(f,'RicePaper'),0,.111,0,w,high,'d0d6bb')
        for j in range(1,ceil(w/.245)):
            quad(f,-w/2+j*w/ceil(w/.245),.122,0,.04,high,WOOD)
        for j in (-.22,.22):quad(f,0,.124,j*high,w,.044,OIL)
    for s in SIDES:
        u=s*w*(.25 if closed else .58)
        quad(f,u,.127,0,w*(.49 if closed else .15),high,c)
        for j in SIDES:quad(f,u,.14,j*high*.33,w*(.49 if closed else .15),.05,shade(c,.71))
        f.b(0,.1,s*(high+.09)/2,w+.24,.25,.083,OIL)


def straw(f,w,d,h,total,n,old=False):
    if d>w:
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    f=layer(f,'Thatch')
    rise=total-h
    def ring(u,z,extra):
        a=w/2+.52-u*(d/2+.24)+extra
        b=d/2+.56-u*(d/2+.4)+extra
        # Middle samples let the unsupported ridge settle between the gables.
        return [(x*a,y*b,z-(.87*u if old and x==0 else .035*u if x==0 else 0))
                for x,y in ((-1,-1),(0,-1),(1,-1),(1,1),(0,1),(-1,1))]
    last=ring(0,h-.072,0)
    f.q(last[0],last[5],last[3],last[2],DARK)
    for j in range(n):
        u,v=j/n,(j+1)/n
        band='818070' if old else ('94867a','ae9071','cba561','dfb34f','edbd50','f7ca57')[round(j*5/(n-1))]
        z=h+rise*u
        for cur,tint in [(ring(u,z,.103),DARK),(ring(u,z+.155,.1),shade(band,.69)),
                         (ring(u,z+.194,.074),shade(band,1.04)),
                         (ring(v,z+rise/n-.093,-.058),band)]:
            for i in range(6):f.q(last[i-1],last[i],cur[i],cur[i-1],tint)
            last=cur
    # Shallow lateral irregularity breaks the straight, saw-cut appearance
    # of the straw without changing the height of the surveyed building.
    rng=Random(round(f.x*13+f.y*7))
    for j in range(n):
        u=j/n
        a=w/2+.612-u*(d/2+.24)
        b=d/2+.652-u*(d/2+.4)
        for s in SIDES:
            for x in np.arange(-a+.12,a-.11,.236):
                y=b*s
                sag=(1-abs(x)/a)*u*(.87 if old else .035)
                z=h+rise*u-sag
                h0=z+rng.uniform(-.068,.056)
                clr=shade('777865' if old else ('8f7860','b48d55','d5aa56','eabc56','edb748','efc458')[round(5*j/(n-1))],rng.uniform(.87,1.06))
                f.q((x-.098,y,h0),(x+.113,y+.013*s,h0+.013),(x+.106,y-.046*s,z+.218),(x-.116,y-.046*s,z+.207),clr)
    a=(w-d)/2+.42
    for s in SIDES:
        z=total-.87 if old else total-.035
        f.rod((0,0,z),(s*a,0,total),.28,band,.241,10)
        m=ceil(a/.85)
        for j in range(m):
            u=j/m
            f.rod((s*a*u,0,z+(total-z)*u),(s*a*(u+.08/m),0,z+(total-z)*(u+.08/m)),.289,OIL,n=10)
    if old:
        rng=Random(7961)
        for j in range(145):
            u=rng.uniform(.24,.91)
            x=rng.uniform(-1,1)*(w/2-u*d/2)
            y=rng.choice(SIDES)*(d/2+.56-u*(d/2+.4))
            z=h+u*rise-.83*u*(1-abs(x)/(w/2-u*d/2+.42))
            f.ball(x,y,z,.28,'839045',.93,.64)
            f.rod((x,y,z),(x+.18,y+.04,z+rng.uniform(.19,.55)),.04,'9ba452',.001,4)
    elif n>=4 and rise>3:
        for s in SIDES:
            u=(n//2-1)/n
            g=f.sub(0,s*((d/2+.56)*(1-u)-.53),h+rise*u+.025,0 if s==1 else pi,'Timber')
            g.b(0,-.7,.393,1.36,1.4,.8,WOOD)
            lattice(g.sub(0,0,.403),.966,OIL,.54)
            g.b(0,-.61,.834,1.67,1.72,.14,DARK)
            g.b(0,-.61,.947,1.72,1.76,.182,REED)


def stack(f,r):
    f=layer(f,'Thatch')
    for i,(a,b,l,u) in enumerate(((.78,.91,0,.76),(.93,.79,.76,1.17),(.86,.42,1.17,1.58),(.46,.12,1.58,1.91))):
        f.rod((0,0,l*r),(.017,0,u*r),a*r,('ac7841','cf9548','e7b451','f2c968')[i],b*r,14)
    f.rod((0,0,.735*r),(0,0,.77*r),.944*r,OIL,n=14)
    f.rod((0,0,1.843*r),(0,0,2*r),.096*r,WOOD)


def fixture(p,f,t):
    if p['kind']=='strawstack':stack(f,1.32*p.get('scale',1))
    elif p['kind']=='ricerack':return True  # #740, row 24: await placement even for the station sample.
    elif p['kind']!='sr_straw':return False
    return True


def boat_home(k,w,d,h,tone,z):
    from reg_port import _canoe
    import architecture as site
    f=piers[k][0]
    a,b=w/2,d/2
    deck=h-3.12
    f.b(0,0,deck-.16,w,d,.32,OIL,True)
    f.b(0,0,deck+1.47,w-.12,d-.12,3.02,'efdcb8',True)
    for s in SIDES:
        x=s*(a-.26)
        f.b(x-s*.286,0,.982,1.05,d,.2,WOOD,True)
        f.b(x,0,deck-.41,.34,d+.52,.26,WOOD)
        for y in (-b+.22,0,b-.22):
            pier=x+.092 if k==362 and s==1 and y<0 else x
            f.rod((pier,y,-2.3),(pier,y,deck),.19,OIL,.155,9,True)
            f.rod((pier,y,-.13),(pier,y,.59),.21,'394649',n=9)
            f.rod((x,y,deck-1.5),(x-s*1.29,y,deck-.21),.095,WOOD)
        f.b(s*(a-.08),0,deck+1.5,.16,d,3,WOOD)
        for u in (-.56,0,.56):lattice(f.sub(s*a,b*u,deck+1.51,-s*pi/2),1.36,tone)
    # Solid back room and entrance above the bank. The water side stays open.
    f.b(0,1.07-b,deck*.5-.76,w,2.14,deck+1.52,OIL,True)
    rear=f.sub(0,-b,0,pi)
    entry=rear.sub(-a+.98 if k==362 else 0,0)
    ground=z(*entry.at(0,.72)[:2])
    z0=min(deck-2.32,max(1.63,ground+.12))
    door=entry.sub(0,0,z0)
    site.door(door,1.18,tone)
    if k==362:
        u,v=22953.7,14771.9
        length=hypot(u-door.x,v-door.y)
        walk=Frame(door.x,door.y,z0,atan2(door.x-u,v-door.y),'Timber')
        # One clear 1.20 m aisle between the two post faces. The last board
        # sits just proud of the bank and the first below the door sill.
        deck_rise=z(u,v)-z0+.048
        n=ceil(length/.206)
        def grade(y):
            return deck_rise*(y/length)-.019+.024*sin(pi*y/length)
        for j in range(n):
            y=(j+.5)*length/n
            c=shade(WOOD,1.04+.065*sin(51*j))
            walk.b(0,y,grade(y)-.053,1.45,length/n-.003,.106,c,True)
            for side in SIDES:
                walk.rod((side*.49,y,grade(y)),(side*.49,y,grade(y)+.004),.011,DARK,n=7)
        for side in SIDES:
            x=side*.676
            near,far=.147,length-.106
            walk.rod((side*.5,0,-.169),(side*.5,length,deck_rise-.169),.102,OIL,n=8)
            for i in range(4):
                y=near+(far-near)*i/3
                h=grade(y)
                walk.b(x,y,h*.5-.408,.126,.126,h+3.055,OIL,True)
                walk.b(x,y,h+1.126,.152,.153,.063,WOOD)
                for g in (.16,.212,.93):
                    walk.b(x,y,h+g,.139,.14,.034,ROPE)
                if i:
                    old=y-(far-near)/3
                    for g,r in ((.43,.032),(.73,.032),(1.094,.055)):
                        walk.rod((x,old,grade(old)+g),(x,y,h+g),r,WOOD,n=9)
                    walk.rod((side*.49,y,h-.93),(side*.49,(old+y)/2,h-.194),.054,OIL,n=7)
    else:site.landing(door,1.18,z,back=True)
    for s in SIDES:
        # Cover the shore landing with timber where it meets the seawall.
        if k==362 and s==-1:continue
        lattice(rear.sub(s*(a-.94),0,z0+1.38),1.02,tone,1.04)
    for s in SIDES:
        g=f.sub(0,b*s,deck,0 if s==1 else pi)
        for x in [-a+.11,0,a-.11]:g.b(x,0,1.51,.17,.2,3.04,OIL)
        for j in range(4):g.b(0,.004,.123+j*.211,w,.133,.194,shade(OIL,.91+j*.052))
        g.b(0,.01,2.85,w+.42,.21,.18,WOOD)
        for x in (-a/2,a/2):lattice(g.sub(x,.031,1.65),a*.68,tone,1.52)
    g=f.sub(0,b,deck)
    g.b(0,.411,-.127,w+.1,.924,.222,WOOD,True)
    if k%3!=1:
        lantern=layer(g,'PorchLight')
        g.rod((-a+.3,.46,3.02),(-a+.3,.46,2.58),.028,DARK)
        lantern.ball(-a+.3,.46,2.47,.157,'ffc67c',1,1.38,9)
        for z1 in (2.264,2.67):g.b(-a+.3,.46,z1,.204,.22,.066,OIL)
    for x in (-a+.2,-a*.47,0,a*.47,a-.2):g.rod((x,0,-.96),(x,.81,-.22),.07,WOOD)
    for i in range(ceil(w/.43)+1):
        x=-a+i*w/ceil(w/.43)
        g.rod((x,.78,0),(x,.78,.986),.038,'be8a4f')
    for height in (.38,.925):
        if k==LASH:
            g.rod((-a,.78,height),(.58,.78,height),.052,ROPE)
            g.rod((.58,.78,height+.066),(a,.78,height),.051,ROPE)
            for x in (.31,.74):g.rod((x,.78,height-.024),(x,.78,height+.112),.074,OIL)
        else:g.rod((-a,.78,height),(a,.78,height),.051,ROPE)
    if k%5:
        for s in SIDES:
            g.rod((s*(a-.084),.482,-.031),(s*(a-.084),.482,2.44),.046,WOOD,n=8)
            g.rod((s*(a-.084),0,2.28),(s*(a-.084),.49,2.28),.042,WOOD,n=7)
        g.rod((-a,.481,2.281),(a,.481,2.281),.024,DARK)
        for i in range(3+k%4):
            x=-a+.555+i*.54
            if k%3==1:
                g.rod((x,.481,2.3),(x,.476,1.66),.042,REED,.153)
            elif k%3==0:
                g.ball(x,.481,1.97,.123,'889996',.51,2.61)
                g.rod((x,.481,1.73),(x,.481,1.56),.02,'6a807e',.117,4)
            else:
                length=.63+.26*sin(k+i)
                quad(layer(g,'Linen'),x,.481,2.28-length*.5,.46,length,(tone,'e8dcbb','86afae')[i%3])
    if k not in boats.values() and k%4:
        _canoe(f.sub(0,1,.012,pi/2,'Paint'),'rowboat',4.6,1.7,tone)
    if k==CRACK:
        x,y=next(pt for pt,id in boats.items() if id==k)
        post=f.sub(-a+.5,b+2.67)
        post.rod((0,0,-3),(0,0,1.48),.177,OIL)
        post.rod((0,0,1.19),(0,0,1.34),.19,ROPE)
        Frame(key='Props').rod(post.at(0,0,1.28),(x,y,.36),.039,ROPE)
        for i in range(3):
            u=-a+.1+i*.32
            f.rod((u,b-.44+.145*(i%2),1.09),(u+.32,b-.44+.145*((i+1)%2),1.09),.035,DARK)
        f.rod((-a+.44,b,1),(.4,b-.48,.148),.136,OIL)


def workshop(f,w,d,h,total):
    # The pottery-coloured gable and lean-to belong to the approved craft shop.
    for s in SIDES:
        a=w/2+.38
        v=s*(d/2+.45)
        layer(f,'Roofs').q((-a,0,total),(a,0,total),(a,v,h),(-a,v,h),'7a6a5d')
        f.b(0,v,h,w+.83,.17,.23,OIL)
        f.tri((s*w/2,-d/2,h),(s*w/2,0,total),(s*w/2,d/2,h),'e2c69c')
        f.rod((s*a,0,total),(s*a,v,h),.128,WOOD)
    f.rod((-a,0,total),(a,0,total),.157,'5f4d49')
    g=f.sub(0,-d/2,0,pi)
    for s in SIDES:
        g.b(s*2.688,1.198,-.849,1.962,2.368,1.636,'766458',True)
        for i in range(9):g.b(s*2.688,.133+i*.263,-.057,2.011,.255,.109,shade(WOOD,1+.05*sin(i)))
        g.b(s*2.688,2.343,-.109,2.043,.127,.209,OIL)
    for s in SIDES:g.b(s*3.41,2.13,1.28,.16,.16,2.56,WOOD,True)
    for i in range(2):
        y=1.16*i
        z=3.07-.287*i
        layer(g,'Thatch').q((-3.64,y,z),(3.64,y,z),(3.64,y+1.22,z-.3),(-3.64,y+1.22,z-.3),'d9ae61')
        g.b(0,y+1.22,z-.37,7.3,.143,.166,REED)
    # Straw mannequin on a stand, its hat drooping over a blue work shirt.
    v=g.sub(-2.51,1.58,0,.17)
    v.b(0,0,.08,.64,.56,.15,OIL)
    v.rod((0,0,0),(0,0,1.58),.049,WOOD)
    v.rod((0,0,.67),(0,0,1.29),.345,'457382',.21,9)
    v.rod((-.74,0,1.09),(.74,0,1.23),.094,REED)
    v.rod((-.53,0,1.11),(.56,0,1.21),.158,'578b98')
    v.ball(0,.083,1.519,.236,ROPE)
    v.rod((0,.138,1.61),(0,-.022,1.898),.465,REED,.107,14)
    stack(g.sub(2.63,1.06),.63)


def extras(t):
    from reg_port import _canoe
    x=22626
    y=next(i for i in range(14620,14994) if t.sea.contains(sh.Point(x,i).buffer(3)) and t.z(x,i)<-.33)
    f=Frame(x,y,-.529,.38,'Paint')
    _canoe(f,'rowboat',4.38,1.68,'817163')
    f.rod((1.64,0,.24),(1.92,0,.82),.104,WOOD)
    f.ball(1.92,0,.977,.212,'f1eede',.54,.57)
    f.ball(2.06,0,1.095,.09,'faf5e9')
    f.rod((2.1,0,1.093),(2.27,0,1.074),.046,REED,.009)
    shore_details.append(('wreck',x,y))
    # A schoolyard training boat sits on land, its keel supported by two trestles.
    for p,g in t._rows('小物件'):
        if p['kind']!='boat':continue
        v=Frame(g.x,g.y,t.z(g.x,g.y),p['angle'],'Timber')
        for side in SIDES:
            v.b(side*1.37,0,.056,.275,2.04,.39,WOOD)
            for r in SIDES:v.b(side*1.37,r*.77,.283,.22,.19,.466,OIL)
    case=Frame(22891.95,14730.61,t.z(22891.95,14730.61),0,'Timber')
    case.b(0,0,.091,1.28,.72,.21,WOOD,True)
    for s in SIDES:
        case.b(s*.61,0,.292,.081,.72,.552,OIL)
        for i in range(3):case.b(0,s*.324,.137+i*.143,1.26,.058,.126,WOOD)
    for i in range(5):
        for j in SIDES:
            x,y=(i-2)*.219,j*.14
            c=('639d90','568eaf','97bca0')[(i+j)%3]
            case.rod((x,y,.2),(x,y,.526),.091,c)
            case.rod((x,y,.518),(x,y,.589),.092,c,.045)
            case.rod((x,y,.581),(x,y,.69+.035*sin(i)),.045,c)
def courtyard(k,f):
    if k==16624:
        g=f.sub(-1.53,.455)
        g.b(0,0,.425,1.19,.56,.83,WOOD)
        g.b(0,0,.866,1.28,.663,.083,'daac69')
        for i in range(4):
            x=i*.248-.38
            g.ball(x,0,.998,.117,'fcf3cf',.82,.88,8)
            g.b(x,.093,.962,.105,.047,.094,'394d41')
        g.rod((-.71,0,2.272),(.71,0,2.272),.041,WOOD)
        for i in range(3):quad(g,(i-1)*.449,0,1.986,.428,.54,'51797a')
    if k==13564:
        g=f.sub(-2.74,.1)
        g.b(0,0,1.086,2.86,.59,.12,WOOD)
        for i in range(2):
            g.b(.73-i*1.46,.23,1.704,.635,.066,.064,OIL)
        g.b(0,.27,2.57,3.21,1.128,.17,'497385')
    if k==2361:
        # Strings of recovered sea glass beside the school entrance.
        g=f.sub(-2.06,.42,2.79)
        g.rod((-.74,0,0),(.74,0,0),.043,WOOD)
        for i in range(6):
            x=-.61+i*.234
            h=-.31-.096*cos(3.9*i)
            g.rod((x,0,0),(x,0,h-.26),.011,ROPE)
            g.ball(x,0,h,.094,('5e9caa','7ecaba','ebb462')[i%3],1,1.071)
            quad(g,x,0,h-.203,.06,.175,'deeedf')


def build(p,g,levels,z,info):
    import architecture as site
    k=p['id']
    if p['kind']=='canopy':return site.build(p,g,levels,z)
    base,storeys,h,total,_=levels[k]
    tone=dye(k) if k!=EMPTY else OIL
    age=max(2,min(6,round(6.24-abs(g.centroid.x-23070)/78+Random(k).uniform(-.68,.68))))
    roof_stats[k]=[0 if k==7989 else age,tone]
    for a in p['parts']:
        f=frame(a,base)
        w,d=a['w'],a['d']
        if k==13564:
            f.b(0,0,h+.24,w+.86,d+.86,.48,'64909a')
            f.b(0,0,h+.532,w+.98,d+.98,.132,'477081')
            roof_stats[k][0]=0
        elif k==7989:workshop(f,w,d,h,total)
        else:straw(f,w,d,h,total,age,k==EMPTY)
    if p['kind']=='funaya':
        return boat_home(k,w,d,h+base,tone,z)
    for edge in site.edges(g):
        q=site.along(edge,base,'Timber')
        length=edge.length
        mid=length/2
        low=min(-.22,min(z(*q.at(x,0)[:2]) for x in (0,mid,length))-base-.27)
        quad(layer(q,'Stone'),mid,0,(low+.1)/2,length,.1-low,'817976',True)
        quad(layer(q,'Walls'),mid,0,h/2,length,h,('efdfc0','e2c69c')[k%2],True)
        for i in range(6):quad(q,mid,.018,.116+i*.202,length,.197,shade('5f5358',.91+.057*((i+k)%4)))
        for x in (.08,length-.08):q.b(x,0,h*.5,.15,.18,h,WOOD)
        q.b(mid,.04,h-.132,length,.19,.19,OIL)
        slots=[(.17,length-.17)]
        for l,r,aux in info['reserved'].get(edge,()):
            slots=site.cut(slots,l-.134,r+.134)
            if aux:
                fixture,x,span=aux
                site.door(q.sub(x,.038),span,tone,fixture=='gdoor')
                if fixture!='gdoor':site.landing(q.sub(x,0),span,z,back=True)
        for j in range(storeys):
            if j:q.b(mid,.03,j*3,length,.21,.195,WOOD)
            for l,r in ([(.17,length-.17)] if j else slots):
                span=r-l
                if span<1.34:continue
                n=ceil(span/3.62)
                for i in range(n):
                    lattice(q.sub(l+(i+.5)*span/n,.018,j*3+1.646),min(2,span/n*.61),tone,1.31,k==EMPTY)
    front=info['f'].sub(0,.048)
    width=info['width']
    courtyard(k,front)
    site.door(front,width,tone,width>2)
    site.landing(front,width,z)
    if k!=EMPTY:
        layer(front,'PorchLight').ball(width*.5+.208,.209,2.26,.123,'ffdb87',1,1.51)
        if k%4==0 and p['kind']=='house' and info['bays']:
            l,r=max(info['bays'],key=lambda a:a[1]-a[0])
            if r-l>1.36:
                for i in SIDES:
                    x=(l+r)/2+i*.197
                    front.rod((x,.53,-.04),(x,.153,1.104),.198,REED,.101)
                    front.rod((x,.298,.587),(x,.279,.661),.162,OIL)
