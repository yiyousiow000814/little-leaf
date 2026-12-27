"""Local channel and vegetation for the Red Rock flight. Run after canyon.py."""
from pathlib import Path
import sys
import json, struct, zlib
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from valley_models import prototypes

root = Path(__file__).resolve().parents[2]/'game/terrain'
design = json.loads(Path(__file__).with_name('canyon.json').read_text())
W,H,X,Z = 1572,660,13950,6240
rng = np.random.default_rng(740)
def read(f):
    raw,n = struct.unpack('<II',f.read(8))
    a = zlib.decompress(f.read(n))
    assert len(a)==raw
    return a

def write(f,a,dtype='<f4'):
    raw = np.asarray(a,dtype=dtype).tobytes()
    packed = zlib.compress(raw,5)
    f.write(struct.pack('<II',len(raw),len(packed))+packed)

def fade(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)

def curve(key):
    p=np.array(design[key],float)
    for _ in range(4):
        a,b=p[:-1],p[1:]
        p=np.vstack((p[0],np.stack((.75*a+.25*b,.25*a+.75*b),1).reshape(-1,p.shape[1]),p[-1]))
    ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
    s=np.arange(0,ar[-1],.25)
    return s,np.column_stack([np.interp(s,ar,col) for col in p.T])

with (root/'archipelago.bin').open('rb') as f:
    meta=json.loads(read(f))
    dem=np.frombuffer(read(f),'<f4').reshape(meta['rows'],meta['width'])
with (root/'canyon.bin').open('rb') as f:
    mask=np.frombuffer(read(f),'u1').reshape(H,W,4)/255.
    read(f)
    contact=np.frombuffer(read(f),'u1').reshape(H,W)/255.
    read(f)
    rim=np.frombuffer(read(f),'u1').reshape(H,W,4)/255.
    verts=np.frombuffer(read(f),'<f4').reshape(-1,3)
    tri=np.frombuffer(read(f),'<i4').reshape(-1,3)
    count,=struct.unpack('<I',read(f))

def height(x,z):
    return nd.map_coordinates(dem,[(z-3)/6,(x-3)/6],order=1)
def at(grid,x,z):
    return nd.map_coordinates(grid,[z-Z,x-X],order=1,mode='nearest')
zz,xx=np.mgrid[Z:Z+H,X:X+W]
y=height(xx,zz)
top=y+18*rim[:,:,0]
def noise(size,seed):
    data=np.random.RandomState(seed).rand(int(H/size)+5,int(W/size)+5)
    return nd.map_coordinates(data,[(zz-Z)/size+1,(xx-X)/size+1],order=3)*2-1

# Reconstruct the source's four-octave seed 11 grass field.
def grass_noise():
    r=np.random.RandomState(11)
    total=0
    for i in range(4):
        size=int(34/2**i)
        a=r.rand(int(H/size)+4,int(W/size)+4).astype('f4')
        total+=2**-i*(2*nd.map_coordinates(a,[(zz-Z)/size+1,(xx-X)/size+1],order=2)-1)
    return total/1.875
gn=grass_noise()
fine=noise(5,428)
broad=noise(21,441)
dist,ids=cKDTree(curve('C')[1][:,:2]).query(np.stack((xx,zz),-1),workers=6)
axis=curve('C')[1][ids]
span=axis[:,:,2]
rel=y-axis[:,:,3]
s,line=curve('W1')
# #740 uses a 5 m stroke along W1. Keep the width modulation and dry tail.
end=s[-1]-150
stream=line+2.2*np.column_stack((np.sin(s/17),np.sin(s/11+2)))
# Within the dry wash, stagger opposite point bars. Keep the axis
# under the two future crossings fixed. Never resample the road spline.
normal=np.gradient(line,axis=0)[:,::-1]*[-1,1]
normal/=np.linalg.norm(normal,axis=1,keepdims=True)
drift=np.zeros_like(s)
for at_s,offset,reach_m in [(464,1.8,15),(505,-2.6,16),(550,2.4,15),
                            (643,-2.8,22),(688,2.4,16),(754,-2.2,21),
                            (814,2.3,15),(874,-1.7,19),(952,2.7,13),
                            (994,-1.9,11),(1030,2.4,19),(1100,-1.6,22)]:
    drift+=offset*np.exp(-np.square((s-at_s)/reach_m))
