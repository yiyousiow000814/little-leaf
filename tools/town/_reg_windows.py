"""Regional shopfront stock. All counters use the local doorway datum."""
from math import sin,cos,pi,tau
from mesh import Frame,shade
from trades_stock import rod,disk,face,rim,leaf,jug,box,bread,fish,bucket,chair
from trades import volumes,cloth
from trades_show import dial
from coast_trades import cups,platter,cones
from spices import kettle,lamp
from _reg_banquet import stand,bowl

wood='875c3c'
oak='bc8857'
dark='48322b'
chalk='f7e7c6'
green='4a7965'
gold='d9a64c'
red='aa503e'
blue='58788a'
iron='394347'
brick='bd6d45'
colour=(green,red,blue,oak,gold,chalk)


def cheese(t,k):
    for j in range(3):
        q=t.sub(.018*sin(k+j),0,.112*j)
        r=.171-.011*j
        disk(q,0,0,0,r,.114,'d59843' if (j+k)%3 else 'b35236',13)
        disk(q,0,0,.111,r*.894,.008,'f9d780',13)
        for i in (-1,0,1):face(q,i*.055,r-.003,.05+.023*cos(i+j),.014,.026,'a85325',6)


def hat(t,k):
    c=colour[k%6]
    disk(t,0,0,.002,.164,.038,wood)
    disk(t,0,0,.036,.017,.27,oak)
    t.ball(0,0,.306,.121,chalk,.932,1.337,8)
    disk(t,0,0,.382,.218,.032,c,16)
    t.rod((0,0,.402),(0,0,.532),.138,c,.102,12)
    disk(t,0,0,.406,.139,.043,red if k%3==0 else gold)


def costume(t,k):
    disk(t,0,0,0,.176,.043,wood,10)
    disk(t,0,0,.04,.014,1.069,gold,7)
    t.ball(0,0,1.107,.124,chalk,.795,1.254,8)
    t.rod((0,0,.185),(0,0,.784),.262,colour[k%5],.107,10)
    t.rod((0,0,.77),(0,0,1.024),.106,colour[k%5],.149,10)
    disk(t,0,0,.687,.142,.055,oak)
    for i in (-1,1):
        rod(t,(i*.101,0,.984),(i*.256,0,.755),.054,colour[k%5],8)
        rod(t,(0,.134,.836),(.108*i,.101,.995),.018,chalk,5)
    if k==5566:t.b(.162,.147,.466,.079,.022,.115,chalk,rot=-.512)


def clocks(t,k):
    r=.208 if k%2 else .173
    t.b(0,0,.055,.521,.274,.091,wood)
    t.b(0,-.014,.281,.423,.226,.462,oak if k%3 else wood)
    if k%2:face(t,0,.106,.493,r,.214,oak)
    else:t.b(0,0,.51,.492,.246,.066,dark)
    dial(t.sub(0,.134,.321),r,k%2+1)


def boot(t,k):
    c=wood if k%2 else dark
    t.ball(0,0,.042,.184,iron,.509,.201,8)
    t.ball(.002,0,.102,.176,c,.49,.44,9)
    t.rod((.076,0,.093),(.076,0,.315),.092,c,.083,9)
    disk(t,.076,0,.299,.092,.041,oak,10)
    disk(t,.076,0,.339,.068,.009,dark,10)
    for i in range(4):rod(t,(-.019,-.047,.173+i*.029),(-.014,.051,.178+i*.029),.009,chalk,5)


def band(t,c,k):
    jug(t,.429+.085*cos(k),.106,c,8)
    disk(t,0,0,.138,.106,.085,chalk,8)
    disk(t,0,0,.423+.085*cos(k),.051,.042,wood,7)


