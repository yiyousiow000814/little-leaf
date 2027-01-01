# 屋里的光算成一块小的立体图：每 10 厘米一格，记「四周照过来多少光、从哪边来」。东西还是共用的，光是这间房自己的
import sys,os
from sel import *
from mathutils.bvhtree import BVHTree
build();bpy.context.view_layer.update()
V=[];T=[];AL=[];SHL=[];EMs=[]
import json
from PIL import Image
lin1=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
tm={}
def alb(k):
    k=k.replace('纱_','')
    if k not in tm:tm[k]=lin1(np.asarray(Image.open(f'tex/{MT[k][0] if k in MT else k[2:]}.png').convert('RGB')).reshape(-1,3)/255).mean(0) if k in MT or k.startswith('图_') else np.array([.5,.5,.5])
    return tm[k]
for key,o in PL:
    if key.startswith(('玻璃','动_窗帘')):continue
    sh_=key.startswith(('墙_','顶_','地_','踢脚','护墙板','瓷砖','动_','地'))
    me=o.data;mw=o.matrix_world;b=len(V);V+=[mw@v.co for v in me.vertices];me.calc_loop_triangles();c=np.empty(len(me.loops)*4,'f4');me.color_attributes['Col'].data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];mats=[alb(m.name) for m in me.materials]
    for t in me.loop_triangles:T.append([b+i for i in t.vertices]);AL.append(c[t.loops[0]]*mats[t.material_index]);SHL.append(sh_)
VW=[];EXT=[0,0,0,0]       # 窗：往里的方向；房间外多算一圈窗洞
for k in KW:
    f_=WIN[k][0];VW.append((k,np.array(dict(S=(0,1,0),N=(0,-1,0),W=(1,0,0),E=(-1,0,0))[f_],float)));EXT[dict(W=0,S=1,E=2,N=3)[f_]]=.30
for s_ in'SNWE':        # 门洞：当成一块中等深浅的板，光不会凭空漏掉
    from shell import sides
    ax_,a_,p_,q_,sg_=sides(RID)[s_]
    for k,u0,u1,z0,z1 in holes(RID,s_):
        if k[0]!='M':continue
        b=len(V);V+=[Vector(AX[ax_]((u,z),a_-sg_*.13)) for u,z in((u0-.05,z0),(u1+.05,z0),(u1+.05,z1+.05),(u0-.05,z1+.05))];T+=[[b,b+1,b+2],[b,b+2,b+3]];AL+=[np.array([.42,.38,.33])]*2;SHL+=[True,True]
for a,b,c,d,z in globals().get('PLUG',()):      # 楼梯口：底下当成一块中等深浅的板
    q=len(V);V+=[Vector(p) for p in((a,b,z),(c,b,z),(c,d,z),(a,d,z))];T+=[[q,q+1,q+2],[q,q+2,q+3]];AL+=[np.array([.30,.24,.18])]*2;SHL+=[True,True]
AL=np.clip(np.array(AL),0,.85);B=BVHTree.FromPolygons(V,T,epsilon=0);print('三角形',len(T))
az=rad(globals().get('AZ',38));sd=-Vector((-sin(az),cos(az),-math.tan(rad(31)))).normalized();SUN=np.array(lin(hx('#ffe6b8')))*9.;SKY=np.array([.62,.78,1.])*3.0;GRD=np.array([.52,.60,.34])*1.5
R0=(X0,Y0,X1,Y1);X0,Y0,X1,Y1=X0-EXT[0],Y0-EXT[1],X1+EXT[2],Y1+EXT[3];DX={'R1':.14,'R3':.12,'K1':.16,'S1':.16,'S2':.14,'S3':.14,'S4':.14,'S6':.14}.get(RID,.12);nx,ny,nz=int(round((X1-X0)/DX))+1,int(round((Y1-Y0)/DX))+1,int(round(H/DX))+1
P=np.stack(np.meshgrid(np.linspace(X0,X1,nx),np.linspace(Y0,Y1,ny),np.linspace(0,H,nz),indexing='ij'),-1).reshape(-1,3);beyond=(P[:,0]<R0[0]-.01)|(P[:,1]<R0[1]-.01)|(P[:,0]>R0[2]+.01)|(P[:,1]>R0[3]+.01);nich=np.zeros(len(P),bool)
for k,d_ in VW:
    f_,c_,z_,w_,h_,b_=WIN[k];u_=P[:,0] if f_ in'SN' else P[:,1];nich|=(abs(u_-c_)<w_/2-.02)&(P[:,2]>z_+.05)&(P[:,2]<z_+h_-.02)&(abs((P[:,1] if f_ in'SN' else P[:,0])-SIDE[f_][0])>.17)&(abs((P[:,1] if f_ in'SN' else P[:,0])-SIDE[f_][0])<.45)
