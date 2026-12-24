# single places from the checking list, put right one by one; then every park, garden, shrine and tower gets ways, a gate and seats. exec'd in joints.py before stationyard.py -> sitefix.json
import random as _r3,traceback as _tb3
_fx=[];_nb3=collections.Counter()
def _rt(c): return next(r for r in RD if r['c']==c and not r.get('br') and not r.get('tn'))
def rd(c,p,n=None,w=None,**k):
    r={**_rt(c),'l':p if hasattr(p,'coords') else LineString(p),'n':n,'br':[],'tn':[],'bt':[],'ov':[],'oa':[],'un':[]};[r.pop(q,None) for q in('_x','pr','st','bus','trk','town','sw','fl','bay','isl','fp')]
    if w: r['w']=w
    r.update(k);RD.append(r);return r
def ar(k,g,**q): g=g if hasattr(g,'area') else Polygon(g);d=dict(k=k,g=g,**q);AR.append(d);return d
def bl(x,y,w,d,a=0,roof='gable',col='#565b60',k='house',n=None,use=None):
    c,s=math.cos(a),math.sin(a);g=Polygon([(x+u*w/2*c-v*d/2*s,y+u*w/2*s+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]);b=dict(parts=[(x,y,w,d,a,roof,col)],k=k,n=n,a=None,h=1,use=use,g=g);BL.append(b);return b
def pt(k,x,y,a=0,s=1.): PT.append((k,x,y,a,s))
def poi(i,n,x,y,d,lv=1): W['pois'].append(dict(i=i,n=n,x=x,y=y,d=d,lv=lv,set=1))
def road(n,near=None,c=None): q=[r for r in RD if (n is None or r['n']==n) and (c is None or r['c']==c)];return min(q,key=lambda r:r['l'].distance(Point(near))) if near else q[0]
def nobld(x,y,r=1.5): P=Point(x,y);BL[:]=[b for b in BL if b['g'].distance(P)>r]
def noar(ks,x,y,r=.5): P=Point(x,y);AR[:]=[a for a in AR if a['k'] not in ks or a['g'].distance(P)>r]
def nopt(g,keep=()): global_=[p for p in PT if not g.contains(Point(p[1],p[2])) or p[0] in keep];PT[:]=global_
def blob(x,y,a,b,seed=1,n=26,rot=0,amp=.13):
    R=_r3.Random(seed);f=[(R.uniform(-1,1)*amp/(i+1),R.uniform(0,6.28)) for i in range(4)];o=[]
    for i in range(n): t=2*math.pi*i/n;r=1+sum(q*math.sin((j+1)*t+p) for j,(q,p) in enumerate(f));u,v=a*r*math.cos(t),b*r*math.sin(t);o.append((x+u*math.cos(rot)-v*math.sin(rot),y+u*math.sin(rot)+v*math.cos(rot)))
    return Polygon(o).buffer(2).buffer(-2)
def fix(no):
    def f(fn):
        try: fn();_fx.append(no)
        except Exception: print('sitefix',no,'failed',_tb3.format_exc()[-400:],flush=True)
    return f
# ------------------------------------------------ 小叶镇
@fix(18)
def _():
    p=road('野花小路',(9336,6091));l=p['l'];rev=math.dist(l.coords[0],(9336,6091))>math.dist(l.coords[-1],(9336,6091));l=LineString(list(l.coords)[::-1]) if rev else l;l=substring(l,46,l.length);r=min((q for q in RD if q['c']=='rural'),key=lambda q:q['l'].distance(Point(9400,6050)));s=r['l'].project(Point(9405,6048));q=r['l'].interpolate(s);a=l.coords[0];p['l']=LineString([(q.x,q.y),((q.x+a[0])/2,(q.y+a[1])/2-6),*l.coords]);p['br']=[]
@fix(7)
def _():
    g=next(a for a in AR if a['k']=='cemetery' and a['g'].distance(Point(8525,7472))<5)['g'];rd('path',[(8524.5,7419),(8524.5,7453)]);ar('pkwalk',LineString([(8524.5,7452),(8524.5,7490)]).buffer(1.5,cap_style=2).intersection(g.buffer(1)),pri=3.2);ar('pkwalk',LineString([(8482,7472),(8568,7472)]).buffer(1.2,cap_style=2).intersection(g.buffer(-3)),pri=3.2);pt('gate_b',8524.5,7452);pt('bench',8534,7470);pt('taps',8515,7469)
# ------------------------------------------------ 旧城
@fix(24)
def _():
    p=road('一百零八级');e=p['l'].coords[-1];riv=max((u for g in C9['RIVS'] for u in poly(g)),key=lambda u:u.area);q=shapely.shortest_line(Point(e),riv).coords[1];d=math.dist(e,q);ux,uy=(q[0]-e[0])/d,(q[1]-e[1])/d
    p['l']=LineString(list(p['l'].coords)+[(e[0]+ux*d*.5+uy*4,e[1]+uy*d*.5-ux*4),(q[0]-ux*5,q[1]-uy*5)]);a=math.atan2(uy,ux);ar('quay',box(-7,-9,1.5,9) if 0 else shapely.affinity.translate(shapely.affinity.rotate(box(-7,-9,1.5,9),a,origin=(0,0),use_radians=True),q[0],q[1]));pt('bench',q[0]-ux*5+uy*6,q[1]-uy*5-ux*6,a);pt('lifering',q[0]-ux*1-uy*7,q[1]-uy*1+ux*7);pt('rowboat',q[0]+ux*4,q[1]+uy*4,a+1.57);poi('eye','洗脚阶',q[0]-ux*3,q[1]-uy*3,'一百零八级走到底就是河。走完的人都坐在这里洗脚，石头被坐出了一排浅浅的窝。',2)
# ------------------------------------------------ 雪山村庄
@fix(47)
def _():
    nobld(11436,3464);nobld(11444,3466);noar(('snowlot','garden','court'),11443,3466,6)
    for i,(x,y) in enumerate(((11432,3460),(11439,3468),(11446,3462),(11437,3456),(11449,3469))): pt('pine',x,y,0,.8+.07*i)
@fix(185)
def _():
    r=road('观星步道',(11640,2625));P=next(a['g'] for a in AR if a['k']=='piste' and a['g'].distance(Point(11630,2610))<2);x=r['l'].intersection(P.buffer(4));x=max(getattr(x,'geoms',[x]),key=lambda u:u.length)
    if x.length<200: r['br']=[b for b in r.get('br') or [] if not b.intersects(x.buffer(2))]+[x]
# ------------------------------------------------ 枫林城
@fix(52)
def _():
    r=road('锦街',(24720,6400));e=road('枫川东岸',(24720,6460));l=r['l'];s=l.project(Point(24720,6496));r['l']=substring(l,s,l.length);r['br']=[b for b in r.get('br') or [] if b.distance(r['l'])<1]
    P=Point(r['l'].coords[0]);t=min((q for q in RD if q is not r and q['c'] in('street','main')),key=lambda q:q['l'].distance(P));q=t['l'].interpolate(t['l'].project(P));r['l']=LineString([(q.x,q.y)]+list(r['l'].coords)) if q.distance(P)>.3 else r['l']
@fix(54)
def _():
    r=road('锦街',(24720,6800));c=[p for p in r['l'].coords if not 6688<p[1]<6716];r['l']=LineString(c)
@fix(68)
def _():
    R=_r3.Random(68);in_=box(24425,6262,24535,6478)                       # inside the wall stays an open court
    for y in np.arange(6212,6476,15):
        for x in(24378,24393,24408,24551): pt('jpine',x+R.uniform(-1.5,1.5),y+R.uniform(-2,2),0,R.uniform(.8,1.15))
    for x in np.arange(24426,24536,16): [pt('jpine',x+R.uniform(-2,2),y,0,R.uniform(.8,1.1)) for y in(6212,6228)]
    for y0,y1 in((6205,6484),): ar('pkwalk',LineString([(24480,6484),(24480,6380)]).buffer(4.5,cap_style=2),pri=2.4)
    ar('pkwalk',Polygon([(24413,6238),(24547,6238),(24547,6476),(24413,6476)]).exterior.buffer(2.2,join_style=2),pri=2.4);ar('pkwalk',box(24364,6348,24415,6352.5),pri=2.4)
    for x,y,w,d,u in((24386,6236,18,8,'从前放轿子的屋子'),(24386,6440,20,8,'卖票和借伞的屋子'),(24386,6300,8,22,'放节日灯笼的库房'),(24386,6392,8,18,'修瓦的人在这里存瓦'),(24572,6212,18,8,'看守人的屋子，茶壶一直是热的')): bl(x,y,w,d,0,'hip','#565b60','temple',None,u);nopt(box(x-w/2-2,y-d/2-2,x+w/2+2,y+d/2+2))
    pt('gate_b',24366,6350,1.57);[pt('lantern',24480+s*6,y) for s in(-1,1) for y in range(6390,6476,12)]
@fix(300)
def _():
    P=Point(25130,6436);t=min((r for r in RD if r['c'] in('street','lane','main') and r['l'].distance(P)>20),key=lambda r:r['l'].distance(Point(25130,6490)));q=t['l'].interpolate(t['l'].project(Point(25130,6500)));l=LineString([(25130,6452),(q.x,q.y)])
    if not any(b['g'].intersects(l.buffer(1)) for b in BL): rd('ped',l,'白川参道',3.6)
    pt('torii',25130,6460,0);R=_r3.Random(300)
    for i in range(14): a=2*math.pi*i/14;x,y=25130+R.uniform(20,24)*math.cos(a)*1.02,6440+R.uniform(21,27)*math.sin(a); (abs(x-25130)>5 or y<6440) and pt(('cypress' if 0 else 'jpine') if i%3 else 'redmaple',x,y,0,R.uniform(.8,1.1))
    [pt('lantern',25130+s*4,y) for s in(-1,1) for y in(6450,6458)]
# ------------------------------------------------ 星川
@fix(101)
def _():
    noar(('turf',),25180,11190,1) if 0 else None;AR[:]=[a for a in AR if not(a['k']=='turf' and a['g'].area>5000 and a['g'].distance(Point(25220,11150))<5)];g=Polygon([(25176,11116),(25266,11116),(25266,11150)]+[(25176+78*math.cos(t),11118+78*math.sin(t)) for t in np.linspace(.35,1.57,14)]).buffer(0);ar('grass_p',g,pri=.9)
    for a in AR:
        if a['k']=='park' and a['g'].distance(Point(25247,11176))<2 and a['g'].area<1500: a['g']=shapely.affinity.translate(a['g'],26,6)
    for i,p in enumerate(PT):
        if box(25231,11155,25263,11197).contains(Point(p[1],p[2])): PT[i]=(p[0],p[1]+26,p[2]+6,*p[3:])
    for r in RD:
        if r['c']=='path' and r['l'].length<30 and r['l'].distance(Point(25232,11150))<3: r['c']='gone3'
    RD[:]=[r for r in RD if r['c']!='gone3'];rd('path',[(25274,11113),(25274,11163)])
# ------------------------------------------------ 白鹤城
@fix(106)
def _():
    a=min((a for a in AR if a['k']=='water'),key=lambda a:a['g'].distance(Point(25194,11646)));a['g']=blob(25196,11648,36,21,5,rot=.25,amp=.28);t=[b for b in AR if b is not a and 5000<b['g'].area<20000 and b['g'].contains(Point(25160,11600)) or b['k'] in('garden','jgarden','park','mossbed','lawn') and b['g'].area>5000 and b['g'].contains(a['g'].centroid)]
    nopt(box(25140,11595,25250,11705),('pine',));P=blob(25197,11648,58,43,9,rot=.1,amp=.12)
    if t:
        for b in t: b['g']=P
    else: ar('jgarden',P,pri=.8)
    b=min(BL,key=lambda b:b['g'].distance(Point(25228,11680)));L=a['g'].buffer(5.5).exterior;ar('pkwalk',L.buffer(1.3),pri=3.2);s=road('松影路',(25250,11660));e=L.interpolate(L.project(Point(25240,11650)));q=s['l'].interpolate(s['l'].project(e));f=None
    for dy in range(0,90,6):
        for y in(q.y+dy,q.y-dy):
            z=s['l'].interpolate(s['l'].project(Point(q.x,y)));l=LineString([(z.x,z.y),(e.x,e.y)])
            if not any(o['g'].intersects(l.buffer(2)) for o in BL): f=l;break
        if f: break
    if f: rd('path',f)
    R=_r3.Random(6)
    for i in range(22): t_=2*math.pi*i/22;z=(25197+50*math.cos(t_)*R.uniform(.86,1),11648+35*math.sin(t_)*R.uniform(.88,1));(not a['g'].buffer(7.5).contains(Point(z)) and b['g'].distance(Point(z))>4 and (f is None or f.distance(Point(z))>4)) and pt(R.choice(('jpine','jpine','redmaple','sakura','bush')),*z,0,R.uniform(.7,1.05))
    c=a['g'].centroid;[pt('stone',c.x+R.uniform(-9,9),c.y+R.uniform(-5,5)) for _ in range(4)];[pt('egret',c.x+R.uniform(-22,22),c.y+R.uniform(-9,9)) for _ in range(5)]
_moatcode=(lambda t:t[t.index("_mo2=[a for a in AR"):t.index("    print('moat gaps closed'")])(open('/tmp/h/clearhouse.py').read())
@fix(110)
def _():
    globals()['_uu']=unary_union;exec(_moatcode,globals())
    M=sorted([a['g'] for a in AR if a['k']=='moat' and a['g'].distance(Point(25585,11815))<400],key=lambda g:g.area);inn=Polygon(M[0].exterior);_cl=[i for d in(0,8,16,26,40) for u in poly(unary_union(M[1:]).buffer(d).buffer(-d)) for i in u.interiors if Polygon(i).contains(inn.centroid)];rg=Polygon(max(_cl[:4],key=lambda i:Polygon(i).area)).difference(inn);busy=unary_union([r['l'].buffer(r['w']/2+6) for r in RD if r['l'].intersects(rg)]+[b['g'].buffer(6) for b in BL if b['g'].intersects(rg)]);R=_r3.Random(110)
    ring=inn.buffer(34).exterior;ring=ring.intersection(rg.buffer(-14));
    for u in getattr(ring,'geoms',[ring]):
        if u.length>60: rd('ped',u.simplify(.8),'三之丸散步道' if u.length>400 else None,4.)
    free=rg.buffer(-9).difference(busy).difference(ring.buffer(9));c=inn.centroid
    def sec(a0,a1): return Polygon([(c.x,c.y)]+[(c.x+600*math.cos(t),c.y+600*math.sin(t)) for t in np.linspace(a0,a1,16)])
    # north-west: plum trees in rows; north-east: riding ground; south-east: storehouses; south-west: houses of the old guards with small gardens
    for u in poly(free.intersection(sec(3.3,4.5))):
        x0,y0,x1,y1=u.bounds
        for x in np.arange(x0,x1,11):
            for y in np.arange(y0,y1,11):
                if u.buffer(-2).contains(Point(x,y)): pt('sakura' if R.random()<.35 else 'blooms' if 0 else 'redmaple' if R.random()<.12 else 'sakura',x+R.uniform(-2,2),y+R.uniform(-2,2),0,R.uniform(.55,.8))
    v=max(poly(free.intersection(sec(4.75,5.85)).buffer(-6)),key=lambda u:u.area,default=None)
    if v is not None:
        best=None
        for L_ in(46,38,30):
            for q in[Point(x,y) for x in np.arange(v.bounds[0],v.bounds[2],7) for y in np.arange(v.bounds[1],v.bounds[3],7)]:
                for tt in np.arange(0,3.1,.26):
                    g=LineString([(q.x-L_*math.cos(tt),q.y-L_*math.sin(tt)),(q.x+L_*math.cos(tt),q.y+L_*math.sin(tt))]).buffer(17)
                    if v.contains(g): best=(q,tt,L_,g);break
                if best: break
            if best: break
        q,tt,L_,g=best;p=q;ar('sandcourt',g,pri=1.4);LN.append(dict(k='fence',l=LineString(g.buffer(1.2).exterior.coords[:-3])));LN.append(dict(k='fence',l=LineString(LineString([(q.x-L_*.8*math.cos(tt),q.y-L_*.8*math.sin(tt)),(q.x+L_*.8*math.cos(tt),q.y+L_*.8*math.sin(tt))]).buffer(5).exterior.coords)))
        rest=v.difference(g.buffer(9))
        for i in range(400):
            x,y=R.uniform(v.bounds[0],v.bounds[2]),R.uniform(v.bounds[1],v.bounds[3])
            if len([1 for z in PT[-90:] if math.dist(z[1:3],(x,y))<7])==0 and rest.buffer(-2).contains(Point(x,y)): pt(R.choice(('jpine','jpine','bush','redmaple')),x,y,0,R.uniform(.75,1.1));[pt('horse',p.x+R.uniform(-25,25),p.y+R.uniform(-6,6),R.uniform(0,6)) for _ in range(4)];poi('horse' if 0 else 'eye','白鹤马场',round(p.x),round(p.y),'城里的马不上战场了，现在每天早上驮小孩子走一圈。',2)
    k=0
    for a0,a1,kind in((.15,1.2,'w'),(1.75,2.95,'h')):
        for u in poly(free.intersection(sec(a0,a1))):
            for d in(20,48):
                e=inn.buffer(34+d).exterior
                for s in np.arange(0,e.length,27 if kind=='h' else 32):
                    q=e.interpolate(s);z=e.interpolate((s+2)%e.length);t=math.atan2(z.y-q.y,z.x-q.x);w,h=(13,9) if kind=='h' else (20,9);g=shapely.affinity.translate(shapely.affinity.rotate(box(-w/2,-h/2,w/2,h/2),t,origin=(0,0),use_radians=True),q.x,q.y)
                    if not u.contains(g.buffer(4)) or any(b['g'].distance(g)<8 for b in BL[-60:]): continue
                    k+=1;bl(q.x,q.y,w,h,t,'hip' if kind=='h' else 'gable',R.choice(['#4f555c','#5a4d45','#565b60']),'machiya' if kind=='h' else 'ware',None,R.choice(['守城人的后代住着，院子里种柿子','三代都修城墙的人家','教写字的老先生家','门口挂着旧斗笠的人家']) if kind=='h' else R.choice(['白墙米仓，现在放节日的花车','放旧铠甲的仓库，每年晒一次','存瓦片和木料的仓库','做腌菜的仓库']))
                    if kind=='h': n=(-math.sin(t),math.cos(t));sg=1 if Point(q.x+n[0]*12,q.y+n[1]*12).distance(inn)>q.distance(inn) else -1;ar('jgarden',shapely.affinity.translate(shapely.affinity.rotate(box(-9,-5,9,5),t,origin=(0,0),use_radians=True),q.x+n[0]*sg*11,q.y+n[1]*sg*11).intersection(rg),pri=1.2)
    _nb3['三之丸 houses']=k
# ------------------------------------------------ 樱花小镇
@fix(131)
def _():
    T=[a for a in AR if a['k']=='tea' and a['g'].distance(Point(21745,12330))<90];AR[:]=[a for a in AR if a not in T];out=unary_union([a['g'].buffer(2.5) for a in T]).buffer(8).buffer(-9);cx,cy=21752,12435
    P=next(r for r in RD if r['c']=='path' and r['l'].distance(Point(21749,12327))<2);gap=P['l'].buffer(3.2);step=[]
    for i in range(12):
        r=44+i*13;band=Point(cx,cy).buffer(r+8.6,64).difference(Point(cx,cy).buffer(r,64));band=band.intersection(out).difference(gap)
        w=LineString([(cx+(r+4.3)*math.cos(t)*1.0+7*math.sin(5*t+i*.35),cy+(r+4.3)*math.sin(t)+3*math.sin(9*t)) for t in np.linspace(-2.7,-.45,90)]).buffer(4.3,cap_style=1)
        for u in poly(w.intersection(out).difference(gap)):
            if u.area>60: ar('tea',u.buffer(-1).buffer(1),pri=1.2)
    nopt(out,('bench',));l=P['l'];e=min(l.coords[0],l.coords[-1],key=lambda c:c[1]);P['l']=LineString([(e[0]-3,out.bounds[1]+9)]+(list(l.coords) if e==l.coords[0] else list(l.coords)[::-1]))
    x,y=e[0]+15,out.bounds[1]+12;bl(x,y,9,6.5,.1,'hip','#6f5a62','house',None,'采茶人歇脚的茶寮，三张凳子，一个炉子');AR[:]=[a for a in AR if not(a['k']=='tea' and a['g'].distance(Point(x,y))<1)] if 0 else AR
    for a in AR:
        if a['k']=='tea' and a['g'].distance(Point(x,y))<12: g=a['g'].difference(Point(x,y).buffer(9.5));a['g']=max(poly(g),key=lambda u:u.area) if poly(g) else a['g']
    rd('path',[(x-4,y+1),(e[0]-3,out.bounds[1]+12)])
@fix(144)
def _():
    r=road('花见大道');l=r['l'];r['l']=substring(l,l.project(Point(21376,13030)),l.length) if l.coords[0][1]>13000 else substring(l,0,l.project(Point(21376,13030)));nopt(box(21364,13024,21390,13074),('bench','bs_sak'))
    for x in(21345,21419): [pt('sakura',x,y,0,.8) for y in(13034,13048,13062)]
    [pt('flowerbed',x,13049) for x in(21362,21402)];pt('clockf',21376,13056)
# ------------------------------------------------ 绿洲
@fix(212)
def _():
    for w in [l for l in LN if l['k']=='adobewall']:
        for b in [l for l in LN if l['k'] in('brook','canal')]:
            x=w['l'].intersection(b['l'])
            for p in getattr(x,'geoms',[x]):
                if p.is_empty or p.geom_type!='Point': continue
                s=w['l'].project(p);a,c=w['l'].interpolate(max(0,s-4)),w['l'].interpolate(min(w['l'].length,s+4));t=math.atan2(c.y-a.y,c.x-a.x)
                for d in(-7.5,7.5): bl(p.x+math.cos(t)*d,p.y+math.sin(t)*d,6,7,t,'flat','#c89a5e','stone',None,'水门边的塔，看水的人住在里面')
                pt('sluice',p.x,p.y,t,1.2);_nb3['water gate']+=1
@fix(312)
def _():
    c=next(a['g'] for a in AR if a['k']=='court_d' and a['g'].contains(Point(12236,6840)));q=min((r for r in RD if r['c'] in('hw','rural','main','street')),key=lambda r:r['l'].distance(c.centroid));best=None
    for t in np.linspace(0,1,80):
        e=c.exterior.interpolate(t,normalized=True);z=q['l'].interpolate(q['l'].project(e));l=LineString([e,z]);h=sum(b['g'].intersection(l.buffer(2.2)).area for b in BL if b['g'].distance(l)<3)
        if h<.1 and (best is None or l.length<best.length): best=l
    if best is not None: rd('lane',best,None,4.2);pt('gate_b',best.coords[0][0],best.coords[0][1],0)
# ------------------------------------------------ found when the last version was looked at again
def clear_line(l,w=2.2,skip=()): return not any(b['g'].intersects(l.buffer(w)) for b in BL if b['g'].distance(l)<w+1 and b not in skip)
def joinup(g,classes=('street','main','lane','rural'),c='lane',w=4.4,n=None,limit=160,dr=None,prefer=None):
    """a drive from the edge of a yard to the nearest road, square to it, past houses"""
    best=None
    for r in RD:
        if r['c'] not in classes or r['l'].distance(g)>limit or r.get('tn'): continue
        for t in np.linspace(0,1,90):
            e=g.exterior.interpolate(t,normalized=True)
            if r['l'].distance(e)>limit: continue
            z=r['l'].interpolate(r['l'].project(e));l=LineString([(z.x,z.y),(e.x,e.y)])
            if l.length<.5 or l.intersection(g.buffer(-.5)).length>.6 or any(l.crosses(q['l']) for q in W['rails'] if q['l'].distance(l)<2): continue
            if not clear_line(l,w/2+.6): continue
            v=l.length+(Point(prefer).distance(e)*.5 if prefer else 0)
            if best is None or v<best[0]: best=(v,l,r)
    if best is None: raise ValueError('no way to a road')
    return rd(c,best[1],n,w)
def yardat(k,x,y): return min((a for a in AR if a['k']==k and a['g'].geom_type=='Polygon'),key=lambda a:a['g'].distance(Point(x,y)))['g']
@fix(66)
def _():
    # the row of houses shuts the yard in: one house goes, a gate way takes its place
    g=yardat('gravelc',24332,6104);b=min((b for b in BL if b['k']=='machiya'),key=lambda b:b['g'].distance(Point(24312,6174)));c=b['g'].centroid;BL.remove(b)
    AR[:]=[a for a in AR if not(a['k'] in('yard','garden','veg') and a['g'].contains(c) and a['g'].area<900)]
    joinup(g,('street','lane','main'),'path',3.,limit=150,prefer=(c.x,g.bounds[3]))
@fix(153)
def _():
    for r in [r for r in RD if r['c'] in('steps','path') and r['l'].distance(Point(20785,12910))<25 and r['l'].length<200 and not r.get('n')]: r['c']='gone3'
    RD[:]=[r for r in RD if r['c']!='gone3']
@fix(577)
def _(): RD[:]=[r for r in RD if not(r['c']=='track' and r['l'].distance(Point(20410,13043))<4 and r['l'].length<60)]
@fix(726)
def _(): joinup(yardat('site',2930,7260),('hw','rural','lane','main'),'lane',5.,limit=300)
@fix(1228)
def _(): joinup(yardat('parking',3939,7530),('main','street','hw'),'lane',7.,limit=140,prefer=(3939,7572))
@fix(1229)
def _():                                                  # the lane of the workshop runs round the bus station, not through it
    P=max((a['g'] for a in AR if a['k']=='parking' and a['g'].distance(Point(24578,13294))<30),key=lambda g:g.area);E=P.buffer(6.5,join_style=1).exterior
    for r in RD:
        if r['c'] in('path','alley','ped','lane') and r['l'].intersection(P.buffer(-6)).length>25:
            l=r['l'];x=l.intersection(P.buffer(6.5,join_style=1));x=max(getattr(x,'geoms',[x]),key=lambda u:u.length);a,b=sorted((l.project(Point(x.coords[0])),l.project(Point(x.coords[-1]))));A,B=l.interpolate(a),l.interpolate(b);s_,t=sorted((E.project(A),E.project(B)));w1=substring(E,s_,t);w2=LineString(list(substring(E,t,E.length).coords)+list(substring(E,0,s_).coords)[1:]);w=min((w1,w2),key=lambda u:u.length+sum(30 for q in BL if q['g'].distance(u)<2.5)+(60 if u.centroid.y<P.centroid.y-20 else 0));c=list(w.simplify(.4).coords);c=c if Point(c[0]).distance(A)<=Point(c[-1]).distance(A) else c[::-1]
            r['l']=LineString((list(substring(l,0,a).coords) if a>1 else [])+c+(list(substring(l,b,l.length).coords) if l.length-b>1 else []));print('  lane round the bus station',round(l.length),round(r['l'].length))
@fix(1232)
def _(): RD[:]=[r for r in RD if not(r['c'] in('trail','path','track') and r['l'].centroid.distance(Point(12340,2090))<180 and r['l'].length>200 and Polygon(r['l'].coords).area>8000)]
@fix(1243)
def _(): RD[:]=[r for r in RD if not(r['c']=='track' and (r['l'].distance(Point(12330,5320))<30 or r['l'].distance(Point(12300,5650))<12) and r['l'].length<170)]
@fix(1244)
def _():
    a=next(r for r in RD if r['c']=='lane' and r['l'].distance(Point(21354,13282))<30 and 200<r['l'].length<300);b=next(r for r in RD if r['c']=='path' and r['l'].length>400 and r['l'].distance(Point(21262,13373))<4);x=b['l'].difference(a['l'].buffer(26));x=max(getattr(x,'geoms',[x]),key=lambda u:u.length);q=a['l'].interpolate(a['l'].project(Point(x.coords[0])));b['l']=LineString([(q.x,q.y)]+list(x.coords))
@fix(1245)
def _():
    P=Point(24500,13453);r=min((r for r in RD if r['c'] in('hw','street','main','rural','lane') and not r.get('tn')),key=lambda r:r['l'].distance(P));q=r['l'].interpolate(r['l'].project(P));d=q.distance(P);rd('path',[(q.x,q.y),(P.x+(q.x-P.x)*7/d,P.y+(q.y-P.y)*7/d)])
# ------------------------------------------------ every sight and green with an area of its own: a way round, a way in, seats
_bt3=STRtree([b['g'] for b in BL]);_rk3=[r for r in RD if r['c'] in('main','street','lane','ped','alley','path','rural') and not r.get('tn')];_rt3=STRtree([r['l'] for r in _rk3]);_wa3=STRtree([a['g'] for a in AR if a['k'] in('water','canalw','moat')]);_pw3=STRtree([a['g'] for a in AR if a['k'] in('pkwalk','walk','ped')])
_bz3=STRtree([a['g'] for a in AR if a['k'] in('turf','sandcourt','schoolyard','playground','veg','raked','parking','asphalt','pit','mossbed')])
for A in [a for a in AR if a['k'] in('park','jgarden','garden','lawn','green','grass_p') and 2400<a['g'].area<60000 and a['g'].geom_type=='Polygon']:
    G=A['g'];inn=sum(_rk3[i]['l'].intersection(G.buffer(-4)).length for i in _rt3.query(G,predicate='intersects'))
    if inn>math.sqrt(G.area)*.7 or len(_pw3.query(G.buffer(-3),predicate='intersects')): continue
    hard=[_bt3.geometries[i].buffer(3.2) for i in _bt3.query(G,predicate='intersects')]+[_wa3.geometries[i].buffer(3) for i in _wa3.query(G,predicate='intersects')]+[_bz3.geometries[i].buffer(2.4) for i in _bz3.query(G,predicate='intersects')];m=max(6,min(15,math.sqrt(G.area)*.13));F=G.buffer(-m)
    if hard: F=F.difference(unary_union(hard))
    F=F.buffer(-2).buffer(2)
    if not poly(F): continue
    F=max(poly(F),key=lambda u:u.area)
    if F.area<G.area*.18: continue
    sm=lambda r:Polygon(r).buffer(5).buffer(-10).buffer(5).simplify(.5) if 0 else Polygon(r).buffer(-4).buffer(4)
    X=[LineString(max(poly(sm(F.exterior)),key=lambda u:u.area).exterior.coords)] if poly(sm(F.exterior)) else [LineString(F.exterior.coords)];X+=[LineString(Polygon(i).buffer(4).buffer(-4).exterior.coords) for i in F.interiors if Polygon(i).area>90]
    for u in X[1:]: X.append(shapely.shortest_line(u,X[0])) if u.distance(X[0])>1 else None
    net=unary_union(X);gt=[]
    for i in sorted(_rt3.query(G,predicate='dwithin',distance=16),key=lambda i:-_rk3[i]['w']):
        r=_rk3[i];l=shapely.shortest_line(net,r['l'].intersection(G.buffer(17)) if not r['l'].intersection(G.buffer(17)).is_empty else r['l'])
        if l.length>70 or any(Point(l.coords[1]).distance(Point(o))<max(45,math.sqrt(G.area)*.55) for o in gt): continue
        if any(_bt3.geometries[j].intersection(l.buffer(1.4)).area>.2 for j in _bt3.query(l.buffer(1.4),predicate='intersects')): continue
        gt.append(l.coords[1]);rd('path',l.reverse() if hasattr(l,'reverse') else l,None,3.)
        if len(gt)>=3: break
    if not gt: _nb3['green without a road near']+=1;continue
    g=net.buffer(1.4).intersection(G)
    for u in poly(g): ar('pkwalk',u,pri=2.5)
    nopt9=[i for i,p in enumerate(PT) if G.contains(Point(p[1],p[2])) and net.distance(Point(p[1],p[2]))<1.7 and p[0] not in('bench','lamp')];kk=set(nopt9);PT[:]=[p for i,p in enumerate(PT) if i not in kk];_nb3['green with ways']+=1
    for u in X[:1]:
        for s in np.arange(9,u.length-5,34):
            p,q=u.interpolate(s),u.interpolate(s+1);t=math.atan2(q.y-p.y,q.x-p.x);sd=1 if Point(p.x-math.sin(t)*2.4,p.y+math.cos(t)*2.4).distance(G.exterior)<p.distance(G.exterior) else -1;z=(p.x-math.sin(t)*2.3*sd,p.y+math.cos(t)*2.3*sd)
            if not len(_bt3.query(Point(z),predicate='dwithin',distance=1.5)) and not len(_wa3.query(Point(z),predicate='dwithin',distance=.8)): pt('bench',*z,t+(math.pi if sd>0 else 0)) if int(s/34)%2==0 else pt('lamp',*z)
    _fx.append(('green',A.get('n'),round(G.centroid.x),round(G.centroid.y),round(G.area)))
# ------------------------------------------------ a brook under a railway or a road without a bridge: two stone heads show where it goes through
_br3=[l['l'] for l in LN if l['k'] in('brook','stream','canal')];_brt=STRtree(_br3)
for r,w in [(r,4.6) for r in W['rails']]+[(r,r['w']/2+1.2) for r in RD if r['c'] in('hw','main','rural','street')]:
    done=[b.buffer(4) for f in('br','tn','ov') for b in(r.get(f) or []) if b is not None]
    for i in _brt.query(r['l'],predicate='intersects'):
        x=r['l'].intersection(_br3[i])
        for p in getattr(x,'geoms',[x]):
            if p.is_empty or p.geom_type!='Point' or any(b.contains(p) for b in done): continue
            b=_br3[i];s=b.project(p);sg=b.intersection(r['l'].buffer(w));
            for d in(1,-1):
                e=None
                for k in np.arange(1,30,.6):
                    q=b.interpolate(min(b.length,max(0,s+d*k)))
                    if r['l'].distance(q)>=w: e=(q,s+d*k);break
                if e is None: continue
                q,s1=e;z=b.interpolate(min(b.length,max(0,s1+d*1.5)));t=math.atan2(z.y-q.y,z.x-q.x);LN.append(dict(k='stonewall',l=LineString([(q.x-math.sin(t)*3.6,q.y+math.cos(t)*3.6),(q.x+math.sin(t)*3.6,q.y-math.cos(t)*3.6)])))
            _nb3['culvert heads']+=1
json.dump(_fx,open('/tmp/h/sitefix.json','w'),ensure_ascii=False);print('sitefix',len(_fx),dict(_nb3),flush=True)
exec(open('/tmp/h/sitefix2.py').read(),dict(globals()))
