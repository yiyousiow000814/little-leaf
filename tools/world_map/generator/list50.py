# junctions that were too open, give-way lines at the mouth of the side road, tactile strips that stay on the pavement, left-over triangles become small gardens
import json,time,random
_Q50b=_c28.Counter();_TL50=(1.6,.45,'x')
_WIDE50=[(10078,8758),(8709,7070),(8417,7086),(8899,7348),(24607,13360),(3487,7674),(8917,6866),(8321,7095),(8238,7182),(11467,8444),(5184,1149),(8520,6827),(9875,10178),(3548,7545),(23506,13195),(8863,6797),(9690,6946),(6368,11222),(24333,14219),(9010,6771),(9564,6950),(8932,6744),(16489,5399),(8329,7293),(9175,7653),(9209,6625),(15017,6851),(8923,7316),(3686,10243),(10096,8671),(8955,7434),(8432,6824),(9471,7313),(8981,7428),(8433,6631),(3927,7625),(23082,14762),(14278,7473),(13412,7500),(9082,7106),(21288,7971),(6516,11416),(3552,7548),(11473,2903),(9459,7686),(14223,7201),(9339,9857),(9225,7117),(21615,12635)]
def _lots50():                                   # little car parks that were laid over a lane or over somebody's garden: gone
    for x0,y0,x1,y1 in((25132,10499,25168,10520),(25243,10490,25256,10505)):
        PT[:]=[p for p in PT if not(x0<p[1]<x1 and y0<p[2]<y1 and (p[0].startswith(('bay','car')) or p[0] in('solcan','evpost','paypost','psign','barrier')))]
        AR[:]=[a for a in AR if not(a['k'] in('stall_a','stall_b','stall_g','stall_k','stall_s','parking','pkisle') and x0<a['g'].centroid.x<x1 and y0<a['g'].centroid.y<y1 and a['g'].area<900)]
_lots50()
def _off50():                                    # single crossings that led nowhere or stood twice in the same street
    X=((9358.3,7012.8),(9355.1,7013.6),(9354.5,7010.5),(9352.1,7014.4),(9364.4,7011.2),(26090,11856.3),(26095.1,11856.3),(26084.9,11856.3),(23810.4,13103.8),(23812.1,13108.7),(23808.7,13099.1))
    PT[:]=[p for p in PT if not((p[0][:3]=='zeb' or p[0] in('tactile','refuge','yield')) and any(math.dist(p[1:3],q)<1.3 for q in X))]
def _wide50():
    BX=[Point(p[1:3]) for p in PT if p[0] in('busbox','bayb','bay','bayg','bayh','arrow')]
    bt=_T48(BX);rt=_T48([r['l'] for r in RD])
    for q in _WIDE50:
        p=Point(q);L=[RD[int(i)] for i in rt.query(p,predicate='dwithin',distance=46) if RD[int(i)]['c'] in('hw','main','street','rural','lane','ramp') and RD[int(i)]['l'].length>1 and not RD[int(i)].get('tn')];B=(q[0]-60,q[1]-60,q[0]+60,q[1]+60)
        rr=max([5.5 if r['c'] in('main','hw') else 4 if r['c']=='street' else 3 for r in L if r['l'].distance(p)<9] or [3.5]);N=unary_union([_clip49(r['l'],*B).buffer(r['w']/2+.25) for r in L]+[BX[int(i)].buffer(9) for i in bt.query(p,predicate='dwithin',distance=40)]);N=N.buffer(rr).buffer(-rr)
        n=_resurf49(N,p.buffer(34),0,lambda g:g.area>9);_Q50b['junctions narrowed']+=n>0;_Q50b['asphalt taken out m2']+=n
