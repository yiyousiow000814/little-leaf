"""Prepare bounded static collision batches from the exact world atlas, without rendering.
python tools/country/doorway_walk.py TEMP [district ...]
The Godot runner reads the derived geometry, live interior, furniture and ground files.
"""
import argparse
import collections
import json
import math
import struct
import sys
import zlib
from pathlib import Path
import numpy as np

GAME = Path(__file__).resolve().parents[2]/'game'
PLACES = GAME/'terrain/places'
TERRACES = json.loads((GAME/'terrain/terraces/fence.json').read_bytes())
# Same post-bake street and yard corrections as the world scene.
if Path(__file__).with_name('entry_street.py').is_file():
    import entry_street
else:
    entry_street=None
if Path(__file__).with_name('entry_yard.py').is_file():
    import entry_yard
else:
    entry_yard=None
if Path(__file__).with_name('entry_cars.py').is_file():
    import entry_cars
else:
    entry_cars=None
if Path(__file__).with_name('entry_passage.py').is_file():
    import entry_passage
else:
    entry_passage=None
CAPE = GAME/'terrain/cape'


def header(fp):
    return json.loads(fp.read(struct.unpack('<I',fp.read(4))[0]))


def packet(fp):
    n,m=struct.unpack('<II',fp.read(8))
    data=zlib.decompress(fp.read(m))
    assert len(data)==n
    return data


def apply(v, patches, source, offset):
    """Equivalent to entries.gd/patch, skipping surfaces tagged as moving."""
    bank,start,tables=patches
    pos=tables.get(source,{}).get(offset)
    if pos is None:return v
    if pos<0:return b''
    bank.seek(start+pos)
    p=packet(bank)
    n=struct.unpack_from('<I',p)[0]
    fields=np.frombuffer(p,'<i4',n,4).tolist()
    m=fields.index(-2)
    cur=n*4+4
    output=[]
    last=0
    for i in range(m+1,n,2):
        output.append(v[last:fields[i]*36])
        last=fields[i+1]*36
    assert last<=len(v)
    output.append(v[last:])
    for i in range(0,m,2):
        size=fields[i+1]
        if fields[i]<0:output.append(p[cur:cur+36*size])
        cur+=120*size
    assert cur==len(p)
    return b''.join(output)


def entrances(slug):
    name=PLACES/'entries'/(slug+'.bin')
    patches=None
    if name.exists():
        f=name.open('rb')
        rows,table=header(f)
        lookup={k:dict(zip(v[::2],v[1::2])) for k,v in table.items()}
        return rows,(f,f.tell(),lookup)
    if slug=='cape':
        rows=json.loads((CAPE/'index.json').read_bytes())['doors']
    else:
        rows=json.loads((GAME/'wheat'/('' if slug=='wheat' else slug)/'village.json').read_bytes())['entries']
        if slug=='wheat':
            f=(PLACES/'library.bin').open('rb')
            _,table=header(f)
            patches=f,f.tell(),{k:dict(zip(v[::2],v[1::2])) for k,v in table.items()}
    return [[key,x,y,z,math.cos(a),math.sin(a),w,h,0] for key,ds in rows.items()
            for x,y,z,a,w,h,*rest in ds],patches


