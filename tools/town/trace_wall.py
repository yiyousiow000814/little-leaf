"""Wall-mounted and window-reveal details. All distances are house-local metres.

These rules depict the visible object only. Neither the interaction nor the text
of a story is inferred. Doors can move, so never glue a static knob to a leaf.
"""
from math import cos, sin, pi, tau

from mesh import Frame, shade
from trace_models import ring, vessel, CLOTH, GOLD, INK


# Site, object, distinctive fragments from the brief. No matching on an ID.
RULES = """
p brine 木柱子靠酱缸
p bright 柱子被绳子磨 柱子上有一圈亮 柱子上一圈一圈的浅沟
p height 身高和翅膀的宽
p tally 柱子上刻着横线 柱子上刻着每一年 柱子上还有当年量木头 小杉树每年量一次
p red 柱子上还缠着一段红绳
g blackout 窗帘比别人家厚 窗帘是三层的 窗帘很厚 窗上挂着厚布
g clipped 窗帘左边短
g mismatched 没有两块一样的窗帘
g parted 窗帘从来不拉
g sail 做成了窗帘
g boards 卧室的木窗板
g twine 绳头绑成小动物
g knots 绳头打成各种结
g strings 弦挂在窗边
g mushrooms 窗绳上挂着一串
g shells 窗边那串贝壳帘
g sample 窗口挂着一小块布
g darkroom 窗上贴着黑纸
g wedge 窗框用一根木楔
g gauge 窗框上有一条一条的铅笔线
g ice 窗子永远是雾 窗上全是雾
g stained 窗玻璃六种颜色
g cans 窗外挂着一排铁罐
g puncture 窗子上开了一个小门 窗边留了一个小洞
g curtain 窗帘是厚叶子
g thimble 顶针磨穿了三只
l wire 铁丝头弯成小动物
l figures 窗台上一排木头小动物
l claw 窗台上一排爪印
l coins 硬币照大小排
l straw 学生送的麦秆
l towels 窗台上晾着一排豆腐布 窗台晾着一排洗干净
l moss 窗台上每个人养一小盆苔 窗台上养着从垃圾
l sweet 窗台上一碗冻柿子
l cup 窗边一只杯子
l rods 窗台上一排小擀面
l cars 窗边摆着一列自己刻
l shine 窗台被碗底磨出
l boats 稿纸折成一排纸船
l leaf 窗边一片叶子 窗台上压着一片画
l peel 苹果皮晒在窗台
l stone 窗台上一排小石 窗边一排小石 窗台上最圆
l wick 哑掉的铃排在窗边
l handbell 一只摇铃放在窗台
l clay 猫脚印，单独留在窗台
l stub 窗口压着三十年前
l faded 靠窗的书晒得比较淡 窗边一本写满天气
l grass 窗台上总有一盆
l long 窗边一只没有指针
l flag 窗边那面小旗
g egg 一枚鸡蛋放在小网
w bamboo 竹片削成一捆
w sheet 谱，墙上贴了三个版本
w hooks 靠墙的位子挂 墙上的钩子多一排
w knives 门后挂着给每个孩子
w cups 杯子是自己带来的 墙上一排茶碗
w mountain 墙上一片水汽印
w stars 墙上和天花都是小星星
w dust 旁边的墙有一圈粉 浴室的墙有一圈灰
w fans 扇面没有画完
w lute 挂着一把没有弦
w irons 墙上挂着接铆钉
w hourglass 墙洞里放着一只沙漏
w bend 墙上一条弯木头
b yellow 墙上一块烟熏 灶边的墙被热气
w green 墙上就有一个淡绿
w line 地下那条水道 潮水的线从 用炭画着一条路
w prints 孩子的手印抹 墙上有一圈手掌 墙上按着几个
w grid 墙上钉着一张画，只有方格
w pans 拴绳的木桩
w blanket 墙上包着旧毛毯
w bows 墙上一排弓
w scar 墙上有一把钥匙
b burn 炉口的墙黑了一圈
b cloud 大锅后面的墙熏成
w pump 墙上挂着的打气筒
w brush 墙上挂着四把刷子
w saw 墙上一把断过的锯
w spoons 墙上挂着三把木勺
w hat 门后挂着两顶
w ladles 墙上一排木勺
w instruments 墙上一排琴
w strands 墙上六只钩子
w leaves 墙上钉着每年第一片 墙上每一片叶子
w heightrule 墙上量身高 墙上一道一道的刻痕 墙上有一道量身高 墙上有一排小孩 墙上有两排刻痕 墙上有一排量身高
w marks 墙上一道一道水印 墙上都画着一条线
w grain 墙上还留着麦子
w jars 订货单，画的是缸
w fish 墙上画着今天有哪几种鱼
w buckets 墙上一排水桶
w clock 墙上的钟旁边画
w sticks 墙上一排旧登山杖 门后挂着七根
w chime 墙上挂着一只小铃 一面墙全是旧铃 墙上挂着一只旧铃
w chimes 只挂着几只不同大小的铃 墙上一排铃 墙上一排旧驼铃 墙上一排小铃
w needles 墙上一排客人留下的筷子
w maps 墙上挂着一张手画的草原图
w wind 墙上的风速表
w dustline 墙上一条粉笔线
w nail 墙上还留着挂长枪
w oars 一排旧梭子挂在墙
w spanners 墙上画着每把工具 墙上的工具画了轮廓
w rope 灶边挂着一只铅锤
w frame 一整排木纹拓片
w sweater 墙上挂着全港每家毛衣
j hands 门框上有黏黏的
j paint 门框上试过的颜色
j ruler 门框上刻着 门框上两排刻痕
j powder 门框上有一层擦不掉
j tape 门框上夹着一把卷尺
j gloss 门框两边有牛
d bell 门上有个小铃 铃铛系在门 一只怎么修都不响
d knot 新的结挂在门上
d plug 耳塞用软木塞
c tackle 天花板挂着的鱼竿
c snags 勾着三段断掉
c cloud 天花板上有一小块 天花黑成一条
c purple 天花板有一点紫
c ivory 蒸笼上面的天花板 梁上总有一层白
c hang 天花板的钩子
c kite 天花板上有一只风筝
c parasol 梁上挂着一把没有人 天花板下吊着一把补了
c pulley 横梁上挂着一只旧滑轮
c herbs 梁上挂着的草药 从天花板垂下来的草
r umbrellas 屋檐下倒挂着十几把
r cranes 檐下有一串纸鹤
r nails 屋檐下的钉子
"""
RULES = [(s,k,tuple(tokens)) for line in RULES.strip().splitlines()
         for s,k,*tokens in [line.split()]]
