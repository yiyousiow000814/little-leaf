"""Final append-only pass for small domestic props, using measured support surfaces.

This pass only depicts a static part of the brief. For example, a feather floating
in a pail can be modelled, whereas a character's habit or a noise cannot.
"""
from math import cos, sin, pi, tau
from functools import lru_cache
import numpy as np
import shapely as sh
from mesh import Frame, shade
from trace_models import CLOTH, GOLD, INK, ring, vessel
import trace_lived as tl

RULES="""
ceiling M/wall_c_kite 天花板上卡着一只 天花板上挂着第一只飞丢
ceiling M/wall_c_snags 勾着三段断掉
ceiling M/wall_c_ivory 蒸笼上面的天花板
ceiling M/wall_c_kite 天花板上有一只风筝
ceiling M/wall_c_herbs 梁上挂着的草药
ceiling M/wall_c_cloud 天花上有一小块给蒸汽
ceiling baskets 天花板下挂满篮子
ceiling X/hoist 家里的小吊钩
ceiling origami 线上一串一串挂着
brace M/wall_r_umbrellas 屋檐下倒挂着十几把
brace M/wall_r_nails 屋檐下的钉子
pane M/wall_g_strings 弦挂在窗边
leg M/floor_tile 图桌一角垫着旧瓦片
leg M/floor_shim 旧的那块拿来垫桌脚
leg fold 桌脚下面垫着折起来的旧布
leg book 桌脚下垫着一本
leg shell 桌脚下面垫着一片扇贝
leg scissors 剪刀用绳子绑在桌脚
leg ring 每张桌子底下有一只铁环
leg corner 桌脚旁边放着三块
leg button 纽扣滚到柜子下面
rug darn 地垫边上缝过
rug stain 茶杯底在毯子边
rug fade 圆毯中间颜色最浅
wall ladder 梯子有一级换过
w hooks 每件都附一根长钩
w repairs 修好没人来拿的东西
w backcloth 最红的那一匹放在最里面
w bamboo 竹竿上深绿色的印子
w herbs 竹匾边上夹着一排压干
w pinks 樱色有七种
w saw 量米的木斗磨得发亮
w map 海图上贴满小布条
w brass 最大的铜盘拿来当镜子
w mirror 镜子有三面 试梳子的镜子
w feathers 镜子边夹着几根羽毛
w belt 镜子旁边钉着一条带子
w bridge 同一个窗子，同一座桥
w fog 画着一格一格的雾天
w post 格子最上面一排是要飞着送
w gauge 门后画着桥
w yarn 毛线照天空的颜色排
w socks 一年四季都穿厚袜子
w tools 锤子挂得很整齐
w bells 菜一起锅就敲一下铜铃
w cap 制服帽刷得很干净
w string 断掉的弦绕成圈
b legs 长绑腿晾在火塘边
b books 书脊朝着暖炉
b mits 炉子边烤着两双手套
b fire 废稿拿来引火
b peels 炉子上烤着一排橘子皮
e flower 靠门的花换得最勤
e stepfruit 给早班船的人留六个
e pillow 最靠门的那块坐垫
e chicken 有一只鸡不肯睡鸡舍
e soaked 雨鞋倒着插在木桩
e shoes 鞋带的颜色照花
e speckle 鞋子上总有白点
e M/seat_boots 出门的靴子放在门
d ticks 门牌旁边有一排小刻痕
f lantern 破掉的灯笼舍不得丢
f pillow 角落那张坐垫没有人坐 仓里的猫有自己的坐垫
f four 坐垫只有四个
f hats 斗笠一个叠一个
f redstool 小板凳全是用做坏的桶 家里的凳子都是锯短的桶
f bucket 水桶里漂着一根白羽毛
f mats 没编完的席子
f sockbasket 第一个学着编的篓子
f weather 有一堆箱子盖着油布
f petals 墙脚堆着蒸过的花瓣
f toys 孩子的玩具住在
f leaf 箱子上贴着一片叶子
f mint 裂掉的罐子种了薄荷
f bento 便当盒叠到窗台
f flowers 茶叶渣放在花盆里
f shavings 木屑扫进铁盒里
f M/floor_glove 手套总是只找得到一只
f stool 墙角有一把只剩三只脚
t feather 一整盒羽毛
t scale 秤上面贴着一只纸
t scale2 秤的盘子擦得比窗户
t scale3 称豆子的秤一边绑
t scale4 秤的旁边放着一颗松果
t broom 自己用的那把缺两个齿
t horse 木马的耳朵 木头马的耳朵
t pot 每只罐子里面留着一个大拇指
t ledger 名册翻开的那一页
t flower2 花束的绳子比别的城
t A/turned 吃完的客人把碗倒扣
t shaker 耳塞放在盐罐旁边
t bun 包子褶子十八个
t cable 剪下来的一小段电缆
t jar 剪过的票根收在糖罐
t nails 拿铆钉当书挡
t cloth 织错的那一格
t clothjar 罐子盖上包的布
t stars 星图的一角
t seeds 枣核堆得最高
t wax 点剩的短蜡烛
t matches 火柴盒叠成
t coins 零钱罐分成五个
t shawl 织到一半的袖子
t tray 颜料盘干了
t cookies 失败的形状像小狗
t tag 盒子上绑一张小卡
t stamp 印章用得太久
t kettle 家里的水壶、门把手
t knife 工具上都绑一颗软木
t till 收钱的盘子旁边
counter change 柜台下面多一级木台阶
counter indent 柜台下面有一只羊
bath cuttings 剪下来的枝也留着
bath towels 洗澡间里挂着三条
hall trail 走廊的木板，跑过的那一条
"""
RULES=[(t,s,k if '/' in k else 'X/'+k)
       for s,k,*words in (line.split() for line in RULES.strip().splitlines()) for t in words]


