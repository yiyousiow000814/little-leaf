"""Oasis transit exteriors. Mesh coordinates are east, south and altitude (m)."""
from math import atan2, ceil, cos, pi, sin
from pathlib import Path
from collections import Counter
import random
import json

import numpy as np
import shapely as sh
from scipy.interpolate import PchipInterpolator

from mesh import Frame, shade
import town_traffic as town
from town_traffic import features, slab, panel, ribbon, IRON, GOLD, GLASS

IDS = {*range(109,116),*range(13504,13509),13511,16610,17308}
KINDS = set(town.CARS)|set('''lamp cport_w cport_v clothcan bus bs_des psign evpost sp_50
        sp_25 sp_35 paypost bufstop lorry gtruck firetruck lift mapboard boom coach_r
        coach_g ambulance ticketm gates booth'''.split())
EARTH,FOOT,SAND,WOOD,TEAL = 'c79c6a','98704e','e5c89b','5a4030','356e79'
LIME,BRASS,RED = 'edddbe','b58b4d','ad6244'
SIGNS = (-1,1)


def deck_z(x):
    return 85.9+max(14228-x,0)*.0162-max(x-14228,0)*.0016


def arch(f,y,width,spring,rise,colour,thickness,depth=.16,n=14):
    """Tapered masonry voussoirs and a recessed soffit."""
    def point(a,r,t):
        return ((width/2+r)*cos(a),y+t,spring+(rise+r)*sin(a))
    for i in range(n):
        a,b = pi*i/n,pi*(i+1)/n
        c = shade(colour,1.+.04*cos(i*5))
        for t in (0,depth):
            f.q(point(a,0,t),point(a,thickness,t),point(b,thickness,t),point(b,0,t),c)
        for r in (0,thickness):
            f.q(point(a,r,0),point(a,r,depth),point(b,r,depth),point(b,r,0),c)
    for j in SIGNS:
        f.b(j*(width+thickness)/2,y+depth/2,spring/2,thickness,depth,spring,colour)


def portal(axis,reverse):
    start = axis[-1 if reverse else 0]
    towards = axis[-2 if reverse else 1]-start
    f = Frame(*start,atan2(-towards[0],towards[1]),'rail')
    arch(f,-.26,8.,3.26,2.95,'ac865f',.59,2.84,21)
    for j in SIGNS:
        f.b(4.377*j,1.1,1.238,.596,3.01,4.166,FOOT,True)
        f.b(4.377*j,1.1,3.21,.79,3.067,.178,SAND)
        wing = f.sub(4.69*j,0,0,-j*.48)
        wing.b(j*1.525,0,.72,3.1,.672,3.68,EARTH)
        wing.b(j*1.525,0,2.594,3.11,.772,.18,SAND)
    # Daylight falls off inside the cut, behind the real stone rim.
    panel(f,0,2.49,1.51,8.1,3.51,'342a25')
    for i in range(24):
        def pt(t):
            return 4.06*cos(pi*t/24),2.49,3.26+3.01*sin(pi*t/24)
        f.tri((0,2.49,3.26),pt(i),pt(i+1),'302927')


def rail_profiles(D):
    # Keep control point heights exact. Use a shape-preserving cubic fit for
    # curvature, tapering the southern approach into the shared station tracks.
    rows = json.loads((D/'地图'/'铁路高度.json').read_bytes())['铁路分段']
    sidings = [g for p,g in features(D,'铁路') if not p.get('name')]
    for row in rows:
        xyz = np.array(row['线形'],dtype=float)
        if row['线']=='南环线':
            if xyz[0,0]>=14017:
                continue
            if xyz[-1,0]>14017:
                xyz[-1] = (14017.1,8200.,88.6)
        if row['线']=='绿洲货场' and xyz[-1,0]<13532:
            # The turnout shares the viaduct and embankment with the main.
            continue
        d = np.r_[0,np.cumsum(np.hypot(*np.diff(xyz[:,:2],axis=0).T))]
        spline = PchipInterpolator(d,xyz,axis=0)
        samples = np.linspace(0,d[-1],ceil(d[-1]/1.77)+1)
        axis = spline(samples)
        # The terrain's track bench follows linear longitudinal grades. Limit
        # the vertical rounding through grade breaks to eight centimetres.
        datum = np.interp(samples,d,xyz[:,2])
        axis[:,2] = datum+.08*np.tanh((axis[:,2]-datum)/.08)
        if row['线']=='绿洲货场' and xyz[-1,0]>=13630:
            # Follow the drawn lengths of straight storage tracks under the
            # wheelsets. Blend in at the last turnout, retaining vertical grade.
            end = sh.Point(xyz[-1,:2])
            siding = min(sidings,key=lambda g:g.distance(end))
            at = sh.line_locate_point(siding,sh.points(axis[:,:2]))
            xy = sh.get_coordinates(sh.line_interpolate_point(siding,at))
            mix = np.clip(samples/14,0,1) if xyz[0,0]<13630 else np.ones_like(samples)
            axis[:,:2] += (xy-axis[:,:2]) * mix[:,None]
        yield row,axis


