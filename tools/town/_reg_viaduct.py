"""Reclaimed bridge steel, semaphore cottages and station arcade at Changqiao."""
from math import pi, tau, cos, sin, ceil
from random import Random
import architecture as site
from architecture import layer, quad, edges, along
from mesh import Frame, shade
import _reg_docklands as clocks

IRON='326956'
TEAL='448675'
GILT='e1ab63'
CREAM='f8ecd6'
INK='27494b'
RED='c85f49'
GLASS='86afbd'
arms={}
STUCK=10979
REPAIR=4549
CART=8049


def beam(f,a,b,r=.08,col=IRON):
    f.rod(a,b,r,col,n=6)


def lattice(f,w,h,step=2.4):
    n=max(1,round(w/step))
    for z in (0,h):
        f.b(0,0,z,w+.065,.093,.092,IRON)
    for i in range(n+1):
        x=w*(i/n-.5)
        f.b(x,0,h/2,.064,.066,h,TEAL)
        if i<n:beam(f,(x,0,h*(i%2)),(x+w/n,0,h*(1-i%2)),.053,TEAL)
        for v in (0,h):f.rod((x,.04,v),(x,.063,v),.037,GILT,n=6)


def canopy(f,w,reach,repaired=False):
    f.b(0,reach/2,0,w,reach,.084,IRON)
    f.b(0,reach-.035,-.06,w,.107,.152,TEAL)
    bays=max(1,round(w/2.6))
    for j in range(bays+1):
        x=(w-.15)*(j/bays-.5)
        f.b(x,reach/2,-.09,.062,reach,.115,IRON)
        beam(f,(x,.015,-.72),(x,reach*.86,-.1),.048,TEAL)
        f.b(x,.054,-.384,.105,.109,.744,IRON)
        f.rod((x,.096,-.677),(x,.132,-.677),.031,GILT)
    n=round(w/.298)
    for j in range(n):
        x=w*(j/n-.5)
        t=w/n
        col='fff8ed' if repaired and .25<j/n<.79 else 'e7d7af'
        f.q((x,reach,0),(x+t,reach,0),(x+t,reach,-.16),(x,reach,-.16),col)
        f.tri((x,reach,-.159),(x+t,reach,-.159),(x+t/2,reach,-.285),col)


def span(f,w,d):
    # Diagram in the plane of the arch. The abutments sit on platforms;
    # train clearance under the lower girder stays open throughout.
    f.b(0,0,7.12,w,d,.69,INK,True)
    for y in (-11.7,5.3,17.1):
        for x in (-11.2,11.2):
            f.b(x,y,3.26,.93,1.16,7.47,IRON,True)
            f.b(x,y,.49,1.4,1.56,1.12,'aa9988')
            for sign in (-1,1):beam(f,(x,y,4.55),(x,y+sign*3.2,6.94),.288,TEAL)
    def high(y):return 21.74-8.67*(y/(d/2))**2
    for j in range(32):
        a,b=d*(j/32-.5),d*((j+1)/32-.5)
        u,v=high(a),high(b)
        f.q((-w/2,a,u),(w/2,a,u),(w/2,b,v),(-w/2,b,v),shade(RED,1-.024*(j%2)))
        beam(f,(-w/2,a,u),(w/2,a,u),.105,'8e4034')
        for sign in (-1,1):
            x=sign*w/2
            glass=layer(f,'StationPane')
            glass.q((x,a,7.4),(x,b,7.4),(x,b,v),(x,a,u),GLASS)
            beam(f,(x,a,u),(x,b,v),.298,TEAL)
            f.b(x,a,(u+7.2)/2,.31,.11 if j%2 else .264,u-7.2,IRON)
            if j%2==0:
                y=a+d/16*(1 if j<16 else 0)
                beam(f,(x,a+a+d/16-y,7.38),(x,y,high(y)),.183,IRON)
                for z in (7.38,u-.18):
                    f.b(x,a,z,.42,.741,.602,TEAL)
                    f.rod((x,a,z),(x+.238*sign,a,z),.099,GILT)
    for sign in (-1,1):
        x=sign*w/2
        for z in (7.49,10.19,12.65):
            f.b(x,0,z,.49,d,.23 if z!=7.49 else .54,IRON)
        y=sign*d/2
        layer(f,'StationPane').b(0,y,10.23,w,.095,5.67,GLASS)
        for j in range(13):f.b(w*(j/12-.5),y,10.23,.148,.272,5.82,IRON)
        for z in (7.54,10.15,13.03):f.b(0,y,z,w+.16,.308,.231,TEAL)


