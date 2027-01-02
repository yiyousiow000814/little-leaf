"""高速标准图：三张图纸。尺寸从 mk/lay.py 读，改了那边这里跟着变"""
import sys,os,math;sys.path.insert(0,'工作目录/高速/mk');os.environ.setdefault('TUN','高速_6330')
from lay import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,matplotlib.patheffects as pe
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon as MP,Rectangle as R,Circle
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc');plt.rcParams['font.family']=['WenQuanYi Zen Hei'];plt.rcParams['axes.unicode_minus']=False
INK='#3a3a36';PAPER='#fbf8ef';ASP='#8f9096';GRS='#a9c77c';ST='#d8cfb8';WH='#fffdf2';GR='#6d9a50';MT='#aeb5b2';BLU='#2f77a6';OUT_=sys.argv[1]
def fig(w,h,t,sub):
    f=plt.figure(figsize=(w,h),facecolor=PAPER);f.text(.03,1-.42/h,t,fontsize=21,color=INK,va='center',weight='bold');f.text(.03,1-.85/h,sub,fontsize=11.5,color='#6d6a60',va='center');return f
def axm(f,r,x,y):a=f.add_axes(r);a.set_xlim(*x);a.set_ylim(*y);a.set_aspect('equal');a.axis('off');return a
def dim(a,x0,x1,y,t,fs=10,dy=.28,ext=None):
    a.annotate('',(x0,y),(x1,y),arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=INK,shrinkA=0,shrinkB=0,mutation_scale=7))
    for x in(x0,x1):a.plot([x,x],[y-.18,y+.18] if ext is None else [ext,y+.18],color=INK,lw=.5,alpha=.6)
    a.text((x0+x1)/2,y+dy,t,ha='center',va='bottom',fontsize=fs,color=INK)
def vdim(a,x,y0,y1,t,fs=10,dx=.25,ha='left'):
    a.annotate('',(x,y0),(x,y1),arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=INK,shrinkA=0,shrinkB=0,mutation_scale=7));a.text(x+dx,(y0+y1)/2,t,ha=ha,va='center',fontsize=fs,color=INK)
def note(a,x,y,tx,ty,t,fs=10.5,ha='left'):a.annotate(t,(x,y),(tx,ty),fontsize=fs,color=INK,ha=ha,va='center',arrowprops=dict(arrowstyle='-',lw=.7,color='#8a8678',shrinkA=2,shrinkB=0))
P_=lambda a,p,c,**k:a.add_patch(MP(p,closed=True,fc=c,ec=k.pop('ec',INK),lw=k.pop('lw',.7),**k))
def lamp(a,e,y0=0.):
    u=13.40*e;P_(a,[(u-.09,y0),(u+.09,y0),(u+.05,10.25),(u-.05,10.25)],WH)
    for b in((1.25,2.05),(8.55,9.35)):P_(a,[(u-.1,b[0]),(u+.1,b[0]),(u+.1,b[1]),(u-.1,b[1])],BLU,lw=.3)
    t=np.linspace(0,1,20);A,B,C_,D=(0,9.63),(.55,10.63),(1.35,10.92),(2.37,10.95);z=[((1-v)**3*A[0]+3*(1-v)**2*v*B[0]+3*(1-v)*v*v*C_[0]+v**3*D[0],(1-v)**3*A[1]+3*(1-v)**2*v*B[1]+3*(1-v)*v*v*C_[1]+v**3*D[1]) for v in t];a.plot([u-e*p for p,_ in z],[q for _,q in z],color=INK,lw=2.2);P_(a,[(u-e*2.29,10.88),(u-e*3.19,10.88),(u-e*3.1,11.0),(u-e*2.4,11.02)],BLU,lw=.4)
    P_(a,[(u-e*2.75,10.86),(u-e*(2.75+4.),0.02),(u-e*(2.75-2.4),0.02)],'#ffe9a8',lw=0,alpha=.28)
def road(a,x0=-13.2,x1=13.2,base=True):
    if base:P_(a,[(x0,0),(x1,0),(x1,-.55),(x0,-.55)],'#c9c1ab',lw=.5);
    P_(a,[(x0,0),(x1,0),(x1,-.18),(x0,-.18)],ASP)
    P_(a,[(-1.5,.18),(-1.5,-.1),(1.5,-.1),(1.5,.18)],ST);P_(a,[(-1.1,.15),(-1.15,.6),(-.9,.88),(0,.95),(.9,.88),(1.15,.6),(1.1,.15)],GR)
    for u in LN_:
        for e in(-1,1):a.plot([e*u-.13,e*u+.13],[.05,.05],color=WH,lw=4,solid_capstyle='butt',path_effects=[pe.Stroke(linewidth=5.2,foreground=INK),pe.Normal()])