def tracks(D,topo,rng):
    stats = Counter()
    deck = Frame(key='rail')
    for r,axis in rail_profiles(D):
        high = r['图层']==1
        tunnel = r['图层']==-1
        double = r['股道']=='双线'
        stats[r['类型']] += 1
        if tunnel:
            portal(axis,False)
            portal(axis,True)
        a = np.unwrap(np.arctan2(np.gradient(axis[:,1]),np.gradient(axis[:,0])))
        frames = [Frame(*pt,t,'rail') for pt,t in zip(axis,a)]
        def gauge(f):
            # The platform passage between the north and centre slabs is 5 m.
            fit = np.clip(min((f.x-14108)/55,(14345-f.x)/52),0.,1.) if double else 0.
            b = 1.87-.55*fit if double else 0.
            return b,b+1.78-.57*fit
        for i,(u,v) in enumerate(zip(frames,frames[1:])):
            if min(u.x,v.x)>topo.bounds[2]+3 or max(u.x,v.x)<topo.bounds[0]-3:
                continue
            if tunnel and i>3 and i<len(frames)-5:
                continue
            bu,wu = gauge(u)
            bv,wv = gauge(v)
            def strip(y,z,t,h,c,solid=False):
                deck.q(u.at(0,y[0],z),v.at(0,y[1],z),v.at(0,t[1],h),u.at(0,t[0],h),c,solid)
            strip((-wu,-wv),-.214,(wu,wv),-.214,rng.choice(('a58e71','a18b6f','a18a70')),True)
            if high:
                strip((-wu,-wv),-.864,(wu,wv),-.864,'826c56')
                if i%6==2:
                    town.pier(u,wu,topo.ground(u.x,u.y))
            for side in SIGNS:
                edge = (side*wu,side*wv)
                if high:
                    strip(edge,-.87,edge,-.142,'b9a183')
                    strip(edge,-.233,edge,-.126,FOOT)
                elif not tunnel:
                    def toe(f,w):
                        x,y,z = f.at(0,side*(w+.48),-.38)
                        return x,y,min(z,topo.ground(x,y)-.11)
                    deck.q(u.at(0,edge[0],-.214),v.at(0,edge[1],-.214),toe(v,wv),toe(u,wu),'8e7257')
            for track in (SIGNS if double else (0,)):
                for side in SIGNS:
                    y = bu*track+.715*side
                    t = bv*track+.715*side
                    strip((y-.06,t-.06),0,(y+.06,t+.06),0,'b7b9ac')
                    strip((y,t),-.171,(y,t),0,'504840')
        dist = np.r_[0,np.cumsum(np.hypot(*np.diff(axis[:,:2],axis=0).T))]
        marks = np.arange(.264,dist[-1],.698)
        for x,y,z,theta in zip(*(np.interp(marks,dist,t) for t in (*axis.T,a))):
            if not topo.bounds[0]-1<x<topo.bounds[2]+1 or tunnel:
                continue
            f = Frame(x,y,z,theta,'rail')
            b,w = gauge(f)
            for j in (SIGNS if double else (0,)):
                c = rng.choice(('715039','79604a','84593b'))
                slab(f,0,b*j,-.131,.245,min(2*(w-b)-.19,2.56),c)
                panel(f,0,b*j+min(w-b-.095,1.28),-.177,.246,.085,WOOD)
    return dict(stats)


