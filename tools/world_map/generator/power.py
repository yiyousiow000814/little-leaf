# where the electricity comes from, how it travels, and who does without it (exec'd in civic.py)
POWER=[];HV=[]
def _p(s,**k): POWER.append(dict(名=s.name,x=round(s.x),y=round(s.y),**k)) if s.ok else 0
def substation(n,x,y,R,feeds,look,d,w=34,h=26,**k):
    s=Site(x,y,w,h,R=R,name=n,near=None,maxroad=420,way='lane',ww=4.,kind='gravelc',rise=5,**k)
    if not s.ok: return None
    m=max(2,int((w-14)/7));[s.pt('transformer',-w/2+7+i*7,-2,0,1) for i in range(m)];[s.pt('busbar',-w/2+7+i*7,7,0,1) for i in range(m)];s.b(w/2-7,-5,9,8,*look,d,n);s.fence(((w/2-8,-1),),m=.4,k='fence',gw=2.4);s.poi('bolt',n,d,0,0,0);_p(s,类='变电站',供=feeds);return s(-w/2+4,h/2-3)
SUB={}
SUB['小叶']=substation('小叶东变电站',9760,6700,900,['小叶镇','小叶线和横贯线的火车','汽车厂'],('gable','#b5533f'),'水坝来的电先到这里，再分去各处。变压器嗡嗡响，猫喜欢睡在它背风的那一面。',ok=_out(90))
SUB['森林']=substation('森林变电站',3900,7450,900,['森林小镇','南环线'],('gable','#7a5b42'),'到这里为止。再往北是精灵森林，电线不进去。',28,24,ok=_out(-60))
SUB['海边']=substation('海边变电站',6900,10950,900,['海边小镇','盐田村','海边线'],('hip','#5f93ab'),'海风咸，瓷瓶每个月都要擦。',28,24,ok=_out(-40))
SUB['旧城']=substation('旧城变电站',9950,9650,900,['欧洲旧城区','半岛线'],('hip','#a86a55'),'盖成一间老房子的样子，窗户是画上去的。',34,26,ok=_out(-60))
# ---- the sun: a field of mirrors that turn, in the desert where nothing grows
s=Site(13050,7900,330,190,R=2200,name='绿洲太阳能场',near=None,maxroad=600,way='lane',ww=4,kind='solarfield',rise=16,ok=lambda X,Y_:_out(260)(X,Y_) and 12300<X<16200 and 6700<Y_<9300)
if s.ok:
    for j in range(11):
        for i in range(17):
            u,v=-148+i*18.4,-78+j*14.6
            if (i in(8,) or j==5) or (i>13 and j>7): continue
            s.pt('solarrow',u,v,0,1)
    s.b(128,58,26,16,'flat','#dcc093','白天存起来的电，晚上再放出去','蓄电房',k='adobe',h=1);s.b(128,76,14,10,'flat','#cbab77','扫沙的人住在这里。沙子每天早上要扫一次，不扫就少一半电','扫沙屋',k='adobe');[s.pt('transformer',104+i*6,72,0,1) for i in range(2)];s.way([(0,-94),(0,-4),(148,-4)],'path',3.4);s.fence(gw=4);SUB['绿洲']=s(150,40)
s.poi('sun','绿洲太阳能场','一百五十多排板子跟着太阳转。中午最亮的时候，连小叶镇的路灯都是用这里的电充的。',0,0,2);_p(s,类='太阳能场',供=['沙漠绿洲','红岩峡谷','横贯线东段'],白天万瓦=620,晚上='蓄电房撑到十点，之后用水坝的电')
SUB.setdefault('绿洲',(14300,8250))
# ---- the wind: tall white turbines off the coast of 眠风, where the cargo ships do not pass
_tb=[];_shp=unary_union([l['l'].buffer(170) for l in lines if l['k'] in('ferry','cargo')]+[r['l'].buffer(260) for r in rails if r['n']]);_L20=prep(LAND.buffer(330))
for i in range(4):
    for j in range(5):
        x,y=27280+i*0+j*150-(i%2)*70,12700+i*330+j*62;q=Point(x,y)
        if x<28008-160 and not _L20.contains(q) and not _shp.contains(q): _tb.append((x,y)) if 0 else _tb.append((x,y))
