# houses for sale and things that are not finished yet: every building site stands at another stage (exec'd in civic.py)
_sr=[r for r in roads if r["c"] in("street","main","lane","rural","hw","steps","alley")];_st=STRtree([r["l"] for r in _sr]);_bs=STRtree([b["g"] for b in blds]);_allr=STRtree([r["l"].buffer(r["w"]/2+.2) for r in roads if r["c"]!="ghost"])
SITES=[]
def _w(s,**k): SITES.append(dict(名=s.name,x=round(s.x),y=round(s.y),**k)) if s.ok else 0
for n,at,nm,d,fr in (
 ('小叶镇',(8850,7000),'有窗房屋行','卖房子，也租房子。老板带人看房，一定先开窗，让你听一听外面是什么声音。',('board','bench')),
 ('小叶镇',(8480,6900),'新苗新屋接待处','卖的是还没盖好的房子。桌上有一条街的木头模型，喜欢哪一间就在屋顶插一面小旗。',('board','planter')),
 ('海边小镇',(0,0),'潮声租屋','夏天租给来看海的人，冬天只租给写东西的人。',('board','bench')),
 ('欧洲旧城区',(60,-80),'老门牌房屋行','只卖一百岁以上的房子。每一间都附一张纸，写着哪一级楼梯会响。',('board','crate')),
 ('沙漠绿洲',(0,40),'厚墙房屋行','墙越厚越贵。',('board',)),
 ('枫林城',(120,60),'长屋介绍所','木造长屋要先跟左右邻居喝过茶，才能签字。',('board','lantern')),
 ('星川',(-120,60),'高处房屋行','楼层越高越贵，只有八楼特别便宜，因为正对着霓虹灯。',('board','neon_b')),
 ('灯河港',(0,0),'望船房屋行','看得见灯塔的房子另外加价，看得见船回来的不加。',('board','bench')),
 ('长桥镇',(0,0),'两边房屋行','帮初晴的人在眠风找房子，也帮眠风的人在初晴找房子。',('board',))): shop(n,at,nm,'key',d,'房屋行',fr,1,None,520)
def pit(s,u,v,w,d): s.ar('pit',u,v,w,d)
def frame(s,u,v,w,d,nx,ny,k='slab'):                     # a concrete floor with its columns, and steel sticking out of it
    s.ar(k,u,v,w,d);[s.pt('column',u-w/2+1+(w-2)*i/(nx-1),v-d/2+1+(d-2)*j/(ny-1),0,1) for i in range(nx) for j in range(ny)]
def hoard(s,g=(0,-1),gw=4): s.fence((g,),m=.4,k='hoard',gw=gw)
# ---- 1 a new street of houses: from pegs in the ground to curtains in the window
s=Site(9040,6300,150,64,R=900,name='新苗里新屋',kind='site',rise=6,ok=_out(-120))
if s.ok:
    s.way([(-70,-6),(70,-6)],'lane',5.6);X=[-62,-37,-12,13,38,62]
    [s.pt('stake_r',X[0]+a,16+b,0,.6) for a in(-7,7) for b in(-6,6)];s.line('string',[(-69,10),(-55,10),(-55,22),(-69,22),(-69,10)]);pit(s,X[1],16,15,12);s.pt('digger',X[1]-2,16,.7);s.pt('stain',X[1]+10,20,0,2);frame(s,X[2],16,15,12,3,3);s.pt('rebar',X[2]+2,8);s.pt('mixer',X[2]-3,3.5,0)
    b=s.b(X[3],16,14,11,'flat','#c98f73','墙砌到窗台那么高，还没有屋顶','砌墙中的房子',h=1);s.line('scaffold',[(X[3]-8.4,9),(X[3]+8.4,9),(X[3]+8.4,23),(X[3]-8.4,23),(X[3]-8.4,9)]);[s.pt('bricks',X[3]-5+i*3,6.8) for i in range(4)]
    s.b(X[4],16,14,11,'rafters','#d9b37c','屋顶的木架钉好了，明天开始铺瓦','上梁中的房子',h=1);s.line('scaffold',[(X[4]-8.4,23),(X[4]-8.4,9),(X[4]+8.4,9)]);[s.pt('logs',X[4]-4+i*4,6.4,1.57,.5) for i in range(2)];s.b(X[5],16,14,11,'gable','#c96f4f','只差没有人住。窗帘是隔壁先挂上去的','样板屋',k='house',h=2);s.pt('flowerbed',X[5]-4,8);s.pt('board',X[5]+5,7.6)
    s.b(-58,-20,9,3.4,'flat','#e2b34a','工头和图纸都在里面','工地办公室');s.b(-46,-20,7,3,'flat','#5f7f93',None,None);s.pt('digger',-24,-19,2.6);s.pt('lorry',6,-16,.05);[s.pt('rebar',22+i*6,-20) for i in range(2)];[s.pt('bricks',38+i*3,-21) for i in range(5)];s.pt('stain',56,-19,0,3);hoard(s,(0,-1),5)
    s.cap('打桩',X[0],27);s.cap('挖地基',X[1],27);s.cap('浇地板',X[2],27);s.cap('砌墙',X[3],27);s.cap('架屋顶',X[4],27);s.cap('样板屋',X[5],27);s.poi('hammer','新苗里新屋','六块地，六个阶段，从打木桩到挂窗帘。放学的小孩每天来看哪一间长高了。',0,-14,1);_w(s,盖什么='六间新房子',做到哪='从打桩到完工，每间差一个月',完工='明年春天')
