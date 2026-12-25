# nothing stands in the middle of a footpath, on a pavement where people walk, or on a bridge; list 18 of the checker
_Q35=_c28.Counter()
_RAD35=dict(solar=3.2,bikeshed=2.6,cart=1.5,hay=1.2,watertank=1.8,skirack=2.2,bench=1.,toro=.7,hedge=1.3,barrow=.9,flowerbed=1.4,greens=1.5,crate=.8,barrel=.6,ladder=.8,windmill_c=5.5,windmill_b=5.5,windmill=5.5,table=1.2,tableset=1.4,st_lamp=1,rocks=1.,stone=.7,menhir=1.2,bike=.9,pottedtree=.7,cloudtree=1.4,round=1.8,pine=1.5,oak=2,birch=1.5,orange_t=1.4,jpine=1.6,redmaple=1.6,sakura=1.7,palm=1.2,board=.7,flag=.4,mats=1.2,hive=.7,mushlog=1.,tiller=1.1,sluice=.7,lamp=.35,lantern=.35,signpost=.4,barrelrow=1.2,blooms=.6,basket=.6,logs=1.2,shrub=.9,bush=.9,fern=.5,giveway=0,woodpost=.5,sacks=.8,crates=.9,well=1.1,swing=1.6,sandpit=1.8,barbecue=.8)
def _stand35():
    kn=[k for k in _RAD35 if _RAD35[k]>0];F=S['f'];FT=STRtree(F);WT=STRtree(S['w']);M=[g for v in S['m'].values() for g in v];MT=STRtree(M);WA=_wet28();AT=STRtree(WA);bt=STRtree([b['g'] for b in BL]);DK=STRtree([a['g'] for a in AR if a['k'] in('pier','deck','quay','boardwalk')])
    RT=STRtree([r['l'] for r in RD if r['c'] in('track','trail','path','alley','ped')]);rl=[r for r in RD if r['c'] in('track','trail','path','alley','ped')];out=set();moved=0;ONW={'flowerbed','greens','hay','cart','windmill','solar','watertank','barrow','woodpost','hedge','menhir','hive','tiller','well','swing','sandpit','logs'}
    FENCE={'hedge'}
    def bad(q,r,w):
        g=Point(q).buffer(max(.15,r-.25))
        if len(FT.query(g,predicate='intersects')) or len(MT.query(g,predicate='intersects')) or len(bt.query(g,predicate='intersects')) or len(AT.query(g,predicate='intersects')): return True
        if w and len(WT.query(g,predicate='intersects')): return True
        return any(rl[int(i)]['l'].distance(Point(q))<rl[int(i)]['w']/2+r-.25 for i in RT.query(Point(q),predicate='dwithin',distance=r+3.5))
    _pt=STRtree([Point(p[1:3]) for p in PT]);NBQ=lambda q:[(int(j),PT[int(j)]) for j in _pt.query(Point(q),predicate='dwithin',distance=4) if int(j) not in out];NB=lambda p:[(int(j),PT[int(j)]) for j in _pt.query(Point(p[1:3]),predicate='dwithin',distance=6.5) if int(j) not in out]
    for i in range(len(PT)):
        p=PT[i];k=str(p[0])
        if k not in _RAD35 or _RAD35[k]<=0: continue
        r=_RAD35[k];P=Point(p[1:3]);g=P.buffer(max(.1,r*.7));w=k in ONW
        j=list(FT.query(P if r<.6 else g,predicate='intersects'));onp=[F[int(a)] for a in j if F[int(a)].intersection(g).area>(.03 if k.startswith('windmill') else .35)*g.area]
        for a in RT.query(P,predicate='dwithin',distance=2.5):
            z=rl[int(a)]
            if z['c'] in('track','trail') and z['l'].distance(P)<z['w']/2-.1+(.3*r if r>1 else 0): onp.append(z['l'].buffer(z['w']/2))
        if not onp and w: onp=[WT.geometries[int(a)] for a in WT.query(g,predicate='intersects') if WT.geometries[int(a)].intersection(g).area>.25*g.area]
        if not onp: continue
        done=False
        if k in('greens','flowerbed'):                        # a bed of a row that hangs over the pavement goes, the row stays straight
            if any(q[0]==p[0] and j_!=i and math.dist(q[1:3],p[1:3])<2.6 for j_,q in NB(p)): out.add(i);_Q35['bed off the pavement']+=1;continue
        grp=[j_ for j_,q in NB(p) if q[0]==p[0] and j_!=i and math.dist(q[1:3],p[1:3])<6] if k in('solar','skirack','bikeshed') else []
        c=[]
        for a in range(24):
            for d in(.6,1.2,1.9,2.7,3.6,4.8,6.4,8.5)+((10.,12.) if r>3 else ()):
                q=(p[1]+math.cos(a*math.pi/12)*d,p[2]+math.sin(a*math.pi/12)*d);c.append((d,q))
        c.sort(key=lambda z:z[0])
        for d,q in c:
            if d>(13 if r>3 else 6.5 if r>1 else 5): break
            if grp and any(bad((PT[j_][1]+q[0]-p[1],PT[j_][2]+q[1]-p[2]),r,w) for j_ in grp): continue
            if any(j_!=i and j_ not in grp and math.dist(z[1:3],q)<(r+_RAD35.get(str(z[0]),.4))*.72 for j_,z in NBQ(q)): continue
            if not bad(q,r,w):
                for j_ in grp: PT[j_]=(PT[j_][0],PT[j_][1]+q[0]-p[1],PT[j_][2]+q[1]-p[2],*PT[j_][3:])
                PT[i]=(p[0],q[0],q[1],*p[3:]);moved+=1;_Q35['moved '+k]+=1;done=True;break
        if not done: out.add(i);_Q35['gone '+k]+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in out];print('list35 moved',moved,'taken away',len(out))
