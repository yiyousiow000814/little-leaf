# 大沙丘: a field of real dunes south of 红岩村.  Long gentle side to the wind (north-west), short steep side in the lee.  Adds to a 6 m height grid
import numpy as np,scipy.ndimage as ndi
def dunes(G,C=6.):
    x0,x1,y0,y1=13900,15560,7180,8060;a,b,c,d=int(y0/C),int(y1/C),int(x0/C),int(x1/C);yy,xx=np.mgrid[a:b,c:d].astype(np.float32);X,Y=xx*C+3,yy*C+3
    r=np.random.RandomState(71)
    def nz(cell,o=2):
        h,w=X.shape;v=np.zeros((h,w),np.float32);A=1
        for i in range(o): g=r.rand(int(h*C/cell)+4,int(w*C/cell)+4).astype(np.float32)*2-1;v+=A*ndi.map_coordinates(g,[(yy-a)*C/cell+1,(xx-c)*C/cell+1],order=3,mode='nearest');A*=.5;cell/=2
        return v
    n1=nz(420);n2=nz(170);e=((X-14800)/470)**2+((Y-7600)/250)**2;m=np.clip((1.25-e+n1*.25)/.7,0,1);m=m*m*(3-2*m)
    ux,uy=.80,.60;s=X*ux+Y*uy;t=-X*uy+Y*ux;lam=125.;ph=(s+n1*70+n2*26+14*np.sin(t/85))/lam;f=ph-np.floor(ph);p=np.where(f<.74,.5-.5*np.cos(np.pi*f/.74),.5+.5*np.cos(np.pi*(f-.74)/.26))**1.15
    amp=19*(.55+.45*np.clip(1+n2*.9,0,1.6)/1.6*1.3);q=G[a:b,c:d].astype(np.float32);sm=ndi.gaussian_filter(G[a-40:b+40,c-40:d+40].astype(np.float32),16)[40:-40,40:-40];z=q*(1-m)+(sm+(p-.5)*amp)*m
    R=G.copy();R[a:b,c:d]=ndi.gaussian_filter(z,.6)*np.clip(m*4,0,1)+q*(1-np.clip(m*4,0,1));M=np.zeros(G.shape,np.float32);M[a:b,c:d]=m;return R,M
