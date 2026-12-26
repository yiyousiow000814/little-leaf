import math,collections,shapely,numpy as np
from shapely.geometry import *;from shapely.ops import unary_union,substring,nearest_points
from shapely import STRtree
# no way lies by itself: every group of roads and paths that is cut off from the rest is led on to its nearest neighbour; crumbs are taken away. exec'd in joints.py after pathtidy.py
def _netjoin():
    s=open('/tmp/h/sitefix12.py').read();a=s.index('def _go12');b=s.index('@fix(11)');G=dict(globals());exec(s[a:b],G);go=G['_go12'];C=collections.Counter();out=[]
    RL=STRtree([r['l'] for r in W['rails']]) if W['rails'] else None;WTR=STRtree([a['g'] for a in AR if a['k'] in('water','moat')])
    for turn in(0,1):
        R=[r for r in RD if r['c']!='ghost' and r['l'].length>.1];T=STRtree([r['l'] for r in R]);P=list(range(len(R)))
        def f(i):
            while P[i]!=i: P[i]=P[P[i]];i=P[i]
            return i
        for i,r in enumerate(R):
            for j in T.query(r['l'],predicate='dwithin',distance=9):
                j=int(j)
                if j!=i and R[j]['l'].distance(r['l'])<(R[j]['w']+r['w'])/2+.8: P[f(j)]=f(i)
        D=collections.defaultdict(list)
        for i in range(len(R)): D[f(i)].append(i)
        for k_,c in sorted(D.items(),key=lambda z:len(z[1]))[:-1]:
            if len(c)>90 or f(k_)!=k_: continue
            tot=sum(R[i]['l'].length for i in c);best=[]
            if tot<14:
                for i in c: R[i]['_x']=1
                C['crumbs']+=1;continue
            for i in c:
                for j in T.query(R[i]['l'],predicate='dwithin',distance=75):
                    j=int(j)
                    if f(j)==f(i) or R[j].get('tn') or R[i]['c'] in('hw','main') : continue
                    a,b=nearest_points(R[i]['l'],R[j]['l']);L=R[i]['l'];e=min((Point(L.coords[0]),Point(L.coords[-1])),key=lambda q:q.distance(R[j]['l']));a2=e if e.distance(R[j]['l'])<a.distance(b)+18 else a;b2=R[j]['l'].interpolate(R[j]['l'].project(a2))
                    best.append((a2.distance(b2)+(12 if R[j]['c']=='hw' else 0),a2,b2,i,j))
            for d,p,q,i,j in sorted(best,key=lambda z:z[0])[:6]:
                w=R[i]['w'];L=LineString([p,q]) if d<7 else None
                if L is None:
                    L=LineString([p,q])
                    if any(b['g'].distance(L)<w/2+.4 for b in BL if abs(b['g'].centroid.x-p.x)<110 and abs(b['g'].centroid.y-p.y)<110) or len(WTR.query(L,predicate='intersects')) or RL is not None and len(RL.query(L,predicate='crosses')): L=go((p.x,p.y),(q.x,q.y),w=min(w,3),pad=34)
                if L is None or L.length>2.4*d+20 or L.length<.4: continue
                if RL is not None and len(RL.query(L,predicate='crosses')): continue
                x=[v for v in WTR.query(L,predicate='intersects')];br=[]
                if x:
                    if sum(L.intersection(WTR.geometries[v]).length for v in x)>16: continue
                    for v in x:
                        z=L.intersection(WTR.geometries[v])
                        for u in getattr(z,'geoms',[z]):
                            if u.length>.3: s0,s1=sorted((L.project(Point(u.coords[0])),L.project(Point(u.coords[-1]))));br.append(substring(L,max(0,s0-2),min(L.length,s1+2)))
                RD.append(dict(R[i],l=L,br=br,tn=[],n=R[i].get('n')));C['joined']+=1;out.append((round(p.x),round(p.y),R[i]['c'],round(L.length)));P[f(i)]=f(j);break
            else: C['left alone']+=(turn==1)
            for l in list(LN):
                if best and l['k'] in('fence','hedge','lowwall') and RD[-1]['l'].distance(l['l'])<.1 and RD[-1]['l'].length<90 and l['l'].crosses(RD[-1]['l']):
                    g=l['l'].difference(RD[-1]['l'].buffer(RD[-1]['w']/2+.7));LN.remove(l);LN.extend(dict(l,l=v) for v in getattr(g,'geoms',[g]) if v.length>1)
        RD[:]=[r for r in RD if not r.pop('_x',0)]
    print('ways led on to the net',dict(C),out[:40])
_netjoin()
