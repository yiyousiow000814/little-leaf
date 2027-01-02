# paths stop at the running track and at the first row of panels; the old mine gets a way down, a lake at its bottom, fallen rock and green coming back
def _cut82(k,x,y,rg,keep=0):
    G=unary_union([a['g'] for a in AR if a['k']==k and a['g'].distance(Point(x,y))<rg]);G=unary_union([Polygon(g.exterior) for g in getattr(G,'geoms',[G])]).buffer(.05);n=0
    for r in RD[:]:
        if r['c'] in('path','trail','track') and r['l'].intersects(G) and r['l'].intersection(G).length>.5:
            g=r['l'].difference(G);p=[q for q in getattr(g,'geoms',[g]) if q.length>1.5]
            if p: r['l']=max(p,key=lambda q:q.length);n+=1
    F=S['f'];
    for i,g in enumerate(S['pa']):
        if hasattr(g,'geom_type') and g.geom_type=='LineString' and g.intersects(G):
            d=g.difference(G);p=[q for q in getattr(d,'geoms',[d]) if q.length>1.5]
            if p: S['pa'][i]=max(p,key=lambda q:q.length)
    for i in range(len(F)-1,-1,-1):
        g=F[i]
        if hasattr(g,'area') and g.intersects(G) and g.intersection(G).area>.3:
            d=g.buffer(0).difference(G)
            if d.is_empty: F.pop(i);continue
            F[i]=d if d.geom_type=='Polygon' else max(d.geoms,key=lambda q:q.area)
            n+=1
    print('cut at',k,n)
_cut82('track',8480,6985,20);_cut82('run',20991,12768,12)
import random as _r82
rg=_r82.Random(82);C=(13900,5223)
Q=sorted([a for a in AR if a['k'] in('quarry','quarry2') and a['g'].distance(Point(C))<30 and a['g'].area>900],key=lambda a:-a['g'].area)
def _on82(a,f):                                              # the point at angle a, at the share f of the way from the middle to the rim
    e=Q[0]['g'].exterior.intersection(LineString([C,(C[0]+200*math.cos(a),C[1]+200*math.sin(a))]));e=max(getattr(e,'geoms',[e]),key=lambda p:p.distance(Point(C)));return (C[0]+(e.x-C[0])*f,C[1]+(e.y-C[1])*f)
_way=[(13979,5225)]+[_on82(.08+2*math.pi*1.12*t,.93-.52*t) for t in [i/60 for i in range(1,61)]]
_way=LineString(_way)
for _ in range(2): c=list(_way.coords);_way=LineString([c[0]]+[((a[0]+b[0]+d[0])/3,(a[1]+b[1]+d[1])/3) for a,b,d in zip(c,c[1:],c[2:])]+[c[-1]])
_ramp=_way.buffer(3,cap_style=2);AR.append({'k':'sandp','g':_ramp,'pri':3.4,'t':'旧矿车道，绕着矿坑往下'})
_lake=Polygon([(C[0]+u*(1+.13*math.sin(3*t+1)+.07*math.sin(5*t)),C[1]+v*(1+.12*math.sin(2*t+2)+.06*math.cos(5*t))) for t in [i*math.pi/24 for i in range(48)] for u,v in((21*math.cos(t),13.5*math.sin(t)),)]).buffer(0).difference(_ramp.buffer(1.2));_lake=max(getattr(_lake,'geoms',[_lake]),key=lambda g:g.area)
AR.append({'k':'sandp','g':_lake.buffer(1.6),'pri':3.3});AR.append({'k':'water','g':_lake,'pri':3.5,'t':'矿坑积水成的湖'})
_no=unary_union([_ramp.buffer(1.4),_lake.buffer(.8)]);n=0
def _p82(k,x,y,r=None,s=1.):
    global n
    PT.append((k,round(x,2),round(y,2),rg.uniform(0,6.28) if r is None else r,round(s,2)));n+=1
for i,a in enumerate(Q[1:],1):                               # rock lies at the foot of each face, in groups, not in a row
    e=a['g'].exterior;L=e.length;s=0
    while s<L:
        s+=rg.expovariate(1/7);p=e.interpolate(s%L)
        for _ in range(rg.choice((1,1,2,3))):
            x,y=p.x+rg.gauss(0,1.5),p.y+rg.gauss(0,1.5)
            if not _no.contains(Point(x,y)): _p82(rg.choice(('rock','stone','stone','rocks')),x,y,None,rg.uniform(.5,1.15))
for _ in range(70):                                          # green coming back on the benches
    x,y=_on82(rg.uniform(0,6.28),rg.uniform(.3,.98))
    if not _no.buffer(1).contains(Point(x,y)): _p82(rg.choice(('tuft','tuft','bush','round','birch')),x,y,None,rg.uniform(.45,.9))
for k,s in(('barrier',5),('board',9),('cart',118),('barrel',119.5)):
    p,q=_way.interpolate(s),_way.interpolate(s+1);t=math.atan2(q.y-p.y,q.x-p.x);o=0 if k=='barrier' else 3.9;_p82(k,p.x-math.sin(t)*o,p.y+math.cos(t)*o,t+(math.pi/2 if k=='barrier' else 0))
x,y=_lake.exterior.interpolate(.4,normalized=True).coords[0];_p82('ladder',x+1,y);_p82('rowboat',_lake.centroid.x+4,_lake.centroid.y+2,.7)
print('old mine',n,'ramp',round(_way.length))
