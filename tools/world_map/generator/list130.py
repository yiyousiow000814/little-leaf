# places named after water get their water back: 漂布溪, the two water mills, the spring 星尾泉; reeds on dry ground go
import sys,math,pickle
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely import affinity
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
sys.path.insert(0,'/tmp/h');from route import route,ribbon
_H=np.load('/tmp/h/hf.npy');_K=pickle.load(open('/tmp/h/coast9.pkl','rb'));_L=_K['LAND'];rnd=np.random.default_rng(130)
def off(z,keep=('lamp','lantern')):
    n=len(PT);PT[:]=[p for p in PT if not z.contains(Point(p[1:3])) or p[0] in keep];return n-len(PT)
def bank(P,w,every=13,kinds=('stone','stone','reeds')):              # stones and reeds along a new brook
    l=LineString(P);s=6.
    while s<l.length-6:
        p,q=l.interpolate(s),l.interpolate(s+1);d=math.atan2(q.y-p.y,q.x-p.x);e=rnd.choice([-1,1]);o=w/2+rnd.uniform(.4,.9);k=kinds[int(rnd.integers(len(kinds)))]
        PT.append((k,p.x-math.sin(d)*o*e,p.y+math.cos(d)*o*e,0,round(float(rnd.uniform(.5,.85)),2)));s+=every*rnd.uniform(.6,1.4)
def brook(P,w0,w1,**kw):
    g=ribbon(P,w0,w1);print('brook',round(LineString(P).length),'trees off',off(g.buffer(1.6)),'ways over it',[(r['c'],r['n']) for r in RD if not r.get('gone') and r['l'].intersects(LineString(P))],'on',[(a['k'],round(a['g'].area)) for a in AR if a['g'].area<9e4 and a['k']!='water' and a['g'].intersects(g)])
    AR.append(dict(k='water',brook=1,g=g,**kw));LN.append(dict(k='brook',w=round((w0+w1)/2+.4,1),l=LineString(P)));return g
# --- 漂布溪: from the slope above 染井村, behind the houses, down the gully
wa=unary_union([a['g'] for a in AR if a['k'] in('water','canalw') and a['g'].area>300])
P,h=route(_H,W,(22048,12800),wa.intersection(box(21780,13300,21900,13400)),(21780,12780,22130,13400),via=[(22080,12986)])
print('heights',h);e=P[-1]-P[-4];e/=np.hypot(*e);P=np.vstack([P,P[-1]+e*1.2]);brook(P,.9,2.8);bank(P,2)
C=[i for i,p in enumerate(PT) if p[0] in('cloth','cloth_w') and Point(p[1:3]).distance(Point(22112,12993))<45];l=LineString(P);s=l.project(Point(22075,12945))
for i in sorted(C,key=lambda i:PT[i][2]):
    p,q=l.interpolate(s),l.interpolate(s+2);d=math.atan2(q.y-p.y,q.x-p.x);x,y=p.x+math.sin(d)*3.1,p.y-math.cos(d)*3.1
    if not LineString(P).buffer(2).contains(Point(x,y)): PT[i]=(PT[i][0],x,y,d,PT[i][4])
    s+=13
