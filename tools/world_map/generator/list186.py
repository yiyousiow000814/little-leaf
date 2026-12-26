# the short stubs into fields and orchards become farm entrances: a flared mouth at the road, cut square at the field, a wooden bar gate standing open or shut
import json,math
_r=[r for r in RD if r['l'].length>1.5];_t=STRtree([r['l'].buffer(r['w']/2) for r in _r]);_b=STRtree([b['g'] for b in BL]);_A=STRtree([a['g'] for a in AR]);_n=[];_w=STRtree(S['w']+[u for v in S['m'].values() for u in v])
for i,r in enumerate(_r):
    if r['c']!='track' or not 3<r['l'].length<13.5: continue
    if any(t[0][:4]=='mill' or 'windmill' in t[0] for t in PT if abs(t[1]-r['l'].coords[0][0])<14 and abs(t[2]-r['l'].coords[0][1])<14) or r['l'].distance(Point(26295,10053))<9 or (12700<r['l'].coords[0][0]<13050 and 7400<r['l'].coords[0][1]<7520): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);c=p.buffer(r['w']/2+.3);k={AR[int(j)]['k'] for j in _A.query(p.buffer(1.5),predicate='intersects')}
        if k&{'yard','walk','lawn','pier','gravelc','court','court_d'} or any(int(j)!=i for j in _t.query(c,predicate='intersects')) or len(_b.query(p.buffer(5),predicate='intersects')): continue
        q=Point(r['l'].coords[-1-e]);L=p.distance(q);u=((p.x-q.x)/L,(p.y-q.y)/L);near=[_w.geometries[int(j)] for j in _w.query(q.buffer(6),predicate='intersects')]
        s0=0
        if near:
            m=unary_union(near).intersection(LineString([(q.x-u[0]*6,q.y-u[1]*6),(p.x,p.y)]))
            if not m.is_empty: s0=max((x-q.x)*u[0]+(y-q.y)*u[1] for g in getattr(m,'geoms',[m]) for x,y in g.coords)
        else:
            o=[_r[int(j)] for j in _t.query(q.buffer(.5),predicate='intersects') if int(j)!=i]
            if not o: continue
            s0=max(z['w'] for z in o)/2-max(0,min(z['l'].distance(q) for z in o))
        h=max(1.75,r['w']/2);E=min(L+.3,s0+7)
        if E-s0<1.8: E=s0+2.6
        P=lambda a,b:(q.x+u[0]*a-u[1]*b,q.y+u[1]*a+u[0]*b);f=min(2.4,(E-s0)*.7);side=[(s0-.8,h+1.5)]+[(s0+f*v,h+1.5*(1-v)**2) for v in(0,.15,.3,.45,.6,.8,1)]+[(E,h)]
        g=Polygon([P(a,b) for a,b in side]+[P(a,-b) for a,b in side[::-1]])
        AR.append(dict(k='yard',g=g,a=0,pri=3.25));r['l']=LineString([(1,1),(2,1)]);r['gone']=1;r['br']=[]
        gx,gy=P(E-.35,0);PT[:]=[t for t in PT if not(abs(t[1]-gx)<9 and abs(t[2]-gy)<9 and g.buffer(.9 if t[0] in('bush','shrub','hedgeb') else .5).contains(Point(t[1:3])))]
        PT.append(('fgate' if int(q.x+q.y)%5<3 else 'fgate_o',round(gx,2),round(gy,2),round(math.atan2(u[0],-u[1]),3),round((2*h+.5)/4,2)));_n.append((round(q.x+u[0]*3),round(q.y+u[1]*3),12));break
print('field entrances',len(_n));json.dump(_n,open('/tmp/x/z186.json','w'))
