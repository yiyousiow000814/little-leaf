"""B12. Reuse the world rails at both ends of the full Sakura Station kit.
Argument: path to #740 樱花小镇/地图. Run from the repository root.
"""
from pathlib import Path
import json
import struct
import sys
import zlib

import numpy as np
from PIL import Image
from oasis_tracks import data, ramp

out = Path("game/terrain/sakura_stop")
west, east = 21379., 21524.


def bake(folder):
    rows = json.loads((folder/'铁路高度.json').read_bytes())['铁路分段']
    line = np.array([p for r in rows if r['线']=='眠风环线'
                     for p in r['线形'] if 21060 < p[0] < 21808 and 13080 < p[1] < 13260])[::-1]
    assert np.all(np.diff(line[:, 0]) >= 0)
    def height(x):
        return np.interp(x, line[:,0], line[:,2])

    assert height(west)==height(east)==45.4
    # Four contiguous pages. Include the previous and next cross sections
    # for the tie and ballast vertices that straddle a page boundary.
    pages = []
    axes = []
    for i in range(452,456):
        center, (v,n,c,idx,a,b) = data(i)
        top = (v+center)[c[:,2]>.48].reshape(2,-1,4,3).mean(0)
        axes.append(np.vstack((top[:,[0,3]].mean(1),top[-1,[1,2]].mean(0))))
    axis = np.vstack(axes)[::-1]
    def offset(x):
        weight = ramp(x,21197.,21205.) * ramp(x,21794.,21786.)
        return weight*(height(x)-np.interp(x,axis[:,0],axis[:,1]))

    for i in range(452,456):
        center,(v,n,c,idx,a,b) = data(i)
        v = v.copy()
        q = v+center
        x = q[:,0]
        keep = (x[idx]<west).any(1) | (x[idx]>east).any(1)
        used, remap = np.unique(idx[keep].ravel(),return_inverse=True)
        # Snap only the end section cut by the supplied model.
        x = np.where((x>=west)&(x<=east),np.where(x<21448,west,east),x)
        v[:,0] = x-center[0]
        v[:,1] += offset(q[:,0])
        joint = ramp(x,west-12,west)*ramp(x,east+12,east)
        lateral = q[:,2]-13106.
        stone = c[:,2]<.48
        width = np.interp(abs(lateral),[1.45,1.9,2.6],[1.75,2.18,2.9])
        v[:,2] += np.sign(lateral)*joint*np.where(stone,width-abs(lateral),.0325)
        surface = np.interp(abs(lateral),[1.45,1.9,2.6],[45.16,44.876,44.4])
        v[:,1] += joint*(np.where(stone,surface,45.4)-center[1]-v[:,1])
        for tip in (west,east):
            rail = used[(x[used]==tip)&~stone[used]]
            if len(rail):
                ends = v[rail]+center
                assert np.allclose(ends[:,1],45.4)
                assert np.allclose(np.unique(np.round(ends[:,2]-13106.,3)),[-.787,-.717,.717,.787],atol=.002)
                print('Sakura rail joint',tip,ends[:,1].mean())
        fields = [v[used],n[used],c[used],remap.astype('<i4')]
        for props in (a,b):
            px = props[:,3]+center[0]
            part = props.copy()
            part[:,7] += offset(px)
            fields.append(part[(px<west-.22)|(px>east+.22)])
        buf = struct.pack('<6I',*(f.nbytes for f in fields))+b''.join(f.tobytes() for f in fields)
        payload = zlib.compress(buf,6)
        pages.append(struct.pack('<III',i,len(buf),len(payload))+payload)
    (out/'approaches.bin').write_bytes(b''.join(pages))
    h = height(np.arange(21298,21639))-45.70
    (out.parent/'sleeper/rail.json').write_bytes(json.dumps(h.round(5).tolist()).encode())
    # Six-metre cell centres. Only grade the embankment, not the river,
    # viaduct, station square or surrounding town.
    grid = np.asarray(Image.open(folder/'高度图_16位.png'),float)/50.-200.
    x,z = np.mgrid[21197:21692,13096:13149]
    dist = abs(z-np.interp(x,line[:,0],line[:,1]))
    ix,iz = (x-20601)/6.,(z-12147)/6.
    sampled = np.zeros_like(ix)
    for j in range(2):
        for k in range(2):
            sampled += grid[iz.astype(int)+j,ix.astype(int)+k]*abs(ix%1+j-1)*abs(iz%1+k-1)
    weight = ramp(x,21197,21205)*ramp(x,21691,21685)*(1.-ramp(dist,2.6,5.6))
    y = np.minimum(sampled,height(x)-.61)
    y = np.where((x>=west)&(x<=east),np.minimum(y,44.8),y)
    (out/'formation.bin').write_bytes(np.dstack((y,weight)).astype('<f4').tobytes())


if __name__=='__main__':
    bake(Path(sys.argv[1]))