WOOD='885238'
OAK='bd8953'
IVORY='f7e6be'
STEEL='697880'
PALE='98b7bb'
JADE='426c69'
CORK='c49660'


def bell(f,x,y,z,r):
    ring(f,x,y,z+r*.72,r*.28,GOLD,True,wire=r*.086)
    f.rod((x,y,z-r*.74),(x,y,z+r*.52),r,GOLD,.47*r,n=12)
    ring(f,x,y,z-r*.74,r,'e8ba6a',wire=r*.077)
    f.ball(x,y,z-r*.79,.24*r,INK)


def hands(f,x,z,s,c):
    f.ball(x,.004,z,.034*s,c,.062,1.15,n=9)
    for i in range(5):
        a=i-2
        f.rod((x+.012*a*s,.004,z+.017*s),(x+.018*a*s,.004,z+(.078-.011*a*a)*s),
              .007*s,c,.005*s,n=5)


def curtain(f,k):
    # Linen with folds of varying depth, lift on one side, a sewn hem.
    for sign in (-1,1):
        c=CLOTH[2 if sign<0 else 5] if k=='mismatched' else {
            'blackout':'47465d','clipped':'a05b49','sail':'c7b38c',
            'sample':PALE, 'parted':'aac0c1','curtain':'78935b'}.get(k,'d3ae76')
        off=.17 if k=='parted' else .002
        def point(t,u):
            cut=.18+.05*sin(t*11) if k=='clipped' and sign<0 else 0.
            x=sign*(off+(.304-off)*t+.03*sin(pi*u)*(1.-t))
            return x,.052+.022*sin(25*t+u*.43),.647-u*(.60-cut+.012*cos(t*21))
        for i in range(32):
            a,b=i/32,(i+1)/32
            for u,v in ((0,.09),(.09,.93),(.93,.97),(.97,1)):
                f.q(point(a,u),point(b,u),point(b,v),point(a,v),
                    shade(c,.89+.106*sin(i*.79)) if v!=.97 else IVORY)
        if k=='blackout':
            for j in range(2):f.b(sign*.151,.008+j*.013,.36,.3,.006,.593,('62536a','524256')[j])
        if k=='sail':
            for i in range(8):f.b(sign*.238,.079,.135+.027*i,.022,.002,.005,WOOD)
    f.rod((-.334,.05,.661),(.334,.05,.661),.012,WOOD,n=8)


def small_figure(f,c,twine=False):
    # A tiny bent-wire rabbit, or its painted and carved counterpart.
    if twine:
        ring(f,0,0,.061,.048,c,True)
        ring(f,.049,0,.119,.029,c,True)
        for x in (.021,.04):ring(f,x,0,.174,.011,c,True,ratio=2.84)
        ring(f,-.054,0,.062,.014,c,True)
    else:
        f.ball(0,0,.057,.054,c,.62,.82,n=10)
        f.ball(.051,0,.093,.038,c,.84,1.02,n=9)
        for j in (-1,1):
            f.rod((.035,j*.015,.114),(.019,j*.019,.181),.012,c,.006,n=8)
            f.ball(.067,j*.028,.101,.005,INK)
            f.ball(j*.031,0,.017,.02,c,1.15,.82)
        f.ball(-.058,0,.063,.018,IVORY)


