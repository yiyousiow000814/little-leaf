"""Join #740 B41 to the atlas, old road and forest. Run at repo root."""
import json, struct, zlib
from pathlib import Path
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
def read(path):
    return json.loads(path.read_bytes())
f=Path('game/terrain/places')
KIT=Path('game/公路隧道/环林公路_2739')
q=read(KIT/'接边.json')
import numpy as np,shapely
T=f.parent/'tunnels'
reg=shapely.Polygon(q['老地面让开'])
foot=shapely.Polygon(q['老路和老洞拿掉'])
b=read(T/'blocks.json')
def stone(i):
 u,n,k=b[i][:3]
 with (T/'stone.bin').open('rb') as g:g.seek(u);raw=zlib.decompress(g.read(n))
 return np.hstack([np.frombuffer(raw,'f',k*3,0).reshape(-1,3),np.frombuffer(raw,'f',k*7,k*12)[:k*3].reshape(-1,3),np.frombuffer(raw,'f',k*4,k*24).reshape(-1,4)]).reshape(-1,3,10)
def roadChunks():
 raw=(T.parent/'paving/index.bin').read_bytes()
 for j,(k,x,z,r,t,off,m,n,cnt) in enumerate(struct.iter_unpack('<4s4f4I',raw)):
  if x>4260 or z>2950 or r<4010 or t<2740:continue
  name=k.strip(b'\x00').decode()
  with (T.parent/'paving'/(name+'.bin')).open('rb') as g:g.seek(off);buf=zlib.decompress(g.read(m))
  v=np.frombuffer(buf,'f',cnt*3,0).reshape(-1,3)
  uv=np.frombuffer(buf,'f',cnt*2,cnt*12).reshape(-1,2)
  ids=np.frombuffer(buf,'i',offset=cnt*20).reshape(-1,3)
  yield j,name,off,np.hstack([v,uv])[ids]

design=read(KIT/'尺寸和位置.json')
spine=np.array(design['中线'])
tree=cKDTree(spine[:,:2])
ports=[(np.array(p['中心']),np.array(p['朝外']),p['路面高']) for p in design['洞口'].values()]

def shell():
    # The lower railway crosses under this page, and the next bore is
    # only 30 metres beyond the west portal. Keep both in the old bank.
    with (T/'ring_shell.bin').open('wb') as out:
        for i in (4,5):
            v=stone(i)
            mid=v.mean(1)
            dist,idx=tree.query(mid[:,[0,2]])
            obsolete=(dist<23.) & (mid[:,1]>175.)
            kept=v[~obsolete].reshape(-1,10)
            assert len(kept)>0
            data=b''.join(kept[:,a:b].tobytes() for a,b in [(0,3),(3,6),(6,10)])
            zipdata=zlib.compress(data)
            out.write(struct.pack('<III',i,len(data),len(zipdata))+zipdata)

def grade():
    z,x=np.mgrid[2750:2930:.5,4020:4260:.5]
    mask=shapely.contains_xy(reg.buffer(-.06),x+.25,z+.25)
    (T/'ring_cut.bin').write_bytes((mask.astype('u1')*255).tobytes())
    def unpack(name):
        a=(T.parent/'atlas'/name).read_bytes()
        return np.frombuffer(zlib.decompress(a[8:]),'<f4')
    dem=unpack('full.bin').reshape(2934,4668)
    delta=unpack('5_3.bin').reshape(769,769)
    z,x=np.mgrid[2740:2940,4011:4270]
    points=shapely.points(x,z)
    ds=shapely.distance(reg.exterior,points)
    near=(ds<10)&(~shapely.contains_xy(reg,x,z)|(ds<1.5))
    u=shapely.line_locate_point(reg.exterior,points[near])
    along=shapely.line_locate_point(reg.exterior,shapely.points(q['老地面让开']))
    target=np.interp(u,along,q['接边的高度'],period=reg.length)
    base=map_coordinates(dem,[(z[near]-3)/6,(x[near]-3)/6],order=1)
    a,b=x[near]-3843,z[near]-2307
    w=np.clip((10-ds[near])/9.,0,1)
    level=delta[b,a]
    revised=level+(target-base-level)*w*w*(3.-2.*w)
    with (T/'ring_grade.bin').open('wb') as out:
        out.write(struct.pack('<16sI',b'5_3.bin',len(level)))
        for i,y in zip(a+b*769,revised):out.write(struct.pack('<If',i,y))

