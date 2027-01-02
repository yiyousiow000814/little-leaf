"""高速全线的零件：照标准路段那几支程序，在一条又平又直的路上做一次，软影也在这里算好。出 零件.glb、零件.json
零件的原点：沿线在中间（x=0），横的方向在自己那条线上（u0），高度是路面。+X 沿线往前，+Z 往右边（离中线更远）"""
import os,sys
MK='工作目录/高速/mk';HERE=os.path.dirname(os.path.abspath(__file__));os.environ['TUN']='零件';os.chdir(MK);sys.path.insert(0,MK)
from base import *
LU,LHH,LARM=13.40,10.9,2.75;LTX=[];PLANT=[];PK=['篱0','篱1'];gp_=np.random.default_rng(5);T.n='零'
exec(open('side.py').read());exec(open('border.py').read());exec(open('std.py').read())
import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
RG_=np.random.default_rng(3);SRC={};COLP={}
def take(nm,fn,s0,u0,zero=0.):
    mk.OB={};COL.clear();fn();o=yt_(s0,u0,zero);g={}
    for (n,m),v in mk.OB.items():
        P,N,U,C_=[np.concatenate([a[i] for a in v]) for i in range(4)];q=g.setdefault(m,[[],[],[],[]]);[q[i].append(z) for i,z in enumerate((P-o,N,U,C_))]
    SRC[nm]={m:[np.concatenate(z) for z in q] for m,q in g.items()};SRC[nm]['_o']=o;COLP[nm]=np.concatenate([c.reshape(-1,3) for c in COL])-o if COL else np.zeros((0,3));mk.OB={};COL.clear()
# ---- 四周：一段完整的标准路段，只拿来挡光
std_ground(0.,20.);s=np.r_[0.,20.];[strip('地','草地',[(e*APR,-.05),(e*WLA,-.05)],s,(1,1,1),(0,1),f3=Y3,nc=False) for e in(-1,1)];[strip('地','草地',[(e*WLB,1.28),(e*SHB,1.5),(e*(CU0+10),CB-.1)],s,(1,1,1),(0,1),f3=Y3,nc=False) for e in(-1,1)]
def mesh():return np.concatenate([np.concatenate([a[0] for a in v]).reshape(-1,3,3) for v in mk.OB.values()]).astype(np.float32)
GRD=mesh();mk.OB={};std_bridge(0.,20.,1.3);BRG=mesh();mk.OB={};HED.clear()
# ---- 零件
for k in range(4):take(f'石墙{k}',lambda:stonewall('a',20.,25.,1,RG_,step=5.),22.5,WLA)
take('石墙头',lambda:endpost('a',22.5,1,WLA-.05,WLB+.07,WTOP+.06,RG_,C['石'][1],w=.24),22.5,WLA)
def rail(blk):
    def f():wbeam('a',20.,24.,1)
    return f
def cutx(nm,a,b):          # 只留沿线 a 到 b 的那一节（按一块一块连着的三角分）
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    for m in list(SRC[nm]):
        if m=='_o':continue
        P,N,U,C_=SRC[nm][m];_,i=np.unique(np.round(P,4),axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);n=i.max()+1;c=connected_components(coo_matrix((np.ones(len(i)*2),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),shape=(n,n)))[1][i[:,0]];x=P[:,0].reshape(-1,3);lo=np.full(c.max()+1,1e9);hi=-lo;np.minimum.at(lo,c,x.min(1));np.maximum.at(hi,c,x.max(1));k=np.repeat(((lo+hi)/2>=a)[c]&((lo+hi)/2<b)[c],3);SRC[nm][m]=[v[k] for v in(P,N,U,C_)]
        if not k.any():del SRC[nm][m]
def rl():wbeam('a',12.,32.,1)
take('护栏',rl,22.,12.90);cutx('护栏',-2.2,1.8)          # 一节 4 米：柱子在前头那端，有反光片
take('护栏无反光',rl,18.,12.90);cutx('护栏无反光',-2.2,1.8)
take('护栏尾柱',rl,22.,12.90)
for m in list(SRC['护栏尾柱']):
    if m!='_o':P=SRC['护栏尾柱'][m][0];k=np.repeat((np.abs(P[:,0].reshape(-1,3)+2.)<.12).all(1),3);SRC['护栏尾柱'][m]=[v[k] for v in SRC['护栏尾柱'][m]];P=SRC['护栏尾柱'][m][0];P[:,0]+=2.
