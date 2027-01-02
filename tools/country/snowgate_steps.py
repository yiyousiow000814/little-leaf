"""Bake surveyed approaches and the narrow rock edge behind 12032–12035.
Run after snowgate_grade.py. The array bank is consumed before walk collision.
"""
from snowgate_grade import *
import zlib, math
from collections import defaultdict

HERE = Path(__file__).parent
STONE = (170,165,157)
CAP = (207,200,187)
pages = defaultdict(list)

def quad(key, pts, rgb, up=False):
    a = np.array(pts)
    for tri in [a[[0,1,2]],a[[0,2,3]]]:
        n = np.cross(tri[2]-tri[0],tri[1]-tri[0])
        if np.linalg.norm(n)<1e-7: continue
        if up and n[1]<0: n=-n;tri=tri[::-1]
        pages[key].append((tri,n/np.linalg.norm(n),np.array([*rgb,255])/255))

def page(p):
    x,z=p
    if x<6720:return 253073
    if x>6880:return 277782 if z>1281 else 271196
    return 268142 if z>1281 else 257176

def xyz(a,h):
    return [a[0],h,a[1]]

def wall(a,b,high,low,width=.18):
    if high-low<.13 or np.linalg.norm(b-a)<.02:return
    p=page((a+b)*.5)
    v=(b-a)/np.linalg.norm(b-a)
    r=np.array([-v[1],v[0]])*width*.5
    q=[a+r,b+r,b-r,a-r]
    for i in range(4):
        s,t=q[i],q[i-1]
        quad(p,[xyz(s,low),xyz(s,high),xyz(t,high),xyz(t,low)],STONE)
    quad(p,[xyz(s,high) for s in q],CAP,True)

def steps(paths,ground):
    # The field point is on the walking surface. One flat landing each end.
    for row in paths:
        a,r,v=[np.array(row[k]) for k in ('q','r','v')]
        h=row['h0']-.02
        end=row['end']
        diff=row['h1']-h
        n=math.ceil(abs(diff)/.18) if abs(diff)>=.30 else 1
        run=min(end-1.48,n*.32+.4) if n>1 else end-1.48
        start=end-run
        landing=.4 if n>1 else 0.
        key=page(a+v*start)
        w=row['w']/2
        def at(t,u,H):return xyz(a+v*t+r*u,H)
        def slab(t,b,y,z,lower):
            quad(key,[at(t,-w,y),at(t,w,y),at(b,w,z),at(b,-w,z)],CAP,True)
            for u in (-w,w):
                quad(key,[at(t,u,y),at(b,u,z),at(b,u,lower),at(t,u,lower)],STONE)
        low=min(h,row['h1'])-.65
        if row['id'] in (12019,12021,12036,12043):
            count={12019:1,12021:1,12036:2,12043:3}[row['id']]
            for j in range(count):
                y=h+.17*(count-j)
                b=.60+.27*(j+1)
                slab(b-.27,b,y,y,low)
                quad(key,[at(b,-w,y-.17),at(b,w,y-.17),at(b,w,y),at(b,-w,y)],STONE)
            slab(b,start,h,h,low)
        else:
            slab(.02,start,h,h,low)
        for i in range(n):
            t=start+(run-landing)*i/n
            b=start+(run-landing)*(i+1)/n
            y=h+diff*i/n
            z=h+diff*(i+1)/n
            if n>1:
                quad(key,[at(t,-w,y),at(t,w,y),at(t,w,z),at(t,-w,z)],STONE)
            slab(t,b,y if n==1 else z,z,low)
        if landing:slab(end-landing,end+.035,row['h1'],row['h1'],low)
        # Retaining returns stop at the passage rather than crossing its treads.
        if n>1:
            flights=2 if abs(diff)>1.2 else 1
            for i in range(flights):
                t=start+(run-landing)*i/flights
                b=start+(run-landing)*(i+1)/flights
                for sign in (-1,1):
                    m=a+sign*(w+.085)*r
                    level=max(h+diff*i/flights,h+diff*(i+1)/flights)
                    cap=level+.045
                    if diff>0:cap=max(cap,row['h1']+.042)
                    wall(m+v*t,m+v*b,cap,low,.155)
        q=window(sh.Polygon(row['poly']),1.2)
        offset=np.stack((X[q],Z[q]),axis=1)-a
        u=offset@r
        t=offset@v
        mask=(np.abs(u)<w+.85)&(t>.12)&(t<end-.12)
        d=h+diff*np.clip((t-start-np.sign(diff)*.85)/max(.01,run-landing),0,1)
        ground[q]=np.where(mask,np.minimum(ground[q],d-.07),ground[q])

