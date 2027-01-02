"""Survey yard rails intersecting measured door approaches in the near stream."""
from pathlib import Path
from collections import defaultdict, Counter
import struct, sys, csv, json, ctypes, zlib
import numpy as np

GAME=Path(__file__).resolve().parents[2]/'game'
PLACES=GAME/'terrain/places'
OUT=PLACES/'yard_fix.bin'


def packet(f):
    n,m=struct.unpack('<II',f.read(8))
    data=zlib.decompress(f.read(m))
    assert len(data)==n
    return data


def scan(folder,library):
    lib=ctypes.CDLL(str(library))
    ptr=lambda x:ctypes.c_void_p(x.ctypes.data)
    with (PLACES/'index.bin').open('rb') as fp:
        paths,regions=json.loads(packet(fp))
    atlas=(PLACES/'atlas.bin').open('rb')
    cuts=np.empty((65000,3,10),'<f4')
    tags=np.empty(len(cuts),'<i4')
    for file in sorted(folder.glob('*.rows')):
        rows=[json.loads(s) for s in file.read_text().splitlines()]
        gates=[r for r in rows if 'yard' in r[13]]
        if not gates: continue
        frames=np.array([[x,y-.48,z,c,s,1.01,2.66,-1.65,-.018]
                         for _,_,_,x,y,z,c,s,*_ in gates],'<f8')
        records=defaultdict(list)
        for row in regions[file.stem][4]:
            if row[6]!=2:continue
            atlas.seek(row[7]+row[8])
            for k,pos,mat,count in struct.iter_unpack('<4i',atlas.read(row[9]*16)):
                records[paths[k][0]].append((pos,count))
        for path,spans in records.items():
            if not Path(path).name.startswith('yards'):continue
            with (GAME/path).open('rb') as f:
                for offset,count in sorted(spans):
                    f.seek(offset)
                    pos=np.frombuffer(packet(f),'<f4').reshape(-1,3,3)
                    norm=np.frombuffer(packet(f),'<f4').reshape(-1,3,3)
                    col=np.frombuffer(packet(f),'<f4').reshape(-1,3,4)
                    cut=np.zeros(count,'<i4')
                    n=lib.clip(count,ptr(pos),ptr(norm),ptr(col),len(frames),ptr(frames),ptr(cut),len(cuts),ptr(cuts),ptr(tags))
                    if n<0:raise OverflowError(path)
                    if not n:continue
                    yield gates,path,offset,pos,norm,col,cut.astype(bool),cuts[:n],tags[:n]


def build(folder,library):
    from entry_finish import encode
    patches={}
    touched=set()
    for gates,path,offset,pos,norm,col,cut,clips,tags in scan(folder,library):
        # Only notch railings and walls. Protect paving, foundations, trees,
        # rooftops and large drops at the edge of a retaining wall.
        eligible=set()
        for tag in set(tags)-{0}:
            r=gates[tag-1]
            pts=clips[tags==tag,:,:3].reshape(-1,3)
            hi=pts[:,1].max()-r[4]
            if .23<hi<2.12 and abs(r[4]-r[11])<.42:
                eligible.add(tag)
        if not eligible:
            continue
        # Preserve low horizontal patches even if the same chunk also
        # contains the wall. Cut only on confirmed approach axes.
        valid=np.zeros(len(pos),bool)
        for tag in eligible:
            r=gates[tag-1]
            x,y,z,c,s=r[3:8]
            mask=(pos[:,:,1].max(1)>y+.125)&(pos[:,:,1].min(1)>y-.92)
            mask&=(pos[:,:,1].max(1)<y+2.12)
            mask&=(pos[:,:,0].max(1)>x-2.)&(pos[:,:,0].min(1)<x+2.)
            mask&=(pos[:,:,2].max(1)>z-2.)&(pos[:,:,2].min(1)<z+2.)
            valid|=mask
        ids=np.flatnonzero(valid&cut)
        if not len(ids): continue
        lib=ctypes.CDLL(str(library))
        order=sorted(eligible)
        frames=np.array([[gates[t-1][3],gates[t-1][4]-1.,*gates[t-1][5:8],1.01,3.25,-1.65,-.018]
                          for t in order],'<f8')
        p,n,c=(np.ascontiguousarray(arr[ids]) for arr in (pos,norm,col))
        out=np.empty((65536,3,10),'<f4')
        src=np.empty(len(out),'<i4')
        removed=np.zeros(len(ids),'<i4')
        ptr=lambda t:ctypes.c_void_p(t.ctypes.data)
        count=lib.clip(len(ids),ptr(p),ptr(n),ptr(c),len(frames),ptr(frames),ptr(removed),len(out),ptr(out),ptr(src))
        assert count>=0
        if not count:continue
        for t in set(src[:count])-{0}:
            r=gates[order[t-1]-1]
            touched.add((*r[:2],r[3],r[5],r[4]))
        skip=np.zeros(len(pos),bool)
        skip[ids[removed!=0]]=True
        spans=np.flatnonzero(np.diff(np.r_[0,skip,0])).tolist()
        rest=out[:count][src[:count]==0]
        patches[path,offset]=spans,[(-1,rest)]
    OUT.write_bytes(encode([],patches))
    with (GAME.parent/'docs/design/godot3d/homes/doorway/yards.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['district','house','x','z','height'])
        writer.writerows(sorted(touched))
    print(len(patches),'patches for',len(touched),'approaches')


_tables=None


def patch(path,offset,vertices):
    global _tables
    if not Path(path).name.startswith('yards'):
        return vertices
    if _tables is None:
        from doorway_walk import header
        f=OUT.open('rb')
        _,table=header(f)
        _tables=f,f.tell(),{k:dict(zip(record[::2],record[1::2])) for k,record in table.items()}
    from doorway_walk import apply
    return apply(vertices,_tables,path,offset)


if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
