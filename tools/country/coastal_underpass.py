"""Local E5 revision for the former road 161 overpass.

Run from repository root. Start from the versioned E5 and 10_10 bake to
avoid applying deltas twice. The companion roadbridges bake retires the old
span. Source #740 supersedes only the elevation survey in this corridor.
"""
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import zlib

import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
from shapely import STRtree, points, polygons

import pavegrade
from places import read

SRC = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19'
BAKE = '3c06156ad4a49422c8a6976bf5ba73fe72da700b'
ROOT = Path('game/terrain')
ROW = struct.Struct('<4s4f4I')


def source(path):
    return subprocess.check_output(['git','show',f'{BAKE}:{(ROOT/path).as_posix()}'])


def survey():
    prefix = f'{SRC}:docs/design/world/codex/城外/全图/'
    data = json.loads(subprocess.check_output(['git','show',prefix+'道路高度.json']))
    road = data['道路'][2570]
    assert road['名字'] == '南线公路' and road['宽'] == 12
    line,arc = pavegrade.profile(road)
    origin = np.argmin(np.hypot(line[:,0]-8106.1,line[:,1]-8302.4))
    assert np.allclose(line[origin],[8106.1,8302.4,53.2])
    return line,arc,arc[origin]


def field():
    line,arc,s0 = survey()
    # The surveyed clearance is measured only at the centreline crossing.
    # With the highly skewed iron truss, its east end still covers the
    # road 30 m farther on. Ease off both crests for full-width headroom.
    t = np.arange(-85.,144.,.25)
    xy = pavegrade.sample(line,arc,t+s0)
    axis = cKDTree(xy[:,:2])
    control = np.array([[-85.,53.09],[-81.,53.38],[-79.,53.37],[-71.,52.58],
                        [-67.,52.52],[-57.,52.69],[-38.,53.14],[-18.,53.37],
                        [-7.,53.15],[0.,53.17],[10.,53.20]])
    z = np.interp(t,control[:,0],control[:,1])
    height = gaussian_filter(np.where(t<=10.,z,xy[:,2]),7.)
    # Gently approach the original tile seam (6–37 cm above survey).
    height += .37 * pavegrade.smooth((t-13.)/100.)
    tangent = np.gradient(xy[:,:2],axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]

    def project(q):
        d,i = axis.query(q)
        s = t[i]+np.sum((q-xy[i,:2])*tangent[i],axis=1)
        fade = pavegrade.smooth(np.minimum((s+81.)/2.,(118.-s)/6.))
        return np.interp(s,t,height),d,fade
    return project


def refill(v,m,faces,project):
    # The original deck cut left six sampled vertices across each end.
    # Use them as-is, including the half-millimetre packing differences.
    seams = []
    for h in (60.91,61.29):
        ids = np.flatnonzero((m==3)&(abs(v[:,2]-h)<.0001)
                             &(np.linalg.norm(v[:,:2]-[8103.,8305.],axis=1)<22.))
        assert len(ids)==6
        seams.append(ids[np.argsort(v[ids,0])])
    a,b = v[seams,:2]
    # One metre stations, with a narrow gravel shoulder on either side.
    band = np.linspace(a,b,21)
    along = band[-1].mean(0)-band[0].mean(0)
    along /= np.linalg.norm(along)
    across = np.array([along[1],-along[0]])
    v = v.copy()
    h,d,blend = project(v[:,:2])
    active = (d<7.) & (blend>0)
    assert set(m[active]) <= {3,9,10,16}
    # Keep the original road skirt thickness and feather the new shoulder.
    old = v[active,2]
    material = m[active]
    road = v[m==3]
    _,ix = cKDTree(road[:,:2]).query(v[active,:2])
    offset = np.where(material==9,old-road[ix,2],0.)
    offset[material==16] = np.where(d[active][material==16]>6.18,-.142,-.006)
    v[active,2] += (h[active]+offset-old)*blend[active]
    blocks = [v]
    mats = [m]
    tris = [faces]

    def sheet(q,kind,depth=0.):
        i = np.arange(q.size//2).reshape(q.shape[:2])+sum(map(len,blocks))
        a,b,c,e = i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]
        tris.append(np.stack((a,b,c,a,c,e),axis=-1).reshape(-1,3))
        pt = q.reshape(-1,2)
        rise = project(pt)[0]+np.broadcast_to(depth,q.shape[:2]).reshape(-1)
        blocks.append(np.column_stack((pt,rise)))
        mats.append(np.full(len(pt),kind))
    sheet(band,3)
    for j,sign in ((0,-1),(-1,1)):
        edge=band[:,j]
        sheet(np.stack([edge,edge],axis=1),9,[0.,-.185])
        sheet(np.stack([edge,edge+across*sign*.31],axis=1),16,[-.006,-.142])
    begin,end = band[[0,-1]].mean(axis=1)
    for s in (2.53,8.98,15.43):
        start = np.array([8106.1,8302.4])+(s-1.32)*along
        endmark = start+2.64*along
        centre = np.linspace(start,endmark,5)
        sheet(np.stack([centre-.061*across,centre+.061*across],axis=1),10)
    xyz,kind,tri = np.vstack(blocks),np.concatenate(mats),np.vstack(tris)
    # Match paint to the actual triangulation, including the old approach
    # triangles. The centreline profile alone can cut through a long face.
    road = xyz[tri[kind[tri[:,0]]==3]]
    tree = STRtree(polygons(road[:,:,:2]))
    _,d,w=project(xyz[:,:2])
    ids=np.flatnonzero((kind==10)&(d<6.)&(w>0.))
    j,i=tree.query(points(xyz[ids,:2]),predicate='intersects')
    assert len(np.unique(j))==len(ids)
    p=road[i]
    plane=np.linalg.solve(np.concatenate([p[:,:,:2],np.ones((*p.shape[:2],1))],axis=2),p[:,:,2,None])
    xyz[ids[j],2]=np.sum(plane[:,:,0]*np.column_stack((xyz[ids[j],:2],np.ones(len(j)))),axis=1)+.023
    print('road',active.sum(),'paint vertices',len(ids),'infill m',np.linalg.norm(end-begin))
    return xyz,kind,tri