stream+=normal*(drift*fade((s-425)/32))[:,None]
stroke=cKDTree(stream)
points=np.stack((xx,zz),-1)
wd,wi=cKDTree(line).query(points,workers=6)
reach=s[wi]
w=7.5*(1+.32*np.sin(reach/37)+.2*np.sin(reach/13+1))
w*=1+.9*fade((reach-s[-1]+75)/60)
bank=wd-w+.7*fine
sd,si=stroke.query(points,workers=6)
edge=fade((xx-X)/35)*fade((X+W-xx)/40)*fade((zz-Z)/30)*fade((Z+H-zz)/36)
near=fade((reach-2)/36)*fade((s[-1]-reach)/40)
bed=fade((2-bank)/4)*near
active=fade(s[si]/48)*fade((end-s[si])/80)
# A rock seep follows a descending water table. Smooth over survey
# quantisation, and keep the western runout completely dry.
level=nd.gaussian_filter1d(height(*stream.T).astype(float),26)-.39
level=np.minimum.accumulate(level+.0017*s)-.0017*s
level=nd.gaussian_filter1d(level,7)
# Redistribute existing falls into short runs over bedrock, preserving the endpoints.
for mid in (48,77,109,142,178,211):
    use=np.abs(s-mid)<4
    q=(s[use]-mid)/8+.5
    level[use]=np.interp(mid-4+8*(.49*q+.51*fade((q-.36)/.28)),s,level)
if meta["blob"]=="ca910c86996171ba5dc9675f09ce929cc1fb32a9":
    profile=np.loadtxt(Path(__file__).with_name("creek_profile.csv"),delimiter=",",skiprows=1)
    t,ex,sz,alt,_ = profile.T
    assert len(t)==1310 and np.all(np.diff(alt)<=0)
    assert np.max(np.hypot(np.interp(t,s,stream[:,0])-ex,np.interp(t,s,stream[:,1])-sz))<.002
    level=np.interp(s,t,alt)
assert np.all(np.diff(level)<=0)
taper=fade(s/62)*fade((end-s)/149)
# A longer lee on the downstream side of each pool. Keep the original
# centreline and seep, with narrower runs between resistant rock sills.
pools=np.zeros_like(s)
for pos,size,head,tail in [(110,1.68,6,14),(201,.97,5,10),(270,1.85,7,15),
                           (414,1.22,8,16),(508,1.86,11,19),(628,1.3,9,18),
                           (784,1.82,12,23),(924,.89,7,18),(1026,1.91,9,20),
                           (1146,1.55,8,14),(1220,.81,5,9)]:
    pools+=size*np.exp(-((s-pos)/np.where(s<pos,head,tail))**2)
if len(sys.argv)>1:
    # Survey guide for synchronising the 2D stream. Exclude the dry reach.
    wet_samples=np.arange(0,int((end-9)*4),4)
    wet_samples=wet_samples[wet_samples>7*4]
    np.savetxt(sys.argv[1],np.column_stack([s,stream,level,drift*fade((s-425)/32)])[wet_samples],
               header='station_m,east_m,south_m,surface_m,lateral_offset_m',comments='',fmt='%.3f',delimiter=',')
radius=taper*(1.28+.24*np.sin(.136*s)+.12*np.sin(.42*s)+.22*np.sin(.039*s)+pools)
# Relict gravel sweeps trace the inside bank of two abandoned bends.
relict=np.zeros_like(sd)
for start,stop,hand in [(637,764,-1),(853,990,1),(1040,1170,-1)]:
    bow=np.sin(np.pi*np.clip((reach-start)/(stop-start),0,1))**2
    lateral=(zz-line[wi,1])*hand
    relict=np.maximum(relict,fade((4.6-abs(lateral-4-14*bow)+fine)/3)*fade(bow*5))
