"""B40. Cut the previous through line, sidings and tunnel shell at the kit's
actual rail end sections. Run from the project root, after importing #740.
The wraparound line continues under the western hill to x=24986.
"""
import json
import struct
import zlib
from pathlib import Path

import numpy as np

T = Path('game/terrain/tunnels')
R = T.parent / 'rails'
KIT = Path('game/枫林隧道28')
plan = json.loads((KIT / '尺寸和位置.json').read_bytes())
lines = plan['轨道中线']
west = lines['下行线'][0][0]
loop = lines['环线']
join = loop[0][0]
east = loop[-1][0]

def clip(tri, x, sign):
    """Keep half-space with interpolated normals and colour at new edge."""
    d = (tri[:,:,0] - x) * sign
    out = [tri[d.min(1) >= 0]]
    split = []
    for face in tri[(d.min(1) < 0) & (d.max(1) > 0)]:
        poly = []
        for a,b in zip(face,face[[1,2,0]]):
            if (a[0]-x)*sign >= 0:
                poly.append(a)
            if (a[0]-x)*(b[0]-x) < 0:
                poly.append(a + (b-a)*((x-a[0])/(b[0]-a[0])))
        split.extend([poly[0],poly[j],poly[j+1]] for j in range(1,len(poly)-1))
    if split:
        out.append(np.asarray(split))
    return np.concatenate(out).astype('<f4')

def read_track(row):
    with (R / f'line_{row[3]:02d}.bin').open('rb') as src:
        src.seek(row[4])
        raw = zlib.decompress(src.read(row[5]))
    cursor = 24
    parts = []
    for j, size in enumerate(struct.unpack_from('<6I',raw)):
        dtype = '<I' if j == 3 else '<f'
        parts.append(np.frombuffer(raw[cursor:cursor+size],dtype).reshape(-1,[3,3,4,3,16,16][j]))
        cursor += size
    return parts

def track_pages():
    rows = json.loads((R / 'lines.json').read_bytes())
    ends = {24: lines['岔线'][:2], 26: lines['下行线'][:2],
            393: loop[:2], 394: loop[-1:-3:-1]}
    with (T / 'maple_tracks.bin').open('wb') as out:
        for i, ((x,z,h), (x1,z1,_)) in ends.items():
            row = rows[i]
            sign = 1 if i == 394 else -1
            pos, normal, colour, idx, ties, poles = read_track(row)
            # Clip perpendicular to the incoming track, including the ballast.
            dx = x-row[0]
            dz = z-row[2]
            slope = (z1-z)/(x1-x)
            a = np.column_stack((pos,normal,colour))
            a[:,0] += slope*(a[:,2]-dz)
            a = clip(a[idx],dx,sign).reshape(-1,10)
            seam = abs(a[:,0]-dx)<.001
            y = a[seam,1].max()
            top = a[seam & (a[:,1]>y-.004),2]
            dz_to_rail = dz-(top.max()+top.min())*.5
            lift = h-row[1]-y
            assert abs(dz_to_rail)<.15 and abs(lift)<.45
            print(i, 'join (mm)', round(lift*1000),round(dz_to_rail*1000))
            def align(points):
                blend = np.clip(1-abs(points[:,0]-dx)/15,0,1)
                points[:,1] += lift*blend
                points[:,2] += dz_to_rail*blend
                points[:,0] -= slope*(points[:,2]-dz)
            align(a)
            # Close the open end of the original low ballast against
            # the higher, crowned section. Do not edit the kit.
            lateral = np.array([-1.90,-1.62,-1.45,-1.42,0.,1.42,1.45,1.62,1.90])
            paint = a[seam & (abs(a[:,1]-h+row[1]+.29)<.005),6:]
            if len(paint):
                cap=[]
                for d in lateral:
                    z0=d/(1+slope*slope)**.5
                    top=np.interp(abs(d),[0,1.42,1.62,1.90],[-.215,-.235,-.34,-.60])
                    bottom=np.interp(abs(d),[0,1.45,1.90],[-.29,-.29,-.71])
                    for height in (top,bottom):
                        cap.append([dx-slope*z0,h-row[1]+height,dz+z0,sign,0,sign*slope,*paint[0]])
                cap=np.array(cap,dtype='<f')
                ids=np.arange(len(lateral)-1)[:,None]*2+np.array([0,1,2,2,1,3])
                a=np.concatenate([a,cap[ids.ravel()],cap[ids.ravel()[::-1]]])
            def fittings(data):
                delta = data[:,3]-dx + slope*(data[:,11]-dz)
                keep = delta*sign>.26
                result = data[keep].copy()
                result[:,3] = delta[keep]+dx
                align(result[:,3:12:4])
                return result
            parts = [a[:,:3],a[:,3:6],a[:,6:],np.arange(len(a),dtype='<I'),
                     fittings(ties),fittings(poles)]
            raw = struct.pack('<6I',*[p.nbytes for p in parts])+b''.join(p.tobytes() for p in parts)
            data = zlib.compress(raw,6)
            out.write(struct.pack('<III',i,len(raw),len(data))+data)

