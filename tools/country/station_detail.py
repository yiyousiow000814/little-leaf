"""Hand-fitted frontages for the twelve designated station shops only.
Run from the repository with tools/town and tools/shell on PYTHONPATH.
The argument is the root of the design export containing 小叶镇.
"""
from pathlib import Path
from math import atan2, pi, sin, cos, hypot, sqrt
import json
import struct
import sys
import zlib

import mesh
import numpy as np
from facades5 import Local
from mesh import shade
from stream import block

ROOT = Path('game/town/leaf')
OUT = Path('game/terrain/places/station_detail.bin')
# Window apron panels, cornice profile, timber face-board nominal width,
# sill carrier style, blooms. Keep the supplied paint, orientation and width.
SHOP = {
    17655: (3, 'cove', .152, 'brass', 'eaca83'),  # tea, exposed upper frame
    17654: (2, 'round', .133, 'oak', 'fcde98'),  # bread, narrow warm reveals
    17653: (3, 'step', .181, 'oak', 'e28355'),   # west pears
    17652: (2, 'step', .176, 'iron', 'd294ac'),  # repair, parallel roof
    17651: (4, 'round', .141, 'brass', 'e0838c'),
    17657: (3, 'cove', .146, 'brass', 'efa2a3'),
    17656: (2, 'step', .164, 'iron', 'dfb680'),  # paired displays either side
    17448: (3, 'round', .139, 'oak', 'e58863'),
    17449: (4, 'step', .113, 'iron', 'dc9ca8'),
    17450: (3, 'round', .135, 'brass', 'f8bf91'),
    17451: (2, 'cove', .149, 'brass', 'faeac2'),
    17452: (3, 'step', .172, 'iron', 'e4988d'),
}
HARDWARE={'oak':'75513c','iron':'444440','brass':'b38a52'}


def circle(g,x,y,z,a,b,c,n=14):
    for i in range(n):
        t=i*pi*2/n
        u=(i+1)*pi*2/n
        g.tri((x,y,z),(x+a*cos(t),y,z+b*sin(t)),(x+a*cos(u),y,z+b*sin(u)),c)


def emblem(g,icon):
    ink='614331'
    leaf='497651'
    def line(points,c=ink,r=.009,depth=0):
        for (x,z),(a,b) in zip(points,points[1:]):
            g.rod((x,depth,z),(a,depth,b),r,c,n=7)
    if icon=='茶壶':
        line([(-.115,.04),(-.157,.1),(-.205,.063),(-.19,-.027),(-.11,-.04)],r=.018)
        line([(.086,-.06),(.15,-.018),(.19,.074),(.218,.086)],r=.022)
        circle(g,0,-.012,-.033,.135,.091,'627c53')
        circle(g,0,-.016,.06,.095,.02,ink)
        circle(g,0,-.016,.093,.026,.023,'c98d45')
        line([(-.075,-.024),(.075,-.024)],'eac78f',.009,-.022)
    elif icon=='麦穗结面包':
        circle(g,0,-.015,-.033,.177,.098,'b86b2c')
        for i in (-1,0,1):line([(i*.069-.017,.018),(i*.069+.01,-.039)],'f8d799',.012,-.018)
        for s in (-1,1):
            line([(s*.098,.072),(s*.179,.129)],'aa7935')
            for j in range(3):circle(g,s*(.108+j*.031),-.008,.09+j*.02,.014,.021,'d59632')
    elif icon=='梨':
        circle(g,0,0,-.055,.106,.097,'9f862c')
        circle(g,-.009,-.005,.012,.073,.086,'9f862c')
        line([(-.018,.075),(-.028,.134)],ink,.013)
        circle(g,.028,-.018,.122,.048,.019,leaf)
        circle(g,-.047,-.021,-.032,.013,.027,'f7df94')
    elif icon=='齿轮':
        for i in range(10):
            t=i*pi/5
            line([(.103*cos(t),.103*sin(t)),(.149*cos(t),.149*sin(t))],'5d6376',.028)
        circle(g,0,-.012,0,.124,.124,'5d6376',24)
        circle(g,0,-.02,0,.064,.064,'fbf1cf')
    elif icon=='一枝花':
        line([(.012,-.15),(-.022,.047)],leaf,.011)
        circle(g,.044,-.003,-.057,.048,.026,leaf)
        for i in range(6):
            circle(g,-.022+.074*cos(i*pi/3),-.005,.053+.061*sin(i*pi/3),.046,.04,'c75150')
        circle(g,-.022,-.01,.053,.042,.042,'f6c671')
    elif icon=='衬衫':
        g.panel(0,-.003,-.129,.178,.225,'437290')
        for s in (-1,1):
            g.q((0,0,.092),(.124*s,0,.092),(.185*s,0,.014),(.122*s,0,-.042),'437290')
            line([(s*.06,.094),(0,.034)],'e1e7d6',.009,-.014)
        for i in range(3):circle(g,0,-.009,.009-.047*i,.009,.009,'e1e7d6')
    elif icon=='蒸笼':
        for i in range(3):
            g.panel(0,0,-.116+.052*i,.28,.044,'9b542b')
            g.panel(0,-.006,-.11+.052*i,.264,.028,'ce8637')
        circle(g,0,-.011,.045,.153,.026,ink)
        for x in (-.08,0,.08):line([(x,.079),(x-.013,.113),(x+.004,.15)],r=.007)
    elif icon=='线团':
        circle(g,0,0,0,.126,.13,'b56170')
        for i in range(4):
            line([(-.11+i*.039,.041+i*.023),(-.011+i*.038,-.11+i*.032)],'f4bf96',.007,-.014)
        line([(.061,-.09),(.147,-.142),(.23,-.093)],'b56170')
    elif icon=='研钵':
        line([(.052,.007),(.138,.138)],'6d6959',.032)
        circle(g,0,-.007,-.02,.132,.094,leaf)
        g.panel(0,-.009,.009,.302,.039,'375d46')
        g.panel(0,-.01,-.135,.175,.036,'375d46')
    else:raise ValueError(icon)


