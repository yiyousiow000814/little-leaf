# 店门、家门、自动门、风幕机的图纸：python3 doors.py 门夹 出夹 [名字…]
import sys,os,json,glob,re,math,eng,numpy as np
from sheet import *
from common import *
SRC,OUT=(sys.argv[1:3]+['',''])[:2];ONLY=sys.argv[3:];MANY=()
bb=lambda q:(np.min([p.lo for p in q],0),np.max([p.hi for p in q],0))
def metal(c):
  r,g,b=c;return '黄铜' if r-b>.2 else '黑铁' if max(c)<.35 else '钢' if abs(r-b)<.06 and max(c)>.5 else '上漆的铁'
def stuffname(mc,c):
  if mc==0:return metal(c)
  if mc==.002:return '铝片'
  if mc in(.02,):return '密封条'
  if mc==.03:return '黑塑料' if max(c)<.3 else '喷漆铁皮' if min(c)>.7 else '地毯' if .25<max(c)<.5 and abs(c[0]-c[2])<.05 else '棕垫' if c[0]-c[2]>.12 and max(c)>.45 else '喷漆铁皮'
  if mc in(3,):return '防火玻璃' if c[2]>c[0] else '感应器红窗'
  if mc==4:return '玻璃'
  if mc<.5:return '石' if mc<.35 else '灰泥'
  return '木' 
