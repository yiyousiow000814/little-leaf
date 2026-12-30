"""Cut the older visual/collision paving at both sections of #740 authored joint beds.

Extract the joint faces first with station_paving.gd in Godot headless.
Read-only source tiles. Rebuild after station_grade.py and station_edges.py.
"""
from pathlib import Path
from collections import defaultdict, Counter
import argparse
import json
import struct

import numpy as np
from scipy.ndimage import map_coordinates

import station_west as west
import station_edges as st
import street_reveals as sr
from places import OUT, ROOT, read

STREET=json.loads((ROOT/'town/station/street.json').read_bytes())


def load(name):
    with (OUT/(name+'.bin')).open('rb') as fp:
        return json.loads(fp.read(int.from_bytes(fp.read(4),'little'))),fp.read()


def transform(p):
    mat=np.column_stack((p['往右'],-np.array(p['往屋里'])))
    return np.array(p['原点']),mat/np.linalg.norm(mat,axis=0)


def inv(v,p):
    o,m=transform(p)
    return (v[...,[0,2]]-o[[0,2]])@m


def blocks():
    # Mirror street_fix.patch, then station_lane.patch. The offsets are in
    # the final run of triangles, not in the raw district archive.
    data=[load(k) for k in ('reveals','station_lane','station_edges')]
    for src,pos,key,v,n,c in sr.streams('leaf'):
        if key not in ('Sidewalk','Kerb','Marking','Paving','Asphalt','Drain'):continue
        for i,(recs,bank) in enumerate(data):
            slot=recs.get(src,{}).get(str(pos))
            if not slot:continue
            if i==1:
                off,count,size=slot
                v=v.copy();v[np.frombuffer(bank,'<u4',count,off)]=np.frombuffer(bank,'<f4',9*count,off+4*count).reshape(-1,3,3)
                continue
            total,start,size,runs=slot
            assert total==len(v)
            def join(a,k,at):
                tail=np.frombuffer(bank,'<f4',size*3*k,at).reshape(-1,3,k)
                return np.concatenate([a[i:j] for i,j in runs]+[tail])
            v=join(v,3,start); c=join(c,4,start+72*size)
        close=(v[:,:,0].min(1)<8986)&(v[:,:,0].max(1)>8825)&(v[:,:,2].min(1)<7139)&(v[:,:,2].max(1)>7084)
        if close.any():yield src,pos,key,v,c,np.flatnonzero(close)

def masks(folder):
    result=[]
    for p in STREET['人行道']:
        if p['从'] is None:continue
        grid=np.fromfile(folder/('joint_'+p['名']+'.dat'),'<f4').reshape(-1,3)
        start,end=grid[:,0].min(),grid[:,0].max()
        assert abs(start-p['从'])<.001 and abs(end-p['到'])<.001
        lo,hi=-.02,grid[:,2].max()
        rects=[(start,end,lo,hi)]
        for cut in np.unique(grid[:,2]):
            if cut < -.3:
                edge=grid[grid[:,2]==cut,0]
                rects.append((edge.min(),edge.max(),cut,0.))
        axis=grid[np.isclose(grid[:,2],lo)]
        axis=axis[np.argsort(axis[:,0])]
        result.append((p,rects,axis))
    assert len(result)==5
    return result


def exclude(poly, rect):
    # Clip in the sidewalk basis. Interpolate the original height and paint
    # along cuts, preserving the original surface outside the replacement.
    a,b,c,d=rect
    fragments=[]
    for f in (lambda q:q[:,7]-a, lambda q:b-q[:,7],
              lambda q:q[:,8]-c, lambda q:d-q[:,8]):
        poly, part=st.cut(poly,f)
        if part is not None:
            fragments.append(part)
        if poly is None:
            break
    return fragments


def replace(mask, key, v, c, near):
    patch={}
    for p,rects,axis in mask:
        coords=inv(v[near],p)
        small=coords.min(axis=1)
        large=coords.max(axis=1)
        for r in rects:
            a,b,d,e=r
            touch=(small[:,0]<b)&(large[:,0]>a)&(small[:,1]<e)&(large[:,1]>d)
            for j in np.flatnonzero(touch):
                i=int(near[j])
                if i not in patch:
                    patch[i]=[np.column_stack((v[i],c[i]))]
                remaining=[]
                for pts in patch[i]:
                    poly=np.column_stack((pts,inv(pts,p)))
                    remaining.extend(piece[:,:7] for piece in exclude(poly,r))
                patch[i]=remaining
    return patch