def sources(slug,paths,atlas,regions,patches,*,exclude_traffic=False):
    if slug=='cape':
        streams=json.loads((CAPE/'index.json').read_bytes())['streams']
        with (CAPE/'shells.bin').open('rb') as f:
            for pos,groups,_ in streams.values():
                f.seek(pos)
                for _,n in groups:
                    yield 'shell',packet(f)
                    packet(f)
                    packet(f)
        return
    lift_entries={}
    if slug=='star':
        with (PLACES/'star_lift.bin').open('rb') as lift:
            for k,span in header(lift).items():
                if len(span)==4:lift_entries[f'town/star/houses{span[3]:02}.bin',int(k)]=span
    records=collections.defaultdict(list)
    for row in regions[slug][4]:
        if row[6]==3:continue
        atlas.seek(row[7]+row[8])
        for k,pos,mat,count in struct.iter_unpack('<4i',atlas.read(row[9]*16)):
            records[k].append((pos,count,row[6]))
    for k in records:
        file,size=paths[k]
        if exclude_traffic and 'town_traffic' in file:
            continue  # The top of a parked vehicle is not a walking surface.
        assert (GAME/file).stat().st_size==size,file
        with (GAME/file).open('rb') as f:
            for pos,n,kind in sorted(records[k]):
                f.seek(pos)
                v=packet(f)
                assert len(v)==n*36
                if patches:v=apply(v,patches,file,pos)
                if kind==0 and slug in ('fishnet','resin'):
                    import tower_approach
                    v=tower_approach.adjust(file,pos,v)
                if kind==0 and slug in ('crane','sheaves'):
                    import extra_doors
                    v=extra_doors.vertices(file,pos,v)
                if (file,pos) in lift_entries:
                    with (PLACES/'star_lift.bin').open('rb') as lift:
                        info=header(lift)[str(pos)]
                        lift.seek(info[0],1)
                        v=packet(lift)[:info[1]*36]
                if (kind==1 or (kind==2 and 'town_traffic' in file)) and entry_street:
                    v=entry_street.patch(file,pos,v)
                if kind in (0,1) and slug=='star':
                    import star_sills
                    v=star_sills.patch(file,pos,v)
                if kind==2 and entry_yard:v=entry_yard.patch(file,pos,v)
                if kind==2 and 'town_traffic' in file and entry_cars:
                    v=entry_cars.patch(file,pos,v)
                if kind==2 and entry_passage:
                    v=entry_passage.patch(file,pos,v)
                if kind==2 and file=='town/star/fixtures00.bin':
                    import star_roof_tanks
                    v=star_roof_tanks.patch(file,pos,v)
                if kind in (0,2) and slug in ('crane','canopy','kasa','leaf','wheat'):
                    import entry_corridor
                    v=entry_corridor.patch(file,pos,v)
                strips=TERRACES.get(file,{}).get(str(pos))
                if strips:
                    count,spans=strips
                    assert len(v)==count*36,(file,pos,len(v),count)
                    v=b''.join(v[a*36:b*36] for a,b in zip(spans[::2],spans[1::2]))
                if v:yield ['shell','street','yard'][kind],v


def filter_faces(fp,label,blocks,gate):
    # A summed-area table over metre cells. Accept every triangle whose
    # bounding rectangle touches any walking corridor, including long roads.
    v=np.frombuffer(b''.join(blocks),'<f4').reshape(-1,3,3)
    u0,v0,counts=gate
    def span(i,base,n):
        a=v[:,0,i];b=v[:,1,i];c=v[:,2,i]
        return (np.clip(np.floor(np.minimum(np.minimum(a,b),c)).astype(np.int32)-base,0,n-1),
                np.clip(np.floor(np.maximum(np.maximum(a,b),c)).astype(np.int32)-base+1,0,n-1))
    x,X=span(0,u0,counts.shape[1])
    z,Z=span(2,v0,counts.shape[0])
    keep=(counts[Z,X]-counts[z,X]-counts[Z,x]+counts[z,x])>0
    blob=v[keep].tobytes()
    if blob:
        fp.write(struct.pack('<II',('shell','street','yard').index(label),len(blob)))
        fp.write(blob)


