# 把字贴平在牌面上：从牌子前面往里量左右两点，算出真正的位置和角度
import trimesh,numpy as np,math
def fit(S,files):
    M=trimesh.util.concatenate([trimesh.load(f,force='mesh',process=False) for f in files])
    T=M.triangles.view(np.ndarray);E1,E2=T[:,1]-T[:,0],T[:,2]-T[:,0]
    def hit(o,d):
        h=np.cross(d,E2);a=(E1*h).sum(1);ok=abs(a)>1e-9;a=np.where(ok,a,1);s=o-T[:,0];u=(s*h).sum(1)/a;q=np.cross(s,E1);v=(q*d).sum(1)/a;t=(E2*q).sum(1)/a
        t=t[ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)];return t.min() if len(t) else 99
    for s in S:
        a=math.radians(s[4]);n=np.array([math.sin(a),0,math.cos(a)]);r=np.array([math.cos(a),0,-math.sin(a)]);p=np.array(s[1:4]);w=s[5]*(1.6 if s[0][0]!='L' else 4);L=[]
        for k in(-w,w):
            o=p+r*k+n*.25;t=hit(o,-n)
            if t>.6:print('牌子没对上',s[0],s[1:5],t);break
            L.append(o-n*t)
        if len(L)<2:continue
        d=L[1]-L[0];m=(L[0]+L[1])/2;s[1],s[3]=round(float(m[0]),4),round(float(m[2]),4);s[4]=round(s[4]+(math.degrees(math.atan2(-d[2],d[0]))-s[4]+180)%360-180,3)
