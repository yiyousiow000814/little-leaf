# 小梁：每一根都搁在两根以上的大梁（或桥头的短横木）上；大梁的头接长到小梁底下。气根的位置不动
import json,math,numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
r2=lambda x:round(float(x),2);JO=.11;S=json.load(open('spec.json'));REP=[];BAD=[]
for s in S.values():
    if s['凹处']!='枝下面':continue
    i=s['古树上'];W=s['外观'];T=W['托'];rt={t['号']:t for t in T['气根']};FL=unary_union([Polygon(W['屋身'][0]['边']),Polygon(W['门前']['边']).buffer(0)]).buffer(.03)
    big=[b for b in T['大梁'] if not rt[b['挂在'][0]].get('桥头的')];sm=[b for b in T['大梁'] if rt[b['挂在'][0]].get('桥头的')]
    for b in sm:          # 桥头的短横木降到小梁下面
        z=r2(-.14-2*JO-b['粗']);b['从'][2]=b['到'][2]=z
        for k in b['挂在']:rt[k]['下'][2]=z
    A=[(np.array(b['从'][:2]),np.array(b['到'][:2])) for b in big];e=A[0][1]-A[0][0];e/=np.linalg.norm(e);N=np.array([-e[1],e[0]])
    P=np.array([p for g in getattr(FL,'geoms',[FL]) for p in g.exterior.coords]);v0,v1=(P@e).min(),(P@e).max()
    def at(t):              # 这一条线碰到每根大梁（当成无限长）的哪里
        o=[]
        for a,b in A:d=b-a;d=d/np.linalg.norm(d);k=(t-a@e)/(d@e);o.append(float((a+d*k)@N))
        return sorted(o)
    def seg(t):
        l=LineString([e*t-N*30,e*t+N*30]).intersection(FL.buffer(-.05));g=[x for x in getattr(l,'geoms',[l]) if x.length>.25]
        return (min(min(np.array(x.coords)@N) for x in g),max(max(np.array(x.coords)@N) for x in g)) if g else None
    def ok(t):
        q=seg(t)
        if not q:return None
        o=at(t);lo,hi=q;inn=[x for x in o if lo+.1<=x<=hi-.1]
        if len(inn)<2:lo,hi=min(((min(lo,a-.25),max(hi,b+.25)) for a,b in zip(o,o[1:])),key=lambda k:k[1]-k[0])          # 接长到两根大梁
        L=LineString([e*t+N*lo,e*t+N*hi])
        if any(L.distance(Point(r['下'][:2]))<r['粗']*1.02+JO+.02 for r in T['气根']):return None
        return t,lo,hi,max(o[0]-q[0],q[1]-o[-1])
    C=[x for x in (ok(t) for t in np.arange(v0+.12,v1-.1,.05)) if x];J=[C[0]]
    while J[-1][0]<C[-1][0]-.3:
        t,h=J[-1][0],J[-1][3];st=1.1 if h<2.2 else .8;X=[c for c in C if t+.3<=c[0]<=t+st+.001];J.append(X[-1] if X else next(c for c in C if c[0]>t+.3))
    J=[j[:3] for j in J]
    # 两根气根中间空太大：斜一点点放一根，从两根气根旁边过去
    K=[]
    nl,nh=min(j[1] for j in J),max(j[2] for j in J)
    edges=[v0-.35]+[j[0] for j in J]+[v1+.35]
    for a_,b_ in zip(edges,edges[1:]):
        if b_-a_<1.45:continue
        best=None
        for u1 in np.arange(max(a_+.2,v0+.1),min(b_-.2,v1-.1)+.01,.1):
            for u2 in np.arange(max(a_+.2,v0+.1),min(b_-.2,v1-.1)+.01,.1):
                n1,n2_=at((u1+u2)/2)[0],at((u1+u2)/2)[-1];pf=lambda n:e*(u1+(u2-u1)*(n-n1)/(n2_-n1))+N*n
                l=LineString([pf(-30),pf(30)]).intersection(FL.buffer(-.05));gs=[x for x in getattr(l,'geoms',[l]) if x.length>.25]
                if not gs:continue
                lo=min(n1-.25,min(min(np.array(x.coords)@N) for x in gs));hi=max(n2_+.25,max(max(np.array(x.coords)@N) for x in gs));L=LineString([pf(lo),pf(hi)])
                if any(L.distance(Point(r['下'][:2]))<r['粗']*1.02+JO+.02 for r in T['气根']):continue
                q_=min(min(u1,u2)-a_,b_-max(u1,u2))-.1*abs(u1-u2)
                if best is None or q_>best[0]:best=(q_,u1,u2,pf(lo),pf(hi),n1-lo,hi-n2_)
        if best:K.append(best)
    J.sort();tt=[j[0] for j in J];gap=max(np.diff(tt))
    for b,(a,c) in zip(big,A):                    # 大梁接长
        d=c-a;d/=np.linalg.norm(d);tA=min([tt[0]]+[min(k_[1:3]) for k_ in K]);tB=max([tt[-1]]+[max(k_[1:3]) for k_ in K]);ka=(tA-.25-a@e)/(d@e);kb=(tB+.25-a@e)/(d@e);ln=np.linalg.norm(c-a)
        a2=a+d*min(0,ka);c2=a+d*max(ln,kb);b['从'][:2]=[r2(x) for x in a2];b['到'][:2]=[r2(x) for x in c2]
    # 受力
    x0,y0,x1,y1=FL.bounds;g=np.array([(a,b) for a in np.arange(x0,x1,.25) for b in np.arange(y0,y1,.25)]);pt=shapely.points(g);O=[Polygon(b['边']) for b in W['屋身']];D=Polygon(W['门前']['边']).buffer(0)
    w=sum(shapely.contains(o,pt)*2.6 for o in O)+shapely.contains(O[-1],pt)*.8+(shapely.contains(D,pt)&~shapely.contains(O[0],pt))*2.6;k=w>0;g,w=g[k],w[k]*.0625;t=g@e;n=g@N
    of=np.array([(a@N+c@N)/2 for a,c in A]);od=np.argsort(of);ofs=of[od];m=len(of);jx=np.clip(np.searchsorted(ofs,n)-1,0,m-2);f=(n-ofs[jx])/(ofs[jx+1]-ofs[jx]);AL=np.zeros((len(g),m));AL[np.arange(len(g)),jx]+=1-f;AL[np.arange(len(g)),jx+1]+=f
    sb=[];ne=[]
    for q,bi in enumerate(od):
        b=big[bi];p,r=[np.array(rt[k_]['下'][:2])@e for k_ in b['挂在']];p,r=min(p,r),max(p,r);wq=w*AL[:,q];fb=(wq*(t-p)).sum()/(r-p);fa=wq.sum()-fb;M=0
        for X in np.linspace(t.min(),t.max(),60):M=max(M,abs((fa*(X-p) if X>p else 0)+(fb*(X-r) if X>r else 0)-(wq*np.maximum(X-t,0)).sum()))
        b['弯应力']=r2(M*1e3/(math.pi*(2*b['粗'])**3/32)/1e6);sb.append(b['弯应力']);ne+=[fa,fb]
        for k_,F in zip(sorted(b['挂在'],key=lambda k_:np.array(rt[k_]['下'][:2])@e),(fa,fb)):rt[k_]['受力吨']=r2(F/9.81);rt[k_]['拉应力']=r2((F+math.pi*rt[k_]['粗']**2*1.35*rt[k_]['上'][2]*9)*1e3/(math.pi*rt[k_]['上头粗']**2)/1e6)
    sj=0
    RJ=[];CB=[LineString([b['从'][:2],b['到'][:2]]) for b in sm];n2=0
    for a,(t_,lo,hi) in enumerate(J):
        sp=(min(1.1,(tt[min(a+1,len(tt)-1)]-tt[max(a-1,0)])/(2 if 0<a<len(tt)-1 else 1)));q=seg(t_);sup=at(t_);L=LineString([e*t_+N*lo,e*t_+N*hi])
        for c_ in CB:
            x=L.intersection(c_)
            if x.geom_type=='Point':sup.append(np.array(x.coords[0])@N)
        sup=sorted(x for x in sup if lo<=x<=hi);n2+=len(sup)<2;c1=max(0,sup[0]-q[0],q[1]-sup[-1]);md=max(c1*c1/2,max(np.diff(sup))**2/8);z_=2.6*sp*md*1e3/(math.pi*.22**3/32)/1e6;rj=JO*max(1,(z_/9)**(1/3));RJ.append(r2(math.ceil(rj*100-1e-6)/100));sj=max(sj,z_/(RJ[-1]/JO)**3)
    T['小梁']=[[[r2(x) for x in e*t_+N*lo]+[r2(-.14-rj)],[r2(x) for x in e*t_+N*hi]+[r2(-.14-rj)]] for (t_,lo,hi),rj in zip(J,RJ)];T['小梁粗']=RJ
    for k_ in K:T['小梁'].append([[r2(x) for x in k_[3]]+[r2(-.14-.14)],[r2(x) for x in k_[4]]+[r2(-.14-.14)]]);T['小梁粗'].append(.14)
    tt=sorted(tt+[(k_[1]+k_[2])/2 for k_ in K]);gap=max(np.diff(tt))
    # 地板的每一点离最近的小梁
    far=max(np.abs(np.array(tt)[None]-t[:,None]).min(1));REP.append((i,max(T['小梁粗']),len(J),n2,r2(gap),r2(far),max(sb),r2(sj),r2(min(ne)/9.81),max(r['拉应力'] for r in T['气根']),r2(max(math.dist(b['从'][:2],b['到'][:2]) for b in big))))
print('放不下',BAD);print('编号 最粗 小梁 少于两根托 最大间隔 离小梁最远 大梁应力 小梁应力 最小受力 气根应力 最长大梁')
for r in REP:print(*r)
json.dump(S,open('spec_xl.json','w'),ensure_ascii=False)
