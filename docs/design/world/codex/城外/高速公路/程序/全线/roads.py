"""旧路的高度。从高速底下过、净高不够的，把旧路那一小段放低（坡不超过它原来的最陡，最少 9%）。别的程序都从这里读"""
import json,numpy as np
W='工作目录/资料/';RD=json.load(open(W+'wd/道路高度.json'))['道路'];NEED={'hw':4.7,'main':4.7,'rural':4.6,'ramp':4.6,'street':4.6,'lane':4.2,'track':3.6};CHG=[];SKIP=[]
def lower(hits,cz,depth):
    """hits: [(路, 路上米数组, 沿线数组)]"""
    for i,t,s in hits:
        r=RD[i];nd=NEED.get(r['种类'],2.8);a=np.array(r['线形'],float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];g=np.unique(np.r_[np.arange(0,L[-1],4.),L]);P=np.stack([np.interp(g,L,a[:,k]) for k in range(3)],1)
        cap=np.full(len(g),1e9);G=max(.09,min(.12,(r.get('最陡百分比') or 9)/100))
        for tt,lim in zip(t,cz(s)-depth(s)-nd):cap=np.minimum(cap,lim+np.maximum(np.abs(g-tt)-3,0)*G)
        z=np.minimum(P[:,2],cap);m=float((P[:,2]-z).max())
        if m<.05:continue
        k=np.flatnonzero(P[:,2]-z>.02);q=np.convolve(np.pad(z,2,mode='edge'),[.1,.2,.4,.2,.1],'valid');z=np.where(np.abs(q-z)<.3,np.minimum(q,np.maximum(z,q)),z);z[0],z[-1]=P[0,2],P[-1,2]
        if m>3.6:SKIP.append(dict(道路=i,名字=r.get('名字') or r['种类'],要低=round(m,1),说明='路在这里爬山或绕高速，放低会太陡，要改线'));continue
        ends=[n for n,e in(('起点',0),('终点',-1)) if cap[e]<P[e,2]-.05]
        if ends:SKIP.append(dict(道路=i,名字=r.get('名字') or r['种类'],要低=round(m,1),说明='就在路口，放低会动到路口'));continue
        r['线形']=np.c_[P[:,:2],z].tolist();CHG.append(dict(道路=i,名字=r.get('名字') or r['种类'],从=round(float(g[k[0]])),到=round(float(g[k[-1]])),最多放低=round(m,1),坡度上限=round(G*100),碰到端头=ends,新高度=np.c_[P[:,:2],z][max(0,k[0]-1):k[-1]+2].round(2).tolist()))