def _yield50():                                  # every road that has to wait: the line across the lane that comes out, exactly where the mouth begins
    M=[g for v in S['m'].values() for g in v];mt=_T48(M);pk=_T48([a['g'] for a in AR if a['k'] in('parking','sandp','grass_p','snowlot')]);old=[p for p in PT if p[0]=='giveway'];keep=[p for p in old if len(pk.query(Point(p[1:3]),predicate='dwithin',distance=3.5))]
    bad=((24527,13385),(14215,5526),(21718,6759),(25143,10519));keep=[p for p in keep if all(math.dist(p[1:3],b)>16 for b in bad)];ks={id(p) for p in keep};PT[:]=[p for p in PT if p[0]!='giveway' or id(p) in ks]
    OK=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and r['l'].length>9 and not r.get('tn') and not r.get('gone')];L=[LineString([z[:2] for z in r['l'].coords]) for r in OK];T=_T48(L);rank={'hw':4,'main':3,'street':2,'rural':2,'lane':1};sg=_T48([Point(p[1:3]) for p in PT if p[0] in('signal','stopline')]);zt=_T48([Point(p[1:3]) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit()]);RB=[(z['x'],z['y'],z['半径']) for z in json.load(open('/tmp/h/roundabouts.json'))];have=[Point(p[1:3]) for p in PT if p[0]=='yield'];done=[]
    def wide(p,v):                               # free asphalt to both sides of p
        o=[]
        for sg_ in(1,-1):
            u=.4
            while u<13 and len(mt.query(Point(p.x+v[0]*u*sg_,p.y+v[1]*u*sg_),predicate='intersects')): u+=.4
            o.append(u)
        return o
    for i,r in enumerate(OK):
        l=L[i]
        for e in(0,-1):
            p=Point(l.coords[e]);js=[int(j) for j in T.query(p,predicate='dwithin',distance=1.6) if int(j)!=i];th=[j for j in js if 6<L[j].project(p)<L[j].length-6]
            if not th or any(math.dist((p.x,p.y),b[:2])<b[2]+16 for b in RB) or len(sg.query(p,predicate='dwithin',distance=26)) or r['w']<3.9: continue
            m=max(th,key=lambda j:(rank[OK[j]['c']],OK[j]['w']))
            if rank[OK[m]['c']]<rank[r['c']] or any(h.distance(p)<13 for h in have): continue
            if r['c']=='lane' and OK[m]['c']=='lane': continue
            s0=OK[m]['w']/2+.7;at=lambda s:l.interpolate(s if e==0 else l.length-s);f=None
            for k in range(0,56):
                s=s0+k*.25
                if s>l.length-3: break
                a,b=at(s+.6),at(s-.6);h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);v=(t[1],-t[0]);w=wide(at(s),v)
                if w[0]<r['w']/2+1.05 and w[1]<r['w']/2+1.6: f=(s,t,v,w);break
            if not f: _Q50b['mouth not found']+=1;continue
            s,t,v,w=f;c=at(s+.35);x,y=c.x+v[0]*w[0]/2,c.y+v[1]*w[0]/2
            if len(zt.query(Point(x,y),predicate='dwithin',distance=3.2)): _Q50b['a zebra does the work']+=1;continue
            PT.append(('yield',round(x,2),round(y,2),round(math.atan2(t[1],t[0])-math.pi/2,4),round((w[0]-.35)/3.4,3)));_Q50b['give way']+=1
def _tactclip50():                               # a strip that does not find room on the pavement gets narrower, then goes
    w=list(S['w']);t=_T48(w);o=[]
    for p in PT:
        if p[0]!='tactile': o.append(p);continue
        c=Point(p[1:3]);b=(p[1]-6,p[2]-6,p[1]+6,p[2]+6);U=unary_union([_clip49(w[int(i)],*b) for i in t.query(c,predicate='dwithin',distance=5)] or [Polygon()]).buffer(.06);ca,sa=math.cos(p[3]),math.sin(p[3]);ok=0
        for k in(1,.85,.7,.55):
            hl,hw=_TL50[0]*p[4]*k,_TL50[1]*p[4];g=Polygon([(p[1]+ca*x-sa*y,p[2]+sa*x+ca*y) for x,y in((-hl,-hw),(hl,-hw),(hl,hw),(-hl,hw))] if _TL50[2]=='x' else [(p[1]+ca*x-sa*y,p[2]+sa*x+ca*y) for x,y in((-hw,-hl),(hw,-hl),(hw,hl),(-hw,hl))])
            if g.difference(U).area<.05*g.area: ok=k;break
        if ok==1: o.append(p)
        elif ok: o.append((*p[:4],round(p[4]*ok,3)));_Q50b['tactile narrower']+=1
        else: _Q50b['tactile out']+=1
    PT[:]=o
