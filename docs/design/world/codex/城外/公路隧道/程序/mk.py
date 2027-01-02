"""做模型的小工具：石块（倒角）、方料、圆管、扫掠、写 glb。坐标：X=地图x-4140，Y=海拔，Z=地图y-2860"""
import json,struct,numpy as np,shapely as sh
from shapely.geometry import Polygon,box as B2
from lay import OX,OZ;from slim import CUR,GI;RG=np.random.default_rng(28)
OB={}         # (物件,材质) -> 列表
def hexs(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def tone(h,k=.04,r=None):r=r or RG;c=hexs(h) if isinstance(h,str) else np.array(h);return np.clip(c*(1+r.normal(0,k))+r.normal(0,k*.10,3),0,1)
def W3(xy,z):xy=np.asarray(xy,float);return np.array([xy[0]-OX,z,xy[1]-OZ])
def D3(d,z=0.):return np.array([d[0],z,d[1]])
TAG=[''];PARTS={};PMAT={}
def add(ob,mat,V,F,uv=None,col=(1,1,1),smooth=False,N=None):
    if TAG[0] and mat not in('玻璃',):PARTS.setdefault(TAG[0],[]).append(np.asarray(V,float)[np.asarray(F,int)]);PMAT.setdefault(TAG[0],[]).append(mat)
    _add(ob,mat,V,F,uv,col,smooth,N)
def _add(ob,mat,V,F,uv=None,col=(1,1,1),smooth=False,N=None):
    V=np.asarray(V,float);F=np.asarray(F,int)
    if not len(F):return
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);k=l>1e-9;F,n,l=F[k],n[k],l[k];col=np.asarray(col,float)
    if not len(F):return
    if N is not None:nn=np.asarray(N)[F].reshape(-1,3)
    elif smooth:
        vn=np.zeros_like(V);_,inv=np.unique(np.round(V,4),axis=0,return_inverse=True);inv=inv.ravel();t=np.zeros((inv.max()+1,3))
        for j in range(3):np.add.at(t,inv[F[:,j]],n)
        t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];nn=t[inv[F]].reshape(-1,3)
    else:nn=np.repeat(n/l[:,None],3,0)
    P=V[F].reshape(-1,3);U=np.zeros((len(P),2)) if uv is None else np.asarray(uv,float)[F].reshape(-1,2);C=np.tile(col,(len(P),1)) if col.ndim==1 else col[F].reshape(-1,3);OB.setdefault((ob,mat),[]).append((P,nn,U,C,CUR[0]))
def fix(c):return c if Polygon(c).exterior.is_ccw else c[::-1]
def inset(c,b):
    a=np.roll(c,1,0);e=np.roll(c,-1,0);u=c-a;v=e-c;u/=np.maximum(np.hypot(*u.T),1e-9)[:,None];v/=np.maximum(np.hypot(*v.T),1e-9)[:,None];n1=np.c_[-u[:,1],u[:,0]];n2=np.c_[-v[:,1],v[:,0]];m=n1+n2;k=np.maximum((m*n1).sum(1),.3);return c+m/k[:,None]*b
def tri(c):
    V=[];F=[];g=Polygon(c)
    try:g=sh.constrained_delaunay_triangles(g)
    except Exception:g=sh.constrained_delaunay_triangles(sh.make_valid(g.simplify(.008)))
    for q in sh.get_parts(g):
        t=sh.get_coordinates(q)[:3]
        if (t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0])<0:t=t[::-1]
        F.append([len(V),len(V)+1,len(V)+2]);V+=t.tolist()
    return np.array(V).reshape(-1,2),np.array(F,int).reshape(-1,3)
class Fr:                  # 一个平面：原点 o，横 u，竖 v，朝外 n（u×v=n）
    def __init__(s,o,u,v=(0,1,0)):s.o=np.array(o,float);s.u=np.array(u,float);s.v=np.array(v,float);s.n=np.cross(s.u,s.v)
    def p(s,q,d=0.):q=np.atleast_2d(q);return s.o+q[:,:1]*s.u+q[:,1:2]*s.v+np.asarray(d).reshape(-1,1)*s.n if np.ndim(d) else s.o+q[:,:1]*s.u+q[:,1:2]*s.v+d*s.n
