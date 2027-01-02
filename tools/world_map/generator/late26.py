# the open places of the checking list after version da39. exec'd by mend17.py after late25.py
_N=collections.Counter()
def _l26(no):
    def f(fn):
        try: fn()
        except Exception: print('late26',no,'failed',_tl.format_exc()[-350:],flush=True)
        return fn
    return f
_xy=lambda l:[p[:2] for p in l.coords]
@_l26(155)
def _():
    r=_road((20479,13000),(20631,12974),'steps');c=_xy(r['l']);e=0 if math.dist(c[0],(20631,12974))<5 else -1;c=[(20635.4,12970.6)]+c if e==0 else c+[(20635.4,12970.6)];r['l']=LineString(c);_N['steps up to the hut']+=1
    U=LineString([(20629,12974),(20635.4,12970.6)]).buffer(2.2)
    for l in list(LN):
        if l['k']=='tea' and l['l'].intersects(U):
            LN.remove(l)
            for q in _line(l['l'].difference(U)): LN.append(dict(l,l=q))
@_l26(464)
def _():                                                   # the alley goes round the land end of the slipway
    r=_road((3376,10366),(3338,10165),'alley');c=_xy(r['l']);i=min(range(len(c)),key=lambda i:math.dist(c[i],(3441,10374)));j=min(range(len(c)),key=lambda i:math.dist(c[i],(3464,10281)));m=[(3455,10376),(3468,10376.5),(3480,10373),(3486.5,10364),(3486,10351),(3479,10336),(3470.5,10318),(3466,10300)]
    n=c[:i+1]+m+c[j:] if i<j else c[:j+1]+m[::-1]+c[i:];r['l']=LineString(n);_clear(LineString(m).buffer(2.4),('bench',));_N['alley round the slipway']+=1
@_l26(393)
def _():
    for a,b in(((16814,7885),(16830,7901)),((16801,7926),(16831,7900))):
        r=_road(a,b,'path')
        if r['l'].length<60: RD.remove(r);_N['spare ways to the hay barn gone']+=1
@_l26(429)
def _():
    a=min((a for a in AR if a['k']=='farm'),key=lambda a:a['g'].distance(Point(10420,8715)));g=a['g'];R=[r['l'] for r in RD if r['c'] in('track','lane','rural','main','street') and r['l'].distance(g)<420 and r['l'].centroid.x>10360]
    e=nearest_points(g,min(R,key=lambda l:l.distance(g)))[0];l=_join5(e)
    if l is not None: _N['way to the field east of the motorway']+=1
@_l26(458)
def _():                                                   # the old strip between the olive rows is planted again
    S=box(15140,9590,15350,9730);F=[a for a in AR if a['k'].startswith('fr_') and a['g'].intersects(S)];U=unary_union([a['g'].buffer(0) for a in F]);G=U.buffer(7).buffer(-7).difference(U).intersection(S).difference(unary_union([r['l'].buffer(r['w']/2+1.6) for r in RD if r['l'].intersects(S)]))
    for q in _poly(G.buffer(-.3).buffer(.3)):
        if q.area<25: continue
        a=max(F,key=lambda a:a['g'].buffer(1).intersection(q).area);n=a['g'].union(q.buffer(.4));n=n.buffer(.6).buffer(-.6)
        if n.geom_type=='Polygon': a['g']=n;_N['strip in the orchard planted']+=1
@_l26(508)
def _():                                                   # the spring lies out in the meadow, not against the houses
    H=Point(26110,12214);b=min((l for l in LN if l['k'] in('brook','drain') and min(Point(l['l'].coords[0]).distance(H),Point(l['l'].coords[-1]).distance(H))<14),key=lambda l:l['l'].distance(H));c=b['l'];h0=Point(c.coords[0]).distance(H)<Point(c.coords[-1]).distance(H);b['l']=substring(c,22,c.length) if h0 else substring(c,0,c.length-22);n=Point(b['l'].coords[0 if h0 else -1])
    cut=substring(c,0,21) if h0 else substring(c,c.length-21,c.length)
    for a in list(AR):
        if a['k'] in('water','mossbed') and a['g'].distance(cut)<2 and a['g'].area<60000:
            g=a['g'].difference(cut.buffer(5.4,cap_style=2)).difference(Point(cut.coords[0 if h0 else -1]).buffer(9));q=_poly(g)
            if q and max(q,key=lambda q:q.area).area>30: a['g']=max(q,key=lambda q:q.area)
            else: AR.remove(a)
    PT[:]=[p for p in PT if not(p[0] in('reeds','reed','rock','rocks','fern','stone','lily') and cut.distance(Point(p[1:3]))<8)]
    AR.append(dict(k='water',g=_afl.rotate(_afl.scale(n.buffer(1),4.2,3),35),small=1));PT.extend([('reeds',n.x+4,n.y-2,0,1),('rocks',n.x-3.6,n.y-2.4,1,.9),('fern',n.x+1,n.y-4.4,0,1),('rock',n.x+3.4,n.y+3,2,.8)]);_N['spring moved into the meadow']+=1
@_l26(797)
def _():
    n=(10306,8438);AR.append(dict(k='water',g=_afl.rotate(_afl.scale(Point(n).buffer(1),6.5,4.4),-40),small=1));PT.extend([('reeds',n[0]+6.4,n[1]-2.4,0,1.1),('rocks',n[0]+2,n[1]-6,.6,1),('rock',n[0]+6,n[1]+3.6,2,.9),('fern',n[0]-3,n[1]-5.6,0,1.1),('reeds',n[0]-6.4,n[1]-1,2,.9)]);_N['spring dressed']+=1
@_l26(725)
def _():                                                   # a brook does not fork downhill
    b=min((l for l in LN if l['k']=='brook' and l['l'].length<160),key=lambda l:Point(l['l'].coords[-1]).distance(Point(23750,6485)));w=b['l'].buffer(6);LN.remove(b)
    AR[:]=[a for a in AR if not(a['k'] in('water','gravel') and a['g'].area<420 and a['g'].intersection(w).area>.45*a['g'].area)];PT[:]=[p for p in PT if not(p[0] in('reeds','reed','culvert','rocks','rock','fern') and b['l'].distance(Point(p[1:3]))<5)];_N['second arm of a brook gone']+=1
@_l26(855)
def _():
    L=[l for l in LN if l['k']=='lowwall' and l['l'].distance(Point(11340,9150))<190 and l['l'].length>15];n=0
    for i,a in enumerate(L):
        for b in L[i+1:]:
            pq=[(math.dist(p,q),p,q,e,f) for e,p in((0,a['l'].coords[0]),(-1,a['l'].coords[-1])) for f,q in((0,b['l'].coords[0]),(-1,b['l'].coords[-1]))];d,p,q,e,f=min(pq,key=lambda t:t[0])
            if not .05<d<14: continue
            m=((p[0]+q[0])/2,(p[1]+q[1])/2)
            for l,k in((a,e),(b,f)):
                c=_xy(l['l']);c=c[1:] if k==0 and len(c)>2 else c[:-1] if len(c)>2 else c;l['l']=LineString([m]+c if k==0 else c+[m])
            n+=1
    _N['field wall joined up']+=n
@_l26(894)
def _():
    r=_road((16283,10604),(16247,10698),'alley');c=_xy(r['l']);k=min(range(len(c)),key=lambda i:math.dist(c[i],(16267,10645)));k2=c[k:] if math.dist(c[0],(16283,10604))<6 else c[:k+1][::-1];r['l']=LineString([(16272.6,10601),(16277.6,10612),(16280.6,10620.5),(16279.4,10628),(16273,10636.5)]+k2)
    if r.get('br'): print('  894 br',[str(u)[:120] for u in r['br']]);x=r['l'].intersection(LineString([(16255,10635),(16268,10625),(16277,10618),(16288,10611),(16298,10604)]));q=x if x.geom_type=='Point' else x.representative_point();s=r['l'].project(q);r['br']=[substring(r['l'],max(0,s-5.2),s+5.2)]
    r.pop('bk',None);_N['farm bridge straight over the brook']+=1
@_l26(1003)
def _():                                                   # the mine track runs round the pit, not across its steps
    Q=max((a for a in AR if a['k']=='quarry' and a['g'].distance(Point(13880,5215))<90),key=lambda a:a['g'].area)['g'].buffer(5.5).simplify(1);r=next(r for r in W['rails'] if r.get('n') is None and 160<r['l'].length<180 and r['l'].distance(Point(13880,5240))<50)
    l=r['l'];x=l.intersection(Q.exterior);p=[l.project(q) for q in getattr(x,'geoms',[x])]
    print('  1003',len(p),[round(v) for v in p],round(l.length),'ends in pit',Q.contains(Point(l.coords[0])),Q.contains(Point(l.coords[-1])))
    ring=LineString(Q.exterior.coords);a=min(p) if not Q.contains(Point(l.coords[0])) else 0;b=max(p) if not Q.contains(Point(l.coords[-1])) else l.length
    A,B=ring.project(l.interpolate(a)),ring.project(l.interpolate(b));u=substring(ring,min(A,B),max(A,B));v=LineString(list(substring(ring,max(A,B),ring.length).coords)+list(substring(ring,0,min(A,B)).coords)[1:]);m=u if u.length<v.length else v;c=_xy(m)
    if math.dist(c[0],l.interpolate(a).coords[0][:2])>math.dist(c[-1],l.interpolate(a).coords[0][:2]): c=c[::-1]
    n=([*_xy(substring(l,0,a))] if a>1 else [])+c+([*_xy(substring(l,b,l.length))] if b<l.length-1 else []);n=LineString(n).simplify(1.5)
    for _ in range(3):
        c=_xy(n);n=LineString([c[0]]+[z for p,q in zip(c,c[1:]) for z in((.75*p[0]+.25*q[0],.75*p[1]+.25*q[1]),(.25*p[0]+.75*q[0],.25*p[1]+.75*q[1]))]+[c[-1]])
    r['l']=n;[r.pop(k,None) for k in('br','tn','bk','cu','vs','vz','vg','vk')];_clear(n.buffer(3),('lamp',));_N['mine track round the pit']+=1
@_l26(1142)
def _():
    r=_road((16357,13377),(16022,13202),'path');c=_xy(r['l']);t=_road((16305,13299),(16312,13376),'trail');k=[p for p in c if p[0]<16308]
    if len(k)>1: e=t['l'].coords[-1][:2] if math.dist(t['l'].coords[-1][:2],(16312,13376))<4 else t['l'].coords[0][:2];r['l']=LineString([e,*k] if c[0][0]>16308 else [*k,e]);_N['one way into the square of the lighthouse']+=1
@_l26(1321)
def _():
    t=_road((7052,8263),(7145,8026),'trail');k=_road((7069,8272),(7168,8103),'track');c=_xy(t['l']);c=c if math.dist(c[0],(7052,8263))<9 else c[::-1];l=LineString(c);s=next(s for s in range(60,int(l.length),2) if l.interpolate(s).distance(k['l'])>17 and s>95);s=min(range(90,170,2),key=lambda s:l.interpolate(s).distance(k['l'])) if s is None else s
    a=l.interpolate(s);q=k['l'].interpolate(k['l'].project(a)+0);z=l.interpolate(min(l.length,s+26));old=substring(l,0,s);t['l']=LineString([(q.x,q.y),((q.x+a.x)/2+(z.x-a.x)*.35,(q.y+a.y)/2+(z.y-a.y)*.35),(z.x,z.y),*_xy(substring(l,min(l.length,s+27),l.length))])
    W9=[a for a in AR if a['k']=='wheat' and a['g'].distance(old)<5];O=old.buffer(5)
    big=max(W9,key=lambda a:a['g'].intersection(O.buffer(4)).area);R9=unary_union([r['l'].buffer(r['w']/2+1.6) for r in RD if r['l'].distance(a)<220]);n=unary_union([big['g'],O.difference(R9).difference(unary_union([a['g'].buffer(1.2) for a in W9 if a is not big]))]).buffer(1).buffer(-1);n=max(_poly(n),key=lambda q:q.area);big['g']=n;_N['second track through the wheat gone']+=1
