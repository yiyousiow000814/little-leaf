# the central rubbish station of 初晴, laid out anew between the motorway and the country road (the motorway used to cut the old one in two), and that country road,
# which used to vanish under the motorway: it now meets 东望公路 in the open, 90 m north of the bridge.
# "python3 wastesite.py" runs before joints.py; "python3 wastesite.py late" adds the drawn ground (site/marks.js, depot) when all roads and yards are done.
import pickle,math,sys,random
from shapely.geometry import *
from shapely.ops import unary_union
O=(13480.,6623.);A=.3;ca,sa=math.cos(A),math.sin(A)          # local frame: u runs along the motorway to the east, v towards it
F=lambda u,v:(O[0]+u*ca-v*sa,O[1]+u*sa+v*ca)
inv=lambda x,y:((x-O[0])*ca+(y-O[1])*sa,-(x-O[0])*sa+(y-O[1])*ca)
SITE=[(6,-3),(424,-3),(422,-32),(398,-50),(376,-72),(312,-136),(286,-156),(262,-167),(160,-204),(124,-212),(62,-202),(24,-176),(4,-148)]
CELL=Polygon([(240,-104),(262,-110),(286,-126),(314,-116),(348,-84),(382,-54),(404,-32),(400,-14),(300,-12),(246,-14),(236,-42),(235,-80)]).buffer(-20).buffer(36).buffer(-16)
rd=lambda g:[round(v,1) for p in list(g.exterior.coords)[:-1] for v in p]
big=lambda g:max(getattr(g,'geoms',[g]),key=lambda u:u.area)
W=pickle.load(open('/tmp/h/world.pkl','rb'))
if 'late' in sys.argv:
    m=[m for m in W.get('marks',[]) if m['t']!='depot'];lv=[big(CELL.buffer(-d-(9 if d else 0)).buffer(9 if d else 0)).simplify(.25) for d in(0,7,13,24,30,41)]
    act=big(lv[4].intersection(Polygon([(225,-130),(308,-130),(318,-60),(312,0),(225,0)]))).simplify(.3);sheet=big(lv[4].difference(act.buffer(1)).intersection(Polygon([(300,-140),(334,-140),(346,0),(300,0)]))).simplify(.3);grass=big(lv[0].difference(Polygon([(200,-200),(340,-200),(352,20),(200,20)]))).simplify(.3)
    m.append(dict(t='depot',n='垃圾总收集站',x=O[0],y=O[1],a=A,f=1,r=480,site=[v for p in SITE for v in p],lv=[rd(q) for q in lv],act=rd(act),sheet=rd(sheet),grass=rd(grass)));W['marks']=m
    pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('depot drawn',[round(q.area) for q in lv],'open',round(act.area));sys.exit()
RD,BL,AR,PT,LN,PO,LB=(W[k] for k in('roads','blds','areas','pts','lines','pois','labels'))
OLD=unary_union([a['g'] for a in AR if a['k']=='dumpyard']).buffer(9);S=Polygon([F(*p) for p in SITE]);Z=OLD.union(S.buffer(6))
print('old yard',round(OLD.area),'new',round(S.area))
BL[:]=[b for b in BL if not b['g'].intersects(Z)]
AR[:]=[a for a in AR if not(a['k'] in('dumpyard','capped','quarry','dumpfill','leachpond','leachpond2','asphalt') and a['g'].distance(OLD)<30)]
PT[:]=[p for p in PT if not Z.buffer(12).contains(Point(p[1],p[2]))]
LN[:]=[l for l in LN if not(l['k'] in('leachditch','windnet','fence','ditch','notch') and l['l'].distance(OLD)<14 and l['l'].length<1500)]
LB[:]=[l for l in LB if not(l['c']=='part' and Z.buffer(16).contains(Point(l['x'],l['y'])))]
RD[:]=[r for r in RD if not(r['c'] in('path','rural') and r['l'].length<420 and r['l'].intersects(OLD.buffer(-12)))]
RD[:]=[r for r in RD if not(r['c'] in('path','trail') and r['l'].length<80 and r['l'].distance(Point(13800,6535))<4)]
# ---- the country road
r=next(r for r in RD if r['c']=='rural' and r['l'].length>2500 and r['l'].distance(Point(14036,6797))<2);c=list(r['l'].coords);k=min(range(len(c)),key=lambda i:math.dist(c[i],(13963,6736)))
n=c[:k+1]+[(14020,6754),(14088,6756),(14160,6742),(14232,6722),(14284,6716),(14322,6734),(14350,6784)]
for _ in range(3):
    t=n[k:];q=[t[0]]
    for a,b in zip(t,t[1:]): q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
    n=n[:k]+q+[t[-1]]
hw=next(q for q in RD if q.get('n')=='东望公路' and q['l'].distance(Point(14350,6784))<4);e=hw['l'].interpolate(hw['l'].project(Point(14350,6784)));n[-1]=(e.x,e.y);r['l']=LineString(n);print('country road',round(r['l'].length),'meets 东望公路 at',round(e.x),round(e.y))
def road(c,w=7): RD.append(dict(c='rural',n=None,l=LineString([F(*p) for p in c]),w=w,isl=2,fp=1,tn=[],br=[],bt=[],ov=[],oa=[],un=[]))
g=r['l']
def stub(u,v,u1,v1):                                         # from the country road to the gate
    p=g.interpolate(g.project(Point(F(u,v))));q=inv(p.x,p.y);road([q,((q[0]+u1)/2,(q[1]+v1)/2),(u1,v1)])
