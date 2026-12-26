# drinking water comes in above the town, dirty water leaves below it (exec'd in civic.py)
WATS=[];SEWER=[]
def _r(s,L=WATS,**k): L.append(dict(名=s.name,x=round(s.x),y=round(s.y),**k)) if s.ok else 0
def intake(s,x,y):                                       # a pipe from the river to the works, mostly under the ground
    l=min(RIVL,key=lambda r:r[0].distance(Point(s.x,s.y)))[0];q=l.interpolate(l.project(Point(s.x,s.y)));e=s(x,y);d=math.dist((q.x,q.y),e)
    if s.ok and d<420: lines.append(dict(k='upipe',l=LineString([(q.x,q.y),e])));p=LineString([(q.x,q.y),e]).interpolate(min(14,d/4));pts.append(('pumpwell',p.x,p.y,math.atan2(e[1]-q.y,e[0]-q.x),1));return round(d)
# ---- 小叶镇: the river water is settled, run through sand and kept in the dark
x,y=up('',8000,7420,1500);s=Site(x,y,96,64,R=1100,name='小叶镇净水厂',near=None,maxroad=520,kind='lawn',rise=5,ok=_out(60))
for u in(-32,-8): s.disc('clar',u,14,10.5);s.pt('clararm',u,14,.5+u*.1,10.5)
[s.ar('filterbed',-40+i*11.4,-14,10,15) for i in range(6)];s.b(30,14,26,22,'grassroof','#8fb56c','半埋在土里的清水池，上面种草，水才不会热','清水池');s.b(33,-16,18,12,'hip','#7fa0a8','三台水泵轮流转，声音像有人在打呼噜','泵房',h=2);s.pt('blooms' if 0 else 'flowerbed',22,-26);s.fence(k='fence');n=intake(s,-46,20);s.cap('沉淀池',-20,28);s.cap('沙滤池',-12,-26);s.cap('清水池',30,28)
s.poi('drop','小叶镇净水厂','河水先在圆池里睡一觉，泥就沉下去了，再走过一米厚的沙。值班的人每天早上第一个喝。',-6,4,2);_r(s,供=['小叶镇','麦丘村'],水从='小叶河，镇子上游',怎么净='沉淀、沙滤、加一点点消毒',存='清水池 600 吨，加镇上的水塔',管离河=n)
# ---- 雪山村庄: a stone pond that catches the melting snow
s=Site(11560,2820,60,46,R=900,name='雪山融雪池',near=None,maxroad=420,way='path',ww=3,rise=9,ok=lambda X,Y_:hz(X,Y_)>hz(11464,3165)+4)
s.shape('water',[(-22,-8),(-6,-18),(14,-15),(24,-2),(16,14),(-4,17),(-20,10)]);s.line('stonewall',[(24,-4),(17,15),(-4,18.5)],1);s.b(-22,18,8,6,'gable','#8a6a48','木屋里有三只大水缸，一缸比一缸清','滤水小屋',k='cabin');s.pt('ladder' if 0 else 'board',-14,20)
s.poi('drop','雪山融雪池','春天的雪水存在这里，用到秋天。池底很冷，所以鱼都长得慢。',0,0);_r(s,供=['雪山村庄','铜栗车站'],水从='融雪',怎么净='三只装沙和木炭的水缸',存='石头池 1800 吨，冬天池面结冰，水从冰底下流')
# ---- 森林小镇: slow sand and a wooden tower
x,y=up('',3409,7707,700);s=Site(x,y,54,40,R=900,name='森林小镇滤水园',near=None,maxroad=420,way='path',ww=3.2,rise=6,ok=_out(-150))
[s.disc('filterbed',u,v,r) for u,v,r in((-14,-4,8),(4,-8,6.5),(2,9,7))];s.b(18,4,7,7,'round','#8a6a48','一整圈木板箍起来的水塔，会漏一点点水，底下长满青苔','木水塔',k='tower',h=4);s.pt('fern',20,10,0,1.4);s.pt('mushroom',14,9);s.way([(-24,-16),(-4,1),(12,2)],w=2.4) if 0 else 0;intake(s,-20,4)
s.poi('drop','森林小镇滤水园','水从很慢很慢的沙里走过，一天只走三米。',0,0);_r(s,供=['森林小镇','半山驿'],水从='山溪',怎么净='慢沙滤',存='木水塔 90 吨')
# ---- 海边小镇: wells by the sea are salty, so the rain is kept on the hill
s=Site(6750,10700,110,80,R=1300,name='海边小镇山塘',near=None,maxroad=520,way='lane',ww=4,rise=12,ok=lambda X,Y_:hz(X,Y_)>26 and _out(0)(X,Y_))
s.shape('water',[(-46,-14),(-20,-30),(16,-28),(44,-10),(40,18),(8,30),(-28,24)]);s.line('damcrest' if 0 else 'stonewall',[(38,20),(8,32.5),(-28,26.5)],1);s.b(-6,37,14,5.4,'flat','#7fa0a8','闸门一开，水自己走下山，不用泵','闸房和滤水间');s.pt('boat',-10,-6,.7,.7);s.poi('drop','海边小镇山塘','海边打的井都是咸的，所以雨水要存在山上。放学的小孩数过，塘里有十一只乌龟。',0,0);_r(s,供=['海边小镇','南角'],水从='雨水和山沟',怎么净='沙滤',存='山塘 9000 吨')
# ---- 旧城: brick vaults under a hill
s=Site(9760,10560,58,44,R=1100,name='旧城地下水宫',near=None,maxroad=420,way='lane',ww=4,rise=8,ok=_out(-60))
s.ar('lawn',0,0,54,40);[s.b(-18+i*9,-9+j*9,6.4,6.4,'dome','#a8b98a','地底下水池的圆顶，像一排长草的馒头' if i==0==j else None,'地下水宫' if i==0==j else None,k='ware') for i in range(4) for j in range(3)];s.b(22,0,8,12,'hip','#a86a55','进去要穿雨靴，说话会有七次回音','入口');s.pt('fountain',0,17,0,.6)
s.poi('drop','旧城地下水宫','两百根砖柱立在水里，水面平得像镜子。从前全城的人都不敢下去，现在每年开放一天，大家坐小船在里面听音乐。',-6,0,2);_r(s,供=['欧洲旧城区','渡口村'],水从='北边山坡的泉水，走石头水槽下来',怎么净='沉淀和沙滤',存='砖拱水池 4000 吨')
# ---- 沙漠绿洲: a tunnel that brings water from the hill without letting the sun see it
g_=[(13750+i*0,7330-i*0) for i in(0,)];s=Site(13760,7560,44,34,R=900,name='绿洲地下水渠',near=None,maxroad=500,way='path',ww=3,rise=6,ok=_out(-40))
s.b(0,4,16,16,'dome','#dcc093','墙有一米厚，里面比外面凉十五度','地下水窖',k='adobe',h=2);s.b(12,4,6,8,'flat','#cbab77','楼梯通到水边，一共四十四级','取水口',k='adobe')
if s.ok:
    a=math.atan2(5900-s.y,13500-s.x) if 0 else -1.9;P=[];x_,y_=s.x,s.y
    for i in range(16):
        x_+=math.cos(a+.12*math.sin(i*.9))*36;y_+=math.sin(a+.12*math.sin(i*.9))*36;p=Point(x_,y_)
        if not _LPB.contains(p) or _WD.hit(p.buffer(4)): continue
        P.append((x_,y_));pts.append(('qanat',x_,y_,0,1))
    if len(P)>2: lines.append(dict(k='upipe',l=LineString([(s.x,s.y)]+P)))
