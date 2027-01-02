# paths in car parks that folded back to the way out are cut short; a stray row of stones at a lane end goes
import shapely
from shapely.geometry import Point,box
def _cut(p,c):
    for a in list(AR):
        if a['k']=='pkwalk' and a['g'].distance(Point(p))<.3 and a['g'].area<300:
            if c is None: AR.remove(a);print('path gone',p);continue
            g=a['g'].difference(c);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area).buffer(-.6).buffer(.6);a['g']=g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area);print('path cut',p,round(a['g'].area))
_cut((11757,6563),box(11754.6,6558,11768,6571));_cut((21305,7460),None);_cut((8360,5566),box(8350,5558,8363.4,5576))
z=[]
for g in S['mo']:
    if g.distance(Point(3220,7696))<1.5: print('sill gone',round(g.length,1));continue
    z.append(g)
S['mo'][:]=z
