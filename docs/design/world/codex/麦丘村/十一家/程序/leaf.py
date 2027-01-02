import sys;sys.path.insert(0,'/tmp/n/D')
exec(open('/tmp/w/scn.py').read())
import base
from base import load
RES=float(os.environ.get('RES','.5'));SPP=int(os.environ.get('SPP','24'));OUTF=os.environ.get('OUTF','/tmp/w/leaf_t.png');CROP=os.environ.get('CROP')
L,G=load('leaf');EX,EZ=8876.106,7040.319
def cls(c,tol=.006,pred=None):
    out=[]
    for n,A in L:
        if 'Building' in n:continue
        T=A.reshape(-1,3,6);k=(np.abs(T[:,0,3:6]-c)<tol).all(1)&(np.abs(T[:,:,1]-G).max(1)<30);T=T[k]
        if len(T):out.append(np.stack([T[:,:,0],-T[:,:,2],T[:,:,1]-G],-1))
    return np.concatenate(out)
near=lambda T:T[(T[:,:,0].min(1)>-12)&(T[:,:,0].max(1)<170)&(np.abs(T[:,:,1]).max(1)<130)]
road=near(cls((.70,.71,.69)));walk=near(cls((.85,.80,.72)))
def uni(T):
    q=[Polygon(t[:,:2]) for t in T];q=[p for p in q if p.is_valid and p.area>1e-5];return unary_union([p.buffer(.015) for p in q]).buffer(.03).buffer(-.045)
RP,WP=uni(road),uni(walk)
RP=RP.buffer(.3).buffer(-.6).buffer(.3)
hr=Hgt(road.reshape(-1,3),1.1,.6);hw_=Hgt(walk.reshape(-1,3),1.0,.5)
hroad=lambda xy:hr(xy,20)
hwalk=lambda xy:np.maximum(hw_(xy,20),hroad(xy)+.10)
# 草地：路边、墙脚、树篱脚的高，补成顺的一片
Q=[]
for n,A in L:
    if 'Roofs' in n or 'Pane' in n or 'Porch' in n:continue
    q=np.c_[A[:,0],-A[:,2],A[:,1]-G];q=q[(q[:,0]>-10)&(q[:,0]<170)&(np.abs(q[:,1])<130)&(q[:,2]>-20)&(q[:,2]<20)]
    if len(q) and np.ptp(q[:,2])>.0:Q.append(q)
Q=np.concatenate(Q);ij=np.floor(Q[:,:2]).astype(int);key=ij[:,0]*10000+ij[:,1];o=np.lexsort((Q[:,2],key));_,f=np.unique(key[o],return_index=True);low=Q[o][f]
tt=cKDTree(low[:,:2])
for _ in range(3): # 墙脚、窗台抬高的点去掉
    d_,i_=tt.query(low[:,:2],k=min(26,len(low)));md=np.percentile(low[i_,2],35,axis=1);kp=low[:,2]<md+.55;low=low[kp];tt=cKDTree(low[:,:2])
hg=Hgt(low,3.0,1.);hland=lambda xy:hg(xy,24)
print('路',RP.area,'人行道',WP.area)
# ---------- 马路 ----------
n=N_('asphalt');a=n.noise(.16,2.,rough=.4);b=n.noise(150.,3.,rough=.75);c=n.noise(1.3,3.);vo=n.n('ShaderNodeTexVoronoi');n.link(n.pos,vo.inputs['Vector']);vo.inputs['Scale'].default_value=95.
v2=n.n('ShaderNodeTexVoronoi');n.link(n.pos,v2.inputs['Vector']);v2.inputs['Scale'].default_value=62.;sp=n.n('ShaderNodeSeparateColor');n.link(v2.outputs['Color'],sp.inputs[0]);vz=n.n('ShaderNodeSeparateColor');n.link(vo.outputs['Color'],vz.inputs[0])
f=n.math('ADD',n.math('ADD',n.math('MULTIPLY_ADD',a,.20,.66),n.math('MULTIPLY',c,.10)),n.math('ADD',n.math('MULTIPLY',sp.outputs[0],.17),n.math('MULTIPLY',vz.outputs[0],.15)));n.bump(n.math('ADD',n.math('MULTIPLY',vo.outputs[0],.8),n.math('MULTIPLY',v2.outputs[0],.8)),.006,.8);ASPH=n.out(n.scale(n.col.outputs[0],f),.86)
def ground(name,poly,hf,cell,col,mat,dz=0.):
    x0,y0,x1,y1=poly.bounds;nx,ny=int((x1-x0)/cell)+2,int((y1-y0)/cell)+2;X=x0+np.arange(nx)*cell;Y=y0+np.arange(ny)*cell;XX,YY=np.meshgrid(X,Y,indexing='ij');xy=np.c_[XX.ravel(),YY.ravel()]
    from shapely import contains_xy
    ins=contains_xy(poly,xy[:,0],xy[:,1]).reshape(nx,ny);k=ins[:-1,:-1]&ins[1:,:-1]&ins[:-1,1:]&ins[1:,1:];ii=np.arange(nx*ny).reshape(nx,ny);F=np.stack([ii[:-1,:-1],ii[1:,:-1],ii[1:,1:],ii[:-1,1:]],-1)[k];u,inv=np.unique(F,return_inverse=True);p=xy[u];z=np.concatenate([hf(p[i:i+20000]) for i in range(0,len(p),20000)])+dz;return tris(name,np.c_[p,z],inv.reshape(-1,4),col,mat,smooth=True)
view=Polygon([(-6,-7),(-6,8),(25,34),(110,75),(110,-75),(25,-24)])
R1=RP.intersection(view.buffer(4));hroad2=lambda xy:hr2(xy,30)
hr2=Hgt(road.reshape(-1,3),2.2,.6)
ground('road',R1.buffer(.5),hroad2,.4,lin('9b9ca3') if os.environ.get('ANIME') else lin('a5a19b'),ASPH)
# ---------- 路沿、排水沟、石板 ----------
KP=[];
for g in(RP.geoms if isinstance(RP,MultiPolygon) else[RP]):
    for rg in(g.exterior,*g.interiors):
        q=smooth_line(np.array(rg.coords),.25,.35);q=q[(q[:,0]>-25)&(q[:,0]<130)&(np.abs(q[:,1])<110)]
        if len(q)>20:KP.append(np.c_[q,gaussian_filter(hr(q,24),6)])
