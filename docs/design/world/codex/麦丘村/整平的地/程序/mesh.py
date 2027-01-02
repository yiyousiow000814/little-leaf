import sys;sys.path.insert(0,"/tmp/lv");import safe
"""把整平.json 做成成品模型：院子、车位、墙、压顶、栏杆、台阶、石板路。游戏坐标：X=地图x，Y=高度，Z=地图y。每 64 米一块，方便远处不画。
python3 mesh.py 地方 [家号 家号…]  只出几家时给家号"""
import sys,json,struct,os,math,numpy as np,shapely as sh
from shapely.geometry import Polygon,LineString,Point
nm=sys.argv[1];only=[int(v) for v in sys.argv[2:]];D=f'/tmp/lv/data/{nm}';J=json.load(open(D+'/整平.json'));CH_=64.;RG=np.random.default_rng(11)
DRY=nm=='麦丘村';TW,TH=2.88,1.44
COL={'院子_草':'88b657','外面_草':'88b657','车位_石板':'d6c9ac','门口_石板':'d6c9ac','小路_石板':'d6c9ac','台阶_石':'e0d5bb','墙_石':'c3b799','压顶_石':'cabfa2','墙_干垒石':'c3b799','压顶_竖石':'cabfa2','墙_白灰':'efe9dc','压顶_瓦':'5b6168','墙_土':'d9b98a','压顶_土':'cfae7e','挡墙_石':'c3b799','栏杆_木':'8a6a4a','人行道补边':'d6c9ac','门柱_石':'ddd0b3','门柱帽_石':'e0d5bb','门_木':'8a6a4a','门_横木':'7d5f42','门_铁':'3f474d','栏杆_铁':'3f474d'}
if not DRY:
    sys.path.insert(0,'/tmp/lv');import palette;q_=palette.get(nm);SN=nm in('雪山村庄','雪口驿','雪笠村','极光湾')
    for k_,v_ in dict(车位_石板='铺地',门口_石板='路',小路_石板='铺地',人行道补边='路',台阶_石='台阶',墙_石='石',挡墙_石='石',压顶_石='压顶',墙_白灰='白',压顶_瓦='瓦',墙_土='土',压顶_土='土顶',栏杆_木='木').items():COL[k_]=q_[v_]
    if SN:COL['院子_草']=COL['外面_草']='eef2f6'
