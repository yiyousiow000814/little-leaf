"""Summarise completed Godot doorway batches into portable review tables."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import sys
from hashlib import sha256
from math import hypot

OUT=Path(__file__).resolve().parents[2]/'docs/design/godot3d/homes/doorway'
OUT.mkdir(exist_ok=True,parents=True)
base=Path(sys.argv[1])
gates=[]
homes=defaultdict(list)
districts=defaultdict(Counter)
for p in sorted(base.glob("*.rows")):
    with p.with_suffix('.geo').open('rb') as fp:
        catalog,missing=json.loads(fp.read(int.from_bytes(fp.read(4),'little')))
    rows=[json.loads(line) for line in p.read_text().splitlines()]
    assert len(rows)==len(catalog)+len(missing),p
    assert not missing,p
    # A partial rescan must account for every original door exactly once.
    # Check the identity as well as the size before publishing the tables.
    expected=Counter((r[0],r[8] if len(r)>8 else 'door') for r in catalog)
    assert all(r[0]==p.stem for r in rows),p
    assert Counter((r[1],r[14]) for r in rows)==expected,p
    for row in rows:
        zone,key,state,x,y,z,c,s,w,dx,v,a,b,reason,kind,path,h=row
        result=[zone,key,state,kind,path,x,y,z,c,s,w,h,dx,v,a,b,reason]
        rounded=[round(val,5 if i in (8,9) else 3) if isinstance(val,float) else val for i,val in enumerate(result)]
        gates.append(rounded)
        homes[zone,key].append(rounded)
        districts[zone]['probes']+=1
        districts[zone]['passed']+=state=='pass'
assert len(districts)==57,len(districts)
gates.sort(key=lambda r:(r[0],r[1],r[5],r[7],r[6]))
reviews=[]
for (zone,key),rows in sorted(homes.items()):
    district=districts[zone]
    district['homes']+=1
    checked=[r for r in rows if r[3] in ('door','porch')]
    success=[r for r in checked if r[2]=='pass']
    open_bay=[r for r in rows if r[3]=='open' and r[2]=='pass']
    if success:state='through'
    elif open_bay:state='open_bay'
    elif not checked:state='no_gate'
    else:state='review'
    district[state]+=1
    hint='|'.join(sorted({r[2]+('/'+r[-1] if r[-1] else '') for r in rows if r[2]!='pass'}))
    if state not in ('through','open_bay'):
        reviews.append([zone,key,state,len(rows),hint,rows[0][3],*rows[0][5:8]])
totals=sum(districts.values(),Counter())
fields=['homes','through','open_bay','review','no_gate','probes','passed']
summary=[[k,*[d[t]for t in fields]]for k,d in [*sorted(districts.items()),('total',totals)]]
def step_at(zone,key,x,z):
    rows=homes.get((zone,key),[])
    nearest=min(rows,key=lambda r:hypot(x-r[5],z-r[7]))
    gap={('dukou','11235'):.55,('oldcity','3312'):.395,('oldcity','5748'):.47,('star','18094'):.395}.get((zone,key))
    if gap and hypot(x-nearest[5],z-nearest[7])>.015:
        # On narrow approaches, the stair flight is parallel to the facade.
        assert hypot(x+gap*nearest[9]-nearest[5],z-gap*nearest[8]-nearest[7])<.015
        return nearest
    assert hypot(x-nearest[5],z-nearest[7])<.015,(zone,key,x,z)
    return nearest

with (OUT/'first_steps.csv').open(encoding='utf-8-sig',newline='') as first:
    sites=csv.reader(first)
    next(sites)
    steps=[step_at(zone,key,float(x),float(z)) for zone,key,x,z in sites]
assert len(steps)==267
print("Original stoop checks",Counter(r[2] for r in steps))
source=OUT.parents[4]/'game/terrain/places/stoops.json'
current=[step_at(zone,key,x,z) for path in (source,source.with_name('stoops2.json')) if path.exists()
         for zone,rs in json.loads(path.read_bytes()).items() for key,x,z,*_ in rs]
print("Current stoop checks",Counter(r[2] for r in current))
for name,header,rows in [
    ('current_steps','区,房号,测步,类型,路线,东,高,南,向右东,向右南,宽,门高,横移,末段纵距,前高,后高,阻挡',current),
    ('steps','区,房号,测步,类型,路线,东,高,南,向右东,向右南,宽,门高,横移,末段纵距,前高,后高,阻挡',steps),
    ('entrances','区,房号,测步,类型,路线,东,高,南,向右东,向右南,宽,门高,横移,末段纵距,前高,后高,阻挡',gates),
    ('review','区,房号,待查,测点数,未通过原因,首测点类型,东,高,南',reviews),
    ('districts','区,房号数,登记入口已通,敞面已通,有门待查,未定位待查,测点数,测点通过',summary)]:
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split(','))
        writer.writerows(rows)
print(totals)
print(Counter((r[3],r[2])for r in gates))
print(Counter(r[4]for r in gates if r[2]=='pass'))

real = [r for r in gates if r[3] in ('door','porch')]
steps_ok = sum(row[2]=='pass' for row in steps)
issues = Counter(row[2] for row in real if row[2]!='pass')
lines = [
    '## 本次结果','',
    f"逐户检查 {len(homes):,} 个房号，其中 **{totals['through']:,} 个房号至少有一处登记入口往返通过**，另有 {totals['open_bay']} 个敞面棚亭通过。余下 {len(reviews):,} 个列入逐户待核清单，含 {totals['review']:,} 个有登记门的房号与 {totals['no_gate']} 个没有可确认地面入口的房号。",
    '',
    f"按登记门逐个统计，{sum(r[2]=='pass' for r in real):,} / {len(real):,} 处往返通过。另行复测的首批台阶有 {steps_ok} / {len(steps)} 处通过，现有台阶清单中有 {sum(r[2]=='pass' for r in current)} / {len(current)} 处通过。两组有重叠，均已包含在登记门数内。",
    '',
    '| 登记门未通过的阶段 | 数量 |','|---|---:|',
]
for k,title in [('start','起点被占'),('in_blocked','进入碰撞'),('in_grade','进入高差'),('floor','室内标高偏差'),('out_blocked','退出碰撞'),('out_grade','退出高差')]:
    lines.append(f'| {title} | {issues[k]} |')
if not issues:
    lines=lines[:5]
if len(reviews)==1 and reviews[0][:3]==['star','1330702','no_gate']:
    lines[2]=(f"逐户检查 {len(homes):,} 个房号，其中 **{totals['through']:,} 户有登记门可往返**，"
              f"{totals['open_bay']} 户从敞面进出。唯一没有独立地面门的是星川 1330702，"
              "保留在清单中，另见[两部电梯的往返实测](../shelters/lift-test.txt)。")
p=OUT/'README.md'
doc=p.read_text(encoding='utf-8-sig')
doc=doc.split('## 本次结果')[0].split('## 范围')[0].rstrip()+'\n\n'+'\n'.join(lines)+'\n\n## 范围'+doc.split('## 范围',1)[1]
p.write_text(doc.rstrip()+'\n',encoding='utf8',newline='\n')
files=['districts.csv','entrances.csv','review.csv','steps.csv','first_steps.csv','current_steps.csv',
       'trial_521.csv','trial_521.json','lowered.csv','bedding.csv','landings.csv',
       'followup.csv','revision.csv','passages.csv','room_changes.csv']
(OUT/'sha256.txt').write_text(''.join(f'{sha256((OUT/name).read_bytes()).hexdigest()}  {name}\n' for name in files),encoding='utf8',newline='\n')
