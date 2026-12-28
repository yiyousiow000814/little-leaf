"""Regional service fleet. X is the nose, Y the axle, Z measured from tyre contact."""
from math import cos, sin, pi, tau
from mesh import shade
from town_traffic import HEAVY, SIGNS, Suspension, panel, flank, hitbox

CREAM='fff1d3'
NAVY='27394a'
BRASS='e2ae63'
RUBBER='30323c'
CHROME='bdc7bb'


def shell(f,x,w,d,r,levels):
    """Soft corners, crown and rolled lower lip in one continuous contour."""
    last=None
    for z,shrink,col in levels:
        ring=[]
        for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for t in range(5):
                a=pi*(j*.5+t/8)
                ring.append((x+i*(w/2-r)+cos(a)*(r-shrink),k*(d/2-r)+sin(a)*(r-shrink),z))
        if last:
            for j,b in enumerate(ring):
                f.q(last[j-1],last[j],b,ring[j-1],col)
        else:
            for j,b in enumerate(ring):f.tri(b,ring[j-1],(x,0,z),col)
        last=ring
    for j,b in enumerate(ring):f.tri(ring[j-1],b,(x,0,z),col)


def axle(f,a,b,r):
    for i in SIGNS:
        for j in SIGNS:
            x,y=i*a,j*b
            z=r+f.contacts[i,j]-f.lift-x*f.pitch-y*f.roll
            def disk(t,u,v,c,end=None):
                f.rod((x,y+j*t,z),(x,y+j*u,z),v,c,end,n=24)
            disk(-.26,-.02,r,RUBBER)
            disk(-.02,.045,r,'3e4045',.89*r)
            disk(.045,.052,.69*r,NAVY)
            disk(.052,.065,.61*r,CHROME)
            disk(.065,.081,.32*r,'78888d',.24*r)
            disk(.081,.093,.224*r,CREAM)
            for m in range(8):
                t=tau*m/8
                X,Z=x+.457*r*cos(t),z+.457*r*sin(t)
                f.rod((X,y+j*.065,Z),(X,y+j*.073,Z),r*.078,NAVY,n=6)
            for m in range(12):
                def pt(t,d):
                    return x+(r+d)*cos(t),y+.01*j,z+(r+d)*sin(t)
                s,u=m*pi/12,(m+1)*pi/12
                f.q(pt(s,.018),pt(s,.078),pt(u,.078),pt(u,.018),'52585b')


def light(f,x,y,z,r,c):
    j=1 if x>0 else -1
    for m,(col,size) in enumerate(((NAVY,1.23),(CHROME,1.08),(c,.86))):
        f.rod((x+j*m*.018,y,z),(x+j*(m+1)*.018,y,z),r*size,col,n=12)


