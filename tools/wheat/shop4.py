"""Dongchakou. The roadside kitchens have a tea counter and long shared tables.
The market stalls and vehicles belong to the surveyed outdoor objects.
"""
from shop2 import (pi,tau,cos,sin,front,sit,rod,disk,ring,stand,fruit,tray,
                   firehouse,oak,wood,cream,iron,brass,green,blue,reed,brick)
from shop3 import tea_table,teapot,bowl


def wheel(t,r=.332):
    ring(t,0,0,0,r*.83,'35393c',r*.189,True,24)
    rod(t,(0,-.046,0),(0,.046,0),r*.681,'869293',20)
    for i in range(5):
        a=i*tau/5
        rod(t,(r*.464*cos(a),.041,r*.464*sin(a)),(r*.464*cos(a),.051,r*.464*sin(a)),r*.095,iron,8)
    rod(t,(0,.047,0),(0,.079,0),r*.222,brass,12)


def garage(f,z):
    # A trolley jack and two rims at the side, never in the truck opening.
    t=sit(f,-3.417,.849,z,.153)
    for i in (-1,1):
        for j in (-1,1):
            x=.449*i
            rod(t,(x,.187*j,.083),(x,.249*j,.083),.088,iron,10)
        t.b(0,.146*i,.128,1.127,.073,.149,brick)
        rod(t,(-.404,.129*i,.161),(.226,.129*i,.385),.052,brick)
    disk(t,.241,0,.371,.124,.039,iron)
    rod(t,(-.463,0,.115),(-.919,0,1.246),.031,brick)
    rod(t,(-.865,0,1.109),(-.919,0,1.246),.037,iron)
    for i in range(2):wheel(sit(f,3.274+.763*i,.571,z,-.143*i).sub(0,0,.352),.359)
    # Water for waiting drivers, with a tap and three enamel cups.
    t=sit(f,-3.57,1.287,z)
    stand(t,1.4,.513,.783)
    disk(t,-.346,0,.782,.217,.541,blue)
    disk(t,-.346,0,1.317,.236,.066,cream)
    rod(t,(-.346,.172,.923),(-.346,.297,.923),.026,brass)
    for i in range(3):
        disk(t,.063+i*.219,.022,.783,.069,.136,cream)
        disk(t,.063+i*.219,.022,.915,.059,.009,iron)
    # Fasten the wheel above the 2.86 m opening, away from tall loads.
    rod(f,(0,.181,2.963),(0,.262,2.963),.048,iron)
    wheel(f.sub(0,.258,2.963),.224)


def warehouse(f,z):
    # Separate crates for the orchard, dairy and granary.
    for i in range(3):
        t=sit(f,(4.866+1.466*i),.783,z,.027*sin(i))
        for j in range(5):t.b(0,(j-2)*.174,.091,1.327,.145,.178,oak)
        if i==0:
            for h in range(2):
                for j in (-1,1):fruit(t.sub(j*.345,0,.183+h*.323),h)
        elif i==1:
            tray(t.sub(0,0,.18),1.224,.68,.281)
            for s in (-1,1):
                for j in range(2+(s==1)):
                    disk(t,s*.289,0,.223+j*.195,.279,.187,reed)
                    ring(t,s*.289,0,.338+j*.195,.28,brick,.012)
        else:
            for j in range(4):
                x=.284 if j%2 else -.284
                y=.206 if j//2 else -.206
                t.ball(x,y,.485,.273,'e2cd9f',.787,1.331,9)
                t.rod((x,y,.656),(x+.042,y,.896),.193,cream,.072,10)
                disk(t,x+.029,y,.857,.095,.036,wood)


def clinic(f):
    t=f.sub(0,.241,2.662)
    t.b(0,0,0,.491,.066,.526,cream)
    for s in (-1,1):
        t.b(0,.05,0,.394 if s<0 else .139,.044,.394 if s>0 else .139,green)
    # A shaded waiting bench below the line of the sill.
    t=f.sub(2.423,.502)
    stand(t,2.312,.476,.394,green)
    for x in (-.994,.994):t.b(x,-.204,.426,.065,.058,.681,wood)
    for h in (.557,.702):t.b(0,-.204,h,2.343,.047,.116,green)


def fuel_counter(f,z):
    # An enamel oil-drop pictogram, with vacuum jugs for take-away drinks.
    t=f.sub(0,.237,2.686)
    ring(t,0,0,0,.251,blue,.047,True,20)
    t.ball(0,0,-.053,.132,reed,.351,.926,12)
    t.tri((-.119,0,-.018),(0,0,.189),(.119,0,-.018),reed)
    t=sit(f,-2.662,.435,z)
    stand(t,1.453,.536,.941,'778c90')
    for i in range(3):
        x=(i-1)*.363
        disk(t,x,0,.942,.123,.327,[iron,brick,blue][i])
        disk(t,x,0,1.266,.127,.051,cream)
        disk(t,x,0,1.316,.076,.054,iron)
        ring(t,x+.133,0,1.127,.081,iron,.017,True,12)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (2002,2098,2099,2295,2311,2438,2484,11258,11259,16587):return
    f=front(p,g,levels)
    if k==2002:
        # Set the long table outdoors on the garden side of the front fence.
        # The counter remains in the shade, with an aisle to the door.
        tea_table(sit(f,-5.36,1.087,z),4.939)
        buffet=f.sub(-5.446,-1.523)
        stand(buffet,3.824,.597,.861,blue)
        for i,c in enumerate((iron,brick,green)):
            x=-1.418+.461*i
            disk(buffet,x,0,.862,.186,.278,c,16)
            disk(buffet,x,0,1.141,.195,.026,cream,16)
            buffet.ball(x,0,1.192,.042,brass,1,.868)
            ring(buffet,x,0,.964,.187,brass,.009)
        for i in range(5):
            bowl(buffet,.276+.299*i,.083,.863,.107,False)
        teapot(buffet.sub(.034,-.052,.862,-.671),.159)
        stand(f.sub(-1.956,-.527),1.231,.864,1.013,blue)
        teapot(f.sub(-1.948,-.491,1.022),.29)
        for i in range(4):bowl(f,-2.32+.233*i,-.189,1.015,.079,False)
    elif k==11258:
        for s in (-1,1):
            tea_table(f.sub(s*2.845,-1.073),3.216,True)
        # The mapped garage and lowered kerb occupy the left apron.
        # Seat the street table from behind; the pavement stays passable.
        tea_table(sit(f,2.997,.938,z,pi),2.966,True)
    elif k==2311:garage(f,z)
    elif k==2295:clinic(f)
    elif k==16587:fuel_counter(f,z)
    elif k==2438:firehouse(f,-1)
    elif k in (2099,2484):warehouse(f,z)
    elif k==11259:
        t=sit(f,-2.921,.651,z)
        stand(t,2.627,.662,.547,blue)
        for i in range(3):fruit(t.sub((i-1)*.827,0,.552),i)
        for j in range(8):
            x=-1.1+.31*j
            disk(t,x,-.156,.061,.102,.211,reed if j%2 else brick)
            disk(t,x,-.156,.266,.092,.025,cream)
    else:
        # A hitching post for the roadside inn.
        for x in (-2.171,-1.223):
            disk(f,x,.642,-.291,.063,1.256,wood)
            ring(f,x,.703,.888,.077,iron,.015,True)
        rod(f,(-2.281,.643,.768),(-1.143,.643,.768),.059,oak)