def coast(ground):
    # Surveyed rear boundaries, starting from the west. Deck below is untouched.
    xx,zz,hh=np.array([(6813.55,1209.28,26.26),(6828.67,1214.04,26.26),
      (6828.71,1214.07,26.46),(6843.12,1217.17,26.46),(6844.71,1219.15,26.56),
      (6859.96,1221.10,26.56),(6874.51,1223.8,27.46),(6888.84,1224.54,27.46)]).T
    z=np.interp(X,xx,zz)
    near=(X>=xx[0]-1)&(X<=xx[-1]+1)&(Z>=z-4)&(Z<z+1.3)
    ground[near]=np.minimum(ground[near],np.interp(X[near],xx,hh)-.32-17*np.clip(z[near]+1.55-Z[near],0,1.65))
    edge=sorted([*xx,*np.arange(6813.1,6889.6,.55)])
    prev=None
    for x in edge:
        z=np.interp(x,xx,zz)
        h=np.interp(x,xx,hh)
        # The seaward face stays inside the lot edge even where the deck
        # is only 12 cm away. Roll the crest just below the adjoining turf.
        # Exposed rock follows the quay, inset from the true parcel boundary.
        row=[[x,h-.12,z+2.6],[x,h+.004,z+.36],[x,h-.05,z+.04]]
        for j in range(16):
            wave=.18*math.sin(.73*x+.31*j)+.09*math.sin(3.2*x+j*.67)
            row.append([x,h-.4-j*(h+1.)/15+wave,z+.045+(.34+wave)*min(1.,j/2)])
        if prev:
            for j in range(len(row)-1):
                shade=int(6*math.sin(j*1.1)+3*math.sin(x*.7))
                rgb=(158,172,106) if j<2 else (127+shade,133+shade,138+shade)
                quad(257176,[prev[j],row[j],row[j+1],prev[j+1]],rgb,j<2)
        if prev is None or x==edge[-1]:
            for j in range(2,len(row)-1):
                quad(257176,[row[j],row[j+1],[x,row[j+1][1],z+3.],[x,row[j][1],z+3.]],(123,125,128))
        prev=row

