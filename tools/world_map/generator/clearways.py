# nothing may stand on a road, a path or a rail: ways stop at a door, or bend round whatever is in their way
_bg=[b for b in blds if b['k'] not in('footbridge','canopy','tree_house')];_rl_=[r for r in roads if r['c']!='ghost']
_big=STRtree([r['l'].buffer(r['w']/2+.2) for r in _rl_ if r['c'] in('hw','main','street','rural')]+[r['l'].buffer(3) for r in rails]);_bt9=STRtree([b['g'] for b in blds]);nm_=0
def _open(b): return [q.intersection(b['g']).area for q in(_big.geometries[i] for i in _big.query(b['g']))]
_tn=unary_union([u.buffer(9) for r in roads+rails for u in (r.get('tn') or [])])
for b in _bg:                                # a house on a street or on the rails steps aside
    if sum(_open(b))<3 or b['g'].intersects(_tn) or b['k'] in('station','freight'): continue
    x,y=b['parts'][0][:2];ok=0
    for R in range(3,46,3):
        for a in np.arange(0,6.28,.35):
            g=affinity.translate(b['g'],R*math.cos(a),R*math.sin(a))
            if any(_big.geometries[i].intersects(g) for i in _big.query(g)) or any(blds[i] is not b and blds[i]['g'].buffer(.6).intersects(g) for i in _bt9.query(g)) or WP.intersects(g) or not LP.contains(g): continue
            dx,dy=R*math.cos(a),R*math.sin(a);b['g']=g;b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];ok=1
            if b.get('door'): b['door']=(b['door'][0]+dx,b['door'][1]+dy)
            for p in pois:
                if b['n'] and p['n']==b['n']: p['x']+=dx;p['y']+=dy
            break
        if ok: break
    nm_+=ok;print('moved' if ok else 'STILL ON ROAD',b['k'],b['n'],round(x),round(y))
_R0={'windmill':9.6,'windmill_b':9.2,'windmill_c':9.6,'stele':4.5,'well':3,'logs':5,'fire':2.4,'tent':3.6,'stone':3,'crane':4,'greattree':4,'stall':3,'fountain':5,'cart':3,'hive':1.8,'net':4,'barrel':1.6,'crate':1.8,'hay':2.6,'trough':2.6,'camel':2.4,'redrock':4}
_ob9=[(b['g'],1) for b in _bg]+[(Point(p[1],p[2]).buffer(_R0[p[0]]*p[4]),0) for p in pts if p[0] in _R0 and not(p[0]=='well' and p[4]==.0)];_ot9=STRtree([g for g,_ in _ob9]);nt_=nd_=0;_gone=set()
def _around(l,o,w):
    """bend l round the obstacle o; ends inside it are cut off"""
    e=o.buffer(.3);co=l.coords;a,b=e.contains(Point(co[0])),e.contains(Point(co[-1]))
    if a and b: return None,'t'
    if a or b:
        d=l.difference(e);d=max(getattr(d,'geoms',[d]),key=lambda g:g.length);return d,'t'
    h=o.buffer(w/2+1.4).convex_hull.exterior;x=l.intersection(h);ps=sorted(l.project(Point(c)) for g in getattr(x,'geoms',[x]) for c in g.coords)
    if len(ps)<2: return l,'n'
    s0,s1=ps[0],ps[-1];A,B=l.interpolate(s0),l.interpolate(s1);u,v=h.project(A),h.project(B);n=max(4,int(h.length/5));fw=(v-u)%h.length;bw=h.length-fw
    def arc(sg,L): return [h.interpolate((u+sg*L*i/n)%h.length).coords[0] for i in range(n+1)]
    from shapely.ops import substring
    best=None
    for sg,L in sorted(((1,fw),(-1,bw)),key=lambda z:z[1]):
        c=arc(sg,L);q=LineString(c).buffer(w/2)
        bad=WP.intersects(q)*1+sum(1 for i in _ot9.query(q) if _ob9[i][0] is not o and _ob9[i][0].intersects(q))
        if best is None or bad<best[0]: best=(bad,c)
    pre=list(substring(l,0,s0).coords) if s0>.5 else [co[0]];post=list(substring(l,s1,l.length).coords) if l.length-s1>.5 else [co[-1]]
    return LineString(pre+best[1]+post),'d'
for r in roads:
    if r['c'] not in('trail','path','lane','track','alley','steps') or r.get('n')=='芦苇栈道': continue
    for _ in range(3):
        hit=[_ob9[i] for i in _ot9.query(r['l'].buffer(r['w']/2)) if _ob9[i][0].intersection(r['l'].buffer(max(.2,r['w']/2-.4))).area>(1.5 if _ob9[i][1] else .5)]
        if r['c'] in('alley','lane','steps') : hit=[h for h in hit if h[1]]
        if not hit: break
        ch=0
        for o,isb in hit:
            if r['l'].intersection(o).length<.4 and isb: continue
            l,k=_around(r['l'],o,r['w'])
            if l is None or l.is_empty or l.length<4: _gone.add(id(r));break
            if k!='n': r['l']=LineString(l.coords);ch=1;nt_+=k=='t';nd_+=k=='d'
        if id(r) in _gone or not ch: break
roads[:]=[r for r in roads if id(r) not in _gone];road_index()
print('buildings moved',nm_,'ways cut at doors',nt_,'bent round',nd_,'dropped',len(_gone))

for r_,b_ in ELFBR:                          # wooden steps over the great roots
    x_=r_['l'].intersection(b_.buffer(1.1));r_['br']=[u for u in getattr(x_,'geoms',[x_]) if u.geom_type=='LineString' and u.length>3]+[u for l in lines if l['k']=='rill' for y_ in [r_['l'].intersection(l['l'].buffer(2.6))] for u in getattr(y_,'geoms',[y_]) if u.geom_type=='LineString' and u.length>2];r_['deck']=1
