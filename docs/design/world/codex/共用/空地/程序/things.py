"""没有写用途的空地上再放一点东西。每一样都有来由，大约一半的空地什么都不放。
python3 things.py <地图文件夹> <输出.csv> [地区类型]"""
import sys,os,csv,math,json,re
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import importlib.util as iu
sp=iu.spec_from_file_location('cover',__file__.replace('things.py','cover.py'));cv=iu.module_from_spec(sp);sp.loader.exec_module(cv)
R={'bush':.9,'rocks':1.7,'stump3':1.1,'logs':3.2,'barrow':.9,'seat_d':1.1,'washtub':.8,'compost':1.3,'hay':1.,'cloth':1.7,'woodpile':1.2,'pot':.5}
WHY={'bush':'鸟带来的种子，长在割不到的围栏和墙边','rocks':'整地时挖出来的石头，堆在角落','stump3':'以前的树锯掉了，留着当凳子','logs':'锯下来的木头，等着劈','barrow':'推土推到一半停在这里',
 'seat_d':'住家自己搬出来的椅子，看得到路','washtub':'在屋后洗东西','compost':'离屋子远一点的落叶堆肥','hay':'割下来的草捆','cloth':'屋后有太阳的地方晒布','woodpile':'屋后的柴','pot':'种坏了、搬出来的花盆'}
def main(d,out,typ):
    r=cv.build(d);cls,edge,kerb,house=r['cls'],r['edge'],r['kerb'],r['house'];x0,y0=r['x0'],r['y0'];S=cv.S
    h=nd.distance_transform_edt(~house)/S
    pts=[f['geometry']['coordinates'][:2] for f in r['ob']]
    if os.path.exists(d+'/野树.csv'):
        pts+=[(float(a['x']),float(a['y'])) for a in csv.DictReader(open(d+'/野树.csv',encoding='utf-8-sig'))]
    doors=[]
    for f in cv.load(d,'房子'):
        for k in('door','doors','门'):
            v=f['properties'].get(k)
            if isinstance(v,(list,tuple)) and len(v)>=2 and isinstance(v[0],(int,float)):doors.append(v[:2])
    old=cKDTree(np.array(pts)) if pts else None;dt=cKDTree(np.array(doors)) if doors else None
    rail=[]
    for f in cv.load(d,'线状物')+cv.load(d,'铁路'):
        if any(k in f['properties'].get('kind','rail') for k in('rail','track','tram','path','pipe','cable')):
            for l in cv.lines(f['geometry']):
                for a,b in zip(l,l[1:]):
                    n=int(math.dist(a[:2],b[:2]))+1;rail+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    rl=cKDTree(np.array(rail)) if rail else None
    free=((cls==7)|(cls==8)|((cls==6)&(r['reg']['kind']=='dry')))&(kerb>1.4)&(~r['sand'])&(r['slope']<.25);lab,n=nd.label(nd.binary_opening(free,iterations=3));size=nd.sum(free,lab,range(n+1))/S/S
    rng=np.random.default_rng(7);put=[];last={}
    # 大的空地切成 28 米的小块，一块一块决定
    H,W=cls.shape;step=28*S
    for i0 in range(0,H-step,step):
        for j0 in range(0,W-step,step):
            l=lab[i0:i0+step,j0:j0+step];I,J=np.nonzero(l)
            if len(I)<40*S*S:continue
            hh=h[i0:i0+step,j0:j0+step][I,J];ee=edge[i0:i0+step,j0:j0+step][I,J]
            if hh.min()>45 and rng.random()<.75:continue     # 离人家远，多半不放
            if rng.random()<.55:continue
            near=hh.min()<14
            pool=(['bush']*9+['woodpile','woodpile','washtub','cloth','stump3','seat_d','pot','barrow','compost'] if near else ['bush']*7+['rocks','stump3','logs'])
            if typ=='city':pool=['bush','bush','bush','pot','seat_d','barrow'] if near else ['bush','bush','rocks']
            if typ=='farm':pool+=['hay','logs','woodpile']
            if r['reg']['kind']!='grass':pool=[p for p in pool if p not in('bush','compost','hay','washtub')]+['rocks']*(6 if r['reg']['kind']=='dry' else 2)
            for _ in range(1+(rng.random()<.4)+(rng.random()<.15)):
                k=pool[rng.integers(len(pool))]
                lo,hi={'bush':(.9,2.2),'rocks':(1.8,4),'woodpile':(1.3,3),'washtub':(1.2,5),'pot':(.6,1.6),'compost':(1.4,4)}.get(k,(1.3,9))
                ok=np.nonzero((ee>max(lo,R[k]))&(ee<hi))[0] if k!='rocks' else np.nonzero(ee>lo)[0]
                for q in rng.permutation(ok)[:14]:
                    y=y0+(i0+I[q]+.5)/S;x=x0+(j0+J[q]+.5)/S
                    if kerb[i0+I[q],j0+J[q]]<R[k]+1:continue
                    if old is not None and old.query((x,y))[0]<R[k]+1.6:continue
                    if dt is not None and dt.query((x,y))[0]<R[k]+2.5:continue
                    if rl is not None and rl.query((x,y))[0]<R[k]+4:continue
                    if any(math.dist((x,y),p[:2])<(R[k]+R[p[2]]+.8) for p in put[-400:]):continue
                    if k!='bush' and any(math.dist((x,y),p)<90 for p in last.get(k,[])):continue
                    g=1 if k!='bush' else int(rng.integers(1,4))
                    for t in range(g):
                        a=rng.random()*6.283;u=0 if t==0 else rng.uniform(1.1,1.9)
                        X,Y=x+u*math.cos(a),y+u*math.sin(a);ii,jj=int((Y-y0)*S),int((X-x0)*S)
                        if t and not(0<=ii<H and 0<=jj<W and free[ii,jj] and edge[ii,jj]>.7 and (old is None or old.query((X,Y))[0]>1.5)):continue
                        put.append((X,Y,k,rng.uniform(.6,1.15) if k=='bush' else 1.,rng.integers(0,360)))
                    last.setdefault(k,[]).append((x,y));break
    with open(out,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['x','y','kind','大小倍数','朝向度','为什么在这里'])
        for X,Y,k,s,a in put:
            if k in('barrow','pot','stump3'):continue        # 只为了看起来自然的，不放
            w.writerow([round(X,1),round(Y,1),k,round(s,2),int(a),WHY[k]])
    from collections import Counter
    print(out,len(put),dict(Counter(p[2] for p in put)),'门',len(doors),'轨',len(rail))
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'town')
