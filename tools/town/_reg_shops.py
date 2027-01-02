"""Goods and hand-dyed fabric on the two castle-town shopping streets."""
from math import pi,cos,sin,tau
from mesh import Frame,shade
from trades_stock import rod,disk,rim,leaf,bloom,jug,box
from _reg_banquet import stand,bowl
from spices import kettle
from coast_trades import cups

PAPER='fff4d8'
OAK='bc8653'
WOOD='714936'
INK='39405a'
DYE=('e2603f','c93f45','f0a23c','3f6fa8','5d8f63','ab6281','535e91','a83e35','f7f2e3')
LINEN=('f7f3e7','fffaed','eae6d7','f2eddc','f3f0e8')
MARKET=('布店','陶器铺','点心铺','旧书店','花店','酱油铺','茶馆','小吃铺','杂货店','腌菜坊')


def curtain(t,w,k,c,n,h=.44):
    # Split panels with a double-fold hem. The central opening catches more wind.
    rod(t,(-w/2-.059,0,0),(w/2+.059,0,0),.026,WOOD,7)
    for s in (-1,1):
        x=s*(w/2-.045)
        t.b(x,-.088,0,.061,.213,.049,WOOD)
    for j in range(n):
        def v(i,r):
            u=i/4
            x=((j+u)/n-.5)*w+(.5-u)*.018
            return (x+x*r*.016,.013+.033*sin(2*pi*u+.38*j)+.043*r*r*(1+.29*cos(k*3+j)),
                    -.012-r*(h+.014*sin(j+k)+.016*sin(pi*u)))
        for i in range(4):
            for a,b,m in ((0,.85,1.),(.85,.902,1.19),(.902,1,.946)):
                t.q(v(i,a),v(i+1,a),v(i+1,b),v(i,b),shade(c,m*(.979+.043*cos(j+i*2))))
        for s in (-1,1):
            t.b(w*((j+.5+.281*s)/n-.5),0,0,.053,.069,.084,shade(c,.91))


def awning(t,w,k,kind,crane):
    stripe=int(kind[-1]) if kind[-1].isdigit() else k%6
    c=LINEN[k%5] if crane and k%17 else ('bf4d3c' if crane else DYE[stripe])
    d=.77+.16*cos(2.371*k)
    n=max(5,round(w/.585))
    def point(i,r):
        return w*(i/n-.5),d*r,2.683-.267*r-.058*sin(pi*r)-.026*r*sin(pi*i/n)
    for i in range(n):
        tone=shade(c,.963+.04*sin(k+3*i))
        for a,b in ((0,.45),(.45,.93),(.93,1)):
            t.q(point(i,a),point(i+1,a),point(i+1,b),point(i,b),tone if b<1 else shade(c,.88))
        a,b=point(i,1),point(i+1,1)
        t.q(a,b,(b[0],d+.012,b[2]-.113),(a[0],d+.012,a[2]-.113),tone)
    rod(t,(-w/2,0,2.66),(w/2,0,2.66),.042,WOOD)
    rod(t,(-w/2,d-.03,2.36),(w/2,d-.03,2.36),.028,INK)
    for s in (-1,1):
        x=s*(w/2-.07)
        rod(t,(x,.01,2.085),(x,d-.03,2.36),.031,WOOD)
        rod(t,(x,.01,2.644),(x,d-.03,2.36),.026,WOOD)


def folded(t,k):
    for j in range(4):
        c=DYE[(k+3*j)%len(DYE)]
        u=t.sub(.013*cos(j+k),0,.042+j*.085,.078*sin(j+k))
        u.b(0,0,0,.465,.334,.078,c)
        u.b(.015,.162,-.012,.413,.018,.009,shade(c,.73))
        u.b(-.085,0,0,.073,.344,.082,PAPER)


def sweets(t,k):
    t.b(0,0,.017,.53,.336,.034,WOOD)
    for i in range(4):
        for j in (-1,0,1):
            x,y=.119*(i-1.5),.103*j
            c=('f5e3b9','e6ac9f','adbe82','dfa253')[(k+i)%4]
            if k%2:disk(t,x,y,.033,.046,.054,c,6)
            else:t.b(x,y,.064,.101,.089,.06,c)
            t.b(x,y,.094,.017,.026,.008,'965443')


