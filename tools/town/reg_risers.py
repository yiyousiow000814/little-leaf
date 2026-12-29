"""Stone steps, the old town retaining walls and cloud-city hand ropes."""
import json
from math import ceil, pi

import numpy as np
import shapely as sh

from mesh import Frame, rgb
import streets as st

SPLIT = {'星图阶','望云阶','纸鸢阶'}


def _profiles(D):
    return json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']


def prepare(D,topo):
    x0,y0,x1,y1 = topo.bounds
    for p in _profiles(D):
        if p['种类'] != 'steps':
            continue
        xyz = np.array(p['线形'])
        axis = sh.LineString(xyz[:,:2])
        a,b,c,d = axis.bounds
        sl = np.s_[max(int(b)-y0-5,0):int(d)-y0+6,max(int(a)-x0-5,0):int(c)-x0+6]
        y,x = np.mgrid[sl]
        pts = sh.points(x+x0,y+y0)
        distance = sh.distance(axis,pts)
        stations = np.r_[0,np.cumsum(np.linalg.norm(np.diff(xyz[:,:2],axis=0),axis=1))]
        step = np.interp(sh.line_locate_point(axis,pts),stations,xyz[:,2])
        weight = np.clip(p['宽']/2+1.9-distance,0,1)
        bed = topo._bed[sl]
        bed -= weight*np.maximum(0,bed-step+.14)


def _quad(a,b,c,d,col,key='Kerb',solid=False):
    if len(a):
        st._geometry(key,np.stack([a,b,c],1),col,solid)
        st._geometry(key,np.stack([a,c,d],1),col,solid)


def _walls(D,topo,counts):
    f = Frame(key='Kerb')
    lamp = Frame(key='PorchLight')
    for item in json.loads((D/'地图'/'街上的造型.json').read_bytes())['东西']:
        if item['名字']!='石阶边的矮墙':
            continue
        corners = np.array(item['边'])
        a,b = corners[[0,3]],corners[[1,2]]
        n = ceil(np.linalg.norm(a[0]-b[0])/1.12)
        points = np.linspace(a,b,n+1)
        centers = points.mean(axis=1)
        z = topo.road(*centers.T)+item['顶']
        for i in range(n):
            face = np.concatenate([points[i],points[i+1,::-1]])
            top = max(z[i:i+2])
            high = [(*xy,top) for xy in face]
            mid = [(*xy,top-.105) for xy in face]
            low = [(*xy,min(top-1.6,topo.ground(*xy)-.14)) for xy in face]
            f.q(*high,'c5bba7',True)
            for j in range(4):
                f.q(low[j-1],low[j],mid[j],mid[j-1],'a89d8a',True)
                f.q(mid[j-1],mid[j],high[j],high[j-1],'c0b19a')
            if i==n//2 and counts['step_walls']%3==1:
                x,y = face.mean(axis=0)
                q = f.sub(x,y,top)
                q.b(0,0,.032,.236,.236,.064,'655749')
                lamp.b(x,y,top+.192,.166,.166,.266,'ffcc7d')
                q.b(0,0,.35,.252,.252,.061,'5c554b')
                for u in (-.086,.086):
                    for v in (-.086,.086):
                        q.b(u,v,.19,.019,.019,.29,'574f46')
                counts['wall_lamps']+=1
        counts['step_walls']+=1


