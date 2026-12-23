# clean pits, give rivers a proper falling bed, extract coast; writes land.npz
import numpy as np,pickle
from scipy import ndimage as nd
from skimage import measure
from shapely.geometry import *
from shapely.ops import unary_union
from PIL import Image,ImageDraw
T=dict(np.load('terrain.npz'));H=T['H'];sd=T['sd'];lk=T['lk'];R=pickle.load(open('rivers.pkl','rb'))
S=6.
med=nd.median_filter(H[::2,::2],11);med=nd.zoom(med,2,order=1)[:H.shape[0],:H.shape[1]]
H=np.maximum(H,med-28);H=np.minimum(H,med+70)
rp=[]
for p,w in R:
    p=np.array(p);w=np.array(w);z=nd.percentile_filter(H[::3,::3],25,15);z=z[np.clip((p[:,1]/18).astype(int),0,z.shape[0]-1),np.clip((p[:,0]/18).astype(int),0,z.shape[1]-1)]
    bed=np.maximum(np.minimum.accumulate(z)-3,.5);bed=nd.gaussian_filter1d(bed,3)
    im=np.full(H.shape,0,np.int32);m=Image.new('I',(H.shape[1],H.shape[0]),0);d=ImageDraw.Draw(m)
    for i in range(len(p)-1): d.line([tuple(p[i]/S),tuple(p[i+1]/S)],fill=i+1,width=1)
    a=np.asarray(m);dd,ix=nd.distance_transform_edt(a==0,return_indices=True);k=a[ix[0],ix[1]]-1
    b=bed[k]+0;ww=w[k]/2;dd=dd*S;wall=18+ww*.8
    t=np.clip((dd-ww-3)/(wall+np.abs(H-b)*1.1),0,1);t=t*t*(3-2*t)
    H=np.where(dd<700,b+(H-b)*t,H)
    # the river stops where it first reaches the open sea
    sea=[i for i in range(8,len(p)) if sd[min(H.shape[0]-1,int(p[i][1]/S)),min(H.shape[1]-1,int(p[i][0]/S))]>4]
    if sea: p=p[:sea[0]+3];w=w[:sea[0]+3]
    rp.append(unary_union([LineString(p[i:i+2]).buffer((w[i]+w[i+1])/4) for i in range(len(p)-1)]).simplify(.3))
lkz=[]
lab,n=nd.label(lk<0)
for i in range(1,n+1):
    q=lab==i
    if q.sum()<200: continue
    b=nd.binary_dilation(q,iterations=3)&~q;z=np.percentile(H[b],20);D=nd.distance_transform_edt(~q)*S;t=np.clip(D/70,0,1);t=t*t*(3-2*t);H=np.where(D<70,z+(H-z)*t,H)
H=np.where(sd<0,np.maximum(H,1.2),H);H=nd.gaussian_filter(H,.7).astype(np.float32)
def polys(f,lv,mn):
    out=[]
    for c in measure.find_contours(np.pad(f,1,constant_values=-1e3),lv):
        if len(c)<8: continue
        g=Polygon([((x-1)*S+3,(y-1)*S+3) for y,x in c]).buffer(0)
        if g.area>mn: out.append(g)
    out.sort(key=lambda g:-g.area);r=Polygon()
    for g in out: r=r.symmetric_difference(g)
    return r.simplify(1.2)
land=polys(-sd,0,1500);lakes=polys(-lk,0,3000)
np.savez('land.npz',**{**T,'H':H});pickle.dump(dict(land=land,lakes=lakes,rivers=rp,rl=R),open('water.pkl','wb'))
print(H.min(),H.max(),len(land.geoms),len(lakes.geoms),sum(len(g.exterior.coords) for g in land.geoms))
