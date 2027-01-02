# wider streets too: bus stops that stand exactly opposite each other are set tail to tail; then the things round them give way again
exec(open('/tmp/h/list61.py').read().replace("abs(o)>7.5","abs(o)>9.1"))
exec(open('/tmp/h/list64.py').read())
exec(open('/tmp/h/list65.py').read())
for a in AR:
    if a['k']=='plaza' and a['g'].distance(Point(9066,7153))<1 and a['g'].area<3000:
        r=[g for v in S['m'].values() for g in v if g.intersects(a['g'])];g=a['g'].difference(unary_union(r));a['g']=max(getattr(g,'geoms',[g]),key=lambda z:z.area);print('plaza off the street',round(a['g'].area))
