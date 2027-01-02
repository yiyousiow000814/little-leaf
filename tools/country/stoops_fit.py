"""Close gaps between the top riser and threshold, using real centre profiles.
Run after stoops.py and a second doorway walk. Retain the measured steps only
where the bidirectional walk worked, or replace them with better fitted ones.
"""
import math
import sys
import struct
import json
from pathlib import Path
import numpy as np
import shapely as sh

folder=Path(sys.argv[1])
target=Path('game/terrain/places/stoops.json')
stairs=json.loads(target.read_bytes())

def profile(name,subset):
 p=folder/(name+'.geo')
 with p.open('rb') as fp:
  fp.read(int.from_bytes(fp.read(4),'little'))
  pieces=[]
  while buf:=fp.read(8):
   k,n=struct.unpack('II',buf)
   pieces.append(np.frombuffer(fp.read(n),'<f4').reshape(-1,3,3))
 pos=np.concatenate(pieces)
 tree=sh.STRtree(sh.box(pos[:,:,0].min(1),pos[:,:,2].min(1),pos[:,:,0].max(1),pos[:,:,2].max(1)))
 for r in subset:
  _,_,_,x,y,z,c,s,*_=r
  d=(pos[tree.query(sh.box(x-4,z-4,x+4,z+4))]-[x,y,z])@np.array([[c,0,s],[0,1,0],[s,0,-c]])
  a,b,w=d.transpose(1,0,2)
  ar=np.cross(b-a,w-a)
  good=(abs(ar[:,1])>.000001)&(abs(ar[:,1])>.5*np.linalg.norm(ar,axis=1))
  a,b,w,ar=[z[good] for z in (a,b,w,ar)]
  steps=np.arange(-3.01,.81,.05)
  u=np.zeros((len(steps),1,3));u[:,0,2]=steps
  x0=np.cross(b-a,u-a)[:,:,1]/ar[:,1]
  x1=np.cross(u-a,w-a)[:,:,1]/ar[:,1]
  h=a[:,1]+x0*(w-a)[:,1]+x1*(b-a)[:,1]
  mask=(x0>=-.0001)&(x1>=-.0001)&(x0+x1<=1.0001)&(h<=.17)&(h>=-2.2)
  height=np.where(mask,h,-9).max(1)
  yield r,steps,height


if __name__ == '__main__':
    for p in sorted(folder.glob('*.rows')):
        name=p.stem
        if name=='cape':continue
        rows=[json.loads(s) for s in p.read_text().splitlines()]
        passed={(r[1],round(r[3],2),round(r[5],2)) for r in rows if r[2]=='pass'}
        keep=[q for q in stairs.get(name,[]) if (q[0],round(q[1],2),round(q[2],2)) in passed]
        failures=[r for r in rows if r[2]!='pass' and r[14]=='door' and
                  ('shell' in r[13] or 'stoop' in r[13] or not r[13])]
        if failures:
            for r,t,h in profile(name,failures):
                _,key,_,x,y,z,c,s,w,_,hit,before,after,*_=r
                if hit>.4 or before-y>.07:continue
                diff=y-min(before,after)
                if diff<.245 or diff>1.88: continue
                width=max(.65,min(1.35,w-.075))
                def add(d,low,high,n,run=.32):
                    keep.append([key,round(x,4),round(z,4),round(math.atan2(s,c),7),round(float(d),3),
                                 -1,round(width,3),round(float(low),4),round(float(high),4),n,run])
                # Check top landing: many exported village stairs end at -34cm,
                # the next tread having been buried inside the plinth.
                flat=np.where((h>=-.042)&(h<.075)&(t<.07)&(t>hit-.16))[0]
                if len(flat):
                    face=t[flat[0]]
                    if face<-.16 and abs(hit-face)<.365:
                        strip=h[(t>face-.51)&(t<face-.085)]
                        if np.any((strip>-.39)&(strip<-.29)):
                            add(face-.012,y-.344,y-.004,1,.33)
                            continue
                # Enclosed foundations with no tread at all. Use a full
                # exterior stair in the gap, never carve into the interior.
                if -.6<hit<-.04 and not np.any((h>-.9*diff)&(h<-.08)&(t<-.01)&(t>hit-.47)):
                    count=max(1,math.ceil((diff-.004)/.21)-1)
                    if count*.307-hit>2.75: continue
                    if count>3 and name!='oasis': continue
                    add(hit+.15,y-diff,y-.004,count,.307)
                    continue
                # Missing floor immediately below a doorway.
                if -.195<hit<.12 and diff<.56:
                    add(.16,y-diff,y-.002,1 if diff<.433 else 2,.34)
        if keep:stairs[name]=keep
        elif name in stairs:del stairs[name]
    target.write_text(json.dumps(stairs,separators=(',',':')),encoding='utf8')
    print(sum(len(v) for v in stairs.values()),'fitted approaches')
