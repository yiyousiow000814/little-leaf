# 床上的软东西：真的让布掉下来盖住（Blender 布料），再做厚度、绗缝、翻边。坐标同 软的.py：x 左右，y 前后（床头在 +y），z 高，米。
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'.'))
from 软的 import *
import bpy
def _obj(n,V,F):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
def block(w,d,z0,z1,r=.05,n=5,c=(0,0)):
    "挡布用的圆角块"
    O=rrect(w,d,r,n,1);k=len(O);e=min(r,.03);R=[np.c_[O*[(w-2*e*(1-cos(a)))/w,(d-2*e*(1-cos(a)))/d],np.full(k,z1-e+e*sin(a))] for a in np.linspace(0,pi/2,4)];V=np.vstack([np.c_[O,np.full(k,z0)]]+R+[[[0,0,z1]]])+[c[0],c[1],0];F=[]
    for i in range(4):
        for j in range(k): a,b=i*k+j,i*k+(j+1)%k;F.append((a,b,b+k,a+k))
    return V,F+[(4*k+j,4*k+(j+1)%k,5*k) for j in range(k)]
def drape(w,l,nx,ny,cy,z,hard,frames=45,pin=None,stiff=8,mass=.5,seed=0,rough=.004,skew=0.,gap=.006,shrink=0.,warp=None):
    "w 宽 l 长的布，中心在 (0,cy)，从 z 掉下来盖在 hard（(点,面) 的表）上。回：点[ny][nx]，布上的米数"
    rng=np.random.default_rng(seed);X=np.linspace(-w/2,w/2,nx);Y=np.linspace(-l/2,l/2,ny);S=bpy.context.scene;gx,gy=np.meshgrid(X,Y)
    if warp: gx,gy=warp(gx,gy)
    P=np.stack([gx,gy],-1)
    c,s=cos(np.radians(skew)),sin(np.radians(skew));V=np.c_[(gx*c-gy*s).ravel(),(gx*s+gy*c+cy).ravel(),(z+rough*rng.normal(size=gx.shape)).ravel()];F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    obs=[]
    for k,(v,f) in enumerate(hard):
        o=_obj('挡%d'%k,v,f);o.modifiers.new('c','COLLISION');o.collision.thickness_outer=gap;o.collision.cloth_friction=12;obs.append(o)
    o=_obj('布',V,F)
    if pin is not None: g=o.vertex_groups.new(name='p');[g.add([int(i)],1,'REPLACE') for i in np.flatnonzero(pin(P.reshape(-1,2)))]
    m=o.modifiers.new('布','CLOTH');q=m.settings;q.quality=6;q.mass=mass/len(V)*40;q.tension_stiffness=q.compression_stiffness=25;q.shear_stiffness=8;q.bending_stiffness=stiff;q.air_damping=2;q.shrink_min=shrink
    if pin is not None: q.vertex_group_mass='p'
    m.collision_settings.distance_min=gap;m.collision_settings.collision_quality=3;m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    for f in range(1,frames+1): S.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;R=np.zeros(len(V)*3);e.vertices.foreach_get('co',R);R=R.reshape(ny,nx,3)
    for x in obs+[o]: bpy.data.objects.remove(x)
    return R,P
