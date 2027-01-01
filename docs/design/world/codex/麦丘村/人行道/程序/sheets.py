# 人行道图纸：A3 横，尺寸从同一份数据来
import pickle,json,math,numpy as np,shapely,shapely.ops,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon as PG,Rectangle as RC
from matplotlib.collections import PatchCollection
from matplotlib.backends.backend_pdf import PdfPages
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc');plt.rcParams['font.family']='WenQuanYi Zen Hei';plt.rcParams['axes.unicode_minus']=False
import os;OUT='/tmp/pv/sheets';os.makedirs(OUT,exist_ok=True)
D=pickle.load(open('/tmp/pv/all.pkl','rb'));N=json.load(open('/tmp/pv/out/count.json'));INK='#3a352c';RED='#b8432f'
SL=['#d1c8b2','#c9bfa8','#cfc3a6','#c0b69f'];KC,DC,JC,YC,IC,RC_='#cdc4b0','#a89c82','#94886f','#d9b65a','#4d4f52','#a5a09a'
pdf=PdfPages(OUT+'/人行道_图纸.pdf')
def sheet(no,t,sub):
    f=plt.figure(figsize=(16.54,11.69),facecolor='#fffdf7');f.text(.03,.955,f'{no}  {t}',fontsize=21,color=INK);f.text(.03,.93,sub,fontsize=10.5,color='#6a6252');f.text(.97,.955,'Little Leaf 麦丘村人行道 第 1 版',fontsize=10.5,ha='right',color='#6a6252');return f
