"""G-07 设备图：TUN=东望公路_140 python3 draw7.py（先跑 go.sh 风机近看 喇叭 摄像头 检修门 车道灯）"""
from lay import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as RC,Polygon as MP,Circle
plt.rcParams['font.family']=['WenQuanYi Zen Hei'];plt.rcParams['axes.unicode_minus']=False
J=json.load(open(OUT+'灯.json'));D=J['设备'];Q=json.load(open(OUT+'尺寸和位置.json'))
f=plt.figure(figsize=(16.5,11.7),facecolor='#fbfaf6');f.text(.03,.962,'G-07 洞里的设备（东望公路隧道，430 米）',fontsize=17);f.text(.97,.965,'单位：米　高度从洞里路面中线量起',ha='right',fontsize=10,color='#555')
def dim(a,p,q,t,fs=9.5):
    a.annotate('',p,q,arrowprops=dict(arrowstyle='<->',color='#1f4e79',lw=1,shrinkA=0,shrinkB=0));v=abs(p[0]-q[0])<abs(p[1]-q[1]);a.text((p[0]+q[0])/2,(p[1]+q[1])/2,t,rotation=90 if v else 0,ha='center',va='bottom',rotation_mode='anchor',fontsize=fs,color='#1f4e79',bbox=dict(fc='#fbfaf6',ec='none',pad=.5,alpha=.85))
a=f.add_axes([.08,.63,.90,.29]);rows=['风机','车道灯','电缆架','灯','喇叭','摄像头','凹洞','检修门','距离牌','检查井'];a.set_xlim(-6,LEN+6);a.set_ylim(len(rows)-.4,-.6);a.set_yticks(range(len(rows)),rows,fontsize=11)
get={'风机':sorted({q['离东口'] for q in J['风机']}),'车道灯':D['车道灯'],'灯':[l['离东口'] for l in J['灯'] if '离东口' in l],'距离牌':D['距离牌'],**{k:[q['离东口'] for q in D[k]] for k in('喇叭','摄像头','检修门','检查井')},'凹洞':[q['离东口'] for q in Q['凹洞']]}
co={'风机':'#5f7568','车道灯':'#3fae78','灯':'#f2a93b','凹洞':'#b9483a'}
for i,r in enumerate(rows):
    a.axhline(i,color='#ddd',lw=.8,zorder=0)
    if r=='电缆架':a.plot([12.5,LEN-12.5],[i,i],color='#8b938a',lw=6,solid_capstyle='butt');continue
    a.plot(get[r],[i]*len(get[r]),'s' if r!='灯' else 'o',color=co.get(r,'#4b5a55'),ms=9 if r!='灯' else 5)
    if r!='灯':[a.text(s+3,i-.12,f'{s:g}',fontsize=8.5,color='#444') for s in get[r]]
a.set_xlabel(f'离{PO[0].nm}多少米（全长 {LEN:.1f}）')
a=f.add_axes([.04,.05,.42,.50]);t=np.linspace(0,np.pi,90);a.plot(W*np.cos(t),SPR+RISE*np.sin(t),color='#444');a.plot([W,W,-W,-W],[SPR,0,0,SPR],color='#444')
for x in(-1.55,1.55):
    a.add_patch(Circle((x,5.70),.43,fc='#a3aaa0',ec='#333'));a.add_patch(Circle((x,5.70),.35,fc='#6d746c',ec='#333'))
    for z in(-.3,.3):a.plot([x+z]*2,[5.95,SPR+RISE*math.sqrt(1-((x+z)/W)**2)],color='#4b5a55',lw=3)
a.add_patch(RC((-.19,6.30),.38,.10,fc='#a9afa5',ec='#333'))
for x in(-.2,.2):a.plot([x,x],[6.28,6.79],color='#8b938a',lw=1.5)
for x in(-1.8,1.8):a.add_patch(RC((x-1.25,.05),2.5,4.,fc='none',ec='#b03020',ls='--'));a.text(x,2,'卡车\n2.5×4.0',ha='center',va='center',color='#b03020')
for x in(-1.8,1.8):a.add_patch(RC((x-.30,4.98),.6,.6,fc='none',ec='#3fae78',lw=1.5,ls='-'))
a.text(-5.0,6.75,'绿框：车道灯\n（跟风机错开）',fontsize=9.5,color='#2b8a5c',ha='center');a.text(3.0,6.05,'风机',fontsize=10);a.text(.35,6.9,'电缆架',fontsize=10)
dim(a,(0,0),(0,6.30),'6.30');dim(a,(3.3,0),(3.3,5.27),'风机底 5.27');dim(a,(-3.3,0),(-3.3,4.98),'车道灯底 4.98');dim(a,(-1.55,4.6),(1.55,4.6),'3.10')
for e in(-1,1):a.plot(e*(W-.26),3.62,'o',color='#4b5a55',ms=8);a.plot(e*W,.80,'s',color='#c9b98a',ms=6);a.plot(e*W,2.32,'s',color='#4b5a55',ms=6)
a.text(5.0,3.55,'喇叭 3.62\n摄像头 3.66',fontsize=9,ha='center');a.text(5.55,2.2,'距离牌 2.32',fontsize=9,ha='center');a.text(5.5,.75,'反光片 .80',fontsize=9,ha='center')
a.set_xlim(-8,8);a.set_ylim(-.3,7.4);a.set_aspect('equal')
for i,(k,t_) in enumerate((('风机近看','风机：管 ø.80，两头 ø.87，长 3.40'),('喇叭','喇叭：口 ø.36，每 50 米，左右轮流'),('检修门','检修门：1.06 × 2.10'),('摄像头','摄像头：约 100 米一个'))):
    b=f.add_axes([.48+.255*(i%2),.335-.215*(i//2),.24,.19]);b.imshow(plt.imread(ROOT+f'gd/图_{k}.png'));b.axis('off');b.set_title(t_,fontsize=10)
f.text(.48,.108,'''多长加什么（我们定的）
· 150 米以内：检修门、反光片、检查井、洞口名牌　　　· 150 到 300 米：再加喇叭、摄像头、距离牌
· 300 米以上：再加风机、顶上电缆架、车道灯　　　　　· 1000 米以上：再加通风井，山坡上有出风口
风机离洞口和彼此都超过 60 米，叶子每秒转 .45 圈，只在 70 米内画。车道灯对着自己这边的车亮绿箭头，背面不亮。
路面：路钉直路 18 米、弯道 9 米；箭头长 5.4；弯道前 30 米减速斜块，宽 .10 到 .30；接缝 5 米
颜色：风机、喇叭 #a3aaa0　电缆架 #a9afa5　电缆 #4a524f #7a6858　铁件 #4b5a55\n　　　检修门 #7f8f83　绿箭头 #6fe0a0　反光片 #f4efdc''',va='top',fontsize=9.5,linespacing=1.4)
os.makedirs('/home/user/tn/图纸',exist_ok=True);f.savefig('/home/user/tn/图纸/G-07_洞里的设备.png',dpi=130,facecolor=f.get_facecolor());f.savefig('/home/user/tn/图纸/G-07.pdf',facecolor=f.get_facecolor())
