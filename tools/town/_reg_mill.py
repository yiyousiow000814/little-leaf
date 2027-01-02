"""The forest sawmill's race, flume and six-metre wheel, in survey metres."""
import json
from math import atan2, cos, hypot, sin, tau
import numpy as np
import shapely as sh
from mesh import Frame, shade


def prepare(D,t):
    objects=json.loads((D/'地图'/'街上的造型.json').read_bytes())['东西']
    dams=[sh.Polygon(o['边']) for o in objects if o['名字']=='石渠的坎']
    wheel=next(p['parts'][0] for p,g in t._rows('房子') if p['kind']=='wheel')
    centre=sh.Point(wheel['x'],wheel['y'])
    course=min((g for p,g in t._rows('线状物') if p['kind']=='brook'),key=centre.distance)
    weirs=np.sort([course.project(g.centroid) for g in dams])
    channel=min((g for p,g in t.plots if p['kind']=='water'),key=centre.distance)
    t.wet=sh.union_all([g for p,g in t._rows('水面')]+[g for p,g in t.plots
        if p['kind']=='water' and g is not channel])
    # The wheel is midway along a bypass with outlets on BOTH sides. Join
    # the measured river stage and descend from the wheel in each direction.
    h0=t.water(*course.coords[0])
    h1=t.water(*course.coords[-1])
    levels=np.array([h0-.018,42.28,46.48,50.35,49.74,47.93,45.19,43.68,42.35,h1-.018])
    assert len(weirs)==len(levels)-1
    t.race=(objects,wheel,course,weirs,levels)
    x,y=t.bounds[:2]
    a,b,c,d=course.bounds
    sl=np.s_[int(b)-y-7:int(d)-y+9,int(a)-x-7:int(c)-x+9]
    j,i=np.mgrid[sl]
    pts=sh.points(i+x,j+y)
    dist=sh.distance(course,pts)
    s=sh.line_locate_point(course,pts)
    idx=np.searchsorted(weirs,s)
    surface=levels[idx]
    # Keep the water below the coping, and use the lower stage immediately
    # under each drop to leave room for both faces of the masonry.
    low=np.minimum(levels[np.searchsorted(weirs,s-1.35)],levels[np.searchsorted(weirs,s+1.35)])
    bed=t._bed[sl]
    height=surface+.43
    target=height+(low-.72-height)*t._fade(dist,1.62,2.75)
    weight=t._fade(dist,2.6,5.4)*t._fade(-s,-10.,-5.)*t._fade(s,104.,110.)
    bed+=(target-bed)*weight
    # Re-establish the measured 51.6 m mill pad beside the steep race.
    # Leave the foundation course below the floor as on other buildings.
    mill=next(g for p,g in t._rows('房子') if p['id']==43)
    bank=t._fade(sh.distance(mill,pts),.18,2.15)*(1-t._fade(dist,1.79,2.45))
    bed+=(51.46-bed)*bank
    t._water[sl]=np.where((dist<1.4)&(weight>.75),surface,t._water[sl])


def _channels(t):
    objects,wheel,course,weirs,levels=t.race
    water=Frame(key='Water')
    stone=Frame(key='Stone')
    rows=np.r_[3.8,weirs,course.length-3.5]
    def section(s):
        a,b=np.array(course.interpolate(s-.24).coords[0]),np.array(course.interpolate(s+.24).coords[0])
        delta=b-a
        tangent=delta/np.linalg.norm(delta)
        return np.array(course.interpolate(s).coords[0]),np.array([-tangent[1],tangent[0]])
    for k,h in enumerate(levels):
        count=int(np.ceil((rows[k+1]-rows[k])/1.08))
        cuts=np.linspace(rows[k],rows[k+1],count+1)
        start,n=section(cuts[0])
        for j,s in enumerate(cuts[1:]):
            end,m=section(s)
            water.q((*start-n*1.36,h),(*end-m*1.36,h),(*end+m*1.36,h),(*start+n*1.36,h),'60b1b0')
            for sign in (-1,1):
                p=start+n*sign*1.48
                q=end+m*sign*1.48
                mid=(p+q)*.5
                length=np.linalg.norm(q-p)
                wall=stone.sub(*mid,0,atan2(*(q-p)[::-1]))
                floor=min(h-.91,t.ground(*mid)-.36,t.ground(*p)-.36,t.ground(*q)-.36)
                cap=h+.34
                if k in (0,len(levels)-1):
                    cap-=.32*(1-min(1,(s-3.)/6.,(course.length-s-3.)/6.))
                if 36<s<53:
                    cap=51.51
                col=shade('847f70',1+.061*sin(3.7*j+2*k))
                wall.b(0,0,(cap+floor)*.5,length+.08,.39,cap-floor,col)
                wall.b(0,0,cap+.055,length+.02,.46,.11,'b0a48d')
            start,n=end,m
    for i,s in enumerate(weirs):
        point,normal=section(s)
        lo,hi=sorted(levels[i:i+2])
        f=stone.sub(*point,0,atan2(normal[1],normal[0]))
        f.b(0,0,(lo+hi)*.5-.36,3.39,.54,hi-lo+.58,'868778')
        sign=1 if levels[i]<levels[i+1] else -1
        f.sub(0,0,key='Water').b(0,.32*sign,(lo+hi)*.5,2.57,.12,hi-lo+.028,'78c7c0')
        for j in range(7):
            f.sub(0,0,key='Paint').ball(-1.13+j*.368,.47*sign,lo+.033,.178,'e4f1d9',.82,.44)


