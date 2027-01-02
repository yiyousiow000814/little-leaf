"""公路隧道：洞身、灯、走道、栏杆、凹洞、牌子、洞口、翼墙、盖土。python3 mod.py → ../out/"""
from lay import *
from mk import *
import mk,shapely as sh
import triangle as TR
up=np.array([0,1.,0]);jr=np.random.default_rng(7)
# ---- 色号（整条隧道的颜色只在这里）
C=dict(石=['#c6c0ae','#bdb7a5','#cfc9b8','#b7b1a0','#c9c2ae'],压顶='#d6d0bf',墙板='#e9e0ca',腰线='#6f8f72',墙脚='#a9a08f',拱顶='#d8d2c5',石圈='#e2dccd',柏油='#8b898a',水沟='#b3ab9a',路缘='#cfc3a6',走道='#c8bea9',标线='#f3eee0',铁='#4b5a55',栏杆='#6f8f72',箅子='#77746d',消防='#b9483a',电话='#2f7f76',反光='#f0a93a',灰缝='#a39a8a',草='#83aa58',土='#b5aa92',玻璃='#b9d0cc',白='#ece6d8')
from slim import grp
COL=[];LAMPS=[];NICHE=[];GLOW=[]
NC=max(4,int(round(LEN/52)));CH=lambda s:min(NC-1,max(0,int((s+1e-6)//(LEN/NC))))
def X3(s,x,h):
    c,n,_=at(s);x=np.asarray(x,float);p=c[...,:2]+n*x[...,None];return np.stack([p[...,0]-OX,c[...,2]+np.asarray(h,float)+crossfall(np.asarray(s,float),np.clip(x,-RH,RH)),p[...,1]-OZ],-1)
def frame(s):_,n,t=at(s);return D3(t),D3(n)
def put(ob,mat,V,F,uv,col,nd,smooth=False,N=None):      # nd：大概朝哪边（每个三角形一个方向或一个共同方向）
    V=np.asarray(V,float);F=np.asarray(F,int);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);d=np.asarray(nd,float);d=np.broadcast_to(d,nn.shape);f=(nn*d).sum(1)<0;F=F.copy();F[f]=F[f][:,::-1];add(ob,mat,V,F,uv,col,smooth,N)
def strip(ob,mat,prof,s,col,nd,uv0=0.,smooth=False,hole=None,coll=False,uvx=False,ends=False):
    """沿线扫一条：prof 是 (右边多远, 高)；nd 是断面里朝哪边 (右, 上)；hole(s,h) 为真就留空"""
    prof=np.asarray(prof,float);m=len(prof);n=len(s);V=X3(np.repeat(s,m),np.tile(prof[:,0],n),np.tile(prof[:,1],n));q=uv0+np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]
    if uvx=='h':q=prof[:,1]
    elif uvx:q=prof[:,0]
    U=np.c_[np.repeat(s,m),np.tile(q,n)];c_,nr,_=at(s)
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');i,j=i.ravel(),j.ravel()
    if hole is not None:k=~hole((s[i]+s[i+1])/2,(prof[j,0]+prof[j+1,0])/2,(prof[j,1]+prof[j+1,1])/2);i,j=i[k],j[k]
    a=i*m+j;F=np.r_[np.c_[a,a+m+1,a+1],np.c_[a,a+m,a+m+1]];nd=np.asarray(nd,float)
    if nd.ndim==1:nd=np.tile(nd,(m-1,1))
    j2=np.r_[j,j];i2=np.r_[i,i];D=D3_(nr[i2])*nd[j2,0:1]+up*nd[j2,1:2]
    for k in range(NC):
        b=np.array([CH(v) for v in s[i2]])==k
        if not b.any():continue
        cc=hexs(col) if isinstance(col,str) else col
        if smooth or ends:put(f'{ob}_{k+1}',mat,V,F[b],U,cc,D[b],smooth);continue
        for q in np.unique(j2[b]):          # 每个面自己一个方向，沿线的点共用
            e=prof[q+1]-prof[q];g=np.array([e[1],-e[0]])/max(np.hypot(*e),1e-9);g=g if g@nd[q]>=0 else -g;f=b&(j2==q);put(f'{ob}_{k+1}',mat,V,F[f],U,cc,D[f],N=D3_(np.repeat(nr,m,0))*g[0]+up*g[1])
    if coll:COL.append(V[F].reshape(-1,3))
    return V
def D3_(a):return np.stack([a[:,0],0*a[:,0],a[:,1]],-1)
def slab(ob,mat,a,b,x0,x1,h0,h1,col,bev=.012):          # 顺着弯的一块板：沿线 a 到 b，右边 x0 到 x1，高 h0 到 h1
    z=[];
    for s,x,h in [(a,x0,h0),(b,x0,h0),(b,x1,h0),(a,x1,h0),(a,x0,h1-bev),(b,x0,h1-bev),(b,x1,h1-bev),(a,x1,h1-bev),(a+bev,x0+bev,h1),(b-bev,x0+bev,h1),(b-bev,x1-bev,h1),(a+bev,x1-bev,h1)]:z.append((s,x,h))
    z=np.array(z);V=X3(z[:,0],z[:,1],z[:,2]);ct=V.mean(0);u=jr.uniform(0,7,2);U=z[:,:2]+u;U2=np.c_[z[:,0]+z[:,1],z[:,2]]+u;nm=f'{ob}_{CH(a)+1}'
    F=[(8,9,10),(8,10,11)];put(nm,mat,V,F,U,col,up)
    for i in range(4):
        j=(i+1)%4;e=(V[i]+V[j])/2-ct;e[1]=0;put(nm,mat,V,[(4+i,4+j,8+j),(4+i,8+j,8+i)],U2,np.minimum(np.asarray(col)*1.05,1),e+up*.3);put(nm,mat,V,[(i,j,4+j),(i,4+j,4+i)],U2,col,e)
nm='洞身';ss=np.linspace(0,LEN,int(round(LEN/.5))+1);ds=ss[1]
NS=cfg.Q.get('NS') or [(float(c),1 if i%2==0 else -1) for i,c in enumerate(np.linspace(50,LEN-50,max(1,int(round((LEN-100)/50))+1)) if LEN>110 else [LEN/2])]                       # 凹洞：离东口多远、哪一边
NW,NH,ND=2.0,2.30,.80
# 凹洞挪到两盏灯中间偏一点：靠近这边墙的车开过来，牌子后面 6 米才有下一根灯线，看过去不叠在一起
NS=[(min(max(10*round((c-(4 if e<0 else 6))/10)+(4 if e<0 else 6),14. if e<0 else 16.),LEN-12),e) for c,e in NS]
NS=[(min((c+v for v in(0,10,-10,20,-20) if 13<c+v<LEN-11.9),key=lambda q:max(abs(float(np.interp(q,S_,CURV))),1/38)*100+abs(q-c)*.001),e) for c,e in NS]          # 弯得太急的地方不开凹洞，往旁边挪
NS=[(float(round(s/ds)*ds),e) for s,e in NS];nh=NW/2
ss=np.sort(np.r_[[s for s in ss if all(abs(abs(s-c)-nh)>.1 for c,_ in NS)],[c+e*nh for c,_ in NS for e in(-1,1)]])
inN=lambda s,x,h:np.any([(np.abs(s-c)<nh)&(x*e>0)&(h>HK-.01)&(h<HK+NH) for c,e in NS],0)
TILE0=6.0                                          # 两头各 6 米是洞口的石头，往里是墙板
# ================= 墙
for e in(-1,1):
    for a,b,mat,col in((TH-.03,TILE0,'石砌',C['石'][0]),(TILE0,LEN-TILE0,'墙板',C['墙板']),(LEN-TILE0,LEN-TH+.03,'石砌',C['石'][0])):
        s=ss[(ss>=a-1e-6)&(ss<=b+1e-6)];s=np.unique(np.r_[a,s,b])
        H=[HK+.35,1.0,1.5,2.0,HK+NH,2.70] if mat=='墙板' else [HK-.3,.6,1.2,1.8,HK+NH,HD]
        strip(nm,mat,[(e*W,h) for h in H],s,col,(-e,0),hole=inN,uvx='h',smooth=True)
        if mat=='墙板':
            o=.035;strip(nm,'石',[(e*(W-o),HK-.3),(e*(W-o),HK+.325),(e*(W-o+.015),HK+.35),(e*W,HK+.35)],s,C['墙脚'],[(-e,0),(-e,.5),(0,1)],hole=inN,uvx='h')
            mk.TAG[0]='绿横条'
            o=.045;strip(nm,'漆',[(e*W,2.70),(e*(W-o+.012),2.70),(e*(W-o),2.712),(e*(W-o),HD-.012),(e*(W-o+.012),HD),(e*W,HD)],s,C['腰线'],[(0,-1),(-e,-.5),(-e,0),(-e,.5),(0,1)])
    mk.TAG[0]=''
    t=np.linspace(0,np.pi/2,15);th=W*np.cos(t),SPR+RISE*np.sin(t)
    strip(nm,'拱顶',np.r_[[(e*W,HD),(e*W,3.08)],np.c_[e*th[0],th[1]]],np.unique(np.r_[TH-.03,ss[(ss>TH)&(ss<LEN-TH)],LEN-TH+.03]),C['拱顶'],np.r_[[(-e,0),(-e,0)],np.c_[-e*np.cos((t[1:]+t[:-1])/2)/W,-np.sin((t[1:]+t[:-1])/2)/RISE]],smooth=True,uv0=HD)
# ---- 石圈：每 10 米一道，墙板和石头交界也有
def ring(s,w=.50,o=.07,z0=HD,ob=nm):
    t=np.linspace(0,np.pi,37);f=lambda o:np.r_[[(W-o,z0)],np.c_[(W-o)*np.cos(t),SPR+(RISE-o)*np.sin(t)],[(-W+o,z0)]]
    q=[(s-w/2,-.005),(s-w/2,o-.015),(s-w/2+.015,o),(s+w/2-.015,o),(s+w/2,o-.015),(s+w/2,-.005)];m=len(f(0));V=np.concatenate([X3(np.full(m,min(max(a,0),LEN)),f(b)[:,0],f(b)[:,1]) for a,b in q]);F=[];D=[];T_,_=frame(s);ct=X3(np.array([s]),np.array([0.]),np.array([2.5]))[0]
    for k in range(5):
        for i in range(m-1):
            a=k*m+i;F+=[(a,a+m+1,a+1),(a,a+m,a+m+1)];g=ct-V[a];g/=np.linalg.norm(g);D+=[g+T_*[-3,-1,0,1,3][k]]*2
    U=np.array([(a,b_) for a,_ in q for b_ in np.linspace(0,21,m)]);_c=tone(C['石圈'],.015,jr);F=np.array(F);D=np.array(D);_r=ct-V[:m];_r=_r-np.outer(_r@T_,T_);_r/=np.linalg.norm(_r,axis=1)[:,None]
    for k in range(5):i_=slice(k*(m-1)*2,(k+1)*(m-1)*2);w_=[(-1,0),(-.7,.7),(0,1),(.7,.7),(1,0)][k];put(f'{ob}_{CH(s)+1}','石',V,F[i_],U,_c,D[i_],N=np.tile(T_*w_[0]+_r*w_[1],(6,1)))
RS=[TH+.1,LEN-TH-.1,TILE0]+[float(x) for x in np.arange(15,LEN-12,RIB)]+[LEN-TILE0]
mk.TAG[0]='石圈'
for s in RS:
    big=s in(TILE0,LEN-TILE0,TH+.1,LEN-TH-.1);ring(s,.62 if big else .46,.10 if big else .07,HK if big else HD)
mk.TAG[0]=''
# ================= 地面
xr=np.r_[-5.70,-4.8,-LANE,-2.4,-1.2,0,1.2,2.4,LANE,4.8,5.70] if not NAR else np.linspace(-(RH-.30),RH-.30,9)
se=np.r_[-TH-.02,ss,LEN+TH+.02]
if not NAR:_h=[.35,.62,.95,1.28,1.8,2.32,2.65,2.98,3.3,LANE,4.6,RH-.30];TRK=(.95,2.65)
else:_h=[.3,.6,.9,1.2,1.65,2.1,2.4,2.7,RH-.30] if RH>3.4 else [.3,.5,.8,1.1,1.5,1.9,2.2,2.5,RH-.30];TRK=(_h[2],_h[6])
xr=np.r_[-np.array(_h[::-1]),0,_h];_c=np.array([1-.05*sum(math.exp(-((abs(x)-t)/.27)**2) for t in TRK) for x in xr])
strip(nm,'柏油',[(x,0) for x in xr],se,hexs(C['柏油'])*np.tile(_c,len(se))[:,None],(0,1),uvx=True,smooth=True)
for e in(-1,1):
    strip(nm,'水沟',[(e*(RH-.30),0),(e*(RH-.28),-.012),(e*(RH-.02),-.018),(e*RH,-.012)],se,C['水沟'],(0,1),uvx=True)
    strip('碰撞','x',[(0,0),(e*(RH-.3),0),(e*RH,0),(e*RH,HK),(e*(W+.0),HK),(e*W,4.)],np.unique(np.r_[se[::3],se[-1],[c+k*nh for c,_ in NS for k in(-1,1)]]),'#ffffff',(0,1),coll=True)
OB={k:v for k,v in mk.OB.items() if not k[0].startswith('碰撞')};mk.OB.clear();mk.OB.update(OB)
def run(a,b,l):n=max(1,int(round((b-a)/l)));g=np.linspace(a,b,n+1);return zip(g[:-1],g[1:])
G=.004
for e in(-1,1):
    for a,b in run(-TH,LEN+TH,1.):
        x0,x1=sorted((e*(RH-.0),e*(KB-G)));slab(nm,'石',a+G,b-G,x0,x1,-.25,HK,tone(C['路缘'],.03,jr),.022)
        x0,x1=sorted((e*KB,e*(KM_-G)));slab(nm,'铺石',a+G,b-G,x0,x1,-.2,HK,tone(C['走道'],.025,jr),.008)
        x0,x1=sorted((e*KM_,e*(W-.03)));slab(nm,'铺石',a+G,b-G,x0,x1,-.2,HK,tone(C['走道'],.025,jr),.008)
        m=(a+b)/2;T_,N_=frame(m)
        for q in(-.3,.3):c_=X3(np.array([m+q]),np.array([e*(KM_+W)/2]),np.array([HK+.0005]))[0];grp('手孔',c_,T_,up,N_);bx(f'{nm}_{CH(m)+1}','铁',c_,T_,up,(.055,.0015,.013),hexs(C['箅子']),0);grp()       # 盖板的提手孔
    grp()
    strip(nm,'铺石',[(e*KB,HK-.03),(e*W,HK-.03)],se,C['灰缝'],(0,1))
    strip(nm,'石',[(e*(RH-.5),-.262),(e*(W+.02),-.262)],se,C['灰缝'],(0,1))          # 最底下一层，缝里看不穿
    for s in np.arange(5,LEN-2,10):        # 排水箅子
        T_,N_=frame(s);c=X3(np.array([s]),np.array([e*(RH-.15)]),np.array([-.012]))[0];ob=f'{nm}_{CH(s)+1}';grp('箅子',c,T_,up,N_)
        bx(ob,'铁',c-up*.006,T_,up,(.26,.008,.125),hexs('#45423e'),.002)
        for q in np.linspace(-.22,.22,9):bx(ob,'铁',c+T_*q+up*.004,T_,up,(.014,.008,.118),hexs(C['箅子']),.003)
        for q in(-.118,.118):bx(ob,'铁',c+N_*q+up*.004,T_,up,(.26,.008,.010),hexs(C['箅子']),.003)
        grp()
# ---- 标线：中间实线，两边边线。比路面高 4 毫米
for x,w in(((0,.15),) if not NAR else ())+((-LANE,.15 if not NAR else .12),(LANE,.15 if not NAR else .12)):strip(nm,'标线',[(x-w/2,.004),(x+w/2,.004)],ss,C['标线'],(0,1),uvx=True)
for s in range(3,int(LEN),10):             # 反光小灯：路缘石顶上，顺着弯
    for e in(-1,1):
        T_,N_=frame(s);c=X3(np.array([float(s)]),np.array([e*(RH+.09)]),np.array([HK]))[0];ob=f'{nm}_{CH(s)+1}';grp('路缘灯',c,T_,up,N_);bx(ob,'铁',c+up*.014,T_,up,(.055,.016,.045),hexs(C['铁']),.008)
        for q in(-1,1):bx(ob,'反光',c+up*.016+T_*q*.054,T_,up,(.004,.010,.034),hexs(C['反光']),.002)
grp();mk.TAG[0]='栏杆'
# ---- 栏杆：走道靠路的一边。凹洞前面留口。乡道的走道窄，不装
for e in(-1,1) if not NAR else ():
    cut=[(c-1.3,c+1.3) for c,k in NS if k==e];seg=[];a=1.2
    for p,q in cut+[(LEN-1.2,None)]:seg.append((a,p));a=q
    for a,b in seg:
        n=max(1,int(round((b-a)/2.5)));g=np.linspace(a,b,n+1);ob=lambda s:f'栏杆_{CH(s)+1}'
        for s in g:
            T_,N_=frame(s);c=X3(np.array([s]),np.array([e*RL_]),np.array([HK]))[0];grp('栏杆柱',c,T_,up,N_)
            bx(ob(s),'漆',c+up*.008,T_,up,(.07,.008,.07),hexs(C['栏杆'])*.93,.004);bx(ob(s),'漆',c+up*.50,T_,up,(.022,.49,.030),hexs(C['栏杆']),.006)
        grp()
        for h,r in((1.0,.032),(.66,.018),(.34,.018)):
            for k in range(NC):
                t=np.unique(np.r_[a,np.arange(np.ceil(a/1.25)*1.25,b,1.25),b]);z=[v for v in t if CH(v)==k]
                if not z:continue
                hi=[v for v in t if v>z[-1]][:1];z=np.array(z+hi)
                if len(z)>1:P=X3(z,np.full(len(z),e*RL_),np.full(len(z),HK+h));tube(f'栏杆_{k+1}','漆',P,r,hexs(C['栏杆']),10 if h>.9 else 8)
            
        for s in(a,b):pass
mk.TAG[0]='灯'
# ================= 灯：两边对着，每 10 米一对；洞口头 30 米加密到 5 米
LX,LH=W-.88,0;LH=SPR+RISE*math.sqrt(1-(LX/W)**2)-.17
LS_=sorted(set([float(x) for x in np.arange(10,LEN-8,LAMP)]+[x for x in(3.4,LEN-3.4)]))
def lamp(s,e,ob):
    T_,N_=frame(s);c=X3(np.array([s]),np.array([e*LX]),np.array([LH]))[0];o=-N_*e;ax=(o*.50-up*.866);ax/=np.linalg.norm(ax);sd=np.cross(T_,ax)          # ax：灯朝哪里
    grp('灯',c,np.cross(up,o),up,o);hc=hexs(C['铁']);bx(ob,'漆',c-ax*.045,T_,ax,(.64,.055,.15),hc,.022);bx(ob,'漆',c-ax*.105,T_,ax,(.52,.02,.10),hc*.9,.01)
    bx(ob,'漆',c+ax*.018,T_,ax,(.655,.014,.165),hc*1.12,.008);bx(ob,'灯罩',c+ax*.040,T_,ax,(.60,.026,.118),hexs('#ffe9c4'),.022)
    for q in(-.42,.42):                     # 两个脚，装到拱顶上
        a=c+T_*q-ax*.10;x=e*(LX+.10);b=X3(np.array([s+q]),np.array([x]),np.array([SPR+RISE*math.sqrt(1-(x/W)**2)]))[0];bar(ob,'漆',a,b+(b-a)*.1,.05,.022,hc*.95,.004,up=T_)
    grp();LAMPS.append(dict(离东口=round(s,2),哪边='右' if e>0 else '左',位置=[round(float(v),3) for v in c+ax*.07+np.array([OX,0,OZ])],朝=[round(float(v),3) for v in ax],沿线=[round(float(v),3) for v in T_]))
for s in LS_:
    for e in(-1,1):lamp(s,e,f'灯_{CH(s)+1}')
# 线槽：灯的电从这里来，两边各一条
for e in(-1,1):
    grp();x,h=e*(W-.07),3.16;mk.TAG[0]='长杆'
    strip('灯','漆',[(e*W,h-.045),(e*(W-.13),h-.045),(e*(W-.14),h-.035),(e*(W-.14),h+.035),(e*(W-.13),h+.045),(e*W,h+.045)],ss[(ss>=TILE0-.01)&(ss<=LEN-TILE0+.01)],C['铁'],[(0,-1),(-e,-1),(-e,0),(-e,1),(0,1)])
    mk.TAG[0]='灯线'
    for s in LS_:
        if TILE0+1<s<LEN-TILE0-1:
            a=np.linspace(math.acos((W-.02)/W),math.acos((LX+.16)/W),9);P=X3(np.full(9,s),e*(W*np.cos(a)-.02),SPR+RISE*np.sin(a)-.02);_T,_N=frame(s);grp('灯线',P[0],np.cross(up,-_N*e),up,-_N*e);tube(f'灯_{CH(s)+1}','漆',np.r_[X3(np.array([s]),np.array([e*(W-.03)]),np.array([h+.03])),P],.014,hexs('#bdb5a6'),6)          # 灯线漆成跟洞顶差不多的颜色，不抢眼
grp();mk.TAG[0]='凹洞'
# ================= 凹洞：消防箱 + 电话
EXS=cfg.Q.get('EX') or [round(float(c)) for c in np.linspace(25,LEN-25,int(round((LEN-50)/50))+1)];EXS=[next((s+v for v in(0,2,-2,3,-3,4,-4) if all(abs(s+v-c)>2.05 for c,_ in NS)),s) for s in EXS];NR=4+len(EXS)+(len(EXS)+3)//4
def sgn(ob,c,u,v,w,h,cell):          # 牌子的面：cell=(列,行,宽几格,高几格)，贴图 8×8 格
    n=np.cross(u,v);V=[c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2];x,y,a,b=cell;U=np.array([(x,y+b),(x+a,y+b),(x+a,y),(x,y)])/[8.,NR];put(ob,'牌',V,[(0,1,2),(0,2,3)],U,(1,1,1),n)
for c,e in NS:
    ob=f'凹洞_{CH(c)+1}';T_,N_=frame(c);o=-N_*e;O=X3(np.array([c]),np.array([e*W]),np.array([HK]))[0];u=np.cross(up,o);P=lambda a,h,d:O+u*a+up*h+o*d           # a：面对凹洞往右；d：朝路
    a,b=c-nh,c+nh;V=lambda s,d,h:X3(np.array([s]),np.array([e*(W+d)]),np.array([HK+h]))[0]
    for m_ in range(4):
        a_,b_=a+m_*.5,a+m_*.5+.5
        for h0,h1 in((0,.6),(.6,1.2),(1.2,1.8),(1.8,NH)):Q=[V(a_,ND,h0),V(b_,ND,h0),V(b_,ND,h1),V(a_,ND,h1)];put(ob,'墙板',Q,[(0,1,2),(0,2,3)],np.array([(a_,h0),(b_,h0),(b_,h1),(a_,h1)]),hexs(C['墙板']),o)
        for d0,d1 in((-.03,.4),(.4,ND)):Q=[V(a_,d0,NH),V(b_,d0,NH),V(b_,d1,NH),V(a_,d1,NH)];put(ob,'拱顶',Q,[(0,1,2),(0,2,3)],np.array([(a_,d0),(b_,d0),(b_,d1),(a_,d1)]),hexs(C['拱顶']),-up);Q=[V(a_,d0,0),V(b_,d0,0),V(b_,d1,0),V(a_,d1,0)];put(ob,'铺石',Q,[(0,1,2),(0,2,3)],np.array([(a_,d0),(b_,d0),(b_,d1),(a_,d1)]),hexs(C['走道']),up);COL.append(np.array(Q)[[0,1,2,0,2,3]])
    Q=[V(a-.12,-.12,-.014),V(b+.12,-.12,-.014),V(b+.12,ND,-.014),V(a-.12,ND,-.014)];put(ob,'铺石',Q,[(0,1,2),(0,2,3)],np.array([(0,0),(2.24,0),(2.24,.92),(0,.92)]),hexs(C['走道']),up)            # 垫在地面下面，接口不露光
    for s_,g in((a,1),(b,-1)):
        for h0,h1 in((0,.6),(.6,1.2),(1.2,1.8),(1.8,NH)):Q=[V(s_,-.03,h0),V(s_,ND,h0),V(s_,ND,h1),V(s_,-.03,h1)];put(ob,'墙板',Q,[(0,1,2),(0,2,3)],np.array([(0,h0),(ND,h0),(ND,h1),(0,h1)]),hexs(C['墙板']),T_*g)
    grp('凹洞',O,u,up,o)
    # 石框
    fc=hexs(C['石圈'])
    _z=(at(c+.5)[0][2]-at(c-.5)[0][2])*(1 if u@T_>0 else -1)
    for q in(-1,1):bx(ob,'石',P(q*(nh+.02),NH/2-.03+_z*q*nh,.005),u,up,(.13,NH/2+.11,.075),tone(fc,.01,jr),.016)
    _q=.11 if abs(_z)<.11 else .06;bx(ob,'石',P(0,NH+_q-.01,.010),u+up*_z,up,(nh+.19,_q,.085),tone(fc,.01,jr),.018)
    # 消防箱（左）：红铁箱，玻璃门，里面两个灭火器
    R=hexs(C['消防']);x=-.46;bx(ob,'漆',P(x,.10,-ND+.19),u,up,(.43,.05,.16),hexs(C['箅子']),.01)
    bx(ob,'漆',P(x,.83,-ND+.03),u,up,(.45,.68,.03),R*.8,.008)
    for q in(-1,1):bx(ob,'漆',P(x+q*.435,.83,-ND+.19),u,up,(.02,.68,.18),R,.008);bx(ob,'漆',P(x,.83+q*.66,-ND+.19),u,up,(.45,.02,.18),R,.008)
    for q in(-1,1):
        bx(ob,'漆',P(x+q*.205,.83,-ND+.375),u,up,(.215,.655,.012),R,.006) if 0 else None
        for a2,b2,w2,h2 in((q*.205,1.13+.28,.205,.045),(q*.205,.83-.62,.205,.045),(q*.02,.83,.022,.655),(q*.39,.83,.022,.655),(q*.205,.64,.205,.03)):bx(ob,'漆',P(x+a2,b2 if b2!=1.13+.28 else 1.445,-ND+.375),u,up,(w2,h2,.014),R*1.04,.006)
        bx(ob,'漆',P(x+q*.055,.80,-ND+.40),u,up,(.012,.07,.014),hexs(C['白']),.005)
        y=P(x+q*.20,.19,-ND+.20);tube(ob,'漆',[y,y+up*.02,y+up*.40,y+up*.46,y+up*.50],[.075,.082,.082,.05,.03],R*1.08,14);bx(ob,'漆',y+up*.53,u,up,(.05,.022,.016),hexs('#3a3836'),.006);tube(ob,'漆',[y+up*.50+u*.02,y+up*.49+u*.09,y+up*.36+u*.105,y+up*.14+u*.10],.011,hexs('#3a3836'),6)
        bx(ob,'漆',y+up*.25+o*.082,u,up,(.045,.06,.004),hexs(C['白']),.002)
        V4=[P(x+q*.205+dx,hh_,-ND+.372) for dx,hh_ in((-.17,.25),(.17,.25),(.17,1.41),(-.17,1.41))];put(ob,'玻璃',V4,[(0,1,2),(0,2,3)],np.array([(0,1),(1,1),(1,0),(0,0)]),hexs(C['玻璃']),o)
    bx(ob,'漆',P(x,1.02,-ND+.19),u,up,(.41,.012,.15),R*.8,.004);tube(ob,'漆',[P(x,1.24,-ND+.10),P(x,1.24,-ND+.28)],[.15,.15],hexs(C['白']),20);tube(ob,'漆',[P(x,1.24,-ND+.281),P(x,1.24,-ND+.30)],[.055,.05],R,14)      # 卷着的水带
    # 电话箱（右）
    g=hexs(C['电话']);x=.50;bx(ob,'漆',P(x,1.28,-ND+.11),u,up,(.26,.36,.11),g,.03);bx(ob,'漆',P(x,1.28,-ND+.222),u,up,(.20,.30,.008),g*.82,.006);bx(ob,'漆',P(x,1.68,-ND+.15),u,up,(.30,.03,.16),g*1.1,.012)
    bx(ob,'漆',P(x-.09,1.28,-ND+.262),u,up,(.030,.13,.022),hexs('#2f3433'),.012)
    for q in(-1,1):bx(ob,'漆',P(x-.09,1.28+q*.115,-ND+.262),u,up,(.040,.034,.034),hexs('#2f3433'),.014)
    bx(ob,'漆',P(x+.085,1.36,-ND+.236),u,up,(.065,.035,.008),hexs(C['白']),.004);tube(ob,'漆',[P(x+.085,1.22,-ND+.228),P(x+.085,1.22,-ND+.25)],[.045,.04],hexs(C['消防']),16)
    tube(ob,'漆',[P(x-.09,1.14,-ND+.262),P(x-.08,1.02,-ND+.27),P(x-.02,.98,-ND+.26),P(x+.03,1.05,-ND+.235)],.008,hexs('#2f3433'),6)
    # 凹洞里的小灯
    bx(ob,'漆',P(0,NH-.03,-.45),u,up,(.42,.03,.06),hexs(C['铁']),.01);bx(ob,'灯罩',P(0,NH-.07,-.45),u,up,(.39,.014,.042),hexs('#ffe9c4'),.01);NICHE.append((c,e,P(0,NH-.09,-.45)))
    # 电话和灭火器的牌：凹洞旁边，绿横条下面那段直墙上，短支架伸出来，两面都看得到。牌是正的：竖直，上下边水平
    grp();mk.TAG[0]='电话牌';_d=1 if u@T_>0 else -1;k=max((1.55,-1.55),key=lambda v:min(abs(c+v*_d-l) for l in LS_)*.1+min(1.,min(abs(c+v*_d-r) for r in RS)));sk=c+k*_d/max(.6,float(np.linalg.norm(X3(np.array([c+.5]),np.array([e*W]),np.array([0.]))-X3(np.array([c-.5]),np.array([e*W]),np.array([0.])))));_,N2=frame(sk);o2=-N2*e;B_=X3(np.array([sk]),np.array([e*W]),np.array([2.46]))[0];t2=np.cross(up,o2);dk=hexs(C['铁']);grp('电话牌',B_,t2,up,o2)
    bx(ob,'漆',B_+o2*.008,t2,up,(.05,.15,.012),dk,.004)
    for q in(-.10,.10):bar(ob,'漆',B_+o2*.01+up*q,B_+o2*.12+up*q,.022,.022,dk,.003)
    bx(ob,'漆',B_+o2*.425,o2,up,(.315,.180,.016),dk,.005)
    for q in(-1,1):sgn(ob,B_+o2*.425+t2*q*.0175,np.cross(up,t2*q),up,.60,.33,(0,2,2,1.1))
    grp();mk.TAG[0]='凹洞'
mk.TAG[0]='逃生牌'
# ================= 逃生方向牌：每 50 米，凹洞的中间
SG=[]
from PIL import Image,ImageDraw,ImageFont
def atlas():
    K=256;im=Image.new('RGB',(8*K,NR*K),'#2f8a5f');d=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',92);w='#f4f1e6';g='#2f8a5f'
    def man(cx,cy,k,c,f=1):          # 跑的人
        L=lambda p,wd:(d.line([(cx+f*x*k,cy+y*k) for x,y in p],fill=c,width=int(wd*k),joint='curve'),[d.ellipse((cx+f*x*k-wd*k/2,cy+y*k-wd*k/2,cx+f*x*k+wd*k/2,cy+y*k+wd*k/2),fill=c) for x,y in p])
        d.ellipse((cx+f*10*k-13*k,cy-62*k,cx+f*10*k+13*k,cy-36*k),fill=c);L([(2,-24),(-8,14)],24);L([(4,-26),(28,-10),(44,-20)],10);L([(-2,-24),(-28,-16),(-34,6)],10);L([(-6,14),(20,26),(14,58)],13);L([(-8,14),(-20,40),(-48,44)],13)
    def arr(x0,x1,y,c,t=16):d.line((x0,y,x1,y),fill=c,width=t);s=1 if x1>x0 else -1;d.polygon([(x1+s*26,y),(x1-s*16,y-34),(x1-s*16,y+34)],fill=c)
    return im,d,ft,K,w,g,man,arr
row=0;cells=[]
im,dr,ft,K,wh,gr,man,arr=atlas()
for i,s in enumerate(EXS):
    for e in(-1,1):
        x0=(row%2)*4*K;y0=(4+row//2)*K;cells.append((s,e,((row%2)*4,4+row//2,4,1)));l,r_=int(round(s)),int(round(LEN-s));L,Rr=(l,r_) if e<0 else (r_,l)
        # 站在路上面对左墙（e=-1）：左手边是往西口？——沿线往右手走是 s 变大还是变小，由 frame 决定，下面按方向放数字
        T_,N_=frame(s);u=np.cross(up,-N_*e);right_is_plus=(u@T_)>0;Rr=r_ if right_is_plus else l;L=l if right_is_plus else r_
        dr.rectangle((x0,y0,x0+4*K-1,y0+K-1),fill=wh);dr.rectangle((x0+14,y0+14,x0+4*K-15,y0+K-15),fill=gr);cx=x0+2*K;dr.rectangle((cx-92,y0+14,cx+92,y0+K-15),fill=wh);man(cx,y0+K//2+2,1.42,gr,1 if Rr<L else -1)
        arr(x0+150,x0+72,y0+K//2-52,wh);arr(x0+4*K-150,x0+4*K-72,y0+K//2-52,wh);dr.text((x0+225,y0+172),f'{L} m',font=ft,fill=wh,anchor='mm');dr.text((x0+4*K-225,y0+172),f'{Rr} m',font=ft,fill=wh,anchor='mm');row+=1
        O=X3(np.array([float(s)]),np.array([e*W]),np.array([1.62]))[0];o=-N_*e;ob=f'牌子_{CH(s)+1}';grp('逃生牌',O,u,up,o);bx(ob,'漆',O+o*.018,u,up,(.63,.17,.018),hexs(C['白']),.008);sgn(ob,O+o*.0375,u,up,1.22,.305,cells[-1][2]);SG.append(dict(离东口=s,哪边='右' if e>0 else '左',往左=L,往右=Rr))
grp()
# 凹洞牌：电话 + 灭火器
dr.rectangle((0,2*K,2*K-1,int(3.1*K)),fill=wh);dr.rectangle((10,2*K+10,K-4,int(3.1*K)-10),fill=C['电话']);dr.rectangle((K+4,2*K+10,2*K-11,int(3.1*K)-10),fill=C['消防'])
cx,cy=K//2+2,int(2.55*K);dr.arc((cx-72,cy-66,cx+72,cy+50),200,340,fill=wh,width=30)
for q in(-1,1):dr.rounded_rectangle((cx+q*58-24,cy-40,cx+q*58+24,cy+2),8,fill=wh)
dr.rounded_rectangle((cx-52,cy+2,cx+52,cy+72),14,fill=wh);dr.ellipse((cx-22,cy+16,cx+22,cy+60),fill=C['电话'])
cx=K+K//2;dr.rounded_rectangle((cx-34,cy-34,cx+34,cy+84),14,fill=wh);dr.rectangle((cx-12,cy-62,cx+12,cy-30),fill=wh);dr.line((cx-46,cy-66,cx+30,cy-66),fill=wh,width=14);dr.line((cx+20,cy-56,cx+62,cy-30,cx+62,cy+30),fill=wh,width=12,joint='curve')
# 弯道导向牌：绿底白箭头，朝右一格、朝左一格
for i,f in((0,1),(1,-1)):
    x0=(4+2*i)*K;dr.rectangle((x0,2*K,x0+2*K-1,4*K-1),fill=wh);dr.rectangle((x0+20,2*K+20,x0+2*K-21,4*K-21),fill='#4f8a68');c0=x0+K
    for q in(-1,1):c=c0+f*q*92;dr.polygon([(c-f*78,2*K+96),(c-f*6,2*K+96),(c+f*78,3*K),(c-f*6,4*K-96),(c-f*78,4*K-96),(c+f*6,3*K)],fill=wh)
BEND=[];mk.TAG[0]='导向牌'
for s in np.arange(13,LEN-10,5.):
    k=float(np.interp(s,S_,CURV))
    if abs(k)<1/85 or any(abs(s-c)<1.9 for c,_ in NS) or any(abs(s-a)<1.3 for a,_,_ in cells):continue
    e=-1 if k>0 else 1;T_,N_=frame(s);o=-N_*e;u=np.cross(up,o);O=X3(np.array([s]),np.array([e*W]),np.array([1.72]))[0];ob=f'牌子_{CH(s)+1}'
    grp('导向牌',O,u,up,o);bx(ob,'漆',O+o*.016,u,up,(.33,.33,.016),hexs(C['白']),.008)
    # 靠左走：外墙在左边的时候，开车的人顺着 s 正方向看到它；外墙在右边，是反方向来的车
    go=T_ if e<0 else -T_;sgn(ob,O+o*.0335,u,up,.63,.63,(4,2,2,2) if u@go>0 else (6,2,2,2));BEND.append(round(float(s),1))
grp()
exec(open('/home/user/tn/mk/equip.py').read())
mk.TAG[0]=''
exec(open('/home/user/tn/mk/road.py').read())
exec(open('/home/user/tn/mk/hit.py').read())
im.save(OUT+'牌子.png')
exec(open('/home/user/tn/mk/mod2.py').read())
