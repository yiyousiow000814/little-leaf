# 烤软影和晚上的灯光，写成 Godot 读的文件。python3 bake.py <方向数> [noin] [nosq]
import sys,os,struct,time
sys.path.insert(0,'/tmp/k');from multiprocessing import Pool
t0=time.time();AON=int(sys.argv[1]);FL=sys.argv[2:];sys.argv=['x']+(['noin'] if 'noin' in FL else [])
exec(open('/tmp/k/tower.py').read())
if 'nosq' not in FL:exec(open('/tmp/k/square.py').read())
exec(open('/tmp/k/wallface.py').read())
POS={'大钟':(0,BELLY if 'BELLY' in globals() else 14.35,0),'风向标':(0,VANEY,0)}
ROT={}
for n,p in DOORPOS.items():POS[n]=tuple((TF[0]@np.array((*p,1)))[:3]);ROT[n]=TF[0]
ANG={n:float(FA[0]) for n in DOORPOS};OBJ=globals().get('OBJ',{})
if 'PENDY' in globals():POS['摆']=(0,PENDY,.48)
for n,(p,a) in OBJ.items():POS[n]=tuple(p);ROT[n]=ry(a);ANG[n]=float(a)
LAMPS=globals().get('LAMPS',[])   # (x,y,z,强度,半径)
import bpy;from mathutils.bvhtree import BVHTree
D={}
for k,v in G.items():
    D[k]=[np.concatenate([a[i] for a in v]) for i in range(5)]
    if k[0] in OBJ:M_=ROT[k[0]][:3,:3];D[k][0]=(D[k][0]-np.array(POS[k[0]]))@M_;D[k][1]=D[k][1]@M_   # 换成自己的原点
def world(n,P):
    if n in ROT:P=P@ROT[n][:3,:3].T
    return P+np.array(POS.get(n,(0,0,0)))
SKIPCAST={'玻璃','玻璃暗','叶','草'}
NOB={'时针','分针','风向标','摆'}
cast=[world(n,d[0]) for (n,m),d in D.items() if m not in SKIPCAST and n not in NOB]
ground=np.array([(-60,-3.,-60),(60,-3.,-60),(60,-3.,60),(-60,-3.,-60),(60,-3.,60),(-60,-3.,60)],float)
V=np.concatenate(cast+[ground]);BV=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
R=1.1
def dirs(AON):i=np.arange(AON)+.5;r=np.sqrt(i/AON);a=i*2.399963;return np.c_[r*np.cos(a),r*np.sin(a),np.sqrt(1-r*r)]
def work(j):
    W,Q,AON=j;DR=dirs(AON);o=np.ones(len(W));l=np.zeros(len(W));u_=np.zeros(len(W))
    for q in range(len(W)):
        n=Q[q];h=np.array((0,1.,0)) if abs(n[1])<.9 else np.array((1.,0,0));x=np.cross(h,n);x/=np.linalg.norm(x);M=np.array((x,np.cross(n,x),n));b=(W[q]+n*.02);s=0.;nh=0;bl=b.tolist()
        for d in (DR@M).tolist():
            t=BV.ray_cast(bl,d,R)[3]
            if t is not None:s+=1-t/R;nh+=t<.10
        o[q]=1-s/AON;u_[q]=nh>.72*AON
        for (lx,ly,lz,pw,rad,own) in LAMPS:
            d=np.array((lx,ly,lz))-b;L=np.linalg.norm(d)
            if L>rad:continue
            c=max(0.,float(d@n)/L)*.85+.15
            if L>own and BV.ray_cast(bl,(d/L).tolist(),L-own)[3] is not None:continue
            f=1-(L/rad)**2;l[q]+=pw*c*f*f/(1+(L/1.1)**2)
    return o,l,u_
