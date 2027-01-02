"""Bake the surveyed multi-volume 公用建筑 in #740 without rectangularizing them."""
from math import ceil, cos, degrees, pi, sin

import shapely as sh

WOOD, STONE, TILE, _, _, PLASTER, _, _, GLOW, _, COPPER, _, VERTICAL = range(13)
PAVING = {
    'slab': ('cfc5af', STONE), 'plank': ('b58d5e', WOOD),
    'wood': ('a97c4e', WOOD), 'tile': ('c98868', TILE),
    'check': ('eadfc3', TILE, '92a28e'), 'conc': ('b6b6ab', PLASTER),
    'pale': ('e0c498', WOOD), 'white': ('eeeae3', TILE), 'dark': ('704930', WOOD),
}


def instances(h, slug):
    """Repeated sites include the original ID. Never build both orientations."""
    yield h
    for site in h.get('同样的还有', []):
        key = site['编号']
        if key != h['编号']:
            yield dict(h, 编号=key, 地图编号=[key], 位置=site, 同样的还有=[])


def normalize(h, slug):
    if '体量' not in h or '_large_plan' in h:
        return h
    floors, levels, windows, gates = [], [], [], []
    for i, source in enumerate(h['里面'], 1):
        z = source['地板高']
        levels.append(dict(层=i, 底=z))
        windows.extend(dict(w, 层=i) for w in source['窗'])
        gates.extend(dict(d, 层=i) for d in source['门'] if d.get('大门'))
        rooms = [dict(r, 家具=[]) for r in source['房间']]
        for item in source['家具']:
            room = next(r for r in rooms if r['名'] == item['房间'])
            room['家具'].append(dict(item, 东西=item['型号'].split('_')[0]))
        floors.append(dict(source, 层=i, 底=z, 净高=source['层高'], 房间=rooms,
                           内门=[d for d in source['门'] if not d.get('大门')]))
    a, b, c, d = h['体量'][0]['范围']
    return dict(h, _large_plan=slug, 大房子=True, 宽=c-a, 深=d-b, 里面=floors,
                外观=dict(层=levels, 窗=windows, 门=gates), 旁边的块=[])


def footprint(q):
    if '圆，几条边' not in q:
        return sh.box(*q['范围'])
    a, b, c, d = q['范围']
    n = q['圆，几条边']
    return sh.Polygon([((a+c)/2 + (c-a)/2*cos(j*2*pi/n),
                        (b+d)/2 + (c-a)/2*sin(j*2*pi/n)) for j in range(n)])


def polygon(parts):
    return sh.union_all([sh.Polygon(p[0], p[1:]).buffer(0) for p in parts])


def timber(raw):
    return raw.split('#')[-1], {'v': VERTICAL, 'w': WOOD, 'm': COPPER}.get(raw[0], PLASTER)


def stair(home, q):
    a, b, c, d = q['范围']
    x, y, angle = {'S': (a,b,0), 'N': (c,d,pi), 'W': (a,d,-pi/2), 'E': (c,b,pi/2)}[q['口子']]
    w, length = (c-a,d-b) if q['口子'] in 'NS' else (d-b,c-a)

    def point(u, v):
        return x+u*cos(angle)-v*sin(angle), y+u*sin(angle)+v*cos(angle)

    if q['式'] == '螺旋':
        if q['往上']:
            center = point(w/2, length/2)
            start = degrees(angle-pi/2+.35)
            home.rod((*center,0), (*center,q['升高']), .16, 'cfc3a8', STONE)
            home.circular({'起':start, '止':start+degrees(q.get('一共转',5.6)),
                           '心':center, '内':.12, '外':min(w,length)/2, '级数':q['级数']},
                          q['升高'], False)
        if q['从下面上来']:
            home.guard([point(0,0), point(0,length), point(w,length), point(w,0)])
        return

    if not q['往上']:
        home.guard([point(0,0), point(w/2,0)])
        return
    n = q['级数']
    left, right = ceil(n/2), n//2
    rise = q['升高']/n
    width = q['每段宽']
    landing = max(1.05, min(width,length-left*.26))
    step = min(q['每级深'], (length-landing)/(left-1))
    far = length-landing
    for count, u, start, direction, first, rail in (
            (left-1,width/2,far-step*(left-1),1,1,width+.036),
            (right,w-width/2,far,-1,left+1,w-width-.036)):
        previous = None
        for j in range(count):
            v, z = start+direction*(j+.5)*step, (first+j)*rise
            depth = step if direction>0 or j<count-1 else max(step,far-j*step)
            if depth > step:
                v = depth/2
            height = min(.3,z)
            home.box(*point(u,v),z-height/2,width,depth+.002,height,'b08355',
                     ang=angle,solid=True)
            post = point(rail,v)
            top = (*post,z+1.05)
            home.rod((*post,z),top,.014)
            if previous:
                home.rod(previous,top,.03)
            previous = top
    home.box(*point(w/2,length-landing/2),left*rise-.11,w,landing,.22,
             'b08355',ang=angle,solid=True)
    home.totals['steps'] += n