def _wheel(piece):
    x,y=piece['x'],piece['y']
    angle=piece['angle']
    z=53.02
    wheel=Frame(x,y,z,angle,'Sails_Water')
    post=Frame(x,y,z,angle,'Timber')
    width=piece['w']*.5
    radius=piece['d']*.5
    def point(x,theta,r):
        return x,r*cos(theta),r*sin(theta)
    # Two laminar bent-wood rims, oak spokes, iron axle bands and 24 buckets.
    for side in (-1,1):
        at=side*(width-.10)
        for n in range(48):
            a=n*tau/48
            b=(n+1)*tau/48
            wheel.rod(point(at,a,radius-.17),point(at,b,radius-.17),.122,'73492b',n=8)
            wheel.rod(point(at+.093*side,a,radius-.17),point(at+.093*side,b,radius-.17),.035,'5c5250',n=5)
            if n%6==0:
                wheel.rod(point(at,a,.16),point(at,a,radius-.16),.116,'865735',n=6)
                wheel.rod(point(at,a,radius-.18),point(at+side*.168,a,radius-.18),.059,'453f35',n=7)
        post.b(side*.98,0,-1.51,.30,.44,3.54,'674a35')
        post.b(side*.98,0,.09,.39,.56,.21,'4b4a3d')
        for end in (-1,1):
            post.rod((side*.98,0,-.31),(side*.98,end*1.1,-2.99),.092,'896440')
    for n in range(24):
        theta=n*tau/24
        a=[point(-.56,theta,radius),point(.56,theta,radius),
           point(.56,theta-.058,radius-.5),point(-.56,theta-.058,radius-.5)]
        b=[(u,v-.07*sin(theta),w+.07*cos(theta)) for u,v,w in a]
        wheel.q(*a,'9b6c42')
        wheel.q(*b[::-1],'67442b')
        for j in range(4):
            wheel.q(a[j-1],b[j-1],b[j],a[j],'b18151')
    wheel.rod((-1.94,0,0),(1.3,0,0),.138,'48463b',n=12)
    wheel.rod((-.73,0,0),(.73,0,0),.325,'765234',n=16)
    for side in (-1,1):
        wheel.rod((.56*side,0,0),(.69*side,0,0),.355,'544c43',n=16)
    return [x,z,y,cos(angle),sin(angle),-.42]


def _flume(t):
    objects=t.race[0]
    flume=np.array(next(o['边'] for o in objects if o['名字']=='引水的木槽'))
    start,end=flume[[0,3]].mean(axis=0),flume[[1,2]].mean(axis=0)
    length=hypot(*(end-start))
    theta=atan2(*(end-start)[::-1])
    f=Frame(*start,0,theta,'Timber')
    water=f.sub(0,0,key='Water')
    spring=sh.Polygon(next(o['边'] for o in objects if o['名字']=='泉水石槽'))
    tank=Frame(*spring.centroid.coords[0],0,theta,'Stone')
    tank.b(0,0,55.10,2.6,2.4,1.81,'87867b')
    tank.sub(0,0,key='Water').b(0,0,56.135,2.21,2.04,.04,'82c7bf')
    for side in (-1,1):
        tank.b(0,side*1.084,56.14,2.67,.24,.48,'b2a98f')
        tank.b(1.19,side*.725,56.14,.24,.56,.48,'a39f8c')
    tank.b(-1.19,0,56.14,.24,2.36,.48,'a39f8c')
    # A horizontal stream follows the gentle fall of the flume floor.
    water.b(length*.5,0,56.123,length,.68,.052,'7dc3c3')
    for j in range(12):
        u=length*(j+.5)/12
        bottom=55.96-.36*u/length
        f.b(u,0,bottom,length/12+.027,.84,.145,'826049')
        for side in (-1,1):
            f.b(u,side*.38,(56.29+bottom)/2,length/12+.021,.093,56.29-bottom,'986c47')
    for u in np.linspace(1.9,length-3.6,8):
        for side in (-1,1):
            x,y,_=f.at(u,side*.44)
            foot=t.ground(x,y)-.46
            f.b(u,side*.44,(foot+55.86)/2,.17,.17,55.86-foot,'80583c')
            f.rod((u,side*.44,54.78),(u+side*.84,side*.37,55.65),.077,'996d49')
        f.b(u,0,55.58,.22,1.23,.22,'654935')
    water.b(length+.07,0,55.68,.18,.64,.92,'acdcd6')


def build(t):
    _channels(t)
    _flume(t)
    return {'Sails_Water':_wheel(t.race[1])}
