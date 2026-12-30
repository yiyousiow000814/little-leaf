"""Fenglin public stair clearances. Read existing entrance and façade overlays first."""
import numpy as np
from flight_clearance import PLACES,meshes,encode
from through_walk import Source
import through_walk as tw

tw.REV="fcb84282189b6f5a164e5988619fcac5545e4450"
db=Source()
H={int(h["编号"]):h for h in db.read("枫林城/房子设计/大房子/大房子.json")}
db.close()
def axes(k):
 p=H[k]["位置"]
 return np.array([p['往右'],p['往屋里']]),np.array(p["门面正中"]),p["一楼地板海拔"]
def project(k,t):
 ax,origin,h=axes(k)
 X=(t[:,:,[0,2]]-origin)@ax.T
 alt=t[:,:,1]-h
 return np.stack((X[:,:,0],X[:,:,1],alt),axis=-1)

def trim(k,t,boxes):
    # Split only the surfaces crossing the named openings. Keep the same
    # winding and vertex colours on all remaining fragments.
    mask=np.zeros(len(t),bool)
    output=[]
    for lo,hi in boxes:
        v=project(k,t)
        relevant=((v.max(1)>lo)&(v.min(1)<hi)).all(1)
        for i in np.where(relevant)[0]:
            assert not mask[i]
            ring=np.column_stack((t[i],v[i]))
            for j in range(3):
                for sign,edge in [(1,lo[j]),(-1,hi[j])]:
                    if not len(ring):break
                    h=sign*(ring[:,10+j]-edge)
                    out=[]
                    keep=[]
                    for n,p in enumerate(ring):
                        if (h[n-1]<0)!=(h[n]<0):
                            q=ring[n-1]+(p-ring[n-1])*h[n-1]/(h[n-1]-h[n])
                            keep.append(q);out.append(q)
                        (out if h[n]<0 else keep).append(p)
                    for z in range(2,len(out)):
                        f=np.array([out[0],out[z-1],out[z]],dtype="<f4")[:,:10]
                        a,b=f[1:,:3]-f[0,:3]
                        if np.linalg.norm(np.cross(a,b))>1e-7:output.append(f)
                    ring=np.array(keep)
            mask[i]=True
    return mask,output

def sill(k):
    axes2,xz,h=axes(k)
    ring=np.array([[-.53,-.29],[.53,-.29],[.53,.07],[-.53,.07]])@axes2+xz
    top=np.column_stack((ring[:,0],np.full(4,h-.202),ring[:,1]))
    low=top-[0,.26,0]
    def face(a,b,c):
        n=np.cross(c-a,b-a)
        n/=np.linalg.norm(n)
        return np.array([[*p,*n,165/255,157/255,142/255,1] for p in [a,b,c]],dtype="<f4")
    f=[face(top[0],top[2],top[1]),face(top[0],top[3],top[2])]
    for j in range(4):
        f.extend([face(low[j-1],top[j-1],top[j]),face(low[j-1],top[j],low[j])])
    return f

OPS={
    # The staircase chamber already has its own two doors and walls.
    155:{"Walls":[([2.1,.45,-.01],[2.4,7.55,5.6]),([2.4,.42,5.65],[8.58,7.58,5.75])],
         "Timber":[([2.4,.42,5.65],[8.58,7.58,5.75])]},
    156:{"Walls":[([1.7,.45,-.01],[2.,5.55,3.7]),([2.,.42,3.8],[6.58,5.58,3.9])],
         "Timber":[([2.,.42,3.78],[6.58,5.58,4.9])]},
    16582:{"Timber":[([8.50,.35,-.1],[9.5,1.1,2.15])]},
    1996:{"Stone":[([-.54,-.2,-.43],[.54,.2,.31])]},
}
def straighten(m,t):
    # The old tier widths (9.00, 8.41 ... 6.05) cut through the surveyed
    # upper rooms. Restore 9 m throughout. Translate fascia profile and
    # corner posts intact; extend the spans between the corner posts.
    ranges={"Timber":[374,774,1174,1574,1974,2322],
            "Walls":[12,24,36,48,60,70], "Roofs":[0,0,0,0,0,160],
            "Paint":[14,34,54,70,90,104], "Windows":[6,10,14,22,26,28]}
    assert len(t)==dict(Timber=2393,Walls=80,Roofs=160,Paint=109,Windows=34)[m]
    p=project(173,t)
    mask=np.zeros(len(t),bool)
    omit=np.zeros(len(t),bool)
    if m=="Walls":
        # These are complete slabs on the previous storey grid, not
        # walking surfaces. The interiors already have cut-out floors.
        omit=(np.ptp(p[:,:,2],axis=1)<.001)&(p[:,0,2]>2.9)&(p[:,0,2]<15.3)
        assert omit.sum()==20
    basis=axes(173)[0]
    out=t.copy()
    offsets=ranges[m]
    for n,(start,end) in enumerate(zip(offsets,offsets[1:]),1):
        if not end:continue
        section=p[start:end]
        assert section[:,:,2].min()>n*18.2/6-.36
        assert section[:,:,2].max()<(n+1)*18.2/6+.71
        inset=.295*n
        local=section[:,:,:2]-[.004,4.502]
        delta=inset*np.clip(local/(4.5-inset-.53),-1.,1.)
        out[start:end,:,[0,2]]+=delta@basis
        mask[start:end]=True
    return mask|omit,out[mask&~omit]

def build():
    updates={}
    for k,m,a,t in meshes("maple",list(OPS)+[173],{"Timber","Walls","Stone","Roofs","Paint","Windows"}):
        if k==173 and m!="Stone":
            mask,output=straighten(m,t)
        elif m in OPS.get(k,{}):
            mask,output=trim(k,t,OPS[k][m])
            if k==1996:output.extend(sill(k))
        else:continue
        if mask.any():
            print(k,m,a,len(t),mask.sum(),len(output))
            updates[a]=np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist(),[(-1,np.asarray(output,dtype='<f4'))] if len(output) else []
    (PLACES/'maple_halls.bin').write_bytes(encode([],updates))
if __name__=='__main__':build()
