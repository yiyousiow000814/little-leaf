"""Bake recessed thresholds from the connected-world stream, not the preview meshes."""
from pathlib import Path
import csv
import json
import os
import struct
import sys
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'game'
P = GAME / 'terrain/places'
WORK = Path(os.environ['CAFE_OUT'])
sys.path.insert(0, str(ROOT / 'tools/town'))
from villages14_inside import subtract


# Measured distance and rise to the walk edge for each surveyed approach (metres).
APPROACH = {
    'indigo': {'12420': (1.24, .115)},
    'barley': {'12865': (.77, .20)},
    'plum': {'13032': (1.45, .27), '13035': (1.65, .10)},
}


def table(path):
    with path.open('rb') as file:
        return json.loads(file.read(int.from_bytes(file.read(4), 'little')))


def requests(slugs):
    todo = {}
    rows = {}
    with (ROOT/'docs/design/godot3d/folio174/thresholds.csv').open(encoding='utf8') as file:
        for row in list(csv.reader(file))[1:]:
            if row[3] == '接近一楼':
                rows[row[1]] = row
    for slug in slugs:
        data = {}
        for gate in table(P/'entries'/(slug+'.bin'))[0]:
            key = gate[0]
            if key not in APPROACH[slug] or key not in rows:
                continue
            if abs(float(rows[key][5])-gate[2]) > .03:
                continue
            data[key] = [gate, rows[key]]
        if data.keys() != APPROACH[slug].keys():
            raise ValueError(f"Entry source has changed for {slug}")
        owners = {'ids':data}
        folder = GAME/'town'/slug
        groups = json.loads((folder/'houses.json').read_bytes())['streams']
        for idx, group in enumerate(groups):
            p = folder/f'houses{idx:02d}.bin'
            batch = {}
            with p.open('rb') as fp:
                for label, owner in group:
                    if str(owner) in data:
                        batch[fp.tell()] = [str(owner), label]
                    for _ in range(4):
                        _, n = struct.unpack('<II', fp.read(8))
                        fp.seek(n, 1)
                assert fp.tell() == p.stat().st_size
            if batch:
                owners[p.relative_to(GAME).as_posix()] = batch
        for layer, name in [('earth','Paving'),('yards','Shrubs')]:
            source = folder/(layer+'.json')
            if not source.is_file():
                continue
            for idx, group in enumerate(json.loads(source.read_bytes())['streams']):
                p = folder/f'{layer}{idx:02d}.bin'
                with p.open('rb') as fp:
                    for label, _ in group:
                        if label==name:
                            owners.setdefault(p.relative_to(GAME).as_posix(),{})[fp.tell()]=['',label]
                        for _ in range(4):
                            _, n = struct.unpack('<II', fp.read(8))
                            fp.seek(n, 1)
        todo[slug] = owners
        print(slug,len(data))
    (WORK/'owners.json').write_bytes(json.dumps(todo).encode())


def chunks(path):
    with path.open('rb') as fp:
        def uint():
            return struct.unpack('<I',fp.read(4))[0]
        def block():
            return fp.read(uint())
        while fp.tell() < path.stat().st_size:
            name = block().decode()
            if path.suffix == '.rooms':
                yield json.loads(name), block()
            else:
                off = uint()
                yield name, str(off), [[block() for _ in range(uint())] for _ in range(2)]


def frame(gate):
    x, y, z, c, s = gate[1:6]
    c, s = np.array([c,s])/np.hypot(c,s)
    return np.array([x,y,z]), np.array([[c,0,s],[0,1,0],[s,0,-c]])


def triangles(data):
    return np.concatenate([np.frombuffer(part,'<f4').reshape(-1,3,d)
                           for part,d in zip(data,(3,3,4))],axis=2)

def reveal(tri, v, label, gate, drop):
    # The outer arch is a separate trim face. The inner lining is in
    # Timber and the moving leaf is moved by porch.door() in the game.
    lo, hi = v.min(1), v.max(1)
    close = (lo[:,0]>-.65)&(hi[:,0]<.65)&(lo[:,1]>-.14)&(hi[:,1]<2.29)
    if label=="Joinery":
        return close & (lo[:,2]>-.095)&(hi[:,2]<-.025)
    if label=="Timber":
        return close & (lo[:,2]>.36)&(hi[:,2]<.50)
    return np.zeros(len(tri),bool)