def plaque(f,h):
    e=h['外观']
    k=e['招牌']
    z=k['铁杆高']
    x=k['中']
    g=f.sub(x,-.515,z,pi/2,'Timber')
    iron='453f39'
    g.b(.49,0,-.061,.075,.119,.293,iron)
    g.rod((.48,0,0),(-.36,0,0),.022,iron,n=10)
    g.rod((.452,0,-.16),(.251,0,-.005),.014,iron,n=8)
    g.rod((-.36,0,0),(-.387,0,0),.034,'bd935a',n=10)
    for p in (-.18,.18):g.rod((p,0,0),(p,0,-.132),.013,iron,n=8)
    g.b(0,0,-.373,.62,.069,.50,'76543a')
    for s in (-1,1):
        side=g.sub(0,s*.035,-.373,pi if s>0 else 0)
        side.b(0,-.005,0,.577,.017,.46,k['颜色'])
        for p in (-1,1):
            side.b(0,-.013,p*.214,.56,.007,.011,'c8a563')
            side.b(p*.272,-.013,0,.011,.007,.421,'c8a563')
        emblem(side.sub(0,-.031),k['样子'])


def flowers(g,x,z,w,petal):
    g.b(x,-.263,z-.055,w+.034,.029,.054,'ae835e')
    g.b(x,-.259,z-.20,w+.022,.028,.042,'79543b')
    for s in (-1,1):
        g.b(x+s*w*.32,-.19,z-.236,.044,.273,.042,'584537')
        g.rod((x+s*w*.32,-.061,z-.37),(x+s*w*.32,-.234,z-.24),.02,'584537')
    # Replace the squared flower cards with branching heads and cupped leaves.
    n=max(4,round(w/.128))
    for i in range(n):
        u=x+w*.88*((i+.5)/n-.5)
        v=-.216+.031*sin(i*2.4)
        t=z+.122+.052*cos(i*2.6)
        g.rod((u,-.18,z-.04),(u+.016,v,t),.008,'56804b',n=5)
        for j in range(5):
            theta=i*2.7+j*2.4
            co,si=cos(theta),sin(theta)
            length=.118+.024*sin(i+j*3.4)
            a=(u,v,z+.03)
            b=(u+co*length,v+si*length*.7,t-.034)
            m=(u+.064*co,v+.045*si,t-.05)
            for s in (-1,1):
                g.tri(a,(m[0]+s*.035*si,m[1]-s*.035*co,m[2]),b,'679754' if s<0 else '76a65f')
        for j in range(5):
            theta=j*2*pi/5+i
            co,si=.045*cos(theta),.045*sin(theta)
            c=(u+.016,v-.012,t)
            g.q(c,(c[0]+co*.64+si*.48,v-.02,t+si*.64-co*.48),
                (c[0]+co,v-.033,t+si),(c[0]+co*.64-si*.48,v-.02,t+si*.64+co*.48),petal)
        circle(g,u+.016,v-.025,t,.016,.016,'ffd37b',7)

def arris(g,x,z,height,side,section,colour):
    """Solid bevelled corner from the front shoulder around the return."""
    def p(i,t):
        u,v,k=section[i]
        return x+u*side,v,z+t
    for j,(_,_,k) in enumerate(section):
        l,r=(j-1,j) if side>0 else (j,j-1)
        g.q(p(l,0),p(r,0),p(r,height),p(l,height),shade(colour,k))
        if j>1:
            g.tri(p(0,0),p(r,0),p(l,0),shade(colour,.88))
            g.tri(p(0,height),p(l,height),p(r,height),colour)


def shutter(f,h,win,z,tone,hardware):
    """A pair of open leaves fit between adjacent window casings."""
    w=win['宽']
    x=win['中']
    height=win['高']
    row=[p for p in h['外观']['窗'] if p['面']=='S' and p['层']==win['层']]
    for s in (-1,1):
        edge=x+s*(.5*w+.094)
        stop=h['宽']*.5-s*edge-.065
        for near in row:
            if (near['中']-x)*s>0:
                stop=min(stop,(near['中']-x)*s*.5-(edge-x)*s-.013)
        span=min(w*.485,stop)
        assert span>.38
        mid=edge+s*span/2
        f.b(mid,-.063,z+.5*height,span,.041,height-.009,shade(tone,.88))
        for j in (-1,1):
            if h['编号']==17452 and j==-s:
                # A lighter, bevelled inside stile on the fruit shop's walnut
                # shutters bridges the white casing and the dark louvres.
                arris(f,edge,z+.003,height-.006,s,[
                    (-.013,-.062,.86),(-.013,-.092,1.15),
                    (.004,-.109,1.63),(.026,-.116,1.31),(.046,-.111,1.07),
                    (.046,-.062,.94)],tone)
            else:
                f.b(mid+j*(span/2-.022),-.089,z+height/2,.043,.038,height,tone)
            f.b(mid,-.088,z+height/2+j*(height/2-.035),span-.084,.033,.069,tone)
        # Overlapping, outward-sloping louvres, fixed between the stiles.
        n=round((height-.141)/.119)
        pitch=(height-.141)/n
        for j in range(n):
            p=z+.07+pitch*j
            l,r=mid-span/2+.04,mid+span/2-.04
            f.q((l,-.106,p),(r,-.106,p),(r,-.084,p+pitch),(l,-.084,p+pitch),tone)
            f.q((l,-.106,p),(l,-.084,p-.006),(r,-.084,p-.006),(r,-.106,p),shade(tone,.72))
        for up in (.145,height-.145):
            f.b(edge+s*.106,-.119,z+up,.228,.027,.037,hardware)
            f.rod((edge,-.126,z+up-.046),(edge,-.126,z+up+.046),.019,hardware,n=9)
            f.b(edge-s*.027,-.088,z+up,.075,.077,.051,hardware)
            for dx in (.068,.186):
                f.rod((edge+s*dx,-.129,z+up),(edge+s*dx,-.14,z+up),.009,shade(hardware,1.29),n=7)


