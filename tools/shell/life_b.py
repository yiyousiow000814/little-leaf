"""Household work and keepsakes, 12125–12146. Dimensions in metres."""
from craft import *

clay = 'c46b49'
blue = '47668d'
gold = 'e9a745'
dyes = [blue,teal,'88ad82',gold,clay,rose,'955f79']
signs = (-1,1)


def bowl(q,x,y,z,r,c):
    lathe(q,x,y,z,[(0,.59*r),(.46*r,r),(.49*r,.91*r),(.16*r,.68*r)],c,10)
    disk(q,x,y,z+.17*r,r*.69,.012,shade(c,.84),10)


def preserve(q,x,y,c):
    disk(q,x,y,.168,.071,.168,c,10)
    disk(q,x,y,.124,.073,.043,ivory,10)
    q.rod((x,y,.164),(x,y,.193),.086,straw,.069,9)
    disk(q,x,y,.202,.073,.011,wood,10)


def brolly(p,x,y,r,h,c):
    # Folded facets, alternating fabric panels, hook and ceiling cord.
    q=p.sub(x,y,h)
    q.rod((0,0,-.36),(0,0,.038),.009,wood,n=5)
    q.rod((0,0,.03),(0,0,3.14-h),.004,tar,n=4)
    arc(q,.04,0,-.36,.04,wood,.009,True,6,pi,tau)
    for i in range(16):
        def rim(j):
            t=tau*j/16
            u=r*(1 if j%2 else .909)
            return (u*cos(t),u*sin(t),-r*(.526 if j%2 else .447))
        q.tri((0,0,0),rim(i),rim(i+1),shade(c if i//2%2 else ivory,.93 if i%2 else 1.))


def personalize(g,p,k,w,d,h,c):
    if not 12125<=k<=12146:
        return False
    q=p.sub(0,0,h+.002)
    metal=layer(q,'metal')
    cloth=layer(q,'cloth')
    if k==12125:
        # Copper preserving pan, ladle and more jars than fit in one row.
        a=metal.sub(-.518,0)
        lathe(a,0,0,0,[(0,.207),(.073,.312),(.307,.338),(.309,.316),(.122,.297)],'bf673f',16)
        disk(a,0,0,.212,.305,.012,'982e35',16)
        for s in signs:
            a.b(.371*s,0,.26,.123,.057,.047,wood)
        a.rod((.116,.028,.192),(.35,.237,.507),.018,oak)
        for i in range(13):
            preserve(q,.106+.193*(i%5),-.222+.211*(i//5),['9b3945','db813c','ae5866'][i%3])
    elif k==12126:
        # Extension leaf and places set for six, including the two little ones.
        q.b(0,0,.006,.614,d-.021,.012,'d19c67')
        for s in signs:
            q.b(s*.311,0,.005,.008,d-.03,.01,tar)
            for j in range(3):
                x=(j-1)*.686
                z=.012 if j==1 else 0
                bowl(q,x,s*.235,z,.105 if j==2 else .159,ivory if j<2 else gold)
                q.rod((x+.194,s*.102,z+.011),(x+.194,s*.346,z+.011),.01,wood,n=5)
                q.ball(x+.194,s*.109,z+.015,.031,wood,1.43,.34,5)
    elif k==12127:
        # Inverted skiff on a building board. Each owner has painted a lid portrait.
        a=q.sub(0,-.207)
        skin(a,[[(x,u*v,z*v) for u,z in [(-.181,0),(-.115,.147),(0,.211),(.115,.147),(.181,0)]]
                for x,v in [(-.998,.065),(-.684,.773),(0,1),(.69,.834),(.983,.084)]],
             lambda i,j:teal if j in (1,4) else straw,False)
        for j in range(3):
            b=q.sub((j-1)*.617,.209)
            b.b(0,0,.062,.409,.253,.124,dyes[j])
            b.b(0,-.128,.223,.409,.024,.229,oak)
            plate(b,0,-.106,.225,.084,ivory,.013,12)
            for s in signs:plate(b,.032*s,-.099,.231,.009,iron,.009,6)
            b.b(0,-.093,.277,.138,.014,.023+j*.019,[wood,tar,clay][j])
            b.rod((-.139,.03,.141),(.141,.03,.141),.021,iron,n=6)
    elif k==12128:
        # Tied cupboards and two little feeding bowls.
        from home_layouts import layout
        for tag,x,y,axis,width,depth in layout(k):
            if tag not in ('chest','wardrobe'):continue
            a=g.sub(x,y,0,axis*pi/2)
            z=.42 if tag=='chest' else .873
            face=(depth-.12)/2+.046
            for s in signs:
                a.rod((-.165,face,z+s*.028),(.165,face,z-s*.028),.012,straw,n=5)
                a.rod((0,face,z),(.083*s,face+.024,z-.117),.011,straw,n=5)
                a.b(.162*s,face-.026,z,.031,.077,.162,wood)
        for s in signs:
            bowl(q,.444*s,.06,0,.144,rose if s==1 else teal)
            q.ball(.444*s,.06,.114,.081,gold)
        for i in range(3):q.b(0,0,.042+.083*i,.081,.081,.081,dyes[i],rot=.16*i)
    elif k==12129:
        # Keep the half-played chessboard visible under open gauze.
        for i in range(11):
            a=(i-5)*.067
            for s in signs:
                line(q,[(a,-.343*s,.01),(.814*a,-.224*s,.228),(0,0,.302),
                        (s*.224,.814*a,.228),(s*.343,a,.01)],.0035,straw,3)
        for s in signs:
            q.b(0,.34*s,.014,.689,.017,.028,oak)
            q.b(.34*s,0,.014,.017,.689,.028,oak)
        q.ball(0,0,.318,.029,brass)
        return False
    elif k==12130:
        for s in signs:
            for j in range(6):
                brolly(p,s*(.525+.409*(j%2)),(j//2-1)*.577,.199+.022*(j%2),
                       2.458+.125*(j%3),dyes[(j+2*s)%7])
        for i in range(5):
            q.rod((-.69,.07*i-.145,.018),(.68,.07*i-.122,.018),.012,oak,n=4)
        cloth.b(.804,0,.025,.237,.495,.05,blue)
    elif k==12131:
        for s in signs:
            for t in signs:
                a=cloth.sub(s*(w/2-.084),t*(d/2-.074))
                roundbox(a,0,0,-.029,.218,.194,.118,'e3b77a',.043)
                for j in range(4):
                    a.ball((j-1.5)*.029,t*.061,.029,.009,'a66a42',1.53,.36,4)
        bowl(q,0,0,0,.219,teal)
        for i in range(4):q.ball(.105*cos(i*1.57),.105*sin(i*1.57),.136,.077,dyes[i+1])
    elif k==12132:
        # The old man's spectacles, polishing cloth and telescope.
        cloth.b(-.39,.039,.011,.424,.321,.022,'a0c4b5',rot=-.189)
        a=q.sub(-.385,.038,.033,.132)
        for s in signs:
            arc(a,s*.062,0,.01,.051,brass,.005,n=10)
            a.rod((s*.11,0,.013),(s*.086,-.134,.014),.006,wood,n=4)
        a.b(0,0,.012,.033,.008,.009,brass)
        for i,r in enumerate([.049,.063,.074]):
            x=.081+.193*i
            metal.rod((x,0,.075),(x+.201,0,.075),r,brass if i%2==0 else iron,n=10)
        metal.rod((.669,0,.075),(.684,0,.075),.058,'6991a4',n=10)
    elif k==12133:
        cloth.b(0,0,.014,2.098,.771,.028,ivory)
        for i in range(6):
            cloth.b(-.623,0,.052+.049*i,.527,.535,.047,pearl,rot=.03*sin(i*3))
        a=metal.sub(.146,.012,.073,.231)
        a.rod((-.137,0,.064),(.196,0,.064),.121,iron,.042,6)
        line(a,[(-.091,0,.126),(-.077,0,.243),(.081,0,.243),(.129,0,.113)],.026,wood)
        for i in range(4):
            z=.081+.022*(i%3)
            disk(q,.684+.081*i,-.146,z,.033,z-.028,straw,8)
            disk(q,.684+.081*i,-.146,z+.016,.004,.021,tar,4)
    elif k==12134:
        # Shaped loaves, rolling pin and flour-dusted apron bibs.
        q.b(-.26,0,.023,1.385,.629,.046,oak)
        for i in range(5):
            x=-.81+i*.254
            q.ball(x,-.078,.113,.117,'e9bc79',1.41,.624,8)
            for j in range(-1,2):
                q.b(x,-.078+.058*j,.183-.012*abs(j),.099,.014,.011,ivory,rot=.324)
        q.rod((-.832,.201,.111),(.382,.201,.111),.064,wood,n=9)
        for j in range(5):
            cloth.b(.763,0,.018+.036*j,.367,.456,.034,dyes[j])
        for j in range(6):cloth.ball(.756+.124*cos(j),.117*sin(j*1.4),.18,.024,pearl,1.4,.22,5)
    elif k==12135:
        for s in signs:
            x=.58*s
            q.rod((x,.023,0),(x,.023,.349),.241,wood,.289,12)
            disk(q,x,.023,.355,.268,.009,clay if s==1 else blue,12)
            for z,r in [(.094,.259),(.309,.289)]:disk(metal,x,.023,z,r,.027,iron,12)
            q.rod((s*.984,-.307,0),(s*.984,-.307,1.135),.025,wood)
        q.rod((-1,-.308,1.116),(1,-.308,1.116),.019,oak)
        for i in range(7):
            x=(i-3)*.263
            cloth.b(x,-.307,.805,.237,.032,.636,dyes[i])
            cloth.b(x,-.307,.483,.235,.036,.057,shade(dyes[i],.734))
            q.ball(x,-.307,.399,.012,'76aabb',1,1.9,4)
    elif k==12136:
        a=metal.sub(-.36,0)
        a.rod((0,0,0),(0,0,.512),.262,'8a9c9a',.299,16)
        disk(a,0,0,.516,.278,.009,gold,16)
        for i in range(-4,5):
            x=i*.057
            y=sqrt(.276**2-x*x)
            a.rod((x,-y,.529),(x,y,.529),.006,iron,n=4)
        a.rod((.265,0,.149),(.432,0,.149),.029,brass)
        a.rod((.428,0,.149),(.428,0,.041),.009,gold)
        bowl(q,.072,0,0,.123,ivory)
        for i in range(6):preserve(q,.442+.182*(i%3),-.113+.222*(i//3),gold)
        cloth.b(.485,.321,.018,.403,.119,.036,teal,rot=-.161)
    elif k==12137:
        # North light, a sea study, and pigmented brushes.
        a=q.sub(0,-.105)
        for s in signs:
            a.rod((s*.526,.17,.015),(s*.286,0,1.029),.026,oak,n=5)
        a.b(0,.156,.657,1.058,.045,.686,wood)
        a.b(0,.181,.667,.997,.018,.629,'97c3ce')
        a.b(0,.193,.49,.996,.012,.257,teal)
        a.tri((-.258,.206,.546),(.141,.206,.546),(-.105,.206,.918),ivory)
        a.ball(.286,.199,.828,.084,gold,.14,1)
        disk(q,.772,0,.178,.084,.178,clay,10)
        for i in range(5):
            x=.696+.042*i
            q.rod((.77,0,.169),(x,.021,.419),.009,oak,n=4)
            q.ball(x,.021,.419,.018,dyes[i],1,2.1,5)
            disk(q,-.77+.14*cos(i),.123*sin(i),.007,.043,.006,dyes[i],7)
    elif k==12138:
        # Keep the existing suspended net. A shuttle and repaired floats lie in front.
        for i in range(4):
            x=-.663+.166*i
            q.ball(x,.192,.069,.069,coral if i%2 else ivory)
            q.rod((x-.084,.192,.066),(x+.084,.192,.066),.012,wood)
        for s in signs:q.b(.47,.159+s*.037,.016,.586,.024,.032,oak)
        for i in range(9):q.b(.312+.031*i,.159,.032,.025,.117,.037,'7d9984')
        return False
    elif k==12139:
        # Broad silk fish, bamboo spine and trailing forked tail.
        a=cloth.sub(0,0,1.019)
        for s in signs:
            a.rod((s*.457,0,.051),(s*.457,0,3.14-h-1.019),.005,oak,n=4)
            a.tri((-.59,0,0),(-.925,0,.267*s),(-.826,0,0),clay)
            a.tri((0,0,.242*s),(-.337,0,.411*s),(-.248,0,.139*s),gold)
        a.ball(.048,0,0,.712,teal,.168,.414,10)
        for s in signs:
            a.ball(.441,s*.091,.052,.078,pearl,.25,1)
            a.ball(.449,s*.111,.06,.043,iron,.26,1)
            for i in range(3):
                a.ball(-.323+.219*i,s*.104,0,.047,ivory,.38,4-i*.24,6)
        for i in range(8):
            q.rod((-.782,i*.043-.219,.017),(.671,i*.055-.204,.017),.009,straw,n=4)
    elif k==12140:
        metal.b(0,0,.008,w-.049,d-.034,.016,'a3b2b2')
        for i in range(3):
            x=(i-1)*.52
            a=q.sub(x,.204,.018,.079*(i-1))
            a.rod((-.174,0,.023),(.032,0,.023),.024,dyes[i],n=7)
            a.rod((.032,0,.023),(.164,0,.023),.032,'93a2ac',.005,5)
            for j in range(4):a.b(-.136+.039*j,0,.043,.009,.023,.011,ivory)
        for i in range(12):
            q.ball((i%6-2.5)*.267,-.245+.175*(i//6),.063,.091,'8d9387',.851,.556,6)
            q.ball((i%6-2.5)*.267,-.245+.175*(i//6),.097,.079,ivory,.776,.19,6)
    elif k==12141:
        a=q.sub(0,-.198)
        roundbox(a,0,0,.594,1.363,.104,1.162,wood,.078)
        roundbox(layer(a,'mirror'),0,.062,.594,1.252,.027,1.056,'b6d5d6',.076)
        q.b(-.281,.209,.019,.392,.04,.035,tar)
        for i in range(16):q.b(-.461+.024*i,.148,.019,.009,.099,.019,tar)
        for s in signs:
            arc(metal,.175,.17+s*.063,.015,.052,iron,.011,n=8)
            metal.rod((.211,.17+s*.047,.016),(.535,.17-s*.079,.018),.012,iron,.005,5)
        for i in range(3):
            disk(q,.805,i*.169-.19,.256,.061,.256,dyes[i],9)
            disk(q,.805,i*.169-.19,.297,.032,.045,brass,8)
    elif k==12142:
        # One end of the work island clears both dining chairs and pendant.
        a=p.sub(.799,.805)
        for s in signs:
            a.rod((s*.212,0,.445),(s*.212,0,3.141),.016,straw,n=6)
            a.ball(s*.212,0,.449,.033,wood)
        roundbox(a,0,0,.496,.531,.285,.056,clay)
        for i in range(6):
            q.b(.59*cos(i),.219*sin(i),.067,.134,.134,.134,dyes[i],rot=.314*i)
    elif k==12143:
        # Separate offcuts, newly pierced buttons and a small hand drill.
        for i in range(7):
            x=(i-3)*.091
            disk(q,x,.371,.019,.039,.019,pearl,10)
            for s in signs:disk(q,x+.011*s,.371,.021,.005,.004,tar,5)
        q.rod((-.853,.37,.024),(-.481,.37,.024),.012,iron)
        q.rod((-.881,.37,.029),(-.648,.37,.029),.029,wood)
        return False
    elif k==12144:
        q.b(0,0,.023,w-.084,d-.053,.046,'73503a')
        for i in range(24):
            x=(i%8-3.5)*.247
            y=(i//8-1)*.249
            q.ball(x,y,.118,.105,wood if i%3 else oak,.89,1.06,5)
            a=q.sub(x,y,.199,i*2.41)
            for s in signs:
                a.tri((0,0,0),(.065*s,-.042,.111),(.146*s,0,.217+.083*sin(i)),teal)
                a.tri((0,0,0),(.065*s,.016,.115),(.146*s,0,.217+.083*sin(i)),'759943')
    elif k==12145:
        # Existing half-step motif. Tapered weaving sword and trimmed rushes.
        for i in range(6):
            q.rod((-.886,-.29+.037*i,.023),(-.144,-.258+.038*i,.023),.007,straw,n=4)
        a=q.sub(.433,.119,.018,.184)
        a.b(0,0,.015,.634,.072,.03,wood)
        a.rod((-.334,0,.014),(-.494,0,.014),.021,oak,.005,5)
        return False
    elif k==12146:
        disk(metal,0,0,.032,.163,.032,iron,14)
        disk(q,0,0,.069,.314,.039,oak,24)
        for i in range(7):
            a=q.sub(0,0,0,i*tau/7)
            bowl(a,.467,0,0,.103,dyes[i])
            for y in (.121,.137):a.b(.452,y,.009,.187,.008,.013,wood)
        for i in range(3):
            a=q.sub(0,0,.069,i*tau/3)
            bowl(a,.166,0,0,.125,ivory)
            a.ball(.166,0,.064,.069,dyes[i+2],1.19,.773)
    return True
