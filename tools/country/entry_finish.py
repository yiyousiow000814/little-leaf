"""Resolve approach conflicts in the exact source overlays, retaining source UV tints and all untouched triangles."""
import sys,ctypes,json,zlib,struct
from collections import defaultdict
from pathlib import Path
import numpy as np
import entry as e
import entry_audit as audit


def revise(group,raw,existing,catalog,lib,slug,key):
    old,parts=existing
    skip=np.zeros(len(raw),bool)
    for i,j in zip(old[::2],old[1::2]):
        skip[i:j]=True
    keep=np.flatnonzero(~skip)
    static=np.concatenate([raw[keep]]+[p for i,p in parts if i<0])
    motion=[(i,p) for i,p in parts if i>=0]
    if slug=='antler' and len(group)==1 and catalog[next(iter(group))][0] in ('14970','14975'):
        # Compress only the overlong turf skirts of the two paper shops.
        # Both shed fronts and the shop walls stay at their plan positions.
        _,x,y,z,c,s=catalog[next(iter(group))][:6]
        depth=(static[:,:,0]-x)*s-(static[:,:,2]-z)*c
        shrink=np.maximum(0,depth+6.)*.65
        changed=(shrink>.001).any(axis=1)
        static[:,:,0]-=s*shrink
        static[:,:,2]+=c*shrink
        skip[keep[changed[:len(keep)]]]=True
        changed[len(keep):]=True
        spans=np.flatnonzero(np.diff(np.r_[0,skip.astype(int),0])).tolist()
        return spans,motion+[(-1,static[changed])]
    opening_panels=slug in ('kasa','onsen') and key in ('Timber','Linen') and all(catalog[idx][8] for idx in group)
    openings=[]
    for idx in sorted(group):
        _,x,y,z,c,s,w,h=catalog[idx][:8]
        # Leave a low sill and trim along the existing plane. Upper awnings
        # and notices are raised instead of being punched through.
        width=min(1.05,max(.72,w-.14))
        openings.append([x,y,z,c,s,w,h,-1.34,1.01] if opening_panels else [x,y+.043,z,c,s,width,1.93,-1.34,1.01])
    frames=np.array(openings,'<f8')
    cut=np.zeros(len(static),'<i4')
    cuts=np.empty((64000,3,10),'<f4')
    tags=np.empty(len(cuts),'<i4')
    pos,norm,col=(np.ascontiguousarray(p) for p in (static[:,:,:3],static[:,:,3:6],static[:,:,6:]))
    ptr=lambda v:ctypes.c_void_p(v.ctypes.data)
    n=lib.clip(len(static),ptr(pos),ptr(norm),ptr(col),len(frames),ptr(frames),ptr(cut),len(cuts),ptr(cuts),ptr(tags))
    if n<0:raise RuntimeError('overflow')
    if not n:return existing
    # Raise hems/low lintels in place with a smooth falloff to untouched
    # vertices outside the opening. Preserve contiguous, uncut cloth edges.
    if len(frames)==1 and all(min(cuts[:n][tags[:n]==j+1,:,1].flatten(),default=1e6)>f[1]+1.01 for j,f in enumerate(frames)):
        changed=np.zeros(len(static),bool)
        for q in frames:
            x,y,z,c,s,w,h=q[:7]
            a=static[:,:,0]-x
            b=static[:,:,2]-z
            u=abs(a*c+b*s)
            v=a*s-b*c
            height=static[:,:,1]-y
            mask=(((u<max(w,.98))&(v>-1.53)&(v<1.1))|(cut[:,None]>0))&(height>1.)&(height<1.78)
            changed|=mask.any(axis=1)
            static[:,:,1][mask]=y+1.78+(height[mask]-1.78)*.19
        cut=changed
        extra=static[cut]
    else:
        extra=cuts[:n][tags[:n]==0]
        if opening_panels:
            for t,idx in enumerate(sorted(group),1):
                part=cuts[:n][tags[:n]==t]
                if len(part):motion.append((idx,part))
    skip[keep[cut[:len(keep)].astype(bool)]]=True
    unchanged=static[len(keep):][cut[len(keep):]==0]
    walls=np.concatenate([extra,unchanged])
    spans=np.flatnonzero(np.diff(np.r_[0,skip.astype(int),0])).tolist()
    return spans,motion+([(-1,walls)] if len(walls) else [])


