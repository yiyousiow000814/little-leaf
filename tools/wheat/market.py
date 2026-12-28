"""Dongcha market. 3 by 2.4 m stalls, counter at local +Y."""
from math import sin,cos,pi
from random import Random
from mesh import shade

def stall(f,kind):
    rng=Random(round(f.x*10))
    wood='865438'
    canvas=rng.choice(['ca633a','407f79','e6a940','607e98'])
    for x in (-1.34,1.34):
        for y in (-1.,1.):
            f.b(x,y,1.02,.09,.09,2.64,wood,True)
            f.rod((x,y,1.76),(x*.73,y,2.28),.039,'ac8159')
        f.rod((x,-1.12,2.3),(x,0,2.71),.059,wood)
        f.rod((x,0,2.71),(x,1.12,2.3),.059,wood)
    for y in (-1,0,1):
        f.b(0,y,2.28 if y else 2.68,2.83,.09,.096,wood)
    for j in range(9):
        a=j/3-1.5
        tone=canvas if j%2==0 else 'f2dfb5'
        for sign in (-1,1):
            def edge(k,x):
                return x,k*sign*.4,2.77-.14*k-.094*sin(pi*k/3)-.044*cos(2*x)
            for k in range(3):
                f.q(edge(k,a),edge(k,a+1/3),edge(k+1,a+1/3),edge(k+1,a),tone)
            f.q(edge(3,a),edge(3,a+1/3),(a+.303,1.2*sign,2.141),(a+.03,1.2*sign,2.141),tone)
    f.b(0,.73,.415,2.56,.72,.83,wood,True)
    for i in range(14):
        f.b((i-6.5)*.18,1.096,.419,.172,.045,.785,shade('b88152',rng.uniform(.83,1.12)))
    f.b(0,.73,.836,2.66,.81,.083,'deb07a')
    f.b(0,-.78,.62,2.51,.38,.13,wood)
    for x in (-1.13,1.13):f.b(x,-.78,.31,.086,.33,.68,wood)
    for j in range(4):
        q=f.sub((j-1.5)*.624,.739,.879)
        paint=['a34635','679591','d99a36','7b664b'][j]
        if kind=='st_spice':
            q.rod((0,0,0),(0,0,.21),.156,'ab7950',.27,14)
            q.rod((0,0,.21),(0,0,.412),.252,['ab3b20','dd9138','9b6734','908245'][j],.03,16)
        elif kind in ('st_veg','st_fruit','st_bread','st_fish'):
            q.b(0,0,.034,.596,.625,.067,'ce975a')
            for side in [-1,1]:q.b(0,side*.31,.068,.6,.037,.105,wood)
            for k in range(3):
                y=(k-1)*.18
                if kind=='st_fish':
                    q.ball(0,y,.149,.192,'72a699',.37,.37,10)
                    q.tri((.135,y,.15),(.267,y,.24),(.267,y,.089),'466869')
                    q.ball(-.125,y+.051,.168,.013,'302f2e')
                    continue
                for l in range(2 if kind=='st_bread' else 3):
                    x=(l-.5)*.264 if kind=='st_bread' else (l-1)*.177
                    color={'st_fruit':['d9a644','c6492f','8b9e4d','814258'],'st_veg':['659344','d19c54','6b8e41','a64729'],'st_bread':['ce9144','dfa557','be7a43','c8863d']}[kind][j]
                    q.ball(x,y,.15+rng.uniform(0,.031),.127 if kind=='st_bread' else .085,shade(color,rng.uniform(.87,1.1)),.69 if kind=='st_bread' else 1,.84,8)
        elif kind=='st_cloth':
            for n in range(4):q.b(0,0,.047+.087*n,.561,.44,.084,paint if n%2 else 'ebd2a1')
            q.rod((0,-1.51,-.23),(0,-1.51,1.14),.139,paint)
        elif kind=='st_hot':
            q.rod((0,0,0),(0,0,.15),.203,'473733')
            q.ball(0,0,.243,.236,'514a40',1,.68,12)
            q.rod((0,0,.315),(0,0,.333),.224,'bd7833')
            q.sub(0,0,key='Steam').ball(0,0,.544,.082,'f5ede3',1,2)
        elif kind=='st_bloom':
            q.rod((0,0,0),(0,0,.272),.136,'926243',.186,10)
            for n in range(8):
                tip=(.182*cos(n*2.4),.178*sin(n*2.4),rng.uniform(.45,.64))
                q.rod((0,0,.22),tip,.012,'637738')
                q.ball(*tip,.079,rng.choice(['f7bf56','f6dfa3','d58376']))
        elif kind=='st_lamp':
            q.rod((0,0,1.37),(0,0,.912),.014,wood)
            q.sub(0,0,key='PorchLight').ball(0,0,.739,.158,'ffca73',1,1.28,10)
            q.rod((0,0,.858),(0,0,.967),.194,'67483b',.065)
        elif kind=='st_junk' and j%2:
            q.b(0,0,.16,.44,.465,.32,paint)
            q.b(0,0,.34,.465,.475,.056,wood)
            q.b(0,.24,.28,.082,.05,.11,'d3a14e')
        else:
            q.ball(0,0,.185,.194,paint if kind=='st_junk' else '7c925d',1,1.13,12)
            q.rod((0,0,.315),(0,0,.397),.126,'ead3ac',.165)
            q.rod((0,0,.395),(0,0,.423),.153,'ba5a3a')
    # Angled crates on the back shelf, with a clear approach at the front.
    for j in range(rng.randint(2,4)):
        x=j*.59-.91
        box=f.sub(x,-.76,.695,rng.uniform(-.09,.09))
        for dx in (-.25,.25):
            box.b(dx,0,.157,.04,.39,.32,wood)
        for k in range(3):
            for side in (-1,1):
                box.b(0,.18*side,.051+.108*k,.53,.028,.082,shade("c7965e",.93+j*.049))
        for k in range(4):
            box.ball((k%2-.5)*.197,(k//2-.5)*.154,.299,.101,rng.choice(["db984a","93a44d","c26739"]))
    for x in (-1.,1.):
        f.b(x,-.74,.29,.09,.41,.65,wood)
    for j in range(5):
        f.sub(0,0,key="PorchLight").ball((j-2)*.56,1.012,1.998+.044*abs(j-2),.068,"ffc05b",1,1.35)
        f.rod(((j-2)*.56,1,2.27),((j-2)*.56,1,2.065+.044*abs(j-2)),.01,wood)