KP=np.concatenate(KP);kt=cKDTree(KP[:,:2]);hws=Hgt(walk.reshape(-1,3),2.4,.5)
def hk(xy):d,i=kt.query(np.atleast_2d(xy),k=6);w=1/(d+.05);return (KP[i,2]*w).sum(1)/w.sum(1),d[:,0]
def hkerb(xy):return hk(xy)[0]+.13
def hwalk(xy):
    z,d=hk(xy);w=np.clip(d/1.7,0,1)**1.5;return (z+.13+.012*d)*(1-w)+np.maximum(hws(xy,30),z+.13)*w
PALE=[lin(q) for q in('d9cfbd','cfc6b6','ddd4c3','c9c1b3','d4c8b4')];KC=[lin(q) for q in('b9b2a6','b0aa9f','beb8ad')];SC=[lin(q) for q in('9c978e','a8a298','928e87','b0a99d')]
pk=lambda C:np.array(C[rng.integers(len(C))])*rng.uniform(.94,1.05)
def quadp(q,nr,i0,i1,d0,d1):
    a=q[i0:i1+1]+nr[i0:i1+1]*d0;b=q[i0:i1+1]+nr[i0:i1+1]*d1;p=Polygon(np.r_[a,b[::-1]]);return p if p.is_valid else p.buffer(0)