def pavement(paths):
    # Replace imported door aprons with the surveyed landings. Retain the
    # original triangle plane at every cut, including the driveway crossfall.
    strips=[]
    for t in paths:
        if abs(t['h1']-t['h0'])<.3:continue
        a,v,r=map(np.array,(t['q'],t['v'],t['r']))
        # Maintain the house-side landing next to the higher apron.
        def point(x,z):return a+v*z+r*x
        if t['h1']>t['h0']:
            strips.append(sh.Polygon([point(-2.1,-.13),point(2.1,-.13),point(2.1,1.52),point(-2.1,1.52)]))
            for x in [-2.1,2.1]:
                wall(point(x,0),point(x,1.52),t['h1']+.055,t['h0']-.4)
                wall(point(x,1.52),point(math.copysign(.68,x),1.52),t['h1']+.055,t['h0']-.4)
    cut = sh.union_all(strips+[sh.Polygon(t['poly']).buffer(.069,join_style='mitre') for t in paths])
    sh.prepare(cut)
    edits={}
    with (T/'places/snowgate_bays.bin').open('rb') as f:
        for j in range(struct.unpack('<I',f.read(4))[0]):
            k,size,n=struct.unpack('<III',f.read(12))
            edits[k]=np.frombuffer(f.read(n*28),'<u4,(3,)f4,(3,)f4')
    walk=[]
    parking=[]
    streets=[]
    for name,path,k,raw in batches('snowgate'):
        if 'streets' in path:
            if name in ('Asphalt','Sidewalk','Kerb'):
                streets.append(np.frombuffer(raw[0],'<f4').reshape(-1,3,3))
            continue
        if name=='Asphalt':
            # Use the same drainage plane for the full forecourt and its bays.
            a=np.frombuffer(raw[0],'<f4').reshape(-1,3,3).astype(float)
            c=np.frombuffer(raw[2],'<f4').reshape(-1,3,4)
            for i,tri in enumerate(a):
                x,y,z=tri.T
                slab=30.39504-.012*(x-6924.64)+.012*(z-1265.31)
                t=ease((z-1254.4)/6.)
                y[:]=y*(1-t)+(slab-.025)*t
                n=np.cross(tri[2]-tri[0],tri[1]-tri[0])
                if np.linalg.norm(n)<1e-9:continue
                pages[k].append((tri,n/np.linalg.norm(n),c[i,0]))
                parking.append(tri)
            continue
        if k not in edits:continue
        p=np.frombuffer(raw[0],'<f4').reshape(-1,3,3).copy()
        e=edits[k]
        p[e['f0'],:,1]=e['f1']
        N=np.frombuffer(raw[1],'<f4').reshape(-1,3,3).copy()
        N[e['f0']]=e['f2'][:,None,:]
        C=np.frombuffer(raw[2],'<f4').reshape(-1,3,4)
        xy=p[:,:,[0,2]]
        polys=sh.polygons(xy)
        hit=sh.intersects(cut,polys)
        for i in range(len(p)):
            c=C[i,0]
            cx,cy,cz=p[i].mean(0)
            if 6739<=cx<=6798 and 1178<=cz<=1202.8+.36*(cx-6740):continue
            if abs(c[0]*255-154)<.1:
                x,h,z=p[i].mean(0)
                if not ((6739<=x<=6798 and 1179<=z<=1223) or (6623<x<6637.15 and z<1162.1)):continue
            parts=[p[i]]
            if hit[i]:
                if polys[i].area<.000001:continue
                clip=polys[i].difference(cut)
                parts=[]
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(clip)):
                    XZ=sh.get_coordinates(tri)[:3]
                    if tri.area<.000001:continue
                    a=np.linalg.solve(np.column_stack((xy[i],np.ones(3))),p[i,:,1])
                    P=np.column_stack([XZ[:,0],XZ@a[:2]+a[2],XZ[:,1]])
                    if np.cross(P[2]-P[0],P[1]-P[0])@N[i,0]<0:P=P[::-1]
                    parts.append(P)
            for tri in parts:
                pages[k].append((tri,N[i,0],c))
                if round(c[0]*255)==208:walk.append(tri)
                elif round(c[0]*255)!=154:parking.append(tri)
    return dict(walk=np.array(walk),parking=np.array(parking),streets=np.concatenate(streets))

def foundations_at_walls(s,ground):
    # Span the sub-metre cut where a recessed parking pad meets a wall.
    for k,foot,h in footprints(s):
        if k==2312:continue
        for block in sh.get_parts(foot):
            coords=sh.get_coordinates(block.exterior)
            for a,b in zip(coords,coords[1:]):
                xy=np.linspace(a,b,1+math.ceil(np.linalg.norm(b-a)/.3))
                u,v=np.floor(xy.T).astype(int)
                bottom=np.min([ground[v-1100+j,u-6550+i] for i in (0,1) for j in (0,1)])
                if bottom<h-.10:wall(a,b,h-.029,bottom-.15,.085)

def aprons(plates):
    # Close the boundary below each exposed parking face, never a free
    # edge suspended above an adjacent, lower pedestrian terrace.
    edges={}
    for tri in plates:
        for a,b in zip(tri,np.roll(tri,1,axis=0)):
            key=tuple(sorted([tuple(np.round(p,3)) for p in (a,b)]))
            if key in edges:edges[key]=None
            else:edges[key]=(a,b)
    for pair in edges.values():
        if pair is None:continue
        a,b=pair
        x,h,z=(a+b)*.5
        if (6739<=x<=6798 and 1179<=z<=1223) or np.linalg.norm(a-b)<.006:continue
        down=np.array([0.,3.6,0.])
        quad(page([x,z]),[a,b,b-down,a-down],STONE)

