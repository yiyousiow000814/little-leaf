import json,numpy as np,shapely,math
from shapely.geometry import shape,LineString,Point,Polygon
from shapely.ops import unary_union,substring
P='/home/user/little-leaf/docs/design/world/codex/麦丘村/地图/'
S={}
for f in json.load(open(P+'路面.geojson'))['features']:S.setdefault(f['properties']['material'],[]).append(shape(f['geometry']).buffer(0))
S={k:unary_union(v) for k,v in S.items()};WK=S['人行道石板'];RD=unary_union([S['巷子'],S['柏油（公路）']])
H=[r for r in json.load(open(P+'道路高度.json'))['道路']]
SW=[r for r in H if r['人行道宽']>0]
pts=[];
for i,r in enumerate(H):
    if r['种类'] in('path','track'):continue
    L=np.array(r['线形'],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))];s=np.arange(0,d[-1],.5);pts.append(np.c_[np.interp(s,d,L[:,0]),np.interp(s,d,L[:,1]),np.interp(s,d,L[:,2]),np.full(len(s),i)])
pts=np.concatenate(pts);B=WK.union(RD).bounds;pts=pts[(pts[:,0]>B[0]-30)&(pts[:,0]<B[2]+30)&(pts[:,1]>B[1]-30)&(pts[:,1]<B[3]+30)]
from scipy.spatial import cKDTree
KT=cKDTree(pts[:,:2])
def zr(xy): # 路面高：附近中线点按距离加权，路口不会跳
    xy=np.atleast_2d(xy);d,i=KT.query(xy,k=24);m=d.min(1)[:,None];w=np.exp(-((d-m)/1.2)**2);return (w*pts[i,2]).sum(1)/w.sum(1)
