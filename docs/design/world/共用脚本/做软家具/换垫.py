# 把模型里平板方块的软东西换成鼓的：坐垫、薄垫、抱枕、靠垫、整块包布的座。别的零件照搬，垫子上放着的东西跟着新的高度。给 其他款.py 用。
from 软的 import *
from PIL import Image
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
hexs=lambda c:'#%02x%02x%02x'%tuple(int(max(0,min(255,round(q*255)))) for q in c)
mix=lambda a,b,f:hexs(rgb(a)*(1-f)+rgb(b)*f)
dk=lambda h,f:hexs(rgb(h)*f)
def im(t): return np.asarray(Image.open(io.BytesIO(t) if isinstance(t,bytes) else t).convert('RGB')).astype(float)
SEAT={'枫':'织带','鹤':'格线','森':'格','桥':'人字','海':'细条','晴':'细条','湾':'横','麦':'格','鹿':'绒','樱':'花','云':'绒','沙':'菱'}
PIL_={'叶':'叶','鹤':'格线','森':'格','灯':'点','海':'条','晴':'条','湾':'横','沙':'菱','枫':'菱','樱':'花','桥':'格','鹿':'点','麦':'格','眠':'格'}
class Model:
    def __init__(s,path,out):
        s.out=out;s.name=os.path.basename(path)[:-4];s.reg=s.name.split('@')[1] if '@' in s.name else '';s.mats={};s.rest=[];s.soft=[];s.parts=[]
        for i,(V,F,N,U,t,sz,c) in enumerate(load(path)):
            A=im(t) if t is not None else None;cloth_=A is not None and min(A.std(0).max(),A.std(1).max())<.5
            col=hexs(A.reshape(-1,3).mean(0)/255) if A is not None else hexs([1.055*max(q,1e-4)**(1/2.4)-.055 for q in c[:3]]);info=dict(i=i,t=t,sz=sz,col=col,cloth=cloth_,strip=A is not None and A.reshape(-1,3).std(0).max()>20,A=A)
            key=('图',s.tx(A),sz) if t is not None else ('色',None,col);mn=s.mat(key[1],sz if t is not None else 1,None if t is not None else col)
            _,a,inv=np.unique(np.round(V,4),axis=0,return_index=True,return_inverse=True);G=inv.ravel()[F];k=cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(len(a),)*2))[1][G[:,0]]
            groups=[]
            for q in np.unique(k):
                I=np.where(k==q)[0]
                if len(I)>12 and len(I)%12==0 and all(len(np.unique(G[I[j:j+12]]))==8 for j in range(0,len(I),12)): groups+=[I[j:j+12] for j in range(0,len(I),12)]
                else: groups.append(I)
            for I in groups:
                f=F[I];P=V[a][np.unique(G[I])];b=s.box(P) if len(I)==12 and len(P)==8 else None;d=sorted(b[2]) if b else None
                if b and ((cloth_ and d[1]>.12) or (A is None and d[0]>=.05 and d[1]>=.24 and (d[2]<.75 or (d[0]<.14 and d[1]>.5 and P[:,2].max()-P[:,2].min()<.14)))): s.soft.append(dict(info,box=b,lo=P.min(0),hi=P.max(0)))
                else:
                    u,inv2=np.unique(f,return_inverse=True);p=Part(V[u],inv2.reshape(-1,3),U[u],mn);p.N=N[u];s.rest.append(p)
    def tx(s,A): return tex(A/255.,s.out)
    def mat(s,t,sz,col):
        for k,v in s.mats.items():
            if v==(t,sz,col): return k
        k='料%d'%len(s.mats);s.mats[k]=(t,sz,col);return k
    def solid(s,col): return s.mat(None,1,col)
    def cloth(s,col,kind,tile=.30,c2=None,c3=None):
        c2=c2 or (mix(col,'#f6ecd6',.62) if rgb(col).mean()<.72 else dk(col,.80));return s.mat(tex(cloth(col,kind,c2,c3),s.out),tile,None)
    def fab(s,e,role,w=.6):
        "一件软东西用什么布：原来有条纹的照搬原来那张图；素的照地方织"
        if e['strip']: return s.mat(s.tx(e['A']),e['sz'],None)
        k=(SEAT if role=='坐' else PIL_).get(s.reg,'平' if role=='坐' else '格')
        if role=='坐' and k=='织带': return s.cloth(e['col'],'织带',max(w,.45),'#f0dcb4',dk(e['col'],.55))
        if role=='坐' and k in('格','格线','花','横','菱','细条'): return s.cloth(e['col'],k,.42 if k!='细条' else .30,mix(e['col'],'#f6ecd6',.20) if rgb(e['col']).mean()<.72 else dk(e['col'],.92))
        return s.cloth(e['col'],k,.34)
    @staticmethod
    def box(P):
        o=P[0];D=P-o;L=np.linalg.norm(D,axis=1);I=np.argsort(L)[1:];ax=[]
        for i in I:
            d=D[i]
            if all(abs(d@a)<1e-3*max(1,L[i])+2e-4 for a in ax): ax.append(d)
            if len(ax)==3: break
        if len(ax)<3: return None
        d=[np.linalg.norm(a) for a in ax];E=[a/l for a,l in zip(ax,d)];return P.mean(0),np.array(E),np.array(d)
    def go(s,round_=(),**o):
        S=s.soft;top=lambda e:e['hi'][2];out=[];lift=[]
        for e in S:
            c,E,d=e['box'];k=int(np.argmin(d));z=int(np.argmax(np.abs(E[:,2])));e['d0']=d[k]
            hz=abs(E[k][2])>.94
            if d[k]>.20: e['kind']='座'
            elif hz: e['kind']='薄' if d[k]<.036 else '坐'
            else:
                o2=sorted(d)[1:];e['kind']='枕' if o2[1]<=.50 and d[k]>=.07 and abs(o2[0]-o2[1])<.22 else '靠'
        si={e['i'] for e in S if e['kind']=='座'}
        for e in S:
            if e['kind']=='枕' and e['i'] in si: e['kind']='靠'   # 跟座位同一块布的是椅子的一部分
        seats=[e for e in S if e['kind'] in('坐','座')]
        for n,e in enumerate(S):
            c,E,d=e['box'];k=int(np.argmin(d)) if e['kind']!='座' else int(np.argmax(np.abs(E[:,2])));oth=[i for i in range(3) if i!=k]
            if e['kind'] in('坐','薄','座'):
                ez=E[k]*np.sign(E[k][2]);ix=max(oth,key=lambda i:abs(E[i][0]));iy=[i for i in oth if i!=ix][0];ex=E[ix]*np.sign(E[ix][0]+1e-9);ey=np.cross(ez,ex);w,l,h=d[ix],d[iy],d[k];M=np.array([ex,ey,ez]);b=c-ez*h/2;pw=max(w,l)
                place=lambda ps,dz=0:[p.bend(lambda V:V@M).at(b+ez*dz) for p in ps];m=s.fab(e,'坐',w);pi_=s.solid(dk(e['col'],.76));r=min(.07,w*.16,l*.16);ex_=max(3,int(round(pw/.33)))
                if e['kind']=='坐':
                    he=max(h-.020,.022);L=cushion(w-.020,l-.018,he,m,pi_,crown=.034 if min(w,l)>.35 else .022,r=r,bulge=.011,seed=n+2,e=ex_,wallk=4 if h>.07 else 2,pr=.0055)
                elif e['kind']=='薄': L=cushion(w-.01,l-.01,max(h*.7,.008),m,None,crown=.012,r=min(r,.03),bulge=.004,seed=n+2,e=ex_,wallk=2,rings=(1,.93,.7,0))
                else:
                    covered=any(q is not e and q['kind'] in('坐',) and abs(q['lo'][2]-e['hi'][2])<.03 for q in S);hb=h if covered else h-.095
                    L=cushion(w-.012,l-.012,hb,m,None,crown=0,r=.04,bulge=.010,rings=(1,.5,0),seed=n,e=ex_,wr=0)
                    if not covered: L+=[p.at((0,-.010,hb-.005)) for p in cushion(w-.030,l-.02,.082,m,pi_,crown=.036,r=.07,bulge=.014,seed=n+3,e=ex_,wallk=4)]
                L=place(L);e['V']=np.concatenate([p.V for p in L]);out.append(L);lift.append(e)
            else:
                iz=max(oth,key=lambda i:abs(E[i][2]));ix=[i for i in oth if i!=iz][0];ez=E[iz]*np.sign(E[iz][2]);f=E[k]
                near=min(seats,key=lambda q:np.linalg.norm(q['box'][0][:2]-c[:2])+abs(q['hi'][2]-e['lo'][2])*3) if seats else None;to=(near['box'][0]-c) if near else np.array([0,-1,0.]);to=to*[1,1,0]
                if f@to<0: f=-f
                if abs(f@to)<.02 and f[1]>0: f=-f
                ex=np.cross(-f,ez);ex=-ex if np.linalg.det(np.array([ex,-f,ez]))<0 else ex;w,h,t=d[ix],d[iz],d[k]
                if e['kind']=='枕':
                    m=s.fab(e,'枕');T_=min(max(t*1.25,.14),.20);rd=n in round_;L=pillow(w*.98,h*.98,T_,m,s.solid(dk(e['col'],.80)),seed=n+1,round_=rd,button=s.solid(dk(e['col'],.7)) if rd else None)
                    ctr=c+f*((T_-t)/2+.004);L=[p.bend(lambda V:V@np.array([ex,-f,ez])).at(ctr) for p in L];e['on']=True
                else:
                    m=s.fab(e,'坐',w);ps=[];nn=1 if w<.80 else int(round(w/.42));ww=w/nn;M=np.array([ex,ez,f])
                    if np.linalg.det(M)<0: M[0]*=-1
                    for j in range(nn): ps+=[p.bend(lambda V:V@M).at(c-f*t/2+M[0]*(ww*(j+.5)-w/2)) for p in cushion(ww-.008 if nn>1 else w-.016,h-.014,max(t-.012,.02),m,s.solid(dk(e['col'],.76)),crown=.036 if t>.05 else .022,r=min(.065,ww*.16),bulge=.009,seed=n+4+j,e=max(3,int(h/.25)),wallk=3)]
                    L=ps;z0=min(p.V[:,2].min() for p in L);dz=e['lo'][2]-z0-(.006 if e['lo'][2]>.05 else 0)
                    for p in L: p.at((0,0,dz))
                e['V']=np.concatenate([p.V for p in L]);e['L']=L;out.append(L)
        # 垫子上放着的东西，跟着新的表面
        it=[dict(p=[p],lo=p.V.min(0),hi=p.V.max(0)) for p in s.rest]+[dict(p=e['L'],lo=e['lo'],hi=e['hi'],pil=1) for e in S if e.get('on')]+[dict(p=[q for q in L],lo=e['lo'],hi=e['hi'],thin=e) for e,L in zip(S,out) if e['kind']=='薄']
        for e in lift:
            if e['kind']=='薄': continue
            T=e['hi'][2];I=[q for q in it if q['lo'][2]>T-.014 and (q['lo'][:2]>e['lo'][:2]-.06).all() and (q['hi'][:2]<e['hi'][:2]+.06).all() and q['hi'][2]<T+.75];V=e['V']
            used=set()
            for a in range(len(I)):
                if a in used: continue
                g=[a];used.add(a);ch=True
                while ch:
                    ch=False
                    for b in range(len(I)):
                        if b not in used and any((I[b]['lo']<I[j]['hi']+.006).all() and (I[b]['hi']>I[j]['lo']-.006).all() for j in g) and not(I[b].get('pil') or I[a].get('pil')): g.append(b);used.add(b);ch=True
                lo=np.min([I[j]['lo'] for j in g],0)
                if lo[2]>T+.016: continue
                hi=np.max([I[j]['hi'] for j in g],0);base=[j for j in g if I[j]['lo'][2]<lo[2]+.01];bl=np.min([I[j]['lo'] for j in base],0);bh=np.max([I[j]['hi'] for j in base],0)
                q=V[(V[:,0]>bl[0]-.03)&(V[:,0]<bh[0]+.03)&(V[:,1]>bl[1]-.03)&(V[:,1]<bh[1]+.03)];zt=q[:,2].max() if len(q) else V[:,2].max();dz=zt-lo[2]-(.014 if I[a].get('pil') else .003)
                for j in g:
                    for p in I[j]['p']: p.at((0,0,dz))
                    I[j]['lo']=I[j]['lo']+[0,0,dz];I[j]['hi']=I[j]['hi']+[0,0,dz]
        s.parts=s.rest+[p for L in out for p in L];return s
    def save(s): return save(f'{s.out}/{s.name}.glb',s.name,s.parts,s.mats)

