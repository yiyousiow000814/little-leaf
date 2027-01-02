"""星川. Dimensioned street scenery and survey fixtures. No text or extra lit signs."""
from collections import Counter
from math import pi,tau,sin,cos,dist,atan2,sqrt
import json
import re

import shapely as sh
from bake_town import Archive,geo,read,mesh

RED='b53f39'
GOLD='dfaa51'
WOOD='935942'
CREAM='f5e3bd'
BLACK='273046'
GREEN='43856f'
SILVER='a2b3bb'
BLUE='478dad'


def line(f,points,r,c,n=6):
    for a,b in zip(points,points[1:]):f.rod(a,b,r,c,n=n)


def ring(f,x,y,z,r,c,width,n=32,start=0,end=tau):
    line(f,[(x+r*cos(start+(end-start)*j/n),y,z+r*sin(start+(end-start)*j/n)) for j in range(n+1)],width,c)


def disc(f,x,y,z,r,c,depth=.08,n=28):
    for side in (-1,1):
        f.rod((x,y,z),(x,y+side*depth*.5,z),r,c,n=n)


def leaf(f,x,y,z,r,a,c):
    u,v=cos(a)*r,sin(a)*r
    top=(x+u,y,z+v)
    mid=(x+u*.54,y+r*.25,z+v*.54)
    for side in (-1,1):
        p=(x+.44*u-side*.32*v,y,z+.44*v+side*.32*u)
        f.tri((x,y,z),mid,p,c)
        f.tri(p,mid,top,mesh.shade(c,.86))


def mask(f,x,y,z,r,index=0,deer=False):
    c=['ba6141','6eb597','e9be78','518d90','ceb678'][index%5]
    f.ball(x,y,z,r,c,.37,1,14)
    for s in (-1,1):
        f.ball(x+s*r*.38,y+r*.27,z-.08*r,r*.4,CREAM,.3,.77,9)
        f.ball(x+s*r*.38,y+r*.38,z+.14*r,r*.205,BLACK,.22,.55,8)
        f.ball(x+s*r*.38,y+r*.431,z+.18*r,r*.055,CREAM,.3,.9,6)
        f.tri((x+s*r*.19,y,z+.72*r),(x+s*r*.86,y,z+.44*r),(x+s*r*.89,y,z+1.36*r),c)
        for j in range(3):
            leaf(f,x+s*r*.78,y,z-r*.18*j,r*.64,pi*(s<0)-s*j*.24,GOLD if not deer else '95b462')
        if deer:
            line(f,[(x+s*u*r,y,z+v*r) for u,v in ((.42,.58),(.75,1.23),(1.66,1.7),(1.75,2.2))],.091*r,WOOD)
            for j in range(4):
                u=1+j*.23
                leaf(f,x+s*u*r,y,z+(1.35+j*.12)*r,.51*r,1.92+s*.35,'75aa58')
    f.ball(x,y+.34*r,z-.27*r,r*.27,c,.7,1.27,9)
    f.ball(x,y+.51*r,z-.45*r,.105*r,BLACK,1.,.83,8)


def proscenium(f):
    f.b(0,0,11.94,15.6,1.26,1.46,CREAM)
    for h in (11.26,12.66):f.b(0,0,h,15.6,1.34,.19,WOOD)
    for j in range(42):
        u=pi*j/42
        v=pi*(j+1)/42
        a=(7.65*cos(u),0,12.65+3.63*sin(u))
        b=(7.65*cos(v),0,12.65+3.63*sin(v))
        f.q((a[0],0,12.62),(b[0],0,12.62),b,a,'963544')
        f.rod(a,b,.12,WOOD)
        for side in (-1,1):
            leaf(f,a[0],side*.12,a[2],.68,u+(side*.66),['759a59','e4b358','4d8446'][j%3])
    for side in (-1,1):mask(f.sub(0,.15*side,14.4,pi if side<0 else 0),0,0,0,1.13)
    # Swags and side drops. Keep the central span above the 7.2 m clearance line.
    for x in (-5,0,5):
        for j in range(6):
            for i in range(24):
                def drape(i,a):
                    t=i/24
                    return (x-2.5+5*t,.17*cos(a*pi)-j*.018,11.25-.12*j-(.21+.523*j)*sin(pi*t)-.49*a)
                f.q(drape(i,0),drape(i+1,0),drape(i+1,1),drape(i,1),['a22636','8c2234'][j%2])
                f.rod(drape(i,1),drape(i+1,1),.052,'da5357',n=4)
    for s in (-1,1):
        for j in range(10):
            u=5.9+j*.18
            f.rod((s*u,.18*cos(j*pi),2.9),(s*(6.4+.065*j),0,5.5),.17,'a52134',.11,8)
            f.rod((s*(6.4+.065*j),0,5.5),(s*(4.68+j*.32),.17*cos(j*pi),11.16),.11,'992638',.28,8)
        f.b(s*6.7,0,5.55,1.14,.91,.25,GOLD)


