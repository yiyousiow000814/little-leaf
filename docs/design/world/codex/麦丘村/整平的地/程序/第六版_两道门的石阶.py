# 0 号门：补人行道、三级台阶下到院子。1 号门：草地高 58 厘米，挖开做四级；门扇改往院子这边转
import sys,json,struct,numpy as np,shapely;sys.path.append('/tmp/x')
from shapely.geometry import Polygon,Point
from scipy.spatial import ConvexHull
from cmp import tris,acc
from gl import rd
P=sys.argv[1];J=json.load(open(sys.argv[2]));OLD=json.load(open('/tmp/w/v5.json'));G=J['大门']
j,b=rd(P);b=bytearray(b[:j['buffers'][0]['byteLength']]);mi={m['name']:i for i,m in enumerate(j['materials'])}
def put(x,ty,ct):
  while len(b)%4:b.append(0)
  d=x.astype({5126:'<f4',5125:'<u4'}[ct]);r=d.tobytes();j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(r)));b.extend(r);o=dict(bufferView=len(j['bufferViews'])-1,componentType=ct,count=len(d),type=ty)
  if ty=='VEC3':o.update(min=d.min(0).tolist(),max=d.max(0).tolist())
  j['accessors'].append(o);return len(j['accessors'])-1
def prim(V,mat=None,uv=None):
  V=np.array(V,float);N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
  a=dict(POSITION=put(V.reshape(-1,3),'VEC3',5126))
  if mat:a['NORMAL']=put(np.repeat(N,3,0),'VEC3',5126)
  if uv is not None:a['TEXCOORD_0']=put(np.array(uv).reshape(-1,2),'VEC2',5126)
  q=dict(attributes=a,indices=put(np.arange(len(V)*3),'SCALAR',5125))
  if mat:q['material']=mi[mat]
  return q
def node(name,o,pr):
  j['meshes'].append(dict(name=name.split('-')[0],primitives=pr));j['nodes'].append(dict(name=name,mesh=len(j['meshes'])-1,translation=list(map(float,o))));j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
def box(c,u,l,v,w,z0,z1,bv=.014): # 中心 c，沿 u 长 l，沿 v 宽 w
  pts=[]
  for s in(-1,1):
    for t in(-1,1):
      for h in(0,1):
        for k in range(3):
          e=[bv*(k==0),bv*(k==1),bv*(k==2)];e=[bv-x for x in e];x=s*(l/2-e[0]);y=t*(w/2-e[1]);z=(z0+e[2]) if h==0 else (z1-e[2]);q=c+u*x+v*y;pts.append([q[0],z,q[1]])
  pts=np.array(pts);H=ConvexHull(pts);T=[]
  for s,eq in zip(H.simplices,H.equations):
    t=pts[s]
    if np.dot(np.cross(t[1]-t[0],t[2]-t[0]),eq[:3])<0:t=t[::-1]
    T.append(t)
  return T
# —— 0 号门
q=G[0];c=np.array(q['柱子']).mean(0);g0=q['地高']
W=lambda D:shapely.union_all([Polygon(r['外圈'],r.get('洞') or []).buffer(0) for w in D['墙'] for r in w['轮廓']],grid_size=.001)
A=tris(P);near=lambda t,r=4:t[(abs(t[:,:,0].mean(1)-c[0])<r)&(abs(t[:,:,2].mean(1)-c[1])<r)]
cov=shapely.union_all([Polygon(s[:,[0,2]]).buffer(0) for n,m,t in A if 'col' not in n and '大门' not in n and '远看' not in n and m in('人行道补边','院子_草','外面_草') for s in near(t)],grid_size=.001)
S='/mnt/project-files/story/整平的地/数据/麦丘村_院门改好/整平.glb';sj,sb=rd(S);V=[];U=[]
import re
RT='/home/user/little-leaf/docs/design/world/codex/麦丘村/人行道/模型/maiqiu_houses/street/';PV=[]   # 人行道成品（A16）盖住的地方不补
for k,v in re.findall(r'instance=ExtResource\("(\w+)"\)\]\ntransform = Transform3D\(([^)]*)\)',open(RT+'pavement.tscn').read()):
  v=[float(x) for x in v.split(',')]
  if abs(v[9]-c[0])<80 and abs(v[11]-c[1])<80:
    for n,m,t in tris(RT+k+'.glb'):
      if n=='碰撞' or n.startswith('远'):PV+=[Polygon(z[:,[0,2]]).buffer(0) for z in near(t+np.array(v[9:12]))]
PV=shapely.union_all(PV,grid_size=.001);print('人行道成品盖住',round(PV.intersection(Point(c).buffer(1.5)).area,2));cov=cov.union(PV.buffer(-.01))
zone=Point(c).buffer(1.5).difference(cov).difference(W(J).buffer(-.05))
for n in sj['nodes']:
  if 'col' in n['name'] or 'mesh' not in n:continue
  for p in sj['meshes'][n['mesh']]['primitives']:
    if 'material' not in p or sj['materials'][p['material']]['name']!='人行道补边':continue
    X=acc(sj,sb,p['attributes']['POSITION'])*np.array(n.get('scale',[1,1,1]))+np.array(n['translation']);I=acc(sj,sb,p['indices']).astype(int).reshape(-1,3)
    TU=acc(sj,sb,p['attributes']['TEXCOORD_0'])
    for t,tu in zip(X[I],TU[I]):
      pg=Polygon(t[:,[0,2]])
      if pg.area<1e-6 or not pg.intersects(zone) or abs(np.cross(t[1]-t[0],t[2]-t[0])[1])<.9*np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0])):continue
      r=pg.intersection(zone);e1,e2=t[1]-t[0],t[2]-t[0];D=e1[0]*e2[2]-e1[2]*e2[0]
      for g in getattr(r,'geoms',[r]):
        if g.geom_type!='Polygon' or g.area<1e-5:continue
        for k in shapely.constrained_delaunay_triangles(g).geoms:
          z=np.array(k.exterior.coords)[:3];uu=((z[:,0]-t[0,0])*e2[2]-(z[:,1]-t[0,2])*e2[0])/D;ww=(e1[0]*(z[:,1]-t[0,2])-e1[2]*(z[:,0]-t[0,0]))/D;w=np.c_[z[:,0],t[0,1]+uu*e1[1]+ww*e2[1],z[:,1]]
          uq=tu[0]+uu[:,None]*(tu[1]-tu[0])+ww[:,None]*(tu[2]-tu[0])
          if np.cross(w[1]-w[0],w[2]-w[0])[1]<0:w=w[::-1];uq=uq[::-1]
          V.append(w);U.append(uq)
