"""Outdoor details for the villages around Little Leaf. Metres before survey scale."""
from math import sin,cos,pi,tau
from gardens import OAK, BARK, WHEAT, STONE, IRON, TIN, RED, MINT, CREAM, WATER, SOIL
from gardens import LEAVES, SIGNS, blade, flower, line, vessel, shade

WHITE = 'fff8e9'
BLUE = '7497a3'


def bird(f,rng,afloat,duck):
    if duck:
        f.scale *= .71
    colour = rng.choice(('fffcf2','faf7e6','eae7d9')) if not duck else '8a775a'
    foot = 'e18a36'
    if not afloat:
        for s in SIGNS:
            x = .063*s
            f.rod((0,s*.078,.32),(x,s*.077,.021),.024,foot,n=6)
            f.tri((x,.077*s,.026),(x+.141,.077*s-.064,.018),(x+.124,.077*s+.077,.013),foot)
        if rng.random()<.28:
            q = f.sub(-.59,.328,.019,rng.random()*tau)
            blade(q,0,.224,.024,.042,WHITE)
            q.rod((-.051,0,0),(.211,0,.015),.005,'c6bdaa',n=4)
    a = f.sub(0,0,.071 if afloat else .38)
    a.ball(0,0,0,.381,colour,.505,.554,9)
    for s in SIGNS:
        a.ball(-.062,.144*s,.02,.274,shade(colour,.92),.286,.483)
        for j in range(3):
            x = -.358+.032*j
            a.rod((-.166,.178*s,.093-j*.044),(x,.12*s,.14-j*.038),.05,colour,.019,6)
    a.rod((-.285,0,.083),(-.481,0,.18),.114,colour,.015,7)
    g = a.sub(.192,0,.042,rng.uniform(-.62,.62))
    h = .28 if duck else rng.uniform(.417,.647)
    neck = '3b6257' if duck else colour
    points = [(.014,0,.014),(.103,0,.26*h),(.104,0,h*.58),(.08,0,h*.86),(.126,0,h)]
    for i in range(4):
        g.rod(points[i],points[i+1],.113-.012*i,neck,.101-.012*i,8)
        g.ball(*points[i+1],.101-.012*i,neck,n=6)
    g.ball(.159,0,h,.119,neck,.832,.88,8)
    g.ball(.286,0,h-.027,.101,foot,.51,.311)
    for s in SIGNS:
        g.ball(.203,.089*s,h+.015,.016,'272b30',n=6)
        g.ball(.207,.101*s,h+.02,.005,WHITE,n=4)


def lilies(f,rng):
    for j in range(13):
        r = .712*(j**.5)
        a = j*2.399
        g = f.sub(r*cos(a),r*sin(a),.025+.003*j,rng.random()*tau)
        size = rng.uniform(.231,.427)
        shade_leaf = rng.choice(('608449','89a554','507d53','769b48'))
        for i in range(1,14):
            def edge(t):
                return size*cos(t*tau/14),size*sin(t*tau/14),.016+.008*sin(t*3)
            g.tri((0,0,0),edge(i),edge(i+1),shade(shade_leaf,1+.03*cos(i)))
        if j%4==0:
            for i in range(9):
                q = g.sub(0,0,.019,i*tau/9)
                q.ball(.088,0,.053,.109,WHITE if j else 'ffced4',.47,.46,5)
                blade(q,0,.108,.173,.043,'ffece0')
            g.ball(0,0,.092,.061,WHEAT,n=6)


