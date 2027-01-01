# 船的图纸：python3 boats.py 船夹 出夹 [名字…]。只画「近」那一档；出夹写 - 只列名字
import sys,os,io,json,glob,math,eng,numpy as np
from PIL import Image
from sheet import *
from common import *
SRC,OUT=(sys.argv[1:3]+['',''])[:2];ONLY=sys.argv[3:]
ML=dict(paint='漆面',wood='木',cloth='布和绳',metal='金属',rubber='橡胶',glass='玻璃',light='会亮的灯')
bb=lambda q:(np.min([p.lo for p in q],0),np.max([p.hi for p in q],0))
def tex(g):
  T={}
  for i,m in enumerate(g.j['materials']):
    b=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
    if b:
      im=g.j['images'][g.j['textures'][b['index']]['source']];v=g.j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);T[i]=np.asarray(Image.open(io.BytesIO(bytes(g.b[o:o+v['byteLength']]))).convert('RGB')).astype(float)/255
  return T
def name_(p,L0,W0,b0,b1,n):
  if p.node!='船身':
    k=p.node;s={'paint':'漆件','wood':'木件','cloth':'布和绳','metal':'金属件','rubber':'橡胶件','glass':'玻璃','light':'灯'}[p.mat];return f'{k}·{s}' if k!='里面_简' else '里面·'+s
  x,y,z=p.size;o=np.sort(p.size);cz=abs(p.c[2]);m=p.mat;long=x>.62*L0;thin=o[1]<.13 and o[2]>4*o[1]
  if m=='glass':return '窗玻璃'
  if m=='light':return '灯'
  if m=='rubber':
    if x>.4*L0:return '防撞胶条'
    if o[1]>.7*o[2] and o[0]<.55*o[2] and len(p.I)>60:return '轮胎护垫'
    return '橡胶件'
  if m=='cloth':
    if thin or (o[1]<.09 and o[2]>.3):return '绳'
    if o[0]<.35*o[1] and o[1]>.3:return '布和垫子'
    return '布和绳件'
  if m=='metal':
    if long:return '金属长条'
    if thin and y==o[2]:return '金属立杆'
    if thin:return '金属横杆'
    return '金属件' if o[2]>.15 else '小金属件'
  if long and m=='paint':
    if z>.3*W0 and p.hi[1]<.3*max(b1[1],1.) and p.lo[1]<b0[1]+.12*(-b0[1])+.01 and n!='小叶镇_天鹅船':return '船底'
    if y<.2*max(W0,.5) and z>.45*W0:return '甲板'
    if z<.62*W0 and cz>.15*W0:return '船舷漆面'
    if z>.5*W0:return '船壳'
    return '长漆条'
  if long:
    if cz<.06*W0 and z<.35*W0:return '龙骨和船头木'
    if cz>.15*W0:return '船边长木'
    return '长木板'
  w=m=='wood'
  if thin and y==o[2]:return ('桅杆' if y>2.2 else '木立柱') if w else '漆立柱'
  if y>2.5 and max(x,z)<.35:return '桅杆'
  if thin:return ('木条' if w else '漆条')
  if not w and x>.9 and y>.7 and z>.45*W0 :return '舱室'
  if y<.16 and min(x,z)>.3:return '平木板' if w else '平板'
  if w and z>.35*W0 and x<.3*max(z,1e-6) and y>.18:return '肋骨和横撑'
  if y==o[0] and o[1]<.35 and o[2]>.35:return '木板条' if w else '漆板条'
  if o[0]<.12*o[2] and y>.3:return '竖木板' if w else '竖板'
  if o[2]<.2:return '小木件' if w else '小漆件'
  return '木件' if w else '漆件'
