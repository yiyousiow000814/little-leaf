# 旧城区, houses of different size and height (user, 2026-12-28 16:12, card: 可以,放进地图): 577 houses with another number of storeys or a lower wing into the yard, 71 times two or three neighbours under one roof
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m1=Counter();_P1=json.load(open('/tmp/h/plan_旧城区_大小高低.json'));_S1=W['surf']
_pt1=lambda p:(p['x'],p['y'],p['w'],p['d'],p.get('angle',0),p.get('roof','gable'),p.get('color','#9e6a55'))
_rc1=lambda p:affinity.rotate(box(p[0]-p[2]/2,p[1]-p[3]/2,p[0]+p[2]/2,p[1]+p[3]/2),p[4],origin=(p[0],p[1]),use_radians=True)
_bt1=STRtree([b['g'] for b in BL]);_ch={}
for h in _P1['改房子']:
    i=int(h['旧编号']);b=BL[i];assert b['k']=='stone',i
    if h.get('层数'): b['h']=h['层数'];_m1['storeys']+=1
    if h.get('块'):
        o=b['parts'];n=[_pt1(p) for p in h['块']];assert len(n)==len(o)+1 and all(math.dist(p[:2],q[:2])<.12 for p,q in zip(n,o)),(i,len(n),len(o))
        w=n[-1];b['parts']=[*o,w];z=_rc1(w).difference(b['g']);b['g']=unary_union([b['g'],_rc1(w)]).buffer(.01).buffer(-.01);b['low']=[[w[0],w[1],2 if b['h']>2 else 1]];_ch[i]=z;_m1['wing']+=1
for h in _P1['合成一栋']:
    I=[int(i) for i in h['旧编号']];G=_pt1(h['大块']);gg=_rc1(G);ax=LineString([(G[0]-math.cos(G[4])*G[2]/2,G[1]-math.sin(G[4])*G[2]/2),(G[0]+math.cos(G[4])*G[2]/2,G[1]+math.sin(G[4])*G[2]/2)]);T=[]
    for i in I:                                       # every household keeps its number, its door and its stretch of the one roof
        b=BL[i];m=max(range(len(b['parts'])),key=lambda k:_rc1(b['parts'][k]).intersection(gg).area);T.append((ax.project(Point(b['parts'][m][:2])),i,m))
    T.sort();cuts=[0]+[None]*(len(T)-1)+[G[2]]
    for k in range(1,len(T)):                         # party walls half way between the doors' own old walls
        a,b=T[k-1],T[k];pa,pb=BL[a[1]]['parts'][a[2]],BL[b[1]]['parts'][b[2]];ha=max(abs(math.cos(pa[4]-G[4]))*pa[2]+abs(math.sin(pa[4]-G[4]))*pa[3],3);hb=max(abs(math.cos(pb[4]-G[4]))*pb[2]+abs(math.sin(pb[4]-G[4]))*pb[3],3);cuts[k]=a[0]+(b[0]-a[0])*ha/(ha+hb)
    for k,(t,i,m) in enumerate(T):
        b=BL[i];l0,l1=cuts[k],cuts[k+1];c=ax.interpolate((l0+l1)/2);assert l1-l0>2.5,(h['旧编号'],cuts)
        new=(c.x,c.y,l1-l0,G[3],G[4],G[5],G[6]);old=b['g'];R=[p for j,p in enumerate(b['parts']) if j!=m]
        b['parts']=[new,*R];b['g']=unary_union([_rc1(p) for p in b['parts']]).buffer(.01).buffer(-.01);b['h']=h['层数'];_ch[i]=b['g'].difference(old);_m1['household in a big house']+=1
        d=Point(b['door'][:2]);e=min((LineString(x) for x in zip(gg.exterior.coords,gg.exterior.coords[1:])),key=lambda x:x.distance(d))
        if e.distance(d)>1.2: _m1['door far from the wall']+=1;print('  door',i,round(e.distance(d),2))
        elif not _rc1(new).buffer(.4).contains(d): _m1['door outside its stretch']+=1;print('  door outside',i,round(_rc1(new).distance(d),2))
        else: q=e.interpolate(e.project(d));b['door']=(q.x,q.y,*b['door'][2:])
        b['one']=I[0]
    for p in h.get('往后加长',[]):
        w=_pt1(p);g=_rc1(w);i=max(I,key=lambda i:BL[i]['g'].buffer(.3).intersection(g).area);b=BL[i];_ch[i]=_ch[i].union(g.difference(b['g']));b['parts'].append(w);b['g']=unary_union([b['g'],g]).buffer(.01).buffer(-.01);b['low']=[*b.get('low',[]),[w[0],w[1],2 if b['h']>2 else 1]];_m1['wing of a big house']+=1
    _m1['big house']+=1
