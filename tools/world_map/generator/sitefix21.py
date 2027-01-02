# more single places from the light part of the list. exec'd by run19.py after sitefix20.py
_n21=_c16.Counter()
@fix(1312)
def _():                                                  # no private bridge over the moat of the castle: the yard opens on the lane behind it
    M=[a['g'] for a in AR if a['k']=='moat' and a['g'].distance(Point(25640,11700))<900];MU=unary_union(M);k=[]
    for r in RD:
        if r['c']=='path' and r['w']<2.6 and 40<r['l'].length<140 and r['l'].intersection(MU).length>12 and any(r['l'].distance(Point(q))<16 for q in((25652,11690),(25675,11690),(25630,11690),(25692,11595),(25735,11595))): k.append(r)
    for r in k:
        RD.remove(r);_n21['private bridges over the moat gone']+=1
        for e in(0,-1):
            p=Point(r['l'].coords[e]);c=[b for b in BL if b['k'] in('canopy','shed','gate') and b['g'].area<20 and b['g'].distance(p)<9]
            y=min((a for a in AR if a['k'] in('gravelc','court') and 200<a['g'].area<900),key=lambda a:a['g'].distance(p))
            if y['g'].distance(p)>12: continue
            q=min((s for s in RD if s['c'] in('path','lane','street','alley','ped') and s is not r and s['l'].length>60 and s not in k),key=lambda s:s['l'].distance(y['g'].centroid))
            z=q['l'].interpolate(q['l'].project(y['g'].centroid));t=nearest_points(y['g'],z)[0];b=min((v for v in BL if v['k']=='canopy' and v['g'].distance(p)<9),key=lambda v:v['g'].distance(p),default=None)
            print('  yard',round(p.x),round(p.y),q['c'],round(z.distance(t)))
            if z.distance(t)>60: continue
            rd('path',[(t.x+(y['g'].centroid.x-t.x)*.04,t.y+(y['g'].centroid.y-t.y)*.04),(z.x,z.y)],w=2.2)
            for l in LN:
                if l['k']=='whitewall' and l['l'].distance(t)<4: l['l']=(lambda d:max(getattr(d,'geoms',[d]),key=lambda u:u.length))(l['l'].difference(t.buffer(1.5)))
            if b is not None:
                a=math.atan2(z.y-t.y,z.x-t.x);BL.remove(b);o=b['parts'][0];bl(t.x,t.y,o[2],o[3],a+math.pi/2 if o[2]>o[3] else a,o[5],o[6],'canopy')
@fix(1314)
def _(): rd('path',[(24768,6890),(24765,6897),(24762.5,6903.6)],w=2.4)
@fix(17)
def _():
    k=[r for r in RD if r['c'] in('lane','street','rural','alley') and 20<r['l'].length<90 and min(math.dist(r['l'].coords[e][:2],(9161,7701)) for e in(0,-1))<7]
    for r in k: RD.remove(r);_n21['spare turning street']+=1
    for r in [r for r in RD if r['c'] in('path','alley') and r['l'].length<60 and r['l'].distance(Point(9166,7697))<9]: RD.remove(r)
@fix(244)
def _():
    for r in RD:
        if r['c'] in('lane','street','rural') and min(math.dist(r['l'].coords[e][:2],(5194,1498)) for e in(0,-1))<7:
            e=0 if math.dist(r['l'].coords[0][:2],(5194,1498))<7 else -1;n=r['l'].length
            if n>60: r['l']=substring(r['l'],42,n) if e==0 else substring(r['l'],0,n-42);_n21['turning street taken back']+=1
@fix(111)
def _():
    k=len(AR);AR[:]=[a for a in AR if not(a['k'] in('green','lawn','park','grass_p') and a['g'].distance(Point(25730,11910))<1 and a['g'].area<9000)];_n21['green cut by the street']+=k-len(AR)