off(unary_union([Point(PT[i][1:3]).buffer(4.5) for i in C if PT[i][0][:5]=='cloth']) if False else Point(0,0).buffer(.1))
p=next(p for p in W['pois'] if p.get('n')=='漂布溪');q=l.interpolate(l.project(Point(22090,12984)));p['x'],p['y']=q.x+.5,q.y
z=min((r for r in RD if not r.get('gone') and r['c'] in('path','track','alley','trail') and r['l'].distance(Point(22095,12983))<16),key=lambda r:r['l'].distance(Point(22095,12983)),default=None)
print('way to it',z and (z['c'],z['w'],[(round(a),round(b)) for a,b in z['l'].coords][::3]))
# --- 星尾泉: the spring runs off to the sea
sea=box(24950,11150,25500,11600).difference(_L)
P,h=route(_H,W,(25404,11274),sea,(25000,11150,25450,11560));e=P[-1]-P[-5];e/=np.hypot(*e);P[0]=(25406.5,11273);print('heights',h)
a,b=P[-1]-e*5,P[-1]+e*11;P=np.vstack([P,P[-1]+e*3,P[-1]+e*7]);g=brook(P,1.3,2.8,m=(float(a[0]),float(a[1]),float(b[0]),float(b[1])))
t=Point(P[-3]);u=np.array((-e[1],e[0]));c=P[-3]
fl=Polygon([tuple(c-e*12+u*1.4),tuple(c-e*5+u*1.9),tuple(c+u*3.6),tuple(c+e*6+u*7),tuple(c+e*6-u*7),tuple(c-u*3.6),tuple(c-e*5-u*1.9),tuple(c-e*12-u*1.4)]).buffer(-.8).buffer(1.6).buffer(-.8)
AR[-1]['g']=g.union(fl).buffer(.5).buffer(-.5);off(fl.buffer(1));bank(P[:-6],2)
# --- 水车磨坊: up to the bank of the channel, with its wheel in the water
b=next(b for b in BL if b.get('n')=='水车磨坊');pz=next(a for a in AR if a.get('t')=='水车磨坊的院子');Z=pz['g'].buffer(.3);dx=-9.3
W_=unary_union([a['g'] for a in AR if a['k']=='water' and a['g'].distance(b['g'])<30])
PT[:]=[(p[0],p[1]+dx,*p[2:]) if Z.contains(Point(p[1:3])) else p for p in PT]
b['g']=affinity.translate(b['g'],dx,0);b['parts']=[(q[0]+dx,*q[1:]) for q in b['parts']]
if b.get('door'): b['door']=(b['door'][0]+dx,b['door'][1])
pz['g']=affinity.translate(pz['g'],dx,0).difference(W_.buffer(.25))
for x in W['pois']+W['labels']:
    if x.get('n')=='水车磨坊': x['x']+=dx
c=Point(b['parts'][0][0],b['parts'][0][1]);an=b['parts'][0][4];ray=LineString([(c.x,c.y),(c.x-math.cos(an)*30,c.y-math.sin(an)*30)]);h_=ray.intersection(W_);h_=min(getattr(h_,'geoms',[h_]),key=lambda u:u.distance(c));s=c.distance(h_)+1.35
off(Point(c.x-math.cos(an)*s,c.y-math.sin(an)*s).buffer(4));PT.append(('waterwheel',c.x-math.cos(an)*s,c.y-math.sin(an)*s,an+math.pi,1));print('wheel of the mill',round(s-1.35-b['parts'][0][2]/2,1),'m from the wall')
# --- 水力锯木厂: the saw stands down at the river, on a race of its own; the logs come down from the yard
b=next(b for b in BL if b.get('n')=='水力锯木厂');yd=next(a for a in AR if a['k']=='yard' and 5000<a['g'].area<7000 and a['g'].distance(Point(3670,7598))<1)
RV=min(_K['RIVS'],key=lambda g:g.distance(Point(3750,7600)));bk=[]
for y in range(7532,7662,6):                                          # the west bank of the river
    x=min(q.x if q.geom_type=='Point' else q.bounds[0] for q in getattr(LineString([(3660,y),(3830,y)]).intersection(RV),'geoms',[LineString([(3660,y),(3830,y)]).intersection(RV)]));bk.append((x,y))
bx=lambda y:float(np.interp(y,[q[1] for q in bk],[q[0] for q in bk]));print('bank',[(round(x),y) for x,y in bk[::4]])
R=[];Y0,Y1=7546,7640
for y in np.arange(Y0,Y1+.1,3):
    t=(y-Y0)/(Y1-Y0);f=min(1,t*4.2,(1-t)*4.2);f=f*f*(3-2*f);R.append((bx(y)+2-f*15.5,y))
