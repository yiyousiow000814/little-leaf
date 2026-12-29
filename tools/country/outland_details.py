"""Extra outland observations with checked floor, wall or rafter supports."""
from math import sin,cos,pi


def draw(m,s,NoPlace):
    from outland_marks import INK,PAINT,CREAM,RED,BRASS,BLUE,WOOD
    b,r=m.box,m.rod
    if '石柱是从旧站搬过来' in s:
        posts=m.f.get('柱',[])
        if not posts:raise NoPlace
        for i,p in enumerate(posts):
            # Leave the original load-bearing cross-section and collider intact.
            m.frame(p['u'],p['v'],0,0,'站台石柱')
            w=2*p['半径']+.004+i*.002
            grey=['b4ac98','cabaa3','afa693','c3b597'][i%4]
            b(0,0,p['高']/2,w,w,p['高']-.006,grey,1,style=5)
            for k in (.18,p['高']-.12):
                b(0,0,k,w+.026,w+.026,.13,'938979',1,style=5)
                b(0,0,k+.059,w+.036,w+.036,.027,'b4a18a',1,style=5)
        return '站台石柱粗细、石色和柱箍各异'
    if '梁上' in s:
        def beam(width,exposed=False):
            for room in sorted(m.f['房间'],key=lambda q:q['范围'][0]-q['范围'][2]):
                if '形状' in room or not room.get('吊灯'):continue
                ceiling=room.get('天花',m.f['天花'])
                if ceiling!='露出木屋架' and (exposed or ceiling!='木梁和木板'):continue
                # Same clear-span beam and lamp positions as large_plan.emit.
                x,y,u,v=room['范围']
                nx,ny=room['吊灯']
                z=room['净高']-.042
                for j in range(ny):
                    cy=y+(j+.5)*(v-y)/ny
                    for i in sorted(range(nx+1),key=lambda n:abs(n-nx/2)):
                        cx=x+i*(u-x)/nx
                        a=max(x+.17,cx-(u-x)/nx/2+.27)
                        c=min(u-.17,cx+(u-x)/nx/2-.27)
                        if c-a<width:continue
                        mid=(a+c)/2
                        area=(mid-width/2,cy-.18,z-.59,mid+width/2,cy+.18,z+.36)
                        if not m.check(area):continue
                        m.frame(mid,cy,0,z,room['名']+'梁上')
                        m.obstacles.append(area)
                        return
            raise NoPlace
        if '十二只铃' in s:
            beam(2.82)
            for i in range(12):
                x=(i-5.5)*.226
                z=-.317-.049*sin(i*2.2)-.042*cos(i*.89)
                w=.096+.008*((i*5)%12)
                r((x,0,-.095),(x,0,z),.008,INK)
                metal=['ca9141','af784b','c98539','c59957','9d6f44'][i%5]
                b(x,0,-.095,.038,.032,.032,'906239',3,style=10)
                b(x,0,z+w*.48,.036,.037,.044,'82613d',1,style=10)
                b(x,0,z,w*.84,w*.84,w,metal,3,style=10)
                b(x,0,z-w*.32,w*.89,w*.89,w*.48,metal,1,style=10)
                b(x,0,z-w*.52,w,w,w*.15,BRASS,1,style=10)
                b(x,0,z-w*.155,w*.91,w*.91,.01,'ebba71',1,style=10)
                b(x,0,z-w*.66,.036,.036,.046,INK,3,style=10)
            return '十二只不同尺寸的吊铃'
        if '猫头鹰' in s:
            beam(.45,True)
            for side in (-1,1):
                b(.05*side,-.017,.017,.049,.095,.034,BRASS,3)
                b(.086*side,0,.111,.072,.138,.17,'655042',3)
            b(0,0,.116,.184,.173,.21,'b08965',3)
            b(0,-.006,.233,.24,.187,.18,'785744',3)
            for side in (-1,1):
                b(.048*side,-.081,.233,.117,.066,.111,CREAM,3)
                b(.048*side,-.111,.24,.051,.024,.051,BRASS,3)
                b(.048*side,-.121,.24,.031,.018,.034,INK,3)
                b(.043*side,-.128,.249,.01,.006,.01,CREAM,3)
                r((.076*side,0,.277),(.1*side,0,.33),.019,'674535')
            b(0,-.109,.21,.026,.041,.046,BRASS,3)
            return '梁上停栖的猫头鹰'
        if '盖谷仓' in s:
            beam(.94)
            for j in range(11):
                x=(j-5)*.078
                for i in range(3):
                    a=x+.017*(i-1)
                    r((a,-.056,-.078),(a+m.rng.uniform(-.015,.013),-.056,m.rng.uniform(-.06,-.02)),.004,'ceab7d')
                r((x-.027,-.057,-.059),(x+.026,-.057,-.043),.0038,'ceab7d')
            return '谷仓梁侧刻记（没有具体姓名）'
        if '一百零三只' in s:
            beam(9.35,True)
            for i in range(103):
                x=(i-51)*.09
                paint=PAINT[(i*5+i//3)%6]
                if i%3:
                    b(x,0,.024,.065,.046,.048,paint,3)
                    b(x,0,.059,.051,.047,.047,'f4c194',3)
                    for side in (-1,1):
                        b(x+.015*side,0,.078,.018,.016,.026,paint,3)
                        b(x+.011*side,-.021,.061,.007,.007,.007,INK,3)
                else:
                    b(x,0,.023,.075,.049,.027,paint)
                    b(x+.007,0,.045,.04,.046,.027,CREAM)
                    for side in (-1,1):b(x+side*.022,0,.013,.025,.057,.025,INK,3)
            return '梁上并排的103只小玩具'
    if '油布' in s or '工具的把手都用' in s:
        wrapped='油布' in s
        m.perimeter(.59,.135,1.19,.68)
        b(0,.019,.365,.568,.046,.112,WOOD)
        for i in range(4):
            x=(i-1.5)*.136
            r((x,.026,.39),(x,.113,.39),.011,BRASS)
            b(x,.077,.29,.033,.033,.43,WOOD,1)
            if not wrapped:b(x,.078,.464,.109,.064,.092,'647678')
            if wrapped:
                b(x,.077,.409,.122,.105,.315,['9b8355','8a8459','6d836e'][i%3],3)
                for h in (.293,.448):b(x,.077,h,.121,.108,.014,'514231',1)
            else:b(x,.077,.159,.038,.038,.184,RED if i%2 else CREAM,1)
        return '油布扎裹的小工具' if wrapped else '灯塔色漆柄工具挂架'
    if '画的都是火车' in s or '中间缺了两朵' in s or '借板子的人' in s:
        flower='小花' in s
        surf='借板子' in s
        for n in range(9,2,-1):
            try:m.perimeter(n*.34,.08,1.11,.89)
            except NoPlace:continue
            break
        else:raise NoPlace
        for j in range(3):
            for i in range(n):
                x=(i-(n-1)*.5)*.34
                z=.16+j*.27
                c=PAINT[(i*2+j)%5]
                if flower:
                    if j==1 and i in (n//2,n//2-1):continue
                    for k in range(6):b(x+.066*cos(k*pi/3),.005,z+.066*sin(k*pi/3),.085,.013,.083,c,3)
                    b(x,.012,z,.083,.013,.083,BRASS,3)
                elif surf:
                    b(x,.005,z+.05,.104,.014,.101,'d3a76d',3)
                    b(x,.006,z-.047,.128,.016,.1,c)
                    b(x+.095,.011,z,.051,.022,.218,PAINT[(i+j)%5],3)
                else:
                    # One continuous sheet for the wax marks. No stacked
                    # wheels/windows to hover or flicker in front of the page.
                    k=j*n+i
                    x+=.008*sin(k*3.6)
                    z+=.012*sin(k*1.74)
                    w=.288+.019*cos(k*2.2)
                    h=.214+.011*sin(k*.92)
                    b(x,.007,z,w,.006,h,['fff0c9','faeac4','f8ecd6','ece3c7'][k%4],style=30+k)
                    for dx in ([-.085,.085] if k%3==0 else [.031*cos(k)]):
                        b(x+dx,.013,z+h*.5,.052,.005,.026,'d5ab78',style=5)
        return '墙花中间空两朵' if flower else ('借板人的图画' if surf else '成排的儿童火车画')
    if '墙上的梭子' in s or '勺子都是他打的' in s or '五把' in s and '木勺' in s or '面包刀挂' in s:
        knife='面包刀' in s
        shuttle='梭子' in s
        wooden='木勺' in s
        m.perimeter(.21 if knife else .76,.14,1.17,.65)
        b(0,.028,.515,.184 if knife else .749,.066,.09,WOOD)
        for i in ([2] if knife else range(5)):
            x=(i-2)*.14
            r((x,.018,.54),(x,.111,.54),.009,BRASS)
            if knife:
                b(x,.073,.474,.041,.032,.17,'6e4530')
                for z in (.417,.52):b(x,.091,z,.011,.007,.011,BRASS,3)
                b(x,.073,.236,.067,.014,.316,'aaacaa')
                for j in range(19):b(x-.034,.074,.094+j*.015,.012,.011,.009,'959d9c')
            elif shuttle:
                h=.448-.054*i
                b(x,.082,.56-h/2,.102,.049,h,WOOD,3)
                b(x,.104,.56-h/2,.067,.021,h*.57,INK,3)
                b(x,.119,.56-h/2,.037,.016,h*.42,PAINT[i],3)
            else:
                e=x+(.018*(i-2) if not wooden else 0)
                z=.28 if wooden and i==1 else .158
                c=WOOD if wooden else '86908d'
                r((x,.086,.554),(e,.091,z),.014,c)
                b(e,.092,z,.085,.033,.117,c,3)
                b(e,.107,z,.064,.015,.089,'623f2e' if wooden else '606864',3)
        return '挂钩上的锯齿面包刀' if knife else '五把绕纱梭子按大小排列' if shuttle else '五把木勺，其中一把较短' if wooden else '五把弯度不同的勺子'
    if '窗台上左脚的鞋' in s or '玻璃碎片装在罐里' in s or '铅笔很短' in s or '磨下来的铁屑' in s or '蜡笔盒里' in s or '线头装满一只大罐' in s:
        if '鞋' in s:
            m.sill(.83,.32)
            for i in range(5):
                x=(i-2)*.155
                b(x,0,.019,.125,.268,.037,INK,3)
                b(x,-.057,.083,.123,.134,.164,PAINT[i],3)
                b(x+(.014 if i in (1,3) else -.014),.062,.054,.118,.142,.086,PAINT[i],3)
                b(x,-.061,.153,.064,.071,.032,INK,3)
            return '窗台左鞋三只、右鞋两只'
        m.sill(.33,.247)
        pencil='铅笔' in s
        crayon='蜡笔' in s
        if crayon or pencil:
            b(0,0,.024,.236,.105,.048,'9c6540')
            b(0,0,.049,.221,.079,.006,'483834')
            for i in range(10):
                x=(i-4.5)*.02
                z=.072 if i==2 and crayon else .112+.022*sin(i) if crayon else .066+.023*(i%3)
                c=PAINT[i%6 if i!=8 else 0]
                r((x,0,.05),(x,0,z),.008,c)
                r((x,0,z),(x,0,z+.009),.005,'d2a66a' if pencil else c)
                if pencil:b(x,0,z+.009,.007,.007,.007,INK,3)
            return '蓝色最短的蜡笔盒' if crayon else '十根短铅笔'
        b(0,0,.089,.167,.167,.178,BLUE,1)
        b(0,0,.174,.179,.179,.023,BRASS,1)
        b(0,0,.186,.144,.144,.007,INK,1)
        if '铁屑' in s:
            for j in range(5):
                x=.062*(j-2)
                z=.305+.08*cos(j*1.5)
                r((x*.25,0,.172),(x,0,z),.004,'7d8580')
                for k in range(5):
                    m.ring(x+.019*cos(k*2*pi/5),0,z+.019*sin(k*2*pi/5),.017,'919c9f',True)
            return '窗台罐里的五枝铁屑花'
        for j in range(22):
            a=(j%11)*2*pi/11
            x,y=.047*cos(a),.047*sin(a)
            if '玻璃' in s:
                b(x,y,.193,.024,.013,.042+.007*(j%8),['9acfce','d3e2d7','a4b5d6'][j%3],angle=a)
            else:
                m.ring(x*.68,y*.68,.191+j*.002,.032,PAINT[j%6])
        return '盛碎玻璃的罐' if '玻璃' in s else '罐口的彩色线头'
    if '晒干的芦苇捆' in s:
        m.perimeter(.38,.35,.005,.94,floor=True)
        for j in range(38):
            a=j*2.4
            x,y=.02*j**.5*cos(a),.02*j**.5*sin(a)
            r((x,.164+y,0),(1.18*x,.164+1.18*y,.674+m.rng.random()*.242),.019,'ccaa64' if j%2 else 'ab814b')
        for z in (.14,.52):
            m.ring(0,.164,z,.141,'a7673e')
            m.ring(0,.164,z+.01,.141,INK)
        return '靠墙的芦苇捆'
    if '墙上挂着修桥那年用过的铆钉' in s or '墙上的盘子画着七种苹果' in s:
        apples='苹果' in s
        m.perimeter(1.59 if apples else .42,.091,1.37,.33)
        if apples:
            for i in range(7):
                x=(i-3)*.216
                b(x,.02,.16,.194,.047,.194,CREAM,3)
                b(x,.043,.16,.166,.021,.166,'e8d6ab',3)
                for side in (-1,1):
                    b(x+side*.019,.052,.16,.068,.015,.086,['ca5547','cd7328','9cab54','a33d4b','d8a642','7c985a','e79a7c'][i],3)
                r((x,.056,.183),(x+.013,.056,.22),.005,WOOD)
                b(x+.022,.058,.21,.032,.012,.014,'4c8447',3)
            return '七只不同苹果纹样的挂盘'
        b(0,.023,.156,.39,.05,.217,WOOD)
        for i in range(4):
            for j in range(2):
                b((i-1.5)*.088,.066,.107+.083*j,.062,.054,.062,'5f6058',3)
        return '木板上陈列的桥铆钉'
    from outland_table import draw as tabletop
    return tabletop(m,s,NoPlace)
