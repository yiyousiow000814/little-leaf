# 东口：街头 14 米 + 环镇路 Z 7091.5–7135 的路面和线。高：西边不动，东边 = 小叶车站第 5 版的路缘，中间直线过渡
exec(open('/tmp/x/pk/eastan.py').read())
import csv
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as cdt
ZA,ZB=7091.5,7135.
E_=np.array([[float(c) for c in r[:4]] for r in list(csv.reader(open('/tmp/x/st5/环镇路接路缘.csv',encoding='utf-8-sig')))[1:]])
xw=lambda z:float(np.interp(z,E_[:,0],E_[:,1]));xe=lambda z:float(np.interp(z,E_[:,0],E_[:,2]));yn=lambda z:float(np.interp(z,E_[:,0],E_[:,3]))
ASPH=(2,3,12,21,22,23,24);A=[k for k in range(len(T)) if I[k] in ASPH and T[k][:,1].mean()<72 and abs(T[k][:,0].mean()-9281)<20]
tt=STRtree(polygons(T[A][:,:,[0,2]]))
def old(x,z):
  r=[]
  q=tt.query(Point(x,z),predicate='dwithin',distance=.12)
  for k in q:
    t=T[A[k]];n=np.cross(t[1]-t[0],t[2]-t[0])
    if abs(n[1])<1e-3:continue
    r.append(float(t[0,1]-(n[0]*(x-t[0,0])+n[2]*(z-t[0,2]))/n[1]))
  return float(np.median(r)) if r else None
Zs=np.arange(7086,7141,.5);DZ=np.array([yn(z)-(old(xe(z)-.15,z) or yn(z)) for z in Zs])
_a0=np.array(at(14.,0.));_au=np.array(at(13.,0.))-_a0;_au/=np.linalg.norm(_au);_av=np.array(at(14.,1.))-_a0
_va=np.concatenate([np.array(p['v']).reshape(-1,3) for p in json.load(open('/tmp/g/v/geo_a.json'))['parts'] if p['name']=='road'])
_d=(_va[:,[0,2]]-_a0)@_au;_m=abs(_d)<.03;_o=np.argsort((_va[_m][:,[0,2]]-_a0)@_av);_vv=((_va[_m][:,[0,2]]-_a0)@_av)[_o];_vy=_va[_m][_o][:,1];print('街头接缝',len(_vv),_vv.min().round(2),_vv.max().round(2))
def y(x,z):
  r=y0(x,z);p=np.array([x,z])-_a0;d=float(p@_au)
  if d<1.6:
    k=min(1,max(0,(1.6-d)/1.5));r=r*(1-k)+k*(float(np.interp(p@_av,_vv,_vy))-(.006 if d<-.03 else 0))
  return r
def y0(x,z):
  o=old(x,z)
  if o is None:
    for d in(.2,.4,.7,1.):
      c=[old(x+a*d,z+b*d) for a,b in((-1,0),(1,0),(0,1),(0,-1))];c=[q for q in c if q is not None]
      if c:o=float(np.mean(c));break
  a=xw(z);w=min(1,max(0,(x-a)/(xe(z)-a)));e=min(1,max(0,(z-ZA)/1.5),max(0,(ZB-z)/1.5))
  f=min(1,max(0,z-(ZA-OV))/1.4,max(0,(ZB+OV)-z)/1.4)*(1 if z<ZA+1 or z>ZB-1 else max(0,1-min(z-ZA-1,ZB-1-z)/1.)) if x>a-.5 else 0
  return o+w*e*float(np.interp(z,Zs,DZ))+.003+.011*f
