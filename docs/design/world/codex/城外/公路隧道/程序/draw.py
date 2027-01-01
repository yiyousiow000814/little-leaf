"""图纸：尺寸从 lay.py 和 尺寸和位置.json 来，正面用 Godot 正投影。先跑 go.sh 正_东口 正_西口 正_凹洞。python3 draw.py"""
from lay import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,shapely as sh,re
from matplotlib.patches import Rectangle as RC,Polygon as MP,Circle
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import LineString as LS
plt.rcParams['font.family']=['WenQuanYi Zen Hei'];plt.rcParams['axes.unicode_minus']=False
O='/home/user/tn/图纸/';os.makedirs(O,exist_ok=True);Q=json.load(open('/home/user/tn/t/环林公路_2739/out/尺寸和位置.json'));LA=json.load(open('/home/user/tn/t/环林公路_2739/out/灯.json'))['灯'];PG=[]
LA=[l for l in LA if '离东口' in l]
src=open('/home/user/tn/mk/mod.py').read();C=eval(re.search(r'^C=(dict\(.*?\))\s*(#.*)?$',src,re.M|re.S).group(1))
B='#1f4e79';RD='#b03020'
def sheet(t):f=plt.figure(figsize=(16.5,11.7),facecolor='#fbfaf6');f.text(.03,.962,t,fontsize=17);f.text(.97,.965,'环林公路隧道　单位：米　高度从洞里路面中线量起',ha='right',fontsize=10,color='#555');return f
def dim(a,p,q,t,o=0,c=B,fs=10):
    p,q=np.array(p,float),np.array(q,float);d=q-p;n=np.array([-d[1],d[0]])/np.hypot(*d)*o;p2,q2=p+n,q+n;a.annotate('',p2,q2,arrowprops=dict(arrowstyle='<->',color=c,lw=1,shrinkA=0,shrinkB=0))
    if o:a.plot(*zip(p,p2),color=c,lw=.5);a.plot(*zip(q,q2),color=c,lw=.5)
    r=np.degrees(np.arctan2(d[1],d[0]));r=r-180 if r>90.1 else r+180 if r<-90 else r;a.text(*((p2+q2)/2),t,ha='center',va='bottom',rotation=r,rotation_mode='anchor',fontsize=fs,color=c,bbox=dict(fc='#fbfaf6',ec='none',pad=.6,alpha=.85))
def note(a,p,q,t,fs=10):a.annotate(t,p,xytext=q,fontsize=fs,va='center',arrowprops=dict(arrowstyle='-',color='#444',lw=.8))
def save(f,n):f.savefig(O+n+'.png',dpi=130,facecolor=f.get_facecolor());PG.append(f)
Ps=lambda s,x:(lambda c,n,_:(c[:2]+n*x))(*at(float(s)))
ss=np.arange(0,LEN+.1,1.);line=lambda x,s=ss:np.array([Ps(v,x) for v in s])
PATCH=LS(at(np.arange(-20,LEN+20.1,1.))[0][:,:2]).buffer(34,cap_style=2).buffer(0)
# 1 平面 + 纵剖面
f=sheet('G-01 总平面和纵剖面（上北下南，跟地图一样）');a=f.add_axes([.04,.36,.66,.58])
a.plot(*PATCH.exterior.xy,'--',color=RD,lw=1.3);a.fill(*np.r_[line(W+.3),line(-W-.3)[::-1]].T,color='#d8cfbf');a.fill(*np.r_[line(W),line(-W)[::-1]].T,color=C['走道']);a.fill(*np.r_[line(RH),line(-RH)[::-1]].T,color='#a9a6a6')
for x in(-LANE,0,LANE):a.plot(*line(x).T,color='#fff',lw=1)
a.plot(*line(0,np.arange(-19,0.1)).T,color='#777',lw=8,alpha=.4,solid_capstyle='butt');a.plot(*line(0,np.arange(LEN,LEN+19)).T,color='#777',lw=8,alpha=.4,solid_capstyle='butt')
a.plot(P_[:,0],P_[:,1],color='#2b6',lw=.8,ls=':')
for l in LA:a.plot(l['位置'][0],l['位置'][2],'o',color='#f2a93b',ms=4,mec='#7a4a00',mew=.5)
for n in Q['凹洞']:
    e=1 if n['哪边']=='右' else -1;a.plot(*Ps(n['离东口'],e*(W+.5)),'s',color=C['消防'],ms=8);a.text(*Ps(n['离东口'],e*(W+9)),f"凹洞 {n['离东口']:.0f}",fontsize=10,color=C['消防'],ha='center',va='center')
