"""Find actual entrances by #740 plan ID. Match exterior triangles, never move walls by map coordinates."""
import json,struct,sys,ctypes,zlib
from pathlib import Path
from collections import defaultdict,Counter
from math import cos,sin,radians
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools'/q) for q in ('town','wheat','shell')]
import interior_bake as ib
import star_homes
import places
base=ROOT/'game/town'
out=ROOT/'game/terrain/places/entries'


def interiors(slug):
    with (base/'interior_data'/(slug+'.bin')).open('rb') as fp:
        return {r[0]:r for r in json.loads(fp.read(struct.unpack('<I',fp.read(4))[0]))}


def anchor(anchors,key,slug):
    k=key.split('_')[0]
    if k in anchors:return k
    if slug=='kasa' and k.endswith('1') and len(k)==4:return k[:-1]
    return k[:-2]


def doors(h):
    e=h.get('外观',{})
    ds=e.get('门',[])
    if isinstance(ds,list):
        for q in ds:
            if q.get('层',1)!=1 or q.get('块',0) or q.get('底',0)>.25:continue
            face=q.get('面','S')
            style=q.get('种',q.get('式',''))
            if '车库' in style or '后门' in style:continue
            if '墙' in q and '沿墙' in q:
                a,b,c,d=q['墙']
                norm=max(.001,np.hypot(c-a,d-b))
                yield a+(c-a)*q['沿墙']/norm,b+(d-b)*q['沿墙']/norm,np.degrees(np.arctan2(d-b,c-a)),q,style
                continue
            if face!='S' and '大门' not in style and not q.get('大门') and not '门洞' in style:continue
            u=q.get('中',0)
            if not isinstance(u,(int,float)):continue
            p=q.get('墙在',q.get('在',{'S':0,'N':h.get('深',0),'E':h.get('宽',0)/2,'W':-h.get('宽',0)/2}.get(face,0)))
            if face not in 'SNEW' or not isinstance(p,(int,float)):continue
            x,y=(u,p)if face in 'SN'else(p,u)
            yield (x,y,dict(S=0,N=180,E=90,W=-90)[face],q,style)
    if not isinstance(ds,list) or not ds:
        for q in h.get('里面',[{}])[0].get('门',[]):
            if q.get("大门") and '向'in q:
                x,y=(q['中'],q['在'])if q['向']=='u'else(q['在'],q['中'])
                yield x,y,0 if q['向']=='u' else 90,q,q.get('式','大门')
            if q.get('种')=='大门' and isinstance(q.get('中'),list):
                x,y=q['中']
                a=q['朝']-90
                d=min(.45,y)if abs(a)<.1 and 0<=y<.7 else 0
                yield x,y-d,a,q,'大门'


def extract(root,slug):
    raw=places.read_json(base/slug/'houses.json')
    anchors=raw['anchors']
    data=interiors(slug)
    houses=star_homes.designs(root) if slug=='star' else ib.designs(root,slug)
    missing=Counter()
    result=defaultdict(list)
    for h in houses:
        key=str(h['编号'])
        if key not in data:continue
        k=anchor(anchors,key,slug)
        if k not in anchors:
            missing['no_anchor']+=1
            continue
        rec=data[key]
        seen=False
        for u,v,a,q,style in doors(h):
            x,y,z,c,s=rec[1:6]
            if slug=='crane' and crane_tower(key):v=0
            x,z=x+u*c+v*s,z+u*s-v*c
            b=radians(a)
            C,S=c*cos(b)+s*sin(b),s*cos(b)-c*sin(b)
            w,t=float(q['宽']),float(q['高'])
            seen=True
            if slug=='star' and '开法' in q:
                style+=' / '+q['开法']
            row=[key,x,y,z,C,S,w,t,style]
            result[k].append(row)
        if not seen:missing['no_gate']+=1
    return result,missing



# The four corner towers use a square street plinth around a recessed
# circular floor. Their existing plinth front is the entry to this recess.
def crane_tower(key):
    return key in ('209','210','211','212','2416')