@fix(799)
def _():                                                  # a kitchen garden belongs beside a house, with beds in it; a bare green blob in the wild is nothing
    BT=STRtree([b['g'] for b in BL]);PX=STRtree([Point(p[1],p[2]) for p in PT]);k=len(AR);g=[]
    for a in AR:
        if a['k']=='mossbed' and not any(b['k'] in('water','spring') and b['g'].distance(a['g'])<3 for b in AR if b['g'].distance(a['g'])<4) and not any(l['k']=='brook' and l['l'].distance(a['g'])<3 for l in LN): g.append(a);continue
        if a['k']=='garden' and a['g'].geom_type=='Polygon' and len(a['g'].exterior.coords)>10 and a['g'].area<400 and len(BT.query(a['g'],predicate='dwithin',distance=9))<2:
            q=[PT[int(j)][0] for j in PX.query(a['g'],predicate='intersects')]
            if len(q)>4: continue
            c=a['g'].centroid;t=(c.x*.37+c.y*.21)%3.1
            for u in range(-3,4):
                l=LineString([(c.x+math.cos(t)*u*2.2-math.sin(t)*30,c.y+math.sin(t)*u*2.2+math.cos(t)*30),(c.x+math.cos(t)*u*2.2+math.sin(t)*30,c.y+math.sin(t)*u*2.2-math.cos(t)*30)]).intersection(a['g'].buffer(-1.3))
                if l.geom_type=='LineString' and l.length>4:
                    n=int(l.length/1.5)
                    for i in range(n): p=l.interpolate((i+.5)/n,normalized=True);pt(('cabbage','bush_s','herbs')[(u+3)%3] if 0 else 'veg1' if 0 else 'flowers' if u%3==0 else 'tuft',p.x,p.y,0,.7)
            _n21['gardens planted']+=1
    AR[:]=[a for a in AR if a not in g] if g and 0 else [a for a in AR if not any(a is b for b in g)];_n21['moss beds without a spring']+=len(g)
@fix(1177)
def _():                                                  # slivers of field beside the motorway go back to grass
    k=[]
    for a in AR:
        if a['k'] in('farm','veg','fallow','paddy') and a['g'].area<420:
            q=list(a['g'].minimum_rotated_rectangle.exterior.coords);u=min(math.dist(q[0],q[1]),math.dist(q[1],q[2]))
            if u<8.5 and a['g'].distance(Point(26640,8915))<40: k.append(a)
    for a in k: AR.remove(a);z=a['g'].buffer(3);PT[:]=[p for p in PT if not(p[0]=='hedge' and z.contains(Point(p[1],p[2])))];_n21['slivers of field']+=1
@fix(889)
def _():
    z=Point(15112,10052).buffer(24);f=[a['g'] for a in AR if a['k'] in('fr_apple','farm') and a['g'].distance(Point(15112,10050))<30];T=STRtree(f);PT[:]=[p for p in PT if not(p[0]=='hedge' and z.contains(Point(p[1],p[2])) and p[1]<15112)]
@fix(345)
def _():
    for a in AR:
        if a['k']=='meadow' and a['g'].distance(Point(6345,7362))<2 and a['g'].area<9000:
            q=a['g'].minimum_rotated_rectangle.exterior.coords;t=math.atan2(q[1][1]-q[0][1],q[1][0]-q[0][0]);x0,y0=a['g'].centroid.x,a['g'].centroid.y;R9=random.Random(345)
            for i in range(-3,4):
                for j in(-1,0,1):
                    x,y=x0+math.cos(t)*i*7+math.sin(t)*j*13+R9.uniform(-.8,.8),y0+math.sin(t)*i*7-math.cos(t)*j*13+R9.uniform(-.8,.8)
                    if a['g'].buffer(-4).contains(Point(x,y)) and R9.random()<.85: pt('hive',x,y,t+R9.uniform(-.2,.2))
            _n21['bee garden']+=1
@fix(1091)
def _():
    R9=random.Random(1091)
    for a in AR:
        if a['k']=='shingle' and a['g'].distance(Point(18000,10380))<5:
            b=a['g'].bounds
            for _ in range(240):
                x,y=R9.uniform(b[0],b[2]),R9.uniform(b[1],b[3])
                if a['g'].buffer(-1.5).contains(Point(x,y)): pt('rocks' if R9.random()<.25 else 'stone',x,y,R9.uniform(0,6),R9.uniform(.5,1.5))