def bead(g,x,y,z,length,width,depth,c,vertical=False):
    """Milled roundover with a short flat crown, closed end grain and a rebate."""
    section=[(-.5,.14),(-.5,-.42),(-.38,-.78),(-.21,-.96),(.19,-1),
             (.39,-.78),(.5,-.39),(.5,.14)]
    def point(i,t):
        a,d=section[i]
        return (x+a*width,y+d*depth,z+t) if vertical else (x+t,y+d*depth,z+a*width)
    l,r=-length/2,length/2
    for i,k in enumerate((.83,.86,.95,1.04,1.095,1.08,1.02,.93)):
        g.q(point(i-1,l),point(i,l),point(i,r),point(i-1,r),shade(c,k))
        if i>1:
            for end in (l,r):
                g.tri(point(0,end),point(i-1,end),point(i,end),shade(c,.86))


def timber_stop(g,x,y,z,wood):
    """Rounded heel below the cornice, with grain continuing into the post."""
    section=[(.006,.021),(-.138,.021),(-.138,-.026),(-.111,-.05),
             (-.079,-.075),(-.058,-.104),(-.046,-.145),(-.041,-.22),(.006,-.22)]
    def pt(side,i):
        a,b=section[i]
        return x+side*.058,y+a,z+b
    for j in range(len(section)):
        g.q(pt(-1,j-1),pt(-1,j),pt(1,j),pt(1,j-1),shade(wood,.93 if j<4 else .81))
        if j>1:
            for s in (-1,1):g.tri(pt(s,0),pt(s,j-1),pt(s,j),wood)
    g.rod((x,y-.036,z-.167),(x,y-.053,z-.167),.012,shade(wood,1.28),n=9)


def nosing(g,a,b,z,c):
    """Solid sill cap, gently pitched, with a rounded drip and end grain."""
    profile=[(.022,.008),(-.157,.002),(-.173,-.003),(-.18,-.015),
             (-.18,-.037),(-.173,-.046),(-.164,-.05),(.022,-.05)]
    for j,(d,h) in enumerate(profile):
        e,k=profile[(j+1)%len(profile)]
        g.q((a,d,z+h),(a,e,z+k),(b,e,z+k),(b,d,z+h),shade(c,(1.02,1.06,1.04,1.,.95,.91,.88,.91)[j]))
        for end in (a,b):
            g.tri((end,-.075,z-.024),(end,d,z+h),(end,e,z+k),shade(c,.96))


def window_moulding(g,a,b,z,ht,c):
    mid=(a+b)/2
    for x in (a-.055,b+.055):
        g.b(x,-.05,z+ht/2,.086,.055,ht,c)
        g.b(x,-.076,z+ht/2,.054,.028,ht-.007,shade(c,1.06))
        bead(g,x,-.089,z+ht/2,ht-.016,.032,.017,shade(c,1.10),True)
    bead(g,mid,-.084,z+ht+.061,b-a+.21,.041,.024,shade(c,1.06))
    g.b(mid,-.052,z+ht+.055,b-a+.212,.066,.087,c)
    g.b(mid,-.066,z+ht+.109,b-a+.243,.098,.028,shade(c,1.06))
    g.b(mid,-.091,z-.083,b-a+.221,.111,.071,shade(c,.9))
    nosing(g,a-.125,b+.125,z,c)


