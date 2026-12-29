"""Validate every household packet and generate repeatable room camera positions.
Usage: python tools/town/interior_check.py <#740 codex directory> <QA output directory>
Pass per-region shots.json to tools/town/cityqa.gd for the in-game captures.
"""
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

from interior_bake import designs, OUT, PLACES, VILLAGES


def records(base,slug):
    if slug=='star':
        from star_homes import designs as star_designs
        for h in star_designs(base):
            if not h.get('里面'):
                continue
            for i,level in enumerate(h['里面']):
                if '跟哪一层一样' in level:
                    h['里面'][i]={**h['里面'][level['跟哪一层一样']-1],**level}
            yield h
    else:
        for h in designs(base,slug):
            if slug!='oldcity' or not h.get('名字'):
                yield h


def verify(base,slug):
    raw=(OUT/(slug+'.bin')).read_bytes()
    offset=4+struct.unpack_from('<I',raw)[0]
    index=json.loads(raw[4:offset])
    metadata={r[0]:r for r in index}
    plans={str(h['编号']):h for h in records(base,slug)}
    assert plans.keys()==metadata.keys() and len(index)==len(plans)
    place='星川' if slug=='star' else PLACES[slug]
    heights=Path(base)/place/'地图/房子高度.json'
    ground={str(r[0]):r[1] for r in json.loads(heights.read_text('utf8'))['房子']}
    shells=OUT.parent/slug/'houses.json'
    anchors=json.loads(shells.read_bytes())['anchors'] if shells.exists() and slug in VILLAGES else {}
    for key,h in plans.items():
        row=metadata[key]
        anchor=key.split('_')[0]
        if slug in ('leaf','wheat','canopy') and anchor not in ground:
            anchor=str(int(anchor)//100)
        if slug=='kasa' and str(h.get('号','')).endswith('b'):
            anchor=str(h['号'])[:-1]
        if slug=='star':
            expected=h['位置']['一楼地板海拔']
        else:
            expected=70.93 if (slug,key)==('leaf','13308') else ground[anchor]
        from villages21 import PLACES as SURVEY21
        if place in SURVEY21:
            expected=anchors.get(key,[None,h['位置']['一楼地板海拔']])[1]
        assert abs(row[2]-expected)<.001,(slug,key,row[2],expected)
        assert [row[1],row[3]]==h['位置']['门面正中']
        assert row[4:6]==h['位置']['往右']
        assert abs(np.hypot(*row[4:6])-1)<.001,(slug,key,row[4:6])
        start=offset+row[8]
        data=zlib.decompress(raw[start:start+row[9]])
        assert len(data)==row[10]
        pos=4+struct.unpack_from('<I',data)[0]
        counts,colliders,lamps,doors=json.loads(data[4:pos])
        arrays=np.frombuffer(data,offset=pos,dtype='<f4').reshape(-1,20)
        assert np.isfinite(arrays).all() and sum(counts)==len(arrays)>0
        assert all(len(c)==5 or c[1]<counts[c[0]] for c in colliders)
        assert all(d[4]>.01 and d[5]>.01 for d in doors)
        assert row[11]==len(h['里面'])
        if slug=='star':
            steps=sum(s['每段'][min(i,len(s['每段'])-1)]['级数']
                      for s in h.get('楼梯',[]) if s['每段'] for i in range(s['通到']-1))
            steps+=sum(s['级数'] for f in h['里面'] for s in f.get('楼梯',[])
                       if '范围' in s and s.get('往上') and s.get('级数',0)>3)
            assert steps==row[14],(slug,key,row[14],steps)
            continue
        steps=sum(s['级数'] for s in h.get('楼梯',{}).get('每层',[]))
        if slug in VILLAGES:
            steps+=sum(int(q['级数']) for q in h['外观'].get('加的东西',[]) if q.get('名')=='门里台阶')
        if slug in ('cloud','snow','sylvan','onsen','kasa'):
            steps=sum(f['上楼']['级数'] for f in h['里面'] if f.get('上楼'))
        if h.get('_large_plan'):
            steps=sum(s['级数'] for f in h['里面'] for s in f.get('楼梯',[]) if s['往上'])
        if (h.get('楼梯') or {}).get('种')=='直楼梯':
            # The upper floor itself is the last tread.
            steps=h['楼梯']['级数']-1
        assert steps==row[14],(slug,key,row[14],steps)
    return metadata,plans


def cameras(h,plan):
    rooms=h['里面'][0]['房间']
    floor=[r for r in rooms if r['类'] not in ('store','pass','land') and '斜顶' not in r.get('顶','')]
    room=max(floor or rooms,key=lambda r:(r['类']=='shop',-int(len(r.get('家具',[]))>12 and r['类']=='room'),area(r)))
    a,b,c,d=room['范围']
    y=plan[2]+room.get('抬高',0)
    def world(u,v,z):
        return [round(plan[1]+plan[4]*u+plan[5]*v,3),round(y+z,3),
                round(plan[3]+plan[5]*u-plan[4]*v,3)]
    def view(k,t):
        return world(a+(c-a)*k,b+(d-b)*t,1.59)
    def face(k,t):
        return world(a+(c-a)*k,b+(d-b)*t,1.1)
    return [[view(.17,.17),face(.68,.89),77],[view(.83,.83),face(.32,.12),76]]


def area(room):
    a,b,c,d=room['范围']
    return (c-a)*(d-b)


def views(slug,folder,meta,plans):
    homes=[key for key,h in plans.items() if not h.get('名字') and '住家' in h['用途']]
    samples=[next(iter(plans))]
    if homes:
        samples.append(homes[len(homes)//2])
    if slug in ('cedar','snowgate','barley','sail','plum','persimmon','aurora','resin'):
        stairs=next((k for k,h in plans.items() if h.get('楼梯')),None)
        if stairs and stairs not in samples:
            samples.append(stairs)
    shots={}
    for k in samples:
        for i,view in enumerate(cameras(plans[k],meta[k])):
            shots[k+'Inside'+str(i)]=view
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'shots.json').write_bytes(json.dumps(shots).encode())


if __name__=='__main__':
    totals=np.zeros(5,dtype=int)
    for place in [*PLACES,'star']:
        meta,plans=verify(sys.argv[1],place)
        if place in VILLAGES or place=='antler':
            views(place,Path(sys.argv[2])/place,meta,plans)
        subtotal=[len(meta)]+[sum(row[i] for row in meta.values()) for i in range(11,15)]
        totals+=subtotal
        print(place,*subtotal,flush=True)
    print('plans, levels, rooms, openings, steps',*totals)
