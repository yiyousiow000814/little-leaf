import statistics as st, json,math
from pathlib import Path
def stats(v):
 return round(sorted(v)[math.ceil(len(v)*.95)-1]/1000,3)
for folder in (Path('.'),Path('live575')):
 for key in (['A-ordinary-[56]','B-ordinary-[47]','A-pressure-[12]','B-pressure-[03]'] if folder==Path('.') else [p+'-'+a+m+'-[ab]' for p in ['win','web','sw'] for m in ['WLM','WM'] for a in ['','planes_']]):
  runs=[json.loads(f.read_bytes()) for f in folder.glob(key+'/result.json')]
  rows=[r for x in runs for r in x['data']];cpu=[r for x in runs for r in x.get('cpu',[])]
  if rows:print(key,len(rows),'p95 frame/pre/draw',*[stats(v) for v in list(zip(*rows))[:3]],'mean cpu',*[round(st.mean(v)/1000,3) for v in zip(*cpu)])
