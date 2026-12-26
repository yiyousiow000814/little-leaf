# finding room for a facility on the finished map, and laying it out in metres (exec'd in civic.py)
_CC=('hw','main','street','rural','lane');_SOFT={'pasture','graze','longgrass','hayfield','swath','spot','urban','glade','fallow','meadow','farm','knoll','moss','fern','herb','heathturf'}
class _World:                                            # everything that is in the way, looked up quickly
    def __init__(w):
        g=[b['g'].buffer(2) for b in blds]+[r['l'].buffer(r['w']/2+1.6) for r in roads if r['c']!='ghost']+[r['l'].buffer(5) for r in rails]+[a['g'] for a in areas if a['k'] not in _SOFT]+[l['l'].buffer(1.5) for l in lines if l['k'] not in('ferry','cargo','power','cable','rope','rope2','hv')]
        _n=len(blds);_rr=[r for r in roads if r['c']!='ghost'];w.car={_n+i for i,r in enumerate(_rr) if r['c'] in _CC and not r.get('tn') };w.src={_n+i:r for i,r in enumerate(_rr)};w.foot={_n+i for i,r in enumerate(_rr) if r['c'] not in _CC}
        w.t=STRtree(g);w.g=g;w.new=[];w.rd=[r for r in roads if r['c'] in _CC and not r.get('tn')];w.rt=STRtree([r['l'] for r in w.rd])
    def hit(w,q): return any(w.g[i].intersects(q) for i in w.t.query(q)) or any(n.intersects(q) for n in w.new) or WP.intersects(q)
    def road(w,p,R=600,cls=_CC):
        best=None
        for i in w.rt.query(p.buffer(R)):
            if w.rd[i]['c'] in cls:
                d=w.rd[i]['l'].distance(p)
                if best is None or d<best[0]: best=(d,w.rd[i])
        return best
