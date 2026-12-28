"""Human-scale shrine approaches and river lanterns in the two eastern cities."""
from math import cos, sin, tau

# Deliberately unlit paper inserts, kept on surveyed garden lights.
OUT = {'雾泉乡':set(),'枫林城':{(24460.,6388.),(24304.,6972.),(25122.,6460.)},
       '白鹤城':{(25744.4,11771.3),(25439.2,11925.8)}}


def shrine(f,s):
    for side in (-1,1):
        x=2.85*s*side
        for z,h,r,c in [(-.32,.55,.48,'7b7670'),(.23,.16,.39,'a29e90'),(.39,4.57,.26,'ae4b36'),
                        (.39,.32,.28,'423834'),(4.63,.3,.36,'563a32')]:
            f.rod((x,0,z*s),(x,0,(z+h)*s),r*s,c,n=12)
        for y in (-.59,.59):
            f.rod((x,y*s,0),(x,y*s,.93*s),.13*s,'69382e')
        f.b(x,0,.83*s,.34*s,1.58*s,.18*s,'a54b34')
    for z,w,d,h,c in [(3.95,7.45,.3,.27,'b24e37'),(4.46,.46,.29,.86,'9b4433'),
                      (4.97,8.12,.47,.33,'a64a33'),(5.21,8.6,.66,.18,'384052')]:
        f.b(0,0,z*s,w*s,d*s,h*s,c)


def spring(f,s):
    f.rod((0,0,-.52),(0,0,.12),3.6*s,'a19684',n=40)
    f.rod((0,0,.12),(0,0,.21),3.38*s,'70afae',n=40)
    for i in range(24):
        b=f.sub(0,0,0,tau*i/24)
        b.b(3.43*s,0,.203,.33*s,.884*s,.234,('c4b9a1','b9ae96','b6ac93')[i%3])
    for i in range(3):
        b=f.sub(0,0,0,tau*i/3)
        b.ball(.32,0,.54,.72,'787b72',.83,1.17)
        b.rod((.42,0,.7),(1.37,0,1.12),.097,'849457',n=9)
        b.rod((1.26,0,1.07),(1.32,0,1.097),.107,'555d40',n=9)
        for j in range(9):
            def stream(t):
                return (1.36+.65*t,0,1.118+.22*t-1.13*t*t)
            b.rod(stream(j/9),stream((j+1)/9),.05,'b4ebe3',n=6)
        for j in range(12):
            def ripple(t):
                return (2+.24*cos(t),.23*sin(t),.215)
            b.rod(ripple(tau*j/12),ripple(tau*(j+1)/12),.012,'d2eee1',n=4)


def fixture(name,p,f):
    if name not in OUT:return False
    k=p['kind']
    s=p.get('scale',1.)
    if k=='torii':shrine(f,s)
    elif k=='trispring':spring(f,s)
    elif k in ('lantern','toro'):
        stone=k=='toro'
        c='898775' if stone else '633e2e'
        top='66655f' if stone else '413942'
        h=(.91 if stone else 1.79)*s
        f.rod((0,0,-.3),(0,0,.17),.25*s,c,.21*s)
        f.rod((0,0,.12),(0,0,h),(.164 if stone else .079)*s,c,.089*s)
        f.rod((0,0,h-.16*s),(0,0,h),.16*s,c,.346*s)
        lamp=f.sub(0,0,h,key='Props' if (f.x,f.y) in OUT[name] else 'PorchLight')
        lamp.rod((0,0,0),(0,0,.41*s),.22*s,'8c8376' if lamp.key=='Props' else 'ffe2a1',n=8)
        for j in range(4):
            b=f.sub(0,0,h,tau*(j+.5)/4)
            b.b(.222*s,0,.2*s,.049*s,.049*s,.45*s,top)
        f.rod((0,0,h+.4*s),(0,0,h+.47*s),.34*s,top,.435*s)
        f.rod((0,0,h+.47*s),(0,0,h+.68*s),.436*s,c,.072*s)
        f.ball(0,0,h+.702*s,.094*s,top,rz=1.18)
    else:return False
    return True
