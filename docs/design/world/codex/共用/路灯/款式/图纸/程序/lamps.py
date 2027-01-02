# 路灯的图纸：python3 lamps.py 款式夹 出夹 [地方…]。一款一个夹子：高、低、墙上
import sys,os,json,glob,re,math,eng,numpy as np
from sheet import *
from common import *
SRC,OUT=(sys.argv[1:3]+['',''])[:2];ONLY=sys.argv[3:];MANY=()
src=(lambda p:open(p).read() if os.path.exists(p) else '')(SRC+'/lamp4.gd')
# 材质：底色、深色、哪一类，直接读 lamp4.gd 的 stuff()
KN={0:'陶',1:'铸铁',2:'黄铜',3:'木头',4:'瓦',5:'石头',6:'拉丝金属',7:'上漆',8:'劈开的木头',9:'树皮',10:'竹子',11:'草和绳',12:'河里的圆石',13:'夯土',14:'上釉的瓷砖'}
STUFF={m[0]:(m[1],m[2],m[3]) for m in re.findall(r'^\t\t"([^"]+)": return sh\("stuff",\{kind=(\d+),base=col\("(\w+)"\),dark=col\("(\w+)"\)',src,re.M)}
SPEC=[(m[0],m[1],(m[2],m[3],m[4])) for m in re.findall(r'if place\.begins_with\("([^"]+)"\) and n=="([^"]+)": return sh\("stuff",\{kind=(\d+),base=col\("(\w+)"\),dark=col\("(\w+)"\)',src)]
# 会亮的材质：最亮、中间、边上（着色器里的线性数，换成 sRGB；超过 1 的算 1），图上用哪一个，透不透
L=lambda *v:eng.hexc(eng.srgb(v));GLOW={'光_叶':(L(1.12,.98,.68),L(.92,.76,.38),L(.045,.15,.085),1,0),'光_透镜':(L(1.35,1.18,.84),L(1,.74,.36),L(.1,.42,.5),1,0),'光_蜜':(L(1.3,.98,.48),L(1,.56,.11),L(.5,.13,.02),1,0),'光_月':(L(.98,.84,.6),L(.8,.6,.42),L(.2,.22,.46),0,0),'光_灯罩':(L(1.05,.72,.34),L(.42,.52,.66),L(.42,.52,.66),1,.3),'光_焰':(L(1.7,1.45,.95),L(1.6,.92,.36),L(.55,.7,1.1),1,0),'光_云':(L(1.28,1.08,.8),L(.98,.8,.66),L(.5,.54,.86),0,0),'光_炭':(L(1.7,1.25,.62),L(1.5,.85,.36),L(1.35,.46,.1),1,0),'光_帆':(L(1.18,.88,.46),L(1,.55,.2),L(.42,.15,.07),1,0),'光_贝':(L(1.02,.8,.62),L(.75,.63,.66),L(.6,.46,.52),0,0),'光_伞':(L(1.25,1.02,.78),L(1.05,.7,.56),L(.8,.3,.34),1,0),'光_穗':(L(1.22,.78,.28),L(.92,.5,.16),L(.62,.25,.05),0,0),'光_纸筒':(L(1.1,.82,.42),L(1.08,.72,.32),L(.85,.36,.1),1,0),'光_拱':(L(1.5,1.22,.8),L(1.2,.9,.53),L(.95,.58,.26),1,0),'光_纸':(L(1.04,.85,.54),L(1,.56,.2),L(.78,.2,.05),1,0),'光_玻璃':(L(1.5,1.35,.99),L(1,.7,.3),L(.1,.55,.52),1,.45),'光_井':(L(1.55,.92,.4),L(1.1,.56,.22),L(.62,.2,.045),1,0),'光_缝':('#ffa447',)*3+(0,0),'光_白':('#ffe9c6',)*3+(0,0),'光_芯':('#ffe9bf',)*3+(0,0),'光_槽':('#ffd79a',)*3+(0,0)}
GW={'光_叶':'透光的叶面','光_透镜':'灯塔透镜玻璃','光_蜜':'蜂巢纹的蜜色玻璃','光_月':'奶白玻璃','光_灯罩':'清玻璃灯罩','光_焰':'煤气火苗','光_云':'奶白玻璃','光_炭':'裂缝里的光','光_帆':'编的帆','光_贝':'透光的贝壳','光_伞':'油纸','光_穗':'一粒粒的谷子','光_纸筒':'暖色的纸和玻璃','光_拱':'有棱的暖玻璃','光_纸':'有枫叶影的纸','光_玻璃':'吹出来的花苞玻璃','光_井':'缝里的光','光_缝':'刀口里的光','光_白':'灯条','光_芯':'灯芯','光_槽':'光槽'}
CN='一二三四五六七八九十';sq=lambda a,i,j:[f'{a}{k}' for k in range(i,j+1)]
N={'云端城市':['顶上铜杆','白石柱']+sq('云片',1,4)+['柱身铜箍'],'云端城市w':['墙片']+sq('云片',1,3),
'千层湾':['柱顶木帽','木柱']+[x for i in range(1,6) for x in(f'梯田木边{i}',f'暖玻璃{i}')]+['石脚'],'千层湾w':['墙板']+[x for i in range(1,4) for x in(f'梯田木边{i}',f'暖玻璃{i}')],
'小叶镇':['后叶外面','后叶发光面','后叶叶脉','前叶外面','前叶发光面','前叶叶脉','光滴','叶托','铁柱']+sq('柱脚叶片',1,5)+['柱脚','石脚'],'小叶镇w':['左叶外面','左叶发光面','左叶叶脉','右叶外面','右叶发光面','右叶叶脉','光滴','墙片','弯臂'],
'小村子':['木帽','柱头弯木','灯芯','木柱','铁箍','石脚'],'小村子w':['墙板','木帽','弯木','灯芯','底托'],
'旧城区':['中灯罩','前灯罩','前火苗','中火苗','后灯罩','前灯座','后火苗','前弯臂','中灯座','铁柱','后灯座','后弯臂','弯臂卷花','石脚'],'旧城区w':['灯罩','火苗','墙片','卷花','灯座','弯臂'],
'星川':['高片外壳','高片里面','高片光条','矮片外壳','矮片里面','矮片光条','底座'],'星川w':['叶片里面','叶片外壳','光条','墙片'],
'枫林城':['宝顶','瓦面','檐底','柱顶木块','上木框','灯纸','角柱','中竖条']+sq('竖格条',1,3)+sq('上短格条',1,3)+['上横框','下横框']+sq('下短格条',1,2)+['底木框','石脚'],'枫林城w':['瓦面','檐底','上下底板','角木条','灯纸','侧竖格条','下短格条','横隔'],
'森林小镇':['顶结']+sq('细枝',1,11)+['蜂巢玻璃']+sq('弯树干',1,5)+['铜箍','下铜箍','石脚'],'森林小镇w':['墙板']+sq('细枝',1,9)+['蜂巢玻璃'],
'樱花小镇':['伞头','伞面']+sq('伞骨',1,9)+['漆杆']+sq('撑骨',1,5)+['灯芯']+sq('撑骨',6,9)+['伞托','铜箍','下漆箍','石脚'],'樱花小镇w':['伞头','墙片','伞面']+sq('伞骨',1,7)+sq('撑骨',1,3)+['灯芯','弯臂']+sq('撑骨',4,6)+['伞托'],
'沙漠绿洲':['顶沿','塔顶','瓷砖乙','瓷砖丙','瓷砖甲','砖下线脚','木头挑梁','光井','四角土柱','直缝土条1','直缝土条2','横木格','塔底','木柱','托梁','斜撑','上铜箍','下铜箍','砂岩脚'],'沙漠绿洲w':['顶沿','塔顶','瓷砖丙','瓷砖乙','瓷砖甲','木头挑梁','靠墙挑梁','光井','四角土柱','直缝土条','横木格','塔底','横托木','挑木','斜撑'],
'海边小镇':['顶尖','灯顶','铜柱']+sq('透镜圈',1,3)+['灯芯']+sq('透镜圈',4,11)[:8]+['栏杆扶手','栏杆条','透镜圈12','铜座','平台','灯塔柱','上蓝圈','下蓝圈','石脚'],'海边小镇w':['顶尖','灯顶','墙片','铜柱']+sq('透镜圈',1,3)+['灯芯']+sq('透镜圈',4,12)+['铜座','弯臂'],
'灯河港':['中花苞','中灯芯','边花苞','中花瓣1','中花瓣2','边灯芯','中花托','柱头','边花瓣1','边花瓣2','边花托','卷叶1','卷叶2','弯臂1','弯臂2','柱头铜箍','铁柱','柱脚','柱脚铜箍','石脚'],'灯河港w':['花苞','灯芯','花瓣1','花瓣2','花托','墙片','弯臂','卷叶','铜坠'],
'热带岛屿':['帆','后帆竿','前帆竿','横竿','火光','绳结','竹竿','竹节圈1','竹节圈2','竹节圈3','黑石脚'],'热带岛屿w':['帆','左帆竿','右帆竿','横竿','墙片','火光','弯托'],
'白鹤城':['圆圈','月亮','圈托','铁柱','柱脚套','石脚'],'白鹤城w':['圆圈','短钉','月亮'],'红岩村':['陶卷']+[x for i in range(1,6) for x in(f'刀口边{i}',f'刀口的光{i}')]+['光槽','石脚'],'红岩村w':['陶卷','光槽','石托'],
'贝壳岛':['尖螺']+sq('铜爪',1,3)+['白石柱'],'贝壳岛w':['尖螺','墙片','弯托'],'长桥镇':['顶帽','横梁','中柱块','桥拱','铆钉','拱里玻璃','柱顶板','波形铁条','四角铁','柱脚套','石脚'],'长桥镇w':['顶板','墙片','桥拱','铆钉','拱里玻璃'],
'雪山村庄':['顶尖','尖铜帽']+sq('树皮片',1,5)+sq('劈木片',1,7)+['炭光']+sq('劈木片',8,10)+['铁托盘','木柱','石脚'],'雪山村庄w':['顶尖','尖铜帽','墙板','帽撑']+sq('树皮片',1,5)+sq('劈木片',1,4)+['炭光']+sq('劈木片',5,10)+['托木','斜撑'],
'雪笠村':['蓑衣外层','草绳','蓑衣里层','灯芯','灯筒木箍','油纸灯筒','木柱','石脚'],'雪笠村w':['蓑衣','草绳','灯芯','墙板','灯筒木箍','油纸灯筒','托木'],
'雾泉乡':['顶木','百叶1','光筒']+sq('百叶',2,7)+['木柱','百叶8','托木','石脚'],'雾泉乡w':['墙板','顶木','百叶1','光筒','横木']+sq('百叶',2,6),
'鹿鸣原':['麦秆1','麦穗1','麦秆2','麦芒1甲','麦秆3','麦芒1乙','麦穗2','麦穗3','麦芒2甲','麦芒3甲','麦芒2乙','麦芒3乙']+sq('柱脚麦叶',1,7)+['石脚'],'鹿鸣原w':['麦秆1','麦穗1','麦秆2','麦芒1','麦穗2','麦芒2甲','麦秆3','麦芒2乙','麦穗3','麦芒3甲','麦芒3乙','铜扣']}
ADD=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/lampadds.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/lampadds.json') else {};NEW={'小横木','小柱'}|{a[0] for v in ADD.values() for a in v}
def lift(v,A):
  a,b,d,s=A;y=v[:,1];t=np.clip((y-a)/(b-a),0,1);k=1+(s-1)*t*t*(3-2*t)
  return np.c_[v[:,0]*k,np.where(y<a,y,np.where(y<b,a+(y-a)*(1+d/(b-a)),b+d+(y-b)*s)),v[:,2]*k]
