"""Sea-town station, railway and roadside furnishings. World metres, east/south/up."""
from pathlib import Path
from math import atan2, cos, sin, pi, ceil, hypot
from collections import Counter
from copy import copy
import random
import json

import numpy as np
import shapely as sh

from mesh import Frame, shade
import town_traffic as town
from town_traffic import features, slab, panel, ribbon
import oasis_transit as oasis

IDS = {55,56,57,16606}
KINDS = set(town.CARS)|set('''lamp bs_sea solcan cport_w cport_v sp_25 sp_35 sp_50 psign
 evpost paypost oneway noentry bufstop ticketm van firetruck lift signpost gates mapboard
 forklift ambulance'''.split())
WEAR = {
    (6307.9,11694.8): ('lean','小潮灯塔旁栈桥，海风把灯杆下部锈穿一圈，灯向岸边歪，仍亮着'),
    (6468.5,11552.8): ('out','栈桥外端迎浪，灯罩进水，接头锈蚀'),
    (6373.7,11502.5): ('weakA','木栈桥尽头风大，灯帽松动'),
    (6676.7,11532.8): ('weakB','沿岸折角常沾盐雾，灯座接触不稳'),
    (6503.5,11508.1): ('repaired','栈桥中段灯柱换过底箍'),
    (6115.4,10866.8): ('repaired','站前装卸处灯柱磕伤后用双箍加固'),
}
GLOW = {'out':'LampOut','weakA':'LampWeakA','weakB':'LampWeakB'}
BLUE,GREEN,RED,YELLOW = '2f6f86','3f7a5e','a5452f','d9a03c'
WALL,SAND,APRICOT,TRIM = 'e6d3b0','e3c79c','dfb58c','faf0d7'
SLATE,TILE,GLASS,WOOD,IRON = '887f72','b5714a','436476','885439','30434b'
SIGNS = (-1,1)


def deck_z(x,y):
    return 20.46-.00345*(y-10798)


class ShoreLamp(Frame):
    """Pivot at the metal foot, toward the nearest shore (6288.2,11697)."""
    def at(self,x,y,z=0):
        c,s = cos(.113),sin(.113)
        return super().at(c*x+s*(z-.19),y,.19-s*x+c*(z-.19))


def rusted_foot(f,paint):
    # Pierced sheet with irregular rolled lips, dark inner walls and exposed rust.
    f.rod((0,0,.198),(0,0,.616),.083,'372928',.069,n=10)
    for i in range(8):
        a,b = i*pi/4,(i+1)*pi/4
        def point(t,h,inset=0):
            r = .153-.081*h-inset
            u = a+(b-a)*t
            return r*cos(u),r*sin(u),h
        mid = .375+.034*sin(2.7*i)
        radius = .034+.015*cos(3.8*i)
        outline = [(0,.196),(.5,.196),(1,.196),(1,.387),(1,.548),(.5,.548),(0,.548),(0,.387)]
        shape = [(-.22,-.82),(.02,-1),(.26,-.43),(.32,.12),(.18,.94),(-.12,.76),(-.23,.57),(-.34,-.13)]
        def ring(scale,depth):
            return [point(.5+t*scale*(.66+.13*cos(1.85*i)),mid+dz*radius*scale,depth) for t,dz in shape]
        layers = [[point(*p) for p in outline],ring(1.29,0),ring(1,-.004),ring(.92,.021)]
        for j,(outer,inner) in enumerate(zip(layers,layers[1:])):
            for k in range(8):
                tone = (('744939','89583e','9f683f','754539')[i%4],'b7774c','513d36')[j]
                f.q(outer[k-1],outer[k],inner[k],inner[k-1],tone)
        for t in (0,.5):
            f.q(point(t,.548),point(t+.5,.548),point(t+.5,.621),point(t,.621),paint if i%3 else '93452d')


