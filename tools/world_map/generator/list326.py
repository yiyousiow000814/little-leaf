# small faults after 1798389883: stone sills and a path bridge in 枫溪公园, 风铃广场 path, gates of three yards, washing lines at their true size, two uneven kerbs, a border of paving
import json,math,shapely
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
from shapely import affinity as _af
_n6=Counter();_FK6={'fence','hedge','lowwall','whitewall','mudwall','wall2'};_D=lambda p,x,y:math.dist(p[1:3],(x,y))
_pl6=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a];_li6=lambda g,a=.3:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>a]
def _pt6(k,x,y,r=1.):
    c=[(_D(p,x,y),i) for i,p in enumerate(PT) if p[0]==k and abs(p[1]-x)<r and abs(p[2]-y)<r];assert c,(k,x,y);return min(c)[1]
def _cut6(z):                                            # opens every fence inside z
    o=[]
    for l in LN: o+=[l] if l['k'] not in _FK6 or not l['l'].intersects(z) else [{**l,'l':u} for u in _li6(l['l'].difference(z),.15)]
    LN[:]=o
# 1. 枫溪
for a in json.load(open('/tmp/h/steps326.json'))['石坎']: LN.append(dict(k='lowwall',l=LineString(a)));_n6['stone sill']+=1
_r=min((r for r in RD if r['c']=='track'),key=lambda r:r['l'].distance(Point(25196.9,6421.6)));_s=_r['l'].project(Point(25196.9,6421.6));_r['br']=[substring(_r['l'],_s-3.2,_s+3.2)];_r['bt']=[2]
AR[:]=[a for a in AR if not(a['k']=='deck' and a['g'].distance(Point(25196.9,6421.6))<.5 and a['g'].area<16) and not(a['k']=='pkwalk' and a['g'].area<8 and a['g'].distance(Point(24904,6184.5))<2)]
# 2. 风铃广场: the brick entrance ends where the path begins, grass between the path and No. 14, flowers beside the path
_pw=next(a for a in AR if a['k']=='shellway');_y14=next(a for a in AR if a.get('t')=='贝壳岛 14 号的院子')
_pw['g']=_pw['g'].union(_pw['g'].intersection(box(5876,15923,5888,15935)).buffer(2.2,quad_segs=24).buffer(-2.2,quad_segs=24)).buffer(.02).buffer(-.02);_g=_pw['g'].difference(_y14['g'].buffer(.7));_pw['g']=max(_pl6(_g.buffer(-.3).buffer(.6).buffer(-.3).intersection(_pw['g'])),key=lambda g:g.area)
for i,g in enumerate(S['f']):
    if g.distance(Point(5880,15928.5))<1 and g.area<60 and g.intersects(_pw['g']): S['f'][i]=max(_pl6(g.difference(_pw['g'])),key=lambda u:u.area);_n6['brick entrance']+=1
_gr=next(a for a in AR if a.get('t')=='风铃广场')['g'];_o=[]
for p in PT:
    if p[0]=='blooms' and _gr.contains(Point(p[1:3])):
        q=Point(p[1:3]);d=_pw['g'].distance(q);R=1.75*p[4]+.12
        if d<R:
            e=_pw['g'].exterior;c=e.interpolate(e.project(q));u=((p[1]-c.x)/(c.distance(q) or 1),(p[2]-c.y)/(c.distance(q) or 1));p=(p[0],c.x+u[0]*R,c.y+u[1]*R,*p[3:]);_n6['flowers off the path']+=1
            if _pw['g'].distance(Point(p[1:3]))<R-.2 or not _gr.buffer(-.5).contains(Point(p[1:3])): continue
    _o.append(p)
PT[:]=_o
# 3. three yards get their gate to the road back
i=_pt6('dropk',10146.1,8709.8);PT[i]=(PT[i][0],10146.5,8708.9,*PT[i][3:])
for x,y,a,k,car,ca in((8495.6,7658.05,0,'cgate_g1',(8495.5,7661.3),math.pi/2),(8695.45,6399.4,1.67,'cgate_g1',(8692.4,6399.2),.1),(10145.37,8708.75,1.72,'cgate_w1',(10142.3,8708.3),.142)):
    z=_af.rotate(box(x-1.8,y-.9,x+1.8,y+.9),a,origin=(x,y),use_radians=True);_cut6(z);PT.append((k,x,y,a,1.));PT.append(('car_w' if k!='cgate_w1' else 'car_b',*car,ca,1));_n6['gate to the road']+=1
    c=_af.rotate(box(car[0]-2.3,car[1]-1,car[0]+2.3,car[1]+1),ca,origin=car,use_radians=True);PT[:]=[p for p in PT if not(p[0] in('blooms','potrow','flowerbed','mops','pottedtree') and c.buffer(.3).contains(Point(p[1:3])))]
