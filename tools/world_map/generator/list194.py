# five breaks in paths closed
def _add(line,w,cut=True):
    l=LineString(line);s=l.buffer(w/2,cap_style=2,join_style=1);o=[u for u in S['w']+[v for q in S['m'].values() for v in q] if u.intersects(s)]
    if o: s=s.difference(unary_union(o))
    s=max(getattr(s,'geoms',[s]),key=lambda u:u.area);i=max(range(len(S['f'])),key=lambda i:S['f'][i].buffer(.15).intersection(s).area);g=unary_union([S['f'][i],s.buffer(.06)]).buffer(.05).buffer(-.05);S['f'][i]=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
_add([(14313,7707.2),(14317.1,7708.6),(14319.5,7709),(14322,7709)],3.0)
_add([(22078,6269.7),(22084,6269.2),(22090,6268.6)],1.9)
# 雪笠村: the ragged lower edge of the path at the threshing lane
_q=Polygon([(22053.4,6248.2),(22056.6,6248.0),(22060.6,6247.3),(22061.5,6249.8),(22053.4,6250.2)])
for i,u in enumerate(S['f']):
    if u.distance(Point(22057,6248.6))<.5 and u.intersects(_q): g=u.difference(_q);S['f'][i]=max(getattr(g,'geoms',[g]),key=lambda v:v.area)
# 小叶镇 (9181,6727): a crescent of grass inside the pavement
_h=Point(9181,6727).buffer(3.4)
for i,u in enumerate(S['w']):
    if u.distance(Point(9176,6727))<.1 and u.geom_type=='Polygon':
        k=[h for h in u.interiors if not(Polygon(h).area<12 and Polygon(h).intersects(_h))]
        if len(k)<len(u.interiors): S['w'][i]=Polygon(u.exterior,k);print('crescent closed')
print('breaks closed')
