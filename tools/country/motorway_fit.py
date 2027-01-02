"""Restore road 2550's surveyed approach under H6 and clean two verges."""
from pathlib import Path
import subprocess
import json
import struct
import zlib
import io
import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates
import places
from pavegrade import smooth

ROOT=Path('game/terrain')
BASE='f9dbd5b05'
ROADS=json.loads(subprocess.check_output(['git','show','e3ac664e:docs/design/world/codex/城外/全图/道路高度.json']))['道路']
ramp=np.array(ROADS[2550]['线形'])
axis=sh.LineString(ramp[:,:2])
length=np.r_[0,np.linalg.norm(np.diff(ramp[:,:2],axis=0),axis=1).cumsum()]


def original(path):
    return subprocess.check_output(['git','show',f'{BASE}:{path.as_posix()}'])


def field(p):
    pts=sh.points(p)
    d=sh.distance(pts,axis)
    s=sh.line_locate_point(axis,pts)
    h=np.interp(s,length,ramp[:,2])
    return h,d,smooth(s/3.)*smooth((74.-s)/8.)


def ramp_height(p,m):
    q=np.flatnonzero(np.linalg.norm(p[:,[0,2]]-[10318.,8379.],axis=1)<55.)
    h,d,w=field(p[q][:,[0,2]])
    k=smooth((5.5-d)/1.6)*w
    if m is not None:
        h-=np.where(m[q]==9,.185,np.where(m[q]==16,.035,0.))
    p[q,1]+=(h-p[q,1])*k


def village():
    key='wheat/dukou/village.bin'
    pos=2463484
    with (Path('game')/key).open('rb') as f:
        f.seek(pos)
        v=places.read(f).reshape(-1,3)
    after=v.copy()
    ramp_height(after,None)
    ids=np.flatnonzero(np.any((after!=v).reshape(-1,9),axis=1)).astype('<u4')
    print('town',len(ids))
    header=json.dumps({key:{str(pos):[0,len(ids),v.nbytes]}}).encode()
    (ROOT/'places/motorway_fit.bin').write_bytes(struct.pack('<I',len(header))+header+ids.tobytes()+after.reshape(-1,9)[ids].tobytes())


def paving():
    fmt=struct.Struct('<4s4f4I')
    path=ROOT/'paving/index.bin'
    page=ROOT/'paving/F5.bin'
    old=original(page)
    index=list(fmt.iter_unpack(path.read_bytes()))
    output=bytearray()
    for row in fmt.iter_unpack(original(path)):
        key,x,z,X,Z,start,count,size,n=row
        if key.rstrip(b'\0')!=b'F5':continue
        data=old[start:start+count]
        if x<10320<X and z<8379<Z:
            data=bytearray(zlib.decompress(data))
            p=np.frombuffer(data,'<f4',n*3).reshape(-1,3)
            m=np.frombuffer(data,'<f4',n*2,n*12)[::2]
            ramp_height(p,m)
            data=zlib.compress(data,2)
        i,=[i for i,r in enumerate(index) if r[:5]==row[:5]]
        index[i]=(*row[:5],len(output),len(data),size,n)
        output.extend(data)
    page.write_bytes(output)
    path.write_bytes(b''.join(fmt.pack(*r) for r in index))


def ground():
    path=ROOT/'atlas/13_10.bin'
    f=io.BytesIO(original(path))
    lift=places.read(f).copy().reshape(769,769)
    with (ROOT/'atlas/full.bin').open('rb') as full:
        dem=places.read(full).reshape(2934,4668)
    x,z=np.mgrid[10266:10355,8363:8397]
    xy=np.column_stack((x.ravel(),z.ravel()))
    h,d,w=field(xy)
    x,z=xy.T-[ [9987],[7683] ]
    old=map_coordinates(dem,(xy[:,::-1].T-3)/6.,order=1)+lift[z,x]
    dz=np.minimum(0.,h-.215-old)*smooth((10.-d)/6.)*w
    lift[z,x]+=dz
    print('terrain',np.count_nonzero(dz),dz.min(),xy[dz<0].min(axis=0),xy[dz<0].max(axis=0))
    path.write_bytes(places.compress(lift.tobytes())+f.read())


def verge(ix,iz,road,center):
    path=ROOT/f'cover/pages/{ix}_{iz}.bin'
    b=original(path)
    scale=struct.unpack_from('<I',b)[0]
    mask=np.frombuffer(zlib.decompress(b[4:]),np.uint8).reshape(768*scale,768*scale,4).copy()
    x,y=np.mgrid[-55*scale:55*scale,-27*scale:27*scale]
    p=np.column_stack((x.ravel(),y.ravel()))/scale+center+.5/scale
    v=ROADS[road]
    use=sh.distance(sh.points(p),sh.LineString(np.array(v['线形'])[:,:2]))<v['宽']*.5+.26
    x,z=((p[use]-[ix*768+3,iz*768+3])*scale).astype(int).T
    keep=(x>=0)&(x<mask.shape[1])&(z>=0)&(z<mask.shape[0])
    print('blades',path,np.count_nonzero(mask[z[keep],x[keep],1]))
    mask[z[keep],x[keep],1]=0
    path.write_bytes(b[:4]+zlib.compress(mask.tobytes(),6))


if __name__=='__main__':
    village()
    paving()
    ground()
    verge(13,10,2550,[10316,8380])
    for i in (31,32):verge(i,17,791,[24596,13572])
