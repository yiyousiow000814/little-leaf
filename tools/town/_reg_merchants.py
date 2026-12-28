"""Local goods for the upper settlements and outlying villages."""
from math import atan2,cos,pi,sin,tau
from mesh import shade
from trades_stock import rod,disk,face,rim,leaf,fish,box,jug,seat
from coast_trades import cones,scallop,cups,platter
from trades import cloth
from spices import lamp,kettle
from _reg_banquet import bowl,stand
from _reg_windows import (oak,wood,iron,green,blue,red,gold,colour,chalk,brick,
                          dark,stew,boot,band,tools,mushrooms,pen,pantry_item)


def yarn(t,k):
    for j in range(3):
        q=t.sub((j-1)*.176,0)
        c=colour[(j+k)%5]
        q.ball(0,0,.133,.089,c,1.168,1.557,9)
        for i in range(5):disk(q,0,0,.088+i*.02,.091,.014,shade(c,1.112),9)
        disk(q,0,0,.124,.093,.042,chalk,9)


def kite(t,k):
    t.b(0,0,.041,.354,.195,.082,wood)
    rod(t,(0,0,.036),(0,0,1.015),.013,wood,5)
    for s in (-1,1):
        t.tri((0,.023,1.046),(.326*s,.023,.703),(0,.023,.207),colour[(k+s)%5])
        rod(t,(0,.026,.699),(.324*s,.026,.703),.009,chalk)
        for j in range(3):
            h=.081+j*.07
            t.tri((0,0,h),(.052*s,.013,h+.024),(.044*s,.013,h-.022),red)


def chime(t):
    for s in [-1,1]:disk(t,s*.247,0,.01,.02,.833,wood)
    t.b(0,0,.824,.512,.044,.042,wood)
    for i in range(5):
        x=(i-2)*.083
        rod(t,(x,0,.692),(x,0,.82),.007,dark,4)
        disk(t,x,0,.248+.068*sin(3+i*1.41),.029,.461-.068*sin(3+i*1.41),gold,7)
    t.b(0,0,.147,.353,.165,.287,wood)
    t.b(0,.079,.103,.222,.047,.067,blue)


def rounded_stand(f,p,g,z):
    # Small independent tables, each tangent to its own part of a curved house.
    k=p['id'];use=p.get('use','')
    sign=-1 if k%2 else 1
    x=sign*(1.938 if k==4666 else 1.742)
    a=p['parts'][0]
    radius=min(a['w'],a['d'])*.5
    also=1 if k==2279 else 0
    for j in range(-also,2*also+1):
        pos=x if not also else [-6.42,-3.524,3.524,6.42][j+1]
        if k==2279:q=f.sub(pos,.554)
        else:
            bend=min(.722,abs(pos)/radius)*sign
            q=f.sub(sin(bend)*(radius+.502),(cos(bend)-1)*radius+.502,0,-bend)
        q=q.sub(0,0,z(q.x,q.y)-q.h)
        stand(q,1.431,.662,.719,oak)
        for i in [-1,1]:
            t=q.sub(i*.332,0,.722)
            if k==4666:lamp(t,.143+.036*i)
            elif k==4723:chime(t)
            elif k==8179:
                for n in [-1,0,1]:
                    u=t.sub(.17*n,0)
                    u.rod((0,0,0),(0,0,.151),.049,brick,.074,9)
                    for m in range(6):
                        b=m*2.4
                        leaf(u,(0,0,.135),(.111*cos(b),.082*sin(b),.251+.079*cos(4*b)),.339,green)
            elif k==4825:stew(t,k,True)
            elif k==8398:
                cloth(t,k+i)
                rod(t,(0,0,.256),(.074,.023,.453),.007,wood,4)
                t.ball(.064,.022,.426,.031,chalk,.423,3.145,6)
            elif k==2279:
                if j==0:box(t,'fish',i)
                elif j==1:box(t,'veg',i)
                else:
                    t.rod((0,0,0),(0,0,.337),.148,oak,.218,11)
                    t.ball(0,0,.336,.208,chalk,1,.538,8)
            elif use=='羊毛铺':yarn(t,k+i)
            elif use=='风筝铺':kite(t,k+i)
            elif use in ('茶馆','茶亭'):kettle(t) if i<0 else cups(t,.5,k)
            elif use in ('热汤店','餐厅'):bowl(t,k+i)
            else:pantry_item(t,k+i,use)


