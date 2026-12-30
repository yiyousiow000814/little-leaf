"""#740 37e10e89 / 樱花小镇 / 大房子 37, 落花寺.

Rebuild only the mismatched lower shell, leaving the surveyed footprint,
copper barrel roof and the original external approach in place.
"""
import argparse
import json
import struct
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

import cherry22
import entry_corridor
import facades5
import furnish
import mesh
import maple_public21 as m

REV = '37e10e89'
KEY = '37'
AREA, LEDGER = m.AREA, m.LEDGER
BANK, ROOMS = cherry22.BANK, cherry22.ROOMS


def design():
    m.walk.REV = REV
    db = m.walk.Source()
    try:
        h, = [row for row in db.read('樱花小镇/房子设计/大房子/大房子.json')
              if str(row['编号']) == KEY]
    finally:
        db.close()
    assert h['位置']['往右'] == [1,0] and h['位置']['门面正中'] == [21448,12320]
    assert h['位置']['一楼地板海拔'] == 59
    assert h['体量'][0]['范围'] == [-15.4,1.6,15.4,18.4]
    assert h['体量'][0]['顶'] == 6.2 and h['体量'][0]['屋顶']['升高'] == 7
    return h


def opening(f, item, colors):
    width, height = item['宽'], item['高']
    color = colors['大门']
    frame = colors['石线和框'].split('#')[-1]
    slide = item['式'] == '推拉门'
    wood = f.sub(key='Timber')
    for sign in (-1,1):
        wood.b(sign*(width/2+.048), .03, height/2, .096,.24,height, frame)
    wood.b(0.,.03,height+.064,width+.24,.24,.128,frame)
    if slide:
        # The tracks run in front of the cladding, clear of the fixed uprights.
        wood.b(0.,-.13,height+.065,width*2,.16,.095,color)
    for sign in ((-1,1) if slide else (1,)):
        w = width*.5 if slide else width
        side = sign*width*.25 if slide else 0.
        leaf = f.sub(side,-.155 if slide else .09,key='Screen' if slide else 'Side')
        # Each sliding half must have exactly the same triangle count.
        for edge in (-1,1):
            leaf.b(edge*(w*.5-.055),0.,height/2,.093,.077,height-.026,color)
        for level in (.11,height-.095):
            leaf.b(0.,0.,level,w-.195,.076,.15,color)
        low,high = .185,height-.17
        if slide:
            leaf.b(0.,0.,(low+high)*.5,w-.195,.027,high-low,'fff3d9')
            for j in range(1,5):
                leaf.b((w-.195)*(j/5-.5),0.,(low+high)*.5,.032,.054,high-low,color)
            for j in range(1,8):
                leaf.b(0.,0.,low+(high-low)*j/8,w-.195,.051,.036,color)
        else:
            for j in range(6):
                leaf.b((w-.195)*((j+.5)/6-.5),0.,(low+high)*.5,
                       (w-.195)/6-.001,.045,high-low,mesh.shade(color,1-.027*(j%2)))
        leaf.b(-sign*w*.435 if slide else w*.435,-.046,1.05,.036,.023,.174,mesh.shade(color,.45))


def window(f,item,colors):
    w,h = item['宽'],item['高']
    paper = item['式'] == '木格纸窗'
    color = colors['窗框']
    for side in (-1,1):
        f.b(side*(w*.5+.03),.035,h*.5,.088,.192,h+.18,color)
    f.b(0.,.035,h+.045,w+.18,.21,.09,color)
    f.b(0.,-.005,-.05,w+.22,.3,.1,color)
    pane = f.sub(key='Paint' if paper else 'Windows')
    pane.b(0.,.122,h*.5,w,.018,h,'fff5da' if paper else 'bedbdc')
    nx,ny = (6,8) if paper else (2,2)
    bar = .032 if paper else .052
    for j in range(1,nx):
        f.b(w*(j/nx-.5),.105,h*.5,bar,.095,h,color)
    for j in range(1,ny):
        f.b(0.,.105,h*j/ny,w,.089,bar,color)