def lantern(f,rng,stats):
    marker = next((point for point in WEAR if abs(f.x-point[0])<=.051 and abs(f.y-point[1])<=.051),None)
    state,reason = WEAR.get(marker,('ok',''))
    color = rng.choice(('30434b','355966','354e49'))
    rust = 'ae6742'
    repaired = state=='repaired'
    bad = state in GLOW
    height = rng.uniform(3.34,3.55)
    f.rod((0,0,-.32),(0,0,.19),.214,'938978',.194,n=8,solid=True)
    if state=='lean':
        f = ShoreLamp(f.x,f.y,f.h,atan2(2.2,-19.7),f.key)
        rusted_foot(f,color)
    else:
        f.rod((0,0,.164),(0,0,.619),.14,color,.102,n=8)
    f.rod((0,0,.605),(0,0,height-.131),.084,color,.062,n=8,solid=True)
    for h in (.172,.625,height-.474):
        f.rod((0,0,h),(0,0,h+.049),.157 if h<.3 else .112,rust if bad else '978267',n=8)
    if repaired or bad:
        for j in range(2 if repaired else 1):
            h = .843+j*.22
            f.rod((0,0,h),(0,0,h+.099),.106,'abc1be' if repaired else rust,n=10)
            f.b(0,.098,h+.049,.094,.044,.099,IRON)
            f.rod((0,.1,h+.049),(0,.144,h+.049),.024,'c4b492',n=6)
    f.rod((0,0,height-.253),(0,0,height-.124),.099,color,.196,n=8)
    core = copy(f)
    core.key = GLOW.get(state,'lampglass')
    glass = {'out':'52636b','weakA':'ffd996','weakB':'ffd897'}.get(state,'ffe8af')
    core.rod((0,0,height-.127),(0,0,height+.303),.17,glass,.237,n=8)
    for i in range(4):
        x,y = cos(pi*i/2),sin(pi*i/2)
        f.rod((.177*x,.177*y,height-.123),(.248*x,.248*y,height+.318),.021,color,n=4)
    # A turned rain cap with a curled rim. Weathered examples sit off level.
    tilt = {'out':-.132,'weakA':.116,'weakB':-.055}.get(state,0)
    def ring(a,r,z):
        return (r*cos(a),r*sin(a),height+.306+z+r*cos(a)*tilt)
    for j in range(12):
        a,b = pi*j/6,pi*(j+1)/6
        for r,u,v,w,tone in ((.351,.354,-.018,.028,rust if bad and j in (1,2,7) else color),
                             (.354,.174,.028,.147,color),(.174,.049,.147,.24,shade(color,1.16))):
            f.q(ring(a,r,v),ring(b,r,v),ring(b,u,w),ring(a,u,w),tone)
    f.ball(0,0,height+.564,.071,'ba965f',rz=1.23)
    lx,ly,lz = f.at(0,0,height+(.088 if state=='lean' else .081))
    h = round(lz,3)
    if state!='ok':
        stats['wear'].append(dict(x=f.x,y=f.y,state=state,why=reason,h=h))
    if not bad:
        stats['lamps'].append([lx,ly,h])


def bus_stop(f,z,rng):
    paint = rng.choice((BLUE,BLUE,GREEN,RED))
    # Bent metal cover, pale fascia and exposed side braces.
    for side in SIGNS:
        x = 2.288*side
        floor = z(*f.at(x,-.676)[:2])-f.h
        f.b(x,-.676,1.378+floor/2,.121,.143,3.13-floor,paint,True)
        f.b(x,0,2.773,.092,1.825,.114,IRON)
        f.rod((x,-.682,1.975),(x,.281,2.781),.046,paint)
        f.b(x,-.685,1.112,.197,.201,.117,TRIM)
    for i in range(5):
        f.b(0,-.704,.786+.222*i,4.54,.078,.172,shade(paint,1.14) if i==2 else paint)
    for i in range(8):
        a,b = -1.+.25*i,-.75+.25*i
        def roof(x,t):
            return x,.944*t,3.125-.327*t*t
        f.q(roof(-2.548,a),roof(2.548,a),roof(2.548,b),roof(-2.548,b),paint)
        for s in SIGNS:
            f.rod(roof(2.536*s,a),roof(2.536*s,b),.063,TRIM,n=5)
    for side in SIGNS:
        f.b(0,.931*side,2.728,5.093,.091,.182,TRIM)
        f.b(1.51*side,-.272,.127,.151,.42,.764,IRON,True)
    for j in range(4):
        f.b(0,-.481+j*.153,.519,3.62,.139,.091,'b97c51')
    f.b(-2.263,.38,2.169,.563,.127,.554,BLUE)
    panel(f,-2.263,.456,2.191,.413,.299,TRIM)
    panel(f,-2.263,.47,2.23,.308,.102,IRON)
    for s in SIGNS:
        panel(f,-2.263+s*.123,.469,2.016,.081,.098,IRON)


