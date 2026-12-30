"""Fit three temple decks to the indoor anchors. Open the circular library's solid band.
Run with the existing entries/crane.bin and source houses streams in place.
"""
from pathlib import Path
import json
import numpy as np
import entry
from entry_audit import decode
from entry_finish import encode

ROOT=entry.ROOT/'game'
PLACES=ROOT/'terrain/places'

def replace(path,blob):
    tmp=path.with_suffix('.part')
    tmp.write_bytes(blob)
    tmp.replace(path)

def timber(origin,basis,center,size,color):
    rgb=np.array([int(color[i:i+2],16)/255 for i in (0,2,4)]+[1.])
    out=[]
    for k in range(3):
        for side in (-1,1):
            normal=basis[k]*side
            vs=[]
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=np.roll([side,a,b*side],k)*np.array(size)/2+center
                vs.append(np.r_[p@basis+origin,normal,rgb])
            out.extend([[vs[0],vs[1],vs[2]],[vs[0],vs[2],vs[3]]])
    return np.asarray(out,dtype='<f4')

def temples():
    src=PLACES/'entries/crane.bin'
    gates,patches=decode(src,True)
    lookup={q[0]:i for i,q in enumerate(gates)}
    folder=ROOT/'town/crane'
    for i,stream in enumerate(entry.places.read_json(folder/'houses.json')['streams']):
        path=folder/f'houses{i:02d}.bin'
        with path.open('rb') as f:
            for label,owner in stream:
                token=path.relative_to(ROOT).as_posix(),f.tell()
                ref=str(owner)
                if ref not in ('218','219','220'):
                    for _ in range(4):entry.places.read(f,False)
                    continue
                xyz,norm,tint=(entry.places.read(f) for _ in range(3))
                assert not entry.places.read(f,False)
                batch=np.column_stack((xyz.reshape(-1,3),norm.reshape(-1,3),tint.reshape(-1,4))).reshape(-1,3,10)
                # The legacy temple stood on a 57 cm plinth above the
                # surveyed floor. Move the full pavilion, not its doorway alone.
                batch[:,:,1]-=.57
                original=len(batch)
                idx=lookup[ref]
                _,x,y,z,c,s,w,h,_=gates[idx][:9]
                origin=np.array([x,y,z])
                basis=np.array([[c,0,s],[0,1,0],[s,0,-c]])
                # 218's sill crosses the opening. Translate the whole window
                # including its glazing and muntins without changing its size.
                if ref=='218' and label in ('Walls','Windows'):
                    win=batch[1896:1944] if label=='Walls' else batch[30:32]
                    u=(win[:,:,:3]-origin)@basis[0]
                    assert .59<u.min()<.8 and 2.7<u.max()<2.92
                    win[:,:,:3]+=.81*basis[0]
                if label=='Timber':
                    # Legacy fixed door, panels and pulls. Keep the lintel
                    # centered on the mapped door and keep the stone steps.
                    assert np.array_equal(np.rint(batch[[0,12,36],0,6:9]*255),
                                          [[48,51,71],[57,64,90],[57,64,90]])
                    batch=batch[60:]
                    if ref=='218':
                        batch[:12,:,:3]+=1.11*basis[0]
                extra=[(-1,batch)]
                if label=='Walls':
                    # A solid plaster facade still sealed the opening 80 cm
                    # beyond the moving door. Split only its front two faces.
                    face=batch[22:24]
                    old=face[:,:,:3].astype(float)
                    u=(old-origin)@basis[0]
                    assert np.allclose((old-origin)@basis[2],-.8,atol=.004)
                    assert u.min()<-4 and u.max()>4 and abs(old[:,:,1].min()-y)<.005
                    half=w/2+.045
                    parts=[]
                    for left,right in [(None,-half),(half,None),(-half,half)]:
                        piece=face.copy()
                        edge=np.where(u>0,right if right is not None else u,
                                      left if left is not None else u)
                        piece[:,:,:3]=old+(edge-u)[:,:,None]*basis[0]
                        if left is not None and right is not None:
                            piece[:,:,1]=np.maximum(piece[:,:,1],y+h+.045)
                        parts.append(piece)
                    def panel(u,a,v,b,d,e,color):
                        return timber(origin,basis,(u,a,v),(b,d,e),color)
                    for sign in (-1,1):
                        parts.append(panel(sign*half,h/2,-.49,.105,h,.81,'39405a'))
                    parts.append(panel(0,h+.066,-.49,w+.19,.15,.81,'39405a'))
                    extra=[(-1,np.concatenate([batch[:22],*parts,batch[24:]]))]
                    leaf=[panel(0,h/2,0,w-.058,h-.036,.067,'bc4435')]
                    for u in [-.44,-.22,0,.22,.44]:
                        leaf.append(panel(w*u,h/2,-.039,.048,h-.044,.035,'70392b'))
                    for a in [.08,.82,h-.08]:
                        leaf.append(panel(0,a,-.04,w-.048,.088,.045,'70392b'))
                    extra.append((idx,np.concatenate(leaf)))
                patches[token]=([0,original],extra)
    blob=encode(gates,patches)
    replace(src,blob)
    ledger=src.with_name('ledger.json')
    meta=entry.places.read_json(ledger)
    next(row for row in meta if row[0]=='crane')[3]=len(blob)
    replace(ledger,(json.dumps(meta,indent=1)+'\n').encode())

