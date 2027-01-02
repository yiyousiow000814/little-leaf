# every car in a yard gets its wide gate to the road and every door its way out (reach.py finds the shut-in ones); drives of two wheel tracks become one court
import math,sys,shapely
sys.path.insert(0,'/tmp/h')
from collections import Counter,defaultdict
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge,nearest_points
from shapely.strtree import STRtree
from shapely import affinity as _af
import reach as _rc
_n6=Counter();_FK6={'fence','hedge','lowwall','whitewall','mudwall','wall2'};S=W['surf']
_pp6=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def _ll6(g):
    g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.01]
    if len(g)>1: g=linemerge(g);g=list(getattr(g,'geoms',[g]))
    return g
_GT={'fence':'cgate_w1','mudwall':'cgate_w2','whitewall':'cgate_w1','lowwall':'cgate_i1','wall2':'cgate_i1','hedge':'cgate_g1'}
_isl6=box(5480,15700,6170,16300)
# 1. wheel tracks
_cl6=[]
for a in AR:
    if a['k'][:2]=='dv' and not a['g'].intersects(_isl6) and a['g'].area<70:
        c=a['g'].buffer(.75,join_style=2).buffer(-.75,join_style=2)
        if c.area>a['g'].area*1.12 and c.geom_type=='Polygon': _cl6.append(c);a['g']=Polygon(c.exterior);_n6['tracks to one court']+=1
_ct6=STRtree(_cl6);_o=[]
for l in LN:
    if l['k'] in _FK6 and l['l'].wkb not in _OLD313 and _cl6:
        c=[_cl6[int(k)].buffer(-.35) for k in _ct6.query(l['l'],predicate='intersects')]
        if c and l['l'].intersection(unary_union(c)).length>.2: _o+=[{**l,'l':u} for u in _ll6(l['l'].difference(unary_union(c))) if u.length>.6];_n6['fence off a court']+=1;continue
    _o.append(l)
