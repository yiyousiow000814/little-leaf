"""Match only #740's four boarding stairs against the built quay.
Run from the project root after probe.gd, with QOUT set to the survey folder.
"""
import os, json, subprocess as sp, struct, csv, math
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import Point, LineString, shape

q=Path(os.environ['QOUT'])
out=Path('game/terrain/night')
out.mkdir(exist_ok=True)
qa=Path(__file__).resolve().parent

def original(rel):
    return json.loads(sp.check_output(['git','-c','gc.auto=0','show','f8a58fa9:docs/design/world/codex/'+rel]))

T=original('共用/夜光/灯河步道_石阶.json')['石阶']
R=original('灯河港/地图/道路.geojson')['features']

def read():
 with (q/'scene.bin').open('rb') as f:
  for line in (q/'scene.txt').read_text().splitlines():
   k,ty,ma,n,m,h=map(int,line.split(' ')[:6]);v=np.fromfile(f,np.float32,n*3).reshape(-1,3)
   idx=np.fromfile(f,np.uint32,m) if m else np.arange(n)
   co=np.fromfile(f,np.float32,n*4).reshape(-1,4) if h else None
   yield k,ty,ma,v[idx].reshape(-1,3,3),co[idx].reshape(-1,3,4) if h else None,line.split(' ')[-1]
L=[]
for k,ty,ma,v,co,n in read():
 if ty!=1 or ma!=0:continue
 near=(np.abs(v[:,:,1].min(axis=1)+.88)<.02)&((v[:,:,1]>4).sum(axis=1)==2)&(np.abs(co[:,0,0]-.49019608)<.001)
 for tri in v[near]:
  t=tri[tri[:,1]>4];t=t[t[:,0].argsort()];x,y,z=t.mean(axis=0)
  if abs(z-13150+(x-23600)*.32)<65 and x>23364 and x<24000:L.append(t)
L=np.array(L)


# Coordinates are in game XYZ. Local meshes retain the quay's solid paint.
banks=sorted(sh.get_parts(sh.line_merge(sh.MultiLineString([t[:,[0,2]] for t in L]))),key=lambda g:-g.bounds[3])
assert len(banks)==2
blocks={}
lights=[]
stairs=[]
openings=[]
up=np.array([0.,1.,0.])
def unit(x):return x/np.linalg.norm(x)

def chunk(x):
    return blocks.setdefault(math.floor((x-23412)/32),[[],[],[],[]])

def beam(a,b,w,h,stone=False):
    x=unit(b-a)
    z=np.cross(x,up)
    z=unit(z) if np.linalg.norm(z)>.01 else np.array([0.,0.,1.])
    y=np.cross(z,x)
    pos=(a+b)*.5
    m=np.stack([b-a,y*h,z*w,pos],axis=1)
    if stone:
        # The town shell shader expects vertex paint in sRGB. Copy the
        # adjoining mortar, coping, and brick colours from the wall meshes.
        if w>1.8:
            colour=[.4902,.4863,.5020]
        elif w>1.4:
            colour=[.7647,.7333,.7059]
        else:
            course=round((pos[1]+1.08)/.53)
            unit_no=math.floor((pos[0]+.14*pos[2])/.96)
            colour=([.6471,.6157,.6000],[.6980,.6824,.6588],[.6784,.6588,.6392])[(unit_no+course*2)%3]
        chunk(pos[0])[1].append([*m.ravel(),*colour,1.])
    else:
        chunk(pos[0])[0].append(m)

def barrier(a,b,height):
    d=up*height
    chunk(a[0])[2].extend([a,a+d,b,b,a+d,b+d])

def rail(A,B,terminal=False):
    f=B-A
    for P in [A,B] if terminal else [A]:
        beam(P-.025*up,P+1.12*up,.057,.057)
        beam(P-.018*up,P+.087*up,.147,.147)
        beam(P+.087*up,P+.114*up,.092,.092)
        beam(P+1.053*up,P+1.092*up,.082,.082)
    for high,w,h in [(1.090,.10,.06),(.18,.032,.032),(.98,.032,.032)]:
        beam(A+high*up,B+high*up,w,h)
    n=round(np.linalg.norm(f)/.14)
    for i in range(1,n):
        P=A+(i/n)*f
        beam(P+.19*up,P+.97*up,.018,.018)
    barrier(A,B,1.12)

