# brooks, last mends: rills never run over a road, a yard or flat ground; no brook runs along under a road; stones lie beside the water, not on the way or in the lake; tea rows leave the brook free
import numpy as np,math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
from shapely.prepared import prep
BK=pickle.load(open('/tmp/w/brooks.pkl','rb'));_hf=np.load('/tmp/h/hf.npy');hz_=lambda p:float(_hf[int(p[1]//6),int(p[0]//6)])
rr=[r for r in RD if not r.get('gone') and r['c']!='ghost' and r['l'].length>1];RT=STRtree([r['l'] for r in rr]);GT=STRtree([b['g'] for b in BL]);LT=STRtree([r['l'] for r in W['rails'] if not r.get('gone')])
near=lambda g,m:any(g.distance(rr[int(i)]['l'])<rr[int(i)]['w']/2+m for i in RT.query(g,predicate='dwithin',distance=11+m))
drop=[];flat=0
for k,l in BK['RILL']:
    c=[q[:2] for q in l.coords]
    if near(l,1.2) or len(GT.query(l,predicate='dwithin',distance=2)) or len(LT.query(l,predicate='dwithin',distance=3)): drop.append((k,l))
    elif abs(hz_(c[0])-hz_(c[-1]))<.012*l.length: drop.append((k,l));flat+=1
wa=[a for a in AR if a['k']=='water' and a.get('brook')];BL_=[l for l in LN if l['k']=='brook']
main=unary_union([l['l'].buffer((l.get('w') or 2)/2+.35) for l in BL_ if any(l['l'].distance(r)<25 for _,r in drop)]);good=[r for q in BK['RILL'] for r in [q[1]] if not any(r is d for _,d in drop)];GR=unary_union([r.buffer(1.) for r in good])
ex=unary_union([r.buffer(2.8) for _,r in drop]).difference(main).difference(GR)
OLD=unary_union([a['g'] for a in wa])
def erase(z):
    n=0
    for a in wa:
        if a['g'].is_empty or not a['g'].intersects(z): continue
        a['g']=_keep(a['g'].difference(z));n+=1
    return n
def _keep(g): v=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>2.5];return unary_union(v) if v else Polygon()
print('rills gone',len(drop),'of them on flat ground',flat,'waters changed',erase(ex))
def smooth(P,n=3):
    for _ in range(n): P=[P[0]]+[q for a,b in zip(P,P[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[P[-1]]
    return P
def width(p,t):
    n=LineString([(p.x-t[1]*8,p.y+t[0]*8),(p.x+t[1]*8,p.y-t[0]*8)]).intersection(OLD);g=[u for u in getattr(n,'geoms',[n]) if u.distance(p)<1];return g[0].length if g else None
def move(p0,p1,mid):                                            # the brook between p0 and p1 takes another course
    b=min(BL_,key=lambda l:l['l'].distance(Point(p0))+l['l'].distance(Point(p1)));l=b['l'];s0,s1=l.project(Point(p0)),l.project(Point(p1))
    if s0>s1: s0,s1=s1,s0;mid=mid[::-1]
    old=substring(l,s0,s1);a,z=substring(l,max(0,s0-9),s0),substring(l,s1,min(l.length,s1+9));P=smooth([a.coords[0][:2],a.coords[-1][:2]]+mid+[z.coords[0][:2],z.coords[-1][:2]])
    w=[]
    for s in(s0,s1): p,q=l.interpolate(s-1),l.interpolate(s+1);d=math.dist(p.coords[0],q.coords[0]) or 1;w.append(width(l.interpolate(s),((q.x-p.x)/d,(q.y-p.y)/d)) or b.get('w') or 2.5)
    new=LineString(P);N=max(8,int(new.length/2));rib=unary_union([LineString([new.interpolate(i/N,normalized=True),new.interpolate((i+1)/N,normalized=True)]).buffer((w[0]+(w[1]-w[0])*i/N)/2) for i in range(N)])
    erase(old.buffer(max(w)*.75+.8));t=min((x for x in wa if not x['g'].is_empty),key=lambda x:x['g'].distance(rib));t['g']=unary_union([t['g'],rib]).buffer(.05).buffer(-.05)
    b['l']=LineString(list(substring(l,0,max(0,s0-9)).coords)[:-1]+list(new.coords)+list(substring(l,min(l.length,s1+9),l.length).coords)[1:]);PT[:]=[p for p in PT if p[0] in('lamp','sign') or rib.distance(Point(p[1:3]))>1.3];print('brook moved',round(old.length),'->',round(new.length),'width',[round(v,1) for v in w]);return new,max(w)
def cross(new,w):
    for r in RD:
        if r.get('gone') or r['c'] in('ghost','steps') or not r['l'].intersects(new): continue
        l=LineString([c[:2] for c in r['l'].coords]);x=l.intersection(new);m=x if x.geom_type=='Point' else x.geoms[0] if hasattr(x,'geoms') else None
        if m is None or any(b.distance(m)<3 for b in r.get('br') or []): continue
        s=l.project(m);n0=len(r.get('br') or []);r['br']=list(r.get('br') or [])+[substring(l,max(0,s-w/2-2.6),min(l.length,s+w/2+2.6))];r['bt']=(list(r.get('bt') or [])+[0]*9)[:n0]+[{'path':1,'alley':9,'trail':2,'track':7}.get(r['c'],0)];print('  bridge',r['c'],r['n'],round(m.x),round(m.y))
cross(*move((9629,6685),(9632,6795),[(9635,6700),(9640,6720),(9635,6745),(9633,6770)]))
cross(*move((15241,12392),(15292,12478),[(15246,12420),(15256,12440),(15265,12456),(15277,12469)]))
# a brook that began under a road begins beside it
for l in BL_:
    P=[c[:2] for c in l['l'].coords];p=Point(P[0]);q=[rr[int(i)] for i in RT.query(p,predicate='dwithin',distance=9) if rr[int(i)]['l'].distance(p)<rr[int(i)]['w']/2+4 and rr[int(i)]['c'] not in('path','trail','steps')]
    if not q: continue
    s=0
    while s<40 and any(r['l'].distance(l['l'].interpolate(s))<r['w']/2+7 for r in q): s+=1
    if s>=40 or s>l['l'].length*.4: print('head stays',round(p.x),round(p.y));continue
    w=(l.get('w') or 2);erase(substring(l['l'],0,s).buffer(w*.7+1));e=l['l'].interpolate(s)
    # it wells up in a small pool among rushes
    t=min((x for x in wa if not x['g'].is_empty),key=lambda x:x['g'].distance(e));f=l['l'].interpolate(s+3.2);pool=unary_union([e.buffer(1.5),f.buffer(1.9),LineString([e,f]).buffer(1.6)]).buffer(1).buffer(-1);t['g']=unary_union([t['g'],pool]).buffer(.3).buffer(-.3);l['l']=substring(l['l'],s,l['l'].length)
    for i in range(9): a=i*.7+.3;PT.append(('reed',e.x+math.cos(a)*(2.4+i%3*.5),e.y+math.sin(a)*(2.4+i%3*.5),a,.7))
    print('head beside the road',round(p.x),round(p.y),'->',round(e.x),round(e.y))
# tea and other rows, hedges and fences
WU=[u for a in wa for u in getattr(a['g'],'geoms',[a['g']]) if not u.is_empty];WT=STRtree(WU);Q=[];n=0
for l in LN:
    if l['k'] in('tea','hedge','fence','lowwall','vine'):
        h=[WU[int(i)] for i in WT.query(l['l'],predicate='dwithin',distance=1.4)]
        if h:
            d=l['l'].difference(unary_union([u.intersection(l['l'].buffer(8)) for u in h]).buffer(1.5 if l['k']=='tea' else .5))
            if d.length<l['l'].length-.2: n+=1;Q+=[{**l,'l':u} for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>1.5];continue
    Q.append(l)
LN[:]=Q;print('rows cut at the water',n)
# stones and rushes
LK=[g for g in (list(getattr(LAKES,'geoms',[LAKES])) if 'LAKES' in globals() else [])];C9_=pickle.load(open('/tmp/h/coast9.pkl','rb'));import json as _js
_J=_js.load(open('/tmp/h/site/world.json'))
def _dec(a,s): 
    o=[];x=y=0
    for i in range(0,len(a)-1,2): x+=a[i];y+=a[i+1];o.append((x/s,y/s))
    return o
print('lakes in the map',type(_J['lakes']),str(_J['lakes'])[:90])
kd={'rock','rocks','stone','pebbles','tuft','reed'};c=[0,0,0];o=[];inn=STRtree([u.buffer(-2.5) for g in C9_['RIVS'] for u in getattr(g,'geoms',[g])]);GD=unary_union([r.buffer(2.6) for _,r in drop]);pg=prep(GD)
for p in PT:
    if p[0] in kd:
        q=Point(p[1:3])
        if near(q,.5 if p[0]!='tuft' else .1): c[0]+=1;continue
        if p[4]<.85 and len(p)==5 and pg.contains(q) and p[0] in('rock','tuft'): c[1]+=1;continue
    o.append(p)
PT[:]=o;print('stones off the ways',c[0],'stones of rills that are gone',c[1])
_lk=[]
for p in _J['lakes']:
    r=p if isinstance(p[0],(int,float)) else p[0];_lk.append(Polygon(_dec(r,10)).buffer(0).buffer(-2.5))
_lk=[u for u in _lk if not u.is_empty];_lt=STRtree(_lk);n=len(PT);PT[:]=[p for p in PT if p[0] not in kd or not len(_lt.query(Point(p[1:3]),predicate='intersects'))];print('stones out of the lakes',n-len(PT),'lakes',len(_lk))
