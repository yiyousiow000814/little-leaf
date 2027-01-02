# 把第五版那一块（灯火巷、广场、匠人巷）接进 102.4 到 262 米这一段
import json
exec(open('/tmp/x/base.py').read())
from shapely.geometry import box
import shapely
from shapely.ops import unary_union
Z=unary_union([box(172,-80,262,-8.05),box(172,8.05,216,40)])
A=json.load(open('/tmp/x/v6/geo5b.json'));B=json.load(open('/tmp/g/v/geo_b.json'));a,b=A['things'],B['things']
inz=lambda x,z:Z.covers(Point(*sv((x,z))))
def clip(E,f):
  o=[]
  for e in E:
    g=f(back(Polygon([p[:2] for p in e['p']]).buffer(0)))
    for h in getattr(g,'geoms',[g]):
      if h.geom_type=='Polygon' and h.area>.02:
        q=dict(e);q['p']=[[float(x) for x in c] for c in atA(shapely.segmentize(h,3.).exterior.coords[:-1])];o.append(q)
  return o
b['er']=clip(a['er'],lambda g:g.intersection(Z))+clip(b['er'],lambda g:g.difference(Z))
for k,i,j in(('ground',0,1),('dy',0,1),('mv',0,1),('sig',0,2),('oldsig',0,1),('hedge',0,2)):
  b[k]=[q for q in a.get(k,[]) if inz(q[i],q[j])]+[q for q in b.get(k,[]) if not inz(q[i],q[j])]
for k in('lift','cars','patch','over','vans','nodes','bus','q','zm'):
  if k in a:b[k]=a[k]
B['parts']+=A['parts'];import os;json.dump(B,open('/tmp/g/v/_geo_b.json','w'));os.replace('/tmp/g/v/_geo_b.json','/tmp/g/v/geo_b.json');print('合',len(B['parts']),{k:len(v) for k,v in b.items() if hasattr(v,'__len__')})
