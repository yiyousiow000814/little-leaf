# ================= 明暗。光只在这里算：灯照到多亮（UV2.x）、天光进来多少（UV2.y）、角落软影（颜色的 a）
import time,embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
t0=time.time();OB=mk.OB
def scene(f):
    t=np.concatenate([np.concatenate([a[0] for a in v]).reshape(-1,3,3) for k,v in OB.items() if f(*k) and not k[0].startswith('远')]).astype(np.float32);s=rts.EmbreeScene();TriangleMesh(s,t);return s
SC=scene(lambda o,m:o!='挡光壳' and m not in('灯罩','玻璃','叶','反光') and not o.startswith('灯'));SL=scene(lambda o,m:o.startswith(('洞身','凹洞','盖土','洞口')) and m in('墙板','石砌','拱顶','柏油','草地','沙地','石') )       # 挡灯光的：不算栏杆、灯和牌子自己
LP=[l for l in LAMPS if '沿线' in l];LP_P=np.array([np.array(l['位置'])-[OX,0,OZ]+np.array(l['沿线'])*q for l in LP for q in(-.4,0,.4)]);LP_D=np.repeat([l['朝'] for l in LP],3,0)
def occ(s,o,d,far):return s.run(o.astype(np.float32),d.astype(np.float32),(far).astype(np.float32),query='OCCLUDED')
def direct(P,N,S,nic=False):
    E=np.zeros(len(P));Sl=np.repeat([l['离东口'] for l in LP],3)
    for p,dr,sl in zip(LP_P,LP_D,Sl):
        k=np.where(np.abs(S-sl)<24)[0];v=p-P[k];r=np.linalg.norm(v,axis=1);v/=np.maximum(r,1e-3)[:,None];cr=(v*N[k]).sum(1);ce=-(v@dr);ok=(cr>0)&(ce>-.25);k,v,r,cr,ce=k[ok],v[ok],r[ok],cr[ok],ce[ok]
        if not len(k):continue
        h=np.full(len(k),.45) if nic else occ(SL,P[k]+N[k]*.04,v,r-.25)<0;e=cr*np.clip(ce*.85+.25,0,1)/(r*r+.35)*np.clip(1-(r/24)**4,0,1);E[k]+=e*h
    for c,e,q in NICHE:
        k=np.where(np.abs(S-c)<5)[0];v=q-P[k];r=np.linalg.norm(v,axis=1);v/=np.maximum(r,1e-3)[:,None];cr=np.clip((v*N[k]).sum(1),0,1);E[k]+=.24*cr/(r*r+.45)*np.clip(1-(r/5)**2,0,1)*(np.ones(len(k)) if nic else occ(SL,P[k]+N[k]*.04,v,np.maximum(r-.15,.01))<0)
    return E
# 洞口的天：把洞口当成一块发光的面
OPN=[]
for p in PO:
    x=np.linspace(-W+.4,W-.4,14);h=np.linspace(.3,CR-.3,7);X_,H_=np.meshgrid(x,h);k=H_<SPR+RISE*np.sqrt(np.maximum(1-(X_/W)**2,0))-.1;X_,H_=X_[k],H_[k];Q=np.array([W3(p.xy(a),p.z+b) for a,b in zip(X_,H_)]);OPN.append((Q,D3(p.o),(x[1]-x[0])*(h[1]-h[0]),p))
def dayd(P,N,S):
    E=np.zeros(len(P))
    for Q,o,A,p in OPN:
        dp=S if p.sg>0 else LEN-S;k0=np.where(dp<70)[0]
        for q in Q:
            v=q-P[k0];r=np.linalg.norm(v,axis=1);v=v/np.maximum(r,1e-3)[:,None];cr=(v*N[k0]).sum(1);ce=v@o;ok=(cr>0)&(ce>.02);k=k0[ok];h=occ(SL,P[k]+N[k]*.04,v[ok],r[ok]-.05)<0;L=np.where(v[ok][:,1]>.03,1.,.62);E[k]+=np.where(h,L*cr[ok]*ce[ok]*A/(np.pi*(r[ok]**2+A*.3)),0)
    return np.minimum(E,1)
