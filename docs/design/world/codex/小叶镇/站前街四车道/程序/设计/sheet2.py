# 图纸2：横断面两处（平常的地方、巴士站），图纸3：掉头，图纸4：巷口，图纸5：路上的画法和牌子
exec(open('/tmp/x/v6/sheet.py').read())
import importlib.util
INK='#26302c'
def page(w,h,t,sub):
  im=Image.new('RGB',(w,h),'#fffdf6');d=ImageDraw.Draw(im);d.text((44,28),t,font=FT(38),fill=INK);d.text((44,84),sub,font=FT(22),fill='#555');return im,d
def table(d,x,y,rows,cols,fs=21,lh=36):
  for r,row in enumerate(rows):
    h=max(1,max(c.count('\n')+1 for c in row));H=lh*h-(h-1)*6
    d.rectangle([x,y,x+sum(cols),y+H],fill='#26302c' if r==0 else ('#f4eedd' if r%2 else '#fffdf6'),outline='#c9c0a8')
    u=x
    for c,w in zip(row,cols):d.multiline_text((u+10,y+6),c,font=FT(fs),fill='#fff' if r==0 else INK,spacing=5);u+=w
    y+=H
  return y
# ---------- 2 横断面
def sec(d,x0,y0,Z,bay):
  """往西看：左=南。bay=北边有巴士停位"""
  X=lambda v:x0+(v+15.5)*Z;Y=lambda h:y0-h*Z
  P=lambda v0,v1,h0,h1,c,o=INK:d.rectangle([X(v0),Y(max(h0,h1)),X(v1),Y(min(h0,h1))],fill=c,outline=o)
  kb=10.1 if bay else 8.
  P(-15.5,15.5,-.55,0,'#d8cba9');P(-8,kb,-.25,0,'#8b8f92')
  P(-14.5,-8,0,.12,'#d9ccb4');P(kb,14.5,0,.12,'#d9ccb4');P(-8.18,-8,-.1,.12,'#a89c86');P(kb,kb+.18,-.1,.12,'#a89c86')
  P(-1.05,1.05,-.1,.19,'#b9ad99');P(-.87,.87,.05,.21,'#6f8f4a')
  for i in range(7):d.ellipse([X(-.8+i*.23)-.22*Z,Y(.78),X(-.8+i*.23)+.22*Z,Y(.2)],fill=('#79ad5c','#8dbf6c')[i%2],outline='#3c6b32')
  def car(v,w,h,c,t):
    P(v-w/2,v+w/2,.22,h*.58,c);d.polygon([(X(v-w/2+.08),Y(h*.58)),(X(v-w/2+.25),Y(h)),(X(v+w/2-.25),Y(h)),(X(v+w/2-.08),Y(h*.58))],fill=c,outline=INK);d.polygon([(X(v-w/2+.2),Y(h*.6)),(X(v-w/2+.33),Y(h-.1)),(X(v+w/2-.33),Y(h-.1)),(X(v+w/2-.2),Y(h*.6))],fill='#cfe3ea',outline=INK)
    for s in(-1,1):P(v+s*(w/2-.12)-.1,v+s*(w/2-.12)+.1,0,.5,'#333')
    d.text((X(v),Y(h)-12),t,font=FT(18),fill=INK,anchor='ms')
  car(-5.875,1.71,1.63,'#e9d9a8','小汽车');car(-2.825,1.71,1.63,'#9fc2c9','小汽车');car(2.825,1.71,1.63,'#d99a86','小汽车')
  if bay:car(8.72,2.2,2.9,'#f0c75a','巴士 2.2')
  else:car(5.875,1.71,1.63,'#b7cfa0','小汽车')
  for v in((-8.45,) if bay else (-8.45,8.45)):P(v-.04,v+.04,.12,4.2,'#2f5a46');d.ellipse([X(v)-16,Y(4.55),X(v)+16,Y(4.15)],fill='#f5e6a0',outline='#2f5a46',width=3)
  def man(v):P(v-.2,v+.2,.12,1.35,'#7f93b5');d.ellipse([X(v-.15),Y(1.75),X(v+.15),Y(1.42)],fill='#f0cdb0',outline=INK)
  man(-11.2);man(13.6 if bay else 11.2)
  if bay:
    for v in(11.5,12.55):P(v-.04,v+.04,.12,2.5,'#2f7f78')
    P(11.3,12.72,2.5,2.62,'#2f7f78');d.text((X(12.),Y(2.75)),'候车亭',font=FT(18),fill=INK,anchor='ms')
  P(-15.5,-14.5,0,3.6,'#f1e7d3');P(14.5,15.5,0,3.6,'#f1e7d3');d.text((X(-15),Y(3.8)),'店',font=FT(20),fill=INK,anchor='ms');d.text((X(15),Y(3.8)),'店',font=FT(20),fill=INK,anchor='ms')
  yy=y0+.75*Z
  B=[-14.5,-8,-7.4,-4.35,-1.3,-1.05,1.05,1.3,4.35,7.4]+([10.1,14.5] if bay else [8,14.5])
  for i,(a,b) in enumerate(zip(B[:-1],B[1:])):
    if b-a<.7:continue
    dim(d,(X(a)+2,yy),(X(b)-2,yy),f'{b-a:.2f}'.rstrip('0').rstrip('.'),19,(0,24))
  for a,b,t in((-14.5,-8,'人行道（约）'),(-7.4,-4.35,'外侧车道'),(-4.35,-1.3,'里侧车道'),(-1.05,1.05,'矮树篱'),(1.3,4.35,'里侧车道'),(4.35,7.4,'外侧车道'),(7.4 if bay else 8,10.1 if bay else 14.5,'巴士停位' if bay else '人行道（约）')):d.text((X((a+b)/2),yy+56),t,font=FT(18),fill='#555',anchor='ma')
  if bay:d.text((X(12.3),yy+56),'人行道',font=FT(18),fill='#555',anchor='ma')
