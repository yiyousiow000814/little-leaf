"""
Rebuild the two underground plan checks from repo root. Reads #740 and
the shipped terrain, tunnel and track meshes. No edit to game archives.
"""
import csv
from pathlib import Path
import subprocess
import json
import numpy as np

OUT = Path(__file__).resolve().parent
GAME = Path('game')
REV = '37e10e89'
def source(file):
 return json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',f'{REV}:docs/design/world/codex/{file}']))

def report(file,fields,rows):
 with (OUT/file).open('w',encoding='utf8',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(fields.split())
  w.writerows(rows)

import zlib
def rail():
 pages=[]
 folder=GAME/"terrain/rails"
 for x,y,z,arc,off,sz,n in json.loads((folder/'lines.json').read_bytes()):
  if abs(x-24820)>300 or abs(z-7219)>100:continue
  with (folder/f"line_{arc:02}.bin").open("rb") as f:
   f.seek(off)
   raw=zlib.decompress(f.read(sz))
   size=np.frombuffer(raw,dtype="<u4",count=6)
   p=np.frombuffer(raw,dtype="<f4",count=size[0]//4,offset=24).reshape(-1,3)+[x,y,z]
   col=np.frombuffer(raw,dtype="<f4",count=size[2]//4,offset=24+int(size[:2].sum())).reshape(-1,4)
   pages.append(np.column_stack([p,(255*col[:,:3]).round()]))
 return np.concatenate(pages)
import struct,re
folder=GAME/'terrain'
def chunk(f):
 raw,n=struct.unpack('<II',f.read(8))
 data=zlib.decompress(f.read(n))
 assert len(data)==raw
 return data
with (folder/'archipelago.bin').open('rb') as f:
 meta=json.loads(chunk(f))
 dem=np.frombuffer(chunk(f),'<f4').reshape(meta['rows'],meta['width'])
def tile(ix,iz):
 name=f"{ix}_{iz}.bin"
 with (folder/'atlas'/name).open('rb') as f:
  lift=np.frombuffer(chunk(f),'<f4').copy()
  chunk(f)
  cut=np.frombuffer(chunk(f),'u1')
 files=(folder/"world.gd").read_text('utf8').split('func load_foundations():')[1].split('func connect_places():')[0]
 for base in re.findall(r'"([^"]+)"',files.split('for path in [')[1].split(']:')[0]):
  path=folder/(base+'.bin')
  if not path.exists():continue
  with path.open('rb') as f:
   while b:=f.read(16):
    count=int.from_bytes(f.read(4),'little')
    if b.rstrip(b'\0').decode()!=name:f.seek(count*8,1);continue
    for j,h in struct.iter_unpack('<If',f.read(count*8)):lift[j]=h
 return lift.reshape(769,769),cut.reshape(769,769)
def grade(x,z):
 key=((x-3)//768,(z-3)//768)
 if key not in pages:pages[key]=tile(*key)
 lift,cut=pages[key];u,v=(x-3)%768,(z-3)%768
 i,j=(x-3)//6,(z-3)//6
 c,d=(x-3)%6/6,(z-3)%6/6
 y=np.array([1-d,d])@dem[j:j+2,i:i+2]@np.array([1-c,c])
 return y+float(lift[v,u]),int(cut[v,u])

pages={}
def tunnel():
 for b in json.loads((folder/'tunnels/blocks.json').read_bytes()):
  if b[3]<24883 and b[6]>24757 and b[5]<7238 and b[8]>7200:
   with (folder/'tunnels/stone.bin').open('rb') as f:
    f.seek(b[0])
    raw=zlib.decompress(f.read(b[1]))
    return np.frombuffer(raw,'<f4',count=b[2]*3).reshape(-1,3,3)

def profile(q,x,z):
 # World-space vertical line against existing tunnel triangles.
 xz=q[:,:,[0,2]].astype(float)
 hits=q[((xz.min(1)<=[x,z])&(xz.max(1)>=[x,z])).all(1)].astype(float)
 heights=set()
 for tri in hits:
  a=np.column_stack([tri[:,[0,2]],np.ones(3)])
  if abs(np.linalg.det(a))<1e-10:continue
  weights=np.linalg.solve(a.T,[x,z,1])
  if weights.min()>=-1e-6:heights.add(round(float(weights@tri[:,1]),3))
 return ' '.join(map(str,sorted(heights)))

palace=next(h for h in source('旧城区/房子设计/大房子/大房子.json') if h['编号']==13363)
station=next(h for h in source('枫林城/房子设计/大房子/大房子.json') if h['编号']==13306)
scan=[]
lining=tunnel()
def sample(h,tag,x,z):
 y,mask=grade(x,z)
 scan.append([h['编号'],tag,x,z,round(y,3),mask,profile(lining,x,z) if h==station else ''])

for i,b in enumerate(palace['体量'][2:]):
 u,v,w,t=b['范围']
 sample(palace,13351+i,round(9786-(v+t)/2),round(10560-(u+w)/2))
sample(palace,'stair',9780,10558)
sample(station,'entrance',24820,7185)
sample(station,'atrium',24820,7219)
sample(station,'west_B2',24789,7213)
sample(station,'east_B2',24851,7229)
sample(station,'west_B1',24814,7207)
sample(station,'east_B1',24826,7207)
report('openings.csv','building point x z ground_m cut_byte tunnel_surfaces_m',scan)
depth=[]
for x in range(9735,9785):
 for z in range(10546,10575):
  y,cut=grade(x,z)
  if y<75.30:depth.append([x,z,round(y,4),round(75.30-y,4),cut])
report('cover.csv','x z ground_m shell_above_surface_m cut_byte',depth)

steps=[]
for h in [palace,station]:
 floors=sorted(h['里面'],key=lambda f:f['地板高'])
 p=h['位置']
 for f,g in zip(floors,floors[1:]):
  if f['地板高']>=-.1:continue
  for st in f['楼梯']:
   if not st['往上']:continue
   reverse,=[s for s in g['楼梯'] if s['从下面上来'] and s['范围']==st['范围']]
   u,v,w,t=st['范围']
   a,b=np.array([[u,v],[w,t]])@np.array([p['往右'],p['往屋里']])+p['门面正中']
   y=p['一楼地板海拔']
   steps.append([h['编号'],*np.minimum(a,b),*np.maximum(a,b),round(y+f['地板高'],3),
    round(y+g['地板高'],3),round(g['地板高']-f['地板高'],3),
    st['升高'],reverse['升高'],st['级数']])
report('flights.csv','building x0 z0 x1 z1 from_m to_m floor_delta_m lower_rise_m upper_rise_m steps',steps)

tracks=source('枫林城/地图/铁路高度.json')['铁路分段']
brief=source('枫林城/房子设计/大房子/铁轨_请放平.json')
q=rail()
heads=q[(q[:,0]>=24757)&(q[:,0]<=24883)&(q[:,3]==124)&(q[:,4]==128)]
groups=[]
for tr in tracks:
 q=np.array(tr['线形'])
 if q[:,0].min()<=24883 and q[:,0].max()>=24757 and q[:,1].min()<7250 and q[:,1].max()>7190:
  center=float(q[np.abs(q[:,0]-24820).argmin(),1])
  points=heads[np.abs(heads[:,2]-center)<1]
  groups.append([tr['线'],tr['股道'],center,len(points),*np.round([points[:,1].min(),points[:,1].max()],4)])
report('track.csv','line type z railhead_vertices min_m max_m',groups)
print('Chamber cover:',len(depth),'of',50*29, 'terrain vertices below roof')
print('Brief:',[row['起'][1]for row in brief['每股轨道在车站里放平的一段']])
print('Plans:',[7196+x['v'] for x in station['里面的东西'] if x['东西']=='铁轨'])
print('Map:',groups)