def road():
    # Keep the crossing trail above the roof. Crop carriageway triangles
    # on the two tangent planes, including kerbs and stripes.
    _,_,_,tri=next(r for r in roadChunks() if r[1:3]==('C2',16037))
    mid=tri.mean(1)
    dist,idx=tree.query(mid[:,[0,2]])
    use=(dist<15.) & (abs(mid[:,1]-spine[idx,2])<5.)
    keep=np.flatnonzero(~use)
    border=[]
    for p,d,h in ports:
        # The road survey follows a slightly different tangent to the kit.
        # Re-centre the two road edges on the 12 m carriageway at the join.
        lane=tri[use & (mid[:,3]==3)]
        at_cut=[]
        for face in lane:
            xz=face[:,[0,2]]-p
            if np.linalg.norm(xz.mean(0))>18:continue
            proj=xz@d
            for j,b in enumerate(proj):
                a=proj[j-1]
                if (a>0)!=(b>0):
                    at_cut.append(xz[j-1]+a/(a-b)*(xz[j]-xz[j-1]))
        lateral=np.array([d[1],-d[0]])
        span=np.asarray(at_cut)@lateral
        assert abs(np.ptp(span)-12)<.02
        bias=.5*(max(span)+min(span))
        for face in tri[use]:
            xz=face[:,[0,2]]-p
            if np.linalg.norm(xz.mean(0))>18:continue
            offsets=xz@d
            if max(offsets)<=0:continue
            part=[]
            for k in range(3):
                a,b=offsets[k-1],offsets[k]
                if (a>0)!=(b>0):part.append(face[k-1]+a/(a-b)*(face[k]-face[k-1]))
                if b>0:part.append(face[k].copy())
            for point in part:
                u=(point[[0,2]]-p)@d
                lift={3:0.,6:.14,9:-.03,10:.012}.get(int(point[3]),-.07)
                if u<2:
                    weight=1.-max(0.,u)/2.
                    point[[0,2]]-=weight*bias*lateral
                    point[1]+=(h+lift-point[1])*weight
            for k in range(2,len(part)):border.extend([part[0],part[k-1],part[k]])
    edge=np.array(border,dtype='<f4')
    deck=edge.reshape(-1,3,5)
    deck=deck[np.isin(deck[:,0,3],[3,6]),:,:3]
    (T/'ring_walk.bin').write_bytes(deck.tobytes())
    with (T/'ring_road.bin').open('wb') as out:
        out.write(struct.pack('<II',len(keep),len(edge)))
        out.write(keep.astype('<i4').tobytes()+edge[:,:3].tobytes()+edge[:,3:].tobytes())

def roots():
    # Filter the country canopy by the source footprint, then sample
    # the cover mesh for roots added after the original survey.
    raw=(KIT/'模型/盖土.glb').read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    model=json.loads(raw[20:20+n])
    def field(i,dtype,width):
        a=model['accessors'][i]
        start=n+28+model['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,dtype,a['count']*width,start).reshape(-1,width)
    pts=field(0,'<f4',3)+[4140,0,2860]
    faces=pts[field(5,'<u4' if model['accessors'][5]['componentType']==5125 else '<u2',1).reshape(-1,3)]
    origin=faces[:,0]
    sides=faces[:,1:]-origin[:,None]
    valid=abs(np.linalg.det(sides[:,:,[0,2]]))>1e-6
    inv=np.linalg.inv(sides[valid][:,:,[0,2]])
    survey={(p['x'],p['y']):p.get('新高度',-1) for p in q['树']}
    G=T.parent/'forest97'
    data={}
    with (G/'canopy.bin').open('rb') as g:
        for key,off,m,n,*_ in read(G/'index.json')['pages']:
            if key not in [4892,4893,5148,5149]:continue
            g.seek(off)
            v=np.frombuffer(zlib.decompress(g.read(m)),'f').reshape(-1,16)[:,[3,7,11]]
            for x,y,z in v[shapely.contains_xy(reg,v[:,0],v[:,2])]:
                h=survey.get((round(float(x),1),round(float(z),1)))
                if h is None:
                    uv=np.einsum('ij,ijk->ik',[x,z]-origin[valid][:,[0,2]],inv)
                    hit=(uv.min(1)>=-.0001)&(uv.sum(1)<=1.0001)
                    h=max(origin[valid][hit,1]+(uv[hit]*sides[valid][hit,:,1]).sum(1),default=-1)
                data.setdefault(key,[]).append([float(x),round(float(h),3),float(z)])
    print('trees',sum(map(len,data.values())),sum(row[1]<0 for rows in data.values() for row in rows))
    (T/'ring_roots.json').write_bytes((json.dumps(data,indent=1)+'\n').encode())

if __name__=='__main__':
    shell()
    grade()
    road()
    roots()
