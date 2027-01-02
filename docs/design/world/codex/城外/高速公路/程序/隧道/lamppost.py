# 高速路灯一盏（原点在杆脚，+X 朝路）。跟海边小镇的路灯一家：石脚、白杆、上下两圈蓝漆、铜尖、一圈圈的透镜；高 11 米、长臂、扁灯头，一看就是高速的
_ob=mk.OB;mk.OB={};wp_=hexs('#eeebe2');bl=hexs(cfg.Q.get('灯漆','#2f77a6'));cu=hexs('#c79a55');v3=lambda x,y,z=0.:np.array([x,y,z],float);X_=v3(1,0);hp=10.25
tube('灯','石',[v3(0,-.35),v3(0,.20),v3(0,.235)],[.185,.185,.165],hexs('#a39f9c'),24)
tube('灯','漆',[v3(0,.235),v3(0,.255)],[.155,.155],SS*.9,24)
for k in range(4):a=(k+.5)*np.pi/2;b=v3(.128*math.cos(a),.255,.128*math.sin(a));tube('灯','漆',[b,b+up*.030],.014,SS*.75,6)
rp=lambda y:np.interp(y,[.25,hp],[.098,.052])
ys=np.r_[.255,np.linspace(.9,hp,7)];tube('灯','漆',[v3(0,y) for y in ys],[rp(y) for y in ys],wp_,20,False)
for a,b in((1.25,2.05),(8.55,9.35)):
    tube('灯','漆',[v3(0,a),v3(0,b)],[rp(a)+.003,rp(b)+.003],bl,20,False)
    for y in(a,b):tube('灯','漆',[v3(0,y-.018),v3(0,y-.014),v3(0,y+.014),v3(0,y+.018)],[rp(y)+.002,rp(y)+.010,rp(y)+.010,rp(y)+.002],bl*.85,20,False)
bx('灯','漆',v3(-rp(.75)-.001,.78),up,v3(0,0,1),(.17,.045,.007),wp_*.93,.004);tube('灯','漆',[v3(-rp(.75)-.007,.86),v3(-rp(.75)-.011,.86)],.010,SS*.7,8)          # 检修口
tube('灯','漆',[v3(0,hp-.02),v3(0,hp+.05),v3(0,hp+.16)],[.066,.066,.050],bl,20);tube('灯','漆',[v3(0,hp+.15),v3(0,hp+.20),v3(0,hp+.25),v3(0,hp+.34)],[.018,.034,.030,.004],cu,14)          # 顶上蓝帽、铜尖
t=np.linspace(0,1,15);A,B,C_,D_=v3(.0,hp-.62),v3(.55,hp+.38),v3(1.35,LHH+.02),v3(LARM-.38,LHH+.055)          # 弯臂
Pz=np.array([(1-v)**3*A+3*(1-v)**2*v*B+3*(1-v)*v*v*C_+v**3*D_ for v in t]);tube('灯','漆',Pz,np.linspace(.046,.032,15),wp_,14)
tube('灯','漆',[v3(0,hp-.74),v3(0,hp-.735),v3(0,hp-.50),v3(0,hp-.495)],[.056,.072,.072,.056],bl*.9,20,False)
Pb=v3(.0,hp+.02);Pe=Pz[8];tube('灯','漆',[Pb,(Pb+Pe)/2+up*.03,Pe],.012,wp_*.9,8)          # 细拉杆
# 灯头：扁扁的，前面窄一点
ht=LHH;L0,L1=LARM-.46,LARM+.44;n_s=18;xs=np.linspace(0,1,n_s);wd=lambda f:.075+.085*np.sin(np.clip(f*1.12+.16,0,1)*np.pi)**.55;V=[];m_=9
for f in xs:
    w_=wd(f);h_=.050*np.sin(np.clip(f*.9+.09,0,1)*np.pi)**.5+.012;a=np.linspace(0,np.pi,m_);V+=[v3(L0+(L1-L0)*f,ht+.020+h_*math.sin(b),w_*math.cos(b)) for b in a]
V=np.array(V);i,j=np.meshgrid(np.arange(n_s-1),np.arange(m_-1),indexing='ij');a=(i*m_+j).ravel();F=np.r_[np.c_[a,a+m_+1,a+1],np.c_[a,a+m_,a+m_+1]];ct=np.repeat(np.array([[L0+(L1-L0)*(xs[q]+xs[q+1])/2,ht,0] for q in range(n_s-1)]),m_-1,0);put('灯','漆',V,F,None,bl,V[F].mean(1)-np.r_[ct,ct],smooth=True)
for q in(0,n_s-1):put('灯','漆',V[q*m_:(q+1)*m_],[(0,k,k+1) for k in range(1,m_-1)],None,bl*.9,X_*(-1 if q==0 else 1))
ring=[(L0+(L1-L0)*f,wd(f)) for f in xs]+[(L0+(L1-L0)*f,-wd(f)) for f in xs[::-1]];g=Polygon(ring);R_2=np.array(ring)
for k in range(len(ring)):A,B=R_2[k],R_2[(k+1)%len(ring)];d=(A+B)/2-[LARM,0];q=[v3(A[0],ht,A[1]),v3(B[0],ht,B[1]),v3(B[0],ht+.021,B[1]),v3(A[0],ht+.021,A[1])];put('灯','漆',q,[(0,1,2),(0,2,3)],None,wp_,v3(d[0],0,d[1]))          # 白色收边
for t_ in sh.get_parts(sh.constrained_delaunay_triangles(g)):q=sh.get_coordinates(t_)[:3];put('灯','漆',[v3(x,ht,z) for x,z in q],[(0,1,2)],None,wp_*.96,-up)
for k in range(7):          # 一条条透镜，像灯塔的玻璃
    x=LARM-.25+k*.083;w_=.105*(1-.25*abs(k-3)/3)+.018;bar('灯','路灯罩',v3(x,ht-.004,-w_),v3(x,ht-.004,w_),.062,.018,hexs('#ffdfa2'),.007)
for k in range(4):x=LARM-.22+k*.12;bar('灯','漆',v3(x,ht+.072,-.075),v3(x,ht+.072,.075),.018,.030,bl*.88,.004)          # 散热片
tube('灯','漆',[v3(LARM-.34,ht+.05),v3(LARM-.34,ht+.115),v3(LARM-.34,ht+.125)],[.030,.030,.018],wp_*.9,12)
o={}
for (ob_2,mat),v in mk.OB.items():
    P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)];k=np.full(len(P),0.)
    st=1+np.clip(.10+.35*np.clip(1-np.linalg.norm(P-v3(LARM,ht),axis=1)/3.2,0,1)+np.clip((3.-P[:,1])/3.,0,1)*.28*np.clip(N[:,1]*.4+N[:,0]*.6+.5,0,1),0,4)/8
    o.setdefault('高速路灯',{})[mat]=(P,N,U,np.c_[k,st],np.c_[Cc,np.ones(len(P))])
save(OUT+'高速路灯.glb',o,None);print('路灯一盏',sum(len(a[0])//3 for a in o['高速路灯'].values()),'面，共',len(ROADL),'盏');mk.OB=_ob