def fruitbox(f,rng,region,basket):
    if basket:
        vessel(f,.365,.394,'ba8a4a',BARK)
        for i in range(4):
            f.rod((0,0,.069+i*.082),(0,0,.106+i*.082),.311+i*.017,'cc9f5b',n=14)
        line(f,[(.348*cos(pi*i/12),0,.383+.418*sin(pi*i/12)) for i in range(13)],.027,OAK)
    else:
        f.b(0,0,.038,1.,.98,.104,BARK)
        for s in SIGNS:
            for t in SIGNS:
                f.b(.445*s,.44*t,.311,.109,.111,.656,BARK)
            for i in range(4):
                f.b(0,.501*s,.109+.154*i,1.067,.064,.128,OAK)
                f.b(.513*s,0,.109+.154*i,.073,.956,.133,shade(OAK,.93))
            f.b(0,.543*s,.551,.312,.021,.048,BARK)
        if region not in (2,4):
            for j in range(5):
                f.b((j-2)*.211,0,.652,.204,1.063,.056,shade(OAK,rng.uniform(.89,1.07)))
            return
        f.b(0,0,.467,.977,.946,.119,SOIL)
    dye = rng.choice(('b9412b','cb522f','99ae43','e4b342'))
    for j in range(12 if basket else 19):
        r = .081*(j**.5) if basket else .095*(j**.5)
        x,y = r*cos(2.4*j),r*sin(2.4*j)
        h = (.5 if basket else .73)-.39*r
        f.ball(x,y,h,.092 if basket else .124,shade(dye,rng.uniform(.9,1.09)),1,1.11,6)
        if j%3==0:
            blade(f.sub(x,y,h+.081),j,.122,.065,.04,'58804b')


def hive(f,rng):
    for s in SIGNS:
        for t in SIGNS:
            f.b(.452*s,.395*t,.173,.112,.117,.56,BARK)
    f.b(0,0,.426,1.266,1.038,.088,OAK)
    dye = rng.choice(('e1b453','b2c999','ebe1bc','e7d9b3'))
    for i in range(3):
        h = .608+i*.292
        f.b(0,0,h,1.124,.916,.287,shade(dye,1-.055*i),True)
        f.b(0,.475,h+.054,.345,.055,.059,BARK)
        f.b(0,.497,h+.078,.382,.078,.038,OAK)
    f.b(0,.571,.46,.97,.388,.056,OAK)
    f.b(0,.465,.527,.715,.035,.062,'402f26')
    f.b(0,0,1.37,1.271,1.062,.088,BARK)
    f.b(0,0,1.441,1.423,1.196,.084,'a4a68f')
    f.b(.231,-.13,1.552,.39,.225,.147,STONE,rot=.15)