def road_bridges(D,topo):
    count = town.bridges(D,topo)
    # This grade separation is only listed in the level profiles, not the
    # water crossing layer. A single clear span crosses the cutting.
    for r in json.loads((D/'地图'/'铁路高度.json').read_bytes())['铁路和道路交叉']:
        if '公路桥' not in r['方式']:
            continue
        x,y = r['x'],r['y']
        p = sh.Point(x,y)
        props,line = min(((q,g) for q,g in features(D,'道路') if q.get('name')==r['公路']),
                         key=lambda pair:pair[1].distance(p))
        w = props['width']/2
        mid = line.project(p)
        path = []
        for t in np.linspace(mid-11,mid+11,12):
            u,v = line.interpolate(t).coords[0]
            a,b = line.interpolate(t+.7).coords[0]
            path.append(Frame(u,v,topo.road(u,v),atan2(b-v,a-u),'traffic'))
        f = Frame(key='traffic')
        for u,v in zip(path,path[1:]):
            ribbon(f,u,v,-w,w,-.086,-.086,SAND,True)
            ribbon(f,u,v,-w,w,-.77,-.77,FOOT)
            for side in SIGNS:
                d = side*w
                ribbon(f,u,v,d,d,-.81,.126,EARTH)
                u.b(0,d,.518,.17,.19,1.12,FOOT)
                for h in (.49,1.04):
                    f.rod(u.at(0,d,h),v.at(0,d,h),.073,IRON,n=5)
        for f in (path[0],path[-1]):
            town.pier(f,w,topo.ground(f.x,f.y))
        count += 1
    return count


def plinth(f,w,d,h,tone,foot=.26):
    # Chamfered, gently battered adobe around a darker plinth.
    def ring(z,inset):
        x,y,r = w/2-inset,d/2-inset,.29
        return [(a,b,z) for a,b in ((-x+r,-y),(x-r,-y),(x,-y+r),(x,y-r),
                                     (x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r))]
    low = ring(-foot,0)
    for z,inset,c in ((.56,0,FOOT),(.67,.038,'b88d5f'),(h-.27,.146,tone),
                      (h-.213,.05,SAND),(h,.056,shade(tone,1.06))):
        high = ring(z,inset)
        for j in range(8):
            f.q(low[j-1],low[j],high[j],high[j-1],c)
        low = high
    for j in range(1,7):
        f.tri(low[0],low[j],low[j+1],tone)
    town.hitbox(f,0,0,(h-foot)/2,w-.05,d-.05,h+foot)


def opening(f,w,h,paint,door=False):
    # Recessed shutters, deep wooden reveals and a raised adobe lintel.
    f.b(0,0,h/2,w+.248,.249,h+.121,FOOT)
    f.b(0,.146,h/2,w,.071,h,WOOD)
    for i in range(5):
        f.b((i-2)*w/5,.184,h*.513,w*.183,.037,h*.93,shade(paint,.85+.04*(i%3)))
    for side in SIGNS:
        f.b((w/2+.064)*side,.182,h/2,.119,.26,h+.052,EARTH)
    f.b(0,.137,h+.111,w+.443,.42,.167,SAND)
    if door:
        for j in (.42,h-.402):
            f.b(0,.234,j,w-.019,.063,.094,WOOD)
        f.b(0,.23,h/2,.061,.075,h,WOOD)
        for i in SIGNS:
            f.rod((.12*i,.223,1.084),(.12*i,.298,1.084),.064,BRASS,n=8)
    else:
        f.b(0,.134,-.047,w+.422,.438,.125,FOOT)
        for j in (-.23,0,.23):
            f.b(j*w,.238,h*.5,.045,.055,h,WOOD)
        for j in (.27,.62):
            f.b(0,.257,h*j,w,.058,.055,WOOD)