for s in np.arange(0,LEN,25):q=Ps(s,-W-5);a.plot(*zip(Ps(s,-W),Ps(s,-W-2.5)),color='#333',lw=.8);a.text(*q,f'{s:.0f}',fontsize=9,ha='center',va='center')
for p in PO:
    for e in(-1,1):o=p.xy(e*(PW+.1),0);a.plot(*zip(o,o+(p.r*e*WA+p.o)*WL),color='#8a7f6c',lw=4)
    a.plot(*zip(p.xy(-PW),p.xy(PW)),color='#8a7f6c',lw=5);a.text(*p.xy(0,27),f'{p.nm}\n({p.c[0]:.2f}, {p.c[1]:.2f})\n路面海拔 {p.z:.2f}',ha='center',va='center',fontsize=10.5)
a.set_aspect('equal');a.invert_yaxis();a.grid(alpha=.25);a.set_xlabel('地图 x');a.set_ylabel('地图 y');b=PATCH.bounds;a.set_xlim(b[0]-10,b[2]+6);a.set_ylim(b[3]+14,b[1]-14)
a=f.add_axes([.73,.40,.25,.52]);a.axis('off');R=1/np.abs(CURV[(S_>0)&(S_<LEN)]).max();g=np.abs(np.gradient(ZZ,.25)[(S_>0)&(S_<LEN)]).max()*100
a.text(0,1,f'''整个场景放在地图 (4140, 2860)，高度 0，不用转

洞长 {LEN:.2f}，两条车道，中间没有岔路
最急的弯半径 {R:.0f}，最陡 {g:.1f}%
洞里的中线比地图的线顺一点，最多差 {DEV:.2f}
中线每 2 米一个点，在 尺寸和位置.json

灰色　路面 12.0
米色　两边走道，各 1.5
白线　中间实线，两边边线
黄点　灯，两边对着，每 10 米一对
　　　离洞口 5 米多一对，一共 {len(LA)} 盏
红方块　凹洞（消防箱和电话），三个
绿虚线　地图原来的路线
红虚线　这个场景带的山坡，老地面在这里
　　　让开。往外 0.3、往下 0.9 有裙边

“左、右”都是从东口往里走时的左右
数字是离东口多少米''',va='top',fontsize=10.5,linespacing=1.5)
a=f.add_axes([.05,.05,.92,.25]);s=np.arange(-20,LEN+20.1,1.);c,n,_=at(s);z=c[:,2];a.fill_between(s,z.min()-5,z,color='#cfc6b4');ins=(s>=0)&(s<=LEN);a.fill_between(s[ins],z[ins],z[ins]+CR,color='#efe8d8');a.plot(s[ins],z[ins]+CR,color='#555',lw=1);a.plot(s,z,color='#333',lw=1.6)
nat=hm(c[:,0],c[:,1]);a.plot(s,nat,'--',color='#5d8c3a',lw=1.3,label='原来的地面（中线上）')
v=np.fromfile('/home/user/tn/t/环林公路_2739/out/盖土点.bin',np.float32).reshape(-1,3);_,i=cKDTree(v[:,[0,2]]).query(c[:,:2]-[4140,2860]);a.plot(s[ins],v[i,1][ins],color='#3f7d2a',lw=2,label='补土以后（拱顶上至少 0.65）')
for s0_ in np.arange(0,LEN,25):q=at(float(s0_))[0][2];a.text(s0_,q-1.,f'{q:.1f}',ha='center',va='top',fontsize=9)
a.set_xlim(-20,LEN+20);a.set_ylim(z.min()-4,max(nat.max(),z.max()+9)+2);a.legend(loc='upper left',fontsize=9);a.set_xlabel('离东口多少米（下面的数字是路面海拔）');a.set_ylabel('海拔');a.grid(alpha=.25);save(f,'G-01_平面和纵剖面')
# 2 断面
f=sheet('G-02 洞身断面（从东口往里看，左右一样）');a=f.add_axes([.04,.06,.66,.87]);t=np.linspace(0,np.pi,90);arc=lambda o:np.c_[(W+o)*np.cos(t),SPR+(RISE+o)*np.sin(t)]
a.add_patch(MP(np.r_[[(W+.5,-.8)],arc(.5),[(-W-.5,-.8)]],fc='#d8cfbf',ec='#444'));a.add_patch(MP(np.r_[[(W,-.05)],arc(0),[(-W,-.05)]],fc='#fbfaf6',ec='#444'));a.plot(*arc(-.07).T,color='#999',lw=.8,ls='--')
a.add_patch(MP([(-RH,-.25),(-RH,-.06),(0,0),(RH,-.06),(RH,-.25)],fc=C['柏油'],ec='#444'))
for e in(-1,1):
    R_=lambda x0,x1,y0,y1,fc:a.add_patch(RC((min(e*x0,e*x1),y0),abs(x1-x0),y1-y0,fc=fc,ec='#444',lw=.7))
    R_(5.70,RH,-.2,-.05,C['水沟']);R_(RH,KB,-.25,HK,C['路缘']);R_(KB,W,-.2,HK,C['走道']);R_(W-.05,W,HK,.49,C['墙脚']);R_(W-.02,W,.49,2.70,C['墙板']);R_(W-.05,W,2.70,HD,C['腰线']);R_(W-.14,W,3.115,3.205,C['铁'])
    a.plot([e*6.32]*2,[HK,HK+1],color=C['栏杆'],lw=4)
    for h in(.34,.66,1.):a.plot(e*6.32,HK+h,'o',color=C['栏杆'],ms=6 if h==1 else 4)
    l=SPR+RISE*math.sqrt(1-(6.62/W)**2)-.17;u=np.array([e*.866,-.5]);o=np.array([-e*.5,-.866]);k=np.array([e*6.62,l]);a.add_patch(MP([k-u*.16-o*.1,k+u*.16-o*.1,k+u*.16+o*.04,k-u*.16+o*.04],fc='#ffe9c4',ec='#333'))
    for x in(0,LANE):a.add_patch(RC((e*x-.075,-.03 if x else 0),.15,.03,fc='#fff',ec='#444',lw=.5))
