"""Small spatial pages for the V14 tree. Input coordinates are east, map y, elevation."""
import json
from pathlib import Path
import struct
import subprocess
import zlib

import numpy as np


def source(path):
    ref = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19:docs/design/world/codex/精灵森林/古树/'
    return json.loads(subprocess.check_output(['git','show',ref+path]))


class Pages:
    def __init__(self,name):
        self.name=name
        self.blocks=[]
        self.points=[]
        self.faces=[]
        self.count=0

    def add(self,vertices,faces,colors,solid=True):
        v=np.asarray(vertices,dtype='<f4').reshape(-1,3)
        t=np.asarray(faces,dtype='<i4').reshape(-1,3)
        if not len(t):
            return
        c=np.asarray(colors,dtype='<f4')
        part=np.zeros((len(v),7),dtype='<f4')
        part[:,:3]=v[:,[0,2,1]]
        part[:,3:3+c.shape[-1]]=c
        self.points.append(part)
        f=np.empty((len(t),4),dtype='<i4')
        f[:,:3]=t+self.count
        f[:,3]=solid
        self.faces.append(f)
        self.count+=len(v)
        if self.count>100000:
            self.flush()

    def flush(self):
        if self.count:
            self.blocks.append((np.concatenate(self.points),np.concatenate(self.faces)))
            self.points.clear()
            self.faces.clear()
            self.count=0

    def save(self):
        self.flush()
        offsets=np.cumsum([0]+[len(v) for v,t in self.blocks])
        for n,(_,t) in zip(offsets,self.blocks):
            t[:,:3]+=int(n)
        v,t=map(np.concatenate,zip(*self.blocks))
        assert np.isfinite(v).all() and t[:,:3].min()>=0 and t[:,:3].max()<len(v)
        self.blocks.clear()
        v[:,3:]=np.clip(np.round(v[:,3:]),0,255)/255
        a,b,c=v[t[:,:3],:3].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        ok=np.einsum('ij,ij->i',cross,cross)>1e-15
        page=np.floor((a[ok]+b[ok]+c[ok])/(3*48)).astype(int)
        t=t[ok]
        tag=(page[:,0]*4096+page[:,2])*4096+page[:,1]
        seq=np.argsort(tag*2-t[:,3],kind='stable')
        edges=np.flatnonzero(np.diff(tag[seq]))+1
        out=Path('game/terrain/elder')/(self.name+'.bin')
        with out.open('wb') as stream:
            for group in np.split(seq,edges):
                faces=t[group]
                keys,idx=np.unique(faces[:,:3],return_inverse=True)
                data=v[keys]
                verts=data[:,:3]
                slab=verts.tobytes()+data[:,3:].tobytes()+idx.astype('<i4').tobytes()
                payload=zlib.compress(slab,6)
                stream.write(struct.pack('<6f5I',*verts.min(0),*verts.max(0),len(data),
                    int(faces[:,3].sum())*3,len(faces)*3,len(slab),len(payload)))
                stream.write(payload)
        print(self.name,len(t),'triangles',len(edges)+1,'pages',out.stat().st_size,'bytes')
        return out