def _ropes(points,valid,counts):
    # Openings in the rail match driveways and road crossings exactly.
    f = Frame(key='Timber')
    metal = Frame(key='Metal')
    runs = np.flatnonzero(np.diff(np.r_[False,valid,False])).reshape(-1,2)
    for start,end in runs:
        segment = points[start:end+1]
        length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(segment,axis=0),axis=1))]
        if length[-1]<1.25:
            continue
        spans = np.linspace(0,length[-1],ceil(length[-1]/2.45)+1)
        posts = np.column_stack([np.interp(spans,length,c) for c in segment.T])
        for i,p in enumerate(posts):
            f.rod(p-[0,0,.23],p+[0,0,.88],.053,'795e4a',.045,7,True)
            f.rod(p+[0,0,.765],p+[0,0,.834],.056,'d1b88b',n=8)
            if not i:
                continue
            rope = np.linspace(posts[i-1],p,5)
            rope[:,2]+=[.805,.738,.716,.738,.805]
            for u,v in zip(rope,rope[1:]):
                f.rod(u,v,.022,'ac8556',n=5)
            if i%4==1:
                q = metal.sub(*rope[2])
                q.rod((0,0,0),(0,0,-.09),.009,'836247',n=5)
                q.rod((0,0,-.086),(0,0,-.162),.032,'d69844',.068,9)
                q.rod((0,0,-.164),(0,0,-.171),.064,'77533c',n=9)
                q.ball(0,0,-.183,.018,'b5824d')
                counts['rope_bells']+=1
                counts.setdefault('bell_points',[]).append(np.round(rope[2],3).tolist())
        counts['rope_posts']+=len(posts)


def _stair(axis,lo,hi,topo,keep,width,offset,special,counts,old=False,base=None):
    lo,hi = max(lo,0),min(hi,axis.length)
    if hi-lo<.25:
        return 0
    dist = np.linspace(lo,hi,ceil((hi-lo)*3)+1)
    xyz = sh.get_coordinates(sh.line_interpolate_point(axis,dist),include_z=True)
    # Follow vertical travel rather than horizontal distance alone so that
    # steep flights have short treads while flat sections become landings.
    progress = np.r_[0,np.cumsum(np.maximum(abs(np.diff(xyz[:,2]))/.152,np.diff(dist)/1.36))]
    n = 324 if old else ceil(progress[-1])
    s = np.interp(np.linspace(0,progress[-1],n+1),progress,dist)
    line = sh.get_coordinates(sh.line_interpolate_point(axis,s),include_z=True)
    d = np.gradient(line[:,:2],axis=0)
    normal = d[:,::-1]*[-1,1]/np.maximum(.001,np.linalg.norm(d,axis=1))[:,None]
    left = line[:,:2]+normal*(offset-width/2)
    right = line[:,:2]+normal*(offset+width/2)
    mid = (left+right)/2
    ok = keep((mid[1:]+mid[:-1])*.5)
    if not ok.any():
        return 0
    edge = np.linspace(left,right,5)
    if base is None:
        z = np.maximum(line[:,2],topo.ground(*edge.reshape(-1,2).T).reshape(5,-1).max(0))
    else:
        xy = edge.reshape(-1,2).T
        z = np.maximum(base(*xy),topo.ground(*xy)).reshape(5,-1).max(0)
    level = np.maximum(z[1:],z[:-1])+.032
    def surf(x):
        return np.column_stack([x[ok],level[ok]])
    a,b,c,d = surf(left[:-1]),surf(right[:-1]),surf(right[1:]),surf(left[1:])
    colours = np.array([rgb(t) for t in ('c8bdab','d7cdb8','cbbfa9')])
    if special=='snow':
        colours = np.array([rgb(t) for t in ('c6cacc','d2d7d8','d9dbdc')])
    if special=='cloud':
        colours = np.array([rgb(t) for t in ('c1beb5','d1cdc0','bebdb8')])
    seq = np.arange(n)[ok]
    _quad(a,b,c,d,colours[seq%3],'Paving',True)
    drop = [0,0,.83]
    for u,v in ((a,b),(b,c),(c,d),(d,a)):
        _quad(u,v,v-drop,u-drop,'928b80')
    lip = .073 if not old else np.where((seq%3==2)[:,None],.089,.026)
    ds = (d-a)/np.maximum(.001,np.linalg.norm(d-a,axis=1))[:,None]
    _quad(a+[0,0,.005],b+[0,0,.005],b+ds*lip+[0,0,.005],a+ds*lip+[0,0,.005],'eee5d0')
    if special=='cloud':
        if offset<=0:
            posts = np.column_stack([left+normal*.13,z+.045])
            _ropes(posts,ok,counts)
        if offset>=0:
            r = np.column_stack([right-normal*.1,z+.055])
            for k,col in ((.105,'b4ad9c'),(.064,'706f67')):
                out = r + np.column_stack([normal*k,np.zeros(len(r))])
                inn = 2*r-out
                h = [0,0,.008 if k<.08 else 0]
                _quad(out[:-1][ok]+h,out[1:][ok]+h,inn[1:][ok]+h,inn[:-1][ok]+h,col)
            counts['gutter_m']+=round(np.diff(s)[ok].sum(),2)
    return int(ok.sum())