SRC['护栏尾柱']={m:v for m,v in SRC['护栏尾柱'].items() if m=='_o' or len(v[0])}
def grid():          # 水泥格子一排：4 米宽，顺着 1:0.6 的坡 2 米高；竖梁 2 根、横梁 1 根、中间一块草（或石）由地面露出来
    c=lambda s_,r:yt_(22.+s_,20.+r*1.2,r*2.);T_,N_=frame(22.);d=c(0,1)-c(0,0);d/=np.linalg.norm(d);nr=np.cross(d,T_);nr=nr if nr[1]>0 else -nr;k_=hexs('#bdb7a8')
    for s_ in(-1.,1.):bar('a','石',c(s_,-.02)-nr*.05,c(s_,1.02)-nr*.05,.28,.34,tone(k_,.02,RG_),.02,up=nr)
    A,B=c(-2.,.5)-nr*.06,c(2.,.5)-nr*.06;bar('a','石',A,B,.28,.32,tone(k_,.02,RG_),.02,up=nr)
take('格子',grid,22.,20.)
def rwall():          # 挡土墙一块：2.5 米宽、3 米高，大石头，照需要往下埋
    f=FrS(20.,22.5,1,15.);flipadd(f,lambda:ashlar('a','石',Polygon([(0,-3.),(f.L,-3.),(f.L,-.10),(0,-.10)]),f,C['石'],rh=.42,ln=(.6,1.3),depth=.08,bev=.016,rg=RG_,mort=C['灰缝']))
    for i in range(2):bx('a','石',yt_(20.625+1.25*i,15.2,-.03),f.u,up,(.62,.07,.30),tone(C['压顶'],.02,RG_),.02)
    [tube('a','漆',[yt_(21.25,15.-.08,h_),yt_(21.25,15.+.02,h_)],.045,hexs('#33352f'),10) for h_ in(-1.2,-2.4)]
take('挡土墙',rwall,21.25,15.)
def railend():          # 护栏的头：一个圆圆的钢头，黄黑反光条，不会像矛一样戳出来
    c=yt_(22.,12.984,.62);T_,N_=frame(22.);r=.13;a=np.linspace(-np.pi/2,np.pi/2,11);V=[];hh=(-.156,-.10,0.,.10,.156);rr=(.0,.02,-.02,.02,.0)
    for h_,q in zip(hh,rr):V+=[c+T_*((r+q)*math.cos(t))+N_*(r+(r+q)*math.sin(t)-.0)+up*h_ for t in a]
    V=np.array(V);m=len(a);i,j=np.meshgrid(np.arange(len(hh)-1),np.arange(m-1),indexing='ij');z=(i*m+j).ravel();F=np.r_[np.c_[z,z+m+1,z+1],np.c_[z,z+m,z+m+1]];d=V[F].mean(1)-(c+N_*r);d[:,1]=0;put('a','漆',V,F,None,gy_,d,smooth=True);put('a','漆',V-0*d.mean(0),F,None,gy_*.8,-d)
    for k in range(5):q=a[1+2*k] if 1+2*k<m else a[-2];n_=T_*math.cos(q)+N_*math.sin(q);bx('a','反光' if k%2==0 else '漆',c+N_*r+n_*(r+.016),np.cross(up,n_),up,(.030,.085,.004),hexs(C['反光']) if k%2==0 else hexs('#2b2f2e'),.001)
    bx('a','漆',yt_(21.9,13.10,.27),T_,up,(.030,.57,.055),gy_*.86,.006)
take('护栏头',railend,22.,12.90)
take('桥栏',lambda:bridgerail('a',20.,24.,1),22.,12.90)
take('桥端石柱',lambda:endpost('a',22.,1,12.60,13.26,1.12,RG_,w=.44),22.,12.90)
take('急流槽',lambda:(chute('a',22.,1,RG_),CHUTE.clear()),22.,WLA)
def stud():
    for u,col in((6.6,'#f4f2e6'),(10.88,'#f4f2e6'),(2.12,'#f4f2e6')):
        c=yt_(22.,u,.010);T_,_=frame(22.);bx('a','漆',c,T_,up,(.055,.011,.050),hexs('#d8d6cb'),.008);[bx('a','反光',c+T_*f*.053+up*.002,T_,up,(.003,.006,.040),hexs(col),.001) for f in(-1,1)]
take('路钉',stud,22.,0.)
def scup():
    e=1;v=22.;T_=yt_(v+.5,0,0)-yt_(v-.5,0,0);bx('a','漆',yt_(v,e*12.42,.006),T_,up,(.30,.006,.11),hexs('#5f655f'),.002);[bx('a','漆',yt_(v+q,e*12.42,.013),T_,up,(.018,.003,.10),hexs('#3a3d39'),.001) for q in np.linspace(-.24,.24,7)];tube('a','漆',[yt_(v,e*12.42,-.35),yt_(v,e*12.42,-.95)],.07,hexs('#8f958f'),12)
