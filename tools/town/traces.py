"""Bind explicit design notes to local house surfaces; never put prose in the game.

Run after furnish_glb.py: python tools/town/traces.py PATH_TO_CODEX [REVIEW.csv].
"""
from collections import Counter
from functools import lru_cache
import csv
import json
from math import cos, sin, pi
from pathlib import Path
import sys
import zlib

import numpy as np
import shapely as sh
from furnish import placement
from interior_bake import PLACES, designs
from furnish_glb import TARGET
from trace_lived import draw, supplement
import mesh

OUT = TARGET.parent/'traces'
# Site, model, unique words from the design brief. Sites are semantic anchors.
RULES = """
f wheel_wear 转盘边上的地漆磨掉了一圈
l apples 窗台上排着一个比一个小的苹果
l egg 窗台上一只蛋壳，里面种着葱
l pine 窗台上一排松果
l flag 窗边放着一面小旗
t pens 削坏的笔尖收在小碟里 装着掉下来的音针
t screw 小碟子，装着多出来的一颗螺丝
t inkletter 墨水瓶下面垫着一片旧信
t tickets 一叠剪过角的旧车票
t cupstain 桌上一圈一圈的杯印 桌上一直有一圈黏黏的印子
t oldmap 桌上的地图
f daubs 地上有三块擦不掉的油迹
f pressed 地上有一圈被踩得发亮 地上一圈浅印子
e wool 线轴放在门边
e oilmark 地上有一道油印
e bucket 门口的水桶边缘
e bookbin 门口一箱随便拿的书
w route 墙上一张跑熟了的路线图 墙上的镇子地图
w wheels 墙上的轮子从大到小
w wornboard 墙上挂着终点站的旧木牌
w powder 灶边的墙上有五个不同大小的面粉手印
w wheelsling 挂毛巾的，是一只小轮子
w brasslamp 门口的油灯总有一盏 门口留着一盏灯 门口的灯比别人家
w molds 木模子挂了一墙
w pins 衣夹子串成一串
w knots 墙上有一排打好的结
w linen 绳子上总有一个空位
w uniform 制服挂在门边
w cloak 雨衣挂在门里面 雨衣挂在最外面
w blocks 八块小木牌
w fork 墙上挂着一根调音的铜叉
b smoke 炉口上面的墙 炉边的墙 炉子上面的墙
t turned 碗倒扣在火边
t drum 桌上一只缺口的研钵
t coil 剩下的线头缠成一只大球
t glass_jar 线头装在一只大玻璃罐
t shards 一排裂了的石片
t rods 竹管一根一根插在沙罐
t cans 没有贴纸的罐头
t radio 拆开的收音机
t gear 修好的齿轮排在绒布
t covered 灶上永远留一碗
t ear 耳塞放在一只茶杯
t scales 秤旁边放着一碗小石头
t jars 盐罐从大到小
t paste 米糊的小锅
l mitts 窗台上放着一排乘客
l mugs 赶车的客人把碗放在窗台
l pegs 焦糖纸折成小灯罩
a stair 楼梯第三级到第五级
a folio 楼梯每一级靠墙的边上都放了书
f cushion 坐垫有九个
f rice 潜水衣下面放着一只盆
f box 望远镜旁边放着一只小木箱
e steamer 蒸笼叠在门边
e packs 一只没有人领的小箱子
e lanterns 门边一箱手电筒
f talljar 花桶外面一圈白
y herbs 梁上倒挂着草药 天花板的横梁钉了一排

l shells 窗台上一排最大的蚝壳
l mitts 窗台上排着没人来领的单只手套
l bottles 一排吹歪的小瓶子 小瓶里排在窗台
w knots 墙上有一排绳结
w gloves 手套洗过 墙上挂着烤干的手套
w swatch 墙上试刷了三种颜色
w coats 门口挂着两件外套
e shoes 鞋子鞋尖都朝外
e rails 地板上一条细细的铁轨
d bell 门边挂着一个修好了没人来拿的铃
j growth 量身高的刻痕 量过全家 柱子上有三代人的身高
w pin 钉了一颗钉子 墙上钉子钉歪了
w swatch 试过三种颜色
w leaves 钉着一排真的枫叶
w prints 手印，从矮到高
w mud 泥手印
w wheel 靠过的车轮
w keys 钥匙板上
w float_keys 钥匙绑着不同颜色的浮球
w pair 两把钥匙挂在同一只钩子
w hooks 墙上八个挂钩
w bands 十二个小脚环
w door_rings 门环打了一排
w belts 墙上挂着一排皮带
w cups 墙上按年份挂着六只杯子
w gloves 一副很厚的手套 晾着的手套 单只的手套
w aprons 挂着三件围裙
w towels 八条毛巾 抹布挂了一排
w coats 两件工作服
w pot 退下来的旧锅
w clock 墙上一只钟 墙上那只钟
w dial 墙上的气压表
w hat 一顶大得没人戴得下 一顶帽子追回来
w rope 墙上钉着一小段旧绳
w calendar 日历上
w chart 每天收了几桶水
w dots 用点画的图
w echo 每条是一次回声
d bell 牛铃挂在门里 门上的铃坏 门边挂着一只羊铃 门铃是一只旧羊铃
d wind 门边挂着一只哑掉的风铃 门口的风铃
l elbows 窗台被手肘磨出
l salt_leaf 窗台晒着盐渍的樱叶
l ends 窗台上有一碗剪下来的线头
l fry 窗台上的蝌蚪
g tape 一片玻璃裂了，贴着胶布
j hand 门框比脸高一点的地方
j drill 门框上有一排小孔
w flecks 墙上有一点一点红的
w pot_shadow 墙上挂锅的影子
w trials 墙上按着试颜色的手印
w nick 墙上有一道刀痕
t luncheon 便当盒有九个
t bowlpair 只有两只碗
t crumb 一包给鸟的饼干屑
t redspice 柜台的缝里嵌着
t jars_spice 每只香料罐的盖子
t milk 桌上总有一杯奶
t wrist 工作台边有一道凹下去
t coaster 漆罐的盖子当杯垫
t patchpin 针插是一只旧袜子
e gloss 门口试走的那一小段石板
e notch 门槛中间给羊蹄磨出
f ribbon 地上一条布边
f copperrow 地板钉着一排小铜钉
f anchor 地板上钉着一只铁环
l flowers 窗台上的花 窗边那盆花换过
l bowls 窗台一排小碗
l beans 窗台上一排发芽的豆子
l stones 石头排在窗台
l rocks 窗台上三颗石头
l shells 窗台上的贝壳
l bottles 窗台上放着一排小瓶
l spools 线轴排在窗边
l kettles 窗台上三把
l bread 最后一条面包放在窗边
l lamp 每个窗台一盏小灯
g patch 枫叶贴上去补
g sun 窗纸上画着几条细线
g strip 窗框上夹着一小块布
g feather 窗框里夹着一片羽毛
g samples 窗玻璃上还留着试颜色 窗边夹着一排颜色卡
g orange 窗边晒着一串橘片
t homework 桌上两堆作业
t letter 信纸用铜镇纸
t stone_book 作业本用石头
t clipped_book 作业本用铜夹子
t old_stack 桌角摞着十几本
t wrapped 抄好的书用布包着
t chess 棋盘不收 棋子少了两颗
t teapot 墨点从桌上
t ink 一小滩墨迹
t tea_lid 茶壶的盖子是另外一只
t tea_tie 茶壶盖用一根线
t teacup 留言夹在杯子底下
t pin_cork 针插在一块旧 针插在一只旧软木
t pin_wool 针都插在一只旧毛线球
t pin_persimmon 针插做成柿子
t cups 三只杯子 杯子只有一只
t loose_change 里面放零钱
t candies 一盘糖
t ash 灯芯剪下来的黑头
t threadbox 线头收在一只点心盒
t cookies 铃铛装满一只饼干盒
t screws 一块绒布
t wax 桌边滴下来的蜡
t sand 积着细沙
t purple 紫色杯印
t indent 桌上一排小凹痕
t scrape 折纸的桌上
e boots 靴子放在炉边 床边放着靴子 床底一双备用
e tall 门边一排长靴 靴子一双一双绑着
e three 鞋子三双 靴子三双
e shoes 鞋都朝着门 门口一双木屐
e rainboots 雨靴放在门里面
e moss 门口的鞋底都沾着青苔
e slippers 两双拖鞋 门口两双鞋
e pack 门边总放着一只收拾好的包
e sand 门口一小堆沙
e prints 石粉在脚垫
e blue 蓝色的脚印
e multi 五种颜色的脚印
e poles 后门边一排竹竿
e brooms 门后五把竹扫帚
e canes 门口两根拐杖
e leaves 花剪下来的叶子
e beans 豆渣留一碗
e rivet 门口一桶铆钉
e board 门边靠着一扇
e wet 门口的石板永远湿
e clothline 门里面有一条拖把布 门槛内侧铺着一块旧地毯 门口的脚垫朝里
e line 箱子不能堆过
f water 墙角地上一圈水印
f rings 地上一圈一圈水印 地上一圈圈淡印子
f chalk 地上用粉笔画着圈
f feather 楼梯口一根白羽毛
f mirror 镜子前面的地上画着
f bluepaint 地板滴满颜料
f copper 地上几片铜屑
f paper 地上掉着剪坏的纸样 地上纸屑扫成
f shavings 木屑铺了一地 刨花扫成一堆 竹条削下来的卷 竹片削下来的卷 刨花铺在
f chips 地上一圈竹屑
f spots 石砖上一圈小坑
f fibres 地上一圈剪下来的线头 地上一小段一小段的彩线头
f fine 地板缝里亮晶晶
f star 星星形状的纸屑
f black 地上也有一条黑线
f rails 地板有两道磨出来的沟
f chalkline 地上一排粉线
f bucket 木片收在旧桶里
f basin 地上放着一个小水盆
f cloth 碎布装在一只大篮子
f dark 地砖一块颜色较深 地上一小块颜色深
f puddle 地上一直有一小摊水 地上永远是湿的
c leaks 天花板上用炭笔圈
t breakfast 早饭的碗有二十只
t crusts 孩子先学会数饼
t frame_lamps 一屋子的灯骨架
t spare_pot 多一把壶是给走累
t parcel 一人一包，买多了
t seedpack 种子袋用旧信封
t leafbook 好看叶子压在一本书里
t first_batch 第一炉不卖
t felt 坐垫、鞋、帽子都是毡的
t doublehole 帽子有留两个洞
t pouch 符袋的绳子特别短
t hoofcake 点心做成蹄印
t scorched 木铲只有一边是黑
t incense 断掉的香不丢
t clayhoof 治好的鹿，留一个蹄印
t needleroll 扣子、针、小梳子
t flourpot 磨下来的粉装在罐里
t cracked 家里自己用的那把裂了
t oldpot 壶是旧的那一把
t wrappedpaper 试笔的纸不丢
t sealedbag 新袋子背面画着
w short_ladder 梯子从来不收
w tags_deer 墙上一排木牌，一只鹿一块
w mold_deer 墙上最旧的模子是一只三条腿
w flutes 墙上一排笛子由长到短
w scarves 织了很多条围巾
w fails 写坏的那几张贴在墙上
d shears 门边挂着灯芯剪
l nuzzle 窗台低的那边磨得发亮
l honey 窗台上一排蜜
l hooves 窗台上晾着一排手掌大的小鹿鞋
f straw 地上永远有一点草屑
f testgrass 屋角一盆一盆试种的草
f biscuit 掉在地上的饼屑
e rye 喝剩的麦粒撒在门口
e strawpair 门口的草鞋底缝了一层毛
e darned 鞋底补了四次
e clogs 八双木屐
"""
EXTRA = {line.split()[1] for line in RULES.split('\n\n')[0].strip().splitlines()}
MATCH = [(s,k,t) for line in RULES.strip().splitlines()
         if line.strip() for s,k,*tokens in [line.split()] for t in tokens]


