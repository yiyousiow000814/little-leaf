"""Street-facing details at the four trades in Maiqiu and the fire pump shed.
Units are metres from the surveyed door. Local +Y faces the street, +Z is up.
"""
from math import atan2, cos, pi, sin, tau
from random import Random

import shapely as sh
from shapely.geometry import LineString, Point
from mesh import Frame, shade

WOOD='815033'
OAK='b67743'
WHEAT='efbf5d'
BRICK='ad4633'
GREEN='54866d'
IRON='394749'
BRASS='c59247'
CREAM='ffebc7'
LINEN='e4cda0'


def tube(f,a,b,r,c,n=7):
    f.rod(a,b,r,c,n=n)


def disk(f,x,y,z,r,h,c,n=18):
    f.rod((x,y,z),(x,y,z+h),r,c,n=n)


def ring(f,x,y,z,r,w,c,n=24,vertical=True):
    def point(t):
        d=r*sin(t)
        return (x+r*cos(t),y,z+d) if vertical else (x+r*cos(t),y+d,z)
    for i in range(n):
        tube(f,point(i*tau/n),point((i+1)*tau/n),w,c,6)


def wheel(f,x,y,z,r,metal=False):
    color=IRON if metal else WOOD
    ring(f,x,y,z,r*.935,r*.082,color)
    ring(f,x,y,z,r*.991,r*.027,'526166' if metal else IRON)
    for i in range(10):
        a=i*tau/10
        tube(f,(x,y,z),(x+.92*r*cos(a),y,z+.92*r*sin(a)),.049*r,BRASS if metal else OAK)
    tube(f,(x,y-.082,z),(x,y+.091,z),r*.169,color,14)
    tube(f,(x,y+.091,z),(x,y+.114,z),r*.091,BRASS,12)


def boarded(f,w,z,h,c,rng):
    n=max(5,round(w/.177))
    f.b(0,0,z+h/2,w,.048,h,shade(c,.58),True)
    for i in range(n):
        f.b((i+.5)*w/n-w/2,0,z+h/2,w/n-.005,.085,h,shade(c,rng.uniform(.89,1.09)))
    for s in (-1,1):
        for dz in (.116,h-.116):
            f.b(0,s*.051,z+dz,w-.01,.045,.103,shade(c,.81))
            for k in (-1,1):
                f.ball(k*(w/2-.065),s*.077,z+dz,.016,IRON,.53,1)


