"""Single faults that always come back in the same way, over the whole map (after arrows.py): pylons on a road, sandbars all of one shape, zebra crossings that lead from grass to grass."""
import pickle,math,random,sys,collections,numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
P_=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(P_,'rb'));RD,BL,AR,PT,LN=[W[k] for k in('roads','blds','areas','pts','lines')];NT=collections.Counter()
LAND=pickle.load(open('/tmp/h/coast9.pkl','rb'))['LAND']
# ---- pylons: every corner of a high voltage line is one; it stands clear of roads, ramps, tracks, houses and water
HW=W['hwy']['l'].buffer(18);OB=[r['l'].buffer(r['w']/2+3.2) for r in RD if r['c']!='ghost']+[r['l'].buffer(7) for r in W['rails']]+[r['l'].buffer(7.5) for r in W['hwy']['ramps']]+[HW]+[b['g'].buffer(4) for b in BL]+[a['g'].buffer(2) for a in AR if a['k'] in('water','canalw','moat','pond','parking','plaza','court','playground','schoolyard','pool')]+[Point(r['x'],r['y']).buffer(r['半径']+6) for r in W['rbt']]
OT=STRtree(OB);bad=lambda x,y:len(OT.query(Point(x,y),predicate='intersects'))>0
for l in LN:
    if l['k']!='hv': continue
    c=[list(q[:2]) for q in l['l'].coords]
    for i in range(1,len(c)-1):
        x,y=c[i]
        if not bad(x,y) or not LAND.contains(Point(x,y)): continue
        a=math.atan2(c[i+1][1]-c[i-1][1],c[i+1][0]-c[i-1][0]);best=None
        for d in range(6,111,4):
            for e in((d,0),(-d,0),(0,min(d,60)),(0,-min(d,60)),(d*.8,min(d*.5,40)),(d*.8,-min(d*.5,40)),(-d*.8,min(d*.5,40)),(-d*.8,-min(d*.5,40))):
                X,Y=x+math.cos(a)*e[0]-math.sin(a)*e[1],y+math.sin(a)*e[0]+math.cos(a)*e[1]
                if min(math.dist((X,Y),c[i-1]),math.dist((X,Y),c[i+1]))<40 or bad(X,Y) or not LAND.contains(Point(X,Y)): continue
                w=abs(e[0])+2.2*abs(e[1]);best=min(best or (1e9,),(w,X,Y))
            if best: break
        if best: c[i]=[best[1],best[2]];NT['pylons moved']+=1
        else: NT['pylons left']+=1;print('pylon stays',round(x),round(y))
    l['l']=LineString(c)