for x0,lab in((-1.8,'车道'),(1.8,'车道')):a.add_patch(RC((x0-1.25,.05),2.5,4.0,fc='none',ec=RD,ls='--',lw=1));a.text(x0,2.1,lab+'\n卡车 2.5×4.0\n走得过',ha='center',va='center',color=RD,fontsize=10)
dim(a,(-W,-1.15),(W,-1.15),'净宽 15.00');y=-1.7
for p,q,tx in((-W,-RH,'走道 1.50'),(-RH,-LANE,'停车边 2.40'),(-LANE,0,'车道 3.60'),(0,LANE,'车道 3.60'),(LANE,RH,'停车边 2.40'),(RH,W,'走道 1.50')):dim(a,(p,y),(q,y),tx,fs=9.5)
dim(a,(0,0),(0,CR),'6.80');dim(a,(4.5,0),(4.5,SPR),'起拱 3.30');dim(a,(-4.5,0),(-4.5,l),f'灯 {l:.2f}')
note(a,(W,2.775),(W+.9,2.9),'绿腰线\n2.70 到 2.85');note(a,(W-.07,3.16),(W+.9,3.7),'电线槽 3.16');note(a,(W,1.6),(W+.9,1.6),'墙板，每块\n1.20 宽 .737 高\n从 .49 到 2.70');note(a,(W,.3),(W+.9,.5),'墙脚 .14 到 .49');note(a,(6.32,HK+1),(W+.9,-.35),'栏杆高 1.00')
note(a,(-3.2,SPR+RISE*math.sqrt(1-(3.2/W)**2)),(-4.6,7.5),'石圈每 10 米一道，宽 .46，凸 .07');a.set_xlim(-8.7,11);a.set_ylim(-2.3,8.1);a.set_aspect('equal');a.grid(alpha=.2)
a=f.add_axes([.73,.08,.25,.84]);a.axis('off');a.text(0,1,'''样子的想法
· 大部分很素：浅色墙板、一条绿腰线、灰白的拱顶。
  洞口头 6 米是外面一样的石头，再接墙板。
· 出口、电话、灭火器的牌子才是鲜的颜色。
· 灯在墙上、顶上洗出一团一团的暖光，中间暗一点，
  开车和走路都看得见前面。
· 洞口照进来的日光，大约 10 米里慢慢没有。

路
· 路面往两边低 1%，洞口 6 米里慢慢变平，
  接外面的路。水沟宽 .30，排水箅子每 10 米一个，
  两边都有。
· 中线是实线，洞里不超车。边线到路缘石 2.40，
  坏车可以靠边，所以这么短的洞不再挖停车湾。
· 路缘石上每 10 米一个橙色反光小灯。

走道
· 盖板每块 1 米，底下走线。栏杆在靠路那边，
  柱子约 2.5 米一根，洞口和凹洞前面留口。
· 两头是 1.6 米长的斜坡，轮椅上得去。

灯
· 两边对着，每 10 米一对，离洞口 5 米再加一对。
  灯长 1.31，往路中间斜 30°。
· 颜色 #fff0d4，亮度 1.25，
  灯照不到的地方 线性 (.095, .102, .145)。
  以后只在 公路隧道.gd 最上面改。

牌子
· 逃生方向牌：25、75、128、182 米，两边都有。
· 弯道箭头：只在弯的外边。''',va='top',fontsize=10.5,linespacing=1.55);save(f,'G-02_洞身断面')
# 3 墙展开
f=sheet('G-03 右边墙展开（离东口 145 到 165 米，按平路画）');a=f.add_axes([.04,.40,.93,.52]);s0_,s1_=145,165;k=156.
a.add_patch(RC((s0_,-.25),20,.25+HK,fc=C['路缘'],ec='#555'));a.add_patch(RC((s0_,HK),20,.35,fc=C['墙脚'],ec='none'));a.add_patch(RC((s0_,.49),20,2.21,fc=C['墙板'],ec='none'));a.add_patch(RC((s0_,2.70),20,.15,fc=C['腰线'],ec='none'));a.add_patch(RC((s0_,HD),20,2.6,fc=C['拱顶'],ec='none'));a.add_patch(RC((s0_,3.115),20,.09,fc=C['铁'],ec='none'))
for h in(.49+.7367,.49+1.4733):a.plot([s0_,s1_],[h,h],color='#a89f8b',lw=.8,zorder=1)
for x in np.arange(math.ceil(s0_/1.2)*1.2,s1_,1.2):a.plot([x,x],[.49,2.70],color='#a89f8b',lw=.8,zorder=1)
for x in(155,):a.add_patch(RC((x-.23,HD),.46,2.6,fc=C['石圈'],ec='#999',lw=.6))
for x in(150,160):
    a.add_patch(RC((x-.65,4.72),1.31,.2,fc='#ffe9c4',ec='#333'));a.plot([x,x],[3.2,4.75],color=C['铁'],lw=1.5)
