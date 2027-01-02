import csv
import json
import subprocess as sp
from pathlib import Path


def git(*args,input=None):return sp.check_output(['git','-c','gc.auto=0',*args],input=input)
def base28(p,rev='f8a58fa9'):return git('show',rev+':docs/design/world/codex/'+p)
def geo28(place):return json.loads(base28(place+'/地图/小物件.geojson'))['features']
def csv28(p,rev='f8a58fa9'):return list(csv.DictReader(base28('共用/路灯/'+p+'.csv',rev).decode('utf-8-sig').splitlines()))
h=Path("docs/design/godot3d/homes")
d=h/"night"/"lamps"
d.mkdir(exist_ok=True,parents=True)
out=Path("game/terrain/places")
old=csv28('旧灯挪了哪些')
new=csv28('新加的路灯')
pole={int(r["id"]):(float(r["mapx"]),float(r["mapz"])) for r in csv.DictReader((h/'round27/width/all.csv').open(encoding='utf-8-sig')) if r["id"].isdigit()}
prev=csv28('旧灯挪了哪些','6559126a')
origin={(r['地方'],r['旧 x'],r['旧 y']):(float(r['新 x']),float(r['新 y'])) for r in prev if r['新 x']}
delta={origin.get((r['地方'],r['旧 x'],r['旧 y']),(float(r['旧 x']),float(r['旧 y']))):(float(r['新 x']),float(r['新 y'])) for r in old if r['新 x']}
active=json.loads((out/'world_lamps.json').read_bytes())
feet={r[-1]:(r[0],r[2]) for r in active['new']+active['old']}
with (d/'styles.csv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['id','street','map_x','map_z','style','face','preview_only','world_x','world_z'])
 data={}
 for city,street,legacy in [('小叶镇','站前街',list(range(10334,10380))+list(range(10449,10453))),('星川','深夜食堂街',list(range(11280,11290))), ('灯河港','灯河步道',list(range(12446,12464)))]:
  src={tuple(t['geometry']['coordinates']):t['properties'] for t in geo28(city) if t['properties'].get('face') is not None and t['properties'].get('style')}
  selected={i:(float(r['x']),float(r['y'])) for i,r in enumerate(new,1) if r['地方']==city and r['街']==street}
  for i in legacy:selected[i]=delta.get(pole[i],pole[i])
  for i,pt in selected.items():
   a=src[pt]
   assert not a.get("on_wall") and a["style"] in {"小叶镇_大街_高","小叶镇_大街_低","星川_步行街_高","星川_步行街_低","灯河港_街上_低","灯河港_街上_高"}
   data[str(i)]=[a["style"],a["face"]]
   writer.writerow([i,street,*pt,*data[str(i)],int(city=='星川' and i not in (1,2,3,11289)), *feet[i]])
  print(city,len(selected))
(out/'lamp_styles.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode())
