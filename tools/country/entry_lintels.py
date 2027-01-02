"""Fit the inner lintel above the first rising tread, and continue two
recessed shop openings through the rear layer of their exterior wall."""
from entry_arch import replace,PLACES
from entry_audit import decode
from entry_finish import encode
import ctypes,sys,json
from pathlib import Path
import entry
import numpy as np

def revise(folder,zone,ref,lib):
    src=folder/(zone+'.bin')
    gates,patches=decode(src,True)
    gate=next(q for q in gates if q[0]==ref)
    x,y,z,c,s,w,h=gate[1:8]
    village=entry.base/zone
    for i,stream in enumerate(entry.places.read_json(village/'houses.json')['streams']):
        path=village/f'houses{i:02d}.bin'
        with path.open('rb')as fp:
            for mat,owner in stream:
                token=path.relative_to(entry.ROOT/'game').as_posix(),fp.tell()
                xyz,norm,tint=(entry.places.read(fp)for _ in range(3))
                assert not entry.places.read(fp,False)
                if str(owner)!=ref:continue
                raw=np.column_stack([xyz.reshape(-1,3),norm.reshape(-1,3),tint.reshape(-1,4)]).reshape(-1,3,10)
                spans,parts=patches.get(token,([],[]))
                skip=np.zeros(len(raw),bool)
                for a,b in zip(spans[::2],spans[1::2]):skip[a:b]=True
                original=np.flatnonzero(~skip)
                static=np.concatenate([raw[original]]+[tri for n,tri in parts if n<0])
                leaves=[(n,tri)for n,tri in parts if n>=0]
                if zone in ('fishnet','bamboo'):
                    frame=np.array([x,y+.023,z,c,s,w,2.225,.816,1.24],'<f8')
                    cut=np.zeros(len(static),'<i4')
                    buf=np.empty((65000,3,10),'<f4')
                    tags=np.empty(len(buf),'<i4')
                    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
                    pos,nrm,col=(np.ascontiguousarray(a)for a in(static[:,:,:3],static[:,:,3:6],static[:,:,6:]))
                    n=lib.clip(len(pos),ptr(pos),ptr(nrm),ptr(col),1,ptr(frame),ptr(cut),len(buf),ptr(buf),ptr(tags))
                    assert n>=0
                    if not n:continue
                    changed=cut!=0
                    extra=buf[:n][tags[:n]==0]
                else:
                    if mat!='Timber':continue
                    u=(static[:,:,0]-x)*c+(static[:,:,2]-z)*s
                    d=(static[:,:,0]-x)*s-(static[:,:,2]-z)*c
                    height=static[:,:,1]-y
                    mask=(abs(u)<.515)&(d>.37)&(d<.475)&(height>1.736)&(height<1.87)
                    changed=mask.any(1)
                    if not changed.any():continue
                    static[:,:,1][mask]+=.11
                    extra=static[changed]
                skip[original[changed[:len(original)]]]=True
                rest=static[len(original):][~changed[len(original):]]
                replacement=np.concatenate([rest,extra])
                if len(replacement):leaves.append((-1,replacement))
                patches[token]=np.flatnonzero(np.diff(np.r_[0,skip,0])).tolist(),leaves
    blob=encode(gates,patches)
    replace(entry.out/src.name,blob)
    return len(blob)

if __name__=='__main__':
    folder=Path(sys.argv[1])
    lib=ctypes.CDLL(sys.argv[2])
    path=entry.out/'ledger.json'
    records=entry.places.read_json(path)
    for zone,key in [('plum','2466'),('lantern','2460'),('sandpost','2472'),('fishnet','11534'),('bamboo','13006')]:
        next(row for row in records if row[0]==zone)[3]=revise(folder,zone,key,lib)
    replace(path,(json.dumps(records,indent=1)+'\n').encode())
    print(entry.verify(entry.out))
