# spikes in the edge between road and pavement: a short stretch of the edge is drawn again as one smooth curve
import shapely, math, collections as _co, numpy as _np
M_=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];G_=[S['m'][k][i] for k,i in M_];U=unary_union([g.buffer(.04,join_style=2) for g in G_]).buffer(-.04,join_style=2);gt=STRtree(G_);wt=STRtree(S['w'])
import time;_t=time.time();R=.75;KP=STRtree([Point(t[1],t[2]) for t in PT if t[0] in('tactile','lamp','gaslamp','psign','bs_town') or t[0][:3] in('sp_','bs_','zeb') or t[0][:6]=='refuge']);bt=STRtree([b['g'] for b in BL]);n=_co.Counter()
yt=STRtree([a['g'] for a in AR if a['k'] in('asphalt','parking','yard','court','court_d','gravelc','sandlot','snowlot','slab','plaza','platform','quay','deck','pier')])
cl_=STRtree([r['l'] for r in RD if not r.get('gone') and r['c'] not in('path','steps','trail','track')])
def _tn(a): return math.atan2(a[1],a[0])
def _da(a,b): return abs((a-b+math.pi)%(2*math.pi)-math.pi)
add=[];cut=[];Zs=[];cur=[]
for g in getattr(U,'geoms',[U]):
    if g.area<20: continue
    C_=[]
    for sg,c in((1,g.buffer(R).buffer(-R).difference(g.buffer(.03))),(-1,g.difference(g.buffer(-R).buffer(R+.03)))):
        for z in getattr(c,'geoms',[c]):
            if z.geom_type!='Polygon' or not .12<z.area<8 or z.buffer(-.1).is_empty: continue
            y=z.buffer(.3);w=sum(S['w'][int(j)].buffer(.1).intersection(y).area for j in wt.query(y,predicate='intersects'))
            if w<(.35*(y.area-z.area) if sg<0 else .55*z.area): n['no pavement']+=1;continue
            if len(yt.query(z,predicate='dwithin',distance=.3)): n['yard']+=1;continue
            C_.append(z)
    if not C_: continue
    rings=[LineString(r.coords) for r in [g.exterior]+list(g.interiors) if Polygon(r).area>60];done=[];rT=STRtree(rings)
    for z in C_:
        c=z.centroid
        if any(c.distance(p)<2.2 for p in done): n['same spot']+=1;continue
        r=rT.nearest(z) if rings else None;r=rings[int(r)] if r is not None else None
        if r is None or r.distance(z)>.2: n['island']+=1;continue
        Q=_np.asarray(r.coords);D_=_np.r_[0,_np.cumsum(_np.hypot(*(Q[1:]-Q[:-1]).T))];L=D_[-1];at=lambda s:Point(_np.interp(s%L,D_,Q[:,0]),_np.interp(s%L,D_,Q[:,1]));rb=shapely.clip_by_rect(r,*z.buffer(.12).bounds).intersection(z.buffer(.12));ss=[r.project(Point(q)) for h in getattr(rb,'geoms',[rb]) for q in list(h.coords)[::4]+[h.coords[-1]]]
        s0=ss[0];ss=[s0+((s-s0+L/2)%L-L/2) for s in ss];lo,hi=min(ss),max(ss)
        if hi-lo>14: n['too long']+=1;continue
        best=None
        T0=[];T1=[]
        for e in _np.arange(.2,4.6,.3):
            p,q=at(lo-e-.7),at(lo-e);T0.append((e,(q.x,q.y),_tn((q.x-p.x,q.y-p.y))));p,q=at(hi+e),at(hi+e+.7);T1.append((e,(p.x,p.y),_tn((q.x-p.x,q.y-p.y))))
        for e0,A,t0_ in T0:
            for e1,B,t1_ in T1:
                d=math.hypot(B[0]-A[0],B[1]-A[1])
                if d<.8: continue
                h=_tn((B[0]-A[0],B[1]-A[1]));a0,a1=_da(t0_,h),_da(t1_,h);co=a0+a1+.6*abs(a0-a1)+.07*(e0+e1)
                if a0>1.0 or a1>1.0: continue
                if best is None or co<best[0]: best=(co,e0,A,t0_,e1,B,t1_,d)
        if not best: n['no curve']+=1;continue
        co,e0,A,ta,e1,B,tb,d=best;k=d*.36;P=[A,(A[0]+k*math.cos(ta),A[1]+k*math.sin(ta)),(B[0]-k*math.cos(tb),B[1]-k*math.sin(tb)),B]
        cv=[tuple(sum(P[m][q]*v for m,v in enumerate(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))) for q in(0,1)) for t in[x/10 for x in range(11)]]
        old=[(at(lo-e0+s).x,at(lo-e0+s).y) for s in _np.arange(0,hi-lo+e0+e1,.12)]+[B]
        lens=Polygon(old+cv[::-1]).buffer(0) if len(old)>3 else None
        if lens is None or lens.is_empty: n['nothing']+=1;continue
        rg=unary_union([u for u in shapely.polygonize([shapely.node(shapely.MultiLineString([LineString(old),LineString(cv)]))]).geoms]);gc=shapely.clip_by_rect(g,*rg.buffer(1).bounds).buffer(0);pos=rg.difference(gc).buffer(-.004).buffer(.02);neg=rg.intersection(gc).buffer(-.004).buffer(.02)
        if rg.area>14: n['big']+=1;continue
        if len(cl_.query(rg.buffer(-.02),predicate='dwithin',distance=.9)): n['a road runs there']+=1;continue
        if len(bt.query(rg,predicate='dwithin',distance=.3)): n['house']+=1;continue
        if len(KP.query(rg,predicate='dwithin',distance=.1)): n['something on it']+=1;continue
        done.append(c);Zs.append(rg.buffer(.25).union(LineString(cv).buffer(.25)));cur.append(LineString(cv))
        if pos.area>.02: add.append(pos)
        if neg.area>.02: cut.append(neg)
