"""Additional authored domestic details for #740. No words or text textures.

Sites are wall, ink on front jamb, ledge, glass, clear table, entry and floor.
A match is a *visual detail*, not completion of a character action or story.
"""
from functools import lru_cache
import math
from math import sin, cos, pi, tau
from random import Random

import numpy as np
import shapely as sh
from mesh import Frame, groups, shade
from trace_models import draw as original, ring, vessel, paper, CLOTH, GOLD, INK


RULES = """
e F/shoes 门口永远多一双拖鞋
e F/slippers 门边多放两双
e F/canes 门边两根走夜路的杖 墙角的手杖
e F/rainboots 胶鞋在门
e F/wet 门边的地最湿
e F/water 门口两块牛奶罐
e F/sand 门一开，地上就多一层金色
e F/moss 鞋底的泥
e N/stripe 门槛有一条白线
e N/thermos2 门边两只装满水的水壶
e N/thermos 热水瓶外面套着毛袜
e N/brolly 一只借给客人的伞桶 一把伞还插
e N/shoes 修好的旧鞋排在
e N/slate 磨刀石放在门边
e N/tray 门边有两只碗
f F/shavings 地上一道一道刨花 木屑扫成一堆
f A/pressed 地板中间有一圈跳舞
f F/straw 地上总有一小截麦秆 地上几根细竹丝
f F/bluepaint 地上几滴洗
f F/water 地板上贴着一圈
f N/rings 木桶上的圆圈印
f N/violet 地板上几个紫色
f N/specks 窗下的地板有七种颜色 地上掉了几点
f N/shellpair 椅子边一碗贝壳
w W/hat 墙上的小笠帽 门边挂着一顶有纱
w W/pot 墙上最旧的锅底
w W/calendar 墙上一张日历
w W/gloves 炉边晾着一双很小的
w W/swatch 一排试颜色的小木片
w A/route 地图上用红线画着
w A/brasslamp 晚上家里只点最旧
w N/kites 一整面墙的照片 贴了一面墙的照片
w N/hat 帽子挂成一排 门后挂着一排帽子
w N/bag 墙上挂着一只磨白 一只大背包还挂
w N/bells 铃铛有大有小
w N/cloth 面纱挂在门边
w N/waterline 壁上一排刻痕 墙上一道道横线
w N/ladle 石边放着一只木勺
w N/spoons 汤勺挂了一排
w N/wheat 每年留下第一束麦子
w N/hookset 九个小钩子
w N/sky 一块小黑板
w N/green 织到一半的斗篷
d W/bell 门边一颗小铃
l A/apples 碰伤的苹果排在
l L/honey 蜂蜜罐子照颜色 每一罐蜜
l L/spools 线轴照彩虹
l L/bottles 窗台上一排玻璃瓶
l L/stones 窗台上一排长得像
l L/shells 窗台上排着孩子捡来
l L/flowers 窗台上一盆小桑树
l N/letter 窗台上一叠用绳子捆
l N/sugar 售票窗台上一杯
g N/frost 窗框上画着一排小小的雪
g N/hole 纱窗右下角
g N/curtain 窗帘还没有，先挂一匹蓝布
g N/red 一间房的窗用红布 窗帘是红帆
g N/sail 家里的窗帘是三种旧帆布
g N/picnic 窗帘先用一块野餐布
t T/letter 桌上一叠很小很小的信
t T/old_stack 一本很厚的本子 一叠讲义 日记一年一本
t T/seedpack 等春天的种子
t T/parcel 旧纸绑成一捆
t T/cracked 一只裂了的碗
t T/teacup 桌上那杯茶
t N/woodgrain 桌上有一块年轮
t N/tray 碗只有两种大小
t N/alarm 闹钟旁边放
t N/chalk 桌上一小截一小截排好的粉
t N/cups2 两只杯子永远 家里的杯子都很小
t N/weight 称菜的秤砣少
t N/spice 罐子盖上绑着
t N/soil 三只小碗装着三个地方
t N/crooked 一只没有把手的杯
t N/trial 试笔的纸已经
t N/stack 一排碗大小 还没刻完的小碗 四只碗四个大小 隔壁的碗总有几只 碗都放在手一伸 没有两只碗是一样
t N/ruler 台边钉着一把尺
t N/metronome 节拍器停在很慢
t N/chips 扣子按颜色排
t T/leafbook 大本的书都鼓鼓的 最红的叶子夹在电话本里 字典都是鼓的 厚书都是拿来压叶子
t T/stone_book 压书的石头 作业本下面压着学生
t T/tea_lid 同一把壶用了四十年
t A/cupstain 桶桌有一圈一圈的杯印 桌布上一圈水印 茶渍在桌上一圈一圈 桌角有一圈饭粒
t T/wax 桌上的蜡烛油
t T/bowlpair 早餐的碗旁边放着晚餐
t A/shards 一排裂了的石片
t T/seedpack 学生送的茶叶
t T/old_stack 留言本写满了七本
t T/loose_change 零钱放在
t N/pencil 改作业的红笔
t A/turned 茶碗倒扣
t T/letter 便条用
t T/parcel 地图拿来包蘑菇
t A/pens 笔尖装在
w W/gloves 手套挂在钉子 手套右手的 手套补过三次 手套左边的 手套左手磨
w A/route 墙上的山画了红线 时钟旁边挂着雪地图 地图上插着小木签
w W/swatch 屋里试色的地方
t N/alarm 闹钟跟着潮水
w W/rope 墙上挂一条棉绳
w W/scarves 窗边挂着一条在这里等人的围巾
w A/knots 绳子按粗细
w W/dots 墙上用炭画着今天几个蛋
w W/chart 墙上的时间表 墙上的时刻表
w W/flutes 窗边一排笛子
w W/keys 每把绑不同颜色的线
w W/float_keys 钥匙挂在一只浮球
w A/brasslamp 门口的灯一定 门口那盏灯
w A/cloak 雨衣是灰绿的 门口挂着一件夏天
w A/linen 白头巾一条一条晾着
w A/knots 墙上的绳结
j W/growth 门框上的刀痕从矮
d W/bell 门上挂着小铃
l L/bottles 窗边放着歪的那些
l L/beans 薄荷种在窗台 厨房窗台上种着
l L/bread 最焦的那一条放在窗边
l L/stones 窗台上一排黄色小石头
g L/strip 窗缝塞着一条
g L/samples 窗框上试过的颜色
e F/worn 门槛有两个浅浅的凹 踏脚垫磨出两个
e F/moss 鞋子底下的苔藓
e F/shoes 门口多放了一双拖鞋
e F/rainboots 门边一双高到大腿 门口有一双只在下雨天 门边的靴子
e F/pack 门边的背包
e F/wet 门口的地板黏
e F/poles 还没开孔的竹管 一排登山杖 门边的登山杖
e F/sand 门槛高一截，风还是把沙
f F/prints 地板有两个脚印
f F/bluepaint 地板有一块刷漆
f N/rings 地上一圈一圈的圆印 地上一圈一圈的水印 地上一圈一圈干掉的树脂
f F/water 地上有一圈桶底
f F/puddle 地上的水从来没有干过
f F/shavings 地上的木屑 皮屑扫成一小堆
f F/chips 地上全是断掉的竹丝
f F/fibres 地上有剪下来的麻绳头
f F/anchor 地上有一只铁环
f N/tread 地上一条细细的轮胎印
f F/dark 地板有一块颜色新
f F/straw 地上扫过了，角落
f F/cloth 碎布收在
f N/floweroil 地上的油迹像一朵花
f N/chalkparts 地上用粉笔画着零件
f N/feathers 木屑里混着几根羽毛
f N/wax 地板上有蜡滴 地上有一排蜡点
f N/peels 地上有几粒玉米 地板缝里有碎海苔
w N/lanyard 哨子挂在镜子上
t N/trial 试笔的纸上画满圆圈
f N/hoops 椅子的轮子把地板磨出
f N/wear 地上一条磨亮的木板 客厅地板中间一条磨白的路
e N/mud 门边一桶干掉的泥
e N/slate 门边一块样石
e N/glass 门边一篮碎玻璃
e N/bamboo 门边的竹篮 门口的篮子
e N/shells 门边一桶蚝壳 门口一盆蛤蜊
e N/beans 门口一篮多出来的豆子
e N/oilcan 灯油桶放在门边 门边有一只桶
e N/leafbox 叶子扫进门口
e N/shoes 门口的鞋分成两排
e N/boot 门口的靴子白
e N/streak 门口的石头上有一条水痕
e N/circle 门边的地上有一圈狗
e N/thermos 保温壶放在门边
e N/jar 门边一只瓮
e N/axes 门边的斧头有三把
e N/rollers 长的擀面杖靠在门后
e N/brolly 两把雨伞，一把
e N/shovel 雪铲就放在屋里
j N/paste 手指和门框上
j N/nails 门框钉着两只弯钉子
j N/chip 门框上碰出
j N/soft 门框上绑着软布
w N/pages 晾着的书页
w N/seats 墙上一张座位表
w N/kites 墙上贴着一排已经不在了的沙雕
w N/canvas 墙上绷着一张 墙上只挂好一幅 孩子画的家 孩子的画里
w N/mirror 门口的镜子斜斜
w N/flag 门后面挂着一面卷
w N/goggles 防风镜挂在门边 墙上挂着旧的护风镜
w N/cloth 门后挂着一条毛巾 面纱挂在门后
w N/cloth2 雨天门口挂两条毛巾
w N/rainbow 墙上有一小段彩虹 墙上会有一条小彩虹 墙上有一条小小的虹 墙上有一小条彩虹
w N/reels 竹箍挂在墙上
w N/swim 最大的游泳圈挂
w N/cups 八只杯子挂成一排
w N/cone 墙上钉着一颗松果
w N/scissors 墙上三个钉子
w N/spoons 墙上挂着七只木勺
w N/hat 客人忘记的帽子
w N/bells 三只铃铛挂在门后 钩子挂着三只小铃
w N/waterline 墙上画着历年的水线
w N/bag 旧的送信袋还挂
w N/strips 墙上钉着一条一条打了洞
w N/fan 墙上贴着雪花图
w N/string 门后一束红线
w N/magnifier 墙上挂着放大镜
w N/gloves 墙上十一只手套
w N/drop 墙上有洞 墙上有一块是黑
w N/ladle 木勺挂在门后 雨水缸的木勺
g N/papercut 窗玻璃上贴着剪纸
g N/dry 窗玻璃上贴着几张
g N/frost 窗框上长着一层白霜 窗玻璃下边一层白 窗框下面一层白 窗上的冰花
g N/leaves 窗框上一排叶子
l N/letter 一封地址写错的信
l N/onion 窗台上三只纸杯
l N/scope 窗边一把望远镜
l N/sugar 窗台上一碟糖水
l N/bowl 窗台上放着一只小铜碗
l N/nuts 三颗栗子
l N/board 窗台一角钉了块木板
l N/pair 红绿两块玻璃靠在窗边
l N/sheep 窗台上的木头羊
l N/kettle 一只空壶扣在窗台
t N/book 本子里每一页都夹着 每本书都夹着一片 劈坏的木片当书签
t N/cake 桌上的面包旁边
t N/woodgrain 桌上一片木头
t N/cups2 两个杯子，把手 洗笔的杯子和喝茶
t N/mugs 杯子是隔壁玻璃铺 杯子不成套 晚饭的杯子
t N/crooked 学生送的泥巴杯子
t N/candles 烧完的蜡烛头
t N/glassjar 桌上一罐铃铛油
w N/whistles 哨子挂了三只
t N/spoonset 勺子排了一排 家里吃饭的勺子
t N/ruler 尺子两头包着铜
t N/fold 书堆有一堆歪
t N/tape 量布的尺有两把
t N/yarn 毛线球住在碗里
t N/grain 盘子边总是黏着三颗籽
t N/glasspot 装花的都是换下来的灯
t N/weight 小秤的盘子擦
t N/cups3 茶杯只用左边那三个
t N/vase 铜盔里养了一盆草
t N/knives 刀的把手缠着布
t N/oily 桌上的刀痕
t N/chalk 粉笔头装满一只
t N/medicine 药箱放在最好拿
t N/spice 罐子的布盖头
t N/egg 茶叶罐只写号码
t N/bowlfeather 筷子筒旁边一碗羽毛
t N/cream 茶壶套织得像一顶帽子
t N/pearls 杯子里的茶渣排成一个星座
t N/mug 量盐的木勺有一道线
"""
RULES = [(token,site,key) for line in RULES.strip().splitlines()
         for site,key,*tokens in [line.split()] for token in tokens]