_WD=_World();CIVIC=[]
from PIL import Image as _I9,ImageDraw as _D9
def _mask():                                             # how far each 8 m cell is from the nearest thing in the way
    im=_I9.new('1',(28008//8+1,17604//8+1),0);d=_D9.Draw(im)
    for g in _WD.g:
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and not u.is_empty: d.polygon([(x/8,y/8) for x,y in u.exterior.coords],fill=1)
    return ndi.distance_transform_edt(~np.asarray(im))*8
_FAR=_mask()                                    # what was built, for the game tables
def _rise(x,y,a,w,d):
    v=[hz(*off(x,y,a,i*w/2,j*d/2)) for i in(-1,-.5,0,.5,1) for j in(-1,-.5,0,.5,1)];return max(v)-min(v)
import heapq as _hq
def _way(G_,own,w,c,Q=4.,R=720,m=1.):
    """cheapest way from any gate to a car road: buildings, tracks and other plots are walls, water and steep ground cost more"""
    cx,cy=own.centroid.x,own.centroid.y;n=int(2*R/Q);x0,y0=cx-R,cy-R;im=_I9.new('L',(n,n),0);d=_D9.Draw(im);bx=Point(cx,cy).buffer(R*1.5,quad_segs=1);T=lambda g,f:[d.polygon([((x-x0)/Q,(y-y0)/Q) for x,y in u.exterior.coords],fill=f) for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
    ids=list(_WD.t.query(bx));cr=[i for i in ids if i in _WD.car];[T(_WD.g[i],3) for i in ids if i in _WD.foot]
    for g in getattr(WATER.intersection(bx),'geoms',[WATER.intersection(bx)]): T(g,2)
    [T(_WD.g[i].buffer(w/2*m) if m else _WD.g[i],1) for i in ids if i not in _WD.car and i not in _WD.foot];[T(g.buffer(w/2*m),1) for g in _WD.new if g.intersects(bx)];T(own.buffer(w/2+.5 if m else .5),1)
    [T(_WD.g[i],4) for i in cr];[T(b.buffer(4+w),1) for i in cr for b in(_WD.src[i].get('br') or []) if b.intersects(bx)];M=np.asarray(im);H_={};D={};P={};q=[]
    def h(i,j):
        if (i,j) not in H_: H_[i,j]=float(hz(x0+(i+.5)*Q,y0+(j+.5)*Q))
        return H_[i,j]
    for k,(a,b,p) in enumerate(G_):
        dx,dy=a[0]-b[0],a[1]-b[1];L=math.hypot(dx,dy) or 1;t=(a[0]+dx/L*(w/2+2+Q),a[1]+dy/L*(w/2+2+Q));i,j=int((t[0]-x0)/Q),int((t[1]-y0)/Q)
        if M[j,i] in(0,3,4): D[i,j]=p;P[i,j]=(None,k);_hq.heappush(q,(p,i,j))
    e=None
    while q:
        v,i,j=_hq.heappop(q)
        if v>D[i,j]: continue
        if M[j,i]==4: e=(i,j);break
        for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            I,J=i+a,j+b
            if not(0<=I<n and 0<=J<n) or M[J,I]==1: continue
            g=Q*math.hypot(a,b);z=abs(h(I,J)-h(i,j))/g;f=v+g*(1+(12*z)**2*.5)*(9 if M[J,I]==2 else 1)
            if f<D.get((I,J),1e18): D[I,J]=f;P[I,J]=((i,j),None);_hq.heappush(q,(f,I,J))
    if e is None: return _way(G_,own,w,c,2.,420,0) if m else None
    o=[];t=e
    while t: o.append((x0+(t[0]+.5)*Q,y0+(t[1]+.5)*Q));k=P[t][1];t=P[t][0]
    z=_WD.road(Point(o[0]),40);m=z[1]['l'].interpolate(z[1]['l'].project(Point(o[0])));a,b,_=G_[k];l=LineString(o[1:]+[a]) if len(o)>2 else LineString([o[0],a]) if len(o)>1 else LineString([(m.x,m.y),a]);C=list(l.simplify(3.2).coords)
    if len(o)>1:
        m=z[1]['l'].interpolate(z[1]['l'].project(Point(C[0])));C=[(m.x,m.y)]+C
    C[-1]=a;C=C if len(C)<3 else smooth(C,5);return LineString(list(C)+[b])
class Site:
    """a free, fairly level plot near (x,y). near='road': beside a road, the front (v<0) towards it. inside(x,y) can refuse a spot"""
    def __init__(s,x,y,w,d,R=500,name='',a=None,near='road',kind=None,rise=None,ok=None,way='lane',ww=5.,gap=2.,mind=0,maxroad=400,edge=1.5):
        s.ok=False;s.name=name;s.gate=None;rise=rise if rise is not None else max(2.4,.035*max(w,d));c=[];st=10 if max(w,d)<90 else 20
        for i in range(-int(R/st),int(R/st)+1):
            for j in range(-int(R/st),int(R/st)+1):
                e=math.hypot(i*st,j*st)
                if mind<=e<=R: c.append((e,x+i*st,y+j*st))
        c.sort()
        for e,X,Y_ in c:
            p=Point(X,Y_)
            if not(0<X<28000 and 0<Y_<17600) or _FAR[int(Y_/8),int(X/8)]<min(w,d)/2-8 or not _LPB.contains(p) or (ok and not ok(X,Y_)): continue
            z=_WD.road(p,maxroad)
            if z is None and near=='road': continue
            if near=='road':
                r=z[1]
                if abs(z[0]-(d/2+r['w']/2+gap+3))>9: continue
                q=r['l'].project(p);u,v=r['l'].interpolate(max(0,q-12)),r['l'].interpolate(min(r['l'].length,q+12));t=math.atan2(v.y-u.y,v.x-u.x);m=r['l'].interpolate(q);A=[t if -(X-m.x)*math.sin(t)+(Y_-m.y)*math.cos(t)>0 else t+math.pi]
            else: A=[a] if a is not None else [k*math.pi/8 for k in range(8)]
            for t in A:
                g=rect(X,Y_,w+2*edge,d+2*edge,t)
                if _rise(X,Y_,t,w,d)>rise or not _LPB.contains(g) or _WD.hit(g): continue
                s.ok=True;s.x,s.y,s.a=X,Y_,t;break
            if s.ok: break
        if not s.ok: print('CIVIC no room',name,round(x),round(y),w,d);s.x=s.y=-9e3;s.a=0;s.w,s.d=w,d;return
        s.w,s.d=w,d;s.g=rect(s.x,s.y,w,d,s.a);_WD.new.append(s.g.buffer(2));CLEAR.append(s.g);CIVIC.append(dict(n=name,x=round(s.x),y=round(s.y),w=w,d=d))
        if kind: s.ar(kind,0,0,w,d)
        if way: s.join(way,ww)
    def __call__(s,u,v): return off(s.x,s.y,s.a,u,v)
    def ar(s,k,u,v,w,d,r=0,**kw): g=rect(*s(u,v),w,d,s.a+r);areas.append(dict(k=k,g=g,a=s.a+r,**kw)) if s.ok else 0;return g
    def disc(s,k,u,v,r,**kw): areas.append(dict(k=k,g=Point(s(u,v)).buffer(r),a=s.a,**kw)) if s.ok else 0
    def shape(s,k,P,**kw): areas.append(dict(k=k,g=Polygon(smooth([s(*p) for p in P],6,True)).buffer(0),a=s.a,**kw)) if s.ok else 0
    def b(s,u,v,w,d,rf,col,use=None,n=None,k='ware',h=1,r=0):
        if not s.ok: return
        g=[(*s(u,v),w,d,s.a+r,rf,col)];q=Point(g[0][:2]).buffer(w/2) if rf in('dome','cone','round') else rect(*g[0][:5]);b=dict(parts=g,k=k,n=n,a=None,h=h,g=q,public=1)
        if use: b['use']=use
        blds.append(b);return b
    def wing(s,b,u,v,w,d,rf,col,r=0):                      # one more part of the same building
        if b: p=(*s(u,v),w,d,s.a+r,rf,col);b['parts'].append(p);b['g']=unary_union([b['g'],Point(p[:2]).buffer(w/2) if rf in('dome','cone','round') else rect(*p[:5])])
    def pt(s,k,u,v,r=0,z=1):
        if s.ok: pts.append((k,*s(u,v),s.a+r,z))
    def row(s,k,u0,v0,u1,v1,n,r=0,z=1): [s.pt(k,u0+(u1-u0)*i/max(1,n-1),v0+(v1-v0)*i/max(1,n-1),r,z) for i in range(n)]
    def line(s,k,P,sm=0,**kw):
        if s.ok: q=[s(*p) for p in P];lines.append(dict(k=k,l=LineString(smooth(q,6) if sm else q),**kw))
    def way(s,P,c='path',w=3.,sm=0,n=None):
        if s.ok: q=[s(*p) for p in P];roads.append(dict(c=c,n=n,l=LineString(smooth(q,5) if sm else q),w=w,br=[],tn=[],isl=2))
    def fence(s,gates=((0,-1),),m=.6,k='fence',gw=4.5):    # round the plot, with openings: (u,side) side -1 front, 1 back
        w,d=s.w/2-m,s.d/2-m;l=LineString([(-w,-d),(w,-d),(w,d),(-w,d),(-w,-d)])
        own=getattr(s,'gate',None)
        for u,e in gates:
            if own is None or len(gates)>1: l=l.difference(Point(u,d*e).buffer(gw))
        if own:
            dx,dy=own[0]-s.x,own[1]-s.y;l=l.difference(Point(dx*math.cos(s.a)+dy*math.sin(s.a),-dx*math.sin(s.a)+dy*math.cos(s.a)).buffer(s.gw+.6))
        for q in getattr(l,'geoms',[l]): s.line(k,list(q.coords))
    def join(s,c='lane',w=5.,u=0,side=-1):                 # from the nearest side of the plot to the road, round everything in the way and never across the plot itself
        if not s.ok: return
        G_=[(s(0,-s.d/2-.4),s(0,-s.d/2+1.),0),(s(0,s.d/2+.4),s(0,s.d/2-1.),14),(s(-s.w/2-.4,0),s(-s.w/2+1.,0),14),(s(s.w/2+.4,0),s(s.w/2-1.,0),14)]
        l=_way(G_,s.g,w,c)
        if l is None: print('CIVIC no way',s.name);return
        s.gate=l.coords[-1];s.gw=w/2+1.2
        r=dict(c=c,n=None,l=l,w=w,br=[],tn=[],isl=2);wb=l.intersection(WATER);r['br']=[u_ for u_ in getattr(wb,'geoms',[wb]) if u_.geom_type=='LineString' and u_.length>1];roads.append(r);CLEARL.append(l.buffer(w/2+1.5));_WD.new.append(l.buffer(w/2+1.5))
    def poi(s,ic,n,d,u=0,v=0,lv=1):
        if s.ok: x,y=s(u,v);pois.append(dict(i=ic,n=n,x=x,y=y,d=d,lv=lv,set=1))
    def cap(s,t,u,v): 
        if s.ok: x,y=s(u,v);labels.append(dict(c='part',t=t,x=x,y=y))
    def rec(s,**kw):
        if s.ok: CIVIC[-1 if CIVIC[-1]['n']==s.name else next(i for i,c in enumerate(CIVIC) if c['n']==s.name)].update(kw)
CLEAR=[];CLEARL=[];_cr=rng_(7071)
def carpark(s,u0,v0,w,d,n,fill=.55,ev=2,dis=2,shade=1):      # bays 3 x 5.2 m on both sides of 6 m aisles; stops at n places
    rows=[];v=v0-d/2+2.8
    while v+8.6<=v0+d/2+.1: rows+=[(v,0),(v+11.2,math.pi)];v+=16.6
    if not rows: rows=[(v0-d/2+2.8,0)]
    c=0;per=int((w-2)/3)
    for ri,(v,r) in enumerate(rows):
        if v+2.6>v0+d/2+.1: continue
        for i in range(per):
            if c>=n: break
            if shade and i%9==8: s.pt('round',u0-w/2+1+3*(i+.5),v,0,.55);continue
            u=u0-w/2+1+3*(i+.5);a=ri==0 and i<dis;s.pt('baya' if a else 'bay',u,v,r);c+=1
            if ri==0 and dis<=i<dis+ev: s.pt('evpost',u,v-2.9,r)
            elif _cr.random()<fill*(.5 if a else 1): s.pt(_cr.choice(('car','car2','car_r','car_g','car_y','car_w','car_v')),u,v+_cr.uniform(-.2,.2),r+1.5708+(math.pi if _cr.random()<.4 else 0))
    if s.ok and s.gate:                                  # nobody parks in the entrance
        n=len(pts);dx,dy=s.x-s.gate[0],s.y-s.gate[1];L=math.hypot(dx,dy) or 1;E=LineString([s.gate,(s.gate[0]+dx/L*7,s.gate[1]+dy/L*7)]).buffer(s.gw+.6);c-=sum(p[0] in('bay','baya') and E.contains(Point(p[1],p[2])) for p in pts[-400:])
        pts[:]=pts[:max(0,n-400)]+[p for p in pts[max(0,n-400):] if not((p[0] in('bay','baya','evpost','round') or p[0].startswith('car')) and E.contains(Point(p[1],p[2])))]
    return c
def up(name,x,y,m,river=None):                             # a spot on the bank m metres up (+) or down (-) the nearest river
    R_=[r for r in RIVL if (river is None or r[1]==river)];l=min(R_,key=lambda r:r[0].distance(Point(x,y)))[0];q=l.project(Point(x,y))-m;p=l.interpolate(min(max(30,q),l.length-30));return p.x,p.y
RIVL=[]
for _p in [p for p,w in WAT['rl']]:
    _l=LineString([(float(a),float(b)) for a,b in _p]);_l=_l if hz(*_l.coords[0])>=hz(*_l.coords[-1])-1 else LineString(list(_l.coords)[::-1]);RIVL.append((_l,None))
