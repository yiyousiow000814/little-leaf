"""Station decks, mapped railway profiles, pedestrian and road bridges."""
from functools import lru_cache
from math import pi, sin, cos, ceil, hypot, atan2
import json

import numpy as np
import shapely as sh
from shapely.ops import substring
from mesh import Frame
from town_traffic import (features, slab, panel, ribbon, pier, run, stair, WOOD, STONE,
                          STEEL, STRAW, IRON, GLASS, GOLD, RED, SIGNS)
from oasis_transit import arch

DATUM = dict(雾泉乡=81.80,千层湾=29.45,鹿鸣原=33.,长桥镇=15.92,旧城区=88.93,雪山村庄=256.37,森林小镇=76.58,青榄村=43.63,
             海门村=19.93,鹭湾村=16.13,风草村=19.52,白鹤城=21.48,樱花小镇=46.40,灯河港=13.70)


@lru_cache(maxsize=12)
def decks(D):
    if D.name not in DATUM:
        return []
    return [g for p,g in features(D,'地块') if p['kind']=='platform' and (D.name!='长桥镇' or g.centroid.y<7590)]


def deck_z(D,topo,x,y):
    if decks(D) and any(sh.intersects_xy(g,x,y) for g in decks(D)):
        return DATUM[D.name]
    return topo.z(x,y)


def platform(D,topo):
    f = Frame(key='station')
    for poly in decks(D):
        h = DATUM[D.name]
        if D.name=='灯河港' and poly.centroid.x<24470:
            from _reg_bridge_spring import station_steps
            poly=station_steps(f,poly,h)
        f.flat(poly,h,'d1bfa8',True)
        points = list(poly.exterior.coords)
        for a,b in zip(points,points[1:]):
            edge = sh.LineString([a,b])
            xy = list(edge.coords)
            length = edge.length
            if length<.01:
                continue
            x,y = xy[0]
            dx,dy = xy[1][0]-x,xy[1][1]-y
            q = Frame(x,y,h,atan2(dy,dx),'station')
            width = .284 if poly.exterior.is_ccw else -.284
            if length>13:
                for i in range(ceil(length/2.2)):
                    a = length/ceil(length/2.2)
                    slab(q,(i+.5)*a,width/2,.012,a-.018,abs(width),'e6b857')
                    for t in (.124,.447,.783):
                        slab(q,(i+t)*a,width/2,.019,.072,.218,'9d7045')
            s = np.linspace(0,length,ceil(length/2.37)+1)
            for a,b in zip(s,s[1:]):
                def base(t):
                    return t,0,min(-.696,topo.ground(*q.at(t,0)[:2])-h-.29)
                q.q((a,0,0),(b,0,0),base(b),base(a),'857d72',True)
                q.q((a,.009,.007),(b,.009,.007),(b,-.011,-.143),(a,-.011,-.143),STRAW)


