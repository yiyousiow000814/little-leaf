"""Bake a single village from the matching #740 design, with no change to its neighbours.
Run with PYTHONPATH=tools/town;tools/wheat;tools/country and arguments DESIGN_DIR SLUG.
Existing open shells and terrain pages are keyed by owner and by asset offset respectively.
"""
import sys
from pathlib import Path
import json
import math
import struct
import random

import numpy as np
import shapely as sh
from shapely.geometry import shape
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from snow_streets import ROOT, chunk
from bank_cover import base, foundations, lift
from snowgate_grade import ease, unpack

sys.path.insert(0, str(ROOT.parent / 'tools/shell'))
import transport
from mesh import groups, Frame

P = ROOT / 'terrain/places'


def packets(folder, j, layer):
    with (folder / (layer+'.bin')).open('rb') as f:
        for _ in range(5 if layer=='village' else 1):
            chunk(f)
        for key, count in j[layer]:
            offset = f.tell()
            pos = np.frombuffer(chunk(f), '<f4').reshape(-1,3,3)
            chunk(f)
            colors = chunk(f)
            yield key, offset, pos, colors


def retained(slug,k):
    return (slug=='luoyu' and 12309<=k<=12316) or (slug=='qiaotou' and 11735<=k<=11744)


def homes(plans, j, moves=None):
    for h in plans:
        if '另外给' in h:continue
        k = str(h['编号'])
        q = h['位置']
        o = np.array(q['门面正中'])
        rot = np.array([q['往右'],q['往屋里']])
        rot /= np.linalg.norm(rot,axis=1)[:,None]
        y = q['一楼地板海拔']
        w = h['宽']/2
        rects = [(-w,0,w,h['深'])]+[b['范围'] for b in h['旁边的块']]
        walls = sh.union_all([sh.Polygon(np.array([[l,b],[r,b],[r,t],[l,t]])@rot+o)
                              for l,b,r,t in rects])
        door = h['外观']['门']
        if door and door[0]['面']=='S' and k in j['entries']:
            pt = o+np.array([door[0]['中'],door[0].get('墙在',0)])@rot
            old = j['entries'][k][0]
            shift = [-3.31,.50] if k=='11202' else {'11042':[-2.38,-5.23],'11066':[1.79,-.59],'11082':[4.1,3.28]}.get(k,[0.,0.])
            offset=pt-np.array([old[0],old[2]])
            if moves is not None and np.linalg.norm(offset)>.035:
                moves[k]=np.round(offset,3).tolist()
            else:
                assert np.linalg.norm(offset-shift)<.035,(k,pt,old)
        steps = [p for p in h['外观'].get('加的东西',[]) if p['名'] in ('门前台阶','门里台阶')]
        dz = max([p['级数']*p['每级高'] for p in steps]+[.17*q['门前台阶']])
        yield k, walls, y-dz, o, rot, steps


