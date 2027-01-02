# kerb lines that run over the road or over paving away from any real edge go
import shapely.ops
import shapely, collections as _co
M_=[u for v in S['m'].values() for u in v];U_=unary_union([u.buffer(.03) for u in M_]);b_=[]
for g in getattr(U_,'geoms',[U_]):
    for r in(g.exterior,*g.interiors):
        c=list(r.coords);b_+=[LineString(c[i:i+41]) for i in range(0,len(c)-1,40)]
for a in AR:
    if a['k'] in('asphalt','parking','pkisle','slab','median','isle','refuge') and a['g'].geom_type=='Polygon': b_+=[LineString(r.coords) for r in(a['g'].exterior,*a['g'].interiors)]
T_=STRtree(b_);n=_co.Counter();out=[];Z=[]
for l in S['ed']:
    if l.is_empty or l.length<.05: continue
    c0,c1=l.coords[0],l.coords[-1]
    if math.hypot(c0[0]-c1[0],c0[1]-c1[1])<.3 and l.length>6: out.append(l);continue
    k=max(2,int(l.length/.3));P=[l.interpolate(q/k,normalized=True) for q in range(k+1)];ok=set(T_.query(P,predicate='dwithin',distance=.32)[0].tolist())
    if len(ok)>=k: out.append(l);continue
    run=[];pc=[]
    for q in range(k+2):
        if q in ok: run.append(q)
        elif run:
            pc.append(run);run=[]
    kept=0
    for r in pc:
        if len(r)<3 and l.length>2: continue
        s=shapely.ops.substring(l,r[0]/k*l.length,r[-1]/k*l.length)
        if s.geom_type=='LineString' and s.length>.5: out.append(s);kept+=s.length
    if l.length-kept>.6: n['cut']+=1;q=next(q for q in range(k+1) if q not in ok);Z.append([round(P[q].x,1),round(P[q].y,1),16])
S['ed']=out;print(dict(n));json.dump(Z,open('/tmp/bt/z219.json','w'))
