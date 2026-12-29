"""Check the six custom house archives against an extracted #740 map.

Usage: python tools/town/check_city_homes.py MAP_DIR [output.json]
"""
import json
from pathlib import Path
import sys
import numpy as np
from audit_facades import read_block
from city_homes import load, COUNTS

SLUGS={'雪山村庄':'snow','森林小镇':'canopy','热带岛屿':'breeze',
       '红岩村':'kiln','白鹤城':'crane','灯河港':'fogport'}


def audit(d):
    houses=load(d)
    slug=SLUGS[d.name]
    target=Path(__file__).resolve().parents[2]/'game/town'/slug
    meta=json.loads((target/'houses.json').read_bytes())
    seen=set()
    count=0
    for i,groups in enumerate(meta['streams']):
        with (target/f'houses{i:02d}.bin').open('rb') as fp:
            for material,key in groups:
                v,n,c,index=[np.frombuffer(read_block(fp),dtype='<f4') for _ in range(4)]
                assert not index.size and n.size==v.size and c.size*3==v.size*4
                assert v.size%9==0 and all(np.isfinite(a).all() for a in (v,n,c))
                count+=v.size//9
                if key and v.size:seen.add(0 if key==-1 else key)
            assert not fp.read(1)
    assert count==meta['faces']
    assert not houses.keys()-seen,sorted(houses.keys()-seen)
    annexes=0
    for k,h in houses.items():
        z=meta['anchors'][str(k)][1]
        parts=h.get('_also',[])
        annexes+=len(parts)
        for part in [h,*parts]:
            assert abs(part['位置']['一楼地板海拔']-z)<.001,(k,z)
    assert len(houses)+annexes==COUNTS[d.name]
    details={}
    if slug=='snow':
        for key in ('benches','chimneys'):
            expected={k for k,h in houses.items() if ('炉墙' if key=='benches' else '烟囱')in h['外观']}
            assert {r[0] for r in meta[key]}==expected
            details[key]=len(expected)
    elif slug=='crane':
        expected={str(k) for k,h in houses.items() if '高门'in h['外观']}
        assert expected<=meta['flights'].keys() and '7747'in meta['anchors'] and '7747'not in expected
        details['high_doors']=len(expected)
    elif slug=='fogport':
        expected={str(k) for k,h in houses.items() if '灯窗'in h['外观']}
        assert expected<=meta['beacon_windows'].keys() and 7556 in seen and 7556 not in houses
        details['beacon_houses']=len(expected)
    elif slug=='breeze':
        expected=sum(len(h['外观']['门'])+sum(g['种'] in ('窗板','货台') for g in h['外观']['格'])
                     for h in houses.values())
        assert sum(len(s)==10 for s in meta['shutters'])==expected
        details['hinges_and_blinds']=expected
    elif slug=='canopy':
        assert annexes==11
        details['galleries']=sum('廊'in h['外观'] for h in houses.values())
    return dict(owners=len(houses),annexes=annexes,faces=count,**details)


if __name__=='__main__':
    report={}
    for town in SLUGS:
        report[town]=audit(Path(sys.argv[1])/town)
        print(town,report[town])
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