@_l26(1322)
def _():
    b=min((b for b in BL if '水门边的塔' in str(b.get('use'))),key=lambda b:b['g'].centroid.distance(Point(14339.5,7777.9)));BL.remove(b)
    for b in BL:
        if '水门边的塔' in str(b.get('use')) and b['g'].centroid.distance(Point(14336,7792.5))<4: b['use']='城墙上的塔，从墙头的步道进去，看得见整片沙丘';_N['one tower on the wall']+=1
@_l26(1323)
def _():
    P=min((p for p in PT if p[0] in('well','shaft','qanat','kariz') or 'shaft' in p[0]),key=lambda p:math.dist(p[1:3],(13740,7470)))
    for q in W['pois']:
        if q.get('n')=='坎儿井': print('  1323 shaft',P[0],round(P[1]),round(P[2]));math.dist(P[1:3],(13740,7491))<160 and q.update(x=round(P[1],1),y=round(P[2],1));_N['mark on the shaft']+=1
@_l26(267)
def _():                                                   # the foot bridge led from grass to grass, with a zebra close by
    n=len(BL);BL[:]=[b for b in BL if b.get('n')!='镜湖天桥'];PT[:]=[p for p in PT if not(p[0] in('fbstair','fblift') and math.dist(p[1:3],(7839,5110))<18)];AR[:]=[a for a in AR if not(a['k']=='pkwalk' and a['g'].area<80 and a['g'].distance(Point(7839,5112))<14)];_N['foot bridge nobody needs gone']+=n-len(BL)
    for k in('pois','labels'): W[k][:]=[q for q in W[k] if '镜湖天桥' not in str(q)]
@_l26(363)
def _():                                                   # a real gate for the coaches between the inn and the stable
    l=LineString([(5111,7463),(5133,7482)]);cut=LineString([(5116.5,7462.5),(5140,7480.5)]).buffer(0)
    b=min((b for b in BL if b.get('use')=='马厩' or b.get('n')=='马厩'),key=lambda b:b['g'].centroid.distance(Point(5137,7486)));u=(math.cos(2.5096+1.5708),math.sin(2.5096+1.5708));q=b['parts'][0]
    c=b['g'].centroid;far=max(b['g'].exterior.coords,key=lambda p:math.dist(p[:2],(5126,7474)));d=((far[0]-5129.5)/math.dist(far,(5129.5,7476)),(far[1]-7476)/math.dist(far,(5129.5,7476)));ax=max((u,(-u[0],-u[1])),key=lambda v:v[0]*d[0]+v[1]*d[1]);mv=3.2
    q=(q[0]+ax[0]*mv,q[1]+ax[1]*mv,q[2],q[3]-2*mv,*q[4:]);b['parts']=[q];b['g']=_afl.translate(_afl.rotate(box(-q[2]/2,-q[3]/2,q[2]/2,q[3]/2),q[4],origin=(0,0),use_radians=True),q[0],q[1])
    r=_road((5101,7454),(5118,7470),'lane');e=(5130.5,7474.8);AR.append(dict(k='gravelc',g=LineString([(5114,7466.5),e,(5140,7480)]).buffer(3.1,cap_style=2,join_style=1),pri=2.5));PT.extend([('woodpost',5122.8,7475.4,.6,1.2),('woodpost',5120.2,7470.2,.6,1.2),('lantern',5122,7477,0,1),('trough',5142,7484,.6,1)]);_N['gate for the coaches']+=1
@_l26(1149)
def _():                                                   # the cabins along 环岛路: every one its own roof
    H=[b for b in BL if b['k'] in('hut','cabin','house') and b['g'].centroid.distance(Point(6900,15300))<1500 and b.get('parts')];H.sort(key=lambda b:(b['g'].centroid.y,b['g'].centroid.x));C9=('#c98a3e','#5f94a8','#b5694a','#7d9b5e','#d9b45a','#8d7bb0','#c2756b','#4f8a7d');last={}
    T=STRtree([b['g'].centroid for b in H])
    for i,b in enumerate(H):
        near={last[int(j)] for j in T.query(b['g'].centroid.buffer(75),predicate='intersects') if int(j) in last};c=next((c for c in C9[(i*3)%8:]+C9[:(i*3)%8] if c not in near),C9[i%8]);last[i]=c;b['parts']=[(*q[:6],c,*q[7:]) for q in b['parts']];_N['island cabins painted']+=1
@_l26(65)
def _():
    def rn(o):
        if isinstance(o,str): return o.replace('高架下','站西') if '高架下' in o else o
        if isinstance(o,tuple): return tuple(rn(v) for v in o) if any(isinstance(v,str) and '高架下' in v for v in o) else o
        return o
    for K in('roads','blds','labels','pois','areas'):
        for q in W[K]:
            for k in list(q):
                v=rn(q[k])
                if v is not q[k]: q[k]=v;_N['lanes renamed']+=1
@_l26(40)
def _():                                                   # the mouth of a culvert where a brook goes under the old road
    r=min((r for r in RD if r['c'] in('hw','main','rural') and r.get('n')=='南线公路'),key=lambda r:r['l'].distance(Point(6390,10555)));b=min((l for l in LN if l['k'] in('brook','canal','drain')),key=lambda l:l['l'].distance(Point(6390,10555)));N9=[q['l'].buffer(q['w']/2+.5) for q in RD if q['l'].distance(Point(6390,10555))<60 and q['c'] in('hw','main','rural','lane')];U=unary_union(N9);x=b['l'].intersection(U.boundary)
    for q in getattr(x,'geoms',[x]):
        if q.geom_type!='Point' or q.distance(Point(6390,10555))>70 or any(p[0]=='culvert' and math.dist(p[1:3],(q.x,q.y))<6 for p in PT): continue
        s=b['l'].project(q);a,c=b['l'].interpolate(max(0,s-1)),b['l'].interpolate(s+1);PT.append(('culvert',q.x,q.y,math.atan2(c.y-a.y,c.x-a.x),1.25));_N['mouths of culverts']+=1
@_l26(64)
def _():                                                   # the tip between a brook and the river is worn round
    P=Point(25845,10940);G=[a['g'].buffer(0) for a in AR if a['k']=='water' and a['g'].distance(P)<30]+[g for g in _p5.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] if g.distance(P)<30];U=unary_union(G).intersection(P.buffer(60));v=U.buffer(7).buffer(-7).difference(U).intersection(P.buffer(24))
    for q in _poly(v.buffer(.35)):
        if q.area>2: AR.append(dict(k='water',g=q,brook=1));_N['tip at the mouth of the brook worn round']+=1
@_l26(1188)
def _():                                                   # the cables from both sides end at the busbars of the substation
    for l in LN:
        if l['k'] in('hv','seacable'):
            c=_xy(l['l'])
            for e in(0,-1):
                if 6<math.dist(c[e],(20963,7597))<75: c=[(20963,7597)]+c if e==0 else c+[(20963,7597)];l['l']=LineString(c);_N['cable led to the substation']+=1;break
@_l26(398)
def _(): n=len(PT);PT[:]=[p for p in PT if not(p[0]=='hedge' and 17160<p[1]<17190 and 8120<p[2]<8192 and Point(p[1:3]).distance(Point(17177,8160))<36)];_N['spare hedge at the brook']+=n-len(PT)
@_l26(643)
def _():
    a=_road((9178,4437),(9014,4375),'path');b=_road((9014,4375),(8999,4415),'path');c=_xy(a['l']);e=0 if math.dist(c[0],(9014,4375))<2 else -1;c=c if e else c[::-1]
    while len(c)>2 and math.dist(c[-1],(9014,4375))<20: c.pop()
    d=[c[-1],(9005.5,4376),(9007.5,4386),(9004.5,4401),(8999,4415)];b['l']=LineString(d);a['l']=LineString(c);_N['lake walk led on to the dam']+=1
    F=W['surf']['f'];Z=box(8996,4362,9026,4416);o=[g for g in F if g.intersects(Z)];nw=unary_union([a['l'].buffer(1.5),b['l'].buffer(1.5)])
    F[:]=[g for g in F if not g.intersects(Z)]+[q for q in _poly(unary_union([g.difference(Z) for g in o]+[nw.intersection(Z)]).buffer(.4).buffer(-.4)) if q.area>3]
    S=W['surf']
    for K in('ed','mo'): S[K][:]=[g for g in S[K] if not(hasattr(g,'within') and g.within(Z))]
@_l26(1264)
def _():
    from shapely import affinity as _aff5                                                   # the dry river comes out of the sand and dies away in it
    f=lambda k:min((a for a in AR if a['k']==k and a['g'].area>5000),key=lambda a:a['g'].distance(Point(15770,7300)))
    sa,sh=f('sandp'),f('shingle');z=sa['g'];E=[min(z.exterior.coords,key=lambda p:p[1]),max(z.exterior.coords,key=lambda p:p[1])]
    fan=[_aff5.scale(Point(x+dx,y+dy).buffer(1,12),w,h) for (x,y,*_q),s1 in zip(E,(-1,1)) for dx,dy,w,h in((0,-s1*8,30,34),(17,s1*22,19,24),(-19,s1*17,17,20),(2,s1*38,13,17))]
    sa['g']=max(_poly(unary_union([z.buffer(5)]+fan).buffer(9).buffer(-15).buffer(6)),key=lambda q:q.area)
    x0,y0,x1,y1=sh['g'].bounds;sh['g']=max(_poly(sh['g'].intersection(box(x0-9,y0+26,x1+9,y1-26)).buffer(-2.5).buffer(6).buffer(-3.5)),key=lambda q:q.area);g=sh['g']
    b=g.bounds;rr=_r5.Random(1264);E=[p for p in g.exterior.coords]
    for t in(min(E,key=lambda p:p[1]),max(E,key=lambda p:p[1])):
        s=-1 if t[1]<7300 else 1
        for i in range(26): d=rr.uniform(-4,34);PT.append((rr.choice(('pebbles','stone','pebbles','rock')),t[0]+rr.gauss(0,3+d*.22),t[1]+s*d,rr.uniform(0,6),rr.uniform(.35,.8)))
        for i in range(3): PT.append(('shrub',t[0]+rr.uniform(-14,14),t[1]+s*rr.uniform(4,30),rr.uniform(0,6),rr.uniform(.7,1.1)))
    _N['dry river runs out in the sand']+=1
