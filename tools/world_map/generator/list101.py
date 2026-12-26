# mouths of the underpasses stand in the bank of the motorway itself, not in the meadow before it; under a bridge a path needs none
from shapely.ops import nearest_points as _n1,unary_union as _u1
_c1=__import__('collections').Counter();_H=W['hwy'];_hl=_H['l']
_wa1=_T48([a['g'] for a in AR if a['k'] in('water','moat','canalw','brine0') and a.get('g') is not None]+[l['l'].buffer(1.6) for l in LN if l['k'] in('canal','drain','ditch','rill','stream')])
_del1=set();_pl=[r['l'] for r in RD if r['c'] in('path','trail','track','lane','rural')];_pt1=_T48(_pl)
for i,p in enumerate(PT):
    if p[0]!='culvert' or len(_wa1.query(Point(p[1:3]),predicate='dwithin',distance=3)): continue
    q=Point(p[1:3]);d=_hl.distance(q)
    if d>60: _c1['no motorway']+=1;print('  far',p[1:4]);continue
    s=_hl.project(q);kd=next((k for a,b,k in _H['seg'] if a<=s<=b),'g');f=_hl.interpolate(s);t=_hl.interpolate(min(_hl.length,s+1));tx_,ty_=t.x-f.x,t.y-f.y;sd=1 if tx_*(q.y-f.y)-ty_*(q.x-f.x)>0 else -1
    if kd=='v': _del1.add(i);_c1['under a bridge: gone']+=1;continue
    hw=_H['w']/2+(3.9 if any(a-12<=s<=b+12 and e==sd for a,b,e in _H['mouth']) else 0)+.9
    P=[_pl[int(k)] for k in _pt1.query(q,predicate='dwithin',distance=1)];ok=None
    for l in P:
        S0=[l.interpolate(u) for u in [v*.25 for v in range(int(l.length*4))]];C=[z for z in S0 if abs(_hl.distance(z)-hw)<.2 and z.distance(q)<30]
        if C: ok=min(C,key=lambda z:z.distance(q))
    if ok is None: print('  no edge',[round(v,1) for v in p[1:4]],kd,round(d,1),hw,len(P));_c1['left']+=1;continue
    f=_hl.interpolate(_hl.project(ok));PT[i]=('culvert',round(ok.x,2),round(ok.y,2),round(math.atan2(ok.y-f.y,ok.x-f.x),3))+tuple(p[4:]);_c1['moved']+=1;print('  moved',round(ok.x),round(ok.y),kd,round(d-hw,1))
PT[:]=[p for i,p in enumerate(PT) if i not in _del1]
print('portals',dict(_c1))
# water plants only where there is water; a sunshade not over a roof
import json as _j1
def _d1(f):
    x=y=0;o=[]
    for i in range(0,len(f)-1,2): x+=f[i];y+=f[i+1];o.append((x/10,y/10))
    return o
def _p1(p):
    r=[_d1(q) for q in p if len(q)>5];return Polygon(r[0],r[1:]).buffer(0) if r and len(r[0])>2 else Polygon()
_J1=_j1.load(open('/tmp/x/cand11/world.json'));_G1=[a['g'] for a in AR if a.get('g') is not None and a['k'] in('water','moat','canalw','brine0','reedbed','reedcut','paddyw','paddy','marsh','lotus')]+[l['l'].buffer(2) for l in LN if l['k'] in('canal','drain','ditch','rill','stream','brook')]+[g for k in('rivers','lakes') for p in _J1[k] for g in [_p1(p)] if not g.is_empty]
_wet1=_T48(_G1);_bd1=_T48([b['g'] for b in BL if b['k'] not in('canopy','footbridge')]);_sea1=_T48([g for p in _J1['land'] for g in [_p1(p).boundary] if g.length]);_dr1=set();_cc=__import__('collections').Counter();_xs=[]
_bs1=[b['g'] for b in BL if b['k'] not in('canopy','footbridge') and b['g'].area<90];_bd1=_T48(_bs1)
_ll=[(i,Point(p[1:3])) for i,p in enumerate(PT) if p[0]=='lily' and not(2950<p[1]<3150 and 3950<p[2]<4120) and not len(_wet1.query(Point(p[1:3]),predicate='dwithin',distance=1))];_dr1|={i for i,_ in _ll};print('lily',[(round(q.x),round(q.y)) for _,q in _ll])
for i,p in enumerate(PT):
    if p[0] in('reeds','reed') and any(q.distance(Point(p[1:3]))<14 for _,q in _ll) and not len(_wet1.query(Point(p[1:3]),predicate='dwithin',distance=2)): _dr1.add(i);_cc['reeds']+=1
    if p[0] in('table','umbrella','tableset','cafeset') and len(_bd1.query(Point(p[1:3]).buffer(.9),predicate='intersects')): _dr1.add(i);_cc[p[0]]+=1;print('  ',p[:3])