def ledge(f,k):
    if k in ('wire','figures','straw'):
        for j in range(3):
            q=f.sub((j-1)*.19,0,0,.26*sin(3*j+1))
            if k=='straw':
                q.rod((0,0,.033),(0,0,.16),.024,CORK,.014)
                q.rod((-.05,0,.108),(.05,0,.108),.009,CORK)
                q.ball(0,0,.174,.027,OAK)
                ring(q,0,0,.071,.021,CLOTH[j])
                for s in [-1,1]:q.rod((0,0,.055),(s*.017,0,.006),.01,CORK)
            else:small_figure(q,(WOOD,OAK,CORK)[j],k=='wire')
    elif k in ('claw','clay'):
        for j in range(5):
            q=f.sub(.121*(j-2),.028*sin(j*2),0,.22*cos(j))
            if k=='claw':
                for i in (-1,0,1):q.rod((0,.022,.003),(i*.017,-.015,.003),.0035,WOOD)
            else:
                q.b(0,0,.016,.114,.108,.032,'b86e4e')
                q.ball(0,0,.033,.017,WOOD,1.,.15)
                for i in (-1,0,1):q.ball(.018*i,.021,.033,.007,WOOD,1.,.18)
    elif k in ('coins','peel','stone','leaf','shine'):
        if k=='shine':ring(f,0,0,.004,.071,'af895d',wire=.006)
        if k=='leaf':
            f.rod((-.092,0,.004),(.092,0,.004),.003,OAK)
            for i in range(12):
                f.rod((i*.012-.067,0,.006),(i*.012-.028,.049*sin(i*.27),.006),.007,'768c44')
        if k=='peel':
            for i in range(35):
                def pt(j):return .049*cos(j*.33)+j*.003,.052*sin(j*.33),.009+j*.0011
                f.rod(pt(i),pt(i+1),.008,'b94b39',n=5)
        for j in range(9):
            x=(j-4)*.057
            r=.015+.0016*j
            if k=='stone':f.ball(x,.027*sin(j),r*.62,r,shade(STEEL,.87+.19*sin(j)),.81,.69,n=9)
            if k=='coins':f.rod((x,0,0),(x,0,.006),r,GOLD,n=12)
    elif k in ('wick','handbell'):
        if k=='handbell':
            bell(f,0,0,.048,.06)
            f.rod((0,0,.058),(0,0,.171),.014,WOOD)
            ring(f,0,0,.174,.025,CORK,True)
        else:
            for j in range(5):bell(f,.126*(j-2),0,.045,.054)
    elif k in ('moss','grass'):
        for j in range(-1,2):
            x=j*.161
            vessel(f,x,0,CLOTH[j+3],.067)
            for i in range(9):
                a=i*tau/9
                if k=='grass':f.rod((x,0,.051),(x+.062*cos(a),.061*sin(a),.17+.05*sin(3*a)),.011,'799e4e',.001)
                else:f.ball(x+.031*cos(a),.035*sin(a),.071,.025,shade('88a046',1+sin(a)*.12))
    elif k in ('sweet','cup'):
        vessel(f,0,0,'9ebec9',.091 if k=='sweet' else .051)
        if k=='sweet':
            for i in range(4):f.ball(.044*sin(i*pi/2),.043*cos(i*pi/2),.095,.039,'df782e')
            f.rod((.035,0,.069),(.111,0,.193),.008,WOOD)
        else:ring(f,.055,0,.028,.021,'9ebec9',True)
    elif k=='towels':
        for i in range(4):
            for j in range(3):f.b((i-1.5)*.147,0,.009+j*.016,.133,.156,.016,shade(IVORY,1-.028*j),rot=.013*sin(i+j))
    elif k=='rods':
        for j in range(4):
            r=.1+.041*j;y=(j-1.5)*.046
            f.rod((-r,y,.016),(r,y,.016),.012,WOOD)
            f.rod((-.74*r,y,.021),(.74*r,y,.021),.021,CORK,n=10)
    elif k=='cars':
        for i in range(-1,2):
            x=i*.189
            f.b(x,0,.051,.161,.086,.047,OAK)
            f.b(x+.018,0,.095,.087,.073,.044,CLOTH[i+2])
            for j in (-1,1):
                for t in (-1,1):f.rod((x+.048*j,t*.039,.024),(x+.048*j,t*.056,.024),.024,WOOD,n=10)
    elif k=='boats':
        for j in (-1,0,1):
            for side in (-1,1):
                f.q((.2*j-.086,0,.052),(.2*j-.056,side*.022,0),(.2*j+.056,side*.022,0),(.2*j+.086,0,.052),IVORY)
                f.tri((.2*j-.044,side*.022,.002),(.2*j+.044,side*.022,.002),(.2*j,0,.098),'c4b390')
    elif k=='faded':
        for j in range(3):f.b(0,0,.016+j*.032,.168,.117,.032,shade(CLOTH[j],1.29),rot=.11*j)
    elif k=='long':
        f.b(0,0,.013,.11,.06,.026,WOOD)
        clock(f.sub(0,0,.109),False)
    elif k=='flag':
        f.b(0,0,.013,.066,.066,.026,WOOD)
        f.rod((0,0,0),(0,0,.39),.006,WOOD)
        f.tri((0,0,.38),(0,0,.23),(.21,.021,.29),CLOTH[0])
    elif k=='stub':
        f.b(0,0,.003,.083,.04,.005,CORK)
        f.ball(.022,0,.006,.012,WOOD,1.,.1)
    else:raise KeyError(k)


