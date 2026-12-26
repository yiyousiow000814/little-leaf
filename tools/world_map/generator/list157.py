# (1) in a bend where two roads run into each other the lines follow the bend; (2) a road over the railway: the deck is the road itself, parapets on its two edges
import math,json,collections
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
_b=collections.Counter()
def ps(g,t='Polygon'): return [u for u in getattr(g,'geoms',[g]) if u.geom_type==t and not u.is_empty]
HM=[(m,g) for m in S['m'] for g in S['m'][m]];MT=STRtree([g for _,g in HM])
def clp(g,z):
    try: return shapely.clip_by_rect(g,*z.bounds)
    except Exception: return g.buffer(0).intersection(box(*z.bounds))
def mats(z,keep=None): return unary_union([clp(HM[int(i)][1],z) for i in MT.query(z,predicate='intersects') if keep is None or HM[int(i)][0] in keep])
CARS=('main','street','lane','rural','hw','ramp')
N=collections.defaultdict(list)
for i,r in enumerate(RD):
    if r.get('gone') or r['c'] not in CARS or r['l'].length<5: continue
    for e in(0,-1): q=r['l'].coords[e][:2];N[round(q[0]),round(q[1])].append((i,e))
RR=[r['l'] for r in RD if not r.get('gone') and r['c'] in CARS+('track',) and r['l'].length>2];RT=STRtree(RR);done=[]
def cutmk(z,ts):                                  # the paint inside z goes; the rest stays
    o=[]
    for t,g in S['mk']:
        if t in ts and g.intersects(z): o+=[(t,u) for u in ps(g.difference(z),'LineString') if u.length>.8]
        else: o.append((t,g))
    S['mk']=o
def weld(t,l,tol=1.4):                            # joined to the line it runs on from, so that the dashes keep their beat
    for e in(0,-1):
        p=Point(l.coords[e]);b=None
        for i,(u,g) in enumerate(S['mk']):
            if u!=t or g.distance(p)>tol: continue
            for f in(0,-1):
                d=Point(g.coords[f]).distance(p)
                if d<tol and (b is None or d<b[0]): b=(d,i,f)
        if b:
            _,i,f=b;g=list(S['mk'][i][1].coords);c=list(l.coords);S['mk'].pop(i);g=g if f==-1 else g[::-1];c=c if e==0 else c[::-1];l=LineString(g+c)
    S['mk'].append((t,l))