rings=[]
for g in(RP.geoms if isinstance(RP,MultiPolygon) else[RP]):rings+=[g.exterior,*g.interiors]
VW=view.buffer(1);near_v=lambda p:math.hypot(*p)
for rg in rings:
    q=smooth_line(np.array(rg.coords),.08,.35);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;nr=np.c_[-d[:,1],d[:,0]]
    t=q[len(q)//2]+nr[len(q)//2]*.3
    if RP.contains(Point(t)):nr=-nr
    from shapely import contains_xy
    ins=contains_xy(VW,q[:,0],q[:,1])&(np.hypot(q[:,0],q[:,1])<78)
    runs=[];i=0
    while i<len(q):
        if ins[i]:
            j=i
            while j<len(q)-1 and ins[j]:j+=1
            runs.append((i,j));i=j
        i+=1
    ds=.08
    for a,b in runs:
        if b-a<20:continue
        i=a # 路沿石
        while i<b-4:
            j=min(b,i+int(rng.uniform(.85,1.05)/ds));slab(quadp(q,nr,i,j,0,.17),hkerb,pk(KC),0,.004,.022,.22,.001);i=j
        for k in range(2): # 两行小方石的浅沟
            i=a+int(rng.integers(0,3))
            while i<b-2:
                far=math.hypot(*q[i]);w=.17 if far<24 else .5;j=min(b,i+max(2,int(w/ds)));slab(quadp(q,nr,i,j,-.17*(k+1),-.17*k-.0),lambda xy:hk(xy)[0],pk(SC),.012-.004*k,.005,.012,.06,.002);i=j
        # 石板：每行宽一点窄一点，沿着弯走
        d0=.18
        rows=[.46,.62,.50,.66,.54,.60,.5]
        for w in rows:
            i=a
            hit=False
            while i<b-3:
                j=min(b,i+int(rng.uniform(.55,1.15)/ds));j=b if b-j<4 else j;p=quadp(q,nr,i,j,d0,d0+w).intersection(WP);
                if not p.is_empty and p.area>.02:slab(p,hwalk,pk(PALE),.0,.006,.010,.06,.0022);hit=True
                i=j
            d0+=w
            if not hit:break
slabs('stones')
ground('walkbase',WP.intersection(VW.buffer(3)).difference(RP.buffer(.22)),lambda p:hwalk(p),.35,np.array(lin('8f8575')),'plain',-.030)
# ---------- 草 ----------
D_=json.load(open('/tmp/h/all_leaf.json'));BY={b['编号']:b for b in D_}
yard=[Polygon([(9.7,-5.8),(18.6,-6.9),(19.3,-8),(19.3,-16),(9.7,-16)])]
paved=unary_union([RP.buffer(.2),WP.buffer(.05)])
land=view.buffer(6).difference(paved.buffer(-.5))
n=N_('soilgrass');a=n.noise(.35,3.);b=n.noise(9.,4.);D3=n.mix(n.math('ADD',n.math('MULTIPLY',a,.7),n.math('MULTIPLY',b,.3)),lin('4f7f35'),lin('8fae57'));GRS=n.out(D3,.95)
ground('land',land.buffer(.1),hland,.6,(1,1,1),GRS,-.06);ground('under',land.buffer(1.4),hland,.6,(1,1,1),GRS,-.20)
far_=Polygon([(100,-110),(100,110),(420,300),(420,-300)]);ground('farland',far_,lambda p:hland(np.c_[np.clip(p[:,0],0,160),np.clip(p[:,1],-120,120)])-.4,6.,(1,1,1),GRS)
carp=Polygon([(9.0,4.6),(12.6,4.3),(13.1,12),(9.4,12.3)])
gz=land.intersection(Polygon([(2,3.6),(26,34),(75,60),(75,-6),(41,-9),(29,0)])).difference(carp.buffer(-.9))
for a_,b_,cnt in((0,24,260000),(24,45,200000),(45,80,160000)):
    p=gz.intersection(Point(0,0).buffer(b_)).difference(Point(0,0).buffer(a_) if a_ else Point(-99,0))
    if not p.is_empty:grass('grass',p,hland,cnt,(.05,.13) if a_<24 else (.08,.18),.010+a_*.0005,(.35,.85))
for g in(WP.geoms if WP.geom_type=='MultiPolygon' else[WP]): # 人行道的侧边：接到草地，不留缝
    for rg in(g.exterior,*g.interiors):
        q=smooth_line(np.array(rg.coords),.3,.2);q=q[(np.abs(q)<110).all(1)]
        if len(q)<4:continue
        z=hwalk(q);m=len(q);J=np.linalg.norm(np.diff(q,axis=0),axis=1)<.8;tris('walk_side',np.r_[np.c_[q,z-.02],np.c_[q,z-.9]],[(i,i+1,m+i+1,m+i) for i in range(m-1) if J[i]],np.array(lin('b3aa98')),'plain')
# 草里的小花：一丛一丛，有密有疏
from shapely import contains_xy as cxy_
rf=np.random.default_rng(11);cs=rf.uniform([8,3],[40,30],(260,2));cs=cs[cxy_(gz.buffer(-.4),cs[:,0],cs[:,1])]
for i,c in enumerate(cs[:110]):
    m=int(rf.choice([5,9,16,34],p=[.35,.3,.22,.13]));p=c+rf.normal(0,.16+.012*m,(m,2));p=p[cxy_(gz,p[:,0],p[:,1])]
    if not len(p):continue
    z=hland(p)+rf.uniform(.09,.17,len(p));col=np.array(lin(('f6f3e6','f6f3e6','f1dc82','c9b6dc')[i%4]));k=5
    leaves('daisy',np.repeat(np.c_[p,z],k,0),np.tile([0,0,1.],(len(p)*k,1))+rf.normal(0,.12,(len(p)*k,3)),.050,np.tile(col,(len(p)*k,1))*rf.uniform(.9,1.05,(len(p)*k,1)))
# ---------- 树篱 ----------
for pts,dn,sz in(([(19.7,-15.8),(19.7,-13.3)],420,.055),([(19.7,-11.9),(19.6,-7.8),(18.9,-6.7),(17.7,-6.2),(9.75,-5.5),(9.2,-11.3)],700,.05),([(40.3,1.4),(51.3,-8.8)],230,.09),([(30.1,6.6),(30.1,.3)],330,.075),([(53.7,24.),(44,32.9),(32.4,40.6),(30.3,38.4),(30.1,11.3),(38.9,3.2),(39.7,3.1)],190,.095),([(56.6,21.4),(54.8,23.)],180,.10)):
    hedge(pts,hland,.62,1.12,dn,sz,seed=len(pts))
# ---------- 木栅栏 ----------
OAK_=lin('a98c69')
def fence(pts):
    ln=LineString(pts);n=max(1,round(ln.length/1.75));P=[np.array(ln.interpolate(i/n*ln.length).coords[0]) for i in range(n+1)];z=[float(hland(p)[0]) for p in P]
    for p,zz in zip(P,z):
        box((.115,.115,1.22),(p[0],p[1],zz+.55),rot=M.Rotation(math.atan2(P[-1][1]-P[0][1],P[-1][0]-P[0][0])+rng.normal(0,.02),3,'Z'),axis=2,col=OAK_,bev=.012,kind=1.1)
        H.loft([[V((p[0]+math.cos(t)*r,p[1]+math.sin(t)*r,zz+h)) for t in np.linspace(0,2*pi,13)[:-1]] for r,h in((.075,1.16),(.078,1.185),(.05,1.215),(.012,1.23))],[[(0,0,0)]*12]*4,True,True,vary(OAK_,.05),1.05)
    for a,b,za,zb in zip(P[:-1],P[1:],z[:-1],z[1:]):
        e=b-a;l=np.linalg.norm(e);an=math.atan2(e[1],e[0]);sl=math.atan2(zb-za,l);rot=M.Rotation(an,3,'Z')@M.Rotation(-sl,3,'Y')
        for h,w in((.30,.10),(.62,.10),(.95,.115)):box((l-.02,.045,w),(*((a+b)/2),(za+zb)/2+h+rng.normal(0,.004)),rot=rot@M.Rotation(rng.normal(0,.004),3,'Y'),axis=0,col=OAK_,bev=.014,kind=1.05,va=.08)
for l in([(-.4,5.5),(8.4,4.7),(12.1,4.5)],[(13.6,4.4),(17.9,4.),(18.8,4.3),(19.8,5.5),(19.9,6.2),(20.,14.1),(13.3,14.8)],[(20,18.9),(20.1,33.1),(11.2,33.2)],[(20,14.7),(20,15.4)]):fence(l)
# 门：两扇开着的矮木门 12.1..13.6 之间
part('fence')
# ---------- 车棚：四根柱、斜撑、瓦顶 ----------
cz=float(hland((11.,8.6))[0]);an=-1.477+pi/2;tf=M.Translation((10.9,8.55,cz))@M.Rotation(an,4,'Z');cw,cd=3.5,5.8;ch=2.45;rs=1.15
for x in(-1,1):
    for y in(-1,0,1):
        box((.15,.15,ch),(x*cw/2,y*(cd/2-.2),ch/2),axis=2,col=OAK_,bev=.012,kind=1.1);box((.26,.26,.16),(x*cw/2,y*(cd/2-.2),.04),axis=0,col=lin('b9b2a6'),bev=.02,kind=.2)
        for s in(-1,1):
            if abs(y+s)<=1:box((.08,.70,.09),(x*cw/2,y*(cd/2-.2)+s*.27,ch-.30),rot=M.Rotation(-s*.78 if 1 else 0,3,'X'),axis=1,col=OAK_,bev=.008,kind=1.1)
    box((.15,cd+.5,.18),(x*cw/2,0,ch+.09),axis=1,col=OAK_,bev=.012,kind=1.1)
for y in np.linspace(-cd/2-.15,cd/2+.15,6):
    if True:box((cw+.1,.12,.16),(0,y,ch+.10),axis=0,col=OAK_,bev=.010,kind=1.1)
    for x in(-1,1):
        an2=math.atan2(rs,cw/2+.35);l=math.hypot(rs,cw/2+.35);box((l,.08,.11),(x*(cw/2+.35)/2,y,ch+.18+rs/2-.02),rot=M.Rotation(x*an2,3,'Y'),axis=0,col=OAK_,bev=.008,kind=1.1)
part('carport',tf);w4=lambda x,y,z:tuple(tf@V((x,y,z)))
TL=lin('a5735c');e=cw/2+.42;yy=cd/2+.32;zz=ch+.14
roof('cp1',[w4(e,-yy,zz),w4(e,yy,zz),w4(0,yy,zz+rs+.13),w4(0,-yy,zz+rs+.13)],TL);roof('cp2',[w4(-e,yy,zz),w4(-e,-yy,zz),w4(0,-yy,zz+rs+.13),w4(0,yy,zz+rs+.13)],TL);ridge(w4(0,-yy,zz+rs+.17),w4(0,yy,zz+rs+.17),TL)
tris('cpfloor',[w4(-1.9,-3.4,.02),w4(1.9,-3.4,.02),w4(1.9,3.4,.02),w4(-1.9,3.4,.02)],[(0,1,2,3)],lin('b9ad98'),'stone');tris('cpside',[w4(x_,y_,z_) for z_ in(.02,-.75) for x_,y_ in((-1.9,-3.4),(1.9,-3.4),(1.9,3.4),(-1.9,3.4))],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],lin('a89c88'),'stone')
CAR='/mnt/project-files/story/车和火车设计/给Codex/模型/leaf.glb'
if os.path.exists(CAR):glb(CAR,tf@M.Rotation(0,4,'Z'))
# ---------- 房子 ----------
FL=json.load(open('/tmp/w/floors.json'));ST=json.load(open('/tmp/w/style.json'))
def body(i):
    b=BY[i];q=b['位置'];o=(q['门面正中'][0]-EX,-(q['门面正中'][1]-EZ));r=(q['往右'][0],-q['往右'][1]);tf=frame(o,r,q['一楼地板海拔']-G);E=b['外观'];S=ST[str(i)];Wd,De=b['宽'],b['深'];hw=Wd/2;ev,rd=E['屋顶']['檐口'],E['屋顶']['脊高'];wc=lin(S['墙']);tc=lin(S['瓦']);w=lambda x,y,z:tuple(tf@V((x,y,z)))
    npz(f'/tmp/w/out/f{i}.npz',tf);npz(f'/tmp/w/out/back{i}.npz',tf,'plain');dj=json.load(open(f'/tmp/w/out/door{i}.json'))
    hs=-dj['朝'];dt=tf@M.Translation((dj['x'],dj['深'],0));npz(f'/tmp/w/out/door{i}.npz',dt);npz(f'/tmp/w/out/doorglass{i}.npz',dt,'glass');npz(f'/tmp/w/out/glass{i}.npz',tf,'glass')
    if os.path.exists(f'/tmp/w/out/awn{i}.npz'):npz(f'/tmp/w/out/awn{i}.npz',tf,'cloth')
    dd=[a for a in E['门'] if a['面']=='S'][0];cx,wd=dd['中'],dd['宽'];pc=lin(S['店面'])
    for e_ in(-1,1):box((.14,.10,.42),(cx+e_*(wd/2+.045),.045,.19),axis=2,col=pc,bev=.004,kind=.8)
    zg=FL[str(i)]['door'];box((wd+.50,.44,.30),(cx,-.23,-.035-.15),axis=0,col=lin('cfc6b4'),bev=.016,kind=.2);part('step',tf)
    # 楼上窗里面
    for k,g in enumerate(json.load(open(f'/tmp/w/out/f{i}.json'))['win']):
        obs=win_proto(g['宽'],1.45,False,False,0,k%3)[-4:];put([o for o in obs if o.name.startswith(('win_room','win_cur'))],tf@M.Translation((g['中'],0,g['底'])))
    gab=E['屋顶']['脊']=='山墙朝街';sl=None
    # 侧墙、后墙
    for a_,b_ in(((-hw,De),(-hw,.0)),((hw,0),(hw,De)),((hw,De),(-hw,De))):
        P=[(*a_,-1.2),(*b_,-1.2),(*b_,ev),(*a_,ev)];tris('side',[tf@V(p) for p in P],[(0,1,2,3)],wc,'plaster')
    if gab:
        tris('gb',[w(-hw,De,ev),w(hw,De,ev),w(0,De,rd)],[(0,1,2)],wc,'plaster');k=(rd-ev)/hw;x=hw+.30;z0=ev-.30*k
        for s in(-1,1):
            qd=[w(-x,De+.16,z0),w(-x,-.12,z0),w(0,-.12,rd+.0),w(0,De+.16,rd)] if s<0 else [w(x,-.12,z0),w(x,De+.16,z0),w(0,De+.16,rd),w(0,-.12,rd)];roof('rf',[tuple(np.array(p)+[0,0,.045]) for p in qd],tc)
        ridge(w(0,-.14,rd+.10),w(0,De+.2,rd+.10),tc)
    else:
        ins=E['屋顶'].get('屋脊两头缩进',0);x=hw+.30;k=(rd-ev)/(De/2);z0=ev-.35*k+.05;y0,y1=-.35,De+.35;m=De/2;xr=hw-ins
        roof('r1',[w(-x,y0,z0),w(x,y0,z0),w(xr,m,rd),w(-xr,m,rd)],tc);roof('r2',[w(x,y1,z0),w(-x,y1,z0),w(-xr,m,rd),w(xr,m,rd)],tc);roof('r3',[w(-x,y1,z0),w(-x,y0,z0),w(-xr,m,rd),w(-xr,m,rd)],tc);roof('r4',[w(x,y0,z0),w(x,y1,z0),w(xr,m,rd),w(xr,m,rd)],tc)
        ridge(w(-xr,m,rd+.06),w(xr,m,rd+.06),tc)
        for a_ in(w(-x,y0,z0),w(x,y0,z0),w(x,y1,z0),w(-x,y1,z0)):
            c_=min((w(-xr,m,rd),w(xr,m,rd)),key=lambda p:math.dist(p,a_));ridge(np.array(a_)+[0,0,.06],np.array(c_)+[0,0,.06],tc)
    for c in E.get('烟囱',[]):chim(tf,c['u'],c['v'],ev-.5,c['顶']+.3)
    return tf