def shop_door(entry,w,k,rng):
    """Called by buildings.build at the four jambs, before the walls are dressed."""
    f=entry.sub(0,0,key='Props')
    h=2.85 if k==2307 else 2.36
    # Stone step and a shallow weathered threshold in the actual opening.
    f.b(0,.197,-.151,w+.297,.72,.309,'bcaa89',True)
    for i in range(4):
        f.b((i-1.5)*(w+.215)/4,.217,.009,(w+.215)/4-.008,.678,.027,'d4c19b')
    for s in (-1,1):
        f.b(s*(w/2+.055),.022,h/2,.155,.205,h,WOOD)
        f.b(s*(w/2+.055),.061,.164,.194,.247,.327,'b7a287')
    f.b(0,.017,h+.047,w+.396,.242,.143,WOOD)
    if k==2307:
        # Fully opened double sliders. The recess finishes at a shadowed
        # tool rack, so an exterior-only model never exposes the terrain.
        f.b(0,-.715,h/2,w+.075,.09,h,'322926',True)
        f.b(0,-.35,.01,w,.71,.057,'706456')
        f.b(0,-.35,h-.031,w,.71,.066,WOOD)
        f.b(0,.218,h+.024,w*2+.34,.092,.077,IRON)
        for s in (-1,1):
            f.b(s*w*.5,-.338,h/2,.086,.689,h,'483226')
            door=f.sub(s*(w*.752+.024),.293)
            boarded(door,w*.493,.067,h-.104,'a95741',rng)
            for y in [.363,2.506]:
                door.b(-s*.912,.081,y,.365,.029,.075,IRON)
                door.ball(-s*1.023,.114,y,.026,BRASS)
            tube(door,(-.973,.079,.256),(.973,.079,2.584),.068,WOOD)
            for x in (-.809,.809):
                tube(door,(x,-.102,h),(x,.064,h),.084,IRON,12)
                door.b(x,.071,h-.091,.073,.021,.241,IRON)
        for z in (.13,.875,1.574):
            f.b(-1.118,-.436,z,1.84,.399,.085,'755036')
            for i in range(4):
                disk(f,-1.835+i*.435,-.426,z+.052,.142,.2+i*.028,'656454',10)
        for i in range(5):
            x=.35+i*.359
            tube(f,(x,-.472,.051),(x+.148,-.535,2.09-i*.092),.033,WOOD)
            f.b(x+.132,-.527,2.062-i*.092,.267,.094,.083,'7a7464')
        return
    if k==11059:
        # The top half swings inward, with a dark shallow reveal behind.
        boarded(f,w-.028,.027,1.017,GREEN,rng)
        f.b(0,0,1.068,w+.029,.231,.066,OAK)
        reveal=f.sub(-w*.5+.048,-.094,0,-1.188)
        boarded(reveal.sub(w*.492,0),w*.971,1.102,1.24,GREEN,rng)
        f.b(0,-1.411,1.723,w+.044,.09,1.327,'534032')
        for s in (-1,1):f.b(s*w/2,-.713,1.708,.056,1.42,1.316,'674933')
        f.b(0,-.719,1.078,w,1.476,.051,WOOD)
        f.b(0,-.719,2.327,w,1.476,.051,WOOD)
        for i in range(5):
            x=-.336+i*.204
            disk(f,x,-1.139,1.1,.081,.273+.06*sin(i),[GREEN,BRICK,LINEN][i%3],10)
        f.ball(.529,.096,.926,.048,BRASS)
    elif k==11063:
        boarded(f,w-.034,.027,2.314,BRICK,rng)
        f.b(0,.058,1.577,1.01,.069,1.071,CREAM)
        for s in (-1,1):
            for z in (1.348,1.818):f.sub(0,0,key='Windows').b(.228*s,.096,z,.411,.027,.425,'9d8871')
        tube(f,(.574,.119,.951),(.574,.119,1.248),.023,BRASS)
    else:
        for s in (-1,1):
            leaf=f.sub(s*w*.25,0)
            boarded(leaf,w*.5-.015,.032,h-.06,'89714f',rng)
            tube(leaf,(-s*.338,.065,.242),(s*.338,.065,2.148),.043,WOOD)
            ring(leaf,-s*.304,.131,1.037,.083,.013,IRON,12)
            for j in range(23):
                # Flour caught in irregular patches around the lower jamb.
                x=s*(w*.25+rng.uniform(-.009,.114))
                leaf.ball(x,.128 if j%5==0 else .105,rng.uniform(.277,.415+1.18/(1+j*.22)),rng.uniform(.01,.04),'f1e5ca',.16,1.6)
        f.b(0,.152,h+.086,w+.237,.045,.042,'fff2d8')


def doorway(p,g,base):
    # Match the surveyed exterior edge, including the repair shop's flat wing.
    coords=list(sh.orient_polygons(g.simplify(.056)).exterior.coords)
    door=Point(p['door'])
    edges=[LineString([a,b]) for a,b in zip(coords,coords[1:])]
    edge=min((e for e in edges if e.length>1.69),key=door.distance)
    x,y=edge.interpolate(edge.project(door)).coords[0]
    (a,b),(u,v)=edge.coords
    return Frame(x,y,base,atan2(b-v,a-u),'Props'),edge.project(door)-edge.length/2


def ground(f,x,y,height):
    if height is None:return -.14
    return height(*f.at(x,y)[:2])-f.h


