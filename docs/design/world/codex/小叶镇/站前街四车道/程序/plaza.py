# 把 part_b 里跟钟楼铺地重叠的石板分出来（名字 plaza，默认不显示），免得两层闪
import re,io,contextlib
src=open('/tmp/x/pk/ov.py').read().split("for n in('sq'")[0].replace("/tmp/g/v/geo_b.json","/tmp/x/pk/geo_b_before_plaza.json")
exec(src)
from shapely import constrained_delaunay_triangles as cdt
U=shapely.union_all(shapely.polygons(T[:,:,[0,2]]),grid_size=.001).buffer(.02).buffer(-.02)
U=shapely.union_all([shapely.Polygon(q.exterior) for q in getattr(U,'geoms',[U]) if q.area>.5]);print('钟楼铺地',round(U.area,1))
shapely.prepare(U)
out=[]
for p in g['parts']:
  if p['name']!='sq':out.append(p);continue
  V=np.array(p['v']).reshape(-1,3,3);Q=np.array(p['u']).reshape(-1,3,2);A=([],[]);B=([],[])
  for t,u in zip(V,Q):
    P_=shapely.Polygon(t[:,[0,2]])
    if P_.area<1e-6:
      (B if U.covers(shapely.Point(t[:,[0,2]].mean(0))) else A)[0].append(t);(B if U.covers(shapely.Point(t[:,[0,2]].mean(0))) else A)[1].append(u);continue
    if U.covers(P_):B[0].append(t);B[1].append(u);continue
    if not U.intersects(P_):A[0].append(t);A[1].append(u);continue
    M=np.linalg.inv(np.c_[t[:,[0,2]],np.ones(3)])
    for D,geo in((A,P_.difference(U)),(B,P_.intersection(U))):
      for k in getattr(geo,'geoms',[geo]):
        if k.geom_type!='Polygon' or k.area<1e-5:continue
        for r in cdt(k).geoms:
          c=np.array(r.exterior.coords)[:3];w=np.c_[c,np.ones(3)]@M
          D[0].append(np.c_[c[:,0],w@t[:,1],c[:,1]]);D[1].append(w@u)
  for nm,D in(('sq',A),('plaza',B)):
    out.append(dict(p,name=nm,v=np.array(D[0]).round(4).ravel().tolist(),u=np.array(D[1]).round(4).ravel().tolist()));print(nm,len(D[0]))
g['parts']=out;json.dump(g,open('/tmp/x/pk/geo_b_plaza.json','w'))
