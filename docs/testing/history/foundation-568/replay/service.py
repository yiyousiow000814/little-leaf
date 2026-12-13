from stage import *
from hashlib import sha256
def load(path):return json.loads(path.read_bytes())
def bind(name):
 path=b/'saveguard'/name
 events=load(path/'events.json')
 needed={}
 for n,segment in enumerate(events['preparing_drink']):
  pickup=events['collecting_drink'][n]
  assert segment['end']+1==pickup['start']
  for k in range(segment['start'],pickup['end']+1):needed[k]=n
 out=[]
 for frame,(line,step) in enumerate(zip((path/'anchors.jsonl').open(),(path/'timeline.jsonl').open()),1):
  if frame not in needed:continue
  t,actors,*_=json.loads(line); T,money,guests,staff,*_=json.loads(step)
  assert frame==t==T
  actor=actors[1]; s=staff[1]
  assert s[0]=='waiter' and s[1]=='brew' and actor[8]==s[8] and actor[11]==s[5] and actor[15]==s[5]
  guest,=[x for x in guests if x[0]==s[2]]
  assert s[3]==guest[3]
  owner,worker,target=guest[6]
  assert (owner=='staff')==(s[7]=='drink')==(actor[10]=='drink')
  if owner=='staff':assert worker==1
  if owner=='station':assert target==actor[11]
  out.append([frame,actor[6],actor[7],owner,target,actor[8],actor[9],s[2],s[3],s[5],needed[t]])
 assert len(out)==504
 return out
if __name__=='__main__':
 rows=[r for name in ['roles','valid1','valid2','valid3'] for r in bind(name)]
 (q/'cycles.json').write_text(json.dumps(rows))
 print(len(rows))