def old_landing(v, label, key):
    # The porch slabs and the lateral flight are distinct solids, sometimes
    # sharing a material with the facade. Retain the main foundation.
    mask=np.zeros(len(v),bool)
    if not label.startswith('Panel_600'):return mask
    bounds={
        ('12420',134):[(7,17),(69,129)],
        ('12865',238):[(11,21),(81,131)],
        ('13032',100):[(0,100)],
        ('13035',90):[(0,90)]}
    for start,end in bounds.get((key,len(v)),[]):
        slab=v[start:end]
        if slab[:,:,1].max()>.01 or slab[:,:,2].min()<-1.11 or slab[:,:,2].max()>.11:
            raise ValueError('landing span changed: '+key)
        mask[start:end]=True
    return mask


def infill(v,tri,label,origin,rotation,drop,key):
    # Continue the facade bands across the old opening, using the actual
    # wall sample at each elevation. Leave the clear width under the arch.
    outside = label==('Joinery' if key=='12420' else 'Walls')
    inside = label=='Timber'
    if not (outside or inside):return []
    depth = .394 if inside else 0.
    plane=(np.abs(v[:,:,2]-depth).max(1)<.004)
    across=(v[:,:,0].min(1)<.15)&(v[:,:,0].max(1)>-.15)&(v[:,:,1].max(1)>2.3)
    top=plane & across & (v[:,:,1].min(1)>2.) & (v[:,:,1].min(1)<2.22)
    if not top.any():return []
    ceiling=v[top,:,1].min()
    wall=plane & (np.abs(v[:,:,0]).min(1)<.6)
    cuts=[ceiling-drop,ceiling]
    if outside and key=='12420':
        cuts+= [a for a in [.95,1.70] if cuts[0]<a<ceiling]
    result=[]
    if inside and key in ('12865','13035','12420'):
        # The inner lining and outer arch are 44 cm apart. Close the
        # exposed cheeks below the former floor with the sampled wall paint.
        # The reveal returns under the trim, outside the moving leaf.
        for side in (-1, 1):
            x = side * .507
            y = -drop-.035
            for quad, normal in [
                ([[x,y,-.049],[x,y,.398],[x,.028,.398],[x,.028,-.049]], -side*rotation[:,0]),
                ([[x,y,.393],[side*.63,y,.393],[side*.63,.004,.393],[x,.004,.393]], rotation[:,2])
            ]:
                paint=tri[top][0,0,3:].copy()
                paint[:3]=normal
                face=np.c_[np.array(quad)@rotation.T+origin,np.tile(paint,(4,1))]
                if np.cross(face[2,:3]-face[0,:3],face[1,:3]-face[0,:3])@normal<0:
                    face=face[::-1]
                result.extend([face[[0,1,2]],face[[0,2,3]]])
    for a,b in zip(sorted(cuts),sorted(cuts)[1:]):
        mid=(a+b)/2
        hit=wall & (v[:,:,1].min(1)<=mid)&(v[:,:,1].max(1)>=mid)
        material=tri[top if inside or not hit.any() else hit][0,0,3:]
        half=.486 if inside else .482
        vertices=np.array([[-half,a,depth],[half,a,depth],[half,b,depth],[-half,b,depth]])
        face=np.c_[vertices@rotation.T+origin,np.tile(material,(4,1))]
        for piece in (face[[0,1,2]],face[[0,2,3]]):
            if np.cross(piece[2,:3]-piece[0,:3],piece[1,:3]-piece[0,:3])@material[:3]<0:
                piece=piece[::-1]
            result.append(piece)
    return result


