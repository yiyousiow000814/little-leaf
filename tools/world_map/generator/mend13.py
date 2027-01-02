# last touches on water and on the motorway: small faults found by looking at the finished map (numbers of the checking list)
import pickle,collections,shapely
from shapely.geometry import *
from shapely.ops import unary_union
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));AR,LN,PT,RD,BL=(W[k] for k in('areas','lines','pts','roads','blds'));N=collections.Counter()
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty];line=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and not u.is_empty]
KW=('water','canalw','pond');BK=('brook','stream','rill','canal','ditch','drain')
def erase(z,lines=True):                                     # a stub of water that comes from nowhere and leads nowhere
    for a in list(AR):
        if a['k'] in KW and a['g'].area<30000 and a['g'].intersects(z):
            q=[u for u in poly(a['g'].difference(z).buffer(-.7).buffer(.7)) if u.area>4]
            if q: a['g']=q[0] if len(q)==1 else max(q,key=lambda u:u.area);AR.extend([dict(a,g=u) for u in q if u is not a['g']])
            else: AR.remove(a)
            N['water taken out']+=1
    if lines:
        for l in list(LN):
            if l['k'] in BK and l['l'].intersects(z):
                q=max(line(l['l'].difference(z)),key=lambda u:u.length,default=None)
                if q is None or q.length<8: LN.remove(l)
                else: l['l']=q
for z in(box(14652,9762,14702,9832),box(6242,10726.5,6282,10754),box(21440,7398,21475.5,7411.5)): erase(z)      # 1288 1289 1287
erase(box(10170,11424,10186,11446).difference(unary_union([a['g'].buffer(1) for a in AR if a['k'] in KW and a['g'].area>60 and a['g'].distance(Point(10190,11420))<40])),False)          # 1277
# 23: the brook narrows gently instead of with a bulge
def bank(y): g=unary_union([a['g'].intersection(box(8540,y-.3,8620,y+.3)) for a in AR if a['k'] in KW and a['g'].intersects(box(8540,y-.3,8620,y+.3))]);return g.bounds[0],g.bounds[2]
y0,y1=6312,6392;(a0,b0),(a1,b1)=bank(y0),bank(y1);S=lambda t:t*t*(3-2*t);ys=[y0+i*2 for i in range(41)]
mid=lambda y:sum(bank(y))/2
if b0-a0<30 and b1-a1<30:
    M=[mid(y) for y in ys];M=[sum(M[max(0,i-5):i+6])/len(M[max(0,i-5):i+6]) if 0<i<40 else M[i] for i in range(41)];D=[(b0-a0)/2+((b1-a1)-(b0-a0))/2*S(i/40) for i in range(41)]
    M=[((a0+b0)/2)*(1-S(min(1,i/6)))+M[i]*S(min(1,i/6)) if i<6 else ((a1+b1)/2)*(1-S(min(1,(40-i)/6)))+M[i]*S(min(1,(40-i)/6)) if i>34 else M[i] for i in range(41)]
    z=box(8540,y0,8625,y1);new=Polygon([(m-d,y) for m,d,y in zip(M,D,ys)]+[(m+d,y) for m,d,y in reversed(list(zip(M,D,ys)))])
    for a in list(AR):
        if a['k'] in KW and a['g'].intersects(z):
            q=poly(a['g'].difference(z))
            if q: a['g']=max(q,key=lambda u:u.area);AR.extend(dict(a,g=u) for u in q if u is not a['g'] and u.area>3)
            else: AR.remove(a)
    AR.append(dict(k='water',brook=1,g=new.buffer(.25)));N['brook narrows gently']+=1;print('brook widths',round(b0-a0,1),round(b1-a1,1))
