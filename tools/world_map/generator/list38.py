# a garden wall or fence runs straight from corner to corner: no small jogs, no loops
_Q38=_c28.Counter()
def _jogs38():
    KS={'fence','hedge','lowwall','whitewall','mudwall','adobewall','stonewall'};bt=STRtree([b['g'] for b in BL]);M=[g for v in S['m'].values() for g in v]+list(S['w'])+list(S['f']);MT=STRtree(M);YK=('garden','court','yard','court_d','jgarden','park','lawn','veg','flower','green','moss','raked','gravelc','sandlot','clearing');YA=[a for a in AR if a['k'] in YK and a['g'].area<6000];YT=STRtree([a['g'] for a in YA]);gone=[]
    hit=lambda s:sum(BL[int(i)]['g'].intersection(s).length for i in bt.query(s,predicate='intersects'))
    hm=lambda s:sum(M[int(i)].intersection(s).length for i in MT.query(s,predicate='intersects'))
    A=lambda a,b:math.atan2(b[1]-a[1],b[0]-a[0])
    W2=lambda t:(t+math.pi)%(2*math.pi)-math.pi
    for l in LN:
        if l['k'] not in KS or len(l['l'].coords)<4 or l['l'].length>260: continue
        p=[q[:2] for q in l['l'].coords];p=[q for i,q in enumerate(p) if i==0 or math.dist(q,p[i-1])>.08];ch=False
        for _ in range(6):
            best=None
            for i in range(1,len(p)-2):
                a,b,c,e=p[i-1:i+3];d=math.dist(b,c)
                if d>3.8: continue
                t1=W2(A(b,c)-A(a,b));t2=W2(A(c,e)-A(b,c))
                if abs(t1)<.45 or abs(t2)<.45 or t1*t2>0: continue
                for drop,s,o in((i+1,(b,e),((b,c),(c,e))),(i,(a,c),((a,b),(b,c)))):
                    n=LineString(s);old=LineString([o[0][0],o[0][1],o[1][1]]);sl=d/max(.1,n.length)
                    if sl>.62 or hit(n)>hit(old)+.15 or hm(n)>hm(old)+.15: continue
                    if best is None or sl<best[0]: best=(sl,drop)
            if best is None:                                  # a spike: the wall doubles back on itself
                for i in range(1,len(p)-1):
                    if abs(W2(A(p[i],p[i+1])-A(p[i-1],p[i])))>2.15 and min(math.dist(p[i-1],p[i]),math.dist(p[i],p[i+1]))<9:
                        n=LineString([p[i-1],p[i+1]])
                        if hit(n)<=hit(LineString(p[i-1:i+2]))+.3 and hm(n)<.3: best=(0,i);_Q38['spike']+=1;break
                if best is None: break
            gone.append(p[best[1]]);del p[best[1]];ch=True;_Q38['jog']+=1
        if ch and len(p)>1: l['l']=LineString(p)
    for c in gone:
        P=Point(c)
        for j in YT.query(P,predicate='dwithin',distance=.8):
            a=YA[int(j)];g=a['g']
            if g.geom_type!='Polygon': continue
            C=list(g.exterior.coords)[:-1];k=[i for i,q in enumerate(C) if math.dist(q[:2],c)<.8]
            if not k or len(C)-len(k)<4: continue
            n=Polygon([q for i,q in enumerate(C) if i not in k],[h.coords for h in g.interiors])
            if not n.is_valid or abs(n.area-g.area)>14: continue
            ex=n.difference(g)
            if ex.area>.2 and (hm(ex) if False else sum(M[int(i)].intersection(ex).area for i in MT.query(ex,predicate='intersects')))>.3: continue
            a['g']=n;_Q38['yard follows']+=1
try: _jogs38()
except Exception as _e: import traceback;print('list38 failed',traceback.format_exc()[-600:])
for _l in LN:                                                 # the loop behind 中轴大路 43
    if _l['k']=='whitewall' and _l['l'].distance(Point(24508,6778))<3 and _l['l'].length<40 and len(_l['l'].coords)>5:
        _c=[q for q in _l['l'].coords if q[0]>24512.5]
        if len(_c)>1: _l['l']=LineString(_c);_Q38['loop']+=1
print('list38',dict(_Q38))
def _bits38():                                                # a scrap of wall that belongs to no yard goes
    KS={'fence','hedge','lowwall','whitewall','mudwall','adobewall','stonewall'};L=[l for l in LN if l['k'] in KS];T=STRtree([l['l'] for l in L]);pa=list(range(len(L)))
    def f(i):
        while pa[i]!=i: pa[i]=pa[pa[i]];i=pa[i]
        return i
    for i,j in zip(*T.query([l['l'] for l in L],predicate='dwithin',distance=1.8)): pa[f(int(i))]=f(int(j))
    s=_c28.defaultdict(float)
    for i,l in enumerate(L): s[f(i)]+=l['l'].length
    go={id(l) for i,l in enumerate(L) if s[f(i)]<5.};LN[:]=[l for l in LN if id(l) not in go];_Q38['scrap of wall']+=len(go)
try: _bits38()
except Exception as _e: import traceback;print('list38 failed',traceback.format_exc()[-600:])
print('list38',dict(_Q38))
