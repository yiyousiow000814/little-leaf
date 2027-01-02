"""Qiaotou: tea, the fish supper, fresh curds and the children's model boat."""
from shop2 import (pi,tau,cos,sin,front,sit,rod,disk,ring,stand,fruit,tray,
                   steam,firehouse,oak,wood,cream,iron,brass,green,blue,reed,brick)


def teapot(f,r=.202):
    f.ball(0,0,.74*r,r,green,.931,.831,12)
    disk(f,0,0,1.496*r,.583*r,.112*r,cream,16)
    f.ball(0,0,1.727*r,.157*r,brass)
    f.rod((r*.561,0,r*.514),(r*1.31,0,r*1.09),r*.311,green,r*.168,10)
    f.rod((1.307*r,0,1.081*r),(r*1.58,0,r*1.605),r*.173,green,r*.107,10)
    ring(f,-r,0,.918*r,.577*r,green,.118*r,True,16)
    steam(f,r*1.571,0,r*1.608,r*.293,5)


def bowl(f,x,y,h,r=.137,soup=True):
    f.rod((x,y,h),(x,y,h+r*.732),.564*r,cream,r,14)
    disk(f,x,y,h+r*.725,.894*r,.004,'c47836' if soup else '784529')
    ring(f,x,y,h+.719*r,r,blue,.009,False,14)
    if soup:
        for j in range(6):
            f.ball(x+cos(j)*r*.505,y+sin(j)*r*.505,h+.771*r,r*.18,cream if j%3 else green,1,.427)
        for v in (-1,1):rod(f,(x-r*1.182,y+v*.013,h+r*.966),(x+r*1.408,y+v*.026,h+r*.89),.008,wood)


def tea_table(t,w=2.88,food=False):
    stand(t,w,.851,.778)
    t.b(0,0,.786,.446,.866,.013,blue if food else brick)
    for s in (-1,1):
        t.b(0,s*.441,.682,.448,.025,.222,blue if food else brick)
        for i in (-1,1):t.b(.163*i,s*.456,.612,.021,.006,.079,cream)
    n=max(2,round(w/1.31))
    for i in range(n):
        x=(i/(n-1)-.5)*(w-.749)
        bowl(t,x,.194,.779,.14 if food else .091,food)
        disk(t,x,-.143,.779,.152,.023,cream,16)
        for j in range(3):
            t.ball(x+.073*cos(j*2.1),-.143+.073*sin(j*2.1),.837,.066,reed if not food else 'dd804c',1,.611)
        stool=t.sub(x,.714,0,sin(3.28*i)*.314)
        disk(stool,0,0,.391,.178,.064,wood,18)
        for j in range(3):
            q=stool.sub(0,0,0,tau*j/3)
            rod(q,(.17,0,-.091),(.109,0,.414),.026,oak)
    teapot(t.sub(0,0,.798),.163)


def fish_pot(f):
    for s in (-1,1):
        for i in (-1,1):rod(f,(s*.307,i*.294,-.114),(s*.223,i*.207,.309),.034,iron)
    disk(f,0,0,.253,.439,.094,'56443c',24)
    f.rod((0,0,.343),(0,0,.681),.255,iron,.46,24)
    ring(f,0,0,.68,.467,'222c30',.031,False,24)
    disk(f,0,0,.675,.421,.014,'a9552d',24)
    for s in (-1,1):ring(f,.457*s,0,.692,.115,iron,.023,True,12)
    f.ball(0,.014,.696,.249,'bea078',.371,.216,12)
    f.tri((.19,0,.723),(.339,-.094,.73),(.327,.094,.731),brick)
    f.ball(-.144,0,.741,.016,iron)
    for j in range(9):
        f.ball(.288*sin(j*2.4),.241*cos(j*2.4),.694,.045,[green,reed,cream][j%3],1,.46)
    steam(f,0,0,.704,.092,5)


