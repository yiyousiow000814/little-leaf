# racks and boats off the new ways, a path out of a car park, crumbs left over from earlier corrections
import shapely
from shapely import affinity
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
def ps(g,t='Polygon'): return [p for p in getattr(g,'geoms',[g]) if p.geom_type==t]
ns=[r for r in RD if not r.get('gone') and r['c']=='path' and r['w'] in(3.2,2.4) and r.get('n') is None and r['l'].length>2][-60:]
NW=unary_union([r['l'].buffer(r['w']/2+.45) for r in ns]);yd=STRtree([a['g'] for a in AR if a['k'] in('yard','shingle','quay')]);mv=[]
SZ={'boat':(4.8,1.9),'netrack':(4.7,1.6),'sawhorse':(2.6,1),'board':(1.2,.8)}
for i,x in enumerate(PT):
    if x[0] not in SZ: continue
    q=Point(x[1:3])
    if NW.distance(q)>5: continue
    a,b=(v*(x[4] if len(x)>4 else 1) for v in SZ[x[0]]);f=lambda X,Y:affinity.translate(affinity.rotate(box(-a,-b,a,b),math.degrees(x[3]),origin=(0,0)),X,Y)
    if not f(x[1],x[2]).intersects(NW): continue
    home=[yd.geometries[int(k)] for k in yd.query(q,predicate='intersects')];oth=[Point(p[1:3]) for p in PT if p is not x and abs(p[1]-x[1])<14 and abs(p[2]-x[2])<14 and p[0] in SZ];best=None
    for r in(1,1.6,2.2,2.8,3.4,4,5,6,7,8,9):
        for t in range(16):
            X,Y=x[1]+r*math.cos(t*math.pi/8),x[2]+r*math.sin(t*math.pi/8);g=f(X,Y)
            if g.intersects(NW) or (home and not home[0].buffer(.3).contains(g)) or any(o.distance(Point(X,Y))<4 for o in oth): continue
            best=(X,Y);break
        if best: break
    mv.append((x[0],round(x[1]),round(x[2]),best and round(math.dist(best,x[1:3]),1)));PT[i]=(x[0],*best,*x[3:]) if best else None
PT[:]=[p for p in PT if p is not None];print('moved',mv)
# the path from the bridge in 雪笠村 ran through the bays of the car park; it goes round the outside
r=RD[3287];old=r['l'].buffer(1.35,cap_style=2);l=LineString([(21716.6,6727.2),(21712,6727.4),(21706.6,6728.3),(21695.5,6739.4),(21695.3,6748),(21695.6,6757.5)]);l=LineString(l.segmentize(2).simplify(0).coords)
c=list(l.coords)
for _ in range(3): c=[c[0]]+[q for a,b in zip(c,c[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]]
l=LineString(c);cp=box(21696,6728.3,21731,6759);cut=old.intersection(cp)
S['f'][:]=[p for g in S['f'] for p in (ps(g.difference(cut.buffer(.05))) if g.intersects(cut) else [g]) if p.area>.6]
hard=unary_union([shapely.clip_by_rect(g,21680,6715,21740,6770) for g in S['w']+S['f']+[v for m in S['m'] for v in S['m'][m]] if g.distance(l)<3]);b=l.buffer(1.2).difference(hard);b=max(ps(b),key=lambda g:g.area);S['f'].append(b);r['l']=l
PT[:]=[x for x in PT if not(b.buffer(.8).contains(Point(x[1:3])) and x[0] not in('lamp','gaslamp'))]
# farm with the cherry trees: the stump of the track beside the paved loop
t=min((r for r in RD if not r.get('gone') and r['c'] in('trail','track') and r['l'].length>20),key=lambda r:r['l'].distance(Point(8060.5,4790)));d=t['l'].difference(Point(8060.5,4790).buffer(5.4));t['l']=max(ps(d,'LineString'),key=lambda v:v.length);print('track',t['c'],round(t['l'].length))
# green slit in the pavement of 四条四巷
z=Point(24635,6567).buffer(5);k=[g for g in S['w'] if g.intersects(z)];u=unary_union([shapely.clip_by_rect(g,24620,6552,24650,6582) for g in k]);no=unary_union([b['g'] for b in BL if b['g'].distance(z)<2]+[shapely.clip_by_rect(g,24620,6552,24650,6582) for m in S['m'] for g in S['m'][m] if g.distance(z)<2])
f=[p for p in ps(u.buffer(.5).buffer(-.5).difference(u).difference(no).intersection(z)) if p.area>.05];S['w']+=[p.buffer(.03) for p in f];print('slit',[round(p.area,2) for p in f])
# loose bits of edge line in 东望港
z=Point(16491,5539).buffer(9);pv=unary_union([shapely.clip_by_rect(g,16470,5520,16512,5560) for g in S['w']+S['f']+[v for m in S['m'] for v in S['m'][m]] if g.distance(z)<2]).buffer(.35);n=0
for k in('ed','bo','mo'):
    o=[]
    for g in S[k]:
        if g.intersects(z):
            d=g.difference(z.difference(pv));n+=round(g.length-d.length,1);o+=[v for v in getattr(d,'geoms',[d]) if v.length>.4]
        else: o.append(g)
    S[k][:]=o
print('edge line off',n)