LN[:]=_o
# 2. shut-in cars and doors
_hd=[(g,1) for v in S['m'].values() for g in v]+[(g,0) for g in S['w']];_hT=STRtree([g for g,_ in _hd]);_B6=[b['g'] for b in BL];_bT=STRtree(_B6);_paA=[a['g'] for a in AR if a['k'] in('parking','asphalt','stall_k','stall_s','quay','pier')];_paT=STRtree(_paA)
def _solve(kind,ix,x,y):
    q=Point(x,y)
    if q.intersects(_isl6) or q.distance(Point(8300,2500))<650: return 'left alone'
    if kind=='C':
        if len(_paT.query(q,'dwithin',distance=1)): return 'car park'
        a=PT[ix][3];w=3.;dirs=[(a+k*math.pi/2,0 if k%2==0 else 4) for k in range(4)];mx=22
    else: a=BL[ix]['door'][2] if len(BL[ix]['door'])>2 else (BL[ix].get('dr') or (0,))[0];w=1.2;dirs=[(a+k*math.pi/8,abs(k)*.9) for k in range(-7,9)];mx=30
    lf=[int(k) for k in _fT.query(q.buffer(mx),predicate='intersects') if int(k) not in _gone];own=ix if kind=='D' else None;near=[_B6[int(k)] for k in _bT.query(q.buffer(mx),predicate='intersects')]
    nb=unary_union(near) if near else Polygon();hs=unary_union([_hd[int(k)][0] for k in _hT.query(q.buffer(mx),predicate='intersects')])
    best=None
    for t,pen in dirs:
        d=(math.cos(t),math.sin(t));s0=(x+d[0]*(.45 if kind=='D' else 0),y+d[1]*(.45 if kind=='D' else 0));r=LineString([s0,(x+d[0]*mx,y+d[1]*mx)]);z=r.intersection(hs)
        if z.is_empty: continue
        L=Point(s0).distance(z)
        e=(s0[0]+d[0]*(L+.3),s0[1]+d[1]*(L+.3));c=LineString([s0,e]);st=c.buffer(w/2,cap_style=2)
        if st.intersection(nb).area>(.25 if kind=='C' else .12): continue
        sc=L+pen
        if best is None or sc<best[0]: best=(sc,t,L,c,st)
    if best is None: return 'no way found'
    _,t,L,c,st=best;d=(math.cos(t),math.sin(t));cr=[k for k in lf if LN[k]['l'].intersects(st)]
    if kind=='C' and abs(math.sin(t-PT[ix][3]))>.5:       # the car turns to face its gate
        n=_af.rotate(box(x-2.3,y-.95,x+2.3,y+.95),t,origin=(x,y),use_radians=True);sh=0
        while (n.intersects(nb) or n.intersects(hs)) and sh<4:
            sh+=.25;s_=next((s_ for s_ in(1,-1) if not _af.translate(n,d[0]*.25*s_,d[1]*.25*s_).intersection(nb.union(hs)).area>n.intersection(nb.union(hs)).area),None)
            if s_ is None: break
            n=_af.translate(n,d[0]*.25*s_,d[1]*.25*s_)
        if n.intersects(nb.buffer(-.05)) or n.intersection(hs).area>.1: return 'no room to turn'
        p=PT[ix];X,Y=n.centroid.x,n.centroid.y;PT[ix]=(p[0],X,Y,t,*p[4:]);x,y=X,Y;_n6['car turned']+=1
        c=LineString([(x,y),c.coords[-1]]);st=c.buffer(w/2,cap_style=2);cr=[k for k in lf if LN[k]['l'].intersects(st)]
    gw=3.5 if kind=='C' else 1.3;g=None
    # the gate stands in the fence that is nearest to the street
    X=[]
    for k in cr:
        z=c.intersection(LN[k]['l'])
        if not z.is_empty: X.append((c.project(z.centroid),k))
    if X:
        _,k=max(X);u=LN[k]['l'];pj=u.project(c.intersection(u).centroid if c.intersection(u).geom_type!='Point' else c.intersection(u));p=u.interpolate(pj);sg=min((LineString([u.coords[i],u.coords[i+1]]) for i in range(len(u.coords)-1)),key=lambda s:s.distance(p));o=math.atan2(sg.coords[1][1]-sg.coords[0][1],sg.coords[1][0]-sg.coords[0][0])
        off=abs(math.sin(o-t));ln=min(gw,max(sg.length,2.7 if kind=='C' else 1.2));pr=sg.project(p);pr=min(max(pr,ln/2),max(sg.length-ln/2,ln/2)) if sg.length>ln else sg.length/2
        if off<.6: o=t+math.pi/2;P=p
        else: P=sg.interpolate(pr)
        g=(P,o,ln,LN[k]['k'])
    cut=st.buffer(.1,join_style=2)
    if g:
        P,o,ln,fk=g;cut=cut.union(_af.rotate(box(P.x-ln/2,P.y-.7,P.x+ln/2,P.y+.7),o,origin=(P.x,P.y),use_radians=True))
    for k in lf:
        if LN[k]['l'].intersects(cut): _gone.add(k);_addL.extend({**LN[k],'l':v} for v in _ll6(LN[k]['l'].difference(cut)) if v.length>.5)
    if g:
        out=P if False else P
        if kind=='C':
            PT.append((_GT.get(fk,'cgate_w1'),P.x,P.y,o if math.cos(o-t+math.pi/2)>0 else o+math.pi,ln/3.5))
        else: PT.append(('bgate',P.x,P.y,o,1))
    _hc=unary_union([hs,nb,*[a_['g'] for a_ in AR if a_['k'][:2]=='dv' and a_['g'].distance(q)<8]])
    back=LineString([(x-d[0]*2.6*(kind=='C'),y-d[1]*2.6*(kind=='C')),c.coords[-1]]).buffer((3.3 if kind=='C' else 1.25)/2,cap_style=2).difference(_hc);v=_pp6(back,.8)
    if v: AR.append(dict(k='dvs' if kind=='C' else 'pkwalk',g=max(v,key=lambda u:u.area),a=t,pri=3.31 if kind=='C' else 2.3))
    if kind=='C':                                   # small gates that open into the same strip are not needed
        for i,p in enumerate(PT):
            if p[0]=='bgate' and st.buffer(1.3).contains(Point(p[1],p[2])): PT[i]=('__',*p[1:]);_n6['small gate into the wide one']+=1
    if kind=='C': _op6.append((x,y,t,st))
    return 'opened'
_op6=[]
import json
_was=json.load(open('/tmp/bt/was316.json'))   # shut in before the yards were made: car parks, sheds, halls
_wk={(k,round(x),round(y)) for k,_,x,y in _was}
for _r in range(2):
    _T=_rc.reach(W);_gone=set();_addL=[];_fT=STRtree([l['l'] if l['k'] in _FK6 else Point(-9e4,-9e4) for l in LN]);print('shut in',Counter(t[0] for t in _T))
    if not _r: _first=[t for t in _T]
    for k,ix,x,y in _T:
        if any((k,round(x)+i,round(y)+j) in _wk for i in(-1,0,1) for j in(-1,0,1)): _n6[k+' was so before']+=1;continue
        r=_solve(k,ix,x,y);_n6[k+' '+r]+=1
        if r!='opened': print(k,r,round(x),round(y))
    LN[:]=[l for k,l in enumerate(LN) if k not in _gone]+_addL;PT[:]=[p for p in PT if p[0]!='__']