def patch_shell(data, gate, drop, label):
    # Keep the arch, mouldings and authored paint. Remove only the old
    # outside landing and cut through the plinth below the door leaf.
    tri = triangles(data)
    origin, rotation = frame(gate)
    v = (tri[:,:,:3]-origin) @ rotation
    lo, hi = v.min(1), v.max(1)
    w = gate[6]*.5
    porch = ((lo[:,0] > -w-.42) & (hi[:,0] < w+.42) & (hi[:,1] < .035)
             & (lo[:,2] > -1.65) & (hi[:,2] < .13) & ((lo[:,1] < -.02) | (lo[:,2] < -.13)))
    # Suppress only the facade's own rectangular protrusion, not the wall.
    # B16. The stone veneer projects 60 mm. The outer white lining
    # reaches x=±.617, not the ±.50 clear opening of the moving leaf.
    veneer = gate[0] in ('12420','12865','13032','13035') and label.startswith('Panel_600')
    reveal_edge = .616 if veneer else w+.012
    top = .405 if veneer else .035
    cut = ((lo[:,0] < reveal_edge) & (hi[:,0] > -reveal_edge) & (lo[:,1] < top)
           & (hi[:,1] > -drop-.1) & (lo[:,2] < .54) & (hi[:,2] > -.18))
    porch |= old_landing(v,label,gate[0])
    move = reveal(tri,v,label,gate,drop)
    output = infill(v,tri,label,origin,rotation,drop,gate[0])
    # The rain tank by the downpipe used to stand on the removed landing.
    # Lower only its bottom ring, keeping its rim under the spout.
    if gate[0]=='12420' and len(v)==134 and label.startswith('Panel_600'):
        tank=slice(17,69)
        grounded=tri[tank].copy()
        grounded[:,:,1][v[tank,:,1]<-.29]=origin[1]-drop-.17
        output.extend(grounded)
        porch[tank]=True
    if not (porch | cut | move).any() and not output:
        return None
    remove = porch | cut | move
    spans = np.flatnonzero(np.diff(np.r_[False,remove,False])).tolist()
    shifted=tri[move].copy()
    shifted[:,:,1]-=drop
    output.extend(shifted)
    for i in np.flatnonzero(cut & ~porch & ~move):
        parts={0:[np.c_[v[i],tri[i,:,3:]]]}
        subtract(parts,-reveal_edge,-drop-.12,-.18,reveal_edge,top,.54)
        for face in parts[0]:
            face = np.array(face)
            face[:,:3] = face[:,:3] @ rotation.T + origin
            for j in range(1,len(face)-1):
                output.append(face[[0,j,j+1]])
    parts = []
    if output:
        a = np.array(output,dtype='<f4')
        n = np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3])
        parts = [(-1,a[np.linalg.norm(n,axis=1)>1e-6])]
    return spans,parts


def vestibule(plan, payload, gate, drop, steps):
    head = int.from_bytes(payload[:4],'little')+4
    cfg = json.loads(payload[4:head])
    boxes = np.frombuffer(payload,'<f4',cfg[0][0]*20,head).reshape(-1,20).copy()
    tail = payload[head+boxes.nbytes:]
    additions = []
    _, rotation = frame(plan)
    u, level, depth = (np.array(gate[1:4])-plan[1:4]) @ rotation
    if abs(depth)>.075 or abs(level)>.05 or np.dot(gate[4:6],plan[4:6])<.999:
        raise ValueError('non-front entrance')
    w = gate[6]*.5
    radius = w+.06
    first = steps if steps<8 else steps//2
    landing = .9 if steps>=3 else .35
    end = landing+first*.28
    turn = steps-first
    side = 1 if u<=0 else -1
    if turn:
        end += 2*radius
    xmin, xmax = u-radius, u+radius
    if turn:
        if side == 1:xmax += turn*.28
        else:xmin -= turn*.28

    def add(x,y,z,width,h,d,tone=None,solid=True,source=None):
        if min(width,h,d)<.001:
            return
        b = np.zeros(20,dtype='<f4') if source is None else source.copy()
        b[:12] = [width,0,0,x,0,h,0,y,0,0,d,z]
        if tone:
            b[12:15] = np.array(list(bytes.fromhex(tone)))/255
            b[15] = 12./255
        if solid:
            cfg[1].append([0,len(boxes)+len(additions)])
        additions.append(b)

    floors = 0
    for i,b in enumerate(boxes):
        x,y,z = b[[3,7,11]]
        width,h,d = b[[0,5,10]]
        if not (-.21<y<.028 and h<.24 and min(width,d)>.15):
            continue
        l,r,back,front = x-width/2,x+width/2,z-d/2,z+d/2
        if r<=xmin or l>=xmax or front<=-end or back>=.08:
            continue
        source=b.copy()
        solid=[0,i] in cfg[1]
        floors+=int(solid)
        cuts=[(l,r,back,-end),(l,xmin,max(-end,back),front),(xmax,r,max(-end,back),front)]
        pieces=[(a,c,e,g) for a,c,e,g in cuts if min(c-a,g-e)>.001]
        if not pieces:
            if solid:
                raise ValueError('split landing slab')
            # Keep the instance and index stable, move a loose rug behind the stairs.
            b[11] = -end-d/2-.12
            continue
        for j,(a,c,e,g) in enumerate(pieces):
            if not j:
                b[[0,10,3,11]]=[c-a,g-e,(a+c)*.5,(e+g)*.5]
            else:
                add((a+c)*.5,y,(e+g)*.5,c-a,h,g-e,None,solid,source)
    if not floors:
        raise ValueError('floor not identified')
    rise = drop/steps
    add(u,-drop-.092,(.18-landing)*.5,2*radius,.184,landing+.18,'ad947a')
    for i in range(first):
        add(u,-drop+rise*(i+1)-.095,-landing-(i+.5)*.28,2*radius,.19,.28,'bf9166')
    if turn:
        add(u,-rise*turn-.095,-end+radius,2*radius,.19,2*radius,'a87b55')
        for i in range(turn):
            add(u+side*(radius+.28*(i+.5)),(i+1-turn)*rise-.095,-end+radius,.28,.19,2*radius,'bf9166')
        add(u+side*(radius+turn*.14),-drop*.5,-(end-2*radius)*.5,turn*.28,drop,end-2*radius,'c29d7b')
        add((xmin+xmax)*.5,-rise*turn*.5,-end-.025,xmax-xmin,rise*turn,.05,'977656')
    for sign in [-1,1]:
        edge = end-2*radius if turn and side==sign else end
        add(u+sign*(radius+.025),-drop*.5,-(edge+.37)*.5,.05,drop,edge-.37,'ab8868')
        if steps>=4 and edge>1.4:
            # Interior guard rails. Leave the turn and upper exit unobstructed.
            span=edge-.65
            line=u+sign*(radius+.025)
            for z in [-.65,-edge]:
                add(line,.407,z,.058,.814,.058,'875935')
            add(line,.825,-edge+span/2,.079,.062,span+.088,'b68654')
            for t in range(1,round(span/.2)):
                add(line,.39,-edge+span*t/round(span/.2),.023,.78,.023,'98633f',False)
    if turn:
        # Protect the return edge from the living-room side.
        for z in [-end-.026,-end+2*radius+.026]:
            begin=u+side*(radius+.02)
            for x in [begin+side*(turn*.28-.04)]:
                add(x,.407,z,.058,.814,.058,'875935')
            add(begin+side*(turn*.14+.022),.825,z,turn*.28-.042,.062,.079,'b68654')
            for j in range(1,6):
                add(begin+side*j*(turn*.28-.04)/6,.39,z,.023,.78,.023,'98633f',False)
        # Return around the back of the central landing.
        add(u,.825,-end-.026,2*radius-.04,.062,.079,'b68654')
        add(u+side*(radius+.025),.407,-end-.026,.058,.814,.058,'875935')
        for j in range(-2,3):
            add(u+j*.19,.39,-end-.026,.023,.78,.023,'98633f',False)
    cfg[0][0]+=len(additions)
    header=json.dumps(cfg,separators=(',',':')).encode()
    return struct.pack('<I',len(header))+header+boxes.tobytes()+np.array(additions,dtype='<f4').tobytes()+tail, end

