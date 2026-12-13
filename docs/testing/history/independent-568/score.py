from pathlib import Path
import statistics as st
import sys,json
D=Path(__file__).resolve().parent
from math import ceil

sys.path.insert(0,str(D/'gate'))
from verify_frames import read, inspect, film, qualify, reference_digest, differences
from paired import signature
from measure import timings
def pct(v,p): return sorted(v)[ceil(len(v)*p/100)-1]/1000
def readall(mode):
 dirs=sorted([p.parent for p in D.glob('?-'+mode+'-*/result.json') if 'failed' not in p.parent.name])
 rows={d:read(d) for d in dirs}
 assert len(rows)==(12 if mode=='ordinary' else 8)
 base=next(iter(rows.values()))
 for d,x in rows.items():
  assert signature(base)==signature(x),d
  assert x['end_state']==base['end_state'],(d,x['end_state'],base['end_state'])
  assert len(x['cpu'])==150 and min(r[3] for r in x['cpu'])>0
  if 'watch' in d.name: inspect(film(d))
  else:timings(d/'result.json')
 watched=[d for d in dirs if 'watch' in d.name]
 for d in watched[1:]:
  diff=differences(film(watched[0]),film(d))
  mismatch=[n for n,(a,b) in enumerate(zip(rows[watched[0]]['full'],rows[d]['full'],strict=True)) if a!=b]
  print('visual',mode,d.name,'of 150 mismatches',len(mismatch),mismatch[:8],len(diff))
  assert not mismatch and not diff
 for arm in ['A','B']:
  clips=[d for d in watched if d.name.startswith(arm)]
  timed=[d for d in dirs if d.name.startswith(arm) and d not in watched]
  if not timed:continue
  if len(clips)==2:
   digest=json.loads((D/'witnesses.json').read_text())[clips[1].name]
   print('replay identity check only',mode,arm,digest)
   for d in timed:qualify(d,*clips,digest)
  else:raise ValueError('INCOMPLETE WITNESSES '+arm)
  allrows=[r for d in timed for r in rows[d]['data']]
  cpu=[r for d in timed for r in rows[d]['cpu']]
  frames=[r[0] for r in allrows]
  print(mode,arm,'p95 per run',[(d.name,pct([r[0] for r in rows[d]['data']],95)) for d in timed])
  print('input, service, refresh, controller, frame, p95, p99, late, engine max MiB',*[round(st.mean(col)/1000,4) for col in zip(*cpu)],round(st.mean(frames)/1000,4),pct(frames,95),pct(frames,99),sum(f>14170 for f in frames),round(max(r[8] for r in allrows)/1048576,2))
  print('source',rows[timed[0]]['supervision']['source'],'end',base['end_state'])
if __name__=='__main__':
 for mode in ('ordinary','pressure'):readall(mode)
