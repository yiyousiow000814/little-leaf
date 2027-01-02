# bridges.py : every bridge and tunnel of the railways and the motorway, and the road bridges outside the places: where each pier stands, what each span is, where the portals are
import json,math,sys
import numpy as np
from PIL import Image
from shapely.geometry import LineString,Point,Polygon,shape,box
from shapely import STRtree,prepare
from shapely.ops import substring
exec(open('/tmp/cw/frames.py').read())
G='/tmp/h/gamedata/';J=lambda f:json.load(open(G+f))
Image.MAX_IMAGE_PIXELS=None;HM=np.asarray(Image.open(G+'高度图_16位.png'))/50.-200;WM=np.asarray(Image.open(G+'水面高度图_16位.png'))
def hz(x,y,A=HM):
    u=min(max(x/6-.5,0),A.shape[1]-1.001);v=min(max(y/6-.5,0),A.shape[0]-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return float((A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b)
wz=lambda x,y:(lambda v:None if v==0 else v/50.-200)(int(WM[min(int(y//6),WM.shape[0]-1),min(int(x//6),WM.shape[1]-1)]))
SF=[shape(q['geometry']) for q in J('路面.geojson')['features']];ST=STRtree(SF)
BL=[Polygon([(p['x']+a*math.cos(p['angle'])-b*math.sin(p['angle']),p['y']+a*math.sin(p['angle'])+b*math.cos(p['angle'])) for a,b in((-p['w']/2,-p['d']/2),(p['w']/2,-p['d']/2),(p['w']/2,p['d']/2),(-p['w']/2,p['d']/2))]) for q in J('房子.geojson')['features'] for p in q['properties']['parts']];BT=STRtree(BL)
LV=J('立体分层.json');RH=J('道路高度.json')['道路']
class L3:
    def __init__(s,P):
        s.P=np.array(P,float);d=np.hypot(*np.diff(s.P[:,:2],axis=0).T);s.s=np.r_[0,np.cumsum(d)];s.n=s.s[-1];s.l=LineString(s.P[:,:2])
    def at(s,t):
        t=min(max(t,0),s.n);x,y,z=(float(np.interp(t,s.s,s.P[:,i])) for i in range(3));a=min(max(t,.6),s.n-.6);p,q=[[float(np.interp(a+e,s.s,s.P[:,i])) for i in(0,1)] for e in(-.6,.6)]
        return x,y,z,math.atan2(q[1]-p[1],q[0]-p[0])
def cat(P):
    o=[]
    for p in P:
        if not o or math.dist(p[:2],o[-1][:2])>.05: o.append(p)
    return o
_mm=LV['铁路分段'];_hp=[L3(cat(q['线形'])) for q in _mm if q['线']=='半岛线' and len(cat(q['线形']))>1]
for q in _mm:                                                # the goods branch of 旧城 lies on the main line's own rails for its first 490 m: one height
    if q['线']=='旧城货港支线':
        for p in q['线形']:
            m=min(_hp,key=lambda m:m.l.distance(Point(p[:2])))
            if m.l.distance(Point(p[:2]))<.6: p[2]=round(m.at(m.l.project(Point(p[:2])))[2],2)
        q['起点高'],q['终点高']=q['线形'][0][2],q['线形'][-1][2];q['坡度']=round(max(abs(b[2]-a[2])/max(math.dist(a[:2],b[:2]),.01) for a,b in zip(q['线形'],q['线形'][1:]))*100,1) if len(q['线形'])>1 else 0
RL=[]                                                        # rail runs: every line as segments with heights
for q in LV['铁路分段']: RL.append((q,L3(cat(q['线形'])) if len(cat(q['线形']))>1 else None))
RR=[(q,l) for q,l in RL if l];RT=STRtree([l.l for _,l in RR])
RD=[(q,L3(cat(q['线形']))) for q in RH if len(cat(q['线形']))>1];DT=STRtree([l.l for _,l in RD])
CN={'hw':'公路','main':'大街','street':'街道','lane':'小路','rural':'乡道','alley':'窄巷','path':'小径','trail':'步道','track':'土路','steps':'台阶','ped':'步行街','ramp':'匝道'}
def under(l,a,b,off=0,wid=3.,me=None):
    """everything that passes below between a and b: roads and rails lower than the deck: (from, to, height, name)"""
    g=substring(l.l,a,b);o=[]
    if g.length<.1: return o
    for T,A,rail in((DT,RD,0),(RT,RR,1)):
        for i in T.query(g.buffer(1)):
            q,m=A[i]
            if m is l or q is me: continue
            x=m.l.intersection(g)
            for p in getattr(x,'geoms',[x]):
                if p.is_empty: continue
                p=p.representative_point();z=m.at(m.l.project(p))[2];s=l.l.project(p);zz=l.at(s)[2]
                if zz-z<2.5: continue
                w=(2.2 if rail else q['宽']/2+q['人行道宽'])+0.;k=q['线']+'铁路' if rail else (q['名字'] or CN.get(q['种类'],q['种类']));o.append((s-w,s+w,round(z,1),k,rail))
    return sorted(o)
def piers(l,L0,offs,foot,lo,hi,step=1.,soft=False,me=None,road=False):
    """places of the piers by dynamic programming. offs = where the columns stand across, foot = half size of a foot"""
    n=int(round(l.n/step));bad=np.zeros(n+1)
    for i in range(1,n):
        x,y,z,a=l.at(i*step)
        for o in offs:
            p=box(x-o*math.sin(a)-foot,y+o*math.cos(a)-foot,x-o*math.sin(a)+foot,y+o*math.cos(a)+foot)
            if road:
                for k in DT.query(p.buffer(9)):
                    q,m=RD[k]
                    if q is me: continue
                    if m.l.distance(p)<q['宽']/2+q['人行道宽'] and z-m.at(m.l.project(Point(x,y)))[2]>2.5: bad[i]=1
            elif any(SF[k].intersects(p) for k in ST.query(p)): bad[i]=max(bad[i],1)
            if any(BL[k].intersects(p) for k in BT.query(p)): bad[i]=1
            for k in RT.query(p.buffer(2)):
                q,m=RR[k]
                if m is l or q is me: continue
                if m.l.distance(p)<2. and z-m.at(m.l.project(Point(x,y)))[2]>2.5: bad[i]=1
        if soft and not bad[i] and wz(x,y) is not None: bad[i]=.3
    C=np.full(n+1,1e18);C[0]=0;B=np.zeros(n+1,int);H=int(hi/step)
    for i in range(1,n+1):
        if bad[i]>=1 and i<n: continue
        for j in range(max(0,i-H),i):
            s=(i-j)*step
            if s<lo and not(j==0 and i==n): continue
            c=C[j]+((s-L0)/L0)**2+(max(0,s-1.35*L0)/L0)*2+(bad[i]*2.5 if i<n else 0)
            if c<C[i]: C[i]=c;B[i]=j
    if C[n]>1e17: return None
    o=[n]
    while o[-1]: o.append(int(B[o[-1]]))
    return [v*l.n/n for v in o[::-1]]
def bends(l): return l
