# 地面（和桌面、柜面）的影子图：窗光从一边来，家具在另一边落下软影子；脚边有一圈深的。一间房一张小图，2.5 厘米一格
import json,math,random
# R=地面的影子 G=窗光落在地上的亮 B=桌面上的影子 A=桌面有多高（0..1.28 米）
import sys
from sel import *
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
import multiprocessing as mp
build();bpy.context.view_layer.update();D=.025
def tree(f):
    V=[];F=[]
    for k,o in PL:
        if k.startswith(('玻璃','纱')) or '绳' in k or not f(k):continue
        b=len(V);mw=o.matrix_world;V+=[mw@v.co for v in o.data.vertices];F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons if o.data.materials[p.material_index].name not in('flame','glow','bulb','glass')]
    return BVHTree.FromPolygons(V,F,epsilon=0)
FL=('地_','编织大地毯','走道毯','床边毯','狗毯','门垫','地垫','门槛','织毯','小地毯')
TOP=('长木桌','圆桌','矮柜','桌','灶台','水槽','五斗柜','写字桌','条凳','圆凳','圆几','换鞋凳','木箱','毯子箱','床头','缝纫桌','孩子桌','玩具架','木长椅','长坐垫','砖灶')
A=tree(lambda k:not k.startswith(FL));T=tree(lambda k:k.startswith(TOP));n,m=int((X1-X0)/D)+1,int((Y1-Y0)/D)+1
W=[]
for k in KW:
    f,c,z,w,h=WIN[k][:5]
    nx_=max(3,round(w/.22));nz=max(3,round(h/.28))
    for i in range(nx_):
        for j in range(nz):W.append((Vector(wat(k,-w/2+.06+(w-.12)*(i+.5)/nx_,.30,.06+(h-.12)*(j+.5)/nz)),Vector(dict(S=(0,1,0),N=(0,-1,0),W=(1,0,0),E=(-1,0,0))[f]),w*h/(nx_*nz)))
nn=18;ph=[math.acos(math.sqrt(1-(i+.5)/nn)) for i in range(nn)];DS=[Vector((sin(p)*cos(i*2.39996),sin(p)*sin(i*2.39996),cos(p))) for i,p in enumerate(ph)]
def shade(p,g):
    a=b=0.
    for q,d,ar in W:
        r=q-p;t=r.length;u=r/t;w=max(0,u.z)*max(0,-u.dot(d))*ar/(t*t)
        if w<=1e-5:continue
        b+=w
        if A.ray_cast(p,u,t-.02)[0] is None:a+=w
    o=0.;c=cos(g);s=sin(g)
    for v in DS:
        h=A.ray_cast(p,Vector((v.x*c-v.y*s,v.x*s+v.y*c,v.z)),.9)
        if h[0] is not None:o+=(1-h[3]/.9)**.8
    return a,b,1-o/nn
def row(i):
    g=random.Random(i);R_=np.zeros((m,7),'f4')
    for j in range(m):
        x=min(X1-.004,X0+i*D);y=min(Y1-.004,Y0+j*D);R_[j,:3]=shade(Vector((x,y,.024)),g.random()*6.28)
        h=T.ray_cast(Vector((x,y,1.10)),Vector((0,0,-1)),.90)
        if h[0] is not None and abs(h[1].z)>.9:R_[j,3:6]=shade(h[0]+Vector((0,0,.006)),g.random()*6.28);R_[j,6]=h[0].z
    return R_
if __name__=='__main__':
    with mp.get_context('fork').Pool(4) as po:Q=np.stack(po.map(row,range(n),4))
    def mix(a,b,o):
        k=float(globals().get('FMK',.35))*float(np.median(b))+1e-4 if len(W) else 1;return np.clip((a+k)/(b+k),0,1)**.85*np.clip(o,0,1)**.9
    fl=gf(mix(Q[...,0],Q[...,1],Q[...,2]),1.3);po=gf(Q[...,0],1.6);po=np.clip(po/max(np.quantile(po,.985),1e-5),0,1) if len(W) else po*0
    t=mix(Q[...,3],Q[...,4],Q[...,5]);ok=(Q[...,6]>0).astype(float);w=gf(ok,1.1);tb=np.where(ok>0,gf(t*ok,1.1)/np.maximum(w,1e-3),1)
    I=np.stack([fl,po,tb,Q[...,6]/1.28],-1);I=(np.clip(I,0,1)*255+.5).astype('u1').transpose(1,0,2);I.tofile(f'/室内/gd/fm_{RID}.bin');json.dump([n,m,X0,Y0,(n-1)*D,(m-1)*D],open(f'/室内/gd/fm_{RID}.json','w'));Image.fromarray(np.concatenate([I[::-1,:,0],I[::-1,:,1],I[::-1,:,2]],0)).save(f'/室内/k/fm_{RID}.png');print(n,m,len(W),fl.min(),np.median(fl))