# ---- sandbars: each its own shape, long and thin along the current; two out of three small ones go, only those at the mouth of a stream stay
sb=[a for a in AR if a['k']=='sandbar' and a['g'].area<330];mo=[Point(l['l'].coords[e]) for l in LN if l['k'] in('brook','stream') for e in(0,-1)]+[Point(q) for r in W['rivers'] for q in []];MT=STRtree(mo);rn=random.Random(77);ALLG=STRtree([a['g'] for a in AR if a['k'] in('pier','quay','mole','deck','boardwalk','riprap','slab','seagrass')]);drop=set();S0=[]
bd=LAND.boundary;import shapely.affinity;_PQ=STRtree([a['g'] for a in AR if a['k'] in('pier','quay','mole')])
for a in sorted(sb,key=lambda a:(round(a['g'].centroid.x),round(a['g'].centroid.y))):
    c=a['g'].centroid;j=MT.query_nearest(c,return_distance=True);m=mo[int(j[0][0])];dm=float(j[1][0]);q=bd.interpolate(bd.project(c));ds=q.distance(c)
    if dm>95 or any(o.distance(c)<900 for o in S0): drop.add(id(a));NT['sandbars taken away']+=1;continue
    t=math.atan2(c.y-q.y,c.x-q.x)+math.pi/2 if ds>1 else 0;ok=0
    for _ in range(14):
        _kd=(len(S0)+_//5)%4;L=(rn.uniform(24,38),rn.uniform(9,15),rn.uniform(16,24),rn.uniform(12,20))[_kd];w=(rn.uniform(2.,3.4),rn.uniform(5,8),rn.uniform(3.4,5),rn.uniform(3,6))[_kd];bend=(rn.uniform(-.25,.25),rn.uniform(-.2,.2),rn.choice((-1,1))*rn.uniform(.8,1.3),rn.uniform(-.5,.5))[_kd];tail=rn.uniform(.35,.8);ph=[rn.uniform(0,6.3) for _ in range(3)];up=[];dn=[]
        for i in range(15):
            u=i/14*2-1;y=bend*L*.35*(u*u-.4);h=w*max(0,1-abs(u)**1.7)**.7*(1 if u<0 else 1-(1-tail)*u)*(1+.16*math.sin(u*5+ph[0])+.1*math.sin(u*11+ph[1]));k=.16*math.sin(u*7+ph[2])*w;up.append((u*L,y+h+k));dn.append((u*L,y-h*.8+k))
        C=(c.x+math.cos(t-math.pi/2)*rn.uniform(0,10),c.y+math.sin(t-math.pi/2)*rn.uniform(0,10));s=rn.choice((-1,1));tt=t+rn.uniform(-.25,.25)
        f=lambda p:(C[0]+math.cos(tt)*p[0]*s-math.sin(tt)*p[1],C[1]+math.sin(tt)*p[0]*s+math.cos(tt)*p[1]);g=Polygon([f(p) for p in up+dn[::-1]]).buffer(0).buffer(.5);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area) if not g.is_empty else g
        if _kd==1: g=__import__('shapely').affinity.rotate(g,rn.uniform(-40,40)).union(Point(f((L*.5,w*.7))).buffer(w*rn.uniform(.6,.95))).buffer(1.6).buffer(-1.2)
        if _kd==3: g=g.union(__import__('shapely').affinity.scale(__import__('shapely').affinity.translate(g,math.cos(tt)*L*1.1+math.sin(tt)*w*2,math.sin(tt)*L*1.1-math.cos(tt)*w*2),.55,.55)).buffer(2.4).buffer(-2.)
        g=max(getattr(g,'geoms',[g]),key=lambda u:u.area) if not g.is_empty else g
        if g.is_empty or g.geom_type!='Polygon' or LAND.distance(g)<2.5 or len(ALLG.query(g.buffer(3),predicate='intersects')) or len(_PQ.query(g,predicate='dwithin',distance=75)): continue
        a['g']=g;ok=1;break
    if ok: S0.append(c);NT['sandbars with their own shape']+=1
    else: drop.add(id(a));NT['sandbars taken away']+=1
gone=[a['g'].buffer(12) for a in AR if id(a) in drop];GT=STRtree(gone) if gone else None
AR[:]=[a for a in AR if id(a) not in drop]
if GT is not None: k=len(PT);PT[:]=[p for p in PT if LAND.contains(Point(p[1],p[2])) or p[0] in('boat','buoy','rowboat') or not len(GT.query(Point(p[1],p[2]),predicate='intersects'))];NT['things on them']=k-len(PT)
# ---- a zebra crossing needs a pavement or a path at both ends
walk=[a['g'] for a in AR if a['k'] in('walk','plaza','plaza_d','court','gravelc','ped')]+[r['l'].buffer(r['w']/2+.5) for r in RD if r['c'] in('path','trail','ped','alley','steps','track')];KT=STRtree(walk);BST=STRtree([Point(p[1],p[2]) for p in PT if p[0].startswith('bs_')]);CR=[r for r in RD if r['c'] in('hw','main','street','rural','lane')];CT=STRtree([r['l'] for r in CR]);o=[]
for p in PT:
    if p[0].startswith('zeb'):
        P=Point(p[1],p[2]);r=CR[int(CT.nearest(P))];l=r['l'];u=l.project(P);a,b=l.interpolate(max(0,u-2)),l.interpolate(min(l.length,u+2));t=math.atan2(b.y-a.y,b.x-a.x);n=(-math.sin(t),math.cos(t));q=l.interpolate(u);d=r['w']/2+2.5
        if l.distance(P)<4:
            e=[len(KT.query(Point(q.x+n[0]*d*s,q.y+n[1]*d*s),predicate='dwithin',distance=2.5))>0 for s in(1,-1)]
            if not any(e) or (not all(e) and r['c'] in('hw','rural') and not len(BST.query(P,predicate='dwithin',distance=38))): NT['zebra from grass to grass']+=1;print('zebra',[round(p[1]),round(p[2])],r['c'],e) if NT['zebra from grass to grass']<12 else 0;W.setdefault('_zg',[]).append((p[1],p[2]));continue
    o.append(p)
PT[:]=o;W.pop('_zg',None)
print('mend15',dict(NT));pickle.dump(W,open(P_,'wb'))
if P_=='/tmp/h/world.pkl':
    import subprocess;print(subprocess.run(['python3','/tmp/h/underpass.py'],capture_output=True,text=True).stdout)

__import__('subprocess').run(['python3','/tmp/h/mend16.py'])