def assemble(h):
    mesh.groups.clear()
    origin = facades5.Local(21448.,12320.,59.,key='Timber')
    volume, = h['体量']
    floor, = h['里面']
    x0,v0,x1,v1 = volume['范围']
    doors = [d for d in floor['门'] if d.get('大门')]
    assert [d['面'] for d in doors] == ['S','E']
    assert len(floor['窗']) == 19
    for face in 'SNEW':
        f,lo,hi,sign = facades5.face(origin,x0,x1,v0,v1,face)
        holes = []
        for item in floor['窗']+doors:
            if item['面'] != face:
                continue
            x,z,w = sign*item['中'],item.get('底',0),item['宽']
            holes.append((x-w/2,x+w/2,z,z+item['高']))
            (opening if item.get('大门') else window)(f.sub(x,0.,z),item,h['颜色'])
        # Keep the return just inside the plan's 45 cm masonry wall.
        facades5.wall(f.sub(key='Walls'),lo,hi,0,volume['顶'],.419,volume['墙料'][0],holes)
        prev = lo
        for a,b in sorted((a,b) for a,b,z,_ in holes if z==0)+[(hi,hi)]:
            f.sub(key='Stone').b((prev+a)/2,-.019,.15,a-prev,.088,.30,'c2b7ad')
            prev = b
    for item in h['外面的东西']:
        kind = item['东西']
        z = item.get('底',0)
        if kind == '方块':
            a,b,c,d = item['范围']
            height = item['高']
            # Cladding strips are set slightly behind raised framing.
            width = .006 if item['料'].startswith('w:') and height>5 else 0.
            origin.b((a+c)/2,(b+d)/2,z+height/2,c-a+width,d-b+width,height,item['料'].split('#')[-1])
        elif kind == '圆柱':
            u,v = item['u'],item['v']
            origin.rod((u,v,z),(u,v,z+item['高']),item['半径'],item['料'].split('#')[-1],n=20)
        elif kind == '圆纸灯':
            lantern = origin.sub(item['u'],item['v'],z)
            lantern.sub(key='PorchLight').ball(0.,0.,.32,.27,'fff2c9',rz=1.2,n=16)
            for level in (.024,.62):
                lantern.rod((0,0,level-.025),(0,0,level+.025),.109,'885c41',n=12)
            lantern.rod((0,0,.636),(0,0,2.69),.011,'7d4c33')
            lantern.b(0,-.02,2.69,.13,1.60,.14,h['颜色']['梁'].split('#')[-1])
    # Veranda cladding and its overhead lintels, under the original barrel.
    low = h['颜色']['檐口木板'].split('#')[-1]
    high = h['颜色']['梁'].split('#')[-1]
    for row in (.4,19.6):
        origin.b(0,row,6.10,33.6,.30,.20,high)
        origin.b(0,row,6.192,33.7,.35,.047,low)
    for row in (.80,19.20):
        origin.b(0.,row,-.07,34.,1.6,.12,low)
    for side in (-1,1):
        origin.b(16.6*side,10.,6.10,.3,18.9,.2,high)
        origin.b(16.2*side,10.,-.07,1.6,16.8,.12,low)
    # Tie the eave ring to the timber uprights and cover the soffit.
    for row in (1.44,18.56):
        origin.b(0,row,6.082,31.0,.43,.232,high)
    for side in (-1,1):
        origin.b(15.49*side,10.,6.084,.38,16.7,.232,high)
        origin.b(16.02*side,10.,6.16,1.82,19.52,.074,low)
    for row in (.515,19.485):
        origin.b(0,row,6.158,33.84,2.28,.071,low)
    # The drawing shows a timber lining beneath the curved metal skin.
    # Follow each of the twelve roof segments with narrow boards and ribs.
    for j in range(12):
        a,b = np.pi*j/12.,np.pi*(j+1)/12.
        y0,z0 = 10.-10.48*np.cos(a), 6.11+6.81*np.sin(a)
        y1,z1 = 10.-10.48*np.cos(b), 6.11+6.81*np.sin(b)
        for i in range(6):
            u,v=i/6.,(i+1)/6.
            start = (y0+(y1-y0)*u,z0+(z1-z0)*u)
            end = (y0+(y1-y0)*v,z0+(z1-z0)*v)
            tint=mesh.shade(low,1.0-.042*(i%2))
            origin.q((-15.43,*start),(-15.43,*end),(15.43,*end),(15.43,*start),tint)
        for x in (-15.36,-8.,-4.,0.,4.,8.,15.36):
            origin.rod((x,y0,z0),(x,y1,z1),.094,high,n=8)
    assert Counter(q['东西'] for q in h['外面的东西'])['圆柱']==32


