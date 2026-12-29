"""Build the 7aa07995 terrain for world.tscn. python tools/country/surface.py DESIGN"""
import sys,json,struct,zlib,hashlib,math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,distance_transform_edt
from scipy.spatial import cKDTree
import levelgrade,railgrade,pavegrade,motorgrade,bridgegrade

D=Path(sys.argv[1])
src=D/'城外/全图'
out=Path('game/terrain/atlas')
out.mkdir(exist_ok=True)
def write(f,a):
    b=a.tobytes()
    c=zlib.compress(b,3)
    f.write(struct.pack('<II',len(b),len(c))+c)
def read(f):
    n,k=struct.unpack('<II',f.read(8))
    b=zlib.decompress(f.read(k))
    assert len(b)==n
    return b
def load(name):
    return np.asarray(Image.open(src/name),np.float32)/50-200
def smooth(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)
base=load('高度图_16位.png')
water=load('水面高度图_16位.png')
valid=water>0
# Extend inland levels one sample past their edge, with a separate coverage mask.
z=water[tuple(distance_transform_edt(~valid,return_distances=False,return_indices=True))]
shore=json.loads((src/'海岸线.geojson').read_bytes())['features']
from PIL import ImageDraw
coast=Image.new('L',(9336,5868),0)
draw=ImageDraw.Draw(coast)
for poly in shore:
    for k,ring in enumerate(poly['geometry']['coordinates']):
        draw.polygon([(x/3,y/3) for x,y in ring],fill=255 if not k else 0)
with (out/'full.bin').open('wb') as f:
    for a in [base,water,z,valid.astype('uint8')*255,np.asarray(coast),
              np.asarray(Image.open(src/'地面颜色图.jpg')),np.asarray(Image.open(src/'海水颜色图.jpg'))]:write(f,a)
print('map',len(shore),'islands',flush=True)
towns=[]
for path in [*sorted(Path('game/town').glob('*/earth.json')),*sorted(Path('game/wheat').rglob('village.json')),Path('game/shell/island.json')]:
    m=json.loads(path.read_bytes())
    x,y=map(int,m['origin'])
    w,h=map(int,m['size'])
    kind=path.stem=='earth'
    with path.with_name('ground.bin' if kind else path.stem+'.bin').open('rb') as f:
        a,b=read(f),read(f)
    if not kind:a,b=b,a
    grid=np.frombuffer(b,'<f4').reshape(h+1,w+1)
    r=round(math.sqrt(len(a)/(3*w*h)))
    rgb=np.frombuffer(a,'u1').reshape(h*r,w*r,3)[r//2::r,r//2::r].copy()
    towns.append((x,y,x+w,y+h,grid,rgb))
assert len(towns)==57
print('towns',len(towns),flush=True)
profiles=[]
for mod,r in [(pavegrade,26),(motorgrade,32),(bridgegrade,24),(levelgrade,20),(railgrade,11)]:
    points=(mod.setup if mod==pavegrade else mod.configure)(D)
    profiles.append((mod,r,cKDTree(points)))
bores=json.loads((out.parent/'tunnels/bore.json').read_bytes())
cuts=json.loads((out.parent/'tunnels/cuts.json').read_bytes())
bores=np.array([p for row in bores for p in row])
tree=cKDTree(bores[:,:2])
def page(i,j):
    x0,y0=i*768+3,j*768+3
    mid=(x0+384,y0+384)
    use=[t for t in towns if t[0]<=x0+789 and t[1]<=y0+789 and t[2]>=x0-21 and t[3]>=y0-21]
    local=[(m,r,t) for m,r,t in profiles if t.query(mid)[0]<545+r]
    tunnel=tree.query(mid)[0]<570
    if not (local or use or tunnel):return
    yy,xx=np.mgrid[y0:y0+769,x0:x0+769]
    prior=map_coordinates(base,[(yy-3)/6,(xx-3)/6],order=1,mode='nearest')
    h=prior.copy()
    color=np.zeros((*h.shape,4),np.uint8)
    for x,y,u,v,grid,rgb in use:
        roi=np.s_[max(y-20-y0,0):v+21-y0,max(x-20-x0,0):u+21-x0]
        a,b=xx[roi]-x,yy[roi]-y
        d=np.minimum(np.minimum(a,b),np.minimum(u-x-a,v-y-b))
        h[roi]+=smooth(d/12)*(grid[b.clip(0,v-y),a.clip(0,u-x)]-h[roi])
        cov=np.rint(smooth((d+20)/40)*255)
        take=cov>color[roi][:,:,3]
        color[roi][take,:3]=rgb[b[take].clip(0,v-y-1),a[take].clip(0,u-x-1)]
        color[roi][take,3]=cov[take]
    for mod,r,t in local:
        # Only query bands intersecting the corridor.
        pts=t.data[t.query_ball_point(mid,545+r)]
        gate=np.zeros((769,769),bool)
        for x,y in np.rint(pts-mid).astype(int)+384:
            if -r<=x<=768+r and -r<=y<=768+r:gate[max(0,y-r):y+r+1,max(0,x-r):x+r+1]=True
        if gate.any():h[gate]=mod.grade(xx[gate].astype(float),yy[gate].astype(float),h[gate].astype(float))
    cut=np.zeros_like(h,dtype=np.uint8)
    if tunnel:
        hit=tree.query_ball_point(mid,570)
        for x,y,z,r in bores[hit]:
            if not x0-9<x<x0+777 or not y0-9<y<y0+777:continue
            roi=np.s_[max(0,int(y)-y0-16):int(y)-y0+18,max(0,int(x)-x0-16):int(x)-x0+18]
            overlap=(xx[roi]-x)**2+(yy[roi]-y)**2<(r+.78)**2
            cut[roi][overlap&(h[roi]<z+7.65)&(h[roi]>z-.65)]=255
        for x,y,z,dx,dy,r in cuts:
            if not x0-20<x<x0+788 or not y0-20<y<y0+788:continue
            a,b=xx-x,yy-y
            along,across=a*dx+b*dy,abs(a*dy-b*dx)
            m=smooth((r+3-across)/3)*smooth((along+1.8)/2)*smooth((27-along)/12)
            h-=np.maximum(0,h-z+.42)*m
            cut[(across<r+.6)&(along>=-1.0)&(along<=4)&(h>z-.12)&(h<z+9.5)]=255
    delta=np.rint((h-prior)*100)
    assert np.max(abs(delta))<32767 and np.isfinite(h).all()
    if not (color.any() or cut.any() or delta.any()):return
    name=f'{i}_{j}.bin'
    with (out/name).open('wb') as f:
        write(f,delta.astype('<i2').astype('<f4')*.01)
        write(f,color)
        write(f,cut)
    return name
names=[]
for j in range(23):
    for i in range(37):
        name=page(i,j)
        if name:names.append(name)
    print(j,len(names),flush=True)
(out/'manifest.json').write_text(json.dumps(dict(version='7aa079954da47853e7cb29183cdd16207c018495',inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in src.iterdir() if p.suffix in ['.jpg','.png'] or p.name=='海岸线.geojson'},pages=names),ensure_ascii=False,indent=1)+'\n','utf8')