def fittings(home, floor):
    for col in floor.get('柱',[]):
        w = 2*col['半径']
        home.box(col['u'], col['v'], col['高']/2,w,w,col['高'],*timber(col['料']),
                 kind=0 if col.get('方') else 1, solid=True)
    for prop in home.h['里面的东西']:
        if prop['层'] != floor['层']:
            continue
        kind = prop['东西']
        if kind == '栏杆':
            home.guard([prop['起点'],prop['终点']])
        elif kind == '杆':
            home.rod(prop['起点'],prop['终点'],prop['半径'],*timber(prop['料']))
        elif kind == '灯泡':
            w = prop['半径']*2
            home.box(prop['u'],prop['v'],prop['底'],w,w,w,prop['颜色'],GLOW,kind=3)
            home.lights.append([prop['u'],home.z+prop['底'],-prop['v']])
        elif kind == '方块':
            home.board(prop['范围'],prop['底'],prop['高'],*timber(prop['料']))
        elif kind == '圆柱':
            w = prop['半径']*2
            home.box(prop['u'],prop['v'],prop['底']+prop['高']/2,w,w,prop['高'],
                     *timber(prop['料']),kind=1)


def emit(home, floor, index):
    """Use the pre-cut wall rings, including holes. Axis-aligned door cuts
    alone would fill pointed and round windows and remove curved rooms."""
    home.z = floor['地板高']
    blocks = {b['体量'] for band in floor['墙'] for b in band['块']}
    blocks.update(floor.get('没有墙的体量',[]))
    base = sh.union_all([footprint(home.h['体量'][j-1]) for j in sorted(blocks)])
    stairs = floor.get('楼梯',[])
    holes = [sh.box(*rect) for rect in floor.get('地板开口',[])]
    holes.extend(sh.box(*s['范围']) for s in stairs if s['从下面上来'])
    deck = base - sh.union_all(holes)
    home.slab(deck,0,.14,*PAVING[floor['地面']])
    # Keep inner faces exactly on the walls, inset outer faces just far
    # enough that they do not flicker through the exterior skin.
    shell = base.buffer(-.016,join_style='mitre')
    for band in floor['墙']:
        for part in band['块']:
            area = polygon(part['形']) & shell
            home.slab(area,band['顶'],band['顶']-band['底'],*timber(floor['墙色']))
    for door in floor['内门']:
        if door['式'].startswith('没有门扇'):
            continue
        along = door['向']=='u'
        m, p, w, high = door['中'], door['在'], door['宽'], door['高']
        trim = door['墙厚']+.04
        for u in (m-w/2-.024,m+w/2+.024,m):
            bar = u==m
            home.box(u if along else p,p if along else u,high if bar else high/2,
                     w+.1 if bar else .05,trim,.062 if bar else high,'906646',
                     ang=0 if along else pi/2)
        home.doors.append([m if along else p,home.z,-(p if along else m),
                           int(not along),w,high,0])
    for s in stairs:
        stair(home,s)

    # Openings looking through multiple stories belong in the lid too.
    above = home.h['里面'][index+1:index+2]
    cut = [sh.box(*s['范围']) for s in stairs if s['往上']]
    if above:
        cut += [sh.box(*r) for r in above[0].get('地板开口',[])]
    lid = base - sh.union_all(cut)
    for room in floor['房间']:
        if room['类'] in ('挑空','露天院子'):
            continue
        a,b,c,d = room['范围']
        region = polygon(room['形状']) if '形状' in room else sh.box(a,b,c,d)
        if '地面' in room:
            home.slab(region & deck,.005,.014,*PAVING[room['地面']],solid=False)
        height = room['净高']
        ceiling = room.get('天花',floor['天花'])
        if ceiling in ('木梁和木板','平天花'):
            color = room.get('天花料','w:#b48153' if ceiling=='木梁和木板' else '#f4ede1')
            home.slab(lid & region.buffer(.032,join_style='mitre'),height,.038,
                      *timber(color),solid=False)
        if floor.get('护墙板') and room['类'] not in ('楼梯','厕所','仓库','储藏') and '形状' not in room:
            home.panels(dict(room,护墙板={'高':1.05,'颜色':floor['护墙板']}),floor['内门'],index)
        lamps = room.get('吊灯')
        if not lamps:
            continue
        nx,ny = lamps
        for j in range(ny):
            y = b+(j+.5)*(d-b)/ny
            if ceiling in ('露出木屋架','露出铁屋架','木梁和木板','顺着屋顶拱上去'):
                home.slab(sh.box(a,y-.055,c,y+.055)&region&lid,height-.042,
                          .102,'554a45' if ceiling=='露出铁屋架' else '74523f',solid=False)
            for i in range(nx):
                x = a+(i+.5)*(c-a)/nx
                if sh.contains_xy(region,x,y) and sh.contains_xy(lid,x,y):
                    home.lamp(x,y,height-.05)
    fittings(home,floor)
