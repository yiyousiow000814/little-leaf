# a brook's way down over the height field: from a spring to water, round houses, yards and fields
import numpy as np,heapq,math
from shapely.geometry import Point,LineString,box
from shapely.strtree import STRtree
def route(H,W,a,goal,area,via=(),roads=60.):
    """H: 6 m height field, a: start, goal: geometry of the water to reach, area: (x0,y0,x1,y1)"""
    x0,y0,x1,y1=area;s=3.;nx,ny=int((x1-x0)/s),int((y1-y0)/s);B=box(*area)
    OB=[b['g'].buffer(6) for b in W['blds'] if b['g'].intersects(B)]+[q['g'].buffer(3.5) for q in W['areas'] if q['g'].area<4e4 and q['k'] not in('water','moss','swath','sandlot','forest','grove','bush','jgarden_') and q['g'].intersects(B)]+[r['l'].buffer(4) for r in W['rails'] if r['l'].intersects(B)]
    RD=[r['l'].buffer(r['w']/2+3) for r in W['roads'] if not r.get('gone') and r['l'].intersects(B)];OT=STRtree(OB) if OB else None;RT=STRtree(RD) if RD else None
    C=np.zeros((ny,nx))
    for j in range(ny):
        for i in range(nx):
            p=Point(x0+(i+.5)*s,y0+(j+.5)*s)
            if OT is not None and len(OT.query(p,predicate='intersects')): C[j,i]=400
            elif RT is not None and len(RT.query(p,predicate='intersects')): C[j,i]=roads
    h=lambda j,i:float(H[min(H.shape[0]-1,int((y0+(j+.5)*s)/6)),min(H.shape[1]-1,int((x0+(i+.5)*s)/6))])
    HH=np.array([[h(j,i) for i in range(nx)] for j in range(ny)])
    def leg(p,q):
        S=(int((p[1]-y0)/s),int((p[0]-x0)/s));D={S:0};F={};Q=[(0,S)]
        done=(lambda c:goal.distance(Point(x0+(c[1]+.5)*s,y0+(c[0]+.5)*s))<2.5) if q is None else (lambda c:c==(int((q[1]-y0)/s),int((q[0]-x0)/s)))
        while Q:
            d,c=heapq.heappop(Q)
            if d>D[c]: continue
            if done(c):
                P=[c]
                while c in F: c=F[c];P.append(c)
                return [(x0+(v[1]+.5)*s,y0+(v[0]+.5)*s) for v in P[::-1]],d
            for b in(-2,-1,0,1,2):
                for e in(-2,-1,0,1,2):
                    if max(abs(b),abs(e))==0 or (abs(b),abs(e)) in((2,2),(2,0),(0,2)): continue
                    n=(c[0]+b,c[1]+e)
                    if not(0<=n[0]<ny and 0<=n[1]<nx): continue
                    L=math.hypot(b,e)*s;up=HH[n]-HH[c];v=d+L*(1+C[n])+(max(0,up)*30)+max(0,1.2-(-up/L*20))*L*.25+0.02*max(0,HH[n])*L*.3
                    if v<D.get(n,1e18): D[n]=v;F[n]=c;heapq.heappush(Q,(v,n))
        return None,None
    P=[a];cost=0
    for q in list(via)+[None]:
        l,d=leg(P[-1],q)
        if l is None: return None
        P+=l[1:];cost+=d
    if goal is not None:
        from shapely.ops import nearest_points
        P.append(tuple(nearest_points(Point(P[-1]),goal)[1].coords[0]))
    P=np.array(P,float)
    n=max(4,int(LineString(P).length/4));l=LineString(P);R=np.array([l.interpolate(v,normalized=True).coords[0] for v in np.linspace(0,1,n+1)])
    k=np.exp(-.5*(np.arange(-9,10)/3.2)**2);k/=k.sum();A=np.pad(R,((9,9),(0,0)),mode='edge');Z=np.stack([np.convolve(A[:,q],k,'valid') for q in(0,1)],1);Z[0]=R[0];Z[-1]=R[-1]
    return Z,[round(h(int((v[1]-y0)/s) if int((v[1]-y0)/s)<ny else ny-1,min(nx-1,int((v[0]-x0)/s))),1) for v in Z[::6]]
def ribbon(P,w0,w1):
    from shapely.geometry import Polygon
    P=np.asarray(P);T=np.gradient(P,axis=0);T/=np.hypot(T[:,0],T[:,1])[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1);t=np.linspace(0,1,len(P));w=(w0+(w1-w0)*t**.7)[:,None]/2*(1+.08*np.sin(np.arange(len(P))*.9))[:,None]
    return Polygon(np.vstack([P+N*w,(P-N*w)[::-1]])).buffer(0)
