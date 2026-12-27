_OLDA313={a["g"].wkb for a in AR}
_OLD313={l["l"].wkb for l in LN}
# 313: every detached home gets a plot of its own that can be seen: the house goes back from the pavement (villages, small towns about 5.6 m, cities 2.2 m, as far as there is room),
# a front garden, fence, hedge or low wall all round. A home with a car has one wide gate before one paved court (the car stands wholly inside, people walk beside it to the door); a home without a car has a small gate and a path.
# Not touched: 贝壳岛 (already in the 3D world), 忘归谷, shops, rows, homes with a design of their own.
import os,time,random,json,shapely,numpy as np
from shapely import affinity
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,linemerge,nearest_points
from shapely.affinity import translate as _tr
from collections import Counter as _C,defaultdict as _DD
from PIL import Image as _Im
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_ls=lambda g,a=.01:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>a]
_mx=lambda g:max(_pp(g) or [Polygon()],key=lambda q:q.area)
_n=_C();_R=json.load(open('/tmp/h/homes313.json'))      # distance of every home to its pavement, measured on w311
_CITY={'星川','白鹤城','枫林城','灯河港','云端城市'};_OLD={'欧洲旧城区','樱花小镇','长桥镇','鹿鸣原'}
_H=np.array(_Im.open('/tmp/rr/h_live.png')).astype(float)/50-200
def _hs(g):
    x0,y0,x1,y1=g.bounds;v=[]
    for x,y in list(g.exterior.coords)[:-1]+[(g.centroid.x,g.centroid.y)]:
        a,b=x/6-.5,y/6-.5;i,j=int(a),int(b);p,q=a-i,b-j
        try: v.append((_H[j,i]*(1-p)+_H[j,i+1]*p)*(1-q)+(_H[j+1,i]*(1-p)+_H[j+1,i+1]*p)*q)
        except IndexError: v.append(0)
    return max(v)-min(v)