def replace_tower_gate(key,door,pos,norm,col,cut,part,tags):
    ref,x,y,z,c,s,w,h,_=door
    basis=np.array([[c,0,s],[0,1,0],[s,0,-c]])
    origin=np.array([x,y,z])
    # The tower's ground-floor legacy sash occupied both the sill and the
    # door. Compress only the visible sash, not the main wall, to its own bay.
    attrs=np.column_stack((pos.reshape(-1,3),norm.reshape(-1,3),col.reshape(-1,4))).reshape(-1,3,10)
    local=(attrs[:,:,:3]-origin)@basis.T
    take=np.zeros(len(attrs),bool)
    if ref=='2416':
        low,high=local.min(1),local.max(1)
        take=((low[:,0]>-.28)&(high[:,0]<2.06)&(low[:,1]>1.09)&(high[:,1]<2.46)
              &(low[:,2]>-.22)&(high[:,2]<.04))
        local[take,:,0]=.685+(local[take,:,0]+.25)*.59
        attrs[take,:,:3]=local[take]@basis+origin
        cut[take]=1
        # Remove both the clipped pieces of the original sash and the static
        # fragments that had been appended for it, then restore the new sash.
        loc=(part[:,:,:3]-origin)@basis.T
        low,high=loc.min(1),loc.max(1)
        sash=((low[:,0]>-.28)&(high[:,0]<2.06)&(low[:,1]>1.09)&(high[:,1]<2.46)
              &(low[:,2]>-.22)&(high[:,2]<.04))
        part,tags=part[~sash],tags[~sash]
    still=[*part[tags==0],*attrs[take]]
    leaf=[]
    if key=='Walls':
        def box(center,size,color,moving=False):
            out=leaf if moving else still
            rgb=np.array([int(color[i:i+2],16) for i in (0,2,4)])/255
            rgb=np.r_[rgb,1.]
            for k in range(3):
                for side in (-1,1):
                    normal=basis[k]*side
                    vs=[]
                    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                        p=np.roll([side,a,b*side],k)*np.array(size)/2+center
                        vs.append(np.r_[p@basis+origin,normal,rgb])
                    out.extend([[vs[0],vs[1],vs[2]],[vs[0],vs[2],vs[3]]])
        frame='413b39'
        if ref!='2416':
            reach={ '209':1.97,'210':1.30,'211':1.57,'212':1.30 }[ref]
            box((0,.005,reach/2),(.98,.034,reach+.22),'cebfa7')
        for side in (-1,1):
            box((side*.532,1.106,.018),(.101,2.2,.218),frame)
        box((0,2.174,.018),(1.254,.137,.23),frame)
        box((0,1.073,.052),(.946,2.083,.076),'78362b',True)
        for i in range(7):box(((i-3)*.132,1.069,.009),(.128,2.04,.024),'a54a37'if i%2 else'9f4737',True)
        for h in (.27,1.74):
            box((0,h,-.018),(.938,.087,.03),frame,True)
        box((.31,1.06,-.04),(.055,.228,.07),'c09e65',True)
        box((.31,1.06,.12),(.055,.228,.07),'c09e65',True)
    return (np.asarray(still+leaf,dtype='<f4').reshape(-1,3,10),
            np.array([0]*len(still)+[1]*len(leaf),dtype='<i4'))

def tagged_panels(pos,norm,col,frames):
    """Assign whole triangles to surveyed doors, without slicing handles or jambs."""
    part=np.column_stack((pos.reshape(-1,3),norm.reshape(-1,3),col.reshape(-1,4))).reshape(-1,3,10)
    xyz=part[:,:,:3]
    group=np.zeros(len(part),'<i4')
    for i,(x,y,z,c,s,w,h,*_) in enumerate(frames,1):
        u=(xyz[:,:,0]-x)*c+(xyz[:,:,2]-z)*s
        v=(xyz[:,:,0]-x)*s-(xyz[:,:,2]-z)*c
        keep=((abs(u)<w/2-.035)&(abs(v-.14)<.125)&(xyz[:,:,1]>y)&(xyz[:,:,1]<y+h)).all(axis=1)
        if group[keep].any() or not keep.any():
            raise ValueError(('ambiguous or missing tagged door',x,z))
        group[keep]=i
    if not group.all():
        raise ValueError(('unmatched door triangles',xyz[group==0][:1]))
    return part,group


