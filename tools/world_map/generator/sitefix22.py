
# more single places. exec'd by run19.py after sitefix21.py
_n22=_c16.Counter()
def _ways22(P,R,cs=('street','lane','main','path','trail','rural','ped','alley','track')): return sorted((r for r in RD if r['c'] in cs and not r.get('tn') and r['l'].distance(P)<R),key=lambda r:r['l'].distance(P))
@fix(910)
def _():                                                  # the bare patch in the wheat is the threshing floor of the fields round it
    P=Point(15440,11070);F=unary_union([a['g'] for a in AR if a.get('fd') and a['g'].distance(P)<70]).buffer(.1);g=P.buffer(30).difference(F.buffer(2)).difference(unary_union([r['l'].buffer(r['w']/2+1.2) for r in RD if r['l'].distance(P)<60]));g=max(getattr(g,'geoms',[g]),key=lambda u:u.area).buffer(-2.5).buffer(2.5);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
    nopt(g);ar('yard',g);c=g.representative_point();print('  threshing floor',round(g.area),round(c.x),round(c.y))
    x0,y0,x1,y1=g.bounds;k=0
    for i in range(400):
        q=Point(x0+(x1-x0)*random.Random(i).random(),y0+(y1-y0)*random.Random(i+999).random())
        if k<7 and g.buffer(-2.6).contains(q) and q.distance(c)>4 and all(math.dist(p[1:3],(q.x,q.y))>4.6 for p in PT if p[0]=='hay'): pt('hay',q.x,q.y,k*.9);k+=1
    _n22['threshing floor']+=1
@fix(1109)
def _():                                                  # one path into the salt pans, on the dyke; the other one ran straight through the ponds
    a=next(r for r in RD if r['c']=='trail' and r['l'].distance(Point(10453,11306))<4 and r['l'].distance(Point(10384,11469))<6);RD.remove(a);PT[:]=[p for p in PT if not(p[0]=='zeb6' and math.dist(p[1:3],(10453,11306))<6)];_n22['path through the ponds gone']+=1
@fix(464)
def _():                                                  # the uppermost slipway lay across the path: it goes, the other four stay
    q=[a for a in AR if a['k']=='quay' and 560<a['g'].area<680 and a['g'].distance(Point(3462,10300))<3];AR[:]=[a for a in AR if not any(a is u for u in q)]
    for u in q: nopt(u['g'].buffer(3))
    for i in range(9): pt('tuft',3470+3.1*i%23,10286+4.7*i%19,i*.7)
    _n22['slipway on the path gone']+=len(q)
@fix(859)
def _():                                                  # the track goes on through a gate in the wall and over a small bridge to the trail below
    t=next(r for r in RD if r['n']=='南坡牧场小路');T=min((r for r in RD if r['c']=='trail' and r['l'].length>300),key=lambda r:r['l'].distance(Point(12334,9268)));p=T['l'].interpolate(T['l'].project(Point(12340,9270)))
    c=list(t['l'].coords);e=c[-1] if math.dist(c[-1],(12330,9183))<12 else c[0];l=LineString([e,(12327,9196),(12331,9211),(12336,9226),(12339,9248),(p.x,p.y)]);w=unary_union([a['g'] for a in AR if a['k']=='water' and a['g'].distance(l)<2]+[u['l'].buffer(1.6) for u in LN if u['k']=='brook' and u['l'].distance(l)<2]).buffer(1.6)
    r=rd('trail',l,None,2.6);x=l.intersection(w);r['br']=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>1]
    o=[]
    for u in LN:
        if u['k']=='lowwall' and u['l'].distance(l)<1.5:
            d=u['l'].difference(l.buffer(2.4))
            o+=[dict(u,l=v) for v in getattr(d,'geoms',[d]) if v.length>2]
        else: o.append(u)
    LN[:]=o;W_=[u for u in LN if u['k']=='lowwall'];pt('gatepost',12329.5,9203.5,.2);nopt(l.buffer(2.2),keep=('gatepost',));_n22['track led on through a gate']+=1;print('  bridge',[round(u.length) for u in r['br']])
