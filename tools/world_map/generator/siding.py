# sidings of the depots cross roads at grade: they get gates too (run by levels.py)
_ids={id(r) for r in _main14};_ns=0
for r in rails:
    if id(r) in _ids: continue
    for i in _rt.query(r['l'],predicate='intersects'):
        q=roads[i]
        if q['c'] in('ghost','trail','path','track'): continue
        X=r['l'].intersection(q['l'])
        for p in getattr(X,'geoms',[X]):
            p=p.centroid if p.geom_type!='Point' else p
            if any(o[0]=='barrier' and math.dist(o[1:3],(p.x,p.y))<11 for o in pts): continue
            t=r['l'].project(p);u,v=r['l'].interpolate(max(0,t-4)),r['l'].interpolate(min(r['l'].length,t+4));ra=math.atan2(v.y-u.y,v.x-u.x)
            s=q['l'].project(p);u,v=q['l'].interpolate(max(0,s-4)),q['l'].interpolate(min(q['l'].length,s+4));sn=max(.34,abs(math.sin(ra-math.atan2(v.y-u.y,v.x-u.x))))
            pts.append(('xing',p.x,p.y,ra,max(.5,q['w']/6/sn)));pts.append(('barrier',p.x,p.y,ra,max(.9,q['w']/6.4)));_ns+=1
print('gates on depot sidings',_ns)
