"""Red Rock relief for the Godot terrain scene. Run after build.py.

canyon.json contains C, B, W1 from #740 generator/canyon.py
(blob 4bd168e25ffc5189ca342463601e5925a967af0d). The world DEM, not
a new height model, determines where exposed rock starts and ends.
"""
from pathlib import Path
import json
import struct
import zlib
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parents[2] / 'game/terrain'
design = json.loads(Path(__file__).with_suffix('.json').read_text())
rng = np.random.default_rng(740)
X, Z = 13950, 6240
H, W = 660, 1572


def block(f):
    n, m = struct.unpack('<II', f.read(8))
    data = zlib.decompress(f.read(m))
    assert len(data) == n
    return data


def put(f, raw):
    packed = zlib.compress(raw, 6)
    f.write(struct.pack('<II', len(raw), len(packed)))
    f.write(packed)


with (root/'archipelago.bin').open('rb') as f:
    meta = json.loads(block(f))
    dem = np.frombuffer(block(f), '<f4').reshape(meta['rows'], meta['width'])


def height(x, z):
    return nd.map_coordinates(dem, [(z-3)/6, (x-3)/6], order=1)


def curve(knots):
    p = np.array(knots, float)
    for _ in range(4):
        a, b = p[:-1], p[1:]
        p = np.vstack((p[0], np.stack((.75*a+.25*b, .25*a+.75*b), 1).reshape(-1, p.shape[1]), p[-1]))
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
    s = np.arange(0, length[-1], .4)
    points = np.column_stack([np.interp(s, length, col) for col in p.T])
    dist, idx = cKDTree(points[:, :2]).query(np.stack((xx, zz), -1))
    return dist, s[idx], points[idx]


