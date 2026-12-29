"""Still-life fragments of authored routines. No characters or sound are inferred."""
from math import sin,cos,pi,tau
from functools import lru_cache
import shapely as sh
from mesh import Frame,shade
from trace_models import INK, GOLD, CLOTH, vessel,ring
from trace_joinery import levels,roundbox,chair,WOOD,CREAM,LAC,free
from trace_wall import bell
import trace_lived as tl
import trace_seat as seat


# The last field names the actual geometry, so the non-visual remainder
# stays explicit in the generated report rather than disappearing into a tally.
RULES="""
fixture socks 椅脚穿着毛线袜子 米白毛线脚套椅
glass palms 玻璃上有一排小手印 窗上小手印
night radio 床边的收音机 床头的短波机
cloth pigeon 一格画着一只鸟 信格木盒和白鸟
cloth azure 背景布上画的天空 有补丁的景布
cloth sunday 衬衫一件干净 新洗的白衬衫
food letters 四个小信封 四封蜡印信
food album 那本相册放在正中间 翻开的相册
cloth schedule 大堂的窗边贴着一张手画的时刻表 车次时刻和咖啡涟漪
cloth grain 二楼墙上还留着麦子 二层墙角麦子印
fixture mannequin 人台穿着自己的旧外套 十四只口袋的人台
cloth library 有一本书总是放错格 插错格的蓝本书
high broken 柜子最上面藏着做坏的 碗柜顶的破点心
food slice 切坏的那片自己吃 切歪的糕和刀
food envelope 最后一块一定不卖 给送信人留的糕
food coffee 早上第一杯一定倒掉 空杯和满杯
food twist 最难看的那一颗 一颗弯掉的糖
food basket 蒸笼一打开 半开的蒸笼
instrument paws 琴盖上放着猫爪印 有猫爪印的琴布
food tilted 歪掉的那只摆在最前面 一只歪口陶罐
cloth stain 袖口的绿 左袖的茶渍
cloth scorch 左手袖口都有 袖口烫痕
food crisp 铁板边上那一块 铁板边的焦脆饼
food kettle 水烧开的声音 提梁水壶
night phone 半夜电话响 床旁电话
night smallhammer 床头也放着一把小锤子 床头锤子
eave chime 屋顶的风铃 檐下风铃
eave bell 起床的铃系在窗外 窗楣小铃
kitchen serve 靠厨房的座位 厨房旁客椅
cloth feather 孩子的衣服口袋里 口袋露出的羽毛
cloth chalk 口袋里的粉笔洗 粉笔灰渍
cloth skirt 那条缝了一半的长裙 未缝好的长裙
"""
RULES=[(t,s,'J/'+k,desc) for s,k,t,desc in map(str.split,RULES.strip().splitlines())]


@lru_cache(None)
def top(api,model,key):
    lo,hi,*_=seat.mesh_data(api,model)
    p,q=tl.bounds(key)
    w=.5*(q[0]-p[0])+.003
    d=.5*(q[1]-p[1])+.003
    if hi[0]-lo[0]<w*2 or hi[2]-lo[2]<d*2:return
    for u in [.5,.24,.76,.06,.94,.01,.99,.03,.97]:
        for v in [.67,.33,.85,.15,.5,.07,.93]:
            x=lo[0]+w+(hi[0]-lo[0]-2*w)*u
            y=lo[2]+d+(hi[2]-lo[2]-2*d)*v
            spot=seat.flat(api,model,x,y,w,d)
            if spot and spot[2]>hi[1]-.066:
                return x-(q[0]+p[0])*.5,y+(q[1]+p[1])*.5,spot[2]


def fixed(h,site,key,rows,api):
    supports={'high':'碗柜','instrument':'长琴','night':'床头','food':'货桌 柜台 台面 桌子 餐桌 饭桌 工作台 厨房桌 火炉'}
    for q,model,x,z,neg,a,_,room,fl in seat.items(h,api):
        if not any(t in q.get('东西','') for t in supports[site].split()):continue
        if site in ('food','night'):
            choices=tl._clear_areas(api,model,key)
        else:
            spot=top(api,model,key)
            choices=[(*spot,0)] if spot else []
        for dx,dy,height,turn in choices:
            if site=='high' and height<1.07:continue
            if site=='food' and height<.59:continue
            if height+tl.bounds(key)[1][2]>fl.get('净高',2.56)-.1:continue
            u=x+dx*cos(a)+dy*sin(a)
            v=-neg+dx*sin(a)-dy*cos(a)
            if tl._fit_frame(key,u,v,z+height+.0017,a+turn,rows):
                return tl._row(key,u,v,z+height+.0017,a+turn)