FR=('薄木板门','普通住家门','屋里轻门','防火门','橡木好门','老城重门','玻璃店门')
def name_(p,n,w,a,b):   # a,b 是这一扇（或者框）木头的范围
  x,y,z=p.size*1000;cx,cy,cz=p.c;mc=p.mc;leaf=p.node.startswith('门扇');W,H=(b-a)[0]*1000,(b-a)[1]*1000;k=p.label;T=lambda s,t=4:all(v is None or abs(v-u)<t for v,u in zip(s,(x,y,z)))
  auto='自动门' in n;edge=min(abs(p.lo[0]-a[0]),abs(p.hi[0]-b[0]))<.012
  if n.startswith('风幕机'):return {0:'机壳'}.get(0 if x>1000 else 1,'') or ('端盖' if T((12,None,None)) else '进风口格条' if T((30,50,6)) else '出风口叶片')
  if p.node=='连杆':return '长臂' if x>100 else '短臂' if z>200 else '臂轴' if y<19 else '门上的座'
  if mc==4:return '气窗玻璃' if not leaf and cy>2.2 else '玻璃'
  if mc==3:return '防火玻璃' if x>150 or y>100 else '感应器红窗'
  if mc==0:
    if T((14,None,14),1):return '合页节' if y>8 else '合页头'
    if T((17,17,4),1.5):return '铆钉'
    if auto or '推拉' in n:
      if y<9 and x>1000:return '地槽'
      if x>1000:return '除泥格条'
      if z>900:return '扶手'
      if T((None,22,22)):return '横拉手'
      if T((16,16,35)):return '拉手脚'
      if T((34,100,3)):return '拉手槽边'
    if n=='薄木板门':
      if T((13,90,13)):return '合页轴'
      if T((34,100,4)):return '合页片'
      if T((342,42,3)):return '丁字合页长带'
      if T((38,240,3)):return '门闩底板'
      if T((15,150,48)):return '把手'
      if T((28,4,40)):return '拇指片'
      if T((170,21,5)):return '门闩条'
      if T((8,50,22)):return '门闩挡'
      if T((12,12,3),1):return '门闩钉'
      return '螺丝'
    if n=='老城重门':
      if T((34,100,34)):return '墙里铁钩座'
      if T((22,35,22)):return '铁钩'
      if T((48,27,22)):return '铁钩脚'
      if x>1000:return '铁带'
      if T((25,25,11)):return '方头铁钉'
      if T((9,33,11)):return '钉尾'
      if T((18,18,6)):return '铁带钉'
      if T((92,92,6)):return '门环底盘'
      if T((39,39,22)):return '门环座'
      if T((113,113,26)):return '门环'
      if T((200,135,45)):return '锁盒'
      if T((52,125,4)):return '锁孔板'
      if T((35,34,16)):return '锁舌'
      return '钥匙孔'
    if n=='沙漠店门':
      if T((26,120,26)):return '合页座'
      if T((24,24,7)):return '圆头钉'
      if T((72,72,5)):return '门环底盘'
      if T((95,95,11)):return '门环'
      return '门环座'
    if n=='防火门' and T((90,45,30)):return '闭门器臂座'
    if n=='防火门' and T((17,18,17)):return '臂轴'
    if n=='防火门' and T((245,62,50)):return '闭门器'
    if y>150 and x>900:return '踢脚板'
    if x<3 and y>150:return '锁边板'
    if x<2 and y<9:return '锁边板螺丝'
    if T((12,26,None)):return '锁舌'
    if T((4,30,None)):return '方锁舌'
    if T((60,60,76)):return '圆把手'
    if T((255,62,4)):return '信箱口框'
    if T((212,36,4)):return '信箱盖'
    if T((30,62,None),5) or T((38,38,4)):return '钥匙孔板'
    if (T((8,8,0),2) or T((7,7,1),1)) and k=='黑铁' and x<9:return '钥匙孔'
    if T((4,16,1),2) or T((3,11,1),2):return '钥匙孔'
    if T((52,52,6)):return '把手底盘'
    if T((128,20,34)):return '压把手'
    if T((19,19,45)):return '把手轴'
    if T((6,16,16)):return '把手头'
    if T((46,400,4)):return '拉手底板'
    if T((25,249,70)):return '长拉手'
    if T((30,30,6)):return '拉手垫圈'
    if T((23,413,23)):return '直拉手'
    if T((32,32,4)):return '拉手垫圈'
    if T((16,16,52)):return '拉手脚'
    return '螺丝'
  if mc==.02:return '遇热膨胀的密封条'
  if mc==.03:
    if T((200,50,45)):return '感应器'
    if T((24,86,1)):return '拉手槽'
    if y<14:return '棕垫' if n=='自动门_海边小镇' else '地垫'
    return '外门套' if y>1500 else '里门楣'
  if mc<.5:
    if n in('老城重门','自动门_旧城区'):return '石门槛' if y<170 and x>1000 else ('拱石' if (cy>2.1 if n=='老城重门' else cy>2.35) else '门边石')
    if y<110 and x>900:return '石门槛'
    if T((165,200,52)):return '石门套脚'
    return '石门套' if n=='橡木好门' else '墙套' if n=='沙漠店门' else '夹间侧墙'
  # 木头
  if not leaf:
    if mc==1.2 and y<70:return '木门槛' if '推拉' not in n else '下轨木'
    if '推拉' not in n or abs(cz-w)>.03 and z>100:
      if y<70 and x>1000 and cy<.1:return '木门槛'
      if n=='两道自动门_雪山村庄':
        if z>1500:return '夹间侧墙'
        if T((2460,220,340)):return '外门楣'
        if x>3000:return '门头箱'
        if z>400 and y>2000:return '外门柱'
        return '长凳'
      if n=='自动门_旧城区':return '气窗下横木' if y>100 and z>100 else '气窗框' if x>1000 else '气窗竖条'
      if z<32 and x>900 and y>1900:return '外门套' if cz>-.03 else '里门套'
      if x>900 and y>1900:return '门框'
      if x<30 and y>1900:return '门挡'
      if T((1000,22,30)):return '上门挡'
      if auto:
        if y>1900:return '门柱'
        if y<100 and cy>2.6:return '顶横木'
        if y<160 and x>1900:return '门楣' if z>200 or cy<2.6 else '门头箱'
        if x>1900:return '门头箱'
        if x<30:return '气窗竖条'
        if x<120:return '气窗边柱'
        return '气窗框'
      if n=='薄木板门':return '上门框' if x>900 else '边门框' if z>60 else '门挡'
      if n=='玻璃店门':return '气窗压条框' if y>300 else '气窗下横木'
      if '推拉' in n:return '上轨木' if x>1900 else '门框边柱'
      if n=='沙漠店门':return '木门楣'
  if n=='薄木板门':return '竖板' if y>1900 else '斜撑' if y>1000 else '背后横木'
  if n=='老城重门':return '外层竖板' if mc==1.15 else '里层横板'
  if n=='沙漠店门':return '竖板' if mc==1.15 else '背后衬板' if mc==1 else '横木'
  if n=='防火门':return '实心门芯和木皮' if x>900 else '硬木边' if x<20 else '玻璃压条框'
  if x<3 and y>1500:return '中缝条'
  if y>.85*H and x<130 and edge:return '竖边框'
  if x>.7*W and y>900:return '玻璃压条框'
  if x>.7*W and y>=50 and z>30:
    return '上横档' if p.hi[1]>b[1]-.02 else '下横档' if p.lo[1]<a[1]+.03 else '锁横档' if y>160 else '中横档'
  if z<5 and y>300:return '嵌板背板'
  if y>300 and 85<x<112 and z<30:return '竖嵌条'
  if x<32 and y>900:return '竖格条'
  if x>600 and y<32 and not(n in FR):return '横格条'
  if auto and x>600 and 100<y<130 and z<20:return '斜百叶板'
  if n=='普通住家门' and x>900:return '挡雨木条'
  if 90<x<112 and z>40:return '中梃'
  if n in FR and z<28:return '嵌板?'
  if y>900:return '玻璃压条框'
  return '木件'