take('桥排水口',scup,22.,12.90)
def brk():T_,_=frame(22.);bx('a','石',yt_(22.,13.36,-.17),T_,up,(.34,.19,.30),hexs('#cfcabd'),.03);bx('a','石',yt_(22.,13.30,-.44),T_,up,(.26,.11,.20),hexs('#c6c1b4'),.03)
take('桥灯托座',brk,22.,13.40)
take('桥台',lambda:abutment(22.),22.,0.)          # 桥在前面（沿线大的那边）；另一头转 180 度
def barrier(B=False):          # 隔音墙一节 4 米：石脚、两层浅绿的透光板、白柱子，顶上往里弯一点
    T_,N_=frame(22.);o=lambda s_,u_,h_:yt_(22.+s_,(13.80 if B else 14.90)+u_,h_)
    if B:bx('a','石',o(0,0,.17),T_,up,(1.998,.52,.10),hexs('#cfcabd'),.02);[bx('a','石',o(q,-.22,-.16),T_,up,(.14,.16,.30),hexs('#c6c1b4'),.02) for q in(-1,1)]
    else:bx('a','石',o(0,0,.32),T_,up,(1.998,.46,.16),hexs(C['石'][0]),.02)
    bx('a','石',o(0,0,.81),T_,up,(1.998,.035,.20),hexs(C['压顶']),.012)
    P_=[o(-1.94,0,.84),o(-1.94,0,2.9),o(-1.94,-.10,3.35),o(-1.94,-.34,3.72)]
    for a_,b_ in zip(P_[:-1],P_[1:]):bar('a','漆',a_,b_,.12,.16,hexs('#eceae2'),.01,up=-N_)
    for k_,(h0,h1,u0_,u1_,c_) in enumerate(((.88,1.86,0,0,'#cfe3dc'),(1.92,2.88,0,0,'#bfdcd6'),(2.94,3.64,-.005,-.30,'#cfe3dc'))):
        V=np.array([o(-1.87,u0_,h0),o(1.99,u0_,h0),o(1.99,u1_,h1),o(-1.87,u1_,h1)]);n_=np.cross(V[1]-V[0],V[3]-V[0]);n_/=np.linalg.norm(n_)
        for s_ in(1,-1):put('a','漆',V+n_*s_*.02,[(0,1,2),(0,2,3)],None,hexs(c_),n_*s_)
        for a_,b_ in((V[0],V[1]),(V[3],V[2])):bar('a','漆',a_,b_,.06,.07,hexs('#8fb9b0'),.008,up=N_)
    COL.append(np.array([o(-2,0,0),o(2,0,0),o(2,0,3.6),o(-2,0,3.6)])[[0,1,2,0,2,3]])
take('隔音墙',barrier,22.,14.90);take('隔音墙桥',lambda:barrier(True),22.,13.80)
def sos():          # 停车湾的求救电话：亮橙的小亭，蓝牌，人一眼看得到
    T_,N_=frame(22.);o=lambda s_,u_,h_:yt_(22.+s_,13.55+u_,h_);bx('a','石',o(0,0,.06),T_,up,(.42,.10,.40),hexs('#b9b4a6'),.02);bx('a','漆',o(0,0,.86),T_,up,(.20,.72,.17),hexs('#e07a2c'),.03);bx('a','漆',o(0,0,1.60),T_,up,(.24,.05,.21),hexs('#f0ece0'),.02)
    bx('a','漆',o(0,-.172,1.18),T_,up,(.13,.20,.012),hexs('#f0ece0'),.006);bx('a','漆',o(-.045,-.19,1.18),T_,up,(.028,.13,.016),hexs('#2b2f2e'),.008);tube('a','漆',[o(.06,-.185,1.10),o(.06,-.205,1.10)],.026,hexs('#b9382f'),14);bx('a','漆',o(.06,-.186,1.24),T_,up,(.035,.035,.006),hexs('#8f958f'),.003)
take('求救电话',sos,22.,13.55)
take('里程柱',lambda:bx('a','漆',yt_(22.,13.11,.60),frame(22.)[0],up,(.03,.62,.03),hexs('#8f958f'),.005),22.,13.11)
take('里程柱桥',lambda:bx('a','漆',yt_(22.,12.95,1.25),frame(22.)[0],up,(.02,.28,.02),hexs('#9aa19c'),.004),22.,12.95)
take('牌杆',lambda:post('a',yt_(22.,13.42,0.),1.),22.,13.42)          # 1 米高，照需要拉长
def gpole():
    global plate;k=plate;plate=lambda *a,**q:None
    try:gantrysign('a',22.,-1,'预告',1)
    finally:plate=k