def sled(t):
    for s in [-1,1]:
        y=.154*s
        rod(t,(-.285,y,.042),(.216,y,.042),.018,iron)
        rod(t,(.216,y,.042),(.282,y,.173),.018,iron)
        for j in [-1,1]:disk(t,.167*j,y,.039,.024,.155,red,6)
    for j in range(5):t.b(0,(j-2)*.071,.196,.513,.066,.031,oak)
    for s in [-1,1]:rod(t,(.226,s*.149,.193),(.191,0,.474),.012,wood)


def bread_stack(t,k):
    disk(t,0,0,0,.231,.031,wood,13)
    for i in range(4):
        q=t.sub(.027*sin(i*4+k),0,.031+.055*i)
        disk(q,0,0,0,.183,.057,shade('da9551',.922+.133*cos(i*2)),13)
        c={12584:green,12739:'773e49',12477:chalk}.get(k,oak)
        if i==3:
            for j in range(9):q.ball(.119*sin(j*2.4),.087*cos(j*2.4),.061,.019,c,.736,.586,6)


def rope(t):
    for j in range(5):rim(t,0,0,.023+j*.036,.162,oak,.019,14)
    rim(t,0,0,.203,.108,oak,.016,14)
    rod(t,(.166,0,.19),(.241,.139,.023),.018,wood)


def local_sample(t,k,use,seed,index):
    if k==2:
        if index==0:kettle(t)
        else:cups(t,.5,seed)
    elif k in (2301,2523):
        if index%2:sled(t)
        elif k==2523:boot(t,seed)
        else:tools(t,k)
    elif k in (2524,8142,12660,11143):
        if index==0:stew(t,seed|1)
        else:bowl(t,seed)
    elif k in (2031,2556):
        if k==2556 and index%2==0:box(t,'veg',seed)
        else:lamp(t,.164+.048*sin(seed))
    elif k==4644:
        if index:boot(t,seed)
        else:cloth(t,seed)
    elif k==8127:
        for i in range(4):
            for j in [-1,1]:t.b(.143*j,0,.059+i*.119,.276,.157,.109,shade(brick,.911+.137*sin(seed+i+j)))
        t.b(0,.087,.286,.106,.044,.073,gold)
    elif k in (11911,12584,12739,12477):bread_stack(t,k)
    elif k==2007:scallop(t,.203,'dfa170')
    elif k==11675:band(t,green,k) if index else kettle(t,green)
    elif k in (12600,12586):band(t,'8d9f4b',seed)
    elif k==12555:
        t.b(0,0,.058,.394,.27,.116,red)
        t.b(.062,0,.112,.224,.23,.044,chalk)
        for i in range(5):t.ball(-.123,.047*(i-2),.129,.034,colour[i],1,.811,5)
        t.b(0,-.133,.22,.398,.016,.243,wood)
    elif k==11470:
        if index==0:rope(t)
        elif index==1:band(t,'94884b',seed)
        else:
            t.rod((0,0,0),(0,0,.368),.132,oak,.211,12)
            t.ball(0,0,.366,.206,chalk,1,.47,8)
    elif k in (12631,12636):tools(t,k)
    elif k==12632:
        box(t,'fruit',k)
        for s in [-1,1]:t.b(.293*s,-.128,.401,.036,.041,.804,wood)
        t.b(0,0,.568,.629,.37,.046,oak)
        for s in [-1,1]:band(t.sub(.123*s,0,.596),green if s>0 else red,seed)
    elif k==11426:
        bowl(t,k)
        for i in range(3):t.ball(.051*cos(i*2.4),.047*sin(i*2.4),.158,.043,chalk,1,1.18,6)
    elif k==12671:
        cones(t,.553,seed)
        t.ball(0,.128,.102,.084,'d7c24a',.91,1.128,8)
        t.ball(0,.128,.183,.054,'d7c24a',1,1.203,7)
    elif k==11120:
        if index==0:pen(t,seed)
        else:
            disk(t,0,0,.011,.072,.29,iron)
            t.rod((0,0,.289),(0,0,.386),.078,red,.124,10)
            disk(t,0,0,.387,.105,.021,chalk)
    elif k==12469:yarn(t,seed)
    elif k==12320:mushrooms(t,seed)
    elif k==2309:tools(t,k)
    else:return False
    return True
