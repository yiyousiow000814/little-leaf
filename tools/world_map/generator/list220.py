# a road that ends at a yard stops flush at its edge, it does not stick out into it
import shapely, shapely.ops, collections as _co
YK=[a['g'] for a in AR if a['k'] in('yard','court','court_d','gravelc','snowlot') and a['g'].geom_type=='Polygon'];yt=STRtree(YK)
RL=[r for r in RD if not r.get('gone')];EP=[Point(r['l'].coords[e]) for r in RL for e in(0,-1)];et=STRtree(EP);done=[];n=_co.Counter()
for k in S['m']:
    out=[]
    for u in S['m'][k]:
        for j in yt.query(u,predicate='intersects').tolist():
            y=YK[j]
            for z in [q for q in getattr(u.intersection(y),'geoms',[u.intersection(y)]) if q.geom_type=='Polygon' and 2.5<q.area<70]:
                if z.buffer(-.4).area<1.5: continue
                if any(r['l'].intersection(z).length>.6*r['l'].length for r in RL if r['l'].length<z.length and r['l'].intersects(z)): n['whole road']+=1;continue
                mouth=y.exterior.intersection(z.buffer(.05));mouth=shapely.line_merge(mouth) if mouth.geom_type=='MultiLineString' else mouth
                L=max(getattr(mouth,'geoms',[mouth]),key=lambda q:q.length)
                if L.geom_type!='LineString' or L.length<2 or L.length>14: n['odd mouth']+=1;continue
                v=u.difference(z.buffer(.02));P=[q for q in getattr(v,'geoms',[v]) if q.geom_type=='Polygon' and q.area>.5]
                if len(P)!=1: n['splits']+=1;continue
                u=P[0];done.append((z,L));n['done']+=1
        out.append(u)
    S['m'][k]=out
CC=unary_union([z.buffer(.5) for z,L in done])
for key in('ed','mo'):
    o=[]
    for l in S[key]:
        if l.intersects(CC):
            q=l.difference(CC)
            o+=[g for g in getattr(q,'geoms',[q]) if g.geom_type=='LineString' and g.length>.4]
        else: o.append(l)
    S[key]=o
S['mo']+=[L for z,L in done]
print(dict(n),[(round(z.area),round(z.centroid.x),round(z.centroid.y)) for z,L in done]);json.dump([[round(z.centroid.x),round(z.centroid.y),14] for z,L in done],open('/tmp/bt/z220.json','w'))
