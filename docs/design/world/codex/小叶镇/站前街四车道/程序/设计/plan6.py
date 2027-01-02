# 站前街整条街的平面（s,v）。s=从东头往西的米数，v=离中线的米数，北为正。往西的车走 v<0，往东的走 v>0，靠左开
import sys,os,pickle,math,functools
exec(open('/tmp/x/base.py').read())
MED,C_,D__,E_,K_=1.05,1.3,4.35,7.4,8.0
A0,A1=14.,LEN-14.
Cc=lambda g:getattr(g,'geoms',[g])
def rng_(f):
  g=shape(f['geometry']);return g.distance(A)<48
_pk='/tmp/x/v6/base.pkl'
if os.path.exists(_pk):PAV0,ROAD0,LANDS,HOUSE,OBJ=pickle.load(open(_pk,'rb'))
else:
  fw=Polygon([at(s,-44) for s in np.arange(0,LEN,2)]+[at(s,44) for s in np.arange(LEN,0,-2)]).buffer(0)
  PAV0=[];ROAD0=[];LANDS=[];HOUSE=[];OBJ=[]
  for f in load('路面'):
    if not rng_(f):continue
    g=shape(f['geometry']).buffer(0).intersection(fw)
    for q in Cc(g):
      if q.geom_type=='Polygon' and q.area>.01:(PAV0 if '人行道' in f['properties']['material'] else ROAD0).append((f['properties']['material'],back(q).buffer(0)))
  for f in load('地块'):
    if rng_(f):
      for q in Cc(shape(f['geometry']).buffer(0).intersection(fw)):
        if q.geom_type=='Polygon':LANDS.append((f['properties']['kind'],back(q).buffer(0)))
  for f in load('房子'):
    if rng_(f):
      g=shape(f['geometry']).buffer(0).intersection(fw)
      for q in Cc(g):
        if q.geom_type=='Polygon' and q.area>1:HOUSE.append((f['properties'].get('id'),back(q).buffer(0)))
  for i,f in enumerate(load('小物件')):
    c=f['geometry']['coordinates'][:2]
    if A.distance(Point(c))<32:
      a=svA([c])[0];OBJ.append((i,f['properties']['kind'],float(a[0]),float(a[1]),f['properties'].get('angle',0)))
  pickle.dump((PAV0,ROAD0,LANDS,HOUSE,OBJ),open(_pk,'wb'))
HU=unary_union([g for _,g in HOUSE])
GR=unary_union([g for k,g in LANDS if k in('garden','jgarden','yard','park','grass','court','field')])
# ---- 巷口：名字, 边, 大街上的 s, 种类（岛=有等候岛；灯=红绿灯；小=小巷）
MOUTH=[('河岸路',-1,58.9,'岛',9.),('早市街',1,81.7,'岛',9.),('匠人巷',1,184.5,'岛',9.),('灯火巷',-1,202.9,'岛',9.),('旧楼巷',1,293.4,'岛',9.),('菜篮巷',-1,355.9,'小',5.),('小巷494',-1,494.4,'小',5.),('学堂坡',1,563.1,'岛',9.),('公园路',-1,628.3,'灯',9.),
 ('小巷708',-1,708.3,'小',5.),('小巷746',-1,746.4,'小',5.),('小巷751',1,751.3,'小',5.),('小巷812',1,812.3,'小',5.),('小巷821',-1,821.3,'小',5.),('小巷868',1,868.7,'灯',5.),('林边小路',-1,869.7,'灯',9.),('小巷934',-1,934.3,'小',5.),('小巷962',1,962.,'小',5.),('小巷988',-1,988.5,'小',5.),('小巷1046',-1,1046.6,'小',5.)]
