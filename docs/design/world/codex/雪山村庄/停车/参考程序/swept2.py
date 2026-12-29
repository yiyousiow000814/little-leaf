# can both cars reverse out and drive in? footprint swept along a rear-axle path; n along the street, v into the slope
import numpy as np,shapely as sh,json
g=json.load(open('/tmp/car/site.json'))['雪山村庄']['露台车库'];LEN,W,WB,RO=5.1,2.28,3.0,1.05
n0,n1=g['宽从到'];v0,v1=g['深从到'];a,b=g['门从到']
W_=3.1;B=[(k-1.5)*W_ for k in range(4)];walls=sh.union_all([sh.box(k*W_-6.2-.12,.35,k*W_-6.2+.12,.6) for k in (0,2,4)]+[sh.box(-6.2,5.6,6.2,6)])
far=sh.box(-60,-15,60,-13.4)                     # 9 m street begins at v=-3; far kerb at v=-12
def body(x,y,h):
    p=np.array([[-RO,-W/2],[LEN-RO,-W/2],[LEN-RO,W/2],[-RO,W/2]]);c,s=np.cos(h),np.sin(h);return sh.Polygon(np.column_stack([x+c*p[:,0]-s*p[:,1],y+s*p[:,0]+c*p[:,1]]))
for name,c in zip('一二三四',B):
    other=sh.union_all([body(k,3.+LEN/2-RO,-np.pi/2) for k in B if k!=c])
    for R in (6.0,):
        for turn in (-1,1):
            best=None
            for s0 in np.arange(2,9,.25):                    # straight back s0 metres, then turn at radius R until parallel to the street
                x,y,h=c,3.+LEN/2-RO,-np.pi/2           # nose towards the street, rear axle inside: driving out forwards = same track as backing in
                P=[];d=0
                while abs(h+np.pi/2)<np.pi/2-1e-3 and d<30:
                    k=0 if d<s0 else turn/R;x+=.1*np.cos(h);y+=.1*np.sin(h);h+=.1*k;d+=.1;P.append(body(x,y,h))
                U=sh.union_all(P);m=min(U.distance(walls),U.distance(other)*1.);f=U.distance(far)
                if U.intersects(walls) or U.intersects(other) or U.intersects(far):continue
                if best is None or min(m,f)>best[0]:best=(round(min(m,f),2),round(m,2),round(f,2),s0)
            print(name,'半径',R,'往上坡' if turn>0 else '往下坡','离墙和旁边的车 %s 离对面路边 %s 直行 %s'%(best[1:] if best else ('不行','','')))
