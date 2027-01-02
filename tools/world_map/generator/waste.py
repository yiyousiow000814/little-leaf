# rubbish: a collection point in every place, each laid out for itself, and one large station far from the houses (exec'd in facil.py, last)
WST=[]                                       # (place, x, y, door x, door y)
_wr=rng_(4471)
def _wreg(n,s,b=-3): WST.append(dict(n=n,x=s.x,y=s.y,g=s(0,-s.d/2-2)))
def _row(s,ks,a,b,st=2.6,r=0): [s.pt(k,a+i*st,b,r) for i,k in enumerate(ks)]
ALL4=('skip_g','skip_b','skip_y','skip_r')
_D='每天早上六点以前，把家门口的垃圾桶放好，车子收完会送去总收集站。'
def _town(n,at,w,d,g,**k):
    if not any(r['n']==at[0] and r['l'].distance(Point(VL[n]['x'],VL[n]['y']))<1800 for r in roads): print('no such street yet',n,at)
    at=at if any(r['n']==at[0] and r['l'].distance(Point(VL[n]['x'],VL[n]['y']))<1800 for r in roads) else (0,260)
    s=_pl(n,at,w,d,g,**k)
    if s.ok: _wreg(n,s)
    return s
s=_town('小叶镇',('仓库街',.55),40,28,'asphalt',R=420,evict=5)
if s.ok:                                      # a drive-through: in on the left, out on the right
    s.bl([(0,9,26,7,'flat','#8f9f86')],'分类箱上面的雨棚','小叶镇垃圾站',1,'canopy');_row(s,('skip_r','skip_r','skip_b','skip_g','skip_y','skip_y','compact'),-10,3.6,3.1);s.pt('gtruck',4,-4.6);s.ps('arrow',[(-13,-4.6),(13,-4.6)]);s.bl([(15.6,9,6,8,'gable','#a57c55')],'管理员的小屋，窗台上摆着别人丢掉的花盆',k='shed');s.pt('table',9,12.6);s.pt('board',-17,3,1.57);s.way([(-15,-14),(-14,-4.6),(14,-4.6),(15,-14)],4.4,'path');s.edge('hedge',gates=((-15,'S',7),(15,'S',7)));s.tag(('还能用的，拿走吧',15,3.6),('垃圾车停这里',4,-8));s.poi('bin','小叶镇垃圾站',_D+'旁边有一个架子，放着还能用的旧东西。',0,9,1)
s=_town('小叶镇',('南岸街',.3),24,17,'court',R=420,evict=4)
if s.ok: _row(s,ALL4,-6,3.4,3);s.ln('lowwall',[(-11,-1),(-11,7.4),(11,7.4),(11,-1)]);s.pt('gtruck',0,-4.6);s.tr('round',(-9,9),(9.4,9));s.pt('bench',9,1,1.57);s.poi('bin','南岸垃圾站',_D,0,3,1)
s=_town('森林小镇',('锯木街',.7),34,24,'yard',R=320,evict=3)
if s.ok:
    s.bl([(-6,7,16,6,'gable','#6f5a3c')],'分类棚，屋顶长满青苔','森林小镇垃圾站',1,'shed');_row(s,('skip_b','skip_g','skip_y','skip_r'),-11,2.4,3.2);_row(s,('compost','compost','compost'),6,6,4,1.57);s.ps('logs',[(14,-2,1.57)]);s.pt('barrow',10.6,1,.4);s.pt('gtruck',-3,-5.4);s.edge('fence',gates=((-3,'S',16),));s.tag(('落叶和果皮堆肥',9.6,10));s.poi('bin','森林小镇垃圾站','落叶、果皮和木屑留在镇上堆肥，其他的早上由垃圾车带走。',-6,7,1)
s=_town('海边小镇',('船木巷',.5),36,22,'deck',R=360,evict=4,cls=('street','main','lane'))
if s.ok:
    s.ln('whitewall',[(-17,-3),(-17,10),(17,10),(17,-3)]);_row(s,('skip_r','skip_b','skip_g','skip_y'),-13,5.4,3.1);s.pt('net',3,6);s.pt('net',7,6.6,.4);s.pt('barrel',11,7);s.pt('barrel',12.4,6.4);s.bl([(13.4,1.4,5,6,'gable','#6f9ab0')],'收旧渔网的小屋',k='shed');s.pt('gtruck',-4,-5);s.tag(('旧渔网回收',6,2.6));s.poi('bin','海边小镇垃圾站','三面有墙，海风大的时候纸片不会飞出去。旧渔网另外收，补一补还能用。',-6,5,1)
