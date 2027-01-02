import pickle,math,heapq,collections,numpy as np
from shapely.geometry import *
from shapely.ops import substring
from shapely.strtree import STRtree
OK={'hw','main','street','rural'};COST=dict(hw=1.,main=1.,street=1.1,rural=1.05,lane=3.)
class Roads:
    """streets a bus can use, as pieces between junctions; a route is a chain of directed pieces, so every turn has a price and turning back is impossible"""
    def __init__(s,W,lanes=5.5):
        s.R=[r for r in W['roads'] if (r['c'] in OK or r['c']=='lane' and r['w']>=lanes) and not r.get('hwy') and r['l'].geom_type=='LineString' and r['l'].length>2]
        L=[r['l'] for r in s.R];T=STRtree(L);cut=collections.defaultdict(set);up=lambda i,p:any(b.distance(p)<5 for k in('ov','tn') for b in(s.R[i].get(k) or []));J=[]
        for i,l in enumerate(L):
            for e in(0,l.length):
                p=l.interpolate(e)
                for j in T.query(p,predicate='dwithin',distance=9):
                    if j!=i and L[j].distance(p)<s.R[j]['w']/2+2.5: J.append((i,e,int(j),L[j].project(p)))
            for j in T.query(l,predicate='intersects'):
                if j>i:
                    x=l.intersection(L[j])
                    for p in getattr(x,'geoms',[x]):
                        p=p.centroid
                        if not up(i,p) and not up(j,p): J.append((i,l.project(p),int(j),L[j].project(p)))
        par={}
        def f(a):
            while par.setdefault(a,a)!=a: a=par[a]
            return a
        for i,l in enumerate(L):
            if math.dist(l.coords[0],l.coords[-1])<3 and l.length>30: par[f((i,0.))]=f((i,round(l.length,1)))
        for i,a,j,b in J: a,b=round(a,1),round(b,1);cut[i].add(a);cut[j].add(b);par[f((i,a))]=f((j,b))
        s.E=[];s.out=collections.defaultdict(list);s.xy={}
        for i,l in enumerate(L):
            c=sorted({0.,round(l.length,1)}|cut[i]);m=[c[0]]
            for v in c[1:]:
                if v-m[-1]<6: par[f((i,v))]=f((i,m[-1]))
                else: m.append(v)
            for a,b in zip(m,m[1:]):
                g=substring(l,a,min(b,l.length))
                if g.length<1: continue
                u,v=f((i,a)),f((i,b));q=list(g.coords);s.xy.setdefault(u,q[0]);s.xy.setdefault(v,q[-1])
                for A,B,c_ in((u,v,q),(v,u,q[::-1])):
                    w=LineString(c_);n=min(14,w.length/2);d0=w.interpolate(n);d1=w.interpolate(w.length-n)
                    s.E.append(dict(u=A,v=B,l=w,len=w.length,c=s.R[i]['c'],i=i,h0=math.atan2(d0.y-c_[0][1],d0.x-c_[0][0]),h1=math.atan2(c_[-1][1]-d1.y,c_[-1][0]-d1.x)))
        for k,e in enumerate(s.E): s.out[s.f(e['u']) if 0 else f(e['u'])].append(k);e['u']=f(e['u']);e['v']=f(e['v'])
        s.T=STRtree([e['l'] for e in s.E])
    def turn(s,a,b):
        if a^1==b: return 1e9
        t=abs((s.E[b]['h0']-s.E[a]['h1']+math.pi)%math.tau-math.pi)
        return 0 if t<.5 else 25 if t<1.2 else 70 if t<1.95 else 600 if t<2.4 else 6000
    def near(s,x,y,r=140,lane=60):
        p=Point(x,y);c=sorted((s.E[k]['l'].distance(p)+(lane if s.E[k]['c']=='lane' else 0),int(k)) for k in s.T.query(p,predicate='dwithin',distance=r));return [k for d,k in c if d<c[0][0]+.5] if c else []
    def way(s,S,G,used=None,start=None,lim=9e9,box=None):
        """from one of the pieces S (or the piece the bus is on) to one of the pieces G"""
        D={};pr={};Q=[];G=set(G)
        for k in(S if start is None else [start]): D[k]=0;Q.append((0.,k))
        heapq.heapify(Q)
        while Q:
            d,k=heapq.heappop(Q)
            if d>D[k]: continue
            if k in G and (start is None or k!=start or len(D)>1 and k in S): 
                o=[k]
                while k in pr: k=pr[k];o.append(k)
                return d,o[::-1]
            if d>lim: return None
            for m in s.out[s.E[k]['v']]:
                e=s.E[m];t=s.turn(k,m)
                if t>1e8: continue
                w=d+t+e['len']*COST[e['c']]*(1 if not used else used.get(m>>1,1))
                if w<D.get(m,9e9): D[m]=w;pr[m]=k;heapq.heappush(Q,(w,m))
        return None
    def line(s,ks):
        o=[]
        for k in ks: o+=list(s.E[k]['l'].coords)
        return LineString([c for i,c in enumerate(o) if i==0 or math.dist(c[:2],o[i-1][:2])>.3])