def approach(p, v, c, near, patch):
    # The lane returns to the descending court on the west of 17657. The
    # former foundation sank half a metre below the new straight S2 edge.
    # Redistribute that rise across the remaining apron, going to zero
    # before the existing kerb. Apply the same lift to both kerb faces.
    uv=inv(v[near],p)
    u,d=uv.transpose(2,0,1)
    changed=(u>21.9)&(u<26.6)&(d>-6.4)&(d<3.52)
    for i in near[changed.any(1)]:
        faces=patch.get(i,[np.column_stack((v[i],c[i])).astype(float)])
        for poly in faces:
            x,z=inv(poly,p).T
            across=np.clip((x-23.16)/np.clip(2.48-.30*z,1.45,3.35),0.,1.)
            weight=(1.-across)*np.clip((x-21.9)/1.2,0.,1.)
            delta=np.interp(z,[-6.4,-4.61,-3.05,-1.48,-.34,.81,1.95,2.74,3.52],
                               [0.,.125,.305,.498,.323,.179,.079,.031,0.])
            poly[:,1]+=weight*delta
        patch[int(i)]=faces


def build(mask):
    bank=bytearray()
    index=defaultdict(dict)
    counts=Counter()
    second=west.West(STREET)
    for src,pos,key,v,c,near in blocks():
        # Keep the zebra and tactile warning field outside the tea shop.
        # Directional bars have their own two Marking batches.
        if key=='Marking' and pos==19484888:
            # The last 53 cm of the original tea-shop warning tiles overlap
            # the new apron. Seat these tiles above the stones at the join.
            north=next(p for p,_,_ in mask if p['名']=='N')
            u,d=inv(v[near],north).transpose(2,0,1)
            cells=(u.max(axis=1)>-9.)&(u.min(axis=1)<-7.)&(d.min(axis=1)>6.)&(d.max(axis=1)<7.)
            patch={}
            for i in near[cells]:
                q=np.column_stack((v[i],c[i])).astype(float)
                ramp=np.clip(inv(q,north)[:,0]+9.,0.,1.)
                q[:,1]+=.012*ramp
                patch[int(i)]=[q]
        elif key=='Drain' or (key=='Marking' and pos not in (21150362,21240416)):
            continue
        else:
            patch=replace(mask,key,v,c,near)
        if key in ('Paving','Sidewalk','Kerb'):
            approach(next(p for p,_,_ in mask if p['名']=='S2'),v,c,near,patch)
        second.replace(key,pos,v,c,near,patch)
        if not patch:
            continue
        runs=[]
        begin=0
        for i in sorted(patch):
            if begin<i:
                runs.append([begin,i])
            begin=i+1
        if begin<len(v):
            runs.append([begin,len(v)])
        parts=np.array([poly[[0,i-1,i]] for faces in patch.values() for poly in faces
                        for i in range(2,len(poly))],'<f4').reshape(-1,3,7)
        xyz=parts[:,:,:3]
        n=np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])
        lengths=np.linalg.norm(n,axis=1)
        ok=lengths>1e-6
        n=n[ok]/lengths[ok,None]
        index[src][pos]=[len(v),len(bank),len(n),runs]
        for a in (xyz[ok],n.repeat(3,axis=0),parts[ok,:,3:]):
            bank.extend(a.tobytes())
        counts[key]+=len(patch)
    print('West',second.counts)
    head=json.dumps(index,separators=(',',':')).encode()
    (OUT/'station_paving.bin').write_bytes(struct.pack('<I',len(head))+head+bank)
    print('Patches',sum(len(x) for x in index.values()),'bytes',len(bank),dict(counts))


def edge_check(mask):
    # At the outer return of S2 the earlier court slopes down towards
    # the yard. Sample its retained surface 3 mm beyond the two cut lines.
    p,rects,axis=next(m for m in mask if m[0]['名']=='S2')
    o,rot=transform(p)
    index,bank=load('station_paving')
    faces=[]
    for src,pos,key,v,c,near in blocks():
        if key not in ('Kerb','Paving','Sidewalk'):
            continue
        keep=index.get(src,{}).get(str(pos))
        if keep:
            count,off,n,runs=keep
            assert count==len(v)
            tail=np.frombuffer(bank,'<f4',n*9,off).reshape(-1,3,3)
            v=np.concatenate([v[i:j] for i,j in runs]+[tail])
        close=(v[:,:,0].min(1)<8938.)&(v[:,:,0].max(1)>8933)
        close&=(v[:,:,2].min(1)<7122)&(v[:,:,2].max(1)>7114)
        if close.any():
            faces.append(v[close])
    v=np.concatenate(faces)
    a,b,c=inv(v,p).transpose(1,0,2)
    basis=np.stack((b-a,c-a),axis=-1)
    good=abs(np.linalg.det(basis))>1.e-7
    h=v[good,:,1]
    z=np.linspace(-1.46,4.33,200)
    x=np.where(z<-.02,23.128,23.15)
    points=np.column_stack((x+.003,z))
    w=np.einsum('nij,nmj->nmi',np.linalg.inv(basis[good]),points-a[good,None,:])
    valid=(w.min(2)>=-1.e-7)&(w.sum(2)<=1.0000001)
    hs=h[:,0,None]+w[:,:,0]*(h[:,1]-h[:,0])[:,None]+w[:,:,1]*(h[:,2]-h[:,0])[:,None]
    old_edge=np.max(np.where(valid,hs,-np.inf),axis=0)
    top=np.interp(x,axis[:,0],axis[:,1])+o[1]+.008
    error=np.max(abs(old_edge-top))
    print('S2 profiles',len(points),'max gap',round(error,6))
    assert valid.any(axis=0).all() and error<.012