def _twice50():                                  # one zebra, not two on each other
    Z=[i for i,p in enumerate(PT) if p[0][:3]=='zeb' and p[0][3:].isdigit()];t=_T48([Point(PT[i][1:3]) for i in Z]);dr=set()
    for a,i in enumerate(Z):
        if i in dr: continue
        for b in t.query(Point(PT[i][1:3]),predicate='dwithin',distance=3.4):
            j=Z[int(b)]
            if j>i and j not in dr and abs(math.cos(PT[i][3]-PT[j][3]))>.5: 
                d=(PT[j][1]-PT[i][1],PT[j][2]-PT[i][2]);across=abs(-d[0]*math.sin(PT[i][3])+d[1]*math.cos(PT[i][3]))
                if across>.9 or math.hypot(*d)<1.2: dr.add(j)
    PT[:]=[p for i,p in enumerate(PT) if i not in dr];_Q50b['zebra twice']=len(dr)
def _tri50():
    for q in((8903,7328),(8960,7019)):
        p=Point(q);b=(q[0]-40,q[1]-40,q[0]+40,q[1]+40);U=unary_union([_clip49(g,*b) for g in [g for v in S['m'].values() for g in v]+S['w'] if g.distance(p)<30]+[x['g'] for x in BL if x['g'].distance(p)<30]);F=[g for g in _pg(box(*b).difference(U)) if g.distance(p)<2 and g.area<900]
        for g in F:
            g=g.buffer(-.05);AR.append(dict(k='park',g=g,pri=1.3));rg=random.Random(int(g.area));got=[];c=g.representative_point()
            for _ in range(500):
                b=g.bounds;z=Point(rg.uniform(b[0],b[2]),rg.uniform(b[1],b[3]));tr=len(got)%2==0
                if g.buffer(-1.8 if tr else -1.1).contains(z) and all(z.distance(y)>4 for y in got) and len(got)<g.area/22+1: got.append(z);PT.append((rg.choice(('sakura','round','redmaple')),round(z.x,2),round(z.y,2),rg.uniform(0,6),.6) if tr else ('bench',round(z.x,2),round(z.y,2),rg.uniform(0,3),1))
            _Q50b['triangles with a garden']+=1
