"""Export #740 comparison rows near built house footprints, never write map data."""
import csv, hashlib, json, struct, sys, zlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
import shapely as sh
from shapely.geometry import shape

ROOT=Path(__file__).resolve().parents[2]


def read_grid(folder,earth):
    with (folder/'ground.bin').open('rb') as f:
        for _ in range(2):
            n,packed=struct.unpack('<II',f.read(8))
            data=zlib.decompress(f.read(packed))
            assert len(data)==n
        assert not f.read(1)
    w,h=earth['size']
    z=np.frombuffer(data,'<f4').reshape(h+1,w+1)
    assert np.isfinite(z).all()
    return z


def compare(folder,earth,d):
    # The elevation and footprint hashes must match. Roads and water use
    # the new survey as additional exclusion masks, not as source heights.
    for file in ['高度图_16位.png','房子.geojson']:
        assert hashlib.sha256((d/file).read_bytes()).hexdigest()==earth['survey'][file],d
    x,y=earth['origin']
    w,h=earth['size']
    assert f'范围：x {x} 到 {x+w}，y {y} 到 {y+h}' in (d/'先看这里.md').read_text('utf8')
    old=np.asarray(Image.open(d/'高度图_16位.png'),dtype=np.int32)
    new=np.rint((read_grid(folder,earth)[3::6,3::6].astype(float)+200)*50).astype(int)
    assert old.shape==new.shape and new.min()>=0 and new.max()<=65535
    def features(name):
        f=d/(name+'.geojson')
        if f.exists():
            for row in json.loads(f.read_bytes())['features']:
                yield row['properties'],shape(row['geometry'])
    buildings=[(p['id'],g) for p,g in features('房子') if p['kind']!='footbridge']
    ids,footprints=zip(*sorted(buildings,key=lambda r:r[0]))
    b,a=np.nonzero(new!=old)
    points=sh.points(x+3+6*a,y+3+6*b)
    pair,dist=sh.STRtree(footprints).query_nearest(points,max_distance=4.,return_distance=True)
    # A cell with equal nearest neighbours has only one map key.
    near={}
    for (i,j),gap in zip(pair.T,dist):
        near[i]=min((gap,ids[j]),near.get(i,(10.,0)))
    indices=sorted(near)
    pts=points[indices]
    flags=[[] for _ in indices]
    def mark(geoms,r,label):
        hits=sh.STRtree(geoms).query(pts,predicate='dwithin',distance=r)[0]
        for j in np.unique(hits):flags[j].append(label)
    mark([g for p,g in features('路面')],2.,'路边')
    mark([g for p,g in features('铁路')],6.,'铁道')
    mark([g for p,g in features('水面')]+[g for p,g in features('地块')
         if p['kind'] in ('water','paddyw','mirror','ice')],6.,'水边')
    coast=sh.union_all([g for _,g in features('海岸线')])
    for j in np.flatnonzero(~sh.contains(coast.buffer(-6),pts)):flags[j].append('海边或图幅边')
    for i,reason in zip(indices,flags):
        col,row=int(a[i]),int(b[i])
        gap,bid=near[i]
        u,v=int(old[row,col]),int(new[row,col])
        if abs(u-v)>50:reason.append('高差超过1米')
        yield [x+3+6*col,y+3+6*row,earth['place'],bid,round(float(gap),2),
               col,row,u,v,round(u/50-200,2),round(v/50-200,2),round((v-u)/50,2),reason]


def export(src,out):
    out.mkdir(exist_ok=True,parents=True)
    grouped=defaultdict(list)
    sites=[]
    for f in sorted((ROOT/'game/town').glob('*/earth.json')):
        earth=json.loads(f.read_bytes())
        if earth['place']=='旧城区' or not (f.parent/'houses.json').exists():continue
        for r in compare(f.parent,earth,src/earth['place']/'地图'):
            grouped[tuple(r[:2])].append(r)
        sites.append([earth['place'],f.parent.name,earth['survey']['高度图_16位.png'],
                      hashlib.sha256((f.parent/'ground.bin').read_bytes()).hexdigest()])
    def write(file,rows):
        with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    header=['地图x','地图y','地区','最近房号','距房子米','局部列从0','局部行从0','原16位','建议16位','原高米','3D地面米','差米','标记']
    safe,review=[header],[header]
    for key,rows in sorted(grouped.items()):
        for r in rows:
            if len(rows)>1:r[-1].append('图幅重叠')
            r[-1]='、'.join(r[-1])
            (review if r[-1] else safe).append(r)
    for name,rows in [('ground.csv',safe),('review.csv',review)]:
        write(name,rows)
        print(name,len(rows)-1)
    assert len({tuple(r[:2]) for r in safe[1:]})==len(safe)-1
    counts=[Counter(r[2]for r in table[1:])for table in (safe,review)]
    write('sources.csv',[['地区','场景','高度图SHA256','ground.bin SHA256','普通点','待核点']]+
          [row+[c[row[0]] for c in counts] for row in sites])
    print('places',len(sites))


if __name__=='__main__':export(Path(sys.argv[1]),Path(sys.argv[2]))
