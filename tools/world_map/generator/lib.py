import numpy as np, math, random
from scipy import ndimage as ndi
from shapely.geometry import *
from shapely.ops import polygonize, unary_union, split
from shapely.strtree import STRtree
from shapely import affinity
from PIL import Image
FONT="WenQuanYi Zen Hei"
def fbm(shape,cell,octv=5,seed=0,gain=.5,ridged=False):
    r=np.random.default_rng(seed);H,W=shape;out=np.zeros(shape,np.float32);a=1;t=0
    for o in range(octv):
        c=cell/2**o
        if c<1.5:break
        g=r.uniform(-1,1,(int(H/c)+5,int(W/c)+5)).astype(np.float32)
        ys=np.arange(H)/c+1;xs=np.arange(W)/c+1
        # bicubic separable
        n=ndi.zoom(g,1,order=1)
        yy=ndi.map_coordinates(g,np.meshgrid(ys[::4] if c>=16 else ys,xs[::4] if c>=16 else xs,indexing='ij'),order=3)
        if c>=16: yy=np.asarray(Image.fromarray(yy.astype(np.float32)).resize((yy.shape[1]*4,yy.shape[0]*4),Image.BICUBIC))[:H,:W]
        if ridged: yy=1-2*np.abs(yy)
        out+=a*yy;t+=a;a*=gain
    return out/t
def smooth(pts,n=12,closed=False):
    P=[np.array(p,float) for p in pts]
    P=[P[-1]]+P+[P[0],P[1]] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    o.append(tuple(P[-2]))
    return o
