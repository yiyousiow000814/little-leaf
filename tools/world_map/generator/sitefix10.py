# exec'd at the end of ancient.py
_n10=collections.Counter()
def _nobrook(test):                                        # take a small stream away, line and water
    gone=[l for l in LN if l['k']=='brook' and test(l['l'])]
    for l in gone:
        LN.remove(l);z=l['l'].buffer(9)
        AR[:]=[a for a in AR if not(a.get('brook') and a['g'].within(z))];_n10['streams from nowhere']+=1
    return gone
def _ends(l): return Point(l.coords[0]),Point(l.coords[-1])
@fix(143)
def _():                                                  # the blossom garden: four gates, a way round the pond, benches that look at the water
    p=next(a for a in AR if a['k']=='park' and a.get('n')=='花见庭');g=p['g'];w=min((a for a in AR if a['k']=='water' and a['g'].within(g.buffer(1))),key=lambda a:-a['g'].area)['g'];x0,y0,x1,y1=g.bounds;c=w.centroid
    LN[:]=[l for l in LN if not(l['k']=='fence' and l['l'].within(g.buffer(4)))]
    ring=w.buffer(5.4,join_style=1).exterior;ring=LineString(ring.simplify(.4).coords);BL[:]=[b for b in BL if not(b['g'].within(g) and b['g'].distance(ring)<1.6)]
    rd('path',ring,None,2.4);gates=[]
    for q,far in(((c.x-9,y0),(c.x-9,y0-9)),((x1,c.y+4),(x1+9,c.y+4)),((c.x+6,y1),(c.x+6,y1+9)),((x0,c.y-3),(x0-9,c.y-3))):
        r=min((r for r in RD if r['c'] in('lane','street','ped')),key=lambda r:r['l'].distance(Point(far)));e=r['l'].interpolate(r['l'].project(Point(far)));o=ring.interpolate(ring.project(Point(q)));l=LineString([(e.x,e.y),q,(o.x,o.y)])
        if any(b['g'].distance(l)<1.7 for b in BL if b['g'].distance(l)<3): print('  gate shut',q);continue
        rd('path',l,None,2.6);gates.append(Point(q))
    f=g.exterior.difference(unary_union([q.buffer(2.4) for q in gates]))
    for u in getattr(f,'geoms',[f]):
        if u.length>3: LN.append(dict(k='fence',l=LineString(u.coords)))
    for k in range(7):
        q=ring.interpolate((k+.35)/7,normalized=True);a=math.atan2(q.y-c.y,q.x-c.x);pt('bench',q.x+2.4*math.cos(a),q.y+2.4*math.sin(a),a+math.pi/2,.9)
    print('  gates of the blossom garden',len(gates))
@fix(876)
def _():                                                  # the way to the pond goes straight to the dam
    r=min((r for r in RD if r['c']=='lane' and 60<r['l'].length<160),key=lambda r:r['l'].distance(Point(6600,10665)));assert r['l'].distance(Point(6600,10665))<25
    d=min((l['l'] for l in LN if l['k'] in('dam','weir')),key=lambda l:l.distance(Point(6635,10705)),default=None);E=sorted(_ends(r['l']),key=lambda q:min(o['l'].distance(q) for o in RD if o is not r and o['c'] in CAR));a=E[0];w=min((a for a in AR if a['k'] in('water','pond','lake','reservoir') and not a.get('brook')),key=lambda q:q['g'].distance(Point(6660,10700)))['g']
    t=w.buffer(4).exterior;e=d.interpolate(.0,normalized=True) if d is not None and d.distance(w)<20 else t.interpolate(t.project(Point(6634,10700)));e=t.interpolate(t.project(e))
    r['l']=LineString([(a.x,a.y),(a.x+(e.x-a.x)*.35-5,a.y+(e.y-a.y)*.4),(a.x+(e.x-a.x)*.7-5,a.y+(e.y-a.y)*.75),(e.x,e.y)]);ar('gravelc',Point(e.x,e.y).buffer(5.5).difference(w.buffer(1)),a=0)
@fix(772)
def _():                                                  # the lane round the rubbish station at 石滩 comes back to the road
    r=min((r for r in RD if r['c']=='lane'),key=lambda r:r['l'].distance(Point(1880,8653)));o=min((o for o in RD if o['c']=='rural'),key=lambda o:o['l'].distance(Point(1880,8653)));e=min(_ends(r['l']),key=lambda q:q.distance(Point(1880,8653)));assert e.distance(Point(1880,8653))<20
    q=o['l'].interpolate(o['l'].project(e));RD[:]=[p for p in RD if not(p['c']=='path' and p['l'].length<40 and p['l'].distance(LineString([e,q]))<4 and p['l'].distance(e)<4)]
    c=list(r['l'].coords);c=c[::-1] if Point(c[0]).distance(e)<1 else c;c.append((q.x,q.y));r['l']=LineString(c);r.pop('ham',None);print('  石滩 lane closed',round(e.distance(q)))