def ceiling(h,key,rows,kite_owner=False):
    # Do not attach to an unmodelled roof, skylight or stair cutout.
    fl=h['里面'][0]
    low,high=tl.bounds(key)
    if key.endswith('kite') and not kite_owner and not any('风筝' in q.get('东西','') or '纸鸢' in q.get('东西','') for r in tl._rooms(h) for q in tl._furniture(h,r)):return
    for room in tl._rooms(h):
        height=room.get('净高',fl.get('净高') or fl.get('层高'))
        if not height or height+low[2]<2.035:continue
        poly=tl._polygon(room)
        items=tl._furniture(h,room)
        focus=[tl._item(q).centroid for q in items if any(t in q.get('东西','') for t in ('蒸笼','茶炉','炉','灶'))]
        if key.endswith(('cloud','ivory')) and not focus:continue
        if not key.endswith(('cloud','ivory')):
            focus=[]
            x,y,u,v=poly.bounds
            for i,j in ((.29,.35),(.7,.64),(.28,.74),(.69,.33)):focus.append(sh.Point(x+(u-x)*i,y+(v-y)*j))
        if fl.get('上楼') and fl['上楼'].get('外'):
            poly=poly.difference(sh.Point(*fl['上楼']['心']).buffer(fl['上楼']['外']))
        stair=(h.get('楼梯') or {}).get('范围')
        if stair:poly=poly.difference(sh.box(*stair))
        for p in focus:
            for a in (0,pi/2):
                rect=tl._rect(p.x,p.y,a,low,high)
                if not poly.contains(rect) or rect.distance(poly.centroid)<.26:continue
                if any(q.get('高',0)+.03>height+low[2] and tl._item(q).intersects(rect) for q in items):continue
                z=fl.get('底',0)+height-.003
                if tl._fit_frame(key,p.x,p.y,z,a,rows):return tl._row(key,p.x,p.y,z,a)


def brace(h,key,rows):
    roof=(h.get('外观') or {}).get('屋顶') or {}
    if not isinstance(roof,dict) or not isinstance(roof.get('檐口'),(int,float)):return
    if roof.get('形')!='两面坡' or not h.get('深'):return
    # Install on the long side only. The two little brackets bridge ~19 cm.
    low,high=tl.bounds(key)
    if roof.get('脊')=='山墙朝街':
        sides=[(h['宽']/2+.152,h['深']/2,pi/2,h['深']),(-h['宽']/2-.152,h['深']/2,-pi/2,h['深'])]
    else:sides=[(0,-.152,0,h['宽']),(0,h['深']+.152,pi,h['宽'])]
    for x,y,a,width in sides:
        if width<high[0]-low[0]+.28:continue
        z=roof['檐口']-.164
        if z+low[2]<2.06:continue
        if any((x-u)**2+(y-v)**2<(d['宽']/2+1)**2 and d.get('底',0)+d.get('高',2)>z+low[2] for u,v,_,d in tl._openings(h,True)):continue
        if tl._fit_frame(key,x,y,z,a,rows):return tl._row(key,x,y,z,a)


@lru_cache(None)
def feet(api,model):
    # Use the furniture mesh's bottom contacts. Never place a wedge at the
    # corners of a bounding box if the actual piece has no leg there.
    tri=api.table_triangles(model)
    bottom=tri[tri[:,:,1].max(axis=1)<.012][:,:,[0,2]]
    if not len(bottom):return []
    soles=sh.union_all(sh.polygons(bottom)).buffer(.003)
    return [(float(p.centroid.x),float(p.centroid.y)) for p in sh.get_parts(soles)
            if .0005<p.area<.025 and max(np.subtract(p.bounds[2:],p.bounds[:2]))<.173]


def furniture(h,site,key,rows,api):
    import trace_seat
    words=('图桌','图台') if key.endswith('_tile') else ('柜',) if key.endswith('button') else ('柜台','吧台','收银') if site=='counter' else ('桌','工作台','长台')
    for q,model,x,z,neg,a,_,room,fl in trace_seat.items(h,api):
        if not any(t in q['东西'] for t in words) or q.get('离地',0)>.02:continue
        if site=='counter':
            lo,hi,*_=trace_seat.mesh_data(api,model)
            candidates=[(0,hi[2]+.27),(.34,hi[2]+.27),(-.34,hi[2]+.27)]
        else:candidates=feet(api,model)
        for i,j in candidates:
            u=x+cos(a)*i+sin(a)*j
            v=-neg+sin(a)*i-cos(a)*j
            face=tl._rect(u,v,a,*tl.bounds(key))
            if not tl._polygon(room).covers(face):continue
            if any(obj is not q and tl._item(obj).intersects(face) for obj in tl._furniture(dict(h,里面=[fl]),room)):continue
            if site=='counter' and any(sh.Point(ox,oy).distance(face)<op['宽']/2+.45 for ox,oy,_,op in tl._openings(h)):continue
            mat=room.get('地毯')
            base=z+.003+(.016 if isinstance(mat,dict) and '范围' in mat and sh.box(*mat['范围']).covers(face) else 0.)
            if tl._fit_frame(key,u,v,base,a,rows):return tl._row(key,u,v,base,a)


