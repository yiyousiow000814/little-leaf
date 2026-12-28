"""Local goods for the upper settlements and outlying villages."""
from math import atan2,cos,pi,sin,tau
from mesh import Frame,shade
from shapely.geometry import Point,Polygon
import shapely as sh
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


def rounded_stand(f,p,g,z,obstacles,roads):
    # Tangent to the survey perimeter, not a nominal radius. Keep rain
    # barrels, the threshold and the garage apron free of merchandise.
    k=p['id'];use=p.get('use','')
    ring=sh.orient_polygons(g,exterior_cw=True)
    edge=min(sh.get_parts(ring),key=lambda part:part.distance(Point(f.x,f.y))).exterior
    at=edge.project(Point(f.x,f.y))
    barrel=Point(f.at(1.294,.478)[:2])
    door=Polygon([f.at(x,y)[:2] for x,y in ((-.935,-.17),(.935,-.17),(.935,1.74),(-.935,1.74))])
    spots=[]
    for j,pos in enumerate((-1.847,-2.482,2.61,-3.091,3.213) if k!=2279 else (-6.42,-3.524,3.524,6.42)):
        u=edge.interpolate((at+pos)%edge.length)
        l,r=[edge.interpolate((at+pos+off)%edge.length)for off in (-.53,.53)]
        q=Frame(u.x,u.y,f.h,atan2(r.y-l.y,r.x-l.x),'Props').sub(0,.532)
        area=Polygon([q.at(x,y)[:2] for x,y in ((-.74,-.339),(.74,-.339),(.74,.339),(-.74,.339))])
        if (area.intersects(g) or area.intersects(door) or area.distance(barrel)<.449 or
            len(obstacles.query(area,predicate='intersects')) or len(roads.query(area,predicate='intersects'))):
            continue
        # The circular houses stand on hills. Sample the full tabletop and
        # favour a gentler side of the lot before cutting each leg to length.
        heights=[z(*q.at(x,y)[:2]) for x in (-.712,0,.712) for y in (-.33,0,.33)]
        span=max(heights)-min(heights)
        if span>1.297:continue
        floor=max(heights[4],max(heights)-.232)
        spots.append((span+j*.036,j,q.sub(0,0,floor-q.h)))
    for _,j,q in sorted(spots):
        stand(q,1.431,.662,.719,oak,ground=z)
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
        if k!=2279:break
    if not spots:
        from _reg_windows import transom
        transom(f,1.13,p)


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

WORKSHOPS={2011,2028,2172,2181,2309,2186}
OUTSIDE={2007,11506,12631,12636,12660,11426,12671,11338,12320,12056}


def workshop(f,k):
    # The two-metre shop recess is open at the street. Clear the centre
    # to allow access to the workbench and racks on either side.
    if k in (2011,2172):
        t=f.sub(-.813,-1.202)
        disk(t,0,0,0,.41,.627,brick,14)
        disk(t,0,0,.619,.434,.067,wood,14)
        t.rod((0,0,.678),(0,0,.923),.257,iron,.514,16)
        disk(t,0,0,.909,.464,.024,green,16)
        for i in range(33):
            a=i*2.4
            u=t.sub(.366*(i/33)**.5*cos(a),.366*(i/33)**.5*sin(a),.935,a)
            leaf(u,(0,0,0),(.078,.019,.023+.018*cos(i*2)),.289,'849a54')
        rod(t,(-.114,.059,.961),(.584,.113,1.369),.024,oak)
        t.b(-.078,.069,.972,.204,.127,.024,oak)
        t.b(0,.398,.238,.359,.062,.249,dark)
        from _reg_banquet import rattan
        rattan(f.sub(.938,-.762),.336,.444,3)
    elif k in (2028,2181):
        t=f.sub(-.521,-1.201)
        disk(t,0,0,0,.571,.423,'866f59',16)
        disk(t,0,0,.412,.633,.176,'b3a188',20)
        disk(t,0,0,.582,.546,.051,'797043',20)
        disk(t,0,0,.612,.467,.298,'95816b',20)
        disk(t,0,0,.897,.095,.212,wood,8)
        rod(t,(0,0,1.028),(.917,.107,1.079),.043,oak)
        for i in range(13):
            a=i*.479
            t.ball(.5*cos(a),.5*sin(a),.661,.033,'6e783c',1,.743,5)
        jug(f.sub(1.068,-1.229),.729,.271,brick)
    elif k==2186:
        t=f.sub(-.156,-1.418)
        stand(t,2.358,.669,.793,oak)
        for j in range(4):
            q=t.sub((j-1.5)*.505,0,.827)
            q.b(0,0,.027,.328,.21,.057,dark)
            r=.153+.049*sin(j)
            face(q.sub(0,0,key='Glass'),0,.016,r+.021,r,.046,'aad6dc',20)
            rim(q,0,0,r+.021,r,gold,.014,18,True)
            rod(q,(-r*.641,.03,r),(-r*.313,.03,1.684*r),.012,chalk)
    else:
        t=f.sub(0,-1.754)
        t.b(0,0,1.15,2.929,.092,2.202,wood)
        for i in range(9):
            q=t.sub(.298*(i-4),.074,1.878-.143*cos(i))
            rim(q,0,0,0,.064,iron,.018,9,True)
            rod(q,(0,0,-.048),(0,0,-.416),.026,iron)
            q.b(0,0,-.444,.113,.059,.067,iron)
        stand(t.sub(0,.413),2.79,.676,.842,oak,True)
        for j in range(3):
            u=f.sub(-1.146,-.599,.108+.226*j)
            rim(u,0,0,0,.241,'363837',.105,14)


