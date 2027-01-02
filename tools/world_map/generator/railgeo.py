# geometry of points, throats and yards.  A spine (any line) carries ladders; every track leaves by its own point and never touches another one again.
import numpy as np,math
from shapely.geometry import LineString,Point
SL=.2;RA=90.;EA=RA*math.atan(SL);DV=EA*SL/2                      # slope of a ladder, radius, length of the curve of a point, how far it gets sideways
class Sp:                                                       # offset coordinates along a line
    def __init__(s,l,step=2.): n=max(2,int(l.length/step));s.l=l;s.s=np.linspace(0,l.length,n+1);s.p=np.array([l.interpolate(v).coords[0][:2] for v in s.s]);t=np.gradient(s.p,s.s,axis=0);k=np.ones(5)/5;t=np.stack([np.convolve(np.pad(t[:,i],2,mode='edge'),k,'valid') for i in(0,1)],1);s.t=t/np.hypot(t[:,0],t[:,1])[:,None]
    def at(s,x,v):
        x=np.asarray(x,float);f=lambda a:np.interp(x,s.s,a);tx,ty=f(s.t[:,0]),f(s.t[:,1]);m=np.hypot(tx,ty);e=np.where(x<0,x,np.where(x>s.s[-1],x-s.s[-1],0));return np.stack([f(s.p[:,0])+tx/m*e-ty/m*v,f(s.p[:,1])+ty/m*e+tx/m*v],1)
def lad(x):                                                     # the ladder itself: distance from the spine, x metres after its point
    x=np.asarray(x,float);return np.where(x<EA,x*x*SL/2/EA,DV+(x-EA)*SL)*(x>0)
def toe(v): return EA+(v-2*DV)/SL                               # where the track for offset v leaves the ladder
def track(sp,x0,d,v,x1,first=False):                            # track at offset v (sign = side); d=+1/-1 direction away from the point at x0; x1 = where it ends (spine coordinate); first=True: with the ladder in front of it
    a=abs(v);g=1 if v>0 else -1;T=toe(a);b=0. if first else T;L=(x1-x0)*d;x=np.concatenate([np.arange(b,T+EA,1.),np.arange(T+EA,L,4.),[L]]);y=np.where(x<=T,lad(x),np.where(x<T+EA,lad(T)+SL*(x-T)-(x-T)**2*SL/2/EA,a));return LineString(sp.at(x0+d*x,y*g))
def herm(p,t,q,u,n=60,k=1.):
    L=math.dist(p,q)*k;s=np.linspace(0,1,n+1)[:,None];h=[2*s**3-3*s**2+1,s**3-2*s**2+s,-2*s**3+3*s**2,s**3-s**2];return h[0]*np.array(p)+h[1]*L*np.array(t)+h[2]*np.array(q)+h[3]*L*np.array(u)
def rmin(P):
    d=np.diff(P,axis=0);a=np.unwrap(np.arctan2(d[:,1],d[:,0]));l=np.hypot(d[:,0],d[:,1]);k=np.abs(np.diff(a))/((l[1:]+l[:-1])/2);return 1/max(1e-6,k.max())
def tang(l,s,e=1.5): a,b=l.interpolate(max(0,s-e)),l.interpolate(min(l.length,s+e));m=math.dist((a.x,a.y),(b.x,b.y));return((b.x-a.x)/m,(b.y-a.y)/m)
def sub(l,a,b):
    from shapely.ops import substring
    return substring(l,a,b)