s=_town('欧洲旧城区',('外环街',.62),30,20,'court',R=700,evict=5)
if s.ok:
    s.ln('stonewall',[(-14,-7),(-14,9),(14,9),(14,-7)]);[s.pt('hatch',-9+i*3.4,3.4,0) for i in range(5)];s.pt('gtruck',-2,-4.4);s.bl([(10.6,5.4,5,6,'hip','#a9583f')],'清洁工换衣服的石头屋',k='shed');s.pt('cart',10,-1.4);s.pt('gaslamp',-12,-6);s.pt('ginkgo',-11,7.4,0,.8);s.tag(('地下垃圾箱',-2,7),('手推车',10,-4));s.poi('bin','旧城垃圾站','箱子藏在地下，路面只看得到五个投放口。步行区的垃圾由清洁工用手推车送来。',-2,3,1)
s=_town('欧洲旧城区',('港口大街',.4),28,18,'asphalt',R=700,evict=5)
if s.ok: _row(s,('skip_r','skip_b','compact'),-6,4,3.4);s.pt('fishbox',5,4);s.pt('fishbox',6.6,4.4);s.pt('gtruck',0,-4);s.edge('fence',gates=((0,'S',20),));s.poi('bin','旧城港垃圾站','船上带回来的垃圾也在这里过磅。',-4,4,1)
s=_town('沙漠绿洲',('环湖路',.35),32,24,'court_d',R=420,evict=4)
if s.ok:
    s.ln('adobewall',[(-15,-4),(-15,11),(15,11),(15,-4)]);_row(s,('skip_r','skip_b','skip_g'),-11,6,3.2);_row(s,('compost','compost'),2,6.6,4,1.57);s.pt('awning',-8,2.4);s.pt('camel',11,3,.6);s.pt('cart',11,7,1.57);s.pt('gtruck',-3,-6);s.pt('palm',13,-8);s.tag(('椰枣叶堆肥',4,10));s.poi('bin','沙漠绿洲垃圾站','果核和叶子堆成肥，拿回去种椰枣。其他的装车，沿东线公路运走。',-6,6,1)
s=_town('雪山村庄',('松灯巷',.3),30,20,'snowlot',R=420,sm=.36,evict=3,cls=('rural','street','lane','main'))
if s.ok:
    s.bl([(0,5,20,7,'gable','#7a4d3b')],'斜屋顶的分类棚，雪会自己滑下来','雪山村庄垃圾站',1,'shed');_row(s,('skip_r','skip_b','skip_g','skip_y'),-6,.4,3.4);s.pt('sled',11.6,3,1.57);s.pt('snowheap',-13,4);s.pt('snowheap',13,-6,.4,.8);s.pt('gtruck',0,-6);s.poi('bin','雪山村庄垃圾站','箱盖有铁扣，熊打不开。封山的日子，垃圾先冻在这里，路通了再收。',0,5,1)
