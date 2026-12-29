"""Measure individual stair treads directly against the shipped collision solids.
Run from repository root, Use Python + NumPy and the same #740 designs as the interior baker.
"""
import csv
import json
from pathlib import Path
from collections import Counter
import struct
import zlib
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/design/godot3d/homes/stair-review'


def solids(bank, row):
    payload = zlib.decompress(bank[row[8]:row[8]+row[9]])
    return decode(payload)


def decode(payload):
    offset = struct.unpack_from('<I', payload)[0]+4
    counts, records, *_ = json.loads(payload[4:offset])
    rows = np.frombuffer(payload,dtype='<f4',offset=offset).reshape(-1,20)
    keys = np.asarray([x for x in records if len(x)==2],int).reshape(-1,2)
    pointers = np.r_[0,np.cumsum(counts)][keys[:,0]]+keys[:,1]
    return rows[pointers],keys,rows,counts


def houses(slugs=()):
    for path in sorted((ROOT/'game/town/interior_data').glob('*.bin')):
        if path.stem=='cape' or (slugs and path.stem not in slugs):continue
        bank=path.read_bytes()
        head=struct.unpack_from('<I',bank)[0]+4
        entries=json.loads(bank[4:head])
        for row in entries:
            if path.stem=='crane' and row[0]=='13732':continue
            yield path.stem,row,memoryview(bank)[head:]


def stamp(data,keys):
    color=np.rint(data[:,12:15]*255.).astype(int) @ np.array([65536,256,1])
    box=keys[:,0]==0
    h=data[:,5]
    wood=(color==0x986741)|(color==0x896044)
    desert=(color==0xc5966a)|(color==0x916743)
    round_steps=(keys[:,0]==2)&(np.abs(h-.07)<.0001)&((color==0xc9aa78)|wood)
    treads=box&((wood&(h<.31))|(color==0xbc7456)|(color==0xb08355)|(color==0x916843)|desert)
    treads &= (h>.075)&(data[:,7]+h*.5>.01)&(~desert|(np.hypot(data[:,2],data[:,10])>.2))
    return treads,round_steps,color

def slices(q, keys):
    steps,circular,color=stamp(q,keys)
    ids=np.flatnonzero(steps|circular)
    if not len(ids):return
    heights=q[:,7]+q[:,5]*.5
    breaks=(np.diff(ids)>1)|(np.diff(heights[ids])<-.01)&(
        (abs(q[ids[:-1],5]-.2)<.0001)|(abs(q[ids[:-1],5]-.22)<.0001))
    breaks |= circular[ids[:-1]]!=circular[ids[1:]]
    for span in np.split(ids,np.flatnonzero(breaks)+1):
        if len(span)<5:continue
        if circular[span[0]]:
            assert len(span)%2==0
            yield 'arc',span.reshape(-1,2)
        else:
            order=np.argsort(heights[span],kind='stable')
            yield 'straight' if color[span[0]]==0xbc7456 else 'fold',span[order,None]


def frame(data):
    return data[:,[3,11]],data[:,[0,8]],data[:,[2,10]]


def points(data,indices):
    x,a,b=frame(data)
    if indices.shape[1]==1:return x[indices[:,0]]
    # Each step is two triangle prisms, each represented using two edge columns.
    return (x+(a-b)/3.)[indices].mean(axis=1)


def overlaps(q,keys,samples):
    x,a,b=frame(q)
    triangle=(keys[:,0]==2)
    radius=.5*(np.abs(a)+np.abs(b))
    radius[triangle]*=2.
    dx=samples[:,0,None]-x[:,0]
    dz=samples[:,1,None]-x[:,1]
    p,i=np.nonzero((abs(dx)<=radius[:,0]+.001)&(abs(dz)<=radius[:,1]+.001))
    det=a[i,0]*b[i,1]-a[i,1]*b[i,0]
    u=(dx[p,i]*b[i,1]-dz[p,i]*b[i,0])/det
    v=(dz[p,i]*a[i,0]-dx[p,i]*a[i,1])/det
    hit=np.where(triangle[i],(u>=-.0001)&(v<=.0001)&(u-v<=1.0001),
                 (np.abs(u)<=.5001)&(np.abs(v)<=.5001))
    hit &= (keys[i,0]!=1)|((u*u+v*v)<=.25)
    return p[hit],i[hit]


def ends(q,indices,pts):
    ii=indices[[0,-1],0]
    center,a,b=frame(q[ii])
    direction=pts[[0,-1]]-pts[[1,-2]]
    direction/=np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),1e-6)
    span=(np.abs((a*direction).sum(axis=1))+np.abs((b*direction).sum(axis=1)))*.5
    return center+direction*(span[:,None]+.105)