for i,(x,y) in enumerate(_tb): pts.append(('turbine',x,y,.35+.5*((i*7)%5),1))
if _tb:
    cx,cy=np.mean(_tb,0);e=min((LAND.boundary.interpolate(LAND.boundary.project(Point(p))) for p in _tb),key=lambda q:q.distance(Point(cx,cy)));lines.append(dict(k='seacable',l=LineString([(e.x,e.y)]+[tuple(p) for p in sorted(_tb,key=lambda p:math.dist(p,(e.x,e.y)))])));pois.append(dict(i='wind',n='东海风车场',x=cx,y=cy,d=f'{len(_tb)} 座白色的大风车，每片叶子四十米。鹭鸟换季飞过的那两个星期，它们会停下来等。',lv=2,set=1));POWER.append(dict(名='东海风车场',x=round(cx),y=round(cy),类='海上风车场',供=['星川','白鹤城','灯河港','环岛线'],风车=len(_tb),一座千瓦=3000))
    SUB['白鹤']=substation('白鹤滨海变电站',e.x,e.y,1200,['白鹤城','灯河港','眠风环线南段'],('flat','#6f7f88'),'海底电缆从这里上岸，埋在一条石头路底下。',ok=_out(-100)) or (e.x,e.y)
SUB['星川']=substation('星川变电站',24650,10650,1300,['星川','鹿鸣原','眠风环线北段'],('flat','#7f8f9a'),'外墙让小孩画满了闪电。',44,28,ok=_out(-120))
# ---- the heat of the ground
s=Site(23450,6720,70,50,R=1100,name='雾泉地热站',near=None,maxroad=560,way='lane',ww=4,kind='gravelc',rise=9,ok=_out(-20))
s.b(-10,8,30,16,'gable','#6f7d86','热气推着轮子转，剩下的热水再送去温泉街','雾泉地热站',k='factory',h=2);s.b(20,10,12,12,'round','#c9d6d8','收热气的大罐子');[s.pt('steam',-26+i*9,-12,0,1.4) for i in range(5)];[s.pt('wellhead',-26+i*9,-12,0,1) for i in range(5)];s.line('pipe',[(-26,-12),(10,-12),(10,0)]);s.pt('transformer',28,-8);s.fence();SUB['雾泉']=s(30,-20)
s.poi('steam','雾泉地热站','从地底下八百米借一点热气上来，用完再把水还回去。每年还回去的水都比借出来的凉半度。',-10,4,1);_p(s,类='地热站',供=['雾泉乡','雪笠村','枫林城'],白天万瓦=180)
SUB['长桥']=substation('长桥变电站',21150,7850,900,['长桥镇','九座海桥的灯和镜头'],('flat','#8a8f94'),'初晴和眠风的电在这里接在一起，哪边不够，另一边就帮忙。',28,24,ok=_out(-120))
SUB['枫林']=substation('枫林变电站',24150,7350,1000,['枫林城','地下车站的抽水机'],('hip','#565b60'),'城里不准立电线杆，所以电线从这里开始全部走到地下。',28,24,ok=_out(-80))
# ---- the lines: they keep away from houses, cross roads squarely and run straight from tower to tower
_HG=np.zeros((int(17604/36)+1,int(28008/36)+1),np.float32);_hSH=_HG.shape
for b in blds: c=b['g'].centroid;_HG[min(_HG.shape[0]-1,max(0,int(c.y/36))),min(_HG.shape[1]-1,max(0,int(c.x/36)))]+=1
_hc=1+np.minimum(9,ndi.gaussian_filter(_HG,1.6)*26);_yy,_xx=np.mgrid[0:_HG.shape[0],0:_HG.shape[1]];_gz9=ndi.zoom(H,(_HG.shape[0]/H.shape[0],_HG.shape[1]/H.shape[1]),order=1)[:_HG.shape[0],:_HG.shape[1]];_hc+=np.minimum(4,np.hypot(*np.gradient(_gz9,36))*5)
_lm=np.array([[_LPB.contains(Point((i+.5)*36,(j+.5)*36)) for i in range(_HG.shape[1])] for j in range(_HG.shape[0])]);_hc[~_lm]*=5;_ef=Point(3000,4300).buffer(1500);_hc[np.array([[abs((i+.5)*36-3000)<1500 and abs((j+.5)*36-4300)<1500 for i in range(_HG.shape[1])] for j in range(_HG.shape[0])])]*=6
from skimage.graph import route_through_array as _rta
for _s in CIVIC:                                             # the wires go round the new plots, not over them
    if '变电站' in _s['n'] or '太阳能' in _s['n']: continue
    _r9=max(_s['w'],_s['d'])/2+22;_hc[np.hypot((_xx+.5)*36-_s['x'],(_yy+.5)*36-_s['y'])<max(_r9,40)]*=12