s=_town('云端城市',('缆车坪',.5),24,18,'terrace',R=420,sm=.4,evict=3)
if s.ok: _row(s,('skip_b','skip_g','skip_r'),-5,4,3.4);s.pt('winch',6.6,3,1.57);s.ps('crate',[(6,-2),(7.6,-2.4)]);s.edge('whitewall',gates=((0,'S',12),));s.tag(('挂上货缆',6.6,6.4));s.poi('bin','云端城市垃圾站','垃圾装进密封箱，清早跟着第一班货缆下山，在雪山村庄换上垃圾车。',-2,4,1)
# ---- 眠风: eleven places, eleven different corners
s=_town('枫林城',('七条',.8),30,20,'court',R=520,evict=4)
if s.ok: s.ln('whitewall',[(-14,-5),(-14,9),(14,9),(14,-5)]);s.bl([(-2,6,20,5,'hip','#6e665f')],'瓦顶的分类棚，和旁边的房子一样高','枫林城垃圾站',1,'shed');_row(s,('skip_r','skip_b','skip_g','skip_y'),-8,2,3.4);s.pt('redmaple',10,6,0,1.1);s.pt('gtruck',0,-5);s.poi('bin','枫林城垃圾站','秋天要多加三班车，全是落叶。',-2,5,1)
s=_town('枫林城',('西城根',.65),20,15,'gravelc',R=520,evict=3)
if s.ok: _row(s,('compost','compost','skip_g','skip_b'),-6,3,3.6);s.edge('hedge',gates=((0,'S',12),));s.poi('bin','西城根垃圾站','两格落叶堆肥，春天分给有院子的人家。',0,3,1)
s=_town('星川',('学园前',.2),32,22,'asphalt',R=560,evict=5)
if s.ok: s.bl([(0,4,28,12,'flat','#9aa5ad')],'两层的垃圾站，一楼收，二楼是清洁队的淋浴间和食堂','星川垃圾站',2,'ware');s.pt('compact',-9,-5);s.pt('gtruck',0,-6.4);s.pt('gtruck',7,-6.4);s.pt('vending',13,-3.4);s.poi('bin','星川垃圾站','凌晨四点到六点最忙。隔壁的早餐店为他们提早开门。',0,4,1)
s=_town('星川',('河端街',.8),20,14,'asphalt',R=560,evict=4)
if s.ok: _row(s,ALL4,-5,3,3);s.edge('fence',gates=((0,'S',14),));s.pt('gtruck',0,-4);s.poi('bin','河端垃圾站',_D,0,3,1)
s=_town('灯河港',('仓库路',.4),28,18,'court',R=460,evict=4)
if s.ok: s.bl([(-6,5,14,7,'gable','#a9583f')],'旧货仓的一角','灯河港垃圾站',1,'ware');_row(s,('skip_r','skip_b','skip_g'),4,4,3.2);s.pt('gaslamp',-12,-6);s.pt('fishbox',12.6,1);s.pt('gtruck',-1,-4.6);s.poi('bin','灯河港垃圾站','旧灯泡和碎玻璃分开收，玻璃街的人拿回去重新吹。',-6,5,1)
s=_town('白鹤城',('松影路',.8),24,17,'gravelc',R=460,evict=4)
if s.ok: s.ln('whitewall',[(-11,-4),(-11,7.6),(11,7.6),(11,-4)]);_row(s,('skip_g','skip_b','skip_y'),-6,3.6,3.4);s.bl([(7,4,5,5,'hip','#50565e')],'放竹扫把的小屋',k='shed');s.pt('pine',-9,6,0,.9);s.pt('gtruck',-1,-4.4);s.poi('bin','白鹤城垃圾站','路窄，先用手推车收，再装上大车。',-2,4,1)
s=_town('雾泉乡',('温泉坡',.85),22,16,'yard',R=460,sm=.36,evict=3)
if s.ok: s.bl([(0,4,16,6,'hip','#6f665c')],'木棚','雾泉乡垃圾站',1,'shed');_row(s,('skip_r','skip_b','skip_g'),-4,0,3.6);s.pt('barrel',8,-1);s.poi('bin','雾泉乡垃圾站','旅馆换下来的旧毛巾洗干净，剪成抹布送人。',0,4,1)
s=_town('雪笠村',('水车弄',.3),20,15,'yard',R=420,sm=.36,evict=2)
if s.ok: s.bl([(0,3,13,6,'thatch','#94804f')],'草顶的小棚','雪笠村垃圾站',1,'shed');_row(s,('skip_b','skip_g'),-3,-1,4);s.pt('compost',7.6,2,1.57);s.poi('bin','雪笠村垃圾站','稻草和菜叶自己堆肥，装车的只有两箱。',0,3,1)
s=_town('鹿鸣原',('三条街',.8),22,16,'court',R=460,evict=3)
if s.ok: s.edge('fence',gates=((0,'S',8),));_row(s,('skip_r','skip_b','skip_g'),-5,3.6,3.6);s.pt('deer',-13,-6,1);s.pt('board',9,-2);s.poi('bin','鹿鸣原垃圾站','门一定要关好，鹿会来翻纸箱。',0,3.6,1)
s=_town('千层湾',('舟屋街',.75),20,15,'deck',R=460,sm=.36,evict=2)
if s.ok: s.ln('fence',[(-8,-2),(-8,6),(8,6),(8,-2)]);_row(s,('skip_b','skip_g','skip_r'),-4,3,3.6);s.pt('net',6,0);s.poi('bin','千层湾垃圾站','海漂来的瓶子另外放一箱，学校拿去做风铃。',0,3,1)
s=_town('樱花小镇',('庭院街',.25),26,18,'court',R=460,evict=4)
if s.ok: s.bl([(-3,5,15,6,'hip','#6f5a62')],'分类棚','樱花小镇垃圾站',1,'shed');_row(s,('skip_r','skip_b','skip_g','skip_y'),-8,1,3.4);s.bl([(8,5,5,6,'gable','#7b6a6e')],'花瓣染纸的小作坊',k='shed');s.pt('sakura',11,-6,0,.9);s.pt('gtruck',-2,-5);s.poi('bin','樱花小镇垃圾站','四月的花瓣一袋一袋收起来，染成信纸。',-3,5,1)
s=_town('长桥镇',('渡口路',.6),24,16,'asphalt',R=460,evict=2)
if s.ok: _row(s,('compact','skip_b','skip_r','skip_g'),-7,3,3.6);s.edge('fence',gates=((0,'S',14),));s.pt('gtruck',0,-4.4);s.poi('bin','长桥镇垃圾站','火车和渡轮带来的垃圾都在这里分类。',0,3,1)
# ---- the tropics
s=_town('热带岛屿',('椰风路',.8),34,24,'sandlot',R=520,evict=4)
if s.ok: s.bl([(-6,6,16,7,'thatch','#c9a86a')],'棕榈叶顶的分类棚','椰风垃圾站',1,'shed');_row(s,('skip_r','skip_b','skip_y'),-12,1.6,3.6);_row(s,('compost','compost','compost'),7,6.6,4,1.57);s.ps('husk',[(6,0),(9,.6),(12,0)]);s.pt('gtruck',-5,-6);s.tag(('椰子壳和落叶堆肥',11,3));s.poi('bin','椰风垃圾站','椰子壳磨碎铺路，剩下的压成方块，每星期一坐货船去初晴的总收集站。',-6,6,1)
for _n,_t in(('椰影岛','每天傍晚有一条平底船来收，第二天早上送到椰风垃圾站。'),('贝壳岛','岛很小，用手推车收一圈只要二十分钟，再坐船送走。')):
    s=_pl(_n,(60 if _n=='椰影岛' else -70,20),16,12,'sandlot',R=360,sm=.36)
    if s.ok: (s.bl([(-3,2,8,5,'thatch','#d9b56e')],'棚子',k='shed'),_row(s,('skip_b','skip_g'),3,2,3)) if _n=='椰影岛' else (_row(s,('skip_g','skip_b'),-3,2,3.4),s.pt('cart',4.4,1,1.57),s.pt('shells',-6,-3));_wreg(_n,s);s.poi('bin',_n+'垃圾站',_t,0,2,1)
