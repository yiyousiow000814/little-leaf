# 住家大门的图纸：python3 gates.py 模型夹 出夹 [名字]
import sys,os,json,glob,math,eng,numpy as np
from sheet import *
from common import *
SRC,OUT=(sys.argv[1:3]+['',''])[:2];ONLY=sys.argv[3:];Y0=.10
def base(p):return p.part=='post'
MAT=dict(wood='木',stone='石',iron='铁',plaster='灰泥',adobe='土',tile='瓦',bam='竹');MANY=('石块','瓦片','竹片','绳圈','小木件','木头横码')
FIX={'东望港':{'铁件':'铁管边框'},'白鹤城':{'灰泥件':'柱头灰泥板'},'竹里村':{'木箍':'绳圈','小木件':'绳圈'},'风渡村':{'小木件':'绳圈','木箍':'绳圈'},'盐湾':{'小木件':'皮合页','木头横码':'皮合页座'}}
def naming(ps):
  L=[p for p in ps if p.part!='post'];P=[p for p in ps if p.part=='post'];lw=max(p.size[0] for p in L if p.k!='iron' or p.size[0]<4) ;lh=max(p.size[1] for p in L)
  H=max(p.hi[1] for p in P)
  for p in ps:
    x,y,z=p.size;k=p.k;sl=slant(p)
    if p.part!='post':
      e=min(abs(p.lo[0]-p.L0),abs(p.hi[0]-p.L1))<.05
      if k=='iron':
        if y>.6*lh and x<.06:p.name='竖铁框' if e and x>.028 else '直铁条'
        elif sl and x>.3 and y>.3:p.name='斜拉铁条'
        elif x>.8*lw and y<.1:p.name='横铁条' if z>.008 else '铁箍带'
        elif .2<x<.9 and y<.06 and z<.0125:p.name='铰链铁带'
        elif .04<y<.046 and z<.0115 and x>.05:p.name='铰链铁带'
        elif x>.2 and y<.04 and p.c[2]<p.zc:p.name='门闩'
        elif abs(x-y)<.004 and abs(x-.09)<.01:p.name='轮子'
        elif y>.2 and x<.04:p.name='落地插销'
        elif x<.05 and .07<y<.13 and abs(x-z)<.02:p.name='铰链轴'
        elif x<.05 and y<.07 and z<.045 and y>x+.003 and x>.033:p.name='门环座'
        elif .08<x<.12 and y>.09:p.name='门环'
        elif x<.05 and y<.05:p.name='铁钉'
        elif y<.06 and x<.12:p.name='把手' if z>.03 else '把手底片'
        else:p.name='铁件'
      elif k=='plaster':p.name='帆布'
      elif k=='bam':p.name='竹片' if x>.05 or True else ''
      else:
        if sl and x>.25 and y>.25:p.name='斜撑'
        elif x>.8*p.lw:p.name='横框' if z>.04 else '横条'
        elif y>.55*p.lh:p.name='竖框' if e and z>.04 else '竖板' if x>.095 else '竖条'
        elif y>.2 and x<.04:p.name='短竖条'
        elif y>.2 and x<.3:p.name='短竖板'
        elif (abs(y-.075)<.003 and x<.22 and z<.012) or (abs(y-.09)<.002 and x<.03 and z<.03):p.name='皮合页'
        elif x>.2 and y<.06:p.name='短横条'
        else:p.name='小木件'
      if p.name in('竖条','竖板') and p.pt_rope:p.name='竖条'
    else:
      if p.mat=='rail':p.name='地上的轨'
      elif k=='tile':p.name='瓦片'
      elif k=='iron':p.name='铜帽' if p.hi[1]>H-.12 else '铁箍' if min(x,z)>.09 else '合页座' if y<.0125 else '门轴套' if y>.08 else '门轴耳'
      elif k=='stone':
        if y>.5 and min(x,z)>.15:p.name='柱心' if sum(q.k=='stone' for q in P)>6 else '石柱'
        elif p.lo[1]>H-.25 and min(x,z)>.2:p.name='石帽'
        elif p.lo[1]<Y0+.02 and min(x,z)>.19 and y>.1:p.name='石脚'
        else:p.name='石块'
      elif k in('plaster','adobe'):
        p.name='柱身' if y>.5 else '柱帽' if p.lo[1]>H-.35 else '柱脚圈' if p.hi[1]<Y0+.4 else '灰泥件'
      elif k=='bam':p.name='粗竹柱' if y>.7 else '竹件'
      else:p.name='木柱' if y>.6 and x<.3 else '柱帽' if p.lo[1]>H-.2 and min(x,z)>.1 else '木箍' if min(x,z)>.1 else '木头横码' if max(x,y,z)<.14 else '小木件'