def beam(a,e):P_(a,[(e*13.05,-.4),(e*13.12,-.4),(e*13.12,.84),(e*13.05,.84)],MT,lw=.5);P_(a,[(e*12.90,.47),(e*13.0,.47),(e*13.0,.77),(e*12.90,.77)],'#d5dad7',lw=.6)
def brail(a,e):P_(a,[(e*12.62,0),(e*12.66,.41),(e*13.12,.41),(e*13.14,0)],ST,lw=.6);a.add_patch(Circle((e*12.9,1.0),.06,fc=WH,ec=INK,lw=.6));a.add_patch(Circle((e*12.9,.70),.035,fc=WH,ec=INK,lw=.5));a.plot([e*12.9]*2,[.41,1.],color=INK,lw=1.3)
def car(a,x,y=0,c='#d9896a'):P_(a,[(x-.85,.28),(x+.85,.28),(x+.85,.85),(x+.62,1.42),(x-.62,1.42),(x-.85,.85)],c,lw=.6);[P_(a,[(x+q-.12,0),(x+q+.12,0),(x+q+.12,.34),(x+q-.12,.34)],'#44444a',lw=0) for q in(-.66,.66)]
# ============ 1 断面
f=fig(18,19.2,'叶脉高速标准图 1：断面','单位：米。白色小块是标线。靠左走，左边两条道往前、右边两条道往回。横的尺寸都从中线量起')
a=axm(f,[.02,.605,.96,.335],(-33,33),(-3.4,15.6));a.text(-32.6,15.0,'A  贴地的路：左边是挖开的山坡（路堑），右边是垫高的路堤',fontsize=14,color=INK,weight='bold')
x=np.r_[np.arange(15.20,33,.05)];y=cutf(x);P_(a,np.r_[np.c_[-x,y],[(-33,-3.2),(-13.2,-3.2),(-13.2,-.1),(-13.62,-.1),(-13.62,-.45),(-14.7,-.45),(-14.7,-.1),(-15.2,-.1)]],GRS)
P_(a,[(13.2,-.1),(13.62,-.1),(13.62,-.45),(14.7,-.45),(14.7,-.1),(19.5,-3.1),(33,-3.1),(33,-3.25),(13.2,-3.25)],GRS);road(a)
for e in(-1,1):P_(a,[(e*13.2,-.45),(e*13.2,-.03),(e*14.86,-.03),(e*14.86,-.45)],'#d9d5c8',lw=.6);P_(a,[(e*13.62,-.5),(e*13.62,-.05),(e*13.76,-.05),(e*13.82,-.40),(e*14.5,-.40),(e*14.56,-.05),(e*14.72,-.05),(e*14.72,-.5)],ST);beam(a,e);lamp(a,e)
P_(a,[(-WLA,-.5),(-WLB,-.5),(-WLB,1.37),(-WLA,1.37)],ST);P_(a,[(-WLA+.06,1.37),(-WLB-.06,1.37),(-WLB-.06,1.5),(-WLA+.06,1.5)],'#e6dfca');P_(a,[(-WLB,-.4),(-WLB-.45,-.4),(-WLB-.45,1.1),(-WLB,1.1)],'#cfcfc6',hatch='ooo',lw=.3)
for q,r in((15.9,.34),(16.4,.26),(20.5,.55),(22.8,.42),(28.5,.6),(31,.45)):a.add_patch(Circle((-q,float(cutf(np.array([q]))[0])+r*.55),r,fc=GR,ec=INK,lw=.5))
car(a,-8.65);car(a,-4.45,c='#7fa7c4');car(a,8.65,c='#e0c36a')
dim(a,-1.5,1.5,-1.5,'绿篱 3.0',ext=-.2);dim(a,2.3,6.6,-1.5,'车道 4.3',ext=-.2);dim(a,6.6,10.7,-1.5,'车道 4.1',ext=-.2);dim(a,10.7,12.9,-1.5,'路肩 2.2',ext=-.2);dim(a,0,13.2,-2.75,'半边 13.2（整条路宽 26.4）',ext=-.2);dim(a,-14.72,-13.62,-1.35,'沟 1.1',9.5,ext=-.5);dim(a,-16.75,-15.36,2.9,'花台 1.4',9.5,ext=1.5)
vdim(a,-14.2,0,1.5,'石墙\n1.5',9.5,dx=.16);vdim(a,11.2,0,10.9,'灯 10.9',10,dx=-.25,ha='right');a.plot([11.0,13.0],[10.9,10.9],color=INK,lw=.5)
a.text(-20.2,5.6,'坡 1 比 1.25，长得住草\n太陡的山：1 比 0.6，\n加水泥格子',fontsize=10.5,color=INK,ha='left',va='bottom');dim(a,-26.9,-24.7,11.6,'平台 2.2，每高 8 米一级',10,ext=8.0);P_(a,[(-25.1,7.95),(-25.3,7.9),(-25.8,7.9),(-26.0,7.95),(-26.0,7.6),(-25.1,7.6)],ST)
note(a,-25.5,7.75,-31.8,5.6,'平台里边一条浅沟，\n水走急流槽下来');note(a,-15.6,.3,-26.8,-1.9,'墙后 45 厘米碎石，水从泄水孔（每 2.5 米）进沟');note(a,13.0,.62,17.5,3.2,'波形护栏 0.78 高，柱子每 4 米，反光片每 8 米');note(a,0,.95,1.5,4.2,'绿篱 0.95 高，挡住对面的车灯；\n里面藏一道双面钢护栏，车冲不过去',ha='left');note(a,18.0,-2.15,21,-.9,'路堤坡 1 比 1.6，种草');note(a,14.8,-.05,17.5,1.5,'护栏脚到沟边全是水泥，不长草')
b=axm(f,[.02,.345,.60,.25],(-19,20),(-11.4,13));b.text(-18.7,12.2,'B  桥上',fontsize=14,color=INK,weight='bold');dp=1.8
P_(b,[(-13.2,0),(13.2,0),(13.2,-.39),(8.8,-.52),(7.9,-dp),(-7.9,-dp),(-8.8,-.52),(-13.2,-.39)],ST);road(b,-13.15,13.15,False)
for e in(-1,1):
    brail(b,e);lamp(b,e,.02);P_(b,[(e*13.06,.02),(e*13.66,.02),(e*13.66,-.36),(e*13.5,-.55),(e*13.1,-.55)],ST);P_(b,[(e*5.1,-dp-1.3),(e*6.9,-dp-1.3),(e*6.9,-10.6),(e*5.1,-10.6)],ST);P_(b,[(e*4.6,-10.6),(e*7.4,-10.6),(e*7.4,-11.2),(e*4.6,-11.2)],'#c9c1ab')
