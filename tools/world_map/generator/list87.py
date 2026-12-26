# the landing stage of the reed boats joins the boardwalk
_b87=[a for a in AR if a['k']=='boardwalk' and a['g'].area<120 and a['g'].distance(Point(4339,9700.5))<1.5]
if len(_b87)==2:
    g=unary_union([a['g'].buffer(.6,join_style=2) for a in _b87]).buffer(-.6,join_style=2);AR.remove(_b87[1]);_b87[0]['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area);print('landing stage joined',round(g.area),g.geom_type)
