# 茶坡: the way to the back of the fenced bins goes, the garden way runs into the yard
_p=Point(11314,8428);n=0
for r in RD:
    if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(11307.9,8436.7))<.3 and 17<r['l'].length<19.5: r['gone']=1;n+=1
r=next(r for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(11307.0,8404.6))<.3 and 31<r['l'].length<33.5);r['l']=LineString([(11307.0,8404.6),(11307.9,8439.4)])
_f=[i for i,g in enumerate(S['f']) if abs(g.area-143.6)<1 and g.distance(_p)<9];print('bins way',n,len(_f))
for i in _f: g=S['f'][i].intersection(r['l'].buffer(1.55));S['f'][i]=max(getattr(unary_union([g,LineString([(11307.6,8430),(11307.9,8439.4)]).buffer(1.5,cap_style=2)]),'geoms',[unary_union([g,LineString([(11307.6,8430),(11307.9,8439.4)]).buffer(1.5,cap_style=2)])]),key=lambda v:v.area)