def soil(mask,folder):
    atlas=ROOT/'terrain/atlas'
    page='11_9.bin'
    with (atlas/'full.bin').open('rb') as f:
        dem=read(f).reshape(2934,4668)
    with (atlas/page).open('rb') as f:
        lift=read(f).copy()
    for name in ('rooms/soil','rooms/thresholds','rooms/crossing56',
                 'outland/grade','terraces/soil','rooms/sill_grade',
                 'places/station_grade','elder/soil'):
        with (ROOT/'terrain'/(name+'.bin')).open('rb') as f:
            while tag:=f.read(16):
                count,=struct.unpack('<I',f.read(4))
                if tag.rstrip(b'\0').decode()!=page:
                    f.seek(count*8,1)
                    continue
                block=np.frombuffer(f.read(count*8),'<u4,<f4')
                lift[block['f0']]=block['f1']
    grid=np.mgrid[8823:8989,7080:7140]
    x,z=grid.reshape(2,-1)
    ids=(z-3-9*768)*769+x-3-11*768
    base=map_coordinates(dem,((z-3)/6,(x-3)/6),order=1)
    before=base+lift[ids]
    level=np.full(len(x),np.inf)
    fill=np.zeros(len(x),bool)
    for p,rects,axis in mask:
        a,b=inv(np.column_stack((x,before,z)),p).T
        o,_=transform(p)
        # Every one-metre terrain cell touching these stone beds must
        # clear the wear surface, including the 132 mm recessed gutter.
        desired=o[1]+np.interp(a,axis[:,0],axis[:,1])-.059
        if p['名'] in ('S','N'):
            desired[b>=rects[0][3]-1.35]-=.132
        for lo,hi,front,end in rects:
            hit=(a>lo-1.1)&(a<hi+1.1)&(b>front-1.1)&(b<end+1.1)
            level[hit]=np.minimum(level[hit],desired[hit])
            if p['名'] in ('S','S2'):
                fill|=hit&(a>8.3)&(a<23.15)&(b<4.38)
    west.soil(STREET,folder,x,z,before,level,grid.shape[1:])
    after=np.minimum(level,before)
    after[fill]=level[fill]
    # Check all five continuous joint beds at 100 mm or finer, including
    # the lowered gutter. A 40 mm margin accommodates the terrain grid.
    for p,rects,axis in mask:
        o,rot=transform(p)
        margin=np.inf
        for lo,hi,front,end in rects:
            samples=np.mgrid[lo:hi+.0001:.09,front:end+.0001:.09].reshape(2,-1)
            u,d=samples
            xx,zz=rot@samples+o[[0,2],None]
            top=o[1]+np.interp(u,axis[:,0],axis[:,1])
            if p['名'] in ('S','N') and front>-.3:
                top[d>end-.3]-=.132
            earth=map_coordinates(after.reshape(grid.shape[1:]),[xx-x.min(),zz-z.min()],order=1)
            gap=top-earth
            margin=min(margin,gap.min())
        assert margin>.04,(p['名'],margin)
        print('soil margin',p['名'],round(float(margin),4))
    idx=np.flatnonzero(abs(after-before)>.0001)
    buf=b''.join(struct.pack('<If',ids[i],after[i]-base[i]) for i in idx)
    (OUT/'station_fill.bin').write_bytes(struct.pack('<16sI',page.encode(),len(idx))+buf)
    print('Soil',len(idx),'raised',sum(after>before),'lowered',sum(after<before),
          'range',np.round([min(after-before),max(after-before)],4))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    folder=parser.parse_args().directory
    mask=masks(folder)
    build(mask)
    edge_check(mask)
    soil(mask,folder)
