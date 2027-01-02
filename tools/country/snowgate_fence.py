"""Fit round rails along surveyed runs, excluding doors and driveways."""
from snowgate_grade import *
from snow_streets import chunk
from scipy.ndimage import map_coordinates
from collections import defaultdict
import zlib
from snowgate_steps import HERE

def member(a,b,r,color,n=10):
    tangent=b-a
    tangent/=np.linalg.norm(tangent)
    u=np.cross(tangent,[0,1,0] if abs(tangent[1])<.9 else [1,0,0])
    u/=np.linalg.norm(u)
    v=np.cross(tangent,u)
    theta=np.arange(n)*np.pi*2/n
    norm=np.cos(theta[:,None])*u+np.sin(theta[:,None])*v
    L,R=a+norm*r,b+norm*r
    ids=np.arange(n)
    nxt=(ids+1)%n
    points=np.concatenate((L,R,[a,b]))
    index=np.vstack([np.stack(tri,axis=1) for tri in [
        (ids,ids+n,nxt),(nxt,ids+n,nxt+n),
        (ids,nxt,np.full(n,n*2)),(nxt+n,ids+n,np.full(n,n*2+1))]])
    vertex=points[index]
    normals=norm[index%n]
    normals[2*n:3*n]=-tangent
    normals[3*n:]=tangent
    colors=np.tile(np.array([*color,255])/255,(len(index),3,1))
    return vertex,normals,colors