def library():
    info=entry.places.read_json(ROOT/'wheat/village.json')
    x,y,z,angle=info['entries']['2244'][0][:4]
    c,s=np.cos(angle),np.sin(angle)
    patches={}
    with (ROOT/'wheat/homes.bin').open('rb') as f:
        entry.places.read(f,False)
        for label,_ in info['homes']:
            offset=f.tell()
            if label not in ['Walls#2244','Walls#2243','Windows#2243']:
                for _ in range(3):entry.places.read(f,False)
                continue
            xyz,norm,tint=(entry.places.read(f)for _ in range(3))
            batch=np.column_stack((xyz.reshape(-1,3),norm.reshape(-1,3),tint.reshape(-1,4))).reshape(-1,3,10)
            u=(batch[:,:,0]-x)*c+(batch[:,:,2]-z)*s
            v=(batch[:,:,0]-x)*s-(batch[:,:,2]-z)*c
            if label=='Walls#2244':
                # The 48-sided cylinder's horizontal end caps filled the
                # reading room at head height. Keep only the outer belt.
                take=(abs(batch[:,:,1]-y-1.524).max(1)<.031)&(np.ptp(batch[:,:,1],axis=1)<.001)
                assert take.any()
                extra=[]
            else:
                # Recess only the rear window trim / wall skin of the
                # adjacent building, retaining its glazing and solid back.
                delta=np.clip((v+.85)*.53,0,.25)
                take=(delta>.001).any(1)
                batch[:,:,0]-=s*delta
                batch[:,:,2]+=c*delta
                extra=[(-1,batch[take])]
            if take.any():
                spans=np.flatnonzero(np.diff(np.r_[0,take,0])).tolist()
                patches['wheat/homes.bin',offset]=(spans,extra)
    replace(PLACES/'library.bin',encode([],patches))

def platform():
    # This is an open waiting shelter. The original central "leaf" was
    # part of its load-bearing post, not a movable panel. Use the bay to
    # its right and retain the entire post for shelter_grade to translate.
    src=PLACES/'entries/sheaves.bin'
    gates,patches=decode(src,True)
    idx=next(i for i,r in enumerate(gates) if r[0]=='402')
    q=gates[idx]
    q[1]=round(23077.6+q[4],4)
    q[3]=round(14402.1+q[5],4)
    q[2]=29.45
    q[6]=1.4
    q[8]=0
    for token,(_,parts) in list(patches.items()):
        if any(n==idx for n,_ in parts):
            assert all(n<0 or n==idx for n,_ in parts)
            del patches[token]
    blob=encode(gates,patches)
    replace(src,blob)
    ledger=src.with_name('ledger.json')
    meta=entry.places.read_json(ledger)
    row=next(a for a in meta if a[0]=='sheaves')
    row[2]=len({n for _,parts in patches.values()for n,_ in parts if n>=0})
    row[3]=len(blob)
    replace(ledger,(json.dumps(meta,indent=1)+'\n').encode())

if __name__=='__main__':
    library()
    temples()
    platform()
    print(entry.verify(entry.out))