def carpet(h,key,rows):
    for room in tl._rooms(h):
        rug=room.get('地毯')
        if not isinstance(rug,dict) or '范围' not in rug:continue
        x,y,u,v=rug['范围']
        candidates=[((x+u)/2,(y+v)/2)] if key=='X/fade' else [(x+(u-x)*i,t) for i in (.5,.35,.7) for t in (y+.056,v-.056)]
        for a,b in candidates:
            face=tl._rect(a,b,0,*tl.bounds(key))
            if any(tl._item(q).intersects(face) for q in tl._furniture(h,room)):continue
            z=tl._base(h,room)+.02
            if tl._fit_frame(key,a,b,z,0,rows):return tl._row(key,a,b,z,0)


def supplement(h,rows,notes,counters,api):
    for line in notes:
        if line[3] not in ('待处理','待定位'):continue
        rule=next(((s,k) for t,s,k in RULES if t in line[2]),None)
        if not rule:continue
        site,key=rule
        if site=='ceiling':item=ceiling(h,key,rows)
        elif site=='brace':item=brace(h,key,rows)
        elif site=='rug':item=carpet(h,key,rows)
        elif site in ('leg','counter'):item=furniture(h,site,key,rows,api)
        elif site in ('bath','hall'):
            rooms=[r for r in h['里面'][0]['房间'] if
                   (r.get('类') in ('bath','wc') or any(t in r.get('名','') for t in ('厕所','洗澡','浴室'))) and site=='bath'
                   or (r.get('类')=='pass' or '廊' in r.get('名','')) and site=='hall']
            if not rooms:continue
            view=dict(h,里面=[{**h['里面'][0],'房间':[dict(q,类='work',名='') for q in rooms]}])
            item=tl._wall_site(view,'w',key,rows) if site=='bath' else tl._floor_site(view,'f',key,rows)
        elif site=='pane':
            item=None
            lo,hi=tl.bounds(key)
            for x,y,a,window in tl._openings(h,True):
                if window['宽']<.68 or window.get('高',0)<.67:continue
                tx,ty=x-.045*sin(a),y+.045*cos(a)
                z=window.get('底',.94)+window['高']-.648
                if tl._fit_frame(key,tx,ty,z,a,rows):
                    item=tl._row(key,tx,ty,z,a)
                    break
        elif site=='wall':
            item=tl._wall_site(h,'w',key,rows)
            if item:
                item[2]=.004+h['里面'][0].get('底',0)
                if not tl._fit_frame(key,item[1],-item[3],item[2],item[4],rows):item=None
        else:
            add=tl.recover(h,site,key,set(),rows,api)
            item=add[0] if add else None
        if item:
            counters[item[0]]+=1
            rows.append(item)
            line[3]='已放置局部细节'
        else:line[3]='待定位'

OAK='a56b43'
WHEAT='dbb776'
CREAM='efdebb'
TEAL='447b78'
RED='a74433'
GREEN='748843'
STEEL='686968'


def basket(f,r):
    f.rod((0,0,.002),(0,0,r*.91),.78*r,OAK,r,n=12)
    f.rod((0,0,r*.91),(0,0,r*.92),r*.96,'70503a',n=12)
    for i in range(4):
        ring(f,0,0,(.17+i*.23)*r,r*(.823+i*.055),WHEAT,wire=.006)
    for i in range(12):
        a=i*tau/12
        f.rod((.78*r*cos(a),.78*r*sin(a),0),(r*cos(a),r*sin(a),r*.9),.005,WHEAT,n=4)


def plumes(f,s):
    f.rod((0,0,0),(0,0,.175),.002,OAK,n=4)
    for i in range(9):
        for side in (-1,1):
            f.rod((0,0,.032+i*.014),(side*.018*(1-.09*i),0,.056+i*.014),.007,s,.001,n=4)