@fix(1260)
def _():                                                  # the riverside walk starts where the way from the road comes down to it
    P=Point(25010,10817);R=[r for r in RD if r['c'] in FOOT and r['l'].distance(P)<30];r=max((r for r in R if r.get('n')=='河端步道'),key=lambda r:r['l'].length);l=r['l'];w=min(_ends(l),key=lambda q:q.distance(P));t=[l.project(Point(q)) for o in R if o is not r for q in(o['l'].coords[0],o['l'].coords[-1]) if l.distance(Point(q))<4]
    if t: s=min(t,key=lambda s:abs(s-l.project(w)));r['l']=substring(l,s,l.length) if l.project(w)<1 else substring(l,0,s)
@fix(1258)
def _(): print('  steep stream',len(_nobrook(lambda l:l.distance(Point(23060,6830))<8 and l.length<220)))
@fix(775)
def _(): print('  shore stub',len(_nobrook(lambda l:l.distance(Point(2310,8483))<12 and l.length<120)))
@fix(778)
def _():                                                  # the stream goes round the wheat into the next water, or is not there
    print('  into the wheat',len(_nobrook(lambda l:min(q.distance(Point(5808,8230)) for q in _ends(l))<15)))
@fix(1242)
def _():                                                  # flat paved ground between the houses of 盐湾 and the sea walk instead of a black pit
    z=box(15690,8425,15760,8545);q=max((a for a in AR if a['k']=='quay' and a['g'].intersects(z)),key=lambda a:a['g'].intersection(z).area,default=None);r=min((r for r in RD if r['c']=='lane'),key=lambda r:r['l'].distance(Point(15715,8475)))
    side=[b['g'] for b in BL if b['g'].within(z)];L=r['l'].intersection(z);c=[p for u in getattr(L,'geoms',[L]) for p in u.coords];g=Polygon(sorted(c,key=lambda p:p[1])+[(15752,8540),(15752,8428)]).buffer(0) if len(c)>2 else z;g=g.intersection(SEA.buffer(-.5)).difference(r['l'].buffer(4))
    for u in poly(g): ar('sand',u,pri=1.9)
    print('  ground',round(g.area))
@fix(991)
def _():                                                  # the two streams meet once and go on together under the road to the inlet
    A=min((l for l in LN if l['k']=='brook'),key=lambda l:min(q.distance(Point(1759,4375)) for q in _ends(l['l'])));B=min((l for l in LN if l['k']=='brook' and l is not A),key=lambda l:min(q.distance(Point(1775,4362)) for q in _ends(l['l'])))
    a=list(A['l'].coords);a=a if Point(a[-1]).distance(Point(1759,4375))<20 else a[::-1];s=shapely.shortest_line(Point(a[-1]),shapely.boundary(SEA)).coords[1];print('  to the sea',[round(v) for v in s],round(math.dist(a[-1],s)))
    if math.dist(a[-1],s)<70:
        q=(s[0]+(s[0]-a[-1][0])*.12,s[1]+(s[1]-a[-1][1])*.12);n=LineString([a[-2],a[-1],q]).buffer(2.6);A['l']=LineString(a+[q]);AR.append(dict(k='water',brook=1,g=n))
        for r in RD:
            if r['l'].distance(LineString([a[-1],q]))<.1: x=r['l'].intersection(LineString([a[-1],q])).centroid;t=r['l'].project(x);r['br']=list(r.get('br') or [])+[substring(r['l'],max(0,t-5),min(r['l'].length,t+5))];print('  bridge on',r['c'],r.get('n'))
@fix(1254)
def _():                                                  # two village greens in 小渔村 of the same oval: one becomes a drying ground with nets
    G=sorted((a for a in AR if a['k'] in('green','park','grass','lawn','commons') and a['g'].distance(Point(4222,11750))<110 and 300<a['g'].area<4000),key=lambda a:-a['g'].area);print('  ovals',[(a['k'],round(a['g'].area),[round(v) for v in a['g'].centroid.coords[0]]) for a in G])
