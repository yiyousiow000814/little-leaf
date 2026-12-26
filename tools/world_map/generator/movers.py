# things that stand in the wrong place go to a right one: big ships that lay on land, a petrol station built on an irrigation channel. exec'd in joints.py before backyards.py
_mv=collections.Counter();_mlog=[]
def _rc(x,y,w,d,a): c,s=math.cos(a),math.sin(a);return Polygon([(x+u*w/2*c-v*d/2*s,y+u*w/2*s+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
_SZ={'reefer':(46,12),'cargoship':(66,15),'ferryboat':(40,11),'ferryboat_s':(24,7.5)}
_pq=[u for a in AR if a['k'] in('pier','quay','mole','deck','dam','riprap') and not a.get('shore') for u in poly(a['g'])];_pqt=STRtree(_pq);_shp=[_rc(p[1],p[2],*_SZ[p[0]],p[3]) for p in PT if p[0] in _SZ]
for i,p in enumerate(PT):
    if p[0] not in _SZ: continue
    w,d=_SZ[p[0]];me=_rc(p[1],p[2],w,d,p[3]);on=_landin(me).intersection(me).area/me.area
    if on<.12: continue
    best=None;C=Point(p[1],p[2])
    for j in _pqt.query(C,predicate='dwithin',distance=330):  # beside a pier or a quay that stands in the water, along its edge
        c=list(_pq[j].exterior.coords)
        for a,b in zip(c,c[1:]):
            L_=math.dist(a,b)
            if L_<12: continue
            t=math.atan2(b[1]-a[1],b[0]-a[0])
            for f in(.2,.35,.5,.65,.8):
                m=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
                for s in(1,-1):
                    q=(m[0]-math.sin(t)*s*(d/2+1.6),m[1]+math.cos(t)*s*(d/2+1.6));z=_rc(*q,w,d,t)
                    if not _landin(z.buffer(5)).intersection(z.buffer(2.5)).is_empty or len(_pqt.query(z.buffer(.6),predicate='intersects')) or any(z.distance(o)<5 for o in _shp if o.centroid.distance(me.centroid)>2) or len(_BT.query(z,predicate='intersects')): continue
                    v=C.distance(Point(q))+max(0,30-L_)*2
                    if best is None or v<best[0]: best=(v,q,t)
    if best and best[0]<300:
        PT[i]=(p[0],*best[1],best[2],*p[4:]);_shp.append(_rc(*best[1],w,d,best[2]));_mv['ship brought back to a pier']+=1;_mlog.append(('ship',round(p[1]),round(p[2]),*[round(v) for v in best[1]]))
    else: PT[i]=('lorry',p[1],p[2],p[3],1);_mv['ship in a yard becomes a cold lorry']+=1;_mlog.append(('lorry',round(p[1]),round(p[2])))
_wl9=[l['l'].buffer(3) for l in LN if l['k'] in('brook','stream','drain','canal','ditch')]+WG;_wl9t=STRtree(_wl9)
_RL8=STRtree([u for r in W['rails'] for u in [r['l'].difference(unary_union([b.buffer(3) for b in r['tn']])) if r.get('tn') else r['l']] if not u.is_empty])
def _relocate(name,pad_k=('asphalt',),far=1500):
    """a whole plot with all that stands on it, moved along the roads to the nearest place with room"""
    q=next((p for p in W['pois'] if p['n']==name),None)
    if not q: return
    P=Point(q['x'],q['y']);pad=min((a for a in AR if a['k'] in pad_k and a['g'].distance(P)<12),key=lambda a:a['g'].centroid.distance(P));G=pad['g'];Z=G.buffer(1.5);rs=[r for r in RD if r['c'] in('hw','main','street','rural') and not r.get('tn') and not r.get('br') and not r.get('hwy')];RT=STRtree([r['l'] for r in rs]);r0=min((o for o in RD if o['c'] in('hw','main','street','rural') and o['l'].length>60 and o['l'].distance(G)<60),key=lambda o:o['l'].distance(G));s=r0['l'].project(G.centroid);a0=dirat(r0['l'],s);p0=r0['l'].interpolate(s)
    side=math.copysign(1,-math.sin(a0)*(G.centroid.x-p0.x)+math.cos(a0)*(G.centroid.y-p0.y));gap=G.distance(r0['l'])-r0['w']/2;hard=[a['g'] for a in AR if a['k'] in SOLID+BADW+FIELD+('park','jgarden','garden','cemetery','green') and a is not pad and a['g'].area<400000];HT=STRtree(hard);best=None;pull=gap-5.5
    for i in RT.query(P,predicate='dwithin',distance=far):
        r=rs[i]
        if r['c']=='street': continue
        for k in range(20,int(r['l'].length)-20,14):
            p=r['l'].interpolate(k);dd=p.distance(P)
            if dd>far or dd<90 or best and dd+.0>best[0]: continue
            a=dirat(r['l'],k)
            for t in(a,a+math.pi):
                x=affinity.rotate(G,t-a0,origin=(p0.x,p0.y),use_radians=True);x=affinity.translate(x,p.x-p0.x+-math.sin(t)*side*((r['w']-r0['w'])/2-pull),p.y-p0.y+math.cos(t)*side*((r['w']-r0['w'])/2-pull));z=x.buffer(9)
                if len(_BT.query(z,predicate='intersects')) or len(HT.query(z,predicate='intersects')) or len(_wl9t.query(z,predicate='intersects')) or len(_RL8.query(z.buffer(16),predicate='intersects')) or not SEA.contains(z.buffer(15)) or sum(1 for j in RT.query(z.buffer(22),predicate='intersects'))>1 or any(o['l'].intersects(x) for o in RD if o['c']!='ghost' and o['l'].distance(p)<60 and o is not r): continue
                best=(dd,t,(p.x+-math.sin(t)*side*((r['w']-r0['w'])/2-pull),p.y+math.cos(t)*side*((r['w']-r0['w'])/2-pull)),r);
    if not best: print('no room for',name);return
    dd,t,(px,py),r=best;rot=t-a0;c,s_=math.cos(rot),math.sin(rot);f=lambda x,y:(px+(x-p0.x)*c-(y-p0.y)*s_,py+(x-p0.x)*s_+(y-p0.y)*c);F=lambda g:affinity.affine_transform(g,[c,-s_,s_,c,px-p0.x*c+p0.y*s_,py-p0.x*s_-p0.y*c])
    for a in AR:
        if a is pad or Z.contains(a['g']) and a['k'] not in FIELD: a['g']=F(a['g']);a.__setitem__('a',a.get('a',0)+rot) if 'a' in a else 0
    for b in BL:
        if Z.contains(b['g'].centroid): b['g']=F(b['g']);b['parts']=[(*f(*u[:2]),u[2],u[3],u[4]+rot,*u[5:]) for u in b['parts']];b['door']=f(*b['door']) if b.get('door') else None
    for i,u in enumerate(PT):
        if Z.contains(Point(u[1],u[2])): PT[i]=(u[0],*f(u[1],u[2]),u[3]+rot,*u[4:])
    for l in LN:
        if Z.contains(l['l']): l['l']=F(l['l'])
    dead=[o for o in RD if o['l'].intersects(G) and o['l'].length<60]
    _dd={id(o) for o in dead};RD[:]=[o for o in RD if id(o) not in _dd]
    for u in W['pois']:
        if Z.contains(Point(u['x'],u['y'])): u['x'],u['y']=f(u['x'],u['y'])
    N=F(G);PT[:]=[u for u in PT if not(u[0] in TREES and N.contains(Point(u[1],u[2])))]
    if 1:
        for v in(-.36,.36):                                  # one way in, one way out
            k=r['l'].project(Point(px,py));e=r['l'].interpolate(k+v*30);z=shapely.shortest_line(e,N.buffer(-3)).coords;way('lane',LineString([z[0],((z[0][0]+z[1][0])/2,(z[0][1]+z[1][1])/2),z[1]])).update(w=5.4,town=1,bus=True)
    _mv['moved to a place with room']+=1;_mlog.append((name,round(P.x),round(P.y),*[round(v) for v in f(P.x,P.y)],r.get('n'),round(dd)))
_relocate('城口加油站')
print('movers',dict(_mv),_mlog)