def pot(t,k,sauce=False):
    c=('814634','8c5436','69493a')[k%3] if sauce else ('426681','9c6448','a9b894','edf1db')[k%4]
    h=.298+.059*sin(k)
    jug(t,h,.131,c,8)
    if sauce:
        disk(t,0,0,h*.98,.083,.047,OAK,8)
        disk(t,0,0,h+.045,.023,.028,WOOD,6)


def produce(t,k):
    for j in (-1,0,1):
        for n in (0,1):
            c=('86a451','e99c39','779251','ad5552')[(k+n)%4]
            t.ball(.134*j,.118*n-.061,.092,.067,c,1,1,5)
    t.b(0,0,.029,.469,.309,.053,OAK)
    for i in (-1,1):t.b(0,.142*i,.071,.47,.026,.076,OAK)


def pharmacy(t,k):
    t.b(0,-.027,.364,.487,.32,.728,WOOD)
    for i in range(2):
        for j in range(5):
            x,z=(i-.5)*.225,.092+j*.138
            t.b(x,.149,z,.214,.049,.128,shade(OAK,.847+.089*cos(k+i*8+j)))
            t.b(x,.178,z,.058,.036,.029,'d1ab74')


def sample(t,kind,k):
    if kind=='布店':folded(t,k)
    elif kind=='茶馆':
        if k%2:kettle(t,'5c8171')
        else:cups(t,.439,k)
    elif kind in ('陶器铺','酱油铺','酱坊','腌菜坊','酿酒坊'):
        for j in (-1,1):pot(t.sub(j*.148,0),k+j,kind!='陶器铺')
    elif kind=='药铺':pharmacy(t,k)
    elif kind in ('餐厅','面馆','小吃铺'):
        bowl(t,k)
        for x in (-.032,.018):rod(t,(x-.072,0,.075),(x+.131,0,.457),.009,OAK,4)
    elif kind=='点心铺':sweets(t,k)
    elif kind=='旧书店':
        for i in range(7):
            q=t.sub(.015*sin(k+i),0,.029+i*.058,.121*sin(2*i+k))
            q.b(0,0,0,.334,.216,.055,('6a655f','53677e','6c816f','914d47')[(i+k)%4])
            q.b(.009,.104,0,.298,.018,.038,PAPER)
    elif kind=='花店':
        t.rod((0,0,.011),(0,0,.26),.078,'9d7454',.127,8)
        for i in range(3):
            x=.119*sin(2.11*i+k)
            h=.458+.076*cos(2.11*i+k)
            rod(t,(0,0,.214),(x,0,h),.009,'547b41',4)
            leaf(t,(0,0,.283),(-x,.075,h-.07),.36,'829951')
            bloom(t,x,0,h,.081,DYE[(k+i%2)%5],5)
    elif kind in ('木匠铺','房屋行'):
        w=.433
        t.b(0,0,.158,w,.292,.316,'c48b54')
        for s in (-1,1):
            t.q((s*.256,-.18,.312),(s*.256,.18,.312),(0,.18,.521),(0,-.18,.521),INK)
        t.b(.059,.151,.103,.096,.025,.201,WOOD)
        t.b(-.105,.152,.183,.085,.024,.09,PAPER)
    elif kind=='染坊':
        for i in range(5):
            x=(i-2)*.084
            t.b(x,0,.315,.083,.126,.626-.047*cos(k+i),DYE[(i+k)%7])
            t.b(x,.063,.1,.083,.009,.023,PAPER)
    elif kind=='单车':
        q=t.sub(0,0,.312)
        rim(q,0,0,0,.284,INK,.034,16,True)
        for j in range(8):
            x,h=.269*cos(pi*j/8),.269*sin(pi*j/8)
            rod(q,(x,0,h),(-x,0,-h),.006,'b5babb',4)
        q.rod((0,-.068,0),(0,.068,0),.039,WOOD,n=7)
    elif kind=='箍桶':
        t.rod((0,0,.007),(0,0,.463),.177,OAK,.208,12)
        for j in range(3):rim(t,0,0,.062+j*.168,.184+.013*j,INK,.016,12)
    elif kind in ('伞铺','纸伞工坊','梳子铺'):
        import _reg_shops_crane as crane
        crane.sample(t,kind,k)
    else:produce(t,k)


