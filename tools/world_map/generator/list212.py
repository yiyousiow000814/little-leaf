# zebra ends that stand off the pavement: the pavement comes to them
import shapely
for x,y,R in((8114,7146,10.8),(24231,7125,9),(27010,9366,5),(25665,6741,8.5)):
    P=min((Point(t[1],t[2]) for t in PT if t[0]=='tactile'),key=lambda q:q.distance(Point(x,y)));D=P.buffer(R)
    M=unary_union([u for v in S['m'].values() for u in v if u.intersects(D.buffer(4))]);t=min((t for t in PT if t[0]=='tactile'),key=lambda t:Point(t[1],t[2]).distance(P))
    pad=P.buffer(1.5);F=M.buffer(2.1).difference(M).intersection(D);F=(lambda q:q.buffer(9).buffer(-9).intersection(D).difference(q.difference(pad)))(unary_union([w for w in S['w'] if w.intersects(D)]+[P.buffer(1.2)])) if x==24231 else unary_union([F,pad.difference(M)])
    F=F.difference(unary_union([b['g'].buffer(.1) for b in BL if b['g'].distance(P)<R+2]+[Point(0,0)]));W0=[i for i,w in enumerate(S['w']) if w.intersects(D)]
    z=unary_union([F.buffer(.03)]+[S['w'][i].buffer(.03) for i in W0]).buffer(-.03);z=z.buffer(.6).buffer(-.6).difference(M if x!=24231 else M.difference(F)).buffer(-.25).buffer(.25)
    z=[p for p in getattr(z,'geoms',[z]) if p.area>1];U=unary_union(z);S['w'][:]=[w for i,w in enumerate(S['w']) if i not in W0]+z
    for k in S['m']: S['m'][k][:]=[p for u in S['m'][k] for p in (getattr(u.difference(U),'geoms',[u.difference(U)]) if u.intersects(F) else [u]) if p.area>.3]
    ex=[]
    for l in LN:
        if l['k'] in('wall','whitewall','lowwall','fence','hedge','picket') and l['l'].intersects(F.buffer(.35)):
            q=[p for p in getattr(l['l'].difference(U.buffer(.35)),'geoms',[l['l'].difference(U.buffer(.35))]) if p.geom_type=='LineString' and p.length>.6];l['l']=q[0] if q else LineString([(1,1),(1.1,1)]);ex+=[dict(l,l=p) for p in q[1:]]
    LN.extend(ex);U2=U.buffer(-.2)
    for key in('ed','bo','pa'):
        if key in S: S[key][:]=[p for l in S[key] for p in ([l] if not hasattr(l,'geom_type') or not l.intersects(U2.intersection(D)) else [q for q in getattr(l.difference(U2),'geoms',[l.difference(U2)]) if q.geom_type=='LineString' and q.length>.3])]
    for a in AR:
        if a['k'] in('garden','jgarden') and a['g'].intersects(U): g=a['g'].difference(U);a['g']=max(getattr(g,'geoms',[g]),key=lambda p:p.area)
    print(x,y,round(F.area,1),len(ex))