def split_panels(tri,q):
    # Mode 3 encodes two mirrored leaves in one gate record. Sort triangles
    # left first for every channel, so the worker can split by byte count.
    x,_,z,c,s=q[1:6]
    u=(tri[:,:,0]-x)*c+(tri[:,:,2]-z)*s
    left=(u<0).all(axis=1)
    right=(u>0).all(axis=1)
    if not (left|right).all() or left.sum()!=right.sum():
        raise ValueError(('unpaired sliding panels',q,left.sum(),right.sum()))
    return np.concatenate([tri[left],tri[right]])


def bake_region(slug,plan,lib,dest):
    d=base/slug
    layout=places.read_json(d/'houses.json')
    patches={}
    catalog=[]
    ledger={}
    records=defaultdict(list)
    counts=Counter()
    cuts=np.empty((64000,3,10),'<f4')
    tags=np.empty(len(cuts),'<i4')
    tagged={owner for rows in layout['streams'] for key,owner in rows
            if slug=='star' and key=='StarDoor'}
    for index,groups in enumerate(layout['streams']):
        path=d/f'houses{index:02d}.bin'
        name='town/'+slug+'/'+path.name
        with path.open('rb') as fp:
            for key,raw_owner in groups:
                owner=str(0 if raw_owner==-1 else raw_owner)
                doors=plan.get(owner,[]) if raw_owner else []
                if slug=='crane' and owner=='13732':doors=[]
                modeled=raw_owner in tagged
                if modeled and key not in ('StarDoor','StarDoorGlass'):doors=[]
                offset=fp.tell()
                if not doors:
                    for _ in range(4):places.read(fp,False)
                    if slug=='crane' and owner=='13732':records[name].extend([offset,-1])
                    continue
                pos,norm,col=(places.read(fp)for _ in range(3))
                assert places.read(fp,False)==0
                tower=slug=='crane' and crane_tower(owner)
                frames=[]
                ids=[]
                for q in doors:
                    ref,x,y,z,c,s,w,h,style=q
                    if tuple(q) not in ledger:
                        ledger[tuple(q)]=len(catalog)
                        catalog.append([ref,round(x,4),round(y,4),round(z,4),round(c,6),round(s,6),w,h,
                                        int('拉' in style or '移门' in style or w>1.65)])
                        if modeled:
                            # The hinge axis goes through the door edge inside
                            # the reveal, not through the centre of the wall.
                            catalog[-1][8]=0 if style.endswith('往里开') else 3
                            if catalog[-1][8]==0:catalog[-1].append(.14)
                    ids.append(ledger[tuple(q)])
                    frames.append((x,y,z,c,s,w,h,-.51,2.82 if tower else .82))
                frames=np.array(frames,'<f8')
                cut=np.zeros(len(pos)//9,'<i4')
                if modeled:
                    part,group=tagged_panels(pos,norm,col,frames)
                    cut[:]=1
                    patches[name,offset]=[cut,part,group,ids]
                    counts.update(ids)
                    continue
                ptr=lambda v:ctypes.c_void_p(v.ctypes.data)
                n=lib.clip(len(cut),ptr(pos),ptr(norm),ptr(col),len(ids),ptr(frames),ptr(cut),len(cuts),ptr(cuts),ptr(tags))
                if n<0:raise RuntimeError((slug,owner,key))
                if tower:
                    part,group=replace_tower_gate(key,doors[0],pos,norm,col,cut,cuts[:n],tags[:n])
                else:part,group=cuts[:n].copy(),tags[:n].copy()
                if len(group):
                    patches[name,offset]=[cut,part,group,ids]
                    for t in np.unique(group):
                        if not t:continue
                        i=ids[t-1]
                        q=catalog[i]
                        v=part[group==t,:,:3]
                        x,y,z,c,s=q[1:6]
                        u=(v[:,:,0]-x)*c+(v[:,:,2]-z)*s
                        hit=(u.min(1)<.24)&(u.max(1)>-.24)&(v[:,:,1].min(1)<y+1.7)&(v[:,:,1].max(1)>y+.36)
                        if hit.any():counts[i]+=1
    raw=bytearray()
    for (name,offset),(cut,part,idx,ids) in patches.items():
        # Empty aperture, recessed jamb, or open pavilion: do not manufacture
        # a new leaf. Move only surfaces that are actually in the passage.
        if not any(i in counts for i in ids):continue
        spans=np.flatnonzero(np.diff(np.r_[0,cut,0])).tolist()
        attrs=[]
        buf=bytearray()
        for t in np.unique(idx):
            k=ids[t-1]if t else -1
            if k not in counts:k=-1
            tri=part[idx==t]
            if k>=0 and catalog[k][8]==3:tri=split_panels(tri,catalog[k])
            attrs.extend([k,len(tri)])
            for a in [tri[:,:,:3],tri[:,:,3:6],tri[:,:,6:]]:buf.extend(a.tobytes())
        entry=[*attrs,-2,*spans]
        payload=struct.pack('<I',len(entry))+np.array(entry,'<i4').tobytes()+buf
        compact=zlib.compress(payload,4)
        records[name].extend([offset,len(raw)])
        raw.extend(struct.pack('<II',len(payload),len(compact)))
        raw.extend(compact)
    header=json.dumps([catalog,records],separators=(',',':')).encode()
    blob=struct.pack('<I',len(header))+header+raw
    assert len(blob)<45000000
    (dest/(slug+'.bin')).write_bytes(blob)
    print(slug,len(catalog),len(counts),len(blob),flush=True)
    return [slug,len(catalog),len(counts),len(blob)]


def bake(root,lib_path,dest):
    dest.mkdir(parents=True,exist_ok=True)
    lib=ctypes.CDLL(str(lib_path))
    results=[]
    for d in sorted(base.glob('*/houses.json')):
        slug=d.parent.name
        rows,_=extract(root,slug)
        results.append(bake_region(slug,rows,lib,dest))
    (dest/'ledger.json').write_text(json.dumps(results,indent=1)+'\n',encoding='utf-8')


def verify(dest):
    """Check every patch against the original byte offsets and face spans."""
    totals=Counter()
    for slug,n_gates,n_panels,n_bytes in json.loads((dest/'ledger.json').read_bytes()):
        blob=(dest/(slug+'.bin')).read_bytes()
        assert len(blob)==n_bytes
        start=4+struct.unpack_from('<I',blob)[0]
        gates,entries=json.loads(blob[4:start])
        assert len(gates)==n_gates
        panels=set()
        for key,replacements in entries.items():
            with (ROOT/'game'/key).open('rb') as fp:
                for offset,pos in zip(replacements[::2],replacements[1::2]):
                    if pos==-1:
                        assert slug=='crane'
                        continue
                    fp.seek(offset)
                    v=places.read(fp,False)
                    n=places.read(fp,False)
                    c=places.read(fp,False)
                    assert v==n and v%36==0 and c==v//36*48
                    size,encoded=struct.unpack_from('<II',blob,start+pos)
                    payload=zlib.decompress(blob[start+pos+8:start+pos+8+encoded])
                    assert len(payload)==size
                    length=struct.unpack_from('<I',payload)[0]
                    items=np.frombuffer(payload,'<i4',length,4)
                    idx=items.tolist().index(-2)
                    spans=items[idx+1:]
                    assert idx%2==0 and len(spans)%2==0 and len(spans)>0
                    assert 0<=spans[0]<spans[-1]<=v//36 and (np.diff(spans)>0).all()
                    assert 4+4*length+int(items[1:idx:2].sum())*120==size
                    attrs=items[:idx:2]
                    assert (attrs>=-1).all() and (attrs<n_gates).all()
                    panels.update(attrs[attrs>=0].tolist())
                    totals['patches']+=1
        assert len(panels)==n_panels
        totals.update(regions=1,gates=n_gates,panels=n_panels)
    return dict(totals)


def build(root,clip,probe,out):
    import tempfile
    import entry_finish
    from entry_audit import region,report
    reader=ctypes.CDLL(str(probe))
    with tempfile.TemporaryDirectory(prefix='leaf-doors-') as temp:
        cache=Path(temp)
        raw=cache/'raw'
        bake(root,clip,raw)
        for folder,source in [(cache/'before',raw),(cache/'after',out)]:
            folder.mkdir()
            for slug,count,_,_ in json.loads((source/'ledger.json').read_bytes()):
                rows=region(slug,reader,root,source)
                assert len(rows)==count
                (folder/(slug+'.json')).write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
            if source==raw:entry_finish.fix(raw,out,folder,ctypes.CDLL(str(clip)))
        report(out,cache/'before',cache/'after',ROOT/'docs/design/godot3d/homes/entries')


if __name__=='__main__':
    if sys.argv[1]!='--verify':
        build(*map(Path,sys.argv[1:4]),out)
    print(verify(out))