def walkway(p,topo,objects,D):
    vs = p['parts'][0]
    station = vs['roof']=='gable'
    w,d = vs['w'],vs['d']
    a = vs['angle']
    if station:
        w,d = d,w
        a += pi/2
    x,y = vs['x'],vs['y']
    h = DATUM[D.name]+5.493 if station else topo.road(x,y)+6.109
    f = Frame(x,y,h,a,'station')
    f.b(0,0,-.209,w,d,.418,STONE,True)
    openings = {-1:[],1:[]}
    def local(x,y):
        dx,dy = x-f.x,y-f.y
        return f.c*dx+f.s*dy,f.c*dy-f.s*dx
    if station:
        for poly in decks(D):
            pts = sh.get_coordinates(poly.intersection(sh.LineString([f.at(-w/2,0)[:2],f.at(w/2,0)[:2]])))
            if len(pts)<2:
                continue
            t = float(np.clip(local(*pts.mean(axis=0))[0],-w/2+1.47,w/2-1.47))
            left = poly.covers(sh.Point(*f.at(t,-14)[:2]))
            side = -1 if left else 1
            openings[side].append(t)
            for j in SIGNS:
                f.b(t+j*.976,0,-2.78,.471,.874,5.575,'988b79',True)
            stair(f.sub(t,side*(d/2+4.856),-5.493,pi if side==1 else 0),9.712,2.465,5.493)
        if D.name=='樱花小镇':
            from _reg_bridge_spring import copper
            copper(f,w,d/2+.131,2.622,.782)
        for side in SIGNS:
            for t in np.linspace(-w/2+.082,w/2-.082,ceil(w/4)+1):
                if not any(abs(t-o)<1.232 for o in openings[side]):
                    f.b(t,side*(d/2-.099),1.324,.131,.117,2.938,WOOD)
            f.b(0,side*(d/2-.1),2.597,w,.15,.191,WOOD)
            if D.name=='樱花小镇':
                continue
            f.q((-w/2,0,3.438),(w/2,0,3.438),(w/2,side*(d/2+.131),2.622),
                (-w/2,side*(d/2+.131),2.622),'885f44' if D.name=='森林小镇' else '556867')
    else:
        for j in SIGNS:
            xx,yy = f.at(j*(w/2-2.065),0)[:2]
            z = topo.ground(xx,yy)-h-.437
            f.b(j*(w/2-2.065),0,z/2,.855,1.21,-z,STONE,True)
        for obj,g in objects:
            if obj['kind'] not in ('fblift','fbstair'):
                continue
            x1,y1 = g.coords[0]
            t,b = local(x1,y1)
            if abs(t)>w/2+1 or abs(b)>11:
                continue
            side = 1 if b>0 else -1
            openings[side].append(t)
            if obj['kind']=='fblift':
                base = topo.z(x1,y1)
                q = Frame(x1,y1,base,a if side<0 else a+pi,'station')
                z = h-base
                q.b(0,0,(z+2.43)/2,2.46,2.42,z+2.976,'a8b8b4',True)
                q.b(0,0,z+2.767,2.768,2.746,.239,STRAW)
                for j in SIGNS:
                    for dh,sgn in ((0,-1),(z,1)):
                        panel(q,j*.423,sgn*1.215,dh+1.113,.832,2.226,STEEL)
                    q.b(j*1.235,0,z/2+.959,.036,1.562,z+1.031,GLASS)
            else:
                length = 2*(abs(b)-d/2)
                base = topo.z(*f.at(t,side*(d/2+length))[:2])
                stair(f.sub(t,b,base-h,pi if side>0 else 0),length,2.317,h-base)
    for side in SIGNS:
        f.b(side*(w/2-.047),0,.544,.095,d,1.089,'a7aca6')
        f.b(0,side*d/2,-.213,w,.068,.306,STRAW)
        cuts = [-w/2]+[x+v for x in sorted(openings[side]) for v in (-1.227,1.227)]+[w/2]
        for u,v in zip(cuts[::2],cuts[1::2]):
            if v-u<.03:
                continue
            for z in (.209,.717,1.087):
                f.b((u+v)/2,side*(d/2-.042),z,v-u,.073,.073,IRON)
            for t in np.linspace(u,v,ceil((v-u)/1.127)+1):
                f.b(t,side*(d/2-.042),.518,.079,.079,1.097,STEEL)


def gorge_height(y):
    # The source trail profile samples the ravine bottom. Carry the planks
    # between the abutments at the two cliff shoulders instead.
    t = (6813.5-y)/76.4
    return 193.49-5.31*t-4.8*t*(1-t)


def gorge_path(topo):
    x0,y0,*_ = topo.bounds
    y,x = np.mgrid[6735:6816,15164:15174]
    ij = y-y0,x-x0
    axis = np.interp(y,[6737.1,6742.2,6809.4,6813.5],[15168.9,15169.4,15168.4,15167.4])
    # The shared road sampler also filled the ground under the trail, making
    # an 80 m tall artificial wall. Keep only the deck in that layer.
    dem = topo._expand(topo._image('高度图_16位.png'))
    canyon = dem[ij]
    floor = np.minimum(topo._bed[ij],canyon)
    restore = topo._fade(abs(x-axis),3.73,4.55)*topo._fade(abs(y-6775.3),31.5,34.)
    for field in (topo._bed,topo._road,topo._surface):
        field[ij] += (floor-field[ij])*restore
    weight = topo._fade(abs(x-axis),2.22,3.49)*topo._fade(abs(y-6775.3),37.8,40.1)
    for field in (topo._road,topo._surface):
        field[ij] += (gorge_height(y)-field[ij])*weight
    # The highway crosses the same gorge further west. Keep its measured
    # grade and remove the replicated road embankment below the concrete span.
    axis = sh.LineString([(14982.4,6722.7),(15005.6,6670.4),(15011.8,6650.6)])
    y,x = np.mgrid[6638:6736,14969:15025]
    ij = y-y0,x-x0
    samples = sh.points(x,y)
    offset = sh.distance(axis,samples)
    along = sh.line_locate_point(axis,samples)
    weight = topo._fade(offset,9.81,12.24)*(1-topo._fade(np.minimum(along,axis.length-along),.04,3.22))
    topo._bed[ij] -= np.maximum(topo._bed[ij]-dem[ij],0)*weight