def chim(tf,u,v,z0,z1):
    n=int((z1-z0)/.085)
    for k in range(n):
        z=z0+.085*(k+.5)
        for s in range(4):
            for j in range(2):
                a=(-.15+.30*j+(.06 if k%2 else -.06)*0);c=[(a,-.27),(.27,a),(-a,.27),(-.27,-a)][s];box((.285,.10,.075) if s%2==0 else (.10,.285,.075),(u+c[0],v+c[1],z),axis=0 if s%2==0 else 1,col=lin('b98a70'),bev=.006,kind=.2,va=.10)
    box((.52,.52,z1-z0-.02),(u,v,(z0+z1)/2),axis=2,col=lin('cbbca4'),bev=.003,kind=.2);box((.72,.72,.09),(u,v,z1+.04),axis=0,col=lin('c9bda6'),bev=.02,kind=.2)
    H.loft([[V((u+math.cos(t)*r,v+math.sin(t)*r,z1+h)) for t in np.linspace(0,2*pi,17)[:-1]] for r,h in((.13,.08),(.12,.40),(.145,.42),(.145,.47),(.10,.47),(.10,.2))],[[(0,0,0)]*16]*6,True,False,lin('b06f52'),.22);part('chim',tf)
T_={i:body(i) for i in(864,852,17650,17649,17648)}
TIMB=lin('85705a')
# 852 旁边的一块：山墙朝街，窗用一样的
def annex():
    b=BY[852];tf=T_[852];x0,y0,x1,y1=b['旁边的块'][0]['范围'];ev=6.18;rs=2.36;c=(x0+x1)/2;w=x1-x0;t2=tf@M.Translation((c,y0,0));wc=lin('ece0c8');top=lambda x:ev+rs*(1-abs(x)/(w/2));win=[(e['中']-c,(0 if e['层']==1 else 3.2)+e['底'],.8,1.15) for e in b['外观']['窗'] if e.get('块')==1 and e['面']=='S']
    wall('annex',w,-1.5,ev+rs,win,wc,t2,top=top,step=.3)
    for k,(cc,zb,ww,hh) in enumerate(win):put(win_proto(.8,1.15,k==2,False,0,k%3),t2@M.Translation((cc,0,zb)))
    # 石脚、腰线、檐口木边
    x=-w/2
    while x<w/2-.01:
        l=min(rng.uniform(.45,.75),w/2-x);l=w/2-x if w/2-x-l<.3 else l
        for z in(.12,-.28,-.68):box((l-.007,.08,.39),(x+l/2,-.012,z),axis=0,col=lin('d6ccb4'),bev=.011,kind=.18,va=.05)
        x+=l
    box((w+.02,.05,.14),(0,-.02,3.06),axis=0,col=lin('e2d5bc'),bev=.012,kind=.3)
    th=math.atan2(rs,w/2);Ls=(w/2)/math.cos(th)+.25
    for e in(-1,1):
        m=M(((math.cos(th)*e,0,math.sin(th)*e,0),(0,1,0,0),(-math.sin(th),0,math.cos(th),ev+rs),(0,0,0,1)));box((Ls,.035,.19),(Ls/2,-.14,-.09),axis=0,col=TIMB,bev=.006,tf=m,kind=1.1);box((Ls,.14,.03),(Ls/2,-.07,-.02),axis=0,col=TIMB,bev=.004,tf=m)
        for d in(.35*Ls,.7*Ls):box((.12,.18,.14),(d,-.07,-.24),axis=1,col=TIMB,bev=.01,tf=m)
    tube([(w/2-.1,-.09,ev-.3),(w/2-.1,-.09,-.6)],.04,lin('8b9598'),.08,14);part('annexp',t2)
    W=lambda x,y,z:tuple(t2@V((x,y,z)));k=rs/(w/2);x=w/2+.28;z0=ev-.28*k+.04;d=y1-y0;tc=lin('ad7259')
    roof('ax1',[W(-x,d,z0),W(-x,-.14,z0),W(0,-.14,ev+rs+.04),W(0,d,ev+rs+.04)],tc);roof('ax2',[W(x,-.14,z0),W(x,d,z0),W(0,d,ev+rs+.04),W(0,-.14,ev+rs+.04)],tc);ridge(W(0,-.16,ev+rs+.12),W(0,d,ev+rs+.12),tc)
    P=[W(-w/2,0,-1),W(-w/2,d,-1),W(-w/2,d,ev),W(-w/2,0,ev),W(w/2,0,-1),W(w/2,d,-1),W(w/2,d,ev),W(w/2,0,ev)];tris('axs',P,[(0,1,2,3),(4,5,6,7)],wc,'plaster')