def storefront(g,h):
    e=h['外观']
    style=e['店面']
    c=style['颜色']
    n,profile,width,fitting,_=SHOP[h['编号']]
    half=h['宽']/2
    hardware=HARDWARE[fitting]
    # Each opening gets independent stile stops and a fitted kick panel.
    door=next(s for s in e['门'] if s['面']=='S')
    a,b=door['中']-door['宽']/2,door['中']+door['宽']/2
    for x in (a-.073,b+.073):
        g.b(x,-.054,door['高']/2,.105,.058,door['高'],shade(c,1.14))
        g.b(x,-.071,.22,.128,.094,.44,shade(c,.85))
        g.b(x,-.08,.447,.139,.108,.031,shade(c,1.04))
        span=door['高']-.466
        bead(g,x,-.083,.464+span*.5,span,.059,.024,shade(c,1.13),True)
        bead(g,x,-.124,.391,.124,.028,.016,shade(c,1.07))
        # A squared joint block and recessed wooden dowel at each shoulder.
        g.b(x,-.102,door['高']+.055,.146,.079,.132,shade(c,1.05))
        g.rod((x,-.139,door['高']+.055),(x,-.149,door['高']+.055),.020,shade(c,.8),n=12)
        g.rod((x,-.145,door['高']+.055),(x,-.152,door['高']+.055),.013,shade(c,1.17),n=12)
    bead(g,door['中'],-.107,door['高']+.061,b-a-.004,.065,.021,shade(c,1.15))
    g.b(door['中'],-.068,door['高']+.068,b-a+.264,.081,.11,c)
    g.b(door['中'],-.076,door['高']+.144,b-a+.31,.10,.045,shade(c,1.21))
    intervals=[(a-.13,b+.13,0,door['高']+.175)]
    for w in [win for win in e['窗'] if win['面']=='S' and win['层']==1]:
        x,span,z,t=w['中'],w['宽'],w['底'],w['高']
        l,r=x-span/2,x+span/2
        intervals.append((l-.13,r+.13,0,z+t+.14))
        window_moulding(g,l,r,z,t,c)
        count=max(2,round(span/.7))
        for j in range(1,count):
            p=l+j*span/count
            g.b(p,.065,z+t/2,.052,.069,t+.008,shade(c,1.2))
            # The thin glazing bead meets both shoulders of the transom.
            for lo,hi in ((.042,.72*t-.032),(.72*t+.032,t-.042)):
                bead(g,p,.031,z+(lo+hi)*.5,hi-lo,.032,.017,shade(c,1.28),True)
        bead(g,x,.015,z+.72*t,span-.078,.039,.022,shade(c,1.2))
        g.b(x,.039,z+.72*t,span+.016,.049,.067,shade(c,1.1))
        for p in (l+.018,r-.018):
            g.b(p,.05,z+t/2,.055,.098,t+.014,shade(c,1.03))
        for p in (z+.018,z+t-.018):
            g.b(x,.047,p,span+.016,.095,.056,shade(c,1.08))
        # Painted inset panels. The two end supports have a curved heel,
        # flush with the top of the stone course, no exposed spacer blocks.
        g.b(x,-.068,.388,span+.123,.078,.089,shade(c,.9))
        g.b(x,-.097,.364,span+.131,.044,.031,c)
        for i in range(n):
            u=l+span*(i+.5)/n
            g.b(u,-.107,.399,span/n-.048,.024,.036,shade(c,1.02))
        for side in (-1,1):
            u=x+side*(span*.5-.042)
            g.b(u,-.108,.397,.086,.04,.092,c)
            g.rod((u,-.116,.39),(u,-.134,.39),.011,hardware,n=9)
            for j in range(4):
                y=-.13-j*.009
                g.b(u,y,.436-.006*cos(j*pi/6),.079-.009*j,.012,.013+.034*cos(j*pi/6),c)
    # Grain follows narrow boards between openings; no cuts across the door.
    lo=-half+.112
    hi=half-.112
    count=round((hi-lo)/width)
    for i in range(count):
        a=lo+i*(hi-lo)/count
        b=lo+(i+1)*(hi-lo)/count
        bottom=max([.352]+[v for l,r,_,v in intervals if l<b and r>a])
        g.b((a+b)/2,-.013,(bottom+2.96)/2,b-a-.005,.033,2.96-bottom,c)
    for s in (-1,1):
        x=(half-.071)*s
        g.b(x,-.044,1.62,.135,.096,2.66,shade(c,.91))
        g.b(x,-.066,2.877,.171,.145,.107,c)
        g.b(x,-.071,2.943,.188,.151,.041,shade(c,1.15))
        bead(g,x,-.091,1.56,2.43,.069,.027,shade(c,1.11),True)
        timber_stop(g,x,-.09,2.795,c)
        if s not in h.get('_joint',{}):
            if h['编号']==17452:
                # Return to the bright side lane with a rounded, painted
                # corner board. A single profile replaces the square butt.
                arris(g,s*half,.295,2.586,s,[
                    (-.026,-.025,.92),(.004,-.025,1.04),(.031,-.009,1.4),
                    (.052,.016,1.64),(.061,.056,1.41),(.054,.171,1.04),
                    (-.026,.171,.86)],c)
                # Wrap the bottom of the upright back into the stone base.
                g.b(s*(half-.031),.013,.316,.21,.234,.075,shade(c,.89))
                g.b(s*(half-.031),.017,.365,.221,.247,.029,shade(c,1.12))
            else:
                g.b(s*(half-.005),.086,1.617,.067,.177,2.643,shade(c,.91))
            g.b(s*half,.074,2.947,.091,.214,.121,shade(c,1.02))
    g.b(0,-.054,3.028,2*half-.014,.114,.194,shade(c,.92))
    g.b(0,-.088,3.107,2*half-.006,.162,.053,shade(c,1.14))
    if profile=='round':
        g.rod((-half+.01,-.119,2.969),(half-.01,-.119,2.969),.032,shade(c,1.08),n=12)
    elif profile=='cove':
        g.b(0,-.118,3.038,2*half-.016,.04,.024,shade(c,1.21))
        g.b(0,-.119,2.969,2*half-.016,.041,.015,shade(c,.77))
    else:g.b(0,-.098,2.918,2*half-.025,.087,.044,shade(c,1.06))


def plinth(f,h):
    e=h['外观']
    a=-h['宽']/2
    b=-a
    stone=e['石脚']['料'].split('#')[-1]
    for angle,org,s,t,side in [(0,(0,0),a,b,'S'),(pi/2,(b,0),0,h['深'],'E'),
                               (-pi/2,(a,0),-h['深'],0,'W'),(pi,(0,h['深']),a,b,'N')]:
        g=f.sub(*org,a=angle,key='Stone')
        stop=s
        doors=[w for w in e['门'] if w['面']==side]
        gaps=[]
        for w in doors:
            x=w['中']*(-1 if side in 'WN' else 1)
            gaps.append((x-w['宽']/2-.135,x+w['宽']/2+.135))
        for start,end in sorted(gaps)+[(t,t)]:
            length=start-stop
            if length>.06:
                n=max(1,round(length/.56))
                g.b(stop+length*.5,-.016,.015,length,.038,.56,shade(stone,.86))
                for j in range(n):
                    span=length/n
                    x=stop+(j+.5)*span
                    # Recessed mortar under the sill closes the light leak
                    # through the lower joints on sloping street returns.
                    g.b(x,-.027,.053,span-.011,.045,.506,stone)
                    g.b(x,-.033,.317,span-.008,.072,.059,shade(stone,1.03))
            stop=end