# A strip lookup for both banks and the kerb. The shader is bound only to
# static street triangles in the surveyed stretch, never the whole town.
size=2176
grid=np.linspace(23412,23955,size)
lut=[]
def strip(xyz,s,gates):
    x=xyz[:,0]
    z=np.interp(grid,x,xyz[:,2])
    height=np.interp(grid,x,xyz[:,1])
    run=np.interp(grid,x,s)
    gain=1/np.hypot(1,np.gradient(z,grid))
    for left,right,_ in gates:gain[(run>=left)&(run<=right)]=0
    lut.append(np.stack([z,height,run,gain],axis=1))
for idx,g in enumerate(banks):
    sign=1 if idx==0 else -1
    coords=np.asarray(g.coords)
    if coords[0,0]>coords[-1,0]:coords=coords[::-1]
    yvals={tuple(v[[0,2]]):float(v[1]) for v in L.reshape(-1,3)}
    xyz=np.array([[x,yvals[x,z],z] for x,z in coords if 23390<x<23980])
    assert np.all(np.diff(xyz[:,0])>0)
    g=LineString(xyz[:,[0,2]])
    S=np.r_[0,np.linalg.norm(np.diff(xyz[:,[0,2]],axis=0),axis=1).cumsum()]
    def sample(s):
        return np.array([np.interp(s,S,c) for c in xyz.T])
    def at(s,off=.0):
        d=sample(s+.2)-sample(s-.2)
        return sample(s)+off*unit(np.array([d[2],0.,-d[0]]))*sign
    gates=[]
    for o in R:
        r=shape(o['geometry'])
        if not r.intersects(g):continue
        p=r.intersection(g)
        if not 23412<p.x<23955:continue
        a=g.project(p)
        w=o['properties']['width']*.5+.5
        gates.append((a-w,a+w,'bridge'))
    for i,t in enumerate(T):
        P=Point(t['上口'])
        if g.distance(P)>4:continue
        a=g.project(P)
        A=sample(a)
        gates.append((a,a+1.6,'stairs'))
        f=np.array(t["往下走的方向"])-np.array(t['上口'])
        f=unit(np.array([f[0],0.,f[1]]))
        n=np.array([f[2],0.,-f[0]])*sign
        def pos(s,o,y):
            v=A+s*f+o*n
            v[1]=y
            return v
        level=t['路面海拔']
        assert abs(level-A[1])<.19
        y=level
        s=0.
        def slab(lo,hi,h):
            # Keep the tread on the water side of the existing projecting cap.
            B=pos(lo,.315,h)
            C=pos(hi,.315,h)
            D=pos(lo,1.815,h)
            E=pos(hi,1.815,h)
            chunk(B[0])[3].extend([B,C,D,C,D,E])
            h0=h-.075
            beam(pos(lo,1.065,h0),pos(hi,1.065,h0),1.50,.15,True)
            # Carry the full stair weight back into the wall below its cap.
            # Lower courses have a 24 mm mortar bed and a half-course reveal.
            beam(pos(lo+.001,.79,(h-.15-1.08)*.5),pos(hi-.001,.79,(h-.15-1.08)*.5),1.92,h-.15+1.08,True)
            runs.append((lo,hi,h-.15))
        runs=[]
        slab(-.025,1.62,y)
        s=1.62
        rail_line=[(0.,level),(s,level)]
        landings=[]
        for j,count in enumerate(t['三段各几级']):
            for k in range(count):
                y-=t['每级高']
                slab(s,s+.29,y)
                s+=.29
            rail_line.append((s,y))
            length=1.3 if j<2 else 2.6
            for k in range(2 if j<2 else 4):slab(s+k*.65,s+(k+1)*.65,y)
            light=pos(s+length*.5,.27,y+.95)
            beam(light-n*.29,light,.064,.062)
            for z0,z1 in [(-.125,-.085),(.085,.125)]:
                beam(light+up*z0,light+up*z1,.18,.18)
            landings.append(light.tolist())
            lights.append([*(light+n*.13),2])
            s+=length
            rail_line.append((s,y))
        assert abs(y-.55)<.003
        for k in range(5):
            y-=t['每级高']
            slab(s,s+.29,y)
            s+=.29
        for course in range(17):
            base=-1.08+course*.53
            x=.002
            while x<s-.02:
                end=min(s-.002,x+(.46 if x<.01 and course%2 else .96))
                for lo,hi,top in runs:
                    start=max(lo,x)
                    stop=min(hi,end)
                    if stop-start<.026 or base>top-.045:continue
                    center=(base+min(top-.018,base+.506))*.5
                    beam(pos(start+.001,1.763,center),pos(stop-.001,1.763,center),.047,2*(center-base),True)
                x=end+.024
        # No upright floats between the rescue ring and the handrail.
        for dx in [-.146,.146]:
            bracket=at(a-1.04+dx,-.30)
            beam(bracket+.94*up,bracket+1.08*up,.026,.032)
            beam(bracket+.94*up,at(a-1.04+dx,-.45)+.94*up,.026,.032)
        for j,((lo,h),(hi,h2)) in enumerate(zip(rail_line,rail_line[1:-1])):
            A0=pos(lo,1.76,h)
            A1=pos(hi,1.76,h2)
            for high,w in [(.5,.032),(1.03,.066)]:
                beam(A0+up*high,A1+up*high,w,w)
            m=math.ceil((hi-lo)/1.24)
            for k in range(m+int(j==5)):
                b=A0+(A1-A0)*k/m
                beam(b-.20*up,b+up*1.04,.048,.048)
            barrier(A0-.2*up,A1-.2*up,1.25)
        back=pos(0,-.3,A[1])
        far=pos(0,1.76,level)
        for high in [.5,1.03]:beam(back+up*high,far+up*high,.06,.05)
        barrier(back,far,1.06)
        stairs.append(dict(index=i,design=t['上口'],point=A.tolist(),along=f.tolist(),water=n.tolist(),
            level=level,end=s,rise=t['每级高'],steps=t['三段各几级'],lights=landings,
            buoy=(at(a-1.04,-.445)+up*.66).tolist()))
    gates.sort()
    start,stop=np.interp([23412,23955],xyz[:,0],S)
    cursor=start
    for lo,hi,kind in gates+[(stop,stop,'end')]:
        if kind!='end':
            openings.append([kind,idx,*at(lo,-.30),*at(hi,-.30),hi-lo])
        m=max(1,round((lo-cursor)/1.9))
        nodes=[at(v,-.30) for v in np.linspace(cursor,lo,m+1)]
        for j in range(m):rail(nodes[j],nodes[j+1],j==m-1)
        cursor=hi
    for v in np.arange(start+4.5,stop,9.):
        if any(l-.8<v<h+(18 if tag=='stairs' else .8) for l,h,tag in gates):continue
        lights.append([*(at(v,.81)-up*.95),0])
        lights.append([*(at(v,-.3)+up*.95),1])
    strip(xyz,S,gates)