def done(f,n):f.savefig(f'{OUT}/{n}.png',dpi=130);pdf.savefig(f);plt.close(f)
def polys(g):return [] if g.is_empty else [q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon']
def fill(a,g,c,ec=None,lw=.3,z=1):
    for q in polys(g):
        p=matplotlib.path.Path.make_compound_path(*[matplotlib.path.Path(np.array(r.coords)) for r in [q.exterior,*q.interiors]]);a.add_patch(matplotlib.patches.PathPatch(p,fc=c,ec=ec or 'none',lw=lw,zorder=z))
def slabs(a,B,lw=.5):
    r=np.random.default_rng(3);b=shapely.box(*B)
    for g in D['G']:
        if g.intersects(b):fill(a,g,SL[r.integers(4)],JC,lw,3)
    for g in D['T']:fill(a,g,YC,JC,lw,3)
def setup(a,B):
    a.set_xlim(B[0],B[2]);a.set_ylim(B[3],B[1]);a.set_aspect('equal');a.set_xticks([]);a.set_yticks([]);[s.set_color('#b8ae98') for s in a.spines.values()];a.set_facecolor('#eef0e2')
def dim(a,p,q,t,o=(0,0),fs=9,c=INK):
    p,q=np.array(p,float),np.array(q,float);a.annotate('',p,q,arrowprops=dict(arrowstyle='<->',color=c,lw=.8),zorder=9);m=(p+q)/2+np.array(o);a.text(*m,t,fontsize=fs,color=c,ha='center',va='center',zorder=10,bbox=dict(fc='#fffdf7',ec='none',pad=.8,alpha=.9))
# P-01 全村
B=D['WK'].union(D['RD']).intersection(D['WK'].buffer(25)).bounds
f=sheet('P-01','全村平面',f"石板 {N['石板']:,} 块，{N['面积']:,} 平方米；路缘石 {N['路缘石']:,} 块，共 {N['路缘米']:,} 米；排水石 {N['排水石']:,} 块；落水篦 {N['落水篦']} 个；降下来的路口 {N['降口']} 个。坐标是地图坐标（米），北在上。")
a=f.add_axes([.03,.04,.94,.87]);setup(a,(B[0],B[1],B[2],B[3]));fill(a,D['RD'],RC_);fill(a,D['WK'],'#d8cfb8',JC,.4,2)
for g,w in D['DK']:a.plot(*g.xy,color=RED,lw=2.4,zorder=5)
for L,g in zip(D['K'],D['GR']):
    for s in g:p=L.interpolate(s);a.plot(p.x,p.y,'s',ms=3.2,color='#1f2326',zorder=6)
for g in D['T']:fill(a,g.buffer(.4),YC,INK,.4,6)
for x in range(7150,7700,50):a.axvline(x,color='#9a927f',lw=.3,zorder=0);a.text(x,B[1]+3,str(x),fontsize=7,color='#6a6252',ha='center')
for y in range(8450,8800,50):a.axhline(y,color='#9a927f',lw=.3,zorder=0);a.text(B[0]+1,y,str(y),fontsize=7,color='#6a6252',va='center')
H={'11090':(7270.4,8508.7),'11082':(7290.7,8530.9)}
for k,p in H.items():a.text(*p,k,fontsize=9,ha='center',color=INK,zorder=8)
a.legend(handles=[plt.Line2D([],[],color=RED,lw=3,label='降下来的路缘（车门口、过街处）'),plt.Line2D([],[],marker='s',ls='',color='#1f2326',ms=5,label='落水篦'),RC((0,0),1,1,fc=YC,label='盲道'),RC((0,0),1,1,fc='#d8cfb8',label='石板人行道')],loc='lower right',fontsize=10,framealpha=.95);done(f,'P-01_全村平面')
# P-02 铺法近看
f=sheet('P-02','铺法近看：11082 和 11090 门前','每条街沿着路缘一行一行铺，接缝错开，没有碎石条。靠墙那一行吃掉宽窄的变化。')
a=f.add_axes([.03,.04,.94,.87]);B=(7266,8507.5,7296,8530.5);setup(a,B);fill(a,D['RD'],RC_);fill(a,D['WK'],JC,None,0,2);slabs(a,B,.6)
KB=shapely.union_all(D['K']);b=shapely.box(*B);fill(a,KB.buffer(.17).intersection(D['WK']).intersection(b),KC,JC,.5,4);fill(a,KB.buffer(.34,cap_style=2).difference(D['WK']).intersection(D['RD'].buffer(.3)).intersection(b),DC,JC,.5,4)
for L,g in zip(D['K'],D['GR']):
    for s in g:
        q=shapely.ops.substring(L,s-.25,s+.25).buffer(.34,cap_style=2).difference(D['WK']);fill(a,q.intersection(b),IC,INK,.5,6)
for g,w in D['DK']:
    if g.intersects(b):a.plot(*g.intersection(b).xy,color=RED,lw=3,zorder=7);c=g.interpolate(.5,normalized=True);a.annotate(f'降口 宽 {2*w:.2f} 米，前沿高 20 毫米',(c.x,c.y),xytext=(34,-26),textcoords='offset points',fontsize=9,color=RED,arrowprops=dict(arrowstyle='-',color=RED,lw=.7),zorder=12,bbox=dict(fc='#fffdf7',ec='none',pad=1))
done(f,'P-02_铺法近看')
# P-03 剖面
f=sheet('P-03','标准剖面和降口剖面','高度都从路面算起，路面高度跟游戏现在的路一样。单位毫米。')
a=f.add_axes([.03,.5,.94,.41]);a.set_xlim(-900,2450);a.set_ylim(-330,330);a.set_aspect('equal');a.axis('off')
def rr(a,x,y,w,h,c,r=10,z=3):a.add_patch(matplotlib.patches.FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f'round,pad={r},rounding_size={r}',fc=c,ec=INK,lw=.8,zorder=z))
a.add_patch(RC((-900,-120),900,120,fc=RC_,ec=INK,lw=.6));a.add_patch(RC((170,-170),1850,284,fc='#b9ae95',ec='none',zorder=1))
rr(a,-340,-40,165,56,DC,8);rr(a,-170,-40,165,60,DC,8);rr(a,0,-170,170,300,KC,16)
x=177
for w in(596,626,596):rr(a,x,85,w-9,45,SL[0],10);x+=w
dim(a,(-340,-90),(-175,-90),'170',(0,-24));dim(a,(-170,-90),(0,-90),'170',(0,-24));dim(a,(0,-215),(170,-215),'170',(0,-26));dim(a,(177,210),(773,210),'600',(0,26));dim(a,(773,210),(1399,210),'630',(0,26));dim(a,(1399,210),(1995,210),'600 左右',(0,26));dim(a,(0,285),(2000,285),'人行道宽：巷子 2000，南线公路 3000（五行）',(0,24));dim(a,(-30,0),(-30,130),'130',(-45,0))
for x,y,tx,x2,y2 in((-600,0,'柏油路面 #a5a09a',-700,90),(-250,16,'排水石，两行，长 190 到 270，高出路面 16 到 21',-760,180),(85,130,'路缘石 #cdc4b0，长 820 到 1060，深 300，棱边圆角 18',190,-285),(1100,108,'石板，长 620 到 1150，接缝约 11，棱边圆角 11，四角磨圆 18，每块高低差不到 4',900,-60),(1500,80,'接缝灰浆 #94886f，低 16 以上',1500,-130),(2000,60,'靠墙的外沿往下 260，不会露缝',1850,-230)):a.annotate(tx,(x,y),xytext=(x2,y2),fontsize=9.5,color=INK,arrowprops=dict(arrowstyle='-',color=INK,lw=.6),zorder=12,bbox=dict(fc='#fffdf7',ec='none',pad=1))
a=f.add_axes([.03,.05,.94,.41]);a.set_xlim(-900,2450);a.set_ylim(-330,330);a.set_aspect('equal');a.axis('off')
a.add_patch(RC((-900,-120),900,120,fc=RC_,ec=INK,lw=.6));a.add_patch(PG([(0,-170),(2000,-170),(2000,85),(1700,85),(0,-25)],fc='#b9ae95',ec='none',zorder=1));rr(a,-340,-40,165,56,DC,8);rr(a,-170,-40,165,60,DC,8);a.add_patch(PG([(0,-280),(170,-280),(170,28),(14,20),(0,8)],fc=KC,ec=INK,lw=.8,zorder=3))
h=lambda x:20+110*min(max((x-50)/1700,0),1);x=177
for w in(596,626,596):a.add_patch(PG([(x,h(x)-45),(x+w-9,h(x+w)-45),(x+w-9,h(x+w)),(x,h(x))],fc=SL[1],ec=INK,lw=.8,zorder=3));x+=w
dim(a,(-60,0),(-60,20),'20',(-50,30),c=RED);dim(a,(50,200),(1750,200),'1700 里升到大门的高度，一半的路口在 7% 以下，最陡的 7 个 15% 到 20%',(0,26));a.annotate('大门或车位的地，接平，差不到 20',(1990,130),xytext=(1750,280),fontsize=9.5,color=INK,arrowprops=dict(arrowstyle='-',color=INK,lw=.6));a.text(-880,290,'降口剖面（车门口、过街处）',fontsize=13,color=INK);a.text(300,-240,'沿着街：开口两边各用 700 慢慢升回 130。开口宽 = 大门净宽 + 700，过街处 2500。',fontsize=10.5,color=INK)
f.text(.035,.9,'标准剖面',fontsize=13,color=INK);done(f,'P-03_剖面')
# P-04 细部
f=sheet('P-04','过街处、落水篦和色号','颜色是材质自己的颜色（sRGB），不是从晒到太阳的图上取的。每块石头再轻轻深浅 5%。')
T=D['T'][0];c=T.centroid;B=(c.x-5,c.y-4.2,c.x+5,c.y+4.2);a=f.add_axes([.03,.42,.5,.48]);setup(a,B);fill(a,D['RD'],RC_);fill(a,D['WK'],JC,None,0,2);slabs(a,B,.7);b=shapely.box(*B);fill(a,KB.buffer(.17).intersection(D['WK']).intersection(b),KC,JC,.5,4);fill(a,KB.buffer(.34,cap_style=2).difference(D['WK']).intersection(D['RD'].buffer(.3)).intersection(b),DC,JC,.5,4);a.set_title('过街处平面：盲道 2400 × 620，离路缘 20',fontsize=11,color=INK,loc='left')
a=f.add_axes([.56,.42,.41,.48]);a.set_xlim(-60,560);a.set_ylim(420,-70);a.set_aspect('equal');a.axis('off');a.set_title('落水篦 500 × 341',fontsize=11,color=INK,loc='left');a.add_patch(RC((0,0),500,341,fc='#211f22',ec=INK));
for q in((0,0,500,30),(0,311,500,30),(0,0,30,341),(470,0,30,341)):a.add_patch(RC(q[:2],q[2],q[3],fc=IC,ec=INK,lw=.5))
for j in range(9):a.add_patch(RC((30+44*(j+1)-11,28),22,285,fc='#53555a',ec=INK,lw=.4))
dim(a,(0,-25),(500,-25),'500');dim(a,(530,0),(530,341),'341');a.text(0,385,'外框宽 30，栅条 9 根，宽 22，缝 22，不会卡住自行车轮；比路面高 22，跟排水石平',fontsize=9.5,color=INK)
a=f.add_axes([.03,.05,.94,.33]);a.axis('off');a.set_xlim(0,100);a.set_ylim(20,0)
rows=[('石板 一',SL[0],'34%'),('石板 二',SL[1],'30%'),('石板 三',SL[2],'22%'),('石板 四',SL[3],'14%'),('路缘石',KC,''),('排水石',DC,''),('接缝灰浆',JC,'排水石的接缝再深 8%'),('盲道',YC,'一格 300，圆点 25 粒'),('落水篦',IC,'洞里 #211f22'),('柏油路面',RC_,'不在这一包里，给 Codex 对颜色')]
for i,(n,c_,t) in enumerate(rows):
    x,y=(i%5)*20,(i//5)*9.5+1.5;a.add_patch(RC((x,y),7,6,fc=c_,ec=INK,lw=.6));a.text(x+7.8,y+1.6,n,fontsize=12,color=INK,va='center');a.text(x+7.8,y+3.7,c_,fontsize=11,color=RED,va='center');a.text(x+7.8,y+5.6,t,fontsize=8.5,color='#6a6252',va='center')
done(f,'P-04_细部和色号');pdf.close()