def shell():
    rows = json.loads((T/'blocks.json').read_bytes())
    buf = (T/'stone.bin').read_bytes()
    with (T/'maple_bore.bin').open('wb') as out:
        for page in (28,29):
            offset,size,n,*_ = rows[page]
            raw = np.frombuffer(zlib.decompress(buf[offset:offset+size]),'<f')
            a = np.column_stack([part.reshape(n,-1) for part in np.split(raw,[3*n,6*n])]).reshape(-1,3,10)
            # Remove old earthen shoulders above and outside the loop vault.
            # The actual lining ends at z=7208.60.
            shoulder = (a[:,:,0].max(1)>west) & (a[:,:,2].max(1)>7208.61)
            shoulder &= (a[:,:,1].max(1)>16.8) & (a[:,:,2].min(1)>7208.58)
            shoulder |= (a[:,:,0].max(1)>west) & (a[:,0,7]>a[:,0,6]) & (a[:,:,1].max(1)>15.)
            a = clip(a[~shoulder],join,-1).reshape(-1,10)
            assert len(a)>0
            raw=a[:,:3].tobytes()+a[:,3:6].tobytes()+a[:,6:].tobytes()
            data=zlib.compress(raw,6)
            out.write(struct.pack('<III',page,len(raw),len(data))+data)
            print('retained upstream vertices',page,len(a))


def surfaces(asset):
    raw=(KIT / ('模型/'+asset+'.glb')).read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+length])
    for m in g['meshes']:
        for prim in m['primitives']:
            acc=g['accessors'][prim['attributes']['POSITION']]
            start=length+28+g['bufferViews'][acc['bufferView']].get('byteOffset',0)+acc.get('byteOffset',0)
            v=np.frombuffer(raw,'<f4',acc['count']*3,start).reshape(-1,3)+[25020,0,7210]
            yield m['name'],g['materials'][prim['material']]['name'],v

def tie_ground():
    """Blend only the original atlas near the perimeter into the supplied
    rim. Discard the sunken skirt vertices at coincident coordinates."""
    from scipy.ndimage import map_coordinates
    import shapely
    def unpack(src):
        n,k=struct.unpack('<II',src.read(8))
        raw=zlib.decompress(src.read(k))
        assert len(raw)==n
        return raw

    with (T.parent / 'atlas/full.bin').open('rb') as src:
        dem=np.frombuffer(unpack(src),'<f4').reshape(2934,4668)
    with (T.parent / 'atlas/32_9.bin').open('rb') as src:
        delta=np.frombuffer(unpack(src),'<f4').reshape(769,769)
    boundary=shapely.Polygon(json.loads((KIT/'挖掉老地面的范围.json').read_bytes())['范围'])
    verts=np.unique(np.vstack([v for name,k,v in surfaces('地面和河岸')
                               if name.startswith(('河床','地面'))]),axis=0)
    dist=shapely.distance(boundary.exterior,shapely.points(verts[:,[0,2]]))
    edge=verts[dist<.015]
    p,idx=np.unique(edge[:,[0,2]].round(3),axis=0,return_inverse=True)
    tops=np.zeros(len(p))
    np.maximum.at(tops,idx.ravel(),edge[:,1])
    # Interpolate along the nearest boundary segment, then ease back to
    # the existing hill over eight metres. Water is a separate mesh.
    along=shapely.line_locate_point(boundary.exterior,shapely.points(p))
    z,x=np.mgrid[7167:7266,24939:25118]
    points=shapely.points(x,z)
    d=shapely.distance(boundary.exterior,points)
    near=(d<8.) & (~shapely.contains_xy(boundary,x,z) | (d<1.5))
    u=shapely.line_locate_point(boundary.exterior,points[near])
    target=np.interp(u,along,tops,period=boundary.length)
    base=map_coordinates(dem,[(z[near]-3)/6,(x[near]-3)/6],order=1)
    a,b=x[near]-24579,z[near]-6915
    w=np.clip((8.-d[near])/7.,0,1)
    level=delta[b,a]
    revised=level+(target-base-level)*w*w*(3.-2.*w)
    with (T/'maple_grade.bin').open('wb') as out:
        out.write(struct.pack('<16sI',b'32_9.bin',len(level)))
        for i,y in zip(a+b*769,revised):
            out.write(struct.pack('<If',i,y))

if __name__ == '__main__':
    track_pages()
    shell()
    tie_ground()
