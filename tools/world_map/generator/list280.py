# an earth path that ends on park paving stops at the edge of the paving instead of lying on it
import json,shapely
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_ls=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>a]
_PL=[r['l'] for r in RD if not r.get('gone') and r['c'] in('path','alley','trail','lane','ped')];_E=[Point(l.coords[e]) for l in _PL for e in(0,-1)];_ET=shapely.STRtree(_E);_LT=shapely.STRtree(_PL)
_FT=shapely.STRtree(S['f']);_cut={};z280=[]
for a in AR:
    if a['k']!='pkwalk': continue
    for j in _FT.query(a['g'],'intersects'):
        for q in _pp(a['g'].intersection(S['f'][j]),.8):
            if not _ET.query(q,'dwithin',distance=1.2).size: continue
            # a way running on through the paving on both sides stays whole
            if any(l.intersection(q).length>1 and all(Point(l.coords[e]).distance(q)>3 for e in(0,-1)) for l in(_PL[t] for t in _LT.query(q,'intersects'))): continue
            _cut.setdefault(int(j),[]).append(q);c=q.representative_point();z280.append([round(c.x,1),round(c.y,1),round(q.area,1)])
new=[];drop=[]
for j,qs in _cut.items():
    _f=S['f'][j];g=_f.difference(unary_union([q.buffer(.02) for q in qs]))
    # crumbs left between path and paving go
    ps=[p for p in _pp(g,.05) if p.area>4 or (p.area>1.5 and p.buffer(-.45).area>.2)]
    ps=[max(_pp(p.buffer(-.12).buffer(.12)) or [p],key=lambda v:v.area) for p in ps]
    if not ps: drop.append(j);continue
    ps.sort(key=lambda p:-p.area);S['f'][j]=ps[0];new+=ps[1:]
for j in sorted(drop,reverse=True): del S['f'][j]
S['f'].extend(new);print('paths end at paving',len(z280),'whole pieces gone',len(drop),'pieces',len(new));json.dump(z280,open('/tmp/bt/z280.json','w'))