PT[:]=[p for i,p in enumerate(PT) if i not in _dr1];print('taken out',len(_dr1),dict(_cc))

# one shelter too many on the carriageway of the tram street; the way into the car park on the mountain road gets round corners
PT[:]=[p for p in PT if not(p[0]=='bs_tram' and math.dist(p[1:3],(23713.8,13285))<2) and not(p[0]=='sakura' and math.dist(p[1:3],(14215.6,5532.2))<1)]
_ro=[g for g in S['m'][5] if g.distance(Point(14216,5532))<7];_big=max(_ro,key=lambda g:g.area);_ap=min(_ro,key=lambda g:g.area)
_U=_u1([_big,_ap]);_z=Point(14216,5529).buffer(16);_f=_U.buffer(3.5,quad_segs=8).buffer(-3.5,quad_segs=8).intersection(_z);_pk=[a for a in AR if a['k']=='pkisle' and a['g'].distance(Point(14216,5532))<7];_q=_U.buffer(2.4,quad_segs=8).buffer(-5.4,quad_segs=8).buffer(3,quad_segs=8);_new=_u1([_U.difference(_z),_q.intersection(_z)]).buffer(.02);_new=max(getattr(_new,'geoms',[_new]),key=lambda g:g.area)
S['m'][5]=[g for g in S['m'][5] if g is not _big and g is not _ap]+[_new];print('apron',round(_big.area),round(_new.area))
_ways=_T48([g for v in S['m'].values() for g in v]+list(S['w']));_n=len(PT);PT[:]=[p for p in PT if not(p[0] in('reeds','reed','fern','tuft') and len(_ways.query(Point(p[1:3]).buffer(.5),predicate='intersects')))];print('plants off the streets',_n-len(PT))
# park paths laid over each other become one surface, no outline across the joint
_P1=[a for a in AR if a['k']=='pkwalk' and a.get('g') is not None and not a['g'].is_empty];_tp=_T48([a['g'] for a in _P1]);_par=list(range(len(_P1)))
def _fd(i):
    while _par[i]!=i: _par[i]=_par[_par[i]];i=_par[i]
    return i
_kk=lambda a:tuple(sorted((k,str(v)) for k,v in a.items() if k not in('g','a','yd','t','d')))
for i,a in enumerate(_P1):
    for j in _tp.query(a['g'],predicate='intersects'):
        j=int(j)
        if j>i and _kk(a)==_kk(_P1[j]) and a['g'].intersection(_P1[j]['g']).area>.3: _par[_fd(i)]=_fd(j)
_gr=__import__('collections').defaultdict(list)
for i in range(len(_P1)): _gr[_fd(i)].append(i)
_rm=set();_m1=0;_exm=[]
for v in _gr.values():
    if len(v)<2: continue
    g=_u1([_P1[i]['g'].buffer(.02) for i in v]);g=g.buffer(.7,quad_segs=6).buffer(-.7,quad_segs=6)
    if g.geom_type!='Polygon': continue
    _P1[v[0]]['g']=g;_rm|={id(_P1[i]) for i in v[1:]};_m1+=1;_exm.append((round(_P1[v[-1]]['g'].centroid.x),round(_P1[v[-1]]['g'].centroid.y),len(v)))
AR[:]=[a for a in AR if id(a) not in _rm];print('paths merged',_m1,len(_rm),_exm[:12])
# the two loops of the seaside station ran on over the main street and through the gardens to nowhere: they end at buffers beside the station
from shapely.ops import substring as _ss1
_R2=[r for r in W['rails'] if r.get('sd') and r.get('hub')=='海边车站'];_ce=[]
_old=_u1([r['l'].buffer(4.5) for r in _R2])
for r,c in zip(_R2,(246,240)):
    L=r['l'];q=L.interpolate(c);v=L.interpolate(c-2);r['l']=_ss1(L,0,c);t=math.atan2(q.y-v.y,q.x-v.x);_ce.append((q,t))
    for k in('br','bk','cu','tn'):
        if r.get(k): r[k]=[u for u in r[k] if L.project(u.interpolate(.5,normalized=True))<c-3]
