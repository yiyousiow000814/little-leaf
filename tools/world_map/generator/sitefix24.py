# places the second look at version 0ea4 left open; exec'd by run19.py after sitefix23.py
_n24s=collections.Counter()
def _rb(a,b,c=None): return min((r for r in RD if c is None or r['c']==c),key=lambda r:min(math.dist(a,r['l'].coords[0][:2])+math.dist(b,r['l'].coords[-1][:2]),math.dist(b,r['l'].coords[0][:2])+math.dist(a,r['l'].coords[-1][:2])))
@fix(1183)
def _():                                                  # the dead straight second road from 长滩村 to the north-east goes; the old one beside it does the work
    r=_rb((13962,10751),(14764,10223),'lane')
    if r['l'].length<800: print('  1183 other road',r['l'].length);return
    o=_rb((14165,10679),(15960,12960),'rural');x=r['l'].intersection(o['l']);q=min(getattr(x,'geoms',[x]),key=lambda p:p.distance(Point(14150,10755))) if not x.is_empty else o['l'].interpolate(o['l'].project(Point(14150,10755)));k=r['l'].project(q);print('  1183 cut at',round(q.x),round(q.y),round(k),'of',round(r['l'].length))
    if not 100<k<400: return
    far=substring(r['l'],k+9,r['l'].length);r['l']=substring(r['l'],0,k)
    for t in('br','bt','un','oa','ov'):
        if r.get(t) and t!='bt': r[t]=[]
    r.pop('bt',None);PT[:]=[p for p in PT if not(p[0] in('lamp','signpost','board','zebra','rail','bollard') or p[0].startswith('zeb')) or far.distance(Point(p[1],p[2]))>6];_n24s['second road gone']+=1
    Z=far.buffer(9);N=[a for a in AR if (a['k']=='farm' or a.get('fd')) and a['g'].distance(far)<9];gr={}
    for a in N: gr.setdefault((a['k'],round(a.get('a') or 0,2)),[]).append(a)      # what it cut in two grows together
    W9=unary_union([q['l'].buffer(q['w']/2+1.5) for q in RD if q['l'].distance(far)<30]+[a['g'].buffer(2) for a in AR if a['k']=='water' and a['g'].distance(far)<20]+[l['l'].buffer(3.5) for l in LN if l['k'] in('canal','brook') and l['l'].distance(far)<20])
    for v in gr.values():
        U=unary_union([a['g'] for a in v]);g=U.union(U.buffer(10,join_style=2).buffer(-10,join_style=2).intersection(Z).difference(W9)).buffer(0);P=sorted([q for q in getattr(g,'geoms',[g]) if q.area>40],key=lambda q:-q.area)
        for a,q in zip(v,P): a['g']=q
        for a in v[len(P):]: AR[:]=[b for b in AR if b is not a]
        for q in P[len(v):]: AR.append(dict(v[0],g=q))
    _n24s['fields grown together']+=len(gr)
@fix(458)
def _():
    r=_rb((15183,9695),(15335,9676),'track')
    if 120<r['l'].length<220: RD.remove(r);_n24s['track beside the lane gone']+=1
@fix(774)
def _():                                                  # the lane on the cliff ends where the trail begins
    r=_rb((2065,8534),(2102,8532),'lane');c=[p[:2] for p in r['l'].coords]
    if r['l'].length<60 and max(c[0][0],c[-1][0])>2095:
        if c[0][0]>c[-1][0]: c=c[::-1]
        l=LineString(c);k=l.project(Point(2084,8534));r['l']=substring(l,0,k);_n24s['lane stub on the cliff gone']+=1
@fix(492)
def _():                                                  # two village lanes meet in one clean corner
    r=_rb((16684,10793),(16736,10787),'lane');o=_rb((16686,10745),(16764,10847),'lane');c=[p[:2] for p in r['l'].coords];e=0 if math.dist(c[0],(16736,10787))<math.dist(c[-1],(16736,10787)) else -1
    if r['l'].length<80:
        q=o['l'].interpolate(o['l'].project(Point(c[e])));d=math.dist(c[e],q.coords[0])
        if .3<d<25: c=[q.coords[0]]+c if e==0 else c+[q.coords[0]];r['l']=LineString(c);_n24s['lane led on to the other lane']+=1
        print('  492 gap',round(d,1))
@fix(455)
def _():                                                  # a farm way round a yard is a track, no paved lane with a kerb
    for r in RD:
        if r['c']=='lane' and r['l'].length<70 and r['l'].distance(Point(7056,8519))<16 and r['l'].centroid.distance(Point(7056,8519))<16: r['c']='track';r['w']=2.6;_n24s['farm lane made a track']+=1
print('sitefix24 finished',dict(_n24s),flush=True)