assert len(stairs)==4 and len(openings)==13
street=next(shape(o['geometry']) for o in R if o['properties'].get('name')=='灯河步道')
curb=street.offset_curve(4.3,join_style='mitre')
xz=np.array(curb.coords)
s=np.r_[0,np.linalg.norm(np.diff(xz,axis=0),axis=1).cumsum()]
A=lut[0]
yz=np.interp(xz[:,0],grid,A[:,1])
strip(np.stack([xz[:,0],yz,xz[:,1]],axis=1),s,[])
for j in range(24,size,48):
    z,y,_,_=lut[2][j]
    lights.append([grid[j],y+.35,z-.5,3])

stairs.sort(key=lambda t:t['index'])
with (out/'quay.bin').open('wb') as f:
    def write(data):
        f.write(struct.pack('<I',len(data)))
        f.write(data)
    write(json.dumps(dict(stairs=stairs,lights=lights),separators=(',',':')).encode())
    write(np.asarray(lut,'<f4').tobytes())
    for k,block in sorted(blocks.items()):
        f.write(struct.pack('<f',23412+k*32+16))
        for part in block:write(np.asarray(part,'<f4').tobytes())
with (qa/'openings.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['kind','bank','from_east','from_height','from_north','to_east','to_height','to_north','width'])
    for row in openings:w.writerow([*row[:2],*map(lambda x:round(x,3),row[2:])])
for t in stairs:print(t['point'],t['level'],t['end'])
print('cells',len(blocks),'beams/slabs/rail verts/tread verts',np.sum([[len(p) for p in cell] for cell in blocks.values()],axis=0))