def bridges(D,topo):
    if D.name in ('樱花小镇','灯河港'):
        from _reg_bridge_spring import bridges as spring_bridges
        return spring_bridges(D,topo)
    if D.name in ('枫林城','白鹤城'):
        from _reg_bridge_cities import bridges as urban
        return urban(D,topo)
    if not (D/'地图/桥和隧道.geojson').exists():
        return 0
    roads = json.loads((D/'地图/道路高度.json').read_bytes())['道路']
    lines = [(sh.LineString(np.asarray(r['线形'])[:,:2]),r) for r in roads if len(r['线形'])>1]
    deck = Frame(key='traffic')
    count = 0
    for p,g in features(D,'桥和隧道'):
        if p['on']!='road' or p['kind']!='bridge' or g.length<.1:
            continue
        r = min(lines,key=lambda pair:pair[0].distance(g.centroid))[1]
        trail = r['种类'] in ('trail','track','path')
        rope = trail and D.name=='红岩村'
        if rope:
            g = sh.LineString([(15167.4,6813.5),*g.coords,(15168.9,6737.1)])
        w = r['宽']/2 + r['人行道宽']
        h = .12 if r['人行道宽'] else 0.
        s,x,y,theta = run(g,1.653 if trail else 2.456)
        steps = [Frame(xx,yy,topo.road(xx,yy),a,'traffic') for xx,yy,a in zip(x,y,theta)]
        if D.name=='雾泉乡' and r.get('名字') in ('红栏桥','汤桥'):
            __import__('_reg_onsen').bridge(steps,w,r['名字']=='红栏桥',topo)
            count+=1
            continue
        if rope:
            for q in steps:
                q.h = gorge_height(q.y)
        for i,(u,v) in enumerate(zip(steps,steps[1:])):
            colour = WOOD if trail else 'b5a99a'
            low = -.263 if trail else -.635
            ribbon(deck,u,v,-w,w,-.039,-.039,colour,True)
            if rope:
                for j in range(5):
                    def plank(t,side):
                        return tuple((1-t)*a+t*b for a,b in zip(u.at(0,w*side,0),v.at(0,w*side,0)))
                    a,b = j*.2+.005,(j+1)*.2-.005
                    deck.q(plank(a,-1),plank(a,1),plank(b,1),plank(b,-1),
                           ('b68051','ad754a','c19363','b07954','9d643f')[(j+i)%5])
            ribbon(deck,u,v,-w,w,low,low,'776c56')
            for j in SIGNS:
                t = j*w
                ribbon(deck,u,v,t,t,low,h-.017,colour)
                if rope:
                    def cable(k):
                        return 1.139+4.873*(2*s[k]/s[-1]-1)**2
                    deck.rod(u.at(0,t,cable(i)),v.at(0,t,cable(i+1)),.081,IRON,n=6)
                    u.rod((0,t,0),(0,t,cable(i)),.04,IRON,n=4)
                else:
                    u.b(0,t,h+.392,.154,.158,1.171,colour,True)
                    ribbon(deck,u,v,t,t,h+.31,h+.425,IRON)
                for z in (.587,1.004):
                    deck.rod(u.at(0,t,h+z),v.at(0,t,h+z),.056,colour if trail else IRON,n=5)
            if not rope and i%5==2 and 4<s[i]<s[-1]-4:
                base = topo.ground(u.x,u.y)
                if D.name=='红岩村':
                    if i%10==2:
                        continue
                    height = u.h-base
                    for j in SIGNS:
                        bottom = min(topo.ground(*u.at(dx,j*w*.63+dy)[:2])
                                     for dx in (-1.29,1.29) for dy in (-1.112,1.112))
                        depth = u.h-min(bottom,base)-.037
                        u.b(0,j*w*.63,-depth/2-.42,2.579,2.221,depth,'978678',True)
                    for level in np.arange(2.,height,16.):
                        u.b(0,0,-level,3.051,1.82*w,1.927,'958677')
                    u.b(0,0,-1.1,3.171,2*w,1.227,'a79a86')
                else:
                    pier(u,w,base)
        if D.name in ('雪笠村','雾泉乡'):
            for j in SIGNS:
                steps[-1].b(0,j*w,h+.392,.154,.158,1.171,colour,True)
        if rope:
            for u in (steps[0],steps[-1]):
                for j in SIGNS:
                    u.b(0,j*w,2.763,.416,.391,7.124,WOOD,True)
                u.b(0,0,6.126,.507,w*2+.842,.409,WOOD)
        count += 1
    return count