def moon(f,r,fraction,side):
    # The bare hoops show through the unpapered part of each moon.
    ring(f,0,0,0,r*.976,WOOD,.024*r,48)
    for j in range(-4,5):
        z=j*.2
        a=sqrt(1-z*z)
        for e in (-1,1):
            line(f,[(r*a*cos(i*pi/18),e*r*.33*a*sin(i*pi/18),r*(z-.09*a*sin(i*pi/18)))
                    for i in range(19)],.014*r,WOOD,5)
    for j in range(24):
        def sheet(i,t,e):
            b=(i-12)*pi/24
            u=1-2*t*fraction
            return (side*r*u*cos(b),e*r*.33*cos(b)*sqrt(max(0,1-u*u)),r*sin(b))
        for e in (-1,1):
            for i in range(14):
                f.q(sheet(j,i/14,e),sheet(j+1,i/14,e),sheet(j+1,(i+1)/14,e),sheet(j,(i+1)/14,e),'ffdfa0')
            f.rod(sheet(j,1,e),sheet(j+1,1,e),r*.02,WOOD,n=5)


def hanging(f,name,length,height):
    if name=='挂面具的绳':
        for j in range(1,11):
            x=length*j/11
            z=height(j/11)
            f.rod((x,0,z),(x,0,z-.32),.019,WOOD)
            if j%2:mask(f,x,0,z-.745,.39,j)
            else:f.ball(x,0,z-.51,.22,CREAM,1,1.15,9)
    if name=='灯笼绳':
        for j in range(1,12):
            x=length*j/12
            z=height(j/12)
            f.rod((x,0,z),(x,0,z-1),.16,BLACK,n=8)
            f.ball(x,0,z-.55,.39,[RED,CREAM,'df8d42'][j%3],1,1.14,11)
    if name.startswith('五线谱'):
        for j in range(1,9):
            t=j/9
            u=length*t
            z=height(t)+.225*((j*7)%6)
            f.ball(u,0,z,.34,GOLD,.29,.64,11)
            f.rod((u+.3,0,z),(u+.3,0,z+1.23),.044,GOLD)
            line(f,[(u+.29,0,z+1.23),(u+.6,0,z+1.1),(u+.75,0,z+.91)],.044,GOLD)
    if name=='大钥匙的绳':
        q=f.sub(length/2,0,height(.5)-2.)
        for x in (-2.,2.):
            q.rod((x,0,.92 if x<0 else .12),(x,0,height(.5+x/length)-q.h+f.h),.031,BLACK)
        ring(q,-2,0,0,.99,GOLD,.15)
        for z in (-.45,.45):ring(q,-2.34,0,z,.468,GOLD,.069)
        q.rod((-1.,0,0),(3.,0,0),.145,GOLD,n=12)
        for x,h in [(1.78,.79),(2.2,.52),(2.73,.94)]:q.b(x,0,-h/2,.22,.28,h,GOLD)


