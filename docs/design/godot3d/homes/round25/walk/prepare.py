"""From repo root, rebuild block two from #740 plans and actual tread meshes.
Keep all twelve baseline entries and street starts from round 21 unchanged.
"""
from pathlib import Path
import sys,json,subprocess
import numpy as np
sys.path.insert(0,"tools/country")
source="9942b0b0"
new=Path(__file__).resolve().parent
old=new.parents[1]/'round21'
def get(name):
    path=source+":docs/design/world/codex/小叶镇/站前街第二段/"+name+".json"
    return json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",path]))
front=get("station/street")
first=json.loads((old/'routes.json').read_bytes())
import through_walk as w
w.REV=source
house={str(t['编号']):t for t in front['房子']}
drawn={str(h['编号']):h for h in get('程序/twelve')}
banks={label:w.Pack(name)for label,name in (('park','terrain/rooms/decor/park.bin'),('stair','town/stair_fixes.bin'))}
pack=w.Pack("town/interior_data/leaf.bin")
plans={row[0]:row for row in pack.index}
src=w.Source()
roads=src.roads("小叶镇")
src.close()
def gate(k):
    h=house[k];d=h['门'];a,b=h["往右"]
    u=d['门轴'][0]+d['宽']*.5*d['推开往哪边转']
    x,z=np.array(h["门面正中"])+u*np.array([a,b])
    return [k,round(x,4),h['地板海拔'],round(z,4),a,b,d['宽'],d['高']]

known={r['id']:r for r in first}
second=[]
for k,h in house.items():
    p=plans[k]
    assert h['往右']==drawn[k]['位置']['往右'] and h['门面正中']==drawn[k]['位置']['门面正中']
    assert p[11]==drawn[k]['层数']
    stairs=w.stairs('leaf',p,pack,banks)
    assert len(stairs)+1==p[11]
    g=gate(k)
    if k in known:
        # The old width column denotes the structural gap, 12 mm wider
        # than the leaf. The floor, centre and axes must match the revision.
        assert np.allclose(g[1:6],known[k]["gates"][0][0][:5],atol=.001,rtol=0)
        assert stairs==known[k]["flights"]
        continue
    links=w.starts(g,roads)
    # At 17647 the nearby feeder is off to the side. Start across the
    # entire sidewalk from the station road, as for the other shopfronts.
    links=[v for v in links if np.linalg.norm(np.array(v)-[g[1],g[3]])>=10.]
    assert links
    second.append(dict(slug='leaf',id=k,use=h['用途'],name=drawn[k]['名字'],storeys=p[11],
                       gates=[[g[1:],links]],flights=stairs))
for obj in [*banks.values(),pack]:
    obj.fp.close()
assert len(second)==15 and len(known)==12
routes=second+first
print(len(routes),sum(r["storeys"] for r in routes),"floors")
(new/"routes.json").write_bytes(json.dumps(routes,ensure_ascii=False,separators=(',',':')).encode())