im,d=page(2300,1420,'站前街的横断面：平常的地方和巴士站','从东往西看，左边是南。单位米。路宽 16 米没有变，四条车道左右各两条，靠左开。')
d.text((44,140),'平常的地方',font=FT(28),fill='#7a4a36');sec(d,110,480,67,False)
d.text((44,660),'巴士站：停位凹进人行道，车道还是直的',font=FT(28),fill='#7a4a36');sec(d,110,1000,67,True)
table(d,44,1170,[('哪里','尺寸','为什么'),('车道','每条 3.05','最宽的车是巴士 2.2，两边各留约 0.4；够慢车走，又不会显得像高速路'),('中间的矮树篱','2.1 宽，叶子高约 0.8','把两个方向分开；高度低过小汽车的车窗，开车的人看得见对面和过街的人'),('路边白线到路缘','0.6','雨水走这里，车不贴着人行道'),('巴士停位','深 2.1，长 13.5，两头再斜着收 8 到 9.5','巴士 6.56 米，前后停得下两辆；停了以后车身不占车道'),('候车亭','3.9 × 1.3，前面留 1.2','人从亭子前面走得过去；亭子后面贴着人行道里边')],[330,560,1320])
im.save('图纸2_横断面.png')
# ---------- 3 掉头
exec(open('uturn.py').read().split("if __name__")[0])
Z=24;im,d=page(2300,1170,'掉头的地方：离东头 439 米的红绿灯','画得跟游戏同一份数据。红色=车身扫过的地方（最大的是消防车和巴士），都在车道里面，没有压到人行道。')
p,X=plan(399,489,Z,-15,15);x0,y0=70,150;ov=Image.new('RGBA',p.size,(0,0,0,0));o=ImageDraw.Draw(ov)
from shapely.geometry import MultiPoint
for sd,c in((1,None),(-1,None)):
  G=UT.get(sd) or UT.get(float(sd))
  for n,g in G:
    for q in Cc(g):o.polygon([X(c_) for c_ in q.exterior.coords],fill=(210,58,50,34),outline=(190,40,34,200))
