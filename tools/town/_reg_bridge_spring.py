"""Sakura and Lampriver. Bridge decks use the same sampled grade as paving."""
from functools import lru_cache
from math import pi, ceil, atan2, sin, cos
import numpy as np
import shapely as sh
from shapely.ops import substring
from mesh import Frame, shade
from town_traffic import features, run, slab, ribbon, panel, IRON, GLASS, STONE, STRAW, SIGNS
import _reg_bridge_cities as city

SAKURA,PORT='樱花小镇','灯河港'


@lru_cache(maxsize=2)
def spans(D):
    out=[]
    for axis,w,walk,kind,_ in city.spans(D):
        if any(axis.difference(g.buffer(.17)).is_empty for g,*_ in out):
            continue
        out.append((axis,w,walk,kind))
    if D.name==PORT:
        # In railway height records only. A raised ring road clears the tracks.
        line=next(g for p,g in features(D,'道路') if p.get('name')=='眠风环路' and
                  g.distance(sh.Point(24467.7,13485.1))<2)
        t=line.project(sh.Point(24467.7,13485.1))
        out.append((substring(line,t-12.8,t+12.8),9.,3.,'overpass'))
    return out


def station_profile(D,x,y,h,layer):
    # Level the stopping length, easing back into the long-distance profile.
    if D.name==SAKURA:
        u=np.clip((np.abs(x-21448)-65)/59,0,1)
        target=45.69
    else:
        u=np.clip((np.abs(y-13360)-55)/41,0,1)
        target=12.97
        layer[(y>=13582.9)&(y<=13597)]=1
    h[:]=target+(h-target)*(u*u*(3-2*u))


def grade(D,t,decks,datum):
    ground=t._surface==t._bed
    for g in decks:
        sl,x,y=city.window(t,g,6)
        d=sh.distance(g,sh.points(x,y))
        cap=datum-.145
        if D.name==PORT:
            cap=np.where((x<24466)&(abs(y-13360)<4),12.32,cap)
        bed=t._bed[sl]
        bed-=np.maximum(0,bed-cap)*t._fade(d,1.16,4.17)
    for g,w,walk,kind in spans(D):
        sl,x,y=city.window(t,g,ceil(w)+7)
        pts=sh.points(x,y)
        d=sh.distance(g,pts)
        l=sh.line_locate_point(g,pts)
        u=l/g.length
        mask=t._fade(d,w+.25,w+2.8)*(1-t._fade(np.minimum(l,g.length-l),0.,1.52))
        if kind=='overpass':
            rise=.417
        else:
            rise=min(.592,g.length*(.035 if D.name==SAKURA else .018))
            wet=sh.contains_xy(t.wet,x,y)
            bed=t._bed[sl]
            bed-=np.maximum(0,bed-t._water[sl]+.683)*wet*mask
        if kind=='overpass':
            h=t._road[sl]+(21.6-t.road(*g.centroid.coords[0]))*4*u*(1-u)
        else:
            a,b=(t.road(*g.coords[j]) for j in (0,-1))
            h=a*(1-u)+b*u+rise*4*u*(1-u)
        dh=(h-t._road[sl])*mask
        t._road[sl]+=dh
        t._surface[sl]+=dh
    t._surface[ground]=t._bed[ground]


def station_steps(f,g,h):
    # The ticket hall is lower than the level boarding edge. Leave the
    # track-facing half of the platform as a continuous accessible route.
    x,y=24463.,13360.
    for i in range(7):
        a,b=x+i*.301,x+(i+1)*.301
        top=12.5+(h-12.5)*(i+1)/7
        f.b((a+b)/2,y,top-.832,b-a,5.2,1.664,'b9ae9e',True)
        f.b(a+.026,y,top+.003,.052,5.2,.009,'f2d6a0')
    for j in SIGNS:
        f.rod((x,y+j*2.494,13.495),(x+2.193,y+j*2.494,h+.89),.044,IRON,n=6)
        for i in (0,3,6):
            q=x+i*.301+.13
            top=12.5+(h-12.5)*(i+1)/7
            f.rod((q,y+j*2.494,top-.05),(q,y+j*2.494,top+.89),.035,IRON,n=6)
    return g.difference(sh.box(24459.,y-2.6,x+7*.301,y+2.6))


def copper(f,length,w,z,rise):
    def pt(x,k):
        a=k*pi/12
        return x,-w*cos(a),z+rise*sin(a)
    for i in range(12):
        f.q(pt(-length/2,i),pt(length/2,i),pt(length/2,i+1),pt(-length/2,i+1),'a3c9bd')
        for x in np.linspace(-length/2,length/2,ceil(length/1.32)+1):
            f.rod(pt(x,i),pt(x,i+1),.021,'719e92',n=4)
    for side in SIGNS:
        f.b(0,w*side,z,length,.101,.101,'779e95')


