# python3 远看.py 夹 [名字…]   给夹里的近看款做远看版（名字_远.glb，放同一个夹）。每个零件自己减面，偏差够小才算数；细杆变成方条，不会断。不写名字就做整个夹。只印：名字、近看面数、远看面数
import sys,os,glob;from 软的 import *
import bpy
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as _cc
def comps(path):
    "拆成一件一件：[点, 面, 每面三角的UV, 料号]；料"
    O=[];M={}
    for i,(V,F,N,U,t,sz,c) in enumerate(load(path)):
        M[str(i)]=('tex/'+os.path.basename(t) if isinstance(t,str) else None,sz,None if t else '#%02x%02x%02x'%tuple(int(255*(q*12.92 if q<.0031308 else 1.055*q**(1/2.4)-.055)+.5) for q in (c or [1,1,1])[:3]))
        _,a,inv=np.unique(np.round(V,4),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();G=inv[F];ok=(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2]);G=G[ok];UU=U[F[ok]];k=_cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(len(a),)*2))[1][G[:,0]]
        for q in np.unique(k): I=k==q;u,g=np.unique(G[I],return_inverse=True);O.append(dict(V=V[a][u],F=g.reshape(-1,3),U=UU[I],m=str(i)))
    return O,M
def bvh(V,F): return BVHTree.FromPolygons(np.asarray(V).tolist(),np.asarray(F).tolist())
def dist(P,T): return np.array([T.find_nearest(p)[3] for p in np.asarray(P).tolist()])
def sample(V,F,n=160,seed=1):
    A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
    if A.sum()<1e-9: return V
    r=np.random.default_rng(seed);f=r.choice(len(F),n,p=A/A.sum());a,b=np.sqrt(r.random(n)),r.random(n);return V[F[f,0]]*(1-a)[:,None]+V[F[f,1]]*(a*(1-b))[:,None]+V[F[f,2]]*(a*b)[:,None]
def thick(c):
    V,F=c['V'],c['F'];o=V.mean(0);a,b,d=(V[F[:,i]]-o for i in range(3));vol=abs(np.einsum('ij,ij->i',a,np.cross(b,d)).sum()/6);A=np.linalg.norm(np.cross(b-a,d-a),axis=1).sum()/2;return 4*vol/max(A,1e-9)
def prism(c):
    "直的细杆、木条：换成一根方条"
    V=c['V'];o=V.mean(0);w=np.linalg.svd(V-o,full_matrices=False)[2]
    if w[0][np.argmax(abs(w[0]))]<0:w[0]=-w[0]
    Q=(V-o)@w.T;lo,hi=Q.min(0),Q.max(0);h=(hi-lo)/2;h[1:]*=.96;m=(lo+hi)/2;s=np.array([(a,b,d) for a in(-1,1) for b,d in((-1,-1),(1,-1),(1,1),(-1,1))]);P=(s*h+m)@w+o;F=[(j,(j+1)%4,4+(j+1)%4) for j in range(4)]+[(j,4+(j+1)%4,4+j) for j in range(4)]+[(0,2,1),(0,3,2),(4,5,6),(4,6,7)];F=np.array(F)
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);b=((P[F].mean(1)-P.mean(0))*n).sum(1)<0;F[b]=F[b][:,::-1];Uu=np.array([((Q_[1]+Q_[2]),Q_[0]) for Q_ in (s*h)]);return P,F,Uu[F]
def deci(c,want):
    me=bpy.data.meshes.new('a');me.from_pydata(c['V'].tolist(),[],c['F'].tolist());l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',c['U'].reshape(-1,2).ravel());o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);q=o.modifiers.new('d','DECIMATE');q.ratio=min(1,want/len(c['F']));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();V=np.array([v.co for v in e.vertices]);F=np.array([t.vertices for t in e.loop_triangles]).reshape(-1,3);uv=e.uv_layers[0].data;U=np.array([[tuple(uv[i].uv) for i in t.loops] for t in e.loop_triangles]).reshape(-1,3,2);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return V,F,U
