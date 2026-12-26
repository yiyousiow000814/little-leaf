# field gates: free of trees, at the edge of the field; lane end in 雾泉 stops at the path
import shapely,math
from shapely.geometry import box
from shapely.ops import nearest_points,substring
_g=[(i,t) for i,t in enumerate(PT) if t[0][:5]=='fgate']
x,y=9956.49,10751.06;i,t=min(_g,key=lambda z:abs(z[1][1]-x)+abs(z[1][2]-y));P=Point(x,y);F=min((a for a in AR if a['k']=='vine'),key=lambda a:a['g'].distance(P));N=nearest_points(F['g'],P)[0];d=P.distance(N);u=((N.x-P.x)/d,(N.y-P.y)/d)
c0=LineString([(P.x-u[0]*1.2,P.y-u[1]*1.2),(N.x+u[0]*.25,N.y+u[1]*.25)]);Y=min((a for a in AR if a['k']=='yard' and a['g'].area<60),key=lambda a:a['g'].distance(P));Y['g']=unary_union([Y['g'],c0.buffer(1.75,cap_style=2)]).buffer(.9).buffer(-.9)
r=math.atan2(u[1],u[0])+math.pi/2;r=r if abs(((r-t[3])+math.pi)%(2*math.pi)-math.pi)<math.pi/2 else r-math.pi;PT[i]=(t[0],round(N.x+u[0]*.15,2),round(N.y+u[1]*.15,2),round(r,3),t[4])
G=[Point(t[1],t[2]) for t in PT if t[0][:5]=='fgate'];G_=STRtree(G);n0=len(PT);PT[:]=[t for t in PT if t[0]!='palm' or not len(G_.query(Point(t[1],t[2]),predicate='dwithin',distance=5.2))];nn=0
for t in [t for t in PT if t[0][:5]=='fgate']:
    P=Point(t[1],t[2]);fr=[a for a in AR if a['k'][:3]=='fr_' and a['g'].distance(P)<1.2]
    if not fr: continue
    a=fr[0];Y=min((b for b in AR if b['k']=='yard' and b['g'].area<80),key=lambda b:b['g'].distance(P));c=Y['g'].centroid;dx,dy=math.cos(t[3]+math.pi/2),math.sin(t[3]+math.pi/2)
    if (P.x-c.x)*dx+(P.y-c.y)*dy<0: dx,dy=-dx,-dy
    q=LineString([(P.x-dx*.6,P.y-dy*.6),(P.x+dx*2.4,P.y+dy*2.4)]).buffer(2.1);q=q.difference(unary_union(S['w']) if 0 else Point(0,0));a['g']=a['g'].difference(q);Y['g']=unary_union([Y['g'],q]);nn+=1
print('palms gone',n0-len(PT),'inlets',nn)
T=[r for r in RD if not r.get('gone') and r['c']=='track' and r['l'].distance(Point(23486,6901))<2][0];L=[r for r in RD if not r.get('gone') and r['c']=='lane' and r['l'].distance(Point(23495.6,6894.9))<.5][0]
X=T['l'].intersection(L['l']);X=X if X.geom_type=='Point' else X.geoms[0];L['l']=substring(L['l'],L['l'].project(X),L['l'].length);C=box(23480,6885,23510,X.y-1.2)
for k in S['m']: S['m'][k][:]=[z for v in S['m'][k] for z in (getattr(v.difference(C),'geoms',[v.difference(C)]) if v.intersects(C) else [v]) if z.area>.3]
S['ed'][:]=[z for l in S['ed'] for z in (getattr(l.difference(C.buffer(.3)),'geoms',[l.difference(C.buffer(.3))]) if l.intersects(C) else [l]) if z.length>.3]
print('lane end',X)