def hv(a,b,n,kv=110):
    if a is None or b is None: return
    q=lambda p:(min(_HG.shape[0]-1,max(0,int(p[1]/36))),min(_HG.shape[1]-1,max(0,int(p[0]/36))));P,_=_rta(_hc,q(a),q(b),fully_connected=True,geometric=True);l=LineString([a]+[((j+.5)*36,(i+.5)*36) for i,j in P[1:-1]]+[b]).simplify(40);C=[]
    for p,z in zip(l.coords,l.coords[1:]): k=max(1,round(math.dist(p,z)/(165 if kv>60 else 95)));C+=[(p[0]+(z[0]-p[0])*t/k,p[1]+(z[1]-p[1])*t/k) for t in range(k)]
    C.append(l.coords[-1]);R=[]
    for c in C:                                          # a tower never stands on a road, a track, a roof or in a river
        for d in(0,12,24,36):
            o=[(c[0]+d*math.cos(t),c[1]+d*math.sin(t)) for t in np.arange(0,6.28,.8)] if d else [c];o=[z for z in o if not _WD.hit(Point(z).buffer(4))]
            if o: R.append(o[0]);break
    if len(R)<2: return
    l=LineString(R);lines.append(dict(k='hv',l=l,n=n));HV.append(dict(名=n,千伏=kv,公里=round(l.length/1000,1),塔=len(R),线=[[round(x),round(y)] for x,y in R]));print('hv',n,round(l.length),len(R))
DAM=(9018,4446);hv(DAM,SUB['小叶'],'水坝到小叶镇');hv(SUB['小叶'],SUB['森林'],'小叶到森林');hv(SUB['小叶'],SUB['旧城'],'小叶到旧城');hv(SUB['旧城'],SUB['海边'],'旧城到海边');hv(SUB['小叶'],SUB['绿洲'],'小叶到绿洲');hv(SUB['绿洲'],(19290,5600),'绿洲到海缆房');hv(SUB['雾泉'],SUB['枫林'],'雾泉到枫林');hv(SUB['长桥'],SUB['雾泉'],'长桥到雾泉');hv(SUB['枫林'],SUB['星川'],'枫林到星川');hv(SUB.get('白鹤'),SUB['星川'],'白鹤到星川')
_j=max((b for r in roads if r['n'] and '眠风' in r['n'] for b in (r.get('br') or [])),key=lambda b:b.length,default=None)
json.dump(dict(来源=[dict(名='云影水坝',类='水力',x=9090,y=4391,供=['初晴大半'],白天万瓦=1400,原来就有=True)]+POWER,高压线=HV,海底电缆=dict(从='海缆房',到='长桥变电站',说明='初晴和眠风互相支援，两边都够用时不送'),
 不用电的地方=[dict(地方='精灵森林',用什么='发光蘑菇、萤火和树脂灯；煮东西用落枝'),dict(地方='云端城市',用什么='风车带动磨和水泵，晚上点星灯；只有缆车站接一条线'),dict(地方='雪山村庄和极光湾',用什么='柴火和油灯；车站和雪地救援站有自己的小水轮'),dict(地方='石滩、雾松哨、苔径口、贝壳岛',用什么='油灯，加一两块太阳能板给收音机'),dict(地方='忘归谷',用什么='没有人知道。变电站的账本上，那里从来没有拉过线')],
 火车=[dict(线=['横贯线','南环线','小叶线','旧城线','海边线','半岛线','眠风环线'],动力='电，铁轨上方 5.5 米有接触线；每 12 到 20 公里一座变电站供电，隧道里也有'),dict(线=['雪山线','北岸线'],动力='烧柴油。雪会压断电线，所以这两条线不拉电'),dict(线=['救援机车','工程车'],动力='烧柴油，停电时也能动')],
 屋顶太阳能='城镇里大约每 25 间有一间，沙漠绿洲、灯河港、星川多一些；枫林城和旧城的老屋顶不准装',规则=['城里的电线都在地下，只有城外看得见电塔','电塔离房子至少 25 米','高压线下面不种大树']),open('/tmp/h/power.json','w'),ensure_ascii=False,indent=1);print('power',[(p['名'],p['x'],p['y']) for p in POWER],{k:v is not None for k,v in SUB.items()})
# ---- a panel here and there on a roof that looks south
_no={'枫林城','欧洲旧城区','精灵森林','云端城市','雪山村庄','樱花小镇','鹿鸣原'};_nbad=[(PL[n].hull.centroid.x,PL[n].hull.centroid.y,math.sqrt(PL[n].hull.area/math.pi)+150) for n in _no if n in PL];_sg=rng_(515);ROOFSUN=0
for b in blds:
    if b['k'] in('house','adobe','shop_b','tower_b','ware','stone') and b['g'].area>70 and _sg.random()<(.09 if b['k'] in('adobe','shop_b','tower_b') else .035):
        c=b['parts'][0]
        if any(math.dist(c[:2],z[:2])<z[2] for z in _nbad): continue
        t=c[4];side=1 if math.cos(t)>0 else -1;pts.append(('roofsun',*off(c[0],c[1],t,0,(0 if c[5]=='flat' else c[3]*.24)*side),t,min(1,c[2]/9)));ROOFSUN+=1
print('roofs with panels',ROOFSUN)