def dome(f,r,color):
    f.rod((0,0,-.22),(0,0,.19),r+.16,FOOT,n=26)
    f.rod((0,0,.17),(0,0,.31),r+.207,SAND,n=26)
    for j in range(7):
        a,b = pi*j/14,pi*(j+1)/14
        f.rod((0,0,.308+.74*r*sin(a)),(0,0,.308+.74*r*sin(b)),r*cos(a),
              shade(color,.99+.026*sin(2*j)),max(.056,r*cos(b)),n=26)


def main_station(f,parts,topo):
    for i,p in enumerate(parts[:2]):
        x = p['x']-f.x
        wing = f.sub(x,0,0)
        plinth(wing,16.,12.,6.2,'c79c6a' if i==0 else 'cfa478',2.37)
        for side in SIGNS:
            wall = wing.sub(0,6*side,0,0 if side>0 else pi)
            for j in (-5.56,-3.24,0,3.24,5.56):
                if j==0:
                    opening(wall,2.61,2.929,TEAL if i==0 else WOOD,True)
                    arch(wall,.246,2.91,2.188,1.205,SAND,.316,.36)
                    if i==0 and side==-1:
                        for depth in (.331,.993,1.65):
                            wall.b(0,depth,-.09,3.52,.663,.156,FOOT)
                else:
                    opening(wall.sub(j,0,1.02),1.063,1.464,WOOD)
                opening(wall.sub(j,-.065,4.03),.874,1.107,TEAL if j==-3.24 else WOOD)
            for j in range(13):
                wall.b((j-6)*1.224,0,5.688,.149,.716,.158,WOOD)
        end = wing.sub(8*(2*i-1),0,0,(1-2*i)*pi/2)
        for j in range(-2,3):
            opening(end.sub(j*1.987,0,1.07),1.023,1.476,WOOD)
            opening(end.sub(j*1.987,-.058,4.051),.883,1.079,WOOD)
        # Suppress coplanar seams under the parapet.
        wing.b(0,0,6.211,14.78,10.92,.048,'c79e71')
        dome(wing.sub(0,0,6.221),parts[i+3]['w']*.481,'537d7b' if i==0 else 'b67550')
    annex = f.sub(17,3,0)
    plinth(annex,19.76,7,3.979,'c29969',1.26)
    for side in SIGNS:
        facade = annex.sub(0,3.5*side,0,pi if side<0 else 0)
        for j in (-2,-1,0,1,2):
            q = facade.sub(j*3.464,0,0)
            fcolor = '765342' if j else TEAL
            opening(q.sub(0,0,0 if j==0 else .718),2.228,2.714 if j==0 else 1.83,fcolor,j==0)
            arch(q,.172,2.883,2.104,1.311,'dbb788',.252,.438)
    # Last half metre between the rear arcade and the passenger platform.
    for x in np.arange(14203,14253,1.):
        y = 8191.55 if 14218<x<14238 else 8191.
        f.q((x-f.x,y-f.y,0),(x-f.x+1,y-f.y,0),(x-f.x+1,6.72,deck_z(x+1)-f.h),
            (x-f.x,6.72,deck_z(x)-f.h),SAND,True)


def warehouse(f,w,d):
    plinth(f,w,d,3.21,'c09666',2.13)
    for side in SIGNS:
        wall = f.sub(0,side*d/2,0,0 if side>0 else pi)
        for j in range(-4,5):
            q = wall.sub(j*5.332,0,0)
            if j%2:
                opening(q,3.253,2.67,WOOD,True)
                q.b(0,.55,2.913,3.967,1.23,.143,WOOD)
            else:
                for x in (-1.28,-.64,0,.64,1.28):
                    q.b(x,0,2.311,.32,.131,.437,WOOD)
            q.b(2.173,.118,1.51,.469,.525,3.34,FOOT)
        f.q((-w/2,0,7.779),(w/2,0,7.779),(w/2,side*d/2,3.201),(-w/2,side*d/2,3.201),'b4855f')
        f.tri((side*w/2,-d/2,3.173),(side*w/2,d/2,3.173),(side*w/2,0,7.777),EARTH)
        for x in np.linspace(-w/2,w/2,27):
            f.rod((x,0,7.812),(x,side*d/2,3.233),.077,'825941',n=5)
    f.b(0,0,7.77,w,.288,.18,WOOD)


