# ================= 明暗：灯照到多亮（UV2.x）、天光进来多少（UV2.y）、角落软影（颜色的 a）。跟公路隧道同一套算法，两个洞分开算
import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
OB=mk.OB
def scene(f):
    t=np.concatenate([np.concatenate([a[0] for a in v]).reshape(-1,3,3) for k,v in OB.items() if f(*k)]).astype(np.float32);s=rts.EmbreeScene();TriangleMesh(s,t);return s
SC=scene(lambda o,m:o!='挡光壳' and m not in('灯罩','玻璃','叶','反光') and not o.startswith('灯'));SL=scene(lambda o,m:o.startswith(('洞身','凹洞','盖土','洞口','逃生门','门扇')) and m in('墙板','拱顶','柏油','草地','沙地','石','护墙'))
def occ(s,o,d,far):return s.run(o.astype(np.float32),d.astype(np.float32),(far).astype(np.float32),query='OCCLUDED')
REF=.33
g_=np.arange(32);ph=g_*2.39996;cz_=np.sqrt(1-(g_+.5)/32);st_=np.sqrt(1-cz_*cz_);HEM=np.c_[st_*np.cos(ph),st_*np.sin(ph),cz_]
from scipy.sparse import csr_matrix
from scipy.ndimage import map_coordinates
class Bake:          # 一个洞
    def __init__(b,k,n):
        T.k,T.n=k,n;b.k=k;b.n=n;L=[l for l in LAMPS if l.get('洞')==n];b.P=np.array([np.array(l['位置'])+np.array(l['沿线'])*q for l in L for q in(-.9,0,.9)]);b.D=np.repeat([l['朝'] for l in L],3,0);b.S=np.repeat([l['s'] for l in L],3);b.NI=[(c,q) for m,c,q in NICHE if m==n];b.op=[]
        for p in PO:
            x=np.linspace(-W+.4,W-.4,12);h=np.linspace(.3,CR-.3,7);X_,Hh=np.meshgrid(x,h);q=Hh<SPR+RISE*np.sqrt(np.maximum(1-(X_/W)**2,0))-.1;X_,Hh=X_[q],Hh[q];Q=X3(np.full(len(X_),p.s-p.sg*.9),X_,Hh);b.op.append((Q,D3(p.o),(x[1]-x[0])*(h[1]-h[0]),p))
        gs=b.gs=np.arange(1.,LEN,2.);xl,xr_=sorted((-k*RIN(-k),k*RIN(k)));z=np.linspace(xl,xr_,7);pf=[(x0,0,x1,0,(0,1),.28) for x0,x1 in zip(z[:-1],z[1:])]+[(xr_,HK,W,HK,(0,1),.5),(W,HK,W,1.5,(-1,0),.72),(W,1.5,W,HD,(-1,0),.72)];t=np.linspace(0,np.pi,11);e_=ell(t);pf+=[(*e_[i],*e_[i+1],(-math.cos((t[i]+t[i+1])/2)/W,-math.sin((t[i]+t[i+1])/2)/RISE),.62) for i in range(10)]+[(-W,HD,-W,1.5,(1,0),.72),(-W,1.5,-W,HK,(1,0),.72),(-W,HK,xl,HK,(0,1),.5)]
        m=b.m=len(pf);n_=b.nn=len(gs);Sg=np.repeat(gs,m);cx=np.array([(a+c)/2 for a,_,c,_,_,_ in pf]);ch=np.array([(h0+d)/2 for _,h0,_,d,_,_ in pf]);ar=np.array([math.hypot(c-a,d-h0) for a,h0,c,d,_,_ in pf])*2.;rho=np.tile([q[5] for q in pf],n_);GP=X3(Sg,np.tile(cx,n_),np.tile(ch,n_));nv=np.array([q[4] for q in pf],float);nv/=np.hypot(*nv.T)[:,None];_,nr_,_=at(Sg);GN=D3_(nr_)*np.tile(nv[:,0],n_)[:,None]+up*np.tile(nv[:,1],n_)[:,None];GP=GP+GN*.12;AR=np.tile(ar,n_);d0=b.direct(GP,GN,Sg);d1=b.dayd(GP,GN,Sg);I=[];J=[];Kf=[]
        for i in range(n_*m):
            j=np.arange(max(0,(i//m-14)*m),min(n_*m,(i//m+15)*m));v=GP[j]-GP[i];r=np.linalg.norm(v,axis=1);r[r<1e-6]=1e9;v/=r[:,None];c1=v@GN[i];c2=-(v*GN[j]).sum(1);ok=(c1>.01)&(c2>.01);j,r,c1,c2=j[ok],r[ok],c1[ok],c2[ok];I.append(np.full(len(j),i));J.append(j);Kf.append(c1*c2*AR[j]/(np.pi*(r*r+AR[j]*.25)))
        M=csr_matrix((np.concatenate(Kf),(np.concatenate(I),np.concatenate(J))),shape=(n_*m,)*2);rs=np.asarray(M.sum(1)).ravel();M=M.multiply(1/np.maximum(rs,1.)[:,None]).tocsr()
        def bounce(d):
            ind=np.zeros_like(d)
            for _ in range(9):ind=M@(rho*(d+ind))
            return ind
        b.i0,b.i1=bounce(d0),bounce(d1);ang=np.arctan2(ch-2.2,cx)%(2*np.pi);b.o=np.argsort(ang);b.an=ang[b.o]
    def direct(b,P,N,S,nic=False):
        E=np.zeros(len(P));od=np.argsort(S);So=S[od]
        for p,dr_,sl in zip(b.P,b.D,b.S):
            k=od[np.searchsorted(So,sl-15):np.searchsorted(So,sl+15)];v=p-P[k];r=np.linalg.norm(v,axis=1);v=v/np.maximum(r,1e-3)[:,None];cr=(v*N[k]).sum(1);ce=-(v@dr_);ok=(cr>0)&(ce>-.25);k,v,r,cr,ce=k[ok],v[ok],r[ok],cr[ok],ce[ok]
            if not len(k):continue
            h=np.full(len(k),.45) if nic else occ(SL,P[k]+N[k]*.04,v,r-.25)<0;E[k]+=cr*np.clip(ce*.85+.25,0,1)/(r*r+.35)*np.clip(1-(r/15)**4,0,1)*h*.62
        for c,q in b.NI:
            k=np.where(np.abs(S-c)<5)[0];v=q-P[k];r=np.linalg.norm(v,axis=1);v/=np.maximum(r,1e-3)[:,None];cr=np.clip((v*N[k]).sum(1),0,1);E[k]+=.24*cr/(r*r+.45)*np.clip(1-(r/5)**2,0,1)*(np.ones(len(k)) if nic else occ(SL,P[k]+N[k]*.04,v,np.maximum(r-.15,.01))<0)
        return E
    def dayd(b,P,N,S):
        E=np.zeros(len(P))
        for Q,o,A,p in b.op:
            k0=np.where((S if p.sg>0 else LEN-S)<70)[0]
            for q in Q:
                v=q-P[k0];r=np.linalg.norm(v,axis=1);v=v/np.maximum(r,1e-3)[:,None];cr=(v*N[k0]).sum(1);ce=v@o;ok=(cr>0)&(ce>.02);k=k0[ok];h=occ(SL,P[k]+N[k]*.04,v[ok],np.maximum(r[ok]-.05,.01))<0;L=np.where(v[ok][:,1]>.03,1.,.62);E[k]+=np.where(h,L*cr[ok]*ce[ok]*A/(np.pi*(r[ok]**2+A*.3)),0)
        return np.minimum(E,1)
    def look(b,ind,S,x,h):
        g=ind.reshape(b.nn,b.m)[:,b.o];g=np.c_[g[:,-1],g,g[:,0]];A=np.r_[b.an[-1]-2*np.pi,b.an,b.an[0]+2*np.pi];a=np.arctan2(h-2.2,x)%(2*np.pi);return map_coordinates(g,[np.clip((S-b.gs[0])/2.,0,b.nn-1),np.interp(a,A,np.arange(len(A)))],order=1,mode='nearest')
BK={n:Bake(k,n) for k,n in((-1,'左'),(1,'右'))};print('反弹 %.0f 秒'%(time.time()-T0),flush=True)
def edge_lam(p):          # 洞口那条线上，洞里的路有多亮：外面从这个数慢慢暗下去
    B=BK['左'];T.k,T.n=-1,'左';P=X3(np.full(5,.6 if p.sg>0 else LEN-.6),np.linspace(-3.5,3.5,5),np.full(5,.0));S=np.full(5,.6 if p.sg>0 else LEN-.6);return float(((B.direct(P,np.tile(up,(5,1)),S)+B.look(B.i0,S,np.linspace(-3.5,3.5,5),np.zeros(5)))/REF).mean())
EL={p.nm:edge_lam(p) for p in PO};print('洞口的路',EL)
def bake(P,N,ob,mat):
    key=np.round(np.c_[P,N],3);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();p,nn=P[ix],N[ix];n=next((c for c in '左右' if ob.split('_')[0].endswith(c)),None);s,x,rz=sx(p[:,0]+OX,p[:,2]+OZ);h=p[:,1]-rz;outdoor=n is None
    ins=np.zeros(len(p),bool) if outdoor else (s>-.02)&(s<LEN+.02)
    if ob.startswith('洞口'):          # 喇叭口里面那一圈算洞里
        pq=next(q for q in PO if ob.endswith(q.nm));u_,t_=pq.loc(p[:,0]+OX,p[:,2]+OZ)
    b1=np.cross(nn,np.where(np.abs(nn[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));b1/=np.maximum(np.linalg.norm(b1,axis=1),1e-9)[:,None];b2=np.cross(nn,b1);R=np.where(ins,1.1,2.8);ao=np.zeros(len(p));org=p
    if not outdoor and ob.startswith('洞身') and mat in('墙板','拱顶'):
        org=p+nn*.10;ao=np.clip(.74+.26*(h-HK-.35)/.45,.74,1)*np.clip(.82+.18*(2.72-h)/.25,.82,1) if mat=='墙板' else np.where(h<3.2,.86,np.clip(.86+.14*(h-3.2)/.5,.86,1))
    else:
        for v in HEM:d=(b1*v[0]+b2*v[1]+nn*v[2]).astype(np.float32);ds=SC.run((p+nn*.015).astype(np.float32),d,R.astype(np.float32),query='DISTANCE');ao+=np.clip(ds/R,0,1)
        ao=(ao/len(HEM))**.9
    day=np.ones(len(p));lam=np.zeros(len(p))
    if not outdoor:
        B=BK[n];x=x-B.k*TCU;nic=ob.startswith('凹洞') and mat in('墙板','拱顶','铺石');S=np.clip(s,0,LEN);lam=(B.direct(org,nn,S,nic)+B.look(B.i0,S,x,h)*(.55+.45*ao))/REF;e=B.dayd(org,nn,S)+B.look(B.i1,S,x,h);dp=np.minimum(s,LEN-s);f=np.clip(1-dp/1.6,0,1)**1.3;day=np.clip(e*1.55,0,1)*(1-f)+np.maximum(e*1.55,.85)*f;day=np.clip(day,0,1)
        if ob.startswith(('逃生门','门扇','门臂')):y=np.clip((np.abs(x)-W)/.9,0,1);lam=lam*(1-.55*y)+.25*y
    else:
        for q,pw,rad in GLOW:v=q-p;r=np.linalg.norm(v,axis=1);k=r<rad;lam[k]+=(np.clip((v*nn).sum(1)/np.maximum(r,.05)*.8+.2,0,1)/(r*r+.5)*np.clip(1-(r/rad)**2,0,1)*pw)[k]
        if ob.startswith('洞口'):          # 洞里的灯照到喇叭口
            for q in PO:
                if ob.endswith(q.nm):u_,t_=q.loc(p[:,0]+OX,p[:,2]+OZ);hh=p[:,1]-q.z;cx=np.where(u_>0,TCU,-TCU);toin=-(nn[:,0]*(u_-cx)*q.r[0]+nn[:,2]*(u_-cx)*q.r[1])/W-nn[:,1]*(hh-2.5)/4;lam+=np.clip(toin,0,1)*np.clip(1-t_/1.6,0,1)*.80*(np.abs(u_-cx)<W+.5)*(hh<CR+.5)
        if ob.startswith('路边'):
            for q in PO:
                if ob.endswith(q.nm):_,t_=q.loc(p[:,0]+OX,p[:,2]+OZ);s_,x_,_=sx(p[:,0]+OX,p[:,2]+OZ);lam+=np.clip(.35+.65*nn[:,1],0,1)*(EL[q.nm]*np.exp(-np.maximum(t_-1,0)/6.5)*np.clip(1.12-np.maximum(np.abs(np.abs(x_)-TCU)-5,0)/4,0,1))
        st=lampE(p,nn)          # 路灯：存在 UV2.y 超过 1 的部分，白天程序会关掉
        for q in PO:_,t_=q.loc(p[:,0]+OX,p[:,2]+OZ);st=st*np.where(np.abs(s-q.s)<60,np.clip((t_+.2)/4.5,0,1) if ob.startswith('路边') else 1.,1.)
        day=1+np.clip(st,0,4)/8
    return ao[inv],day[inv],lam[inv]
exec(open('rotor.py').read());exec(open('lamppost.py').read())
FILES=dict(洞身=('洞身',),灯和牌子=('灯','牌子','凹洞','设备','逃生门','门扇','门臂'),栏杆=('栏杆',),洞口=('洞口','路边','护坡'),盖土=('盖土','藤','通风井'),挡光壳=('挡光壳',));tot={};ALL={}
for fn,pre in FILES.items():
    o={}
    for (ob,mat),v in OB.items():
        if not ob.startswith(pre):continue
        P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)]
        if mat in('影','叶','灯罩','反光'):ao,day,lam=np.ones(len(P)),1+(np.clip(lampE(P,np.tile(up,(len(P),1))),0,4)/8 if mat=='叶' else np.zeros(len(P))),np.zeros(len(P))
        else:ao,day,lam=bake(P,N,ob,mat)
        o.setdefault(ob,{})[mat]=(P,N,U,np.c_[lam,day],np.c_[Cc,ao]);tot[mat]=tot.get(mat,0)+len(P)//3;ALL.setdefault(mat,[]).append(np.c_[lam,day,ao][:: 7] if not ob.startswith(('洞口','路边','盖土')) else np.zeros((0,3)))
    save(OUT+fn+'.glb',o,None,ORG);print(fn,os.path.getsize(OUT+fn+'.glb')//1024,'KB',sum(len(a[0])//3 for m_ in o.values() for a in m_.values()),'面 %.0f 秒'%(time.time()-T0),flush=True)
np.concatenate(COL).astype(np.float32).tofile(OUT+'碰撞.bin');INST=np.array(INST,np.float32);INST=np.c_[INST,lampE(INST[:,:3].astype(float),np.tile(up,(len(INST),1)))].astype(np.float32);INST.tofile(OUT+'草.bin');PLANT=np.array(PLANT,np.float32);PLANT=np.c_[PLANT,lampE(PLANT[:,1:4].astype(float),np.tile(up,(len(PLANT),1)))].astype(np.float32);PLANT.tofile(OUT+'植物.bin')
GEAR['灯']=[dict(位置=[round(v,3) for v in l['位置']]) for i,l in enumerate(LAMPS) if '洞口' in l or round(l['s']/4)%3==0]
GEAR['路灯']=[q for q in ROADL if not q.pop('标准路段')];json.dump(GEAR,open(OUT+'灯.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(长=LEN,从=SA,到=SB,原点=[OX,OZ],逃生门=XS,凹洞=NS,方向牌=ES,风机=FS,车道灯=SL_ if 'SL_' in globals() else None,地形=dict(说明='这些圈里的老地面拿掉，换成盖土_*；边上的高度就是原来的地面（地图坐标 x、y）',圈=[np.round(np.array(P_.exterior.coords),2).tolist() for P_ in PATCH+FPATCH]),洞口={p.nm:dict(中心=[round(float(v),3) for v in p.c],路面高=round(p.z,3),朝外=[round(float(v),4) for v in p.o]) for p in PO}),open(OUT+'尺寸和位置.json','w'),ensure_ascii=False)
print('合计',sum(tot.values()),'面',{k:v for k,v in sorted(tot.items(),key=lambda a:-a[1])})
for m_ in('柏油','墙板','拱顶','铺石'):q=np.concatenate(ALL[m_]);print(m_,'灯 5/50/95%',np.round(np.percentile(q[:,0],[5,50,95]),2),'天光',np.round(np.percentile(q[:,1],[5,50,95]),2))