def profiles(D,topo):
    """Follow the plan survey, interpolating independent longitudinal profiles."""
    if not (D/'地图/铁路高度.json').exists():
        return
    lines = features(D,'铁路')
    specs = json.loads((D/'地图/铁路高度.json').read_bytes())['铁路分段']
    area = sh.box(*topo.bounds)
    sides = []
    for r in specs:
        if r['线'] in ('待避线','铜栗停车线','森林停车场','枫林货场','眠风车辆段','灯河货港'):
            if not sides or sides[-1][-1]['线形'][-1]!=r['线形'][0]:
                sides.append([])
            sides[-1].append(r)
    if D.name=='长桥镇':
        # The survey contains one extra short switch per depot. Match by
        # its buffer stop instead of shifting all subsequent siding profiles.
        for r in specs:
            if r['线'] in ('长桥停车场','长桥货场'):
                if not sides or sides[-1][-1]['线形'][-1]!=r['线形'][0]:
                    sides.append([])
                sides[-1].append(r)
    for p,axis in lines:
        name = p.get('name','')
        if name:
            rows = [r for r in specs if r['线']==name]
        elif sides:
            if D.name=='长桥镇':
                end=sh.Point(axis.coords[-1])
                rows=sides.pop(min(range(len(sides)),key=lambda i:end.distance(sh.Point(sides[i][-1]['线形'][-1][:2]))))
            else:
                rows = sides.pop(0)
        else:
            continue
        if not rows:
            continue
        # The Forest south ring and the Xiaoye trunk share a double track;
        # in the Old Quarter the legacy branch merges onto the south ring.
        if D.name=='森林小镇' and name=='横贯线':
            axis = substring(axis,axis.project(sh.Point(3988,7756)),axis.length)
        if D.name=='旧城区' and name=='旧城线':
            axis = substring(axis,0,axis.project(sh.Point(9701,9904)))
        xy = np.asarray(axis.coords)
        ds = np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))]
        profile = np.array([v for r in rows for v in r['线形']])
        ss = sh.line_locate_point(axis,sh.points(profile[:,:2]))
        if D.name=='长桥镇' and name=='眠风环线' and axis.is_closed:
            ss[-1]=axis.length
        unique = np.unique(np.clip(ss,0,axis.length))
        zz = np.array([profile[np.where(ss==t)[0][np.argmin(np.linalg.norm(
            profile[ss==t,:2]-np.array(axis.interpolate(t).coords[0]),axis=1))],2] for t in unique])
        if len(unique)<2:
            continue
        if D.name=='灯河港' and not name:
            # The two freight dockets give the same switch coordinates. The
            # drawn sidings diverge at separate switches on the curve.
            trunk = next(g for p,g in lines if p.get('name')=='灯河货港支线')
            trunk_xyz = np.array(next(r['线形'] for r in specs if r['线']=='灯河货港支线'))
            chain = sh.line_locate_point(trunk,sh.points(trunk_xyz[:,:2]))
            end = np.interp(trunk.project(sh.Point(xy[-1])),chain,trunk_xyz[:,2])
            unique = np.array([0.,axis.length])
            zz = np.array([zz[0],end])
        cut = axis.intersection(area)
        if cut.is_empty:
            continue
        # Closed loops can leave the extract and re-enter at the origin.
        # Clip each arc separately, keeping the final metre at chainage L.
        arcs=sh.get_parts(cut) if D.name=='长桥镇' and axis.is_closed else [cut]
        for arc in arcs:
            clip=sh.line_locate_point(axis,sh.points(sh.get_coordinates(arc)))
            if D.name=='长桥镇' and axis.is_closed and max(clip)>axis.length*.5:
                clip[clip==0]=axis.length
            lo,hi = max(min(clip),min(unique)),min(max(clip),max(unique))
            if hi-lo<1.:
                continue
            s = np.linspace(lo,hi,ceil((hi-lo)/2.221)+1)
            x,y = np.interp(s,ds,xy[:,0]),np.interp(s,ds,xy[:,1])
            h = np.interp(s,unique,zz)
            angle = np.unwrap(np.arctan2(np.gradient(y),np.gradient(x)))
            layer = np.zeros_like(s)
            double = rows[0]['股道']=='双线'
            for r in rows:
                u,v = (axis.project(sh.Point(*pt[:2])) for pt in (r['线形'][0],r['线形'][-1]))
                if D.name=='长桥镇' and axis.is_closed and v==0 and u>0:v=axis.length
                layer[(s>=min(u,v))&(s<=max(u,v))] = r['图层']
            if D.name=='枫林城':
                # The station concourse and tracks sit under the department store;
                # the plan explicitly marks all four through tracks as tunnels.
                if rows[0]['线'] in ('待避线','眠风环线'):
                    layer[(x>=24684)&(x<=25037.3)] = -1
                if double:
                    layer[(x>=24343.5)&(x<=24375.4)] = 1
            elif D.name=='白鹤城' and double:
                layer[(y>=12186.6)&(y<=12212.5)] = 1
                layer[y>12630.5] = 1
            if double and D.name in ('樱花小镇','灯河港'):
                from _reg_bridge_spring import station_profile
                station_profile(D,x,y,h,layer)
            if D.name=='鹿鸣原':
                h+=(32.5-h)*topo._fade(abs(y-9310),53.,172.)
            yield s,x,y,h,angle,layer,double