stub(286,-176,275,-155);stub(166,-223,158,-200)
AR.append(dict(k='dumpyard',g=S,a=A,pri=.85))
B=lambda parts,use,n=None,h=1,k='factory':BL.append(dict(parts=[(*F(u,v),w,d,A+q,t,col) for u,v,w,d,q,t,col in parts],k=k,n=n,a=None,h=h,use=use,public=1,g=unary_union([Polygon([(F(u,v)[0]+x*math.cos(A+q)-y*math.sin(A+q),F(u,v)[1]+x*math.sin(A+q)+y*math.cos(A+q)) for x,y in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]) for u,v,w,d,q,t,col in parts])))
B([(158,-151,80,30,0,'gable','#8b6f58'),(128,-170,20,8,0,'flat','#7d7468')],'分拣棚。传送带两边站着人，纸、玻璃、铁和布一样一样挑出来，旁边的压实机整天在响','垃圾总收集站',2)
B([(46,-142,38,20,0,'gable','#6f5a4e'),(71,-140,12,14,0,'flat','#9a8f82')],'焚烧炉。只有修不好、也分不开的才进去，炉子三天才点一次火',None,2)
B([(269,-139,4,9,-.2,'flat','#c98d5a')],'过磅的小屋，夹在进出两台地磅中间，每一车都要记重量',None,1,'shed')
B([(193,-178.6,24,9,0,'hip','#a9583f')],'办公室和司机休息室。早上四点亮灯，门口有一排洗靴子的水龙头',None,1,'house')
B([(229,-160,28,12,.34,'gable','#b98a4f')],'旧物仓库，还能用的东西擦干净，星期六让人来挑',None,1,'ware')
B([(207,-36,13,9,0,'gable','#7f8f86')],'渗水处理间。池子里的黑水在这里过滤，干净了才送去污水处理中心',None,1,'shed')
rn=random.Random(77);P=lambda k,u,v,a=0,s=1:PT.append((k,*F(u,v),A+a,s))
[P('gtruck',52+i*6.4,-184,1.57) for i in(0,1,3,4,6)]           # the lorries that are home; the empty bays are out on their rounds
P('gtruck',276.4,-145,1.8);P('gtruck',150,-109.6,3.14);P('gtruck',214,-66,1.5);P('gtruck',128,-125,1.57);P('gtruck',160,-125,1.57);P('gtruck',272.5,-61,.3)
P('digger',137,-84,.7);P('dozer',286,-60,.5);P('dozer',264,-36,2.6);P('roller',290,-92,.3);P('digger',80,-32,.2);P('forklift',200,-76,1.2);P('forklift',176,-120,.4)
P('chimney',78,-151,0,1.9);P('smoke',79,-154,-.7,2.1);P('taps',207,-176)
[P('aerator',120+i*12,-38) for i in range(3)];[P('aerator',164+i*11,-38) for i in range(2)]
[P('crow',274+rn.gauss(0,18),-62+rn.gauss(0,20),rn.uniform(0,6),rn.uniform(.9,1.3)) for _ in range(30)];[P('crow',138+rn.gauss(0,9),-88+rn.gauss(0,6),rn.uniform(0,6)) for _ in range(9)]
# a belt of trees hides the yard from the motorway and from the road, never a tidy row
def belt(a,b,st,s0,keep=lambda u,v:True):
    L=math.dist(a,b)
    for i in range(int(L/st)):
        t=(i+.5+rn.uniform(-.3,.3))*st/L;u,v=a[0]+(b[0]-a[0])*t+rn.uniform(-1.6,1.6),a[1]+(b[1]-a[1])*t+rn.uniform(-1.6,1.6)
        if rn.random()<.88 and keep(u,v): P(rn.choice(('round','round','round','palm')),u,v,rn.uniform(0,6),s0*rn.uniform(.75,1.3))
belt((8,3),(420,3),7.5,.95);belt((12,8.6),(418,8.6),11,.8);belt((-2,-8),(-2,-146),9,.9);belt((0,-156),(56,-206),9,.9);belt((178,-207),(250,-180),8,.8)
ex=Polygon([F(*p) for p in SITE]).exterior;gt=unary_union([Point(F(275.5,-161)).buffer(8.5),Point(F(158.6,-204.6)).buffer(5.5)]);[LN.append(dict(k='fence',l=q)) for q in ex.difference(gt).geoms]
LN.append(dict(k='windnet',l=LineString([F(*p) for p in((302,-138),(320,-122),(352,-90),(384,-60),(408,-37),(410,-10))])))
PO[:]=[p for p in PO if p['n'] not in('垃圾总收集站','黑水沟沉淀池')];x,y=F(158,-151)
PO.append(dict(i='bin',n='垃圾总收集站',x=x,y=y,lv=0,d='在绿洲北边的荒地上，方圆半公里没有人住。初晴的垃圾每天早上送到这里：先过磅，能用的挑出来，能分的分，厨余拿去堆肥，最后剩下的才烧掉或者一层一层埋起来。埋满的地方盖土种草。风大的时候，网外面也会挂着几个袋子。'))
x,y=F(140,-38);PO.append(dict(i='drop',n='渗水处理池',x=x,y=y,lv=3,d='填埋区底下渗出来的黑水先流到这两个池子，打进空气，沉淀以后再过滤，最后送去污水处理中心。'))
for t,u,v in(('地磅',269,-128),('今天早上的垃圾',138,-101),('分拣棚',158,-146),('填埋区',270,-50),('黑色盖布',326,-52),('盖土种草',372,-34),('焚烧炉',46,-136),('堆肥',54,-79),('打包好的废料',192,-100),('旧物仓库',229,-154),('垃圾车停车场',74,-170),('分类料仓',56,-93),('排气井',356,-62)):
    x,y=F(u,v);LB.append(dict(c='part',t=t,x=x,y=y))
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('depot laid out')
