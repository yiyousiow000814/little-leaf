"""Offline ancient tree visual LOD baker. Requires Python 3.14, numpy, scipy,
Node.js and npm install --prefix <tools> --ignore-scripts meshoptimizer@1.3.0.
The collision stream and all authoring meshes are inputs only.
"""
import argparse, io, struct, subprocess, tempfile, shutil
from pathlib import Path
from compression import zstd
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def raw(stream):
    return stream.read(struct.unpack('<I',stream.read(4))[0])


def buffers(*rows):
    return b''.join(struct.pack('<I',len(b))+b for a in rows for b in [a.tobytes()])


def partition(v, f, foliage):
    # An entire leaf cushion belongs to one page. Never cut its silhouette.
    centers=v[f].mean(1)
    if foliage:
        graph=coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f,-1,axis=1).ravel())), (len(v),len(v)))
        size, ids=connected_components(graph,directed=False)
        weight=np.bincount(ids)
        centers=np.column_stack([np.bincount(ids,x)/weight for x in v.T])[ids[f[:,0]]]
    def cut(indices):
        points=centers[indices]
        span=np.ptp(points,axis=0)
        if len(indices)<32500 and (len(indices)<9200 or span.max()<525):
            yield indices
            return
        dim=span.argmax()
        pivot=np.median(points[:,dim])
        left=points[:,dim]<pivot
        if not left.any(): left=points[:,dim]<=pivot
        assert left.any() and not left.all()
        yield from cut(indices[left])
        yield from cut(indices[~left])
    yield from cut(np.arange(len(f)))


def subset(v,n,c,f):
    key,inverse=np.unique(f,return_inverse=True)
    return v[key],n[key],c[key],inverse.reshape(f.shape).astype('<i4')


# LockBorder works by welding identical coordinates. At portal cuts,
# coincident seams may collapse even with the flag enabled. Verify the
# actual open edge set and fall back locally to the next finer version.
def boundary(v,faces):
    edges=np.sort(np.column_stack([faces.ravel(),np.roll(faces,1,axis=1).ravel()]),axis=1)
    labels=edges[:,0].astype(np.int64)*len(v)+edges[:,1]
    key,count=np.unique(labels,return_counts=True)
    key=key[count==1]
    return {tuple(sorted((tuple(v[a]),tuple(v[b])))) for a,b in zip(key//len(v),key%len(v))}


def build(source,tools,outfile):
    todo=[]
    payload=bytearray()
    for mode,key in enumerate(('trunk','crown')):
        with (source/(key+'0.bin')).open('rb') as stream:
            v,n,c,f=[np.frombuffer(raw(stream),dt).reshape(-1,k) for k,dt in [(3,'<f4'),(3,'<f4'),(4,'<f4'),(3,'<i4')]]
            assert not stream.read()
        print(key,'AABB',v.min(0),v.max(0))
        clusters=list(partition(v,f,mode))
        assert np.array_equal(np.sort(np.concatenate(clusters)),np.arange(len(f)))
        for chunk in clusters+[None]:
            whole=chunk is None
            p,normals,paint,tri=(v,n,c,f) if whole else subset(v,n,c,f[chunk])
            targets=[(6170,13680)[mode]] if whole else [len(tri)//2, int(len(tri)*(.108,.172)[mode])]
            if not whole and not mode: targets.append(len(tri)//4)
            payload.extend(buffers(p,tri,np.asarray(targets,'<u4')))
            todo.append((mode,whole,p,normals,paint,tri))
    with tempfile.TemporaryDirectory(dir=tools) as tmp:
        script=shutil.copy(Path(__file__).with_suffix('.mjs'),tmp)
        result=io.BytesIO(subprocess.run(['node',script],input=payload,stdout=subprocess.PIPE,check=True).stdout)
    stats=np.zeros((2,4),dtype=int)
    pages=[]
    data=bytearray()
    largest=0
    for mode,whole,v,n,c,f in todo:
        blocks=[]
        if not whole and not mode: edges=boundary(v,f)
        for tier in ([3] if whole else [0,1,2]):
            if tier:
                size,error=struct.unpack('<If',result.read(8))
                idx=np.frombuffer(result.read(size),'<i4').reshape(-1,3)
                arrays=subset(v,n,c,idx)
                if not whole and not mode:
                    if tier==2:
                        size,_=struct.unpack('<If',result.read(8))
                        alternate=np.frombuffer(result.read(size),'<i4').reshape(-1,3)
                        if boundary(v,idx)!=edges:
                            arrays=subset(v,n,c,alternate)
                    if boundary(arrays[0],arrays[-1])!=edges:
                        arrays=previous
            else:
                largest=max(largest,len(f))
                arrays=v,n,c,f
            assert len(arrays[-1])>0
            if whole:
                # Reject branch loss from overly aggressive component pruning.
                assert np.max(abs(arrays[0].min(0)-v.min(0)))<(30 if mode else 1)
                assert np.max(abs(arrays[0].max(0)-v.max(0)))<(30 if mode else 1)
            previous=arrays
            stats[mode,tier]+=len(arrays[-1])
            buf=buffers(*arrays)
            compressed=zstd.compress(buf,4)
            blocks.extend((len(data),len(compressed),len(buf),len(arrays[-1])))
            data.extend(compressed)
        pages.append((whole,struct.pack('<I6f',mode,*v.min(0),*v.max(0))+struct.pack('<12I',*(blocks if not whole else blocks*3))))
    print('trunk/crown',stats,'total',stats.sum(0),'largest',largest,'pages',len(pages),'bytes',len(data),flush=True)
    assert not result.read()
    assert largest<=150000 and np.all(stats.sum(0)[1:]<=[1000000,200000,20000])
    outfile.write_bytes(struct.pack('<I',len(pages))+b''.join(row for _,row in sorted(pages,key=lambda page:page[0]))+data)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tools',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path('game/terrain/elder/lod.bin'))
    args=parser.parse_args()
    build(Path('game/terrain/elder'),args.tools,args.out)