def orchard(f,k,rng,region,p):
    if k in ('goose','duck'):
        bird(f,rng,p.get('afloat',k=='duck' or region==7),k=='duck')
    elif k=='lily':
        lilies(f,rng)
    elif k=='reed':
        for j in range(27):
            a = j*2.399
            x,y = .131*j**.5*cos(a),.153*j**.5*sin(a)
            q = f.sub(x,y,f.grade(x,y)-.093,key='Shrubs')
            h = rng.uniform(.87,1.915)
            blade(q,a,.312,h,.048,rng.choice(LEAVES))
            if j%4==0:
                q.rod((0,0,0),(.171,0,h),.017,'a2ad58',n=4)
                q.rod((.17,0,h),(.23,0,h+.366),.061,'b28b49',.019,6)
    elif k in ('crate','basket'):
        fruitbox(f,rng,region,k=='basket')
    elif k=='hive':
        hive(f,rng)
    elif k=='feeder':
        f.b(0,0,.664,.125,.127,1.624,BARK)
        f.b(0,0,1.412,1.091,.913,.089,OAK)
        f.b(0,-.114,1.819,.658,.532,.755,CREAM)
        f.rod((0,.151,1.927),(0,.164,1.927),.125,IRON,n=12)
        f.rod((0,.151,1.721),(0,.44,1.721),.029,OAK)
        for s in SIGNS:
            for i in range(4):
                f.b(s*(i+.5)*.161,0,2.437-.077*i,.193,1.155,.092,'bc5d41')
            f.b(0,s*.449,1.509,1.051,.065,.115,OAK)
    elif k=='logs':
        for j in range(4):
            for i in range(6-j):
                y,z = (i-(5-j)/2)*.796,.337+j*.694
                l = rng.uniform(3.52,4.19)
                f.rod((-l,y,z),(l,y,z),.396,shade(BARK,rng.uniform(.8,1.09)),n=9)
                for s in SIGNS:
                    f.rod((s*(l-.007),y,z),(s*(l+.012),y,z),.336,'d6a56d',n=9)
                    f.rod((s*l,y,z),(s*(l+.016),y,z),.169,OAK,n=8)
    elif k=='seat_c':
        for s in SIGNS:
            for t in SIGNS:
                f.rod((s*.727,.288*t,-.052),(-s*.643,.288*t,.66),.035,OAK)
            f.rod((-.512,.286*s,.304),(-.832,.286*s,.968),.034,BARK)
        for j in range(8):
            for x,h,y,b in ((-.832,.962,-.291,.449),(-.291,.449,.66,.655)):
                f.q((x,j*.073-.292,h),(x,j*.073-.219,h),(y,j*.073-.219,b),(y,j*.073-.292,b),BLUE if j%2 else CREAM)
    elif k=='cloth_w':
        for s in SIGNS:
            x = 4.629*s
            f.rod((x,0,f.grade(x,0)-.127),(x,0,2.502),.071,OAK)
        f.rod((-4.641,0,2.387),(4.641,0,2.387),.017,BARK)
        for j in range(5):
            a = f.sub((j-2)*1.805,0,2.393)
            h = rng.uniform(1.341,1.951)
            def pt(i,t):
                return (i-6)*.136,t*.178*sin(i*1.68+j)+.216*t*t,-h*t+.036*sin(i+j)*t
            for i in range(12):
                for t,v in ((0,.47),(.47,.928),(.928,.955),(.955,1)):
                    a.q(pt(i,t),pt(i+1,t),pt(i+1,v),pt(i,v),'d4dfde' if t==.928 else WHITE)
            for s in SIGNS:
                a.b(.703*s,0,.002,.073,.067,.157,OAK)
    else:
        return False
    return True


def pottery(f,dye):
    rings = [(-.046,.233),(.133,.322),(.48,.416),(.746,.369),(.85,.224),(.943,.254)]
    for (z,r),(h,s) in zip(rings,rings[1:]):
        f.rod((0,0,z),(0,0,h),r,dye,s,12)
    f.rod((0,0,.916),(0,0,.978),.268,OAK,n=12)
    f.rod((0,0,.978),(0,0,.981),.219,SOIL,n=12)
    f.rod((0,0,.586),(0,0,.637),.411,CREAM,.398,12)


def orchard_yard(f,k,rng):
    if k=='pot':
        pottery(f,'b96c4b')
    elif k=='compost':
        for s in SIGNS:
            for i in range(4):
                f.b(2.29*s,0,.113+i*.213,.093,2.912,.174,BARK)
                f.b(0,1.41*s,.113+i*.213,4.511,.089,.174,OAK)
            for j in (-1,0,1):
                f.b(2.14*j,1.483*s,.412,.13,.151,1.262,BARK)
        for i in range(13):
            x,y = rng.uniform(-1.361,1.361),rng.uniform(-.722,.722)
            f.ball(x,y,.446,.862,shade(SOIL,rng.uniform(.71,1.04)),.723,rng.uniform(.56,1.06),7)
            for j in range(4):
                blade(f.sub(x,y,1.082),i+j*1.25,.361,.127,.114,rng.choice(LEAVES))
    elif k=='seesaw':
        for s in SIGNS:
            line(f,[(-.398,s*.29,-.087),(0,s*.29,.711),(.398,s*.29,-.087)],.081,MINT)
            a = f.sub(1.638*s,0,.738+.14*s)
            a.b(0,0,.055,.594,.538,.069,RED if s==1 else BLUE)
            line(a,[(-.328*s,j*.222,z) for j,z in [(-1,.054),(-1,.371),(1,.371),(1,.054)]],.037,IRON)
        f.rod((0,-.416,.681),(0,.416,.681),.102,IRON,n=10)
        for j in SIGNS:
            f.rod((-1.973,.086*j,.566),(1.973,.086*j,.898),.092,WHEAT,n=6)
    elif k=='umbrella':
        f.rod((0,0,-.037),(0,0,.192),.426,STONE,.316,12,True)
        f.rod((0,0,.156),(0,0,2.969),.049,BARK)
        c = rng.choice([BLUE,MINT,RED,WHEAT])
        for i in range(12):
            def rib(j,r,h):
                a = tau*j/12
                return cos(a)*r,sin(a)*r,h
            col = c if i%2 else CREAM
            f.tri((0,0,2.921),rib(i,1.623,2.295),rib(i+1,1.623,2.295),col)
            f.q(rib(i,1.623,2.295),rib(i+1,1.623,2.295),rib(i+1,1.644,2.121),rib(i,1.644,2.121),col)
            f.rod((0,0,2.87),rib(i,1.627,2.265),.017,OAK,n=4)
    else:
        return False
    return True

