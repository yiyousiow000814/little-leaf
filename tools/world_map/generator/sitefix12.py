# faults of the whole map found while going through the list: double ways round a pool, piers without a way, pools under streets, bare holes in the tea, stumps on paths. exec'd in joints.py after sitevary.py
_n12=collections.Counter();_l12=[]
if 'LAND' not in globals(): from wl import LAND
def _go12(p,q,w=2.6,pad=30,S=1.2,wet=False):              # shortest free way between two points
    from skimage.graph import MCP_Geometric as M;from PIL import Image as I,ImageDraw as D
    x0,y0,x1,y1=LineString([p,q]).buffer(pad).bounds;nx,ny=int((x1-x0)/S)+1,int((y1-y0)/S)+1;im=I.new('F',(nx,ny),1.);d=D.Draw(im);tr=lambda c:[((a[0]-x0)/S,(a[1]-y0)/S) for a in c];bx=box(x0,y0,x1,y1)
    def fill(gs,v):
        for g in gs:
            if g.intersects(bx):
                for u in poly(g): d.polygon(tr(u.exterior.coords),fill=v)
    fill([a['g'] for a in AR if a['k'] in('garden','jgarden','yard','court','veg','vegbed','parking','schoolyard')],5.);fill([a['g'].buffer(1) for a in AR if a['k']=='water'],-1.);fill([b['g'].buffer(w/2+.7) for b in BL if b['g'].distance(bx)<5],-1.)
    for l in LN:
        if l['k'] in('hedge','fence','lowwall','whitewall','stonewall') and l['l'].intersects(bx):
            for u in getattr(l['l'],'geoms',[l['l']]): d.line(tr(u.coords),fill=14.,width=2)
    for r in W['rails']:
        if r['l'].intersects(bx): d.line(tr(r['l'].coords),fill=-1.,width=7)
    C=np.asarray(im).copy();ij=lambda a:(min(ny-1,max(0,int((a[1]-y0)/S))),min(nx-1,max(0,int((a[0]-x0)/S))))
    for a in(p,q): i,j=ij(a);k=C[max(0,i-3):i+4,max(0,j-3):j+4];k[k<0]=4.
    try: m=M(C);m.find_costs([ij(p)],[ij(q)]);t=m.traceback(ij(q))
    except Exception: return None
    n=LineString([p]+[(x0+(j+.5)*S,y0+(i+.5)*S) for i,j in t][1:-1]+[q]).simplify(1.8);c=list(n.coords)
    for _ in range(3): c=[c[0]]+[z for a,o in zip(c,c[1:]) for z in((a[0]*.75+o[0]*.25,a[1]*.75+o[1]*.25),(a[0]*.25+o[0]*.75,a[1]*.25+o[1]*.75))]+[c[-1]]
    return LineString(c)
@fix(11)
def _():                                                  # the reed walk goes over the planks, not round the pool beside them
    PL_=[a['g'] for a in AR if a['k']=='water' and 100<a['g'].area<40000 and not a.get('brook')];PLT=STRtree(PL_)
    for a in AR:
        if a['k']!='deck' or a['g'].area<30: continue
        for u in [v for i in PLT.query(a['g'],predicate='intersects') for v in poly(a['g'].intersection(PL_[i].buffer(3)))]:
            q=list(u.minimum_rotated_rectangle.exterior.coords);d1,d2=math.dist(q[0],q[1]),math.dist(q[1],q[2]);wd,ln=min(d1,d2),max(d1,d2)
            if ln<9 or ln/max(wd,.1)<2.6: continue
            m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2);A,B=(m(q[0],q[1]),m(q[2],q[3])) if d1<d2 else (m(q[1],q[2]),m(q[3],q[0]))
            for r in RD:
                if r['c'] not in('path','trail') or r['l'].distance(Point(A))>5.5 or r['l'].distance(Point(B))>5.5: continue
                l=r['l'];s,t=l.project(Point(A)),l.project(Point(B));A_,B_=(A,B) if s<t else (B,A);s,t=min(s,t),max(s,t)
                if t-s<ln*1.04 or t-s>ln*4+40: continue
                r['l']=LineString((list(substring(l,0,s).coords) if s>.5 else [])+[A_,B_]+(list(substring(l,t,l.length).coords) if l.length-t>.5 else []));_n12['walks over the planks']+=1;break
