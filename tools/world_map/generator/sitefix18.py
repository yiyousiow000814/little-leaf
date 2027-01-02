# single places from the checking list, third part. exec'd in joints.py after sitefix17.py
from wl import LAKES as WL18
_n18=_c16.Counter();from shapely.ops import nearest_points as _np18
def cut18(r,z):                                            # takes the stretch of a way inside z away; what is left keeps its class
    m=r['l'].difference(z);p=[u for u in getattr(m,'geoms',[m]) if u.geom_type=='LineString' and u.length>6];r['l']=max(p,key=lambda u:u.length)
    for u in p:
        if u is not r['l']: RD.append(dict(r,l=u,br=[],tn=[]))
@fix(448)
def _():                                                  # the windpump and its pond stand clear of the motorway
    dx,dy=-19,5
    PT[:]=[(p[0],p[1]+dx,p[2]+dy,*p[3:]) if p[0] in('windpump','tank','trough') and math.dist(p[1:3],(26770,9012))<25 else p for p in PT]
    for a in AR:
        if a['k'] in('water','gravelc','court','yard') and a['g'].area<900 and a["g"].distance(Point(26770,9012))<14: a['g']=shapely.affinity.translate(a['g'],dx,dy)
    for q in W['pois']:
        if q['n'].startswith('鹿鸣原风车井'): q['x']+=dx;q['y']+=dy
@fix(466)
def _():                                                  # one track through the field, not two that cross each other twice
    T=min((r for r in RD if r['c']=='track' and r['l'].length>150),key=lambda r:r['l'].distance(Point(3230,10115)));t=min((r for r in RD if r['c']=='trail'),key=lambda r:r['l'].distance(Point(3230,10105)));x=t['l'].intersection(T['l']);q=[g for g in getattr(x,'geoms',[x]) if g.geom_type=='Point']
    if len(q)>=2:
        s=sorted(t['l'].project(p) for p in q);l=t['l'];t['l']=max((substring(l,0,s[0]),substring(l,s[-1],l.length)),key=lambda u:u.length);o=min((substring(l,0,s[0]),substring(l,s[-1],l.length)),key=lambda u:u.length)
        if o.length>5: RD.append(dict(t,l=o,br=[],tn=[]))
        _n18['double track taken away']+=1
@fix(433)
def _():
    r=[r for r in RD if r['c']=='alley' and min(math.dist(r['l'].coords[0][:2],(5557,8777)),math.dist(r['l'].coords[-1][:2],(5557,8777)))<4 and r['l'].distance(Point(5571,8458))<6]
    if r: cut18(r[0],box(5500,8640,5640,8790));_n18['second way into the yard']+=1
@fix(442)
def _():
    q=(26470,9210);rd('path',[(26470,9211),(26472.5,9196)],w=4.5)
@fix(478)
def _():                                                  # flower beds do not lie on the path
    v=min((r for r in RD if r['c']=='trail'),key=lambda r:r['l'].distance(Point(9410,10680)))['l'].buffer(2.6)
    for a in AR:
        if a['k']=='flower' and a['g'].area<120 and a['g'].intersects(v): a['g']=shapely.affinity.translate(a['g'],2,-11);_n18['flower beds']+=1
@fix(483)
def _():
    n=len(RD);RD[:]=[r for r in RD if not(r['c']=='path' and r['l'].length<90 and r['l'].distance(Point(14200,10778))<4 and math.dist(r['l'].coords[0][:2],(14224,10776))<4)];_n18['zigzag in the field']=n-len(RD)
@fix(601)
def _():                                                  # top of the ski slope: a hut to eat in and the post of the ski patrol
    c=(10880+(1140-1133)/2.2,2385);x0,y0=10880+(690-679)/2.2,2385+(190-170)/2.2
    bl(x0-17,y0-3,13,8,.25,'gable','#8a4f3a','cabin',n=None,use='雪顶小食堂，热汤和烤饼');bl(x0+15,y0-6,7,5,.25,'gable','#b8402f','cabin',n=None,use='滑雪巡逻和救护站');[pt('table',x0-17+i*4-4,y0+4,.25) for i in range(3)]
    W['pois'].append(dict(i='food',n='雪顶小食堂',x=x0-17,y=y0-3,d='滑下去之前先喝一碗热汤。旁边红屋顶是滑雪巡逻队。',lv=1,set=1))