def _snow_bridges(D,topo,tracks,counts):
    # The bridge polygons finish several metres above the ravines. Extend
    # the timber landings to the two banks without filling the stream bed.
    from shapely.ops import substring
    f = Frame(key='Timber')
    wood = ['a57855','b48864','a98061','bd8c62']
    masks = []
    for row in st._read(D,'桥和隧道'):
        p = row['properties']
        if p.get('on')!='road' or p['kind']!='bridge':
            continue
        span = sh.geometry.shape(row['geometry'])
        path = min(tracks,key=span.centroid.distance)
        if path.distance(span.centroid)>1:
            continue
        a,b = sorted(path.project(sh.Point(t)) for t in (span.coords[0],span.coords[-1]))
        steep = abs(topo.road(*span.coords[0])-topo.road(*span.coords[-1]))>4
        lo,hi = (a-5.58,b+7.6) if steep else (a-7.4,b+8.6)
        masks.append(substring(path,lo+.12,hi-.12).buffer(2.,cap_style='flat'))
        s = np.linspace(lo,hi,ceil((hi-lo)/(.186 if steep else .375))+1)
        xy = sh.get_coordinates(sh.line_interpolate_point(path,s))
        v = np.gradient(xy,axis=0)
        side = v[:,::-1]*[-1,1]/np.linalg.norm(v,axis=1)[:,None]
        left,right = xy+side*1.49,xy-side*1.49
        z = topo.road(*xy.T)
        h = np.maximum(z[:-1],z[1:])+.036
        def at(edge,start):
            return np.column_stack([edge[start:start+len(h)],h])
        l,r,t,u = at(left,0),at(right,0),at(right,1),at(left,1)
        seq = np.arange(len(h))
        _quad(l,r,t,u,np.array([rgb(c) for c in wood])[seq%4],'Timber',True)
        for a0,b0 in ((l,r),(r,t),(t,u),(u,l)):
            _quad(a0,b0,b0-[0,0,.272],a0-[0,0,.272],'805d46','Timber')
        _quad(u-[0,0,.272],t-[0,0,.272],r-[0,0,.272],l-[0,0,.272],'614432','Timber')
        # Joists and cross-braced timber piles continue below the landing.
        for start,end in ((lo,a),(a,b),(b,hi)):
            ids = np.searchsorted(s,np.linspace(start,end,ceil((end-start)/2.28)+1))
            last = None
            for i in ids:
                i = min(i,len(s)-1)
                pts = [np.r_[xy[i]+side[i]*k,z[i]] for k in (-1.24,1.24)]
                if last is not None:
                    for q,w in zip(last,pts):
                        f.rod(q-[0,0,.202],w-[0,0,.202],.124,'684735',n=6)
                        if start!=a:
                            for hh in (.512,.993):
                                f.rod(q+[0,0,hh],w+[0,0,hh],.055,'906548',n=6)
                last = pts
                if i==ids[-1] and end!=hi:
                    continue
                bases = []
                for q in pts:
                    base = np.r_[q[:2],min(topo.ground(*q[:2])-.4,q[2]-.5)]
                    bases.append(base)
                    f.rod(base,q+[0,0,1.056 if start!=a else -.21],.119,'755239',n=7)
                if z[i]-max(v[2] for v in bases)>1.72:
                    for q,w in zip(bases,pts[::-1]):
                        f.rod(q+[0,0,.35],w-[0,0,.26],.079,'906346',n=6)
        counts['timber_treads']+=len(h)
    return sh.union_all(masks)