def bridges(D,t):
    f=Frame(key='traffic')
    timber=D.name==SAKURA
    for axis,w,walk,kind in spans(D):
        canal=D.name==PORT and axis.length>20 and kind!='overpass'
        s,x,y,a=run(axis,1.378 if timber else 1.638)
        frames=[Frame(*row,'traffic') for row in zip(x,y,t.road(x,y),a)]
        delta=.12 if walk else 0.
        arch=3.50 if canal else .912 if timber else .455
        depth=.382 if timber else .793 if kind=='overpass' else .519
        lower=-depth-arch*(2*s/s[-1]-1)**2
        if kind=='overpass':
            lower[:]=-depth
        landing=D.name==PORT and kind=='path' and axis.length<10
        if landing:
            # One path terminates at a punt. Leave its hull clear, with an
            # open end, a steel tide ladder and a timber landing just above sea.
            q=frames[0]
            for j in SIGNS:
                q.rod((2.172,j*1.142,-q.h-.877),(2.172,j*1.142,-.359),.161,'674731',n=8)
                q.rod((1.552+j*.394,-w-.23,.88),(1.552+j*.394,-w-.23,-q.h+.322),.047,'596467',n=6)
                q.rod((1.552+j*.394,-w-.23,.88),(1.552+j*.394,-w+.254,.88),.044,'596467',n=6)
                q.rod((1.552+j*.394,-w+.254,.88),(1.552+j*.394,-w+.254,-.107),.044,'596467',n=6)
            for h in np.arange(.508,q.h,.316):
                q.rod((1.172,-w-.23,h-q.h),(1.932,-w-.23,h-q.h),.037,'768180',n=6)
            q.b(1.884,-.414,.372-q.h,1.522,3.419,.199,'885d42',True)
            for i in range(6):
                q.b(1.245+.254*i,-.414,.501-q.h,.243,3.455,.078,'b48767')
        for q in ([frames[-1]] if landing else [frames[0],frames[-1]]):
            low=min(t.ground(*q.at(0,j*w)[:2])-q.h-.41 for j in (-1,0,1))
            low=min(low,-7.28 if canal else -depth-arch-.243)
            q.b(0,0,(low-.11)*.5,.813,2*w+.17,-low-.11,'867870',True)
            q.b(0,0,-.166,.961,2*w+.238,.182,'c9bca9')
        for i,(b,c) in enumerate(zip(frames,frames[1:])):
            lo,hi=lower[i:i+2]
            ribbon(f,b,c,-w,w,-.052,-.052,'a19685',True)
            f.q(b.at(0,-w,lo),b.at(0,w,lo),c.at(0,w,hi),c.at(0,-w,hi),'705c4b' if timber else '726d6d')
            if timber:
                # Transverse boards, with a separate raised walkway on 花见大道.
                parts=[(-w+walk,w-walk,.036)]
                if walk:
                    for j in SIGNS:
                        parts.append(((w-walk)*j,w*j,.156))
                for j in range(5):
                    def pt(k,v,z):
                        return tuple(a+(d-a)*k for a,d in zip(b.at(0,v,z),c.at(0,v,z)))
                    u,v=.2*j+.003,.2*j+.197
                    for left,right,z in parts:
                        f.q(pt(u,left,z),pt(u,right,z),pt(v,right,z),pt(v,left,z),
                            ('b38059','b6845e','ad7a52','b78863')[(i*3+j)%4])
            for j in SIGNS:
                edge=w*j
                f.q(b.at(0,edge,lo),c.at(0,edge,hi),c.at(0,edge,delta),b.at(0,edge,delta),
                    '85583b' if timber else 'a89c8e')
                for q,h in ((b,lo),(c,hi)):
                    if q==c and i!=len(frames)-2:
                        continue
                    if timber:
                        q.b(0,edge,delta+.451,.145,.151,1.373,'382e2f',True)
                        q.b(0,edge,delta+1.121,.184,.189,.074,'c09157')
                    else:
                        q.b(0,edge,delta+.456,.259,.267,1.264,'b6aca0',True)
                        q.b(0,edge,delta+1.11,.327,.336,.112,'d0c5b6')
                if landing and i<2 and j==-1:
                    continue
                if timber:
                    for z,r in ((.334,.042),(.72,.044),(1.021,.074)):
                        f.rod(b.at(0,edge,z+delta),c.at(0,edge,z+delta),r,'302b2e',n=6)
                    f.rod(b.at(0,edge,lo+.065),c.at(0,edge,hi+.065),.113,'6d4736',n=6)
                else:
                    for z in (.501,.971):
                        mid=tuple((a+d)/2 for a,d in zip(b.at(0,edge,z+delta-.185),c.at(0,edge,z+delta-.185)))
                        for q in (b,c):
                            f.rod(q.at(0,edge,z+delta),mid,.038,IRON,n=5)
                    if canal:
                        for v in (0,.5):
                            def block(t0,z):
                                return tuple(a+(d-a)*t0 for a,d in zip(b.at(0,edge+.028*j,lo+z),c.at(0,edge+.028*j,hi+z)))
                            f.q(block(v+.006,0),block(v+.495,0),block(v+.495,.35),block(v+.006,.35),
                                'cec2b2' if i%2 else 'c3b8ad')
        if kind=='overpass':
            for q in (frames[2],frames[-3]):
                city.pier(q,w,t.ground(q.x,q.y))
    return len(spans(D))


