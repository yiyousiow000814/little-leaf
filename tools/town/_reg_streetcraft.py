"""Dressings in facade-local metres. Each mesh travels with its owner."""
from math import cos, sin, tau
from random import Random

from architecture import layer, quad, trim
from mesh import shade


def linen(f, width, seed, cherry=False):
    """Short dyed split curtain hung from two cleats above the door."""
    rng=Random(seed*937)
    dyes=('527b87','8e5162','566b8c','8e5151','575977') if not cherry else ('93a585','be7581','729598')
    tint=rng.choice(dyes)
    half=width*.5+.09
    rod=layer(f,'Timber')
    for x in (-half,half):
        rod.b(x,.162,2.414,.061,.314,.084,'755142')
    rod.rod((-half-.065,.295,2.435),(half+.065,.295,2.435),.031,'8d5e40',n=6)
    cloth=layer(f,'Linen')
    count=max(3,round(width/.41))
    for i in range(count):
        length=.352+rng.uniform(-.03,.036)
        phase=rng.uniform(-.6,.6)
        prev=None
        for j in range(6):
            u=j/5
            x=-half+(i+.045+.91*u)*2*half/count
            crease=cos(tau*u+phase)
            y=.34+.019*crease
            z=2.432-length+.021*crease
            col=shade(tint,.95+.08*crease)
            edge=[(x,.31,2.455),(x,y,z+.061),(x,y,z+.038),(x,y+.005,z)]
            if prev:
                for k,c in enumerate((col,'e4d5b7',col)):
                    cloth.q(prev[k],edge[k],edge[k+1],prev[k+1],c)
            prev=edge


def sill(f,x,h,width,seed,coast=False):
    """Shallow wall-mounted trough, end brackets, folded foliage and buds."""
    w=min(width*.82,1.28)
    q=f.sub(x,0,h,key='Timber')
    metal=layer(q,'Iron')
    paint=layer(q,'Paint')
    tone=('7d5642','916248','95604d')[seed%3] if not coast else '55746f'
    q.b(0,.207,-.153,w,.238,.209,tone)
    q.b(0,.21,-.054,w+.047,.271,.049,shade(tone,1.19))
    quad(q,0,.331,-.152,w,.016,shade(tone,.68))
    for side in (-1,1):
        a=side*w*.37
        metal.b(a,.178,-.266,.045,.323,.032,'48454a')
        metal.rod((a,.028,-.46),(a,.306,-.274),.024,'524d4a',n=4)
    rng=Random(1783*seed)
    bud=rng.choice(('f9ded2','ffba78','f5e4ad','acb3ea'))
    for i in range(4):
        u=w*((i+.48+rng.uniform(-.18,.18))/4-.5)
        height=rng.uniform(.12,.258)
        base=(u,.231,-.038)
        for j in range(6):
            a=tau*j/6+rng.uniform(-.29,.29)
            dx,dy=cos(a),sin(a)
            reach=.09+rng.random()*.12
            end=(u+dx*reach,.241+dy*reach,height-rng.random()*.27)
            mid=(u+.069*dx,.24+.069*dy,height*.73)
            left=(mid[0]-.059*dy,mid[1]+.059*dx,mid[2]-.038)
            right=(mid[0]+.059*dy,mid[1]-.059*dx,mid[2]-.054)
            paint.q(base,left,mid,right,'587d51')
            paint.tri(left,end,mid,'96b45e')
            paint.tri(mid,end,right,'709450')
        if rng.random()<.71:
            for j in range(4):
                a=j*tau/4
                eye=(u,.24,height*.78)
                paint.q(eye,(u+.04*cos(a-.64),.24+.04*sin(a-.64),eye[2]+.062),
                        (u+.071*cos(a),.24+.071*sin(a),eye[2]+.047),
                        (u+.04*cos(a+.64),.24+.04*sin(a+.64),eye[2]+.058),bud)


def landing_hardware(q,width,red):
    # Flush plates with iron straps. Keep the central approach clear.
    metal=layer(q,'Iron')
    for sign in (-1,1):
        x=sign*width*.25
        for z in (.17,1.922):
            trim(q,x,.163,z,width*.5-.073,.089,.025,red)
        for z in (.388,1.615):
            a=width*.5*sign
            quad(metal,a*.77,.194,z,width*.225,.062,'493940')
            metal.tri((a*.55,.195,z-.052),(a*.55,.195,z+.052),(a*.43,.195,z),'493940')
        metal.rod((sign*.082,.183,1.07),(sign*.082,.231,1.07),.044,'635355',n=7)


def casement(f,x,z,w,h,seed):
    # A projecting reveal casts a real shadow on the head of each sash.
    stone=layer(f,'Paint')
    trim(stone,x,.036,z+h*.5+.083,w+.287,.082,.144,'e3d6bf')
    for s in (-1,1):
        trim(stone,x+s*(w*.5+.063),.031,z,.066,h+.064,.063,'d2c8b7')
    if seed%4==2:
        sill(f,x,z-h*.5-.117,w,seed,True)
    elif seed%5==1:
        iron=layer(f,'Iron')
        for s in (-1,1):
            u=x+s*(w*.5+.258)
            trim(iron,u,.041,z,.287,h,.052,'466263')
            for i in range(8):
                quad(iron,u,.099,z+h*(i-3.5)/8,.241,.043,'759595')