# ---- the villages: a small shelter by the road, never the same one twice
_VS=[lambda s,c:(s.ln('fence',[(-6,-1),(-6,5),(6,5),(6,-1)]),_row(s,c,-3.4,2.4,3)),
 lambda s,c:(s.bl([(0,2.6,11,4.4,'gable','#7a5b42')],'放垃圾箱的木棚',k='shed'),_row(s,c,-3,-1,3),s.pt('bench',7,1,1.57)),
 lambda s,c:(s.ln('lowwall',[(-7,4.4),(3,4.4),(3,0)]),_row(s,c,-5,1.8,3),s.pt('compost',6,2.6,1.57),s.pt('barrow',5.6,-2,.6)),
 lambda s,c:(_row(s,c,2,2.6,-3),s.pt('round',6.4,3,0,1.2),s.pt('board',-6.6,2,1.57),[s.pt('hedge',-7+i*2.4,5.2,0,.7) for i in range(6)]),
 lambda s,c:(s.bl([(-4,2.8,5,4,'hip','#6d7f86')],'锁着扫把和铲子的小屋',k='shed'),_row(s,c,.6,2.6,2.9),s.pt('bin',-6,-1)),
 lambda s,c:(s.ln('fence',[(-7,5),(7,5)]),_row(s,c,-5.4,2.6,3),s.pt('crate',5,3),s.pt('crate',6.2,2.4,.3),s.pt('barrel',5.4,.6))]
