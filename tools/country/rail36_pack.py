"""Combine #740 Maple, depot and catenary data in one small override archive."""
from pathlib import Path
import json, struct, subprocess, zlib
import numpy as np
import maple38
import depot_rail
from rail36_arms import adjust

ROOT=maple38.TER/'rails'

def raw(row):
    _,_,_,bank,offset,n,length=row
    with (ROOT/f'line_{bank:02d}.bin').open('rb') as f:
        f.seek(offset)
        a=zlib.decompress(f.read(n))
        assert len(a)==length
        return a

def pack(wires=True):
    index=json.loads((ROOT/'lines.json').read_bytes())
    base=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
                        '72004d762:game/terrain/rails/lines.json']))
    assert len(index)==len(base)
    for i,row in enumerate(index):
        if row[3]==2:
            assert base[i][:3]==row[:3]
            index[i]=base[i]
    changes=maple38.rails(index)
    yards=depot_rail.bake(index)
    assert not set(changes).intersection(yards)
    changes.update(yards)
    lowered=[]
    if wires:
        from rail36_wire import lower
        for i,row in enumerate(index):
            data=changes[i] if i in changes else raw(row)
            sizes=list(struct.unpack_from('<6I',data))
            if not sizes[5]:continue
            rods=np.frombuffer(data[-sizes[5]:],dtype='<f').reshape(-1,16)
            out=lower(i,np.array(row[:3]),rods.copy())
            out=adjust(i,np.array(row[:3]),out)
            if np.array_equal(rods,out):continue
            changed=np.asarray(out,dtype='<f')
            assert changed.ndim==2 and changed.shape[1]==16 and np.isfinite(changed).all()
            sizes[5]=changed.nbytes
            changes[i]=struct.pack('<6I',*sizes)+data[24:24+sum(sizes[:5])]+changed.tobytes()
            lowered.append(i)
    out=bytearray()
    for i,data in sorted(changes.items()):
        assert len(data)==24+sum(struct.unpack_from('<6I',data))
        zipped=zlib.compress(data,6)
        index[i][3:]=[2,len(out),len(zipped),len(data)]
        out+=zipped
    # Do not truncate the active pack if a viewer still holds a read lock.
    for name,payload in [('line_02.bin',out),('lines.json',json.dumps(index,separators=(',',':')).encode())]:
        path=ROOT/name
        if not path.exists() or path.read_bytes()!=payload:
            temp=path.with_suffix('.pending')
            temp.write_bytes(payload)
            temp.replace(path)
    for i,data in changes.items():assert raw(index[i])==data
    print('Maple',sorted(maple38.PAGES),'Depots',sorted(yards),'Wires',lowered,'Total',len(changes),'pages')

if __name__=='__main__':pack()