ADD=json.load(open('boatadds.json')) if os.path.exists('boatadds.json') and OUT not in('-','') else {}
RI={'船边长木':'地板长条','长木板':'地板长条','龙骨和船头木':'地板长条','船舷漆面':'墙脚漆条','长漆条':'墙脚漆条','甲板':'楼板','船底':'楼板','船壳':'船舱壳','船壳漆面':'墙板'}
RN={'渡口村_竹排':{'船边长木':'竹竿','长木板':'长竹竿','龙骨和船头木':'中间竹竿','布和绳件':'扎竹的绳'},'千层湾_稻船':{'布和绳件':'稻草','绳':'稻草丝','布和垫子':'稻草捆'},'小叶镇_天鹅船':{'船壳':'天鹅身'},'西湾村_正在造的船':{'桅杆':'撑木'},'热带岛屿_带浮木的窄船':{'船边长木':'浮木'}}
def load(f):
  n=os.path.basename(f)[:-4];g=eng.Glb(f);pr=g.prims('近') or g.prims();T=tex(g);ps=eng.parts(pr);b0,b1=bb([p for p in ps if p.node!='过河的绳']);L0,_,W0=b1-b0
  J=g.j;node={q['name'].split('.')[0]:q for q in J['nodes']}
  for p in ps:
    i=np.unique(p.I);c=p.pr['C'][i,:3] if p.pr['C'] is not None else np.ones((len(i),3));c=eng.srgb(c)
    if p.mi in T and p.pr['UV'] is not None:
      t=T[p.mi];F=p.I;uv=p.pr['UV'][F].mean(1)%1.;k=np.linspace(0,len(F)-1,min(len(F),400)).astype(int);uv=uv[k];tx=t[(uv[:,1]*(t.shape[0]-1)).astype(int),(uv[:,0]*(t.shape[1]-1)).astype(int)];c=eng.srgb((np.clip(c.mean(0),0,1)**2.2)*(tx.mean(0)**2.2));p.tx=1
    else:c=np.median(c,0);p.tx=0
    p.rgb=np.clip(c,0,1);p.hex=eng.hexc(p.rgb);p.label=ML[p.mat]+('，有贴图' if p.tx else '');p.glass=.35 if p.mat=='glass' else 0;p.node=p.node.split('.')[0]
    if max(p.rgb)<.22:p.rgb=p.rgb*.6+.11
  for p in ps:p.name=name_(p,L0,W0,b0,b1,n)
  for p in ps:p.name=RN.get(n,RI if n.endswith('_里面') else {}).get(p.name,p.name)
  for nm,*q in ADD.get(n,[]):
    q=np.array(q);k=min(ps,key=lambda p:np.abs(np.r_[p.lo,p.hi]-q).max())
    if np.abs(np.r_[k.lo,k.hi]-q).max()<2e-3:k.name=nm;k.new=1
  return ps,g
def kinds(ps):
  C={}
  for g in eng.group(ps,tol=.004):C.setdefault(g[0].name,[]).append(g)
  return tuple(k for k,v in C.items() if len(v)>22)
if __name__=='__main__' and OUT=='-':
  for f in sorted(glob.glob(SRC+'/模型/*.glb')):
    n=os.path.basename(f)[:-4]
    if ONLY and n not in ONLY:continue
    ps,g=load(f);many=kinds(ps);G=number(ps,many=many,tol=.004);C={}
    for q in G:C.setdefault(q[0].name,[0,0]);C[q[0].name][0]+=1;C[q[0].name][1]+=len(q)
    print('##',n,len(G),'种 散的',many,' '.join(f'{k}{a}/{b}' for k,(a,b) in C.items()))

AX='从游戏模型直接量　坐标：船头 +X，上 +Y，站在船尾看船头右手边 +Z；高度 0 是水面'
MV={'共用_小渡轮':{'门_左':'沿轨往船头滑 1.07 米','门_右':'沿轨往船头滑 1.07 米','门_后':'绕竖轴往外开，量到 75 度','门_驾驶室':'绕竖轴往外开，量到 75 度'},'共用_渡轮':{'门_左':'绕竖轴往外开，到 70 度','门_右':'绕竖轴往外开，到 70 度','门_跳板':'往船尾放下来，量到 95 度'},'星川_水上巴士':{'门_左后':'往船尾滑 0.62 米','门_右后':'往船尾滑 0.62 米','门_左前':'往船头滑 0.62 米','门_右前':'往船头滑 0.62 米','门_船尾左':'往外边滑 0.5 米','门_船尾右':'往外边滑 0.5 米'},'共用_消防船':{'水炮_0':'绕竖轴转，一整圈都不碰','水炮_1':'绕竖轴转，一整圈都不碰','水炮_2':'绕竖轴转，一整圈都不碰'}}
MV0={'舵':'绕竖轴左右转，量到 35 度','舵柄':'跟舵一起转','网鼓':'绕横轴转一整圈','脚踏':'绕横轴转一整圈','动_舵轮':'绕自己的轴转','动_转盘':'绕竖轴转一整圈','电机':'绕竖轴左右转，量到 40 度','桨':'手里拿的，随人动','桨_左':'绕桨架划','桨_右':'绕桨架划','摇橹':'绕支点左右摇','橹':'绕橹桩左右摇','竹篙':'手里拿的，随人动','抄网':'手里拿的，随人动','灯':'挂着，轻轻晃','灯笼':'挂着，轻轻晃','挂灯的长杆':'放在两个叉上，拿起来用','方向把':'左右拨'}
if os.path.exists('boatmv.json'):
  for k,v in json.load(open('boatmv.json')).items():MV.setdefault(k,{}).update(v)
