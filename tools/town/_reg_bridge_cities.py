"""Twin city transport. Survey XY retained, positive height above sea level."""
from math import pi, sin, cos, atan2, hypot, ceil
from functools import lru_cache
import json

import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt as edt

from mesh import Frame, shade
from town_traffic import features, run, ribbon, slab, panel, pier, SIGNS, IRON, GLASS, STONE, STEEL, STRAW

MAPLE,CRANE = '枫林城','白鹤城'
RED,BLACK,COPPER,WOOD = 'd8432f','39405a','b37353','6b4636'


@lru_cache(maxsize=2)
def spans(D):
    roads = json.loads((D/'地图/道路高度.json').read_bytes())['道路']
    lines = [(sh.LineString(np.asarray(r['线形'])[:,:2]),r) for r in roads if len(r['线形'])>1]
    result = []
    for p,g in features(D,'桥和隧道'):
        if p.get('on')!='road' or p['kind']!='bridge':
            continue
        line,r = min(lines,key=lambda row:row[0].distance(g.centroid))
        radius = r['宽']*.5+r['人行道宽']
        if D.name==CRANE and 25680<g.centroid.x<25688:
            if g.length<10:
                continue
            # A second short polyline continues under the gate and overlaps
            # the end of the longer span. Build a continuous deck here.
            g = sh.LineString([*g.coords,(25685.2,12024.6),(25684.8,12020.9)])
        result.append((g,radius,r['人行道宽'],r['种类'],False))
    for p,g in features(D,'线状物'):
        if p['kind']=='bridge':
            result.append((g,1.272,0.,'path',True))
    return result


def window(t,g,pad):
    x,y,a,b = g.bounds
    x0,y0,x1,y1 = t.bounds
    sl = np.s_[max(0,int(y)-y0-pad):min(int(b)+pad,y1)-y0+1,
               max(0,int(x)-x0-pad):min(int(a)+pad,x1)-x0+1]
    j,i = np.mgrid[sl]
    return sl,i+x0,j+y0


def moat(D,t):
    # The water atlas has no observations inside either closed ring.
    # Establish independent, flat surfaces below each ring's lowest bridge.
    t.city_rings = []
    for p,g in t.plots:
        if p['kind']!='moat':
            continue
        z = 15.34 if g.area>30000 else 19.23
        t.city_rings.append((g,z))
        sl,x,y = window(t,g,12)
        inside = sh.contains_xy(g,x,y)
        d = edt(~inside)
        mix = t._fade(d,3.8,7.8)
        t._water[sl] += mix*(z-t._water[sl])
        # Preserve the streets crossing the moat while hollowing the bed below.
        bed = t._bed[sl]
        shore = z+np.clip(d*.627-.83,-.83,.23)
        bed += (shore-bed)*t._fade(d,1.38,7.85)
        t.wet = t.wet.union(g)


def grade(D,t):
    before = t._surface==t._bed
    if D.name==CRANE:
        moat(D,t)
    else:
        # A pair of sidings is labelled as a cutting beneath the station.
        # Restore the original land over the explicitly mapped tunnel.
        y,x = np.mgrid[7197:7244,24684:25038]
        k = (y-t.bounds[1],x-t.bounds[0])
        dem = t._expand(t._image('高度图_16位.png'))[k]
        target = np.minimum(dem,19.16)
        mask = t._fade(abs(y-7220),15.,22.)*t._fade(abs(x-24861),167.,177.)
        target = np.minimum(target,np.where(before[k],100.,t._road[k]-.128))
        t._bed[k] += np.maximum(0.,target-t._bed[k])*mask
    for axis,r,w,kind,garden in spans(D):
        sl,x,y = window(t,axis,ceil(r)+6)
        pt = sh.points(x,y)
        d = sh.distance(axis,pt)
        along = sh.line_locate_point(axis,pt)
        u = along/axis.length
        mask = (1.-t._fade(np.minimum(along,axis.length-along),0.,1.382))*t._fade(d,r+.37,r+2.3)
        wet = sh.contains_xy(t.wet,x,y)
        if garden:
            continue
        if D.name==MAPLE:
            # Maintain the survey elevations at the abutments, easing over the arch.
            rise = min(.712,axis.length*.023)
            begin,end = (t.road(*axis.coords[k]) for k in (0,-1))
            h = (1-u)*begin+u*end+4*rise*u*(1-u)
            delta = (h-t._road[sl])*mask
            t._road[sl] += delta
            t._surface[sl] += delta
            t._bed[sl] -= np.maximum(0,t._bed[sl]-t._water[sl]+.774)*mask*wet
    t._surface[before] = t._bed[before]