_VD={'des':lambda s,c:(s.ln('mudwall',[(-6.4,-1),(-6.4,5),(6.4,5),(6.4,-1)]),_row(s,c,-3.4,2.4,3),s.pt('pot',5,-2)),'snow':lambda s,c:(s.bl([(0,2.6,12,5,'gable','#5b6f7d')],'挡雪的棚子',k='shed'),_row(s,c,-3,-1.4,3),s.pt('snowheap',8,2))}
_VT={'风草村':'碎羊毛另外装一袋，有人拿去塞枕头。','海门村':'等桥上没有火车的时候，车子才好倒进来。','青榄村':'榨完油的果渣晒干，冬天当柴烧。','长滩村':'破渔网不丢这里，拿去补网公会。','鹭湾村':'箱盖有扣，水鸟打不开。','南灯村':'山路窄，收垃圾的车是全岛最小的一辆。','风渡村':'第一班渡轮以前收完。','枫脚村':'柿子皮晒干，做腌菜用。','麦笛村':'麦秆不丢，留着做笛子和扎草人。','杉下村':'木屑装袋，分给养鸡的人家。','竹里村':'篮子坏了可以拿来换新的，补一点钱。','东角村':'梅核洗干净，缝进枕头里。','潮见村':'海带根和贝壳堆在一边，压碎了撒菜地。','染井村':'染剩的水先过一遍炭，再放进沟里。','麦丘':'麦秆不丢，留着铺牛棚。','半山驿':'马粪另外收，菜园的人会来拿。','渡口村':'第一班渡船开之前，车子一定会到。','东岔口':'三条路的司机都会在这里丢掉车上的垃圾。','风沙驿':'箱盖上压着石头，风沙大的时候才不会掀开。','南麦村':'谷壳堆在旁边，冬天拿去盖菜地。','盐田村':'箱子刷了三层漆，盐风还是让它生锈。','西湾村':'贝壳另外放，磨碎了铺小路。','石滩':'这里的垃圾最少，两天才装满一箱。','北角渔港':'鱼骨晒干磨粉，剩下的才装车。','雾松哨':'精灵森林每个月有一车东西送到这里，换回盐和铁钉。','极光湾':'冬天车子进不来，用雪橇拖到雪口驿。','茶坡':'茶渣堆成肥，回到茶树下面。','桥头村':'磨坊的麸皮有人拿去喂猪，不会进垃圾箱。','红岩村':'矿上的废石不收，要自己填回坑里。','东望港':'港口的大箱子每天收两次。','盐湾':'旧麻袋洗干净还能再装一次盐。','松林牧场':'牛粪堆在另一头，风向要算好。','湖尾村':'箱子绑在木桩上，涨水才不会漂走。','雪口驿':'换下来的旧链条另外收，送去打铁铺。','南角':'灯塔的旧灯油桶，要另外登记。','落羽村':'烂苹果有一只专门的桶，拿去做醋。','苔径口':'蘑菇渣堆肥，隔天就会长出新的蘑菇。'}
_i=0
for n,_,_,kd,pal in HAM:
    if n not in _VT: continue
    s=_pl(n,(_wr.choice((-1,1))*_wr.uniform(70,120),_wr.uniform(-20,20)),18,15,'yard' if pal not in('des','snow') else {'des':'court_d','snow':'snowlot'}[pal],R=330,sm=.36,cls=('hw','rural','lane','street'))
    if not s.ok: continue
    c=_wr.sample(ALL4,3) if kd!='harbour' else ['skip_r','skip_b','skip_g'];(_VD.get(pal) or _VS[_i%len(_VS)])(s,c);_i+=1;s.pt('gtruck',0,-4.4) if n in('东望港','东岔口','麦丘') else None;_wreg(n,s);s.poi('bin',n+'垃圾站',_VT[n],0,2,1)