def ticket_hall(f):
    for x,w,d,h in ((0,24,24,12.45),(-25.5,27,17,6.45),(25.5,27,17,6.45)):
        q=f.sub(x,1.5 if not x else 0)
        q.b(0,0,.115,w,d,.92,'b6aaa0',True)
        layer(q,'StationPane').b(0,0,h/2+.1,w-.08,d-.08,h-.2,'81a6af',True)
        for face in (0,pi,pi/2,-pi/2):
            u,v=(w,d) if face in (0,pi) else (d,w)
            s=q.sub(0,0,0,face).sub(0,v/2)
            for j in range(round(u/1.5)+1):
                px=u*(j/round(u/1.5)-.5)
                s.b(px,0,h/2,.149,.188,h,IRON)
                if j%3==0:s.b(px,.02,.56,.315,.302,1.23,'c5ac85')
            for z in (3.41,h-.24,h*.68):
                s.b(0,0,z,u,.231,.151,TEAL)
        s=q.sub(0,d/2)
        canopy(s.sub(0,0,3.83),w,2.02)
        if x==0:
            clocks._face(s.sub(0,.21,8.53))
            for j in range(-2,3):
                door=s.sub(j*3.0,.15)
                for side in (-1,1):
                    leaf=door.sub(.642*side,0)
                    leaf.b(0,0,1.55,1.265,.16,3.1,IRON)
                    layer(leaf,'StationPane').b(0,.105,1.834,1.086,.071,2.18,GLASS)
                    leaf.b(0,.15,1.65,1.146,.089,.095,TEAL)
                    leaf.b(-side*.424,.184,1.264,.041,.06,.517,GILT)
            s.b(0,.118,3.201,15.2,.318,.155,TEAL)
            for sign in (-1,1):
                x=12.45*sign
                q.tri((-12,12*sign,h),(12,12*sign,h),(0,12*sign,15.1),TEAL)
                q.q((0,-12.4,15.1),(0,12.4,15.1),(x,12.4,h),(x,-12.4,h),RED)
                for j in range(-12,13):beam(q,(0,j,15.1),(x,j,h),.05,'943f32')
                beam(q,(0,12.4,15.1),(x,12.4,h),.125,IRON)
        else:
            q.b(0,0,h,w+.66,d+.61,.25,RED)
        q.b(0,0,h-.18,w+.5,d+.36,.19,IRON)
        if x:
            for sign in (-1,1):q.b(0,sign*d*.5,.447,w,.242,.314,'ae9176')


