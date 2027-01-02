"""Continuous centreline grade shared by the outside road and terrain bakers."""
import json
from pathlib import Path
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree


def read(path):
    return json.loads(path.read_bytes())


def smooth(v):
    v = np.clip(v, 0., 1.)
    return v*v*(3.-2.*v)


def profile(road):
    xy = np.asarray(road['线形'], float)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy[:, :2], axis=0), axis=1))]
    return xy, s


def sample(line, s, distance):
    return np.column_stack([np.interp(distance, s, axis) for axis in line.T])


class Axes:
    """Project onto actual road segments, using nearby samples only as an index."""
    def __init__(self, data):
        rows = []
        for i, road in data:
            p, s = profile(road)
            if s[-1] <= .01:
                continue
            d = np.diff(s)
            valid = d > .0001
            segment = np.diff(p, axis=0)[valid]/d[valid,None]
            w = road['宽']/2 + road['人行道宽']
            row = np.column_stack([p[:-1][valid],segment,d[valid],s[:-1][valid],
                                   np.tile([w,i],(len(segment),1))])
            rows.append(row)
        self.row = np.vstack(rows)
        counts = np.ceil(self.row[:,6]/.8).astype(int)
        self.id = np.repeat(np.arange(len(counts)), counts)
        t = (np.arange(len(self.id))+counts[self.id]-np.cumsum(counts)[self.id]+.5)/counts[self.id]
        xy = self.row[self.id,:2]+self.row[self.id,3:5]*(self.row[self.id,6]*t)[:,None]
        self.tree = cKDTree(xy)
        self.clear = np.zeros(len(t))
        along = self.row[self.id,7]+self.row[self.id,6]*t
        source = self.row[self.id,9].astype(int)
        for i, road in data:
            for part in road['分段']:
                if part['位置'] != '地面':
                    a,b = np.searchsorted(source,[i,i+1])
                    gap = np.minimum(along[a:b]-part['起'],part['止']-along[a:b])
                    self.clear[a:b] = np.maximum(self.clear[a:b], smooth((gap-.45)/2.5))

    def nearest(self, xy):
        _, i = self.tree.query(xy)
        row = self.row[self.id[i]]
        dx,dy = xy[:,0]-row[:,0],xy[:,1]-row[:,1]
        t = np.clip(dx*row[:,3]+dy*row[:,4],0,row[:,6])
        dist = np.hypot(dx-row[:,3]*t,dy-row[:,4]*t)
        return row[:,2]+t*row[:,5], dist, row[:,8], self.clear[i]


def setup(d):
    global source, ground, side, road_xy, crossings, signal, exterior
    root=Path(d)/'城外'
    source=read(root/'全图'/'道路高度.json')['道路']
    walkers={'steps','ped','track','trail','path','alley'}
    ground=Axes([(i,q) for i,q in enumerate(source) if q['种类'] not in walkers])
    side=Axes([(i,q) for i,q in enumerate(source) if q['种类'] in walkers])
    survey=read(root/'全图'/'铁路高度.json')
    track=[sh.LineString(row['线形']) for row in survey['铁路分段'] if len(row['线形'])>=2]
    near=sh.STRtree(track)
    rows=[]
    for r in survey['铁路和道路交叉']:
        if '平交' not in r['方式']: continue
        pt=sh.Point(r['x'],r['y'])
        line=track[near.nearest(pt)]
        s=line.project(pt)
        p=line.interpolate(max(0,s-1))
        q=line.interpolate(min(line.length,s+1))
        u,v=(q.x-p.x)/p.distance(q),(q.y-p.y)/p.distance(q)
        rows.append((pt.x,pt.y,r['轨面高'],u,v))
    crossings=np.asarray(rows)
    signal=cKDTree(crossings[:,:2])
    global runout, deviation
    # The rail survey supersedes the linearly sampled centreline at a grade
    # crossing. Offset the approach over several car lengths so even the
    # 2.5 m survey discrepancy on the south loop does not create a step.
    deviation=project(crossings[:,:2])[0]-crossings[:,2]
    spaces=signal.query(crossings[:,:2],k=5)[0]
    clearance=np.where(spaces<12.,np.inf,spaces).min(axis=1)
    runout=np.clip(np.minimum(47.,clearance*.5),14.,47.)
    polys=[sh.geometry.shape(f['geometry']) for file in sorted((root/'格子').glob('*/路面.geojson'))
           for f in read(file)['features']]
    # Sample both sides near borders even if the nearest station is in a town.
    grid=sh.STRtree(polys)
    xy=np.vstack([sample(line,dist,np.linspace(0,dist[-1],1+int(np.ceil(dist[-1]/10))))[:,:2]
                  for line,dist in map(profile,source)])
    ids=np.unique(grid.query(sh.points(xy),predicate='dwithin',distance=2.)[0])
    global towns
    import re
    boxes=[]
    for file in Path(d).glob('*/地图/先看这里.md'):
        match=re.search(r'范围：x ([0-9]+) 到 ([0-9]+)，y ([0-9]+) 到 ([0-9]+)',file.read_text('utf8'))
        if match:
            x,X,y,Y=map(int,match.groups())
            boxes.append(sh.box(x,y,X,Y))
    assert len(boxes)==57
    towns=sh.union_all(boxes)
    sh.prepare(towns)
    trail=np.vstack([sample(line,dist,np.linspace(0,dist[-1],1+int(np.ceil(dist[-1]/10))))[:,:2]
                    for line,dist in map(profile,(q for q in source if q['种类'] in ('track','trail','steps')))])
    road_xy=np.vstack([xy[ids],trail[~sh.intersects_xy(towns,*trail.T)]])
    # Include outer vertices of large plazas, service roads and roundabouts.
    rim=sh.get_coordinates(sh.segmentize(polys,10.))
    rim=rim[cKDTree(road_xy).query(rim)[0]>8.]
    road_xy=np.vstack([road_xy,rim])
    exterior=cKDTree(road_xy)
    build_grade(polys)
    return road_xy


