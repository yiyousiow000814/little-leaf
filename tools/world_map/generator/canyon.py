# 红岩峡谷: a gorge north of 红岩村 that opens westward into a wide valley with flat-topped buttes.
# height model at 1 m -> cany.pkl: heights for the 6 m grid, polygons of the rock layers, cast shadow, cracks, grass
import sys;sys.path.insert(0,'/tmp/h')
import numpy as np,math,pickle,random,scipy.ndimage as ndi
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import rotate,scale,translate
from skimage.measure import find_contours
X0,Y0,X1,Y1=13950,6240,15522,6900;W_,H_=X1-X0,Y1-Y0
def noise(cell,seed,oct=3):
    r=np.random.RandomState(seed);o=np.zeros((H_,W_),np.float32);a=1;t=0
    for i in range(oct):
        c=max(2,cell/2**i);g=r.rand(int(H_/c)+4,int(W_/c)+4).astype(np.float32);yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32);o+=a*(ndi.map_coordinates(g,[yy/c+1,xx/c+1],order=2)*2-1);t+=a;a*=.5
    return o/t
def curve(P,n=4):
    d=list(P)
    for _ in range(n): d=[d[0]]+[z for a,b in zip(d,d[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[d[-1]]
    return d
#  x, y, half width of the opening, height of the floor
C=[(15450,6622,7,176),(15400,6655,15,140),(15330,6706,23,112),(15250,6766,28,97),(15165,6783,29,91),(15090,6742,29,89),(15010,6696,30,88),(14940,6655,50,87),(14870,6600,112,86),(14760,6545,186,85),(14630,6520,208,84),(14510,6530,168,83),(14405,6562,98,82),(14310,6594,50,81),(14200,6632,25,79.5),(14090,6664,12,78)]
P=curve([c[:2] for c in C]);cl=LineString(P);sk=np.array([cl.project(Point(c[:2])) for c in C]);sk[0]=0;sk[-1]=cl.length
ss=np.arange(0,cl.length,1.);pts=np.array([cl.interpolate(s).coords[0] for s in ss]);hw=np.interp(ss,sk,[c[2] for c in C]);fz=np.interp(ss,sk,[c[3] for c in C]);hw=ndi.gaussian_filter1d(hw,12);fz=ndi.gaussian_filter1d(fz,9)
idx=np.full((H_,W_),-1,np.int32);ix=(pts[:,0]-X0).astype(int);iy=(pts[:,1]-Y0).astype(int);idx[iy,ix]=np.arange(len(ss));D,(jy,jx)=ndi.distance_transform_edt(idx<0,return_indices=True);S=idx[jy,jx];HW=ndi.gaussian_filter(hw[S].astype(np.float32),6);FZ=ndi.gaussian_filter(fz[S].astype(np.float32),8)
yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32)
base=np.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'canyon_base.npy')).astype(np.float32);bz=ndi.map_coordinates(base,[(yy-6000)/6-.5,(xx-13800)/6-.5],order=1);bz=ndi.gaussian_filter(bz,3)
q=D/HW+noise(90,1)*np.clip((HW-24)/70,.10,.36)+noise(26,2)*np.clip(9/HW,.05,.22);inside=q<1
lb,n=ndi.label(inside);inside=lb==lb[iy[len(iy)//2],ix[len(ix)//2]];inside=ndi.binary_fill_holes(inside)
g=ndi.gaussian_filter(inside.astype(np.float32),1.6);inside=g>.5
import os
from PIL import Image,ImageDraw
WW=pickle.load(open(os.environ.get('CW','/tmp/bt/w106.pkl'),'rb'));from shapely.geometry import box as _box
_q=_box(X0-60,Y0-60,X1+60,Y1+60);BR=Point(15004,6690).buffer(95);K=[]
for r in WW['roads']:
    if r['l'].intersects(_q) and not r.get('cany'):
        g=r['l'].intersection(_q);g=g.difference(BR) if r.get('n')=='云端公路' else g;K.append(g.buffer(r['w']/2+(15 if r['c'] in('hw','rural') else 7)))
K+=[b['g'].buffer(9) for b in WW['blds'] if b['g'].intersects(_q)]+[a['g'].buffer(7) for a in WW['areas'] if a.get('g') is not None and a['k'] in('court_d','sandp','court','parking') and a['g'].intersects(_q)]
im=Image.new('L',(W_,H_));dr=ImageDraw.Draw(im)
for g in getattr(unary_union(K),'geoms',[unary_union(K)]):
    if not g.is_empty: dr.polygon([(x-X0,y-Y0) for x,y in g.exterior.coords],fill=1)
inside&=np.asarray(im)==0;inside=ndi.gaussian_filter(inside.astype(np.float32),2.2)>.5;lb,n=ndi.label(inside);inside=lb==np.bincount(lb.ravel())[1:].argmax()+1
din=ndi.distance_transform_edt(inside)
# rock columns that stayed behind in the wide valley (flat tops), x y r height share stretch turn
B=[(14822,6588,17,.90,1.25,.4),(14852,6632,9,.72,1.0,1),(14806,6470,24,.96,1.5,.9),(14772,6640,14,.82,1.3,2.2),(14716,6584,9,.6,1.,0),(14690,6432,17,.90,1.35,2.6),(14622,6646,20,.97,1.5,.2),(14590,6500,12,.78,1.1,1.2),(14520,6410,15,.88,1.6,2.0),(14492,6600,13,.85,1.3,.7),(14432,6512,9,.66,1.2,2.4),(14655,6500,7,.45,1.,0)]
bt=np.zeros((H_,W_),np.float32);n3=noise(14,5);dB=np.full((H_,W_),1e6,np.float32);tops=[]
for x,y,r,h,e,t in B:
    ca,sa=math.cos(t),math.sin(t);u=((xx-x)*ca+(yy-y)*sa)/e;v=(-(xx-x)*sa+(yy-y)*ca);d=np.maximum(np.abs(u),np.abs(v))*.55+np.hypot(u,v)*.55+n3*3.2-r;m=ndi.gaussian_filter((d<0).astype(np.float32),1.1)>.5;db=ndi.distance_transform_edt(~m)
    f=np.interp(db,[0,1.4,4.6,6.2,9.5,24],[1,.93,.42,.38,.16,0])*h;bt=np.maximum(bt,f.astype(np.float32));dB=np.minimum(dB,db);tops.append((x,y,m))
wide=np.clip((HW-34)/60,0,1);led=np.clip(.5+noise(60,7)*1.5,0,1)       # ledge here, smooth wall there
def prof(d,led,wide):
    a=np.interp(d,[0,.9,3.2,4.4],[1,.95,.60,.54]);b=np.interp(d,[0,.9,3.2,8.4,11.4,12.6],[1,.95,.60,.54,.28,.24]);c=np.interp(d,[0,.9,3.2,4.4,7.4,8.6],[1,.95,.60,.54,.28,.24])
    r=c*(1-led)+b*led;tal=np.interp(d,[8.4,20],[.24,0])*(1-wide)+np.interp(d,[9,20,52],[.24,.13,0])*wide
    return np.where(d<8.4+4.2*led,r,np.minimum(r,tal)).astype(np.float32)
dd=np.maximum(0,din+n3*1.5*np.clip(din/4,0,1));f=prof(dd,led,wide);f=np.maximum(f,bt*(din>14));f=np.where(inside,f,1)
f=ndi.gaussian_filter(f,.6);depth=np.clip(bz-FZ,2,None);fade=np.clip((bz-FZ)/14,0,1)                        # at the mouth the walls sink into the plain
z=np.where(inside,FZ+depth*f,bz)
# the 6 m grid of the world
gx=np.arange(X0//6+1,X1//6-1);gy=np.arange(Y0//6+1,Y1//6-1);k=ndi.uniform_filter(z,5);k2=ndi.uniform_filter(inside.astype(np.float32),5);cx=(gx*6+3-X0);cy=(gy*6+3-Y0);ZG=k[np.ix_(cy,cx)];MG=k2[np.ix_(cy,cx)]>.02
# the changes made for the 3D world: exact on the 6 m grid, smoothed in between for the drawing
import redrock
_cx,_cy,_b,_a=redrock.heights();_n=ZG.shape;_dg=np.zeros((H_//6+3,W_//6+3),np.float32);_dg[_cy-Y0//6+1,_cx-X0//6+1]=_a-_b
_kp={(int(q[0]),int(q[1])) for q in np.loadtxt(os.path.join(os.path.dirname(os.path.abspath(redrock.__file__)),'redrock_keep.csv'),delimiter=',',skiprows=1,ndmin=2)};_ok=(_cx>=gx[0])&(_cx<=gx[-1])&(_cy>=gy[0])&(_cy<=gy[-1])&np.array([(a,b) not in _kp for a,b in zip(_cx,_cy)]);print('3D changes',len(_cx),'outside the canyon grid',int((~_ok).sum()))
ZG[_cy[_ok]-gy[0],_cx[_ok]-gx[0]]=_a[_ok];MG[_cy[_ok]-gy[0],_cx[_ok]-gx[0]]=True
DZ=ndi.gaussian_filter(ndi.map_coordinates(_dg,[(yy-Y0-2.5)/6+1,(xx-X0-2.5)/6+1],order=1),1.6);z=z+DZ
# the side gullies are dents in the slope: the relief of the ground shows them, only the edge of the gorge is a cliff
inside=ndi.gaussian_filter(inside.astype(np.float32),1.2)>.5;_up=np.clip((DZ-5)/12,0,1);_rn=_up*(3.4*noise(22,23)+1.6*noise(7,24));f=np.where(inside,np.clip((z+_rn*np.clip(ndi.gaussian_gradient_magnitude(z,2)/1.2,.15,1.6)*2.2-FZ)/depth,0,1),1).astype(np.float32);din=ndi.distance_transform_edt(inside)
tops.append((0,0,ndi.binary_opening(inside&(DZ>14)&(f>.86),iterations=3)))
def polys(m,lv=.5,sig=.7,tol=.22,amin=5):
    a=np.pad(ndi.gaussian_filter(m.astype(np.float32),sig) if m.dtype==bool else m,1,constant_values=0);R=[]
    for c in find_contours(a,lv):
        if len(c)<8: continue
        p=Polygon([(X0+u[1]-.5,Y0+u[0]-.5) for u in c]).buffer(0)
        if p.area>amin: R.append(p)
    R.sort(key=lambda p:-p.area);o=None
    for p in R: o=p if o is None else o.symmetric_difference(p)
    if o is None: return MultiPolygon()
    o=o.simplify(tol).buffer(0);return MultiPolygon([u for u in getattr(o,'geoms',[o]) if u.geom_type=='Polygon' and u.area>amin])
LV=[.965,.84,.72,.60,.50,.39,.28,.17,.08,.02];layers=[polys(inside)]+[polys(np.where(inside,1-f,0).astype(np.float32),1-l) for l in LV]
# shadow: the sun stands in the north-west, .36 east and .44 south for every metre of height
sh=np.zeros((H_,W_),bool)
for t in np.arange(1,100,1.): dx,dy=.36*t,.44*t;s=ndi.shift(z,(dy,dx),order=1,mode='nearest',prefilter=False);sh|=s-t>z+.35
# the decks of the two bridges throw a narrow shadow far below, onto the wall and the floor
DK=[]
for r in WW['roads']:
    if r.get('n')=='云端公路' and r['l'].distance(Point(15004,6690))<30: DK.append((r['l'].intersection(Point(15004,6690).buffer(60)).buffer(6.6,cap_style=2),float(bz[6690-Y0,15060-X0])))
_i5=np.nonzero(inside[:,15168-X0])[0];DK.append((LineString([(15168.4,Y0+_i5.max()+1.6),(15169.4,Y0+_i5.min()-1.6)]).buffer(1.1,cap_style=2),float(bz[_i5.max()+3,15168-X0])))
dsh=np.zeros((H_,W_),bool)
for g,zd in DK:
    im=Image.new('L',(W_,H_));ImageDraw.Draw(im).polygon([(x-X0,y-Y0) for x,y in max(getattr(g,'geoms',[g]),key=lambda u:u.area).exterior.coords],fill=1);m0=np.asarray(im)>0;h=np.zeros((H_,W_),bool)
    for t in np.arange(4,130,.5): sx,sy=int(round(.36*t)),int(round(.44*t));m=np.zeros_like(m0);m[sy:,sx:]=m0[:H_-sy,:W_-sx];h|=m&(np.abs(z-(zd-t))<.9)
    dsh|=ndi.binary_closing(h,iterations=2)
dsh&=inside&~sh;dshp=polys(dsh,sig=.7,tol=.2,amin=4)
sh&=inside;shp=polys(sh,sig=.9,tol=.3,amin=9)
rim=layers[0];R=random.Random(5);cr=[]
gyf,gxf=np.gradient(ndi.gaussian_filter(np.where(inside,din,-ndi.distance_transform_edt(~inside)).astype(np.float32),1.5))
def crack(x,y,L,sgn=1):
    o=[(x,y)];
    for i in range(int(L/.8)):
        a,b=int(y-Y0),int(x-X0)
        if not(0<=a<H_ and 0<=b<W_): break
        u,v=gxf[a,b],gyf[a,b];n_=math.hypot(u,v) or 1;x+=sgn*u/n_*.8+R.uniform(-.12,.12);y+=sgn*v/n_*.8+R.uniform(-.12,.12);o.append((x,y))
    return o
for r_ in [g for p in rim.geoms for g in [p.exterior,*p.interiors]]:
    s=0
    while s<r_.length:
        p=r_.interpolate(s);L=R.choice([2.6,3.4,4.2,7,9.5]);c=crack(p.x,p.y,L)
        if len(c)>2 and depth[min(H_-1,max(0,int(p.y-Y0))),min(W_-1,max(0,int(p.x-X0)))]>16: cr.append((c,R.random()))
        s+=R.uniform(1.6,6.5)
# cracks down the walls of the new ridges
_gy,_gx=np.gradient(ndi.gaussian_filter(z,1.5));_sy,_sx=gyf,gxf;gyf,gxf=-_gy,-_gx
for p in polys(inside&(DZ>12)&(f>.8),sig=1.2,tol=.3,amin=60).geoms:
    s=0
    while s<p.exterior.length:
        q=p.exterior.interpolate(s);a,b=int(q.y-Y0),int(q.x-X0)
        if 0<=a<H_ and 0<=b<W_ and math.hypot(gxf[a,b],gyf[a,b])>.9:
            c=crack(q.x,q.y,R.choice([2.6,3.4,5,8]))
            if len(c)>2: cr.append((c,R.random()))
        s+=R.uniform(1.8,6)
gyf,gxf=_sy,_sx
# grass on the rim and on the ledges, in patches; the valley floor has a green strip along the wash
dout=ndi.distance_transform_edt(~inside);gn=noise(34,11);gf=noise(9,12)
_crk=np.ones((H_,W_),bool);_c=redrock.creek()
for u,v in _c[:,:2]:
    if 0<=int(v-Y0)<H_ and 0<=int(u-X0)<W_: _crk[int(v-Y0),int(u-X0)]=False
dc=ndi.distance_transform_edt(_crk)
# bare sandstone round the rim and in the side gullies, running out into the sand
_hd=np.clip((depth-6)/30,0,1)
grass=polys((~inside)&((dout<_hd*(5+36*np.clip(gn+.42+.35*gf,0,1)))|((DZ<-3.5)&(gn+.5*gf>-.3))),sig=1.6,tol=.4,amin=25)
rock2=polys((~inside)&(dout<_hd*(2.5+13*np.clip(gn+.5+.5*gf,0,1))),sig=1.2,tol=.35,amin=12)
ledge=polys(inside&(f>.525)&(f<.60)&(led>.55)&(gn>-.1),sig=.8,tol=.3,amin=6)
# flat tops: the columns and the backs of the ridges are the same bare, light sandstone
_sl=ndi.gaussian_gradient_magnitude(z,2.0);_flat=inside&(f>.40)&(_sl<.62)&(depth>14)&(din>3);_flat=ndi.binary_opening(_flat,iterations=3);_tp=ndi.binary_closing(_flat|np.any([t[2] for t in tops],axis=0),iterations=3)&inside
topg=polys(_tp,sig=1.4,tol=.3,amin=40);_big=ndi.binary_erosion(_tp,iterations=7);topo=polys(_big&(noise(30,31)+.4*gf>-.12),sig=2.2,tol=.5,amin=60)
_py,_px=np.nonzero(_tp&ndi.binary_erosion(_tp,iterations=2));_R=random.Random(9)
for _ in range(len(_py)//2500):
    _i=_R.randrange(len(_py));x,y=_px[_i]+X0+_R.random(),_py[_i]+Y0+_R.random();_t=_R.choice((.5,.5,2.0))+_R.uniform(-.3,.3);c=[(x,y)]
    for _k in range(_R.randint(3,9)): _t+=_R.uniform(-.28,.28);x+=1.1*math.cos(_t);y+=1.1*math.sin(_t);c.append((x,y))
    if all(0<=int(v-Y0)<H_ and 0<=int(u-X0)<W_ and _tp[int(v-Y0),int(u-X0)] for u,v in c): cr.append((c,_R.random()*.6))
wash=[];
fl=ndi.binary_opening(inside&(f<.03),iterations=1)
W1=curve([(15332,6704),(15250,6766),(15165,6783),(15090,6742),(15010,6696),(14945,6655),(14905,6612),(14850,6535),(14770,6530),(14735,6535),(14680,6550),(14650,6562),(14565,6556),(14530,6535),(14470,6555),(14400,6574),(14310,6596),(14200,6632),(14090,6664),(14020,6672),(13985,6677)]);wl_=LineString(W1);w_=lambda a:unary_union([wl_.interpolate(s).buffer(a*(1+.32*math.sin(s/37)+.2*math.sin(s/13+1))*(1+.9*(lambda t:t*t*(3-2*t))(min(1,max(0,(s-wl_.length+75)/60))))) for s in np.arange(0,wl_.length,3.)]).buffer(2).buffer(-2)
bed=w_(7.5);ledge=ledge.difference(bed.buffer(3.5)) if hasattr(ledge,'difference') else ledge;ledge=__import__('shapely').MultiPolygon([u for u in getattr(ledge,'geoms',[ledge]) if u.geom_type=='Polygon' and u.area>6 and u.distance(Point(14095,6662))>25]);stream=LineString(redrock.creek()[::4,:2]).simplify(.15)
_wd=np.clip((HW-26)/60,.25,1);meadow=polys(inside&(f<.055)&(dc<_wd*(26+62*np.clip(gn+.45+.25*gf,0,1))),sig=2.5,tol=.6,amin=60);mead2=polys(inside&(f<.05)&(dc<_wd*(9+34*np.clip(gn+.35+.5*gf,0,1))),sig=1.8,tol=.5,amin=40)
pickle.dump(dict(box=(X0,Y0,X1,Y1),gx=gx,gy=gy,z=ZG,m=MG,layers=layers,lv=LV,shadow=shp,dshadow=dshp,cracks=cr,grass=grass,ledge=ledge,topg=topg,topo=topo,rock2=rock2,mead2=mead2,bed=bed,stream=stream,meadow=meadow,cl=cl,buttes=B),open('/tmp/h/cany.pkl','wb'))
np.savez_compressed('/tmp/rr/z_new.npz',z=z.astype(np.float32),inside=inside,f=f.astype(np.float32),fz=FZ)
print('layers',[(len(g.geoms),round(g.area)) for g in layers],'cracks',len(cr),'depth at bridge',round(float(bz[6810-Y0,15160-X0]-FZ[6783-Y0,15160-X0])),round(float(depth[inside].max())))
i=lambda x,y:round(float(z[y-Y0,x-X0]))
print('rim/floor',[(x,i(x,6400),min(int(z[yy_,x-X0]) for yy_ in range(H_))) for x in range(14000,15500,100)])

print('south rim',[(x,int(Y0+np.nonzero(inside[:,x-X0])[0].max())) for x in range(14960,15340,20)]);print('north rim',[(x,int(Y0+np.nonzero(inside[:,x-X0])[0].min())) for x in range(14960,15340,20)])