def hedge_ends(faces,origin,rotation):
    from scipy.spatial import ConvexHull
    # The source hedges are open extrusions. Recover the actual end
    # outlines from the clipped triangles, including the rounded shoulders.
    raw=np.array(faces).reshape(-1,10)
    xyz=(raw[:,:3]-origin)@rotation
    for side in [-1,1]:
        cut=np.abs(xyz[:,0]-.89*side)<.003
        if cut.sum()<3:continue
        yz=xyz[cut,1:]
        ring=yz[ConvexHull(yz).vertices]
        tone=raw[cut,6:].mean(0)
        normal=-side*rotation[:,0]
        def polygon(points,shade,offset=0.):
            vv=np.c_[np.full(len(points),side*(.89-offset)),points]@rotation.T+origin
            for i in range(1,len(points)-1):
                tri=vv[[0,i,i+1]]
                if np.cross(tri[2]-tri[0],tri[1]-tri[0])@normal<0:tri=tri[::-1]
                faces.append(np.c_[tri,np.tile(np.r_[normal,tone[:3]*shade,1.],(3,1))])
        polygon(ring,1.)
        rng=np.random.default_rng(42)
        # Small paired leaves inside the clipped outline, clear of the walk.
        lower,upper=ring.min(0),ring.max(0)
        for i in range(46):
            y,z=rng.uniform(lower+.09,upper-.09)
            s=rng.choice([-1.,1.])*.04
            polygon([(y,z),(y+.055,z-.027+s*.5),(y+.102,z+s),
                     (y+.047,z+.027+s*.5)],rng.uniform(.83,1.28),.004+i*.00025)