@lru_cache(64)
def table_triangles(model):
    # In the supplied furniture a nominal height may include clocks, dishes,
    # etc. Find an actual planar tabletop patch with no prop above it.
    pos,n,_size,*_ = catalog[model]
    part=catalog[model][7] if len(catalog[model])>7 else 0
    with (TARGET/(f'meshes{part}.bin' if part else 'meshes.bin')).open('rb') as bank:
        bank.seek(pos)
        raw=zlib.decompress(bank.read(n))
    offset=0
    groups=[]
    while offset<len(raw):
        _,count,size=map(int,np.frombuffer(raw,dtype='<u4',count=3,offset=offset))
        offset+=12
        xyz=np.frombuffer(raw,dtype='<f4',count=count*3,offset=offset).reshape(-1,3)
        offset+=40*count
        indices=np.frombuffer(raw,dtype='<i4',count=size,offset=offset).reshape(-1,3)
        offset+=4*size
        groups.append(xyz[indices])
    return np.concatenate(groups)


@lru_cache(None)
def table_mesh(model):
    tri=table_triangles(model)
    face=tri[(np.ptp(tri[:,:,1],axis=1)<.0002)&(tri[:,0,1]>.28)&(tri[:,0,1]<1.2)]
    yy=Counter()
    for t in face:
        a,b,c=t[:,[0,2]]
        yy[round(float(t[0,1]),4)]+=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    if not yy:return None
    _,area=yy.most_common(1)[0]
    if area<.16:return None
    # The underside can be broader than a bevelled top. Of near-equal
    # candidates choose the upper plane, clear of the attached stools.
    h=max(y for y,weight in yy.items() if weight>=area*.89)
    flat=face[abs(face[:,0,1]-h)<.00015][:,:,[0,2]]
    surface=sh.union_all(sh.polygons(flat)).buffer(.0001)
    above=tri[tri[:,:,1].max(axis=1)>h+.001][:,:,[0,2]]
    obstacles=sh.union_all(sh.polygons(above)).buffer(.009) if len(above) else sh.Polygon()
    return h,surface,obstacles