_bs=[p for p in PT if p[0]=='bufstop'][:3];print('buffers look like',_bs)
_free=_old.difference(_u1([r['l'].buffer(5) for r in _R2]))
_X=[p for p in PT if p[0] in('xing','barrier') and _free.buffer(3).contains(Point(p[1:3]))];print('crossings gone',len(_X),[p[1:4] for p in _X]);_ix={id(p) for p in _X};PT[:]=[p for p in PT if id(p) not in _ix]
_z=_u1([Point(p[1:3]).buffer(15) for p in _X]);_road=_u1([g for v in S['m'].values() for g in v if g.intersects(_z)])
_near=_u1([g for g in S['w'] if g.intersects(_z)]);_fill=_near.buffer(6.5).buffer(-6.5).intersection(_z).difference(_near).difference(_road).difference(_u1([b['g'] for b in BL if b['g'].intersects(_z)]))
_fill=[g for g in getattr(_fill,'geoms',[_fill]) if g.geom_type=='Polygon' and g.area>2];print('pavement closed',[(round(g.area),round(g.centroid.x),round(g.centroid.y)) for g in _fill])


S['w'].extend(_fill)
for q,t in _ce: PT.append(('bufstop',round(q.x+math.cos(t)*1.2,2),round(q.y+math.sin(t)*1.2,2),round(t,3),1))
_blk=_u1([g for v in S['m'].values() for g in v if g.intersects(_free)]+[g for g in S['w'] if g.intersects(_free.buffer(2))]+[g for g in S['f'] if g.intersects(_free)]+[b['g'].buffer(1) for b in BL if b['g'].intersects(_free.buffer(2))]+[a['g'] for a in AR if a.get('g') is not None and a['k'] in('garden','court','jgarden','yard','veg','parking','pkwalk','water','walk') and a['g'].intersects(_free)])
_gr=_free.buffer(1.5).intersection(Polygon([(6140,10950),(6200,10950),(6200,11060),(6140,11060)])).difference(_blk).buffer(-1).buffer(1);_k1=0
for g in getattr(_gr,'geoms',[_gr]):
    if g.geom_type!='Polygon' or g.area<40: continue
    nb=[a for a in AR if a['k']=='park' and a.get('g') is not None and a['g'].distance(g)<.6 and a['g'].area<900]
    if nb: a=max(nb,key=lambda a:a['g'].area);a['g']=_u1([a['g'].buffer(.4),g.buffer(.4)]).buffer(-.35)
    else: AR.append(dict(k='park',a=1.5,g=g,t='街坊的小绿地',d='几棵树，一张长椅。'))
    _k1+=1;c=g.representative_point();mx=g.bounds
    for u in range(int(mx[1])+6,int(mx[3])-4,9):
        s=g.intersection(LineString([(6100,u),(6250,u)]))
        if s.length<4: continue
        m=s.centroid;f=((u*37)%11)/11
        if not len(_T48([Point(p[1:3]) for p in PT if p[0] in('round','tree','bench') and abs(p[1]-m.x)<9 and abs(p[2]-m.y)<9] or [Point(0,0)]).query(m,predicate='dwithin',distance=5)): PT.append(('round' if f>.35 else 'bench',round(m.x+(f-.5)*2,2),round(m.y,2),round(1.5+f,2),round(.55+.35*f,2) if f>.35 else 1))
print('green strips',_k1)
_sea=_u1([_p1(p) for p in _J1['land']]);_n=len(PT);PT[:]=[p for p in PT if not(p[0] in('fern','rocks','stone') and math.dist(p[1:3],(3098,10996))<16 and not(p[1]>3101))];print('ferns at the mouth',_n-len(PT))
for r in W['rails']:                                     # the old mine line stops at buffers
    if r.get('sd') and r['l'].distance(Point(13981,5245))<2 and 185<r['l'].length<197:
        c=[p[:2] for p in r['l'].coords]
        for e,q in((c[-1],c[-3]),(c[0],c[2])): t=math.atan2(e[1]-q[1],e[0]-q[0]);PT.append(('bufstop',round(e[0]-math.cos(t)*.3,2),round(e[1]-math.sin(t)*.3,2),round(t,3),.7));print('mine buffer',[round(v) for v in e])