out_=beyond&~nich;Q_=np.array([(R0[0]+R0[2])/2,(R0[1]+R0[3])/2,H/2]);P0=P.copy();P=P+np.sign(Q_-P)*np.minimum(np.abs(Q_-P),.045)
ND=128;i=np.arange(ND)+.5;ph=np.arccos(1-2*i/ND);th=pi*(1+5**.5)*i;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],-1);DV=[Vector(d) for d in D]
def inroom(p):
    r=(p[:,0]>R0[0])&(p[:,0]<R0[2])&(p[:,1]>R0[1])&(p[:,1]<R0[3])&(p[:,2]>0)&(p[:,2]<H)
    for k,d_ in VW:f_,c_,z_,w_,h_,b_=WIN[k];u_,w=(p[:,0],p[:,1]) if f_ in'SN' else (p[:,1],p[:,0]);r|=(abs(u_-c_)<w_/2+.07)&(p[:,2]>z_-.01)&(p[:,2]<z_+h_+.06)&(abs(w-SIDE[f_][0])>.19)&(abs(w-SIDE[f_][0])<.41)
    return r
HI=np.full((len(P),ND),-1,int);HP=np.zeros((len(P),ND,3),'f4');HN=np.zeros((len(P),ND,3),'f4');BK=np.zeros((len(P),ND),bool)
import multiprocessing as mp
NP=int(os.environ.get('NP','4'))
def cast(r):
    hi=np.full((len(r),ND),-1,int);hp=np.zeros((len(r),ND,3),'f4');hn=np.zeros((len(r),ND,3),'f4');bk=np.zeros((len(r),ND),bool)
    for a,i in enumerate(r):
        if out_[i]:bk[a]=True;continue
        p=Vector(P[i])
        for j,d in enumerate(DV):
            l,n,ix,t=B.ray_cast(p,d,12)
            if l is not None:
                if n.dot(d)>0:n=-n;bk[a,j]=not SHL[ix]
                hi[a,j]=ix;hp[a,j]=l+n*.004;hn[a,j]=n
    return hi,hp,hn,bk
def pmap(f,N):
    with mp.get_context('fork').Pool(NP) as po:return po.map(f,np.array_split(np.arange(N),NP*6))
_r=pmap(cast,len(P));HI,HP,HN,BK=[np.concatenate([q[i] for q in _r]) for i in range(4)]
hit=HI>=0;print('射线好了')
q=HP[hit];qn=HN[hit];S_=np.array(sd)
# 太阳照到的地方：在上面撒点，当成一盏盏小灯；窗口也撒点。这样不会有斑点
VA=np.array([tuple(v) for v in V]);TA=np.array(T);g=np.random.default_rng(3);a_,b_,c_=VA[TA[:,0]],VA[TA[:,1]],VA[TA[:,2]];cr=np.cross(b_-a_,c_-a_);ar=np.linalg.norm(cr,axis=1)/2;nT=cr/np.maximum(ar*2,1e-12)[:,None]
M_=260000;ti=g.choice(len(ar),M_,p=ar/ar.sum());r1=np.sqrt(g.random(M_));r2=g.random(M_);pt=a_[ti]*(1-r1)[:,None]+b_[ti]*(r1*(1-r2))[:,None]+c_[ti]*(r1*r2)[:,None];nn=nT[ti];cs=nn@S_;nn=nn*np.sign(cs)[:,None];cs=abs(cs);sh=np.array([B.ray_cast(Vector(p+n*.004),sd,12)[0] is None for p,n in zip(pt,nn)])&inroom(pt+nn*.01)
pt,nn,cs,ti=pt[sh],nn[sh],cs[sh],ti[sh];print('照到太阳的面积',sh.sum()*ar.sum()/M_);K_=min(260,len(pt))
if K_:pk=g.choice(len(pt),K_,replace=False,p=cs/cs.sum());PW=AL[ti[pk]]*SUN/pi*(cs.sum()*ar.sum()/M_/K_);VP,VN=pt[pk]+nn[pk]*.006,nn[pk]
else:VP,VN,PW=[np.zeros((0,3))]*3
LT=[(VP,VN,PW,0)]
for k,d_ in VW:
    f_,c_,z_,w_,h_,b_=WIN[k];n1=max(4,round(w_*7));n2=max(4,round(h_*7));gx,gz=np.meshgrid(np.linspace(-w_/2+.1,w_/2-.1,n1),np.linspace(.1,h_-.1,n2));pp=np.array([wat(k,a+g.uniform(-.04,.04),.20,b+g.uniform(-.04,.04)) for a,b in zip(gx.ravel(),gz.ravel())]);LT.append((pp,np.tile(d_,(len(pp),1)),None,(w_-.2)*(h_-.2)/len(pp)))
