from stage import *
from PIL import Image
import math
def load(p):return json.loads(p.read_bytes())
layers=load(b/'export4/parts.json')['parts']
alpha=(b/'export4/coverage.a8').read_bytes()
def inside(key,x,y):
 p=layers[key]
 i,w,h=p['mask']
 u,v=[int(a*18+c) for a,c in zip((x,y),p['pivot'])]
 return u>=13 and u<w-13 and v>=13 and v<h-13 and all(alpha[i+w*(v+dy)+u+dx]==255 for dy in (-12,0,12) for dx in (-12,0,12))
res=[]
for t,dir1,dir2 in [(1,'d/originalvalid1','d/followvalid1'),(2,'c/originalvalid2','d/trialvalid2')]:
 orig,test=[q/'saveguard'/x for x in (dir1,dir2)]
 states=load(q/'motion.json')[t]['states']
 index=[json.loads(l) for l in (test/'index.jsonl').read_text().splitlines()]
 for r in states[:42]:
  tick=r['tick']
  row=next(x for x in index if x[0]==tick)
  u,v,k=row[3:6]
  mirror=1 if t==1 else -1
  a,c=[Image.open(d/f'{tick}.png') for d in (orig,test)]
  masked=changed=total=0
  for y in range(70,139):
   for x in range(100,160):
    if a.getpixel((x,y))==c.getpixel((x,y)):continue
    total+=1
    xx=(x+.5-130+int(u)-u)/k*mirror
    yy=(y+.5-140+int(v)-v)/k
    if inside('shirt-1-front-b99578',xx,yy) or inside('head-1-front-open',xx,yy):changed+=1
  res.append([t,tick,total,changed])
 print(t,'changed interior',sum(r[3] for r in res if r[0]==t),'total changed',sum(r[2] for r in res if r[0]==t))
(q/'far.json').write_text(json.dumps(res))
