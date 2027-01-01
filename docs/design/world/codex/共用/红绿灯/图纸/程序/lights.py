# 红绿灯的图纸：python3 lights.py 模型夹 出夹 [名字]
import sys,os,json,re,eng,numpy as np
from sheet import *
SRC,OUT=sys.argv[1:3];ONLY=sys.argv[3:]
# 材质：底色、深色、哪一类、光滑（跟 signal.gd 的 STUFF 一样）
STUFF={"绿铁":["2f6350","12322c",0,.52],"叶铁":["3f8063","1a4437",0,.50],"黄铜":["d9a95a","80562c",1,.68],"黑瓷":["1a2422","0c1312",5,.72],"拉丝":["8f98a8","333b4c",2,.72],"木":["8a5a3a","42281c",3,.28],"铜皮":["b8764a","5f3626",1,.55],"旧铜":["6a8f84","34524b",1,.36],"暗钢":["3c424c","1a1d24",2,.6],"黑玻璃":["0b0e13","07090c",5,.85],"面具木":["9a6238","55301c",3,.30],"刻线":["5a3420","3a2014",3,.2],"红布":["a8322c","5c1616",4,.1],"米漆":["ead9b4","b09a74",5,.3],"夜蓝":["1b2740","0e1526",5,.35],"浅木":["c4a473","8a6a44",3,.25],"瓦":["4a4c55","22242c",4,.30],"旧木":["8d6a4a","4a3222",3,.3],"旧黄铜":["b0884e","5e401f",1,.42],"鼻":["2a1712","160b08",5,.6],"黑木":["3a2f2b","1a1412",3,.35],"陶":["c98d62","8d5638",4,.12],"黑铁":["2e3138","15171c",0,.42],"白瓷":["eae6dc","b7b2ac",6,.55],"漆":["241416","100a0c",5,.78],"石":["b3aca2","7d766f",4,.10],"青铁":["1f5560","0c2a33",0,.55]}
KIND={0:'上漆的铸铁',1:'黄铜和铜',2:'拉丝金属',3:'木头',4:'石、陶、瓦、布',5:'漆和瓷釉',6:'搪瓷'}
HUE={"红":("ff1a14","ff7a50"),"黄":("ffa800","fff0b0"),"绿":("00cf84","5ff0b8")}
GEN=[('灯_车红','车灯红'),('灯_车黄','车灯黄'),('灯_车绿','车灯绿'),('灯_人红','行人灯红'),('灯_人绿','行人灯绿'),('按钮','按钮'),('星_车红','车灯红（星）'),('星_车黄','车灯黄（星）'),('星_车绿','车灯绿（星）'),('块_车红','车灯红（光块）'),('块_车黄','车灯黄（光块）'),('块_车绿','车灯绿（光块）'),('纸_车红','车灯红（纸）'),('纸_车黄','车灯黄（纸）'),('纸_车绿','车灯绿（纸）')]+[(f'{a}_车{c}',f'{n}{c}') for a,n in(('沙','沙球'),('沙面','沙面'),('耳','耳里面'),('眼','眼睛'),('睑','眼皮'),('睫','睫毛')) for c in '红黄绿']
GEN=dict(GEN);C3='红黄绿'
# 每个地方：材质|大小（毫米，三边）|名字。大小差 4 毫米以内算对上，* 是随便
N={
'星川':'''暗钢|364 348 8|星边
黑玻璃|430 1250 44|灯牌玻璃
拉丝|448 1268 100|灯牌外框
暗钢|448 1268 0|灯牌背板
暗钢|60 52 24|灯牌接头
暗钢|60 60 54|横臂灯牌接头
拉丝|12 12 2|灯牌钉
拉丝|64 488 250|行人灯外框
黑玻璃|34 472 234|行人灯玻璃
黑玻璃|16 150 72|按钮底板
拉丝|96 * 150|柱子
拉丝|4320 * *|横臂
暗钢|24 164 92|横臂接柱板
暗钢|6 14 14|接柱板螺丝
暗钢|14 14 6|小门锁
暗钢|97 4 153|小门缝
暗钢|23 16 26|底板螺丝
暗钢|210 16 270|底板''',
'小叶镇':'''叶铁|6 31 246|叶脉中
叶铁|32 31 245|叶脉边
叶铁|408 157 345|遮阳叶外面
叶铁|395 152 345|遮阳叶里面
绿铁|332 142 155|灯臂上
绿铁|345 147 155|灯臂中
绿铁|318 196 155|灯臂下
绿铁|320 318 249|车灯铃罩
黄铜|334 332 17|车灯铜圈
黑瓷|312 310 54|车灯黑圈
叶铁|116 24 4|行人叶脉中
叶铁|116 23 24|行人叶脉边
叶铁|163 121 310|行人遮阳叶
黄铜|13 252 254|行人灯铜圈
黑瓷|41 235 237|行人灯黑圈
绿铁|189 241 243|行人灯铃罩
绿铁|84 145 47|行人灯臂
绿铁|29 77 18|行人叶柄
绿铁|42 163 96|按钮底座
黄铜|13 68 68|按钮铜圈
黄铜|40 60 4|号码牌
绿铁|6 6 6|号码牌钉
黄铜|130 35 129|柱脚铜箍
绿铁|316 500 316|柱脚
黄铜|18 18 12|柱脚螺丝
黄铜|6 18 18|柱脚螺丝
绿铁|* * *|柱子''',
'枫林城':'''旧铜|74 24 63|灯牌屋脊
旧铜|570 133 300|灯牌铜瓦顶
木|570 115 300|灯牌顶底面
铜皮|150 55 150|柱帽尖
铜皮|136 36 136|柱帽
木|11 75 18|上木格条
木|11 85 18|下木格条
铜皮|306 109 155|车灯遮阳檐
木|170 18 32|梁楔子
木|720 60 44|横梁
旧木|14 14 16|梁木钉
旧木|13 13 10|框木钉
铜皮|273 274 26|车灯铜圈
木|309 310 31|车灯木圈
漆|334 1180 24|灯牌漆板
木|42 1240 80|灯牌竖框
木|460 40 68|灯牌横框
旧铜|27 24 69|行人灯屋脊
旧铜|210 78 350|行人灯铜瓦顶
木|210 60 350|行人灯顶底面
木|150 28 36|行人灯横木
铜皮|14 197 198|行人灯铜圈
木|80 470 24|行人灯竖框
漆|44 430 216|行人灯漆板
木|80 24 230|行人灯横框
木|120 * 120|柱子
铜皮|12 160 80|按钮底板
旧铜|18 18 6|柱脚钉
铜皮|148 200 148|柱脚铜套
石|270 180 270|石墩''',
'灯河港':'''黄铜|86 220 88|尖顶
黄铜|65 185 67|尖顶
青铁|349 171 352|灯筒顶盖
青铁|144 160 144|柱顶
青铁|477 40 236|车灯遮檐
黄铜|477 10 209|遮檐铜边
青铁|304 308 218|灯筒后壳
黄铜|21 308 21|灯筒铜柱
黄铜|367 40 367|灯筒铜箍
青铁|343 185 342|灯筒托
黄铜|151 90 150|柱身上箍
青铁|85 70 212|行人灯遮檐
青铁|119 91 26|行人灯上弯臂
青铁|110 214 216|行人灯罩
黄铜|24 230 232|行人灯铜圈
青铁|157 109 36|行人灯下弯臂
青铁|143 1950 150|带槽的柱子
青铁|38 128 127|按钮底座
黄铜|10 116 115|按钮铜圈
米漆|202 104 202|四圈绳
黄铜|283 70 283|柱脚铜箍
青铁|344 490 344|柱脚
石|420 90 420|八角石座''',
'云端城市':'''白瓷|352 352 10|盒子前圈
白瓷|344 344 32|盒子后圈
拉丝|80 80 24|盒子接头
暗钢|10 10 6|接头螺丝
夜蓝|320 320 20|盒子后板
清玻璃|410 410 410|玻璃盒
拉丝|40 1360 20|背后的轨
白瓷|64 488 250|行人灯外框
黑玻璃|34 472 234|行人灯玻璃
黑玻璃|16 150 72|按钮底板
拉丝|89 20 89|柱身细圈
白瓷|347 * 347|柱子''',
'白鹤城':'''瓦|634 53 26|屋脊
瓦|630 80 340|瓦面
黑木|630 98 340|檐底和檐边
瓦|252 * 26|屋脊
瓦|250 * 200|瓦面
黑木|250 * 200|檐底和檐边
黑木|416 416 12|压纸条
黑木|430 1360 24|背板
黑木|36 1592 110|竖框
黑木|450 32 92|横档
旧木|16 16 15|木钉
黑木|64 488 250|行人灯外框
白瓷|34 472 234|行人灯白底
黑铁|16 150 72|按钮底板
黑木|90 * 90|柱子
黑铁|100 60 100|柱脚铁套
黄铜|16 16 6|柱脚钉
黄铜|6 16 16|柱脚钉
石|290 220 290|石墩''',
'沙漠绿洲':'''旧黄铜|60 140 60|尖顶
清玻璃|356 359 356|玻璃球
旧黄铜|390 10 390|玻璃球腰圈
旧黄铜|108 24 108|玻璃球上下盖
旧黄铜|439 1640 24|两根弯杆
旧黄铜|104 115 104|灯架托
旧黄铜|64 488 250|行人灯外框
黑瓷|34 472 234|行人灯黑底
黑瓷|16 150 72|按钮底板
旧黄铜|88 28 88|柱身细圈
旧黄铜|92 120 92|柱顶
陶|198 12 198|陶脚上线
陶|375 500 375|陶脚
陶|328 12 328|陶脚中线
陶|348 12 348|陶脚下线
旧黄铜|160 * 160|柱子''',
'剧场街':'''旧黄铜|80 42 30|脸边叶上
旧黄铜|85 39 30|脸边叶中
旧黄铜|82 41 30|脸边叶下
面具木|480 524 138|狐狸面具
浅木|72 130 29|脸上浅木
浅木|88 144 41|鼻边浅木
鼻|52 38 15|鼻子
面具木|64 488 250|行人灯外框
黑瓷|34 472 234|行人灯黑底
黑瓷|16 150 72|按钮底板
面具木|274 * 274|柱子
红布|114 58 114|红布圈'''}
def naming(ps,pl):
  T=[l.split('|') for l in N[pl].split('\n')];miss=[]
  for p in ps:
    s=p.size*1000;p.name=GEN.get(p.mat,'')
    if not p.name:
      q=[(sum(abs(float(w)-x) for w,x in zip(z.split(),s) if w!='*')+900*z.count('*'),n) for m,z,n in T if m==p.mat and all(w=='*' or abs(float(w)-x)<4 for w,x in zip(z.split(),s))]
      if q:p.name=min(q)[1]
    for m,z,n in T:
      if not p.name and m==p.mat and '*' not in z and np.abs(np.sort([float(w) for w in z.split()])-np.sort(s)).max()<3:p.name=n
    if not p.name:miss.append((p.mat,s.round().tolist(),p.c.round(3).tolist()));p.name=p.mat
    a=STUFF.get(p.mat);p.glass=0
    if a:p.hex='#'+a[0];p.label=p.mat
    elif p.mat=='清玻璃':p.hex='';p.label='清玻璃';p.glass=.30
    elif p.mat=='按钮':p.hex='#ffd9a0';p.label='会发光'
    else:p.hex='#'+HUE[p.mat[-1]][0];p.label='亮灯 '+p.mat[-1]
    if p.mat[0]=='睑':p.hex='#bf9369';p.label='木色的眼皮'
    h=p.hex or '#bcd6e2';p.rgb=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255
    if max(p.rgb)<.25:p.rgb=p.rgb*.6+.11   # 图上把很黑的提亮一点，不然看不到边；色号不变
    if p.mat.startswith('沙面'):p.rgb=p.rgb*.85
  return miss