annex()
# 旧楼：木架老房子，石脚、每层木梁和立柱、挑出的檐、一棵老藤
def old():
    b=json.load(open('/tmp/n/D/b426.json'));q=b['位置'];o=(q['门面正中'][0]-EX,-(q['门面正中'][1]-EZ));r=(q['往右'][0],-q['往右'][1]);tf=frame(o,r,q['一楼地板海拔']-G);Wd,De=b['宽'],b['深'];hw=Wd/2;E=b['外观'];lv=[0,3.2,6.2,9.2];ev=12.2;rd=15.2;wc=lin('ece2cf');TB=lin('7f6a53');ST_=lin('d2c7b0')
    for f in'EN':
        W_=De if f=='E' else Wd;ft=tf@(M.Translation((hw,De/2,0))@M.Rotation(pi/2,4,'Z') if f=='E' else M.Translation((0,De,0))@M.Rotation(pi,4,'Z'))
        cx=lambda c:(c-De/2) if f=='E' else -c
        win=[(cx(e['中']),lv[e['层']-1]+e['底'],e['宽'],e['高'],e['层']) for e in E['窗'] if e['面']==f];wall('old'+f,W_,-1.6,ev,[a[:4] for a in win],wc,ft,step=.6)
        for k,(c,z,w,h,l) in enumerate(win):
            sh=l>1 and w>1;put(win_proto(w,h,sh and (k*7)%5==0,False,0,(k*5)%3),ft@M.Translation((c,0,z)))
            if l==1:box((w+.42,.07,.20),(c,-.015,z+h+.13),axis=0,col=ST_,bev=.012,kind=.2)
        # 石脚两层
        for j,(z,hh) in enumerate(((-.9,.42),(-.48,.42),(-.06,.42),(.33,.36))):
            x=-W_/2
            while x<W_/2-.01:
                l=min(rng.uniform(.6,1.1),W_/2-x);l=W_/2-x if W_/2-x-l<.4 else l;box((l-.008,.12,hh-.006),(x+l/2,-.03+rng.normal(0,.003),z+hh/2-.03),axis=0,col=ST_,bev=.014,kind=.18,va=.06);x+=l
        box((W_+.1,.17,.07),(0,-.04,.70),axis=0,col=ST_,bev=.02,kind=.2)
        # 木架：楼层处两根横梁夹一排梁头，窗两边立柱，四角斜撑
        for z in(3.2,6.2,9.2):
            box((W_+.06,.13,.20),(0,-.045,z-.10),axis=0,col=TB,bev=.014,kind=1.15);box((W_+.06,.09,.13),(0,-.03,z+.16),axis=0,col=TB,bev=.012,kind=1.1)
            m=round(W_/.85)
            for i in range(m+1):box((.12,.17,.13),(-W_/2+.06+(W_-.12)*i/m,-.07,z+.035),axis=1,col=TB,bev=.012,kind=1.1)
        for l in(2,3,4):
            z0,z1=lv[l-1]+.22,(lv[l]-.20 if l<4 else ev-.18);xs=sorted({-W_/2+.09,W_/2-.09}|{round(c+s*(w/2+.17),2) for c,z,w,h,ll in win if ll==l for s in(-1,1)});X=[]
            for x in xs:
                if not X or x-X[-1]>.30:X.append(x)
            for x in X:box((.155,.075,z1-z0),(x,-.022,(z0+z1)/2),axis=2,col=TB,bev=.010,kind=1.1)
            ww=[(c-w/2-.17,c+w/2+.17) for c,z,w,h,ll in win if ll==l]
            for a,c in zip(X[:-1],X[1:]):
                if c-a<.5:continue
                op=any(p<(a+c)/2<q_ for p,q_ in ww)
                zs=lv[l-1]+.9-.14
                if op:
                    for e in[e for e in win if e[4]==l and a<e[0]<c]:box((c-a-.15,.06,.12),((a+c)/2,-.018,e[1]-.13),axis=0,col=TB,bev=.009,kind=1.1);box((c-a-.15,.06,.12),((a+c)/2,-.018,e[1]+e[3]+.11),axis=0,col=TB,bev=.009,kind=1.1)
                else:
                    box((c-a-.15,.055,.11),((a+c)/2,-.016,zs),axis=0,col=TB,bev=.009,kind=1.1)
                    if (a<-W_/2+.2 or c>W_/2-.2) and c-a>.8:
                        s=1 if a<-W_/2+.2 else -1;hh=z1-zs-.1;ln=math.hypot(c-a-.15,hh);box((ln-.05,.050,.115),((a+c)/2,-.014,zs+.05+hh/2),rot=M.Rotation(-s*math.atan2(hh,c-a-.15),3,'Y'),axis=0,col=TB,bev=.009,kind=1.1)
        # 檐：椽子头、檐板、水槽、落水管
        box((W_+.1,.14,.2),(0,-.05,ev-.10),axis=0,col=TB,bev=.014,kind=1.15)
        for i in range(int(W_/.6)+1):box((.09,.75,.13),(-W_/2+.1+(W_-.2)*i/int(W_/.6),-.33,ev-.02),rot=M.Rotation(.2,3,'X'),axis=1,col=TB,bev=.010,kind=1.1)
        box((W_+1.2,.03,.16),(0,-.68,ev-.05),axis=0,col=TB,bev=.006,kind=1.);a=[(-.76+.075*math.cos(t),ev-.02+.075*math.sin(t)) for t in np.linspace(pi,2*pi,9)];b_=[(-.76+.068*math.cos(t),ev-.02+.068*math.sin(t)) for t in np.linspace(2*pi,pi,9)];H.loft([[V((x,*p)) for p in a+b_] for x in(-W_/2-.6,W_/2+.6)],[[(0,0,0)]*18]*2,True,True,lin('8b9598'),.1)
        for s in(-1,1):
            x=s*(W_/2-.35);tube([(x,-.74,ev-.10),(x,-.60,ev-.28),(x,-.20,ev-.50),(x,-.13,ev-.7),(x,-.13,-.9)],.05,lin('8b9598'),.08,14)
            for z in(1.5,4.6,7.6,10.6):tube([(x,-.13,z-.02),(x,-.13,z+.02)],.06,lin('8b9598'),.0,14)
        part('old',ft)
    W=lambda x,y,z:tuple(tf@V((x,y,z)));tc=lin('9a7a6c');x=hw+.72;y0,y1=-.72,De+.72;m=De/2;xr=hw-De/2+.2;z0=ev-.02
    roof('o1',[W(-x,y0,z0),W(x,y0,z0),W(xr,m,rd),W(-xr,m,rd)],tc,.24,.30);roof('o2',[W(x,y1,z0),W(-x,y1,z0),W(-xr,m,rd),W(xr,m,rd)],tc,.24,.30);roof('o3',[W(-x,y1,z0),W(-x,y0,z0),W(-xr,m,rd),W(-xr,m,rd)],tc,.24,.30);roof('o4',[W(x,y0,z0),W(x,y1,z0),W(xr,m,rd),W(xr,m,rd)],tc,.24,.30)
    for u,v in((9.,16.),(-3.,17.),(6.,8.)):chim(tf,u,v,13.,16.6)
    # 老藤：从地里一根粗茎，顺着墙角往上分开
    ft=tf@M.Translation((hw,De/2,0))@M.Rotation(pi/2,4,'Z');PT=[];x0=-7.4
    def grow(p,a,L,r,dp):
        P=[p];n=int(L/.22)
        for i in range(n):
            a+=rng.normal(0,.16)+(0-a)*.05;p=(p[0]+math.sin(a)*.22,-.07-.02*rng.random(),p[2]+math.cos(a)*.22)
            if p[2]>11.7:break
            P.append(p);PT.append((p[0],p[2],r))
            if dp<3 and rng.random()<(.17,.17,.12)[dp] and p[2]>1.2:grow(p,a+rng.choice([-1,1])*rng.uniform(.5,1.15),L*(1-i/n)*rng.uniform(.45,.8),r*.55,dp+1)
        if len(P)>2:tube(P,[max(.008,r*(1-.75*i/len(P))) for i in range(len(P))],lin('7a6650'),1.,7)
    for s in(-.16,0,.2):grow((x0+s,-.09,-1.),s*.7,13.0,.09,1)
    for zf in(3.05,6.05,9.1): # 顺着木梁往两边爬
        for sg in(-1,1):
            x,z=x0,zf;Ls=rng.uniform(2.2,4.6);n=int(Ls/.22);P=[]
            for i in range(n):
                x+=sg*.21;z+=rng.normal(.012,.05);P.append((x,-.10,z));PT.append((x,z,.03))
                if rng.random()<.10:grow((x,-.09,z),sg*rng.uniform(.1,.5),rng.uniform(.6,1.9),.018,2)
            tube(P,[.035*(1-.7*i/len(P)) for i in range(len(P))],lin('7a6650'),1.,7)
    part('vine',ft);A=[]
    for x,z,r in PT:
        if z<2.6 and rng.random()<.8:continue
        c=int(15*rng.uniform(.4,1.5));A+=[(x+rng.normal(0,.20),-.10-abs(rng.normal(0,.07)),z+rng.normal(-.06,.19)) for _ in range(c)]
    A=np.array(A);op=np.zeros(len(A),bool)
    for e in E['窗']:
        if e['面']=='E':c=e['中']-De/2;z=lv[e['层']-1]+e['底'];op|=(np.abs(A[:,0]-c)<e['宽']/2+.05)&(A[:,2]>z-.05)&(A[:,2]<z+e['高']+.05)
    A=A[~op];Pw=np.array([ft@V(p) for p in A]);nn=np.array(ft.to_3x3()@V((0,-1,.35)));leaves('vineleaf',Pw,np.tile(nn,(len(A),1))+rng.normal(0,.35,(len(A),3)),.15,green(.45+rng.normal(0,.16,len(A))+(-.12-A[:,1])*-1.5))
