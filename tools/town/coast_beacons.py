"""Sea marks and the open fish hall. All trim stays local to the building."""
from math import sin,cos,tau,pi,atan2
from random import Random
from mesh import Frame,shade

IDS={58,59,63}
teal='367772'
iron='375361'
cream='f9e9c9'
oak='946146'

def lantern(f,H,major):
    # Bell-shaped verdigris roof and a walkable gallery.
    base=4.42 if major else 3.94
    sill=H-6.25
    windows=f.sub(0,0,key='PorchLight')
    def band(lo,hi,a,b,c):
        f.rod((0,0,lo),(0,0,hi),a,c,b,n=36)
    band(-4,.45,base,base,'908777')
    band(.45,1.12,base,base-.35,'c9b596')
    band(1.12,sill-1,base-.35,2.29,'f9efd9' if major else 'e8d5b3')
    band(1.18,1.31,base-.28,base-.31,cream)
    band(sill-1.01,sill-.75,2.43,2.45,iron)
    band(sill-.75,sill-.19,2.45,3.18,cream)
    band(sill-.19,sill,3.24,3.24,teal)
    for i in range(36):
        q=f.sub(0,0,0,i*tau/36)
        q.rod((3.08,0,sill),(3.08,0,sill+1.1),.039,iron)
        for lift in [.47,1.06]:
            q.rod((3.08,0,sill+lift),(3.08*cos(tau/36),3.08*sin(tau/36),sill+lift),.041,iron)
        if i%3==0:
            q.rod((2.33,0,sill-1.5),(3.12,0,sill-.18),.09,teal,.15)
    for i in range(1,int(sill//2.75)):
        h=2.72*i+.62
        r=(base-.35)+(2.29-(base-.35))*(h-1.12)/(sill-2.12)
        for j in range(3):
            q=f.sub(0,0,0,(j+i*.15)*tau/3)
            q.b(r,0,h,.18,.74,1.33,teal)
            q.sub(0,0,key='Windows').b(r+.1,0,h,.06,.52,1.07,'679cac')
            q.b(r+.16,0,h,.05,.65,.063,cream)
            q.b(r+.18,0,h-.67,.39,.87,.106,cream)
    band(sill,sill+.67,1.91,1.91,'fbf0db')
    windows.rod((0,0,sill+.67),(0,0,sill+3.19),1.79,'fee1a0',n=16)
    for i in range(16):
        q=f.sub(0,0,0,i*tau/16)
        q.rod((1.82,0,sill+.6),(1.82,0,sill+3.2),.071,iron)
        q.rod((1.82,0,sill+1.87),(1.82*cos(tau/16),1.82*sin(tau/16),sill+1.87),.041,iron)
    band(sill+3.17,sill+3.38,2.32,2.29,iron)
    for j,(a,b) in enumerate(zip([2.32,1.63,1.23,.82],[1.63,1.23,.82,.26])):
        z=sill+3.38+j*.476
        band(z,z+.476,a,b,teal)
        band(z,z+.049,a+.018,a+.018,'82b59b')
    band(H-1,H,.067,.028,iron)
    f.ball(0,0,H-.65,.185,'d9a75d',n=12)
    if major:
        q=f.sub(0,0,0,.1325)
        q.b(4.02,0,1.35,.27,1.73,2.73,cream)
        for i in range(9):q.b(4.18,(i-4)*.16,1.31,.13,.154,2.44,shade(teal,1+.045*sin(i)))
        q.b(4.26,0,2.79,.67,1.95,.15,iron)
        q.ball(4.27,.48,1.24,.081,'dca959',n=10)
        q.b(4.38,0,.12,.62,1.81,.29,'cec3a7')

def catch(f,rng):
    # Narrow tail, rounded belly, lateral stripe and silver gill.
    col=rng.choice(['56879f','659998','d3795b','637ca2'])
    length=rng.uniform(.31,.41)
    width=rng.uniform(.066,.089)
    # Laid on the flank, with the dorsal edge away from the viewer.
    def point(x,y,h):
        return x*length,width*y+x*x*.045,.043+h*width*.46
    prev=None
    for x,r in [(-.36,.135),(-.24,.43),(-.12,.785),(.08,1.),(.23,.9),(.34,.61),(.4,.172)]:
        ring=[point(x,r*cos(j*tau/12),r*sin(j*tau/12)) for j in range(12)]
        if prev:
            for j in range(12):
                tone=col if j in (0,1,2,11) else shade(col,1.19) if j in (3,10) else 'dcdec6'
                f.q(prev[j-1],prev[j],ring[j],ring[j-1],tone)
        prev=ring
    for s in (-1,1):
        f.q(point(-.29,0,.14),point(-.544,s*.67,.18),point(-.49,s*.12,.12),point(-.382,0,.15),col)
    f.tri(point(.085,.33,1.02),point(-.095,.32,.94),point(-.032,-.17,1.17),shade(col,.69))
    f.tri(point(.11,.92,.04),point(-.09,1.39,.03),point(-.17,.51,.12),shade(col,.86))
    f.ball(*point(.267,.26,.76),.011,'f4deb0',rz=.49,n=8)
    f.ball(*point(.267,.26,.83),.007,'2b4054',rz=.59,n=8)
    for i in range(5):
        a=i*.45-1.08
        def lip(t):return point(.166-.046*cos(t),sin(t)*.84,.99*cos(t))
        f.rod(lip(a),lip(a+.45),.0023,shade(col,.67),n=4)

def hall(f,H):
    rng=Random(59)
    brick='b97655'
    f.b(0,0,-.69,32,14,1.38,'b39980')
    f.b(0,0,.015,31.96,13.96,.065,'d9c8ad')
    for i in range(7):
        x=(i-3)*5.16
        for s in [-1,1]:
            y=6.5*s
            f.b(x,y,.43,.82,.82,.86,'a99b8b')
            for j in range(22):
                w=.59+(.03 if j%2 else 0)
                f.b(x,y,.95+j*.16,w,w,.154,shade(brick,rng.uniform(.89,1.08)))
            f.b(x,y,4.49,.8,.8,.28,cream)
            f.rod((x,y,3.58),(x,s*4.79,4.76),.115,oak,n=6)
            f.rod((x,y,4.67),(x,0,H-.46),.156,oak)
        f.b(x,0,4.72,.23,13.56,.25,'754939')
        f.b(x,0,6,.16,.19,2.79,oak)
        if i%2:
            f.rod((x,0,4.68),(x,0,3.54),.027,iron)
            f.rod((x,0,3.46),(x,0,3.81),.47,teal,.1,16)
            f.sub(0,0,key='PorchLight').ball(x,0,3.45,.195,'ffe3a1')
    for s in (-1,1):
        f.b(0,s*6.52,4.72,31.93,.24,.32,oak)
        f.q((-16,0,H-.27),(16,0,H-.27),(16,s*7,4.6),(-16,s*7,4.6),'754d3b')
        for row in range(20):
            y=row*.35
            z=H-.145-(H-4.89)*row/20
            f.q((-16,s*y,z),(16,s*y,z),(16,s*(y+.35),z-.114),(-16,s*(y+.35),z-.114),shade('be704a',rng.uniform(.91,1.08)))
        for x in range(-50,51):
            f.rod((x*.316,0,H-.114),(x*.316,s*7,4.97),.065,shade('ca7f59',rng.uniform(.9,1.07)),n=6)
        f.b(0,s*6.94,4.73,32,.14,.32,'794832')
        for x in [-15.96,15.96]:f.rod((x,0,H-.23),(x,s*6.99,4.78),.187,oak,n=6)
        for j in [-2,-1,0,1,2]:
            q=f.sub(j*5.1,s*3.03)
            q.b(0,0,.452,4.19,1.48,.85,'9b8879')
            q.b(0,0,.862,4.36,1.59,.131,'e9dac1')
            for s2 in (-1,1):
                q.b(0,.777*s2,.997,4.32,.061,.145,'c4ac87')
                q.b(2.14*s2,0,.997,.065,1.52,.145,'cfbfa5')
                for u in range(5):
                    q.b((u-2)*.83,s2*.746,.465,.799,.049,.583,shade('93877d',rng.uniform(.9,1.08)))
            for k in range(4):
                q.b(k*1.03-1.545,0,.949,.99,1.36,.07,'bfdde1')
            for k in range(91):
                q.ball(rng.uniform(-1.95,1.95),rng.uniform(-.58,.58),.979,rng.uniform(.041,.097),rng.choice(['d2e7ed','f2fffa','a4c3d3']),rz=.62)
            for k in range(rng.randrange(6,16)):
                catch(q.sub(k%8*.5-1.73,(k//8)*.52-.29,.986,rng.uniform(-.49,.49)),rng)
    f.rod((-16,0,H-.11),(16,0,H-.11),.11,brick,n=10)

def build(p,g,levels,z):
    a=p['parts'][0]
    k=p['id']
    h,_,_,H,_=levels[k]
    f=Frame(a['x'],a['y'],h,a['angle'],'Paint')
    if k==59:hall(f,H)
    else:lantern(f,H,k==63)
    return True