# the goods loop of 小叶镇 ran over the foot of the road bridge: it is a siding with buffers now, open to the south
_g1=next(r for r in W['rails'] if r.get('sd') and math.dist(r['l'].coords[0][:2],(9334.5,7290))<3 and math.dist(r['l'].coords[-1][:2],(9327,6870))<8)
def _cutr(r,a,b):
    L=r['l'];r['l']=_ss1(L,a,b)
    for k in('br','bk','cu','tn'):
        if r.get(k): r[k]=[u for u in r[k] if a+1<L.project(u.interpolate(.5,normalized=True))<b-1]
    if a>0:
        import numpy as _np1
        for k in('vz','vg','vk'):
            if r.get(k) is not None and r.get('vs') is not None: v=_np1.asarray(r['vs']);m=v>=a-9;r[k]=_np1.asarray(r[k])[m]
        if r.get('vs') is not None: r['vs']=_np1.asarray(r['vs'])[m]-a
def _stop(r,e):
    c=[p[:2] for p in r['l'].coords];p,q=(c[-1],c[-3]) if e else (c[0],c[2]);t=math.atan2(p[1]-q[1],p[0]-q[0]);PT.append(('bufstop',round(p[0]+math.cos(t)*1.2,2),round(p[1]+math.sin(t)*1.2,2),round(t,3),1))
_cutr(_g1,0,258);_stop(_g1,1);print('goods siding ends',[round(v) for v in _g1['l'].coords[-1][:2]])
# the way into the desert depot crossed the road ten metres before a ring: it leaves the main line beyond the tunnel instead, the old lead ends as a short headshunt
_l1=next(r for r in W['rails'] if r.get('dep')=='绿洲停车场' and math.dist(r['l'].coords[0][:2],(13127.2,7174.5))<2)
_ma=min((r for r in W['rails'] if not r.get('sd')),key=lambda r:r['l'].distance(Point(13240,7272)));print('main',_ma.get('n'),round(_ma['l'].distance(Point(13240,7272)),1))
_L=_ma['l'];_s0=_L.project(Point(13240,7272));_a0,_a1=_L.interpolate(_s0),_L.interpolate(_s0+4);_sg=1 if _a1.y>_a0.y else -1
def _mp(s): return _L.interpolate(_s0+_sg*s)
_D=_l1['l'];_best=None
for s in range(4,40,3):
    P,Pn=_mp(s),_mp(s+1);u=(Pn.x-P.x,Pn.y-P.y)
    for t in range(200,292,4):
        Q,Qn=_D.interpolate(t),_D.interpolate(t+1);v=(Qn.x-Q.x,Qn.y-Q.y);d=P.distance(Q)
        if not 50<d<100: continue
        w=.36*d;B=[P,Point(P.x+u[0]*w,P.y+u[1]*w),Point(Q.x-v[0]*w,Q.y-v[1]*w),Q]
        C=[((1-z)**3*B[0].x+3*(1-z)**2*z*B[1].x+3*(1-z)*z*z*B[2].x+z**3*B[3].x,(1-z)**3*B[0].y+3*(1-z)**2*z*B[1].y+3*(1-z)*z*z*B[2].y+z**3*B[3].y) for z in [i/24 for i in range(25)]]
        k=max(abs(math.remainder(math.atan2(C[i+2][1]-C[i+1][1],C[i+2][0]-C[i+1][0])-math.atan2(C[i+1][1]-C[i][1],C[i+1][0]-C[i][0]),6.2831853))/math.dist(C[i],C[i+1]) for i in range(23))
        if _best is None or k*1+t*2e-6<_best[0]: _best=(k+t*2e-6,s,t,C)
print('new lead radius',round(1/_best[0]),_best[1:3])
_cutr(_l1,108,_D.length);_stop(_l1,0)
W['rails'].append({**{k:v for k,v in _l1.items() if k not in('vs','vz','vg','vk','l','cu','bk','br','tn')},'l':LineString(_best[3]),'br':[],'tn':[],'cu':[],'bk':[]})
_n=len(PT);PT[:]=[p for p in PT if not(p[0] in('xing','barrier') and math.dist(p[1:3],(13197,7224.8))<4)];print('crossing gone',_n-len(PT))