@_l26(26110)
def _():                                                   # a farm way ends in the yard: it does not run round it, and no hedge grows through it
    from shapely.strtree import STRtree as _T
    from shapely.ops import nearest_points as _np
    from shapely.prepared import prep as _pp
    Y=[a['g'] for a in AR if a['k']=='yard' and 200<a['g'].area<4000];T=_T([r['l'] for r in RD]);n=0;h0=len(PT);gone=set()
    B=[b['g'] for b in BL];TB=_T(B)
    for y in Y:
        z=y.buffer(8);I=[int(i) for i in T.query(z) if id(RD[int(i)]) not in gone and RD[int(i)]['c'] in('track','path')];ends=[]
        for i in I:
            r=RD[i];l=r['l']
            if l.length<20 or r.get('un') or r.get('ov') or not l.intersects(z): continue
            c=_xy(l);a,b=Point(c[0]),Point(c[-1])
            if l.within(z) and a.distance(y)<5 and b.distance(y)<5: gone.add(id(r));ends+=[a,b];n+=1;continue
            for e in(0,-1):
                q=c if e==0 else c[::-1]
                if Point(q[0]).distance(y)>5: continue
                d=0;k=0
                while k<len(q)-2 and Point(q[k+1]).distance(y)<7: d+=math.dist(q[k],q[k+1]);k+=1
                if d>14 and k<len(q)-2 and LineString(q[k:]).length>12:
                    o=_np(y,Point(q[k]))[0];p=Point(q[k]);v=max(.1,o.distance(p));t=(o.x+(o.x-p.x)/v*1.2,o.y+(o.y-p.y)/v*1.2)
                    if any(B[int(u)].distance(LineString([q[k],t]))<1.6 for u in TB.query(LineString([q[k],t]).buffer(2))):
                        m=max([u for u in range(k) if y.contains(Point(q[u]))],default=0)
                        if m<3: continue
                        q=q[m:]
                    else: q=[t]+q[k:];ends.append(Point(c[e]));c=q if e==0 else q[::-1];r['l']=LineString(c);n+=1
        for p in ends:
            for i in I:
                r=RD[i]
                if id(r) in gone: continue
                c=_xy(r['l'])
                for e in(0,-1):
                    g=Point(c[e]);d=g.distance(y)
                    if g.distance(p)<4 and .4<d<7:
                        o=_np(y,g)[0];t=(o.x+(o.x-g.x)/d,o.y+(o.y-g.y)/d);c=[t]+c if e==0 else c+[t];r['l']=LineString(c)
    RD[:]=[r for r in RD if id(r) not in gone];_N['ways that ran round a yard']+=n
    TY=_T(Y);YB=[y.buffer(-.8) for y in Y]
    def bad(p): q=Point(p[1:3]);return any(YB[int(i)].contains(q) for i in TY.query(q)) or any(B[int(i)].distance(q)<.6 for i in TB.query(q.buffer(.6)))
    PT[:]=[p for p in PT if not(p[0]=='hedge' and bad(p))];_N['hedge plants out of yards and houses']+=h0-len(PT)
@_l26(26128)
def _():                                                   # a paved ring round a farm goes: the yard itself is the way through, and grows over the ring
    m=W['surf']['m']
    for x,y in((26110,6924),(7631,8331),(6008,8933),(27088,8670),(15768,11125),(7053,8509)):
        P=Point(x,y);Y=min((a for a in AR if a['k']=='yard'),key=lambda a:a['g'].distance(P));z=Y['g'].buffer(13)
        go=[r for r in RD if r['c']=='lane' and r['l'].within(z)]
        if not go: continue
        L=unary_union([r['l'] for r in go]);R=L.buffer(5.2);ids={id(r) for r in go};RD[:]=[r for r in RD if id(r) not in ids]
        cut=lambda g,k:[q for q in getattr(g.difference(R),'geoms',[g.difference(R)]) if not q.is_empty and(q.area>k if k else q.length>1.5)] if hasattr(g,'intersects') and g.intersects(R) else [g]
        for k in m: m[k][:]=[q for g in m[k] for q in(cut(g,6) if g.distance(P)<70 else [g])]
        W['surf']['w'][:]=[q for g in W['surf']['w'] for q in(cut(g,6) if g.distance(P)<70 else [g])]
        for K in('ed','mo','mk'): W['surf'][K][:]=[q for g in W['surf'][K] for q in(cut(g,0) if hasattr(g,'distance') and g.distance(P)<70 else [g])]
        new=[]
        for a in AR:
            if a['k']=='walk' and a['g'].distance(P)<70 and a['g'].intersects(R): new+=[dict(a,g=q) for q in cut(a['g'],6)]
            else: new.append(a)
        AR[:]=new;g=max(_poly(unary_union([Y['g'],L.buffer(4.6)]).buffer(3).buffer(-5).buffer(2)),key=lambda q:q.area);Y['g']=Polygon(g.exterior)
        PT[:]=[p for p in PT if not(p[0]=='lamp' and R.contains(Point(p[1:3])))];_N['paved ring round a farm gone']+=1
@_l26(7040)
def _():
    n=len(RD);Y=[min((a for a in AR if a['k']=='yard'),key=lambda a:a['g'].distance(Point(p)))['g'].buffer(3) for p in((26110,6924),(7631,8331),(6008,8933),(27088,8670),(15768,11125),(7053,8509))]
    RD[:]=[r for r in RD if not(r['c'] in('path','track') and(any(r['l'].within(y) for y in Y) or r['l'].length<34 and r['l'].distance(Point(7030,8517))<2))];_N['spare bits of path at the farms']+=n-len(RD)
@_l26(6122)
def _():
    y=min((a['g'] for a in AR if a['k']=='yard'),key=lambda g:g.distance(Point(6115,8635)))
    for r in RD:
        if r['c'] in('track','path') and r['l'].distance(Point(6138.5,8638))<2.5 and r['l'].length>90:
            c=_xy(r['l']);e=0 if math.dist(c[0],(6134,8646))<5 else -1;c=c if e==0 else c[::-1]
            i=max(u for u in range(len(c)) if y.contains(Point(c[u])));r['l']=LineString(c[i:]);_N['ways that ran round a yard']+=1
@_l26(666)
def _():                                                   # the north shore tunnel goes on under the brook: water does not run through a cutting
    from shapely.ops import substring as _ss
    r=min(W['rails'],key=lambda r:r['l'].distance(Point(8653,5500)));l=r['l'];b=1096
    f=lambda g:sorted((l.project(Point(g.coords[0])),l.project(Point(g.coords[-1]))))
    for i,g in enumerate(r['tn']):
        u=f(g)
        if abs(u[1]-1044)<6: r['tn'][i]=_ss(l,u[0],b);_N['tunnel goes on under the brook']+=1
    for i,g in enumerate(r['cu']):
        u=f(g)
        if abs(u[0]-1044)<6: r['cu'][i]=_ss(l,b,u[1])
    for i,v in enumerate(r['vs']):
        if 1040<v<b: r['vk'][i]=6
@_l26(698)
def _():                                                   # the ditch by the highway joins the one that goes under it, instead of running on along the road
    l=min((l for l in LN if l['k']=='drain' and l['l'].length>300),key=lambda l:l['l'].distance(Point(10554,6809)));c=_xy(l['l'])
    e=c if math.dist(c[-1],(10362,6834))<20 else c[::-1];i=min(range(len(e)),key=lambda i:math.dist(e[i],(10484,6857)));l['l']=LineString(e[:i]+[(10485,6857.6)]);_N['ditch by the highway ends in the other']+=1
@_l26(276)
def _():                                                   # a slipway from the yard of the boat builders into the water; the net cages there make room
    H=[(16364.6,5504),(16361,5511),(16353,5526),(16346,5540)];S=LineString(H)
    AR.append(dict(k='quay',g=S.buffer(3.1,cap_style=2)));R=S.buffer(6)
    for d in(-1.1,1.1): LN.append(dict(k='tram',l=S.parallel_offset(d,'left')) if 0 else dict(k='rope',l=S.parallel_offset(d,'left')))
    PT[:]=[p for p in PT if not(p[0] in('raft','raft_w','buoy') and 16325<p[1]<16380 and 5533<p[2]<5558) and not(R.contains(Point(p[1:3])) and p[0]!='boat')]
    LN[:]=[l for l in LN if not(l['k']=='rope2' and l['l'].distance(Point(16353,5546))<3)]
    if 'trees' in W: W['trees'][:]=[t for t in W['trees'] if not R.contains(Point(t[1:3] if isinstance(t[0],str) else t[:2]))]
    _N['slipway of the boat builders']+=1
@_l26(492)
def _():
    a=_road((16683.9,10793.3),(16735.8,10787.2),'lane');b=_road((16685.7,10745.2),(16757.9,10834),'lane');c=_xy(a['l']);c=c if math.dist(c[0],(16683.9,10793.3))<9 else c[::-1]
    c=[p for p in c if p[0]<16727]+[(16731.6,10782.9)];a['l']=LineString(c);D=Point(16737.5,10785).buffer(10.5);w=2.1
    J=unary_union([a['l'].buffer(w,cap_style=2),b['l'].buffer(w)]).buffer(3.4).buffer(-3.4);Q=J.buffer(2);m=W['surf']['m'];ks=[k for k in m if any(hasattr(g,'intersects') and g.area>30 and g.intersects(Point(16733,10784).buffer(1)) for g in m[k])]
    f=lambda L,X:[q for g in L for q in(_poly(g.difference(X)) if hasattr(g,'intersects') and g.intersects(X) else [g])]
    for k in ks[:1]:
        o=[g for g in m[k] if g.intersects(D)];m[k][:]=[g for g in m[k] if not g.intersects(D)]+_poly(unary_union([g.difference(D) for g in o]+[J.intersection(D)]).buffer(.02))
    P=Q.difference(J).intersection(D);S=W['surf'];o=[g for g in S['w'] if g.intersects(D)];new=_poly(unary_union([g.difference(D) for g in o]+[P]).buffer(.02));S['w'][:]=[g for g in S['w'] if not g.intersects(D)]+new
    AR[:]=[x for x in AR if not(x['k']=='walk' and x['g'].intersects(D))]+[dict(k='walk',g=g) for g in new]
    for K in('ed','mo'):
        z=J.boundary.intersection(D);S[K][:]=[q for g in S[K] for q in([x for x in getattr(g.difference(D),'geoms',[g.difference(D)]) if x.length>.5] if hasattr(g,'intersects') and g.intersects(D) else [g])]+[x for x in getattr(z,'geoms',[z]) if x.length>1]
    _N['corner by the shore without a spare round end']+=1
@_l26(23045)
def _():                                                   # one flight of steps up to the herb house, not two side by side
    a=_road((23033,6946),(23027,6854),'steps');b=_road((23027,6854),(23066,6897),'path');c=_xy(a['l']);c=c if c[0][1]>c[-1][1] else c[::-1]
    RD[:]=[r for r in RD if r is not b];S=[p for p in c if p[1]>6908];N=[p for p in c if p[1]<6891.5]
    a['l']=LineString([(23065.6,6896.4),(23062.4,6894.2)]+N);RD.append(dict(a,l=LineString(S+[(23043.6,6907.6)]),c='path'));a['br']=[];_N['one flight of steps, not two']+=1
@_l26(15219)
def _():                                                   # the clay pit of the red rock village lies clear of the lane
    from shapely.affinity import translate as _tr
    for a in AR:
        if a['k'] in('quarry','quarry2') and a['g'].distance(Point(15222,7044))<5: a['g']=_tr(a['g'],-8,27)
    PT[:]=[(p[0],p[1]-8,p[2]+27,*p[3:]) if p[0]=='barrow' and math.dist(p[1:3],(15227,7051))<3 else p for p in PT]
    for b in BL:
        if b.get('use')=='挖陶土的棚子' and b['g'].distance(Point(15249,7032))<9: b['g']=_tr(b['g'],2,24)
    R=box(15222,7027,15246,7044);keep=unary_union([r['l'].buffer(r['w']/2+2.1,join_style=1) for r in RD if r['l'].distance(Point(15232,7030))<40 and r['c'] in('lane','hw')])
    f=lambda g:_poly(g.difference(R.difference(keep))) if g.intersects(R) else [g]
    W['surf']['w'][:]=[q for g in W['surf']['w'] for q in f(g)];n=[]
    for a in AR: n+=[dict(a,g=q) for q in f(a['g'])] if a['k']=='walk' and a['g'].intersects(R) else [a]
    AR[:]=n;RD.append(dict(c='path',n=None,w=2.4,l=LineString([(15224,7025),(15221,7035),(15216,7050)]),br=[],tn=[],bt=[],ov=[],oa=[],un=[]));_N['clay pit off the lane']+=1
