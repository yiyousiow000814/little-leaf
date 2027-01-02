import numpy as np,json,zlib,sys,os
from rang import rang
from scipy.spatial import cKDTree
THICK={}
P='/tmp/zj/pack/';J={'块':[]};[os.remove(P+f) for f in os.listdir(P) if f.endswith('.raw')];sw=lambda a:np.asarray(a,'<f4')[:,[0,2,1]]
def ends(c,v,name):
    # 整根大枝的两头,颜色慢慢变成旧树皮的颜色
    if name[0]!='w':return c
    n=name.split('_')[0]
    if n not in THICK:THICK[n]=cKDTree(np.load(f's_{n}.npz')['Pc'])
    j=THICK[n].query(v)[1];k=np.clip((np.minimum(j,THICK[n].n-1-j)-25)/170,0,1)[:,None];k=k*k*(3-2*k);c=c.copy();g_=c[:,:3].mean(1,keepdims=True);c[:,:3]=c[:,:3]*k+(1-k)*np.array([.33,.31,.18])*(.6+.4*g_/max(float(g_.mean()),.01));return c
def flat(c,f,l):
    # 中和远:颜色和旁边的匀一匀,不然粗枝上会有一圈一圈像竹子的横纹
    if not l or not len(f):return c
    from scipy.sparse import coo_matrix,diags
    n=len(c);a=np.r_[f[:,0],f[:,1],f[:,2]];b=np.r_[f[:,1],f[:,2],f[:,0]];A=coo_matrix((np.ones(len(a)),(a,b)),(n,n)).tocsr();A=A+A.T;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;c=c.astype('f8')
    for _ in range(6):c=.35*c+.65*(A@c)
    return c.astype('f4')
def raw(name,S):
    with open(P+name+'.raw','wb') as f:
        f.write(np.int32(len(S)).tobytes())
        for key,v,n,fa,c,u in S:
            k=key.encode();f.write(np.int32([len(k)]).tobytes()+k+np.int32([len(v),len(fa)*3]).tobytes()+np.ascontiguousarray(v,'<f4').tobytes()+np.ascontiguousarray(n,'<f4').tobytes()+np.ascontiguousarray(np.clip(c,0,1),'<f4').tobytes()+np.ascontiguousarray(u if u is not None else np.zeros((len(v),2)),'<f4').tobytes()+np.ascontiguousarray(fa,'<i4').tobytes())
class Strip:
    # 分段算的时候带着的木股不要了,换成整根大枝的(s_wB、s_wG)
    def __init__(s,n):
        s.Z=np.load(f's_{n}.npz');s.N=np.load(f'n_{n}.npz');s.files=[k for k in s.Z.files if not(k.endswith('_ElderBough_'+k[-1]) and k.rsplit('_',1)[0]+'_v' in s.N.files and s.N[k.rsplit('_',1)[0]+'_v'][0]==len(s.Z[k.rsplit('_',1)[0]+'_v']))]
    def __getitem__(s,k):
        a=s.Z[k];p=k.rsplit('_',1)[0]
        if '_ElderBough_' in k and p+'_v' in s.N.files:return a[int(s.N[p+'_f'][0]):]-int(s.N[p+'_v'][0]) if k.endswith('_f') else a[int(s.N[p+'_v'][0]):]
        return a
def group(name,Zs):
    # Zs: 三种精细 (npz, 前缀)
    lo=[];hi=[];tri=[];o=None;fl=[]
    for l,(Z,pre) in enumerate(Zs):
        ks=sorted({q[:-2] for q in Z.files if q.startswith(pre)});S=[];
        if not ks:tri.append(0);fl.append('');continue
        for q in ks:
            v=sw(rang(Z[q+'_v']) if q.endswith('ElderBough') and not name.startswith('qiao') else Z[q+'_v']);o=v.mean(0).round() if o is None else o;v=v-o;lo.append(v.min(0));hi.append(v.max(0));S.append((q[len(pre):],v,sw(Z[q+'_n']),Z[q+'_f'],flat(ends(Z[q+'_c'],Z[q+'_v'],name),Z[q+'_f'],l) if q.endswith('ElderBough') else Z[q+'_c'],Z[q+'_u'] if q+'_u' in Z.files else None))
        raw(f'{name}_{l}',S);tri.append(int(sum(len(s[3]) for s in S)));fl.append(f'{name}_{l}')
    lo,hi=np.min(lo,0),np.max(hi,0);J['块'].append({'名':name,'原点':o.tolist(),'盒':[*(o+lo).round(2).tolist(),*(o+hi).round(2).tolist()],'网格':fl,'三角':tri});return J['块'][-1]
def inst(b,A,Q,lbl):
    # 12 个数一份,照 Godot MultiMesh.buffer 的顺序;位置相对块的原点
    o=np.array(b['原点']);r={}
    for va in range(4):
        for nr in((0,1) if lbl=='簇' else (0,)):
            m=(Q[:,13]==va)&((Q[:,14]>0)==bool(nr));q=Q[m]
            if not len(q):continue
            p=sw(q[:,:3])-o;X,Y,Z_=(sw(q[:,a:a+3]) for a in(3,9,6));B=np.stack([X[:,0],Y[:,0],Z_[:,0],p[:,0],X[:,1],Y[:,1],Z_[:,1],p[:,1],X[:,2],Y[:,2],Z_[:,2],p[:,2]],1).astype('<f4');d=zlib.compress(B.tobytes(),9);r[f'{va}{nr}']=[len(A),len(d),len(q)];A+=d
    b[lbl]=r
A=bytearray()
for n in('B2a','B2c','Ga','Gc'):
    if not os.path.exists(f's_{n}.npz'):print('缺',n);continue
    Z=Strip(n)
    for c in range(int(Z['块'])):
        b=group(f'{n}_{c}',[(Z,f'{l}_{c}_') for l in range(3)]);inst(b,A,Z['簇'][Z['簇'][:,12]==c],'簇');inst(b,A,Z['丛'][Z['丛'][:,12]==c],'丛')
    print(n,len(Z['簇']),flush=True)
for n in('wB','wG'):
    Z=np.load(f's_{n}.npz')
    for c in range(int(Z['块'])):group(f'{n}_{c}',[(Z,f'{l}_{c}_') for l in range(3)])
B=[np.load(f'b{l}.npz') for l in range(3)];ks=sorted({'_'.join(q.split('_')[1:2]) for q in B[0].files if q[:2]=='0_'})
for k in ks:group('qiao_'+k.replace('.','_'),[(B[l],f'{l}_{k}_') for l in range(3)])
T=np.load('tuft.npz')
for k in range(4):
    tw=('ElderBough',*(T[f'tw{k}_{a}'] for a in 'vnfcu'))
    for nm in('hi','lo'):raw(f'tuft_{nm}{k}',[tw,('ElderNearLeaf',*(T[f'{nm}{k}_{a}'] for a in 'vnfc'),None)])
    raw(f'tuft_card{k}',[('ElderSpray',*(T[f'card{k}_{a}'] for a in 'vnfc'),None)]);raw(f'tuft_bush{k}',[('ElderFoliage',*(T[f'bush{k}_{a}'] for a in 'vnfc'),None)])
os.makedirs('out5/meshes',exist_ok=True);open('out5/leaves.bin','wb').write(A);json.dump(J,open('out5/near.json','w'),ensure_ascii=False,separators=(',',':'));print('块',len(J['块']),'叶子位置 MB',len(A)/1e6)