@fix(188)
def _(): f=(11812,2699);z=on17(f,cs=('path','trail'));walk17(f,z,w=1.8,seed=3) if 6<math.dist(f,z)<90 else None
@fix(199)
def _():                                                  # the spring that runs backwards: a paved ring to walk round it and a way in
    a=min((a for a in AR if a['k']=='water' and a['g'].area<900),key=lambda a:a['g'].distance(Point(14478,3248)));g=a['g'];ar('gravelc',g.buffer(4.2).difference(g.buffer(.4)));o=g.buffer(3.4).exterior;c=g.centroid
    for i in range(0,8): p=o.interpolate(i/8,normalized=True);pt('bench' if i%2 else 'lantern',p.x,p.y,math.atan2(p.y-c.y,p.x-c.x)+math.pi/2)
    for i in range(5): pt('ripple',c.x,c.y,i,1+i*.3) if 0 else None
    z=on17((c.x,c.y),cs=('street','lane','main','path','alley','steps'));p=nearest_points(g.buffer(2),Point(z))[0]
    if 2<math.dist(z,(p.x,p.y))<60: walk17((p.x,p.y),z,w=2.2)
@fix(203)
def _():                                                  # the deck at the edge of the world and the tea pavilion in the clouds: a railing, seats, something to look through
    for x,y,k in((13685,3067,0),(13795,3185,1)):
        a=min((a for a in AR if a['k'] in('deck','plaza','wood','boardwalk','terrace','sandlot','pier','spot') and 200<a['g'].area<4000),key=lambda a:a['g'].distance(Point(x,y)))
        if a['g'].distance(Point(x,y))>5: _n21['no deck']+=1;continue
        g=a['g'];c=g.centroid;w=[r['l'] for r in RD if r['l'].distance(g)<3];e=g.buffer(-.7).exterior;l=e.difference(unary_union([q.buffer(2.6) for q in w])) if w else e
        for u in getattr(l,'geoms',[l]): LN.append(dict(k='rope' if k==0 else 'fence',l=u))
        if k==0:
            q=g.buffer(-2.6).exterior
            for i in range(14): p=q.interpolate(i/14,normalized=True);t=math.atan2(p.y-c.y,p.x-c.x);pt('telescope' if i%7==3 else 'bench',p.x,p.y,t+math.pi/2)
            pt('board',c.x+4,c.y+3,0)
        else:
            bl(c.x-3,c.y,8,6.5,.2,'hip','#7d5a48','cabin',use='茶亭')
            for i,(u,v) in enumerate(((6,-7),(9,0),(6,7),(-1,-8.5),(-1,8.5),(-11,-4),(-11,5))): pt('tableset',c.x+u,c.y+v,i)
        _n21['decks furnished']+=1
@fix(548)
def _():                                                  # the millers walk to their mills
    M=[p for p in PT if p[0].startswith('windmill')];T=[r for r in RD if r['c'] in('path','trail','track','lane','street','rural','hw','main')];S=STRtree([r['l'] for r in T])
    for m in sorted(M,key=lambda m:m[1]):
        P=Point(m[1],m[2]);d=min((r['l'].distance(P) for r in RD if r['c'] in('path','trail','track','lane','street','rural','hw','main')))
        if d<14 or d>260: continue
        z=on17((m[1],m[2]),cs=('path','trail','track','lane','street','rural','hw','main'));t=math.atan2(z[1]-m[2],z[0]-m[1]);walk17((m[1]+math.cos(t)*6,m[2]+math.sin(t)*6),z,w=1.8,seed=int(m[1])%7);_n21['paths to mills']+=1
@fix(519)
def _():                                                  # 漂布溪 has its water back: from the reed pond past the drying cloth, down the little valley and into the brook of 花见
    c=[(22112,12952),(22109,12966),(22101,12985),(22090,13006),(22080,13030),(22064,13052),(22057,13077),(22040,13098),(22030,13121),(22012,13148),(22003,13180),(21982,13208),(21967,13240),(21945,13264),(21935,13290),(21915,13312),(21911,13328),(21896,13337)]
    for _ in range(3): c=[c[0]]+[v for a,b in zip(c,c[1:]) for v in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]]
    l=LineString(c).simplify(.2);n=60;g=unary_union([substring(l,l.length*i/n,min(l.length,l.length*i/n+l.length/n+.3)).buffer(.9+.5*min(1,i/20)) for i in range(n)]+[blob(22112,12950,8,5.5,seed=519,rot=.4)]).buffer(.6).buffer(-.6)
    nopt(g.buffer(1.6),keep=('reeds','lily','cloth','cloth_w','lantern','stone'));ar('water',g.simplify(.05));LN.append(dict(next(q for q in LN if q['k']=='brook'),l=l));_n21['stream of the dyers']+=1
print('sitefix21 done',dict(_n21))