@fix(724)
def _():                                                  # the brook beside the road runs into the ditch in one line, without the hook
    b=next(l for l in LN if l['k']=='brook' and l['l'].distance(Point(23824.4,6593.9))<2);d=next(l for l in LN if l['k']=='drain' and l['l'].distance(Point(23819,6595))<8)
    c=[p for p in b['l'].coords if not(p[1]>6583 and p[0]>23805)];c=c if math.dist(c[0],(23811,6582))<math.dist(c[-1],(23811,6582)) else c[::-1];s=c[0]
    k=list(d['l'].coords);k=k if math.dist(k[0],(23822,6592))<math.dist(k[-1],(23822,6592)) else k[::-1];j=next(i for i,p in enumerate(k) if math.dist(p,s)>30 and p[1]>6606);e=k[j]
    m=[((1-t)**2*s[0]+2*t*(1-t)*23819.5+t*t*e[0],(1-t)**2*s[1]+2*t*(1-t)*6592+t*t*e[1]) for t in(.2,.4,.6,.8)]
    d['l']=LineString([s,*m,*k[j:]]);b['l']=LineString(c)
    for a in AR:
        if a['k']=='water' and a.get('brook') and a['g'].distance(Point(23822,6592))<3: g=a['g'].difference(box(23804,6583,23835,6610));a['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
    _n22['hook in the brook gone']+=1
@fix(1080)
def _():                                                  # the brook reaches the river
    t=LineString([(5651,10147),(5643,10155),(5637,10161),(5631,10166)])
    for a in AR:
        if a['k']=='water' and a.get('brook') and a['g'].distance(Point(5644,10156))<2: a['g']=a['g'].union(t.buffer(3));_n22['brook led to the river']+=1;break
    nopt(t.buffer(4))
@fix(25)
def _():                                                  # the seats beside the big stone bridge have a way to them
    g=next(a for a in AR if a['k']=='plaza' and a['g'].distance(Point(10619,10147))<4)['g'];r=min((r for r in RD if r['n']=='下坡道'),key=lambda r:r['l'].distance(g));p=Point(10612,10143);q=r['l'].interpolate(r['l'].project(Point(10611,10133)));l=LineString([(q.x,q.y),(10612,10139),(10615,10145)]);rd('path',l,None,2.4);nopt(l.buffer(2),keep=('bench','lamp'));pt('lamp',10613,10151,0);_n22['way to the seats at the bridge']+=1
@fix(128)
def _():                                                  # the brewery has a yard for its jars, open to the street
    P=Point(25492,12070);B=unary_union([b['g'].buffer(1.2) for b in BL if b['g'].distance(P)<45]);U=unary_union([r['l'].buffer(r['w']/2+3.6) for r in RD if r['l'].distance(P)<60 and r['c']!='path']+[a['g'].buffer(3) for a in AR if a['k'] in('moat','jgarden','walk') and a['g'].distance(P)<40])
    g=Polygon([(25481,12050),(25521,12056),(25521,12066),(25508,12066),(25508,12086),(25503.5,12086),(25503.5,12063),(25481,12061)]).difference(B).difference(U).buffer(-.6).buffer(.6);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);nopt(g);ar('gravelc',g);n=0
    for i in range(9):
        q=Point(25484+i*3.6,12055.5+i*.5)
        if g.buffer(-.9).contains(q): pt('jars',q.x,q.y,i*.4);n+=1
    print('  brewery yard',round(g.area),n);_n22['yard of the brewery']+=1
@fix(65)
def _():                                                  # the street does not lie under the viaduct: it is the street west of the station
    for r in RD:
        if r['n']=='高架下': r['n']='站西街';_n22['street renamed']+=1
    for q in W['pois']+W['labels']:
        for k in('n','d'):
            if isinstance(q.get(k),str) and '高架下' in q[k]: q[k]=q[k].replace('高架下','站西街')
    for b in BL:
        for k in('a','n'):
            if isinstance(b.get(k),str) and '高架下' in b[k]: b[k]=b[k].replace('高架下','站西街')
print('sitefix22 done',dict(_n22),flush=True)
@fix(1311)
def _():                                                  # no hedge and no tree stands on a farm track: the hedge keeps beside it
    T=STRtree([r['l'].buffer(r['w']/2+1.7) for r in RD if r['c'] in('track','trail','path') and not r.get('tn')]);n=len(PT)
    PT[:]=[p for p in PT if p[0] not in('hedge','hedgetree','bush','tree','pine','oak','birch','maple','shrub') or not len(T.query(Point(p[1],p[2]),predicate='intersects'))];_n22['trees off tracks']+=n-len(PT);o=[]
    for l in LN:
        if l['k'] not in('hedge','hedgerow'): o.append(l);continue
        i=[int(j) for j in T.query(l['l'],predicate='intersects')]
        if not i: o.append(l);continue
        d=l['l'].difference(unary_union([T.geometries[j] for j in i]))
        if d.length<l['l'].length-.5: _n22['hedge cut back from a track']+=1
        o+=[dict(l,l=u) for u in getattr(d,'geoms',[d]) if u.length>2.5]
    LN[:]=o