def smooth(R,n=1):
    for _ in range(n):
        Q=np.pad(R,((1,1),(1,1),(0,0)),'edge');Q[0]=2*Q[1]-Q[2];Q[-1]=2*Q[-2]-Q[-3];Q[:,0]=2*Q[:,1]-Q[:,2];Q[:,-1]=2*Q[:,-2]-Q[:,-3];R=(Q[1:-1,1:-1]*4+Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/8
    return R
def nrm(R):
    a=np.gradient(R,axis=1);b=np.gradient(R,axis=0);n=np.cross(a,b);return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
def quilt(R,P,m,t=.03,puff=None,pipe=None,pr=.004,under=.03,uv=(0,0),edge=None):
    "一张布变成有厚度的被：上面鼓起 puff(x,y)，四边圆着收到下面"
    N=nrm(R);ny,nx=R.shape[:2];h=np.full((ny,nx),t,float)+(puff(P[...,0],P[...,1]) if puff else 0);d=np.minimum(np.minimum(np.arange(nx),np.arange(nx)[::-1])[None],np.minimum(np.arange(ny),np.arange(ny)[::-1])[:,None]);h=np.where(d==0,t*.5,np.where(d==1,h*.86,h));T=R+N*h[...,None];V,F,U=grid(T,P+np.asarray(uv),False);me=m
    if edge: me,ex,ey0,ey1=edge;j,i=np.divmod(np.arange(len(F))//2,nx-1);k=(i<ex)|(i>=nx-1-ex)|(j<ey0)|(j>=ny-1-ey1);L=[clean(Part(V,F[~k],U,m,85)),clean(Part(V,F[k],U,me,85))]
    else: L=[clean(Part(V,F,U,m,85))]
    idx=[(0,i) for i in range(nx)]+[(j,nx-1) for j in range(1,ny)]+[(ny-1,i) for i in range(nx-2,-1,-1)]+[(j,0) for j in range(ny-2,0,-1)];J,I=np.array(idx).T;C=R.mean((0,1));A=T[J,I];
    inn=np.array([(min(max(j,1),ny-2),min(max(i,1),nx-2)) for j,i in idx]);O=R[J,I]-R[inn[:,0],inn[:,1]];O/=np.linalg.norm(O,axis=1,keepdims=True)+1e-9
    B=R[J,I]+O*t*.12+N[J,I]*t*.12;D=R[J,I]-O*under-N[J,I]*.001;e=P[J,I]+np.asarray(uv);e=np.vstack([e,e[:1]]);U=[e,e,e];p=Part(*grid([A,B,D],U),me,85);V,F=p.V,p.F
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (f[:len(f)//2]*np.repeat(O,2,0)[:len(f)//2]).sum()<0: p.F=F[:,::-1]
    L.append(clean(p))
    if pipe: L.append(tube(A+O*.001,pr,pipe,True,4))
    return L
def arcuv(x,y,z):
    "枕头面上量着走的米数当 UV：陡的边上花纹也不拉长"
    G=np.stack([x,y,z],-1);f=lambda D,ax:np.concatenate([np.zeros_like(np.take(D,[0],ax)),np.cumsum(D,ax)],ax);a=f(np.linalg.norm(np.diff(G,axis=1),axis=2),1);b=f(np.linalg.norm(np.diff(G,axis=0),axis=2),0);return np.stack([a-a[:,[a.shape[1]//2]],b-b[[b.shape[0]//2]]],-1)
def lump(w,d,h,m,pipe=None,seed=0,nx=12,ny=9,dent=.0,wr=.006,pr=.004):
    "躺着的枕头：布袋一样，四角尖、边往里收、中间鼓，角上有褶，压过的地方浅浅凹。原点底面中心，长边 x"
    rng=np.random.default_rng(seed);a=rng.uniform(0,6,4);sp=lambda n:np.sin(np.linspace(-pi/2,pi/2,n))*.55+np.linspace(-1,1,n)*.45;u,v=np.meshgrid(sp(nx+1),sp(ny+1));x=u*w/2*(1-.075*(1-v**2)*np.abs(u)**3);y=v*d/2*(1-.09*(1-u**2)*np.abs(v)**3)
    f=((1-np.abs(u)**2.6)*(1-np.abs(v)**2.6))**.48;c=np.abs(u*v)**1.5;w_=wr*(1-np.maximum(np.abs(u),np.abs(v))**8)*(c*3*np.sin(9*np.arctan2(v,u)+a[0])+.6*np.sin(5*u+3*v+a[1]));top=h*(.22+.78*f)+w_-dent*np.exp(-((u-.1)**2*3+(v+.1)**2*4));bot=h*.22*(1-f**.7);L=[]
    for z,k in((top,1),(bot,-1)): L.append(clean(Part(*grid(np.stack([x,y,z],-1),arcuv(x,y,z)+[.4*k,0],False,flip=k<0),m,80)))
    if pipe:
        q=np.stack([x,y,top],-1);L.append(tube(np.vstack([q[0,:-1],q[:-1,-1],q[-1,:0:-1],q[:0:-1,0]]),pr,pipe,True,4))
    return L
def inside(R,hw,y0=None,y1=None,k=.035):
    "褶子不出占地：靠近边的地方慢慢收住"
    R=R.copy();c=lambda q,lim:np.where(q>lim-k,lim-k+k*np.tanh((q-lim+k)/k),q);R[...,0]=np.sign(R[...,0])*c(np.abs(R[...,0]),hw)
    if y0 is not None: R[...,1]=-c(-R[...,1],-y0)
    if y1 is not None: R[...,1]=c(R[...,1],y1)
    return R
def hardof(R):
    ny,nx=R.shape[:2];return R.reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
def fringe(E,m,l=.05,n=40,r=.0035,out=None):
    "一排流苏：挂在布边 E 下面"
    s=arclen(E,False);t=(np.arange(n)+.5)/n*s[-1];Q=np.stack([np.interp(t,s,E[:,a]) for a in range(3)],-1);L=[];rng=np.random.default_rng(1)
    for q in Q:
        d=np.array([rng.normal()*.004,rng.normal()*.004,-l*rng.uniform(.8,1.12)])+(0 if out is None else np.asarray(out)*l);P=tube([q,q+d*.5,q+d],[r,r*1.15,r*.5],m,False,3);L.append(P)
    return L
def board(O,y0,y1,m,r=.012,c=None,grain='z'):
    "一块竖着的木板（或包布的板）：O 是 (x,z) 一圈外形，厚 y0 到 y1，边磨圆"
    O=np.asarray(O,float);c=O.mean(0) if c is None else np.asarray(c,float);n=np.roll(O,-1,0)-np.roll(O,1,0);n=np.c_[n[:,1],-n[:,0]];n/=np.linalg.norm(n,axis=1)[:,None]
    if ((O-c)*n).sum()<0:n=-n
    R=[];U=[];k=len(O)
    for y,q,s in((y0,r,0),(y0,r,1),(y0+r*.3,r*.3,1),(y0+r,0,1),(y1-r,0,1),(y1-r*.3,r*.3,1),(y1,r,1),(y1,r,0)):
        p=c+(O-n*q-c)*s;R.append(np.c_[p[:,0],np.full(k,y),p[:,1]]);g=np.vstack([p,p[:1]]);g=g if grain=='z' else g[:,::-1];U.append(g+[0,0 if s else 0])
    U[3]=U[3]+[.0,0];U[4]=U[4]+[y1-y0,0];U[5]=U[5]+[y1-y0,0];U[6]=U[6]+[y1-y0,0];U[7]=U[7]+[y1-y0,0]
    return fixout(clean(Part(*grid(R,U),m,38)),(c[0],(y0+y1)/2,c[1]))
def box(x0,x1,y0,y1,z0,z1,m,r=.008,uvr=False):
    "木条：四边磨圆一点"
    c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]);s=np.array([x1-x0,y1-y0,z1-z0])/2;ax=int(np.argmax(s));o=[a for a in range(3) if a!=ax];r=min(r,s.min()*.6);O=rrect(2*s[o[0]],2*s[o[1]],r,2,1);k=len(O);R=[];U=[];a=arclen(O)
    for t,q in((-s[ax],0),(-s[ax],1-r/s[o[0]] if 0 else .96),(-s[ax]+r*.5,1),(s[ax]-r*.5,1),(s[ax],.96),(s[ax],0)):
        V=np.zeros((k,3));V[:,o]=O*q;V[:,ax]=t;R.append(V+c);U.append(np.c_[a*max(q,.1),np.full(k+1,t)])
    return fixout(clean(Part(*grid(R,U),m,40)),c)

def starry(c,c2,n=256,seed=4,k=34):
    "夜空一样的布：大小不一的小点，散着，不成行"
    A=cloth(c,'平');rng=np.random.default_rng(seed);y,x=np.mgrid[:n,:n];Q=[]
    while len(Q)<k:
        p=rng.uniform(0,n,2)
        if all(np.hypot(*((p-q+n/2)%n-n/2))>n*.11 for q in Q): Q.append(p)
    for i,p in enumerate(Q):
        r=[1.5,1.9,2.5,4.2][i%4 if i%8!=3 else 3];d=np.hypot((x-p[0]+n/2)%n-n/2,(y-p[1]+n/2)%n-n/2);a=np.clip(r-d+.5,0,1)[...,None]
        if r>4: u,v=np.abs((x-p[0]+n/2)%n-n/2),np.abs((y-p[1]+n/2)%n-n/2);a=np.clip(1.6-(np.sqrt(u)+np.sqrt(v)-1.55),0,1)[...,None]
        A=A*(1-a)+rgb(c2)*a
    return A

def above(R,parts,gap=.006,t=.0,it=3):
    "上面一层布不许钻进下面那层：陷进去的点沿下面那层的朝外推出来。parts 是下面那层 quilt 做出来的"
    from mathutils.bvhtree import BVHTree
    p=parts[0] if len(parts)==1 or len(parts[0].F)>500 else parts[1];V=[];F=[]
    for p in parts:
        if len(p.F)<300: continue
        F+=(p.F+len(V)).tolist();V+=p.V.tolist()
    T=BVHTree.FromPolygons(V,F);c=np.mean(V,0);R=R.copy();ny,nx=R.shape[:2]
    for k in range(it):
        for j in range(ny):
            for i in range(nx):
                q,n,_,d=T.find_nearest(R[j,i].tolist())
                if q is None or d>.07: continue
                q,n=np.array(q),np.array(n);o=q-c;o[2]+=.25
                if n@o<0:n=-n
                s=(R[j,i]-q)@n
                if s<gap: R[j,i]+=n*(gap-s)
        if k<it-1: R=smooth(R)
    return R