v4=lambda x:round(float(x),4)
def half(ps,x,ys):   # 一个站位上，各个高度船身外边离中线多远
  t=[eng.cut(p.pr['P'][p.I],0,x) for p in ps];t=[q for q in t if len(q)];
  if not t:return [None]*len(ys)
  t=np.concatenate(t);o=[]
  for y in ys:
    a,b=t[:,0],t[:,1];d=(a[:,0]-y)*(b[:,0]-y)<=0;a,b=a[d],b[d]
    if not len(a):o.append(None);continue
    f=np.where(abs(b[:,0]-a[:,0])>1e-9,(y-a[:,0])/np.where(abs(b[:,0]-a[:,0])>1e-9,b[:,0]-a[:,0],1),0);o.append(v4(np.abs(a[:,1]+(b[:,1]-a[:,1])*f).max()))
  return o
def water(y=0):
  def f(d,px,py):
    Y=py(y);x=0
    while x<d.im.size[0]:
      x+=1;break
  return f
def one(f):
  n=os.path.basename(f)[:-4];ps,g=load(f);D=f'{OUT}/{n}';os.makedirs(D,exist_ok=True);IN=n.endswith('_里面');org={}
  for q in g.j['nodes']:org.setdefault(q['name'].split('.')[0],np.array(q.get('translation',[0,0,0]),float))
  many=kinds(ps);nodes=[x for x in dict.fromkeys(p.node for p in ps)];G=number(ps,many=many,tol=.004,key=lambda g:(0 if g[0].node in('船身',) else 1,nodes.index(g[0].node),-round(max(p.hi[1] for p in g),1),-g[0].size.prod()))
  bo=[p for p in ps if p.node!='过河的绳'];a,b=bb(bo);L,H,W=b-a;T=n.replace('_','　');tr=sum(len(p.I) for p in ps);R=AX if not IN else '从游戏模型直接量　坐标跟外面那份一样：船头 +X，上 +Y，高度 0 是水面';mv=MV.get(n,{});rows=[['全长 × 全宽 × 全高',f'{L:.2f} × {W:.2f} × {H:.2f} 米']]
  dry=n=='西湾村_正在造的船' or IN
  def wl(d,px,py):
    if dry:return
    Y=py(0);x0,x1=px(a[0]-.5),px(b[0]+.5);x=x0
    while x<x1:d.line([(x,Y),(min(x+18,x1),Y)],fill=BLUE,width=3);x+=30
  def wlz(d,px,py):
    if dry:return
    Y=py(0);x0,x1=px(-9*W),px(9*W);x0=max(x0,px(-max(abs(a[2]),abs(b[2]))-.3*min(1,W/3)));x1=min(x1,px(max(abs(a[2]),abs(b[2]))+.3*min(1,W/3)));x=x0
    while x<x1:d.line([(x,Y),(min(x+18,x1),Y)],fill=BLUE,width=3);x+=30
  hd=[[(a[1],b[1],'全高 ')]] if dry else [[(a[1],0,'吃水 '),(0,b[1],'离水 ')]]
  S=min(2350/L,1500/H,900);F=[Fig('右边看过去（船头在右）',bo,'前',S,left=hd,bottom=[[(a[0],b[0],'全长 ')]],unit='m',fs=30,calls=16,extra=wl)]
  F.append(Fig('上面（船头在右）',bo,'上',S,left=[[(-b[2],-a[2],'全宽 ')]],unit='m',fs=30,calls=14))
  S2=min(1000/W,1500/H,S*2);F+=[Fig('船头',bo,'右',S2,right=hd,bottom=[[(-b[2],-a[2],'全宽 ')]],unit='m',fs=30,extra=wlz),Fig('船尾',bo,'左',S2,unit='m',fs=30,extra=wlz)]
  if not dry:rows+=[['吃水',f'{-a[1]:.2f} 米'],['离水最高',f'{b[1]:.2f} 米']]
  for k in nodes:
    if k in('船身','里面_简','过河的绳') or (k in org and not np.abs(org[k]).sum() and k not in mv):continue
    rows.append([k+' 的轴',f'{org[k][0]:.3f}，{org[k][1]:.3f}，{org[k][2]:.3f}　{mv.get(k) or MV0.get(k,"")}'])
  rows+=[['零件',f'{len(ps)} 件，{len(G)} 种'],['三角形（近的那档）',f'{tr:,}']];F.append(Text('主要的数（轴：前后，高，左右；单位米）',rows,fs=28));page(f'{D}/1_外形.jpg',T+'　外形（单位：米）',F,R,note=None if dry else '蓝色虚线是水面。号码就是零件表里的号。')
  # 剖面
  F=[];zc=.013 if not IN else -.21;F.append(Fig(f'从船头到船尾切开（离中线 {abs(zc)*1000:.0f} 毫米），船头在右',bo,'前',S,cut=zc,unit='m',fs=30,calls=14,extra=wl))
  hull=[p for p in ps if p.node=='船身' and p.size[0]>.45*L and p.name not in('舱室',) and p.mat in('paint','wood','metal') and p.lo[1]<(.35*b[1] if b[1]<4 else 2.2) and p.name not in('甲板','长漆条')] ;st=[];K=[];ha,hb=(a[0],b[0]);tab=None
  if hull and not IN:
    q0,q1=bb(hull);xs=np.linspace(q0[0]+.02*L,q1[0]-.02*L,11);top=np.percentile([p.hi[1] for p in hull],50);ys=np.linspace(q0[1],min(top,q1[1]),9)[1:];tab=dict(站位X=[v4(x) for x in xs],高度Y=[v4(y) for y in ys],半宽=[half(hull,x,ys) for x in xs],说明='每个站位、每个高度，船身外边离中线多远（米）；null 是那里没有船身')
  n5=[.06,.27,.5,.73,.93] if not IN else [.15,.38,.62,.85];S3=min(3300/len(n5)/W*.86,900/H,S*2.2)
  for t in n5:
    x=a[0]+L*t;q=[p for p in bo if p.hi[0]>x-.0 - 0 and p.lo[0]<=x] if 0 else bo;F.append(Fig(f'X = {x:.2f} 切开，往船尾看',q,'右',S3,cut=x,unit='m',fs=28,extra=wlz,bottom=[[(-hb_[1],-hb_[0],'')]] if (hb_:=zr(bo,x)) else []))
  if IN:
    for h in {'共用_小渡轮_里面':(2.75,5.15),'共用_渡轮_里面':(4.0,6.9),'星川_水上巴士_里面':(2.75,)}[n]:F.append(Fig(f'高度 {h:.2f} 横切，从上往下看',[p for p in bo if p.lo[1]<h],'上',S,cut=h,unit='m',fs=30,calls=16))
  elif not dry:F.append(Fig('水面那么高横切，从上往下看（水线的形状）',[p for p in bo if p.lo[1]<.004],'上',S,cut=.004,unit='m',fs=30))
  if tab:
    J=[0,1,2,3,4,5,6,7,8,9,10];F.append(Text('船身外边离中线多远（米）：横的是前后位置 X，竖的是高度',[['高度 \\ X']+[f'{tab["站位X"][i]:.2f}' for i in J]]+[[f'{tab["高度Y"][k]:.2f}']+['' if tab['半宽'][i][k] is None else f'{tab["半宽"][i][k]:.3f}' for i in J] for k in range(len(ys)-1,-1,-1)],fs=26))
  page(f'{D}/2_剖面.jpg',T+'　剖面（单位：米）',F,R,note='斜线是切到的地方。'+('' if dry else '蓝色虚线是水面。'))
  # 细部：上面分段，两头，会动的
  F=[];k=max(1,min(4,int(round(L/max(W,1)/1.4))));k=min(k,3);top=[p for p in bo if not(H>3.5 and p.lo[1]>.72*b[1] and p.size[0]*p.size[2]>.15*L*W)] if not IN else [p for p in bo if p.lo[1]<{'共用_小渡轮_里面':2.9,'共用_渡轮_里面':4.3}.get(n,3.1)]
  for i in range(k):
    x0,x1=a[0]+L*i/k-.02*L,a[0]+L*(i+1)/k+.02*L;F.append(Fig(f'上面第 {i+1} 段（从船尾数）',top,'上',min(1000/(x1-x0),900),box=(x0,x1,-b[2]-.02,-a[2]+.02),frame=True,fs=26,calls=15,bar=100 if L<12 else 500))
  if not IN:
    r=min(.2*L,H*.9,W*1.2)
    h0,h1=bb([p for p in bo if p.node=='船身'])
    for t,x0 in(('船头，右边看',h1[0]-r),('船尾，右边看',h0[0]-.02*r)):
      yy=[p for p in bo if p.hi[0]>x0 and p.lo[0]<x0+r and p.node=='船身' and p.size[1]<H*.7] or [p for p in bo if p.hi[0]>x0 and p.lo[0]<x0+r];yc=(min(p.lo[1] for p in yy)+min(max(p.hi[1] for p in yy),min(p.lo[1] for p in yy)+r*1.05))/2;F.append(Fig(t,bo,'前',min(1000/(r*1.05),1500),box=(x0,x0+r*1.04,yc-r*.55,yc+r*.55),frame=True,fs=26,calls=14,bar=100 if r<2.5 else 500))
  for nd in nodes:
    if nd in('船身','里面_简','过河的绳'):continue
    me=[p for p in ps if p.node==nd];lo,hi=bb(me);z=hi-lo
    if nd not in org or (not np.abs(org[nd]).sum() and nd not in mv):continue
    if nd.startswith('门_右') or nd in('水炮_2','吊臂_1','桨_右'):continue
    v='右' if z[0]==z.min() and z[0]<.5*np.sort(z)[1] else '前' if z[2]<=z[1]*1.4 or z[1]>.5*z[0] else '上';e0,e1=extent(me,v);w=e1-e0;F.append(Fig(f'会动的：{nd}',me,v,min(760/w[0],760/w[1],2500),left=[[(e0[1],e1[1],'')]],bottom=[[(e0[0],e1[0],'')]],unit='m',fs=26,calls=10))
  page(f'{D}/3_细部.jpg',T+'　细部',F,R,note='号码就是零件表里的号。')
  sh={i:shape(q[0]) if q[0].name not in many else None for i,q in enumerate(G,1)};N=72;c=[G[i:i+N] for i in range(0,len(G),N)]
  for p in ps:p.skip=0
  for i,q in enumerate(c):catalog(f'{D}/4_每个零件{"" if len(c)==1 else f"_{i+1}"}.jpg',T+'　每个零件（单位：毫米）'+('' if len(c)==1 else f'　第 {i+1} 张，共 {len(c)} 张'),q,R,shapes={k:(v or shape(G[k-1][0])) for k,v in sh.items()},side=260,fs=22)
  js=table(n,G,sh,many,f'从 `模型/{n}.glb` 里近的那一档直接量。大小是前后（X）× 高（Y）× 左右（Z），单位毫米。中心是米，整条船的坐标：船头 +X，上 +Y，高度 0 是水面。图上的号就是这里的号。名字是看零件的材料、大小和位置起的，只为好找。',f'{D}/5_零件表.md')
  for j,q in zip(js,G):j['节点']=sorted({p.node for p in q}) if len({p.node for p in q})>1 else q[0].node
  d=dict(长=v4(L),宽=v4(W),高=v4(H),最低=v4(a[1]),最高=v4(b[1]))
  if not dry:d.update(吃水=v4(-a[1]),离水最高=v4(b[1]))
  json.dump(dict(名字=n,单位='零件大小和剖线是毫米，中心和主要的数是米',坐标='船头 +X，上 +Y，右边 +Z，高度 0 是水面',数=d,会动的={k:dict(轴=[v4(x) for x in org[k]],怎么动=mv.get(k) or MV0.get(k,'')) for k in nodes if k not in('船身','里面_简','过河的绳') and (np.abs(org.get(k,np.zeros(3))).sum() or k in mv)},船身外形=tab,三角形=tr,零件=js),open(f'{D}/数.json','w'),ensure_ascii=False,separators=(',',':'))
  return n,len(ps),len(G),len(c),sum(os.path.getsize(f'{D}/{x}') for x in os.listdir(D))//1024
def zr(ps,x):
  t=[eng.cut(p.pr['P'][p.I],0,x) for p in ps if p.lo[0]<=x<=p.hi[0]];t=[q.reshape(-1,2)[:,1] for q in t if len(q)]
  if not t:return None
  t=np.concatenate(t);return t.min(),t.max()
if __name__=='__main__' and OUT!='-':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/模型/*.glb'),key=lambda f:-os.path.getsize(f)) if (not ONLY or os.path.basename(f)[:-4] in ONLY) and not (os.environ.get('SKIP') and os.path.exists(f'{OUT}/{os.path.basename(f)[:-4]}/数.json'))]
  with Pool(4) as P:
    for r in P.imap_unordered(one,fs):print(*r,flush=True)