@lru_cache(None)
def detail_bounds(key):
    draw(key)
    v=np.asarray(mesh.groups.pop(key))[:,:3,:2].reshape(-1,2)
    return v.min(axis=0)-.002,v.max(axis=0)+.002


@lru_cache(None)
def table_slot(model, wide, key=None):
    table=table_mesh(model)
    if not table:return
    h,surface,obstacles=table
    if key:
        # In the grass-roof district many counters already hold displays.
        # Search for a clear patch that fits this particular object's outline.
        (u,v),(r,s)=detail_bounds(key)
        x1,y1,x2,y2=surface.bounds
        for angle in (0,pi*.5):
            x,y=np.meshgrid(np.arange(x1-u+.001,x2-r,.022),np.arange(y1-v+.001,y2-s,.022))
            x,y=x.flatten(),y.flatten()
            candidate=sh.box(x+u,y+v,x+r,y+s)
            free=sh.contains(surface,candidate)&~sh.intersects(obstacles,candidate)
            if free.any():
                score=(x[free]+(u+r)*.5)**2+(y[free]+(v+s)*.5)**2
                ix=score.argmin()
                return float(x[free][ix]),float(y[free][ix]),h,angle
            u,v,r,s=-s,u,-v,r
        return
    size=.17 if wide else .106
    for x in (0,-.19,.19,-.32,.32,-.46,.46,-.59,.59):
        for y in (0,.12,-.12,.21,-.21):
            area=sh.box(x-size,y-size,x+size,y+size)
            if surface.contains(area) and not obstacles.intersects(area):return x,y,h
    return None