# 698: a ring of water round a bit of grass is filled
z=Point(10364,6841).buffer(14);U=unary_union([a['g'].buffer(.4).intersection(z) for a in AR if a['k'] in KW and a['g'].intersects(z)]);R_=[Polygon(r) for u in poly(U) for r in u.interiors if Polygon(r).area<160]
for u in R_: AR.append(dict(k='water',brook=1,g=u.buffer(.6)));N['ring filled']+=1
# 188: the fire in the snow is reached from the path again
f=Point(11818.5,2694.3);p=min((r for r in RD if r['c'] in('path','trail') and r['l'].distance(f)<60),key=lambda r:r['l'].distance(f),default=None)
if p: q=p['l'].interpolate(p['l'].project(f));L=q.distance(f);e=(f.x+(q.x-f.x)*7.4/L,f.y+(q.y-f.y)*7.4/L);RD.append(dict(p,c='trail',n=None,w=2.2,l=LineString([(q.x,q.y),((q.x+e[0])/2,(q.y+e[1])/2+1.2),e]),br=[],tn=[],bt=[]));N['way to the fire']+=1
# 1282 1280: thin tongues of land between two waters that have just met are washed away
G=[(a,u) for a in AR if a['k'] in KW for u in poly(a['g'])];T=STRtree([u for _,u in G]);RT=STRtree([r['l'] for r in RD])
import json
sp=[(s[0],s[1],2.4 if s[3]<7 else 1.4) for s in json.load(open('/tmp/h/waterjoin.json'))]+[(14995,3748,2.6),(15456,4455,2.4),(4590,3428,2.2),(12637,4078,2.2)];new=[]
C9=pickle.load(open('/tmp/h/coast9.pkl','rb'));RV=[u for g in C9['RIVS'] for u in poly(g)];RVT=STRtree(RV)
for x,y,r in sp:
    D=Point(x,y).buffer(26);U=unary_union([G[i][1].intersection(D) for i in T.query(D)]+[RV[i].intersection(D) for i in RVT.query(D)])
    if U.is_empty: continue
    for u in poly(U.buffer(r).buffer(-r).difference(U).intersection(Point(x,y).buffer(20))):
        if .15<u.area<60 and not any(RD[i]['l'].distance(u)<RD[i]['w']/2+.5 for i in RT.query(u,predicate='dwithin',distance=8)): new.append(u.buffer(.3));N['tongue washed away']+=1
AR.extend(dict(k='water',brook=1,g=u,join=1) for u in new)
# a brook that is a line on the plan but has lost its water on a stretch in the open (1281)
WU=[u for a in AR if a['k'] in KW+('moat','lake','leachpond','leachpond2') for u in poly(a['g'])]+RV;WT=STRtree(WU);LA=C9['LAND'];BT=STRtree([b['g'] for b in BL])
for l in LN:
    if l['k']!='brook' or l['l'].length<12: continue
    cov=unary_union([WU[i].buffer(1.5) for i in WT.query(l['l'],predicate='dwithin',distance=2)]+[RD[i]['l'].buffer(RD[i]['w']/2+6) for i in RT.query(l['l'],predicate='dwithin',distance=9)])
    for q in line(l['l'].difference(cov)):
        if 6<q.length<60 and l['l'].length-q.length>10 and LA.contains(q) and not len(BT.query(q,predicate='dwithin',distance=4)):
            c=q.centroid;print('water put back',round(c.x),round(c.y),round(q.length));AR.append(dict(k='water',brook=1,g=shapely.ops.substring(l['l'],max(0,l['l'].project(Point(q.coords[0]))-2.5),l['l'].project(Point(q.coords[-1]))+2.5).buffer(1.7)));N['water put back']+=1
# nothing that stands under the motorway is drawn on top of its deck (1286)
HB=W['hwy']['l'].buffer(13.4);k=len(PT);PT[:]=[p for p in PT if not(p[0] in('palm','round','pine','redmaple','sakura','bench','reeds','rock','rocks','lantern','bin','lamp','bush','hedge') and HB.contains(Point(p[1],p[2])))];N['things off the motorway']=k-len(PT)
for p in [p for p in PT if p[0]=='psign' and Point(p[1],p[2]).distance(Point(14522,6972))<14]: PT.remove(p);N['sign off the tunnel']+=1
# the two bridges of the junction north of 小叶镇 land exactly on the two carriageways of the stem (1284)
S0=Point(W['hwy']['l'].coords[0]);V=[r for r in W['hwy']['ramps'] if r['n']=='风口立交' and min(Point(r['l'].coords[e]).distance(S0) for e in(0,-1))<9]
if len(V)==2:
    E=[min((Point(r['l'].coords[e]) for e in(0,-1)),key=lambda p:p.distance(S0)) for r in V];dx,dy=S0.x-(E[0].x+E[1].x)/2,S0.y-(E[0].y+E[1].y)/2
    for r,e in zip(V,E):
        f=lambda p:(lambda t:t*t*(3-2*t))(max(0,1-Point(p).distance(e)/75));r['l']=LineString([(p[0]+dx*f(p),p[1]) for p in r['l'].coords])
    N['bridges on their carriageways']+=1;print('stem shift',round(dx,2),round(dy,2))
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('mend13',dict(N))
