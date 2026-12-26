# the last word on the shore: every cell of sea lies under the sea and gets deeper outwards, every dry cell of land lies above it.
# The old smoothing blurred land and sea together, so cliffs leaned out over the water (found by the user's Coast-740.csv).
import numpy as np,shapely
from scipy import ndimage as ndi
def coastfix(G,SD,LAND,WL,qm,C=6.,rim=8,small=1e4):
    """G heights before smoothing of the sea floor, SD<0 the land of the terrain, LAND the drawn coast, WL river and lake levels"""
    U=shapely.unary_union(LAND) if isinstance(LAND,(list,tuple)) else LAND;shapely.prepare(U);N,M=G.shape
    land=SD<0;near=np.abs(ndi.distance_transform_edt(land)-ndi.distance_transform_edt(~land))<rim          # only the shore can differ
    j,i=np.where(near);land=land.copy();land[j,i]=shapely.contains_xy(U,i*C+C/2,j*C+C/2)
    lab,n=ndi.label(~land);az=ndi.sum(~land,lab,range(1,n+1))*C*C;pool=np.isin(lab,[k+1 for k in range(n) if az[k]<small]);sea=~land&~pool
    ds=ndi.distance_transform_edt(sea)*C;old=(SD>=0)&sea&(G<0)                                          # cells that already have a sea floor
    _,ix=ndi.distance_transform_edt(~old,return_indices=True);B=np.where(sea&~old,G[tuple(ix)],G)
    cap=-(1.2+ds*.17);B=np.where(sea&~qm&(ds<420),np.maximum(B,cap),B);w=sea.astype(np.float32)
    S=ndi.gaussian_filter(np.where(sea,B,0).astype(np.float32),1.5)/np.maximum(ndi.gaussian_filter(w,1.5),1e-3)  # the sea alone is smoothed
    R=np.where(sea,np.minimum(S,-(.35+np.minimum(ds,120)*.03)),G)
    wet=np.isfinite(WL)&(WL>-900)&land&(SD<0);dry=land&~wet&~(SD<0)|(land&~wet&(R<.3));good=land&~wet&~dry
    _,ix=ndi.distance_transform_edt(~good,return_indices=True);_v=R[tuple(ix)];R=np.where(dry,np.where(_v>10,_v,np.clip(_v,.3,2.5)),R);R=np.where(pool,np.maximum(.5,np.minimum(R,2.)),R)
    print('shore: sea cells above the sea',int((sea&(R>=0)).sum()),'dry land below it',int((land&~wet&(R<0)).sum()),'dry land lifted',int(dry.sum()),'coast cells whose side changed',int(((SD<0)!=land).sum()))
    return R.astype(np.float32),sea,wet
def shoreramp(H,SD,blds,areas,roads,rails,rast,C=6.):
    """low coasts run down to the water like a real beach; cliffs stay cliffs; quays, streets and houses keep about 2 m above the sea"""
    sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));land=SD<0
    lab,n=ndi.label(~land);az=ndi.sum(~land,lab,range(1,n+1))*C*C;big=np.isin(lab,[k+1 for k in range(n) if az[k]>=1e4]);d=ndi.distance_transform_edt(~big)*C
    ring=(land&(d>=18)&(d<42)).astype(np.float32);num=ndi.gaussian_filter(H*ring,7);den=ndi.gaussian_filter(ring,7);hs=np.where(den>1e-3,num/np.maximum(den,1e-3),0)
    _,ix=ndi.distance_transform_edt(den<=1e-3,return_indices=True);hs=hs[tuple(ix)];t=1-sm(hs,14,24)
    built=rast([b['g'] for b in blds if b['k'] not in('stilt','funaya','tent','lighthouse')]+[a['g'] for a in areas if a['k'] in('quay','pier')]+[r['l'].buffer(r['w']/2+2) for r in roads if not r.get('gone') and r['c'] not in('path','trail','track')])>0
    foot=1.8*(1-sm(ndi.distance_transform_edt(~built)*C,6,24))
    rr=rast([r['l'].buffer(3) for r in rails])>0;t=t*sm(ndi.distance_transform_edt(~rr)*C,25,85)
    cap=np.maximum(.3+.06*np.minimum(d,30)+.12*np.maximum(0,d-30),.3+foot);t=t*(1-sm(d,110,300))
    R=np.where(land,H-(H-np.minimum(H,cap))*t,H);k=land&(H-R>.05);print('shore eased: cells',int(k.sum()),'by at most',round(float((H-R)[land].max()),1),'m, low coast share',round(float(t[land&(d<7)].mean()),2));return R.astype(np.float32)
