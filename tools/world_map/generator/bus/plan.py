"""The bus network: hand-drawn lines (towns.py inside the towns, inter.py between them) laid on the streets of the map, stops about every 270 m where people live, names, timetable, transfers.
python3 bus/plan.py WORLD draft   chooses the stops and writes bus/stops.json (joints.py builds the shelters from it)
python3 bus/plan.py WORLD final   keeps those stops and writes net1.json from the finished streets"""
import sys;sys.path.insert(0,'/tmp/h/bus')
import json,math,collections,pickle,numpy as np
from rg import *;from walk import Walk;from towns import TL;from inter import IL
from scipy.spatial import cKDTree
WF,MODE=sys.argv[1],sys.argv[2];W=pickle.load(open(WF,'rb'));RG=Roads(W,4.1);WK=Walk(W);H=WK.H;n0=json.load(open('/tmp/h/net0.json'));hubs=json.load(open('/tmp/h/hubs.json'))['巴士总站'];HUB={q['名']:q for q in hubs}
RG.hubs={(q['x'],q['y']) for q in hubs}|{tuple(q[1:3]) for q in n0['nodes'] if q[0] in('风沙站','盐田站')};ND={q[0]:q for q in n0['nodes']};NX=np.array([q[1:3] for q in n0['nodes']],float);_,hi=cKDTree(NX).query(H);REG=np.array([n0['nodes'][i][4] for i in hi]);VC={r:tuple(np.median(H[REG==r],axis=0)) for r in set(REG)};NK=cKDTree(NX)
for l_ in W['labels']:                                   # the middle of a village is where its name stands, if the houses counted with it lie elsewhere
    if l_['t'] in VC and 250<np.hypot(l_['x']-VC[l_['t']][0],l_['y']-VC[l_['t']][1])<1500 and len(cKDTree(H).query_ball_point((l_['x'],l_['y']),200))>=8: print('middle moved',l_['t']);VC[l_['t']]=(l_['x'],l_['y'])
reg=lambda p:n0['nodes'][NK.query(p)[1]][4]
def trace(P,r=90,lane=60,back=None,wide={}):
    """both ways of passing every point stay open until the end, so the bus never has to turn back, except in a terminal or on a turning circle"""
    Z=[dict.fromkeys(RG.near(x,y,r=r,lane=lane),0.) if i not in wide else {int(k):4*RG.E[k]['l'].distance(Point(x,y))+(150 if RG.E[k]['c']=='lane' else 0) for k in RG.T.query(Point(x,y),predicate='dwithin',distance=wide[i])} for i,(x,y) in enumerate(P)];B={k:(0,[k],[0]) for k in Z[0]}
    for i in range(1,len(P)):
        N={}
        if back and i>1:
            for k,(d,p,q) in list(B.items()):
                if (P[i-1] in RG.hubs or len(RG.out[RG.E[k]['v']])<2) and(k^1 not in B or B[k^1][0]>d+back[i-1]): B[k^1]=(d+back[i-1],p+[k^1],q)
        for k,(d,p,q) in B.items():
            for g,z in Z[i].items():
                w=(0,[k]) if g==k else RG.way([k],[g],None,k,lim=60000)
                if w and(g not in N or d+w[0]+z<N[g][0]): N[g]=(d+w[0]+z,p+w[1][1:],q+[len(p)+len(w[1])-2])
        if not N: print('no way to point',i,P[i]);continue
        B=dict(sorted(N.items(),key=lambda v:v[1][0])[:14])
    return min(B.values(),key=lambda v:v[0])[1:]
