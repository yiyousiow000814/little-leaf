# a place to park for every house: 1 a drive beside the house, 2 a bay at the kerb, 3 a small car park of the quarter; what is left walks (homepark.json tells where and how far)
import json,time,random
_Q50=_c28.Counter();RES50={'machiya','house','stone','cabin','adobe','cloud','chalet','shop_b','tower_b','funaya','gassho','hut','tree_house','shop','flats'}
def _sweep50(sg,R=3.7,hw=1.3,rear=-1.1,front=4.3):   # car 5.4 x 2.4 (2.6 with room): back axle at (0,0), nose toward the road (-y), then a turn of 90 degrees; kerb to kerb 11.4 m
    from shapely.ops import unary_union as uu
    S_=[];cx=R*sg
    for i in range(0,19):
        a=math.radians(5*i);x=cx-R*sg*math.cos(a);y=-R*math.sin(a);h=(sg*math.sin(a),-math.cos(a));m=(-h[1],h[0]);S_.append(Polygon([(x+h[0]*f+m[0]*q,y+h[1]*f+m[1]*q) for f,q in((rear,-hw),(front,-hw),(front,hw),(rear,hw))]))
    return uu(S_)
from shapely.affinity import affine_transform
_aff48=lambda g,q:affine_transform(g,[q[0],q[1],q[2],q[3],q[4],q[5]])
_SW50={1:_sweep50(1),-1:_sweep50(-1)}
P_free=lambda *a:True
def _st50(x,y): r=min(_RG50,key=lambda q:math.dist((x,y),q[1:3])/q[3]);n=r[0] if math.dist((x,y),r[1:3])<r[3]*1.15 else '';return {'小叶镇':'a','森林小镇':'c','海边小镇':'a','欧洲旧城区':'d','沙漠绿洲':'c','热带岛屿':'c','雪山村庄':'e','云端城市':'e','雪笠村':'e','星川':'b','枫林城':'d','白鹤城':'d','樱花小镇':'d','灯河港':'b','长桥镇':'b'}.get(n,'c' if (int(x)//97+int(y)//89)%3 else 'b')
def _way50(P,u,a,b,r,q):                          # paving from the pavement to the plot, metre by metre
    n=max(1,round(b-a));return [('cway'+q,*(round(z,2) for z in P(u,a+(b-a)*(i+.5)/n)),round(r,3),1) for i in range(n)]
from pavespec import R as _RGS
_STEP50=lambda r: r['c']=='steps' or (r.get('n') or '').endswith(('阶','步道','石级','梯'))
_RG50=[(n,*r['中心'],r['半径']) for n,r in _RGS.items() if r['中心']]
import os
from shapely.ops import unary_union as uu50
def _wat50():
    if not os.path.exists('/tmp/bt/water51.pkl'): return []
    import pickle as pk_
    w=pk_.load(open('/tmp/bt/water51.pkl','rb'));o=[]
    for g in getattr(w,'geoms',[w]):
        a=g.bounds
        for i in range(int(a[0]//400),int(a[2]//400)+1):
            for j in range(int(a[1]//400),int(a[3]//400)+1):
                q=_clip49(g,i*400,j*400,i*400+400,j*400+400) if a[2]-a[0]>400 or a[3]-a[1]>400 else g
                if not q.is_empty: o.append(q)
                if q is g: break
            else: continue
            break
    return o
_WAT50=_wat50()
def _homes50(only=None):
    rg=random.Random(50);T50=lambda gs:_T48(gs)
    yt_=T50([a['g'] if a['k'] in('yard','garden','jgarden','court','court_d','farm','wheat','gravelc','raked','moss','mossbed','site','solarfield','schoolyard','slab','step','cemetery','quarry','quay') else Point(0,0) for a in AR])
    H=[b for b in BL if b['k'] in RES50 and b['g'].area>22 and (only is None or only.contains(b['g'].centroid))]
    R=[r for r in RD if r['c'] in('main','street','rural','lane','hw','track') and r['l'].length>4 and not r.get('tn') and r['w']>=2.8 and not _STEP50(r)];L=[LineString([z[:2] for z in r['l'].coords]) for r in R];lt=T50(L)
    bg=[b['g'] for b in BL];bt=T50(bg);wa=[a['g'] for a in AR if a['k'] in('paddy','paddyw','paddyg','terrace_','water','canalw','pond','deck','platform','quay','brine1','brine2','brine3','parking','court_s','pitch','park','plaza','plaza_d','plaza_h','schoolyard','playground','veg','vegbed','pool','hotspring','track','run')]+_WAT50+[Point(p_['x'],p_['y']).buffer(18) for p_ in W['pois'] if '垃圾站' in p_['n']]+[W['hwy']['l'].buffer(W['hwy']['w']/2+2.5)];wt=T50(wa);M=[g for v in S['m'].values() for g in v];mt=T50(M);rl=T50([r['l'] for r in W['rails']]);PW=[r for r in RD if r['c'] in('steps','path','ped','alley','trail') and not r.get('tn')];ft=T50([r['l'] for r in PW])
    ND=[]
    for i,l in enumerate(L):
        for e in(0,-1):
            p=Point(l.coords[e])
            if any(int(j)!=i for j in lt.query(p,predicate='dwithin',distance=1.4)): ND.append(p)
    nt=T50(ND);NO=[(p[0],Point(p[1:3])) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() or p[0] in('busbox','xing','stopline') or p[0].startswith('bs_')];ot=T50([q for _,q in NO])
    RJ=lambda k:8.5 if k=='busbox' else 8 if k[:3]=='zeb' else 9 if k=='xing' else 5
    Pp=[Point(p[1:3]) for p in PT];pt_=T50(Pp);KEEP={'transformer','well','fire','hydrant','signal','walksig'};grid=_c28.defaultdict(list);gone=set();used=[];new=[];rec=[];un=[]
    from shapely import prepare
    def frame(l,s,sd):
        a,b=l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1));h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);n=(-t[1]*sd,t[0]*sd);c=l.interpolate(s);return t,n,(c.x,c.y)
    def slot(b,l,w,s,t,n,c,u,v0,own=None):                          # a car stands along n, u metres along the kerb from c, its tail v0 from the centre of the road
        P=lambda x,y:(c[0]+t[0]*x+n[0]*y,c[1]+t[1]*x+n[1]*y);pad=Polygon([P(u-1.7,v0),P(u+1.7,v0),P(u+1.7,v0+6.0),P(u-1.7,v0+6.0)]);way=Polygon([P(u-1.7,w/2+.15),P(u+1.7,w/2+.15),P(u+1.7,v0),P(u-1.7,v0)]);A=pad.union(way)
        if any(bg[i].intersection(A).area>.05 for i in bt.query(A,predicate='intersects') if bg[i] is not own) or len(wt.query(A,predicate='intersects')) or len(rl.query(A,predicate='dwithin',distance=2)): return
        if any(M[i].intersection(A).area>.6 for i in mt.query(A,predicate='intersects')): return
        k=Point(P(u,w/2))
        if len(nt.query(k,predicate='dwithin',distance=w/2+5.5)) or any(NO[i][1].distance(k)<RJ(NO[i][0]) for i in ot.query(k,predicate='dwithin',distance=10)): return
        if any(PW[i]['l'].distance(pad)<PW[i]['w']/2-.2 for i in ft.query(pad,predicate='dwithin',distance=3)): return
        kc=pad.centroid;kk=(int(kc.x//15),int(kc.y//15))
        if any(q.intersects(A) for a in(-2,-1,0,1,2) for e in(-2,-1,0,1,2) for q in grid[kk[0]+a,kk[1]+e]): return
        if not len(mt.query(Point(P(u,w/2-.7)),predicate='intersects')): return
        ok=0
        for sg in(1,-1):
            Y=max(v0+1.6,w/2+(5.2 if own is None else 4.6));W_=_aff48(_SW50[sg],[t[0],n[0],t[1],n[1],c[0]+t[0]*u+n[0]*Y,c[1]+t[1]*u+n[1]*Y])
            if any(bg[i].intersection(W_).area>.1 for i in bt.query(W_,predicate='intersects') if bg[i] is not own) or len(rl.query(W_,predicate='intersects')) or len(wt.query(W_,predicate='intersects')): continue
            Q=[int(i) for i in pt_.query(W_,predicate='contains')]
            if any(PT[i][0] in KEEP or PT[i][0].startswith(('neon','bs_','sp_')) for i in Q): continue
            if -w/2>Y-6.75 and not P_free(c,t,n,u,-w/2): continue
            ok=sg;break
        if not ok: _Q50['no way to swing out']+=1;return
        ps=[int(i) for i in pt_.query(A.buffer(.35),predicate='contains')]+[i for i in Q if PT[i][0] not in('dropk','tactile','refuge','yield','giveway','arrow','grate','lid') and not PT[i][0].startswith(('car','zeb'))]
        if any(PT[int(i)][0]=='tactile' or PT[int(i)][0][:3]=='zeb' for i in pt_.query(A.buffer(1.2),predicate='contains')): _Q50['tactile in the way']+=1;return
        if any(PT[i][0] in KEEP or PT[i][0].startswith(('neon','bs_','sp_')) for i in ps): return
        return A,pad,P,ps
    for b in H:
        g=b['g'];c0=g.centroid;best=None;cand=sorted((L[int(i)].distance(g)-R[int(i)]['w']/2-(20 if R[int(i)].get('rear') else 0),int(i)) for i in lt.query(g,predicate='dwithin',distance=32))
        for d,i in cand[:2]:
            if best or d>26: break
            l,w=L[i],R[i]['w'];s=l.project(c0);q=l.interpolate(s);a_,b_=l.interpolate(max(0,s-1)),l.interpolate(min(l.length,s+1));cr=(b_.x-a_.x)*(c0.y-a_.y)-(b_.y-a_.y)*(c0.x-a_.x);sd=1 if cr>0 else -1;t,n,c=frame(l,s,sd)
            X=[((x-c[0])*t[0]+(y-c[1])*t[1],(x-c[0])*n[0]+(y-c[1])*n[1]) for x,y in g.convex_hull.exterior.coords];u0,u1=min(x for x,_ in X),max(x for x,_ in X);v0=max(w/2+3.15,min(y for _,y in X)+.2);fr=min(y for _,y in X)
            if u1-u0>45: continue
            tr=[]
            if fr-(w/2+3.1)>=6.1: tr+=[(u,w/2+3.15) for u in(u0+1.9,u1-1.9)]
            tr+=[(u1+1.95,v0),(u0-1.95,v0),(u1+2.6,v0),(u0-2.6,v0),(u1+3.5,v0),(u0-3.5,v0),(u1+4.6,v0),(u0-4.6,v0)]
            for u,v in tr:
                z=slot(b,l,w,s,t,n,c,u,v)
                if z:
                    oth=min((bg[j].distance(z[1]) for j in bt.query(z[1],predicate='dwithin',distance=4) if bg[j] is not g),default=9)
                    if oth<g.distance(z[1])-.6: continue                  # it lies nearer to the neighbour: it is theirs
                    best=(z,i,t,n,u,v,w);break
            if not best and g.area>=68 and g.area<420 and w>=4 and d<9 and b['k'] in GAR50 and not(b['k'] in('shop_b','shop') and u1-u0<11) and (min(b.get('w',9),b.get('d',9)) if 0 else 1):     # a garage inside the house, behind its own door
                for u in(u1-2.1,u0+2.1):
                    z=slot(b,l,w,s,t,n,c,u,max(w/2+.2,fr),g) if u1-u0>=6.6 else None
                    if z and g.intersection(z[1]).area>16.5: best=(z,i,t,n,u,max(w/2+.2,fr),w,1);break
        if best and len(best)==8:
            (A,pad,P,ps),i,t,n,u,v,w,_=best;z_k=P(u,w/2);r=math.atan2(n[1],n[0]);way=A.difference(g);used.append(A);grid[int(pad.centroid.x//15),int(pad.centroid.y//15)].append(A);gone.update(ps);D=v-w/2
            new.append(('dropk',*(round(q,2) for q in P(u,w/2+min(D,3)/2)),round(r,3),1)) if D>1.2 else 0
            if D>3.2: new+=_way50(P,u,w/2+3,v,r,_st50(*z_k))
            new.append(('gdoor',*(round(q,2) for q in P(u,v-.12)),round(r,3),1));rec.append((b,'屋里的车库',0,P(u,v+3)));_Q50['garage']+=1
            for L_ in LN50(way) if not way.is_empty else []:
                y_=_ls48(L_['l'].difference(way.buffer(.12)));L_['l']=y_[0] if y_ else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=e) for e in y_[1:])
        elif best:
            (A,pad,P,ps),i,t,n,u,v,w=best;z_k=P(u,w/2);used.append(A);grid[int(pad.centroid.x//15),int(pad.centroid.y//15)].append(A);gone.update(ps);r=math.atan2(n[1],n[0]);z=P(u,v+3);new.append(('cpad'+_st50(*z_k),round(z[0],2),round(z[1],2),round(r,3),1));y=P(u,(w/2+v)/2);D=v-w/2
            new.append(('dropk',*(round(q,2) for q in P(u,w/2+1.5)),round(r,3),1))
            if D>3.2: new+=_way50(P,u,w/2+3,v,r,_st50(*z_k))
            if rg.random()<.62: new.append((rg.choice(('car','car2','car_r','car_g','car_y','car_w','car_v')),*(round(q,2) for q in P(u,v+3)),round(r+(math.pi if rg.random()<.7 else 0),3),1))
            for L_ in [L_ for L_ in LN50(A)]:
                y_=_ls48(L_['l'].difference(A.buffer(.12)));L_['l']=y_[0] if y_ else LineString([(0,0),(0,.01)]);LN.extend(dict(L_,l=e) for e in y_[1:])
            rec.append((b,'自己的车位',0,z));_Q50['drive']+=1
        else: un.append(b)
    ST_=globals().get('_J51') or [];left=[];kr=_c28.Counter()                      # villages far from any car park: shared places in rows across the edge of the lane
    _nl=json.load(open('/tmp/h/needlane.json')) if os.path.exists('/tmp/h/needlane.json') else [];_nt=T50([Point(q[:2]) for q in _nl] or [Point(0,0)])      # homes the car parks do not reach look further along the lanes
    # a place at the lane never lies on tilled ground, on a yard or car park, on the island of a ring, before a fire station or at the foot of a footbridge
    _LB=T50([a['g'] for a in AR if a['k'] in('asphalt','sandp','gravel','gravelc','teab','wheat','farm','terr1','terr2','terr3','fallow','bean','flower','vine','herb','cemetery','raked','parking','pkisle','pkwalk','stall_a','stall_b','stall_g','stall_k','stall_s','nursery','site','camp','solarfield','filterbed','date1','date2','date3','turf','turfgrass','slab','ice','piste','graze','hayfield','boardwalk') or a['k'][:3] in('fr_','flw')]+[Point(r_['x'],r_['y']).buffer(r_['半径']*.72) for r_ in W['rbt']]+[Point(p_[1:3]).buffer(24 if p_[0]=='firetruck' else 6.5) for p_ in PT if p_[0] in('firetruck','fbstair')]+[l_['l'].buffer(1) for l_ in LN if l_['k']=='tea'])
    for b in un:
        c0=b['g'].centroid;hit=None;_k=_nt.query(c0,predicate='dwithin',distance=1);_far=_nl[int(_k[0])][2] if len(_k) and _nl else 0
        if not _far and ST_ and any(math.dist((c0.x,c0.y),(q['x'],q['y']))<170 for q in ST_): left.append(b);continue
        C_=[]
        for i in lt.query(c0,predicate='dwithin',distance=_far or 75):
            i=int(i);l=L[i];s0=l.project(c0)
            if R[i]['w']<3: continue
            for e in range(-(int(_far/3.7) or 20),(int(_far/3.7) or 20)+1):
                s=s0+e*3.7;s=round(s/3.7)*3.7
                if 4<s<l.length-4: q=l.interpolate(s);C_.append((c0.distance(q),i,s))
        for d,i,s in [q for q in sorted(set(C_)) if q[0]<(_far or 75)][:420 if _far else 46]:
            for sd in(1,-1):
                t,n,c=frame(L[i],s,sd);w=R[i]['w'];z=slot(b,L[i],w,s,t,n,c,0,w/2+3.15)
                if z and not len(_LB.query(z[0].buffer(.3),predicate='intersects')) and (not (yd:=[AR[int(k_)] for k_ in yt_.query(z[1],predicate='intersects')])) and not any(q_['k'] in('whitewall','stonewall','mudwall','adobewall','lowwall','wall','wall2') for q_ in LN50(z[0])): hit=(z,t,n,w,d);break
            if hit: break
        if not hit: left.append(b);continue
        (A,pad,P,ps),t,n,w,d=hit;v=w/2+3.15;ps=ps+[int(i_) for i_ in pt_.query(pad,predicate='dwithin',distance=4.6) if PT[int(i_)][0] in('round','pine','jpine','sakura','ginkgo','birch','redmaple','maple','orange_t','olive','palm','cloudtree','oak','cypress')];used.append(A);grid[int(pad.centroid.x//15),int(pad.centroid.y//15)].append(A);gone.update(ps);r=math.atan2(n[1],n[0]);z=P(0,v+3);new.append(('cpad'+_st50(*P(0,w/2)),round(z[0],2),round(z[1],2),round(r,3),1));new.append(('dropk',*(round(q,2) for q in P(0,w/2+1.5)),round(r,3),1))
        if rg.random()<.5: new.append((rg.choice(('car','car2','car_r','car_g','car_y','car_w','car_v')),round(z[0],2),round(z[1],2),round(r+(math.pi if rg.random()<.7 else 0),3),1))
        rec.append((b,'小巷边的公用车位',round(math.dist((c0.x,c0.y),z)*1.2),z));_Q50['shared place at the lane']+=1
    un=left
    ut=T50(used);ex=[]                          # no fence, hedge or wall is left inside a drive
    for l in LN:
        if l['k'] in('fence','lowwall','hedge','wall','whitewall','mudwall','stonewall','adobewall','wall2','notch','tea','rail','string'):
            q=ut.query(l['l'],predicate='intersects')
            if len(q):
                y_=[e for e in _ls48(l['l'].difference(uu50([used[int(i)].buffer(.12) for i in q]))) if e.length>.5];l['l']=y_[0] if y_ else LineString([(0,0),(0,.01)]);ex+=[dict(l,l=e) for e in y_[1:]]
    LN.extend(ex)
    PT[:]=[p for i,p in enumerate(PT) if i not in gone];return rec,un,new,used,H
GAR50={'machiya','house','stone','adobe','chalet','shop_b','tower_b','cabin','flats','shop'}
_lt50=None
def LN50(A):
    global _lt50
    if _lt50 is None:
        c=[l for l in LN if l['k'] in('fence','lowwall','hedge','wall','whitewall','mudwall','stonewall','adobewall','wall2')];_lt50=(c,_T48([l['l'] for l in c]))
    return [_lt50[0][i] for i in _lt50[1].query(A,predicate='intersects') if _lt50[0][i]['l'].intersects(A)]
_RB50=[(z['x'],z['y'],z['半径']) for z in json.load(open('/tmp/h/roundabouts.json'))]
_NG50=[g_.buffer(4) for r_ in W['rails'] for g_ in [r_['l']] if not g_.is_empty]+[a_['g'].buffer(0) for a_ in AR if a_['k'] in('water','canalw','pond','plaza','moat')]+_WAT50;_NT50=_T48(_NG50)
def _no50(k): return len(_NT50.query(k,predicate='intersects'))>0
_KP61=json.load(open('/tmp/h/kerbplan.json'));_KT61=_T48([Point(z['x'],z['y']) for z in _KP61])      # kerbplan.py: which streets may have bays, on which sides, which are one way
def _plan61(l):
    q=l.interpolate(.5,normalized=True);j=int(_KT61.nearest(q));z=_KP61[j];return z if math.dist((q.x,q.y),(z['x'],z['y']))<2 else None
def _shop61(b): return b['k'] in('shop','shop_b','market','kiosk') or bool(b.get('n')) and str(b['n'])[-1] in '铺店坊馆市行房超'
def _kerb50(un,used,only=None):                 # bays along the kerb, near the houses that have no drive; 10 m clear of junctions, clear of zebras and bus stops
    R=[r for r in RD if r['c'] in('main','street','lane') and r['l'].length>24 and not r.get('tn') and not(r.get('br') and any(hasattr(b,'length') for b in r['br'])) and (r['w']>=5.5) and not _STEP50(r) and (only is None or only.intersects(r['l']))];L=[LineString([z[:2] for z in r['l'].coords]) for r in R]
    AL=[LineString([z[:2] for z in r['l'].coords]) for r in RD if r['c'] in('main','street','lane','rural','hw','ramp') and r['l'].length>3];at=_T48(AL);ND=[]
    for l in AL:
        for e in(0,-1):
            p=Point(l.coords[e])
            if len(at.query(p,predicate='dwithin',distance=1.4))>1: ND.append(p)
    nt=_T48(ND);NO=[(p[0],Point(p[1:3])) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() or p[0] in('busbox','xing','stopline','dropk','hydrant') or p[0].startswith('bs_')];ot=_T48([q for _,q in NO]);RJ=lambda k:19.5 if k=='busbox' else 11 if k[:3]=='zeb' else 14 if k=='xing' else 9 if k=='stopline' else 9.5 if k=='siteway' else 6.4 if k=='dropk' else 8.4 if k=='hydrant' else 7
    NO+=[('siteway',Point(z_['x']-z_['n'][0]*(z_['size'][1]/2+z_['off']),z_['y']-z_['n'][1]*(z_['size'][1]/2+z_['off']))) for z_ in globals().get('_J51',[])];ot=_T48([q for _,q in NO])      # nobody parks before the way in of a car park
    SH=[b['g'] for b in BL if _shop61(b)];sht=_T48(SH);ld=[]
    M=[g for v in S['m'].values() for g in v];mt=_T48(M);wt=_T48(list(S['w']));ut=_T48(used) if used else None;need=list(un);ct=_T48([b['g'].centroid for b in need]) if need else None;left=set(range(len(need)));new=[];rec=[];lm=[a for a in AR if a['k']=='tram'];tr=_T48([l['l'] for l in LN if l['k']=='tram']);spare=[]
    from shapely import prepare
    for i,l in enumerate(L):
        w=R[i]['w'];pl=_plan61(l)
        if w<5.9 or not pl or pl['m']=='none': continue
        two=pl['m'] in('two','ow2');own={1:[],-1:[]}
        if len(tr.query(l,predicate='dwithin',distance=1.5)) and w<11: continue
        if not len(ct.query(l,predicate='dwithin',distance=70)): continue
        got=0
        for sd in((1,-1)):
            if pl['m']=='ow1' and sd!=(1 if pl['d']<0 else -1): continue
            s=6.
            while s<l.length-6:
                a,b=l.interpolate(s-.5),l.interpolate(s+.5);h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);n=(-t[1]*sd,t[0]*sd);c=l.interpolate(s);o=w/2-1.3;P=lambda x,y:Point(c.x+t[0]*x+n[0]*y,c.y+t[1]*x+n[1]*y);k=P(0,w/2)
                bad=_no50(k) or any(math.dist((c.x,c.y),z_[:2])<z_[2]+30 for z_ in _RB50) or len(nt.query(c,predicate='dwithin',distance=13.2+w/4))>0 or any(NO[j][1].distance(k)<RJ(NO[j][0]) for j in ot.query(k,predicate='dwithin',distance=20))
                if not bad: q=box(-3.4,-1.3,3.4,1.3);r=math.atan2(t[1],t[0]);q=_tr48(_rt48(q,r,origin=(0,0),use_radians=True),c.x+n[0]*o,c.y+n[1]*o);bad=ut is not None and len(ut.query(q,predicate='intersects'))>0 or not all(len(mt.query(P(x,w/2-.35),predicate='intersects')) and not len(mt.query(P(x,w/2+.75),predicate='intersects')) for x in(-3.3,0,3.3))
                if not bad and not two: bad=any(abs(s-v)<31 for v in own[-sd])      # on the other side only where the lane has had room to swing over
                if bad: s+=1.5;continue
                z=(c.x+n[0]*o,c.y+n[1]*o);m=[int(j) for j in ct.query(Point(z),predicate='dwithin',distance=110) if int(j) in left]
                fr=[int(j) for j in sht.query(Point(z),predicate='dwithin',distance=13)]
                if fr and all(math.dist(z,v)>55 for v in ld):          # a bay for the delivery van before the shops, before anybody parks there
                    ld.append(z);new.append(('lbay',round(z[0],2),round(z[1],2),round(r if sd<0 else r+math.pi,3),1));own[sd].append(s);s+=7.5;_Q50['bay for deliveries']+=1
                    if random.Random(round(z[0])).random()<.4: new.append(('van',round(z[0],2),round(z[1],2),round(r+(0 if sd<0 else math.pi),3),.92))
                    continue
                if m or got<3 and w>=8: 
                    own[sd].append(s)
                    new.append(('kbay',round(z[0],2),round(z[1],2),round(r if sd<0 else r+math.pi,3),1));got+=1
                    if m: j=min(m,key=lambda j:need[j]['g'].distance(Point(z)));left.discard(j);rec.append((need[j],'路边车位',round(need[j]['g'].distance(Point(z))),z))
                    else: spare.append(z)
                    if random.Random(round(z[0]*7+z[1])).random()<.6: new.append((random.Random(round(z[0]*3+z[1])).choice(('car','car2','car_r','car_g','car_y','car_w','car_v')),round(z[0],2),round(z[1],2),round(r+(0 if sd<0 else math.pi)+(0 if True else 0),3),1))
                    s+=7.5
                else: s+=6
    return rec,[need[j] for j in sorted(left)],new,spare

def _coach51(sites):                             # two places for coaches at the kerb of a wide street, near what visitors come for: 13 x 3.2 m each
    R=[r for r in RD if r['c'] in('main','street','hw') and r['w']>=11 and r['l'].length>50 and not r.get('tn')];L=[LineString([z[:2] for z in r['l'].coords]) for r in R];lt=_T48(L);AL=[r['l'] for r in RD if r['c'] in('main','street','lane','rural','hw','ramp')];at=_T48(AL);M=[g for v in S['m'].values() for g in v];mt=_T48(M);w_=_T48(list(S['w']))
    NO=[Point(p[1:3]) for p in PT if p[0][:3]=='zeb' or p[0] in('busbox','kbay','dropk','dropw','cbay','stopline','yield') or p[0].startswith('bs_')];ot=_T48(NO);tr=_T48([l['l'] for l in LN if l['k'] in('tram','tram1')]);out=[]
    for nm,x,y in sites:
        q=Point(x,y);n=0
        for d,i in sorted((L[int(i)].distance(q),int(i)) for i in lt.query(q,predicate='dwithin',distance=260))[:6]:
            l=L[i];w=R[i]['w'];s=9
            if len(tr.query(l,predicate='dwithin',distance=1)): continue
            c0=l.project(q)
            for s in sorted([x_ for x_ in range(9,int(l.length)-9,3)],key=lambda x_:abs(x_-c0)):
                if n>1: break
                for sd in(1,-1):
                    a,b=l.interpolate(s-.5),l.interpolate(s+.5);h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);v=(-t[1]*sd,t[0]*sd);c=l.interpolate(s);P=lambda u,z:Point(c.x+t[0]*u+v[0]*z,c.y+t[1]*u+v[1]*z);k=P(0,w/2)
                    if any(o['l'] is not R[i]['l'] and o['l'].distance(c)<20 for o in [dict(l=AL[int(j)]) for j in at.query(c,predicate='dwithin',distance=20)] if o['l'] is not R[i]['l']) or any(k.distance(NO[int(j)])<17 for j in ot.query(k,predicate='dwithin',distance=17)) or any(math.dist(z[1:3],(k.x,k.y))<15.5 for z in out): continue
                    if not all(len(mt.query(P(u,w/2-.3),predicate='intersects')) and not len(mt.query(P(u,w/2+.6),predicate='intersects')) and len(w_.query(P(u,w/2+1),predicate='intersects')) for u in(-6.4,-3,0,3,6.4)): continue
                    z=P(0,w/2-1.75)
                    if _no50(z.buffer(5)): continue
                    out.append(('cbay',round(z.x,2),round(z.y,2),round(math.atan2(t[1],t[0])+(math.pi if sd<0 else 0)+math.pi,3),1,nm));n+=1;break
            if n>1: break
    PT.extend(z[:5] for z in out);return out