# ---- 2 a high-rise in 星川
s=Site(25560,10760,44,40,R=1200,name='星川新楼工地',kind='site',rise=5)
pit(s,6,4,28,26);frame(s,6,4,22,20,4,4);s.b(9,6,10,10,'flat','#b9b2a6','电梯井先盖，比四周高两层','电梯井',h=3);s.pt('towercrane',-13,8,.5,1);s.pt('mixer',-4,-15.5,.02);s.pt('rebar',-15,-6,1.57);s.pt('rebar',-15,-2,1.57);s.b(14,-15.5,10,3,'flat','#5f8f7a','三层叠起来的铁皮屋','工人休息室',h=2);s.line('scaffold',[(-6,-7),(18,-7),(18,15),(-6,15),(-6,-7)]);hoard(s,(-4,-1),4)
s.poi('hammer','星川新楼工地','要盖十二层，现在盖到第三层。塔吊的司机每天早上爬二十分钟梯子，把早餐和收音机一起背上去。',6,4);_w(s,盖什么='十二层的楼，楼下是托儿所',做到哪='第三层',完工='后年')
# ---- 3 a road bridge that is being mended, half at a time
_bz=[(b.length,r,b) for r in roads if r['c'] in('hw','main','street') for b in(r.get('br') or []) if 40<b.length<140 and b.distance(Point(10600,9700))<2600]
if _bz:
    L_,r_,b_=min(_bz,key=lambda t:t[2].distance(Point(10500,9400)));m=b_.interpolate(.5,normalized=True);n_=b_.interpolate(.52,normalized=True);t=math.atan2(n_.y-m.y,n_.x-m.x);w_=r_['w'];f=lambda u,v:off(m.x,m.y,t,u,v);h_=b_.length/2-3
    areas.append(dict(k='repair',g=Polygon([f(-h_*.8,.2),f(h_*.5,.2),f(h_*.5,w_/2-.3),f(-h_*.8,w_/2-.3)]),a=t,pri=9));[pts.append(('cone',*f(u,-.1),0,1)) for u in np.arange(-h_*.85,h_*.55,3.2)];pts.append(('roller',*f(-h_*.3,w_/4),t,.8));pts.append(('signal',*f(-h_-8,-w_/2-1),t,1));pts.append(('signal',*f(h_+8,w_/2+1),t,1));lines.append(dict(k='scaffold',l=LineString([f(-h_*.8,w_/2+1.4),f(h_*.5,w_/2+1.4)])));pts.append(('barge',*f(-4,w_/2+9),t,.7));x,y=f(0,w_/2+3);pois.append(dict(i='hammer',n='修桥中',x=x,y=y,d='这一半封起来修，另一半两头各站一个红绿灯，一次只放一边的车。两个月以后换边。',lv=1,set=1));SITES.append(dict(名='旧城公路桥修理',x=round(m.x),y=round(m.y),盖什么='换桥面和栏杆',做到哪='第一半',完工='两个月后换边'));print('bridge mended',r_['n'],round(m.x),round(m.y),round(b_.length),w_)
