"""Sample the exported road triangles in game coordinates."""
from pathlib import Path
import json
import struct
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def meshes(slug,layer):
    folder=ROOT/'game/town'/slug
    streams=json.loads((folder/(layer+'.json')).read_bytes())['streams']
    for i,stream in enumerate(streams):
        with (folder/f'{layer}{i:02}.bin').open('rb') as fp:
            def read_block():
                sz,nb=struct.unpack('<II',fp.read(8))
                raw=zlib.decompress(fp.read(nb))
                assert len(raw)==sz
                return np.frombuffer(raw,dtype='<f4')
            for material,owner in stream:
                positions=read_block().reshape(-1,3)
                read_block()
                read_block()
                indices=read_block().view('<i4')
                if indices.size:
                    positions=positions[indices]
                yield material,owner,positions.reshape(-1,3,3).astype(float)


def south_bridge():
    materials=('Asphalt','PebbleWide','Pebble','TideStone','SandRoad')
    v=np.concatenate([q for k,n,q in meshes('kasa','streets') if k in materials])
    center=np.array([22047.5,6620.2])
    axis=np.array([.252,1.])
    axis/=np.linalg.norm(axis)
    u=(v[:,:,[0,2]]-center)@axis
    w=(v[:,:,[0,2]]-center)@(axis[::-1]*[1,-1])
    keep=(u.max(1)>-30.)&(u.min(1)<30.)&(abs(w).min(1)<2.95)
    u,w,z=u[keep],w[keep],v[keep,:,1]
    i,j=(u[:,1:]-u[:,:1]).T
    k,l=(w[:,1:]-w[:,:1]).T
    det=i*l-j*k
    det[abs(det)<1e-8]=np.nan
    def height(x,y):
        a,b=x-u[:,0],y-w[:,0]
        s,t=(a*l-j*b)/det,(i*b-a*k)/det
        hit=(s>=-1.e-6)&(t>=-1.e-6)&(s+t<=1+1e-6)
        if not hit.any():
            raise ValueError((x,y))
        return max((z[:,0]*(1-s-t)+z[:,1]*s+z[:,2]*t)[hit])
    pos=np.linspace(-29,29,233)
    heights=np.array([[height(x,y) for x in pos] for y in (-2,0,2)])
    slope=abs(np.diff(heights,axis=1))/.25
    assert np.max(abs(heights[:,abs(pos)<=10]-169.58))<.002
    assert slope.max()<=.12
    print('South crossing:',heights.size,'samples, approach maxima',
          round(slope[:,:76].max(),5),round(slope[:,-76:].max(),5))


def timber_deck():
    v=np.concatenate([q for k,n,q in meshes('sheaves','houses') if n==362 and k=='Timber'])
    start=np.array([22952.735,14775.282])
    end=np.array([22953.7,14771.9])
    axis=(end-start)/np.linalg.norm(end-start)
    run=(v[:,:,[0,2]]-start)@axis
    offset=(v[:,:,[0,2]]-start)@(axis[::-1]*[1,-1])
    # Include structural columns, caps and rope wraps along with the posts.
    # Exclude the door leaf and window at the inner end, but check columns up to it.
    walk=(run>.25)&(run<3.51)&(v[:,:,1]>1.9)&(v[:,:,1]<3.2)
    columns=(run>.035)&(run<3.51)&(np.ptp(v[:,:,1],axis=1)[:,None]>2.9)
    piers=abs(offset[walk|columns])
    assert piers.size>0 and abs(piers.min()-.6)<.004
    span=(np.ptp(offset,axis=1)>1.441)&(np.ptp(v[:,:,1],axis=1)<.001)&(run.min(1)>-.01)&(run.max(1)<3.53)
    assert span.sum()==18*4
    print('362:',span.sum()//4,'planks, clear width',round(2*piers.min(),3),'m')


if __name__=='__main__':
    south_bridge()
    timber_deck()