# 反弹光：粗格子上算
gs=np.arange(.75,LEN,1.5);pf=[(x0,0,x1,0,(0,1),.28) for x0,x1 in zip(np.linspace(-RH,RH,7)[:-1],np.linspace(-RH,RH,7)[1:])]
pf+=[(RH,HK,W,HK,(0,1),.5),(W,HK,W,1.5,(-1,0),.72),(W,1.5,W,HD,(-1,0),.72)];t=np.linspace(0,np.pi,11);e_=ell(t);pf+=[(*e_[i],*e_[i+1],(-math.cos((t[i]+t[i+1])/2)/W,-math.sin((t[i]+t[i+1])/2)/RISE),.62) for i in range(10)];pf+=[(-W,HD,-W,1.5,(1,0),.72),(-W,1.5,-W,HK,(1,0),.72),(-W,HK,-RH,HK,(0,1),.5)]
m=len(pf);n=len(gs);S_g=np.repeat(gs,m);cx=np.array([(a+c)/2 for a,b,c,d,_,_ in pf]);ch=np.array([(b+d)/2 for a,b,c,d,_,_ in pf]);ar=np.array([math.hypot(c-a,d-b) for a,b,c,d,_,_ in pf])*1.5;rho=np.tile([q[5] for q in pf],n);GP=X3(S_g,np.tile(cx,n),np.tile(ch,n));nv=np.array([q[4] for q in pf],float);nv/=np.hypot(*nv.T)[:,None];_,nr_,_=at(S_g);GN=D3_(nr_)*np.tile(nv[:,0],n)[:,None]+up*np.tile(nv[:,1],n)[:,None];GP=GP+GN*.12;AR=np.tile(ar,n)
d0=direct(GP,GN,S_g);d1=dayd(GP,GN,S_g);I=[];J=[];Kf=[]
for i in range(n*m):
    j=np.where(np.abs(S_g-S_g[i])<32)[0];v=GP[j]-GP[i];r=np.linalg.norm(v,axis=1);r[r<1e-6]=1e9;v/=r[:,None];c1=(v@GN[i]);c2=-(v*GN[j]).sum(1);ok=(c1>.01)&(c2>.01);j,v,r,c1,c2=j[ok],v[ok],r[ok],c1[ok],c2[ok];far=r>14
    if far.any():
        h=np.ones(len(j),bool);h[far]=occ(SL,np.tile(GP[i],(far.sum(),1)),v[far],r[far]-.2)<0;j,r,c1,c2=j[h],r[h],c1[h],c2[h]
    f=c1*c2*AR[j]/(np.pi*(r*r+AR[j]*.25));I.append(np.full(len(j),i));J.append(j);Kf.append(f)
from scipy.sparse import csr_matrix
M=csr_matrix((np.concatenate(Kf),(np.concatenate(I),np.concatenate(J))),shape=(n*m,)*2);rs=np.asarray(M.sum(1)).ravel();M=M.multiply(1/np.maximum(rs,1.)[:,None]).tocsr()
def bounce(d):
    B=d.copy();ind=np.zeros_like(d)
    for _ in range(9):ind=M@(rho*(d+ind))
    return ind
i0,i1=bounce(d0),bounce(d1);print('反弹 %.0f 秒'%(time.time()-t0),'灯 直接/反弹',d0.mean(),i0.mean(),flush=True)
from scipy.ndimage import map_coordinates
ang=np.unwrap(np.r_[np.arctan2(ch-2.2,cx)]);o_=np.argsort(ang%(2*np.pi));an=(ang%(2*np.pi))[o_]
def look(ind,S,x,h):
    g=ind.reshape(n,m)[:,o_];g=np.c_[g[:,-1],g,g[:,0]];A=np.r_[an[-1]-2*np.pi,an,an[0]+2*np.pi];a=np.arctan2(h-2.2,x)%(2*np.pi);return map_coordinates(g,[np.clip((S-gs[0])/1.5,0,n-1),np.interp(a,A,np.arange(len(A)))],order=1,mode='nearest')