# ---- the main station: the most out-of-the-way stretch of country road on the main island
_far=[(p_.x,p_.y,650) for p_ in PL.values()]+[(*q,520) for q in hc.values()]+[(8955,7080,1100)];_cand=[]
for r in roads:
    if r['c'] not in('hw','rural') or r['l'].length<300: continue
    for t in np.arange(120,r['l'].length-120,60):
        q=r['l'].interpolate(t);x,y=q.x,q.y
        if slp(x,y)>.12: continue
        j,i=min(H.shape[0]-1,int(y/6)),min(H.shape[1]-1,int(x/6))
        if Z['des'][j,i]>.12 or Z['elf'][j,i]>.12: continue
        m=min(math.dist((x,y),f[:2])-f[2] for f in _far);w_=WP.context.distance(q) if hasattr(WP,'context') else 999
        if m<(250 if x<19000 else 60) or w_<(170 if x<19000 else 90): continue
        _cand.append((math.dist((x,y),(9400,7400))*.25-min(m,700)+slp(x,y)*2500,x,y,r))
MAINW=MAINJ=None               # 初晴: the old quarry north of the oasis. Dry ground, no river below it, nobody within half a kilometre, and the wind from the southwest blows towards the bare ridge
for Rq_,sm_ in((260,.2),(700,.24),(1100,.3)):
    s=_pl('沙漠绿洲',(13850-PL['沙漠绿洲'].x,6640-PL['沙漠绿洲'].y),330,214,None,R=Rq_,sm=sm_,cls=('hw','rural'),gap=34)
    if s.ok: MAINW=s;break
for _,x,y,r in sorted((c for c in _cand if c[1]>20800),key=lambda c:-min(math.dist(c[1:3],f[:2])-f[2] for f in _far)+slp(*c[1:3])*2500)[:400]:
    s=_pl('枫林城',(x-PL['枫林城'].x,y-PL['枫林城'].y),118,96,None,R=110,sm=.24,cls=('hw','rural'),gap=22)
    if s.ok: MAINJ=s;break
