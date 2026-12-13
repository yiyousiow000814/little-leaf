from stage import *
from math import *
import ast
def mix(a,b,t):return [x+t*(y-x) for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def mag(a):return hypot(*a)
def angle(a):return degrees(atan2(a[1],a[0]))
def ramp(x):x=min(1,max(0,x));return x*x*(3-2*x)
def wrist(t,u):
 if t==0:return [-4.5,-4.3]
 if t==1:return [-4.45,-6+2*u]
 if t==2:return [-4.75+.3*u,-7+3*u]
 return [3.75-8.25*ramp((u-.46)/.54),-.85-3.65*ramp((u-.46)/.54)]
def certify(t,r,last):
 # Linear cup translation in eased progress; the largest derivative of smoothstep is 1.5.
 # Upper bound for distance and angle changes over a half grid step.
 arm=r['shoulder']; start=add(r['grip'],[4,3]);end=add(last['hand_grip'],[4,3])
 v=dist(start,end)+[0,2,3.02,hypot(8.25,3.65)*1.5/.54][t]
 N=4096
 eps=v/(2*N)+.00015
 lengths=[];ang=[];cover=[];bend=[]
 for i in range(N+1):
  u=i/N;off=wrist(t,u)
  p=add(mix(start,end,u),off);ray=sub(p,arm);d=mag(ray)
  lengths.append(d);ang.append(angle(ray));bend.append(degrees(2*acos(d/10.5)))
  # Conservative inner trapezoid of the glass, avoiding rounded ends.
  # Assumes a back-of-glass grip when the palm moves inside the profile.
  assert -7.01<=off[1]<=-.84
  cover.append(max(0,abs(off[0])-(2.4 if off[1]>-1.1 else 2.8-.1*off[1])))
 assert max(lengths)+eps<10.5
 radius=2.2 if r['far'] else 2.4
 assert max(cover)+eps<radius
 return dict(max_reach=max(lengths)+eps,min_reach=min(lengths)-eps,projected_palm_support=radius-max(cover)-eps,sweep_upper=max(ang)-min(ang)+2*degrees(asin(eps/(min(lengths)-eps))),flexion_range_sample=[min(bend),max(bend)])
def point(v):return list(ast.literal_eval(v))
def ready(p):
 return (p/'engine.log').exists() and 'OBSERVED ' in (p/'engine.log').read_text()
summary=[]
for t,name in enumerate(ranges):
 if name=='counter':continue
 d=json.loads((b/'saveguard'/name/'pickup.json').read_bytes())
 results=[certify(t,d[j],d[j+41]) for j in (0,42)]
 print(t,results[0])
 p=q/'saveguard'/('d' if t<2 else 'c')/(('follow' if t<2 else 'trial')+name)
 if t==3:p=q/'saveguard/f/lowervalid3'
 control=q/'saveguard'/('d' if t==1 else 'c')/('original'+name)
 if not ready(p) or not ready(control):continue
 a=(p/'timeline.jsonl').read_bytes()
 assert a==(control/'timeline.jsonl').read_bytes() and (b/'saveguard'/name/'timeline.jsonl').read_bytes().startswith(a)
 rows=[json.loads(l[6:]) for l in (p/'engine.log').read_text().splitlines() if l.startswith('JOINT ')]
 tracked=[];err=[]
 for row in rows:
  if row[0] not in ['collecting_drink','carrying_drink']:continue
  s,e,h,c,g=map(point,row[3:8])
  err.extend([abs(dist(s,e)-5.25),abs(dist(e,h)-5.25)])
  if row[-1]:assert dist(h,g)<.00015,(name,h,g)
  if row[9]:continue
  if row[0]=='collecting_drink':
   assert row[8]==(t in [1,2])
   i=len(tracked)
   truth=d[i]
   assert dist(s,truth['shoulder'])<.0001
   assert dist(c,add(truth['hand_grip'] if truth['contact'] else truth['grip'],[4,3]))<.0002
   assert truth['contact']==row[-1]
   assert dist(g,add(c,wrist(t,ramp((row[1]-.65)/.35))))<.00015
  tracked.append(dict(action=row[0],phase=row[1],shoulder=s,elbow=e,hand=h,bottom=c,contact=row[-1],overlay=row[8]))
 assert max(err)<.0001 and len(tracked)==62,(max(err),len(tracked))
 f0=json.loads((b/'saveguard'/name/'events.json').read_bytes())['collecting_drink'][0]['start']
 step=0
 for line in (b/'saveguard'/name/'roles.jsonl').open():
  tick=int(line.split(',',1)[0][1:])
  if tick<f0:continue
  if tick>=f0+62:break
  ref=json.loads(line)
  if ref[1]!='staff_1' or ref[9]:continue
  frame=tracked[tick-f0]
  x,y,trans=ref[17];root=ref[13][0]
  def reproject(point):
   xx,yy=add(point,root)
   return [trans[0]+xx*x[0],trans[1]+yy*y[1]]
  frame['tick']=tick
  frame['screen']={k:reproject(frame[k]) for k in ('shoulder','elbow','hand','bottom')}
  frame['bottom_relative']=[frame['bottom'][0]*ref[8],frame['bottom'][1]]
  frame['main_bottom_relative']=[(ref[16]['carry'][0]+4)*ref[8],ref[16]['carry'][1]+3]
  step+=1
 assert step==62
 print('cup change',[(k,dist(tracked[41][k],tracked[42][k])) for k in ('main_bottom_relative','bottom_relative')])
 print('peak travel',max(dist(g['bottom_relative'],h['bottom_relative']) for g,h in zip(tracked[41:],tracked[42:])))
 jumps=[(i,dist(x['hand'],y['hand'])) for i,(x,y) in enumerate(zip(tracked,tracked[1:])) if x['shoulder']!=y['shoulder']]
 print('entry/exit branch switches (local)',jumps)
 summary.append(dict(turn=t,held=results,states=tracked,local_switches=jumps,max_error=max(err)))
(q/'motion.json').write_text(json.dumps(summary,indent=1))
