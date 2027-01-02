import sys;sys.path.insert(0,"/tmp/lv");import safe
# 院子边缘有落差却没有墙、没有房子挡着的地方
import json,sys,numpy as np,shapely as sh,shapely.geometry as s
from scipy.spatial import cKDTree
def find(nm,J=None,lo=.25,hi=99):
    J=J or json.load(open(f'/tmp/lv/data/{nm}/整平.json'));H=json.load(open(f'/tmp/lv/data/{nm}/房子轮廓.json'))
    po=lambda r:s.Polygon(r['外圈'],r.get('洞',[])).buffer(0)
    hs=[s.Polygon(x).buffer(0) for v in H.values() for x in (v if isinstance(v[0][0],list) else [v])]
    W=[po(c) for o in J['墙'] for c in o['轮廓']];B=sh.STRtree(W+hs)
    pl=[(po(o),o) for o in J['平台']]+[(po(o),o) for o in J['车位']];T=sh.STRtree([g for g,_ in pl])
    Z=[p for k in('门口的地','人行道铺到墙脚') for o in J[k] for p in o.get('点高',[])]
    q=np.load(f'/tmp/lv/data/{nm}/外面的地面.npz');V=np.c_[q['V'],q['Z']]
    K=cKDTree(np.r_[np.array(Z).reshape(-1,3),V][:,:2]);KZ=np.r_[np.array(Z).reshape(-1,3),V][:,2];R=[]
    pz=lambda o,c:o['高']+(c[:,0]-o['中心'][0])*o['斜向东']+(c[:,1]-o['中心'][1])*o['斜向南']
    for i,(g,o) in enumerate(pl):
        for p in sh.get_parts(g):
            r=sh.get_coordinates(sh.segmentize(p.exterior,.25));m=(r[1:]+r[:-1])/2;d=r[1:]-r[:-1];L=np.hypot(*d.T);ok=L>.01;m,d,L=m[ok],d[ok],L[ok];n=np.c_[d[:,1],-d[:,0]]/L[:,None]*(1 if p.exterior.is_ccw else -1)
            e=m+n*.12;
            hit=np.zeros(len(m),bool)
            if i>=len(J['平台']):continue
            a,b=B.query(sh.points(m),'dwithin',.3);hit[a]=True
            z0=pz(o,m);dd,ix=K.query(m+n*.35,k=1);z1=np.where(dd<1.2,KZ[ix],np.nan)
            a,b=T.query(sh.points(m+n*.12),'intersects')
            for x,y in zip(a,b):
                if y!=i:z1[x]=pz(pl[y][1],m[x:x+1])[0]
            bad=~hit&np.isfinite(z1)&(z0-z1>lo)&(z0-z1<hi)
            if lo<.2:                 # 草坡：一段一段的，外面要是地，不是石板
                out=np.ones(len(m),bool);a,b=T.query(sh.points(m+n*.12),'intersects')
                for x,y in zip(a,b):
                    if y!=i:out[x]=False
                bad&=out&(ix>=len(Z));R+=[(i,x,p.exterior.is_ccw,r_[0],r_[1],n[x],float(z0[x]),float(z1[x])) for x,r_ in enumerate(zip(m-d/2,m+d/2)) if bad[x]];continue
            for x in np.where(bad)[0]:R.append((i,o.get('家'),*m[x],float(z0[x]),float(z1[x]),float(L[x]),*n[x]))
    return R

def chains(R):        # 同一块平台、挨着、同方向的连成一段
    R=sorted(R,key=lambda r:r[0]);o=[]
    for r in R:
        for c in o:
            if c[-1][0]==r[0] and np.hypot(c[-1][2]-r[2],c[-1][3]-r[3])<.45 and c[-1][7]*r[7]+c[-1][8]*r[8]>.9:c.append(r);break
        else:o.append([r])
    return o
