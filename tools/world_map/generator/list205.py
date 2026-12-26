# two small steps in brooks
import shapely,numpy as np
from shapely.ops import substring
for x,y,R in((11236.5,2581,17),(4329.5,2989,15)):
    P=Point(x,y);D=P.buffer(R)
    A=[a for a in AR if a['k']=='water' and a['g'].distance(P)<3 and a.get('brook')];
    ln=[l for l in LN if l['l'].geom_type=='LineString' and l['l'].distance(P)<3 and l['l'].intersects(A[0]['g']) and l['l'].length>25];print([ (l['k'],round(l['l'].length)) for l in ln],len(A))
    a=A[0];l=ln[0]['l'];s=l.project(P);s0,s1=max(0,s-R),min(l.length,s+R);p0,p1=l.interpolate(s0),l.interpolate(s1)
    ta,tb=l.interpolate(max(0,s0-3)),l.interpolate(min(l.length,s1+3));L=R*2*.36
    def un(a,b): d=a.distance(b);return ((b.x-a.x)/d,(b.y-a.y)/d)
    u=un(ta,p0);v=un(tb,p1);b=[(p0.x,p0.y),(p0.x+u[0]*L,p0.y+u[1]*L),(p1.x+v[0]*L,p1.y+v[1]*L),(p1.x,p1.y)]
    q=[tuple(sum(c*b[i][k] for i,c in enumerate(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))) for k in(0,1)) for t in np.linspace(0,1,40)]
    r0=a['g'].exterior.distance(p0);r1=a['g'].exterior.distance(p1);N=unary_union([LineString(q[i:i+2]).buffer(r0+(r1-r0)*i/38) for i in range(39)])
    cut=l.interpolate(s).buffer(1);seg=substring(l,s0,s1).buffer(4.5,cap_style=2)
    for z in A: z['g']=unary_union([z['g'].difference(seg)]+([N] if z is a else [])).buffer(.15).buffer(-.3).buffer(.15);z['g']=max(getattr(z['g'],'geoms',[z['g']]),key=lambda g:g.area)
    nl=LineString(list(substring(l,0,s0).coords)+q[1:-1]+list(substring(l,s1,l.length).coords))
    for z in ln:
        if z['l'].equals(l): z['l']=nl
    print(round(r0,2),round(r1,2),a['g'].geom_type)