def wheat_bundle(f):
    rng=Random(11059)
    tube(f,(0,-.073,.566),(0,.249,.566),.058,WOOD,9)
    for i in range(27):
        a=i*2.39996
        dx,dy=cos(a)*(i/26)**.5,sin(a)*(i/26)**.5
        x=.568*dx
        y=.208+.181*dy
        h=rng.uniform(-1.104,-.924)+.108*abs(dx)
        joint=(.122*dx,.203+.088*dy,0)
        stem=(x,y,h+.183)
        tube(f,(-.353*dx,.206+.123*dy,.481+rng.uniform(-.103,.173)),joint,.017,WHEAT,5)
        tube(f,joint,stem,.016,'eab547',5)
        f.ball(x,y,h+.083,.054,'c08228',.89,2.881,8)
        for j in range(6):
            s=1 if j%2 else -1
            f.ball(x+.039*s,y+.03,h+j*.044,.032,shade(WHEAT,.91+.13*(j%2)),.71,1.88,6)
        for s in (-1,1):tube(f,(x+.032*s,y,h+.04),(x+.095*s,y,h-.118),.005,WHEAT,4)
    disk(f,0,.21,-.091,.158,.182,BRICK)
    for z in (-.078,.071):ring(f,0,.21,z,.16,.009,'db6544',16,False)


def produce_cart(cart):
    # One axle at each end. Both wheels of each axle seat on the grade.
    for x in (-.813,.813):
        axle=[]
        for s in (-1,1):
            y=s*.488
            hub=.344
            wheel(cart,x,y,hub,.439)
            axle.append((x,y,hub))
        tube(cart,*axle,.045,IRON)
    for i in range(7):
        cart.b(0,(i-3)*.121,.493,2.63,.116,.071,shade(OAK,.89+.055*(i%4)),True)
    for s in (-1,1):
        cart.b(0,s*.406,.612,2.61,.051,.209,GREEN)
        cart.b(1.296*s,0,.612,.055,.843,.209,GREEN)
        tube(cart,(1.072,.303*s,.441),(1.879,.27*s,.648),.033,WOOD)
    # A shallow egg tray rests between the shafts.
    cart.b(.736,0,.553,.826,.666,.051,LINEN)
    for i in range(6):
        for j in range(4):
            if (i,j) in ((0,2),(2,3),(4,1)):continue
            cart.ball(.391+.135*i,(j-1.5)*.143,.668,.061,CREAM if (i+j)%3 else 'efc59a',1.,1.371,8)
    for n,(x,y,r,c) in enumerate([(-.969,.009,.298,'d67827'),(-.398,.123,.261,'e9a432'),(-.065,-.174,.188,'789142'),(-.531,-.229,.145,'e7b844')]):
        for i in range(9):
            a=tau*i/9
            cart.ball(x+.51*r*cos(a),y+.51*r*sin(a),.526+.73*r,r*.48,shade(c,1+.061*sin(i*2+n)),1,1.59,8)
        tube(cart,(x,y,.53+1.21*r),(x+.043,y-.03,.53+1.71*r),.028,'626337')


def grocery(f,center,h,total,height):
    # The circular attic vent and the upside-down sheaf share the front gable.
    z=h+(total-h)*.342
    tube(f.sub(0,0,key="Windows"),(center,-.055,z),(center,.125,z),.414,'49636a',32)
    ring(f,center,.145,z,.422,.058,GREEN,32)
    ring(f,center,.16,z,.367,.017,CREAM,32)
    wheat_bundle(f.sub(center-1.422,.077,z+.346))
    # The grocery floor is 1.3m above the main road. Keep a flat apron
    # for produce, with stone risers and railings facing the crossing.
    stone=f.sub(0,0,key="Stone")
    for left,right,depth in [(center-5.58,-1.31,2.07),(-1.31,1.31,.515),(1.31,center+5.58,2.07)]:
        stone.b((left+right)*.5,depth*.5,-1.11,right-left,depth,1.96,'b3a087',True)
        count=round((right-left)/.7)
        step=(right-left)/count
        for j in range(count):
            stone.b(left+(j+.5)*step,depth*.5,-.156,step-.008,depth+.022,.123,shade('d6c5a1',1.+.036*cos(j*2.)))
    for j in range(6):
        top=-.1-j*.184
        stone.b(0,.655+j*.273,top-.626,2.62,.281,1.252,'bfab8a',True)
        stone.b(0,.655+j*.273,top-.024,2.678,.32,.062,'e0cfad')
    for left,right in [(center-5.5,-1.38),(1.38,center+5.5)]:
        for j in range(6):
            x=left+(right-left)*j/5
            f.b(x,2.02,.344,.098,.105,.918,GREEN)
        for z1 in [.18,.746]:f.b((left+right)/2,2.02,z1,right-left+.142,.128,.093,WOOD)
    for side in [-1,1]:
        for j in [0,5]:f.b(side*1.276,.655+j*.273,.344-.184*j,.089,.094,.94,GREEN)
        tube(f,(side*1.276,.56,.84),(side*1.276,2.12,-.202),.058,WOOD)
    produce_cart(f.sub(-3.249,1.174,0,-.04))
    for i in range(3):f.b(2.574,.376+.152*i,.339,2.487,.145,.073,OAK,i==1)
    for x in (1.531,3.619):
        for y in (.392,.642):f.b(x,y,.056,.087,.089,.569,WOOD)
        f.b(x,.517,.276,.111,.459,.087,WOOD)


