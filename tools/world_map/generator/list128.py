# the rubbish station of 雾泉乡 stood in a meadow no lorry can reach: it moves to the side of 眠风环路
from shapely.geometry import Point,LineString,box
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union,nearest_points
import math
c0=Point(22861,7148.5);yd=next(a for a in AR if a['k']=='yard' and a['g'].contains(Point(22864,7149)));c0=yd['g'].centroid;Z0=yd['g'].buffer(1.5)
hw=min((r for r in RD if r.get('n')=='眠风环路'),key=lambda r:r['l'].distance(Point(22718,7143)));s=hw['l'].project(Point(22718,7143));p,a,b=hw['l'].interpolate(s),hw['l'].interpolate(s-5),hw['l'].interpolate(s+5)
d=math.atan2(b.y-a.y,b.x-a.x);n=min(((-math.sin(d),math.cos(d)),(math.sin(d),-math.cos(d))),key=lambda v:-v[0])
rot=-96
mv=lambda g,t:affinity.translate(affinity.rotate(g,rot,origin=(c0.x,c0.y)),t[0]-c0.x,t[1]-c0.y)
g=mv(yd['g'],(0,0));near=min((q[0]*n[0]+q[1]*n[1]) for q in g.exterior.coords);k=p.x*n[0]+p.y*n[1]+hw['w']/2+(hw.get('sw') or 0)*0+.2-near      # its front touches the road
T=(n[0]*k+(-n[1])*0,n[1]*k);u=(-n[1],n[0]);cc=affinity.translate(g,*T).centroid;w=(p.x-cc.x)*u[0]+(p.y-cc.y)*u[1];T=(T[0]+u[0]*w,T[1]+u[1]*w)
new=affinity.translate(g,*T).buffer(.01);Z1=new.buffer(2.5)
print('new place',[round(v) for v in new.centroid.coords[0]],'in the way',[(x['k'],[round(v) for v in x['g'].bounds]) for x in AR if x['g'].area<3e4 and x is not yd and x['g'].intersects(new)],[b['k'] for b in BL if b['g'].distance(new)<3],[(r['c'],r['n']) for r in RD if not r.get('gone') and r['l'].distance(new)<3],[l['k'] for l in LN if l['l'].distance(new)<2])
PT[:]=[q for q in PT if not(Z1.contains(Point(q[1:3])) and q[0] not in('lamp',))]
R=math.radians(rot)
def mp(x,y): X,Y=x-c0.x,y-c0.y;return X*math.cos(R)-Y*math.sin(R)+T[0],X*math.sin(R)+Y*math.cos(R)+T[1]
m=0
for i,q in enumerate(PT):
    if Z0.contains(Point(q[1:3])): x,y=mp(q[1],q[2]);PT[i]=(q[0],x,y,q[3]+R,*q[4:]);m+=1
for L_ in(AR,BL):
    for x in L_:
        if x['g'].area<2000 and Z0.contains(x['g'].centroid):
            x['g']=affinity.translate(mv(x['g'],(0,0)),*T)
            if x.get('parts'): x['parts']=[(*mp(q[0],q[1]),q[2],q[3],q[4]+R,*q[5:]) for q in x['parts']]
for l in LN:
    if Z0.contains(l['l']): l['l']=affinity.translate(mv(l['l'],(0,0)),*T)
for x in W['pois']+W['labels']:
    if '雾泉乡垃圾' in str(x): x['x'],x['y']=mp(x['x'],x['y']);print('sign moved')
print('things moved',m)
for r in RD:
    if not r.get('gone') and r['c'] in('path','trail','steps','track') and r['l'].distance(c0)<14:
        print('way gone',r['c'],r['n'],[(round(q[0]),round(q[1])) for q in r['l'].coords][::max(1,len(r['l'].coords)-1)]);old=r['l'].buffer(2.2);r['l']=LineString([(1,1),(2,1)]);r['gone']=1
        for q in('br','tn','bt','bh','ov','oa','un','st'):
            if r.get(q): r[q]=[]
        for kk in('f','w','pa'):
            print(kk,sum(1 for z in S[kk] if z.within(old)));S[kk][:]=[z for z in S[kk] if not z.within(old)]
