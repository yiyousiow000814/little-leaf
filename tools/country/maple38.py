"""Rebuild only #740's four terminal approaches, two vault blocks and internal cuts.
Run on the pre-station archives or repeat on their already patched versions.
"""
from pathlib import Path
import io, json, struct, subprocess, zlib
import numpy as np

TER=Path('game/terrain')
def source(path):
    return json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
                        'c99e56ce3:docs/design/world/codex/'+path]))
def data(file):return json.loads((TER/file).read_bytes())
def save(file,p): (TER/file).write_bytes(json.dumps(p,separators=(',',':')).encode())

TABLE={int(k):np.array(v) for k,v in source('共用/火车加宽/枫林中央站轨高.json')['轨道'].items()}
PAGES={21:10,22:10,23:11,24:11,25:12,26:12,392:31,393:31}
BORES={0:10,1:12,23:31}
def curve(x,route,old):
    xx,before,after=TABLE[route].T
    y=np.interp(x,xx,after)
    # The building fixes the exact ends of the flat; previous / next stations
    # of the existing loft bracket those ends by <=3m. No XY movement.
    y=np.where((x>=24780)&(x<24879),11.30,y)
    # 31 joins an existing 13.5649 m railhead 25 cm east of the first sample.
    if route==31:y=np.maximum(y,13.565-0.0628*(x-24735.25))
    return np.where((x>24737)&(x<(24964 if route==31 else 24935)),y-old,0.)

def load(row):
    x,y,z,arc,off,sz,n=row
    with (TER/'rails'/f'line_{arc:02}.bin').open('rb') as f:
        f.seek(off)
        raw=zlib.decompress(f.read(sz))
        assert len(raw)==n
    arrays=[]
    j=24
    for i,num in enumerate(struct.unpack_from('<6I',raw)):
        arrays.append(np.frombuffer(raw,dtype='<f4' if i!=3 else '<u4',offset=j,
                       count=num//4).reshape(-1,[3,3,4,3,16,16][i]).copy())
        j+=num
    return arrays

def heads(a,origin):
    sel=np.flatnonzero((np.rint(a[2][::4,:2]*255)==[124,128]).all(1))
    q=a[0].reshape(-1,4,3)+origin
    one,two=np.split(q[sel],2)
    left=.5*(one[:,[0,1]]+one[:,[3,2]])
    right=.5*(two[:,[0,1]]+two[:,[3,2]])
    return sel,left,right

def rails(index=None):
    write=index is None
    if write:index=data('rails/lines.json')
    if all(index[i][3]==2 for i in PAGES):
        # Rebuild from the original rods, rather than adding a delta to already
        # pitched ties or previously cropped conductors.
        base=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
                        '72004d762:game/terrain/rails/lines.json']))
        for i in PAGES:index[i]=base[i]
    if write:assert all(q[3]!=2 for q in index), "Use rail36_pack.py for the combined archive"
    result={}
    out=bytearray()
    for i,line in PAGES.items():
        row=index[i]
        origin=np.array(row[:3])
        a=load(row)
        sel,l,r=heads(a,origin)
        mid=(l+r)*.5
        delta=curve(mid[:,:,0],line,mid[:,:,1])
        # Match profile sections, including on curves. Applying one vertical
        # translation to the whole cross-section preserves the existing cant.
        q=a[0].reshape(-1,4,3)
        start=sel[0]-7*len(mid) # 3 ballast strips, then 4 head side strips
        assert start>=0 and np.all(sel[len(mid):]==sel[:len(mid)]+9*len(mid))
        end=start+21*len(mid)
        assert end<=len(q)
        grid=q[start:end].reshape(21,len(mid),4,3)
        grid[:,:,:,1]+=delta[:,[0,1,1,0]]
        n=np.cross(q[:,2]-q[:,0],q[:,1]-q[:,0])
        a[1][:]=np.repeat(n/np.maximum(1.e-12,np.linalg.norm(n,axis=1)[:,None]),4,axis=0)
        order=mid[:,:,0].ravel().argsort()
        def shift(x):return np.interp(x,mid[:,:,0].ravel()[order],delta.ravel()[order])
        ties=a[4]
        x=ties[:,3]+origin[0]
        ties[:,7]+=shift(x)
        slope=(shift(x+.25)-shift(x-.25))/.5
        ties[:,4]+=ties[:,0]*slope
        ties[:,1]-=ties[:,5]*slope
        wires=a[5]
        x=wires[:,3]+origin[0]
        # Remove the contact conductor for the entire underground chamber,
        # rather than shortening it into the girder envelope.
        keep=(x<24755)|(x>24885)
        wires[:,7]+=shift(x)
        wires[:,5]+=shift(x+wires[:,1]/2)-shift(x-wires[:,1]/2)
        a[5]=wires[keep]
        raw=struct.pack('<6I',*[v.nbytes for v in a])+b''.join(v.tobytes() for v in a)
        result[i]=raw
        if not write:continue
        packed=zlib.compress(raw,6)
        row[3:]=[2,len(out),len(packed),len(raw)]
        out.extend(packed)
    if not write:return result
    (TER/'rails/line_02.bin').write_bytes(out)
    save('rails/lines.json',index)