def load(f):
  n=os.path.basename(f)[:-4];g=eng.Glb(f);pr=g.prims();ps=eng.parts(pr)
  for p in ps:
    i=np.unique(p.I);p.mc=round(float(np.median(p.pr['UV2'][i,0])),3);c=np.median(p.pr['C'][i,:3],0);p.rgb=eng.srgb(c);p.hex=eng.hexc(p.rgb);p.label=stuffname(p.mc,p.rgb);p.part=p.node;p.matname=p.mat;p.mat=f'{p.label}{p.mc:g}@{p.node}';p.glass=.35 if p.mc==4 else .25 if p.label=='防火玻璃' else 0
    if max(p.rgb)<.22:p.rgb=p.rgb*.6+.11
  for p in ps:
    if n.startswith('风幕机') and p.mc==.03:p.label='喷漆铁皮'
    if '推拉' in n and p.node=='框' and p.size[2]<.04 and p.size[0]<1 and p.c[2]>-.1 :p.part='固定扇'
  AD=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/dooradds.json')).get(n,[]) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/dooradds.json') else []
  for nd in {p.part for p in ps}:
    q=[p for p in ps if p.part==nd];w=[p for p in q if p.mc>.5] or q;a,b=bb(w);zc=np.median([p.c[2] for p in w])
    for p in q:
      o=p.node
      if nd=='固定扇':p.node='门扇_固定'
      p.name=('固定扇' if nd=='固定扇' else '')+name_(p,n,zc,a,b);p.node=o
      if p.name=='铆钉':p.label='上漆的铁'
  C={}
  for p in ps:
    if p.name=='嵌板?':C.setdefault((p.node,round(p.c[0]*8),round(p.c[1]*8)),[]).append(p)
  for q in C.values():
    w=[]
    for x in sorted({round(p.size[0]*1000) for p in q},reverse=True):
      if not w or w[-1]-x>1.5:w.append(x)
    t=['外面高出来的压线','嵌板芯','压线框','嵌板斜边','嵌板凸面'][-len(w):]
    for p in q:p.name=t[int(np.argmin([abs(x-p.size[0]*1000) for x in w]))]
  for m,nd,lo,hi in AD:
    for p in ps:
      if p.node==nd and max(np.abs(p.lo-lo).max(),np.abs(p.hi-hi).max())<.001:p.name=m
  for p in ps:
    if '推拉' in n and p.name=='中梃' and p.size[1]>2:p.name='门框竖料'
  for p in ps:
    if '自动门' in n and p.node.startswith('门扇') and abs(p.size[0]-.016)<.0015 and abs(p.size[1]-.016)<.0015 and .03<p.size[2]<.08:p.name='拉手脚'
    if '云端' in n and p.label=='木':p.label='上漆的板'
  for p in ps:p.mat=f'{p.label} {p.mc:g}'
  return ps,g
