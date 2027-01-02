"""Join #740 B41 to the atlas, old road and forest. Run at repo root, again with --dong for B43."""
import json, struct, zlib, sys
from pathlib import Path
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
def read(path):
    return json.loads(path.read_bytes())
f=Path('game/terrain/places')
east='--dong' in sys.argv
prefix='dong' if east else 'ring'
KIT=Path('game/公路隧道')/('东望公路_140' if east else '环林公路_2739')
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
  if x>reg.bounds[2] or z>reg.bounds[3] or r<reg.bounds[0] or t<reg.bounds[1]:continue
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

def under_road(x,z,y):
    # B43's west road drops away right behind the cut. The ten metre blend
    # held the old level there and buried the lanes: keep it below them.
    _,_,_,tri=next(r for r in roadChunks() if r[1:3]==('H4',1342478))
    lane=tri[tri[:,0,3]==3][:,:,:3]
    near=np.linalg.norm(lane.mean(1)[:,[0,2]]-ports[0][0],axis=1)<60.
    rows=[(a,b,16-a-b) for a in range(17) for b in range(17-a)]
    dots=(np.array(rows)/16.@lane[near]).reshape(-1,3)
    gap,i=cKDTree(dots[:,[0,2]]).query(np.c_[x,z])
    return np.where(gap<6.,np.minimum(y,dots[i,1]-.14+.15*np.maximum(0.,gap-1.)),y)

def grade():
    x0,z0,x1,z1=(14510,6750,14990,6910) if east else (4020,2750,4260,2930)
    z,x=np.mgrid[z0:z1:.5,x0:x1:.5]
    mask=shapely.contains_xy(reg.buffer(-.06),x+.25,z+.25)
    (T/(prefix+'_cut.bin')).write_bytes((mask.astype('u1')*255).tobytes())
    def unpack(name):
        a=(T.parent/'atlas'/name).read_bytes()
        return np.frombuffer(zlib.decompress(a[8:]),'<f4')
    dem=unpack('full.bin').reshape(2934,4668)
    z,x=np.mgrid[z0-12:z1+12,x0-12:x1+12]
    points=shapely.points(x,z)
    ds=shapely.distance(reg.exterior,points)
    near=(ds<10)&(~shapely.contains_xy(reg,x,z)|(ds<1.5))
    u=shapely.line_locate_point(reg.exterior,points[near])
    along=shapely.line_locate_point(reg.exterior,shapely.points(q['老地面让开']))
    target=np.interp(u,along,q['接边的高度'],period=reg.length)
    base=map_coordinates(dem,[(z[near]-3)/6,(x[near]-3)/6],order=1)
    w=np.clip((10-ds[near])/9.,0,1)
    with (T/(prefix+'_grade.bin')).open('wb') as out:
        for page in (['18_8.bin','19_8.bin','18_9.bin','19_9.bin'] if east else ['5_3.bin']):
            tx,tz=map(int,page[:-4].split('_'))
            a,b=x[near]-768*tx-3,z[near]-768*tz-3
            inside=(a>=0)&(b>=0)&(a<=768)&(b<=768)
            if not inside.any():continue
            delta=unpack(page).reshape(769,769)
            level=delta[b[inside],a[inside]]
            weight=w[inside]
            revised=level+(target[inside]-base[inside]-level)*weight**2*(3.-2.*weight)
            if east:
                revised+=base[inside]
                revised=under_road(x[near][inside],z[near][inside],revised)-base[inside]
            out.write(struct.pack('<16sI',page.encode(),len(level)))
            for i,y in zip((a+b*769)[inside],revised):out.write(struct.pack('<If',i,y))


def kiln():
    # Dongwang's east approach is in the town bank. Move just the
    # crossing triangles into the rural page so they share the same trim.
    p,d,h=ports[1]
    parts=[]
    with (T/'dong_kiln.bin').open('wb') as out, Path('game/town/kiln/streets00.bin').open('rb') as file:
        for off,kind in [(0,3),(66762,3),(1073088,10),(1076260,10)]:
            file.seek(off)
            n,m=struct.unpack('<II',file.read(8))
            v=np.frombuffer(zlib.decompress(file.read(m)),'f').reshape(-1,3,3)
            mid=v.mean(1)
            gap,ix=tree.query(mid[:,[0,2]])
            take=(gap<14.)&(abs(mid[:,1]-spine[ix,2])<3.)
            ranges=np.flatnonzero(np.diff(np.r_[False,~take,False].astype(int))).astype('<u4')
            out.write(struct.pack('<III',off,len(v),len(ranges))+ranges.tobytes())
            tri=np.zeros((take.sum(),3,5),'f')
            tri[:,:,:3]=v[take]
            tri[:,:,3]=kind
            parts.append(tri)
    return np.concatenate(parts)


def road():
    # Keep the crossing trail above the roof. Crop carriageway triangles
    # on the two tangent planes, including kerbs and stripes.
    key=('H4',1342478) if east else ('C2',16037)
    _,_,_,tri=next(r for r in roadChunks() if r[1:3]==key)
    if east:tri=np.concatenate((tri,kiln()))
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
    (T/(prefix+'_walk.bin')).write_bytes(deck.tobytes())
    with (T/(prefix+'_road.bin')).open('wb') as out:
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
    grade()
    road()
    if not east:
        shell()
        roots()
