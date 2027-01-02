"""Dispatch the second household pass. Keep prose out of the scene.
The small counter arrangements below describe only visible evidence, never
the owner's routine, a sound, a smell, or the contents of a closed cupboard.
"""
from math import cos, sin, tau
from mesh import Frame, shade
from trace_models import vessel, ring, CLOTH, GOLD, INK
import trace_lived

# The site and token both matter. In particular, a kitchen pot and a flower
# pot must not be interchanged merely because the placement happens to fit.
RULES = """
t testlamp 因为总有试点的灯
t burnt 台灯的罩子烫 灯罩上被鱿鱼
t night 灯罩外面再包一层蓝布 灯罩是黑的
t spoons 木勺染成了三种红色
t purple 木勺染成了紫色
t smooth 搅棒的把手 柄给手磨细
t rods 竹签筒两只
t sticks 雪糕棍 每一盘苗插
t sapling 每棵苗都绑
t eggplant 最老的那一盆 蕨和苔藓
t soap 肥皂用到 肥皂切得
t orange 一锅树枝
t paste 糨糊的小锅 胶在小锅
t dye 酱碗的边 糨糊的碗边
t salt 量粉的碗
t empty 试吃的盘子
t last 试吃的那只碟子
t tray 木盘的角
t coin 压着一枚外国硬币
t ginger 最上面那颗石榴
t pens 最贵的那支笔 最便宜的铅笔
t dust 最上面一排的书
t wet 被海水泡皱的书
t records 棋谱记了三本 本子从曾祖父
t cuts 裁剩的小纸片
t clock 冬天家里所有的闹钟
t clock3 闹钟有三个
t clock4 闹钟有四个
t keys 饼干罐空了 钥匙还绑着上一家
t buttons 纽扣一大罐 纽扣装在玻璃瓶 线头装满一只
t light 手电比牙刷
t pins 指套收在糖盒
t sugar 糖罐摆在
t nuts 针线盒里装的是坚果
t sachet 孩子的手帕 毛巾叠得
t cloth 用湿布盖着 盖着湿布
t wood 杯子都有一圈防滑 竹节锯下来
t seven 尝酒的小杯有七只
t water 水杯都装不一样多
t spools 线轴比锅还多
t clothroll 蓝布从浅到深
t jar 茶罐的盖子 家里的罐头
t boat 写坏的信不丢
t letter 请柬写给 地图折的地方
t ice 猫睡的地方固定放着
t marker 小黑板擦 黑板擦带回家
t axe 斧头柄
t board 切菜板中间
t ruler 量布的木尺
t scissors 海苔剪刀有三把
t thread 绑信的细绳
t whistle 火柴盒里放的是
t candles 每根蜡烛底
t acorn 橡子帽
w fish 菜单不写 菜单用小木牌 菜单是画的
w funnels 漏斗挂在瓶子中间
w seed 种子用纸包着
w route 镜子边贴着一张路线
w pinsline 木夹子绑 晾衣夹子 木夹子依长短
w belts 绑信的小皮带
w charcoal 每天早上在石板上
t T/tea_tie 壶盖上的绳 水壶的嘴用布
t T/threadbox 针线盒里的
t T/letter 桌上放着很小的纸
t T/scorched 最焦的那条
t T/chess 棋盘
t T/patchpin 缝针比筷子粗
t T/candies 糖果罐
t T/pin_cork 针插在一块
t N/glassjar 玻璃罐里
t N/pearls 珍珠
t N/tray 每只碗都可以拿
t N/scissors 剪刀每天擦
t N/lanyard 饭盒上绑
t A/steamer 蒸笼最上面
t A/radio 三台收音机 收音机永远
t A/apples 碰伤的果子
w N/cloth2 从浅到深挂七条
w N/kites 照片夹在绳子 绳上夹着的照片 镜子边夹着剪完
w N/hookset 挂碗的钩子
w A/cloak 孩子的雨衣 雨衣从来
w A/linen 走廊最暗的那一角
w W/float_keys 钥匙挂在浮球
w W/pot 汤锅的边
w A/knots 绳头都打 绳头打的结
e F/shoes 鞋子永远朝外 一排大大小小的拖
e F/rainboots 雨靴一双
e N/brolly 修好的伞
e A/bucket 水桶按高矮排
f F/shavings 刨花从来
f N/circle 试伞的地方
""".strip().splitlines()
MATCH = [(s, k if '/' in k else 'M/'+k, token)
         for row in RULES for s,k,*words in [row.split()] for token in words]