def pack_animal(f,camel,rng):
    coat = 'c79961' if camel else rng.choice(['975536','704530','b07043'])
    mane = '80472d' if camel else '4b3327'
    h = 1.62 if camel else 1.34
    f.ball(0,0,h,.899,coat,.411,.472,10)
    for s in SIGNS:
        f.ball(.575*s,0,h-.048,.429,coat,.844,1.101,7)
        for t in SIGNS:
            x,y = s*.652,t*.227
            joint = (x-(.229 if s<0 else .035),y,h*.462)
            foot = (x+t*.072,y,.099)
            f.rod((x,y,h),joint,.145,coat,.083,8)
            f.ball(*joint,.094,coat)
            f.rod(joint,foot,.076,coat,.057,7)
            f.rod((foot[0],y,-.049),foot,.106,mane,.074,7)
    if camel:
        f.ball(-.134,0,h+.389,.419,coat,.826,1.272,8)
        line(f,[(.574,0,h),(.978,0,h+.124),(1.177,0,h+.444),(1.241,0,h+1.059)],.159,coat,8)
        a = f.sub(1.363,0,h+1.107)
    else:
        f.rod((.518,0,h),(.91,0,h+.666),.329,coat,.173,9)
        f.rod((.31,0,h+.263),(.779,0,h+.792),.135,mane,.082,6)
        a = f.sub(.997,0,h+.653)
    a.ball(0,0,0,.258,coat,.649,.889,8)
    a.rod((.084,0,0),(.342,0,-.221),.172,coat,.129,8)
    a.ball(.328,0,-.21,.141,shade(coat,.74),1,.812)
    for s in SIGNS:
        a.ball(.082,s*.157,.025,.031,IRON)
        a.rod((-.094,.091*s,.114),(-.162,.152*s,.332),.061,coat,.008,6)
        line(a,[(.244,.119*s,-.076),(.119,.174*s,-.147),(-.421,.341*s,-.63)],.017,RED)
    f.b(-.117,0,h+.377,1.191,.871,.116,RED)
    for s in SIGNS:
        f.b(-.117,.418*s,h+.074,1.197,.073,.636,RED)
        f.b(-.117,.462*s,h-.135,1.201,.019,.09,WHEAT)
        if camel:
            vessel(f.sub(-.114,s*.651,h-.278),.317,.542,OAK,SOIL)
    line(f,[(-.855,0,h+.071),(-1.116,0,h-.224),(-1.009,.043,h-.918)],.057 if camel else .103,mane)


