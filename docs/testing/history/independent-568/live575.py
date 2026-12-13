from pathlib import Path
import sys,json,statistics as st,hashlib,contextlib,io
from copy import deepcopy
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'gate575')]
from verify_frames import read,qualify,reference_digest,check_planes
from compare_live import compare
from measure import timings
from paired import signature
base=Path(__file__).resolve().parent
def run(folder,platform):
 root=base/folder
 stage=root/'stage/game'
 checksum=(stage/'candidate.sha').read_text().strip()
 print(folder,platform,checksum)
 for load in ['WLM','WM']:
  sig=None
  for variant in ['','planes_']:
   key=variant+load
   films=sorted(p.parent for p in root.glob(platform+'-watch_'+key+'-*/result.json'))
   timed=sorted(p.parent for p in root.glob(platform+'-'+key+'-*/result.json'))
   if len(films)>=2 and variant:
    controls=sorted(p.parent for p in root.glob(platform+'-watch_'+load+'-*/result.json'))
    for ctrl,cand in zip(controls,films):
     buf=io.StringIO()
     try:
      with contextlib.redirect_stdout(buf):compare(ctrl,cand)
      print('pixel pass',ctrl.name,cand.name)
     except Exception:raise
   for p in timed:
    try:
     row=read(p)
     assert row['supervision']['source']==checksum
     if sig is None:sig=signature(row)
     assert sig==signature(row)
     for name,h in row['supervision']['assets'].items():assert hashlib.sha256((stage/name).read_bytes()).hexdigest()==h
     metrics=timings(p/'result.json')
     col=[x[8] for x in row['data']]
     print(p.name,'live',row['live_frames'],'peak MiB',round(max(col)/1048576,2),'delta MiB',round((col[-1]-col[0])/1048576,2),'P95',metrics['p95_ms'],'witness count',len(films))
     if len(films)==2:
      qualify(p,*films,json.loads((D/'witnesses.json').read_text())[films[1].relative_to(D).as_posix()])
      print('structural pass',p.name)
    except Exception:raise
for folder in (sys.argv[1:] if __name__=='__main__' else []):
 for platform in ('win','web','sw'):
  if list((base/folder).glob(platform+'-*M-*/result.json')):run(folder,platform)