def read_ground(bounds, slug):
    x0,z0,x1,z1 = np.r_[np.floor(bounds[:2])-14,np.ceil(bounds[2:])+15].astype(int)
    z,x = np.mgrid[z0:z1,x0:x1]
    dem, old = np.zeros_like(x,float), np.zeros_like(x,float)
    before = foundations(skip=['places/'+slug+'_pads'])
    pages = []
    for i in range((x0-4)//768,(x1-3)//768+1):
        for j in range((z0-4)//768,(z1-3)//768+1):
            a,b = x-768*i-3,z-768*j-3
            ix = np.where((a>=0)&(a<=768)&(b>=0)&(b<=768))
            key = f'{i}_{j}.bin'
            u = b[ix],a[ix]
            dem[ix] = base(i,j)[u]
            old[ix] = dem[ix]+lift(key,before)[u]
            pages.append((key,ix,u[0]*769+u[1]))
    return x,z,dem,old,pages


def write_ground(slug, pages, dem, old, surface):
    data = bytearray()
    for key,q,idx in pages:
        diff = np.abs(surface[q]-old[q])>.00001
        rows = np.empty(diff.sum(),dtype='<u4,<f4')
        rows['f0'] = idx[diff]
        rows['f1'] = (surface[q]-dem[q])[diff]
        data += struct.pack('<16sI',key.encode(),len(rows))+rows.tobytes()
    (P/(slug+'_pads.bin')).write_bytes(data)


def yards(houses, parcels, x, z, dem, old, steep=()):
    score = np.full(x.shape,1e5)
    level, distance, weight, sums = np.zeros_like(dem), score.copy(), np.zeros_like(dem), np.zeros_like(dem)
    plots = [shape(p['geometry']).buffer(0) for p in parcels
             if p['properties']['kind'] in ('garden','yard','jgarden','court')]
    tree = sh.STRtree([h[1] for h in houses])
    allocation = {}
    for p in plots:
        # Gardens often have a hole at the house. Avoid assigning a large
        # shared yard or a courtyard spanning several different elevations.
        if p.area>1450:continue
        hit = tree.query(p.buffer(.15),predicate='intersects')
        if len(hit):
            best = max(hit,key=lambda i:p.buffer(.25).intersection(houses[i][1]).area)
            allocation.setdefault(best,[]).append(p)
    for i,(key,house,y,o,rot,steps) in enumerate(houses):
        pad = house.buffer(1.5,join_style='mitre')
        extensions = []
        for stair in steps:
            if stair['名']!='门前台阶' or stair.get('往')!='街':continue
            foot = stair.get('从离墙',0)+stair['级数']*stair['踏面']
            c = stair.get('中',0)
            r = stair['宽']*.5
            extensions.append(sh.Polygon(np.array([[c-r,0],[c+r,0],[c+r,-foot-.38],[c-r,-foot-.38]])@rot+o))
        # On an elevated lakeside or riverbank lot do not extend the
        # terrace past its bank into the wild hollow at the next property.
        gardens = allocation.get(i,[])
        if key in steep:
            shoulder = house.buffer(2.2)
            gardens = [p.intersection(shoulder) for p in gardens]
        yard = sh.union_all([pad]+gardens+extensions)
        l,b,r,t = yard.bounds
        q = np.where((x>=l-10)&(x<=r+10)&(z>=b-10)&(z<=t+10))
        pts = sh.points(x[q],z[q])
        dh = sh.distance(pts,house)
        d = sh.distance(pts,yard)
        rank = np.where(dh<=1.5,dh-2,d+dh*.0001)
        win = rank<score[q]
        at = tuple(v[win] for v in q)
        level[at] = y-.035
        score[at] = rank[win]
        distance[q] = np.minimum(distance[q],d)
        w = ((1-ease(d/10))/(d+.02))**2
        weight[q] += w
        sums[q] += (y-.035)*w
    outside = (distance>0)&(distance<10)
    level[outside] = sums[outside]/weight[outside]
    tie = dem+(old-dem)*ease((distance-6)/4)
    return level+(tie-level)*ease((distance-1)/9), distance, level, score


def sample(layer,x,z,px,pz):
    return map_coordinates(layer,[pz-z[0,0],px-x[0,0]],order=1,mode='nearest')


def pavement(geom, x, z, old, target, guard):
    # Pin the existing road beds and hard surfaces, including interpolated
    # vertices at the edge of their walkable triangles.
    tri = geom[:,:,[0,2]]
    q = np.where(guard)
    tree = sh.STRtree(sh.polygons(tri))
    i = np.unique(tree.query(sh.points(x[q],z[q]),predicate='dwithin',distance=1.05)[0])
    at = tuple(v[i] for v in q)
    target[at] = old[at]


def vehicles(sm, j, V):
    adjusted = {(k,x,z):(u,v) for k,x,z,u,v in j['parking_grade']['adjustments']}
    tree = cKDTree(V[:,:,[0,2]].mean(1))
    for rec in sm:
        p = rec['properties']
        kind = p['kind']
        if kind not in transport.FLEET:continue
        x,z = rec['geometry']['coordinates']
        x,z = adjusted.get((kind,x,z),(x,z))
        a = p['angle']
        if j['place']=='南麦村' and (x,z)==(5794.65,8856.98):
            # The red car is new. There is no old mesh span to remove.
            yield [kind,x,91.785,z,a,0.,.016], [len(V),0]
            continue
        if j['place']=='麦丘' and (x,z)==(7381.84,8585.85):
            yield [kind,x,69.42,z,a,0.,0.], [len(V),0]
            continue
        groups.clear()
        legacy = j['place']=='渡口村' and (x,z)==(10083.75,8564.94)
        source = (10083.90,8564.90,2.989,'car_r') if legacy else (x,z,a,kind)
        if j['place']=='麦丘':
            source = {(7442.36,8552.61):(7442.40,8552.60,a,'car_b'),
                      (7281.2,8532.44):(7281.,8532.60,a,'car_r')}.get((x,z),source)
        if j['place']=='落羽村' and (x,z)==(6530.34,7042.):
            source=(6530.4,7041.8,-1.574,'car_v')
        if j['place']=='桥头村':
            source={(7823.1,5110.82):(7823.1,5110.8,-.611,'car_b'),
                    (7680.46,4888.9):(7680.3,4888.8,2.551,'car_r')}.get((x,z),source)
        transport.car(Frame(source[0],source[1],0,source[2],'Props'),source[3],p['scale'],random.Random(1))
        ref = np.array([r[:3] for r in groups['Props']])
        d,i = tree.query(ref[0,:,:2].mean(0))
        span = V[i:i+len(ref)]
        assert len(span)==len(ref) and np.abs(span[:,:,[0,2]].mean(1)-ref[:,:,:2].mean(1)).max()<.013,(kind,x,z)
        # The old chassis follows the surveyed bay. Fit its support plane,
        # excluding any independently posed wheels and tyre squash.
        u,v = span[:30,:,[0,2]].mean(1).T
        h = span[:30,:,1].mean(1)-ref[:30,:,2].mean(1)
        y,dx,dz = np.linalg.lstsq(np.c_[u*0+1,u-x,v-z],h,rcond=None)[0]
        yield [kind,x,round(y,4),z,a,round(dx,5),round(dz,5)], [int(i),len(ref)]

def lighting(sm, j, slug, lamps, styles):
    points = [r for r in lamps['new']+lamps['old'] if r[6]==slug]
    used = set()
    for rec in sm:
        p = rec['properties']
        if p['kind']!='lamp' or not p.get('style'):continue
        x,z = rec['geometry']['coordinates']
        dist,row = min((math.hypot(x-r[0],z-r[2]),r) for r in points)
        assert dist<2.5 and row[10] not in used, (x,z,dist)
        used.add(row[10])
        if row[10] not in lamps['skip']:
            styles[str(row[10])] = [p['style'],p['face']]
    print('lamps',len(used),'retired',used.intersection(lamps['skip']))
    return used


def gate_finish(v, labels, sm, plank_hex):
    # Select by an actual gate location AND the joined timber palette.
    # Leave all iron, brass, crops and neighbouring plaster intact.
    anchors = [rec['geometry']['coordinates'] for rec in sm
               if rec['properties']['kind'].startswith(('cgate','bgate'))]
    if not anchors:return []
    t = cKDTree(anchors)
    near = t.query(v[:,:,[0,2]].mean(1),distance_upper_bound=5.)[0]<5.
    rgb = np.array(list(bytes.fromhex(plank_hex)))
    covered = np.zeros(len(v),bool)
    gain = np.zeros(len(v))
    for hexcode,factor in [('875433',.81),('ad7948',1.),('4f8067',1.),('e9e8d8',1.)]:
        ref = np.array(list(bytes.fromhex(hexcode)))
        c = np.column_stack([labels//65536,labels//256%256,labels%256])
        ratio = c/ref
        win = near&(np.ptp(ratio,axis=1)<.022)&(abs(ratio.mean(1)-1.)<.14)
        covered[win] = True
        gain[win] = factor*ratio[win].mean(1)
    value = np.rint(np.clip(gain*9,0,12)).astype(int)
    bounds = np.flatnonzero(np.diff(np.r_[0,value,0]))
    out = []
    for lo,hi in zip(bounds,bounds[1:]):
        if covered[lo]:
            col = bytes(np.minimum(255,np.rint(rgb*value[lo]/9)).astype('u1')).hex()
            out.append([int(lo),int(hi),col])
    return out


def passage_rails(off,v,colors,archive="passage.bin",source="wheat/village.bin"):
    # Mirror the existing edited gate openings, including their end posts.
    import zlib
    with (P/archive).open('rb') as fp:
        meta=json.loads(fp.read(int.from_bytes(fp.read(4),'little')))
        pages=meta[1][source]
        fp.seek(pages[pages.index(off)+1],1)
        size,n=struct.unpack('<II',fp.read(8))
        data=zlib.decompress(fp.read(n))
    assert len(data)==size
    num=int.from_bytes(data[:4],'little')
    rows=np.frombuffer(data,'<i4',num,4)
    i=list(rows).index(-2)
    keep=np.ones(len(v),bool)
    for a,b in rows[i+1:].reshape(-1,2):keep[a:b]=False
    vertices=[v[keep]]
    paint=[np.frombuffer(colors,'<f4').reshape(-1,12)[keep]]
    pos=4+4*num
    for kind,count in rows[:i].reshape(-1,2):
        assert kind==-1
        vertices.append(np.frombuffer(data,'<f4',9*count,pos).reshape(-1,3,3))
        pos+=72*count
        paint.append(np.frombuffer(data,'<f4',12*count,pos).reshape(-1,12))
        pos+=48*count
    assert pos==len(data)
    return np.concatenate(vertices),np.concatenate(paint).tobytes()


def parking_grade(info,x,z,target,slug):
    # Ease the 4% plane of the school and east lots back into their original
    # approaches. Keep every tyre on the same plane as the underlying pavers.
    planes = [[7278.69,8477.49,.709,19.4,9.6,.0362,.0169],
              [7542.77,8596.31,.857,8.5,6.6,.0224,-.0332]]
    if slug=='luoyu':
        planes=[[6213.8,7252.,.065,4.,2.05,-.03312,.00012],
                [6486.25,7241.3,.159,6.,13.4,.041,.0206]]
    if slug=='qiaotou':
        planes=[[8001.2,4849.3,-.493,3.1,1.73,-.032,-.0227],
                [7878.45,4908.2,.7704,5.4,3.85,.0218,.0335]]
    info['parking']=planes
    for cx,cz,angle,w,h,dx,dz in planes:
        co,si=math.cos(angle),math.sin(angle)
        X,Z=x-cx,z-cz
        d=np.maximum(abs(X*co+Z*si)-w,abs(Z*co-X*si)-h)
        target-=.53*(dx*X+dz*Z)*(1-ease(d/6))
        for row in info['cars']:
            X,Z=row[1]-cx,row[3]-cz
            if abs(X*co+Z*si)>w or abs(Z*co-X*si)>h:continue
            row[2]-=.53*(dx*X+dz*Z)
            row[5]-=.53*dx
            row[6]-=.53*dz
    for row in info['cars']:
        grade = math.hypot(*row[5:7])
        assert grade<.0201
        if grade>.02:
            row[5:7]=[k*.01999/grade for k in row[5:7]]
    if slug!='wheat':return
    # The old doorstep at 11082 should not leave a sharp ridge in the yard.
    u=-(x-7287.26)*.6247+(z-8528.13)*.7808
    v=-(x-7287.26)*.7808-(z-8528.13)*.6247
    mix=(1-ease((abs(u)-4.6)/1.2))*(1-ease((abs(v-4.4)-.92)/.65))
    target+=(63.315+.013*np.maximum(v-1,0)-target)*mix


def generate(s, slug):
    folder = ROOT/'wheat' if slug=='wheat' else ROOT/'wheat'/slug
    j = unpack(folder,'village.json')
    if slug=='wheat':
        plans = [h for f in ['麦丘','没有街名'] for h in unpack(s,'房子设计/房子/'+f+'.json')
                 if not 11091<=h['编号']<=11099]
    else:
        plans = unpack(s,'房子/'+s.name+'.json')
    sm = unpack(s,'地图/小物件.geojson')['features']
    plots = unpack(s,'地图/地块.geojson')['features']
    moves={}
    plans=[h for h in plans if not retained(slug,h['编号'])]
    houses=list(homes(plans,j,moves if slug in ('luoyu','qiaotou') else None))
    ids = {row[0] for row in houses}
    assert ids<=set(j['anchors'])
    bounds = sh.total_bounds([r[1] for r in houses])
    if slug=='luoyu':
        # Both public lots are beyond the last inhabited frontage.
        bounds[0],bounds[3]=6209,7252
    if slug=='qiaotou':
        bounds[2]=8005
    x,z,dem,old,pages = read_ground(bounds,slug)
    steep = set()
    if slug!='dongcha':
        for line in (s/'地图/房子周围的地.csv').read_text(encoding='utf-8-sig').splitlines()[1:]:
            if '大高差' in line:steep.add(line.partition(',')[0])
    target,distance,level,rank = yards(houses,plots,x,z,dem,old,steep)
    lamps = unpack(P,'world_lamps.json')
    styles = {}
    poles = lighting(sm,j,slug,lamps,styles)
    path = (folder/'village.bin').relative_to(ROOT).as_posix()
    all_shifts = unpack(P,'lamp_shifts.json')
    info = dict(styles=styles,spans={},cars=[],ids=sorted(ids),bounds=sh.total_bounds([r[1] for r in houses]).tolist())
    if moves:
        info["moves"]=moves
        info["shift"]={str(off):moves[key.split('#')[1]]
                       for key,off,_,_ in packets(folder,j,'homes') if key.split('#')[-1] in moves}
    # Keep bridges, road geometry and existing parking aprons at their survey heights.
    for key,off,v,colors in packets(folder,j,'village'):
        if key=='Shrubs' and slug=='luoyu':
            # Suppress only leaves entering the newly occupied room volume.
            rooms = [wall.buffer(.06,join_style='mitre') for owner,wall,*_ in houses if owner in moves]
            info['room_clip']=[off,[[*wall.bounds,list(wall.exterior.coords)] for wall in rooms]]
        if key=='Cobbles' and slug=='qiaotou':lot_surface=v
        if key in ('Highway','Cobbles','Walk','Foot','Kerb','Border'):
            pavement(v,x,z,old,target,distance<10)
        if key=='Fences' and slug in ('dongcha','huwei','dukou'):
            # The terrain pass has already retired fence runs behind terraces.
            clip = unpack(ROOT/'terrain/terraces','fence.json').get(path,{}).get(str(off))
            if clip:
                assert len(v)==clip[0]
                keep = np.concatenate([np.arange(l,r) for l,r in zip(clip[1][::2],clip[1][1::2])])
                v = v[keep]
                colors = np.frombuffer(colors,'<f4').reshape(-1,12)[keep].tobytes()
            # The reference shows open two-rail fencing. Keep both existing
            # rails, posts, plinths and gates. Only retire repeated infill sets
            # (box, peaked cap, nail) emitted by fences._pickets.
            rgb = np.rint(np.frombuffer(colors,'<f4').reshape(-1,3,4)[:,0,:3]*255).astype(int)
            labels = rgb@[65536,256,1]
            oak = np.isin(labels,[0xa46e43,0xb37a49,0xbe8a57,0xbb8350])
            starts = np.flatnonzero(oak & ~np.roll(oak,1))
            starts = starts[starts+36<=len(v)]
            spans = []
            for i in starts:
                if not oak[i:i+24].all() or not (labels[i+24:i+36]==0x3e4d4b).all():continue
                if spans and i==sum(spans[-1]):spans[-1][1]+=36
                else:spans.append([int(i),36])
            info['rails'] = [off,len(v),spans]
            if slug in ('huwei','dukou'):
                info['finish'] = gate_finish(v,labels,sm,'9a9284' if slug=='huwei' else '7a5636')
        if key=='Fences' and slug=='wheat':
            v,colors=passage_rails(off,v,colors)
        if key=='Fences' and slug in ('nanmai','wheat','luoyu','qiaotou'):
            if slug=='qiaotou':
                v,colors=passage_rails(off,v,colors,'qiao_walls.bin',path)
            rgb = np.rint(np.frombuffer(colors,'<f4').reshape(-1,3,4)[:,0,:3]*255).astype(int)
            labels = rgb@[65536,256,1]
            info['rails'] = [off,len(v),[]]
            if slug=='wheat':
                # Old masonry and sliding bars through two new driveways.
                clear=np.zeros(len(v),bool)
                for k,x0,z0,angle in [(11066,7478.15,8525.1,-1.52),(11082,7278.43,8530.14,5.374)]:
                    uv=(v[:,:,[0,2]].mean(1)-[x0,z0])@np.array([[math.cos(angle),-math.sin(angle)],[math.sin(angle),math.cos(angle)]])
                    clear |= (abs(uv[:,0])<(1.72 if k==11082 else 2.48))&(abs(uv[:,1])<.52)
                for run in np.split(np.where(clear)[0],np.where(np.diff(np.where(clear)[0])>1)[0]+1):
                    if len(run):info['rails'][2].append([int(run[0]),len(run)])
            info['finish'] = gate_finish(v,labels,sm,{'wheat':'8a6a48','luoyu':'8fa3ae','qiaotou':'7b6248'}.get(slug,'8f4a38'))
        if key not in ('Props','PorchLight'):continue
        active = path
        # The rail crossing atlas owns the prop page here. Its 44 retired
        # triangles change the offsets of all following lamps and vehicles.
        if key=='Props' and slug=='huwei':
            active = 'terrain/places/junctions.bin'
            off = 2921245
            with (ROOT/active).open('rb') as fp:
                fp.seek(off)
                v = np.frombuffer(chunk(fp),'<f4').reshape(-1,3,3)
            info['overlay'] = active
        shifted = all_shifts.get(active,{})
        spans = []
        known = shifted.get(str(off),[0,[]])[1]
        centres = v[:,:,[0,2]].mean(1)
        tree = cKDTree(centres)
        for px,py,pz in j['lights']:
            dist,uid = min((math.hypot(px-r[0],pz-r[2]),r[10]) for r in lamps['old'] if r[6]==slug)
            if any(math.hypot(px-r[0],pz-r[2])<.03 for r in j['lights'] if r[0]!=px):
                raise ValueError('overlapping posts')
            hit = sorted(tree.query_ball_point([px,pz],.36))
            hit = [i for i in hit if py-3.55<v[i,:,1].mean()<py+.61]
            if any(a<=i<a+n for a,n,*_ in known for i in hit):continue
            if dist>.75 or uid not in poles or str(uid) not in styles:continue
            count = 150 if key=='Props' else 21
            runs = [r for r in np.split(hit,np.where(np.diff(hit)>1)[0]+1) if len(r)==count]
            assert len(runs)==1,(uid,key,len(hit))
            hit = runs[0]
            spans.append([int(hit[0]),count,uid,[]])
        if spans:info['spans'][str(off)]=[len(v),sorted(spans)]
        if key=='Props':
            info['key'] = off
            info['count'] = len(v)
            for car,(start,n) in vehicles(sm,j,v):
                if slug=='wheat':
                    # passage.bin cleared the approach to the house at this bay.
                    if start==195826:
                        assert n==1738 and abs(car[1]-7370.06)<.01
                        info['count']-=n
                        continue
                    if start>195826:start-=1738
                # Remove cars before drawing, but after the lamp pass.
                delta = sum(w for b,w,*_ in spans+known if b<start)
                info['cars'].append(car+[start-delta,n])
                _,cx,h,cz,a,dx,dz = car
                u = (x-cx)*math.cos(a)+(z-cz)*math.sin(a)
                w = (z-cz)*math.cos(a)-(x-cx)*math.sin(a)
                d = np.maximum(abs(u)-2.6,abs(w)-1.42)
                alpha = ease((d-.2)/1.1)
                target = old+(target-old)*alpha
            info['count'] -= sum(row[1] for row in spans+known)
            if slug=='dukou':
                # The prior road edit already deleted one van before the
                # lamps were mounted. Mirror that cut for all following cars.
                retired = next(c for c in info['cars'] if c[-2:]==[165258,1810])
                assert abs(retired[1]-10153.21)<.01 and abs(retired[3]-8650.29)<.01
                info['cars'].remove(retired)
                for c in info['cars']:
                    if c[-2]>retired[-2]:c[-2]-=retired[-1]
                info['count']-=retired[-1]
            info['cars'].sort(key=lambda row:row[-2])
    if slug=='wheat':
        for offset,page in info['spans'].items():
            if int(offset)==info['key']:page[0]-=1738
    # The coarsely triangulated apron can extend its one-metre support
    # across the wall line. Give the solid footprint back to the floor.
    core = ease((-rank-.5)/1.4)
    target += core*(level-target)
    # Large shared compounds span more than one house. The level of the
    # closest *house* does not necessarily belong to the court at the foot.
    for rec in plots:
        if rec['properties']['kind'] not in ('yard','park','plaza','water','schoolyard','parking','asphalt'):continue
        poly = shape(rec['geometry']).buffer(0)
        if rec['properties']['kind']=='yard' and poly.area<=1450:continue
        active = (distance<10)&(core<.999)
        d = sh.distance(sh.points(x[active],z[active]),poly)
        target[active] += (old[active]-target[active])*(1-core[active])*(1-ease(d/3))
    if slug=='nanmai':
        d = np.maximum(abs(x-5794.65)-1.58,abs(z-8856.98)-3.1)
        target += (91.785+.016*(z-8856.98)-target)*(1-ease(d/.88))
    if slug=='huwei':
        # Shared station buildings and forecourt keep their original survey.
        station = next(h for h in plans if h['编号']==1952)
        sx,sz = station['位置']['门面正中']
        target += (old-target)*(1-ease((np.hypot(x-sx,z-sz)-32.)/6))
    if slug=='qiaotou':
        # Cap the coarse DEM underneath the canopies. Exclude vertical
        # kerbs, grassy islands, and the street outside the parking lot.
        X,Y,Z=lot_surface.astype(float).transpose(2,0,1)
        norm=np.cross(lot_surface[:,1]-lot_surface[:,0],lot_surface[:,2]-lot_surface[:,0])
        cover=(abs(X.mean(1)-7878)<14)&(abs(Z.mean(1)-4908)<13)&(abs(norm[:,1])>.002)
        roof=sh.STRtree(sh.polygons(np.stack([X[cover],Z[cover]],axis=2)))
        q=np.where((abs(x-7878)<12)&(abs(z-4908)<12))
        i,k=roof.query(sh.points(x[q],z[q]),predicate='dwithin',distance=.87)
        idx=np.flatnonzero(cover)[k]
        at=tuple(t[i] for t in q)
        ground=Y[idx,0]-((x[at]-X[idx,0])*norm[idx,0]+(z[at]-Z[idx,0])*norm[idx,2])/norm[idx,1]
        np.minimum.at(target,at,ground-.064)
    if slug in ('wheat','luoyu','qiaotou'):parking_grade(info,x,z,target,slug)
    print('shells',len(ids),'parked',len(info['cars']),'grade samples',np.sum(abs(target-old)>.00001))
    if slug=='wheat':
        import mai_beds
        mai_beds.pad(x,z,target)
    write_ground(slug,pages,dem,old,target)
    if slug=='wheat':mai_beds.replant()
    (P/(slug+'_survey.json')).write_text(json.dumps(info,ensure_ascii=False,separators=(',',':'))+'\n',newline='\n',encoding='utf-8')


if __name__=='__main__':
    generate(Path(sys.argv[1]),sys.argv[2])