@_l26(25490)
def _():                                                   # the walk of the third ring goes round the walled yards, not through them, and the walls are whole again
    from shapely.ops import substring as _ss
    r=next(r for r in RD if r['n']=='三之丸散步道');l=r['l'];old=l;Z=l.buffer(2)
    Y=[a['g'] for a in AR if a['k']=='gravelc' and 300<a['g'].area<1300 and a['g'].intersects(Z) and a['g'].intersection(Z).area>4 and any(w['k']=='whitewall' and w['l'].distance(a['g'])<1.5 for w in LN)]
    NW=[q['l'].buffer(q['w']/2+2.6) for q in RD if q['n'] and q['n']!=r['n'] and q['l'].distance(l)<30]
    bad=unary_union([a['g'] for a in AR if a['k'] in('canal','moat','water') and a['g'].distance(l)<40]+[b['g'].buffer(2.4) for b in BL if b['g'].distance(l)<30 and b['k']!='canopy']+NW)
    for z in _poly(unary_union([y.buffer(12) for y in Y]).buffer(-8.4)):
        x=l.intersection(z)
        if x.is_empty: continue
        S=[l.project(Point(p)) for g in getattr(x,'geoms',[x]) for p in(g.coords[0],g.coords[-1])];a,b=min(S),max(S)
        if a<.5 or b>l.length-.5: print('  walk: end in a yard',round(a),round(b));continue
        R=LineString(z.exterior.coords);u,v=R.project(l.interpolate(a)),R.project(l.interpolate(b));lo,hi=min(u,v),max(u,v)
        one=_xy(_ss(R,lo,hi));two=_xy(_ss(R,hi,R.length))+_xy(_ss(R,0,lo))[1:]
        if u>v: one=one[::-1]
        else: two=two[::-1]
        c=min((one,two),key=lambda c:LineString(c).length+9*LineString(c).buffer(1.6).intersection(bad).area)
        l=LineString(_xy(_ss(l,0,max(0,a-7)))+[_xy(l.interpolate(a))[0]][:0]+c[1:-1]+_xy(_ss(l,min(l.length,b+7),l.length)));_N['walk led round a walled yard']+=1
    N0=unary_union(Y).buffer(2.7);n=int(l.length/2.5);c=[_xy(l.interpolate(q/n,normalized=True))[0] for q in range(n+1)]
    for _k in range(26):
        c=[c[0]]+[((p[0]+2*q[0]+w[0])/4,(p[1]+2*q[1]+w[1])/4) for p,q,w in zip(c,c[1:],c[2:])]+[c[-1]]
        for i,p in enumerate(c):
            if 0<i<len(c)-1 and N0.contains(Point(p)): b=N0.boundary;z=b.interpolate(b.project(Point(p)));c[i]=(z.x,z.y)
    r['l']=LineString(c).simplify(.12);l=r['l']
    U=unary_union(Y);bando=old.buffer(2.6);keep=l.buffer(2)
    F=W['surf']['f'];o=[g for g in F if g.intersects(bando)];rest=unary_union([q['l'].buffer(q['w']/2) for q in RD if q['c'] in('path','ped') and q is not r and q['l'].distance(old)<4])
    F[:]=[g for g in F if not g.intersects(bando)]+[q for q in _poly(unary_union([g.difference(bando) for g in o]+[keep,rest.intersection(bando).difference(U)]).buffer(.6).buffer(-.6)) if q.area>5]
    PT[:]=[p for p in PT if not(p[0] in('jpine','redmaple','stone','shrub','lamp','bench','lantern','pine','oak') and l.distance(Point(p[1:3]))<2.4)]
    for y in Y:                                             # the wall stands on the whole edge, open only at the gate
        LN[:]=[w for w in LN if not(w['k']=='whitewall' and w['l'].within(y.buffer(1.6)))]
        G=[b['g'] for b in BL if b['k']=='canopy' and b['g'].distance(y.exterior)<1];w=y.buffer(-.5,join_style=2).exterior
        d=w.difference(unary_union([g.buffer(-.4) for g in G])) if G else w
        d=linemerge5(d) if d.geom_type!='LineString' and d.geom_type!='LinearRing' else d
        for g in getattr(d,'geoms',[d]):
            if g.length>1: LN.append(dict(k='whitewall',l=LineString(g.coords)))
        _N['walls of a yard whole again']+=1
@_l26(6308)
def _():                                                   # the tide steps: one stone flight along the shore that goes down into the water, not eight loose slabs
    from shapely.ops import substring as _ss
    P=Point(6313,11378);o=[a for a in AR if a['k']=='step' and a['g'].distance(P)<60];AR[:]=[a for a in AR if not any(a is q for q in o)]
    land=_LAND5.intersection(P.buffer(90));sh=max((g for g in getattr(land.boundary.difference(P.buffer(89).exterior.buffer(2)),'geoms',[land.boundary]) ),key=lambda g:-g.distance(P))
    t=sh.project(P);S=LineString(_ss(sh,t-21,t+21).simplify(1.2).coords);c=[S.coords[0],S.coords[-1]];M=LineString([c[0],S.interpolate(.5,normalized=True).coords[0],c[-1]])
    for _k in range(3): q=_xy(M);M=LineString([q[0]]+[z for p,n in zip(q,q[1:]) for z in((p[0]*.75+n[0]*.25,p[1]*.75+n[1]*.25),(p[0]*.25+n[0]*.75,p[1]*.25+n[1]*.75))]+[q[-1]])
    side='left' if not land.contains(M.parallel_offset(8,'left').interpolate(.5,normalized=True)) else 'right';back='right' if side=='left' else 'left'
    sgn=1 if side=='left' else -1
    def band(a,b,cut):                                       # between a and b metres out to sea
        A,B=[M.offset_curve(sgn*v) if v else M for v in(a,b)];A,B=_ss(A,cut,A.length-cut),_ss(B,cut,B.length-cut);x,y=_xy(A),_xy(B)
        if math.dist(x[0],y[0])>math.dist(x[0],y[-1]): y=y[::-1]
        return Polygon(x+y[::-1]).buffer(0)
    AR.append(dict(k='quay',g=band(-9,-5,-.0)))
    for i in range(9): AR.append(dict(k='step',g=band(-5+i*1.65,-5+(i+1)*1.65,i*.55)))
    top=band(-9,-5,0);r=min((r for r in RD if r['c']=='path'),key=lambda r:r['l'].distance(Point(6336.5,11363)));c=_xy(r['l']);c=c if c[0][0]<c[-1][0] else c[::-1]
    c=[p for p in c if not top.buffer(3).contains(Point(p)) and p[0]>6333];z=top.centroid;b=top.exterior.interpolate(top.exterior.project(Point(c[0])));r['l']=LineString([((b.x*3+z.x)/4,(b.y*3+z.y)/4)]+c)
    q0=_xy(M.offset_curve(-sgn*8.3))
    for f in(.2,.5,.8):
        p=LineString(q0).interpolate(f,normalized=True);n=LineString(q0).interpolate(f+.02,normalized=True);PT.append(('bench' if f!=.5 else 'lamp',p.x,p.y,math.atan2(n.y-p.y,n.x-p.x),1))
    _N['tide steps as one flight']+=1
@_l26(21619)
def _():                                                   # pavement of a bridge that is no longer there
    R=box(21609,12600,21627,12621.6);f=lambda g:[q for q in _poly(g.difference(R)) if q.area>1] if g.intersects(R) else [g]
    W['surf']['w'][:]=[q for g in W['surf']['w'] for q in f(g)];n=[]
    for a in AR: n+=[dict(a,g=q) for q in f(a['g'])] if a['k']=='walk' and a['g'].intersects(R) else [a]
    AR[:]=n;_N['pavement of a bridge long gone']+=1
@_l26(23260)
def _():                                                   # a brook that ran on inside the canal to the sea ends where it flows in
    K=unary_union([a['g'].buffer(0) for a in AR if a['k']=='canalw' and a['g'].distance(Point(23262,13080))<30]).buffer(-1)
    for a in AR:
        if a['k']=='water' and a['g'].area<3000 and a['g'].intersects(K) and a['g'].distance(Point(23262,13080))<9: a['g']=max(_poly(a['g'].difference(K)),key=lambda g:g.area);a.pop('m',0);_N['brook ends in the canal']+=1
    for l in LN:
        if l['k']=='brook' and l['l'].distance(Point(23262,13080))<9 and l['l'].intersects(K): l['l']=max(_line(l['l'].difference(K)),key=lambda g:g.length)
@_l26(12300)
def _():                                                   # the lane at the desert post office keeps clear of the railway and crosses it squarely
    r=_road((12263,6765.2),(12336.6,6801.8),'lane');old=r['l'];c=[(12263,6765.2),(12267.6,6771.5),(12270,6777),(12269.6,6783),(12271.6,6788.2),(12279.2,6793.6),(12288.3,6799.6),(12297.2,6805.9),(12305.9,6812.6),(12312,6817.6),(12316,6820.2),(12319.4,6819.6),(12324,6814),(12329.8,6809),(12333.1,6806.6),(12336.6,6801.8)]
    if math.dist(_xy(old)[0],c[0])>9: c=c[::-1]
    for _k in range(2): c=[c[0]]+[q for p,n in zip(c,c[1:]) for q in((p[0]*.75+n[0]*.25,p[1]*.75+n[1]*.25),(p[0]*.25+n[0]*.75,p[1]*.25+n[1]*.75))]+[c[-1]]
    r['l']=L=LineString(c);S=W['surf'];m=S['m'];Z=box(12261.5,6764,12323.5,6827);hw=unary_union([g for g in m[5] if g.distance(L)<9 and g.area>5]);J=L.buffer(1.8,cap_style=2).difference(hw);O=old.buffer(4.4).intersection(Z)
    m[5][:]=[g for g in m[5] if g.area>1]
    o=[g for g in m[1] if g.distance(old)<3 and g.area<600];m[1][:]=[g for g in m[1] if not any(g is q for q in o)]+_poly(unary_union([g.difference(O) for g in o]+[J]).buffer(.05))
    rail=min((q['l'] for q in W['rails']),key=lambda l:l.distance(Point(12300,6799)))
    P=L.parallel_offset(2.8,'left' if L.parallel_offset(9,'left').distance(Point(12290,6812))<L.parallel_offset(9,'right').distance(Point(12290,6812)) else 'right').buffer(1,cap_style=2).difference(rail.buffer(3.6)).intersection(box(12268,6785,12322,6827))
    o=[g for g in S['w'] if g.distance(old)<4 and g.intersects(O)];nw=[q for g in o for q in _poly(g.difference(O).difference(J)) if q.area>8]+[q for q in _poly(P.difference(J)) if q.area>8]
    S['w'][:]=[g for g in S['w'] if not any(g is q for q in o)]+nw;AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].distance(old)<4 and a['g'].intersects(O))]+[dict(k='walk',g=g) for g in nw]
    S['bo'][:]=[g for g in S['bo'] if g.distance(Point(12315,6815.5))>5]
    for K in('ed','mo'): S[K][:]=[q for g in S[K] for q in([x for x in getattr(g.difference(O),'geoms',[g.difference(O)]) if x.length>1] if g.intersects(O) else [g])]
    S['ed']+=[x for s in('left','right') for x in _line(L.parallel_offset(1.8,s).difference(hw).difference(rail.buffer(2.6)))]
    U=L.buffer(3);PT[:]=[(p[0],12269.6,6780.,*p[3:]) if p[0] in('xing','barrier') and math.dist(p[1:3],(12273,6782))<2 else p for p in PT if not(p[0] in('round','bush','birch','palm','shrub','lamp','sp_25','barrel') and U.contains(Point(p[1:3])))]
    _N['lane clear of the railway']+=1