s.poi('drop','绿洲地下水渠','从山脚一路挖过来的暗渠，每隔三十多米留一个圆圆的井口，给修渠的人透气。水在地下走，太阳喝不到。',0,4,2);_r(s,供=['沙漠绿洲'],水从='北边山脚的地下水',怎么净='走过两公里的沙，自己就清了',存='水窖 500 吨')
# ---- 热带岛屿: a roof as large as a field that only catches rain
s=Site(6900,14900,56,44,R=900,name='椰风雨水场',near=None,maxroad=420,way='path',ww=3,rise=9)
[s.b(-12+i*0,-10+j*10,30,8.6,'flat',('#cfd8d4','#c3cfcc')[j%2],'斜斜的大屋顶，只为了接雨' if j==0 else None,'接雨棚' if j==0 else None) for j in range(3)];[s.b(14,-12+i*8.4,7,7,'round','#7fa8a0','大水缸，满了会自己唱歌' if i==0 else None,None,k='silo',h=2) for i in range(4)];s.pt('palm',22,10,0,.9);s.pt('barrel',21,-6);s.poi('drop','椰风雨水场','岛上没有河。雨季的四个月，要接满一整年的水。',-6,0);_r(s,供=['热带岛屿','椰影岛'],水从='雨水',怎么净='布滤、煮开',存='四只大水缸，共 480 吨')
# ---- 红岩峡谷: the only place that makes fresh water out of the sea, with the sun
s=Site(16500,5550,64,44,R=1100,name='东望港晒水场',near=None,maxroad=420,way='lane',ww=4,rise=6,ok=lambda X,Y_:hz(X,Y_)<40)
[s.ar('glasspan',-20+i*10.6,4,9,24) for i in range(5)];s.b(-14,-15,16,7,'flat','#a8543f','海水从左边进去，盐留下，淡水从右边滴出来','晒水房');s.b(16,-14,7,7,'round','#c9d6d8','淡水桶',None,k='silo',h=2);s.fence();s.poi('drop','东望港晒水场','玻璃底下的海水被太阳晒成水汽，再一滴一滴流进沟里。一天只有三十吨，所以港口的人洗碗特别省。',0,0);_r(s,供=['东望港','红岩村'],水从='海水',怎么净='太阳晒，收水汽',存='水桶 120 吨')
# ================================================================ 眠风
x,y=up('',24687,6153,350);s=Site(x,y,60,46,R=900,name='枫川滤水院',near=None,maxroad=500,way='lane',ww=4,rise=7,ok=lambda X,Y_:_out(-90)(X,Y_) and Y_<6500)
s.ar('gravelc',0,0,58,44);[s.shape('water',[(u-7,v-3),(u,v-5),(u+7,v-2),(u+6,v+4),(u-3,v+5)]) for u,v in((-18,-6),(-3,0),(12,6))];s.b(-14,14,20,9,'hip','#565b60','水从第一池流到第三池，石头缝里种着菖蒲','滤水院',k='temple');s.b(21,-12,8,8,'hip','#5f646a','试水的亭子，墙上挂着一百年的水味记录','试水亭',k='temple');s.pt('redmaple',2,-14,0,1);s.pt('toro',-6,8);s.pt('toro',20,-3);s.line('whitewall',[(-29,-22),(29,-22),(29,22),(-29,22),(-29,-22)]) if 0 else s.fence(k='whitewall');intake(s,-26,0)
s.poi('drop','枫川滤水院','三个池子，一池比一池低，一池比一池清。做豆腐的人只要最后一池的水。',0,0,2);_r(s,供=['枫林城','枫脚村'],水从='枫川上游',怎么净='三级石池、菖蒲和细沙',存='院子底下的石槽 700 吨')
s=Site(24500,10350,120,84,R=1500,name='星川净水厂',near=None,maxroad=600,kind='yard',rise=6,ok=_out(-60))
for j in range(2): s.b(-22,20-j*26,66,22,'flat','#c3ccd0','水池都加了盖，盖子上铺满太阳能板' if j==0 else None,'滤水大池' if j==0 else None,h=1);[s.pt('solar',-50+i*7,20-j*26+q*6-6,0,1) for i in range(9) for q in range(3)]
s.b(34,20,30,22,'flat','#93a4ae','整面玻璃，看得见里面蓝色的水','深层滤水楼',h=3);[s.b(26+i*17,-10,13,13,'round','#c9d6d8','清水塔' if i==0 else None,None,k='silo',h=5) for i in range(2)];s.b(32,-31,22,10,'flat','#e9dfcb','学生来参观的第一站，可以喝三杯不同的水，猜哪一杯是雨','试水室');s.fence();[s.pt('bay',-50+i*2.7,-34) for i in range(8)];s.pt('car',-47,-34,1.57);s.pt('van',-40,-34,1.57);s.cap('滤水大池',-22,34)
s.poi('drop','星川净水厂','眠风最大的一座。山上的河水走管子过来，雨天再加上屋顶收的雨。',-10,0,2);_r(s,供=['星川','灯河港','鹿鸣原南边'],水从='西边山里的河，管子 3 公里',怎么净='沉淀、沙滤、炭滤',存='两座清水塔，共 5000 吨')
s=Site(23650,13450,46,36,R=1100,name='灯河港配水塔',near=None,maxroad=300,way='lane',ww=4,kind='court',rise=6,ok=_out(-150))
s.b(0,3,11,11,'round','#b5533f','红白两色的水塔，进港的船拿它当记号','配水塔',k='tower',h=7);s.b(-14,6,10,8,'gable','#7fa0a8','加压的水泵','泵房');s.pt('bench',10,-10);s.poi('drop','灯河港配水塔','水从星川走地下管过来，先爬到塔上，再自己流下去。停电两天也还有水。',0,3);_r(s,供=['灯河港'],水从='星川净水厂',怎么净='送来时已经净好',存='水塔 800 吨')
s=Site(25500,11780,54,44,R=900,name='白鹤城城上水池',near=None,maxroad=420,way='lane',ww=4,rise=9,ok=lambda X,Y_:math.dist((X,Y_),(25756,11926))<760 and hz(X,Y_)>18)
s.ar('step',0,0,44,32);s.ar('water',-4,0,30,22);s.b(17,0,7,18,'hip','#5a6470','从前守城时用的井房','井房',k='temple');s.pt('egret',-10,4);s.pt('egret',0,-4);s.poi('drop','白鹤城城上水池','从前围城用的水，够全城喝一百天。现在白鹤把它当自己的。',0,0);_r(s,供=['白鹤城','杉下村'],水从='山泉和雨水',怎么净='沙滤，出水口在鹤到不了的那一头',存='石砌方池 1300 吨')
s=Site(22960,6700,40,32,R=900,name='雾泉冷泉亭',near=None,maxroad=520,way='path',ww=3,rise=11,ok=_out(-80))
s.shape('water',[(-12,-4),(-2,-9),(9,-5),(10,5),(0,9),(-10,5)]);s.b(12,10,8,8,'cone','#6f5a62','亭子盖住泉眼，免得落叶','冷泉亭',k='temple');s.pt('rocks',-14,8);s.pt('barrel',4,12);s.poi('drop','雾泉冷泉亭','温泉不能喝。能喝的水只有这一眼冷泉，挑水的人会顺手把西瓜放进去冰。',0,0);_r(s,供=['雾泉乡','雪笠村'],水从='冷泉',怎么净='本来就干净，只挡落叶',存='小水池 150 吨')
s=Site(26760,9050,70,54,R=1100,name='鹿鸣原风车井',near=None,maxroad=520,way='path',ww=3,rise=6,ok=_out(-120))
[s.pt('windpump',u,v,.3*i,1) for i,(u,v) in enumerate(((-24,-12),(-8,12),(14,-14),(26,10)))];s.shape('water',[(-10,-6),(2,-10),(10,-2),(4,6),(-8,4)]);s.b(-26,12,9,9,'round','#c9a06a','木水桶，鹿的水槽从这里接过去','水桶',k='silo',h=2);[s.pt('trough',-6+i*5,20) for i in range(3)];[s.pt('deer',-8+i*6,24,i) for i in range(3)];s.poi('drop','鹿鸣原风车井','四座小风车把地下水抽上来。第一槽是鹿的，第二槽才是人的。',0,0);_r(s,供=['鹿鸣原','麦笛村'],水从='深井',怎么净='沙桶',存='木水桶 110 吨')
s=Site(22900,14350,64,42,R=900,name='千层湾顶塘',near=None,maxroad=520,way='path',ww=3,rise=11,ok=lambda X,Y_:hz(X,Y_)>max(30,hz(23014,14560)+8))
s.shape('water',[(-26,-4),(-12,-14),(10,-13),(27,-3),(18,10),(-8,14),(-24,8)]);s.line('stonewall',[(25,6),(16,12),(-8,16),(-26,9)],1);s.b(24,14,7,6,'gable','#7a6a48','管水的人住在这里，谁先放水由他说了算','水门屋',k='cabin');s.poi('drop','千层湾顶塘','最高的一块水。先给人喝，再走过三百块梯田，最后才回到海里。',0,0);_r(s,供=['千层湾','竹里村','东角村'],水从='山泉和雨水',怎么净='竹炭和细沙',存='顶塘 1600 吨')
x,y=up('',21378,12700,600);s=Site(x,y,50,36,R=900,name='樱花小镇沙滤池',near=None,maxroad=420,way='path',ww=3,rise=7,ok=_out(-160))
[s.ar('filterbed',-13+i*9.4,2,8,18) for i in range(3)];s.b(18,4,8,10,'hip','#6f5a62','每年花季要多捞三次花瓣','滤水屋',k='temple');s.pt('sakura',-21,-10,0,.9);s.pt('sakura',20,-11,0,.8);s.fence(k='fence');intake(s,-22,2);s.poi('drop','樱花小镇沙滤池','花瓣总比花早一天落在池子里。捞花瓣的人从来不说这件事。',0,0);_r(s,供=['樱花小镇','染井村','潮见村'],水从='小镇的河，上游',怎么净='沙滤',存='镇上的屋顶水箱')
s=Site(21450,7760,44,32,R=700,name='长桥镇水站',near=None,maxroad=300,way='lane',ww=4,kind='court',rise=5)
[s.b(-11+i*11,5,9,9,'round','#c9d6d8','两天的存水' if i==0 else None,None,k='silo',h=3) for i in range(3)];s.b(14,-8,10,7,'flat','#7fa0a8','山里来的水管在这里分成三条：镇上、车站、过海的火车','分水房');s.poi('drop','长桥镇水站','过海的火车在这里加水。桥肚子里也有一条水管，天旱的年份，两座岛会互相借水。',0,0);_r(s,供=['长桥镇','各座小岛的避险屋'],水从='雪山流下来的河',怎么净='沙滤',存='三只钢桶，共 900 吨')
WATS+= [dict(名='集雨塔',供=['云端城市'],水从='云',怎么净='布网接云，再过一层细沙',存='两只水箱',原来就有=True),dict(名='树根泉',供=['精灵森林'],水从='大树根底下的泉',怎么净='树根和青苔',存='不存，要用才打',原来就有=True),dict(名='镇上的水塔',供=['小叶镇'],水从='小叶镇净水厂',怎么净='',存='水塔 300 吨',原来就有=True),dict(名='村里的井和泉',供=['其余小村'],水从='每村一口井或一眼泉',怎么净='沙桶，煮开',存='村口的小水塔或水缸',原来就有=True)]
# ================================================================ dirty water
x,y=up('',9360,7542,-1250);s=Site(x,y,170,104,R=1500,name='初晴污水处理中心',near=None,maxroad=700,ww=5,kind='lawn',rise=8,ok=_out(420))
if s.ok:
    s.ar('yard',-66,-20,30,56);s.b(-66,-26,20,14,'flat','#8d9aa2','先把树枝、布和小孩丢下去的鞋子捞起来','进水房',h=2);s.b(-66,-2,14,10,'gable','#a9553f','捞上来的东西和沙子在这里压干，送去总收集站','压渣房')
    [s.ar('leachpond2',-34,-28+i*15,26,11) for i in range(2)];[s.pt('aerator',-42+i*8,-28+j*15,0,1.2) for i in range(3) for j in range(2)]
    for u,v in((0,-24),(26,-24),(0,2)): s.disc('clar2',u,v,10.6);s.pt('clararm',u,v,.3+u*.2,10.6)
    s.b(27,3,15,15,'dome','#7a8f6a','污泥在里面发酵，冒出来的气拿去发电','发酵罐',h=2);s.b(43,-1,7,7,'dome','#d9c48a','存气的球',None);s.b(-40,18,16,9,'hip','#b5533f','验水的地方，窗台上养着一缸金鱼。鱼没事，水就没事','化验室',h=2)
    s.shape('reedbed',[(-20,30),(10,24),(40,22),(76,10),(80,-20),(66,-44),(54,-30),(52,0),(30,18)]);s.shape('water',[(58,-36),(70,-34),(76,-14),(70,4),(60,-6)]);[s.pt('egret',62+i*4,-20+i*7) for i in range(3)]
    s.fence(((-60,-1),),gw=5,k='fence');s.cap('曝气池',-34,-38);s.cap('沉淀池',13,-38);s.cap('芦苇湿地',62,22)
    l=min(RIVL,key=lambda r:r[0].distance(Point(s.x,s.y)))[0];q=l.interpolate(min(l.length-20,l.project(Point(s.x,s.y))+40));e=s(80,-8);lines.append(dict(k='upipe',l=LineString([e,(q.x,q.y)])))