def board(t,k,c):
    # Hand-shaped board, tapered nose and tail with a diagonal scarf joint.
    def v(j,s,y):
        width=.246*(sin(pi*j/14)**.59)
        x=s*width
        z=j*.139
        return x,y-z*.128,z
    for j in range(14):
        for y in (-.043,.043):
            t.q(v(j,-1,y),v(j,1,y),v(j+1,1,y),v(j+1,-1,y),c)
        for s in (-1,1):t.q(v(j,s,-.043),v(j,s,.043),v(j+1,s,.043),v(j+1,s,-.043),chalk)
    rod(t,(0,.047,.062),(0,-.192,1.886),.011,chalk,5)
    for h in (1.521,1.583):
        t.q((-.189,.054-.128*h,h),(.189,.054-.128*h,h),(.18,.049-.128*h,h+.039),(-.18,.049-.128*h,h+.039),red)
    if k==12631:
        pts=[(-.241,.804),(-.129,.898),(.003,.859),(.119,.972),(.239,.914)]
        for (x,z),(a,b) in zip(pts,pts[1:]):
            rod(t,(x,.052-z*.128,z),(a,.052-b*.128,b),.023,wood)


def outdoor(info,f,k,z):
    import reg_homes
    depth=reg_homes.galleries.get(k,0) if k in (12631,12636,12660,12056) else 0
    def at(x,y=.526):
        if depth:return f.sub(x,min(y,depth-.252))
        return f.sub(x,y,z(*f.at(x,y)[:2])-f.h)
    if k in (2007,11506):
        t=at(2.439)
        seat(t,1.727,.46,wood)
        for s in (-1,1):rod(t,(.739*s,-.178,.343),(.739*s,-.221,.862),.033,oak)
        t.b(0,-.203,.823,1.69,.063,.114,wood)
        u=f.sub(2.143,-.292,.606)
        lamp(u,.15)
    elif k in (12631,12636):
        s=1 if k==12631 else -1
        for j in range(3):
            board(at(s*(1.431+.538*j),.356+.061*cos(j)),k,[blue,oak,green][j])
    elif k==12660:
        for i in range(6):boot(at(1.417+.348*i,.473+.031*sin(i)).sub(0,0,0,1.548+.138*cos(i)),i//2)
    elif k==11426:
        # Leave the outer corner for the roof drain and its open water jar.
        for i in range(2):
            u=at(1.437+.688*i,.531)
            h=.729+.119*cos(i)
            jug(u,h,.284,brick if i%2 else wood)
            disk(u,0,0,h-.012,.169,.064,oak,12)
            disk(u,0,0,h+.048,.054,.049,wood,8)
    elif k==12671:
        for x in (1.775,3.522):
            u=at(x,.442)
            disk(u,0,0,-.146,.172,.254,iron,9)
            disk(u,0,0,.094,.043,.582,wood,8)
            disk(u,0,0,.67,.316,.064,green,16)
            cones(u.sub(0,0,.734),.613,k)
            for s in (-1,1):seat(at(x+.596*s,.456),.302,.453,oak)
    elif k==11338:
        for j in range(3):
            u=at(-1.696-.763*j)
            u.b(0,0,.217,.656,.533,.444,wood)
            if j%2:band(u.sub(0,0,.449),green,4)
            else:box(u.sub(0,0,.444),'fruit',j)
    elif k==12320:mushrooms(at(-1.182,.531),k)
    elif k==12056:
        for s in (-1,1):
            u=at(1.824+.501*s,.278)
            u.b(0,0,.395,.056,.079,1.04,wood)
            rod(u,(0,0,.861),(0,.146,.861),.024,iron)
            q=u.sub(0,.119,.339)
            q.rod((0,0,0),(0,0,.329),.129,red,.192,12)
            disk(q,0,0,.32,.198,.027,iron,12)
            disk(q,0,0,.347,.168,.009,dark,12)
            rim(q,0,0,.321,.192,iron,.013,11,True,pi)
