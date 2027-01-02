"""Station Street greengrocer. Coordinates relative to the supplied fixtures."""
from math import sin, cos, tau
import numpy as np
from decor_station import shell, box, pipe, up, xyz, paint, WOOD

# Each source bin retains its colour family, centre and number of pieces.
tones={1434:"ef9c38",4477:"97ba46",5671:"efcd4e",5672:"ae507e",
       868:"648c39",6451:"e88837",8465:"a1bd69",1899:"d34632",
       586:"df8336",3046:"89a547"}


def fruit(p,slot,r,h,k):
    # The squash have shallow ribs. Pears narrow at the neck. Keep the
    # highlights on the skin broad with a matte surface and blended normals.
    seed=k*2.394+slot
    axis=np.array([cos(seed),0,sin(seed)])
    side=np.cross(axis,up)
    col=np.array(list(bytes.fromhex(tones[slot])))
    first=len(xyz)
    lean=r*.145*axis
    rows=[]
    for y,w in [(-1,.10),(-.95,.34),(-.77,.68),(-.42,.93),(-.04,1),(.27,.97),
                (.56,.86),(.81,.61),(.96,.36),(.99,.21),(.91,.08)]:
        ring=[]
        for a in np.arange(18)*tau/18:
            lobes=(.065 if slot in (1899,8465) else .017)*cos(5*a+seed)
            neck=1-.36*max(y+.18,0) if slot in (868,3046) else 1
            q=r*w*(1+lobes)*neck
            ring.append(p+lean*(y+1)*.5+h*y*up+q*(cos(a)*axis+sin(a)*side))
        rows.append(ring)
    shell(rows,"ddaa44")
    for i,v in enumerate(xyz[first:],first):
        t=(v-p)@axis/r
        rgb=col*(.947+.07*sin(seed)+.127*(v[1]-p[1])/h)+np.array([13,-4,-6])*t
        paint[i]=[*np.clip(rgb,1,254).astype(int),0]
    top=p+lean+up*h*.86
    pipe([top,top+up*.008,top+up*.016+.007*axis],[.0036,.0028,.002],"745531",WOOD,7)
    if k%3==0 or slot==1899:
        for a in ([0.,2.1,4.2] if slot==1899 else [0.]):
            d=axis*cos(a)+side*sin(a)
            shell([[top+d*t*r+up*(.013+.009*sin(t*3.4)-.006*t+.0015*w*sin(a))+
                    np.cross(d,up)*.012*w*cos(a) for a in np.arange(6)*tau/6]
                   for t,w in [(0,.05),(.34,.88),(.59,1),(.91,.06)]],"77933e")


def baskets(x,z,y,r,slot,layer):
    # One at the centre, six on the shoulder and a second layer for the two
    # tall baskets. Keep the woven lip clear even on the nearest side.
    for k in range(7+2*layer):
        a=k*tau/6+slot*.17
        d=r*2.14 if 0<k<7 else 0
        if k>=7:d=r*1.16*(-1 if k==7 else 1)
        if k>=7:a=slot*.17+tau/12
        p=np.array([x+d*cos(a),y+(1.56*r if k>=7 else 0),z+d*sin(a)])
        fruit(p,slot,r*(.94+.038*cos(k)),r,k)


def populate(name):
    if name=="harvest":
        for lane,slot in enumerate([1434,4477,5671,5672,868,6451,8465,1899]):
            middle=(lane%4-1.5)*.385-.015
            # Seat the produce above a fitted liner, down to each bin floor.
            box((middle,.418 if lane<4 else .658,.19 if lane<4 else -.19),
                (.312,.058,.317),"bb8451",.007)
            for k in range(12):
                phase=k*1.85+lane
                x=middle+(k//3-1.5)*.078+.0016*sin(phase)
                z=(.19 if lane<4 else -.19)+(1-k%3)*.098+.011*cos(phase)
                if slot==6451:
                    tilt=.010*sin(k)
                    pipe([(x+tilt,.699,z-.045),(x,.71,z+.013),(x-tilt,.706,z+.044)],
                         [.003,.022,.017],"e68239",0)
                    for b in [-1,1]:
                        pipe([(x-tilt,.706,z+.042),(x+.014*b,.731,z+.051)],[.006,.001],"809443",0)
                else:
                    h=(.062 if slot==868 else .044)+.005*sin(phase)
                    fruit(np.array([x,(.447 if lane<4 else .686)+h,z]),slot,.0355+.001*sin(k),h,k)
    elif name=="bushels":
        baskets(-.161,0,.316,.044,4477,1)
        baskets(.175,0,.236,.044,5671,1)
    elif name=="prepare":
        baskets(.234,.035,1.003,.034,586,0)
        baskets(.26,0,.494,.042,3046,0)
        pipe([(-.284,.919,.060),(-.375,.919,.109)],.014,"72402b",WOOD)
    elif name in ("crateA","crateB"):
        variant=int(name=="crateB")
        box((0,.01,0),(.70,.02,.50),"8a5740",.003)
        timber=["96684a","9f6b43","966144","a3744f","98613d"]
        for s in [-1,1]:
            for t in [-1,1]:
                box((s*.311,.300,t*.211),(.038,.56,.038),"744531",.003)
            for k in range(3):
                y=.105+k*.20
                box((0,y,s*.24),(.66,.17,.02),timber[k+variant],.004)
                box((s*.34,y,0),(.02,.17,.50),timber[k+variant+1],.004)
                for edge in [-.31,.31]:
                    for j in [-.055,.055]:
                        pipe([(edge,y+j,s*.249),(edge,y+j,s*.252)],.005,"4c4036",WOOD,8)
        # Additional corner reinforcement on the second crate.
        if variant:
            box((0,.459,.259),(.645,.046,.019),"c59467",.003)
            for t in [-.31,.31]:
                pipe([(t,.46,.266),(t,.46,.271)],.005,"493831",WOOD,8)