MM={};WW={}
for z in add:
    x0=max((int(j) for j in gt.query(z.buffer(.3),predicate='intersects')),key=lambda j:G_[j].intersection(z.buffer(.4)).area);MM[x0]=unary_union([MM.get(x0,G_[x0]),z])
    for j in wt.query(z,predicate='intersects'): j=int(j);WW[j]=WW.get(j,S['w'][j]).difference(z)
for z in cut:
    J=[int(j) for j in wt.query(z.buffer(.3),predicate='intersects')]
    if not J: continue
    x0=max(J,key=lambda j:S['w'][j].intersection(z.buffer(.4)).area)
    for j in gt.query(z,predicate='intersects'): j=int(j);MM[j]=MM.get(j,G_[j]).difference(z)
    WW[x0]=unary_union([WW.get(x0,S['w'][x0]),z])
def _pp(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.15]
new={k:[] for k in S['m']}
for x,(k,i) in enumerate(M_): new[k]+=_pp(MM[x]) if x in MM else [G_[x]]
for k in new: S['m'][k]=new[k]
S['w']=[u for x,g in enumerate(S['w']) for u in(_pp(WW[x]) if x in WW else [g])]
zt=STRtree(Zs);ed=[]
for l in S['ed']:
    J=zt.query(l,predicate='intersects')
    if not len(J): ed.append(l);continue
    q=l.difference(unary_union([Zs[int(j)] for j in J]));ed+=[u for u in getattr(q,'geoms',[q]) if u.geom_type=='LineString' and u.length>.25]
G2=[g for v in S['m'].values() for g in v];t2=STRtree(G2)
for b in Zs:
    u=unary_union([G2[int(j)].buffer(.04,join_style=2) for j in t2.query(b,predicate='intersects')]).buffer(-.04,join_style=2);q=u.boundary.intersection(b.buffer(.03));q=shapely.line_merge(q) if q.geom_type=='MultiLineString' else q
    ed+=[v for v in getattr(q,'geoms',[q]) if v.geom_type=='LineString' and v.length>.3]
S['ed']=ed;print(time.time()-_t);print('edges drawn again',len(Zs),dict(n));json.dump([[round(z.centroid.x,1),round(z.centroid.y,1),18] for z in Zs],open('/tmp/bt/z226.json','w'))
