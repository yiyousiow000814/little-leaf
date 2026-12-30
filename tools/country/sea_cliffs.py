"""Close #740's two sea scarps, retaining the existing DEM, coast and roads."""
from pathlib import Path
import json,struct,zlib,math,subprocess as sp
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.spatial import ConvexHull
import shapely as sh
import contourpy

ROOT=Path('game/terrain/cliffs')
DOC=Path('docs/design/godot3d/homes/close48/cliffs')
T=ROOT.parent
def chunk(f):
    size,n=struct.unpack('<II',f.read(8))
    b=zlib.decompress(f.read(n))
    assert len(b)==size
    return b
with (T/'atlas/full.bin').open('rb') as f:
    DEM=np.frombuffer(chunk(f),'<f4').reshape(2934,4668)
from shapely.geometry import Point,shape
from scipy.ndimage import map_coordinates as grid
sites=[('东望港',16275,5679),('极光湾',9693,1101)]
def raw(name,filename):
 return sp.check_output(['git','-c','gc.auto=0','show','f26bba94:docs/design/world/codex/'+name+'/地图/'+filename])
def shapes(name,what):
 return [(shape(q["geometry"]),q["properties"]) for q in json.loads(raw(name,what+'.geojson'))["features"]]
def get(x,z,r):
 xs=np.arange(x-r,x+r+1);zs=np.arange(z-r,z+r+1)
 xx,zz=np.meshgrid(xs,zs); h=grid(DEM,((zz-3)/6,(xx-3)/6),order=1);dh=h*0
 for i in np.unique((xx-3)//768):
    for j in np.unique((zz-3)//768):
        path=T/f'atlas/{i}_{j}.bin'
        if path.exists():
            with path.open('rb') as f:a=np.frombuffer(chunk(f),'<f4').reshape(769,769)
            dh+=grid(a,(zz-3-j*768,xx-3-i*768),order=1)
 return xs,zs,h+dh,dh

def xyz(p,h):return np.r_[p[0],h,p[1]]
def path(ground,cut,x,z,xs,zs):
    lines=contourpy.contour_generator(x=xs,y=zs,z=ground).lines(cut)
    return min((sh.LineString(q) for q in lines if len(q)>100),key=lambda p:p.distance(Point(x,z)))
def rgb(s):
    return np.array(list(bytes.fromhex(s)))
class Mesh:
    def __init__(self):self.faces=[];self.col=[];self.foam=False
    def tri(self,a,b,c,tone):
        self.faces.append((a,b,c));self.col.append(tone)
    def quad(self,a,b,c,d,tone):
        self.tri(a,b,c,tone);self.tri(c,d,a,tone)
    def beam(self,p,q,w,h,tone):
        normal=np.cross(q-p,[0.,1.,0.])
        n=normal*w*.5/np.linalg.norm(normal)
        d=np.array([0.,h,0.])
        ring=[p-n,q-n,q+n,p+n]
        c=rgb(tone)
        self.quad(*ring[::-1],c*.82)
        self.quad(*[r+d for r in ring],c)
        for a,b in zip(ring,ring[1:]+ring[:1]):self.quad(a,b,b+d,a+d,c*.91)
    def write(self,f,origin):
        p=np.array(self.faces,dtype=np.float64).reshape(-1,3,3)-origin
        n=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        d=np.linalg.norm(n,axis=1)
        keep=d>1e-6
        c=np.clip(np.array(self.col).reshape(-1,3)[keep],0,255)
        if self.foam:
            c=np.array([[[r,255,h],[r,255,h],[g,255,h]] if j%2==0 else
                        [[g,255,h],[g,255,h],[r,255,h]] for j,(r,g,h) in enumerate(c)]).reshape(-1,3)
            if hasattr(self,"fall"):c[self.fall:,1]=0
        else:c=c.repeat(3,axis=0)
        hi=np.vstack((p[keep],)).astype('<f4')
        normal=np.repeat(n[keep]/d[keep,None],3,axis=0).astype('<f4')
        raw=hi.tobytes()+normal.tobytes()+np.column_stack((c,np.full(len(c),255))).astype('u1').tobytes()
        b=zlib.compress(raw,7)
        f.write(struct.pack('<II',len(raw),len(b))+b)

def site(index,name,x,z):
    xs,zs,H,delta=get(x,z,150)
    def sample(p):return grid(H,(np.asarray(p)[...,1]-zs[0],np.asarray(p)[...,0]-xs[0]),order=1)
    rng=np.random.default_rng(740+index)
    def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(.00001)
    foot=path(H,1.,x,z,xs,zs)
    ref=foot.project(Point(x,z))
    along=np.arange(-108,109,1.)
    xy=np.array([foot.interpolate(ref+v).coords[0] for v in along])
    base=smooth(xy,1.6,axis=0)
    seaward=unit(np.gradient(smooth(xy,2.6,axis=0),axis=0)[:,::-1]*[1,-1])
    offsets=np.linspace(0.,16.,65)
    transects=sample(base[:,None]-seaward[:,None]*offsets[None,:,None])
    top=transects.max(1)
    inland=offsets[np.argmax(transects>=top[:,None]-1.8,axis=1)]
    inland=smooth(inland,2.4).clip(3.5,13.5)
    blend=np.clip((108.-abs(along))/17,0,1)
    surface=smooth(top,2.8)-.6
    # Make a continuous irregular face. Steepness and ledges vary across
    # faults, but every tier shares vertices with its upper neighbour.
    strata=np.array([0,.044,.106,.22,.253,.34,.363,.44,.52,.54,.605,.685,.782,.806,.92,.965,.986,1])
    outcrop=smooth(rng.normal(size=len(base)),2.15)*1.3
    big=smooth(rng.normal(size=len(base)),6.4)*2.1
    ridge=smooth(rng.normal(size=len(base)),1.3)*.50
    heights=(surface+ridge*.92)*blend+(1-blend)*.1
    heave=1.70*np.sin(along*.072)+1.1*np.sin(along*.14+.5)+outcrop*.25
    toe=base+seaward*(.59+.3*big+.50*outcrop)[:,None]
    crest=base-seaward*(np.minimum(inland*.36,3.65)+.25*outcrop)[:,None]
    inner=base-seaward*inland[:,None]
    wall,guard,foam=Mesh(),Mesh(),Mesh()
    foam.foam=True
    sections=[]
    colors=(['746a66','958478','ac9681','beab93','c1aa8c','a08c83'] if index==0 else
            ['4e535f','68717e','838b96','9ea6aa','b1b9bd','879199'])
    for i,t in enumerate(strata):
        dh=(heights+2.8)*t+heave*np.sin(t*np.pi)*.75-2.8
        ledge=[.35,.65,.22,-.14,.21,.05,.48,.13,-.31,.04,.38,.25,.41,-.37,-.3,.15,.06,0][i]
        err=smooth(rng.normal(size=len(base)),1.35)*.27
        contour=(toe*(1-t**1.9)+crest*t**1.9)+seaward*(blend*(outcrop*.62+ledge+err+big*.47)*np.sin(np.pi*t))[:,None]
        sections.append(np.column_stack([contour[:,0],dh,contour[:,1]]))
    # Return under the inland surface. The upper shelf is solid and never
    # a raised frame along the cliff top.
    back=inner-seaward*1.8
    sections.append(np.column_stack([inner[:,0],np.maximum(sample(inner),heights)+.045,inner[:,1]]))
    sections.append(np.column_stack([back[:,0],sample(back)-.65,back[:,1]]))
    for l,(a,b) in enumerate(zip(sections,sections[1:])):
        level=[0,1,1,2,3,3,2,2,1,2,2,3,2,4,3,4,4,4,5][l]
        for j in range(len(base)-1):
            tide=(a[j,1]+b[j,1])*.5
            fac=1.+.045*big[j]+.055*outcrop[j]+.027*np.sin(.66*along[j]+l*.27)
            rock=(rgb(colors[level])*.50+rgb(colors[2])*.50)*fac
            if index and l>=16:rock=rock*.47+rgb('cadae1')*.53
            wall.quad(a[j],a[j+1],b[j+1],b[j],rock)
    # A continuous rocky foreshore over the wet sand and deeply incised
    # gullies. Derive it from the same 1 m lift grid, return under the
    # terrain at the edges. Do not flatten the adjacent road or yards.
    from scipy.ndimage import maximum_filter
    from scipy.spatial import cKDTree
    xx,zz=np.meshgrid(xs,zs)
    distance=cKDTree(toe[5:-5]).query(np.c_[xx.ravel(),zz.ravel()])[0].reshape(H.shape)
    high=(31.,43.)[index]
    slab=maximum_filter(H,3)
    depth=np.clip((9.-distance)*.5,0,1)*np.clip((high-H)*.2,0,1)
    uplift=np.where(slab>3.,.7*(slab-H)+.23,.26+.095*np.sin(.83*xx)*np.sin(zz*1.3))
    ledge=H+depth*uplift-(1.-depth)*.81
    sheets=np.stack((xx,ledge,zz),axis=-1)
    ok=(depth>0)&(ledge>-.65)
    for j,i in np.argwhere(ok[:-1,:-1]|ok[1:,:-1]|ok[:-1,1:]|ok[1:,1:]):
        shade=rgb(colors[1 if ledge[j,i]<1.8 else 2])*(.95+.13*np.sin(.78*i+.39*j))
        wall.quad(sheets[j,i],sheets[j,i+1],sheets[j+1,i+1],sheets[j+1,i],shade)
    # Faceted, bedded breakfall with a shared mineral hue. Footing sunk
    # through the actual seabed even where the original cove is very deep.
    stones=0
    def block(i,distance,across,width,height):
        nonlocal stones
        p=toe[i]+seaward[i]*distance
        y=sample(p[None])[0]
        if y>.65 or y<min(-4.,-6*width):return
        a=rng.uniform(-.58,.58)
        out=seaward[i]*np.cos(a)+seaward[i,::-1]*[1,-1]*np.sin(a)
        tangent=out[::-1]*[1,-1]
        ring=[]
        for fl,scale in [(min(-height,y-.35),.76),(.14*height,1),(.90*height,.64)]:
            for q in np.arange(6)*np.pi/3:
                uv=p+scale*(out*width*np.cos(q)+tangent*across*np.sin(q))*rng.uniform(.78,1.17)
                ring.append(xyz(uv,fl+height*rng.uniform(-.13,.13)))
        ring=np.array(ring)
        hull=ConvexHull(ring);stones+=1
        shade=rgb(colors[rng.choice([1,2,3,4])])*rng.uniform(.8,1.08)
        for tri,normal in zip(hull.simplices,hull.equations[:,:3]):
            r,s,t=ring[tri]
            if np.dot(np.cross(t-r,s-r),normal)<0:s,t=t,s
            wall.tri(r,s,t,shade*(.87+.14*normal[1]))
    for i in range(9,len(base)-10):
        if rng.random()<.17:
            extent=rng.uniform(.7,2.2)
            block(i,.15,extent*1.34,extent,extent*rng.uniform(1.0,2.95))
            for _ in range(rng.integers(3,9)):
                w=rng.uniform(.08,.6)*extent
                block(i+rng.integers(-3,4),rng.uniform(.3,2.5)*extent,w*rng.uniform(.6,1.75),w,w*rng.uniform(.5,1.8))
    # A short, interrupted band of whitewater anchored to this coastline.
    # Vertex R is cross-shore distance; G is strength. No seabed decal.
    sweep=np.arange(.10,8.1,.2)
    curls=toe[:,None]+seaward[:,None]*sweep[None,:,None]
    bed=grid(ledge,(curls[...,1]-zs[0],curls[...,0]-xs[0]),order=1)
    approach=smooth(sweep[(bed<-.04).argmax(axis=1)],1.35)
    for i in range(7,len(base)-8):
        def water(j,r):
            return xyz(toe[j]+seaward[j]*(r+approach[j]),.062)
        for a,b in [(-.45,.6),(.6,1.8),(1.8,3.8)]:
            foam.quad(water(i,a),water(i+1,a),water(i+1,b),water(i,b),
                      np.array([(a+.45)/4.25,(b+.45)/4.25,blend[i]])*255)
    # One channel reaches the top of the east cove. Follow its 9 m mouth,
    # narrowing over the lip. The original surveyed bed drops here, but
    # the legacy water sheet was stretched up both sides of the rock.
    if not index:
        foam.fall=len(foam.faces)*3
        along_flow=np.array([.740,.673])
        across=np.array([-.673,.740])
        mouth=np.array([16265.,5665.])
        paths=[(-6.9,35.31,4.38,.56),(-5.9,35.91,4.36,.56),(-3.8,35.87,4.23,.49),
               (-1.4,35.80,3.39,.23),(1.7,35.76,2.26,-.05),(3.72,35.70,1.85,-.18),
               (4.31,35.52,1.76,-.35),(4.91,35.06,1.76,-.42),(5.63,34.1,1.81,-.47),
               (6.22,32.2,1.83,-.55),(6.85,29.1,1.76,-.56),(7.46,24.4,1.83,-.47),
               (8.14,17.5,1.98,-.40),(8.89,9.4,2.11,-.21),(9.58,3.9,2.21,-.05),
               (9.91,1.2,2.35,.10),(10.17,.36,2.51,.17),(10.88,.21,2.75,.08),
               (11.94,.12,3.07,.04),(14.2,.069,3.47,-.12),(17.,-.02,3.59,-.03)]
        def flow(i,r):
            d,h,w,off=paths[i]
            wave=.07*np.sin(17.*r+.38*i)+.043*np.sin(32.*r-.37*i)
            u=mouth+along_flow*(d-.46*r*r+wave)+across*(off+w*r)
            return xyz(u,h+wave*(.21 if i>16 else 1.)-.24*r**6*(i<=5))
        for j in range(len(paths)-1):
            for k in range(32):
                a,b=k/16-1,(k+1)/16-1
                foam.quad(flow(j,a),flow(j+1,a),flow(j+1,b),flow(j,b),
                          np.array([(a+1)*.5,(b+1)*.5,1])*255)
    # Landside barrier only above the part facing an approach. Offset from
    # the rim, not from the tide line. Do not outline uninhabited shore.
    access=sh.union_all([q for q,_ in shapes(name,'路面')]+[q for q,r in shapes(name,'地块') if r['kind'] in {'yard','court','walk','garden'}])
    rim=sh.LineString(crest[10:-10])
    rail=rim.offset_curve(1.50)
    if rail.geom_type!='LineString':rail=max(rail.geoms,key=lambda ln:ln.length)
    # Fit guard posts to the actual uppermost rendered triangle.
    triangles=np.asarray(wall.faces)
    start=triangles[:,0]
    u,v=triangles[:,1]-start,triangles[:,2]-start
    cross=lambda a,b:a[:,0]*b[:,2]-a[:,2]*b[:,0]
    det=cross(u,v)
    valid=np.abs(det)>1e-8
    det[~valid]=1.
    samples=[]
    for step in np.linspace(.1,rail.length-.1,1+int(rail.length/1.72)):
        p=rail.interpolate(step)
        if p.distance(access)>24:continue
        j=int(np.linalg.norm(crest-p.coords[0],axis=1).argmin())
        if np.dot(np.array(p.coords[0])-crest[j],seaward[j])>=0:continue
        delta=xyz(p.coords[0],0.)-start
        a,b=cross(delta,v)/det,cross(u,delta)/det
        inside=valid&(a>=0)&(b>=0)&(a+b<=1)
        height=max(sample(np.array(p.coords))[0],(start[:,1]+a*u[:,1]+b*v[:,1])[inside].max(initial=-100.))
        samples.append((p,xyz(p.coords[0],height),step))
    measured=[]
    for j,(p,w,step) in enumerate(samples):
        if (j==0 or step-samples[j-1][2]>2.1) and (j==len(samples)-1 or samples[j+1][2]-step>2.1):continue
        guard.beam(w+[-.071,-.42,0],w+[.071,-.42,0],.142,1.54,'5e5144')
        guard.beam(w+[-.080,1.07,0],w+[.080,1.07,0],.16,.084,'96795b')
        measured.append([*w,p.distance(rim),p.distance(access)])
        if j and step-samples[j-1][2]<2.1:
            last=samples[j-1][1]
            for dy,w0,h0 in ((.51,.066,.082),(.97,.1,.11)):
                guard.beam(w+[0,dy,0],last+[0,dy,0],w0,h0,'9d7b57')
    print(name,len(wall.faces),stones,len(guard.faces),len(foam.faces),len(measured),'rim',round(rim.distance(access),2), 'height',H[150,150])
    return wall,guard,foam,measured

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True,parents=True)
    DOC.mkdir(exist_ok=True,parents=True)
    with (DOC/'guards.csv').open('w',encoding='utf-8-sig') as report:
        report.write('site,x,height,z,rim_distance,access_distance\n')
        for index,(name,x,z) in enumerate(sites):
            wall,guard,foam,measured=site(index,name,x,z)
            for row in measured:report.write(name+','+','.join(f'{a:.4f}' for a in row)+'\n')
            with (ROOT/('aurora.bin' if index else 'oyster.bin')).open('wb') as f:
                for m in (wall,guard,foam):m.write(f,np.array([x,0.,z]))