p=Image.alpha_composite(p.convert('RGBA'),ov).convert('RGB');im.paste(p,(x0,y0));Y=lambda q:(X(q)[0]+x0,X(q)[1]+y0)
z=438.9
dim(d,Y((z-1.6,-8.9)),Y((z+1.6,-8.9)),'斑马线 3.2',20,(0,26))
for (a,b) in OPEN:dim(d,Y((a,0)),Y((b,0)),f'缺口 {b-a:.1f}',20,(0,-26))
tag(d,*Y((432,5)),'往东的车\n从这里掉头',19,'#fff','#2f6fb5');tag(d,*Y((446.5,-5)),'往西的车\n从这里掉头',19,'#fff','#2f6fb5')
tag(d,*Y((465,12.9)),'往东 →',20);tag(d,*Y((465,-12.9)),'← 往西',20)
table(d,70,920,[('哪里','怎么做','为什么'),('哪条车道掉头','只有里侧那条，地上画直行加掉头的箭头，立蓝底白色掉头牌','靠左开，往右掉头，里侧离对面最近；外侧的车不会被挡'),('什么时候掉头','红绿灯变绿、斑马线上没有人','车和人分开走；人按灯过街，中间有 2.1 米宽的安全岛'),('停车线','离斑马线 1.5','停下来的车看得见矮小的人，也留出掉头的车身位置'),('路缘','缺口对面往外让到 10.1','小汽车一次转得过去；消防车、巴士也转得过去，用程序一辆一辆转过'),('为什么只有这里','整条街其他绿带都是封住的','别的斑马线缺口有两根柱，车进不去；这样不会有人随便掉头')],[330,800,1030])
im.save('图纸3_掉头.png')

# ---------- 4 巷口
Z=30;im,d=page(2300,1430,'巷口的做法：以早市街为例（灯火巷、匠人巷、河岸路、旧楼巷、学堂坡一样）','只有左进左出。蓝线=进去的车，橙线=出来的车。大街中间的矮树篱是封住的，不能从对面横过来。')
p,X=plan(64,110,Z,-2,30);x0,y0=70,150;im.paste(p,(x0,y0));Y=lambda q:(X(q)[0]+x0,X(q)[1]+y0)
m=[m for m in MT if m['n']=='早市街'][0];i=m['isl'];J=m['J']
def ln(pts,c):
  q=[Y(t) for t in pts];d.line(q,fill=c,width=6,joint='curve');a,b=np.array(q[-2]),np.array(q[-1]);e=(b-a)/np.linalg.norm(b-a);n=np.array([-e[1],e[0]]);d.polygon([tuple(b+e*20),tuple(b+n*11),tuple(b-n*11)],fill=c)
def side(v,which):
  r=J.intersection(LineString([(0,v),(1200,v)])).bounds;k=i.intersection(LineString([(0,v),(1200,v)]))
  _tp=i.bounds[3];_r2=J.intersection(LineString([(0,27.5),(1200,27.5)])).bounds;_tx=i.intersection(box(0,_tp-.3,1200,_tp)).centroid.x
  mid=(k.bounds[0]+k.bounds[2])/2 if not k.is_empty else _tx+((_r2[0]+_r2[2])/2-_tx)*min(1,(v-_tp)/(27.5-_tp));a,b=(k.bounds[0],k.bounds[2]) if not k.is_empty else (mid,mid)
  return (b+r[2])/2 if which=='hi' else (r[0]+a)/2
from scipy.ndimage import gaussian_filter1d as gf1
vs=np.arange(9,27,.5)
def sm_(P):
  P=np.array(P);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,L[-1],.25);return np.c_[gf1(np.interp(t,L,P[:,0]),5,mode='nearest'),gf1(np.interp(t,L,P[:,1]),5,mode='nearest')]
# 往东的车（v>0，往右）左转进去：从西边来，走西边那条（s 大）
ln(sm_([(109,5.9),(101,5.9)]+[(side(v,'hi'),v) for v in vs if v>10.5]),'#2f6fb5');ln(sm_([(side(v,'lo'),v) for v in vs[::-1] if v>10.5]+[(72,5.9),(65.5,5.9)]),'#d9772b')
for v in(11.5,):
  r=J.intersection(LineString([(0,v),(1200,v)])).bounds;k=i.intersection(LineString([(0,v),(1200,v)])).bounds
  dim(d,Y((r[2],v)),Y((k[2],v)),f'{r[2]-k[2]:.1f}',20,(0,-24));dim(d,Y((k[2],v)),Y((k[0],v)),f'岛 {k[2]-k[0]:.1f}',20,(0,-24));dim(d,Y((k[0],v)),Y((r[0],v)),f'{k[0]-r[0]:.1f}',20,(0,-24))