def far1(src,dst,tol,rk,must=(),lax=False):
    C,M=comps(src);al=np.concatenate([c['V'] for c in C]);LO,HI=al.min(0),al.max(0)
    for c in C: c['lo'],c['hi']=c['V'].min(0),c['V'].max(0);c['d']=np.sort(c['hi']-c['lo']);c['t']=thick(c);c['edge']=(c['lo']<LO+.004).any() or (c['hi']>HI-.004).any()
    big=[c for c in C if c['d'][2]>.06 and c['t']>.012];keep=[]
    for c in C:
        if any((c['lo']<h+.02).all() and (c['hi']>l-.02).all() for l,h in must): keep.append(c);continue
        o=[b for b in big if b is not c and (b['lo']<c['hi']+.02).all() and (b['hi']>c['lo']-.02).all()]
        small=c['d'][2]<.055 or (c['d'][2]<.13 and c['t']<.014)
        if small and not c['edge']: continue
        if c['t']<.016 and o:                      # 滚边、线、薄贴片：整条贴着别的零件就不要
            d=np.min([dist(np.vstack([c['V'],sample(c['V'],c['F'],60)]),b.setdefault('T',None) or b.__setitem__('T',bvh(b['V'],b['F'])) or b['T']) for b in o],0)
            if (d<.013).mean()>.85 and not(c['edge'] and lax): continue
        if small and c['d'][2]<.03: continue
        keep.append(c)
    P=[];n=0
    for c in keep:
        rod=c['t']<.055 and c['d'][2]>3*c['t'];tl=min(tol,max(.003,rk*c['t'])) if rod else tol;S=np.vstack([c['V'],sample(c['V'],c['F'])]);T0=bvh(c['V'],c['F']);best=None
        def err(V,F):
            if len(F)<4: return 9
            a=dist(S,bvh(V,F));b=dist(np.vstack([V,sample(V,F)]),T0);return max(np.quantile(a,.97),a.max()*.55,np.quantile(b,.97),b.max()*.55)
        if len(c['F'])<=14: best=(c['V'],c['F'],c['U'])
        else:
            q=prism(c)
            if err(q[0],q[1])<(max(tl,.30*c['t']) if rod and rk>.2 else tl): best=q
            else:
                for w in(14,20,28,40,56,80,112,160,224,320,450,640,900,1200,1600):
                    if w>=len(c['F']): break
                    q=deci(c,w)
                    if err(q[0],q[1])<tl: best=q;break
                best=best or (c['V'],c['F'],c['U'])
        V,F,U=best;p=Part(V[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3),U.reshape(-1,2),c['m'],60);P.append(p);n+=len(F)
    return save(dst,os.path.basename(dst)[:-4],P,M)[0]
def far(src,dst):
    "从松到紧试，第一个查得过的就用（查远看.py）；都不过就留最紧的"
    from 查远看 import check
    for tol,rk in((.016,.64),(.012,.45),(.008,.24),(.0055,.16),(.0035,.12)):
        n=far1(src,dst,tol,rk)
        r=check(os.path.dirname(dst),os.path.basename(src)[:-4])
        if not r: return n
    if any('轮廓' in x for x in r):      # 轮廓差一点：最外面那圈滚边也留着
        for tol,rk in((.012,.45),(.0055,.16)):
            n=far1(src,dst,tol,rk,(),True);r=check(os.path.dirname(dst),os.path.basename(src)[:-4])
            if not r: return n
    # 还断着：断开那一带丢掉的小零件（绳结、榫头、滚边）留回来
    box=[tuple(np.array(json.loads(q)) for q in x.split(' ')[-1].split('~')) for x in r if x.startswith('悬空')]
    for tol,rk in((.011,.38),(.0055,.16)):
        n=far1(src,dst,tol,rk,[tuple(b) for b in box])
        if not check(os.path.dirname(dst),os.path.basename(src)[:-4]): break
    return n
if __name__=='__main__':
    d,*N=sys.argv[1:];bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in N or sorted(os.path.basename(p)[:-4] for p in glob.glob(d+'/*.glb') if not p.endswith('_远.glb')): print(n,sum(len(q[1]) for q in load(f'{d}/{n}.glb')),far(f'{d}/{n}.glb',f'{d}/{n}_远.glb'),flush=True)
