# 近处的草地和小广场（只拍照用）：fo_scene.npz -> gdc/photo/fo_ground.bin、fo_square.bin。先跑 DUMP=1 CFG=c_森林车站 python3 town_s.py 森林小镇 月台 1 4
import numpy as np,re
from scipy.ndimage import map_coordinates as mc
lin=lambda h:np.array([((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5))],'f4')
d=np.load('/tmp/t/fo_scene.npz');X,Y,Z=d['X'],d['Y'],d['Z']-76.8
U_=eval(re.search(r'^U_=(.*?)(;|$)',open('/tmp/t/c_森林车站.py').read(),re.M).group(1),dict(np=np,math=__import__('math')))
def out(n,P,N,C,q):q=np.array(q);f=lambda a:a[q[:,0],q[:,1]];np.c_[f(P),f(N),f(C),np.ones(len(q))].astype('<f4').tofile('/tmp/t/gdc/photo/fo_%s.bin'%n)
def nrm(Z,sx,sy):gy,gx=np.gradient(Z,sy,sx);N=np.stack([-gx,np.ones_like(Z),-gy],-1);return N/np.linalg.norm(N,axis=-1,keepdims=True)
def tri(h,w,ok=None):
    q=[]
    for i in range(h-1):
        for j in range(w-1):
            if ok is None or ok(i,j):q+=[(i,j),(i,j+1),(i+1,j+1),(i,j),(i+1,j+1),(i+1,j)]
    return q
XX,YY=np.meshgrid(X,Y);Z=np.where((XX>-8.2)&(XX<20.6)&(np.abs(YY)<62),np.minimum(Z,-2.35),Z);ns=np.sin(XX*.021+1.7*np.sin(YY*.013))*np.sin(YY*.019+1.3*np.sin(XX*.011));t=np.clip(ns*.5+.25,0,.7)[...,None]
from shapely.geometry import Polygon,box,Point
import shapely
_p=lambda s,q:(6+U_[0]*s-U_[1]*q,32+U_[1]*s+U_[0]*q);PZ_=Polygon([_p(-3,-9),_p(23,-9),_p(23,11.5),_p(-3,11.5)]).intersection(box(-400,29.,400,400))
_D=shapely.distance(shapely.points(YY,-XX),PZ_);_k=np.clip((_D-.9)/3.,0,1);_k=_k*_k*(3-2*_k);Z=Z*_k+(-7.44)*(1-_k)          # 小广场这一片放平，四边顺着接回草坡
out('ground',np.stack([XX,Z,YY],-1),nrm(Z,.8,.8),lin('#a4c272')*(1-t)+lin('#86ad60')*t,tri(*Z.shape))
# ---- 石阶下面的广场：照设计图（c_森林车站.py 的 GROUND）一块一块铺，.62 米，一排错半块，每块深浅不一样 ----
from shapely.geometry import Polygon,box
from shapely.ops import triangulate
P=[];C=[];r=np.random.RandomState(5);W0=29.;rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def l_(c):c=np.clip(c,0,255)/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
pt=lambda s,q:(6+U_[0]*s-U_[1]*q,32+U_[1]*s+U_[0]*q)
def put(Q,c,up,cell=None):          # Q：(s,q) 的四个角；草地那边（w<29）切掉；高低跟着地面
    g=Polygon([pt(*a) for a in Q]).intersection(box(-400,W0,400,400))
    if g.is_empty:return
    gs=[g] if cell is None else [g.intersection(Polygon([pt(a,b),pt(a+cell,b),pt(a+cell,b+cell),pt(a,b+cell)])) for a in np.arange(Q[0][0],Q[1][0],cell) for b in np.arange(Q[0][1],Q[2][1],cell)]
    for g in gs:
        if g.is_empty or g.geom_type!='Polygon' or g.area<1e-4:continue
        e=np.array(g.exterior.coords)[:-1];V=np.stack([-e[:,1],0*e[:,0],e[:,0]],-1);V[:,1]=mc(Z,[(V[:,2]-Y[0])/.8,(V[:,0]-X[0])/.8],order=1,mode='nearest')+up
        for k in range(1,len(V)-1):P.extend([V[0],V[k],V[k+1]]);C.extend([l_(c)]*3)
R=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
put(R(23,80,-7.3,7.3),rgb('#b0ab98'),.022,.5)
J=.011;cream=rgb('#ccc8b8')*.975;big=lambda s,q:-3<s<22.4 and -9<q<11 or 22.4<=s<42 and 4<abs(q)<7.3
r=np.random.RandomState(2);TL=[]
for i in range(-13,22):          # 种子跟设计图一样，所以每一块的深浅也跟设计图一样
    for j in range(-16,60):
        s,q=j*.62+(i%2)*.31,i*.62-1
        if big(s,q):TL.append((s,q,r.uniform(.86,1.06)))
r=np.random.RandomState(7);Ld={(round(s,2),round(q,2)) for s,q,_ in TL}
for i in range(-16,22):          # 设计图没画到的边上和路的远处
    for j in range(-16,130):
        s,q=j*.62+(i%2)*.31,i*.62-1
        if (round(s,2),round(q,2)) not in Ld and (-3.4<s<22.4 and -9.6<q<11.2 or 42<=s<80 and 4<abs(q)<7.3):TL.append((s,q,r.uniform(.86,1.06)))
for s,q,v in TL:
    if s>22.9:put(R(s+J,s+.62-J,q+J,q+.62-J),cream*v,.05)
r=np.random.RandomState(5)
put(R(23,80,-3.9,3.9),rgb('#a09c8e'),.030,.5)
for i in range(-7,7):
    for j in range(0,190):
        s,q=23+j*.30+(i%2)*.15,i*.57+.28
        if abs(q)<3.8:put(R(s+.015,s+.285,q-.26,q+.26),rgb('#b8b4a6')*r.uniform(.82,1.08),.05)
P=np.array(P)[np.arange(len(P))//3*3+np.array([0,2,1]*(len(P)//3))];C=np.array(C);N=np.zeros_like(P);N[:,1]=1
T=P.reshape(-1,3,3);f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]<0;print(len(T),f.mean())
np.c_[P,N,C,np.ones(len(P))].astype('<f4').tofile('/tmp/t/gdc/photo/fo_square.bin')