def traffic_sign(f,k):
    f.rod((0,0,-.29),(0,0,2.38),.066,IRON,n=6,solid=True)
    if k=='oneway':
        f.b(0,0,2.256,1.32,.096,.604,BLUE)
        for j in SIGNS:
            panel(f,-.112,j*.058,2.263,.714,.15,TRIM)
            f.tri((.209,j*.058,2.466),(.209,j*.058,2.055),(.548,j*.058,2.263),TRIM)
    else:
        f.rod((0,-.042,2.279),(0,.041,2.279),.447,'bf4634',n=24)
        f.rod((0,0,2.279),(0,-.043,2.279),.446,'748687',n=24)
        panel(f,0,.051,2.279,.636,.159,TRIM)


def platform(f,poly,topo,rng):
    # Preserve the four survey corners. Long ribbons share grade at every joint.
    xy = np.array(poly.exterior.coords)[:-1]
    lo,hi = xy[xy[:,1].argsort()][:2],xy[xy[:,1].argsort()][2:]
    lo,hi = lo[lo[:,0].argsort()],hi[hi[:,0].argsort()]
    rows = np.linspace(lo,hi,57)
    for i,(u,v) in enumerate(zip(rows,rows[1:])):
        def point(x,h=0.):
            return (*x,deck_z(*x)+h)
        f.q(point(u[0]),point(u[1]),point(v[1]),point(v[0]),rng.choice(('d7c5a8','dccbad','d8c6aa')),True)
        for side in (0,1):
            a,b = u[side],v[side]
            def toe(x):
                return *x,min(deck_z(*x)-.73,topo.ground(*x)-.49)
            f.q(toe(a),toe(b),point(b),point(a),'998e7c',True)
            f.q(point(a,-.287),point(b,-.287),point(b,.007),point(a,.007),SLATE)
            f.q(point(a,.008),point(b,.008),point(b,-.119),point(a,-.119),TRIM)
            delta = (u[1-side]-a)
            delta *= .315/np.linalg.norm(delta)
            f.q(point(a,.014),point(b,.014),point(b+delta,.014),point(a+delta,.014),'e9b54e')
            for j in range(5):
                c = a+(b-a)*(.09+j*.2)
                d = c+(b-a)*.025
                f.q(point(c,.019),point(d,.019),point(d+delta,.019),point(c+delta,.019),'946438')
    for a,b in (lo,hi):
        f.q(toe(a),toe(b),point(b),point(a),SLATE,True)