@fix(36)
def _():                                                  # one way past a pool, not a bridge and a path round it as well: the loop goes, unless something stands on it
    V=[r for r in RD if r['c'] in('path','trail','track')];T=STRtree([r['l'] for r in V]);PO=STRtree([Point(p['x'],p['y']) for p in W['pois']]);BT_=STRtree([b['g'] for b in BL]);gone=set()
    AL=[r for r in RD if r['c']!='ghost'];AT=STRtree([r['l'] for r in AL])
    for r in V:                                            # a separate short path, both ends on the same way
        l=r['l']
        if not 12<l.length<190 or r['c']=='trail' and l.length>120: continue
        a,b=Point(l.coords[0]),Point(l.coords[-1])
        for i in T.query(l,predicate='dwithin',distance=2.6):
            o=V[i]
            if o is r or id(o) in gone or o['l'].distance(a)>2.6 or o['l'].distance(b)>2.6: continue
            s,t=o['l'].project(a),o['l'].project(b);m=abs(s-t)
            if m<9 or m>l.length*1.7+8 or max(o['l'].distance(l.interpolate(f,normalized=True)) for f in(.25,.5,.75))>42: continue
            if len(PO.query(l,predicate='dwithin',distance=9)) or len(BT_.query(l,predicate='dwithin',distance=7)): continue
            if any(AL[j] is not r and AL[j] is not o and l.distance(Point(AL[j]['l'].coords[e]))<2.6 and min(a.distance(Point(AL[j]['l'].coords[e])),b.distance(Point(AL[j]['l'].coords[e])))>3 for j in AT.query(l,predicate='dwithin',distance=2.6) for e in(0,-1)): continue
            gone.add(id(r));_n12['double ways taken away']+=1;_l12.append((round(a.x),round(a.y)));break
    RD[:]=[r for r in RD if id(r) not in gone]
    for r in RD:                                           # a loop inside one and the same path: it comes back to where it was
        if r['c'] not in('path','trail') or r.get('tn') or r['l'].length<60: continue
        for _ in range(4):
            l=r['l'];P=[l.interpolate(s).coords[0] for s in np.arange(0,l.length,3.)];hit=None;X=np.array(P)
            for i in range(0,len(P)-8):
                d=np.hypot(X[i+8:i+60,0]-X[i,0],X[i+8:i+60,1]-X[i,1]);k=np.nonzero(d<2.6)[0]
                if len(k): hit=(i,i+8+int(k[-1]));break
            if not hit: break
            i,j=hit;lp=LineString(P[i:j+1])
            if len(PO.query(lp,predicate='dwithin',distance=9)) or len(BT_.query(lp,predicate='dwithin',distance=6)): break
            r['l']=LineString(P[:i+1]+P[j+1:]).simplify(.4) if i>0 else LineString(P[j:]).simplify(.4);r['br']=[b for b in r.get('br') or [] if b.distance(r['l'])<.5 and r['l'].buffer(1).contains(b)];_n12['loops in a path']+=1;_l12.append(('loop',round(P[i][0]),round(P[i][1])))
@fix(660)
def _():                                                  # the same over several pieces of way: of two ways round one pool the one without the bridge goes
    import heapq
    for _r in range(3):
        V=[r for r in RD if r['c'] in('path','trail') and r['l'].length>1 and not r.get('tn')];L=[r['l'] for r in V];T=STRtree(L);S=[{0.,l.length} for l in L];K=[];PL=STRtree([a['g'] for a in AR if a['k']=='water' and 150<a['g'].area<30000 and not a.get('brook')]);PO=STRtree([Point(p['x'],p['y']) for p in W['pois']]);BT_=STRtree([b['g'] for b in BL])
        for i,l in enumerate(L):
            for e in(0,-1):
                p=Point(l.coords[e]);s=0. if e==0 else l.length
                for j in T.query(p,predicate='dwithin',distance=2.6):
                    if j!=i: u=round(L[j].project(p),1);S[j].add(u);K.append(((i,s),(int(j),u)))
        A=collections.defaultdict(list);G=[]
        for i,s in enumerate(S):
            s=sorted(s)
            for a,b in zip(s,s[1:]):
                if b-a>.2: G.append((i,a,b))
                A[(i,a)].append((b-a,(i,b),(i,a,b)));A[(i,b)].append((b-a,(i,a),(i,a,b)))
        for a,b in K: A[a].append((0.,b,None));A[b].append((0.,a,None))
        cut=collections.defaultdict(list);dead=set()
        for i,a,b in sorted(G,key=lambda g:-(g[2]-g[1])):
            n=b-a;g=substring(L[i],a,b);wild=6100<g.centroid.x<7600 and 14450<g.centroid.y<15400
            if not 16<n<260 or not (wild or len(PL.query(g,predicate='dwithin',distance=13))) or any(q.intersects(g) for q in V[i].get('br') or []): continue
            if len(PO.query(g.interpolate(.5,normalized=True),predicate='dwithin',distance=9)) or len(BT_.query(substring(g,min(4,n/3),max(n-4,n*2/3)),predicate='dwithin',distance=5)): continue
            lim=n*1.35+12;D={(i,a):0.};q=[(0.,(i,a))];pr={};ok=False
            while q:
                d,m=heapq.heappop(q)
                if m==(i,b): ok=True;break
                if d>D.get(m,9e9) or d>lim: continue
                for w,o,sg in A[m]:
                    if sg==(i,a,b) or sg in dead: continue
                    if d+w<D.get(o,9e9): D[o]=d+w;pr[o]=m;heapq.heappush(q,(d+w,o))
            if not ok or D[(i,b)]>lim: continue
            m=(i,b);al=[]
            while m!=(i,a): al.append(L[m[0]].interpolate(m[1]).coords[0]);m=pr[m]
            al.append(L[i].interpolate(a).coords[0])
            if len(al)>1 and Polygon(list(g.coords)+al[::1]).buffer(0).area>9000: continue
            dead.add((i,a,b));cut[i].append((a,b));_n12['second ways round a pool']+=1;_l12.append(('pool',*[round(v) for v in g.centroid.coords[0]],round(n)));break_=1
            if len(dead)>=400: break
        if not cut: break
        out=[]
        for i,r in enumerate(V):
            if i not in cut: continue
            l=L[i];k=0.;c=[]
            for a,b in sorted(cut[i]):
                if a-k>4: c.append((k,a))
                k=b
            if l.length-k>4: c.append((k,l.length))
            for a,b in c: z=substring(l,a,b);out.append({**r,'l':z,'br':[q for q in r.get('br') or [] if q.distance(z)<.3 and z.buffer(1.5).contains(q)]})
        ids={id(V[i]) for i in cut};RD[:]=[r for r in RD if id(r) not in ids]+out
