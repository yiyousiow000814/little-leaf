import pickle,math,json,numpy as np
from shapely.geometry import Point,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
W=pickle.load(open('/tmp/bt/w367.pkl','rb'))
out=[]
for x,y in((14452.68,2925.6),(14460.6,2918.9),(2167.1,6287.5),(6632.31,1160.04)):
    c=min((p for p in W['pts'] if p[0].startswith('car')),key=lambda p:math.dist(p[1:3],(x,y)));P=Point(x,y)
    wk=unary_union([a['g'] for a in W['areas'] if a['k'] in('walk','tact') and a['g'].distance(P)<8]+[r['l'].buffer(r['w']/2+(r.get('sw') or 0)) for r in W['roads'] if r['l'].distance(P)<12])
    bl=unary_union([b['g'] for b in W['blds'] if b['g'].distance(P)<9]);ln=[(l['k'],l['l']) for l in W['lines'] if l['l'].distance(P)<6]
    oc=unary_union([Point(p[1:3]).buffer(1.15) for p in W['pts'] if p[0].startswith('car') and p is not c and math.dist(p[1:3],(x,y))<8] or [Point(0,0)])
    print(c,[a['k'] for a in W['areas'] if a['g'].distance(P)<.6],[(k,round(l.distance(P),1)) for k,l in ln]);best=None
    f=unary_union([l for k,l in ln]) if ln else Point(0,0)
    for da in np.radians(np.arange(-30,31,5)):
        R=rotate(box(-1.85,-.88,1.85,.88),c[3]+da,origin=(0,0),use_radians=True)
        for u in np.arange(-1.6,1.61,.1):
            for v in np.arange(-1.6,1.61,.1):
                g=translate(R,c[1]+u,c[2]+v)
                a=g.intersection(wk).area;
                if a>.03 or bl.distance(g)<.2 or oc.distance(g)<.1: continue
                fx=g.intersection(f).length
                e=abs(u)+abs(v)+abs(da)*1.5+fx*3
                if best is None or e<best[0]: best=(e,round(c[1]+u,2),round(c[2]+v,2),round(c[3]+da,3),round(fx,2))
    print('->',best)
for x,y in((23787.6,13037.6),(23554.8,13117.2)):
    print(x,y,[(q[0],[round(v,2) for v in q[1:]]) for q in W['pts'] if math.dist(q[1:3],(x,y))<9],[(r.get('n'),r['c'],r['w'],r.get('sw'),round(r['l'].distance(Point(x,y)),1)) for r in W['roads'] if r['l'].distance(Point(x,y))<9])
