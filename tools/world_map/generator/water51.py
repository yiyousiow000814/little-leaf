import json,pickle
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
j=json.load(open('/tmp/h/site/world.json'))
def dec(f):
    x=y=0;o=[]
    for i in range(0,len(f)-1,2): x+=f[i];y+=f[i+1];o.append((x/10,y/10))
    return o
def pol(p):
    r=[dec(q) for q in p if len(q)>5]
    return Polygon(r[0],r[1:]).buffer(0) if r and len(r[0])>2 else Polygon()
L=unary_union([pol(p) for p in j['land']]);R=unary_union([pol(p) for p in j['rivers']]);K=unary_union([pol(p) for p in j['lakes']])
print(L.area,R.area,K.area,L.bounds)
S=box(0,0,28000,17600).difference(L);pickle.dump(unary_union([S,R,K]),open('water51.pkl','wb'))
