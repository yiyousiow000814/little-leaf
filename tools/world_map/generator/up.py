import numpy as np,pickle,math,sys
from shapely.geometry import Point,LineString,box
from shapely.strtree import STRtree
from shapely.ops import unary_union
from PIL import Image,ImageDraw
Z=np.load('/tmp/w/flow.npz');acc=Z['acc'];to=Z['to'];G=Z['G'];sea=Z['sea'];H,Wd=acc.shape
W=pickle.load(open('/tmp/bt/w113.pkl','rb'));BR=[(k,l['l']) for k,l in enumerate(W['lines']) if l['k']=='brook'];O={o[0]:o for o in pickle.load(open('/tmp/x/brk.pkl','rb'))}
im=Image.new('L',(Wd,H),0);d=ImageDraw.Draw(im)
def poly(g,v=1):
    for u in getattr(g,'geoms',[g]):
        if u.geom_type=='Polygon': d.polygon([(x/6-.5,y/6-.5) for x,y in u.exterior.coords],fill=v,outline=v)
for b in W['blds']: poly(b['g'].buffer(5))
soft={'park','forest','green','meadow','scrub','wood','heath','grass','lawn','snow','reedbed','marsh','sand','dune','garrigue','moor'}
hardk=set('field farm wheat veg rice paddy tea orchard vine parking court court_d yard plaza asphalt garden plot park lake pond moat canalw quay cemetery schoolyard run pool salt saltpan polder grove olive nursery greenhouse'.split())
from collections import Counter
cnt=Counter()
for a in W['areas']:
    if a.get('g') is None or a['g'].is_empty: continue
    if a['k'] in('water',):
        if a['g'].area>6000: poly(a['g'].buffer(4))
        continue
    cnt[a['k']]+=a['g'].area
    if a['k'] in hardk or a.get('yd'): poly(a['g'].buffer(2))
blk0=np.asarray(im).copy()
for r in W['roads']:
    if not r.get('tn') and r['c'] not in('ghost','path','trail','track','steps','alley') and not r.get('gone'): d.line([(x/6-.5,y/6-.5) for x,y in [c[:2] for c in r['l'].coords]],fill=3,width=1 if r['w']<9 else 2)
for r in W['rails']:
    if not r.get('gone'): d.line([(x/6-.5,y/6-.5) for x,y in [c[:2] for c in r['l'].coords]],fill=3,width=1)
for a in W['areas']:
    if a.get('g') is not None and a['k']=='water' and a['g'].area<=6000: poly(a['g'].buffer(3),2)
blk=np.asarray(im)
rows=[]
up={}                                                          # contributing neighbours
def ups(i):
    y,x=i//Wd,i%Wd;o=[]
    for a in(-1,0,1):
        for b in(-1,0,1):
            if (a or b) and 0<=y+a<H and 0<=x+b<Wd:
                j=(y+a)*Wd+x+b
                if to[j]==i: o.append(j)
    return sorted(o,key=lambda j:-acc[j//Wd,j%Wd])
def climb(i,lim=900,amin=70):
    P=[i];n=0
    while n<lim/6:
        u=[j for j in ups(P[-1]) if blk[j//Wd,j%Wd]!=1]
        if not u or acc[u[0]//Wd,u[0]%Wd]<amin: break
        P.append(u[0]);n+=1
        if len(P)>9 and all(blk[j//Wd,j%Wd]==3 for j in P[-5:]): P=P[:-5];break       # it may go under a road or a track, not along it
    while len(P)>1 and any(blk[j//Wd,j%Wd]==3 for j in P[-4:]): P.pop()
    return P
if __name__=='__main__':
    print([k for k,_ in cnt.most_common(60)])
    res=Counter();T=[]
    for k,L in BR:
        o=O.get(k);h0=L.coords[0];n=L.length;s=np.arange(0,n,6);g=np.array([G[int(y//6),int(x//6)] for x,y in (L.interpolate(v).coords[0] for v in s)]);cl=float((g-np.minimum.accumulate(g)).max())
        ext=None
        if o[2][0]=='free':
            y,x=int(h0[1]//6),int(h0[0]//6);best=None
            for a in range(-9,10):
                for b in range(-9,10):
                    if math.hypot(a,b)<=9 and 0<=y+a<H and 0<=x+b<Wd and blk[y+a,x+b]!=1 and not sea[y+a,x+b]:
                        q=(y+a)*Wd+x+b;P=climb(q);z=G[P[-1]//Wd,P[-1]%Wd]-G[y,x];v=len(P)*.5+z-math.hypot(a,b)*2
                        if best is None or v>best[0]: best=(v,len(P)*7,z,math.hypot(a,b)*6)
            ext=best
        T.append((k,round(n),o[2],round(float(g[0])),round(float(g[-1])),'climb %.1f'%cl,'ext',ext and tuple(round(float(v)) for v in ext[1:]),tuple(map(round,h0[:2]))));res['climb>4']+=cl>4;res['ext ok']+=bool(ext and (ext[2]>=6 or ext[1]>90));res['free']+=ext is not None
    print(res);[print(*t) for t in T if t[5]!='climb 0.0' and float(t[5][6:])>4 or (t[7] and t[7][1]<6 and t[7][0]<90)]
