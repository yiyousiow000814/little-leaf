# drives and door paths that led to a wall which has moved back now reach the new wall
import pickle,shapely,math
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union,nearest_points
from shapely.affinity import translate
_O=[b['g'] for b in pickle.load(open('/tmp/bt/w280.pkl','rb'))['blds']];_N=[b['g'] for b in BL];_TO=shapely.STRtree(_O);_TN=shapely.STRtree(_N);n=0;far=0;done=[]
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def reach(A):
    if _TN.query(A,'dwithin',distance=.7).size: return None
    J=_TO.query(A,'dwithin',distance=.5)
    if not J.size: return None
    old=max((_O[j] for j in J),key=lambda g:g.buffer(.6).intersection(A).area)
    H=[j for j in _TN.query(old,'intersects') if _N[j].intersection(old).area>5]
    if not H: return None
    new=min((_N[j] for j in H),key=lambda g:g.distance(A));c=A.boundary.intersection(old.buffer(.6))
    if c.is_empty or c.length<.4: return None
    a=c.centroid;b=nearest_points(new,a)[0];v=(b.x-a.x,b.y-a.y);d=math.hypot(*v)
    if d>7.5: return 'far'
    k=(d+.15)/max(d,.01);z=unary_union([c,translate(c,v[0]*k,v[1]*k)]).convex_hull.difference(unary_union([_N[j] for j in _TN.query(A.buffer(9))])).buffer(.02)
    u=unary_union([A,z]);P=_pp(u);return max(P,key=lambda q:q.area) if P else None
for a in AR:
    if a['k'] not in('dvl','dvf','dve','dvg','dvc','step'): continue
    r=reach(a['g'])
    if r is None: continue
    if r=='far': far+=1;continue
    a['g']=r;n+=1;c=r.centroid;done.append((round(c.x),round(c.y)))
for j,f_ in enumerate(S['f']):
    if f_.area<60:
        r=reach(f_)
        if r is not None and r!='far': S['f'][j]=r;n+=1
print('reach the wall again',n,'too far',far,done[::20])