old()
# 远处的房子（原来的位置和大小）
FA=[]
for n_,A in L:
    if any(f'Building_{k}/' in n_ for k in(864,852,17650,17649,17648,426,859)):continue
    c=A[:,:3].mean(0)
    if 'Building' in n_ and c[0]>45 and (c[1]-G)<25 and -c[2]>c[0]*-.2:
        q=A.copy();c_=q[:,3:6]**2.2;y_=c_@[.3,.59,.11];w_=np.clip(np.ptp(c_,axis=1)/(c_.max(1)+1e-6)-.35,0,1)[:,None];roofy=(c_[:,0]>c_[:,2]*2.2)&(c_[:,1]<c_[:,0]*.6)&('Roofs' in n_);t_=np.where(roofy[:,None],c_*.8+.1*y_[:,None],np.array(lin('d9c9a8'))*np.clip(y_[:,None]*2.2+.15,.25,1.1));q[:,3:6]=np.where(w_>.02,t_,c_);FA.append(q)
if FA:
    A=np.concatenate(FA);tris('farh',np.c_[A[:,0],-A[:,2],A[:,1]-G],np.arange(len(A)).reshape(-1,3),A[:,3:6],'plaster');print('远处',len(A)//3)
exec(open('/tmp/w/leaf_in.py').read())
# ---------- 树 ----------
def tree(x,y,h,cr,seed,trunk=.16,leaf=.13,n=26000):
    r=np.random.default_rng(seed);z=float(hland((x,y))[0]);top=(x,y,z+h*.62);tube([(x,y,z-.2),(x+.05,y,z+h*.2),(x-.04,y+.03,z+h*.4),top],[trunk*1.25,trunk,trunk*.85,trunk*.55],lin('7d6650'),1.,12);C=[]
    for i in range(24):
        a=r.uniform(0,2*pi);e=r.uniform(-.35,1.);rr=cr*r.uniform(.45,.8);c=np.array([x+math.cos(a)*math.cos(e)*rr,y+math.sin(a)*math.cos(e)*rr,z+h*.66+math.sin(e)*rr*.95]);C.append((c,cr*r.uniform(.30,.46)));s=V((x,y,z+h*r.uniform(.32,.55)));tube([s,s.lerp(V(c),.5)+V((0,0,.1)),V(c)],[trunk*.38,trunk*.22,trunk*.08],lin('7d6650'),1.,7)
    part('tree');P=[];NN=[];TT=[]
    for c,rd in C:
        m=int(n/24);d=r.normal(0,1,(m,3));d/=np.linalg.norm(d,axis=1,keepdims=True);q=rd*r.uniform(.72,1.04,m);p=c+d*q[:,None]*[1,1,.8];P.append(p);NN.append(d+[0,0,.35]);TT.append(.30+.25*d[:,2]+.9*(q/rd-.85)+r.normal(0,.08,m))
        tris('crowncore',np.array([(0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,-1)])*rd*.72+c,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],np.array(lin('2c4c24')),'plain')
    P=np.concatenate(P);leaves('treeleaf',P,np.concatenate(NN)+r.normal(0,.35,(len(P),3)),leaf,green(np.concatenate(TT)))
