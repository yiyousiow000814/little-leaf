"""Pin H3 life sentences, verify selected component placement against the streamed game."""
import csv
import hashlib
import json
import math
import zlib
from collections import Counter
from pathlib import Path

import audit_life as audit

audit.GAME = 'f9dbd5b050ac8b7005112b80d0a523d440e134c5'
DEST = audit.ROOT / audit.BASE / 'lifenext'
BRIDGE = ('店面', '站着吃的高桌 餐车吧台', '实拍冲突', '吧台带高凳，核对是否要求完全站食')
CASES = {
    ('麦丘村','11063','1'): ('店面','方桌和三脚凳 树桩圆桌','物件已核','方圆两桌已在，赠送来历未核'),
    ('城外','1936','2'): ('穿过去就是站台的大厅','水缸','物件已核','大厅水缸已在，取水交互未核'),
    ('城外','20057','1'): ('打铁和装车的大间','矮工作台 矮工具墙 箱凳','部分','台面设计高0.68，工具墙高1.45，坐姿与人体尺度待核'),
    ('长桥镇','11020','2'): BRIDGE,
    ('长桥镇','11034','2'): BRIDGE,
    ('海边小镇','3205','3'): ('店面','藤椅','部分','两把已在，做旧、来历和使用者待核'),
    ('沙漠绿洲','13510','1'): ('睡觉的房间','小绳床','部分','三张已在，轮班和自带枕头待核'),
    ('小叶镇','13347','1'): ('泵房','水泵','部分','三台已在，名字待核，勿贴字'),
}


def write(name, fields, rows):
    with (DEST / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def check(db):
    with Path(__file__).with_name('life_match_roles.csv').open(encoding='utf-8-sig') as f:
        roles = dict(list(csv.reader(f))[1:])
    slugs = {a:s for a,s,*_ in db.rows('wheat/traces.csv')}
    slugs['城外'] = 'outland'
    catalog = json.loads(db.raw(db.game['furnish/catalog.json']))
    banks, ledger, models = {}, [], []
    rows = [(r[0],r[1],r[2],r[3],r[8]) for r in db.rows('audit/life-town.csv')]
    for r in db.rows('audit/life-outland.csv'):
        if r[-1] == '保留待办':
            kind = '三间小车坊' if r[0] in ('20057','20058','13330') else '散屋'
            rows.append(('城外',*r[:3],f'城外/房子/{kind}/大房子.json'))
    assert len(rows) == len(set(r[:3] for r in rows)) == 4232
    assert set(roles) <= {r[3] for r in rows}
    notes = audit.designs(db)
    cache = {}
    rooms = {s:audit.index(db,s) for s in set(slugs.values())}
    for area, uid, seq, note, path in rows:
        key = area, uid, seq
        slug = slugs[area]
        loc = rooms[slug][uid]
        if area != '城外':
            assert any(p==path and seqs[int(seq)-1:int(seq)]==[note]
                       for p,seqs,_ in notes[area,uid.partition('_')[0]])
        if key in CASES or area=='城外' or (area=='杉下村' and uid in ('12906','12908','12930','12941')):
            if path not in cache:
                cache[path] = db.spec(path)
            data = cache[path]
            h, = (x for x in (data.values() if isinstance(data,dict) else data) if str(x['编号'])==uid)
            assert h['痕迹'][int(seq)-1] == note
        status, reason = '待查', ''
        if area=='杉下村' and uid in ('12906','12908','12930','12941'):
            sizes = {}
            for r in h['里面'][0]['房间']:
                a,b,c,d = r['范围']
                sizes[r['名']] = (c-a)*(d-b)
            assert sizes['客厅'] > sizes['洗澡间']
            status, reason = '设计冲突', '客厅%.2f㎡，洗澡间%.2f㎡' % (sizes['客厅'],sizes['洗澡间'])
        if key in CASES:
            room, targets, status, reason = CASES[key]
            floor = h['里面'][0]
            space, = (r for r in floor['房间'] if r['名']==room)
            found = []
            live = audit.furniture(db,slug)(uid)
            for obj in space.get('家具',floor.get('家具',[])):
                model = obj['型号']
                target = obj.get('东西',model.split('_')[0])
                if obj.get('房间',room)!=room or target not in targets.split():
                    continue
                a,b,c,d = obj['范围']
                x,y = (a+c)/2, (b+d)/2
                rad = {'左':math.pi/2,'右':-math.pi/2,'后':0,'前':math.pi}[obj['背靠']]
                pos = [x,.004 if area=='城外' else 0,-y,rad]
                hit, = (i for i in live if i[0]==model and math.dist(i[1:5],pos)<.0001)
                live.remove(hit)
                start,size,n,height,sha,drop,_,*extra = catalog[model]
                bank = 'furnish/meshes'+(str(extra[0]) if extra else '')+'.bin'
                if bank not in banks:
                    banks[bank] = db.raw(db.game[bank])
                raw = zlib.decompress(banks[bank][start:start+size])
                assert len(raw)==n and n>0
                assert hashlib.sha256(db.raw(db.maps['共用/家具/'+model+'.glb'])).hexdigest()==sha
                found.append(target)
                models.append([*key,room,model,round(x,4),round(y,4),hit[2],hit[4],obj['高'],height,
                               bank,start,size,sha,hashlib.sha256(raw).hexdigest()])
            assert set(found)==set(targets.split()), (uid,found)
        ledger.append([*key,note,status,reason,roles.get(note,''),path,loc[1],loc[3]])
    assert set(CASES) <= {r[:3] for r in rows}
    write('ledger.csv','地区 编号 句序 原句 实物复核 依据或待查 另需核实 设计来源 门面东 门面南',ledger)
    write('models.csv','地区 编号 句序 一楼房间 实物模型 往右 往里 落点高 旋转弧度 设计高 模型高 数据库 偏移 长度 原件SHA256 游戏网格SHA256',models)
    print(Counter(r[4] for r in ledger),Counter(r[6] for r in ledger),Counter(r[1] for r in models))


if __name__ == '__main__':
    db = audit.Reader()
    try:
        check(db)
    finally:
        db.close()
