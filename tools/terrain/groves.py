"""Local 3D habitat preview. Only read the approved height/shore cache and map vectors."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, zoom, maximum_filter, map_coordinates
from PIL import Image,ImageDraw
import tarfile,sys,json,struct,zlib,hashlib
root=Path(__file__).resolve().parents[2]/'game/terrain'
def read():
    size,length=struct.unpack('<II',f.read(8))
    block=zlib.decompress(f.read(length))
    assert len(block)==size
    return block
with (root/'archipelago.bin').open('rb') as f:
    meta=json.loads(read())
    D,W=meta['rows'],meta['width']
    height=np.frombuffer(read(),'<f4').reshape(D,W)
    read()
    biomes=np.frombuffer(read(),'u1').reshape(D,W,4)
    read()
    coast=np.frombuffer(read(),'u1').reshape(D,W,4)
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(b"blob %d\0"%len(raw)+raw).hexdigest()==meta['blob']
space=Image.new("L",(W,D))
pen=ImageDraw.Draw(space)
names={}
def mark(g,width):
    typ=g['type'];q=g['coordinates']
    if typ.startswith('Multi'):
        for v in q:mark({'type':typ[5:],'coordinates':v},width)
    elif typ=='LineString':pen.line([(p[0]/6,p[1]/6) for p in q],255,width)
    elif typ=='Polygon':pen.polygon([(p[0]/6,p[1]/6) for p in q[0]],255)
with tarfile.open(sys.argv[1],"r|xz") as arc:
    for ent in arc:
        n=Path(ent.name).stem
        if not ent.name.endswith('.geojson') or n not in ['房子','道路','铁路','地块','地名','桥和隧道']:continue
        for rec in json.load(arc.extractfile(ent))['features']:
            p=rec['properties'];g=rec['geometry']
            if n=='地名':names[p['name']]=g['coordinates'];continue
            if n=='地块' and p['kind'] in ['urban','longgrass','graze','pasture','knoll','green']:continue
            mark(g,max(3,int(p.get('width',6)/6+2.5)))
blocked=maximum_filter(np.asarray(space),3)>0
z,x=np.ogrid[3:D*6:6,3:W*6:6]
def spot(name,a,b):
    east,south=names[name]
    return np.exp(-(((x-east)/a)**2+((z-south)/b)**2)).astype('f')
rng=np.random.default_rng(740)
def noise(s):
    h,w=int(D/s),int(W/s)
    return zoom(rng.standard_normal((h,w),dtype='f'),(D/h,W/w),order=1)
grove=spot("精灵森林",1660,1470)
west=spot("旧林",1880,2100)
fall=spot("红叶林",791,512)+spot("枫林城",1220,804)
sakura=spot("樱花小镇",810,592)
pasture=spot("麦丘牧场",1800,1440)+spot("麦浪平原",1840,1200)
dry=biomes[:,:,0]/np.float32(255.)
north=biomes[:,:,1]/np.float32(255.)
a,b=np.gradient(height,6.)
slope=np.hypot(a,b)
green=(coast[:,:,2]<18)&(coast[:,:,1]<10)&(height>3.8)&(height<492)&(slope<.66)&(dry<.38)&(north<.41)
green&=~blocked
green&=~((x>13930)&(x<15542)&(z>6220)&(z<6920))
green&=~((x>5457)&(x<6195)&(z>15711)&(z<16323))
patch=noise(26)*.14+noise(7)*.073+noise(95)*.11
drain=gaussian_filter(height,4)-height
damp=np.clip(.43+drain*.066+.18*noise(12)+.14*noise(55)-a*.28,0,1)
canopy=np.clip(.064+patch+grove*.52+west*.24+fall*.57+sakura*.61-pasture*.24+np.clip(slope*.5,0,.23)+damp*.073,0,.62)
canopy*=np.clip((477-height)/146,0,1)*green
j,i=np.where(canopy>rng.random((D,W),dtype='f'))
Y,X=(np.array([j,i])+.5+rng.uniform(-.32,.32,(2,len(j))))*6
e=map_coordinates(height,[(Y-3)/6,(X-3)/6],order=1)
mask=e>3.65
j,i,e,X,Y=[v[mask] for v in [j,i,e,X,Y]]
assert not blocked[j,i].any() and not (biomes[j,i,3]>0).any()
tall=(e>170+rng.uniform(-72,45,len(e)))|((X>19600)&(Y<5450))
size=rng.uniform(.59,1.23,len(e))*(1+.47*grove[j,i])
maple=(fall[j,i]>.45+rng.uniform(-.2,.5,len(e)))
pink=(sakura[j,i]>.49+rng.uniform(-.21,.36,len(e)))

# Broadleaf colour follows groves and cool pockets. Keep the steep conifers green.
phase=noise(10)[j,i]
maple&=(phase>-.61)&(e<316)
pink&=(phase>-.85)
tall&=~(maple|pink)
kind=np.where(tall,1,0)
tint=np.where(tall,.27,.075)+rng.random(len(e))*.11
tint[maple]=.63+rng.random(maple.sum())*.13
tint[pink]=.932
groups=(j//40*128+i//40)*2+kind
keys,starts,counts=np.unique(groups,return_index=True,return_counts=True)
# CPU-visible geometry is split in 240 m cells. Each row is a Godot transform with a custom colour.
theta=rng.random(len(j))*6.283
co=np.cos(theta)*size;si=np.sin(theta)*size
rows=np.zeros((len(e),16),'<f4')
rows[:,0]=co; rows[:,2]=si;rows[:,8]=-si;rows[:,10]=co;rows[:,5]=size*rng.uniform(.84,1.25,len(j))
rows[:,3]=X;rows[:,7]=e;rows[:,11]=Y
rows[:,12]=tint;rows[:,13]=rng.random(len(e));rows[:,14]=coast[j,i,0]/255;rows[:,15]=1.
rows=rows[np.argsort(groups)]
density=np.zeros_like(height)
density[j,i]=np.minimum(1.,size)
# Low frequency canopy shade survives past the mesh range. No blossom pigment on land.
crowns=gaussian_filter(density,.73)
shade=np.clip(crowns*1.4+np.roll(crowns,(-1,1),axis=(0,1))*.71,0,1)
hollows=np.clip(.5+drain*.037+.014*(gaussian_filter(height,16)-height),0,1)
atlas=np.stack([shade,damp,hollows,green],-1)
with (root/'groves.bin').open('wb') as f:
    def pack(a):
        b=zlib.compress(a,3)
        f.write(struct.pack('<II',len(a),len(b)));f.write(b)
    pack(np.rint(atlas*255).astype('u1').tobytes())
    pack(np.column_stack([keys,counts]).astype('<i4').tobytes())
    pack(rows.tobytes())
print('Trees',len(rows),'groups',len(keys),'evergreen',sum(tall),'road or building conflicts',blocked[j,i].sum())
print('DEM',height.shape,'tree elevations',e.min(),e.max())
