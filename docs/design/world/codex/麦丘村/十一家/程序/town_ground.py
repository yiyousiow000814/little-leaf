from base import load
RES=float(os.environ.get('RES','.5'));SPP=int(os.environ.get('SPP','24'));OUTF=os.environ.get('OUTF','/tmp/w/leaf_t.png');CROP=os.environ.get('CROP')
def cls(c,tol=.006,pred=None):
    out=[]
    for n,A in L:
        if 'Building' in n:continue
        T=A.reshape(-1,3,6);k=(np.abs(T[:,0,3:6]-c)<tol).all(1)&(np.abs(T[:,:,1]-G).max(1)<30);T=T[k]
        if len(T):out.append(np.stack([T[:,:,0],-T[:,:,2],T[:,:,1]-G],-1))
    return np.concatenate(out)
near=lambda T:T[(T[:,:,0].min(1)>-12)&(T[:,:,0].max(1)<170)&(np.abs(T[:,:,1]).max(1)<130)]
road=np.concatenate([near(cls(c,.008)) for c in ROADC]);walk=np.concatenate([near(cls(c,.008)) for c in WALKC])
def uni(T):
    q=[Polygon(t[:,:2]) for t in T];q=[p for p in q if p.is_valid and p.area>1e-5];return unary_union([p.buffer(.015) for p in q]).buffer(.03).buffer(-.045)
RP,WP=uni(road),uni(walk)
RP=RP.buffer(.3).buffer(-.6).buffer(.3)
hr=Hgt(road.reshape(-1,3),1.1,.6);hw_=Hgt(walk.reshape(-1,3),1.0,.5)
hroad=lambda xy:hr(xy,20)
hwalk=lambda xy:np.maximum(hw_(xy,20),hroad(xy)+.10)
# 草地：路边、墙脚、树篱脚的高，补成顺的一片
Q=[]
for n,A in L:
    if 'Roofs' in n or 'Pane' in n or 'Porch' in n:continue
    q=np.c_[A[:,0],-A[:,2],A[:,1]-G];q=q[(q[:,0]>-10)&(q[:,0]<170)&(np.abs(q[:,1])<130)&(q[:,2]>-20)&(q[:,2]<20)]
    if len(q) and np.ptp(q[:,2])>.0:Q.append(q)
Q=np.concatenate(Q);ij=np.floor(Q[:,:2]).astype(int);key=ij[:,0]*10000+ij[:,1];o=np.lexsort((Q[:,2],key));_,f=np.unique(key[o],return_index=True);low=Q[o][f]
tt=cKDTree(low[:,:2])
for _ in range(3): # 墙脚、窗台抬高的点去掉
    d_,i_=tt.query(low[:,:2],k=min(26,len(low)));md=np.percentile(low[i_,2],35,axis=1);kp=low[:,2]<md+.55;low=low[kp];tt=cKDTree(low[:,:2])
hg=Hgt(low,3.0,1.);hland=lambda xy:hg(xy,24)
print('路',RP.area,'人行道',WP.area)
# ---------- 马路 ----------
n=N_('asphalt');a=n.noise(.16,2.,rough=.4);b=n.noise(150.,3.,rough=.75);c=n.noise(1.3,3.);vo=n.n('ShaderNodeTexVoronoi');n.link(n.pos,vo.inputs['Vector']);vo.inputs['Scale'].default_value=95.
v2=n.n('ShaderNodeTexVoronoi');n.link(n.pos,v2.inputs['Vector']);v2.inputs['Scale'].default_value=62.;sp=n.n('ShaderNodeSeparateColor');n.link(v2.outputs['Color'],sp.inputs[0]);vz=n.n('ShaderNodeSeparateColor');n.link(vo.outputs['Color'],vz.inputs[0])
f=n.math('ADD',n.math('ADD',n.math('MULTIPLY_ADD',a,.20,.66),n.math('MULTIPLY',c,.10)),n.math('ADD',n.math('MULTIPLY',sp.outputs[0],.17),n.math('MULTIPLY',vz.outputs[0],.15)));n.bump(n.math('ADD',n.math('MULTIPLY',vo.outputs[0],.8),n.math('MULTIPLY',v2.outputs[0],.8)),.006,.8);ASPH=n.out(n.scale(n.col.outputs[0],f),.86)
def ground(name,poly,hf,cell,col,mat,dz=0.):
    x0,y0,x1,y1=poly.bounds;nx,ny=int((x1-x0)/cell)+2,int((y1-y0)/cell)+2;X=x0+np.arange(nx)*cell;Y=y0+np.arange(ny)*cell;XX,YY=np.meshgrid(X,Y,indexing='ij');xy=np.c_[XX.ravel(),YY.ravel()]
    from shapely import contains_xy
    ins=contains_xy(poly,xy[:,0],xy[:,1]).reshape(nx,ny);k=ins[:-1,:-1]&ins[1:,:-1]&ins[:-1,1:]&ins[1:,1:];ii=np.arange(nx*ny).reshape(nx,ny);F=np.stack([ii[:-1,:-1],ii[1:,:-1],ii[1:,1:],ii[:-1,1:]],-1)[k];u,inv=np.unique(F,return_inverse=True);p=xy[u];z=np.concatenate([hf(p[i:i+20000]) for i in range(0,len(p),20000)])+dz;return tris(name,np.c_[p,z],inv.reshape(-1,4),col,mat,smooth=True)