def block(ob,mat,c,fr,front,depth,bev,col,back=False,uo=None):     # c：平面里的外形；front：凸出多少；depth：往里多深
    c=np.asarray(c,float)
    if Polygon(c).area<4e-4:return
    c=fix(c);i=inset(c,bev)
    if not Polygon(i).is_valid or Polygon(i).area<.25*Polygon(c).area:bev*=.35;i=inset(c,bev)
    n=len(c);uo=RG.uniform(0,7,2) if uo is None else uo;j=np.arange(n);k=(j+1)%n
    V=np.r_[fr.p(c,front-bev),fr.p(i,front)];F=np.r_[np.c_[j,k,k+n],np.c_[j,k+n,j+n]];U=np.r_[c,i]+uo;add(ob,mat,V,F,U,np.minimum(np.array(col)*1.04,1))
    v,f=tri(i);add(ob,mat,fr.p(v,front),f,v+uo,col)
    V=np.r_[fr.p(c,-depth),fr.p(c,front-bev)];L=np.r_[0,np.cumsum(np.hypot(*(np.roll(c,-1,0)-c).T))]
    for a in range(n):b=(a+1)%n;add(ob,mat,[V[a],V[b],V[b+n],V[a+n]],[(0,1,2),(0,2,3)],np.array([(L[a],0),(L[a+1],0),(L[a+1],depth),(L[a],depth)])+uo,col)
    if back:v,f=tri(c);add(ob,mat,fr.p(v,-depth),f[:,::-1],v+uo,col)
def ashlar(ob,mat,region,fr,pal,rh=.46,ln=(.6,1.2),joint=.011,bev=.016,depth=.05,z0=None,rough=.007,k=.028,mort='#a39a8a',rg=None):
    """顺着墙一层一层砌：每层 rh 高，石头长短不一，边上碰到斜线、拱圈就切到合身"""
    rg=rg or RG;x0,y0,x1,y1=region.bounds;z=y0 if z0 is None else z0;lay=0
    while z<y1-.02:
        h=rh*rg.uniform(.92,1.08);h=y1-z if y1-z-h<rh*.5 else h;band=region.intersection(B2(x0-1,z,x1+1,z+h))
        for part in sh.get_parts(band):
            if part.geom_type!='Polygon' or part.area<2e-3:continue
            a,_,b,_=part.bounds;xs=[a];x=a+rg.uniform(.35,1.)*ln[0]*(1.4 if lay%2 else .8)
            while x<b-ln[0]*.55:xs.append(x);x+=rg.uniform(*ln)
            xs.append(b);ps=[sh.get_parts(part.intersection(B2(p,z-1,q,z+h+1))) for p,q in zip(xs[:-1],xs[1:])];ps=[g for q in ps for g in q if g.geom_type=='Polygon' and g.area>1e-4]
            i=0                                       # 太小的碎块并给旁边
            while i<len(ps) and len(ps)>1:
                if ps[i].area<.07 or min(sh.oriented_envelope(ps[i]).exterior.length/2-sh.length(sh.minimum_rotated_rectangle(ps[i]).exterior)/4,9)<0:
                    c=[j for j in range(len(ps)) if j!=i and ps[j].buffer(.002).intersection(ps[i].buffer(.002)).area>.002*.1]
                    if c:
                        j=min(c,key=lambda j:ps[j].area);g=sh.union_all([ps[i].buffer(.001,join_style=2),ps[j].buffer(.001,join_style=2)]).buffer(-.001,join_style=2)
                        if g.geom_type=='Polygon':ps[j]=g;ps.pop(i);i=0;continue
                i+=1
            for g in ps:
                g=sh.simplify(g,.006).buffer(-joint/2,join_style=2)
                for q in sh.get_parts(g):
                    if q.geom_type=='Polygon' and q.area>.004:
                        c=sh.get_coordinates(q.exterior)[:-1];c=sh.get_coordinates(sh.simplify(Polygon(c),.008).exterior)[:-1]
                        col=tone(pal[int(rg.integers(len(pal)))],k,rg);block(ob,mat,c,fr,rg.uniform(-rough,rough),depth,bev,col)
        z+=h;lay+=1
    for g in sh.get_parts(region):
        if g.geom_type=='Polygon':
            v=[];
            for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):t=sh.get_coordinates(q)[:3];t=t if (t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0])>0 else t[::-1];v.append(t)
            v=np.concatenate(v);add(ob,mat,fr.p(v,-.022),np.arange(len(v)).reshape(-1,3),v,hexs(mort))
