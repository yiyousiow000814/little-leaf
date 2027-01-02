"""Physical remnants of household routines in #740, in local metres.

Use actual supported positions. Don't invent a character, a readable inscription,
an invisible taste/sound, or an exterior landing to satisfy a note.
"""
from math import cos, sin, pi, tau

from mesh import Frame, shade
from trace_models import CLOTH, GOLD, INK, ring, vessel
import trace_lived as tl

OAK, BRASS, MILK = "945832", "c29353", "f3dfbb"
RED, TEAL, SAGE, BLUE = "a84734", "3e7876", "71934c", "4e6d89"
IRON, TWINE, RUSSET = "4c5153", "c99862", "ba7346"

# Prefix denotes support. 's' is a physical wall shelf. 'q' is a table
# surface only (a wall shelf would make the requested position incorrect).
_RULES = """
t bung 木桶塞子上刻着
w parasols 伞面都比别的地方宽
f catbed 猫睡的地方刚好
s dusty 最上层的罐子积了灰
f bitten 柴堆上总有一根
l cups 杯子的把手都朝着窗
l nuts 松鼠每天来窗台
q newspaper 报纸永远少
t comb 每把梳子
w vest 全家还穿着毛背心
t sketch 画错的地方不擦
s heaters 冬天卖暖炉
w postbelt 腰带上缝着小小的信筒
t tea 茶罐轻轻敲
w fishchart 病人送的鱼太多
t swatch 颜色最淡的那个
w salve 治翅膀酸
w lenses 放大镜挂在每个房间
w uniform 制服背后开了
w violin 有一把琴每天 拉琴
t bottled 最大的瓶子里
s toys 最下面一格的玩具
t bridge 床头那盆里有一座小桥
w curtain 门帘是第一次染坏的
t tap 孩子在旁边喝的是没有酒的
s thanks 谢他的人留下的东西
t borrowed 借来的锅
t offcuts 切下来的边边
w bittenhem 羊吃掉一角
w line 晾着的一条绳
w clocks 家里六只钟
f warmcat 毛衣先放在猫睡的地方
t handles 每个锅把都朝
t ballast 缸盖上压着的是船
t salted 饼边沾盐
w cuffs 裤脚永远卷着
bed sack 旧袋子洗软了 面粉袋洗过，做成了枕头
b warmcups 杯子倒扣在炉沿
f kindling 柴篮旁边
b slab 壁炉旁那块
f cistern 水缸最大的一只
w apron 围裙挂着的时候
t pruning 剪枝的剪刀放在
t cracked 破的蛋当天吃
t ribbon 剥下来的梨皮
t birds 每只鸟的眼睛
s cranes 学生折的纸鹭
t halfshell 椰壳当碗
t homework 作业用椰壳压着
f leaves 泡叶子的盆
t instant 泡面碗里
w keyring 有一把钥匙很久
w hats 客人忘了的帽子
w knees 裤子的膝盖
t olives 数数是用榄子
t paintlid 油漆桶盖子拿来
w cloth 擦玻璃的布
e shoes 厚鞋子两双
f umbrellabin 失物的伞
b mittens 手套晾在炉子边
w watch 钟旁边挂着一块板
t waves 作业本边上都有一点波浪
b brick 灶边放着一块
t shavings 木头花掉在茶里
f logs 柴照年份
w singed 绳子头都用火烧
w seaweed 木牌上绑着干掉
f filling 他家的水缸永远是满的
w hammer 锤子的把手缠了
w hats2 两顶斗笠，绑带颜色
bath fleet 浴缸旁边停着
t sandbox 沙盘上插着
t train 模型只差最后一节车厢
t cork 家里的杯子也都有一圈
t cone 没有织完的一头
s sixcars 六只小木车
t invoice 买了几颗蛋也有
w hat 旧的那顶补了又补
t smile 桶上的石头有一块
w skis 一副小滑雪板
bed suitcase 皮箱还放在床边
f chipbed 脚边的木屑
t spoon 第一把刻的勺子
e hoe 锄头立在门里
t bamboo 厨房的锅只煮笋
t riverstone 石头是溪里捡
w patchwork 补丁的颜色是按
bath brushes 孩子的牙刷
f cradle 摇篮以前是装茶的篓子
w schoolbag 书包先坐绳子
bed stars 铜边剪成小星星
t fares 每一班经过
b boots 靴子头都朝
f bench 第一副滑雪板锯短
b sorted 炉边的柴照粗细
b needles 炉子边的竹针
t candy 水碗旁边
s drug 晕船的药放在
w wheel 旧车轮，当衣架用
t bear 帽子模子有一个
w mute 船钟不敲了
f parcel 寄回来的空箱子
w orange 客厅的竹竿整个冬天
b carbon 自己用的炭 全村的炉子
b soot 接烟灰的旧锅
b mittens4 炉子旁边一直晾着四只手套
b tinder 写坏的纸拿来点
t ears 谱子上画着麦穗
s sugar 糖罐放得很高
w double 帽子有带子
w brooms 扫把用得最快
f roll 毯子卷着
s kettles 水壶一排
w slate 门边一张小黑板
q press 窗开着的时候，每张桌
q patches 膝盖补丁排
w skylight 天窗的拉绳
w velvet 墙角和灯罩
every nightlight 每个房间都有一盏小夜灯
bedfloor quilts 三张旧棉被
desk screen 工作台边挂着
w guide 扶手绳绕着
t startbox 换下来的灯窗玻璃
bedfloor pillow 天窗下面放着枕头
w oldlamp 最里面那盏灯
j tally 门板里面刻着
w lever 拉杆上绑着
l kitty 窗边一只猫
t birdhome 一只飞不走的
j growth 门背后量过 楼上门框的铅笔线
f cushions 绷架两边的坐垫
t incubator 打坏的灯拿来
f cradle2 摇篮的绳子
e grid 门里面的木格子
d thread 门闩上绑着
w shovel 木铲的柄上
w plaques 木牌翻到背面
d testpaint 大门上五种
j tide 门背后一排刻痕
g print 刻坏的花版
w plaster 自己家的墙反而最后补
w bent 梁上挂着弯坏
g crooked 窗上挂着自己做坏
d repaint 门上刮开
w glider 天花板上挂着一只飞不起来
e worn 他的鞋后跟
w bass 四种乐器
w boards 每块修好的板
w hatfish 帽子和鱼
w floats 走廊的栏杆上
w coat 肩膀上两条磨白
guard duett 琴凳有两个高度
bath clipping 插在厕所的小瓶
w clock 每一只都比真的时间
f dogmat 狗的垫子
guard ladder 梯子第三级最旧
w scarf 织错的那一条
w furcoat 衣服上永远粘着
l figures 窗台上站着去年的
t logbook 本子上写满方向
l cats 猫会坐成一排
t bowlcat 猫被罚过
w grasscoat 衣服上总有草屑
w thick 毛衣很厚
t bean 掉到柜子底下
w lights 天花板的灯是六种
t ticket 针线盒里放着
w dungarees 工作服硬得
e rolls 给夜班的人
f iceslab 试穿的地方
w mouse 天花板的钩上
guard anvil 铁砧有一边
guard benchsteps 黑板下面有一排
w petals 同一朵花画了
w candle 蜡烛照故事
w net 补过的地方用蓝线
w badges 墙上贴着的不是奖状
guard rice 每家的米袋绑
w rope 孩子跳的绳
q crayon 作业本下面压着一张
t stew 草屑掉在汤里
w calendar 日历只圈
l onion 裂掉的陶管
q cloths 桌上的布分两种
t sew 中间的针脚
q pencil 铅笔绑着绳子
t guest 留言本里有一半
w socks 少了一只的袜子
b hotcat 袜子和猫都
s vacuum 热水瓶有四个
w fungi 认不得的蘑菇
t shallow 孩子的篮子
w ring12 钥匙挂了十二把
t scissors 剪刀小得
t bigbook 最重的那本书
s mugs 柜子里的杯子每隔
w badthread 每件毛衣里
w beans 那种豆子十年
bedfloor embroidery 窗格子的样子绣在
t lunch 空的便当盒
w mirror 信夹在镜子边
w drugbox 晕车的药放在
w thermometer 温度计停在
d mitten 钟绳的手套
w fog 墙上记着哪几天雾
guard stones 每块压缸的石头 缸盖上的石头按大小
f large 最大的筐
w raincoat 雨衣打八折
guard signless 有一缸没有
t heavy 写到一半的那张纸
q board 案板中间凹
w bowls 八只碗八
w wet 大家的湿衣服
b boots 靴子永远放在炉
w dryhat 帽子上别着一朵
bed radio 床边的收音机
w paddle 船借出去了
t nest 蛋放在旧帽子
w buttons 全家的衣服扣子
t bread 那条面包切
f mixed 孩子的积木
t pens 笔筒里最短
w lever3 三根拉杆
t apples 报纸包苹果
w scarf 忘了带走的围巾
l kitty 猫不准进来
s dyed 每一罐颜色
t ball 针插是一颗
b straw 靶子换下来
t film 剪下来的胶片
t ladle 汤勺比锅
t goose 白布洗过
s fish 墙角有一箱给猫
t ink 砚台中间
t cups 茶总是泡两杯
w twin 两只大表
w clock 大钟快两分钟
w plaques 时刻表是一块块
s sugar 焦糖罐放在
desk screen 工作台边有一块布帘
w guide 每一摊都有一根绳
w guide 门里面拉了一根绳
w rope 量水的绳上
w cupshelf 杯子自己拿
t cards 广播桌上有一排
t candybox 塔底下常有一小包点心
w pencilboard 值班室的地图
w spoonpair 打饭的勺子有两种
f oldbox 最里面那只箱子
e roll 门口那条毯子
w keyfloat 钥匙都绑着浮木
bed clock 怀表挂在床头
bed bell 床头一根绳 床头的铃线
e linewater 地上常年有一条水线
w blind 屋里从门到床也拉
w lantern 梁上挂下来的东西
w gloves 一双专门踩凉地
w marks 海鸥来过，所以最上面
t plant 水面上永远浮着一片
t lowpot 锅底有别人家
keys ivory 琴上只有右边几个键
bed pearls 床头一只玻璃瓶
w railrug 一条毯子搭在栏杆
guard meter 气压计旁边钉着
b preheat 第一炉的时间
t roast 烤裂的栗子
t registry 名册最后一行
stairstack winter 十二只小垫子叠
w overlong 一只袖子织了两遍
guard cookiechair 天花板下少了三个饼
w tryon 试穿的毛衣
t scraps 补毛衣剩下的线
w gauge 每上一层，墙上就
t guest19 留言本已经写到
w hooks 挂竹子的钩子
w paperchain 一串纸鹤已经褪
q crease 折纸桌的边
e statue 石头猫的背
e littlebowls 七只石碗
guard strawman 吊床旁边坐着
t visit 两副碗筷
l beacon 窗边的灯开到很晚
guard bundle 稻草按捆卖
w sparks 九盏火种灯
guard paired 孙子的小凳子
f sealed 木头的切面都涂了蜡
e wrapped 一把锄头的柄
t clog 一只修好的木拖鞋
sink moss 水龙头下面的石头
w oar 最弯的那支
"""
RULES = [(token,site,'Y/'+key)
         for site,key,*terms in (row.split() for row in _RULES.strip().splitlines()) for token in terms]


def accessible_levels(h):
    """All surveyed floors, with each room and opening in its original frame."""
    yield h
    z=0.
    flights=(h.get('楼梯') or {}).get('每层',[])
    for i,fl in enumerate(h['里面'][1:]):
        if i<len(flights):z+=flights[i]['升']
        elif '底' in fl:z=fl['底']
        else:break
        elevated=dict(fl,底=fl.get('底',z))
        for kind in ('门','窗'):
            data=fl.get(kind,h.get('外观',{}).get(kind,[]))
            elevated[kind]=[dict(d,层=1) for d in data if d.get('层',1)==fl['层']]
        yield dict(h,里面=[elevated])


def local_room(h,site,key,rows):
    for home in accessible_levels(h):
        first=home['里面'][0]
        rooms=[]
        for room in first['房间']:
            if site=='bath':
                relevant=room.get('类') in ('bath','wc') or any(t in room.get('名','') for t in ('浴','厕所','洗澡'))
            elif site=='desk':
                relevant=any('工作台' in q.get('东西','') for q in tl._furniture(home,room))
            else:
                relevant=any('床' in q.get('东西','') for q in tl._furniture(home,room))
            if relevant:
                rooms.append(dict(room,家具=tl._furniture(home,room),类='work',名=''))
        if rooms:
            restricted=dict(home,里面=[dict(first,房间=rooms)])
            if key.endswith(('suitcase','sack')) or site=='bedfloor':
                row=tl._floor_site(restricted,'f',key,rows)
            else:
                row=tl._wall_site(restricted,'w',key,rows)
            if row:return row


def by_hammock(h,key,rows):
    import trace_fit
    for room in tl._rooms(h):
        for q in tl._furniture(h,room):
            if '吊床' not in q.get('东西',''):continue
            left,bottom,right,top=tl._item(q).bounds
            # Angle the little stool into the room, facing the foot of the hammock.
            for x in (left-.32,right+.32,left+.31,right-.31):
                for y in ((top+bottom)*.5,bottom-.41):
                    a=pi+.22 if x<left else pi-.21
                    z=trace_fit.lift(h,room,x,y)
                    if trace_fit.valid(h,room,key,x,y,z,a,rows,clear=.083):
                        return tl._row(key,x,y,z,a)
    return trace_fit.plinth(h,'guard',key,rows)