def drape(parts,x0,x1,zlo,ztop,yf,m,pipe,over=.05,off=.006,nx=10,nz=8):
    "搭在靠背上的一块布：从前面往后照，贴着表面走，再翻过顶"
    import bpy
    from mathutils.bvhtree import BVHTree;from mathutils import Vector
    V=[];F=[];n=0
    for p in parts: V+=p.V.tolist();F+=(p.F+n).tolist();n+=len(p.V)
    T=BVHTree.FromPolygons(V,F);R=[];U=[]
    for i in range(nz+1):
        z=zlo+(ztop-zlo)*i/nz;r=[]
        for j in range(nx+1):
            x=x0+(x1-x0)*j/nx;h=T.ray_cast(Vector((x,yf,min(z,ztop-.012))),Vector((0,1,0)))[0];r.append((x,(h.y if h else yf+.1)-off,z))
        R.append(r);U.append([(q[0],z) for q in r])
    tz=max(T.ray_cast(Vector((0,R[-1][nx//2][1]+.03,3)),Vector((0,0,-1)))[0].z,ztop)+off
    for k in(1,2): R.append([(q[0],q[1]+over*k/2+.01,tz-.004*(k-1)) for q in R[nz]]);U.append([(q[0],ztop+over*k/2) for q in R[nz]])
    return [clean(Part(*grid(R,U,False),m,60)),tube(np.array(R[0]),.004,pipe,False,4)]
