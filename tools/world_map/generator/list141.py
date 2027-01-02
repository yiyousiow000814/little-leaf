# 六条 gate: the ticket hut stands beside the path, the pavement runs through where it stood, lanterns flank the gate. Short dead ends: the ones that lead nowhere go, the ones that stop short of their goal are led there
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import translate
from shapely.ops import unary_union
def newpath(pts,w):
    L=LineString(pts);RD.append(dict(c='path',w=w,l=L,n=None,br=[],tn=[],ov=[],oa=[],un=[]));z=L.buffer(w/2+1.2);n=len(PT);PT[:]=[x for x in PT if not(z.contains(Point(x[1:3])) and x[0] not in('stele','bench','lantern'))];print('path',round(L.length,1),'off',n-len(PT));return L
def drop(i,a,b):
    r=RD[i];print('gone',i,r['c'],round(r['l'].length,1));r['l']=LineString([(1,1),(2,1)]);r['gone']=1
# ticket hut
b=next(b for b in BL if b.get('use')=='门票小屋' and b['g'].distance(Point(24766,6900))<4);c=b['parts'][0];dx=24769.6-float(c[0]);dy=6900.9-float(c[1])
b['parts']=[(float(c[0])+dx,float(c[1])+dy,*c[2:])];b['g']=translate(b['g'],dx,dy)
if b.get('door') is not None and not isinstance(b['door'],(int,str)): print('door',b['door'])
hole=box(24762.8,6902.4,24769.2,6906.4);ws=[i for i,g in enumerate(S['w']) if g.distance(hole)<.3]
near=[(i,round(S['w'][i].area,1)) for i in ws];print('pavement near',near)
if ws:
    k=max(ws,key=lambda i:S['w'][i].area)
    W0=S['w'][k];b1=W0.intersection(box(24752,6900,24760,6910)).bounds;b2=W0.intersection(box(24771,6900,24778,6910)).bounds;print('edges',b1,b2)
    u=Polygon([(24760,b1[1]),(24771,b2[1]),(24771,b2[3]),(24760,b1[3])])
    S['f'][:]=[v for g in S['f'] for v in getattr(g.difference(u) if g.intersects(u) else g,'geoms',[g.difference(u) if g.intersects(u) else g]) if v.area>.3]
    u=u.difference(unary_union([g for m in S['m'] for g in S['m'][m] if g.distance(hole)<1]));g=S['w'][k].union(u.buffer(.02)).buffer(.03).buffer(-.03);print('filled',round(g.area-S['w'][k].area,1));S['w'][k]=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
    z=box(24760.5,b1[1]+.25,24770.5,b1[3]-.25)
    for q in('ed','bo','mo'): S[q][:]=[v for g in S[q] for v in getattr(g.difference(z) if g.intersects(z) else g,'geoms',[g.difference(z) if g.intersects(z) else g]) if not v.is_empty]
lan=[i for i,p in enumerate(PT) if p[0]=='lantern' and Point(p[1:3]).distance(Point(24769,6897))<9];print('lanterns',[PT[i][:3] for i in lan])
for i,(x,y) in zip(lan,((24761.6,6892.2),(24759.4,6897.6),(24768.6,6893.6),(24772.6,6893.6))): PT[i]=(PT[i][0],x,y,*PT[i][3:])
# dead ends that lead nowhere
for x,y in((13970.7,10629.1),):
    i=next(i for i,r in enumerate(RD) if not r.get('gone') and r['c']=='path' and r['l'].length<12 and Point(r['l'].coords[0]).distance(Point(x,y))<1);l=RD[i]['l'];drop(i,0,0)
    z=l.buffer(2.2).intersection(box(13960,10620,13985,10634.2));S['f'][:]=[p for g in S['f'] for p in getattr(g.difference(z) if g.intersects(z) else g,'geoms',[g.difference(z) if g.intersects(z) else g]) if p.area>.5]