def dist(line_or_poly,shape,s):
    """distance (map units) to geometry boundary, raster scale s px/unit"""
    from PIL import ImageDraw
    H,W=shape;q=2
    im=Image.new('L',(W//q,H//q),0);d=ImageDraw.Draw(im)
    gs=getattr(line_or_poly,'geoms',[line_or_poly])
    for g in gs:
        if g.geom_type=='Polygon': d.polygon([(x*s/q,y*s/q) for x,y in g.exterior.coords],fill=1)
        else: d.line([(x*s/q,y*s/q) for x,y in g.coords],fill=1)
    m=np.asarray(im)
    e=ndi.distance_transform_edt(m==0)*q/s
    if any(g.geom_type=='Polygon' for g in gs): e=e-ndi.distance_transform_edt(m)*q/s
    return np.asarray(Image.fromarray(e.astype(np.float32)).resize((W,H),Image.BICUBIC))
def sst(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def ramp(v,stops):
    out=np.empty(v.shape+(3,),np.float32);xs=[s[0] for s in stops];c=np.array([hexc(s[1]) for s in stops])
    for k in range(3): out[...,k]=np.interp(v,xs,c[:,k])
    return out
def mix(a,b,t): return a+(b-a)*t[...,None]
def shade(h,z,sm=0):
    if sm:h=ndi.gaussian_filter(h,sm)
    gy,gx=np.gradient(h);gx=gx*z;gy=gy*z
    n=np.sqrt(gx*gx+gy*gy+1);L=np.array([-.55,-.6,.6]);L/=np.linalg.norm(L)
    return (-gx*L[0]-gy*L[1]+L[2])/n/L[2]
def tree_sprites(cols,r):
    out=[]
    S=int(r*2+5)
    yy,xx=np.mgrid[0:S,0:S];c=S/2-.5
    for col in cols:
        d=np.hypot(xx-c+r*.15,yy-c+r*.15);ds=np.hypot(xx-c-r*.35,yy-c-r*.4)
        a=np.clip(r-d+.5,0,1);sh=np.clip(r-ds+.5,0,1)*.35
        li=1.12-.35*((xx-c)+(yy-c)+2*r)/(4*r)
        rgb=hexc(col)[None,None]*li[...,None]
        out.append((a.astype(np.float32),sh.astype(np.float32),rgb.astype(np.float32)))
    return out,S
def stamp(img,pts,sprites,S,rng):
    H,W=img.shape[:2]
    for x,y in sorted(pts,key=lambda p:p[1]):
        X=int(x-S/2);Y=int(y-S/2)
        if X<0 or Y<0 or X+S>=W or Y+S>=H: continue
        a,sh,rgb=sprites[rng.integers(len(sprites))]
        v=img[Y:Y+S,X:X+S];v*=(1-sh*(1-a))[...,None];v*=(1-a)[...,None];v+=rgb*a[...,None]
def scatter(prob,step,rng,s):
    """jittered grid points (px) accepted by probability raster"""
    H,W=prob.shape;g=step*s
    ys,xs=np.mgrid[0:H/g,0:W/g];xs=(xs+rng.uniform(0,1,xs.shape))*g;ys=(ys+rng.uniform(0,1,ys.shape))*g
    xi=np.clip(xs.astype(int),0,W-1);yi=np.clip(ys.astype(int),0,H-1)
    k=rng.uniform(0,1,xs.shape)<prob[yi,xi]
    return list(zip(xs[k],ys[k]))
def rsplit(poly,area,rnd,jit=.12,angle=None,mind=0):
    """recursive block split -> list of cut lines, blocks"""
    A=area(poly.centroid) if callable(area) else area
    if poly.area<A*rnd.uniform(.8,1.5) or poly.geom_type!='Polygon': return [],[poly]
    r=poly.minimum_rotated_rectangle;c=list(r.exterior.coords)
    e=[(math.dist(c[i],c[i+1]),c[i],c[i+1]) for i in range(2)]
    L,a,b=max(e)
    if min(e)[0]<mind: return [],[poly]
    ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
    t=.5+rnd.uniform(-jit,jit);d=c[3] if (a,b)==(c[0],c[1]) else c[0]
    px,py=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
    ctr=r.centroid;off=(ctr.x-(a[0]+b[0])/2,ctr.y-(a[1]+b[1])/2)
    mx,my=px+off[0],py+off[1];R=2*L+99;th=math.atan2(uy,ux)+math.pi/2+rnd.uniform(-.09,.09)
    ln=LineString([(mx-R*math.cos(th),my-R*math.sin(th)),(mx,my),(mx+R*math.cos(th+.0),my+R*math.sin(th))])
    try: parts=[g for g in split(poly,ln).geoms if g.geom_type=='Polygon']
    except Exception: return [],[poly]
    if len(parts)<2: return [],[poly]
    cut=ln.intersection(poly);cuts=[g for g in getattr(cut,'geoms',[cut]) if g.geom_type=='LineString' and g.length>1]
    bl=[]
    for p in parts:
        q,w=rsplit(p,area,rnd,jit,angle,mind);cuts+=q;bl+=w
    return cuts,bl
def path(pts,close=False): return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+('Z' if close else '')
def gpath(g):
    if g.is_empty:return ''
    if g.geom_type=='Polygon': return path(g.exterior.coords[:-1],1)+''.join(path(i.coords[:-1],1) for i in g.interiors)
    if g.geom_type=='LineString':return path(g.coords)
    return ''.join(gpath(x) for x in g.geoms)
def rect(cx,cy,w,d,ang=0):
    c,s=math.cos(ang),math.sin(ang)
    return Polygon([(cx+x*c-y*s,cy+x*s+y*c) for x,y in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))])
class Occ:
    def __init__(s,cell=60): s.c=cell;s.g={}
    def keys(s,p):
        a,b,c,d=p.bounds
        return [(i,j) for i in range(int(a//s.c),int(c//s.c)+1) for j in range(int(b//s.c),int(d//s.c)+1)]
    def hit(s,p):
        return any(q.intersects(p) for k in s.keys(p) for q in s.g.get(k,()))
    def add(s,p):
        for k in s.keys(p): s.g.setdefault(k,[]).append(p)
def frontage(line,hw,occ,bad,rnd,w=(12,18),d=(10,15),gap=(1,5),setb=2,skip=.05,sides=(1,-1),start=4,meta=None):
    """rect buildings along both sides; returns dicts"""
    out=[]
    for sd in sides:
        s=start
        while s<line.length-3:
            ww=rnd.uniform(*w);dd=rnd.uniform(*d);m=s+ww/2
            if m+ww/2>line.length:break
            a=line.interpolate(max(0,m-3));b=line.interpolate(min(line.length,m+3));p=line.interpolate(m)
            th=math.atan2(b.y-a.y,b.x-a.x);nx,ny=-math.sin(th)*sd,math.cos(th)*sd
            o=hw+setb+dd/2;R=rect(p.x+nx*o,p.y+ny*o,ww,dd,th)
            if rnd.random()>skip and not occ.hit(R.buffer(.6)) and not bad(R):
                occ.add(R);out.append(dict(p=R,s=m,side=sd,th=th,w=ww,d=dd));s+=ww+rnd.uniform(*gap)
            else: s+=4 if rnd.random()>.2 else ww
    return out
def bsvg(b,roofs,rnd,sh=2.2,sw=.5,col=None):
    """building: shadow + two-tone roof"""
    c=list(b['p'].exterior.coords)[:4];col=col or rnd.choice(roofs)
    (a,b1,c1,d)=c if b['w']>=b['d'] else (c[1],c[2],c[3],c[0])
    m1=((a[0]+d[0])/2,(a[1]+d[1])/2);m2=((b1[0]+c1[0])/2,(b1[1]+c1[1])/2)
    k=hexc(col);dk='#%02x%02x%02x'%tuple(int(v*.83) for v in k);lt=col
    up=(a[1]+b1[1])<(c1[1]+d[1])
    A,B=(lt,dk) if up else (dk,lt)
    shd=path([(x+sh,y+sh*1.1) for x,y in c],1)
    return shd,f'<path d="{path([a,b1,m2,m1],1)}" fill="{A}"/><path d="{path([m1,m2,c1,d],1)}" fill="{B}"/><path d="{path(c,1)}" fill="none" stroke="#5d4a3c" stroke-width="{sw}"/>'
class T:
    def __init__(s): s.o=[]
    def t(s,x,y,t,z=16,c='#3a2f26',anc='middle',rot=0,w='bold',halo='#fffaf0',hw=None,sp=0,op=1,it=False):
        r=f' transform="rotate({rot:.1f} {x:.1f} {y:.1f})"' if rot else ''
        h=f' stroke="{halo}" stroke-width="{hw or z*.24:.1f}" stroke-linejoin="round" paint-order="stroke"' if halo else ''
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{anc}" font-weight="{w}" letter-spacing="{sp}" opacity="{op}"{" font-style=\"italic\"" if it else ""}{r}{h}>{t}</text>')
    def along(s,line,pos,t,z,c,**k):
        a=line.interpolate(max(0,pos-15));b=line.interpolate(min(line.length,pos+15));p=line.interpolate(pos)
        th=math.degrees(math.atan2(b.y-a.y,b.x-a.x))
        if th>90:th-=180
        if th<-90:th+=180
        r=math.radians(th);s.t(p.x-math.sin(r)*z*.36,p.y+math.cos(r)*z*.36,t,z,c,rot=th,**k)