lin=lambda c:[((int(c[i:i+2],16)/255+.055)/1.055)**2.4 if int(c[i:i+2],16)>10 else int(c[i:i+2],16)/255/12.92 for i in(0,2,4)]
B={};K={};FAR={};INS=[]
def put(mat,V,F,U=None,smooth=False,col=None,T=None):
    """V: 点（地图x, 高, 地图y），F: 三角形；平面法线，每个角一份"""
    T=B if T is None else T;V=np.asarray(V,float);F=np.asarray(F,int)
    if not len(F):return
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);k=l>1e-10;F,n,l=F[k],n[k],l[k]
    if not len(F):return
    c=V.mean(0);key=(int(c[0]//CH_),int(c[2]//CH_),mat);P=V[F].reshape(-1,3);N=np.repeat(n/l[:,None],3,0);U=np.zeros((len(P),2)) if U is None else np.asarray(U,float)[F].reshape(-1,2);C=np.tile([1.,1.,1.] if col is None else col,(len(P),1));T.setdefault(key,[]).append((P,N,U,C))
def tri(g):
    """多边形切三角，朝上"""
    V=[];F=[]
    for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):
        c=sh.get_coordinates(q)[:3]
        if (c[1,0]-c[0,0])*(c[2,1]-c[0,1])-(c[1,1]-c[0,1])*(c[2,0]-c[0,0])>0:c=c[::-1]
        F.append([len(V),len(V)+1,len(V)+2]);V+=c.tolist()
    return np.array(V).reshape(-1,2),np.array(F,int).reshape(-1,3)
def rings(g):
    g=sh.orient_polygons(g,exterior_cw=True)      # 地图 y 朝南，这样外墙面朝外
    return [sh.get_coordinates(r)[:-1] for r in(g.exterior,*g.interiors)]
def inset(c,b):
    a=np.roll(c,1,0);e=np.roll(c,-1,0);u=c-a;v=e-c;u/=np.maximum(np.hypot(*u.T),1e-9)[:,None];v/=np.maximum(np.hypot(*v.T),1e-9)[:,None];n1=np.c_[-u[:,1],u[:,0]];n2=np.c_[-v[:,1],v[:,0]];m=n1+n2;k=np.maximum((m*n1).sum(1),.35);return c-m/k[:,None]*b
def body(g,z0,z1,side,top=None,b=.012,uv=None,lean=(0,0),col=None,T=None,cap=True,bot=False,sm=.004):
    """竖着拉起来：侧面、倒角、顶。z 可以是数或者 f(c)。侧面 UV 是米：沿墙的长度、真实高度，所以转角两面砖层对齐"""
    for q in sh.get_parts(g):
        if q.geom_type!='Polygon' or q.area<5e-4:continue
        q=sh.simplify(q,sm);f0=z0 if callable(z0) else (lambda c:np.full(len(c),z0));f1=z1 if callable(z1) else (lambda c:np.full(len(c),z1));ins=[];c0_=[]
        for c in rings(q):
            k=np.hypot(*(c-np.roll(c,1,0)).T)>.004;c=c[k];n=len(c)
            if n<3:continue
            i_=inset(c,b);i_=i_ if b and Polygon(i_).is_valid and Polygon(i_).area*.999<Polygon(c).area+1 else c;L=np.r_[0,np.cumsum(np.hypot(*(np.roll(c,-1,0)-c).T))];s_=c[0,0]+c[0,1];V=[];U=[];F=[];le=np.array(lean)
            for k in range(n):
                a,d=c[k],c[(k+1)%n];ia,id_=i_[k],i_[(k+1)%n];A=np.array([a,d]);z_0=f0(A);z_1=f1(A);o=len(V)
                V+=[(a[0],z_0[0],a[1]),(d[0],z_0[1],d[1]),(d[0]+le[0],z_1[1]-b,d[1]+le[1]),(a[0]+le[0],z_1[0]-b,a[1]+le[1]),(id_[0]+le[0],z_1[1],id_[1]+le[1]),(ia[0]+le[0],z_1[0],ia[1]+le[1])]
                u0,u1=s_+L[k],s_+L[k+1];U+=[(u0,-z_0[0]),(u1,-z_0[1]),(u1,-z_1[1]+b),(u0,-z_1[0]+b),(u1,-z_1[1]),(u0,-z_1[0])];F+=[(o,o+1,o+2),(o,o+2,o+3)]+([(o+3,o+2,o+4),(o+3,o+4,o+5)] if b else [])
            U=np.array(U)/(uv or (1.,1.));put(side,V,np.array(F)[:,::-1] if sgn<0 else F,U,col=col,T=T);ins.append(i_);c0_.append(c)
        if cap and ins:
            t=Polygon(ins[0],ins[1:]);t=t if t.is_valid else t.buffer(0)
            for t_ in sh.get_parts(t):
                if t_.geom_type!='Polygon' or t_.is_empty:continue
                v,f=tri(t_);z=f1(v);put(top or side,np.c_[v[:,0]+lean[0],z,v[:,1]+lean[1]],f[:,::-1] if sgt<0 else f,v if UA is None else (v-UA[1])@UA[0]/2.4,col=col,T=T)
        if bot and ins:
            t=Polygon(c0_[0],c0_[1:]);t=t if t.is_valid else t.buffer(0)
            for t_ in sh.get_parts(t):
                if t_.geom_type=='Polygon' and not t_.is_empty:v,f=tri(t_);put(side,np.c_[v[:,0],f0(v),v[:,1]],f if sgt<0 else f[:,::-1],v,col=col,T=T)
sgn=1;sgt=1;UA=None
# 定方向：用一个小方块试，法线要朝外、顶要朝上
def _test():
    global sgn,sgt
    T={};body(sh.box(0,0,1,1),0,1,'a','b',b=0,T=T);P,N,_,_=T[(0,0,'a')][0];c=P.reshape(-1,3,3).mean(1)-[.5,.5,.5];sgn=1 if (c*N[::3]).sum(1).min()>0 else -1;sgt=1 if T[(0,0,'b')][0][1][0,1]>0 else -1
_test()
def poly(o):return Polygon(o['外圈'],o.get('洞',[]))
def plane(o):
    x,y=o['中心'];return lambda c:o['高']+(c[:,0]-x)*o['斜向东']+(c[:,1]-y)*o['斜向南']
def box(mat,c,u,L,w,z0,z1,b=.008,**k):   # 平放的长方体
    u=np.array(u)/np.hypot(*u);n=np.array([-u[1],u[0]]);c=np.array(c);body(Polygon([c-u*L/2-n*w/2,c+u*L/2-n*w/2,c+u*L/2+n*w/2,c-u*L/2+n*w/2]),z0,z1,mat,b=b,bot=True,**k)
keep=None
if only:
    keep=sh.union_all([poly(o) for o in J['平台'] if o['家'] in only]);wy=[Point(w['起点']) for w in J['台阶和小路'] if w['家'] in only]
    by=[Polygon(b['外圈']) for b in J['车位'] if b['家'] in only or any(Polygon(b['外圈']).distance(p)<.8 for p in wy)];keep=sh.union_all([keep,*by]);ap=[poly(o) for o in J['门口的地'] if any(poly(o).distance(q)<.3 for q in by)];gs=[LineString(q['柱子']).buffer(.5) for q in J['大门'] if LineString(q['柱子']).distance(keep)<2.6 and (not by or LineString(q['柱子']).distance(sh.union_all([*by,*ap]))<2.6 or LineString(q['柱子']).distance(keep)<.5)]
    keep=sh.union_all([keep,*ap,*gs]).buffer(1.2,join_style=2)
ok=lambda g:keep is None or keep.contains(g.representative_point() if g.geom_type=='Polygon' else g.centroid)
HS=json.load(open('/tmp/lv/data/%s/房子轮廓.json'%nm)) if os.path.exists('/tmp/lv/data/%s/房子轮廓.json'%nm) else {}
hs=[Polygon(v) for L in HS.values() for v in L];ht=sh.STRtree(hs)
cutt=[poly(o) for o in J['门口的地']]
def slab(g,f,mat,uv=(1.,1.)):        # 贴地的一层面：顶面加一圈 30 厘米的裙边，缝里看不到底
    for q in sh.get_parts(g):
        if q.geom_type!='Polygon' or q.area<.02:continue
        global UA
        if mat=='院子_草':q=max(sh.get_parts(sh.simplify(q,.012 if DRY else .025)),key=lambda t:t.area)
        if mat.endswith('石板') or mat=='人行道补边':r=sh.get_coordinates(sh.oriented_envelope(q));d=max((r[1]-r[0],r[2]-r[1]),key=lambda v:v@v);d=d/max(np.hypot(*d),1e-9);UA=(np.array([[d[0],-d[1]],[d[1],d[0]]]),r[0])
        body(q,lambda c:f(c)-.30,f,mat,b=0,uv=(2.4,2.4) if UA is not None else uv);UA=None;
        for t_ in sh.get_parts(sh.simplify(q,.03)):           # 碰撞只要顶面
            if t_.geom_type=='Polygon' and t_.is_valid and not t_.is_empty:v,f_=tri(t_);put('碰撞',np.c_[v[:,0],f(v),v[:,1]],f_[:,::-1] if sgt<0 else f_,T=K)
WP_=[];WF_=[]
for o in J['墙']:
    for c in o['轮廓']:
        q=sh.make_valid(poly(c))
        if not q.is_empty:WP_.append(q);WF_.append(o['脚'])
WT_=sh.STRtree(WP_)
from scipy.spatial import cKDTree
PZ_=np.array([p for k in('门口的地','人行道铺到墙脚') for o in J[k] for p in o.get('点高',[])]);PK_=cKDTree(PZ_[:,:2]) if len(PZ_)>3 else None;PZ_=PZ_[:,2] if PK_ is not None else PZ_
def pdiff(a,b,grid_size):
    f=lambda t:sh.union_all([q for q in sh.get_parts(sh.get_parts(t)) if q.geom_type=='Polygon'])
    return sh.difference(f(a),f(b),grid_size=grid_size)
def ix(a,b):
    for e in(None,.0005,.002):
        try:return sh.intersection(a,b) if e is None else sh.intersection(sh.make_valid(a).buffer(0),sh.make_valid(b).buffer(0),grid_size=e)
        except sh.errors.GEOSException:pass
    return sh.intersection(sh.make_valid(a.buffer(.003)),sh.make_valid(b.buffer(.003)),grid_size=.005)
WELL={}
for w in J['台阶和小路']:
    if w['院子高']-w['车位高']>.06 and w['长']>.2:p_=np.array(w['起点']);n_=np.array(w['朝院子']);u_=np.array([-n_[1],n_[0]]);WELL.setdefault(w['家'],[]).append(Polygon([p_-n_*.4-u_*.69,p_+n_*w['长']-u_*.69,p_+n_*w['长']+u_*.69,p_-n_*.4+u_*.69]))
for i_,o in enumerate(J['平台']):
    g=poly(o).buffer(0);g=sh.union_all([g]+[Polygon(q['外圈']).buffer(0) for q in J.get('院子补缝',[]) if q['平台']==i_]);g=g.difference(sh.union_all(WELL[o['家']])) if o['家'] in WELL else g;k=ht.query(g,'intersects');
    if len(k):                # 草伸进房子脚下 30 厘米，墙脚边不露缝；临街的墙面不伸
        H_=sh.union_all([hs[i] for i in k]);g0=g.difference(H_.buffer(.01,join_style=2)).buffer(-.07,join_style=2).buffer(.07,join_style=2);kw=WT_.query(g0,'dwithin',.05) if len(WP_) else [];gi=g0.difference(sh.union_all([WP_[j].buffer(.01) for j in kw])).buffer(-.13,join_style=2).buffer(.13,join_style=2) if len(kw) else g0;g=sh.union_all([g0,ix(gi.buffer(.3),H_.buffer(-.03,join_style=2)),ix(gi.buffer(.06),H_.buffer(.011,join_style=2))]).buffer(.003).buffer(-.003)
    k=WT_.query(g,'intersects') if len(WP_) else []
    if len(k):                # 院子伸到围墙外面的一条窄边：降到墙外的地，不从墙上露出来
        c_=sh.make_valid(g).difference(sh.union_all([WP_[j].buffer(-.03) for j in k])).buffer(0);ex=g.boundary.buffer(.02);out=[q for q in sh.get_parts(pdiff(c_,sh.make_valid(c_.buffer(-.24,join_style=2).buffer(.26,join_style=2)),grid_size=.0005)) if q.geom_type=='Polygon' and q.area>.004 and q.exterior.intersection(ex).length>.38*q.length and not len(ht.query(q,'dwithin',.12))]
        if out:
            for q in out:
                j=min(k,key=lambda j:WP_[j].distance(q));zf=WF_[j]+.13
                if not ok(q):continue
                if PK_ is not None and PK_.query(sh.get_coordinates(q))[0].min()<.45:      # 挨着人行道的就铺石板，高度接人行道
                    def fq(c):d,i=PK_.query(c,k=3);w=1/np.maximum(d,.02)**2;return (PZ_[i]*w).sum(1)/w.sum(1)
                    slab(sh.segmentize(q.buffer(.01),.4),fq,'人行道补边')
                else:slab(q,lambda c,zf=zf:np.full(len(c),zf),'外面_草')
            g=pdiff(sh.make_valid(g),sh.union_all([q.buffer(.005) for q in out]),grid_size=.0005)
    if ok(g):slab(g,plane(o),'院子_草')
def thin(V,nv,f):        # 平的地方少用三角形：和原来的地最多差 1.5 厘米，边上的点不动
    if DRY or len(f)<40:return f.reshape(-1)
    import ctypes as ct_;from meshoptimizer._loader import lib as L_
    k,g_=np.unique(f,return_inverse=True);P=np.ascontiguousarray((V[k]-V[k].mean(0)).astype('f4'));N=np.ascontiguousarray(nv[k].astype('f4'));g_=np.ascontiguousarray(g_.reshape(-1).astype('u4'));d=np.zeros_like(g_);w_=np.full(3,.05,'f4');z_=ct_.c_size_t;p_=ct_.c_void_p
    h=L_.meshopt_simplifyWithAttributes;h.argtypes=[p_,p_,z_,p_,z_,z_,p_,z_,p_,z_,p_,z_,ct_.c_float,ct_.c_uint,p_];h.restype=z_
    n=h(d.ctypes.data,g_.ctypes.data,len(g_),P.ctypes.data,len(P),12,N.ctypes.data,12,w_.ctypes.data,3,None,3,.015,1|4,None)      # 1 边不动，4 误差用米
    return k[d[:n].astype(int)]
if os.path.exists(D+'/外面的地面.npz'):
    q=np.load(D+'/外面的地面.npz');V=np.c_[q['V'][:,0],q['Z'],q['V'][:,1]];F=q['F'];c=V[F].mean(1)
    if keep is not None:b=keep.buffer(4).bounds;F=F[(c[:,0]>b[0])&(c[:,0]<b[2])&(c[:,2]>b[1])&(c[:,2]<b[3])];c=V[F].mean(1)
    nv=np.zeros_like(V);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fn=fn*np.sign(fn[:,1:2]+1e-12);[np.add.at(nv,F[:,k],fn) for k in range(3)];nv/=np.maximum(np.linalg.norm(nv,axis=1),1e-9)[:,None]
    s=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,1]<0;F[s]=F[s][:,::-1];F0_=F;F=thin(V,nv,F).reshape(-1,3);c=V[F].mean(1);I_=(c[:,0]//CH_).astype(int);J_=(c[:,2]//CH_).astype(int)
    for i,j in set(zip(I_.tolist(),J_.tolist())):
        f=F[(I_==i)&(J_==j)].reshape(-1);t=(P_:=V[f],nv[f],V[f][:,[0,2]],np.ones((len(f),3)));B.setdefault((i,j,'外面_草'),[]).append(t)
    # 面的边上往下接 40 厘米，跟院子、石板相接的地方从哪边看都不露缝
    _,id_=np.unique(np.round(V,3),axis=0,return_inverse=True);id_=id_.reshape(-1);F=F0_;E_=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];ke=np.sort(id_[E_],1);_,iv,ct=np.unique(ke,axis=0,return_inverse=True,return_counts=True);E_=E_[ct[iv.reshape(-1)]==1]
    if len(E_):
        a,b=V[E_[:,0]],V[E_[:,1]];dn=np.array([0,.4,0]);no2=slice(None) if DRY else slice(6,None);Q=np.stack([a,b,b-dn,a,b-dn,a-dn,a,b-dn,b,a,a-dn,b-dn][no2],1).reshape(-1,3);NQ=np.stack([nv[E_[:,k]] for k in(0,1,1,0,1,0,0,1,1,0,0,1)[no2]],1).reshape(-1,3);ce=(a+b)/2;I_=(ce[:,0]//CH_).astype(int);J_=(ce[:,2]//CH_).astype(int)
        for i,j in set(zip(I_.tolist(),J_.tolist())):
            k_=np.repeat((I_==i)&(J_==j),12 if DRY else 6);B.setdefault((i,j,'外面_草'),[]).append((Q[k_],NQ[k_],Q[k_][:,[0,2]],np.ones((k_.sum(),3))))
if J.get('草坡'):           # 没有墙的院子边：一小段草坡接到外面的地
    for o in J['草坡']:
        V=np.array([(x,z,y) for x,y,z in o['点']],float);F=np.array(o['面']);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=nn[:,1]<0;F[fl]=F[fl][:,::-1];F=F[np.linalg.norm(nn,axis=1)>1e-6]
        if len(F) and ok(Point(V[:,[0,2]].mean(0))):put('外面_草',V,F,V[:,[0,2]]);put('碰撞',V,F,T=K)
# 车位的面跟 plan.py 里 bayz 一样：见 整平.json「车位」
for b in J.get('车位',[]):
    g=Polygon(b['外圈']);
    if ok(g):slab(g.buffer(.11,join_style=2),(lambda c,b=b:.003+b['高']+(c[:,0]-b['中心'][0])*b['斜向东']+(c[:,1]-b['中心'][1])*b['斜向南']),'车位_石板')
for nm_,mt in(('门口的地','门口_石板'),('人行道铺到墙脚','人行道补边')) if nm!='麦丘村' else ():      # 麦丘村的人行道和车位前的斜口，用「麦丘村人行道」那一套
    for o in J[nm_]:
        g=sh.make_valid(poly(o));g=sh.union_all([q for q in sh.get_parts(g) if q.geom_type=='Polygon'])
        if ok(g) and '点高' in o:
            from scipy.spatial import cKDTree
            pk=cKDTree(np.array(o['点高'])[:,:2]);zz=np.array(o['点高'])[:,2]
            def f(c,pk=pk,zz=zz):
                d,i=pk.query(c,k=min(3,len(zz)));d=d.reshape(len(c),-1);i=i.reshape(len(c),-1);w=1/np.maximum(d,1e-4)**2;return (zz[i]*w).sum(1)/w.sum(1)
            slab(g,f,mt) if not o.get('压在路下的边') else slab(sh.segmentize(g,.6),lambda c,f=f:f(c)+.012,mt)
            for l in o.get('压在路下的边',[]):        # 伸到旧人行道下面 25 厘米，越往里越低，交界没有缝
                l=poly(l).buffer(0)
                if l.is_empty:continue
                slab(sh.segmentize(l,.2),(lambda c,f=f,g=g:f(c)+.011-.34*sh.distance(g,sh.points(c))),mt)
PSQ=[]                  # 大门石柱占的地方：墙顶竖石到柱子为止，不从柱子里戳出来
if DRY:
    for q in J['大门']:
        a,b=np.array(q['柱子'],float);L_=np.hypot(*(b-a));u=(b-a)/L_*((.36 if L_<2.2 else .46)/2-.004);n=np.array([-u[1],u[0]]);PSQ+=[Polygon([e-u-n,e+u-n,e+u+n,e-u+n]) for e in(a,b)]
PSQ=sh.union_all(PSQ) if PSQ else Polygon()
# 墙
STY={'whitewall':'白','mudwall':'土','adobewall':'土'}
def wallm(o):
    k=o['种类'];
    if any(v in STY for v in k):return STY[[v for v in k if v in STY][0]]
    return '干' if DRY else '石'
for o in J['墙']:
    L=[np.array(l) for l in o['中线']];g=sh.union_all([sh.make_valid(poly(c)) for c in o['轮廓']]) if o['轮廓'] else None
    if g is None or not ok(g):continue
    s=wallm(o);top=o['顶'];T=o['厚'];side={'干':'墙_干垒石','石':'墙_石','白':'墙_白灰','土':'墙_土'}[s]
    zt=top-.11 if s=='干' else top
    body(g,o['脚'],zt,side,b=.01 if DRY else 0,cap=DRY or s=='干',uv=(TW,TH) if s in('干','石') else None,sm=.004 if DRY else .012);body(g,o['脚'],top+.11,'碰撞',b=0,T=K)
    C=g.buffer(.05 if s=='石' else .01 if s=='干' else .10,join_style='mitre',mitre_limit=2.5)
    if s in('石','土'):
        body(C,top,top+.11,'压顶_石' if s=='石' else '压顶_土',b=.018 if s=='石' else .05,bot=DRY or top-o['脚']>1.8,sm=.004 if DRY else .015);continue
    if s=='白':                     # 两面坡的瓦顶
        for l in L:
            for a,b in zip(l,l[1:]):
                u=(b-a)/max(np.hypot(*(b-a)),1e-6);n=np.array([-u[1],u[0]]);h=T/2+.12;e=.0;p=[a-u*e,b+u*e]
                V=[(*(p[0]-n*h),),(*(p[1]-n*h),),(*(p[1]+n*h),),(*(p[0]+n*h),)];lo,hi=top+.02,top+.20
                W=[(v[0],lo,v[1]) for v in V]+[(v[0],lo+.045,v[1]) for v in V]+[(p[0][0],hi,p[0][1]),(p[1][0],hi,p[1][1])];F=[(4,5,9),(4,9,8),(6,7,8),(6,8,9),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(1,2,6),(1,6,5),(5,6,9),(3,0,4),(3,4,7),(7,4,8),(0,2,1),(0,3,2)]
                W=np.array(W);F=np.array(F);c=W.mean(0);nn=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]);fl=((W[F].mean(1)-c)*nn).sum(1)<0;F[fl]=F[fl][:,::-1];Ln=np.hypot(*(b-a));U=np.array([(0,0),(Ln,0),(Ln,.6),(0,.6),(0,0),(Ln,0),(Ln,.6),(0,.6),(0,.3),(Ln,.3)]);put('压顶_瓦',W,F,U)
        continue
    # 干垒：顶上竖着插一排石头，高低差 2 到 3 厘米，微微斜
    body(g.buffer(.01,join_style='mitre'),zt,zt+.22,'压顶_竖石',b=.02,T=FAR);used=[];ends={}
    for l in L:
        for p,q in((l[0],l[-1]),(l[-1],l[0])):ends.setdefault((round(p[0],2),round(p[1],2)),[]).append((p,(q-p)/max(np.hypot(*(q-p)),1e-6)))
    for v in ends.values():
        if len(v)>1 and any(abs(v[0][1][0]*t[1][1]-v[0][1][1]*t[1][0])>.12 for t in v[1:]):
            q=sh.union_all([LineString([p,p+d*.19]).buffer(T/2+.01,cap_style='flat') for p,d in v]+[Point(v[0][0]).buffer(.1)]).convex_hull.intersection(C);body(q.buffer(-.004),zt,zt+.235,'压顶_竖石',b=.03,col=[1.05]*3);used.append(q)
    U_=sh.union_all([*used,PSQ])
    for l in L:
        for a,b in zip(l,l[1:]):
            Ln=np.hypot(*(b-a))
            if Ln<.05:continue
            u=(b-a)/Ln;n=np.array([-u[1],u[0]]);x=-.02
            while x<Ln+.02:
                w=RG.uniform(.10,.19);w=Ln+.02-x if Ln+.02-x-w<.07 else w;q=Polygon([a+u*(x+.004)-n*(T/2+.01),a+u*(x+w-.004)-n*(T/2+.01),a+u*(x+w-.004)+n*(T/2+.01),a+u*(x+.004)+n*(T/2+.01)]).intersection(C).difference(U_);h=RG.uniform(.19,.25)
                for t in sh.get_parts(q):
                    if t.geom_type=='Polygon' and t.area>.97*(w-.008)*(T+.02):m_=a+u*(x+w/2);INS.append((RG.integers(3),m_[0],zt-.02,m_[1],math.atan2(-u[1],u[0]),.10*RG.uniform(.5,1.4),w-.008,h+.02,T+.02,RG.uniform(.92,1.10)))
                    elif t.geom_type=='Polygon' and t.area>.008:k_=RG.uniform(.92,1.10);body(t,zt,zt+h,'压顶_竖石',b=min(.026,w*.22),lean=u*.10*h*RG.uniform(.5,1.4)*(t.distance(PSQ)>.06),col=[k_,k_*RG.uniform(.985,1.01),k_*RG.uniform(.96,1.01)])
                x+=w
            U_=U_.union(Polygon([a-n*.3,b-n*.3,b+n*.3,a+n*.3]))