def upper(frame,h):
    e=h['外观']
    c='f8f2e4'
    hardware=HARDWARE[SHOP[h['编号']][3]]
    for win in e['窗']:
        if win['面']=='S' and win['层']>1:
            f=frame
            x=win['中']
        elif h['编号']==17452 and win['面']=='W':
            # Exposed return on the alley. Match all five white casings and
            # crossbars to the front, with local horizontal reversed on W.
            f=frame.sub(-h['宽']/2,0,a=-pi/2)
            x=-win['中']
        else:continue
        w=win['宽']
        z=e['层'][win['层']-1]['底']+win['底']
        height=win['高']
        window_moulding(f,x-w/2,x+w/2,z,height,c)
        if win.get('窗板'):
            shutter(f,h,win,z,win['窗板'],hardware)
        # Recessed first bead against the reveal and painted cross muntin.
        for s in (-1,1):
            f.b(x+s*(w/2-.014),.052,z+height/2,.035,.078,height+.006,c)
            f.b(x,.053,z+height/2+s*(height/2-.014),w+.006,.073,.037,c)
        f.b(x,.054,z+height/2,.054,.056,height,c)
        f.b(x,.04,z+height*.72+.019,w,.057,.058,c)
        bead(f,x,.012,z+height*.72+.019,w-.048,.031,.014,c)
        for a,b in ((.027,height*.72-.009),(height*.72+.046,height-.026)):
            bead(f,x,.027,z+.5*(a+b),b-a,.029,.015,c,True)
        if win.get('花箱'):flowers(f,x,z,w,SHOP[h['编号']][4])
    if '木架' in e:
        timber=e['木架']['颜色']
        for level in e['层'][1:]:
            z=level['底']
            frame.b(0,-.045,z+.092,h['宽'],.092,.173,timber)
            for x in (-h['宽']/2+.082,0,h['宽']/2-.082):
                frame.b(x,-.035,z+level['高']/2,.151,.082,level['高'],timber)


def fit_gables(homes):
    # Shared boundaries observed on the street. Trim only the facing returns;
    # never let two adjoining roofs run through one another's front wall.
    for row in ((17655,17654,17653),(17452,17451,17450,17449,17448),(17656,17657)):
        for l,r in zip(row,row[1:]):
            left,right=homes[l],homes[r]
            a,b=[h['位置']['门面正中'] for h in (left,right)]
            c,s=left['位置']['往右']
            gap=(b[0]-a[0])*c+(b[1]-a[1])*s-(left['宽']+right['宽'])/2
            assert abs(gap)<.11
            for h,sign in ((left,1),(right,-1)):
                h.setdefault('_joint',{})[sign]=gap*.5-.05


def fit_roof(v,frame,h):
    # Move each entire terminal board, together with front and rear
    # roof edges, up the pitch. Ridge and original paint are untouched.
    w=h['宽']/2
    r=h['外观']['屋顶']
    local=(v[:,:,0].astype(float)-frame.x)*frame.c+(v[:,:,2].astype(float)-frame.y)*frame.s
    pts=v.copy()
    for sign,span in h['_joint'].items():
        take=local*sign>w+.25
        d=r['出檐']-span
        pts[:,:,0][take]-=sign*frame.c*d
        pts[:,:,2][take]-=sign*frame.s*d
        pts[:,:,1][take]+=d*r['升高']/w
    return pts


def eaves(f,h):
    roof=h['外观']['屋顶']
    w=h['宽']/2
    z=roof['檐口']
    color='795341'
    if roof['脊']=='山墙朝街':
        high=roof['脊高']
        over=roof['出檐']
        b=-roof['山墙出檐']
        # Mitre the two rake boards on the ridge, with the soffit joint
        # below them. Catch the shadow of the return, not a floating rod.
        fall=roof['升高']/w
        tile=roof['瓦'].split('#')[-1]
        for sign in (-1,1):
            over=h.get('_joint',{}).get(sign,roof['出檐'])
            def rake(start,end,section,tone):
                def pt(x,j):
                    d,k=section[j]
                    return sign*x,b+d,high-fall*x+k
                for j in range(len(section)):
                    f.q(pt(start,j-1),pt(end,j-1),pt(end,j),pt(start,j),tone)
                    if j>=2:f.tri(pt(end,0),pt(end,j-1),pt(end,j),shade(tone,.91))
            rake(0,w+over+.011,[(.012,-.024),(-.052,-.024),(-.061,-.033),
                 (-.061,-.175),(-.048,-.188),(.012,-.188)],color)
            rake(0,w+over+.014,[(-.058,-.086),(-.074,-.092),
                 (-.074,-.121),(-.058,-.124)],shade(color,1.18))
            rake(0,w+over,[(-b,-.135),(.001,-.135),(.001,-.162),(-b,-.162)],shade(color,.85))
            count=round(hypot(w+over,roof['升高']+over*fall)/.31)
            pitch=(w+over)/count
            for i in range(count):
                rake(i*pitch+.002,(i+1)*pitch-.002,[(.092,.015),(-.071,.015),
                     (-.081,.007),(-.076,-.029),(-.062,-.038),(.092,-.029)],
                     shade(tile,(.974,1.04,.988,1.008,1.)[(i+sign)%5]))
            # Separate soffit ribs and fascia returns lock into the rake board.
            bays=max(2,round((w+over)/.54))
            for i in range(bays):
                q=(i+.5)*(w+over)/bays
                rake(q-.026,q+.026,[(.014,-.154),(.014,-.196),(.035,-.208),(-b+.012,-.208),(-b+.012,-.154)],shade(color,1.09))
            timber_stop(f,sign*(w-.175),-.041,z-.209,color)
            if over>0:f.b(sign*(w-.08),-.064,z-.214,.124,.14,.261,color)
            else:f.b(sign*(w+over),-.083,z-.079,.087,.198,.229,color)
        f.b(0,-.056,z-.127,2*w-.033,.132,.161,color)
        f.b(0,-.077,z-.216,2*w-.049,.139,.028,shade(color,1.16))
        f.b(0,b-.017,high+.021,.217,.146,.137,shade(tile,1.04))
    else:
        over=roof['出檐']
        underside=z-over*roof['升高']/(h['深']/2)-roof['厚']
        f.b(0,-over-.043,underside+.042,2*w,.079,.077,color)
        n=round(2*w/.65)
        f.b(0,-over/2,underside-.014,2*w,.98*over,.036,shade(color,.87))
        for j in range(n):
            x=-w+(j+.5)*2*w/n
            f.b(x,-over/2,underside-.041,.092,over+.027,.101,color)
            f.rod((x,0,underside-.33),(x,-over+.04,underside-.064),.05,color,n=6)