@_l26(21180)
def _():                                                   # a way in for cars at the dealer's; garden paths do not run over the rails
    R=unary_union([r['l'] for r in W['rails'] if r['l'].distance(Point(21030,7565))<60]).buffer(5.5);n=[]
    for a in AR:
        if a['k']=='pkwalk' and a['g'].distance(Point(21030,7575))<45 and a['g'].intersects(R): n+=[dict(a,g=q) for q in _poly(a['g'].difference(R)) if q.area>12 and q.centroid.y>7560];_N['garden path off the rails']+=1
        else: n.append(a)
    AR[:]=n;y=min((a for a in AR if a['k']=='gravelc'),key=lambda a:a['g'].distance(Point(21180,7500)));r=min((r for r in RD if r['n']=='换乘路'),key=lambda r:r['l'].distance(Point(21180,7480)))
    P=Point(21172,7487);q=r['l'].interpolate(r['l'].project(P));s=[g for g in W['surf']['m'].values() if any(hasattr(u,'distance') and u.distance(q)<.5 for u in g)][0]
    RD.append(dict(c='lane',n=None,w=5,l=LineString([(q.x,q.y),(P.x,P.y+2)]),br=[],tn=[],bt=[],ov=[],oa=[],un=[]));g=LineString([(q.x,q.y+3),(P.x,P.y+1)]).buffer(2.5,cap_style=2)
    AR[:]=[dict(a,g=max(_poly(a['g'].difference(g)),key=lambda u:u.area)) if a['k'] in('green','park') and a['g'].intersects(g) and a['g'].area>60 else a for a in AR]
    f=lambda u:_poly(u.difference(g)) if u.intersects(g) else [u]
    W['surf']['w'][:]=[v for u in W['surf']['w'] for v in f(u)];AR[:]=[v for a in AR for v in([dict(a,g=t) for t in f(a['g'])] if a['k']=='walk' and a['g'].intersects(g) else [a])]
    i=next(i for i,u in enumerate(s) if hasattr(u,'distance') and u.distance(q)<.5);s[i]=max(_poly(s[i].union(g)),key=lambda u:u.area)
    E=[q2 for k in('ed','mo') for q2 in[]];Z=g.buffer(.3)
    for K in('ed','mo'): W['surf'][K][:]=[x for u in W['surf'][K] for x in([x for x in getattr(u.difference(Z),'geoms',[u.difference(Z)]) if x.length>.8] if hasattr(u,'intersects') and u.intersects(Z) else [u])]
    PT[:]=[p for p in PT if not(p[0] in('bench','lamp','bin','tree','bollard') and g.buffer(1).contains(Point(p[1:3])))];_N['way in for the car dealer']+=1
@_l26(11532)
def _():                                                   # a pasture that lies under the yards of a village is not there any more
    T9=STRtree([a['g'] for a in AR if a['k'] in('snowlot','sandlot','court','garden')]);n=len(AR)
    AR[:]=[a for a in AR if not(a['k']=='pasture' and a['g'].area<6000 and unary_union([T9.geometries[int(i)] for i in T9.query(a['g'],predicate='intersects')]).intersection(a['g']).area>.5*a['g'].area)];_N['pasture under the yards gone']+=n-len(AR)
@_l26(22174)
def _():                                                   # the pond by the waterworks of the bridge town lies beside the round tank, not on it; no field reaches into water
    from shapely.affinity import translate as _tr
    a=min((a for a in AR if a.get('n')=='蓄水塘'),key=lambda a:a['g'].distance(Point(22174,7302)));Z=a['g'].buffer(3);a['g']=_tr(a['g'],26,1)
    PT[:]=[(p[0],p[1]+26,p[2]+1,*p[3:]) if p[0]=='reeds' and Z.contains(Point(p[1:3])) else p for p in PT if p[0]=='reeds' or not a['g'].buffer(2).contains(Point(p[1:3]))]
    l=min((l for l in LN if l['k']=='rill'),key=lambda l:l['l'].distance(Point(22183,7302)));l['l']=max(_line(l['l'].difference(a['g'].buffer(-2))),key=lambda q:q.length);_N['pond beside the tank']+=1
    for q in W['pois']:
        if q.get('n')=='蓄水塘' and math.dist((q['x'],q['y']),(22174,7302))<20: q['x']+=26;q['y']+=1
    A=[a for a in AR if a['k']=='water' and a['g'].area<60000];TA=STRtree([a['g'] for a in A])
    for a in AR:
        if a['k'] in('veg','paddy','wheat','orchard','flower','vine'):
            q=[TA.geometries[int(i)] for i in TA.query(a['g'],predicate='intersects')]
            if q:
                u=unary_union(q)
                if a['g'].intersection(u).area>8:
                    p=_poly(a['g'].difference(u.buffer(2)).buffer(-1.5).buffer(1.5))
                    if p: a['g']=max(p,key=lambda g:g.area);_N['field kept out of the water']+=1
@_l26(26115)
def _():                                                   # what stands on land does not stand in a pond
    A=[a['g'].buffer(-.4) for a in AR if a['k']=='water'];TA=STRtree(A);K={'crate','crates','table','tables','cart','bench','barrel','hay','trough','rack','barrow','ladder','basket','jars','sled','woodpile','logs','bin','lamp','lanter','lantern','well','pot','pottedtree','swing','sandpit','hen','dog','sheep','cow','orange','redmap','redmaple','jpine','hedge','tiller','picnic','flowerbed','stool','chest'}
    n=len(PT);PT[:]=[p for p in PT if not(p[0] in K and len(TA.query(Point(p[1:3]),predicate='within')))];_N['things of the land out of the ponds']+=n-len(PT)