def ski_wall(h,key,rows):
    # In snow huts the roof dips below wall height in the corners. Prefer
    # waist height above a sled or low chest, well clear of both eaves.
    from math import hypot
    lo,hi=tl.bounds(key)
    span=hi[0]-lo[0]
    options=[]
    windows=list(tl._openings(h,True))+list(tl._openings(h))
    for room,poly,x,y,a,length in tl._walls(h,span*.5):
        if length<span+.08:continue
        furniture=[(tl._item(p),p.get('高',2.1)) for p in tl._furniture(h,room)]
        for s in (0.,.2,-.2,.35,-.35,.465,-.465):
            along=length*.5+(length-span-.08)*s-(hi[0]+lo[0])*.5
            u=x+along*cos(a)-(.008-lo[1])*sin(a)
            v=y+along*sin(a)+(.008-lo[1])*cos(a)
            if any(hypot(u-g,v-t)<span*.5+d['宽']*.5+.08 for g,t,_,d in windows):continue
            footprint=tl._rect(u,v,a,lo,hi)
            if not poly.covers(footprint):continue
            obstacle=max((z for shape,z in furniture if shape.distance(footprint)<.04),default=0.)
            z=max(.93,obstacle-lo[2]+.031)
            if z>1.545 or not tl._fit_frame(key,u,v,z,a,rows):continue
            gap=(.5-abs(s))*(length-span)
            score=z+max(.0,.84-gap)*.74
            # Above a tall boot rack the back corner drops into the roof.
            # The swept-up entrance end has room for the binding and tip.
            if obstacle>1 and length<3:
                score+=abs(s-.2)*1.4
            options.append((score,tl._row(key,u,v,z,a)))
    if options:return min(options,key=lambda pair:pair[0])[1]


def on_keys(h,key,rows,api):
    """Only apply wear to the exposed tips of measured right-hand white keys."""
    import shapely as sh
    for room in tl._rooms(h):
        for q in tl._furniture(h,room):
            if '琴' not in q.get('东西','') or not q.get('型号') or '放大' in q:continue
            model,u,_,n,a,*_=api.placement(q,0,3)
            for z,s,b in tl._surfaces(api.table_triangles,model):
                if not .56<z<.86:continue
                # On the survey's reed organ the rightmost ivory is 70 mm
                # wide at a 76 mm pitch. Other horizontal strips may be
                # one surface, so check each footprint against the actual union.
                if len(sh.get_parts(s))<3:continue
                tip=max((g.bounds for g in sh.get_parts(s)),key=lambda b:b[2])
                if not (.065<tip[2]-tip[0]<.077 and .19<tip[3]-tip[1]<.21):continue
                cx=(tip[0]+tip[2])*.5-.076
                cy=tip[3]-.031
                tips=[sh.box(cx+i*.076-.014,cy-.021,cx+i*.076+.014,cy+.021) for i in (-1,0,1)]
                if not all(s.contains(t) and not b.intersects(t) for t in tips):continue
                x=u+cx*cos(a)+cy*sin(a)
                y=-n+cx*sin(a)-cy*cos(a)
                height=tl._base(h,room)+q.get('离地',0)+z+.001
                if tl._fit_frame(key,x,y,height,a,rows):return tl._row(key,x,y,height,a)


def sink_foot(h,key,rows):
    import trace_fit
    for home in accessible_levels(h):
        for room in home['里面'][0]['房间']:
            for q in tl._furniture(home,room):
                if not any(t in q.get('东西','') for t in ('水槽','洗手盆','洗手台')):continue
                l,b,r,t=tl._item(q).bounds
                for x,y,a in (((l+r)*.5,b-.058,0),((l+r)*.5,t+.058,pi),
                              (l-.058,(b+t)*.5,-pi/2),(r+.058,(b+t)*.5,pi/2)):
                    z=trace_fit.lift(home,room,x,y)
                    if trace_fit.valid(home,room,key,x,y,z,a,rows,clear=.006):return tl._row(key,x,y,z,a)


def supplement(h,rows,notes,counters,api):
    for line in notes:
        if line[3] not in ('待处理','待定位'):
            continue
        match=next(((site,key) for token,site,key in RULES if token in line[2]),None)
        if not match:
            continue
        site,key=match
        if site=='every':
            # Attach a sconce in each enclosed room, even the small store.
            first=h['里面'][0]
            found=0
            for room in first['房间']:
                if any(w in room.get('名','') for w in ('楼梯','电梯','阳台','院子','露台')):continue
                part=dict(room,家具=tl._furniture(h,room),类='work',名='')
                local=dict(h,里面=[dict(first,房间=[part])])
                row=tl._wall_site(local,'w',key,rows)
                if row:
                    found+=1
                    counters[key]+=1
                    rows.append(row)
            if found:line[3]='已放置局部细节'
            else:line[3]='待定位'
            continue
        if key=='Y/strawman':
            row=by_hammock(h,key,rows)
        elif site=='stairstack':
            row=stair_stack(h,key,rows)
        elif key=='Y/skis':
            row=ski_wall(h,key,rows)
        elif site=='guard':
            import trace_fit
            row=trace_fit.plinth(h,site,key,rows)
        elif site in ('bed','bath','bedfloor','desk'):
            row=local_room(h,site,key,rows)
        elif site=='keys':
            row=on_keys(h,key,rows,api)
        elif site=='sink':
            row=sink_foot(h,key,rows)
        elif site=='q':
            row=tl._surface(h,key,rows,api)
        elif site=='s':
            row=tl._wall_site(h,'w','R/'+key,rows)
        else:
            placed=tl.recover(h,site,key,set(),rows,api)
            row=placed[0] if placed else None
        if row:
            counters[row[0]]+=1
            rows.append(row)
            line[3]='已放置局部细节'
        else:
            line[3]='待定位'


def disk(f,x,y,z,r,h,c,r2=None):
    f.rod((x,y,z),(x,y,z+h),r,c,r2,n=12)


def pot(f,c=TEAL,s=.073,full=False):
    vessel(f,0,0,c,s,full)
    ring(f,0,0,s*.49,s*.794,MILK,wire=s*.034)


def jar(f,c,scale=1.,open_top=False):
    r=.048*scale
    disk(f,0,0,0,r*.75,.053*scale,c,r)
    disk(f,0,0,.053*scale,r,.035*scale,c,r*.64)
    disk(f,0,0,.088*scale,r*.63,.014*scale,OAK if not open_top else INK)
    ring(f,0,0,.088*scale,r*.685,GOLD,wire=.003)


def strap(f,x,z,side):
    f.rod((x,.043,z),(x+.037*side,.065,z-.136),.007,RED,n=5)


def ledge(f,w=.36,d=.145):
    f.b(0,d*.5,-.015,w,d,.03,OAK)
    for s in [-1,1]:
        f.rod((s*w*.36,.01,-.102),(s*w*.36,d*.89,-.017),.012,TWINE,n=5)
    return f.sub(0,d*.51,0)


def wheel(f,x,y,z,r):
    ring(f,x,y,z,r,OAK,True,.008)
    for j in range(4):
        a=pi*j/4
        f.rod((x-r*cos(a),y,z-r*sin(a)),(x+r*cos(a),y,z+r*sin(a)),.004,BRASS,n=4)
    f.rod((x,y-.018,z),(x,y+.018,z),.012,BRASS)


def fish(f,x,z,scale,c):
    p=f.sub(x,.018,z)
    p.ball(0,0,0,scale,c,.11,.47,n=9)
    p.tri((-scale*.71,0,0),(-scale*1.36,0,scale*.48),(-scale*1.36,0,-scale*.38),c)
    p.ball(.56*scale,.085*scale,.12*scale,.081*scale,INK)


def scarf(f,w,h,c,damaged=False):
    for i in range(9):
        x=w*(i-4)/9
        drape=h*(.82 if damaged and i<2 else 1+.015*sin(i*2))
        y=.059+.015*cos(i*2.71)
        f.b(x,y,-drape/2,w/9+.002,.034,drape,shade(c,.94+.065*cos(i*2.71)))
        f.b(x,y,-drape+.034,w/9+.002,.036,.015,MILK)


def basket(f,r):
    from trace_finish import basket as woven
    woven(f,r)


def folded(f,w,d,z,c):
    f.b(0,0,z+.024,w,d,.048,c)
    for side in (-1,1):
        f.rod((side*w*.5,-d*.5,z+.024),(side*w*.5,d*.5,z+.024),.024,c,n=8)
    f.b(.18*w,0,z+.024,.022,d+.004,.052,MILK)

def jacket(f,c,worn,drop):
    # Wool on a hooked wooden hanger. Armholes dip towards the chest.
    f.rod((0,.051,.002),(0,.051,-.042),.005,BRASS)
    for side in (-1,1):
        f.rod((0,.051,-.041),(.154*side,.051,-.098),.011,TWINE)
        shoulder=.141*side
        f.rod((shoulder,.058,-.096),(.059*side,.059,-.062),.026,c)
        for j in range(8):
            x0=.018*j*side
            x1=.018*(j+1)*side
            def collar(x):
                t=abs(x)
                return -.168+1.93*t if t<.054 else -.066-(t-.054)*.36
            hem=-drop+(.068 if side>0 and worn and j>5 else .007*sin(j))
            def rib(x,z):
                curve=1-abs(x)/.144
                return (x,.066+.024*curve+.006*cos(x*125),z)
            p=shade(c,.99+.043*cos(j*2))
            f.q(rib(x0,collar(x0)),rib(x1,collar(x1)),rib(x1,hem),rib(x0,hem),p)
            a,b=rib(x0,hem+.018),rib(x1,hem+.018)
            f.rod(a,b,.005,MILK)
            if j<4:f.rod(rib(x0,collar(x0)),rib(x1,collar(x1)),.008,MILK)
        if worn or c!=RED:
            f.rod((.139*side,.064,-.093),(.204*side,.065,-drop+.087),.047,c,.035,n=9)
            f.rod((.204*side,.065,-drop+.087),(.208*side,.065,-drop+.111),.038,MILK)
        else:
            f.rod((.143*side,.066,-.1),(.143*side,.066,-.2),.006,TWINE)
        f.rod((.071*side,.093,-.293),(.114*side,.084,-.264),.006,TWINE)
    f.rod((0,.101,-.168),(0,.101,-drop),.008,shade(c,.74))
    for i in range(5):f.ball(0,.11,-.183-i*.046,.009,BRASS)


def wall_skis(f):
    # Two wall saddles. A low 2.1 m cabin has no room for upright skis.
    for j in (-1,1):
        f.b(.298*j,.016,0,.044,.032,.589,OAK)
        for i in range(4):
            z=(1.5-i)*.126
            f.b(.298*j,.064,z-.053,.045,.091,.021,BRASS)
            f.b(.298*j,.111,z-.034,.042,.018,.056,TWINE)
    for i in range(4):
        z=(1.5-i)*.126
        stop=.423 if i<2 else .633
        c=TEAL if i<2 else RUSSET
        f.b(0,.054,z,stop*2,.039,.092,c)
        f.rod((stop-.019,.054,z),(stop+.102,.107,z),.044,c,.021,n=8)
        f.b(-.101,.087,z,.152,.042,.059,INK)
        f.b(-.13,.113,z,.043,.017,.065,BRASS)
        for j in (-1,1):f.b((stop-.067)*j,.074,z,.033,.007,.092,MILK)


def kitten(f,c):
    f.ball(0,0,.083,.082,c,.83,1.01,n=9)
    f.ball(.021,.012,.171,.074,c,.89,.84,n=9)
    for side in (-1,1):
        x=.021+.046*side
        f.rod((x,.012,.205),(x+.014*side,.012,.261),.024,c,.002)
        f.rod((.021+.021*side,.074,.171),(.021+.036*side,.07,.176),.003,INK)
        f.ball(side*.036,.057,.021,.021,MILK,1.2,.9)
    tail=(-.068,0,.068)
    for q in [(-.128,.025,.048),(-.162,.013,.021),(-.185,.041,.026)]:
        f.rod(tail,q,.014,c)
        tail=q


def lamp(f,c,r):
    disk(f,0,0,-.07,r*.7,.027,IRON)
    f.ball(0,0,0,r,c,rz=1.12,n=8)
    disk(f,0,0,.042,r*1.12,.048,BRASS,r*.53)
    for i in range(4):
        a=i*pi*.5
        f.rod((cos(a)*r,sin(a)*r,-.046),(cos(a)*r,sin(a)*r,.051),.004,OAK)