# 4. washing lines at the size they are drawn
_fl=[l for l in LN if l['k'] in _FK6];_fT=STRtree([l['l'] for l in _fl]);_bT=STRtree([b['g'] for b in BL]);_yd=[a['g'] for a in AR if a['k'] in('garden','court','court_d','jgarden','yard')];_yT=STRtree(_yd);_SZ={'cloth':(11.,2.7),'cloth_w':(9.8,2.4)};_o=[]
_obP=[Point(p[1:3]) for p in PT if p[0] in('pottedtree','bench','bstep','palm','well','firepit','swing','flowerbed') or p[0][:4]=='tree'];_obT=STRtree(_obP)
def _q6(k,x,y,a,s): w,d=_SZ[k];return _af.rotate(box(x-w*s/2,y-d*s/2+.3*s,x+w*s/2,y+d*s/2+.3*s),a,origin=(x,y),use_radians=True)
def _hit6(q): return len(_fT.query(q.buffer(.12),predicate='intersects'))>0 or any(BL[int(i)]['g'].intersection(q).area>.05 for i in _bT.query(q,predicate='intersects'))
for p in PT:
    if p[0] not in _SZ or not _hit6(_q6(*p[:5])): _o.append(p);continue
    c=Point(p[1:3]);Y=min((_yd[int(i)] for i in _yT.query(c,predicate='within')),key=lambda g:g.area,default=None);ok=None
    for s in sorted({p[4],min(p[4],.7),min(p[4],.55),.42},reverse=True):
        if s>p[4]: continue
        for r in(0,.5,1,1.5,2,2.7,3.5):
            for t in(0,math.pi/2):
                for j in range(12 if r else 1):
                    x,y=p[1]+r*math.cos(j*math.pi/6),p[2]+r*math.sin(j*math.pi/6);q=_q6(p[0],x,y,p[3]+t,s)
                    if (Y is None or Y.contains(q)) and not _hit6(q) and not any(q.contains(_obP[int(i)]) for i in _obT.query(q)): ok=(p[0],x,y,p[3]+t,s,*p[5:]);break
                if ok: break
            if ok: break
        if ok: break
    if ok: _o.append(ok);_n6['washing line '+('moved' if ok[4]==p[4] else 'shorter')]+=1
    else: _n6['washing line without room']+=1
PT[:]=_o
# 5. single things
i=_pt6('swing',21325.3,7992.6);PT[i]=(PT[i][0],21324.1,7992.9,*PT[i][3:]);PT.pop(_pt6('bench',21323.8,7991.1))
i=_pt6('watertank',14216.6,3180.6);PT[i]=(PT[i][0],14219.0,3174.3,*PT[i][3:])
for i,p in enumerate(PT):
    if p[0] in('cbay','coach_o','coach_b') and abs(p[1]-25438.1)<.2 and 9755<p[2]<9769: PT[i]=(p[0],p[1]-1.4,*p[2:]);_n6['coach bays']+=1