@fix(609)
def _():                                                  # a path goes round a giant stump, not through it
    ST=[p for p in PT if 'stump' in p[0] and (p[4] if len(p)>4 else 1)>=1.];ST=[p for p in ST if 'big' in p[0] or 'giant' in p[0]] or ST;T=STRtree([Point(p[1],p[2]) for p in ST]) if ST else None;print('  stumps',len(ST),set(p[0] for p in ST))
    if T is None: return
    for r in RD:
        if r['c'] not in('path','trail','track'): continue
        for i in T.query(r['l'],predicate='dwithin',distance=9):
            p=ST[int(i)];P=Point(p[1],p[2]);d=r['l'].distance(P);R=13.5
            if d>9: continue
            C_=P.buffer(R,quad_segs=10);x=r['l'].intersection(C_.exterior);g=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='Point']
            if len(g)<2: continue
            s=sorted(r['l'].project(u) for u in g);a,b=s[0],s[-1];A,B=r['l'].interpolate(a),r['l'].interpolate(b);e=C_.exterior;u,v=sorted((e.project(A),e.project(B)));w1=list(substring(e,u,v).coords);w2=list(substring(e,v,e.length).coords)+list(substring(e,0,u).coords)[1:];w=min((w1,w2),key=lambda c:LineString(c).length)
            if math.dist(w[0],(A.x,A.y))>math.dist(w[-1],(A.x,A.y)): w=w[::-1]
            r['l']=LineString(list(substring(r['l'],0,max(0,a-3)).coords)+w[1:-1]+list(substring(r['l'],min(b+3,r['l'].length),r['l'].length).coords));_n18['ways round a stump']+=1
@fix(632)
def _():
    pt('bench',5236,4581,.6);bl(5231,4577,3.4,2.8,.3,'gable','#7a5a3e','shed',use='看鸟的小木棚');nopt(Point(5233,4578).buffer(6),keep=('bench',))
@fix(658)
def _():                                                  # walkers keep to a path of their own beside the road where the lake walk meets it
    S=[r for r in RD if r['n'] and '镜湖' in r['n'] and r['c'] in('path','trail')];E=[(r,e) for r in S for e in(r['l'].coords[0][:2],r['l'].coords[-1][:2])];H=[r for r in RD if r['c'] in('hw','main','rural')];k=0
    for h in H:
        q=sorted((h['l'].project(Point(e)),e) for r,e in E if h['l'].distance(Point(e))<h['w']/2+2.5)
        for (a,p),(b,o) in zip(q,q[1:]):
            if 25<b-a<420:
                l=substring(h['l'],a,b);sd=[s for s in(1,-1) if 1];c=[l.parallel_offset(h['w']/2+4.5,s) for s in('left','right')];c=[u if u.geom_type=='LineString' else max(u.geoms,key=lambda t:t.length) for u in c];bb=[sum(b_['g'].intersects(u.buffer(1.5)) for b_ in BL if b_['g'].distance(u)<3)+sum(5 for a_ in AR if a_['k'] in('water','canalw') and a_['g'].intersects(u)) for u in c];u=c[bb.index(min(bb))];m=list(u.simplify(.4).coords)
                if math.dist(m[0],p)>math.dist(m[-1],p): m=m[::-1]
                if min(bb)<1: rd('path',[p]+m[1:-1]+[o],S[0]['n'],2.6);nopt(u.buffer(2.2));k+=1
    _n18['walk beside the road']=k
