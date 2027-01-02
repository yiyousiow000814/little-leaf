# 第二部分：掉头、停位加宽、人行道、搬动的东西
sys.path.insert(0,'/tmp/x/v6')
from uturn import sweep,CARS
ZU=438.9
def ut(sd,front):        # sd=+1：往东的车（v>0，s 变小）在斑马线西边转；front = 最前面离斑马线边 0.5 米
  o=sweep('消防车',2.85);mx=max(sweep(n,2.85)[:,0].max() for n in CARS);G=[]
  for n in CARS:
    q=sweep(n,2.85);q=np.c_[front+sd*(mx-q[:,0]),q[:,1]*sd];h=[shapely.MultiPoint(q[i:i+8]).convex_hull for i in range(0,len(q)-8,4)];G.append((n,unary_union(h)))
  return G
UT={1:ut(1,ZU+1.6+1.6),-1:ut(-1,ZU-1.6-1.6)}
OPEN=[]
for sd,G in UT.items():
  u=unary_union([g for _,g in G]).intersection(box(0,-MED,1200,MED)).bounds;OPEN.append((u[0]-.4,u[2]+.4))
# 停位：直的部分 a..b；掉头那两个把凹口接长
BAYP=[]
for a,b,sd,k in BUS:
  P_=bayp(a,b,sd)
  if (a,sd)==(407.,1):P_=Polygon([(a-8,7.9),(a,10.05),(433.4,10.05),(436.9,7.9)])
  if (a,sd)==(465.5,-1):P_=Polygon([(440.9,-7.9),(444.4,-10.05),(b,-10.05),(b+8,-7.9)])
  P_=P_.union(box(P_.bounds[0]-3,min(7.5*sd,7.95*sd),P_.bounds[2]+3,max(7.5*sd,7.95*sd))).buffer(-2.5,quad_segs=16).buffer(2.5,quad_segs=16).buffer(2.5,quad_segs=16).buffer(-2.5,quad_segs=16) if False else P_
  BAYP.append((a,b,sd,k,P_))
BAYU=unary_union([p for *_,p in BAYP])
OLDROAD=unary_union([g for k,g in ROAD0 if '步道' not in k and '平石' not in k])
P0=unary_union([g for _,g in PAV0])
BED=unary_union([g for g in Cc(P0) if g.intersects(box(860,-.5,980,7)) and g.area<120 and g.centroid.y<8 and g.centroid.y>-2])      # 车道上的两个圆花坛
BED=unary_union([g.convex_hull for g in Cc(BED)])
P0=P0.difference(box(0,-7.95,1200,7.95)).difference(BED)
REB=[m for m in MT if m['k']=='岛'];KEEP=[m for m in MT if m['k']!='岛']
for m in REB:
  if m['n'] not in('匠人巷','灯火巷'):
    z=box(0,min(m['sg']*19,m['sg']*60),1200,max(m['sg']*19,m['sg']*60));m['J']=max(Cc(m['J'].difference(P0.intersection(z).buffer(.05)).buffer(-.2).buffer(.2)),key=lambda g:g.area)
for m in REB:          # 巷子里的路缘：小缺口、小尖角都磨顺
  if m['n'] not in('匠人巷','灯火巷'):
    sg=m['sg'];_f=box(0,min(sg*7,sg*14.5),1200,max(sg*7,sg*14.5));_j=m['J'];_s=_j.buffer(1.6,quad_segs=16).buffer(-3.2,quad_segs=16).buffer(1.6,quad_segs=16)
    m['J']=max(Cc(unary_union([_j.intersection(_f),_s.difference(_f)]).difference(HU.buffer(1.2)).buffer(.03).buffer(-.03)),key=lambda g:g.area)
