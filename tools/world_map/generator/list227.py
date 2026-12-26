# zebras that ran up onto the pavement end at the kerb; a path stops at a wooden floor and does not run over it
import shapely, math, numpy as _np, copy as _cp
wt=STRtree(S['w']);tid=[i for i,t in enumerate(PT) if t[0]=='tactile'];tt=STRtree([Point(PT[i][1],PT[i][2]) for i in tid]);nz=nt=0;Zz=[]
for i,t in enumerate(PT):
    if not t[0].startswith('zeb'): continue
    n0=int(t[0][3:]);L=n0*t[4];c,s=math.cos(t[3]),math.sin(t[3]);cut={}
    for e in(1,-1):
        v=[]
        for q in(-1.1,0,1.1):
            m=0
            for d in _np.arange(.05,2.4,.05):
                if len(wt.query(Point(t[1]+e*(L/2-d)*c-q*s,t[2]+e*(L/2-d)*s+q*c),predicate='intersects')): m=d
            v.append(m)
        cut[e]=sorted(v)[1] if max(v)>.34 else 0
    if max(cut.values())<.3: continue
    A=(t[1]+(L/2-cut[1])*c,t[2]+(L/2-cut[1])*s);B=(t[1]-(L/2-cut[-1])*c,t[2]-(L/2-cut[-1])*s);L2=L-cut[1]-cut[-1]
    N=min(range(4,17),key=lambda n:abs(L2/n-1));PT[i]=('zeb%d'%N,(A[0]+B[0])/2,(A[1]+B[1])/2,t[3],L2/N)+tuple(t[5:]);nz+=1;Zz.append([round(t[1],1),round(t[2],1),16])
    for e,E_ in((1,A),(-1,B)):
        if cut[e]<.3: continue
        old=Point(t[1]+e*L/2*c,t[2]+e*L/2*s)
        for j in tt.query(old.buffer(1.7),predicate='intersects'):
            x=tid[int(j)];u=PT[x];off=(u[1]-E_[0])*e*c+(u[2]-E_[1])*e*s
            if off>1.0 and abs(-(u[1]-old.x)*s+(u[2]-old.y)*c)<1: PT[x]=(u[0],u[1]-e*c*(off-.86),u[2]-e*s*(off-.86))+tuple(u[3:]);nt+=1
DK_=STRtree([a['g'] for a in AR if a['k']=='deck']);np_=0
for r in list(RD):
    if r.get('gone') or r['c'] not in('path','trail') or r['n'] or r.get('br'): continue
    J=DK_.query(r['l'],predicate='intersects')
    for j in J:
        d=DK_.geometries[int(j)];q=r['l'].intersection(d)
        if q.length<1.25 or d.area<60 or (4639-q.centroid.x)**2+(9382-q.centroid.y)**2<900 or S and any(g.intersection(d).area>1 for g in [S['f'][int(z)] for z in STRtree(S['f']).query(q,predicate='intersects')]): continue
        o=r['l'].difference(d.buffer(r['w']*.68));o=[u for u in getattr(o,'geoms',[o]) if u.length>1.5]
        if not o: continue
        r['l']=o[0]
        for u in o[1:]: x=_cp.deepcopy(r);x['l']=u;RD.append(x)
        np_+=1;Zz.append([round(q.centroid.x,1),round(q.centroid.y,1),16])
print('zebras',nz,'tactile',nt,'paths',np_);json.dump(Zz,open('/tmp/bt/z227.json','w'))