if MAINW:
    s=MAINW;_wreg('总收集站',s);U=lambda g:g;_q9=rng_(3131)
    s.ar('dumpyard',blob([(-160,-96),(40,-100),(158,-92),(163,20),(150,98),(20,104),(-150,100),(-164,0)],4),a=s.a,pri=.85);s.way([(0,-141),(0,-104)],6.5,'rural',0)
    s.way([(0,-104),(-4,-84),(-10,-58),(-52,-40),(-60,-6),(-30,10),(6,4),(20,-20),(8,-50),(-10,-58)],6,'path');s.way([(6,4),(40,22),(78,30),(116,18)],5.4,'path');s.way([(-60,-6),(-96,10),(-112,44)],5,'path')
    # the pit: filled in layers, the finished part already under soil
    s.ar('capped',blob([(28,48),(92,40),(152,52),(150,92),(90,98),(30,96)],4),a=s.a,pri=1.0);s.ar('quarry',blob([(36,-44),(96,-62),(154,-48),(158,14),(120,40),(56,38),(30,2)],4),a=s.a,pri=1.0);s.ar('dumpfill',blob([(48,-30),(98,-50),(142,-36),(146,6),(112,28),(62,26),(44,0)],4),a=s.a,pri=1.1)
    for k_ in range(120):
        t=_q9.uniform(0,6.283);r_=math.sqrt(_q9.random());s.pt('trash'+_q9.choice('123'),95+44*r_*math.cos(t),-10+32*r_*math.sin(t),_q9.uniform(0,6),_q9.uniform(.8,1.7))
    for a_,b_,n_,sp_ in((-42,-14,26,13),(-14,-22,16,9),(20,30,14,9)): [s.pt('trash'+_q9.choice('123'),a_+_q9.gauss(0,sp_*.55),b_+_q9.gauss(0,sp_*.45),_q9.uniform(0,6),_q9.uniform(.8,1.5)) for _ in range(n_)]       # what came in this morning
    s.pt('dozer',88,-6,.5);s.pt('dozer',118,-24,2.4);s.pt('digger',-26,-8,.8);s.pt('digger',62,24,-.6);s.pt('roller',74,4,.2);s.pt('gtruck',46,20,.4);s.pt('gtruck',-52,-28,2.3);s.pt('gtruck',102,30,1.2)
    [s.pt('ruts',a_,b_,r_,z_) for a_,b_,r_,z_ in((60,14,.5,1),(82,-14,2.2,1.1),(104,4,.9,1.2),(120,-30,2.6,1),(-34,2,.3,1.1),(-58,-24,1.4,1),(-20,-34,2.5,.9),(-88,8,.4,1),(36,26,.3,1))]
    [s.pt('stain',_q9.uniform(-120,40),_q9.uniform(-86,44),_q9.uniform(0,6),_q9.uniform(.7,1.8)) for _ in range(34)];[s.pt('crow',95+_q9.gauss(0,26),-10+_q9.gauss(0,20),_q9.uniform(0,6),_q9.uniform(.9,1.3)) for _ in range(34)];[s.pt('crow',-36+_q9.gauss(0,14),-16+_q9.gauss(0,10),_q9.uniform(0,6)) for _ in range(9)]
    # sheds: rusty, open at one end
    s.bl([(-104,-28,62,26,'gable','#8b6f58'),(-104,-10,40,10,'flat','#7d7468')],'分拣棚。传送带两边站着人，纸、玻璃、铁和布一样一样挑出来，旁边的压实机整天在响','垃圾总收集站',2,'factory');s.pt('compact',-66,-34,0,1.3);s.pt('compact',-66,-24,0,1.3)
    [[s.pt(k,-138+i*3.4,-4+j*4.2,0) for i in range(6)] for j,k in enumerate(('bale_b','bale_r','bale_g','bale_y'))];[s.pt('scrap',-128+i*9+_q9.uniform(-1,1),24+(i%2)*6,_q9.uniform(0,6),_q9.uniform(1,1.5)) for i in range(4)];[s.pt('tyres',-88+i*4.4,30+(i%2)*4,_q9.uniform(0,3),1.1) for i in range(5)];[s.pt('fridge',-140+i*2.2,16,0) for i in range(8)]
    # the furnace for what is left, with soot round its foot
    s.bl([(-116,68,30,20,'gable','#6f5a4e'),(-98,66,9,12,'flat','#9a8f82')],'焚烧炉。只有修不好、也分不开的才进去，炉子三天才点一次火',None,2,'factory');s.pt('chimney',-133,62,0,2);s.pt('smoke',-132,59,-.7,2.2);[s.pt('stain',-124+_q9.gauss(0,9),56+_q9.gauss(0,7),_q9.uniform(0,6),1.6) for _ in range(8)]
    [[s.pt('compost',-70+i*5.2,58+j*9,0) for i in range(8)] for j in range(4)]
    # what drips out is caught in a ditch and cleaned in three ponds before it may leave
    s.ln('leachditch',[(30,34),(18,44),(8,52),(2,62)]) if hasattr(s,'ln') else lines.append(dict(k='leachditch',l=LineString(smooth([s(*q) for q in((44,30),(26,40),(12,50),(2,60))],5))));s.ar('leachpond',ell(0,0,11,8,20,.1,.12,5).__class__(affinity.translate(ell(0,0,11,8,20,.1,.12,5),-6,68)),pri=4.05);s.ar('leachpond2',affinity.translate(ell(0,0,10,7.5,20,.1,.12,8),-8,86),pri=4.05);s.pt('aerator',-6,68);s.pt('aerator',-9,86)
    s.bl([(-26,-86,12,9,'gable','#c98d5a')],'过磅的小屋，每一车都要记重量',k='shed');s.box('asphalt',-12,-84,6,16);s.bl([(-52,-84,22,12,'hip','#a9583f')],'办公室和司机休息室。早上四点亮灯，门口有一排洗靴子的水龙头',k='house');s.pt('taps',-40,-76);s.bl([(38,-86,34,14,'gable','#b98a4f')],'旧物仓库，还能用的东西擦干净，星期六让人来挑',None,1,'ware')
    s.box('asphalt',-112,-76,50,26);[s.pt('gtruck',-130+i*6.6,-75,1.57) for i in range(6)]
    lines.append(dict(k='windnet',l=LineString([s(*q) for q in((22,-68),(60,-78),(120,-80),(160,-66),(163,20),(156,60))])));s.edge('fence',gates=((0,'S',14),))
    RES.append(s.g.buffer(16));OCC.add(s.g.buffer(16))
    s.tag(('过磅',-14,-92),('今天早上的垃圾',-36,-2),('分拣棚',-104,-28),('填埋坑',96,-10),('盖好土的旧坑',90,72),('焚烧炉',-112,68),('堆肥',-50,72),('污水处理池',-4,96),('防风网',140,-88),('旧物仓库',38,-98),('垃圾车停车场',-112,-90),('废铁',-116,38)) if hasattr(s,'tag') else None
    s.poi('bin','垃圾总收集站','旧采石坑改的，在绿洲北边的荒地上，方圆半公里没有人住。初晴的垃圾每天早上送到这里：能用的挑出来，能分的分，最后剩下的才烧掉或者埋进坑里。风大的时候，网外面也会挂着几个袋子。',-104,-28,0)