def parking(f,w,d):
    # Open-sided deck with an uninterrupted entrance on the surveyed south face.
    f.b(0,0,-1.836,w,d,3.667,FOOT,True)
    f.b(0,0,3.412,w,d,.437,EARTH,True)
    for side in SIGNS:
        for y in np.linspace(-d/2+.41,d/2-.41,10):
            f.b((w/2-.376)*side,y,1.62,.734,.752,3.293,EARTH,True)
        f.b((w/2-.326)*side,0,.439,.576,d,.878,FOOT)
        f.b((w/2-.235)*side,0,3.669,.438,d,.209,SAND)
        for x in (-10.,-5.,5.,10.):
            f.b(x,(d/2-.401)*side,1.642,.708,.695,3.301,EARTH,True)
        arch(f.sub(0,side*(d/2-.301),0),-.247,8.92,2.106,.989,SAND,.315,.563)
        for x in (-9.24,9.24):
            for j in range(-5,6):
                slab(f,x,j*3.55,.016,5.2,.104,LIME)
    for y in np.arange(-19.,20.,4.92):
        f.b(0,y,3.098,w-.37,.314,.204,WOOD)


def awning(f,k,w,d,topo,rng):
    platform = k in range(110,116)
    count = 3 if platform else max(2,ceil(w/5))
    roof = 3.63 if k!=13511 else 4.49
    if k==13511:
        f.b(0,0,-.087,w,d,.17,FOOT)
        for j in range(-36,37):
            f.b(j*.17,0,.009,.12,.36,.036,WOOD)
        for side in SIGNS:
            f.b(0,side*1.22,.013,w,2.03,.033,SAND)
        w+=1.
        d+=1.
    def floor(x,y):
        u,v,_ = f.at(x,y)
        return (deck_z(u) if platform else topo.z(u,v))-f.h
    border=.44 if k!=13511 else 1.15
    for x in np.linspace(-w/2+border,w/2-border,count):
        for j in SIGNS:
            y = j*(d/2-.288) if k!=13511 else j*2.1
            h = floor(x,y)
            if k==13511:f.b(x,y,(h+roof)/2,.5,.5,roof-h,EARTH,True)
            else:f.b(x,y,(h+roof)/2,.163,.172,roof-h+.111,WOOD,True)
            f.b(x,y,h+.231,.286,.288,.509,FOOT)
            f.rod((x,y,roof-.864),(x,y-j*.832,roof-.109),.074,'7a5232',n=5)
        f.b(x,0,roof-.121,.217,d,.212,WOOD)
    for s in SIGNS:
        f.b(0,(d/2-.117)*s,roof,w,.18,.217,WOOD)
    n = ceil(w/.358)
    for i in range(n):
        slab(f,(i+.5)*w/n-w/2,0,roof+.094,w/n-.019,d,rng.choice(('c8a671','ae8552','c29a62','b99158')))
    for j in range(ceil(w/2)):
        x = (j+.5)*w/ceil(w/2)-w/2
        f.b(x,0,roof+.113,.062,d,.117,WOOD)
    if 13504<=k<=13508:
        for x in (-10,-3,3,10):
            z = floor(x,.86)
            f.b(x,.86,z+.502,3.447,.483,.139,'8e613e')
            for side in SIGNS:
                f.b(x+1.423*side,.86,z+.227,.114,.387,.536,WOOD)


