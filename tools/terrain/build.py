"""Build Little Leaf's Godot heightfields from the original world atlas, in metres.
Usage: python tools/terrain/build.py path/to/world_data.tar.xz
"""
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tarfile
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shapely import Polygon, contains_xy

ROOT = Path(__file__).resolve().parents[2]
src = Path(sys.argv[1])
blob = src.read_bytes()
oid = hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest()
from littoral import EXTRA, bake, reconcile
names = ("高度图_16位.png", "水面高度图_16位.png",
         "海岸线.geojson", "河湖水面高度.json","道路.geojson","房子.geojson")
files = {}
with tarfile.open(fileobj=io.BytesIO(blob), mode="r|xz") as archive:
    for member in archive:
        name = Path(member.name).name
        if name in names + EXTRA:
            files[name] = archive.extractfile(member).read()

def field(name):
    raw = np.asarray(Image.open(io.BytesIO(files[name])))
    assert raw.dtype == np.uint16 and raw.shape == (2934,4668)
    return raw.astype('<f4') / 50 - 200

land = field(names[0])
water = field(names[1])
nr, nc = land.shape
from watershed import revise
revise(land,water,json.loads(files['道路.geojson'])['features'],
       json.loads(files['房子.geojson'])['features'],sys.argv[2] if len(sys.argv)>2 else None)
reconcile(land,water,files['海岸线.geojson'])
ocean = water == 0
inland = water > 0
dry = water == -200
assert (inland | ocean | dry).all()
assert np.all(water[inland] > land[inland])
print('height', land.min(), land.max(), 'wet cells above sea', (land[ocean]>0).sum(),
      'highest shore', land[ocean].max(), 'inland',inland.sum(),flush=True)
# Independent elevation channels. Extrapolate only the masked apron outside
# inland coverage to avoid a dip to zero along the perimeter during filtering.
surface = np.maximum(water,0)
for _ in range(3):
    surface = np.where(surface>0,surface,nd.maximum_filter(surface,3))
surface[ocean] = 0
surface = surface.astype('<f4')
assert np.array_equal(surface[inland],water[inland])

# Land cover is independent of the gameplay unlock regions. The original
# land0.npz is absent from #740. Calibrate the oasis edge to its overview
# (26 Dec, terrain sheet x=9..1739, y=7..1094), not to the whole district.
# Store metre coordinates so the material never samples map labels or roads.
x=np.arange(nc,dtype=np.float32)[None,:]*6+3
y=np.arange(nr,dtype=np.float32)[:,None]*6+3

def relief_patch(points):
    field=np.zeros_like(land)
    for cx,cy,rx,ry,w in points:
        # Separable bell, sampled in the same metric projection as export.py.
        field+=w*(np.exp(-((x-cx)/rx)**2)*np.exp(-((y-cy)/ry)**2))
    return field

def oasis():
    edge=Polygon([(11850,7110),(12670,6430),(13230,6260),(13760,5390),
                  (14500,5540),(15250,5860),(15620,6180),(16340,6270),
                  (16600,6920),(16360,7590),(15850,8210),(15450,8610),
                  (14400,8650),(13550,8180),(13040,8170),(12430,7700)])
    core=contains_xy(edge,x,y).astype(np.float32)
    spread=nd.gaussian_filter(core,33.)
    # Same southern and eastern falloff as nterr.py. Leave the southern
    # peninsula, eastern cape and stream banks green.
    return spread*np.clip(1.25-(x-15800)/1500,0,1)*np.clip(1.2-(y-8700)/600,0,1)

dryland=oasis()
snowfields=relief_patch([(11450,3045,560,720,1),(10800,2358,900,500,.8),
                         (14235,3105,900,700,.55),(10170,972,700,500,.5),
                         (8100,1458,600,500,.6),(12510,2358,900,600,.7)])