@_l26(20000)
def _():                                                   # garden paths lead on to the next path or pavement instead of stopping at the edge of their lawn
    S=W['surf'];HK={'plaza','court','gravelc','yard','parking','schoolyard','deck','quay','platform','apron','snowlot','sandlot'}
    H=[g for v in S['m'].values() for g in v]+S['w']+S['f']+[r['l'].buffer(r['w']/2) for r in RD]+[a['g'] for a in AR if a['k'] in('plaza','schoolyard','deck','quay','platform','apron')];TH=STRtree(H)
    HB=[b['g'].buffer(.7) for b in BL]+[a['g'] for a in AR if a['k'] in('water','court','garden','veg','canalw','pool','gravelc','yard')]+[l['l'].buffer(.5) for l in LN if l['k'] in('whitewall','lowwall','stonewall','wall','adobewall','mudwall','brook','hedge','rill')]+[r['l'].buffer(4.5) for r in W['rails']]+[Point(p[1:3]).buffer(1.2) for p in PT if p[0] in('swing','sandpit','picnic','table','solar','well','flowerbed','slide','seesaw')];TB=STRtree(HB)
    X=[a for a in AR if a['k']=='pkwalk'];C=list(unary_union([a['g'].buffer(.4) for a in X]).geoms);TC=STRtree(C);TX=STRtree([a['g'] for a in X]);par=list(range(len(C)));new=[]
    def root(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    hard=[len(TH.query(g.buffer(1.4),predicate='intersects'))>0 for g in C]
    for i,g in enumerate(C):
        if g.area>420: continue
        q=[c for c in g.simplify(.6).exterior.coords];A,B=max(((p,n) for k,p in enumerate(q) for n in q[k+1:]),key=lambda t:math.dist(*t))
        for P,O in((A,B),(B,A)):
            P=Point(P);near=g.intersection(P.buffer(2.2)).centroid
            if near.is_empty or len(TH.query(P.buffer(2.6),predicate='intersects')): continue
            z=near.buffer(17);dx,dy=near.x-g.centroid.x,near.y-g.centroid.y;dn=math.hypot(dx,dy) or 1;best=None
            for T_,L,own in((TC,C,1),(TH,H,0)):
                for j in T_.query(z,predicate='intersects'):
                    j=int(j)
                    if own and j==i: continue
                    t=nearest_points(near,L[j])[1];d=near.distance(t)
                    if d<.5: continue
                    co=((t.x-near.x)*dx+(t.y-near.y)*dy)/d/dn;s=d*(1.9-co)
                    if d<17 and co>-.35 and(best is None or s<best[0]):
                        l=LineString([near,t]);e=.8/d;l=LineString([(near.x,near.y),(t.x+(t.x-near.x)*e,t.y+(t.y-near.y)*e)]);strip=l.buffer(1,cap_style=2)
                        if any(HB[int(u)].intersection(strip).area>.4 for u in TB.query(strip,predicate='intersects')): continue
                        best=(s,strip,j if own else -1)
            if best:
                x=X[int(TX.query_nearest(near)[0])];new.append(dict(x,g=best[1]));_N['garden path led on']+=1
                if best[2]>=0: par[root(i)]=root(best[2])
                else: hard[root(i)]=True
                hard[i]=hard[i] or best[2]<0
    AR.extend(new);U=unary_union([a['g'] for a in new]).buffer(.6) if new else None;ok={root(i) for i in range(len(C)) if hard[i]};_N['garden paths still by themselves']=sum(root(i) not in ok for i in range(len(C)))
    if U is not None: TU=STRtree(_poly(U));PT[:]=[p for p in PT if not(p[0] in('bench','shrub','stone','flowers','crate') and len(TU.query(Point(p[1:3]),predicate='within')))]
@_l26(9786)
def _():                                                   # pavement corners: round, without a thorn and without a gap
    S=W['surf'];M=STRtree([g for v in S['m'].values() for g in v]);MG=M.geometries
    for x,y,R in((9786,849,17),(10721,6901,10),(8586,6888,9)):
        D=Point(x,y).buffer(R);J=unary_union([r['l'].buffer(r['w']/2+2.1) for r in RD if r['c'] in('lane','street','main','rural','hw','alley') and r['l'].distance(D)<9]);m=unary_union([MG[int(i)] for i in M.query(D,predicate='intersects')])
        f=lambda L:[g for g in L if not g.intersects(D)]
        o=[g for g in S['w'] if g.intersects(D)];z=unary_union([g.intersection(D) for g in o]).intersection(J).buffer(1.6).buffer(-1.6).intersection(D).difference(m.buffer(-.05))
        nw=[q for q in _poly(unary_union([g.difference(D) for g in o]+[z]).buffer(.03)) if q.area>3];S['w'][:]=f(S['w'])+nw
        ot=[a for a in AR if a['k']=='walk' and a['g'].intersects(D)];AR[:]=[a for a in AR if not any(a is q for q in ot)]+[dict(ot[0],g=q) for q in nw];_N['pavement corners made round']+=1
@_l26(10037)
def _():                                                   # every way over a ditch has its little bridge; steps do not cross the same ditch twice
    from shapely.ops import substring as _ss
    r=min((r for r in RD if r['c']=='path'),key=lambda r:r['l'].distance(Point(10037,8891))+r['l'].distance(Point(10044,8918)));c=_xy(r['l']);old=r['l'];rev=c[0][1]>c[-1][1];c=c[::-1] if rev else c
    i=max(k for k,p in enumerate(c) if math.dist(p,(10015,8889))<1.5);j=min(k for k,p in enumerate(c) if math.dist(p,(10044,8910))<2);n=c[:i+1]+[(10020,8890.4),(10026,8893),(10034,8898),(10040.4,8903.6)]+c[j:];r['l']=LineString(n[::-1] if rev else n);Z=old.buffer(2.3).intersection(box(10016,8880,10050,8909));F=W['surf']['f']
    F[:]=[q for g in F for q in(_poly(g.difference(Z)) if g.intersects(Z) else [g])];F.append(LineString(n[i:i+6]).buffer(1.5,cap_style=2))
    B=[l['l'] for l in LN if l['k'] in('brook','drain','canal','ditch','rill')];TB=STRtree(B)
    for r in RD:
        if r['c']=='ghost' or r.get('un'): continue
        for i in TB.query(r['l'],predicate='intersects'):
            x=r['l'].intersection(B[int(i)])
            for p in getattr(x,'geoms',[x]):
                p=p.centroid;s=r['l'].project(p)
                if any(g.distance(p)<4 for K in('br','tn','ov') for g in(r.get(K) or [])) or s<3 or s>r['l'].length-3: continue
                r.setdefault('br',[]);r['br']=list(r['br'] or [])+[_ss(r['l'],s-3.4,s+3.4)];r['bt']=(list(r.get('bt') or [])+[9]*len(r['br']))[:len(r['br'])-1]+[9];_N['little bridge over a ditch']+=1
    l=min((l for l in LN if l['k']=='brook'),key=lambda l:l['l'].distance(Point(27236,9029))+abs(l['l'].length-246));a=min((a for a in AR if a['k']=='water' and a['g'].area<2000),key=lambda a:a['g'].distance(Point(27238,9030)));g=l['l'] if math.dist(l['l'].coords[0][:2],(27235,9029))<5 else LineString(l['l'].coords[::-1])
    a['g']=max(_poly(unary_union([a['g']]+[_ss(g,k*1.5,k*1.5+1.8).buffer(1.75-.045*k) for k in range(14)])),key=lambda q:q.area);_N['brook widens into the canal']+=1
@_l26(24412)
def _():                                                   # the stone channel in the castle court has square ends, no spindles
    from shapely.ops import substring as _ss
    for a in AR:
        if a.get('canal') and a['g'].geom_type=='Polygon' and len(a['g'].exterior.coords)<=6:
            c=list(a['g'].exterior.coords);n=[]
            for p,q in zip(c,c[1:]):
                L=math.dist(p,q);t=[.0,.12,.3,L/2,L-.3,L-.12] if L<9 else [.0,.12,.4]+[L*i/8 for i in range(1,8)]+[L-.4,L-.12];n+=[(p[0]+(q[0]-p[0])*s/L,p[1]+(q[1]-p[1])*s/L) for s in t]
            a['g']=Polygon(n);a['sq']=1;_N['channel with square ends']+=1
@_l26(21900)
def _():                                                   # every thatched house of 雪笠村 has its own yard: wood on another side, snow only where it lies in the shade, a lean-to here and there
    import random as _rr;from shapely import affinity as _aff5
    H=[b for b in BL if b['k']=='gassho' and 21300<b['g'].centroid.x<22300 and 5950<b['g'].centroid.y<6750 and len(b['parts'])==1 and not b.get('n')];g=_rr.Random(77);O=STRtree([b['g'] for b in BL]);OB=[b['g'] for b in BL]
    BAD=[a['g'] for a in AR if a['k'] in('paddy','paddyw','paddyg','water','field','lake') and a['g'].distance(Point(21900,6330))<420];BT=STRtree(BAD);RR=[r['l'].buffer((r.get('w') or 3)/2+.6) for r in RD if r['l'].distance(Point(21900,6330))<420 and r['c']!='ghost'];RT=STRtree(RR);PV=[q for q in W['surf']['w']+W['surf'].get('f',[]) if q.distance(Point(21900,6330))<420];PV=STRtree(PV)
    used=[];KN={p[0] for p in PT}
    def free(x,y,r,own):
        c=Point(x,y).buffer(r)
        return not any(OB[int(i)] is not own for i in O.query(c,predicate='intersects')) and not own.intersects(Point(x,y).buffer(r*.6)) and not len(BT.query(c,predicate='intersects')) and not len(RT.query(c,predicate='intersects')) and not len(PV.query(c,predicate='intersects')) and all(math.dist((x,y),u[:2])>r+u[2] for u in used)
    for b in H:
        x,y,w,d,a,*_r=b['parts'][0];G=b['g'];C,S=math.cos(a),math.sin(a);at=lambda u,v:(x+u*C-v*S,y+u*S+v*C)
        mine=[p for p in PT if p[0] in('logs','snowheap') and Point(p[1:3]).distance(G)<5]
        for p in mine: PT.remove(p)
        want=['logs']+g.sample(['snowheap','logs','barrow','basket','bench','well','barrel','tray','pot','laundry'],g.choice((1,2,3)))
        for k in want:
            if k not in KN: continue
            for _t in range(14):
                sd=g.randrange(4);m={'logs':2.3,'snowheap':1.9,'well':2.2,'laundry':2.4}.get(k,1.2);r={'logs':1.9,'snowheap':1.5,'well':1.5,'laundry':1.8}.get(k,.8)
                u,v,t=[(-w/2-m,g.uniform(-d*.4,d*.4),a+1.57),(w/2+m,g.uniform(-d*.4,d*.4),a+1.57),(g.uniform(-w*.35,w*.35),-d/2-m,a),(g.uniform(-w*.35,w*.35),d/2+m,a)][sd]
                if k=='snowheap' and sd not in(1,3): continue
                q=at(u,v)
                if free(*q,r,G): PT.append((k,q[0],q[1],t,g.uniform(.6,1.05)));used.append((*q,r));_N['own things in the yards of 雪笠村']+=1;break
        if g.random()<.36:                                 # a lower lean-to at one long side or at the back
            for _t in range(8):
                sd=g.choice((-1,1));lw,ld=g.uniform(3,4.2),g.uniform(6,d*.55);v=g.uniform(-(d-ld)/2,(d-ld)/2);q=at(sd*(w/2+lw/2-.3),v);z=_aff5.translate(_aff5.rotate(box(-lw/2,-ld/2,lw/2,ld/2),a,origin=(0,0),use_radians=True),*q)
                zz=z.buffer(.8)
                if any(OB[int(i)] is not G for i in O.query(zz,predicate='intersects')) or len(BT.query(zz,predicate='intersects')) or len(RT.query(zz,predicate='intersects')) or len(PV.query(zz,predicate='intersects')) or any(z.distance(Point(e[:2]))<e[2] for e in used): continue
                b['parts']=list(b['parts'])+[(*q,lw,ld,a,'gable',g.choice(['#8a7355','#7a6a58','#94804f']))];b['g']=unary_union([G,z]);_N['lean-to']+=1;break
@_l26(16460)
def _():                                                   # neighbouring parks do not have the same things: only one of them is the drying green
    KIT=('cloth','sandpit','table','well','flowerbed','swing');PK=[a for a in AR if a['k']=='park' and a.get('t')=='街坊的晒场'];TP=STRtree([Point(p[1:3]) for p in PT]);G=STRtree([a['g'] for a in PK]);th={}
    TH=[('街坊的棋桌园','几张石桌，下棋的人坐着，教棋的人站着。',{'sandpit':('tableset',1),'table':('bench',1),'well':('pottedtree',1),'flowerbed':('pottedtree',1),'swing':('bench',1)},'tableset',3),
        ('街坊的花园','每家认养一小块花，谁家出远门，隔壁帮忙浇水。',{'sandpit':('blooms',1),'table':('bench',1),'well':('well',1),'flowerbed':('flowerbed',1),'swing':('bench',1)},'blooms',4),
        ('街坊的游戏角','放学以后最吵，吃饭的时候一下子安静。',{'sandpit':('sandpit',1),'table':('bench',1),'well':('slide',1),'flowerbed':('swing',1),'swing':('swing',1)},'swing',1),
        ('石头小园','几块大石头是以前盖房子剩下的，现在用来坐，也用来爬。',{'sandpit':('rocks',1),'table':('bench',1),'well':('pine',1),'flowerbed':('bush',1),'swing':('bench',1)},'rocks',2)]
    dead=set();new=[]
    for i,a in sorted(enumerate(PK),key=lambda q:(round(q[1]['g'].centroid.x),q[1]['g'].centroid.y)):
        ne=[th[int(j)] for j in G.query(a['g'].buffer(70),predicate='intersects') if int(j) in th]
        c=min(range(-1,4),key=lambda q:(ne.count(q),(q+1+i)%5 if ne else q));th[i]=c
        if c<0: continue
        t=TH[c];a.update(t=t[0],d=t[1])
        for j in TP.query(a['g'],predicate='contains'):
            j=int(j);p=PT[j]
            if p[0] not in KIT: continue
            dead.add(j)
            if p[0]=='cloth': n=t[4];new+=[(t[3],p[1]+math.cos(p[3])*(q-(n-1)/2)*3.6,p[2]+math.sin(p[3])*(q-(n-1)/2)*3.6,p[3],1) for q in range(n)]
            else: k,z=t[2][p[0]];new.append((k,p[1],p[2],p[3],z if k!=p[0] else (p[4] if len(p)>4 else 1)))
        _N['park with its own theme']+=1
    KN={p[0] for p in PT};print('unknown kinds',{p[0] for p in new}-KN);PT[:]=[p for j,p in enumerate(PT) if j not in dead]+new
@_l26(15625)
def _():                                                   # the roads that were taken out leave no purple dashes; paths go round houses, not through a school
    n=len(RD);RD[:]=[r for r in RD if r['c']!='ghost' or '没有这条街' in str(r.get('n'))];_N['removed roads really gone']+=n-len(RD);F=W['surf']['f']
    def lay(r,c,w=None,Z=None):
        old=r['l'].buffer(r['w']/2+1);r['l']=LineString(c);w=(w or r['w'])/2;Z=old if Z is None else old.intersection(Z);oth=unary_union([q['l'].buffer(q['w']/2) for q in RD if q is not r and q['c'] in('path','trail') and q['l'].distance(Z)<4] or [Polygon()])
        o=[g for g in F if g.intersects(Z)];nw=r['l'].buffer(w,cap_style=1);F[:]=[g for g in F if not g.intersects(Z)]+[q for q in _poly(unary_union([g.difference(Z.difference(oth)) for g in o]+[nw]).buffer(.3).buffer(-.3)) if q.area>2];_N['path laid anew']+=1
    r=min((r for r in RD if r.get('n')=='盐道'),key=lambda r:r['l'].distance(Point(15625,8453)));c=_xy(r['l']);c=c if c[0][0]<c[-1][0] else c[::-1];c=[p for p in c if p[0]<15617.5];lay(r,c+[(15619.6,8452.2)])
    F.append(LineString([(15640.6,8459.6),(15646.6,8463.2),(15650,8465)]).buffer(1.3,cap_style=2))
    HT=STRtree([b['g'].buffer(3) for b in BL]);HG=[b['g'].buffer(3) for b in BL]
    for l in [l for l in LN if l['k']=='salttrack']:
        z=unary_union([HG[int(i)] for i in HT.query(l['l'],predicate='intersects')]+[a['g'].buffer(1.5) for a in AR if a['k'] in('court','court_d','sandlot','walk') and a['g'].intersects(l['l'])]+[q['l'].buffer(q['w']/2+1.5) for q in RD if q['c'] in('street','lane','main','rural') and q['l'].intersects(l['l'])]);p=[q for q in _line(l['l'].difference(z)) if q.length>24]
        if not z.is_empty: LN.remove(l);LN.extend(dict(l,l=q) for q in p);_N['old salt track not through houses']+=1
    r=_road((4321.3,11709.6),(4308.9,11748.7),'path');lay(r,[(4321.3,11709.6),(4321.4,11717),(4317,11725),(4310.6,11732),(4307.4,11739),(4305.4,11747.6)][::1 if math.dist(_xy(r['l'])[0],(4321.3,11709.6))<2 else -1])
    r=min((r for r in RD if r['c']=='path'),key=lambda r:math.dist(r['l'].coords[0][:2],(21891.4,14315.7))+math.dist(r['l'].coords[-1][:2],(21850.8,14349.4)));lay(r,[(21891.4,14315.7),(21888.3,14316.3),(21884.6,14319.6),(21880,14323.8),(21877.4,14326.4),(21875.6,14329.4),(21872,14333.4),(21865.6,14337),(21859,14341.8),(21854.2,14348),(21852.4,14349.8)])
    b=min((b for b in BL if b['k']=='ware'),key=lambda b:b['g'].distance(Point(10784,11117)));r=min((r for r in RD if r['c']=='path'),key=lambda r:r['l'].distance(Point(10786,11122)));c=_xy(r['l']);c=c if math.dist(c[0],(10787.8,11117.3))<2 else c[::-1];lay(r,[(10780.4,11122.4),(10779.2,11125.4)]+c[5:])
@_l26(15565)
def _():                                                   # the pier of 南灯村 has its bow again; one ship at one berth; no lamp swims in the sea
    for a in AR:
        if a['k']=='pier' and a.get('dk') and a.get('t')=='南灯村小货码头':
            hd=unary_union([LineString(list(zip(q[1::2],q[2::2]))).buffer(q[0]/2,cap_style=2,join_style=2) for q in a['dk'][2]]);g=unary_union([a["g"],hd]+[q.convex_hull for q in _poly(unary_union([a["g"],hd])) if q.area<220]).buffer(.05).buffer(-.05);a['g']=max(_poly(g),key=lambda q:q.area);_N['bow of the pier']+=1
            for i,p in enumerate(PT):
                if p[0]=='logbarge' and math.dist(p[1:3],(15564.8,13100.3))<4: PT[i]=(p[0],15563.6,13102.0,*p[3:])
    n=len(PT);PT[:]=[p for p in PT if not(p[0]=='reefer' and math.dist(p[1:3],(20363,13419))<4 or p[0]=='lantern' and any(math.dist(p[1:3],q)<2 for q in((20427,13549),(21336,8254),(21564,11804),(21581,11834))))];_N['doubled ship and lamps in the sea']+=n-len(PT)
@_l26(14070)
def _():                                                   # the path to the works at the canal goes over it; one way into the drying green, not two
    F=W['surf']['f'];r=_road((14069,10638),(14070,10624),'path');c=_xy(r['l']);c=c if c[-1][1]<c[0][1] else c[::-1];r['l']=LineString(c+[(14070.4,10615.5)]);r['br']=list(r.get('br') or [])+[LineString([(14070,10625),(14070.4,10616.6)])];r['bt']=list(r.get('bt') or [])+[9];F.append(LineString([(14070,10625),(14070.4,10615.5)]).buffer(1.4,cap_style=2));_N['little bridge to the works']+=1
    a=_road((22271,12806),(22269,12820),'path');b=_road((22269,12820),(22289,12810),'path');Z=b['l'].buffer(2.6).difference(a['l'].buffer(1.5)).difference(unary_union([q['l'].buffer(q['w']/2+1.9) for q in RD if q['c']=='lane' and q['l'].distance(b['l'])<4] or [Polygon()]));RD.remove(b);F[:]=[q for g in F for q in(_poly(g.difference(Z)) if g.intersects(Z) else [g])];_N['second way to the drying green gone']+=1
@_l26(7000)
def _():                                                   # the checking list after version 58b4
    from shapely.ops import substring as _ss
    F=W['surf']['f']
    def surf(l,w,Z=None):
        if Z is not None:
            oth=unary_union([q['l'].buffer(q['w']/2+.1) for q in RD if q['l'] is not l and q['c'] in('path','trail','alley') and q['l'].distance(Z)<3] or [Polygon()]);Z=Z.difference(oth);F[:]=[q for g in F for q in(_poly(g.difference(Z)) if g.intersects(Z) else [g])]
        F.append(l.buffer(w,cap_style=1))
    def cho(c,n=2):
        for _k in range(n): c=[c[0]]+[q for p,m in zip(c,c[1:]) for q in((p[0]*.75+m[0]*.25,p[1]*.75+m[1]*.25),(p[0]*.25+m[0]*.75,p[1]*.25+m[1]*.75))]+[c[-1]]
        return c
    def step(no,fn):
        try: fn();_N['58b4 done']+=1
        except Exception: print('late26 58b4',no,'failed',_tl.format_exc()[-300:],flush=True)
    def a38():
        r=next(r for r in W['rails'] if r.get('n')=='海边线');T=r['tn'];i=max(range(len(T)),key=lambda i:T[i].coords[-1][1]);t=T[i];s=t.project(Point(6125.9,10654.5));r['tn']=[(_ss(t,0,s) if j==i else u) for j,u in enumerate(T)]
    def a502():
        r=_road((4321.3,11709.6),(4305.4,11747.6),'path');Z=r['l'].buffer(2.4);RD.remove(r);F[:]=[q for g in F for q in(_poly(g.difference(Z)) if g.intersects(Z) else [g])]
    def a672():
        r=min((r for r in RD if r['c']=='trail'),key=lambda r:r['l'].distance(Point(10143.9,5893.8))+r['l'].distance(Point(10401,6021)));R=min((q for q in W['rails']),key=lambda q:q['l'].distance(Point(10175,5905)))['l'];old=r['l'];n=[]
        for s in [k*4 for k in range(int(old.length//4)+1)]:
            p=old.interpolate(s)
            if p.distance(R)>10.5 or not 10100<p.x<10420: n.append((p.x,p.y));continue
            t=R.project(p);a,b=R.interpolate(t-1),R.interpolate(t+1);q=R.interpolate(t);dx,dy=(b.x-a.x)/2,(b.y-a.y)/2;n.append((q.x+dy*10.5,q.y-dx*10.5))
        n.append(tuple(old.coords[-1][:2]));Z=old.buffer(2.6).intersection(box(10085,5820,10450,6060));r['l']=LineString(n).simplify(.5);r['l']=LineString(cho(_xy(r['l']),1));surf(r['l'].intersection(box(10085,5820,10450,6060)),1.4,Z)
        PT[:]=[p for p in PT if not(p[0]=='xing' and math.dist(p[1:3],(10333,5999))<9) and not(p[0] in TREE and 10085<p[1]<10450 and 5820<p[2]<6060 and r['l'].distance(Point(p[1:3]))<2.4)]
    def a894():
        r=_road((16272.6,10601),(16247.5,10698.4),'alley');Z=r['l'].buffer(8.5).intersection(box(16255,10596,16292,10650));surf(_ss(r['l'],0 if r['l'].coords[0][1]<10650 else r['l'].length-52,52 if r['l'].coords[0][1]<10650 else r['l'].length),1.5,Z)
    def a464():
        B=box(3440,10280,3482,10316);r=min((r for r in RD if r['c']=='alley'),key=lambda r:r['l'].distance(Point(3466,10310)));F[:]=[q for g in F for q in(_poly(g.difference(B)) if g.intersects(B) else [g])]
        for q in RD:
            if q['c'] in('path','alley','trail','lane','track') and q['l'].intersects(B):
                for u in _line(q['l'].intersection(B.buffer(.1))): F.append(u.buffer(q['w']/2,cap_style=2))
    def a1264():
        def tap(c,w0,w1):
            l=LineString(cho(c,2));n=max(6,int(l.length/4));return unary_union([l.interpolate(k/n,normalized=True).buffer(w0+(w1-w0)*k/n) for k in range(n+1)]+[LineString([l.interpolate(k/n,normalized=True),l.interpolate((k+1)/n,normalized=True)]).buffer(w0+(w1-w0)*(k+1)/n) for k in range(n)])
        f=lambda k:min((a for a in AR if a['k']==k and a['g'].area>5000),key=lambda a:a['g'].distance(Point(15770,7300)));sa,sh=f('sandp'),f('shingle')
        up=[[(15775,7545),(15760,7592),(15722,7632),(15694,7668),(15676,7712)],[(15752,7600),(15736,7650),(15742,7696)],[(15750,7168),(15706,7140),(15664,7118),(15622,7104),(15588,7078)],[(15694,7134),(15660,7146),(15626,7170)]];dn=[[(15745,7050),(15728,6990),(15736,6940),(15722,6896)],[(15746,7040),(15756,6985),(15772,6945)],[(15744,7030),(15712,7000),(15694,6962)]]
        W0=[24,11,15,9];sa['g']=max(_poly(unary_union([sa['g']]+[tap(c,w,2.2) for c,w in zip(up,W0)]+[tap(c,w,2.5) for c,w in zip(dn,(17,13,10))]).buffer(5).buffer(-8).buffer(3)),key=lambda q:q.area)
        sh['g']=max(_poly(unary_union([sh['g'],tap([(15784,7470)]+up[0],8,1.2),tap(up[1],3.4,1),tap([(15768,7185)]+up[2],5.5,1),tap(up[3],2.6,.9),tap([(15760,7120)]+dn[0][:3],6,1.2),tap([(15748,7070)]+dn[1],4,1)]).buffer(2).buffer(-2)),key=lambda q:q.area)
        rr=_r5.Random(12);g=sh['g'];x0,y0,x1,y1=g.bounds;hw=[q['l'].buffer(q['w']/2+4) for q in RD if q['l'].distance(g)<30];hw=unary_union(hw or [Polygon()]);n=0
        for _ in range(6000):
            p=Point(rr.uniform(x0,x1),rr.uniform(y0,y1))
            if n<420 and g.contains(p) and not hw.contains(p) and rr.random()<.7: PT.append((rr.choice(('pebbles','stone','pebbles','pebbles','rock')),p.x,p.y,rr.uniform(0,6),rr.uniform(.35,.95)));n+=1
        PT[:]=[p for p in PT if not(p[0] in TREE and 15560<p[1]<15850 and 6890<p[2]<7720 and g.distance(Point(p[1:3]))<1.5)]
    def a1321():
        def fld(x,y,ar): return min((a for a in AR if a['k']=='wheat' and abs(a['g'].area-ar)<ar*.06),key=lambda a:a['g'].distance(Point(x,y)))
        for p,q in(((7040,8200,3047),(7074,8208,318)),((7055,8150,1582),(7088,8175,460))):
            a,b=fld(*p),fld(*q);U=unary_union([a['g'],b['g']]).buffer(4.5,join_style=2).buffer(-4.5,join_style=2);oth=unary_union([o['g'].buffer(1.6) for o in AR if o is not a and o is not b and o['k'] not in('farm','swath','zone') and o['g'].area<30000 and o['g'].distance(U)<2]+[o['l'].buffer(o['w']/2+1.4) for o in RD if o['l'].distance(U)<4] or [Polygon()]);a['g']=max(_poly(U.difference(oth).buffer(-2.6,join_style=2).buffer(2.6,join_style=2)),key=lambda q:q.area);AR.remove(b)
    def a1324():
        l=min((l for l in LN if l['k']=='drain'),key=lambda l:l['l'].distance(Point(23811,6581.8)));c=_xy(l['l']);c=c if math.dist(c[0],(23811,6581.8))<3 else c[::-1];h=[(23793.5,6563),(23797,6567),(23802.5,6571.2),(23807.6,6576)];l['l']=LineString(h+c)
        rr=_r5.Random(5);g=Polygon([(23791+math.cos(t*.5236)*(5.6+rr.uniform(-.9,.9)),6560+math.sin(t*.5236)*(4.4+rr.uniform(-.7,.7))) for t in range(12)]).buffer(1.5).buffer(-1.5);AR.append(dict(k='water',g=g,brook=1));_clear(g.buffer(1.5))
        for t in range(9): z=2.2+t*.47+rr.uniform(-.1,.1);PT.append((rr.choice(('rocks','stone','rock')),23791+math.cos(z)*7,6560+math.sin(z)*5.6,rr.uniform(0,6),rr.uniform(.5,.9)))
        for t in range(5): z=-.9+t*.4;PT.append(('reeds',23791+math.cos(z)*6.3,6560-math.sin(z)*5,0,rr.uniform(.6,.9)))
    def a1234():
        l=LineString(cho([(24904,7484),(24900,7440),(24909,7392),(24903,7342),(24895,7300),(24892,7254)]));RD.append(dict(l=l,w=3.4,c='path',n=None));surf(l,1.7);PT[:]=[p for p in PT if p[0] not in TREE or l.distance(Point(p[1:3]))>3.1 or not 24880<p[1]<24925]
        for k,s in enumerate(range(14,int(l.length)-8,26)): p,q=l.interpolate(s),l.interpolate(s+1);t=math.atan2(q.y-p.y,q.x-p.x);e=1 if k%2 else -1;PT.append(('lamp',p.x-math.sin(t)*2.7*e,p.y+math.cos(t)*2.7*e,t,1))
        for s in(88,170): p,q=l.interpolate(s),l.interpolate(s+1);t=math.atan2(q.y-p.y,q.x-p.x);PT.append(('bench',p.x-math.sin(t)*2.9,p.y+math.cos(t)*2.9,t,1))
    def court():
        r=_road((15935,12986.4),(16037.7,13082.2),'alley');a=min((a for a in AR if a['k']=='court'),key=lambda a:a['g'].centroid.distance(Point(15969,13020)));a['g']=max(_poly(a['g'].difference(r['l'].buffer(2.6))),key=lambda q:q.area);g=a['g'];AW=box(15935,12990,16000,13050)
        for i,p in enumerate(PT):
            if p[0] in('crate','barrel') and AW.contains(Point(p[1:3])) and not g.contains(Point(p[1:3])): c=g.centroid;PT[i]=(p[0],p[1]+(c.x-p[1])*.45,p[2]+(c.y-p[2])*.45,*p[3:])
    def houses():
        for q in((20898.1,7636.2,20905.8,7624.1),(13696.9,8101.7,13708.3,8110.6)):
            r=_road(q[:2],q[2:],'path');b=min((b for b in BL if b['k']=='shed'),key=lambda b:b['g'].distance(Point(q[:2])));n=max(_line(r['l'].difference(b['g'].buffer(-.2))),key=lambda l:l.length);r['l']=n;F[:]=[u for g in F for u in(_poly(g.difference(b['g'])) if g.intersects(b['g']) else [g])]
        r=min((r for r in RD if r['c']=='path'),key=lambda r:r['l'].distance(Point(15118,6896))+abs(r['l'].length-123)*.1);H=[b['g'] for b in BL if b['g'].distance(r['l'])<4 and b['g'].distance(Point(15124,6900))<25];old=r['l'];n=[]
        for s in [k*1.5 for k in range(int(old.length/1.5)+1)]+[old.length]:
            p=old.interpolate(s);p=(p.x,p.y)
            for _k in range(3):
                for h in H:
                    d=h.distance(Point(p))
                    if d<1.75:
                        q=nearest_points(h.exterior,Point(p))[0];s_=-1 if h.contains(Point(p)) else 1;dx,dy=(p[0]-q.x)*s_,(p[1]-q.y)*s_;m=math.hypot(dx,dy) or 1;p=(q.x+dx/m*1.8,q.y+dy/m*1.8)
            n.append(p)
        k=next((k for k,p in enumerate(n) if p[0]>15128.6 and p[1]<6907.6),0);n=n[k:]                    # it comes out between the two houses, not once round the first
        r['l']=LineString(n).simplify(.25);surf(r['l'],1.3,old.buffer(1.9).intersection(box(15085,6880,15150,6912)))
    def bridges():
        B=[l['l'] for l in LN if l['k'] in('brook','drain','canal','ditch','rill')];TB=STRtree(B)
        for r in RD:
            if r['c'] not in('path','trail','alley','track'): continue
            for i in TB.query(r['l'],predicate='intersects'):
                x=r['l'].intersection(B[int(i)])
                for p in getattr(x,'geoms',[x]):
                    p=p.centroid;s=r['l'].project(p)
                    if any(g.distance(p)<4 for K in('br','tn','ov') for g in(r.get(K) or [])) or s<3 or s>r['l'].length-3: continue
                    r['br']=list(r.get('br') or [])+[_ss(r['l'],s-3.4,s+3.4)];r['bt']=(list(r.get('bt') or [])+[9]*len(r['br']))[:len(r['br'])-1]+[9];_N['little bridge over a ditch']+=1
    TREE={'round','birch','pine','fir','bush','shrub','redmaple','orange_t','ginkgo','sakura','maple','oak','tree','poplar','cedar','spruce','willow','palm'}
    for no,fn in(('38',a38),('502',a502),('672',a672),('894',a894),('464',a464),('1264',a1264),('1321',a1321),('1324',a1324),('1234',a1234),('court',court),('houses',houses),('bridges',bridges)): step(no,fn)
@_l26(12301)
def _():                                                   # its pavements go with the lane up to the railway, both sides, no thorn
    r=min((r for r in RD if r['c']=='lane'),key=lambda r:r['l'].distance(Point(12269.8,6780))+abs(r['l'].length-138)*.05);L=r['l'];S=W['surf'];rail=min((q['l'] for q in W['rails']),key=lambda l:l.distance(Point(12270,6780)));Z=box(12252,6757,12282,6786).intersection(L.buffer(6.5,cap_style=2))
    from shapely.ops import substring as _ss
    L=L if L.coords[0][1]<L.coords[-1][1] else LineString(L.coords[::-1]);X=L.intersection(rail);X=min(getattr(X,'geoms',[X]),key=lambda q:q.distance(Point(12270,6780)));sx=L.project(X);H=lambda s:1.8+.5*max(0,1-s/9)                # the lane comes 4.6 m wide and narrows to 3.6 m over 9 m
    K=unary_union([LineString([(12260.4,6760),(12263,6765.2),(12264.4,6767.2)]).buffer(2.25,cap_style=2)]+[_ss(L,k*.75,k*.75+.8).buffer(H(k*.75),cap_style=2,join_style=2) for k in range(int((sx+3)/.75))]).buffer(.4).buffer(-.4);top=_ss(L,0,sx-6.2);P=top.buffer(4.1,cap_style=2).difference(K.buffer(.02));N=[q for q in _poly(P) if q.area>3]
    o=[g for g in S['w'] if g.intersects(Z)];cut=[q for g in o for q in _poly(g.difference(Z))];nw=_poly(unary_union(cut+N).buffer(.06).buffer(-.05));nw=[q for q in nw if q.area>3]
    S['w'][:]=[g for g in S['w'] if not any(g is q for q in o)]+nw;AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].intersects(Z))]+[dict(k='walk',g=g) for g in nw]
    i=next((i for i,g in enumerate(S['m'][1]) if g.distance(Point(12269.8,6776))<.5),None)
    if i is not None: S['m'][1][i]=max(_poly(unary_union([S['m'][1][i],K]).buffer(.5).buffer(-1).buffer(.5)),key=lambda q:q.area)
    _N['pavements of the desert lane']+=1
@_l26(24480)
def _():                                                   # 枫林旧宫: the channel runs outside the inner wall, not through it, and stone ways lead from the gates to the galleries
    n=0
    for a in AR:
        if a['k']=='water' and a.get('canal') and a['g'].bounds[0]>24405 and a['g'].bounds[2]<24420 and 6190<a['g'].bounds[1]<6370: x=a['g'];a['g']=Polygon([(p-6.2,q) for p,q in x.exterior.coords]);_clear(a['g'].buffer(1.2));n+=1
    U=unary_union([box(24477,6384,24481.4,6413),box(24476.6,6421,24481,6467),box(24426.4,6383.2,24533.6,6387),box(24426.4,6324,24430.2,6387),box(24529.8,6324,24533.6,6387)]).difference(unary_union([b['g'].buffer(.2) for b in BL if b['g'].distance(Point(24480,6390))<110]))
    for g in _poly(U): AR.append(dict(k='pkwalk',g=g,pri=3))
    PT[:]=[p for p in PT if p[0] in('toro','lamp','lantern') or not(24420<p[1]<24540 and 6320<p[2]<6470) or not U.buffer(.8).contains(Point(p[1:3]))]
    _N['old palace: channel and stone ways']+=n
@_l26(24481)
def _():                                                   # ways, raked beds and channels that lay under a court of gravel are seen now
    n=0;G=[a for a in AR if a['k']=='gravelc' and a.get('pri') is None and a['g'].area>800]
    for g in G:
        if any(a['k'] in('pkwalk','raked','water') and (a.get('pri') or 9)<3 and a['g'].area>40 and g['g'].covers(a['g'].representative_point()) and a['g'].intersection(g['g']).area>.6*a['g'].area for a in AR): g['pri']=1.9;n+=1
    _N['courts of gravel put under their ways']=n
@_l26(6500)
def _():                                                   # the road of the fruit growers opens into their yard; the football field of 桥头村 has its own way in, not one across a garden
    S=W['surf'];z=Polygon([(6489,7299.5),(6513,7306.5),(6513,7330),(6485,7322)]);y=min((a for a in AR if a['k']=='yard'),key=lambda a:a['g'].distance(Point(6530,7312)) if a['g'].area<2500 else 9e9)
    y['g']=unary_union([y['g'],z.buffer(2).buffer(-2)]).buffer(1.5).buffer(-1.5);z=y['g'].intersection(box(6470,7290,6520,7340))
    for k in S['m']: S['m'][k]=[q for g in S['m'][k] for q in (_poly(g.difference(z)) if g.intersects(z) else [g])]
    for k in('w','f'): S[k][:]=[q for g in S[k] for q in (_poly(g.difference(z)) if g.intersects(z) else [g])]
    S['ed'][:]=[q for g in S['ed'] for q in (_line(g.difference(z.buffer(.3))) if g.intersects(z) else [g])]
    for a in AR:
        if a['k']=='walk' and a['g'].intersects(z): a['g']=a['g'].difference(z)
    r=min((r for r in RD if r['c']=='path' and r['l'].length<30),key=lambda r:r['l'].distance(Point(7638.6,4998.6))+abs(r['l'].centroid.x-7642));RD.remove(r);q=r['l'].buffer(1.9).difference(box(7600,4960,7632.6,5010))
    S['f'][:]=[t for g in S['f'] for t in (_poly(g.difference(q)) if g.intersects(q) else [g])];_N['yard at a road end']+=1
@_l26(6318)
def _():                                                   # every little bridge of a trail is drawn
    for r in RD:
        if r['c']=='trail' and r.get('br'):
            t=(list(r.get('bt') or [])+[0]*99)[:len(r['br'])];n=[k or (2 if u.length<8 else 3) for k,u in zip(t,r['br'])]
            if n!=t: r['bt']=n;_N['trail bridges drawn']+=1
@_l26(24917)
def _():                                                   # no trunk stands against a wall, and a tree close to a house stays small enough not to lie on the roof
    G=[b['g'] for b in BL];T=STRtree(G);K={'round','redmaple','palm','pine','ginkgo','sakura','orange_t','birch','bamboo_t','jpine'};o=[]
    for p in PT:
        if p[0] in K and not(1400<p[1]<4900 and 2300<p[2]<5200):
            j=T.query_nearest(Point(p[1:3]),max_distance=3.2)
            if len(j):
                d=G[int(j[0])].distance(Point(p[1:3]))
                if d<1.6: _N['trees taken from the walls']+=1;continue
                if p[4]>.72: p=(*p[:4],.72,*p[5:]);_N['trees by a house kept small']+=1
        o.append(p)
    PT[:]=o
@_l26(8784)
def _():                                                   # the bare houses of 小叶镇, 海边小镇, 东岔口 and 落羽村 get yards
    exec(open('/tmp/h/plots25.py').read(),globals());_N['yards for bare houses']=len(plots25())
print('late26',dict(_N),flush=True)
