# painted bays without ground, farm lane mouth without the side alley, tiny loose bits of pavement
from shapely.geometry import Point,LineString
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
import collections
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
_ls=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
_NA={'garden','lawn','green','urban','grass_p','meadow','park','pkisle','jgarden','glade','field','farm','orchard','herb','swale','moss','bed','dune','wood','forest','rice','water','tilled','pasture','heath','sand','beach','snow'}
HS=STRtree([a['g'] for a in AR if a['k'] not in _NA]+S['f']+[g for v in S['m'].values() for g in v]+[b['g'] for b in BL]);z=[p for p in PT if p[0] in('bay','baya','bayb','bayh','bayg') and not len(HS.query(Point(p[1:3]),predicate='dwithin',distance=.3))];i_={id(p) for p in z};PT[:]=[p for p in PT if id(p) not in i_];print('bays without ground',len(z),[(p[0],round(p[1]),round(p[2])) for p in z][:30])
D=Point(15196,9694).buffer(17);r=RD[2490];mi=[g for g in S['m'][1] if g.intersects(D)];M0=unary_union(mi)
c0=Point(15189.5,9696.2);n=unary_union([r['l'].buffer(r['w']/2,cap_style=2),LineString([(15187.6,9698.6),(15193,9693.5)]).buffer(2.2,cap_style=2)]).buffer(3).buffer(-3)
nm=unary_union([M0.difference(D),n.intersection(D.buffer(.5))]).buffer(.05).buffer(-.05);ids={id(g) for g in mi};S['m'][1][:]=[g for g in S['m'][1] if id(g) not in ids]+_pp(nm,.5)
b=nm.boundary.intersection(D);S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(D)) if g.intersects(D) else [g])]+_ls(linemerge(b) if b.geom_type=='MultiLineString' else b)
W1=S['w'];T=STRtree(W1);k=0;o=[]
for i,g in enumerate(W1):
    if g.area<4 and len(T.query(g,predicate='dwithin',distance=.06))<2: k+=1;continue
    o.append(g)
S['w'][:]=o;print('loose bits',k)
