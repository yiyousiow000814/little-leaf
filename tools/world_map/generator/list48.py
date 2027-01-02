# ends of zebras, a junction of 灯河港 made anew, lines at junctions, vehicles that overlapped, scraps of bands
import json,time
from shapely.strtree import STRtree as _T48
from shapely.ops import substring,linemerge,snap
from shapely.affinity import rotate as _rt48,translate as _tr48
_Q48=_c28.Counter()
_ls48=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.3]
_ln48=lambda g:_ls48(linemerge(g)) if g.geom_type=='MultiLineString' else _ls48(g)
def _resurf48(new,Z,kind,only=None):      # inside Z the asphalt becomes `new`; what is taken away turns into pavement along the road and grass beyond
    old=[(m,i,g) for m,v in S['m'].items() for i,g in enumerate(v) if g.intersects(Z)];O=unary_union([g.intersection(Z).buffer(.03) for *_,g in old]);R=O.difference(new.buffer(.05)).intersection(Z)
    if only is not None: R=unary_union([g for g in _pg(R.buffer(-1.9).buffer(1.95).intersection(R),1) if only(g)] or [Polygon()])
    if R.is_empty: return 0
    if only is not None: V=O.difference(R.buffer(.05));R=unary_union([R]+[g.buffer(.05) for g in _pg(V.difference(V.buffer(-1.7).buffer(1.75)).intersection(R.buffer(9)),.2) if g.distance(R)<.5])
    A=new.intersection(Z).difference(O) if only is None else Polygon()
    for m,i,g in old: S['m'][m][i]=None;S['m'][m].extend(_pg(g.difference(R),.4))
    for m in S['m']: S['m'][m][:]=[g for g in S['m'][m] if g is not None]
    if not A.is_empty: S['m'][kind].extend(_pg(A.buffer(.05),.3))
    near=[g for v in S['m'].values() for g in v if g.distance(Z)<4];solid=R if only is not None else Polygon();U=unary_union([g.buffer(.02) for g in near]);hb=unary_union([b['g'] for b in BL if b['g'].distance(Z)<5]);P=U.buffer(3).difference(U).intersection(R.buffer(.1).union(A.buffer(3.2))).union(solid).difference(hb.buffer(.1)).intersection(Z.buffer(3))
    wi=[i for i,g in enumerate(S['w']) if g.distance(P)<.3];W1=unary_union([S['w'][i].buffer(.06) for i in wi]+[P.buffer(.08)]).buffer(.7 if only is not None else 0).buffer(-.76 if only is not None else -.06).difference(U).difference(hb);S['w'][:]=[g for i,g in enumerate(S['w']) if i not in set(wi)]+_pg(W1,1)
    ai=[a for a in AR if a['k']=='walk' and a['g'].distance(P)<.3]
    if ai: AR[:]=[a for a in AR if not any(a is b for b in ai)];AR.extend(dict(ai[0],g=g) for g in _pg(W1,1))
    H=unary_union([R,A,P]).buffer(.5)
    for k in('ed',): S[k][:]=[u for e in S[k] for u in(_ls48(e.difference(H)) if e.intersects(H) else [e])]
    S['ed'].extend(_ln48(U.boundary.intersection(H)))
    S['f']=[z for g in S['f'] for z in(_pg(g.difference(A),.5) if g.intersects(A) else [g])]
    for a in AR:
        if a['k'] in('grassverge','verge') and a['g'].intersects(U): a['g']=a['g'].difference(U)
    PT[:]=[p for p in PT if not(p[0] in('grate','lamp','gaslamp','lantern','glowlamp') and R.distance(Point(p[1:3]))<.8 and P.distance(Point(p[1:3]))>.3) and not(A.buffer(.6).distance(Point(p[1:3]))==0 and not p[0].startswith('zeb'))]
    return round(R.area)
