# 小叶镇: the brook used to run diagonally under six street junctions. It now runs between the houses and crosses every street once, squarely, away from the corners.
import pickle,math
from shapely.geometry import *
from shapely.ops import unary_union,substring
from shapely import affinity
W=pickle.load(open('/tmp/h/world.pkl','rb'));RD,AR,PT,LN=W['roads'],W['areas'],W['pts'],W['lines']
T=lambda c:[(x/1.9+8480,y/1.9+6390) for x,y in c]
c=[(8582,6330),(8576,6385),(8572,6420),(8556,6456),(8553,6486),(8541,6512),(8540,6580),(8544,6612),(8560,6638),(8588,6660),(8597,6674),(8600,6712),(8609,6732),(8611,6756),(8607,6780),(8606,6850)]+T([(266,900),(272,960),(278,985),(296,1006),(320,1015),(365,1018),(380,1030),(380,1078),(392,1094),(425,1096),(470,1104),(487,1112),(487,1142),(500,1160),(508,1178),(508,1212),(518,1226),(545,1230),(558,1240),(564,1262),(566,1300),(578,1330),(583,1362)])
for _ in range(3):
    n=[c[0]]
    for a,b in zip(c,c[1:]): n+=[(a[0]*.8+b[0]*.2,a[1]*.8+b[1]*.2),(a[0]*.2+b[0]*.8,a[1]*.2+b[1]*.8)]
    c=n+[c[-1]]
L=LineString(c).simplify(.1)
A=next(a for a in AR if a['k']=='water' and abs(a['g'].area-12937)<60 and a['g'].distance(Point(8610,6700))<40);old=A['g']
y0,y1=c[0][1],c[-1][1];keep=old.intersection(unary_union([box(8000,6000,9200,y0+4),box(8000,y1-4,9200,7700)]))
# the width goes from that of the old brook to 7 m in the town and back again
def wide(y,side): s=old.intersection(LineString([(8400,y),(8900,y)]));return max(5,min(13,s.length*.97))
wa,wb=wide(y0+2,0),wide(y1-2,0);n=int(L.length/3);bits=[]
for i in range(n+1):
    s=L.length*i/n;w=7.2
    if s<70: w=wa+(7.2-wa)*(3*(s/70)**2-2*(s/70)**3)
    e=L.length-s
    if e<30: w=7.2+(wb-7.2)*(3*(1-e/30)**2-2*(1-e/30)**3)
    p=L.interpolate(s);bits.append(p.buffer(w/2,quad_segs=16))
body=unary_union([bits[i].union(bits[i+1]).convex_hull for i in range(n)]);new=unary_union([keep,body]).buffer(3).buffer(-3).buffer(-1.5).buffer(1.5)
new=max(getattr(new,'geoms',[new]),key=lambda u:u.area);new=Polygon(new.exterior).simplify(.08);A['g']=new
# the dead-end lane nobody's door opens on stood where the water goes
k=len(RD);RD[:]=[r for r in RD if not(r['c']=='lane' and r['l'].length<60 and r['l'].distance(Point(8621,6923))<2)];print('dead end removed',k-len(RD))
for r in RD:
    if r['c']!='lane': continue
    q=list(r['l'].coords)
    for z in((0,-1)):                                    # the lane by 新苗 joins the street above the bridge, not on it
        if math.dist(q[z],(8759,7043))<9 or math.dist(q[z],(8760,7038))<9:
            far=[p for p in q if p[0]>8776]
            if len(far)>1 and len(far)<len(q) and r['l'].bounds[2]>8800:
                m=min((o['l'] for o in RD if o is not r and o['c']=='lane' and o['l'].distance(Point(8759,7020))<3),key=lambda l:l.distance(Point(8759,7020)));f=min(far,key=lambda p:p[0]);t=m.interpolate(m.project(Point(f[0]-15,f[1]-1)));e=(t.x,t.y);far.sort();r['l']=LineString([e]+far);print('lane end',e,far[0]);break
Z=old.union(new).buffer(30);WT=[a['g'] for a in AR if a['k'] in('water','canalw') and a['g'].intersects(Z)];U=unary_union(WT);nb=0
for r in RD:
    if r['c']=='ghost' or not r['l'].intersects(Z): continue
    if not(r['l'].distance(old)<5 or r['l'].distance(new)<5): continue
    x=r['l'].intersection(U.buffer(1.5));b=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString' and u.length>2];o=r.get('br') or [];bt=r.get('bt') or []
    far=[(u,bt[i] if i<len(bt) else 0) for i,u in enumerate(o) if u.distance(Z.buffer(-25))>1];b=[u for u in b if u.distance(Z.buffer(-25))<=1]
    r['br']=[u for u,_ in far]+b;r['bt']=[t for _,t in far]+[0]*len(b);nb+=len(b)
    for i,u in enumerate(b):
        if u.length>19: print('  long bridge',r['c'],r.get('n'),round(u.length),[round(v) for v in u.centroid.coords[0]])
k=len(PT);PT[:]=[q for q in PT if not(new.buffer(1).contains(Point(q[1],q[2])) and q[0]!='reeds')];print('bridges',nb,'points off the water',k-len(PT),'area',round(old.area),round(new.area),new.is_valid)
bh=[b for b in W['blds'] if b['g'].distance(new)<1];print('houses in the water',len(bh),[[round(v) for v in b['g'].centroid.coords[0]] for b in bh])
pickle.dump(W,open('/tmp/h/world.pkl','wb'))