def railway(D,topo,rng):
    routes = features(D,'铁路')
    profiles = json.loads((D/'地图'/'铁路高度.json').read_bytes())['铁路分段']
    main = [r for r in profiles if r['线']=='海边线']
    loops = [r for r in profiles if r['线']=='待避线']
    # The two refuge tracks end at the surveyed buffers, not the extrapolated
    # profiles that continue through residential streets to the south.
    strands = [(routes[2][1],main),(routes[0][1],loops[:3]),(routes[1][1],loops[3:])]
    stops = {}
    deck = Frame(key='rail')
    def levels(rows,y):
        profile = np.array([v for r in rows for v in r['线形']])
        return np.interp(y,profile[:,1],profile[:,2])
    for strand,(line,rows) in enumerate(strands):
        # All terminal alignments run south in this reach.
        start = line.project(sh.Point(6128.5,10675.6)) if strand==0 else 0.
        dist = np.linspace(start,line.length,ceil((line.length-start)/1.583)+1)
        x,y = sh.get_coordinates(sh.line_interpolate_point(line,dist)).T
        angle = np.unwrap(np.arctan2(np.gradient(y),np.gradient(x)))
        h = levels(rows,y)
        # Each set of points starts with a shared rail. The independent
        # elevation tables diverge by up to .60 m at the second turnout.
        if strand:
            other = main if strand==2 else loops[3:]
            begin,finish = (10689.,10718.) if strand==2 else (10755.,10791.)
            fade = np.clip((y-begin)/(finish-begin),0.,1.)
            h += (levels(other,y)-h)*(1.-fade*fade*(3.-2.*fade))
        frames = [Frame(u,v,w,a,'rail') for u,v,w,a in zip(x,y,h,angle)]
        stops[(x[-1],y[-1])] = float(h[-1])
        for i,(a,b) in enumerate(zip(frames,frames[1:])):
            crossing = 10748.<a.y<10777.8
            high = crossing or (strand==0 and a.y>=10841.)
            w = 1.693
            ribbon(deck,a,b,-w,w,-.214,-.214,rng.choice(('a29b88','9e937e','9c9483')),True)
            for j in SIGNS:
                t = j*.718
                ribbon(deck,a,b,t-.053,t+.053,0,0,'b9c3be')
                ribbon(deck,a,b,t,t,-.17,.002,'544940')
                if high:
                    ribbon(deck,a,b,w*j,w*j,-.835,-.139,'667f82')
                    ribbon(deck,a,b,w*j,w*j,-.774,-.659,SLATE)
                else:
                    def foot(q):
                        u,v,z = q.at(0,j*(w+.38),-.512)
                        return (u,v,min(topo.ground(u,v)-.07,z))
                    deck.q(a.at(0,j*w,-.214),b.at(0,j*w,-.214),foot(b),foot(a),'756955')
            if high:
                ribbon(deck,a,b,-w,w,-.845,-.845,'807261')
                if i%6==1:
                    town.pier(a,w,topo.ground(a.x,a.y))
        s = np.arange(start+.32,line.length,.654)
        for u,v,z,theta in zip(*(np.interp(s,dist,q) for q in (x,y,h,angle))):
            f = Frame(u,v,z,theta,'rail')
            f.b(0,0,-.169,.261,2.485,.10,rng.choice(('80654d','715546','926e52')))
            for j in SIGNS:
                slab(f,0,.723*j,-.109,.181,.323,IRON)
    # The high mountain lines stay below ground. Model the visible aggregate
    # portal where the two terminal approaches emerge from the cutting.
    arch = Frame(6128.5,10676.2,22.64,-.122,'rail')
    oasis.arch(arch,0,6.834,3.17,2.837,'998e7c',.567,1.08,19)
    for j in SIGNS:
        arch.b(j*4.361,.391,1.223,1.718,1.302,3.991,SLATE)
        arch.b(j*4.356,.382,3.243,1.801,1.436,.207,SAND)
    panel(arch,0,.014,1.506,6.926,3.568,'343637')
    for i in range(24):
        def pt(j):
            return 3.432*cos(j*pi/24),.014,3.17+2.876*sin(j*pi/24)
        arch.tri((0,.014,3.17),pt(i),pt(i+1),'343637')
    return stops


def window(f,w,h,paint,doors=False):
    f.b(0,.052,h/2,w+.188,.134,h+.16,TRIM)
    f.b(0,.132,h/2,w,.058,h,GLASS if not doors else paint)
    f.b(0,.187,h*.957,w+.342,.148,.118,TRIM)
    for j in SIGNS:
        if doors:
            f.b(j*w*.245,.177,h*.661,w*.363,.054,h*.469,'3a6072')
            f.b(j*.106,.221,1.078,.056,.071,.328,YELLOW)
        else:
            x = j*(w*.699+.082)
            f.b(x,.112,h/2,w*.353,.114,h+.015,paint)
            for t in (.17,.83):
                f.b(x,.173,h*t,w*.336,.039,.082,shade(paint,.83))
    f.b(0,.19,h/2,.065,.061,h,TRIM if not doors else WOOD)
    if not doors:
        f.b(0,.182,h*.64,w,.048,.054,TRIM)
        f.b(0,.161,-.065,w+.313,.32,.128,SAND)
    else:
        f.b(0,.159,h+.024,w+.33,.38,.172,WOOD)