def cut(D,topo):
    """Expose the lower route where two independent corridors intersect.

    Work in small raster neighbourhoods of the rail heads, keeping surveyed
    roads at their own grade. Leave the hill intact between tunnel portals.
    """
    if D.name=='红岩村':
        gorge_path(topo)
    if D.name in ('枫林城','白鹤城'):
        from _reg_bridge_cities import grade
        grade(D,topo)
    if D.name in ('樱花小镇','灯河港'):
        from _reg_bridge_spring import grade
        grade(D,topo,decks(D),DATUM[D.name])
    if D.name not in ('雾泉乡','旧城区','森林小镇','雪山村庄','半山驿','风沙驿','枫林城','白鹤城','樱花小镇','灯河港','长桥镇','鹿鸣原','千层湾'):
        return
    x0,y0,x1,y1 = topo.bounds
    delta = np.zeros_like(topo._bed)
    for s,x,y,h,angle,layer,double in profiles(D,topo):
        reach = 3.23 if double else 2.01
        stations = np.linspace(s[0],s[-1],ceil((s[-1]-s[0])/.53)+1)
        keep = np.interp(stations,s,layer)>-.12
        xx,yy,zz = (np.interp(stations[keep],s,v) for v in (x,y,h))
        u,v = xx-x0,yy-y0
        for j in range(-7,8):
            b = np.clip(np.rint(v).astype(int)+j,0,y1-y0)
            for i in range(-7,8):
                a = np.clip(np.rint(u).astype(int)+i,0,x1-x0)
                amount = np.maximum(0.,topo._bed[b,a]-zz+.397)
                amount *= topo._fade(np.hypot(a-u,b-v),reach,reach+3.5)
                np.maximum.at(delta,(b,a),amount)
    unchanged = topo._surface==topo._bed
    topo._bed -= delta
    topo._surface[unchanged] = topo._bed[unchanged]


