# the small islands: each has its own people, work or creatures (exec'd in build2.py after polish11; needs LAND, H, rails, roads and the lists)
import math,random
import numpy as np
from shapely.geometry import Point,Polygon,LineString,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
_isl=sorted(LAND.geoms,key=lambda g:-g.area)
def _r12(x,y,w,h,a=0): return affinity.rotate(Polygon([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]),a,origin=(x,y),use_radians=True)
def _sl12(x,y):
    j,i=min(H.shape[0]-3,max(2,int(y/6))),min(H.shape[1]-3,max(2,int(x/6)));return max(abs(float(H[j,i+2]-H[j,i-2])),abs(float(H[j+2,i]-H[j-2,i])))/24
def _cv(ps,n=8):                                          # soft curve through points
    P=np.array(ps,float)
    if len(P)<3: return LineString(P)
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return LineString([tuple(q) for q in o]+[tuple(P[-1])])
class Isle:
    def __init__(s,x,y,name=None,lab=1):
        s.g=min(_isl,key=lambda g:g.distance(Point(x,y)));c=s.g.representative_point();s.x,s.y=s.g.centroid.x,s.g.centroid.y
        if not s.g.contains(Point(s.x,s.y)): s.x,s.y=c.x,c.y
        s.r=random.Random(int(s.x));s.keep=[];s.name=name;s.rail=unary_union([r['l'] for r in rails if r['l'].distance(s.g)<5]) if any(r['l'].distance(s.g)<5 for r in rails) else None;s.path=[];s.dk=None;s._b={}
        if name and lab: labels.append(dict(t=name,x=s.x,y=s.y-(s.g.bounds[3]-s.g.bounds[1])*.0,c='isle',z=26))
    def inn(s,m):
        if m not in s._b: s._b[m]=s.g.buffer(-m)
        return s._b[m]
    def ok(s,g,m=5): return s.inn(m).contains(g) and not any(k.intersects(g) for k in s.keep) and (s.rail is None or s.rail.distance(g)>7)
    def put(s,u,v,w,d,a=0,m=6,R=90,sm=.34):              # nearest free, dry and fairly level spot
        best=None
        for k in range(int(R/4)):
            for t in np.arange(0,6.28,6.28/max(1,k*5)):
                x,y=s.x+u+k*4*math.cos(t),s.y+v+k*4*math.sin(t);g=_r12(x,y,w+2,d+2,a)
                if s.ok(g,m):
                    q=_sl12(x,y)
                    if q<sm: s.keep.append(g);return x,y
                    if best is None or q<best[0]: best=(q,x,y,g)
        if best: s.keep.append(best[3]);return best[1:3]
        print('isle full',s.name,round(s.x),round(s.y),w,d);return None
    def b(s,u,v,w,d,rf,col,use,n=None,k='house',h=1,a=0,ell=None,sm=.34,m=6):
        q=s.put(u,v,w+(ell[0] if ell else 0),d,a,m,sm=sm)
        if q is None: return None
        ps=[(q[0],q[1],w,d,a,rf,col)]
        if ell: ps[0]=(q[0]-ell[0]/2*math.cos(a),q[1]-ell[0]/2*math.sin(a),w,d,a,rf,col);r_=w/2;ps.append((q[0]+r_*math.cos(a)-ell[2]*math.sin(a),q[1]+r_*math.sin(a)+ell[2]*math.cos(a),ell[0],ell[1],a,rf,ell[3] if len(ell)>3 else col))
        blds.append(dict(parts=ps,k=k,n=n,a=None,h=h,g=unary_union([_r12(*p[:5]) for p in ps]),use=use,public=1));return q
    def poi(s,ic,n,d,q=None,lv=1): 
        if q: pois.append(dict(i=ic,n=n,x=q[0],y=q[1],d=d,lv=lv,set=1))
    def pt(s,k,u,v,r=0,z=1,q=None,free=0):
        x,y=(q[0]+u,q[1]+v) if q else (s.x+u,s.y+v)
        if free or s.inn(1.5).contains(Point(x,y)): pts.append((k,x,y,r,z))
    def many(s,ks,n,u,v,R,z=(.8,1.2),m=4,sea=0,gap=0):
        got=[]
        for _ in range(n*14):
            if len(got)>=n: break
            t,q=s.r.uniform(0,6.28),math.sqrt(s.r.random())*R;x,y=s.x+u+q*math.cos(t),s.y+v+q*math.sin(t);p=Point(x,y)
            if sea:
                if s.g.distance(p)<sea: continue
            elif not s.inn(m).contains(p) or any(k.distance(p)<1.5 for k in s.keep) or any(l.distance(p)<2 for l in s.path) or(s.rail is not None and s.rail.distance(p)<7): continue
            if gap and any(math.dist((x,y),g)<gap for g in got): continue
            got.append((x,y));pts.append((s.r.choice(ks),x,y,s.r.uniform(0,6.28),s.r.uniform(*z)))
        return got
    def ar(s,k,u,v,rx,ry,w=.14,**kw):
        n=26;ph=s.r.uniform(0,6);g=Polygon([(s.x+u+rx*math.cos(t)*(1+w*math.sin(3*t+ph)+w*.6*math.sin(5*t+ph*2)),s.y+v+ry*math.sin(t)*(1+w*math.sin(3*t+ph)+w*.6*math.sin(5*t+ph*2))) for t in np.linspace(0,6.283,n,endpoint=False)]).buffer(3).buffer(-3)
        if not kw.pop('sea',0): g=g.intersection(s.g.buffer(-3))
        if s.rail is not None: g=g.difference(s.rail.buffer(9))
        g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
        if not g.is_empty: areas.append(dict(k=k,g=g,**{'a':0,**kw}));return g
    def box(s,k,q,w,d,a=0,**kw): g=_r12(q[0],q[1],w,d,a);areas.append(dict(k=k,g=g,a=a,**kw));s.keep.append(g);return g
    def shore(s,t):                                       # where a ray from the middle leaves the island, and the outward direction
        d=(math.cos(t),math.sin(t));l=LineString([(s.x,s.y),(s.x+d[0]*3000,s.y+d[1]*3000)]).intersection(s.g.exterior);c=max((p for p in getattr(l,'geoms',[l])),key=lambda p:p.distance(Point(s.x,s.y))) if not l.is_empty else Point(s.x,s.y)
        e=s.g.exterior;m=e.project(c);a,b=e.interpolate((m-14)%e.length),e.interpolate((m+14)%e.length);nx,ny=b.y-a.y,a.x-b.x;L=math.hypot(nx,ny);nx,ny=nx/L,ny/L
        if s.g.contains(Point(c.x+nx*6,c.y+ny*6)): nx,ny=-nx,-ny
        return c.x,c.y,nx,ny
    def dock(s,t,L=34,w=3,boat='boat',k='pier',head=0):   # a jetty square to the shore; returns the landing
        x,y,nx,ny=s.shore(t);g=LineString([(x-nx*9,y-ny*9),(x+nx*L,y+ny*L)]).buffer(w/2,cap_style=2)
        if head: g=unary_union([g,LineString([(x+nx*L-ny*head,y+ny*L+nx*head),(x+nx*L+ny*head,y+ny*L-nx*head)]).buffer(w/2+.4,cap_style=2)])
        areas.append(dict(k=k,g=g,a=math.atan2(ny,nx)));a=math.atan2(ny,nx)
        if boat: pts.append((boat,x+nx*(L-9)-ny*(w/2+3.2),y+ny*(L-9)+nx*(w/2+3.2),a,1))
        s.dk=(x-nx*9,y-ny*9);s.dn=(nx,ny);s.dt=(x+nx*L,y+ny*L);s.keep.append(Point(s.dk).buffer(4));return s.dk
    def way(s,*q,w=2,k='path',n=None):                    # a trodden way, bent a little, kept inside the shore
        q=[p for p in q if p]
        P=[q[0]]
        for a,b in zip(q,q[1:]):
            L=math.dist(a,b);m=max(1,int(L/45))
            for i in range(1,m+1):
                f=i/m;x,y=a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
                if i<m: o=s.r.uniform(-.1,.1)*min(L,90);x+=-(b[1]-a[1])/L*o;y+=(b[0]-a[0])/L*o
                if not s.inn(5).contains(Point(x,y)): p=s.inn(7);p=max(getattr(p,'geoms',[p]),key=lambda g:g.area) if not p.is_empty else s.g;c=p.exterior.interpolate(p.exterior.project(Point(x,y)));x,y=c.x,c.y
                P.append((x,y))
        l=_cv(P,6)
        if l.length>4: s.path.append(l);roads.append(dict(c=k,n=n,l=l,w=w,isl=2,br=[],tn=[],bt=[]))
        return l
    def clear(s):                                         # nothing grows on roofs, paths and yards
        z=unary_union([k.buffer(2) for k in s.keep]+[l.buffer(2.4) for l in s.path]) if s.keep or s.path else None
        return z