print('sitefix22 more',dict(_n22),flush=True)
@fix(280)
def _():                                                  # the lake walk goes ashore by the landing of the hut and round the end of the rocks, not over the edge of the fall
    r=next(r for r in RD if r['c']=='path' and 60<r['l'].length<95 and r['l'].distance(Point(5808,5538))<9)
    r['l']=LineString([(5778,5541),(5784,5550),(5791,5561),(5797,5574),(5810,5583),(5828,5582),(5842,5577)]);r['br']=[];r['tn']=[];nopt(r['l'].buffer(1.8));_n22['walk round the fall']+=1
@fix(468)
def _():                                                  # a way for the tractor into the round field, through a gap in the hedge
    P=Point(3300,10735);R=min((r for r in RD if r['c'] in('rural','main','street','lane','track') and not r.get('tn')),key=lambda r:r['l'].distance(P));q=R['l'].interpolate(R['l'].project(P));F=unary_union([a['g'] for a in AR if a.get('fd') and a['g'].distance(Point(3355,10720))<60]);e=nearest_points(F,q)[0]
    l=LineString([(q.x,q.y),((q.x+e.x)/2,(q.y+e.y)/2+3),(e.x,e.y)]);x=unary_union([b['g'] for b in BL if b['g'].distance(l)<3]+[a['g'] for a in AR if a['k'] in('water','canalw') and a['g'].distance(l)<3])
    if l.length<120 and not x.intersects(l.buffer(1.5)): rd('track',l,None,2.6);nopt(l.buffer(3.4));_n22['track into the round field']+=1
    print('  round field',round(l.length))
@fix(498)
def _():                                                  # the drying ground of a small village: fewer racks, in no strict grid
    P=Point(4192,11580);R9=random.Random(498);k=[p for p in PT if p[0]=='rack' and math.dist(p[1:3],(P.x,P.y))<42];z=set(id(p) for p in R9.sample(k,len(k)//3)) if len(k)>12 else set();n=[]
    for p in PT:
        if id(p) in z: _n22['racks fewer']+=1;continue
        if any(p is u for u in k): p=(p[0],p[1]+R9.uniform(-1.4,1.4),p[2]+R9.uniform(-1.4,1.4),p[3]+R9.uniform(-.16,.16),*p[4:])
        n.append(p)
    PT[:]=n
print('sitefix22 last',dict(_n22),flush=True)
@fix(642)
def _():                                                  # the path over the brook ends at a small clearing with a seat, not in the grass
    P=Point(8594,4094);r=min((r for r in RD if r['c'] in('trail','path') and 20<r['l'].length<400),key=lambda r:min(P.distance(Point(r['l'].coords[0])),P.distance(Point(r['l'].coords[-1]))));e=min((r['l'].coords[0],r['l'].coords[-1]),key=lambda c:P.distance(Point(c)))
    if P.distance(Point(e))<25 and not any(a['k'] in('gravelc','plaza') and a['g'].distance(Point(e))<4 for a in AR):
        g=blob(e[0],e[1]-3,4.6,4,seed=642);nopt(g);ar('gravelc',g);pt('bench',e[0]-2,e[1]-5,.3);pt('signpost',e[0]+2.6,e[1]-1.5,.2);_n22['clearing with a seat']+=1
print('sitefix22 end',dict(_n22),flush=True)
@fix(11822)
def _():                                                  # one way into the farmyard, not a second one looping between the houses
    k=[r for r in RD if r['c']=='alley' and r['l'].length<110 and r['l'].distance(Point(26371,11827))<3 and min(Point(c).distance(Point(26359,11865)) for c in(r['l'].coords[0],r['l'].coords[-1]))<4]
    for r in k: RD.remove(r);_n22['loop through a farmyard gone']+=1
print('sitefix22 fin',dict(_n22),flush=True)
