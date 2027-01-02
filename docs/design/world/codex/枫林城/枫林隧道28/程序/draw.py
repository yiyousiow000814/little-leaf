"""图纸：从同一份尺寸画出来（lay.py、尺寸和位置.json），正面用 Godot 正投影。python3 draw.py"""
from lay import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon as MP
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams['font.family']='WenQuanYi Zen Hei';plt.rcParams['axes.unicode_minus']=False
import os;O='/tmp/tn/pkg/图纸/';os.makedirs(O,exist_ok=True);Q=json.load(open('/tmp/tn/out/尺寸和位置.json'));LA=json.load(open('/tmp/tn/out/灯.json'))['灯'];PG=[]
def sheet(t,w=16.5,h=11.7):f=plt.figure(figsize=(w,h),facecolor='#fbfaf6');f.text(.03,.965,t,fontsize=17,weight='bold');f.text(.97,.968,'枫林隧道 28　单位：米　高度是海拔，+ 号开头的是比轨面高多少',fontsize=10,ha='right',color='#555');return f
def dim(a,p,q,t,o=0,c='#1f4e79',fs=10):
    p,q=np.array(p,float),np.array(q,float);d=q-p;n=np.array([-d[1],d[0]])/np.hypot(*d)*o;p2,q2=p+n,q+n;a.annotate('',p2,q2,arrowprops=dict(arrowstyle='<->',color=c,lw=1));
    if o:a.plot(*zip(p,p2),color=c,lw=.5);a.plot(*zip(q,q2),color=c,lw=.5)
    r=np.degrees(np.arctan2(d[1],d[0]));r=r-180 if r>90 else r+180 if r<-90 else r;m=(p2+q2)/2;a.text(*m,t,ha='center',va='bottom',rotation=r,rotation_mode='anchor',fontsize=fs,color=c,bbox=dict(fc='#fbfaf6',ec='none',alpha=.75,pad=.6))
def save(f,n):f.savefig(O+n+'.png',dpi=130,facecolor=f.get_facecolor());PG.append(f)
# 1 平面
f=sheet('T-01 总平面（上北下南，跟地图一样）');a=f.add_axes([.04,.05,.93,.88]);G=np.where(ins,np.nan,GZ_);G[~sh.contains_xy(PATCH,X,Y)]=np.nan;a.contourf(X,Y,G,np.arange(9.5,24.5,.5),cmap='YlGn_r',alpha=.55);c=a.contour(X,Y,G,np.arange(10,25,1),colors='#6b7a45',linewidths=.6);a.clabel(c,fontsize=7,fmt='%d')
a.fill(*river.intersection(PATCH).exterior.xy,color='#8fc3cc',alpha=.7);a.plot(*PATCH.exterior.xy,'--',color='#b03020',lw=1.5)
for k,v in Q['轨道中线'].items():v=np.array(v);a.plot(v[:,0],v[:,1],color='#222',lw=1.6)
for n_,p in(('西岸洞口',W),('东岸洞口',E)):
    c=np.array([p.xy(p.a-.43,.25),p.xy(p.b+.43,.25),p.xy(p.b+.43,-.9),p.xy(p.a-.43,-.9)]);a.fill(*c.T,color='#8a7f6c');a.text(*p.xy((p.a+p.b)/2,-2.2),n_,rotation=-80,ha='center',va='center',fontsize=11,weight='bold')