a.add_patch(RC((k-1.15,HK),2.3,2.49,fc=C['石圈'],ec='#555',zorder=2));a.add_patch(RC((k-1,HK),2,2.3,fc='#f3ead6',ec='#555',zorder=3));a.add_patch(RC((k-.91,HK+.05),.9,1.46,fc=C['消防'],ec='#333',zorder=4));a.add_patch(RC((k+.24,HK+.92),.52,.76,fc=C['电话'],ec='#333',zorder=4))
for p,q in((s0_,k-1.3),(k+1.3,s1_)):
    n=max(1,round((q-p)/2.5))
    for x in np.linspace(p,q,n+1):a.plot([x]*2,[HK,HK+1],color=C['栏杆'],lw=3)
    for h,w in((1,4),(.66,2),(.34,2)):a.plot([p,q],[HK+h]*2,color=C['栏杆'],lw=w)
dim(a,(150,5.1),(160,5.1),'灯 10.0');dim(a,(k-1,-.7),(k+1,-.7),'凹洞 2.00');dim(a,(k-1.3,-1.25),(k+1.3,-1.25),'栏杆留口 2.60');dim(a,(146.4,1.3),(147.6,1.3),'1.20',fs=9);dim(a,(148.3,0),(148.3,HD),'2.85');dim(a,(k+1.6,HK),(k+1.6,HK+2.3),'2.30')
a.set_xlim(144.6,165.4);a.set_ylim(-1.7,5.6);a.set_aspect('equal');a.set_xlabel('离东口多少米')
b_=f.add_axes([.05,.05,.40,.30]);im=plt.imread('/home/user/tn/t/环林公路_2739/gd/图_正_凹洞.png');b_.imshow(im);b_.axis('off');b_.set_title('凹洞正面（模型正投影，洞里的路是斜的）',fontsize=11)
b_=f.add_axes([.50,.05,.20,.30]);b_.imshow(plt.imread('/home/user/tn/t/环林公路_2739/out/牌子.png')[520:]);b_.axis('off');b_.set_title('牌子贴图 牌子.png',fontsize=11)
f.text(.73,.335,'''凹洞（46、104、156 米，右、左、右）
· 宽 2.00，高 2.30，深 .80，石框宽 .26、凸 .08
· 左边消防箱 .90 × 1.46，深 .37：
  玻璃门两扇，里面灭火器两个、水带一卷
· 右边电话箱 .52 × .76，话筒离地约 1.3
· 顶上一盏小灯；旁边直墙上一块两面牌 .63 × .36，底离走道 2.13，
  远远就看得到
牌子
· 逃生方向牌：往左往右各写离洞口几米，
  跑的人朝近的那头
· 弯道箭头 .63 × .63，中心离走道约 1.7，
  只装在弯的外边（这一段在对面墙上）
· 跟外面一样，牌子上只有图案和数字''',va='top',fontsize=10.5,linespacing=1.5);save(f,'G-03_墙展开和凹洞')
# 4 洞口
f=sheet('G-04 两头洞口正面（模型正投影，地面以下埋着的石头也看得到）')
for i,p in enumerate(PO):
    a=f.add_axes([.04,.50-.455*i,.72,.44]);hw=17.;hh=hw*9/16;im=plt.imread(f'/home/user/tn/t/环林公路_2739/gd/图_正_{p.nm}.png');a.imshow(im,extent=[-hw,hw,4.6-hh,4.6+hh]);a.set_title(p.nm,fontsize=12,loc='left')
    dim(a,(-W,-1.6),(W,-1.6),'15.00');dim(a,(-PW,9.9),(PW,9.9),'两头墩子中心 20.60');dim(a,(0,0),(0,CR),'6.80');dim(a,(14.9,0),(14.9,COP+.24),f'压顶顶 {COP+.24:.2f}');dim(a,(PW+.1,-2.1),(PW+.1+WL*WA,-2.1),f'翼墙往外张 {WL*WA:.2f}',fs=9);a.axhline(0,color=RD,lw=.8,ls='--');a.text(-16.8,.1,'路面 0',color=RD,fontsize=10);a.set_xlim(-hw,hw);a.set_ylim(-2.9,11);a.set_aspect('equal')
