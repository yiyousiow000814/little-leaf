# a town drawn square to the sheet and then turned about its centre (exec'd in nihon.py): between _turn0 and _turn1 land, water, slope and reservations are seen in the town's own frame
import wl as _wl
_TS={}
def _turn0(P,deg):
    G=globals();o=(P.x,P.y);z=Point(P.x,P.y).buffer(1700);iv=lambda g:affinity.rotate(g,-deg,origin=o);c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    fw=lambda x,y:(P.x+(x-P.x)*c-(y-P.y)*s,P.y+(x-P.x)*s+(y-P.y)*c)
    _TS.clear();_TS.update(deg=deg,fw=fw,old={k:(getattr(_wl,k),G.get(k)) for k in('LAND','LP','WP','slp','hz')},occ=OCC.g,res=list(RES),n={k:len(v) for k,v in dict(roads=roads,rails=rails,blds=blds,areas=areas,pts=pts,lines=lines,pois=pois,labels=labels).items()},stj=set(STJ))
    L=iv(LAND.intersection(z));new=dict(LAND=L if hasattr(L,'geoms') else MultiPolygon([L]),LP=prep(L.buffer(-6)),WP=prep(iv(WATER.intersection(z))),slp=lambda x,y,f=_wl.slp:f(*fw(x,y)),hz=lambda x,y,f=_wl.hz:f(*fw(x,y)))
    for k,v in new.items(): setattr(_wl,k,v);G[k]=v
    OCC.g={};RES[:]=[iv(g) for g in RES if g.intersects(z)]
def _turn1(P):
    G=globals();deg,fw,n=_TS['deg'],_TS['fw'],_TS['n'];a=math.radians(deg);ro=lambda g:affinity.rotate(g,deg,origin=(P.x,P.y));k0=len([1 for g in _TS['res'] if g.intersects(Point(P.x,P.y).buffer(1700))])
    for r in roads[n['roads']:]: r['l']=ro(r['l'])
    for r in rails[n['rails']:]: r['l']=ro(r['l'])
    for l in lines[n['lines']:]: l['l']=ro(l['l'])
    for b in blds[n['blds']:]:
        b['parts']=[(*fw(p[0],p[1]),p[2],p[3],p[4]+a,*p[5:]) for p in b['parts']];b['g']=ro(b['g'])
        if b.get('door'): b['door']=fw(*b['door'])
    for q in areas[n['areas']:]:
        q['g']=ro(q['g'])
        if q.get('a') is not None: q['a']+=a
        if q.get('cl') is not None: q['cl']=ro(q['cl'])
    pts[n['pts']:]=[(p[0],*fw(p[1],p[2]),p[3]+a,*p[4:]) for p in pts[n['pts']:]]
    for v in pois[n['pois']:]+labels[n['labels']:]: v['x'],v['y']=fw(v['x'],v['y'])
    P.gates={k:fw(*v) for k,v in P.gates.items()}
    if getattr(P,'st',None): P.st=(*fw(*P.st[:2]),P.st[2]+a)
    if getattr(P,'ferry',None): P.ferry=fw(*P.ferry)
    if getattr(P,'sq',None): P.sq=fw(*P.sq);P.sqa+=a
    P.hull=ro(P.hull);P.turn=a
    for k in STJ:
        if k not in _TS['stj']: v=STJ[k];STJ[k]=(*fw(*v[:2]),v[2]+a)
    ng={id(g):ro(g) for v in OCC.g.values() for g in v};OCC.g=_TS['occ'];[OCC.add(g) for g in ng.values()];RES[:]=_TS['res']+[ro(g) for g in RES[k0:]]
    for k,(w,g) in _TS['old'].items(): setattr(_wl,k,w);G[k]=g