def _p(t):return sh.union_all([q for q in sh.get_parts(sh.get_parts(t)) if q.geom_type=='Polygon'])
def gaps(nm,J,W,hs):      # 房子、围墙、车位和院子中间漏掉的窄缝，用院子的面补上
    po=lambda r:sh.make_valid(s.Polygon(r['外圈'],r.get('洞',[])).buffer(0))
    P=[po(o) for o in J['平台']];X=[po(o) for k in('车位','门口的地','人行道铺到墙脚','空地') for o in J.get(k,[])]
    Zq=np.load(f'/tmp/lv/data/{nm}/外面的地面.npz');T=sh.make_valid(sh.polygons(Zq['V'][Zq['F']]));A=P+W+hs+X;TA=sh.STRtree(A);TT=sh.STRtree(T);o=[];seen=s.Point()
    def U(l):
        l=[_p(sh.make_valid(x)) for x in l]
        for e in(0,.0007,.0019,.004):
            try:return sh.union_all([x.buffer(e) for x in l] if e else l,grid_size=.001)
            except sh.errors.GEOSException:pass
        return l[0]
    for i,g in enumerate(P):
        if g.is_empty:continue
        k=TA.query(g.buffer(1.2));a=U([A[j] for j in k]);c=a.buffer(.35,join_style=2).buffer(-.35,join_style=2)
        d=_p(sh.difference(_p(c),_p(a),grid_size=.001))
        if d.is_empty:continue
        k=TT.query(d);d=_p(sh.difference(d,_p(U([T[j] for j in k])),grid_size=.001)) if len(k) else d
        for q in sh.get_parts(d.buffer(-.012).buffer(.03,join_style=2)):
            if q.geom_type=='Polygon' and q.area>.03 and q.distance(g)<.25 and q.distance(seen)>0:
                o.append(dict(平台=i,家=J['平台'][i].get('家'),外圈=np.round(sh.get_coordinates(q.exterior)[:-1],3).tolist()));seen=seen.union(q)
    return o
def stubs(J,hs):          # 孤零零的一小段矮挡墙不要了，改成草坡
    po=lambda r:s.Polygon(r['外圈'],r.get('洞',[])).buffer(0);G=[sh.union_all([po(c) for c in o['轮廓']]) if o['轮廓'] else s.Point() for o in J['墙']];T=sh.STRtree(G);n=len(G);pa=list(range(n))
    def f(x):
        while pa[x]!=x:x=pa[x]
        return x
    a,b=T.query(G,'dwithin',.45)
    for x,y in zip(a,b):pa[f(x)]=f(y)
    C={}
    for i in range(n):C.setdefault(f(i),[]).append(i)
    near=sh.union_all([s.Polygon(o['外圈']).buffer(.5) for o in J['车位']]+[h.buffer(.5) for h in hs]+[s.LineString(w['柱子']).buffer(1.2) for w in J['大门']]+[s.Point(w['起点']).buffer(1.5) for w in J['台阶和小路']]) if J['车位'] or hs else s.Point();sh.prepare(near);dr=set()
    for c in C.values():
        g=sh.union_all([G[i] for i in c]);ln=sum(s.LineString(l).length for i in c for l in J['墙'][i]['中线'] if len(l)>1)
        if ln<9 and all(set(J['墙'][i]['种类'])<={'挡墙'} and J['墙'][i]['顶']-J['墙'][i]['脚']<1.0 for i in c) and not near.intersects(g):dr|=set(c)
    if dr:
        D=sh.union_all([G[i] for i in dr]).buffer(.2);J['护栏横杆']=[q for q in J['护栏横杆'] if not D.contains(s.Point(np.mean(q['两头'],0)))];J['护栏柱子']=[q for q in J['护栏柱子'] if not D.contains(s.Point(q[:2]))]
    J['墙']=[w for i,w in enumerate(J['墙']) if i not in dr];return len(dr)
