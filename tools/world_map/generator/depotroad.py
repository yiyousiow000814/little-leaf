# the highway goes round the tracks of the 绿洲 depot instead of over them
from shapely.ops import substring as _ss
_dr=[t['l'] for t in W['rails'] if not t.get('n') and t['l'].distance(Point(13336,7379))<60];_hu=unary_union([l.buffer(5) for l in _dr]+[a['g'] for a in AR if a['g'].distance(Point(13336,7379))<90 and a['k'] in('yard','court')]).convex_hull.buffer(24)
_hr=next(r for r in RD if r.get('n')=='东线公路');_l=_hr['l'];_x=_l.intersection(_hu);_s=[_l.project(Point(c)) for g in getattr(_x,'geoms',[_x]) for c in(g.coords[0],g.coords[-1])];_a,_b=min(_s),max(_s)
print('depot hull',[round(v) for v in _hu.bounds],'road inside',round(_a),round(_b),'of',round(_l.length))
_ring=_hu.exterior;_pa,_pb=_ring.project(_l.interpolate(_a)),_ring.project(_l.interpolate(_b));_L=_ring.length
def _arc(a,b): return _ss(_ring,a,b) if a<b else LineString(list(_ss(_ring,a,_L).coords)+list(_ss(_ring,0,b).coords)[1:])
_c1=_arc(_pa,_pb);_c2=LineString(list(_arc(_pb,_pa).coords)[::-1]);_oth=[t['l'] for t in W['rails'] if t.get('n')]
_arcb=min((_c1,_c2),key=lambda c:(sum(c.intersects(t) for t in _oth),c.length))
_pre=_ss(_l,0,max(0,_a-150));_post=_ss(_l,min(_l.length,_b+150),_l.length)
_m=LineString([_pre.coords[-1],*_arcb.simplify(6).coords,_post.coords[0]]);_p=np.array([_m.interpolate(t).coords[0] for t in np.arange(0,_m.length,12)]+[_m.coords[-1]])
for _ in range(60): _p[1:-1]=.5*_p[1:-1]+.25*(_p[:-2]+_p[2:])
_n=LineString([*_pre.coords,*map(tuple,_p[1:-1]),*_post.coords])
for r in RD:                                             # side roads keep their joint
    if r is _hr: continue
    c=list(r['l'].coords);ch=False
    for i in(0,-1):
        q=Point(c[i]);s=_l.project(q)
        if _l.distance(q)<8 and _a-150<s<_b+150: c[i]=_n.interpolate(_n.project(q)).coords[0];ch=True
    if ch: r['l']=LineString(c);print('side road moved',r['c'],r.get('n'))
_hr['l']=_n;print('highway round the depot: over tracks now',sum(_n.buffer(5).intersects(t) for t in _dr),'houses hit',sum(b['g'].distance(_n)<9 for b in BL),'length',round(_l.length),round(_n.length))
_nb=_n.buffer(14)
def _onr(p): return p[0] in('round','palm','pine','cactus','rock','shrub','olive') and _nb.contains(Point(p[1],p[2]))
PT[:]=[p for p in PT if not _onr(p)]
for b in BL:                                             # the great gate of 白鹤城 stands over its road
    if b['k']=='temple' and b['g'].distance(Point(25673,12020))<4 and len(b['parts'])==1 and not b.get('n'):
        p=b['parts'][0];dx,dy=25684.8-p[0],12023-p[1];b['parts'][0]=(p[0]+dx,p[1]+dy,*p[2:]);b['g']=affinity.translate(b['g'],dx,dy);b['k']='canopy';print('castle gate over the road')