def triangles(key):
    t = np.asarray(mesh.groups[key],'<f4')
    pos = t[:,:3,[0,2,1]]
    norm = np.cross(pos[:,2]-pos[:,0],pos[:,1]-pos[:,0])
    length = np.linalg.norm(norm,axis=1)
    valid = length > 1e-7
    rows = np.ones((len(pos),3,10),'<f4')
    rows[:,:,:3] = pos
    rows[valid,:,3:6] = (norm[valid]/length[valid,None])[:,None]
    rows[:,:,6:9] = t[:,3:4]/255.
    return rows[valid]


def build(work):
    h = design()
    assemble(h)
    plan = m.large_plan.normalize(h,'cherry')
    payload,counts = m.interior_bake.Home(plan,'cherry').export()
    assert counts == [1,6,8,0],counts
    assert np.isfinite(m.indoor_stairs.decode(payload)[2]).all()
    packed = zlib.compress(payload,4)
    catalog,patches = entry_corridor.decode(BANK,True)
    records,original = m.read(ROOMS.read_bytes())
    assert not any(r[0]==KEY for r in records+catalog)
    rec = [KEY,21448.,59.,12320.,1.,0.,16.8,30.8,len(original),len(packed),len(payload),
           *counts,*h['体量'][0]['范围']]
    assert all(m.frame(r).intersection(m.frame(rec)).area<.001 for r in records)
    gate = len(catalog)
    for u,v,angle,d,style in m.entry.doors(plan):
        c,s = (1.,0.) if angle==0 else (0.,-1.)
        catalog.append([KEY,21448.+u,59.,12320.-v,c,s,d['宽'],d['高'],3 if style=='推拉门' else 0])
    assert len(catalog)==gate+2
    assert catalog[gate][1:4]==[21448.,59.,12318.4]
    assert catalog[gate+1][1:4]==[21463.45,59.,12305.6]
    for mat,owner,addr,tri in cherry22.parts('cherry','houses',{KEY}):
        assert addr not in patches
        if mat=='Copper':
            assert np.isclose(tri[:,:,1].max(),72.20)
            continue
        static = [triangles(mat)]
        if mat=='Stone':
            assert len(tri)==70
            # The bottom 47 cm and two original approach levels stay below
            # the veranda. No vertical wall extends into the finished floor.
            foundation = tri[:12].copy()
            foundation[:,:,1] = np.minimum(foundation[:,:,1],58.91)
            static += [foundation,tri[48:]]
        if mat in ('Timber','Windows','Walls'):
            # Only the upper vault and its two round lights survive above
            # the surveyed eaves. Their end planes follow the new wall line.
            # Exclude orphaned flat pole caps at y=65.20 that belonged
            # to the old colonnade, not the upper vault.
            gable = tri[(tri[:,:,1].min(1)>65.195)&(tri[:,:,1].max(1)>65.21)].copy()
            gable[:,:,0] -= np.sign(gable[:,:,0]-21448.)*1.6
            static.append(gable)
        batches = [(-1,np.concatenate(static))]
        if mat=='Timber':
            screen=triangles('Screen')
            assert len(screen)%2==0
            assert screen[:len(screen)//2,:,0].max() <= 21448.
            assert screen[len(screen)//2:,:,0].min() >= 21448.
            batches += [(gate,screen),(gate+1,triangles('Side'))]
        patches[addr] = ([0,len(tri)],batches)
        print(mat,len(tri),'->',sum(len(t) for _,t in batches))
    work.mkdir(exist_ok=True,parents=True)
    (work/'rooms.bin').write_bytes(m.pack(records+[rec],original+packed))
    (work/'first.txt').write_text(str(len(records)))
    blob = entry_corridor.encode(catalog,patches)
    (work/BANK.name).write_bytes(blob)
    panels = {tag for _,pieces in patches.values() for tag,tri in pieces if tag>=0}
    row = ['cherry',len(catalog),len(panels),len(blob)]
    (work/'ledger.json').write_text(json.dumps([row]),encoding='utf8')
    print(m.entry.verify(work))
    arrangement,curtains = furnish.items(plan)
    assert len(arrangement)==53 and not curtains
    (work/'furniture.json').write_bytes(json.dumps([arrangement,curtains],ensure_ascii=False,
                                                   separators=(',',':')).encode())
    furnishings(work)


def furnishings(work):
    directory = m.GAME/'town/furnish'
    catalog = json.loads((directory/'catalog.json').read_bytes())
    homes = json.loads((directory/'cherry.json').read_bytes())
    regions = json.loads((directory/'regions.json').read_bytes())
    payload = (work/'furniture.json').read_bytes()
    parts = json.loads(payload)[0]
    assert len(parts)==53
    slots = set(slot for prop in parts for slot in catalog[prop[0]][6])
    with (directory/'palette.bin').open('rb') as palette:
        rows,count = struct.unpack('<II',palette.read(8))
        textures = np.frombuffer(palette.read(rows*48),'<f4').reshape(rows,12)[:,4]
    old = regions['cherry']
    new = sorted(set(old) | slots)
    def layers(used):
        source = sorted(set(textures[used]) - {-1})
        assert all(0 <= layer < count for layer in source)
        return source
    previous,updated = layers(old),layers(new)
    assert set(previous).issubset(updated)
    remap = {layer:i for i,layer in enumerate(updated)}
    # Confirm the original home layouts are decodable with all required
    # palette slots still present. Texture remapping uses the full source
    # layer IDs and the renderer reads used layers in ascending order.
    existing = (directory/'cherry.bin').read_bytes()
    seen = set()
    for addr,size,expected in homes.values():
        raw = zlib.decompress(existing[addr:addr+size])
        assert len(raw)==expected
        for row in json.loads(raw)[0]:
            seen.update(catalog[row[0]][6])
    assert seen.issubset(new)
    for index in seen | slots:
        layer = textures[index]
        if layer>=0:
            assert index in new and layer in remap
    print('Cherry textures',len(previous),len(updated))
    regions['cherry'] = new
    before = (directory/'cherry.bin').read_bytes()
    if KEY not in homes:
        packet = zlib.compress(payload)
        homes[KEY] = [len(before),len(packet),len(payload)]
        after = before+packet
    else:
        pos,size,raw = homes[KEY]
        assert zlib.decompress(before[pos:pos+size]) == payload
        after = before
    def encoded(obj):
        return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
    return {directory/'cherry.bin':after,directory/'cherry.json':encoded(homes),
            directory/'regions.json':encoded(regions)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('--merge',action='store_true')
    args = parser.parse_args()
    if args.merge:
        files = furnishings(args.work)
        cherry22.merge(args.work)
        for path,data in files.items():
            if path.read_bytes()!=data:
                cherry22.replace(path,data)
    else:
        build(args.work)