tree(54.5,27.1,6.6,2.6,3,leaf=.2)
# ---------- 路灯 ----------
def lamp(x,y,rot):
    z=float(hwalk((x,y))[0]);N=glb('/tmp/n/L2/final/小叶镇_大街_高.glb',M.Translation((x,y,z))@M.Rotation(rot,4,'Z'))
    for o in N:
        if o.type!='MESH':continue
        for m in o.data.materials:
            b=m.node_tree.nodes.get('Principled BSDF')
            if not b:continue
            for l in list(m.node_tree.links):
                if l.to_node==b:m.node_tree.links.remove(l)
            b.inputs['Alpha'].default_value=1.;b.inputs['Metallic'].default_value=0.
            if '光' in m.name:b.inputs['Base Color'].default_value=(.86,.90,.80,1);b.inputs['Emission Strength'].default_value=0.;b.inputs['Roughness'].default_value=.35
            elif '铁' in m.name:b.inputs['Base Color'].default_value=(.045,.075,.060,1);b.inputs['Roughness'].default_value=.42;b.inputs['Metallic'].default_value=.2
            else:b.inputs['Base Color'].default_value=(*lin('b9b2a6'),1)
LP=json.loads(os.environ.get('LAMPS','[[7.62,-3.42,0.22]]'))
for q in LP:lamp(*q)
# ---------- 天、光 ----------
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sx.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');t.links.new(sx.outputs[2],rp.inputs[0]);E=rp.color_ramp.elements
E[0].position=0.;E[0].color=(*lin('cfe6f5'),1);E[1].position=1.;E[1].color=(*lin('1f63c4'),1)
for p,c in((.10,'a8d4f2'),(.28,'62abe8'),(.55,'2f7dd6')):e=rp.color_ramp.elements.new(p);e.color=(*lin(c),1)
lp=t.nodes.new('ShaderNodeLightPath');bg2=t.nodes.new('ShaderNodeBackground');bg2.inputs[0].default_value=(.60,.71,1.,1);bg2.inputs[1].default_value=.86;mx=t.nodes.new('ShaderNodeMixShader');mp=t.nodes.new('ShaderNodeMapping');t.links.new(tc.outputs['Generated'],mp.inputs[0]);mp.inputs[2].default_value=(0,0,.9);mp.inputs[3].default_value=(1.1,4.2,3.2);ns=t.nodes.new('ShaderNodeTexNoise');t.links.new(mp.outputs[0],ns.inputs['Vector']);ns.inputs['Scale'].default_value=1.5;ns.inputs['Detail'].default_value=5.;ns.inputs['Roughness'].default_value=.55;mr=t.nodes.new('ShaderNodeMapRange');t.links.new(ns.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.52;mr.inputs[2].default_value=.80;mr.inputs[4].default_value=.55;mr.interpolation_type='SMOOTHSTEP';mc=t.nodes.new('ShaderNodeMix');mc.data_type='RGBA';t.links.new(mr.outputs[0],mc.inputs[0]);t.links.new(rp.outputs[0],mc.inputs[6]);mc.inputs[7].default_value=(.93,.97,1,1);t.links.new(mc.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.
mxf=t.nodes.new('ShaderNodeMath');mxf.operation='MAXIMUM';t.links.new(lp.outputs['Is Camera Ray'],mxf.inputs[0]);t.links.new(lp.outputs['Is Glossy Ray'],mxf.inputs[1]);t.links.new(mxf.outputs[0],mx.inputs[0]);t.links.new(bg2.outputs[0],mx.inputs[1]);t.links.new(bg.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['World Output'].inputs[0])
SD=V((-.55,-.52,.80)).normalized() # 太阳的方向
s=bpy.data.lights.new('s','SUN');s.energy=4.5;s.color=(1.,.925,.80);s.angle=.010;so=bpy.data.objects.new('s',s);sc.collection.objects.link(so);so.rotation_euler=(-SD).to_track_quat('-Z','Y').to_euler()
cm=bpy.data.materials.new('cloud');cm.use_nodes=True;t=cm.node_tree;t.nodes.clear();g=t.nodes.new('ShaderNodeNewGeometry');dt=t.nodes.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';dt.inputs[1].default_value=tuple(V((-.42,-.30,.86)).normalized());t.links.new(g.outputs['Normal'],dt.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');t.links.new(dt.outputs['Value'],rp.inputs[0]);E=rp.color_ramp.elements;E[0].position=0.;E[0].color=(*lin('bcd3ec'),1);E[1].position=.62;E[1].color=(1,1,1,1);e=E.new(.30);e.color=(*lin('e2edf8'),1)
em=t.nodes.new('ShaderNodeEmission');t.links.new(rp.outputs[0],em.inputs[0]);ou=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(em.outputs[0],ou.inputs[0])
# 相机
base.sc=sc;AT=(11.3,-2.67,-.193+2.7);W0,H0=1920,1200
base.camera(sc,(0,0,1.65),AT,62,int(W0*RES),int(H0*RES))
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
if CROP:
    a=[float(v) for v in CROP.split(',')];r=sc.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a[0],a[2],1-a[3],1-a[1]
sc.render.filepath=OUTF
if os.environ.get('SAVE'):bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'])
for px,py in json.loads(os.environ.get('RAY','[]')):
    bpy.context.view_layer.update();c=sc.camera;f=(H0/2)/math.tan(math.radians(31));d=c.matrix_world.to_3x3()@V((px-W0/2,-(py-H0/2),-f)).normalized();h=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),c.location+d*4.5,d);print('RAY',px,py,h[4].name if h[0] else None,[round(v,2) for v in h[1]])
if os.environ.get('RAY'):
    for o in sc.objects:
        if o.name in('win_stone.067','win_stone.054','win_stone.055'):print('OBJ',o.name,o.matrix_world.translation[:],[tuple(round(v,2) for v in c) for c in (o.bound_box[0],o.bound_box[6])])
if os.environ.get('ANIME'):exec(open('/tmp/w/leaf_an.py').read());an_go(OUTF,ANP,SPP,HK,int(os.environ.get('WD','1200')));sys.exit()
print('三角',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'));bpy.ops.render.render(write_still=True)

exec(open('/tmp/w/fade.py').read())
if not CROP:fade((196,222,244),420,.55)
exec(open('/tmp/w/post.py').read())
