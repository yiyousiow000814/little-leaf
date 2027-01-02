# bake one place again with Codex's own program, with the level parking places pressed into the ground and the cars moved
import sys,os,json,shutil,numpy as np
from pathlib import Path
name=sys.argv[1];steps=sys.argv[2:];T='/tmp/r/cx/tools/';sys.path[:0]=[T+'town',T+'wheat',T+'shell'];os.chdir('/tmp/r/cx')
src=Path('/tmp/r/mp/docs/design/world/codex')/name;D=Path('/tmp/car/place')/name;shutil.rmtree(D,ignore_errors=True);shutil.copytree(src,D,ignore=shutil.ignore_patterns('*.jpg'))
P=json.load(open(f'/tmp/r/mp/docs/design/world/codex/共用/停车的地方/停车平台/{name}.json'));P['挪动']=[]
SITE=json.load(open('/tmp/car/site.json')).get(name,{});q=D/'地图/道路高度.json';J=json.loads(q.read_bytes())
for r_ in J['道路']:
    for a,b in SITE.get('台阶',[]):
        if r_['线形'][0][:2]==a:r_['台阶']=b
q.write_text(json.dumps(J,ensure_ascii=False))
P['挪动']=SITE.get('挪动',[]);P['平台']=[p for p in P['平台'] if not any(abs(p['中心'][0]-a)+abs(p['中心'][1]-b)<.5 for a,b in SITE.get('不要的平台',[]))]+SITE.get('新平台',[])

f=D/'地图/小物件.geojson';J=json.loads(f.read_bytes())
for m in P['挪动']:
    q=J['features'][m[0]];assert q['properties']['kind']==m[1];q['geometry']['coordinates']=m[4:6]
    if len(m)>6:q['properties']['angle']=m[6]
J['features']=[q for i,q in enumerate(J['features']) if [i,q['properties']['kind']] not in SITE.get('拿掉',[])]
f.write_text(json.dumps(J,ensure_ascii=False))

for nm,k in (('地块','拿掉地块'),('路面','拿掉路面')):
    q=D/f'地图/{nm}.geojson';J=json.loads(q.read_bytes());J['features']=[f_ for i,f_ in enumerate(J['features']) if i not in SITE.get(k,[])];q.write_text(json.dumps(J,ensure_ascii=False))
sys.argv=['x',str(D)]
import regions as R,reg_land,topo
R.D=D;R.slug=R.PLACES[name];R.out=Path('/tmp/car/new/'+R.slug);R.out.mkdir(parents=True,exist_ok=True);(R.out.parent/'coast.tscn').write_bytes((R.shared.ROOT/'game/town/coast.tscn').read_bytes())
sys.path.insert(0,'/tmp/tidy')
def press():
    if getattr(topo,'pressed',0):return
    topo.pressed=1
    import tidy;tidy.install(topo,D,P['平台'],[(11478,3372)] if name=='雪山村庄' else [],SITE.get('楼梯',[]),SITE.get('露台车库'),SITE.get('雪'),SITE.get('合用',[]))
R.jsonfile_=R.jsonfile
def jf(p,d):
    press();return R.jsonfile_(p,d)
R.jsonfile=jf
t=reg_land.terrain;reg_land.terrain=lambda *a:(press(),t(*a))[1]
import reg_snow_8132;reg_snow_8132.switchback=lambda *a:None
R.bake(steps)
