# find a fitting place for every lone house (exec'd in build2.py after homestead.py)
exec(open('/tmp/h/zones.py').read())
_bk9=[a['g'] for a in areas if a['k']=='water'];_bl9=[l['l'] for l in lines if l['k']=='brook'];_bkt=STRtree(_bl9);_coast=LAND.boundary
_zin=lambda n,x,y,m=1.: any(z[0]==n and ((x-z[1]*9)/(z[3]*9))**2+((y-z[2]*9)/(z[4]*9))**2<m for z in ZN)
_ras9=lambda k,x,y: float(Z[k][int(y/6),int(x/6)])
def _biome(x,y):
    o=set();h=hz(x,y);s=np.mean([slp(x+a,y+b) for a in(-20,0,20) for b in(-20,0,20)]);dc=_coast.distance(Point(x,y))
    if DES[int(y/6),int(x/6)]>.5: return {'dry'}
    if _zin('marsh',x,y,.8): return {'marsh'}
    if dc<190: o.add('coast')
    if h>300: o.add('high')
    if h>420 or (y<3300 and h>240): o.add('snow')
    if s>.09 and h<330: o.add('hill')
    if _zin('maple',x,y): o.add('maple')
    if _zin('wood',x,y) or _zin('birch',x,y) or _ras9('west',x,y)>.45 or _ras9('midf',x,y)>.35: o.add('wood')
    if s<.10 and h<260 and 'wood' not in o and 'maple' not in o: o.add('meadow')
    if any(_bl9[i].distance(Point(x,y))<75 for i in _bkt.query(Point(x,y).buffer(75))): o.add('brook')
    return o
_cand=[]
for r in [q for q in roads if q.get('isl')==1 and q['c'] in('hw','rural')]:
    s=fr_.uniform(60,160)
    while s<r['l'].length-60:
        p=r['l'].interpolate(s);e=r['l'].interpolate(min(r['l'].length,s+5));t0_=math.atan2(e.y-p.y,e.x-p.x)
        for sd in(1,-1):
            D=fr_.choice((44,60,85,120,165,210));a=t0_+sd*math.pi/2;x,y=p.x+math.cos(a)*D,p.y+math.sin(a)*D
            if 400<x<17600 and 400<y<13100 and not aph.contains(Point(x,y)) and LP.contains(Point(x,y)) and _ras9('elf',x,y)<.25: _cand.append((x,y,(p.x,p.y),a,D,_biome(x,y)))
        s+=fr_.uniform(90,170)
_order=sorted(HOMES,key=lambda n:sum(HOMES[n]['w'] in c[5] for c in _cand) if HOMES[n]['w']!='roadside' else 9e9);_miss=[]
for n in _order:
    h=HOMES[n];C=[c for c in _cand if (h['w'] in c[5] or (h['w']=='roadside' and c[4]<=60 and 'marsh' not in c[5])) and all(math.dist(c[:2],o)>720 for o in tr_)];fr_.shuffle(C);ok=0
    for x,y,p,a,D,_b in C[:400]:
        if h['w']=='roadside': D=h['r']+4;x,y=p[0]+math.cos(a)*D,p[1]+math.sin(a)*D
        elif D<h['r']+14: continue
        th=a-math.pi/2+fr_.uniform(-.5,.5)*(h['w']!='roadside');yd=Point(x,y).buffer(h['r'])
        if blocked(yd,.34 if h['w'] in('hill','high','snow') else .2) or OCC.hit(yd) or any(_bl9[i].distance(Point(x,y))<h['r']+4 for i in _bkt.query(yd.buffer(8))): continue
        S=_Site(x,y,th,n);E_=S(*h['e']);l=_winding(p,a,E_,th,fr_)
        if WATER.intersects(l) or not LAND.contains(l): continue
        h['f'](S)
        for b in blds[::-1]:
            if b.get('lone')!=1: break
            b['lone']=n
        big=max((b for b in blds if b.get('lone')==n and b['k'] not in('shed','barn','kiln','ware','greenhouse','tower')),key=lambda b:b['g'].area,default=blds[-1]);big['n']=n
        X=l.intersection(unary_union([_bl9[i].buffer(3.4) for i in _bkt.query(l)] or [Polygon()]));roads.append(dict(c={'roadside':'path'}.get(h['w'],fr_.choice(('lane','path','path','track'))),n=None,l=l.simplify(.3),w=fr_.choice((2,2.4,2.8)),isl=2,br=[u for u in getattr(X,'geoms',[X]) if u.geom_type=='LineString' and u.length>2],tn=[]))
        OCC.add(yd);RES.append(yd);tr_.append((x,y));HOME.append((n,x,y));nf+=1;ok=1;break
    if not ok: _miss.append(n)
road_index();print('lone houses',nf,'no place for',_miss,round(time.time()-t0))