# ---- 4 白鹤城站 is getting longer platforms
s=St('白鹤城站');
for sg in(1,-1):
    g=rect(*s(sg*78,-6),46,7,s.a)
    if not _WD.hit(g.buffer(1)) or sg==-1:
        s.ar('slab',sg*78,-6,46,5.6);[s.pt('column',sg*78-20+i*8,-6,0,.8) for i in range(6)];s.pt('digger',sg*108,-9,.4);s.pt('rebar',sg*70,-13);s.pt('bricks',sg*82,-13);s.pt('bricks',sg*86,-13);s.pt('crane',sg*94,-14,1.2,.9);s.line('hoard',[(sg*54,-10.4),(sg*102,-10.4),(sg*102,-3.4)]);x,y=s(sg*78,-9);pois.append(dict(i='hammer',n='站台加长工程',x=x,y=y,d='加长 46 米，以后观光列车和普通车可以同时停。施工的时间排在末班车以后。',lv=1,set=1));SITES.append(dict(名='白鹤城站台加长',x=round(x),y=round(y),盖什么='站台加长 46 米',做到哪='水泥地板浇好，还没有铺砖',完工='今年秋天'));break
# ---- 5 a playground ship at the seaside, 6 a kiln-dried library in the old wood, 7 a new pier, 8 a road that is being laid
s=Site(6720,11060,52,38,R=900,name='海边小学新教室',kind='site',rise=5)
frame(s,-6,6,30,14,5,3);s.line('scaffold',[(-22,-2),(10,-2),(10,14),(-22,14),(-22,-2)]);s.pt('mixer',14,-12,0);s.b(20,10,8,3,'flat','#e2b34a','门上贴着小孩画的工头',None);s.pt('rebar',18,2);[s.pt('bricks',-20+i*3,-8) for i in range(6)];s.pt('crane',14,4,2.4,.9);hoard(s,(8,-1),4)
s.poi('hammer','海边小学新教室','旧教室下雨会漏。新教室的窗户比较低，因为学生投票说想坐着看海。',-6,6);_w(s,盖什么='四间教室',做到哪='柱子立好了，等着封顶',完工='开学以前')
s=Site(3300,7560,44,34,R=800,name='森林小镇木桥馆',kind='site',rise=6)
s.b(0,5,26,14,'rafters','#c79a62','不用一根钉子，全靠木头咬住木头','盖到一半的木作馆',h=2);[s.pt('logs',-16+i*5,-9,1.57,.8) for i in range(4)];s.pt('sawhorse',8,-9);s.pt('sawhorse',12,-9);s.pt('ladder',15,4) if 0 else 0;s.line('scaffold',[(-15,-3.6),(15,-3.6)]);hoard(s,(0,-1),4);s.poi('hammer','木作馆工地','老木匠带着四个徒弟盖，盖了三年，因为每一根梁都要先问大家好不好看。',0,5);_w(s,盖什么='教人做木工的房子',做到哪='屋顶架',完工='没有人敢问')
r_=min((r for r in roads if r['c'] in('rural','hw') and r['l'].length>900 and r['l'].distance(Point(24500,11500))<2600),key=lambda r:r['l'].distance(Point(24500,11500)));q_=r_['l'].project(Point(24500,11500));q_=min(max(q_,200),r_['l'].length-200);w_=r_['w']
_g=_sst(r_['l'],q_-60,q_+60);areas.append(dict(k='repair',g=_g.parallel_offset(w_/4,'left').buffer(w_/4-.15,cap_style=2),a=0,pri=9));_a=lambda u,v:(lambda p,z:off(p.x,p.y,math.atan2(z.y-p.y,z.x-p.x),0,v))(_g.interpolate(u),_g.interpolate(min(u+2,120)))
[pts.append(('cone',*_a(u,0),0,1)) for u in range(0,120,5)];p=_g.interpolate(40);z=_g.interpolate(42);t=math.atan2(z.y-p.y,z.x-p.x);pts.append(('roller',*_a(40,-w_/4),t,.8));pts.append(('paver',*_a(62,-w_/4),t,.8));pts.append(('lorry',*_a(76,-w_/4),t,.8));x,y=_a(60,-w_/2-5);pois.append(dict(i='hammer',n='铺路中',x=x,y=y,d='冬天冻裂的路面，趁天气好铺新的。热沥青的味道，隔着三块田都闻得到。',lv=1,set=1));SITES.append(dict(名='乡道重铺',x=round(x),y=round(y),盖什么='120 米新路面',做到哪='铺了一半宽',完工='三天'))
json.dump(SITES,open('/tmp/h/sites.json','w'),ensure_ascii=False,indent=1);print('building sites',[(q['名'],q['x'],q['y']) for q in SITES])