P_(b,[(-7.3,-dp-.02),(7.3,-dp-.02),(7.0,-dp-1.3),(-7.0,-dp-1.3)],ST);dim(b,-6,6,-7.6,'柱子中到中 12，直径 1.8');dim(b,-13.2,13.2,4.1,'桥面 26.4',ext=.6);vdim(b,8.6,-dp,0,'梁厚照高速桥.json',9.5);note(b,-12.9,1.0,-11.2,6.6,'白栏杆 1.05 高，石台 0.41：\n坐在车里看得到外面的海和山');note(b,13.5,-.2,14.3,-3.2,'路灯站在桥边的托座上')
c=axm(f,[.635,.345,.35,.25],(11.6,18.2),(-1.25,3.9));c.text(11.7,3.62,'C  墙、沟、护栏放大',fontsize=14,color=INK,weight='bold')
x=np.arange(15.20,18.2,.02);P_(c,np.r_[np.c_[x,cutf(x)],[(18.2,-1.2),(11.6,-1.2),(11.6,-.55),(13.2,-.55),(13.2,-.1),(13.62,-.1),(13.62,-.5),(14.72,-.5),(14.72,-.1),(15.2,-.1)]],GRS);P_(c,[(11.6,0),(13.2,0),(13.2,-.18),(11.6,-.18)],ASP);P_(c,[(11.6,-.18),(13.2,-.18),(13.2,-.55),(11.6,-.55)],'#c9c1ab');P_(c,[(13.2,-.55),(13.2,-.03),(WLA,-.03),(WLA,-.55)],'#d9d5c8');P_(c,[(13.62,-.5),(13.62,-.05),(13.76,-.05),(13.82,-.40),(14.5,-.40),(14.56,-.05),(14.72,-.05),(14.72,-.5)],ST);beam(c,1)
yy=np.linspace(-.5,1.37,8)
for i in range(7):P_(c,[(WLA,yy[i]),(WLB,yy[i]),(WLB,yy[i+1]),(WLA,yy[i+1])],['#d8cfb8','#cfc5ac','#ddd5c0'][i%3],lw=.5)
P_(c,[(WLA-.06,1.37),(WLB+.06,1.37),(WLB+.06,1.5),(WLA-.06,1.5)],'#e6dfca');P_(c,[(WLB,-.4),(WLB+.45,-.4),(WLB+.45,1.1),(WLB,1.1)],'#cfcfc6',hatch='oo',lw=.4);P_(c,[(WLA-.07,.27),(WLB+.1,.33),(WLB+.1,.41),(WLA-.07,.35)],'#8f958f',lw=.5)
P_(c,[(13.31,-.3),(13.49,-.3),(13.49,3.3),(13.31,3.3)],WH);P_(c,[(13.30,1.25),(13.50,1.25),(13.50,2.05),(13.30,2.05)],BLU,lw=.4)
for q,r in((15.85,.20),(16.25,.15),(16.55,.1)):c.add_patch(Circle((q,float(cutf(np.array([q]))[0])+r*.8),r,fc=GR,ec=INK,lw=.5))
dim(c,12.9,13.4,-.95,'.50',9.5,.05);dim(c,13.4,14.86,-.95,'1.46',9.5,.05);dim(c,14.86,15.36,-.95,'.50',9.5,.05);dim(c,15.36,16.75,-.95,'1.39',9.5,.05);note(c,14.80,.31,13.75,.75,'泄水孔',ha='left');note(c,15.6,.8,16.7,.55,'碎石排水');note(c,13.28,-.06,12.0,-.95,'水泥边，\n不长草',ha='left');note(c,13.5,2.9,14.0,2.95,'路灯杆 13.40');note(c,12.93,.62,11.7,1.35,'护栏面\n12.90',ha='left');note(c,15.9,1.6,16.1,2.75,'灌木、野花\n（沙漠换成石头和旱地植物）',ha='left')
t=axm(f,[.03,.01,.94,.325],(0,100),(0,34.5));rows=[('路面、车道','26.4 宽，左右各两条车道','跟高速桥、游戏现在的路面一样宽。线的位置跟隧道里同一条，进洞不用扭方向'),('路肩','2.2 米，只够靠边，不够停整辆车','所以每 1.5 公里两边各一个停车湾'),('中间','3 米绿篱，路缘石 0.18 高；每个洞口外留 16 米活动护栏','晚上挡对面车灯；出事时两边的车可以换过去'),('护栏','贴地：波形钢板 0.78；桥上：石台加白栏杆 1.05；洞口外 34 米：石色矮墙 1.05','波形钢板撞上去会让一让，也低，看得到墙和花；桥上要挡得住，又要看得到风景'),('路灯','普通路段每 40 米一对；洞口外 10、21、34、50、70、95、125 米加密','约灯高的 3.7 倍，两盏中间暗一点但看得到路；越近洞口越亮，眼睛有时间适应'),('路灯的颜色','灯的样子全线一样；杆上两圈漆和绿篱的花照地区换','一眼看得出到了哪里：海边蓝、枫林枫红、沙漠砂橙；灯杆都在护栏外面，不挡人'),('路灯亮暗','天暗到黄昏就亮，天亮就关；半夜 12 点到 5 点，普通路段只留一半亮','看天色，不看钟点，下大雨天黑也会亮；出入口、洞口、停车湾整晚全亮'),('排水','沟宽 1.1、深 0.35；坡上每 50 米左右一条急流槽；路面照现在做平','水从平台浅沟、急流槽、小井、墙上的出水口进沟，不冲花台，也不流上路'),('水泥边','护栏脚、灯脚、沟的两边到墙脚，13.2 到 14.86 全是水泥','干净，扫得到；草和花只在墙上的花台和山坡。桥头、洞口、停车湾、匝道都一样'),('石墙','1.5 高；山低过 1.5 米的地方跟着降，低过半米就不用墙','石头跟洞口同一种；坡脚站得住，草和土不掉到路上'),('陡山、没有地方放坡','山太陡：坡 1 比 0.6 加水泥格子；路堤下面没地方：石砌挡土墙，最高 9.9','照缓坡挖会一路挖到山顶；草山还是石墙加花')]
t.text(0,33.2,'怎么定的',fontsize=14,color=INK,weight='bold')
for i,(k,v,w) in enumerate(rows):
    y=30.9-i*2.8
    if i%2==0:t.add_patch(R((0,y-1.4),100,2.8,fc='#f1ecdd',ec='none'))
    t.text(.8,y,k,fontsize=12,weight='bold',color=INK,va='center');t.text(11,y,v,fontsize=11.3,color=INK,va='center');t.text(58.5,y,w,fontsize=10.8,color='#5d5a50',va='center')