def maple_leaf(f,y,z):
    # Seven lobes cut from a single leaf-shaped stone.
    for i in range(7):
        a = (i-3)*.757
        r = .128-.015*abs(i-3)
        def p(theta,rad):
            return rad*sin(theta),y,z+rad*cos(theta)
        f.q((0,y,z),p(a-.385,.048),p(a,r),p(a+.385,.048),'a34d37')


def bridges(D,t):
    f = Frame(key='traffic')
    spans_xy = spans(D)
    for idx,(g,w,walk,kind,garden) in enumerate(spans_xy):
        maple = D.name==MAPLE and kind!='hw'
        red = D.name==CRANE and g.centroid.y<12200
        trim = RED if red else '897d70' if maple else IRON
        h = .12 if walk else 0.
        s,x,y,a = run(g,1.518 if red else 1.793)
        levels = t.road(x,y)
        if garden:
            u = s/s[-1]
            levels = (1-u)*levels[0]+u*levels[-1]+.186+3.37*u*(1-u)
        frames = [Frame(*row,'traffic') for row in zip(x,y,levels,a)]
        # Close the ends down to the surveyed banks even where erosion has
        # left the abutment several metres above the present river bed.
        for q in (frames[0],frames[-1]):
            low = min(t.ground(*q.at(0,v)[:2]) for v in (-w,0,w))-q.h-.57
            q.b(0,0,(low-.082)*.5,.574,2*w+.063,-low-.082,'908777')
            q.b(0,0,-.179,.701,2*w+.161,.196,'c3b9aa')
        # Do not fence off the road junction at the southern gate.
        adjacent = [(q,d) for j,(q,d,*_) in enumerate(spans_xy) if j!=idx and q.distance(g)<8.]
        for i,(b,c) in enumerate(zip(frames,frames[1:])):
            colour = '976c52' if red else 'b7ae9d'
            ribbon(f,b,c,-w,w,-.047,-.047,colour,True)
            if garden or red or kind=='track':
                for j in range(5):
                    def corner(v,side):
                        return tuple((1-v)*m+v*n for m,n in zip(b.at(0,side*w,.027),c.at(0,side*w,.027)))
                    u,v = .2*j+.002,.2*(j+1)-.002
                    f.q(corner(u,-1),corner(u,1),corner(v,1),corner(v,-1),
                        shade(colour,.95+.04*((i+j)%3)))
            for side in SIGNS:
                edge = side*w
                height = h+1.032
                def clear(q):
                    return not any(axis.distance(sh.Point(*q.at(0,edge)[:2]))<r+.663 for axis,r in adjacent)
                def underside(q,s0):
                    if not maple:
                        return -.553
                    return -.38-.946*(2*s0/s[-1]-1)**2
                low1,low2 = underside(b,s[i]),underside(c,s[i+1])
                f.q(b.at(0,edge,low1),c.at(0,edge,low2),c.at(0,edge,h-.005),b.at(0,edge,h-.005),
                    '954330' if red else '9a9188')
                if side==1:
                    f.q(b.at(0,-w,low1),b.at(0,w,low1),c.at(0,w,low2),c.at(0,-w,low2),'776c62')
                if not clear(b) or not clear(c):
                    continue
                ribbon(f,b,c,edge,edge,h+.132,h+.231,trim)
                ribbon(f,b,c,edge,edge,h+.548,h+.643,trim)
                f.rod(b.at(0,edge,height),c.at(0,edge,height),.078,trim,n=6)
                for q in ([b,c] if i==len(frames)-2 else [b]):
                    q.b(0,edge,h+.482,.149,.164,1.327,trim,True)
                    if red:
                        q.rod((0,edge,height+.066),(0,edge,height+.185),.147,COPPER,.116,n=8)
                        q.rod((0,edge,height+.185),(0,edge,height+.265),.119,'915340',.037,n=8)
                    if maple:
                        q.b(0,edge,height+.138,.271,.266,.296,'cbc1aa')
                        q.b(0,edge,height+.307,.314,.303,.057,'887f72')
                        for sign in SIGNS:
                            maple_leaf(q,edge+.135*sign,height+.142)
                if red:
                    for v in (.276,.514,.759):
                        pos = tuple((1-v)*m+v*n for m,n in zip(b.at(0,edge,h+.57),c.at(0,edge,h+.57)))
                        f.b(*pos,.056,.066,.884,RED,rot=b.a)
            if i%5==2 and min(s[i],s[-1]-s[i])>3:
                if red:
                    for j in SIGNS:
                        r = w*.753*j
                        low = t.ground(*b.at(0,r)[:2])-b.h-.5
                        b.rod((0,r,low),(0,r,-.34),.221,WOOD,n=8)
                        b.rod((0,r,-1.76),(0,r*1.282,-.362),.127,WOOD,n=6)
                    b.b(0,0,-.578,.43,2*w,.338,WOOD)
                elif not maple or g.length>32:
                    pier(b,w,t.ground(b.x,b.y))
    return len(spans_xy)


