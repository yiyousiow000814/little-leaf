"""Signed inland shoreline distance, independent of the height and sea inputs."""
import io
import json
from pathlib import Path
import sys
import tarfile
import zlib

import numpy as np
from scipy.ndimage import maximum_filter
from shapely import contains_xy, distance, points, prepare, union_all
from shapely.geometry import shape
from PIL import Image

root=Path(__file__).resolve().parents[2]
with tarfile.open(sys.argv[1],'r|xz') as arc:
    for entry in arc:
        if entry.name.endswith('水面.geojson'):
            polygons=json.loads(arc.extractfile(entry).read())['features']
        if entry.name.endswith('水面高度图_16位.png'):
            surface=np.asarray(Image.open(io.BytesIO(arc.extractfile(entry).read())))
inland=surface>10000
assert surface.shape==(2934,4668)
features=[shape(f['geometry']) for f in polygons]
assert len(features)==18
bodies=union_all(features)
# 6 m post interval with extra apron. Exclude the sea, including outfalls.
field=np.zeros(surface.shape,np.float32)
lake=np.zeros(surface.shape,np.uint8)
for f,poly in zip(polygons,features):
    if f["properties"]["kind"]!="lake":continue
    x0,y0,x1,y1=poly.bounds
    i,j,k,l=max(0,int(x0/6)-4),max(0,int(y0/6)-4),int(x1/6)+5,int(y1/6)+5
    sub=lake[j:l,i:k]
    prepare(poly)
    sub[contains_xy(poly,np.arange(i,k)[None,:]*6+3,np.arange(j,l)[:,None]*6+3)]=255
lake=maximum_filter(lake,size=9)
for poly in getattr(bodies,'geoms',[bodies]):
    x0,y0,x1,y1=poly.bounds
    i,j,k,l=max(0,int(x0/6)-4),max(0,int(y0/6)-4),int(x1/6)+5,int(y1/6)+5
    sub=field[j:l,i:k]
    prepare(poly)
    inside=contains_xy(poly,(np.arange(sub.shape[1])+i)*6+3,
                       (np.arange(sub.shape[0])[:,None]+j)*6+3)
    sub[inside]=1.
# Use a spatial index on individual segments rather than scanning a whole river.
from shapely import STRtree, get_parts, get_rings, linestrings
segs=[]
for ring in get_rings(get_parts(bodies)):
    coords=np.asarray(ring.coords)
    segs.append(np.stack([coords[:-1],coords[1:]],axis=1))
tree=STRtree(linestrings(np.concatenate(segs)))
y,x=np.where((maximum_filter(inland,size=9)| (field>0)) & (surface!=10000))
pos=points(x*6.+3.,y*6.+3.)
d=distance(pos,tree.geometries[tree.nearest(pos)])
signed=np.where(field[y,x]>0,d,-d)
# 10 samples per metre within 12.7 m of either bank.
out=np.zeros(field.shape,np.uint8)
out[y,x]=np.rint(np.clip(128+signed*10,0,255))
assert not out[surface==10000].any()
# Wide bends must use one continuous contour. A fallback to the wet raster
# is only needed in streams whose half-width is less than one post.
wide=np.maximum(lake,(maximum_filter(out,size=5)>=188).astype(np.uint8)*255)
print('river/lake posts',len(d),'different inside flags',((out>128)!=inland).sum())
(root/'game/terrain/banks.bin').write_bytes(zlib.compress(np.stack([out,wide],axis=-1).tobytes(),6))