def _mini50():                                   # where several roads meet at slanting angles there is a wide empty surface: a small ring with a planted middle and a rim of setts that long vehicles may roll over
    from shapely import maximum_inscribed_circle
    J=[(10078,8758),(8417,7086),(8899,7348),(24607,13360),(8917,6866),(8321,7095),(8238,7182),(8520,6827),(9875,10178),(6368,11222),(8932,6744),(16489,5399),(8329,7293),(9175,7653),(15017,6851),(8923,7316),(3686,10243),(10096,8671),(8955,7434),(8432,6824),(9040,6838),(8709,7073),(3548,7545),(9690,6946),(9564,6950),(9010,6771)]
    M=[g for v in S['m'].values() for g in v];mt=_T48(M);L=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and r['l'].length>3 and not r.get('tn')];lt=_T48([r['l'] for r in L]);W['mini']=[]
    for qi,q in enumerate(J):
        b=(q[0]-17,q[1]-17,q[0]+17,q[1]+17);U=max(_pg(unary_union([_clip49(M[int(i)],*b).buffer(.03) for i in mt.query(box(*b),predicate='intersects')])),key=lambda g:g.area);m=maximum_inscribed_circle(U,.1);c=m.coords[0];R=m.length
        if R<7.9: continue
        r0=min(R-5,5.6);r1=r0-1.15;C=Point(c);o=C.buffer(r0,32);i_=C.buffer(r1,32)
        for v in S['m'].values(): v[:]=[z for g in v for z in(_pg(g.difference(o),.4) if g.intersects(o) else [g])]
        ring=o.difference(i_);S['w'].append(ring);wa=next(a for a in AR if a['k']=='walk');AR.append(dict(wa,g=ring));AR.append(dict(k='pkisle',g=i_,pri=1.9));S['ed'].extend([LineString(o.exterior.coords),LineString(i_.exterior.coords)])
        k_=C.buffer(R+1.5);S['mk'][:]=[(k,e) for k,l in S['mk'] for e in(_ls48(l.difference(k_)) if l.intersects(k_) else [l]) if e.length>.4]
        S['f']=[z for g in S['f'] for z in(_pg(g.difference(C.buffer(r0+.1)),.5) if g.intersects(o) else [g])]
        PT[:]=[p for p in PT if math.dist(p[1:3],c)>r0+.3 and not(p[0] in('yield','giveway','arrow') and math.dist(p[1:3],c)<R+9)]
        rg=random.Random(qi+50);big=r1>2.6;PT.append(((('round','sakura','ginkgo','birch','redmaple')[qi%5],round(c[0],2),round(c[1],2),rg.uniform(0,6),.6 if r1>3.2 else .42)) if big else ('flowerbed',round(c[0],2),round(c[1],2),0,.8))
        if big:
            for a in range(3+qi%3): z=6.283*a/(3+qi%3)+qi;PT.append(('blooms' if (a+qi)%2 else 'bush',round(c[0]+math.cos(z)*(r1-.9),2),round(c[1]+math.sin(z)*(r1-.9),2),z,.6))
        W['mini'].append((round(c[0],1),round(c[1],1),round(R,1),round(r0,1)));_Q50b['small rings']+=1
        mm=[g for v in S['m'].values() for g in v if g.distance(C)<34];m2=_T48(mm);cir=C.buffer(R+1.6,48).exterior;zb=[Point(p[1:3]) for p in PT if p[0][:3]=='zeb' and math.dist(p[1:3],c)<R+14];seen=[]
        for j in lt.query(k_,predicate='intersects'):
            l=LineString([z[:2] for z in L[int(j)]['l'].coords]);X=l.intersection(cir)
            for p in getattr(X,'geoms',[X]):
                if p.is_empty or p.geom_type!='Point' or any(p.distance(z)<4.5 for z in seen): continue
                s=l.project(p);a,b_=l.interpolate(min(l.length,s+.6)),l.interpolate(max(0,s-.6));h=math.dist((a.x,a.y),(b_.x,b_.y)) or 1;t=((a.x-b_.x)/h,(a.y-b_.y)/h)
                if (p.x-c[0])*t[0]+(p.y-c[1])*t[1]<0: t=(-t[0],-t[1])
                v=(t[1],-t[0]);u=.3
                while u<9 and len(m2.query(Point(p.x+v[0]*u,p.y+v[1]*u),predicate='intersects')): u+=.3
                u=min(u,L[int(j)]['w']/2+.5);seen.append(p);x,y=p.x+v[0]*u/2,p.y+v[1]*u/2
                if u<1.2 or u>6.5 or any(Point(x,y).distance(z)<3.4 for z in zb): continue
                PT.append(('yield',round(x,2),round(y,2),round(math.atan2(t[1],t[0])-math.pi/2,4),round((u-.35)/3.4,3)));_Q50b['give way at a small ring']+=1
for _f in(_wide50,_tri50,_twice50,_yield50,_mini50,_off50,_tact48,_off50,_tactclip50):
    _t0=time.time()
    try: _f();print(_f.__name__,round(time.time()-_t0,1),flush=True)
    except Exception as _e: import traceback;print('list50',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list50',dict(_Q50b))