def island(t,x,y,r):
    r = min(r,12.)
    f = Frame(x,y,t.z(x,y),0,'traffic')
    for i in range(48):
        def pt(j,v,dz):
            a = j*pi/24
            u,w = v*cos(a),v*sin(a)
            return u,w,t.z(x+u,y+w)-f.h+dz
        f.q(pt(i,r,-.383),pt(i+1,r,-.383),pt(i+1,r,.14),pt(i,r,.14),'98938b')
        f.q(pt(i,r,.14),pt(i+1,r,.14),pt(i+1,r-.332,.14),pt(i,r-.332,.14),'c5c2bb')
        f.tri((0,0,.351),pt(i,r-.332,.138),pt(i+1,r-.332,.138),'90a570')

def freight(f,k,routes):
    line,s,h = min(routes,key=lambda r:r[0].distance(sh.Point(f.x,f.y)))
    def level(x):
        return np.interp(line.project(sh.Point(*f.at(x,0)[:2])),s,h)
    slope = (level(6)-level(-6))/12
    class Car(Frame):
        def at(self,x,y,z=0):
            return super().at(x,y,z+x*slope)
    f = Car(f.x,f.y,level(0),f.a,'rail')
    c = '517490' if k=='fw_b' else 'c57748'
    f.b(0,0,.973,14.32,2.706,.381,IRON,True)
    f.b(0,0,2.341,13.87,2.715,2.421,c,True)
    for side in SIGNS:
        for j in range(-13,14):
            f.b(j*.503,1.371*side,2.31,.091,.073,2.321,shade(c,.86))
        for j in SIGNS:
            f.b(j*5.22,.657*side,.627,3.238,.225,.315,IRON)
            for x in (4.351,6.083):
                f.rod((j*x,.592*side,.405),(j*x,.859*side,.405),.398,'393733',n=9)
            f.b(6.967*side,.955*j,2.358,.072,.084,2.213,STEEL)
        f.b(0,1.316*side,3.557,14.041,.181,.197,shade(c,1.17))


def speed60(f):
    f.rod((0,0,-.312),(0,0,2.24),.061,IRON,n=7)
    for j in SIGNS:
        q = f.sub(0,0,2.237,pi if j<0 else 0)
        q.rod((0,0,0),(0,.05,0),.435,RED,n=18)
        q.rod((0,.05,0),(0,.066,0),.369,STRAW,n=18)
        for x,skip in ((-.122,1),(.122,3)):
            for i,(u,v) in enumerate(((0,.17),(.084,.085),(-.084,.085),(0,0),(-.084,-.085),(.084,-.085),(0,-.17))):
                if i!=skip:
                    panel(q,x+u,.074,v,.047 if u else .194,.175 if u else .043,IRON)


def entrance(f,k,s):
    if k=='stairs':
        f = f.sub(0,0,0,pi/2)
    w,d = (2.73,3.883) if k=='subway' else (1.21*s,2.36*s)
    for j in SIGNS:
        f.b(j*w,0,.493,.168,2*d,1.299,'857c72',True)
        f.b(j*w,0,1.185,.194,2*d+.17,.108,WOOD)
        for i in SIGNS:
            f.b(j*w,i*(d-.157),1.393,.195,.205,3.372,WOOD)
        f.b(0,d*j,2.971,2*w+.289,.214,.236,WOOD)
        f.q((0,-d-.242,3.651),(0,d+.242,3.651),(j*(w+.216),d+.242,3.035),(j*(w+.216),-d-.242,3.035),'607295')
        f.b(j*(w+.214),0,3.022,.125,d*2+.536,.143,STRAW)
    f.b(0,d,1.41,w*2,.17,2.966,'46413f',True)
    f.b(0,0,.012,w*2,2*d,.091,'514d4c')
    for i in range(12):
        slab(f,0,-d+(i+.5)*d/6,.068,2*w-.335,d*.133,shade('b8ab9a',1.-i*.067))
    f.b(0,0,3.682,.203,2*d+.639,.143,STRAW)


def bus_decks(D,t):
    for p,g in features(D,'地块'):
        if p['kind']!='platform':
            continue
        x,y = g.centroid.coords[0]
        a,b,c,d = g.bounds
        f = Frame(x,y,t.z(x,y),0,'traffic')
        for j in range(13):
            u = (d-b)/13
            yy = (j-6)*u
            h = t.z(x,y+yy)-f.h
            f.b(0,yy,h-.063,c-a,u-.009,.432,'d3c8b8',True)
            for i in SIGNS:
                slab(f,i*(c-a-.361)/2,yy,h+.161,.276,u-.042,'d6ac52')