@fix(33)
def _():                                                  # every pier and breakwater is reached on foot
    V=[r for r in RD if r['c'] not in('ghost','ramp','hw') and not r.get('tn') and not r.get('hwy')];T=STRtree([r['l'] for r in V]);PV=[a['g'] for a in AR if a['k'] in('quay','asphalt','plaza','walk','yard','pkwalk','boardwalk')];PT_=STRtree(PV)
    for a in AR:
        if a['k'] not in('pier','mole') or a['g'].area<60 or not a['g'].intersects(LAND.buffer(2)): continue
        g=a['g'];d=V[T.nearest(g)]['l'].distance(g)
        if d<3 or d>170 or len(PT_.query(g,predicate='dwithin',distance=1.5)): continue
        z=g.buffer(1).intersection(LAND)
        if z.is_empty: continue
        o=V[T.nearest(z)];p=shapely.shortest_line(z,o['l']).coords[0];q=o['l'].interpolate(o['l'].project(Point(p)));n=_go12(p,(q.x,q.y))
        if n is None or n.length>d*2+40 or not LAND.buffer(4).contains(n): _n12['pier stays alone']+=1;_l12.append(('pier',round(p[0]),round(p[1]),round(d)));continue
        rd('path',n,None,3.);V.append(RD[-1]);T=STRtree([r['l'] for r in V]);_n12['ways to piers']+=1;_l12.append(('to pier',round(p[0]),round(p[1])))
@fix(9)
def _():                                                  # the edge of a pool keeps clear of a street
    K=[r for r in RD if r['c'] in('street','lane','main','rural','hw','track') and not r.get('tn')];B=[r['l'].buffer(r['w']/2+(3.4 if r['c']!='track' else 1.2)) for r in K];T=STRtree(B)
    for a in AR:
        if a['k']!='water' or a.get('brook') or a.get('canal') or not 60<a['g'].area<30000: continue
        I=[i for i in T.query(a['g'],predicate='intersects') if not any(b.intersects(a['g']) for b in K[i].get('br') or [])]
        if not I: continue
        g=a['g'].difference(unary_union([B[i] for i in I])).buffer(-2).buffer(2);g=max(poly(g),key=lambda u:u.area,default=None)
        if g is not None and g.area>.55*a['g'].area and g.area<a['g'].area-1: a['g']=g;_n12['pools kept off a street']+=1
@fix(609)
def _():                                                  # stumps: a few old ones beside the paths, not a felled forest; none on a way
    R=_r3.Random(614);T=STRtree([r['l'] for r in RD if r['c']!='ghost']);o=[];k=0
    for p in PT:
        if p[0]=='stump' and 1200<p[1]<5400 and 2400<p[2]<5200:
            k+=1
            if k%4 or len(T.query(Point(p[1],p[2]),predicate='dwithin',distance=16)): o.append((R.choice(('fall','mushlog','round')),p[1]+R.uniform(16,26)*(1 if k%2 else -1),p[2]+R.uniform(8,16),R.uniform(0,6),1. if k%3 else .8));_n12['stumps given back to the forest']+=1;continue
        o.append(p)
    PT[:]=o
