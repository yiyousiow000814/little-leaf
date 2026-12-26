# 验风避险屋: the path reaches the wall
P=Point(19710.6,7802.5);i=min(range(len(S['f'])),key=lambda j:S['f'][j].distance(P));S['f'][i]=unary_union([S['f'][i],LineString([(19710.6,7803.2),(19710.2,7798.35)]).buffer(1.1,cap_style=2)]).buffer(.5).buffer(-.5);print(S['f'][i].area)