def _overlap35():                                             # two beds never lie on each other after the move
    k=[i for i,p in enumerate(PT) if p[0] in('greens','flowerbed')];T=STRtree([Point(PT[i][1:3]) for i in k]);out=set()
    for a,i in enumerate(k):
        if i in out: continue
        for b in T.query(Point(PT[i][1:3]),predicate='dwithin',distance=1.25):
            j=k[int(b)]
            if j>i: out.add(j)
    PT[:]=[p for i,p in enumerate(PT) if i not in out];_Q35['beds on each other']+=len(out)
def _bridge35():                                              # no tree or seat grows on a bridge; a lamp stands under no roof; no tree in a garden pond
    WA=_wet28();AT=STRtree(WA);DK=STRtree([a['g'] for a in AR if a['k'] in('pier','deck','quay','boardwalk','platform')]);bt=STRtree([b['g'] for b in BL]);PV=STRtree(S['w']+[g for v in S['m'].values() for g in v]);n=len(PT);T_={'round','pine','birch','oak','redmaple','sakura','jpine','palm','olive','ginkgo','orange_t','hedge','cone','pottedtree','bush','shrub'}
    def keep(p):
        P=Point(p[1:3]);k=p[0]
        if k in('lamp','gaslamp','lantern') and len(bt.query(P,predicate='within')): return False
        if k in T_ and len(AT.query(P,predicate='within')) and not len(DK.query(P,predicate='within')): return False
        return True
    PT[:]=[p for p in PT if keep(p)];_Q35['tree on a bridge or in water, lamp through a roof']+=n-len(PT)
    LT=[Point(p[1:3]) for p in PT if p[0] in('mapboard','tray') and len(AT.query(Point(p[1:3]),predicate='within'))]
    PT[:]=[p for p in PT if not(p[0] in('mapboard','tray') and len(AT.query(Point(p[1:3]),predicate='within')))]
def _roof35():                                                # what stands under a roof is not drawn on the roof
    bt=STRtree([b['g'].buffer(-.35) for b in BL]);MT=STRtree([g for v in S['m'].values() for g in v]);K={'bin','bench','board','crate','barrel','greens','flowerbed','hay','cart','table','woodpost','basket','tableset','sacks','pottedtree','swing','pump','ticketm','barrelrow','sawhorse','reeds','hedge','redmaple','orange_t','sandpit','bike','well','stone','hammock'};n=len(PT)
    PT[:]=[p for p in PT if not(p[0] in K and len(bt.query(Point(p[1:3]),predicate='within'))) and not(p[0] in('greens','flowerbed','woodpost') and len(MT.query(Point(p[1:3]),predicate='within')))];_Q35['on a roof or in the road']+=n-len(PT)
def _signs35():                                               # a speed sign stands beside the road on dry ground or on the pavement
    M=[g for v in S['m'].values() for g in v];MT=STRtree(M);AT=STRtree(_wet28());WT=STRtree(S['w']);R=[r for r in RD if r['c'] in('hw','main','street','rural','lane')];RT=STRtree([r['l'] for r in R]);out=set()
    for i,p in enumerate(PT):
        if not str(p[0]).startswith('sp_'): continue
        P=Point(p[1:3])
        if not len(MT.query(P,predicate='within')) and not(len(AT.query(P,predicate='within')) and not len(WT.query(P,predicate='within'))): continue
        r=R[int(RT.nearest(P))];l=r['l'];s=l.project(P);ok=None
        for ds in(0,8,-8,16,-16,26,-26,40,-40,60,-60):
            if not 3<s+ds<l.length-3: continue
            a,b=l.interpolate(s+ds-.5),l.interpolate(s+ds+.5);t=(b.x-a.x,b.y-a.y);o=l.interpolate(s+ds);side=1 if (P.x-o.x)*-t[1]+(P.y-o.y)*t[0]>=0 else -1
            for e in(.7,1.4,2.2,3.):
                q=Point(o.x-t[1]*side*(r['w']/2+e),o.y+t[0]*side*(r['w']/2+e))
                if not len(MT.query(q,predicate='dwithin',distance=.3)) and not(len(AT.query(q,predicate='within')) and not len(WT.query(q,predicate='within'))): ok=q;break
            if ok: break
        if ok: PT[i]=(p[0],ok.x,ok.y,*p[3:]);_Q35['speed sign off the road']+=1
        else: out.add(i)
    PT[:]=[p for i,p in enumerate(PT) if i not in out];_Q35['speed sign out']+=len(out)