def eave(h,key,rows):
    roof=h.get('外观',{}).get('屋顶')
    for plan in list(levels(h))[::-1]:
        for x,y,a,op in tl._openings(plan,True):
            if op.get('块') or op.get('宽',0)<.74 or '厕' in op.get('间',''):continue
            delta=op.get('墙厚',h.get('外墙厚',.4))
            px=x+delta*sin(a)
            py=y-delta*cos(a)
            if key=='J/chime':
                if not isinstance(roof,dict) or roof.get('脊')!='跟街平行' or op.get('面') not in ('N','S'):continue
                if not isinstance(roof.get('檐口'),(int,float)):continue
                z=roof['檐口']-.234
                if z<plan['里面'][0].get('底',0)+1.54:continue
            else:
                z=plan['里面'][0].get('底',0)+op.get('底',1.)+op.get('高',.98)
            if tl._fit_frame(key,px,py,z,a,rows):return tl._row(key,px,py,z,a)


def reserve(h,key,rows):
    # A seat clear of the jamb, on the dining side of the kitchen doorway.
    for p in levels(h):
        kitchens=[tl._polygon(r) for r in tl._rooms(p) if '厨房' in r.get('名','')]
        if not kitchens:continue
        for r,poly,x,y,a,length in tl._walls(p,.28):
            if not any(t in r.get('名','') for t in ('店','餐','堂','厅','厨房和饭桌')):continue
            if length<.75:continue
            for t in (.5,.16,.84,.33,.67):
                u=x+cos(a)*t*length-sin(a)*.29
                v=y+sin(a)*t*length+cos(a)*.29
                if min(k.distance(sh.Point(u,v)) for k in kitchens)>1.52:continue
                result=free(p,r,key,u,v,a,rows)
                if result:return result


def supplement(h,rows,notes,counters,api):
    for line in notes:
        if line[3] not in ('待处理','待定位'):continue
        rule=next(((s,k) for t,s,k,_ in RULES if t in line[2]),None)
        if not rule:continue
        site,key=rule
        if site=='fixture':
            from trace_joinery import along_wall
            item=along_wall(h,site,key,rows)
        elif key=='J/grain':
            upper=list(levels(h))[1:2]
            item=tl._wall_site(upper[0],'w',key,rows) if upper else None
            if item:
                if not tl._fit_frame(key,item[1],-item[3],item[2],item[4],rows):item=None
        elif key=='J/schedule':
            item=tl._open_slot(h,'g',key,rows)
            if item:
                item[2]+=.66
                if not tl._fit_frame(key,item[1],-item[3],item[2],item[4],rows):item=None
        elif site=='glass':
            item=None
            for x,y,a,op in tl._openings(h,True):
                bottom=op.get('底',.9)
                if bottom>.97 or bottom+op.get('高',1.1)<1.13 or op.get('宽',.9)<.75:continue
                d=-.82*op.get('墙厚',.3)
                if tl._fit_frame(key,x-sin(a)*d,y+cos(a)*d,1.04,a,rows):
                    item=tl._row(key,x-sin(a)*d,y+cos(a)*d,1.04,a)
                    break
        elif site=='cloth':item=tl._wall_site(h,'w',key,rows)
        elif site=='eave':item=eave(h,key,rows)
        elif site=='kitchen':item=reserve(h,key,rows)
        else:
            item=fixed(h,site,key,rows,api)
            if not item and site=='food' and key not in ('J/tilted','J/crisp'):
                item=tl._surface(h,key,rows,api)
        if item:
            counters[key]+=1
            rows.append(item)
            line[3]='已放置局部细节'


def tray(f,c):
    f.rod((0,0,0),(0,0,.009),.078,c,.086,n=18)
    ring(f,0,0,.009,.085,shade(c,.79))


