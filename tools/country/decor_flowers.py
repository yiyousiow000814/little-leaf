"""Baked geometry for the Station Street florist fixtures, in local metres."""
from math import cos, sin, tau
import numpy as np
from decor_station import GLAZE, paint, pipe, shell, unit, up, xyz

POTS = {2880:"b47759", 3045:"9caabe", 2774:"86a876",
        8011:"95ad89", 8013:"d9ba83", 8015:"8da1b6"}


def pigment(first, colors):
    for i,c in enumerate(np.clip(colors,1,254).astype(np.uint8),first):
        paint[i]=[*c,paint[i][3]]


def turn(at,r,h,profile,color,mat=GLAZE):
    ring=np.arange(32)*tau/32
    offset=np.stack((np.cos(ring),np.zeros_like(ring),np.sin(ring)),axis=1)
    shell([at+h*y*up+r*w*offset for y,w in profile],color,mat,cap=profile[0][0]<.01 or mat==0)


def vessel(at,h,r,slot):
    # Glazed lip curls into the actual opening. The soil is recessed;
    # it replaces the solid plastic lid rather than covering it.
    first=len(xyz)
    turn(at,r,h,[(0,.65),(.04,.67),(.07,.65),(.11,.76),(.22,.83),
                 (.61,.965),(.69,.978),(.697,.979),(.715,.98),(.721,.98),
                 (.752,.98),(.759,.98),(.802,.979),(.81,.978),(.82,.977),(.88,.95),(.91,1.),(.96,1.02),
                 (1,.97),(.996,.90),(.95,.88),(.86,.885),(.58,.85)],POTS[slot])
    # Colour the glaze itself. Separate decal cylinders would intersect at the seam.
    for i in range(first,len(xyz)):
        y=(xyz[i][1]-at[1])/h
        if .695<y<.717 or .758<y<.805:
            paint[i]=[238,224,192,GLAZE]
    turn(at,r,h,[(.844,.889),(.866,.852),(.89,.41),(.895,.12)],"59412e",0)


def spray(p,d,normal,length,width,arch,color):
    # Folds face the stem at the base, widening and curling out at the tip.
    side=np.cross(normal,d)
    first=len(xyz)
    rows=[]
    for t,w in ((0,.09),(.31,.82),(.62,1.),(.84,.64),(1,.05)):
        q=p+d*length*t+normal*arch*(t-.54*t*t)
        rows.append([q+side*(x*w*width)+normal*(y*w*width) for x,y in
                     [(1,.18),(.14,.09),(-1,.18),(-.2,-.14)]])
    shell(np.asarray(rows)[:,::-1],color,cap=False)
    pigment(first,np.array(list(bytes.fromhex(color)))*np.repeat([.61,.84,1,1.11,1.2],4)[:,None])


def bloom(p,n,r,c,phase,dense):
    # Local X/Z tangent frame about each flower's own axis.
    x=unit(np.cross(n,[0.,0.,1.]))
    z=np.cross(x,n)
    count=5 if dense or c[0]<170 else 6
    for i in range(count):
        a=i*tau/count+phase
        d=x*cos(a)+z*sin(a)
        side=np.cross(d,n)
        first=len(xyz)
        rows=[]
        arc=.47+.11*cos(a*3+phase)
        for t,w in ((.09,.08),(.47,.42),(.79,.48),(.96,.31),(1.,.07)):
            q=p+r*((t+.035*sin(phase+i)*t)*d+n*(arc*t*t-.16))
            rows.append([q+r*w*(v*side+n*(h+.14*v*v+.14*v))
                         for v,h in [(1,0),(0,-.12),(-1,0),(0,.15)]])
        shell(np.asarray(rows)[:,::-1],"eee6cb",cap=False)
        tint=np.repeat([.61,.84,1.,1.09,1.18],4)[:,None]
        pigment(first,c*tint+np.array([7,3,-1])*sin(phase+i))
    pipe([p+n*r*k for k in [-.34,-.06,.085,.15]],
         r*np.array([.13,.31,.25,.09]),"f4bd53",0,8)
    if not dense:
        for i in range(6):
            a=i*tau/6+phase
            q=p+r*.185*(cos(a)*x+sin(a)*z)
            pipe([q,q+n*r*.135,q+n*r*.18],[.0016,.0019,.001],"fbe18a",0,5)


def arrangement(name,parts,palette):
    dense=name=="flowers"
    pots=[]
    heads=[]
    for slot,v in parts:
        if slot in POTS and len(v) in (24,28):
            center=(v.min(0)+v.max(0))*.5
            center[1]=v[:,1].min()
            h=np.ptp(v[:,1])
            r=np.ptp(v[:,2])/2
            vessel(center,h,r,slot)
            pots.append((center+h*up,r))
        elif len(v)==23:
            c=np.frombuffer(palette,'f',3,8+slot*48)**.455*254
            heads.append(((v.min(0)+v.max(0))*.5,c))
    assert len(heads)==len(pots)*(28 if dense else 8)
    clusters=[[] for _ in pots]
    for point,c in heads:
        # Find the original vase in plan view, then spread from its neck.
        i=min(range(len(pots)),key=lambda i: np.linalg.norm((pots[i][0]-point)[::2]))
        clusters[i].append((point,c))
    for i,((center,r),batch) in enumerate(zip(pots,clusters)):
        for j,(point,c) in enumerate(batch):
            angle=2.39996*j+1.71*i
            d=np.array([cos(angle),0,sin(angle)])
            t=((j+.6)/len(batch))**.5
            n=unit(up+d*(.17+.85*t))
            root=center-.033*up+r*.48*t*d
            length=(.197 if dense else .205)-(.10 if dense else .064)*t*t
            length+=.017*sin(j*1.92+i)+.12*(point[1]-center[1]-.162)
            tip=center+up*length+r*t*1.19*d
            size=(.023 if dense else .037)*(.95+.12*cos(3.*j+i))
            mid=(root+tip)*.5-.018*t*d
            pipe([root,mid,tip-.48*size*n,tip-.18*size*n],
                 [.0038,.00325,.0028,.0045],["659052","648949","769e57"][j%3],0,7)
            if not dense or j%3==1:
                spray(mid,d,up,.058,.019,.064,"71a451" if j%2 else "567e46")
                d2=np.cross(d,up)
                spray(mid-.015*up,d2,up,.038,.012,.072,"87ab58")
            bloom(tip,n,size,c,angle,dense)
