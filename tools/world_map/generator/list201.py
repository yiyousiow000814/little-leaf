# houses whose wall stands on the carriageway get a strip of pavement where the lanes leave room
import shapely,json
M_=[(k,i,u) for k,v in S['m'].items() for i,u in enumerate(v)];T_=STRtree([u for _,_,u in M_]);wT=STRtree(S['w']);rl=[r for r in RD if not r.get('gone') and r['c'] not in('track','alley','path','trail','steps')];rT=STRtree([r['l'] for r in rl])
zT=STRtree([l for t,l,*_ in S['mk'] if str(t)[:1]=='z']);tT=STRtree([l['l'] if isinstance(l,dict) else l for l in W['rails']]);bT=STRtree([b['g'] for b in BL]);yT=STRtree([a['g'] for a in AR if a['k'] in('yard','court','court_d','asphalt','parking') or a['k'][:2]=='dv']+S['f'])
cut={};add=[];done=0;no=[];Z=[]
SK=STRtree([Point(*q) for q in((24182,6588),(25979,12118),(25974,12104),(25982,12132),(25972,12095),(25986,12142),(6550,11330),(9945,10360))])
for b in BL:
    if len(SK.query(b['g'],predicate='dwithin',distance=9)): continue
    if b.get('k') in('canopy','arcade','footbridge','gate','pergola'): continue
    J=[int(j) for j in T_.query(b['g'],predicate='dwithin',distance=.45)]
    if not J: continue
    U=unary_union([M_[j][2] for j in J]);tl=b['g'].exterior.intersection(U.buffer(.5)).length
    if tl<1.2: continue
    ok=0
    for wd in(1.8,1.4,1.0,.7):
        N=[int(j) for j in rT.query(b['g'],predicate='dwithin',distance=14)]
        core=unary_union([rl[j]['l'].buffer(max(1.62,rl[j].get('w',5)/2-(.35 if rl[j].get('w',5)<5 else .12)),cap_style=2) for j in N]) if N else Point(0,0)
        s=b['g'].buffer(wd,join_style=1).intersection(U).difference(b['g'])
        s2=s.difference(core)
        if s2.area>.72*s.area:
            near=[S['w'][int(j)] for j in wT.query(s2,predicate='dwithin',distance=2.2)];w_=unary_union(near+[s2]);c=w_.buffer(1.1).buffer(-1.1).difference(w_).intersection(s2.buffer(2.2)).intersection(U).difference(core)
            s2=unary_union([s2,c]).buffer(-.18).buffer(.18);s2=unary_union([z for z in getattr(s2,'geoms',[s2]) if z.area>.4])
            if s2.is_empty: continue
            if len(zT.query(s2,predicate='intersects')) or len(tT.query(s2,predicate='dwithin',distance=1.4)): continue
            for j in J: cut.setdefault(j,[]).append(s2)
            add.append(s2);ok=1;Z.append((round(b['g'].centroid.x),round(b['g'].centroid.y),round(s2.centroid.x),round(s2.centroid.y)));break
    done+=ok
    if not ok: c=b['g'].exterior.intersection(U.buffer(.5)).representative_point();no.append((round(tl,1),round(c.x),round(c.y)))
kk={}
for j,l in cut.items():
    k,i,u=M_[j];n=u.difference(unary_union(l).buffer(.01));kk[(k,i)]=[z for z in getattr(n,'geoms',[n]) if z.geom_type=='Polygon' and z.area>.6]
for k in S['m']: S['m'][k][:]=[z for i,u in enumerate(S['m'][k]) for z in kk.get((k,i),[u])]
_all=[u for v in S['m'].values() for u in v];mT=STRtree(_all)
NZ=unary_union([a.buffer(2.5) for a in add]+[Point(8341,7255).buffer(6),Point(10034,8788).buffer(8)]);shapely.prepare(NZ);cr=0
for k in S['m']:
    o=[]
    for u in S['m'][k]:
        if u.area<1.6: add.append(u);cr+=1;continue
        if NZ.intersects(u):
            l=u.intersection(NZ);q=[z for z in getattr(u.difference(u.buffer(-.9).buffer(.93)),'geoms',[u.difference(u.buffer(-.9).buffer(.93))]) if z.area>.08 and NZ.contains(z) and len(mT.query(z,predicate='dwithin',distance=.15))<2 and len(wT.query(z,predicate='dwithin',distance=.3))]
            if q: add+=q;cr+=len(q);n=u.difference(unary_union(q).buffer(.01));o+=[z for z in getattr(n,'geoms',[n]) if z.area>1.6];continue
        o.append(u)
    S['m'][k][:]=o
print('crumbs',cr)
A_=unary_union([a.buffer(.03) for a in add]);U0_=unary_union([A_.buffer(1.5),Point(8341,7255).buffer(6)]);t2=set(int(j) for j in wT.query(A_,predicate='intersects'));W_=unary_union([A_]+[S['w'][i].buffer(.03) for i in t2]).buffer(-.03);W_=unary_union([W_,W_.buffer(.2).buffer(-.2).intersection(U0_).difference(unary_union([u for v in S['m'].values() for u in v if u.intersects(U0_)]))]).buffer(.02).buffer(-.02);S['w'][:]=[w for i,w in enumerate(S['w']) if i not in t2]+[z for z in getattr(W_,'geoms',[W_]) if z.geom_type=='Polygon' and z.area>.2]
U=unary_union([A_.buffer(.6),Point(8341,7255).buffer(6)]);shapely.prepare(U);ed=[]
bd=STRtree([v.boundary for z in S['m'].values() for v in z]);G_=bd.geometries
for key in('ed','bo'):
    o=[]
    for l in S[key]:
        if not U.intersects(l): o.append(l);continue
        near=unary_union([G_[int(j)] for j in bd.query(l,predicate='dwithin',distance=2)]).buffer(.3);z=unary_union([l.difference(U),l.intersection(U).intersection(near)]);z=shapely.ops.linemerge(z) if z.geom_type=='MultiLineString' else z;o+=[p for p in getattr(z,'geoms',[z]) if p.geom_type=='LineString' and p.length>.4]
    S[key][:]=o
no.sort(reverse=True);print('strips',done,'no room',len(no),no[:20]);json.dump([[z[2],z[3],10] for z in Z],open('/tmp/x/z201.json','w'));json.dump([[z[1],z[2],10] for z in no],open('/tmp/x/z201n.json','w'))