REF=.26          # 这么亮算 1
g_=np.arange(32);ph=g_*2.39996;cz_=np.sqrt(1-(g_+.5)/32);st_=np.sqrt(1-cz_*cz_);HEM=np.c_[st_*np.cos(ph),st_*np.sin(ph),cz_]
def bake(P,N,ob,mat=''):
    key=np.round(np.c_[P,N],3);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();p,nn=P[ix],N[ix];s,x,rz=sx(p[:,0]+OX,p[:,2]+OZ);h=p[:,1]-rz;ins=(s>-.02)&(s<LEN+.02)&(np.abs(x)<W+1.)&(h<CR+.2)&(not ob.startswith(('盖土','翼墙','藤')))
    if ob.startswith('洞口'):          # 洞口外面那一面不算洞里
        for q in PO:u_,t_=q.loc(p[:,0]+OX,p[:,2]+OZ);ins&=~(t_>-.02)
    b1=np.cross(nn,np.where(np.abs(nn[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));b1/=np.maximum(np.linalg.norm(b1,axis=1),1e-9)[:,None];b2=np.cross(nn,b1);R=np.where(ins,1.1,2.8);ao=np.zeros(len(p))
    for v in HEM:d=(b1*v[0]+b2*v[1]+nn*v[2]).astype(np.float32);ds=SC.run((p+nn*.015).astype(np.float32),d,R.astype(np.float32),query='DISTANCE');ao+=np.clip(ds/R,0,1)
    ao=(ao/len(HEM))**.9;org=p
    if ob.startswith('洞身') and mat in('墙板','石砌','拱顶'):          # 大墙面：软影用算式，不用射线，免得一格一格
        org=p+nn*.10;nc=np.array([abs(c-0)<1e9 for c in s]);ao=np.where(h<HD-.1,np.clip(.74+.26*(h-HK-.35)/.45,.74,1)*np.clip(.82+.18*(2.72-h)/.25,.82,1),np.clip(.80+.20*(h-3.2)/.5,.80,1)) if mat!='拱顶' else np.where(h<3.2,.86,np.clip(.86+.14*(h-3.2)/.5,.86,1))
    day=np.ones(len(p));lam=np.zeros(len(p));k=ins
    if k.any():
        lam[k]=(direct(org[k],nn[k],s[k],ob.startswith('凹洞') and mat in('墙板','拱顶','铺石'))+look(i0,s[k],x[k],h[k])*(.55+.45*ao[k]))/REF;e=(dayd(org[k],nn[k],s[k])+look(i1,s[k],x[k],h[k]));dp=np.minimum(s[k],LEN-s[k]);f=np.clip(1-dp/1.3,0,1)**1.5;day[k]=np.clip(e*1.55,0,1)*(1-f)+np.maximum(e*1.55,.8)*f;day=np.clip(day,0,1)
    if ob.startswith(('洞口','翼墙','盖土')):          # 洞口两盏灯笼，晚上照在墙上和地上
        for q in GLOW:v=q-p;r=np.linalg.norm(v,axis=1);lam=lam+np.where(ins,0,np.clip((v*nn).sum(1)/np.maximum(r,.05)*.8+.2,0,1)/(r*r+.5)*np.clip(1-(r/9)**2,0,1)*1.3)
    return ao[inv],day[inv],lam[inv]
exec(open('/home/user/tn/mk/rotor.py').read())
FILES=dict(洞身=('洞身',),灯和牌子=('灯_','牌子','凹洞','设备','检修门','门扇'),栏杆=('栏杆',),洞口和翼墙=('洞口','翼墙'),盖土=('盖土','藤'),挡光壳=('挡光壳',),远处=('远',));tot={};ALL={}
import slim,pickle
BK={};GP_={}
for fn,pre in FILES.items():
    for (ob,mat),v in OB.items():
        if not ob.startswith(pre):continue
        P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)];gid=np.repeat([a[4] for a in v],[len(a[0]) for a in v])
        if mat in('影','叶'):ao,day,lam=np.ones(len(P)),np.ones(len(P)),np.zeros(len(P))
        else:ao,day,lam=bake(P,N,ob.lstrip('远'),mat);ao=np.ones(len(P)) if ob.startswith('远盖土') else ao
        Q=(P,N,U,np.c_[lam,day],np.c_[Cc,ao]);k=gid<0;BK.setdefault(fn,{}).setdefault(ob,{}).setdefault(mat,[]).append(tuple(q[k] for q in Q));tot[mat]=tot.get(mat,0)+len(P)//3;ALL.setdefault(mat,[]).append(np.c_[P,lam,day,ao])
        for g in np.unique(gid[~k]):b=gid==g;GP_.setdefault((slim.GI[g][0],mat),{})[int(g)]=(ob,*[q[b] for q in Q]);
