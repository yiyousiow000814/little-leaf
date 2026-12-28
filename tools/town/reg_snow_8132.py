"""Sheepfold Road no. 1: preserve the mountain shelf and reach street level."""
import math
import numpy as np
from mesh import Frame


def adjust(t,records):
    # Street grading otherwise levels this chalet with the bottom of the
    # hairpin, eight metres below the surveyed house and neighbouring roofs.
    from reg_homes import frontage
    import json
    q,g=next((p,g) for p,g in t._rows('房子') if p['id']==8132)
    datum=next(z for k,z,*_ in json.loads((t._dir/'房子高度.json').read_bytes())['房子'] if k==8132)
    f=frontage(q,g,{8132:[datum,1,3.2,5.6,datum+5.6]})['f']
    t.snow_floors[8132]=datum
    for row in records:
        if row['id']==8132:
            row.update(corrected=datum,surface='snow_switchback',after=round(datum-.104,3))
    x0,y0=t.bounds[:2]
    i,j=round(f.x-x0),round(f.y-y0)
    sl=np.s_[j-19:j+20,i-19:i+20]
    gy,gx=np.mgrid[sl]
    x,y=gx+x0-f.x,gy+y0-f.y
    u=x*f.c+y*f.s
    v=-x*f.s+y*f.c
    # Terrace the ground within the foundation; keep the parking level to
    # the right tied to the entrance gate and keep both ends of the lane.
    plateau=t._fade(abs(u),4.1,6.09)*t._fade(abs(v+6.29),4.89,6.06)
    t._surface[sl]+=(datum-.208-t._surface[sl])*plateau
    t._bed[sl]+=(datum-.208-t._bed[sl])*plateau
    # Right-hand flights run over a rising bank. Preserve clear headroom
    # below the return landing at the existing gap in the fence.
    at_gate=t.z(*f.at(0,4.01)[:2])
    # A carport lies at u=7.69 on the lower terrace, not up on the
    # adjacent chalet shelf. Grade the entire covered bay with the gate.
    bay=float(t.z(*f.at(7.685,3.91)[:2]))+.057
    apron=t._fade(abs(u-7.685),2.542,3.6)*t._fade(abs(v+.21),3.13,4.10)
    for field in (t._bed,t._surface):
        block=field[sl]
        block+=(bay-block)*apron
    low=t._fade(abs(u),4.84,5.19)*t._fade(abs(v-1.65),1.5,2.13)
    for field in (t._bed,t._surface):
        block=field[sl]
        block+=np.minimum(0.,at_gate-.11-block)*low


def switchback(f,t):
    f=f.sub(0,0,key='Timber')
    x,y,z=f.at(0,4.01)
    low=float(t.z(x,y)-z)+.038
    high=-.104
    count=52
    rise=(high-low)/count
    assert .15<=rise<=.17,(high,low,rise)
    trim='67483e'
    snow='edf4f6'
    floor='b58861'
    def rail(a,b,h,c,d,k):
        for x,y,z in ((a,b,h),(c,d,k)):
            f.b(x,y,z+.556,.083,.082,1.125,trim)
            f.b(x,y,z+1.115,.106,.106,.052,snow)
        for top,r,tint in ((.31,.036,trim),(.68,.033,trim),(1.083,.055,'865836'),(1.127,.031,snow)):
            f.rod((a,b,h+top),(c,d,k+top),r,tint,n=6)
    def landing(x,y,z,width,depth):
        for j in range(6):
            f.b(x,y+(j-2.5)*depth/6,z-.057,width,depth/6-.006,.113,floor)
        for u in (x-width*.46,x+width*.46):
            f.b(u,y,z-.174,.128,depth,.158,trim)
    y1,y2=.99,2.206
    # Framing below the stair, narrow lights and diagonal sway bracing.
    for side in (-1,1):
        for z in (-6.94,-4.13,-1.56):
            f.b(5.02*side,.171,z,.975,.143,.765,trim)
            f.sub(0,0,key='Windows').b(5.02*side,.265,z,.83,.039,.612,'849da3')
            f.b(5.02*side,.288,z,.049,.048,.64,trim)
            f.b(5.02*side,.23,z-.365,1.02,.229,.108,'b39873')
            f.b(5.02*side,.232,z+.44,1.085,.271,.108,snow)
        # Cross ties terminate at uprights underneath the return landings.
        for i,start in enumerate((-7.71,-5.52,-3.33)):
            stop=high-(9 if side<0 else 27)*rise
            if start+1.68>stop:continue
            p,q=(.585,3.442) if i%2==0 else (3.442,.585)
            f.rod((side*p,.447,start),(side*q,.447,start+1.68),.098,'895743',n=6)
            f.b(side*2.014,.447,start,2.853,.14,.154,'694435')
    for x in (-4.438,-3.442,-.585,.585,3.442,4.438):
        for y in (.447,2.728):
            if abs(x)>.62:top=high-(9 if x<0 else 27)*rise
            else:top=high
            ground=t.z(*f.at(x,y)[:2])-f.h
            f.b(x,y,(ground+top)*.5-.112,.185,.186,top-ground+.232,trim)
            f.sub(0,0,key='Stone').b(x,y,ground+.107,.306,.308,.538,'8d9492')
    current=high
    for pair,num in enumerate((9,9,8)):
        s=-1 if pair%2==0 else 1
        near,far=(y1,y2) if s<0 else (y2,y1)
        initial=.623*s
        end=initial+.30*num*s
        landing(0,near,current,1.25,1.216)
        if not pair:
            landing(0,.17,current,1.25,.44)
            rail(.599,.411,current,.599,1.547,current)
        rail(-.6,1.598,current,.6,1.598,current)
        for arm in range(2):
            a,b=(initial,end) if not arm else (end,initial)
            mid=near if not arm else far
            for j in range(num):
                u=a+(b-a)*(j+.5)/num
                z=current-(j+1)*rise
                f.b(u,mid,z-.046,.304,1.202,.092,floor)
                f.b(u-.127*s*(-1)**arm,mid,z+.002,.044,1.16,.022,'d4ac78')
                f.b(u,mid,z-.099,.279,1.194,.125,'845d46')
            for side in (-.556,.556):
                yy=mid+side
                f.rod((a,yy,current-.202),(b,yy,current-num*rise-.202),.102,trim,n=6)
                for j in range(3):
                    rail(a+(b-a)*j/3,yy,current-rise*num*j/3,
                         a+(b-a)*(j+1)/3,yy,current-rise*num*(j+1)/3)
            current-=num*rise
            if not arm:
                landing(end+s*.7,1.598,current,1.41,2.432)
                x=end+s*1.35
                rail(x,.442,current,x,2.754,current)
                for y in (.442,2.754):rail(x,y,current,end,y,current)
    landing(0,2.89,low,1.25,2.563)
    rail(-.58,1.602,low,.58,1.602,low)
    for side in (-.568,.568):rail(side,2.866,low,side,3.582,low)
    return count
