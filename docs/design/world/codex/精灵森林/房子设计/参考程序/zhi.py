# 太陡放不下直台阶的小路：在原来的线两边来回走的之字石阶。每一折写出两头的地图坐标和海拔。接着写进 xue.json
import sys,json,numpy as np,jie,math
from jie import *
def fold(r):
    l,c,t,z,s,g=runs(r);X,Y=[np.interp(t,c,l[:,k]) for k in(0,1)];k=np.ones(9)/9;sm=lambda a:np.convolve(np.r_[[a[0]]*4,a,[a[-1]]*4],k,'valid') if len(a)>9 else a
    dx,dy=np.gradient(sm(X)),np.gradient(sm(Y));n=np.hypot(dx,dy)+1e-9;dx/=n;dy/=n
    return t,z,X,Y,dx,dy
def zig(r,a,b):
    t,z,X,Y,dx,dy=fold(r);h=lambda q:float(np.interp(q,t,z));up=1 if h(b)>h(a) else -1;q,e=(a,b) if up>0 else (b,a);out=[];sd=1
    at=lambda q,o:[float(np.interp(q,t,X)-np.interp(q,t,dy)*o),float(np.interp(q,t,Y)+np.interp(q,t,dx)*o)]
    Z=h(q);o=0.
    while (e-q)*up>.6:
        left=h(e)-Z
        if left<.1:break
        k=min(12,max(1,round(left/.17)));dz=k*.17;p=q
        while (e-p)*up>0 and h(p)<Z+dz-.02:p+=up*.1
        ds=max(.3,abs(p-q));need=k*.3+1.3;lat=math.sqrt(max(0,need**2-ds**2))
        o1=(lat/2)*sd if out else lat/2*sd;w0=o if out else -lat/2*sd
        if out and abs(o1-o)<lat*.98:o1=o+lat*sd
        A=at(q,w0);B=at(p,o1);L=math.dist(A,B);f=k*.3/max(L,.1);f=min(1,f);M=[A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f]
        out.append(dict(下=[round(A[0],2),round(A[1],2),round(Z,2)],上=[round(M[0],2),round(M[1],2),round(Z+dz,2)],平台到=[round(B[0],2),round(B[1],2)],级数=k));Z+=dz;q=p;o=o1;sd=-sd
    return out
if __name__=='__main__':
    J=json.load(open(OUT));mw=0;n=0;tr=[]
    for r in J:
        r['之字段']=[]
        for a,b in r['之字']:
            F=zig(Q[r['路']],a,b);r['之字段'].append(F);n+=len(F)
            for f in F:tr.append(math.dist(f['下'][:2],f['上'][:2])/f['级数'])
    json.dump(J,open(OUT,'w'),ensure_ascii=False,separators=(',',':'));print('折',n,'踏面',np.percentile(tr,[0,2,50,100]).round(3))
