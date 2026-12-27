"""Work in progress at the first twenty nonsample addresses. Metres above the tabletop."""
from craft import *


def kettle(p, x, y, dye, tea):
    a = p.sub(x,y)
    a.rod((0,0,0),(0,0,.168),.135,dye,.103,12)
    disk(a,0,0,.185,.113,.02,ivory,12)
    a.ball(0,0,.196,.033,dye,n=5)
    a.rod((.08,0,.058),(.219,0,.197),.048,dye,.026,8)
    arc(a,0,0,.144,.129,wood,.014,True,9,0,pi)
    a.rod((.06,.245,0),(.06,.245,.08),.051,pearl,.075,10)
    disk(a,.06,.245,.083,.067,.003,tea,10)


def personalize(g,p,k,w,d,h,c):
    q = p.sub(0,0,h+.002)
    metal = layer(q,'metal')
    paint = layer(q,'paint')
    cloth = layer(q,'cloth')
    ware = layer(q,'ceramic')
    if k==12101:
        q.b(0,0,.046,w*.94,d*.86,.092,straw)
        for i in range(14):
            q.b(.13+.021*i,.01,.093,.003,.18+.03*sin(i),.002,oak,rot=.2*sin(3*i))
        q.rod((-.62,.06,.137),(-.26,.06,.137),.052,coral,.035,8)
        for i in range(4):
            x = -.207+i*.055
            disk(paint,x,.066+.02*sin(i),.124,.047,.032,coral,9)
        for i in range(6):
            leaf(q,-.622,.06,.133,2.41+.26*i,.22,.051,'627d42',.064)
        knife = metal.sub(.51,-.13,.098,.26)
        knife.b(0,0,0,.323,.139,.012,'acb9bc')
        knife.b(.256,-.048,0,.205,.041,.037,tar)
    elif k==12104:
        # Keep the hand of cards. Add six bolt heads to the cable drum.
        for j in range(6):
            t = j*tau/6
            disk(metal,.486*cos(t),.486*sin(t),.041,.039,.014,iron,6)
        return False
    elif k==12105:
        for i in range(4):
            a = metal.sub((i-1.5)*.468,-.099)
            a.rod((0,0,0),(0,0,.232),.111,'8d9e9a',.151,12)
            disk(a,0,0,.237,.139,.005,'537973',12)
            arc(a,0,0,.204,.154,iron,.007,True,9,pi,2*pi)
            for j in range(5):
                x,y = .16*cos(j*2.4),.132*sin(j*2.4)
                z = .465+.089*sin(i+j)
                a.rod((0,0,.236),(x,y,z),.006,'628448',n=4)
                a.ball(x,y,z,.055,(rose,ivory,coral)[(i+j)%3],rz=.7,n=5)
        for i in range(8):
            q.rod((-.33,.185+i*.019,.009),(-.057,.185+i*.019,.009),.007,'708649',n=4)
    elif k==12107:
        disk(metal,0,0,.023,.34,.023,iron,24)
        disk(metal,0,0,.027,.287,.006,'28272a',24)
        for i in range(-4,5):
            x = i*.064
            l = sqrt(.31**2-x*x)
            metal.rod((x,-l,.041),(x,l,.041),.009,'93908b',n=5)
        for j in range(3):
            a = q.sub(0,(j-1)*.13,.073,.14)
            a.rod((-.28,0,0),(.35,0,0),.009,oak,n=5)
            for i in range(5):
                a.b((i-2)*.081,0,0,.072,.086,.054,('bb573b','81934d','eeb958')[(i+j)%3],rot=.17*i)
            cloth.b(.718,-.05,.021+j*.042,.441,.337,.042,[teal,ivory,rose][j],rot=.04*j)
    elif k==12110:
        for s in (-1,1):
            a = q.sub(0,s*.205,0,0 if s==1 else pi)
            a.b(0,0,.032,w*.94,.387,.064,oak if s==1 else wood)
            a.b(-.342,0,.086,.694,.312,.043,tar)
            for j in range(3):
                b = layer(a,'metal').sub(-.57+j*.228,0,.111,-.18+j*.16)
                for t in (-1,1):
                    disk(b,t*.043,0,.012,.04,.012,iron,12)
                    disk(b,t*.043,0,.014,.034,.003,'b5d3ce',12)
                    b.rod((t*.079,0,.01),(t*.071,-.121,.021),.005,brass,n=5)
                b.b(0,0,.007,.028,.011,.011,brass)
            for j in range(3):
                a.ball(.47+j*.127,-.077*cos(j*3),.131,.074,'ed9f32',n=6)
    elif k==12111:
        for j in range(5):
            x = (j-2)*.261
            disk(q,x,.115,.142,.081,.142,ivory if j%2 else teal,10)
            for z in (.02,.161):
                disk(q,x,.115,z,.104,.019,oak,10)
        ridge(q,[(.52,.115,.092),(.678,.269,.008),(.857,.197,.008)],.006,teal)
        return False
    elif k==12112:
        # Unvarnished cello, laid on its back with the neck along the bench.
        for x,r in ((-.622,.312),(-.357,.169),(-.157,.224)):
            disk(q,x,0,.135,r,.135,oak,16)
            disk(q,x,0,.148,r+.006,.013,straw,16)
        q.b(.375,0,.106,.925,.067,.067,wood)
        q.b(.292,0,.15,.994,.082,.023,tar)
        q.b(-.532,0,.185,.018,.166,.074,ivory)
        q.ball(.87,0,.12,.074,oak,n=7)
        for i in (-3,-1,1,3):
            y = .009*i
            ridge(metal,[(-.893,y,.151),(-.532,y,.224),(.789,y,.169)],.0027,iron)
            q.rod((.819+i*.024,-.09,.115),(.819+i*.024,.09,.115),.014,wood,n=5)
        for i in range(4):
            q.b(.39,.163+i*.062,.009,.83-.058*i,.05,.018,shade(straw,1-.106*i))
    elif k==12113:
        for i in range(4):
            x = (i-1.5)*.464
            q.b(x,-.076,.022,.43,.505,.044,wood)
            for s in (-1,1):
                q.b(x+s*.204,-.076,.072,.026,.5,.067,oak)
            for j in range(4):
                paint.b(x,-.249+j*.116,.096,.347,.108,.101,[ivory,rose,'94aa7e','e7b573'][i])
            paint.b(x,.285,.038,.086+i*.029,.1,.076,[ivory,rose,'94aa7e','e7b573'][i],rot=.57*i)
    elif k==12114:
        q.b(-.29,-.046,.198,.773,.398,.396,wood)
        metal.b(-.29,.16,.197,.705,.026,.319,iron)
        for i in range(5):
            x = -.55+.129*i
            metal.rod((x,.19,.09),(x,.19,.214+.063*sin(i)),.042,brass,.041,8)
            metal.b(x,.19,.077,.1,.055,.03,tar)
        for j in range(7):
            q.b(.55,-.264+j*.082,.02,.621,.052,.04,oak)
        for j in range(3):
            disk(metal,.27+j*.152,.317,.049,.058,.048,brass,10)
    elif k==12115:
        # Side wheels and push rail fit within the existing service table.
        for s in (-1,1):
            for t in (-1,1):
                x,y = s*(w*.5-.133),t*(d*.5-.064)
                plate(metal,x,y,.121-h,.121,iron,.042,14)
                plate(metal,x,y+.005,.121-h,.064,brass,.012,10)
            q.b(-.983,.292*s,.129,.04,.04,.258,wood)
        q.rod((-.983,-.294,.263),(-.983,.294,.263),.025,oak)
        for j in range(3):
            x = -.529+.55*j
            disk(ware,x,0,.175,.207,.175,[teal,iron,c][j],14)
            disk(ware,x,0,.195,.225,.022,ivory,14)
            disk(q,x,0,.241,.043,.046,tar,8)
    elif k==12116:
        cloth.b(.411,0,.002,.441,.321,.004,ivory)
        for i in range(22):
            a = i*tau/22
            q.b(.798+.179*cos(a),.179*sin(a),.002,.049,.015,.004,tar,rot=a)
        return False
    elif k==12117:
        for i in (-1,0,1):
            x = i*.56
            disk(ware,x,.189,.138,.069,.138,[teal,rose,c][i+1],9)
            disk(metal,x,.189,.18,.036,.043,brass,8)
            q.b(x+.208,.145,.013,.176,.031,.026,wood)
            for j in range(9):
                q.b(x+.131+j*.018,.196,.012,.008,.083,.022,straw)
        return False
    elif k==12118:
        for i in range(4):
            q.b(0,(i-1.5)*.206,.022,w*.974,.203,.044,shade(oak,.88+.06*i))
        for x in (-.828,.828):
            q.b(x,0,.055,.081,.813,.023,wood)
            for y in (-.29,.29):
                disk(metal,x,y,.072,.014,.007,iron,7)
        for i in (-1,1):
            disk(ware,i*.413,0,.084,.165,.04,ivory,14)
        kettle(ware,-.051,-.136,c,'915638')
    elif k==12119:
        q.b(0,0,.036,w*.902,d*.91,.072,iron)
        for i in range(8):
            for j in range(3):
                x,y = (i-3.5)*.244,(j-1)*.255
                a,b = .117,.122
                pane = layer(q,'mirror')
                pane.tri((x-a,y-b,.074),(x+a,y-b,.074),(x-a,y+b,.074),
                         [teal,'dba140','bd655f','7b9971'][(j+2*i)%4])
                pane.tri((x+a,y-b,.074),(x+a,y+b,.074),(x-a,y+b,.074),'b5d6cb')
        metal.b(.51,.041,.091,.442,.031,.029,brass,rot=.61)
    elif k==12120:
        for s in (-1,1):
            cloth.b(.52*s,0,.007,.793,.686,.014,ivory if s<0 else 'aac6b4')
            kettle(ware.sub(0,0,.014),s*.52,-.117,teal if s<0 else rose,
                   '592f20' if s<0 else 'dda958')
    elif k==12121:
        for j in range(3):
            a = q.sub(0,(j-1)*.268,1.08+.126*j)
            a.rod((-.974,0,0),(.974,0,0),.009,wood,n=5)
            for i in range(6):
                x = (i-2.5)*.314+.058*j
                z = -.295-.067*sin(i+j)
                a.rod((x,0,0),(x,0,z),.041,ivory,.085,7)
                for s in (-1,1):
                    a.tri((x,0,-.005),(x+.108*s,0,-.139),(x,0,-.21),rose)
                for m in (-1,0,1):
                    a.rod((x+m*.035,0,z),(x+m*.064,.028,z-.142+.041*m),.012,straw,.005,4)
            for s in (-1,1):
                a.rod((.974*s,0,0),(.974*s,0,-a.h+q.h),.014,oak,n=5)
    elif k==12122:
        cloth.b(0,0,.014,w*.96,d*.925,.028,pearl)
        cloth.rod((-.95,-.257,.109),(.437,-.257,.109),.079,ivory,n=10)
        for i in range(16):
            q.b(-.927+.074*i,.157,.031,.046,.008,.006,wood,rot=.25)
        ridge(q,[(.21,.157,.031),(.388,.249,.033),(.571,.193,.039)],.005,wood)
        metal.rod((.541,.205,.038),(.697,.128,.038),.005,iron,n=5)
        disk(q,.826,-.109,.194,.077,.166,straw,10)
    elif k==12123:
        for s in (-1,1):
            x = .592*s
            q.b(x,0,.041,.731,.566,.082,wood)
            for t in (-1,1):
                q.b(x,.258*t,.129,.731,.042,.159,oak)
                q.b(x+.343*t,0,.129,.041,.49,.159,straw)
                plate(metal,x+.314*t,.286,.137,.018,iron,.011,7)
            for i in range(4):
                a = q.sub(x+(i-1.5)*.151,0,.142,.103*i)
                a.ball(0,0,0,.064,'c48650',2.19,.83,n=5)
                a.tri((0,.106,.012),(-.065,.193,.016),(.065,.193,.016),wood)
    elif k==12124:
        for s in (-1,1):
            for t in (-1,1):
                x,y = s*(w*.5-.073),t*(d*.5-.068)
                metal.rod((1.06*x,1.06*y,.014-h),(1.04*x,1.04*y,.26-h),.041,'9dabb1',.047,8)
        a = cloth.sub(-.559,0)
        a.ball(0,0,.15,.21,ivory,.703,.761,n=8)
        a.ball(.175,.021,.267,.129,pearl,n=7)
        a.ball(-.202,0,.163,.065,pearl)
        for t in (-1,1):
            a.ball(.157,t*.063,.448,.043,ivory,1,3.27)
            a.ball(.184,t*.063,.452,.023,rose,.85,4.1)
            a.ball(.255,.021+t*.087,.276,.014,tar,n=5)
        for j in range(3):
            b = q.sub(.34,j*.162-.17,.044,j*.13)
            b.rod((-.207,0,0),(.124,0,0),.009,coral,.055,8)
            for i in range(3):
                leaf(b,.124,0,.006,(i-1)*.36,.191,.046,'75974a',.049)
    else:
        return False
    return True
