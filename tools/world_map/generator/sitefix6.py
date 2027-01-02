# sixth round of single places, and every boardwalk stops at the kerb. exec'd at the end of sitefix5.py, before commons.py
_n6=collections.Counter()
@fix(10)
def _():
    C=[r for r in RD if r['c'] in CAR and not r.get('hwy') and r['c']!='ramp'];T=STRtree([r['l'] for r in C]);add=[]
    for r in list(RD):
        if '栈道' not in (r.get('n') or '') or r['c'] not in FOOT: continue
        K=[]
        for i in T.query(r['l'],predicate='dwithin',distance=9):
            q=C[i];X=r['l'].intersection(q['l'].buffer(q['w']/2+(q.get('sw') or 0)+.3,cap_style=1))
            if X.is_empty or any(b.distance(X)<6 for u in(r,q) for k in('br','ov','tn') for b in(u.get(k) or [])): continue
            K.append(q['l'].buffer(q['w']/2+(q.get('sw') or 0)+.3))
        if not K: continue
        x=r['l'].difference(unary_union(K));P=[u for u in getattr(x,'geoms',[x]) if u.length>9]
        if P: r['l']=P[0];add+=[{**r,'l':u,'br':[b for b in(r.get('br') or []) if b.distance(u)<2]} for u in P[1:]];r['br']=[b for b in(r.get('br') or []) if b.distance(P[0])<2];_n6['boardwalk stops at the kerb']+=1
    RD.extend(add)
@fix(450)
def _():
    P=Point(26272,9716);k=[r for r in RD if r['c']=='alley' and r['l'].length<16 and r['l'].distance(P)<8];assert k
    for r in k: RD.remove(r)