def _deng48():                            # 站前坡 comes into 眠风环路 square, instead of running into it along 50 m
    r=min((r for r in RD if r.get('n')=='站前坡' and r['c']=='street'),key=lambda r:r['l'].distance(Point(24240,13299)));h=min((r for r in RD if r.get('n')=='眠风环路' and r['c']=='hw'),key=lambda r:r['l'].distance(Point(24218,13309)))
    c=[z[:2] for z in r['l'].coords];i=min(range(len(c)),key=lambda i:math.dist(c[i],(24190.3,13277.8)))
    keep=c[:i] if i>len(c)/2 else c[i+1:][::-1];keep=[z for z in keep if z[0]>24241]
    t=h['l'].interpolate(h['l'].project(Point(24216.8,13308.6)));B=[keep[-1],(24247,13301.8),(24239,13298.4),(24232.5,13296.9),(24227.2,13299.3),(24222.3,13303.4),(t.x,t.y)]
    for _ in range(3): B=[B[0]]+[z for a,b in zip(B,B[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[B[-1]]
    nl=LineString(keep[:-1]+B);r['l']=nl if i>len(c)/2 else LineString(list(nl.coords)[::-1]);s=[x for x in RD if x['c']=='rural' and x['l'].distance(Point(24229.1,13294.2))<3]
    for x in s:
        q=[z[:2] for z in x['l'].coords];e=0 if math.dist(q[0],(24229,13294))<math.dist(q[-1],(24229,13294)) else -1;y=nl.interpolate(nl.project(Point(24230.5,13297)));q=[(y.x,y.y)]+[z for z in q if z[1]<13290] if e==0 else [z for z in q if z[1]<13290]+[(y.x,y.y)];x['l']=LineString(q)
    Z=Polygon([(24190,13262),(24236.5,13282),(24243,13292),(24239,13304),(24229,13331),(24205,13306),(24191,13290)]).difference(Point(24165,13250).buffer(33.5)).intersection(box(24194,13274.5,24260,13340));A=[(nl,r['w']),(h['l'],h['w'])]+[(x['l'],x['w']) for x in s]
    N=unary_union([l.buffer(w/2,cap_style=2) for l,w in A]);N=unary_union([N,Point(24165,13250).buffer(34),Polygon([(24186,13266),(24193,13271.5),(24200.5,13279),(24208.5,13288.2),(24214,13296),(24203,13296),(24190,13286)])]);N=N.buffer(6).buffer(-6);_Q48['灯河港 m2']=_resurf48(N,Z,5)
    PT[:]=[p for p in PT if not(p[0]=='bs_tram' and math.dist(p[1:3],(24222.5,13285.7))<3)];PT.append(('bs_tram',24285.4,13311.4,-2.71,1))
    S['jz']=[z for z in S['jz'] if math.dist(z[:2],(24188,13273))>2]+[(24188.,13273.,unary_union([z[2] for z in S['jz'] if math.dist(z[:2],(24188,13273))<=2]+[Z]).buffer(.1).buffer(0))]
def _tri48():                             # a sliver of grass between a bus bay and its pavement, and the loose kerb there
    p=Point(24231,13331);C=p.buffer(14);U=unary_union([g for v in S['m'].values() for g in v if g.distance(p)<30]);W0=unary_union([g for g in S['w'] if g.distance(p)<14]);X=unary_union([U,W0]).buffer(1.6).buffer(-1.6).difference(unary_union([U,W0])).intersection(C)
    i=max((i for i,g in enumerate(S['w']) if g.distance(p)<14),key=lambda i:S['w'][i].area);S['w'][i]=max(_pg(unary_union([S['w'][i],X.buffer(.05)]).difference(U),1),key=lambda g:g.area)
    for a in AR:
        if a['k']=='walk' and a['g'].distance(p)<14: a['g']=max(_pg(unary_union([a['g'],X.buffer(.05)]).difference(U),1),key=lambda g:g.area)
    B=U.boundary.buffer(.35);S['ed'][:]=[u for e in S['ed'] for u in(_ls48(unary_union([e.difference(C),e.intersection(C).intersection(B)])) if e.intersects(C) else [e])]
def _nose48():                            # where two roads meet at a sharp angle the pavement runs on between them
    for q in((8995,7424),(8415,7092),(15013,6847),(8219,7118),(9011,6765),(8869,7414),(3940,7610)):
        p=Point(q);L=[r for r in RD if r['c'] in('hw','main','street','rural','lane','ramp') and r['l'].distance(p)<48 and r['l'].length>1];N=unary_union([r['l'].buffer(r['w']/2+.3) for r in L]);N=N.buffer(4.5).buffer(-4.5)
        n=_resurf48(N,p.buffer(42),0,lambda g:g.area>22);_Q48['noses']+=1;_Q48['nose m2']+=n
def _tact48():                            # tactile paving lies across the end of the zebra, as wide as the zebra, just behind the kerb
    M=[g for v in S['m'].values() for g in v];t=_T48(M);w=_T48(S['w']);n0=sum(p[0]=='tactile' for p in PT);Z=[p for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit()];PT[:]=[p for p in PT if p[0]!='tactile'];new=[];h=_T48([b['g'] for b in BL])
    for z in Z:
        L=int(z[0][3:])*z[4];a=z[3];c,s=math.cos(a),math.sin(a)
        for sg in(1,-1):
            P=lambda u,v:Point(z[1]+c*u*sg-s*v,z[2]+s*u*sg+c*v)
            def kerb(v):
                for i in range(int(L*4),int(L*10)+32):
                    u=i*.1
                    if not len(t.query(P(u,v),predicate='intersects')): return u
            k=[kerb(v*z[4]) for v in(-1.45,0,1.45)]
            if k[1] is None: _Q48['no kerb']+=1;continue
            if not len(w.query(P(k[1]+.7,0),predicate='intersects')): _Q48['no pavement there']+=1;continue
            e=math.atan2(k[2]-k[0],2.9*z[4]) if None not in(k[0],k[2]) and abs(k[2]-k[0])<1.7 and abs(k[1]-(k[0]+k[2])/2)<.5 else 0;u0=k[1] if e else max(x for x in k if x is not None and x<k[1]+1.2);o=P(u0+.8*z[4]/math.cos(e),0)
            # direction of the strip: across the zebra, turned with the kerb
            q=P(u0+.8+math.sin(e),math.cos(e));q0=P(u0+.8,0);r=math.atan2(q.y-q0.y,q.x-q0.x);b=_tr48(_rt48(box(-1.6*z[4],-.4*z[4],1.6*z[4],.4*z[4]),r,origin=(0,0),use_radians=True),o.x,o.y)
            if any(M[i].intersection(b).area>.25 for i in t.query(b)): _Q48['touches the road']+=1
            new.append(('tactile',round(o.x,2),round(o.y,2),round(r,4),z[4]))
    B=_T48([Point(p[1:3]) for p in new]);PT[:]=[p for p in PT if p[0] not in('lamp','gaslamp','lantern','bin','bench','bollard','planter','pottedtree','bike','round','vending','letterbox') or not len(B.query(Point(p[1:3]),predicate='dwithin',distance=1.3))]
    n1=len(PT);PT[:]=[p for p in PT if p[0] not in('round','ginkgo','sakura','maple','pottedtree','birch','redmaple','pine','palm','jpine','cloudtree','orange_t','olive','bush') or not len(B.query(Point(p[1:3]),predicate='dwithin',distance=3.2 if p[0]!='bush' else 1.6))];_Q48['trees over a crossing']=n1-len(PT)
    PT.extend(new);_Q48['tactile before']=n0;_Q48['tactile now']=len(new)
def _lines48():
    OK=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and r['l'].length>4 and not r.get('tn') and not r.get('gone')];L=[LineString([z[:2] for z in r['l'].coords]) for r in OK];T=_T48(L);RB=[(z['x'],z['y'],z['半径']) for z in json.load(open('/tmp/h/roundabouts.json'))]
    Zb=[Point(p[1:3]) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit()];zt=_T48(Zb);sg=_T48([Point(p[1:3]) for p in PT if p[0] in('signal','stopline')]);gw=[p for p in PT if p[0]=='giveway'];gt=_T48([Point(p[1:3]) for p in gw])
    br=lambda r,p:any(b.distance(p)<14 for b in(r.get('br') or []) if hasattr(b,'distance'))
    done=[];mk=S['mk'];add=[]
    for i,r in enumerate(OK):
        for e in(0,-1):
            p=Point(L[i].coords[e])
            if any(p.distance(d)<3 for d in done) or any(math.dist((p.x,p.y),b[:2])<b[2]+16 for b in RB): continue
            arms=[]
            for j in T.query(p,predicate='dwithin',distance=1.5):
                s=L[j].project(p)
                for d in(-1,1):
                    room=s if d<0 else L[j].length-s
                    if room>7:
                        q=L[j].interpolate(s+d*min(room,14));h=math.dist((q.x,q.y),(p.x,p.y)) or 1;arms.append((int(j),s,d,room,((q.x-p.x)/h,(q.y-p.y)/h)))
            done.append(p)
            if len(arms)!=3: continue
            pr=min(((a,b) for a in range(3) for b in range(a)),key=lambda x:arms[x[0]][4][0]*arms[x[1]][4][0]+arms[x[0]][4][1]*arms[x[1]][4][1]);dot=arms[pr[0]][4][0]*arms[pr[1]][4][0]+arms[pr[0]][4][1]*arms[pr[1]][4][1]
            if dot>-.8: continue
            A,B=arms[pr[0]],arms[pr[1]];C=arms[3-pr[0]-pr[1]];cut=lambda X,n:[L[X[0]].interpolate(X[1]+X[2]*u) for u in [x*1.5 for x in range(int(min(X[3],n)/1.5))]]
            a,b=cut(A,36),cut(B,36);G=LineString([(z.x,z.y) for z in a[::-1]+b[1:]]) if len(a)>1 and len(b)>1 else None
            if G is None: continue
            o=G.project(p);sig=len(sg.query(p,predicate='dwithin',distance=24))
            lo=(None,);hi=(None,)
            for k,l in mk:
                if k in'e' or l.distance(p)>36: continue
                m=[(G.project(Point(z)),Point(z).distance(G)) for z in l.coords];m=[x for x,y in m if y<1.6 and 0<x<G.length]
                if not m: continue
                if min(m)<o-1 and max(m)>o+1: lo=hi=('has',);break
                if max(m)<=o+1 and (lo[0] is None or max(m)>lo[1]): lo=(k,max(m))
                if min(m)>=o-1 and (hi[0] is None or min(m)<hi[1]): hi=(k,min(m))
            if lo[0] not in(None,'has') and hi[0] not in(None,'has') and not sig and hi[1]-lo[1]>3:
                x=substring(G,lo[1]+(2.4 if lo[0]!='h' else 4),hi[1]-.5)
                if x.length>3 and not len(zt.query(x,predicate='dwithin',distance=2.5)): add.append((lo[0],x));_Q48['centre line through']+=1
            rs=OK[C[0]];rt=OK[A[0]]
            if rs['c'] in('main','street','rural','hw') and rs['w']>=5 and not br(rs,p):
                gl=substring(L[C[0]],*sorted((C[1],C[1]+C[2]*min(C[3],30))));N_=[]
                for x,(k,l) in enumerate(mk):                       # the edge line opens for the side road
                    if k=='e' and l.intersects(gl) and l.distance(p)<30: N_.append(x)
                for x in N_[::-1]:
                    k,l=mk.pop(x);mk.extend(('e',u) for u in _ls48(l.difference(gl.buffer(rs['w']/2+4,cap_style=2))) if u.length>1.5);_Q48['edge lines opened']+=1
                if sig: continue
                s=next((u*.25 for u in range(4,int(min(C[3]-2,26)*4)) if G.distance(L[C[0]].interpolate(C[1]+C[2]*u*.25))>=rt['w']/2+1.1),None)
                if s is None: continue
                c=L[C[0]].interpolate(C[1]+C[2]*s);q=L[C[0]].interpolate(C[1]+C[2]*(s+1));d=(c.x-q.x,c.y-q.y);h=math.hypot(*d) or 1;d=(d[0]/h,d[1]/h);v=(d[1],-d[0]);g=(c.x+v[0]*rs['w']/4,c.y+v[1]*rs['w']/4)
                if len(gt.query(Point(g),predicate='dwithin',distance=12)) or any(math.dist(g,z[1:3])<8 for z in add if z[0]=='giveway'): continue
                if len(zt.query(Point(g),predicate='dwithin',distance=2.6)): _Q48['give way: zebra is there']+=1;continue
                add.append(('giveway',round(g[0],2),round(g[1],2),round(math.atan2(d[1],d[0])-math.pi/2,4),round((rs['w']/2-.7)/6,3)));_Q48['give way']+=1
    PT.extend(z for z in add if z[0]=='giveway');mk.extend(z for z in add if z[0]!='giveway')
    ch=[(r,LineString([z[:2] for z in r['l'].coords])) for r in OK]                              # any edge line still drawn across a side road
    ct=_T48([c for _,c in ch])
    for x in range(len(mk)-1,-1,-1):
        k,l=mk[x]
        if k!='e': continue
        H=[]
        for j in ct.query(l,predicate='intersects'):
            r,c=ch[j]
            if br(r,l.intersection(c).representative_point()): continue
            H.append(l.intersection(c).buffer(r['w']/2+3.5))
        if H: mk.pop(x);mk.extend(('e',u) for u in _ls48(l.difference(unary_union(H))) if u.length>1.5);_Q48['edge lines opened']+=1
def _bands48():
    al=_T48([g for v in S['m'].values() for g in v]);U=list(al.geometries);k=[]
    for b in S['bo']:
        n=[b.interpolate(f/8,normalized=True) for f in range(1,8)];g=unary_union([U[i] for i in al.query(b.buffer(4))]);d=sum(g.boundary.distance(p)<.95 for p in n) if not g.is_empty else 9
        W_=unary_union([U[i] for i in al.query(b.buffer(4))]).buffer(.06);c=b.interpolate(.5,normalized=True);x,y=b.coords[0],b.coords[-1];h=math.dist(x[:2],y[:2]) or 1;e=((y[0]-x[0])/h,(y[1]-x[1])/h);X=LineString([(c.x-e[0]*14,c.y-e[1]*14),(c.x+e[0]*14,c.y+e[1]*14)]).intersection(W_);X=max((u for u in _ls48(X) if u.distance(c)<.6),key=lambda u:u.length,default=None)
        if X is None or b.length<X.length*.62: _Q48['scraps of bands']+=1;continue
        k.append(b)
    S['bo'][:]=k
def _veh48():
    SZ={'cont':(12.2,2.45),'lorry':(10.6,2.8),'van':(7.4,2.6),'gtruck':(8.6,2.7),'bus':(10.8,2.9),'firetruck':(7.6,2.6),'ambulance':(5.6,2.3),'digger':(7,3.6),'car':(5,2.1)};RK=dict(bus=0,firetruck=1,ambulance=1,gtruck=2,lorry=3,van=4,digger=4,cont=5,car=6)
    kd=lambda k:'cont' if k.startswith('cont_') else 'car' if k in('car','car2','car_r','car_g','car_y','car_w','car_v') else k
    by=_T48([Point(p[1:3]) for p in PT if p[0]=='bay']);bp=[p for p in PT if p[0]=='bay']
    for i,p in enumerate(PT):                                  # cars stand along their bays
        if kd(p[0])=='car' and bp:
            j=by.query_nearest(Point(p[1:3]))[0];b=bp[j]
            if math.dist(b[1:3],p[1:3])<1.2 and abs(math.cos(p[3]-b[3]))>.9: PT[i]=(p[0],p[1],p[2],b[3]+math.pi/2,*p[4:]);_Q48['cars turned into their bay']+=1
    V=[(i,p,kd(p[0])) for i,p in enumerate(PT) if kd(p[0]) in SZ];F=lambda p,k,x=None,y=None:_tr48(_rt48(box(-SZ[k][0]/2,-SZ[k][1]/2,SZ[k][0]/2,SZ[k][1]/2),p[3],origin=(0,0),use_radians=True),p[1] if x is None else x,p[2] if y is None else y)
    R={i:F(p,k) for i,p,k in V};I=list(R);T=_T48([R[i] for i in I]);K={i:k for i,_,k in V};blk=_T48([b['g'] for b in BL]+[g for v in S['m'].values() for g in v]+[l['l'].buffer(.3) for l in LN if l['k'] in('fence','lowwall','wall','hedge')]+list(S['w']));gone=set();moved={}
    yd=[a['g'] for a in AR if a['k'] in('yard','quay','plaza','gravelc','gravel','asphalt','court','parking') and a['g'].area>60];yt=_T48(yd)
    pairs=[(I[a],I[b]) for a in range(len(I)) for b in T.query(R[I[a]]) if b>a and R[I[a]].intersection(R[I[b]]).area>.45]
    for a,b in pairs:
        if a in gone or b in gone: continue
        lo,hi=(a,b) if RK[K[a]]>RK[K[b]] or (RK[K[a]]==RK[K[b]] and a>b) else (b,a);ra=moved.get(lo,R[lo]);rb=moved.get(hi,R[hi])
        if ra.intersection(rb).area<=.2: continue
        p=PT[lo];k=K[lo];ok=None;home=[yd[int(i)] for i in yt.query(Point(p[1:3]),predicate='within')]
        for d in [x*.5 for x in range(2,29)]:
            for an in range(8):
                x,y=p[1]+math.cos(p[3]+an*math.pi/4)*d,p[2]+math.sin(p[3]+an*math.pi/4)*d;g=F(p,k,x,y);gb=g.buffer(.5)
                if len(blk.query(g,predicate='intersects')) or (home and not any(h.contains(g) for h in home)): continue
                if any(moved.get(I[int(j)],R[I[int(j)]]).intersects(gb) for j in T.query(g.buffer(16)) if I[int(j)]!=lo and I[int(j)] not in gone): continue
                ok=(x,y,g);break
            if ok: break
        if ok and k!='car': PT[lo]=(p[0],round(ok[0],2),round(ok[1],2),*p[3:]);moved[lo]=ok[2];_Q48['moved '+k]+=1
        else: gone.add(lo);_Q48['taken out '+k]+=1
    for i,p,k in V:                                            # a container stands wholly on its yard
        if k=='cont' and i not in gone:
            g=moved.get(i,R[i]);c=Point(PT[i][1:3]);h=[yd[int(j)] for j in yt.query(c,predicate='within')]
            if not h or max(x.intersection(g).area for x in h)<.96*g.area: gone.add(i);_Q48['container over the edge']+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in gone]
def _hole48():                            # the asphalt of 滑雪坡路 had got lost: laid again between its kerbs
    C=box(11190,3150,11480,3520);M0=[g for v in S['m'].values() for g in v if g.intersects(C)];U=unary_union([g.buffer(.05) for g in M0]);L=[r for r in RD if r['c'] in('hw','main','street','rural') and r['l'].length>3 and r['l'].intersects(C) and not r.get('tn')]
    miss=[u for r in L for u in _ls48(r['l'].difference(U)) if u.length>2 and u.intersects(C)]
    if not miss: return
    A=unary_union([r['l'].intersection(C.buffer(20)).buffer(r['w']/2+.05,cap_style=2) for r in L]).buffer(5).buffer(-5);A=unary_union([A.difference(U),U.intersection(C).intersection(A)]).difference(unary_union([g for g in S['w'] if g.intersects(C)]));D=[g for g in _pg(A.difference(U),1) if any(g.intersects(m) for m in miss)]
    m=min((g.distance(D[0]),k) for k,v in S['m'].items() for g in v)[1];S['m'][3].extend(g.buffer(.05) for g in D);_Q48['road surface laid again m2']=round(sum(g.area for g in D));print('hole',m,[round(g.area) for g in D])
    N=unary_union([g for v in S['m'].values() for g in v if g.intersects(C)]+[]).buffer(.1);W_=unary_union([g for g in S['w'] if g.intersects(C)]);Q=unary_union(D).buffer(1.2);S['ed'][:]=[u for e in S['ed'] for u in(_ls48(e.difference(Q)) if e.intersects(Q) else [e])];S['ed'].extend(_ln48(N.buffer(-.1).boundary.intersection(Q)))
def _over48():                            # no level crossing where the railway goes over the road on a bridge
    B=[b for r in W['rails'] for b in(r.get('br') or []) if hasattr(b,'distance')];b=_T48(B);n=len(PT)
    bad=[p[1:3] for p in PT if p[0]=='xing' and B[b.query_nearest(Point(p[1:3]))[0]].distance(Point(p[1:3]))<4]
    PT[:]=[p for p in PT if not(p[0] in('xing','barrier') and any(math.dist(p[1:3],q)<3 for q in bad))];_Q48['crossings under a bridge out']=len(bad)
def _join48():                            # a path runs right up to the kerb of the road it meets
    from shapely import clip_by_rect as _clip
    M=[g for v in S['m'].values() for g in v];MB=[g.boundary for g in M];mt=_T48(M);ft=_T48(list(S['f']));ob=_T48(list(S['w'])+[b['g'] for b in BL]);N=[]
    for r in RD:
        if r['c'] not in('path','track','trail','alley') or r['l'].length<3 or r.get('tn') or r.get('br'): continue
        l=LineString([z[:2] for z in r['l'].coords]);h=mt.query(l,predicate='dwithin',distance=.4)
        if not len(h): continue
        P=[]
        for i in h:
            x=l.intersection(MB[i]);P+=[p for p in getattr(x,'geoms',[x]) if p.geom_type=='Point' and not p.is_empty]
            P+=[Point(l.coords[e]) for e in(0,-1) if 0<M[i].distance(Point(l.coords[e]))<.5]
        z=[]
        for p in P[:12]:
            b=(p.x-9,p.y-9,p.x+9,p.y+9);U=unary_union([_clip(M[i],*b) for i in mt.query(p,predicate='dwithin',distance=9)]);G=_clip(l,*b).intersection(U.buffer(4.5)).buffer(r['w']/2-.03,cap_style=2).difference(U)
            f=[_clip(S['f'][i],*b) for i in ft.query(p,predicate='dwithin',distance=7)]
            if not f or G.is_empty: continue
            G=G.difference(unary_union(f+[_clip(ob.geometries[i],*b) for i in ob.query(G)]).buffer(.01));z+=[u for u in _pg(G,.12) if u.distance(U)<.2 and any(u.distance(q)<.2 for q in f)]
        if z: N+=z;_Q48['path led to the kerb']+=1
    if not N: return
    F=list(S['f']);t=_T48(F);use=_c28.defaultdict(list)
    for u in N: use[int(min(t.query(u,predicate='dwithin',distance=.3),key=lambda i:F[i].distance(u)))].append(u)
    out=[]
    for i,g in enumerate(F): out+=_pg(unary_union([g.buffer(.03)]+[u.buffer(.05) for u in use[i]]).buffer(-.03),.5) if i in use else [g]
    S['f'][:]=out
def _small48():
    An={'camel','horse','cow','sheep','deer','dog','goose','duck','hen','seal','egret'};t=_T48([b['g'] for b in BL])
    for i,p in enumerate(PT):
        if p[0] in An:
            h=t.query(Point(p[1:3]),predicate='within')
            if len(h):
                g=BL[int(h[0])]['g'].buffer(2);q=g.exterior.interpolate(g.exterior.project(Point(p[1:3])))
                PT[i]=(p[0],round(q.x,2),round(q.y,2),*p[3:]);_Q48['animals off a roof']+=1
    z=[p for p in PT if p[0][:3]=='zeb' and math.dist(p[1:3],(21239,7635.5))<6]
    for p in z:
        r=min((r for r in RD if r['c'] in('main','street','rural')),key=lambda r:r['l'].distance(Point(p[1:3])));l=r['l'];s=l.project(Point(p[1:3]));q=min((l.interpolate(s+17.),l.interpolate(s-17.)),key=lambda q:q.x);i=PT.index(p);PT[i]=(p[0],round(q.x,2),round(q.y,2),*p[3:]);_Q48['zebra before the bus yard moved']+=1
    for q in((25420,9807),(25403,11074),(25416,11055)):       # shelters of the tram stand clear of the crossing
        i=min((i for i,p in enumerate(PT) if p[0]=='bs_tram'),key=lambda i:math.dist(PT[i][1:3],q));p=PT[i];c=(math.cos(p[3]),math.sin(p[3]));bt=_T48([b['g'] for b in BL]);wt=_T48(S['w']);zz=[x[1:3] for x in PT if x[0][:3]=='zeb' or x[0].startswith(('bs_','busbox')) and x is not p]
        for d in [x for k in range(8,40) for x in(k,-k)]:
            x,y=p[1]+c[0]*d,p[2]+c[1]*d;f=[(x+c[0]*e,y+c[1]*e) for e in(-2.4,0,2.4)]
            if all(len(wt.query(Point(v),predicate='intersects')) for v in f) and not any(len(bt.query(Point(v),predicate='intersects')) for v in f) and min(math.dist((x,y),v) for v in zz)>11: PT[i]=(p[0],round(x,2),round(y,2),*p[3:]);_Q48['tram shelter moved']+=1;break
for _f in(_over48,_hole48,_deng48,_tri48,_nose48,_join48,_small48,_bands48,_veh48,_lines48,_tact48):
    _t0=time.time()
    try: _f();print(_f.__name__,round(time.time()-_t0,1),flush=True)
    except Exception as _e: import traceback;print('list48',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list48',dict(_Q48))