def vehicle(frame,k,z):
    length,width,c=HEAVY.get(k,HEAVY['coach_o'])
    bus=k.startswith('coach') or k=='bus'
    if k=='coach_g':c='4c9074'
    if k=='bus':c='3e8079'
    fire=k=='firetruck'
    aid=k=='ambulance'
    L,W=length/2,width/2
    top=3.28 if bus else 2.54 if aid else 3.02
    r=.495 if bus else .417 if aid else .46
    A,B=L*.64,W-.079
    f=Suspension(frame,z,A,B)
    hitbox(f,0,0,(.41+top)/2,length,width,top-.41)
    belt='d16545' if aid else CREAM
    shell(f,0,length-.08,width-.12,.32,[
        (.38,.109,NAVY),(.49,.02,shade(c,.62)),(.61,0,c),(1.14,0,c),
        (1.18,0,BRASS),(1.31,0,belt),(1.405,0,c)])
    axle(f,A,B,r)
    # A raked windscreen and a continuous band of blue reflected sky.
    cab=length if bus else 2.17
    shell(f,L-cab/2,cab-.08,width-.12,.32,[
        (1.387,0,c),(1.52,.005,NAVY),(top-.44,.115,'39546a'),
        (top-.32,.13,'597990'),(top-.184,.135,NAVY),
        (top-.169,.081,BRASS),(top-.053,.104,CREAM),(top,.197,CREAM)])
    def screen(y,h):
        return L-.029-.11*(h-1.52)/(top-1.96),y,h
    for j in SIGNS:
        u=j*(W-.415)
        s=j*.022
        f.q(screen(s,1.558),screen(u,1.558),screen(u,top-.492),screen(s,top-.492),'537990')
        f.tri(screen(u*.93,top-.525),screen(u*.23,top-.525),screen(u*.93,1.61),'668ca1')
        f.rod(screen(j*.021,1.535),screen(u*.825,1.718),.018,NAVY)
        for i in range(8 if bus else 2):
            x=L-.37-i*(cab-.74)/(7 if bus else 1)
            f.b(x,j*(W-.18),(top+1.18)/2,.095,.151,top-1.58,NAVY)
        for i in range(7 if bus else 1):
            x=L-.37-(i+.5)*(cab-.74)/(7 if bus else 1)
            u=(cab-.74)/(7 if bus else 1)-.13
            def p(t,h):return (x+t*u,j*(W-.06-.105*(h-1.52)/(top-1.96)),h)
            h=top-.49
            f.q(p(-.5,1.58),p(.5,1.58),p(.5,h),p(-.5,h),'678fa2' if i%3 else '60869b')
            f.q(p(-.5,h-.073),p(.5,h-.073),p(.5,h),p(-.5,h),'aac7c4')
            f.tri(p(-.41,h-.09),p(.11,h-.09),p(-.41,h-.61),'87aeb6')
        # Side mirrors fold into the surveyed road envelope.
        f.rod((L-.43,j*(W-.2),2.18),(L-.218,j*(W-.057),1.994),.032,NAVY)
        f.b(L-.221,j*(W-.041),1.943,.18,.078,.311,NAVY)
        f.b(L-.318,j*(W-.041),1.943,.016,.07,.253,CHROME)
        light(f,L-.045,j*(W-.492),.94,.131,'fff0bc')
        light(f,L-.045,j*(W-.476),.687,.064,'f2ad4a')
        light(f,.045-L,j*(W-.493),.971,.106,'c9513e')
        f.rod(screen(u*.646,1.577),screen(u*.884,1.858),.018,NAVY)
        if not bus:
            panel(f,L-1.642,j*(W-.051),1.381,.237,.061,CHROME)
    for m in range(4):flank(f,L-.03,0,.812+m*.076,.83,.047,NAVY)
    f.b(L-.086,0,.596,.166,width-.69,.127,CHROME)
    f.b(-L+.087,0,.592,.167,width-.68,.135,NAVY)
    if bus:
        for x in (L-.95,-.31):
            for dx in (-.272,.272):
                panel(f,x+dx,.053-W,1.73,.533,2.358,NAVY)
                panel(f,x+dx,.047-W,1.804,.423,1.993,'517782')
                panel(f,x+dx,.041-W,1.385,.423,.064,BRASS)
            f.b(x,.069-W,.53,1.13,.132,.08,CHROME)
        shell(f,-.8,2.95,1.64,.24,[(top,0,CREAM),(top+.163,.036,'ccc5ae'),(top+.205,.141,CREAM)])
        for i in range(11):f.b(-1.71+i*.179,0,top+.208,.069,1.015,.018,'928b7f')
        for j in SIGNS:
            for i in range(5):panel(f,.52-L,j*(W-.049),.782+.063*i,.38,.025,NAVY)
        return
    box=length-cab-.08
    mid=-cab*.5
    fill=c if fire or aid else '749374' if k=='gtruck' else 'e2d7b9'
    shell(f,mid,box,width-.16,.149,[(1.331,0,fill),(top-.061,0,fill),(top+.039,.087,shade(fill,1.07))])
    for j in SIGNS:
        y=j*(W-.073)
        if aid:
            panel(f,mid,y,1.58,box-.33,.107,'de8061')
            for s in SIGNS:
                f.rod((mid+s*.111,y,2.014),(mid+s*.111,y+.01*j,2.014),.14,'438483',n=16)
            f.tri((mid-.241,y+.01*j,1.961),(mid+.241,y+.01*j,1.961),(mid,y+.01*j,1.748),'438483')
        elif fire:
            for i in (-1,0,1):
                t=mid+i*box*.292
                panel(f,t,y,2.14,box*.272,1.296,CHROME)
                for l in range(8):panel(f,t,y+.008*j,1.63+.15*l,box*.272,.022,'819093')
                panel(f,t,y+.015*j,1.671,.287,.052,NAVY)
        else:
            for i in range(13):
                f.b(mid+(i-6)*(box-.61)/12,y,(1.47+top)/2,.054,.036,top-1.63,shade(fill,.91))
        for x in (mid-box*.5+.185,mid+box*.5-.185):
            f.b(x,y,(1.38+top)/2,.102,.063,top-1.39,CHROME)
        f.b(.029-L,j*.558,(1.43+top)/2,.049,.061,top-1.533,NAVY)
        f.b(.032-L,j*.013,(1.4+top)/2,.034,.022,top-1.415,shade(fill,.71))
        for h in (1.587,top-.188):f.b(.034-L,j*(W-.314),h,.037,.217,.084,CHROME)
        flank(f,.002-L,j*.558,1.624,.264,.064,CHROME)
    if fire or aid:
        f.b(L-1,0,top+.066,.369,1.638,.13,NAVY)
        for j in SIGNS:f.b(L-1,j*.563,top+.168,.315,.427,.152,'e35238' if fire else '4998ba')
    if fire:
        for j in SIGNS:
            f.b(-.74,j*.42,top+.18,5.17,.085,.085,CHROME)
            for t in (-2.36,.82):f.b(t,j*.42,top+.116,.144,.104,.16,NAVY)
        for i in range(12):f.b(-3.13+.42*i,0,top+.18,.06,.84,.053,CHROME)
