# arrows on the ground: traffic keeps left, so the drive you reach first on the near side of the road is the way in. A car park has one pair at its gate, a bus terminal one arrow in every drive; nothing else is painted.
import pickle,math,collections
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));PT=W['pts'];AR=W['areas'];NT=collections.Counter()
old=[p for p in PT if p[0]=='arrow'];PT[:]=[p for p in PT if p[0]!='arrow'];new=[]
hub=[a for a in AR if a['k']=='asphalt' and sum(a['g'].contains(Point(p[1],p[2])) for p in old)==3]
for a in hub:                                              # two arrows that point the same way were the way in: turned round, they are the way out
    q=[p for p in old if a['g'].contains(Point(p[1],p[2]))];q.sort(key=lambda p:p[4] if 0 else 0)
    o=next(p for p in q if sum(math.cos(p[3]-u[3])>.9 for u in q)==1);t=[p for p in q if p is not o];d=a['g'].exterior;t.sort(key=lambda p:d.distance(Point(p[1],p[2])));f=t[0]
    new+=[('arrow',f[1],f[2],f[3]+math.pi,1.),('arrow',o[1],o[2],o[3]+math.pi,1.),('arrow',o[1]-math.cos(o[3])*7,o[2]-math.sin(o[3])*7,o[3]+math.pi,1.)];NT['terminals']+=1
lots=[a for a in AR if a['k'] in('parking','asphalt','gravelc','grass_p') and not any(a is h for h in hub)];LT=STRtree([a['g'] for a in lots]);G=[p for p in PT if p[0]=='giveway'];IS=[a['g'] for a in AR if a['k'] in('pkisle','pkwalk')];IT=STRtree(IS);BY=[Point(p[1],p[2]) for p in PT if p[0] in('bayg','bayh','bay','baya','booth','bayb')];BT=STRtree(BY);BD=[b['g'] for b in W['blds']];DT=STRtree(BD)
for p in G:
    P=Point(p[1],p[2]);i=[lots[j] for j in LT.query(P,predicate='dwithin',distance=1.5)]
    if not i: continue
    g=min(i,key=lambda a:a['g'].area)['g'];n=(-math.sin(p[3]),math.cos(p[3]));s=1 if g.contains(Point(p[1]+n[0]*5,p[2]+n[1]*5)) else -1
    if not g.contains(Point(p[1]+s*n[0]*5,p[2]+s*n[1]*5)): continue
    n=(n[0]*s,n[1]*s);h=math.atan2(n[1],n[0]);lf=(math.sin(h),-math.cos(h))       # left of the way in, y runs down
    for d in(7.6,6.,9.2,10.8):
        a,b=[(P.x+n[0]*d+lf[0]*e,P.y+n[1]*d+lf[1]*e) for e in(1.45,-1.45)]
        if all(g.contains(Point(q).buffer(.9)) and not len(IT.query(Point(q).buffer(.5),predicate='intersects')) and not len(BT.query(Point(q),predicate='dwithin',distance=2.6)) and not len(DT.query(Point(q).buffer(1),predicate='intersects')) for q in(a,b)): new+=[('arrow',*a,h,.8),('arrow',*b,h+math.pi,.8)];NT['car parks']+=1;break
    else: NT['gate too narrow for a pair']+=1
PT.extend(new)
for m in W['marks']:                                        # petrol stations: one arrow in each drive, one in front of every lane at the pumps
    if m['t']!='fuel': continue
    x=max(abs(q[0]) for q in m['arr'][:2]);rows=sorted({round(i['y'],1) for i in m['isl']});m['txt']=[];m['arr']=[(-x,4.4,math.pi/2,1),(x,4.4,-math.pi/2,1)]
    if len(rows)<=2:
        x0=min(i['x']-i['l']/2 for i in m['isl'])-1.8
        for y in rows: m['arr'].append((x0,y-2.4,0,.7))
    NT['petrol stations']+=1
    c=Point(m['x'],m['y']);k=len(W['surf']['mo']);W['surf']['mo']=[l for l in W['surf']['mo'] if l.distance(c)>30];NT['yard mouths across a forecourt']+=k-len(W['surf']['mo'])
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('arrows',dict(NT))