def _shelf(key):
    base=key[2:]
    low,high=bounds(base)
    dx=(low[0]+high[0])*.5
    dy=low[1]-.045
    width=high[0]-low[0]+.069
    depth=high[1]-low[1]+.078
    f=Frame(key=key)
    f.b(0,depth/2,-.018,width,depth,.036,'ad784b')
    for x in (-width*.33,width*.33):
        f.b(x,.018,-.105,.032,.037,.188,'815636')
        f.rod((x,.026,-.181),(x,depth*.84,-.032),.015,'936341')
    draw(base)
    for p,q,r,col in groups.pop(base):
        groups[key].append((*[(x-dx,y-dy,z-low[2]) for x,y,z in (p,q,r)],col))


def draw(key):
    if key.startswith('J/'):
        from trace_still import draw as still
        return still(key)
    if key.startswith('K/'):
        from trace_joinery import draw as joinery
        return joinery(key)
    if key.startswith('Y/'):
        from trace_prop import draw as prop
        return prop(key)
    if key.startswith('Z/'):
        from trace_fit import draw as fit
        return fit(key)
    if key.startswith('X/'):
        from trace_finish import draw as detail
        return detail(key)
    if key=='N/travelchess':
        original('T/chess')
        for a,b,c,col in groups.pop('T/chess'):
            groups[key].append((*[tuple(n*.69 for n in p) for p in (a,b,c)],col))
        return
    if key.startswith('R/'):
        return _shelf(key)
    if key.startswith('M/'):
        from trace_more import draw as draw_more
        return draw_more(key)
    if not key.startswith('N/'):
        return original(key)
    f=Frame(key=key)
    k=key[2:]
    R=Random(2387)
    wood='985f3a'
    cream='ebd9ac'
    if k=='rings':
        for j in range(3):
            ring(f,(j-1)*.086,.036*sin(j),.002,.089,'957350',wire=.003,ratio=.88)
    elif k=='tread':
        for i in range(8):f.b(0,.044*(i-3.5),.002,.049,.034,.003,'685440',rot=.12)
    elif k in ('shellpair','tray','soil','stack'):
        n=dict(soil=3,shellpair=2,tray=2,stack=4)[k]
        for i in range(n):
            t=f.sub(0 if k=='stack' else (i-.5*(n-1))*.142,0,.035*i if k=='stack' else 0)
            vessel(t,0,0,CLOTH[5-i],.069-.006*i,True)
            if k in ('soil','shellpair'):
                t.ball(0,0,.061-.005*i,.049-.005*i,('875331','613931','ac9060')[i] if k=='soil' else ('c6aca1','c89259')[i],1,.26)
    elif k in ('violet','specks','stripe'):
        if k=='stripe':f.b(0,0,.002,.322,.016,.003,cream)
        else:
            for i in range(7):
                f.ball(.16*sin(i*5),.1*cos(i),.002,.015,'78445f' if k=='violet' else CLOTH[i],1,.14)
    elif k=='thermos2':
        for x in (-.092,.092):
            f.rod((x,0,0),(x,0,.293),.075,'608479',n=10)
            f.rod((x,0,.292),(x,0,.333),.055,GOLD)
    elif k in ('wheat','hookset','green','sky'):
        f.b(0,.017,.116,.629,.037,.052,wood)
        if k=='sky':
            f.b(0,.026,0,.518,.026,.327,'466262')
            for j in range(4):f.ball(.074*j-.12,.044,.048*sin(j),.062,cream,.06,1.04)
        if k=='wheat':
            for j in range(14):
                x=.022*(j-6.5)
                f.rod((0,.053,.133),(x,.066,-.201),.006,'c59343')
                f.ball(x,.066,-.216,.014,cream,1,3)
        if k=='green':
            for j in range(6):f.b((j-2.5)*.078,.05+.008*sin(j),-.137,.08,.031,.521+.067*sin(j),('6e894f','678664','819846')[j//2])
        if k=='hookset':
            for j in range(9):f.rod(((j-4)*.069,.025,.119),((j-4)*.069,.087,.119),.011,CLOTH[j%8])
    elif k in ('red','picnic','sail','curtain','hole'):
        if k=='hole':
            for x in (-.267,.267):f.b(x,0,.202,.012,.011,.394,wood)
            for z in (.017,.396):f.b(0,0,z,.54,.012,.014,wood)
            for j in range(21):
                x=(j-10)*.026
                start=.167 if 14<=j<=17 else .039
                f.b(x,.002,(start+.39)/2,.002,.002,.39-start,'907e6f')
            for j in range(12):
                z=.049+j*.029
                f.b(-.09,.003,z,.34,.002,.002,'907e6f')
                if j>4:f.b(.17,.003,z,.18,.002,.002,'907e6f')
        else:
            f.rod((-.308,.018,.702),(.308,.018,.702),.011,wood)
            for j in range(10):
                c=dict(red='ad4a3b',curtain='518094',picnic='d98163' if j%2 else cream,sail=CLOTH[j//4])[k]
                f.b((j-4.5)*.057,.03+.016*sin(j*2.7),.35,.059,.024,.68+.032*cos(j),shade(c,.95+.062*sin(j)))
    elif k=='chips':
        for j in range(6):f.rod(((j-2.5)*.035,0,0),((j-2.5)*.035,0,.008),.014,CLOTH[j])
    elif k=='metronome':
        f.rod((0,0,0),(0,0,.205),.078,wood,.025,n=4)
        f.rod((0,.067,.027),(.021,.067,.194),.004,GOLD)
    elif k in ('slate','leafbox','mud','glass','beans','bamboo','shells','oilcan'):
        if k=='slate':
            f.b(0,0,.097,.38,.268,.194,'858183')
            for i in range(15):
                x=(i%5-2)*.067
                y=(i//5-1)*.075
                f.rod((x,y,.196),(x+.014,y+.027,.196),.006,'4a4547',.002,n=4)
            return
        if k=='leafbox':
            f.b(0,0,.117,.33,.271,.234,wood)
            for j in range(20):
                f.ball(R.uniform(-.127,.127),R.uniform(-.11,.11),.238,.024,
                       R.choice(['a6a75b','cc8135','76884e']),.51,.23)
            return
        woven=k in ('glass','bamboo','beans')
        shell='bc905b' if woven else '6f7775' if k=='oilcan' else '935a39'
        f.rod((0,0,0),(0,0,.215),.141,shell,.172,n=13)
        for j in range(5 if woven else 2):
            ring(f,0,0,.023+j*(.045 if woven else .174),.145+j*(.0065 if woven else .025),shade(shell,1.23) if woven else INK,wire=.007)
        f.rod((0,0,.215),(0,0,.22),.16,shade(shell,.57),n=12)
        if k in ('bamboo','oilcan'):
            f.rod((0,0,.22),(0,0,.235),.177,shade(shell,1.16),n=12)
            f.b(0,0,.249,.095,.027,.035,wood)
        elif k=='mud':
            f.rod((0,0,.218),(0,0,.225),.16,'ae744f',n=15)
            for i in range(5):f.ball((i-2)*.025,.061-.007*(i-2)**2,.226,.011,'824e33',1.87,.17)
            f.ball(0,-.018,.226,.054,'824e33',1.12,.035,n=12)
        else:
            dyes={'glass':['6a9eb6','bf9655','689b7f'],'beans':['6d9059','9fba5c','b2914d'],'shells':['cab9ac','eed5ba','9c8175']}[k]
            for j in range(22):
                d=.027*(j**.5)
                x,y=d*cos(j*2.4),d*sin(j*2.4)
                if k=='glass':f.tri((x-.016,y-.029,.22),(x+.016,y+.009,.22),(x,y+.026,.267),dyes[int((x+.15)*10)])
                else:f.ball(x,y,.223,.015 if k=='beans' else .029,dyes[j%3],.84,.62)
    elif k in ('thermos','jar'):
        h=.284 if k=='thermos' else .417
        f.rod((0,0,0),(0,0,h),.082,'648579',.095 if k=='thermos' else .169,n=12)
        f.rod((0,0,h),(0,0,h+.069),.095 if k=='thermos' else .169,GOLD,.06,n=12)
        f.rod((0,0,h+.068),(0,0,h+.106),.056,INK,n=12)
    elif k in ('shoes','boot'):
        for j in range(1 if k=='boot' else 4):
            x,y=(0,0) if k=='boot' else ((j%2-.5)*.237,(j//2-.5)*.258)
            for s in (-.054,.054):
                c=cream if k=='boot' else CLOTH[j]
                f.ball(x+s,y,.037,.044,c,2.45,.806,n=8)
                f.rod((x+s,y+.038,.041),(x+s,y+.038,.254 if k=='boot' else .084),.047,c,n=8)
                f.rod((x+s,y+.038,.078),(x+s,y+.038,.255 if k=='boot' else .085),.034,INK,n=8)
    elif k in ('rollers','axes','shovel','brolly'):
        for i in range(dict(rollers=2,axes=3,shovel=1,brolly=2)[k]):
            x=-.129+i*.127
            h=.828+.065*i
            f.rod((x,.061,.003),(x,-.047,h),.018,wood,n=7)
            if k=='rollers':f.rod((x,.045,.121),(x,-.027,h-.134),.042,'d9a362')
            elif k=='axes':
                f.b(x,.046,.122,.066,.146,.089,'53606a')
                f.b(x,.112,.117,.019,.041,.124,'9a9997')
            elif k=='brolly':
                f.rod((x,.054,.068),(x,-.026,h-.155),.007,CLOTH[3+i],.061)
                ring(f,x,-.047,h,.042,wood,True,.009)
            else:
                f.b(x,.038,.164,.298,.047,.322,'667877')
                ring(f,x,-.047,h,.081,wood,True,.014,.76)
    elif k in ('floweroil','peels','feathers','wax','chalkparts','wear','hoops','streak','circle'):
        if k in ('circle','hoops'):
            ring(f,0,0,.002,.175,'966f48',wire=.006,ratio=.8)
        elif k=='chalkparts':
            for i in (-1,1):
                ring(f,.106*i,0,.001,.078,cream,wire=.004)
                f.b(.106*i,0,.002,.016,.072,.004,cream)
        elif k in ('wear','streak'):
            for i in range(4):f.ball(i*.018,0,.003,.062,'c69964' if k=='wear' else '765949',3.05,.035,n=10)
        elif k=='floweroil':
            for i in range(7):
                q=f.sub(0,0,0,i*tau/7)
                q.ball(0,.066,.001,.042,'634638',1.64,.052)
        else:
            for i in range(19):
                x,y=R.uniform(-.161,.161),R.uniform(-.12,.12)
                if k=='feathers' and i<3:
                    f.ball(x,y,.004,.013,cream,4.9,.37,n=9)
                    f.rod((x,y-.065,.007),(x,y+.063,.008),.002,wood)
                else:f.ball(x,y,.003,.007,cream if k=='wax' else GOLD,2,.32)
    elif k in ('paste','nails','chip','soft'):
        if k=='soft':f.b(0,0,1.04,.14,.016,.113,'cf906a')
        else:
            for j in range(2 if k=='nails' else 5):
                x=(j%2)*.019
                z=1.06+j*.027
                if k=='nails':
                    f.rod((x,0,z),(x,.042,z),.004,INK)
                    f.rod((x,.042,z),(x,.046,z+.016),.004,INK)
                else:f.ball(x,.003,z,.01,cream if k=='paste' else wood,.34,1.52)
    elif k in ('seats','canvas','kites','fan','strips','pages','dry','papercut'):
        if k=='seats':
            f.b(0,.012,0,.578,.021,.398,cream)
            for j in range(12):
                x,z=(j%4-1.5)*.136,(j//4-1)*.125
                f.ball(x,.027,z,.046,CLOTH[j%8],.125,.95,n=10)
                for i in (-.017,.017):f.ball(x+i,.034,z,.004,INK)
        elif k in ('fan','papercut'):
            z=.326 if k=='papercut' else 0
            for i in range(8):
                x,y=cos(i*pi/4),sin(i*pi/4)
                c='c45738' if k=='papercut' else '72a5bd'
                f.tri((0,0,z),(.115*x-.034*y,.001,z+.115*y+.034*x),(.177*x,.001,z+.177*y),c)
                f.tri((0,0,z),(.115*x+.034*y,.001,z+.115*y-.034*x),(.177*x,.001,z+.177*y),c)
        elif k in ('canvas','kites'):
            for j in range(3 if k=='kites' else 1):
                q=f.sub((j-1)*.219 if k=='kites' else 0,0)
                q.b(0,.011,0,.207,.022,.189,wood)
                q.b(0,.024,0,.182,.006,.166,'85b9ce')
                q.b(0,.028,-.052,.182,.004,.062,'ebc478')
                q.ball(.046,.032,.044,.019,cream,.1,1)
                q.tri((-.078,.031,-.037),(-.012,.031,.052),(.059,.031,-.037),CLOTH[j+2])
        else:
            for j in range(3):
                x=(j-1)*.179
                z=.35 if k=='dry' else 0
                f.b(x,.007,z,.15,.008,.262,cream)
                f.b(x,.017,z+.116,.018,.018,.061,wood)
                if k=='strips':
                    for i in range(4):f.ball(x+.027*sin(i+j),.012,(i-1.5)*.043,.009,INK,.3,1)
            if k=='pages':f.rod((-.316,.008,.119),(.316,.008,.119),.005,wood)
    elif k in ('flag','mirror','goggles','rainbow','waterline','string','drop','bag','magnifier','cone'):
        if k=='flag':
            f.rod((-.312,.029,0),(.313,.029,0),.012,wood)
            f.rod((-.245,.029,0),(.205,.029,0),.031,'b84535')
        elif k=='mirror':
            f.ball(0,.025,0,.214,wood,.102,1.28,n=16)
            f.ball(0,.047,0,.184,'8cb0b9',.054,1.29,n=16)
            f.rod((-.096,.058,-.021),(.024,.058,.134),.006,'daece0')
        elif k=='goggles':
            for i in (-1,1):
                ring(f,.064*i,.051,0,.056,'754635',True,.012,.78)
                f.ball(.064*i,.052,0,.052,'598295',.21,.79)
                f.rod((0,.022,.137),(.094*i,.05,.044),.009,wood)
        elif k=='cone':
            for i in range(4):
                for j in range(5):f.ball(.037*cos(j*1.25),.043+.031*sin(j*1.25),i*.032-.064,.019,shade(wood,1+i*.08),1,1.46)
        elif k=='magnifier':
            ring(f,0,.034,0,.099,GOLD,True,.013)
            f.rod((0,.034,-.093),(0,.034,-.283),.014,wood)
        elif k=='bag':
            f.b(0,.062,-.18,.327,.112,.252,wood)
            f.b(0,.12,-.121,.348,.023,.115,'b78352')
            f.b(0,.138,-.162,.041,.023,.046,GOLD)
            for i in (-1,1):f.rod((0,.024,.128),(i*.148,.048,-.077),.014,wood)
        elif k=='drop':
            for i in range(5):f.ball(.082*sin(i),.002,.091*cos(i*4),.017,INK,.2,1.17)
        else:
            for i,c in enumerate(('da8260','dda761','f2d47c','96c68b','71aba8','6f8dc1')):
                if k=='string':f.rod((0,.017,0),(.032*sin(i),.048,-.346+.012*i),.006,'b64336')
                elif k=='rainbow':f.rod((-.129,.003,.041+i*.017),(.127,.003,-.117+i*.017),.008,c)
                else:f.b(0,.004,.075*i-.17,.37+.04*sin(i),.006,.01,shade(wood,1+i*.06))
    elif k in ('reels','swim','scissors','spoons','hat','bells','gloves','cloth','cloth2','ladle','cups','whistles','lanyard'):
        count=dict(reels=3,swim=1,scissors=3,spoons=7,hat=3,bells=3,gloves=11,cloth=1,cloth2=2,ladle=1,cups=8,whistles=3,lanyard=1)[k]
        f.b(0,.017,.117,.662,.037,.052,wood)
        for j in range(count):
            x=(j-(count-1)/2)*.647/count
            c=CLOTH[j%8]
            f.rod((x,.022,.119),(x,.067,.119),.009,GOLD)
            if k in ('cloth','cloth2','gloves'):
                w=.047 if k=='gloves' else .21
                t=.15 if k=='gloves' else .362
                f.b(x,.055,.119-t/2,w,.029,t,c)
                f.b(x,.073,.104,w,.009,.013,cream)
                if k=='gloves':f.ball(x+.024,.069,.031,.011,c,1,1.78)
            elif k in ('reels','swim'):
                d=.091 if k=='reels' else .215
                ring(f,x,.058,.115-d,d,wood if k=='reels' else 'ca5233',True,.008 if k=='reels' else .051)
                if k=='swim':
                    for dx,dz in ((0,1),(0,-1),(-1,0),(1,0)):f.ball(dx*d,.058,.115+d*(dz-1),.054,cream)
            elif k=='hat':
                f.ball(x,.053,.025,.104,'c19957',.15,.92,n=10)
                f.ball(x,.083,.025,.069,'c19957',.77,.96,n=10)
            elif k=='scissors':
                for s in (-1,1):
                    ring(f,x+.03*s,.053,.076,.029,GOLD,True)
                    f.rod((x+.03*s,.052,.055),(x-.017*s,.057,-.101),.008,'8a9085',.002)
            elif k in ('bells','cups','whistles','lanyard'):
                ring(f,x,.056,.085,.031,GOLD,True)
                if k=='cups':
                    f.rod((x,.063,-.019),(x,.063,.068),.028,c,.036,n=11)
                    f.rod((x,.063,.069),(x,.063,.071),.032,INK,n=10)
                else:
                    f.rod((x,.053,-.028),(x,.053,.069),.052 if k=='bells' else .018,GOLD,.021)
                    f.ball(x,.053,-.032,.014,INK)
            else:
                f.rod((x,.055,.117),(x,.055,-.128+j*.014),.011,wood)
                f.ball(x,.055,-.128+j*.014,.038,shade(wood,.76+.06*j),.62,1.35)
    elif k in ('frost','leaves','letter','onion','scope','sugar','bowl','nuts','board','pair','sheep','kettle'):
        if k=='frost':
            for j in range(24):
                size=R.uniform(.041,.102)
                f.b((j-11.5)*.024,0,size/2,.025,.008,size,'d9eeec')
        if k=='leaves':
            for j,c in enumerate(CLOTH):
                x=(j-3.5)*.07
                f.ball(x,.003,.165,.03,c,.15,1.5)
                f.rod((x,0,.132),(x+.012,0,.09),.003,wood)
        if k=='letter':
            f.b(0,0,.065,.176,.009,.13,cream)
            f.tri((-.088,.006,.13),(.088,.006,.13),(0,.006,.044),'d0b489')
            f.ball(.008,.009,.046,.014,'b64033',.21,1)
        if k=='onion':
            for x in (-.146,0,.146):
                vessel(f,x,0,cream,.054)
                for i in range(8):f.rod((x+.023*sin(i),.014*cos(i),.043),(x+.051*sin(i),.023*cos(i),R.uniform(.13,.208)),.006,'73934e',.002)
        if k=='scope':
            f.rod((-.169,0,.137),(.144,0,.194),.049,wood,.036,n=12)
            f.rod((-.178,0,.136),(-.16,0,.14),.054,GOLD,n=12)
            for j in (-1,1):f.rod((j*.09,j*.038,0),(0,0,.14),.009,INK)
        if k in ('bowl','sugar'):vessel(f,0,0,GOLD if k=='bowl' else '839f9c',.076,k=='sugar')
        if k=='nuts':
            for j in range(3):f.ball((j-1)*.071,0,.022,.031,'864227',.87,.74)
        if k=='board':
            f.b(0,0,.022,.321,.106,.044,wood)
            for x in (-.123,.123):f.ball(x,0,.046,.009,INK)
        if k=='pair':
            for x in (-.08,.08):f.b(x,0,.095,.133,.012,.19,'4e9883' if x<0 else 'c16a59')
        if k=='sheep':
            for j in range(3):
                x=(j-1)*.15
                f.ball(x,0,.068,.057,'d4a568',.53,.65)
                f.ball(x+.052,0,.104,.025,wood)
                for i in (-1,1):f.rod((x+i*.029,0,0),(x+i*.029,0,.064),.009,wood)
        if k=='kettle':
            f.rod((0,0,0),(0,0,.092),.047,'52829a',.069)
            f.rod((0,0,.061),(.111,0,.018),.028,cream,.014)
    elif k in ('book','fold','ruler','tape','woodgrain','trial','alarm','knives','oily','weight','medicine'):
        if k=='book':
            paper(f,3)
            for i in (0,1):f.ball(.058-.1*i,.095,.016+.018*i,.013,'c78e61',4,.41)
        if k=='fold':
            for i in range(6):paper(f.sub(.009*i,0,.019*i,.061*i),1)
            f.rod((-.118,0,0),(-.03,0,.107),.011,wood)
        if k=='ruler' or k=='tape':
            for j in range(1 if k=='ruler' else 2):
                q=f.sub(0,j*.06,0,.071*j)
                q.b(0,0,.007,.289,.031,.013,'b17b43')
                for i in (-1,1):q.b(i*.144,0,.008,.025,.032,.016,GOLD)
        if k=='woodgrain':
            f.rod((0,0,0),(0,0,.021),.126,wood,n=16)
            for i in range(5):ring(f,.012,0,.022,.02*i+.018,'deaf72',wire=.002,ratio=.88)
        if k=='trial':
            f.b(0,0,.002,.18,.231,.004,cream)
            for i in range(6):ring(f,.036*sin(i),.067*cos(3*i),.005,.016,INK,wire=.001)
        if k=='knives':
            for j in range(5):
                x=(j-2)*.039
                f.b(x,.053,.008,.018,.106,.016,CLOTH[j])
                f.b(x,-.061,.004,.026,.121,.006,'889995')
        if k=='oily':
            for j in range(8):f.b(.02*j-.081,0,.001,.003,.16+.041*sin(j),.002,wood,rot=.122)
        if k=='alarm':
            f.b(0,0,.015,.112,.055,.03,wood)
            f.rod((0,-.02,.085),(0,.025,.085),.073,GOLD,n=16)
            f.rod((0,.026,.085),(0,.03,.085),.065,cream,n=16)
            f.rod((0,.031,.085),(.03,.031,.115),.005,INK)
            f.rod((0,.031,.085),(-.02,.031,.035),.004,INK)
        if k=='weight':
            f.b(0,0,.011,.23,.116,.022,wood)
            f.rod((0,0,.016),(0,0,.16),.009,GOLD)
            f.rod((-.087,0,.156),(.089,0,.156),.005,GOLD)
            for x in (-.089,.089):
                for j in (-1,1):f.rod((x,0,.156),(x,j*.051,.074),.002,GOLD)
                vessel(f.sub(x,0,.029),0,0,GOLD,.051)
            f.ball(.089,0,.08,.013,'967743')
        if k=='medicine':
            f.b(0,0,.051,.192,.124,.102,'809776')
            f.b(0,-.052,.124,.192,.022,.082,'a0b99a')
            for i in range(3):f.rod((.05*(i-1),.011,.101),(.05*(i-1),.011,.132),.017,cream)
    elif k in ('cake','cups2','cups3','mugs','crooked','candles','glassjar','yarn','grain','glasspot','vase','chalk','spice','egg','bowlfeather','cream','pearls','mug','pencil','spoonset'):
        if k=='cake':
            f.ball(-.042,0,.034,.065,'bd7733',1.38,.52,n=10)
            for i in range(3):f.ball(.068,.057*(i-1),.024,.027,'8b6c67',.91,1)
        elif k in ('cups2','cups3','mugs','crooked','pencil'):
            count=dict(cups2=2,cups3=3,mugs=3,crooked=1,pencil=1)[k]
            for j in range(count):
                x=(j-(count-1)/2)*.121
                c=CLOTH[3+j]
                d=.011*sin(1+j) if k=='crooked' else 0
                z=.09+.013*j
                f.rod((x,0,0),(x+d,0,z),.033,c,.044,n=10)
                f.rod((x+d,0,z),(x+d,0,z+.002),.04,'764c3d' if k=='pencil' else INK,n=10)
                ring(f,x+(.045 if j else -.045),0,z*.61,.02,c,True,.006)
            if k=='pencil':f.rod((.079,-.061,.006),(.091,.071,.006),.005,'ad3929')
        elif k in ('glasspot','vase','egg','chalk','spice','glassjar','cream'):
            c=dict(glasspot='73a6ae',vase=GOLD,egg='397571',chalk='779ca4',spice='9c5d41',glassjar='808f64',cream='c4a687')[k]
            f.rod((0,0,0),(0,0,.124),.058,c,.066,n=11)
            ring(f,0,0,.123,.065,GOLD)
            if k in ('glasspot','vase','chalk'):
                for i in range(9):
                    x,y=.047*cos(i*2),.047*sin(i*2)
                    z=R.uniform(.159,.226)
                    f.rod((x*.4,y*.4,.121),(x,y,z),.007,CLOTH[i%7] if k=='chalk' else '748646')
                    if k=='glasspot':f.ball(x,y,z,.018,CLOTH[i%7])
            else:
                f.rod((0,0,.125),(0,0,.138),.071,wood if k!='spice' else CLOTH[2],n=12)
                f.ball(0,0,.14,.017,INK)
                if k=='cream':f.rod((.042,0,.072),(.119,0,.124),.022,'9f836b',.011)
                if k=='egg':
                    for h in (.078,.102):f.b(0,.066,h,.027,.004,.004,cream)
                    f.b(.009,.066,.089,.005,.004,.059,cream)
                    f.b(0,.066,.054,.027,.004,.004,cream)
        elif k=='spoonset':
            for i in range(5):
                x=(i-2)*.045
                f.rod((x,.084-i*.016,.006),(x,-.043,.006),.006,wood)
                f.ball(x,-.065,.008,.019,'bd8655',1.46,.49)
        elif k=='mug':
            f.rod((0,0,0),(0,0,.111),.013,wood)
            f.ball(0,0,.134,.027,wood,1,1.1)
        else:
            vessel(f,0,0,'8baca7',.09,True)
            if k=='yarn':
                f.ball(0,0,.114,.057,CLOTH[0])
                for i in range(5):ring(f,0,0,.092+i*.008,.055,'d5765e',wire=.002)
            else:
                for j in range(3 if k=='grain' else 6):
                    x,y=.043*sin(j),.05*cos(j*3)
                    if k=='bowlfeather':f.ball(x,y,.133,.011,cream,1,5.2)
                    elif k=='candles':f.rod((x,y,.082),(x,y,.116+.022*sin(j)),.013,cream)
                    else:f.ball(x,y,.086,.008,wood,1,.55)
    else:
        raise KeyError(key)


@lru_cache(None)
def bounds(key):
    draw(key)
    pts=np.array(groups.pop(key))[:,:3,:].reshape(-1,3)
    return pts.min(axis=0),pts.max(axis=0)


@lru_cache(None)
def table_patch(table_mesh, model, key):
    table=table_mesh(model)
    if not table:return
    z,surface,blocked=table
    if surface.is_empty:return
    (x1,y1,_),(x2,y2,_)=bounds(key)
    # Table meshes use Godot Z. Our authored models use positive V toward
    # the back wall. Test in the table's coordinates, including a quarter-turn.
    u,v,w,d=x1-.005,-y2-.005,x2+.005,-y1+.005
    left,front,right,back=surface.bounds
    sh.prepare(surface)
    sh.prepare(blocked)
    for angle in (0,pi*.5):
        x,y=np.meshgrid(np.arange(left-u+.001,right-w,.035),np.arange(front-v+.001,back-d,.035))
        x,y=x.ravel(),y.ravel()
        if x.size:
            patch=sh.box(x+u,y+v,x+w,y+d)
            ok=sh.contains(surface,patch)&~sh.intersects(blocked,patch)
            if ok.any():
                scores=(x[ok]+(w+u)*.5)**2+(y[ok]+(v+d)*.5)**2
                n=scores.argmin()
                return float(x[ok][n]),float(y[ok][n]),z,angle
        u,v,w,d=v,-w,d,-u


def slot(h, site, key, used, api):
    f=h['里面'][0]
    rooms=f['房间']
    ext=h.get('外观',{})
    if not ext:return
    if site=='t':
        for room in rooms:
            if room.get('类') in ('bath','wc','laundry'):continue
            for q in room.get('家具',[]):
                if id(q) in used or '放大' in q or '型号' not in q:continue
                if not any(t in q['东西'] for t in ('桌','圆几','工作台','柜台','吧台','案台')):continue
                patch=table_patch(api.table_mesh,q['型号'],key)
                if not patch:continue
                x,y,z,angle=patch
                _,u,_,neg_v,a,*_=api.placement(q,0,3)
                used.add(id(q))
                return u+x*cos(a)+y*sin(a),-neg_v+x*sin(a)-y*cos(a),z+room.get('抬高',0)+q.get('离地',0)+.001,a+angle
        return
    # Buildings with multiple wings (e.g. 灯河港) store the portal and
    # windows on the floor and place them at the outer face of each volume.
    if '里面的边' not in f and '墙' in f:
        gate=next((q for q in f['门'] if q.get('大门') and q.get('面')=='S' and abs(q['在'])<.05),None)
        if not gate:return
        ext={'门':[dict(gate,层=1)],'窗':[]}
        for w in f['窗']:
            if w.get('面')=='S' and abs(w['在'])<.05:
                ext['窗'].append(dict(w,层=1))
        h={**h,'外观':ext,'外墙厚':gate['墙厚']}
        if site=='w':return
    if site in ('l','g'):
        # Reject wide designs on narrow ledges. Do not use a shallow shelf
        # for an ornament that is deeper than the window reveal.
        low,high=bounds(key)
        if site=='l' and max(abs(low[1]),abs(high[1]))>.12:return
        if '里面的边' not in f and not isinstance(ext.get('窗'),list):return
        if '里面的边' in f:
            for window in f.get('窗',[]):
                if id(window) in used or window['宽']<.68 or window['高']<high[2]+.08:continue
                if window.get('间') in ('厕所','洗澡间'):continue
                x,y=window['中']
                a=window['朝']*pi/180
                depth=f.get('墙厚',.3)
                if site=='l' and max(abs(low[1]),abs(high[1]))>.44*depth:continue
                offset=depth-.01 if site=='g' else depth*.5
                used.add(id(window))
                return x+cos(a)*offset,y+sin(a)*offset,window['底']+.003,a+pi/2
            return
    if site=='j' and '里面的边' in f:return
    if site=='w' and '隔墙' not in f:return
    if site=='w' and '里面的边' in f and not any(q.get('种')=='大门' for q in f['门']):return
    if site in ('e','f') and '里面的边' in f and not any(q.get('种')=='大门' for q in f['门']):return
    k=key.split('/')[1]
    if k in ('shoes','shovel','hoops','wear','shellpair') and key.startswith('N/'):k='three'
    if k in ('worn','circle','streak'):k='gloss'
    if site=='w' and key.startswith('N/'):k='aprons'
    result=api.locate(h,site,k,used)
    if not result:return
    if site in ('l','g'):
        low,high=bounds(key)
        if not any(w.get('高',0)>high[2]+.03 and id(w) in used for w in ext['窗']):return
    return result


def supplement(h,used,rows,notes,counters,api):
    """Only fill notes that the legacy pass left untouched; keep the old transforms."""
    for line in notes:
        if line[3]=='待定位':
            # Retry table-only misses with each model's real footprint.
            rule=next(((s,('A/' if k in api.EXTRA else 'T/')+k)
                       for s,k,token in api.MATCH if token in line[2] and s=='t' and k not in ('redspice','wrist')),None)
        elif line[3]=='待处理':
            rule=next(((s,k) for token,s,k in RULES if token in line[2]),None)
        else:continue
        if not rule:continue
        s,key=rule
        trial=used.copy()
        placement=slot(h,s,key,trial,api)
        line[3]='待定位'
        if not placement:continue
        u,v,z,a=placement
        if any(abs(u-r[1])<.35 and abs(v+r[3])<.35 and abs(z-r[2])<.38 for r in rows):continue
        used.update(trial)
        rows.append([key,round(u,5),round(z,5),round(-v,5),round(a,6)])
        counters[key]+=1
        line[3]='已放置局部细节'
    retry(h,used,rows,notes,counters,api)
    from trace_more import supplement as supplement_more
    supplement_more(h,used,rows,notes,counters,api)
    from trace_finish import supplement as finish
    finish(h,rows,notes,counters,api)
    from trace_fit import supplement as fit
    from trace_prop import supplement as prop
    fit(h,rows,notes,counters,api)
    prop(h,rows,notes,counters,api)
    from trace_joinery import supplement as join
    join(h,rows,notes,counters,api)
    from trace_still import supplement as still
    still(h,rows,notes,counters,api)


def _row(key,x,y,z,a):
    return [key,round(float(x),5),round(float(z),5),round(-float(y),5),round(float(a),6)]


def _fit_frame(key,x,y,z,a,rows):
    """Check the actual rotated local object against already occupied volumes."""
    p,q=bounds(key)
    for prev,px,pz,my,ang in rows:
        if prev.startswith("Z/grip"):continue
        left,right=bounds(prev)
        if pz+right[2]<z+p[2]-.025 or pz+left[2]>z+q[2]+.025:continue
        if abs(px-x)>3 or abs(-my-y)>3:continue
        if _rect(x,y,a,p,q).distance(_rect(px,-my,ang,left,right))<.035:return False
    return True


def _rect(x,y,a,p,q):
    c,s=cos(a),sin(a)
    return sh.Polygon([(x+i*c-j*s,y+i*s+j*c) for i,j in ((p[0],p[1]),(q[0],p[1]),(q[0],q[1]),(p[0],q[1]))])


def _base(h,room):
    return h['里面'][0].get('底',0)+room.get('抬高',0)


def _rooms(h):
    return [r for r in h['里面'][0]['房间']
            if r.get('类') not in ('bath','wc','laundry','stairs')
            and not any(t in r.get('名','') for t in ('洗澡','厕所','浴室','楼梯','电梯','院子','露台'))]


def _polygon(r):
    return sh.Polygon(r['边']).buffer(0) if '边' in r else sh.box(*r['范围'])


def _furniture(h,r):
    return r.get('家具') or [f for f in h['里面'][0].get('家具',[]) if f.get('房间')==r['名']]


def _item(f):
    if '范围' in f:return sh.box(*f['范围'])
    if '弧' in f:
        arc=f['弧']
        x,y=arc['心']
        path=[arc['从']*pi/180+(arc['到']-arc['从'])*pi/180*i/16 for i in range(17)]
        return sh.Polygon([(x+r*cos(a),y+r*sin(a)) for r,d in ((arc['内'],1),(arc['外'],-1)) for a in path[::d]]).buffer(0)
    x,y=f.get('心') or f['中']
    w,d=f.get('宽',.7)/2,f.get('深',.36)/2
    return _rect(x,y,pi/2+f.get('朝',0)*pi/180,(-w,-d),(w,d))


def _openings(h,windows=False):
    """Opening position on the inner wall, tangent angle and original survey."""
    floor=h['里面'][0]
    kind='窗' if windows else '门'
    ext=h.get('外观') or {}
    data=floor.get(kind,ext.get(kind,[]))
    if not isinstance(data,list):return
    openings=list(data)
    if not windows:openings+=floor.get('内门',[])
    for d in openings:
        if d.get('层',1)!=1:continue
        if '中' not in d or '宽' not in d:continue
        m=d['中']
        if isinstance(m,list):
            x,y=m
            # The normal of cloud windows points out. Door normals point in.
            a=d.get('朝',90)*pi/180+pi/2*(-1 if not windows else 1)
        elif '面' in d:
            c=h.get('宽',0)/2
            l,b,r,t=-c,0,c,h.get('深',0)
            if isinstance(d.get('块'),int) and 0<d['块']<=len(h.get('旁边的块',[])):
                l,b,r,t=h['旁边的块'][d['块']-1]['范围']
            delta=d.get('墙厚',h.get('外墙厚',.4))
            side=d['面']
            if side=='S':x,y,a=m,d.get('在',b)+delta,0
            elif side=='N':x,y,a=m,d.get('在',t)-delta,pi
            elif side=='E':x,y,a=d.get('在',r)-delta,m,pi/2
            elif side=='W':x,y,a=d.get('在',l)+delta,m,-pi/2
            else:continue
        elif '在' in d:
            x,y,a=(m,d['在'],0) if d.get('向')=='u' else (d['在'],m,pi/2)
        else:continue
        yield x,y,a,d


def _walls(h,half):
    """Room-side surface segments. Omit the open edge of covered porches."""
    for r in _rooms(h):
        polygon=_polygon(r)
        for part in sh.get_parts(polygon):
            if part.geom_type!='Polygon':continue
            contour=list(part.exterior.coords)
            if not part.exterior.is_ccw:contour.reverse()
            # A hanging frame in a round house can span two wall panels.
            # Trim the chord to the frame, with both ends on the wall.
            if '边' in r:
                for (x,y),(p,q),(u,v) in zip(contour,contour[1:],contour[2:]):
                    l1,l2=math.hypot(p-x,q-y),math.hypot(u-p,v-q)
                    if min(l1,l2)<half*1.01:continue
                    turn=(p-x)*(v-q)-(q-y)*(u-p)
                    if not 0<=turn<=.19*l1*l2 or (p-x)*(u-p)+(q-y)*(v-q)<=0:continue
                    scale=half*1.01
                    j,k=p+(x-p)*scale/l1,q+(y-q)*scale/l1
                    dx,dy=p+(u-p)*scale/l2-j,q+(v-q)*scale/l2-k
                    yield r,part,j,k,math.atan2(dy,dx),math.hypot(dx,dy)
            for (x,y),(u,v) in zip(contour,contour[1:]):
                length=math.hypot(u-x,v-y)
                if length<.1:continue
                yield r,part,x,y,math.atan2(v-y,u-x),length


def _surface(h,key,rows,api):
    # Include worktops, counters and low stands. Product displays occupy
    # most of the market counter, so also try a rotated patch near its rim.
    cand=[]
    for room in _rooms(h):
        for item in _furniture(h,room):
            name=item.get('东西',item.get('型号',''))
            if '型号' not in item or '放大' in item:continue
            if '浴' in name or '洗手' in name:continue
            if not any(c in name for c in ('桌','台','几','案','茶柜','矮柜','长木箱','边柜','床头凳','柜面')):continue
            if key=='T/redspice' and not any(c in name for c in ('秤台','柜台')):continue
            if key=='T/wrist' and not any(c in name for c in ('作台','桌','案')):continue
            priority=0 if '桌' in name or '柜台' in name else 1
            if key in ('T/chess','N/travelchess'):
                priority=-2 if '饭桌' in name else -1 if '桌' in name else 2
            if key=='A/cupstain' and '桶桌' in name:priority=-1
            cand.append((priority,item,room))
    for _,item,r in sorted(cand,key=lambda row:row[0]):
        model,u,_,ny,angle,*_=api.placement(item,0,3)
        for x,y,z,rot in _clear_areas(api,model,key):
            a=angle+rot
            cx=u+cos(angle)*x+sin(angle)*y
            cy=-ny+sin(angle)*x-cos(angle)*y
            cz=z+.001+_base(h,r)+item.get('离地',0)
            if _fit_frame(key,cx,cy,cz,a,rows):
                return _row(key,cx,cy,cz,a)


def _clear_areas(api,model,key):
    yield from _patches(api.table_mesh,model,key)
    for i in range(len(_surfaces(api.table_triangles,model))):
        yield from _patches(api.table_triangles,model,key,i)


@lru_cache(384)
def _surfaces(loader,model):
    # Some market counters have an overhanging top or built-in merchandise.
    # Look beyond the largest plane for usable horizontal work surfaces.
    tri=loader(model)
    face=tri[(np.ptp(tri[:,:,1],axis=1)<.0002)&(tri[:,0,1]>.27)&(tri[:,0,1]<1.21)]
    planes=[]
    for h in sorted(np.unique(np.round(face[:,0,1],4)),reverse=True):
        flat=face[abs(face[:,0,1]-h)<.00015][:,:,[0,2]]
        v=flat[:,1]-flat[:,0]
        w=flat[:,2]-flat[:,0]
        if abs(v[:,0]*w[:,1]-v[:,1]*w[:,0]).sum()<.03:continue
        surface=sh.union_all(sh.polygons(flat)).buffer(.0001)
        if surface.area<.015:continue
        above=tri[tri[:,:,1].max(axis=1)>h+.001][:,:,[0,2]]
        blocked=sh.union_all(sh.polygons(above)).buffer(.004) if len(above) else sh.Polygon()
        area=surface.difference(blocked).area
        if area>.009:planes.append((area,(float(h),surface,blocked)))
    return [p for _,p in sorted(planes,key=lambda item:-item[0])]


@lru_cache(4096)
def _patches(table_mesh,model,key,level=-1):
    """Surface/obstacle tests in GLB coordinates as in table_patch."""
    mesh=table_mesh(model) if level==-1 else _surfaces(table_mesh,model)[level]
    if mesh is None:return []
    z,surface,blocked=mesh
    if surface.is_empty:return []
    low,high=bounds(key)
    left,front,right,back=surface.bounds
    if (right-left)*(back-front)>23:return []
    u,v,w,d=low[0]-.002,-high[1]-.002,high[0]+.002,-low[1]+.002
    sh.prepare(surface)
    sh.prepare(blocked)
    options=[]
    for turn in (0,pi/2):
        for px,py in ((.5,.5),(.17,.17),(.83,.83),(.83,.17),(.17,.83),(.17,.5),(.83,.5),(.5,.17),(.5,.83)):
            x=left-u+(right-left-w+u)*px
            y=front-v+(back-front-d+v)*py
            box=sh.box(x+u,y+v,x+w,y+d)
            if surface.contains(box) and not blocked.intersects(box):options.append((x,y,z,turn))
        if not options:
            x,y=np.meshgrid(np.arange(left-u+.001,right-w,.023),np.arange(front-v+.001,back-d,.023))
            x,y=x.ravel(),y.ravel()
            if x.size:
                boxes=sh.box(x+u,y+v,x+w,y+d)
                ok=sh.contains(surface,boxes)&~sh.intersects(blocked,boxes)
                if ok.any():
                    ids=np.flatnonzero(ok)
                    for i in ids[::max(1,len(ids)//12)]:options.append((x[i],y[i],z,turn))
        u,v,w,d=v,-w,d,-u
    return options


def _stairs(h,key):
    st=h.get('楼梯') or {}
    if st.get('种')!='螺旋':return []
    l,f,r,b=st['范围']
    steps=st['每层'][0]
    count=steps['级数']
    worn=key=='A/stair'
    # Match Home.circular's 338° treads and outer handrail posts.
    start,end=(2,5) if worn else (0,count)
    result=[]
    for i in range(start,end):
        theta=math.radians(-90+338*(i+.5)/count)
        distance=(r-l)/2-(.371 if worn else .195)
        x=(l+r)/2+distance*cos(theta)
        y=(f+b)/2+distance*sin(theta)
        result.append(_row(key,x,y,(i+1)*steps['升']/count+.003,theta))
    return result


def _open_slot(h,site,key,rows):
    glass=site in ('l','g')
    low,high=bounds(key)
    choices=list(_openings(h,glass))
    if key=='A/mitts':
        room=next((_polygon(r) for r in _rooms(h) if r['名']=='门房'),None)
        if room is not None:choices.sort(key=lambda q:room.distance(sh.Point(*q[:2])))
    for x,y,a,opening in choices:
        width=opening.get('宽',.9)
        if glass:
            if opening.get('间') in ('厕所','洗澡间') or width<high[0]-low[0]+.075:continue
            if high[2]-low[2]>opening.get('高',1.12)-.04:continue
            z=opening.get('底',.9)+.003
            thickness=opening.get('墙厚',h['里面'][0].get('墙厚',.3))
            along=-(low[0]+high[0])/2
            depth=-thickness*(.82 if site=='g' else .5)
        else:
            if not (opening.get('面') or opening.get('大门') or opening.get('种')=='大门'):continue
            along=width/2+(.073 if site=='d' else -.002)
            z=0 if site=='j' else min(1.82,opening.get('高',2.1)-.19)
            depth=-.117 if site=='j' else .005
        for side in (1,-1):
            offset=along*side
            cx=x+cos(a)*offset-sin(a)*depth
            cy=y+sin(a)*offset+cos(a)*depth
            turn=a+(side*pi/2 if site=='j' else 0)
            if _fit_frame(key,cx,cy,z,turn,rows):return _row(key,cx,cy,z,turn)


def _wall_site(h,site,key,rows):
    low,high=bounds(key)
    half=(high[0]-low[0])/2+.022
    doors=list(_openings(h))
    windows=list(_openings(h,True))
    smoke=site=='b'
    done={}
    candidates=[]
    for room,poly,x,y,a,length in _walls(h,half):
        if length<2*half:continue
        if id(room) not in done:
            items=[(_item(q),q.get('高',2.),q.get('东西',q.get('型号',''))) for q in _furniture(h,room)]
            items.extend((_item(w),2.7,'挂件') for w in room.get('墙上',[]) if '范围' in w or '中' in w)
            stove=[p for p,_,name in items if '炉' in name or '灶' in name]
            done[id(room)]=items,stove
        items,stove=done[id(room)]
        if smoke and not stove:continue
        if room.get('类') in ('pass','过道') and smoke:continue
        ux,uy=cos(a),sin(a)
        limit=room.get('净高',h['里面'][0].get('净高',h['里面'][0].get('层高',2.48)-.19))
        h0=min(limit-high[2]-.05,1.95 if smoke else 1.59)
        if h0+low[2]<.61:continue
        anchors=[(length-2*half)*q+half for q in (.5,.03,.97,.25,.75)]
        if smoke:
            for shape in stove:
                pos=shape.centroid
                anchors.insert(0,max(half,min(length-half,(pos.x-x)*ux+(pos.y-y)*uy)))
        for along in anchors:
            px=x+ux*along
            py=y+uy*along
            dist=min((shape.distance(sh.Point(px,py)) for shape in stove),default=0) if smoke else 0
            if smoke and dist>1.35:continue
            if any(math.hypot(px-tx,py-ty)<half+d['宽']/2+.08 for tx,ty,_,d in doors):continue
            if any(math.hypot(px-tx,py-ty)<half+d['宽']/2+.04 and
                   h0+high[2]>d.get('底',0) and h0+low[2]<d.get('底',0)+d.get('高',1.6)
                   for tx,ty,_,d in windows):continue
            # Support model may be asymmetric in local y, e.g. a small
            # bracket shelf. Attach the rear face directly to the wall.
            dx=-(low[0]+high[0])/2
            dy=.003-low[1]
            cx=px+ux*dx-uy*dy
            cy=py+uy*dx+ux*dy
            if not _fit_frame(key,cx,cy,h0,a,rows):continue
            face=_rect(cx,cy,a,low,high)
            if not poly.covers(face):continue
            if any(height>h0+low[2]-.02 and p.distance(face)<.018 and not (smoke and ('炉' in name or '灶' in name))
                   for p,height,name in items):continue
            score=dist if smoke else min((math.hypot(px-i,py-j) for i,j,*_ in doors),default=1)
            if '机器' in room.get('名',''):score-=4
            if room.get('类') in ('pass','过道'):score+=2
            candidates.append((score,_row(key,cx,cy,h0+_base(h,room),a)))
            if not smoke:break
    if candidates:return min(candidates,key=lambda q:q[0])[1]


def _floor_site(h,site,key,rows):
    low,high=bounds(key)
    doors=list(_openings(h))
    gates=[(x,y) for x,y,_,d in doors if d.get('面') or d.get('种')=='大门' or d.get('大门')]
    options=[]
    want={'F/bluepaint':('画','写字桌','工作台'),'F/spots':('工作台','铁砧'),'F/boots':('床','炉')}.get(key,())
    stairs=(h.get('楼梯') or {}).get('范围')
    margin=.024
    for room in _rooms(h):
        poly=_polygon(room)
        if poly.is_empty:continue
        obstacles=[(_item(q),q.get('东西',q.get('型号',''))) for q in _furniture(h,room)]
        if stairs:obstacles.append((sh.box(*stairs),'楼梯'))
        focus=[p for p,name in obstacles if any(t in name for t in want)]
        if not focus and site=='e' and gates and min(poly.distance(sh.Point(*g)) for g in gates)>1.12:continue
        blocked=[p.buffer(margin) for p,name in obstacles]
        if high[2]>.035:
            blocked.extend(sh.Point(tx,ty).buffer(d['宽']*.5+.32) for tx,ty,_,d in doors)
        blocked.extend(_rect(tx,-ty,ta,*bounds(k)) for k,tx,tz,ty,ta in rows if tz<high[2]+.08)
        if blocked:poly=poly.difference(sh.union_all(blocked))
        if poly.is_empty:continue
        sh.prepare(poly)
        x0,y0,x1,y1=poly.bounds
        for angle in (0,pi/2):
            w,d=high[0]-low[0],high[1]-low[1]
            if angle:w,d=d,w
            if w>x1-x0 or d>y1-y0:continue
            step=max(.111,(x1-x0)/90,(y1-y0)/90)
            x,y=np.meshgrid(np.arange(x0+w*.5+.031,x1-w*.5,step),np.arange(y0+d*.5+.031,y1-d*.5,step))
            x,y=x.ravel(),y.ravel()
            if not x.size:continue
            valid=sh.contains(poly,sh.box(x-w*.5,y-d*.5,x+w*.5,y+d*.5))
            if not valid.any():continue
            x,y=x[valid],y[valid]
            score=np.minimum(x-x0,x1-x)
            score=np.minimum(score,np.minimum(y-y0,y1-y))
            if focus:score=.08*score+np.minimum.reduce([sh.distance(p,sh.points(x,y)) for p in focus])
            elif gates and site=='e':score=.3*score+np.minimum.reduce([np.hypot(x-i,y-j) for i,j in gates])
            if want and not focus:score+=6
            i=score.argmin()
            dx,dy=(low[:2]+high[:2])*.5
            px=x[i]-cos(angle)*dx+sin(angle)*dy
            py=y[i]-sin(angle)*dx-cos(angle)*dy
            rug=room.get('地毯') or {}
            lift=.019 if isinstance(rug,dict) and rug.get('范围') and sh.box(*rug['范围']).contains(sh.Point(px,py)) else .004
            options.append((score[i],_row(key,px,py,_base(h,room)+lift-min(0,low[2]),angle)))
    if options:return min(options,key=lambda q:q[0])[1]


def recover(h,site,key,used,rows,api):
    """Return append-only rows. Callers keep ownership of the note and counters."""
    if site=='a':return _stairs(h,key)
    if site=='t':
        row=_surface(h,key,rows,api)
        if not row and key=='T/chess':
            # A 23cm travel board fits on a small dining table alongside
            # the built-in place settings of the Maple district.
            row=_surface(h,'N/travelchess',rows,api)
        if not row:
            # A shallow wall shelf is used only if no clear tabletop survives.
            low,high=bounds(key)
            if high[1]-low[1]>.36 or high[0]-low[0]>.56:return []
            row=_wall_site(h,site,'R/'+key,rows)
    elif site in ('w','b'):
        row=_wall_site(h,site,key,rows)
        if not row and site=='b':
            # A ground-floor shop may have its stove in the flat above it.
            z=0
            for floor,flight in zip(h['里面'][1:],(h.get('楼梯') or {}).get('每层',[])):
                z+=flight['升']
                upper=dict(floor,底=floor.get('底',z))
                for kind in ('门','窗'):
                    openings=floor.get(kind,h.get('外观',{}).get(kind,[]))
                    upper[kind]=[dict(d,层=1) for d in openings if d.get('层',1)==floor['层']]
                row=_wall_site(dict(h,里面=[upper]),site,key,rows)
                if row:break
    elif site in ('j','d','g','l'):row=_open_slot(h,site,key,rows)
    elif site in ('e','f'):row=_floor_site(h,site,key,rows)
    else:return []
    return [row] if row else []


def retry(h,used,rows,notes,counters,api):
    for line in notes:
        if line[3]!='待定位':continue
        rule=next(((s,k) for s,k,t in api.MATCH if t in line[2]),None)
        if rule:
            s,k=rule
            family='A' if k in api.EXTRA else dict(l='L',g='L',j='W',d='W',w='W',t='T').get(s,'F')
            key=family+'/'+k
        else:
            s,key=next((s,k) for token,s,k in RULES if token in line[2])
        added=recover(h,s,key,used,rows,api)
        if added:
            rows.extend(added)
            counters.update(row[0] for row in added)
            line[3]='已放置局部细节'