W_={n:[round(float(x),1) for x in (min(g.length for v in np.arange(10,18,.5) for g in Cc(mm['J'].intersection(LineString([(0,mm['sg']*v),(1200,mm['sg']*v)])).difference(mm['isl'])) if g.length>1),)] for n,mm in ((q['n'],q) for q in MT if q['isl'] is not None and q['n'] not in('匠人巷','灯火巷'))};print('岛两边最窄（横着量）',W_)
for t,q,c in(('等候岛：人可以站，车上不去',(88.6,8.95),'#7a4a36'),('让行：粗虚线＋大三角',(76.5,18.2),'#26302c'),('让行牌',(74.,14.6),'#b3261e'),('进去',(99,15.5),'#2f6fb5'),('出来',(71,8.9),'#d9772b'),('大街',(104,1.2),'#26302c')):tag(d,*Y(q),t,19,'#fff',c)
table(d,70,1140,[('哪里','尺寸','为什么'),('转角','半径 9','我们最长的四款车（到消防车 6.66 米）试过灯火巷和匠人巷，一次转得过，不压边；这里用同样的半径和宽度'),('进去、出来的道','4.5 和 4.2','转弯时车尾往里切，所以比直路宽'),('等候岛','跟着两边的弯走的圆角三角形，高 0.14','把进和出分开；一看就知道不是停车的地方；过街的人分两次走，每次只看一个方向'),('斑马线','宽 3，离大街中线 10 到 13','转进来的车已经摆正，看得见人；岛那一段降平，轮椅直接过'),('岛上的矮树','只种在斑马线里面，高约 0.6','不挡开车的人看小孩'),('小巷（5 米宽）','人行道连着铺过巷口，车慢慢开上来；同样的让行线、三角、牌子','人走的路不断，车一看就知道要让')],[330,760,1070])
im.save('图纸4_巷口.png')
# ---------- 5 画法和牌子
exec(open('marks.py').read())
im,d=page(2300,2060,'路上的画法和牌子：选全世界最多人认得的','出处：1968 年《维也纳道路标志和标线公约》，几十个国家照它画；没有用哪一个国家自己的特别画法，也不写字。')
def shp(g,cx,cy,z,c='#f2efe6'):
  for q in Cc(g):
    if q.geom_type=='Polygon':
      d.polygon([(cx+x*z,cy-y*z) for x,y in q.exterior.coords],fill=c)
      for h in q.interiors:d.polygon([(cx+x*z,cy-y*z) for x,y in h.coords],fill='#8b8f92')
y=150;CX=[250,690,1130,1570,2010];B=lambda c,y:d.rounded_rectangle([c-200,y,c+200,y+430],12,fill='#8b8f92')
for c,k,t in zip(CX,('直','左','直左','直右','直U'),('直行','左转','直行或左转','直行或右转','直行或掉头（往右）')):
  B(c,y);g=shape_(k);z=62;shp(g,c-20,y+215,z);b=g.bounds;dim(d,(c+150,y+215-b[1]*z),(c+150,y+215-b[3]*z),f'{b[3]-b[1]:.1f}',18,(-34,0));tag(d,c,y+456,t,20)