def one(f):
  name=os.path.basename(f)[:-4];pl=name.split('_')[0];solo=name.endswith('_行人');arm='横臂' in name
  ps=eng.parts(eng.Glb(f).prims());miss=naming(ps,pl)
  if miss:print('没有名字',name,miss)
  G=eng.group(ps,tol=.0025);G.sort(key=lambda g:-max(p.hi[1] for p in g)*1-(0 if solo else 0));sh={}
  for i,g in enumerate(G,1):
    g.sort(key=lambda p:(-round(p.c[1],3),round(p.c[0],3),p.c[2]))
    for p in g:p.no=i
    sh[i]=eng.shape(g[0])
  nm={p.name:p for g in G for p in g[:1]}
  for a in list(nm.values()):   # 红黄绿三盏一样大的，只画红的
    if '红' in a.name and a.mat[-1]=='红':
      o=[nm.get(a.name.replace('红',c)) for c in '黄绿'];o=[x for x in o if x and np.abs(x.size-a.size).max()<.003]
      if o:a.more='（'+'、'.join(x.mat[-1]+f' {x.no}' for x in o)+' 一样大）'
      for x in o:x.skip=1
  lo=np.min([p.lo for p in ps],0);hi=np.max([p.hi for p in ps],0);by=lambda *n:[p for p in ps if p.name in n or p.name.split('（')[0] in n]
  cen=lambda n:(lambda q:np.mean([(min(p.lo[1] for p in q)+max(p.hi[1] for p in q))/2]))(by(n)) if by(n) else None
  cy=lambda n:by(n)[0].c[1] if by(n) else None
  lampy={c:(cy('车灯'+c) if by('车灯'+c) else cy('沙球'+c) if by('沙球'+c) else (by('眼睛'+c)[0].c[1] if by('眼睛'+c) else None)) for c in C3}
  LAMP={'小叶镇':(3.66,3.24,2.82),'枫林城':(3.575,3.24,2.905),'灯河港':(3.625,3.285,2.945),'星川':(3.893,3.488,3.083),'云端城市':(3.94,3.46,2.98),'白鹤城':(3.87,3.41,2.95),'沙漠绿洲':(3.92,3.46,3.0),'剧场街':(3.89,3.405,2.92)}[pl]
  for c,v in zip(C3,LAMP):
    if lampy[c] and not arm:assert abs(lampy[c]-v)<.02,(name,c,lampy[c],v);lampy[c]=v   # 亮灯的中心照 signal.gd
    elif arm:lampy[c]=v
  lampn={c:('车灯' if by('车灯'+c) else '沙球' if by('沙球'+c) else '眼睛') for c in C3}
  md=dict(人红=cy('行人灯红'),人绿=cy('行人灯绿'),按钮=cy('按钮'),顶=hi[1])
  foot=[p for p in ps if p.hi[1]<.55 or p.lo[1]<.002];fl=np.min([p.lo for p in foot if p.lo[1]<.002],0);fh=np.max([np.r_[(p.V[p.V[:,1]<.3]).max(0)] for p in foot if p.lo[1]<.002],0);fl=np.min([np.r_[(p.V[p.V[:,1]<.3]).min(0)] for p in foot if p.lo[1]<.002],0)
  post=by('柱子','带槽的柱子')[0];D=f'{OUT}/{name}';os.makedirs(D,exist_ok=True);T=f'{name.replace("_","　")}　红绿灯';r0='从游戏模型直接量　坐标：马路 +X，上 +Y，来车 +Z，脚在原点';u='（单位：米）'
  H=hi[1];S=2350/max(H,4.0) if not solo else 2000/H
  if arm:S=2350/H*.9
  # 1 外形
  chain=[(0,md['按钮'],''),(md['按钮'],md['人绿'],''),(md['人绿'],md['人红'],'')]
  if not solo:
    q=sorted([lampy[c] for c in C3]);chain+=[(md['人红'],q[0],''),(q[0],q[1],''),(q[1],q[2],''),(q[2],H,'')]
  else:chain+=[(md['人红'],H,'')]
  absd=[(0,H,'高 ')];car=lambda f_:[p for p in ps if f_(p)]
  hb=[p for p in ps if not solo and p.hi[1]>2.6 and p.name not in('柱子','两根弯杆','横臂','带槽的柱子')] if not solo else []
  L=[chain,absd];fs=30
  head=[]
  figs=[Fig('前面（来车看到的）',ps,'前',S,left=L,bottom=[[(fl[0],fh[0],'脚宽 ')],[(lo[0],hi[0],'全宽 ')]],unit='m',fs=fs),
    Fig('后面',ps,'后',S,bottom=[[(-hi[0],-lo[0],'全宽 ')]],unit='m',fs=fs),
    Fig('右面（马路这边）',ps,'右',S,bottom=[[(-fh[2],-fl[2],'脚前后 ')],[(-hi[2],-lo[2],'前后 ')]],unit='m',fs=fs),
    Fig('左面（人行道这边，有按钮）',ps,'左',S,bottom=[[(lo[2],hi[2],'前后 ')]],unit='m',fs=fs)]
  wid=max(hi[0]-lo[0],hi[2]-lo[2]);S2=min(620/wid,1500) if not arm else 420
  figs+=[Fig('上面',ps,'上',S2,bottom=[[(lo[0],hi[0],'')]],left=[[(-hi[2],-lo[2],'')]],unit='m',fs=fs),Fig('下面（脚底）',ps,'下',S2,unit='m',fs=fs)]
  tr=sum(len(p.I) for p in ps)
  rows=[['总高',f'{H:.3f} 米'],['全宽（马路方向）',f'{hi[0]-lo[0]:.3f} 米'],['前后',f'{hi[2]-lo[2]:.3f} 米'],['脚宽 × 前后',f'{fh[0]-fl[0]:.3f} × {fh[2]-fl[2]:.3f} 米'],['按钮中心离地',f'{md["按钮"]:.3f} 米'],['行人灯中心离地',f'绿 {md["人绿"]:.3f}，红 {md["人红"]:.3f} 米']]
  if not solo:rows+=[['车灯中心离地' if not arm else '柱上车灯中心离地','，'.join(f'{c} {lampy[c]:.3f}' for c in '绿黄红')+' 米'],['伸到马路那边',f'{hi[0]:.3f} 米（从柱脚中心量）']]
  if arm:
    hh=[p for p in ps if p.name=='灯牌外框'];a=max(hh,key=lambda p:p.c[0]);rows+=[['横臂灯牌底离地',f'{a.lo[1]:.3f} 米'],['横臂灯牌中心',f'X {a.c[0]:.3f}，Y {a.c[1]:.3f} 米'],['横臂灯的中心离地','，'.join(f'{c} {lampy[c]+2.48:.3f}' for c in '绿黄红')+' 米']]
  rows+=[['零件',f'{len(ps)} 件，{len(G)} 种'],['三角形',f'{tr:,}']];figs.append(Text('主要的数',rows))
  page(f'{D}/1_外形.jpg',T+'　外形'+u,figs,r0)
  # 2 剖面和横切
  F=[];px=post.c[0];cut=lambda a,b:a
  def near(y0,y1,f_=None):return [p for p in ps if p.hi[1]>y0 and p.lo[1]<y1 and (f_ is None or f_(p))]
  if not solo:
    red=by(lampn['红']+'红')[-1] if not arm else min(by('车灯红'),key=lambda p:p.c[0]);lx=red.c[0] if pl!='剧场街' else 0.112;hd=[p for p in ps if p.hi[1]>2.6 and p.c[1]>2.58 and p.name not in('柱子',) and p.lo[1]>2.35 and (not arm or p.c[0]<1 and p.hi[1]<4.3) and not p.name.startswith('行人')]
    a=np.min([p.lo for p in hd],0);b=np.max([p.hi for p in hd],0);allh=[p for p in ps if not arm or p.lo[0]<1]
    bx=(-max(b[2],post.hi[2])-.02,-min(a[2],post.lo[2])+.02,a[1]-.06,min(H,b[1])+.04);SS=min(1500/(bx[3]-bx[2]),1100)
    q=sorted(lampy[c] for c in C3)
    F.append(Fig(f'灯头从灯的中间切开（X = {lx*1000:.0f}），往人行道看',allh,'右',SS,box=bx,cut=lx,left=[[(a[1],b[1],'')],[(q[0],q[1],''),(q[1],q[2],'')]],bottom=[[(-b[2],-a[2],'')]],fs=28,calls='all'))
    y=lampy['黄'];sl=[p for p in allh if p.hi[1]>y and p.lo[1]<y];c0,c1=eng.cutbox(sl,1,y)
    F.append(Fig(f'从黄灯中间横切（离地 {y*1000:.0f}），往下看',[p for p in allh if p.lo[1]<y and p.hi[1]>y-.25],'上',min(900/max(c1[0]-c0[0],c1[2]-c0[2]),2200),box=(c0[0]-.01,c1[0]+.01,-c1[2]-.01,-c0[2]+.01),cut=y,left=[[(-c1[2],-c0[2],'')]],bottom=[[(c0[0],c1[0],'')]],fs=28,calls='all'))
  mr=by('行人灯红')[0];mp=[p for p in ps if p.name.startswith('行人')];a=np.min([p.lo for p in mp if p is not post],0);b=np.max([p.hi for p in mp if p is not post],0)
  bx=(min(a[0],post.c[0]-.09)-.01,b[0]+.02,a[1]-.05,b[1]+.05);sp=[p for p in ps if p.lo[1]<bx[3] and p.hi[1]>bx[2]]
  F.append(Fig(f'行人灯从中间切开（Z = {mr.c[2]*1000:.0f}），往后看',sp,'前',min(1000/(bx[3]-bx[2]),1900),box=bx,cut=mr.c[2],left=[[(a[1],b[1],'')],[(md['人绿'],md['人红'],'')]],bottom=[[(a[0],b[0],'')]],fs=28,calls='all'))
  y=md['人红'];sl=[p for p in ps if p.hi[1]>y and p.lo[1]<y and p.hi[0]<1];c0,c1=eng.cutbox(sl,1,y)
  F.append(Fig(f'从行人红灯中间横切（离地 {y*1000:.0f}）',[p for p in sl],'上',min(620/max(c1[0]-c0[0],c1[2]-c0[2]),2200),box=(c0[0]-.01,c1[0]+.01,-c1[2]-.01,-c0[2]+.01),cut=y,left=[[(-c1[2],-c0[2],'')]],bottom=[[(c0[0],c1[0],'')]],fs=28,calls='all'))
  # 脚
  ft=.66;fp=[p for p in ps if p.lo[1]<ft];bx=(fl[0]-.02,fh[0]+.02,0,ft);F.append(Fig('柱脚从中间切开，往后看',fp,'前',900/ft,box=bx,cut=post.c[2],left=[[(0,ft,'')]],bottom=[[(fl[0],fh[0],'')]],fs=28,calls='all'))
  # 按钮
  bt=by('按钮')[0];bp=[p for p in ps if p.lo[1]<1.13 and p.hi[1]>.93];bb=[p for p in bp if p is not post and p.hi[1]<1.2];a=np.min([p.lo for p in bb],0);b=np.max([p.hi for p in bb],0)
  F.append(Fig(f'按钮从中间切开（Z = {bt.c[2]*1000:.0f}）',bp,'前',3200,box=(a[0]-.008,post.c[0]+.03,a[1]-.02,b[1]+.02),cut=bt.c[2],left=[[(a[1],b[1],'')]],bottom=[[(a[0],b[0],'')]],fs=28,calls='all'))
  # 柱子几处横切
  hs=[.02,.3,.6,1.5,2.0] if solo else [.02,.3,.6,1.5,2.0,2.7]
  for y in hs:
    sl=[p for p in ps if p.hi[1]>y and p.lo[1]<y and re.search('柱|脚|底板|石|四圈绳',p.name) and not re.search('钉|螺丝|横臂',p.name)];
    if not sl:continue
    t=np.concatenate([eng.cut(p.pr['P'][p.I],1,y).reshape(-1,2) for p in sl]);c0,c1=t.min(0),t.max(0)
    F.append(Fig(f'柱子，离地 {y*1000:.0f}',sl,'上',min(330/max(c1-c0),2600),box=(c0[0]-.004,c1[0]+.004,-c1[1]-.004,-c0[1]+.004),cut=y,left=[[(-c1[1],-c0[1],'')]],bottom=[[(c0[0],c1[0],'')]],fs=26,flat=True))
  page(f'{D}/2_剖面和横切.jpg',T+'　剖面和横切（单位：毫米）',F,r0,note='斜线是切到的地方。号码就是零件表里的号。')
  # 3 细部
  F=[]
  if not solo:
    hd2=hd;a=np.min([p.lo for p in hd2],0);b=np.max([p.hi for p in hd2],0);bx=(min(a[0],post.lo[0] if pl!='小叶镇' else a[0])-.02,b[0]+.02,a[1]-.05,b[1]+.03);SS=min(1450/(bx[3]-bx[2]),1300)
    F.append(Fig('灯头前面',allh,'前',SS,box=bx,left=[[(a[1],b[1],'')]],bottom=[[(a[0],b[0],'')]],calls='all'));F.append(Fig('灯头后面',allh,'后',SS*.62,box=(-bx[1],-bx[0],bx[2],bx[3]),calls='all'))
    w=max((b[0]-a[0]),.3);y=lampy['红'];one_=[p for p in allh if p.hi[1]>y-.28 and p.lo[1]<y+.28];hh=.26
    F.append(Fig('一盏灯放大',allh,'前',min(900/w,2100),box=(a[0]-.01,b[0]+.01,y-hh,min(y+hh,H+.01)),frame=True,bar=100,calls=None))
  a=np.min([p.lo for p in mp if p is not post],0);b=np.max([p.hi for p in mp if p is not post],0);mx=[p for p in ps if p.lo[1]<b[1]+.1 and p.hi[1]>a[1]-.1]
  F.append(Fig('行人灯，从马路那边看',mx,'右',1000/(b[1]-a[1]+.1),box=(-b[2]-.02,-a[2]+.02,a[1]-.05,b[1]+.05),left=[[(a[1],b[1],'')]],bottom=[[(-b[2],-a[2],'')]],calls='all'))
  a=np.min([p.lo for p in bb],0);b=np.max([p.hi for p in bb],0);F.append(Fig('按钮，从人行道看',bp,'左',3200,box=(a[2]-.03,b[2]+.03,a[1]-.03,b[1]+.03),left=[[(a[1],b[1],'')]],bottom=[[(a[2],b[2],'')]],calls='all'))
  F.append(Fig('柱脚，前面',fp,'前',900/ft,box=(fl[0]-.02,fh[0]+.02,0,ft),bottom=[[(fl[0],fh[0],'')]],calls='all'))
  if not arm:tp=[p for p in ps if p.hi[1]>H-.45 and (not arm or p.lo[0]<1)];a=np.min([p.lo for p in tp if p is not post] or [post.lo],0);b=np.max([p.hi for p in tp],0);a=np.maximum(a,-.35);F.append(Fig('顶上',tp,'前',700/.45,box=(max(a[0],lo[0])-.02,min(b[0],.7)+.02,H-.45,H+.01),calls='all'))
  if arm:
    X0=3.5;q=[p for p in ps if p.hi[0]>X0];a=np.min([p.lo for p in q if p.name!='横臂'],0);b=np.max([p.hi for p in q],0);F.append(Fig('横臂头上的灯牌',q,'前',900,box=(a[0]-.06,b[0]+.03,a[1]-.03,b[1]+.03),left=[[(a[1],b[1],'')]],calls='all'))
    q=[p for p in ps if p.hi[1]>5.7 and p.lo[0]<1];F.append(Fig('横臂接柱子的地方',q,'前',1300,box=(-.1,.4,5.85,6.25),calls='all'))
  page(f'{D}/3_细部.jpg',T+'　细部（单位：毫米）',F,r0)
  catalog(f'{D}/4_每个零件.jpg',T+'　每个零件（单位：毫米）',G,r0,shapes=sh)
  # 零件表、数
  md_=[f'# {name}：零件表','',f'从 `模型/{name}.glb` 直接量，不是手填的。大小是宽（X）× 高（Y）× 前后（Z），单位毫米。中心是米：马路 +X，上 +Y，来车 +Z，地面 Y = 0，原点在柱脚中心。图纸上的号就是这里的号。一样的零件最多列四个中心，全部在 `数.json`。','','| 号 | 零件 | 件数 | 宽 × 高 × 前后 | 中心 | 形状和做法 | 材质和色号 |','|---|---|---|---|---|---|---|']
  js=dict(名字=name,单位='零件大小和剖线是毫米，中心和主要的数是米',坐标='马路 +X，上 +Y，来车 +Z，原点在柱脚中心，地面 Y=0',数={k:float(round(v,4)) for k,v in dict(总高=H,全宽=hi[0]-lo[0],前后=hi[2]-lo[2],最左=lo[0],最右=hi[0],最后=lo[2],最前=hi[2],脚宽=fh[0]-fl[0],脚前后=fh[2]-fl[2],按钮中心高=md['按钮'],行人绿灯中心高=md['人绿'],行人红灯中心高=md['人红'],**({f'车灯{c}中心高':lampy[c] for c in C3} if not solo else {})).items()},三角形=tr,零件=[])
  for i,g in enumerate(G,1):
    p=g[0];s=sh[i];md_.append(f'| {i} | {p.name} | {len(g)} | {words_size(p)} | '+'；'.join('('+', '.join(f'{x:.3f}' for x in q.c+0.)+')' for q in g[:4])+f' | {words(s)} | {p.label} {"`"+p.hex+"`" if p.hex else ""} |')
    js['零件'].append(dict(号=i,名字=p.name,件数=len(g),材质=p.mat,色号=p.hex,大小=[round(float(x)*1000,1) for x in p.size],中心=[[round(float(x),4) for x in q.c] for q in g],形状=s))
  open(f'{D}/5_零件表.md','w').write('\n'.join(md_)+'\n');json.dump(js,open(f'{D}/数.json','w'),ensure_ascii=False,indent=None,separators=(',',':'));return name,len(ps),len(G)