def tracks(D,topo,rng):
    from oasis_transit import portal
    if not (D/'地图/铁路高度.json').exists():
        return []
    crossings = json.loads((D/'地图/铁路高度.json').read_bytes())['铁路和道路交叉']
    positions = [(p['x'],p['y']) for p in crossings]
    plain = [(p['x'],p['y']) for p in crossings if '平交' in p['方式']]
    deck = Frame(key='rail')
    routes = []
    for s,x,y,h,angle,layer,double in profiles(D,topo):
        route = sh.LineString(np.column_stack((x,y)))
        routes.append((route,s-s[0],h))
        frames = [Frame(u,v,z,t,'rail') for u,v,z,t in zip(x,y,h,angle)]
        off = (-1.42,1.42) if double else (0.,)
        w = 2.596 if double else 1.573
        for i,(u,v) in enumerate(zip(frames,frames[1:])):
            if (layer[i]<0)!=(layer[i+1]<0):
                points = np.column_stack((x[i:i+2],y[i:i+2],h[i:i+2]))
                if D.name=='枫林城':
                    # There is only 4.6 m between two of the western sidings.
                    # Their individual arches must fit inside that spacing.
                    q = v if layer[i]<0 else u
                    portal_frame = q.sub(0,0,0,pi/2 if layer[i]<0 else -pi/2)
                    width = 6.91 if double else 3.644
                    rise = 2.287 if double else 1.926
                    arch(portal_frame,-.238,width,3.204,rise,'887d76',.351,1.935)
                    panel(portal_frame,0,1.55,1.451,width+.048,3.539,'2f3538')
                    for j in range(16):
                        def rim(t):
                            return (width/2+.025)*cos(t*pi/16),1.55,3.204+(rise+.029)*sin(t*pi/16)
                        portal_frame.tri((0,1.55,3.204),rim(j),rim(j+1),'2f3538')
                    continue
                portal(points,layer[i]<0)
            if layer[i]<0 and layer[i+1]<0:
                continue
            near = any(hypot(u.x-a,u.y-b)<5.673 for a,b in plain)
            high = layer[i]>0 and not near
            ribbon(deck,u,v,-w,w,-.194,-.194,'8c8478',True)
            if high:
                ribbon(deck,u,v,-w,w,-.847,-.847,'817764')
                if i%7==3 and not any(hypot(u.x-a,u.y-b)<10.94 for a,b in positions):
                    pier(u,w,topo.ground(u.x,u.y))
            for j in SIGNS:
                if high:
                    ribbon(deck,u,v,w*j,w*j,-.854,-.114,'687775')
                    ribbon(deck,u,v,w*j,w*j,-.386,-.287,'a4b5a5')
                elif not near:
                    def toe(f):
                        xx,yy,hh = f.at(0,(w+.382)*j,-.378)
                        return xx,yy,min(hh,topo.ground(xx,yy)-.115)
                    deck.q(u.at(0,w*j,-.194),v.at(0,w*j,-.194),toe(v),toe(u),'80705f')
                for t in off:
                    k = t+j*.718
                    ribbon(deck,u,v,k-.051,k+.051,.021,.021,'b9c3be')
                    ribbon(deck,u,v,k,k,-.148,.022,IRON)
        marks = np.arange(s[0]+.32,s[-1],.695)
        for xx,yy,hh,a,q in zip(*(np.interp(marks,s,v) for v in (x,y,h,angle,layer))):
            if q<-.55:
                continue
            f = Frame(xx,yy,hh,a,'rail')
            for t in off:
                slab(f,0,t,-.129,.258,2.458,rng.choice(('73624f','72574a','755347')))
    return routes


def train(f,routes):
    line,s,h = min(routes,key=lambda r:r[0].distance(sh.Point(f.x,f.y)))
    def level(x):
        t = line.project(sh.Point(*f.at(x,0)[:2]))
        return np.interp(t,s,h)
    slope = (level(8)-level(-8))/16
    class Coach(Frame):
        def at(self,x,y,z=0):
            return super().at(x,y,z+slope*x)
    f = Coach(f.x,f.y,level(0),f.a,'rail')
    f.b(0,0,1.361,19.22,2.841,1.44,'81463b',True)
    f.b(0,0,2.648,19.18,2.812,1.21,GLASS,True)
    f.b(0,0,3.382,19.34,2.932,.275,STRAW)
    f.b(0,0,3.581,18.866,2.515,.198,STONE)
    for j in SIGNS:
        f.b(0,j*1.421,2.048,19.197,.055,.181,GOLD)
        for i in range(14):
            f.b((i-6.5)*1.437,j*1.409,2.675,.211,.06,1.185,STRAW)
        for u in SIGNS:
            x = u*7.082
            f.b(x,j*1.463,1.905,1.379,.065,2.634,STRAW)
            panel(f,x,j*1.503,2.611,.922,.841,GLASS)
            f.b(x,j*.684,.591,3.279,.298,.468,IRON)
            for t in SIGNS:
                f.rod((x+t*1.029,j*.573,.427),(x+t*1.029,j*.837,.427),.416,'323836',n=10)
