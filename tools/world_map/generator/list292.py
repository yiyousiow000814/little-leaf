# four places the checker sent back
import shapely,math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from collections import Counter
_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
def _redo(box_,line,h,flat=True):
    global S
    js=[j for j in range(len(S['f'])) if S['f'][j].intersects(box_)];B=line.buffer(h,cap_style=2 if flat else 1,join_style=1)
    u=unary_union([S['f'][j] for j in js]).difference(box_).union(B).buffer(.9).buffer(-1.4).buffer(.5);sol=[S['w'][int(j)] for j in shapely.STRtree(S['w']).query(u,'intersects')];u=u.difference(unary_union(sol)) if sol else u
    for j in sorted(js,reverse=True): del S['f'][j]
    S['f'].extend(_pp(u,1.5))
_redo(box(10098,10644,10114,10662),LineString([(10108.3,10643.5),(10107.7,10649),(10106.9,10652.4),(10105.6,10655),(10104.8,10656.6)]),1.55,False)
_redo(box(9814,10152,9828,10166.6),LineString([(9824.2,10151.6),(9822,10158.6),(9820.6,10163.5),(9820.1,10167)]),1.65)
_r9=dict(next(r for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(8237.4,6581))<1.5));_r9.update(l=LineString([(8237.6,6579),(8237.4,6583),(8236.2,6588.5),(8233.6,6595.5),(8231.6,6601.4)]),n=None);RD.append(_r9)
_redo(box(8229,6583,8240,6602),LineString([(8237.6,6579),(8237.4,6583),(8236.2,6588.5),(8233.6,6595.5),(8231.6,6601.4)]),1.15)
_B9=box(3268,7536,3286,7553);j=max(range(len(S['w'])),key=lambda j:S['w'][j].intersection(_B9).area if S['w'][j].distance(Point(3279,7547))<2 else -1)
_e=LineString([(3272.6,7540.9),(3278,7546.)]).buffer(4.75,cap_style=1).intersection(_B9.buffer(6));_a=Point(3278.2,7546.0).buffer(5.0)
g=unary_union([S['w'][j],_a.intersection(box(3276.5,7543,3286,7553))]).buffer(1.6).buffer(-1.6).difference(unary_union([m for k in S['m'] for m in S['m'][k] if m.intersects(_B9)]));S['w'][j]=max(_pp(g),key=lambda q:q.area)
for a in AR:
    if a['k'] in('garden','park') and a['g'].intersects(_a) and a['g'].area<5000: a['g']=max(_pp(a['g'].difference(S['w'][j])),key=lambda q:q.area)