def _zebra35():
    Z=[i for i,p in enumerate(PT) if str(p[0]).startswith('zeb')];T=STRtree([Point(PT[i][1:3]) for i in Z]);go=[]
    for a,i in enumerate(Z):
        for b in T.query(Point(PT[i][1:3]),predicate='dwithin',distance=5.):
            j=Z[int(b)]
            if j>i and abs(math.sin(PT[i][3]-PT[j][3]))<.45: go.append(j)
    for j in set(go):
        p=PT[j];i=min((x for x in Z if x!=j),key=lambda x:math.dist(PT[x][1:3],p[1:3]));t=(p[1]-PT[i][1],p[2]-PT[i][2]);h=math.hypot(*t) or 1
        for n_,q in enumerate(PT):
            if q[0]=='tactile' and math.dist(q[1:3],p[1:3])<6 and math.dist(q[1:3],p[1:3])<math.dist(q[1:3],PT[i][1:3])-.3: PT[n_]=None
        PT[j]=None;print('zebra beside another out',round(p[1]),round(p[2]))
        PT_=[q for q in PT if q is not None]
        for n_,q in enumerate(PT):
            if q is None: PT[n_]=('gone',0,0,0,0)
        _Q35['double zebra out']+=1
    PT[:]=[p for p in PT if p[0]!='gone'];_nozeb(4244.2,11577.4,7)
def _roads35():
    r=_rd28((10303.3,8578.5),(10365.3,8566.7),c='track')
    if r is not None: C=[c[:2] for c in r['l'].coords];r['l']=LineString([(10298.4,8549.)]+C[3:]);r['br']=[];r['bt']=[];_Q35['doubled bridge']+=1
    r=_rd28((25497.8,11528.),(25491.,11618.),c='path')
    if r is not None: l=r['l'];r['br']=[substring(l,l.project(Point(25495,11577.9)),l.project(Point(25494,11611.1)))];r['bt']=(r.get('bt') or [0])[:1];_Q35['doubled bridge']+=1
    # brick walk of the lighthouse: the earth tracks stop at it
    l=_drop28((16862.4,4255.8),(16861.4,4239.3),c='path')
    if l is not None: _clip28(l.buffer(1.4),('f','pa','ed'))
    r=_rd28((16796.,4270.5),(16877.4,4253.7),c='trail')
    if r is not None:
        W_=unary_union([a['g'] for a in AR if a['k']=='pkwalk' and a['g'].distance(Point(16865,4250))<20]);q=r['l'].intersection(W_)
        if not q.is_empty: r['l']=substring(r['l'],0,min(r['l'].project(Point(c[:2])) for u in getattr(q,'geoms',[q]) for c in u.coords)+.5);_Q35['track ends at the walk']+=1
    WT=[g for g in _wet28()];T=STRtree(WT);WV=STRtree(S['w']);RB=[a for a in AR if a['k'] in('reedbed','filterbed')];RT=STRtree([a['g'] for a in RB])
    for r in RD:
        if r['c'] not in('path','trail','alley','track') or not r.get('br'): continue
        bt=(list(r.get('bt') or [])+[0]*99)[:len(r['br'])];nb=[];nt=[];ch=0
        for b,t in zip(r['br'],bt):
            wet=[WT[int(i)] for i in T.query(b,predicate='dwithin',distance=.4)];rd=RT.query(b,predicate='dwithin',distance=.4)
            if len(rd) and b.length<24 and not any(z.intersection(b).length>1 for z in wet) :
                for i in rd:
                    a=RB[int(i)];q=_pg(a['g'].difference(r['l'].buffer(r['w']/2+1.2)),5);
                    if q: a['g']=max(q,key=lambda u:u.area)
                ch=1;_Q35['bridge beside a reed bed']+=1;continue
            j=WV.query(b,predicate='intersects')
            if len(j) and b.length<20:
                q=[u for u in _ln(b.difference(unary_union([WV.geometries[int(i)] for i in j]).buffer(.6)),1.5)]
                if q and sum(u.length for u in q)<b.length-.5: nb+=q;nt+=[t]*len(q);ch=1;_Q35['bridge off the pavement']+=1;continue
            nb.append(b);nt.append(t)
        if ch: r['br']=nb;r['bt']=nt
    WB=[b.buffer(r['w']/2+3.) for r in RD if r['c'] in('path','trail','alley') for b in r.get('br') or []]+[a['g'].buffer(2.8) for a in AR if a['k'] in('pier','deck','boardwalk')];T=STRtree(WB);n=len(PT)
    PT[:]=[p for p in PT if not(('lil' in str(p[0]) or str(p[0]) in('lotus','lotus2')) and len(T.query(Point(p[1:3]),predicate='intersects')))];_Q35['water lilies on a boardwalk']+=n-len(PT)
for _f in(_roads35,_zebra35,_signs35,_bridge35,_stand35,_overlap35,_roof35):
    try: _f()
    except Exception as _e: import traceback;print('list35',_f.__name__,'failed',traceback.format_exc()[-500:])
print('list35',dict(_Q35))
