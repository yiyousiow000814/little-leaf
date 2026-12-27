"""Static light visibility at Shell Island. Receiver coordinates include height."""
import numpy as np,struct,zlib,json,sys
from pathlib import Path
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'island.json').read_bytes())
def read():
 n,b=struct.unpack('<II',fp.read(8));return zlib.decompress(fp.read(b))
w,d=meta['size']
r=7
origin=np.array([5457,0,15711],dtype='f')
atlas=np.zeros((d*r,w*r),'f')
occ=np.zeros_like(atlas)
def scatter(tris):
 p=tris.reshape(-1,3)
 for surface in [atlas,occ]:
  x,y,z=p.T
  if surface is atlas:
   x=x+y*.658;z=z-y*.613
  i=np.clip((z*r).astype(int),0,d*r-1)
  j=np.clip((x*r).astype(int),0,w*r-1)
  np.maximum.at(surface,(i,j),y)
def draw(t):
 if not len(t):return
 e=np.max(np.abs(t[:,[1,2,0]]-t),axis=2)
 where=e.max(axis=1)>.161
 scatter(t[~where])
 i=e[where].argmax(axis=1)
 big=t[where][np.arange(len(i))[:,None],(i[:,None]+np.arange(3))%3]
 for s in range(0,len(big),60000):
  q=big[s:s+60000];a,b,c=q.transpose(1,0,2)
  u=(a+b)*.5
  draw(np.concatenate([np.stack(row,axis=1) for row in [(a,u,c),(b,c,u)]]))
with (root/'island.bin').open('rb') as fp:
 heights=np.frombuffer(read(),'<f4').reshape(d+1,w+1)
 read();read()
 for key,_ in meta['groups']:
  t=np.frombuffer(read(),'<f4').reshape(-1,3,3)-origin
  read();read()
  if key.startswith(('I','WindowGlass')):continue
  if key.startswith('Grove'):
   local=t+origin
   for variant,x,base,y,a,width,height in meta['grove']:
    if variant!=int(key[-1]):continue
    c,s=np.cos(a)*width,np.sin(a)*width
    rot=np.array([[c,0,-s],[0,height,0],[s,0,c]],'f')
    draw(local@rot.T+(np.array([x,base,y],'f')-origin))
   continue
  draw(t)
with (root/'shops.bin').open('rb') as fp:
 read()
 for key,_ in json.loads((root/'shops.json').read_bytes())['groups']:
  t=np.frombuffer(read(),'<f4').reshape(-1,3,3)-origin
  read();read()
  if not key.endswith(('smoke','lit','fire','left','right')):draw(t)
with (root/'homes.bin').open('rb') as fp:
 read()
 for key,_ in json.loads((root/'homes.json').read_bytes())['groups']:
  t=np.frombuffer(read(),'<f4').reshape(-1,3,3)-origin
  read();read()
  if '_door' not in key and '_roller' not in key and not key.endswith(('seaGlass','lit','shade','hen0','hen1')):draw(t)
# Bake parked vehicle shadows into the same coordinate space as the buildings.
with (root/'cars.bin').open('rb') as fp:
 for name in json.loads((root/'cars.json').read_bytes()):
  v=np.frombuffer(read(),'<f4').reshape(-1,3)
  read();read()
  tris=v[np.frombuffer(read(),'<i4').reshape(-1,3)]
  if "--driving" in sys.argv:continue
  for key,x,h,z,angle,_ in meta['cars']:
   if key!=name:continue
   c,s=np.cos(angle),np.sin(angle)
   rot=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f')
   draw(tris@rot+(np.array([x,h,z],'f')-origin))
print('raster',atlas.shape,flush=True)
from scipy.ndimage import maximum_filter
atlas=maximum_filter(atlas,2)
height=np.repeat(np.repeat(heights[:-1,:-1],r,0),r,1)
mask=np.clip((occ-height)*1.35,0,1)
ao=gaussian_filter(mask,2.8)*.57+gaussian_filter(mask,10.)*.43
result=np.stack([atlas/24.,ao],axis=-1)
(root/('drive_light.bin' if '--driving' in sys.argv else 'light.bin')).write_bytes(zlib.compress(np.rint(np.clip(result,0,1)*255).astype('u1').tobytes(),3))