_cx=np.concatenate([np.loadtxt('/tmp/h/'+f,delimiter=',',skiprows=1,dtype=int)[:,:2] for f in('coast3d_heights.csv','redrock_heights.csv')]);_FX=np.zeros(_H.shape,bool);_FX[_cx[:,1],_cx[:,0]]=1      # posts fixed by the 3D world
def _fixed(g):
    x0,y0,x1,y1=g.buffer(2).bounds;return _FX[int(y0//6):int(y1//6)+1,int(x0//6):int(x1//6)+1].any()
_FK={'fence','hedge','lowwall','whitewall','mudwall','moorl','rope','wall','wall2','stonewall','adobewall'}
_YK={'garden','jgarden','yard','court','court_d','terrace','snowlot','sandlot','lawn','gravelc','vegbed','farm','flower'};_GL={'garden','jgarden','snowlot','sandlot','lawn','terrace'}
_FREE={'green','swath','meadow','longgrass','grass_p','urban','turfgrass','glade','moss','pasture','sandp','sandbar','oasis','knoll','cloud','fallow','graze','dunes','sand','snow','forest','wood','terr1','terr2','terr3'}
_vd=lambda g:g if g.is_valid else (_mx(g.buffer(0)) if g.geom_type=='Polygon' else g.buffer(0))
BG=[b['g'] for b in BL];_bt=STRtree(BG);
def _tile(gs,T=90):
    o=[]
    for g in gs:
        x0,y0,x1,y1=g.bounds
        if x1-x0<T*1.5 and y1-y0<T*1.5: o.append(g);continue
        for a_ in range(int(x0//T),int(x1//T)+1):
            for b_ in range(int(y0//T),int(y1//T)+1):
                q=shapely.clip_by_rect(g,a_*T-.01,b_*T-.01,a_*T+T+.01,b_*T+T+.01)
                if not q.is_empty: o+=_pp(q if q.is_valid else q.buffer(0))
    return o
S_=_tile([g for v in S['m'].values() for g in v]);_mt=STRtree(S_);_SW=_tile(S['w']);_wt=STRtree(_SW);_SF=list(S['f']);_ft=STRtree(_SF);_fgone=set()
def _dvh(g):      # a grass drive with two wheel tracks is one place: take the whole rectangle
    l_=[k for k,a in enumerate(AR) if a['k']=='dvl'];h_=[g[k].convex_hull for k in l_];t_=STRtree(h_)
    for n_,k in enumerate(l_):
        if h_[n_].area<1.6*g[k].area: g[k]=h_[n_]
    for k,a in enumerate(AR):
        if a['k']=='dvc':
            q=[int(j) for j in t_.query(g[k],predicate='intersects') if h_[int(j)].intersection(g[k]).area>.5*g[k].area]
            g[k]=g[l_[q[0]]] if q else g[k].buffer(.65,join_style=2).buffer(-.65,join_style=2)
    return g
_RD=[r for r in RD if not r.get('gone') and r['c']!='ghost'];_rt=STRtree([r['l'] for r in _RD]);_rl=STRtree([r['l'] for r in W['rails']]);_ag=_dvh([_vd(a['g']) for a in AR]);_at=STRtree(_ag);_agone=set()
_ln=[l['l'] for l in LN];_lt=STRtree(_ln);_pg=[Point(p[1:3]) for p in PT];_pt=STRtree(_pg);_pgone=set();_pmv={};_NA=[];_NP=[];_NL=[];_cut=_DD(list)
_LANDs=[a['g'] for a in AR if a['k']=='cloud'];_ct=STRtree(_LANDs);_HD=json.load(open('/tmp/bt/homepark_base.json'))['每户'];_HL=json.load(open('/tmp/h/homepark.json'))['每户'];_hpt=STRtree([Point(h['x'],h['y']) for h in _HL])
_J=[r for r in _R if not r['att'] and r['h']<=3 and r['k'] not in('shop_b','tower_b','flats','tower') and not box(5480,15700,6170,16300).contains(Point(r['x'],r['y'])) and math.hypot(r['x']-8300,r['y']-2500)>650 and not BL[r['i']].get('design')]
_JI={r['i'] for r in _J};PLOT={};MOVED=[];MADE=[];NOFIT=[]
# whose yard is it? the home with the longest wall on it, when no other home shares much of it
_own=_DD(list);_shared=set()
for ai,a in enumerate(AR):
    if a['k'] not in _YK or a['g'].area>1500 or a['g'].geom_type!='Polygon': continue
    c=[]
    for k in _bt.query(a['g'],'dwithin',distance=.7):
        k=int(k)
        if BL[k]['k'] in('shed','ware','canopy','greenhouse','silo','barn'): continue
        l=a['g'].buffer(.75).intersection(BG[k].exterior if BG[k].geom_type=='Polygon' else BG[k].boundary).length
        if l>1.5: c.append((l,k))
    c.sort(reverse=True)
    if c and (len(c)==1 or c[0][0]>1.8*c[1][0]):
        if c[0][1] in _JI: _own[c[0][1]].append(ai)
    elif c: _shared.add(ai)
# fence kinds of a place
_FP=_DD(_C);_GP=_DD(_C)
for r in _J:
    for j in _lt.query(BG[r['i']],'dwithin',distance=6):
        if LN[int(j)]['k'] in _FK-{'rope','wall','wall2','stonewall','adobewall'}: _FP[r['t']][LN[int(j)]['k']]+=1
    for ai in _own[r['i']]:
        if AR[ai]['k'] in _GL: _GP[r['t']][AR[ai]['k']]+=1
_STY={};_GST=_DD(lambda:None)
_ST=lambda i,t:(t,(BL[i]['a'][0] if BL[i].get('a') else 'block%d_%d'%(BG[i].centroid.x//160,BG[i].centroid.y//160)))
_CR=[r for r in _RD if r['c'] in('hw','main','street','rural','lane')];_crt=STRtree([r['l'] for r in _CR])
def _vk(i):      # the through road of a village has one kind of fence, each side lane one
    j=int(_crt.nearest(BG[i].centroid));return 'through' if _CR[j]['c']!='lane' else 'lane%d_%d'%(_CR[j]['l'].centroid.x//150,_CR[j]['l'].centroid.y//150)
def _style(i,t,z):
    pal=_C({k:v for k,v in _FP[t].items() if k in('fence','hedge','lowwall','whitewall','mudwall')}) or _C(fence=3)
    if len(pal)==1 and 'mudwall' not in pal and t!='雪山村庄': pal['lowwall']=max(1,list(pal.values())[0]//2)
    top=pal.most_common(2 if z=='镇' else 3);top=[q for q in top if q[1]>=.18*top[0][1]]
    key=_ST(i,t) if z=='镇' else (t,_vk(i))
    if key not in _STY: q=random.Random(str(key)+'s');k_=q.choices([a_[0] for a_ in top],[a_[1] for a_ in top])[0];_STY[key]=(k_,{'lowwall':'i','whitewall':'w','mudwall':'w','fence':'w','hedge':'g'}[k_]+str(1+(sum(map(ord,str(key[1])))%2)))
    return _STY[key]
_BAYK=[a['k'] for a in AR if a['k'] in('dvs','dvf','dvc','dvg','dvb','dvp','dve')];_KP=_DD(_C)
for r in _J:
    for j in _at.query(BG[r['i']],'dwithin',distance=.4):
        if AR[int(j)]['k'][:2]=='dv': _KP[r['t']][AR[int(j)]['k']]+=1
_CAR=('car_r','car_g','car_y','car_v','car_w','car_b','car','car2')
_KEEP={'tactile','grate','lamp','dropk','dropw','sp_25','sp_35','sp_50','sp_70','zeb4','zeb5','zeb7','zeb9','zeb6','zeb8','refuge','yield','giveway','busbox','signal','walksig','treepit','oneway','gaslamp','lantern'}
_POLE={'lamp','gaslamp','lantern','sp_25','sp_35','sp_50','sp_70','treepit','round','sakura','ginkgo','redmaple','palm','signal','walksig','busbox','bench','planter','bollard','tactile','evpost','oneway','psign','mapboard','board','bin','vending','bike','bikerack','hydrant','grate','pine','jpine','birch','orange_t','olive','cbay','kbay','bay'}
_HWID={'whitewall':.4,'hedge':.6}
def _obst(i,g,own,far):
    """what a plot may not take: other houses with their distance, surfaces, roads, rails, water, other people's ground"""
    q=g.buffer(far);o=[]
    for k in _bt.query(q.buffer(7),predicate='intersects'):
        k=int(k)
        if k!=i and BG[k].intersects(q): o.append(BG[k].buffer(max(.45,min(1.,BG[k].distance(BG[i])*.5)),join_style=2))
    for k,p in PLOT.items():
        if k!=i and p.intersects(q): o.append(p.buffer(.06,join_style=2))
    return o
def _place(i): return
_pltree=[None,[]]
def _hard(i,q):
    o=[_SW[int(k)] for k in _wt.query(q,predicate='intersects')]+[S_[int(k)] for k in _mt.query(q,predicate='intersects')]
    for k in _rt.query(q.buffer(12),predicate='intersects'):
        r=_RD[int(k)]
        if r['c'] in('path','trail','steps','track','alley','ped') or r.get('w',0)<3.3: o.append(r['l'].buffer(r['w']/2+.25,cap_style=2))
    for k in _rl.query(q.buffer(5),predicate='intersects'): o.append(W['rails'][int(k)]['l'].buffer(3.6))
    for k in _lt.query(q,predicate='intersects'):
        l=LN[int(k)]
        if l['k'] in('brook','ditch','canal','swale','drain','tram','tram1','rill','stonewall','wall','adobewall','xbd'): o.append(l['l'].buffer(1.1))
    return o
_order=sorted(_J,key=lambda r:(r['fd']>=3,r['i']));_bs=2.;_grid=_DD(list)      # grid of finished plots
def _gc(g): x0,y0,x1,y1=g.bounds;return [(a,b) for a in range(int(x0//40),int(x1//40)+1) for b in range(int(y0//40),int(y1//40)+1)]
_t0=time.time()
_WADD=[];_WREM=[];_WHY=_C();_WX=[];_NG=[]
def _side(strip,front,loc,dv,U,h,hard,P0):
    g=unary_union([_ag[k] for k in dv]);us=[loc(*c) for q in _pp(g) for c in q.exterior.coords]
    tt=loc(g.centroid.x,g.centroid.y)[0];ls=LineString([P0(tt,-14),P0(tt,14)]);u0=min(q[1] for q in us)
    l=LineString([P0(tt,max(-12,min(-1,u0+.5))),P0(tt,14)]);z=l.intersection(hard)
    if z.is_empty: return None
    c=l.coords[0];ue=max(-12,min(-1,u0+.5))+Point(c).distance(z)
    for w in(3.7,3.4,3.1):
        for du in(0,.5,1,1.5,2,3):
            for dt in(0,.3,-.3,.6,-.6):
                ub=max(u0,ue-7.5)+du
                if ue-ub<5.3: continue
                q=strip(tt+dt,w,ub,ue-.1)
                if q.difference(U).area<.3 and q.intersection(h).area<.1: return strip(tt+dt,w,ub,ue+.4).intersection(U),tt+dt,ue,ub
    return None
def want0(r,side,h0): return bool(r['fd']<98 and not side and not _fixed(h0) and (2.4 if r['z']=='镇' and r['t'] in _CITY|_OLD else 5.9)-r['fd']>.7)
def _one(r):
    global _NA,_NP
    i=r['i'];b=BL[i];h0=BG[i];t=r['t'];rng=random.Random(i*7919);city=r['z']=='镇' and t in _CITY;old=r['z']=='镇' and t in _OLD;small=city or old
    if h0.geom_type!='Polygon': return
    a=b['dr'][0];f=(math.cos(a),math.sin(a));v=(-f[1],f[0]);D=b['door'][:2];own=_own[i];ownU=unary_union([AR[k]['g'] for k in own]) if own else Polygon()
    clear=r['pa']>=8 and r['pc']>=.5
    if clear and r['fd']>=2.8: _n['only fence and gate']+=1
    loc=lambda x,y:((x-D[0])*v[0]+(y-D[1])*v[1],(x-D[0])*f[0]+(y-D[1])*f[1])
    hc=[loc(x,y) for x,y in h0.exterior.coords];t0,t1=min(p[0] for p in hc),max(p[0] for p in hc);u0,u1h=min(p[1] for p in hc),max(p[1] for p in hc)
    reg=h0.buffer(16);near=[int(k) for k in _pt.query(reg,predicate='contains') if int(k) not in _pgone]
    # the place for the car
    gd=[k for k in near if PT[k][0]=='gdoor' and _pg[k].distance(h0)<.5 and min(BG[int(q)].distance(_pg[k]) for q in _bt.query(_pg[k],'dwithin',distance=1))>=h0.distance(_pg[k])-.01]
    dv=[int(k) for k in _at.query(h0,'dwithin',distance=.4) if AR[int(k)]['k'][:2]=='dv' and int(k) not in _agone and _ag[int(k)].area<90]
    dv=[k for k in dv if min(((_ag[k].distance(BG[int(q)]),-_ag[k].buffer(.5).intersection(BG[int(q)]).area,int(q)) for q in _bt.query(_ag[k],'dwithin',distance=.5) if BL[int(q)]['k'] not in('shed','canopy')),default=(0,0,i))[2]==i]
    fg=[k for k in gd if abs(math.remainder(PT[k][3]-a-math.pi,2*math.pi))<.4];side=len(gd)>len(fg)
    _b=reg.bounds;_k9=lambda g:(lambda q:q if q.is_valid else q.buffer(0))(shapely.clip_by_rect(g,_b[0],_b[1],_b[2],_b[3]));hard=unary_union([_k9(g_) for g_ in _hard(i,reg)]);shapely.prepare(hard);others=[int(k) for k in _bt.query(reg.buffer(8),predicate='intersects') if int(k)!=i]
    cl=[_LANDs[int(k)] for k in _ct.query(h0.centroid,predicate='within')];cl=cl[0].buffer(-1.4) if cl else None
    blocked=[];soft=[]
    for k in _at.query(reg,predicate='intersects'):
        k=int(k);A=AR[k]
        if k in own or k in dv or k in _agone or A['k'] in _FREE or k in _shared: continue
        if A['k'] in('walk','pkwalk') and A['g'].area<14 and A['g'].distance(h0)<3.2: soft.append(k);continue
        blocked.append(k)
    plots=[PLOT[k] for c in _gc(reg) for k in _grid[c]];plots=list({id(p):p for p in plots}.values())
    fdv=[k for k in dv if loc(AR[k]['g'].centroid.x,AR[k]['g'].centroid.y)[1]>-1.2]      # drives before the front wall
    _rb=reg.bounds;_cl=lambda g:(lambda q:q if q.is_valid else q.buffer(0))(shapely.clip_by_rect(g,_rb[0]-9,_rb[1]-9,_rb[2]+9,_rb[3]+9)) if len(g.exterior.coords if g.geom_type=='Polygon' else [])>60 else g
    bU=unary_union([_cl(_ag[k]) for k in blocked if not(AR[k]['k']=='water' and AR[k].get('small') and _ag[k].area<45 and ownU.buffer(1).intersects(_ag[k]))]+[p for p in plots]);sdv=[k for k in dv if k not in fdv];sU=unary_union([_ag[k] for k in sdv]) if sdv else Polygon();dcar=[k for k in near if (PT[k][0][:4]=='car_' or PT[k][0] in('car','car2') or PT[k][0][:5]=='cport') and _pg[k].distance(h0)<7]
    # the outer edge of the pavement followed the old wall: even it out before the house
    if r['fd']<6:
        zn=Polygon([(D[0]+v[0]*t_+f[0]*u,D[1]+v[1]*t_+f[1]*u) for t_,u in((t0-3,-3),(t1+3,-3),(t1+3,r['fd']+3.2),(t0-3,r['fd']+3.2))])
        wn=unary_union([_k9(_SW[int(k)]) for k in _wt.query(reg,predicate='intersects')]);mn=unary_union([_k9(S_[int(k)]) for k in _mt.query(reg,predicate='intersects')])
        if wn.intersects(zn) and not mn.is_empty and mn.distance(zn)<6:
            A_=unary_union([wn,mn]).buffer(.02);C_=A_.buffer(2.2,join_style=2,mitre_limit=2).buffer(-2.2,join_style=2,mitre_limit=2).buffer(-.95,join_style=1).buffer(.95,join_style=1)
            add=C_.difference(A_).intersection(zn).difference(unary_union([BG[k].buffer(.25) for k in others if BG[k].distance(zn)<1]+[p.buffer(.05) for p in plots]+[_k9(_ag[k]) for k in blocked]+[_SF[int(k)] for k in _ft.query(reg,predicate='intersects')]));add=unary_union([q for q in _pp(add.buffer(-.02).buffer(.03),.05) if q.distance(wn)<.1]);rem=unary_union(_pp(wn.difference(C_).intersection(zn).difference(mn.buffer(1.05)),.03))
            add=add.difference(h0.buffer(.05)) if want0(r,side,h0) is False else add
            if add.area>.05 or rem.area>.05: _WADD.append(add);_WREM.append(rem);hard=hard.union(add).difference(rem);shapely.prepare(hard);_n['pavement edge made even']+=1
    # how far back
    want=0
    if r['fd']<98 and not side and not _fixed(h0):
        goal=2.4 if small else 5.9;want=goal-r['fd'];want=want if want>.7 else 0
    d=0;hs0=_hs(h0) if want else 0
    if want:
        best=0;s_=.5;why='';hF=hard.difference(h0.buffer(.4,join_style=2));bF=bU.difference(h0.buffer(.1));shapely.prepare(hF);shapely.prepare(bF)
        while s_<=want+.01:
            n=_tr(h0,-f[0]*s_,-f[1]*s_);nb=n.buffer(.5,join_style=2);ok=True
            for k in others:
                q=BG[k].distance(n)
                if q<1.1 and q<BG[k].distance(h0)-.04 and not(BL[k]['k'] in('shed','canopy') and q>.25): ok=False;why='house';break
            if not ok or (cl is not None and not cl.contains(n)): break
            n3=n.buffer(.08);n4=n.buffer(.38,join_style=2)
            why=[AR[k]['k'] for k in blocked if _ag[k].intersects(n3)] or ('side' if sU.intersection(n).area>.4 else 'hard')
            if (hF.intersects(n4) and hF.intersection(n4).area>.04) or (bF.intersects(n3) and bF.intersection(n3).area>.12) or sU.intersection(n).area>.4: break
            why='slope'
            if _fixed(n) or _hs(n)>max(1.3,hs0+.35): break
            best=s_;s_+=.25
        d=best if best>=.75 else 0
        if not d: _WHY[str(why)]+=1;_WX.append((round(D[0]),round(D[1]),str(why)))
        _n['moved' if d else 'no room behind']+=1;_n['moved full']+=bool(d and d>want-.5)
    dx,dy=-f[0]*d,-f[1]*d;h=_tr(h0,dx,dy);D1=(D[0]+dx,D[1]+dy);P0=lambda t_,u:(D1[0]+f[0]*u+v[0]*t_,D1[1]+f[1]*u+v[1]*t_)
    # the plot
    shd=[k for k in others if BL[k]['k'] in('shed','canopy','greenhouse') and BG[k].area<30 and ownU.buffer(1.2).intersection(BG[k]).area>.3*BG[k].area]
    sl,sr=rng.uniform(1.2,2.6),rng.uniform(1.2,2.6);bk=0 if own and ownU.area>40 else rng.uniform(1.5,4.5)
    ray=[LineString([P0(q,.4),P0(q,15)]).intersection(hard) for q in(t0+1,-1,0,1,t1-1)];ds=[LineString([P0(q,0),P0(q,.01)]).distance(z) for q,z in zip((t0+1,-1,0,1,t1-1),ray) if not z.is_empty];reach=(max(ds)+2.5) if ds and min(ds)<11 else max(3.5,u1h+3.5)
    base=Polygon([P0(t0-sl,u0-bk),P0(t1+sr,u0-bk),P0(t1+sr,reach),P0(t0-sl,reach)])
    oth=[BG[k].buffer(max(.4,min(1.1,BG[k].distance(h)*.5)),join_style=2) for k in others if k not in shd and BG[k].distance(h)<16]
    fp=[_SF[int(k)] for k in _ft.query(reg,predicate='intersects') if int(k) not in _fgone and not(_SF[int(k)].area<16 and _SF[int(k)].distance(Point(D))<.5)]
    U=unary_union([base,h.buffer(.5,join_style=2),h0.buffer(.3,join_style=2)]+[_ag[k].buffer(.35,join_style=2) for k in own]+[_ag[k] for k in dv]+[BG[k].buffer(.7,join_style=2) for k in shd]).buffer(.5,join_style=2).buffer(-.5,join_style=2)
    U=U.difference(unary_union([hard.buffer(.05),bU.buffer(.05)]+oth+fp))
    if cl is not None: U=U.intersection(cl.buffer(.7))
    U=unary_union([U.buffer(-1.15,join_style=2).buffer(1.15,join_style=2),h.buffer(.3,join_style=2).intersection(U)]+[_ag[k].intersection(U) for k in dv]);U=U.buffer(-.4,join_style=2).buffer(.4,join_style=2).buffer(.35,join_style=2).buffer(-.35,join_style=2).difference(unary_union([hard,bU]+oth));ps=_pp(U,4)
    if not ps: _n['no plot']+=1;return
    U=max(ps,key=lambda q:q.intersection(h.buffer(.6)).area+q.area*.01);U=Polygon(U.exterior).simplify(.2)
    if U.intersection(h).area<.6*h.area or not U.is_valid or U.difference(h).area<8: _n['no plot']+=1;NOFIT.append(i);d=0 if d else 0;return
    # a narrow strip between two plots belongs to one of them: neighbours share the fence
    nb_=[p for p in plots if p.distance(U)<1.9]+[_cl(_ag[k]) for k in blocked if AR[k]['k'] in _YK and _ag[k].distance(U)<1.9]
    if nb_:
        N_=unary_union(nb_);C_=unary_union([U,N_]).buffer(.95,join_style=2).buffer(-.95,join_style=2).difference(unary_union([N_.buffer(.06,join_style=2),hard.buffer(.05),bU.buffer(.04)]+oth+fp))
        q_=[q for q in _pp(C_.buffer(-.05).buffer(.05),.3) if q.distance(U)<.12]
        if q_: z=_mx(unary_union([U]+[q.buffer(.13,join_style=2) for q in q_]).buffer(.02).buffer(-.02).difference(unary_union([N_.buffer(.05,join_style=2),hard,bU]+oth)).buffer(-.12,join_style=2).buffer(.12,join_style=2));U=Polygon(z.exterior).simplify(.1) if z.area>U.area*.9 and z.is_valid else U;_n['strip joined']+=1
    # car: garage in front, a place that exists, or a new one before the house
    P_=lambda k:loc(PT[k][1],PT[k][2]);ap=None;car=None;newbay=False;gw=3.4
    _fm={}
    def front(tt):
        q=round(tt,2)
        if q not in _fm: _fm[q]=_front(q)
        return _fm[q]
    def _front(tt):      # wall of the house at tt, and the way out from there
        z=LineString([P0(tt,u0-1),P0(tt,u1h+1)]).intersection(h);uw=max((loc(*c)[1]+d for g_ in getattr(z,'geoms',[z]) for c in g_.coords),default=0) if not z.is_empty else 0
        l=LineString([P0(tt,uw+.15),P0(tt,uw+14)]);z=l.intersection(hard);return uw,(uw+.15+Point(l.coords[0]).distance(z) if not z.is_empty else None)
    def strip(tt,w,uw,ue): return Polygon([P0(tt-w/2,uw),P0(tt+w/2,uw),P0(tt+w/2,ue),P0(tt-w/2,ue)])
    sd=1 if (t0+t1)/2<0 else -1
    if fg:
        tt=loc(PT[fg[0]][1],PT[fg[0]][2])[0];uw,ue=front(tt)
        if ue is not None:
            s_=1 if tt<0 else -1      # wider on the side of the door
            w=3.3 if abs(tt)<2.6 else 4.;c_=tt+s_*(w-3.3)/2;ap=strip(c_,w,uw,ue+.4).intersection(U);car=(tt-s_*.0,uw,ue) if ue-uw>5.45 and rng.random()<.5 else None;gt=tt+s_*.05;ge=ue
    elif fdv and not sdv and d and (lambda tt,q:q[1] is not None and 5.45<q[1]-q[0]<9 and strip(tt,3.7,q[0],q[1]-.1).difference(U).area<.5)(tf:=loc(unary_union([_ag[k] for k in fdv]).centroid.x,unary_union([_ag[k] for k in fdv]).centroid.y)[0],front(tf)):
        tt=tf;uw,ue=max(front(tt-1.2)[0],front(tt)[0],front(tt+1.2)[0]),front(tt)[1];s_=1 if tt<0 else -1;ap=strip(tt,3.9,uw,ue+.4).intersection(U);car=(tt-s_*.7,uw,ue) if dcar and ue-uw>5.45 else None;gt=tt;ge=ue;fg=[-1]
    elif dv and (lambda q:q)(sb:=_side(strip,front,loc,dv,U,h,hard,P0)):
        ap,gt,ge,car=sb[0],sb[1],sb[2],(sb[1],sb[3],sb[2]) if dcar and not any(PT[k][0][:5]=='cport' for k in dcar) else None;fg=[-1]
        if any(PT[k][0][:5]=='cport' for k in dcar): fg=[];newbay=False;_cp=1
    elif sdv or fdv:
        ap=unary_union([_ag[k] for k in dv]).intersection(U.buffer(.3)).difference(h)
        if d and fdv and not sdv: ap=unary_union([ap]+[_tr(ap,-f[0]*q,-f[1]*q) for q in(d*.33,d*.66,d)]).buffer(.3,join_style=2).buffer(-.3,join_style=2).difference(h).intersection(U)
        ap=_mx(ap);ap=None if ap.area<5 else ap
    elif not small and d and (r['own'] or '')!='':
        # a new place: needs a road for cars before it and nothing in the way on the pavement
        c_=[]
        for tt in [x_/2 for x_ in range(int((t0-sl+2.1)*2),int((t1+sr-2.1)*2)+1)]:
            if abs(tt)<2.7: continue
            uw=max(front(tt-1.8)[0],front(tt)[0],front(tt+1.8)[0]);ue=front(tt)[1]
            if ue is None or not 5.45<ue-uw<9: continue
            sp=strip(tt,3.9,uw,ue-.1)
            if sp.difference(U).area>.35: continue
            out=LineString([P0(tt,ue-.2),P0(tt,ue+6.5)]);ms=[S_[int(k)] for k in _mt.query(out,predicate='intersects')]
            if not ms: continue
            um=ue-.2+min(Point(out.coords[0]).distance(m_.intersection(out)) for m_ in ms);pv=strip(tt,3.6,ue-.2,um+.2)
            if unary_union([_SW[int(k)] for k in _wt.query(pv,predicate='intersects')]+ms).intersection(pv).area<.86*pv.area: continue
            if any(PT[k][0] in _POLE and pv.distance(_pg[k])<.35 for k in near) or any(PT[k][0][:3] in('zeb','bs_') and pv.distance(_pg[k])<5.5 for k in near) or any(PT[k][0] in('yield','giveway','stopline','refuge','busbox') and pv.distance(_pg[k])<5 for k in near): continue
            c_.append((abs(abs(tt)-3.6)+rng.random()*.6,tt,uw,ue,um))
        if c_: _,tt,uw,ue,um=min(c_);s_=1 if tt<0 else -1;ap=strip(tt,3.9,uw,ue+.4).intersection(U);car=(tt-s_*.75,uw,ue);newbay=True;gt=tt;ge=ue
    ways=[];gates=[];lk=None;kd=None
    if ap is not None: ap=_mx(ap.difference(h));ap=None if ap.area<4 else ap
    if ap is not None:
        # from the court to the door, along the front wall
        p=Point(P0(0,.75))
        if ap.distance(p)>.55:
            z=LineString([P0(-20,.8),P0(20,.8)]).intersection(ap);q=min(_ls(z,.2),key=lambda q:q.distance(p),default=None);q=nearest_points(q,p)[0] if q is not None else nearest_points(ap,p)[0]
            l=LineString([P0(0,.75),(q.x,q.y)]);lk=unary_union([l.buffer(.62,cap_style=2),Polygon([P0(-.65,0),P0(.65,0),P0(.65,1.35),P0(-.65,1.35)])]).intersection(U).difference(h).difference(ap);lk=_mx(lk)
            if l.buffer(.3).intersection(h).area>.15 or l.length>13 or unary_union([lk,ap]).buffer(.05).geom_type!='Polygon': lk=None;_n['door has its own way']+=1
        else: lk=Polygon()
    if lk is None:      # small gate and path
        uw,ue=0,front(0)[1]
        if ue is None: ue=min(reach,3.6)
        l=strip(0,1.25,0,ue+.3).intersection(U).difference(h);ways.append(_mx(l));gates.append(('bgate',P0(0,ue-.3),a+math.pi/2,.8,.62))
    # the fence
    kf,gst=_style(i,t,r['z']);kfr=kf;openf=False
    ring=LineString(U.buffer(-.22,join_style=2).exterior.coords) if U.buffer(-.22,join_style=2).geom_type=='Polygon' else LineString(U.exterior.coords)
    away=[h.buffer(.28,join_style=2)]+[w_.buffer(.05) for w_ in ways];
    if ap is not None:
        # one wide gate where the court meets the way
        e=ring.intersection(ap.buffer(.02));e=_ls(linemerge(e) if e.geom_type=='MultiLineString' else e,1.6)
        e=[q for q in e if q.distance(hard)<1.3]
        best_=None
        for q in [LineString([l_.coords[k],l_.coords[k+1]]) for l_ in e for k in range(len(l_.coords)-1)]+[c_ for l_ in e if len(l_.coords)>2 for w_ in (3.55,2.8) if l_.length>w_-.3 for x_ in range(int(max(0,l_.length-w_)/.35)+1) for c_ in [LineString([l_.interpolate(x_*.35),l_.interpolate(min(l_.length,x_*.35+w_))])] if c_.length>.975*min(w_,l_.length)]:
            if q.length<1.9: continue
            (x0,y0),(x1,y1)=q.coords;o=math.atan2(y1-y0,x1-x0);m_=q.interpolate(.5,normalized=True);L=min(q.length-.05,3.5)
            if fg or newbay:
                g_=LineString([P0(gt,-14),P0(gt,ge+2)]).intersection(q)
                if not g_.is_empty and g_.geom_type=='Point': pj=max(L/2,min(q.length-L/2,q.project(g_)));m_=q.interpolate(pj)
            inn=o+math.pi/2;inn=inn if U.contains(Point(m_.x+.6*math.cos(inn),m_.y+.6*math.sin(inn))) else inn+math.pi
            op=Point(m_.x-1.1*math.cos(inn),m_.y-1.1*math.sin(inn));way_=LineString([(m_.x-.3*math.cos(inn),m_.y-.3*math.sin(inn)),(m_.x-3*math.cos(inn),m_.y-3*math.sin(inn))])
            if hard.distance(op)>.7 and not any(_SF[int(k)].distance(op)<.5 for k in _ft.query(op,'dwithin',distance=.5)) and not any(AR[int(k)]['k'] in('walk','plaza','plaza_d','pkwalk','asphalt','parking','court','sandlot','yard') and int(k) not in own and int(k) not in dv for k in _at.query(op,'dwithin',distance=.4)): continue
            if any(BG[k].intersects(way_) for k in others): continue
            if best_ is None or L>best_[0]+.05: best_=(L,m_,inn)
        if best_: L,m_,inn=best_;gates.append(('W',(m_.x,m_.y),inn-math.pi/2,L,L/2))
        elif ap.distance(hard)>.6 and not ways:      # the court does not reach the street: a small gate for people
            ue=front(0)[1] or min(reach,3.6);l=_mx(strip(0,1.25,0,ue+.3).intersection(U).difference(h).difference(ap));ways.append(l);gates.append(('bgate',P0(0,ue-.3),a+math.pi/2,.8,.62));away.append(l.buffer(.05));_n['small gate instead']+=1
        if not gates or gates[-1][0]!='W': _n['court without gate']+=1;_NG.append((round(D[0]),round(D[1]),len(dv)))
        away.append(ap.buffer(.02)) if not gates or gates[-1][0]!='W' else None
    away+=[Point(g_[1]).buffer(g_[4],cap_style=1) if g_[0]!='W' else affinity.rotate(box(g_[1][0]-g_[4],g_[1][1]-.6,g_[1][0]+g_[4],g_[1][1]+.6),g_[2],origin=g_[1],use_radians=True) for g_ in gates]
    ug=[k for k in near if PT[k][0]=='bgate' and U.buffer(.8).contains(_pg[k])];away+=[_pg[k].buffer(.72) for k in ug]
    away+=[BG[k].buffer(.2,join_style=2) for k in others if k not in shd and BG[k].distance(U)<.8]
    keepL=[LN[int(j)]['l'].difference(U.buffer(.3)) for j in _lt.query(U,'dwithin',distance=.9) if LN[int(j)]['k'] in _FK];keepL=[q for g_ in keepL for q in _ls(g_,1.) ]+[l['l'] for c in _gc(U.buffer(1)) for l in _grid[('L',)+c] if l['l'].distance(U)<.8]
    away+=[q.buffer(.75,cap_style=2) for q in keepL]
    L=ring.difference(unary_union(away));L=linemerge(L) if L.geom_type=='MultiLineString' else L
    if openf: L=L.difference(Polygon([P0(t0-9,.5),P0(t1+9,.5),P0(t1+9,30),P0(t0-9,30)]));L=linemerge(L) if L.geom_type=='MultiLineString' else L
    fz=Polygon([P0(t0-9,max(.6,u1h*.5)),P0(t1+9,max(.6,u1h*.5)),P0(t1+9,30),P0(t0-9,30)]);out=[]
    for q in _ls(L,.55):
        if kfr==kf: out.append(dict(k=kf,l=q));continue
        for z,k_ in((q.intersection(fz),kfr),(q.difference(fz),kf)): out+=[dict(k=k_,l=w_) for w_ in _ls(linemerge(z) if z.geom_type=='MultiLineString' else z,.55)]
    # ---- write it down
    if d:
        b['g']=h;BG[i]=h;b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['door']=(D[0]+dx,D[1]+dy,*b['door'][2:]);MOVED.append((round(r['x'],2),round(r['y'],2),round(dx,3),round(dy,3)))
        for q in W['pois']:
            if h0.contains(Point(q['x'],q['y'])) : q['x']+=dx;q['y']+=dy
    for j in _lt.query(U,'dwithin',distance=.35):
        if LN[int(j)]['k'] in _FK-{'rope','stonewall','wall','adobewall'}: _cut[int(j)].append(U.buffer(.3))
    for k in soft: _agone.add(k)
    for k in _ft.query(Point(D),'dwithin',distance=.5):
        if _SF[int(k)].area<16: _fgone.add(int(k))
    col=max(_KP[t],key=_KP[t].get,default='dvs') if not dv else AR[dv[0]]['k'];pav=[]
    if ap is not None:
        for k in dv: _agone.add(k)
        ap2=ap.union(lk.buffer(.03,join_style=2)) if lk is not None and lk.area>.2 else ap;ap2=_mx(ap2.buffer(.03,join_style=2).buffer(-.03,join_style=2).difference(h));kk=col if col!='dvl' else 'dvs';_NA.append(dict(k=kk,g=ap2,a=a,pri=3.31));pav.append(ap2);_n['one wide gate']+=any(g_[0]=='W' for g_ in gates)
    for w_ in ways:
        if w_.area>.3: _NA.append(dict(k='pkwalk',g=w_,a=a,pri=2.3));pav.append(w_)
    pU=unary_union(pav) if pav else Polygon()
    if d:
        for k in blocked:
            if AR[k]['k']=='water' and AR[k].get('small') and _ag[k].area<45 and AR[k]['g'].distance(h)<.5:
                z=_tr(AR[k]['g'],dx,dy)
                if U.buffer(-.4).contains(z) and z.distance(h)>.5 and not z.buffer(.3).intersects(pU): AR[k]['g']=z;_ag[k]=z;_n['pond moved']+=1
                else: _agone.add(k);_n['pond away']+=1
    # ground: own garden grows round the house, a paved back court stays what it is
    gl=[k for k in own if AR[k]['k'] in _GL];oc=[k for k in own if k not in gl];rest=U.difference(unary_union([h]+[_ag[k] for k in oc]))
    for k in oc:
        z=_mx(_ag[k].difference(h.buffer(.02)).difference(pU));AR[k]['g']=z;_ag[k]=z
        if z.area<1.5: _agone.add(k)
    if gl:
        m_=max(gl,key=lambda k:_ag[k].area);z=_mx(rest);AR[m_]['g']=z;_ag[m_]=z
        for k in gl:
            if k!=m_: _agone.add(k)
        _NA+=[dict(k=AR[m_]['k'],g=q,a=a) for q in _pp(rest,1.5) if q is not z and not q.equals(z)]
    else:
        gk=max(_GP[t],key=_GP[t].get,default='garden');_NA+=[dict(k=gk,g=q,a=a) for q in _pp(rest,1.5)]
    for k in _shared:
        if _ag[k].intersects(U): z=_mx(_ag[k].difference(U.buffer(.02)));AR[k]['g']=z;_ag[k]=z;(_agone.add(k) if z.area<2 else None)
    # things
    hb=h.buffer(.15)
    for k in near:
        p=PT[k];P=_pg[k];K_=p[0]
        if K_ in('gdoor','bstep','roofsun','roofgear') or K_[:3]=='sr_':
            if d and P.distance(h0)<.75 and all(BG[q].distance(P)>P.distance(h0)-.01 for q in others if BG[q].distance(h0)<2): _pmv[k]=(dx,dy)
            continue
        if K_=='bgate' or K_ in _KEEP: continue
        inU=U.contains(P);
        if not inU: continue
        s_=(p[4] if len(p)>4 else 1)
        if K_[:4]=='car_' or K_ in('car','car2'):
            if fg or newbay: _pgone.add(k)
            else:      # the whole car inside, off the walls of the house
                rc=lambda e:affinity.rotate(box(P.x+f[0]*e-2.3,P.y+f[1]*e-.95,P.x+f[0]*e+2.3,P.y+f[1]*e+.95),p[3],origin=(P.x+f[0]*e,P.y+f[1]*e),use_radians=True)
                e=next((e for e in(0,-.3,-.6,-.9,-1.2,-1.6,-2,-2.5,-3,.3,.6,.9) if ring.distance(rc(e))>.2 and U.contains(rc(e)) and rc(e).intersection(h).area<.02),None)
                if e is None: _pgone.add(k);_n['car had no room']+=1
                elif e: _pmv[k]=(f[0]*e,f[1]*e)
            continue
        if K_[:5]=='cport': continue
        big=K_ in('round','ginkgo','palm','orange_t','pine','redmaple','sakura','birch','jpine','olive');rr=.55*s_ if not big else .9
        if d and P.distance(h)<rr+.1:
            q=Point(P.x+dx,P.y+dy)
            if not big and U.buffer(-.4).contains(q) and q.distance(h)>.3 and pU.distance(q)>.4 and not any(math.hypot(PT[z][1]-q.x,PT[z][2]-q.y)<.9 for z in near if z!=k and z not in _pgone): _pmv[k]=(dx,dy)
            else: _pgone.add(k);_n['thing under the house']+=1
        elif pU.distance(P)<rr*.6 or P.distance(ring)<(.5 if not big else .35) and loc(P.x,P.y)[1]+d>.5: _pgone.add(k)
    if car:
        tt,uw,ue=car;_NP.append((rng.choice(_CAR[:6]),*P0(tt,(uw+ue-.3)/2+.05),a+(math.pi if rng.random()<.7 else 0),1 if ue-uw>5.7 else .95));_n['car in the court']+=1
    if newbay:
        q=min(((_pg_.distance(Point(r['x'],r['y'])),j) for j,_pg_ in ((int(j),Point(_HL[int(j)]['x'],_HL[int(j)]['y'])) for j in _hpt.query(Point(r['x'],r['y']),'dwithin',distance=6))),default=None);c=P0(car[0],(uw+ue)/2);_n['new place for a car']+=1
        if q: MADE.append((_HL[q[1]]['x'],_HL[q[1]]['y'],round(c[0],1),round(c[1],1)))
        if not any(PT[k][0]=='dropk' and _pg[k].distance(Point(P0(gt,um)))<2 for k in near) and um-ue>.6: _NP.append(('dropk',*P0(gt,um-.85),a+math.pi,1))
    for g_ in gates:
        if g_[0]=='W': _NP.append(('cgate_'+gst,*g_[1],g_[2],round(g_[3]/3.5,3)))
        else: _NP.append(('bgate',*g_[1],g_[2],g_[3])) if any(math.hypot(1,0) and l['l'].distance(Point(g_[1]))<1.3 for l in out) else None
    # a little life before the house
    fa=U.intersection(Polygon([P0(t0-3,.4),P0(t1+3,.4),P0(t1+3,20),P0(t0-3,20)])).buffer(-.65,join_style=2).difference(unary_union([pU.buffer(.45),h.buffer(.3)]+[Point(P0(0,.6)).buffer(1.2)]));nn=0
    if fa.area>3 and not small or fa.area>2:
        x0,y0,x1,y1=fa.bounds;kit=rng.sample([('potrow',.8,.9),('pottedtree',.9,.6),('blooms',.45,.9),('flowerbed',.7,1.1),('greens',.6,1.1),('bush',.7,.8),('birdt',.9,.6),('seat_b',.9,.8),('round',.42,1.5),('bench',.85,.9),('herbs',.9,1.),('stone',.6,.6)],4)
        for (kk,sc,rr) in kit[:rng.choice([0,1,1,2,2,3])]:
            for _ in range(8):
                q=Point(rng.uniform(x0,x1),rng.uniform(y0,y1))
                if fa.contains(q.buffer(max(.05,rr-.65))) and all(math.hypot(z[1]-q.x,z[2]-q.y)>rr+.9 for z in _NP[-6:]) and not any(_pg[k].distance(q)<rr+.7 for k in near if k not in _pgone): _NP.append((kk,round(q.x,2),round(q.y,2),a+math.pi/2+(math.pi if kk in('bench','seat_b') and 0 else 0),sc));nn+=1;break
    PLOT[i]=U
    for c in _gc(U): _grid[c].append(i)
    for l in out:
        l['nw']=1;_NL.append(l)
        for c in _gc(l['l']): _grid[('L',)+c].append(l)
    _n['plots']+=1;_n['fence '+kf]+=1;_n['front '+(kfr if not openf else 'open')]+=1
_bad=[]
_only=os.environ.get("ONLY","").split(",") if os.environ.get("ONLY") else None
for r in _order:
    if _only and r["t"] not in _only: continue
    try: _one(r)
    except shapely.errors.GEOSException as e: _bad.append(r['i'])
print('no gate',_NG[:12]);print('no room because',_WHY.most_common(25));json.dump(_WX,open('/tmp/x/wx.json','w'));print('bad shapes',len(_bad),_bad[:9])
# lines: what lay inside a plot is drawn anew
_dead=set();_ex=[]
for j,c in _cut.items():
    q=LN[j]['l'].difference(unary_union(c));q=_ls(linemerge(q) if q.geom_type=='MultiLineString' else q,.6)
    if q: LN[j]['l']=q[0];_ex+=[{**LN[j],'l':z} for z in q[1:]]
    else: _dead.add(j)
# clean ends: nothing runs into a house, a road or a wide gate
_GB=[affinity.rotate(box(p[1]-1.62*p[4],p[2]-.5,p[1]+1.62*p[4],p[2]+.5),p[3],origin=(p[1],p[2]),use_radians=True) for p in _NP if p[0].startswith('cgate')];_gbt=STRtree(_GB);_nb=STRtree(BG)
_hedge=[l for j,l in enumerate(LN) if j not in _dead and l['k']=='hedge'];_all=_NL+_hedge+_ex+[l for j,l in enumerate(LN) if j not in _dead and l['k'] in _FK-{'hedge','stonewall','wall','wall2'}];_seen=set();_split=[]
for l in _all:
    if id(l) in _seen: continue
    if box(5480,15700,6170,16300).intersects(l['l']): continue
    _seen.add(id(l));q=l['l'];c=[_GB[int(k)] for k in _gbt.query(q,predicate='intersects')];nw=any(l is z for z in ()) or l.get('nw') or l['k']=='hedge'
    if nw: c+=[BG[int(k)].buffer(.12,join_style=2) for k in _nb.query(q,'dwithin',distance=.1) if q.intersection(BG[int(k)].buffer(.12)).length>.1]+[S_[int(k)] for k in _mt.query(q,predicate='intersects') if q.intersection(S_[int(k)]).length>.3]
    if l['k']=='hedge': c+=[_SW[int(k)].buffer(.2) for k in _wt.query(q,predicate='intersects') if q.intersection(_SW[int(k)].buffer(-.2)).length>.3]
    if not c: continue
    z=q.difference(unary_union(c));z=_ls(linemerge(z) if z.geom_type=='MultiLineString' else z,.5);_n['line cut clean']+=1
    l['l']=z[0] if z else LineString([(1,1),(1,1.01)]);_split+=[{**l,'l':y} for y in z[1:]]
_NL+=_split
_lf=[l for l in _NL if l['l'].length>.5];_lft=STRtree([l['l'] for l in _lf])
_ol=[l for q_ in (_ex,[l for j_,l in enumerate(LN) if j_ not in _dead]) for l in q_ if l['k'] in _FK and not box(5480,15700,6170,16300).intersects(l['l'])];_olt=STRtree([l['l'] for l in _ol])
def _trim(l,o_):
    if not l['l'].crosses(o_): return
    z=sorted(_ls(l['l'].difference(o_.buffer(.05))),key=lambda q:-q.length)
    if len(z)>1 and (z[1].length<1.3 or z[0].length>.75*l['l'].length): l['l']=z[0];_n['crossing trimmed']+=1
for l in _lf:      # fences that cross: the short tail goes
    for t_,L_ in((_lft,_lf),(_olt,_ol)):
        for k in t_.query(l['l'],predicate='crosses'): _trim(l,L_[int(k)]['l']);_trim(L_[int(k)],l['l'])
_lft=STRtree([l['l'] for l in _lf]);_sz3={'greens':(1.9,1.5),'cloth':(2.,.6),'table':(1.,1.),'flowerbed':(1.4,.8),**{k_:(4.6,1.8) for k_ in _CAR}};_pt3=STRtree(list(PLOT.values()));_hb3=STRtree(BG)
_fin=[k for k,p in enumerate(PT) if p[0] in _sz3 and k not in _pgone and len(_pt3.query(_pg[k],'dwithin',distance=1.5))]
for k in _fin:
    p=PT[k];s_=p[4] if p[0] not in _CAR else 1;e_=_pmv.get(k,(0,0));a_,b_=_sz3[p[0]];X,Y=p[1]+e_[0],p[2]+e_[1];q=affinity.rotate(box(X-a_/2*s_,Y-b_/2*s_,X+a_/2*s_,Y+b_/2*s_),p[3],origin=(X,Y),use_radians=True)
    if any(_lf[int(z)]['l'].intersection(q).length>.15 for z in _lft.query(q)) or any(BG[int(z)].intersection(q).area>.15 for z in _hb3.query(q)): _pgone.add(k);_n['off a fence or house']+=1
# the fences that stay follow their street too
_nr={r['i']:r for r in _R if r['z']=='镇' and r['i'] not in PLOT and not box(5480,15700,6170,16300).contains(Point(r['x'],r['y']))}
_ya=STRtree([AR[k]['g'] for k in range(len(AR)) if AR[k]['k'] in _YK and AR[k]['g'].area<1500 and not AR[k].get('n')])
for l in [l for j,l in enumerate(LN) if j not in _dead]+_ex:
    if l['k'] not in('fence','hedge','lowwall','whitewall') or l.get('n') or l['l'].length>90: continue
    m_=l['l'].interpolate(.5,normalized=True)
    if not len(_ya.query(m_,'dwithin',distance=1)): continue
    c=min(((BG[int(k)].distance(l['l']),int(k)) for k in _bt.query(l['l'],'dwithin',distance=9)),default=None)
    if c and c[1] in _nr:
        k_=_style(c[1],_nr[c[1]]['t'],'镇')[0]
        if k_!=l['k']: l['k']=k_;_n['old fence made like its street']+=1
LN[:]=[l for j,l in enumerate(LN) if j not in _dead]+_ex+_NL
for k,(dx,dy) in _pmv.items(): p=PT[k];PT[k]=(p[0],p[1]+dx,p[2]+dy,*p[3:])
PT[:]=[p for k,p in enumerate(PT) if k not in _pgone]+_NP
AR[:]=[a for k,a in enumerate(AR) if k not in _agone and not a['g'].is_empty]+_NA
S['f'][:]=[g for k,g in enumerate(_SF) if k not in _fgone]
def _sun(L):
    try: return unary_union(L) if L else Polygon()
    except Exception: return shapely.union_all([g_.buffer(0) for g_ in L],grid_size=.001)
def _sdf(a_,b_):
    try: return a_.difference(b_)
    except Exception: return shapely.difference(a_.buffer(0),b_.buffer(0),grid_size=.001)
_a=_sdf(_sun(_WADD),_sun([BG[r['i']].buffer(.03) for r in _order])) if _WADD else Polygon();_r=unary_union(_WREM) if _WREM else Polygon();_at2=STRtree(_pp(_a));_rt2=STRtree(_pp(_r));_mm_=STRtree(S['m'] and [g for v in S['m'].values() for g in v]);_used=set();_o=[]
for g in S['w']:
    A_=[int(k) for k in _at2.query(g,'dwithin',distance=.06) if int(k) not in _used];_used|=set(A_);R_=[_rt2.geometries[int(k)] for k in _rt2.query(g,predicate='intersects')]
    if A_ or R_: g=_sdf(_sdf(_sun([g]+[_at2.geometries[k].buffer(.04,join_style=2) for k in A_]),_sun(R_)).buffer(.01).buffer(-.01),_sun([_vd(_mm_.geometries[int(k)]) for k in _mm_.query(g,predicate='intersects')]))
    _o+=_pp(g,.3)
S['w'][:]=_o;print('pavement added',round(_a.area),'taken',round(_r.area))
for l in LN: l.pop('nw',None)
LN[:]=[l for l in LN if l['l'].length>.05]
_zf=[l['l'] for l in LN if l['k'] in _FK];_zt=STRtree(_zf);_zp=STRtree(list(PLOT.values()));_zb=STRtree(BG);_zw=STRtree(S['w']);_kk=[]
for p in PT:
    if p[0] in _CAR and len(_zp.query(Point(p[1:3]),'dwithin',distance=.5)):
        q=affinity.rotate(box(p[1]-2.3,p[2]-.92,p[1]+2.3,p[2]+.92),p[3],origin=(p[1],p[2]),use_radians=True)
        if any(_zf[int(k)].intersection(q).length>.15 for k in _zt.query(q)) or any(BG[int(k)].intersection(q).area>.2 for k in _zb.query(q)) or any(S['w'][int(k)].intersection(q).area>.35 for k in _zw.query(q)): _n['car away']+=1;continue
    _kk.append(p)
PT[:]=_kk
json.dump(MOVED,open('/tmp/bt/moved313.json','w'));json.dump(MADE,open('/tmp/bt/made313.json','w'));pickle.dump(PLOT,open('/tmp/bt/plot313.pkl','wb'))
print(dict(_n),'moved',len(MOVED),'places',len(MADE),'lines new',len(_NL),'gone',len(_dead),'points gone',len(_pgone),'moved',len(_pmv),round(time.time()-_t0),'s')