f.savefig(OUT_+'/标准图1_断面.png',dpi=105,facecolor=PAPER);plt.close(f)

# ============ 2 平面
f=fig(19,20.5,'叶脉高速标准图 2：出入口、停车湾、洞口和桥头','单位：米。从上往下看，只画一边（另一边对称）；车从左往右开，靠左走所以出口在上面。横和竖的比例不同，竖的放大了')
def plan(r,x,y,t):
    a=f.add_axes(r);a.set_xlim(*x);a.set_ylim(*y);a.axis('off');a.text(x[0]+(x[1]-x[0])*.005,y[1],t,fontsize=14,color=INK,weight='bold',va='top');return a
def base(a,x0,x1,hedge=None):
    P_(a,[(x0,0),(x1,0),(x1,13.2),(x0,13.2)],ASP,lw=0);h0,h1=hedge or (x0,x1);P_(a,[(h0,0),(h1,0),(h1,1.5),(h0,1.5)],ST,lw=.5);P_(a,[(h0,0),(h1,0),(h1,1.15),(h0,1.15)],GR,lw=.3);a.plot([x0,x1],[2.3]*2,color=WH,lw=2)
    for q in np.arange(x0+2,x1-6,15):a.plot([q,q+6],[6.6]*2,color=WH,lw=1.8,solid_capstyle='butt');a.plot([q+10.5],[6.6],marker='s',ms=2.5,color='#ffe9a8')
def rail(a,x0,x1,y=12.9):a.plot([x0,x1],[y,y],color='#5e6a66',lw=3);[a.plot([q],[y+.25],marker='|',ms=5,color=INK) for q in np.arange(x0+2,x1,4)]
def lp(a,xs,y=13.9):[a.plot([q],[y],marker='o',ms=8,mfc='#ffe08a',mec=INK,mew=.8) for q in xs]
def arrow_(a,x,y,c=WH,dx=9):a.annotate('',(x+dx,y),(x,y),arrowprops=dict(arrowstyle='-|>',lw=3,color=c,mutation_scale=18))
def sg(a,x,y,t,c='#1f7552',tc='white',fs=10):a.text(x,y,t,fontsize=fs,color=tc,ha='center',va='center',bbox=dict(boxstyle='round,pad=.35',fc=c,ec=INK,lw=.7));
def pdim(a,x0,x1,y,t,fs=10.5,dy=.5):
    a.annotate('',(x0,y),(x1,y),arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=INK,shrinkA=0,shrinkB=0,mutation_scale=8));[a.plot([q,q],[y-.5,y+.5],color=INK,lw=.5) for q in(x0,x1)];a.text((x0+x1)/2,y+dy,t,ha='center',va='bottom',fontsize=fs,color=INK)
