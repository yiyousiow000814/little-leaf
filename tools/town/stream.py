"""Partition map-space triangles for Godot. Quantize neither positions nor normals."""
from collections import defaultdict
import numpy as np
import mesh, zlib, struct, json

def block(f,a):
    data=a.tobytes()
    b=zlib.compress(data,4)
    f.write(struct.pack('<II',len(data),len(b)))
    f.write(b)

def jsonfile(p,d):
    p.write_bytes(json.dumps(d,ensure_ascii=False,separators=(',',':'),
                             allow_nan=False,default=lambda x:x.tolist()).encode())

class Archive:
    def __init__(self,d,name):
        self.dir=d
        self.name=name
        self.files=[]
        self.fp=None
        self.count=0
    def start(self):
        if self.fp and self.fp.tell()<33554432:return
        if self.fp:self.fp.close()
        self.files.append([])
        self.fp=(self.dir/('%s%02d.bin'%(self.name,len(self.files)-1))).open('wb')
    def send(self,key,vs,color,norm=None,indices=None,owner=0):
        self.start()
        self.files[-1].append([key,owner])
        if norm is None:
            norm=np.cross(vs[:,2]-vs[:,0],vs[:,1]-vs[:,0])
            norm/=np.maximum(np.linalg.norm(norm,axis=1),1.e-12)[:,None]
            norm=np.repeat(norm,3,axis=0)
        block(self.fp,vs.astype('<f4',copy=False))
        block(self.fp,norm.astype('<f4',copy=False))
        if color is not None:
            rgba=np.empty((len(color),4),'<f4')
            rgba[:,:3]=color/255.
            rgba[:,3]=1.
            block(self.fp,np.repeat(rgba,3,axis=0))
        else:block(self.fp,np.array([]))
        block(self.fp,np.array([]) if indices is None else indices.astype('<i4'))
        self.count+=len(vs) if indices is None else indices.size//3
    def drain(self,owner=0):
        # Keep each building a moveable parent. Split other meshes by grid tile for culling.
        mesh.collision.clear()
        for key in sorted(mesh.groups):
            fs=mesh.groups.pop(key)
            for s in range(0,len(fs),96000):
                raw=np.asarray(fs[s:s+96000],dtype='<f4')
                if not np.isfinite(raw).all():raise ValueError(key+' has invalid vertices')
                v=raw[:,:3,:]
                tiles=np.zeros(len(v)) if owner else np.floor(v[:,0,0]/160)*1024+np.floor(v[:,0,1]/160)
                ix=np.argsort(tiles,kind='stable')
                for ii in np.split(ix,np.nonzero(np.diff(tiles[ix]))[0]+1):
                    a=raw[ii]
                    pts=a[:,:3,[0,2,1]]
                    normal=np.cross(pts[:,2]-pts[:,0],pts[:,1]-pts[:,0])
                    L=np.linalg.norm(normal,axis=1)
                    ok=L>1e-6
                    if not ok.any():continue
                    n=np.repeat(normal[ok]/L[ok,None],3,axis=0)
                    if key=='SnowDrift':
                        # Share normals at the joins without rounding the masonry.
                        _,ix=np.unique(pts[ok].reshape(-1,3),axis=0,return_inverse=True)
                        smooth=np.zeros_like(n)
                        np.add.at(smooth,ix,n)
                        n=smooth[ix]
                        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-7)
                    self.send(key,pts[ok],a[ok,3,:],n,owner=owner)
    def close(self,meta):
        if self.fp:self.fp.close()
        meta.update(streams=self.files,faces=self.count)
        jsonfile(self.dir/(self.name+'.json'),meta)
        print(self.name,self.count,'triangles;',len(self.files),'archives',flush=True)
