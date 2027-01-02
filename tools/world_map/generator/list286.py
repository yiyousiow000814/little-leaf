# two path ends redrawn as even ribbons; then every bit of path surface that has no line in it is reported, crumbs go
import math,shapely,numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
def _near(x,y): return min(range(len(S['f'])),key=lambda j:S['f'][j].distance(Point(x,y)))
_j=_near(7278,15288);_c=[(7282.4,15281.3),(7281.6,15283.6),(7280.6,15286.2),(7279.4,15289.4),(7278.2,15292.4),(7277.6,15294.)]
_l=LineString(_c);_cut=shapely.box(7272,15283.1,7284.6,15295).difference(LineString([(7284.4,15283.8),(7292,15285.2)]).buffer(1.35))
_n=S['f'][_j].difference(_cut).union(_l.buffer(1.3,cap_style=2)).union(LineString([(7282.1,15280.6),(7282.5,15281.6),(7284.4,15283.8),(7286,15284.1)]).buffer(1.05,join_style=1))
_bl=unary_union([b['g'] for b in BL if b['g'].distance(Point(7288,15280))<12]);_n=_n.buffer(.9).buffer(-1.4).buffer(.5).difference(_bl);S['f'][_j]=max(_pp(_n),key=lambda q:q.area)
_r=dict(next(r for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(7282.4,15281.3))<1));_r.update(l=_l,n=None);RD.append(_r)
_j=_near(5220,1191);_n=S['f'][_j].difference(shapely.box(5216,1188.9,5226,1196));S['f'][_j]=max(_pp(_n.buffer(-.3).buffer(.3)),key=lambda q:q.area)
_T=shapely.STRtree([r['l'].buffer(r['w']/2+1.6) for r in RD if not r.get('gone')]);_G=_T.geometries;_BT=shapely.STRtree([b['g'] for b in BL]);_AT=shapely.STRtree([a['g'] for a in AR]);_o=[];_g=0
for _j in range(len(S['f'])-1,-1,-1):
    f=S['f'][_j];h=_T.query(f,predicate='intersects');u=f.difference(unary_union([_G[int(q)] for q in h])) if len(h) else f
    for q in _pp(u.buffer(-.25).buffer(.25),5):
        c=q.representative_point();_o.append((round(q.area),round(c.x),round(c.y),'alone' if not len(h) else 'part',int(len(_BT.query(f,predicate='dwithin',distance=.6)))))
print('path surface without a line',len(_o),sorted(_o,reverse=True)[:60])
# surface that swings away from its line, or lies there after its line has gone: back to an even path along the line
def _trim(x,y,R=26,grow=3):
    P=Point(x,y);C=P.buffer(R);ls=[r for r in RD if not r.get('gone') and r['l'].intersects(C.buffer(6)) and r['c'] in('path','alley','trail','ped')];js=[j for j in range(len(S['f'])) if S['f'][j].distance(P)<2.5]
    B=unary_union([r['l'].intersection(C.buffer(6)).buffer(r['w']/2,join_style=1) for r in ls]);solid=unary_union([m for k in S['m'] for m in S['m'][k] if m.intersects(C)]+[w for w in S['w'] if w.intersects(C)]+[b['g'] for b in BL if b['g'].intersects(C)])
    for j in sorted(js,reverse=True):
        f=S['f'].pop(j);z=f.difference(C).union(B.intersection(f.buffer(grow)).intersection(C.buffer(.05))).difference(solid.buffer(-.02));z=z.buffer(.8).buffer(-1.2).buffer(.4).difference(solid.buffer(-.02));S['f'].extend(_pp(z,2))
    for a in AR:
        if a['k'] in('garden','lawn','flowers') and a['g'].intersects(C) and a['g'].intersects(B):
            q=_pp(a['g'].difference(B.buffer(.25)),4)
            if q: a['g']=max(q,key=lambda t:t.area)
for x,y in((3963,10215),(6310,14761),(2975,3890),(10359,11353)): _trim(x,y)
_r=dict(_r);_r.update(l=LineString([(21005.9,12774.2),(21007.6,12771.6),(21011.6,12768.6),(21014.2,12764.6),(21015.6,12761.6)]),w=2.6);RD.append(_r);_trim(21013,12771,16)
_trim(8235,6595,26,14)
_j=_near(8574,15695)
if S['f'][_j].area<30: del S['f'][_j]
_A2=shapely.STRtree([a['g'] for a in AR]);_FT=shapely.STRtree(S['f']);_add=[];_ro=0
for b in BL:                                               # a door path that stops a step or two before a round house goes on to its wall
    g=b['g']
    if b['h'] is None or g.area<30 or len(getattr(g,'exterior',g.convex_hull.exterior).coords)<16: continue
    h=[int(q) for q in _FT.query(g,predicate='dwithin',distance=3.2)]
    if not h or min(S['f'][q].distance(g) for q in h)<.5: continue
    if any(AR[int(q)]['k'] in('dvf','dve','dvp','plaza','yard','court','terrace','sandlot') for q in _A2.query(g,predicate='dwithin',distance=.6)): continue
    j=min(h,key=lambda q:S['f'][q].distance(g));t=S['f'][j].intersection(g.buffer(S['f'][j].distance(g)+.5)).centroid;c=g.centroid
    z=LineString([t,c]).buffer(.75,cap_style=2).difference(g)
    z=[q for q in _pp(z) if q.distance(t)<.3]
    if z: S['f'][j]=max(_pp(S['f'][j].union(z[0]).buffer(.02)),key=lambda q:q.area);_ro+=1;_add.append((round(c.x),round(c.y)))
print('round houses reached',_ro,_add[:12])