def platform(f,w,d,h,top):
    if d>w:f=f.sub(0,0,0,pi/2);w,d=d,w
    h=max(3.1,h)
    n=ceil(w/6.5)
    for j in range(n):
        x=w*((j+.5)/n-.5)
        for sign in (-1,1):
            # Deep rafters and longitudinal battens make the soffit legible in shade.
            beam(f,(x,0,top-.07),(x,sign*d/2,h-.06),.106,TEAL)
            beam(f,(x,0,h-.92),(x+sign*1.41,0,h),.073,TEAL)
            f.b(x,sign*d*.42,h-.05,.162,.14,.16,GILT)
        if w>70 and j%3==0:
            bench=f.sub(x+2.52,0)
            for sign in (-1,1):
                for s in range(4):
                    bench.b(0,sign*(.112+.125*s),.462,2.73,.112,.062,('ad623b','c58049')[s%2])
                for s in range(3):
                    bench.b(0,sign*.062,.611+s*.143,2.73,.064,.127,'a2633c')
                for t in (-1,1):
                    beam(bench,(t*1.11,sign*.39,0),(t*1.11,sign*.018,.972),.059,IRON)
                    beam(bench,(t*1.11,sign*.51,.4),(t*1.11,0,.4),.044,TEAL)
        f.b(x,0,h/2-.17,.184,.226,h+.55,IRON,True)
        f.b(x,0,.32,.327,.43,.684,'aa9982')
        for side in (-1,1):beam(f,(x,0,h-1.04),(x,d*.425*side,h+.04),.088,TEAL)
        layer(f,'PorchLight').b(x+.5,0,h-.13,.71,.19,.114,CREAM)
    for sign in (-1,1):
        y=d*.5*sign
        f.q((-w/2,y,h),(w/2,y,h),(w/2,0,top),(-w/2,0,top),'b6624b')
        f.b(0,y,h,w,.144,.218,'923e33')
        for l in range(1,5):
            u=l/5
            f.b(0,y*u,top*(1-u)+h*u-.122,w,.113,.108,'a56a4c')
        for l in range(ceil(w/.92)):
            x=l*.92-w/2
            beam(f,(x,y,h+.021),(x,0,top+.021),.027,'a14633')
        for j in range(n+1):
            x=w*(j/n-.5)
            beam(f,(x,y,h),(x,0,top),.079,IRON)
    f.b(0,0,h,w,.25,.28,IRON)
    f.b(0,0,top,w,.16,.134,'a54834')


def semaphore(f,k):
    f.b(0,0,.21,.19,.21,.48,INK)
    f.rod((0,0,0),(0,0,1.97),.067,IRON,.055)
    f.ball(0,0,1.96,.091,GILT)
    p=f.sub(0,.112,1.61,key='Semaphore')
    x,y,h=p.at(0,0)
    arms[k]=[x,h,y,-p.s,0,p.c,17.14+((k*31)%109)/65,k==STUCK]
    p.b(-.49,0,0,1.23,.08,.209,'9c5232' if k==STUCK else 'dd4a3a')
    p.b(-.871,0,0,.142,.089,.212,CREAM)
    p.rod((0,-.119,0),(0,.091,0),.115,INK,n=10)
    p.rod((0,.09,0),(0,.113,0),.064,GILT)


def roof(f,w,d,h,H,c,wall,gable):
    a=w/2
    b=d/2
    if gable:
        for side in (-1,1):
            y=side*b
            f.tri((-a,y,h),(a,y,h),(0,y,H),wall)
            f.b(0,y,h+.052,w,.136,.123,TEAL)
            for s in (-1,1):
                beam(f,(s*a,y,h),(0,y,H),.116,IRON)
                beam(f,(s*a*.49,y,h+(H-h)*.51),(0,y,h),.082,TEAL)
            f.b(0,y,(h+H)/2,.127,.145,H-h,IRON)
            x=side*(a+.18)
            f.q((0,-b-.23,H),(0,b+.23,H),(x,b+.23,h),(x,-b-.23,h),c)
            f.b(x,0,h-.056,.125,d+.52,.199,'8b493e')
            for j in range(ceil(d/.88)+1):
                u=(d+.46)*(j/ceil(d/.88)-.5)
                beam(f,(0,u,H),(x,u,h),.039,shade(c,.8))
        f.b(0,0,H,.156,d+.5,.117,shade(c,1.07))
    else:
        for side in (-1,1):
            x=a*side
            f.tri((x,-b,h),(x,b,h),(x,b,H),wall)
            if side==1:f.b(0,b,(h+H)/2,w,.09,H-h,wall)
            beam(f,(x,-b-.23,h),(x,b+.23,H),.108,IRON)
            f.b(0,side*(b+.23),(H if side==1 else h)-.048,w+.35,.141,.18,'98483a')
        f.q((-a-.13,-b-.23,h),(a+.13,-b-.23,h),(a+.13,b+.23,H),(-a-.13,b+.23,H),c)
        for j in range(ceil(w/.76)+1):
            x=w*(j/ceil(w/.76)-.5)
            beam(f,(x,-b-.23,h),(x,b+.23,H),.036,shade(c,.79))