@fix(643)
def _():                                                  # the crown of the dam leads somewhere: a walk all round the lake
    f=lambda u,v:(9080+(u-679)/2.2,4395+(v-858)/2.2);e,w_=f(895,950),f(500,905);L=[u for g in [WL18] for u in getattr(g,'geoms',[g])];K=min(L,key=lambda g:g.distance(Point(f(700,770))))
    print('  lake',round(K.area));R9=K.buffer(17).buffer(-6).buffer(6).simplify(3).exterior;s=R9.project(Point(e));c=[R9.interpolate((s+i*9)%R9.length) for i in range(int(R9.length//9))]
    if c[3].x<c[0].x: c=[R9.interpolate((s-i*9)%R9.length) for i in range(int(R9.length//9))]
    B=STRtree([b['g'] for b in BL]);WY=STRtree([r['l'] for r in RD if r['c'] in('path','trail','rural','hw','lane','street') and not r.get('tn')]);o=[Point(e)]
    for i,q in enumerate(c[1:]):
        if len(B.query(q,predicate='dwithin',distance=5)): break
        o.append(q)
        if i>40 and len(WY.query(q,predicate='dwithin',distance=6)): break
        if i*9>3200 or q.distance(Point(w_))<30: break
    if len(o)>30:
        c=[(p.x,p.y) for p in o]
        for _ in range(2): c=[c[0]]+[v for a,b in zip(c,c[1:]) for v in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]]
        l=LineString(c).simplify(.4);rd('path',list(l.coords),'云影湖步道',2.4);nopt(l.buffer(2.2));_n18['lake walk, m']=round(l.length)
        for t in range(260,int(l.length)-60,380): p=l.interpolate(t);pt('bench',p.x+1.9,p.y+1.2,.5+t%3)
    b=f(468,924);rd('path',[w_,b],w=2.6)
print('sitefix18 done',dict(_n18))
@fix(800)
def _():                                                  # tea rows keep a person's width between them: where the slope steepens every other row ends
    T_=[l for l in LN if l['k']=='tea'];S=3.55;grid=_c16.defaultdict(list);o=[];L0=sum(l['l'].length for l in T_)
    for l in sorted(T_,key=lambda l:-l['l'].length):
        L=l['l'];n=max(2,int(L.length/1.4)+1);P=[L.interpolate(i/(n-1),normalized=True).coords[0] for i in range(n)];ok=[]
        for x,y in P:
            a,b=int(x//S),int(y//S);ok.append(not any((x-u)**2+(y-v)**2<S*S for i in(a-1,a,a+1) for j in(b-1,b,b+1) for u,v in grid.get((i,j),())))
        for i in range(1,n-1):                            # a single tight spot does not break a row
            if not ok[i] and ok[i-1] and ok[i+1]: ok[i]=True
        i=0;new=[]
        while i<n:
            if not ok[i]: i+=1;continue
            j=i
            while j+1<n and ok[j+1]: j+=1
            if (j-i)*L.length/(n-1)>7:
                new.append((i,j));a,b=i/(n-1)*L.length,j/(n-1)*L.length;o.append(dict(l,l=substring(L,a,b) if (i,j)!=(0,n-1) else L))
            i=j+1
        for i,j in new:
            for x,y in P[i:j+1]: grid[(int(x//S),int(y//S))].append((x,y))
    LN[:]=[l for l in LN if l['k']!='tea']+o;_n18['tea rows, km']=(round(L0/1000),round(sum(l['l'].length for l in o)/1000))
@fix(820)
def _(): pt('culvert',26062,8541,1.7)
@fix(876)
def _():                                                  # the way to the hill pond goes on along the bank to the dam and the pump house
    f=lambda u,v:(6620+(u-679)/2.2,10670+(v-514)/2.2);b=f(703,537);rd('path',[b,f(698,570),f(694,605),f(698,630),f(708,655)],w=2.2)
@fix(851)
def _(): walk17((11272,9476),(11352,9484),w=2.)          # from the listening stone to the stone circle
print('sitefix18 more',dict(_n18))
