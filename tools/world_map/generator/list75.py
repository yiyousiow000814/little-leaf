# 星川球场: the pitch was a square; five-a-side pitches are oblong, 36 x 24 m
for a in AR:
    if a['k']=='turf' and a['g'].distance(Point(25209.4,11150))<1 and a['g'].area<700: a['g']=box(25189.4,11136,25225.4,11160);a['a']=0;print('pitch 36 x 24')
