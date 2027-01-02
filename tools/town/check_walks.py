"""#740 | Sweep a 58 cm ground probe along routes and from sills to roads.
Read only exported 3-D buffers and survey paths, never reconstruct the terrain.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
import shapely as sh

import topo

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT/'game'
STEP, HALF, LIMIT = .20, .29, .24
PAVEMENT = set('Asphalt Paving Path Herringbone Sidewalk SandRoad Kerb Stone Timber '
               'Shipboard OldPavers ElfTrail PebbleWide Pebble ShellStone TideStone TidalSand '
               'Cobbles Highway Border Walk Foot Bridge Footbridge BridgeStairs BridgeLift'.split())


def data(f):
    return json.loads(f.read_bytes())


def block(fp, skip=False):
    size,n = struct.unpack('<II',fp.read(8))
    if skip:
        fp.seek(n,1)
        return
    raw=zlib.decompress(fp.read(n))
    assert len(raw)==size
    return np.frombuffer(raw,'<f4')


def meshes(folder, stem, meta, floor):
    """Skip decorative surfaces. Include low stone and timber door steps."""
    village=stem in ('homes','village')
    streams=[meta[stem]] if village else data(folder/(stem+'.json'))['streams']
    for i,rows in enumerate(streams):
        path=folder/((stem if village else f'{stem}{i:02}')+'.bin')
        with path.open('rb') as fp:
            if village:
                for _ in range(5 if stem=='village' else 1):
                    block(fp,True)
            for name,owner in rows:
                if village:
                    name,_,owner=name.partition('#')
                home=stem in ('houses','homes')
                skip=name not in (('Stone','Timber','Paving','Steps') if home else PAVEMENT)
                vertices=block(fp,skip)
                block(fp,True)
                block(fp,True)
                ix=None if village else block(fp,skip)
                if skip:continue
                if ix is not None and ix.size:
                    vertices=vertices.reshape(-1,3)[ix.view('<i4')]
                tri=vertices.reshape(-1,3,3)
                if home:
                    if str(owner) not in floor:continue
                    rel=tri[:,:,1]-floor[str(owner)][1]
                    tri=tri[(rel.max(axis=1)<=.075)&(rel.min(axis=1)>=-2.)&(np.ptp(rel,axis=1)<.015)]
                if len(tri):yield tri
            assert not fp.read(1),path


def cross(a,b):
    return a[:,0]*b[:,1]-a[:,1]*b[:,0]


class Surface:
    def __init__(self, folder, info, floor, wheat):
        x,y=info['origin']
        w,h=info['size']
        topo.bounds=(x,y,x+w,y+h)
        with (folder/('village.bin' if wheat else 'ground.bin')).open('rb') as fp:
            if not wheat:block(fp,True)
            self.dem=block(fp).reshape(h+1,w+1)
        layers=('village','homes') if wheat else ('earth','streets','houses')
        arrays=[tri for key in layers if wheat or (folder/(key+'.json')).exists()
                for tri in meshes(folder,key,info,floor)]
        tri=np.concatenate(arrays) if arrays else np.empty((0,3,3))
        xy=tri[:,:,[0,2]]
        mask=np.abs(cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]))>1e-6
        self.tri=tri[mask]
        self.idx=sh.STRtree(sh.box(*xy[mask].min(axis=1).T,*xy[mask].max(axis=1).T))

    def heights(self,xy):
        """Vertical intersections with baked triangles, highest visible support."""
        p=xy.reshape(-1,2)
        z=topo._sample(self.dem,*p.T)
        layer=np.zeros(len(p),bool)
        bottom=z.copy()
        for start in range(0,len(p),40000):
            a,b=self.idx.query(sh.points(p[start:start+40000]))
            a+=start
            tri=self.tri[b].astype(float)
            points=tri[:,:,[0,2]]
            u,v,w=points[:,1]-points[:,0],points[:,2]-points[:,0],p[a]-points[:,0]
            det=cross(u,v)
            s,t=cross(w,v)/det,cross(u,w)/det
            inside=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
            h=tri[:,0,1]*(1-s-t)+tri[:,1,1]*s+tri[:,2,1]*t
            np.maximum.at(z,a[inside],h[inside])
            np.minimum.at(bottom,a[inside],h[inside])
            layer[a[inside]]=True
        x,y,X,Y=topo.bounds
        z[(p[:,0]<x)|(p[:,1]<y)|(p[:,0]>X)|(p[:,1]>Y)]=np.nan
        return z.reshape(xy.shape[:-1]),layer.reshape(xy.shape[:-1]),(z-bottom>1.5).reshape(xy.shape[:-1])


def axis(pts):
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    pos=np.linspace(0,s[-1],max(2,math.ceil(s[-1]/STEP)+1))
    xy=np.column_stack([np.interp(pos,s,a) for a in pts.T])
    return xy


def unit(v):
    return v/np.maximum(.00001,np.linalg.norm(v,axis=-1,keepdims=True))


def tracks(roads, homes, geo, gaps, place):
    paths=[]
    for i,row in enumerate(roads,1):
        ident=f"{i} {row['名字'] or row['种类']}"
        pts=np.asarray(row['线形'])
        if len(pts)<2 or not np.diff(pts[:,:2],axis=0).any():
            gaps.append(['无有效道路轴线',ident,*list(pts[0,:2] if len(pts) else ('',''))])
            continue
        xy=axis(pts[:,:2])
        perp=unit(np.gradient(xy,axis=0))[:,::-1]*[1,-1]
        for side in ([0,-1,1] if row['人行道宽'] else [0]):
            centre=xy+perp*(side*(row['宽']+row['人行道宽'])/2)
            if side:
                centre=axis(centre)
            paths.append((('中线','侧线+','侧线-')[side],ident,centre,None))
    if paths:
        lines=sh.STRtree([sh.LineString(p[2]) for p in paths])
        yield from paths
    for item in geo:
        p=item['properties']
        if not p.get('door'):continue
        key=str(p['id'])
        a=homes.get(key)
        if not a:
            why='待设计' if place in ('雾泉乡','精灵森林','雪笠村') else '无房屋锚点-'+p['kind']
            if p.get('place') and p['place']!=place:why='邻区-'+p['place']
            gaps.append([why,key,*p['door']])
            continue
        door=np.array((a[7] if len(a)>7 and a[7] else p['door'])[:2])
        g=sh.geometry.shape(item['geometry'])
        edge=sh.get_coordinates(sh.shortest_line(sh.Point(door),g.boundary))[-1]
        ring=min(sh.get_parts(g),key=lambda poly:poly.boundary.distance(sh.Point(door)))
        line=ring.exterior
        t=line.project(sh.Point(edge))
        along=np.array(line.interpolate(t+.03).coords[0])-line.interpolate(max(t-.03,0)).coords[0]
        outward=unit(along[::-1])*[1,-1]*(1 if line.is_ccw else -1)
        if not np.any(outward):outward=unit(door-np.array(a[:3:2]))
        apron=door+outward*1.2
        points=[door,apron]
        if paths:
            pt=sh.Point(apron)
            l=lines.geometries[lines.nearest(pt)]
            target=np.array(sh.shortest_line(pt,l).coords[-1])
            if np.dot(target-door,outward)<-.05:
                gaps.append(['最近道路在门后',key,*door])
            elif np.linalg.norm(target-apron)>35:
                gaps.append(['最近道路超过35米',key,*door])
            else:
                points.append(target)
        else:
            gaps.append(['门外无道路',key,*door])
        yield '门口',key,axis(np.array(points)),float(a[1])


def measure(surface, batch):
    xyz=[]
    for _,_,xy,_ in batch:
        perp=unit(np.gradient(xy,axis=0))[:,::-1]*[1,-1]
        xyz.append(np.stack([xy-HALF*perp,xy,xy+HALF*perp],axis=1))
    all_z,all_layer,ambiguous=surface.heights(np.concatenate(xyz))
    off=0
    for (kind,key,xy,sill),pos in zip(batch,xyz):
        z=all_z[off:off+len(xy)]
        pavement=all_layer[off:off+len(xy)]
        multi=ambiguous[off:off+len(xy)]
        off+=len(xy)
        if sill is not None:z[0]=sill
        valid=np.isfinite(z).all(axis=1)
        heights=abs(np.diff(z,axis=0))
        jump=np.max(heights,axis=1)
        fails=np.flatnonzero(jump>LIMIT+.00001)
        hits=[]
        if len(fails):
            for group in np.split(fails,np.flatnonzero(np.diff(fails)>1)+1):
                a=group[np.argmax(jump[group])]
                b=heights[a].argmax()
                width=int((heights[a]>LIMIT+.00001).sum())
                hits.append([kind,key,*pos[a+1,b],z[a,b],z[a+1,b],jump[a],len(group),width,
                             bool(multi[a:a+2].any()),
                             '门槛' if sill is not None and a==0 else
                             ('铺面' if pavement[a:a+2,b].all() else '含地形')])
        yield [kind,key,len(z),valid.sum(),(pavement[:,1]&valid).sum(),len(hits)],hits,xy[~valid],xy[0]


def classify(hits,roads,bounds):
    """Suppress ambiguity near portal cuts, elevated roads and map edges."""
    covered = {}
    for row in roads:
        if len(row['线形'])<2:continue
        line=sh.LineString(np.asarray(row['线形'])[:,:2])
        for s in row['分段']:
            if s['位置']=='地面':continue
            # Sample the mapped span with a margin for transitions at both ends.
            dist=np.linspace(s['起'],s['止'],max(2,math.ceil((s['止']-s['起'])/2)+1))
            part=sh.get_coordinates(sh.line_interpolate_point(line,dist))
            margin=row['宽']/2+row['人行道宽']+2
            covered.setdefault(s['位置'],[]).append(sh.LineString(part).buffer(margin))
    if not hits:return []
    points=sh.points([[r[2],r[3]] for r in hits])
    zones={}
    for k in ('桥上','隧道里'):
        if k in covered:
            for i in sh.STRtree(covered[k]).query(points,predicate='intersects')[0]:
                zones[i]=k
    x0,y0,x1,y1=bounds
    for i,(_,_,x,y,_,_,jump,n,width,multi,source) in enumerate(hits):
        if min(x-x0,y-y0,x1-x,y1-y)<1:
            yield 3,'图边'
        elif i in zones:
            yield 3,zones[i]
        elif multi:
            yield 3,'叠层'
        elif width==3 and jump>.35:
            yield 1,'三点同时超限'
        else:
            yield 2,'局部或临界断差'


def inspect(f,src):
    folder=f.parent
    info=data(f)
    wheat=f.name=='village.json'
    place=info['place'] if info['place']!='麦丘' else '麦丘村'
    meta=folder/'houses.json'
    floor=info['anchors'] if wheat else (data(meta)['anchors'] if meta.exists() else {})
    d=src/place/'地图'
    roads=data(d/'道路高度.json')['道路']
    geo=data(d/'房子.geojson')['features']
    surface=Surface(folder,info,floor,wheat)
    gaps=[]
    fails=[]
    rows=[]
    batch=[]
    for path in tracks(roads,floor,geo,gaps,place):
        batch.append(path)
        if len(batch)<80:continue
        rows.extend(measure(surface,batch))
        batch=[]
    if batch:rows.extend(measure(surface,batch))
    summary=[place,folder.name,len(roads),sum(bool(p['properties'].get('door')) for p in geo),
             sum(r[0]=='门口' for r,_,_,_ in rows),len(rows),sum(r[2] for r,_,_,_ in rows),
             sum(r[3] for r,_,_,_ in rows),sum(r[4] for r,_,_,_ in rows),0,0,0]
    for (kind,key,total,valid,covered,count),hits,out,first in rows:
        if valid and not covered and kind!='门口':
            gaps.append(['仅见地形'+kind,key,*first])
        fails.extend(hits)
        if len(out):gaps.append(['出界'+kind,key,*out[0]])
        if hits:summary[10 if kind=='门口' else 9]+=1
    summary[11]=len(fails)
    flags = list(classify(fails,roads,topo.bounds))
    for row,(priority,reason) in zip(fails,flags):
        del row[-2]
        row.extend([priority,reason])
    summary.extend([sum(level==i for level,_ in flags) for i in (1,2,3)])
    print(*summary,flush=True)
    return summary,[[place]+r for r in fails],[[place]+r for r in gaps]


def audit(f,src,cache):
    h=hashlib.sha256(Path(__file__).read_bytes())
    n=data(f)['place']
    m=src/('麦丘村' if n=='麦丘' else n)/'地图'
    for path in [m/'道路高度.json',m/'房子.geojson']+sorted(p for p in f.parent.iterdir()
                  if p.name.startswith(('ground','earth','streets','houses','village','homes')) and p.suffix in ('.bin','.json')):
        h.update(path.read_bytes())
    loc=cache/(h.hexdigest()+'.json') if cache else None
    if loc and loc.exists():return data(loc)
    result=inspect(f,src)
    result[0].append(h.hexdigest())
    if loc:loc.write_text(json.dumps(result,default=lambda x:x.item()),encoding='utf8')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--out',type=Path,default=ROOT/'docs/design/godot3d/walks')
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    if args.cache:args.cache.mkdir(parents=True,exist_ok=True)
    files=sorted((GAME/'town').glob('*/earth.json'))+sorted((GAME/'wheat').rglob('village.json'))
    reports=[audit(f,args.source,args.cache) for f in files if not args.only or f.parent.name in args.only]
    args.out.mkdir(parents=True,exist_ok=True)
    for i,(name,header) in enumerate([
        ('regions','地区 场景 路数 地图门 已测门 测线 站点 界内站点 中探针击中铺面 道路疑点线 门口疑点线 断差段 先看 次看 分层复核 输入和脚本SHA256'),
        ('jumps','地区 测线 路序号名称或房号 x y 上一步高 下一步高 断差 连续步数 超限探针数 来源 优先级 原因'),
        ('missing','地区 原因 路序号名称或房号 x y')]):
        with (args.out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as out:
            writer=csv.writer(out,lineterminator='\n')
            writer.writerow(header.split())
            for r in reports:
                for row in ([r[i]] if i==0 else r[i]):
                    writer.writerow([str(round(float(x),4)) if isinstance(x,(float,np.floating)) else x for x in row])


if __name__=='__main__':
    main()
