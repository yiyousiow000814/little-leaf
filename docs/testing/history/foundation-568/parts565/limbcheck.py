from pathlib import Path
from PIL import Image
import json,math,sys
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.geometry_qa.anatomy import skeleton
from tools.geometry_qa.handoff import opaque_radius
b=Path(__file__).resolve().parent
p=b/'limb1'
load=lambda f:json.loads(f.read_bytes())
parents={'body':None}
for side in ['near','far']:
 for child,parent in [('shoulder','body'),('hand','shoulder'),('hip','body'),('foot','hip'),('shoe','foot')]:
  parents[side+'_'+child]=parent if parent=='body' else side+'_'+parent
poses=load(p/'0.json')
assert len(poses)==24
for key,joints,strokes in poses:
 assert skeleton({k:tuple(joints[k]) for k in parents},parents,1e-5).passed
 assert len(strokes)==4
 for side in ['near','far']:
  for link,end,length in [('shoulder','hand',10.5),('hip','foot',6 if key['seated'] else 9.5)]:
   start=joints[side+'_'+link];dest=joints[side+'_'+end]
   assert abs(math.dist(start,dest)-length)<.00001
   assert any(math.dist(start,a)<.00001 and math.dist(dest,c)<.00001 for a,c,_ in strokes)
print('Neutral and seated',len(poses))
recs=load(b/'saveguard/roles/pickup.json')
holds=[q for q in recs if q['payload']=='drink']
x,y=[np.array(Image.open(p/f'{i}.png'))[:,:,3] for i in [2,3]]
overlap=[]
for i,(q,r) in enumerate(zip(holds,load(p/'1.json'),strict=True)):
 assert not q['far'] and q['contact'] and r[0]==q['tick']
 assert math.dist(r[1],r[3])<.00001 and math.dist(r[1],q['hand_grip'])<.00005
 assert math.dist(r[2][-1][1],q['actual_endpoint'])<.00005
 # Only the central 8x8 local window to avoid neighboring captures.
 j,k=(i//6)*256+150,(i%6)*256+128
 roi=np.s_[j-32:j+32,k-32:k+32]
 opaque=int(((x[roi]==255)&(y[roi]==255)).sum())
 assert opaque>0
 overlap.append([q['tick'],opaque])
print('Opaque at grip',min(n for _,n in overlap),max(n for _,n in overlap))
proof=[]
for i in [0,42]:
 seq=recs[i:i+42]
 assert len(seq)==42 and len({tuple(q['grip']) for q in seq})==1
 # With stance fixed, the tip traces two segments parameterized by smoothstep.
 root=[7,-24]
 start=[root[0]+10.5*7/math.sqrt(58),root[1]+10.5*3/math.sqrt(58)]
 grip=seq[0]['grip']
 finish=[13,-17]
 for q in seq:
  t=q['phase']
  a,c=(start,grip) if t<.65 else (grip,finish)
  u=t/.65 if t<.65 else (t-.65)/.35
  u=u*u*(3-2*u)
  assert math.dist(q['tip'],[v+u*(w-v) for v,w in zip(a,c)])<.00005
 for label,a,c in [('approach',start,grip),('hold',grip,finish)]:
  d=[y-x for x,y in zip(a,c)]
  u=min(1,max(0,sum((s-z)*v for s,z,v in zip(root,a,d))/sum(v*v for v in d)))
  closest=[x+v*u for x,v in zip(a,d)]
  lo=math.dist(root,closest);hi=max(math.dist(root,a),math.dist(root,c))
  proof.append(dict(first_tick=seq[0]['tick'],phase=label,min_tip=lo,max_tip=hi,max_overrun=10.5-lo))
  print(proof[-1])
  assert hi<10.50001
cup=load(b/'export4/parts.json')['parts']['cup-filled']
mask=Image.open(b/'export4'/cup['file']).getchannel('A')
# A point one unit right of the grip remains inside both the glass and
# a width 4.8 arm capsule because the grip is on its center segment.
bound=opaque_radius(mask,[v-3*18 for v in cup['pivot']],18)
assert bound>0
print('Glass opaque lower bound',bound)
data=dict(poses='0.json',fields=['settings','local joints','painted limb strokes'],parents=parents,held='1.json',held_fields=['tick','near tip','painted strokes','cup grip'],intervals=proof,opaque_overlap_at_8x=overlap,glass_opaque_radius=bound,reference='Back-facing turn zero with fixed displayed stance. Open physical depth, joint limits and other approaches. Profile plus seat is a synthetic input, not a live observation.')
(p/'contact.json').write_text(json.dumps(data,indent=2))