def load(f):
  pr=eng.merge(eng.Glb(f).prims(),lambda p:(p['node'].split('.')[0],p['mat']));ps=eng.parts(pr)
  for p in ps:
    a=p.node.split('.')[0].split('_');p.part,p.k=a[0],p.mat[3:];
    if a[1]=='rail':p.mat='rail'
    p.rgb=eng.srgb(p.col.mean(0));p.hex=eng.hexc(p.rgb);p.label=MAT[p.k];p.pt_rope=0
  for q in('left','right','slide'):
    g=[p for p in ps if p.part==q]
    if g:
      w=[p for p in g if p.k!='iron'] or g;a,b=min(p.lo[0] for p in w),max(p.hi[0] for p in w);h=max(p.hi[1] for p in w)-min(p.lo[1] for p in w);zc=np.median([p.c[2] for p in w])
      for p in g:p.L0,p.L1,p.lw,p.lh,p.zc=a,b,b-a,h,zc
  naming(ps);fx=FIX.get(os.path.basename(f)[:-4],{})
  for p in ps:
    if p.rgb.sum()>2.1 or p.name!='小木件' or '竹里村' in f:p.name=fx.get(p.name,p.name)
    if p.name=='柱帽' and p.k=='plaster' and p.size[1]<.045 and p.size[2]<.11:p.name='屋脊灰泥条'
    if os.path.basename(f)[:-4] in('东岔口','枫林城','白鹤城','茶坡') and p.part=='post' and p.k in('wood','plaster') and .15<p.size[1]<.3 and p.size[0]<.31:p.name='瓦顶托'
    if p.part=='slide' and p.k=='iron' and p.hi[1]<.38 and p.size[0]<.06 and p.name!='轮子' and os.path.basename(f)[:-4] in('长滩村','雪口驿'):p.name='轮架'
    if p.name=='帆布':p.label='布'
    if p.name=='绳圈':p.label='绳'
    if p.name in('绳圈','竹片','瓦片','小木件','木头横码'):p.how=dict(绳圈='绳子一圈一圈绕，一圈一件',竹片='一片一片斜着交叉编',瓦片='一片压一片').get(p.name,'照中心一件一件放')
  for p in ps:
    if p.mat=='rail':p.mat='gs_iron'
  return ps