def twin(f,x):
    q=f.sub(x,.18,2.06)
    q.b(0,-.07,0,.095,.25,.082,IRON)
    for s in (-1,1):
        q.b(.095*s,0,0,.195,.185,.32,INK)
        r=q.sub(.095*s,.08)
        layer(r,'PorchLight').rod((0,0,0),(0,.053,0),.074,CREAM,n=10)
        r.b(0,.04,.096,.179,.129,.032,TEAL)


def workshop(f,w,d,h,H):
    count=ceil(d/5.8)
    for i in range(count):
        b=-d/2+i*d/count
        e=b+d/count
        f.q((-w/2,b,H),(w/2,b,H),(w/2,e,h),(-w/2,e,h),RED)
        layer(f,'StationPane').b(0,b,(H+h)/2,w,.093,H-h,GLASS)
        for j in range(ceil(w/1.86)+1):
            x=w*(j/ceil(w/1.86)-.5)
            beam(f,(x,b,H),(x,e,h),.06,IRON)
            f.b(x,b,(H+h)/2,.097,.14,H-h,TEAL)
        for x in (-w/2,w/2):f.tri((x,b,h),(x,b,H),(x,e,h),TEAL)


def street_house(p,g,info,levels,z):
    k=p['id']
    a=p['parts'][0]
    rng=Random(811*k)
    base,n,h,H,_=levels[k]
    trade=info['shop']
    home=p['kind']=='machiya'
    busy=p.get('street')=='接站大街'
    if home and p['place']=='长桥镇':
        import reg_homes
        n=rng.choices([1,2,3],[1,7,2] if busy else [4,5,1])[0]
        h=3.23+(n-1)*2.84
        gable=rng.random()<.335
        H=h+(min(2.72,a['w']*.267) if gable else rng.uniform(.75,1.38))
        reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_floors=1,floors=n,survey_height=levels[k][3],height=round(H,3))
    else:gable=True
    front=info['f']
    wall=rng.choice(['f6e8cf','f6e8cf','e9dccb','cfdad0','f6e8cf','e9dccb','80604f'])
    tone=rng.choice(['cf6a54','da806a','b45c4c'])
    for edge in edges(g):
        L=edge.length
        q=along(edge,base,'Timber' if wall=='80604f' else 'Walls')
        main=edge==info['edge']
        low=min(-.41,min(z(*q.at(t,0)[:2])-base for t in (0,L*.5,L))-.16)
        quad(layer(q,'Stone'),L/2,0,low/2,L,-low,'b3a9a2',True)
        quad(q,L/2,0,h/2,L,h,wall,True)
        quad(layer(q,'Stone'),L/2,.014,.196,L,.392,'b9af9f')
        if wall=='80604f':
            for j in range(1,int(h/.25)):quad(q,L/2,.019,j*.25,L,.014,'573e35')
        for x in (.049,L-.049):q.b(x,.031,h/2,.093,.108,h,'796651' if wall=='80604f' else 'c8bca9')
        slots=[(.23,L-.23)]
        for l,r,aux in info['reserved'].get(edge,()):
            slots=site.cut(slots,l-.055,r+.055)
            if aux:
                typ,x,w=aux
                door=-info['left'] if main else -10
                if typ=='gdoor':site.folding_gate(q,x,w,door,info['width'])
                else:
                    site.door(q.sub(x,0),w,IRON)
                    site.landing(q.sub(x,0),w,z,back=True)
        for floor in range(n):
            if floor:
                quad(q,L/2,.038,3.17+(floor-1)*2.84,L,.095,'ab9679')
                slots=[(.24,L-.24)]
            for l,r in slots:
                if r-l<.96:continue
                panes=max(1,round((r-l)/(2.42 if main else 3.64)))
                for j in range(panes):
                    x=l+(j+.5)*(r-l)/panes
                    shop=main and not floor and trade
                    u=min((r-l)/panes-.28,2.33 if shop else 1.35)
                    site.window(q,x,1.57+floor*2.84,u,1.83 if shop else 1.27,IRON,CREAM if not shop else IRON,GLASS,int(main))
        if main and home and n>1 and k%4:
            q.b(L/2,.41,3.15,L-.28,.88,.149,INK)
            lattice(q.sub(L/2,.823,3.21),L-.37,.865,1.37)
            for x in (.181,L-.181):lattice(q.sub(x,.434,3.21,pi/2),.78,.865)
        if main and trade and k!=2371:
            canopy(q.sub(L/2,0,2.969),L-.15,1.49,k==REPAIR)
    site.door(front,info['width'],info['color'],info['width']>2.4)
    site.landing(front,info['width'],z,trade)
    twin(front,info['width']*.5+.193)
    for j,v in enumerate(p['parts']):
        q=Frame(v['x'],v['y'],base,v['angle'],'Iron')
        w,d=v['w'],v['d']
        if k==2371:
            q.b(0,0,3.25,22,9,.213,'1f463a')
            layer(q,'Windows').b(0,0,3.55,20,3,.434,GLASS)
            for i in range(-10,11):q.b(i,0,3.58,.087,3.04,.464,IRON)
            for side in (-1,1):
                layer(q,'Windows').b(0,5.325*side,3.09,22,1.65,.08,GLASS)
                for i in range(-10,11,2):q.b(i,5.32*side,3.044,.083,1.74,.133,IRON)
            dial(front.sub(0,.19,3.57))
        elif k in (1993,2407,13332):
            workshop(q,w,d,h,H)
            if k==2407 and not j:
                for side in (-1,1):
                    for x in (-6.4,6.4):
                        gate=q.sub(x,d/2*side,0,0 if side>0 else pi)
                        gate.b(0,.145,2.13,4.68,.22,4.28,IRON)
                        for l in range(21):
                            gate.b(0,.29,.107+l*.197,4.31,.092,.18,'ae4836' if l!=14 else INK)
                        for l in range(-3,4):
                            layer(gate,'Windows').b(l*.57,.36,2.811,.45,.061,.26,GLASS)
                        gate.b(0,.26,4.32,4.87,.44,.28,TEAL)
            if k==2407 and j:
                for x in range(-2,3):q.b(x,0,H+.104,.94,2.27,.095,'324867')
        else:
            if abs(cos(front.a-q.a))<.707:q=q.sub(0,0,0,pi/2);w,d=d,w
            if cos(front.a-q.a)<0:q=q.sub(0,0,0,pi)
            roof(q,w,d,h,H if not j else h+.66,tone,wall,gable)
            if home and j==0 and (k%5 or k==STUCK):semaphore(q.sub(0,d*.42,H-.18),k)
    if k==CART:
        flower_cart(front.sub(-2.19,.62,0))
    elif home or k==2371:
        for idx,(l,r) in enumerate(info['bays']):
            x=(l+r)*.5
            if not site.free(front,x,.48,k) or r-l<1.01:continue
            if k==2371 or trade and p.get('street')=='行李街' and (k+idx)%3:
                baggage(front.sub(x,.426,0),rng,k==2371)
            elif (k+idx)%3==0 or busy:
                planter(front.sub(x,.193,.647 if trade else .889),min(1.35,r-l-.06),rng)
            if trade and r-l>1.31:
                f=front.sub(x,.046,2.382)
                for col in range(7):
                    f.b((col-3)*.159,.094,0,.14,.103,.048,IRON)
                f.b(0,.074,.063,1.24,.176,.091,shade(TEAL,1.09))



