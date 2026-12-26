# bridges whose pavement was closed: the parapet stands on the outer side of the pavement; a promenade is not under water
for X,Y in((24606,6033),(20195,12761)):
    g=min((g for g in S['w'] if g.area<90),key=lambda g:g.centroid.distance(Point(X,Y)));m=unary_union([q for v in S['m'].values() for q in v if q.distance(g)<2])
    for i in range(len(S['pa'])-1,-1,-1):
        l=S['pa'][i]
        if hasattr(l,'geom_type') and l.geom_type=='LineString' and l.distance(g)<.6:
            d=l.difference(g.buffer(1.1));p=[q for q in getattr(d,'geoms',[d]) if q.length>4];S['pa'].pop(i);S['pa'].extend(p);print('parapet',round(l.length),'->',[round(q.length) for q in p])
    e=LineString(g.exterior.coords).difference(m.buffer(.9));e=max(getattr(e,'geoms',[e]),key=lambda q:q.length);c=list(e.simplify(.05).coords)
    h=unary_union([w for w in _wa80 if w.distance(g)<3]).buffer(1.6);e=e.intersection(h);e=max(getattr(e,'geoms',[e]),key=lambda q:q.length) if not e.is_empty else e
    a=LineString([q for q in e.simplify(.05).coords]);S['pa'].append(a);print('new parapet',X,Y,round(a.length,1),[tuple(round(v,1) for v in q) for q in a.coords][:8])
_wk85=min((a for a in AR if a['k']=='walk'),key=lambda a:a['g'].distance(Point(5870,10922)))['g']
for a in AR:
    if a['k']=='water' and a['g'].distance(Point(5870,10922))<4 and a['g'].area<3000:
        g=a['g'].buffer(0).difference(_wk85.buffer(.05));a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