R=np.array(R);rc=Polygon(ribbon(R,2.8,2.8).exterior);AR.append(dict(k='water',brook=1,g=rc));LN.append(dict(k='brook',w=2.8,l=LineString(R)))
j=len(R)//2;d=R[j+2]-R[j-2];d/=np.hypot(*d);ang=math.atan2(d[1],d[0]);nw=np.array((-d[1],d[0]));nw=nw if nw[0]<0 else -nw
L_,D_=b['parts'][0][2],b['parts'][0][3];c=R[j]+nw*(1.4+.9+D_/2);dx,dy=c[0]-b['parts'][0][0],c[1]-b['parts'][0][1]
old=b['g'];q=b['parts'][0];b['parts']=[(c[0],c[1],L_,D_,ang,*q[5:])];r_=affinity.rotate(box(-L_/2,-D_/2,L_/2,D_/2),ang,origin=(0,0),use_radians=True);b['g']=affinity.translate(r_,*c);b['use']='水轮带着锯子，木头从上面的堆场滑下来'
for x in W['pois']+W['labels']:
    if x.get('n')=='水力锯木厂': x['x'],x['y']=float(c[0]),float(c[1])
m=yd['g'].intersection(Point(3696,7596).buffer(30)).representative_point();ap=b['g'].buffer(4.5,join_style=2)
st=LineString([(3672,7596),(3690,7599),tuple(c+nw*(D_/2))]).buffer(4.2);y2=unary_union([yd['g'],ap,st]).buffer(5).buffer(-5).difference(rc.buffer(.9)).difference(unary_union([a['g'].buffer(1) for a in AR if a['k'] in('garden',) and a['g'].distance(ap)<20]))
yd['g']=max(getattr(y2,'geoms',[y2]),key=lambda u:u.area);print('sawmill',[round(v) for v in c],'trees off',off(unary_union([ap,st,rc.buffer(1.6)]).buffer(1.2)),'near',[(x['k'],round(x['g'].distance(b['g']),1)) for x in BL if x is not b and x['g'].distance(b['g'])<9])
w=R[j-1]+nw*0;PT.append(('waterwheel',float(w[0]),float(w[1]),ang+math.pi/2 if math.cos(ang+math.pi/2)*nw[0]+math.sin(ang+math.pi/2)*nw[1]<0 else ang-math.pi/2,1))
PT.append(('sluice',float(R[5][0]),float(R[5][1]),math.atan2(*(R[6]-R[4])[::-1]),.62))
for u,v in((-9,3.2),(9,3.2)):
    s=c+d*u+nw*(D_/2+v);PT.append(('logs',float(s[0]),float(s[1]),ang,.75))
PT[:]=[p for p in PT if not(p[0]=='logs' and Point(p[1:3]).distance(Point(3678,7614))<2)]
# --- the slab works saws with its own engine
for b in BL:
    if b.get('n')=='半山石板场': b['use']='锯石头的大锯在屋子后面'
# --- reeds need wet ground
WET={'water','canalw','pond','pool','glowpool','hotspring','tidepool','paddy','paddyw','paddyg','leachpond2','jgarden','reedbed','reedcut','mossbed','moss','floe','mist'}
G=[a['g'] for a in AR if a['k'] in WET]+[l['l'].buffer(1.2) for l in LN if l['k'] in('brook','stream','canal','rill','ditch','drain','swale','moorl')]+list(_K['RIVS']);T_=STRtree(G);sh=_L.boundary;n=len(PT)
from shapely import distance as _ds
r=[i for i,p in enumerate(PT) if p[0] in('reeds','reed','lily')];pt=[Point(PT[i][1:3]) for i in r];ix,dd=T_.query_nearest(pt,return_distance=True,all_matches=False);dm=dict(zip(ix[0].tolist(),dd.tolist()));dead={r[k] for k,v in dm.items() if v>6 and _ds(sh,pt[k])>8}
PT[:]=[p for i,p in enumerate(PT) if i not in dead];print('reeds on dry ground gone',n-len(PT))