def approach(data, gate, drop, shrub, profile):
    tri = triangles(data)
    origin, rotation = frame(gate)
    v = (tri[:,:,:3]-origin) @ rotation
    lo, hi = v.min(1), v.max(1)
    nearby = ((lo[:,0]<1.12)&(hi[:,0]>-1.12)&(hi[:,2]>-2.0)&(lo[:,2]<.12)
              &(hi[:,1]>-drop-.42)&(lo[:,1]<.64))
    if not nearby.any():
        return
    if shrub:
        out=[]
        for i in np.flatnonzero(nearby):
            part={0:[np.c_[v[i],tri[i,:,3:]]]}
            subtract(part,-.89,-drop-.51,-2.35,.89,1.6,.15)
            for face in part[0]:
                face=np.array(face)
                face[:,:3]=face[:,:3]@rotation.T+origin
                for j in range(1,len(face)-1):
                    out.append(face[[0,j,j+1]])
        if out and gate[0] in ('13032','13035'):hedge_ends(out,origin,rotation)
        fresh=np.array(out,dtype='<f4').reshape(-1,3,10)
    else:
        # Retain the street edge, grade the whole approach into the lowered sill.
        depth, rise = profile
        mask=(np.abs(v[:,:,0])<1.4)&(v[:,:,2]>-depth+.055)&(v[:,:,2]<.17)
        nearby=mask.any(1)
        if not nearby.any():return
        fresh=tri[nearby].copy()
        height=np.clip((-v[:,:,2]-.12)/(depth-.12),0,1)
        target=origin[1]-drop-.025+height*rise
        fresh[:,:,1][mask[nearby]]=target[nearby][mask[nearby]]
        # A gap between the two patio triangles and kerb was hidden by
        # the shrubs. Extend the outer edge to the inner face of the kerb.
        if gate[0] in ('13032','13035'):
            projected = v[nearby]
            # Finish under the clipped hedge face (0.89 m), not at the
            # narrower edge of the former landing. Keep the curb height.
            side=(projected[:,:,0]>.60)&(projected[:,:,0]<.73)
            fresh[:,:,:3][side]+=(.97-projected[:,:,0][side,None])*rotation[:,0]
            edge = mask[nearby] & (projected[:,:,2]<-1.30)
            extension = np.maximum(0.,projected[:,:,2]+depth)
            fresh[:,:,0][edge]-=extension[edge]*rotation[0,2]
            fresh[:,:,2][edge]-=extension[edge]*rotation[2,2]
        n=np.cross(fresh[:,2,:3]-fresh[:,0,:3],fresh[:,1,:3]-fresh[:,0,:3])
        n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))
        fresh[:,:,3:6]=np.where(n[:,1:2]<0,-n,n)[:,None,:]
    spans=np.flatnonzero(np.diff(np.r_[False,nearby,False])).tolist()
    return spans,[(-1,fresh)] if len(fresh) else []


def build(slug):
    from entry_finish import encode
    work=json.loads((WORK/'owners.json').read_bytes())[slug]
    directory=P/'porch'
    index=json.loads((directory/'index.json').read_bytes())
    records={}
    body=bytearray()
    for plan, payload in chunks(WORK/(slug+'.rooms')):
        k=plan[0]
        gate,row=work['ids'][k]
        drop=float(row[7])
        try:
            data, length = vestibule(plan,payload,gate,drop,round(drop/.17))
        except ValueError as err:
            print(slug, k, err)
            continue
        compressed=zlib.compress(data,7)
        records[k]=[gate[1],float(row[6]),gate[3],gate[4],gate[5],round(length,4),
                    len(body),len(compressed),len(data)]
        body.extend(compressed)
    cuts=[{},{}]
    for source,offset,batches in chunks(WORK/(slug+'.raw')):
        k,label=work[source][offset]
        if not k:
            for key, (gate, row) in work['ids'].items():
                if key not in records or not batches[0][0]:
                    continue
                result=approach(batches[0],gate,float(row[7]),label=='Shrubs', APPROACH[slug][key])
                if result:
                    assert (source,int(offset)) not in cuts[0]
                    cuts[0][source,int(offset)]=result
            continue
        if k not in records:
            continue
        gate,row=work['ids'][k]
        for dest,data in zip(cuts,batches):
            if data and data[0]:
                patch=patch_shell(data,gate,float(row[7]),label)
                if patch:
                    dest[source,int(offset)]=patch
    print(slug,len(records),'rooms',len(cuts[0]),'wall records')
    if records.keys() != APPROACH[slug].keys() or not cuts[0]:
        raise ValueError(f"Incomplete entry bake for {slug}")
    for ext,patch in zip(['.cuts','.trim'],cuts):
        (directory/(slug+ext)).write_bytes(encode([],patch))
    (directory/(slug+'.rooms')).write_bytes(body)
    index[slug]=records
    (directory/'index.json').write_bytes((json.dumps(index,sort_keys=True,indent=1)+'\n').encode())


if __name__ == '__main__':
    if sys.argv[1]=='bake':
        for slug in sys.argv[2:]:
            build(slug)
    else:
        requests(sys.argv[1:])
