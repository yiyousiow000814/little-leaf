# 小叶镇: all its asphalt has one tone; rows of stones that lie inside one paving go
_C=Point(8755,7080).buffer(1300)
_mv=[g for g in S['m'][3] if g.intersects(_C)];_mi={id(g) for g in _mv};S['m'][3]=[g for g in S['m'][3] if id(g) not in _mi];_fo=[g for g in S['m'][4] if g.intersects(_C)];_fi={id(g) for g in _fo}
_u=unary_union([g.buffer(.02) for g in _mv+_fo]).buffer(-.02);_new=[q for q in getattr(_u,'geoms',[_u]) if q.geom_type=='Polygon'];S['m'][4]=[g for g in S['m'][4] if id(g) not in _fi]+_new
_all=[(k,g) for k in S['m'] for g in S['m'][k] if g.intersects(_C)];_at=STRtree([g for _,g in _all]);_out=set()
for g in S['bo']:
    if g.length<2 or not g.intersects(_C): continue
    c=g.interpolate(.5,normalized=True);a,b=g.coords[0],g.coords[-1];h=math.dist(a[:2],b[:2]) or 1;n=(-(b[1]-a[1])/h,(b[0]-a[0])/h);v=[next((_all[int(i)][0] for i in _at.query(Point(c.x+n[0]*t,c.y+n[1]*t),predicate='within')),None) for t in(2,-2)]
    if v[0]==v[1]==4: _out.add(id(g))
S['bo'][:]=[g for g in S['bo'] if id(g) not in _out];print('one tone: pieces',len(_mv),'joined to',len(_new),'rows out',len(_out))