def platforms(D,topo,rng):
    decks = sorted((g for p,g in features(D,'地块') if p['kind']=='platform'),key=lambda g:g.bounds[1])
    f = Frame(key='station')
    for g in decks:
        x0,y0,x1,y1 = g.bounds
        # Sample along the full length including the change of grade at midspan.
        for x in np.arange(x0,x1,2.5):
            u = min(x1,x+2.5)
            a = Frame(x,(y0+y1)/2,deck_z(x),0)
            b = Frame(u,(y0+y1)/2,deck_z(u))
            w = (y1-y0)/2
            def v(t,j,h):
                return (t.x,t.y+j,t.h+h)
            f.q(v(a,-w,0),v(b,-w,0),v(b,w,0),v(a,w,0),rng.choice(('dcc097','ddc19a','dec39d')),True)
            for side in SIGNS:
                t = side*w
                def foot(q):
                    return q.x,q.y+t,min(q.h-.75,topo.ground(q.x,q.y+t)-.41)
                f.q(foot(a),foot(b),v(b,t,0),v(a,t,0),'aa835e',True)
                f.q(v(a,t,-.198),v(b,t,-.198),v(b,t,.006),v(a,t,.006),SAND)
                f.q(v(a,t,.009),v(b,t,.009),v(b,t*.999-side*.417,.009),
                    v(a,t*.999-side*.417,.009),'cc953e')
                for i in range(5):
                    s = x+.243+.502*i
                    slab(f,s,a.y+t-side*.21,deck_z(s)+.021,.052,.324,'a96a31')
        for x in (x0,x1):
            f.q((x,y0,deck_z(x)),(x,y1,deck_z(x)),
                (x,y1,topo.ground(x,y1)-.57),(x,y0,topo.ground(x,y0)-.57),FOOT)
    return decks


def overpass(p,decks,topo):
    x,y = p['x'],p['y']
    top = 91.31
    f = Frame(x,y,top,0,'station')
    w,d = p['w'],p['d']
    f.b(0,0,-.258,w,d,.516,EARTH,True)
    # Each landing directly serves one platform. Leave a gap for its stairs.
    stops = [g.centroid.y-y for g in decks]
    for side in SIGNS:
        u = side*(w/2-.11)
        for t in np.linspace(-d/2+.1,d/2-.1,28):
            if side>0 and min(abs(t-q) for q in stops)<1.37:
                continue
            f.b(u,t,.484,.117,.108,1.068,WOOD)
        spans = [(-d/2,d/2)] if side<0 else [(a,b) for a,b in
            zip([-d/2]+[s+1.36 for s in stops],[s-1.36 for s in stops]+[d/2]) if b-a>.08]
        for a,b in spans:
            for h in (.56,1.00):
                f.b(u,(a+b)/2,h,.14,b-a,.111,WOOD)
        f.b(0,side*(d/2-.076),.521,w,.138,1.068,FOOT)
        f.b(u,0,-.453,.184,d,.216,WOOD)
    for t in stops:
        for side in SIGNS:
            h = deck_z(x+side*1.19)
            f.b(side*1.19,t,(h-top)/2,.371,.79,top-h,FOOT,True)
            f.b(side*1.19,t,h-top+.304,.501,.961,.619,SAND)
            f.rod((side*1.19,t,-1.926),(side*1.19,t+side*1.8,-.624),.151,WOOD)
        length = 8.87
        h = deck_z(x+w/2+length)
        town.stair(Frame(x+(w+length)/2,y+t,h,pi/2,'station'),length,2.53,top-h)
    h = topo.ground(x,y+d/2)
    f.b(0,d/2-.53,(h-top)/2,2.27,.642,top-h+.47,FOOT,True)


def buildings(D,topo,rng,decks):
    heights = {k:h for k,h,*_ in json.loads((D/'地图'/'房子高度.json').read_bytes())['房子']}
    count = set()
    for p,g in features(D,'房子'):
        k = p['id']
        if k not in IDS:
            continue
        count.add(k)
        obj = p['parts'][0]
        x,y,w,d = (obj[key] for key in ('x','y','w','d'))
        h = deck_z(x) if k in range(110,116) else heights[k]
        f = Frame(x,y,h,obj['angle'],'station')
        if k==109:
            overpass(obj,decks,topo)
        elif k==17308:
            parking(f,w,d)
        else:
            awning(f,k,w,d,topo,rng)
    assert count==IDS