def clock(f,hands=True):
    f.rod((0,.001,0),(0,.032,0),.099,WOOD,n=24)
    f.rod((0,.032,0),(0,.035,0),.082,IVORY,n=24)
    for i in range(12):f.ball(.07*cos(i*pi/6),.037,.07*sin(i*pi/6),.004,INK)
    if hands:
        f.rod((0,.039,0),(.037,.039,.03),.005,INK)
        f.rod((0,.039,0),(-.064,.039,-.015),.004,INK)
        f.rod((-.1,.038,.007),(-.054,.038,.007),.003,CLOTH[0])

def glass(f,k):
    if k in ('blackout','clipped','sail','mismatched','parted','sample','curtain'):
        curtain(f,k)
    elif k=='boards':
        for i in range(8):f.b((i-3.5)*.076,.021,.37,.074,.037,.73,shade(OAK,.92+.07*sin(i)))
        for x in (-.152,.152):
            for z in (.136,.59):f.b(x,.055,z,.285,.032,.049,WOOD)
    elif k in ('twine','knots','strings','mushrooms','shells','cans','egg'):
        f.rod((-.303,.025,.612),(.303,.025,.612),.009,WOOD)
        for j in range(-2,3):
            x=j*.115
            if k=='egg' and j:continue
            h=.13+.066*cos(j*2)
            f.rod((x,.025,.61),(x,.025,h),.0028,INK)
            if k=='twine':small_figure(f.sub(x,.025,h-.161),OAK,True)
            if k=='knots':
                for i in range(j+3):ring(f,x+.014*cos(i*2),.024+i*.004,h+.013*i,.027,CLOTH[j+3],True)
            if k=='strings':f.ball(x,.025,h,.018,GOLD)
            if k=='mushrooms':
                for i in range(5):
                    z=h+i*.078
                    f.rod((x,.03,z),(x,.023,z+.059),.011,IVORY)
                    f.ball(x,.028,z+.054,.04,shade(WOOD,1+.28*sin(i+j)),.85,.54)
            if k=='shells':
                for i in range(7):
                    if (i,j) not in ((3,0),(4,0),(2,1)):f.ball(x,.027,h+i*.056,.021,IVORY,.38,1.4)
            if k=='cans':vessel(f.sub(x,.026,h-.04),0,0,STEEL,.047)
            if k=='egg':
                f.ball(0,.03,h,.044,IVORY,.93,1.33)
                for x1 in (-.038,0,.038):f.rod((x1,.05,h-.05),(0,.03,h+.06),.002,WOOD)
    elif k=='darkroom':
        for i in range(36):
            def p(j,t):
                a=j*tau/36
                r=.109 if t else .288/max(abs(cos(a)),abs(sin(a)))
                return r*cos(a),.011,.302+r*sin(a)
            f.q(p(i,0),p(i+1,0),p(i+1,1),p(i,1),'282732')
    elif k in ('wedge','thimble','gauge'):
        if k=='wedge':f.tri((-.28,0,0),(-.28,.064,.07),(-.098,.064,0),WOOD)
        elif k=='thimble':
            for x in [-.186,0,.186]:f.rod((x,.008,0),(x,.008,.049),.022,STEEL,.017,n=10)
        else:
            for j in range(9):f.b(-.256,.012,.19+.032*j,.044,.005,.004,INK)
    elif k=='ice':
        for i in range(-16,17):
            f.ball(i*.017,.006,.054,.026,'d1e6ed',.09,2.3+.64*cos(i),n=8)
    elif k=='stained':
        for i in range(6):f.b((i-2.5)*.094,.006,.097,.091,.009,.19,CLOTH[i])
    elif k=='puncture':
        f.b(0,.015,.046,.122,.023,.084,OAK)
        ring(f,0,.029,.046,.029,GOLD,True)
        f.ball(0,.028,.046,.025,INK,.11,1.)
    else:raise KeyError(k)