def wall_anchor(h, floor, k, used):
    # Try both faces of partitions. Confirm they bound a room, clear the
    # furniture and door swing, and keep other marks away.
    wide=.515 if k in ('aprons','towels','coats','wheel','molds','pins','knots','linen','uniform','cloak','blocks') else .39
    if k in ('pin','fork'):wide=.075
    cloud='里面的边' in floor
    blocked=[]
    rooms=[]
    for room in floor['房间']:
        rooms.append(sh.Polygon(room['边']).buffer(0) if cloud else sh.box(*room['范围']))
        for q in room['家具']:
            if q['高']<1 and k!='short_ladder':continue
            if '范围' in q:blocked.append(sh.box(*q['范围']))
            else:
                row=placement(q,0,3)
                blocked.append(sh.Point(row[1],-row[3]).buffer(max(q.get('宽',1),q.get('深',1))*.56))
        for q in room.get('墙上',[]):
            blocked.append(sh.box(*q['范围']) if '范围' in q else sh.Point(*q['中']).buffer(q['宽']*.58))
    for entry in floor.get('内门',floor.get('门',[])):
        pt=entry['中'] if cloud else (entry['中'],entry['在']) if entry['向']=='u' else (entry['在'],entry['中'])
        blocked.append(sh.Point(*pt).buffer(entry['宽']/2+.09))
    for wall in floor['隔墙']:
        if cloud:
            coords=wall['线']
            if len(coords)!=2:continue
            (x,y),(u,v)=coords
            half=wall['厚']/2
        else:
            x,y,u,v=wall
            half=.5*min(abs(u-x),abs(v-y))
            if u-x>v-y:y=v=(v+y)/2
            else:x=u=(u+x)/2
        length=float(np.hypot(u-x,v-y))
        if length<2*wide+.1:continue
        a=np.arctan2(v-y,u-x)
        for side in (1,-1):
            angle=a if side==1 else a+pi
            for span in np.arange(wide+.04,length-wide-.04,.19):
                px=x+span*cos(a)-sin(angle)*(half+.004)
                py=y+span*sin(a)+cos(angle)*(half+.004)
                if any(isinstance(vv,tuple) and len(vv)>1 and np.hypot(px-vv[0],py-vv[1])<2*wide for vv in used):continue
                p=sh.Polygon([(px+s*cos(angle)-t*sin(angle),py+s*sin(angle)+t*cos(angle))
                              for s,t in ((-wide,.018),(wide,.018),(wide,.17),(-wide,.17))])
                if not any(g.contains(p)for g in rooms):continue
                if any(b.intersects(p)for b in blocked):continue
                used.add((px,py))
                return px,py,1.62,angle


