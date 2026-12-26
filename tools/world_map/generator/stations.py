# every station gets a form of its own: how people come in, which way they walk, lifts, bikes, buses, cars (exec'd in civic.py)
_PT0=len(pts);STFORM={}
_H9={b['n']:b for b in blds if b['k']=='station' and b['n']}
class St(Site):
    """the frame of a station that stands: u along the platforms, v from the main track towards the hall (negative = hall side)"""
    def __init__(s,n):
        b=_H9[n];c=b['g'].centroid;r=min((r for r in rails if r['n']),key=lambda r:r['l'].distance(c));q=r['l'].project(c);p=r['l'].interpolate(q);a,e=r['l'].interpolate(q-20),r['l'].interpolate(q+20);t=math.atan2(e.y-a.y,e.x-a.x)
        if -(c.x-p.x)*math.sin(t)+(c.y-p.y)*math.cos(t)>0: t+=math.pi
        s.ok=True;s.name=n;s.x,s.y,s.a=p.x,p.y,t;s.hall=b;s.w=s.d=0;s.v=-p.distance(c)
    def inbox(s,x,y,u0,u1,v0,v1):
        c,q=math.cos(s.a),math.sin(s.a);u=(x-s.x)*c+(y-s.y)*q;v=-(x-s.x)*q+(y-s.y)*c;return u0<u<u1 and v0<v<v1
def _wipe(s,u0,u1,v0,v1,bk=('station','canopy','footbridge'),pk=('lamp','bench','clockf','clockpole','flowerbed'),ak=('platform',)):
    blds[:]=[b for b in blds if not(b['k'] in bk and s.inbox(b['g'].centroid.x,b['g'].centroid.y,u0,u1,v0,v1))]
    pts[:]=[p for p in pts if not(p[0] in pk and s.inbox(p[1],p[2],u0,u1,v0,v1))]
    o=[a for a in areas if a['k'] in ak and s.inbox(a['g'].centroid.x,a['g'].centroid.y,u0,u1,v0,v1)];areas[:]=[a for a in areas if not any(a is q for q in o)];return o
def _tracks(s,k,u0,u1,only=None):                        # the side tracks of a station share its level
    z=rect(*s((u0+u1)/2,14),u1-u0,64,s.a)
    for r in rails:
        if r.get('sd') and r['l'].intersects(z) and r['l'].distance(Point(s.x,s.y))<60:
            g=r['l'].intersection(z);g=[u for u in getattr(g,'geoms',[g]) if u.length>5];r['br'],r['tn']=(g,[]) if k=='br' else ([],g)
# ---------------------------------------------------------------- 枫林中央站: under the ground, a department store and a sunken square above it
s=St('枫林中央站');_pf=_wipe(s,-140,140,-40,40);_tracks(s,'tn',-112,150)
for a in _pf: lines.append(dict(k='ug',l=LineString(a['g'].exterior.coords)))
m=s.b(0,13,128,46,'flat','#6d6257','地上三层是枫下百货，地下一层是大堂，地下二层是站台','枫林中央站','station',3);[s.wing(m,u,13,18,50,'hip','#565b60') for u in(-55,55)];s.wing(m,0,13,34,20,'glass','#bcd9dc');s.wing(m,0,-15,46,12,'hip','#565b60')
s.ar('plaza',0,-27,84,12);s.ar('sunk',-40,-31,26,13);s.pt('stairs',-40,-24.2,0,1.6);s.pt('stairs',-40,-37.8,3.1416,1.6);[s.pt('pottedtree',-50+i*5,-31) for i in range(5)];s.pt('fountain',-40,-31,0,.5)
_ex=[('A 口',-72,-22),('B 口',70,-22),('C 口',-72,44),('D 口',72,44)]
for t,u,v in _ex: s.pt('subway',u,v,0,1);s.cap(t,u,v-6);s.pt('bikerack',u+7,v,0,1)
for u in(-14,14): s.pt('lift',u,-24,0,1)
s.way([(-72,48),(-72,53),(72,53),(72,48)],w=4);s.way([(-72,-26),(-66,-34),(-58,-38)],w=3);s.way([(70,-26),(66,-34),(58,-38)],w=3)
STFORM['枫林中央站']=dict(形式='地下站',怎么走='从广场走楼梯或电梯下去，地下一层买票、逛店，地下二层上车',入口='A、B 口在老城这边，C、D 口在铁路南边；下沉广场直接通大堂',电梯=4,停车=0,巴士位=5,单车位=80,上面='枫下百货，三层',为什么='老城不准盖高架，也不想让铁路把城隔成两半，所以铁路从地下过，连枫川也从河底钻过去')
for p in pois:
    if p['n']=='枫林中央站': p['x'],p['y']=s(0,-14);p['d']='眠风唯一的地下车站。上面是三层的枫下百货，下雨天可以从站台一路走到伞铺都不用撑伞。'