def dial(f):
    f.rod((0,0,0),(0,.12,0),.726,INK,n=36)
    layer(f,'PorchLight').rod((0,.12,0),(0,.151,0),.642,CREAM,n=36)
    for i in range(12):
        x,y=cos(i*pi/6),sin(i*pi/6)
        beam(f,(x*.51,.157,y*.51),(x*.593,.157,y*.593),.019,IRON)
    x,y,z=f.at(0,.182)
    clocks.clocks.append([x,z,y,-f.s,0,f.c])
    for key,l in [('HourHand',.341),('MinuteHand',.493)]:
        q=layer(f,key)
        quad(q,0,.183,l*.386,.066,l*.772,INK)
        q.tri((-.033,.183,l*.772),(.033,.183,l*.772),(0,.183,l),INK)


def planter(f,w,rng):
    f.b(0,0,-.067,w,.277,.169,'94533a')
    f.b(0,0,.014,w+.055,.32,.044,'c3774b')
    f.b(0,0,.04,w-.074,.25,.018,'56342a')
    col=rng.choice(('f09c72','eee6af','f5ca61','d68793'))
    for j in range(7):
        x=(j-3)*(w-.178)/6
        y=rng.uniform(-.07,.07)
        h=rng.uniform(.083,.2)
        f.ball(x,y,h,.127,rng.choice(('719858','517643','91a445')),1,.86,5)
        for a in range(2):
            f.ball(x+.077*sin(j+a),y+.09*cos(j+a),h+.096-.087*a,.052,col,1,.72,5)


