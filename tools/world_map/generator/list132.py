# spikes on the kerbs of car parks, one row of give-way marks, one bus place before an exit, four crossings by bus stops
import math
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union,linemerge
n=0
for a in AR:
    if a['k'] in('parking','sandp','gravelc','asphalt','court','pkisle','grass_p','pkwalk','yard') and a['g'].area<2e4:
        g=a['g'];o=g.buffer(-.22,join_style=2).buffer(.22,join_style=2);x=g.difference(o.buffer(.03))
        if any(max(u.bounds[2]-u.bounds[0],u.bounds[3]-u.bounds[1])>1.5 for u in getattr(x,'geoms',[x]) if not u.is_empty) and g.area-o.area<max(6,g.area*.03) and not o.is_empty: a['g']=o.simplify(.02);n+=1
print('spikes off',n)
live_=[r for r in RD if not r.get('gone') and r['c']!='ghost'];_dir=lambda l,s:(lambda p,q:math.atan2(q.y-p.y,q.x-p.x))(l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1)))
for i,p in enumerate(PT):
    if p[0]=='giveway' and math.dist(p[1:3],(15001.8,6585.9))<4:
        P=Point(p[1:3]);r=min((r for r in live_ if r['n']=='云端公路'),key=lambda r:r['l'].distance(P));lot=next(a for a in AR if a['k']=='sandp' and a['g'].distance(P)<3)
        z=lot['g'].intersection(r['l'].buffer(r['w']/2+1.2));c=z.centroid;s=r['l'].project(c);k=r['l'].interpolate(s);d=math.hypot(c.x-k.x,c.y-k.y);u=((c.x-k.x)/d,(c.y-k.y)/d);o=r['w']/2+1.5;m=max(z.minimum_rotated_rectangle.bounds[3]-z.minimum_rotated_rectangle.bounds[1],3)
        PT[i]=('giveway',k.x+u[0]*o,k.y+u[1]*o,math.atan2(-u[0],u[1]),min(1,max(.5,(m-1.2)/6)));print('give way',PT[i],round(m,1))
P=Point(24964.6,10355)
for i,p in enumerate(PT):
    if p[0] in('busbox','shelter','bshel','busstop') and P.distance(Point(p[1:3]))<3: PT[i]=(p[0],p[1]-15.5,*p[2:]);print('bus place moved',p[0])
_ls=lambda g:[u for u in getattr(linemerge(g) if g.geom_type=='MultiLineString' else g,'geoms',[linemerge(g) if g.geom_type=='MultiLineString' else g]) if u.geom_type=='LineString' and u.length>.3]
cut=[]
for nm,x,y,ds in(('中轴大路',24480,6736,17),('旧城公路',9950,9748,-10.5),('雪口公路',5124,1342,10.5),('眠风环路',24258,13353,0)):
    P=Point(x,y);r=min((r for r in live_ if r['n']==nm),key=lambda r:r['l'].distance(P));l=r['l'];s=l.project(P)+ds;c=l.interpolate(s);t=_dir(l,s);L=r['w']-.2;h=(L-2)/2;m=max(4,round(h));nn=(-math.sin(t),math.cos(t));Z=rotate(box(c.x-2.6,c.y-L/2-2.6,c.x+2.6,c.y+L/2+2.6),t,origin=(c.x,c.y),use_radians=True)
    PT[:]=[p for p in PT if not(Z.contains(Point(p[1:3])) and p[0] not in('busbox',))]
    for k in(1,-1):
        PT.append((f'zeb{m}',c.x+nn[0]*k*(L/2-h/2),c.y+nn[1]*k*(L/2-h/2),t+math.pi/2,h/m));PT.append(('tactile',c.x+nn[0]*k*(r['w']/2+.85),c.y+nn[1]*k*(r['w']/2+.85),t,h/m))
    PT.append(('refuge',c.x,c.y,t,1.));cut.append(rotate(box(c.x-5,c.y-1.6,c.x+5,c.y+1.6),t,origin=(c.x,c.y),use_radians=True).union(Z));print('crossing',nm,round(c.x),round(c.y))
cu=unary_union(cut);S['mk'][:]=[(t,u) for t,l in S['mk'] for u in(_ls(l.difference(cu)) if l.intersects(cu) else [l])]