def restaurant(f,p,total,height):
    # The rain awning comes from the survey marker. Hang cookware on the
    # short jamb returns, inward of the shutters and clear of the dining area.
    for s in (-1,1):
        x=1.008*s
        tube(f,(x,.029,2.122),(x,.408,2.122),.036,WOOD)
        ring(f,x,.348,2.126,.079,.012,BRASS,14)
    tube(f,(-1.008,.348,2.086),(-1.008,.348,1.281),.047,OAK)
    f.ball(-1.008,.341,1.194,.178,OAK,.512,1.41,14)
    f.ball(-1.008,.401,1.194,.121,'8d5535',.236,1.409,12)
    tube(f,(1.008,.347,2.081),(1.008,.347,1.562),.039,IRON)
    tube(f,(1.008,.313,1.414),(1.008,.387,1.414),.212,IRON,24)
    ring(f,1.008,.39,1.414,.201,.017,'798081')
    for z in (1.591,1.543):f.ball(1.008,.401,z,.013,BRASS)
    for j,(x,y,rot) in enumerate([(-1.952,1.09,-.036),(1.697,.975,.206)]):
        t=f.sub(x,y,ground(f,x,y,height)+.191,rot)
        if j:
            disk(t,0,0,.679,.467,.081,GREEN,32)
            disk(t,0,0,.758,.454,.016,'bd8957',32)
            disk(t,0,0,-.176,.098,.856,WOOD)
            for i in range(3):
                u=t.sub(0,0,0,tau*i/3)
                tube(u,(0,0,.331),(.344,0,.038),.052,WOOD)
                disk(u,.343,0,-.091,.056,.146,IRON,8)
        else:
            for i in range(6):t.b(0,(i-2.5)*.137,.725,1.264,.134,.087,shade(OAK,.89+.043*i))
            for a in (-.548,.548):
                for b in (-.298,.298):t.b(a,b,.284,.088,.092,.794,WOOD)
            for i in range(7):
                tone=CREAM if i not in (1,5) else BRICK
                t.b((i-3)*.052,0,.779,.052,.823,.016,tone)
                t.b((i-3)*.052,.414,.661,.052,.017,.238,tone)
        # Thick-rimmed bowls, a spoon, and the remains of lunch.
        for i in range(2-j):
            u=t.sub(.218 if j else (i-.5)*.744,-.013,.782,.394-i*.57)
            u.rod((0,0,0),(0,0,.113),.081,CREAM,.166,18)
            disk(u,0,0,.111,.152,.007,'bc692f',20)
            ring(u,0,0,.106,.163,.009,GREEN,18,False)
            for k in range(7):
                a=2.4*k
                u.ball(.079*cos(a),.078*sin(a),.121,.033,'f8d999' if k%3 else '779238',.814,.666)
            tube(u,(.047,0,.118),(.231,-.061,.218),.011,WOOD)
        mug=t.sub(-.143 if j else -.194,-.216,.784)
        disk(mug,0,0,0,.061,.123,BRICK,14)
        disk(mug,0,0,.124,.052,.002,WOOD,12)
        ring(mug,.064,0,.073,.034,.009,BRICK,10)
        for a in ([-.341,.379] if not j else [0.]):
            stool=t.sub(a,.672)
            disk(stool,0,0,.407,.187,.061,WOOD)
            for i in range(3):
                v=stool.sub(0,0,0,tau*i/3)
                tube(v,(.156,0,-.146),(.095,0,.423),.028,WOOD)
    wing=p['parts'][0]
    vapor=Frame(wing['x'],wing['y'],f.h,wing['angle'],'Steam')
    for i in range(8):
        vapor.ball(wing['w']*.288+.093*i+.061*sin(i*1.3),-wing['d']*.213+.086*sin(i),
                   total+.235+i*.306,.158+.032*i,'fff2de',.937,1.183,9)