for k,v in N.items():
    if len(v)!=2: continue
    r0,r1=RD[v[0][0]],RD[v[1][0]];Q=Point(r0['l'].coords[v[0][1]])
    if len(RT.query(Q,predicate='dwithin',distance=5))>2 or min(r0['w'],r1['w'])<5: continue
    L=[]
    for i,e in v: l=RD[i]['l'];L.append(l if e==0 else LineString(list(l.coords)[::-1]))
    a,b=L[0].interpolate(9),L[1].interpolate(9);d=abs((math.atan2(a.y-Q.y,a.x-Q.x)-math.atan2(b.y-Q.y,b.x-Q.x)+math.pi)%(2*math.pi)-math.pi);turn=180-math.degrees(d)
    if turn<14 or turn>125: continue
    R=min(6+turn*.13+max(r0['w'],r1['w'])*.5,L[0].length*.48,L[1].length*.48);p0,p2=L[0].interpolate(R),L[1].interpolate(R);z=Q.buffer(R+10);U=mats(z)
    if U.is_empty: continue
    P=[]
    for j in range(0,33):
        t=j/32;x=(1-t)**2*p0.x+2*t*(1-t)*Q.x+t*t*p2.x;y=(1-t)**2*p0.y+2*t*(1-t)*Q.y+t*t*p2.y;tx=2*(1-t)*(Q.x-p0.x)+2*t*(p2.x-Q.x);ty=2*(1-t)*(Q.y-p0.y)+2*t*(p2.y-Q.y);h=math.hypot(tx,ty) or 1;nx,ny=-ty/h,tx/h;s=LineString([(x-nx*9,y-ny*9),(x+nx*9,y+ny*9)]).intersection(U);c=[u for u in ps(s,'LineString')]
        c=min(c,key=lambda u:u.distance(Point(x,y))) if c else None
        if c is not None and c.length<15: m=c.interpolate(.5,normalized=True);f=min(1,4*t*(1-t)*1.6);P.append((x+(m.x-x)*f,y+(m.y-y)*f))
        else: P.append((x,y))
    for _ in range(5): P=[P[0]]+[((P[i-1][0]+2*P[i][0]+P[i+1][0])/4,(P[i-1][1]+2*P[i][1]+P[i+1][1])/4) for i in range(1,len(P)-1)]+[P[-1]]
    cl=LineString(P);near=[t for t,g in S['mk'] if t in('m','h','r') and g.distance(cl)<3]
    zz=cl.buffer(3.2,cap_style=2)
    if near:
        ZS=[g for t,g in S['mk'] if t in('m','h','r') and g.intersects(zz)]
        t='h' if near.count('h')==len(near) else 'm' if 'm' in near or 'h' in near else 'r'
        zb=[PT[i] for i in () ]
        cutmk(zz,('m','h','r'));weld(t,cl);_b['centre lines drawn through a bend']+=1
    es=[g for t,g in S['mk'] if t=='e' and g.distance(Q)<R]
    if es:
        rr=r0 if r0['c'] in('hw','ramp') else r1;ze=Q.buffer(R);keep={m for m,g in HM if g.distance(L[0].interpolate(R) if rr is r0 else L[1].interpolate(R))<.2};A=mats(z,keep);O_=U.difference(A.buffer(.05))
        dd=sorted(A.boundary.distance(g.intersection(z.difference(ze)).interpolate(.5,normalized=True)) for g in es if not g.intersection(z.difference(ze)).is_empty and g.intersection(z.difference(ze)).geom_type=='LineString');w=min(max(dd[len(dd)//2] if dd else .5,.3),.9)
        e=A.buffer(-w).boundary.intersection(ze).difference(box(*z.bounds).exterior.buffer(1.2))
        if not O_.is_empty: e=e.difference(O_.buffer(w+.35))
        e=e.simplify(.03);cutmk(ze,('e',));e=linemerge(e) if e.geom_type=='MultiLineString' else e
        for u in ps(e,'LineString'):
            if u.length>1.5: weld('e',u)
        _b['edge lines drawn along a bend']+=1
    done.append([round(Q.x),round(Q.y),11]);
json.dump(done,open('/tmp/x/z157.json','w'));print(dict(_b),flush=True)
# ---- over the railway
RL=[r['l'] for r in W['rails'] if not r.get('gone') and r['l'].length>5];RLT=STRtree(RL);WT=STRtree(S['w']);FT=STRtree(S['f']);ovz=[];npa=[]
old=[o for r in RD for o in(r.get('ov') or []) if r['c'] in CARS and not r.get('gone')]
for r in RD:
    if not r.get('ov') or r['c'] not in CARS: continue
    if r.get('gone'): r['ov']=[];continue
    l=r['l'];new=[]
    for o in r['ov']:
        x=l.intersection(unary_union([RL[int(i)] for i in RLT.query(o.buffer(4),predicate='intersects')]))
        q=[u for u in getattr(x,'geoms',[x]) if not u.is_empty and u.distance(o)<9]
        if not q: continue
        c=[l.project(u if u.geom_type=='Point' else u.centroid) for u in q];h=o.length/2;a,b=max(0,min(c)-min(h,14)),min(l.length,max(c)+min(h,14));k=substring(l,a,b)
        if not any(k.distance(n)<6 for n in new): new.append(k)
    r['ov']=new;r['ovd']=[];r['ovp']=[]
    for k in new:
        c0,c1=[k.interpolate(v) for v in(0,.5)];e=[Point(k.coords[0]),Point(k.coords[-1])];z=k.buffer(r['w']/2+7,cap_style=2);U=unary_union([clp(G[int(i)],z) for T,G in((MT,[g for _,g in HM]),(WT,S['w'])) for i in T.query(z,predicate='intersects')]).buffer(.05).buffer(-.05).intersection(z)
        U=max([u for u in ps(U)],key=lambda u:u.intersection(k).length,default=None)
        if U is None: continue
        U=Polygon(U.exterior);sideL=U.exterior.intersection(z.buffer(1)).difference(unary_union([LineString([p,(p[0]+.001,p[1])]).buffer(.01) for p in()]) if 0 else Point(0,0))
        ends=[]
        for p,q in((k.coords[0],k.interpolate(1.5)),(k.coords[-1],k.interpolate(k.length-1.5))):
            d=math.dist(p[:2],(q.x,q.y)) or 1;nx,ny=-(q.y-p[1])/d,(q.x-p[0])/d;ends.append(LineString([(p[0]-nx*30,p[1]-ny*30),(p[0]+nx*30,p[1]+ny*30)]).buffer(.35))
        s=U.exterior.difference(unary_union(ends));s=linemerge(s) if s.geom_type=='MultiLineString' else s;s=[u for u in ps(s,'LineString') if u.length>3]
        r['ovd'].append(U);r['ovp']+=[u.simplify(.04) for u in s];ovz.append([round(k.interpolate(.5,normalized=True).x),round(k.interpolate(.5,normalized=True).y),11]);_b['decks over the railway']+=1
        zz=k.buffer(r['w']/2+4.5,cap_style=2);S['pa']=[u for g in S['pa'] for u in (ps(g.difference(zz),'LineString') if g.intersects(zz) else [g]) if u.length>1.2]
json.dump(ovz,open('/tmp/x/z157b.json','w'));print(dict(_b),flush=True)