def drop(v,A):   # lift 倒过来（低的那款没有放大）
  a,b,d,s=A;y=v[:,1];return np.c_[v[:,0],np.where(y<a,y,np.where(y<b+d,a+(y-a)/(1+d/(b-a)),y-d)),v[:,2]]
def paint(p,pl):
  p.glass=0
  if p.mat in GLOW:
    g=GLOW[p.mat];p.hex=g[g[3]];p.label='会亮，'+GW[p.mat];p.glass=g[4]
  else:
    k=next((s for a,m,s in SPEC if m==p.mat and pl.startswith(a)),None) or STUFF[p.mat];p.hex='#'+k[1];p.label=p.mat;p.stuff=k
  p.rgb=np.array([int(p.hex[i:i+2],16) for i in(1,3,5)])/255
  if max(p.rgb)<.25:p.rgb=p.rgb*.6+.11
def load(f):
  n=os.path.basename(f)[:-4];pl=n.split('_')[0];g=eng.Glb(f);ps=eng.parts(g.prims());E=[q['extras'] for q in g.j['nodes'] if q.get('extras')];A=next((e['lift'] for e in E if 'lift' in e),None);li=[e for e in E if 'p' in e]
  for p in ps:p.name='';paint(p,pl)
  for p in ps:   # 2027 年 1 月 1 日接灯头时加的
    x,y,z=p.size
    if pl=='雾泉乡' and p.mat=='木' and max(x,z)<.2 and min(x,z)<.027:
      if max(x,z)<.027 and y<.11 and y>.03:p.name='小柱'
      elif y<.027:p.name='小横木'
    if pl=='枫林城' and p.mat=='木' and y<.038 and .19<min(x,z)<.28 and '檐' not in n:p.name='六角板'
    if pl=='雪山村庄' and '墙' not in n and p.mat=='旧铁' and max(x,z)<.2:p.name='帽撑'
    if pl=='海边小镇' and p.mat=='铜' and y<.014 and x>.2:p.name='圆底板'
  for m,mt,lo,hi in ADD.get(n,[]):   # 第二轮加的，照 lampadds.json 起名
    for p in ps:
      if p.mat==mt and max(np.abs(p.lo-lo).max(),np.abs(p.hi-hi).max())<.001:p.name=m
  w=n.split('_')[-1] not in('高','低');key=pl+('w' if w else '')
  if n.endswith('_低'):   # 照抬高的算法换到高的那款，位置对上就用它的名字
    H=load(f.replace('_低.glb','_高.glb'))
    if A:
      er=0;U=list(H[0])
      for p in ps:
        V=lift(drop(p.V,A),H[1]);lo,hi=V.min(0),V.max(0);q=min([q for q in U if q.mat==p.mat],key=lambda q:max(np.abs(q.lo-lo).max(),np.abs(q.hi-hi).max()));er=max(er,np.abs(q.lo-lo).max(),np.abs(q.hi-hi).max());U.remove(q);p.name=q.name
      g.er=er
    else:
      for m in {p.mat for p in ps}:
        for a,b in zip(sorted([p for p in ps if p.mat==m and not p.name],key=lambda p:(-round(p.c[1],2),-p.size.prod())),sorted([p for p in H[0] if p.mat==m and p.name not in NEW],key=lambda p:(-round(p.c[1],2),-p.size.prod()))):a.name=b.name
  else:
    G=eng.group([p for p in ps if not p.name],tol=.0025);G.sort(key=lambda g:(-round(max(p.hi[1] for p in g),2),-g[0].size.prod()));assert len(G)==len(N[key]),(n,len(G),len(N[key]))
    for q,a in zip(G,N[key]):
      for p in q:p.name=a
  return ps,A,li,g