@fix(674)
def _():
    P=(12179,5774);a=min((r for r in RD if r['c']=='track' and r.get('n')!='麦丘牧场小路'),key=lambda r:r['l'].distance(Point(P)));b=road('麦丘牧场小路',P)
    la=a['l'] if math.dist(a['l'].coords[-1],P)<math.dist(a['l'].coords[0],P) else LineString(list(a['l'].coords)[::-1]);lb=b['l'] if math.dist(b['l'].coords[0],P)<math.dist(b['l'].coords[-1],P) else LineString(list(b['l'].coords)[::-1])
    u=substring(la,0,la.length-70);v=substring(lb,70,lb.length);p0,p2=u.coords[-1],v.coords[0];p1=la.coords[-1]
    m=[((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in np.linspace(0,1,13)];a['l']=u;b['l']=LineString(m+list(v.coords)[1:])
@fix(879)
def _():
    r=road('松林牧场小路',(7322,10686));e=min((r['l'].coords[0],r['l'].coords[-1]),key=lambda p:math.dist(p,(7322,10686)));x,y=e;ar('yard',blob(x-17,y+1,21,15,879),pri=1.7)
    _y=blob(x-17,y+1,22,16,879)
    for l in LN:
        if l['k'] in('fence','hedge','wire') and l['l'].intersects(_y): u=l['l'].difference(_y);l['l']=max(getattr(u,'geoms',[u]),key=lambda v:v.length)
    bl(x-24,y-7,17,7.5,.06,'gable','#7c5a42','shed','松林牛棚');bl(x-8,y-9,6,5,.06,'gable','#8b6f55','shed')
    [pt('trough',x-26+i*5,y+8,0) for i in range(3)];[pt('hay',x-34,y-3+i*3.2) for i in range(3)];pt('well',x-6,y+8);pt('cart',x-9,y+2,.4);pt('dog',x-13,y-1);[pt('cow',x-40+u,y+14+v,a) for u,v,a in((0,0,.3),(9,5,2.1),(-8,8,4),(17,12,1.1),(4,-34,5))]
@fix(931)
def _():
    r=min((r for r in RD if r['c'] in('rural','lane','street')),key=lambda r:r['l'].distance(Point(26188,11454)));e=min((r['l'].coords[0],r['l'].coords[-1]),key=lambda p:math.dist(p,(26188,11454)));rd('path',[e,(e[0]+7,e[1]+8),(26197,11470)],'水池小路',3.2)
@fix(916)
def _():
    q=min(W['rails'],key=lambda q:q['l'].distance(Point(16738,11030)));n=0
    for a in AR:
        if a['k']=='water' and a['g'].distance(Point(16745,11045))<14:
            K=a['g'].difference(q['l'].buffer(8));K=max(poly(K),key=lambda u:u.centroid.x).buffer(-3).buffer(3);nopt(a['g'].difference(K.buffer(1)));a['g']=K;n+=1
    assert n
@fix(635)
def _():
    R=unary_union([u for g in C9['RIVS'] for u in poly(g) if u.distance(Point(6305,4260))<60]);r=min((r for r in RD if r['c']=='trail' and r['l'].length>400),key=lambda r:r['l'].distance(Point(6305,4270)));o=[]
    for p in r['l'].segmentize(6).coords:
        P=Point(p[:2])
        if 4130<p[1]<4322 and R.distance(P)<7:
            c=[(x,p[1]) for x in np.arange(p[0]-26,p[0]+26,1) if 7<=R.distance(Point(x,p[1]))<8.6 and x>p[0]] or [p[:2]];o.append(min(c,key=lambda z:abs(z[0]-p[0])))
        else: o.append(p[:2])
    l=LineString(o).simplify(1.2);d=list(l.coords)
    for _ in range(2): d=[d[0]]+[z for a,b in zip(d,d[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[d[-1]]
    _o=[b for b in(r.get('br') or []) if b.distance(Point(6305,4226))>110];r['l']=LineString(d);x=r['l'].intersection(R);r['br']=_o+[substring(r['l'],max(0,r['l'].project(Point(u.coords[0]))-3),r['l'].project(Point(u.coords[-1]))+3) for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>1];r['bt']=[]
    print('red bridge',[round(b.length) for b in r['br']])
@fix(749)
def _():                                                  # the arch bridge stands over a wadi: dry, stony, wet only after rain
    P=[(15745,7075),(15775,7150),(15752,7225),(15792,7300),(15770,7380),(15812,7455),(15790,7530)];d=list(P)
    for _ in range(3): d=[d[0]]+[z for a,b in zip(d,d[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[d[-1]]
    l=LineString(d);f=lambda w:unary_union([Point(l.interpolate(s)).buffer(max(1.5,w*(1+.3*math.sin(s/31)+.18*math.sin(s/11+1))*min(1,(s+8)/90,(l.length-s+8)/90))) for s in np.arange(0,l.length,5)]).buffer(3).buffer(-3)
    ar('sandp',f(24),pri=.6);ar('shingle',f(11),pri=.7);R=_r3.Random(749)
    for s in np.arange(12,l.length-10,9): p=l.interpolate(s);k=R.choice(['rock','rock','shrub','rock','palm']);pt(k,p.x+R.choice([-1,1])*R.uniform(20,27),p.y+R.uniform(-4,4),R.random()*6,R.uniform(.7,1.2))
@fix(481)
def _():                                                  # no brook runs over a paved yard: the yard ends at the bank
    R=[u for g in C9['RIVS'] for u in poly(g)]+[l['l'].buffer(1.8) for l in LN if l['k'] in('canal','brook','stream') and l['l'].length>30];T=STRtree(R);bad=[]
    for a in list(AR):
        if a['k'] not in('yard','court','court_d','asphalt','gravel','gravelc','plaza','sandlot','parking','platform','shingle') or a.get('pri')==.7 or a['g'].geom_type!='Polygon' or a['g'].area<250: continue
        X=[R[i] for i in T.query(a['g'],predicate='intersects') if R[i].intersection(a['g']).area>12]
        if not X: continue
        K=[u for u in poly(a['g'].difference(unary_union(X).buffer(2.6))) if u.area>60]
        if not K: _n6['yard wholly in the water?']+=1;continue
        K.sort(key=lambda u:-u.area);on=[u for u in K if any(b['g'].intersects(u) for b in BL if b['g'].distance(u)<1)] if len(K)>1 else K;K=on or K[:1]
        bad.append(a['g'].buffer(.5).difference(unary_union(K)));g0=a['g'];a['g']=K[0];AR.extend({**a,'g':u} for u in K[1:]);_n6['yard ends at the bank']+=1
    if bad:
        B=unary_union(bad);G=poly(B);TB=STRtree(G);PT[:]=[p for p in PT if not len(TB.query(Point(p[1],p[2]),predicate='intersects')) or p[0] in('drain','lily')]
    _rb=[r['l'].buffer(r['w']/2+.5) for r in RD if r['c'] in CAR];_rt=STRtree(_rb);PT[:]=[p for p in PT if p[0]!='sluice' or not len(_rt.query(Point(p[1],p[2]),predicate='intersects'))]
@fix(1105)
def _():                                                  # the salt works drink from the sea: a straight cut from the shore to the settling pond
    P=Point(10238,11386);l=min((l for l in LN if l['k']=='canal'),key=lambda l:l['l'].distance(Point(10252,11432)));old=l['l'];L=max(poly(C9['LAND']),key=lambda u:u.contains(P));q=shapely.shortest_line(P,L.exterior).coords[1];d=math.dist(P.coords[0],q);ux,uy=(q[0]-P.x)/d,(q[1]-P.y)/d
    n=LineString([(q[0]+ux*5,q[1]+uy*5),(q[0]*.5+P.x*.5+uy*2,q[1]*.5+P.y*.5-ux*2),(P.x-ux*12,P.y-uy*12)])
    for a in list(AR):
        if a['k'] in('water','canalw') and a['g'].area<900 and a['g'].intersection(old).length>old.length*.4: AR.remove(a)
    l['l']=n;ar('water',n.buffer(2.6,cap_style=2),m=(q[0]-ux*11,q[1]-uy*11,q[0]+ux*5,q[1]+uy*5));nopt(n.buffer(4));print('salt intake',round(d))
@fix(994)
def _():                                                  # water turns in a bend, not in a corner
    for l in LN:
        if l['k'] not in('brook','stream','canal') or l['l'].geom_type!='LineString' or l['l'].length<60: continue
        g=l['l'];b=None
        for s in np.arange(16,g.length-16,2):
            u,p,v=(g.interpolate(s+d) for d in(-6,0,6));t=abs((math.atan2(v.y-p.y,v.x-p.x)-math.atan2(p.y-u.y,p.x-u.x)+math.pi)%(2*math.pi)-math.pi)
            if .95<t<2.4 and (b is None or t>b[0]): b=(t,s)
        if b is None: continue
        s=b[1];h=min(30 if l['k']!='canal' else 14,s-1,g.length-s-1);p0,p1,p2=(g.interpolate(s+d).coords[0] for d in(-h,0,h));B=[((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in np.linspace(0,1,13)]
        if any(r['l'].distance(Point(p1))<h for r in RD): continue
        a=next((a for a in AR if a['k'] in('water','canalw') and a['g'].area<g.length*14 and a['g'].intersection(g).length>g.length*.5),None);o=substring(g,s-h,s+h);l['l']=LineString(list(substring(g,0,s-h).coords)+B[1:-1]+list(substring(g,s+h,g.length).coords))
        if a is not None:
            w=a['g'].area/g.length;K=a['g'].difference(o.buffer(w*1.3,cap_style=2)).union(LineString(B).buffer(w/2,cap_style=2)).union(Point(p0).buffer(w/2)).union(Point(p2).buffer(w/2));a['g']=max(poly(K),key=lambda u:u.area)
        nopt(LineString(B).buffer(3));_n6['corner of a brook made a bend']+=1
@fix(434)
def _():                                                  # one way into the farm by the chestnuts, not a loop round its barn
    P=Point(26345,11845);k=[r for r in RD if r['c']=='alley' and 60<r['l'].length<110 and r['l'].distance(P)<30];assert k
    for r in k: RD.remove(r)
@fix(1249)
def _():                                                  # nobody walks through the ponds of a water works: the path goes round them
    G=[a['g'] for a in AR if a['k'] in('leachpond2','clar','clar2') and a['g'].area<3000];G+=[a['g'] for a in AR if a['k']=='water' and 120<a['g'].area<1500 and any(a['g'].distance(g)<75 for g in G)];T=STRtree(G)
    for r in RD:
        if r['c'] not in FOOT: continue
        for i in T.query(r['l'],predicate='intersects'):
            g=G[i].buffer(3.2)
            if r['l'].intersection(G[i]).length<2: continue
            x=r['l'].intersection(g.exterior);S=sorted(r['l'].project(p) for p in getattr(x,'geoms',[x]) if p.geom_type=='Point')
            if len(S)<2:
                if S: s=S[0];r['l']=substring(r['l'],s,r['l'].length) if g.contains(Point(r['l'].coords[0])) else substring(r['l'],0,s)
                continue
            a,b=S[0],S[-1];E=g.exterior;u,v=E.project(r['l'].interpolate(a)),E.project(r['l'].interpolate(b));lo,hi=min(u,v),max(u,v);c1=list(substring(E,lo,hi).coords);c2=list(substring(E,hi,E.length).coords)+list(substring(E,0,lo).coords)[1:]
            if u>v: c1=c1[::-1]
            else: c2=c2[::-1]
            c=min((c1,c2),key=lambda c:LineString(c).length);r['l']=LineString(list(substring(r['l'],0,a).coords)+c[1:-1]+list(substring(r['l'],b,r['l'].length).coords)).simplify(.4);_n6['path led round a pond']+=1
print('sitefix6',len(_fx),dict(_n6),flush=True)
exec(open('/tmp/h/sitefix7.py').read(),dict(globals()))
