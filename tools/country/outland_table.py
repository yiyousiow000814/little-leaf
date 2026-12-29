"""Small objects with surveyed support geometry. All coordinates are metres."""
from math import cos,sin,pi
from outland_supports import models,place
from outland_marks import CREAM,BRASS,PAINT,BLUE,RED,WOOD,INK

TABLES=['饭桌','长餐桌','小饭桌','长饭桌和长凳','长饭桌和一排矮凳','矮桌和坐垫','圆饭桌','小圆桌','圆矮桌','桌子','咖啡桌椅','桶桌']
COUNTERS=['柜台','短柜台','茶水台','工作台','大工作台','备菜台']
DESKS=['写字桌','抄书的矮桌和书匣','图纸桌','棋桌']
RACKS=['架子','货架','矮柜','矮书架','茶罐柜','书架','木箱']


def draw(m,s,NoPlace):
    b,r=m.box,m.rod
    rnd=m.rng
    def top(w,d,h,options=TABLES):
        place(m,options,w,d,h,NoPlace)
    def ledge(w,d,z=1.08,t=.32,near=False,room=''):
        m.perimeter(w+.024,d+.01,z-.17,t+.19,near=near,room=room)
        b(0,d*.5,.15,w,d,.04,WOOD)
        for x in (-.38*w,.38*w):
            r((x,.005,.009),(x,d*.81,.136),.016,INK)
        m.frame(*m.p(0,d*.5,.171)[:2],m.angle,m.z+.171,m.place+'搁板')
    def rest(w,d,h,options):
        try:top(w,d,h,options)
        except NoPlace:ledge(w+.084,d+.065,t=h)
    def cup(x,y,size,c):
        b(x,y,.043*size,.088*size,.088*size,.086*size,c,1)
        b(x,y,.086*size,.094*size,.094*size,.008*size,CREAM,1)
        b(x,y,.09*size,.076*size,.076*size,.005*size,INK,1)
        for j in range(6):
            r((x+(.04+.026*sin(pi*j/6))*size,y,(.044+.027*cos(pi*j/6))*size),
              (x+(.04+.026*sin(pi*(j+1)/6))*size,y,(.044+.027*cos(pi*(j+1)/6))*size),.006,c)
    def bowl(x,y,d,c=CREAM):
        for j in range(5):
            v=d*(.52+.12*j)
            b(x,y,d*(.031+j*.056),v,v,.064*d,c if j!=3 else BLUE,1)
        b(x,y,.29*d,d*.898,d*.898,d*.022,'d2bca5',1)
    def leaf(x,y,z,c,a=0.):
        b(x,y,z,.073,.035,.006,c,3,a)
        r((x-.049*cos(a),y-.049*sin(a),z+.002),(x+.021*cos(a),y+.021*sin(a),z+.003),.0016,INK)
    if '一副碗筷' in s or '勺子上永远有一点糖' in s or '汤碗特别厚' in s or '没有一只碗放得平' in s:
        if '糖' in s:
            top(.18,.081,.053)
            r((-.07,0,.006),(.043,0,.019),.007,'ab8060')
            b(.052,0,.016,.053,.042,.016,WOOD,3)
            for i in range(7):b(.046+.012*cos(i),.011*sin(i),.025,.009,.01,.007,CREAM,3)
            return '木勺上的晶糖'
        if '放得平' in s:return ''
        thick='特别厚' in s
        top(.214,.196,.1,TABLES+COUNTERS)
        bowl(-.016,0,.165 if thick else .135)
        if thick:
            m.ring(-.016,0,.049,.079,CREAM)
            return '加厚碗沿的汤碗'
        for x in (.074,.09):
            r((x,-.092,.005),(x+.006,.092,.005),.0045,WOOD)
            r((x,-.092,.005),(x,-.064,.005),.005,RED)
        return '额外一副碗筷'
    if '计算用的豆子' in s or '钱罐里' in s:
        bean='豆子' in s
        rest(.182,.184,.188,(DESKS+TABLES) if bean else ['蔬果台','菜箱斜架'])
        for z,w,h,c in ((.072,.158,.144,'9bb6ab'),(.09,.16,.05,CREAM),(.138,.176,.019,'bc7751'),(.149,.15,.007,INK)):
            b(0,0,z,w,w,h,c,1)
        for i in range(22):
            x,y=.055*cos(i*2.4)*(i/22)**.5,.055*sin(i*2.4)*(i/22)**.5
            if bean:b(x,y,.155,.023,.014,.017,['ac6046','b9a069','796738'][i%3],3,i)
            else:b(x,y,.154+i*.0005,.027,.027,.005,BRASS,1)
        if not bean:b(.02,.018,.173,.028,.022,.021,RED,3)
        return '装豆子的花糖罐' if bean else '零钱和一颗糖'
    if '弹珠收在' in s or '花瓣装在一只大碗' in s:
        flowers='花瓣' in s
        rest(.233,.233,.138,COUNTERS+DESKS)
        bowl(0,0,.224)
        for i in range(29):
            a=i*2.4
            radius=(i/29)**.5*.083
            x,y=radius*cos(a),radius*sin(a)
            if flowers:b(x,y,.073+.002*sin(i),.044,.029,.011,['cf748b','ecaaaf','fae2dd'][i%3],3,a)
            else:b(x,y,.076+(1-radius/.085)*.022,.029,.029,.029,PAINT[i%6],3)
        return '盛花瓣的大碗' if flowers else '一碗彩色弹珠'
    if '桌上摆着今天' in s or '供桌上放的' in s or '桌上那块平石头' in s:
        if '供桌' in s:
            place(m,['供桌和灯'],.226,.13,.048,NoPlace,hi=1.42)
            for j in range(6):leaf((j%3-1)*.071,-.027 if j<3 else .027,.005+j*.0008,PAINT[j],.52*j)
            return '供桌上的彩叶'
        if '平石头' in s:
            top(.135,.102,.054)
            b(0,0,.022,.127,.088,.044,'8f8c7a',3)
            b(0,.005,.039,.072,.047,.013,'aaa693',3)
            return '桌上扁石'
        top(.104,.081,.019)
        leaf(0,0,.004,'b35c36',.35)
        return '刚捡的落叶'
    if '桌边一排磨坏的镜片' in s:
        top(.39,.145,.042,['工作台','磨玻璃的大台'])
        b(0,0,.003,.38,.14,.006,CREAM)
        for i in range(5):
            x=.072*(i-2)
            b(x,0,.011,.061,.061,.011,'719399',1)
            b(x,0,.016,.053,.053,.007,'a2ced2',1)
            b(x+.012,-.011,.02,.022,.006,.003,CREAM,angle=.68)
        return '压纸的五片旧镜片'
    if '记账的本子' in s or '本子上记着' in s or '本子上写着' in s or '本子上画着' in s or '借船的本子' in s or '借出去的本子' in s or '书里夹着缆车票' in s:
        rest(.265,.177,.06,(['短柜台','柜台','圆矮桌'] if '借船' in s else [])+DESKS+TABLES+COUNTERS+RACKS)
        b(0,0,.006,.26,.174,.012,'607352')
        for sign in (-1,1):
            x=.062*sign
            b(x,0,.014,.12,.162,.016,CREAM)
            for j in range(7):
                y=-.063+j*.019
                if '画着看见过的鸟' in s or ('天气' in s and j%2==0):
                    for a in (-1,1):r((x,y,.024),(x+a*.027,y+.01,.024),.0021,INK)
                else:
                    b(x,y,.024,rnd.uniform(.042,.095),.003,.003,BLUE if sign<0 else WOOD,style=5)
        if '缆车票' in s:
            b(.077,.066,.027,.051,.09,.004,RED)
            b(.077,.082,.031,.038,.021,.004,CREAM)
            return '书页夹票'
        return '左右两页不同墨色的账本' if '记账' in s else ('成排鸟纹的图册' if '看见过的鸟' in s else '摊开的手写本（未写具体字句）')
    if '桌上压着当年写坏' in s:
        top(.182,.127,.06,DESKS+TABLES)
        for j in range(3):
            b((j-1)*.016,0,j*.012+.006,.135,.089,.012,'ceab7d',angle=.08*j)
            b((j-1)*.016,0,j*.012+.013,.109,.005,.003,RED,angle=-.32)
        b(.029,.021,.045,.046,.041,.022,INK,3)
        return '三块划错的桌上木牌'
    if '桌上的棋永远' in s:
        top(.285,.285,.038,['棋桌']+TABLES)
        # The supplied board already contains a game. Put captured pieces
        # beside it, using the same red taper as the existing pawns.
        for x,y in ((-.057,.064),(.046,.012),(-.033,-.086)):
            for j in range(8):
                w=.047-.003*j
                b(x,y,.005+j*.008,w,w,.009,'872f31',1)
        return '棋盘旁的三枚红棋（沿用原棋桌残局）'
    if '柜台的木头被' in s:
        top(.327,.087,.029,['柜台','短柜台'])
        for j in range(3):b(.107*(j-1),.006*sin(j),.001,.093,.061,.005,'dec6a8' if '盐' in s else '966842',3)
        return '柜台泛白痕迹' if '盐' in s else '柜台肘印（未凿凹面）'
    if '桌面刻满' in s:
        top(.258,.109,.03)
        for j in range(15):
            x=.016*(j-7)
            for k in (-1,1):r((x-.005,k*.028-.014,.002),(x+.005,k*.032+.01,.002),.0024,'603725')
        return '桌上的日期刻痕（无具体姓名）'
    if '蓝莓派' in s:
        rest(.342,.342,.105,['备菜台']+TABLES+COUNTERS)
        b(0,0,.011,.33,.33,.022,CREAM,1)
        for i in range(8):
            a=pi*i/4
            for j in range(7):
                x=.013+.019*j
                b(x*cos(a),x*sin(a),.041,.021,.011+j*.014,.039,'7c4563',angle=a)
            b(.14*cos(a),.14*sin(a),.044,.021,.105,.046,BRASS,angle=a)
            for j in range(4):
                k=a+.17*sin(j*3.9)
                b((.052+.02*j)*cos(k),(.052+.02*j)*sin(k),.063,.021,.021,.021,'3e345a',3)
        return '切八块的蓝莓派'
    if '喝水的杯子都用绳子' in s:
        top(.274,.15,.159,TABLES)
        for side in (-1,1):
            x=.067*side
            cup(x,0,1,BLUE)
            r((x+.058,0,.048),(x,.066,.007),.003,WOOD)
            b(x,.067,.004,.018,.018,.008,BRASS,1)
        return '两只拴绳水杯'
    if '桶上画着正字' in s:
        # Place a plaque flush with a hoop, using the measured barrel radius.
        for i,q in models(m,['酒桶','半成的大酒桶']):
            x,y,z,u,v,t=m.volumes[i]
            if t-z<.49:continue
            m.frame((x+u)/2,v,0,(z+t)/2,q[0]+'桶正面')
            b(0,.003,0,.208,.022,.176,'cda778')
            for j in (-1,1):
                p=.049*j
                for x1,z1,x2,z2 in ((-.037,.046,.036,.046),(0,.046,0,-.046),(0,0,.032,0),(-.028,-.003,-.028,-.046),(-.04,-.046,.04,-.046)):
                    r((p-x1,.019,z1),(p-x2,.019,z2),.004,INK)
            return '桶身正字计数牌'
        raise NoPlace
    if '竹架上有一条鱼' in s or '鱼片夹在绳子' in s:
        slices='鱼片' in s
        w=1.02 if slices else .56
        m.perimeter(w,.16,1.41,.48)
        for side in (-1,1):
            x=side*(w/2-.04)
            r((x,.006,.036),(x,.011,.42),.017,'a58454')
            r((x,.011,.37),(x,.138,.37),.018,'aa864d')
        r((.5*w-.034,.121,.374),(-.5*w+.034,.121,.374),.006 if slices else .015,'cead72')
        if slices:
            for i in range(9):
                x=.095*(i-4)
                b(x,.115,.247,.071,.027,.248,'dcae84',3)
                for j in range(3):r((x-.023,.133,.228+j*.034),(x+.016,.133,.206+j*.034),.003,'a76544')
                b(x,.122,.369,.023,.044,.056,WOOD)
            return '绳上夹着九片鱼干'
        for i in (-1,1):r((i*.045,.123,.323),(0,.119,.373),.007,INK)
        b(0,.11,.208,.12,.06,.245,'779995',3)
        for j in (-1,1):
            r((0,.107,.101),(j*.057,.113,.052),.015,BLUE)
            b(0,.11+.027*j,.277,.022,.011,.022,INK,3)
        return '竹架上单独悬挂的一条鱼'
    if '鱼篓反过来' in s or '竹篮叠成一座小山' in s:
        many='竹篮' in s
        m.perimeter(.78 if many else .34,.36,.004,1.18 if many else .41,floor=True)
        for x,n in ((-.185,5),(.184,4)) if many else ((0,1),):
            for k in range(n):
                z=.21*k
                for j in range(8):
                    d=.319-j*.018
                    b(x,.185,z+.022+j*.043,d,d,.044,'b4884f' if j%2 else 'a57442',1)
                for i in range(12):
                    a=i*pi/6
                    r((x+.16*cos(a),.185+.16*sin(a),z+.011),(x+.092*cos(a),.185+.092*sin(a),z+.338),.006,'c59a62')
                b(x,.185,z+.346,.193,.193,.014,'965732',1)
        return '两摞倒扣的竹篮' if many else '倒扣的鱼篓凳'
    if '门边挂着两顶有网' in s or '采茶的草帽挂' in s or '草帽挂在钉子' in s:
        pair='网' in s
        m.perimeter(.87 if pair else .453,.16,1.15,.69,near=pair)
        for x in (-.211,.211) if pair else (0.,):
            r((x,.003,.564),(x,.087,.564),.013,WOOD)
            b(x,.023,.387,.392,.031,.392,'d6b66f',3)
            b(x,.064,.387,.242,.156,.235,'c49b53',3)
            b(x,.093,.337,.228,.074,.039,RED,3)
            if pair:
                for j in range(8):
                    q=x+(j-3.5)*.043
                    r((q,.036,.256),(q,.029,.031),.0026,INK)
                for j in range(4):r((x-.151,.03,.033+j*.047),(x+.151,.03,.033+j*.047),.0024,INK)
            elif '盐线' in s:
                for rad in (.158,.172,.184):m.ring(x,.036,.387,rad,CREAM,True)
        return '门边双顶网帽' if pair else '钉上草帽'
    if '大狗有自己的救生衣' in s or '墙上照着每辆车的号码' in s:
        dog='救生衣' in s
        m.perimeter(.52 if dog else 1.58,.136,.45 if dog else 1.18,.63)
        b(0,.021,.497,.49 if dog else 1.52,.038,.081,WOOD)
        for i in range(1 if dog else 6):
            x=0 if dog else .247*(i-2.5)
            r((x,.014,.511),(x,.117,.492),.012,BRASS)
            if dog:
                for k in (-1,1):b(k*.098,.055,.285,.172,.078,.305,'db692c',3)
                for h in (.206,.29):b(x,.098,h,.381,.025,.049,INK)
                b(x,.117,.264,.051,.023,.09,BRASS)
                r((0,.086,.5),(.12,.067,.391),.012,INK)
            else:
                b(x,.067,.421,.211,.118,.192,PAINT[i],3)
                b(x,.068,.363,.212,.138,.023,INK)
        return '低钩上的犬用救生衣' if dog else '一排挂帽钉（无具体车号）'
    if '桨柄上绑着' in s:
        m.perimeter(.947,.16,.004,1.83,floor=True)
        b(0,.044,1.16,.908,.084,.072,WOOD)
        for i in range(5):
            x=.18*(i-2)
            r((x,.091,.232),(x,.091,1.694),.022,'c1814a')
            b(x,.094,.238,.15,.047,.477,'ae653a',3)
            b(x,.09,1.66,.119,.046,.039,'8e5934')
            b(x,.091,1.49,.052,.052,.078,PAINT[i],1)
            r((x,.114,1.47),(x+.065,.126,1.369),.013,PAINT[i])
        return '五种布色的桨柄'
    if '废螺丝焊成一只小狗' in s:
        m.perimeter(.37,.32,.004,.37,near=True,floor=True)
        for x in (-.063,.063):
            for y in (.081,.231):
                r((x,y,.021),(x,y,.165),.017,'665e50')
                b(x,y,.019,.048,.053,.038,BRASS,1)
            b(x,.221,.299,.041,.039,.087,INK,3)
            b(x*.53,.28,.269,.017,.019,.017,BRASS,3)
        b(0,.144,.177,.144,.229,.133,'918571',3)
        b(0,.21,.259,.158,.15,.124,'766752',3)
        b(0,.28,.239,.068,.061,.054,INK,3)
        r((0,.083,.172),(.112,.029,.263),.009,BRASS)
        return '门边的螺丝小狗'
    if '压坏的第一扇门' in s or '出动的钟挂' in s or '墙上挂着灯，雾天' in s:
        clock='压坏' in s
        bell='出动' in s
        m.perimeter(.762 if clock else .334,.303,.74,1.63,near=bell)
        if clock:
            for j in range(6):
                b((j-2.5)*.118,.024,.812,.113,.055,1.574-.027*(j%3),WOOD)
            for h in (.19,1.412):b(0,.068,h,.719,.033,.088,INK)
            b(.207,.089,.494,.049,.04,.049,BRASS,3)
            b(0,.09,.933,.568,.072,.568,CREAM,3)
            for i in range(12):b(.223*cos(i*pi/6),.129,.933+.223*sin(i*pi/6),.027,.015,.027,INK,3)
            for x,z in ((.094,.099),(-.159,.065)):r((0,.135,.933),(x,.135,.933+z),.012,INK)
            b(0,.145,.933,.042,.018,.042,BRASS,3)
            return '旧门板挂钟'
        b(0,.139,1.408,.087,.282,.055,WOOD)
        r((0,.205,1.43),(0,.205,1.203),.014,INK)
        if bell:
            b(0,.176,1.181,.208,.208,.204,BRASS,3)
            b(0,.176,1.098,.236,.236,.081,BRASS,1)
            r((0,.176,1.19),(0,.176,.309),.009,'c79862')
            m.ring(0,.176,.233,.077,RED,True)
            return '带拉绳的出动钟'
        b(0,.186,1.13,.152,.151,.225,'ffd281',1)
        for z in (1.013,1.245):b(0,.186,z,.181,.18,.026,INK,1)
        for j in range(6):
            a=j*pi/3
            b(.076*cos(a),.186+.076*sin(a),1.135,.012,.012,.234,INK)
        return '墙上吊灯（未模拟雾天点灯）'
    if '九座桥的图纸' in s or '墙上画着水从这里' in s or '画坏的都拿去糊墙' in s or '孙女把奶奶说的雨画成了图' in s or '每一条路线在墙上' in s:
        bridge='桥' in s
        rain='雨画' in s
        m.perimeter(1.23,.068,1.02,.963)
        if bridge or '糊墙' in s:
            for i in range(9):
                x,z=(i%3-1)*.395,.175+i//3*.299
                b(x,.009,z,.383,.023,.287,'446d81' if bridge else CREAM)
                for j in range(5):
                    dx=x-.14+j*.07
                    r((dx,.025,z-.045),(dx,.025,z+.049+.039*sin(i+j)),.004,CREAM if bridge else PAINT[(i+j)%6])
                    if bridge:m.ring(dx,.032,z,.019,RED,True)
                b(x,.025,z,.32,.009,.008,CREAM if bridge else INK)
            return '九张桥梁图与红圈' if bridge else '糊墙的旧画'
        if rain:
            b(0,.013,.532,.678,.028,.58,CREAM)
            for j in range(5):b((j-2)*.084,.03,.688,.182,.011,.131,'7b9295',3)
            for i in range(24):
                x=.069*(i%8-3.5)
                z=.334+.092*(i//8)
                r((x,.035,z),(x+.022,.035,z+.056),.005,BLUE)
            return '纸上的雨云和雨丝'
        b(0,.011,.46,1.1,.026,.701,'5d665d')
        for i in range(5):
            x=.21*(i-2)
            b(x,.03,.546,.135,.012,.136,PAINT[i],3)
            r((x,.038,.492),(x+.07,.038,.276),.007,CREAM)
            if i<4:r((x,.038,.276),(x+.21,.038,.276),.007,BLUE)
        return '路线彩灯面板（无动态发光）' if '灯' in s else '墙面供水线路示意'
    if '门边两排鞋' in s:
        m.perimeter(.974,.596,.004,.227,near=True,floor=True)
        for k in range(2):
            for j in range(8):
                x=.116*(j-3.5)
                y=.163+k*.281
                b(x,y,.022,.105,.252,.043,INK if k else 'cdad78',3)
                b(x,y-.05,.085,.097,.129,.153,PAINT[j//2],3)
                b(x,y+.044,.063,.108,.151,.104,PAINT[j//2],3)
                if k:
                    for t in range(3):b(x+.025*cos(t*2),y+.101+.01*t,.059,.039,.023,.027,'916a46',3)
        return '门边两排鞋，第二排有泥点'
    if '门边放着一把伞' in s or '伞桶里插着三把' in s:
        three='三把' in s
        m.perimeter(.49,.39,.004,1.675,near=True,floor=True)
        b(0,.2,.201,.345,.345,.398,'8e6a40',1)
        b(0,.2,.385,.35,.35,.042,BRASS,1)
        b(0,.2,.404,.319,.319,.013,INK,1)
        for j in (range(3) if three else [1]):
            x=.141*(j-1)
            r((x,.2,.364),(x,.2,1.59),.014,WOOD)
            b(x,.2,1.074,.14,.144,.931,PAINT[j],3)
            b(x,.2,.97,.144,.155,.051,CREAM,1)
        return '三把收起的沙滩伞' if three else '门边收伞'
    if '地板的缝里永远有一点沙' in s or '墙角的松针垫' in s or '地上的脚印每天早上' in s:
        m.perimeter(.565,.905,.004,.028,floor=True)
        if '脚印' in s:
            for i in range(4):
                x=.088*(-1)**i
                y=.112+.21*i
                b(x,y,.004,.075,.139,.006,'9d7453',3)
                b(x,y+.08,.004,.06,.055,.006,'9d7453',3)
            return '地上四枚足印'
        if '松针' in s:
            b(0,.426,.009,.536,.758,.019,'837040')
            for i in range(64):
                x,y=rnd.uniform(-.205,.205),rnd.uniform(.099,.77)
                r((x-.033,y,.021),(x+.033,y+.033,.021),.004,'bbad70' if i%3 else '62704a')
            return '松针垫'
        for j in range(33):b(.173*(j%3-1),.055+j*.024,.003,.012,.022,.006,'d7b47a',3)
        return '地板细砂'

    return ''