def tram(D,t):
    """Embedded tramway. Both one-way routes follow the surveyed roundabout."""
    f=Frame(key='rail')
    metres=0.
    for p,g in features(D,'线状物'):
        if p['kind'] not in ('tram','tram1'):
            continue
        both=p['kind']=='tram'
        depot=p.get('name')=='灯河港电车库'
        s,x,y,a=run(g,.82 if depot or not both else 1.06)
        metres+=g.length*(2 if both else 1)
        for way in ((-2.112,2.112) if both else (0.,)):
            for j in SIGNS:
                cx=x-(way+j*.718)*np.sin(a)
                cy=y+(way+j*.718)*np.cos(a)
                # Inlaid steel runs level with road pavers, warehouse spurs
                # at the vehicle shed share its slab, including the sill.
                level=t.z(cx,cy)
                if depot:
                    weight=np.clip((cy-13396)/5.,0.,1.)
                    level+=(13.0-level)*weight
                else:
                    level=np.maximum(level,t.road(cx,cy))
                for offsets,col,z in (((-.096,.096),'655f57',.023), ((-.044,.044),'b4b8b5',.035)):
                    left,right=(np.stack([cx-v*np.sin(a),cy+v*np.cos(a),level+z],axis=-1) for v in offsets)
                    for b,c,d,e in zip(left,left[1:],right[1:],right):
                        f.q(tuple(b),tuple(c),tuple(d),tuple(e),col)
    return round(metres,2)


def tramcar(f):
    f=Frame(f.x,f.y,13.04,f.a,'rail')
    paint='346e66' if f.x>24450 else 'a64439'
    ivory='f2ddad'
    f.b(0,0,.597,13.61,2.173,.428,IRON,True)
    f.b(0,0,1.246,13.88,2.452,1.079,paint,True)
    f.b(0,0,2.373,13.804,2.401,1.251,GLASS,True)
    f.b(0,0,3.029,13.928,2.509,.215,ivory)
    f.b(0,0,3.25,13.692,2.273,.261,'667975')
    for j in SIGNS:
        f.b(0,1.215*j,1.796,13.861,.103,.176,ivory)
        f.b(0,1.224*j,1.435,13.725,.041,.071,'dbb978')
        for i in range(-5,6):
            f.b(i*1.333,1.212*j,2.34,.114,.087,1.268,ivory)
        f.b(6.915*j,0,2.369,.078,.104,1.208,ivory)
        f.b(6.954*j,0,.825,.217,2.224,.198,IRON)
        for k in SIGNS:
            f.rod((6.896*j,k*.764,1.307),(7.025*j,k*.764,1.307),.131,'ffdc9c',n=10)
            q=k*4.663
            f.b(q,1.227*j,1.741,1.276,.084,2.399,ivory)
            for side in SIGNS:
                panel(f,q+side*.303,1.277*j,2.285,.506,.964,GLASS)
                f.rod((q+side*.77,.589*j,.355),(q+side*.77,.836*j,.355),.348,'303436',n=9)
            f.b(q,1.264*j,.685,1.321,.156,.139,IRON)
        for k in SIGNS:
            f.rod((0,j*.516,3.386),(1.294*k,j*.516,3.632),.038,IRON,n=5)
            f.rod((1.294*k,j*.516,3.632),(0,j*.516,3.902),.035,IRON,n=5)
    f.b(0,0,3.926,.142,1.817,.059,'876740')


def goods(f,k,routes):
    line,s,h=min(routes,key=lambda r:r[0].distance(sh.Point(f.x,f.y)))
    def level(x):
        return np.interp(line.project(sh.Point(*f.at(x,0)[:2])),s,h)
    slope=(level(6)-level(-6))/12
    class Flatbed(Frame):
        def at(self,x,y,z=0):
            return super().at(x,y,z+x*slope)
    q=Flatbed(f.x,f.y,level(0),f.a,'rail')
    q.b(0,0,.942,14.322,2.746,.417,'544a45',True)
    c='a95b4d' if k=='fw_c' else '687466'
    if k=='fw_c':
        q.b(0,0,2.262,13.977,2.584,2.254,c,True)
        q.b(0,0,3.429,14.107,2.682,.136,'e2d6c0')
    else:
        q.b(0,0,1.771,13.904,2.56,1.361,c,True)
        q.b(0,0,2.495,13.519,2.439,.087,'57493c')
    for j in SIGNS:
        for i in range(-8,9):
            q.b(i*.851,1.307*j,2.262 if k=='fw_c' else 1.832,.104,.084,
                2.216 if k=='fw_c' else 1.492,shade(c,.823))
        for side in SIGNS:
            q.b(side*5.22,j*.649,.634,3.21,.204,.354,IRON)
            for x in (4.334,6.119):
                q.rod((side*x,.591*j,.408),(side*x,.847*j,.408),.394,'323432',n=8)
        q.b(j*6.976,0,1.841,.105,2.644,1.496,shade(c,.864))
