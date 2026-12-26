# a lane that runs out into a paved yard ends at the edge of the yard, with a flush row of stones
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_Y=[a for a in AR if a['k'] in('asphalt','parking','quay','plaza')];_YT=shapely.STRtree([a['g'] for a in _Y]);z264=[]
for r in [r for r in RD if not r.get('gone') and r['c'] in('lane','street','road') and not r.get('br')]:
    for e in(0,-1):
        p=Point(r['l'].coords[e][:2])
        for i in _YT.query(p,'intersects'):
            y=_Y[i]['g'].buffer(0);dp=y.exterior.distance(p)
            if dp<1.2 or (round(p.x),round(p.y)) in((16777,7882),(22728,13683)): continue
            C=p.buffer(r['w']*2.5+dp);k,j=min(((k,j) for k,v in S['m'].items() for j,g in enumerate(v) if g.distance(p)<1),key=lambda t:S['m'][t[0]][t[1]].distance(p),default=(None,None))
            if k is None: continue
            m=S['m'][k][j];ov=m.intersection(y).intersection(C)
            if ov.area<4: continue
            n=_pp(m.difference(ov.buffer(.01)),1);big=max(n,key=lambda q:q.area);print(_Y[i]['k'],r['c'],r.get('n'),round(p.x),round(p.y),'over',round(ov.area),'deep',round(dp,1),'lost',round(m.area-big.area-ov.area,1),'pieces',len(n))
            if m.area-big.area-ov.area>3: continue
            S['m'][k][j]=big;ln=big.buffer(.04).intersection(y.exterior).intersection(C.buffer(1));ln=shapely.line_merge(ln) if ln.geom_type!='LineString' else ln;L=[q for q in getattr(ln,'geoms',[ln]) if q.geom_type=='LineString' and q.length>1.5]
            for kk in('ed','mo','bo'):
                z=[]
                for g in S[kk]:
                    if g.intersects(C) and g.intersects(y): x=g.difference(y.intersection(C).buffer(.05));z+=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString' and v.length>.3]
                    else: z.append(g)
                S[kk][:]=z
            S['mo']+=[LineString([q.coords[0],q.coords[-1]]) if q.length<1.05*math.dist(q.coords[0],q.coords[-1]) else q for q in L];z264.append([round(p.x,1),round(p.y,1)])
print('lanes end at the yard',len(z264));json.dump(z264,open('/tmp/bt/z264.json','w'))
