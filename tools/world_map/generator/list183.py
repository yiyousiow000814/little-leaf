# two bare ruts in the grass far from a house become one small paved place with a car on it
import math
from shapely.ops import unary_union
from shapely.strtree import STRtree
YK=('yard','court','court_d','garden','jgarden','terrace','gravelc','sandlot','snowlot','plaza','plaza_d')
yt=STRtree([a['g'] for a in AR if a['k'] in YK]);bt_=STRtree([b['g'] for b in BL if b['g'].area>30]);rt_=[a for a in AR if a['k'] in('dvl','dvf') and 5<a['g'].area<48];rT=STRtree([a['g'] for a in rt_])
cu=unary_union(S['w']+S['f']+[u for v in S['m'].values() for u in v]) if 0 else None
sT=STRtree(S['w']+S['f']+[u for v in S['m'].values() for u in v]);sL=list(sT.geometries);done=set();go=set();new=[];pk=('dvg','dvs','dvb');nc=[]
for i,a in enumerate(rt_):
    if a['k']!='dvl' or id(a) in done: continue
    g=a['g']
    if len(yt.query(g.buffer(.6),predicate='intersects')) or len(bt_.query(g.buffer(8),predicate='intersects')): continue
    grp=[rt_[int(j)] for j in rT.query(g.buffer(.5),predicate='intersects')];[done.add(id(b)) for b in grp];h=unary_union([b['g'] for b in grp]).convex_hull;r=h.minimum_rotated_rectangle
    near=[sL[int(j)] for j in sT.query(r.buffer(1),predicate='intersects')];p=r.buffer(.35,join_style=2).buffer(-.35).buffer(.35).difference(unary_union(near)) if near else r;p=max(getattr(p,'geoms',[p]),key=lambda u:u.area)
    go|={id(b) for b in grp};e=list(r.exterior.coords);s=max(zip(e,e[1:]),key=lambda q:math.dist(*q));A=math.atan2(s[1][1]-s[0][1],s[1][0]-s[0][0]);c=p.centroid
    if near:
        o=min((c.x+math.cos(A)*4*v,c.y+math.sin(A)*4*v,v) for v in(1,-1)) ;o=max(((unary_union(near).distance(Point(c.x+math.cos(A)*3*v,c.y+math.sin(A)*3*v)),v) for v in(1,-1)))[1]
    else: o=1
    cx,cy=c.x+math.cos(A)*o*(math.dist(*s)/2-3.2),c.y+math.sin(A)*o*(math.dist(*s)/2-3.2)
    dw=min((b for b in AR if b['k'] in('dvg','dvs','dvb','dvp','dve')),key=lambda b:b['g'].distance(c))
    new.append(dict(k=dw['k'],g=p,a=A,pri=3.3));busy=any(abs(t[1]-c.x)<7 and abs(t[2]-c.y)<7 and (t[0][:3]=='car' or t[0][:5]=='cport' or t[0]=='van') for t in PT)
    if not busy: PT.append((('car','car2','car_g','car_r','car_w')[int(c.x+c.y)%5],cx,cy,A if int(c.x)%2 else A+math.pi,1));nc.append((round(c.x),round(c.y),9))
AR[:]=[a for a in AR if id(a) not in go]+new
import json;json.dump(nc,open('/tmp/x/z183.json','w'));print('ruts',len(new))