def rack(f,k):
    count=dict(brush=4,spoons=3,hat=2,sticks=7,strands=6,chime=1,lute=1).get(k,5)
    length=min(.725,count*.171)
    f.b(0,.018,.109,length,.035,.052,WOOD)
    for i in range(count):
        x=(i-(count-1)/2)*length/count
        f.rod((x,0,.105),(x,.078,.12),.009,GOLD)
        if k=='hooks':continue
        col=CLOTH[i%8]
        h=.25+.043*i
        if k in ('chime','chimes'):bell(f,x,.066,.051,.044+.004*i)
        elif k in ('spoons','ladles','brush','sticks','needles','nail','knives','oars'):
            f.rod((x,.043,.113),(x,.043,.1-h),.011,OAK)
            if k in ('spoons','ladles'):f.ball(x,.042,.106-h,.034,WOOD,.42,1.41)
            elif k=='brush':
                f.b(x,.048,.089-h,.067,.049,.073,WOOD)
                for j in range(6):f.rod((x+.011*(j-2.5),.064,.07-h),(x+.011*(j-2.5),.115,.047-h),.005,CORK)
            elif k=='knives':f.b(x,.043,-.064,.047,.011,.184,STEEL)
            elif k=='oars':f.ball(x,.047,-.042,.036,OAK,.51,4.)
            elif k=='needles':f.rod((x+.014,.043,.107),(x+.023,.043,.1-h),.006,OAK)
            elif k=='sticks':ring(f,x,.061,.085,.035,col,True,ratio=1.52)
            else:f.ball(x,.048,.1-h,.019,WOOD)
        elif k in ('lute','instruments'):
            f.rod((x,.047,.157),(x,.063,-.187),.021,WOOD)
            f.ball(x,.062,-.191,.068,OAK,.56,1.49)
            f.ball(x,.1,-.172,.024,INK,.18,1.)
            for n in (-1,1):f.b(x+.021*n,.047,.135,.019,.013,.022,GOLD)
        elif k in ('cups','buckets','irons'):
            vessel(f.sub(x,.068,-.026),0,0,col if k=='cups' else STEEL,.059-.004*(i%3))
            ring(f,x,.066,.07,.049,STEEL,True)
        elif k=='strands':
            for j in range(3):ring(f,x+.009*j,.049+j*.006,-.038,.039,col,True,ratio=4.1)
        elif k=='pans':
            f.rod((x,.055,.11),(x,.055,-.023),.011,WOOD)
            f.rod((x,.024,-.063),(x,.08,-.063),.063,INK,n=12)
        elif k=='hat':
            f.rod((x,.046,.065),(x,.053,.065),.084,CORK,n=16)
            f.rod((x,.053,.065),(x,.107,.065),.053,OAK,.039,n=12)
        elif k=='bows':
            f.rod((x,.054,.12),(x,.054,.12-h),.002,INK)
            for j in range(12):
                def pt(j):return x+.068*sin(j*pi/12),.049,.12-j*h/12
                f.rod(pt(j),pt(j+1),.009,OAK)
        else:raise KeyError(k)