if MAINJ:                                    # 眠风 sorts its own: an L-shaped hall round a yard, terraces of compost up the slope
    s=MAINJ;_wreg('眠风分拣场',s);s.ar('yard',blob([(-54,-42),(50,-44),(56,10),(40,44),(-30,46),(-56,20)]),a=s.a,pri=.9);s.way([(0,-70),(0,-46)],5.4,'rural',0);s.way([(0,-46),(0,-20),(-30,-8),(-38,10),(-20,18),(14,16),(22,-6),(0,-20)],5,'path')
    s.bl([(-8,32,56,15,'hip','#6f6a62'),(-36,16,15,30,'hip','#6f6a62')],'分拣大棚，三面透风，屋顶收雨水洗箱子','眠风分拣场',2,'factory');s.bl([(-14,-38,16,8,'hip','#7a5b52')],'过磅和办公室',k='house');s.bl([(36,-28,18,14,'gable','#8a6f55')],'修理房，坏掉的伞、椅子和收音机在这里等人来修',None,1,'ware')
    [[s.pt('compost',30+i*5,14+j*8.5,0) for i in range(4)] for j in range(3)];_row(s,('bale_b','bale_g','bale_y','bale_r'),-14,20,3.8);_row(s,('skip_g','skip_b','skip_y','skip_r'),-46,-20,4.4);[s.pt('gtruck',-44+i*6.4,-32,1.57) for i in range(3)];s.pt('gtruck',4,2,.6);s.ar('reedbed',affinity.translate(ell(0,0,11,7,20,.1,.12,8),20,-36))
    [s.pt('bamboo_t' if i%3 else 'pine',-54+i*4.2+_wr.uniform(-1,1),52+_wr.uniform(-2,4),0,_wr.uniform(.9,1.4)) for i in range(26)];s.edge('fence',gates=((0,'S',9),));RES.append(s.g.buffer(12));OCC.add(s.g.buffer(12));s.tag(('分拣大棚',-8,32),('落叶堆肥',38,32),('修理房',36,-28),('过磅',-14,-44));_q9=rng_(3132);[s.pt('trash'+_q9.choice('123'),-16+_q9.gauss(0,6),4+_q9.gauss(0,4),_q9.uniform(0,6),_q9.uniform(.7,1.3)) for _ in range(18)];[s.pt('stain',_q9.uniform(-44,44),_q9.uniform(-34,16),_q9.uniform(0,6),_q9.uniform(.6,1.4)) for _ in range(16)];[s.pt('crow',-16+_q9.gauss(0,12),4+_q9.gauss(0,8),_q9.uniform(0,6)) for _ in range(8)];s.pt('digger',-2,8,.4);s.pt('ruts',6,-14,.4,.9);s.pt('ruts',-26,-14,2,.8);s.pt('scrap',48,-14,.4,1.1)
    s.poi('bin','眠风分拣场','眠风的垃圾不过海，都在这里分。能修的先修，修好的摆在门口，谁需要谁拿走。',-8,32,0)
else: print('NO 分拣场')
print('rubbish stations',len(WST),'main at',MAINW and (round(MAINW.x),round(MAINW.y)))