print('贴图每米',round(float(np.linalg.norm(U[0][1]-U[0][0])/np.linalg.norm(V[0][1]-V[0][0])),3));V=np.array(V);print('0 号门补人行道',len(V),round(sum(Polygon(t[:,[0,2]]).area for t in V),2),'高',V[:,:,1].min()-g0,V[:,:,1].max()-g0)
uv=np.array(U).reshape(-1,2)
o=np.round([c[0],g0,c[1]],2);X=np.array([1,0.]);Y=np.array([0,1.]);lo=float(V[:,:,1].min())-.0
steps=[];st=[];yard=71.46+.05;ys=8533.33;top=g0+.08;h=(top-yard)/4
for k in range(3):st+=box(np.array([7490.45,ys-.3*(k+.5)+.03]),X,1.16,Y,.36,yard-.3,top-h*(k+1))
node('院门前_0',o,[prim(V-o,'人行道补边',uv),prim(np.array(st)-o,'台阶_石')]);node('院门前_0-colonly',o,[prim(np.concatenate([V,np.array(st)])-o)])
# —— 1 号门
q=G[1];p=np.array(q['柱子']);c=p.mean(0);f=np.array(q['朝街']);a=np.array([-f[1],f[0]]);g=q['地高'];R=lambda d0,d1,w:Polygon([c+f*d0+a*w/2,c+f*d1+a*w/2,c+f*d1-a*w/2,c+f*d0-a*w/2])
cut=R(.02,-1.16,1.24);n_=0
for n in j['nodes']:
  if '外面的地' not in n['name']:continue
  oo=np.array(n['translation'])
  for pr in j['meshes'][n['mesh']]['primitives']:
    X_=acc(j,b,pr['attributes']['POSITION'])+oo;I=acc(j,b,pr['indices']).astype(int).reshape(-1,3);t=X_[I];hit=shapely.intersects(cut,shapely.polygons(t[:,:,[0,2]]))
    if not hit.any():continue
    nw=[]
    for s_ in t[hit]:
      d=Polygon(s_[:,[0,2]]).difference(cut);e1,e2=s_[1]-s_[0],s_[2]-s_[0];D=e1[0]*e2[2]-e1[2]*e2[0]
      for h_ in getattr(d,'geoms',[d]):
        if h_.geom_type!='Polygon' or h_.area<1e-6:continue
        for k in shapely.constrained_delaunay_triangles(h_).geoms:
          z=np.array(k.exterior.coords)[:3];uu=((z[:,0]-s_[0,0])*e2[2]-(z[:,1]-s_[0,2])*e2[0])/D;ww=(e1[0]*(z[:,1]-s_[0,2])-e1[2]*(z[:,0]-s_[0,0]))/D;w=np.c_[z[:,0],s_[0,1]+uu*e1[1]+ww*e2[1],z[:,1]]
          nw.append(w if np.cross(w[1]-w[0],w[2]-w[0])[1]>0 else w[::-1])
    n_+=int(hit.sum());N=acc(j,b,pr['attributes']['NORMAL']);I=I[~hit];nn=np.array(nw);L=len(X_)
    pr['attributes']=dict(POSITION=put(np.concatenate([X_,nn.reshape(-1,3)])-oo,'VEC3',5126),NORMAL=put(np.concatenate([N,np.tile(N[0]*0+[0,1,0],(len(nn)*3,1))]),'VEC3',5126));pr['indices']=put(np.concatenate([I.reshape(-1),L+np.arange(len(nn)*3)]),'SCALAR',5125)
tp=g+.60;h=(tp-g)/4;st=box(c+f*-.03,a,1.06,f,.34,g-.3,g+.012)
for k in range(3):st+=box(c-f*(.18+.3*(k+.5)+.02),a,1.0,f,.34,g-.3,g+h*(k+1))
for s_ in(-1,1):st+=box(c-f*.68+a*s_*.56,f,1.0,a,.14,g-.3,tp+.05)
st+=box(c-f*1.13,a,1.24,f,.10,g-.3,tp+.012)
st=np.array(st);o=np.round([c[0],g,c[1]],2);node('院门前_1',o,[prim(st-o,'台阶_石')]);node('院门前_1-colonly',o,[prim(st-o)]);print('1 号门切草地',n_)
while len(b)%4:b.append(0)
j['buffers']=[dict(byteLength=len(b))];T=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();T+=b' '*(-len(T)%4)
open(P,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(T)+len(b))+struct.pack('<I4s',len(T),b'JSON')+T+struct.pack('<I4s',len(b),b'BIN\0')+b)
