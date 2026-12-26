# the water as it is drawn: rivers, brooks and lakes out of a finished build -> water152.pkl
import json,pickle,sys
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
j=json.load(open(sys.argv[1]))
def dec(f):
    x=y=0;o=[]
    for i in range(0,len(f)-1,2): x+=f[i];y+=f[i+1];o.append((x/10,y/10))
    return o
o=[]
for k in('rivers','lakes'):
    for p in j[k]:
        r=[dec(q) for q in p if len(q)>5]
        if r and len(r[0])>2: g=Polygon(r[0],r[1:]).buffer(0);o+=[v for v in getattr(g,'geoms',[g]) if v.area>1]
# long rivers cut up so that they are quick to ask
c=[]
import shapely
for g in o:
    x0,y0,x1,y1=g.bounds
    if (x1-x0)*(y1-y0)<9e4: c.append(g);continue
    x=x0
    while x<x1:
        y=y0
        while y<y1:
            q=shapely.clip_by_rect(g,x,y,x+300,y+300)
            c+=[v for v in getattr(q,'geoms',[q]) if v.geom_type=='Polygon' and v.area>.5];y+=300
        x+=300
print(len(o),len(c));T=STRtree(c)
for q in((10092,8345),(16243,12440),(16280,12452),(3453,9072)): print(q,[round(c[int(i)].distance(Point(q)),1) for i in T.query(Point(q),predicate='dwithin',distance=8)])
pickle.dump(c,open('/tmp/bt/water152.pkl','wb'))