def persimmon(t):
    for j in range(6):
        x=(j-2.5)*.176
        rod(t,(x,0,.314),(x,0,1.464),.008,WOOD,4)
        for i in range(5):
            z=.443+i*.18+.07*cos(j*3)
            t.ball(x,0,z,.071,'d97634',.93,1.103,6)
            disk(t,x,0,z+.071,.039,.016,'697047',5)
    t.b(0,0,1.46,1.189,.091,.081,WOOD)
    for s in (-1,1):t.b(.56*s,0,.728,.059,.069,1.46,WOOD)


def loom(t):
    # Two wooden rollers, comb, wound warp, shuttle and lengths of finished cloth.
    for s in (-1,1):
        x=.598*s
        t.b(x,0,.619,.078,.101,1.238,WOOD)
        t.b(x,0,.052,.092,.51,.088,WOOD)
        rod(t,(x,-.216,.075),(x,0,.732),.026,OAK)
    for z,y in ((1.189,-.04),(.409,.189)):
        rod(t,(-.706,y,z),(.706,y,z),.061,OAK,11)
    for i in range(37):
        x=(i-18)*.029
        rod(t,(x,.01,1.199),(x,.175,.669),.007,('e2b26b','6387a8','fbe1bb')[i//5%3],4)
    for s in (-1,1):t.b(0,.131,.657+s*.055,1.153,.055,.047,WOOD)
    for i in range(9):
        x=(i-4)*.12
        c=('4e738f','f8c971','e6b17c')[i%3]
        t.q((x-.06,.165,.704),(x+.06,.165,.704),(x+.06,.253,.397),(x-.06,.253,.397),c)
        t.q((x-.06,.253,.397),(x+.06,.253,.397),(x+.06,.201,.077),(x-.06,.201,.077),c)
    t.ball(0,.211,.698,.069,'a95835',1,.594,8)
    for s in (-1,1):t.rod((s*.034,.211,.698),(s*.277,.211,.698),.044,OAK,.006,9)


def courtyard(p,h):
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],h,a['angle'],'Props').sub(0,a['d']/2-9.5)
    f.b(0,0,.016,6.625,1.917,.036,'8f9b76')
    for i in range(3):f.b(-2.4+1.2*i,.051,.054,.818,.61,.068,'d6d0c2',rot=.051*sin(i))
    t=f.sub(1.756,-.057)
    rod(t,(0,0,0),(-.12,0,1.56),.092,WOOD,8)
    for j in range(8):
        x=.569*sin(j*2.4)
        y=.476*cos(j*2.4)
        h=1.594+.129*j
        rod(t,(-.084,0,.936+.056*j),(x,y,h),.04,WOOD)
        u=t.sub(x,y,h,2.4*j,key='Shrubs')
        c=('bf4d2e','dd542f','f1793c','e45c2d')[j%4]
        u.ball(0,0,0,.447,c,.947,.662,8)
        for i in range(7):
            r=i*tau/7
            u.ball(.364*cos(r),.324*sin(r),.094*cos(i*3),.173,shade(c,1+.067*cos(i*3+j)),1,.744,5)
    for i in range(7):
        leaf(f,(-2.911,.512,.035),(-2.911+.305*sin(i),.512+.246*cos(i),.26+.147*cos(3*i)),.49,'66864a')


