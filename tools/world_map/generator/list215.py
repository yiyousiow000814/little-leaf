# walls open at the end of a path; a path that stops short of a house goes on to its wall; cars and carts off the paths; steps at 雪口驿; tails of paths in yards
from shapely.ops import substring as _sub, unary_union as _uu, nearest_points as _np
import collections as _co
_FK=('fence','hedge','lowwall','whitewall','mudwall','stonewall','adobewall')
_R=[r for r in RD if not r.get('gone') and r['l'].length>1.5];_T=STRtree([r['l'] for r in _R]);_B=[b['g'] for b in BL];_BT=STRtree(_B);_F=[l for l in LN if l['k'] in _FK];_LT=STRtree([l['l'] for l in _F]);_A=STRtree([a['g'] for a in AR if a['k'] in('water','lake','pond','pool','field','paddy')]);_PP=[t for t in PT];_PT=STRtree([Point(t[1],t[2]) for t in _PP])
cut=[];ext=[];n=_co.Counter()
for i,r in enumerate(_R):
    if r['c'] not in('path','track','alley'): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);w=r.get('w',2)
        if any(int(j)!=i and _R[int(j)]['l'].distance(p)<_R[int(j)].get('w',2)/2+w/2+.4 for j in _T.query(p,predicate='dwithin',distance=9)): continue
        q=r['l'].interpolate(1.5 if e==0 else r['l'].length-1.5);d=q.distance(p) or 1;u=((p.x-q.x)/d,(p.y-q.y)/d);ff=LineString([q,(p.x+u[0]*3.2,p.y+u[1]*3.2)])
        if any(_F[int(j)]['l'].intersection(ff).distance(p)<1.4 for j in _LT.query(ff,predicate='intersects')) and not(12330<p.x<12350 and 5055<p.y<5075): cut.append(LineString([q,(p.x+u[0]*1.6,p.y+u[1]*1.6)]).buffer(w/2+.15,cap_style=2));n['cut']+=1
        elif r['c']!='alley':
            h=min([(_B[int(j)].distance(p),int(j)) for j in _BT.query(p,predicate='dwithin',distance=5)],default=(99,-1))
            if w*.5+.1<h[0]<4.6 or .25<h[0]<=w*.5+.1:
                g=_B[h[1]];z=_np(p,g)[1];v=((z.x-p.x)/h[0],(z.y-p.y)/h[0])
                if v[0]*u[0]+v[1]*u[1]<.25: n['aside']+=1;continue
                s=LineString([p,(z.x+v[0]*.3,z.y+v[1]*.3)]);b=s.buffer(w/2,cap_style=2)
                if len(_LT.query(b,predicate='intersects')) or len(_A.query(b,predicate='intersects')): n['blocked']+=1;continue
                ext.append((r,e,s,b,w,_B[h[1]]));n['ext']+=1
print(dict(n))
if cut:
    C=_uu(cut)
    for l in _F:
        if l['l'].intersects(C):
            g=l['l'].difference(C);P=[x for x in getattr(g,'geoms',[g]) if x.length>.6]
            if not P: l['l']=LineString([(1,1),(2,1)]);continue
            l['l']=P[0]
            for x in P[1:]: LN.append({**l,'l':x})
fT=STRtree(S['f']);new=[]
FX={}
for r,e,s,b,w,g in ext:
    p=Point(r['l'].coords[e]);J=[int(j) for j in fT.query(p,predicate='dwithin',distance=1)]
    if not J:
        n['nosurf']+=1;c=list(r['l'].coords);a=s.coords[-1];r['l']=LineString([a]+c if e==0 else c+[a]);new.append((round(p.x),round(p.y)));continue
    j=max(J,key=lambda j:S['f'][j].area if j not in FX else 1e9);G=FX.get(j,S['f'][j]);W1=_uu([G,s.buffer(w/2,cap_style=2),p.buffer(w/2)]).buffer(.4).buffer(-.4).difference(g.buffer(-.15));W1=max(getattr(W1,'geoms',[W1]),key=lambda z:z.area)
    if W1.geom_type!='Polygon' or W1.area<G.area*.9: n['bad']+=1;continue
    FX[j]=W1;c=list(r['l'].coords);a=s.coords[-1];r['l']=LineString([a]+c if e==0 else c+[a]);new.append((round(p.x),round(p.y)));n['done']+=1
    # small things in the way
    for k in _PT.query(b,predicate='intersects'):
        t=_PP[int(k)]
        if t[0] in('hay','haystack','pottedtree','bush','stump','crate','barrel','flowerbed','bench','pot'):
            if t in PT: PT.remove(t);n['thing']+=1
