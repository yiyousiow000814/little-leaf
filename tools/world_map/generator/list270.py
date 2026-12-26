# clean seams: path ends stop at the edge of the pavement or the resting place; two lanes with a knot; hand fixes
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_W=S['w'];_WT=shapely.STRtree(_W);_GA=[a['g'] for a in AR if a['k']=='gravelc' and a['g'].area<140];_GT=shapely.STRtree(_GA)
z270=[[],[]]
for i,G in enumerate(S['f']):
    for nm,TT,LL in((0,_WT,_W),(1,_GT,_GA)):
        for k in TT.query(G,'intersects'):
            o=[q for q in _pp(G.intersection(LL[k]),.15) if not q.buffer(-.08).is_empty]
            for q in o:
                # only an end that lies on the paving, not a way that runs across it
                cut=G.difference(LL[k].intersection(q.buffer(.4)).buffer(.0));ps=_pp(cut,.4)
                if q.area>(17 if nm==0 else 22) or len([v for v in ps if v.area>3])!=1: continue
                G=max(ps,key=lambda v:v.area)
                if nm==0:
                    x_=[v for v in _pp(cut,.005) if v.area<3 and v.distance(LL[k])<.05 and v is not G]
                    if x_: S['w'][k]=max(_pp(unary_union([S['w'][k].buffer(.02)]+[v.buffer(.02) for v in x_]).buffer(-.02)),key=lambda v:v.area);LL[k]=S['w'][k]
                c=q.centroid;z270[nm].append([round(c.x,1),round(c.y,1),round(q.area,1)])
    S['f'][i]=G
print('path ends on pavement',len(z270[0]),sorted(z270[0],key=lambda q:-q[2])[:12],'on places',len(z270[1]),z270[1][:8]);json.dump(z270,open('/tmp/bt/z270.json','w'))