bed=np.maximum(bed,.84*relict*fade((6-rel)/4))
cut=fade((7.6-sd)/5.3)*fade(s[si]/10)*fade((s[-1]-s[si])/20)
slope=np.hypot(*np.gradient(top))
flat=fade((.57-slope)/.38)
meadow=fade((span-36)/19)*fade((gn+.4+.18*fine)/.35)*fade((5.3-rel)/2.6)*flat*fade((span-dist)/14)
fringe=fade((9.-abs(bank-2.2)+3*broad)/7)*fade((gn+.44+.35*fine)/.45)*near*flat
creek=fade((6.8-sd+fine*2)/4.4)*fade((sd-radius[si]+.2)/1.6)*active*flat
turf=(meadow*(1-bed)*(.56+.44*fade((42-sd+broad*18)/33))+fringe*.78*(1-.84*bed)+creek*.94)
turf=np.clip(turf,0,1)*fade((sd-radius[si]-.13)/1.7)
# Exposed upper shelf, mesa caps and broken ledges.
upper=fade((rel-15)/20)*fade((gn+.44+fine*.24)/.45)*fade((.95-slope)/.68)
rim_grass=upper*np.maximum(rim[:,:,1],fade((28-abs(dist-span-8))/15))
# Moist ground pockets and rock shelves carry different densities.
pocket=fade((15-sd+4*broad)/8)*active*flat*fade((sd-radius[si]-.45)/2)
pocket*=fade((gn+.19+.26*fine)/.4)*fade((5-rel)/3)
turf=np.maximum.reduce((turf,pocket*.87,rim_grass*.87))*edge
# Detail strip, 40 cm sample interval, evaluated in world coordinates.
pitch=.4
iz,ix=np.nonzero(sd<12)
codes=np.unique(((iz*2.5).astype(int)[:,None]*4096+(ix*2.5).astype(int)[:,None]+
                 np.array([j*4096+i for i in range(3) for j in range(3)])))