for w in WG:a.plot(*zip(w['o'],w['tip']),color='#8a7f6c',lw=5,solid_capstyle='butt');a.annotate(f"翼墙尖 ({w['tip'][0]:.1f}, {w['tip'][1]:.1f})\n墙顶 {w['z1']:.2f}",w['tip'],xytext=w['tip']+w['u']*3+[-3,4 if w['tip'][1]>7215 else -5],fontsize=8,arrowprops=dict(arrowstyle='-',lw=.5))
for v in Q['小路']:v=np.array(v);a.plot(v[:,0],v[:,1],color='#c49a62',lw=8,alpha=.8);a.text(*v[len(v)//2],' 小路宽 2.1',fontsize=8)
for l in LA:a.plot(l['位置'][0],l['位置'][2],'o',color='#f2a93b',ms=6,mec='#7a4a00')
for p in Q['电线杆']:a.plot(p[0],p[1],'s',color='#2e6b57',ms=8);a.text(p[0]+.8,p[1]-.8,f'电线杆 ({p[0]}, {p[1]})',fontsize=8,color='#2e6b57')
a.text(24992,7252.5,'红虚线：整块换掉的范围（挖掉老地面的范围.json）',color='#b03020',fontsize=10);a.text(25012,7239,'枫川\n河床在隧道上面垫高到 16.98',fontsize=9,ha='center');a.text(25062,7204.3,'眠风环线（隧27 的东头，接长 4.2 米）',fontsize=9);a.text(25066,7213.3,'下行线（隧28）',fontsize=9);a.plot([],[],'o',color='#f2a93b',label=f'洞里的灯 {len(LA)} 盏');a.legend(loc='lower right',fontsize=10)
a.set_xlim(PX0-2,PX1+2);a.set_ylim(7258,7173);a.set_aspect('equal');a.grid(alpha=.25);a.set_xlabel('地图 x');a.set_ylabel('地图 y');save(f,'T-01_总平面')
# 2、3 正面
for i,(k,p,hw) in enumerate((('东岸洞口',E,17.5),('西岸洞口',W,13.5))):
    f=sheet(f'T-0{i+2} {k}正面（正投影，地面以下的石头也画出来）');a=f.add_axes([.04,.07,.93,.86]);im=plt.imread(f'/tmp/tn/gd/图_正面_{k}.png');hh=hw*9/16;a.imshow(im,extent=[-hw,hw,14.2-hh,14.2+hh]);r=p.rail;s=-1
    cs=[-c[0] for c in p.cs];L_=-p.b;R_=-p.a;y0=14.2-hh
    for c,(ss_,rl) in zip(cs,p.cs):
        a.plot([c-2.6,c+2.6],[rl,rl],color='#c0392b',lw=1.2);a.text(c,rl+.1,f'轨面 {rl:.2f}',ha='center',fontsize=10,color='#c0392b',bbox=dict(fc='#fbfaf6',ec='none',alpha=.85,pad=1));dim(a,(c-2.6,rl+1.1),(c+2.6,rl+1.1),'5.20');dim(a,(c+.9,rl),(c+.9,rl+6.4),'轨面到洞顶 6.40');a.plot([c-2.6,c+2.6],[rl+3.8]*2,':',color='#1f4e79',lw=.8);a.text(c-2.5,rl+3.85,'起拱 +3.80',fontsize=8,color='#1f4e79')
    dim(a,(L_,COP+2.0),(R_,COP+2.0),f'两头墩子中心 {R_-L_:.2f}');a.axhline(COP,color='#1f4e79',lw=.6,ls='--');a.text(hw-.2,COP+.06,f'压顶顶 {COP:.2f}',ha='right',fontsize=10,color='#1f4e79')
    if len(cs)>1:dim(a,(min(cs),y0+1.6),(max(cs),y0+1.6),f'两条轨道中心 {max(cs)-min(cs):.2f}')
    dim(a,(R_-.43,COP+1.4),(R_+.43,COP+1.4),'.86',fs=9);a.text(-hw+.3,y0+.6,f'墙面中心在地图 ({p.c[0]:.2f}, {p.c[1]:.2f})，墙面朝外的方向 ({p.o[0]:.4f}, {p.o[1]:.4f})；墙厚 .90。石层高 .46，长 .62–1.20，缝 11 毫米，棱边倒 16 毫米；拱石 17 块，宽 .62，中间那块高 .79；转角石 .46 和 .66 交替。',fontsize=10)
    a.set_xlim(-hw,hw);a.set_ylim(y0,14.2+hh);a.set_xlabel('从洞口中心往两边');a.set_ylabel('海拔');save(f,f'T-0{i+2}_{k}正面')
# 4 洞身断面
f=sheet('T-04 洞身断面和零件位置（下行线；环线左右对调）');a=f.add_axes([.04,.06,.56,.87]);t=np.linspace(0,np.pi,60);ou=3.0
a.add_patch(MP(np.r_[[(ou,-.95)],np.c_[ou*np.cos(t),3.8+ou*np.sin(t)],[(-ou,-.95)]],fc='#d8cfbf',ec='k'));a.add_patch(MP(np.r_[[(2.6,-.58)],np.c_[2.6*np.cos(t),3.8+2.6*np.sin(t)],[(-2.6,-.58)]],fc='#fbfaf6',ec='k'));a.plot(np.r_[2.525,2.525*np.cos(t),-2.525],np.r_[-.02,3.8+2.525*np.sin(t),-.02],'--',color='#888',lw=.8)
a.add_patch(MP([(-1.9,-.60),(-1.42,-.235),(1.42,-.235),(1.9,-.60)],fc='#b9ad9c',ec='k'));a.add_patch(Rectangle((-1.3,-.38),2.6,.21,fc='#b9b4a8',ec='k'))
for q in(-.72,.72):a.add_patch(Rectangle((q-.07,-.17),.14,.012,fc='#4f4b4c'));a.add_patch(Rectangle((q-.01,-.16),.02,.11,fc='#4f4b4c'));a.add_patch(Rectangle((q-.036,-.05),.072,.05,fc='#4f4b4c'))
for x0,x1,z1,h,n in((2.02,2.56,-.34,.08,'水沟盖板'),(-2.585,-1.98,-.02,.09,'走道')):a.add_patch(Rectangle((x0,z1-h),x1-x0,h,fc='#cfcabf',ec='k'));b=x0 if x0>0 else x1-.12;a.add_patch(Rectangle((b,-.6),.12,z1-h+.6,fc='#a8a297',ec='k'))
a.plot(0,5.1,'ko',ms=4);a.plot([0,0],[5.13,6.4],color='#5f7568',lw=2);a.text(.1,5.0,'接触线 +5.10',fontsize=10)
for s_ in(1,):a.add_patch(Rectangle((2.28,2.78),.14,.24,fc='#ffe0ac',ec='k'));a.plot([2.58,2.36],[3.05,3.05],'k');a.text(.0,3.0,'灯 +2.95，离墙 .22\n两边交错，每 10 米一盏',fontsize=10)
for h_ in(2.42,2.60,2.74):a.plot(-2.49,h_,'o',color='#3d3b3a',ms=6)
a.text(-2.35,2.5,'电缆三条\n+2.42 +2.60 +2.74',fontsize=10);a.add_patch(Rectangle((-3.4,-.02),.8,2.1,fc='none',ec='#1f4e79',ls='--'));a.text(-3.85,2.13,'避车洞\n宽1.6 深.8 高2.1',fontsize=9,color='#1f4e79')
dim(a,(-2.6,1.7),(2.6,1.7),'5.20');dim(a,(1.7,0),(1.7,6.4),'6.40');dim(a,(-.72,.35),(.72,.35),'1.44');dim(a,(-1.3,-1.25),(1.3,-1.25),'枕木 2.60 × .25 × .21，每 .75 一根');dim(a,(-1.9,-1.7),(1.9,-1.7),'道砟底 3.80，面 2.84');a.axhline(0,color='#c0392b',lw=.8);a.text(-3.7,.05,'轨面 0',color='#c0392b');a.set_xlim(-3.9,3.9);a.set_ylim(-2.1,7.1);a.set_aspect('equal');a.grid(alpha=.2)
a=f.add_axes([.64,.07,.33,.86]);a.axis('off');T=['洞身怎么做','· 石圈：每 4 米一圈，宽 .42，凸 .075','· 洞壁石纹：每 2.4 米 6 层，缝很淡（贴图 洞壁.png）','· 比轨面低：地面 .575，道砟面 .22，枕木面 .17','· 洞里和洞口外 .9 米内：混凝土枕木 #b9b4a8','  再往外：木枕木 #7a5a42，每根略歪一点点','· 接触线吊架每 12 米一个；洞里 +5.10，到杆子 +5.50','· 避车洞：下行线洞里 28 米处一个，在走道那边','','灯光（只在 枫林隧道28.gd 最上面改）','· 灯的颜色 #ffd08a，亮度 2.5','· 两灯中间的底光 线性 (.085, .076, .096)','· 墙、道砟、枕木、钢轨用同一个着色器，灯画在','  顶点的第二套 UV 里，所以远近一样亮','· 真的灯只照火车和人，不再照墙，不会重复亮','· 屏幕上量到：灯边的墙 148,117,77；','  两灯中间 86,71,55（要求不低于 38,35,32）','· 挡光壳：看不见，只投影子，太阳漏不进来','','灯的位置（地图 x，海拔，地图 y）']+[f"  {l['线'].split('_')[0]} {l['在洞里多远']:>5} 米：{l['位置'][0]:.2f}, {l['位置'][1]:.2f}, {l['位置'][2]:.2f}" for l in LA];a.text(0,1,'\n'.join(T),va='top',fontsize=10.5,linespacing=1.55);save(f,'T-04_洞身断面')
# 5 纵剖面
f=sheet('T-05 沿下行线的纵剖面：河底、洞顶、地面');a=f.add_axes([.05,.50,.92,.42]);v=np.array(Q['轨道中线']['下行线']);x=v[:,0];gz=top(v[:,0],v[:,1]);inr=sh.contains_xy(river,v[:,:2]);bz=bedf(v[:,0],v[:,1]);tn=(x>24990)&(x<25046);gg=np.where(inr,bz,gz);a.fill_between(x[tn],v[tn,2]+6.8,gg[tn],color='#b9a77f',alpha=.7);a.fill_between(x,8,np.where(tn,v[:,2]-.6,np.minimum(gz,v[:,2]-.55)),color='#b9a77f',alpha=.7);a.fill_between(x[tn],v[tn,2]+6.4,v[tn,2]+6.8,color='#8a7f6c');a.fill_between(x[inr],bz[inr],waterz(v[inr,1]),color='#8fc3cc');a.plot(x,v[:,2],color='#c0392b',lw=1.5)
for xx in(24950,24970,24990,25010,25030,25046,25060,25080,25098):q=at(S,min(xx,25099))[0];a.text(xx,q[2]-.9,f'{q[2]:.2f}',fontsize=9,ha='center',color='#c0392b')
for xx in(24990,25046):a.plot([xx]*2,[9.5,COP],color='#555',lw=3)
a.text(25017,17.75,'水面 17.7',ha='center',fontsize=10);a.text(25017,15.6,'河床 16.98，洞顶上面盖 .2–.3 的石头',ha='center',fontsize=9);a.text(25017,13,'洞身：河底下面，长 56 米',ha='center',fontsize=11);a.text(24996,18.9,'河岸小路 18.4',fontsize=9,ha='center');a.text(25039,18.9,'河岸小路 18.4',fontsize=9,ha='center');a.set_ylim(8,21);a.set_xlim(24946,25102);a.grid(alpha=.3);a.set_ylabel('海拔');a.set_xlabel('地图 x（红线：轨面高）')
for j,(xx,T,n_) in enumerate(((24972,S,'西岸路堑 x = 24972'),(25065,S,'东岸路堑 x = 25065'))):
    a=f.add_axes([.05+.48*j,.07,.44,.34]);y=np.linspace(7195,7245,300) if j==0 else np.linspace(7182,7240,300);z=top(np.full(300,float(xx)),y);a.fill_between(y,8,z,color='#b9a77f',alpha=.7);a.plot(y,z,color='#5a7a35',lw=2);a.plot(y,hm(np.full(300,float(xx)),y),'--',color='#999',lw=1)
    for tt in((S,A) if j==0 else(R,S)):
        q=at(tt,xx)[0];a.plot(q[1],q[2],'s',color='#c0392b');a.text(q[1],q[2]+.5,f'{q[2]:.2f}',ha='right' if tt is(S if j==0 else R) else 'left',fontsize=9,color='#c0392b')
    a.set_title(n_+'（虚线是地图里的老地面，实线是整平后的坡，约 1:1.25）',fontsize=10);a.set_ylim(8,24);a.set_aspect('equal');a.grid(alpha=.3);a.set_xlabel('地图 y')
save(f,'T-05_纵剖面和路堑')
# 6 细部
f=sheet('T-06 细部：翼墙、护岸、水沟、栏杆、灯')
a=f.add_axes([.04,.54,.44,.38]);w=WG[2];g0=float(frt(*(w['o']+w['n']*.1)));L_=w['L'];a.add_patch(MP([(0,g0-.55),(L_,g0-.2),(L_,w['z1']-.1),(0,w['z0']-.1)],fc='#d8cfbf',ec='k'));a.plot([0,L_],[g0,float(frt(*w['tip']))],color='#8a6d3b',lw=2);a.add_patch(Rectangle((L_-.36,g0-1),.72,w['z1']+.28-g0+1,fc='#cfc8ba',ec='k'));a.plot([0,L_],[w['z0']+.06,w['z1']+.06],color='k',lw=5);dim(a,(0,g0-.9),(L_,g0-.9),f'{L_:.2f}');a.text(.3,w['z0']+.35,f"墙顶 {w['z0']:.2f}");a.text(L_+.5-.3,w['z1']+.5,f"墙顶 {w['z1']:.2f}\n尖上一个方石墩 .72×.80");a.text(2.2,12.6,'石头一层一层平放，\n顶上斜的地方切合身；\n墙脚埋进土里 .55',fontsize=10);a.set_title('翼墙（东岸北边这一片；四片的起点、终点、高度在 尺寸和位置.json）',fontsize=10);a.set_xlim(-.5,14);a.set_ylim(8.8,19.3);a.set_aspect('equal')
a=f.add_axes([.52,.54,.22,.38]);a.add_patch(Rectangle((0,-1),.4,1.56,fc='#cfc8ba',ec='k'));a.add_patch(Rectangle((-.06,.56),.60,.20,fc='#ddd6c8',ec='k'));a.fill_between([-1.6,0],-1.5,0,color='#8fc3cc',alpha=.8);a.fill_between([.4,2],-1,.72,color='#8ba558',alpha=.7);a.text(-1.5,.08,'水面');dim(a,(-.35,0),(-.35,.76),'.76');a.text(.5,1.0,'护岸：石层 .39，\n压顶 .60 × .20，\n长 1.0–1.5',fontsize=9);a.set_xlim(-1.7,2);a.set_ylim(-1.3,1.7);a.set_aspect('equal');a.set_title('护岸',fontsize=10)
a=f.add_axes([.77,.54,.21,.38])
for e in(-1,1):a.add_patch(Rectangle((e*.25-.08,-.245),.16,.29,fc='#c2b9a9',ec='k'))
a.add_patch(Rectangle((-.18,-.29),.36,.04,fc='#8f887c',ec='k'));a.fill_between([-.17,.17],-.25,-.215,color='#74837a');a.plot([-.6,-.33],[0,0],color='#8a6d3b',lw=2);a.plot([.33,.6],[0,0],color='#8a6d3b',lw=2);dim(a,(-.17,.10),(.17,.10),'.34');a.set_xlim(-.6,.6);a.set_ylim(-.45,.4);a.set_aspect('equal');a.set_title('洞外排水沟：中心离轨道 2.29，\n出洞 7 米慢慢让到 3.54',fontsize=10)
a=f.add_axes([.04,.06,.50,.40])
for x0 in(0,2.2):a.add_patch(Rectangle((x0-.032,-.1),.064,1.16,fc='#8c4a3c'));a.add_patch(Rectangle((x0-.044,1.10),.088,.036,fc='#8c4a3c'));a.add_patch(Rectangle((x0-.13,-.11),.26,.18,fc='#ddd6c8',ec='k'))
for z_,t_ in((1.06,.034),(.91,.024),(.13,.026)):a.add_patch(Rectangle((0,z_-t_/2),2.2,t_,fc='#8c4a3c'))
for k in range(1,16):a.plot([2.2*k/16]*2,[.13,.91],color='#8c4a3c',lw=1.6)
dim(a,(0,-.25),(2.2,-.25),'约 2.20');dim(a,(-.3,0),(-.3,1.08),'1.08');a.text(2.45,.45,'立柱 64×64 毫米\n扶手 52×34，离地 1.06\n竖条直径 17，\n中心每 135–138 一根\n铁 #8c4a3c',fontsize=10);a.set_xlim(-.6,3.6);a.set_ylim(-.5,1.3);a.set_aspect('equal');a.set_title('栏杆（两岸连着洞口顶和小路，一直到看台）',fontsize=10)
a=f.add_axes([.60,.06,.37,.40]);a.add_patch(Rectangle((0,-.17),.04,.34,fc='#4a4744'));a.add_patch(Rectangle((.0,.083),.22,.035,fc='#4a4744'));a.add_patch(MP([(.135,.06),(.305,.06),(.305,.09),(.27,.115),(.24,.13),(.20,.13),(.17,.115),(.135,.09)],fc='#4a4744'));a.add_patch(MP([(.175,-.17),(.265,-.17),(.282,-.155),(.282,.045),(.275,.06),(.165,.06),(.158,.045),(.158,-.155)],fc='#ffe0ac',ec='k'));a.add_patch(Rectangle((.15,-.19),.14,.02,fc='#4a4744'))
for x0 in(.148,.22,.292):a.plot([x0]*2,[-.18,.07],color='#4a4744',lw=2)
dim(a,(0,-.27),(.22,-.27),'.22');dim(a,(.40,-.19),(.40,.13),'.32');a.set_xlim(-.1,.75);a.set_ylim(-.33,.25);a.set_aspect('equal');a.set_title('洞里的灯（左边是墙）',fontsize=10);save(f,'T-06_细部')
with PdfPages(O+'枫林隧道28_图纸.pdf') as p:[p.savefig(f,facecolor=f.get_facecolor()) for f in PG]