def baggage(f,rng,meals):
    if meals:
        f.b(0,0,.718,1.18,.586,.09,'a86c42')
        for x in (-.46,.46):f.b(x,0,.349,.094,.48,.69,IRON)
        for x in (-.31,.14,.342):
            f.rod((x,0,.77),(x,0,.931),.095,'fff8dc',.061,n=12)
            f.rod((x,0,.928),(x,0,1.002),.049,TEAL)
        return
    for j in range(rng.randint(1,3)):
        s=f.sub(0,0,.17+j*.31,rng.uniform(-.134,.134))
        w=.86-.128*j
        s.b(0,0,0,w,.51,.292,rng.choice(('a25b35','705041','508279','b57641')))
        for x in (-w*.31,w*.31):s.b(x,0,0,.053,.522,.306,'533635')
        s.b(0,.262,0,.17,.064,.036,GILT)
        for x in (-w*.4,w*.4):s.b(x,.258,.011,.056,.044,.058,GILT)


def flower_cart(f):
    f.b(0,0,.517,1.22,.622,.135,'876043')
    f.rod((-.398,-.34,.264),(-.398,.34,.264),.042,INK,n=12)
    f.rod((-.398,.26,.264),(-.398,.34,.264),.23,INK,n=20)
    f.rod((-.398,.34,.264),(-.398,.351,.264),.181,'815137',n=20)
    for i in range(8):
        t=tau*i/8
        beam(f,(-.398,.367,.264),(-.398+.18*cos(t),.367,.264+.18*sin(t)),.016,GILT)
    f.rod((-.398,.35,.264),(-.398,.401,.264),.051,TEAL,n=12)
    for y in (-.241,.241):
        beam(f,(.49,y,.503),(.836,y,.689),.029,IRON)
        beam(f,(.832,y,.687),(1.07,y,.687),.037,'895035')
    f.b(.41,0,.208,.38,.51,.475,'9d7653')
    for y in (-.303,.303):
        f.b(0,y,.62,1.22,.056,.168,'92563c')
        for x in (-.466,.466):
            f.b(x,y,.62,.058,.079,.211,TEAL)
    for j in range(4):
        x=j*.282-.421
        f.rod((x,0,.561),(x,0,.84),.122,'a3503c',.152)
        f.ball(x,0,.881,.192,'618448',1.,.68)
        for m in range(9):
            a=tau*m/9+j
            u,v=.243*cos(a),.192*sin(a)
            f.tri((x,0,.922),(x+u*.46-v*.36,v*.46+u*.36,1.032),(x+u,v,.889+.128*sin(a*4)),('84a753','afc260','669754')[m%3])
        for t in range(6):
            f.ball(x+.126*sin(t),.128*cos(t),.957,.063,('f8dab4','ff9270','ffe594')[j%3])