def words_size(p):return ' × '.join(f'{x*1000:.4g}' if x<9.999 else f'{x*1000:.0f}' for x in p.size)
AXN=dict(X='左右',Y='上下',Z='前后')
def words(s):
  k=s['形']
  if k=='方块':return f'方块，沿{AXN[s["推的方向"]]}推出来'+(f'，四角圆 {s["角圆"]:g}' if s['角圆']>.3 else '，直角')
  if k=='薄片':return '一张薄片，没有厚度'
  if k=='方框':return f'方框，边宽 {s["边宽"][0]:g}，中间空 {s["里面开口"][0]:g} × {s["里面开口"][1]:g}，外角圆 {s["角圆"]:g}'
  if k=='旋转体':
    q=s['剖线'];t='；'.join(f'{2*r:g}' +f'@{h:g}' for h,r in (q if len(q)<=12 else [q[int(i)] for i in np.linspace(0,len(q)-1,12)]))
    n=s['边数'];return (f'{"四五六七八"[n-4]}角形，' if n<=8 else '')+f'绕{AXN[s["轴"]]}的轴转出来。直径@位置：{t}'+('（全部在 数.json）' if len(q)>12 else '')
  if k=='板':return f'一块外形不规则的板，厚向是{AXN[s["厚向"]]}，外线在 数.json'
  q=np.array(s['各处'])
  if len(q)==9 and np.ptp(q[:,1:3],axis=0).max()<1.2:
    a,b=q[0],q[-1];return f'直的，沿{AXN[s["长向"]]}，截面从 {a[3]:g} × {a[4]:g} 到 {b[3]:g} × {b[4]:g}，中间几处在 数.json'
  return f'弯的。沿{AXN[s["长向"]]}分九处的大小在 数.json，样子看每个零件那张'
if __name__=='__main__':
  from multiprocessing import Pool
  import glob
  fs=[f for f in sorted(glob.glob(SRC+'/*.glb')) if not ONLY or os.path.basename(f)[:-4] in ONLY]
  with Pool(4) as P:
    for r in P.imap_unordered(one,fs):print(*r,flush=True)