AX='从游戏模型直接量　坐标：右 +X，上 +Y，街上 +Z；原点是门洞下边正中的墙面'
SZ=json.load(open(SRC+'/模型.json')) if SRC and os.path.exists(SRC+'/模型.json') else {}
v4=lambda x:round(float(x),4)
def one(f):
  n=os.path.basename(f)[:-4];ps,g=load(f);D=f'{OUT}/{n}';os.makedirs(D,exist_ok=True);nd=[q['name'] for q in g.j['nodes'] if 'mesh' in q];org={q['name']:np.array(q.get('translation',[0,0,0]),float) for q in g.j['nodes']}
  o=lambda p:(nd.index(p.node),p.part=='固定扇');G=eng.group(ps,tol=.0025);G.sort(key=lambda g:(min(o(p) for p in g),-round(max(p.hi[1] for p in g),2),g[0].name,-g[0].size.prod()))
  for i,q in enumerate(G,1):
    q.sort(key=lambda p:(nd.index(p.node),-round(p.c[1],3),round(p.c[0],3),p.c[2]))
    for p in q:p.no=i
  a,b=bb(ps);T=f'{n.replace("_","　")}';tr=sum(len(p.I) for p in ps);ty='风幕机' if n.startswith('风幕机') else '推拉门' if '推拉' in n else '自动门' if '自动门' in n else '门';sz=SZ.get('尺寸',{}).get(n,{});rows=[];d={};F=[]
  if ty=='风幕机':
    R='从游戏模型直接量　坐标：右 +X，上 +Y，屋里 -Z；原点是机器下沿正中、靠墙那一面';S=min(2300/(b[0]-a[0]),1700);dm=dict(bottom=[[(-b[0],-a[0],'')]])
    F=[Fig('前面（从屋里看）',ps,'后',S,left=[[(a[1],b[1],'')]],calls='all',**dm),Fig('下面（吹风口）',ps,'下',S),Fig('上面',ps,'上',S,left=[[(-b[2],-a[2],'')]])];x=a[0]+.11
    F.append(Fig(f'切开（X = {x*1000:.0f}），从右边看，左边是墙',ps,'右',1900,cut=x,left=[[(a[1],b[1],'')]],bottom=[[(-b[2],-a[2],'')]],calls='all'));F.append(Fig('一头，从下面看',ps,'下',1900,box=(a[0]-.01,a[0]+.42,a[2]-.01,b[2]+.01),frame=True,bar=100))
    rows=[['宽 × 高 × 前后',f'{b[0]-a[0]:.3f} × {b[1]-a[1]:.3f} × {b[2]-a[2]:.3f} 米'],['零件',f'{len(ps)} 件，{len(G)} 种'],['三角形',f'{tr:,}']];F.append(Text('主要的数',rows,fs=28));page(f'{D}/1_外形和剖面.jpg',T+'　外形和剖面（单位：毫米）',F,R)
    head='原点是机器下沿正中、靠墙那一面，屋里是 -Z。';d={}
  else:
    R=AX;leaf=[x for x in nd if x.startswith('门扇')];B={x:bb([p for p in ps if p.node==x and p.mc>.5]) for x in leaf};m0=[x for x in leaf if '里面' not in x];la,lb=B[m0[0]];lw,lh,lt=lb-la;gap=la[1];deep=b[2]-a[2]>1
    fr=[p for p in ps if p.node=='框'];S=min(1500/(b[1]-a[1]),1150/(b[0]-a[0]),620)
    row=[(B[x][0][0],B[x][1][0],'门扇 ') for x in m0];F.append(Fig('前面（从街上看）',ps,'前',S,left=[[(0,gap,''),(gap,lb[1],'门扇 ')],[(min(0,a[1]),b[1],'全高 ')]],bottom=[row,[(a[0],b[0],'全宽 ')]],unit='m',fs=28,calls='all'))
    F.append(Fig('后面（从屋里看）',ps,'后',S,unit='m',fs=28,calls='all'))
    sw=ty=='门';hz={x:org[x] for x in leaf}
    kn=[p for p in ps if p.name in('合页节','合页座')];side=1 if kn and np.mean([p.c[2] for p in kn])>(la[2]+lb[2])/2 else -1;ang=math.pi if n=='沙漠店门' else math.pi/2
    TR=.838 if '枫林' in n else .818
    def sweep(dr,px,py):
      if sw:
        for x in leaf:
          h=hz[x];k=1 if B[x][1][0]-h[0]>h[0]-B[x][0][0] else -1;r=max(abs(B[x][1][0]-h[0]),abs(B[x][0][0]-h[0]));pts=[(px(h[0]+k*r*math.cos(t)),py(-h[2]-side*r*math.sin(t))) for t in np.linspace(0,ang,60)];dr.line(pts,fill=RED,width=3);dr.line([(px(h[0]),py(-h[2])),pts[-1]],fill=RED,width=3)
      else:
        for x in leaf:
          q0,q1=B[x];k=-1 if '左' in x else 1;u=k*(TR if ty=='推拉门' else q1[0]-q0[0]);X0,X1=px(q0[0]+u),px(q1[0]+u);Y0,Y1=py(-q0[2]),py(-q1[2]);t=min(X0,X1)
          while t<max(X0,X1):dr.line([t,Y0,min(t+16,max(X0,X1)),Y0],fill=RED,width=3);dr.line([t,Y1,min(t+16,max(X0,X1)),Y1],fill=RED,width=3);t+=28
          for t in(X0,X1):dr.line([t,Y0,t,Y1],fill=RED,width=3)
    e=lw if sw else 0;xl=(min(a[0],-2*lw if (sw and ang>2) or (not sw and len(m0)>1) else 9)-.04,max(b[0],2*lw if (sw and ang>2) or (not sw and len(m0)>1) else -9)+.04);zb=(-b[2]-.04,-a[2]+.04)
    if sw:zb=(min(zb[0],-hz[leaf[0]][2]-(lw+.04 if side>0 else 0)),max(zb[1],-hz[leaf[0]][2]+(lw+.04 if side<0 else 0)))
    y=1.15 if n!='老城重门' else 1.0;F.append(Fig('从上往下看，离地 1.15 米切开（上边是屋里；红线是门开的时候）' if y==1.15 else '从上往下看，离地 1 米切开（上边是屋里；红线是门开的时候）',[p for p in ps if p.lo[1]<y],'上',min(1150/(xl[1]-xl[0]),620),box=(*xl,*zb),cut=y,left=[[(-b[2],-a[2],'')]],unit='m',fs=28,extra=sweep))
    xc=(la[0]+lb[0])/2+.11;F.append(Fig(f'从上到下切开（X = {xc:.2f}），往左看；左边是街',[p for p in ps if not('右' in p.node)],'右',min(1500/(b[1]-a[1]),900/(b[2]-a[2]) if deep else 620),cut=xc,left=[[(0,gap,''),(gap,lb[1],'门扇 '),(lb[1],b[1],'')] if b[1]-lb[1]>.02 else [(gap,lb[1],'门扇 ')]],bottom=[[(-b[2],-a[2],'')]],unit='m',fs=28,calls='all'))
    op={'门':'两扇往街上开，贴墙' if n=='沙漠店门' else '往街上开' if side>0 else '往屋里开','推拉门':f'往右推 {TR:.3f} 米，跟不动的那扇叠在一起','自动门':f'两扇往两边滑开，各滑一扇的宽（{lw:.2f} 米）'}[ty]
    rows=[['开法',op],['门扇',f'{len(leaf)} 扇，{lw:.3f} × {lh:.3f} × {lt:.3f} 米'],['离地',f'{gap*1000:.0f} 毫米'],['全宽 × 全高 × 前后',f'{b[0]-a[0]:.3f} × {b[1]-min(0,a[1]):.3f} × {b[2]-a[2]:.3f}']]
    for x in leaf:rows.append([('转轴 ' if sw else '原点 ')+x,f'X {org[x][0]:.3f}，Z {org[x][2]:.3f}'])
    if '连杆' in org:rows.append(['连杆原点',f'X {org["连杆"][0]:.3f}，Z {org["连杆"][2]:.3f}'])
    if sz:rows.append(['真的约重',f'{sz["重约公斤"]} 公斤'])
    rows+=[['零件',f'{len(ps)} 件，{len(G)} 种'],['三角形',f'{tr:,}']];F.append(Text('主要的数',rows,fs=28));page(f'{D}/1_外形和剖面.jpg',T+'　外形和剖面（单位：米）',F,R)
    d=dict(开法=op,门扇宽=v4(lw),门扇高=v4(lh),门扇厚=v4(lt),离地=v4(gap),**{x+'原点':[v4(t) for t in org[x]] for x in nd if x!='框'})
    F=[];hd=[p for p in ps if p.node==m0[0] and p.name in('圆把手','压把手','长拉手','把手','直拉手','门环','横拉手','拉手槽','拇指片','钥匙孔板')] or [p for p in ps if p.node==m0[0] and p.name in('竖边框',)];h0,h1=bb(hd);cx,cy=(h0+h1)[0]/2,(h0+h1)[1]/2;r=max(.17,(h1-h0)[:2].max()/2+.04)
    if ty=='自动门':cx=0;cy=1.02;r=.22
    K=min(700/(2*r),2000);bx=(cx-r,cx+r,cy-r,cy+r);t1,t2=('两扇中间，街上这面','两扇中间，屋里这面') if ty=='自动门' else ('把手，街上这面','把手，屋里这面')
    F.append(Fig(t1,ps,'前',K,box=bx,frame=True,bar=100,fs=26,calls='all'));F.append(Fig(t2,ps,'后',K,box=(-bx[1],-bx[0],bx[2],bx[3]),frame=True,bar=100,fs=26,calls='all'))
    front=[p for p in ps if p.c[2]>-1] if deep else ps;q=bb([p for p in front]);zz=(-q[1][2]-.01,-q[0][2]+.01) if not deep else (-.12,.52)
    yc=cy if ty!='自动门' else 1.2;F.append(Fig(f'横切（离地 {yc*1000:.0f}），{"两扇中间" if ty=="自动门" else "把手这边"}，上边是屋里',[p for p in front if p.lo[1]<yc],'上',min(1500,760/(2*r)),box=(cx-r,cx+r,*zz),cut=yc,frame=True,bar=100,fs=26,calls='all'))
    ex=(a[0]-.005,la[0]+.16) if ty!='门' or hz[leaf[0]][0]<0 else (lb[0]-.16,b[0]+.005);yh=kn[len(kn)//2].c[1] if kn else 1.2
    F.append(Fig(f'横切（离地 {yh*1000:.0f}），{"合页" if kn else "门边"}这边，上边是屋里',[p for p in front if p.lo[1]<yh],'上',min(1500,800/(ex[1]-ex[0])),box=(*ex,*zz),cut=yh,frame=True,bar=100,fs=26,calls='all'))
    if kn:
      k0=min(kn,key=lambda p:abs(p.c[1]-.25));F.append(Fig('下面的合页',ps,'前' if side>0 else '后',2200,box=(lambda u:(u-.12,u+.12,k0.c[1]-.12,k0.c[1]+.12))(k0.c[0] if side>0 else -k0.c[0]),frame=True,bar=50,fs=26,calls='all'))
    zc=(la[2]+lb[2])/2;zr=(-q[1][2]-.01,-q[0][2]+.01) if not deep else (-.12,.52)
    nr=[p for p in front if '右' not in p.node];F.append(Fig('上边切开，往左看（左边是街）',nr,'右',1300,box=(*zr,lb[1]-.2,min(b[1]+.01,lb[1]+.34)),cut=xc,frame=True,bar=100,fs=26,calls='all'));F.append(Fig('下边切开，往左看（左边是街）',nr,'右',1300,box=(*zr,a[1]-.01,a[1]+.34),cut=xc,frame=True,bar=100,fs=26,calls='all'))
    page(f'{D}/2_细部.jpg',T+'　细部',F,R,note='斜线是切到的地方。号码就是零件表里的号。')
    head='原点是门洞下边正中的墙面，街上是 +Z，屋里是 -Z。门是关着的样子。'+('　'+'；'.join(f'{k}：{v}' for k,v in sz.items() if k in('做法','合页','把手','门槛','别的'))+'。' if sz else '')
  sh={i:shape(q[0]) for i,q in enumerate(G,1)};cat='3_每个零件.jpg' if ty!='风幕机' else '2_每个零件.jpg';catalog(f'{D}/{cat}',T+'　每个零件（单位：毫米）',G,R,shapes=sh);H=[]
  for x in nd:
    k=[i for i,q in enumerate(G,1) if any(p.node==x for p in q)];H.append(f'`{x}`：'+'、'.join(f'{u[0]}' if len(u)==1 else f'{u[0]}～{u[-1]}' for u in (lambda k:[[y for _,y in z] for _,z in __import__('itertools').groupby(enumerate(k),lambda t:t[1]-t[0])])(k))+' 号')
  md='4_零件表.md' if ty!='风幕机' else '3_零件表.md';js=table(n,G,sh,(),f'从 `模型/{n}.glb` 直接量。大小是宽（X）× 高（Y）× 前后（Z），单位毫米。中心是米，整个模型的坐标。{head}图上的号就是这里的号。\n\n每个节点有哪几号：'+'；'.join(H)+'。左右两扇一样大的算同一号。',f'{D}/{md}')
  for j,q in zip(js,G):j['节点']=[p.node for p in q] if len({p.node for p in q})>1 else q[0].node;j['第二套UV的x']=q[0].mc
  json.dump(dict(名字=n,单位='零件大小和剖线是毫米，中心和主要的数是米',坐标='右 +X，上 +Y，街上 +Z',数=dict(总高=v4(b[1]-a[1]),全宽=v4(b[0]-a[0]),前后=v4(b[2]-a[2]),最高=v4(b[1]),最低=v4(a[1]),**d),三角形=tr,零件=js),open(f'{D}/数.json','w'),ensure_ascii=False,separators=(',',':'))
  return n,len(ps),len(G),[p.name for p in ps if p.name in('木件','嵌板?')][:3]
if __name__=='__main__' and OUT!='-':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/模型/*.glb')) if not ONLY or os.path.basename(f)[:-4] in ONLY]
  with Pool(4) as P:
    for r in P.imap_unordered(one,fs):print(*r,flush=True)
if __name__=='__main__' and OUT=='-':
  for f in sorted(glob.glob(SRC+'/模型/*.glb')):
    ps,_=load(f);G={}
    for p in ps:G.setdefault((p.node,p.name,p.label),[]).append(p)
    print('##',os.path.basename(f)[:-4]);print(' | '.join(f'{k[0]} {k[1]}·{k[2]} {len(v)} '+'/'.join(sorted({'x'.join(f'{x*1000:.0f}' for x in p.size) for p in v}))[:70] for k,v in G.items() if k[0] in('框','门扇','门扇_左','连杆','风幕机')))