def cable(row,topo,levels,moon_row):
    a,b=row['两头']
    p,q=a['点'],b['点']
    length=dist(p,q)
    name=row['名字']
    f=mesh.Frame(*p,0,atan2(q[1]-p[1],q[0]-p[0]),'Paint')
    z0,z1=topo.z(*p),topo.z(*q)
    def height(t):return z0+(z1-z0)*t+row['高']-4*t*(1-t)*(row['高']-row['最低'])
    for j in range(5 if name.startswith('五线谱') else 1):
        line(f,[(i*length/32,0,height(i/32)+.22*j) for i in range(33)],.027,BLACK)
    for t,site in enumerate((a,b)):
        z=height(t)
        if '房子' in site:
            roof=levels[site['房子']][0]+levels[site['房子']][2]
            # Where the surveyed line is higher than the eaves, fix a mast to the wall.
            if z>roof:f.rod((length*t,0,roof-1.3),(length*t,0,z+.15),.082,BLACK)
            f.ball(length*t,0,z,.132,GOLD)
    if name=='吊月亮的绳':
        u=dist(p,moon_row['位置'])
        f.rod((u,0,height(u/length)),(u,0,topo.z(*moon_row['位置'])+moon_row['顶']-.06),.04,WOOD)
    if name=='大灯泡的绳':
        f.rod((6.5,0,height(6.5/length)),(6.5,0,topo.z(25207.3,10270)+18.4),.09,BLACK)
    hanging(f,name,length,height)


def booth(f,w,d,h,kind):
    f.b(0,0,.63,w,d,.86,WOOD)
    f.b(0,0,1.09,w+.08,d+.08,.095,CREAM)
    for side in (-1,1):
        f.rod((side*(w/2-.07),0,.72),(side*(w/2-.07),0,h-.15),.054,WOOD)
        disc(f,side*w*.31,d/2,.29,.29,BLACK,.19,12)
    for j in range(10):
        x=w*(j/10-.5)
        for s in (-1,1):
            f.q((x,0,h),(x+w*.1,0,h),(x+w*.1,s*d*.5,h-.31),(x,s*d*.5,h-.31),CREAM if j%2 else RED)
    for j in range(5):
        x=(j-2)*w*.184
        if kind=='面具小摊':
            for i in (0,1):mask(f,x,0,1.38+i*.53,.205,j+3*i)
        elif kind=='花车':
            f.rod((x,0,1.14),(x,0,1.41),.165,WOOD,.22,n=8)
            for i in range(6):f.ball(x+.12*cos(i),.13*sin(i),1.52+.1*cos(i),.122,['eeaa55','e47778',CREAM][j%3])
        else:
            f.rod((x,0,1.13),(x,0,1.24),.14,GOLD,.2,n=10)
            for i in range(4):f.ball(x+.094*cos(i*1.58),.094*sin(i*1.58),1.29,.094,CREAM)


def music(f,name):
    if name=='大耳机':
        for r,c in ((6.46,RED),(6.08,CREAM)):
            ring(f,0,0,3.28,r,c,.52,42,0,pi)
        for side in (-1,1):
            f.rod((side*5.25,0,2.45),(side*6.35,0,2.45),2.45,BLACK,n=24)
            f.rod((side*6.35,0,2.45),(side*7.23,0,2.45),2.45,RED,2.04,n=24)
            f.rod((side*7.23,0,2.45),(side*7.5,0,2.45),1.39,GOLD,n=20)
    elif name=='大唱片':
        disc(f,0,0,2.7,2.7,'1e223c',.5,48)
        for s in (-1,1):
            for i in range(4):ring(f,0,.255*s,2.7,1.22+.37*i,'383d58',.05,48)
        disc(f,0,0,2.7,.92,GOLD,.59)
        disc(f,0,0,2.7,.16,CREAM,.61)
    else:
        f.b(0,-.31,.64,1.9,.43,1.28,'275459')
        f.b(0,.21,.64,1.9,.69,.14,'477976')
        for s in (-.81,.81):f.b(s,.23,.3,.13,.13,.6,'275459')
        for i in range(28):
            x=(i-13.5)*.062
            f.b(x,.23,.76,.059,.5,.09,CREAM)
            if i%7 not in (2,6):f.b(x+.031,.12,.82,.035,.27,.06,BLACK)
        f.ball(.16,-.31,1.41,.33,'bd8753',.6,.45)
        f.ball(-.17,-.26,1.44,.15,'d8aa6b',1,.87)
        for s in (-.25,-.1):f.rod((s,-.26,1.49),(s,-.28,1.67),.069,'bd8753',.007,n=5)