# 高墙：院子高度一条石线脚，每隔 5 米左右一道扶壁，不会是一大片光墙
def chain(H):          # 接在一起、方向相同的连成一条，扶壁照整条平均分
    from collections import defaultdict
    E=defaultdict(list);key=lambda p:(round(p[0],1),round(p[1],1))
    for i,w in enumerate(H):E[key(w['两头'][0])].append(i)
    st=set(range(len(H)));nx={}
    for i,w in enumerate(H):
        u=np.subtract(w['两头'][1],w['两头'][0]);u=u/np.hypot(*u)
        for j in E[key(w['两头'][1])]:
            v=np.subtract(H[j]['两头'][1],H[j]['两头'][0]);v=v/np.hypot(*v)
            if j!=i and u@v>.985:nx[i]=j;st.discard(j);break
    o=[]
    for i in sorted(st):
        c=[i];s_={i}
        while c[-1] in nx and nx[c[-1]] not in s_:c.append(nx[c[-1]]);s_.add(c[-1])
        o.append([H[k] for k in c])
    return o
for C in chain([w for w in J.get('高墙',[]) if ok(Point(np.mean(w['两头'],0)))]):
    Ls=[np.hypot(*np.subtract(w['两头'][1],w['两头'][0])) for w in C];tot=sum(Ls);side='墙_干垒石' if DRY else '墙_石';cp='压顶_石' if not DRY else '门柱帽_石'
    for w,l in zip(C,Ls):
        a,b=np.array(w['两头'],float);u=(b-a)/l;n=np.array(w['朝外']);z=min(w['里面的地'],w['顶']-.5)
        box(cp,(a+b)/2+n*.19,u,l+.02,.10,z-.16,z,.02)
    nb=int(tot//5.2)
    if tot<3.5:continue
    for k in range(nb+1 if nb else 1):
        s=(k+.5)*tot/(nb+1)
        for w,l in zip(C,Ls):
            if s<=l:break
            s-=l
        a,b=np.array(w['两头'],float);u=(b-a)/l;n=np.array(w['朝外']);z=min(w['里面的地'],w['顶']-.5)-.16;h=z-w['墙脚'];c=a+u*min(s,l)
        for f0,f1,d in((-.4/h,.45,.62),(.45,.80,.40),(.80,.97,.20)):
            z0,z1=w['墙脚']+h*f0,w['墙脚']+h*f1;box(side,c+n*(.18+d/2-.03),u,.62,d+.06,z0,z1,.02);box(cp,c+n*(.18+d/2-.01),u,.70,d+.10,z1,z1+.10,.02)
        box('碰撞',c+n*.45,u,.62,.56,w['墙脚']-.3,w['墙脚']+h*.5,0,T=K)
# 护栏
up=.19 if DRY else .11
for x,y,z,*_ in J['护栏柱子']:
    d_=_[1] if len(_)>1 else 0.
    if ok(Point(x,y)):INS.append((3,x,z-d_,y,0.,0.,.11,1.12+d_,.11,1.))
for r in J['护栏横杆']:
    a,b=np.array(r['两头']);l=np.hypot(*(b-a))
    if l<.05 or not ok(Point((a+b)/2)):continue
    if not DRY:
        u=(b-a)/l;t_=math.atan2(-u[1],u[0]);m_=(a+b)/2
        for h in(.55,1.02):INS.append((8,m_[0],r['脚']+h,m_[1],t_,1. if h>1 else 0.,l,1.,1.,1.))      # 第 6 个数是 1 的那根带碰撞（1.1 米高的一片）
        continue
    for h in(.55,1.02):box('栏杆_木',(a+b)/2,b-a,l,.07,r['脚']+h-.055,r['脚']+h+.055,.01)
    box('碰撞',(a+b)/2,b-a,l,.10,r['脚'],r['脚']+1.1,0,T=K)
GP_=[np.array(q,float) for w in J['大门'] for q in w['柱子']]
# 树篱：一米左右一段，两头各一个头
for r in J['树篱']:
    a,b=np.array(r['两头'],float);l=np.hypot(*(b-a))
    if l<.15 or not ok(Point((a+b)/2)):continue
    for q in GP_:           # 到大门柱为止，不包住柱子
        if np.hypot(*(a-q))<.42:a=q+(b-a)/l*.42
        if np.hypot(*(b-q))<.42:b=q-(b-a)/l*.42
    l=np.hypot(*(b-a))
    if l<.3:continue
    u=(b-a)/l;n_=max(1,int(round(l)));t_=math.atan2(-u[1],u[0]);z=r['脚']-.03
    for k in range(n_):c=a+u*l*(k+.5)/n_;INS.append((4+RG.integers(2),c[0],z,c[1],t_+math.pi*RG.integers(2),0.,l/n_,1.,1.,RG.uniform(.95,1.05)))
    INS.append((6,b[0],z,b[1],t_,0.,1.,1.,1.,1.));INS.append((6,a[0],z,a[1],t_+math.pi,0.,1.,1.,1.,1.))
    box('碰撞',(a+b)/2,u,l,.55,r['脚'],r['脚']+1.05,0,T=K)
# 院子的草碰到人行道：一条路缘石，每块约 90 厘米
for r in J.get('路缘石',[]):
    a,b=np.array(r['两头'],float);l=np.hypot(*(b-a))
    if not ok(Point((a+b)/2)):continue
    u=(b-a)/l;n_=max(1,int(round(l/.9)))
    if not DRY:
        for k in range(n_):c=a+u*l*(k+.5)/n_;INS.append((9,c[0],r['高'],c[1],math.atan2(-u[1],u[0]),0.,(l/n_-.006)/.9,max(1.,(r['高']-r['脚'])/.45),1.,RG.uniform(.95,1.04)))
    else:
        for k in range(n_):box('台阶_石',a+u*l*(k+.5)/n_,u,l/n_-.006,.14,r['脚'],r['高'],.012,col=[RG.uniform(.95,1.04)]*3)
    box('碰撞',(a+b)/2,u,l,.14,r['脚'],r['高'],0,T=K)
# 台阶和石板路
PTH={}
for w in J['台阶和小路']:
    p=np.array(w['起点']);n=np.array(w['朝院子']);u=np.array([-n[1],n[0]]);k=w['级数'];zb,zy=w['车位高'],w['院子高'];ty=w['类型'];Lr=w['长']
    if only and w['家'] not in only:continue
    l0=w['平台长']
    def strip(a_,b_,f0,f1,wd=1.24):slab(Polygon([p+n*a_-u*wd/2,p+n*b_-u*wd/2,p+n*b_+u*wd/2,p+n*a_+u*wd/2]),lambda c:f0+(f1-f0)*np.clip(((c-p)@n-a_)/(b_-a_),0,1),'小路_石板')
    if ty in('平','坡'):strip(-.2,Lr,zb+.008,zy+.025)
    if ty=='阶':strip(-.2,l0,zb+.008,zb+.01)
    for j in range(1,k):
        zt=zb+(zy-zb)*j/k;s0=l0+(.05 if ty=='车位' else 0)+.30*(j-1)
        for s in(-.31,.31):box('台阶_石',p+n*(s0+.17)+u*s,u,.612,.34,min(zb,zy)-.25,zt,.014)
        box('碰撞',p+n*(s0+.15),u,1.24,.30,min(zb,zy)-.25,zt,0,T=K)
    if k>0 and zy-zb>.06:                      # 最上面一级：石头踏面收边，不露草
        for s in(-.31,.31):box('台阶_石',p+n*(Lr+.15)+u*s,u,.612,.32,zb-.25,zy+.032,.014)
    if zb-zy>.06 and ty=='阶':                  # 从路边往下走进院子：平台下面是实的石头，高的两边有铁扶手
        box('台阶_石',p+n*((l0-.2)/2+.02),u,1.30,l0+.2,zy-.25,zb-.02,.014)
        if zb-zy>.55:
            hk=(zb-zy)/k
            for s in(-1,1):
                P_=[(p+n*.30+u*s*.56,zb),(p+n*(l0-.06)+u*s*.56,zb),(p+n*(l0+.30*(k-1)-.10)+u*s*.56,zy+hk)]
                for c_,z_ in P_:box('栏杆_铁',c_,n,.026,.026,z_-.03,z_+.90,.004)
                for (c0,z0_),(c1,z1_) in zip(P_,P_[1:]):
                    q0=np.array([c0[0],z0_+.90,c0[1]]);q1=np.array([c1[0],z1_+.90,c1[1]]);v=q1-q0;ln_=np.linalg.norm(v)
                    if ln_<.05:continue
                    v/=ln_;nx=np.array([u[0],0,u[1]])*.02;ny=np.cross(v,nx/.02)*.02;V=np.array([q0+nx+ny,q0-nx+ny,q0-nx-ny,q0+nx-ny,q1+nx+ny,q1-nx+ny,q1-nx-ny,q1+nx-ny]);F=np.array([(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(0,2,1),(0,3,2),(4,5,6),(4,6,7)]);cc=V.mean(0);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=((V[F].mean(1)-cc)*nn).sum(1)<0;F[fl]=F[fl][:,::-1];put('栏杆_铁',V,F)
    if w.get('侧墙'):continue_=1
    elif zy-zb>.06 and Lr>.2:                    # 挖进院子的台阶和缓坡，两边有矮石边
        for s in(-.69,.69):box('台阶_石',p+n*((.14+Lr)/2)+u*s,n,Lr-.14+.02,.14,zb-.25,zy+.055,.014);box('碰撞',p+n*((.14+Lr)/2)+u*s,n,Lr-.14,.14,zb-.25,zy+.055,0,T=K)
    if not w.get('侧墙') and zy-zb>.06 and Lr>.2 and ty=='车位':      # 矮石边的头上转个弯，接到车位的挡土墙
        for s in(-.84,.84):box('台阶_石',p+n*.07+u*s,u,.44,.15,zb-.25,zy+.05,.014);box('碰撞',p+n*.07+u*s,u,.44,.15,zb-.25,zy+.05,0,T=K)
    P=[np.array(q) for q in w['小路']];P=[q for i,q in enumerate(P) if i==0 or np.hypot(*(q-P[i-1]))>.05]
    if len(P)>1:PTH.setdefault(w['家'],[]).append(LineString(P).buffer(.60,cap_style='flat',join_style='mitre',mitre_limit=1.6))
for h_,L_ in PTH.items():
    pl=sh.union_all(L_);hh=[hs[i] for i in ht.query(pl,'intersects')]+[Polygon(b['外圈']) for b in J['车位'] if b['家']==h_]+WELL.get(h_,[]);pl=pl.difference(sh.union_all(hh)) if hh else pl
    for o_ in J['平台']:
        if o_['家']!=h_:continue
        t_=pl.intersection(poly(o_).buffer(.02)).buffer(-.08,join_style=2).buffer(.08,join_style=2)
        if not t_.is_empty:pf=plane(o_);slab(sh.segmentize(t_,1.5),lambda c,pf=pf:pf(c)+.025,'小路_石板')        # 跟着院子的一点点斜走
# 门前台阶：每家一件，名字带家号，不要的可以单独拿掉
DST=[]
for w in J.get('门前台阶',[]):
    if w['走法']=='放不下' or (only and w['家'] not in only):continue
    T_={};C_={};d=np.array(w['门']);ou=np.array(w['朝外']);dn=np.array(w['朝下走']);p=np.array(w['第一级']);n=w['级数'];z1=w['一楼']-.02;z0=w['院子高'];h=(w['一楼']-z0)/n;sw=1.5 if w['走法']=='直' else 1.1;cr=np.array([-dn[1],dn[0]])
    def b2(mat,c,u,L,wd,za,zb,bv,**k):
        box(mat,c,u,L,wd,za,zb,bv,T=T_,**k);box('碰撞',c,u,L,wd,za,zb,0,T=C_)
    if w['走法']=='直':b2('台阶_石',d+ou*.5,ou,1.0,sw,z0-.25,z1,.014)
    else:b2('台阶_石',d+ou*.6,cr,1.1,1.5,z0-.25,z1,.014)
    for j in range(1,n):
        zt=z1-h*j;t=RG.uniform(.97,1.03);b2('台阶_石',p+dn*(.30*(j-1)+.15+.01),cr,sw,.32,z0-.25,zt,.014,col=[t]*3)
    if w['一楼']-z0>.6:            # 高过 60 厘米，两边有铁扶手（沿墙走的只要外面一边）
        for s in(-1,1):
            if w['走法']!='直' and (cr*s)@ou<0:continue
            a=p+cr*s*(sw/2-.06);e_=a+dn*.30*(n-2);k=max(2,int(np.ceil(.3*(n-2)/1.1))+1)
            for f in np.linspace(0,1,k):q=a+(e_-a)*f;zb=z1-h*(1+f*(n-2));box('栏杆_铁',q,dn,.026,.026,zb-.02,zb+.90,.004,T=T_)
            q0=np.array([a[0],z1-h+.90,a[1]]);q1=np.array([e_[0],z1-h*(n-1)+.90,e_[1]]);v=q1-q0;v/=max(np.linalg.norm(v),1e-9);q0=q0-v*.12;q1=q1+v*.12;nx=np.array([cr[0],0,cr[1]])*.02;ny=np.cross(v,nx/.02)*.02
            if np.linalg.norm(q1-q0)>.3:
                V=np.array([q0+nx+ny,q0-nx+ny,q0-nx-ny,q0+nx-ny,q1+nx+ny,q1-nx+ny,q1-nx-ny,q1+nx-ny]);F=np.array([(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(0,2,1),(0,3,2),(4,5,6),(4,6,7)]);cc=V.mean(0);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=((V[F].mean(1)-cc)*nn).sum(1)<0;F[fl]=F[fl][:,::-1];put('栏杆_铁',V,F,T=T_)
    DST.append((w['家'],T_,C_))
# 大门（麦丘村）：方石柱，双开木板门；每扇是单独一件，原点在铰链上，往院子里转
LEAF=[]
if DRY:
    for gi,q in enumerate(J['大门']):
        a,b=np.array(q['柱子']);L=np.hypot(*(b-a));u=(b-a)/L;ns=np.array(q['朝街']);c=(a+b)/2
        if not ok(Point(c)):continue
        small=L<2.2;pw=.36 if small else .46;h=q['柱高'];z=q['地高']
        for e in(a,b):
            n=max(3,round((h+.25)/.33));hh=(h+.25)/n
            for k in range(n):w_=pw-(k%2)*.012;t=RG.uniform(.97,1.03);box('门柱_石',e,u,w_,w_,z-.25+hh*k+.003,z-.25+hh*(k+1)-.003,.018,col=[t]*3)
            box('门柱_石',e,u,pw-.03,pw-.03,z-.25,z+h-.01,0,col=[.84]*3);box('门柱帽_石',e,u,pw+.13,pw+.13,z+h,z+h+.11,.028);box('门柱帽_石',e,u,pw-.06,pw-.06,z+h+.105,z+h+.17,.028);box('碰撞',e,u,pw,pw,z-.25,z+h+.17,0,T=K)
        nl=1 if small else 2;W_=(L-pw-(.016 if small else .020))/nl;H_=min(.95,h-.22)
        for s in range(nl):
            T_={};hg=(a+u*(pw/2+.008)) if s==0 else (b-u*(pw/2+.008));d=u if s==0 else -u;bx=lambda mat,x,y,l,w,z0,z1,bv,T=T_,**k:box(mat,(x,y),(1,0),l,w,z0,z1,bv,T=T,**k)
            yn=1. if (np.array([-d[1],d[0]])@ns)>0 else -1.;sh_=.032;hg=hg-np.array([-d[1],d[0]])*yn*sh_     # yn：本地 y 的哪一边是街；铰链在门的背面，开九十度也不插进柱子
            from gate import leaf        # 用户点头的木板大门（11090）
            for mt_,g_ in leaf(W_,H_,yn,small=small,seed=gi*2+s).items():
                f_=np.array(g_['f'],int).reshape(-1,3);N_=np.array(g_['n'],float);N_/=np.linalg.norm(N_,axis=1)[:,None];ii=f_.reshape(-1);T_.setdefault((0,0,mt_),[]).append(((np.array(g_['v'],float)+[0,0,yn*sh_])[ii],N_[ii],np.array(g_['u'],float)[ii],np.array(g_['c'],float)[ii]))
            C_={};box('碰撞',(W_/2,yn*(sh_+.008)),(1,0),W_,.08,.07,.07+H_,0,T=C_);LEAF.append((f"大门{gi}_{'左右'[s]}",hg,z,math.atan2(-d[1],d[0]),T_,C_))
# —— 写 glb
def glb(f,sel=None):
    bu=bytearray();acc=[];bv=[];me=[];no=[];mats=sorted({k[2] for k in(*B,*FAR,*[k for l in LEAF for k in l[4]],*[k for l in DST for k in l[1]])});M=[dict(name=m,pbrMetallicRoughness=dict(baseColorFactor=[*lin(COL[m]),1.],metallicFactor=0.,roughnessFactor=.92)) for m in mats];ex={}
    if DRY:
        im=[]
        for t in('干垒_颜色.jpg','干垒_法线.png','石板_颜色.jpg','石板_法线.png','石板暖_颜色.jpg','门_木纹.png'):
            d=open('/tmp/lv/tex/'+t,'rb').read()
            while len(bu)%4:bu+=b'\0'
            bv.append(dict(buffer=0,byteOffset=len(bu),byteLength=len(d)));bu+=d;im.append(dict(bufferView=len(bv)-1,mimeType='image/jpeg' if t[-3:]=='jpg' else 'image/png',name=t.split('.')[0]))
        ex=dict(images=im,textures=[dict(source=k,sampler=0) for k in range(6)],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)])
        for m in M:
            if m['name'] in('门_木','门_横木'):m['pbrMetallicRoughness']['baseColorTexture']=dict(index=5);continue
            k=0 if m['name']=='墙_干垒石' else 4 if m['name'] in('门口_石板','人行道补边') else 2 if m['name'].endswith('石板') else None
            if k is not None:m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,1];m['pbrMetallicRoughness']['baseColorTexture']=dict(index=k);m['normalTexture']=dict(index=3 if k==4 else k+1,scale=.4 if k==0 else .5)
    else:                # 别的地方：同一种砌法，贴图是浅灰的，乘上当地的色号
        im=[]
        for t in('石墙浅_颜色.jpg','干垒_法线_小.jpg','石板浅_颜色.jpg','石板_法线_小.jpg'):
            im.append(dict(uri='../共用/贴图/'+t,mimeType='image/jpeg',name=t.split('.')[0]))
        ex=dict(images=im,textures=[dict(source=k,sampler=0) for k in range(4)],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)])
        for m in M:
            k=0 if m['name'] in('墙_石','挡墙_石') else 2 if m['name'].endswith('石板') or m['name']=='人行道补边' else None
            if k is not None:p_=m['pbrMetallicRoughness'];p_['baseColorFactor']=[min(1.,v/.74) for v in lin(COL[m['name']])]+[1.];p_['baseColorTexture']=dict(index=k);m['normalTexture']=dict(index=k+1,scale=.4 if k==0 else .5)
    QT=not DRY
    def ac(a,ty,ct,mm=False,st=0):
        nonlocal bu
        while len(bu)%4:bu+=b'\0'
        b=a.tobytes();bv.append(dict(buffer=0,byteOffset=len(bu),byteLength=len(b),**(dict(byteStride=st,target=34962) if st else {})));bu+=b;d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty)
        if ct==5120:d['normalized']=True
        if st==8 and mm:a=a[:,:3]
        if mm:d.update(min=[float(v) for v in a.min(0)],max=[float(v) for v in a.max(0)])
        acc.append(d);return len(acc)-1
    TXM={m['name'] for m in M if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})}
    nt=0
    def mesh(S,ks,o,tag,name,qs=0):
        nonlocal nt
        pr=[]
        for k in sorted(ks,key=lambda q:q[2]):
            P,N,U,C=[np.concatenate([q[e] for q in S[k]]) for e in range(4)];U=U if k[2] in TXM else U*0;Q=np.c_[np.round(P-o,4),np.round(N,3),np.round(U,4),np.round(C,3)].astype('f4');
            if qs:
                Q[:,:3]=np.round((P-o)*qs);Q[:,3:6]=np.round(N*127);Q=Q[:,:3] if tag=='-colonly' else Q;t_=Q[:,:3].reshape(-1,3,3).astype(float);kk=np.repeat(np.linalg.norm(np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0]),axis=1)>.5,3);Q=Q[kk]
                if not len(Q):continue
                q,ix=np.unique(Q,axis=0,return_inverse=True);a=dict(POSITION=ac(np.c_[q[:,:3],q[:,0]*0].astype('<i2'),'VEC3',5122,True,8))
                if tag!='-colonly':a.update(NORMAL=ac(np.c_[q[:,3:6],q[:,0]*0].astype('i1'),'VEC3',5120,False,4))
            else:
                q,ix=np.unique(Q,axis=0,return_inverse=True);a=dict(POSITION=ac(q[:,:3].copy(),'VEC3',5126,True))
                if tag!='-colonly':a.update(NORMAL=ac(q[:,3:6].copy(),'VEC3',5126))
            nt+=ix.size//3
            if tag!='-colonly':
                if k[2] in TXM:a.update(TEXCOORD_0=ac(q[:,6:8].copy(),'VEC2',5126))
                if np.ptp(q[:,8:11])>1e-6 or abs(q[0,8]-1)>1e-6:a.update(COLOR_0=ac(q[:,8:11].copy(),'VEC3',5126))
            ix=ix.reshape(-1);p=dict(attributes=a,indices=ac(ix.astype('u2' if len(q)<65535 else 'u4'),'SCALAR',5123 if len(q)<65535 else 5125))
            if tag!='-colonly':p['material']=mats.index(k[2])
            pr.append(p)
        me.append(dict(primitives=pr,name=name));return len(me)-1
    for S,tag in((B,''),(FAR,'_远看'),(K,'-colonly')):
        cs={}
        for k in S:
            if sel is None or k[:2] in sel:cs.setdefault(k[:2]+((1,) if k[2]=='外面_草' and tag=='' else (0,)),[]).append(k)
        for (i,j,ld),ks in sorted(cs.items()):
            o=np.array([(i+.5)*CH_,0.,(j+.5)*CH_]);nn_=f'外面的地_{i}_{j}-col' if ld else f'块_{i}_{j}{tag}';qs=0
            if QT:
                Y_=np.concatenate([q[0] for k in ks for q in S[k]]);o[1]=round(float(Y_[:,1].min()+Y_[:,1].max())/2);m_=np.abs(Y_-o).max();qs=next((v for v in(512,256,128) if m_*v<32700),0)
            m__=mesh(S,ks,o,tag,nn_.split('-')[0],qs)
            no.append(dict(name=nn_,mesh=m__,translation=o.tolist(),**(dict(scale=[1/qs]*3) if qs else {})))
    top=len(no)
    for nme,hg,z,yaw,T_,C_ in LEAF:
        if sel is not None and (int(hg[0]//CH_),int(hg[1]//CH_)) not in sel:continue
        o=np.zeros(3);no.append(dict(name=nme+'_碰撞-colonly',mesh=mesh(C_,list(C_),o,'-colonly',nme)));no.append(dict(name=nme,mesh=mesh(T_,list(T_),o,'',nme),translation=[float(hg[0]),z,float(hg[1])],rotation=[0.,math.sin(yaw/2),0.,math.cos(yaw/2)],children=[len(no)-1]))
    for h_,T_,C_ in DST:
        q=np.concatenate([v[0] for L in T_.values() for v in L]);o=np.round(q.mean(0),2)
        if sel is not None and (int(o[0]//CH_),int(o[2]//CH_)) not in sel:continue
        for S,tag in((T_,''),(C_,'-colonly')):no.append(dict(name=f'门前台阶_{h_}{tag}',mesh=mesh(S,list(S),o,tag,f'门前台阶_{h_}'),translation=[float(v) for v in o]))
    ro=[i for i,n_ in enumerate(no) if not n_['name'].endswith('碰撞-colonly')]
    while len(bu)%4:bu+=b'\0'
    js=json.dumps(dict(asset=dict(version='2.0',generator='little-leaf 整平'),**(dict(extensionsUsed=['KHR_mesh_quantization']) if QT else {}),scene=0,scenes=[dict(nodes=ro)],nodes=no,meshes=me,materials=M,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(bu))],**ex),ensure_ascii=False,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(bu))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bu),0x004E4942)+bytes(bu));print(f,round(os.path.getsize(f)/1e6,1),'MB 三角形',nt)