# ---------------------------------------------------------------- 星川中央站: over the street, through the third floor of a tower
s=St('星川中央站');_wipe(s,-125,125,-32,-9,ak=());_tracks(s,'br',-125,125)
blds[:]=[b for b in blds if not(b['k'] in('station',) and b['parts'][0][5]=='flat' and s.inbox(b['g'].centroid.x,b['g'].centroid.y,-40,40,-5,30))]
m=s.b(0,-19,96,18,'flat','#7d8d99','一楼买票，二楼吃饭，三楼上车','星川中央站','station',4);s.wing(m,-30,12,34,48,'flat','#93a4ae');s.wing(m,-30,12,26,38,'flat','#a9bac3');s.wing(m,26,-21,30,14,'glass','#bcd9dc')
s.pt('helipad',-30,20,0,.8);s.pt('roofgear',-36,2,0,1);s.pt('roofgarden',-26,-19,0,1);s.pt('billboard',40,-27,0,1)
for u in(-86,-70,62,78,92): b_=s.b(u,2,11,9,'flat',('#b98a6a','#8f9aa0')[int(u)%2],'高架桥下的小店，火车经过时杯子会轻轻响',None,'shop',1)
for t,u,v in(('西口',0,-31),('北口',-52,-24),('南口',52,-24),('河边口',-30,40)): s.pt('subway' if 0 else 'escal',u,v,0,1);s.cap(t,u,v-5)
for u in(-10,10,-44): s.pt('lift',u,-31,0,1)
s.pt('bikerack',60,-30,0,1);s.pt('bikerack',66,-30,0,1);s.pt('bikerack',72,-30,0,1)
STFORM['星川中央站']=dict(形式='高架站，穿过大楼',怎么走='坐扶梯或电梯上三楼，站台离地 9 米；火车从星川中央大楼的三楼和四楼中间穿过去',入口='西口对着广场和路面电车，北口、南口在桥下商店街两头，河边口通单车道',电梯=6,停车=180,停车说明='在大楼地下两层',巴士位=5,单车位=120,上面='楼上是办公室、饭店和铁路眠风分中心',为什么='星川地少人多，把铁路抬起来，下面的街才走得通')
for p in pois:
    if p['n']=='星川中央站': p['d']='火车从大楼的三楼开进来。坐在四楼吃面的人，会看见列车从自己脚下经过，碗里的汤起一圈圈的纹。'
