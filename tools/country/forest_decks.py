"""Align the split upper cabins of #740 with their surveyed stair and door apertures."""
import json
import math
import subprocess

import numpy as np
from entry_corridor import corrected,decode
from flight_clearance import meshes,PLACES,encode
from forest_landings import timber
from shapely.geometry import Polygon

# Wood leaf, two cross-pieces, window and grip. Original indices after
# the existing room-well and landing repairs, not raw archive positions.
START = {121:64265,128:64689,129:64045,132:86608,
         134:64355,136:84063,138:86521,143:87256}


def cut(data, coords, mask, pieces, limits):
    rules=[(d,1,a) for d,a,b in limits]+[(d,-1,-b) for d,a,b in limits]
    ok=~mask
    for d,s,a in rules:
        ok &= (coords[:,:,d]*s>a).any(1)
    for i in np.flatnonzero(ok):
        p=np.column_stack((data[i],coords[i])).astype(float)
        mask[i]=True
        for d,s,a in rules:
            inside,outside=[],[]
            for b,c in zip(p,np.roll(p,-1,0)):
                t,u=s*b[d+10]-a,s*c[d+10]-a
                if (t>0)!=(u>0):
                    seam=b+(c-b)*(t/(t-u))
                    inside.append(seam)
                    outside.append(seam)
                (inside if u>0 else outside).append(c)
            for j in range(2,len(outside)):
                tri=np.array([outside[0],outside[j-1],outside[j]])[:,:10]
                if np.linalg.norm(np.cross(tri[1,:3]-tri[0,:3],tri[2,:3]-tri[0,:3]))>1.e-7:
                    pieces.append(tri)
            if not inside:
                break
            p=np.asarray(inside)