def bx(ob,mat,c,u,v,h,col,b=.01):       # 方料：中心、两根轴、三个半长（u, v, w=u×v）
    u=np.array(u,float);u/=np.linalg.norm(u);v=np.array(v,float);v-=u*(v@u);v/=np.linalg.norm(v);w=np.cross(u,v);h=np.array(h,float);b=min(b,h.min()*.45);S=[];uo=RG.uniform(0,7,2);c=np.array(c,float)
    A=[u,v,w]
    for a in range(3):
        for s in(1,-1):
            p,q=(a+1)%3,(a+2)%3;f=c+A[a]*s*h[a];hp,hq=h[p]-b,h[q]-b;V=[f+A[p]*i*hp+A[q]*j*hq for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];add(ob,mat,V,[(0,1,2),(0,2,3)] if s>0 else [(0,2,1),(0,3,2)],np.array([(-hp,-hq),(hp,-hq),(hp,hq),(-hp,hq)])+uo,col)
    if b>0:
        e=np.minimum(np.array(col)*1.05,1)
        for a in range(3):
            p,q=(a+1)%3,(a+2)%3
            for i in(1,-1):
                for j in(1,-1):
                    n=A[p]*i+A[q]*j;V=[c+A[a]*s*(h[a]-b)+A[p]*i*hp_+A[q]*j*hq_ for s,hp_,hq_ in((-1,h[p],h[q]-b),(1,h[p],h[q]-b),(1,h[p]-b,h[q]),(-1,h[p]-b,h[q]))];nn=np.cross(V[1]-V[0],V[2]-V[0]);add(ob,mat,V,[(0,1,2),(0,2,3)] if nn@n>0 else [(0,2,1),(0,3,2)],np.array([(-h[a],0),(h[a],0),(h[a],b),(-h[a],b)])+uo,e)
        for i in(1,-1):
            for j in(1,-1):
                for k in(1,-1):
                    s=np.array([i,j,k]);V=[c+sum(A[a]*s[a]*(h[a]-(0 if a==m else b)) for a in range(3)) for m in range(3)];nn=np.cross(V[1]-V[0],V[2]-V[0]);add(ob,mat,V,[(0,1,2)] if nn@sum(A[a]*s[a] for a in range(3))>0 else [(0,2,1)],None,e)
def bar(ob,mat,a,b,w,t,col,bev=.006,up=(0,1,0)):  # 从 a 到 b 的方条：宽 w（水平），厚 t（up 方向）
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);up=np.array(up,float);up=up if abs(d@up)/L<.95 else np.array([1.,0,0]);bx(ob,mat,(a+b)/2,d,up,(L/2,t/2,w/2),col,bev)
def tube(ob,mat,P,r,col,n=8,cap=True):
    P=np.array(P,float);m=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];r=np.broadcast_to(r,(m,));up=np.array([0,1.,0]) if abs(T[0,1])<.9 else (np.array([1.,0,0]) if CUR[0]<0 else GI[CUR[0]][2][:,0]);V=[];NN=[];a=np.linspace(0,2*np.pi,n,endpoint=False)
    for i in range(m):
        s=np.cross(up,T[i]);s/=np.linalg.norm(s);t=np.cross(T[i],s);d=np.cos(a)[:,None]*s+np.sin(a)[:,None]*t;V.append(P[i]+d*r[i]);NN.append(d)
    V=np.concatenate(V);NN=np.concatenate(NN);F=[]
    for i in range(m-1):
        for j in range(n):k=(j+1)%n;F+=[(i*n+j,i*n+k,(i+1)*n+k),(i*n+j,(i+1)*n+k,(i+1)*n+j)]
    add(ob,mat,V,F,None,col,N=NN)
    if cap:
        for i,s in((0,-1),(m-1,1)):q=np.r_[P[i:i+1],V[i*n:(i+1)*n]];add(ob,mat,q,[(0,1+j,1+(j+1)%n)[::s] for j in range(n)],None,col)