def roads():
    return road_xy


def build_grade(polys):
    # A shared survey grid prevents ridges along Voronoi boundaries between
    # adjacent centre lines. The grid pads both sides of every surface, even
    # where an urban or interchange throat is wider than its road class.
    from scipy.ndimage import gaussian_filter
    from PIL import Image, ImageDraw
    global smooth_z, footprint
    w,h=14008,8806
    canvas=Image.new('L',(w,h))
    draw=ImageDraw.Draw(canvas)
    for poly in sh.get_parts(polys):
        for i,ring in enumerate(sh.get_rings(poly)):
            draw.polygon([tuple(a) for a in sh.get_coordinates(ring)*.5],fill=1 if not i else 0)
    footprint=np.array(canvas,dtype=bool)
    mask=np.zeros_like(footprint)
    for x,y in np.rint(road_xy*.5).astype(int):
        mask[max(0,y-10):y+11,max(0,x-10):x+11]=1
    y,x=np.where(mask)
    smooth_z=np.zeros_like(mask,dtype='f4')
    for i in range(0,len(y),120000):
        s=slice(i,i+120000)
        points=np.column_stack((x[s],y[s])).astype(float)*2.
        smooth_z[y[s],x[s]]=project(points)[0]
    # Two metres of road wash. The exact rail and bridge grades are applied
    # separately afterwards. Ignore the outer filter halo.
    gaussian_filter(smooth_z,1.17,output=smooth_z,truncate=3.,mode='nearest')
    valid=mask.astype('f4')
    gaussian_filter(valid,1.17,output=valid,truncate=3.,mode='nearest')
    smooth_z[valid<.99995]=np.nan


def project(xy):
    z,d,w,free=ground.nearest(xy)
    h,b,r,other=side.nearest(xy)
    # Keep the main road level across each mouth. Blend away from it, on
    # the approach and not across the driving lane.
    blend=smooth((d-w+.06)/1.55) * smooth((d-b+.85)/1.7)
    z+=(h-z)*blend
    free+=(other-free)*blend
    offset=np.minimum(d-w,b-r)
    return z,offset,free


def layout(xy):
    from scipy.ndimage import map_coordinates
    z,offset,free=project(xy)
    filtered=map_coordinates(smooth_z,xy[:,::-1].T*.5,order=1,mode='nearest')
    np.copyto(z,filtered,where=np.isfinite(filtered))
    distance,j=signal.query(xy,distance_upper_bound=47.)
    idx=np.flatnonzero(distance<47.)
    if len(idx):
        x,y,level,u,v=crossings[j[idx]].T
        gap=np.abs((xy[idx,0]-x)*v-(xy[idx,1]-y)*u)
        reach=runout[j[idx]]
        fade=smooth((reach-distance[idx])/(reach-7.))
        bias=deviation[j[idx]]
        z[idx]-=bias*fade
        shoulder=np.minimum(21.,reach-2.)
        influence=smooth((shoulder-gap)/(shoulder-4.))*smooth((shoulder+2.-distance[idx])/(shoulder-7.))
        z[idx]+=influence*(level-.12*smooth((2.40-gap)/.15)-z[idx])
    return z,offset,free


def grade(x,y,original):
    xy=np.column_stack((x,y))
    result=np.array(original,dtype=float,copy=True)
    distance,_=exterior.query(xy,distance_upper_bound=24.)
    keep=np.flatnonzero(distance<24.)
    for start in range(0,len(keep),150000):
        idx=keep[start:start+150000]
        z,offset,free=layout(xy[idx])
        px,py=(xy[idx]*.5).astype(int).T
        in_road=np.zeros(len(idx),bool)
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                in_road|=footprint[(py+dy).clip(0,footprint.shape[0]-1),(px+dx).clip(0,footprint.shape[1]-1)]
        offset=np.where(in_road,np.minimum(offset,1.2),offset)
        strength=smooth((6.25-offset)/5.)*smooth((24.-distance[idx])/8.)*(1.-free)
        result[idx]+=(z-.139-result[idx])*strength
    return result
