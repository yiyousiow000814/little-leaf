# veg.png -> veg_new.png : scattered wild trees gathered at brooks, field edges, lanes and in small woods; forests and special groves stay
import numpy as np,pickle,json,collections
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
from shapely.geometry import LineString
Image.MAX_IMAGE_PIXELS=None
a=np.array(Image.open('veg.png').convert('RGB'));v,g=a[...,0].copy(),a[...,1].copy();SH=v.shape;t=v>>2;d=v&3
P4=np.array([.85,.1,.26,.5],np.float32);P=np.where(v>0,P4[d],0).astype(np.float32)
R=pickle.load(open('g.pkl','rb'));rg=np.random.default_rng(77)
from rasterio.features import rasterize;from rasterio.transform import Affine
def ras(items,w=0):
    q=[(x,1) for x in items if not x.is_empty];return rasterize(q,out_shape=SH,transform=Affine(6,0,0,0,6,0),all_touched=True,dtype=np.uint8)>0
FK={'farm','wheat','paddy','paddyw','paddyg','terr1','terr2','terr3','veg','rice','barley'}
farm=ras([q for q,p in R['地块'] if p['kind'] in FK]);brook=ras([q for q,p in R['线状物'] if p['kind'] in('brook','swale')]);riv=ras([q for q,p in R['水面']]);lane=ras([q for q,p in R['道路'] if p['kind'] in('track','lane','rural')])
house=ras([q for q,p in R['房子']])
road=ras([q.buffer(p['width']/2+4) for q,p in R['道路'] if p['kind']!='ghost'])|ras([q.buffer(10) for q,p in R['铁路']])
pj=json.load(open('/tmp/h/gamedata/地下管线.json'))['管线'];pipe=ras([LineString(p['线']).buffer(3) for p in pj if len(p['线'])>1]);hv=ras([q.buffer(9) for q,p in R['线状物'] if p['kind'] in('hv','lift','hv2','mv')])
SPEC=np.isin(t,(3,4,8,10,11,12))&(v>0)
keepbox=np.zeros(SH,bool)
for x0,y0,x1,y1 in((5300,15300,6500,16500),):keepbox[int(y0/6):int(y1/6),int(x0/6):int(x1/6)]=1      # 贝壳岛 is built already
nz=lambda s,k:(lambda n:n/n.std())(ndi.gaussian_filter(np.random.default_rng(k).normal(size=SH).astype(np.float32),s))
free0=(g>0)
S=ndi.gaussian_filter(P,6)/np.maximum(ndi.gaussian_filter(free0.astype(np.float32),6),.15)
forest=(S>.21+.035*nz(9,1))&(v>0);keep=forest|SPEC|keepbox
mv=(v>0)&~keep;free=free0&~road&~pipe&~hv&~brook&~riv&~house&~farm&~keepbox&(v*keep==0)&ndi.binary_dilation(v>0,iterations=9)
gs=ndi.gaussian_filter
RP=np.where(mv,P,0);D=gs(RP,45)/np.maximum(gs(free.astype(np.float32),45),.02);D=np.clip(D,0,.6)*(gs(RP,14)>.004)
print('trees',int(P.sum()),'moved',int(RP.sum()),'forest kept',int(P[forest].sum()),'special',int(P[SPEC].sum()))
def ring(m,lo,hi):
    e=ndi.distance_transform_edt(~m);return (e>lo)&(e<=hi)
r1=ring(brook,1,2.3)|ring(riv,2,3.4);r2=ring(farm,.9,2.1);r3=ring(road&ndi.binary_dilation(lane,iterations=3),.9,1.95)
def gate(n,p):       # runs with gaps; p = share of the line that carries trees
    from scipy.special import ndtr
    return ndtr(n)<p
q=np.clip(D/.05,0,1)
H=free&((r1&gate((nz(6,2)+1.0*nz(2,12))/1.414,.62*q))|(r2&gate((nz(7,3)+.6*nz(2,13))/1.166,.42*q))|(r3&gate(nz(8,4),.16*q)))
hedge=H&(rg.random(SH)<.93)
HP=np.where(hedge,.85,0);rest=np.clip(D*.95-gs(HP,45)/np.maximum(gs(free.astype(np.float32),45),.02),.12*D,None)
Z=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(np.float32)/50-200;gy,gx=np.gradient(gs(Z,2),6);sl=np.hypot(gx,gy)
vil=gs(house.astype(np.float32),8)
sc=nz(6,5)+.6*nz(15,6)+.36*nz(1.8,7)+.7*np.clip(sl/.15,0,1.3)+.8*gs(free.astype(np.float32),3)-1.2*np.clip(vil/.03,0,1)
c=free&~hedge;cf=c.astype(np.float32);w_=np.maximum(gs(cf,50),.01);m_=gs(sc*cf,50)/w_;sc=(sc-m_)/np.sqrt(np.maximum(gs((sc-m_)**2*cf,50)/w_,.05));sc=np.where(c,sc,-99);U=np.zeros(SH,np.float32);ix=np.argsort(sc[c],kind='stable');rk=np.empty(len(ix),np.float32);rk[ix]=np.linspace(0,1,len(ix));U[c]=rk
f=rest/.72;w0=np.maximum(gs(free.astype(np.float32),40),.02);tgt=gs(np.where(free,rest,0),40)/w0
for it in range(5):
    wood=c&(U>1-np.clip(f,0,.6));l,k=ndi.label(wood);sz=np.bincount(l.ravel());wood&=sz[l]>=6
    if it<4:got=gs(np.where(ndi.binary_erosion(wood),.85,np.where(wood,.5,0)).astype(np.float32),40)/w0;f=f*np.clip((tgt+.0015)/(got+.0015),.4,3)
inner=ndi.binary_erosion(wood)
lone=free&~hedge&~wood&(rg.random(SH)<np.clip(rest*.35,0,.0045))
# kinds come from what grew there: nearest moved tree cell
idx=ndi.distance_transform_edt(~mv,return_distances=False,return_indices=True);kt=t[tuple(idx)]
nv=np.where(keep,v,0).astype(np.uint8);put=lambda m,x:np.where(m,kt*4+x,nv).astype(np.uint8)
nv=put(wood,3);nv=put(inner,0);nv=put(hedge|lone,0)
ng=g.copy();ng[wood&np.isin(g,(1,7))]=2
NP=np.where(nv>0,P4[nv&3],0);print('after',int(NP.sum()),'hedge',int(HP.sum()),'wood',int(NP[wood].sum()),'lone',int(NP[lone].sum()))
print('on ground 0:',int(((nv>0)&(g==0)).sum()),'new on road/rail/house/farm/pipe/brook/river:',[int((((hedge|wood|lone)&m).sum())) for m in(road,house,farm,pipe,brook,riv)])
Image.fromarray(np.dstack([nv,ng,a[...,2]])).save('veg_new.png');np.savez_compressed('masks.npz',mv=mv,forest=forest)
import sys
if len(sys.argv)>1:
    w=np.s_[int(8300/6):int(8700/6),int(20900/6):int(21300/6)]
    for n in('free0','road','pipe','hv','brook','riv','house','farm','free','mv','D','rest','tgt','f','U','c'):
        x=globals()[n][w];print(n,float(x.mean()),float(x.max()))
    from collections import Counter;print(Counter(g[w].ravel().tolist()),Counter(t[w][v[w]>0].ravel().tolist()))
