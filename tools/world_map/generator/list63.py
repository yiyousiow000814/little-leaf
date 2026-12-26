# one way streets: a sign and an arrow after every crossing, not only after the streets that end there
PT[:]=[p for p in PT if p[0]!='oneway'];_C63=[LineString([z[:2] for z in r['l'].coords]) for r in RD if r['c'] in('main','street','lane','rural') and r['l'].length>15 and not r.get('tn')];_T63=_T48(_C63);_n63=0
_AR63=[Point(p[1:3]) for p in PT if p[0]=='arrow'];_Z63=_T48([Point(p[1:3]) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() or p[0]=='dropk'])
for r in RD:
    if not r.get('ow'): continue
    l=LineString([z[:2] for z in r['l'].coords]);g=l if r['ow']>0 else LineString(l.coords[::-1]);w=r['w'];ring=math.dist(g.coords[0],g.coords[-1])<12;J=[] if ring else [0.]
    for j in _T63.query(g,predicate='dwithin',distance=2.5):
        q=_C63[int(j)]
        if q.equals(l): continue
        x=q.intersection(g);J+=[g.project(p) for p in getattr(x,'geoms',[x]) if p.geom_type=='Point' and not p.is_empty]+[g.project(Point(q.coords[k])) for k in(0,-1) if g.distance(Point(q.coords[k]))<2.5]
    J=sorted(J);J=[s for k,s in enumerate(J) if not k or s-J[k-1]>18]
    def at(s,v):
        s=s%g.length if ring else s;a,b=g.interpolate(max(0,s-1)),g.interpolate(min(g.length,s+1));h=math.dist((a.x,a.y),(b.x,b.y)) or 1;t=((b.x-a.x)/h,(b.y-a.y)/h);c=g.interpolate(s);return c.x-t[1]*v,c.y+t[0]*v,math.atan2(t[1],t[0])
    for k,z in enumerate(J):
        e=(J[k+1] if k+1<len(J) else g.length+(J[0] if ring else 0))
        if e-z<w+24: continue
        for s in(z+w/2+8.5,z+w/2+11,z+w/2+13.5,z+w/2+7):
            x,y,t=at(s,-(w/2+.55))
            if not len(_Z63.query(Point(x,y),predicate='dwithin',distance=3.4)): PT.append(('oneway',round(x,2),round(y,2),round(t,3),1));_n63+=1;break
        x,y,t=at(z+w/2+13,1.3)
        if not any(p.distance(Point(x,y))<22 for p in _AR63):
            for s in(z+w/2+13,z+w/2+17,z+w/2+21):
                x,y,t=at(s,1.3)
                if not len(_Z63.query(Point(x,y),predicate='dwithin',distance=4)): PT.append(('arrow',round(x,2),round(y,2),round(t,3),1));_AR63.append(Point(x,y));break
print('one way signs',_n63,'arrows now',len(_AR63))
