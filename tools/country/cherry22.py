"""#740 4e1b9fef Cherry service buildings. Run against the round 21 archives."""
import argparse
import ctypes
import json
import zlib
from pathlib import Path

import numpy as np
import shapely as sh

import entry_corridor as ec
import maple_public21 as m
from facades5 import WALLS

GAME = m.GAME
BANK = m.GATES.with_name('cherry.bin')
ROOMS = m.ROOMS.with_name('cherry.bin')
REV = '4e1b9fef'
DELTA = np.array([0., -.014, 1.1], '<f4')


def parts(region, layer, selected=None):
    folder = GAME/'town'/region
    for i, rows in enumerate(json.loads((folder/(layer+'.json')).read_bytes())['streams']):
        path = folder/f'{layer}{i:02d}.bin'
        with path.open('rb') as stream:
            for mat, owner in rows:
                addr = path.relative_to(GAME).as_posix(), stream.tell()
                if selected and str(owner) not in selected:
                    for _ in range(4):
                        m.entry.places.read(stream,False)
                    continue
                data = np.concatenate([m.entry.places.read(stream).reshape(-1,3,d) for d in (3,3,4)],axis=2)
                assert m.entry.places.read(stream,False)==0
                yield mat,str(owner),addr,data


def bake_site(source):
    h = m.large_plan.normalize(source,'cherry')
    base = sh.union_all([m.large_plan.footprint(r) for r in source['体量']])
    k = str(h['编号'])
    p = h['位置']
    x,z = p['门面正中']
    c,s = p['往右']
    level = p['一楼地板海拔']
    assert len(h['里面']) == 1
    h['里面的东西'] = []
    for floor in h['里面']:
        floor['墙色'] = WALLS.get(floor['墙色'],floor['墙色'])
        floor.pop('护墙板',None)
        for room in floor['房间']:
            room.pop('地面',None)
            room.pop('吊灯',None)
            room['天花'] = None
            room['家具'] = []
        for col in floor.get('柱',[]):
            col['料'] = {'wood':'v:#a97c4e','stone':'#'+WALLS['sto'],'iron':'m:#60666a'}[col['料']]
    payload,counts = m.interior_bake.Home(h,'cherry').export()
    rec = [k,x,level,z,c,s,h['深'],h['宽'],0,0,len(payload),*counts,*base.bounds]
    [(u,v,angle,door,style)] = m.entry.doors(h)
    assert angle==0 and door['大门']
    gate = [k,x+u*c+v*s,level,z+u*s-v*c,c,s,door['宽'],door['高'],style]
    return rec,gate,zlib.compress(payload,4)


def build(work,clip):
    m.walk.REV = REV
    db = m.walk.Source()
    try:
        plans = {str(h['编号']):h for h in db.read('樱花小镇/房子设计/大房子/大房子.json')}
    finally:
        db.close()
    records,body = m.read(ROOMS.read_bytes())
    catalog,patches = ec.decode(BANK,True)
    doors = {}
    first = len(records)
    for key in ('13566','2275'):
        assert key not in {r[0] for r in records+catalog}
        rec,gate,blob = bake_site(plans[key])
        nearby = [(r[0],m.frame(rec).intersection(m.frame(r)).area) for r in records if m.frame(rec).intersects(m.frame(r))]
        print(key,gate,rec,nearby)
        rec[8:10] = len(body),len(blob)
        records.append(rec)
        body += blob
        if key == '2275':
            # The projecting timber counter extends 86 cm behind the wall.
            # Centre the 1.33 m cut on the full depth before moving the stall.
            gate[1:4] = (np.array(gate[1:4])-DELTA-[0.,0.,.08]).tolist()
        doors[key] = [gate]
    path = work/BANK.name
    m.entry.bake_region('cherry',doors,ctypes.CDLL(str(clip.resolve())),work)
    new,updates = ec.decode(path,True)
    for r in new:
        if r[0]=='2275':
            r[1:4] = np.round(np.array(r[1:4])+DELTA+[0.,0.,.08],4).tolist()
    for mat,k,addr,data in parts('cherry','houses',{'2275','13566'}):
        if k=='2275':
            fixed = ec.corrected(data,updates.get(addr,([],[])))
            fixed[:,:,:3] += DELTA
            updates[addr] = ([0,len(data)],[(-1,fixed)])
        xyz = data[:,:,:3]
        print(mat,k,xyz.min((0,1)),xyz.max((0,1)))
    for addr,(spans,pieces) in updates.items():
        assert addr not in patches
        patches[addr] = (spans,[(tag+len(catalog) if tag>=0 else tag,tri) for tag,tri in pieces])
    catalog.extend(new)
    path.write_bytes(ec.encode(catalog,patches))
    panels = {tag for _,pieces in patches.values() for tag,tri in pieces if tag>=0}
    row = ['cherry',len(catalog),len(panels),path.stat().st_size]
    (work/'ledger.json').write_text(json.dumps([row]),encoding='utf8')
    print(m.entry.verify(work))
    (work/'rooms.bin').write_bytes(m.pack(records,body))
    (work/'first.txt').write_text(str(first))


def replace(f,blob):
    tmp = f.with_suffix('.cherry22tmp')
    tmp.write_bytes(blob)
    tmp.replace(f)


def merge(work):
    records,_ = m.read((work/'rooms.bin').read_bytes())
    first = int((work/'first.txt').read_text())
    patches = {ROOMS:(work/'rooms.bin').read_bytes(),BANK:(work/BANK.name).read_bytes()}
    old_area = m.AREA.read_bytes()
    old_ledger = m.LEDGER.read_bytes()
    ledger = json.loads(old_ledger)
    [row] = [r for r in ledger if r[0]=='cherry']
    if m.read(old_area)[0][1]['cherry'][9] == first:
        patches[m.AREA] = m.stream(old_area,records,first,'cherry')
    else:
        assert m.read(old_area)[0][1]['cherry'][9] == len(records)
    row[:] = json.loads((work/'ledger.json').read_bytes())[0]
    patches[m.LEDGER] = (json.dumps(ledger,indent=1)+'\n').encode()
    assert old_area == m.AREA.read_bytes() and old_ledger == m.LEDGER.read_bytes()
    for path,blob in patches.items():
        if path.read_bytes()!=blob:
            replace(path,blob)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('work',type=Path)
    parser.add_argument('--clip',type=Path)
    parser.add_argument('--merge',action='store_true')
    args = parser.parse_args()
    args.work.mkdir(exist_ok=True,parents=True)
    if args.merge:
        merge(args.work)
    else:
        build(args.work,args.clip)