for i in _ch:
    if BL[i]['g'].geom_type!='Polygon': print('  in pieces',i,BL[i]['g'].geom_type,[round(u.area,1) for u in BL[i]['g'].geoms]);_m1['IN PIECES']+=1
# ---- the ground, the fences and the small things behind
_nz=[g for g in _ch.values() if not g.is_empty];_N1=unary_union(_nz);_nt=STRtree([b['g'] for b in BL])
for i,z in _ch.items():
    for j in _nt.query(z,'intersects'):
        if j!=i and BL[j]['g'].intersection(z).area>.25 and not(BL[j].get('one') is not None and BL[j].get('one')==BL[i].get('one')): _m1['ON A HOUSE']+=1;print('  on a house',i,int(j),BL[j].get('n'),round(BL[j]['g'].intersection(z).area,2))
_ht=STRtree(_hl:=[g for v in [*_S1['m'].values(),_S1['w']] for g in v])
for i,z in _ch.items():
    a=sum(_hl[j].intersection(z).area for j in _ht.query(z,'intersects'))
    if a>.3: _m1['on a road or pavement']+=1;print('  on a road',i,round(a,2),[round(v) for v in z.centroid.coords[0]])
_zt=STRtree(_nz);_pr=[];_o=[]
for a in AR:
    if a['k'] in('court','court_d','garden','jgarden','lawn','vegbed','yard','walk','pkwalk','dvc','dvf','dvd','plaza') and len(_zt.query(a['g'],'intersects')):
        zz=unary_union([_nz[j] for j in _zt.query(a['g'],'intersects')]);c=a['g'].intersection(zz).area
        if c>.05:
            if a['k'][:2]=='dv' and c>.4: _m1['ON A DRIVE']+=1;print('  on a drive',[round(v) for v in zz.centroid.coords[0]],round(c,1))
            _o+=[{**a,'g':u} for u in getattr(a['g'].difference(zz),'geoms',[a['g'].difference(zz)]) if u.geom_type=='Polygon' and u.area>.4];_m1['yard cut']+=1;continue
    _o.append(a)
AR[:]=_o;_o=[]
for l in LN:
    if l['k'] in('fence','lowwall','hedge','mudwall','whitewall') and len(_zt.query(l['l'],'intersects')):
        d=l['l'].difference(unary_union([_nz[j] for j in _zt.query(l['l'],'intersects')]).buffer(.05));P=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.4];_m1['fence m gone']+=round(l['l'].length-sum(u.length for u in P),1);_o+=[{**l,'l':u} for u in P]
    else: _o.append(l)
LN[:]=_o
_fx={'gdoor','roofsun','roofgear','watertank','chimney','dropk','dropw','tactile','grate','lid'};_k=[];_c1={}
for p in PT:
    q=Point(p[1],p[2])
    if p[0] in _fx or str(p[0]).startswith(('aw','neon','sr_','sp_','sc_')) or not len(_zt.query(q,'dwithin',distance=.25)): _k.append(p);continue
    if p[0] in('round','redmaple','ginkgo','pine','orange_t'): print('  TREE',p);_m1['TREE']+=1
    ok=None
    for r in range(1,16):
        for e in range(12):
            u=Point(p[1]+math.cos(e*.5236)*r*.3,p[2]+math.sin(e*.5236)*r*.3)
            if not len(_nt.query(u,'dwithin',distance=.55)) and not len(_ht.query(u,'dwithin',distance=.3)): ok=u;break
        if ok: break
    if ok: _k.append((p[0],round(ok.x,2),round(ok.y,2),*p[3:]));_m1['thing moved']+=1
    else: _m1['no room: '+p[0]]+=1
PT[:]=_k
print('351',dict(_m1))