def cask(t):
    t.rod((0,0,0),(0,0,.301),.183,wood,.226,12)
    t.rod((0,0,.301),(0,0,.603),.226,wood,.183,12)
    for u in (.081,.276,.513):disk(t,0,0,u,.222 if u==.276 else .206,.041,iron,12)
    rod(t,(0,.162,.158),(0,.272,.158),.027,gold,7)
    disk(t,0,.243,.16,.011,.067,gold,7)


def pen(t,k):
    for i in range(4):t.b(0,0,.027+i*.052,.408,.308,.051,colour[(k+i)%5],rot=.171*sin(i*1.8))
    disk(t,.113,.028,.203,.063,.139,green,9)
    for i in range(5):
        rod(t,(.113,.024,.269),(.024+.044*i,.038*cos(i),.561+.073*sin(i)),.012,colour[i],4)


def pantry_item(t,k,use,special_id=None):
    if special_id==5412:kettle(t)
    elif special_id==5445:boot(t,k)
    elif special_id==8913:pen(t,k)
    elif special_id==5566:costume(t,k)
    elif special_id==8965:cask(t)
    elif special_id==5590 or use=='房屋行':
        t.b(0,0,.359,.463,.072,.719,wood)
        for i in range(6):
            u=t.sub((i%3-1)*.134,.071,.295+(i//3)*.304)
            rim(u,0,0,0,.036,gold,.009,9,True)
            rod(u,(0,0,-.027),(0,0,-.148),.011,gold)
            u.b(.022,0,-.124,.044,.019,.018,gold)
    elif use=='奶酪铺':cheese(t,k)
    elif use=='书店':volumes(t,.618,k)
    elif use=='帽子店':hat(t,k)
    elif use in ('钟表店','钟表工坊'):clocks(t,k)
    elif use=='裁缝铺':costume(t,k)
    elif use in ('药铺','药房'):
        for i in (-1,1):band(t.sub(i*.128,0),green if i==1 else brick,k)
    elif use=='面包店':box(t,'bread',k)
    elif use=='杂货店':box(t,'fruit',k)
    elif use=='花店':bucket(t,colour[k%6],k,False)
    elif use=='洗衣店':cloth(t,k)
    elif use=='餐厅' or special_id==2335:platter(t,k)
    elif use in ('茶馆','咖啡馆'):cups(t,.494,k)
    elif use in ('店铺','楼下店铺，楼上住家') and k%2:cloth(t,k)
    else:jug(t,.523,.167,colour[k%6])


def showcase(t,w,p,j):
    k=p['id']
    use=p.get('use','')
    if w<.678:
        if w>.295:band(t,blue,k)
        return
    if special(t,w,p,j):return
    n=min(3,max(1,int(w/.736)))
    for i in range(n):
        v=t.sub((i-(n-1)*.5)*min(.774,w/n),0)
        seed=k+13*j+7*i
        if k in (5412,5445,8913,5566,8965,5590,2335):
            if i==0:pantry_item(v,k,use,k)
            elif k==5412:cups(v,.492,seed)
            elif k==5445:boot(v,seed)
            elif k==8913:volumes(v,.613,seed)
            elif k==5566:hat(v,seed)
            elif k==8965:band(v,green,k)
            elif k==2335:bowl(v,k)
            else:pen(v,k)
        else:pantry_item(v,seed,use)
    if w>1.39 and use in ('药铺','药房','书店','钟表工坊','洗衣店','奶酪铺'):
        r=min(w/2-.063,1.232)
        for x in (-r,r):t.b(x,-.147,.436,.063,.064,.879,wood)
        t.b(0,-.064,.798,r*2+.042,.412,.052,oak)
        if use=='书店':volumes(t.sub(0,-.058,.828),r*1.292,k+3)
        else:
            for i in [-1,1]:pantry_item(t.sub(i*r*.482,-.073,.828),k+5+i,use)


def hall(p,levels):
    # Leave the crossing of the two halls open to the street and port.
    k=p['id']
    fishery=k==2339
    for side in [-1,1]:
        a=p['parts'][0 if side<0 or fishery else 1]
        t=Frame(a['x'],a['y'],levels[k][0],a['angle']+pi/2 if fishery else a['angle'],'Props')
        for i in (-3,-2,-1,1,2,3):
            seed=15+i+5*side
            if fishery:q=t.sub(i*4.078,side*4.412,0,0 if side<0 else pi)
            else:q=t.sub((5.423+4.733*(abs(i)-.5))*(1 if i>0 else -1),0,0,0 if side<0 else pi)
            w=3.264 if fishery else 3.836
            if fishery:
                q.b(0,0,.396,w-.134,1.031,.809,'8d938e',True)
                q.b(0,0,.841,w,1.126,.123,'c4c6b8')
                q.b(0,0,.938,w-.093,1.013,.082,'cde1e0')
                for j in range(5):
                    u=q.sub((j-2)*.594,-.179,.98,.104*sin(j*2.44))
                    fish(u,[blue,'a37058','477879'][(j+seed)%3],.657)
                    fish(u.sub(0,.361),['b45f47',blue,'477879'][(j+i)%3],.541)
                    for v in (-1,1):
                        u.b(.149*v,.146,.037,.111,.072,.057,'e6f2e9',rot=1.31*j)
            else:
                stand(q,w,1.273,.837,oak,True)
                for j in range(5):
                    for r in (-1,1):
                        v=q.sub((j-2)*.682,r*.317,.838)
                        if i==2 and r==1:cheese(v,j)
                        elif i==-3 and r<0:band(v,green,j)
                        else:box(v,('fruit','veg','bread')[(seed+j)%3],j+seed)
            for v in (-1,1):
                disk(q,v*(w/2-.097),-.411,.802,.029,1.338,wood,7)
            q.b(0,-.411,2.136,w,.085,.084,wood)
            for x in (-1,1):
                u=q.sub(.837*x,-.411,1.734)
                rod(u,(0,0,.014),(0,0,.407),.015,iron)
                u.sub(0,0,key='PorchLight').ball(0,0,.003,.117,'ffdda1',1,1.17,8)
                u.rod((0,0,.041),(0,0,.151),.202,green if fishery else red,.067,10)

def transom(f,w,p):
    t=f.sub(0,.109,2.638)
    t.b(0,-.053,0,min(w,.799),.159,.221,wood)
    for i in (-1,0,1):
        x=i*min(.183,w*.239)
        t.ball(x,.051,0,.074,colour[(p['id']+i)%5],.411,1,7)
        disk(t,x,.051,.024,.072,.017,chalk,7)


def emblem(f,kind):
    # Small working examples on an exterior shelf with a covered bracket.
    t=f.sub(0,.226,2.298)
    t.b(0,-.069,0,.624,.392,.047,oak)
    for i in [-1,1]:
        rod(t,(i*.221,-.212,.363),(i*.221,.088,.013),.012,iron)
    q=t.sub(0,0,.028)
    if kind=='sr_kettle':kettle(q)
    elif kind=='sr_lamp':lamp(q,.128)
    elif kind=='sr_stew':
        q.rod((0,0,0),(0,0,.224),.082,iron,.164,10)
        q.rod((0,0,.227),(0,0,.273),.162,brick,.056,10)
        disk(q,0,0,.271,.026,.042,wood)
    elif kind=='sr_bread':bread(q,'d28739',1)

def mushrooms(t,k):
    from _reg_banquet import rattan
    rattan(t,.233,.146,k)
    for i in range(9):
        a=i*2.4
        u=t.sub(.159*(i/9)**.5*sin(a),.154*(i/9)**.5*cos(a))
        h=.219+.044*cos(i*2.45)
        u.rod((0,0,.082),(0,0,h),.038,chalk,.022,8)
        u.ball(0,0,h,.068,shade(brick if k%2 else oak,.87+.173*cos(i)),1,.684,8)


def stew(t,k,lid=False):
    t.rod((0,0,.011),(0,0,.289),.173,iron,.244,14)
    disk(t,0,0,.266,.249,.052,dark,14)
    for s in (-1,1):rim(t,.244*s,0,.251,.063,iron,.015,9,True)
    if lid:
        t.rod((0,0,.318),(0,0,.397),.252,wood,.13,11)
        disk(t,0,0,.396,.061,.046,dark,8)
        return
    disk(t,0,0,.314,.214,.009,'c77e43',12)
    for j in range(7):t.ball(.137*cos(j*2.4),.133*sin(j*2.4),.326,.047,colour[j%5],1,.53,5)
    rod(t,(.033,-.031,.321),(.201,-.103,.617),.017,oak)
    if k%2:t.sub(0,0,key='Steam').ball(0,0,.612,.092,'f2eade',.848,2.109,7)


def honey(t,k):
    disk(t,0,0,0,.232,.027,wood,13)
    for i in range(4):
        q=t.sub(.103*(1 if i%2 else -1),.084*(1 if i//2 else -1))
        q.ball(0,0,.096,.095,'cd7932',.947,.738,8)
        for a in range(10):
            def at(j):return .0069*j*cos(j*1.256),.0069*j*sin(j*1.256),.166-.0022*j
            rod(q,at(a),at(a+1),.007,'f5cb75',4)


def tools(t,k):
    t.b(0,-.134,.399,.58,.061,.794,wood)
    for j in range(3):
        x=(j-1)*.171
        rod(t,(x,-.072,.171+.056*j),(x,-.072,.661),.024,oak)
        t.b(x,-.074,.66,.113,.075,.063,iron)
        if j==0:t.b(x-.048,-.074,.617,.059,.067,.076,'9b9f92')
    if k==2302:
        t.b(.082,.043,.112,.257,.159,.219,red)
        t.b(-.109,.086,.114,.383,.033,.086,'a1a6a1')
        for i in range(7):t.b(-.273+.044*i,.087,.157,.021,.028,.02,iron)
        rim(t,.107,.023,.217,.104,iron,.017,9,True,pi)


def violin(t):
    for z,r in ((.154,.144),(.363,.109)):
        t.ball(0,0,z,r,'98512d',.478,1.122,9)
    t.b(0,0,.504,.054,.063,.584,dark)
    for s in (-1,1):
        rod(t,(s*.013,.076,.149),(s*.011,.042,.774),.004,chalk,4)
        t.b(s*.042,0,.739+.017*s,.038,.032,.021,gold)
    face(t,0,.07,.242,.053,.021,dark,9)


def special(t,w,p,j):
    k=p['id']
    use=p.get('use','')
    from _reg_merchants import local_sample
    n=max(1,min(3,int(w/.722)))
    for i in range(n):
        q=t.sub((i-(n-1)*.5)*min(w/n,.82),0)
        seed=k+j*7+i
        if local_sample(q,k,use,seed,i):continue
        if k==46:
            if i==1:band(q,'d99130',i)
            else:honey(q,i)
        elif k in (45,2302) or use=='木匠铺':tools(q,k)
        elif k==47:
            if i%2:jug(q,.419,.145,green)
            else:chair(q,wood if j%2 else oak,.969,j%3)
        elif use=='乐器铺':violin(q)
        elif k in (2316,8640,5227) or use=='蘑菇铺':
            if k==5227 and i==1:band(q,red,k)
            elif k in (2316,8640) and i==0:stew(q,seed)
            elif k==2316 and i==1:bowl(q,k)
            else:mushrooms(q,seed)
        elif k==2951:boot(q,seed)
        elif use=='玩具店':
            q.b(0,0,.143,.411,.229,.154,colour[seed%5])
            q.b(.112,0,.289,.193,.222,.146,green)
            disk(q,-.112,0,.213,.051,.102,iron)
            for a in (-1,1):
                for b in (-1,1):
                    face(q,.121*a,.124*b+.024,.088,.078,.048,red,9)
        else:return False
    return True
