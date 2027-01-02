"""Bake only the 740 oasis approach pages. Input is 铁轨新的高度.json."""
from pathlib import Path
import sys,json,zlib,struct
import numpy as np
folder = Path("game/terrain/rails")
dest = folder.parent/'stations'
def read(path):
    return json.loads(path.read_bytes())

def data(i):
 row=read(folder/'lines.json')[i]
 with (folder/f'line_{row[3]:02d}.bin').open('rb') as file:
  file.seek(row[4]);raw=zlib.decompress(file.read(row[5]))
 parts=[];p=24
 for k,(n,d) in enumerate(zip(struct.unpack_from("<6I",raw),[3,3,4,3,16,16])):
  parts.append(np.frombuffer(raw,"<i4" if k==3 else "<f4",n//4,p).reshape(-1,d))
  p+=n
 return np.array(row[:3]),parts

def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def cut(parts,center):
    v,n,c,idx=parts[:4]
    x=v[:,0]+center[0]
    # Loose stones extend 5.7 m past each rail cut, but the solid
    # bed in the supplied -5 and 4 surfaces ends with the rails.
    left,right=14150.,14306.
    keep=((x<left)[idx].any(1)|(x>right)[idx].any(1))
    idx=idx[keep]
    used,remap=np.unique(idx.ravel(),return_inverse=True)
    x=np.where((x>left)&(x<right),np.where(x<14228,left,right),x)
    v[:,0]=x-center[0]
    return [v[used],n[used],c[used],remap.astype('<i4')]


def bake(spec):
    X,Z=np.mgrid[13895:14452,8152:8245]
    grade=np.zeros((*X.shape,2),'<f4')
    def layer(y,w):
        grade[:,:,0]=np.where(w>0,y,grade[:,:,0])
        grade[:,:,1]=np.maximum(grade[:,:,1],w)
    def box(x0,x1,z0,z1,value,edge=4):
        dist=np.maximum.reduce([x0-X,X-x1,z0-Z,Z-z1])
        w=1.-ramp(dist,0,edge)
        grade[:,:,0]=np.where(grade[:,:,1]>0,grade[:,:,0]*(1.-w)+value*w,value)
        grade[:,:,1]=np.maximum(w,grade[:,:,1])
    pages=[]
    for i in (14,15,16,17,18,19,20,170,171,172,173,324,325):
        center,parts=data(i)
        v,n,c,idx,a,b=parts
        south=i>=324
        line=np.array(spec["南环线" if south else "横贯线和三条待避线"])
        q=v+center
        top=q[c[:,2]>.48]
        # Rail tops are emitted left strip then right strip, one quad per span.
        samples=top.reshape(2,-1,4,3).mean(0)
        axis=np.vstack((samples[:,[0,3]].mean(1),samples[-1,[1,2]].mean(0)))
        def height(x):
            return np.interp(x,line[:,0],line[:,1])
        def weight(x):
            return ramp(x,13948,13961) if south else ramp(x,13896,13902)*ramp(x,14448,14442)
        def delta(x):
            return weight(x)*(height(x)-np.interp(x,axis[:,0],axis[:,1]))
        mask=(X>=axis[0,0]-1)&(X<axis[-1,0]+1)
        road=np.interp(X,axis[:,0],axis[:,2])
        dist=abs(Z-road)
        layer(height(X)-.92,mask*weight(X)*(1.-ramp(dist,2.3,6.8))*(1.-ramp(X,14334,14340)*ramp(X,14363,14357)))
        v=v.copy()
        v[:,1]+=delta(q[:,0])
        # Eliminate rounding at the rail joints themselves.
        end=(q[:,0]>=14144)&(q[:,0]<=14312)&(c[:,2]>.48)
        v[end,1]=84.85-center[1]
        # Seat the legacy ballast beneath the supplied loose stones.
        bed=(c[:,0]>.2)&(c[:,2]<.48)
        joint=ramp(q[:,0],14134.,14144.)*ramp(q[:,0],14322.,14312.)
        # Match the package's rail centres (+/- .7525) and its solid
        # bed section (+/- 1.75 at the shoulder, +/- 2.90 at the foot).
        offset=q[:,2]-np.interp(q[:,0],axis[:,0],axis[:,2])
        lateral=np.interp(abs(offset),[1.45,1.9,2.6],[1.75,2.18,2.9])
        v[:,2]+=np.sign(offset)*joint*np.where(bed,lateral-abs(offset),.0325)
        profile=np.interp(abs(offset),[1.45,1.9,2.6],[84.61,84.326,83.85])
        v[bed,1]+=joint[bed]*(profile[bed]-center[1]-v[bed,1])
        fields=cut([v,n,c,idx],center)
        for props in (a,b):
            x=props[:,3]+center[0]
            field=props.copy()
            field[:,7]+=delta(x)
            fields.append(field[(x<14150.)|(x>14306.)])
        buf=struct.pack('<6I',*(f.nbytes for f in fields))+b''.join(f.tobytes() for f in fields)
        payload=zlib.compress(buf,6)
        pages.append(struct.pack('<III',i,len(buf),len(payload))+payload)
    box(14144,14312,8192,8237,83.93,7)
    box(14187,14271,8172,8192,85.78)
    box(14258,14273,8171,8183,85.62)
    box(14190,14269,8163,8171,87.26+.35*np.clip((14202.-X)/12,0,1),5)
    box(14187,14189,8175,8191,85.91,3)
    box(14273,14275,8176,8182,85.9,3)
    dist=abs(Z-8160.1-(X-14149)*.1-3*ramp(X,14177,14190))
    layer(np.interp(X,[14149,14177,14190],[89.5,88.5,87.75])-.13,
          ramp(X,14148,14156)*(X<14190)*(1-ramp(dist,7,10)))
    (dest/'oasis_track.bin').write_bytes(grade.tobytes())
    (dest/'oasis_pages.bin').write_bytes(b''.join(pages))


if __name__=='__main__':
    bake(read(Path(sys.argv[1])))
