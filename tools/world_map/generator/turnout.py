# points for the map and for the game: where a track leaves another one, and which piece of a line lies on the track of another line
import numpy as np,math
from shapely.geometry import LineString,Point
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
def _parts(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.5]
def shared(R):                                                  # r['sh']: pieces drawn once only, with the senior line
    L=[r['l'] for r in R];T=STRtree(L);rk=[(9 if r.get('gone') else 1 if r.get('sd') else 0,-l.length) for r,l in zip(R,L)];n=0
    for i,r in enumerate(R):
        r.pop('sh',None);H=[]
        if r.get('gone'): continue
        for j in T.query(L[i],predicate='dwithin',distance=.3):
            j=int(j)
            if j==i or R[j].get('gone') or not rk[j]<rk[i]: continue
            H+=[u for u in _parts(L[i].intersection(L[j].buffer(.3))) if u.length>2.5]
        if H:
            U=unary_union(H).buffer(.05);r['sh']=H;n+=len(H)
            for k in('br','tn','bk','cu'):
                if r.get(k): r[k]=[v for u in r[k] for v in _parts(u.difference(U)) if v.length>2.5]
    print('pieces that lie on another track',n)
def points(R,TU):
    O=[];TN=STRtree([u for r in R if not r.get('gone') for u in (r.get('tn') or [])])   # the tunnel may be noted with any of the lines that share it
    for t in TU:
        b,m=R[t['b']]['l'],R[t['m']]['l'];p=Point(t['p']);sb,sm=b.project(p),m.project(p)
        if b.distance(p)>.8 or m.distance(p)>.8: print('point off its track',t['b'],t['m'],round(p.x),round(p.y),round(b.distance(p),1),round(m.distance(p),1));continue
        def way(l,s):
            q=l.interpolate(min(l.length,s+3));w=l.interpolate(s);return 1 if (q.x-w.x)*t['t'][0]+(q.y-w.y)*t['t'][1]>=0 and s+1<l.length else -1
        fb,fm=way(b,sb),way(m,sm);A,B=[],[];on=''
        for d in np.arange(0,60,1.):
            x,y=sb+fb*d,sm+fm*d
            if not 0<=x<=b.length or not 0<=y<=m.length: break
            q,w=b.interpolate(x),m.interpolate(y);A.append((w.x,w.y));B.append((q.x,q.y))
            if math.dist(A[-1],B[-1])>3.4: break
        if len(A)<8: print('no room for a point',t['b'],t['m'],round(p.x),round(p.y));continue
        c=(A[-1][0]-A[0][0])*(B[-1][1]-A[0][1])-(A[-1][1]-A[0][1])*(B[-1][0]-A[0][0])
        O.append(dict(p=[round(v*50) for q in A for v in q],q=[round(v*50) for q in B for v in q],h=1 if c>0 else -1,**({'u':1} if len(TN.query(p,predicate='dwithin',distance=1.)) else {})))
    print('points drawn',len(O));return O