def bus_stop(f,topo,rng):
    def floor(x,y):
        return topo.z(*f.at(x,y)[:2])-f.h
    for x in (-2.22,2.22):
        for y in (-.718,.653):
            low = floor(x,y)
            f.b(x,y,(2.84+low)/2,.124,.126,2.94-low,WOOD,True)
        f.b(x,0,2.758,.166,1.814,.152,WOOD)
    for y in (-.727,.724):
        f.b(0,y,2.802,5.136,.148,.166,WOOD)
    for i in range(28):
        x = (i-13.5)*.181
        f.b(x,0,2.928,.172,1.849,.087,rng.choice(('b7935e','cea565','b5814c')))
    for j in range(6):
        f.b(0,-.73,.763+j*.265,4.36,.047,.217,shade('bea166',rng.uniform(.86,1.091)))
    f.b(0,-.312,.475,3.518,.516,.116,'836047')
    for x in (-1.431,1.431):
        f.b(x,-.312,.187,.327,.425,.712,FOOT,True)
    f.b(2.222,.718,2.075,.707,.124,.635,TEAL)
    panel(f,2.222,.794,2.11,.458,.347,LIME)
    panel(f,2.222,.804,2.17,.349,.129,WOOD)
    for x in (-.142,.142):
        panel(f,2.222+x,.805,1.921,.089,.11,WOOD)


def cloth(f,topo,rng):
    width,depth = 2.245,2.523
    h = 3.38+max(topo.z(*f.at(i*width,j*depth)[:2])-f.h for i in SIGNS for j in SIGNS)
    fabric = rng.choice(('c5a573','c49e6c','c18151','e2cb9c'))
    for j in SIGNS:
        for i in SIGNS:
            x,y = i*(width-.164),j*(depth-.217)
            low = topo.z(*f.at(x,y)[:2])-f.h
            f.b(x,y,(h+low)/2,.155,.155,h-low+.19,WOOD,True)
        f.b(j*(width-.164),0,h, .158,depth*2,.181,WOOD)
    def v(x,y,dz=0):
        return x,y,h+.116+.093*x*x-.39+dz
    for i in range(12):
        x,u = -width+i*width/6,-width+(i+1)*width/6
        f.q(v(x,-depth),v(u,-depth),v(u,depth),v(x,depth),fabric)
        if i in (0,5,6,11):
            continue
        for j in range(4):
            y = -depth+.118+1.194*j
            f.q(v(x+.013,y,.022),v(u-.013,y,.022),v(u-.013,y+1.136,.022),
                v(x+.013,y+1.136,.022),'415362')
    for j in SIGNS:
        for i in range(12):
            x,u = -width+i*width/6,-width+(i+1)*width/6
            f.rod(v(x,j*depth),v(u,j*depth),.043,SAND,n=5)


def facilities(f,k,s):
    if k=='gates':
        for i in range(-2,3):
            x = 1.4*s*i
            f.b(x,0,.49,.212,1.66*s,1.03,'b29775',True)
            f.b(x,0,1.017,.23,1.71*s,.132,IRON)
            for side in SIGNS:
                f.b(x,.861*s*side,1.014,.174,.032,.071,'66b586' if side>0 else RED)
                f.b(x,.585*s*side,1.088,.137,.162,.029,BRASS)
    elif k=='ticketm':
        f.b(0,0,.942,1.089,.743,1.956,TEAL,True)
        f.b(0,0,1.904,1.205,.845,.158,SAND)
        f.b(0,.374,1.306,.917,.061,.728,IRON)
        panel(f,-.092,.42,1.357,.627,.497,'a3c7ac')
        for j in range(3):
            f.b(.331,.42,1.147+j*.171,.132,.052,.09,BRASS)
        f.b(-.156,.414,.532,.678,.069,.245,IRON)
        f.b(-.156,.461,.424,.686,.206,.046,SAND)
    elif k=='booth':
        f.b(0,0,.609,2.14,2.452,1.28,EARTH,True)
        f.b(0,0,1.82,2.078,2.39,1.193,GLASS)
        for i in SIGNS:
            for j in SIGNS:
                f.b(i*1.022,j*1.192,1.777,.131,.136,1.256,WOOD)
        f.b(0,0,2.501,2.449,2.805,.214,SAND)
        f.b(0,1.32,1.224,1.812,.392,.106,WOOD)
    elif k=='lift':
        w = 2.58*s
        f.b(0,0,1.598,w,w,3.23,EARTH,True)
        f.b(0,0,3.332,w+.123,w+.123,.223,SAND)
        for j in SIGNS:
            f.b(j*.379,w/2,1.178,.732,.104,2.356,town.STEEL)
            f.b(j*.858,w/2,1.256,.129,.165,2.512,WOOD)
        f.b(0,w/2,2.445,1.802,.18,.184,WOOD)
    else:
        town.equipment(f,k,s)