def panel(f,k):
    if k in ('sheet','fans','sweater','frame','fish','leaves','jars','maps','grid','spanners'):
        for i in range(3 if k in ('sheet','sweater','frame','jars','fish','fans') else 1):
            x=(i-1)*.215 if k in ('sheet','sweater','frame','jars','fish','fans') else 0
            if k=='fans':
                for j in range(13):
                    a=(j-6)*.138
                    f.rod((x,.013,-.055),(x+.123*sin(a),.018,.123*cos(a)-.055),.004,WOOD,.009)
                continue
            if k=='leaves':
                for j in range(5):f.ball(.018*j-.044,.008,.017*j,.026,'c5662f',.24,1.43)
                f.rod((-.081,.017,-.032),(.049,.017,.08),.003,WOOD)
                continue
            w=.47 if k in ('maps','grid','spanners') else .19
            f.b(x,.007,0,w,.012,.296,IVORY if k!='fish' else OAK)
            f.ball(x,.017,.136,.008,GOLD)
            if k=='sheet':
                # Staves only, no text or playable notation.
                for j in range(5):f.b(x,.016,.064-.013*j,.146,.003,.002,WOOD)
            if k=='fish':
                f.ball(x,.027,0,.051,(JADE,STEEL,INK)[i],.21,.52)
                f.tri((x-.036,.027,0),(x-.071,.027,.022),(x-.071,.027,-.022),JADE)
                f.ball(x+.028,.038,.006,.004,IVORY)
            if k=='maps':
                for j in (-1,0,1):ring(f,j*.121,.018,.062*sin(4*j),.036,JADE,True)
            if k=='frame':
                for j in range(5):ring(f,x,.017,0,.014+j*.013,WOOD,True,.002,1.22+i*.19)
            if k=='jars':
                f.ball(x,.02,0,.055,WOOD,.081,1.12)
                f.b(x,.019,.052,.073,.005,.021,WOOD)
            if k=='sweater':
                for j in range(9):f.b(x,.016,.102-.026*j,.162,.009,.022,CLOTH[(i+j//2)%8])
            if k=='grid':
                for j in range(-3,4):
                    f.b(0,.017,.036*j,.36,.004,.003,INK)
                    f.b(.059*j,.017,0,.003,.004,.22,INK)
            if k=='spanners':
                for j in range(-1,2):
                    col=STEEL if j else OAK
                    f.b(j*.127,.022,0,.022,.012,.153,col)
                    ring(f,j*.127,.022,.079,.036,col,True)
    elif k in ('bend','line','dustline'):
        for i in range(20):
            def pt(i):
                t=i/20
                return (t-.5)*.725,.027,.09*(sin(10*t) if k=='line' else sin(pi*t) if k=='bend' else 0.)
            f.rod(pt(i),pt(i+1),.021 if k=='bend' else .005,WOOD if k!='dustline' else IVORY)
    elif k=='prints':
        for i in (-1,0,1):hands(f,.164*i,.033*i,1+.21*i,OAK)
    elif k in ('heightrule','marks','grain'):
        for i in range(12):
            f.b(0,.005,-.331+.052*i,.162+.078*cos(i),.007,.004,WOOD)
            if k=='heightrule':f.b(.201,.003,-.242+.05*i,.062,.005,.005,INK)
    elif k in ('mountain','dust','yellow','cloud','burn','green'):
        col=dict(mountain='b4aca1',dust='ddcbb4',yellow='ba8e59',cloud='85604a',burn='62504b',green='839565')[k]
        if k in ('green','dust','burn'):ring(f,0,.005,0,.203,col,True,.011)
        else:
            for i in range(-5,6):
                f.ball(.051*i,0,.043*cos(i),.076,shade(col,1+.05*sin(i)),.045,1.41-.13*abs(i),n=9)
    elif k in ('wind','clock'):
        clock(f)
        if k=='wind':bell(f,.144,.041,.025,.05)
    elif k=='saw':
        f.b(0,.02,0,.457,.016,.078,STEEL)
        for i in range(16):
            x=i*.025-.208
            if i!=8:f.tri((x,.022,-.039),(x+.022,.022,-.039),(x+.016,.022,-.064),STEEL)
        ring(f,.256,.022,.004,.059,WOOD,True,.014)
    elif k=='blanket':
        for i in range(19):f.b(.036*(i-9),.023,0,.037,.033,.704,shade(JADE,.9+.13*sin(i*2)))
    elif k=='hourglass':
        f.b(0,.068,-.116,.216,.136,.018,OAK)
        for s in (-1,1):
            f.rod((0,.068,.094*s),(0,.068,0),.054,PALE,.008,n=12)
            f.b(0,.068,.104*s,.129,.121,.012,WOOD)
    elif k=='pump':
        f.rod((0,.049,0),(0,.049,-.354),.032,STEEL)
        f.rod((-.106,.049,0),(.106,.049,0),.017,WOOD)
        ring(f,.041,.065,-.176,.092,INK,True,.008,1.8)
    elif k=='scar':
        ring(f,0,.018,0,.027,GOLD,True)
        f.b(0,.017,-.07,.014,.009,.103,GOLD)
        f.b(.006,.017,-.113,.026,.011,.023,GOLD)
    elif k=='stars':
        for j in range(17):
            f.ball(.32*cos(j*2.3),.006,.254*sin(j*5.2),.012,'f9cb70',.28,1.2)
    elif k=='rope':
        f.rod((0,.035,0),(0,.035,-.365),.003,INK)
        f.rod((0,.035,-.34),(0,.035,-.419),.023,STEEL,.001)
    else:rack(f,k)

def overhead(f,k):
    if k in ('umbrellas','parasol'):
        many=k=='umbrellas'
        n=12 if many else 1
        span=n*.157
        f.b(0,.017,0,span+.094,.072,.048,WOOD)
        for i in range(n):
            x=(i-(n-1)/2)*.157
            length=.42+.141*(.5+.5*sin(i*7.3))
            ring(f,x,.015,-.043,.033,WOOD,True,.007)
            f.rod((x,.019,-.073),(x,.019,-length-.164),.007,WOOD)
            for j in range(10):
                def pt(j,z,r):return x+r*cos(j*tau/10),.019+r*sin(j*tau/10),z
                c=CLOTH[(i if many else j)%8]
                f.q(pt(j,-.133,.061),pt(j+1,-.133,.061),
                    pt(j+1,-length-.121,.008),pt(j,-length-.121,.008),shade(c,1-.12*(j%2)))
            ring(f,x,.019,-.233,.05,IVORY,wire=.004)
    elif k in ('tackle','snags','hang','herbs','pulley','nails','cranes'):
        f.b(0,0,0,1.06,.083,.039,WOOD)
        n={'tackle':4,'snags':3,'pulley':1}.get(k,7)
        for i in range(n):
            x=(i-(n-1)/2)*.132
            if k=='tackle':
                x=.045*(i-2)
                f.rod((x,0,0),(x,0,-.086),.004,WOOD)
                f.rod((x-.77+.096*i,0,-.086),(x+.77-.096*i,0,-.086),.01,CORK,.004)
                continue
            if k=='nails':
                f.rod((x,.011,.017),(x,-.09,.017),.008,INK if i<6 else STEEL)
                continue
            ring(f,x,0,-.03,.023,STEEL,True)
            if k=='pulley':
                f.rod((0,-.047,-.128),(0,.047,-.128),.097,OAK)
                for y in (-.05,.05):f.b(0,y,-.091,.046,.015,.136,STEEL)
            if k in ('snags','herbs','cranes'):
                z=-.182+.053*cos(3*i)
                f.rod((x,0,-.047),(x,.017,z),.003,WOOD)
                if k=='herbs':
                    for j in range(6):
                        f.rod((x,.017,z),(x+.043*sin(j),.047*cos(j),z-.114),.007,JADE,.019)
                if k=='cranes':
                    for s in (-1,1):f.tri((x-.03,0,z),(x+.03,0,z),(x,s*.069,z+.039),IVORY)
                    f.tri((x,0,z),(x+.042,0,z+.025),(x+.03,0,z-.014),IVORY)
    elif k in ('cloud','purple','ivory'):
        for i in range(-7,8):f.ball(i*.051,0,-.003,.084,dict(cloud='684438',purple='936781',ivory=IVORY)[k],1+.16*sin(i),.05)
    elif k=='kite':
        for s in [-1,1]:
            f.tri((0,0,0),(.206*s,0,-.161),(0,0,-.371),CLOTH[s+1])
        f.rod((-.21,.007,-.161),(.21,.007,-.161),.004,WOOD)
        f.rod((0,.007,0),(0,.007,-.379),.004,WOOD)
    else:raise KeyError(k)
    if k in ('umbrellas','cranes','nails'):
        for x in (-.418,.418):f.b(x,.092,-.012,.038,.204,.043,WOOD)


def column(f,k,h):
    # A planed wall post fixed to a room corner. The groove is a radius
    # change in the wood, not a bright band suspended in front of the timber.
    z=1.156
    r=.076
    y=.064
    if k=='bright':
        for a,b,r0,r1,c in ((0,z-.036,r,r,WOOD),(z-.036,z-.014,r,.069,OAK),
                          (z-.014,z+.014,.069,.069,CORK),(z+.014,z+.036,.069,r,OAK),
                          (z+.036,h,r,r,WOOD)):
            f.rod((0,y,a),(0,y,b),r0,c,r1,n=12)
    else:f.rod((0,y,0),(0,y,h),r,WOOD,n=12)
    if k=='brine':
        for j in range(6):
            def pt(i,v):return .077*cos(i*pi/6),y+.077*sin(i*pi/6),v
            f.q(pt(j,.073),pt(j+1,.073),pt(j+1,.569+.053*sin(j+1)),pt(j,.569+.053*sin(j)),'623928')
    if k=='red':
        for i in range(4):ring(f,0,y,z+.011*i,.077,'ae3728',wire=.006)
    if k in ('height','tally'):
        for i in range(11):
            f.b(-.024,y+.072,.71+i*.077,.041,.008,.006,IVORY)
            if k=='height':f.b(.024,y+.072,.78+i*.084,.043,.008,.006,'79afae')
    for level in (.042,h-.042):f.b(0,y,level,.172,.153,.084,'784729')


def draw(key):
    f=Frame(key=key)
    site,k=key[len('M/wall_'):].split('_',1)
    if site=='p':
        k,mm=k.split('_')
        column(f,k,int(mm)*.001)
    elif site in ('c','r'):overhead(f,k)
    elif site in ('w','b'):
        if k=='bamboo':
            for i in range(15):
                x=(i-7)*.029
                f.rod((x,.021,-.86),(x,.034,.06+i*.026),.014,OAK,.01,n=6)
                f.b(x,.047,-.21,.032,.007,.031,WOOD)
        else:panel(f,k)
    elif site=='l':ledge(f,k)
    elif site=='g':glass(f,k)
    elif site=='d':
        f.rod((0,0,0),(0,.057,0),.007,WOOD)
        if k=='bell':bell(f,0,.043,-.046,.041)
        elif k=='plug':
            for x in (-.034,.034):
                f.rod((0,.041,0),(x,.032,-.114),.003,INK)
                f.rod((x,.032,-.106),(x,.032,-.14),.011,OAK,.007)
        else:
            for i in range(4):ring(f,.017*sin(i),.027+.006*i,-.052,.021,CLOTH[i],True,.004,2.4)
    elif site=='j':
        if k=='hands':hands(f,0,.86,.86,OAK)
        elif k=='tape':
            f.ball(0,.025,1.51,.048,GOLD,.45,1)
            f.b(0,.018,1.359,.018,.005,.25,CORK)
        elif k in ('powder','gloss'):
            for j in range(4):f.ball(0,.004,1+.1*j,.042,IVORY if k=='powder' else OAK,.072,1.56)
        elif k=='paint':
            for i,c in enumerate(CLOTH):f.b(0,.002,1.21+.044*i,.065,.003,.037,c)
        else:
            for i in range(9):f.b(0,.004,.92+.063*i,.064,.003,.003,INK)
    else:raise KeyError(key)


def structural(h,site,key,rows):
    import trace_lived as tl

    if site=='r':
        ext=h.get('外观',{})
        roof=ext.get('屋顶')
        if not isinstance(roof,dict) or not isinstance(roof.get('檐口'),(float,int)):return []
        h0=roof['檐口']
        if roof.get('脊')=='山墙朝街':return []
        low,high=tl.bounds(key)
        if h.get('宽',0)<high[0]-low[0]+.26:return []
        depth=roof.get('出檐',0)
        if not isinstance(depth,(int,float)) or depth<.2:return []
        v=-min(depth*.43,.167)
        for y in (v,h.get('深',0)-v):
            a=0 if y<0 else pi
            if y<0 and ext.get('布棚'):continue
            # The horizontal shelf under the eaves has independent wall
            # brackets, so neither roof pitch nor shingle thickness can detach it.
            if tl._fit_frame(key,0,y,h0-.118,a,rows):return [tl._row(key,0,y,h0-.118,a)]
        return []
    if site=='c':
        low,high=tl.bounds(key)
        for room in tl._rooms(h):
            height=room.get('净高',h['里面'][0].get('净高'))
            if not height or height+low[2]<2.06:continue
            poly=tl._polygon(room)
            focus=poly.representative_point()
            if key.endswith(('cloud','ivory','purple')):
                stove=next((q for q in tl._furniture(h,room)
                             if any(t in q.get('东西','') for t in ('炉','灶','蒸笼'))),None)
                if stove:focus=tl._item(stove).centroid
                elif key.endswith('cloud'):continue
            for a in (0,pi/2):
                u,v=focus.x,focus.y
                bound=tl._rect(u,v,a,low,high)
                z=tl._base(h,room)+height-.004
                if not poly.covers(bound):continue
                if any(q.get('高',0)+.02>height+low[2] and tl._item(q).intersects(bound)
                       for q in tl._furniture(h,room)):continue
                if tl._fit_frame(key,u,v,z,a,rows):return [tl._row(key,u,v,z,a)]
        return []
    obstacles=list(tl._openings(h))+list(tl._openings(h,True))
    sites=[]
    for room,poly,x,y,a,length in tl._walls(h,.115):
        height=room.get('净高',h['里面'][0].get('净高'))
        if not height or length<.78:continue
        model=key+'_'+str(round(height*1000))
        low,high=tl.bounds(model)
        objects=[(tl._item(q),q.get('东西','')) for q in tl._furniture(h,room)]
        targets=[obj for obj,name in objects if '缸' in name]
        for along in (.138,length-.138,.5*length):
            u=x+along*cos(a)-.08*sin(a)
            v=y+along*sin(a)+.08*cos(a)
            if any((u-tx)**2+(v-ty)**2<(.23+d['宽']/2)**2 for tx,ty,_,d in obstacles):continue
            u+=.066*sin(a)
            v-=.066*cos(a)
            face=tl._rect(u,v,a,low,high)
            if not poly.buffer(.003).covers(face):continue
            if any(g.distance(face)<.011 for g,_ in objects):continue
            z=tl._base(h,room)
            if tl._fit_frame(model,u,v,z,a,rows):
                score=min((g.distance(face) for g in targets),default=100.)
                sites.append((score,tl._row(model,u,v,z,a)))
    if sites:return [min(sites,key=lambda a:a[0])[1]]
    return []


def supplement(h,used,rows,notes,counters,api):
    from trace_lived import recover
    for line in notes:
        if line[3]!='待处理':continue
        # Circular towers have angle-based windows, no measured flat wall.
        # Their bounding square is not a valid support plane.
        opening=(h.get('外观') or {}).get('窗')
        if isinstance(opening,list) and any(d.get('面')=='圆' for d in opening):continue
        if any(token in line[2] for token in ('三楼','二楼','第五层','每一层','楼上','最高一层')):continue
        for site,k,tokens in RULES:
            if not any(token in line[2] for token in tokens):continue
            key='M/wall_'+site+'_'+k
            trial=used.copy()
            if site in ('p','c','r'):added=structural(h,site,key,rows)
            else:added=recover(h,site,key,trial,rows,api)
            if added:
                rows.extend(added)
                used.update(trial)
                counters.update(row[0] for row in added)
                line[3]='已放置局部细节'
            else:line[3]='待定位'
            break
