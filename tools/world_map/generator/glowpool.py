# glowpool.py : 萤光池 lies in seven level waters, held by roots (design of 精灵森林, user 2026-12-28 15:03). The bed lies below each water, the bank runs into the old slope within 18 m, houses keep their height
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
import scipy.ndimage as ndi
def pool(G,WL,areas,blds,C=6.):
    a=next((a for a in areas if a.get('lv')),None)
    if a is None: return G,WL,'no levels'
    G=G.copy();g=a['g'];R=18;x0,y0,x1,y1=g.buffer(R+12).bounds;j0,j1,i0,i1=int(y0/C),int(y1/C)+1,int(x0/C),int(x1/C)+1
    hs=prep(unary_union([b['g'].buffer(.8) for b in blds if b['g'].distance(g)<R+12] or [Point(0,0)]));ring=prep(g.buffer(R));inn=prep(g)
    old=G[j0:j1,i0:i1].astype(float).copy();sub=old.copy();fix=np.ones(sub.shape,bool);lv=np.full(sub.shape,np.nan)
    for j in range(j0,j1):
        for i in range(i0,i1):
            p=Point((i+.5)*C,(j+.5)*C)
            if inn.contains(p): lv[j-j0,i-i0]=min(a['lv'],key=lambda q:q[1].distance(p))[0]
            elif ring.contains(p) and not hs.contains(p): fix[j-j0,i-i0]=0
    m=np.isfinite(lv);d=ndi.distance_transform_edt(m)*C;sub=np.where(m,np.nan_to_num(lv)-np.minimum(3.,.5+d*.13),sub);near=ndi.distance_transform_edt(~m,return_indices=True)[1];bank=ndi.binary_dilation(m,np.ones((3,3)))&~m
    up=lv[near[0],near[1]]+.35;sub=np.where(bank&~fix,np.maximum(sub,up),sub);hold=fix|bank
    for _ in range(3000):
        q=np.pad(sub,1,mode='edge');v=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4;sub=np.where(hold,sub,v)
    G[j0:j1,i0:i1]=sub;W_=WL[j0:j1,i0:i1];W_[m]=lv[m];low=bank&(sub<lv[near[0],near[1]])
    return G,WL,dict(cells=int(m.sum()),levels=sorted(set(lv[m].tolist())),moved_most=round(float(np.abs(sub-old).max()),2),cells_moved=int((np.abs(sub-old)>.02).sum()),bank_most=round(float(np.abs(sub-old)[~m].max()),2),bank_low=int(low.sum()))
