import json,math
r='m740/docs/design/world/codex/灯河港/地图/'
R=[f for f in json.load(open(r+'道路.geojson'))['features'] if f['properties'].get('name')=='灯河步道'][0]['geometry']['coordinates']
R=[p[:2] for p in R]
F=json.load(open(r+'地块.geojson'))['features']
X0,X1=23500,23800
def dist(p,L):
  b=1e9
  for a,c in zip(L,L[1:]):
    dx,dy=c[0]-a[0],c[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)));b=min(b,math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy))
  return b
def dens(L,s=3.):
  o=[L[0]]
  for a,c in zip(L,L[1:]):
    n=max(1,round(math.dist(a,c)/s))
    o+=[[a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n] for k in range(1,n+1)]
  return o
def off(L,d):
  o=[]
  for i,p in enumerate(L):
    a=L[max(0,i-1)];c=L[min(len(L)-1,i+1)];l=math.dist(a,c);o.append([p[0]-(c[1]-a[1])/l*d,p[1]+(c[0]-a[0])/l*d])
  return o
W=[f for f in F if f['properties']['kind']=='canalw']
from shapely.geometry import shape,box,LineString,Polygon
from shapely.ops import unary_union
g=unary_union([shape(f['geometry']).buffer(0) for f in W]).intersection(box(X0,13060,X1,13230)).simplify(.05)
gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
print([ (round(q.area),len(q.exterior.coords),len(q.interiors)) for q in gs])
ring=[]
D=dens([p for p in R if X0-80<p[0]<X1+80],3.)
D=[p for p in D if X0<=p[0]<=X1]
# canal edge toward the street
from shapely.geometry import Point
B=unary_union([q.exterior for q in gs])
par=[]
for p in off(D,-4.3):
  n=B.interpolate(B.project(Point(p)));l=math.dist((n.x,n.y),p);par.append([n.x+(n.x-p[0])/l*1.25,n.y+(n.y-p[1])/l*1.25])
print([round(math.dist(a,b),1) for a,b in zip(par,D)][::8])
json.dump(dict(canal=[[list(c) for c in q.exterior.coords[:-1]] for q in gs],par=par,road=D,level=6.45,k1=off(D,-4.3),k2=off(D,4.3)),open('g/night/quay.json','w'))
