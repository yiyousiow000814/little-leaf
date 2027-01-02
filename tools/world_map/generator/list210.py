# pavements that stop in the grass run out in a slant to the kerb
import json,shapely,numpy as np
o_=json.load(open('/tmp/bt/bl210.json'));pT=STRtree([Point(t[1],t[2]) for t in PT]);wT=STRtree(S['w']);cut=[];n=0;blk=collections.Counter() if 'collections' in globals() else {};Z=[]
kT=STRtree([l for t,l,*_ in S['mk'] if hasattr(l,'geom_type')])
gap=[];gone=set()
for i,a in enumerate(o_):
    for j,b in enumerate(o_[:i]):
        d=math.hypot(a[0]-b[0],a[1]-b[1])
        if .5<d<16 and a[4]*b[4]+a[5]*b[5]<-.6 and ((b[0]-a[0])*a[4]+(b[1]-a[1])*a[5])>.75*d and i not in gone and j not in gone:
            F=Polygon([(a[0],a[1]),(a[2],a[3]),(b[2],b[3]),(b[0],b[1])]).buffer(0).buffer(.06);F=F.difference(unary_union([u for v in S['m'].values() for u in v if u.distance(F)<1])).difference(unary_union([b_['g'].buffer(.05) for b_ in BL if b_['g'].distance(F)<1]+[Point(0,0)]))
            F=max(getattr(F,'geoms',[F]),key=lambda g:g.area);K=LineString([(a[0],a[1]),(b[0],b[1])])
            if any(x['g'].intersects(F) for x in AR if x['k'] in('water','yard','court','asphalt','parking','rice')) or F.buffer(-.45).is_empty: continue
            gap.append(F);gone|={i,j};break
if gap:
    g_=unary_union([g.buffer(.02) for g in gap]);t2=[i for i,w in enumerate(S['w']) if w.distance(g_)<.05];z_=unary_union([g_]+[S['w'][i].buffer(.02) for i in t2]).buffer(-.02);S['w'][:]=[w for i,w in enumerate(S['w']) if i not in t2]+[p for p in getattr(z_,'geoms',[z_]) if p.area>.2]
    for key in('ed','bo'): S[key][:]=[p for l in S[key] for p in ([l] if not l.intersects(g_) else [q for q in getattr(l.difference(g_),'geoms',[l.difference(g_)]) if q.length>.3])]
print('gaps closed',len(gap),[(round(g.centroid.x),round(g.centroid.y)) for g in gap])
wT=STRtree(S['w']);wa=STRtree([l['l'] for l in LN if l['k'] in('drain','brook','bridge')]+[a['g'] for a in AR if a['k']=='water']+[Point(t[1],t[2]) for t in PT if t[0]=='culvert']);bs=STRtree([Point(t[1],t[2]) for t in PT if t[0][:3]=='bs_']);bB=STRtree([b['g'] for b in BL])
for i_,(kx,ky,qx,qy,nx,ny) in enumerate(o_):
    if i_ in gone or len(wa.query(Point(kx,ky),predicate='dwithin',distance=9)): continue
    w=math.hypot(kx-qx,ky-qy);ok=0
    G=min((S['w'][int(j)] for j in wT.query(Point(qx,qy),predicate='dwithin',distance=1)),key=lambda g:g.distance(Point((kx+qx)/2-nx,(ky+qy)/2-ny)))
    R_=min((G.exterior,*G.interiors),key=lambda r:r.distance(Point(qx,qy))+r.distance(Point(kx,ky)));sq=R_.project(Point(qx,qy));sk=R_.project(Point(kx,ky));LL=R_.length;sg=1 if ((sq-sk)%LL)<LL/2 else -1
    _w=lambda s:R_.interpolate(s%LL)
    for L in(5.5,4,2.8):
        b_=_w(sq+sg*L);bx,by=b_.x,b_.y;t_=_w(sq+sg*(L+.8));tx,ty=(bx-t_.x)/.8,(by-t_.y)/.8;c1=(bx+tx*L*.5,by+ty*L*.5);k_=_w(sk-sg*L*.35);c2=(k_.x+(qx-kx)*.16,k_.y+(qy-ky)*.16)
        cv=[tuple((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3 for p0,p1,p2,p3 in zip((bx,by),c1,c2,(kx,ky))) for t in np.linspace(0,1,14)]
        ux,uy=(qx-kx)/w,(qy-ky)/w;P=Polygon(cv+[(kx+nx*.4,ky+ny*.4),(qx+nx*.4+ux*.5,qy+ny*.4+uy*.5),(bx+ux*.5,by+uy*.5),(bx+ux*.02,by+uy*.02)]).buffer(0)
        J=[PT[int(j)][0] for j in pT.query(P,predicate='dwithin',distance=.35)];J=[j for j in J if j not in('grass','tuft','flower','pebble','fern','leafs')]
        if J:
            for j in J: blk[j]=blk.get(j,0)+1
            continue
        if len(kT.query(P,predicate='intersects')) or len(bs.query(P,predicate='dwithin',distance=2.6)) or len(bB.query(P,predicate='dwithin',distance=.6)): continue
        if any(b.intersects(P) for b in ()): continue
        ok=1;break
    if ok: cut.append(P);n+=1;Z.append([round(kx),round(ky),9])
C=unary_union(cut);shapely.prepare(C);cT=STRtree(cut)
def _c(g):
    j=cT.query(g,predicate='intersects')
    if not len(j): return [g]
    z=g.difference(unary_union([cut[int(i)] for i in j]));return [p for p in getattr(z,'geoms',[z]) if p.geom_type=='Polygon' and p.area>(4 if g.area>14 else .3)]
S['w'][:]=[z for w in S['w'] for z in _c(w)]
for a in list(AR):
    if a['k']=='walk' and C.intersects(a['g']):
        z=a['g'].difference(C);z=[p for p in getattr(z,'geoms',[z]) if p.geom_type=='Polygon' and p.area>(4 if a['g'].area>14 else .3)]
        if z: a['g']=z[0];AR.extend(dict(a,g=p) for p in z[1:])
E=C.buffer(.06)
for key in('ed','bo','pa'):
    if key not in S: continue
    o=[]
    for l in S[key]:
        g=l if hasattr(l,'geom_type') else None
        if g is None or not g.intersects(E): o.append(l);continue
        # kerb beside the carriageway stays, the outer edge goes
        near=unary_union([v.boundary for v in _Ms(g)]) if 0 else None;z=g.difference(E);o+=[p for p in getattr(z,'geoms',[z]) if p.geom_type=='LineString' and p.length>.2]
    S[key][:]=o
print('slanted',n,'of',len(o_),dict(sorted(blk.items(),key=lambda a:-a[1])[:12]));json.dump(Z,open('/tmp/x/z210.json','w'))