@fix(802)
def _():                                                  # the bare rocks in the tea are a copse on an outcrop, with an edge of trees and boulders instead of a cut-out square
    U=unary_union([a['g'] for a in AR if a['k'] in('teab','tea')]).buffer(6).buffer(-6);R=_r3.Random(802);wt=[r['l'].buffer(r['w']/2+2.4) for r in RD if r['c']!='ghost'];T=STRtree(wt);BT_=STRtree([b['g'].buffer(3) for b in BL]);WS=STRtree([a['g'].buffer(1) for a in AR if a['k'] in('water','yard','court','plaza')])
    for u in poly(U):
        for h in u.interiors:
            g=Polygon(h)
            if not 500<g.area<16000: continue
            _n12['copses in the tea']+=1;x0,y0,x1,y1=g.bounds
            for _ in range(int(g.length/3.2)):
                q=g.exterior.interpolate(R.random(),normalized=True);d=abs(R.gauss(0,4.5))-1.5;c=g.centroid;h_=math.hypot(c.x-q.x,c.y-q.y) or 1;P=Point(q.x+(c.x-q.x)/h_*d,q.y+(c.y-q.y)/h_*d)
                if any(len(t.query(P,predicate='intersects')) for t in(T,BT_,WS)): continue
                pt(R.choice(('round','round','round','pine','bush','stone','rocks')),P.x,P.y,R.uniform(0,6),R.uniform(.75,1.35))
            for _ in range(int(g.area/220)):
                P=Point(R.uniform(x0,x1),R.uniform(y0,y1))
                if g.contains(P) and not any(len(t.query(P,predicate='intersects')) for t in(T,BT_,WS)): pt(R.choice(('round','stone','rocks','fern','bush')),P.x,P.y,R.uniform(0,6),R.uniform(.7,1.2))
@fix(57)
def _():                                                  # crowns of trees do not lie on roofs
    KD=('redmaple','sakura','round','ginkgo','pine','jpine','cloudtree','birch','olive','palm');RR=dict(palm=2.2,pine=1.8,jpine=1.8);B=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];T=STRtree(B);RT_=STRtree([r['l'].buffer(r['w']/2-.2) for r in RD if r['c'] in('street','main','lane','rural')]);o=[]
    for p in PT:
        if p[0] in KD:
            P=Point(p[1],p[2]);need=RR.get(p[0],2.5)*(p[4] if len(p)>4 else 1)*.72;I=T.query(P,predicate='dwithin',distance=need)
            if len(I):
                g=min((B[i] for i in I),key=lambda g:g.distance(P));q=g.exterior.interpolate(g.exterior.project(P)) if g.geom_type=='Polygon' else P;d=g.distance(P)
                if d>.05:
                    m=need-d;n=Point(P.x+(P.x-q.x)/d*m,P.y+(P.y-q.y)/d*m)
                    if m<2.2 and not len(T.query(n,predicate='dwithin',distance=need*.8)) and not len(RT_.query(n,predicate='intersects')): o.append((p[0],n.x,n.y,*p[3:]));_n12['trees moved off a roof']+=1;continue
                if len(p)>4 and p[4]>.75 and d>1.: o.append((*p[:4],p[4]*.72,*p[5:]));_n12['trees pruned']+=1;continue
                _n12['trees on a roof gone']+=1;continue
        o.append(p)
    PT[:]=o
@fix(576)
def _():                                                  # nets and racks in the sea leave a channel to the pier
    P=[a['g'].buffer(16) for a in AR if a['k']=='pier'];n=len(LN);print('  sea farms',collections.Counter(p[0] for p in PT if math.dist((p[1],p[2]),(20360,13440))<70),collections.Counter(l['k'] for l in LN if l['l'].distance(Point(20360,13440))<60),collections.Counter(a['k'] for a in AR if a['g'].distance(Point(20360,13440))<60))
@fix(129)
def _():                                                  # 落花寺: the steps lead up to the gate
    r=road('花瓣石阶',(21448,12355));e=min((0,-1),key=lambda e:Point(r['l'].coords[e]).distance(Point(21452,12338)));c=list(r['l'].coords);g=(21452.5,12339.);r['l']=LineString([g]+c) if e==0 else LineString(c+[g])
print('sitefix12',dict(_n12),_l12[:70])
