"""#740 B27 Cloud 2286. Run once on the original entry bank."""
from pathlib import Path
import numpy as np
from entry_corridor import PLACES,decode,encode
from cloud_entries import packet
from star_fronts import box

o=np.array([14479.42,551,3182.84])
c,s=np.array([.9525,.3047])/np.hypot(.9525,.3047)
M=np.array([[c,0,s],[0,1,0],[s,0,-c]])
front=np.array([1.22,0.,0.])
side=np.array([-4.,0.,3.45])
R=np.array([[0.,0.,-1.],[0.,1.,0.],[1.,0.,0.]])

def exchange(raw,to_side=True):
    start,end,turn=(front,side,R) if to_side else (side,front,R.T)
    out=raw.copy()
    out[:,:,:3]=(((raw[:,:,:3]-o)@M-start)@turn+end)@M+o
    out[:,:,3:6]=raw[:,:,3:6]@M@turn@M
    return out

def flight():
    # The stone slab and the first tread meet at a skew angle.
    parts=[]
    box(parts,-.8,.68,-4.34,-.003,-.01,1.2)
    base=o+side@M
    landing=np.array(parts)
    rot=np.array([[-s,0,c],[0,1,0],[-c,0,-s]])
    landing[:,:,:3]=landing[:,:,:3]@rot+base
    landing[:,:,3:6]=landing[:,:,3:6]@rot
    bottom=np.array([14471.4,551.,3183.2])
    v=bottom-base
    v/=np.linalg.norm(v)
    basis=np.array([[v[2],0,-v[0]],[0,1,0],v])
    parts=[]
    h=3.5/21
    depth=.28
    x0=bottom-21*depth*v
    box(parts,-.60,.60,-4.36,-.006,-.89,0)
    for i in range(21):
        top=-(i+1)*h
        box(parts,-.60,.60,-5.77,top-.035,i*depth,(i+1)*depth,(141,130,117))
        box(parts,-.60,.60,top-.035,top,i*depth,(i+1)*depth+.013,(195,183,165))
    for x in [-.65,.65]:
        box(parts,x-.055,x+.055,-.17,.054,0,5.88,(185,174,155),slope=-h/depth)
        for i in range(21):
            box(parts,x-.054,x+.054,-5.75,-(i+1)*h,i*depth,(i+1)*depth,(152,144,133))
        for i in range(0,22,3):
            z=i*depth
            y=-i*h
            box(parts,x-.036,x+.036,y,y+1.03,z-.036,z+.036,(108,73,46))
            for up in [.14,.58,.93]:
                box(parts,x-.041,x+.041,y+up,y+up+.043,z-.041,z+.041,(168,139,90))
        for up in [.57,.94]:
            box(parts,x-.022,x+.022,up,up+.044,0,5.88,(94,69,53),slope=-h/depth)
    a=np.array(parts)
    a[:,:,:3]=a[:,:,:3]@basis+x0
    a[:,:,3:6]=a[:,:,3:6]@basis
    # Bridge the low spot to the clinic landing without moving the clinic.
    parts=[]
    # Extend the foundations down through the slope at the road end.
    for x in [-.65,.65]:
        box(parts,x-.052,x+.052,-6.48,-5.71,2.,5.88,(152,144,133))
    box(parts,-.599,.599,-6.49,-5.71,2.,5.88,(141,130,117))
    sub=np.array(parts)
    sub[:,:,:3]=sub[:,:,:3]@basis+x0
    sub[:,:,3:6]=sub[:,:,3:6]@basis
    a=np.concatenate([a,sub])
    parts=[]
    box(parts,-9.136,-7.56,-6.15,-3.524,2.00,3.80)
    box(parts,-8.39,-7.02,-6.16,-3.526,2.18,3.13)
    for z in [2.06]:
        for x in np.linspace(-9.07,-7.63,3):
            box(parts,x-.038,x+.038,-3.55,-2.57,z-.038,z+.038,(102,65,44))
        for y in [-2.65,-3.04]:
            box(parts,-9.07,-7.63,y,y+.04,z-.023,z+.023,(97,72,51))
    # The three outdoor beds share an accessible terrace with the ward.
    box(parts,-8.62,-4.,-6.1,-.115,-9.67,-2.72,(145,136,123))
    box(parts,-8.62,-5.72,-6.1,-.116,-2.72,-1.62,(145,136,123))
    for i in range(7):
        z=-9.67+i*0.99285
        box(parts,-8.65,-4.,-.115,-.009,z+.002,z+.992,(188+i%3,180+i%3,164+i%3))
    box(parts,-8.65,-5.72,-.115,-.009,-2.72,-1.62,(190,182,164))
    fitted=set()
    for x0,x1,z0,z1,n in [(-8.55,-8.55,-9.57,-1.72,7),(-8.55,-4.06,-9.57,-9.57,4),(-8.55,-5.85,-1.72,-1.72,2),(-5.85,-5.85,-2.71,-1.72,1)]:
        for x,z in list(zip(np.linspace(x0,x1,n+1),np.linspace(z0,z1,n+1))):
            if (x,z) in fitted:continue
            fitted.add((x,z))
            box(parts,x-.036,x+.036,-.015,1.036,z-.036,z+.036,(108,73,46))
        for y in [.38,.69,.96]:
            box(parts,x0-.022,x1+.022,y,y+.044,z0-.022,z1+.022,(94,69,53))
    connector=np.array(parts)
    T=M.copy()
    T[2]*=-1
    connector[:,:,:3]=connector[:,:,:3]@T+o
    connector[:,:,3:6]=connector[:,:,3:6]@T
    return np.concatenate([a,landing,connector]).astype('<f4')

