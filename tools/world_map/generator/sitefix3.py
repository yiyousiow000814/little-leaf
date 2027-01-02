# third round of single places from the checking list. exec'd at the end of sitefix2.py
def gone(k,x,y,d=3):                                     # take away everything of the kinds k that touches a point
    P=Point(x,y);AR[:]=[a for a in AR if not(a['k'] in k and a['g'].distance(P)<d)]
def nearest(g,cl): return min((r for r in RD if r['c'] in cl and not r.get('tn')),key=lambda r:r['l'].distance(g))
# ------------------------------------------------ 小叶镇: a square before the town hall
@fix(5)
def _():
    g=Polygon([(8841,6842),(8868,6842),(8880,6853),(8880,6858),(8841,6858)]);g=g.difference(unary_union([b['g'].buffer(.6) for b in BL if b['g'].distance(g)<3]));g=max(poly(g),key=lambda u:u.area);nopt(g.buffer(1));ar('plaza',g,pri=1.7);q=Point(8876,6864);rd('path',[(8874,6866),(8872,6855)],None,3.4)
    pt('fountain',8852,6850);[pt('bench',x,y,a) for x,y,a in((8846,6845,0),(8858,6845,0),(8846,6855.5,3.14),(8860,6855.5,3.14))];[pt('flag',8866+i*3,6851) for i in range(3)];[pt('lamp',x,6843) for x in(8843,8868)]
@fix(8)
def _():                                                  # the two street ends are joined by a walk along the pond
    w=area('water',8095,6745)['g'];e=w.buffer(6).exterior;A=Point(8101,6692);B=Point(8153,6738);s,t=sorted((e.project(A),e.project(B)));u=substring(e,s,t);v=LineString(list(substring(e,t,e.length).coords)+list(substring(e,0,s).coords)[1:]);l=min((u,v),key=lambda u:u.length);c=list(l.simplify(.4).coords);c=c if Point(c[0]).distance(A)<Point(c[-1]).distance(A) else c[::-1]
    rd('path',[(A.x,A.y)]+c+[(B.x,B.y)],'林中湖边小径',3.2);[pt('bench',*w.buffer(9).exterior.interpolate(w.buffer(9).exterior.project(l.interpolate(f,normalized=True))).coords[0],0) for f in(.25,.5,.75)]
@fix(12)
def _():                                                  # stalls instead of a football pitch
    g=area('sandlot',8860,7792);g['k']='plaza';g=g['g'];gone(('turf','run','pitch'),8860,7794);nopt(g,('lamp',));C=['st_fruit','st_veg','st_bread','st_fish','st_cloth','st_bloom','st_sweet','st_pickle','st_junk','st_hot','st_lamp','st_spice']
    c=g.centroid;L=g.minimum_rotated_rectangle;q=list(L.exterior.coords);a=max((math.dist(q[i],q[i+1]),math.atan2(q[i+1][1]-q[i][1],q[i+1][0]-q[i][0])) for i in range(4))[1];a=a if abs(a)<1.6 else a-math.pi;n=0
    for row,v in enumerate((-19,-7,7,19)):
        for i,u in enumerate(np.arange(-34,35,7.4+.5*row)):
            if abs(u)<4 or R2.random()<.12: continue
            x=c.x+math.cos(a)*u-math.sin(a)*v+R2.uniform(-.5,.5);y=c.y+math.sin(a)*u+math.cos(a)*v+R2.uniform(-.4,.4)
            if g.buffer(-3.5).contains(Point(x,y)): pt(C[(n*5+row)%12],x,y,a+(0 if row%2 else math.pi)+R2.uniform(-.06,.06));n+=1
    pt('well',c.x,c.y,0,1.2);[pt('round',c.x+math.cos(a)*u-math.sin(a)*v,c.y+math.sin(a)*u+math.cos(a)*v,0,.9) for u in(-39,39) for v in(-22,0,22)];[pt('table',c.x+math.cos(a)*u,c.y+math.sin(a)*u) for u in(-9,9,14)];W['pois'][:]=[p for p in W['pois'] if not(p['n'] in('摊位的记号','收起来的摊架') and math.dist((p['x'],p['y']),(8860,7792))<70)];W['labels'][:]=[p for p in W['labels'] if not any(str(v) in('摊位的记号','收起来的摊架') for v in(p.values() if isinstance(p,dict) else p))];rd('ped',[(8869,7753),(8866,7764)],None,5.);print('  market stalls',n)
