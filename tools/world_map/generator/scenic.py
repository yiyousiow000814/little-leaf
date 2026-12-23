# orchard valley and the old town's vineyard: uneven plots that share their edges, rows that follow the slope
road_index();_sr=rng_(818)
def plots(A,cell,kinds,seed,gap=2.6,ang=None):
    r=rng_(seed);x0,y0,x1,y1=A.bounds;P=[Point(x0+i*cell+r.uniform(-.36,.36)*cell,y0+j*cell*.82+r.uniform(-.3,.3)*cell) for i in range(int((x1-x0)/cell)+2) for j in range(int((y1-y0)/cell/.82)+2)];o=[]
    ob=unary_union([b['g'].buffer(9) for b in blds if b['g'].distance(A)<5]+[q['l'].buffer(q['w']/2+3) for q in roads if q['l'].intersects(A) and q['c']!='ghost']+[q['l'].buffer(9) for q in rails if q['l'].intersects(A)]+[a['g'].buffer(3) for a in areas if a['k']!='urban' and a['g'].intersects(A)]+[g for g in RES if g.intersects(A)]+[WATER.intersection(A.buffer(50)).buffer(12)])
    for v in voronoi_diagram(MultiPoint(P)).geoms:
        for g in _sq(v.intersection(A).difference(ob).buffer(-gap-3).buffer(3),650):
            c=g.centroid;gx=slp(c.x,c.y);h=[hz(c.x+20*math.cos(t),c.y+20*math.sin(t)) for t in np.arange(0,6.28,.392)];up=int(np.argmax(h))*.392 if gx>.03 else r.uniform(0,3);area(r.choice(kinds),g.simplify(.5),a=up+math.pi/2);o.append(g)
    return o
exec(open('/tmp/h/orchards.py').read())
_v=next(p for p in pois if p['n']=='葡萄园');_x,_y=_v['x'],_v['y'];areas[:]=[a for a in areas if a['k']!='vine']
_o=plots(blob([(_x+a,_y+b) for a,b in((-190,-50),(-60,-90),(130,-70),(230,10),(170,120),(10,150),(-150,90))]),84,('vine',),9);print('vine plots',len(_o))
for a,b in((-30,190),(40,190),(-90,170),(0,-20)):
    g=rect(_x+a,_y+b,46,30,.15)
    if LP.contains(g) and not hits_road(g) and not OCC.hit(g) and not WP.intersects(g):
        areas[:]=[q for q in areas if not(q['k']=='vine' and q['g'].intersects(g.buffer(3)))];area('court',g,a=.15);bld([(*off(_x+a,_y+b,.15,-8,-4),24,12,.15,'gable','#a86a55')],'ware','酿酒的石屋')['use']='酒窖';[pt('barrel',*off(_x+a,_y+b,.15,8+i%4*3,2+i//4*3)) for i in range(8)];pt('cart',*off(_x+a,_y+b,.15,-10,9));wayto(*off(_x+a,_y+b,.15,0,-15),500);break
