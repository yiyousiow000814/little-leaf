# the track of 麦笛村 reaches the pavement again
for r in RD:
    if r['c']=='track' and r['l'].distance(Point(27038.4,9515))<.2 and abs(r['l'].coords[0][0]-27038.4)<.2: r['l']=LineString([(27044.3,9509.7)]+list(r['l'].coords));print('track joined')
_s=LineString([(27044.6,9509.4),(27038.4,9515),(27036,9517.2)]).buffer(1.3,cap_style=2);_w=[u for u in S['w']+[v for q in S['m'].values() for v in q] if u.distance(Point(27042,9511))<8]
_f=[i for i,u in enumerate(S['f']) if u.distance(Point(27038,9515))<.5];S['f'][_f[0]]=unary_union([S['f'][_f[0]],_s.difference(unary_union(_w)) if _w else _s]).buffer(.05).buffer(-.05)
S['ed'][:]=[u for u in S['ed'] if not(u.length<30 and u.distance(Point(27038.9,9514.5))<.8)] if 0 else S['ed']
# 雾泉乡 (23500,6904): a scrap of old stone paving and a loop of the track go away
_z=Point(23502,6905)
for k in S['m']: S['m'][k]=[u for u in S['m'][k] if not(u.area<30 and u.distance(_z)<2)]
_r=min((r for r in RD if r['c']=='track' and r['l'].distance(Point(23504.2,6901.5))<.3),key=lambda r:r['l'].distance(Point(23504.2,6901.5)))
_yd=[a['g'] for a in AR if a['k']=='yard' and a['g'].distance(Point(23508,6912))<1]
for i,u in enumerate(S['f']):
    if u.distance(Point(23502,6901))<.5:
        _loc=Point(23502,6903).buffer(13);_ln=_r['l'].intersection(_loc).buffer(1.3);_new=unary_union([u.difference(Polygon([(23493.2,6890),(23520,6890),(23520,6915),(23493.2,6915)])),_ln.difference(unary_union([v for q in S['m'].values() for v in q if v.distance(_z)<20]+_yd))]).buffer(.04).buffer(-.04);S['f'][i]=max(getattr(_new,'geoms',[_new]),key=lambda q:q.area)
_b=Point(23502,6904).buffer(6.5)
for k_ in('ed','mo','bo'): S[k_][:]=[v for u in S[k_] for v in ([u] if not u.intersects(_b) else [q for q in getattr(u.difference(_b),'geoms',[u.difference(_b)]) if q.geom_type=='LineString' and q.length>.6])]
AR[:]=[a for a in AR if not(a['k'] in('walk','court') and a['g'].area<60 and a['g'].distance(_z)<2)]
# wells and water tanks stand beside a path, not on it
_pt=STRtree(S['f']+S['w']);_g=_pt.geometries;_no=STRtree([b['g'] for b in BL]+[u for q in S['m'].values() for u in q]+[a['g'] for a in AR if a['k'] in('water','lake','pond') or a['k'][:2]=='dv']);_mv=[];RR={'watertank':1.7,'well':1.5}
for i,t in enumerate(PT):
    q=RR.get(t[0])
    if not q: continue
    p=Point(t[1:3])
    if len(STRtree([p]).query(p)) and any(BL[int(j)]['g'].contains(p) for j in _no.query(p,predicate='intersects') if int(j)<len(BL)): continue
    h=[_g[int(j)] for j in _pt.query(p.buffer(q),predicate='intersects')]
    if not h or p.buffer(q).intersection(unary_union(h)).area<.6: continue
    best=None
    for d in(.6,1.2,1.8,2.4,3.2,4,5):
        for a in range(16):
            c=Point(t[1]+d*math.cos(a*math.pi/8),t[2]+d*math.sin(a*math.pi/8))
            if len(_pt.query(c.buffer(q),predicate='intersects')) or len(_no.query(c.buffer(q+.2),predicate='intersects')): continue
            best=c;break
        if best: break
    if best: PT[i]=(t[0],round(best.x,2),round(best.y,2),*t[3:]);_mv.append((round(best.x),round(best.y),12))
import json;json.dump(_mv,open('/tmp/x/z191.json','w'));print('wells beside the path',len(_mv),_mv[:12])