for j,G in FX.items(): S['f'][j]=G
json.dump(new,open('/tmp/bt/z215.json','w'))
# cars and carts that stand on a path
_L=[r for r in RD if not r.get('gone')];_LT2=STRtree([r['l'].buffer(r.get('w',2)/2) for r in _L]);_LL=STRtree([l['l'] for l in LN if l['k'] in _FK]);_PK=STRtree([a['g'] for a in AR if a['k'] in('asphalt','parking')])
_all=STRtree([Point(t[1],t[2]) for t in PT]);mv=[]
for i,t in enumerate(PT):
    if t[0] not in('car','car2','car_r','car_g','car_y','car_w','car_v','car_b','cart','handcart'): continue
    p=Point(t[1],t[2]);J=[int(j) for j in _LT2.query(p,predicate='dwithin',distance=.55)]
    if not J or any(_L[j]['c'] not in('path','track','alley') and _LT2.geometries[j].contains(p) for j in J) or not any(_L[j]['c'] in('path','track','alley') for j in J) or len(_PK.query(p,predicate='dwithin',distance=1)): continue
    best=None
    for d in(1,1.6,2.2,2.8,3.4,4,5,6,7,8):
        for k in range(16):
            q=Point(t[1]+d*math.cos(k*math.pi/8),t[2]+d*math.sin(k*math.pi/8));b=LineString([(q.x-1.5*math.cos(t[3]),q.y-1.5*math.sin(t[3])),(q.x+1.5*math.cos(t[3]),q.y+1.5*math.sin(t[3]))]).buffer(1)
            if len(_LT2.query(b,predicate='intersects')) or len(_BT.query(b,predicate='intersects')) or len(_LL.query(b,predicate='intersects')) or len(_A.query(b,predicate='intersects')): continue
            if sum(1 for j in _all.query(b.buffer(.7),predicate='intersects') if int(j)!=i): continue
            best=q;break
        if best: break
    mv.append((t[0],round(t[1]),round(t[2]),best and (round(best.x,1),round(best.y,1))))
    if best: PT[i]=(t[0],round(best.x,2),round(best.y,2),*t[3:])
print('cars',mv)
# the steps beside the timber yard
r=min((r for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(6795,1320))<1.5),key=lambda r:r['l'].distance(Point(6789,1294)));Y=min((a['g'] for a in AR if a['k'] in('yard','court','court_d','gravelc')),key=lambda g:g.distance(Point(6782,1300)));old=r['l'].buffer(2.6)
o=r['l'].difference(Y);o=max(getattr(o,'geoms',[o]),key=lambda z:z.length);print('steps',round(r['l'].length,1),round(o.length,1),[tuple(map(round,c)) for c in o.coords][:6])
k=[j for j,u in enumerate(S['f']) if u.intersects(old) and u.intersection(old).area>.6*u.area];print('surf',[(round(S['f'][j].area),[round(v) for v in S['f'][j].bounds]) for j in k])
r['c']='steps'
for j in k: S['f'][j]=None
S['f'][:]=[u for u in S['f'] if u is not None]
# a tail of paving left inside a yard
_YA=[a['g'] for a in AR if a['k'] in('yard','court','court_d','gravelc')];_YT=STRtree(_YA);_RB=[r['l'].buffer(r.get('w',2)/2+.6) for r in _L];_RT=STRtree(_RB);tl=[]
for j,u in enumerate(S['f']):
    if u.area>400: continue
    d=u.difference(_uu([_RB[int(x)] for x in _RT.query(u,predicate='intersects')])).buffer(-.35).buffer(.35)
    for z in getattr(d,'geoms',[d]):
        if z.area>3 and any(_YA[int(x)].intersection(z).area>.8*z.area for x in _YT.query(z,predicate='intersects')) and not len(_BT.query(z,predicate='dwithin',distance=1.2)):
            v=u.difference(z.buffer(.5));v=max(getattr(v,'geoms',[v]),key=lambda q:q.area)
            if v.area>3: S['f'][j]=v;u=v;tl.append((round(z.area,1),round(z.centroid.x),round(z.centroid.y)))
print('tails',len(tl),tl[:12]);print(dict(n))