def awning(g,cloth,plaque_x):
    a,b=cloth['从'],cloth['到']
    # Finish the canvas beside the ironwork on narrow bays.
    if abs(a-plaque_x)<.11:a=plaque_x+.11
    if abs(b-plaque_x)<.11:b=plaque_x-.11
    low,high=cloth['低边'],cloth['高']
    colors=cloth['颜色']
    count=max(1,round((b-a)/cloth['宽条']))
    length=cloth['伸出']
    front=-length+.045
    g.rod((a+.007,front,low-.027),(b-.007,front,low-.027),.027,'725f4e',n=10)
    for u in (a+.011,b-.011):
        g.b(u,-.061,2.276,.082,.103,.26,'51463d')
        g.b(u,-.064,high-.095,.082,.106,.117,'51463d')
        g.rod((u,-.088,2.228),(u,front,low-.031),.024,'51463d',n=9)
        g.rod((u,-.083,high-.09),(u,front,low-.031),.022,'51463d',n=9)
        g.rod((u-.034,front,low-.031),(u+.035,front,low-.031),.037,'97724a',n=9)
    for j in range(count):
        c=colors[j%2]
        p=a+j*(b-a)/count
        q=a+(j+1)*(b-a)/count
        def at(x,r):
            return x,-length*r,high+(low-high)*r-.032*sin(r*pi)
        for i in range(5):
            l=i/5
            r=(i+1)/5
            g.q(at(p,l),at(q,l),at(q,r),at(p,r),c)
        for k in range(10):
            def edge(t):
                u=a+(j+t)*(b-a)/count
                v=-length-.01*sin(pi*t)
                z=low-.119-.081*sin(pi*t)**.55
                return u,v,z
            x,y,z=edge(k/10)
            X,Y,Z=edge((k+1)/10)
            g.q((x,y,z),(X,Y,Z),(X,-length,low),(x,-length,low),c)
            g.rod((x,y,z),(X,Y,Z),.005,shade(c,.83),n=5)


def draw(h):
    p=h['位置']
    dx,dy=p['往右']
    frame=Local(*p['门面正中'],p['一楼地板海拔'],atan2(dy,dx),'Timber')
    plinth(frame,h)
    storefront(frame,h)
    upper(frame,h)
    eaves(frame,h)
    plaque(frame,h)
    if h['外观'].get('布棚'):awning(frame,h['外观']['布棚'],h['外观']['招牌']['中'])
    return frame


def data(fp):
    length,n=struct.unpack('<II',fp.read(8))
    return zlib.decompress(fp.read(n)) if n else b''


def replacement(v,frame,h,kind,rgba):
    center=(v[:,0]+v[:,1])+v[:,2]
    points=center.astype(float)/3
    dx=points[:,0]-frame.x
    dy=points[:,2]-frame.y
    x=frame.c*dx+frame.s*dy
    y=frame.s*dx-frame.c*dy
    z=points[:,1]-frame.h
    e=h['外观']
    if kind=='Timber':
        b=e['招牌']
        cuts=(abs(x-b['中'])<.114)&(z>2.595)&(z<3.43)&(y<0)
        if e.get('布棚'):
            b=e['布棚']
            for u in (b['从'],b['到']):
                cuts|=(abs(x-u)<.058)&(z>2.035)&(z<2.454)&(y<-.01)&(abs(z-(2.08-y*.32/b['伸出']))<.059)
    else:cuts=np.zeros(len(v),dtype=bool)
    if kind=='Walls':
        tones=np.rint(rgba[:,0,:3]*255).astype(int)
        shutter_color=e['窗板颜色']
        boards=(tones==mesh.rgb(shutter_color)).all(axis=1)
        slats=(tones==shade(shutter_color,.72)).all(axis=1)
        shutter_faces=(boards|slats)&(z>3.6)&(y<-.03)&(y>-.098)
        assert shutter_faces.sum()==52*sum(1 for p in e['窗'] if p['面']=='S' and p.get('窗板'))
        cuts|=shutter_faces
    if kind=='Walls' and e.get('布棚'):
        b=e['布棚']
        inside=(x>b['从']-.001)&(x<b['到']+.001)
        cuts|=inside&(abs(y+b['伸出'])<.005)&(z<b['低边'])&(z>b['低边']-.23)
        cuts|=inside&(y<-.2)&(abs(z-(b['高']+y*(b['高']-b['低边'])/b['伸出']))<.003)
    return center[cuts]