def hotel(f,name,w,d,bell):
    if name=='三只叠起来的大皮箱':
        for i,c in enumerate(('b27043','377e71','a43942')):
            g=f.sub(0,0,.9+i*1.8,.085*i)
            t=3.3-i*.47
            g.b(0,0,0,t,1.6-.21*i,1.78,c)
            for e in (-1,1):
                y=e*(.81-i*.105)
                for s in (-1,1):
                    g.b(s*t*.32,y,0,.15,.06,1.8,'693c30')
                    g.b(s*t*.32,y*1.036,.075,.175,.06,.25,GOLD)
                    for z in (-.73,.73):g.b(s*(t/2-.18),y,z,.32,.075,.29,GOLD)
                g.rod((-.32,y,.56),(.32,y,.56),.07,WOOD)
                leaf(g,0,y,.16,.71,-1.69,'a8c864')
    elif name=='一排五个挂钟':
        for i in range(5):
            x=(i-2)*1.65
            disc(f,x,0,1.05,.79,GOLD,.25)
            disc(f,x,.136,1.05,.70,'faf1d7',.029)
            for j in range(12):
                a=j*tau/12
                f.rod((x+.55*sin(a),.162,1.05+.55*cos(a)),(x+.65*sin(a),.162,1.05+.65*cos(a)),.022,BLACK)
            for a,r in ((i*1.1,.56),(i*.83+2,.37)):
                f.rod((x,.173,1.05),(x+r*sin(a),.173,1.05+r*cos(a)),.035,BLACK)
    elif name=='旅馆门廊':
        f.b(0,0,.038,w*.54,d,.065,RED)
        f.b(0,0,4.05,w,d,.45,'276054')
        f.b(0,0,4.255,w+.035,d+.035,.077,GOLD)
        for e in (-1,1):
            f.rod((e*(w/2-.25),d/2-.23,-.32),(e*(w/2-.25),d/2-.23,3.98),.114,GOLD,n=10)
            for j in range(6):f.ball(e*(.16+j*.34),d/2,4.,.067,CREAM)
        if bell:
            f.rod((0,0,4.29),(0,0,4.42),1.15,WOOD,n=24)
            f.ball(0,0,4.39,1.12,GOLD,1,.82,24)
            f.ball(0,0,5.36,.21,GOLD,1,.8,12)
    elif name=='木头指路牌':
        f.rod((0,0,0),(0,0,4.7),.14,WOOD)
        for i in range(4):
            g=f.sub(0,0,3.1+.44*i,pi*(i%2)+.12*i)
            g.b(.68,.15,0,1.7,.16,.36,[RED,GREEN,BLUE,WOOD][i])
            g.tri((1.5,.15,-.25),(1.5,.15,.25),(1.79,.15,0),GOLD)
            leaf(g,.55,.24,0,.34,.34,CREAM)


def electric(f,name):
    if name=='大灯泡':
        for j in range(8):
            h=7.14+j*.34
            f.rod((0,0,h),(0,0,h+.33),.91,GOLD if j%2 else '986438',n=20)
        f.ball(0,0,2.85,2.29,'fff0ba',1,1.236,28)
        f.rod((0,0,3.7),(0,0,7.28),2.08,'ffe6a6',.86,n=22)
        for s in (-1,1):
            g=f.sub(0,0,a=0 if s>0 else pi)
            for j in (-1,1):
                line(g,[(j*1.28*sin(i*pi/14),2.29-.46*sin(i*pi/14),1.25+i*.245) for i in range(15)],.068,'ee9733')
            g.rod((0,2.27,1.26),(0,2.27,4.72),.058,'ee9733')
        line(f,[(-6.5,4,4),(-5.3,4,4),(-4.7,3.6,4.2)]+[(-4.7+4.7*i/22,3.6*(1-i/22),4.2+5.68*i/22+3.7*sin(pi*i/22)) for i in range(1,23)],.127,RED)
        f.b(-6.56,4,4,.57,2.9,3.16,'f1e8d7')
        f.rod((-6.25,4,4),(-5.27,4,4),1.04,SILVER,.58,n=14)
    elif name=='大收音机':
        f.b(0,0,1.7,4.6,2.4,3.4,GREEN)
        f.b(0,1.21,1.7,4.3,.12,3.12,'487775')
        disc(f,-.86,1.27,1.7,1.17,GOLD)
        disc(f,-.86,1.34,1.7,1.05,BLACK)
        for i in range(10):f.b(-.86,1.41,.8+.2*i,2*sqrt(1-(i*.2-.9)**2),.089,.052,SILVER)
        for i in range(2):disc(f,.73+i*.82,1.37,1.1,.32,CREAM)
        f.b(1.14,1.36,2.35,1.68,.12,.6,CREAM)
        for i in range(10):f.b(.48+i*.14,1.43,2.34,.037,.05,.28,RED)
    else:
        f.b(0,0,.16,2.37,1.98,.32,BLUE)
        f.b(0,0,1.28,.48,.5,2.19,'336c86')
        for y in (-.57,.57):ring(f,0,y,2.4,1.74,BLUE,.049)
        for j in range(24):
            a=tau*j/24
            x,z=1.74*sin(a),2.4+1.74*cos(a)
            line(f,[(0,.88,2.4),(x,.57,z),(x,-.57,z),(0,-.88,2.4)],.024,SILVER)
            if j%4==0:
                f.q((0,0,2.4),(x*.63,0,z*.63+.888),(x*.9,0,z*.9+.24),
                    (1.5*sin(a+.7),0,2.4+1.5*cos(a+.7)),BLUE)
        disc(f,0,0,2.4,.36,CREAM,1.85)