def bake():
    source=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
        '37e10e89:docs/design/world/codex/精灵森林/房子设计/房子/树屋.json']))
    houses={r['编号']:r for r in source}
    previous=[decode(PLACES/f'sylvan_{name}.bin',True)[1] for name in ('wells','landings')]
    patches={}
    hinges={}
    with (PLACES/'entries/sylvan.bin').open('rb') as f:
        gates = json.loads(f.read(int.from_bytes(f.read(4),'little')))[0]
    for key,mat,addr,q in meshes('sylvan',set(START),{'Timber'}):
        if len(q)<30000:
            continue
        for stage in previous:
            if addr in stage:q=corrected(q,stage[addr])
        h=houses[key]
        place=h['位置']
        axes=np.array([place['往右'],place['往屋里']])
        def world(uv):
            return np.array(uv)@axes+place['门面正中']
        room=h['里面'][-1]
        door=next(d for d in room['门'] if d['种']=='平台门')
        a=math.radians(door['朝'])
        nx,nz=np.array([math.cos(a),math.sin(a)])@axes
        x,z=world(door['中'])
        alt=place['一楼地板海拔']
        level=alt+room['底']
        axes3=np.array([[nz,0.,-nx],[nx,0.,nz],[0.,1.,0.]])
        coords=(q[:,:,:3]-[x,level,z])@axes3.T
        start=START[key]
        leaf=q[start:start+120].copy()
        bounds=coords[start:start+20].reshape(-1,3)
        assert np.allclose(np.ptp(bounds,axis=0)[[0,2]],[.93,2.11],atol=.015)
        # Centre the cut and leaf on the authored entrance rather than
        # the nearest angular segment of the circular outer cladding.
        mid=(bounds.max(0)+bounds.min(0))*.5
        leaf[:,:,:3]-=mid[0]*axes3[0]
        mask=np.zeros(len(q),dtype=bool)
        mask[start:start+120]=True
        pieces=[]
        cut(q,coords,mask,pieces,[(0,-.475,.475),(1,-.28,.49),(2,.009,2.15)])
        stairs=np.array(h['外观']['外面的楼梯']['级'])
        if key==121:
            # The 7th and 8th boards leave an open outer seam on this bend.
            p,r=world(stairs[7:9,:2])
            along=(r-p)/np.linalg.norm(p-r)
            across=np.array([-along[1],along[0]])
            poly=Polygon([p+u*across+v*along for u,v in [(-.47,-.1),(.47,-.1),(.47,.225),(-.47,.225)]])
            pieces.extend(timber(poly,alt+stairs[7,3]))
        if key==128:
            # Back the gap between the penultimate two steps on the outer turn.
            p,r=world(stairs[-3:-1,:2])
            along=(r-p)/np.linalg.norm(p-r)
            across=np.array([-along[1],along[0]])
            poly=Polygon([p+u*across+v*along for u,v in [(-.41,.06),(.41,.06),(.41,.23),(-.41,.23)]])
            pieces.extend(timber(poly,alt+stairs[-3,3]))
        if key in START:
            # The foot of the first tread was .30-.35 m above the ground.
            p,r=world(stairs[:2,:2])
            along=(p-r)/np.linalg.norm(p-r)
            across=np.array([-along[1],along[0]])
            footprint=Polygon([p+u*across+v*along for u,v in
                               [(-.51,.14),(.51,.14),(.51,.61),(-.51,.61)]])
            pieces.extend(timber(footprint,alt+.012))
        if key in (128,129,134,143):
            d=next(d for d in h['里面'][0]['门'] if d['种']=='大门')
            angle=math.radians(d['朝'])
            along=-np.array([math.cos(angle),math.sin(angle)])@axes
            across=np.array([-along[1],along[0]])
            p=world(d['中'])
            footprint=Polygon([p+u*across+v*along for u,v in
                               [(-.51,-.12),(.51,-.12),(.51,.73),(-.51,.73)]])
            pieces.extend(timber(footprint,alt-.032))
        # Two pots clash with the first board. The other part of #132
        # lives in a second stream, handled below.
        if key in (128,129):
            j=81243 if key==128 else 76869
            mask[j:j+84]=True
            pot=q[j:j+84].copy()
            pot[:,:,[0,2]]+=np.array([-.6,-1.19])@axes
            pieces.extend(pot)
        if key!=136:
            # Keep leaf fringes and overhanging beams out of the stairwell.
            # Work only above actual boards. Reclip previous fragments at bends.
            low,high=q[:,:,:3].min(1),q[:,:,:3].max(1)
            cuts=[]
            if key==121:mask[78747:78759]=True
            sweep=list(stairs)
            for landing in h['外观']['外面的楼梯']['平台']:
                sweep.extend([u,v,0,landing["高"]] for u,v in landing["中线"])
            for u,v,theta,step in sweep:
                if step<1.5:continue
                px,pz=world([u,v])
                base=alt+step
                # Allow the next two risers to meet the lower edge of a landing.
                # Only notch the upper deck's 100 mm underside at the final turn.
                clearance=.203 if step>=5.85 or key in (143,138) else .35
                nearby=((low<[px+.30,base+1.85,pz+.30]) &
                        (high>[px-.30,base+clearance,pz-.30])).all(1)
                near=np.flatnonzero(nearby & ~mask)
                if len(near):cuts.extend(q[near])
                mask[near]=True
                if not cuts:continue
                part=np.asarray(cuts)
                clipped=np.zeros(len(part),bool)
                cuts=[]
                cut(part,part[:,:,:3]-[px,base,pz],clipped,cuts,[(0,-.33,.33),(2,-.33,.33),(1,clearance,1.86)])
                cuts.extend(part[~clipped])
            pieces.extend(cuts)
        if key==121:
            # Keep the hanging light and its pole on the outer edge of the bend.
            mask[78747:78759]=True
            post=q[78747:78759].copy()
            post[:,:,[0,2]]+=np.array([-.40,-.28])@axes
            pieces.extend(post)
        spans=np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
        patches[addr]=(spans,[(-1,np.asarray(pieces,'<f4')),(len(gates),leaf)])
        hinges[key]=(len(gates),mid[0])
        gates.append([str(key)+'_deck',x+mid[1]*nx,level,z+mid[1]*nz,nz,-nx,.95,2.15,0,0.])
    for key,mat,addr,q in meshes('sylvan',set(START),{'Windows'}):
        uid,shift=hinges[key]
        name,x,level,z,a,b,*_=gates[uid]
        mask=(np.linalg.norm(q[:,:,:3]-[x,level+1.54,z],axis=2)<.46).all(1)
        if mask.any():
            assert mask.sum()==4
            glass=q[mask].copy()
            glass[:,:,[0,2]]-=np.asarray([a,b])*shift
            patches[addr]=(np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist(),[(uid,glass)])
    for key,mat,addr,q in meshes('sylvan',{121,128,129,132},{'PorchLight','Timber'}):
        place=houses[key]['位置']
        axes=np.array([place['往右'],place['往屋里']])
        shift=np.array([-.40,-.28] if key==121 else [-.6,-1.19])@axes
        if mat=='Timber':
            if key!=132 or addr[1]!=15464901:continue
            # Match the lantern base in the same post-landing row as the renderer.
            for stage in previous:
                if addr in stage:q=corrected(q,stage[addr])
            assert len(q)==5460
            ids=np.arange(4356,4440)
        elif key==121:
            ids=np.r_[np.arange(256,320),np.arange(1032,1080)]
        else:
            uv=houses[key]['外观']['外面的楼梯']['级'][0][:2]
            centre=uv@axes+place['门面正中']
            ids=np.flatnonzero((np.linalg.norm(q[:,:,[0,2]]-centre,axis=2)<.72).all(1)&
                               (q[:,:,1].max(1)<place['一楼地板海拔']+.54))
        if not len(ids):continue
        chunk=q[ids].copy()
        chunk[:,:,[0,2]]+=shift
        if key==121:chunk[:64,:,[0,2]]+=np.array([.4,-.48])@axes
        mask=np.zeros(len(q),bool)
        mask[ids]=True
        patches[addr]=(np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist(),[(-1,chunk)])
    # Tree root over the floor between the exchange stump and the trunk.
    # The entrance cut left a clipped ring separate from the original root.
    for key,mat,addr,q in meshes('sylvan',{131},{'Timber'}):
        for stage in previous:
            if addr in stage:q=corrected(q,stage[addr])
        assert addr[1]==12780039 and len(q)==83365
        root=q[81795:81817].copy()
        assert np.all(np.rint(root[:,:,6:9]*255)==[154,132,100])
        base=houses[131]['位置']['一楼地板海拔']-.17
        root[:,:,1]=base+(root[:,:,1]-base)*.05
        patches[addr]=([81795,81817],[(-1,root)])
    assert len(patches)>=18
    (PLACES/'sylvan_decks.bin').write_bytes(encode(gates,patches))


if __name__=='__main__':
    bake()
