# leftover paving of a removed path, a path moved out from under the rails, a lane rebuilt at a quay, and smooth banks on every brook
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
import math
live=lambda: [r for r in RD if not r.get('gone') and r['c']!='ghost']
def lift(l,w):                                             # the ground of a way that is gone, unless another way uses it
    z=l.buffer(w/2+1.3,cap_style=2);o=unary_union([r['l'].buffer(r['w']/2+.1) for r in live() if r['l'].distance(z)<r['w']]) if True else None
    z=z.difference(o)
    for k in('f','w','pa'):
        n=0
        for i in range(len(S[k])-1,-1,-1):
            g=S[k][i]
            if not g.intersects(z): continue
            q=g.difference(z).buffer(-.3).buffer(.3).intersection(g);n+=1
            if q.is_empty: S[k].pop(i)
            else: S[k][i]=q
        print('lifted',k,n)
import pickle as _p
_o=_p.load(open('/tmp/bt/w127.pkl','rb'))['roads'][1134]
g=next(g for g in S['f'] if g.contains(_o['l'].interpolate(.6,normalized=True)));t=[p for p in getattr(g.difference(unary_union([r['l'].buffer(r['w']/2+.6) for r in live() if r['l'].distance(g)<9])),'geoms',[]) if p.area>4]
lift(LineString([q[:2] for q in _o['l'].coords]),_o['w']+1)
# a stub beside the gate of the coach park of 灯河港
S['f'][:]=[g for g in S['f'] if not(g.area<25 and g.distance(Point(24535,13267))<1)]
# 中央站东口小路 ran under the rails: it keeps to the east of them
r=next(r for r in RD if r.get('n')=='中央站东口小路');old=r['l']
def curve(P,n=3):
    for _ in range(n):
        Q=[P[0]]
        for a,b in zip(P,P[1:]): Q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        P=Q+[P[-1]]
    return P
e=list(old.coords);new=LineString([e[0][:2],e[1][:2]]+curve([e[1][:2],(25821,10383.5),(25816,10420),(25803,10475),(25793,10530),(25781,10575),(25774.8,10600),(25774.8,10622),(25776,10640),(25777.8,10652),(25780.2,10661.5)])[1:]+[e[-1][:2]])
r['l']=RD_new=old;i=next(i for i,g in enumerate(S['f']) if g.intersects(old.interpolate(.5,normalized=True).buffer(.2)))
base=S['f'][i];far=base.difference(old.buffer(4));keep=[p for p in getattr(far,'geoms',[far]) if p.area>3];r['l']=new
print('path moved, other parts of its paving',[round(p.area) for p in keep],'near rails',[round(new.distance(q['l']),1) for q in W['rails'] if new.distance(q['l'])<6],[(a['k'],round(a['g'].area)) for a in AR if a['g'].area<9e4 and a['g'].intersects(new.buffer(1.6))],[b['k'] for b in BL if b['g'].distance(new)<2])
ends=base.intersection(unary_union([Point(e[0][:2]).buffer(5),Point(e[-1][:2]).buffer(7)]))
g=unary_union([new.buffer(r['w']/2,join_style=1,cap_style=2),ends]);g=g.buffer(1.2).buffer(-1.2);S['f'][i]=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
z=new.buffer(r['w']/2+1);n=len(PT);PT[:]=[p for p in PT if not z.contains(Point(p[1:3]))];print('off the path',n-len(PT))
for x in W['labels']:
    if x.get('n')=='中央站东口小路' or x.get('t')=='中央站东口小路': print(x)
