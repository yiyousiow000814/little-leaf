import numpy as np
import shapely as sh
from pathlib import Path
from collections import Counter
import sys, json, csv
sys.path.insert(0,'tools/country')
import street_reveals as sr
from station_paving import load

def streets():
    beds=[load(k) for k in ('reveals','station_lane','station_edges','station_paving')]
    for src,pos,key,v,_,c in sr.streams("leaf"):
        if key!='Marking':continue
        for i,(recs,bank) in enumerate(beds):
            slot=recs.get(src,{}).get(str(pos))
            if not slot:continue
            if i==1:
                off,count,size=slot
                v=v.copy()
                v[np.frombuffer(bank,'<u4',count,off)]=np.frombuffer(bank,'<f4',9*count,off+4*count).reshape(-1,3,3)
                continue
            total,start,size,runs=slot
            assert total==len(v)
            def join(a,k,at):
                tail=np.frombuffer(bank,'<f4',size*3*k,at).reshape(-1,3,k)
                return np.concatenate([a[j:end] for j,end in runs]+[tail])
            v=join(v,3,start)
            c=join(c,4,start+72*size)
        yield v,c[:,:,:3]

def measure(work,root):
    line=sh.LineString(json.loads((root.parent/'light/street.json').read_bytes()))
    types=[]
    faces=[]
    records=[]
    def add(tag,xyz,rgb):
        keep=np.isin(np.rint(rgb[:,0,:]*255).astype(np.int32)@np.array([65536,256,1]),[0xd6a450,0xe5ad49,0xf2c55b]) if tag=="Marking" else (rgb[:,:,0]-rgb[:,:,2]>.28).any(axis=1)
        if not keep.any():return
        planar=xyz[keep][:,:,[0,2]]
        polys=sh.polygons(planar)
        polys=polys[sh.area(polys)>0]
        types.extend([tag]*len(polys))
        faces.extend(polys)
    for p in sorted(work.glob('*.bin')):
        data=np.fromfile(p,'<f4').reshape(-1,3,6)
        add(p.stem,data[:,:,:3],data[:,:,3:])
    for v,c in streets():add('Marking',v,c)
    index=sh.STRtree(faces)
    cfg=json.loads(Path('game/terrain/places/world_lamps.json').read_bytes())
    for r in cfg['new']+cfg['old']:
        x,_,z=r[:3]
        point=sh.Point(x,z)
        if r[-1] in cfg['skip'] or str(r[-1]) in cfg['wall'] or point.distance(line)>14:continue
        j=index.nearest(point)
        gap=faces[j].distance(point)-.25
        closest=sh.shortest_line(point,faces[j]).coords[-1]
        records.append([r[-1],x,z,types[j],round(closest[0],4),round(closest[1],4),round(gap,5),gap>=.3])
    records.sort(key=lambda a:a[-2])
    print(len(records),len(faces),Counter(a[-1] for a in records),records[:6])
    with (root/'station.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['id','x','z','model','strip_x','strip_z','edge_m','clear'])
        writer.writerows(records)

if __name__=='__main__':
    measure(Path(sys.argv[1]),Path(__file__).parent)
