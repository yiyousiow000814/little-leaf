# 外墙面：先量出石头、窗板、雨棚贴在墙上的轮廓，墙面沿着轮廓一圈一圈切开，贴石头的淡影就顺着弧线走，没有格子
import bpy;from mathutils.bvhtree import BVHTree as BT_
from shapely.ops import polygonize
def _solid():
    L=[np.concatenate([a[0] for a in v]) for (n,m),v in G.items() if n=='塔身' and m not in('灰泥','灰泥里','玻璃','玻璃暗','钟面','暗')];return np.concatenate(L)
_V3=_solid().reshape(-1,3,3)
DS=[0,.012,.03,.06,.10,.16];CV=[.74,.79,.86,.93,.98,1.]
for k,hw,P,col,mat in WALLS:
    R3=TF[k][:3,:3];q=_V3@R3          # 转回这面墙自己的坐标
    near=q[(q[:,:,2].min(1)<hw+.5)&(q[:,:,2].max(1)>hw-.02)];bt=BT_.FromPolygons(near.reshape(-1,3).tolist(),np.arange(len(near)*3).reshape(-1,3).tolist(),all_triangles=True)
    w=hw+.0125;d=near[:,:,2]-w;c=near[(d.min(1)<0)&(d.max(1)>0)];seg=[]
    for t in c:
        e=[]
        for a,b in((0,1),(1,2),(2,0)):
            da,db=t[a,2]-w,t[b,2]-w
            if da*db<0:f=da/(da-db);e.append(np.round((t[a]+(t[b]-t[a])*f)[:2],3))
        if len(e)==2 and np.hypot(*(e[0]-e[1]))>5e-4:seg.append(shapely.LineString(e))
    x0,y0,x1,y1=P.bounds;seg+=[shapely.LineString([(x,y0-.5),(x,y1+.5)]) for x in(x0,x1)]+[shapely.LineString([(x0-.5,y),(x1+.5,y)]) for y in(y0,y1)]
    F=[]
    for f in polygonize(unary_union(shapely.set_precision(np.array(seg),1e-3))):
        p=f.representative_point()
        if bt.ray_cast((p.x,p.y,w),(0,0,1),.5)[0] is not None:F.append(f)
    F=unary_union(F).buffer(.006,join_style=2).buffer(-.006,join_style=2);F=F.simplify(.0008)
    out=lambda a:F.buffer(a,quad_segs=6) if a else F
    lay=[]
    for g_ in getattr(P.intersection(F.buffer(.001)),'geoms',[P.intersection(F.buffer(.001))]):   # 石缝底下垫一层灰泥，每条缝一样深
        if g_.geom_type=='Polygon' and g_.area>1e-6:t=tri2(g_);add((B,mat),np.c_[t,np.full(len(t),hw)],(0,0,1),hexc('#8f8172'),t,TF[k],np.c_[np.full(len(t),.8),np.ones(len(t))])
    last=F
    for a in DS[1:]:
        b=out(a).simplify(.0006);lay.append((P.intersection(b.difference(last)),a));last=b
    rest=P.difference(last)
    dist=lambda t:shapely.distance(F,shapely.points(t))
    for Z,a in lay:
        for g_ in getattr(Z,'geoms',[Z]):
            if g_.geom_type!='Polygon' or g_.area<1e-6:continue
            t=tri2(shapely.segmentize(g_,.24));cv=np.interp(dist(t),DS,CV);add((B,mat),np.c_[t,np.full(len(t),hw)],(0,0,1),col,t,TF[k],np.c_[cv,np.ones(len(t))])
    t=grid2(rest,.33,0,y0);add((B,mat),np.c_[t,np.full(len(t),hw)],(0,0,1),col,t,TF[k],np.c_[np.ones(len(t)),np.ones(len(t))])
    print('墙',k,hw,'轮廓',round(F.area,2),'石头块',len(getattr(F,'geoms',[F])))