def fade(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


zz, xx = np.mgrid[Z:Z+H, X:X+W]
y = height(xx, zz)
d, _, mid = curve(design['C'])
floor = nd.gaussian_filter(mid[..., 3], 8)
width = nd.gaussian_filter(mid[..., 2], 6)
distance, s, wash = curve(design['W1'])
# Signed distance lets the runnel slip between alternating gravel bars.
side = np.where(zz >= wash[...,1], 1, -1)
signed = distance*side
channel = signed + 2.1*np.sin(s/12)+.83*np.sin(s/5.4)+.31*np.cos(s/2.7)
channel *= .92+.25*np.sin(s/16)+.18*np.cos(s/5)
bed = distance / (1+.32*np.sin(s/37)+.2*np.sin(s/13+1))
# Mask follows the actual cut, including irregular recesses beyond the design axis.
slope = np.hypot(*np.gradient(y))
exposed = (slope > 1.21) & (d < width*1.42+16)
inside = (d < width*1.23) & (y < floor+10)
edge = np.minimum.reduce([xx-X, X+W-1-xx, zz-Z, Z+H-1-zz])
# Fractional rock exposure continues over the shoulders of dry tributaries.
halo = nd.distance_transform_edt(~(exposed | inside))
alpha = np.maximum(fade(1-halo/38),.58*fade(1-halo/86))*fade(edge/21)
lip = nd.gaussian_filter(nd.maximum_filter(y, 75), 9)
# Use a common datum through the central bowl for continuous beds on separate towers.
thickness = np.maximum(lip-floor, np.interp(xx,[14000,14432,14700,15000,15522],[40,91,92,70,60]))
# Flat tops are also exposed sandstone, including the broad centres far from an edge.
outer = np.ones_like(y)
for x,z,r,_,elongation,angle in design["B"]:
    dx,dz = xx-x,zz-z
    a,b = np.cos(angle),np.sin(angle)
    radial = np.hypot((dx*a+dz*b)/elongation,dz*a-dx*b)
    alpha = np.maximum(alpha,fade((r+8-radial)/8))
    outer = np.minimum(outer,fade((radial-r-10)/10))
mask = np.stack((alpha, np.clip(.5+channel/48,0,1), floor/255, thickness/255), -1)
mask = np.rint(np.clip(mask,0,1)*255).astype('u1')

# Follow the upper break of the measured wall, not a fixed distance to the
# valley centre. Keep the original DEM and the valley floor intact.
local_high = nd.maximum_filter(y, 21)
crest = (exposed & (outer>.2) & (y>floor+14) & (local_high-y<11) &
         (y-nd.minimum_filter(y,23)>12))
to_crest = nd.distance_transform_edt(~crest)
def weather(scale,seed):
    lattice = np.random.default_rng(seed).normal(size=(H//scale+4,W//scale+4))
    return nd.map_coordinates(lattice,[(zz-Z)/scale+1,(xx-X)/scale+1],order=3)

weathering = np.clip(weather(14,521)*1.9+weather(5,522)*.8,-4.,4.)
shelf = outer*fade((17-to_crest+weathering)/11)*fade((y-floor-9)/13)*fade(edge/16)
# Vary the width of the exposed sandstone extending onto the plateau.
apron = outer*fade((43-to_crest+weathering*2)/32)*fade((y-floor-7)/14)*fade(edge/16)
# Sand islands between red rock outcrops continue the layers past the main rim.
islands = fade((weather(22,618)+.52*weather(8,619)+.3)*.85)
apron = np.maximum(apron,.72*islands*fade((76-to_crest)/46)*outer*
                   fade((y-floor-12)/22)*fade(edge/25))
# Conservative terrace: build out from the high side by a few metres,
# then drop back into the existing rock wall. No ledge in the channel.
lip_high = nd.gaussian_filter(nd.maximum_filter(y,13),1.35)
relief = np.clip(lip_high-y,0,16)
joint = np.tanh(weather(6,740)*2.4)+.36*weather(3,741)
cap = np.maximum(0,relief*(.74+.075*joint)+.62+.35*joint)*shelf
# Broken flags use the same continuous sheet as the crest. No separate
# horizontal disks intersect the plateau or project through its sand cover.
flags = fade((weather(4,955)+.45*weather(2,956)-.25)*1.6)
cap = nd.gaussian_filter(cap,.9)*fade((distance-8)/6)+apron*flags*.58
# Accumulation below major drops. Recesses catch deeper fans, while the
# wash and the original summit elevations stay clear.
source = exposed & (y-floor>17) & (outer>.8)
runout = nd.distance_transform_edt(~source)
fan = 15.5-.63*runout+2.7*weather(29,823)+.65*weather(5,824)
talus = np.clip(fan-(y-floor),0,11)*fade((distance-10)/12)*alpha*outer
cap = np.maximum(cap,nd.gaussian_filter(talus,1.1)*fade((distance-8)/4)*outer)
# Match the regular 2 m mesh used for the gorge in close views.
top_y = y+cap
gz,gx = np.gradient(nd.gaussian_filter(top_y,1.17))
norm = np.sqrt(1+gx*gx+gz*gz)
assert cap.max()<18
# 1 m samples, 7 cm vertical precision. G also covers the flat butte tops.
rim = np.stack((cap/18,np.maximum(apron,1-outer),.5-.5*gx/norm,.5-.5*gz/norm),-1)
rim = np.rint(rim*255).astype('u1')

pieces = []
def shell(x, z, outline, levels, tilt=0.):
    # Buried scree only, with a chipped bevel tapering into the top.
    levels = np.asarray(levels)
    n, k = len(outline), len(levels)
    ring = outline[None,:,:]*levels[:,None,1:2]
    ring *= 1+rng.uniform(-.047,.047,(k,n,1))
    verts = np.empty((k,n,3))
    verts[:,:,[0,2]] = ring + (x,z)
    verts[:,:,1] = levels[:,0,None] + tilt*ring[:,:,0]
    # A tilted, uneven crown (the last two rings share the same relief).
    h = levels[-1,0]-levels[-2,0]
    verts[-2:,:,1] += h*.35*np.sin(2.5*outline[:,0]+1.6*outline[:,1])
    row = np.arange((k-1)*n).reshape(-1,n)
    nxt = np.roll(row, -1, 1)
    sides = np.stack((row,nxt,row+n,row+n,nxt,nxt+n),-1).reshape(-1,3)
    cap = np.arange(n)
    faces = np.stack((np.full(n,k*n),cap,np.roll(cap,-1)),1)
    points = np.vstack((verts.reshape(-1,3),verts[0].mean(0),verts[-1].mean(0)))
    pieces.append((points,np.vstack((sides,faces[:,::-1],faces+[1,(k-1)*n,(k-1)*n]))))


def shape(r, ratio, rot, n):
    a = (np.arange(n)+rng.uniform(-.24,.24,n))*2*np.pi/n
    u, v = np.cos(a), np.sin(a)
    # Broad joint faces with chipped corners.
    mag = r*rng.uniform(.88,1.08,n)/(.42+.58*np.maximum(abs(u),abs(v)))
    return (np.column_stack((ratio*u, v))*mag[:,None]) @ np.array([
        [np.cos(rot),np.sin(rot)],[-np.sin(rot),np.cos(rot)]])


def cliff_sheet():
    """Remesh steep ground in 3D so strata wrap around bends in a single sheet."""
    from skimage.measure import marching_cubes
    # Sample all elevations on the same lattice. Crossing an elevation band
    # inserts extra vertices on cliffs without tessellating the whole world.
    pitch = 2
    # Retain table-like summits even on the narrow buttes where a 6 m
    # survey smooths the last few metres into a dome.
    surface = top_y.copy()
    for x,z,r,_,elongation,angle in design["B"]:
        bounds = np.s_[z-Z-50:z-Z+51,x-X-50:x-X+51]
        a,b = np.cos(angle),np.sin(angle)
        u,w = xx[bounds]-x,zz[bounds]-z
        du,dw = (u*a+w*b)/elongation,w*a-u*b
        radial = .18*np.hypot(du,dw)+.82*np.maximum.reduce((
            abs(du),abs(dw),abs(.62*du+.69*dw),abs(.74*du-.56*dw)))
        crown = y[z-Z,x-X]+.8+.048*du+.18*weathering[bounds]
        shoulder = fade((r+3-radial+weathering[bounds]*.35)/3.7)
        surface[bounds] += shoulder*np.maximum(0.,crown-surface[bounds])
    upper = surface[::pitch,::pitch].astype('f4')
    heights = np.arange(66, np.ceil(upper.max())+4, pitch, dtype='f4')
    grid = upper[None,:,:]-heights[:,None,None]
    v, tri, _, _ = marching_cubes(grid, 0, allow_degenerate=False)
    del grid
    v = v[:,[2,0,1]].astype(float)*pitch
    v[:,1] += heights[0]
    def at(data):
        return nd.map_coordinates(data, [v[:,2],v[:,0]], order=1)
    # All border vertices recede inside the underlying terrain. The twelve
    # mapped buttes use their original summit elevations and footprints.
    strength = fade((at(alpha)-.1)/.71)*fade((at(distance)-7)/9)
    rel = v[:,1]-at(floor)
    strength *= fade((rel-4)/10)
    face = nd.gaussian_filter(np.minimum(1.,np.hypot(gx,gz)),3)
    strength *= np.maximum(fade((at(face)-.18)/.61),1-at(outer))
    tri = tri[np.any(strength[tri]>.015,axis=1)]
    used, tri = np.unique(tri,return_inverse=True)
    tri = tri.reshape(-1,3)
    v, strength, rel = v[used], strength[used], rel[used]
    # Erode laterally in the downhill direction. A continuous 3D noise field
    # lets recesses spread along beds and die away before reaching the rim.
    dz, dx = np.gradient(nd.gaussian_filter(surface,3.1))
    normal = np.column_stack((-at(dx),np.ones(len(v)),-at(dz)))
    normal /= np.linalg.norm(normal,axis=1,keepdims=True)
    def field(sx, sy, seed):
        freq = v/np.array([sx,sy,sx])
        freq[:,1] -= heights[0]/sy
        shape = np.ceil(freq.max(axis=0)).astype(int)+4
        cells = np.random.default_rng(seed).normal(size=shape)
        return nd.map_coordinates(cells, freq.T+1, order=3)
    macro = field(34,23,370)
    joint = field(13,33,371)
    grain = field(6,4.7,372)
    erosion = field(19,8,373)
    # Tilt and bend beds together. Strong caprock retreats in broad steps,
    # softer beds recede in concave scoops. No periodic vertical ribs.
    bed_y = v[:,1]+1.42*field(39,71,374)+.31*grain
    rock = np.interp(bed_y,
        [76,91,98,102,109,116,120,122,132,137,139,145,151,157,160,163,170,178,185,195,199,207,225],
        [0,1.3,2.6,.5,-.8,1.4,1.7,-.8,-1.6,1.3,1.5,-.4,-.6,1.3,1.6,-1.4,-.4,1.2,-.3,-1,1.6,-1,0])
    groove = np.exp(-np.square((joint+.16*erosion)/.31))*fade((macro+1.)*.76)
    # Differential weathering on broken, resistant beds. Each can run out
    # laterally. A broad talus shoulder grows only at the foot of the wall.
    ledge = np.zeros(len(v))
    step = np.zeros(len(v))
    for seed,(h,width,rise) in enumerate([(99,6,2.9),(117,4,2.1),(135,8,4.1),
                                           (146,3,1.9),(162,6,3.4),(188,9,3.9)]):
        spread = field(46,61,410+seed)
        run = fade((spread+.76)*.91)
        cut = bed_y-h+1.8*spread
        ledge += run*rise*(fade((cut+width+1)/3.5)-fade((cut+.9)/2.2))
        step += run*cut*np.exp(-(cut/2.4)**2)
    block = np.tanh(field(17,13,379)*2.8)
    # Uneven joint sets, cut on a bias to the bedding. Broken corners
    # interrupt only a fraction of ledges, never every bed in a tower.
    p = v / [14,22,14]
    p[:,0] += .23*p[:,1]+.09*grain
    p[:,2] += .43*p[:,1]-.13*erosion
    lo,hi = p.min(0)-2,p.max(0)+2
    seeds = np.random.default_rng(386).uniform(lo,hi,(int(np.prod(hi-lo)),3))
    dist,_ = cKDTree(seeds).query(p,k=2)
    split = fade(1-(dist[:,1]-dist[:,0])/.25)
    breaks = fade(.62+.44*field(26,16,389))
    fracture = breaks*(1.15-2.85*split)
    butte = 1-at(outer)
    wear = (1-.56*butte)*(.7+.3*fade((joint+1)*.7))
    offset = (3.17 + 1.53*macro+.72*erosion+.43*grain+1.14*block+fracture
              +rock*(.66+.26*joint)*wear-2.41*groove+ledge*wear)
    # Vertical sandstone joints. Cut into a broad rock face in a few
    # places, then terminate the cut where the exposed hard bed ends.
    domain = v[:,[0,2]] + (v[:,1:2]-134)*[.098,-.045]
    domain += np.column_stack((.43*grain+.91*erosion,.62*grain+.92*macro))
    sites = np.random.default_rng(918).uniform([-35,-35],[W+35,H+35],(1850,2))
    distances, pair = cKDTree(sites).query(domain,k=2)
    separation = np.linalg.norm(sites[pair[:,0]]-sites[pair[:,1]],axis=1)
    gap = (distances[:,1]**2-distances[:,0]**2)/(2*separation)
    split = np.maximum(0,1-gap/np.clip(3.7+.88*joint,2.4,5.5))
    slab = (.23+.77*fade((field(52,74,848)+.73)*.78))*fade((rel-13)/14)
    plane = np.random.default_rng(640).uniform(-1.55,1.55,len(sites))[pair[:,0]]
    offset = offset*(1-.74*slab)+slab*(4.3+.89*macro+plane+
              .46*rock+.24*grain+.41*ledge-5.2*split)
    # Carry the crown's planar breaks down the tower. Work in the local
    # orientation of each butte, leaving small chipped and recessed edges.
    for x,z,r,_,elongation,angle in design["B"]:
        u,w = v[:,0]+X-x,v[:,2]+Z-z
        a,b = np.cos(angle),np.sin(angle)
        du,dw = (u*a+w*b)/elongation,w*a-u*b
        radius = np.hypot(du,dw)
        corner = np.maximum.reduce((abs(du),abs(dw),abs(.62*du+.69*dw),abs(.74*du-.56*dw)))
        amount = fade((r+10-radius)/8)*fade((radius-.49*r)/(.36*r))
        offset += amount*(.76*(radius-corner)-.94)
    offset -= .37*butte
    # Talus masks part of the basal seam without covering the dry wash.
    offset += 3.4*(1-fade((rel-9)/15))*fade((macro+1.)*.68)
    offset = np.clip(offset,.37,10.4)
    v[:,1] -= .78*strength*step*wear
    v[:,[0,2]] += normal[:,[0,2]]*(strength*offset)[:,None]
    v[:,1] += strength*(.85+.29*grain+.26*macro)*normal[:,1]-3.6*(1-strength)
    v[:,[0,2]] += [X,Z]
    # Relax tiny sliver triangles at grid crossings without rounding away benches.
    adjacent = np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
    a,b = np.vstack((adjacent,adjacent[:,::-1])).T
    count = np.bincount(a)
    for _ in range(2):
        average = np.stack([np.bincount(a,t[b])/count for t in v.T],axis=1)
        v += (.26-.12*breaks[:,None]-.08*slab[:,None])*(average-v)
    # Unfold small triangles at the tips of joints. Only relax vertices
    # whose incident faces point away from the local area-weighted normal.
    for _ in range(4):
        va,vb,vc = v[tri].transpose(1,0,2)
        area = np.cross(vb-va,vc-va)
        direction = np.zeros_like(v)
        for corners in tri.T:
            np.add.at(direction,corners,area)
        ref = direction[tri].sum(axis=1)
        folded = np.sum(ref*area,axis=1)<.22*np.linalg.norm(area,axis=1)*np.linalg.norm(ref,axis=1)
        affected = np.unique(tri[folded])
        average = np.stack([np.bincount(a,t[b])/count for t in v.T],axis=1)
        v[affected] += .52*(average[affected]-v[affected])
    return v,tri


pieces.append(cliff_sheet())

# Fallen slabs form fans at the toes of the cliffs, not an even scatter.
feet = np.argwhere((slope>.16)&(slope<1.1)&(alpha>.98)&(y-floor<13)&(distance>9))
for j,i in rng.permutation(feet)[:680]:
    size = rng.uniform(.75,3.8)
    for k in range(5):
        dx,dz = rng.normal(0,size*1.6,2)
        x,z = i+X+dx,j+Z+dz
        r = size*.69**k
        if not (1<x-X<W-2 and 1<z-Z<H-2) or distance[int(z-Z),int(x-X)]<r*1.6+6:
            continue
        base = height(np.array([x]),np.array([z]))[0]
        base += nd.map_coordinates(talus,[[z-Z],[x-X]],order=1)[0]
        cap = base+r*rng.uniform(.34,1.11)
        shell(x,z,shape(r,rng.uniform(.78,1.53),rng.uniform(0,3),7),
              [(base-r*1.8-1.1,.69),(base,1.03),(cap-.29*r,.82),(cap,.43)],tilt=rng.uniform(-.33,.33))

# River shingle is anchored to the recessed wash in valley.py.

# Small clusters of eroded chips on gently sloping parts of the rim.
shoulder = np.argwhere((apron>.52)&(slope<.36)&(to_crest<28)&(distance>20))
for j,i in rng.permutation(shoulder)[:360]:
    for radius in [rng.uniform(.65,1.6),.54,.34,.27]:
        col,row = i+rng.integers(-3,4),j+rng.integers(-3,4)
        if not (0<=col<W and 0<=row<H and apron[row,col]>.4 and slope[row,col]<.45):
            continue
        base = top_y[row,col]
        r = radius*rng.uniform(.21,.46)
        shell(X+col,Z+row,shape(radius,1.29,rng.uniform(0,3),6),
              [(base-2,1.25),(base+r*.12,.96),(base+r,.60)],tilt=rng.uniform(-.14,.14))

offsets = np.cumsum([0]+[len(v) for v,_ in pieces])
verts = np.vstack([v for v,_ in pieces]).astype('<f4')
indices = np.vstack([f+o for (_,f),o in zip(pieces, offsets)]).astype('<i4')
print(len(pieces),'pieces',len(verts),'vertices',len(indices),'triangles',flush=True)

# A local sun-space depth field. Splat only the highest samples along each light ray.
ceiling = np.zeros((H,W),np.float32)
depth = np.zeros((1824,3584),np.float32)
def project(x,h,z):
    i = np.rint(2*(x-13950+h)).astype(int)
    j = np.rint(2*(z-6000-.6*h)).astype(int)
    ok = (i>=0)&(i<depth.shape[1])&(j>=0)&(j<depth.shape[0])
    np.maximum.at(depth,(j[ok],i[ok]),h[ok])
    i,j = np.rint(x-X).astype(int),np.rint(z-Z).astype(int)
    ok = (i>=0)&(i<W)&(j>=0)&(j<H)
    np.maximum.at(ceiling,(j[ok],i[ok]),h[ok])

for a in range(Z,Z+H,20):
    row,col = np.mgrid[a:a+20:.5,X:X+W:.5]
    project(col,nd.map_coordinates(top_y,[row-Z,col-X],order=1,mode='nearest'),row)
tri = verts[indices]
length = np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=-1).max(axis=1)
for step in [2,4,8,16,32,64,128,256,512]:
    subset = tri[(length<=step*.47)&((length>step*.235)|(step==2))]
    if not len(subset):
        continue
    u,v = np.triu_indices(step+1)
    weights = np.stack((u,v-u,step-v),1).astype('f4')/step
    for batch in np.array_split(subset,1+len(subset)*len(u)//250000):
        project(*(weights@batch).reshape(-1,3).T)
depth = nd.maximum_filter(depth,3)
# Visibility of the sky around slabs and gravel. Keep it distinct from direct sunlight.
shelter = nd.gaussian_filter(np.minimum(np.maximum(ceiling-top_y,0),4),1.3)
contact = np.rint(np.minimum(shelter*.49,1)*255).astype('u1')
with (root/'canyon.bin').open('wb') as f:
    put(f,mask.tobytes())
    put(f,depth.astype('<f2').tobytes())
    put(f,contact.tobytes())
    put(f,nd.maximum_filter(ceiling,5).astype('<f2').tobytes())
    put(f,rim.tobytes())
    put(f,verts.tobytes())
    put(f,indices.tobytes())
    # Smooth the contiguous face, keeping the facets of loose scree.
    put(f,struct.pack("<I",len(pieces[0][0])))
    a,b,c = verts[indices].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    # Mesh winding is immaterial for the two-sided shader. Correct the
    # orientation per fragment and blend less at individual scree bevels.
    normal /= np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-9)
    smooth = np.zeros_like(verts)
    for corners in indices.T:
        np.add.at(smooth,corners,normal)
    smooth /= np.maximum(np.linalg.norm(smooth,axis=1,keepdims=True),1e-9)
    put(f,smooth.astype('<f4').tobytes())