def clip(tri,x,s):
    poly=[]
    for a,b in zip(tri,np.roll(tri,-1,axis=0)):
        if (a[0]-x)*s>=0:poly.append(a)
        if (a[0]-x)*(b[0]-x)<0:poly.append(a+(b-a)*((x-a[0])/(b[0]-a[0])))
    return [[poly[0],poly[j-1],poly[j]] for j in range(2,len(poly))]

def tunnel():
    bores=data('tunnels/bore.json')
    if abs(bores[0][len(bores[0])//2][2]-11.30)<.001:return
    curves={}
    for i,line in BORES.items():
        v=np.array(bores[i])
        curves[i]=v.copy()
        v[:,2]+=curve(v[:,0],line,v[:,2])
        bores[i]=v.round(4).tolist()
    blocks=data('tunnels/blocks.json')
    stone=TER/'tunnels/stone.bin'
    original=stone.read_bytes()
    dest=bytearray()
    for idx,b in enumerate(blocks):
        offset,size,n=b[:3]
        packed=original[offset:offset+size]
        if idx in (28,29):
            raw=np.frombuffer(zlib.decompress(packed),'<f')
            q=np.column_stack([raw[:n*3].reshape(n,3),raw[n*3:n*6].reshape(n,3),
                               raw[n*6:].reshape(n,4)]).reshape(-1,3,10)
            # Walls, lights, drains and the invert travel together. Group each
            # prism by its bore. Never lower the overlying street or square.
            for i,line in BORES.items():
                p=curves[i]
                center=q[:,:,2].mean(1)
                sel= (center<7213.5 if i==23 else center>7228.1 if i==1 else (center>=7213.5)&(center<=7228.1))
                x=q[sel,:,0]
                q[sel,:,1]+=curve(x,line,np.interp(x,p[:,0],p[:,2]))
            if idx==28:
                parts=[]
                lo,hi=q[:,:,0].min(1),q[:,:,0].max(1)
                parts.append(q[(hi<=24760)|(lo>=24880)])
                for x,s in [(24760,-1),(24880,1)]:
                    for t in q[(lo<x)&(hi>x)]:parts.append(np.asarray(clip(t,x,s)))
                q=np.concatenate(parts)
            points=q[:,:,:3]
            b[2:]=[len(q)*3,*np.floor(points.min((0,1)).astype(float)*1000)/1000,
                    *np.ceil(points.max((0,1)).astype(float)*1000)/1000]
            raw=b''.join(a.astype('<f').tobytes() for a in (points,q[:,:,3:6],q[:,:,6:]))
            packed=zlib.compress(raw,5)
        b[:2]=[len(dest),len(packed)]
        dest+=packed
    stone.write_bytes(dest)
    save('tunnels/blocks.json',blocks)
    save('tunnels/bore.json',bores)

def atrium():
    seams=data('tunnels/seams.json')
    known={tuple(q) for q in seams}
    # Prevent streaming-tile skirts from cutting vertically through the platforms.
    for x in range(24757,24884):
        for z in range(7200,7241):
            if (x-3)%96!=0 and (z-3)%96!=0:continue
            if (x,z) not in known:seams.append([x,z])
    save('tunnels/seams.json',seams)
    # No new heights. The three holes are entirely inside the existing hall.
    path=TER/'atlas/32_9.bin'
    src=io.BytesIO(path.read_bytes())
    for i in range(2):src.seek(struct.unpack('<II',src.read(8))[1],1)
    base=src.getvalue()[:src.tell()]
    n,size=struct.unpack('<II',src.read(8))
    cut=np.frombuffer(zlib.decompress(src.read(size)),np.uint8).reshape(769,769).copy()
    for dx0,z0,dx1,z1 in [(-10,9,10,14),(-12,16,12,30)]:
        cut[7196+z0-6915:7196+z1-6915+1,24820+dx0-24579:24820+dx1-24579+1]=255
    c=zlib.compress(cut.tobytes(),6)
    path.write_bytes(base+struct.pack('<II',n,len(c))+c+src.read())

if __name__=='__main__':
    from rail36_pack import pack
    pack()
    tunnel()
    atrium()
