# single places from the middle part of the checking list. exec'd in joints.py after sitefix16.py
if 'LAND' not in globals(): from wl import LAND
_n17=_c16.Counter()
def walk17(p,q,c='path',w=2.2,wig=.07,n=None,seed=1,step=16):   # a footpath that bends round houses, fields and trees on its way
    import heapq
    bx=box(min(p[0],q[0])-90,min(p[1],q[1])-90,max(p[0],q[0])+90,max(p[1],q[1])+90);O=unary_union([b['g'].buffer(2.6) for b in BL if b['g'].intersects(bx)]+[a['g'].buffer(1.5) for a in AR if a['k'] in('water','canalw','moat','farm','paddy','paddyg','paddyw','schoolyard','garden','quarry') and a['g'].intersects(bx)]+[r['l'].buffer(5) for r in W['rails'] if r['l'].intersects(bx)])
    s=5.;R=random.Random(seed);f=lambda i,j:(p[0]+i*s,p[1]+j*s);n0=round((q[0]-p[0])/s),round((q[1]-p[1])/s);shapely.prepare(O);C={};D={(0,0):0};PV={};H=[(0,(0,0))];ok=0
    def cost(k):
        if k not in C:
            u=f(*k);C[k]=1e9 if not bx.contains(Point(u)) or (O.contains(Point(u)) and math.dist(u,p)>9 and math.dist(u,q)>9) else 1+.9*math.sin(u[0]/23+seed)*math.sin(u[1]/19)
        return C[k]
    while H:
        d,k=heapq.heappop(H)
        if k==n0: ok=1;break
        if d>D[k]: continue
        for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,1),(1,2),(-2,1),(-1,2),(2,-1),(1,-2),(-2,-1),(-1,-2)):
            m=(k[0]+a,k[1]+b);c_=cost(m)
            if c_>1e8: continue
            e=d+math.hypot(a,b)*max(.25,c_)
            if e<D.get(m,1e18): D[m]=e;PV[m]=k;heapq.heappush(H,(e,m))
    if not ok: print('  no way',p,q);return
    P=[n0]
    while P[-1]!=(0,0): P.append(PV[P[-1]])
    l=LineString([p]+[f(*k) for k in P[::-1]][1:-1]+[q]).simplify(1.6);c=list(l.coords)
    for _ in range(3): c=[c[0]]+[v for a,b in zip(c,c[1:]) for v in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]]
    l=LineString(c).simplify(.25);rd(c_9(c) if 0 else 'path' if w<3 else 'lane',list(l.coords),n=n,w=w);nopt(l.buffer(w/2+.8),keep=('lamp','grate'));_n17['paths']+=1;return l
def on17(p,n=None,cs=('path','trail','street','lane','main','hw','rural','track','steps','alley')):
    r=min((r for r in RD if r['c'] in cs and not r.get('hwy') and (n is None or r['n']==n)),key=lambda r:r['l'].distance(Point(p)));z=r['l'].interpolate(r['l'].project(Point(p)));return(z.x,z.y)
@fix(184)
def _(): walk17(on17((11576,2800)),(11592,2764),w=2.2)          # from the cable car to the foot of the ski slope
@fix(194)
def _():                                                  # the last house of the star map steps has a lookout, not just a round end
    ar('deck',Polygon([(14473,2899),(14481,2892),(14489,2900),(14482,2908)]));pt('bench',14482,2899,.75);pt('spyglass' if 0 else 'lamp',14487,2900,0)
@fix(201)
def _():
    q=on17((14583,3165),cs=('trail',));rd('steps',[(14567.6,3163),(14574,3163.6),q],w=2.4)
@fix(216)
def _():                                                  # the square of the two moons has two wells, one round and one crescent
    PT[:]=[p for p in PT if not(p[0]=='well' and math.dist(p[1:3],(14108,7685))<14)]
    for s_ in(-1,1):
        x,y=14108+s_*19,7685+13;ar('court',Point(x,y).buffer(8.5) if s_<0 else Point(x,y).buffer(8.5).difference(Point(x+4.5,y-3).buffer(6.8)));pt('well',x-(0 if s_<0 else 4.6),y+(0 if s_<0 else 3),0,1.25)
        for t in(1.1,2.2,4.2): pt('bench',x+11*math.cos(t),y+11*math.sin(t),t+1.57)
@fix(225)
def _(): walk17((14272,8229),on17((14272,8262),cs=('path','trail','lane','rural','track')),w=2.4)
@fix(233)
def _():                                                  # no snowfield in the middle of the green: the glass huts stand on a meadow
    a=min((a for a in AR if a['k'] in('saltcrust','snowlot','ice','piste','saltflat','raked','cloud','sandlot','gravelc','shingle') and 900<a['g'].area<20000),key=lambda a:a['g'].distance(Point(9999,900)));assert a['g'].distance(Point(9999,900))<25;a['k']='longgrass';c=a['g'];R=random.Random(9);k=0
    while k<34:
        x,y=R.uniform(*c.bounds[::2]),R.uniform(*c.bounds[1::2])
        if c.buffer(-2).contains(Point(x,y)) and not any(b['g'].distance(Point(x,y))<3 for b in BL if b['g'].distance(c)<5): pt(('blooms','greens','stone')[k%3 if k%5 else 2],x,y,R.uniform(0,6),R.uniform(.6,1));k+=1