def roof(f,w,d,eave,rise,hip):
    a,b = w/2+.163,d/2+.224
    c = a-.776*b if hip else a
    for j in SIGNS:
        f.q((-a,j*b,eave),(a,j*b,eave),(c,0,eave+rise),(-c,0,eave+rise),TILE)
        if hip:
            f.tri((a*j,-b,eave),(a*j,b,eave),(c*j,0,eave+rise),'a85c3f')
            for side in SIGNS:
                f.rod((a*j,b*side,eave),(c*j,0,eave+rise),.139,'cc8457',n=7)
        else:
            f.tri((a*j,-b,eave),(a*j,b,eave),(c*j,0,eave+rise),WALL)
        f.b(0,b*j,eave-.074,2*a,.19,.182,WOOD)
        f.b(0,b*j,eave-.137,2*a,.204,.079,TRIM)
        for x in np.linspace(-c,c,ceil(c*4.6)):
            f.rod((x,b*j,eave+.024),(x,0,eave+rise+.03),.053,'c37b53',n=4)
    f.rod((-c-.198,0,eave+rise),(c+.198,0,eave+rise),.153,'a45032',n=8)


def station(parts):
    stage = parts[0]
    f = Frame(stage['x'],stage['y'],16.,stage['angle'],'station')
    f.b(0,0,1.223,34.,9.5,9.89,WALL,True)
    for j in SIGNS:
        wall = f.sub(0,j*4.75,0,pi if j<0 else 0)
        wall.b(0,.045,-1.39,33.979,.176,3.834,SLATE)
        wall.b(0,.097,3.392,33.966,.211,.168,TRIM)
        wall.b(0,.067,6.069,33.984,.266,.287,TRIM)
        for i in range(-5,6):
            x = i*3.031
            if i:
                window(wall.sub(x,0,4.072),1.108,1.246,BLUE if i%2 else GREEN)
                if j>0:
                    window(wall.sub(x,.087,.926),1.231,1.79,BLUE)
            else:
                if j>0:
                    window(wall,3.581,3.087,BLUE,True)
                    oasis.arch(wall,.135,3.77,2.427,1.267,TRIM,.24,.246)
                    glass = wall.sub(0,.092,5.016)
                    glass.rod((0,0,0),(0,.14,0),.751,SAND,n=22)
                    glass.rod((0,.136,0),(0,.158,0),.61,GLASS,n=22)
                    panel(glass,0,.164,0,1.206,.066,TRIM)
                    panel(glass,0,.164,0,.066,1.201,TRIM)
                else:
                    window(wall.sub(0,0,4.245),2.43,1.842,BLUE,True)
        for i in range(22):
            wall.b((i-10.5)*1.531,.199,5.922,.176,.523,.136,WOOD)
        end = f.sub(j*17,0,0,-j*pi/2)
        for i in range(-1,2):
            window(end.sub(i*2.711,0,3.77),1.16,1.722,GREEN)
            if j<0:
                window(end.sub(i*2.711,0,1.),1.09,1.56,GREEN)
    roof(f,34.,9.5,6.245,2.42,True)
    # The low harbour forecourt lies below the station sill. Give the original
    # canopy a timber frame over the climb and widen the bottom landing.
    town.stair(f.sub(0,7.961,-3.127,pi),6.412,4.186,3.127)
    for i in range(18):
        v = 11.186-i*.357
        h = -3.127+(i+1)*3.127/18
        f.b(0,v-.177,(h-3.675)/2,4.173,.352,h+3.633,SLATE)
    # The other wing is a low booking annex, ending at a narrow clock tower.
    p = parts[1]
    ann = Frame(p['x'],p['y'],16.,p['angle'],'station')
    ann.b(0,0,.466,p['w'],p['d'],6.52,APRICOT,True)
    ann.b(0,0,3.788,9.257,12.236,.274,TRIM)
    for j in SIGNS:
        wall = ann.sub(0,j*6,0,pi if j<0 else 0)
        for x in (-2.51,0,2.51):
            window(wall.sub(x,0,.823),1.294,1.797,GREEN)
    p = parts[2]
    tower = Frame(p['x'],p['y'],16.,p['angle'],'station')
    tower.rod((0,0,-3.824),(0,0,7.046),3.2,SAND,n=24,solid=True)
    tower.rod((0,0,6.703),(0,0,7.029),3.296,TRIM,n=24)
    tower.rod((0,0,3.898),(0,0,4.066),3.246,TRIM,n=24)
    tower.rod((0,0,7.026),(0,0,9.429),3.359,TILE,.081,n=24)
    tower.ball(0,0,9.487,.143,'c7984b',rz=1.3,n=8)
    for i in range(12):
        a = i*pi/6
        tower.rod((3.367*cos(a),3.367*sin(a),7.021),(0,0,9.459),.065,'cd855c',n=5)
    for i in range(4):
        wall = tower.sub(0,0,0,i*pi/2).sub(0,3.19)
        wall.rod((0,-.221,5.414),(0,.154,5.414),1.082,BLUE,n=32)
        wall.rod((0,.149,5.414),(0,.185,5.414),.91,TRIM,n=32)
        for j in range(12):
            theta = j*pi/6
            wall.rod((.729*cos(theta),.202,5.414+.729*sin(theta)),
                (.851*cos(theta),.202,5.414+.851*sin(theta)),.032,IRON,n=4)
        for x,h in ((.51,.31),(-.28,.349)):
            wall.rod((0,.21,5.414),(x,.21,5.414+h),.052,IRON,n=5)
        if i!=2:
            wall.b(0,-.081,1.928,1.359,.243,1.911,TRIM)
            window(wall.sub(0,0,1.036),1.192,1.784,BLUE)