# Keep tree crowns separate from the terrain.
cover=np.zeros((nr,nc,4),np.uint8)
cover[:,:,0]=np.rint(dryland*255)
cover[:,:,1]=np.rint(np.minimum(1,snowfields)*255)
cover[:,:,2]=bake(land,water,files,sys.argv[3] if len(sys.argv)>3 else None)
cover[:,:,3] = np.where(inland,255,0)
# Broad ridges, valley occlusion and beach width; sample around each original post.
# Sun from the southwest, with longer shadows across the northern ridges.
# Bake height occlusion independently from elevation; no terrain flattening.
shadow=np.zeros_like(land)
for i in [2,4,6,8,12,16,22,32,46,64,90,126,180,256]:
    j = i//2
    rise = land[j:,:-i]-land[:-j,i:]
    np.maximum(shadow[:-j,i:], (rise-3.35*i)/(8+.54*i), out=shadow[:-j,i:])
coast = np.zeros_like(cover)
coast[:,:,0] = (nd.gaussian_filter(np.minimum(shadow,1),1.34)*255).astype(np.uint8)
coast[:,:,1] = np.rint(nd.gaussian_filter(ocean.astype(np.float32),.56)*255)
coast[:,:,2] = np.rint(nd.gaussian_filter(inland.astype(np.float32),.81)*255)
# The sea palette in #740 uses distance to shore, not bed depth.
# Small islets get a narrow reef without turning entire straits turquoise.
labels,count=nd.label(~ocean)
big=(np.bincount(labels.ravel())[labels]*36>400000)&(~ocean)
offshore=nd.distance_transform_edt(~big).astype(np.float32)*(6/9)
reef=nd.distance_transform_edt(ocean|big).astype(np.float32)*(6/216)
coast[:,:,3]=np.rint(np.minimum(1.,nd.gaussian_filter(
    offshore*(1.-.93*np.exp(-reef**1.3)),4)/330.)*255.)
del labels,big,offshore,reef,snowfields,dryland

details=np.zeros_like(cover)
details[:,:,0]=np.rint(np.clip(.5+(land-nd.gaussian_filter(land,3))/29,0,1)*255)
details[:,:,1]=np.rint(np.clip(.5+(land-nd.zoom(nd.gaussian_filter(land[::2,::2],12),2,order=1))/105,0,1)*255)
details[:,:,2]=np.rint(np.clip(nd.distance_transform_edt(~ocean)/22,0,1)*255)
details[:,:,3]=np.rint(np.clip(nd.distance_transform_edt(~inland)/24,0,1)*255)
# Keep unaltered bed below the surface. Record tile bounds for view culling.
tiles=[]
for j in range(0,nr-1,128):
    for i in range(0,nc-1,128):
        sl = np.s_[j:j+129,i:i+129]
        tiles.append([i,j, float(land[sl].min()),float(land[sl].max()),bool(inland[sl].any()),bool(ocean[sl].all())])
meta=dict(blob=oid,spacing=6,width=nc,rows=nr,minimum=float(land.min()),peak=float(land.max()),
          islands=len(json.loads(files['海岸线.geojson'])['features']),tiles=tiles)
courses=json.loads(files['河湖水面高度.json'])
for key in ['河','湖']:
    meta[key]=len(courses[key])
print('water bodies',meta['河'],meta['湖'],meta['islands'],'tiles',len(tiles),flush=True)
for river in courses['河']:
    z=np.array(river['线形'])[:,2]
    assert np.all(np.diff(z)<=.001)
# Round-trip test every sample and the manifest prior to replacing the resource.
out=ROOT/'game/terrain/archipelago.bin'
with out.with_suffix('.tmp').open('wb') as fp:
    for raw in (json.dumps(meta,separators=(',',':')).encode(),land.tobytes(),surface.tobytes(),cover.tobytes(),details.tobytes(),coast.tobytes()):
        block=zlib.compress(raw,4)
        assert zlib.decompress(block)==raw
        fp.write(struct.pack('<II',len(raw),len(block)))
        fp.write(block)
out.with_suffix('.tmp').replace(out)
print('wrote',out.stat().st_size,'bytes',oid)
