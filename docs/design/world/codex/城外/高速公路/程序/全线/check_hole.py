"""让位.json 里的地形会被挖掉：看每一平方米是不是都有我们自己的地面盖住。python3 check_hole.py"""
from core import *
import sys,shapely as sh,trimesh
O=HERE+'全线/';J=json.load(open(O+'让位.json'));IX=json.load(open(O+'索引.json'))
P=[]
def poly(r):return sh.make_valid(sh.Polygon(r[0],[q for q in r[1:] if len(q)>3]))
K=[('坡',None)]
for q in J['桥台前']:P.append(('桥台前',q['沿线'],sh.make_valid(sh.Polygon(q['范围']))))
for q in J['出入口']:P.append(('出入口',0,poly(q)))
for q in J['路面']:p=sh.make_valid(sh.Polygon(q));P.append(('路面',round(float(su(q[0][0],q[0][1])[0][0])),p))
for q in J['坡']:
    a=np.array(q['外边']);s=np.array(q['s']);
    for i in range(0,len(a)-1,20):
        b=a[i:i+21];c=xy(s[i:i+21],0.);P.append(('坡',round(float(s[i])),sh.make_valid(sh.Polygon(np.r_[b,c[::-1]]))))
V=[];
for k,t in enumerate(IX['段']):
    if t:
        m=trimesh.load(O+f'段_{k:03d}.glb',process=False,force='scene')
        for g_ in m.geometry.values():V.append(g_.vertices[g_.faces]+np.array(t['原点']))
V=np.concatenate(V)[:,:,[0,2]];T=sh.STRtree(sh.polygons(np.concatenate([V,V[:,:1]],1)))
TUZ=sh.union_all([sh.Polygon(r) for k in cfg.T if k!='零件' for r in json.load(open(f'工作目录/高速/out/{k}/尺寸和位置.json'))['地形']['圈']]);R=[]
for n,s,p in P:
    if p.is_empty:continue
    x0,y0,x1,y1=p.bounds;X,Y=np.meshgrid(np.arange(x0+.3,x1,.8),np.arange(y0+.3,y1,.8));X,Y=X.ravel(),Y.ravel();k=sh.contains_xy(p.buffer(-.15),X,Y);X,Y=X[k],Y[k]
    if not len(X):continue
    if n=='路面':
        k=~sh.contains_xy(TUZ,X,Y);X,Y=X[k],Y[k]
        if not len(X):continue
    i,_=T.query(sh.points(X,Y),'intersects');m=np.ones(len(X),bool);m[i]=False
    if m.sum()>2:
        c=np.c_[X[m],Y[m]];ss,uu=su(c[:,0],c[:,1]);R.append((n,round(float(np.median(ss))),[round(float(uu.min()),1),round(float(uu.max()),1)],round(float(m.sum()*.64),1)))
R.sort(key=lambda r:-r[3]);print('没盖住的地方',len(R),'平方米',round(sum(r[3] for r in R)));[print(*r) for r in R[:25]]

# 反过来：路面、水泥边有没有被没挖掉的地盖住
U=sh.union_all([p for _,_,p in P]);sh.prepare(U);Z=[]
for k,t in enumerate(IX['段']):
    if t:
        m=trimesh.load(O+f'段_{k:03d}.glb',process=False,force='scene')
        for g_ in m.geometry.values():
            if g_.visual.material.name!='柏油':continue
            c=(g_.vertices[g_.faces]+np.array(t['原点'])).mean(1);b=hm(c[:,0],c[:,2])>c[:,1]+.02;b&=~sh.contains_xy(U,c[:,0],c[:,2]);Z.append(c[b])
Z=np.concatenate(Z)
if len(Z):s,u=su(Z[:,0],Z[:,2]);print('路面会被地盖住',len(Z),sorted({int(v//50*50) for v in s})[:30])

# 挖掉的圈的外边：我们的地面跟原来的地要接上，差太多就看得到缝或悬着的边
import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
E=sh.get_coordinates(sh.segmentize(U.buffer(.4).buffer(-.48).boundary,2.));TU=sh.union_all([sh.Polygon(r) for k in cfg.T if k!='零件' for r in json.load(open(f'工作目录/高速/out/{k}/尺寸和位置.json'))['地形']['圈']]).buffer(2.);E=E[~sh.contains_xy(TU,E[:,0],E[:,1])];ce=(E[:-1]+0)
VV=[]
for k,t in enumerate(IX['段']):
    if t:
        m=trimesh.load(O+f'段_{k:03d}.glb',process=False,force='scene')
        for g_ in m.geometry.values():
            if g_.visual.material.name in('草地','沙地','石','柏油'):VV.append(g_.vertices[g_.faces]+np.array(t['原点']))
VV=np.concatenate(VV);vc=VV.mean(1)[:,[0,2]];D=np.full(len(E),np.nan);key=np.floor(E/1500).astype(int);nz=hm(E[:,0],E[:,1])
for kk in np.unique(key,axis=0):
    c=(kk+.5)*1500;m=(key==kk).all(1);w=(np.abs(vc-c)<800).all(1);org=np.array([c[0],0,c[1]]);sc=rts.EmbreeScene();TriangleMesh(sc,(VV[w]-org).astype(np.float32))
    best=np.full(m.sum(),np.inf)
    for up_ in(0,1):          # 从原来的地面往上、往下找最近的我们的地面
        o_=np.c_[E[m,0],nz[m]+(-.01 if up_ else .01),E[m,1]]-org;dd=sc.run(o_.astype(np.float32),np.tile([0,1. if up_ else -1.,0],(m.sum(),1)).astype(np.float32),np.full(m.sum(),60,np.float32),query='DISTANCE');best=np.minimum(best,np.where(dd<60,dd,np.inf))
        o_[:,[0,2]]+=.06;dd=sc.run(o_.astype(np.float32),np.tile([0,1. if up_ else -1.,0],(m.sum(),1)).astype(np.float32),np.full(m.sum(),60,np.float32),query='DISTANCE');best=np.minimum(best,np.where(dd<60,dd,np.inf))
    D[m]=best
s,u=su(E[:,0],E[:,1]);RW=json.load(open(O+'清单.json'))['挡土墙'];wl=np.zeros(len(E),bool)
for v,e_,_h in RW:wl|=(np.abs(s-v)<4.5)&(u*e_>0)          # 有挡土墙的地方，高低差由墙挡住
SL=cKDTree(np.array([q[:2] for q in json.load(open(O+'清单.json'))['封边']]+[(-9e9,0)]));wl|=SL.query(np.c_[s,u])[0]<4.          # 已经补了土坎、岩壁
if len(sys.argv)>1:np.savez('/tmp/edge.npz',E=E[~wl],D=D[~wl])
b=(D>.5)&~wl;s=s[b];u=u[b];q=sorted(zip((s//20*20).astype(int).tolist(),np.sign(u).astype(int).tolist(),D[b].round(1).tolist()))
R={}
for a,e,v in q:R.setdefault((a,e),[]).append(v)
print('外边接不上',len(R),'处');[print(k,len(v),max(v)) for k,v in sorted(R.items(),key=lambda z:-len(z[1]))[:25]]

