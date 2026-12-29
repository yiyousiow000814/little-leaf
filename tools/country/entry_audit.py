"""Inspect every static and fully open exterior, using the streamed triangles."""
import csv, ctypes, json, struct, sys, zlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import entry as e


def decode(overlay,full=False):
    b=overlay.read_bytes()
    start=struct.unpack_from('<I',b)[0]+4
    gates,offsets=json.loads(b[4:start])
    packets={}
    for name,ls in offsets.items():
        for offset,p in zip(ls[::2],ls[1::2]):
            if p<0:continue
            u,m=struct.unpack_from('<II',b,start+p)
            data=zlib.decompress(b[start+p+8:start+p+8+m])
            assert len(data)==u
            n=struct.unpack_from('<I',data)[0]
            codes=np.frombuffer(data,'<i4',n,4).tolist()
            k=codes.index(-2)
            pos=4+n*4
            parts=[]
            for sector,count in zip(codes[:k:2],codes[1:k:2]):
                tri=np.frombuffer(data,'<f4',count*9,pos).reshape(-1,3,3)
                if full:
                    norm=np.frombuffer(data,'<f4',count*9,pos+count*36).reshape(-1,3,3)
                    col=np.frombuffer(data,'<f4',count*12,pos+count*72).reshape(-1,3,4)
                    tri=np.concatenate([tri,norm,col],axis=-1)
                parts.append((sector,tri))
                pos+=120*count
            assert pos==u
            packets[name,offset]=(codes[k+1:],parts)
    return gates,packets


def opened(tri,gate):
    ident,x,y,z,c,s,w,h,style=gate[:9]
    depth=gate[9] if len(gate)>9 else .09
    if style==3:
        # Same ordered pair and half travel as entries.gd.
        assert len(tri)%2==0
        half=len(tri)//2
        offset=np.array([c,0,s])*(w*.5)
        return np.concatenate([tri[:half]-offset,tri[half:]+offset])
    if style==2:
        tri=tri.copy()
        tri[:,:,1]=y+h+(tri[:,:,1]-y-h)*.032
        return tri
    if style:return tri+[c*(w+.05)+s*.16,0,s*(w+.05)-c*.16]
    # Same hinge as entries.gd. Godot rotates +Y into the local room.
    t=1.567
    a,b=np.cos(t),np.sin(t)
    pivot=np.array([x-c*(w*.5-.015)+s*depth,y,z-s*(w*.5-.015)-c*depth])
    return (tri-pivot)@np.array([[a,0,-b],[0,1,0],[b,0,a]])+pivot


def region(slug,reader,root,dest):
    gates,packets=decode(dest/(slug+'.bin'))
    probes=np.array([v[1:6] for v in gates],'<f8')
    baseline=np.array([1,1,0,99,-99,99,-99,99,-99],'<f8')
    dynamic=np.tile(baseline,(len(probes),1))
    static=dynamic.copy()
    owners=defaultdict(list)
    panels=set()
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    def check(mesh,report,source):
        if not len(mesh):return
        v=np.ascontiguousarray(mesh,'<f4')
        prev=report[:,2].copy()
        reader.inspect(ptr(v),len(v),ptr(probes),len(probes),ptr(report))
        for idx in np.flatnonzero(report[:,2]!=prev):
            owners[idx].append(source)
    folder=e.base/slug
    for fi,groups in enumerate(e.places.read_json(folder/'houses.json')['streams']):
        path=folder/f'houses{fi:02d}.bin'
        name=path.relative_to(e.ROOT/'game').as_posix()
        with path.open('rb') as fp:
            for key,owner in groups:
                off=fp.tell()
                pos=e.places.read(fp).reshape(-1,3,3)
                for _ in range(3):e.places.read(fp,False)
                if (slug=='crane' and owner==13732) or key in e.places.SKIP or key.startswith(('Rail','Grove')):continue
                if (name,off) in packets:
                    spans,extra=packets.pop((name,off))
                    keep=np.ones(len(pos),bool)
                    for a,b in zip(spans[::2],spans[1::2]):keep[a:b]=False
                    pos=pos[keep]
                    for idx,tri in extra:
                        if idx<0:pos=np.concatenate([pos,tri])
                        else:
                            panels.add(idx)
                            check(opened(tri,gates[idx]),dynamic,f'panel{idx}@{key}/{owner}')
                check(pos,static,f'{key}/{owner}')
    assert not packets
    plan,missing=e.extract(root,slug)
    kinds={(v[0],round(v[1],4),round(v[3],4)):v[-1]for ds in plan.values()for v in ds}
    result=[]
    for i,q in enumerate(gates):
        style=kinds.get((q[0],q[1],q[3]),None)
        result.append([slug,i,q,style,i in panels,static[i].round(4).tolist(),dynamic[i].round(4).tolist(),owners[i]])
    print(slug,len(gates),len(panels),int((static[:,2]>0).sum()),int((dynamic[:,2]>0).sum()),dict(missing),flush=True)
    return result