LINES=[]
def lay(no,name,col,g,loop,f,l,iv,ive,d,P,small,night=0,back=None,wide={},town=None):
    COST['lane']=1.2 if small else 3. if town else 2.
    ks,_=trace(P,70 if town else 330,0 if small else 60,back,wide);c=RG.line(ks);a=RG.E[ks[0]]['l'].project(Point(P[0]));b=c.length-RG.E[ks[-1]]['len']+RG.E[ks[-1]]['l'].project(Point(P[-1]))
    if b-a<200: a,b=0,c.length
    c=substring(c,a,b);LINES.append(dict(no=no,n=name,m='bus',c=col,g=g,loop=loop,f=f,l=l,iv=iv,ive=ive,d=d,night=night,L=c,town=town,small=small,ks=ks,back=[(round(RG.turn(x,y)),[round(v) for v in RG.E[y]['l'].coords[0][:2]]) for x,y in zip(ks,ks[1:]) if RG.turn(x,y)>=600]))
NIGHT=[('N1','夜班车','#3a4a7a','小叶镇',0,'23:20','01:20',40,40,'末班车之后还开三趟。车上只留一盏灯，因为总有人睡着。',[(9282,7080),(8900,7110),(8640,7000),(8470,6710),(8600,6594),(8900,6586),(9030,6640),(9100,6900),(9282,7080)]),
 ('N2','星川夜行车','#2f3560','星川',0,'00:30','05:00',30,30,'末班电影院散场以后，银幕上会打出它的时间。',[(25700,10280),(25500,10348),(25150,10348),(24970,10400),(24970,10550),(25100,10680),(25380,10680),(25380,10900),(25380,11100)])]
def dock(town,P,loop):
    """the line starts in the town's bus terminal when that lies near its first point"""
    q=min((h for h in hubs if h['地区']==town),key=lambda h:math.dist((h['x'],h['y']),P[0]),default=None)
    if not q: return P
    e=min((k for k in RG.near(q['x'],q['y'],r=120)),default=None);s=RG.near(*P[0],r=70)
    if e is None or not s: return P
    w=RG.way([e,e^1],s,lim=1500)
    if not w or sum(RG.E[k]['len'] for k in w[1])>1000: return P
    h=(q['x'],q['y'])
    if not loop: return [h]+P
    best=None                                              # a loop may leave the terminal either way round: the way without a detour is taken
    for Q in(P,P[::-1],P[:-1],P[::-1][:-1],P[1:],P[::-1][1:]):
        Q=[h]+Q+[h]
        try: ks,_=trace(Q,70,60,[200 if p==h else 1e8 for p in Q])
        except ValueError: continue
        L=RG.line(ks);w=L.length+400*(len(ks)-len({k>>1 for k in ks}))*.2+sum(300 for a,b in zip(ks,ks[1:]) if RG.turn(a,b)>=600)
        if all(L.distance(Point(p))<60 for p in P) and(best is None or w<best[0]): best=(w,Q)
    return best[1] if best else P
for town,q in TL.items():
    for no,name,col,loop,f,l,iv,ive,d,P in q: P=dock(town,P,loop) if '小巴' not in name else P;lay(no,name,col,town,loop,f,l,iv,ive,d,P,'小巴' in name,back=[200 if tuple(p) in RG.hubs else 1e8 for p in P],town=town)
for no,name,col,town,loop,f,l,iv,ive,d,P in NIGHT: lay(no,name,col,town,loop,f,l,iv,ive,d,P,0,night=1,town=town)
P_=lambda a:a if isinstance(a,tuple) else (HUB[a]['x'],HUB[a]['y']) if a in HUB else tuple(ND[a][1:3]) if a in ND and a.endswith('站') else VC[a]
for no,name,col,g,f,l,iv,ive,d,A in IL:
    P=[P_(a) for a in A];lay(no,name,col,'跨区' if g=='跨区' else '眠风跨区',0,f,l,iv,ive,d,P,0,back=[200 if str(a).endswith('总站') else 700 if isinstance(a,str) else 1e8 for a in A],wide={i:420 for i,a in enumerate(A) if 0<i<len(P)-1 and isinstance(a,str) and not a.endswith('站')})