# ways to places nothing led to: the goods pier of 灯河港, the light on the headland, the test track of the car works
W_=lambda c,w,q:RD.append(dict(c=c,w=w,l=LineString(q),n=None,br=[],tn=[],ov=[],oa=[],un=[]))
def clear(l,w):
    z=l.buffer(w/2+1.1);n=len(PT);PT[:]=[p for p in PT if not z.contains(Point(p[1:3]))];print('off the way',n-len(PT),[(a['k'],round(a['g'].area)) for a in AR if a['g'].intersects(l) and a['g'].area<3e4],[b['k'] for b in BL if b['g'].distance(l)<w/2+.4])
def curve(P,n=3):
    for _ in range(n):
        Q=[P[0]]
        for a,b in zip(P,P[1:]): Q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        P=Q+[P[-1]]
    return P
q=curve([(23499,12893),(23505,12905),(23530,12899),(23565,12883),(23598,12860),(23620,12836),(23632,12829.8),(23640.3,12829.2)]);W_('track',4.2,q);clear(LineString(q),4.2)
q=curve([(6280,11684),(6274,11685),(6268.5,11683.5)]);W_('track',1.8,q);clear(LineString(q),1.8)
q=[(6274,11685),(6273.5,11689),(6274.2,11692.5)];W_('track',1.4,q)
t=next(a for a in AR if a['k']=='testtrack' and a['g'].distance(Point(12021,6465))<9);lot=next(a for a in AR if a['k']=='parking' and a['g'].distance(Point(11991,6495))<9 and a['g'].area>9000)
hole=unary_union([Polygon(h) for u in getattr(t['g'],'geoms',[t['g']]) for h in u.interiors])
j=nearest_points(Point(11985,6480),t['g'])[1];m=lot['g'].exterior;e=m.interpolate(m.project(Point(11988,6470)));print('spur',[(round(z.x),round(z.y)) for z in(e,j)],round(e.distance(j)))
x=LineString([(e.x-(j.x-e.x)/e.distance(j)*1,e.y-(j.y-e.y)/e.distance(j)*1),(j.x+(j.x-e.x)/e.distance(j)*4,j.y+(j.y-e.y)/e.distance(j)*4)]).buffer(3,cap_style=2)
g=t['g'].union(x).buffer(5).buffer(-5).difference(hole.buffer(.01)).difference(lot['g']);t['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area);clear(LineString([e,j]),6)
# the banks where an old bed came in: a short piece of the brook is drawn afresh, from the width above to the width below
def arcs(g,P,R):
    q=g.intersection(P.buffer(R,64).exterior);from shapely.ops import linemerge
    q=linemerge(q) if q.geom_type=='MultiLineString' else q
    return sorted(getattr(q,'geoms',[q]),key=lambda u:-u.length)[:2]
for x,y,R in((7672,3818.5,12),(7305.5,3044.5,9),(7384,4552,12),(16365,3929,14),(15460.5,12422.5,10),(6465.2,9546.4,4.5)):
    P=Point(x,y)
    for a in AR:
        if a['k']=='water' and a.get('brook') and a['g'].distance(P)<4:
            g=a['g'];A=arcs(g,P,R);B=arcs(g,P,R+2.5)
            if len(A)<2 or len(B)<2: print('no bank',x,y,len(A),len(B));continue
            m=[u.interpolate(.5,normalized=True) for u in A];o=[min((u.interpolate(.5,normalized=True) for u in B),key=lambda z:z.distance(q)) for q in m];w=[Point(u.coords[0]).distance(Point(u.coords[-1])) for u in A]
            t=[((q.x-z.x)/z.distance(q),(q.y-z.y)/z.distance(q)) for q,z in zip(m,o)];D=m[0].distance(m[1]);C=[]
            for k in range(25):
                f=k/24;h=[2*f**3-3*f*f+1,f**3-2*f*f+f,-2*f**3+3*f*f,f**3-f*f];C.append((h[0]*m[0].x+h[1]*D*t[0][0]+h[2]*m[1].x-h[3]*D*t[1][0],h[0]*m[0].y+h[1]*D*t[0][1]+h[2]*m[1].y-h[3]*D*t[1][1]))
            C=[(m[0].x-t[0][0]*1,m[0].y-t[0][1]*1)]+C+[(m[1].x-t[1][0]*1,m[1].y-t[1][1]*1)];l=[];r=[]
            for k,c in enumerate(C):
                p,q=C[max(0,k-1)],C[min(len(C)-1,k+1)];e=math.hypot(q[0]-p[0],q[1]-p[1]);v=(-(q[1]-p[1])/e,(q[0]-p[0])/e);f=min(1,max(0,(k-1)/24));f=f*f*(3-2*f);hw_=(w[0]*(1-f)+w[1]*f)/2;l.append((c[0]+v[0]*hw_,c[1]+v[1]*hw_));r.append((c[0]-v[0]*hw_,c[1]-v[1]*hw_))
            rib=Polygon(l+r[::-1]).buffer(0);n=unary_union([g.difference(P.buffer(R,64)),rib.buffer(.02)]);Q=P.buffer(R+4);z=n.intersection(P.buffer(R+9));z=z.buffer(.5).buffer(-1.).buffer(.5).intersection(Q);a['g']=unary_union([n.difference(Q),z.buffer(.01)]);print('bank',x,y,[round(z,1) for z in w],round(a['g'].area-g.area,1))
# the pavement of 滑雪坡路 grows wider bit by bit, not with a step
z=Polygon([(11341.2,3374.07),(11340.5,3371.3),(11353.9,3366.2)])
for v in(S['w'],):
    for i,g in enumerate(v):
        if g.intersects(z) and g.area<2000: v[i]=g.difference(z);print('walk',round(g.area-v[i].area,1))
for a in AR:
    if a['k']=='walk' and a['g'].area<2000 and a['g'].intersects(z): a['g']=a['g'].difference(z)
# give-way marks at car parks run along the stone strip of the entrance, on the side of the car park
from shapely.strtree import STRtree
MO=[g for g in S['mo'] if g.geom_type=='LineString'];MT=STRtree(MO);n=0
for i,p in enumerate(PT):
    if p[0]!='giveway': continue
    q=Point(p[1:3]);b=affinity.translate(affinity.rotate(box(-3*p[4],-.45,3*p[4],.45),p[3],origin=(0,0),use_radians=True),p[1],p[2])
    k=[int(j) for j in MT.query(b.buffer(.42),predicate='intersects') if 2.5<MO[int(j)].length<14]
    if not k: continue
    m=min((MO[j] for j in k),key=lambda g:g.distance(q));a,c=Point(m.coords[0]),Point(m.coords[-1]);L_=a.distance(c)
    if L_<2.2: continue
    d=(math.sin(p[3]),-math.cos(p[3]));N=(-(c.y-a.y)/L_,(c.x-a.x)/L_)                 # d: where the marks point, out of the car park
    if N[0]*d[0]+N[1]*d[1]<0: N=(-N[0],-N[1])
    bul=max([0]+[-((z[0]-a.x)*N[0]+(z[1]-a.y)*N[1]) for z in m.coords]);o=bul+1.0;x,y=(a.x+c.x)/2-N[0]*o,(a.y+c.y)/2-N[1]*o
    PT[i]=('giveway',x,y,math.atan2(N[0],-N[1]),min(1,max(.5,(L_-.9)/6)));n+=1
print('give-way marks set along the entrance',n)
# the paths to two windmills reach their doors
for x,y in((12756,7481),(12888,7500)):
    for r in RD:
        if r['c']!='track' or r.get('gone') or r['l'].distance(Point(x,y))>3: continue
        c=[q[:2] for q in r['l'].coords]
        for e in(0,-1):
            if Point(c[e]).distance(Point(x,y))<2.5:
                m=min((p for p in PT if p[0]=='windmill_b'),key=lambda p:math.dist(p[1:3],c[e]));f=2.6/math.dist(m[1:3],c[e]);q=(c[e][0]+(m[1]-c[e][0])*f,c[e][1]+(m[2]-c[e][1])*f);c=[q]+c if e==0 else c+[q];r['l']=LineString(c);print('to the mill',m[1:3]);break
