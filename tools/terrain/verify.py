"""Check archived elevations, wet cells, islands, tile coverage and flight clearance."""
import ast
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tarfile
import zlib

import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
from shapely.geometry import shape

root = Path(__file__).resolve().parents[2] / 'game/terrain'
blob = Path(sys.argv[1]).read_bytes()
from littoral import EXTRA,bake,reconcile
files = {}
with tarfile.open(fileobj=io.BytesIO(blob), mode='r|xz') as archive:
    for member in archive:
        name = Path(member.name).name
        if name in EXTRA+('高度图_16位.png','水面高度图_16位.png','海岸线.geojson','河湖水面高度.json','道路.geojson','房子.geojson'):
            files[name] = archive.extractfile(member).read()

def read_block(fp):
    n, packed = struct.unpack('<II',fp.read(8))
    raw = zlib.decompress(fp.read(packed))
    assert len(raw) == n
    return raw

with (root/'archipelago.bin').open('rb') as fp:
    meta = json.loads(read_block(fp))
    assert hashlib.sha1(b'blob %d\0' % len(blob)+blob).hexdigest() == meta['blob']
    rows,cols = meta['rows'],meta['width']
    assert meta['spacing'] == 6
    land, water = (np.frombuffer(read_block(fp),'<f4').reshape(rows,cols) for _ in range(2))
    zones, details, coast = (np.frombuffer(read_block(fp),np.uint8).reshape(rows,cols,4) for _ in range(3))
    assert not fp.read(1)

def source(name):
    return np.asarray(Image.open(io.BytesIO(files[name]))).astype('<f4') / 50 - 200

original=source('高度图_16位.png')
expected=original.copy()
from watershed import revise
revise(expected,source('水面高度图_16位.png'),json.loads(files['道路.geojson'])['features'],
       json.loads(files['房子.geojson'])['features'],None)

