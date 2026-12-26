# 贝壳岛 made ready for 3D: no van across the road, no path running beside a pavement; folded crumbs of paths go everywhere
import math,shapely,numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_n=0
for r in RD:
    if r.get('gone') or r['l'].length>9: continue
    c=list(r['l'].coords);t=0
    for a,b,d in zip(c,c[1:],c[2:]):
        u=(b[0]-a[0],b[1]-a[1]);v=(d[0]-b[0],d[1]-b[1]);hh=math.hypot(*u)*math.hypot(*v)
        if hh>1e-6: t=max(t,math.degrees(math.acos(max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/hh)))))
    if t>150 or (r['c']=='lane' and t>95 and r['l'].length<6 and r['l'].distance(Point(5779,15821))<3): r['gone']=1;_n+=1
print('folded crumbs of ways',_n)
P=Point(5779,15821)
M=next(r['l'] for r in RD if not r.get('gone') and r['c']=='lane' and r['l'].distance(P)<1.5 and r['l'].length>60)
sm=LineString([M.interpolate(t) for t in range(0,int(M.length))]);Z=P.buffer(8.5)
W0=[(k,i,g) for k in S['m'] for i,g in enumerate(S['m'][k]) if g.intersects(P.buffer(4))]
k,ii,g=max(W0,key=lambda t:t[2].intersection(Z).area)
side=lambda q:( lambda t:(lambda a,b:(b.x-a.x)*(q.y-a.y)-(b.y-a.y)*(q.x-a.x))(M.interpolate(max(0,t-1)),M.interpolate(t+1)))(M.project(q))
pier=Point(5775,15812);land=Point(5784,15828);sg=side(land)
half=2.2
bul=[q for q in _pp(g.intersection(Z).difference(M.buffer(half)),.3) if side(q.centroid)*sg>0]
B=unary_union(bul)
print('bulge',round(B.area,1),'half',round(half,2))
S['m'][k][ii]=max(_pp(g.difference(B.buffer(.01))),key=lambda q:q.area)
wi=[j for j,w in enumerate(S['w']) if w.intersects(Z)];ma=max(wi,key=lambda j:S['w'][j].intersection(land.buffer(9)).area)
band=M.buffer(half+1.95).difference(M.buffer(half-.01)).intersection(P.buffer(9.5));band=unary_union([q for q in _pp(band) if side(q.centroid)*sg>0])
new=unary_union([S['w'][ma]]+[band,B.buffer(.01).intersection(M.buffer(half+1.95))])
small=[j for j in wi if j!=ma and S['w'][j].area<40 and S['w'][j].distance(land)<6]
S['w'][ma]=max(_pp(new.buffer(.1).buffer(-.1).buffer(-.3).buffer(.3)),key=lambda q:q.area)
yard=min((a for a in AR if a['k']=='sandlot' and a['g'].distance(land)<1),key=lambda a:a['g'].centroid.distance(land))
yard['g']=max(_pp(unary_union([yard['g']]+[S['w'][j].buffer(.05) for j in small]+[B.buffer(.05)]).difference(S['w'][ma])),key=lambda q:q.area)
for j in sorted(small,reverse=True): del S['w'][j]
# kerb line follows
mm=S['m'][k][ii];S['w'][ma]=max(_pp(S['w'][ma].difference(mm)),key=lambda q:q.area);RG=P.buffer(11.5);L=S['ed'];rest=[];keep=[]
for v in L:
    if v.intersects(RG) and v.distance(S['w'][ma])<.25 and v.intersection(RG).distance(S['w'][ma])<.25 and side(v.intersection(RG).interpolate(.5,normalized=True) if v.intersection(RG).geom_type=='LineString' else v.intersection(RG).centroid)*sg>0:
        rest+=[u for u in getattr(v.difference(RG),'geoms',[v.difference(RG)]) if u.geom_type=='LineString' and u.length>.05]
        rest+=[u for u in getattr(v.intersection(RG),'geoms',[v.intersection(RG)]) if u.geom_type=='LineString' and u.length>.05 and u.interpolate(.5,normalized=True).distance(S['w'][ma])>.3]
    else: keep.append(v)
sh=shapely.set_precision(mm.boundary,0).intersection(S['w'][ma].buffer(.06)).intersection(RG);sh=shapely.line_merge(sh) if sh.geom_type=='MultiLineString' else sh;sh=[u for u in getattr(sh,'geoms',[sh]) if u.geom_type=='LineString' and u.length>.4]
from shapely.ops import snap
_m=shapely.MultiLineString(rest+[snap(u,shapely.MultiPoint([Point(c.coords[e]) for c in rest for e in(0,-1)]),.35) if rest else u for u in sh]);_m=shapely.line_merge(_m);gs=list(getattr(_m,'geoms',[_m]));L[:]=keep+gs;print('kerb redrawn',len(gs),[round(u.length) for u in gs])
for l in LN:
    if l['k']=='fence' and l['l'].distance(Point(5782,15824))<2.5:
        c=[p for p in l['l'].coords];l['l']=LineString([p if M.distance(Point(p))>half+(5 if abs(M.project(Point(p))-M.project(P))<5.5 else 2.3) else (lambda b,d:(b.x+(p[0]-b.x)/d*(half+2.3),b.y+(p[1]-b.y)/d*(half+2.3)))(M.interpolate(M.project(Point(p))),max(.1,M.distance(Point(p)))) for p in c])
for n,p in enumerate(PT):
    if p[0]=='van' and Point(p[1],p[2]).distance(P)<4: PT[n]=('van',5774.6,15812.5,math.atan2(-20,-4.5),p[4])
# the path along the west lane starts where it leaves the lane for the shore
for r in RD:
    if r['c']=='path' and not r.get('gone') and Point(5721.9,15870.6).distance(r['l'])<.3 and Point(5701,15907.6).distance(r['l'])<.6:
        lane=min((q['l'] for q in RD if q['c']=='lane' and not q.get('gone')),key=lambda l:l.distance(Point(5709,15897)));x=r['l'].intersection(lane);x=min(getattr(x,'geoms',[x]),key=lambda q:q.distance(Point(5709,15897)));t=r['l'].project(x);old=shapely.ops.substring(r['l'],0,t);r['l']=shapely.ops.substring(r['l'],t,r['l'].length)
        cut=old.buffer(2.6).difference(r['l'].buffer(1.6))
        for j in range(len(S['f'])-1,-1,-1):
            if S['f'][j].intersects(cut):
                ps=_pp(S['f'][j].difference(cut),1.5)
                if ps: S['f'][j]=max(ps,key=lambda q:q.area)
                else: del S['f'][j]
        print('path cut',round(old.length,1))
