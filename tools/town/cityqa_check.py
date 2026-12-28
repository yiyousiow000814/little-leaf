"""Independent source-to-runtime survey for cityqa.py. Outputs public map coordinates only."""
import csv
import json
import struct
import sys
import zlib

import numpy as np
import shapely as sh
from cityqa import PLACES, DESIGN, DOCS, TOWN, plans, read


def bed_data(slug):
    settings = read(TOWN / slug / 'earth.json')
    ox,oy = settings['origin']
    w,h = settings['size']
    with (TOWN / slug / 'ground.bin').open('rb') as f:
        _,n = struct.unpack('<II',f.read(8))
        f.seek(n,1)
        size,n = struct.unpack('<II',f.read(8))
        bed = np.frombuffer(zlib.decompress(f.read(n)),dtype='<f4').reshape(h+1,w+1)
        assert bed.nbytes == size
    return bed,ox,oy


def sample_ground(plan,bed,ox,oy):
    p = plan['位置']
    x,y = p['门面正中']
    a,b = p['往右']
    c,d = p['往屋里']
    uw = plan['宽']/2
    u,v = np.meshgrid(np.linspace(-uw+.5,uw-.5,11),np.linspace(.5,plan['深']-.5,11))
    i,j = x+a*u+c*v-ox,y+b*u+d*v-oy
    xi,yj = i.astype(int),j.astype(int)
    if xi.min()<0 or yj.min()<0 or xi.max()>=bed.shape[1]-1 or yj.max()>=bed.shape[0]-1:
        return None
    h1,h2,h3,h4 = bed[yj,xi],bed[yj,xi+1],bed[yj+1,xi],bed[yj+1,xi+1]
    he = h1+(h2-h1)*(i-xi)+(h3-h1)*(j-yj)+(h4+h1-h2-h3)*np.maximum(0,i-xi+j-yj-1)
    if '里面的边' in plan['里面'][0]:
        inside = sh.Polygon(plan['里面'][0]['里面的边'])
        he = he[sh.contains_xy(inside,u,v)]
    return he-p['一楼地板海拔']


def entries(slug):
    raw = (TOWN/'interior_data'/(slug+'.bin')).read_bytes()
    n = struct.unpack_from('<I', raw)[0]
    data = json.loads(raw[4:4+n])
    result = {}
    offset = 4+n
    for r in data:
        assert r[0] not in result
        start = offset+r[8]
        chunk = zlib.decompress(raw[start:start+r[9]])
        assert len(chunk)==r[10]
        header = struct.unpack_from('<I', chunk)[0]
        counts,colliders,lamps,doors = json.loads(chunk[4:4+header])
        assert len(chunk)==4+header+sum(counts)*80 and sum(counts)
        result[r[0]] = r
    return result


def scan(slug):
    region = PLACES[slug]
    directory = TOWN/slug
    source = DESIGN/region/'地图'
    levels = {i:(z,f) for i,z,f,*_ in read(source/'房子高度.json')['房子']}
    records = plans(slug)
    packed = entries(slug)
    buildings = read(directory/'houses.json')['anchors']
    objects = read(TOWN/'furnish'/(slug+'.json'))
    raw = (TOWN/'furnish'/(slug+'.bin')).read_bytes()
    known = read(TOWN/'furnish'/'catalog.json')
    ground = bed_data(slug)
    thresholds = {str(r['id']):r for r in read(directory/'thresholds.json')}
    rows = []
    changes = []
    positions = set()
    for b in records:
        key = b['qa']
        k = {'410中':'410','410左':'410_1','410右':'410_2'}.get(key,key)
        public_id = str(b['编号'])
        issue = []
        hold = slug=='oldcity' and b.get('名字')
        loc = b['位置']
        x,y = loc['门面正中']
        floor = loc['一楼地板海拔']
        # Station 13308 uses an elevated passenger hall over the railway.
        inside = 70.93 if slug=="leaf" and k=="13308" else floor
        anchor = buildings.get(public_id)
        if anchor is None or abs(anchor[1]-floor)>.05:
            issue.append('外观锚点或海拔')
        shots = sample_ground(b,*ground)
        peak = round(float(shots.max()),3) if shots is not None and shots.size else None
        if peak is None:
            issue.append('地面采样越界')
        elif peak>.05:
            issue.append('主楼地表超过室内标高5厘米')
        furniture = 0
        room_count = 0
        if hold:
            assert k not in packed and k not in objects
        else:
            if k not in packed:
                issue.append('室内索引缺项')
            else:
                positions.add(k)
                rooms = packed[k]
                room_count = rooms[12]
                levels_in = b['里面']+[a['里面'] for a in b.get('旁屋',[]) if isinstance(a.get('里面'),dict)]
                if (rooms[11] != b['层数'] or rooms[12]!=sum(len(s['房间']) for s in levels_in)
                    or not np.allclose(rooms[1:8],[x,inside,y,*loc['往右'],b['深'],b['宽']],atol=.001,rtol=0)):
                    issue.append('室内平面与设计有差异')
            if k in objects:
                start,n,size = objects[k][:3]
                data = zlib.decompress(raw[start:start+n])
                assert len(data)==size
                items = json.loads(data)[0]
                furniture = len(items)
                assert all(item[0] in known for item in items)
            elif any(r['家具'] for level in b['里面'] for r in level['房间']):
                issue.append('家具索引缺项')
        heightmap = levels.get(b['编号'])
        if heightmap and heightmap[1]!=b['层数']:
            issue.append('层数表更新待同步')
        prior = thresholds.get(public_id, {})
        if prior.get('surface') in ('人行道石板','浅色柏油','柏油','石板') and abs(prior.get('corrected',floor)-floor)>1:
            issue.append('旧入口拟合与新地板高差超过1米')
        row = [region, key, x,y,floor,inside,b['层数'], '按说明暂缓' if hold else room_count, furniture,peak,
               prior.get('corrected',''), '、'.join(issue)]
        rows.append(row)
        if issue:changes.append(row)
    print(region,len(records),len(packed),len(positions),sum(r[8] for r in rows),
          len(changes),set(packed)-positions if len(packed)-len(positions)<10 else 'extra')
    return rows,changes


def output(slugs):
    DOCS.mkdir(parents=True,exist_ok=True)
    all_rows, all_notes = [], []
    for s in slugs:
        rows,notes=scan(s)
        all_rows.extend(rows)
        all_notes.extend(notes)
    for name,rows in [('plans',all_rows),('review',all_notes)]:
        with (DOCS/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            out=csv.writer(f,lineterminator='\n')
            out.writerow(['地区','编号','门面中点x','门面中点y','地图标高','室内标高','设计层数','室内房间数','家具实例数',
                          '主楼地面抽样最高点相对地板m','旧入口拟合标高','复核'])
            out.writerows(rows)


if __name__=='__main__':
    output(sys.argv[1:] or PLACES)