bb=lambda q:(np.min([p.lo for p in q],0),np.max([p.hi for p in q],0))
def num(ps):
  G=eng.group(ps,tol=.0025);O={}
  for g in G:
    t=max(p.hi[1] for p in g);O[g[0].name]=max(O.get(g[0].name,-9),t)
  G.sort(key=lambda g:(-round(O[g[0].name],2),g[0].name,-g[0].size.prod()))
  for i,g in enumerate(G,1):
    g.sort(key=lambda p:(-round(p.c[1],3),round(p.c[0],3),p.c[2]))
    for p in g:p.no=i
  return G
R_='从游戏模型直接量　坐标：上 +Y，马路 +Z，脚在原点';v4=lambda x:round(float(x),4)
def one(pl):
  F0={os.path.basename(f)[:-4].split('_',1)[1]:f for f in glob.glob(f'{SRC}/模型/{pl}_*.glb')};st=next(k for k in F0 if k.endswith('_高'))[:-2];wk=next(k for k in F0 if not k.endswith(('_高','_低')))
  D=f'{OUT}/{pl}';os.makedirs(D,exist_ok=True);M={k:load(F0[f'{st}_{k}']) for k in('高','低')};M['墙上']=load(F0[wk]);GS={k:num(M[k][0]) for k in M};T=f'{pl}　路灯';er=getattr(M['低'][3],'er',None)
  h,l,w=(M[k][0] for k in('高','低','墙上'));B={k:bb(M[k][0]) for k in M};Hh,Hl=B['高'][1][1],B['低'][1][1];lt={k:M[k][2] for k in M};A=M['高'][1]
  ft=lambda ps:eng.cutbox([p for p in ps if p.lo[1]<.03],1,.03);f0,f1=ft(h)
  lowm=[p for p in h if p.lo[1]<.01];f0=np.min([p.V[p.V[:,1]<.45].min(0) for p in lowm if (p.V[:,1]<.45).any()],0);f1=np.max([p.V[p.V[:,1]<.45].max(0) for p in lowm if (p.V[:,1]<.45).any()],0)
  S=min(2100/Hh,420);F=[];yl={k:lt[k][0]['p'][1] for k in M}
  def dot(k,view):
    def f(d,px,py):
      for e in lt[k][:1]:
        x,y,z=e['p'];a=dict(前=x,后=-x,右=-z,左=z)[view];X,Y=px(a),py(y)
        for r in(13,):d.ellipse([X-r,Y-r,X+r,Y+r],outline=RED,width=4);d.line([X-20,Y,X+20,Y],fill=RED,width=3);d.line([X,Y-20,X,Y+20],fill=RED,width=3)
    return f
  for k,ps in(('高',h),('低',l)):
    b0,b1=B[k];H=b1[1];lk=B[k];pad=max(.02,(lt[k][0]['p'][2] if 1 else 0))
    F.append(Fig(f'{k}的，前面（从马路看）',ps,'前',S,left=[[(0,yl[k],'真灯平均 ')],[(0,H,'高 ')]],bottom=[[(f0[0],f1[0],'脚 ')],[(b0[0],b1[0],'全宽 ')]],unit='m',fs=28,calls='all' if k=='高' else None,extra=dot(k,'前')))
    F.append(Fig(f'{k}的，右面（左边是马路）',ps,'右',S,box=(min(-b1[2],-lt[k][0]['p'][2]-.06),max(-b0[2],-lt[k][0]['p'][2]+.06),0 if b0[1]>-.01 else b0[1],H),bottom=[[(-f1[2],-f0[2],'脚 ')],[(-b1[2],-b0[2],'前后 ')]],unit='m',fs=28,extra=dot(k,'右')))
    if k=='高':F.append(Fig('高的，后面',ps,'后',S*.62,bottom=[[(-b1[0],-b0[0],'')]],unit='m',fs=28))
  bw=max(B['高'][1][0]-B['高'][0][0],B['高'][1][2]-B['高'][0][2]);F.append(Fig('高的，上面（下边是马路）',h,'上',min(620/bw,900),left=[[(-B['高'][1][2],-B['高'][0][2],'')]],bottom=[[(B['高'][0][0],B['高'][1][0],'')]],unit='m',fs=28))
  rows=[['总高',f'高 {Hh:.3f}，低 {Hl:.3f} 米'],['真的灯平均离地',f'高 {yl["高"]:.3f}，低 {yl["低"]:.3f} 米'],['石脚（宽 × 前后）',f'{f1[0]-f0[0]:.3f} × {f1[2]-f0[2]:.3f} 米'],['全宽 × 前后',f'高 {B["高"][1][0]-B["高"][0][0]:.3f} × {B["高"][1][2]-B["高"][0][2]:.3f}'],['',f'低 {B["低"][1][0]-B["低"][0][0]:.3f} × {B["低"][1][2]-B["低"][0][2]:.3f}'],['挂墙的',f'{B["墙上"][1][0]-B["墙上"][0][0]:.3f} 宽 × {B["墙上"][1][1]-B["墙上"][0][1]:.3f} 高'],['',f'离墙最多 {B["墙上"][1][2]:.3f} 米'],['零件',f'高 {len(h)} 件 {len(GS["高"])} 种，挂墙 {len(w)} 件 {len(GS["墙上"])} 种'],['三角形',f'高 {sum(len(p.I) for p in h):,}，低 {sum(len(p.I) for p in l):,}，挂墙 {sum(len(p.I) for p in w):,}'],['真的灯（红圈）','位置、颜色、强弱、多远在零件表最后']]
  F.append(Text('主要的数',rows,fs=28));page(f'{D}/1_外形.jpg',T+'　外形（单位：米）',F,R_)
  # 2 灯头和剖面
  F=[];y0=(A[1]+A[2]) if A else 3.25;y0=dict(枫林城=Hh-1.35,红岩村=Hh-1.6,星川=Hh-2.4,小村子=4.05,灯河港=4.0).get(pl,y0);cand=[p.lo[1] for p in h if p.hi[1]>y0+.02 and p.size[1]<1.5];y0=max(y0-.05,min(cand)-.12) if cand and pl not in('枫林城','红岩村','星川') else y0
  hd=[p for p in h if p.hi[1]>y0+.01];hw=[p.V[p.V[:,1]>y0-.02] for p in hd];hw=[v for v in hw if len(v)];a=np.min([v.min(0) for v in hw],0);b=np.max([v.max(0) for v in hw],0);SS=min(1180/(Hh-y0+.03),2600,1000/max(b[0]-a[0],b[2]-a[2],.2))
  bx=(a[0]-.02,b[0]+.02,y0,Hh+.015);bz=(-b[2]-.02,-a[2]+.02,y0,Hh+.015)
  F.append(Fig('灯头，前面',h,'前',SS,box=bx,bottom=[[(a[0],b[0],'')]],right=(),calls='all',fs=27));F.append(Fig('灯头，右面',h,'右',SS,box=bz,bottom=[[(-b[2],-a[2],'')]],fs=27,calls='all' if b[2]-a[2]>1.6*(b[0]-a[0]) else None))
  xc=.0007;F.append(Fig('灯头从中间切开，从右面看',h,'右',SS,box=bz,cut=xc,left=[[(y0,Hh,'')]],calls='all',fs=27))
  ly=yl['高'];sl=[p for p in h if p.lo[1]<ly<p.hi[1]]
  ys=[y for y in(ly,) if any(p.lo[1]<y<p.hi[1] for p in h)]
  mid=sorted([((p.lo[1]+p.hi[1])/2) for p in hd if p.mat in GLOW],key=lambda y:abs(y-ly));ys=ys or mid[:1]
  for y in ys:
    sl=[p for p in h if p.lo[1]<y-1e-4 and p.hi[1]>y+1e-4];c0,c1=eng.cutbox(sl,1,y);F.append(Fig(f'灯头横切（离地 {y*1000:.0f}），往下看',[p for p in h if p.lo[1]<y and p.hi[1]>y0],'上',min(560/max(c1[0]-c0[0],c1[2]-c0[2]),2600),box=(c0[0]-.01,c1[0]+.01,-c1[2]-.01,-c0[2]+.01),cut=y,left=[[(-c1[2],-c0[2],'')]],bottom=[[(c0[0],c1[0],'')]],fs=27))
  fy=.72 if not pl=='鹿鸣原' else 1.1;fp=[p for p in h if p.lo[1]<fy];F.append(Fig('脚，前面',fp,'前',760/fy,box=(f0[0]-.02,f1[0]+.02,0,fy),calls='all',left=[[(0,min(h,key=lambda p:p.lo[1]).hi[1],'')]] if min(h,key=lambda p:p.lo[1]).hi[1]<fy else (),bottom=[[(f0[0],f1[0],'')]],fs=27));F.append(Fig('脚，从中间切开',fp,'右',760/fy,box=(-f1[2]-.02,-f0[2]+.02,0,fy),cut=xc,bottom=[[(-f1[2],-f0[2],'')]],fs=27))
  for y in sorted({.1,.45,1.2,round((y0+1.2)/2,2),round(y0-.1,2)}):
    sl=[p for p in h if p.lo[1]<y-1e-4 and p.hi[1]>y+1e-4]
    if not sl:continue
    t=[eng.cut(p.pr['P'][p.I],1,y).reshape(-1,2) for p in sl];t=[q for q in t if len(q)]
    if not t:continue
    t=np.concatenate(t);c0,c1=t.min(0),t.max(0);F.append(Fig(f'柱子，离地 {y*1000:.0f}',sl,'上',min(300/max(c1-c0),2600),box=(c0[0]-.004,c1[0]+.004,-c1[1]-.004,-c0[1]+.004),cut=y,left=[[(-c1[1],-c0[1],'')]],bottom=[[(c0[0],c1[0],'')]],fs=26,flat=True))
  page(f'{D}/2_灯头和剖面.jpg',T+'　高的那款：灯头、脚和剖面（单位：毫米）',F,R_,note='斜线是切到的地方。号码就是零件表里高的那款的号。')
  # 3 挂墙
  F=[];a,b=B['墙上'];SS=min(1000/(b[1]-a[1]),2200)
  def wall(d,px,py):
    x=px(0);y=py(b[1]+.01);e=py(a[1]-.01);d.line([x,y,x,e],fill=INK,width=4)
    for k in np.arange(y+16,e,26):d.line([x,k,x+16,k-16],fill=GREY,width=2)
  sb=(-b[2]-.01,.03,a[1]-.01,b[1]+.01);nail=[(a[1],0,'钉墙点以下 '),(0,b[1],'以上 ')]
  F.append(Fig('前面（从马路看）',w,'前',SS,left=[nail],bottom=[[(a[0],b[0],'')]],calls='all',fs=27));F.append(Fig('右面（右边是墙）',w,'右',SS,box=sb,bottom=[[(-b[2],0,'离墙 ')]],extra=wall,fs=27));xw=.0007
  F.append(Fig('从中间切开，从右面看',w,'右',SS,box=sb,cut=xw,left=[[(a[1],b[1],'')]],calls='all',extra=wall,fs=27));F.append(Fig('后面（贴墙这面）',w,'后',SS*.62,fs=27));F.append(Fig('上面（下边是马路）',w,'上',SS*.62,left=[[(-b[2],-a[2],'')]],bottom=[[(a[0],b[0],'')]],fs=27))
  gl=[p for p in w if p.mat in GLOW];y=float(np.median([p.c[1] for p in gl]))+.0003;sl=[p for p in w if p.lo[1]<y<p.hi[1]];c0,c1=eng.cutbox(sl,1,y);F.append(Fig(f'横切（钉墙点{"上" if y>0 else "下"}面 {abs(y)*1000:.0f}），往下看',[p for p in w if p.lo[1]<y],'上',SS*.8,box=(min(c0[0],a[0])-.01,max(c1[0],b[0])+.01,-b[2]-.01,.01),cut=y,bottom=[[(c0[0],c1[0],'')]],fs=27))
  page(f'{D}/3_挂墙的.jpg',T+f'　挂墙的：{wk}（单位：毫米）',F,'从游戏模型直接量　坐标：上 +Y，马路 +Z，原点是钉墙的点',note='号码是零件表里挂墙那款的号。')
  for k,n in(('高','4_每个零件.jpg'),('墙上','5_挂墙的每个零件.jpg')):
    sh={i:shape(g[0]) for i,g in enumerate(GS[k],1)};M[k]=(*M[k],sh);catalog(f'{D}/{n}',T+f'　{"高的那款" if k=="高" else "挂墙的"}：每个零件（单位：毫米）',GS[k],R_ if k=='高' else '从游戏模型直接量',shapes=sh)
  M['低']=(*M['低'],{i:shape(g[0]) for i,g in enumerate(GS['低'],1)});txt=[]
  for k in('高','低','墙上'):
    n=os.path.basename(F0[wk if k=='墙上' else f'{st}_{k}'])[:-4];tr=sum(len(p.I) for p in M[k][0]);tmp=f'{D}/.t.md'
    head=f'从 `模型/{n}.glb` 直接量。{"原点是钉墙的点，墙面在 Z = 0。" if k=="墙上" else "脚在原点，地面 Y = 0。"}'+('图上的号就是这里的号。' if k!='低' else '图上的号是高的那款的，这里的号只给这张表用，零件名字一样。')+f'零件 {len(M[k][0])} 件，三角形 {tr:,}。'
    js=table(n,GS[k],M[k][4],(),head,tmp);t=open(tmp).read().split('\n');t[0]='## '+('挂墙的' if k=='墙上' else k+'的')+f'：{n}';txt+=t;os.remove(tmp)
    txt+=['真的灯（`light_` 节点）：','','| 位置 | 颜色 | 强弱 | 照多远（米） |','|---|---|---|---|']+[f'| ({", ".join(f"{x:.3f}" for x in e["p"])}) | `#{e["c"]}` | {e["e"]:g} | {e["r"]:g} |' for e in lt[k]]+['']
    a,b=B[k];d=dict(总高=v4(b[1]-a[1]) if k=='墙上' else v4(b[1]),全宽=v4(b[0]-a[0]),前后=v4(b[2]-a[2]),最低=v4(a[1]),最高=v4(b[1]),最前=v4(b[2]),最后=v4(a[2]),真的灯平均离地=v4(yl[k]))
    if M[k][1]:d['抬高']=[v4(x) for x in M[k][1]]
    json.dump(dict(名字=n,单位='零件大小和剖线是毫米，中心和主要的数是米',坐标='上 +Y，马路 +Z，'+('原点是钉墙的点' if k=='墙上' else '脚在原点'),数=d,灯=lt[k],三角形=tr,零件=js),open(f'{D}/数_{k}.json','w'),ensure_ascii=False,separators=(',',':'))
  open(f'{D}/6_零件表.md','w').write('\n'.join([f'# {pl}：路灯零件表','','大小是宽（X）× 高（Y）× 前后（Z），单位毫米。中心是米：上 +Y，马路 +Z。会亮的材质没有固定的颜色，写的是中间的颜色，看 [色号](../色号.md)。','']+txt).replace('（全部在 数.json）','（全部在 数_*.json）').replace('在 数.json','在 数_*.json').rstrip('\n')+'\n')
  return pl,len(h),len(GS['高']),len(l),len(GS['低']),len(w),len(GS['墙上']),'低抬成高差 '+(f'{er*1000:.2f}' if er is not None else '没有抬高的数')
if __name__=='__main__':
  from multiprocessing import Pool
  P0=[p for p in N if not p.endswith('w') and (not ONLY or p in ONLY)]
  with Pool(4) as P:
    for r in P.imap_unordered(one,P0):print(*r,flush=True)
