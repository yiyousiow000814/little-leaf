# where ways meet, steps stop: a level landing as wide as the ways, never treads through a junction. exec'd in export.py after the steps are known
_lw=[r for r in roads if r['c']!='ghost'];_le=[];_lr=[]
for r in _lw:
    for i in(0,-1): _le.append(Point(r['l'].coords[i]));_lr.append(r)
_lT=STRtree(_le);_lL=STRtree([r['l'] for r in _lw]);_ln=[0,0]
for r in _lw:
    if not r.get('st'): continue
    c=[]
    for i in _lT.query(r['l'],predicate='dwithin',distance=1.6):
        if _lr[int(i)] is not r: c.append(_le[int(i)].buffer(max(r['w'],_lr[int(i)]['w'])/2+1.6))
    for i in(0,-1):
        P=Point(r['l'].coords[i])
        for j in _lL.query(P,predicate='dwithin',distance=1.6):
            q=_lw[int(j)]
            if q is not r: c.append(P.buffer(max(r['w'],q['w'])/2+1.6))
    if not c: continue
    U=unary_union(c);o=[]
    for s in r['st']:
        if not s.intersects(U): o.append(s);continue
        x=s.difference(U);_ln[0]+=1;o+=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>1.8]
    _ln[1]+=len(o);r['st']=o
print('landings at junctions',_ln)