def produce(v,colors,frame,taken):
    """Replace just the two crates of six from trades_stock.box at 17653."""
    bodies=[]
    def turn(origin,profile,n,paint,vertex):
        points=[]
        tints=[]
        faces=[]
        for row,(r,h) in enumerate(profile):
            for j in range(n):
                x,y,z,light=vertex(r,h,2*pi*j/n)
                points.append(origin+(x,y,z))
                tints.append((*np.minimum(1.,paint[:3]*light),1.))
                if not row:continue
                a=(row-1)*n+j
                b=(row-1)*n+(j+1)%n
                if profile[row-1][0]:faces.append((a,b,a+n))
                if r:faces.append((b,b+n,a+n))
        # Normal sharing around each latitude and across the two poles gives
        # round highlights even at arm's length. Compute before quantization.
        ix=np.array(faces)
        p=np.array(points)[ix]
        face=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        smooth=np.zeros((len(points),3))
        for corner in ix.T:np.add.at(smooth,corner,face)
        for i in (0,len(points)-n):
            if not profile[i//n][0]:smooth[i:i+n]=smooth[i:i+n].sum(axis=0)
        smooth/=np.linalg.norm(smooth,axis=1)[:,None]
        bodies.append((p,smooth[ix],np.array(tints)[ix]))

    # Source batch: 5 radial segments * 4 bands * 2 triangles plus 12 for
    # the stem. Confirm centres, palette and source layout before replacement.
    for box,first in enumerate((15007,15379)):
        for j in range(6):
            a=first+52*j
            shell=np.unique(v[a:a+40].reshape(-1,3),axis=0).astype(float)
            assert len(shell)==25 and np.all(colors[a:a+40]==colors[a,0])
            origin=shell.mean(axis=0)
            origin[1]=(shell[:,1].max()+shell[:,1].min())/2
            dx,dy=origin[0]-frame.x,origin[2]-frame.y
            assert abs(frame.c*dx+frame.s*dy-(.615+box*.65+j%3*.177))<.01
            assert abs(frame.s*dx-frame.c*dy+.682+j//3*.178)<.01
            assert abs(origin[1]-frame.h-.468)<.01
            assert np.allclose(colors[a+40:a+52,0,:3],np.array([126,79,53])/255)
            assert not taken[a:a+52].any()
            taken[a:a+52]=True
            phase=j*2.41+box*1.3
            co,si=cos(phase),sin(phase)
            radius=.075+.004*sin(phase*2.3)-.002*box
            origin[0]+=.004*sin(phase*1.7)
            origin[2]+=.005*cos(phase*1.8)
            # Plum bloom is dusty blue near the shoulder, not polished black.
            hue=np.array([.702,.516,.583]) if box else colors[a,0,:3]
            hue=hue*(.965+.08*cos(phase))+[.057*sin(phase),.03*cos(phase),.02*sin(phase)]
            height=.072+.009*cos(phase)+box*.012
            lean=.012+.007*cos(j*4.2+box)
            def skin(r,h,t):
                # Citrus has shallow lobes at the crown, plums a narrow seam.
                t+=phase
                bulge=.017*cos(3*t+phase)+.012*sin(2*t-phase)
                if box:bulge-=.055*max(0.,cos(t-phase))**28
                else:bulge+=.029*cos(6*t+phase)*max(0.,h)**3
                width=r*radius*(1+bulge-.056*box*h)
                z=h*(height if h>0 else .083)
                tint=1.+.137*h+.036*cos(t+phase)*r-.10*max(0.,h)*(1-r)**2
                tilt=.5*h*(h+1)
                return width*cos(t)+lean*co*tilt,z,.961*width*sin(t)+lean*si*tilt,tint
            turn(origin,[(0,-1),(.31,-.957),(.59,-.83),(.813,-.62),(.891,-.49),
                         (.95,-.34),(.99,-.17),(1,0),(.99,.18),(.955,.35),(.902,.50),
                         (.82,.645),(.731,.759),(.62,.85),(.399,.95),
                         (.24,.968),(.125,.904),(0,.874)],28,hue,skin)
            root=origin+np.array([lean*co*.91,height*.88,lean*si*.91])
            def calyx(r,h,t):
                w=r*(.76+.24*cos(5*t+phase))
                return w*cos(t),h,w*sin(t),1+.083*sin(t+phase)
            turn(root,[(0,.0006),(.021,height*.072),(.011,height*.113),(0,.012)],
                 20,np.array([.39,.444,.192]),calyx)
            def stem(r,h,t):
                bend=h*(.08+6*h)
                return r*cos(t)+bend*co,h,r*sin(t)+bend*si,1.+.08*sin(t)
            tip=.021+.004*sin(j*1.6)+box*.012
            turn(root,[(.0056,.001),(.0047,.012),(.0037,tip),(0,tip+.0004)],
                 7,colors[a+40,0],stem)
            if j in ((0,4) if box else (1,3,5)):
                def leaf(r,h,t):
                    length=.054
                    across=r*cos(t)*.016
                    arch=.017*sin(h*pi)+h*.006+r*sin(t)*.002
                    return h*length*co-across*si,arch,h*length*si+across*co,1.+.15*cos(t)
                turn(root+[.002*co,tip*.56,.002*si],[(0,0),(.54,.22),(1,.45),(.65,.74),(0,1)],
                     8,np.array([.43,.60,.24]),leaf)
    return [np.concatenate(field).astype('<f4') for field in zip(*bodies)]


def bake(root):
    d=root/'小叶镇/房子设计/房子'
    homes={h['编号']:h for name in ['站前街','没有街名'] for h in json.loads((d/(name+'.json')).read_bytes()) if h['编号'] in SHOP}
    archive=json.loads((ROOT/'houses.json').read_bytes())
    assert homes.keys()==SHOP.keys()
    fit_gables(homes)
    batches={}
    for key,h in homes.items():
        assert abs(h['位置']['一楼地板海拔']-archive['anchors'][str(key)][1])<.001
        batches[key]=(draw(h),dict(mesh.groups))
        mesh.groups.clear()
    import io
    target=io.BytesIO()
    index={}
    for i,rows in enumerate(archive['streams']):
        filename=ROOT/('houses%02d.bin'%i)
        path=filename.relative_to('game').as_posix()
        with filename.open('rb') as fp:
            for kind,key in rows:
                pos=fp.tell()
                if key not in SHOP:
                    for j in range(4):
                        size,width=struct.unpack('<II',fp.read(8));fp.seek(width,1)
                    continue
                v=np.frombuffer(data(fp),'<f4').reshape(-1,3,3)
                data(fp)
                rgba=np.frombuffer(data(fp),'<f4').reshape(-1,3,4)
                data(fp)
                frame,groups=batches[key]
                cuts=replacement(v,frame,homes[key],kind,rgba)
                extra=groups.pop(kind,[])
                if kind=='Roofs' and '_joint' in homes[key]:
                    cuts=(v[:,0]+v[:,1])+v[:,2]
                    pts=fit_roof(v,frame,homes[key])
                    extra=np.concatenate((pts[:,:,[0,2,1]],rgba[:,0:1,:3]*255),axis=1).tolist()
                index.setdefault(path,{})[pos]=[kind,key,target.tell() if len(cuts) or extra else -1]
                if not len(cuts) and not extra:continue
                target.write(struct.pack('<I',len(cuts)))
                target.write(cuts.tobytes())
                raw=np.array(extra,dtype='<f4').reshape(-1,4,3)
                coords=raw[:,:3,[0,2,1]]
                n=np.cross(coords[:,2]-coords[:,0],coords[:,1]-coords[:,0])
                norms=np.linalg.norm(n,axis=1)
                valid=norms>1e-7
                n=n[valid]/norms[valid,None]
                rgba=np.ones((len(n),4),dtype='<f4')
                rgba[:,:3]=raw[valid,3]/255.
                block(target,coords[valid])
                block(target,n.repeat(3,axis=0))
                block(target,rgba.repeat(3,axis=0))
                print(key,kind,len(cuts),len(n))
    assert not any(groups for f,groups in batches.values())
    # A second marker-driven tent here would slice through the specified
    # awning, signs and support arms. Preserve all other street furniture.
    duplicate={17653:195,17651:243,17448:171,17452:219}
    # Three shops have only a street canvas. Lower its brackets and cloth
    # together, clearing the new sign while retaining pedestrian headroom.
    street_only={17652:243,17449:219,17450:219}
    totals=dict.fromkeys(duplicate|street_only,0)
    removed_basket=False
    name='town/leaf/fixtures00.bin'
    with (Path('game')/name).open('rb') as fp:
        for kind,key in json.loads((ROOT/'fixtures.json').read_bytes())['streams'][0]:
            pos=fp.tell()
            v=np.frombuffer(data(fp),'<f4').reshape(-1,3,3)
            normals=np.frombuffer(data(fp),'<f4').reshape(-1,3,3)
            colors=np.frombuffer(data(fp),'<f4').reshape(-1,3,4)
            data(fp)
            if kind!='Props':continue
            center=(v[:,0]+v[:,1])+v[:,2]
            a=center.astype(float)/3
            taken=np.zeros(len(v),dtype=bool)
            shift=np.zeros(len(v),dtype=bool)
            for k in totals:
                frame=batches[k][0]
                dx=a[:,0]-frame.x
                dy=a[:,2]-frame.y
                u=frame.c*dx+frame.s*dy
                q=frame.s*dx-frame.c*dy
                t=a[:,1]-frame.h
                cut=(abs(u)<homes[k]['宽']/2)&(q<.05)&(q>-1.33)&(t>2.12)&(t<3.1)
                totals[k]+=int(cut.sum())
                taken|=cut
                if k in street_only:shift|=cut
            # #740 a3f91a5c3: keep the planters pending the new sample.
            # Only remove the free-standing basket at 17452 (things.basket):
            # vessel, rim, fill, handle and four green contents, in that order.
            if pos==10903889:
                start=6388
                for count,tone in ((24,'c28c4d'),(24,'d59a54'),(24,'704932'),(42,'ab7545')):
                    assert np.allclose(colors[start:start+count,:,:3],np.array(mesh.rgb(tone))/255)
                    start+=count
                basket=slice(6388,start+4*16)
                frame=batches[17452][0]
                x,y,z=frame.at(.302,-1.306,.374)
                offset=a[basket]-[x,z,y]
                assert np.max(np.linalg.norm(offset[:,[0,2]],axis=1))<.36
                assert np.max(np.abs(offset[:,1]))<.26
                assert not taken[basket].any()
                taken[basket]=True
                removed_basket=True
            fruit=produce(v,colors,batches[17653][0],taken) if pos==10535530 else None
            if taken.any():
                index.setdefault(name,{})[pos]=['StationCut',0,target.tell()]
                target.write(struct.pack('<I',int(taken.sum())))
                target.write(center[taken].tobytes())
                moved=v[shift].copy()
                moved[:,:,1]-=.222
                for j,layer in enumerate((moved,normals[shift],colors[shift])):
                    block(target,np.concatenate((layer,fruit[j])) if fruit else layer)
    assert removed_basket
    assert totals==(duplicate|street_only),totals
    table=json.dumps(index,separators=(',',':')).encode()
    pending=OUT.with_suffix('.bin.tmp')
    pending.write_bytes(struct.pack('<I',len(table))+table+target.getvalue())
    pending.replace(OUT)


if __name__=='__main__':
    bake(Path(sys.argv[1]))
