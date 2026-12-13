from live575 import *
from verify_frames import inspect,film
r=base/'live575'
films=sorted(p.parent for p in r.glob('win-watch*WLM-*/result.json'))
assert len(films)==4
reference=read(films[0])
for p in films:
 x=read(p);inspect(film(p))
 assert x['full']==reference['full'] and len(set(x['full']))==150
 assert x['supervision']['source']==(r/'stage/game/candidate.sha').read_text().strip()
 for f,h in x['supervision']['assets'].items():assert hashlib.sha256((r/'stage/game'/f).read_bytes()).hexdigest()==h
 print(p.name,reference_digest(p),x['live_frames'],x.get('planes'),x.get('sprites'),x.get('node_delta'))
assert len({read(p)['supervision']['run_id'] for p in films})==4