def awnings(data,topo):
    for k in (56,16606):
        p = data[k][0]
        x,y,a,w,d = (p[t] for t in ('x','y','angle','w','d'))
        h = deck_z(x,y) if k==56 else 13.1
        f = Frame(x,y,h,a,'station')
        top = 3.493 if k==56 else 5.737
        for j in SIGNS:
            for u in np.linspace(-w/2+.285,w/2-.285,10 if k==56 else 2):
                v = j*(d/2-.41)
                xx,yy,_ = f.at(u,v)
                base = (deck_z(xx,yy) if k==56 else topo.z(xx,yy))-h
                f.b(u,v,(base+top)/2,.152,.158,top-base+.179,BLUE,True)
                f.b(u,v,base+.233,.276,.28,.548,SLATE)
                f.rod((u,v,top-.821),(u,v-j*.821,top),.074,BLUE,n=6)
            f.b(0,j*(d/2-.285),top,w,.209,.178,WOOD)
        for i in range(ceil(w/.52)):
            stride = w/ceil(w/.52)
            tone = TRIM if (k==56 or i%2==0) else BLUE
            u = i*stride-w/2
            for j in SIGNS:
                f.q((u,d*j/2,top+.207),(u+stride,d*j/2,top+.207),
                    (u+stride,0,top+.535),(u,0,top+.535),tone)
                f.b(u+stride/2,d*j/2,top+.133,stride,.056,.163,BLUE if k==56 else tone)
        for j in SIGNS:
            f.tri((w*j/2,-d/2,top+.209),(w*j/2,d/2,top+.209),(w*j/2,0,top+.536),BLUE)