# one gate for car and people: the door is reached over the court, the small gate beside it is closed
_dr=[(Point(b['door'][:2]),i) for i,b in enumerate(BL) if b.get('door')];_dT=STRtree([d for d,_ in _dr]);_fT=STRtree([l['l'] if l['k'] in _FK6 else Point(-9e4,-9e4) for l in LN]);_bg=[k for k,p in enumerate(PT) if p[0]=='bgate'];_gT=STRtree([Point(PT[k][1:3]) for k in _bg]);_wt6=STRtree([a['g'] for a in AR]);_dead=set();_ad=set()
for x,y,t,st in _op6:
    q=Point(x,y);c=sorted((d.distance(st),i,d) for d,i in (_dr[int(k)] for k in _dT.query(q,'dwithin',distance=14)))
    if not c or c[0][0]>10: _n6['one gate: no door near']+=1;continue
    _,i,d=c[0];g=[_bg[int(k)] for k in _gT.query(d,'dwithin',distance=9) if _bg[int(k)] not in _dead];g=[k for k in g if min(_dr[int(j)][0].distance(Point(PT[k][1:3])) for j in _dT.query(Point(PT[k][1:3]),'dwithin',distance=9.1))==d.distance(Point(PT[k][1:3]))]
    if not g: _n6['one gate already']+=1;continue
    k=min(g,key=lambda k:d.distance(Point(PT[k][1:3])));gp=Point(PT[k][1:3]);h=d.distance(gp) or 1;f=(gp.x-d.x)/h,(gp.y-d.y)/h;a=Point(d.x+f[0]*.8,d.y+f[1]*.8);u=LineString([a,nearest_points(st.buffer(-.4),a)[0]]);lk=u.buffer(.6,cap_style=3)
    if h<1.3 or u.length>12 or any(lk.intersection(_B6[int(j)]).area>(.35 if int(j)==i else .05) for j in _bT.query(lk,predicate='intersects')) or any(LN[int(j)]['l'].intersects(u) for j in _fT.query(u,predicate='intersects')): _n6['one gate: no way over the court']+=1;continue
    w_=[int(j) for j in _wt6.query(gp,'dwithin',distance=.6) if AR[int(j)]['k']=='pkwalk' and AR[int(j)]['g'].distance(d)<1.6 and AR[int(j)]['g'].area<14]
    nf=[LN[int(j)] for j in _fT.query(gp,'dwithin',distance=1.6)]
    if not nf: _n6['one gate: no fence']+=1;continue
    ends=sorted({(round(e[0],3),round(e[1],3)) for l in nf for e in(l['l'].coords[0],l['l'].coords[-1])},key=lambda e:math.dist(e,(gp.x,gp.y)))[:2]
    if len(ends)<2 or math.dist(*ends)>3.2: _n6['one gate: gap unclear']+=1;continue
    _dead.add(k);_ad.update(w_);LN.append({**nf[0],'l':LineString(ends)});v=_pp6(unary_union([lk,Point(a).buffer(.62,cap_style=3)]).difference(_B6[i]).difference(unary_union([st])),.3)
    if v: AR.append(dict(k='dvs',g=max(v,key=lambda u:u.area),a=t,pri=3.3))
    _n6['one gate for car and people']+=1
PT[:]=[p for k,p in enumerate(PT) if k not in _dead];AR[:]=[a for k,a in enumerate(AR) if k not in _ad]
print('after one gate',Counter(t[0] for t in _rc.reach(W)))
# 3. things that must not lie on a new court
_na=[a for a in AR if a.get('pri')==3.31];_nt=STRtree([a['g'] for a in _na]);_sm={'greens','flowerbed','blooms','pottedtree','bench','table','tableset','cloth','barrel','crate','stone','round','bush','basket','barrow','shells','sakura','palm','pine','birch','redmaple','orange_t'}
_k6=[]
for p in PT:
    q=Point(p[1],p[2])
    if p[0] in _sm and not q.intersects(_isl6) and any(_na[int(k)]['g'].buffer(-.1).contains(q) for k in _nt.query(q,predicate='within')): _n6['thing off a court '+p[0]]+=1;continue
    _k6.append(p)
PT[:]=_k6
for i,p in enumerate(PT):
    if p[0]=='sakura' and math.dist(p[1:3],(14011,3189))<2.5: print('cherry',p);PT[i]=(p[0],p[1]+4,p[2]-4,*p[3:])
