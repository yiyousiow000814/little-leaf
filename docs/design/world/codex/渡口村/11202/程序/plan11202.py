import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,glob
from matplotlib.patches import Rectangle as R,Polygon as Pg
from matplotlib import font_manager as fm
f=[p for p in fm.findSystemFonts() if 'CJK' in p or 'wqy' in p.lower()];fm.fontManager.addfont(f[0]);plt.rcParams['font.family']=fm.FontProperties(fname=f[0]).get_name();plt.rcParams['axes.unicode_minus']=False
O='/mnt/project-files/story/渡口村11202门前/图纸/';K='#2b2f36';RD='#c0392b'
def dim(a,x0,y0,x1,y1,t,off=.14):
    a.annotate('',(x0,y0),(x1,y1),arrowprops=dict(arrowstyle='<->',color=RD,lw=1));v=x0==x1;a.text((x0+x1)/2-(off if v else 0),(y0+y1)/2+(0 if v else off),t,color=RD,ha='center',va='center',fontsize=10.5,rotation=90 if v else 0,bbox=dict(fc='w',ec='none',pad=.6))
def note(a,x,y,t,tx,ty):a.annotate(t,(x,y),(tx,ty),fontsize=10.5,color=K,arrowprops=dict(arrowstyle='-',color='#777',lw=.8),ha='center',va='center',bbox=dict(fc='#fffbe9',ec='#bbb',pad=2))
# 1 平面
fig,a=plt.subplots(figsize=(17,11));a.set_aspect('equal');a.axis('off')
a.add_patch(R((-11.6,-7.6),20.6,1.57,fc='#b9bbbf'));a.add_patch(R((-11.6,-6.03),20.6,2.5,fc='#e2dccd'));a.add_patch(R((-5.8,-3.17),13.5,3.17,fc='#ece7da'));a.add_patch(R((-9.16,-3.17),3.36,5.75,fc='#ece7da'))
a.add_patch(R((1.02,-1.9),6.64,1.87,fc='#b5cf8a'));a.add_patch(R((-5.6,0),11.2,3.2,fc='#e9cf9f',ec=K));a.text(0,1.9,'11202 号住家（煮河鲜的一家）\n一楼地板 51.85',ha='center',fontsize=13)
a.add_patch(R((-9.1,-1.9),9.9,.17,fc='#4a5054'))
W='#b5a582'
for x,y,w,h in((-5.64,-3.51,4.74,.34),(.78,-3.51,6.88,.34),(-11.6,-3.51,2.03,.34),(7.65,-3.51,.36,6.7),(-9.39,-.16,.34,3.4),(-9.05,2.55,3.43,.34),(5.64,-.32,2.02,.34)):a.add_patch(R((x,y),w,h,fc=W,ec=K,lw=.7))
for x,w in((-9.34,.46),(-5.84,.46),(-.86,.40),(.74,.40)):a.add_patch(R((x-w/2,-3.34-w/2),w,w,fc='#97886a',ec=K))
a.add_patch(R((-9.1,-3.03),3.3,.07,fc='#93683f'));a.add_patch(R((-5.7,-3.03),3.3,.07,fc='none',ec='#93683f',ls='--'));a.text(-4.3,-2.72,'大门推开时停在墙后（虚线）',fontsize=9.5,ha='center')
a.plot([.53,.53],[-3.3,-2.16],color='#93683f',lw=4);a.add_patch(R((-.78,-1.25),1.52,1.25,fc='#d8ccb0',ec=K))
for k in range(5):a.add_patch(R((-.78-.28*(k+1),-1.25),.28,1.25,fc='#d8ccb0',ec=K))
a.plot([-2.1,.67,.67],[-1.18,-1.18,-.05],color='#3f474d',lw=2.5);a.add_patch(R((-.52,-.06),1.0,.12,fc='#35606a'))
a.annotate('',(-2.5,-.6),(-6.6,-1.4),arrowprops=dict(arrowstyle='-|>',color='#2874a6',lw=2));a.annotate('',(-2.45,-.85),(-.1,-3.0),arrowprops=dict(arrowstyle='-|>',color='#2874a6',lw=2,connectionstyle='arc3,rad=-.35'))
dim(a,-9.11,-4.0,-6.07,-4.0,'大门净宽 3.04');dim(a,-.66,-4.0,.54,-4.0,'小门净宽 1.20');dim(a,-.78,.35,.74,.35,'平台 1.52');dim(a,-2.18,.35,-.78,.35,'5×0.28＝1.40');dim(a,1.35,-1.25,1.35,0,'1.25');dim(a,-1.9,-3.17,-1.9,-1.9,'1.27');dim(a,-5.6,.75,-2.18,.75,'脚前空地 3.42');dim(a,8.5,-6.03,8.5,-3.51,'人行道 2.52')
a.text(-7.5,.3,'车位 3.4 宽\n地面 50.83',ha='center',fontsize=11);a.text(4.4,-1.0,'草地，长凳靠墙',ha='center',fontsize=11);a.text(1.5,-5.0,'人行道 50.92，石板 0.66×0.53，接缝跟路平行、一条直线',ha='center',fontsize=11);a.text(0,-6.95,'马路边 50.80',ha='center',fontsize=11);a.text(-7.58,-5.75,'车进出处路沿放低，\n离路面 3.5 厘米',ha='center',fontsize=9.5)
note(a,-8,-1.81,'铁箅排水沟 0.17，长 9.9',-10.5,-1.3);note(a,-10.6,-3.34,'墙一直砌到门柱，不要黑铁板',-10.3,-4.7)
a.set_xlim(-12,9.2);a.set_ylim(-7.7,3.5);a.set_title('渡口村 11202 门前：平面（单位米；下面是马路，图上方是屋里）   蓝箭头＝人怎么走到门口',fontsize=15);fig.savefig(O+'1_平面.png',dpi=130,bbox_inches='tight')
# 2 立面和剖面
fig,(a,b)=plt.subplots(2,1,figsize=(17,15),height_ratios=[1.25,1]);a.set_aspect('equal');a.axis('off');b.set_aspect('equal');b.axis('off')
a.add_patch(R((-5.6,-1.02),11.2,1.12,fc='#c0b08c',ec=K));a.add_patch(R((-5.6,.10),11.2,5.25,fc='#d6b985',ec=K));a.add_patch(Pg([(-5.82,4.93),(5.82,4.93),(5.82,10.65),(-5.82,10.65)],fc='#c06c54',ec=K));T='#6f4b35'
for z,h in((.12,.16),(2.70,.20),(5.08,.16)):a.add_patch(R((-5.6,z),11.2,h,fc=T))
for x in(-5.52,-4.485,-3.115,-.75,.71,3.015,4.385,5.52):a.add_patch(R((x-.075,.28),.15,2.42,fc=T))
for c,z,h in((-3.8,.95,1.1),(3.7,.95,1.1),(-3.8,3.5,1.04),(-.05,3.5,1.04),(3.7,3.5,1.04)):a.add_patch(R((c-.475,z),.95,h,fc='#dfe8ee',ec='#fff',lw=4))
a.add_patch(R((-.52,0),1.0,2.5,fc='#35606a',ec='#d6ccb4',lw=5));a.add_patch(R((-.78,-1.02),1.52,1.0,fc='#ab9b78',ec=K))
for k in range(5):a.add_patch(R((-.78-.28*(k+1),-1.02),.28,1.02-.17*(k+1)+0,fc='#ab9b78',ec=K))
a.plot([-2.3,-.78,.67],[-.1,.92,.92],color='#3f474d',lw=2.5)
a.plot([-9.5,8],[-.93,-.93],color=K,lw=1)
for s,t in((-5.64,-.9),(.78,7.66)):a.add_patch(R((s,-.93),t-s,1.13,fc='none',ec=RD,ls='--',lw=1.3))
for x,w,h in((-9.34,.46,1.48),(-5.84,.46,1.48),(-.86,.4,1.25),(.74,.4,1.25)):a.add_patch(R((x-w/2,-.93),w,h,fc='#bba985',ec=K))
a.add_patch(R((-9.1,-.87),3.05,1.22,fc='#93683f',ec=K));a.text(-7.57,-.25,'推拉大门 高 1.22',ha='center',color='w',fontsize=10.5)
dim(a,6.4,-1.02,6.4,0,'1.02');dim(a,6.4,0,6.4,2.75,'2.75');dim(a,6.4,2.75,6.4,5.35,'2.60');dim(a,7.3,5.35,7.3,10.65,'5.30');dim(a,-10.0,-.93,-10.0,.65,'门柱 1.58');dim(a,8.0,-.93,8.0,.20,'矮墙 1.13');dim(a,-3.1,0,-3.1,.95,'.95')
a.text(1.9,-1.35,'红色虚线＝前面的矮墙（画成透明，才看得到台阶）',fontsize=10.5,color=RD);a.set_xlim(-10.8,8.6);a.set_ylim(-1.6,10.9);a.set_title('2A 正面（从街上看；高度从一楼地板 51.85 算起）',fontsize=15)
b.add_patch(Pg([(-7.4,-1.05),(-6.03,-1.05),(-6.03,-.95),(-3.2,-.93),(-2.6,-.93),(-1.9,-1.02),(0,-1.02),(0,-1.5),(-7.4,-1.5)],fc='#ddd5c2',ec=K));b.add_patch(R((-3.51,-.93),.34,1.13,fc='#bba985',ec=K));b.add_patch(R((-1.25,-1.02),1.25,1.0,fc='#ab9b78',ec=K));b.add_patch(R((-1.28,-.065),1.28,.065,fc='#cbbfa3',ec=K))
b.add_patch(R((0,-1.5),.4,1.5,fc='#c0b08c',ec=K));b.add_patch(R((.165,0),.06,2.18,fc='#35606a'));b.add_patch(R((0,2.5),.4,.9,fc='#d6b985',ec=K));b.add_patch(R((.4,-.15),2.6,.15,fc='#b98f64',ec=K));b.text(1.7,.25,'屋里 51.85，进门不用再上台阶\n旧的门里 6 级台阶拿掉',ha='center',fontsize=11);b.plot([-1.18,-1.18],[0,.92],color='#3f474d',lw=3)
b.add_patch(R((-1.9,-1.08),.17,.07,fc='#2c3033'));note(b,-1.81,-1.02,'排水沟：院子比人行道低 9 厘米，\n雨水停在沟里，不流到墙脚',-2.3,.95);dim(b,-1.25,.25,0,.25,'1.25');dim(b,-3.17,-.45,-1.25,-.45,'走道 1.92');dim(b,-.35,-1.02,-.35,-.07,'6 级，每级 .17');dim(b,-.9,0,-.9,.92,'栏杆 .92')
for x,z,t in((-6.8,-1.05,'马路 50.80'),(-4.8,-.93,'人行道 50.92'),(-2.9,-.93,'平 50.92'),(-.7,-1.25,'50.83')):b.text(x,z+.08,t,ha='center',fontsize=10.5)
b.set_xlim(-7.5,3.1);b.set_ylim(-1.6,2.9);b.set_title('2B 从马路到屋里切一刀（门和平台的位置；矮墙照旁边那一段画）',fontsize=15);fig.savefig(O+'2_正面和剖面.png',dpi=120,bbox_inches='tight')