def curds(f,z):
    t=sit(f,-2.174,.704,z)
    stand(t,1.167,1.011,.582)
    stone=t.sub(0,0,.584,key='Stone')
    disk(stone,0,0,0,.488,.167,'898476',26)
    disk(stone,0,0,.169,.389,.239,'b4af99',26)
    ring(stone,0,0,.383,.392,'968877',.023,False,26)
    # The runner has a central feed eye. Its dressing marks curve toward
    # a wooden outlet where the paste drains into a handled pail.
    for k in range(11):
        for j in (0,1):
            def notch(n):
                a=k*tau/11+n*.144
                return (.117+.126*n)*cos(a),(.117+.126*n)*sin(a),.994
            rod(stone,notch(j),notch(j+1),.005,'928d7e',4)
    disk(t,0,0,.989,.098,.014,'564337')
    t.b(0,.505,.719,.199,.341,.031,oak)
    for s in (-1,1):t.b(.092*s,.511,.736,.022,.339,.049,wood)
    t.b(0,.548,.738,.148,.244,.009,'e4d6ad')
    pail=sit(f,-2.174,1.363,z)
    pail.rod((0,0,0),(0,0,.373),.148,'8e9f98',.196,16)
    disk(pail,0,0,.371,.182,.008,'f1e4c9')
    ring(pail,0,0,.372,.193,iron,.011)
    ring(pail,0,0,.358,.182,iron,.008,True,12,pi)
    rod(t,(0,.669,.744),(-.018,.691,.379+pail.h-t.h),.006,'f0dec1',5)
    rod(t,(.26,0,.91),(.26,0,1.357),.036,wood)
    t.b(.213,0,1.26,.384,.071,.063,oak)
    for j in range(17):
        t.ball(.086*sin(j*2.4),.082*cos(j*2.4),1.015,.014,cream,1,.79)
    # Wooden forms drain over a lower slatted shelf.
    t=sit(f,2.439,.626,z)
    for i in (-.724,0,.724):
        for s in (-1,1):t.b(i,s*.284,.637,.054,.058,1.558,wood)
    for j in range(4):
        h=.281+.359*j
        for s in range(5):t.b(0,(s-2)*.122,h,1.559,.108,.048,oak)
        for side in (-1,1):
            tray(t.sub(.369*side,0,h+.021),.625,.438,.114)
            for a in (-1,1):
                for b in (-1,1):t.b(.367*side+.143*a,.094*b,h+.162,.272,.172,.119,'fff4d8')
    for i,(x,y,r) in enumerate([(-2.08,1.341,.358),(-1.691,1.382,.177),(2.476,1.04,.329)]):
        # Irregular damp stone at the foot of the press and drying rack.
        u=sit(f,x,y,z)
        def edge(j):
            a=j*tau/19
            size=r*(1+.153*sin(4*a+i)+.09*cos(7*a))
            return size*cos(a),size*.411*sin(a),.014
        for j in range(19):u.tri((0,0,.015),edge(j),edge(j+1),'958c74')
        for j in range(5):
            a=j*.229+.271
            rod(u,(r*.63*cos(a),r*.27*sin(a),.017),
                (r*.63*cos(a+.231),r*.27*sin(a+.231),.017),.004,'c7bfa6',4)


def model_boat(t):
    stand(t,1.734,.696,.513)
    for s in (-1,1):
        for i in range(10):
            def pt(j,a):
                x=(j-5)/5
                return .754*x,.26*s*(1-x*x)*(.51+.49*a),.516+.248*a+.104*x*x
            for h in (0,.5):t.q(pt(i,h),pt(i+1,h),pt(i+1,h+.5),pt(i,h+.5),blue if h==0 else cream)
            rod(t,pt(i,1),pt(i+1,1),.017,oak)
    rod(t,(-.041,0,.551),(-.041,0,1.439),.019,wood)
    t.tri((-.026,0,1.421),(.559,0,.86),(-.026,.113,.873),cream)
    t.tri((-.079,0,1.196),(-.529,0,.883),(-.079,.061,.876),brick)


def honey(t):
    stand(t,1.99,.631,.629,green)
    for i in range(7):
        x=(i-3)*.249
        h=.262+.039*cos(i)
        disk(t,x,0,.636,.099,h,'d78c2b')
        disk(t,x,0,.733,.103,.078,cream)
        disk(t,x,0,.636+h,.111,.042,wood)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (2012,2251,2319,2446,11708,11709,13113,16590,2132):return
    f=front(p,g,levels)
    if k==2012:
        tea_table(f.sub(-4.765,-.76),3.354)
        tea_table(f.sub(-7.913,-1.074),2.037)
        teapot(f.sub(-2.061,-.297,.916),.283)
        stand(f.sub(-2.117,-.322),1.192,.594,.916,green)
    elif k==2251:model_boat(sit(f,3.895,.963,z,.1))
    elif k==2319:fish_pot(sit(f,1.452,.803,z))
    elif k==2446:firehouse(f)
    elif k==11708:curds(f,z)
    elif k in (11709,2132):
        honey(sit(f,-2.659,.588,z))
        for i in range(2):fruit(sit(f,1.774+.81*i,.593,z),2 if k==11709 else 0)
    elif k==13113:tea_table(sit(f,-2.521,.82,z),2.245)
    elif k==16590:honey(sit(f,2.132,.688,z))