def encode(catalog,patches):
    records=defaultdict(list)
    raw=bytearray()
    for (name,offset),(spans,parts) in patches.items():
        attrs=[];buf=bytearray()
        for k,tri in parts:
            attrs.extend([k,len(tri)])
            for a in (tri[:,:,:3],tri[:,:,3:6],tri[:,:,6:]):buf.extend(a.tobytes())
        entry=[*attrs,-2,*spans]
        payload=struct.pack('<I',len(entry))+np.array(entry,'<i4').tobytes()+buf
        compact=zlib.compress(payload,4)
        records[name].extend([offset,len(raw)])
        raw.extend(struct.pack('<II',len(payload),len(compact)))
        raw.extend(compact)
    header=json.dumps([catalog,records],separators=(',',':')).encode()
    return struct.pack('<I',len(header))+header+raw


def update(src,dst,info,lib,slug):
    file=src/(slug+'.bin')
    catalog,packets=audit.decode(file,True)
    targets=defaultdict(set)
    rolls=set()
    swings=set()
    for reg,idx,q,style,active,s,d,owners in json.loads((info/(slug+'.json')).read_bytes()):
        for owner in owners:
            if '@' not in owner:
                targets[owner].add(idx)
            else:
                k=int(owner.split('@')[0][5:])
                if catalog[k][8]:rolls.add(k)
                else:swings.add(k)
    for k in rolls:catalog[k][8]=2
    for k in swings:catalog[k].append(.09)
    for _,parts in packets.values():
        for i,tri in parts:
            if i not in swings:continue
            q=catalog[i]
            x,y,z,c,s,w=q[1:7]
            depth=(tri[:,:,0]-x)*s-(tri[:,:,2]-z)*c
            # Pin the hinge to the foremost edge of a deep frame. It must
            # rotate the handle clear of the passage on the jamb side.
            q[9]=round(min(q[9],float(depth.min())+max(0.,w*.5-.29)),4)
    folder=e.base/slug
    for fi,groups in enumerate(e.places.read_json(folder/'houses.json')['streams']):
        path=folder/f'houses{fi:02d}.bin'
        name=path.relative_to(e.ROOT/'game').as_posix()
        if not any(f'{key}/{owner}'in targets for key,owner in groups):continue
        with path.open('rb') as fp:
            for key,owner in groups:
                off=fp.tell()
                group=targets.get(f'{key}/{owner}')
                if not group:
                    for _ in range(4):e.places.read(fp,False)
                    continue
                pos,norm,col=(e.places.read(fp)for _ in range(3))
                assert not e.places.read(fp,False)
                raw=np.column_stack((pos.reshape(-1,3),norm.reshape(-1,3),col.reshape(-1,4))).reshape(-1,3,10)
                patch=revise(group,raw,packets.get((name,off),([],[])),catalog,lib,slug,key)
                if patch[0]:packets[name,off]=patch
    blob=encode(catalog,packets)if targets or rolls or swings else file.read_bytes()
    (dst/file.name).write_bytes(blob)
    return len(blob)


def fix(src,dst,info,lib):
    dst.mkdir(exist_ok=True,parents=True)
    ledger=json.loads((src/'ledger.json').read_bytes())
    for row in ledger:
        row[3]=update(src,dst,info,lib,row[0])
    (dst/'ledger.json').write_bytes((json.dumps(ledger,indent=1)+'\n').encode())
    print(e.verify(dst))


if __name__=='__main__':
    fix(*map(Path,sys.argv[1:4]),ctypes.CDLL(sys.argv[4]))