def stair(h,k):
    st=h.get('楼梯') or {}
    if st.get('种')!='回转' or not st.get('每层'):return []
    a,b,c,d=st['范围']
    width=(c-a-.06)*.5
    near=c-width if a<0 else a
    level=st['每层'][0]
    n=level['级数']
    rise=level['升']/n
    run=(d-b-1)/((n+1)//2-1)
    if k=='stair':
        return [[f'A/{k}',near+width*.5,(i+1)*rise+.002,-b-(i+.5)*run,0] for i in (2,3,4)]
    if run<.213:return []
    return [[f'A/{k}',near+(width-.107 if a<0 else .107),(i+1)*rise+.002,-b-(i+.5)*run,0] for i in range((n+1)//2-1)]


def locate(h,s,k,used):
    floor=h['里面'][0]
    rooms=floor['房间']
    e=h.get('外观',{})
    cloud='里面的边' in floor
    if k=='wheel_wear':
        for q in floor.get('家具',[]):
            if '转车盘' not in q['型号']:continue
            left,bottom,right,top=q['范围']
            for room in rooms:
                if room['名']!=q['房间']:continue
                a,b,c,d=room['范围']
                x=right+.43 if c-right>1.0 else left-.43
                if a+.3<x<c-.3:return x,(bottom+top)/2,.004,0
        return
    if '外观' not in h and s!='t':return
    if not cloud and not isinstance(e.get('门'),list) and s!='t':return
    # The 2.2 m wide grass house has no unobstructed corner. Use the
    # inner corner beside the short stove and the clear west wall behind it.
    if h.get('地方')=='鹿鸣原' and h['编号']==4501:
        if k=='testgrass':return -.86,2.23,.003,0
        if k=='short_ladder':return -1.096,3.07,.002,-pi*.5
    if s=='b' and not cloud:
        for room in rooms:
            for q in room['家具']:
                if q['东西'] not in ('小铁炉','壁炉','一口灶','大烤炉'):continue
                a,b,c,d=q['范围']
                wall=q['背靠']
                if wall=='前' and abs(b-.4)<.01 and not any(abs(w['中']-(a+c)*.5)<w['宽']/2+.3 for w in e['窗'] if w['层']==1 and w['面']=='S'):
                    return (a+c)*.5,.404,1.7,0
                if wall=='后' and abs(h['深']-d-.4)<.01 and not any(abs(w['中']-(a+c)*.5)<w['宽']/2+.3 for w in e['窗'] if w['层']==1 and w['面']=='N'):
                    return (a+c)*.5,d-.004,1.7,pi
                if wall in ('左','右') and abs(max(abs(a),abs(c))-h['宽']/2+.4)<.01:
                    face='W' if wall=='左' else 'E'
                    if any(abs(w['中']-(b+d)*.5)<w['宽']/2+.3 for w in e['窗'] if w['层']==1 and w['面']==face):continue
                    if h.get('左边贴着同一栋' if wall=='左' else '右边贴着同一栋'):continue
                    return (a+.004 if wall=='左' else c-.004),(b+d)*.5,1.65,(-pi/2 if wall=='左' else pi/2)
        return
    if s=='t':
        for room in rooms:
            for item in room['家具']:
                if not any(t in item['东西'] for t in ('桌','台','圆几','柜台')):continue
                if k=='wrist' and '工作台' not in item['东西']:continue
                if k=='redspice' and '柜台' not in item['东西']:continue
                # 10945 is the narrow stall. The parcel on its only table
                # sits toward the back, leaving 8 cm clear of the front tray.
                share=h.get('地方')=='鹿鸣原' and h['编号']==10945 and k=='mini_crusts'
                if '放大' in item or (id(item) in used and not share) or '型号' not in item:continue
                row=placement(item,0,3)
                wide=k in ('homework','old_stack','chess','cups','ink','teapot','scrape','luncheon','bowlpair','jars_spice')
                if h.get('地方')=='鹿鸣原':
                    if room.get('类') in ('bath','wc') or item['东西'] in ('洗手台','短灶台'):continue
                    slot=table_slot(row[0],wide,('A/' if k in EXTRA else 'T/')+k)
                else:slot=table_slot(row[0],wide)
                if slot:
                    used.add(id(item))
                    dx,dz,height,*turn=slot
                    a=row[4]
                    return row[1]+cos(a)*dx+sin(a)*dz,-row[3]+sin(a)*dx-cos(a)*dz,height+.001+room.get('抬高',0)+item.get('离地',0),a+sum(turn)
        return
    if s in ('l','g'):
        if cloud:
            for w in floor['窗']:
                if w['宽']<.7 or id(w) in used:continue
                if abs(w['朝']%90)>.01:continue
                px,py=w['中']
                a=w['朝']*pi/180
                used.add(id(w))
                gap=.302 if s=='g' else .15
                return px+cos(a)*gap,py+sin(a)*gap,w['底']+.002,a+pi/2
            return
        for w in e['窗']:
            if w['层']!=1 or w.get('块') or w['宽']<.68 or '堵起' in w.get('式','') or w.get('式') in ('店面开口','打开的铺面') or w['面'] not in ('S','N','W','E') or id(w) in used:continue
            used.add(id(w))
            u=w['中']
            d=.124 if s=='g' else .258
            x,y,a={'S':(u,d,0),'N':(u,h['深']-d,pi),'E':(h['宽']/2-d,u,pi/2),'W':(-h['宽']/2+d,u,-pi/2)}[w['面']]
            return x,y,w['底']+.001,a
        return
    if cloud:
        gate=next((q for q in floor['门'] if q['种']=='大门'),None)
        if not gate:return
        x,y=gate['中']
    else:
        gate=next((q for q in e['门'] if q['层']==1 and q['面']=='S' and not q.get('块')),None)
        if not gate:return
        x,y=gate['中'],h.get('外墙厚',.4)
    r=gate['宽']/2
    if s=='j' and not cloud:return x-r+.002,y-.126,0,-pi/2
    if s=='d' and not cloud:return x+r+.067,y+.003,1.83,0
    if s=='d' and cloud and abs(y-.4)<.01 and abs(x)+r+.11<h['宽']*.5-h['圆角']:
        return x+r+.072,y+.004,1.81,0
    if s=='y' and not cloud:
        for room in rooms:
            a,b,c,d=room['范围']
            if abs(b-y)<.01 and c-a>2 and d-b>2:
                return (a+c)/2,y+.244,floor['净高']-.12,0
    if s=='c':
        for room in rooms:
            a,b,c,d=room['范围']
            if c-a>2 and d-b>2:
                return (a+c)/2,b+1.22,floor['净高']-.003,0
    if s=='w' and k=='short_ladder':
        slot=wall_anchor(h,floor,k,used)
        if slot:return slot[0],slot[1],.002,slot[3]
        return
    if s=='w' and not cloud:
        width=.52 if k in ('aprons','coats','towels','wheel','molds','linen','knots','uniform','cloak','fork','pins','blocks') else .075 if k=='pin' else .39
        exclusions=[(q['中']-q['宽']/2-.11,q['中']+q['宽']/2+.11)
                    for q in e['门']+e['窗'] if q['面']=='S' and q['层']==1]
        for room in rooms:
            a,b,c,d=room['范围']
            if abs(b-y)>.005 or c-a<2:continue
            for u in np.arange(a+width+.12,c-width-.12,.14):
                if any(lo-width<u<hi+width for lo,hi in exclusions):continue
                if any(q['范围'][1]<.68 and q['高']>=1.02 and q['范围'][0]-width<u<q['范围'][2]+width for q in room['家具']):continue
                if any(isinstance(v,tuple) and abs(v[0]-u)<1.08 for v in used):continue
                used.add((u,))
                return u,y+.004,1.58,0
    if s=='w':return wall_anchor(h,floor,k,used)
    if s not in ('e','f'):return
    size=.4 if k in ('slippers','three','board','line','chalkline','black','rails','rings','clogs') else .21
    rooms=sorted(rooms,key=lambda v:v.get('类') in ('wc','bath','laundry'))
    for room in rooms:
        region=sh.Polygon(room['边']).buffer(0) if cloud else sh.box(*room['范围'])
        if region.area<2:continue
        a,b,c,d=region.bounds
        if s=='e' and region.distance(sh.Point(x,y))>.18:continue
        blocked=[]
        for q in room['家具']:
            if '范围' in q:blocked.append(sh.box(*q['范围']))
            else:
                t=placement(q,0,3)
                blocked.append(sh.Point(t[1],-t[3]).buffer(max(q.get('宽',1),q.get('深',1))*.58))
        if '范围' in (h.get('楼梯') or {}):blocked.append(sh.box(*h['楼梯']['范围']))
        slots=[(x+sg*(r+size+.1), y+.33) for sg in (1,-1)]+[(x+sg*(r+size+.08),y+d0) for sg in (-1,1) for d0 in (.68,.94,1.21)]
        if k=='testgrass':
            slots=[(u,v) for du,dv in ((.243,.25),(.52,.25),(.243,.51),(.70,.25),(.243,.71)) for u in (a+du,c-du) for v in (b+dv,d-dv)]
        if k in ('prints','blue','multi','wet','clothline','line','notch','gloss'):slots.insert(0,(x,y+.31))
        if k in ('boots','feather','bluepaint','spots'):
            if k=='feather' and '范围' in (h.get('楼梯') or {}):
                l,m,u,v=h['楼梯']['范围']
                slots=[((l+u)/2,m-.33)]
            if k!='feather':
                slots=[]
                for q in room['家具']:
                    if not any(t in q['东西'] for t in dict(boots=('床','炉'),bluepaint=('画架','画桌'),spots=('工作台',))[k]):continue
                    if '范围' in q:
                        l,m,u,v=q['范围']
                        slots.extend([((l+u)/2,m-.32),((l+u)/2,v+.32),(l-.29,(m+v)/2),(u+.29,(m+v)/2)])
        elif s=='f' and k!='testgrass':
            slots=[(a+.17+(c-a-.34)*p,b+.26+(d-b-.52)*q) for p in (.22,.79,.51) for q in (.2,.51,.8)]
        for u,v in slots:
            item=sh.box(u-size,v-.19,u+size,v+(.95 if k in ('blue','multi') else .24))
            if not region.contains(item) or any(g.intersects(item) for g in blocked):continue
            if k=='testgrass' and (item.distance(sh.Point(x,y))<r+.5 or room.get('类') in ('bath','wc')):continue
            if k=='testgrass' and any(item.distance(sh.Point(*(q['中'],q['在']) if q['向']=='u' else (q['在'],q['中'])))<q['宽']/2+.47 for q in floor['内门']):continue
            if any(isinstance(o,tuple) and len(o)>1 and abs(u-o[0])<.57 and abs(v-o[1])<.56 for o in used):continue
            used.add((u,v))
            rug=room.get('地毯') or {}
            high=.02 if isinstance(rug,dict) and '范围' in rug and sh.box(*rug['范围']).contains(sh.Point(u,v)) else .004
            return u,v,high+room.get('抬高',0),0


def plans_for(root,slug):
    if slug!='star':
        for h in designs(root,slug):
            if slug=='oldcity' and h.get('名字'):continue
            yield h
        return
    from star_homes import designs as towers
    for h in towers(root):
        if h.get('痕迹') and h.get('里面'):
            for i,row in enumerate(h['里面']):
                if '跟哪一层一样' in row:
                    h['里面'][i]={**h['里面'][row['跟哪一层一样']-1],**row}
            yield h

def bake(root):
    OUT.mkdir(exist_ok=True)
    global catalog
    catalog=json.loads((TARGET/'catalog.json').read_bytes())
    counters=Counter()
    audit=[]
    plans_by_slug={}
    import trace_fit,trace_mount
    for slug,area in (PLACES|dict(star="星川")).items():
        trace_fit.district=slug
        plans={}
        for h in plans_for(root,slug):
            hid=str(h['编号'])
            if h.get('里面') and h.get('痕迹'):
                rows=[]
                used=set()
                for note in h.get('痕迹',[]):
                    match=next(((s,k) for s,k,t in MATCH if t in note),None)
                    if match and match[0]=='a':
                        group=stair(h,match[1])
                        if group:
                            rows.extend(group)
                            counters[group[0][0]]+=1
                            audit.append([area,h['编号'],note,'已放置局部细节'])
                            continue
                    slot=locate(h,*match,used) if match else None
                    if slot is None and area=='鹿鸣原' and match and match[1] in ('frame_lamps','breakfast','crusts','hoofcake'):
                        match=('t','mini_'+match[1])
                        slot=locate(h,*match,used)
                    audit.append([area,h['编号'],note,'已放置局部细节' if slot else '待定位' if match else '待处理'])
                    if slot:
                        s,k=match
                        key=({'l':'L','g':'L','j':'W','d':'W','w':'W','t':'T'}.get(s,'F'))+'/'+k
                        if k in EXTRA:key='A/'+k
                        u,v,z,a=slot
                        rows.append([key,round(u,5),round(z,5),round(-v,5),round(a,6)])
                        counters[key]+=1
                supplement(h,used,rows,audit[-len(h['痕迹']):],counters,sys.modules[__name__])
                if rows:plans[hid]=rows
        plans_by_slug[slug]=plans
        print(slug,len(plans),sum(map(len,plans.values())),flush=True)
    index={}
    # Finish all models before replacing a working bank or any region's lookup.
    # Validate every plan before replacing the bank. Third-party geometry
    # helpers can return numpy scalars, including values from float32 meshes.
    exports = {slug: json.dumps(plans, separators=(',',':'), allow_nan=False,
                               default=lambda x: x.item()) for slug, plans in plans_by_slug.items()}
    pending=OUT/'marks.bin.new'
    with pending.open('wb') as bank:
        for key in sorted(counters):
            draw(key)
            raw=np.array(mesh.groups.pop(key))
            vertices=raw[:,:3,:][:,:,[0,2,1]]
            vertices[:,:,2]*=-1
            vertices=vertices[:,::-1,:]
            normal=np.cross(vertices[:,2]-vertices[:,0],vertices[:,1]-vertices[:,0])
            n=np.linalg.norm(normal,axis=1)
            ok=n>1.e-10
            normal=normal[ok]/n[ok,None]
            colors=np.column_stack([raw[ok,3,:]/255,np.ones(ok.sum())])
            data=b''.join(x.astype('<f4').tobytes() for x in
                         (vertices[ok],np.repeat(normal,3,axis=0),np.repeat(colors,3,axis=0)))
            packed=zlib.compress(data,7)
            index[key]=[bank.tell(),len(packed),len(data),int(ok.sum()*3)]
            bank.write(packed)
    # A background Godot walk can keep this bank open on Windows.
    # Wait for the reader before replacing the bank and writing offsets.
    import time
    for attempt in range(180):
        try:
            pending.replace(OUT/'marks.bin')
            break
        except PermissionError:
            if attempt == 179:
                raise
            time.sleep(1)
    for slug,plans in plans_by_slug.items():
        (OUT/(slug+'.json')).write_text(exports[slug],encoding='utf8')
    (OUT/'marks.json').write_text(json.dumps(index,separators=(',',':')),encoding='utf8')
    trace_mount.save(OUT,plans_by_slug)
    if len(sys.argv)>2:
        with open(sys.argv[2],'w',newline='',encoding='utf-8-sig') as report:
            writer=csv.writer(report)
            writer.writerow(['地区','编号','设计内容','进度'])
            writer.writerows(audit)
    print(len(counters),sum(counters.values()),len(audit))


if __name__=='__main__':
    bake(Path(sys.argv[1]))
