"""坡脚压到什么：房子、旧路、铁路、水。只印压到的"""
from core import *
import collections
RD=json.load(open(W+'wd/道路高度.json'))['道路'];RL=json.load(open('工作目录/地图/rail.json'))['铁路分段']
ln=[sh.LineString(np.array(r['线形'])[:,:2]) for r in RD];wd=[float(r['宽'])/2 for r in RD];TR=sh.STRtree(ln)
B=[];BN=[]
for l in open(W+'wd/房子.geojson'):
    pass
d=json.load(open(W+'wd/房子.geojson'))['features'];B=[sh.make_valid(sh.Polygon(f['geometry']['coordinates'][0])) if f['geometry']['type']=='Polygon' else sh.geometry.shape(f['geometry']) for f in d];TB=sh.STRtree(B)
wt=json.load(open(W+'wd/水面.geojson'))['features'];WA=[sh.make_valid(sh.geometry.shape(f['geometry'])) for f in wt];TW=sh.STRtree(WA)
rl=[sh.LineString(np.array(r.get('线形') or r.get('中线') or r.get('线'))[:,:2]) for r in RL] if RL and any(k in RL[0] for k in('线形','中线','线')) else [];TL=sh.STRtree(rl) if rl else None
OUT=collections.defaultdict(list);POLY=[]
for a,b in GND:
    s=np.unique(np.r_[np.arange(a,b,5.),b])
    for e in(-1,1):
        u=maximum_filter1d(uend(s,e),3)+du(s,e);A=xy(s,e*(13.2+du(s,e)));O=xy(s,e*u);P=sh.make_valid(sh.Polygon(np.r_[A,O[::-1]]));POLY.append((a,b,e,P))
        for i in TB.query(P,'intersects'):OUT['房子'].append((i,a,e,round(P.intersection(B[i]).area)))
        for i in TR.query(P,'intersects'):
            q=ln[i].intersection(P)
            if q.length>1:m=q.centroid;s_,u_=su(m.x,m.y);OUT['旧路'].append((i,round(float(s_[0])),e,round(float(u_[0]),1),round(q.length),RD[i]['种类'],wd[i]*2))
        for i in TW.query(P,'intersects'):
            ar=P.intersection(WA[i]).area
            if ar>3:OUT['水'].append((a,e,round(ar),str(wt[i]['properties'])[:60]))
        if TL:
            for i in TL.query(P,'intersects'):OUT['铁路'].append((i,a,e,round(rl[i].intersection(P).length)))
if __name__=='__main__':
    for k,v in OUT.items():print(k,len(v),v[:60])
    print('铁路键',list(RL[0])[:8] if not rl else len(rl))