def mill(f,height):
    # A real eye through a bevelled runner stone, with spiral dressing grooves.
    apron=f.sub(0,0,key='Stone')
    apron.b(-1.91,.761,-.212,6.52,1.48,.289,'bfa883',True)
    apron.b(-.65,1.595,.825,9.4,.155,2.54,'ac9979',True)
    apron.b(-.65,1.595,2.12,9.44,.22,.094,'d2bc97')
    apron.b(-.65,2.25,1.543,9.4,1.22,.303,'aeab68')
    for j in range(12):
        u=1.51+.333*j
        h=.173*j+.083
        apron.b(u,.771,h-.357,.337,1.485,.714,'b39a77',True)
        apron.b(u,.771,h-.025,.352,1.525,.063,'e2cda1')
        if j%3==0 or j==11:f.b(u,1.44,h+.402,.083,.085,.82,WOOD)
    tube(f,(1.51,1.44,.904),(5.173,1.44,2.807),.053,WOOD)
    x,y=-4.31,.55
    stone=f.sub(x,y,-.061+.719,.02)
    def point(r,t,depth):
        return (r*cos(t),depth-r*sin(t)*.188,r*sin(t))
    section=[(.144,-.111),(.643,-.111),(.699,-.064),(.699,.119),(.659,.154),(.179,.154),(.144,.118)]
    for j in range(56):
        a=tau*j/56
        b=tau*(j+1)/56
        for i,(r,u) in enumerate(section):
            R,v=section[i-1]
            stone.q(point(r,a,u),point(r,b,u),point(R,b,v),point(R,a,v),
                    shade('938779' if i in (0,1,6) else 'c4ab88',.958+.069*sin(19*j)))
    for i in range(12):
        a=i*tau/12
        for j in range(3):
            tube(stone,point(.194+.119*j,a+.131*j,.153),point(.641,a+.329+.128*j,.153),
                 .012 if j==0 else .006,'8b755c',5)
    for i in (-1,1):stone.b(.353*i,.054,-.674,.139,.414,.155,WOOD)
    for i,(x,y) in enumerate([(-2.85,.49),(-2.151,.583),(-2.721,1.091),(-1.904,1.122),(-1.578,.51)]):
        sack=f.sub(x,y,-.06,i*.613)
        tone=['e8d5b2','f4e7c9','dbc5a5'][i%3]
        sack.ball(0,0,.281,.294,tone,.794,1.183,11)
        sack.rod((0,0,.373),(.046,0,.717),.261,tone,.056,14)
        for j in range(7):
            a=tau*j/7
            tube(sack,(.213*cos(a),.213*sin(a),.476),(.048+.064*cos(a),.061*sin(a),.716),.013,LINEN,5)
        disk(sack,.043,0,.677,.092,.048,WOOD,12)
        sack.rod((.041,0,.722),(.059,.025,.824),.067,tone,.139,11)
        for j in range(2):
            for t in range(16):
                def stripe(l):
                    a=tau*l/16
                    return .292*cos(a),.232*sin(a),.222+j*.044
                tube(sack,stripe(t),stripe(t+1),.008,BRICK if i%2 else GREEN,5)


