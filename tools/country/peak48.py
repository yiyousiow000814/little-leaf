"""Match White Peak 2920 to the existing H2 deck. No map or tile writes."""
from pathlib import Path
import json
import struct
import subprocess as sp
import zlib

import numpy as np
import shapely as sh
from shapely.geometry import LineString
from scipy.ndimage import gaussian_filter1d

base = Path('game/terrain/paving')
ref = 'f26bba9460cd2b59f3e03df3bc123d21b6a07e30'
src = ref + ':docs/design/world/codex/城外/全图/道路高度.json'
road = json.loads(sp.check_output(['git','-c','gc.auto=0','show',src]))['道路'][2920]
assert road['名字']=='白顶峰登山道' and road['宽']==3
pts = np.array(road['线形'][-11:])
line = LineString(pts[:,:2])


def deck_faces():
    parts = []
    for name,x,z,r,s,k,l,d,m in struct.iter_unpack('<4s4f4I',(base/'index.bin').read_bytes()):
        if x<14660 and z<2370 and r>14560 and s>2280:
            page = name.rstrip(b'\0').decode()
            with (base/(page+'.bin')).open('rb') as ff:
                ff.seek(k)
                arr = zlib.decompress(ff.read(l))
            v = np.frombuffer(arr,dtype='<f4',count=m*3).reshape(-1,3)
            a = v[np.frombuffer(arr,dtype='<i4',offset=m*20).reshape(-1,3)]
            parts.append(a[(a[:,:,0].max(1)>14560)&(a[:,:,0].min(1)<14665)&
                           (a[:,:,2].max(1)>2280)&(a[:,:,2].min(1)<2380)])
    return np.vstack(parts)


def pose(s):
    def pt(a):
        return sh.get_coordinates(sh.line_interpolate_point(line,np.clip(a,0,line.length)))
    d = pt(s+1.4)-pt(s-1.4)
    return pt(s),d[:,[1,0]]*[1,-1]/np.linalg.norm(d,axis=1)[:,None]


def deck(tri,p):
    t = tri[:,:,[0,2]].astype(float)
    mat = np.concatenate((t,np.ones((*t.shape[:2],1))),axis=2).transpose(0,2,1)
    valid = abs(np.linalg.det(mat))>1e-6
    rel = np.linalg.inv(mat[valid])@np.c_[p,np.ones(len(p))].T
    return np.where((rel.min(1)>=-1.e-6),np.einsum('ijn,ij->in',rel,tri[valid,:,1]),0).max(0)


def main():
    s = np.linspace(11,line.length-.28,2500)
    pt,normal = pose(s)
    tri = deck_faces()
    heights = np.array([deck(tri,pt+i*normal) for i in [-1.46,-1.2,-.6,0,.6,1.2,1.46]])
    envelope = heights.max(0)
    surface = gaussian_filter1d(envelope,2)
    floor = surface + max(.03,.018+(envelope-surface).max())
    assert np.min(np.diff(floor))>0
    # Keep a stable nose and the true slope of this special chain ascent.
    n = int(np.ceil((floor[-1]-floor[0])/.167))
    y = np.linspace(floor[0],floor[-1],n+1)
    at = np.interp(y,floor,s)
    a,b = pose(at)
    v = np.c_[a[:,0],y,a[:,1],b]
    print('steps',n,'rise',np.diff(y).max(),'depth',np.diff(at).min(),np.diff(at).max(),
          'offset', (floor-envelope).min(),(floor-envelope).max())
    assert np.min(np.diff(at))>.1
    (base/'peak.json').write_bytes(json.dumps(v.round(6).tolist(),separators=(',',':')).encode())


if __name__ == '__main__':
    main()