def classify(slug,style,nearest):
    if style is None:return 'no design'
    if '窗板' in style:return 'daytime opening with shutter'
    if '白天开着' in style:return 'open by day'
    if any(k in style for k in ('没有门扇','没有门板','门洞','敞开','开着的一面','石拱','楼梯上来')):return 'open passage'
    if '门帘' in style or '布帘' in style:return 'fabric curtain'
    if slug=='star' and style in ('店门','自己家的大门','大堂的门','楼上住户的门'):return 'retracted pocket panels'
    if slug=='antler' and '推门' in style:return 'open side tracks'
    if min(nearest[:2])<1:return 'clear framed opening'
    return 'clear, panel not detected'


def report(src,before,after,folder):
    counts=Counter()
    reasons=Counter()
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'clearance.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(['district','gate_index','house','x','altitude','z','design','classification','before_static_triangles',
                      'before_open_leaf_triangles','interferences','after_static_triangles','after_open_leaf_triangles',
                      'left_clearance_m_capped_at_1','right_clearance_m_capped_at_1'])
        for district,total,_,_ in json.loads((src/'ledger.json').read_bytes()):
            old=json.loads((before/(district+'.json')).read_bytes())
            new=json.loads((after/(district+'.json')).read_bytes())
            assert len(old)==len(new)==total
            for prev,row in zip(old,new):
                slug,i,q,style,moving,fixed,leaf,_=row
                assert prev[:2]==row[:2] and prev[2][:8]==q[:8]
                counts['gates']+=1
                counts['static_before']+=int(prev[5][2]>0)
                counts['leaf_before']+=int(prev[6][2]>0)
                counts['both_before']+=int(prev[5][2]>0 and prev[6][2]>0)
                counts['remaining']+=int(fixed[2]>0 or leaf[2]>0)
                if moving:reason=('swing','slide','roll-up','split-slide')[q[8]]
                else:
                    reason=classify(slug,style,fixed)
                    reasons[reason]+=1
                    counts['unpanelled_before']+=int(prev[5][2]>0)
                out.writerow([slug,i,*q[:4],style,reason,int(prev[5][2]),int(prev[6][2]),';'.join(prev[7]),
                              int(fixed[2]),int(leaf[2]),min(fixed[0],leaf[0]),min(fixed[1],leaf[1])])
    print(counts,reasons)
    if counts['remaining']:raise ValueError('blocked openings')


if __name__=='__main__':
    root,lib,target=map(Path,sys.argv[1:4])
    reader=ctypes.CDLL(str(lib))
    target.mkdir(exist_ok=True,parents=True)
    for slug,count,_,_ in json.loads((e.out/'ledger.json').read_bytes()):
        if sys.argv[4:] and slug not in sys.argv[4:]:continue
        rows=region(slug,reader,root,e.out)
        assert len(rows)==count
        (target/(slug+'.json')).write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