def paving(project):
    rows=list(ROW.iter_unpack(source('paving/index.bin')))
    at=next(i for i,r in enumerate(rows) if r[0].rstrip(b'\0')==b'E5' and r[1]<=8103<r[3] and r[2]<=8305<r[4])
    name,x,z,X,Z,start,size,raw,n=rows[at]
    block=source('paving/E5.bin')
    data=zlib.decompress(block[start:start+size])
    assert len(data)==raw
    v=np.frombuffer(data,'<f4',n*3).reshape(-1,3)[:,[0,2,1]].astype(float)
    m=np.frombuffer(data,'<f4',n*2,n*12).reshape(-1,2)[:,0]
    faces=np.frombuffer(data,'<i4',offset=n*20).reshape(-1,3)
    v,m,faces=refill(v,m,faces,project)
    data=v[:,[0,2,1]].astype('<f4').tobytes()+np.column_stack((m,np.zeros(len(m)))).astype('<f4').tobytes()+faces.astype('<i4').tobytes()
    packed=zlib.compress(data,2)
    rows[at]=(name,x,z,X,Z,start,len(packed),len(data),len(v))
    for j,r in enumerate(rows):
        if r[0]==name and r[5]>start:
            rows[j]=(*r[:5],r[5]+len(packed)-size,*r[6:])
    # Other bridge bakes can revise other packs in the same index.
    current = list(ROW.iter_unpack((ROOT/'paving/index.bin').read_bytes()))
    assert [(r[0], *r[1:5]) for r in current] == [(r[0], *r[1:5]) for r in rows]
    rows = [b if b[0]==name else a for a,b in zip(current,rows)]
    (ROOT/'paving/E5.bin').write_bytes(block[:start]+packed+block[start+size:])
    (ROOT/'paving/index.bin').write_bytes(b''.join(ROW.pack(*r)for r in rows))


def terrain(project):
    f=BytesIO(source('atlas/10_10.bin'))
    lift=read(f).copy().reshape(769,769)
    with (ROOT/'atlas/full.bin').open('rb') as fp:
        heights=read(fp).reshape(2934,4668)
    x,z=np.mgrid[8000:8180,8230:8420]
    xy=np.column_stack([x.ravel(),z.ravel()])
    h,d,w=project(xy)
    w*=pavegrade.smooth((15.-d)/8.)
    xy,h,w=xy[w>0],h[w>0],w[w>0]
    base=map_coordinates(heights,(xy[:,::-1].T-3)/6.,order=1)
    x,z=xy.T-7683
    old=base+lift[z,x]
    desired=(h-.18-old)*w
    lift[z,x]+=desired
    raw=lift.astype('<f4').tobytes()
    packed=zlib.compress(raw,2)
    (ROOT/'atlas/10_10.bin').write_bytes(struct.pack('<II',len(raw),len(packed))+packed+f.read())
    print('grade m',len(w),desired.min(),desired.max())


if __name__=='__main__':
    fit=field()
    paving(fit)
    terrain(fit)