ISL=[]
from shapely.prepared import prep as _prep
_LP12=_prep(LAND)
def isle(x,y,name=None,lab=1): s=Isle(x,y,name,lab);ISL.append(s);return s
_wall=('gable','#e9dfcb');door=lambda q,d,a=0:(q[0]-d*math.sin(a),q[1]+d*math.cos(a)) if q else None
def ring(s,pts_,k='fence',close=1): lines.append(dict(k=k,l=LineString([(s.x+a,s.y+b) for a,b in pts_+(pts_[:1] if close else [])])))
# ================================================================ islands the trains cross
exec(open('/tmp/h/seapost.py').read())
exec(open('/tmp/h/isles.py').read())
# ================================================================ fire lookouts on the two forest ridges and the freight landings of the villages
def _tower12(n,x0,y0,txt,R=900):
    best=None
    for i in range(-15,16):
        for j in range(-15,16):
            x,y=x0+i*R/15,y0+j*R/15
            if not _LP12.contains(Point(x,y).buffer(60)) or _sl12(x,y)>.3: continue
            h=float(H[int(y/6),int(x/6)])
            if best is None or h>best[0]: best=(h,x,y)
    if not best: print('no ridge',n);return
    _,x,y=best;g=_r12(x,y,7,7);bl=[b for b in blds if b['g'].distance(g)<8]
    if bl: x+=22;g=_r12(x,y,7,7)
    blds.append(dict(parts=[(x,y,7,7,0,'hip','#7a5b42'),(x+8,y+5,6,5,0,'gable','#8f7a5a')],k='tower',n=n,a=None,h=6,g=unary_union([g,_r12(x+8,y+5,6,5)]),use='四条腿的木塔，梯子有三十六级',public=1));pts[:]=[p for p in pts if not(abs(p[1]-x)<16 and abs(p[2]-y)<14 and p[0] in('pine','round','bamboo','redmaple'))];pts.extend([('barrel',x-6,y+4,0,1),('barrel',x-7.4,y+4,0,1),('telescope',x,y+6,0,1),('flag',x-6,y-5,0,1)]);pois.append(dict(i='fire',n=n,x=x,y=y,d=txt,lv=1,set=1))
    q=min((r['l'].interpolate(r['l'].project(Point(x,y))) for r in roads if r['c'] in('trail','rural','hw','lane') and r['l'].distance(Point(x,y))<1500),key=lambda q:q.distance(Point(x,y)),default=None)
    if q is not None and q.distance(Point(x,y))<1500: 
        A,B=(q.x,q.y),(x,y+8);L=math.dist(A,B);l=_cv([A]+[(A[0]+(B[0]-A[0])*f-(B[1]-A[1])/L*o,A[1]+(B[1]-A[1])*f+(B[0]-A[0])/L*o) for f,o in((.25,L*.06),(.5,-L*.05),(.75,L*.04))]+[B]);
        if _LP12.contains(l) and not any(w.intersects(l) for w in _w12): roads.append(dict(c='trail',n=None,l=l,w=2.4,isl=2,br=[],tn=[],bt=[]))
        else: print('tower without a path',n)