def arcade(p,z):
    a=p['parts'][0];k=p['id']
    aisle=Frame(a['x'],a['y'],0,a['angle'],'Props')
    for side in (-1,1):
        for j in range(5):
            seed=k*59+j*7+13*side
            x=(j-2)*4.491+.262*sin(seed)
            q=aisle.sub(x,side*2.494,0,pi if side>0 else 0)
            q=q.sub(0,0,z(q.x,q.y))
            w=2.93+.335*sin(seed*31)
            height=2.59+.079*sin(seed)
            width=w/2-.046
            for s in (-1,1):
                u=s*width
                foot=z(*q.at(u,0)[:2])-q.h-.174
                q.b(u,0,(height+foot)/2,.092,.092,height-foot,WOOD)
                rod(q,(u,0,2.042),(u-s*.466,0,height-.044),.036,OAK)
            curtain(q.sub(0,.085,height),w-.132,seed,DYE[seed%7],6,.594)
            stand(q,w-.228,.86,.845,WOOD,ground=z)
            q.b(0,.431,.548,w-.232,.031,.439,OAK)
            for i in (-1,0,1):
                kind=MARKET[seed%10]
                sample(q.sub(i*(w-.22)*.311,.032,.845,.09*sin(seed+i)),kind,seed+i)
            if seed%3:
                # A narrow swatch unwinds over the front of the table.
                u=q.sub((w-.62)*.218,.461)
                u.b(0,0,.563,.419,.027,.596,DYE[(seed+3)%7])
                for h in (.322,.357):u.b(0,.016,h,.419,.008,.014,PAPER)


def stall(f,kind,z):
    k=round(f.x*7+f.y)
    stand(f,1.227,.646,.826,OAK,ground=z)
    for s in (-1,1):
        sample(f.sub(s*.293,0,.826,.064*s),'布店' if kind=='st_cloth' else '点心铺',k+s)
    for j in range(4):
        f.b((j-1.5)*.299,.323,.61,.295,.021,.364,DYE[(k+j//2)%6])


def build(p,g,levels,z,homes):
    k=p['id']
    if p['kind']=='arcade':
        arcade(p,z)
        return True
    if not homes.is_shop(p):return False
    info=homes.frontage(p,g,levels)
    f=info['f'].sub(0,0,key='Props')
    crane=homes.district=='白鹤城'
    if k==19730:
        for s in (-1,1):
            t=f.sub(2.271*s,-1.012)
            stand(t,2.233,.762,.86)
            for j in (-1,0,1):sample(t.sub(j*.642,0,.862),'茶馆',k+j)
        return True
    color=LINEN[k%5] if crane and k%19 else 'bf503e' if crane else DYE[(k*17+k//11)%7]
    w=min(info['width']+.065,info['right']*2-.061,-info['left']*2-.061)
    curtain(f.sub(0,.219,2.423),max(.633,w),k,'c8502f' if k==6696 else color,
            4 if k==6696 or k==7747 else 3+k%2,.401+.028*cos(k))
    if k==6696:courtyard(p,f.h)
    for j,(a,b) in enumerate(info['bays']):
        t=f.sub((a+b)/2,-.384,.68 if crane else .603)
        w=b-a-.214
        if k==6696:
            if j==0:loom(t)
            else:
                for s in (-1,0,1):folded(t.sub(.543*s,0),k+s)
                t.b(0,0,.811,1.646,.079,.076,WOOD)
                for i in range(9):
                    u=t.sub((i-4)*.172,0,.812)
                    u.b(0,0,-.175,.097,.079,.386,DYE[i])
                    u.b(0,0,-.067,.106,.091,.029,PAPER)
                for s in (-1,1):t.b(s*.792,0,.396,.051,.076,.822,WOOD)
            continue
        if k==7747:
            from _reg_shops_crane import cake_room
            cake_room(t,j)
            continue
        if k==2033:persimmon(t);continue
        use=p.get('use')
        if k==6445:use='单车'
        if k==2035:use='箍桶'
        if k==2348:use=('酱油铺','杂货店','小吃铺','酱油铺')[j%4]
        if k==2359:use=('布店','茶馆','花店','梳子铺','伞铺')[j%5]
        if use=='楼下店铺，楼上住家':use=MARKET[(k*7+k//8)%10]
        if w<.65:
            if w>.29:pot(t,k)
            continue
        n=min(3,max(1,int(w/.894)))
        for i in range(n):
            cell=t.sub(w*((i+.5)/n-.5),.011*sin(i*4+k))
            sample(cell,use,k*17+j*3+i)
    return True