def street(row,topo):
    name=row['名字']
    x,y=row['位置']
    a,b,c,d=row['占地']
    w,h=dist(a,b),dist(b,c)
    angle=atan2(b[1]-a[1],b[0]-a[0])
    f=mesh.Frame(x,y,topo.z(x,y)+row['底'],angle,'Paint')
    height=row['顶']-row['底']
    if name=='红幕戏台框的柱子':
        f.b(0,0,height/2-.16,.78,.78,height+.32,'8e3630')
        for z in (.44,4.89,11.4):f.b(0,0,z,.86,.86,.19,GOLD)
    elif name=='红幕戏台框':
        proscenium(f.sub(0,0,z=-row['底']))
    elif name=='月亮灯':
        fraction=int(re.search(r'(\d+)%',row['说明'])[1])/100
        moon(f.sub(0,0,z=height/2),height*.5,fraction,1 if '右' in row['说明'] else -1)
    elif name=='面具墙':
        f.b(0,0,4.9,w,.38,9.8,'754731')
        for i in range(7):f.b(0,.22,.3+1.54*i,w,.16,.14,'b17c4a')
        for s in (-1,1):
            g=f.sub(0,0,a=pi if s<0 else 0)
            mask(g,0,.31,4.8,1.65,0,True)
            for j in range(6):mask(g,2.8*(1-2*(j%2)),.29,1.5+2.42*(j//2),.72,j)
    elif name=='矮戏台':
        g=f.sub(0,0,a=-pi/2)
        g.b(0,0,.38,h,w,.8,WOOD)
        g.b(0,-w/2+.13,3.16,h,.23,4.8,'852735')
        g.b(0,0,5.5,h,w,.26,WOOD)
        for s in (-1,1):
            g.b(s*h*.45,w*.46,3.11,.27,.29,4.72,WOOD)
            for i in range(6):g.rod((s*(h*.47-i*.11),w*.47,.75),(s*(h*.47-i*.25),w*.47,5.45),.107,RED,.16)
        mask(g,0,w*.45,6.2,1.02,2)
    elif name.endswith('小摊') or name in ('小吃车','花车'):booth(f,w,h,height,name)
    elif row['街']=='唱片行街':music(f.sub(0,0,a=-pi/2 if name!='街边钢琴' else pi/2),name)
    elif row['街']=='站西':
        face=0 if name=='三只叠起来的大皮箱' else pi/2 if x>25700 else -pi/2
        hotel(f.sub(0,0,a=face),name,h,w,'叫人铃' in row['说明'])
    elif row['街']=='电气街':
        rot={'大灯泡':0,'大风扇':pi/2,'大收音机':-pi/2}[name]
        electric(f.sub(0,0,a=rot),name)
    else:raise ValueError(row)


def tower(D):
    from facades5 import Local
    from star_homes import color
    design=json.loads((D/'房子设计/大房子/大房子.json').read_bytes())
    h=next(h for h in design if h['编号']==176)
    p=h['位置']
    f=Local(*p['门面正中'],p['一楼地板海拔'],atan2(p['往右'][1],p['往右'][0]),'Paint')
    for item in h['外面的东西']:
        kind=item['东西']
        c=color(item.get('料',item.get('颜色')))
        z=item.get('底',0)
        if kind=='杆':f.rod(item['起点'],item['终点'],item['半径'],c,n=8)
        elif kind=='圆柱':
            u,v=item['u'],item['v']
            f.rod((u,v,z),(u,v,z+item['高']),item['半径'],c,n=item.get('数',14))
        elif kind in ('方块','铺地'):
            a,b,x,y=item['范围']
            t=item.get('高',.042)
            f.b((a+x)/2,(b+y)/2,z+t/2,x-a,y-b,t,c)
        elif kind=='灯泡':f.sub(key='PorchLight').ball(item['u'],item['v'],z,item['半径'],c)
        else:raise ValueError(item)


def wheel(f,scale):
    r=17.15*scale
    h=r+3.33*scale
    for s in (-1,1):
        for e in (-1,1):
            f.rod((r*.53*e,3.16*scale*s,0),(0,2.05*scale*s,h),.62,'e3d9c4',.4,n=9)
            f.b(r*.53*e,3.16*scale*s,.57,3,1.15,1.56,'929c9e')
        for radius in (r,r*.862):
            ring(f,0,s*1.48,h,radius,'f7e8d4',.18,48)
    disc(f,0,0,h,2.75,RED,6.)
    disc(f,0,0,h,1.66,GOLD,6.22)
    for j in range(24):
        a=tau*j/24
        x,z=r*cos(a),r*sin(a)
        for s in (-1,1):
            f.rod((0,s*1.48,h),(x,s*1.48,h+z),.108,CREAM)
            f.rod((x,s*1.48,h+z),(.862*r*cos(a+tau/24),s*1.48,h+.862*r*sin(a+tau/24)),.099,RED)
        f.rod((x,-1.63,h+z),(x,1.63,h+z),.15,BLACK)
        g=f.sub(x,0,h+z-.12)
        c=(RED,GREEN,GOLD,BLUE)[j%4]
        g.b(0,0,-1.58,2.74,2.11,2.29,c)
        g.b(0,0,-1.32,2.78,2.14,1.11,'7fc0c9')
        for e in (-1,1):g.b(e*.72,0,-1.25,.075,2.21,1.34,CREAM)
        g.b(0,0,-.38,3.,2.43,.24,CREAM)
        g.b(0,0,-.18,.41,.58,.37,BLACK)


def site_tool(f,k,s):
    if k=='towercrane':
        for a in (-1,1):
            for b in (-1,1):f.b(a,b,16,.21,.21,33,'e9a345')
            for j in range(16):
                z=2*j
                f.rod((a,-1,z),(a,1,z+2),.094,GOLD)
                f.rod((-1,a,z),(1,a,z+2),.094,GOLD)
            f.rod((0,0,37),(12+a*19,0,33),.056,BLACK)
            for h in (31.65,33.):f.b(11,a*.74,h,48.4,.13,.15,GOLD)
            for j in range(24):
                x=-13+j*2
                for u in (0,1):f.rod((x+u,a*.74,31.65+u*1.35),(x+u+1,a*.74,33-u*1.35),.071,GOLD)
        f.b(0,0,34.8,.72,.72,4.74,GOLD)
        f.b(-10.4,0,32,4,2.67,3,'8e8d80')
        f.b(2.2,-1,30.87,2.4,1.71,2.7,'477b95')
        f.rod((26,0,31.65),(26,0,17),.036,BLACK)
        f.ball(26,0,16.82,.35,GOLD)
    elif k in ('roller','paver'):
        f.b(0,0,1.37*s,6*s,2.61*s,.77*s,'e5a541')
        f.b(-s,0,2.6*s,2.29*s,2.2*s,1.84*s,'5b828f')
        f.b(-s,0,3.56*s,2.52*s,2.43*s,.18*s,GOLD)
        for a in (-1,1):
            f.rod((a*2*s,-1.46*s,.92*s),(a*2*s,1.46*s,.92*s),.92*s,'768081' if a==1 and k=='roller' else BLACK,n=16)
        if k=='paver':f.b(2*s,0,1.95*s,2.16*s,3.26*s,.78*s,BLACK)
    elif k=='barrier':
        for x in (-2.95,2.95):
            f.b(x*s,0,.61,.2,.22,1.5,BLACK)
            f.b(x*s,0,.12,.47,.72,.25,SILVER)
        for j in range(12):f.b((j-5.5)*.62*s,0,.98,.62*s,.14,.54,RED if j%2 else CREAM)
    elif k=='beamstack':
        for x in (-.44,0,.44):
            for j in range(4):
                f.b(0,x,j*.3+.15,8.9,.082,.3,'586377')
                f.b(0,x,j*.3+.3,8.9,.36,.063,SILVER)


def utilities(f,k,s):
    if k=='ferris':wheel(f,s)
    elif k=='helipad':
        f.rod((0,0,0),(0,0,.102),6*s,'537b70',n=36)
        for j in range(36):
            a,b=tau*j/36,tau*(j+1)/36
            f.q(*[(r*cos(t)*s,r*sin(t)*s,.117) for r,t in ((4.7,a),(5,a),(5,b),(4.7,b))],CREAM)
        for x in (-1.45,1.45):f.b(x*s,0,.123,.63*s,5*s,.04,CREAM)
        f.b(0,0,.123,2.75*s,.62*s,.04,CREAM)
    elif k=='solar':
        f.b(0,0,.31,5*s,2.23*s,.51,SILVER)
        for i in range(8):
            for j in (-1,1):f.b((i-3.5)*.685*s,j*.65*s,.61,.643*s,1.25*s,.088,'385476')
    elif k=='roofgear':
        f.b(0,0,.729,6.36*s,2.38*s,1.4,'acaca6')
        for i in (-2,0,2):
            f.rod((i*s,0,1.38),(i*s,0,1.58),.84*s,'455861',n=14)
            for j in range(-3,4):f.b(i*s,j*.18*s,1.61,1.26*s,.046,.05,SILVER)
    elif k=='escal':
        for j in range(27):f.b(0,j*.294-3.84,.083*(j+1),5.2,.295,.166*(j+1),SILVER)
        for u in (-2.55,0,2.55):f.rod((u,-4.,1.),(u,4.,5.45),.089,BLACK)
    elif k=='torii':
        for e in (-1,1):
            f.rod((e*2.55*s,0,-.4),(e*2.4*s,0,6*s),.31*s,RED)
            f.b(0,0,4.15*s,6.94*s,.36*s,.43*s,RED)
        f.b(0,0,5.81*s,8.45*s,.76*s,.64*s,RED)
        f.b(0,0,6.17*s,8.6*s,1.22*s,.33*s,BLACK)
    elif k=='rb_6':
        f.rod((0,0,-.35),(0,0,.32),10,'aead9b',n=40)
        f.rod((0,0,.32),(0,0,.39),9.65,'80a753',n=40)
    else:site_tool(f,k,s)


def sign(f,k):
    flat=k.startswith('neonw')
    billboard=k=='billboard'
    i=0 if billboard else ord(k[-1])-97
    w,d,h=(10,.23,3.2) if billboard else (3.4,.36,.97) if flat else (1.4,.3,2.69)
    g=f.sub(0 if billboard else .23 if flat else .72,0,h/2,-pi/2 if flat or billboard else 0)
    if billboard:
        for x in (-4.,0,4.):
            g.rod((x,-2.75,-h/2),(x,0,h/2),.087,SILVER)
            g.rod((x,0,-h/2),(x,0,h/2),.092,BLACK)
    g.b(0,0,0,w,d,h,BLACK)
    t=min(w,h)
    for e in (-1,1):
        y=e*(d/2+.014)
        g.b(0,y,0,w-.09,.027,h-.079,[GREEN,RED,'51547a','db9846','457198'][i])
        for j in (-1,0,1):
            x=j*w*.30 if w>h else 0
            z=j*h*.30 if w<h else 0
            yy=y+.024*e
            if (j+i)%3==0:
                disc(g,x,yy,z,.22*t,BLACK,.033,12)
                disc(g,x,yy+.022*e,z,.105*t,GOLD,.033,10)
            if (j+i)%3==1:
                g.b(x,yy,z,.41*t,.04,.22*t,CREAM)
                ring(g,x+.2*t,yy,z,.085*t,CREAM,.026*t,n=8)
            if (j+i)%3==2:
                g.b(x,yy,z-.061*t,.31*t,.036,.19*t,CREAM)
                for s in (-1,1):g.b(x+s*.092*t,yy,z+.065*t,.057*t,.04,.15*t,CREAM)


def wear(f,roof):
    for j in range(4):f.b((j-1.5)*1.84,0,roof+.54,1.77,2.1,.1,'426986')
    for i in range(16):
        x=i*.5-4
        def p(u,z):return u,.85*(1-(u/4)**2),z
        f.q(p(x,0),p(x+.5,0),p(x+.5,2.62),p(x,2.62),'6490ac')
        f.rod(p(x,0),p(x,2.62),.041,SILVER)
        if i%3==0:f.ball(x,1.13,.5,.45,'739a55',.76,1.55,8)


def fixtures(D,topo,levels):
    from star_homes import designs
    houses=list(geo('房子'))
    tree=sh.STRtree([g for p,g in houses])
    facades={r['编号']:r for r in designs(D.parent) if '外观' in r}
    counts,covered=Counter(),Counter()
    kinds=set('skytower ferris helipad torii roofgear escal towercrane roller paver solar rb_6 barrier billboard beamstack sr_wear'.split())
    for p,g in geo('小物件'):
        k=p['kind']
        if not k.startswith('neon') and k not in kinds:continue
        x,y=g.coords[0]
        z=topo.z(x,y)
        f=mesh.Frame(x,y,z,p.get('angle',0),'Paint')
        counts[k]+=1
        if k=='skytower':
            tower(D)
            continue
        if k in ('helipad','roofgear','solar','billboard','sr_wear') or k.startswith('neon'):
            owner,poly=houses[tree.nearest(g)]
            key=owner['id']
            base,_,eave,*rest=levels[key]
            roof=base+eave
            design=facades.get(key)
            if k.startswith('neon') or k=='billboard':
                # The new, individually drawn signs supersede the older survey
                # symbols at the same wall. Test their actual map position.
                if k.startswith('neon') and design:
                    pos=design['位置']
                    def same_spot(item):
                        u,v=item['中'],item['在']
                        point=[a+b*u+c*v for a,b,c in zip(pos['门面正中'],pos['往右'],pos['往屋里'])]
                        return item['宽']>.2 and dist(point,(x,y))<.9+max(item['宽'],item['伸出'])*.5
                    if any(same_spot(it) for it in design['外观']['招牌']):
                        covered[k]+=1
                        continue
                f.h=roof if k=='billboard' else base+3.5
                sign(f,k)
                a,b=poly.exterior.interpolate(poly.exterior.project(g)).coords[0]
                if dist((a,b),(x,y))>.1:
                    for dz in (.19,.77):
                        z=f.h+dz
                        mesh.Frame(key='Paint').rod((x,y,z),(a,b,z),.064,BLACK)
                continue
            if k=='sr_wear':
                wear(f,roof-z)
                continue
            if k=='roofgear' and design and any(ob['东西']=='空调外机' for ob in design['外观']['屋顶'].get('东西',[])):
                covered[k]+=1
                continue
            if k!='helipad' or g.within(poly):f.h=roof+.02
        utilities(f,k,p.get('scale',1))
    return counts,covered


def build(D,topo,out):
    data=read('街上的造型.json')
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    archive=Archive(out,'ornaments')
    names=Counter()
    for post in data['杆子']:
        x,y=post['点']
        f=mesh.Frame(x,y,topo.z(x,y),0,'Paint')
        iron=post['说明']=='细铁杆'
        f.rod((0,0,-.38),(0,0,post['高']),.094 if iron else .15,BLACK if iron else WOOD,n=10)
        f.rod((0,0,-.25),(0,0,.44),.19,SILVER,n=9)
    rows=data['造型']
    for i,row in enumerate(rows):
        if row['名字']=='四等星的小舞台':continue  # star.gd owns the plaza.
        if '两头' in row:cable(row,topo,levels,rows[i+1])
        else:street(row,topo)
        names[row['名字']]+=1
    archive.drain()
    counts,covered=fixtures(D,topo,levels)
    archive.drain()
    assert sum(names.values())==51 and len(data['杆子'])==9
    archive.close(dict(scenery=names,posts=len(data['杆子']),stage='star.gd',fixtures=counts,already_in_houses=covered))
