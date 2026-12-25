# 南灯站: the road ends behind the platform and no longer runs over the rails into it. 雪笠站: the stub behind the forecourt goes. 风沙站: the roof of the platform keeps off the road
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import translate
from shapely.ops import unary_union,substring,linemerge
def _split(k):
    S[k][:]=[p for g in S[k] for p in getattr(g,'geoms',[g]) if p.geom_type in('Polygon','LineString') and (p.area>1.2 or p.geom_type=='LineString' and p.length>.5)]
def lift(z,kinds=('w','f')):
    for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in getattr(g.difference(z) if g.intersects(z) else g,'geoms',[g.difference(z) if g.intersects(z) else g]) if p.geom_type=='Polygon' and p.area>.4]
    for k in kinds: S[k][:]=[g.difference(z).buffer(-.2).buffer(.2) if g.intersects(z) else g for g in S[k]];_split(k)
    for k in('ed','bo','mo'): S[k][:]=[g.difference(z) if g.intersects(z) else g for g in S[k]];_split(k)
    S['mk'][:]=[(t,v) for t,l in S['mk'] for v in getattr(l.difference(z) if l.intersects(z) else l,'geoms',[l.difference(z) if l.intersects(z) else l]) if v.length>1]
# 南灯站
C=Point(16289,12556);rl=min(W['rails'],key=lambda r:r['l'].distance(C))['l'];rs=[r['l'] for r in W['rails'] if r['l'].distance(C)<25];pl=[a for a in AR if a['k']=='platform' and a['g'].distance(C)<30];print('platforms',[round(a['g'].area) for a in pl],len(rs))
rd=min((r for r in RD if not r.get('gone') and r['c']=='rural'),key=lambda r:r['l'].distance(C));u=pl[1]['g'].union(pl[2]['g']) if len(pl)>2 else None
g2=[a for a in pl if a['g'].area<220];g1=[a for a in pl if a['g'].area>220][0]
j=unary_union([a['g'] for a in g2]);j=j.buffer(9,join_style=2).buffer(-9,join_style=2);j=max(getattr(j,'geoms',[j]),key=lambda q:q.area);j=j.difference(rl.buffer(1.75));g2[0]['g']=j;AR[:]=[a for a in AR if not(len(g2)>1 and a is g2[1])]
q=g1['g'].buffer(6,join_style=2).buffer(-6,join_style=2).difference(rl.buffer(1.75)).difference(unary_union([b['g'] for b in BL if b['k']=='station' and b['g'].distance(C)<30]));g1['g']=max(getattr(q,'geoms',[q]),key=lambda q:q.area)
s=max(q*.5 for q in range(0,90) if rd['l'].interpolate(q*.5).distance(j)<.5)+.5
rd['l']=substring(rd['l'],s,rd['l'].length);print('road starts',s,rd['l'].coords[0])
z=unary_union([j,g1['g'],rl.intersection(C.buffer(30)).buffer(6.5),box(16276,12545,16290,12562).difference(rd['l'].buffer(6))]);lift(z)
n=len(PT);PT[:]=[p for p in PT if not(p[0] in('xing','barrier','tactile','grate','signal') and Point(p[1:3]).distance(C)<13)];print('crossing things off',n-len(PT))
e=unary_union([g for m in S['m'] for g in S['m'][m] if g.distance(j)<4]).boundary.intersection(j.buffer(1.2));S['ed']+=[v for v in getattr(e,'geoms',[e]) if v.geom_type=='LineString' and v.length>1]
# 雪笠站
D=Point(22040,6985);rd=next(r for r in RD if not r.get('gone') and r['c']=='rural' and r['l'].distance(Point(22049,6991))<2);yd=min((a for a in AR if a['k']=='yard' and a['g'].distance(D)<12),key=lambda a:abs(a['g'].area-628))
c=list(rd['l'].coords);i=max(i for i,p in enumerate(c) if p[0]>22026);x=rd['l'].intersection(yd['g'].buffer(.3));s=max(rd['l'].project(Point(p)) for v in getattr(x,'geoms',[x]) for p in v.coords);rd['l']=substring(rd['l'],s-.3,rd['l'].length);print('forecourt road',round(s,1),rd['l'].coords[0])
z=box(22040,6968,22068,6995).difference(yd['g']);lift(z);n=len(PT);PT[:]=[p for p in PT if not(p[0] in('kbay','dropk','grate','tactile','drive','car','car_w','cpade','cpadc','cpadd','cpada','cpadb') and z.contains(Point(p[1:3])))];print('off',n-len(PT),{p[0] for p in PT if z.contains(Point(p[1:3]))},[(a['k'],round(a['g'].area)) for a in AR if a['g'].intersects(z) and a['g'].area<400])
AR[:]=[a for a in AR if not(a['k'] in('walk','tact') and a['g'].area<200 and a['g'].intersection(z).area>.5*a['g'].area)]
# 风沙站
b=min((b for b in BL if b['k']=='canopy' and b['parts'][0][2]>20),key=lambda b:b['g'].distance(Point(11730,6607)));q=b['parts'][0];st=min((x for x in BL if x['k']=='station'),key=lambda x:x['g'].distance(b['g']));t=q[4];ux,uy=math.cos(t),math.sin(t);sg=1 if (st['g'].centroid.x-q[0])*ux+(st['g'].centroid.y-q[1])*uy>0 else -1
b['parts']=[(q[0]+sg*ux*3,q[1]+sg*uy*3,q[2]-6,*q[3:])];from shapely.affinity import rotate;b['g']=translate(rotate(box(-(q[2]-6)/2,-q[3]/2,(q[2]-6)/2,q[3]/2),t,origin=(0,0),use_radians=True),q[0]+sg*ux*3,q[1]+sg*uy*3);print('roof',b['parts'])