def reach(J,hs,Y):        # 墙头离房子还差一点的，接进房子的墙里；没接到任何东西的短墙头去掉
    HT=sh.STRtree(hs);L=[(i,k,np.array(l,float)) for i,o in enumerate(J['墙']) for k,l in enumerate(o['中线']) if len(l)>1];g=[s.LineString(l) for _,_,l in L];T=sh.STRtree(g);gp=[s.Point(q) for w in J['大门'] for q in w['柱子']];new=[];cut={};n=0
    WG_=[s.Polygon(c['外圈'],c.get('洞',[])).buffer(0) for o in J['墙'] for c in o['轮廓']];WP=sh.STRtree(WG_)
    for x,(i,k,l) in enumerate(L):
        ln=g[x].length
        for e,d in((l[0],l[0]-l[1]),(l[-1],l[-1]-l[-2])):
            d=d/max(np.hypot(*d),1e-6);pt=s.Point(e)
            if any(j!=x for j in T.query(pt,'dwithin',.22)) or any(q.distance(pt)<.5 for q in gp):continue
            o=J['墙'][i];hit=None
            for t in np.arange(.02,1.,.04):
                if len(HT.query(s.Point(e+d*t),'intersects')):hit=t;break
            if hit is None:
                for t in np.arange(.0,.8,.04):
                    if len(HT.query(s.Point(e+d*t),'dwithin',o['厚']/2+.02)):hit=t+.20;break
            if hit is not None:
                r=s.LineString([e-d*.1,e+d*(hit+.08)]).buffer(o['厚']/2,cap_style='flat')
                nb_=WP.query(r,'intersects');r=max(sh.get_parts(sh.difference(r,sh.union_all([WG_[j].buffer(.002) for j in nb_]),grid_size=.001)) if len(nb_) else [r],key=lambda q:q.area)
                if hit>.03 and r.geom_type=='Polygon' and r.area>.008 and not r.intersects(Y):new.append(dict(轮廓=[dict(外圈=np.round(sh.get_coordinates(r.exterior)[:-1],3).tolist())],中线=[np.round([e-d*.1,e+d*(hit+.06)],3).tolist()],顶=o['顶'],脚=o['脚'],厚=o['厚'],种类=o['种类'],补=True));n+=1
            elif ln<1.35 and len(o['中线'])==1 and not len(HT.query(pt,'dwithin',.5)):cut[i]=1
    J['墙']=[w for i,w in enumerate(J['墙']) if i not in cut]+new;return n,len(cut)
def banks(nm,J):          # 没有墙的院子边，落差 3 到 85 厘米：草坡，一比二点五
    q=np.load(f'/tmp/lv/data/{nm}/外面的地面.npz');from scipy.interpolate import LinearNDInterpolator
    V=np.c_[q['V'],q['Z']];K=cKDTree(V[:,:2]);o=[]
    def zl(p):
        d,i=K.query(p,k=3);w=1/np.maximum(d,.05)**2;return np.where(d[:,0]<1.6,(V[i,2]*w).sum(1)/w.sum(1),np.nan)
    R=find(nm,J,.02,.86);G={}
    for r in R:G.setdefault(r[0],[]).append(r)
    for i,L in G.items():
        L.sort(key=lambda r:r[1]);run=[]
        def flush(run):
            if not run:return
            P=[run[0][3]]+[r[4] for r in run];N=[run[0][5]]+[(a[5]+b[5])/2 for a,b in zip(run,run[1:])]+[run[-1][5]];pl=J['平台'][i];P=np.array(P);N=np.array(N);N/=np.maximum(np.hypot(*N.T),1e-6)[:,None];z0=pl['高']+(P[:,0]-pl['中心'][0])*pl['斜向东']+(P[:,1]-pl['中心'][1])*pl['斜向南'];d=np.full(len(P),.5)
            for _ in range(3):
                z=zl(P+N*d[:,None]);z=np.where(np.isfinite(z),z,z0-.3);d=np.clip((z0-z)*2.5,.3,2.2)
            z=zl(P+N*d[:,None]);z=np.where(np.isfinite(z),z,z0-.3)-.05;n=len(P);T=np.r_[np.c_[P-N*.04,z0-.002],np.c_[P+N*(d[:,None]*.45),z0-(z0-z)*.36],np.c_[P+N*d[:,None],z]]
            F=[t for k in range(n-1) for a in(0,n) for t in((a+k,a+k+1,a+n+k+1),(a+k,a+n+k+1,a+n+k))];o.append(dict({'点':np.round(T,3).tolist(),'面':F}))
        for r in L:
            if run and (r[1]!=run[-1][1]+1 and np.hypot(*(r[3]-run[-1][4]))>.02):flush(run);run=[]
            run.append(r)
        flush(run)
    return o
