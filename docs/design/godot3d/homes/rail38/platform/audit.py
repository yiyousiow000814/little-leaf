"""Read the final bank, independently of the deck generator."""
import csv,struct,zlib,json
from pathlib import Path
import numpy as np

DOC=Path(__file__).resolve().parent
ARCHIVE=Path('game/terrain/places/platforms.bin')
sources={k:v for k,v in zip('小叶车站 铜栗车站 樱花车站 森林车站 海边车站 旧城车站 绿洲车站 星川中央站 灯河港站 白鹤城站 雾泉站 鹿鸣原站 千层湾站 长桥站'.split(),'leaf snow cherry canopy coast oldcity oasis star fogport crane onsen antler sheaves viaduct'.split())}

def read_archive():
    with ARCHIVE.open('rb') as f:
        head=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
        offset=f.tell()
        for k,vs in head[1].items():
            if 'town_traffic' not in k:continue
            tags=set()
            verts=[]
            for off in vs[1::2]:
                f.seek(offset+off)
                size,packed=struct.unpack('<II',f.read(8))
                raw=zlib.decompress(f.read(packed))
                assert len(raw)==size
                pts=struct.unpack_from('<I',raw)[0]
                if struct.unpack_from('<i',raw,4)[0]==-2:continue
                n=struct.unpack_from('<i',raw,8)[0]
                p=np.frombuffer(raw,dtype='<f4',offset=4*(pts+1),count=9*n).reshape(-1,3,3)
                for tri in p:
                    tag=tuple(sorted(v.tobytes() for v in tri))
                    assert tag not in tags,(k,tri)
                    tags.add(tag)
                verts.extend(p.reshape(-1,3))
            yield k.split('/')[1],np.unique(verts,axis=0)

def main():
    bank=dict(read_archive())
    grouped={}
    with (DOC/'measure.csv').open(encoding='utf-8-sig') as f:
        for station,deck,line,x,z,h,ax,az,ah in list(csv.reader(f))[1:]:
            v=bank[sources[station]]
            p=np.array([x,h,z],float)
            dv=v[np.argmin(np.linalg.norm(v-p,axis=1))]-p
            err=np.linalg.norm(dv)
            inset=np.linalg.norm(np.array([ax,az],float)-p[[0,2]])
            grouped.setdefault((station,deck,line),[]).append([err,abs(dv[1]),abs(inset-.6)])
    with (DOC/'archive.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['station','deck','line','samples','max_vertex_3D_mm','max_y_mm','max_marker_plan_offset_error_mm'])
        for k,v in grouped.items():
            peak=np.max(v,axis=0)
            out.writerow([*k,len(v),*np.round(1000*peak,3)])
            assert peak[0]<.002 and peak[1]<.001 and peak[2]<.001,(k,peak)
    assert len(grouped)==41 and len(bank)==14
    print(len(grouped),'edges,',sum(map(len,grouped.values())),'vertices; no duplicate deck triangles')

if __name__=='__main__':
    main()