y=650
B(CX[0],y);z=62;[d.rectangle([CX[0]-175+i*92,y+330,CX[0]-175+i*92+62,y+350],fill='#f2efe6') for i in range(4)];shp(Polygon([(-.675,0),(.675,0),(0,-2.8)]),CX[0],y+70+0,z) if 0 else shp(Polygon([(-.675,0),(.675,0),(0,-2.8)]),CX[0],y+90,z);tag(d,CX[0],y+456,'让行（开车的人从下面来）',20) if 0 else None
d.rounded_rectangle([CX[0]-200,y,CX[0]+200,y+430],12,fill='#8b8f92')
[d.rectangle([CX[0]-178+i*94,y+70,CX[0]-178+i*94+68,y+90],fill='#f2efe6') for i in range(4)];shp(Polygon([(-.675,0),(.675,0),(0,-2.8)]),CX[0],y+150,z)
dim(d,(CX[0]+80,y+150),(CX[0]+80,y+150+2.8*z),'2.8',18,(34,0));dim(d,(CX[0]-42,y+128),(CX[0]+42,y+128),'1.35',16,(80,0));tag(d,CX[0],y+456,'让行：粗虚线＋大三角',20)
B(CX[1],y);d.rectangle([CX[1]-180,y+70,CX[1]+180,y+95],fill='#f2efe6');[d.rectangle([CX[1]-180+i*50,y+170,CX[1]-155+i*50,y+370],fill='#f2efe6') for i in range(8)];dim(d,(CX[1]+190,y+170),(CX[1]+190,y+370),'3.2',18,(-44,0));tag(d,CX[1],y+456,'停车线和斑马线',20)
B(CX[2],y);Zb=60;
for x in(-90,90):d.rectangle([CX[2]+x-62,y+30,CX[2]+x-58,y+30],fill='#eab23a')
shp(busicon(),CX[2],y+290,95,'#eab23a');d.rectangle([CX[2]-160,y+25,CX[2]+160,y+405],outline='#eab23a',width=7);tag(d,CX[2],y+456,'巴士停位：巴士正面的图',20)
def sign(c,kind):
  d.rounded_rectangle([c-200,y,c+200,y+430],12,fill='#dfeaf0');z=150;cy=y+150;d.rectangle([c-6,cy,c+6,y+430],fill='#2f5a46');P=lambda Q:[(c+a*z*1.5,cy-b*z*1.5) for a,b in Q]
  if kind=='让':
    d.polygon(P(_rt(.56,.05)),fill='#d23a32');d.polygon(P(_rt(.33,.02)),fill='#f7f3ea')
  else:
    d.polygon(P(_rr(.34,.36,.06)),fill='#f7f3ea');d.polygon(P(_rr(.31,.33,.045)),fill='#2f6fb5');t=.045
    shp(unary_union([LineString([(-.12,-.24),(-.12,.07)]+[(.12*math.cos(math.radians(a)),.07+.12*math.sin(math.radians(a))) for a in range(180,-1,-10)]+[(.12,-.04)]).buffer(t,cap_style='flat'),Polygon([(.01,-.03),(.23,-.03),(.12,-.21)])]),c,cy,z*1.5,'#f7f3ea')
sign(CX[3],'让');tag(d,CX[3],y+456,'让行牌：宽约 0.95，中心高 2.55',20);sign(CX[4],'U');tag(d,CX[4],y+456,'掉头牌：0.68 × 0.72，中心高 2.55',20)
table(d,50,1150,[('画法','尺寸（米）','从哪里来'),('箭头','直行长 5，杆宽 0.25，左转的弯半径 0.75','公约 29 条 3：地上的箭头顺着开车方向拉长，开车的人看才正。弯和尖头的比例我们定'),('让行线和地上的三角','虚线粗 0.32；三角宽 1.35、高 2.8','公约 27 条 3：横的虚线，前面可以画一个一边跟线平行的三角。英国也是这样画'),('让行牌','红边白底的倒三角','公约的标准牌，大多数国家用红白、没有字'),('停车线','实线，粗 0.34 到 0.4','公约 27 条 1：一条实的横线'),('斑马线','宽 3.2，白条顺着车开的方向','公约 27 条 4：宽的白条，跟车道平行'),('掉头牌、地上的掉头箭头','蓝底白箭头','蓝底是公约里“可以这样走”的牌子；很多国家都有一样的掉头牌，图案我们画'),('车道线、路边线','白色；虚线 4 长','公约 29 条 2：路上的线用白色或黄色'),('巴士停位','黄色框，里面一辆巴士的正面','没有公约规定的图；用巴士本身的样子，不写字，谁都看得懂'),('黄色凸点砖','宽 0.3 的带；过街口整片','给看不见的人用，日本先做，现在很多国家都有')],[420,640,1140],20,35)
y=table(d,50,1560,[('颜色','色号'),('地上的白漆 / 黄漆、盲道','#f1efe6 / #eab23a（停位框 #e8b73c）'),('柏油 / 人行道 / 路缘','#8b8f92 / #d9ccb4 / #a89b88'),('牌子红 / 白 / 蓝 / 背面灰 / 柱子绿','#d23a32 / #f7f3ea / #2f6fb5 / #8d969a / #2f5a46'),('矮树篱的边 / 泥土 / 移过的树篱','#b9ad99 / #6f8f4a / #4e8434')],[760,1440],20,36)
im.crop((0,0,2300,y+40)).save('图纸5_画法和牌子.png')