keys=[k for k in D if not(k[0][:2]=='长椅' and k[0]!='长椅1')];B_=[];
for k in keys:
    P,N=D[k][:2]
    if k[0] in ROT:P_=world(k[0],P);N_=N@ROT[k[0]][:3,:3].T
    else:P_=world(k[0],P);N_=N
    if k==(B,'灰泥'):P_=P_+N_*.11*D[k][4][:,1:2]   # 墙面从石头外面量大的影子，贴石头的淡影另外算
    K=np.round(np.c_[P_/.03,N_*3]).astype('i8');_,i0,iv=np.unique(K,axis=0,return_index=True,return_inverse=True);B_.append((P_[i0],N_[i0],iv.reshape(-1)))
jobs=[];ix=[]
for j,(p,n,iv) in enumerate(B_):
    for s in range(0,len(p),3000):jobs.append((p[s:s+3000],n[s:s+3000],48 if keys[j][1] in('灰泥里','地砖') or keys[j]==('里面','木') else AON));ix.append(j)   # 屋里的大墙面和地板多量几个方向
print('点',sum(len(b[0]) for b in B_),'三角',len(V)//3,round(time.time()-t0,1))
with Pool(4) as pool:res=pool.map(work,jobs,chunksize=1)
AO={};LI={};BU={}
for j,(o,l,u_) in zip(ix,res):BU.setdefault(j,[]).append(u_);AO.setdefault(j,[]).append(o);LI.setdefault(j,[]).append(l)
out=[];blob=b''
for j,k in enumerate(keys):
    P,N,C,U,S=D[k];ao=np.concatenate(AO[j])[B_[j][2]];li=np.concatenate(LI[j])[B_[j][2]];bu=np.concatenate(BU[j])[B_[j][2]]>.5
    # 埋在别的石头里的点量不到光，会把整块拖黑：改用旁边露在外面的点
    if bu.any() and k[1] not in('瓦','花'):
        iv_=B_[j][2];m_=iv_.max()+1
        for it in range(6):
            tb=bu.reshape(-1,3);ta=ao.reshape(-1,3);tl=li.reshape(-1,3);nf=(~tb).sum(1);go=(nf>0)&(nf<3)
            if not go.any():break
            me=np.where(tb,0,ta).sum(1)/np.maximum(nf,1);ml=np.where(tb,0,tl).sum(1)/np.maximum(nf,1);sel=(tb&go[:,None]).ravel();I_=iv_[sel];su=np.bincount(I_,np.repeat(me,3)[sel],m_);sl=np.bincount(I_,np.repeat(ml,3)[sel],m_);ct=np.bincount(I_,minlength=m_);h=ct[iv_]>0;ao=np.where(h&bu,su[iv_]/np.maximum(ct[iv_],1)*.90,ao);li=np.where(h&bu,sl[iv_]/np.maximum(ct[iv_],1),li);bu=bu&~h
    if k==(B,'灰泥'):w_=S[:,1]>.5;ao=np.where(w_,(1-(1-ao)*.8)*S[:,0],ao);S=S*0
    M=np.c_[P,N,C,ao,U,li,np.zeros(len(P)),S].astype('f4');key=np.round(M*[5000]*1 if False else M*4096).astype('i8');_,i0,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);M=M[i0];iv=iv.reshape(-1).astype('<i4')
    out.append(dict(node=k[0],mat=k[1],nv=len(M),ni=len(iv),pos=[float(x) for x in POS.get(k[0],(0,0,0))],rot=ANG.get(k[0],0.),inst=[[*POS[f'长椅{i}'],ANG[f'长椅{i}']] for i in range(1,7)] if k[0]=='长椅1' else []));
    for a in(M[:,:3],M[:,3:6],M[:,6:10],M[:,10:12],M[:,12:14],M[:,14:16]):blob+=a.astype('<f4').tobytes()
    blob+=iv.tobytes()
h=json.dumps(out,ensure_ascii=False).encode()
open('/tmp/k/out/tower.bin','wb').write(struct.pack('<i',len(h))+h+blob);print('写好',len(blob)//1000000,'MB',round(time.time()-t0,1))
