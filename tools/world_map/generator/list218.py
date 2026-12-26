# where two kerb lines pass each other by a hand's width, one smooth kerb; the paving on both sides goes with it
import numpy as np, collections as _co, shapely
from shapely.ops import substring as _sub, split as _split
E=S['ed'];n=_co.Counter();Q=[];IX=[i for i,l in enumerate(E) if l.geom_type=='LineString' and l.length>1.2];T=STRtree([E[i] for i in IX]);cur={i:E[i] for i in IX};tr={}
def _ends(l,e): return l if e==-1 else LineString(list(l.coords)[::-1])     # so that the end in question is the last point
seen=set();LK=[]
_B8=STRtree([b['g'] for b in BL])
for i in IX:
    for e in(0,-1):
        l=E[i];p=Point(l.coords[e])
        for jj in T.query(p,predicate='dwithin',distance=.75).tolist():
            j=IX[jj]
            if j==i: continue
            m=E[j];s=m.project(p);z=m.interpolate(s);q=l.interpolate(.8 if e==0 else l.length-.8);d=math.hypot(p.x-q.x,p.y-q.y) or 1;u=((p.x-q.x)/d,(p.y-q.y)/d);a=(z.x-p.x,z.y-p.y);h=math.hypot(*a)
            if h<.12 or abs(a[0]*u[1]-a[1]*u[0])<.1: continue
            fe=-1 if m.length-s<s else 0;ne=min(s,m.length-s)
            if ne>2.5: n['middle']+=1;continue
            if (i,e) in seen or (j,fe) in seen: continue
            la=_ends(l,e);lb=_ends(m,fe);t=1.1
            if la.length<t+.6 or lb.length<ne+.9: n['short']+=1;continue
            A=la.interpolate(la.length-t);A0=la.interpolate(la.length-t-.4);ua=np.array([A.x-A0.x,A.y-A0.y]);ua/=np.hypot(*ua);B=None
            for r in np.arange(0,min(lb.length-.5,6),.2):
                b=lb.interpolate(lb.length-r)
                if (b.x-A.x)*ua[0]+(b.y-A.y)*ua[1]>=2.2: B=b;break
            if B is None: n['no far point']+=1;continue
            B0=lb.interpolate(lb.length-r-.4);ub=np.array([B0.x-B.x,B0.y-B.y]);ub/=np.hypot(*ub)
            if ua@ub<.55: n['bent']+=1;continue
            a_=np.array([A.x,A.y]);b_=np.array([B.x,B.y]);D=np.hypot(*(b_-a_));k=np.linspace(0,1,9)[:,None];K=(2*k**3-3*k**2+1)*a_+(k**3-2*k**2+k)*ua*D+(-2*k**3+3*k**2)*b_+(k**3-k**2)*ub*D;K=LineString(K)
            if K.length>D*1.15 or len(_B8.query(K,predicate='intersects')): n['odd']+=1;continue
            seen|={(i,e),(j,fe)};tr.setdefault(i,{})[e]=t;tr.setdefault(j,{})[fe]=r;LK.append(K);n['joined']+=1;Q.append([round(K.centroid.x,1),round(K.centroid.y,1),36]);break
for i,d in tr.items():
    l=E[i];a=d.get(0,0);b=l.length-d.get(-1,0);E[i]=_sub(l,a,b) if b-a>.3 else None
S['ed']=[l for l in E if l is not None]+LK
# the ground on both sides
MK=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];mt=STRtree([S['m'][k][i] for k,i in MK]);wt=STRtree(S['w']);MM={};WW={}
for K in LK:
    c=K.buffer(.75,cap_style=2);P=[g for g in getattr(_split(c,K),'geoms',[])]
    if len(P)!=2: n['no split']+=1;continue
    mi=[int(x) for x in mt.query(c,predicate='intersects')];wi=[int(x) for x in wt.query(c,predicate='intersects')]
    if not mi: n['no road']+=1;continue
    M0=lambda x: MM.get(x,S['m'][MK[x][0]][MK[x][1]]);W0=lambda x: WW.get(x,S['w'][x])
    am=[sum(M0(x).intersection(g).area for x in mi)/g.area for g in P];R,V=(P[0],P[1]) if am[0]>am[1] else (P[1],P[0])
    if max(am)<.6 or min(am)>.62: n['unclear']+=1;continue
    x0=max(mi,key=lambda x:M0(x).intersection(c).area);aw=sum(W0(x).intersection(V).area for x in wi)/V.area
    if aw>.25:
        y0=max(wi,key=lambda x:W0(x).intersection(c).area);add=unary_union([M0(x).intersection(V) for x in mi]);WW[y0]=unary_union([W0(y0),add.buffer(.01)]);n['paving']+=1
    for x in mi: MM[x]=M0(x).difference(V)
    for x in wi: WW[x]=W0(x).difference(R)
    MM[x0]=unary_union([M0(x0),R.buffer(.01)])
def _pp(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.15]
new={k:[] for k in S['m']}
for x,(k,i) in enumerate(MK): new[k]+=_pp(MM[x]) if x in MM else [S['m'][k][i]]
for k in new: S['m'][k]=new[k]
S['w']=[u for x,g in enumerate(S['w']) for u in(_pp(WW[x]) if x in WW else [g])]
print(dict(n));json.dump(Q,open('/tmp/bt/z218.json','w'))