if not DRY and J['平台']:          # 重复件要认当地的木头和石头颜色：埋在院子下面两米的小三角，只带材质
    x,y=J['平台'][0]['中心'];z=J['平台'][0]['高']-2
    for m_ in('栏杆_木','台阶_石'):put(m_,[(x,z,y),(x+.1,z,y),(x,z,y+.1)],[(0,2,1)])
if INS:
    I=np.array(INS,'<f4');I=I[np.lexsort((I[:,0],I[:,3]//CH_,I[:,1]//CH_))];I.tofile(D+('/重复件.bin' if not only else '/重复件_'+'_'.join(map(str,only))+'.bin'));print('重复件',len(I))
import glob
if only:glb(D+'/院子_'+'_'.join(map(str,only))+'.glb')
else:
    for q in glob.glob(D+'/整平_*.glb'):os.remove(q)
    glb(D+'/整平.glb');mb=os.path.getsize(D+'/整平.glb')/1e6
    if mb>45:            # 一个文件不超过四十多 MB，大的地方从西到东分成几个
        n_=int(np.ceil(mb/38));wt={}
        for S in(B,FAR,K):
            for k,v in S.items():wt[k[:2]]=wt.get(k[:2],0)+sum(len(q[0]) for q in v)
        ks=sorted(wt);tt=sum(wt.values());ac_=0;gr=[set() for _ in range(n_)]
        for k in ks:gr[min(n_-1,int(ac_/tt*n_))].add(k);ac_+=wt[k]
        for i in range(n_):glb(D+('/整平.glb' if i==0 else f'/整平_{i+1}.glb'),gr[i])