view=Polygon(VIEWP)
R1=RP.intersection(view.buffer(4));hroad2=lambda xy:hr2(xy,30)
hr2=Hgt(road.reshape(-1,3),2.2,.6)
ground('road',R1.buffer(.5),hroad2,.4,lin(ROADCOL),ASPH)
# ---------- 路沿、排水沟、石板 ----------
KP=[];
for g in(RP.geoms if isinstance(RP,MultiPolygon) else[RP]):
    for rg in(g.exterior,*g.interiors):
        q=smooth_line(np.array(rg.coords),.25,.35);q=q[(q[:,0]>-25)&(q[:,0]<130)&(np.abs(q[:,1])<110)]
        if len(q)>20:KP.append(np.c_[q,gaussian_filter(hr(q,24),6)])
KP=np.concatenate(KP);kt=cKDTree(KP[:,:2]);hws=Hgt(walk.reshape(-1,3),2.4,.5)
def hk(xy):d,i=kt.query(np.atleast_2d(xy),k=6);w=1/(d+.05);return (KP[i,2]*w).sum(1)/w.sum(1),d[:,0]
def hkerb(xy):return hk(xy)[0]+.13
def hwalk(xy):
    z,d=hk(xy);w=np.clip(d/1.7,0,1)**1.5;return (z+.13+.012*d)*(1-w)+np.maximum(hws(xy,30),z+.13)*w
PALE=[lin(q) for q in PALEH];KC=[lin(q) for q in KCH];SC=[lin(q) for q in SCH]
pk=lambda C:np.array(C[rng.integers(len(C))])*rng.uniform(.94,1.05)
def quadp(q,nr,i0,i1,d0,d1):
    a=q[i0:i1+1]+nr[i0:i1+1]*d0;b=q[i0:i1+1]+nr[i0:i1+1]*d1;p=Polygon(np.r_[a,b[::-1]]);return p if p.is_valid else p.buffer(0)
rings=[]
for g in(RP.geoms if isinstance(RP,MultiPolygon) else[RP]):rings+=[g.exterior,*g.interiors]
VW=view.buffer(1);near_v=lambda p:math.hypot(*p)
for rg in rings:
    q=smooth_line(np.array(rg.coords),.08,.35);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;nr=np.c_[-d[:,1],d[:,0]]
    t=q[len(q)//2]+nr[len(q)//2]*.3
    if RP.contains(Point(t)):nr=-nr
    from shapely import contains_xy
    ins=contains_xy(VW,q[:,0],q[:,1])&(np.hypot(q[:,0],q[:,1])<78)
    runs=[];i=0
    while i<len(q):
        if ins[i]:
            j=i
            while j<len(q)-1 and ins[j]:j+=1
            runs.append((i,j));i=j
        i+=1
    ds=.08
    for a,b in runs:
        if b-a<20:continue
        i=a # 路沿石
        while i<b-4:
            j=min(b,i+int(rng.uniform(.85,1.05)/ds));slab(quadp(q,nr,i,j,0,.17),hkerb,pk(KC),0,.004,.022,.22,.001);i=j
        for k in range(2): # 两行小方石的浅沟
            i=a+int(rng.integers(0,3))
            while i<b-2:
                far=math.hypot(*q[i]);w=.17 if far<24 else .5;j=min(b,i+max(2,int(w/ds)));slab(quadp(q,nr,i,j,-.17*(k+1),-.17*k-.0),lambda xy:hk(xy)[0],pk(SC),.012-.004*k,.005,.012,.06,.002);i=j
        # 石板：每行宽一点窄一点，沿着弯走
        d0=.18
        rows=ROWS
        for w in rows:
            i=a
            hit=False
            while i<b-3:
                j=min(b,i+int(rng.uniform(*SLL)/ds));j=b if b-j<4 else j;p=quadp(q,nr,i,j,d0,d0+w).intersection(WP);
                if not p.is_empty and p.area>.02:slab(p,hwalk,pk(PALE),.0,.006,.010,.06,.0022);hit=True
                i=j
            d0+=w
            if not hit:break
slabs('stones')
ground('walkbase',WP.intersection(VW.buffer(3)).difference(RP.buffer(.22)),lambda p:hwalk(p),.35,np.array(lin(WBASE)),'plain',-.030)