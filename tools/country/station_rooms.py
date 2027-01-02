"""Trim only #740's station showrooms from Leaf's active room stream.

Run at the repository root. Supply #740's twelve.json as the first argument.
The first twelve shops come from Park (including landing corrections). The
western extension is supplied directly by Leaf. Its trimmed floor retains
the survey edge, so subsequent runs leave the already cropped rooms intact.
"""
import json
from pathlib import Path
import sys
import struct
import zlib
import numpy as np

town=Path('game/town')
path=town/'interior_data/leaf.bin'
street=json.loads((town/'station/street.json').read_bytes())
heights={str(h['编号']):h['地板海拔']for h in street['房子']}
designs={str(h['编号']):h for h in json.loads(Path(sys.argv[1]).read_bytes())}
assert len(heights) in (12,27) and heights.keys()==designs.keys()

def bank(p):
    with p.open('rb') as f:
        size=struct.unpack('<I',f.read(4))[0]
        return json.loads(f.read(size)),f.read()

def packed(meta,data):
    h=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
    return struct.pack('<I',len(h))+h+data

def read_survey(p):
    end=struct.unpack_from('<I',p)[0]+4
    config=json.loads(p[4:end])
    rows=np.frombuffer(p[end:],'<f4').reshape(-1,20)
    assert sum(config[0])==len(rows)
    return config,np.split(rows,np.cumsum(config[0])[:-1])

def crop(payload,h):
    config,batches=read_survey(payload)
    floor=h['里面'][0]
    x0,_,x1,rear=floor['房间'][0]['范围']
    assert abs(floor['内门'][0]['在']-rear-.06)<.001
    assert x0==-x1
    # goods.py seats the new lining ten centimetres before the partition.
    cut=rear-.1
    remap={}
    output=[]
    for kind,batch in enumerate(batches):
        keep=[]
        for j,r in enumerate(batch):
            dist=-r[11]
            if kind==0 and j<(2 if h['层数']==1 else 5):
                assert r[10]>0 and (j==0 or abs(r[7]-3.0065)<.001)
                end=dist+r[10]*.5
                if end<=cut:continue
                if dist-r[10]*.5<cut:
                    r=r.copy()
                    r[10]=end-cut
                    r[11]=-(end+cut)*.5
            elif r[7]<3.03 and dist<rear-.0001:
                assert kind!=2 and [kind,j] not in config[1],(h['编号'],kind,j)
                continue
            remap[kind,j]=len(keep)
            keep.append(r)
        output.append(np.asarray(keep,dtype='<f4').reshape(-1,20))
    config[0]=[len(q) for q in output]
    for pair in config[1]:
        if len(pair)==2:pair[1]=remap[tuple(pair)]
    config[2]=[p for p in config[2] if p[1]>3.03 or -p[2]>=rear]
    assert abs(output[0][0,11]+output[0][0,10]*.5+cut)<.0001
    assert [0,0]in config[1]
    assert len(config[3])>=len(floor['内门'])
    assert np.isfinite(np.concatenate(output)).all()
    return packed(config,b''.join(q.tobytes()for q in output))

index,raw=bank(path)
survey,park=bank(Path('game/terrain/rooms/decor/park.bin'))
out=bytearray()
total=0
for rec in index:
    k=rec[0]
    offset,n=rec[8:10]
    block=raw[offset:offset+n]
    if k in designs:
        h=designs[k]
        assert rec[11]==h['层数']
        assert rec[1:4:2]==h['位置']['门面正中']
        if k in survey['plans']:
            i,size,length=survey['plans'][k]['payload']
            source=zlib.decompress(park[i:i+size])
            assert len(source)==length
            payload=crop(source,h)
        else:
            source=zlib.decompress(block)
            assert len(source)==rec[10]
            _,rows=read_survey(source)
            slab=rows[0][0]
            start=-slab[11]-slab[10]*.5
            edge=h['里面'][0]['房间'][0]['范围'][3]-.1
            assert start<.1 or abs(start-edge)<.0001,(k,start,edge)
            payload=crop(source,h) if start<.1 else source
        block=zlib.compress(payload,4)
        rec[2]=heights[k]
        rec[9:11]=len(block),len(payload)
        old,_=read_survey(source)
        new,_=read_survey(payload)
        removed=sum(old[0])-sum(new[0])
        assert len(old[1])==len(new[1]) and old[3]==new[3]
        print(k,rec[2],rec[11],len(new[1]),removed)
        total+=removed
    rec[8]=len(out)
    out.extend(block)
print('Trimmed',total)
dest=path if '--apply'in sys.argv else Path(sys.argv[2])
tmp=dest.with_suffix('.rooms-tmp')
tmp.write_bytes(packed(index,out))
tmp.replace(dest)