@fix(1270)
def _():                                                  # one way up the snow mountain, easy to see, with something at every stop; down again by cable car
    N=('山脊步道','观星步道','滑雪坡小径');old=[r for r in RD if r['c']=='trail' and r.get('n') in N];star=max((r for r in old if r['n']=='观星步道'),key=lambda r:r['l'].length);ski=max((r for r in old if r['n']=='滑雪坡小径'),key=lambda r:r['l'].length)
    P=Point(11700,2708);gone=[r for r in RD if r['c']=='path' and 800<r['l'].length<1600 and r['l'].distance(Point(11460,2717))<4 and r['l'].distance(P)<9]
    for r in gone+old+[r for r in RD if r['c']=='trail' and r['l'].length<90 and (r['l'].distance(Point(11629,2640))<3 or r['l'].distance(Point(11815,2657))<3)]: RD.remove(r);_n10['ways over the snow taken away']+=1
    c=list(star['l'].coords);i=min(range(len(c)),key=lambda i:math.dist(c[i],(11975,2413)));far=c[i:]
    up=[(11460,2715),(11467,2690),(11479,2664),(11486,2636),(11489,2612),(11500,2594),(11518,2589),(11542,2590),(11570,2574),(11604,2552),(11640,2534),(11668,2512),(11688,2480),(11702,2446),(11716,2416),(11738,2399),(11766,2402),(11790,2424),(11820,2444),(11862,2449),(11906,2440),(11946,2426)]
    q=LineString(smooth(up,4) if 'smooth' in globals() else up);l=LineString(list(q.coords)+[p for p in far]);rd('path',l,'观星步道',3.4)
    e=list(ski['l'].coords);j=min(range(len(e)),key=lambda i:math.dist(e[i],(11461,2598)));o=l.interpolate(l.project(Point(11486,2636)));RD.append(dict(ski,l=LineString([(o.x,o.y),((o.x+e[j][0])/2-3,(o.y+e[j][1])/2+4)]+e[j:])));RD[-1]['w']=3.
    def stop(x,y,rx,ry,a): g=blob(x,y,rx,ry,int(x)%50,24,a,.07);nopt(g);ar('pkwalk',g,pri=3.1);d=l.interpolate(l.project(Point(x,y)));(rd('path',[(d.x,d.y),(x,y)],None,2.6) if g.distance(d)>.4 else 0)
    stop(11504,2579,9,6,.4);pt('bench',11509,2584,.5);pt('bench',11500,2585,.2);pt('board',11512,2578,.4);poi('eye','瀑布看台',11504,2579,'站在这里，水声大得要靠近耳朵讲话。冬天瀑布外面结一层冰，里面的水还在流。')
    stop(11742,2388,11,7,0);bl(11747,2382,8,6,.1,'gable','#8a5a3c','chalet','坡顶暖手屋','炉子整天烧着，门口有借雪橇的架子');pt('fire',11736,2389);pt('bench',11732,2387,1.5);pt('bench',11737,2393,.1);pt('sled',11752,2390,.4);pt('sled',11754,2392,.6);poi('hut','坡顶暖手屋',11744,2386,'走上来的人先烤手，再坐雪橇滑回村口，三分钟就到。')
    stop(11962,2434,12,7,-.3);[pt('stone',11954+i*1.5,2439+(i%2),i,.5-i*.07) for i in range(5)];pt('telescope',11966,2437,.8);pt('bench',11958,2430,-.3);pt('bench',11970,2431,-.2);pt('board',11951,2435,.2);poi('eye','山脊看台',11962,2434,'往南看得到整个雪山村庄，往北是没有人走过的雪原。走到这里的人，会在石堆上加一颗小石头。')
    # the pond and the fire place are reached from the cable car, not round the whole slope
    S=Point(11640,2790);r=min((r for r in RD if r['c'] in CAR+('path','ped') and not r.get('tn') and r.get('n')!='观星步道'),key=lambda r:r['l'].distance(Point(11612,2800)));o=r['l'].interpolate(r['l'].project(Point(11612,2800)));print('  to the pond from',r['c'],r.get('n'),round(o.x),round(o.y))
    rd('path',LineString(smooth([(o.x,o.y),(11634,2785),(11658,2768),(11680,2757),(11712,2758),(11742,2748),(11768,2726),(11796,2708),(11815,2698)],4) if 'smooth' in globals() else [(o.x,o.y),(11658,2768),(11680,2757),(11712,2758),(11742,2748),(11768,2726),(11815,2698)]),'融雪池小路',3.)
    AR[:]=[a for a in AR if a['k']!='snowbridge'];PT[:]=[p for p in PT if not(p[0] in('round','pine','jpine','birch','shrub','stone') and l.distance(Point(p[1],p[2]))<3)]
print('sitefix10',dict(_n10))