x=X+pitch*(codes%4096)
z=Z+pitch*(codes//4096)
delta,k=stroke.query(np.column_stack((x,z)))
valid=delta<10
codes,x,z,delta,k=[a[valid] for a in (codes,x,z,delta,k)]
idx=np.full((int(H/pitch)+6,4096),-1,np.int32)
idx.flat[codes]=np.arange(len(x))
cells=idx.ravel()[codes[:,None]+[0,1,4096,4097]]
faces=cells[:,[0,1,2,2,1,3]].reshape(-1,3)
faces=faces[(faces>=0).all(axis=1)]
dry=at(top,x,z)
cut_here=at(cut,x,z)
r=radius[k]
# Offset the two banks independently inside the original gravel corridor.
def spread(a,b,station):
    return 1+.19*at(broad,a,b)+.13*at(fine,a,b)+.058*np.sin(s[station]*.64)
r*=spread(x,z,k)
r=np.minimum(r,3.52)
micro=at(fine,x,z)*.13+.052*np.sin(x*2.2+z)*np.cos(z*1.6)
# Point bars project from alternate banks, with a steep upstream nose.
side=np.sum((np.column_stack((x,z))-stream[k])*normal[k],axis=1)
bar=np.zeros_like(side)
for pos,hand,length in [(128,-1,6),(283,1,8),(515,-1,9),(651,1,11),
                        (773,-1,13),(932,1,8),(1033,1,10),(1153,-1,8)]:
    toe=np.exp(-((s[k]-pos)/length)**2)
    bar+=toe*fade((hand*side+.25)/1.4)
margin=delta-r+micro+bar*.69*r
wet=level[k]
depth=np.minimum(.68+.26*pools[k],.42*r)*fade(-margin/np.maximum(.18,r))-.17*fade(margin/1.8)
# Fan gravel into the dry channel as the last trickle sinks into sand.
base=dry-.185*at(bed,x,z)*fade((6.4-delta)/3.9)
bank_height=np.maximum(wet-depth,wet+.07+micro*.54)
shore=wet-depth+micro*.21*fade(margin/.6)
shelf=fade((delta-r-.25)/3.7)
river=shore+(np.maximum(base,bank_height)-shore)*shelf
strip=base+(river-base)*fade((7.8-delta)/3.4)*fade((s[k]-1)/20)*fade((end+24-s[k])/40)
strip+=.085*micro+.09*at(broad,x,z)*shelf
# Disappear under the adjoining ground on a shallow feather, without a vertical skirt.
strip-=.31*(1-fade(cut_here/.44))+.93*fade((delta-8.1)/1.63)
strip-=.88*(1-fade(s[k]/6)*fade((s[-1]-s[k])/16))
live=(s[k]>7)&(s[k]<end-9)
strip=np.where(live & (delta<r*.27),np.minimum(strip,wet-.055),strip)
water_depth=np.where(live,wet-strip,-1)
water_faces=faces[(water_depth[faces]>0).any(axis=1)&(delta[faces]<r[faces]+1).all(axis=1)]
stream_idx,water_faces=np.unique(water_faces,return_inverse=True)
water_faces=water_faces.reshape(-1,3)
assert np.all(np.isfinite(strip)) and len(water_faces)>10000
print('Wash',len(faces),'stream',len(water_faces),'fall',round(level[0]-level[int(end*4)],2),flush=True)

# Support instances on the same triangles as the visible wash.
def surface(a,b):
    u,v=(a-X)/pitch,(b-Z)/pitch
    i,j=u.astype(int),v.astype(int)
    u-=i
    v-=j
    corners=np.column_stack([idx[j,i],idx[j,i+1],idx[j+1,i],idx[j+1,i+1]])
    tl,tr,bl,br=strip[corners].T
    upper=tl+(tr-tl)*u+(bl-tl)*v
    lower=br+(bl-br)*(1-u)+(tr-br)*(1-v)
    land=height(a,b)+18*at(rim[:,:,0],a,b)-3.5*at(cut,a,b)
    return np.where(corners.min(1)<0,land,np.maximum(land,np.where(u+v<1,upper,lower)))

# Group repeated geometry in short reaches for camera culling.
groups=[]
plant_bases=[]
ao=np.zeros_like(top)
detail_ao=np.zeros((H*3,W*3),np.float32)
def scatter(kind,a,b,h,size,variants):
    if kind in ('tuft','bush','tree'):
        plant_bases.append(np.column_stack((a,b,size*(.52 if kind=='tuft' else .59))))
    if kind in ('cobble','stone'):
        # Disallow tufts intersecting the crown or silhouette of a bank stone.
        plants=np.vstack(plant_bases)
        pairs=cKDTree(np.column_stack((a,b))).sparse_distance_matrix(
            cKDTree(plants[:,:2]),3.1,output_type='ndarray')
        overlap=pairs['v']<size[pairs['i']]*.60+plants[pairs['j'],2]
        keep=np.ones(len(a),bool)
        keep[pairs['i'][overlap]]=False
        a,b,h,size=[v[keep] for v in (a,b,h,size)]
    n=len(a)
    print(kind,n,flush=True)
    theta=rng.uniform(0,np.pi*2,n)
    scale=size*rng.uniform(.76,1.19,n)
    c=np.cos(theta)
    sn=np.sin(theta)
    zero=np.zeros_like(a)
    tint=rng.uniform(.67 if kind=="stone" else .82,1.06,n)
    warmth=at(gn,a,b)*.12+rng.uniform(-.088,.088,n)
    if kind=='stone':warmth*=.54
    data=np.column_stack([size*c,zero,-scale*sn,a,zero,size*rng.uniform(.76,1.12,n),zero,h,
                          size*sn,zero,scale*c,b,tint-warmth,tint,tint+warmth,rng.random(n)])
    if kind=='cobble':
        data[:,12:15]=rng.uniform(.78,1.09,(n,1))+warmth[:,None]*[-.58,0,.41]
        data[:,15]=-1. # Rigid, water-worn pebble shading
    assert np.isfinite(data).all()
    # Soft contact and cast shade, projected along the same ray as the mesa bake.
    for t in ([0,.58,1.1,2.6,3.3] if kind=='tree' else [0,.25]):
        i=np.rint(a-X+t*size).astype(int)
        j=np.rint(b-Z-.6*t*size).astype(int)
        strength={'tuft':.20,'bush':.54,'cobble':.63,'stone':.73,'tree':.96}[kind]
        np.maximum.at(ao,(j,i),np.minimum(1,size)*strength)
        if t>2:
            for di in range(-2,3):
                for dj in range(-2,3):
                    np.maximum.at(ao,(j+dj,i+di),.91-.083*(di*di+dj*dj))
    # Small contact shadows under the actual stems and exposed gravel.
    radius={'tuft':.32,'cobble':.46,'stone':.5,'bush':.63,'tree':.51}[kind]*size
    cx=3*(a-X+.15*size)
    cz=3*(b-Z-.1*size)
    for di in range(-4,5):
        for dj in range(-4,5):
            i,j=np.rint(cx).astype(int)+di,np.rint(cz).astype(int)+dj
            shade=fade(1-np.hypot(i-cx,j-cz)/(.7+radius*4.4))
            np.maximum.at(detail_ao,(j,i),shade*strength)
    pick=rng.integers(variants,size=n)
    for variant in range(variants):
        sub=data[pick==variant]
        chunks=((sub[:,3]-X)/156).astype(int)
        groups.append((prototypes(kind,variant),[sub[chunks==i] for i in np.unique(chunks)]))

def sample(density):
    iz,ix=np.nonzero(rng.random((H,W))<density)
    return X+ix+rng.uniform(-.45,.45,len(ix)),Z+iz+rng.uniform(-.45,.45,len(iz))

space=edge*fade((mask[:,:,0]-.36)/.46)*fade((.41-contact)/.31)*fade((.45-slope)/.31)
patch=fade((.22+.47*gn+.54*fine+.45*broad)/.63)
# Use the broad bank as the second line of vegetation. Leave the
# gravel at the waterline open and keep upright plants out of pools.
unplanted=space.copy()
space*=fade((sd-radius[si]-.78)/1.32)
cover=space*turf*patch
a,b=sample(cover*(.49+.44*pocket))
scatter('tuft',a,b,surface(a,b)-.04,rng.uniform(.44,1.39,len(a)),3)
a,b=sample(cover*(.029+.085*creek+.084*pocket+.047*fringe+.024*rim_grass))
scatter('bush',a,b,surface(a,b)-.08,rng.uniform(.44,1.46,len(a)),3)
a,b=sample(cover*fade((span-42)/30)*fade((7-rel)/3)*fade((43-sd)/19)*fade((sd-6)/6)*(.006+.026*pocket))
keep=np.ones(len(a),bool)
for i,j in sorted(cKDTree(np.column_stack((a,b))).query_pairs(6)):
    if keep[i]:keep[j]=False
a,b=a[keep],b[keep]
scatter('tree',a,b,surface(a,b)-.06,rng.uniform(.69,1.23,len(a)),3)

# Gravel concentrates on exposed bars, fades toward dry meadow, coarsens in fans.
bars=fade((.76+fine*.7+broad*.43)/1.38)
fans=fade((dist-span+32+broad*18)/24)*fade((span+4-dist)/10)
# Leave the thalweg clear. A few broad stones emerge at the margins.
# Anchor subordinate pebbles to the same bars, instead of uniform gravel.
shoreband=fade((6.8-sd)/2.5)*near
density=space*bars*(.59*bed+.12*fans+.014)*(1-.77*turf)
a,b=sample(density*(1-shoreband))
size=.14+.91*rng.random(len(a))**3
size*=1+.6*at(fans,a,b)
scatter('stone',a,b,surface(a,b)-.124*size,size,4)

def bank_clearance(a,b):
    offset,station=stroke.query(np.column_stack((a,b)))
    return offset-np.minimum(radius[station]*spread(a,b,station),3.52)

def spaced(a,b,size):
    # Resolve neighbouring candidates in favour of the bigger anchor.
    pairs=cKDTree(np.column_stack((a,b))).query_pairs(1.9,output_type='ndarray')
    left,right=pairs.T
    overlaps=np.hypot(a[left]-a[right],b[left]-b[right])<.52*(size[left]+size[right])
    keep=np.ones(len(a),bool)
    keep[np.where(size[left]>size[right],right,left)[overlaps]]=False
    return a[keep],b[keep],size[keep]

bar_tip=np.zeros_like(sd)
np.maximum.at(bar_tip,(np.rint(z-Z).astype(int),np.rint(x-X).astype(int)),bar)
loose=unplanted*bed*shoreband*fade((.68+.51*fine+.36*broad)/1.03)
a,b=sample(.31*loose+.52*bar_tip*unplanted)
gap=bank_clearance(a,b)
size=.31+.94*rng.random(len(a))**1.8
ok=(gap>-.55*size-at(bar_tip,a,b)*1.22)&(gap<4.8)
a,b,size=spaced(a[ok],b[ok],size[ok])
# Sheltered pockets sit just behind a larger stone, leaving open sand between groups.
parent=np.repeat(np.flatnonzero(size>.59),3)
bearing=rng.uniform(0,2*np.pi,len(parent))
small=size[parent]*rng.uniform(.27,.58,len(parent))
reach=.55*(size[parent]+small)+rng.uniform(.01,.21,len(parent))
sx=a[parent]+reach*np.cos(bearing)
sz=b[parent]+reach*np.sin(bearing)
ok=(bank_clearance(sx,sz)>.04)&(small>.205)
a,b,size=spaced(np.r_[a,sx[ok]],np.r_[b,sz[ok]],np.r_[size,small[ok]])
scatter('cobble',a,b,surface(a,b)-.066*size,size,4)
# Toe fans include angular intermediate rubble around isolated slabs.
a,b=sample(fade((slope-.11)/.24)*fade((.79-slope)/.29)*fade((25-rel)/15)
             *fade((6+rel)/5)*edge*mask[:,:,0]*fade((sd-5)/5)*bars*.09)
size=.32+1.6*rng.random(len(a))**2
scatter('stone',a,b,surface(a,b)-.125*size,size,3)
ao=nd.gaussian_filter(ao,.64)
atlas=np.stack([turf,bed,ao,cut],axis=-1)
assert np.all((atlas>=0)&(atlas<=1))
assert not cut[[0,-1]].any() and not cut[:,[0,-1]].any()
assert np.all(np.diff(level)<=0)
with (root/'valley.bin').open('wb') as f:
    write(f,np.round(255*atlas),'u1')
    write(f,np.rint(detail_ao*255),'u1')
    write(f,np.column_stack((x,strip,z)))
    write(f,faces,'<i4')
    write(f,np.column_stack((s[k],margin+9*(1-at(active,x,z)))))
    write(f,np.column_stack((x,wet,z))[stream_idx])
    write(f,water_faces,'<i4')
    write(f,np.column_stack((s[k],water_depth))[stream_idx])
    f.write(struct.pack('<I',len(groups)))
    for (v,c,indices),parts in groups:
        write(f,v)
        write(f,c,'u1')
        write(f,indices,'<i4')
        f.write(struct.pack('<I',len(parts)))
        for data in parts:write(f,data)