s.poi('eye','铁路眠风分中心','在大楼第十四层。看着环岛线每一列车，也和初晴的总调度中心、海上监控中心共用一条直通电话。初晴那边停电时，由这里接手。',-30,12,1);labels.append(dict(c='part',t='星川中央大楼',x=s(-30,30)[0],y=s(-30,30)[1]))
# ---------------------------------------------------------------- 小叶车站: the tracks lie in a cutting; the hall is a bridge over them
s=St('小叶车站');h=s.hall;v0=s.v;d_=s.b(6,8,14,44,'flat','#d8c7a8','盖在铁轨上面的候车廊，从镇上一直走到东货场那边','小叶车站天桥厅','footbridge',1);s.b(6,8,5,40,'glass','#bcd9dc','走廊的玻璃屋顶',None,'canopy',1)
s.b(6,33,16,10,'hip','#b5533f','东口，货场的工人从这里进站',None,'station',1);s.pt('lift',14,-3.5,0,1);s.pt('lift',14,14.7,0,1);[s.pt('stairs',u,v,1.5708 if 0 else 0,1.) for u in(-4,16) for v in(6,)]
STFORM['小叶车站']=dict(形式='路堑站，站房盖在铁轨上面',怎么走='站房和街道一样高，走进去以后下楼梯或坐电梯到站台，站台比街道低 5 米多',入口='西口对着站前街，东口在东货场那边',电梯=2,停车=0,巴士位=4,单车位=60,为什么='镇子和货场都不用等火车过去，两边走路就能通')
for p in pois:
    if p['n']=='小叶车站': p['d']='铁轨在下面，站房在上面。站在天桥厅的窗边，可以看见每一列车的车顶。'
