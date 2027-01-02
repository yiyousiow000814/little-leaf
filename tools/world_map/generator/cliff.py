# where the coast is a cliff: pieces of the shore line with ground of 16 m and more close behind them
import numpy as np
from scipy import ndimage as ndi
from shapely.geometry import LineString
from shapely.ops import substring
def cliffs(LAND,HF,C=6.):
    land=HF>=0;lab,n=ndi.label(~land);az=np.bincount(lab.ravel(),minlength=n+1);big=np.isin(lab,[k for k in range(1,n+1) if az[k]>280]);d=ndi.distance_transform_edt(~big)*C
    ring=(land&(d>=6)&(d<30)).astype(np.float32);nu=ndi.gaussian_filter(np.where(land,HF,0).astype(np.float32)*ring,3);de=ndi.gaussian_filter(ring,3);hs=np.where(de>.002,nu/np.maximum(de,.002),0);o=[]
    for g in getattr(LAND,'geoms',[LAND]):
        if g.area<6000: continue
        for r in [g.exterior,*[i for i in g.interiors if i.length>400]]:
            l=LineString(r.coords);m=max(8,int(l.length/8));t=np.linspace(0,l.length,m+1);P=np.array([l.interpolate(v).coords[0] for v in t]);h=ndi.map_coordinates(hs,[P[:,1]/C-.5,P[:,0]/C-.5],order=1,mode='nearest');k=ndi.gaussian_filter1d(h,2,mode='wrap')>15
            i=0
            while i<=m:
                if not k[i]: i+=1;continue
                j=i
                while j<m and k[j+1]: j+=1
                if t[j]-t[i]>45: o.append([round(float(v),1) for q in substring(l,t[i],t[j]).simplify(.4).coords for v in q[:2]])
                i=j+1
    return o