s.poi('drop','初晴污水处理中心','小叶镇和附近村子用过的水都流到这里。最后一关是一片芦苇，水鸟肯下来喝了，才放回河里。',-30,-6,0);_r(s,SEWER,收=['小叶镇','麦丘村','渡口村','汽车厂'],怎么处理='捞渣、曝气、沉淀、芦苇湿地',放到='小叶河下游',一天处理吨=5200,旧城取水='不受影响，旧城喝的是山上的泉水')
s=Site(26400,10750,150,96,R=1700,name='眠风污水处理中心',near=None,maxroad=700,ww=5,kind='yard',rise=8,ok=_out(330))
if s.ok:
    s.b(-46,18,44,34,'grassroof','#8fae6c','整个池子都盖起来，屋顶是一片草地，闻不到味道','加盖的曝气池',h=1);s.ar('damgrass',-46,18,40,30,pri=9) if 0 else 0;[s.b(-46+u,18+v,10,8,'glass','#c4dade',None,None,'canopy') for u in(-12,12) for v in(-9,9)];[(s.disc('clar2',2+i*25,24,10.8),s.pt('clararm',2+i*25,24,.8*i,10.8)) for i in range(3)]
    s.b(-52,-24,26,14,'flat','#8d9aa2','星川、灯河港、白鹤城的三条大管子在这里合起来','进水房',h=2);[s.b(-22+i*15,-24,12,12,'dome','#7a8f6a','发酵罐' if i==0 else None,None,h=3) for i in range(2)];s.b(22,-24,22,12,'flat','#93a4ae','用沼气发电，也把余热送给隔壁的温室','沼气发电房',h=2);[s.pt('chimney',34,-30,0,.8)];s.ar('greenbed',56,-22,30,30) if 0 else [s.b(56,-32+i*9,30,7,'glass','#d6e8d9','冬天也开花的温室' if i==0 else None,'余热温室' if i==0 else None,'greenhouse') for i in range(3)];s.fence(gw=5)