i=_pt6('car_y',8670.0,6524.6);PT[i]=(PT[i][0],8671.7,6525.3,*PT[i][3:])
_cut6(box(8592.2,7773.2,8593.4,7777.1))
_cut6(box(25400.2,10406.2,25400.8,10407.6));PT.append(('bgate',25400.5,10406.9,math.pi/2,.8));PT[:]=[p for p in PT if not(p[0]=='cartons' and _D(p,25393.4,10406.9)<.4)]
_b=next(b for b in BL if b.get('n')=='船机修理行');print('326 repair shop',_b.get('door'),_b.get('dr'));_b['door']=None
# 6. two uneven kerbs
def _even6(cx,cy,r,d):
    Z=Point(cx,cy).buffer(r);near=[(k,i) for k,v in S['m'].items() for i,g in enumerate(v) if g.intersects(Z)];N=unary_union([S['m'][k][i].buffer(.03) for k,i in near]).intersection(Z.buffer(6)).buffer(-.03)
    M=N.buffer(d,quad_segs=16).buffer(-2*d,quad_segs=16).buffer(d,quad_segs=16);z=Z;add=unary_union(_pl6(M.difference(N).intersection(z),.004)+[Polygon()]);rem=unary_union(_pl6(N.difference(M).intersection(z),.004)+[Polygon()])
    k,i=max(near,key=lambda t:S['m'][t[0]][t[1]].intersection(Z).area)
    if not rem.is_empty:
        for v in S['m'].values(): v[:]=[u for g in v for u in([g] if not g.intersects(rem) else _pl6(g.difference(rem.buffer(.003))))]
        w=min(range(len(S['w'])),key=lambda j:S['w'][j].distance(rem));S['w'][w]=max(_pl6(unary_union([S['w'][w].buffer(.02),rem.buffer(.02)]).buffer(-.02)),key=lambda g:g.area)
    if not add.is_empty:
        for q in('w','f'): S[q][:]=[u for g in S[q] for u in([g] if not g.intersects(add) else _pl6(g.difference(add)))]
        S['m'][k].append(add.buffer(.02)) if add.geom_type=='Polygon' else S['m'][k].extend(_pl6(add.buffer(.02),.01))
    for a in AR:
        if a['k']=='walk' and a['g'].intersects(Z):
            if not add.is_empty: a['g']=max(_pl6(a['g'].difference(add)),key=lambda g:g.area)
            if a['g'].distance(rem)<.1: a['g']=max(_pl6(unary_union([a['g'].buffer(.02),rem.buffer(.02)]).buffer(-.02)),key=lambda g:g.area)
    near2=unary_union([add,rem]).buffer(.25)
    if near2.is_empty: print('326 nothing uneven',cx,cy);return
    o=[]
    for l in S['ed']: o+=[l] if not l.intersects(near2) else _li6(l.difference(near2),.1)
    N2=unary_union([N,add]).difference(rem);b=N2.boundary.intersection(near2);b=linemerge(b) if b.geom_type=='MultiLineString' else b;S['ed'][:]=o+_li6(b,.15);_n6['kerb evened']+=1;print('326 kerb',cx,cy,'road +',round(add.area,2),'-',round(rem.area,2))
_R=Polygon([(11027.4,10337.62),(11030.9,10337.9),(11030.9,10338.9),(11027.4,10338.9)]);_Q=Polygon([(11027.4,10337.62),(11030.9,10337.9),(11030.9,10337),(11027.4,10336.95)])   # one straight kerb before 木桶巷 23
_A=_R.intersection(unary_union([g for q in('w','f') for g in S[q] if g.intersects(_R)]));_B=_Q.intersection(unary_union([g for v in S['m'].values() for g in v if g.intersects(_Q)]))
for v in S['m'].values(): v[:]=[u for g in v for u in([g] if not g.intersects(_Q) else _pl6(g.difference(_Q)))]
for q in('w','f'): S[q][:]=[u for g in S[q] for u in([g] if not g.intersects(_R) else _pl6(g.difference(_R)))]
S['m'][1].append(_R.difference(unary_union([b['g'] for b in BL if b['g'].distance(_R)<1])));_w=max(range(len(S['w'])),key=lambda j:S['w'][j].intersection(_Q).area);S['w'][_w]=max(_pl6(S['w'][_w].union(_B.buffer(.02))),key=lambda g:g.area)
for a in AR:
    if a['k']=='walk' and a['g'].intersects(_R): a['g']=max(_pl6(a['g'].difference(_R)),key=lambda g:g.area)
_z=box(11027.4,10337,11030.9,10338.6);S['ed'][:]=[u for l in S['ed'] for u in([l] if not l.intersects(_z) else _li6(l.difference(_z),.1))]+[LineString([(11027.4,10337.62),(11030.9,10337.9)])];_n6['kerb evened']+=1
_even6(6838.3,11540,2.5,.9)
# 7. 渡轮坡: the paving changes in one straight line behind the crossing's give-way marks
S['jz'].append((11041.,10342.,unary_union([g.intersection(box(11043.5,10334,11051.3,10352)) for v in S['m'].values() for g in v if g.distance(Point(11048,10342))<9]).buffer(.03)))
print('326',dict(_n6))
