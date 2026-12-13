from stage import *
from math import dist
from ast import literal_eval
path=q/'saveguard/d'
trial=q/'saveguard/f/liftcounter'
orig=path/'originalcounter'
ref=b/'saveguard/counter'
assert (trial/'timeline.jsonl').read_bytes()==(orig/'timeline.jsonl').read_bytes()==(ref/'timeline.jsonl').read_bytes()
def seq(p):
 return [json.loads(x) for x in (p/'index.jsonl').read_text().splitlines()]
assert seq(trial)==seq(orig)
rows=[json.loads(l[6:]) for l in (trial/'engine.log').read_text().splitlines() if l.startswith('JOINT ')]
out={}
for action in ['preparing_food','plating']:
 r=[x for x in rows if x[0]==action]
 print(action,len(r))
 if not r:continue
 trace=[]
 for row in r:
  s,e,h,g=map(literal_eval,row[3:7])
  assert abs(dist(s,e)-5.25)<.0001 and abs(dist(e,h)-5.25)<.0001
  trace.append(dict(t=row[1],shoulder=s,elbow=e,hand=h,goal=g,reach=dist(s,g),miss=dist(h,g)))
 print('range',min(x['reach'] for x in trace),max(x['reach'] for x in trace),'min miss',min(x['miss'] for x in trace))
 out[action]=trace
(q/'chef.json').write_text(json.dumps(out,indent=1))

lifts=[json.loads(l[5:]) for l in (trial/'engine.log').read_text().splitlines() if l.startswith('LIFT ')]
assert len(lifts)==32
assert len(out['preparing_food'])==90 and len(out['plating'])==90
for i,row in enumerate(lifts):
 phase,plate,wrist,site,origin=row
 plate,wrist,site,origin=map(literal_eval,(plate,wrist,site,origin))
 ref=out['plating'][58+i]
 assert abs(ref['t']-phase)<1e-6 and dist(wrist,ref['hand'])<.0001
 assert ref['miss']<2.4
 ref['plate']=plate;ref['body_shift']=origin
 if i==0:print('transfer',phase,origin,plate,wrist,dist([plate[0]+origin[0],plate[1]+origin[1]],[26.52,-38.26]))
print('end',plate,origin)
(q/'chef.json').write_text(json.dumps(out,indent=1))