def shelves(f,k):
    if k=='saw':
        f.b(0,.036,0,.46,.075,.043,OAK)
        f.b(-.044,.112,-.097,.218,.203,.023,OAK)
        for s in (-1,1):
            f.b(-.044+s*.093,.112,-.036,.014,.187,.12,WHEAT)
            f.b(-.044,.112+s*.087,-.036,.184,.014,.12,WHEAT)
        f.b(.147,.081,-.111,.035,.012,.341,WHEAT)
        f.rod((.147,.029,.011),(.147,.088,.011),.007,GOLD)
    elif k=='pinks':
        f.b(0,.021,0,.571,.045,.032,OAK)
        for j,c in enumerate(('f7d4cd','f3c5be','efb4b1','eca5aa','e893a0','e18490','ce7780')):
            f.b(.077*(j-3),.041,-.082,.071,.013,.201,c)
            f.b(.077*(j-3),.054,.012,.012,.013,.048,WHEAT)
    elif k=='ladder':
        for sign in (-1,1):f.b(sign*.201,.022,.86,.039,.04,1.72,OAK)
        for j in range(7):f.b(0,.018,.183+.234*j,.379,.036,.04,CREAM if j==3 else OAK)
    elif k in ('brass','mirror','feathers','belt'):
        if k=='brass':
            f.rod((0,0,0),(0,.025,0),.194,GOLD,n=24)
            ring(f,0,.03,0,.18,CREAM,True,.007)
            for i in range(12):f.ball(.143*cos(i*tau/12),.028,.143*sin(i*tau/12),.007,OAK)
            return True
        side=k=='mirror'
        for i in range(-1 if side else 0,2 if side else 1):
            w=.214 if i else .289
            p=f.sub(.249*i,.041 if i else .014,0,.227*i)
            p.b(0,0,0,w,.028,.49,OAK)
            p.b(0,.016,0,w-.037,.008,.45,'9cc0c1')
            p.b(-.25*w,.021,0,.008,.003,.406,'d4e2d5')
            for j in (-1,1):p.ball(j*(.5*w-.011),.021,.232,.007,GOLD)
        if k=='feathers':
            for i in range(3):plumes(f.sub(.081+i*.023,.032,-.139),CLOTH[i])
        if k=='belt':
            f.b(.195,.013,-.048,.039,.018,.502,'975435')
            for j in range(6):f.ball(.195,.024,-.273+.022*j,.004,GOLD)
            ring(f,.195,.025,.176,.022,GOLD,True)
    elif k in ('fold','book','shell','scissors','ring','corner','button'):
        if k=='fold':
            for i in range(3):
                f.b(0,0,.003+.006*i,.153,.141,.006,CLOTH[5],rot=i*.032)
                f.b(0,-.064,.007+.006*i,.153,.003,.001,CREAM)
        if k=='book':
            f.b(0,0,.018,.166,.205,.029,CREAM)
            for z in (.002,.036):f.b(0,0,z,.17,.209,.005,'854434')
            f.b(-.083,0,.021,.009,.207,.036,'904633')
            for y in (-.073,.073):f.b(-.088,y,.021,.003,.008,.033,GOLD)
        if k=='shell':
            for j in range(-6,7):
                f.rod((0,-.005,.006),(.092*sin(j*.19),-.103*cos(j*.19),.008),.005,shade(CREAM,.8+.15*(j%2)),.011)
        if k=='scissors':
            ring(f,0,0,.336,.041,OAK,wire=.004)
            f.rod((0,.04,.336),(0,.052,.189),.003,WHEAT)
            for i in (-1,1):
                ring(f,i*.019,.055,.169,.019,INK,True)
                f.rod((i*.019,.055,.149),(-i*.021,.055,.052),.008,STEEL,.001)
        if k=='ring':
            ring(f,0,0,.303,.043,STEEL,wire=.006)
            f.rod((0,.043,.303),(0,.058,.167),.003,WHEAT)
            f.rod((0,.051,.124),(0,.065,.124),.053,WHEAT,n=12)
        if k=='corner':
            for j in range(3):
                p=f.sub(.111+j*.047,-.109-.023*(j%2),0,.208*sin(j))
                p.b(0,0,.017,.041,.108,.034,OAK)
                p.b(0,.066,.016,.022,.04,.018,WHEAT)
        if k=='button':
            f.rod((.065,.063,0),(.065,.063,.008),.024,'cc8f4b',n=12)
            ring(f,.065,.063,.008,.022,CREAM,wire=.002)
            for i in (-1,1):f.ball(.065+i*.006,.063,.008,.003,INK)
    elif k in ('trail','darn','stain','fade'):
        if k=='darn':
            for i in range(11):
                x=(i-5)*.016
                f.rod((x,-.055,.002),(x+.011,-.025,.003),.0024,CREAM if i<4 else TEAL)
        if k=='stain':ring(f,0,0,.002,.043,'8b6545',wire=.003)
        if k in ('trail','fade'):
            for j in range(17):
                y=.014*(j-8)
                x=.057*sin(j*1.81)
                f.b(x,y,.002,.35-.014*abs(j-8) if k=='fade' else .68,.005,.002,shade(WHEAT,.87+.1*cos(j)))
    elif k in ('ceiling','hoist','origami','baskets'):
        f.b(0,0,-.011,.856,.059,.033,OAK)
        count={'hoist':1,'baskets':4,'origami':5}[k]
        for j in range(count):
            x=(j-(count-1)/2)*.194
            z=-.159-.051*sin(j*2)
            f.rod((x,0,-.013),(x,0,z),.003,INK)
            if k=='hoist':
                ring(f,0,0,z,.037,STEEL,True,.008)
                f.rod((.014,0,z-.03),(.014,0,z-.12),.006,INK)
                f.rod((.014,0,z-.12),(-.03,0,z-.12),.008,INK)
                f.rod((-.03,0,z-.12),(-.03,0,z-.098),.008,INK)
            if k=='baskets':
                ring(f,x,0,z-.086,.087,OAK,True,.005)
                basket(f.sub(x,0,z-.151),.08)
            if k=='origami':
                for i in range(3):
                    g=f.sub(x,0,z+.058*i,j+i)
                    for side in (-1,1):g.tri((-.051,0,0),(.067,0,-.006),(0,side*.053,.042),CLOTH[(i+j)%8])
                    g.rod((.04,0,0),(.052,0,.031),.006,CREAM,.002)
    elif k in ('fog','bridge','map','gauge','ticks','post','backcloth','bamboo','herbs'):
        if k=='herbs':
            f.rod((0,0,0),(0,.02,0),.184,WHEAT,n=18)
            ring(f,0,.018,0,.185,OAK,True,.009)
            for j in range(11):f.ball(.135*cos(j*.57),.029,.135*sin(j*.57),.012,shade(GREEN,.82+.21*cos(j)),.55,2.21)
        elif k=='bamboo':
            for i in range(11):
                x=.035*(i-5)
                f.rod((x,.021,-.37),(x,.021,.26),.016,WHEAT)
                for j in range(5):f.b(x,.038,.18-.082*j,.03,.004,.011,GREEN)
        elif k=='backcloth':
            f.b(0,.027,.26,.451,.049,.048,OAK)
            for i in range(3):
                f.rod(((i-1)*.128,.075,-.46),((i-1)*.128,.075,.26),.063,shade('b93832',1-.094*i),n=12)
        elif k=='ticks':
            f.b(0,.012,0,.089,.024,.399,OAK)
            for i in range(15):f.b(0,.026,.16-i*.023,.064 if i%5==0 else .04,.005,.004,INK)
        elif k=='post':
            f.b(0,.037,0,.534,.074,.434,OAK)
            for i in range(5):
                for j in range(3):
                    f.b((i-2)*.102,.074,(j-1)*.138,.091,.006,.121,INK)
                    if (i+j)%3:f.b((i-2)*.102,.08,(j-1)*.138-.021,.076,.01,.071,CREAM)
        else:
            f.b(0,.012,0,.62,.024,.43,OAK)
            f.b(0,.029,0,.578,.011,.394,CREAM)
            if k=='bridge':
                for i in range(3):
                    for j in range(3):
                        p=f.sub((i-1)*.184,.038,(j-1)*.121)
                        p.b(0,0,0,.165,.004,.104,CLOTH[j+2])
                        p.b(0,.004,-.004,.124,.004,.008,CREAM)
                        for s in [-1,1]:p.b(s*.041,.004,-.017,.01,.005,.051,CREAM)
            else:
                for i in range(9):
                    for j in range(3):
                        x=(i-4)*.061
                        if k=='map':
                            f.b(x,.04,j*.073-.08+.058*sin(i),.012,.012,.041,CLOTH[(i+3*j)%8])
                        else:f.b(x,.04,j*.094-.087,.037,.006,.041 if k=='fog' else .008,TEAL if (i+j)%3 else OAK)
    else:return False
    return True



