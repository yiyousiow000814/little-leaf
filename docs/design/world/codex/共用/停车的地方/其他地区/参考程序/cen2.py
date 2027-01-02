# one place after another: would a wall of at most 1.5 m with level top and a 1:1.5 slope do, or is something fixed in the way?
import sys
src=open('/tmp/car/cen.py').read().split("rows=json.load")[0];exec(src)
rows=json.load(open(C/f'共用/停车的地方/停车平台/{name}.json'))['平台'];pl=[sh.Polygon(p['平台']).buffer(0) for p in rows]
F=[]                                                              # fixed things: geometry, height or None (= ground), kind
for i,g in ho:F.append((g,H[i][0],'房'))
for j,(p,g) in enumerate(zip(rows,pl)):
    if p['几辆']:F.append((g,p['高'],'车位%d'%j))
rd=sh.union_all([g.buffer(0) for p,g in topo.paves]);
ft=sh.STRtree([f[0] for f in F]);out=[]
sh.prepare(rd)
for j,(p,g) in enumerate(zip(rows,pl)):
    if p['空车道'] or not p['几辆']:continue
    lev=lambda x,y:p['高']+(x-p['中心'][0])*p['斜向东']+(y-p['中心'][1])*p['斜向南']
    r0=sh.segmentize(sh.orient_polygons(g.buffer(.4,join_style=2)).exterior,.5);c=sh.get_coordinates(r0)[:-1]
    hit={};scar=0;mx=0;mn=0;big=0
    for d in np.arange(.5,11,.75):
        q=sh.get_coordinates(sh.segmentize(g.buffer(.4+d,join_style=1).exterior,.6));pt=sh.points(q);z=topo._sample(topo._bed,*q.T);h=lev(*q.T)
        # height only matters where the first obstacle outward has not been passed: keep simple, test the straight way back to the platform
        a,b=ft.query(pt,'intersects');near=sh.get_coordinates(sh.line_interpolate_point(sh.shortest_line(pt,g),1.,normalized=True));ln=sh.linestrings(np.stack([q,near],1))
        fx=np.full(len(q),np.nan);k=np.full(len(q),None)
        for u,v in zip(a,b):
            if v<len(F) and F[v][0].equals(g):continue
            fx[u]=F[v][1];k[u]=F[v][2]
        on=sh.contains(rd,pt)&np.isnan(fx);fx[on]=z[on];k[on]='路'
        lim=1.5+d/1.5;ex=fx-h
        for u in np.nonzero(np.abs(ex)>lim+.25)[0]:
            # something else between? a house or lower place shields it
            s=[v for v in ft.query(ln[u],'intersects') if not F[v][0].equals(g) and F[v][2]!=k[u] and sh.length(sh.intersection(ln[u],F[v][0]))>.6]
            if s:continue
            key=('高' if ex[u]>0 else '低')+k[u];w=hit.setdefault(key,[0,0,99]);w[0]+=1;w[1]=max(w[1],round(float(abs(ex[u])),1));w[2]=min(w[2],round(float(d),1))
        e=np.where(np.isnan(fx),z-h,0)
        if d<1:mx=float(e.max());mn=float(e.min())
        if (np.abs(e)>lim).sum()*.6>=1.2:scar=float(d)
    if mx>1.5 or mn<-1.5:
        i=int(tr.nearest(g));out.append(dict(i=j,c=p['中心'],n=p['几辆'],cut=round(mx,1),fill=round(-mn,1),scar=scar,hit={k_:v for k_,v in hit.items() if v[0]>=3},house=ho[i][0],dh=round(ho[i][1].distance(g),1),fl=round(H[ho[i][0]][0]-p['高'],1)))
json.dump(out,open(f'/tmp/car/cen2/{name}.json','w'),ensure_ascii=False)
