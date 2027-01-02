# the landing stage of the reed boats: a full plank, not a crack, between pier and stage
a=min((a for a in AR if a['k']=='boardwalk' and a['g'].area<140),key=lambda a:a['g'].distance(Point(4339,9700.6)));g=unary_union([a['g'],Polygon([(4336.6,9699),(4339.6,9699.4),(4339.4,9701.5),(4336.4,9701.5)])]);a['g']=g;print('landing stage',g.geom_type,round(g.area))