def lamp(f,rng,wall):
    # The lift and a lamp share a survey point. Mount its light above the door.
    if wall:
        f = f.sub(0,1.269,0)
        f.b(0,0,2.896,.088,.57,.137,WOOD)
        h = 2.55
    else:
        h = rng.uniform(3.186,3.44)
        f.rod((0,0,-.251),(0,0,.558),.179,FOOT,.147,n=8,solid=True)
        f.rod((0,0,.46),(0,0,h+.05),.086,WOOD,.066,n=7)
    f.rod((0,0,h-.15),(0,0,h),.113,BRASS,.237,n=6)
    f.sub(0,0,h,key='lampglass').rod((0,0,0),(0,0,.442),.205,'ffe3a6',.227,n=6)
    f.rod((0,0,h+.426),(0,0,h+.629),.281,WOOD,.069,n=6)
    for i in range(6):
        x,y = cos(i*pi/3),sin(i*pi/3)
        f.rod((x*.206,y*.206,h),(x*.227,y*.227,h+.44),.021,BRASS,n=4)
    return [round(v,3) for v in f.at(0,0,h+.223)]


def build(D,topo):
    D = Path(D)
    rng = random.Random(109)
    spans = road_bridges(D,topo)
    profiles = tracks(D,topo,rng)
    from vehicle_support import support, withheld
    tyre = support(D,topo.z)
    adjustments,holds = [],[]
    decks = platforms(D,topo,rng)
    buildings(D,topo,rng,decks)
    roads = [g for p,g in features(D,'道路') if p['kind'] not in ('path','trail','track')]
    index = sh.STRtree(roads)
    counts,lamps = Counter(),[]
    for p,g in features(D,'小物件'):
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = g.coords[0]
        hold=withheld(D.name,k,x,y,p.get('scale',1.))
        if hold:
            holds.append(hold)
            rng.random()
            continue
        # In #740 bccee232 the rear tyre crosses a 40 cm terrace joint.
        # Park half a metre farther inside the same marked bay.
        if (k,x,y)==('car_r',14291.36,7877.56) and p.get('angle')==3.519:
            adjustments.append(dict(kind=k,source=[x,y],target=[14291.55,7877.08]))
            x,y=adjustments[-1]['target']
        h = deck_z(x) if any(d.covers(g) for d in decks) else topo.z(x,y)
        f = Frame(x,y,h,p.get('angle',0.),'traffic')
        s = p.get('scale',1.)
        counts[k] += 1
        if k in town.CARS:
            town.car(f,k,s,tyre,rng)
        elif k in town.HEAVY or k=='coach_g':
            town.heavy(f,'bus' if k=='coach_g' else k,tyre)
        elif k=='lamp':
            lamps.append(lamp(f,rng,abs(x-14237)<.1 and abs(y-8194.4)<.1))
        elif k=='bs_des':
            bus_stop(f,topo,rng)
        elif k=='clothcan':
            cloth(f,topo,rng)
        elif k in ('cport_w','cport_v'):
            town.canopy(f,k,topo.z,rng)
        elif k.startswith('sp_'):
            road = roads[index.nearest(g)]
            s0 = road.project(g)
            a,b = road.interpolate(max(0,s0-1.6)).coords[0]
            u,v = road.interpolate(s0+1.6).coords[0]
            town.speed(Frame(x,y,h,atan2(v-b,u-a)-pi/2,'traffic'),k[-2:])
        elif k=='bufstop':
            ends = [axis[-1] for r,axis in rail_profiles(D) if r['线']=='绿洲货场']
            point = min(ends,key=lambda t:(t[0]-x)**2+(t[1]-y)**2)
            facilities(Frame(x,y,point[2],f.a,'rail'),k,s)
        else:
            facilities(f,k,s)
    return dict(counts=dict(counts),lamps=lamps,station_parts=sorted(IDS),bridges=spans,
                platforms=len(decks),profiles=sum(profiles.values()),rail_segments=profiles,
                vehicle_adjustments=adjustments,withheld_vehicles=holds)
