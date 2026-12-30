"""Build the 2312 courtyard from the shop survey and authored GLBs.
Run snowgate_steps.py and snowgate_fence.py afterwards.
"""
from pathlib import Path
import sys, json, zlib, struct
import numpy as np
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from snowgate_grade import T, X, Z, ease
from park_models import parse


def survey(s):
    data=s/'防滑链铺院子/数据'
    def load(name):
        return np.loadtxt(data/(name+'.csv'),skiprows=1,delimiter=',')
    pts=load('院子地面')
    inner,outer=load('人行道内边线'),load('路缘石外边线')
    x=np.linspace(6744,6794.30,118)
    h=np.interp(x,inner[:,0],inner[:,2])
    z=np.interp(x,inner[:,0],inner[:,1])
    # Include the exact back of paving, not a half-metre sawtooth.
    pts=pts[(pts[:,1]<np.interp(pts[:,0],x,z)-.045)&
            (pts[:,0]<6801.15-.355*(pts[:,1]-1203.05))]
    rim=np.column_stack((x,z,h,np.zeros(len(x))))
    pts=np.vstack([pts,rim])
    return pts,inner,outer


def lower(s,ground,changed):
    pts,inner,outer=survey(s)
    x,z,y,_=pts.T
    cloud=LinearNDInterpolator(pts[:,:2],y)
    heights=cloud(X,Z)
    bank=np.interp(X,inner[:,0],inner[:,1])-Z
    road=np.interp(X,inner[:,0],inner[:,2])
    mask=np.isfinite(heights)&(bank>=0)
    ground[mask]=heights[mask]-.095
    walk=(X>6735)&(X<6800)&(bank<.55)&(bank>-3.6)
    ground[walk]=np.minimum(ground[walk],road[walk]-.18)
    changed[mask|walk]=True
    # Suppress only the hard-edged lot imprint, not roadside snow.
    page=T/'cover/pages/8_1.bin'
    raw=page.read_bytes()
    w=int.from_bytes(raw[:4],'little')*768
    cover=np.frombuffer(zlib.decompress(raw[4:]),np.uint8).reshape(w,w,4).copy()
    j,i=np.mgrid[400*w//768:460*w//768,590*w//768:660*w//768]
    x,z=6147+i*768/w,771+j*768/w
    inside=np.isfinite(cloud(x,z))&(z<np.interp(x,inner[:,0],inner[:,1]))
    cover[j[inside],i[inside]]=0
    page.write_bytes(raw[:4]+zlib.compress(cover.tobytes(),9))


def build(s):
    from PIL import Image
    from scipy.ndimage import map_coordinates
    yard=s/'防滑链铺院子'
    pts,inner,outer=survey(s)
    tex=np.array(Image.open(next((yard/'数据').glob('*.png'))).convert('RGB'))
    packet=[]
    parts={}
    def emit(kind,xyz,n,c,ids):
        ids=np.array(ids,dtype='<u4',copy=True)
        a,b,d=xyz[ids].transpose(1,0,2)
        flip=(np.cross(b-a,d-a)*n[ids].mean(1)).sum(1)>0
        ids[flip]=ids[flip,::-1]
        parts.setdefault(kind,[]).append((np.column_stack([xyz,n,c]),ids))
    def write_part(kind,group):
        xyz=np.concatenate([a for a,i in group])
        start=np.cumsum([0]+[len(a) for a,i in group])
        ids=np.concatenate([i+j for (a,i),j in zip(group,start)])
        raw=xyz.astype('<f4').tobytes()+ids.astype('<u4').tobytes()
        packet.append(struct.pack('<III',kind,len(xyz),ids.size)+raw)
    x,z,h,dirt=pts.T
    def tint(x,z):
        uv=[(z-1178)*30,(x-6742)*30]
        return np.stack([map_coordinates(t,uv,order=1,mode='nearest') for t in tex.transpose(2,0,1)],1)/255
    tri=Delaunay(pts[:,:2]).simplices
    pos=pts[:,[0,2,1]]
    a,b,c=pos[tri].transpose(1,0,2)
    sel=np.maximum.reduce([np.linalg.norm(u-v,axis=1) for u,v in [(a,b),(a,c),(b,c)]])<1.4
    tri=tri[sel]
    norm=np.zeros_like(pos)
    for ids in tri.T:
        np.add.at(norm,ids,np.cross(c-a,b-a)[sel])
    norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],.00001)
    emit(0,pos,norm,tint(x,z),tri)
    from snow_streets import batches
    import shapely as sh
    from scipy.spatial import cKDTree
    raw=next(r for n,src,k,r in batches('snowgate') if k==199812 and 'streets' in src)
    road=np.frombuffer(raw[0],'<f4').reshape(-1,3,3)
    deck=sh.union_all(sh.polygons(road[:,:,[0,2]]))
    boundary=sh.Polygon(np.vstack([outer[:,0:2]-[0,.2],outer[::-1,0:2]+[0,1.7]]))
    missing=sh.make_valid(boundary.difference(deck))
    xyz=road.reshape(-1,3)
    tree=cKDTree(xyz[:,[0,2]])
    tone=np.frombuffer(raw[2],'<f4').reshape(-1,4)[:,:3]
    for t in sh.get_parts(sh.constrained_delaunay_triangles(missing)):
        if t.area<1e-7:continue
        v=sh.get_coordinates(t)[:3]
        off,j=tree.query(v)
        y=np.where(off<.02,xyz[j,1],np.interp(v[:,0],outer[:,0],outer[:,2])-.118)
        emit(4,np.column_stack([v[:,0],y,v[:,1]]),np.tile([0,1,0],(3,1)),tone[j],[[0,1,2]])
    # Station chainage along the paving. Preserve a single continuous footway.
    for i in range(len(inner)-1):
        def point(t,u):
            x,z,y=inner[i]*(1-t)+inner[i+1]*t
            a,b,h=outer[i]*(1-t)+outer[i+1]*t
            ramp=np.clip((abs(x-6749.72)-3.3)/1.6,0,1)
            return [x+(a-x)*u,y*(1-u)+(h-.095*(1-ramp))*u,z+(b-z)*u]
        for j in range(7):
            small=j>=5
            for k in range(5 if small else 2):
                w=5 if small else 2
                a,b=(k+.006)/w,(k+.994)/w
                u,v=j*.137,(j+1)*.137
                for gap,depth,clr in [(0.,-.009,[.51,.47,.42]),(.001,0.,[.765,.737,.698] if small else [.812,.784,.737])]:
                    verts=np.array([point(a-.006/w if depth else a,u+gap),point(b+.006/w if depth else b,v-gap),point(a-.006/w if depth else a,v-gap),point(b+.006/w if depth else b,u+gap)])
                    verts[:,1]+=depth
                    emit(1,verts,np.tile([0,1,0],(4,1)),np.tile(clr,(4,1)),[[0,1,2],[0,3,1]])
    # Tufts taper off into the lighter earthen part of the forecourt.
    rng=np.random.default_rng(2312)
    ts=tri.repeat(8,axis=0)
    weights=rng.dirichlet(np.ones(3),len(ts))
    roots=(pos[ts]*weights[:,:,None]).sum(1)
    keep=(rng.random(len(ts))<((1-(dirt[ts]*weights).sum(1))**3))&(roots[:,2]>1201)&(roots[:,2]<np.interp(roots[:,0],inner[:,0],inner[:,1])-.32)
    roots=roots[keep]
    col=tint(roots[:,0],roots[:,2])
    for i in range(4):
        delta=rng.uniform(-.055,.055,roots.shape)
        delta[:,1]=0
        tip=roots+delta*1.85
        tip[:,1]+=rng.uniform(.15,.215,len(tip))
        side=delta[:,[2,1,0]]*[.37,0,-.37]
        xyz=np.vstack([roots+delta-side,roots+delta+side,tip])
        ids=np.arange(len(xyz)).reshape(3,-1).T
        emit(2,xyz,np.tile([0,.95,.31],(len(xyz),1)),np.vstack([col*.76,col*.76,col*1.06]),ids)
    # Both gate leaves use the surveyed daytime hinge angle.
    sys.argv[1]=str(yard/'模型')
    paint=iter([(23,'f0bb3e'),(12,'6f9cc8'),(13,'d2553c'),(12,'9dbfae'),(19,'f08a2c')])
    for item in json.loads((yard/'数据/摆放.json').read_bytes()):
        name=item['文件']
        car=name.startswith(('car_','g_'))
        body,hue=next(paint) if car else (-1,'')
        yaw=item['rotation_y']
        c,b=np.cos(yaw),np.sin(yaw)
        rotate=np.array([[c,0,-b],[0,1,0],[b,0,c]])
        models=list(parse(name))
        lift=-.022-min(q[:,1].min() for q,*_ in models) if car else 0.
        for i,(q,n,ids,m) in enumerate(models):
            rgb=np.array(m['pbrMetallicRoughness'].get('baseColorFactor',[1.,1.,1.])[:3])**(1/2.2)
            if i==body:rgb=np.frombuffer(bytes.fromhex(hue),np.uint8)/255
            xyz=q@rotate+[item['X'],item['Y']+lift,item['Z']]
            emit(3 if car else 1,xyz,n@rotate,np.tile(rgb,(len(q),1)),ids)
    for kind,group in parts.items():write_part(kind,group)
    buf=b''.join(packet)
    (T/'places/snow_court.bin').write_bytes(struct.pack('<II',len(packet),len(buf))+zlib.compress(buf,8))

if __name__=='__main__':
    build(Path(sys.argv[1]))