P_=unary_union([shapely.Polygon(t[:,[0,2]]).buffer(.01) for t in T[A] if shapely.Polygon(t[:,[0,2]]).area>1e-3]).buffer(.03).buffer(-.04)
OV=3.
RING=Polygon([(xw(z)-12,z) for z in(ZA-OV,ZB+OV)]+[(xe(z)+.03,z) for z in np.arange(ZB+OV,ZA-OV-.01,-.25)])
ST=Polygon([at(s,v) for s,v in((14.2,-13),(14.2,13),(-14,13),(-14,-13))])
pv=unary_union([shapely.Polygon(np.array(p['v']).reshape(-1,3)[i:i+3][:,[0,2]]) for p in json.load(open('/tmp/x/pk/orig/geo_a.json'))['parts'] if p['name']=='road' for i in range(0,len(p['v'])//3,3)])
R=P_.intersection(unary_union([RING.intersection(box(9277,7080,9300,7140)),ST])).difference(ST.buffer(0).intersection(box(0,0,0,0)))
R=R.difference(Polygon([at(s,v) for s,v in((14.08,-20),(14.08,20),(60,20),(60,-20))]));R=max(getattr(R,'geoms',[R]),key=lambda g:g.area);R=Polygon(R.exterior)
print('面积',round(R.area,1),[round(q,2) for q in R.bounds],'高差',DZ.min().round(3),DZ.max().round(3))
parts={}
def emit(n,g,c,k,lift,step):
  V=[];U=[]
  b=g.bounds
  for i in np.arange(math.floor(b[0]/step)*step,b[2],step):
    for j in np.arange(math.floor(b[1]/step)*step,b[3],step):
      q=g.intersection(box(i,j,i+step,j+step))
      for h in getattr(q,'geoms',[q]):
        if h.geom_type!='Polygon' or h.area<1e-5:continue
        for t in cdt(h).geoms:
          p=np.array(t.exterior.coords)[:3]
          a_,b_=p[1]-p[0],p[2]-p[0]
          if a_[0]*b_[1]-a_[1]*b_[0]<0:p=p[::-1]
          for x,z in p:V+=[round(x,4),round(y(x,z)+lift,4),round(z,4)];U+=[round(x,3),round(z,3)]
  o=parts.setdefault((n,c,k),([],[]));o[0].extend(V);o[1].extend(U)
import functools
y=functools.lru_cache(None)(y)
mix=lambda t:'#%02x%02x%02x'%tuple(round(a+(b-a)*t) for a,b in zip((0x8b,0x8f,0x92),(0xab,0xae,0xa8)))
emit('road',R.intersection(box(0,ZA,1e5,ZB)),'#8b8f92',1,0.,1.)
for q in range(5):
  for lo in(ZA-.6*q-.6,ZB+.6*q):emit('road',R.intersection(box(0,lo,1e5,lo+.6)),mix((q+.5)/5),1,0.,.6)
# 线：旧的那几条照搬（中线、斑马线、停车线），压到新路缘下面的去掉；街头 14 米是路口，不画线
i6=[t for t,i in zip(T,I) if i==6];KEEP=R.buffer(-.12)
L=unary_union([shapely.Polygon(t[:,[0,2]]).buffer(.004) for t in i6 if t[:,0].mean()>9279.5 and shapely.Polygon(t[:,[0,2]]).area>1e-4])
L=[g.simplify(.012) for g in getattr(L,'geoms',[L])];out=[]
for g in L:
  a=g.minimum_rotated_rectangle;c=np.array(a.exterior.coords);w=min(np.linalg.norm(c[1]-c[0]),np.linalg.norm(c[2]-c[1]))
  if not R.intersects(g) or g.area<.08 or xe(g.centroid.y)-g.centroid.x<.1:continue
  q=a.intersection(KEEP);print('线',[round(x,2) for x in g.centroid.coords[0]],'宽',round(float(w),2),'留',round(q.area/a.area,2))
  if q.area>.45*a.area or w<.45 and q.area>.05:out.append(q)
LN=unary_union(out);emit('line',LN,'#f1efe6',0,.021,1.)
# 安全岛的两头：矮台 0.96×1.54 米，高 12 厘米，朝车那一头是半圆；已经往西 0.5 米
for x0,x1,z0,z1,d in((9285.08,9286.04,7123.94,7125.48,1),(9284.76,9285.72,7128.92,7130.46,-1)):
  c=(x0+x1)/2;r=(x1-x0)/2;N_=Point(c,z0+r if d>0 else z1-r).buffer(r,quad_segs=8).union(box(x0,z0+r if d>0 else z0,x1,z1 if d>0 else z1-r)).buffer(-.03).buffer(.03)
  emit('medkerb',N_,'#b9ad99',0,.12,1.)
  C_=list(shapely.segmentize(N_.exterior,.4).coords);V,U=parts.setdefault(('medside','#9f9482',9),([],[]));l=0.
  for a,b in zip(C_,C_[1:]):
    e=math.dist(a,b);A0,A1,B0,B1=[(round(p[0],4),round(y(*p)+h,4),round(p[1],4)) for p,h in((a,-.05),(a,.12),(b,-.05),(b,.12))]
    for t,u in((A0,(l,0)),(B0,(l+e,0)),(B1,(l+e,.17)),(A0,(l,0)),(B1,(l+e,.17)),(A1,(l,.17))):V+=t;U+=[round(q,3) for q in u]
    l+=e
json.dump(dict(R=list(R.exterior.coords)),open('/tmp/x/v6/z_edge.json','w'))
# 旧面、旧线拿掉；两处安全岛头往西 0.5；红绿灯搬；地面低 11 厘米
er=[dict(p=[list(c) for c in R.intersection(box(0,ZA,1e5,ZB)).buffer(.0).exterior.coords[:-1]],y0=-.45,y1=.24)]
gr=[]
for x in range(9262,9296):
  for z in range(7087,7140):
    if R.buffer(.9).contains(Point(x,z)):
      p=shapely.ops.nearest_points(R,Point(x,z))[0];gr.append([x,z,round(y(round(p.x,2),round(p.y,2))-.115,3)])
have={(q[0],q[1]) for q in gr};_H={(a,b):c for a,b,c in json.load(open('/tmp/g/v/east.json'))['h']}      # 车站新人行道底下：旧地面有一处高过石板，一起压低
for z in range(7092,7135):
  for x in range(int(xe(z))+1,9296):
    if (x,z) not in have and (x,z) in _H:gr.append([x,z,round(_H[x,z]-.25,3)])
isl=[[9286.05,7124.7,1.15],[9285.9,7129.7,1.15]]
mv=[[a,b,r,-.5,0.,0.] for a,b,r in isl]+[[9292.9,7125.,.9,-2.45,0.,0.]]
ert=dict(p=[[round(xe(q)+.0,3),q] for q in np.arange(7073.,7157.1,2.)]+[[9297.3,7157],[9297.3,7073.]],y0=-1.6,y1=.46,st=1)
th=dict(er_test=[ert],hedge=[],lamp=[],car=[],er=er,newline=[],ground=gr,mv=mv,lift=dict(p=[]),dy={},sig=[],oldsig=[],patch=[],over=[],vans=[],nodes=[],cars=[],bus=[],q=[])
json.dump(dict(parts=[dict(name=n,c=c,k=k,v=v,u=u) for (n,c,k),(v,u) in parts.items()],things=th),open('/tmp/g/v/geo_z.json','w'))
# 查：接边差多少、坡多大
g=[abs(y(*c)-(old(*c) or y(*c))) for c in [R.exterior.interpolate(d).coords[0] for d in np.arange(0,R.length,.5)] if xe(c[1])-c[0]>.3]
print('接旧路的边最多差',round(max(g),3),'地面点',len(gr),'三角',{k[0]:len(v[0])//9 for k,v in parts.items()})
for x in(9281.5,9284,9287,9289.5):print(x,[round((y(x,z+1)-y(x,z))*100,1) for z in range(7092,7134,2)])
print('横坡',[(z,round((yn(z)-y(xw(z)+.3,z))/(xe(z)-xw(z))*100,1)) for z in range(7093,7134,4)])