def oddments(f,k):
    if k in ('skylight','guide','lever','lights','oldlamp','nightlight','bent','floats','glider','velvet'):
        w=.78 if k in ('guide','floats') else .18
        if k=='lights':w=1.24
        f.b(0,.02,.02,w,.042,.052,OAK)
        if k in ('lights','oldlamp','nightlight','velvet'):
            for i in range(6 if k=='lights' else 1):
                p=f.sub((i-2.5)*.195 if k=='lights' else 0,0)
                z=-.167-.061*sin(i*2) if k=='lights' else -.119
                p.rod((0,.026,.014),(0,.148,.014),.014,BRASS)
                p.rod((0,.148,.014),(0,.148,z+.048),.007,IRON)
                lamp(p.sub(0,.148,z),'bda36f' if k=='oldlamp' else 'ffdf94',.061+.013*cos(i*2))
                if k=='velvet':
                    for j in range(18):
                        a=tau*j/18
                        p.rod((.078*cos(a),.148+.078*sin(a),z+.043),(.093*cos(a),.148+.093*sin(a),z+.051+.006*sin(j*4)),.002,MILK)
        elif k in ('guide','floats'):
            last=None
            for i in range(13):
                a=.061*(i-6)
                z=-.052*sin(pi*i/12)-.034
                q=(a,.089,z)
                if last:f.rod(last,q,.01,TWINE)
                if i in (0,12):f.rod((a,.02,.02),q,.018,BRASS)
                if k=='floats' and i%2==1:
                    f.ball(a,.089,z-.052,.048,RED if i%4==1 else MILK)
                last=q
        elif k=='skylight':
            f.rod((0,.03,.03),(0,.065,.03),.014,BRASS)
            f.rod((0,.065,.03),(0,.067,-.465),.004,TWINE)
            disk(f,0,.067,-.495,.043,.062,GOLD,.011)
            f.ball(0,.067,-.501,.013,BRASS)
        elif k=='lever':
            for i in range(4):
                x=(i-1.5)*.043
                f.rod((x,.023,0),(x,.14,-.075),.007,IRON)
                f.ball(x,.14,-.075,.015,OAK)
                f.b(x,.13,-.139,.024,.007,.122,CLOTH[i])
        elif k=='bent':
            for j in range(9):
                def p(i):return (.095*cos(.6*i+1.5),.049,.102*sin(.6*i+1.5)-.103)
                f.rod(p(j),p(j+1),.011,BRASS)
        else:
            f.rod((0,.026,0),(0,.078,-.25),.004,TWINE)
            f.rod((0,.018,-.25),(0,.225,-.25),.016,TWINE)
            for s in (-1,1):
                f.tri((0,.024,-.25),(.311*s,.051,-.19),(0,.145,-.25),MILK)
                f.tri((0,.156,-.25),(.107*s,.201,-.228),(0,.219,-.25),TEAL)
    elif k in ('screen','coat','furcoat','grasscoat','thick','dungarees','scarf'):
        f.b(0,.019,0,.457,.041,.037,OAK)
        if k in ('screen','scarf'):
            scarf(f,.454 if k=='screen' else .145,.642,'997151' if k=='screen' else RED)
            if k=='scarf':f.b(.027,.087,-.52,.043,.019,.065,SAGE)
        else:
            jacket(f,BLUE if k!='thick' else TEAL,False,.454)
            if k=='coat':
                for s in (-1,1):f.rod((s*.094,.081,-.08),(s*.123,.079,-.154),.011,MILK)
            if k=='dungarees':
                for s in (-1,1):scarf(f.sub(s*.079,0,-.44),.132,.432,BLUE)
            if k in ('grasscoat','furcoat'):
                for i in range(17):
                    x=.124*sin(i*4)
                    z=-.28+.129*cos(i*.924)
                    f.rod((x,.105,z),(x+.009,.107,z-.023),.002,MILK if k=='furcoat' else TWINE)
    elif k in ('kitty','cats','bowlcat'):
        n=3 if k=='cats' else 1
        for i in range(n):kitten(f.sub(.288*(i-(n-1)*.5),0),[RUSSET,TWINE,IRON][i])
        if k=='bowlcat':pot(f.sub(.183,0),TEAL,s=.06,full=True)
    elif k in ('pillow','quilts','cushions','dogmat'):
        if k in ('pillow','quilts'):
            for j in range(3 if k=='quilts' else 1):
                p=f.sub(.013*cos(j),0,j*.05,.085*sin(j*3))
                folded(p,.409,.294,0,[TEAL,TWINE,RED][j])
                p.b(-.061,.016,.05,.087,.094,.007,MILK,rot=.108)
        else:
            for i in range(1 if k=='dogmat' else 2):
                p=f.sub((i-.5)*.333 if k=='cushions' else 0,0)
                p.ball(0,0,.031,.155,TWINE,.84,.21,n=11)
                for j in range(6):
                    p.b(-.084+.033*j,.079,.052,.018,.006,.005,RED if i==0 else BLUE)
    elif k in ('startbox','birdhome','incubator','clipping','bean','figures'):
        if k=='clipping':f=ledge(f,.205,.17)
        if k=='figures':
            for i in range(3):bird(f.sub(.15*(i-1),0),CLOTH[i],True)
        elif k in ('incubator','birdhome'):
            disk(f,0,0,0,.109,.02,TWINE)
            bird(f.sub(0,0,.02),GOLD if k=='incubator' else BLUE,True)
            if k=='incubator':
                for i in range(5):
                    a=tau*i/5
                    f.rod((.103*cos(a),.103*sin(a),.014),(.064*cos(a),.064*sin(a),.155),.004,BRASS)
                disk(f,0,0,.154,.074,.035,IRON,.033)
                ring(f,0,0,.193,.024,BRASS,True,.004)
        else:
            n=6 if k=='startbox' else 1
            if n==6:
                f.b(0,0,.018,.369,.192,.036,OAK)
                for x in [-.18,.18]:
                    for y in [-.09,.09]:
                        f.b(x,y,.128,.013,.015,.241,BRASS)
                        f.rod((x,y,.243),(x,0,.296),.008,BRASS)
                f.b(0,0,.297,.373,.015,.015,BRASS)
            for i in range(n):
                p=f.sub((i%3-1)*.105 if n>1 else 0,.087*(i//3-.5) if n>1 else 0,.036 if n>1 else 0)
                if n==1:jar(p,TEAL,.92)
                else:disk(p,0,0,0,.025,.061,CLOTH[i],.039)
                h=.205 if k=='clipping' else .117+.035*cos(i)
                p.rod((0,0,.053),(.018,0,h),.004,SAGE)
                for s in [-1,1]:p.ball(.013+.019*s,0,h-.025,.021,SAGE,.63,.43)
                if k=='clipping':petal(p,.018,0,h,RED)
    elif k in ('tally','growth','tide','testpaint','repaint','thread'):
        if k in ('growth','tally','tide'):
            f.b(0,.003,.67,.057,.008,1.34,OAK)
            for j in range(11):
                z=(.51+.062*j if k=='growth' else .074+.033*j if k=='tide' else .75+.035*j)+.017*sin(j*4)
                f.b(-.006,.012,z,.032+.011*cos(j*2),.009,.006,MILK if j%2 else TWINE)
        elif k=='thread':
            f.b(0,.007,-.378,.045,.019,.052,IRON)
            ring(f,0,.03,-.438,.052,RED,True,.005)
            for j in (-1,1):f.rod((0,.034,-.487),(.019*j,.041,-.546),.005,RED)
        else:
            for j in range(7 if k=='repaint' else 5):
                f.b(.007*sin(j*2),.011,-.115-.021*j,.051,.012,.022,CLOTH[j%len(CLOTH)])
    elif k in ('print','crooked'):
        f.b(0,0,.071,.175,.013,.139,TWINE if k=='print' else MILK)
        for j in range(4):f.b(0,.01,.03+.024*j,.16,.003,.006,RED if k=='print' else SAGE,rot=.035*sin(j))
        if k=='crooked':
            f.rod((-.078,.017,.079),(.078,.017,.104),.005,OAK)
        else:
            for j in (-1,1):f.ball(.042*j,.014,.066,.021,RED,.25)
    elif k=='plaster':
        for i in range(9):
            x=.064*(i%3-1)+.024*(i//3%2)
            z=-.046*(i//3)
            f.b(x,.006,z,.059,.013,.041,[RUSSET,'bb8b6e',OAK][i%3])
        for j in range(8):
            a=tau*j/8
            f.ball(.125*cos(a),.003,-.052+.087*sin(a),.041,'cfbd9e',.16,.73)
    elif k in ('shovel','oar','plaques','boards','hatfish'):
        f.b(0,.012,0,.49,.026,.039,OAK)
        if k in ('shovel','oar'):
            f.rod((0,.023,.026),(0,.049,-.65),.015,TWINE)
            if k=='shovel':
                f.b(0,.053,-.691,.191,.024,.189,TWINE)
                for j in range(4):
                    f.b(0,.057,-.113-.052*j,.023,.007,.005,INK)
            else:
                f.rod((0,.047,-.579),(.074,.041,-.812),.013,TWINE,.056)
                f.ball(.071,.044,-.792,.071,OAK,.36,1.6)
        elif k=='hatfish':
            f.rod((-.111,.028,-.02),(-.111,.076,-.02),.01,BRASS)
            f.rod((-.111,.04,-.136),(-.111,.058,-.132),.123,TEAL)
            f.rod((-.111,.059,-.132),(-.111,.125,-.131),.068,SAGE,.055)
            f.rod((.12,.027,0),(.12,.032,-.077),.006,BRASS)
            fish(f,.12,-.102,.085,TEAL)
        else:
            for i in range(4):
                p=f.sub((i-1.5)*.107,0)
                p.rod((0,.015,0),(0,.047,-.067),.004,TWINE)
                p.b(0,.044,-.141,.096,.024,.185,SAGE if i==1 and k=='plaques' else TWINE)
                if k=='boards':
                    for j in range(5):
                        p.rod((-.041+.016*j,.058,-.133+.015*sin(j*1.25)),(-.025+.016*j,.058,-.133+.015*sin((j+1)*1.25)),.004,BLUE,n=4)
                elif i!=1:p.ball(0,.057,-.095,.018,TEAL,.44)
    elif k in ('clock','bass','mouse'):
        f.b(0,.021,0,.205,.043,.06,OAK)
        if k=='clock':
            f.rod((0,.026,-.095),(0,.082,-.095),.155,OAK,n=16)
            f.rod((0,.082,-.095),(0,.091,-.095),.136,MILK,n=16)
            for j in range(12):
                a=tau*j/12
                f.ball(.11*cos(a),.092,-.095+.11*sin(a),.009,BRASS)
            f.rod((0,.099,-.095),(.068,.099,-.022),.005,INK)
            f.rod((0,.1,-.095),(-.051,.1,-.078),.007,INK)
        elif k=='mouse':
            f.rod((0,.024,0),(0,.049,-.177),.006,OAK)
            f.ball(0,.052,-.192,.066,TEAL,.68,.79)
            for s in (-1,1):f.ball(s*.036,.043,-.146,.026,TWINE,.46)
        else:
            f.b(0,.052,-.201,.036,.029,.447,OAK)
            f.ball(0,.05,-.401,.096,TWINE,.42,1.45,n=8)
            f.ball(0,.05,-.524,.123,TWINE,.39,1.02,n=8)
            f.ball(0,.095,-.417,.037,INK,.17)
            f.b(0,.091,-.518,.091,.026,.014,OAK)
            for x in (-.009,.009):f.rod((x,.076,0),(x,.111,-.518),.002,MILK)
    elif k in ('duett','benchsteps','ladder','anvil'):
        if k=='ladder':
            for j in (-1,1):f.rod((.153*j,.191,0),(.153*j,.023,1.17),.022,OAK)
            for i in range(5):
                f.b(0,.17-.032*i,.152+.22*i,.314,.059,.028,TWINE if i!=2 else '977150')
                if i==2:f.ball(.035,.104,.605,.071,'67503c',.28,.059)
        elif k=='anvil':
            disk(f,0,0,0,.186,.381,OAK,.15)
            ring(f,0,0,.301,.164,IRON,wire=.014)
            f.b(0,0,.391,.26,.177,.063,IRON)
            f.b(0,0,.455,.179,.148,.129,INK)
            f.b(0,0,.542,.315,.157,.077,IRON)
            f.rod((.147,0,.532),(.276,0,.562),.061,IRON,.013)
            f.rod((-.15,0,.535),(-.212,0,.512),.042,IRON,.031)
        else:
            for i in range(2 if k=='duett' else 3):
                p=f.sub((i-.5)*.367 if k=='duett' else (i-1)*.319,0)
                h=.41-.103*i if k=='duett' else .169
                p.b(0,0,h,.316 if k=='duett' else .247,.209,.041,TWINE)
                if k=='duett':
                    p.ball(0,0,h+.023,.155,OAK if i==0 else TEAL,.674,.258,n=10)
                for x in (-.095,.095):
                    for y in (-.073,.073):p.rod((x,y,0),(x*.91,y*.91,h),.019,OAK)
    elif k in ('rolls','worn','cradle2','grid','iceslab'):
        if k=='worn':
            boots(f,2,False)
            f.b(.047,-.062,.021,.082,.021,.018,TWINE)
        elif k=='iceslab':
            f.b(0,0,.015,.533,.359,.03,'92b3bf')
            f.b(.04,.011,.031,.371,.241,.004,'a5c4cf')
        elif k=='grid':
            f.ball(0,0,.003,.206,'718d98',.524,.016,n=9)
            for i in range(6):f.b(.064*(i-2.5),0,.015,.038,.186,.024,OAK)
            for j in (-1,1):f.b(0,j*.084,.025,.391,.026,.024,TWINE)
        elif k=='cradle2':
            floor_props(f,'cradle')
            for s in (-1,1):
                f.rod((s*.125,0,.018),(s*.125,0,.221),.009,TWINE if s<0 else TEAL)
                f.rod((s*.125,0,.221),(0,0,.263),.009,TWINE if s<0 else TEAL)
        else:
            basket(f,.168)
            for j in range(6):
                f.ball(.103*cos(tau*j/6),.103*sin(tau*j/6),.149,.049,TWINE,1,.754)
    elif k in ('ticket','logbook'):
        slab(f,OAK)
        f.b(0,0,.011,.228,.15,.01,MILK)
        if k=='ticket':
            for i in range(4):
                disk(f,.046*(i-1.5),-.032,.016,.019,.034,CLOTH[i])
            f.b(.014,.034,.022,.11,.051,.011,'ecba71',rot=.098)
            f.ball(.05,.032,.029,.01,RED,rz=.21)
        else:
            f.b(0,0,.017,.008,.154,.008,BRASS)
            for i in range(4):
                p=f.sub(.057*(i%2*2-1),.039*(i//2*2-1),.018,.687*i)
                p.rod((-.02,0,0),(.01,0,0),.002,BLUE)
                p.rod((.01,0,0),(.027,0,0),.009,BLUE,.001)
    else:
        return False
    return True


def walls(f,k):
    if k in ('vest','uniform','cuffs','apron','bittenhem','knees','patchwork','curtain','cloth','line','orange'):
        width=.665 if k in ('curtain','line','orange') else .365
        f.b(0,.024,0,width+.066,.048,.034,OAK)
        if k in ('line','orange'):
            for i in range(6):
                p=f.sub((i-2.5)*.105,0,-.01)
                if k=='line':
                    scarf(p,.091,.18+.058*cos(i),CLOTH[i])
                    p.b(.008,.05,.005,.014,.04,.053,TWINE)
                else:
                    p.rod((0,.02,0),(0,.037,-.18),.003,TWINE,n=4)
                    for j in range(3):
                        p.ball(0,.037,-.07*j-.061,.038,'e7902a',rz=.83)
        elif k in ('knees','cuffs'):
            for j in [-1,1]:
                p=f.sub(j*.077,0,-.01)
                scarf(p,.136,.53,BLUE)
                if k=='knees':
                    p.b(-.01*j,.091,-.35,.084,.012,.091,RUSSET)
                    for i in range(5):
                        p.b(-.01*j+.014*(i-2),.099,-.38,.008,.004,.004,MILK)
                else:
                    p.b(0,.066,-.47,.154,.079,.065,'879da6')
        elif k in ('curtain','cloth','patchwork'):
            scarf(f,width,.62 if k=='curtain' else .406,TEAL if k!='cloth' else '9ac3b5')
            for i in range(4):
                c=CLOTH[(i+2)%len(CLOTH)] if k=='patchwork' else TEAL
                f.b((i-1.5)*width/5,.092,-.18+.06*cos(i),width*.18,.01,.075,c,rot=.021)
        else:
            c=dict(vest=RED,apron=SAGE,uniform=BLUE,bittenhem=RUSSET)[k]
            if k=='apron':
                for i in [-1,1]:
                    f.rod((0,.03,0),(.072*i,.05,-.165),.009,TWINE)
                scarf(f.sub(0,0,-.139),.182,.211,c)
                scarf(f.sub(0,0,-.31),.35,.29,c)
                f.b(.049,.094,-.448,.117,.009,.112,TWINE)
            else:
                jacket(f,c,k=='bittenhem',.435)
                if k=='uniform':
                    for i in (-1,1):f.b(.078*i,.097,-.178,.017,.011,.176,INK)
    elif k in ('keyring','lenses','hammer','brooms','postbelt','singed','seaweed','wheel','skis','mute','stars'):
        if k=='wheel':
            f.b(0,.035,0,.061,.076,.09,BRASS)
            wheel(f,0,.069,0,.205)
            for j in range(5):
                a=tau*j/5
                f.rod((.198*cos(a),.067,.198*sin(a)),(.198*cos(a),.122,.198*sin(a)),.009,OAK)
        elif k=='skis':
            wall_skis(f)
        elif k=='mute':
            f.rod((0,0,.12),(0,.183,.12),.016,OAK)
            f.rod((0,.148,.124),(0,.148,.046),.008,BRASS)
            disk(f,0,.148,-.089,.125,.055,BRASS,.079)
            disk(f,0,.148,-.034,.079,.088,GOLD,.04)
            ring(f,0,.148,-.088,.124,GOLD,wire=.008)
            f.ball(0,.148,-.123,.042,TEAL,rz=1.37)
            f.rod((0,.148,-.076),(0,.148,-.101),.009,INK)
        elif k=='stars':
            f.b(0,.018,0,.54,.038,.022,OAK)
            for i in range(5):
                p=f.sub(.11*(i-2),.035,-.074-.093*abs(sin(i*2)))
                f.rod((p.x,.019,0),(p.x,.035,p.h),.002,TWINE,n=4)
                for j in range(5):
                    a=tau*j/5
                    p.tri((.043*cos(a),0,.043*sin(a)),(.027*cos(a+2.22),0,.027*sin(a+2.22)),(0,0,0),GOLD)
                    p.tri((.043*cos(a),0,.043*sin(a)),(0,0,0),(.027*cos(a-2.22),0,.027*sin(a-2.22)),TWINE)
        elif k=='seaweed':
            f.b(0,.017,0,.29,.038,.157,OAK)
            for j in range(7):
                x=.023*(j-3)
                f.rod((x,.043,.057),(x+.03*sin(j*2),.053,-.16-.035*cos(j)),.011,shade(SAGE,.65+.27*cos(j)),.004)
            f.b(0,.058,-.011,.297,.014,.014,TWINE)
        elif k=='postbelt':
            f.b(0,.018,0,.534,.038,.043,INK)
            for j in range(7):
                p=f.sub(.07*(j-3),.065,-.116)
                disk(p,0,0,0,.027,.16,OAK)
                ring(p,0,0,.16,.027,BRASS,wire=.003)
                if j in (0,3,4):
                    disk(p,0,0,.16,.023,.036,MILK)
        else:
            count=dict(keyring=4,lenses=2,hammer=1,brooms=4,singed=3)[k]
            step=.12 if k in ('singed','keyring') else .164
            f.b(0,.02,0,count*step+.038,.04,.034,OAK)
            for j in range(count):
                p=f.sub((j-(count-1)*.5)*step,.044,0)
                p.rod((0,-.03,0),(0,.03,0),.006,BRASS)
                if k=='lenses':
                    ring(p,0,.022,-.055,.06,GOLD,True,.007)
                    p.rod((0,.022,-.109),(-.023,.022,-.27),.011,INK,.019)
                    p.rod((.033,.022,-.021),(.049,.022,-.05),.003,'afe2e4')
                elif k=='keyring':
                    c='647c65' if j==3 else BRASS
                    ring(p,0,.019,-.021,.024,c,True)
                    p.rod((0,.017,-.042),(0,.017,-.132),.006,c)
                    for i in range(2):p.b(.008,.017,-.122+i*.014,.021,.01,.007,c)
                elif k=='hammer':
                    p.b(0,.026,.014,.198,.068,.07,IRON)
                    p.rod((0,.022,.064),(0,.022,-.331),.014,TWINE)
                    for i in range(10):
                        ring(p,0,.022,-.168-i*.016,.016,[TEAL,TWINE,RED][i%3],wire=.008)
                elif k=='brooms':
                    end=-.68-.08*cos(j)
                    p.rod((0,.02,.038),(0,.02,end),.014,TWINE)
                    p.rod((0,.02,end),(0,.02,end-.207),.028,'c99e5d',.075,n=10)
                    ring(p,0,.02,end-.044,.039,RED)
                else:
                    ring(p,0,.025,-.11,.045,TWINE,True,.008,2.47)
                    p.rod((.03,.025,-.036),(.05,.025,-.21),.007,TWINE)
                    p.rod((.05,.025,-.21),(.051,.025,-.235),.008,INK)
    elif k in ('hat','hats','hats2','double'):
        n=dict(hat=1,hats=5,hats2=2,double=1)[k]
        f.b(0,.012,0,.241*n,.031,.04,OAK)
        for i in range(n):
            p=f.sub((i-(n-1)*.5)*.238,.026,-.09)
            c=[TWINE,'dabb81',RUSSET,BLUE,TEAL][i]
            p.rod((0,0,0),(0,.019,0),.111,c,.118,n=13)
            p.rod((0,.016,0),(0,.124,0),.08,c,.047 if k!='hats2' else .004,n=13)
            ring(p,0,.03,0,.081,RED if i%2 else BLUE,True,.007)
            if k=='hat':p.b(.034,.117,-.019,.034,.021,.029,MILK)
            if k in ('double','hats2'):
                for s in(-1,1):
                    p.rod((.071*s,.028,-.056),(.019*s,.042,-.229),.005,TEAL if i else RED)
                if k=='double':ring(p,0,.045,0,.075,RED,True,.006)
    elif k=='schoolbag':
        f.b(0,.022,.031,.053,.044,.055,OAK)
        ring(f,0,.045,0,.053,BRASS,True,.008,1.24)
        f.b(0,.069,-.181,.235,.112,.262,TEAL)
        f.b(0,.089,-.102,.242,.107,.12,'579597')
        for s in [-1,1]:
            f.b(s*.076,.144,-.143,.027,.016,.147,OAK)
            f.b(s*.076,.151,-.181,.032,.011,.037,BRASS)
    elif k in ('parasols','violin'):
        f.b(0,.036,0,.45,.072,.053,OAK)
        if k=='parasols':
            for i in range(3):
                p=f.sub((i-1)*.133,.078,0)
                ring(p,0,0,.024,.031,BRASS,True,.006)
                p.rod((0,0,0),(0,0,-.673),.008,OAK)
                p.rod((0,0,-.178),(0,0,-.601),.064,CLOTH[i],.019,n=11)
                ring(p,0,0,-.38,.046,MILK)
        else:
            f.rod((0,.063,.063),(0,.063,-.345),.025,INK,.017)
            for j,z in enumerate((-.281,-.376,-.474)):
                f.ball(0,.062,z,[.082,.064,.11][j],OAK,.37,.94,n=10)
            for x in [-.009,.009]:f.rod((x,.092,.014),(x,.099,-.474),.002,MILK,n=4)
            f.b(0,.099,-.43,.054,.027,.012,TWINE)
    elif k in ('clocks','watch','fishchart','slate'):
        f.b(0,.021,0,.575,.043,.369,OAK)
        f.b(0,.048,0,.543,.013,.337,MILK if k=='fishchart' else '36504b')
        if k in ('clocks','watch'):
            for i in range(6 if k=='clocks' else 1):
                p=f.sub(.171*(i%3-1),.054,.08 if i<3 else -.08)
                p.rod((0,0,0),(0,.031,0),.071,BRASS,.077,n=16)
                p.rod((0,.031,0),(0,.038,0),.067,MILK,n=16)
                for j in range(12):
                    p.ball(.057*cos(j*pi/6),.038,.057*sin(j*pi/6),.004,INK,n=4)
                for a in (1.45+.15*i,.41+i*.89):p.rod((0,.043,0),(.042*cos(a),.043,.042*sin(a)),.003,INK)
            if k=='watch':
                for i in range(3):
                    f.b(.041+.082*i,.062,.003,.055,.016,.123,CLOTH[i])
                    f.ball(.041+.082*i,.072,.044,.009,GOLD)
        else:
            for j in range(4):fish(f.sub(0,.044),.246*(j%2-.5),.077 if j<2 else -.077,.072,[BLUE,RED,TEAL,TWINE][j])
    elif k in ('salve','brushes','fleet','slab','brick','sorted','soot','needles','carbon','mittens','mittens4','warmcups','boots','tinder'):
        p=ledge(f,.52,.196)
        if k in ('fleet','salve','brushes','warmcups'):
            if k=='brushes':
                vessel(p,0,0,BLUE,.052)
                for j in range(4):
                    x=.021*(j-1.5)
                    p.b(x,0,.103,.013,.013,.164,CLOTH[j])
                    p.b(x,.009,.165,.013,.014,.037,MILK)
            else:
                for j in range(3):
                    q=p.sub((j-1)*.16,0,0,.13*sin(j))
                    if k=='warmcups':
                        disk(q,0,0,0,.054,.078,CLOTH[j],.038)
                        ring(q,.049,0,.041,.023,CLOTH[j],True)
                    elif k=='salve':
                        disk(q,0,0,0,.064,.045,TEAL)
                        disk(q,0,0,.045,.067,.02,MILK)
                        q.ball(0,0,.065,.013,SAGE,2.,.17)
                    else:boat(q,CLOTH[j])
        elif k in ('slab','brick'):
            p.b(0,0,.043,.275,.153,.086,'827f76' if k=='slab' else 'ae5c3f')
            p.b(-.051,.076,.041,.049,.007,.015,BRASS)
        elif k in ('sorted','carbon','tinder','needles','soot'):
            if k=='soot':
                cooking(p,IRON)
                disk(p,0,0,.071,.059,.009,"99978d")
            elif k=='tinder':
                for i in range(9):
                    p.ball(.057*(i%5-2),.048*cos(i),.034+.064*(i//5),.038,shade(MILK,.94+.06*sin(i)),n=5)
            else:
                for j in range(8):
                    x=(j-3.5)*.055
                    h=.106+j*.027
                    p.rod((x,.03,0),(x,.013,h),.005 if k=='needles' else .022,INK if k=='carbon' else TWINE)
                p.b(0,.046,.026,.474,.055,.052,OAK)
        elif k=='boots':
            boots(p,2,True)
        else:
            for j in range(2 if k=='mittens' else 4):
                q=p.sub((j-1.5)*.118,.013,.026)
                q.ball(0,0,0,.045,RED,.992,.56)
                q.ball(.044,0,0,.019,RED,.84,.95)
                q.b(0,-.052,0,.071,.051,.041,MILK)
    else:return False
    return True


def boat(f,c):
    f.rod((-.067,0,.02),(.067,0,.02),.022,c,n=6)
    f.rod((0,0,.026),(0,0,.135),.004,OAK)
    f.tri((0,0,.131),(.058,0,.065),(0,0,.063),MILK)
    f.tri((-.007,0,.119),(-.052,0,.055),(-.007,0,.055),c)


def cooking(p,c):
    disk(p,0,0,0,.049,.077,c,.076)
    disk(p,0,0,.077,.074,.002,INK)
    for s in (-1,1):
        ring(p,.079*s,0,.055,.023,c,True,.006)


def boots(p,n,high):
    for i in range(n):
        c=INK if i<2 else OAK
        x=.093*(i-(n-1)*.5)
        p.ball(x,.005,.031,.042,c,1.87,.64,n=7)
        disk(p,x,-.018,.023,.042,.126 if high else .065,c,.038)
        disk(p,x,-.018,.149 if high else .088,.032,.004,'34262a')
        p.b(x,.006,.0085,.084,.151,.017,IRON)
        p.b(x,.016,.06,.062,.008,.012,TWINE)

def floor_props(f,k):
    if k in ('catbed','warmcat','chipbed','sack','roll'):
        if k=='sack':
            f.ball(0,0,.066,.233,'c2a16a',.655,.297,n=11)
            for d in [-1,1]:f.b(.217*d,0,.062,.025,.249,.063,OAK)
        elif k=='roll':
            f.rod((-.215,0,.114),(.215,0,.114),.113,TEAL,n=12)
            for x in [-.115,.115]:
                f.rod((x,0,.114),(x+.025,0,.114),.118,TWINE,n=12)
            for i in range(2):
                f.rod((.217+.002*i,0,.114),(.22+.002*i,0,.114),.082-.031*i,[MILK,TEAL][i],n=12)
        else:
            disk(f,0,0,.002,.277,.033,TWINE,.286)
            f.ball(0,0,.055,.256,'d8ad71',rz=.173,n=11)
            ring(f,0,0,.074,.265,RUSSET,wire=.038)
            if k=='warmcat':
                folded(f.sub(.01,0,0,.32),.302,.229,.102,TEAL)
                folded(f.sub(.026,0,0,.24),.274,.21,.152,TEAL)
            elif k=='chipbed':
                for i in range(38):
                    x=.166*sin(i*4.12)
                    y=.107*cos(i*.87)
                    f.b(x,y,.098,.071,.017,.009,shade(TWINE,.79+.21*sin(i)),rot=i)
            else:
                for i in range(5):
                    f.ball(.052*(i-2),-.063+.009*sin(i),.101,.011,INK,rz=.168)
    elif k in ('logs','kindling','bitten'):
        if k=='kindling':
            basket(f.sub(-.099,0),.142)
            for j in range(7):
                x,y=.068*cos(j*2.71)-.099,.058*sin(j*2.71)
                f.rod((x,y,.125),(x+.047*cos(j),y+.056*sin(j),.246+.045*sin(j)),.023,OAK)
            for j in range(11):
                f.b(.117+.051*sin(j),.088*cos(j*2.41),.011,.098,.026,.018,TWINE,rot=j)
        else:
            stacks=2 if k=='logs' else 1
            for n in range(stacks):
                group=f.sub(.395*(n-.5) if stacks>1 else 0,0)
                for j in range(3):
                    for i in range(3-j):
                        x=.099*(i-(2-j)*.5)
                        z=.047+j*.086
                        end=.164+.014*sin(i*3+j)
                        a,b=(-end,end)
                        c=shade(OAK if n==0 else RUSSET,.84+.16*cos(i+j*3))
                        if k=='bitten' and j==2:
                            group.rod((x,a,z),(x,-.066,z),.047,c)
                            group.rod((x,-.066,z),(x,.004,z),.047,TWINE,.021)
                            group.rod((x,.004,z),(x,.061,z),.021,TWINE,.047)
                            a=.061
                        group.rod((x,a,z),(x,b,z),.048,c,n=9)
                        group.rod((x,b,z),(x,b+.004,z),.041,TWINE,n=9)
                        group.rod((x,-b,z),(x,-b-.004,z),.041,TWINE,n=9)
                        group.rod((x,b+.004,z),(x,b+.006,z),.022,RUSSET,n=9)
    elif k in ('cistern','filling','leaves','umbrellabin'):
        if k=='leaves':
            vessel(f,0,0,TEAL,.181)
            disk(f,0,0,.151,.157,.02,'76b2ac')
            for j in range(8):
                f.ball(.081*cos(j*2.4),.107*sin(j*2.41),.174,.021,shade(SAGE,.83+.16*sin(j)),.83,.31)
        elif k=='umbrellabin':
            disk(f,0,0,0,.135,.272,TEAL,.156)
            ring(f,0,0,.27,.155,GOLD,wire=.009)
            disk(f,0,0,.27,.144,.004,IRON)
            for i in range(5):
                x,y=.096*cos(i*1.263),.096*sin(i*1.263)
                end=.559+.121*cos(i*3)
                f.rod((x,y,.27),(x*1.29,y*1.29,end),.022,CLOTH[i],.051)
                f.rod((x*1.29,y*1.29,end),(x*1.29,y*1.29,end+.119),.008,OAK)
                ring(f,x*1.29,y*1.29,end+.119,.036,GOLD,True,.007)
        else:
            w=.217 if k=='cistern' else .169
            disk(f,0,0,0,w*.76,.23,BLUE,w)
            disk(f,0,0,.23,w,.136,BLUE,w*.83)
            disk(f,0,0,.365,w*.772,.018,'86bcba')
            ring(f,0,0,.379,w*.836,TEAL,wire=.019)
            ring(f,0,0,.213,w,MILK,wire=.01)
            if k=='cistern':
                f.rod((-.166,0,.403),(.184,0,.399),.013,TWINE)
                f.ball(.114,.018,.406,.048,TWINE,rz=.43)
    elif k in ('parcel','bench','suitcase','cradle'):
        if k=='bench':
            for i in [-1,1]:
                for s in [-1,1]:
                    f.rod((.199*i,.114*s,0),(.171*i,.096*s,.269),.023,OAK)
                f.b(.174*i,0,.251,.064,.26,.037,OAK)
                f.b(0,.063*i,.292,.582,.116,.042,TEAL)
                f.rod((.276,.063*i,.291),(.334,.063*i,.338),.046,TEAL,.029)
                f.b(-.161,.063*i,.314,.026,.116,.006,MILK)
        elif k=='cradle':
            for side in (-1,1):
                f.b(.164*side,0,.038,.04,.378,.076,OAK)
                f.rod((.164*side,-.172,.032),(.164*side,-.228,.089),.018,TWINE)
            f.b(0,0,.123,.5,.32,.104,TWINE)
            for i in range(6):
                ring(f,0,0,.161+i*.021,.25+.004*i,TWINE if i%2 else RUSSET,wire=.013,ratio=.616)
            f.ball(0,0,.19,.238,MILK,.65,.243,n=10)
        elif k=='suitcase':
            f.b(0,0,.095,.423,.308,.19,OAK)
            f.b(0,0,.191,.434,.319,.052,RUSSET)
            for side in (-1,1):
                f.b(side*.134,0,.111,.031,.326,.222,INK)
                f.b(side*.134,.167,.152,.039,.017,.042,BRASS)
                f.rod((side*.061,.154,.134),(side*.061,.184,.134),.008,INK)
            f.rod((-.061,.184,.134),(.061,.184,.134),.012,BRASS)
        else:
            f.b(0,0,.013,.414,.293,.026,OAK)
            for s in (-1,1):
                for j in range(3):
                    c=shade(TWINE,.81+.1*j)
                    f.b(s*.197,0,.036+j*.06,.021,.294,.055,c)
                    f.b(0,s*.137,.036+j*.06,.385,.019,.055,c)
            f.b(0,0,.034,.313,.216,.014,MILK,rot=.104)
    elif k=='shoes':boots(f,4,False)
    elif k=='hoe':
        f.b(0,0,.032,.156,.141,.061,IRON)
        f.rod((0,.023,.043),(.094,-.054,.965),.019,OAK)
        for i in range(6):
            f.rod((.073+i*.002,-.036-i*.002,.745+.026*i),(.076+i*.002,-.038-i*.002,.769+.026*i),.024,CLOTH[1 if i%2 else 5])
    else:return False
    return True


def slab(f,c=MILK):
    f.b(0,0,.004,.235,.159,.008,c)


def petal(f,x,y,z,c):
    for i in range(5):
        f.ball(x+.016*cos(i*tau/5),y+.016*sin(i*tau/5),z,.013,c,1,.41,n=5)
    f.ball(x,y,z+.004,.01,GOLD,rz=.48)


def spoon(f):
    f.rod((-.071,0,.008),(.061,0,.008),.008,TWINE,.006)
    f.ball(.062,0,.011,.026,TWINE,.71,.39)


def bird(f,c,eye):
    f.ball(0,0,.035,.038,c,.68,.83,n=8)
    f.ball(.031,.004,.062,.023,c)
    f.rod((.048,0,.062),(.078,0,.05),.008,GOLD,.002)
    f.rod((-.015,0,.041),(-.067,0,.063),.013,c,.006)
    f.ball(0,.018,.037,.022,shade(c,.73),.48,.63)
    if eye:f.ball(.036,.023,.064,.005,INK)


def tabletop(f,k):
    if k in ('tea','cones','salve','sugar','dusty','thanks','drug','fares'):
        if k=='dusty':
            for i in range(3):
                p=f.sub(.143*(i-1),0)
                s=1.28 if i==2 else 1.08
                jar(p,[BLUE,TEAL,OAK][i],s)
                disk(p,0,0,.102*s,.032,.002,'ab9a80')
                for m in range(5):
                    p.ball(.014*cos(m*2),.022*sin(m),.103*s,.004,'dccda4',rz=.63)
        elif k=='thanks':
            pot(f.sub(-.128,0),BLUE)
            bird(f.sub(.004,0),TWINE,True)
            jar(f.sub(.135,0),TEAL,1.28)
        elif k=='fares':
            jar(f,TEAL,1.65,True)
            for i in range(4):
                f.ball(.028*cos(i*2),.025*sin(i*2),.173,.014,BRASS,rz=.72)
        else:
            jar(f,RED if k=='tea' else TEAL,1.24)
            if k=='sugar':
                for i in range(4):f.b(.087,.029*(i-1),.011,.023,.023,.022,MILK,rot=i*.16)
            elif k=='drug':
                f.b(.003,.06,.067,.042,.017,.013,MILK)
                f.b(.003,.06,.067,.013,.017,.042,MILK)
            else:
                spoon(f.sub(0,.073,0,.1))
    elif k in ('bung','tap','ballast','smile'):
        h=.143 if k in ('bung','tap') else .187
        disk(f,0,0,0,.086,h,OAK,.099)
        for j in range(4):
            ring(f,0,0,h*(.063+.281*j),.087+.004*j,IRON,wire=.005)
        disk(f,0,0,h,.101,.011,TWINE)
        if k=='tap':
            f.rod((0,.09,.061),(0,.142,.061),.011,BRASS)
            f.rod((0,.133,.061),(0,.133,.042),.011,BRASS)
            disk(f,0,.117,.054,.007,.047,BRASS)
            vessel(f,.089,.112,MILK,.043)
        elif k=='bung':
            disk(f,0,0,h+.007,.037,.016,'c59660')
            # Hand-punched year 08, the only non-figurative mark here.
            for x,y,r in [(-.012,0,.009),(.011,.007,.006),(.011,-.007,.006)]:
                ring(f,x,y,h+.024,r,INK,wire=.0016,ratio=1.53 if x<0 else 1)
        else:
            f.ball(0,0,h+.034,.062,'88857a',.73,.506,n=8)
            if k=='smile':
                for x in (-.013,.013):f.ball(x,-.006,h+.062,.004,INK)
                for i in range(7):
                    f.ball(.022*cos(i*pi/6),.012+.009*sin(i*pi/6),h+.061,.004,INK)
    elif k in ('cups','shavings','cork','instant','candy','kettles'):
        if k=='instant':
            vessel(f,0,0,RED,.082)
            ring(f,0,0,.068,.074,MILK,wire=.003)
        elif k=='candy':
            vessel(f,0,0,BLUE,.063)
            disk(f,0,0,.051,.051,.004,'90c5cd')
            f.ball(.094,.007,.014,.016,RED)
            for i in (-1,1):
                f.rod((.094+i*.014,.007,.014),(.094+i*.024,.007,.014),.004,MILK,.012)
        elif k=='kettles':
            for i in range(3):
                p=f.sub(.158*(i-1),0)
                c=CLOTH[i]
                disk(p,0,0,0,.046,.075,c,.066 if i==2 else .038)
                p.rod((.034,0,.031),(.084,0,.016 if i==2 else .092),.014,c,.009)
                ring(p,0,0,.067,.058,IRON,True)
        else:
            for j in range(1 if k=='shavings' else 2):
                p=f.sub(.131*j,0)
                pot(p,[TEAL,BLUE][j],.047,True)
                ring(p,0,-.05,.031,.021,TEAL,True,.005)
                if k=='cork':ring(p,0,0,.044,.048,TWINE,wire=.005)
                elif k=='shavings':petal(p,0,.002,.048,TWINE)
    elif k in ('sketch','newspaper','waves','homework','swatch','invoice','ears','press','patches'):
        if k=='newspaper':
            for j in range(6):
                f.b(0,0,.003+.006*j,.218,.152,.006,shade(MILK,.76+.036*j),rot=.04*sin(j))
            f.b(.017,.012,.037,.119,.08,.004,BLUE)
            f.ball(.009,.012,.04,.033,GOLD,rz=.031)
            f.rod((-.052,.012,.041),(.066,.012,.041),.004,'bdd7c6')
        elif k=='patches':
            for i in range(4):
                w=.064-.009*i
                f.b(.065*(i-1.5),0,.005,w,w*1.19,.009,CLOTH[i],rot=.026*cos(i))
        else:
            slab(f)
            if k=='sketch':
                for x in [-.052,.054]:
                    ring(f,x,0,.01,.043,SAGE,wire=.002)
                    for i in range(5):
                        angle=i*tau/5
                        f.ball(x+.022*cos(angle),.022*sin(angle),.01,.015,RED,rz=.14)
                f.rod((-.086,.035,.013),(-.021,-.026,.013),.002,INK)
            elif k=='waves':
                for i in range(21):
                    f.rod((-.106+.01*i,.037+.014*sin(i*.93),.009),(-.096+.01*i,.037+.014*sin((i+1)*.93),.009),.002,BLUE)
                f.rod((-.076,-.011,.009),(.072,-.046,.009),.005,TWINE)
            elif k=='homework':
                for s in (-1,1):
                    f.ball(.082*s,.047,.019,.041,OAK,1.,.456)
                    ring(f,.082*s,.047,.036,.036,TWINE)
                    disk(f,.082*s,.047,.031,.032,.006,INK)
            elif k=='swatch':
                for i in range(5):
                    f.b(.041*(i-2),.017,.011,.032,.095,.004,shade('e39b91',.65+.122*i))
                petal(f,.035,-.047,.014,'f8a899')
            elif k=='invoice':
                for i in range(3):f.ball(.057*(i-1),0,.035,.026,'e3ba84',1.23,1.12)
            elif k=='ears':
                f.rod((-.076,0,.01),(.074,0,.01),.002,OAK)
                for i in range(6):
                    for s in [-1,1]:
                        f.rod((.009*i,0,.01),(.009*i+.019,.018*s,.01),.005,GOLD,.001)
            elif k=='press':
                f.ball(.042,.016,.028,.045,'748383',.79,.48)
    elif k in ('offcuts','salted','cracked','bamboo','borrowed','handles','olives','halfshell','spoon','paintlid','ribbon'):
        if k in ('bamboo','borrowed','handles'):
            for j in range(2 if k=='handles' else 1):
                p=f.sub(j*.159,0)
                cooking(p,[IRON,RUSSET][j])
                if k=='bamboo':
                    for i in range(3):
                        p.rod((.044*cos(i*2),.034*sin(i*2),.08),(.039*cos(i*2),.027*sin(i*2),.116),.019,TWINE,.006)
                elif k=='handles':
                    p.rod((0,.058,.053),(0,.168,.102),.013,OAK,.017)
        elif k=='spoon':
            spoon(f)
            f.b(.072,.009,.023,.012,.008,.003,OAK)
        elif k=='ribbon':
            for i in range(36):
                a,b=i*pi/8,(i+1)*pi/8
                f.rod((.056*cos(a),.056*sin(a),.006+.001*i),(.056*cos(b),.056*sin(b),.007+.001*i),.005,'9bb24a',n=5)
            f.ball(.119,0,.038,.035,'dbc35d',rz=1.12)
            f.rod((.119,0,.053),(.119,0,.092),.024,'dbc35d',.011)
            f.rod((.119,0,.092),(.121,.008,.111),.004,OAK)
        elif k=='halfshell':
            f.ball(0,0,.034,.067,OAK,1.,.49)
            disk(f,0,0,.049,.056,.011,MILK)
            disk(f,0,0,.059,.052,.004,INK)
        elif k=='cracked':
            disk(f,0,0,0,.069,.013,IRON,.082)
            f.ball(0,0,.019,.058,MILK,.81,.145,n=9)
            f.ball(.012,0,.026,.023,'edaf35',rz=.493)
            for s in [-1,1]:
                disk(f,.104*s,0,0,.013,.034,'e8ba84',.028)
                disk(f,.104*s,0,.034,.026,.003,MILK)
        else:
            disk(f,0,0,0,.079,.018,'858b89' if k=='paintlid' else TEAL,.107)
            ring(f,0,0,.018,.106,'a9b7ac' if k=='paintlid' else GOLD)
            if k=='salted':
                for i in range(8):
                    f.ball(.039+.014*sin(i),.025*cos(i),.024,.012,MILK,rz=.46)
                f.b(-.021,.014,.036,.056,.091,.032,TWINE,rot=.39)
            elif k=='paintlid':
                f.ball(.092,.041,.019,.009,RED,rz=.45)
            else:
                for j in range(4):
                    if k=='olives':
                        f.ball((j-1.5)*.033,0,.033,.014,SAGE,1.42,1.12)
                    else:
                        f.b(.03*(j-1.5),.021*cos(j),.027,.025,.088,.017,shade(RUSSET,.87+.29*sin(j)),rot=.21*cos(j))
    elif k in ('bottled','birds','cone','riverstone','nuts','pruning','comb','toys','cranes','sixcars','sandbox','train','bridge','bear','heaters'):
        models(f,k)
    else:raise KeyError(k)

def models(f,k):
    if k=='bridge':
        vessel(f,0,0,BLUE,.101)
        disk(f,0,0,.086,.088,.009,'6d8d7f')
        for i in range(9):
            h=.098+.034*sin(i*pi/8)
            f.b(.021*(i-4),0,h,.022,.047,.011,TWINE)
            for j in [-1,1]:
                x=.021*(i-4)
                f.b(x,.023*j,h+.011,.006,.006,.035,OAK)
                if i:
                    f.rod((x,.023*j,h+.026),(x-.021,.023*j,.124+.034*sin((i-1)*pi/8)),.003,RUSSET)
    elif k=='birds':
        for i,c in enumerate((TEAL,RUSSET)):bird(f.sub(.153*(i-.5),0),c,not i)
        f.rod((-.104,.053,.007),(.081,.064,.007),.006,TWINE)
        f.rod((.081,.064,.007),(.112,.066,.01),.006,INK,.001)
    elif k=='cranes':
        for i in range(4):
            p=f.sub((i-1.5)*.116,.027*sin(i*4),0,.28*sin(i))
            c=[MILK,'eff0de','dbdaae','edcdb3'][i]
            for s in [-1,1]:
                p.tri((-.046,0,.017),(.036,0,.032),(-.019,.058*s,.07),c)
                p.tri((-.046,0,.017),(.036,0,.032),(-.012,.016*s,0),shade(c,.81))
            p.tri((.015,0,.024),(.041,.003,.097),(.038,0,.023),c)
            p.tri((.041,.003,.097),(.031,0,.088),(.061,0,.071),c)
    elif k=='comb':
        f.b(0,0,.006,.164,.021,.012,OAK)
        for j in range(17):
            f.rod((.009*(j-8),.009,.006),(.009*(j-8),.053,.005),.003,TWINE,.002,n=4)
        for i in range(2):
            f.rod((-.049+i*.051,0,.014),(-.031+i*.051,-.014,.014),.002,INK,n=4)
    elif k=='bottled':
        # Open wire silhouette lets the model remain readable without
        # a transparent material or an alpha-sorted shell.
        f.b(0,0,.009,.219,.139,.018,OAK)
        boat(f.sub(0,0,.018),RED)
        for z,r in [(.022,.092),(.123,.091),(.157,.031),(.196,.032)]:
            ring(f,0,0,z,r,'92c3b1',wire=.003)
        for j in range(6):
            a=tau*j/6
            x,y=cos(a),sin(a)
            p=(.092*x,.092*y,.022)
            for z,r in [(.123,.091),(.157,.031),(.196,.032)]:
                q=(r*x,r*y,z)
                f.rod(p,q,.002,'b6d6cd',n=4)
                p=q
        disk(f,0,0,.188,.029,.028,TWINE)
    elif k=='cone':
        folded(f,.143,.103,0,TEAL)
        f.rod((.06,.013,.038),(.137,.041,.011),.003,TEAL)
        f.ball(.138,.043,.034,.024,OAK,rz=1.4)
        for i in range(15):
            f.ball(.138+.022*cos(2.4*i),.043+.022*sin(2.4*i),.011+i*.003,.008,TWINE,rz=1.3)
    elif k in ('riverstone','nuts'):
        for i in range(4):
            r=.017+i*.004 if k=='nuts' else .026+.013*sin(i*4)
            c=[RUSSET,TWINE,OAK,BRASS][i] if k=='nuts' else [BLUE,'8d9483','ad8875','687570'][i]
            p=f.sub((i-1.5)*.073,.019*sin(i*4),0)
            p.ball(0,0,r*.88,r,c,.71,.89)
            if k=='nuts':disk(p,0,0,r*1.2,r*.92,r*.32,OAK)
    elif k=='pruning':
        disk(f,0,0,0,.091,.013,TWINE)
        ring(f,0,0,.023,.115,TWINE,wire=.016)
        disk(f,0,0,.013,.105,.017,OAK)
        for s in [-1,1]:
            ring(f,.022*s,.031,.039,.019,RED,wire=.005)
            f.rod((s*.018,.02,.039),(-s*.021,-.083,.051),.008,IRON,.002)
    elif k in ('train','toys','sixcars'):
        n=6 if k=='sixcars' else 3
        for i in range(n):
            p=f.sub(.112*(i-(n-1)/2),.008*sin(i),0,.18*cos(i) if k=='toys' else 0)
            p.b(0,0,.029,.093,.05,.025,shade(TWINE,.97+.17*sin(i)))
            p.b(.018,0,.053,.047,.046,.031,CLOTH[i])
            if i==0 and k=='train':disk(p,-.029,0,.041,.009,.034,IRON)
            for x in [-.031,.031]:
                for y in [-.026,.026]:
                    p.rod((x,y-.005,.015),(x,y+.005,.015),.015,INK,n=7)
    elif k=='sandbox':
        f.b(0,0,.013,.254,.172,.026,'e3bf87')
        for s in [-1,1]:
            f.b(.124*s,0,.02,.014,.178,.04,OAK)
            f.b(0,.083*s,.02,.248,.013,.04,OAK)
        for i in range(6):
            f.b(.091*cos(2.4*i),.056*sin(2.4*i),.048,.034,.008,.059,CLOTH[i],rot=i)
    elif k=='bear':
        disk(f,0,0,0,.101,.025,OAK)
        disk(f,0,0,.025,.026,.095,TWINE)
        f.ball(0,0,.17,.137,TWINE,.78,.75,n=11)
        for x in [-.09,.09]:f.ball(x,0,.23,.045,OAK,.49,.998)
    elif k=='heaters':
        disk(f,-.129,0,0,.073,.177,IRON)
        for z in (.021,.132,.178):
            ring(f,-.129,0,z,.074,GOLD)
        f.b(-.129,.069,.084,.064,.017,.055,BRASS)
        for i in range(3):folded(f.sub(.096,0),.173,.144,.051*i,CLOTH[i])


def vase_line(p,c):
    disk(p,0,0,0,.041,.014,INK)
    disk(p,0,0,.013,.042,.133,c,.038)
    disk(p,0,0,.146,.037,.029,BRASS,.028)
    disk(p,0,0,.175,.033,.048,c)
    p.rod((.04,0,.137),(.061,0,.137),.009,OAK)
    p.rod((.061,0,.137),(.056,0,.057),.009,OAK)
    p.rod((.056,0,.057),(.037,0,.057),.009,OAK)


def pinned(f,k):
    if k in ('petals','badges','calendar','fungi','fog','mirror','pencilboard'):
        f.b(0,.014,0,.412,.033,.292,OAK)
        f.b(0,.034,0,.386,.011,.265,'bad3d8' if k=='mirror' else MILK)
        if k=='mirror':
            for j in range(2):
                f.b(-.147,.045,.043*j,.145,.009,.081,shade(MILK,1-.12*j))
                f.ball(-.147,.052,.064*j,.013,RED,.45)
            for j in (1,2):f.rod((.089,.041,.071-.021*j),(.141,.041,.116-.021*j),.005,'d6e8f3')
        elif k in ('badges','fog','calendar'):
            for i in range(21):
                x,z=.054*(i%7-3),.079*(i//7-1)
                f.b(x,.041,z,.043,.007,.057,'dbb993')
                if k=='badges':f.ball(x,.048,z,.009,CLOTH[i%7],.51)
                elif i==8 or (k=='fog' and i in (1,3,16)):ring(f,x,.051,z,.022,RED,True,.004)
        elif k=='pencilboard':
            last=None
            for i in range(12):
                pos=(-.156+i*.028,.048,.081*sin(i*1.421))
                if i:f.rod(last,pos,.004,'95ad88')
                f.ball(*pos,.01,INK,.43)
                last=pos
        else:
            for i in range(7):
                x=.049*(i-3)
                if k=='fungi':
                    f.b(x,.045,-.023,.013,.008,.067,OAK)
                    f.ball(x,.045,.009,.024,CLOTH[i],.38,.69)
                else:
                    f.b(x,.045,-.02,.004,.006,.139,SAGE)
                    f.ball(x,.046,.052,.018,RED,.41)
                    for j in range(i+1):
                        s=-1 if j%2==0 else 1
                        f.ball(x+.009*s,.046,-.069+.016*j,.011,SAGE,.39,.55)
    elif k in ('ring12','keyfloat','socks','net','rope','blind','wet','spoonpair','gloves'):
        width=.735 if k!='spoonpair' else .226
        f.b(0,.021,0,width,.042,.036,OAK)
        if k=='net':
            for j in range(10):
                c=TWINE if j==1 else BLUE
                f.rod((.071*(j-4.5),.034,0),(.064*(j-4.5),.042,-.379),.005,c,n=5)
                f.rod((-.32+.0035*j,.034,-.042*j),(.32-.0035*j,.039,-.042*j),.005,c,n=5)
        elif k in ('blind','rope'):
            low=-.099 if k=='blind' else -.318
            for i in range(12):
                def knot(j):return (.057*(j-6),.056,.003+low*sin(j*pi/12))
                f.rod(knot(i),knot(i+1),.009,TWINE)
                if i%2==1:f.ball(*knot(i),.013,OAK)
            for s in [-1,1]:f.rod((.339*s,.028,0),(.339*s,.061,0),.013,BRASS)
        elif k=='spoonpair':
            for s in [-1,1]:
                f.rod((s*.051,.043,0),(s*.051,.041,-.249),.009,TWINE)
                f.ball(s*.051,.046,-.252,.041 if s<0 else .029,OAK,.51,1.217)
        elif k in ('wet','socks','gloves'):
            n=4 if k=='wet' else 6 if k=='socks' else 2
            for j in range(n):
                p=f.sub((j-(n-1)/2)*.66/n,0)
                if k=='wet':
                    scarf(p,.143,.219+.136*abs(sin(j)),CLOTH[j])
                else:
                    p.b(0,.04,-.067,.057,.024,.145,CLOTH[j])
                    p.b(.021,.04,-.137,.097,.027,.045,CLOTH[j])
                    p.b(0,.039,-.018,.058,.028,.012,MILK)
        else:
            for i in range(12):
                x=(i-5.5)*.058
                c=GOLD if i==2 else IRON
                ring(f,x,.042,-.024,.018,c,True,.005)
                f.b(x,.049,-.068,.009,.016,.082,c)
                f.b(x+.009,.049,-.097,.018,.016,.011,c)
                if k=='keyfloat':f.b(x+.011,.036,-.056,.018,.024,.059,TWINE)
    elif k in ('bowls','beans','marks','candle','hotcat','cupshelf','radio','drugbox','twin'):
        if k=='twin':
            for x in (-.17,.17):oddments(f.sub(x,0),'clock')
        elif k=='radio':
            p=ledge(f,.246,.144)
            p.b(0,0,.063,.208,.102,.126,OAK)
            p.b(.041,.052,.083,.098,.012,.021,TWINE)
            for j in range(6):p.b(-.09+j*.013,.052,.061,.006,.012,.097,INK)
            for j in (0,1):p.rod((.023+.052*j,.052,.034),(.023+.052*j,.069,.034),.017,BRASS)
            p.rod((-.082,-.028,.126),(-.133,-.028,.311),.003,IRON)
        elif k in ('bowls','marks','beans'):
            for j in range(2):
                p=ledge(f.sub(0,0,.185*j),.615,.159)
                for i in range(4):
                    q=p.sub((i-1.5)*.145,0)
                    if k=='beans':
                        q.b(0,0,.024,.144,.127,.048,OAK)
                        q.b(0,0,.05,.117,.106,.012,INK)
                        if i==1 and j==0:continue
                        for a in range(7):q.ball(.039*cos(a*2.4),.029*sin(a*2.4),.062,.014,CLOTH[j*4+i])
                    elif k!='marks' or j==0 or i!=2:pot(q,CLOTH[j*4+i],.064,True)
        elif k=='hotcat':
            p=ledge(f,.469,.236)
            kitten(p.sub(.062,0),IRON)
            for s in [-1,1]:p.b(-.161+s*.026,0,.017,.044,.153,.031,TEAL)
        elif k=='drugbox':
            p=ledge(f,.204,.159)
            jar(p,TEAL)
            p.b(0,.047,.041,.053,.009,.016,MILK)
            p.b(0,.047,.041,.016,.009,.051,MILK)
        elif k=='candle':
            p=ledge(f,.36,.112)
            for j in range(6):
                z=.055+.021*j
                x=.054*(j-2.5)
                disk(p,x,0,0,.016,z,MILK)
                disk(p,x,0,z,.003,.01,INK)
        else:
            p=ledge(f,.55,.169)
            for j in range(4):
                q=p.sub(.132*(j-1.5),0)
                disk(q,0,0,0,.046,.073,CLOTH[j],.038)
                ring(q,.047,0,.043,.018,CLOTH[j],True,.005)
    elif k in ('raincoat','dryhat','buttons','badthread','paddle'):
        if k=='dryhat':
            walls(f,'hat')
            f.ball(.035,.124,-.098,.025,RED,.73)
            f.ball(.038,.145,-.087,.021,SAGE,.48,.6)
        elif k=='paddle':
            oddments(f,'oar')
        else:
            f.b(0,.019,0,.446,.048,.029,OAK)
            jacket(f,'d9973c' if k=='raincoat' else TEAL,False,.444)
            if k=='buttons':
                for i in range(5):f.ball(0,.115,-.183-i*.046,.01,CLOTH[i])
            if k=='badthread':
                f.rod((-.124,.097,-.377),(.124,.097,-.377),.004,RED)
    elif k in ('bell','thermometer','lantern','mitten'):
        if k=='bell':oddments(f,'skylight')
        elif k=='lantern':
            f.b(0,.082,.044,.028,.168,.036,OAK)
            f.rod((0,.138,.046),(0,.138,-.274),.012,BRASS)
            lamp(f.sub(0,.138,-.336),MILK,.09)
        elif k=='mitten':
            f.b(0,.033,-.124,.073,.039,.157,TEAL)
            f.ball(.05,.033,-.143,.027,TEAL,.64,1.41)
            f.rod((0,.014,-.021),(0,.034,-.06),.007,TWINE)
        else:
            f.b(0,.018,0,.066,.039,.276,OAK)
            f.b(0,.039,0,.041,.009,.253,MILK)
            f.ball(0,.046,-.094,.014,RED,.7)
            f.b(0,.048,-.07,.008,.009,.048,RED)
            for j in range(10):f.b(-.01,.047,-.071+j*.018,.013,.008,.003,INK)
    else:return False
    return True


def benchwork(f,k):
    if k=='ivory':
        for j in range(3):
            f.ball((j-1)*.076,.003*sin(5*j),.001,.012,'ffefbf',1.4,.108,n=9)
        return True
    if k=='moss':
        f.ball(0,0,.014,.082,'998f81',.59,.171,n=10)
        for i in range(11):
            x=.043*cos(i*2.4)
            f.ball(x,.017*sin(i*2.4),.026,.012,shade('748c49',1+.21*cos(i)),1,.62)
        return True
    if k in ('rice','stones','signless','straw','large','oldbox','mixed','linewater','embroidery'):
        if k=='rice':
            for i in range(3):
                x=.204*(i-1)
                p=f.sub(x,0)
                p.ball(0,0,.128,.104,TWINE,.917,1.23,n=8)
                disk(p,0,0,.205,.074,.046,TWINE,.039)
                ring(p,0,0,.247,.047,CLOTH[i],wire=.009)
                disk(p,0,0,.249,.041,.021,TWINE,.057)
        elif k in ('stones','signless'):
            for j in range(3):
                p=f.sub(.225*(j-1),0)
                disk(p,0,0,0,.081,.153,OAK,.103)
                disk(p,0,0,.153,.101,.063,RUSSET,.073)
                disk(p,0,0,.216,.089,.018,TWINE)
                p.ball(0,0,.248,.029+.017*j,IRON,.88,.519)
                if k=='signless' and j!=2:p.b(.03,.104,.149,.046,.008,.091,MILK)
        elif k=='straw':
            # A narrow shelf mounted above and behind the stove.
            p=ledge(f,.238,.117)
            for i in range(14):
                p.rod((.023*cos(i),.022*sin(i),0),(.087*cos(i),.051*sin(i),.162+.021*cos(i*4)),.007,TWINE)
            ring(p,0,0,.052,.048,RED,wire=.008)
        elif k=='linewater':
            for i in range(7):f.ball(.022*sin(i),.053*(i-3),.004,.029,'809c9f',1.32,.098)
        elif k=='embroidery':
            f.ball(0,0,.057,.176,TWINE,.671,.342,n=10)
            for j in range(4):
                a=.031*(j-1.5)
                f.b(a,0,.118,.006,.11,.006,RED)
                f.b(0,a,.119,.11,.006,.006,RED)
        elif k=='large':basket(f,.237)
        elif k=='oldbox':floor_props(f,'suitcase')
        else:
            for i in range(8):
                p=f.sub(.091*(i%4-1.5),.097*(i//4-.5),0,.31*cos(i))
                if i%3:p.b(0,0,.031,.063,.064,.062,CLOTH[i])
                else:
                    disk(p,0,0,0,.034,.026,IRON)
                    disk(p,0,0,.026,.016,.002,INK)
    elif k in ('bigbook','guest','film','cards','crayon','pencil','heavy','goose','sew','ink','cloths','apples','board','candybox'):
        if k=='board':
            slab(f,TWINE)
            for i in range(6):disk(f,0,0,.009+.001*i,.071-.009*i,.002,shade(TWINE,.941-.029*i))
        elif k=='cloths':
            for i,c in enumerate((SAGE,RED)):folded(f.sub((i-.5)*.179,0),.124,.116,0,c)
        elif k=='ink':
            disk(f,0,0,0,.061,.012,IRON)
            disk(f,0,0,.012,.049,.002,INK)
            f.rod((.059,-.088,.007),(.071,.097,.007),.006,TWINE)
            f.rod((.071,.097,.007),(.074,.123,.005),.008,INK,.001)
        elif k=='cards':
            for i,c in enumerate(['6c8997','6a969e','75a896','79aa7e','7f983f']):f.b(.042*(i-2),0,.003,.039,.075,.006,c)
        elif k=='bigbook':
            slab(f,OAK)
            f.b(0,0,.067,.228,.151,.12,MILK)
            f.b(-.111,0,.067,.015,.158,.126,OAK)
            f.b(0,0,.129,.235,.159,.008,OAK)
            f.b(-.075,0,.133,.016,.159,.007,BRASS)
        else:
            slab(f,MILK)
            if k=='sew':
                for i in range(17):
                    f.b(.012*(i-8),.012*sin(i*17) if 3<i<11 else 0,.011,.005,.015,.005,TEAL,rot=.48*sin(i))
            elif k=='guest':
                f.b(0,0,.008,.01,.154,.007,OAK)
                petal(f,.046,0,.013,RUSSET)
            elif k=='film':
                f.b(0,0,.011,.054,.179,.007,IRON)
                for i in range(4):f.b(0,.039*(i-1.5),.016,.041,.031,.007,TWINE)
            elif k=='goose':
                for s in [-1,1]:f.rod((-.062,.036,.011),(-.062+.03*s,.063,.011),.004,BLUE,.002)
            elif k=='crayon':
                petal(f,.078,.013,.017,RED)
                p=f.sub(-.042,-.018,.019,.052)
                p.b(0,0,0,.175,.148,.019,SAGE)
                p.b(-.072,0,.011,.019,.144,.007,TWINE)
            elif k=='heavy':f.ball(.044,.011,.031,.042,IRON,.75,.57)
            elif k=='apples':
                for j in range(3):
                    x=.072*(j-1)
                    f.ball(x,.021*sin(j*4),.043,.037,[RED,SAGE,RUSSET][j],rz=.954,n=9)
                    f.rod((x,0,.063),(x+.004,0,.091),.004,OAK)
            elif k=='candybox':
                f.b(0,0,.033,.207,.141,.047,'e9b376')
                f.b(0,0,.034,.017,.148,.055,RED)
                for i in (-1,1):ring(f,.018*i,0,.064,.019,RED,wire=.004)
            else:
                f.rod((-.095,.053,.014),(.051,-.036,.014),.007,TWINE)
                f.rod((.051,-.036,.014),(.063,-.042,.014),.006,INK,.001)
                ring(f,-.069,.026,.015,.041,RED,wire=.003)
    elif k in ('ladle','lowpot','plant','stew','nest','lunch','bread','onion','ball','scissors','shallow','pens','mugs','dyed','vacuum','fish'):
        if k=='stew':
            pot(f,TEAL,.101,True)
            for i in range(3):f.b(.036*cos(i*4),.032*sin(i*4),.085,.041,.005,.004,TWINE,rot=i)
        elif k=='ladle':
            cooking(f,IRON)
            f.rod((-.112,0,.091),(.033,0,.078),.008,OAK)
            f.ball(.033,0,.068,.031,TWINE,1,.53)
        elif k=='lowpot':
            disk(f,0,0,0,.079,.098,INK,.055)
            for j in (-1,1):ring(f,j*.073,0,.047,.017,OAK,True)
            ring(f,0,0,.101,.024,TWINE,wire=.004)
        elif k=='plant':
            disk(f,0,0,0,.088,.083,OAK,.106)
            disk(f,0,0,.083,.096,.004,'779ba4')
            f.ball(.027,0,.093,.034,SAGE,.56,.16)
        elif k=='nest':
            disk(f,0,0,0,.068,.061,TWINE,.093)
            disk(f,0,0,.061,.135,.013,TWINE)
            for i in range(5):f.ball(.042*cos(i*tau/5),.042*sin(i*tau/5),.091,.023,MILK,rz=1.24)
        elif k=='lunch':
            f.b(0,0,.017,.198,.144,.034,TWINE)
            f.b(0,0,.035,.182,.132,.005,OAK)
            f.ball(.063,.026,.059,.024,RED)
        elif k=='bread':
            disk(f,0,0,0,.109,.009,TWINE)
            f.ball(-.028,0,.043,.063,'c88441',.831,.56)
            f.ball(.053,0,.032,.015,MILK,3.2,1.65)
            for i in range(3):f.b(-.028+.021*(i-1),0,.076,.007,.048,.007,TWINE,rot=.34)
        elif k=='onion':
            disk(f,0,0,0,.063,.116,RUSSET)
            disk(f,0,0,.117,.054,.005,OAK)
            for i in range(8):f.rod((.02*cos(i),.026*sin(i),.118),(.063*cos(i),.057*sin(i),.237+.052*sin(i*2)),.008,SAGE,.002)
            f.rod((-.02,.062,.109),(.007,.063,.042),.004,OAK)
        elif k=='ball':
            f.ball(0,0,.054,.056,RED,n=9)
            for i in range(4):
                p=(.061*cos(i),.057*sin(i),.165+.009*cos(i))
                f.rod((0,0,.097),p,.002,IRON)
                f.ball(*p,.007,CLOTH[i])
        elif k=='scissors':
            for j in (-1,1):
                ring(f,.011*j,.021,.006,.01,TEAL,wire=.004)
                f.rod((.008*j,.017,.006),(-.013*j,-.041,.006),.004,IRON,.002)
        elif k=='shallow':
            disk(f,0,0,0,.085,.034,TWINE,.119)
            disk(f,0,0,.033,.112,.004,OAK)
            ring(f,0,0,.039,.119,TWINE,wire=.006)
        elif k=='pens':
            disk(f,0,0,0,.042,.083,TEAL)
            for j in range(4):
                f.rod((.011*cos(j),.01*sin(j),.065),(.031*cos(j*2),.03*sin(j*2),.104+j*.031),.006,CLOTH[j])
        elif k=='fish':
            f.b(0,0,.024,.21,.146,.048,OAK)
            for i in (-1,1):
                f.ball(i*.055,0,.071,.047,'76898f',rz=.71)
                f.ball(i*.055,.039,.077,.008,INK)
        else:
            for j in range(4):
                p=f.sub((j-1.5)*.116,0)
                if k=='mugs':pot(p,CLOTH[j],.047)
                if k=='vacuum':vase_line(p,CLOTH[j])
                if k=='dyed':jar(p,CLOTH[j])
    elif k=='lever3':
        f.b(0,.025,0,.295,.052,.079,OAK)
        for j in range(3):f.rod((.086*(j-1),.05,0),(.086*(j-1),.211,.076),.018,BRASS if j==1 else IRON)
    else:return False
    return True


def stair_stack(h,key,rows):
    import trace_fit
    flight=h['里面'][0].get('上楼') or {}
    for step in flight.get('段',[]):
        if step.get('从',0)<5:continue
        ux,uy=step['起']
        a=step['朝']*pi/180
        r=flight.get('宽',1.)*.5+.264
        for room in tl._rooms(h):
            for i in range(step['级数']):
                t=(i+.5)*step['深']
                for sign in (-1,1):
                    x=ux+t*cos(a)-sign*r*sin(a)
                    y=uy+t*sin(a)+sign*r*cos(a)
                    z=trace_fit.lift(h,room,x,y)
                    if trace_fit.valid(h,room,key,x,y,z,a,rows):return tl._row(key,x,y,z,a)


def visits(f,k):
    if k=='winter':
        for i in range(12):
            folded(f.sub(.008*cos(i),0,0,.043*sin(i)),.283,.243,.049*i,CLOTH[i%6])
        return True
    if k=='beacon':
        lamp(f.sub(0,0,.092),'ffe08f',.08)
    elif k=='pearls':
        p=ledge(f,.183,.151)
        disk(p,0,0,0,.051,.009,TEAL)
        disk(p,0,0,.117,.032,.025,TWINE)
        for i in range(8):
            c,s=cos(i*tau/8),sin(i*tau/8)
            p.rod((.048*c,.048*s,.008),(.048*c,.048*s,.095),.003,'81c4b2')
            p.rod((.048*c,.048*s,.095),(.031*c,.031*s,.122),.003,'81c4b2')
            disk(p,.019*c,.026*s,.009+i*.007,.016,.008,CLOTH[i])
            p.ball(.019*c,.026*s,.018+i*.007,.003,INK)
        ring(p,0,0,.095,.048,'81c4b2')
    elif k=='railrug':
        f.b(0,.028,0,.61,.058,.043,OAK)
        scarf(f,.438,.536,TEAL)
        f.b(0,.093,-.395,.44,.012,.021,TWINE)
    elif k in ('paired','cookiechair','meter','strawman'):
        for i in range(2 if k=='paired' else 1):
            p=f.sub(.387*(i-.5) if k=='paired' else 0,0)
            h=.218 if i else .423
            for s in (-1,1):
                for j in (-1,1):
                    p.rod((s*.149,j*.126,0),(s*.129,j*.113,h),.02,OAK)
            p.b(0,0,h,.325,.292,.044,TWINE)
        if k=='meter':
            f.b(0,-.126,.664,.292,.046,.532,OAK)
            f.rod((0,-.109,.819),(0,-.062,.819),.108,BRASS,n=12)
            f.rod((0,-.061,.819),(0,-.055,.819),.086,MILK,n=12)
            f.rod((0,-.047,.819),(.034,-.047,.863),.006,RED)
        if k=='strawman':
            f.ball(0,0,.578,.134,SAGE,rz=1.26,n=9)
            f.ball(0,.035,.781,.106,TWINE)
            disk(f,0,.049,.792,.198,.024,TWINE)
            disk(f,0,.049,.812,.128,.107,'c39254',.072)
            for s in (-1,1):
                f.rod((.098*s,0,.648),(.154*s,.111,.486),.043,SAGE)
                f.rod((s*.066,.05,.491),(s*.101,.198,.491),.044,BLUE)
                f.ball(s*.101,.198,.491,.044,BLUE)
                f.rod((s*.101,.198,.491),(s*.108,.201,.279),.044,BLUE)
                for j in range(5):
                    f.rod((s*.108,.2,.297),(s*.094+.041*cos(j*3),.221,.2+.024*sin(j*4)),.007,TWINE)
        if k=='cookiechair':
            f.b(0,-.125,.62,.301,.022,.406,OAK)
    elif k=='preheat':
        f.b(0,.019,0,.142,.038,.139,OAK)
        f.rod((0,.033,0),(0,.045,0),.061,BRASS,n=14)
        f.rod((0,.048,0),(.026,.048,-.029),.005,INK)
        f.rod((0,.05,0),(0,.05,.052),.004,INK)
    elif k in ('overlong','tryon'):
        f.b(0,.017,0,.411,.033,.024,TWINE)
        jacket(f,SAGE,False,.464)
        if k=='overlong':f.rod((-.202,.065,-.356),(-.222,.065,-.536),.038,SAGE,.036)
    elif k in ('roast','visit'):
        if k=='roast':
            pot(f,TEAL,.098,True)
            for i in range(6):
                p=f.sub(.054*cos(tau*i/6),.054*sin(tau*i/6),.092,.395*i)
                p.ball(0,0,0,.026,OAK,rz=.869)
                p.b(0,0,.022,.024,.006,.006,TWINE)
        else:
            for i in range(2):
                p=f.sub(.195*(i-.5),0)
                pot(p,TEAL if i else BLUE,.081,True)
                for j in (-1,1):p.rod((-.063,.09+j*.007,.006),(.076,.09+j*.007,.006),.004,TWINE)
    elif k in ('registry','guest19','crease'):
        slab(f,MILK)
        if k=='registry':
            f.rod((-.11,-.06,.012),(.101,-.075,.012),.006,OAK)
            f.ball(.01,-.05,.01,.046,'b3bbb0',.329,.04)
        elif k=='guest19':
            f.b(0,0,.009,.01,.154,.009,OAK)
            f.b(-.073,.014,.012,.004,.03,.005,INK)
            ring(f,-.05,.021,.013,.009,INK,wire=.002)
            f.b(-.041,.007,.012,.004,.028,.004,INK)
        else:
            for i in range(6):f.b(.021*(i-2.5),0,.009,.003,.146,.003,TWINE,rot=.097*i)
    elif k=='scraps':
        for i in range(4):
            x=.066*(i-1.5)
            f.ball(x,.016*sin(i*3),.034,.032,CLOTH[i])
            ring(f,x,.016*sin(i*3),.034,.032,TWINE,True,.002)
    elif k in ('gauge','hooks','paperchain','sparks'):
        if k=='gauge':
            f.b(0,.01,0,.119,.023,.36,OAK)
            for i in range(5):f.b(.015*cos(i),.024,.054*(i-2),.063,.009,.007,TWINE)
        elif k=='hooks':
            f.b(0,.017,0,.433,.034,.067,OAK)
            for i in (-1,1):
                x=.142*i
                f.rod((x,.021,0),(x,.098,-.027),.011,IRON)
                f.rod((x,.098,-.027),(x,.103,.031),.011,IRON)
            f.rod((-.207,.064,.013),(.222,.064,.013),.029,SAGE)
        elif k=='paperchain':
            f.b(0,.017,0,.204,.034,.041,OAK)
            f.rod((0,.033,0),(0,.138,0),.009,TWINE)
            f.rod((0,.138,0),(0,.138,-.471),.002,TWINE)
            for i in range(4):
                p=f.sub(0,.138,-.133-i*.118,.46*i)
                for s in [-1,1]:
                    p.tri((-.056,0,0),(.039,0,.015),(-.022,.058*s,.058),MILK)
                    p.tri((-.056,0,0),(.039,0,.015),(-.012,.017*s,-.015),'dac8aa')
                p.tri((.014,0,0),(.041,.002,.075),(.037,0,.012),MILK)
        else:
            for i in range(3):
                p=ledge(f.sub(0,0,-.253*i),.598,.218)
                for j in range(3):
                    if (i,j)!=(1,0):lamp(p.sub(.19*(j-1),0,.07),'ffdd89',.069)
    elif k in ('statue','littlebowls'):
        if k=='statue':
            disk(f,0,0,0,.176,.077,'a5a19a')
            kitten(f.sub(.037,0,.077),'a3a3a4')
        else:
            for i in range(7):pot(f.sub(.149*(i-3),0),'a4a19a',.059 if i==3 else .071)
    elif k in ('bundle','sealed'):
        if k=='sealed':
            for i in range(4):
                x=.101*(i-1.5)
                f.rod((x,-.154,.051),(x,.154,.051),.051,OAK,n=9)
                for s in (-1,1):f.rod((x,s*.154,.051),(x,s*.158,.051),.047,TWINE,n=9)
        else:
            for i in range(3):
                p=f.sub(.181*(i-1),0)
                for j in range(10):
                    x,y=cos(j*tau/10),sin(j*tau/10)
                    p.rod((x*.058,y*.058,0),(x*.074,y*.074,.456+.034*sin(j*3)),.023,shade(TWINE,.86+.14*cos(j*4)))
                for z in (.096,.331):ring(p,0,0,z,.093,OAK,wire=.009)
    elif k=='wrapped':
        f.b(0,.02,.027,.122,.141,.05,IRON)
        f.rod((0,0,.034),(0,-.226,.809),.022,TWINE)
        f.rod((0,-.184,.665),(0,-.227,.811),.026,TEAL)
    elif k=='clog':
        f.ball(0,0,.023,.057,OAK,1.737,.371)
        f.ball(0,.038,.057,.054,TWINE,.934,.64)
        f.b(0,-.007,.058,.111,.023,.032,RED)
    else:return False
    return True


def draw(key):
    f=Frame(key=key)
    k=key[2:]
    if visits(f,k) or benchwork(f,k) or pinned(f,k) or oddments(f,k):return
    if not walls(f,k) and not floor_props(f,k):
        tabletop(f,k)