f.text(.78,.91,'''石墙
· 墙厚 .90，石头每层 .46，长 .62 到 1.25，
  五种颜色混着，每块边上有小圆角
· 拱石 25 块，宽 .66，中间那块 .86
· 门边的石头长短交错 .92 / .62
· 压顶厚 .24，挑出来一点
· 翼墙往前 9.50，往外张开，
  顶从 8.30 斜到 1.05，尽头一个石墩

洞口两边各一盏石墙灯笼
· 离中线 9.12，高 3.35
· 跟 隧28 里面的灯笼同一种

压顶上垂两片藤，只有一点点

高度都从那一头的路面量起
· 东口路面海拔 188.94
· 西口路面海拔 204.54
西口往里是下坡，所以图里看得到
洞身在地面下面''',va='top',fontsize=10.5,linespacing=1.55);save(f,'G-04_洞口正面')
# 5 细部
f=sheet('G-05 细部：走道、路缘石、水沟、栏杆、灯');a=f.add_axes([.04,.42,.50,.50])
for x0,x1,y0,y1,c_ in((5.2,5.7,-.25,-.0,C['柏油']),(5.70,RH,-.25,-.013,C['水沟']),(RH,KB,-.25,HK,C['路缘']),(KB,6.836,-.2,HK,C['走道']),(6.84,7.47,-.2,HK,C['走道']),(7.45,7.5,HK,.49,C['墙脚']),(7.5,7.7,-.25,1.4,'#d8cfbf'),(7.48,7.5,.49,1.4,C['墙板'])):a.add_patch(RC((x0,y0),x1-x0,y1-y0,fc=c_,ec='#444',lw=.9))
a.add_patch(RC((6.298,HK),.044,1.,fc=C['栏杆'],ec='#333'))
for h,r in((1,.032),(.66,.018),(.34,.018)):a.add_patch(Circle((6.32,HK+h),r,fc=C['栏杆'],ec='#333'))
a.add_patch(RC((6.25,HK),.14,.016,fc=C['栏杆'],ec='#333'));a.add_patch(RC((6.045,HK),.09,.03,fc=C['反光'],ec='#333'));a.add_patch(RC((5.73,-.02),.25,.014,fc=C['箅子'],ec='#333'))
dim(a,(5.7,-.38),(RH,-.38),'水沟 .30',fs=9);dim(a,(RH,-.52),(KB,-.52),'.18',fs=9);dim(a,(KB,-.38),(7.5,-.38),'盖板 .66 + .63',fs=9);dim(a,(5.5,0),(5.5,HK),'.14',fs=9);dim(a,(6.62,HK),(6.62,HK+1),'1.00');dim(a,(6.95,HK),(6.95,HK+.66),'.66');dim(a,(7.2,HK),(7.2,HK+.34),'.34');a.text(5.25,.6,'反光小灯 .11 × .09\n每 10 米',fontsize=10);a.plot([5.75,6.07],[.58,.18],color='#444',lw=.8);a.text(5.25,1.05,'扶手圆 ø.064，下面两根 ø.036\n柱子 .044 × .060',fontsize=10)
a.set_xlim(5.15,7.75);a.set_ylim(-.62,1.45);a.set_aspect('equal')
a=f.add_axes([.58,.42,.40,.50])
im=plt.imread('/home/user/tn/t/环林公路_2739/gd/图_灯很近.png');a.imshow(im);a.axis('off');a.set_title('灯（模型）',fontsize=11)
for i,(k,t_) in enumerate((('路边近看','路缘石、水沟、箅子'),('石头接墙板','洞口 6 米的石头接墙板'),('走道头','走道尽头的斜坡'))):a=f.add_axes([.03+.235*i,.07,.225,.30]);a.imshow(plt.imread(f'/home/user/tn/t/环林公路_2739/gd/图_{k}.png'));a.axis('off');a.set_title(t_,fontsize=11)
f.text(.75,.36,'''灯：壳 1.31 × .33 × .11，铁绿灰 #4b5a55
　发光的面 1.20 × .24，两个脚装在拱顶上
　电线从线槽沿墙上来
　中心离中线 6.62

盖板：每块 1.00 长，提手孔 .11 × .03
　缝 .008，边上圆角 .008
路缘石：每块 1.00，圆角 .022
箅子：.52 × .25，9 条

水沟比路边低约 .02，
路面排到这里，人和车都不会绊到''',va='top',fontsize=10.5,linespacing=1.55);save(f,'G-05_细部')
# 6 色号
US=[('石','洞口、翼墙、洞口头 6 米的石头（五种混着）'),('压顶','压顶、拱石、门边石、墩子帽'),('灰缝','石头中间的灰缝'),('墙板','洞里的墙板、凹洞里面'),('腰线','墙板上面的绿腰线'),('墙脚','墙脚'),('拱顶','拱顶'),('石圈','石圈、凹洞石框'),('柏油','洞里的路面'),('标线','标线'),('水沟','水沟'),('路缘','路缘石'),('走道','走道盖板'),('栏杆','栏杆'),('铁','灯壳、线槽、反光灯座'),('箅子','排水箅子、提手孔'),('消防','消防箱、灭火器'),('电话','电话箱'),('白','箱子上的白色零件'),('反光','路缘石上的反光小灯'),('玻璃','消防箱玻璃'),('草','盖土上的草'),('土','路边的土')]
f=sheet('G-06 色号（材质本身的颜色，sRGB，不是照片里吸出来的）');a=f.add_axes([.03,.04,.94,.89]);a.axis('off');a.set_xlim(0,2);a.set_ylim(12.2,-.2)
rows=['零件,用在哪里,色号']
for i,(k,u) in enumerate(US):
    v=C[k] if isinstance(C[k],list) else [C[k]];x,y=i//12,i%12
    for j,c_ in enumerate(v):a.add_patch(RC((x+.01+.30/len(v)*j,y+.1),.30/len(v),.75,fc=c_,ec='#888',lw=.6))
    a.text(x+.34,y+.32,f'{k}　{u}',fontsize=12,va='center');a.text(x+.34,y+.66,' '.join(v),fontsize=11,va='center',color='#444');rows.append(f'{k},{u},{" ".join(v)}')
a.add_patch(RC((1.01,11.1),.30,.75,fc='#fff0d4',ec='#888'));a.text(1.34,11.32,'灯光　洞里的灯',fontsize=12,va='center');a.text(1.34,11.66,'#fff0d4，亮度 1.25',fontsize=11,va='center',color='#444');rows.append('灯光,洞里的灯,#fff0d4')
open(O+'色号.csv','w',encoding='utf-8-sig').write('\n'.join(rows)+'\n');save(f,'G-06_色号')
with PdfPages(O+'环林公路隧道_图纸.pdf') as pd:
    for f in PG:pd.savefig(f,facecolor=f.get_facecolor())