def pv(a,x,y0,y1,t,dx=1.2):a.annotate('',(x,y0),(x,y1),arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=INK,shrinkA=0,shrinkB=0,mutation_scale=8));a.text(x+dx,(y0+y1)/2,t,ha='left',va='center',fontsize=10,color=INK)
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def ramp(a,flip,ox=0.):          # 出口；flip 就是入口
    X=lambda v:ox+(v if not flip else 260-np.asarray(v,float));x=np.linspace(40,138,60);o=12.7+4.2*sm((x-40)/46);P_(a,np.r_[np.c_[X(x),o],[(X(138),10),(X(40),10)]],ASP,lw=0);u=np.linspace(0,1,40);xr=138+u*112;c=14.8+12.5*u**2.1;h=2.1+1.2*sm(u*112/50)
    P_(a,np.r_[np.c_[X(xr),c+h],np.c_[X(xr),c-h][::-1]],ASP,lw=0);k=c-h>13.3;P_(a,np.r_[np.c_[X(xr[k]),c[k]-h[k]],[(X(250),13.2),(X(xr[k][0]),13.2)]],'#d9d5c8',lw=.4);k2=c-h>16.6;P_(a,np.r_[np.c_[X(xr[k2]),c[k2]-h[k2]-1.66],[(X(250),14.86),(X(xr[k2][0]),14.86)]],GRS,lw=.4)
    n=(c-h<16.2)&(c-h>10.9);a.plot(X(x),o-.45,color=WH,lw=2);a.plot(X(xr),c+h-.45,color=WH,lw=2);a.plot(X(xr[~(c-h<10.9)]),(c-h)[~(c-h<10.9)]+.45,color=WH,lw=2)
    for q in np.arange(40,150,4.8):a.plot([X(q),X(q+2.4)],[10.7]*2,color=WH,lw=4,solid_capstyle='butt')
    xn=150.
    for q in np.arange(152,xr[k][0]+2,4.):
        t_=np.interp(q,xr,c-h)
        if t_-10.9>.3:a.plot([X(q),X(q+2)],[10.9,t_],color=WH,lw=2.4)
    a.plot(X(x),o+.35,color='#5e6a66',lw=3);a.plot(X(xr),c+h+.35,color='#5e6a66',lw=3);a.plot(X(xr[k][2:]),(c-h)[k][2:]-.35,color='#5e6a66',lw=3);return X,float(xr[k][0])
