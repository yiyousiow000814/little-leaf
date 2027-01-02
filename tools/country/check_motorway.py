import json,struct,sys,zlib
from pathlib import Path
import shapely as sh, numpy as np
import motorgrade as mg
ROOT=Path("game/terrain")
CASES=[(6,2550,2210.,2250.,1.2),(57,1996,38410.,38450.,1.3),(58,791,39836.,39870.,1.1)]


def road_info(x,z,distance=55):
    path=ROOT/'paving'
    res=[]
    for item in struct.iter_unpack('<4s4f4I',(path/'index.bin').read_bytes()):
        key,X,Z,a,b,off,size,raw,n=item
        if x<X-distance or x>a+distance or z<Z-distance or z>b+distance:
            continue
        with (path/(key.rstrip(b'\0').decode()+'.bin')).open('rb') as f:
            f.seek(off)
            data=zlib.decompress(f.read(size))
        pts=np.frombuffer(data,'<f4',n*3).reshape(-1,3)[:,[0,2,1]].astype(float)
        mats=np.frombuffer(data,'<f4',n*2,n*12).reshape(-1,2)[:,0]
        t=np.frombuffer(data,'<i4',offset=n*20).reshape(-1,3)
        ids=t[(np.linalg.norm(pts[t].mean(1)[:,:2]-[x,z],axis=1)<distance)&(mats[t[:,0]]<9)]
        if len(ids):
            res.append(pts[ids])
    if abs(x-10319.7)<2.:
        import places
        with (Path("game/wheat/dukou/village.bin")).open("rb") as f:
            f.seek(2463484)
            tri=places.read(f).reshape(-1,3,3).copy()
        blob=(ROOT/"places/motorway_fit.bin").read_bytes()
        offset=4+struct.unpack_from('<I',blob)[0]
        n=(len(blob)-offset)//40
        tri[np.frombuffer(blob,'<i4',n,offset)]=np.frombuffer(blob,'<f4',n*9,offset+n*4).reshape(-1,3,3)
        res.append(tri[np.linalg.norm(tri.mean(1)[:,[0,2]]-[x,z],axis=1)<distance][:,:,[0,2,1]])
    return np.concatenate(res)


def bridge_info(x,z,distance=55):
    path=ROOT/'roadbridges'
    spans=json.loads((path/'index.json').read_bytes())
    result=[]
    for key,shard,off,size,n,a,_,b,X,_,Z,_ in spans:
        if not (key.startswith('S') or key=='高58') or not(a-distance<=x<=X+distance and b-distance<=z<=Z+distance):continue
        with (path/('spans%02d.bin'%shard)).open('rb') as f:
            f.seek(off)
            data=zlib.decompress(f.read(size))
        count=struct.unpack_from('<I',data)[0]
        blocks=np.frombuffer(data,'<f4',count*12,4).reshape(-1,4,3)[:,:,[0,2,1]].astype(float)
        nearby=blocks[np.linalg.norm(blocks.mean(1)[:,:2]-[x,z],axis=1)<distance]
        result.append(nearby[:,[0,1,2,0,2,3]].reshape(-1,3,3))
    return np.concatenate(result)


def check(root):
    mg.configure(root)
    roads=json.loads((root/'城外/全图/道路高度.json').read_bytes())['道路']
    for code,r,a,b,d in CASES:
        nodes=np.unique(np.r_[a,b,mg.distance[(mg.distance>a)&(mg.distance<b)]])
        axis=sh.LineString(mg.profile(nodes)[:,:2])
        data=np.array(roads[r]['线形'])
        down=sh.LineString(data[:,:2])
        p=axis.intersection(down)
        k=down.project(p)
        x,z=p.coords[0]
        road=road_info(x,z)
        mesh=bridge_info(x,z)
        print(code,x,z,len(road),len(mesh))
        sides=sh.polygons(mesh[:,:,:2])
        plates=sh.polygons(road[:,:,:2])
        tree=sh.STRtree(sides)
        i,j=tree.query(plates,predicate='intersects')
        fragments=sh.intersection(plates[i],sides[j])
        ok=sh.area(fragments)>1.e-8
        xy,slot=sh.get_coordinates(fragments[ok],return_index=True)
        def elevate(tris):
            tri=tris[slot]
            tangent=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            return tri[:,0,2]-np.sum(tangent[:,:2]*(xy-tri[:,0,:2]),axis=1)/tangent[:,2]
        ceiling=elevate(mesh[j[ok]])
        floor=elevate(road[i[ok]])
        diff=ceiling-floor
        cross=[x,z]
        def surface_y(tris):
            tris=tris[sh.intersects_xy(sh.polygons(tris[:,:,:2]),x,z)]
            norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
            return tris[:,0,2]-np.sum(norm[:,:2]*(cross-tris[:,0,:2]),axis=1)/norm[:,2]
        clearance=surface_y(mesh).min()-surface_y(road).max()
        path=down.project(p)
        chain=np.r_[0,np.cumsum(np.linalg.norm(np.diff(data[:,:2],axis=0),axis=1))]
        q=np.arange(-13.,14.)
        grade=np.diff(np.interp(path+q,chain,data[:,2]))*100.
        print('minimum',round(diff.min(),3),'axis clearance',round(clearance,3),'minimum at',np.round(xy[diff.argmin()],2).tolist(),
              'lower road survey grade %',np.round([grade.min(),grade.max()],2))
        assert diff.min()>3.0


if __name__=='__main__':
    check(Path(sys.argv[1]))