changed=np.nonzero(expected!=original)
assert (changed[0]>=1040).all() and (changed[0]<1150).all()
assert (changed[1]>=2325).all() and (changed[1]<2587).all()
ref = source('水面高度图_16位.png')
reconcile(expected,ref,files['海岸线.geojson'])
prior=expected.copy()
assert np.array_equal(zones[:,:,2],bake(expected,ref,files))
assert np.array_equal(land,expected)
regraded=land!=prior
assert not regraded[ref>0].any()
assert not np.any(land[ref==0]>=0) and not np.any(land[ref==-200]<=0)
assert np.array_equal(land[regraded]>0,prior[regraded]>0)
assert np.max(np.abs(land-prior))<4.
wet = ref >= 0
assert np.array_equal(water[wet],ref[wet])
assert np.array_equal(zones[:,:,3],(ref>0)*255)
assert ((ref>0) | (ref==0) | (ref==-200)).all()
print(meta['blob'], land.size,'elevations verified including',len(changed[0]),'local revisions',land.min(),land.max(),wet.sum(),'water levels matched')
# Keep unlocked land and terrain surfaces independent. No baked crown tint.
assert zones[:,:,2].max()>220 and not zones[:,:,2][ref>0].any()
assert (original[ref==0]<0).all()
assert np.count_nonzero(zones[2619:2718,912:1030,2]>85)>250
sand = zones[:,:,0] >= 115
assert sand[7600//6,14800//6] and not sand[9500//6:,:].any()
assert not sand[:,17500//6:].any()
assert coast[14500//6,2800//6,3] > 130
print('sand weight >= 0.45, dry land only: %.3f km2' % ((sand & ~wet).sum()*36e-6))
sea = ref==0
rim = sea & (land>0)
dist = distance_transform_edt(sea)*meta['spacing']
print('sea posts above 0:',int(rim.sum()),'farthest from non-sea: %.1f m' % dist[rim].max(initial=0))
peak_rim = np.unravel_index(np.argmax(np.where(rim,land,-1)),land.shape)
if rim.any():print('highest at X=%d Z=%d: %.2f m, %.1f m from non-sea' % (peak_rim[1]*6+3,peak_rim[0]*6+3,land[peak_rim],dist[peak_rim]))
print('dry posts below or at zero:',int(((~wet)&(land<=0)).sum()))
assert not ((ref>0)&(land>=water)).any()
# Optional diagnostic CSV. The raw terrain and the water layer share pixel centres.
if len(sys.argv)>2:
    j,i=np.where(rim)
    by_height=np.argsort(-land[j,i],kind='stable')
    np.savetxt(sys.argv[2],np.column_stack((i*6+3,j*6+3,land[j,i],dist[j,i]))[by_height],
               fmt=['%d','%d','%.2f','%.2f'],delimiter=',',comments='',
               header='x_east_m,y_south_m,bed_above_sea_m,distance_to_non_sea_m')
tiles = meta['tiles']
assert [(t[0],t[1]) for t in tiles] == [(x,y) for y in range(0,rows-1,128) for x in range(0,cols-1,128)]
for i,j,lo,hi,river,sea_only in tiles:
    sl = np.s_[j:j+129,i:i+129]
    assert (lo,hi) == (land[sl].min(),land[sl].max())
    assert river == (ref[sl]>0).any() and sea_only == (ref[sl]==0).all()
polys = json.loads(files['海岸线.geojson'])['features']
assert len(polys)==meta['islands']
for f in polys:
    p = shape(f['geometry']).representative_point()
    assert land[int(p.y/6),int(p.x/6)]>0
courses = json.loads(files['河湖水面高度.json'])
for k in ('河','湖'):
    assert len(courses[k])==meta[k]
for r in courses['河']:
    assert (np.diff(np.array(r['线形'])[:,2])<=.001).all()
print(len(tiles),'tiles',len(polys),'coastal polygons',meta['河'],'rivers',meta['湖'],'lakes')
gd = (root/'world.gd').read_text(encoding='utf-8')
tour = ast.literal_eval(gd.split('const TOUR=')[1].split('const DETAIL=')[0].strip())
clearance = []
for seconds,a,_,b,_ in tour:
    for x,y,z in np.linspace(a,b,seconds*30,endpoint=False):
        i,j = int((x-3)/6),int((z-3)/6)
        # Bound the coarsest sampled cell, including an 8-post rim.
        sl = np.s_[max(0,j-8):j+10,max(0,i-8):i+10]
        ground = max(land[sl].max(),water[sl].max()) if land[sl].size else 0
        clearance.append(y-ground)
assert min(clearance)>40
print(len(clearance),'camera frames, minimum clearance bound %.2f m' % min(clearance))

banks=np.frombuffer(zlib.decompress((root/'banks.bin').read_bytes()),'u1').reshape(rows,cols,2)
assert not banks[:,:,0][sea].any()
assert np.all(banks[:,:,0][ref>0] > 0)
assert (root/'minerals.bin').stat().st_size==1024*1024*4
assert np.count_nonzero(banks[:,:,1]) and not np.any((banks[:,:,1]!=0)&(banks[:,:,1]!=255))
detail = ast.literal_eval(gd.split('const DETAIL=')[1].split('var itinerary')[0].strip())
minimum=[]
for seconds,a,_,b,_ in detail:
    for x,y,z in np.linspace(a,b,seconds*30,endpoint=False):
        i,j = int((x-3)/6),int((z-3)/6)
        # Clamped two-axis interpolation is bounded by these four posts.
        # Include relief (+0.875 m), bank corrections (+1.65 m) and the near plane.
        sl=np.s_[j:j+2,i:i+2]
        minimum.append(y-max(land[sl].max(),water[sl].max())-2.525-max(1.,y*.002))
assert min(minimum)>0
print(len(minimum),'detail frames, clearance after near plane %.2f m' % min(minimum))

coast_flight = ast.literal_eval(gd.split('const COAST=')[1].split('const VALLEY=')[0].strip())
separation=[]
for sec,a,_,b,_ in coast_flight:
    for x,y,z in np.linspace(a,b,30*sec,endpoint=False):
        i,j=int((x-3)/6),int((z-3)/6)
        sl=np.s_[j:j+2,i:i+2]
        separation.append(y-max(land[sl].max(), water[sl].max())-max(1.,y*.002))
assert min(separation)>0
print(len(separation),'coast camera frames, clearance %.2f m' % min(separation))

# Extra surfaces in Red Rock must leave the camera paths clear.
gorge = ast.literal_eval(gd.split('const CANYON=')[1].split('const TOUR=')[0].strip())
with (root/'canyon.bin').open('rb') as fp:
    local = np.frombuffer(read_block(fp), 'u1').reshape(660,1572,4)
    shadow = np.frombuffer(read_block(fp), '<f2').reshape(1824,3584)
    contact = np.frombuffer(read_block(fp), 'u1').reshape(660,1572)
    roof = np.frombuffer(read_block(fp), '<f2').reshape(660,1572)
    rim_field = np.frombuffer(read_block(fp), 'u1').reshape(660,1572,4)
    points = np.frombuffer(read_block(fp), '<f4').reshape(-1,3)
    faces = np.frombuffer(read_block(fp), '<i4').reshape(-1,3)
    wall_count, = struct.unpack('<I',read_block(fp))
    wall_normals = np.frombuffer(read_block(fp),'<f4').reshape(-1,3)
    assert not fp.read(1)
assert 0<wall_count<len(points) and wall_normals.shape==points.shape
assert np.isfinite(wall_normals).all()
# The sculpted escarpment and the freestanding summits share a surface
# wherever the source ridges join. No forest of separate capped posts.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
rock = faces[faces[:,0]<wall_count]
assert rock.max()<wall_count
a,b = np.vstack([rock[:,:2],rock[:,1:]]).T
graph = coo_matrix((np.ones(len(a),'u1'),(a,b)),shape=(wall_count,wall_count))
_,labels = connected_components(graph,directed=False)
sizes = np.bincount(labels)
print('Wall component sizes',np.sort(sizes)[::-1][:18])
assert sizes.max()>wall_count*.80
assert np.allclose(np.linalg.norm(wall_normals,axis=1),1,atol=.001)
assert not local[[0,-1],:,0].any() and not local[:,[0,-1],0].any()
assert all(np.isfinite(a).all() for a in (shadow,roof,points))
assert contact.max() and shadow.max()>100
assert faces.min()==0 and faces.max()==len(points)-1
tri = points[faces]
assert np.all(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>0)
spec = json.loads(Path(__file__).with_name("canyon.json").read_text())
assert len(spec["B"])==12
for x,z,r,*_ in spec["B"]:
    assert roof[z-6240,x-13950] >= land[z//6,x//6]
    assert local[z-6240,x-13950,0] > 200
rim_flight = ast.literal_eval(gd.split('const RIM=')[1].split('const CANYON=')[0].strip())
assert 0<rim_field[...,0].max()<255
for x,z,*_ in spec['B']:
    assert rim_field[z-6240,x-13950,0]==0
for x,z in spec['W1']:
    assert rim_field[z-6240,x-13950,0]==0
assert np.count_nonzero(rim_field[...,0])>10000
assert not rim_field[[0,-1],:,:2].any() and not rim_field[:,[0,-1],:2].any()
wall_flight = ast.literal_eval(gd.split('const WALL=')[1].split('const RIM=')[0].strip())
valley_flight = ast.literal_eval(gd.split('const VALLEY=')[1].split('const WALL=')[0].strip())
for path in [valley_flight, gorge, rim_flight, wall_flight, detail, tour]:
    margin = []
    for sec,a,_,b,_ in path:
        for x,y,z in np.linspace(a,b,sec*30,endpoint=False):
            if 13950<=x<15522 and 6240<=z<6900:
                margin.append(y-float(roof[int(z-6240),int(x-13950)])-max(1.,y*.002))
    if margin:
        assert min(margin)>0
        print(len(margin),'frames above Red Rock, margin after near plane %.2f m' % min(margin))
print('Red Rock:',len(points),'vertices,',len(faces),'triangles, 12 buttes')

# The relief strip is local. Its UVs encode survey metres and signed shore
# distance (bed) or actual depth (surface). Water must be downhill throughout.
with (root/'valley.bin').open('rb') as fp:
    atlas = np.frombuffer(read_block(fp),'u1').reshape(660,1572,4)
    roots = np.frombuffer(read_block(fp),'u1').reshape(1980,4716)
    assert atlas[...,0].max() and roots.max()
    assert not atlas[[0,-1],:,3].any() and not atlas[:,[0,-1],3].any()
    for layer in ('bed','creek'):
        pos = np.frombuffer(read_block(fp),'<f4').reshape(-1,3)
        indices = np.frombuffer(read_block(fp),'<i4').reshape(-1,3)
        uv = np.frombuffer(read_block(fp),'<f4').reshape(-1,2)
        assert np.isfinite(pos).all() and np.isfinite(uv).all()
        assert len(uv)==len(pos) and indices.min()>=0 and indices.max()<len(pos)
        assert (pos[:,0]>=13950).all() and (pos[:,0]<15522).all()
        assert (pos[:,2]>=6240).all() and (pos[:,2]<6900).all()
        if layer=='bed':
            length = uv[:,0].max()
            bed_xyz = pos
        else:
            wet = uv[:,1]>0
            assert wet.any() and length-uv[wet,0].max()>=150
            assert (np.diff(pos[np.argsort(uv[:,0]),1])<=0).all()
            from scipy.spatial import cKDTree
            offset,match = cKDTree(bed_xyz[:,[0,2]]).query(pos[wet][:,[0,2]])
            assert not offset.any()
            assert np.allclose(pos[wet,1]-bed_xyz[match,1],uv[wet,1],atol=.00002)
            print("Downhill seep, dry runout %.1f m" % (length-uv[wet,0].max()))
    total = 0
    foliage, cobbles = [], []
    def uint():
        return struct.unpack('<I',fp.read(4))[0]
    for _ in range(uint()):
        pos = np.frombuffer(read_block(fp),'<f4').reshape(-1,3)
        rgba=np.frombuffer(read_block(fp),'u1').reshape(-1,4)
        assert len(rgba)==len(pos)
        indices = np.frombuffer(read_block(fp),'<i4').reshape(-1,3)
        assert indices.min()>=0 and indices.max()<len(pos)
        for _ in range(uint()):
            rows = np.frombuffer(read_block(fp),'<f4').reshape(-1,16)
            assert np.isfinite(rows).all() and (rows[:,5]>0).all()
            centers=rows[:,[3,11]]
            radius=np.hypot(rows[:,0],rows[:,8])
            if rgba[:,3].any():
                assert (rows[:,15]>=0).all()
                foliage.append(np.column_stack((centers,radius)))
            if (rows[:,15]<0).any():
                assert (rows[:,15]==-1).all() and not rgba[:,3].any()
                cobbles.append(np.column_stack((centers,radius)))
            total+=len(rows)
    assert total>0 and not fp.read(1)
    plants,rocks=np.vstack(foliage),np.vstack(cobbles)
    pairs=cKDTree(rocks[:,:2]).sparse_distance_matrix(
        cKDTree(plants[:,:2]),3.1,output_type='ndarray')
    # Recheck rounded, serialized positions with 2 mm tolerance.
    clearance=pairs['v']-.60*rocks[pairs['i'],2]-.52*plants[pairs['j'],2]
    assert clearance.min()>=-.002
    print("Bank stones",len(rocks),"plant base clearance check passed")
    print("Valley 3D instances",total)