def build(s):
    ground=previous()[1]
    # Read the final terrain including this village's foundation layer.
    lifts=foundations()
    for i in (8,9):
        m=(X>=768*i+3)&(X<=768*i+771)
        q=Z[m]-771,X[m]-768*i-3
        ground[m]=(base(i,1)+lift(f'{i}_1.bin',lifts))[q]
    land=plots(s)
    doors=[sh.Polygon(t['poly']).buffer(.22,cap_style='square') for t in json.loads((HERE/'snowgate_paths.json').read_bytes())]
    features=unpack(s,'地图/地块.geojson')['features']
    gaps=sh.union_all(doors+[shape(f['geometry']).buffer(.05) for f in features if f['properties']['kind'].startswith('dv')])
    info=unpack(ROOT,'town/snowgate/yards.json')
    stock={}
    lines=[]
    f=open(ROOT/'town/snowgate/yards00.bin','rb')
    for kind,_ in info['streams'][0]:
        key=f.tell()
        p,n,c,uv=[chunk(f) for _ in range(4)]
        if key not in (67269,121723,192580,242565,271501,408551,584955,708407):continue
        xyz=np.frombuffer(p,'<f4').reshape(-1,3,3)
        rgb=np.frombuffer(c,'<f4').reshape(-1,3,4)
        if key==121723:
            # Shift the trough and all flowers together, clear of the steps.
            xyz=xyz.copy()
            xyz[5374:5392]+=[-2.72,0,-.35]
        stock[key]=[xyz,np.frombuffer(n,'<f4').reshape(-1,3,3),rgb]
        if kind!='Stone':continue
        col=np.round(rgb[:,0,0]*255)
        for j in np.flatnonzero((col==248)&(np.roll(col,-1)==248)&(np.roll(col,-2)==188)):
            a=(xyz[j,0]+xyz[j+1,2])*.5
            b=(xyz[j,1]+xyz[j,2])*.5
            line=sh.LineString([a[[0,2]],b[[0,2]]])
            if line.intersects(sh.box(6739,1179,6798,1223)):continue
            if line.length<.01 or min(line.distance(yard) for _,yard,h in land.values())>3:continue
            lines.append((key,line))
    f.close()
    tree=sh.STRtree([t for _,t in lines])
    # West neighbour of 2312 and the short return beside number 16.
    replacement=sh.union_all([shape(features[k]['geometry']).buffer(.38) for k in (19,59,87)])
    lines=[(k,l) for k,l in lines if not replacement.contains(l.centroid)]
    for f in unpack(s,'地图/线状物.geojson')['features']:
        line=shape(f['geometry'])
        if not replacement.contains(line.centroid):continue
        xy=sh.get_coordinates(sh.segmentize(line,2.2))
        for a,b in zip(xy,xy[1:]):lines.append((121723,sh.LineString([a,b])))
    posts=set()
    pieces=defaultdict(list)
    def level(x,z):
        # Quay deck is behind the bank. Do not sink cliff-top rails into it.
        value=map_coordinates(ground,[[z-1100],[x-6550]],order=1)[0]
        if 6813<x<6889 and z<1226:
            height=min([(g.distance(sh.Point(x,z)),h) for k,(_,g,h) in land.items() if 12032<=k<=12035])
            if height[0]<.65:value=max(value,height[1]-.05)
        if 6793<x<6815 and 1202<z<1228 and land[12031][1].distance(sh.Point(x,z))<.51:
            value=land[12031][2]-.035
        return value
    for key,line in lines:
        wood={67269:271501,121723:408551,192580:584955,242565:708407}[key]
        for edge in sh.get_parts(line.difference(gaps)):
            if edge.length<.29:continue
            a,b=np.array(edge.coords)[[0,-1]]
            y,z=level(*a),level(*b)
            if abs(y-z)>max(1.15,np.linalg.norm(a-b)*.6):continue
            nodes=[np.array([p[0],h,p[1]]) for p,h in [(a,y),(b,z)]]
            for pt in nodes:
                pid=tuple(np.round(pt[[0,2]],2))
                if pid in posts:continue
                posts.add(pid)
                pieces[wood].append(member(pt-[0,.22,0],pt+[0,1.08,0],.069,(121,86,58)))
            for h,r in [(.31,.037),(.65,.037),(1.,.052)]:
                pieces[wood].append(member(nodes[0]+[0,h,0],nodes[1]+[0,h,0],r,(155,112,77)))
    for x,z,angle,h in [(6801.82,1225.49,3.489,27.49),(6776.75,1330.25,6.017,43.31)]:
        along=np.array([np.cos(angle),0,np.sin(angle)])
        inside=np.array([-along[2],0,along[0]])
        bucket=584955 if z>1300 else 408551
        for sign in [-1,1]:
            a=np.array([x,h,z])+sign*1.78*along
            b=a+inside*1.66+sign*.15*along
            pieces[bucket].append(member(a-[0,.27,0],a+[0,1.24,0],.095,(121,86,58)))
            pieces[bucket].append(member(b+[0,.16,0],b+[0,1.12,0],.055,(131,88,59)))
            for up in (.22,.61,1.06):
                rise=np.array([0,up,0])
                pieces[bucket].append(member(a+rise,b+rise,.044,(165,108,67)))
            pieces[bucket].append(member(a+[0,.22,0],b+[0,1.06,0],.042,(132,86,58)))
    bank=bytearray()
    for key,arrays in stock.items():
        points=sh.points(arrays[0][:,:,[0,2]].reshape(-1,2))
        mask=(tree.query_nearest(points,return_distance=True,all_matches=False)[1].reshape(-1,3).max(1)>.16)
        x,y,z=arrays[0].mean(1).T
        mask&=~((x>=6739)&(x<=6798)&(z>=1179)&(z<=1203+.36*(x-6740)))
        if key==408551:
            mask[15242:15348]=False # superseded 11 pedestrian leaf
        if key in (121723,408551):
            mask&=~((np.hypot(x-6801.82,z-1225.49)<2.1)&(z>1223.75))
        if key in (271501,408551):
            xz=arrays[0][:,:,[0,2]]
            gates=[sh.Polygon(t['poly']).buffer(.14) for t in json.loads((HERE/'snowgate_paths.json').read_bytes()) if t['id'] in (12017,12018,12026,12027,12016,12019,12021,12036,12043,12033)]
            mask &= ~sh.intersects(sh.union_all(gates),sh.polygons(xz))
        rows=[np.concatenate([a[mask]]+[item[j] for item in pieces[key]]) for j,a in enumerate(arrays)]
        b=zlib.compress(b''.join(a.astype('<f4').tobytes() for a in rows),9)
        bank+=struct.pack('<III',key,len(rows[0]),len(b))+b
    print('runs',len(lines),'posts',len(posts))
    (T/'places/snowgate_fence.bin').write_bytes(struct.pack('<I',len(stock))+bank)

if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]))
