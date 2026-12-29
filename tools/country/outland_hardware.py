"""Fit outland traces to surveyed shells and animated entrance transforms."""
from math import cos, sin, pi, atan2
from contextlib import contextmanager

import mesh
from facades5 import Local

DARK='523b33'
GOLD='dba858'
MOSS='729143'


@contextmanager
def hinge(door,index):
    # Reuse the existing leaf's vertex buffer; a handle is never left behind
    # in an open doorway. Local +y faces the inside of a closed gate.
    old=mesh.groups
    try:
        mesh.groups=door.parts[index][3]
        yield Local(0,0,0,0,'Timber')
    finally:
        mesh.groups=old


def leaf_mark(door,s):
    w,h,kind=door.pose[-3:]
    if kind=='lift':
        if '铁门内侧，刻着' in s:
            # Keep each group of little sailboats inside one shutter slat.
            for row in range(2,6):
                with hinge(door,row) as q:
                    for j in range(9):
                        x=w*(j-4)*.091
                        ink='987556' if (j+row)%2 else '6e5242'
                        q.b(x,.04,-.035,.125,.008,.017,ink)
                        q.rod((x,.04,-.024),(x,.04,.054),.006,ink)
                        q.tri((x,.044,.047),(x+.057,.044,-.018),(x,.044,-.018),ink)
            return '卷门内侧四行帆船刻纹'
        return ''
    width=(w/2 if kind=='double' else w)-.02
    mid=-width/2
    grip=-width+.126
    glass=kind=='glass'
    with hinge(door,0) as q:
        if '玻璃上有一只手印' in s and glass:
            p=q.sub(mid+.123,.015,1.415,key='Pane5')
            p.ball(0,0,0,.046,'d3e7dd',.084,1.24,n=10)
            for j in range(4):
                x=.022*(j-1.5)
                p.rod((x,.001,.034),(x*1.47,.001,.106-.016*abs(j-1)),.009,'dfeddb',.006)
            p.rod((-.028,.001,-.013),(-.071,.001,.038),.013,'d0e2dd',.008)
            return '玻璃门内面的掌纹与五指印'
        if '门后刻着每一年第一天割麦' in s:
            p=q.sub(mid,.039,.108 if glass else 1.136)
            for j in range(6):
                z=.026+j*.071
                p.rod((-.091,0,z),(-.091,.007,z),.014,'bc8539')
                for k in range(3+j%4):
                    x=-.052+k*.024
                    p.rod((x,0,z-.017),(x+.006,0,z+.017),.005,'64452f')
            return '门扇背面麦收刻痕（无具体日期）'
        if '门闩特别长' in s and not glass:
            length=min(width*.84,.94)
            p=q.sub(mid,.043,1.335)
            for x in (-.36*length,.36*length):
                p.b(x,.013,0,.047,.055,.087,DARK)
                p.b(x,.051,0,.037,.032,.071,'544d40')
            p.rod((-length/2,.035,0),(length/2,.035,0),.022,'a48550',n=8)
            p.rod((length*.27,.035,0),(length*.27,.072,.064),.014,GOLD)
            return '随扇移动的长闩（已收起）'
        if '锁是从城里旧门' in s and not glass:
            p=q.sub(grip,-.052,.837)
            p.b(0,0,.049,.104,.039,.144,'473e34')
            for x in (-.032,.032):
                p.rod((x,-.026,.011),(x,-.026,.079),.007,GOLD)
            p.rod((-.032,-.026,.079),(.032,-.026,.079),.007,GOLD)
            p.b(0,-.023,-.025,.121,.058,.104,'a16c33')
            p.ball(0,-.055,-.017,.014,DARK,.45)
            p.b(0,-.058,-.039,.013,.006,.029,DARK)
            return '门扇外侧旧挂锁'
        if '门上的锁孔' in s:
            p=q.sub(grip,-.038,.92)
            p.b(0,0,0,.066,.017,.11,'99743e')
            p.ball(0,-.012,.01,.012,DARK,.45)
            p.b(0,-.012,-.006,.008,.006,.03,DARK)
            for i in range(6):
                p.ball(.022*cos(i),-.015,-.019+.013*sin(i),.014,MOSS if i%2 else '547334',.5)
            return '锁眼下的小撮青苔'
        if '门上画了一朵小花' in s:
            p=q.sub(mid,-.038,1.389)
            p.rod((0,0,-.107),(0,0,0),.009,MOSS)
            p.ball(.028,-.001,-.067,.03,MOSS,.15,.46)
            for i in range(5):
                a=2*pi*i/5
                p.ball(.046*cos(a),-.005,.046*sin(a),.033,'fff1c1',.16)
            p.ball(0,-.012,0,.028,'eca03c',.22)
            return '门板花朵图案'
        if '门板换过一片' in s and not glass:
            n=max(4,round(width/.17))
            band=width/n
            x=-band*(n//2+.5)
            for i in (-1,1):
                q.b(x,.037*i,h/2,band-.004,.007,h-.049,'ce9959')
                for z in (.156,h-.156):q.ball(x,.042*i,z,.013,'756457',.43)
            return '浅色新门板和钉头'
        if '门把手绑着红布' in s:
            q.rod((grip,-.086,1.03),(grip,-.045,1.03),.049,'ac3022',n=11)
            for i in (-1,1):
                q.rod((grip,-.066,1.017),(grip+.038*i,-.064,.91-.016*i),.017,'ce3d32')
            return '门把红布结'
        if '门把是一只大蚝壳' in s:
            p=q.sub(grip,-.089,1.03)
            p.ball(0,0,0,.068,'efd8b7',.42,1.23,n=10)
            for i in range(-2,3):
                p.rod((0,-.019,-.055),(.024*i,-.027,.051),.005,'b69573')
            return '蚝壳把手'
        if '门板上的旧数字' in s:
            # Worn fragments, not an invented address.
            p=q.sub(mid,-.039,1.52)
            for x in (-.048,.047):
                p.b(x,0,.043,.057,.007,.009,'c8a26e')
                p.b(x+.025,0,.009,.009,.007,.062,'bc935a')
                p.b(x-.025,0,-.021,.009,.007,.041,'c8a26e')
                p.b(x,-.002,-.041,.039,.007,.008,'af855a')
            for i in range(4):
                p.rod((-.08,-.006,-.041+.017*i),(.076,-.006,-.016+.018*i),.003,'8a5c36')
            return '旧门号刮擦残笔'
    return ''


def jamb_mark(g,d,s):
    w,h=d['宽'],d['高']
    if '门框上的刻度' in s or '门框上一道一道' in s:
        overhead='车顶' in s
        for j in range(12):
            if overhead:
                g.b((j-5.5)*.047,-.078,h+.069,.011,.011,.074-j%4*.009,'a88459')
            else:
                g.b(w/2+.05,-.061,.534+j*.089,.076 if j%3==0 else .042,.012,.012,'c29b6e')
        return '门框顶部刮痕' if overhead else '门框水位刻度'
    if '门框两边蹭' in s:
        for sign in (-1,1):
            g.ball(sign*(w/2+.056),-.059,.789,.039,'563b2e',.13,6.)
        return '门框两侧深色磨痕'
    if '门槛垫高了一块' in s or '门槛是最大的一块' in s:
        # The door clears the existing threshold by 21 mm. Keep this below
        # the moving leaf and inside the stone apron. No collision changes.
        g.b(0,.19,.007,w-.025,.27,.018,'c6ad81' if '垫高' in s else '81796d')
        return '门槛上的薄垫块' if '垫高' in s else '整块石门槛'
    if '进门的垫子' in s:
        g.b(0,.414,.009,min(w,.93),.426,.016,'313738')
        for j in range(11):g.b(0,.246+j*.034,.018,min(w,.91),.016,.006,'4b5253')
        return '进门橡胶垫'
    return ''


def roof_mark(f,h,s):
    tier=h['体量'][0]
    spec=tier['屋顶']
    if not spec or spec['形'] not in ('两面坡','四面坡') or '圆，几条边' in tier:return ''
    if not ('屋檐下' in s or '屋顶角落有一撮羊毛' in s):return ''
    if '猫' in s:return ''
    a,b,c,d=tier['范围']
    depth=spec.get('出檐',0)
    if depth<.18:return ''
    along=spec.get('屋脊沿','u')=='u'
    w,l=(c-a,d-b) if along else (d-b,c-a)
    drop=depth*.65*spec['升高']/(l/2)
    q=f.sub((a+c)/2,(b+d)/2,tier['顶'],a=0 if along else pi/2)
    q=q.sub(w*.203,-l/2-depth*.65,-drop-.08)
    if '屋顶角落有一撮羊毛' in s:
        for j in range(7):
            q.ball(w*.249+j*.026,0,.104,.038,'e9ddc4' if j%2 else 'ded5c6',.88,1.32)
        return '坡顶边角羊毛'
    if '挂了五只铃' in s or '挂着一串小铃' in s:
        n=5 if '五只' in s else 7
        for i in range(n):
            x=(i-(n-1)/2)*.168
            z=-.236-.083*cos(i*2.)
            q.rod((x,0,.083),(x,0,z),.008,DARK)
            q.rod((x,0,z),(x,0,z-.088),.019,GOLD,.058,n=9)
            q.rod((x,0,z-.09),(x,0,z-.078),.059,'855029',n=9)
            q.ball(x,0,z-.099,.018,DARK)
        return '檐下挂铃'
    if '旧窝' in s:
        q.b(0,depth*.37,-.173,.391,depth*.77,.025,'8d664e')
        q.ball(0,.028,-.118,.149,'b99056',.73,.38,n=10)
        for j in range(16):
            angle=j*pi/8
            q.b(.123*cos(angle),.029+.084*sin(angle),-.081,.018,.086,.032,
                '84512c' if j%2 else 'c5985a',rot=angle)
        return '檐下木托与补过的鸟窝'
    if '柿子' in s:
        for j in range(5):
            for k in range(4):
                q.ball((j-2)*.164,0,-.102-k*.115,.056,'c86b29' if k%2 else 'de8c31',1.,.82)
            q.rod(((j-2)*.164,0,.051),((j-2)*.164,0,-.474),.006,DARK)
        return '五串檐下柿子'
    return ''


def frame_mark(f,h,s):
    """The glass sits 117 mm inside south_large.window, 16 mm thick."""
    from facades5 import face
    windows=h['里面'][0]['窗']
    if not windows or '窗' not in s and '玻璃' not in s:return ''
    def window_frame(w):
        a=w['在']
        frame,_,_,sign=face(f,a,a,a,a,w['面'])
        return frame.sub(sign*w['中'],0,w['底'])
    q=window_frame(windows[0])
    if '窗框上刻着一只很小的鸟' in s:
        p=q.sub(windows[0]['宽']/2+.029,.134,.229)
        p.ball(0,0,0,.026,'714634',.13,.61)
        p.ball(-.014,0,.014,.014,'714634',.21)
        p.b(-.032,0,.012,.014,.006,.007,'7e502c')
        for x in (-.007,.007):p.b(x,0,-.019,.006,.006,.021,'714634')
        return '窗边框的鸟纹'
    if '玻璃上有鼻子印' in s:
        p=q.sub(key='Pane5')
        for j in range(5):
            x,z=(.134+.074*(j%3))*(1 if j%2 else -1),.334+.164*j
            p.ball(x,.129,z,.039,'c5dad3',.071,.69)
            for k in (-1,1):p.ball(x+.017*k,.132,z,.009,'7d8e85',.28,.59)
        return '店窗的高低鼻印'
    if '窗玻璃上刮了一小块干净的' in s:
        # The clear patch stays open to show the original glass.
        p=q.sub(key='Pane5')
        for a,b,c,d in [(.04,.49,.78,1.25),(.04,.49,.04,.26),(.04,.122,.26,.78),
                         (.407,.49,.26,.78),(-.49,-.04,.04,1.25)]:
            p.b((a+b)/2,.132,(c+d)/2,b-a,.004,d-c,'b0aaa0')
        return '窗面擦净的一块'
    if '窗玻璃涂成深绿色' in s:
        highest=max(w['底']+w['高'] for w in windows)
        spare=next(w for w in windows if w['底']+w['高']==highest)
        for w in windows:
            p=window_frame(w).sub(key='Pane5')
            reach=w['宽']-.028
            top=w['高']-.018
            if w is spare:
                n=max(2,round(w['宽']/.65))
                cut=w['高']*.58
                p.b(0,.132,cut*.5,reach,.005,cut,'175c42')
                p.b(-reach*.5/n,.132,(top+cut)*.5,reach*(1-1/n),.005,top-cut,'175c42')
            else:p.b(0,.132,top/2,reach,.005,top,'175c42')
        return '深绿玻璃，留一格高窗'
    return ''


def tower_details(f,h,s):
    if '塔脚一圈' not in s:return ''
    v=h['体量'][0]
    l,a,u,b=v['范围']
    wheel='轮胎' in s
    # The lamp has a tapered external masonry shell in addition to its
    # circular plan. Leave the entrance and its swing entirely clear.
    base=3.44 if wheel else (u-l)/2
    for i in range(2,22):
        rot=i*pi/12
        g=f.sub((l+u)*.5+base*sin(rot),(a+b)*.5-base*cos(rot),0,rot)
        if wheel:
            g.rod((0,.02,1.3),(0,-.145,1.3),.028,'826544')
            g.rod((0,-.145,1.3),(0,-.145,1.047),.017,'bf9962')
            for j in range(16):
                def p(k):
                    return .278*sin(k*pi/8),-.123,.762+.278*cos(k*pi/8)
                g.rod(p(j),p(j+1),.091,'343338',n=8)
        else:
            for j in range(6):
                g.ball(j*.095-.227,.009,.093+.038*cos(2*j+i),.079,'56744a' if j%2 else MOSS,.63,.86)
    return '塔脚防撞轮胎' if wheel else '塔脚青苔'


def inward(door):
    """Set the hinge pin inside the jamb. Keep every closed vertex fixed."""
    parts=[]
    for x,y,swing,geometry in door.parts:
        # A pin 12 mm from the end is too close for the 70 mm panel and
        # its straps. Moving just the pivot prevents the opened door from
        # grazing the rug bench at u=.52 in house 16592.
        dx=.049*swing
        for group,faces in geometry.items():
            geometry[group]=[(*[(u+dx,v,z) for u,v,z in face[:3]],face[3]) for face in faces]
        parts.append((x-dx,y,-swing,geometry))
    door.parts=parts


def apply(h,topo):
    from outland_fixtures import EXTERIOR
    pose=h['位置']
    f=Local(*pose['门面正中'],pose['一楼地板海拔'],atan2(*pose['往右'][::-1]),'Walls')
    gates=[d for d in h['里面'][0]['门'] if d.get('大门') and d['式'] not in
           ('没有门扇的门口','没有门扇的拱口','石拱门')]
    details={}
    for j,s in enumerate(h['痕迹']):
        if h['编号'] not in EXTERIOR.get(s,()):
            continue
        name=''
        if gates and topo.doors:
            door=topo.doors[0]
            if '门是往里开的' in s and door.pose[-1] in ('wood','double'):
                # A neighbouring open portico is not a hinged door. Only
                # reverse surveyed lumber gates with a clear inside sweep.
                assert h['编号'] in (13213,13281,13282,13240,16551,16550,16592)
                inward(door)
                name='雪地朝内开门'
            else:name=leaf_mark(door,s)
            if not name:
                g=Local(door.pose[0],door.pose[2],door.pose[1],door.pose[3],'Timber')
                name=jamb_mark(g,gates[0],s)
        if not name:name=roof_mark(f,h,s)
        if not name:name=frame_mark(f,h,s)
        if not name:name=tower_details(f,h,s)
        if name:details[str(j)]=name
    return details