def build(p,g,levels,z,info):
    k=p['id']
    a=p['parts'][0]
    b,n,h,H,_=levels[k]
    f=Frame(a['x'],a['y'],b,a['angle'],'Iron')
    if k==409:return span(f,a['w'],a['d'])
    if k==410:return ticket_hall(f)
    if p['kind']=='canopy':return platform(f,a['w'],a['d'],h,H)
    if p['kind'] in ('pdeck','shed','silo','temple','barn'):return site.build(p,g,levels,z)
    street_house(p,g,info,levels,z)


def fixture(k,f):
    if k in ('sr_train','solar'):return True  # The diner is attached to its own building.
    if k=='rb_20':
        lattice(f.sub(0,0,.35),5,1.78)
        for x in (-2.22,2.22):f.b(x,0,.11,.6,.93,.62,'aa9786')
    elif k=='landstage':
        for i in range(38):f.b((i-18.5)*.30,0,.124,.293,7.4,.33,'997353',True)
        for i in (-5.4,0,5.4):
            for j in (-3.5,3.5):f.rod((i,j,-1.8),(i,j,.83),.147,INK)
    elif k=='cont_y':
        f.b(0,0,1.28,6.,2.42,2.58,'c68e41',True)
        for s in (-1,1):
            for j in range(21):f.b((j-10)*.29,s*1.209,1.32,.079,.068,2.433,'dda451')
    elif k in ('cctv','sospole'):
        f.rod((0,0,-.44),(0,0,2.9),.081,INK)
        if k=='cctv':
            f.b(0,.184,2.94,.26,.56,.198,CREAM)
            f.rod((0,.454,2.94),(0,.52,2.94),.073,INK)
        else:
            f.b(0,.057,1.27,.41,.34,.85,'e98344')
            f.b(0,.237,1.42,.27,.025,.217,INK)
            layer(f,'PorchLight').ball(0,0,2.9,.13,'ffd383')
    else:return False
    return True


def siding(topo):
    # Short retired rails on grass west of the platform, outside active lines.
    x,y=21167,7536
    rng=Random(409)
    base=topo.z(x,y)
    class RestingRail(Frame):
        def at(self,a,b,z=0):
            u,v,h=super().at(a,b,z)
            return u,v,h+topo.z(u,v)-base
    f=RestingRail(x,y,base,.055,'Iron')
    for s in (-1,1):
        for i in range(-4,5):
            f.b(.75*i,.718*s,.163,.75,.12,.154,'77483d')
            f.b(.75*i,.718*s,.235,.75,.143,.035,'a26d52')
    for i in range(-4,5):
        f.b(.77*i,0,.011, .25,2.31,.18,'6b5941',rot=rng.uniform(-.052,.052))
    for i in range(102):
        a,b=rng.uniform(-3.2,3.2),rng.uniform(-1.21,1.21)
        z=-.019
        for j in range(4):
            f.tri((a-.032,b,z),(a+.052,b,z),(a+rng.uniform(-.16,.16),b+.11,z+rng.uniform(.19,.54)),rng.choice(('789251','909d4a','acc273')))