def supplement(h, used, rows, notes, counters, api):
    from trace_seat import supplement as seat
    from trace_wall import supplement as wall
    from trace_floor import supplement as floor
    from trace_storage import supplement as storage
    for part in (seat,storage,wall,floor):
        part(h,used,rows,notes,counters,api)
    for line in notes:
        if line[3]!='待处理':
            continue
        for site,key,word in MATCH:
            if word not in line[2]:
                continue
            chosen = trace_lived.recover(h,site,key,used,rows,api)
            if chosen:
                rows.extend(chosen)
                counters.update(r[0] for r in chosen)
                line[3]='已放置局部细节'
            else:
                line[3]='待定位'
            break


def draw(key):
    k=key[2:]
    if k.startswith('seat_'):
        import trace_seat
        return trace_seat.draw(key)
    if k.startswith('storage_'):
        import trace_storage
        return trace_storage.draw(key)
    if k.startswith('wall_'):
        import trace_wall
        return trace_wall.draw(key)
    if k.startswith('floor_'):
        import trace_floor
        return trace_floor.draw(key)
    f=Frame(key=key)
    ivory='f1dfba'
    wood='93563b'
    teal='457378'
    if k in ('testlamp','night','burnt'):
        tint={'testlamp':'efaa54','night':'34567d','burnt':'d38b46'}[k]
        f.rod((0,0,0),(0,0,.021),.079,teal,.067,n=18)
        f.ball(0,0,.067,.052,teal,1,1.23,n=12)
        f.rod((0,0,.087),(0,0,.27),.009,GOLD)
        f.ball(0,0,.193,.04,'fff6be',1,1.21,n=12)
        f.rod((0,0,.164),(0,0,.274),.095,tint,.054,n=18)
        for z,r in ((.164,.095),(.274,.054)):
            ring(f,0,0,z,r,ivory,wire=.003)
        for i in range(6):
            a=i*tau/6
            f.rod((.095*cos(a),.095*sin(a),.164),(.054*cos(a),.054*sin(a),.274),.002,GOLD)
        if k=='burnt':
            f.ball(.025,-.072,.216,.013,INK,.46,.84)
    elif k in ('spoons','purple','smooth','axe','ruler','board'):
        if k=='board':
            f.b(0,0,.012,.262,.18,.024,'bc8051')
            for i in range(11):
                f.b(-.04+.008*i,.013*cos(i),.024,.042+.012*sin(i),.002,.001,wood,rot=.4*i)
            return
        for i in range(3 if k=='spoons' else 1):
            a=f.sub(0,(i-1)*.058 if k=='spoons' else 0,0,.06*sin(i))
            c=('be5444','9d4844','8c3f41')[i] if k=='spoons' else ('7b5077' if k=='purple' else wood)
            if k=='ruler':
                for j,r in enumerate((.028,.021,.026)):
                    a.b((j-1)*.105,0,.005,.105,r,.01,'cb9559')
                for j in range(30):
                    a.b((j-15)*.01,.006,.0105,.0015,.008 if j%5==0 else .004,.001,INK)
            else:
                a.rod((-.13,0,.009),(.062,0,.009),.008,c,.011,n=10)
                a.rod((-.093,0,.009),(-.054,0,.009),.01,ivory if k=='axe' else shade(c,1.34))
                if k=='axe':
                    a.b(.071,.018,.012,.065,.087,.021,'677579')
                    a.b(.071,.064,.012,.073,.008,.013,'c3c8bd')
                else:
                    a.ball(.081,0,.01,.038,c,.68,.28,n=10)
                    a.ball(.084,0,.017,.027,shade(c,.74),.64,.18,n=10)
    elif k in ('tray','coin','last','empty','ginger','acorn'):
        f.rod((0,0,0),(0,0,.018),.081,wood if k=='tray' else teal,.102,n=20)
        ring(f,0,0,.022,.098,GOLD,wire=.005)
        if k=='coin':
            for j in range(3):
                f.rod((.019*j,.012*j,.02+.003*j),(.019*j,.012*j,.023+.003*j),.017,GOLD,n=12)
            ring(f,.038,.024,.027,.01,ivory,wire=.001)
        if k=='last':
            f.ball(.024,-.02,.04,.024,'dfa346',n=10)
        if k=='acorn':
            vessel(f,0,0,wood,.052)
        if k=='ginger':
            f.ball(0,0,.048,.068,'a74435',1,.57,n=16)
            for j in range(15):
                a=2.4*j
                r=.013*(j**.5)
                f.ball(r*sin(a),r*cos(a),.083,.009,('ee6461','c9384a','e78f6c')[j%3],n=7)
    elif k in ('clock','clock3','clock4'):
        n=int(k[-1]) if k[-1].isdigit() else 2
        for j in range(n):
            a=f.sub((j-(n-1)*.5)*.128,.016*cos(j),0,.09*sin(j))
            a.rod((0,.025,.068),(0,-.025,.068),.058,CLOTH[j],n=24)
            a.rod((0,-.025,.068),(0,-.028,.068),.05,ivory,n=24)
            for x in [-.034,.034]:
                a.ball(x,0,.126,.021,GOLD,1,.68,n=8)
                a.rod((x,0,0),(x*.68,0,.032),.006,INK)
            for theta,r in [(0,.041),((3 if k=='clock' else (j+1)*2)*tau/12,.029)]:
                a.rod((0,-.031,.068),(r*sin(theta),-.031,.068+r*cos(theta)),.003,INK)
    elif k in ('fish','funnels','seed','route','belts','pinsline','charcoal'):
        f.b(0,.015,.108,.49,.024,.031,wood)
        if k in ('fish','route','charcoal'):
            f.b(0,.032,-.016,.437,.019,.237,dict(fish='be7647',route=ivory,charcoal='49565a')[k])
            if k=='fish':
                f.ball(.019,.044,-.014,.104,'d6e4c9',.078,.45,n=12)
                f.tri((-.058,.052,-.014),(-.139,.052,-.062),(-.133,.052,.044),'d6e4c9')
                f.ball(.083,.054,-.002,.008,INK,.52,1.)
                for i in range(3):
                    x=i*.027-.026
                    f.rod((x,.055,-.038),(x+.011,.055,.011),.004,teal)
            if k=='route':
                pts=[(-.18,.05),(-.11,-.04),(-.06,-.04),(.022,.031),(.14,-.083)]
                for a,b in zip(pts,pts[1:]):
                    f.rod((a[0],.045,a[1]),(b[0],.045,b[1]),.003,INK)
                    f.ball(b[0],.046,b[1],.008,CLOTH[0],.5,1)
            if k=='charcoal':
                for j in range(21):
                    f.b((j-10)*.016,.043,-.014,.002,.003,.063+.02*sin(j),ivory)
        else:
            n=3 if k=='funnels' else 6
            for j in range(n):
                x=.40*(j/(n-1)-.5)
                f.rod((x,.02,.11),(x,.05,.107),.005,GOLD)
                if k=='funnels':
                    f.rod((x,.052,.111),(x,.052,.054),.007,'879493')
                    f.rod((x,.052,.055),(x,.052,-.033-j*.014),.011,'adbcbb',.031+.008*j,n=12)
                elif k=='belts':
                    ring(f,x,.047,-.012,.022,shade(wood,.78+.07*j),True,.006,5.4)
                elif k=='pinsline':
                    f.b(x,.052,.082,.016,.015,.061+.008*j,ivory)
                    f.b(x,.052,.081,.021,.017,.012,'de8582')
                else:
                    f.b(x,.052,.043,.059,.018,.09,ivory)
                    f.ball(x,.064,.038,.011,CLOTH[j],.4,1.4)
    elif k in ('clothroll','spools','thread','ice','sachet'):
        if k=='sachet':
            for i in range(4):
                f.b(.004*sin(i),0,.011+.021*i,.166,.112,.022,CLOTH[i],rot=.04*cos(i))
            return
        if k=='ice':
            f.b(.028,0,.012,.103,.192,.024,'89afb4',rot=.19)
            f.ball(-.059,0,.042,.043,'89afb4',n=12)
            f.rod((-.09,-.12,.036),(.058,.046,.05),.003,wood)
            return
        n=5 if k!='thread' else 2
        for i in range(n):
            if k=='clothroll' and i==2:
                continue
            x=.067*(i-(n-1)*.5)
            z=.12 if k=='clothroll' else .068
            c=shade('517687',1.56-.24*i) if k=='clothroll' else (CLOTH[i] if k=='spools' else 'd9b97c')
            f.rod((x,0,0),(x,0,z),.027,c,n=14)
            f.rod((x,0,z),(x,0,z+.006),.015,ivory,n=12)
            for j in range(4):
                ring(f,x,0,.009+.012*j,.027,shade(c,1.17),wire=.0015)
    elif k in ('dye','salt','paste','orange','sapling','sticks','eggplant'):
        vessel(f,0,0,'b66f50' if k in ('sticks','sapling','eggplant') else teal,.086,True)
        if k in ('dye','paste','salt'):
            for j in range(3):
                ring(f,0,0,.051+.008*j,.075+.004*j,'7e4736' if k=='dye' else ivory,wire=.002)
            f.ball(.012,0,.077,.06,ivory if k!='dye' else '924534',1,.2)
        else:
            f.ball(0,0,.078,.078,'69432f',1,.2)
            for i in range(7):
                x=.055*cos(i*2.4)
                y=.049*sin(i*2.4)
                f.rod((.42*x,.42*y,.074),(x,y,.201+.035*cos(i)),.003,'695339' if k=='orange' else '62925d')
                if k!='orange':
                    for j in range(2):
                        f.ball(x,y,.143+j*.039,.023,'669d58' if j else '428251',.69,1.31,n=8)
                if k=='sapling':
                    ring(f,x*.8,y*.8,.145,.008,CLOTH[i],wire=.003)
            if k=='sticks':
                f.b(.045,.031,.17,.021,.006,.203,ivory)
                f.ball(.045,.024,.25,.009,CLOTH[0],.4,1.)
    elif k in ('soap','light','rods','jar','candles','pens','scissors','water','wood','seven'):
        n=7 if k=='seven' else (2 if k in ('rods','soap','wood') else 3)
        for i in range(n):
            x=(i-(n-1)*.5)*(.056 if n==7 else .089)
            a=f.sub(x,.008*sin(i+1),0,.1*sin(i))
            if k=='soap':
                a.b(0,0,.013,.076,.051,.026,ivory)
                a.b(.006,0,.03,.052,.036,.008,'ecac84')
            elif k=='light':
                a.rod((0,-.084,.032),(0,.061,.032),.018,CLOTH[i],n=10)
                a.rod((0,-.059,.032),(0,-.095,.032),.018,INK,.032,n=12)
                a.rod((0,-.095,.032),(0,-.097,.032),.026,ivory,n=12)
            elif k=='candles':
                a.rod((0,0,0),(0,0,.105-.02*i),.025,ivory,n=12)
                a.rod((0,0,.105-.02*i),(0,0,.117-.02*i),.002,INK)
                a.ball(.003,-.024,.022,.007,'cfae7b',.3,1.4)
            elif k=='scissors':
                for j in (-1,1):
                    ring(a,.017*j,-.052,.006,.014,teal,wire=.003)
                    a.rod((.016*j,-.043,.006),(-.013*j,.064+.018*i,.006),.005,'a2acb1',.001)
                a.ball(0,0,.008,.006,GOLD)
            elif k in ('rods','pens'):
                a.rod((0,0,0),(0,0,.076),.031,teal,n=12)
                for j in range(5):
                    a.rod((.009*sin(j),.01*cos(j),.075),(.028*sin(j),.026*cos(j),.143+.021*sin(j)),.0035,ivory if k=='rods' else CLOTH[j])
            elif k=='jar':
                a.rod((0,0,0),(0,0,.092),.039,teal,n=12)
                a.rod((0,0,.092),(0,0,.104),.04,GOLD,n=12)
                a.ball(0,0,.11,.01,wood)
            else:
                r=.023 if k=='seven' else .04
                a.rod((0,0,0),(0,0,.071),r*.8,ivory,r,n=14)
                a.rod((0,0,.071),(0,0,.072),r*.87,'7e6960' if k!='water' else shade('5690ac',.64+i*.23),n=14)
                ring(a,0,0,.065,r,wood if k=='wood' else teal,wire=.004)
    elif k in ('boat','cuts','records','dust','wet','letter','marker'):
        if k=='boat':
            for j in [-1,1]:
                f.q((-.105,0,.05),(-.052,j*.025,0),(.052,j*.025,0),(.105,0,.05),ivory)
                f.tri((-.05,j*.025,.018),(.05,j*.025,.018),(0,0,.091),'f4eacb')
        elif k=='marker':
            f.b(0,0,.016,.123,.052,.032,teal)
            f.b(0,0,.037,.123,.052,.015,'eadbb6')
        elif k in ('cuts','letter'):
            for i in range(6):
                a=f.sub(.047*sin(3*i),.047*cos(i),.003*i,.2*i)
                a.b(0,0,.002,.067,.084,.003,shade(ivory,.91+.018*i))
                if k=='letter':
                    a.b(.01,0,.004,.045,.007,.002,'b07653',rot=.47*i)
        else:
            for i in range(3):
                a=f.sub(.007*sin(i),0,.034*i,.055*sin(i))
                a.b(0,0,.017,.128,.169,.033,ivory)
                a.b(0,0,.032,.135,.175,.005,CLOTH[i])
                a.b(-.066,0,.017,.009,.175,.033,CLOTH[i])
                if k=='dust':
                    a.b(0,0,.035,.129,.171,.002,'b4a491')
                if k=='wet':
                    for j in range(4):
                        a.b(.064,j*.034-.062,.011,.004,.021,.014,'9d805c')
    elif k in ('pins','nuts','sugar','keys','buttons','cloth','whistle'):
        f.rod((0,0,0),(0,0,.062),.054,teal,.06,n=16)
        ring(f,0,0,.063,.06,GOLD)
        if k=='cloth':
            f.b(0,0,.07,.137,.131,.013,ivory,rot=.31)
        elif k=='keys':
            ring(f,0,0,.076,.024,GOLD)
            for i in (-1,1):
                f.b(i*.017,-.032,.075,.008,.048,.006,GOLD)
                f.b(i*.021,-.05,.075,.017,.008,.006,GOLD)
        else:
            for i in range(15):
                x,y=.041*cos(i*2.4),.041*sin(i*2.4)
                c=dict(pins=GOLD,nuts='ad6743',sugar=ivory,buttons=CLOTH[i%8],whistle=ivory)[k]
                if k=='whistle':
                    f.rod((x,y,.06),(x,y,.09+.014*cos(i)),.002,c)
                else:
                    f.ball(x,y,.067+.006*sin(i),.012,c,1,.38 if k=='buttons' else 1.,n=7)
    else:
        raise KeyError(key)
