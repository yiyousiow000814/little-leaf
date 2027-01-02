"""Compact the same vertices for colour and shadows. No part-level culling."""
import csv
import json
import os
import struct
import zlib
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
STREET = Path('game/town/station')
DUMP = Path(os.environ['FACADE_OUT'])


def parts(verts, faces):
    # Weld just equal source positions, including split hard normals.
    key = verts.astype(np.int64) @ [1 << 32, 65536, 1]
    _, i = np.unique(key, return_inverse=True)
    a, b, c = i[faces].T
    graph = sp.coo_matrix((np.ones(len(a)*2), (np.r_[a,b], np.r_[b,c])),
                          shape=(i.max()+1, i.max()+1))
    n, labels = sp.csgraph.connected_components(graph, directed=False)
    return n, labels[i]


def area(v):
    return np.linalg.norm(np.cross(v[:,1]-v[:,0], v[:,2]-v[:,0]), axis=1)


def fold(pos, t, p, size, pendant):
    n, g = parts(pos,t)
    lo = np.full((n,3),1e4)
    hi = -lo
    np.minimum.at(lo,g,p)
    np.maximum.at(hi,g,p)
    extent = hi-lo
    div = np.maximum(1,np.rint(extent/.024))
    # Give the first/last 16 mm of a bevel one shared edge. Never merge
    # different slats, the front and back of a thin board, or sign links.
    u = np.rint((p-lo[g])*(div/np.maximum(1.e-6,extent))[g])
    u[p-lo[g]<.016] = 0
    u = np.where(hi[g]-p<.016,div[g],u)
    u = np.where(extent[g]<.042,p>(.5*(hi+lo))[g],u)
    key = u.astype('int64')@[1<<24,4096,1]+(g.astype('int64')<<36)
    _, group = np.unique(key,return_inverse=True)
    # Give dominant flat faces extra weight so bevels retract toward them.
    wt = np.zeros(len(p),'f')
    np.maximum.at(wt,t.ravel(),np.repeat(area(p[t]),3))
    order = wt.argsort(kind='stable')
    rep = np.zeros(group.max()+1,'i')
    rep[group[order]] = order
    count = np.bincount(group)
    centroid = np.array([np.bincount(group,weights=pos[:,i])/count for i in range(3)]).T
    q = np.rint(centroid[group]*.65 + pos[rep[group]]*.35).astype('<u2')
    # Keep seams that touch other pieces (frame corners and stacked boards).
    lower = np.full((n,3),65535,dtype=np.uint16)
    upper = np.zeros((n,3),dtype=np.uint16)
    np.minimum.at(lower,g,pos)
    np.maximum.at(upper,g,pos)
    for axis in range(3):
        at_min = np.bincount(group,weights=pos[:,axis]==lower[g,axis])
        at_max = np.bincount(group,weights=pos[:,axis]==upper[g,axis])
        q[:,axis] = np.where(at_min[group]>0,lower[g,axis],
                    np.where(at_max[group]>0,upper[g,axis],q[:,axis]))
    # Protect oversized collapses, sign articulation and every small volume.
    bad = np.zeros(n,bool)
    bad[g[np.linalg.norm((q.astype(float)-pos)*size/65535.,axis=1)>.024]] = True
    for left,right in zip(pendant[::2],pendant[1::2]):
        bad[g[left:right]] = True
    fg = g[t[:,0]]
    intact = area(q.astype(np.float64)[t])>0
    bad |= np.bincount(fg[intact],minlength=n)<np.minimum(4,np.bincount(fg,minlength=n))
    q[bad[g]] = pos[bad[g]]
    keep = area(q.astype(np.float64)[t])>0
    assert np.unique(fg[keep]).size==n
    return q, keep, n


def bake(id, tags):
    with (DUMP/(id+'.raw')).open('rb') as f:
        nv, ni = struct.unpack('<II',f.read(8))
        bounds = np.fromfile(f,'<f4',6)
        info = f.read(24)
        v = np.fromfile(f,'<u2',4*nv).reshape(-1,4)
        normal = np.fromfile(f,'u1',4*nv).reshape(-1,4)
        attr = np.fromfile(f,'u1',12*nv).reshape(-1,12)
        t = np.fromfile(f,'<u4' if nv>=65536 else '<u2').reshape(-1,3)
    assert ni==t.size
    pos = v[:,:3].copy()
    size = bounds[3:]
    p = pos*(size/65535.) + bounds[:3]
    pendant = tags.get(id,[0]*7)[3:7]
    q, keep, parts_n = fold(pos,t,p,size,pendant)
    used, faces = np.unique(t[keep].ravel(),return_inverse=True)
    v[:,:3] = q
    # Each signed byte gives an offset in 1/4096 m; integer targets are
    # identical even when their input vertices were distinct. Alpha zero
    # preserves all unchanged coordinates (pendants especially).
    final = q*(size/65535.) + bounds[:3]
    delta = np.floor(final*4096+.5)-np.floor(p*4096+.5)
    assert abs(delta).max()<127
    shifts = np.zeros(((nv+1023)//1024*1024,4),np.uint8)
    shifts[:nv,:3] = (delta+128).astype(np.uint8)
    shifts[:nv,3] = np.any(q!=pos,axis=1)*255
    remap = np.searchsorted(used,pendant)
    header = struct.pack('<4I4i',nv,ni,len(used),faces.size,*remap)
    payload = b''.join((header,info,shifts.tobytes(),v[used].tobytes(),normal[used].tobytes(),
                        attr[used].tobytes(),faces.astype('<u4' if len(used)>=65536 else '<u2').tobytes()))
    np.savez(DUMP/(id+'.npz'),p=p,t=t,q=final,f=t[keep])
    chunk = zlib.compress(payload,4)
    d = np.linalg.norm(final-p,axis=1)
    return struct.pack('<II',len(chunk),len(payload))+chunk, [id, parts_n,len(t),int(keep.sum()),
        round(float(np.max(d))*1000,3),round(float(np.median(d))*1000,3),len(payload),len(chunk)]


def main():
    tags = json.loads((STREET/'signs.json').read_text('utf-8'))
    shops = json.loads((STREET/'street.json').read_text('utf-8'))['房子']
    data = bytearray()
    rows = []
    for h in shops:
        key = str(h['编号'])
        packet, row = bake(key, tags)
        rows.append(row)
        data += struct.pack('<I',int(key))+packet
        print(row,flush=True)
    (STREET/'profiles.bin').write_bytes(data)
    with (HERE/'meshes.csv').open('w',encoding='utf-8',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['shop','welded_components','full_tri','far_tri','max_mm','median_mm','bytes','packed'])
        out.writerows(rows)


if __name__=='__main__':
    main()