@fix(14)
def _():                                                  # no swamp at the back door
    B=unary_union([b['g'] for b in BL if b['g'].distance(Point(8900,7690))<110]).buffer(17);n0=len(PT);PT[:]=[p for p in PT if not(p[0] in('reeds','reed','bayg','lily') and math.dist(p[1:3],(8900,7690))<120 and B.contains(Point(p[1],p[2])))]
    for a in AR:
        if a['k'] in('marsh','pool','reedbed','bog') and a['g'].distance(Point(8900,7690))<90:
            g=a['g'].difference(B);a['g']=max(poly(g),key=lambda u:u.area) if poly(g) else Point(-900,-900).buffer(.5)
    print('  reeds gone from the back gardens',n0-len(PT))
# ------------------------------------------------ 枫林城
@fix(53)
def _():
    A=[r for r in RD if r['n']=='枫川东岸'];B=[r for r in RD if r['n']=='枫川西岸'];mx=lambda L:sum(r['l'].centroid.x for r in L)/len(L)
    if mx(A)<mx(B):
        for r in A: r['n']='枫川西岸'
        for r in B: r['n']='枫川东岸'
@fix(78)
def _():
    g=area('run',25185,6714)['g'];n=[b for b in BL if b['g'].intersects(g.buffer(1))]
    for b in n:
        if b['k']!='school': BL.remove(b)
    b=near(25160,6715,'school');P=[p for p in b['parts'] if Polygon([(p[0]+(u*math.cos(p[4])*p[2]-v*math.sin(p[4])*p[3])/2,p[1]+(u*math.sin(p[4])*p[2]+v*math.cos(p[4])*p[3])/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]).intersection(g).area<.3*p[2]*p[3]];print('  school parts',len(b['parts']),'->',len(P))
    if P and len(P)<len(b['parts']): b['parts']=P;b['g']=unary_union([Polygon([(p[0]+(u*math.cos(p[4])*p[2]-v*math.sin(p[4])*p[3])/2,p[1]+(u*math.sin(p[4])*p[2]+v*math.cos(p[4])*p[3])/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]).buffer(.05) for p in P]);b['g']=b['g'] if b['g'].geom_type=='Polygon' else b['g'].convex_hull
@fix(81)
def _():
    g=area('yard',25300,7175)['g'];joinup(g,('rural',),'lane',7.,None,60,prefer=(25380,7160))
# ------------------------------------------------ 星川
@fix(94)
def _():                                                  # the aquarium opens to the promenade
    r=road('海滨步道',(24934,10150));b=near(24950,10150);x0,y0,x1,y1=b['g'].bounds;q=r['l'].interpolate(r['l'].project(Point(x0,y0)));g=box(24940,y0-30,24984,y0-1);g=g.difference(unary_union([u['g'].buffer(1) for u in BL if u['g'].distance(g)<3]));g=max(poly(g),key=lambda u:u.area);nopt(g);ar('plaza',g,pri=1.9);e=g.exterior.interpolate(g.exterior.project(Point(24934,y0-15)));rd('ped',[(24934,y0-15),(e.x+1,e.y)],None,8.)
    c=g.centroid;pt('fountain',c.x,c.y,0,1.1);bl(c.x-12,c.y-8,6,4,0,'flat','#e4ecee','booth',None,'水族馆售票亭');[pt('ginkgo',c.x+u,c.y+v,0,.7) for u in(-14,14) for v in(-9,9)];[pt('bench',c.x+u,c.y+9,3.14) for u in(-6,6)]
@fix(96)
def _():
    pt('booth',24931,10441,0);r=road('海滨大道',(25000,10470));q=Point(24971,10470);l=None
    for y in range(10440,10540,4):
        l=LineString([(25000,y),(24969,y)])
        if freeway(l,1.6): rd('ped',l,None,3.2);break
@fix(103)
def _(): ar('water',blob(25412,11272,6.5,9,7,amp=.2),pri=.5);[pt('rocks',25412+7*math.cos(t),11272+9.5*math.sin(t),t,.8) for t in(.2,1.3,2.6,4.3,5.4)];[pt('reeds',25412+6*math.cos(t),11272+8*math.sin(t)) for t in(.8,2,3.6,5)];poi('drop','星尾泉','星川南边小溪的源头。水是从石缝里冒出来的，冬天会起一层薄雾。',2) if 0 else poi('drop','星尾泉',25412,11272,'小溪的源头。水从石缝里冒出来，冬天早上会起一层薄雾。',3)
@fix(104)
def _():                                                  # half of the road is closed, the other half goes on
    r=nearest(Point(26065,10602),('rural','hw','lane'));s=r['l'].project(Point(26065,10602));w=r['w']/2
    for i,d in enumerate(np.arange(-24,24.1,4)):
        q=r['l'].interpolate(s+d);t=dirat(r['l'],s+d);o=.2 if abs(d)<20 else w*.55;pt('cone',q.x-math.sin(t)*o,q.y+math.cos(t)*o,0)
    for d in(-27,27):
        q=r['l'].interpolate(s+d);t=dirat(r['l'],s+d);pt('sawhorse',q.x-math.sin(t)*w*.5,q.y+math.cos(t)*w*.5,t+1.57);pt('psign',q.x+math.sin(t)*(w+1.4)*(1 if d>0 else 1),q.y-math.cos(t)*(w+1.4),t)
@fix(63)
def _():                                                  # a walk by the river, with ways down from the street
    riv=min((u for g in C9['RIVS'] for u in poly(g)),key=lambda u:u.distance(Point(25200,10830)));e=riv.buffer(7).exterior.intersection(box(25010,10740,25560,10990));e=[u for u in getattr(e,'geoms',[e]) if u.length>60];s=road('河端街',(25200,10690))['l'];l=max((u for u in e if s.distance(u.centroid)<220),key=lambda u:u.length-3*s.distance(u.centroid));l=LineString(shapely.ops.linemerge(l).coords) if l.geom_type!='LineString' else l;l=l.simplify(.8)
    bad=unary_union([b['g'].buffer(3) for b in BL if b['g'].distance(l)<8]);x=l.difference(bad);l=max(getattr(x,'geoms',[x]),key=lambda u:u.length);rd('path',l,'河端步道',3.4);n=0
    for f in np.linspace(.04,.96,6):
        p=l.interpolate(f,normalized=True);best=None
        for d in np.arange(-34,35,2):
            q=s.interpolate(s.project(p)+d);u=LineString([q,p])
            if u.length<170 and freeway(u,1.7) and (best is None or u.length<best.length): best=u
        if best is not None: rd('path',best,None,3.);n+=1
    for i,f in enumerate(np.linspace(.08,.92,9)):
        p=l.interpolate(f,normalized=True);t=dirat(l,l.length*f);k=1 if Point(p.x-math.sin(t)*3,p.y+math.cos(t)*3).distance(riv)>7 else -1;pt('bench' if i%2 else 'ginkgo',p.x-math.sin(t)*3.2*k,p.y+math.cos(t)*3.2*k,t+(0 if k>0 else math.pi),.8 if i%2==0 else 1)
    print('  river walk',round(l.length),'ways down',n)
print('sitefix3',len(_fx),flush=True)
exec(open('/tmp/h/sitefix4.py').read(),dict(globals()))
