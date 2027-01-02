import json,math,glob,collections,pickle
from shapely.geometry import shape,Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
import os;R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..')+'/'   # the codex folder
SZ=json.load(open(R+'共用/小物件名称和大小.json'))['物件']
def feats(n):
    for g in sorted(glob.glob(R+f'*/地图/{n}.geojson')):
        t=g.split('/')[-3]
        for f in json.load(open(g))['features']: yield t,f
W=[];Wraw=[]
for t,f in feats('路面'):
    m=f['properties']['material']
    if m=='人行道石板': W.append(shape(f['geometry']).buffer(0))
W=[g for w in W for g in getattr(w,'geoms',[w]) if not g.is_empty]; WT=STRtree(W)
RD={}
for t,f in feats('道路'):
    p=f['properties'];k=json.dumps(f['geometry']['coordinates'])
    if k not in RD and f['geometry']['type']=='LineString': RD[k]=dict(c=p['kind'],w=p.get('width') or 3,n=p.get('name'),l=shape(f['geometry']),bridge=p.get('bridge'))
RD=list(RD.values()); RT=STRtree([r['l'] for r in RD])
B=[]
for t,f in feats('房子'):
    for q in f['properties'].get('parts',[]): B.append(affinity.translate(affinity.rotate(box(-q['w']/2,-q['d']/2,q['w']/2,q['d']/2),q['angle'],origin=(0,0),use_radians=True),q['x'],q['y']))
BT=STRtree(B)
LK={'fence','hedge','lowwall','whitewall','mudwall','wall','wall2','stonewall','adobewall','oysterwall','notch','hoard','coppergut','canal','brook','rill','swale','ditch','drain','stairs','scaffold'}
LN=[shape(f['geometry']).buffer((f['properties'].get('thick') or .2)/2) for t,f in feats('线状物') if f['properties']['kind'] in LK]; LNT=STRtree(LN)
FLAT={'grate','tactile','dropk','stain','arrow','stopline','dropw','tact','hopscotch','giveway','yield','crst0','crst','bstep','steam','smoke','glow','firefly','cwayb','kbay','lbay','bay','baya','bayb','bayg','bayh','cbay','person','walk','busbox','refuge','yteeth','drift','snowheap'}
TR={'round','ginkgo','redmaple','maple','sakura','palm','pine','jpine','cloudtree','birch','acacia','orange_t','olive','raintree','tree','bamboo_t'}
SH=[];SK=[];LM={};TAC=[];DROP=[];BS=[]
seen=set()
for t,f in feats('小物件'):
    p=f['properties'];k=p['kind'];x,y=f['geometry']['coordinates'][:2];a=p.get('angle') or 0;z=p.get('scale') or 1
    if k not in('signal','walksig') and (p.get('style') or k in('lamp','lantern','gaslamp','glowlamp','lowlamp')):
        if p.get('on_wall'): continue
        if not p.get('style') and k in ('lantern','glowlamp','lowlamp'): LMk=None
        q=LM.setdefault((x,y),dict(k=k,style=p.get('style'),face=p.get('face'),towns=[]));q['towns'].append(t);continue
    if (k,x,y) in seen:continue
    seen.add((k,x,y))
    if k=='tactile': TAC.append(affinity.translate(affinity.rotate(box(-3.7/2*z,-.7*z,3.7/2*z,.7*z),a,origin=(0,0),use_radians=True),x,y)); continue
    if k in('dropk','dropw'): DROP.append(Point(x,y)); continue
    if k in FLAT or k.startswith(('zeb','aw','sp_','cgate','gdoor','bgate','fgate','car','coral')):continue
    if k in TR: g=box(-.35,-.35,.35,.35)
    elif k=='treepit': g=box(-.5,-.5,.5,.5)
    else:
        s=SZ.get(k);u,v=(s[2]*z,s[3]*z) if s and s[2] and s[3] else (.6,.6)
        if max(u,v)>9:continue
        if k in('psign','signpost','signal','walksig','noentry','oneway','bs_pole'):u=v=.2
        g=box(-u/2,-v/2,u/2,v/2)
    SH.append(affinity.translate(affinity.rotate(g,a,origin=(0,0),use_radians=True),x,y));SK.append(k)
