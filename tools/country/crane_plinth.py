"""Clear double floor caps in the Crane drum hall, well and bell pavilion."""
import json

import numpy as np

from sheaves_plinth import BANKS, coping, decode, encode, entry

TOWN = BANKS.parents[2]/'town/crane'


def bell(xyz,norm,tint):
    # Lower only the buried foundation and extend the four dressed post
    # sockets to the surveyed floor. Roof, columns, bell and furniture stay.
    height = xyz[2,0,1]
    assert abs(height-20.04)<.001
    data = np.concatenate([xyz,norm,tint], axis=2)
    mask = abs(xyz[:,:,1]-height)<.001
    assert mask.sum()==90
    chosen = mask.any(axis=1)
    delta = np.where(np.arange(len(data))[:,None]<12,.260,.245)
    data[:,:,1] -= mask*delta
    spans = np.flatnonzero(np.diff(np.r_[0,chosen,0])).tolist()
    return spans, [(-1,data[chosen])]


def main():
    src=BANKS/'crane.bin'
    catalog,patches=decode(src,True)
    fixed=set()
    for i,stream in enumerate(entry.places.read_json(TOWN/'houses.json')['streams']):
        path=TOWN/f'houses{i:02d}.bin'
        with path.open('rb') as handle:
            for label,owner in stream:
                key=str(owner)
                token=path.relative_to(TOWN.parents[1]).as_posix(),handle.tell()
                if label!='Walls' or key not in ('214','13385','16562'):
                    for _ in range(4):entry.places.read(handle,False)
                    continue
                xyz,norm,tint,end=(entry.places.read(handle) for _ in range(4))
                assert not end.size
                raw=xyz.reshape(-1,3,3),norm.reshape(-1,3,3),tint.reshape(-1,3,4)
                if key=='16562':
                    assert token not in patches or all(tag<0 for tag,_ in patches[token][1])
                    patches[token]=bell(*raw)
                else:
                    patches[token]=coping(*raw,patches[token],paired=True)
                fixed.add(key)
    assert len(fixed)==3
    data=encode(catalog,patches)
    if src.read_bytes()==data:
        print('Crane bases already fitted')
        return
    tmp=src.with_suffix('.part')
    tmp.write_bytes(data)
    tmp.replace(src)
    ledger=BANKS/'ledger.json'
    meta=json.loads(ledger.read_bytes())
    next(row for row in meta if row[0]=='crane')[3]=len(data)
    ledger.write_bytes((json.dumps(meta,indent=1)+'\n').encode())
    print(len(fixed),'plinths',len(data),'bytes')


if __name__=='__main__':
    main()