_w12=[a['g'] for a in areas if a['k'] in('water','lake','pool')]
_tower12('南坡望火塔',5200,8200,'春天烧田、秋天烧草，烟的颜色都不一样。值班的人看一眼就知道要不要打电话。')
_tower12('枫岭望火塔',25500,8200,'整座山都是红的，所以他找的不是红色，是动。')
_tower12('竹岭望火塔',22300,13900,'竹林起雾像冒烟，每年都有人白跑一趟。')
CARGO12=[]
def _landing(n,kind):                                    # a working quay beside the fishing jetty, or on the nearest free shore
    if n not in hc: print('no village',n);return
    X_,Y_=hc[n];nb=[b_['g'] for b_ in blds if math.dist(b_['parts'][0][:2],(X_,Y_))<1500];ng=[a_['g'] for a_ in areas if a_['k'] in('pier','quay','platform','water') and a_['g'].distance(Point(X_,Y_))<1400];nr=[r_['l'] for r_ in rails if r_['l'].distance(Point(X_,Y_))<1400]
    isl_=min(_isl,key=lambda g:g.distance(Point(X_,Y_)));e_=isl_.exterior;m0=e_.project(Point(X_,Y_));ok_=None
    for w_ in sorted((m0+k_*14*s_ for k_ in range(100) for s_ in(1,-1)),key=lambda w_:e_.interpolate(w_%e_.length).distance(Point(X_,Y_))):
        c=e_.interpolate(w_%e_.length);A,B=e_.interpolate((w_-14)%e_.length),e_.interpolate((w_+14)%e_.length);ux,uy=B.y-A.y,A.x-B.x;l_=math.hypot(ux,uy)
        if l_<18: continue
        ux/=l_;uy/=l_
        if isl_.contains(Point(c.x+ux*6,c.y+uy*6)): ux,uy=-ux,-uy
        if isl_.distance(Point(c.x+ux*60,c.y+uy*60))<34: continue
        a=math.atan2(uy,ux);g=_r12(c.x-ux*8,c.y-uy*8,30,17,a);g2=_r12(c.x+ux*22,c.y+uy*22,40,26,a)
        if _sl12(c.x-ux*16,c.y-uy*16)>.3 or any(q_.distance(g)<3 for q_ in nb) or any(q_.distance(g.union(g2))<9 for q_ in ng) or any(q_.distance(g)<12 for q_ in nr): continue
        ok_=c;break
    if ok_ is None: print('no landing',n);return
    x,y=c.x-ux*10,c.y-uy*10;v=0;f=lambda u,v:(x+ux*u-uy*v,y+uy*u+ux*v)
    q=min((r_['l'].interpolate(r_['l'].project(Point(x,y))) for r_ in roads if r_['c'] in('rural','lane','street','hw','path') and r_['l'].distance(Point(x,y))<900),key=lambda q:q.distance(Point(x,y)),default=None)
    if q is not None and q.distance(Point(x,y))>4:
        try: l=route([(q.x,q.y),f(-10,0)],Hq,Ct,.2,60,1.,1);l=LineString([(q.x,q.y)]+list(l.coords)[1:-1]+[f(-10,0)])
        except Exception: l=LineString([(q.x,q.y),f(-10,0)])
        if _LP12.contains(l): roads.append(dict(c='lane',n=None,l=l,w=4,isl=2,ham=1,br=[],tn=[],bt=[]))
        else: print('landing road over water',n)
    print('landing',n,round(x),round(y),round(math.dist((x,y),(X_,Y_))))
    e=0
    while e<60 and _LP12.contains(Point(f(e,v))): e+=2
    areas.append(dict(k='quay',g=LineString([f(-10,v),f(e+14,v)]).buffer(7,cap_style=2),a=a));pts.append(('crane_b',*f(e+4,v-3),a,1));c_={'fish':('fishbox','fishbox','reefer'),'ore':('cont_r','crate','lorry'),'goods':('crate','cont_b','van'),'wood':('logs','logs','lorry')}[kind]
    pts.extend([(c_[0],*f(-3,v+3),a,1),(c_[0],*f(1,v+3.4),a,1),(c_[1],*f(2,v-3.6),a,1),(c_[2],*f(-8,v),a,1),('bollard',*f(e+12,v+5),a,1),('bollard',*f(e+12,v-5),a,1),({'fish':'reefer' if 0 else 'coaster','ore':'coaster','goods':'lighter','wood':'logbarge'}[kind],*f(e+20,v-1),a+1.57,1)]);CARGO12.append((n,f(e+30,v)))
    pois.append(dict(i='box',n=n+'小货码头',x=f(-2,v)[0],y=f(-2,v)[1],d={'fish':'鱼装进碎冰，一小时内要上船。','ore':'红石和陶器从这里上船，回来时船舱里装的是面粉。','goods':'米、油、玻璃和报纸都从这里进村。','wood':'木头和竹子扎成排，跟着潮水走。'}[kind],lv=0,set=1))
for n,k in(('北角渔港','fish'),('东望港','ore'),('极光湾','goods'),('西湾村','goods'),('石滩','goods'),('长滩村','fish'),('青榄村','goods'),('南灯村','wood'),('潮见村','fish'),('风渡村','goods'),('竹里村','wood'),('东角村','goods'),('南角','fish'),('椰影岛','goods'),('贝壳岛','goods')): _landing(n,k)
# trees off roofs, paths and yards of the islands
_z=[k.buffer(2) for s in ISL for k in s.keep]+[l.buffer(2.6) for s in ISL for l in s.path]
from shapely.strtree import STRtree as _ST12
_t=_ST12(_z);_new=set();_n0=len(pts)
pts[:]=[p for p in pts if not(p[0] in('round','palm','pine','sakura','redmaple','bamboo','jpine','ginkgo','cypress','bush','shrub','birch','olive') and p[4]<3 and any(_z[i].contains(Point(p[1],p[2])) for i in _t.query(Point(p[1],p[2]))))]
print('small islands',len(ISL),'trees cleared',_n0-len(pts))
for p in pois:
    if p['i']=='note': p['i']='music'