JR=unary_union([m['J'] for m in REB]);ISL=unary_union([m['isl'] for m in REB if m['isl'] is not None])
JK=unary_union([OLDROAD.intersection(box(m['s']-34,min(8*m['sg'],m['sg']*m['top']),m['s']+34,max(8*m['sg'],m['sg']*m['top']))) for m in KEEP]).difference(box(0,-8,1200,8)).buffer(-.3).buffer(.3)
# 重做的巷口：旧路面多出来的地方补成人行道
FILL=unary_union([OLDROAD.intersection(box(m['s']-26,min(7.9*m['sg'],m['sg']*(m['top']-.1)),m['s']+26,max(7.9*m['sg'],m['sg']*(m['top']-.1)))) for m in REB]).difference(box(0,-7.95,1200,7.95)).difference(JR)
# 停位后面：人行道往后让，至少留 2.5 米走路
BACK=unary_union([box(p.bounds[0]-1,min(8*sd,12.75*sd),p.bounds[2]+1,max(8*sd,12.75*sd)) for *_,sd,k,p in BAYP]).difference(HU.buffer(.05))
CORN=JR.buffer(2.6,quad_segs=16).difference(unary_union([OLDROAD,HU.buffer(.05),box(0,-8,1200,8)]))
PAVE=unary_union([P0,FILL,BACK,CORN]).buffer(.06,join_style=2).buffer(-.06,join_style=2).difference(unary_union([JR,JK,BAYU,HU,box(0,-8,1200,8)])).intersection(box(A0,-45,A1,45))
PAVE=unary_union([g for g in Cc(PAVE.buffer(-.05).buffer(.05)) if g.area>1.5])
_rg=unary_union([box(A0,-8.02,A1,8.02),BAYU]).buffer(.45,join_style=2).intersection(PAVE.buffer(.5,join_style=2)).difference(unary_union([JR,JK,BAYU,HU,box(0,-8,1200,8)]))   # 人行道一直铺到路缘，不留缝
PAVE=unary_union([PAVE,_rg]).buffer(.02).buffer(-.02).intersection(box(A0,-45,A1,45))
ROAD=unary_union([box(A0,-8.02,A1,8.02),BAYU])
# 小巷868 西边的转角：去掉凹进去的小缺口，路缘一条顺的弯
_t8=Polygon([(885.4,8.),(888.,8.),(888.,8.68)]);BAYU=unary_union([BAYU,_t8]).buffer(.01).buffer(-.01)
_c8=unary_union([g for g in Cc(PAVE.intersection(box(879,7.9,904,34))) if g.bounds[1]<10]).buffer(3.2,quad_segs=24).buffer(-3.2,quad_segs=24).intersection(box(879.3,8.,896,26));_c8=unary_union([_c8,box(881.,8.,887.4,9.8)]).difference(unary_union([BAYU,box(0,-8.02,1200,8.02)]))
# 小巷962：圆花坛拿掉以后留下的半圆补平，西边转角补上人行道
_b9=Point(969.8,3.4).buffer(6.2).intersection(box(950,8.,990,10.5));JK=unary_union([JK,_b9]).buffer(.02).buffer(-.02)
_w9=JK.buffer(2.3,quad_segs=16).difference(JK).intersection(box(976.5,11.3,985.5,17.5)).difference(unary_union([OLDROAD,HU.buffer(.05)]))
PAVE=unary_union([PAVE,_w9]).difference(unary_union([_t8,_b9]));ROAD=unary_union([ROAD,_t8])
PAVE=unary_union([PAVE,_c8]).buffer(.02).buffer(-.02);JR=JR.difference(_c8);JK=JK.difference(_c8)
for m in MT:
  if m['n']=='小巷868':m['J']=m['J'].difference(_c8)
CAR=unary_union([ROAD,JR,JK])          # 车走的地方
if __name__=='__main__':
  print('掉头开口',[tuple(round(x,1) for x in o) for o in OPEN]);print('花坛',[tuple(round(x,1) for x in g.bounds) for g in Cc(BED)])
  for sd,G in UT.items():
    for n,g in G:
      over=g.difference(CAR).intersection(box(0,-20,1200,20)).area;print(sd,n,[round(x,1) for x in g.bounds],'压到人行道',round(over,2),'离斑马线',round(g.distance(box(ZU-1.6,-8,ZU+1.6,8)),2))
  for a,b,sd,k,p in BAYP:
    L=[]
    for s in np.arange(p.bounds[0]+1,p.bounds[2],1.):
      e=p.intersection(LineString([(s,0),(s,sd*12)]));k0=max(abs(e.bounds[1]),abs(e.bounds[3]));l=LineString([(s,sd*(k0+.01)),(s,sd*30)]).intersection(HU);L.append((round((Point(s,sd*k0).distance(l) if not l.is_empty else 30),1)))
    print('停位',a,sd,k,'后面到房子最少',min(L),'占到园地',round(BACK.intersection(GR).intersection(box(p.bounds[0]-1,-20 if sd<0 else 0,p.bounds[2]+1,0 if sd<0 else 20)).area,1))
  w=[]
  for s in np.arange(16,LEN-16,1.):
    for sd in(-1,1):
      l=LineString([(s,sd*8.0),(s,sd*20)]).intersection(PAVE)
      if l.is_empty:continue
      q=min(Cc(l),key=lambda g:abs(g.centroid.y));
      if q.length<2.4 and l.length<2.4:w.append((round(s),sd,round(q.length,1)))
  print('人行道窄过 2.4',w)
