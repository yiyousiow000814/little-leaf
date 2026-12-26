# little bites and bumps in the edge of a road where no pavement runs are rounded off
import json,shapely
_ya=STRtree([a["g"] for a in AR if a["k"] in("yard","court","court_d","asphalt","parking","quay","pier","gravelc","plaza","platform","deck")]+[l["l"] for l in LN if l["k"] in("swale","bridge","wall","hedge")])
_kk=json.load(open('/tmp/bt/kk_m.json'));_wt=STRtree(S['w']);_n=0;_z=[]
for x,y in _kk:
    p=Point(x,y);D=p.buffer(14);d=p.buffer(6)
    hw=[S['w'][int(j)] for j in _wt.query(p.buffer(2.2),predicate='intersects')]
    if hw: continue
    ku=[(k,i) for k in S['m'] for i,u in enumerate(S['m'][k]) if u.intersects(D)]
    if not ku: continue
    L=unary_union([S['m'][k][i].intersection(D).buffer(.04) for k,i in ku]);s=L.buffer(3).buffer(-5.5).buffer(2.5);ad=s.difference(L).intersection(d).buffer(.03);rm=L.difference(s).intersection(d)
    ad=unary_union([q for q in getattr(ad,'geoms',[ad]) if q.area>.15]);rm=unary_union([q for q in getattr(rm,'geoms',[rm]) if q.area>.15])
    if ad.is_empty and rm.is_empty or ad.area>5 or rm.area>1.5: continue
    if len(_ya.query(unary_union([ad,rm]).buffer(1.2),predicate="intersects")): continue
    if not ad.is_empty and any(u.intersects(ad) for u in S['w'] if u.distance(p)<8): ad=ad.difference(unary_union([u for u in S['w'] if u.distance(p)<9]))
    for k,i in ku:
        if not rm.is_empty: S['m'][k][i]=S['m'][k][i].difference(rm)
    if not ad.is_empty:
        k,i=max(ku,key=lambda q:S['m'][q[0]][q[1]].buffer(.3).intersection(ad).area);S['m'][k][i]=unary_union([S['m'][k][i].buffer(.02),ad])
    for k,i in ku:
        g=S['m'][k][i]
        if g.geom_type!='Polygon': S['m'][k][i]=max((q for q in g.geoms if q.geom_type=='Polygon'),key=lambda u:u.area)
    z=unary_union([ad,rm]).buffer(.5);N=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in ku])
    if any(u.intersects(z) for u in S['ed']):
        S['ed'][:]=[v for u in S['ed'] for v in ([u] if not u.intersects(z) else [q for q in getattr(u.difference(z),'geoms',[u.difference(z)]) if q.geom_type=='LineString' and q.length>.5])]
        e=N.boundary.intersection(z);S['ed']+=[q for q in getattr(shapely.line_merge(e) if e.geom_type!='LineString' else e,'geoms',[e]) if q.geom_type=='LineString' and q.length>.5]
    _n+=1;_z.append([x,y,11])
json.dump(_z,open('/tmp/x/z190.json','w'));print('edges rounded',_n,_z[:20])