def build(D,topo,areas,occupied,walk,counts):
    bounds = sh.box(*topo.bounds)
    tracks = []
    axes = []
    for f in st._read(D,'道路'):
        p = f['properties']
        if p['kind'] in ('trail','track'):
            g = sh.geometry.shape(f['geometry'])
            axes.append(g)
            tracks.append(g.buffer(p['width']/2,quad_segs=4).intersection(bounds))
            counts[p['kind']]+=1
    if tracks:
        dirt = sh.union_all(tracks).difference(occupied)
        if D.name=='雪山村庄':
            dirt = dirt.difference(_snow_bridges(D,topo,axes,counts))
            if hasattr(topo,'cliff'):
                from shapely.ops import substring
                axis=sh.LineString(_profiles(D)[43]['线形'])
                dirt=dirt.difference(substring(axis,213.1,282.1).buffer(2.55,cap_style='flat'))
        col = {'雪山村庄':'dce2e6','茶坡':'bd8764'}.get(D.name,'ba9f7a')
        st._geometry('SandRoad',st._surfaced(dirt,1.35,topo.road,topo),col,True)
        counts['dirt_m2'] = round(dirt.area,2)
    if D.name=='雾泉乡':
        from _onsen_walk import walkways
        walkways(topo,occupied,walk,counts)
    cloud = D.name=='云端城市'
    special = 'cloud' if cloud else 'snow' if D.name=='雪山村庄' else ''
    cuts = sh.union_all([g.buffer(.25) for p,g in topo.plots if p['kind'].startswith('dv')])
    sh.prepare(cuts)
    sh.prepare(occupied)
    walk_area = areas['人行道石板']
    sh.prepare(walk_area)
    def inside(xy):
        return sh.contains_xy(bounds,*xy.T)
    def full(xy):
        return inside(xy)&~sh.contains_xy(occupied,*xy.T)
    def side(xy):
        ok=inside(xy)&sh.contains_xy(walk_area,*xy.T)&~sh.contains_xy(cuts,*xy.T)
        if D.name=='雪山村庄' and hasattr(topo,'sheepfold'):
            f=topo.sheepfold
            x,y=xy[:,0]-f.x,xy[:,1]-f.y
            # Keep the swept door landing free of the old street-side steps.
            ok &= (np.abs(x*f.c+y*f.s)>1.57)|(np.abs(y*f.c-x*f.s-4.78)>1.5)
        return ok
    totals = {}
    from path_stairs import apply
    revised=apply(D,topo,counts)
    for idx, p in enumerate(_profiles(D)):
        if idx in revised:continue
        if D.name=='雪山村庄' and idx in getattr(topo,'special_steps',{}):continue
        if D.name=='雾泉乡' and idx in (3,13):
            continue
        name = p['名字']
        axis = sh.LineString(p['线形'])
        width = p['宽']
        if p['种类']=='steps':
            old = name=='一百零八级'
            lo = 0
            if old:
                where = np.arange(0,axis.length,.12)
                outside = full(sh.get_coordinates(sh.line_interpolate_point(axis,where)))
                lo = where[np.flatnonzero(outside)[0]]
            n = _stair(axis,lo,axis.length,topo,full,width,0,special if name else '',counts,old)
            if old:
                _walls(D,topo,counts)
                counts['stone_groups'] = n//3
        elif name in SPLIT:
            n = sum(_stair(axis,0,axis.length,topo,side,1.82,sign*3.12,special,counts,base=walk)
                    for sign in (-1,1))
        else:
            n = 0
            for lo,hi in p['台阶']:
                if D.name=='雪山村庄' and idx==43 and hasattr(topo,'cliff') and 210<=lo<=280:
                    hi=min(hi,213.1)
                    if lo>=hi:continue
                if p['种类']=='lane' and p.get('人行道宽',0)>1:
                    for sign in (-1,1):
                        n += _stair(axis,lo,hi,topo,side,1.05,sign*(width/2+.68),'',counts,base=walk)
                elif p['种类'] not in ('main','hw','street'):
                    n += _stair(axis,lo,hi,topo,inside,width*.87,0,'',counts,base=topo.road)
                counts['stair_runs']+=1
        if n:
            counts['treads']+=n
            if name:
                totals[name]=totals.get(name,0)+n
    counts['named_stairs'] = totals
