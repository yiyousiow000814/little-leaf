"""B27, run from the repo root with the folder written by sample.gd.
Only subdivide arcs near measured contact points. Reuse original surface
indices at the perimeter, including duplicate positions at UV seams.
"""
from pathlib import Path
import sys, json, struct
import numpy as np
from scipy.spatial import cKDTree

sys.argv.append("--clearance")
sys.path.insert(0,"docs/design/godot3d/homes/limbs/door")
import proof as b

folder=b.out
hits=folder/"hits.json"
if not hits.exists():
    hits.write_text(json.dumps(b.survey(),default=float))
by_mesh={}
for r in json.loads(hits.read_text()):
    if r[1]=="field":
        by_mesh.setdefault(r[2],[]).append(r[5:8])

def norm(x):
    return np.linalg.norm(x,axis=-1)

def refine(v,tri,contacts):
    # Bisect marked edges on both sides, even across the bark UV seam.
    tree=cKDTree(contacts)
    centres=v[tri].mean(1)
    rad=norm(v[tri]-centres[:,None]).max(1)
    use=np.flatnonzero(tree.query(centres,distance_upper_bound=max(rad)+2.7)[0]<rad+2.7)
    base=tri[use].copy()
    pairs=[]
    for _ in range(12):
        edges=base[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
        a,c=v[edges[:,0]],v[edges[:,1]]
        size=norm(a-c)
        idx=np.flatnonzero(size>.21)
        idx=idx[tree.query((a[idx]+c[idx])*.5)[0] < size[idx]*.5+1.87]
        if not len(idx):
            break
        cut,rev=np.unique(np.sort(edges[idx],1),axis=0,return_inverse=True)
        mark=np.full(len(edges),-1)
        mark[idx]=len(v)+rev.ravel()
        mark=mark.reshape(-1,3)
        pairs.append(cut)
        v=np.vstack((v,v[cut].mean(1)))
        count=(mark>=0).sum(1)
        tiles=[base[count==0]]
        for j in range(3):
            i,k=(j+1)%3,(j+2)%3
            one=(count==1)&(mark[:,j]>=0)
            two=(count==2)&(mark[:,k]<0)
            for mask,patterns in ((one,((j,3+j,k),(3+j,i,k))),
                                  (two,((j,3+j,k),(3+j,i,3+i),(3+j,3+i,k)))):
                m=np.c_[base[mask],mark[mask]]
                tiles.extend(m[:,pat] for pat in patterns)
        m=np.c_[base[count==3],mark[count==3]]
        tiles.extend(m[:,pat] for pat in ((0,3,5),(3,1,4),(5,4,2),(3,4,5)))
        base=np.vstack(tiles)
    return v,use,base,np.vstack(pairs)

# Six signed face distances, positive outside. Endpoint walls are internal
# to a flight and must never be used to project an interior vertex.
tang=np.c_[b.along,np.zeros(len(b.mid))]
side=np.c_[b.lateral,np.zeros(len(b.mid))]
up=np.array([0.,0.,1.])-tang*(b.vector[:,2]/b.length)[:,None]
dirs=np.stack([side,-side,up,-up],1)
radius=np.stack([b.half,b.half,np.ones(len(b.mid)),np.ones(len(b.mid))],1)
radius[b.rid<-1000,2:]=1.235
tree=cKDTree(b.mid)

def conflict(v,tri):
    p=v[tri]
    centres=p.mean(1)
    r=norm(p-centres[:,None]).max(1)+1.97
    i=np.flatnonzero(tree.query(centres,distance_upper_bound=r.max())[0]<=r)
    if not len(i):
        return [],[]
    raw=tree.query_ball_point(centres[i],r[i])
    faces=np.repeat(i,[len(s) for s in raw])
    slots=np.concatenate(raw)
    d=p[faces]-b.mid[slots,None]
    u=(d*tang[slots,None]).sum(-1)
    margins=np.einsum('ijk,ilk->ijl',d,dirs[slots])-radius[slots,None]
    ok=(np.min(margins,axis=1)<.052).all(1)&(u.min(1)<b.length[slots]*.5+.02)&(u.max(1)>-b.length[slots]*.5-.02)
    return faces[ok],slots[ok]

def clear_skin(p):
    # Min over all nearby swept segments. Include round ends to cover
    # joints. Blend into the surrounding bark over 60 cm, keeping the
    # outer layers ordered along the normal of the rounded profile.
    q=p.copy()

    for step in range(5):
        update=np.zeros_like(p)
        for start in range(0,len(q),10000):
            pts=q[start:start+10000]
            ds,ii=tree.query(pts,k=12,distance_upper_bound=2.8)
            row,j=np.where(np.isfinite(ds))
            if not len(row):continue
            s=ii[row,j]
            v=pts[row]-b.mid[s]
            length=b.length[s]*.5
            d=(v*tang[s]).sum(1).clip(-length,length)
            v-=b.vector[s]*(d/b.length[s])[:,None]
            # Smooth arch, including the surface beneath the walking boards.
            # 1.24 x 1.44 radii contain the 0.75 x 1.00 half box plus
            # room for the stone threshold and the projection chord.
            v[:,2]+=.08
            r=norm(v[:,:2])
            h=radius[s,2]+.44
            w=b.half[s]+.49
            rho=((r/w)**2.55+np.abs(v[:,2]/h)**2.55)**(1/2.55)
            best=np.full(len(pts),10.)
            np.minimum.at(best,row,rho)
            keep=np.flatnonzero(rho==best[row])
            u=start+row[keep]
            distance=norm(v[keep])
            gap=distance/np.maximum(rho[keep],1e-6)-distance
            # Smoothly compress 60 cm of adjacent bark without folding
            # the moss and UV seams back over the new lip.
            if step==0:
                move=gap.clip(0.)+.14*np.clip(1.+gap/.60,0.,1.)**3
                move-=.09*np.minimum(1.,gap.clip(0.)/.6)
            else:
                move=(gap+.012).clip(0.)
            update[u]=v[keep]*(move/np.maximum(1.e-7,distance))[:,None]
        q+=update
        if step and norm(update).max()<.002:break
    return q

def push(v,tri):
    active,remap=np.unique(tri,return_inverse=True)
    loc,idx=np.unique(v[active],axis=0,return_inverse=True)
    faces=idx.ravel()[remap.ravel()].reshape(-1,3)
    orig=loc.copy()
    loc=clear_skin(loc)
    fi,s=conflict(loc,faces)
    keep=np.ones(len(faces),bool)
    if len(fi):
        # A complete section spanning the centre line has two opposite
        # sides. Do not bridge the newly cleared passage with a stretched
        # triangle between them.
        for i,j in zip(fi,s):
            t=loc[faces[i]]-b.mid[j]
            z=radius[j,2]+.052
            if len(b.box(t@np.vstack((tang[j],side[j],up[j])).T,
                    [(0,-b.length[j]/2-.005,b.length[j]/2+.005),
                     (1,-b.half[j]-.052,b.half[j]+.052),(2,-z,z)])):
                keep[i]=False
    v[active]=loc[idx.ravel()]
    return keep,norm(loc-orig).max()

# The four supplied room linings close the back of each recess. Keep
# boughs behind them. The same survey coordinates build bough_hollows.py.
import subprocess
import shapely as sh
def linings():
    package = "e39e57500cd7efa47152454571257908632b60ab:docs/design/world/codex/精灵森林/古树/屋子/房子/住家.json"
    for house in json.loads(subprocess.check_output(["git","show",package])):
        if house["编号"] not in (1115,1123,1144,1146):continue
        pos=house["位置"]
        frame=np.array([pos["往右"],pos["往屋里"]])
        for level in house["里面"]:
            shape=sh.Polygon(np.array(level["里面的边"])@frame+pos["门面正中"]).buffer(.115)
            sh.prepare(shape)
            bottom=pos["一楼地板海拔"]+level["底"]
            yield shape,bottom-.10,bottom+level["层高"]+.07
rooms=list(linings())

def room_contacts(v,tri):
    for shape,y,z in rooms:
        x0,n0,x1,n1=shape.bounds
        lo=np.array([x0,n0,y])
        hi=np.array([x1,n1,z])
        if np.any(v.min(0)>hi) or np.any(v.max(0)<lo):continue
        pts=v[tri]
        selected=(pts.min(1)<=hi).all(1)&(pts.max(1)>=lo).all(1)
        if selected.any():
            # Add an interior sampling grid for the backing, not a
            # bounding box that would break into the adjacent dwelling.
            return True
    return False

def lining_samples():
    xyz=[]
    for shape,y,z in rooms:
        x0,n0,x1,n1=shape.bounds
        a=np.mgrid[x0:x1:.75,n0:n1:.75,y:z:.75].reshape(3,-1).T
        xyz.append(a[sh.contains_xy(shape,a[:,0],a[:,1])])
    return np.vstack(xyz)

def clear_lining(v,t):
    keep=np.ones(len(t),bool)
    centre=v[t].mean(1)
    for shape,y,z in rooms:
        valid=(centre[:,2]>y)&(centre[:,2]<z)
        keep[valid]&=~sh.contains_xy(shape,*centre[valid,:2].T)
    return keep

def build():
    for key,v,tri in b.batches():
        rooms_here=room_contacts(v,tri)
        if key not in by_mesh and not rooms_here:continue
        before=len(v)
        contacts=np.asarray(by_mesh.get(key,[])).reshape(-1,3)
        if rooms_here:contacts=np.vstack([contacts,lining_samples()])
        v,use,patch,pairs=refine(v,tri,contacts)
        left,move=push(v,patch)
        print(key,len(use),len(patch),int((~left).sum()),round(move,2),flush=True)
        if rooms_here:left &= clear_lining(v,patch)
        patch=patch[left]
        coords=(v[:,[0,2,1]]-b.xform[key]).astype('<f4')
        with (folder/(key+'.cut')).open('wb') as f:
            f.write(struct.pack('<5i',before,len(tri),len(pairs),len(use),len(patch)))
            for a in (pairs,use,patch):
                f.write(a.astype('<i4').tobytes())
            f.write(coords.tobytes())

if __name__=='__main__':
    build()