# 东望港: the lane to the small goods quay, one smooth bend and one square mouth at the quay
C=Point(16495,5546);v=S['m'][1];i=next(i for i,g in enumerate(v) if g.distance(Point(16493,5546))<.1);g=v[i]
yd=[a for a in AR if a['k'] in('asphalt','quay','pier') and a['g'].distance(C)<16 and a['g'].area<900]
L1=LineString(curve([(16509.5,5529.3),(16505.2,5532.6),(16500.2,5538),(16494,5545.5),(16487,5552),(16482,5556.5)]));a1=next(r for r in RD if r['l'].distance(Point(16492.9,5545.2))<.5 and r['w']==4.2 and r['l'].length>25)
c=[q[:2] for q in a1['l'].coords];a1['l']=LineString([q for q in c if q[0]>16510.1]+list(L1.coords))
spur=LineString([(16493.5,5546.1),(16497,5548.2),(16501,5550)]);n=0
for r in RD:
    if not r.get('gone') and r is not a1 and r['c']=='lane' and r['l'].length<16 and r['l'].distance(Point(16498.5,5540))<2.5:
        if n==0: r['l']=spur;r['w']=5.2
        else: r['l']=LineString([(1,1),(2,1)]);r['gone']=1
        n+=1
D=Point(16494,5545).buffer(15.5);pier=next(a for a in yd if a['k']=='pier')
b=unary_union([L1.buffer(2.3,cap_style=2),spur.buffer(2.6,cap_style=2)]).buffer(2.6).buffer(-2.6)
g=unary_union([g.difference(D.difference(Point(16511,5529).buffer(5))),b]).buffer(.5).buffer(-1).buffer(.5);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);v[i]=g.difference(unary_union([a['g'] for a in yd]).buffer(.05)) if False else g
z=b.buffer(1);m=len(PT);PT[:]=[p for p in PT if not z.contains(Point(p[1:3])) or pier['g'].contains(Point(p[1:3]))];print('lane at the quay',n,m-len(PT))
# banks: knobs left where a small ditch was taken off
WA=[a for a in AR if a['k']=='water' and a.get('brook')];n=0;NOTE=[]
for a in WA:
    o=a['g'];q=o.buffer(-.78).buffer(.8);x=o.difference(q);cut=[]
    for u in getattr(x,'geoms',[x]):
        if u.geom_type!='Polygon' or u.area<.12 or u.area>2.6: continue
        m=u.minimum_rotated_rectangle.exterior.coords;L_=max(math.dist(m[0],m[1]),math.dist(m[1],m[2]))
        if L_>2.6 or sum(1 for w in getattr(q,'geoms',[q]) if w.distance(u)<.06)!=1: continue
        cut.append(u.buffer(.04));NOTE.append(u.centroid)
    if cut: n+=len(cut);y=o.difference(unary_union(cut)).buffer(.02);a['g']=y if y.geom_type=='Polygon' else unary_union([w for w in getattr(y,'geoms',[y]) if w.area>1.5])
print('knobs off the banks',n)
# banks: where the width jumps, a taper
def arcs(g,P,R):
    q=g.buffer(.01).intersection(P.buffer(R,64).exterior);q=linemerge(q) if q.geom_type=='MultiLineString' else q
    return [u for u in getattr(q,'geoms',[q]) if u.length>.3]
