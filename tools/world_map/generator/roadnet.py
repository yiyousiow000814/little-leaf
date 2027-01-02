# the streets as a graph: shortest drivable way through a list of places (used by net.py)
import networkx as nx, numpy as np, math
from shapely.geometry import LineString,Point
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
COST=dict(hw=.8,main=.9,street=1,rural=1,lane=1.9)
class RoadNet:
    def __init__(s,roads,bad=None):
        R=[r for r in roads if r['c'] in COST and r['l'].length>3 and not r.get('fp')];tr=STRtree([r['l'] for r in R]);L=[]
        for i,r in enumerate(R):                      # close the small gaps at junctions
            c=list(r['l'].coords)
            for e in(0,-1):
                p=Point(c[e]);b=None
                for j in tr.query(p.buffer(16)):
                    if j==i: continue
                    d=R[j]['l'].distance(p)
                    if d<16 and (b is None or d<b[0]): b=(d,R[j]['l'])
                if b and b[0]>1e-9:
                    q=b[1].interpolate(b[1].project(p));u=(q.x,q.y)
                    v=(u[0]+(u[0]-p.x)*.02,u[1]+(u[1]-p.y)*.02)
                    c=[v]+c if e==0 else c+[v]
            L.append((LineString(c),r))
        s.G=nx.Graph();N=unary_union([l for l,_ in L]);s.E=[];T=STRtree([l for l,_ in L]);key=lambda p:(round(p[0],1),round(p[1],1))
        for g in getattr(N,'geoms',[N]):
            m=g.interpolate(.5,normalized=True);j=min(T.query(m.buffer(1)),key=lambda j:L[j][0].distance(m),default=None);r=L[j][1] if j is not None else None
            c='street' if r is None else r['c'];a,b=key(g.coords[0]),key(g.coords[-1])
            if a==b: continue
            w=g.length*COST[c]
            if not s.G.has_edge(a,b) or s.G[a][b]['w']>w: s.G.add_edge(a,b,w=w,g=g,c=c,n=r['n'] if r else None,wd=r['w'] if r else 5)
        s.G=s.G.subgraph(max(nx.connected_components(s.G),key=len)).copy() if 0 else s.G
        s.comp={};[s.comp.update({n:i for n in c}) for i,c in enumerate(sorted(nx.connected_components(s.G),key=len,reverse=True))]
        s.ed=list(s.G.edges(data=True));s.T=STRtree([d['g'] for _,_,d in s.ed])
    def snap(s,x,y,r=600,comp=None,cls=None):
        p=Point(x,y);b=None
        for i in s.T.query(p.buffer(r)):
            u,v,d=s.ed[i]
            if comp is not None and s.comp[u] not in comp: continue
            if d['g'].length<4 : continue
            q=d['g'].distance(p)*(1.6 if d['c']=='lane' else 1)
            if b is None or q<b[0]: b=(q,i)
        if b is None: return None
        return b[1],s.ed[b[1]][2]['g'].project(p)
    def way(s,A,B):
        """polyline from snapped point A to snapped point B"""
        (i,a),(j,b)=A,B;u,v,d=s.ed[i];x,y,e=s.ed[j];gd=lambda n,g:abs(g.coords[0][0]-n[0])+abs(g.coords[0][1]-n[1])<.3
        if i==j: g=substring(d['g'],a,b);return list(g.coords),[(i,a,b)]
        best=None
        for n in(u,v):
            ea=a if gd(n,d['g']) else d['g'].length-a
            for m in(x,y):
                eb=b if gd(m,e['g']) else e['g'].length-b
                try: w=nx.dijkstra_path_length(s.G,n,m,weight='w')
                except nx.NetworkXNoPath: continue
                w+=ea*COST[d['c']]+eb*COST[e['c']]
                if best is None or w<best[0]: best=(w,n,m)
        if best is None: return None
        _,n,m=best;P=nx.dijkstra_path(s.G,n,m,weight='w');o=list(substring(d['g'],a,0 if gd(n,d['g']) else d['g'].length).coords)
        for p,q in zip(P,P[1:]):
            g=s.G[p][q]['g'];c=list(g.coords);o+=(c if gd(p,g) else c[::-1])[1:]
        o+=list(substring(e['g'],0 if gd(m,e['g']) else e['g'].length,b).coords)[1:];return o,None
