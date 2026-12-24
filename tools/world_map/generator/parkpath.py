# before the road surface is made: which yards are car parks, and a 3 m footpath from each station car park to the nearest way into its station
_PK=('parking','asphalt','gravelc','grass_p','sandlot','snowlot');_bp=[p for p in PT if p[0] in('bay','baya')];_bt=STRtree([Point(p[1],p[2]) for p in _bp]);LOTS=globals().get('LOTS') or []
_SKIP=('巴士','驾照','调度','净水','消防','车厂','修车')
for a in AR:
    if a['k'] not in _PK or a['g'].geom_type!='Polygon': continue
    n=len(_bt.query(a['g'],predicate='intersects'))
    if n<4 or any(L['a'] is a for L in LOTS): continue
    c=a['g'].centroid;q=min(W['pois'],key=lambda p:math.dist((p['x'],p['y']),(c.x,c.y)))
    if math.dist((q['x'],q['y']),(c.x,c.y))<12 and any(s in q['n'] for s in _SKIP): continue
    LOTS.append(dict(a=a,n0=n,st=None,ex=None))
_sb=[b for b in BL if b['k'] in('station','footbridge') and b['g'].geom_type=='Polygon'];_hb0=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];_ht0=STRtree(_hb0);_rl0=[u for r in W['rails'] for u in lns_(r['l'].difference(unary_union([b.buffer(6) for b in r['tn']])) if r.get('tn') else r['l'])];_rt0=STRtree(_rl0);_sp=[p for p in W['pois'] if p['n'].endswith('站') and not any(z in p['n'] for z in('垃圾','水','电','加油','地热','巴士','休息','分拣','修'))]
for L in LOTS:
    g=L['a']['g'];c=g.centroid
    if L['n0']<14 or not _sp or L.get('rest'): continue
    s=min(_sp,key=lambda p:math.dist((p['x'],p['y']),(c.x,c.y)))
    if math.dist((s['x'],s['y']),(c.x,c.y))>170 or L['a']['k']=='asphalt': continue
    L['st']=s['n'];best=None
    for b in _sb:
        if b['g'].distance(Point(s['x'],s['y']))>130 or b['g'].distance(g)>170: continue
        r=list(b['g'].exterior.coords);C=[((x[0]*f+y[0]*(1-f)),(x[1]*f+y[1]*(1-f))) for x,y in zip(r,r[1:]) if math.dist(x,y)>4 for f in(.5,.3,.7)]
        for t in C:
            q=g.exterior.interpolate(g.exterior.project(Point(t)));l=LineString([q,t]);h=l.buffer(1.7,cap_style=2)
            if l.length<3 or any(_hb0[i] is not b['g'] and _hb0[i].intersection(h).area>.5 for i in _ht0.query(h,predicate='intersects')) or b['g'].intersection(l).length>1.2 or len(_rt0.query(h,predicate='intersects')) or len(WT.query(h,predicate='intersects')): continue
            v=l.length+(0 if b['k']=='station' else 8)
            if best is None or v<best[0]: best=(v,q,t)
    if best:
        _,q,t=best;L['ex']=(q.x,q.y);RD.append(dict(c='path',l=LineString([(q.x,q.y),t]),w=3.,n='',town=0,bus=False,trk=False,sp=1));NT['path from car park to station']+=1
    else: print('no straight way from the car park to',s['n'],[round(v) for v in c.coords[0]])
# a yard with bays that no road reaches gets a short lane to the nearest road; where there is no room for one it is no car park
_cr0=[r for r in RD if r['c'] in('main','street','lane','rural') and not r.get('tn')];_ct0=STRtree([r['l'] for r in _cr0]);_lk=[]
for L in LOTS:
    g=L['a']['g']
    if any(_cr0[i]['l'].distance(g)<_cr0[i]['w']/2+.8 for i in _ct0.query(g.buffer(12))): _lk.append(L);continue
    best=None;R=g.exterior;n=int(R.length/2)
    for i in range(n):
        p=R.interpolate(i*2)
        for j in _ct0.query(p.buffer(46)):
            r=_cr0[j]['l'];q=r.interpolate(r.project(p));l=LineString([p,q]);d=l.length
            if d<.5 or d>46 or(best and d>=best[0]) or l.intersection(g).length>1: continue
            h=l.buffer(2.4,cap_style=2)
            if any(_hb0[k].intersection(h).area>.3 for k in _ht0.query(h,predicate='intersects')) or len(_rt0.query(h,predicate='intersects')) or len(WT.query(h,predicate='intersects')): continue
            best=(d,p,q)
    if best: _,p,q=best;RD.append(dict(c='lane',l=LineString([p,q]),w=5.6 if best[0]<14 else 4.6,n='',town=0,bus=False,trk=False,asp=1));_lk.append(L);NT['lane to a car park']+=1
    else:
        PT[:]=[p for p in PT if not((p[0] in('bay','baya','evpost','arrow') or p[0].startswith('car') and p[0]!='cart') and g.contains(Point(p[1],p[2])))];L['a']['k']='court';NT['yard without cars']+=1
LOTS[:]=_lk