def one(f):
  n=os.path.basename(f)[:-4];ps=load(f);J=eng.Glb(f).j;hinge={q['name'].split('_')[0]:q['translation'][0] for q in J['nodes'] if 'translation' in q and q['name'][0] in 'lr'};hz=next((q['translation'][2] for q in J['nodes'] if q['name'].startswith('left') and 'translation' in q),0)
  G=number(ps,key=lambda g:(g[0].part!='post',g[0].part=='post' and g[0].name in MANY,-max(p.hi[1] for p in g)),many=MANY)
  sh={i:shape(g[0]) for i,g in enumerate(G,1)};D=f'{OUT}/{n}';os.makedirs(D,exist_ok=True)
  P=[p for p in ps if p.part=='post'];L=[p for p in ps if p.part!='post'];slide=any(p.part=='slide' for p in ps);rail=[p for p in P if p.name=='地上的轨'];B=[p for p in P if p.name!='地上的轨']
  LP=[p for p in B if p.c[0]<0];RP=[p for p in B if p.c[0]>0];bb=lambda q:(np.min([p.lo for p in q],0),np.max([p.hi for p in q],0))
  l0,l1=bb(LP);r0,r1=bb(RP);a,b=bb(L);al,ah=bb(ps);main=max(LP,key=lambda p:p.size[1]);Hp=l1[1]-Y0;W=f'住家大门';R_='从游戏模型直接量　坐标：右 +X，上 +Y，街上 +Z；地面在 Y = 0.10'
  lf=[p for p in L if p.part in('left','slide')];a1,b1=bb(lf);wd=[p for p in L if p.k!='iron'] or L;wb=bb([p for p in wd]);gap=min(p.lo[1] for p in wd)-Y0
  body=[p for p in LP if p.hi[1]>.6];cs=[p for p in LP if p.lo[1]<.75<p.hi[1]];c0,c1=eng.cutbox(cs,1,.75);pw=c1[0]-c0[0];pd=c1[2]-c0[2];rc0,rc1=eng.cutbox([p for p in RP if p.lo[1]<.75<p.hi[1]],1,.75);cc=(rc0[0]+rc1[0])/2-(c0[0]+c1[0])/2;clear=rc0[0]-c1[0]
  S=min(1500/(r1[0]-l0[0]),420);X0,X1=l0[0]-.03,max(r1[0],0)+.03
  bx=(X0,X1,Y0-.03,ah[1]+.02);F=[];ph='柱 ' if pw*S>190 else ''
  le=[p for p in L if p.part=='left'];
  bot=[[(c0[0],c1[0],ph),(c1[0],rc0[0],'两柱之间 '),(rc0[0],rc1[0],ph)],[((c0[0]+c1[0])/2,(rc0[0]+rc1[0])/2,'柱中心到柱中心 ')],[(l0[0],r1[0],'全宽 ')]]
  top_=max(p.hi[1] for p in wd)
  F.append(Fig('前面（从街上看，门关着）',ps,'前',S,box=bx,left=[[(Y0,l1[1],'柱高 ')],],right=[[(Y0,Y0+gap,'离地 '),(Y0+gap,top_,'门 ')]],bottom=bot,unit='m',fs=28))
  F.append(Fig('后面（从院子里看）',ps,'后',S,box=(-X1,-X0,bx[2],bx[3]),unit='m',fs=28,calls='all'))
  # 上面：门开的时候占的地方
  def sweep(d,px,py):
    if slide:
      u=3.3;z0,z1=-b[2],-a[2];q=[px(wb[0][0]+u),py(z1),px(wb[1][0]+u),py(z0)];x=q[0]
      while x<q[2]:d.line([x,q[1],min(x+18,q[2]),q[1]],fill=RED,width=3);d.line([x,q[3],min(x+18,q[2]),q[3]],fill=RED,width=3);x+=30
      for x in(q[0],q[2]):d.line([x,q[1],x,q[3]],fill=RED,width=3)
    else:
      for k,sg in(('left',1),('right',-1)):
        h=hinge[k];g=[p for p in L if p.part==k];w=max(abs(p.hi[0]-h) if sg>0 else abs(p.lo[0]-h) for p in g);c=(px(h),py(-hz));r=w*(px(1)-px(0));pts=[(c[0]+sg*r*math.cos(t),c[1]-r*math.sin(t)) for t in np.linspace(0,math.pi/2,40)];d.line(pts,fill=RED,width=3);d.line([c,pts[-1]],fill=RED,width=3)
  lw=b1[0]-a1[0]
  if slide:bt=(l0[0]-.03,max(ah[0],wb[1][0]+3.3)+.05,-max(l1[2],b[2])-.05,-min(l0[2],a[2])+.05);F.append(Fig('上面（上边是院子；红虚线是全开时门在的地方，往右推 3.3 米）',ps,'上',min(S,2300/(bt[1]-bt[0])),box=bt,left=[[(-max(l1[2],b[2]),-min(l0[2],a[2]),'')]],bottom=[[(wb[0][0],wb[1][0],'门宽 '),(wb[1][0],wb[1][0]+3.3,'推开 ')]],unit='m',fs=28,extra=sweep))
  else:
    w=max(abs(p.hi[0]-hinge['left']) for p in le);bt=(l0[0]-.03,r1[0]+.03,-max(l1[2],b[2])-.05,w-hz+.06);op=2*(-hinge['left']-max(p.hi[2] for p in le if p.part=='left')+hz);F.append(Fig('上面（上边是院子；红线是门开到 90 度占的地方）',ps,'上',S*.9,box=bt,left=[[(-l1[2],-l0[2],''),(0,w-hz,'往里 ')]],bottom=[[(hinge['left'],hinge['right'],'铰链到铰链 ')]],unit='m',fs=28,extra=sweep))
  # 剖面
  xs=.37*(wb[1][0]-wb[0][0])/2+(wb[0][0]+wb[1][0])/2 if slide else -.62
  q=[p for p in L];F.append(Fig(f'门从上到下切开（X = {xs:.2f}），往左看',[p for p in ps if p.part!='right' and not(p.part=='post' and p.c[0]>0 and p.name!='地上的轨')],'右',900/(ah[1]-Y0+.1),box=(-max(l1[2],b[2])-.03,-min(l0[2],a[2])+.03,Y0-.03,ah[1]+.02),cut=xs,left=[[(Y0,top_,'到地面 ')]],bottom=[[(-l1[2],-l0[2],'')]],unit='mm',fs=26,calls='all'))
  rows=[['开法','推拉，往右推约 3.3 米' if slide else '双开，往院子里，最多 90 度'],['柱中心到柱中心',f'{cc:.3f} 米'],['两柱之间净宽',f'{clear:.3f} 米'],['柱子（半高处）',f'{pw:.3f} × {pd:.3f} 米'],['柱高（从地面）',f'{Hp:.3f} 米'],['门高 / 离地',f'{top_-Y0-gap:.3f} / {gap:.3f} 米'],['门宽' if slide else '一扇门宽',f'{(bb([p for p in wd if p.part in("left","slide")])[1][0]-bb([p for p in wd if p.part in("left","slide")])[0][0]):.3f} 米'],['门厚（连铁件）',f'{b[2]-a[2]:.3f} 米']]
  if not slide:rows+=[['铰链',f'X ±{abs(hinge["left"]):.3f}，Z {hz:.3f}，竖直'],['开到 90 度中间能过',f'{op:.3f} 米'],['两扇中间的缝',f'{max(0,min(p.lo[0] for p in wd if p.part=="right")-max(p.hi[0] for p in wd if p.part=="left"))*1000:.0f} 毫米']]
  else:rows+=[['门在柱子后面',f'门中线 Z {float(np.median([p.c[2] for p in wd])):.3f}'],['地上的轨',f'长 {rail[0].size[0]:.2f} 米，X {rail[0].lo[0]:.2f} 到 {rail[0].hi[0]:.2f}' if rail else '没有']]
  rows+=[['零件',f'{len(ps)} 件，{len(G)} 种'],['三角形',f'{sum(len(p.I) for p in ps):,}']];F.append(Text('主要的数',rows,fs=28))
  page(f'{D}/1_外形和剖面.jpg',f'{n}　{W}　外形和剖面（单位：米，剖面毫米）',F,R_)
  # 2 细部
  F=[];SP=900/(l1[1]-l0[1]);
  for v,t in(('前','左柱，街上这面'),('右','左柱，靠门这面'),('后','左柱，院子这面')):F.append(Fig(t,LP,v,SP,left=[[(l0[1],l1[1],'')]] if v=='前' else (),bottom=[[((l0[0],l1[0],'') if v=='前' else (-l1[0],-l0[0],'') if v=='后' else (-l1[2],-l0[2],''))]],fs=26,calls='all' if v=='前' else None))
  F.append(Fig('左柱从中间切开，往院子看',LP,'前',SP,cut=(c0[2]+c1[2])/2+.0007,bottom=[[(c0[0],c1[0],'')]],fs=26))
  F.append(Fig('左柱上面',LP,'上',min(520/max(l1[0]-l0[0],l1[2]-l0[2]),1400),left=[[(-l1[2],-l0[2],'')]],bottom=[[(l0[0],l1[0],'')]],fs=26))
  F.append(Fig('左柱半高处横切',cs,'上',min(440/max(pw,pd),1400),box=(c0[0]-.01,c1[0]+.01,-c1[2]-.01,-c0[2]+.01),cut=.75,left=[[(-c1[2],-c0[2],'')]],bottom=[[(c0[0],c1[0],'')]],fs=26))
  hp=[p for p in L if p.name in('门环','门环座','门闩','把手','把手底片','铁件')]
  if hp:
    u=[p for p in hp if p.name in('门环','把手','门闩')] or hp;h0,h1=bb(u);cx=(h0+h1)/2;r=.24
    F.append(Fig('把手，街上这面',ps,'前',1350,box=(cx[0]-r,cx[0]+r,cx[1]-r,cx[1]+r),frame=True,bar=100,fs=26,calls='all'));F.append(Fig('门闩，院子这面',ps,'后',1350,box=(-cx[0]-r,-cx[0]+r,cx[1]-r,cx[1]+r),frame=True,bar=100,fs=26,calls='all'))
    F.append(Fig(f'把手从上往下看（切在离地 {(cx[1]-Y0)*1000:.0f}）',ps,'上',1350,box=(cx[0]-r,cx[0]+r,-.12-np.median([p.c[2] for p in wd]),.12-np.median([p.c[2] for p in wd])),cut=cx[1],frame=True,bar=100,fs=26))
  if not slide:
    hh=[p for p in ps if p.c[0]<0 and p.name in('铰链轴','门轴套','皮合页座')];yy=(min(p.c[1] for p in hh) if hh else .5);F.append(Fig('下面的铰链，院子这面',ps,'后',900,box=(-hinge['left']-.45,-hinge['left']+.16,yy-.17,yy+.17),frame=True,bar=100,fs=26,calls='all'));F.append(Fig('下面的铰链，从上往下看（切开）',ps,'上',900,box=(hinge['left']-.25,hinge['left']+.45,-.2,.2),cut=yy,frame=True,bar=100,fs=26))
  else:
    wh=[p for p in L if p.name=='轮子']
    if wh:q=wh[0];F.append(Fig('轮子和轨，从院子看',ps,'后',1500,box=(-q.c[0]-.16,-q.c[0]+.16,Y0-.02,Y0+.28),frame=True,bar=100,fs=26,calls='all'));F.append(Fig('轮子和轨，切开从右边看',[p for p in ps if p.part!='post' or p.name=='地上的轨'],'右',1500,box=(-q.c[2]-.1,-q.c[2]+.1,Y0-.02,Y0+.28),cut=q.c[0],frame=True,bar=100,fs=26))
  page(f'{D}/2_细部.jpg',f'{n}　{W}　细部（单位：毫米）',F,R_,note='斜线是切到的地方。号码就是零件表里的号。')
  for p in ps:p.skip=p.name in MANY and p is not max(G[p.no-1],key=lambda q:q.size.prod())
  GG=[]
  for g in G:
    if g[0].name in MANY:q=max(g,key=lambda q:q.size.prod());q.more='（最大的一块）';GG.append([q]*1+[x for x in g if x is not q])
    else:GG.append(g)
  catalog(f'{D}/3_每个零件.jpg',f'{n}　{W}　每个零件（单位：毫米）',GG,R_,shapes=sh_(sh,GG))
  head=f'从 `模型/{n}.glb` 直接量。大小是宽（X）× 高（Y）× 前后（Z），单位毫米。中心是米：右 +X，上 +Y，街上 +Z，原点在两根柱子正中间，地面在 Y = 0.10。门是关着的样子。图上的号就是这里的号。'
  js=table(n,G,sh,MANY,head,f'{D}/4_零件表.md');v=lambda x:round(float(x),4)
  json.dump(dict(名字=n,单位='零件大小是毫米，中心和主要的数是米',坐标='右 +X，上 +Y，街上 +Z，原点在两柱正中，地面 Y=0.10，门关着',数=dict(总高=v(ah[1]),全宽=v(ah[0]-al[0]),前后=v(ah[2]-al[2]),开法='推拉' if slide else '双开',柱中心距=v(cc),净宽=v(clear),柱宽=v(pw),柱前后=v(pd),柱高=v(Hp),门高=v(top_-Y0-gap),门离地=v(gap),铰链X=[v(x) for x in hinge.values()],铰链Z=v(hz),开到90度净宽=0 if slide else v(op),推开=3.3 if slide else 0),三角形=sum(len(p.I) for p in ps),零件=js),open(f'{D}/数.json','w'),ensure_ascii=False,separators=(',',':'))
  return n,len(ps),len(G),[p.name for p in ps if p.name in('铁件','灰泥件','竹件')][:3]
def sh_(sh,GG):
  for g in GG:
    if g[0].name in MANY:sh[g[0].no]=eng.shape(g[0])
  return sh
if __name__=='__main__':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/*.glb')) if not ONLY or os.path.basename(f)[:-4] in ONLY]
  with Pool(4) as P:
    for r in P.imap_unordered(one,fs):print(*r,flush=True)
