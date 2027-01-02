"""Retain the accepted workshop mesh whose original detailing helpers are missing.

To extract again, point this module at an unmodified b45da5c5 game/shell folder.
Only the workshop geometry, rig and lights are kept, without normals or materials.
Coordinates remain float32 in world space to preserve hinges and collision exactly.
"""
from pathlib import Path
import json
import struct
import zlib
import numpy as np

SOURCE=Path(__file__).with_name("source")/"workshop.npz"
NAME="Shop2488"

def extract(directory):
 data=json.loads((directory/"shops.json").read_bytes())
 site=data["sites"][NAME]
 def close(x,y,h):
  return (x-site[0][0])**2+(y-site[0][1])**2<16**2
 parts={k:v for k,v in data["parts"].items() if k.startswith(NAME+"_")}
 lights=[row for row in data["lights"] if close(*row[0])]
 payload={}
 with (directory/"shops.bin").open("rb") as f:
  def read():
   size,n=struct.unpack("<II",f.read(8))
   raw=zlib.decompress(f.read(n))
   assert len(raw)==size
   return np.frombuffer(raw,"<f4")
  hull=read().reshape(-1,3,3)[:,:,[0,2,1]]
  inside=close(*hull.T)
  assert (inside.all(0)==inside.any(0)).all()
  payload["collision"]=hull[inside.all(0)]
  for key,n in data["groups"]:
   vertices=read().reshape(n,3,3)
   read()
   colours=read().reshape(n,3,4)
   if key.startswith(NAME+"_"):
    payload[key]=vertices[:,:,[0,2,1]]
    payload["rgb_"+key]=np.rint(colours[:,0,:3]*255).astype("u1")
  assert not f.read()
 payload["meta"]=json.dumps(dict(site=site,parts=parts,lights=lights))
 np.savez_compressed(SOURCE,**payload)

def restore(g,meta):
 from mesh import groups,collision
 with np.load(SOURCE,allow_pickle=False) as src:
  info=json.loads(str(src["meta"]))
  assert np.allclose(g.at(0,0),info["site"][0],rtol=0,atol=.0001)
  assert abs(g.a-info["site"][1])<.00001
  meta["parts"].update(info["parts"])
  meta["lights"].extend(info["lights"])
  collision.extend(src["collision"].tolist())
  for key in src.files:
   if not key.startswith(NAME+"_"):continue
   v=src[key]
   rgb=src["rgb_"+key]
   kind=key.split("_")[1]
   # Split static faces only. Moving parts stay together on their original pivots.
   modes=np.full(len(v),kind,dtype="U16")
   if kind=="reed":
    # The archived hip and gable use two top and two lip triangles per
    # course. Thin the 36–45 mm steps to overlapping tufts of 6–10 mm.
    hips=4*23
    courses=hips+2*18
    strips=v[:courses*4].reshape(courses,4,3,3)
    lips=rgb[:courses*4].reshape(courses,4,3)[:,2:]
    assert (lips[:hips]==[150,119,81]).all() and (lips[hips:]==[140,88,57]).all()
    for i,course in enumerate(strips):
     depth=.008+.002*np.sin(i*1.71)
     top,lip=(.036,.045) if i<hips else (.038,.041)
     for offset,amount in [(0,top-depth),(2,lip-depth-.002)]:
      course[offset,2,2]+=amount
      course[offset+1,1:,2]+=amount
    lips[:hips]=[179,158,121]
    lips[hips:]=[175,146,105]
   if kind in ("body","roof"):
    u,w,h=v.astype(float).mean(1).T
    x=(u-g.x)*g.c+(w-g.y)*g.s
    y=(w-g.y)*g.c-(u-g.x)*g.s
    z=h-g.h
    r,b,c=rgb.astype(int).T
    colour=(r<<16)+(b<<8)+c
    if kind=="body":
     modes[(x>5.749)|(colour==0xd9cfc0)]="stone"
     modes[np.isin(colour,[0x37424a,0xce9247,0x507977])]="metal"
     modes[(x>.56)&(x<2.53)&(y>-3.94)&(y< -3.2)&np.isin(colour,[0xc9828a,0xb1696d,0xce8d83,0xa05c4a])]="paint"
     modes[np.isin(colour,[0x466485,0x558890])]="cloth"
     modes[(x>1.1)&(x<1.9)&(y>-4.73)&(y< -4.05)&(z>.48)&(colour!=0x5c4938)]="cloth"
     modes[(x<5.7)&np.isin(colour,[0xfff4df,0xd6ac8e,0xcfb09a,0xfffee9,0xeee4d0,0xceb797])]="nacre"
    else:
     modes[(x>5.74)&(colour==0xd9cfc0)]="stone"
     modes[(x>5.74)&np.isin(colour,[0x37424a,0xce9247,0x507977])]="metal"
   for mode in np.unique(modes):
    ids=modes==mode
    groups[NAME+"_"+mode].extend((*tri,tint) for tri,tint in zip(v[ids].tolist(),rgb[ids].tolist()))

if __name__=="__main__":
 import sys
 extract(Path(sys.argv[1]))
