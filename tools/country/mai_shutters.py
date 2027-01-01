"""B34. Run with #740 codex/麦丘村 and the room_windows.py environment.
Re-emit only the indicated window pages. Keep hand edits to other pages.
"""
from pathlib import Path
import json, zlib, sys, tempfile, struct
def archive(p):
 b=p.read_bytes();x=4+int.from_bytes(b[:4],'little')
 return {k:[zlib.decompress(b[x+pos:x+pos+n]) for pos,n,l in v] for k,v in json.loads(b[4:x]).items()}
import room_windows as r
w=r.ROOT/'wheat'
pages={str(off):name for name,off,v,cc in r.packets(w,r.unpack(w,'village.json'),'homes')}
A=archive(r.P/'wheat_windows.bin')

import facades5 as fac,numpy as np
path=Path(sys.argv[1])
houses=[h for F in ['麦丘','没有街名'] for h in r.unpack(path,'房子设计/房子/'+F+'.json')]

def find(g,s,base):
 x,y,w,h=s['中'],s.get('底',0)+base,s['宽'],s['高']
 raw=fac.Local(g.x,g.y,g.h,g.a,'obsolete')
 for side in (-1,1):
  u=x+side*(w*.75+.08)
  raw.b(u,-.064,y+h*.5,w*.49,.054,h,s['窗板'])
  for i in range(1,8):raw.panel(u,-.094,y+h*i/8,.42*w,.03,fac.shade(s['窗板'],.72))
 rows=np.array(r.groups.pop('obsolete'),'<f4')
 v=rows[:,:3,[0,2,1]].tobytes()
 return v

seen=[]
original=fac.window
def record(f,s,p,base):
 original(f,s,p,base)
 if '窗板' in s:
  seen.append((f,s,base))
fac.window=record
data={}
restore={'11089'}
# Garage skins share a facade with windows in these drawings. Hold
# conflicting leaves until the supplier resolves the two sources.
garages={name.split('#')[1]:tri.reshape(-1,3)
         for name,off,tri,_ in r.packets(w,r.unpack(w,'village.json'),'village')
         if name.startswith('Fences#') and len(tri)==642}
assert len(garages)==18
blocked=[]

for key,count in r.wheat_plates(path,{h['编号']:h for h in houses}):
 for g,s,base in seen:
  x=s['中'];y=base+s['底'];w,h=s['宽'],s['高']
  a,b,c=g.at(x,0,y)
  # Finished scenes and A08 are deliberately excluded.
  if key in ("11051","11082","11084","11090","11059","11063","11067","13607"):continue
  if key in garages:
   local=garages[key]-[a,c,b]
   u=local[:,0]*g.c+local[:,2]*g.s
   z=-local[:,0]*g.s+local[:,2]*g.c
   if z.min()<.3 and z.max()>-.3 and u.min()<w and u.max()>-w:
    blocked.append(key)
    continue
  buf=find(g,s,base)
  page=next(i for i in A if pages[i]==g.key+'#'+key)
  index=A[page][0].find(buf)
  if index<0:
   if key not in restore:
    print('Review separately',key,s['面'],s['中'])
    continue
   index=0
  assert index%36==0
  width,height=s['窗板每扇']
  fold=s.get('窗板折',1)
  assert abs(width*2*fold-w)<.001 and abs(height-h)<.001
  data.setdefault(page,[]).append([key,-1 if key in restore else index//36,round(a,5),round(c,5),round(b,5),round(g.a,7),width,height,s['窗板'],fold])
 seen.clear()


def bare(f,s,p,base):
 original(f,{k:v for k,v in s.items() if k!='窗板'},p,base)
fac.window=bare
print('Held for garage:',blocked)
target=r.P
with tempfile.TemporaryDirectory() as tmp:
 r.P=Path(tmp)
 r.bake(path,'wheat')
 B=archive(r.P/'wheat_windows.bin')
fac.window=original
output={}
for i in A:
 mat,owner=pages[i].split('#',1)
 if owner in restore and mat in ('Walls','Windows'):
  output[i]=B[i]
 elif i in data:
  raw=A[i].copy()
  for _,first,*rest in sorted(data[i],key=lambda t:-t[1]):
   for channel,stride in enumerate((36,36,48)):
    raw[channel]=raw[channel][:first*stride]+raw[channel][(first+52)*stride:]
  output[i]=raw
chunks=bytearray()
def pack(raw):
 start=len(chunks)
 chunks.extend(zlib.compress(raw,7))
 return [start,len(chunks)-start,len(raw)]
result={i:[[pack(c) for c in block],data.get(i,[])] for i,block in output.items()}
meta=json.dumps(result,separators=(',',':')).encode()
(target/'mai_shutters.bin').write_bytes(struct.pack('<I',len(meta))+meta+chunks)
print(len(set(q[0] for items in data.values() for q in items)),'homes',len(output),'pages',sum(map(len,data.values())),'pairs')