def draw(key):
    k=key[2:]
    f=Frame(key=key)
    if shelves(f,k):return
    if k in ('chicken','hats','sockbasket','bucket','lantern','stepfruit','shavings','toys','weather','leaf','bento','redstool','stool'):
        if k=='hats':
            for i in range(5):
                r=.193-i*.008 if i<4 else .124
                f.rod((0,0,.039*i),(0,0,.039*i+.122),r,WHEAT,.013,n=16)
                ring(f,0,0,.039*i,r,shade(OAK,.91+.04*i))
        elif k=='stool':
            for i in range(3):
                a=tau*i/3
                f.rod((.148*cos(a),.148*sin(a),0),(.117*cos(a),.117*sin(a),.276),.021,OAK)
            f.rod((0,0,.271),(0,0,.304),.172,WHEAT,n=14)
            for s in (-1,1):f.rod((s*.11,.104,.286),(s*.11,.113,.562),.019,OAK)
            f.b(0,.115,.512,.24,.032,.08,OAK)
        elif k=='redstool':
            f.rod((0,0,0),(0,0,.263),.144,OAK,.167,n=16)
            for j in (.041,.213):ring(f,0,0,j,.146+j*.084,INK,wire=.009)
            f.rod((0,0,.264),(0,0,.277),.163,'b6724a',n=16)
        elif k=='bucket':
            vessel(f,0,0,TEAL,.164)
            f.rod((0,0,.152),(0,0,.155),.152,'9caeb0')
            from trace_seat import small
            small(f.sub(0,0,.153),'feather')
        elif k in ('toys','weather','leaf','shavings','bento'):
            for i in range(5 if k=='bento' else 2 if k=='weather' else 1):
                p=f.sub(0,0,i*(.196 if k=='weather' else .111),.063*sin(i*5))
                if k=='bento':
                    p.b(0,0,.056,.27,.204,.11,CLOTH[i])
                    p.b(0,0,.056,.029,.209,.114,WHEAT)
                else:
                    p.b(0,0,.093,.362,.242,.184,STEEL if k=='shavings' else OAK)
                    for s in (-1,1):p.b(0,s*.122,.168,.37,.014,.038,WHEAT)
            if k=='weather':
                f.b(0,0,.404,.41,.279,.063,TEAL)
                for s in (-1,1):f.b(s*.2,0,.346,.021,.279,.14,TEAL)
            if k=='toys':
                for j in range(5):f.b(.054*(j-2),.056*sin(j),.198,.064,.066,.079,CLOTH[j],rot=j)
            if k=='leaf':
                f.ball(0,-.126,.089,.025,GREEN,.13,1.9)
                f.b(0,-.129,.073,.003,.006,.081,WHEAT)
            if k=='shavings':
                for j in range(28):f.b(.144*sin(j*7),.092*cos(j),.19,.067,.013,.017,shade(WHEAT,.86+.16*cos(j)),rot=j)
        else:
            if k=='lantern':
                f.rod((0,0,0),(0,0,.17),.118,RED,.133,n=12)
                for i in range(11):f.rod((.118*cos(i*.524),.118*sin(i*.524),0),(.133*cos(i*.524),.133*sin(i*.524),.192),.007,GOLD)
                ring(f,0,0,.172,.13,GOLD,wire=.009)
                for i in range(8):
                    x=.085*cos(i*2.42)
                    y=.085*sin(i*2.42)
                    z=.18+.04*(i//5)
                    f.ball(x,y,z,.044,'daab68',rz=1.14)
                    f.rod((x,y,z+.029),(x,y,z+.072),.009,GREEN,.002)
            else:
                basket(f,.159)
                if k=='stepfruit':
                    for i in range(6):f.ball(.094*cos(i*tau/6),.094*sin(i*tau/6),.15,.046,'dd9c4e')
                if k=='sockbasket':
                    for i in range(6):f.ball(.085*cos(i*1.05),.088*sin(i*1.05),.142,.044,CLOTH[i],1.18,1.42)
                if k=='chicken':
                    for i in range(7):f.b(.09*sin(i),.091*cos(i),.15,.126,.018,.014,WHEAT,rot=i)
    elif k in ('pillow','four','mats','indent','change'):
        if k=='mats':
            for j in range(11):
                f.b(0,.023*(j-5),.008,.51,.021,.016,shade(WHEAT,.81+.12*sin(j)))
            for j in range(8):f.b(.061*(j-3.5),.029,.017,.007,.4,.004,OAK)
        elif k=='indent':f.ball(0,0,.002,.132,OAK,.75,.013)
        elif k=='change':
            f.b(0,0,.115,.414,.263,.041,WHEAT)
            for s in (-1,1):f.b(s*.168,0,.049,.042,.216,.098,OAK)
        else:
            for j in range(4 if k=='four' else 1):
                p=f.sub(.361*((j%2)-.5) if j or k=='four' else 0,.352*((j//2)-.5) if k=='four' else 0,0,.062*sin(2*j))
                p.b(0,0,.027,.303,.268,.052,CLOTH[j])
                p.b(0,0,.029,.308,.274,.007,CREAM)
                p.ball(0,0,.039,.152,CLOTH[j],.879,.273,n=10)
                p.ball(0,0,.077,.017,WHEAT,rz=.34)
    elif k in ('shoes','soaked','speckle'):
        for j in range(6 if k=='shoes' else 2):
            x=(j-2.5 if k=='shoes' else j-.5)*.101
            if k=='soaked':
                f.rod((x,0,0),(x,0,.218),.016,OAK)
                f.rod((x,0,.092),(x,0,.24),.037,TEAL)
                f.ball(x,.026,.25,.044,TEAL,1.73,.66)
                f.ball(x,0,.075,.006,'9faab2')
            else:
                f.ball(x,0,.031,.046,OAK,1.81,.68)
                f.ball(x,0,.057,.041,TEAL,1.83,.76)
                for i in range(4):
                    f.b(x,.021*i-.036,.085,.056,.007,.009,CLOTH[j//2],rot=.39*(-1)**i)
                    if k=='speckle':f.ball(x-.04,.032*i-.044,.049,.008,CREAM)

    elif k in ('hooks','legs','books','mits','fire','peels','repairs','yarn','socks','tools','bells','cap','string','towels','cuttings'):
        rail=k in ('hooks','legs','mits','socks','tools','bells','cap','string','towels')
        f.b(0,.022,.014,.616,.043,.053,OAK)
        if not rail:
            f.b(0,.101,.001,.604,.191,.023,OAK)
            for i in (-1,1):f.rod((i*.238,.012,-.113),(i*.238,.134,-.009),.013,OAK)
        if k=='cuttings':
            vessel(f.sub(0,.097,.011),0,0,TEAL,.068)
            for i in (-1,1,0):
                x=i*.091
                f.rod((0,.098,.033),(x,.094,.276),.005,OAK)
                f.ball(x,.094,.276,.024,GREEN,.61,1.51)
        if k=='bells':
            from trace_wall import bell
            f.rod((0,.021,0),(0,.113,0),.01,OAK)
            bell(f,0,.108,-.086,.072)
            f.rod((0,.108,-.132),(0,.108,-.469),.003,WHEAT)
        if k in ('legs','mits','socks','hooks','towels'):
            n=dict(legs=6,mits=4,socks=6,hooks=5,towels=3)[k]
            for j in range(n):
                w=.555/n
                c=CREAM if k=='towels' else CLOTH[(j//2)%8]
                x=(j-(n-1)/2)*w
                f.rod((x,.02,.008),(x,.071,.011),.006,GOLD)
                if k=='hooks':
                    f.rod((x,.056,-.313),(x,.056,.009),.006,STEEL)
                    ring(f,x,.059,-.316,.018,STEEL,True)
                elif k=='mits':
                    f.b(x,.066,-.048,.083,.02,.118,c)
                    for i in range(4):f.ball(x+.019*(i-1.5),.067,-.113,.011,c,1.,3.12-.153*i)
                    f.ball(x-.046,.064,-.079,.016,c,1.,1.81)
                else:
                    depth=.381 if k=='towels' else .244
                    f.b(x,.067,-depth*.5,.82*w,.019,depth,c)
                    f.b(x,.079,-depth+.037,.82*w,.006,.012,TEAL if c==CREAM else WHEAT)
                    if k=='socks':f.ball(x+.016,.067,-depth,.048,c,.46,.56)
        if k=='cap':
            f.rod((0,.014,.015),(0,.147,.015),.01,INK)
            f.ball(0,.123,.026,.096,TEAL,.93,.68)
            f.ball(0,.193,-.012,.091,INK,.73,.16)
            f.ball(0,.212,.027,.02,GOLD,.28,1.)
        if k=='string':
            f.rod((0,.018,.009),(0,.086,.014),.009,GOLD)
            for j in range(4):ring(f,0,.056+j*.007,-.088,.095+.002*j,OAK,True,.002)
        if k=='books':
            for j in range(9):
                ht=.143+.032*sin(2*j)
                f.b(.053*(j-4),.123,.012+ht*.5,.051,.116,ht,CLOTH[j%8])
                f.b(.053*(j-4),.182,.024+ht*.61,.05,.003,.007,WHEAT)
        if k=='fire':
            for j in range(8):f.b(.092*cos(j),.11,.015+j*.009,.185,.122,.009,shade(CREAM,1-.019*j),rot=.082*j)
        if k=='peels':
            for j in range(7):
                p=f.sub(.079*(j-3),.106,.014,j*.214)
                for i in range(5):p.rod((.023*cos(i),.023*sin(i),.003+i*.006),(.023*cos(i+1),.023*sin(i+1),.009+i*.006),.009,'ce7b2b')
        if k=='yarn':
            for j,c in enumerate(('da9289','f9ce92','f6e5cf','b9d7de','7aa9bd','737998','474e74')):
                x=(j-3)*.081
                f.ball(x,.109,.054,.041,c)
                for m in range(4):ring(f,x,.109,.044+.007*m,.041,shade(c,.83),wire=.002)
        if k=='repairs':
            for j in range(3):
                p=f.sub((j-1)*.153,.125,.013)
                if j==1:
                    vessel(p,0,0,TEAL,.072)
                    ring(p,.057,0,.041,.025,GOLD,True)
                elif j==2:
                    p.b(0,0,.061,.139,.074,.122,OAK)
                    p.rod((0,0,.066),(0,.04,.066),.051,CREAM,n=14)
                    p.b(0,.044,.074,.006,.004,.049,INK)
                else:
                    p.b(0,0,.036,.129,.091,.072,'9c4439')
                    for u in (-1,1):
                        for v in (-1,1):p.ball(u*.044,v*.043,.021,.021,INK,.43,1)
    elif k in ('flower','flowers','mint','petals','flower2','feather'):
        if k=='feather':
            f.b(0,0,.033,.223,.147,.066,OAK)
            f.b(0,0,.067,.197,.125,.004,INK)
            for i in range(10):
                p=f.sub((i%5-2)*.038,(-1)**i*.031,.058+.024*sin(i),i*.72)
                plumes(p,CLOTH[i%8])
                p.b(0,0,.039,.025,.009,.026,CREAM)
        elif k=='petals':
            for j in range(61):
                r=.13*((j/61)**.5)
                f.ball(r*cos(2.4*j),r*sin(2.4*j),.004+.059*(1-r/.13),.018,CLOTH[j%3*2],1.32,.31)
        else:
            radius=.069 if k=='flower2' else .112
            vessel(f,0,0,TEAL if k!='mint' else 'a0583d',radius)
            if k=='mint':
                for i in range(4):
                    f.rod((.007*(-1)**i,-.11+i*.007,.102-.019*i),(.007*(-1)**(i+1),-.104+i*.007,.083-.019*i),.002,INK)
            if k=='flower2':
                ring(f,0,0,.077,.071,WHEAT)
                ring(f,.07,0,.048,.029,WHEAT,True,.003,1.55)
            for j in range(7):
                x,y=radius*.83*cos(j*2.4),radius*.83*sin(j*2.4)
                z=radius*(2.45+.38*sin(j))
                f.rod((0,0,.061),(x,y,z),.003,GREEN)
                f.ball(x*.81,y*.84,z*.84,.022,shade(GREEN,.93+.12*sin(j)),.72,1.4)
                if k!='mint':
                    for i in range(5):f.ball(x+.018*cos(i*tau/5),y+.018*sin(i*tau/5),z,.013,CREAM if j%2 else 'd88364')
                    f.ball(x,y,z+.006,.011,GOLD)
    elif k in ('scale','scale2','scale3','scale4'):
        f.b(0,0,.011,.204,.09,.022,OAK)
        f.rod((0,0,.009),(0,0,.224),.008,GOLD)
        f.rod((-.133,0,.204),(.133,0,.204),.005,INK)
        for s in (-1,1):
            x=.113*s
            for i in range(3):
                f.rod((x,0,.202),(x+.058*cos(i*2.094),.058*sin(i*2.094),.072),.002,OAK)
            f.rod((x,0,.052),(x,0,.072),.034,GOLD,.064,n=16)
            ring(f,x,0,.072,.064,WHEAT,wire=.003)
        if k=='scale':
            f.ball(0,-.011,.113,.034,RED,.12,1.01)
            f.ball(.012,-.011,.149,.012,GREEN,.23,.56)
        if k=='scale3':
            f.ball(.117,0,.094,.022,STEEL,1.2,.93)
            ring(f,.117,0,.094,.024,WHEAT,True)
        if k=='scale4':
            f.ball(-.113,0,.101,.021,OAK,1,1.4)
            for j in range(12):f.ball(-.113+.016*cos(2.4*j),.016*sin(2.4*j),.081+j*.003,.008,WHEAT)
    elif k in ('broom','horse','cable','knife','stamp','cookies','nails','matches','wax'):
        if k=='broom':
            f.b(0,0,.006,.159,.021,.012,OAK)
            for j in range(13):
                if j not in (3,8):f.b(.012*(j-6),.023,.006,.007,.059,.01,WHEAT)
        if k=='horse':
            f.ball(0,0,.082,.071,OAK,.44,.55)
            for s in (-1,1):
                for y in [-.022,.022]:f.rod((s*.047,y,.067),(s*.053,y,0),.009,OAK)
                f.rod((.048,s*.014,.156),(.045,s*.019,.182-.006*s),.007,OAK,.003)
                f.ball(.066,s*.022,.147,.004,INK)
            f.rod((.043,0,.092),(.057,0,.146),.02,OAK)
            f.ball(.07,0,.141,.036,OAK,.62,.62)
            f.rod((-.047,0,.087),(-.095,0,.036),.013,INK,.004)
            f.b(0,0,.116,.068,.059,.013,RED)
        if k=='cable':
            f.rod((-.093,0,.014),(.051,0,.014),.014,INK)
            for j in range(6):f.rod((.049,0,.014),(.117,.055*sin(j),.056+.041*cos(j)),.005,CLOTH[j])
        if k=='knife':
            for i in range(3):
                p=f.sub((i-1)*.056,0,.007)
                p.b(0,0,0,.018,.146,.014,OAK)
                p.b(0,.072,0,.041,.021,.015,STEEL)
                p.rod((0,-.06,.002),(0,-.087,.002),.012,WHEAT)
        if k=='stamp':
            f.b(0,0,.009,.087,.071,.018,OAK)
            f.rod((0,0,.017),(0,0,.079),.021,RED)
            ring(f,.075,0,.002,.022,RED,wire=.002)
        if k=='cookies':
            vessel(f,0,0,CREAM,.112)
            for i in range(3):
                p=f.sub(.05*cos(i*2.094),.05*sin(i*2.094),.108,i*.3)
                p.ball(0,0,0,.03,WHEAT,1.,.3)
                for s in (-1,1):
                    p.ball(.027*s,.011,0,.012,OAK,1.71,.52)
                    p.ball(.011*s,0,.008,.003,INK)
        if k=='nails':
            f.b(0,0,.013,.178,.114,.026,CREAM)
            for i in (-1,1):
                f.rod((.044*i,0,.026),(.044*i,0,.061),.017,STEEL)
                f.ball(.044*i,0,.059,.026,INK,1,.51)
        if k=='matches':
            for j in range(6):
                p=f.sub(.004*sin(j),0,.016*j,.067*sin(j))
                p.b(0,0,.008,.075,.044,.016,CLOTH[j])
                p.b(0,-.023,.008,.059,.002,.01,INK)
        if k=='wax':
            for j in range(7):
                p=f.sub(.057*cos(j*2.4),.056*sin(j*2.4))
                z=.033+.015*cos(j)
                p.rod((0,0,0),(0,0,z),.019,CREAM,n=9)
                p.rod((0,0,z),(.002,0,z+.009),.002,INK)
    elif k in ('ledger','tag','stars','cloth','shawl','tray'):
        if k in ('ledger','stars'):
            for s in (-1,1):
                f.b(s*.068,0,.008,.136,.176,.016,OAK)
                f.b(s*.065,0,.017,.129,.168,.009,CREAM if k=='ledger' else '465871')
                if k=='ledger':
                    for j in range(6):f.b(s*.126,j*.024-.06,.022,.006,.014,.002,WHEAT)
                else:
                    for j in range(7):f.ball(s*(.068+.042*sin(2*j)),.059*cos(j),.023,.003,WHEAT)
            if k=='stars':ring(f,.066,.033,.023,.032,OAK,wire=.002)
        if k=='tag':
            f.b(0,0,.044,.155,.124,.088,TEAL)
            f.b(0,0,.046,.015,.126,.092,WHEAT)
            f.b(.028,.022,.094,.065,.052,.004,CREAM,rot=.13)
            for s in (-1,1):f.ball(.028+s*.012,.022,.097,.003,INK)
            f.ball(.028,.012,.097,.007,RED,.41,.32)
        if k in ('cloth','shawl'):
            f.b(0,0,.01,.202,.132,.02,TEAL)
            for j in range(8):
                f.b(.024*(j-3.5),0,.021,.012,.132,.002,RED if j==3 else WHEAT)
            if k=='shawl':
                for j in [-1,1]:f.rod((-.132,.029*j,.024),(.143,.029*j,.052),.004,OAK)
        if k=='tray':
            f.rod((0,0,0),(0,0,.024),.097,WHEAT,.113,n=16)
            for j in range(7):f.ball(.076*cos(j*tau/7),.076*sin(j*tau/7),.026,.014,CLOTH[j],1,.17)
    elif k in ('pot','till','shaker','bun','jar','clothjar','seeds','coins','kettle'):
        if k=='till':
            vessel(f,-.072,0,GOLD,.078)
            for j in range(6):f.ball(-.072+.043*sin(j),.041*cos(j),.074,.014,WHEAT,1,.23)
            f.b(.096,0,.018,.155,.152,.036,TEAL)
            f.ball(.096,0,.036,.078,TEAL,.97,.41)
        elif k=='shaker':
            f.rod((0,0,0),(0,0,.111),.036,TEAL,n=10)
            f.ball(0,0,.113,.041,GOLD,rz=.39)
            for i in [-1,1]:f.ball(i*.014,-.052,.009,.009,WHEAT,1.96,1)
        elif k=='bun':
            f.ball(0,0,.051,.058,CREAM,rz=.87,n=14)
            for i in range(18):
                a=i*tau/18
                f.rod((.016*cos(a),.016*sin(a),.098),(.044*cos(a+.14),.044*sin(a+.14),.078),.004,WHEAT,.001)
        elif k=='seeds':
            for i in range(14):f.ball(.048*sin(i*2.4),.052*cos(i),.006+.001*i,.007,OAK,1.76,.82)
        else:
            n=5 if k=='coins' else 3 if k=='clothjar' else 1
            for i in range(n):
                p=f.sub(.092*(i-(n-1)/2),0)
                r=.041 if n>1 else .086
                vessel(p,0,0,CLOTH[(i+1)%8],r)
                z=r*.94
                if k=='kettle':
                    ring(p,-.073,0,.051,.042,GOLD,True)
                    p.rod((.057,0,.032),(.124,0,.109),.024,GOLD,.011)
                    p.ball(0,0,.081,.079,GOLD,rz=.21)
                if k=='pot':p.ball(.052,0,z,.014,OAK,.91,.36)
                if k=='coins':
                    p.rod((0,0,z),(0,0,z+.011),r,WHEAT)
                    p.b(0,0,z+.012,.031,.007,.002,INK)
                if k=='clothjar':
                    p.b(0,0,z,.086,.086,.005,CLOTH[i])
                    ring(p,0,0,z,.039,CREAM)
                if k=='jar':
                    for j in range(7):p.b(.061*sin(j),.057*cos(j),z+.008,.021,.008,.05,CLOTH[j],rot=j)
    else:raise KeyError(key)
