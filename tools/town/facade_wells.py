"""The two sunken wells, spiral minaret and bus wash are exceptional oasis plans."""
from math import pi, sin, cos, atan2
from mesh import Frame
import shapely as sh
from facade_oasis import vault

def sink(geo, topo, levels):
    # Recess just the covered bed. The surrounding soil must still meet the jambs.
    import numpy as np
    l,t,*_=topo.bounds
    for p,poly in geo:
        k=p['id']
        if k not in (13364,13365):continue
        a=p['parts'][0];x,y=a['x'],a['y']
        i,j=int(x-l),int(y-t)
        Y,X=np.mgrid[j-10:j+11,i-10:i+11]
        mask=((X+l-x)**2+(Y+t-y)**2<=7.55**2 if k==13364 else
              sh.contains_xy(poly.buffer(-.45),X+l,Y+t))
        topo._bed[Y[mask],X[mask]]=levels[k][0]-(1.9 if k==13364 else 7.74)

def ring(f,r,u,z,h,c,n=48,hole=0):
    for i in range(n):
        a=2*pi*i/n;b=2*pi*(i+1)/n
        def P(t,d,k):return d*cos(t),d*sin(t),k
        low=hole if hole and i in (0,n-1) else z
        for d in [r,u]:
            f.q(P(a,d,low),P(b,d,low),P(b,d,h),P(a,d,h),c)
        f.q(P(a,r,h),P(b,r,h),P(b,u,h),P(a,u,h),c)
        if low!=z:
            f.q(P(a,r,low),P(b,r,low),P(b,u,low),P(a,u,low),c)
            t=b if not i else a
            f.q(P(t,r,z),P(t,u,z),P(t,u,low),P(t,r,low),c)

def build(p,base):
    part=p['parts'][0]
    x,y=part['x'],part['y']
    c=part['color'][1:]
    angle=atan2(p['door'][1]-y,p['door'][0]-x) if p.get('door') else 0
    f=Frame(x,y,base,angle,'Walls')
    if p['id']==13364:
        ring(f,8,7,-2.4,2.6,c,80,2.3)
        # Worn darker plinth, raised drip course, and short blue inlays around the drum.
        ring(f,8.12,7.96,2.46,2.68,'bd8e5b',80)
        ring(f,8.05,7.96,2.39,2.46,'618989',80)
        for i in range(80):
            g=f.sub(0,0,0,(i+.5)*pi/40)
            if 1<=i<79:
                g.b(7.98,0,-.074,.13,.613,.677,'c59d71' if i%3 else 'caa679')
            if i%2==1:
                g.b(8,0,2.36,.32,.135,.138,'865837')
        for side in [-1,1]:
            f.b(8,side*.725,1.132,.29,.187,2.36,'a4794c')
        f.b(8,0,2.344,.52,1.95,.173,'916342')
        ring(f,5.4,7.05,-2,-1,'d5ac7a',80)
        ring(f,5.37,5.52,-1,-.55,'ba895e',80,0)
        f.sub(0,0,key='Water').flat(sh.Point(0,0).buffer(5.41),-1.6,'419595')
        for j in range(6):
            f.b(7.94-j*.35,0,-j/6-.114,.35,1.21,.22,c)
        for i in range(1,12):
            g=f.sub(0,0,0,i*pi/6)
            g.b(6.83,0,.44,.36,.4,.13,'a66d45')
            g.sub(0,0,key='PorchLight').ball(6.75,0,.61,.105,'ffc069',rz=1.33)
        vault(f,0,0,2.6,8,4.8,c,.45)
        ring(f,.53,.45,7.29,7.51,'b28357',32)
    elif p['id']==13365:
        f=f.sub(0,0,a=pi/2)
        for sign in [-1,1]:
            f.b(2.75*sign,0,-2.31,.5,8,11.12,c)
            f.b(sign*1.55,-3.75,1.62,1.91,.5,3.24,c)
        f.b(0,3.75,-2.31,5,.5,11.12,c)
        f.b(0,-3.75,-3.9,5,.5,7.8,c)
        f.b(0,-3.75,2.82,1.21,.5,.84,c)
        f.flat(sh.box(-3,-4,3,4)-sh.box(-.7,-.7,.7,.7),3.24,c)
        for side in [-1,1]:
            f.b(3*side,0,-.12,.16,8.1,.94,'b88956')
            f.b(3*side,0,3.23,.19,8.12,.32,'dfbf8d')
            f.b(0,4*side,3.23,6.1,.19,.32,'dfbf8d')
            f.b(0,4*side,2.975,6.12,.138,.127,'5c8a84')
            f.b(3*side,0,2.975,.138,8.12,.127,'5c8a84')
            f.b(.71*side,-4,1.152,.18,.217,2.31,'89593b')
            f.b(.75*side,0,3.31,.13,1.57,.198,'b98d59')
            f.b(0,.75*side,3.31,1.57,.13,.198,'b98d59')
            for j in range(-5,6):
                f.b(3.034*side,j*.69,2.833,.354,.175,.188,'886647')
        f.b(0,-4.09,2.386,1.94,.53,.192,'926947')
        f.b(0,-2.65,-.12,5,1.7,.24,c)
        f.b(-1.94,.65,-.12,1.12,5.4,.24,c)
        f.sub(0,0,key='Water').b(.56,.77,-7.66,3.9,5.1,.14,'408282')
        x,y=-.82,-1.78
        z=0
        for i,(count,run) in enumerate(((16,4.04),(9,2.77),(16,4.04),(3,.86))):
            u,v=sin(pi*i/2),cos(pi*i/2)
            g=f.sub(x,y,z,-pi*i/2)
            step=run/count
            for j in range(count):
                h=-.17*(j+1)
                g.b(0,(j+.5)*step,h-.1,1.1,step,.2,c)
                g.b(.49,(j+.5)*step,h+.44,.12,step,.9,'bc8a5d')
            x+=u*(run+.55)+v*.55;y+=v*(run+.55)-u*.55
            z-=count*.17
            f.b(x-v*.55,y+u*.55,z-.11,1.1,1.1,.22,c)
        f.rod((-1.97,-.77,.05),(-1.97,-.77,.63),.33,'976144',.24,n=16)
        f.b(-2.12,-2.23,.245,.62,.7,.49,'875433')
    else:
        ring(f,2.5,1.95,-1.4,18,c,24,2.33)
        f.rod((0,0,-.1),(0,0,18),.35,'bd925d',n=16)
        for i in range(96):
            g=f.sub(0,0,.1875*i,pi*i/8)
            g.b(1.13,0,-.1,1.63,.765,.201,'c59d74')
        ring(f,2.53,1.82,17.76,18.05,'9d623b')
        for i in range(4):
            g=f.sub(0,0,a=i*pi/2)
            for j in [-1,1]:g.b(1.41,j*.91,18.93,.34,.98,1.93,c)
            g.b(1.41,0,19.78,.34,1.02,.28,c)
        f.sub(0,0,key='Paint').rod((0,0,19.9),(0,0,23.1),2.21,'38849b',.061,n=32)
        f.rod((0,0,19.96),(0,0,19.44),.039,'996635',n=8)
        f.rod((0,0,19.48),(0,0,19.15),.132,'bf8240',.23,n=12)