ST=STRtree(SH);TT=STRtree(TAC);DT=STRtree(DROP);KEYS=list(LM);LT=STRtree([Point(p) for p in KEYS])
FOOT=.25
def road(P):
    c=[(P.distance(RD[j]['l'])-RD[j]['w']/2,j) for j in RT.query(P,predicate='dwithin',distance=18) if RD[j]['c']!='ghost']
    c=[q for q in c if q[0]<4]
    if not c:return None
    car=[q for q in c if RD[q[1]]['c'] not in('path','trail','track','steps','ped') and q[0]>-1]
    return (min(car) if car and min(car)[0]<3.2 else min(c))[1]
def frame(P,j):
    l=RD[j]['l'];v=l.project(P);c=l.interpolate(v);d=math.dist((P.x,P.y),(c.x,c.y))
    if d<1e-6: return None
    return c,((P.x-c.x)/d,(P.y-c.y)/d),d
def measure(P,me=None,lamp=True,skip=()):
    """kerb-side gap, back gap measured on the real pavement polygon; widest free strip"""
    j=road(P)
    if j is None:return None
    fr=frame(P,j)
    if fr is None:return dict(road=j,kind='路中心')
    c,n,e=fr;u=(-n[1],n[0])
    w=[i for i in WT.query(P,predicate='intersects')]
    if not w:return dict(road=j,kind='不在人行道',off=e-RD[j]['w']/2)
    pav=unary_union([W[i] for i in WT.query(P.buffer(10),predicate='intersects')])
    seg=LineString([(P.x-n[0]*9,P.y-n[1]*9),(P.x+n[0]*9,P.y+n[1]*9)]);z=seg.intersection(pav);lo=hi=None
    for s in getattr(z,'geoms',[z]):
        if s.geom_type=='LineString' and s.distance(P)<1e-6:
            t=[(X-P.x)*n[0]+(Y-P.y)*n[1] for X,Y in s.coords];lo,hi=min(t),max(t)
    if lo is None:return dict(road=j,kind='边上')
    # along-street corridor +-0.6
    def pt(o,s):return (P.x+n[0]*o+u[0]*s,P.y+n[1]*o+u[1]*s)
    band=Polygon([pt(lo,-.6),pt(hi,-.6),pt(hi,.6),pt(lo,.6)]);bl=[];what=[]
    def add(g,nm):
        q=g.intersection(band)
        if q.is_empty:return
        for s in getattr(q,'geoms',[q]):
            co=s.exterior.coords if s.geom_type=='Polygon' else s.coords
            t=[(X-P.x)*n[0]+(Y-P.y)*n[1] for X,Y in co];bl.append((min(t),max(t)));what.append((nm,round(min(t),2),round(max(t),2)))
    for i in BT.query(band,predicate='intersects'):add(B[i],'房子')
    for i in LNT.query(band,predicate='intersects'):add(LN[i],'围栏')
    for i in ST.query(band,predicate='intersects'):add(SH[i],SK[i])
    for i in LT.query(band.buffer(.25),predicate='intersects'):
        if KEYS[i]!=me and KEYS[i] not in skip and Point(KEYS[i]).distance(P)>.05:add(Point(KEYS[i]).buffer(FOOT),'别的灯')
    def widest(b):
        x=lo;g=0
        for a,bb in sorted(b)+[(hi,hi)]:
            g=max(g,a-x);x=max(x,bb)
        return g
    bare=widest(bl);free=widest(bl+[(-FOOT,FOOT)]) if lamp else bare
    T=[TAC[i].distance(P)-FOOT for i in TT.query(P,predicate='dwithin',distance=2)]
    return dict(road=j,kind='人行道',kerb=-lo,back=hi,width=hi-lo,free=free,bare=bare,need=1.5 if hi-lo>2.5 else 1.2,obs=what,tac=min(T) if T else None,n=n)
if __name__=='__main__':
    C=collections.Counter();res={}
    for p in KEYS:
        m=measure(Point(p),p) or dict(kind='附近没路');res[p]=m
        C[m['kind'],bool(LM[p]['style'])]+=1
    pickle.dump(res,open('res.pkl','wb'));print(len(KEYS),C)