def make(slug,output,paths,atlas,regions,design):
    with (GAME/'town/interior_data'/(slug+'.bin')).open('rb') as f:
        plans=header(f)
    ids={row[0] for row in plans}
    if slug=='crane':ids.discard('13732')
    rows,patches=entrances(slug)
    rows=[r[:8] for r in rows if r[0] in ids]
    missing=sorted(ids-{r[0] for r in rows})
    if Path(__file__).with_name('extra_doors.py').is_file():
        import extra_doors
        rows=extra_doors.patch(slug,rows,missing)
    # No fabricated door. A marker flags the front-centre transect at an
    # open shelter, high tower or plan without an identified ground entrance.
    for plan in plans:
        key=plan[0]
        if key not in missing:continue
        role='open'
        if (slug,key) in [('fishnet','2119'),('resin','2121')]:role='high'
        if (slug,key) in [('onsen','16619'),('kasa','2409'),('star','1330702')]:role='unlocated'
        rows.append([key,*plan[1:6],plan[7],0,role])
    if slug=='cape' and design:
        homes=json.loads((design/'城外/房子/南角/房子/南角.json').read_bytes())
        forecourt={str(h['编号']):h['外观'] for h in homes}
        seen=set()
        for gate in rows:
            key=gate[0]
            if key in seen:continue
            seen.add(key)
            ext=forecourt.get(key,{})
            if '玻璃门廊' in ext:
                side=ext['玻璃门廊']['门']
                outer=side['在']+(.68 if side['面']=='E' else -.68)
                gate.extend(['porch',outer-ext['门'][0]['中'],side['中']])
    missing=[]
    xs=[round(r[1]) for r in rows]
    zs=[round(r[3]) for r in rows]
    if slug=='crane':
        # Start on the city lane across the west shelf of building 217.
        for key,x,y,z,c,s,*_ in rows:
            if key=='217' and s<0:
                for u in (-7.5,-4):
                    xs.append(round(x+c*u-2*s))
                    zs.append(round(z+s*u+2*c))
    if slug=='star':
        # Include the entire station walk to the two shafts, not just its front gate.
        for u in [28,32]:
            for v in range(0,21,4):
                xs.append(25732+v)
                zs.append(10350+u)
    if slug=='onsen':
        for key,x,y,z,c,s,*_ in rows:
            if key not in ('13746','2381'):continue
            points=[(-4.25,v) for v in range(-1,21,2)] if key=='13746' else [(-8.55,-.81)]
            for u,v in points+[(-4,-.81)]:
                xs.append(round(x+c*u+s*v))
                zs.append(round(z+s*u-c*v))
    pad=14 if slug in ('fishnet','resin') else 5
    u0,v0=min(xs)-pad,min(zs)-pad
    grid=np.zeros((max(zs)-v0+pad+2,max(xs)-u0+pad+2),np.int32)
    for x,z in zip(xs,zs):
        grid[z-v0-3:z-v0+6,x-u0-3:x-u0+6]=1
    # The approach flights extend beyond the usual doorway transect.
    for key,x,y,z,*_ in rows:
        if (slug,key) in [('fishnet','2119'),('resin','2121')]:
            a,b=round(x)-u0,round(z)-v0
            grid[max(0,b-12):b+13,max(0,a-12):a+13]=1
    gate=u0,v0,grid.cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)
    tmp=output/(slug+'.tmp')
    with tmp.open('wb') as fp:
        data=json.dumps([rows,missing],separators=(',',':')).encode()
        fp.write(struct.pack('<I',len(data)))
        fp.write(data)
        blocks=collections.defaultdict(list)
        sizes=collections.Counter()
        for label,vertices in sources(slug,paths,atlas,regions,patches):
            blocks[label].append(vertices)
            sizes[label]+=len(vertices)
            if sizes[label]>=1_800_000:
                filter_faces(fp,label,blocks[label],gate)
                blocks[label].clear()
                sizes[label]=0
        for label,parts in blocks.items():
            if parts:filter_faces(fp,label,parts,gate)
    print(slug,len(ids),len(rows),len(missing),tmp.stat().st_size,flush=True)
    tmp.replace(output/(slug+'.geo'))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('regions',nargs='*')
    parser.add_argument('--design',type=Path,help='Root containing 城外 (for Cape side entrances)')
    args=parser.parse_args()
    out=args.folder
    out.mkdir(parents=True,exist_ok=True)
    with (PLACES/'index.bin').open('rb') as fp:paths,regions=json.loads(packet(fp))
    # Rural outland dwellings use a different entrance/stream catalogue.
    districts=sorted((p for p in (GAME/'town/interior_data').glob('*.bin')
                      if p.stem in regions or p.stem=='cape'),key=lambda p:p.stat().st_size)
    with (PLACES/'atlas.bin').open('rb') as atlas:
        for slug in args.regions or [p.stem for p in districts]:
            make(slug,out,paths,atlas,regions,args.design)


if __name__=='__main__':main()