TP,back,er=slim.cluster(GP_)
fno={ob:fn for fn,d in BK.items() for ob in d}
for mat,g in back:
    ob,*Q=GP_[slim.GI[g][0],mat][g];BK[fno[ob]][ob][mat].append(tuple(Q))
print('重复零件',len(TP),'种',sum(len(t['件']) for t in TP),'件；放回',len(back),'；光差最大',[(round(a,3),b,c) for a,b,c in er[:4]])
pickle.dump(TP,open(OUT+'零件.pkl','wb'))
for fn,d in BK.items():
    o={ob:{m:tuple(np.concatenate([q[i] for q in v]) for i in range(5)) for m,v in ms.items() if sum(len(q[0]) for q in v)} for ob,ms in d.items()};o={k:v for k,v in o.items() if v}
    slim.save(OUT+fn+'.glb',o,ORG,fn!='盖土');print(fn,os.path.getsize(OUT+fn+'.glb')//1024,'KB %.0f 秒'%(time.time()-t0),flush=True)
c_=np.concatenate(COL).reshape(-1,3);_,ix,inv=np.unique(np.round(c_,3),axis=0,return_index=True,return_inverse=True);np.r_[np.array([len(ix),len(inv)],np.uint32).view(np.uint8),c_[ix].astype(np.float32).ravel().view(np.uint8),inv.ravel().astype(np.uint32).view(np.uint8)].tofile(OUT+'碰撞.bin')
# 草：头 7 个数（几丛、三个最小、三个格距），再是位置 uint16×3，转角、大小、红绿蓝各一个字节
g_=np.array(INST,float).reshape(-1,8);lo=g_[:,:3].min(0) if len(g_) else np.zeros(3);sp=np.maximum(np.ptp(g_[:,:3],0),.01)/65535 if len(g_) else np.ones(3);np.r_[np.array([len(g_),*lo,*sp],np.float32).view(np.uint8),np.round((g_[:,:3]-lo)/sp).astype(np.uint16).ravel().view(np.uint8),np.round(np.c_[g_[:,3]/(2*np.pi)*255,(g_[:,4]-.8)*255,g_[:,5:8]*255]).clip(0,255).astype(np.uint8).ravel()].tofile(OUT+'草.bin')
json.dump(dict(原点=[OX,OZ],灯=LAMPS,**GEAR),open(OUT+'灯.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(长=round(float(LEN),2),凹洞=[dict(离东口=round(c,2),哪边='右' if e>0 else '左') for c,e in NS],方向牌=SG,导向牌=BEND,灯=len([l for l in LAMPS if '沿线' in l]),石圈=[round(float(s),2) for s in RS],洞口={p.nm:dict(中心=[round(float(v),3) for v in p.c],路面高=round(p.z,3),朝外=[round(float(v),4) for v in p.o]) for p in PO},中线=np.round(at(np.arange(0,LEN+.01,2.))[0],3).tolist()),open(OUT+'尺寸和位置.json','w'),ensure_ascii=False)
print(tot,'草',len(INST),'碰撞',sum(len(c) for c in COL)//3)
for m_ in('柏油','墙板','拱顶','铺石'):q=np.concatenate(ALL[m_]);print(m_,'灯 5/50/95%',np.round(np.percentile(q[:,3],[5,50,95]),2),'天光',np.round(np.percentile(q[:,4],[5,50,95]),2))
# ---- 查：车和人过得去吗
bad={}
for (ob,mat),v in OB.items():
    if ob.startswith(('盖土','挡光','翼墙','藤','远')):continue
    P=np.concatenate([a[0] for a in v]);s,x,rz=sx(P[:,0]+OX,P[:,2]+OZ);h=P[:,1]-rz;i=(s>-.9)&(s<LEN+.9);m1=i&(np.abs(x)<RH-.4)&(h>.06)&(h<4.7);m2=i&(np.abs(x)>(KB+.05 if NAR else 6.40))&(np.abs(x)<W-.13)&(h>HK+.05)&(h<2.1+HK-.06)
    if m1.any():bad[(ob,mat,'车')]=(int(m1.sum()),np.round([s[m1][0],x[m1][0],h[m1][0]],2).tolist())
    if m2.any():bad[(ob,mat,'人')]=(int(m2.sum()),np.round([s[m2][0],x[m2][0],h[m2][0]],2).tolist())
print('挡路的东西',bad)