def crossroads(f,k,rng):
    if k in ('horse','camel'):
        pack_animal(f,k=='camel',rng)
    elif k=='fountain':
        f.rod((0,0,-.218),(0,0,.361),4.165,STONE,n=40,solid=True)
        f.rod((0,0,.361),(0,0,.591),3.858,WATER,n=40)
        for i in range(36):
            a = f.sub(0,0,0,i*tau/36)
            a.b(3.978,0,.525,.429,.69,.377,shade(STONE,rng.uniform(.93,1.1)))
        f.rod((0,0,.514),(0,0,2.886),.524,STONE,.214,14)
        vessel(f.sub(0,0,1.625),1.335,.47,STONE,WATER)
        vessel(f.sub(0,0,2.631),.735,.363,STONE,WATER)
        f.ball(0,0,3.09,.193,'d5aa54')
        for i in range(8):
            a = f.sub(0,0,0,i*tau/8)
            line(a,[(1.278+.114*j,0,2.091+.09*j-.035*j*j) for j in range(10)],.037,'c1e3db',4)
            line(a,[(.692+.066*j,0,2.991+.053*j-.021*j*j) for j in range(10)],.022,'c1e3db',4)
    elif k=='hopscotch':
        for j in range(7):
            for i in ((-.431,.431) if j in (2,4,6) else (0,)):
                x = (j-3)*.762
                for s in SIGNS:
                    f.b(x+.375*s,i,f.grade(x,i)+.024,.028,.828,.013,CREAM)
                    f.b(x,i+s*.406,f.grade(x,i)+.024,.749,.026,.015,CREAM)
        f.ball(1.491,.112,.064,.083,RED,1,.524)
    elif k=='slide':
        for s in SIGNS:
            f.rod((-2.884,.54*s,-.067),(-1.808,s*.54,2.878),.063,RED)
            f.rod((-1.274,.54*s,-.073),(-1.274,s*.54,2.87),.067,RED)
            line(f,[(-1.831,.54*s,2.827),(-1.287,.54*s,2.827),(-1.083,.54*s,2.238),
                    (2.214,.54*s,.493),(2.983,.54*s,.417)],.089,MINT)
        for i in range(7):
            x,z = -2.78+.114*i,.219+.312*i
            f.rod((x,-.54,z),(x,.54,z),.057,WHEAT)
        f.b(-1.556,0,2.12,1.282,1.18,.136,BLUE)
        for x,z,u,h in ((-1.01,2.181,2.244,.354),(2.244,.354,2.989,.261)):
            f.q((x,-.531,z),(u,-.531,h),(u,.531,h),(x,.531,z),TIN,True)
    elif k=='tray':
        for s in SIGNS:
            for t in SIGNS:
                f.b(s*1.064,t*.954,.294,.123,.127,.958,BARK)
        f.rod((0,0,.734),(0,0,.882),1.754,OAK,n=22)
        f.rod((0,0,.882),(0,0,.889),1.671,WHEAT,n=22)
        for i in range(111):
            t = i*2.399
            r = .146*i**.5
            a = f.sub(r*cos(t),r*sin(t),.89,rng.random()*tau)
            a.rod((-.091,0,0),(.087,0,.031),.029,rng.choice(('be8438','e4c077','f5da95')),.013,4)
    elif k in ('fern','flowers'):
        for i in range(14):
            a = i*2.399
            g = f.sub(.548*cos(a),.58*sin(a),-.047,a,'Shrubs')
            if k=='fern':
                g.rod((0,0,0),(.866,0,.676),.018,'71934f',n=4)
                for j in range(1,8):
                    q = g.sub(.107*j,0,.084*j)
                    for s in SIGNS:
                        blade(q,s*1.072,.31-.017*j,.131,.059,'72964a')
            else:
                h = rng.uniform(.321,.715)
                g.rod((0,0,0),(.156,0,h),.009,LEAVES[i%5],n=4)
                flower(g.sub(.156,0,h),rng.choice((CREAM,RED,'eab349')),.093)
    else:
        return False
    return True