a=plan([.02,.735,.96,.185],(0,262),(-6.2,31),'D  出口：先变宽 46 米，再并排走 52 米，才分开');base(a,0,262);a.plot([0,40],[10.7]*2,color=WH,lw=2);X,nx=ramp(a,False);a.plot([150,262],[10.7]*2,color=WH,lw=2);rail(a,0,40);rail(a,nx+3,262);lp(a,[18,],14.6);lp(a,[58,98,138],18.6);lp(a,[178],22.9);lp(a,[218,258],14.3)
a.add_patch(R((nx-3.5,12.2),5,1.5,fc='#e9b93a',ec=INK,lw=.8));sg(a,30,21.,'出口 4　海边小镇\n↖ 由此驶出');a.plot([30,30],[17.9,13.3],color=INK,lw=1);sg(a,nx+14,15.2,'出口 4 ↖',fs=9);a.text(nx-1,10.1-1.5,'防撞头',fontsize=10,ha='center',color=WH);sg(a,232,22.4,'50',c='white',tc=INK,fs=12);a.text(232,19.6,'限速牌',fontsize=9.5,ha='center',color=INK)
[arrow_(a,q,y) for q,y in((12,4.4),(12,8.7),(112,4.4),(112,8.7),(206,4.4),(206,8.7))];arrow_(a,112,14.7);pdim(a,40,86,-2.6,'变宽 46');pdim(a,86,138,-2.6,'减速道 52');pdim(a,138,nx,-2.6,'分开');pv(a,90,12.9,16.8,'4.2');a.text(196,16.3,'匝道 6.6',fontsize=10,color=WH,ha='center',rotation=10);a.text(66,21.2,'前面 450 米左右先有一块预告大牌；碰到桥或隧道就往前后挪，\n牌上的数字照真的距离',fontsize=10.5,color=INK,va='center');a.text(70,9.55,'粗虚线（0.3 宽，画 2.4 空 2.4）：可以跨过去',fontsize=9.5,color=WH,ha='center',va='center')
a=plan([.02,.53,.96,.185],(0,262),(-6.2,31),'');a.text(96,31,'E  入口：并排走 52 米加速，再用 46 米收窄并进来',fontsize=14,color=INK,weight='bold',va='top');base(a,0,262);a.plot([222,262],[10.7]*2,color=WH,lw=2);X,nx=ramp(a,True);a.plot([0,110],[10.7]*2,color=WH,lw=2);rail(a,222,262);rail(a,0,260-nx-3);lp(a,[242],14.6);lp(a,[202,162,122],18.6);lp(a,[82],22.9);lp(a,[42,2],14.3)
[arrow_(a,q,y) for q,y in((12,4.4),(12,8.7),(150,4.4),(150,8.7),(236,4.4),(236,8.7))];arrow_(a,150,14.7);pdim(a,122,174,-2.6,'加速道 52');pdim(a,174,220,-2.6,'收窄 46');sg(a,20,9.9+5.6,'△ 前面有车汇入（往前 150 米就先立）',c='white',tc='#c23b32',fs=9.5);sg(a,112,25.,'叶脉高速　禁止行人、自行车');a.text(134,25.,'立在匝道口，还没上来就看得到',fontsize=10,va='center',color=INK);sg(a,242,19,'70',c='white',tc=INK,fs=12);a.text(236,21.6,'并进来以后再提醒一次',fontsize=9.5,ha='center',color=INK)
a=plan([.02,.345,.47,.165],(0,126),(-5.5,27),'F  停车湾：每 1.5 公里，两边各一个');base(a,0,126);x=np.linspace(21,105,120);w=12.7+4.2*sm((42-abs(x-63))/20);P_(a,np.r_[np.c_[x,w],[(105,10),(21,10)]],ASP,lw=0);a.plot(x,w-.4,color=WH,lw=2);a.plot(x,w+.35,color='#5e6a66',lw=3);a.plot([0,21],[10.7]*2,color=WH,lw=2);a.plot([105,126],[10.7]*2,color=WH,lw=2);[a.plot([q,q+2.4],[10.7]*2,color=WH,lw=4,solid_capstyle='butt') for q in np.arange(21,104,4.8)];rail(a,0,21);rail(a,105,126)
pdim(a,21,41,-2.4,'20');pdim(a,41,85,-2.4,'停车 44');pdim(a,85,105,-2.4,'20');lp(a,[43,83],18.6);sg(a,63,18.9,'SOS',c='#e8842e',fs=10);a.text(63,21.3,'求助电话、灭火器，站在护栏外面打',fontsize=10,ha='center',color=INK);P_(a,[(56,13.1),(64,13.1),(64,15.3),(56,15.3)],'#d9896a');a.text(63,24.,'前面 500 米先有蓝色「P SOS」牌',fontsize=10,ha='center',color=INK);arrow_(a,6,4.4);arrow_(a,6,8.7);pv(a,93,12.9,16.5,'4.2')
a=plan([.51,.345,.47,.165],(-6,62),(-5.5,27),'G  洞口外面');P_(a,[(-6,1.85),(62,1.85),(62,13.2),(-6,13.2)],ASP,lw=0);P_(a,[(-6,0),(0,0),(0,20),(-6,20)],ST,lw=.8);P_(a,[(-6,1.85),(-1.1,1.85),(-1.1,12.05),(-6,12.05)],'#77767a',lw=.6);a.text(-3,17.4,'洞口\n石墙',fontsize=10,ha='center',va='center',color=INK);P_(a,[(0,0),(62,0),(62,1.85),(0,1.85)],ASP,lw=0);P_(a,[(0,0),(9,0),(9,.9),(8.3,1.2),(0,1.2)],ST,lw=.6);P_(a,[(1.2,0),(6.6,0),(6.6,.5),(1.2,.5)],'#e9b93a',lw=.6);a.plot([9.9,25],[.25,.25],color='#4f7f5a',lw=6);P_(a,[(25.3,0),(62,0),(62,1.5),(25.9,1.5),(25.3,.8)],GR,lw=.5)
t_=np.linspace(0,34,60);uo=12.05+.85*sm((t_-1.1)/18.9);P_(a,np.r_[np.c_[t_,uo],np.c_[t_,uo+.35][::-1]],ST,lw=.7);rail(a,33.2,62);[a.plot([-6,62],[q]*2,color=WH,lw=2) for q in(2.3,10.7)];[a.plot([q,q+.9],[11.0,np.interp(q,t_,uo)-.15],color=WH,lw=3) for q in np.arange(5,20,2)];a.plot([-6,62],[6.6,6.6],color=WH,lw=2);P_(a,[(0,14.86),(62,14.86),(62,15.5),(0,15.5)],'#cfc5ac',lw=.6);P_(a,[(0,15.5),(62,15.5),(62,20),(0,20)],GRS,lw=.3);lp(a,[10,21,34,50],13.9)
pdim(a,0,9,-2.4,'防撞头');pdim(a,9.9,25,-2.4,'活动护栏 16');pdim(a,25.3,62,-2.4,'绿篱开始');a.text(31,17.6,'矮石墙一直接到洞口的石墙，上面花台',fontsize=10.5,ha='center',va='center',color=INK);a.annotate('路肩用斜线收窄：10.7 到 12.05',(13,11.5),(18,8.7),fontsize=10,color=WH,ha='left',va='center');a.text(31,22.6,'靠墙一道矮墙 34 米，再搭上波形护栏　　路灯离洞口 10、21、34、50、70、95、125',fontsize=10,ha='center',color=INK)
a=plan([.02,.165,.47,.16],(-30,42),(-5.5,24),'H  桥头');base(a,-30,42);[a.plot([-30,42],[q]*2,color=WH,lw=2) for q in(10.7,)];a.plot([0,0],[0,13.1],color='#2f312f',lw=4);rail(a,-30,-.9);P_(a,[(0.0,12.5),(.95,12.5),(.95,13.4),(0.0,13.4)],ST,lw=1);a.plot([.95,42],[12.9]*2,color=ST,lw=6);a.plot([.95,42],[12.9]*2,color=WH,lw=2.2);P_(a,[(-30,14.86),(-9,14.86),(-9,15.5),(-30,15.5)],'#cfc5ac',lw=.6);P_(a,[(-30,15.5),(-9,15.5),(-3,19),(-30,19)],GRS,lw=.3);P_(a,[(-6.4,13.3),(.6,13.3),(.6,13.8),(-6.4,13.8)],ST,lw=.7);lp(a,[-25],13.9);[a.add_patch(R((q-.35,13.2),.7,.7,fc=ST,ec=INK,lw=.6)) for q in(15,)];lp(a,[15],13.7);lp(a,[],0)
a.text(-16,22.9,'石墙跟着山低下去，离桥 9 米前收完',fontsize=10,color=INK);a.annotate('石柱 1.12 高，接住两种护栏',(.5,13.4),(5,18.),fontsize=10,color=INK,va='center',arrowprops=dict(arrowstyle='-',lw=.7,color='#8a8678'));a.annotate('伸缩缝',(0,4.4),(3,4.4),fontsize=10,color=WH,va='center');a.text(17,15.7,'灯站在桥边托座上，仍然每 40 米',fontsize=10,color=INK);a.annotate('翼墙挡土',(-4,13.6),(-5.5,16.9),fontsize=10,color=INK,ha='center',arrowprops=dict(arrowstyle='-',lw=.7,color='#8a8678'))
t=f.add_axes([.52,.165,.46,.16]);t.axis('off');t.set_xlim(0,10);t.set_ylim(0,10)
for i,s_ in enumerate(('为什么这样定','· 出口总长 98 米：真的车速 30 公里，约 12 秒，够看牌、打灯、慢下来','· 粗虚线、斜线、箭头全是大部分国家都看得懂的画法，不用文字','· 车道线画 6 米空 9 米，空的中间一颗反光路钉，晚上没灯也看得到车道','· 洞口外灯越来越密，是让眼睛慢慢适应，不会一下子进亮处或暗处','· 桥头换护栏一定有石柱，车擦着护栏滑过去不会被断口勾住')):t.text(0,9.3-i*1.55,s_,fontsize=13 if i==0 else 11.3,color=INK,va='top',weight='bold' if i==0 else None)
# 下到旧路
a=plan([.02,.02,.96,.13],(0,262),(-9,25),'');a.text(92,25,'I  匝道下到旧路：不接成丁字路口，在旧路旁边自己的车道走一段，再并进去',fontsize=14,color=INK,weight='bold',va='top');P_(a,[(0,0),(262,0),(262,12),(0,12)],'#a5a6a8',lw=0);[a.plot([0,262],[q]*2,color=WH,lw=1.8) for q in(2,10)];[a.plot([q,q+4],[6,6],color=WH,lw=1.6) for q in np.arange(2,258,10)]
u=np.linspace(0,1,40);xr=8+u*92;c=13.9+9.5*(1-u)**2.0;h=1.9+1.4*(1-u);P_(a,np.r_[np.c_[xr,c+h],np.c_[xr,c-h][::-1]],ASP,lw=0);x=np.linspace(100,190,60);w=12+3.8*(1-sm((x-145)/45));P_(a,np.r_[np.c_[x,w+1-sm((x-178)/12)],np.c_[x,w][::-1]],'#d9d5c8',lw=.4);P_(a,np.r_[np.c_[xr,c+h+1.],np.c_[xr,c+h][::-1]],'#d9d5c8',lw=.4);P_(a,np.r_[np.c_[x,w],[(190,12),(100,12)]],ASP,lw=0);a.plot(x,w-.35,color=WH,lw=2);a.plot(xr,c+h-.35,color=WH,lw=2);a.plot(xr[u<.9],(c-h+.35)[u<.9],color=WH,lw=2);[a.plot([q,q+2.4],[12.1]*2,color=WH,lw=4,solid_capstyle='butt') for q in np.arange(100,184,4.8)];[P_(a,[(95,v-.3),(95,v+.3),(91.6,v)],WH,lw=0) for v in(12.6,13.5,14.4,15.3)];lp(a,[141],17.6)
pdim(a,100,145,-3.2,'并排走，最少 12',dy=.6);pdim(a,145,190,-3.2,'慢慢收窄 45，边线并进旧路边',dy=.6);P_(a,[(97.6,20.6),(104.4,20.6),(101,17.2)],'#c8352b');P_(a,[(99.4,20.),(102.6,20.),(101,18.3)],WH,lw=0);a.text(106.5,17.6,'让路牌和一排白三角：旧路的车先走',fontsize=10,color=INK,va='center');a.text(194,15.2,'水泥边跟着收窄；接缝上画粗虚线',fontsize=10,color=INK,va='center');a.add_patch(Circle((62,9.2),0.01));sg(a,46,24.,'禁止驶入（给开反的车看）',c='#c8352b',fs=9);[arrow_(a,q,8.) for q in(20,120,235)];arrow_(a,120,13.8);a.annotate('',(20,4),(29,4),arrowprops=dict(arrowstyle='-|>',lw=3,color=WH,mutation_scale=18));a.text(132,19.2,'旧路 12 米宽，靠左走；要去对面方向的，先走到前面圆环再绕回来',fontsize=10.5,color=INK);sg(a,72,21.,'50',c='white',tc=INK,fs=12);a.text(72,23.6,'匝道上就先看到',fontsize=10,va='center',ha='center',color=INK);a.text(40,1.0-3.6,'上高速的匝道反过来画，旧路上先立绿牌：往哪里、从哪边上',fontsize=10,color=INK,ha='center')
f.savefig(OUT_+'/标准图2_出入口和接头.png',dpi=105,facecolor=PAPER);plt.close(f)

