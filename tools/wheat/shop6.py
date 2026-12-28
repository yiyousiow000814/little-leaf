"""Dukou ferry village. Wooden ticket bench, tug bell and hand-laid ropewalk."""
from shop2 import (pi,tau,cos,sin,front,sit,rod,disk,ring,stand,fruit,tray,
                   steam,firehouse,oak,wood,cream,iron,brass,green,blue,reed,brick)
from shop3 import fish_pot
from shop5 import paddle,drying_net


def bench(t,w):
    for i in range(4):t.b(0,(i-1.5)*.124,.447,w,.118,.056,oak)
    for s in (-1,1):
        x=s*(w/2-.241)
        for y in (-.171,.171):t.b(x,y,.171,.088,.079,.516,wood)
        t.b(x,-.208,.67,.084,.078,.606,wood)
    for z in (.666,.831):t.b(0,-.212,z,w,.061,.144,blue)


def coil(t,r=.314):
    for j in range(5):
        ring(t,.01*sin(j),0,.022+.039*j,r+.021*sin(2.043*j),'d3aa6a',.023,False,19)
    v=(r,0,.151)
    for j in range(9):
        u=(r+.044*j,.193*sin(j*.461),max(.023,.15-j*.046))
        rod(t,v,u,.022,'d3aa6a')
        v=u


def pedestal(t):
    for s in (-1,1):
        t.b(0,s*.232,.503,.161,.152,1.195,wood)
        rod(t,(0,s*.239,.756),(.381,s*.249,-.097),.061,wood)
        rod(t,(0,s*.239,.756),(-.381,s*.249,-.097),.061,wood)
    t.b(0,0,1.041,.206,.714,.189,oak)
    for x in (-.176,.176):rod(t,(x,0,1.1),(x,0,1.57),.031,iron)


def ropewalk(f):
    # Three distinctly coloured plies. Their phase is continuous over
    # thirty-eight metres from the spindle to the travelling hook.
    for x in (-18.756,-10.26,-3.843,3.843,10.26,18.756):
        pedestal(f.sub(x,-1.326))
    for i in range(3):
        def at(j):
            a=j*.392+i*tau/3
            return -18.756+37.512*j/484,-1.326+.048*sin(a),1.244+.048*cos(a)
        for j in range(484):rod(f,at(j),at(j+1),.049,['d3a767','b08652','ecc387'][i],5)
    for s in (-1,1):
        t=f.sub(18.756*s,-1.326,1.241,pi/2)
        rod(t,(0,-.443,0),(0,.443,0),.079,iron,10)
        ring(t,0,.336,0,.526,brick,.043,True,24)
        for j in range(8):
            rod(t,(0,.336,0),(.524*cos(j*pi/4),.336,.524*sin(j*pi/4)),.021,oak)
    for i in range(4):coil(f.sub(-15.576+8.461*i,-.447,.024,.486*i),.318)
    # Two bundles hang loose over the spindle while the three plies twist.
    for j in range(2):
        q=f.sub(17.431-j*.757,-.092)
        for r in (.292,.311,.332):
            ring(q,0,0,.883,r,'c79c66',.021,True,21)
        rod(q,(0,0,1.181),(.021,0,1.353),.032,wood)
        rod(q,(.021,0,1.353),(.021,-1.238,1.353),.029,oak)
        rod(q,(.021,-1.238,1.355),(.021,-1.238,.05),.032,wood)
        for i in (-1,1):rod(q,(i*.042,0,1.141),(i*.034,0,1.251),.015,brick)


def boatbell(f):
    t=f.sub(0,-3.141)
    for s in (-1,1):
        t.b(.771*s,0,1.264,.159,.171,2.829,wood)
        rod(t,(.763*s,0,1.985),(.254*s,0,2.601),.061,oak)
        bench(t.sub(s*3.407,0),3.614)
    t.b(0,0,2.684,2.051,.203,.177,wood)
    rod(t,(0,0,2.605),(0,0,2.337),.052,iron)
    t.rod((0,0,1.723),(0,0,2.361),.427,brass,.209,22)
    t.rod((0,0,1.633),(0,0,1.77),.522,brass,.399,22)
    ring(t,0,0,1.684,.512,'edb15d',.025,False,24)
    t.ball(0,0,1.561,.093,iron,1,1.519)
    rod(t,(0,0,1.529),(.147,.286,.804),.029,reed)
    ring(t,.147,.293,.719,.113,reed,.022,True,14)


def woven(t):
    stand(t,1.481,.634,.568)
    for i in range(3):
        q=t.sub((i-1)*.458,0,.568)
        q.rod((0,0,0),(0,0,.308),.138,oak,.207,14)
        disk(q,0,0,.309,.178,.005,wood)
        for j in range(6):ring(q,0,0,.033+.052*j,.148+j*.012,reed,.013,False,14)
        ring(q,0,0,.296,.185,wood,.016,True,12,pi)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (2001,2094,2095,2096,2097,2317,2437,2483,11209,13074,16702):return
    f=front(p,g,levels)
    if k==2001:
        for x in (-7.328,-3.346):bench(f.sub(x,-1.814),3.397)
        for x in (-8.609,-1.52):coil(f.sub(x,-.388,.026))
    elif k==2094:
        for s in (-1,1):bench(sit(f,s*2.418,.627,z),2.361)
        paddle(sit(f,1.127,.369,z),2.063,.318,blue)
    elif k in (2095,2096,2097):
        # Low bands of silt caught in the joints of the rear stone plinth.
        wing=p['parts'][0]
        for i in range(23):
            x=((i+.5)/23-.5)*wing['w']
            h=.152+.043*sin(i*.837+k)
            f.b(x,-wing['d']-.181,h*.5-.044,wing['w']/23,.018,h+.203,'726f59')
        t=sit(f,3.531,.648,z)
        for j in range(k-2093):tray(t.sub(0,0,.369*j),.93,.631,.37)
        coil(sit(f,-3.621,.709,z),.393)
        if k==2095:
            drying_net(sit(f,5.521,.757,z,-.041),2.535,1.696)
        if k==2096:
            # The inverted dinghy is stored in the yard, clear of the big doors.
            from docks import skiff
            skiff(sit(f,-4.317,2.32,z,-.112),3.581,1.271,True,'467371')
    elif k==2317:
        fish_pot(sit(f,-2.267,.766,z))
        a=p['parts'][0]
        from mesh import Frame
        t=Frame(a['x'],a['y'],levels[k][0],a['angle'])
        steam(t,a['w']*.288,-a['d']*.213,levels[k][3],.216,8)
    elif k==2437:firehouse(f)
    elif k==2483:ropewalk(f)
    elif k==11209:
        t=sit(f,-2.816,.726,z)
        stand(t,2.547,.683,.578,blue)
        for i in range(3):fruit(t.sub((i-1)*.826,0,.582),i)
        coil(sit(f,2.141,.635,z))
    elif k==13074:woven(sit(f,1.814,.666,z))
    else:boatbell(f)