def marsh(f,k,rng):
    if k=='reedstack':
        # Lean three small sheaves together, with separate broken tips.
        for i in range(4):
            t = i*tau/4
            a = f.sub(1.032*cos(t),1.032*sin(t),0,t)
            h = rng.uniform(1.87,2.773)
            a.rod((0,0,-.199),(-.258,0,h),.837,'c8994f',.42,10)
            for j in range(22):
                ang = j*tau/22
                x,y = cos(ang),sin(ang)
                dye = rng.choice(('a57741','d4a452','dcbc75','e2c583'))
                a.rod((x*.852,y*.852,-.112),(-.27+x*.46,y*.46,h+rng.uniform(-.105,.337)),.089,dye,.047,4)
            for z,rad in ((.29,.787),(.742,.607)):
                a.rod((-.27*z,0,z*h),(-.27*z-.008,0,z*h+.089),rad,BARK,n=12)
    elif k=='net':
        for s in SIGNS:
            x = s*3.265
            f.rod((x,0,f.grade(x,0)-.124),(x,0,2.887),.097,BARK)
            f.rod((x+.191*s,1.183,-.056),(x,0,2.186),.062,OAK)
        def knot(i,j):
            x = i/10
            return x*3.27,.27*sin(i*1.92)*j/9,2.666-.479*(1-x*x)-j*.223
        for i in range(-10,10):
            f.rod(knot(i,0),knot(i+1,0),.027,OAK,n=5)
            for j in range(9):
                f.rod(knot(i,j),knot(i+1,j+1),.011,'486d65',n=4)
                f.rod(knot(i+1,j),knot(i,j+1),.011,'547971',n=4)
            if i%2==0:
                f.ball(*knot(i,0),.132,CREAM if i%4 else RED,.871,.89)
                f.ball(*knot(i,9),.059,IRON)
    else:
        return False
    return True

def dockwork(f,k,rng):
    if k=='oars':
        for s in SIGNS:
            g = f.sub(0,s*.155,.067,.067*s)
            g.rod((-1.118,0,0),(.683,0,0),.044,OAK,.033,7)
            g.rod((-1.137,0,0),(-.965,0,0),.061,BARK,.049,7)
            g.b(.871,0,0,.497,.182,.056,OAK)
            g.b(1.034,0,0,.098,.185,.062,MINT)
            for t in SIGNS:
                g.tri((.444,0,.018),(.688,t*.093,.02),(.724,0,.047),OAK)
    elif k=='ropecoil':
        def turn(i):
            r = .127+.00377*i
            a = i*tau/24
            return r*cos(a),r*.669*sin(a),.061
        line(f,[turn(i) for i in range(165)],.046,'c9a268',6)
        line(f,[turn(164),(.555,-.412,.081),(.735,-.26,.063),(.831,.019,.051)],.046,'c9a268',6)
    elif k in ('sawhorse','trestles'):
        heavy = k=='sawhorse'
        length = 1.762 if heavy else 1.403
        for s in SIGNS:
            x = length*s
            for j in SIGNS:
                line(f,[(x,.683*j,-.103),(x,-.294*j,1.341)],.084,BARK)
            f.b(x,0,.347,.113,.89,.079,OAK)
            f.rod((x-.124,0,.941),(x+.124,0,.941),.054,TIN)
        f.b(0,0,.529,2*length,.09,.117,BARK)
        if heavy:
            f.rod((-2.457,0,1.252),(2.439,0,1.252),.208,BARK,n=10)
            f.rod((2.433,0,1.252),(2.457,0,1.252),.178,'e5bb81',n=10)
            f.b(.56,0,1.538,.052,.742,.271,TIN)
            f.b(.56,.432,1.55,.093,.193,.136,RED)
        else:
            for i in range(9):
                f.b(0,.22*(i-4),1.414,3.837,.213,.157,shade(OAK,rng.uniform(.88,1.091)))
            for j in range(5):
                f.b(0,.31*(j-2),1.532,3.705,.044,.034,'e1be7b')
    elif k=='jars':
        for i in range(3):
            q = f.sub((i-1)*.631,.182*sin(i*2.396),0)
            q.scale *= .71 if i!=1 else .931
            pottery(q,('ac6347','a7774a','868458')[i])
            if i!=1:
                q.rod((0,0,.977),(0,0,1.019),.291,OAK,n=12)
                q.ball(0,0,1.067,.068,BARK)
    else:
        return False
    return True

def prop(f,p,rng,region):
    k = p['kind']
    return (orchard(f,k,rng,region,p) or orchard_yard(f,k,rng) or
            crossroads(f,k,rng) or marsh(f,k,rng) or dockwork(f,k,rng))