ALLW=[a for a in AR if a['k']=='water'];AT=STRtree([a['g'] for a in ALLW])
def taper(x,y,R):
    P=Point(x,y);K=[ALLW[int(j)] for j in AT.query(P.buffer(R+3))];K=[a for a in K if a['g'].intersects(P.buffer(R+3))]
    if not K: return 'dry'
    U=unary_union([a['g'].intersection(P.buffer(R+6)).buffer(.3) for a in K]).buffer(-.3);U=min(getattr(U,'geoms',[U]),key=lambda u:u.distance(P));A=arcs(U,P,R);B=arcs(U,P,R+2)
    if len(A)!=2 or len(B)!=2: return 'arms %d %d'%(len(A),len(B))
    m=[u.interpolate(.5,normalized=True) for u in A];o=[min((u.interpolate(.5,normalized=True) for u in B),key=lambda z:z.distance(q)) for q in m];w=[Point(u.coords[0]).distance(Point(u.coords[-1])) for u in A]
    if max(w)>R*1.5: return 'wide %.1f %.1f'%tuple(w)
    t=[((q.x-z.x)/z.distance(q),(q.y-z.y)/z.distance(q)) for q,z in zip(m,o)];D=m[0].distance(m[1]);C_=[]
    for k in range(25):
        f=k/24;h=[2*f**3-3*f*f+1,f**3-2*f*f+f,-2*f**3+3*f*f,f**3-f*f];C_.append((h[0]*m[0].x+h[1]*D*t[0][0]+h[2]*m[1].x-h[3]*D*t[1][0],h[0]*m[0].y+h[1]*D*t[0][1]+h[2]*m[1].y-h[3]*D*t[1][1]))
    C_=[(m[0].x-t[0][0],m[0].y-t[0][1])]+C_+[(m[1].x-t[1][0],m[1].y-t[1][1])];l=[];r_=[]
    for k,c in enumerate(C_):
        p,q=C_[max(0,k-1)],C_[min(len(C_)-1,k+1)];e=math.hypot(q[0]-p[0],q[1]-p[1]) or 1;v=(-(q[1]-p[1])/e,(q[0]-p[0])/e);f=min(1,max(0,(k-1)/24));f=f*f*(3-2*f);h=(w[0]*(1-f)+w[1]*f)/2;l.append((c[0]+v[0]*h,c[1]+v[1]*h));r_.append((c[0]-v[0]*h,c[1]-v[1]*h))
    rib=Polygon(l+r_[::-1]).buffer(.02);d=P.buffer(R,64);main=max((a for a in K if a.get('brook')),key=lambda a:a['g'].intersection(d).area,default=None)
    if main is None: return 'no brook'
    out=d.difference(rib);kk=0
    for a in K:
        if a.get('sq'): continue
        a['g']=a['g'].difference(out);kk+=1
    y=unary_union([main['g'],rib]);z=y.intersection(P.buffer(R+5)).buffer(.4).buffer(-.8).buffer(.42).intersection(P.buffer(R+2));y=unary_union([y.difference(P.buffer(R+2)),z.buffer(.01)]);main['g']=y if y.geom_type=='Polygon' else unary_union([u for u in y.geoms if u.area>1.2])
    return 'done %.1f %.1f'%tuple(w)
import json
Q=[(25472.4,5626.6),(4329,2989),(11236,2578)]+[(q[4],q[5]) for q in json.load(open('/tmp/bt/bstep129.json'))]
for x,y in Q:
    if any(p.distance(Point(x,y))<3.5 for p in NOTE): continue
    if any(p[0]=='fall' and math.dist(p[1:3],(x,y))<20 for p in PT) or 8250<x<8350 and 2380<y<2600: print('left',x,y);continue
    for R in(11,8,6): 
        s=taper(x,y,R)
        if s[0]=='d': break
    print('bank',x,y,R,s)
# a brook that feeds a canal is as wide as the canal where they meet
for c in LN:
    if c['k'] not in('canal',): continue
    for e in(c['l'].coords[0],c['l'].coords[-1]):
        E_=Point(e[:2])
        for l in LN:
            if l['k'] not in('brook','stream') or l['l'].length<40: continue
            for s in(0,1):
                if Point(l['l'].coords[-s][:2]).distance(E_)>4: continue
                at=lambda t:l['l'].interpolate(t if s==0 else l['l'].length-t)
                m=min((a for a in AR if a['k']=='water' and a.get('brook')),key=lambda a:a['g'].distance(at(6)))
                L_=[];R_=[]
                for k in range(0,17):
                    t=k*2;p,q=at(max(0,t-1)),at(t+1);d=math.hypot(q.x-p.x,q.y-p.y) or 1;f=min(1,t/28);f=f*f*(3-2*f);h=(3.9*(1-f)+2*f)/2;o=at(t);v=(-(q.y-p.y)/d*h,(q.x-p.x)/d*h);L_.append((o.x+v[0],o.y+v[1]));R_.append((o.x-v[0],o.y-v[1]))
                w=Polygon(L_+R_[::-1]).buffer(0).union(LineString([E_,at(0),at(.5)]).buffer(1.9));y=m['g'].union(w).buffer(.3).buffer(-.3);m['g']=y;print('brook meets canal',[round(z) for z in e[:2]],y.geom_type)