MT=[]
for n,sg,s0,k,R_ in MOUTH:
  best=None
  for f in roads:
    c=f['geometry']['coordinates'];q=f['properties']
    if c is axis or q.get('name') in('环镇路','西大路'):continue
    L=LineString(c)
    if A.distance(L)>1.5:continue
    p=[L.interpolate(t).coords[0] for t in np.arange(0,min(L.length,4000),.5)];p=[x for x in p if A.distance(Point(x))<46]
    if len(p)<4:continue
    w=svA(p);w=w[w[:,1]*sg>.0]
    if len(w)<4:continue
    i=np.argmin(np.abs(np.abs(w[:,1])-8));e=abs(w[i,0]-s0)
    if e<4 and (best is None or e<best[0]):best=(e,w[np.argsort(np.abs(w[:,1]))],q['width'])
  _,w,wd=best;a=np.abs(w[:,1]);ax=(lambda x,a=a,w=w:float(np.interp(x,a,w[:,0])))
  top=min(34.,float(a[-1]));AX=LineString([(ax(x),sg*x) for x in np.arange(0,top+.1,1.)])
  st=AX.buffer(wd/2,cap_style='flat');mb=box(s0-60,0 if sg>0 else -8,s0+60,8 if sg>0 else 0)
  U=unary_union([st,mb]).buffer(R_,quad_segs=32).buffer(-R_,quad_segs=32);J=U.difference(box(-50,-8,1200,8)).intersection(box(s0-60,-top,s0+60,top)).buffer(-.02).buffer(.02)
  J=unary_union([J.intersection(box(ax(x)-25,min(sg*x,sg*(x+1)),ax(x)+25,max(sg*x,sg*(x+1)))) for x in np.arange(7.5,top,1.)]).buffer(.01);J=max(Cc(J),key=lambda g:g.area)
  m=dict(n=n,sg=sg,s=s0,k=k,w=wd,ax=ax,top=top,J=J,AX=AX,R=R_,isl=None)
  if k=='岛':
    reg=box(s0-60,min(8*sg,top*sg),s0+60,max(8*sg,top*sg));land=[g for g in Cc(reg.difference(U)) if g.area>5];lo=min(land,key=lambda g:g.centroid.x);hi=max(land,key=lambda g:g.centroid.x)
    we=dict(lo=4.2,hi=4.2);we['hi' if sg>0 else 'lo']=4.5
    lo2=lo.union(box(s0-90,min(8*sg,top*sg),lo.bounds[0]+1,max(8*sg,top*sg)));hi2=hi.union(box(hi.bounds[2]-1,min(8*sg,top*sg),s0+90,max(8*sg,top*sg)))
    core=J.difference(lo2.buffer(we['lo'],quad_segs=32)).difference(hi2.buffer(we['hi'],quad_segs=32)).intersection(box(0,8.45 if sg>0 else -60,1200,60 if sg>0 else -8.45))
    if not core.is_empty:
      core=max(Cc(core),key=lambda g:g.area);i=core.buffer(-.72).buffer(.72,quad_segs=12)
      if not i.is_empty and max(Cc(i),key=lambda g:g.area).area>6:m['isl']=max(Cc(i),key=lambda g:g.area)
    m['core']=core
  MT.append(m)
# 灯火巷、匠人巷用第五版点过头的
# ---- 斑马线、巴士站、掉头、路口
ZEB=[42.,104.2,169.,279.1,368.8,438.9,585.,646.,696.4,762.5,855.,921.6,1037.];ZSIG=[169.,438.9,646.,855.]
BUS=[(116.5,130.,-1,'巴士'),(139.5,153.,1,'巴士'),(400.,413.5,-1,'巴士'),(407.,420.5,1,'巴士'),(663.5,677.,1,'巴士'),(783.,796.5,-1,'巴士'),(950.,963.5,-1,'巴士'),(893.,906.5,1,'巴士'),(230.5,243.5,1,'大巴'),(465.5,478.5,-1,'大巴')]
def bayp(a,b,sd,k=None):
  i,o=(a-9.5,b+8.) if sd<0 else (b+9.5,a-8.);e=(i,a,b,o) if sd<0 else (i,b,a,o)
  return Polygon([(e[0],sd*7.9),(e[1],sd*10.05),(e[2],sd*10.05),(e[3],sd*7.9)])
if __name__=='__main__':
  for m in MT:
    b=m['J'].bounds;print(m['n'],m['k'],'宽',m['w'],'口宽(离中线8/12/20)',[round(m['J'].intersection(LineString([(m['s']-60,m['sg']*a),(m['s']+60,m['sg']*a)])).length,1) for a in(8.1,12,20)],'s',round(b[0],1),round(b[2],1),'岛',None if m['isl'] is None else (round(m['isl'].area,1),[round(x,1) for x in m['isl'].bounds]))
  bb=[(m['n'],m['sg'],m['J'].intersection(box(0,-9,1200,9)).bounds) for m in MT]
  for z in ZEB:
    for n,sg,b in bb:
      if b[0]-5<z<b[2]+5:print('斑马线',z,'离巷口',n,round(b[0]-z,1),round(b[2]-z,1))
  for a,c,sd,k in BUS:
    B=bayp(a,c,sd)
    for n,sg,b in bb:
      if sg==sd and b[0]-3<B.bounds[2] and b[2]+3>B.bounds[0]:print('停位',a,sd,'碰巷口',n,[round(x,1) for x in B.bounds[::2]],[round(x,1) for x in b[::2]])
    for z in ZEB:
      if B.bounds[0]-3<z<B.bounds[2]+3:print('停位',a,sd,'离斑马线',z,[round(x,1) for x in B.bounds[::2]])
    h=box(a-2,min(sd*8,sd*40),c+2,max(sd*8,sd*40)).intersection(HU);print('停位',a,sd,'后面到房子',round(box(a,min(sd*10.05,sd*10.1),c,max(sd*10.05,sd*10.1)).distance(h),2))