def draw(key):
    k=key[2:]
    f=Frame(key=key)
    if k=='socks':
        chair(f,'open')
        for sx in (-1,1):
            for sy in (-1,1):
                f.rod((sx*.174,sy*.16,-.002),(sx*.169,sy*.157,.063),.021,CREAM,.022,n=10)
                for i in range(4):
                    ring(f,.169*sx,.157*sy,.041+i*.006,.021,LAC if i==1 else 'e2b88b',wire=.003)
    elif k=='palms':
        for i in range(4):
            x=(i-1.5)*.118
            z=.036*sin(i*5)
            f.ball(x,0,z,.025,'dce6d4',.082,.921)
            for j in range(5):
                f.ball(x+.014*(j-2),0,z+.042-.007*(j-2)**2,.006,'dce6d4',.29,1.87)
    elif k=='radio':
        roundbox(f,0,0,.064,.211,.083,.128,.017,'a56d45')
        for j in range(5):f.b(-.052,.044,.041+.012*j,.074,.006,.007,LAC)
        for j in range(2):f.rod((.029+j*.041,.04,.045),(.029+j*.041,.051,.045),.013,CREAM)
        f.b(.045,.044,.086,.081,.004,.021,INK)
        f.b(.038,.048,.086,.005,.003,.019,'d5965e')
        f.rod((-.061,0,.122),(-.027,0,.226),.003,GOLD)
    elif k=='letters':
        for j in range(4):
            q=f.sub(.07*(j%2-.5),.048*(j//2-.5),.001*j,.052*sin(j))
            q.b(0,0,.002,.061,.042,.004,CREAM)
            q.tri((-.03,.02,.0043),(.03,.02,.0043),(0,-.01,.005),'dbc48e')
            q.ball(0,-.007,.006,.006,'a24238',1,.38)
    elif k=='album':
        f.b(0,0,.011,.255,.139,.022,'694029')
        for s in [-1,1]:
            f.b(.063*s,0,.022,.116,.128,.01,CREAM)
            f.b(.063*s,.008,.028,.084,.083,.002,'daaa72')
            f.b(.063*s,.023,.029,.076,.043,.002,'85abbe')
            f.ball(.043*s,.032,.031,.008,'fff2bc',1,.26)
            f.tri((.09*s,-.014,.031),(.034*s,-.014,.031),(.058*s,.026,.031),'607c64')
    elif k=='mannequin':
        f.rod((0,0,0),(0,0,.065),.172,LAC,.131,n=16)
        f.rod((0,0,.055),(0,0,1.54),.031,WOOD)
        f.ball(0,0,1.555,.05,GOLD)
        f.rod((0,0,.56),(0,0,1.409),.207,'476267',.161,n=16)
        for s in [-1,1]:
            f.rod((.09*s,0,1.36),(.26*s,0,.81),.096,'476267',.056,n=10)
            f.rod((.26*s,0,.82),(.27*s,0,.775),.058,LAC)
            for j in range(7):
                f.b(.076*s,.186-.005*j,.643+j*.105,.115,.04,.083,'6a827e')
                f.ball(.076*s,.21-.005*j,.655+j*.105,.01,GOLD)
    elif k in ('library','pigeon'):
        f.b(0,.01,0,.674,.02,.373,LAC)
        for j in range(3):
            f.b(0,.086,(j-1)*.171,.68,.172,.017,WOOD)
        for j in range(4):
            f.b((j-1.5)*.217,.089,0,.013,.164,.34,WOOD)
        if k=='library':
            for i in range(2):
                for j in range(3):
                    for b in range(6):
                        f.b(.216*(j-1)+.031*(b-2.5),.1,.17*i-.095,.029,.112,.13,'5c93b8' if (i,j,b)==(1,1,0) else ('9a674b' if i else '71855a'))
        else:
            for j in range(6):
                x=(j%3-1)*.217
                z=(j//3-.5)*.171
                f.b(x,.157,z,.193,.02,.138,'bb8450')
                f.b(x,.17,z+.04,.071,.006,.009,INK)
            f.ball(0,.169,.074,.034,CREAM,.4,.63)
            f.ball(.026,.17,.093,.015,CREAM,.6,1.)
            f.ball(.031,.181,.097,.004,INK)
            f.tri((-.019,.177,.076),(-.034,.179,.06),(-.061,.18,.091),CREAM)
    elif k=='grain':
        for j in range(56):
            f.b(.019*(j-27.5),.003,.007*sin(j*.67),.019,.006,.024+.01*sin(j),shade('ad805a',1+.13*cos(j*5)))
    elif k in ('azure','schedule'):
        big=k=='azure'
        f.b(0,.029,0,.94 if big else .34,.017,.65 if big else .27,'6ea6c5' if big else CREAM)
        if big:
            for i in range(3):
                for j in range(4):f.ball((i-1)*.29+.043*(j-2),.04,.107*cos(i*7.92),.072,CREAM,.125,.57+.34*sin(j))
            f.b(.297,.04,-.163,.206,.014,.2,'88bcc5')
            for s in [-1,1]:
                for i in range(8):f.b(.297+s*.09,.049,-.25+.024*i,.007,.004,.014,CREAM)
        else:
            for j in range(5):
                for i in range(3):
                    x=(i-1)*.087
                    z=(j-2)*.041
                    ring(f,x,.041,z,.014,LAC,True,.002)
                    f.rod((x,.043,z),(x+.011*sin(j+i),.043,z+.01*cos(j+i)),.0017,INK)
                    if i==2 and not j%2:ring(f,x+.032,.041,z,.01,'589292',True,.002)
        for s in [-1,1]:f.rod((.137*s,0,.1),(.137*s,.048,.1),.007,GOLD)
    elif k=='broken':
        f.rod((0,0,0),(0,0,.018),.022,'bd713d',.025,n=8)
        for j in range(7):
            f.ball(.016*cos(j*.66),.016*sin(j*.66),.019,.007,'f6cf90',1,.82)
        for i in range(5):f.ball(.018*sin(i),-.023+.004*cos(i),.003,.003,'a9633a')
    elif k in ('slice','envelope','twist'):
        tray(f,'89a8ab')
        if k=='twist':
            for j in range(12):
                a=j*.29
                f.ball(.037*cos(a),.031*sin(a),.027+.01*sin(a),.014,CLOTH[(j%2)*2])
            f.rod((.036,.007,.025),(.009,-.065,.017),.004,CREAM)
        elif k=='envelope':
            f.rod((0,0,.01),(0,0,.047),.042,'c57e44',.055,n=11)
            f.ball(0,0,.047,.052,CREAM,1,.245,n=12)
            f.ball(.013,.009,.066,.014,'ba4138')
            f.ball(-.014,.006,.064,.013,'b24838')
        else:
            for j in range(1):
                q=f.sub(0,.007*sin(j),.01,-.42+.26*j)
                points=[(-.024,-.04),(.019,-.024),(.028,.038),(-.021,.043)]
                for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
                    q.q((x,y,0),(u,v,0),(u,v,.033),(x,y,.033),'d3a655')
                    q.tri((0,0,.038),(x,y,.033),(u,v,.033),'f4d58a')
                q.ball(0,.004,.041,.009,CLOTH[j])
            if k=='slice':
                f.b(.053,.004,.016,.018,.085,.005,'b5c3c2',rot=.12)
                f.rod((.048,.039,.017),(.041,.107,.021),.007,LAC)
            for i in range(7):f.ball(.057*sin(i),-.049+.009*cos(i),.012,.004,'b57632')
    elif k=='coffee':
        for s in [-1,1]:
            q=f.sub(s*.069,0)
            vessel(q,0,0,CREAM,.049)
            ring(q,s*.049,0,.023,.016,CREAM,True,.0035)
            q.rod((0,0,.046),(0,0,.047),.042,'503226' if s==1 else 'b4a180',n=15)
            ring(q,0,0,.023,.038,'81502b',wire=.002)
    elif k=='basket':
        f.rod((0,0,0),(0,0,.075),.093,'cc9852',n=16)
        for i in range(4):ring(f,0,0,.008+.021*i,.093,'b07d40')
        for i in range(6):
            f.ball(.055*cos(i*tau/6),.055*sin(i*tau/6),.078,.028,'f7ddab',1,.93)
        f.rod((.062,.02,.101),(.065,.023,.115),.098,'b37e42',n=16)
        for i in range(10):
            x=(i-4.5)*.018
            d=(.094**2-x*x)**.5
            f.b(x+.065,.023,.115,.017,d*2,.007,shade('e4b46c',.94+.07*sin(i)))
        ring(f,.061,.023,.118,.023,'9b673c',True)
    elif k=='paws':
        roundbox(f,0,0,.004,.136,.085,.008,.009,'5d766a')
        for i in [-1,1]:
            q=f.sub(.031*i,0,.009,.22*i)
            q.ball(0,0,.002,.014,CREAM,.83,.143)
            for j in range(4):q.ball(.012*(j-1.5),.021-.006*abs(j-1.5),.002,.0041,CREAM,1,.33)
    elif k=='tilted':
        f.ball(0,0,.065,.069,'c1764d',1,.947,n=12)
        f.rod((0,0,.097),(.027,.008,.166),.049,'ca8150',.021,n=12)
        ring(f,.027,.008,.166,.026,'976341')
        f.rod((.027,.008,.166),(.027,.008,.169),.022,INK,n=12)
        ring(f,0,0,.068,.069,'67a5ad')
        ring(f,0,0,.076,.068,CREAM,wire=.002)
        f.rod((0,0,0),(0,0,.016),.037,'a46038')
    elif k in ('stain','scorch','feather','chalk','skirt','sunday'):
        c={'sunday':'fff4d9','stain':'e3c183','scorch':'826051','feather':'44898a','chalk':'786257','skirt':'b65255'}[k]
        f.rod((0,0,.29),(0,.082,.29),.013,GOLD)
        for s in [-1,1]:
            f.rod((0,.051,.291),(.154*s,.051,.214),.007,'9f6a38')
            if k!='skirt':
                f.rod((.145*s,.051,.174),(.225*s,.059,-.083),.066,c,.043)
                f.rod((.225*s,.059,-.081),(.23*s,.059,-.113),.045,CREAM)
                if s==-1 and k in ('stain','scorch'):
                    for i in range(9):
                        x=-.229+.035*sin(i)
                        f.ball(x,.059+(.045**2-(x+.229)**2)**.5,-.096+.01*sin(i*4),
                               .005 if k=='scorch' else .011,INK if k=='scorch' else '5b8450',.59,.91)
        for j in range(15):
            x=(j-7)*.021
            h=.52-.028*abs(sin(j*.59))
            z=.242-.041*abs(x/.156)
            f.b(x,.049+.013*sin(j*1.5),z-h*.5,.021,.038,h,shade(c,.92+.096*sin(j*1.5)))
        if k in ('feather','chalk','skirt'):
            f.b(-.064,.088,-.082,.114,.023,.112,shade(c,.86))
            for j in range(9):f.b(-.113+.012*j,.101,-.127,.007,.003,.003,CREAM)
            if k=='feather':
                for j in range(4):f.ball(-.102+.023*j,.092,.01*sin(j),.012,CREAM,.52,4.61)
            elif k=='chalk':
                for j in range(14):f.ball(-.073+.039*sin(j),.103,-.073+.027*cos(j*2.3),.009,'efdcca',.41,.73)
    elif k=='crisp':
        roundbox(f,0,0,.007,.188,.124,.014,.016,'3e4140')
        for j in range(4):
            f.ball((j-1.5)*.044,-.025,.022,.021,'8f4c2c' if j==0 else 'ba7543',1.41,.56,n=9)
            for i in range(5):f.ball((j-1.5)*.044+.013*sin(i),-.025+.018*cos(i),.033,.003,CREAM,1,.3)
    elif k=='kettle':
        f.rod((0,0,0),(0,0,.02),.071,'9b5b34')
        f.ball(0,0,.069,.083,'c37d39',1,.826,n=12)
        f.rod((.057,0,.059),(.118,0,.119),.023,'c37d39',.014,n=10)
        f.rod((.118,0,.117),(.122,0,.121),.011,INK)
        ring(f,0,0,.11,.093,'76543c',True,.009)
        f.rod((0,0,.121),(0,0,.137),.05,'a35c33',.029)
        f.ball(0,0,.143,.014,LAC)
    elif k=='phone':
        roundbox(f,0,0,.026,.162,.12,.052,.028,'357477')
        ring(f,0,0,.054,.039,GOLD,wire=.008)
        for j in range(10):f.ball(.037*cos(j*tau/10),.037*sin(j*tau/10),.062,.007,INK,rz=.29)
        for i in [-1,1]:f.ball(.064*i,-.041,.071,.028,'234642',1,.86)
        f.rod((-.064,-.041,.084),(.064,-.041,.084),.014,'295459',n=8)
        for j in range(9):ring(f,.081,-.043+.009*j,.018,.014,INK,True,.003)
    elif k=='smallhammer':
        f.rod((-.07,0,.009),(.059,0,.014),.009,WOOD)
        f.b(.051,0,.015,.036,.077,.03,INK)
    elif k in ('bell','chime'):
        f.rod((0,.074,0),(0,-.157,0),.012,WOOD)
        f.rod((0,-.148,0),(0,-.148,-.095),.004,GOLD)
        if k=='bell':bell(f,0,-.148,-.137,.053)
        else:
            f.rod((0,-.148,-.094),(0,-.148,-.111),.091,'8b5b39',n=8)
            for j in range(6):
                x=.067*cos(j*pi/3)
                y=-.148+.067*sin(j*pi/3)
                f.rod((x,y,-.102),(x,y,-.16),.002,CREAM)
                f.rod((x,y,-.16),(x,y,-.31-.026*sin(j)),.009,GOLD)
            f.rod((0,-.148,-.11),(0,-.148,-.35),.003,CREAM)
            f.ball(0,-.148,-.359,.023,'af5343')
    elif k=='serve':chair(f,'open')
    else:raise ValueError(k)
