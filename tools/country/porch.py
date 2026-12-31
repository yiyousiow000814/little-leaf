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

def patch_shell(data, gate, drop):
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
    cut = ((lo[:,0] < w+.012) & (hi[:,0] > -w-.012) & (lo[:,1] < .035)
           & (hi[:,1] > -drop-.1) & (lo[:,2] < .54) & (hi[:,2] > -.18))
    if not (porch | cut).any():
        return None
    remove = porch | cut
    spans = np.flatnonzero(np.diff(np.r_[False,remove,False])).tolist()
    output = []
    for i in np.flatnonzero(cut & ~porch):
        parts={0:[np.c_[v[i],tri[i,:,3:]]]}
        subtract(parts,-w-.012,-drop-.12,-.18,w+.012,.035,.54)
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
        add(u+sign*(w+.034),-drop*.5,-.151,.068,drop+.01,.506,'734730',False)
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
    # A recessed transom closes the old high opening, without z-fighting the original frame.
    height = gate[7]-drop
    add(u,height+drop*.5,-.164,2*w+.04,drop+.084,.062,'485d5d',False)
    add(u,height+.032,-.096,2*w+.05,.085,.116,'754936',False)
    for x in [-.42,.42]:
        add(u+w*x,height+drop*.5,-.116,.032,drop,.041,'80563c',False)
    cfg[0][0]+=len(additions)
    header=json.dumps(cfg,separators=(',',':')).encode()
    return struct.pack('<I',len(header))+header+boxes.tobytes()+np.array(additions,dtype='<f4').tobytes()+tail, end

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
                patch=patch_shell(data,gate,float(row[7]))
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