if RID in('R3','S3'):      # 过道没有窗：光从客厅那个通口进来
    q_=np.load('/室内/k/vol_R1.npz' if RID=='R3' else '/室内/k/vol_S1.npz');L1=np.median(q_['v'][...,:3],(0,1,2))*1.5;gx,gz=np.meshgrid(np.linspace(-2.3,-1.22,6),np.linspace(.1,2.1,10));pp=np.stack([gx.ravel(),np.full(60,4.0 if RID=='R3' else 4.89),gz.ravel()],-1);LT.append((pp,np.tile([0,1.,0],(60,1)),np.tile(L1*1.2*2.2/60,(60,1)),0))
if RID=='T3':       # 小过道没有窗：光从客厅那个通口进来
    q_=np.load('/室内/k/vol_T1.npz');L1=np.median(q_['v'][...,:3],(0,1,2))*1.5;gx,gz=np.meshgrid(np.linspace(4.8,5.7,5),np.linspace(.1,2.1,10));pp=np.stack([gx.ravel(),np.full(50,3.62),gz.ravel()],-1);LT.append((pp,np.tile([0,1.,0],(50,1)),np.tile(L1*1.1*2.2/50,(50,1)),0))
PL_=[(np.array(l[:3]),np.array(lin(hx('#ffcf94' if l[2]>.5 else '#ff9a4a')))*l[3]*.055) for l in LAMPS if RID in('R3','K1','S3','T2') or l[2]<.5 or l[0]==-4.0]
def nee(p):
    l=np.zeros(3);d=np.zeros(3)
    for X,NV,PWR,WA in LT:
        if not len(X):continue
        r=X-p;t2=(r*r).sum(1);t=np.sqrt(t2);u=r/np.maximum(t,1e-4)[:,None];c=np.clip((-u*NV).sum(1),0,1);w=c/np.maximum(t2,.05 if PWR is None else .09)
        for j in np.nonzero(w>1e-4)[0]:
            if B.ray_cast(Vector(p),Vector(u[j]),t[j]-.012)[0] is not None:w[j]=0
        e=(PWR*w[:,None]) if PWR is not None else np.where(u[:,2:3]>-.05,SKY,GRD)*(w*WA)[:,None];l+=e.sum(0);d+=(e@np.array([.2126,.7152,.0722]))@u
    for X,I_ in PL_:
        r=X-p;t=float(np.linalg.norm(r));u=r/max(t,1e-4)
        if t>.3 and B.ray_cast(Vector(p),Vector(u),t-.28)[0] is not None:continue
        e=I_/max(t*t,.09);l+=e;d+=(e@np.array([.2126,.7152,.0722]))*u
    return l/(4*pi),d/(4*pi)
def _n(r):return np.array([np.concatenate(nee(P[a])) if not out_[a] else np.zeros(6) for a in r])
_r=np.concatenate(pmap(_n,len(P)));DL,DD=_r[:,:3],_r[:,3:]
print('直接的光好了')
al=AL[HI[hit]];miss=np.where(D[:,2:3]>-.05,SKY,GRD);L=np.zeros((len(P),ND,3));L[:]=np.where(nich[:,None,None],miss[None],0)
# 在墙里、东西里的格子不算，用旁边的补
from scipy.ndimage import distance_transform_edt,map_coordinates
inside=(BK.mean(1)>.30)|out_
def samp(vol,pts):
    u=(pts-np.array([X0,Y0,0]))/np.array([X1-X0,Y1-Y0,H])*np.array([nx-1,ny-1,nz-1]);return np.stack([map_coordinates(vol[...,c],u.T,order=1,mode='nearest') for c in range(vol.shape[-1])],-1)
idx=distance_transform_edt(inside.reshape(nx,ny,nz),return_distances=False,return_indices=True) if inside.any() else None
from scipy.ndimage import gaussian_filter as gf
ok_=(~inside).reshape(nx,ny,nz).astype(float)
def fill(v):
    w=gf(ok_,1.);s=np.stack([gf(v[...,i]*ok_,1.) for i in range(v.shape[-1])],-1)/np.maximum(w,1e-3)[...,None];g=w>.08;j=distance_transform_edt(~g,return_distances=False,return_indices=True);return s[tuple(j)]
vol=None
for it in range(6):
    E=np.zeros((len(q),3))
    if vol is not None:
        l0=samp(vol[...,:3],q);d=samp(vol[...,3:],q);E=E+l0*pi*np.clip(1+(d*qn).sum(-1,keepdims=True),.1,2.)
    L[hit]=al*E/pi
    WT=np.array([.2126,.7152,.0722]);m=L.mean(1)+DL;Y=L@WT;d1=2*((Y[...,None]*D[None]).mean(1)+DD)/np.maximum(m@WT,1e-6)[:,None];vol=np.concatenate([fill(m.reshape(nx,ny,nz,3)),fill(d1.reshape(nx,ny,nz,3))],-1);print(it,np.median(vol[...,:3],(0,1,2)))
np.savez(f'/室内/k/vol_{RID}.npz',v=vol.astype('f4'),lo=[X0,Y0,0],hi=[X1,Y1,H]);print(nx,ny,nz,inside.sum(),np.quantile(vol[...,:3],[.01,.1,.5,.9,.99]))