def fix(nm):
    f=f'/tmp/lv/data/{nm}/整平.json';J=json.load(open(f));J['墙']=[w for w in J['墙'] if not w.get('补')]
    H=json.load(open(f'/tmp/lv/data/{nm}/房子轮廓.json'));hs=[s.Polygon(x).buffer(0) for v in H.values() for x in (v if isinstance(v[0][0],list) else [v])]
    ns_=stubs(J,hs)
    po=lambda r:s.Polygon(r['外圈'],r.get('洞',[])).buffer(0);W=[po(c) for o in J['墙'] for c in o['轮廓']];B=sh.STRtree(W+hs);BG=W+hs
    K_=sh.STRtree(W+hs+[s.Polygon(o['外圈']) for o in J['车位']]);way=[s.LineString([w['起点']]+[list(np.array(w['起点'])+np.array(w['朝院子'])*.5)]+w['小路']).buffer(.75) for w in J['台阶和小路']]+[s.Point(w['在'] if isinstance(w['在'],list) else w['第一级']).buffer(1.1) for w in J['门前台阶'] if isinstance(w.get('在'),list)]+[s.LineString(w['柱子']).buffer(.5) for w in J['大门']]
    Y=sh.union_all(way) if way else s.Point();from collections import Counter
    kd=Counter(tuple(w['种类']) for w in J['墙']);kind=list(kd.most_common(1)[0][0]) if kd else ['retain'];T=.34;n_=0;tot=0;left=[]
    for c in chains(find(nm,J,.25 if not ns_ else .25)):
        A=np.array([r[2:4] for r in c]);n=np.array([[r[7],r[8]] for r in c]).mean(0);n/=np.hypot(*n);u=np.array([-n[1],n[0]]);t=(A-A[0])@u;a,b=A[0]+u*(t.min()-.13),A[0]+u*(t.max()+.13);a=a+n*((A-a)@n).mean();b=a+u*((b-a)@u)
        dr=max(r[4]-r[5] for r in c);Lc=np.hypot(*(b-a))
        if Lc<.3 or dr<.8 and Lc>1.6 and not any(len(K_.query(s.Point(x),'dwithin',1.2)) for x in(a,b)):continue      # 空旷的矮落差用草坡
        a0,b0=a-n*(T/2-.02),b-n*(T/2-.02)
        def ext(p,d):
            for k in np.arange(0,.66,.03):
                if len(B.query(s.Point(p+d*k),'dwithin',.01)):return p+d*(k+.06)
            return p
        a0=ext(a0,-u);b0=ext(b0,u);ln=s.LineString([a0,b0]);g=ln.buffer(T/2,cap_style='flat')
        if g.intersects(Y):left.append((*np.round(A.mean(0),1),round(dr,2)));continue
        g=g.difference(sh.union_all([BG[i] for i in B.query(g,'intersects')]) if len(B.query(g,'intersects')) else s.Point())
        g=max((q for q in sh.get_parts(g) if q.geom_type=='Polygon'),key=lambda q:q.area,default=None)
        if g is None or g.area<.05:continue
        z=max(r[4] for r in c);J['墙'].append(dict(轮廓=[dict(外圈=np.round(sh.get_coordinates(g.exterior)[:-1],3).tolist())],中线=[np.round([a0,b0],2).tolist()],顶=round(z+.04,2),脚=round(min(r[5] for r in c)-.3,2),厚=T,种类=kind,补=True));n_+=1;tot+=Lc
    nr=reach(J,hs,Y);print(nm,'墙接到房子',nr)
    J['院子补缝']=gaps(nm,J,[po(c) for o in J['墙'] for c in o['轮廓']],hs);print(nm,'补缝',len(J['院子补缝']),round(sum(s.Polygon(q['外圈']).area for q in J['院子补缝']),1),'平方米',sorted([(round(s.Polygon(q['外圈']).area,1),q['外圈'][0]) for q in J['院子补缝']],key=lambda t:-t[0])[:6])
    J['草坡']=banks(nm,J);print(nm,'去掉孤单的矮墙',ns_,'草坡',len(J['草坡']))
    json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(nm,'院子边上补的矮墙',n_,'段',round(tot,1),'米；路口不补',left[:12])
if __name__=='__main__':
    for nm in sys.argv[1:]:fix(nm)