def audit(q,keys):
    top=q[:,7]+q[:,5]*.5
    bottom=q[:,7]-q[:,5]*.5
    for mode,ids in slices(q,keys):
        flags=[]
        levels=top[ids[:,0]]
        if np.max(np.diff(levels))>.295:flags.append('rise')
        pts=points(q,ids)
        if mode!='arc':
            probes=ends(q,ids,pts)
            matches,shapes=overlaps(q,keys,probes)
            for k,where in enumerate(['foot','head']):
                if not np.any(np.abs(top[shapes[matches==k]]-levels[[0,-1][k]])<=.295):
                    flags.append(where)
        p,i=overlaps(q,keys,pts)
        bad=(top[i]>levels[p]+.33)&(bottom[i]<levels[p]+1.61)
        if bad.any():flags.append('clearance')
        yield mode,ids,flags,i[bad]

def overrides(D):
    import sys
    from math import pi,cos,sin
    sys.path[:0]=[str(ROOT/'tools'/name) for name in ('town','shell','wheat')]
    from star_homes import designs
    from star_inside import Apt, floor
    from interior_bake import Home, designs as local_designs
    import large_plan
    from shapely.geometry import box

    class Public(Apt):
        def flight(self,q):
            a,b,c,d=q['范围']
            x,y,angle={'S':(a,b,0),'N':(c,d,pi),'W':(a,d,-pi/2),'E':(c,b,pi/2)}[q['口子']]
            w,l=(c-a,d-b) if q['口子'] in 'NS' else (d-b,c-a)
            n=q['级数']
            rise=q['升高']/n
            if q['式'] not in ('扶梯','直跑'):
                large_plan.stair(self,q)
                return
            for j in range(n):
                v=(j+.5)*l/n
                self.box(x+w*.5*cos(angle)-v*sin(angle),y+w*.5*sin(angle)+v*cos(angle),
                         (j+1)*rise-.092,w,l/n+.002,.184,'916843',ang=angle,solid=True)
            for u in (.048,w-.048):
                def pt(v,h):
                    return x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),v/l*q['升高']+h
                self.rod(pt(0,.95),pt(l,.95),.046,'50443e')
                for j in range(0,n+1,3):
                    self.rod(pt(l*j/n,0),pt(l*j/n,.95),.023,'988872')
            self.totals['steps']+=n

        def flat(self,r,f):
            current,height=floor(self.h,r,f)
            first=[len(m)//80 for m in self.mesh]
            fronts=[]
            holes=[]
            for s in self.h.get('楼梯',[]):
                if s['从哪边进'].startswith('后') and f<s['通到']:
                    fronts.append(s['范围'])
            for other in self.h['里面']:
                z=other.get('地板高',0)
                for q in other.get('楼梯',[]):
                    if '范围' not in q or not q.get('往上'):continue
                    if z+.01<current<=z+q['升高']+.01:
                        holes.append(dict(q,往上=False))
            own=[s for s in r.get('楼梯',[]) if '范围' in s and s.get('往上') and s.get('级数',0)>3]
            # Apertures include flights crossing a mezzanine and ones ending
            # on an upper storey with no reciprocal stair annotation.
            super().flat(dict(r,楼梯=holes+[dict(q,往上=False) for q in own]),f)
            for q in own:
                self.flight(q)
                a,b,c,d=q['范围']
                if not any(box(*k['范围']).intersection(box(a,b,c,d)).area>.01 for k in holes):
                    self.board((a,b,c,d),-.08,.08,'d5cdc0',solid=True)
            # Two narrow flats have the landing at the high-v side. Mirror
            # treads, nosings, balusters and guard lines together in the well.
            for a,b,c,d in fronts:
                for kind in (0,1):
                    m=np.frombuffer(self.mesh[kind],'<f4').reshape(-1,20)[first[kind]:]
                    j=(m[:,3]>=a-.015)&(m[:,3]<=c+.015)&(-m[:,11]>b-.015)&(-m[:,11]<d+.015)&(m[:,7]>current+.02)&(m[:,7]<current+height+1.2)
                    m[j,11]=-b-d-m[j,11]
                    if kind==1:
                        m[j,8:11]*=-1
                        m[j,2]*=-1
                        m[j,6]*=-1
                        m[j,10]*=-1
                    del m
            if f:
                for q in self.collider:
                    if len(q)!=5 or q[4]!=current:continue
                    for s in self.h.get('楼梯',[]):
                        a,b,c,d=s['范围']
                        if s['从哪边进'].startswith('后') and a-.01<=q[0]<=c+.01 and abs(q[1]-b)<.05:
                            q[1]=q[3]=d-.03

    for h in designs(D):
        key=str(h['编号'])
        if not h.get('里面'):continue
        if key not in ('6967','7036') and not any(q.get('楼梯') for q in h['里面']):continue
        for i,r in enumerate(h['里面']):
            if '跟哪一层一样' in r:
                h['里面'][i]={**h['里面'][r['跟哪一层一样']-1],**r}
        yield ('star',key),Public(h,'star').export()[0]

    # Lighthouse 199 formerly branched after the 3.2 m landing and
    # crossed its own spiral on the way to 8.6 m.
    for h in local_designs(D,'fogport'):
        if str(h['编号'])=='199':
            q=h['里面'][1]['楼梯'][0]
            assert q['升高']==5.4 and h['里面'][2]['地板高']==6.2
            q.update(升高=3.,级数=17)
            yield ('fogport','199'),Home(h,'fogport').export()[0]
            break

def extend(raw,slug,key):
    q,keys,rows,counts=decode(raw)
    offset=struct.unpack_from('<I',raw)[0]+4
    config=json.loads(raw[4:offset])
    rows=rows.copy()
    split=counts[0]
    pads=[]
    top=q[:,7]+q[:,5]*.5
    for mode,ids,flags,blockers in audit(q,keys):
        if slug=='oasis' and 'clearance' in flags:
            for s in set(blockers):
                kind,i=keys[s]
                assert kind==0 and abs(q[s,5]-.95)<.001
                rows[i,[0,3,10,11]]=[.12,-.62,.14,-6.07]
        for k,tag in enumerate(('foot','head')):
            if tag not in flags:continue
            pts=points(q,ids)
            d=pts[-1]-pts[-2] if k else pts[0]-pts[1]
            cardinal=np.argmax(np.abs(d))
            assert abs(d[1-cardinal])<.001 and abs(d[cardinal])>.001
            d=np.sign(d[cardinal])*np.eye(2)[cardinal]
            e=ends(q,ids,pts)[k]-d*.105
            i=ids[-1 if k else 0,0]
            y=top[i] if k else 2*top[i]-top[ids[1,0]]
            s=np.arange(.014,10.2,.02)
            p,h=overlaps(q,keys,e+d*s[:,None])
            cover=s[p[abs(top[h]-y)<.05]]
            length=max(.13,float(cover.min())+.01) if len(cover) else 1.12
            x,z=e+d*length*.5
            w=abs(q[i,8])+abs(q[i,10]) if cardinal==0 else abs(q[i,0])+abs(q[i,2])
            dx,dz=(length,w) if cardinal==0 else (w,length)
            pads.append([dx,0,0,x,0,.14,0,y-.073,0,0,dz,z,.68,.49,.31,0.,.68,.49,.31,1.])
    if pads:
        rows=np.concatenate([rows[:split],pads,rows[split:]])
        config[1].extend([[0,split+i] for i in range(len(pads))])
        config[0][0]+=len(pads)
    head=json.dumps(config,separators=(',',':')).encode()
    return struct.pack('<I',len(head))+head+rows.astype('<f4').tobytes()


def inspect(raw):
    q,idx,*_=decode(raw)
    flights=list(audit(q,idx))
    return len(flights),sum(len(ids) for _,ids,_,_ in flights),[a for _,_,f,_ in flights for a in f]

def main(D):
    patches=dict(overrides(D))
    index={}
    buffer=bytearray()
    OUT.mkdir(exist_ok=True,parents=True)
    head='district,id,x,z,altitude,levels,flights,treads,before,after,patched'.split(',')
    stats=[]
    for slug,row,bank in houses():
        key=row[0]
        orig=zlib.decompress(bank[row[8]:row[8]+row[9]])
        raw=patches.get((slug,key),orig)
        if row[11]>1 or row[14]>0:
            n,steps,before=inspect(orig)
            if raw!=orig:n,steps,flags=inspect(raw)
            else:flags=before
            if flags:
                raw=extend(raw,slug,key)
                n,steps,flags=inspect(raw)
            if row[11]>1 and not n:flags=before=['no-flight']
        else:
            n=steps=0
            before=flags=[]
        if raw!=orig:
            block=zlib.compress(raw,7)
            index[slug+'/'+key]=[len(buffer),len(block),len(raw),row[10],row[9]]
            buffer.extend(block)
        stats.append([slug,key,row[1],row[3],row[2],row[11],n,steps,' '.join(before),' '.join(flags),int(raw!=orig)])
    for file,items in [('audit',stats),('issues',[r for r in stats if any(r[-3:])])]:
        with (OUT/(file+'.csv')).open('w',newline='',encoding='utf-8') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(head)
            writer.writerows(items)
    meta=json.dumps(index,separators=(',',':')).encode()
    (ROOT/'game/town/stair_fixes.bin').write_bytes(struct.pack('<I',len(meta))+meta+buffer)
    print(len(stats),sum(s[6] for s in stats),sum(s[7] for s in stats),len(index),len(buffer))
    for col in (-3,-2):
        print(Counter((s[0],i) for s in stats for i in s[col].split()))


if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]))