def repair(f,height):
    # Keep the mapped tyre stack and tool stand in the open yard separate.
    plow=f.sub(-3.613,1.101,ground(f,-3.613,1.101,height),.146)
    wheel(plow,.547,.282,.383,.375,True)
    wheel(plow,.547,-.291,.383,.375,True)
    tube(plow,(.547,-.348,.383),(.547,.337,.383),.051,IRON)
    tube(plow,(-.674,0,.414),(.994,0,.441),.083,BRICK,9)
    ring(plow,1.074,0,.444,.087,.018,IRON,14)
    for s in (-1,1):
        tube(plow,(-.072,0,.411),(-1.116,s*.314,.911),.047,OAK)
        tube(plow,(-1.101,s*.311,.904),(-1.393,s*.311,.915),.044,WOOD)
    for j in range(2):
        iron=plow.sub(.224-.62*j,0)
        tube(iron,(0,0,.432),(-.091,0,.035),.055,IRON)
        def blade(t,u):
            return (.191-.522*t-.068*u,.343*t+.169*sin(2.244*u)*t,.008+.017*t+.41*t*u)
        for a in range(7):
            for b in range(6):
                t,u=a/7,b/6
                iron.q(blade(t,u),blade(t+1/7,u),blade(t+1/7,u+1/6),blade(t,u+1/6),
                       shade('778583',.761+.047*b) if b else 'c4c1a6')
    x,y=3.205,.886
    wheel(f,x,y,ground(f,x,y,height)+.57,.562,True)
    tub=f.sub(4.048,.898,ground(f,4.048,.898,height))
    tub.rod((0,0,0),(0,0,.475),.239,'6d7367',.322,16)
    for z,r in ((.061,.25),(.458,.321)):ring(tub,0,0,z,r,.023,IRON,18,False)
    disk(tub,0,0,.479,.305,.012,'363531',18)
    for i in range(7):
        a=2.4*i
        u=tub.sub(.195*cos(a),.194*sin(a),.468,i*1.92)
        tube(u,(0,0,0),(.066,0,.149+.051*sin(i)),.034,IRON if i%2 else BRASS,6)
        ring(u,.063,0,.176+.051*sin(i),.055,.013,IRON,10)
    for i in range(7):
        x=3.384+.572*sin(i*2.3)
        y=1.512+.193*cos(i*2.1)
        r=.292 if not i else .046+.054*abs(sin(i))
        def spot(a):
            u=x+r*cos(a)*(1+.142*sin(a*4+i))
            v=y+r*.671*sin(a)
            return u,v,ground(f,u,v,height)+.013
        for j in range(16):
            f.tri((x,y,ground(f,x,y,height)+.014),spot(j*tau/16),spot((j+1)*tau/16),'665546')


def pump(f,height):
    # A red ladder, old brass alarm bell and readily accessible fire pails.
    for x in (-3.46,-2.912):
        tube(f,(x,.61,-.23),(x+.127,.222,2.724),.037,BRICK,8)
    for i in range(10):
        u=.093*i+.072
        y=.61-.388*u
        z=-.23+2.954*u
        tube(f,(-3.46+.127*u,y,z),(-2.912+.127*u,y,z),.027,OAK)
    f.b(2.674,.382,.129,1.494,.39,.107,WOOD)
    for x in (2.128,3.197):f.b(x,.376,.018,.093,.241,.305,WOOD)
    for i in range(3):
        x=2.213+i*.461
        f.rod((x,.386,.175),(x,.386,.532),.128,BRICK,.184,14)
        disk(f,x,.386,.532,.167,.007,'63362c',14)
        ring(f,x,.386,.521,.182,.015,IRON,16,False)
        for j in range(12):
            def at(k):return x+.161*cos(k*pi/12),.386,.509+.195*sin(k*pi/12)
            tube(f,at(j),at(j+1),.009,IRON,5)
    tube(f,(0,.017,2.89),(0,.788,2.89),.045,WOOD)
    f.rod((0,.732,2.587),(0,.732,2.855),.184,BRASS,.067,14)
    ring(f,0,.732,2.586,.192,.019,BRASS,16,False)
    f.ball(0,.732,2.546,.06,IRON,1,1.272)


def decorate(p,g,levels,z=None):
    k=p['id']
    if k not in (1999,2307,2435,11059,11063):return
    base,_,h,total,_=levels[k]
    f,center=doorway(p,g,base)
    if k==11059:grocery(f,center,h,total,z)
    elif k==11063:restaurant(f,p,total,z)
    elif k==1999:mill(f,z)
    elif k==2307:repair(f,z)
    else:pump(f,z)