# 4. by hand: a drive that ended at a wall, a home with no gate, cars in gardens no drive can reach
def _open6(x,y,w,kind):
    q=Point(x,y);c=[(l['l'].distance(q),k) for k,l in enumerate(LN) if l['k'] in _FK6 and l['l'].distance(q)<3]
    _,k=min(c);u=LN[k]['l'];p=u.interpolate(u.project(q));sg=min((LineString([a,b]) for a,b in zip(u.coords,u.coords[1:])),key=lambda s:s.distance(p));o=math.atan2(sg.coords[1][1]-sg.coords[0][1],sg.coords[1][0]-sg.coords[0][0]);h=_af.rotate(box(p.x-w/2,p.y-.9,p.x+w/2,p.y+.9),o,origin=p,use_radians=True)
    LN[:]=[m for l in LN for m in ([l] if l['k'] not in _FK6 or not l['l'].intersects(h) else [{**l,'l':v} for v in _ll6(l['l'].difference(h)) if v.length>.4])]
    PT.append((kind,p.x,p.y,o,w/3.5 if kind[0]=='c' else 1));_n6['gate by hand']+=1;return p
_bn=unary_union([_B6[int(k)] for k in _bT.query(box(25470,11980,25510,12030),predicate='intersects')]);p=_open6(25497,11996,3.5,'cgate_i1');g=_pp6(LineString([(25494.2,12010.6),(p.x,p.y-.3)]).buffer(1.6,cap_style=2).difference(_bn),1);AR.append(dict(k='dvs',g=max(g,key=lambda u:u.area),a=-1.4,pri=3.31))
p=_open6(7912.4,7171.6,1.3,'bgate');g=LineString([(7908.8,7189.6),(7913.2,7189.4),(p.x,p.y-.2)]).buffer(.55,cap_style=2,join_style=2);AR.append(dict(k='pkwalk',g=g.difference(unary_union([_B6[int(k)] for k in _bT.query(g,predicate='intersects')]+[Point(0,0).buffer(.1)])),a=0,pri=2.3))
_dl=[(5102,7488),(6744,11399),(25512,11094),(14259,7675),(14297,7746),(14029,7914),(6630,15091),(5098,7475)]
for x,y in _dl:
    c=[(math.dist(p[1:3],(x,y)),k) for k,p in enumerate(PT) if p[0][:3]=='car' or p[0][:4] in('auto','vehi')]
    d,k=min(c) if c else (99,0);print('car taken out',(x,y),d<1.5 and PT[k][0])
    if d<1.5: PT.pop(k)
# 5. no fence stands on a drive; the turning circle of 贝壳岛 is asphalt all over
_dv=[a['g'].buffer(0) for a in AR if a['k'][:2]=='dv' and not a['g'].intersects(_isl6)];_u=unary_union([g.buffer(.45,join_style=2) for g in _dv]).buffer(-.7,join_style=2);_dv=_pp6(_u,.5);_vT=STRtree(_dv);_o=[]
for l in LN:
    if l['k'] in _FK6 and l['l'].wkb not in _OLD313:
        c=[_dv[int(k)] for k in _vT.query(l['l'],predicate='intersects')]
        if c and l['l'].intersection(unary_union(c)).length>.15:
            r=_ll6(l['l'].difference(unary_union(c)));_o+=[{**l,'l':u} for u in r if u.length>1];_n6['fence off a drive']+=1;_n6['metres of it']+=round(l['l'].intersection(unary_union(c)).length);continue
    _o.append(l)
LN[:]=_o
_q=Point(6000,15873)
_k={i for i,g in enumerate(S['m'][1]) if g.area<60 and g.distance(_q)<9};_g=[S['m'][1][i] for i in _k];S['m'][1][:]=[g for i,g in enumerate(S['m'][1]) if i not in _k];_i=min(range(len(S['m'][3])),key=lambda i:S['m'][3][i].distance(_q));_m=unary_union([S['m'][3][_i].buffer(.06,join_style=2)]+[g.buffer(.06,join_style=2) for g in _g]).buffer(-.06,join_style=2);print('turning circle',[round(g.area) for g in _g],_m.geom_type);S['m'][3][_i]=_m if _m.geom_type=='Polygon' else max(_m.geoms,key=lambda g:g.area)
_in=S['m'][3][_i].buffer(-.45).intersection(box(5985,15860,6012,15886))
for _n in('ed','fl'): S[_n]=[v for g in S[_n] for v in([g] if not hasattr(g,'intersects') or not g.intersects(_in) else [u for u in _ll6(g.difference(_in)) if u.length>.8])]
PT[:]=[p for p in PT if not(p[0]=='cloudtree' and math.dist(p[1:3],(14010.7,3188.6))<1)]
_bx=box(15053,9600.6,15057,9604.6);AR[:]=[a for a in AR if not(a['k']=='court_d' and _bx.contains(a['g']))]
LN[:]=[m for l in LN for m in([l] if l['k']!='mudwall' or not l['l'].intersects(_bx) else [{**l,'l':v} for v in _ll6(l['l'].difference(_bx)) if v.length>1])]
print('316',dict(_n6))