# ---------------------------------------------------------------- the others: name, cars, how one gets in, what the car park is made of, why, bikes, buses, lifts
_G='站房和站台一样高，走进去就能上车';_FB='过天桥到对面站台，天桥两头有电梯';_UP='过地下通道到对面站台，两头有斜坡和电梯'
for n,cars,mat,how,ent,lifts,bus,bike,why in (
 ('海边车站',46,'asphalt','站台高出地面 6 米，坐扶梯上去就看得见海','一楼整面打开，对着海边的路',2,2,60,'下面让渡轮的客人和单车穿过去，涨大潮也不怕'),
 ('北角站',8,'gravelc','走一段长斜坡上站台，坡上盖了棚挡雪','只有一个口，朝渔港',0,1,6,'地是斜的，雪又厚，把站台架起来就不用一直铲'),
 ('铜栗车站',28,'gravelc',_G+'，铺了防滑的木板','朝村子的一面，屋檐伸出去三米挡雪',0,2,0,'雪山线的终点，地方够大，列车和滑雪的人都在地面走'),
 ('森林车站',40,'gravelc',_FB,'原木大门朝站前路',2,3,40,'横贯线和南环线在这里换车，要四条轨道'),
 ('旧城车站',84,'asphalt',_UP,'石头门厅朝老城，后面还有一个小门通停车场',3,4,50,'老城里不能停车，所以大停车场放在车站这边，换巴士进城'),
 ('绿洲车站',58,'gravelc',_FB+'，天桥上拉着布遮太阳','拱廊朝北，对着镇子',2,4,20,'沙地最平，站摊开来盖，风才穿得过去'),
 ('长桥站',92,'asphalt',_UP,'大厅朝镇子，南边另外有一个停车场的入口',4,5,60,'初晴和眠风的客人都在这里换车，开车来的人最多'),
 ('白鹤城站',40,'asphalt',_FB,'朝着城，抬头就看见天守',2,3,60,'正在往北加长站台，以后可以停两列车'),
 ('灯河港站',56,'asphalt',_G+'；电车在站前的广场上转弯','朝港口，出门就是电车',2,4,80,'货车和客车分开走，客车这边在地面最方便'),
 ('鹿鸣原站',44,'grass_p',_G,'朝公园，门做得特别低，鹿进不去',1,3,30,'草原上地很多，停车场用的是能长草的格子砖'),
 ('千层湾站',26,'gravelc',_G,'朝梯田的一边，候车室有一面大窗',1,2,20,'平地只有这一小块，站房盖得窄窄长长的'),
 ('樱花车站',38,'gravelc','站台在路堤上，走八级台阶，旁边有斜坡',"朝河的一面，花季另外开南门",1,3,60,'河会涨水，所以铁轨垫高了两米'),
 ('茶山站',22,'gravelc',_G,'朝茶园的一边',0,2,12,'采茶的季节，月台要放得下茶篓'),
 ('雾泉站',42,'asphalt',_G+'，站台上有泡脚的池子','朝温泉街',1,3,20,'旅馆的小车都在门口接人'),
 ('雪笠站',26,'gravelc','站台在矮路堤上，走斜坡上去','朝雪山的一面全是玻璃',1,3,10,'来滑雪和看山的人多半开车，停车场也当铲雪堆雪的地方'),
 ('海门站',64,'asphalt',_FB,'朝村子，过海以前最后一个停车换火车的地方',2,3,30,'不想把车开过海的人，把车留在这里'),
 ('东岔口站',118,'asphalt',_G,'朝三条公路的路口',1,4,30,'三条公路在这里碰头，地又平又便宜，所以有全初晴最大的停车场'),
 ('半山驿站',30,'gravelc',_G,'朝驿站的院子',0,1,10,'登山的人把车停一整天'),
 ('落羽站',14,'gravelc','站台高一米多，走短坡上去','朝村子，门口有喂鹅的木槽',0,1,12,'河边低，铁轨垫高一点'),
 ('风沙站',16,'gravelc',_G,'背着风开门',0,1,6,'挡沙的墙比站房还长'),
 ('风草站',24,'grass_p',_G,'朝草原',0,1,14,'地很大，站很小'),
 ('桥头站',18,'gravelc','站台比路低一点，走下几级，另有斜坡','朝田边的小路',0,1,24,'小山坡挖开一点，火车就不用爬坡'),
 ('湖尾站',20,'grass_p',_G,'朝湖',0,1,16,'周末来划船的人停车'),
 ('西湾站',22,'gravelc',_G,'朝海，下坡就是沙滩',0,1,14,'夏天的停车场比村子还热闹'),
 ('盐田站',26,'gravelc','站台比路低两米多，走斜坡下去','朝盐田，斜坡上看得见一格一格的水',1,1,20,'小山坡挡在海和盐田中间，铁路从坡里挖过去'),
 ('渡口站',28,'gravelc','站台比路低四米，走楼梯或坐电梯下去','朝渡口，站房在坡顶',1,1,24,'河岸高，铁路要低下来才接得上过河的桥'),
 ('青榄站',22,'gravelc',_G,'朝榄树林',0,1,10,'收榄的季节，停车场晒榄'),
 ('鹭湾站',24,'grass_p',_G,'朝村子，朝湿地那边不开门',0,1,20,'不开门的那边是鸟的'),
 ('南灯站',24,'gravelc',_G,'朝村子',0,1,12,'半岛线到这里为止，再往前走路去灯塔')):
    if n not in _H9: print('CIVIC no station',n);continue
    s=St(n);v=s.v
    if lifts>=1: s.pt('lift',9,v+8.5,0,.9)
    for i in range(min(4,max(1,bike//15)) if bike else 0): s.pt('bikerack',-14-i*5.4,v-9.5,0,1)
    f=dict(形式=None,怎么走=how,入口=ent,电梯=lifts,停车=cars,巴士位=bus,单车位=bike,为什么=why)
    w=(30 if cars<30 else 44 if cars<70 else 62 if cars<100 else 74);per=int((w-2)/3)*2*.9;rows_=max(1,math.ceil(cars/per));d=rows_*16.6+2 if cars>per/2 else 11
    X,Y_=s(0,v-30);c=Site(X,Y_,w,d,R=560,name=n+'停车场',near=None,maxroad=260,way="lane",ww=5.5,kind="parking" if mat=='asphalt' else mat,rise=max(4.5,d*.13))
    if c.ok:
        k=carpark(c,0,0,w,d,cars,fill=_cr.uniform(.35,.8),ev=2 if mat=='asphalt' else 0,shade=1);c.pt('psign',5,-d/2+.6,0,1);c.cap(f'停车场 {k} 位',0,0);c.rec(停车=k);f['停车']=k
        q=Point(s(0,v-9));e=c.g.exterior.interpolate(c.g.exterior.project(q));z=LineString([(e.x,e.y),(q.x,q.y)])
        if z.length>14 and not any(_WD.g[i].intersection(z).length>3 for i in _WD.t.query(z) if _WD.g[i].area>60 and not _WD.g[i].buffer(8).contains(q)): roads.append(dict(c='path',n=None,l=z,w=3.,br=[],tn=[],isl=2))
        f['停车场离站']=round(math.dist((c.x,c.y),s(0,v)))
    else: f['停车']=0
    STFORM[n]=f
c=Site(9400,7120,40,18.6,R=260,name='小叶车站停车场',near=None,maxroad=120,ww=5.5,kind='parking')
if c.ok: k=carpark(c,0,0,40,18.6,30,.6);c.pt('psign',5,-8.7);c.cap(f'停车场 {k} 位',0,0);STFORM['小叶车站']['停车']=k
c=Site(24820,7300,46,18.6,R=260,name='枫林中央站停车场',near=None,maxroad=160,ww=5.5,kind='parking')
if c.ok: k=carpark(c,0,0,46,18.6,34,.6);c.pt('psign',5,-8.7);c.cap(f'停车场 {k} 位',0,0);STFORM['枫林中央站']['停车']=k
# ---------------------------------------------------------------- 铁路总调度中心
s=Site(9440,7230,64,46,R=520,name='铁路总调度中心',kind='court',ok=lambda X,Y_:X>9345,rise=4)
m=s.b(-8,6,40,20,'flat','#6f8791','两层高的大厅，正面一整面墙都是会发光的路线图，十二个人日夜轮班','铁路总调度中心',h=3);s.wing(m,16,9,14,14,'round','#8fb0bb');s.wing(m,-8,-7,16,8,'glass','#bcd9dc');s.b(23,-4,8,12,'flat','#8d9aa2','停电时自己会动的发电机，油够用三天','备用电房',h=1)
s.pt('radar',-20,8,0,1.2);s.pt('mast',25,16,0,1);s.pt('roofgear',-2,10,0,1);s.pt('clockpole',0,-15,0,1);s.pt('flag',-10,-16);s.pt('flag',-13,-16);s.pt('fueltank',26,3,0,.8);carpark(s,-14,-15,30,11,9,.7,0,1,0) if 0 else [s.pt('bay',-26+i*3,-17) for i in range(4)];s.pt('car_w',-26,-17,1.57);s.pt('car',-20.6,-17,1.57);s.fence(((0,-1),),k='fence')
s.poi('eye','铁路总调度中心','九条铁路上每一列车的位置都在这面墙上。谁晚了、谁要让谁、哪一座海桥起风，都由这里说了算。小站背得出的时刻表，第一版就是在这里写的。',-8,6,2)
_DC=dict(总调度中心=dict(x=round(s.x),y=round(s.y),管='全部九条铁路、道岔、信号、停电',值班='12 人，三班'),眠风分中心=dict(在='星川中央大楼第十四层',管='眠风环线；总中心停电时接手全部',值班='6 人，三班'),海上铁路监控中心=dict(在='桥救屿',管='九座海桥的镜头、风速、车轮温度，指挥救援船和救援机车',值班='日夜都有人'),
 出事的时候=['火车停在海上超过 1 分钟，海上监控中心的灯变红，同时通知总调度中心','总调度中心让后面的车停在最近的车站或避险站台','能动的车自己开到避险站台；动不了，由桥救屿或桥工屿的救援机车去拖','对向轨道的车开过来接人；两条轨道都不通，才用救援船','桥修好、走过一趟检查车，总调度中心才放行'])
json.dump(_DC,open('/tmp/h/dispatch.json','w'),ensure_ascii=False,indent=1);json.dump(STFORM,open('/tmp/h/stform.json','w'),ensure_ascii=False,indent=1);print('stations designed',len(STFORM),'without car park',[n for n,f in STFORM.items() if not f['停车']])