def footbridge(p):
    x,y,a = (p[k] for k in ('x','y','angle'))
    top = 25.527
    f = Frame(x,y,top,a,'station')
    f.b(0,0,-.223,4.2,18.2,.446,SLATE,True)
    for j in SIGNS:
        f.b(j*1.929,0,2.95,.247,18.2,.231,WOOD)
        f.b(j*1.986,0,-.312,.127,18.2,.311,BLUE)
        for yy in np.linspace(-8.84,8.84,9):
            f.b(j*1.932,yy,1.49,.154,.158,3.037,BLUE)
        f.b(0,j*9.022,.512,4.125,.179,1.024,SAND)
    for u,spans in ((-1.93,[(-9.04,9.04)]),(1.93,[(-9.04,-5.694),(-2.944,5.579),(8.327,9.04)])):
        for v,w in spans:
            for h in (.452,1.061):
                f.b(u,(v+w)/2,h,.082,w-v,.11,BLUE)
            for t in np.linspace(v,w,ceil((w-v)/.295)+1):
                f.b(u,t,.564,.033,.042,1.015,IRON)
    roof(f.sub(0,0,0,pi/2),17.89,4.,3.096,.798,False)
    for v in (-4.319,6.951):
        for u in (-1.311,1.311):
            xy = f.at(u,v)[:2]
            low = deck_z(*xy)-top
            f.b(u,v,low/2,.446,.73,-low+.04,SLATE,True)
            f.b(u,v,low+.228,.662,.924,.46,TRIM)
        length = 9.417
        low = deck_z(*f.at(length+2.1,v)[:2])-top
        town.stair(f.sub(2.1+length/2,v,low,pi/2),length,2.604,-low)


def build(D,topo):
    from coast_port import surface
    D = Path(D)
    rng = random.Random(57)
    z = surface(D,topo)
    spans = town.bridges(D,topo)
    ends = railway(D,topo,rng)
    data = {p['id']:p['parts'] for p,g in features(D,'房子') if p['id'] in IDS}
    decks = [g for p,g in features(D,'地块') if p['kind']=='platform']
    for g in decks:
        platform(Frame(key='station'),g,topo,rng)
    station(data[57])
    awnings(data,topo)
    footbridge(data[55][0])
    roads = [g for p,g in features(D,'道路') if p['kind'] not in ('path','trail','track','steps')]
    tree = sh.STRtree(roads)
    lamps = []
    stats = dict(lamps=lamps,lights=lamps,wear=[],station_parts=sorted(data),platforms=len(decks),
                 bridges=spans,profiles=len(ends))
    counts = Counter()
    from vehicle_support import support
    tyre = support(D,z)
    for p,g in features(D,'小物件'):
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = g.coords[0]
        h = deck_z(x,y) if any(d.covers(g) for d in decks) else z(x,y)
        f = Frame(x,y,h,p.get('angle',0.),'traffic')
        s = p.get('scale',1.)
        counts[k] += 1
        if k=='lamp':
            lantern(f,rng,stats)
        elif k in town.CARS:
            town.car(f,k,s,tyre,rng)
        elif k in town.HEAVY:
            town.heavy(f,k,tyre)
        elif k=='forklift':
            town.machine(f,k)
        elif k=='bs_sea':
            bus_stop(f,z,rng)
        elif k in ('cport_w','cport_v','solcan'):
            town.canopy(f,k,z,rng)
        elif k.startswith('sp_'):
            road = roads[tree.nearest(g)]
            t = road.project(g)
            a,b = road.interpolate(max(0,t-1.6)).coords[0]
            u,v = road.interpolate(t+1.6).coords[0]
            town.speed(Frame(x,y,h,atan2(v-b,u-a)-pi/2,'traffic'),k[-2:])
        elif k in ('oneway','noentry'):
            traffic_sign(f,k)
        elif k=='bufstop':
            key = min(ends,key=lambda pt:hypot(pt[0]-x,pt[1]-y))
            town.equipment(Frame(x,y,ends[key],f.a,'rail'),k,s)
        elif k=='lift':
            # The lift connects the ground-floor building with the upper platform.
            plinth = 15.864
            q = Frame(x,y,plinth,f.a,'station')
            q.b(0,0,(h-plinth)/2,2.397,2.397,h-plinth,SLATE)
            oasis.facilities(f,k,s)
        else:
            oasis.facilities(f,k,s)
    stats['counts'] = dict(counts)
    assert len(lamps)==counts['lamp']-3 and len(stats['wear'])==len(WEAR)
    return stats