def refit(path):
    gates,ops=decode(path,True)
    assert gates[27][0]=='2286' and gates[27][4]>.95
    gates[27][1:6]=[*(o+side@M),-s,c]
    addr,pane=packet('houses',1286199)
    ops[addr]=[6,8],[(-1,exchange(pane[6:8],False))]
    addr,lamp=packet('houses',1286560)
    ops[addr]=[0,len(lamp)],[(-1,exchange(lamp))]
    addr,stone=packet('houses',1296867)
    ops[addr]=[0,186],[(-1,flight())]
    addr,wall=packet('houses',1302853)
    spans,extra=ops[addr]
    keep=np.ones(len(wall),bool)
    for i,j in zip(spans[::2],spans[1::2]):keep[i:j]=False
    arch=wall[364:436][keep[364:436]]
    assert len(extra[0][1])==59
    trim=exchange(np.concatenate((arch,extra[0][1][:54],wall[784:904])))
    # Flat reveals: match both sides to the surveyed opening, not to
    # the slightly narrower plan polygon underneath the plaster.
    def ends(a,axis,bounds):
        pts=(a[:,:,:3]-o)@M
        for old,new in bounds:
            u=pts[:,:,axis]
            u[abs(u-old)<.012]=new
        a[:,:,:3]=pts@M+o
    left=wall[608:624].copy()
    ends(left,2,[(3.85,4.04),(3.97,4.04),(3.05,2.86),(3.23,2.86)])
    head=exchange(wall[680:684])
    ends(head,2,[(4.10,4.04),(3.04,2.86)])
    face=wall[676:688].copy()
    ends(face,0,[(.63,.82),(.57,.82),(1.81,1.62),(1.63,1.62)])
    sill=wall[612:620].copy()
    ends(sill,2,[(3.97,3.85),(3.23,3.05)])
    parts=np.concatenate([trim,left[:4],head,left[12:],face[:4],face[8:],exchange(sill,False),exchange(wall[156:208],False)])
    ops[addr]=[156,208,364,436,608,624,676,688,784,904],[(-1,parts),(27,exchange(extra[1][1]))]
    return encode(gates,ops)

def beds(path):
    # In the original relief one wheel pair pointed upwards, through
    # the mattresses. Keep the whole bed and re-seat each wheel assembly.
    gates,ops=decode(path,True)
    addr,props=packet('fixtures',1271449)
    beds=props[:882].copy()
    for i in range(3):
        group=beds[i*294:(i+1)*294]
        bottom=group[:12,:,1].min()
        y=550.991
        group[:,:,1]+=y+.44-bottom
        for s in [84,126,189,231]:
            post=group[s:s+42]
            axle=post[21:]
            axle[:,:,1]+=y-axle[:,:,1].min()
            shaft=post[:21]
            yy=shaft[:,:,1]
            yy[:]=np.where(abs(yy-(y+.905))<.08,y+.905,y+.079)
    ops[addr]=[0,882],[(-1,beds)]
    return encode(gates,ops)

if __name__=='__main__':
    path=PLACES/'cloud_entries.bin'
    path.write_bytes(beds(path))
    path=PLACES/'entries/cloud.bin'
    path.write_bytes(refit(path))
