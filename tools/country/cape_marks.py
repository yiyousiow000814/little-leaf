"""南角 household traces. All offsets refer to the surveyed house, never the map."""
from math import pi, sin, cos, hypot
from random import Random


def add(home):
    h = home.h
    role = h['行']
    rng = Random(h['编号'])
    floor = h['里面'][0]
    rooms = floor['房间']
    objects = [f for room in rooms for f in room['家具']]
    entry = h['外观']['门'][0]
    front = entry['中']
    windows = [w for w in h['外观']['窗'] if w['层']==1]
    wood, bronze, linen, dark = '925c37','c68b46','f4dfb4','3f4444'
    tint = rng.choice(['a74536','547e88','b77b31','638170'])
    u = v = a = 0.

    def frame(x,y,angle=0):
        nonlocal u,v,a
        u,v,a=x,y,angle

    def at(name):
        item = next(obj for obj in objects if obj['东西']==name)
        x,y,X,Y=item['范围']
        frame((x+X)/2,(y+Y)/2,{'后':pi,'前':0,'左':-pi/2,'右':pi/2}[item['背靠']])
        return item['高']

    def point(x,y,z):
        return u+x*cos(a)-y*sin(a), v+x*sin(a)+y*cos(a), z

    def b(x,y,z,w,d,t,color,kind=0,style=0,angle=0):
        home.box(*point(x,y,z),w,d,t,color,style,kind=kind,ang=a+angle)

    def r(p,q,radius,color):
        home.rod(point(*p),point(*q),radius,color)

    def loop(x,y,z,w,t,c,vertical=False,radius=.005):
        pts=[]
        for j in range(13):
            f=j*pi/6
            pts.append((x+w*cos(f), y+(not vertical)*t*sin(f), z+vertical*t*sin(f)))
        for p,q in zip(pts,pts[1:]):
            r(p,q,radius,c)

    def sill(w):
        x,y,X,Y=-h['宽']/2,0,h['宽']/2,h['深']
        if w.get('块'):
            x,y,X,Y=h['旁边的块'][w['块']-1]['范围']
        m=w['中']
        return {'S':(m,y+.4,0),'N':(m,Y-.4,pi),'W':(x+.4,m,-pi/2),'E':(X-.4,m,pi/2)}[w['面']]

    # Reserve clear perimeter fragments; no props in a door swing or through a cabinet.
    used=[]
    doors=[(front,.4)]+[(d['中'],d['在']) if d['向']=='u' else (d['在'],d['中']) for d in floor['内门']]
    def spot(width,target=None,wall=False):
        opts=[]
        pad=width/2+.03
        for room in rooms:
            if room['类'] in ('bath','wc'):continue
            x,y,X,Y=room['范围']
            for i,(sx,sy,L) in enumerate([(x,y,X-x),(X,y,Y-y),(X,Y,X-x),(x,Y,Y-y)]):
                ang=i*pi/2
                depth=0 if wall else pad
                for j in range(int((L-2*pad)*10)+1):
                    dist=pad+j*.1
                    cx=sx+dist*cos(ang)-depth*sin(ang)
                    cy=sy+dist*sin(ang)+depth*cos(ang)
                    if any(hypot(cx-p,cy-q)<.66+pad for p,q in doors):continue
                    if wall and any(hypot(cx-p,cy-q)<w['宽']/2+pad+.04 for w in windows for p,q,_ in [sill(w)]):continue
                    if any(hypot(cx-p,cy-q)<pad+t for p,q,t in used):continue
                    if any(l-pad<cx<R+pad and f-pad<cy<B+pad and (not wall or obj['高']>1.10)
                           for obj in objects for l,f,R,B in [obj['范围']]):continue
                    score=hypot(cx-target[0],cy-target[1]) if target else min(dist,L-dist)
                    opts.append((score,cx,cy,ang))
        _,x,y,ang=min(opts)
        frame(x,y,ang)
        used.append((x,y,pad))

    def shoe_pair(boot=False):
        for x in (-.087,.087):
            dy=rng.uniform(-.04,.04)
            b(x,dy,.038,.143,.295,.072,'54342b',3)
            b(x,dy+.05,.073,.137,.176,.101,'8c5430',3)
            height=.29 if boot else .113
            b(x,dy-.057,.045+height/2,.13,.148,height,'70402c',1)
            b(x,dy-.057,.046+height,.10,.117,.005,'452c27',1)

    if role in ('ticket','sailor'):
        spot(.42,(front,1),True)
        for offset,size,c in [(0,.198,wood),(.036,.182,bronze),(.058,.159,linen)]:
            r((0,offset,1.62),(0,offset+.037,1.62),size,c)
        for i in range(12):
            x,z=sin(i*pi/6),cos(i*pi/6)
            r((x*.129,.098,1.62+z*.129),(x*.145,.098,1.62+z*.145),.004,dark)
        r((0,.1,1.62),(.105,.1,1.68),.009,dark)
        if role=='ticket':
            r((0,.1,1.62),(-.03,.1,1.53),.011,dark)
            at('旧售票柜和票夹')
            b(.24,.31,.714,.41,.22,.027,wood)
            b(.24,.414,.757,.425,.024,.101,wood)
            b(.24,.435,.762,.054,.044,.04,bronze,3)
            for i in range(10):
                b(.24,.323,.733+i*.009,.155,.10,.008,linen if i%2 else 'd9a675',angle=rng.uniform(-.12,.12))
        else:
            for i in range(3):
                r((-.075,.101,1.63+i*.01),(-.032,.101,1.692+i*.008),.002,'fff6d8')
            at('双人床')
            spot(.37,(u,v))
            frame(u,v,pi)
            shoe_pair(True)
    elif role=='ferry':
        spot(.45,(front,.4))
        b(0,0,.15,.409,.236,.3,tint,3,4)
        for x in (-.12,.12):
            b(x,.104,.168,.036,.027,.207,wood)
            b(x,.122,.15,.043,.012,.033,bronze)
        loop(0,0,.303,.113,.078,wood,True,.014)
        wx,wy,_=sill(windows[0])
        spot(.58,(wx,wy))
        frame(u,v,a+pi)
        b(0,0,.43,.49,.46,.072,wood)
        b(0,-.201,.771,.45,.042,.19,tint)
        for x in (-.204,.204):
            for dy in (-.2,.2):
                r((x,dy,0),(x,dy,.87 if dy<0 else .62),.025,wood)
            r((x,-.21,.62),(x,.21,.62),.026,'d7a162')
    elif role=='oil':
        at('缝纫台')
        frame(*point(-.73,0,0)[:2],a)
        for i in (-1,1):
            loop(.364+.035*i,.117,.769,.032,.04,dark)
            r((.364+.031*i,.09,.771),(.364-.048*i,-.109,.77),.009,'a0a69e')
        r((.4,.151,.769),(.44,.246,.766),.009,'bf382b')
        r((.44,.246,.766),(.43,.294,.633),.009,'bf382b')
        spot(.54)
        b(0,0,.031,.423,.408,.062,wood,1)
        r((0,0,0),(0,0,1.554),.034,wood)
        for x,z,w,d,t in [(0,1.146,.362,.246,.553),(0,1.32,.492,.219,.185),(0,1.612,.186,.186,.246)]:
            b(x,0,z,w,d,t,'c69259',3)
    elif role in ('widow','seaweed'):
        at('灶台和水槽')
        # The authored hob has two occupied burners. Use the neighbouring
        # prep surface, between the sink and the hob, at +0.89 m.
        frame(*point(-.49,0,0)[:2],a)
        b(.52,0,1.014,.378,.378,.251,'53686a',1)
        b(.52,0,1.144,.402,.402,.034,'829e9a',1)
        b(.52,0,1.176,.084,.084,.046,wood,1)
        for s in (-1,1):
            r((.52+s*.169,0,1.093),(.52+s*.258,0,1.093),.024,dark)
        if role=='widow':
            spot(.61,(front,.4),True)
            b(0,.02,1.554,.57,.04,.237,wood)
            for i,c in enumerate(['bd4e44','7da05c','6fa0b0','eec374']):
                x=-.195+.13*i
                r((x,.03,1.603),(x,.098,1.603),.011,bronze)
                loop(x,.078,1.562,.022,.053,c,True)
                r((x,.08,1.533),(x+.012,.08,1.431),.011,bronze)
                b(x+.022,.08,1.443,.041,.013,.022,bronze)
        else:
            b(.41,.07,1.161,.076,.049,.006,'506a68',3)
            spot(.41,(front,.4))
            for x in (-.09,.09):
                r((x,0,0),(x,0,.535),.024,wood)
                b(x,0,.416,.147,.16,.298,'3b615c',1)
                b(x,.069,.533,.144,.276,.115,'49665e',3)
                b(x,.034,.012,.102,.074,.006,'91b3ad',3)
                b(x,.063,.111,.014,.014,.029,'8bb8c8',3)
    elif role=='float':
        w=windows[0]
        frame(*sill(w))
        z=w['底']
        b(0,.073,z,.846,.234,.042,wood)
        for x,d,c in [(-.32,.127,'5b988a'),(-.152,.158,'649dad'),(.074,.242,'68b9bf'),(.291,.126,'4b9f8e')]:
            b(x,.083,z+.021+d/2,d,d,d,c,3,5)
            b(x-.022,.083+d*.414,z+.021+d*.729,.017,.018,.024,'e8f3db',3)
        b(.074,.083,z+.139,.245,.245,.011,'387f99',1)
    elif role=='couple':
        spot(.69,(front,1.6),True)
        for i,c in enumerate(('c68667','82a790','88a6bb')):
            b((i-1)*.207,.004,1.51,.168,.01,.18+.046*i,c,style=5)
        frame(*sill(windows[0]))
        for j in range(5):
            b(.1,.026,windows[0]['底']+.056+j*.013,.33,.096,.013,linen if j%2 else 'bda882',style=6,angle=.05*j)
    elif role=='smoke':
        porch=h['外观'].get('玻璃门廊')
        side=-1 if porch and porch['门']['面']=='E' else 1
        frame(front+.768*side,-.022,pi)
        r((0,0,1.759),(0,.16,1.759),.018,wood)
        b(0,.109,1.272,.313,.134,.883,'515961',3,4)
        for i in (-1,1):
            r((0,.109,1.681),(.156*i,.109,1.522),.081,'515961')
            r((.156*i,.109,1.522),(.185*i,.109,1.103),.058,'515961')
        at('劈好的果木和小斧')
        b(-.21,.055,1.223,.88,.42,.046,wood)
        for j,c in enumerate(['8c4d3c','a87945','684b36']):
            for i in range(j+1):
                x=-.5+.285*j+(i-j/2)*.084
                r((x,-.117,1.288),(x,.228,1.288),.042,c)
                r((x,.228,1.288),(x,.23,1.288),.035,'d9ad74')
    elif role=='teacher':
        at('写字桌')
        for i in range(4):
            b(-.288,.128,.762+i*.024,.21,.273,.024,linen if i%2 else tint,style=6,angle=.055*i)
        b(-.288,.128,.877,.157,.12,.076,'817f77',3,1)
        for j in range(9):
            b(front+entry['宽']/2+.036,.434,.816+j*.094,.046+.024*(j%2),.019,.008,'805238')
    elif role=='ice':
        at('小铁炉')
        r((-.261,-.249,1.598),(-.261,.135,1.598),.016,wood)
        r((.261,-.249,1.598),(.261,.135,1.598),.016,wood)
        r((-.261,.135,1.598),(.261,.135,1.598),.011,bronze)
        for i in range(4):
            x=(i-1.5)*.128
            c='344b56' if i<2 else '91aab1'
            b(x,.136,1.552,.086,.042,.112,c,style=4)
            b(x,.136,1.466,.095,.049,.153,c,3,4)
            b(x+.047,.136,1.479,.038,.032,.073,c,3,4)
        spot(.34,(front,.4))
        frame(u,v,pi)
        shoe_pair()
    elif role=='boat':
        spot(.932,None,True)
        b(0,.024,1.67,.905,.054,.093,wood)
        for j in range(7):
            x=(j-3)*.121
            size=.375-j*.031
            b(x,.082,1.674-size/2,.09,.076,size,'c58f5b')
            b(x,.139,1.687-size/2,.064,.053,.076,dark)
            r((x,.048,1.68),(x,.135,1.68),.012,bronze)
        spot(.49)
        for i in range(26):
            b(rng.uniform(-.17,.17),rng.uniform(-.17,.17),.008,.094,.024,.011,
              rng.choice(['c6874a','d3ab71','e8c79b']),angle=rng.uniform(-1,1))
    elif role in ('fish','net'):
        if role=='fish':
            spot(.91,(front,.4),True)
            b(0,.018,1.781,.904,.036,.08,wood)
            for j,c in enumerate(('618081','b57c47','b54e39')):
                x=(j-1)*.294
                length=.413 if j==2 else .684
                loop(x,.05,1.666,.075,.128,c,True,.012)
                b(x,.05,1.55-length/2,.191 if j==2 else .274,.038,length,c,style=4)
                b(x,.078,1.34,.151,.022,.12,linen,style=4)
            seat=.51
            if any(f['东西']=='藤椅' for f in objects):
                at('藤椅')
            else:
                seat=.475
                spot(.557)
                b(0,0,.429,.47,.455,.093,wood)
                for x in (-.192,.192):
                    for y in (-.19,.19):
                        r((x,y,0),(x,y,.43),.032,wood)
            for j in range(21):
                f=j*.299
                b(.151*cos(f),.11*sin(f),seat+.003,.036,.009,.006,'e7cc97',angle=f+1.35)
        else:
            at('藤椅')
            for j in range(6):
                x=(j-2.5)*.085
                loop(x,-.303,.896,.023,.103,linen,True)
                b(x,-.275,.687,.054,.033,.246,'dba765' if j==3 else wood,3)
                b(x,-.253,.687,.047,.022,.049,tint,style=4)
            spot(.42,(u,v))
            for j in range(4):
                loop(j*.036-.058,j*.017,.007,.117,.093-j*.018,linen if j%2 else wood)
    elif role=='goat':
        # The exterior door itself carries the impact. Keep scratches on the sill.
        for j in range(3):
            b(front-.18+j*.041,.423,.009,.024,.047,.005,'a4754b',angle=-.31)
        at('搅奶油的木桶和奶酪架')
        b(-.248,0,1.751,.315,.315,.102,'e2b456',1)
        b(-.244,.033,1.843,.187,.159,.096,'7c7976',3,1)
    elif role=='light':
        w=next((w for w in windows if '卧' in w['间']),None)
        if not w:
            # Single-room keeper's cottage has a wall bed opposite a west window.
            w=max((w for w in windows if w['间']=='一间大屋'),key=lambda w:w['中'])
        frame(*sill(w))
        top=w['底']+w['高']+.09
        r((-w['宽']/2-.096,.106,top),(w['宽']/2+.096,.106,top),.019,bronze)
        for j in range(12):
            x=(j-5.5)*w['宽']/11
            b(x,.113+.047*(j%2),top/2+.128,w['宽']*.114,.059,top-.254,'365062' if j%2 else '42546f',style=4)
        spot(.416,(u,v),True)
        for j,c in enumerate(['f4ab8d','f4c996','f1dba4','a5c997','7eb6c8','a994c3']):
            r((-.145,.006,1.32+j*.026),(.14,.006,1.582+j*.026),.011,c)
    elif role=='ball':
        at('摔鱼浆的石盆和木台')
        b(.297,.273,1.008,.261,.126,.021,linen,style=4)
        b(.297,.329,.91,.261,.027,.211,linen,style=4)
        b(.297,.345,.839,.26,.013,.029,tint,style=4)
        at('圆几')
        # Tea and books already occupy the opposite half of the small table.
        frame(*point(-.09,.135,0)[:2],a)
        b(0,0,.547,.153,.153,.083,'638d9f',3,5)
        b(0,0,.571,.142,.142,.011,linen,1)
        for j in range(6):
            b(.045*cos(j*pi/3),.045*sin(j*pi/3),.591,.033,rng.uniform(.032,.042),
              rng.uniform(.031,.041),'f7dfc2',3,5,angle=j)
        b(0,0,.596,.041,.043,.045,'efd3af',3)
    else:
        raise ValueError((role,h['编号']))
    assert len(h['痕迹'])==2
    return 2