s.poi('drop','眠风污水处理中心','盖得很偏，还是有人抱怨。后来在旁边盖了一间免费的温室，抱怨的人就变成来摘番茄的人。',-10,0,0);_r(s,SEWER,收=['星川','灯河港','白鹤城','鹿鸣原'],怎么处理='捞渣、曝气、沉淀、紫光灯照',放到='外海，管口离岸 900 米',一天处理吨=9800)
def reed(n,x,y,R,P,Q,hut,d,serve,to,ok=None):                 # small places: tanks underground, then ponds full of reeds, each shaped by its slope
    s=Site(x,y,Q[0],Q[1],R=R,name=n,near=None,maxroad=520,way='path',ww=3.2,rise=9,ok=ok or _out(40))
    if not s.ok: return
    for i,p in enumerate(P): s.shape('water' if i==len(P)-1 else ('leachpond2' if i==0 else 'reedbed'),p)
    s.b(*hut,'三格地下池，粪水先在里面沉三天',None);s.pt('board',hut[0]+6,hut[1]);s.pt('egret',P[-1][0][0]+3,P[-1][0][1]+2);s.poi('drop',n,d,0,0,0);_r(s,SEWER,收=serve,怎么处理='地下沉淀池和芦苇塘',放到=to)
x,y=6750,11650;reed('海边小镇芦苇塘',7050,11300,1500,[[(-34,-8),(-20,-16),(-8,-8),(-14,4),(-30,4)],[(-4,-14),(18,-18),(22,0),(6,10),(-6,2)],[(20,4),(34,-4),(38,12),(24,18)]],(84,48),(-34,14,8,6,'gable','#7a8f6a'),'水从一塘走到下一塘，要走十天。',['海边小镇','盐田村'],'南边的小溪口')
reed('旧城湾净水草泽',10900,11150,1300,[[(-44,0),(-30,-12),(-16,-4),(-22,10),(-38,12)],[(-12,-16),(10,-20),(20,-6),(8,8),(-10,4)],[(16,14),(28,2),(40,0),(44,12),(34,22),(20,23)],[(-30,18),(-8,14),(4,20),(-14,25)]],(100,60),(-40,-22,10,7,'hip','#a86a55'),'旧城的下水道是用砖砌的，人可以走进去。水走到这里才看见太阳。',['欧洲旧城区'],'旧城湾')
reed('热带红树净水塘',7150,15350,1200,[[(-22,-6),(-10,-12),(0,-4),(-8,6),(-20,4)],[(2,-10),(18,-12),(22,2),(8,10)]],(58,36),(-20,12,7,6,'thatch','#a98a5a'),'最后一塘种的是红树，根会抓住脏东西。',['热带岛屿'],'泻湖外面',ok=_out(-30))
reed('绿洲椰枣净水塘',14500,8300,1200,[[(-20,-8),(-8,-12),(2,-4),(-6,6),(-18,4)],[(4,-8),(20,-10),(24,4),(8,8)]],(60,36),(-18,13,7,6,'flat','#dcc093'),'洗过澡、洗过菜的水，净好以后全部拿去浇椰枣树，一滴也不放走。',['沙漠绿洲'],'椰枣田',ok=_out(-30))
reed('枫林城莲塘',25500,7350,1500,[[(-40,-10),(-24,-18),(-10,-8),(-18,6),(-34,6)],[(-4,-18),(16,-16),(20,2),(2,8)],[(10,10),(24,4),(40,6),(44,16),(30,23),(14,20)]],(104,56),(-38,18,10,7,'hip','#565b60'),'用过的水养莲花，莲花开的时候没有人记得这里是做什么的。',['枫林城','枫脚村'],'枫川下游')
reed('樱花小镇菖蒲塘',21000,12800,1200,[[(-26,-4),(-14,-12),(-2,-6),(-8,6),(-22,6)],[(4,-10),(20,-12),(26,0),(12,10),(2,4)]],(64,36),(-24,13,7,6,'hip','#6f5a62'),'六月的时候，来看菖蒲的人比来看樱花的还安静。',['樱花小镇','染井村'],'小镇的河，下游')
SEWER+=[dict(名='各村的三格池',收=['其余小村','雪山村庄','云端城市','雾泉乡','千层湾'],怎么处理='每几家共用一个地下三格池，每季抽一次，送去最近的处理中心；沉好的肥拿去田里',放到='不直接放进河里'),dict(名='精灵森林',收=['精灵森林'],怎么处理='落叶堆肥，不用管子',放到='树根底下')]
json.dump(dict(饮水=WATS,污水=SEWER,规则=['取水口一定在镇子上游，污水一定在下游放','雨水走路边的水沟，流进河里；脏水另外走地下管，两种水不相混','大路和街道：两边路缘每 18 米一个雨水口，盖铁格栅；乡道和公路：路两边是土沟，进屋的地方埋一段管子','旧城的水沟在石板路正中间，樱花小镇和枫林城的水沟有石盖，养得了鱼'],雨水口=dict(长=.6,宽=.4),土沟=dict(宽=.9,深=.5)),open('/tmp/h/waterworks.json','w'),ensure_ascii=False,indent=1);print('water',[(w['名'],w.get('x'),w.get('y')) for w in WATS+SEWER if 'x' in w])