i=next(i for i,r in enumerate(RD) if not r.get('gone') and r['c']=='track' and r['l'].distance(Point(25496.9,6893.8))<.5 and r['l'].length<30);z=RD[i]['l'].buffer(2.4).difference(unary_union([r['l'].buffer(r['w']/2+.05) for r in RD if not r.get('gone') and r['c']!='track' and r['l'].distance(RD[i]['l'])<3]));drop(i,0,0);S['f'][:]=[p for g in S['f'] for p in getattr(g.difference(z).buffer(-.15).buffer(.15) if g.intersects(z) else g,'geoms',[g.difference(z).buffer(-.15).buffer(.15) if g.intersects(z) else g]) if p.area>.5]
# paths that stop short
r=RD[943];P=Point(21613,13137);e=min((Point(r['l'].coords[0][:2]),Point(r['l'].coords[-1][:2])),key=lambda q:q.distance(P));bd=[a for a in AR if a['k']=='filterbed' and a['g'].distance(P)<30];f=min(bd,key=lambda a:a['g'].distance(P))['g']
from shapely.ops import nearest_points
q=nearest_points(f,e)[0];print('beds',len(bd),'gap',round(q.distance(e),1));newpath([(e.x,e.y),(e.x+(q.x-e.x)*.8,e.y+(q.y-e.y)*.8)],2.4)
w=unary_union([a['g'] for a in bd]).buffer(2.2,join_style=2);AR.insert(min(AR.index(a) for a in bd),dict(k='court',g=w))
# 换班石: a path from the platform side
p=next(p for p in W['pois'] if p.get('n')=='换班石');print([ (a['k'],[round(v) for v in a['g'].bounds]) for a in AR if a['k'] in('platform','quay','court') and a['g'].distance(Point(p['x'],p['y']))<110])
G=min((a['g'] for a in AR if a['k']=='gravelc'),key=lambda g:g.distance(Point(p['x'],p['y'])));e=nearest_points(G,Point(20590,9966))[0];newpath([(20621.6,9962.5),(20612,9965.5),(20600,9967),(e.x-.6,e.y)],2)
# paths get their paving: a way in RD alone is not drawn
hard=S['w']+[g for m in S['m'] for g in S['m'][m]]+[b['g'] for b in BL]
def pave(r,ends=0):
    l=r['l'];z=l.buffer(r['w']/2,cap_style=2 if not ends else 1);z=unary_union([z]+[Point(l.coords[k]).buffer(r['w']/2) for k in(0,-1)])
    z=z.difference(unary_union([g for g in hard if g.intersects(z)]+[u.buffer(r['w']/2+.3,cap_style=2) for u in r.get('ov') or []]+[a['g'] for a in AR if a['k'] in('filterbed','gravelc') and a['g'].intersects(z)]))
    n=[g for g in S['f'] if g.intersects(z)];S['f'][:]=[g for g in S['f'] if not g.intersects(z)];u=unary_union(n+[z]).buffer(.02).buffer(-.02);v=[p for p in getattr(u,'geoms',[u]) if p.geom_type=='Polygon' and p.area>.3];S['f'].extend(v);print('paved',round(l.length,1),round(z.area,1),'joins',len(n))

# the way to a door meets the middle of the wall, not the corner
for i in(3343,3344):
    r=RD[i];l=r['l'];b=min(BL,key=lambda b:b['g'].distance(l));e=Point(l.coords[-1]);c=list(b['g'].exterior.coords);far=LineString([e,b['g'].centroid])
    w=[LineString([c[k],c[k+1]]) for k in range(len(c)-1) if Point(c[k]).distance(Point(c[k+1]))>2.4];w=min(w,key=lambda s:s.interpolate(.5,normalized=True).distance(e));m=w.interpolate(.5,normalized=True)
    tg=[x['l'] for x in RD if x is not r and not x.get('gone') and x['l'].distance(e)<1.2] or [g.boundary for g in S['f'] if g.distance(e)<.6];q=nearest_points(tg[0],m)[0] if tg else e;print('door way',b['k'],round(m.distance(q),1),len(tg))
    k=m.distance(q);r['l']=LineString([(m.x+(m.x-q.x)/k*.3,m.y+(m.y-q.y)/k*.3),(q.x,q.y)]);z=r['l'].buffer(r['w']/2+.8);PT[:]=[x for x in PT if not(z.contains(Point(x[1:3])) and x[0] in('tuft','bush','bench','flower','rock','stone'))]
for i in range(3343,len(RD)):
    if not RD[i].get('gone'): pave(RD[i])
from shapely.ops import substring
l=RD[3313]['l'];g=l.difference(unary_union([q for q in hard if q.intersects(l)]));g=max(getattr(g,'geoms',[g]),key=lambda q:q.length);print('bridge span',round(g.length,1))
for u in(substring(g,0,3.6),substring(g,g.length-3.6,g.length)): pave(dict(l=u,w=RD[3313]['w']))