@fix(241)
def _():                                                  # nets are hung as the fishermen found room, some rolled up, some down for mending
    R=random.Random(241);k=0;o=[]
    for p in PT:
        if p[0]=='net' and math.dist(p[1:3],(5125,1140))<45:
            k+=1
            if k in(3,7): o.append(('crate',p[1]+1,p[2],.4,1));o.append(('basket',p[1]-1.2,p[2]+.8,0,1));continue
            o.append(('net',p[1]+R.uniform(-1.6,1.6),p[2]+R.uniform(-1.2,1.2),(p[3] if len(p)>3 else 0)+R.uniform(-.35,.35),R.uniform(.62,1.08)))
        else: o.append(p)
    PT[:]=o
@fix(249)
def _():                                                  # the walled yard is the old customs yard of the woodcutters: timber, a saw horse, a cart, and a way to the street
    for x,y,a in((1812,2782,.8),(1816,2777,.8),(1838,2776,2.36),(1843,2781,2.36)): pt('logs',x,y,a)
    pt('sawhorse',1824,2800,.4);pt('cart',1841,2795,1.2);pt('barrel',1819,2796,0);W['pois'].append(dict(i='spot',n='老伐木场院',x=1830,y=2788,d='砍下来的树先在这里晾一个冬天，再送去镇上。',lv=1,set=1))
@fix(264)
def _(): W['pois'].append(dict(i='spot',n='桥头草地球场',x=7615,y=5010,d='两个石头门柱，礼拜天下午村里人在这里踢球。',lv=1,set=1))
@fix(330)
def _(): walk17((15231,7031),on17((15246,7012)),w=3.2)
@fix(372)
def _():                                                  # the village by the sea has a path to its beach
    L=LAND.boundary;S=Point(18560,7230);z=L.interpolate(L.project(S)) if L.geom_type=='LineString' else min((g.interpolate(g.project(S)) for g in L.geoms),key=lambda q:q.distance(S));d=z.distance(S);print('  sea',round(z.x),round(z.y),round(d))
    q=(z.x+(S.x-z.x)/d*9,z.y+(S.y-z.y)/d*9);l=walk17(on17(q,cs=('street','lane','rural')),q,w=2.4)
    if l: pt('bench',q[0]+2,q[1]+1,0)
@fix(375)
def _():                                                  # the famous flower slope can be walked: a winding path past the spring, with two resting places
    a=on17((18210,7355),cs=('path','lane','rural','street','hw','trail'));l=walk17(a,(18214,7318),w=2.,seed=4);print('  from',[round(v) for v in a])
    if l:
        for t in(.45,.8):
            p=l.interpolate(t,normalized=True);ar('gravelc',p.buffer(4));pt('bench',p.x+2,p.y,1.2);nopt(p.buffer(4),keep=('bench',))
@fix(379)
def _():                                                  # the saw mill draws its water from the river: a race, a wheel, and the tail race back
    t=next(l for l in LN if l['k']=='brook');RV=[u for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in getattr(g,'geoms',[g])];b=min((b for b in BL if b.get('n')=='水力锯木厂'),key=lambda b:0);c=b['g'].centroid;rv=min(RV,key=lambda g:g.distance(c));n=c.x,c.y
    from shapely.ops import nearest_points as _np
    a=_np(rv,Point(c.x-40,c.y-60))[0];e=_np(rv,Point(c.x+36,c.y+62))[0];x1,y1=b['g'].bounds[2]+2.6,c.y
    l=LineString([(a.x+2,a.y-2),(a.x-5,a.y+9),(x1+3,y1-20),(x1,y1-6),(x1,y1+8),(x1+7,y1+24),(e.x-6,e.y-3),(e.x+3,e.y+1)]);c_=list(l.coords)
    for _ in range(3): c_=[c_[0]]+[v for p,q in zip(c_,c_[1:]) for v in((p[0]*.75+q[0]*.25,p[1]*.75+q[1]*.25),(p[0]*.25+q[0]*.75,p[1]*.25+q[1]*.75))]+[c_[-1]]
    l=LineString(c_).simplify(.2);h=[q for q in BL if q is not b and q['g'].distance(l)<2];print('  race',round(l.length),len(h));BL[:]=[q for q in BL if not any(q is k for k in h)] if len(h)<3 else BL
    v=dict(t,l=l);v.pop('n',None);v['w']=2.4;LN.append(v);nopt(l.buffer(2.6));pt('waterwheel',x1,y1+1,0)
print('sitefix17 done',dict(_n17))
exec(open('/tmp/h/sitefix18.py').read())
