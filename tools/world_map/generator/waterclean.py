# pieces of water laid over a mouth are melted into the water round them: no thorn, no notch, no block of darker water out at sea
import pickle,collections,shapely
from shapely.geometry import *
from shapely.ops import unary_union
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));AR=W['areas'];C=pickle.load(open('/tmp/h/coast9.pkl','rb'));LAND=C['LAND'];N=collections.Counter();shapely.prepare(LAND)
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
KW=('water','canalw','pond','moat','lake');RV=[u for g in C['RIVS'] for u in poly(g)];RT=STRtree(RV)
for a in list(AR):                                           # a river fades into the sea by itself
    if a['k']=='water' and a.get('brook') and a['g'].area<2500 and not LAND.contains(a['g'].centroid) and a['g'].intersection(LAND).area<.6*a['g'].area and len(RT.query(a['g'],predicate='intersects')): AR.remove(a);N['block out at sea gone']+=1
P=[a for a in AR if a['k']=='water' and a.get('brook') and (a.get('join') or a['g'].area<900 and any(a['g'].intersection(RV[i]).area>.6*a['g'].area for i in RT.query(a['g'],predicate='intersects')))]
ids={id(a) for a in P};O=[u for a in AR if a['k'] in KW and id(a) not in ids for u in poly(a['g'])]+RV;OT=STRtree(O)
RD=[r for r in W['roads'] if r['c']!='ghost'];RDT=STRtree([r['l'] for r in RD]);BT=STRtree([b['g'] for b in W['blds']]);new=[]
for u in poly(unary_union([a['g'].buffer(.6) for a in P])):
    D=u.buffer(14);G=[O[i].intersection(D) for i in OT.query(D,predicate='intersects')];U=unary_union(G+[u.buffer(-.6)]);S=U.buffer(1.7).buffer(-1.7);T=S.buffer(-.9).buffer(.9)
    thin=unary_union([g for g in G]);S=unary_union([T,S.intersection(thin.buffer(.05))]).buffer(.5).buffer(-.5)
    for q in poly(S.intersection(u.buffer(5))):
        if q.area<.5 or not q.intersects(u): continue
        x=q.difference(U);bad=[r for i in RDT.query(q,predicate='dwithin',distance=9) for r in [RD[i]] if r['l'].buffer(r['w']/2).intersection(x).area>.3]
        if bad: q=q.difference(unary_union([r['l'].buffer(r['w']/2+.2) for r in bad]).difference(U.buffer(.01)));q=max(poly(q),key=lambda g:g.area,default=None)
        if q is not None: new.append(q)
for a in P: AR.remove(a)
AR.extend(dict(k='water',brook=1,g=g,join=1) for g in new);N['pieces']=len(P);N['melted into']=len(new)
# the brook above 小叶镇 is one body of water
Z=box(8560,6309,8605,6395);Q=[a for a in AR if a['k'] in KW and a['g'].intersects(Z)];g=unary_union([a['g'].buffer(.35) for a in Q]).buffer(1.2).buffer(-1.55)
if len(Q)>1 and g.geom_type=='Polygon': Q[0]['g']=g;[AR.remove(a) for a in Q[1:]];N['one brook']+=len(Q)
q=Polygon([(6232.5,10733.5),(6236.5,10727),(6243.5,10725.3),(6244,10735)])
for a in AR:
    if a['k'] in KW and a['g'].area<30000 and a['g'].intersects(q): a['g']=max(poly(a['g'].difference(q).buffer(-1).buffer(1)),key=lambda u:u.area);N['stub']+=1
# the page rounds a corner between two long legs very widely: where another way starts at the corner, the corner stays where it is
import math
PA=[r for r in W['roads'] if r['c'] in('path','trail','track')];AT=STRtree([Point(r['l'].coords[e]) for r in W['roads'] if r['c']!='ghost' for e in(0,-1)])
for r in PA:
    c=list(r['l'].coords);o=[c[0]];ch=0
    for a,b,d in zip(c,c[1:],c[2:]):
        t=abs((math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0])+math.pi)%(2*math.pi)-math.pi);u,v=math.dist(a,b),math.dist(b,d)
        if t>.5 and max(u,v)>14 and len(AT.query(Point(b),predicate='dwithin',distance=7)):
            f=min(4,u*.4);g=min(4,v*.4);o+=[(b[0]+(a[0]-b[0])*f/u,b[1]+(a[1]-b[1])*f/u),b,(b[0]+(d[0]-b[0])*g/v,b[1]+(d[1]-b[1])*g/v)];ch=1
        else: o.append(b)
    if ch: r['l']=LineString(o+[c[-1]]);N['corner kept']+=1
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('waterclean',dict(N))