def bake(s):
    paths=json.loads((HERE/'snowgate_paths.json').read_bytes())
    surfaces=pavement(paths)
    changed,ground,h0=generate(s,surfaces)
    aprons(surfaces['parking'])
    # Do not lower a foundation with the driveway clearance margin.
    for k,foot,h in footprints(s):
        q=window(foot,.18)
        inside=sh.intersects_xy(foot.buffer(.12),X[q],Z[q])
        fixed=changed[q]&inside
        ground[q]=np.where(fixed,h-.035,ground[q])
    # Two approximately half-height terraces along the uphill rear of 16.
    for offset,rise in [(1.38,.64),(2.52,1.21)]:
        m=np.array([6849.02,1259.74])+np.array([-.1316,.9913])*(11.3+offset)
        v=np.array([.9913,.1316])
        wall(m-v*5.28,m+v*5.28,27.66+rise,27.25)
        at=(X-m[0])*.9913+(Z-m[1])*.1316
        back=-(X-m[0])*.1316+(Z-m[1])*.9913
        shelf=(abs(at)<5.3)&(back>0)&(back<1.2)
        ground[shelf]=27.66+rise-.08
        changed[shelf]=True
    # The three revised driveways share the surveyed pavement at the toe.
    lots=unpack(s,'地图/地块.geojson')['features']
    for i,z0,y,dx,dz in [(101,1222.34,27.465,-.002,.006),(103,1181,23.51,-.003,.012),(58,1258,27.78,.006,-.054)]:
        lot=shape(lots[i]['geometry'])
        def tile(x,z):
            return [x,y+dx*(x-(6802.96 if i==101 else lot.centroid.x))+dz*(z-z0),z]
        corners=[tile(x,z) for x,z in sh.get_coordinates(lot)[:4]]
        quad(page(lot.centroid.coords[0]),corners,(185,169,145),True)
        q=window(lot,.6)
        mask=sh.intersects_xy(lot.buffer(.45),X[q],Z[q])
        ground[q]=np.where(mask,np.minimum(ground[q],tile(X[q],Z[q])[1]-.04),ground[q])
        changed[q]|=mask
    # Connect the inset landing of 16 to its driveway underneath the stairs.
    o=np.array([6849.02,1259.74])
    r=np.array([-.9913,-.1316])
    v=np.array([.1316,-.9913])
    def local(x,z):return o+r*x+v*z
    for a,b in [(-2.52,-1.82),(-1.82,-.77)]:
        wall(local(a,.57),local(b,.57),27.658,27.14,1.10)
    steps(paths,ground)
    coast(ground)
    foundations_at_walls(s,ground)
    from snow_court import lower
    lower(s,ground,changed)
    measure(s,ground)
    write(changed,ground,h0)
    out=bytearray()
    n=0
    for name,path,key,raw in batches('snowgate'):
        if 'earth' not in path or (name!='Stone' and key not in pages):continue
        n+=1
        v=np.frombuffer(raw[0],'<f4').reshape(-1,3,3)
        x,y,z=v.mean(1).T
        mask=((x>6623)&(x<6637.15)&(z<1162.1))
        if name!="Stone":mask[:]=False
        cols=[np.frombuffer(arr,'<f4').reshape(len(v),3,-1)[mask] for arr in raw[:3]]
        for i,rows in enumerate(zip(*pages[key])):
            a=np.array(rows)
            if i:a=np.repeat(a[:,None,:],3,axis=1)
            cols[i]=np.concatenate((cols[i],a))
        packed=zlib.compress(b''.join(a.astype('<f4').tobytes() for a in cols),9)
        out+=struct.pack('<III',key,len(cols[0]),len(packed))+packed
    (T/'places/snowgate_walls.bin').write_bytes(struct.pack('<I',n)+out)

if __name__=='__main__':
    import sys
    bake(Path(sys.argv[1]))
