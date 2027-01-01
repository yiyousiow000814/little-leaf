# glb_st.py 最后执行：碰撞用的盒子、栏杆、斜面、盲道，写成 pack.json（车站自己的坐标，已经转成 +X 东 +Z 南）
def _rot(p):return [round(float(v),3) for v in ROT(np.array([p],float))[0]]
def comps(names,lo=.12,hi=1.7,cell=.10,floor=lambda x,z:0.,maxa=6.):          # 矮处有东西的格子，连在一起的算一件
    from scipy import ndimage as nd
    P=[]
    for k in names:
        v=M[k].arrays()[0];t=v.reshape(-1,3,3);n=np.maximum(1,np.ceil(np.abs(t-t[:,[1,2,0]]).max((1,2))/cell)).astype(int).clip(1,40)
        for q in np.unique(n):
            s=t[n==q]
            for i in range(q+1):
                for j in range(q+1-i):P.append(s[:,0]*(i/q)+s[:,1]*(j/q)+s[:,2]*(1-(i+j)/q))
    P=np.concatenate(P);fy=np.array([floor(x,z) for x,z in np.round(P[:,[0,2]],1)]) if floor.__code__.co_consts!=(None,0.) else 0.;h=P[:,1]-fy;P=P[(h>lo)&(h<hi)]
    o=np.floor(P[:,[0,2]]/cell).astype(int);mn=o.min(0);g=np.zeros(o.max(0)-mn+1,bool);g[tuple((o-mn).T)]=True;L,n=nd.label(g,np.ones((3,3)));l=L[tuple((o-mn).T)];B=[]
    for i,sl in enumerate(nd.find_objects(L),1):
        q=P[l==i];a,b=q.min(0),q.max(0)
        if (b[0]-a[0])*(b[2]-a[2])>maxa or b[1]-a[1]<.1:continue
        B.append([a,b])
    return B
def boxes(B):
    R=[]
    for a,b in B:
        p,q=np.array(_rot(a)),np.array(_rot(b));R.append([[round(float(v),3) for v in np.minimum(p,q)],[round(float(v),3) for v in np.maximum(p,q)]])
    return R
def dotrects():
    v=M['dots'].arrays()[0].reshape(-1,3);return v