# ---- stops
HK=cKDTree(H);POI=[p for p in W['pois'] if p.get('x') is not None];PK=cKDTree([(p['x'],p['y']) for p in POI]);BIG={'cross','school','train','basket','book','bowl','market','ferry','temple','tower','star','cup','steam','bread','mail','anchor'}
JN=[e['l'].coords[0][:2] for e in RG.E if len(RG.out[e['u']])>2];JK=cKDTree(JN);BR=[b for r in W['roads'] for k in('br','tn') for b in(r.get(k) or [])];BT=STRtree(BR) if BR else None;rail=[q for q in n0['nodes'] if set(q[3])&set('rtfc')];RK=cKDTree([q[1:3] for q in rail])
NOS=STRtree([r['l'] for r in W['rails'] if r['l'].length>1]+[Point(r['x'],r['y']).buffer(r['半径']+8) for r in W['rbt']]+[r['mg'] for r in W['hwy']['ramps'] if r.get('mg') is not None]+[W['hwy']['l'].buffer(8)])
ZK=cKDTree([p[1:3] for p in W['pts'] if p[0].startswith('zeb')] or [(0,0)]);STOP=[];FIX=json.load(open('/tmp/h/bus/stops.json')) if MODE=='final' else None
def place(L,T,ends,loop):
    m=int(L.length//10);X=[min(L.length,i*L.length/m) for i in range(m+1)];XY=np.array([L.interpolate(s).coords[0][:2] for s in X])
    live=(np.array([len(v) for v in HK.query_ball_point(XY,130)])>=3)|(PK.query(XY)[0]<70);g=np.concatenate([[0],np.cumsum(np.where(live[1:],np.diff(X),np.diff(X)*.02))]);jd=JK.query(XY)[0];zd=ZK.query(XY)[0];pj=np.where(jd<20,3.,np.where(jd<30,.9,0))+np.where(zd<14,3.,np.where(zd<22,1.,0));near=[]
    c=np.where(live,0.,1.)+pj
    if BT is not None: c+=np.array([5. if len(BT.query(Point(p),predicate='dwithin',distance=16)) else 0. for p in XY])
    c+=np.array([6. if len(NOS.query(Point(p),predicate='dwithin',distance=22)) else 0. for p in XY])          # never on a level crossing, in a ring, beside a merge lane or under the motorway
    for i,p in enumerate(XY):
        z=PK.query_ball_point(p,60);c[i]-=.5 if any(POI[k]['i'] in BIG for k in z) else 0;c[i]-=(3.5 if RK.query(p)[0]<75 else 2. if RK.query(p)[0]<120 else 0) if pj[i]<3 else 0
    own={}
    for k,s in enumerate(STOP):
        P=Point(s['x'],s['y']);d=L.distance(P)
        if d<12:
            for j in np.where(np.hypot(*(XY-np.array([s['x'],s['y']])).T)<130)[0]:
                e=math.dist(XY[j],(s['x'],s['y']))
                if e<8: c[j]-=2.5;own[j]=k
                else: c[j]+=4
    B=[9e9]*(m+1);F=[-1]*(m+1);B[0]=0
    for i in range(1,m+1):
        lo=max(0,i-600)
        for j in range(i-1,lo-1,-1):
            q=g[i]-g[j];r=X[i]-X[j]
            if r<130 and i!=m: continue
            if q>T*2.4 and i-j>14: break
            v=B[j]+((q-T)/80)**2*(.35 if q<T else .8)+(4 if r<130 else 0)+(0 if q>60 or i==m else .5)
            if v<B[i]: B[i]=v;F[i]=j
        B[i]+=c[i] if i<m else 0
    o=[m]
    while F[o[-1]]>=0: o.append(F[o[-1]])
    if o[-1]!=0: o.append(0)
    o=o[::-1];k=[]
    for i in o:
        q=own.get(i)
        if q is None:
            a=[(math.dist(XY[i],(s['x'],s['y'])),t) for t,s in enumerate(STOP)];a=min(a,default=(9e9,0));q=a[1] if a[0]<(70 if i in(0,m) else 25) else None
        if q is None: STOP.append(dict(x=round(float(XY[i][0]),1),y=round(float(XY[i][1]),1)));q=len(STOP)-1
        if not k or k[-1]!=q: k.append(q)
    return k
def seed():
    """every terminal gets its stop first, on the road right beside it, off bridges and junctions"""
    for h in hubs:
        P=Point(h['x'],h['y']);best=None
        for l in LINES:
            L=l['L'];d=L.distance(P)
            if d>110: continue
            a=L.project(P)
            for t in range(-60,61,6):
                if not 0<=a+t<=L.length: continue
                q=L.interpolate(a+t);w=q.distance(P)+(400 if BT is not None and len(BT.query(q,predicate='dwithin',distance=16)) else 0)+(400 if len(NOS.query(q,predicate='dwithin',distance=22)) else 0)+(25 if JK.query((q.x,q.y))[0]<16 else 0)
                if best is None or w<best[0]: best=(w,q)
        if best: STOP.append(dict(x=round(best[1].x,1),y=round(best[1].y,1)));print('terminal stop',h['名'],round(best[0]))
if MODE=='draft':
    seed()
    for l in LINES: l['s']=place(l['L'],265 if l['town'] else 330,1,l['loop'])
    # names
    used=set();st=[r for r in W['roads'] if r.get('n') and r['c'] in('street','main','hw','rural','lane') and not r.get('hwy')];ST=STRtree([r['l'] for r in st]);old=[q for q in n0['nodes'] if 'b' in q[3]];OK_=cKDTree([q[1:3] for q in old]);RAW=set(q[0] for q in n0['nodes'] if set(q[3])&set('rtfc'))|{'' }
    bad={'bin','home','bus','spot','fuel','drop','bolt'}
    order=sorted(range(len(STOP)),key=lambda i:min([math.dist((STOP[i]['x'],STOP[i]['y']),(h['x'],h['y'])) for h in hubs]))
    for i in order:
        s=STOP[i];p=(s['x'],s['y']);r=s['r']=reg(p);c=[]
        for h in hubs:
            if math.dist(p,(h['x'],h['y']))<130: c.append((0,h['名']))
        for k in RK.query_ball_point(p,140): c.append((20+math.dist(p,rail[k][1:3])/10,rail[k][0]+('' if rail[k][0].endswith(('前','口')) else '站前' if not rail[k][0].endswith('站') else '前')))
        for k in OK_.query_ball_point(p,75): c.append((12+math.dist(p,old[k][1:3])/5,old[k][0]))
        for k in PK.query_ball_point(p,85):
            q=POI[k]
            if q['i'] not in bad and 2<=len(q['n'])<=9: c.append(((22 if q['i'] in BIG else 32)+math.dist(p,(q['x'],q['y']))/4,q['n']))
        P=Point(p);z=sorted({st[k]['n']:st[k]['l'].distance(P) for k in ST.query(P,predicate='dwithin',distance=90)}.items(),key=lambda v:v[1])
        if len(z)>1: c.append((44,z[0][0]+'·'+z[1][0]))
        if z: c+=[(60,z[0][0]),(61,z[0][0]+'中段')]
        v=VC.get(r,p);a='东南西北'[(0 if abs(p[0]-v[0])>=abs(p[1]-v[1]) and p[0]>v[0] else 2 if abs(p[0]-v[0])>=abs(p[1]-v[1]) else 1 if p[1]>v[1] else 3)];c+=[(70,r),(71,r+a+'口'),(72,r+a+'头')]+[(80+t,(z[0][0] if z else r)+q) for t,q in enumerate('一二三四五六七八九')]+[(99+t,r+a+q+'站') for t,q in enumerate('一二三四五六七八九')]
        s['n']=next(q for _,q in sorted(c) if q not in used and q not in RAW);used.add(s['n'])
    json.dump(dict(stops=STOP,lines={l['no']:l['s'] for l in LINES}),open('/tmp/h/bus/stops.json','w'),ensure_ascii=False,indent=0)
else:
    STOP=FIX['stops']
    for l in LINES: l['s']=FIX['lines'][l['no']]
# ---- a line that drives past a terminal calls there; of two stops within a few steps of each other a line uses one
_TM=[i for i,q in enumerate(STOP) if q['n'].endswith('总站')];_f9=[]
for l in LINES:
    for i in _TM:
        p=Point(STOP[i]['x'],STOP[i]['y'])
        if i in l['s'] or l['L'].distance(p)>12: continue
        a=l['L'].project(p);S=l['s'];z=[l['L'].project(Point(STOP[j]['x'],STOP[j]['y'])) for j in S];z[0]=0;z[-1]=l['L'].length;k=next((k for k in range(1,len(S)) if z[k]>a),None)
        if k is None: continue
        near=[j for j in(k-1,k) if 0<j<len(S)-1 and abs(z[j]-a)<150]
        if near: S[near[0]]=i
        else: S.insert(k,i)
        _f9.append((l['no'],STOP[i]['n']))
print('terminals the lines drove past',_f9);_two=[]
_SK9=cKDTree([(s['x'],s['y']) for s in STOP])
for i,j in sorted(_SK9.query_pairs(48)):
    use=lambda q:[l for l in LINES if q in l['s']]
    if j in _TM or len(use(j))>len(use(i)) and i not in _TM: i,j=j,i               # i stays
    for l in use(j):
        S=l['s']
        if i in S:
            k=S.index(j)
            if 0<k<len(S)-1: S[:]=[q for q in S if q!=j];_two.append((l['no'],STOP[j]['n'],STOP[i]['n']))
            elif 0<S.index(i)<len(S)-1: S[:]=[q for q in S if q!=i];_two.append((l['no'],STOP[i]['n'],STOP[j]['n']))
        elif l['L'].distance(Point(STOP[i]['x'],STOP[i]['y']))<14 and S[0]!=j and S[-1]!=j: S[S.index(j)]=i;_two.append((l['no'],STOP[j]['n'],STOP[i]['n']))
print('two stops a few steps apart',_two)
# ---- two stops round one corner that serve the same lines become one
_by=collections.defaultdict(set);_end=set();_cut=[]
for l in LINES:
    for a in l['s']: _by[a].add(l['no'])
    _end|={l['s'][0],l['s'][-1]}
_SK=cKDTree([(s['x'],s['y']) for s in STOP]);_gone=set()
for i in sorted(_by,key=lambda i:len(_by[i])):
    if i in _TM or i in _end or STOP[i]['n'].endswith(('总站','站前','站','医院')): continue
    if any(j!=i and j not in _gone and _by[i]<=_by[j] for j in _SK.query_ball_point((STOP[i]['x'],STOP[i]['y']),95)): _gone.add(i);_cut.append(STOP[i]['n'])
for l in LINES:                                           # stops of one line are never closer than a two minute walk
    S=l['s'];k=1
    while 0<k<len(S)-1:
        d=min(math.dist((STOP[S[k]]['x'],STOP[S[k]]['y']),(STOP[S[q]]['x'],STOP[S[q]]['y'])) for q in range(len(S)) if q!=k and S[q]!=S[k])
        if d<135 and not STOP[S[k]]['n'].endswith(('总站','站前','站','医院')) and S[k] not in _TM: _cut.append(l['no']+' '+STOP[S[k]]['n']);S.pop(k)
        else: k+=1
_used={a for l in LINES for a in l['s']};_gone|=set(range(len(STOP)))-_used-set(_TM)
for l in LINES: l['s']=[a for a in l['s'] if a not in _gone]
_nw={};_ns=[]
for i,q in enumerate(STOP):
    if i not in _gone: _nw[i]=len(_ns);_ns.append(q)
STOP[:]=_ns
for l in LINES: l['s']=[_nw[a] for a in l['s']]
print('stops round one corner made one',len(_cut),_cut)
# ---- the timetable and the net
drop=lambda q:''.join(c for c in q if c!='b');keep=[i for i,q in enumerate(n0['nodes']) if drop(q[3])];ix={i:k for k,i in enumerate(keep)};nodes=[[*n0['nodes'][i][:3],drop(n0['nodes'][i][3]),n0['nodes'][i][4]] for i in keep];b0=len(nodes);nodes+=[[s['n'],round(s['x']),round(s['y']),'b',s['r']] for s in STOP];out=[]
for l in n0['lines']:
    if l['m']!='bus': out.append({**l,'s':[ix[i] for i in l['s']]})
short=[]
for l in LINES:
    L=l['L'];S=l['s'];at=[0.];v=(20 if l['small'] else 22 if l['town'] else 40)/60*1000
    for a in S[1:-1]:                                      # the stops lie on the line in order, also where it passes a street twice
        p=Point(STOP[a]['x'],STOP[a]['y']);lo=at[-1]+20;g=substring(L,min(lo,L.length-1),L.length);N=int(g.length//8)+1;d=[(g.interpolate(j*8).distance(p),j*8) for j in range(N)];m=min(d)[0];j=next(q for w,q in d if w<m+9 or w<14);at.append(lo+j)
    at.append(L.length);P=[];t=[0];km=[0]
    for i in range(len(S)-1):
        g=substring(L,at[i],max(at[i]+1,at[i+1]));c=[(round(x,1),round(y,1)) for x,y,*_ in g.simplify(.4).coords];P.append([w for q in c for w in q]);t.append(max(t[-1]+1,round((at[i+1])/v+.35*(i+1))));km.append(round(at[i+1]/1000,2))
        if at[i+1]-at[i]<60: short.append((l['no'],STOP[S[i]]['n'],STOP[S[i+1]]['n'],round(at[i+1]-at[i])))
    out.append(dict(no=l['no'],n=l['n'],m='bus',c=l['c'],s=[b0+a for a in S],km=km,t=t,p=P,f=l['f'],l=l['l'],iv=l['iv'],ive=l['ive'],d=l['d'],loop=l['loop'],g=l['g'],night=l['night']))
walk=[[ix[a],ix[b],d,m] for a,b,d,m in n0['walk'] if a in ix and b in ix];XY=np.array([q[1:3] for q in nodes],float);K=cKDTree(XY);at=collections.defaultdict(set)
for l in out:
    for s in l['s']: at[s].add(l['no'])
for a,b in K.query_pairs(420):
    if a<b0 and b<b0: continue
    d=math.dist(XY[a],XY[b])*1.25
    if b0<=a and b0<=b and(d>200 or at[a]>=at[b] or at[b]>=at[a]): continue
    walk.append([int(a),int(b),round(d),max(1,round(d/72))])
n1=dict(nodes=nodes,lines=out,walk=walk,sch=dict(n0['sch'],n={str(ix[int(k)]):v for k,v in n0['sch']['n'].items()}),coast=n0['coast']);json.dump(n1,open('/tmp/h/net1.json','w'),ensure_ascii=False)
d=WK.dist([(s['x'],s['y']) for s in STOP]);tw=np.isin(REG,list(TL));vil=~tw&~np.isin(REG,['云端城市','贝壳岛','椰影岛']);gap=[(b-a)*1000 for l in out if l['m']=='bus' and l['g'] in TL for a,b in zip(l['km'],l['km'][1:])]
print('lines',sum(l['m']=='bus' for l in out),'stops',len(STOP),'homes in towns within 250 m',round(float((d[tw]<=250).mean()),3),'300',round(float((d[tw]<=300).mean()),3),'400',round(float((d[tw]<=400).mean()),3),'villages within 400',round(float((d[vil]<=400).mean()),3),'600',round(float((d[vil]<=600).mean()),3),'gap in towns median',round(float(np.median(gap))),'90%',round(float(np.percentile(gap,90))),'max',round(max(gap)))
print('sharp or back',[(l['no'],l['back']) for l in LINES if l['back']]);print('very short',short);print('km',{l['no']:(l['km'][-1],l['t'][-1],len(l['s'])) for l in out if l['m']=='bus'})
print('worst',{r:(round(float((d[REG==r]<=250).mean()),2),int(max(np.minimum(d[REG==r],9999)))) for r in set(REG) if (d[REG==r]<=250).mean()<.9})
pickle.dump((LINES,STOP,d,REG),open('/tmp/h/bus/last.pkl','wb'))