take('悬臂牌架',gpole,22.,-13.55)
# ---- 灯：灯杆一份；两圈漆、蓝帽、灯头另外一份白的，照地区上色
mk.OB={};ROADL=[];_q=open('lamppost.py').read().replace("save(OUT+'高速路灯.glb'","LPO=o;(lambda *a:None)(OUT").replace("bl=hexs('#2f77a6')","bl=np.array([1.,1.,1.])*.97");_add_o=mk.add
LB=[];_w=mk.add
def _cap(ob,mat,V,F,uv=None,col=(1,1,1),smooth=False,N=None):
    c_=np.asarray(col,float);k=c_.ndim==1 and abs(c_[0]-c_[2])<1e-6 and abs(c_[0]-c_[1])<1e-6 and c_[0]>.5;_w(ob+('圈' if k else ''),mat,V,F,uv,col,smooth,N)
mk.add=_cap;_t=globals().get('add');globals()['add']=_cap
import base as _b
exec(compile("import mk as _mk\n"+_q.replace("o.setdefault('高速路灯',{})[mat]","o.setdefault('高速路灯'+ob_2[1:],{})[mat]"),'lamppost','exec'));mk.add=_w
for n_,ms in LPO.items():SRC['灯圈' if n_.endswith('圈') else '灯杆']={m:[v[0],v[1],v[2],v[4][:,:3],v[3]] for m,v in ms.items()}
# ---- 绿篱：叶子一份，花另外一份白的
_ob=mk.OB;mk.OB={};G_=open('hedge.py').read();exec(G_.split("hedge('篱0'")[0])
for k in range(2):hedge(f'绿篱{k}',31+k,None)
_gf=G_.split("hedge('篱0'")[0].replace("F+=[(o,o+k,o+k+1) for k in range(1,5)]","k=g.uniform()<.20*(.3+y);F+=[(o,o+k_,o+k_+1) for k_ in range(1,5)] if k else []").replace("k=fl is not None and g.uniform()<.20*(.3+y);","").replace("g.normal(0,.5,3)","g.normal(0,.4,3)").replace("def hedge","def hedgef").replace("(g.uniform(-.03,.07)+b_)","(.075+b_)")
exec(_gf);hedgef('篱花',41,['#ffffff','#f4f0ec'])
for (n_,m),v in mk.OB.items():P,N,U,C_=[np.concatenate([a[i] for a in v]) for i in range(4)];SRC.setdefault(n_,{})[m]=[P,N,U,C_]
# ---- 软影
_g=np.arange(28);_z=np.sqrt(1-(_g+.5)/28);_r=np.sqrt(1-_z*_z);HEM=np.c_[_r*np.cos(_g*2.39996),_r*np.sin(_g*2.39996),_z]
def scene(T):s=rts.EmbreeScene();TriangleMesh(s,T.astype(np.float32));return s
def ao(sc,P,N):
    b1=np.cross(N,np.where(np.abs(N[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));b1/=np.maximum(np.linalg.norm(b1,axis=1),1e-9)[:,None];b2=np.cross(N,b1);a=0
    for v in HEM:a=a+np.clip(sc.run((P+N*.015).astype(np.float32),(b1*v[0]+b2*v[1]+N*v[2]).astype(np.float32),np.full(len(P),2.5,np.float32),query='DISTANCE')/2.5,0,1)
    return (a/28)**.9
SCG,SCB=scene(GRD),scene(BRG);o={};INFO={}
BRIDGE=('隔音墙桥','桥栏','桥端石柱','桥排水口','桥灯托座','里程柱桥')
for n_,ms in SRC.items():
    org=ms.pop('_o',None);T_=np.concatenate([v[0].reshape(-1,3) for m,v in ms.items()]);q={}
    own=n_ in('石墙头','护栏头','求救电话','隔音墙','隔音墙桥','悬臂牌架','急流槽','桥台','桥端石柱');sc=(SCB if n_ in BRIDGE else SCG)
    if own and org is not None:sc=scene(np.concatenate([BRG if n_ in BRIDGE else GRD,(T_+org).reshape(-1,3,3)]))
    for m,v in ms.items():
        P,N,U,C_=v[:4];U2=v[4] if len(v)>4 else np.c_[np.zeros(len(P)),np.ones(len(P))];a=np.ones(len(P)) if org is None or m in('反光','叶') else ao(sc,P+org,N)
        q[m]=(P,N,U,U2,np.c_[C_,a])
    o[n_]=q;INFO[n_]=dict(面=int(len(T_)//3),大小=[round(float(v),2) for v in np.r_[T_.min(0),T_.max(0)]])
for k,v in COLP.items():          # 碰撞不能比零件长：护栏的碰撞原来有 20 米长，弯道上会戳进车道
    if k.startswith('护栏') and len(v):x=.1 if k=='护栏尾柱' else 2.0;v[:,0]=np.clip(v[:,0],-x,x)
save(HERE+'/零件.glb',o,None);json.dump(dict(零件=INFO,碰撞={k:np.round(v,3).tolist() for k,v in COLP.items() if len(v)}),open(HERE+'/零件.json','w'),ensure_ascii=False)
for k,v in INFO.items():print(k,v['面'],v['大小'])
