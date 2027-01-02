# streams that meet: no round lump where a wide mouth is laid over a narrow river. The mouth narrows to the size of what it joins, and the river below carries on as wide as the water that came in.
import pickle,math,collections,numpy as np,shapely
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));AR=W['areas'];NT=collections.Counter();RIVS=pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS']
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
def cross(g,l,s,R=40):                                     # width of g square across l at s, and how far to each side
    p=l.interpolate(s);a,b=l.interpolate(max(0,s-2)),l.interpolate(min(l.length,s+2));t=math.atan2(b.y-a.y,b.x-a.x);n=(-math.sin(t),math.cos(t));z=LineString([(p.x-n[0]*R,p.y-n[1]*R),(p.x+n[0]*R,p.y+n[1]*R)]).intersection(g);z=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString'];z=min(z,key=lambda u:u.distance(p),default=None)
    return (0,p,n) if z is None or z.distance(p)>1 else (z.length,p,n)
def band(l,s0,s1,wf,step=3):
    n=max(2,int((s1-s0)/step));L=[];Q=[]
    for i in range(n+1):
        s=s0+(s1-s0)*i/n;p=l.interpolate(s);a,b=l.interpolate(max(0,s-3)),l.interpolate(min(l.length,s+3));t=math.atan2(b.y-a.y,b.x-a.x);h=wf(s)/2;L.append((p.x-math.sin(t)*h,p.y+math.cos(t)*h));Q.append((p.x+math.sin(t)*h,p.y-math.cos(t)*h))
    return Polygon(L+Q[::-1]).buffer(0)
BR=[l['l'] for l in W['lines'] if l['k']=='brook' and l['l'].length>30];B=[a for a in AR if a.get('brook') and a['k']=='water'];BT=STRtree([a['g'] for a in B]);AX=[(LineString([tuple(map(float,q[:2])) for q in c]),i) for i,c in enumerate(W['rivers'])]
own={}
for l in BR:
    q=[i for i in BT.query(l,predicate='intersects') if B[i]['g'].area>40];i=max(q,key=lambda i:l.intersection(B[i]['g']).length,default=None)
    if i is not None and l.intersection(B[i]['g']).length>.7*l.length: own[id(l)]=i
# 1. the mouth of a stream is never wider than nine tenths of what it runs into, and does not come out on the other side
for l in BR:
    i=own.get(id(l))
    if i is None: continue
    g=B[i]['g'];E=Point(l.coords[-1]);big=None
    for a,k in AX:
        if a.distance(E)<14 and k<len(RIVS): w,_,_=cross(RIVS[k],a,a.project(E));big=(a,w or 3,RIVS[k]);break
    if big is None:
        for m in BR:
            if m is not l and id(m) in own and m.distance(E)<6 and own[id(m)]!=i: w,_,_=cross(B[own[id(m)]]['g'],m,m.project(E));big=(m,w or 3,B[own[id(m)]]['g']);break
    if big is None or big[1]>14: continue
    D=l.length;w0=np.median([cross(g,l,max(0,D-s))[0] for s in(22,26,30,34)]);w0=float(w0) if w0>.5 else 2.4;w1=min(w0,max(1.6,big[1]*.9));e=big[0].interpolate(big[0].project(E));st=max(0,D-24)
    cut=l.interpolate(st);tail=substring(l,st,D);keep=g.difference(tail.buffer(9,cap_style=2).union(E.buffer(9)));keep=max(poly(keep),key=lambda u:u.area,default=None)
    if keep is None: continue
    ax=LineString(list(tail.coords)[:-1]+[((tail.coords[-1][0]+e.x)/2,(tail.coords[-1][1]+e.y)/2)] if E.distance(e)>1 else list(tail.coords));new=band(ax,0,ax.length,lambda s:w0+(w1-w0)*min(1,s/ax.length*1.4));N=unary_union([keep,new.buffer(.05)]).buffer(.6).buffer(-.6)
    N=max(poly(N),key=lambda u:u.area)
    for u in poly(N.difference(big[2])):                     # what still sticks out beyond the far bank
        if u.distance(keep)>1.5 and u.area<60: N=N.difference(u.buffer(.02))
    B[i]['g']=max(poly(N),key=lambda u:u.area);NT['mouths drawn in']+=1
# 2. below a confluence the river is as wide as what came in, and only slowly takes its own width again
for a,k in AX:
    if k>=len(RIVS): continue
    R=RIVS[k];near=[u['g'] for u in B if u['g'].distance(a)<3];U=unary_union(near+[R]);S=np.arange(0,min(a.length,2600),3.);nat=np.array([cross(R,a,s)[0] for s in S]);tot=np.array([cross(U,a,s)[0] for s in S])
    if nat.max()<=0: continue
    tot=np.where(tot>nat*2.6+3,np.minimum(nat*1.6+1,tot),tot);need=np.minimum(np.maximum(tot,nat),np.where(nat<9,9.,0.));need=np.maximum(need,nat);o=need.copy()
    for i in range(1,len(o)): o[i]=max(o[i],o[i-1]-.035*3)
    for i in range(len(o)-2,-1,-1): o[i]=max(o[i],o[i+1]-.12*3)
    o=np.where(nat>9,nat,np.minimum(o,9));c=np.convolve(np.pad(o,4,mode='edge'),np.ones(9)/9,'valid');d=c-nat;i=0;run=[]
    while i<len(S):
        if d[i]>.25 and nat[i]>.6:
            j=i
            while j+1<len(S) and d[j+1]>.05 and nat[j+1]>.6: j+=1
            if j-i>3: run.append((S[max(0,i-1)],S[j]))
            i=j+1
        else: i+=1
    for s0,s1 in run:
        g=band(a,s0,s1,lambda s:float(np.interp(s,S,c)));AR.append(dict(k='water',brook=1,g=g));NT['metres of river widened']+=int(s1-s0)
        for r in W['roads']:
            if r['c']!='ghost' and r['l'].intersects(g) and not r.get('tn'):
                x=r['l'].intersection(g.buffer(1.2))
                for z in getattr(x,'geoms',[x]):
                    b=[u for u in r.get('br') or [] if u.distance(z)<2]
                    if not b: r['br']=list(r.get('br') or [])+[z];NT['bridges added']+=1
                    elif b[0].length<z.length: r['br']=[u for u in r['br'] if u is not b[0]]+[z];NT['bridges made longer']+=1
AR[:]=[a for a in AR if a['k']!='snowbridge']
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('confluence',dict(NT))
