"""Red Rock pots: wet slip, fired glazes, a wall of bells and visible gold repairs."""
from math import atan2, cos, dist, pi, sin, tau
from mesh import Frame, shade
from trades_stock import disk, rod, rim, box
from _reg_banquet import stand

clay='bc7958'
chalk='f0d7ab'
gold='edb54f'
oak='975e3b'
wood='68442f'
glazes=['598589','d19473','7a4530','f3dbac','9c583d','698d76','bc8d6d']


def bowl(t,r,h,c,style=0,repair=False):
    if style==0:profile=((.47,0),(.54,.19),(.78,.39),(.959,.782),(1,.95),(.985,1.),(.907,.968),(.838,.719),(.548,.401),(.19,.291))
    elif style==1:profile=((.576,0),(.694,.083),(.979,.51),(.89,.733),(.621,.879),(.646,.926),(.68,.994),(.58,1.),(.52,.89))
    else:profile=((.494,0),(.671,.092),(1,.31),(.988,.55),(.419,.798),(.37,.924),(.475,.978),(.471,1.),(.326,1.0),(.33,.915))
    count=14 if repair or r>.2 else 10
    def point(i,b,z):
        a=tau*i/count
        return r*b*cos(a),r*b*sin(a),h*z
    for j,((a,b),(d,e)) in enumerate(zip(profile,profile[1:])):
        tint=shade(c,1.+.083*cos(1.229*j)) if j<5 else shade(c,.876)
        if j==4:tint=chalk if c!=chalk else oak
        for i in range(count):
            t.q(point(i,a,b),point(i+1,a,b),point(i+1,d,e),point(i,d,e),tint)
    disk(t,0,0,h*e-.005,r*d,.004,shade(c,.711) if style==0 else wood,count)
    if repair:
        for i in (3,6,10):
            for j in range(8):
                a,b=profile[j];d,e=profile[j+1]
                u=i+(j%2);v=i+((j+1)%2)
                rod(t,point(u,a,b),point(v,d,e),.008,gold,5)
                if j==2:rod(t,point(u,a,b),point(i-1,d,e),.006,gold,5)


def drying(layout,z):
    racks=[v for v in layout if v['名字']=='晾碗的木架']
    for k,v in enumerate(racks):
        a,b,c,d=v['边']
        x,y=(a[0]+c[0])/2,(a[1]+c[1])/2
        t=Frame(x,y,z(x,y),atan2(b[1]-a[1],b[0]-a[0]),'Props')
        w=dist(a,b)-.069
        h=v['顶']
        for s in [-1,1]:
            for u in [-1,1]:
                x=s*(w/2-.06)
                low=z(*t.at(x,.174*u)[:2])-t.h-.095
                t.b(x,.174*u,(low+h)/2,.073,.076,h-low,wood)
            rod(t,(-w/2+.071,-.187*s,.156),(w/2-.071,-.187*s,1.314),.019,oak,4)
        for j in range(2+k%2):
            l=.337+j*(.794 if k%2==0 else .439)
            for u in [-1,1]:t.b(0,.106*u,l-.038,w,.209,.076,oak,True)
            n=5+(k+j)%3
            for i in range(n):
                if (k+3*i+j)%8==3:continue
                x=((i+.5)/n-.5)*(w-.168)
                jar=(k+j*3+i)%9==0
                bowl(t.sub(x,.03*cos(i*k),l),.133+.011*cos(3*i+k),.288 if jar else .102+.03*sin(k+j),shade(clay,.847+.139*sin(j*2+k)),int(jar))
    return {'晾碗的木架':len(racks)}


def chimes(t,w):
    for s in (-1,1):t.b(s*(w*.5-.061),0,1.093,.074,.081,2.284,wood)
    for j in range(3):
        z=2.133-j*.552
        t.b(0,0,z,w,.078,.069,oak)
        for i in range(7):
            x=(i-3)*w*.127
            h=z-.219-.058*cos(i*7+j)
            c=glazes[(i+3*j)%len(glazes)]
            r=.10+.019*cos(j+i*3.582)
            rod(t,(x,0,z),(x,0,h-.151),.007,wood,4)
            t.rod((x,0,h-.091),(x,0,h+.077),r,c,r*.49,11)
            disk(t,x,0,h-.11,r*1.055,.036,chalk,11)
            t.ball(x,0,h-.143,.031,c)
            rim(t,x,0,h+.079,.033,wood,.007,7,True)


def dress(info,k,z):
    f=info['f'].sub(0,0,key='Props')
    if k==11763:
        # Garage on one side and a party wall on the other. Nest bowls on a
        # narrow side shelf just inside the arch and leave the passage free.
        x=info['width']/2-.159
        t=f.sub(x,-.679)
        for i in [-1,1]:t.b(0,.435*i,.806,.057,.078,1.609,wood)
        for j in range(3):
            t.b(0,0,.438+.451*j,.316,.971,.062,oak)
            for i in range(3):bowl(t.sub(0,.305*(i-1),.471+.451*j),.133,.13,glazes[i+j])
        return
    for s in [-1,1]:
        avail=(info['right'] if s>0 else -info['left'])-info['width']/2-.532
        if avail<1.12:continue
        w=min(2.847,avail)
        x=s*(info['width']/2+.319+w*.5)
        t=f.sub(x,.473,z(*f.at(x,.473)[:2])-f.h)
        if k==11779:
            chimes(t,w)
            continue
        if k==11813 and s==1:
            stand(t,w,.762,.746,oak)
            for j in [-1,0,1]:
                bowl(t.sub(.571*j,0,.747),.219,.198,[chalk,'54838d','724b35'][j],0,True)
            t.b(.973,-.021,.776,.309,.217,.058,wood)
            for j in [-1,0,1]:
                rod(t,(.86,.048*j,.816),(1.132,.041*j,.816),.013,gold)
            continue
        t.b(0,0,.157,w,.669,.472,'ac7657',True)
        t.b(0,0,.417,w+.063,.703,.102,'d8b28f')
        n=max(2,round(w/.627))
        for i in range(n):
            u=t.sub(((i+.5)/n-.5)*w,0,.469)
            if k==11766 and i==0:box(u,'veg',3)
            else:
                h=.471+.213*sin(i*2+k+s)
                bowl(u,min(.245,.403*w/n),h,glazes[(k+i+s)%7],1+i%2)
    if k==11793:
        f.b(-.893,-.794,.301,.351,.478,.598,'c79c6a')
        bowl(f.sub(-.893,-.794,.606),.178,.137,chalk)