def sweep(ob,mat,L,prof,col,uv=(1,1),close=False,flip=False,smooth=False,uo=(0,0)):
    """沿线扫一个断面。L：n×3（地图x,地图y,高）；prof：m×2（往右, 往上）"""
    L=np.asarray(L,float);d=np.gradient(L[:,:2],axis=0);d/=np.hypot(*d.T)[:,None];r=np.c_[-d[:,1],d[:,0]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))];prof=np.asarray(prof,float);prof=np.r_[prof,prof[:1]] if close else prof;m=len(prof);q=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))];V=[];U=[]
    for i in range(len(L)):
        for j in range(m):V.append((L[i,0]+r[i,0]*prof[j,0]-OX,L[i,2]+prof[j,1],L[i,1]+r[i,1]*prof[j,0]-OZ));U.append((s[i]/uv[0]+uo[0],q[j]/uv[1]+uo[1]))
    F=[]
    for i in range(len(L)-1):
        for j in range(m-1):a=i*m+j;F+=[(a,a+1,a+m+1),(a,a+m+1,a+m)]
    F=np.array(F);F=F[:,::-1] if flip else F;add(ob,mat,V,F,U,col,smooth=smooth);return np.array(V).reshape(len(L),m,3)
def save(path,objs,mats,org={}):
    """写 glb。objs: {物件:{材质:(P,N,U,U2,C)}}；mats: {名字:颜色}"""
    J=dict(asset=dict(version='2.0',generator='公路隧道 mod.py'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],materials=[]);bf=bytearray();mi={}
    def acc(a,t,tg,mm=False,ct=5126):
        a=np.ascontiguousarray(a);
        while len(bf)%4:bf.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(bf),byteLength=a.nbytes,target=tg));bf.extend(a.tobytes());d=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=t)
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        if ct==5123 and t!='SCALAR':d['normalized']=True
        J['accessors'].append(d);return len(J['accessors'])-1
    for o,ms in objs.items():
        pr=[];o0=np.array(org.get(o,(0,0,0)),float)
        for m,(P,N,U,U2,C) in ms.items():
            if m not in mi:mi[m]=len(mi);J['materials'].append(dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0.,roughnessFactor=1.)))
            A=np.c_[P-o0,N,U,U2,C];q=np.round(A,4);_,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();A=A[ix].astype(np.float32);at=dict(POSITION=acc(A[:,:3],'VEC3',34962,True),NORMAL=acc(A[:,3:6],'VEC3',34962),TEXCOORD_0=acc(A[:,6:8],'VEC2',34962),TEXCOORD_1=acc(A[:,8:10],'VEC2',34962),COLOR_0=acc((np.clip(A[:,10:14],0,1)*65535).astype(np.uint16),'VEC4',34962,ct=5123));pr.append(dict(attributes=at,indices=acc(inv.astype(np.uint32),'SCALAR',34963,ct=5125),material=mi[m]))
        J['meshes'].append(dict(name=o,primitives=pr));J['nodes'].append(dict(name=o,mesh=len(J['meshes'])-1,**(dict(translation=o0.tolist()) if o in org else {})));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(bf)%4:bf.append(0)
    J['buffers']=[dict(byteLength=len(bf))];j=json.dumps(J,ensure_ascii=False).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bf),0x004E4942)+bytes(bf))