# ============ 3 牌子
from PIL import Image
import json
G_='工作目录/高速/gd/高速隧道/共用/路牌';im=Image.open(G_+'.png');J=json.load(open(G_+'.json'))
f=fig(18,16.2,'叶脉高速标准图 3：牌子和标线','绿底是指路，红圈是不可以，红三角是小心，蓝底是可以用的设施。图案为主，字只写地名和距离')
def pic(n,x,y,h,mask=None,t='',s='',w=None):
    X,Y,w0,h0=J['格子'][n];c=im.crop((X,Y,X+w0,Y+h0)).convert('RGBA');wd=h*w0/h0/18*16.2;ax=f.add_axes([x,y,wd,h]);ax.axis('off');i=ax.imshow(c)
    if mask=='圆':i.set_clip_path(Circle((w0/2-.5,h0/2-.5),w0*.492,transform=ax.transData))
    if mask=='三角':i.set_clip_path(MP([(4,h0-4),(w0-5,h0-4),(w0/2,4)],transform=ax.transData))
    f.text(x+wd/2,y-.012,t,fontsize=12,color=INK,ha='center',va='top',weight='bold');f.text(x+wd/2,y-.030,s,fontsize=10,color='#5d5a50',ha='center',va='top',linespacing=1.45)
pic('预告',.03,.73,.155,None,'出口预告（6.4 乘 2.7）','分开前 450 米左右；悬臂，牌底离路 5.9 米');pic('出口',.38,.73,.155,None,'出口','开始变宽的地方');pic('起点',.735,.765,.12,None,'高速起点','每个匝道口')
y=.535;s=.115
pic('限速70',.03,y,s,'圆','限速 70','并进来以后、\n每 1.8 公里（照限速牌.json）');pic('限速50',.155,y,s,'圆','限速 50','出口匝道');pic('行人',.28,y,s,'圆','禁止行人','匝道口');pic('自行车',.405,y,s,'圆','禁止自行车','匝道口');pic('禁止驶入',.53,y,s,'圆','禁止驶入','出口匝道的尾，\n防止逆行');pic('靠左',.655,y,s,'圆','靠左走','高速两头分开的地方');pic('停车湾',.80,y,s,None,'停车湾','前面 500 米')
y=.325;pic('隧道',.03,y,s,'三角','前面有隧道','洞口前 150 米和 23 米');pic('汇入',.185,y,s,'三角','有车汇入','入口前 150 米');pic('鹿',.34,y,s,'三角','小心鹿','鹿鸣口前后');pic('弯道',.50,y,s,None,'弯道','半径小过 350 米，\n外侧每 20 米一块');pic('里程7',.645,y,s,None,'公里牌','每 1 公里');pic('里程6.8',.765,y,s,None,'百米牌','每 100 米，打求助\n电话时报这个数');pic('150 m',.868,y+.035,.045,None,'距离','挂在三角牌下面')
t=axm(f,[.03,.01,.94,.265],(0,100),(0,25.5));t.text(0,24.4,'标线',fontsize=14,color=INK,weight='bold')
def row(y,fn,n,s_):t.add_patch(R((0,y-1.35),30,2.7,fc=ASP,ec='none'));fn(y);t.text(32,y,n,fontsize=12,weight='bold',color=INK,va='center');t.text(47,y,s_,fontsize=11,color='#5d5a50',va='center')
def a1(y):[t.add_patch(R((q,y-.16),6,.32,fc=WH,ec='none')) for q in(1,16)];[t.add_patch(R((q,y-.17),.34,.34,fc='#ffe9a8',ec='none')) for q in(11.5,26.5)]
def a2(y):t.add_patch(R((0,y-.2),30,.4,fc=WH,ec='none'))
def a3(y):[t.add_patch(R((q,y-.3),2.4,.6,fc=WH,ec='none')) for q in np.arange(1,29,4.8)]
def a4(y):[P_(t,[(q,y-1.1),(q+.8,y-1.1),(q+2.4,y+1.1),(q+1.6,y+1.1)],WH,lw=0) for q in np.arange(1,27,3.4)]
def a5(y):P_(t,[(8,y-.16),(12,y-.16),(12,y-.62),(14.6,y),(12,y+.62),(12,y+.16),(8,y+.16)],WH,lw=0);P_(t,[(18,y-.16),(20.4,y-.16),(21.6,y+.55),(21.2,y+.85),(23.6,y+1.05),(22.9,y-.05),(22.3,y+.28),(20.9,y-.5),(18,y-.5)],WH,lw=0)
row(20.8,a1,'车道线','宽 0.15，画 6 米空 9 米；空的中间一颗反光路钉。可以变道');row(17.1,a2,'边线','宽 0.20，连续不断。左右两条，位置 2.3 和 10.7');row(13.4,a3,'出入口的粗虚线','宽 0.30，画 2.4 米空 2.4 米，放在 10.7。告诉人这条道要分开或要并进来');row(9.7,a4,'斜线区','不可以开上去：分开的尖角、洞口外收窄的路肩');row(6.0,a5,'箭头','长 4.5 米，头宽 0.72，跟公路隧道同一种。出口前 150 米、100 米各一组；只放在直的地方')
t.text(0,2.6,'全部用白色，跟全岛的路一样。',fontsize=11,color=INK)
f.savefig(OUT_+'/标准图3_牌子和标线.png',dpi=105,facecolor=PAPER);plt.close(f)
